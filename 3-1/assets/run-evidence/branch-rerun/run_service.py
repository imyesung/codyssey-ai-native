# Branch test harness used on 2026-12-03 for the review and error paths.
# Copied from the Codex session log of that run. Only the local Node.js path is replaced.
# It starts a fixed-answer HTTP server on 127.0.0.1 and runs Node-RED with READER_URL pointing at it.
#   clip02: A -> downhill, B -> uphill   => review
#   clip05: every A request -> HTTP 503   => one retry, then error
# The clip01 (agree) run used a copy with three replacements: accepted tags clip01/a and clip01/b,
# status always 200, and direction 'downhill' for both A and B.

import collections, datetime, json, os, signal, socket, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

base = Path(__file__).resolve().parent
node = '/path/to/node'
local_host = '127.0.0.1'
def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()
counts = collections.Counter()
class Fixture(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            if self.path != '/v1/chat/completions': raise ValueError(self.path)
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            tag = body['messages'][0]['content']
            if tag not in ('Synthetic fixture: clip02/a','Synthetic fixture: clip02/b','Synthetic fixture: clip05/a'):
                raise ValueError('Unexpected sample or phase')
            sample, phase = tag.split(': ')[1].split('/')
            assert body['model']=='qwen3-vl:2b-instruct'
            counts[sample,phase] += 1
            status = 503 if sample=='clip05' else 200
            if status==503:
                reply = {'error':{'message':'Synthetic 503'}}
            else:
                answer={'direction':{'a':'downhill','b':'uphill'}[phase], 'frames':[1,2], 'evidence':'Synthetic response. No visual observation.'}
                reply = {'model':body['model'],'choices':[{'message':{'role':'assistant','content':json.dumps(answer)}}]}
            event = {'at':now(),'sample_id':sample,'phase':phase,'attempt':counts[sample,phase],'status':status,'server':'local-fixed-fixture','peer':self.client_address[0]}
            with (base/'proof/http-events.jsonl').open('a') as output: output.write(json.dumps(event)+'\n')
        except Exception as e:
            status, reply = 400, {'error':str(e)}
        response = json.dumps(reply).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(response)))
        self.end_headers()
        self.wfile.write(response)
    def log_message(self,*args):
        pass

with ThreadingHTTPServer((local_host,0),Fixture) as http:
    fixture_port = http.server_address[1]
    thread = threading.Thread(target=http.serve_forever,daemon=True)
    thread.start()
    with socket.socket() as probe:
        probe.bind((local_host,0))
        nr_port = probe.getsockname()[1]
    settings = {
        'uiHost':local_host,'uiPort':nr_port,'flowFile':'flows.json','credentialSecret':False,
        'functionExternalModules':True,'diagnostics':{'enabled':False,'ui':False},
        'telemetry':{'enabled':False,'updateNotification':False},
        'externalModules':{'autoInstall':False,'palette':{'allowInstall':False,'allowUpload':False},'modules':{'allowInstall':False,'allowList':['fs']}},
        'editorTheme':{'tours':False,'projects':{'enabled':False},'palette':{'catalogues':[]}},
        'logging':{'console':{'level':'info','metric':False,'audit':False}}
    }
    settings_path=base/'nr-state/settings.js'
    settings_path.write_text('module.exports = '+json.dumps(settings,indent=2)+';\n')
    env={**os.environ,'NO_PROXY':'127.0.0.1,localhost','no_proxy':'127.0.0.1,localhost','READER_URL':f'http://{local_host}:{fixture_port}/v1/chat/completions','STONE_RESULTS':str(base/'out'),'READER_MODEL':'qwen3-vl:2b-instruct','READER_REV':'afc393e3572c'}
    command=[node,str(base/'node_modules/node-red/red.js'),'--settings',str(settings_path),'--userDir',str(base/'nr-state')]
    with (base/'proof/node-red.log').open('w') as log:
        process = subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=env,cwd=base)
        (base/'proof/runtime.json').write_text(json.dumps({'node_red_version':'5.0.10','node_version':subprocess.check_output([node,'-v'],text=True).strip(),'nr_pid':process.pid,'helper_pid':os.getpid(),'fixture_port':fixture_port,'editor_url':f'http://{local_host}:{nr_port}/','fixture_url':env['READER_URL'],'started_at':now()},indent=2)+'\n')
        def stop(sig,frame):
            raise KeyboardInterrupt
        signal.signal(signal.SIGTERM,stop)
        try:
            print('Node-RED isolated editor starting:',nr_port,'fixture:',fixture_port,flush=True)
            sys.exit(process.wait())
        except KeyboardInterrupt:
            print('Shutting down only this Node-RED and fixture',flush=True)
        finally:
            if process.poll() is None:
                process.terminate()
                try: process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    process.kill(); process.wait(timeout=5)
            http.shutdown()
            (base/'proof/service-stop.json').write_text(json.dumps({'at':now(),'node_red_pid':process.pid,'node_red_exit_code':process.returncode,'fixture_closed':True},indent=2)+'\n')
