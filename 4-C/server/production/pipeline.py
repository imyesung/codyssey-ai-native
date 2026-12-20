"""Provider-neutral local production state machine. Does not expose a listener."""
import hashlib,hmac,json,re,sqlite3,time
from urllib.parse import urlsplit,parse_qsl
from datetime import datetime
from zoneinfo import ZoneInfo

KST=ZoneInfo('Asia/Seoul')
PLATFORMS=('ig','blog','x')
def j(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def day():return datetime.now(KST).date().isoformat()

class Blocked(Exception): pass
class Quota(Exception): pass

def source(row, current, allow_kdi=False):
    """Accept only already-reviewed published MSIT records from the trusted manifest."""
    required={'id','collection_day','published','title','body','url','sha256'}
    if not isinstance(row,dict) or set(row)!=required or not all(isinstance(v,str) for v in row.values()):raise Blocked('source_format')
    pid=re.fullmatch(r'msit-(\d{6,12})',row['id'])
    published=row['published']
    kdi=re.fullmatch(r'kdi-(\d{6,12})',row['id']) if allow_kdi else None
    if not (pid or kdi) or row['collection_day']!=current or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',published) or published>current:raise Blocked('source_id_or_day')
    parsed=urlsplit(row['url'])
    q=parse_qsl(parsed.query,strict_parsing=True)
    if parsed.scheme!='https' or parsed.fragment:raise Blocked('source_url')
    if pid and (parsed.netloc!='www.msit.go.kr' or parsed.path!='/bbs/view.do' or len(q)!=3 or dict(q)!={'sCode':'user','bbsSeqNo':'94','nttSeqNo':pid[1]}):raise Blocked('source_url')
    if kdi and (parsed.netloc!='eiec.kdi.re.kr' or parsed.path!='/policy/materialView.do' or q!=[('num',kdi[1])]):raise Blocked('source_url')
    if not (0<len(row['title'].strip())<=200 and 0<len(row['body'].strip())<=80000) or sha(j({k:v for k,v in row.items() if k!='sha256'}))!=row['sha256']:raise Blocked('source_integrity')
    return dict(row)

def valid_revision(copies):
    if not isinstance(copies,dict) or set(copies)!=set(PLATFORMS):return False
    if any(not isinstance(v,str) or not v.strip() or len(v)>15000 or re.search(r'[·—]',v) for v in copies.values()):return False
    if len(copies['x'])>130 or len(copies['blog'])<500:return False
    if len(re.findall(r'^#{2,3}\s+\S[^\n]*$',copies['blog'],flags=re.M))!=3:return False
    return len(set(re.findall(r'#[^\W]+',copies['ig'])))==10

class Pipeline:
    def __init__(self,db,manifest,model,google,review_key,gate_key,clock=time.time,kst=day,*,durable_claim=None,local_test=False):
        self.db=str(db); self.manifest=manifest; self.model=model; self.google=google; self.key=review_key; self.gate_key=gate_key; self.clock=clock;self.kst=kst
        if durable_claim is None and not local_test:raise ValueError('hosted deployment requires a durable atomic claim adapter')
        self.durable_claim=durable_claim
        if any(not isinstance(k,bytes) or len(k)<32 for k in (review_key,gate_key)) or review_key==gate_key:raise ValueError('independent gate and review keys required')
        with self.conn() as c:c.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, slot TEXT UNIQUE, status TEXT, packet BLOB, png BLOB, reason TEXT)')
    def conn(self): return sqlite3.connect(self.db,timeout=8,isolation_level=None)
    def one(self,run):
        with self.conn() as c:return c.execute('SELECT status,packet,png,reason FROM runs WHERE id=?',(run,)).fetchone()
    def move(self,run,before,after,reason=None,packet=None,png=None):
        with self.conn() as c:
            n=c.execute('UPDATE runs SET status=?,reason=?,packet=coalesce(?,packet),png=coalesce(?,png) WHERE id=? AND status=?',(after,reason,packet,png,run,before)).rowcount
        if n!=1:raise Blocked('state_conflict')
    def issue(self,collection_day,deadline):
        """Internal owner action. Do not route through the evaluation UI."""
        if type(deadline) is not int or collection_day!=self.kst() or not 0<deadline-self.clock()<=1800:raise Blocked('evaluation_window')
        return self.gate_mac(collection_day,deadline)
    def gate_mac(self,collection_day,deadline):
        return hmac.new(self.gate_key,j(['eval-v1',collection_day,deadline]),hashlib.sha256).hexdigest()
    def admit(self, article_id, collection_day, *, gate, deadline, allow_archive=False):
        run_day=self.kst()
        if collection_day!=run_day and (not allow_archive or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',collection_day) or collection_day>run_day):raise Blocked('source_not_current')
        if type(deadline) is not int or not 0<deadline-self.clock()<=1800 or not isinstance(gate,str) or not re.fullmatch(r'[a-f0-9]{64}',gate) or not hmac.compare_digest(gate,self.gate_mac(run_day,deadline)):
            raise Blocked('evaluation_window')
        try: row=source(self.manifest[article_id],collection_day,allow_kdi=True)
        except (KeyError,ValueError,TypeError):raise Blocked('source_unavailable') from None
        if article_id!=row['id']:raise Blocked('source_mismatch')
        slot=sha(j({'day':run_day,'deadline':deadline}))
        run=sha(j({'slot':slot,'source':row['sha256']}))[:48]
        with self.conn() as c:
            try:c.execute('INSERT INTO runs VALUES (?,?,?,?,?,?)',(run,slot,'generating',None,None,None))
            except sqlite3.IntegrityError:raise Blocked('run_already_claimed') from None
        return run,slot,row
    def generate(self, article_id, collection_day, *, gate, deadline):
        run,slot,row=self.admit(article_id,collection_day,gate=gate,deadline=deadline)
        return self.process(run,slot,row,deadline)
    def process(self,run,slot,row,deadline):
        article_id,collection_day=row['id'],row['collection_day']
        try:
            if self.durable_claim is not None:
                # The external adapter must return exactly True only after an atomic
                # new write. Existing, failed or uncertain writes must never return True.
                try: won=self.durable_claim.claim(slot,run,collection_day,article_id)
                except Exception:raise Blocked('claim_uncertain') from None
                if won is not True:raise Blocked('claim_not_confirmed')
            result=self.model.write(dict(row),request_id=run+':text')
            if not isinstance(result,dict) or set(result)!=set(PLATFORMS)|{'cover_brief'} or any(not isinstance(v,str) or not v.strip() or len(v)>15000 for v in result.values()):
                raise Blocked('manuscript_schema')
            if self.clock()>=deadline:raise Blocked('evaluation_window_expired')
            png=self.model.cover(result['cover_brief'],dict(row),request_id=run+':cover')
            if self.clock()>=deadline:raise Blocked('evaluation_window_expired')
            if not isinstance(png,bytes) or not png.startswith(b'\x89PNG\r\n\x1a\n') or len(png)>8000000:raise Blocked('png_schema')
            packet=j({'id':run,'source':row,'manuscripts':{k:result[k] for k in PLATFORMS},'cover_brief':result['cover_brief'],'cover_sha256':sha(png),'deadline':deadline,'execution_day':self.kst(),'rehearsal':collection_day!=self.kst()})
            self.move(run,'generating','review_required',packet=packet,png=png)
        except Exception as exc:
            self.move(run,'generating','stopped','quota' if isinstance(exc,Quota) else str(exc) if isinstance(exc,Blocked) else 'generation_uncertain')
        return run
    def revise(self,run,expected,manuscripts):
        # Only edits the three draft strings. The canonical source and cover stay fixed.
        if not valid_revision(manuscripts):raise Blocked('revision_format')
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE')
            current=c.execute('SELECT status,packet FROM runs WHERE id=?',(run,)).fetchone()
            if not current or current[0]!='review_required' or sha(current[1])!=expected:raise Blocked('revision_stale')
            draft=json.loads(current[1])
            if self.clock()>=draft['deadline'] or draft['execution_day']!=self.kst():raise Blocked('review_expired')
            draft['draft_sha256']=draft.get('draft_sha256',expected)
            draft['manuscripts']=manuscripts
            revised=j(draft)
            c.execute('UPDATE runs SET packet=? WHERE id=?',(revised,run))
            c.commit()
        return sha(revised)
    def review(self,run,scope,packet_sha, *, decision):
        """Internal owner-only caller; never route this method through the evaluation UI."""
        row=self.one(run)
        if not row or row[0]!='review_required' or scope not in ('content','image') or decision!='approve' or sha(row[1])!=packet_sha:
            raise Blocked('review_binding')
        return self.signature(run,scope,packet_sha)
    def signature(self,run,scope,packet_sha):
        return hmac.new(self.key,j([run,scope,packet_sha]),hashlib.sha256).hexdigest()
    def save(self,run,reviews):
        row=self.one(run)
        if not row or row[0]!='review_required' or not isinstance(reviews,dict) or set(reviews)!= {'content','image'}:raise Blocked('approval_required')
        raw,png=row[1:3]
        packet=json.loads(raw)
        if packet['deadline']<=self.clock() or packet['execution_day']!=self.kst():raise Blocked('review_expired')
        if sha(png)!=packet['cover_sha256']:raise Blocked('packet_changed')
        for scope,key in reviews.items():
            if not isinstance(key,str) or not hmac.compare_digest(self.signature(run,scope,sha(raw)),key):raise Blocked('review_binding')
        self.move(run,'review_required','writing')
        try:
            # Google adapter must use this operation ID as its unique idempotency key.
            self.google.write(run,raw,png)
            returned_raw,returned_png=self.google.readback(run)
            if returned_raw!=raw or returned_png!=png:raise Blocked('google_mismatch')
            self.move(run,'writing','verified')
        except Exception as exc:
            self.move(run,'writing','stopped','quota' if isinstance(exc,Quota) else str(exc) if isinstance(exc,Blocked) else 'write_uncertain')
        return self.one(run)[0]
