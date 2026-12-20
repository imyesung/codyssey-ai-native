import unittest, tempfile, sys
from pathlib import Path
from pipeline import Pipeline,j,sha
from google_writer import GoogleWriter,RunGoogle
from test_google_writer import Fake,S,F
D='2026-12-20'; T=1797734400
class FakeService(Fake):
 def __call__(self,method,url,*args,**kw):
  if '/values/' in url:
   name=url.split('/values/')[1].split('%21')[0]
   return {'values':next(v for sid,v in self.sheets.items() if GoogleWriter.label(self.slot)==name and sid==GoogleWriter.key(self.slot))}
  return super().__call__(method,url,*args,**kw)
class Provider:
 def __init__(self): self.calls=[]
 def write(self,row,request_id):
  self.calls.append(request_id);return {'ig':'글 하나','blog':'글 둘','x':'글 셋','cover_brief':'paper and pencil'}
 def cover(self,detail,row,request_id):
  self.calls.append(request_id);return b'\x89PNG\r\n\x1a\nmock'
class LiveTest(unittest.TestCase):
 def test_complete_and_no_replay_across_restarts(self):
  a={'id':'msit-3188119','collection_day':D,'published':D,'title':'Test','body':'Synthetic test','url':'https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188119'}
  a['sha256']=sha(j(a));m={a['id']:a}
  sh=FakeService();n=Provider()
  sh.slot=sha(j({'day':D,'deadline':T+600}))
  with tempfile.TemporaryDirectory() as d:
   def wrap(filename):
    g=RunGoogle(GoogleWriter(sh,S,F))
    return Pipeline(Path(d)/filename,m,n,g,b'R'*32,b'G'*32,clock=lambda:T,kst=lambda:D,durable_claim=g)
   p=wrap('first.db')
   gate=p.issue(D,T+600);run=p.generate(a['id'],D,gate=gate,deadline=T+600)
   status,raw,png,_=p.one(run); self.assertEqual(status,'review_required')
   self.assertEqual(len(sh.images),0)
   approvals={k:p.review(run,k,sha(raw),decision='approve') for k in ('content','image')}
   self.assertEqual(p.save(run,approvals),'verified')
   p2=wrap('replacement.db'); same=p2.generate(a['id'],D,gate=gate,deadline=T+600)
   self.assertEqual(p2.one(same)[3],'claim_uncertain')
   self.assertEqual(len(n.calls),2)
if __name__=='__main__':unittest.main()
