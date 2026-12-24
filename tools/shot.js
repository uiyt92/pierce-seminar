// index.html 의 49장을 1920×1080 PNG 로 뽑는다.
// 쓰는 법: node tools/shot.js <화면을 담을 폴더> [장 번호,장 번호…]
// playwright-core 를 못 찾으면 PLAYWRIGHT_CORE 환경 변수에 그 폴더 경로를 준다.
const path = require('path');
const fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');

(async () => {
  const [out, only] = process.argv.slice(2);
  if (!out) { console.error('화면을 담을 폴더를 적어 주세요.'); process.exit(1); }
  fs.mkdirSync(out, { recursive: true });
  const deck = path.resolve(__dirname, '..').replace(/\\/g, '/');
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  const errs = [];
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  p.on('requestfailed', r => errs.push('FAIL ' + r.url()));
  await p.goto('file:///' + deck + '/index.html?all', { waitUntil: 'networkidle' });
  await p.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  });
  const fonts = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight).filter((v, i, a) => a.indexOf(v) === i));
  const total = await p.locator('.slide').count();
  const list = only ? only.split(',').map(Number) : Array.from({ length: total }, (_, i) => i + 1);
  for (const n of list) await p.locator('#s' + n).screenshot({ path: `${out}/s${String(n).padStart(2, '0')}.png` });
  console.log(JSON.stringify({ slides: list.length, fonts, errs: errs.slice(0, 5) }));
  await b.close();
})();
