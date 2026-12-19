"""Check the published files with Python's standard library. No network or model."""
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote, urlsplit
from html.parser import HTMLParser
import base64
import json
import re
import struct
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '결과물'
STORY = ROOT / 'docs/aigo'
MANUSCRIPTS = {'ig': '인스타그램.md', 'blog': '블로그.md', 'x': 'X_트위터.md', 'png': '대표이미지.png'}


def digest(data):
    return sha256(data).hexdigest()


class Page(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.media, self.anchors, self.links, self.files = {}, [], [], []
        self.feed(body)
        self.close()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if 'id' in attr:
            self.anchors.append(attr['id'])
        if 'href' in attr:
            if tag == 'image' and attr['href'].startswith('data:image/png;base64,'):
                self.media['workflowOriginal'] = base64.b64decode(attr['href'].partition(',')[2], validate=True)
            else:
                self.links.append(attr['href'])
        if 'data-file' in attr:
            self.files.append(attr['data-file'])
        if tag in ('img', 'video', 'track') and attr.get('src'):
            mt, sep, data = attr['src'].partition(';base64,')
            if not sep or not mt.startswith('data:'):
                raise ValueError('미디어가 HTML에 들어 있지 않습니다.')
            if 'id' in attr:
                self.media[attr['id']] = base64.b64decode(data, validate=True)


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = json.loads((OUT / '회차.json').read_text())
        cls.head = json.loads((STORY / 'today.json').read_text())
        cls.ed = cls.head['edition']
        cls.files = {k: (OUT / name).read_bytes() for k, name in MANUSCRIPTS.items()}
        cls.html = (ROOT / 'index.html').read_text()
        cls.dom = Page(cls.html)

    def test_01_raw_bytes_and_transfer(self):
        hashes = {k: digest(v) for k, v in self.files.items()}
        self.assertEqual(hashes, self.proof['sha256'])
        packet = '\n'.join([self.proof['key'], *hashes.values()])
        self.assertEqual(digest(packet.encode()), self.proof['packetSHA256'])

    def test_02_instagram(self):
        caption, tags = self.files['ig'].decode().rsplit('\n\n', 1)
        data = self.proof['platforms']['instagram']
        self.assertEqual(len(caption), data['captionChars'])
        self.assertLessEqual(len(caption), 180)
        self.assertEqual(len(tags.split()), 10)
        self.assertEqual(len(set(tags.split())), data['tags'])
        self.assertTrue(all(re.fullmatch(r'#[가-힣A-Za-z0-9_]{1,24}', t) for t in tags.split()))

    def test_03_blog(self):
        parts = self.files['blog'].decode().split('\n\n')
        self.assertEqual(parts[0], '# ' + self.ed['headline'])
        self.assertEqual(len(parts), 7)
        self.assertTrue(all(h.startswith('## ') for h in parts[1::2]))
        self.assertEqual(len(set(parts[1::2])), 3)
        count = sum(len(b) for b in parts[2::2])
        self.assertGreaterEqual(count, 500)
        self.assertEqual(count, self.proof['platforms']['blog']['bodyChars'])

    def test_04_short_text(self):
        # Plain Korean text. The separate editorial check used twitter-text 3.1.0.
        value = self.files['x'].decode()
        self.assertRegex(value, '[가-힣]')
        self.assertNotRegex(value, r'[\n/#@]')
        self.assertLessEqual(len(value) * 2, 280)
        self.assertEqual(len(value), self.proof['platforms']['x']['chars'])
        self.assertLessEqual(self.proof['platforms']['x']['weighted'], 280)

    def test_05_cover_bytes(self):
        data = self.files['png']
        self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
        i, chunks = 8, []
        while i < len(data):
            size, kind = struct.unpack_from('>I4s', data, i)
            end = i + 8 + size
            self.assertEqual(zlib.crc32(data[i + 4:end]), struct.unpack_from('>I', data, end)[0])
            chunks.append(kind)
            i = end + 4
        self.assertEqual(i, len(data))
        self.assertEqual((chunks[0], chunks[-1]), (b'IHDR', b'IEND'))
        self.assertIn(b'IDAT', chunks)
        self.assertEqual(struct.unpack_from('>II', data, 16), (self.proof['image']['width'], self.proof['image']['height']))
        self.assertEqual(self.dom.media['art'], data)

    def test_06_article_and_video(self):
        ed = self.ed
        proof = self.proof['source']
        self.assertTrue(any(x['url'] == ed['sourceUrl'] and x['source'] == ed['sourceDate'] for x in self.head['items']))
        self.assertEqual(self.head['day'], ed['date'])
        received = json.loads((STORY / '수신기록.json').read_text(encoding='utf-8'))
        items = received['items']
        self.assertEqual(received['day'], ed['date'])
        self.assertEqual(received['selection']['url'], ed['sourceUrl'])
        self.assertEqual(received['selection']['articleId'], ed['articleId'])
        self.assertEqual(received['firstSeen'] + received['prior'], received['total'])
        self.assertEqual(received['firstSeen'], len(items))
        self.assertEqual(len({x['url'] for x in items}), len(items))
        self.assertEqual(len({x['title'] for x in items}), received['uniqueTitles'])
        self.assertTrue(all(x['first'] == ed['date'] and x['source'] <= x['first'] for x in items))
        self.assertEqual([x['source'] for x in items if x['url'] == ed['sourceUrl']], [ed['sourceDate']])
        groups = json.loads(re.search(r'<script type="application/json" id="originals">(.+?)</script>', self.html).group(1))
        self.assertEqual([x['url'] for group in groups for x in group], [x['url'] for x in items])
        times = re.findall(r'class="moment" data-at="(\d{2}:\d{2})"', self.html)
        self.assertEqual(times, ['07:20', '07:21', '14:46', '14:46'] + ['14:49'] * 4 + ['15:17', '15:18', '15:19'])
        self.assertEqual(len(times), len(re.findall(r' data-index="\d+"', self.html)))
        self.assertEqual(self.html.count('id="choose"'), 1)
        self.assertIn('모두의 AI', self.html)
        self.assertEqual(self.proof['topic'], ed['headline'])
        self.assertEqual(ed['videoUrl'], './media/' + ed['date'] + '/' + ed['articleId'] + '.mp4')
        for path, field in [('videoUrl', 'videoSHA256'), ('subtitlesUrl', 'subtitlesSHA256')]:
            data = (STORY / ed[path]).read_bytes()
            self.assertEqual(digest(data), proof[field])
        present = (STORY / ed['videoUrl']).parent
        for ident, ext in [('movie', 'mp4'), ('subtitles', 'vtt')]:
            name = 'AIGO_표지_클로즈업_24초.mp4' if ext == 'mp4' else 'AIGO_세_가지_입구_24초.vtt'
            data = (present / name).read_bytes()
            self.assertEqual(data, self.dom.media[ident])
        self.assertEqual(self.dom.media['movie'][4:8], b'ftyp')
        self.assertEqual(self.dom.media['subtitles'].count(b'-->'), 6)
        self.assertIn(b'00:00:24.000', self.dom.media['subtitles'])
        self.assertIn('4-A 보관 영상', self.html)
        ordered = [ed[k] for k in ('date', 'articleId', 'sourceDate', 'sourceUrl', 'headline', 'deck')]
        ordered.extend(ed['body'])
        ordered.append(proof['videoSHA256'])
        self.assertEqual(digest(json.dumps(ordered, ensure_ascii=False, separators=(',', ':')).encode()), proof['articleSHA256'])

    def test_07_presentation_downloads(self):
        bundle = re.search(r'<script id="assets" type="application/json">(.+?)</script>', self.html).group(1)
        assets = json.loads(bundle)
        self.assertEqual(set(self.dom.files), set(assets))
        for key, item in assets.items():
            data = self.dom.media[item['src']] if 'src' in item else base64.b64decode(item['data'], validate=True)
            paths = [ROOT, ROOT / 'docs', ROOT / 'node-red', OUT, (STORY / self.ed['videoUrl']).parent]
            matches = [folder / item['name'] for folder in paths if (folder / item['name']).is_file()]
            self.assertEqual(len(matches), 1, key)
            self.assertEqual(data, matches[0].read_bytes(), key)

    def test_initial_platform_without_javascript(self):
        for platform in ("ig", "blog", "x"):
            m = re.search(r'<article class="tabContent[^"]*" data-panel="platform" data-value="' + platform + r'"([^>]*)>', self.html)
            self.assertTrue(m, platform)
            self.assertEqual("hidden" in m.group(1), platform != "ig")
        self.assertIn('[hidden]{display:none!important}', self.html)

    def test_08_document_links(self):
        self.assertEqual(len(set(self.dom.anchors)), len(self.dom.anchors))
        for link in self.dom.links:
            if link.startswith('#'):
                self.assertIn(link[1:], self.dom.anchors)
            else:
                self.assertEqual(urlsplit(link).scheme, 'https')
        docs = [ROOT, ROOT / 'docs', ROOT / 'node-red', OUT]
        for folder in docs:
            for path in folder.glob('*.md'):
                for target in re.findall(r'\]\(([^)\s]+)\)', path.read_text()):
                    url = urlsplit(target)
                    if url.scheme:
                        self.assertEqual(url.scheme, 'https')
                    elif url.path:
                        resolved = (folder / unquote(url.path)).resolve()
                        self.assertTrue(resolved.is_relative_to(ROOT) and resolved.is_file(), target)
        if self.proof['checks']['sharedReaderCheck']:
            for link in self.proof['links'].values():
                self.assertIn(link, self.dom.links)
                self.assertIn(link, (ROOT / 'README.md').read_text())
        else:
            self.assertNotIn('links', self.proof)

    def test_09_export_and_instructions(self):
        nodes = json.loads((ROOT / 'workflow.json').read_text())
        ids = {v['id'] for v in nodes}
        self.assertEqual(len(ids), len(nodes))
        self.assertFalse({'function', 'exec', 'debug'} & {v['type'] for v in nodes})
        guide = (ROOT / '프롬프트템플릿.md').read_text()
        for n in nodes:
            for outputs in n.get('wires', []):
                self.assertTrue(set(outputs) <= ids)
            if n.get('name') in ('주제 지시문', '기사 지시문', '장면과 색상'):
                self.assertIn(n['template'], guide)
        self.assertEqual(self.dom.media['editor'], (ROOT / '워크플로우구조.png').read_bytes())
        self.assertEqual(self.dom.media['formShot'], (ROOT / 'docs/주제입력.png').read_bytes())

    def test_workflow_original_highlights(self):
        self.assertEqual(digest(self.dom.media['workflowOriginal']), '65af4fa980463c612b25445c34cd76cd2457564f524485dbcc6376a2940e9325')
        self.assertIn('viewBox="0 0 1994 1152"', self.html)
        self.assertEqual(re.findall(r'data-hl="([a-z]+)"', self.html), ['in', 'draft', 'pick', 'out', 'check'])
        self.assertEqual(re.findall(r'<g data-hl="([a-z]+)" hidden>', self.html), ['in', 'draft', 'pick', 'out', 'check'])
        self.assertEqual(self.html.count('aria-pressed="false">01 입력'), 1)
        self.assertIn('Node-RED 편집기 전체</title>', self.html)

    def test_each_highlight_has_an_exported_node(self):
        nodes = json.loads((ROOT / 'workflow.json').read_text())
        ids = {node['id']: node for node in nodes}
        groups = re.findall(r'<g data-hl="([^"]+)" hidden>(.*?)</g>', self.html, re.S)
        by_stage = {}
        for stage, markup in groups:
            targets = re.findall(r'data-node-id="([^"]+)"[^>]*?(?: data-node-child="([^"]+)")?/>', markup)
            self.assertTrue(targets, stage)
            by_stage[stage] = {node_id for node_id, _ in targets}
            self.assertTrue(by_stage[stage] <= ids.keys())
        self.assertNotEqual(by_stage['draft'], by_stage['pick'])
        self.assertIn('data-node-child="두 말투 대조"', self.html)
        self.assertIn('data-node-child="대표 MP4 읽기"', self.html)
        self.assertIn('id="wf-json"', self.html)

    def test_10_media_fallback_and_draft_toolbar(self):
        self.assertIn('aria-label="24초 영상 받기"', self.html)
        fallback = re.search(r'<div class="film-fallback" id="film-fallback" hidden>(.*?)</div>', self.html, re.S)
        self.assertIsNotNone(fallback)
        self.assertIn('href="#outputs"', fallback[1])
        self.assertIn("presentationMovie.addEventListener('error',showVideoFallback)", self.html)
        toolbar = re.search(r'<div class="reader-toolbar">(.*?)<article class="tabContent"', self.html, re.S)
        self.assertIsNotNone(toolbar)
        self.assertEqual(re.findall(r'data-copy-draft="(ig|blog|x)"', toolbar[1]), ['ig', 'blog', 'x'])
        self.assertEqual(re.findall(r'data-file="(ig|blog|x)"', toolbar[1]), ['ig', 'blog', 'x'])
        self.assertNotIn('레이아웃 확인용 예시 원고', self.html)

    def test_11_chapter_markers_match_captions(self):
        vtt = self.dom.media['subtitles'].decode()
        chapter_times = re.findall(r'data-seek="(\d+)"', self.html)
        self.assertEqual(chapter_times, ['2', '6', '10', '14', '19'])
        for time in chapter_times:
            self.assertIn(f'00:00:{int(time):02}.000 -->', vtt)
        self.assertIn('https://www.korea.kr/multi/visualNewsView.do?newsId=148978086', self.dom.links)


if __name__ == '__main__':
    unittest.main(verbosity=2)
