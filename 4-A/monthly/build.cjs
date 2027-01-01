'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const read = file => JSON.parse(fs.readFileSync(file, 'utf8'));
const keys = ['official', 'meetings'];
const fmt = new Intl.DateTimeFormat('sv-SE', {timeZone:'Asia/Seoul', year:'numeric', month:'2-digit', day:'2-digit'});

// Run the actual viewer's pure validators. No supplied JSON is used as code.
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const dates = html.slice(html.indexOf('function validDate('), html.indexOf('const requestedDay='));
const validators = html.slice(html.indexOf('function check(d){'), html.indexOf('function outgoing('));
const {check, monthDays, observedDay, checkMonthly} = vm.runInNewContext(
  dates + validators + '\n({check,monthDays,observedDay,checkMonthly})', {keys, fmt}
);

function archives(month) {
  const snapshots = [];
  for (const day of monthDays(month)) {
    const file = path.join(root, 'editions', day + '.json');
    if (!fs.existsSync(file)) continue;
    const d = read(file);
    if (d.day !== day) throw Error('보관 파일 날짜 불일치');
    snapshots.push(d);
  }
  return snapshots;
}

function build(month, capture, snapshots = archives(month)) {
  if (capture.schema !== 'aigo-capture-v1') throw Error('수집 파일 형식 오류');
  const days = monthDays(month), daily = {}, rows = new Map(), later = new Set();
  function record(item, date, observation, first = null) {
    if (!days.includes(date)) return;
    const {title, url} = item;
    const row = rows.get(url) || {url, title, source_date:date, first_recorded:null, observations:[]};
    if (row.source_date !== date) throw Error('같은 주소의 원문 날짜 불일치');
    if (first && (!row.first_recorded || first < row.first_recorded)) row.first_recorded = first;
    row.observations.push(observation);
    rows.set(url, row);
  }

  for (const d of snapshots) {
    check(d);
    if (!days.includes(d.day) || daily[d.day]) throw Error('일일 지면 날짜 오류');
    daily[d.day] = {};
    for (const k of keys) {
      const {state, at, count} = d.sources[k];
      daily[d.day][k] = {state, at, count:['ok','partial'].includes(state) ? count : null};
    }
    for (const a of d.items) {
      for (const feed of a.feeds) {
        record(a, a.source, {kind:'daily_archive', feed, archive_day:d.day, observed_at:d.sources[feed].at}, a.first);
      }
    }
  }
  const historical = rows.size;

  // Project only source metadata. Never copy raw bodies, paths, request logs or crawler state.
  const supplement = {pending:capture.council.pending?.length ?? null};
  const received = {official:0, personal:0, council:0}, seen = new Set();
  for (const a of capture.items) {
    if (seen.has(a.url) || !Array.isArray(a.feeds) || !a.feeds.length || new Set(a.feeds).size !== a.feeds.length ||
        a.feeds.some(k => !keys.includes(k))) throw Error('추가 수집 원문 중복 또는 출처 오류');
    seen.add(a.url);
    if (a.feeds.includes('official')) received.official++;
    else received.council++;
    if (a.feeds.includes('meetings')) received.personal++;
    if (!days.includes(a.source_date)) continue;
    later.add(observedDay(a.observed_at));
    for (const feed of a.feeds) {
      record(a, a.source_date, {kind:'later_capture', feed, observed_at:a.observed_at});
    }
  }
  for (const [key, n] of Object.entries(received)) {
    const {state, count, received:partial} = capture[key];
    if (state === 'ok' ? count !== n : count !== null || (state === 'partial' ? partial !== n : n !== 0)) {
      throw Error('추가 수집 건수 불일치');
    }
    supplement[key] = state === 'partial' ? {state, count, received:n} : {state, count};
  }
  supplement.days = [...later].sort();

  const items = [...rows.values()].sort((a,b) => b.source_date.localeCompare(a.source_date) || b.url.localeCompare(a.url));
  for (const a of items) a.category = a.first_recorded ? 'daily_archive' : 'later_capture_only';
  return checkMonthly({
    schema:'aigo-monthly-v1', month, published_on:null, generated_at:new Date().toISOString(),
    coverage:{daily_received:daily, without_daily_archive:days.filter(day => !daily[day]), supplement},
    counts:{unique:items.length, daily_archive:historical, later_capture_only:items.length-historical},
    items
  });
}

if (require.main === module) {
  const args = process.argv.slice(2);
  const weekly = args[0] === '--weekly' || args.length > 3;
  if (args[0] === '--weekly') args.shift();
  const month = args.shift(), output = args.pop();
  if (!month || !args.length || !output) throw Error('node monthly/build.cjs [--weekly] YYYY-MM manifest.json [...] output.json');
  let dir = fs.realpathSync(path.dirname(output));
  while (dir !== path.dirname(dir)) {
    if (fs.existsSync(path.join(dir, '.git'))) throw Error('검토본은 저장소 밖에 보관하세요.');
    dir = path.dirname(dir);
  }
  const review = weekly ? require('./weekly.cjs')(month, args, {monthDays, observedDay}) : build(month, read(args[0]));
  fs.writeFileSync(output, JSON.stringify(review, null, 2) + '\n', {flag:'wx', mode:0o600});
  console.log(review.counts);
}
module.exports = {archives, build, check, checkMonthly, monthDays, observedDay};
