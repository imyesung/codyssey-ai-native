'use strict';

const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');

const ministry = /^https:\/\/www\.msit\.go\.kr\/bbs\/view\.do\?sCode=user&bbsSeqNo=94&nttSeqNo=\d+$/;
const council = /^https:\/\/www\.aikorea\.go\.kr\/operation\/meeting_(sub|all|operation|caio)_view\.html\?num=\d+$/;
const dayOffset = (day, n) => new Date(Date.parse(day) + n * 86400000).toISOString().slice(0, 10);
const sunday = day => dayOffset(day, -new Date(day).getUTCDay());

function parse(bytes) {
  // SyntaxError can quote part of a private source document.
  try { return JSON.parse(bytes); }
  catch { throw Error('수집 JSON 형식 오류'); }
}

function readCapture(file) {
  const bytes = fs.readFileSync(file);
  const data = parse(bytes);
  if (data.schema !== 'aigo-capture-v1' || !Array.isArray(data.items)) throw Error('수집 형식 오류');
  const sidecar = path.join(path.dirname(file), 'coverage.json');
  const hasCoverage = fs.existsSync(sidecar);
  const coverage = hasCoverage ? parse(fs.readFileSync(sidecar)) : null;
  const hash = createHash('sha256').update(bytes).digest('hex');
  if (hasCoverage && coverage?.manifest_sha256 !== hash) throw Error('수집 기록과 coverage.json 불일치');
  return {data, hash, coverage};
}

function summary({state, count, received}, n) {
  if (received !== undefined && received !== n) throw Error('실제 수신 건수 불일치');
  if (state === 'ok' && count === n) return {state, count};
  if (state === 'failed' && count === null && !n) return {state, count};
  if (state === 'partial' && count === null && received === n) return {state, count, received};
  throw Error('출처 상태와 건수 불일치');
}

function rssWindow(coverage, ids, prior, run) {
  const ok = run.sources.official.state === 'ok';
  const classify = overlap => overlap ? 'overlap_observed' : ids.size >= 50 ? 'possible_gap' : 'no_overlap';
  // A verified archive may know the last successful week even when it was not supplied.
  if (coverage) {
    const {official_window:window, official_overlap:overlap} = coverage;
    const expected = !ok ? 'unknown' : overlap === null ? 'initial_snapshot' : classify(overlap);
    if (coverage.collected_at !== run.generated_at || coverage.week_start_kst !== run.week_start_kst ||
        coverage.pending_council_details !== run.pending ||
        Object.keys(run.sources).some(k => coverage.source_states[k] !== run.sources[k].state ||
            coverage.counts[k] !== run.sources[k].count) ||
        window !== expected || (overlap !== null && (!ok || !Number.isInteger(overlap) ||
          overlap < 0 || overlap > ids.size))) throw Error('수집 범위 불일치');
    return {window, overlap};
  }
  if (!prior || !ok) return {window:'unknown', overlap:null};
  const overlap = [...ids].filter(id => prior.has(id)).length;
  return {window:classify(overlap), overlap};
}

module.exports = function weekly(month, files, {monthDays, observedDay}, now = new Date().toISOString()) {
  const days = monthDays(month), end = days.at(-1);
  const captures = files.map(readCapture).sort((a,b) => Date.parse(a.data.generated_at) - Date.parse(b.data.generated_at));
  const runs = [], rows = new Map(), stamps = new Map(), dates = new Map();
  let prior = null;
  for (const {data, hash, coverage} of captures) {
    const stamp = data.generated_at, at = Date.parse(stamp), day = observedDay(stamp);
    if (!Number.isFinite(at) || at > Date.parse(now)) throw Error('수집 시각 오류');
    if (stamps.has(at)) {
      if (stamps.get(at) !== hash) throw Error('같은 시각의 수집 기록 충돌');
      continue;
    }
    stamps.set(at, hash);
    const ids = new Set(), seen = new Set(), matches = [];
    let personal = 0;
    for (const item of data.items) {
      const {url, title, source_date:date, feeds, observed_at:when} = item;
      const press = ministry.test(url), checked = observedDay(when);
      if (typeof url !== 'string' || (!press && !council.test(url)) || typeof title !== 'string' || !title.trim() ||
          !Array.isArray(feeds) || !feeds.length || feeds.some(k => !['official','meetings'].includes(k)) ||
          new Set(feeds).size !== feeds.length || feeds.includes('official') !== press ||
          !Number.isFinite(Date.parse(when)) || Date.parse(when) > at ||
          typeof date !== 'string' || !/^\d{4}-\d\d-\d\d$/.test(date) || dayOffset(date,0) !== date || date > checked ||
          seen.has(url) || (dates.has(url) && dates.get(url) !== date)) throw Error('원문 주소, 날짜 또는 수신 경로 오류');
      seen.add(url);
      dates.set(url,date);
      if (press) ids.add(url);
      if (feeds.includes('meetings')) personal++;
      if (days.includes(date)) matches.push({url, title, source_date:date, observed_at:when, checked, feeds});
    }
    // Counts describe the entire fetch, including items from other months.
    const sources = {
      official:summary(data.official, ids.size),
      council:summary(data.council, seen.size - ids.size),
      personal:summary(data.personal, personal)
    };
    const complete = sources.official.state === 'ok' && sources.council.state === 'ok';
    if (sources.personal.state !== (complete ? 'ok' : personal ? 'partial' : 'failed')) {
      throw Error('개인 RSS와 원출처 상태 불일치');
    }
    if (!Array.isArray(data.council.pending)) throw Error('대기 목록 오류');
    const run = {generated_at:stamp, week_start_kst:sunday(day), sources, pending:data.council.pending.length};
    run.official_rss = rssWindow(coverage, ids, prior, run);
    if (sources.official.state === 'ok') prior = ids;
    if (!matches.length && (day < days[0] || day > dayOffset(end,1))) continue;
    runs.push(run);
    for (const {url, title, source_date, observed_at, checked, feeds} of matches) {
      const row = rows.get(url) || {url, source_date, observations:[]};
      row.observations.push({capture_at:stamp, observed_at, checked_on:checked, feeds, title});
      rows.set(url,row);
    }
  }
  const items = [...rows.values()].sort((a,b) => b.source_date.localeCompare(a.source_date) || a.url.localeCompare(b.url));
  let inMonth = 0;
  for (const row of items) {
    row.observations.sort((a,b) => Date.parse(a.observed_at) - Date.parse(b.observed_at));
    row.title = row.observations.at(-1).title;
    row.checked_on = [...new Set(row.observations.map(o => o.checked_on))];
    row.category = row.checked_on[0] <= end ? 'in_month' : 'later_only';
    if (row.category === 'in_month') inMonth++;
  }
  const sundays = days.filter(d => sunday(d) === d);
  const due = d => Date.parse(d+'T07:17:00+09:00') <= Date.parse(now);
  const absent = sundays.filter(d => !runs.some(r => r.week_start_kst === d && observedDay(r.generated_at) <= end));
  const observed = runs.some(r => r.sources.official.state !== 'failed' || r.sources.council.state !== 'failed');
  const counts = observed ? {unique:items.length, in_month:inMonth, later_only:items.length-inMonth}
                          : {unique:null, in_month:null, later_only:null};
  return {
    schema:'aigo-weekly-review-v1', month, published_on:null, generated_at:now,
    coverage:{runs, missing_weeks:absent.filter(due), upcoming_weeks:absent.filter(d => !due(d))},
    counts, items
  };
};
