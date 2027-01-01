'use strict';
// Exercise the Pages layout and local review route without accessing either server.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const root = path.resolve(__dirname, '..');
const site = 'https://public.invalid', local = 'http://127.0.0.1';
const prefix = '/codyssey-ai-native/4-A/';
const home = site + prefix + 'index.html';
const issue = home + '?month=2026-12';
const folder = site + prefix;
const read = file => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));
const data = read('monthly/2026-12.json');
const articles = data.sections.flatMap(s => s.articles);
// Next month's issue has no new daily editions or videos.
const january = {
  schema:'aigo-public-monthly-v2', month:'2027-01', published_on:'2027-02-01',
  headline:'1월호 전환 확인', intro:'주간 수집 기준 모의 지면',
  coverage:{checked_days:['2027-01-31','2027-02-01'], note:'마지막 주와 월초에 확인한 자료입니다.'},
  counts:{unique:2,in_month:1,later_only:1},
  items:['in_month','later_only'].map((category,i)=>({
    url:data.items[i].url,title:'테스트 '+i,source_date:'2027-01-31',category,
    checked_on:[i?'2027-02-01':'2027-01-31']
  })),
  sections:[{heading:'첫 절',body:'기사 내용',articles:[
    {url:data.items[0].url, source_date:'2027-01-31',headline:'모의 기사',deck:'요약'}
  ]}]
};
const index = ['2026-12', 'not-a-month', '../today', '2027-01', '2027-02', '2026-12', '2026-13'].join('\n');

