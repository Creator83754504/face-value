const { chromium } = require('playwright');
const path = require('path');
const [html, pdf] = [process.argv[2], process.argv[3]];
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  await pg.goto('file://' + path.resolve(html));
  await pg.waitForTimeout(400);
  const r = await pg.evaluate(() => [...document.querySelectorAll('.page')].map((e, i) => {
    const R = e.getBoundingClientRect(); let mb = 0, mr = 0;
    e.querySelectorAll('*').forEach(c => { if (c.children.length && !['TD','P','LI','SPAN','DIV'].includes(c.tagName)) return; if (c.children.length && c.tagName==='DIV' && !c.classList.contains('task')) return; const q = c.getBoundingClientRect(); if (q.width && q.height) { mb = Math.max(mb, q.bottom - R.top); mr = Math.max(mr, q.right - R.left); } });
    return { page: i + 1, h: Math.round(R.height), usedH: Math.round(mb), w: Math.round(R.width), usedW: Math.round(mr) };
  }));
  for (const x of r) console.log(JSON.stringify(x), (x.usedH > x.h - 17 || x.usedW > x.w - 20) ? '<-- OVERFLOW' : '');
  await pg.pdf({ path: path.resolve(pdf), preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
