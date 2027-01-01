'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {build, archives, check, checkMonthly, observedDay, monthDays} = require('./build.cjs');

const days = archives('2026-12');
const item = {
  title:'검증용 예시', url:'https://www.msit.go.kr/bbs/view.do?sCode=user&bbsSeqNo=94&nttSeqNo=999999999',
  source_date:'2026-12-31', observed_at:'2026-12-31T15:00:00Z', feeds:['official','meetings']
};
const capture = {
  schema:'aigo-capture-v1', official:{state:'ok', count:1}, personal:{state:'ok', count:1},
  council:{state:'ok', count:0, pending:[]}, items:[item]
};

test('기존 일일 지면 7개와 날짜별 글·영상 연결', () => {
  assert.equal(days.length, 7);
  for (const d of days) {
    assert.equal(check(d).edition.date, d.day);
    assert.ok(d.edition.headline && d.edition.body.length);
    assert.ok(d.edition.videoUrl.includes(d.day + '/' + d.edition.articleId));
  }
  const late = structuredClone(days.at(-1));
  late.sources.official.at = item.observed_at;
  assert.throws(() => check(late));
  assert.throws(() => check(build('2026-12', capture)));
  assert.throws(() => checkMonthly(days[0]));
});

test('한국 날짜 경계, 누락일, 실패, 원문 주소 단위의 중복 제거', () => {
  assert.equal(monthDays('2028-02').length, 29);
  assert.throws(() => monthDays('2026-13'));
  assert.equal(observedDay(item.observed_at), '2027-01-01');
  assert.throws(() => observedDay('2027-01-01T00:00:00'));
  const old = days[0].items[0];
  const d = build('2026-12', {...capture, official:{state:'ok',count:2}, items:[
    item, {...item, url:old.url, title:old.title, source_date:old.source, feeds:['official']}
  ]});
  assert.equal(d.published_on, null);
  assert.deepEqual(d.counts, {unique:101, daily_archive:100, later_capture_only:1});
  assert.equal(d.coverage.without_daily_archive.length, 24);
  assert.equal(d.coverage.daily_received['2026-12-16'].official.count, null);
  assert.equal(d.coverage.daily_received['2026-12-18'].official.state, 'failed');
  const repeated = d.items.find(a => a.url === old.url);
  assert.equal(repeated.category, 'daily_archive');
  assert.equal(repeated.observations.at(-1).kind, 'later_capture');
  const added = d.items.find(a => a.url === item.url);
  assert.equal(added.first_recorded, null);
  assert.equal(added.observations.length, 2);
});

test('부분 수신과 실패를 구별하고 비공개 수집 필드를 제외', () => {
  const d = build('2026-12', {...capture,
    council:{state:'failed', count:null, pending:['private']},
    personal:{state:'partial', count:null, received:1, path:'private'},
    items:[{...item, raw:'private'}]
  });
  assert.equal(d.coverage.supplement.council.count, null);
  assert.equal(d.coverage.supplement.pending, 1);
  assert.deepEqual(d.coverage.supplement.personal, {state:'partial',count:null,received:1});
  assert.ok(!JSON.stringify(d).includes('private'));
});

test('날짜·주소·확인 구분·보관 기록·집계 불일치 거부', () => {
  const review = build('2026-12', capture);
  for (const mutate of [
    d => d.items.push(d.items[0]),
    d => d.items[0].source_date = '2026-12-32',
    d => d.items[0].url = 'https://example.invalid/',
    d => d.items[0].observations[0].archive_day = '2026-12-31',
    d => d.items[0].observations[0].observed_at = '2026-12-31T14:59:59Z',
    d => d.items.at(-1).observations[0].observed_at = item.observed_at,
    d => d.items[0].first_recorded = '2026-12-31',
    d => d.items[0].category = 'daily_archive',
    d => d.counts.unique++,
    d => d.coverage.without_daily_archive.pop(),
    d => d.coverage.supplement.days = ['2026-12-31'],
    d => d.coverage.daily_received['2026-12-16'].official.count = 0,
    d => d.published_on = '2026-12-31'
  ]) {
    const bad = structuredClone(review);
    mutate(bad);
    assert.throws(() => checkMonthly(bad), String(mutate));
  }
  assert.throws(() => build('2026-12', {...capture, items:[item, item]}));
  assert.throws(() => build('2026-12', {...capture, items:[]}));
});
