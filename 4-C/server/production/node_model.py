"""Local-only Node-RED model call entry. The browser cannot reach this listener."""
import base64,io,json,re
from urllib.request import Request,build_opener,ProxyHandler
from urllib.error import HTTPError
from PIL import Image
from google_writer import NoRedirect
from pipeline import Blocked,Quota
class NodeModel:
    def __init__(self,port,secret):
        if not 1024<port<65536 or not re.fullmatch(r'[0-9a-f]{64}',secret):raise ValueError('local node settings')
        self.base=f'http://127.0.0.1:{port}/_aigo/provider/'
        self.secret=secret
    def ask(self,kind,record,brief,request_id):
        b=json.dumps({'source':record,'cover_brief':brief,'request_id':request_id},ensure_ascii=False).encode()
        req=Request(self.base+kind,data=b,headers={'Content-Type':'application/json','Authorization':'Bearer '+self.secret})
        try:
            with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=160) as r:
                raw=r.read(11_000_001)
                if len(raw)>11_000_000:raise Blocked('provider_too_large')
                return json.loads(raw)
        except HTTPError as e:
            if e.code==429:raise Quota() from None
            try:
                with e: detail=json.loads(e.read(1024))
                reason=detail.get('error') if isinstance(detail,dict) else None
            except (ValueError,OSError):reason=None
            known=('contract','source','image_brief','provider_rejected','mime','size',
                   'outcome_unknown','manuscript_format','output_contract','blocked')
            tag=reason if reason in known else 'response_rejected'
            raise Blocked('provider_'+kind+'_'+tag) from None
        except (TimeoutError,OSError,ValueError):raise Blocked('provider_'+kind+'_transport_or_response') from None
    def write(self,row,request_id):
        return self.ask('text',row,None,request_id)
    def cover(self,brief,row,request_id):
        try:
            p=base64.b64decode(self.ask('cover',row,brief,request_id)['png'],validate=True)
            if len(p)>8_000_000:raise ValueError()
            with Image.open(io.BytesIO(p)) as a:
                if a.format!='PNG' or a.width!=a.height or not 512<=a.width<=2048 or a.n_frames!=1:raise ValueError()
                a.verify()
            with Image.open(io.BytesIO(p)) as a:a.load()
            return p
        except (ValueError,KeyError,TypeError,OSError) as e:
            raise Blocked('png_decode_failed') from None
