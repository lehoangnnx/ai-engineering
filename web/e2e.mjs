// node web/e2e.mjs http://localhost:8000/ai-engineering/
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { chromium } from 'playwright-core';

const home = new URL(process.argv[2]);
const map = await readFile(new URL('../practice/map.md', import.meta.url), 'utf8');
const master = await readFile(new URL("../paths/master/README.md", import.meta.url), "utf8");
const coreCount = map.match(/^\| \[[^|\n]+? · /gm)?.length;
const count = (map+"\n"+master).match(/^\| \[[^|\n]+? · /gm)?.length;
assert.ok(count > 1, 'No lesson rows found in practice/map.md');

async function checkWidth(page) {
  const { width, viewport } = await page.evaluate(() => ({
    width: document.documentElement.scrollWidth, viewport: innerWidth
  }));
  assert.equal(viewport, page.viewportSize().width, 'Wrong viewport, check the viewport meta tag');
  assert.ok(width <= viewport + 1, `Horizontal overflow at ${page.url()}: ${width} > ${viewport}`);
}

async function follow(page, link, expected) {
  await link.waitFor();
  const target = await link.evaluate(a => a.href);
  assert.ok(target.startsWith(home.href), `Link left the course: ${target}`);
  if (expected) assert.equal(target.split('#')[0], expected.split('#')[0]);
  await link.click();
  await page.waitForURL(target);
  await page.locator('article').first().waitFor();
  await page.evaluate(() => document.fonts.ready);
  await checkWidth(page);
}

async function exercise(context, mobile) {
  const errors = [];
  context.on('page', tab => tab.on('pageerror', e => errors.push(e.stack || e.message)));
  context.on('response', response => {
    if (response.url().startsWith(home.href) && response.status() >= 400)
      errors.push(`${response.status()} ${response.url()}`);
  });

  let page = await context.newPage();
  await page.goto(home.href);
  if (process.env.GITHUB_SHA) {
    const rev=process.env.GITHUB_SHA.slice(0,12);
    assert.equal(await page.locator('meta[name="course-revision"]').getAttribute('content'),rev);
    assert.equal(await page.locator('link[rel="stylesheet"]').first().getAttribute('href'),'style.css?v='+rev);
    console.log('Verified release',rev,home.href);
  }
  await page.locator('a[data-start]').waitFor();
  await checkWidth(page);
  const lens=page.locator('button[data-search] svg');
  assert.ok(await lens.evaluate(el=>el.getBoundingClientRect().width>=16 && parseFloat(getComputedStyle(el).paddingLeft)===0),'Search icon must be visible');
  const links = await page.locator('main a[data-lesson]').evaluateAll(as => as.map(a => a.href));
  assert.equal(links.length, count);
  assert.equal(new Set(links).size, count);
  assert.equal(await page.locator('details[data-chapter]').first().evaluate(el => el.open), true);
  await follow(page, page.locator('a[data-start]'), links[0]);

  // Closing the tab rules out the browser's own back/forward scroll restoration.
  const headings = page.locator('article h2[id]');
  const middle = headings.nth(Math.floor(await headings.count() / 2));
  const snapshot = await middle.evaluate(el => {
    const previous = localStorage.getItem('ae.v1');
    scrollTo({ top: scrollY + el.getBoundingClientRect().top - 96, behavior: 'instant' });
    return { id: el.id, top: el.getBoundingClientRect().top, y: scrollY, previous };
  });
  assert.ok(snapshot.y > 300, 'Scroll test must leave the top of the lesson');
  await page.waitForFunction(old => localStorage.getItem('ae.v1') !== old, snapshot.previous);
  await page.close();

  page = await context.newPage();
  await page.goto(home.href);
  await follow(page, page.locator('a[data-start]'), links[0]);
  await page.waitForFunction(({ id, top }) =>
    Math.abs(document.getElementById(id).getBoundingClientRect().top - top) <= 80,
    { id: snapshot.id, top: snapshot.top });
  const restored = await page.evaluate(() => scrollY);
  const complete = page.locator('button[data-complete]:visible').first();
  assert.equal(await complete.getAttribute('aria-pressed'), 'false');
  await complete.click();
  await page.locator('button[data-complete][aria-pressed="true"]:visible').first().waitFor();
  await page.reload();
  await page.locator('button[data-complete][aria-pressed="true"]:visible').first().waitFor();
  await follow(page, page.locator('a[data-next]:visible').first(), links[1]);

  await page.locator('[data-search]:visible').first().click();
  const term=await page.locator('a[data-lesson] .code').last().textContent();
  await page.locator('input[type=search]:visible').first().fill(term);
  const result = page.locator('a[data-result]').filter({ hasText: term }).first();
  await result.waitFor();
  await follow(page, result);
  if (mobile) {
    await page.locator('[data-menu]:visible').first().click();
    await page.waitForFunction(() => {
      const drawer = document.querySelector('[data-drawer]');
      const rect = drawer?.getBoundingClientRect();
      return rect?.height && Math.min(innerWidth, rect.right) - Math.max(0, rect.left) > 160;
    });
    await checkWidth(page);
  }
  await page.goto(home.href);
  await follow(page,page.locator('[data-project]'));
  await page.waitForSelector('article .diagram svg');
  await follow(page,page.locator('article a[href="doc-projects-quotes-cases.html"]').first());
  const cases=page.locator('article a[href$="#bao-gia"]');
  assert.equal(await cases.count(),coreCount);
  await follow(page,cases.first(),links[0]);
  await page.locator('article #bao-gia').waitFor({state:'attached'});
  console.log('Quote project and',coreCount,'cases OK');
  await page.goto(home.href);
  await follow(page,page.locator('[data-master]'));
  await follow(page,page.locator('article a[href="bai-d1.html"]').first());
  await page.locator('button[data-complete]:visible').first().click();
  await page.goto(home.href);
  assert.equal(await page.locator('a[data-start]').getAttribute('href'),'bai-d2.html');
  await page.locator('[data-search]:visible').first().click();
  await page.locator('input[type=search]:visible').first().fill('HyDE');
  await follow(page,page.locator('a[data-result="H3"]'));
  console.log('Master map, D1 to D2, HyDE search OK');
  await page.goto(home.href);
  await follow(page,page.locator('[data-field]'));
  const overview=page.url();
  for (let n=1;n<=7;n++){
    if(n>1) await page.goto(overview);
    const fieldLinks=page.locator('article table a[href$="#chay-that"]');
    assert.equal(await fieldLinks.count(),7);
    await follow(page,fieldLinks.nth(n-1),new URL('bai-d'+n+'.html',home).href);
    await page.locator('article #chay-that').waitFor({state:'attached'});
    await follow(page,page.locator('article a[href="doc-projects-field-results.html#d'+n+'"]'));
    await page.locator('article #d'+n).waitFor({state:'attached'});
  }
  console.log('Seven applied projects and all report links OK');
  await page.goto(home.href);
  await follow(page,page.locator('[data-architecture]'));
  await follow(page,page.locator('article a[href="bai-k1.html"]').first());
  for(const n of [2,3,4]){
    await follow(page,page.locator('a[data-next]:visible').first(),new URL('bai-k'+n+'.html',home).href);
  }
  await follow(page,page.locator('article a[href="doc-projects-architecture-readme.html#bao-ve"]'));
  await page.locator('article #bao-ve').waitFor({state:'attached'});
  console.log('Architecture K1 to K4 and design review OK');
  await follow(page,page.locator('article a[href="doc-projects-refund-readme.html"]').first());
  const refund=page.url();
  await follow(page,page.locator('article a[href="doc-projects-refund-results.html"]').first());
  await page.locator('article #eval').waitFor({state:'attached'});
  await follow(page,page.locator('article a[href="doc-projects-intent-readme.html"]').first());
  await follow(page,page.locator('article a[href="doc-projects-intent-results.html"]').first());
  await page.locator('article #doi-chieu').waitFor({state:'attached'});
  console.log('Refund direction and model comparison OK');
  await follow(page,page.locator('article a[href="doc-projects-triage-readme.html"]').first());
  const strict=page.locator('[data-metric="intent"]');
  await strict.getByText(/128 đúng/).waitFor();
  await page.locator('#tr-set').selectOption('bank');
  await page.locator('#tr-model').selectOption('gemma3:12b');
  await strict.getByText(/64 đúng/).waitFor();
  await page.locator('#tr-cost').fill('12');
  assert.equal(await page.locator('#tr-factor').textContent(),'12 lần');
  await page.locator('#tr-set').selectOption('all');
  await strict.getByText(/224 đúng/).waitFor();
  await checkWidth(page);
  await follow(page,page.locator('article a[href="doc-projects-triage-results.html"]').first());
  await page.locator('article #sai-sot').waitFor({state:'attached'});
  console.log('Triage calculator and audit of 16 errors OK');
  for (let n=1;n<=4;n++) {
    await page.goto(new URL('bai-k'+n+'.html#tich-hop',home).href);
    await follow(page,page.locator('article a[href="doc-projects-refund-readme.html#k'+n+'"]'),refund);
    await page.locator('article #k'+n).waitFor({state:'attached'});
  }
  console.log('Refund workshop, evidence and four lesson links OK');
  assert.deepEqual(errors, []);
  console.log(`${mobile ? 'Mobile' : 'Desktop'} OK · ${count} lessons · scroll ${snapshot.y} → ${restored} · completion, next, search${mobile ? ', drawer' : ''}`);
}

const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH });
try {
  for (const viewport of [{ width: 1440, height: 960 }, { width: 390, height: 844 }]) {
    const mobile = viewport.width < 600;
    const context = await browser.newContext({ viewport, isMobile: mobile, hasTouch: mobile });
    context.setDefaultTimeout(15000);
    try {
      await exercise(context, mobile);
    } finally {
      await context.close();
    }
  }
} finally {
  await browser.close();
}
