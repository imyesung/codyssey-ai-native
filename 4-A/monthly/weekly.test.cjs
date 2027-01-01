'use strict';

const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const dates = require('./build.cjs');
const weekly = require('./weekly.cjs');

const first = '2027-01-03T07:18:00+09:00';
const second = '2027-01-10T07:18:00+09:00';
const review = (files, now = '2027-02-01T08:00:00+09:00') => weekly('2027-01', files, dates, now);
const ok = count => ({state:'ok', count});
const failed = {state:'failed', count:null};

function fixtures(t) {
  const files = new Map();
  t.mock.method(fs, 'existsSync', file => files.has(file));
  t.mock.method(fs, 'readFileSync', file => {
    assert.ok(files.has(file), '합성 입력만 읽을 수 있습니다.');
    return files.get(file);
  });
  return (data, coverage) => {
    const dir = String(files.size), file = path.join(dir, 'manifest.json');
    const bytes = Buffer.from(JSON.stringify(data));
    files.set(file, bytes);
    if (coverage) files.set(path.join(dir, 'coverage.json'), Buffer.from(JSON.stringify({
      manifest_sha256:createHash('sha256').update(bytes).digest('hex'), ...coverage
    })));
    return file;
  };
}

function press(id, observed_at, source_date = '2027-01-02') {
  return {url:'https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=' + id,
    title:'AI 소식 ' + id, feeds:['official','meetings'], observed_at, source_date};
}

function capture(generated_at, items) {
  return {schema:'aigo-capture-v1', generated_at, items,
    official:ok(items.length), council:{...ok(0), pending:[]}, personal:ok(items.length)};
}

test('역순으로 받은 두 주의 동일 주소와 두 피드를 원문 한 건으로 합친다', t => {
  const add = fixtures(t);
  const a = add(capture(first, [press(1, first)]));
  const b = add(capture(second, [{...press(1, second), title:'AI 소식 수정본'}]));
  const d = review([b, a, b]);
  assert.deepEqual(d.counts, {unique:1, in_month:1, later_only:0});
  assert.deepEqual(d.coverage.runs.map(r => r.generated_at), [first, second]);
  assert.deepEqual(d.coverage.runs[1].official_rss, {window:'overlap_observed', overlap:1});
  assert.deepEqual(d.items[0].checked_on, ['2027-01-03','2027-01-10']);
  assert.deepEqual(d.items[0].observations.map(o => o.feeds), Array(2).fill(['official','meetings']));
  assert.equal(d.items[0].title, 'AI 소식 수정본');
});

test('월초 보완 자료는 KST 확인일로 나누고 전월 일요일의 공백을 유지한다', t => {
  const add = fixtures(t);
  const before = '2027-01-31T14:59:59Z', after = '2027-01-31T15:00:00Z';
  const d = review([add(capture(after, [
    press(1, before, '2027-01-31'), press(2, after, '2027-01-31'), press(3, after, '2027-02-01')
  ]))]);
  assert.equal(d.published_on, null);
  assert.deepEqual(d.counts, {unique:2, in_month:1, later_only:1});
  assert.deepEqual(d.items.map(r => [r.category, ...r.checked_on]),
    [['in_month','2027-01-31'], ['later_only','2027-02-01']]);
  assert.equal(d.coverage.runs[0].sources.official.count, 3);
  assert.ok(d.coverage.missing_weeks.includes('2027-01-31'));
});

test('일요일 한국 시간 7시 17분부터 미실행 주를 집계한다', t => {
  const file = fixtures(t)(capture(first, [press(1, first)]));
  const before = review([file], '2027-01-10T07:16:59+09:00').coverage;
  assert.equal(before.missing_weeks.length, 0);
  assert.equal(before.upcoming_weeks[0], '2027-01-10');
  const due = review([file], '2027-01-10T07:17:00+09:00').coverage;
  assert.deepEqual([...due.missing_weeks], ['2027-01-10']);
  assert.equal(due.upcoming_weeks[0], '2027-01-17');
});

