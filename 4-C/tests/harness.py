"""Local test-only Google and model fixtures. Binds only to loopback and never contacts a provider."""
from __future__ import annotations
import base64
import hashlib
import json
import os
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = 'http://127.0.0.1:18950/4c'
FOLDER = 'C4LocalTests'
MIME = 'application/vnd.google-apps.spreadsheet'
digest = lambda b: hashlib.sha256(b).hexdigest()
sha = lambda s: digest(s.encode('utf8'))
def fixture():
    desc = '독서하는 자리와 책에 대해 적은 시험용 문장입니다. 창가로 자리를 옮겨 앉고 컵을 옆에 둡니다. '
    return dict(caption='오늘은 어떤 책을 꺼내 볼까요?',tags=['독서','커피','책','창가','시간','휴식','아침','책상','기록','잔'],
                title='잠깐 책을 읽는 방법',sections=[dict(heading=h,body=h+' '+desc*4) for h in ('자리 고르기','책 펴기','책갈피 끼우기')],
                x='책을 한 장 펴고 첫 문장을 소리 내서 읽어 보세요.',image='a ceramic cup and a book in front of a rainy window',altCaption='그림에서 가장 먼저 보이는 물건은 무엇입니까?',altX='읽은 곳을 표시합니다.')
def unpack(ctype,body):
    doc=BytesParser(policy=default).parsebytes(b'Content-Type: '+ctype.encode()+b'\r\nMIME-Version: 1.0\r\n\r\n'+body)
    parts=list(doc.iter_parts())
    assert len(parts)==2 and parts[1].get_content_type()=='image/png'
    data=parts[1].get_payload(decode=True)
    assert data.startswith(b'\x89PNG\r\n\x1a\n')
    return json.loads(parts[0].get_payload(decode=True)),data
class Memory:
    def __init__(self,art):
        self.files={}
        self.grid={}
        self.calls=Counter()
        self.failure=''
        self.err=[]
        self.seen=[]
        self.art=art
        self.fault=''
        self.copy=None
    def perform(self,method,path,headers,body,port):
        assert not headers.get('Authorization')
        p=urllib.parse.urlparse(path)
        path=urllib.parse.unquote(p.path)
        self.seen.append((method,path))
        q=urllib.parse.parse_qs(p.query)
        if port==18951 and path=='/v1/chat/completions':
            req=json.loads(body)
            assert req['response_format']['json_schema']['schema']['required']==list(fixture())
            self.calls['text']+=1
            c=self.copy or fixture()
            if self.fault=='short':c['sections'][0]['body']='짧은 원고'
            if self.fault=='tags':c['tags'][-1]=c['tags'][0]
            if self.fault=='english':c['x']='An afternoon book and a cup of coffee in the rain.'
            if self.fault=='long':c['x']='가'*141
            if self.fault=='fix':
                self.fault=''
                c['tags']=[]
            return 'text',dict(choices=[dict(message=dict(content=json.dumps(c,ensure_ascii=False)),finish_reason='stop')])
        if port==18952 and path=='/sdapi/v1/txt2img':
            req=json.loads(body)
            assert 'ceramic' in req['prompt'] or self.copy
            self.calls['image']+=1
            return 'image',{'images':[base64.b64encode(self.art).decode() if self.fault!='notpng' else 'A'*3200]}
        assert port==18954
        if method=='POST' and path in ['/upload/drive/v3/files','/drive/v3/files']:
            if path.startswith('/upload'):
                assert q['uploadType']==['multipart']
                m,data=unpack(headers['Content-Type'],body)
                assert data==self.art
                kind='png'
                assert m['mimeType']=='image/png'
            else:
                m=json.loads(body)
                kind='sheet'
                assert m['mimeType']==MIME
            assert m['parents']==[FOLDER]
            i='fake%s%04d'%(kind,len(self.files)+1)
            self.calls[kind]+=1
            self.files[i]=dict(m,id=i,trashed=False)
            if kind=='png':self.files[i].update(sha256Checksum=digest(data),size=str(len(data)))
            else:self.grid[i]={'title':'새 시트','sheetId':38,'values':[]}
            return kind,dict(id=i)
        if method=='GET' and path=='/drive/v3/files':
            query=q['q'][0]
            assert query.startswith("'"+FOLDER+"' in parents and trashed = false and name = '")
            name=query.split("name = '")[1][:-1]
            return 'find',{'files':[f for f in self.files.values()if f['name']==name]}
        if method=='GET' and path.startswith('/drive/v3/files/'):
            return 'metadata',self.files[path.split('/')[-1]]
        if path.startswith('/v4/spreadsheets/'):
            i=path.split('/')[3].split(':')[0]
            d=self.grid[i]
            if method=='GET' and '/values/' not in path:
                return 'structure',dict(spreadsheetId=i,sheets=[{'properties':{k:d[k] for k in ['title','sheetId']}}])
            if method=='GET':
                assert any(path.endswith("'"+d['title']+"'!A1:B"+n) for n in ['14','17']),path
                return 'range',dict(range=d['title']+'!'+path.split('!')[-1],values=d['values'])
            assert method=='POST' and path.endswith(':batchUpdate') and not d['values']
            ops=json.loads(body)['requests']
            assert all(len(o)==1 for o in ops)
            info=ops[0]['updateSheetProperties']['properties']
            assert info['sheetId']==d['sheetId'] and info['title']=='원고'
            rows=ops[1]['updateCells']
            assert rows['start']==dict(sheetId=38,rowIndex=0,columnIndex=0)
            vals=[[c['userEnteredValue']['stringValue'] for c in r['values']] for r in rows['rows']]
            assert len(vals) in (14,17) and all(len(v)==2 for v in vals)
            links=[o['repeatCell']['cell']['userEnteredFormat'].get('textFormat',{}).get('link',{}).get('uri') for o in ops if 'repeatCell' in o]
            assert vals[3][1] in links
            if len(vals)==17:assert all(v[1] in links for v in vals[14:])
            assert [sha(v[1]) for v in vals[4:7]]==[v[1] for v in vals[10:13]]
            self.calls['batch']+=1
            d.update(title=info['title'],values=vals)
            return 'batch',dict(spreadsheetId=i)
        raise ValueError((method,path))
