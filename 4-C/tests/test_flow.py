"""Runs the exported flow on localhost. No Google account, payment, or model is used."""
from harness import (
    UI, ROOT, Editor, Memory, Counter, Path, tempfile, serve, digest, sha, request,
    json, time, shutil
)
from harness import fixture
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import unittest

class LocalFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        d=Path(cls.tmp.name)
        # Keep the simulated image small. test_files.py checks the actual PNG and transfer hash.
        cls.mem=Memory((ROOT/'docs/주제입력.png').read_bytes())
        cls.svc=serve(cls.mem)
        cls.ed=Editor(ROOT,d/'editor',d/'node.log')
        cls.ed.aigo=d/'aigo'
        shutil.copytree(ROOT/'docs/aigo',cls.ed.aigo)
        cls.ed.start()
    @classmethod
    def tearDownClass(cls):
        cls.ed.close()
        for server in cls.svc:server.shutdown(); server.server_close()
        cls.tmp.cleanup()
    def setUp(self):
        self.mem.fault=''
        self.mem.failure=''
        self.mem.err.clear()
    def tearDown(self):
        self.assertEqual(self.mem.err,[])
    def result(self,topic,edition='1',tone='A',only=False,old=None):
        k=self.ed.submit(topic,edition,tone,only)
        return self.ed.wait(k,timeout=90,after=old)
    def verify(self,j):
        self.assertEqual(j.get('phase'),'done')
        self.assertFalse(j.get('problem'))
        self.assertEqual(j['hashes'],dict(ig=sha(j['ig']),blog=sha(j['blog']),x=sha(j['x']),png=digest(self.mem.art)))
        self.assertEqual(j['packet'],sha('\n'.join([j['key']]+[j['hashes'][a]for a in ['ig','blog','x','png']])))
        self.assertEqual(j['hashes']['png'],self.mem.files[j['coverId']]['sha256Checksum'])
        self.assertEqual(self.mem.grid[j['sheetId']]['values'][3][1],j['coverURL'])
        self.assertTrue(all(j[k]==1 for k in ['textCalls','imageCalls','pngWrites','sheetCreates','batches']))
        self.assertEqual(request('/cover/'+j['key'])[2],self.mem.art)
    def test_01_topic_only(self):
        self.assertIn('name="topic"',request()[2].decode())
        j=self.result('주제 하나',only=True)
        self.verify(j)
        screen=request('/job/'+j['key'])[2].decode()
        self.assertIn(j['x'],screen)
        self.assertNotIn('http-equiv="refresh"',screen)
        self.assertEqual((j['tagCount'],j['headingCount']),(10,3))
        self.assertGreaterEqual(j['bodyChars'],500)
        self.assertLessEqual(j['xChars']*2,280)
    def test_02_invalid_topic_and_version(self):
        prev=self.mem.calls.copy()
        for form in [{},{'topic':'  '},{'topic':'*'*101},{'topic':'=1+2'},{'topic':'https://example.org'},{'topic':'제목','tone':'C'},{'topic':'제목','edition':'-1'},{'topic':'가'*101}]:
            self.assertEqual(request('/run',form)[0],400)
        self.assertEqual(request('/run',{'topic':'다른 출처'},origin='https://example.invalid')[0],400)
        self.assertEqual(request('/cover/unknown')[0],404)
        self.assertEqual(self.mem.calls,prev)
    def test_03_same_edition_after_restart(self):
        a=self.result('  같은   주제 ')
        self.verify(a)
        self.ed.close();self.ed.start()
        count=self.mem.calls.copy()
        b=self.result('같은 주제',old=a['changed'])
        self.verify(b)
        self.assertEqual(count,self.mem.calls)
        for field in ('key','packet','hashes','coverId','sheetId'):
            self.assertEqual(a[field],b[field])
    def test_04_other_edition_preserved(self):
        a=self.result('두 회차','1')
        before=json.dumps(self.mem.grid[a['sheetId']],sort_keys=True)
        b=self.result('두 회차','2')
        self.verify(a);self.verify(b)
        self.assertNotEqual(a['key'],b['key'])
        self.assertNotEqual(a['sheetId'],b['sheetId'])
        self.assertEqual(before,json.dumps(self.mem.grid[a['sheetId']],sort_keys=True))
    def interrupted(self,kind):
        prev=self.mem.calls.copy()
        self.mem.failure=kind
        topic='저장 응답 유실 '+kind
        a=self.result(topic)
        self.assertTrue(a['problem'])
        self.assertEqual(a['phase'],{'png':'uploading','sheet':'creating','batch':'writing'}[kind])
        self.ed.close();self.ed.start()
        b=self.result(topic,old=a['changed'])
        self.verify(b)
        for f in ('key','hashes','packet','coverId','sheetId'):
            if f in a:self.assertEqual(a[f],b[f])
        self.assertEqual(self.mem.calls-prev,Counter(text=1,image=1,png=1,sheet=1,batch=1))
    def test_05_lost_png_reply(self):self.interrupted('png')
    def test_06_lost_spreadsheet_reply(self):self.interrupted('sheet')
    def test_07_lost_batch_reply(self):self.interrupted('batch')
    def test_08_wrong_drive_hash(self):
        a=self.result('표지 검사')
        self.mem.files[a['coverId']]['sha256Checksum']='f'*64
        count=self.mem.calls.copy()
        b=self.result('표지 검사',old=a['changed'])
        self.assertTrue(b.get('problem'))
        self.assertEqual(self.mem.calls,count)
    def test_09_changed_saved_text(self):
        a=self.result('다른 내용')
        self.mem.grid[a['sheetId']]['values'][4][1]='수정된 원고'
        count=self.mem.calls.copy()
        b=self.result('다른 내용',old=a['changed'])
        self.assertTrue(b.get('problem'))
        self.assertEqual(self.mem.calls,count)
        self.assertEqual(self.mem.grid[a['sheetId']]['values'][4][1],'수정된 원고')
    def test_10_reject_short_blog(self):self.reject('short')
    def test_11_reject_duplicate_tags(self):self.reject('tags')
    def test_12_reject_long_x(self):self.reject('long')
    def reject(self,fault):
        count=self.mem.calls.copy()
        self.mem.fault=fault
        a=self.result('불충분한 글 '+fault)
        self.assertTrue(a.get('problem'))
        self.assertEqual(self.mem.calls-count,Counter(text=2))
    def test_13_repair_format_once(self):
        self.mem.fault='fix'
        a=self.result('한 번 수정')
        self.assertEqual(a['phase'],'done')
        self.assertEqual((a['textCalls'],a['imageCalls']),(2,1))
    def test_14_reject_bad_image(self):
        count=self.mem.calls.copy()
        self.mem.fault='notpng'
        a=self.result('그림 형식')
        self.assertTrue(a.get('problem'))
        self.assertEqual(self.mem.calls-count,Counter(text=1,image=1))
    def test_15_ambiguous_generation_not_repeated(self):
        for stage in ['text','image']:
            self.mem.failure=stage
            topic='생성 응답 유실 '+stage
            a=self.result(topic)
            self.assertTrue(a.get('problem'))
            count=self.mem.calls.copy()
            b=self.result(topic,old=a['changed'])
            self.assertTrue(b.get('problem'))
            self.assertEqual(self.mem.calls,count)
    def test_16_duplicate_click(self):
        count=self.mem.calls.copy()
        reads=sum(p.endswith('!A1:B14') for m,p in self.mem.seen)
        k=self.ed.submit('연속으로 누르기')
        self.assertEqual(k,self.ed.submit('연속으로 누르기'))
        for _ in range(900):
            if sum(p.endswith('!A1:B14') for m,p in self.mem.seen)>=reads+3:break
            time.sleep(.1)
        self.assertEqual(sum(p.endswith('!A1:B14') for m,p in self.mem.seen),reads+3)
        self.verify(self.ed.wait(k))
        self.assertEqual(self.mem.calls-count,Counter(text=1,image=1,png=1,sheet=1,batch=1))
    def test_17_tone_and_time(self):
        a=self.result('말투 변경',tone='A')
        b=self.result('말투 변경',tone='B')
        self.assertNotEqual(a['key'],b['key'])
        self.assertNotEqual(a['packet'],b['packet'])
        self.verify(a);self.verify(b)
    def test_18_no_code_nodes(self):
        flow=json.loads((ROOT/'workflow.json').read_text())
        kinds={node['type']for node in flow}
        self.assertFalse(kinds.intersection({'function','exec','file','debug'}))
        self.assertTrue({'http in','http request','change','switch','hash','base64','subflow'}.issubset(kinds))
    def test_22_comparison(self):
        a=self.result('두 말투')
        self.assertTrue(a['comparison']['caption'] and a['comparison']['x'])
        self.assertNotEqual(a['comparison']['x'],a['x'])
    def test_21_x_in_korean(self):self.reject('english')
    def test_19_same_name_collision(self):
        self.mem.failure='png'
        a=self.result('이름 충돌')
        f=[v for v in self.mem.files.values() if v['name']==a['pngName']][0]
        self.mem.files['fakecopy01']=dict(f,id='fakecopy01')
        count=self.mem.calls.copy()
        b=self.result('이름 충돌',old=a['changed'])
        self.assertTrue(b.get('problem'))
        self.assertEqual(self.mem.calls,count)
    def test_20_default_local(self):
        self.ed.close()
        old=self.ed.mode
        try:
            self.ed.mode=''
            self.ed.start()
            count=self.mem.calls.copy()
            a=self.result('기본 설정')
            self.assertEqual(a['phase'],'preview')
            self.assertEqual(self.mem.calls-count,Counter(text=1,image=1))
        finally:
            self.ed.close()
            self.ed.mode=old
            self.ed.start()
    def test_23_aigo_links_and_frozen_video(self):
        self.assertIn('action="/4c/today"',request()[2].decode())
        j=self.ed.wait(self.ed.submit_aigo())
        self.verify(j)
        article=j['article']
        snap=json.loads((self.ed.aigo/'today.json').read_text())['edition']
        self.assertEqual(j['topic'],snap['headline'])
        movie=(self.ed.aigo/snap['videoUrl']).read_bytes()
        self.assertEqual(article['videoSHA256'],digest(movie))
        order=['day','articleId','sourceDate','sourceURL','headline','deck','body','videoSHA256']
        self.assertEqual(article['digest'],sha(json.dumps([article[t] for t in order[:-2]]+article['body']+[article['videoSHA256']],ensure_ascii=False,separators=(',',':'))))
        identity=['4-C/v3','mock',self.ed.folder,j['topic'],'1','A',article['digest']]
        self.assertEqual(j['key'],sha(json.dumps(identity,ensure_ascii=False,separators=(',',':'))))
        grid=self.mem.grid[j['sheetId']]['values']
        self.assertEqual(len(grid),17)
        self.assertEqual([v[1]for v in grid[14:]],[article['page'],article['sourceURL'],article['video']])
        self.assertIn(article['video'].split('/')[-1],request('/job/'+j['key'])[2].decode())
        self.assertNotEqual(j['key'],self.result(j['topic'])['key'])
    def test_24_aigo_mismatched_source(self):
        f=self.ed.aigo/'today.json'
        old=f.read_text()
        before=self.mem.calls.copy()
        try:
            for field,value in [('sourceDate','2001-01-02'),('articleId','no_match'),('date','2001-01-02'),('videoUrl','./media/other.mp4')]:
                data=json.loads(old)
                data['edition'][field]=value
                f.write_text(json.dumps(data,ensure_ascii=False))
                self.assertEqual(request('/aigo',{})[0],400)
        finally:f.write_text(old)
        self.assertEqual(before,self.mem.calls)
    def test_25_empty_edition(self):
        f=self.ed.aigo/'today.json'
        old=f.read_text()
        before=self.mem.calls.copy()
        try:
            for change in [{'edition':None},{'items':[]},{}]:
                data=json.loads(old)
                if not change:data.pop('edition')
                else:data.update(change)
                f.write_text(json.dumps(data,ensure_ascii=False))
                self.assertEqual(request('/aigo',{})[0],400)
        finally:f.write_text(old)
        self.assertEqual(before,self.mem.calls)
    def test_26_missing_or_damaged_video(self):
        d=self.ed.aigo
        f=d/json.loads((d/'today.json').read_text())['edition']['videoUrl']
        old=f.read_bytes()
        before=self.mem.calls.copy()
        try:
            f.unlink()
            self.assertEqual(request('/aigo',{})[0],400)
            f.write_bytes(b'?'*5000)
            self.assertEqual(request('/aigo',{})[0],400)
        finally:f.write_bytes(old)
        self.assertEqual(before,self.mem.calls)
    def test_27_aigo_recovery_on_one_ledger(self):
        path=self.ed.aigo/'today.json'
        original=path.read_text()
        a=self.ed.wait(self.ed.submit_aigo())
        self.verify(a)
        snap=json.dumps(self.mem.grid[a['sheetId']],sort_keys=True)
        prior=self.mem.calls.copy()
        try:
            row=json.loads(original)
            row['edition']['deck']+=' 시험용 수정.'
            path.write_text(json.dumps(row,ensure_ascii=False))
            self.mem.failure='batch'
            lost=self.ed.wait(self.ed.submit_aigo())
            self.assertTrue(lost['problem'])
            self.assertNotEqual(a['key'],lost['key'])
            self.ed.close()
            self.ed.start()
            j=self.ed.wait(self.ed.submit_aigo(),after=lost['changed'])
            self.verify(j)
            again=self.ed.wait(self.ed.submit_aigo(),after=j['changed'])
            self.verify(again)
            for key in ('key','packet','hashes','coverId','sheetId'):
                self.assertEqual(lost[key],j[key])
                self.assertEqual(j[key],again[key])
            self.assertEqual(self.mem.calls-prior,Counter(text=1,image=1,png=1,sheet=1,batch=1))
            self.assertEqual(snap,json.dumps(self.mem.grid[a['sheetId']],sort_keys=True))
        finally:path.write_text(original)
    def test_28_revised_copy_same_cover(self):
        count=sum(path.endswith("!A1:B17") for _,path in self.mem.seen)
        original_key=self.ed.submit_aigo()
        for _ in range(600):
            if sum(path.endswith("!A1:B17") for _,path in self.mem.seen)>count:break
            time.sleep(.05)
        a=self.ed.wait(original_key)
        self.verify(a)
        before=self.mem.calls.copy()
        self.mem.copy=fixture()
        self.mem.copy['x']='기사의 발행일과 원문 날짜를 확인합니다.'
        try:
            k=self.ed.submit_aigo('2')
            j=self.ed.wait(k,timeout=45)
            self.assertEqual(j.get('phase'),'done',j.get('problem'))
            self.assertEqual(self.mem.calls-before,Counter(text=1,png=1,sheet=1,batch=1))
            self.assertEqual(j['imageCalls'],0)
            self.assertEqual(j['draftPacket'],a['packet'])
            self.assertEqual(j['hashes']['png'],a['hashes']['png'])
            self.assertNotEqual(j['hashes']['x'],a['hashes']['x'])
            self.assertNotEqual(j['packet'],a['packet'])
            saved=self.ed.read(a['key'])
            for field in ('key','packet','hashes','coverId','sheetId','ig','blog','x','png'):
                self.assertEqual(saved[field],a[field])
            before=self.mem.calls.copy()
            b=self.ed.wait(self.ed.submit_aigo('2'),after=j['changed'])
            self.assertEqual(b['packet'],j['packet'])
            self.assertEqual(self.mem.calls,before)
        finally:self.mem.copy=None
    def test_29_revision_requires_matching_original(self):
        f=self.ed.aigo/'today.json'
        old=f.read_text()
        before=self.mem.calls.copy()
        try:
            data=json.loads(old)
            data['edition']['deck']+=' 처음 읽는 기사.'
            f.write_text(json.dumps(data,ensure_ascii=False))
            j=self.ed.wait(self.ed.submit_aigo('2'),timeout=40)
            self.assertTrue(j.get('problem'))
            self.assertEqual(self.mem.calls,before)
        finally:f.write_text(old)
    def test_30_browser_form(self):
        code,h,body=request()
        self.assertEqual(code,200)
        self.assertEqual(h['Referrer-Policy'],'same-origin')
        self.assertIn('name="edition"',body.decode())
        self.assertEqual(request('/aigo',{},origin='null')[0],400)
        self.assertEqual(request('/aigo',{},origin='https://example.invalid')[0],400)
        self.assertEqual(request('/aigo',{'edition':'x'})[0],400)
    def write_dated_aigo_fixture(self,day,archive=False,brief=False):
        root=self.ed.aigo
        data=json.loads((ROOT/'docs/aigo/today.json').read_text())
        ed=data['edition']
        source=(datetime.fromisoformat(day)-timedelta(days=1)).date().isoformat()
        original_video=ed['videoUrl']
        data['day']=ed['date']=day
        ed['sourceDate']=source
        ed['videoUrl']='./media/'+day+'/'+ed['articleId']+'.mp4'
        for row in data['items']:
            if row['url']==ed['sourceUrl']:
                row['source']=source
                row['first']=source if brief else day
        if brief:
            chosen=next(row for row in data['items'] if row['url']==ed['sourceUrl'])
            data['editionSource']=chosen
            data['items'].remove(chosen)
            ed['mode']='brief'
        video=root/ed['videoUrl']
        video.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/'docs/aigo'/original_video,video)
        file=root/'editions'/(day+'.json') if archive else root/'today.json'
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_text(json.dumps(data,ensure_ascii=False))
        return file,data
    def test_31_today_rejects_viable_stale_edition(self):
        today=datetime.now(ZoneInfo('Asia/Seoul')).date()
        stale=(today-timedelta(days=1)).isoformat()
        path=self.ed.aigo/'today.json'
        old=path.read_bytes()
        try:
            self.write_dated_aigo_fixture(stale)
            before=self.mem.calls.copy()
            code,_,problem=request('/today',{})
            self.assertEqual(code,400)
            self.assertIn('오늘(한국시간)',problem.decode())
            self.assertEqual(before,self.mem.calls)
            self.assertEqual(request('/aigo',{})[0],303)
            self.ed.wait(self.ed.submit_aigo())
        finally:path.write_bytes(old)
    def test_32_today_uses_kst_and_reuses_round(self):
        today=datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat()
        path=self.ed.aigo/'today.json'
        old=path.read_bytes()
        try:
            self.write_dated_aigo_fixture(today)
            code,h,_=request('/today',{})
            self.assertEqual(code,303)
            key=h['Location'].split('/')[-1]
            first=self.ed.wait(key)
            self.verify(first)
            self.assertEqual(first['article']['day'],today)
            before=self.mem.calls.copy()
            code,h,_=request('/today',{})
            self.assertEqual((code,h['Location'].split('/')[-1]),(303,key))
            self.ed.wait(key,after=first['changed'])
            self.assertEqual(before,self.mem.calls)
        finally:path.write_bytes(old)
    def test_33_archive_replays_a_valid_brief(self):
        day=(datetime.now(ZoneInfo('Asia/Seoul')).date()-timedelta(days=2)).isoformat()
        _,data=self.write_dated_aigo_fixture(day,archive=True,brief=True)
        before=self.mem.calls.copy()
        code,h,_=request('/archive',{'day':day})
        self.assertEqual(code,303)
        first=self.ed.wait(h['Location'].split('/')[-1])
        self.verify(first)
        self.assertEqual(first['article']['day'],day)
        self.assertEqual(first['article']['sourceURL'],data['editionSource']['url'])
        self.assertEqual(self.mem.calls-before,Counter(text=1,image=1,png=1,sheet=1,batch=1))
    def test_34_archive_refuses_invalid_days_and_mismatched_sources(self):
        today=datetime.now(ZoneInfo('Asia/Seoul')).date()
        day=(today-timedelta(days=3)).isoformat()
        path,data=self.write_dated_aigo_fixture(day,archive=True,brief=True)
        before=self.mem.calls.copy()
        for invalid in ['', '../../today', today.isoformat(), (today+timedelta(days=1)).isoformat(), '2025-02-31']:
            self.assertEqual(request('/archive',{'day':invalid})[0],400,invalid)
        self.assertEqual(request('/archive',{'day':day},origin='https://example.invalid')[0],400)
        data['editionSource']['url']=data['editionSource']['url']+'0'
        path.write_text(json.dumps(data,ensure_ascii=False))
        self.assertEqual(request('/archive',{'day':day})[0],400)
        self.assertEqual(self.mem.calls,before)
if __name__=='__main__':unittest.main(verbosity=2)
