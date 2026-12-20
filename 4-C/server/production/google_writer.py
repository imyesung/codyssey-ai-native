"""AIGO private Google writer. A drive.file access token, never an account-wide token.
Use only app-created or user-selected destinations. No automatic retries or appends.
"""
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
import base64, hashlib, json, re, secrets
class WriterError(RuntimeError): pass

def digest(b): return hashlib.sha256(b).hexdigest()
def enc(o): return json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()
def valid(v, regex):
    return isinstance(v,str) and re.fullmatch(regex,v) is not None

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): return None

class GoogleHTTP:
    def __init__(self,token):
        if not valid(token,r'[A-Za-z0-9._~-]{20,4096}'): raise WriterError('invalid_access_token')
        self.token=token
        self.opener=build_opener(NoRedirect())
    def __call__(self,method,path,data=None,ctype='application/json',raw=False):
        if not path.startswith(('/v4/spreadsheets/','/drive/v3/','/upload/drive/v3/')):
            raise WriterError('invalid_google_path')
        host='https://sheets.googleapis.com' if path.startswith('/v4/spreadsheets/') else 'https://www.googleapis.com'
        req=Request(host+path,data=data,method=method,
                    headers={'Authorization':'Bearer '+self.token,'Content-Type':ctype,'Accept-Encoding':'identity'})
        try:
            with self.opener.open(req,timeout=25) as r:
                b=r.read(8_001_000)
                if len(b)>8_000_000: raise WriterError('response_too_large')
                return b if raw else json.loads(b)
        except HTTPError as e: raise WriterError('google_http_'+str(e.code)) from None
        except (URLError,TimeoutError,OSError,ValueError): raise WriterError('google_write_or_read_uncertain') from None

