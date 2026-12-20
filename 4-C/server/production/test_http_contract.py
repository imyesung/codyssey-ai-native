import json, tempfile, time, threading, unittest, http.client
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from pipeline import day,j,sha
from live_server import make_handler
from test_google_writer import Fake,F,S
from google_writer import GoogleWriter
from test_live_integration import Provider
class Smoke(unittest.TestCase):
 def test_browser_to_owner_review_then_saved_result(self):
  t=day(); deadline=int(time.time())+599
  row={'id':'msit-3188119','collection_day':t,'published':t,'title':'Test','body':'Synthetic source','url':'https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=3188119'}
  row['sha256']=sha(j(row))
  class OAuth:
   def token(self):return 'test'
   def start(self):return ('https://accounts.google.com/o/oauth2/v2/auth?state=test&scope=test','nonce')
  slot=sha(j({'day':t,'deadline':deadline}))
  class FixedFake(Fake):
   file_create_attempts=0
   def __call__(self,method,url,*args,**kw):
    if method=='POST' and url.startswith('/drive/v3/files?'):self.file_create_attempts+=1
    if '/values/' in url:return {'values':self.sheets[GoogleWriter.key(slot)]}
    return super().__call__(method,url,*args,**kw)
  fake=FixedFake();provider=Provider()
  owner='c'*64; origin='https://test.github.io'
  cfg={'frontend':origin,'owner':owner,'review':b'T'*32,'gate':b'Q'*32,'deadline':deadline,'folder':F,'sheet':S}
  with tempfile.TemporaryDirectory() as tmp,patch('live_server.GoogleHTTP',return_value=fake):
   svc=ThreadingHTTPServer(('127.0.0.1',0),make_handler(cfg,OAuth(),provider,Path(tmp)/'draft.db',{row['id']:row}))
   thread=threading.Thread(target=svc.serve_forever,daemon=True);thread.start()
   def req(method,path,token=None,body=None):
    c=http.client.HTTPConnection('127.0.0.1',svc.server_port,timeout=4)
    headers={'Origin':origin}
    if token:headers['Authorization']='Bearer '+token
    if body is not None:headers['Content-Type']='application/json'
    try:
     c.request(method,path,None if body is None else json.dumps(body),headers=headers);response=c.getresponse()
     data=response.read()
     return response.status, json.loads(data) if method!='OPTIONS' and (response.getheader('Content-Type') or '').startswith('application/json') else data
    finally:c.close()
   try:
    code=req('POST','/owner/google/link',owner,{})[1]['code']
    c=http.client.HTTPConnection('127.0.0.1',svc.server_port,timeout=4)
    c.request('POST','/owner/google/connect','code='+code,headers={'Content-Type':'application/x-www-form-urlencoded'})
    ro=c.getresponse(); html=ro.read(); c.close()
    self.assertEqual(ro.status,200); self.assertIn(b'Google',html);self.assertIn(b'&amp;scope=',html)
    self.assertIn('HttpOnly',ro.getheader('Set-Cookie')); self.assertIsNone(ro.getheader('Location'))
    self.assertEqual(req('POST','/owner/google/activate',owner,{})[0],200)
    self.assertFalse(fake.images)
    self.assertEqual(fake.file_create_attempts,0)
    gate=req('POST','/owner/gate',owner,{})[1]['code']
    data={'article_id':row['id'],'collection_day':t}
    status,x=req('POST','/api/run',gate,data);self.assertEqual(status,202)
    job=x['job']
    self.assertEqual(req('POST','/api/run',gate,data)[0],409)
    for _ in range(25):
     status,r=req('GET','/owner/review/'+job,owner)
     if status==200:break
     time.sleep(.02)
    self.assertEqual(status,200)
    self.assertEqual(req('GET','/owner/review/'+job,gate)[0],403)
    self.assertEqual(req('GET','/api/cover/'+job,gate)[0],404)
    self.assertFalse(fake.images)
    old={'content':req('POST','/owner/approval/'+job,owner,{'scope':'content','sha256':r['sha256'],'decision':'approve'})[1]['approval'],
         'image':req('POST','/owner/approval/'+job,owner,{'scope':'image','sha256':r['sha256'],'decision':'approve'})[1]['approval']}
    revised={'ig':'검수 문장. '+' '.join('#태그'+str(i) for i in range(10)),
             'blog':'\n\n'.join('## '+x+'\n'+('확인한 내용입니다. '*19) for x in ('행사','표창','계획')),
             'x':'확인한 사실만 적었다.'}
    args={'expected_sha256':r['sha256'],'manuscripts':revised}
    self.assertEqual(req('POST','/owner/revise/'+job,gate,args)[0],403)
    self.assertEqual(req('POST','/owner/revise/'+job,owner,args)[0],200)
    self.assertEqual(req('POST','/owner/revise/'+job,owner,args)[0],409)
    self.assertEqual(req('POST','/owner/save/'+job,owner,old)[0],409)
    r=req('GET','/owner/review/'+job,owner)[1]
    self.assertEqual(r['packet']['manuscripts'],revised)
    approvals={}
    for k in ('content','image'):
     name='approval'
     approvals[k]=req('POST',f'/owner/{name}/{job}',owner,{'scope':k,'sha256':r['sha256'],'decision':'approve'})[1]['approval']
    self.assertEqual(req('POST','/owner/save/'+job,owner,approvals)[1]['phase'],'verified')
    self.assertEqual(req('GET','/api/job/'+job,gate)[1]['mode'],'live')
    self.assertEqual(req('GET','/api/cover/'+job,gate)[0],200)
   finally:svc.shutdown();svc.server_close();thread.join()
