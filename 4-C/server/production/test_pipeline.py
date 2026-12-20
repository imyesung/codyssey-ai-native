import json,tempfile,unittest
from pathlib import Path
from pipeline import Pipeline,Blocked,Quota,j,sha

DAY='2026-12-20'
PNG=(Path(__file__).resolve().parent.parent/'docs/mock-cover.png').read_bytes()
SOURCE={'id':'msit-3188122','collection_day':DAY,'published':DAY,'title':'synthetic test only','body':'synthetic fixture body not an official statement','url':'https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188122'}

class Fake:
    def __init__(self):self.calls=[];self.values={};self.fail=''
    def write(self,*args,request_id=None):
        if request_id:
            self.calls.append(request_id)
            if self.fail=='quota':raise Quota()
            return dict(ig='ig',blog='blog',x='x',cover_brief='test only')
        run,*values=args
        self.calls.append('google:'+run)
        if self.fail=='unknown':raise TimeoutError()
        self.values[run]=tuple(values)
    def cover(self,brief,row,request_id):self.calls.append(request_id);return PNG
    def readback(self,run):
        raw,png=self.values[run]
        return (raw,png+b'_') if self.fail=='mismatch' else (raw,png)

class Test(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.addCleanup(self.d.cleanup)
        self.f=Fake();self.now=100
        self.row={**SOURCE,'sha256':sha(j(SOURCE))}
        self.p=self.reopen()
    def reopen(self):return Pipeline(Path(self.d.name)/'state.sqlite',{'msit-3188122':self.row},self.f,self.f,b'z'*32,b'g'*32,clock=lambda:self.now,kst=lambda:DAY,local_test=True)
    def run_case(self):return self.p.generate('msit-3188122',DAY,gate=self.p.issue(DAY,300),deadline=300)
    def approvals(self,r):return {k:self.p.review(r,k,sha(self.p.one(r)[1]),decision='approve') for k in ('content','image')}
    def test_happy_path_stable_replay(self):
        r=self.run_case();self.assertEqual(self.p.one(r)[0],'review_required')
        self.assertEqual(self.f.calls,[r+':text',r+':cover'])
        with self.assertRaisesRegex(Blocked,'approval_required'):self.p.save(r,{})
        signed=self.approvals(r)
        with self.assertRaisesRegex(Blocked,'review_binding'):self.p.save(r,{'content':signed['image'],'image':signed['content']})
        self.p=self.reopen()
        with self.assertRaisesRegex(Blocked,'claimed'):self.run_case()
        self.assertEqual(self.p.save(r,signed),'verified')
        with self.assertRaisesRegex(Blocked,'approval_required'):self.p.save(r,signed)
        self.assertEqual(self.f.calls,[r+':text',r+':cover','google:'+r])
    def test_bad_source(self):
        self.row['url']=self.row['url'].replace('www.msit.go.kr','unknown.example')
        with self.assertRaisesRegex(Blocked,'source_url'):self.run_case()
        self.assertFalse(self.f.calls)
    def test_unsigned_or_modified_gate(self):
        with self.assertRaisesRegex(Blocked,'evaluation_window'):
            self.p.generate('msit-3188122',DAY,gate='a'*64,deadline=300)
        with self.assertRaisesRegex(Blocked,'evaluation_window'):
            self.p.generate('msit-3188122',DAY,gate=self.p.issue(DAY,300),deadline=301)
        self.assertFalse(self.f.calls)
    def test_claim_timeout_stops_before_generation(self):
        class Claim:
            def claim(self,*args):raise TimeoutError()
        self.p.durable_claim=Claim()
        r=self.run_case()
        self.assertEqual(self.p.one(r)[::3],('stopped','claim_uncertain'))
        self.assertFalse(self.f.calls)
    def test_new_process_requires_durable_claim(self):
        with self.assertRaisesRegex(ValueError,'durable'):
            Pipeline(Path(self.d.name)/'new.sqlite',{},self.f,self.f,b'a'*32,b'b'*32)
    def test_quota(self):
        self.f.fail='quota';r=self.run_case()
        self.assertEqual(self.p.one(r)[::3],('stopped','quota'))
        self.assertEqual(self.f.calls,[r+':text'])
    def test_mismatch_and_no_retry(self):
        r=self.run_case();self.f.fail='mismatch';signed=self.approvals(r)
        self.assertEqual(self.p.save(r,signed),'stopped')
        self.assertEqual(self.p.one(r)[3],'google_mismatch')
        with self.assertRaisesRegex(Blocked,'approval_required'):self.p.save(r,signed)
    def test_unknown_and_no_retry(self):
        r=self.run_case();self.f.fail='unknown';signed=self.approvals(r)
        self.assertEqual(self.p.save(r,signed),'stopped')
        self.assertEqual(self.p.one(r)[3],'write_uncertain')
        with self.assertRaisesRegex(Blocked,'approval_required'):self.p.save(r,signed)
    def test_new_state_is_not_old_or_expired_approval(self):
        r=self.run_case();signed=self.approvals(r)
        self.now=300
        with self.assertRaisesRegex(Blocked,'review_expired'):self.p.save(r,signed)
        self.assertEqual(self.f.calls,[r+':text',r+':cover'])
if __name__=='__main__':unittest.main()
