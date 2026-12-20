import unittest, json, hashlib
from urllib.parse import urlsplit,unquote
from email.parser import BytesParser
from google_writer import GoogleWriter, WriterError, RunGoogle, enc
S='S'*28; F='F'*28; I='I'*28; RUN='a'*48; SLOT='f'*64
PNG=b'\x89PNG\r\n\x1a\n' + b'test bytes'
P=enc({'id':RUN,'manuscripts':{'ig':'인스타그램','blog':'=HYPERLINK("잠금")','x':'짧은 글'},'cover_sha256':hashlib.sha256(PNG).hexdigest()})
class Fake:
 def __init__(self): self.sheets={}; self.images={}; self.public=False
 def __call__(self,method,url,data=None,ctype=None,raw=False):
  path=urlsplit(url).path
  if path.endswith('/generateIds'):return {'ids':[I]}
  if path.startswith('/upload/'):
   msg=BytesParser().parsebytes(('Content-Type: '+ctype+'\r\n\r\n').encode()+data)
   a,b=list(msg.walk())[1:]; meta=json.loads(a.get_payload(decode=True)); assert meta['parents']==[F]
   self.images[I]=b.get_payload(decode=True)
   return {k:meta[k] for k in ('id','mimeType','parents')}
  if path.startswith('/drive/'):
   if raw:return self.images[path.split('/')[-1]]
   fid=path.split('/')[-1]
   return {'id':fid,'mimeType':'application/vnd.google-apps.'+('spreadsheet' if fid==S else 'folder'),'parents':[F],'trashed':False,'permissions':[{'type':'anyone','role':'reader'}] if self.public else [{'type':'user','role':'owner'}]}
  if path.endswith(':batchUpdate'):
   ops=json.loads(data)['requests']; replies=[]; new=dict(self.sheets)
   for op in ops:
    if 'addSheet' in op:
     p=op['addSheet']['properties']; sid=p['sheetId']
     if sid in new: raise WriterError('duplicate_tab')
     new[sid]=[]; replies.append({'addSheet':{'properties':p}})
    else:
     u=op['updateCells']; sid=u['start']['sheetId']; idx=u['start']['rowIndex']
     rows=[[x['userEnteredValue']['stringValue'] for x in row['values']] for row in u['rows']]
     new[sid]=new[sid][:idx]+rows; replies.append({})
   self.sheets=new; return {'replies':replies}
  if '/values/' in path:
   assert unquote(path.split('/values/')[1]).endswith('!A1:B24')
   return {'values':self.sheets[GoogleWriter.key(SLOT)]}
  raise AssertionError(path)
class WriterTest(unittest.TestCase):
 def setUp(self):self.fake=Fake();self.g=GoogleWriter(self.fake,S,F)
 def test_complete(self):
  a=RunGoogle(self.g);self.assertTrue(a.claim(SLOT,RUN,'2026-12-20','msit-3188119'))
  a.write(RUN,P,PNG); self.assertEqual(a.readback(RUN),(P,PNG))
  self.assertEqual(self.g.cells(SLOT)['blog'],'=HYPERLINK("잠금")')
 def test_durable_claim(self):
  self.g.reserve(SLOT,RUN)
  with self.assertRaises(WriterError):GoogleWriter(self.fake,S,F).reserve(SLOT,RUN)
 def test_no_public_write(self):
  self.fake.public=True
  with self.assertRaises(WriterError):self.g.reserve(SLOT,RUN)
  self.assertFalse(self.fake.sheets)
 def test_readback_detects_tampering(self):
  self.g.reserve(SLOT,RUN); self.g.write_at(SLOT,RUN,P,PNG)
  self.fake.images[I]+=b'corruption'
  with self.assertRaises(WriterError):self.g.readback_at(SLOT,RUN)
 def test_does_not_duplicate(self):
  self.g.reserve(SLOT,RUN);self.g.write_at(SLOT,RUN,P,PNG)
  with self.assertRaises(WriterError):self.g.write_at(SLOT,RUN,P,PNG)
if __name__=='__main__':unittest.main()
