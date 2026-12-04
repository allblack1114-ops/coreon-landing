'use strict';
// 2026-12-04 대표 확정(COREON-EXECUTION-20261204-005): 전면 유료화 확정 단가 및 미승인 할인 금지 검증
const assert=require('node:assert/strict');
const fs=require('node:fs');
const read=p=>fs.readFileSync(p,'utf8');
const ko=read('pricing.html');
const en=read('en/pricing.html');
const sitemap=read('sitemap.xml');
const axis=JSON.parse(read('release-axis.json'));
assert.match(axis.releaseAxis,/^v\d+\.\d+(?:\.\d+)?$/);
assert.equal(axis.operationsRelease,axis.releaseAxis);
assert.equal(axis.packageVersion,'28.33.0');
const required={ko:['월 198,000원','월 690,000원','24,000,000원'],en:['KRW 198,000','KRW 690,000','KRW 24,000,000']};
const allowed={ko:['198,000원','217,800원','690,000원','759,000원','24,000,000원','26,400,000원','89,000원','99,000원','390,000원','396,000원'],en:['KRW 198,000','KRW 217,800','KRW 690,000','KRW 759,000','KRW 24,000,000','KRW 26,400,000','KRW 89,000']};
for(const [name,html,canon,lang] of [['Korean',ko,'https://www.coreon-global.com/pricing.html','ko'],['English',en,'https://www.coreon-global.com/en/pricing.html','en']]){
  assert(!html.includes('noindex'),`${name} launch price page must be indexable`);
  assert(html.includes(`<link rel="canonical" href="${canon}">`),`${name} canonical`);
  for(const p of required[lang]) assert(html.includes(p),`${name} launch price missing: ${p}`);
  const prices=(html.replace(/<style[\s\S]*?<\/style>/,'').match(/(?:KRW\s*[0-9][0-9,]*|[0-9][0-9,]*원)/g)||[]);
  for(const p of prices) assert(allowed[lang].some(a=>a.endsWith(p)||a===p||p.endsWith(a.replace(/^월 /,''))),`${name} unexpected public price: ${p}`);
  assert(/별도 견적|Custom quote/.test(html),`${name} enterprise must note custom quote`);
  assert(!/(?:(?:^|[^0-9,])0원|KRW 0|1,980,000|2개월 무료|2 months free|18,000,000|15,000,000|11,000,000|USD|달러)/.test(html),`${name} must not expose deprecated free tier, unapproved discounts, or legacy prices`);
  assert(/VAT 별도|VAT excluded/.test(html),`${name} VAT notice`);
  assert(/면제를 보장하지 않|does not guarantee exemption/.test(html),`${name} liability boundary`);
}
assert(sitemap.includes('https://www.coreon-global.com/pricing.html')&&sitemap.includes('https://www.coreon-global.com/en/pricing.html'),'launch pricing pages must be in the sitemap');
console.log(`PASS ${axis.releaseAxis} commercial authority: EXEC-005 paid-only pricing verified`);
