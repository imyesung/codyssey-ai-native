"""Owner-operated live evaluation service. Deliberately disabled when unconfigured."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs,urlsplit,urlencode
from http.cookies import SimpleCookie
from pathlib import Path
from datetime import date, timedelta
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from threading import Thread,Lock
from tempfile import TemporaryDirectory
import argparse,base64,hmac,html,json,os,re,secrets,subprocess,sys,time
from pipeline import Pipeline,Blocked,j,sha,day,source
from google_writer import GoogleHTTP,GoogleWriter,RunGoogle,WriterError,enc
from oauth_drive import OAuth,CONSENT_TTL
from node_model import NodeModel
LOCK=Lock()

def need(name,reg):
    v=os.environ.get(name,'')
    if not re.fullmatch(reg,v):raise RuntimeError('Invalid config '+name)
    return v
def unseal(env_name,associated_data):
    try:
        key=base64.b64decode(need('AIGO_WRAP_KEY',r'[A-Za-z0-9+/=]{44}'),validate=True)
        raw=base64.b64decode(need(env_name,r'[A-Za-z0-9+/=]{24,4000}'),validate=True)
        value=AESGCM(key).decrypt(raw[:12],raw[12:],associated_data).decode('ascii')
        if not re.fullmatch(r'[A-Za-z0-9_.~-]{12,400}',value):raise ValueError()
        return value
    except Exception:raise RuntimeError('Invalid protected credential '+env_name) from None

def make_handler(cfg,oauth,model,db,manifest):
    active={}; links={}
    def pipe():
        with LOCK:
            return active.get('pipeline')
    def make(t):
        http=GoogleHTTP(oauth.token())
        folder,sheet=cfg.get('folder'),cfg.get('sheet')
        # Destination IDs are set privately. No write permission is assigned here.
        if not folder or not sheet:
            folder=http('POST','/drive/v3/files?fields=id',enc({'name':'AIGO 4-C 운영 검증','mimeType':'application/vnd.google-apps.folder'}))['id']
            sheet=http('POST','/drive/v3/files?fields=id',enc({'name':'AIGO 4-C 운영 실행 장부','mimeType':'application/vnd.google-apps.spreadsheet','parents':[folder]}))['id']
        writer=GoogleWriter(http,sheet,folder); writer.require_private_target()
        bridge=RunGoogle(writer)
        active.update({'pipeline':Pipeline(db,manifest,model,bridge,cfg['review'],cfg['gate'],durable_claim=bridge),'sheet':sheet,'folder':folder})
        return {'connected':True,'sheet_id':sheet,'folder_id':folder}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def setup(self): super().setup(); self.connection.settimeout(7)
        def reply(self,status,d=None,mime='application/json; charset=utf-8',extra=None):
            if d is None:d={}
            if isinstance(d,dict):d=j(d)
            self.send_response(status)
            for k,v in (extra or {}).items(): self.send_header(k,v)
            if self.headers.get_all('Origin')==[cfg['frontend']]:
                self.send_header('Access-Control-Allow-Origin',cfg['frontend'])
                self.send_header('Vary','Origin')
            self.send_header('Content-Type',mime)
            self.send_header('Content-Length',str(len(d)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'none'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            try:self.wfile.write(d)
            except OSError:pass
        def bearer(self,code):
            a=self.headers.get_all('Authorization') or []
            return len(a)==1 and hmac.compare_digest(a[0],'Bearer '+code)
        def owner(self):return self.bearer(cfg['owner'])
        def eval(self,p):
            return p and self.headers.get_all('Origin')==[cfg['frontend']] and time.time()<cfg['deadline'] and self.bearer(p.gate_mac(day(),cfg['deadline']))
        def input(self,form=False):
            lens=self.headers.get_all('Content-Length') or []
            ctype='application/x-www-form-urlencoded' if form else 'application/json'
            if len(lens)!=1 or self.headers.get_all('Transfer-Encoding') or self.headers.get_content_type()!=ctype:raise ValueError()
            n=int(lens[0])
            if not 0<n<=(64000 if self.path.startswith('/owner/revise/') else 4096):raise ValueError()
            raw=self.rfile.read(n)
            return parse_qs(raw.decode(),strict_parsing=True,max_num_fields=3) if form else json.loads(raw)
        def do_OPTIONS(self):
            if not re.fullmatch(r'/api/(run|(?:job|cover)/[a-f0-9]{48})',self.path) or self.headers.get_all('Origin')!=[cfg['frontend']]:return self.reply(403)
            return self.reply(204,b'',extra={'Access-Control-Allow-Methods':'GET, POST','Access-Control-Allow-Headers':'Authorization, Content-Type'})
        def do_GET(self):
            path=urlsplit(self.path)
            if self.path=='/healthz':return self.reply(200,{'ready':bool(pipe()),'mode':'evaluation'})
            if path.path=='/api/candidates' and self.headers.get_all('Origin')==[cfg['frontend']]:
                today=day()
                requested=today
                archival=False
                if path.query:
                    try:
                        q=parse_qs(path.query,strict_parsing=True,max_num_fields=1)
                        requested=q['day'][0]
                        if set(q)!={'day'} or len(q['day'])!=1 or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',requested):raise ValueError()
                        age=date.fromisoformat(today)-date.fromisoformat(requested)
                        if age<timedelta(0) or age>timedelta(days=7):raise ValueError()
                        archival=requested!=today
                        if archival and not cfg.get('rehearsal'):raise ValueError()
                    except (KeyError,ValueError):return self.reply(400,{'error':'catalog_date'})
                with LOCK:rows=list(manifest.values())
                result=[]
                for r in rows:
                    if r.get('collection_day')!=requested:continue
                    try:trusted=source(r,requested,allow_kdi=True)
                    except (ValueError,TypeError,Blocked):continue
                    result.append({k:trusted[k] for k in ('id','title','published')})
                return self.reply(200,{'day':requested,'rehearsal':archival,'items':result[:40]})
            if path.path=='/owner/google/connect' and not path.query:
                return self.reply(200,b'<!doctype html><meta charset=utf-8><title>AIGO 4-C</title><h1>AIGO 4-C Google</h1><form method=post><label>One-time owner code <input name=code autocomplete=off required></label><button>Connect Google</button></form>','text/html; charset=utf-8')
            if path.path=='/owner/google/callback':
                try:
                    q=parse_qs(path.query,strict_parsing=True,max_num_fields=16)
                    if 'error' in q:raise WriterError('oauth_consent_returned_error')
                    if any(len(q.get(k,[]))!=1 for k in ('state','code')):
                        raise WriterError('oauth_callback_invalid')
                    c=SimpleCookie(self.headers.get('Cookie',''))
                    if 'aigo_oauth_bind' not in c:raise WriterError('oauth_browser_cookie_missing')
                    oauth.exchange(q['state'][0],q['code'][0],c['aigo_oauth_bind'].value)
                except (ValueError,KeyError,WriterError) as exc:
                    reason=str(exc) if isinstance(exc,WriterError) else ''
                    if not re.fullmatch(r'oauth_[a-z_]{1,40}',reason):reason='oauth_callback_invalid'
                    print('aigo_google_callback status='+reason,file=sys.stderr,flush=True)
                    return self.reply(403,{'error':'google_consent_failed'})
                return self.reply(200,{'google_permission':'drive.file only','next':'operator activates private writer'},extra={'Set-Cookie':'aigo_oauth_bind=; Path=/owner/google/callback; Max-Age=0; Secure; HttpOnly; SameSite=Lax'})
            if not path.query and (match:=re.fullmatch(r'/owner/(review|image)/([a-f0-9]{48})',self.path)):
                if not self.owner():return self.reply(403)
                p=pipe(); row=p.one(match[2]) if p else None
                if row and row[0]=='stopped' and match[1]=='review':
                    reason=row[3]
                    if not isinstance(reason,str) or not re.fullmatch(r'[a-z_]{1,70}',reason):reason='unclassified'
                    return self.reply(200,{'phase':'stopped','reason':reason})
                if not row or row[0]!='review_required':return self.reply(404)
                if match[1]=='image':return self.reply(200,row[2],'image/png')
                return self.reply(200,{'packet':json.loads(row[1]),'sha256':sha(row[1])})
            match=re.fullmatch(r'/api/(job|cover)/([a-f0-9]{48})',self.path)
            if not match:return self.reply(404)
            p=pipe()
            if not self.eval(p):return self.reply(403)
            row=p.one(match[2])
            if not row:return self.reply(404)
            status,raw,png,why=row
            if match[1]=='cover':
                return self.reply(200,png,'image/png') if status=='verified' else self.reply(404)
            if status=='verified':
                packet=json.loads(raw)
                note='보관 기사로 Google 저장과 재조회 확인' if packet.get('rehearsal') else 'Google 저장과 재조회 확인'
                return self.reply(200,{'phase':'done','mode':'live','status':note,**packet['manuscripts']})
            if status=='stopped':return self.reply(200,{'phase':'stopped','mode':'live','status':'실행 중단. 운영자가 확인 중'})
            return self.reply(200,{'phase':'running','mode':'live','status':'검수 대기' if status=='review_required' else '처리 중'})
        def do_POST(self):
            try:
                if self.path=='/owner/google/connect':
                    b=self.input(form=True)
                    code=b.get('code',[''])[0]
                    with LOCK:
                        link=links.get('active')
                        if not link or link[1]<=time.time() or not hmac.compare_digest(link[0],code):return self.reply(403)
                        links.clear()
                    url,nonce=oauth.start()
                    safe=html.escape(url,quote=True)
                    consent=('<!doctype html><meta charset=utf-8><title>4-C Google 연결</title><h1>4-C Google 연결</h1><p>4-C 앱이 생성한 파일에 대한 접근만 요청합니다.</p><p><a rel="noreferrer" href="'+safe+'">Google에서 계속</a></p>').encode()
                    return self.reply(200,consent,'text/html; charset=utf-8',extra={'Set-Cookie':f'aigo_oauth_bind={nonce}; Path=/owner/google/callback; Max-Age={CONSENT_TTL}; Secure; HttpOnly; SameSite=Lax'})
                if self.path.startswith('/owner/'):
                    if not self.owner():return self.reply(403)
                    b=self.input()
                    if self.path=='/owner/google/link' and b=={}:
                        code=secrets.token_urlsafe(24)
                        with LOCK:links['active']=(code,time.time()+CONSENT_TTL)
                        return self.reply(200,{'code':code,'path':'/owner/google/connect'})
                    if self.path=='/owner/google/activate' and b=={}:
                        with LOCK:
                            if not active: result=make(time.time())
                            else: result={'connected':True,'sheet_id':active['sheet'],'folder_id':active['folder']}
                        return self.reply(200,result)
                    p=pipe()
                    if not p:return self.reply(503)
                    if self.path=='/owner/source' and isinstance(b,dict):
                        r=source(b,b.get('collection_day',''),allow_kdi=True)
                        if r['collection_day']>day():return self.reply(400)
                        with LOCK:
                            if r['id'] not in manifest and len(manifest)>=40:return self.reply(409)
                            manifest[r['id']]=r
                        return self.reply(200,{'date':r['collection_day'],'id':r['id'],'archive':r['collection_day']!=day()})
                    if self.path=='/owner/gate' and b=={}:
                        return self.reply(200,{'code':p.issue(day(),cfg['deadline'])})
                    if (m:=re.fullmatch(r'/owner/(approval|save|revise)/([a-f0-9]{48})',self.path)):
                        if m[1]=='approval' and set(b)=={'scope','sha256','decision'}:
                            return self.reply(200,{'approval':p.review(m[2],b['scope'],b['sha256'],decision=b['decision'])})
                        if m[1]=='revise' and set(b)=={'expected_sha256','manuscripts'}:
                            return self.reply(200,{'sha256':p.revise(m[2],b['expected_sha256'],b['manuscripts'])})
                        if m[1]=='save' and set(b)=={'content','image'}:
                            return self.reply(200,{'phase':p.save(m[2],b)})
                    return self.reply(404)
                if self.path!='/api/run':return self.reply(404)
                p=pipe()
                if not self.eval(p):return self.reply(403)
                b=self.input()
                if not isinstance(b,dict) or set(b)!={'article_id','collection_day'} or not isinstance(b['article_id'],str):return self.reply(400)
                gate=p.gate_mac(day(),cfg['deadline'])
                run,slot,row=p.admit(b['article_id'],b['collection_day'],gate=gate,deadline=cfg['deadline'],allow_archive=cfg.get('rehearsal',False))
                Thread(target=p.process,args=(run,slot,row,cfg['deadline']),daemon=True).start()
                return self.reply(202,{'job':run})
            except (ValueError,TypeError,KeyError):return self.reply(400)
            except (Blocked,WriterError):return self.reply(409,{'error':'operation_blocked'})
    return Handler

def load_manifest(path):
    rows=json.loads(Path(path).read_bytes())
    if not isinstance(rows,list) or len(rows)>40 or len({r['id'] for r in rows})!=len(rows):raise ValueError('manifest')
    return {x['id']:x for x in rows}

def main():
    cli=argparse.ArgumentParser();cli.add_argument('--node-root',required=True);cli.add_argument('--manifest',required=True); ns=cli.parse_args()
    os.umask(0o077)
    if os.environ.get('AIGO_MODE')!='live':raise RuntimeError('live not armed')
    origin=need('AIGO_HTTPS_ORIGIN',r'https://[a-z0-9-]+\.onrender\.com')
    cfg={'owner':need('AIGO_OWNER_SECRET',r'[0-9a-f]{64}'),'review':bytes.fromhex(need('AIGO_REVIEW_SEED',r'[0-9a-f]{64}')),
     'gate':bytes.fromhex(need('AIGO_EVAL_SEED',r'[0-9a-f]{64}')),'frontend':need('AIGO_FRONTEND_ORIGIN',r'https://[a-z0-9-]+\.github\.io'),
     'deadline':int(need('AIGO_GATE_UNTIL_EPOCH',r'[0-9]{10,12}')), 'rehearsal':os.environ.get('AIGO_ALLOW_ARCHIVE')=='1', 'sheet':os.environ.get('AIGO_PRIVATE_SHEET'), 'folder':os.environ.get('AIGO_PRIVATE_FOLDER')}
    if bool(cfg['sheet'])!=bool(cfg['folder']):raise RuntimeError('destinations must be provided together')
    oauth=OAuth(need('AIGO_GOOGLE_CLIENT_ID',r'[A-Za-z0-9._-]{20,300}'),unseal('AIGO_GOOGLE_BOX',b'aigo4c-google-v1'),origin)
    manifest=load_manifest(ns.manifest)
    # Models live behind a loopback-only Node-RED flow, and receive only the education key.
    from node_launch import node
    with TemporaryDirectory(prefix='aigo4c-live-') as tmp, node(ns.node_root,Path(tmp),unseal('AIGO_COPA_BOX',b'aigo4c-copa-v1')) as model:
        ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','10000'))),make_handler(cfg,oauth,model,Path(tmp)/'runs.db',manifest)).serve_forever()
if __name__=='__main__':main()