async function run() {
  const browser = await chromium.launch({channel:'chrome', headless:true});
  try {
    const page = await browser.newPage({timezoneId:'America/New_York'});
    page.setDefaultTimeout(7000);
    const errors = [], fetched = [];
    let response = data, next = january, catalog = index;
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const name = decodeURIComponent(url.pathname.slice(prefix.length)) || 'index.html';
      const file = path.resolve(root, name);
      if (![site,local].includes(url.origin) || !url.pathname.startsWith(prefix) || !file.startsWith(root + path.sep)) {
        errors.push('Unexpected request');
        return route.abort();
      }
      fetched.push(name);
      if (name === 'monthly/issues.txt') return catalog === null ? route.fulfill({status:503,body:''}) :
        route.fulfill({contentType:'text/plain',body:catalog});
      if (name === 'monthly/2026-12.json' || name === 'monthly/2027-01.json') {
        const json = name === 'monthly/2026-12.json' ? response : next;
        return json ? route.fulfill({json}) : route.fulfill({status:503,body:'Unavailable'});
      }
      if (name.startsWith('monthly/')) {
        errors.push('Unexpected monthly request: '+name);
        return route.abort();
      }
      return route.fulfill({path:file});
    });

    const hiddenIssue = async url => {
      await page.goto(url);
      await page.getByText('해당 월의 지면을 열 수 없습니다.', {exact:false}).waitFor();
      assert.equal(await page.locator('#month-rows a,#month-file,.month-chapter').count(), 0);
      await page.locator('#editions a[href*="?day="]').first().waitFor();
    };
    const daily = async () => {
      await page.waitForFunction(() => document.querySelector('#featured-story')?.dataset.edition === '2026-12-19');
      assert.equal(await page.locator('#monthly').count(), 0);
    };
    const published = async (url, edition) => {
      fetched.length = 0;
      await page.goto(url);
      await page.locator('#month-content').waitFor();
      await page.locator('#editions a[href*="?day="]').first().waitFor();
      assert.equal(page.url(), url);
      assert.equal(await page.locator('#month-title').textContent(), edition.headline);
      assert.equal(await page.locator('#month-feature .edition-deck').textContent(), edition.intro);
      assert.equal(await page.locator('#monthly .edition-stamp time').getAttribute('datetime'), edition.published_on);
      assert.equal(await page.locator('#month-file,video').count(), 0);
      assert.equal(await page.locator('#editions a[href*="?day="]').count(), 7);
      assert.equal(await page.locator('#videos a[href$="#featured-video"]').count(), 7);
      assert.equal(await page.locator('#monthly .edition-stamp a[href$="?daily"]').innerText(), '최근 일일 지면');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      assert.ok(!fetched.includes('today.json'));
    };
    const archiveMonths = async () => {
      const links = page.locator('#issues a[href*="?month="]');
      await links.first().waitFor();
      return links.evaluateAll(nodes => nodes.map(a => new URL(a.href).searchParams.get('month')));
    };
    await page.clock.setFixedTime(new Date('2026-12-31T14:59:59Z'));
    await page.goto(home);
    await daily();
    await hiddenIssue(issue);
    await hiddenIssue(home + '?month=../today');
    assert.ok(!fetched.some(name => name.startsWith('monthly/') && name.endsWith('.json')));
    console.log('PASS KST publication boundary and malformed month, no premature monthly fetch');

    await page.clock.setFixedTime(new Date('2026-12-31T15:00:00Z'));
    for (const [width,height] of [[1440,960],[768,1024],[390,844],[320,780]]) {
      await page.setViewportSize({width,height});
      await published(folder, data);
      assert.deepEqual(await archiveMonths(), ['2026-12']);
      const logo = await page.locator('.brand').boundingBox();
      const body = await page.locator('#monthly').innerText();
      await page.locator('#monthly .edition-stamp a[href$="?daily"]').click();
      await daily();
      assert.deepEqual(await page.locator('.brand').boundingBox(), logo);
      for (const url of [home,issue]) {
        await published(url, data);
        assert.deepEqual(await page.locator('.brand').boundingBox(), logo);
        assert.equal(await page.locator('#monthly').innerText(), body);
      }
      console.log('PASS', width, 'folder, index and dated issue match, daily return, logo, 7 archive and video links');
    }

    const paragraphs = await page.locator('.month-chapter header p').allTextContents();
    assert.deepEqual(paragraphs, data.sections.flatMap(s => s.body.split('\n\n')));
    assert.equal(articles.length, 7);
    const entries = await page.locator('.month-chapter article').evaluateAll(nodes => nodes.map(n => [
      n.querySelector('h3 a').href, n.querySelector('h3').textContent, n.querySelector('p').textContent,
      n.querySelector('time').dateTime, n.querySelector('.meta a').href
    ]));
    for (const [i,a] of articles.entries()) {
      const e = read('editions/' + a.day + '.json').edition;
      assert.deepEqual(entries[i], [home+'?day='+e.date, e.headline, e.deck, e.date, e.sourceUrl]);
      assert.equal(a.source_date, e.sourceDate);
    }
    const rows = await page.locator('#month-rows li').evaluateAll(nodes => nodes.map(n => [
      n.querySelector('a').href, n.querySelector('h3').textContent, n.querySelector('time').dateTime,
      n.querySelector('.tag').textContent, n.querySelector('a').rel, n.querySelector('a').target
    ]));
    assert.equal(rows.length, 157);
    assert.deepEqual(rows, data.items.map(a => [a.url, a.title, a.source_date,
      a.category === 'daily_archive' ? '당시 확인' : '추가 확인', 'noopener noreferrer', '_blank']));
    assert.match(await page.locator('#month-coverage').textContent(), /7일.*24일/);
    assert.match(await page.locator('#month-coverage').textContent(), /최신 50건.*빠질 수 있습니다/);
    assert.match(await page.locator('#month-counts').textContent(), /100건.*2027년 1월 1일.*57건/);
    assert.match(await page.locator('#month-days').textContent(), /수신 실패.*12월 16일, 12월 18일/);
    for (const [scope,n] of [['daily_archive',100],['later_capture_only',57]]) {
      await page.locator('#month-scope').selectOption(scope);
      assert.equal(await page.locator('#month-rows li').count(), n);
    }
    await page.locator('#month-q').fill(data.items[0].title);
    assert.equal(await page.locator('#month-rows li').count(), 1);
    await page.locator('#month-q').fill('no-match-xyz');
    assert.equal(await page.locator('#month-rows li').count(), 0);
    console.log('PASS 3 chapters, 7 original decks and source dates, 157 source links, 100 + 57 filters, 24 missing days');

    await page.locator('.month-chapter h3 a').first().click();
    await page.waitForFunction(() => document.querySelector('#featured-video')?.videoWidth > 0);
    assert.equal(page.url(), home + '?day=2026-12-19');
    await published(home+'?review', data);
    await page.goto(local+prefix+'index.html?review');
    await page.locator('#month-file').setInputFiles(path.join(root, 'monthly/2026-12.json'));
    await page.getByText('월간 검토본을 열 수 없습니다.', {exact:false}).waitFor();
    for (const mutate of [
      d => d.schema = 'aigo-monthly-v1',
      d => d.month = '2026-11',
      d => d.published_on = '2027-01-02',
      d => d.items[0].url = 'https://example.invalid/',
      d => d.items[0].checked_on = ['2026-12-31'],
      d => d.items[0].category = 'daily_archive',
      d => d.items.push(d.items[0]),
      d => d.counts.unique++,
      d => d.coverage.without_daily_archive.pop(),
      d => d.sections[0].articles[0].source_date = '2027-01-01'
    ]) {
      response = structuredClone(data);
      mutate(response);
      await hiddenIssue(issue);
    }
    response = data;
    await page.clock.setFixedTime(new Date('2027-01-31T14:59:59Z'));
    await published(home, data);
    assert.ok(!fetched.includes('monthly/2027-01.json'));
    await page.clock.setFixedTime(new Date('2027-01-31T15:00:00Z'));
    await published(folder, january);
    const source = page.locator('.month-chapter h3 a');
    assert.equal(await source.getAttribute('href'), january.items[0].url);
    assert.equal(await source.getAttribute('rel'), 'noopener noreferrer');
    assert.equal(await page.locator('#month-coverage').textContent(), january.coverage.note);
    for (const item of january.items) {
      await page.locator('#month-scope').selectOption(item.category);
      assert.equal(await page.locator('#month-rows a').textContent(),item.title);
    }
    assert.deepEqual(await archiveMonths(), ['2027-01','2026-12']);
    await page.locator('#issues a[href*="?month=2026-12"]').click();
    await page.locator('#month-content').waitFor();
    assert.equal(await page.locator('#month-title').textContent(), data.headline);
    for (catalog of [null, fs.readFileSync(path.join(root,'monthly/issues.txt'),'utf8')]) {
      await published(home, january);
    }
    catalog = null;
    next = null;
    await page.goto(home+'?daily');
    await daily();
    assert.deepEqual(await archiveMonths(), ['2026-12']);
    await published(issue, data);
    assert.deepEqual(await archiveMonths(), ['2026-12']);
    catalog = index;
    for (next of [null, {...january,published_on:'2027-02-02'},
        {...january,schema:'aigo-weekly-review-v1',published_on:null},
        {...january,coverage:{...january.coverage,checked_days:['2027-02-01']}},
        {...january,counts:{unique:2,in_month:2,later_only:0}}]) {
      await published(home, data);
      assert.ok(fetched.includes('monthly/2027-01.json'));
      assert.match(await page.locator('#month-status').textContent(), /이전 호/);
      assert.deepEqual(await archiveMonths(), ['2026-12']);
      await hiddenIssue(home+'?month=2027-01');
    }
    response = next = null;
    await page.goto(folder);
    await daily();
    console.log('PASS KST rollover, future and malformed entries skipped, prior issue and daily fallbacks');
    assert.deepEqual(errors, []);
    console.log('PASS daily video playback metadata, local review isolation, invalid publication and provenance rejected');
  } finally {
    await browser.close();
  }
}
run().catch(error => {console.error(error); process.exitCode = 1;});
