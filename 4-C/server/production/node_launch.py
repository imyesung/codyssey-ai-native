import json,os,subprocess,time,contextlib,re,secrets,socket
from pathlib import Path
from node_model import NodeModel
@contextlib.contextmanager
def node(root,outer,key=None):
    key=key if key is not None else os.environ.get('CODY_COPA_KEY','')
    if not re.fullmatch(r'[A-Za-z0-9_.~-]{12,400}',key): raise RuntimeError('education key required')
    node_root=Path(root).resolve()
    child_dir=outer/'node-red';child_dir.mkdir(mode=0o700)
    provider=Path(__file__).resolve().parent/'provider.cjs'
    secret=secrets.token_hex(32)
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    z='a100000000000100'; input_id='a100000000000101'; fn='a100000000000102'; response='a100000000000103'
    logic="""const kind=msg.req.params.kind;const a=msg.req.headers.authorization;
if(!['text','cover'].includes(kind)||a!==('Bearer '+env.get('LOCAL_NODE_BEARER'))){msg.statusCode=403;msg.payload={error:'blocked'};return msg;}
const p=msg.payload;
const r=await global.get('provider').call(kind,p,env.get('CODY_COPA_KEY'),true);
msg.statusCode=r.status;msg.payload=r.body;delete msg.headers;return msg;"""
    flows=[{'id':z,'type':'tab','label':'AIGO live providers'},{'id':input_id,'type':'http in','z':z,'name':'4-C provider','url':'/_aigo/provider/:kind','method':'post','x':110,'y':120,'wires':[[fn]]},{'id':fn,'type':'function','z':z,'name':'교육 키로만 생성','func':logic,'outputs':1,'timeout':155,'x':350,'y':120,'wires':[[response]]},{'id':response,'type':'http response','z':z,'name':'검증된 응답만','x':590,'y':120,'wires':[]}]
    (child_dir/'flows.json').write_text(json.dumps(flows),encoding='utf-8')
    (child_dir/'settings.js').write_text('module.exports={uiHost:"127.0.0.1",httpAdminRoot:false,disableEditor:true,logging:{console:{level:"fatal",metrics:false,audit:false}},functionGlobalContext:{provider:require('+json.dumps(str(provider))+')}};')
    environ={k:os.environ[k] for k in ('PATH','HOME','NODE_EXTRA_CA_CERTS','SSL_CERT_FILE') if k in os.environ}
    environ.update(CODY_COPA_KEY=key,LOCAL_NODE_BEARER=secret)
    child=subprocess.Popen(['node',str(node_root/'node_modules/node-red/red.js'),'--no-telemetry','--userDir',str(child_dir),'--settings',str(child_dir/'settings.js'),'--port',str(port),'flows.json'],cwd=node_root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=environ)
    try:
        for _ in range(100):
            if child.poll() is not None:raise RuntimeError('Node-RED failed')
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=.3):break
            except OSError:time.sleep(.2)
        else:raise RuntimeError('Node-RED timed out')
        yield NodeModel(port,secret)
    finally:
        child.terminate()
        try:child.wait(timeout=5)
        except subprocess.TimeoutExpired:child.kill();child.wait()
