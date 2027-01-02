import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';
const base=new URL(process.argv[2]);
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH});
const errors=[];
try {
  const page=await browser.newPage({viewport:{width:360,height:810},isMobile:true,hasTouch:true});
  page.setDefaultTimeout(12000);
  page.on('pageerror',e=>errors.push(e.message));
  page.on('response',r=>{if (r.url().startsWith(base.href)&&r.status()>=400)errors.push(r.url());});
  await page.goto(base.href);
  const urls=await page.locator('[data-lesson]').evaluateAll(links=>links.map(a=>a.href));
  let formulas=0,diagrams=0,images=0;
  for (const [n,url] of urls.entries()) {
    const res=await page.goto(url);
    assert.equal(res.status(),200,url);
    await page.waitForFunction(()=>[...document.querySelectorAll('.diagram')].every(el=>el.querySelector('svg')||el.classList.contains('fallback')));
    await page.evaluate(()=>document.fonts.ready);
    const data=await page.evaluate(()=>({
      next:document.querySelector('[data-next]').href,
      width:document.documentElement.scrollWidth, viewport:innerWidth,
      formulas:document.querySelectorAll('.formula').length,
      rendered:document.querySelectorAll('.formula .katex').length,
      failures:[...document.querySelectorAll('.katex-error,.fallback')].map(el=>el.textContent.slice(0,80)),
      diagrams:document.querySelectorAll('.diagram svg').length,
      code:document.querySelectorAll('.snippet pre code').length,
      fragments:[...document.querySelectorAll('article a[href^="#"]')].filter(a=>!document.getElementById(decodeURIComponent(a.hash.slice(1)))).map(a=>a.hash)
    }));
    if (n<urls.length-1)assert.equal(data.next,urls[n+1]);
    if(data.width>data.viewport+1||data.rendered!==data.formulas||data.failures.length||data.fragments.length)
      errors.push([url,data]);
    if(await page.locator('article .photo img').count()){
      const photo=page.locator('article .photo').first();
      assert.ok(await photo.locator('img').evaluate(el=>el.naturalWidth>0));
      await photo.click();
      await page.locator('#zoom[open] .canvas img').waitFor();
      await page.locator('#zoom [data-close]').click();
      images++;
    }
    if(!diagrams&&data.diagrams) {
      await page.locator('figure [data-enlarge]').first().click();
      await page.locator('#zoom[open] .canvas svg').waitFor();
      await page.keyboard.press('Escape');
    }
    diagrams+=data.diagrams;
    formulas+=data.formulas;
  }
  for (const doc of ['projects-triage-readme','projects-triage-results','projects-intent-readme','projects-intent-results','projects-refund-readme','projects-refund-results','projects-architecture-readme','projects-field-readme','projects-field-results','paths-master-readme','projects-systems-readme','projects-quotes-readme','projects-quotes-cases','projects-quotes-workshop','projects-quotes-retrieval','projects-quotes-harness','projects-quotes-release','research-industry']) {
    const res=await page.goto(new URL('doc-'+doc+'.html',base).href);
    assert.equal(res.status(),200,doc);
    await page.waitForFunction(()=>[...document.querySelectorAll('.diagram')].every(el=>el.querySelector('svg')||el.classList.contains('fallback')));
    assert.equal(await page.locator('.fallback').count(),0,doc);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),doc);
  }
  console.log('Checked eighteen project and industry pages');
  console.log('Mobile reading audit' ,urls.length,'lessons',diagrams,'diagrams',formulas,'formulas',images,'pages with zoomable images');
  await page.goto(urls[0]);
  await page.locator('[data-save]').click();
  await page.locator('[data-theme]').click();
  await page.locator('button[data-font]').click();
  await page.goto(base.href);
  assert.equal(await page.locator('[data-saved] a').count(),1);
  assert.equal(await page.locator('html').getAttribute('data-mode'),'dark');
  assert.equal(await page.locator('html').getAttribute('data-font'),'large');
  await page.locator('button.link[data-transfer]').click();
  const [file]=await Promise.all([page.waitForEvent('download'),page.locator('[data-export]').click()]);
  const savedPath=await file.path();
  await page.evaluate(()=>localStorage.clear());
  await page.reload();
  assert.equal(await page.locator('[data-saved] a').count(),0);
  await page.locator('button.link[data-transfer]').click();
  page.once('dialog',d=>d.accept());
  await page.locator('[data-import]').setInputFiles(savedPath);
  await page.locator('[data-saved] a').waitFor();
  assert.deepEqual(errors,[]);
  console.log('Bookmarks, theme, reading size, JSON export and import OK');
} finally { await browser.close(); }
