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
const read = file => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));
const data = read('monthly/2026-12.json');
const articles = data.sections.flatMap(s => s.articles);

async function run() {
  const browser = await chromium.launch({channel:'chrome', headless:true});
  try {
    const page = await browser.newPage({timezoneId:'America/New_York'});
    page.setDefaultTimeout(7000);
    const errors = [], fetched = [];
    let response = data;
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const name = decodeURIComponent(url.pathname.slice(prefix.length));
      const file = path.resolve(root, name);
      if (![site,local].includes(url.origin) || !url.pathname.startsWith(prefix) || !file.startsWith(root + path.sep)) {
        errors.push('Unexpected request');
        return route.abort();
      }
      fetched.push(name);
      if (name === 'monthly/2026-12.json') return route.fulfill({json:response});
      return route.fulfill({path:file});
    });

    const hiddenIssue = async url => {
      await page.goto(url);
      await page.getByText('해당 월의 지면을 열 수 없습니다.', {exact:false}).waitFor();
      assert.equal(await page.locator('#month-rows a,#month-file,.month-chapter').count(), 0);
      await page.locator('#editions a[href*="?day="]').first().waitFor();
    };
    await page.clock.setFixedTime(new Date('2026-12-31T14:59:59Z'));
    await page.goto(home);
    assert.ok(await page.locator('#latest-month').isHidden());
    await hiddenIssue(issue);
    await hiddenIssue(home + '?month=../today');
    assert.ok(!fetched.some(name => name.startsWith('monthly/')));
    console.log('PASS KST publication boundary and malformed month, no premature monthly fetch');

    await page.clock.setFixedTime(new Date('2026-12-31T15:00:00Z'));
    for (const [width,height] of [[1440,960],[768,1024],[390,844],[320,780]]) {
      await page.setViewportSize({width,height});
      await page.goto(home);
      await page.waitForFunction(() => document.querySelector('#featured-story')?.dataset.edition === '2026-12-19');
      const link = page.locator('#latest-month');
      assert.equal(await link.locator('strong').textContent(), data.headline);
      assert.ok((await link.boundingBox()).y < height / 3);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      const logo = await page.locator('.brand').boundingBox();
      fetched.length = 0;
      await link.click();
      await page.locator('#month-content').waitFor();
      await page.locator('#editions a[href*="?day="]').first().waitFor();
      assert.equal(page.url(), issue);
      assert.deepEqual(await page.locator('.brand').boundingBox(), logo);
      assert.equal(await page.locator('#month-title').textContent(), data.headline);
      assert.equal(await page.locator('#month-feature .edition-deck').textContent(), data.intro);
      assert.equal(await page.locator('#monthly .edition-stamp time').getAttribute('datetime'), '2027-01-01');
      assert.equal(await page.locator('#month-file,video').count(), 0);
      assert.equal(await page.locator('#editions a[href*="?day="]').count(), 7);
      assert.equal(await page.locator('#videos a[href$="#featured-video"]').count(), 7);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      assert.ok(!fetched.includes('today.json'));
      console.log('PASS', width, 'front page → December issue, wordmark, 7 daily links, 7 video links, no overflow');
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
    await page.goto(home+'?review');
    await page.locator('#featured-story').waitFor();
    assert.equal(await page.locator('#monthly').count(), 0);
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
    assert.deepEqual(errors, []);
    console.log('PASS daily video playback metadata, local review isolation, invalid publication and provenance rejected');
  } finally {
    await browser.close();
  }
}
run().catch(error => {console.error(error); process.exitCode = 1;});