def serve(memory,ports=(18951,18952,18954)):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def handle_any(self):
            data=self.rfile.read(int(self.headers.get('Content-Length',0)))
            try:
                stage,response=memory.perform(self.command,self.path,self.headers,data,self.server.server_port)
                if memory.failure==stage:
                    memory.failure=''
                    self.connection.shutdown(socket.SHUT_RDWR)
                    self.connection.close()
                    return
                payload=json.dumps(response,ensure_ascii=False).encode()
                self.send_response(200)
                self.send_header('Content-Type','application/json; charset=utf-8')
                self.send_header('Content-Length',str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            except Exception:
                import traceback
                memory.err.append(traceback.format_exc())
                self.send_error(400)
        do_GET=do_POST=handle_any
    services=[]
    for port in ports:
        svc=ThreadingHTTPServer(('127.0.0.1',port), Handler)
        threading.Thread(target=svc.serve_forever,daemon=True).start()
        services.append(svc)
    return services
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a):return None
def request(path='',form=None,origin=None):
    assert path.startswith('/') or not path
    h={'Origin':origin} if origin else {}
    req=urllib.request.Request(UI+path,data=urllib.parse.urlencode(form).encode() if form is not None else None,headers=h)
    try:resp=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect).open(req,timeout=30)
    except urllib.error.HTTPError as exc:resp=exc
    with resp:return resp.code,resp.headers,resp.read()
class Editor:
    def __init__(self,root,userdir,log,mode='mock',folder=FOLDER):
        self.root=Path(root).resolve()
        self.userdir=Path(userdir).resolve()
        self.userdir.mkdir(parents=True,exist_ok=True)
        self.log=Path(log)
        self.mode=mode
        self.folder=folder
        self.child=None
    def start(self):
        dest=self.userdir/'flows.json'
        shutil.copy(self.root/'workflow.json',dest)
        env={k:v for k,v in os.environ.items() if k in ('PATH','LANG','HOME','TZ','LC_ALL')}
        env.update(C_MODE=self.mode,C_FOLDER_ID=self.folder,NO_PROXY='127.0.0.1,localhost',npm_config_no_proxy='127.0.0.1,localhost')
        if getattr(self, 'copa_mock_token', None):
            env.update(C_IMAGE_PROVIDER='copa-trial', C_COPA_BRIDGE_TOKEN=self.copa_mock_token)
        archive=self.root.parent/'4-A'
        env['C_AIGO_ROOT']=str(getattr(self,'aigo',archive if (archive/'today.json').exists() else self.root/'docs/aigo'))
        node=self.root/'node-red/node_modules/node-red/red.js'
        with self.log.open('ab') as output:
            self.child=subprocess.Popen(['node',str(node),'--no-telemetry','--userDir',str(self.userdir),'--port','18950','-D','uiHost=127.0.0.1','-D','contextStorage={"default":{"module":"localfilesystem","config":{"cache":false}}}','flows.json'],env=env,stdout=output,stderr=subprocess.STDOUT,cwd=self.root/'node-red')
        for i in range(300):
            if self.child.poll() is not None:raise RuntimeError('Node-RED stopped')
            try:
                if request()[0]==200:return
            except OSError:pass
            time.sleep(.25)
        raise TimeoutError('Node-RED startup')
    def close(self):
        if self.child is not None:
            self.child.terminate()
            try:self.child.wait(timeout=15)
            except subprocess.TimeoutExpired:self.child.kill();self.child.wait()
            self.child=None
    def read(self,k):
        p=self.userdir/'context/global/global.json'
        return json.loads(p.read_text()).get('editions',{}).get(k,{}) if p.exists() else {}
    def submit_aigo(self,edition=None):
        code,h,_=request('/aigo',{'edition':edition} if edition else {})
        assert code==303,code
        k=h['Location'].split('/')[-1]
        assert len(k)==64
        return k
    def submit(self,topic,edition='1',tone='A',only=False):
        form={'topic':topic}
        if not only:form.update(edition=edition,tone=tone)
        code,h,_=request('/run',form)
        assert code==303,code
        k=h['Location'].split('/')[-1]
        assert len(k)==64
        return k
    def wait(self,k,timeout=30,after=None):
        end=time.monotonic()+timeout
        prev=''
        while time.monotonic()<end:
            j=self.read(k)
            if j.get('phase','')!=prev:
                prev=j.get('phase','')
                if timeout>=180:print('stage',prev,flush=True)
            if j.get('changed')!=after and (j.get('problem') or j.get('phase') in ['done','preview']):
                return j
            time.sleep(.15 if timeout<180 else 1)
        raise TimeoutError([self.read(k).get('phase','no state'),k[:10]])