class GoogleWriter:
    def __init__(self,request,spreadsheet,folder):
        if any(not valid(v,r'[A-Za-z0-9_-]{15,160}') for v in (spreadsheet,folder)): raise WriterError('invalid_destination')
        self.request,self.sid,self.folder=request,spreadsheet,folder
        self.base='/v4/spreadsheets/'+spreadsheet
    def require_private_target(self):
        for fid,mime in ((self.sid,'application/vnd.google-apps.spreadsheet'),(self.folder,'application/vnd.google-apps.folder')):
            r=self.request('GET','/drive/v3/files/'+fid+'?'+urlencode({'fields':'id,mimeType,parents,trashed,permissions(type,role)'}))
            if r.get('id')!=fid or r.get('mimeType')!=mime or r.get('trashed') is not False: raise WriterError('target_type')
            if (fid==self.sid and r.get('parents')!=[self.folder]) or r.get('permissions')!=[{'type':'user','role':'owner'}]: raise WriterError('target_not_owner_only')
    @staticmethod
    def key(run):
        if not valid(run,r'[0-9a-f]{48}|[0-9a-f]{64}'): raise WriterError('run_id')
        return (int(run[:8],16)&0x7fffffff) or 1
    @staticmethod
    def label(run): return '4C_'+run[:32]
    @staticmethod
    def update(sheet_id,rows,start=0):
        return {'updateCells':{'start':{'sheetId':sheet_id,'rowIndex':start,'columnIndex':0},
           'rows':[{'values':[{'userEnteredValue':{'stringValue':s}} for s in row]} for row in rows],
           'fields':'userEnteredValue'}}
    def batch(self,requests):
        return self.request('POST',self.base+':batchUpdate',enc({'requests':requests}))
    def reserve(self,slot,run):
        """Before a provider call. Atomic creation, no read-then-write window.
        Any conflict, non-success or ambiguous response stops the run.
        """
        ident=self.key(slot); self.key(run)
        self.require_private_target()
        resp=self.batch([{'addSheet':{'properties':{'sheetId':ident,'title':self.label(slot),'gridProperties':{'rowCount':24,'columnCount':2}}}},
                         self.update(ident,[['operation',run],['state','claimed']])])
        if resp.get('replies',[{}])[0].get('addSheet',{}).get('properties',{}).get('sheetId')!=ident: raise WriterError('reservation_uncertain')
    def cells(self,slot):
        self.key(slot)
        path=self.base+'/values/'+quote(self.label(slot)+'!A1:B24',safe='')+'?valueRenderOption=UNFORMATTED_VALUE'
        vals=self.request('GET',path).get('values',[])
        if not isinstance(vals,list) or any(not isinstance(x,list) or len(x)!=2 or any(not isinstance(t,str) for t in x) for x in vals):raise WriterError('invalid_saved_cells')
        result=dict(vals)
        if len(vals)!=len(result):raise WriterError('duplicate_saved_cells')
        return result
    def cover_upload(self,run,png):
        r=self.request('GET','/drive/v3/files/generateIds?count=1&space=drive')
        ids=r.get('ids',[])
        if len(ids)!=1 or not valid(ids[0],r'[A-Za-z0-9_-]{15,160}'):raise WriterError('image_id')
        fid=ids[0]
        metadata={'id':fid,'name':'4-C_'+run+'.png','mimeType':'image/png','parents':[self.folder],
                  'appProperties':{'aigo_run':run,'aigo_sha256':digest(png)}}
        boundary='aigo_'+secrets.token_hex(16)
        body=(('--'+boundary+'\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n').encode()+enc(metadata)+
              ('\r\n--'+boundary+'\r\nContent-Type: image/png\r\n\r\n').encode()+png+('\r\n--'+boundary+'--\r\n').encode())
        rc=self.request('POST','/upload/drive/v3/files?uploadType=multipart&fields=id,mimeType,parents',body,'multipart/related; boundary='+boundary)
        if rc.get('id')!=fid or rc.get('mimeType')!='image/png' or rc.get('parents')!=[self.folder]: raise WriterError('image_location')
        return fid
    def write_at(self,slot,run,packet,png):
        self.require_private_target(); current=self.cells(slot)
        if current!={'operation':run,'state':'claimed'}: raise WriterError('operation_not_claimed_or_already_written')
        p=json.loads(packet)
        if p['id']!=run or p['cover_sha256']!=digest(png) or not png.startswith(b'\x89PNG\r\n\x1a\n') or len(png)>8_000_000:raise WriterError('packet_image_mismatch')
        b64=base64.b64encode(packet).decode(); parts=[b64[i:i+32000] for i in range(0,len(b64),32000)]
        if len(parts)>16:raise WriterError('packet_size')
        cover=self.cover_upload(run,png)
        rows=[['state','saved'],['cover',cover],['packet_sha256',digest(packet)],['cover_sha256',digest(png)],
              ['instagram',p['manuscripts']['ig']],['blog',p['manuscripts']['blog']],['x',p['manuscripts']['x']]]
        rows.extend((f'packet_{i}',x) for i,x in enumerate(parts))
        self.batch([self.update(self.key(slot),rows,start=1)])
    def readback_at(self,slot,run):
        rows=self.cells(slot)
        if rows.get('operation')!=run or rows.get('state')!='saved':raise WriterError('not_saved')
        names=sorted((k for k in rows if re.fullmatch(r'packet_\d+',k)),key=lambda k:int(k[7:]))
        if names!=[f'packet_{i}' for i in range(len(names))] or not names:raise WriterError('packet_parts')
        packet=base64.b64decode(''.join(rows[k] for k in names),validate=True)
        if digest(packet)!=rows['packet_sha256']:raise WriterError('packet_readback_mismatch')
        p=json.loads(packet)
        if any(rows.get(cell)!=p['manuscripts'][key] for key,cell in [('ig','instagram'),('blog','blog'),('x','x')]):raise WriterError('visible_cells_mismatch')
        f=rows['cover']
        if not valid(f,r'[A-Za-z0-9_-]{15,160}'):raise WriterError('invalid_cover_id')
        png=self.request('GET','/drive/v3/files/'+f+'?alt=media',raw=True)
        if digest(png)!=rows['cover_sha256'] or digest(png)!=p['cover_sha256']:raise WriterError('image_readback_mismatch')
        return packet,png

class RunGoogle:
    def __init__(self,writer):
        self.writer=writer
        self.slots={}
    def claim(self,slot,run,collection_day,article_id):
        self.writer.reserve(slot,run)
        self.slots[run]=slot
        return True
    def write(self,run,packet,png):
        if run not in self.slots: raise WriterError('no_local_claim')
        self.writer.write_at(self.slots[run],run,packet,png)
    def readback(self,run):
        if run not in self.slots: raise WriterError('no_local_claim')
        return self.writer.readback_at(self.slots[run],run)