test('양쪽 실패와 한쪽 실패를 구분하고 개인 RSS의 확정 건수를 검사한다', t => {
  const add = fixtures(t);
  const lost = {...capture(first, []), official:failed, council:{...failed, pending:[]}, personal:failed};
  const file = add(lost);
  assert.deepEqual(review([file]).counts, {unique:null, in_month:null, later_only:null});
  assert.throws(() => review([add({...lost, personal:ok(0)})]));
  const partial = {state:'partial', count:null, received:1};
  const one = {...capture(second, [press(1, second)]), council:{...failed, pending:['대기']}, personal:partial};
  const d = review([file, add(one)]);
  assert.equal(d.counts.unique, 1);
  assert.equal(d.coverage.runs[1].pending, 1);
  assert.deepEqual(d.coverage.runs[1].sources.personal, partial);
  assert.throws(() => review([add({...one, personal:ok(1)})]));
  assert.throws(() => review([add({...one, personal:{...partial, received:2}})]));
});

test('회의록 일부를 받은 경우 수신분만 포함하고 대기 주소는 내보내지 않는다', t => {
  const add = fixtures(t);
  const minute = {url:'https://www.aikorea.go.kr/operation/meeting_sub_view.html?num=1234',
    title:'분과 회의', source_date:'2027-01-01', observed_at:first, feeds:['meetings']};
  const partial = {state:'partial', count:null, received:1};
  const d = review([add({...capture(first, [minute]), official:failed,
    council:{...partial, pending:['PRIVATE_PENDING']}, personal:partial})]);
  assert.deepEqual(d.coverage.runs[0].sources.council, partial);
  assert.equal(d.items[0].url, minute.url);
  assert.equal(d.coverage.runs[0].pending, 1);
  assert.ok(!JSON.stringify(d).includes('PRIVATE_PENDING'));
});

test('실패한 주를 건너뛰어 직전 성공 RSS와 겹치지 않는 50건을 표시한다', t => {
  const add = fixtures(t);
  const third = '2027-01-17T07:18:00+09:00';
  const d = review([
    add(capture(first, [press(1, first)])),
    add({...capture(second, []), official:failed, personal:failed}),
    add(capture(third, Array.from({length:50}, (_, i) => press(i + 2, third))))
  ]);
  assert.deepEqual(d.coverage.runs[2].official_rss, {window:'possible_gap', overlap:0});
});

test('수집 범위와 해시를 대조하고 누락 가능성을 숨긴 기록을 거부한다', t => {
  const add = fixtures(t);
  const data = capture(first, Array.from({length:50}, (_, i) => press(i + 1, first)));
  const coverage = {collected_at:first, week_start_kst:'2027-01-03', pending_council_details:0,
    source_states:{official:'ok', council:'ok', personal:'ok'}, counts:{official:50, council:0, personal:50},
    official_window:'possible_gap', official_overlap:0};
  assert.equal(review([add(data, coverage)]).coverage.runs[0].official_rss.window, 'possible_gap');
  for (const change of [{manifest_sha256:'0'.repeat(64)}, {week_start_kst:'2027-01-10'},
    {official_window:'no_overlap'}, {official_window:'overlap_observed'}, {official_overlap:1}]) {
    assert.throws(() => review([add(data, {...coverage, ...change})]));
  }
});

test('같은 수집본의 반복 주소와 서로 충돌하는 날짜를 거부한다', t => {
  const add = fixtures(t);
  const a = press(1, first), file = add(capture(first, [a]));
  assert.throws(() => review([add(capture(first, [a, a]))]));
  assert.throws(() => review([file, add(capture(first, [press(2, first)]))]));
  assert.throws(() => review([file, add(capture(second, [press(1, second, '2027-01-01')]))]));
  assert.throws(() => review([add(capture(first, [press(1, second)]))]));
});
