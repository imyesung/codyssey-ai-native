'use strict';
// Chrome regression tests. All HTTP requests are fulfilled from this checkout.
const {chromium} = require('playwright');
const path = require('node:path');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const base = 'http://127.0.0.1';
const day = '2026-12-19';
const archive = '/editions/' + day + '.json';
const read = file => JSON.parse(fs.readFileSync(path.join(root, file), 'utf8'));
const latest = read(archive);
const settle = page => page.evaluate(() => new Promise(resolve =>
  requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(resolve)))));
const logo = page => page.locator('.brand').evaluate(el => {
  const rect = el.getBoundingClientRect();
  return [rect.x, rect.y + scrollY, rect.width, rect.height];
});

async function run() {
  const browser = await chromium.launch({channel:'chrome', headless:true});
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(7000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    let todayStatus = 503, mode = 'normal';
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const file = path.resolve(root, '.' + decodeURIComponent(url.pathname));
      if (url.origin !== base || !file.startsWith(root + path.sep)) {
        errors.push('Unexpected request');
        return route.abort();
      }
      if (url.pathname === '/today.json' && todayStatus !== 200) {
        return route.fulfill({status:todayStatus, body:'Unavailable'});
      }
      if (url.pathname === archive && mode !== 'normal') {
        if (mode === 'wrong-day') return route.fulfill({json:read('editions/2026-12-13.json')});
        const text = structuredClone(latest);
        delete text.edition.videoUrl;
        delete text.edition.videoSeconds;
        return route.fulfill({json:text});
      }
      return route.fulfill({path:file});
    });
    async function open(suffix = '?daily') {
      await page.goto(base + '/index.html' + suffix);
      await page.waitForFunction(expected => document.querySelector('#featured-story')?.dataset.edition === expected, day);
      await page.locator('#editions a[href^="./index.html?day="]').first().waitFor();
      assert.equal(await page.locator('#featured-story').innerText(), latest.edition.headline);
      assert.equal(await page.locator('#monthly').count(), 0);
      if (mode === 'normal') {
        await page.waitForFunction(() => document.querySelector('#featured-video')?.videoWidth > 0);
        assert.equal(await page.locator('#featured-video').getAttribute('src'), latest.edition.videoUrl);
        const dates = await page.locator('#videos li:has(a[href$="#featured-video"]) time')
          .evaluateAll(nodes => nodes.map(n => n.dateTime));
        assert.equal(dates.length, 7);
        assert.equal(new Set(dates).size, 7);
      }
    }
    for (todayStatus of [503, 404]) {
      await open();
      await page.locator('#info').waitFor();
      console.log('PASS', todayStatus, 'today unavailable, latest valid archive, seven distinct videos');
    }
    mode = 'wrong-day';
    await page.goto(base + '/index.html?daily');
    await page.locator('#info').waitFor();
    assert.equal(await page.locator('#featured-story').getAttribute('data-edition'), '2026-12-14');
    console.log('PASS mismatched archive rejected, embedded edition retained');
    todayStatus = 200;
    mode = 'text';
    await open('?day=' + day);
    assert.equal(await page.locator('#edition-story video, .edition-film').count(), 0);
    assert.equal(await page.locator('.edition-grid.no-film').count(), 1);
    assert.equal(await page.locator('#videos a[href$="#featured-video"]').count(), 6);
    console.log('PASS text-only edition has no player or video link');
    mode = 'normal';
    for (const hash of ['#items','#featured-story','#featured-video']) {
      // A fresh visit must resolve the legacy URL before the monthly home renders.
      await page.goto('about:blank');
      await open(hash);
      assert.ok(await page.locator(hash).isVisible());
      console.log('PASS legacy daily permalink', hash);
    }
    for (const [width,height] of [[1440,960],[768,1024],[390,844],[320,780]]) {
      await page.setViewportSize({width,height});
      for (const suffix of ['?daily', '?day=' + day]) {
        await open(suffix);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        const brand = await logo(page);
        await page.locator('#q').fill('특허검색의');
        await page.locator('#rows a[href="#featured-story"]').click();
        await page.locator('#featured-back').click();
        await page.waitForFunction(url => document.activeElement?.dataset.liveSource === url, latest.edition.sourceUrl);
        assert.ok(await page.locator('#featured-back').isHidden());
        assert.equal(await page.locator('#q').inputValue(), '특허검색의');
        await page.locator('#q').fill('DDP');
        const link = page.locator('#rows a[data-live-source$="3188085"]');
        await link.evaluate(a => a.scrollIntoView({block:'center'}));
        await settle(page);
        const y = await page.evaluate(() => scrollY);
        assert.ok(y > 0);
        await link.click();
        await page.locator('.reader-back').waitFor();
        await settle(page);
        assert.deepEqual(await logo(page), brand);
        await page.locator('.reader-back').click();
        await page.waitForFunction(() => document.activeElement?.dataset.liveSource?.endsWith('3188085'));
        await settle(page);
        assert.equal(await page.locator('#q').inputValue(), 'DDP');
        assert.equal(await page.evaluate(() => scrollY), y);
        assert.deepEqual(await logo(page), brand);
        console.log('PASS', width, suffix, 'featured + archived article return, scrollY', y, 'logo', brand);
      }
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}
run().catch(error => {console.error(error); process.exitCode = 1;});
