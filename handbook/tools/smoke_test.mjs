// Opens the Starter Handbook in a real browser (desktop 1300px and phone 390px),
// runs the Legend Finder quiz once and the ban tab once, and fails if the page
// throws any error. Used by the Legend Finder refresh workflow before it opens a PR.
//
// Usage: node handbook/tools/smoke_test.mjs
import { chromium } from 'playwright';
import { fileURLToPath, pathToFileURL } from 'url';
import path from 'path';

const here = path.dirname(fileURLToPath(import.meta.url));
const file = pathToFileURL(path.join(here, '..', 'riftbound-starter-handbook.html')).href;
const browser = await chromium.launch();
const problems = [];

for (const width of [1300, 390]) {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  page.on('pageerror', e => problems.push(`${width}px page error: ${e.message}`));
  // Card pictures and prices come from the internet; their failures aren't page errors.
  await page.goto(file, { waitUntil: 'load' });
  await page.waitForTimeout(1500);
  const r = await page.evaluate(async () => {
    const wait = ms => new Promise(r => setTimeout(r, ms));
    const out = {};
    out.legends = (window.RIFT && RIFT.legendFinder && RIFT.legendFinder.legends || []).length;
    document.querySelector('[data-lf-tab="quiz"]')?.click();
    document.querySelector('#lfQuiz .lf-opt')?.click();
    await wait(100);
    document.getElementById('lfGo')?.click();
    await wait(300);
    out.quiz = (document.getElementById('lfResults')?.innerText || '').trim().length;
    document.querySelector('[data-lf-tab="ban"]')?.click();
    await wait(200);
    const pick = document.getElementById('lfBanPick');
    out.banChoices = pick ? pick.options.length - 1 : -1;
    if (pick && pick.options.length > 1) {
      pick.value = pick.options[1].value;
      pick.dispatchEvent(new Event('change', { bubbles: true }));
      await wait(300);
    }
    out.ban = (document.getElementById('lfResults')?.innerText || '').trim().length;
    return out;
  });
  console.log(`${width}px:`, JSON.stringify(r));
  if (!r.legends) problems.push(`${width}px: Legend Finder data missing`);
  if (!r.quiz) problems.push(`${width}px: quiz showed no results`);
  if (r.banChoices > 0 && !r.ban) problems.push(`${width}px: ban tab showed nothing`);
  await page.close();
}
await browser.close();
if (problems.length) {
  console.error(problems.join('\n'));
  process.exit(1);
}
console.log('Page check passed.');
