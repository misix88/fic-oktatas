// AIRAC-összevetés a HungaroControl eAIP két kiadása között.
// Futtatás: nyiss meg bármelyik eAIP-oldalt a böngészőben (https://ais.hungarocontrol.hu/aip/...),
// majd a fejlesztői konzolba illeszd be. A RÉGI és ÚJ dátumot írd át.
// Kimenet: oldalanként a hozzáadott / törölt táblázatsorok + ENR 4.4.1 pontváltozások.
(async () => {
  const REGI = '2026-11-26', UJ = '2027-01-21';
  const B = c => '/aip/' + c + '/' + c + '-AIRAC/html/eAIP/';
  const menu = await (await fetch(B(REGI) + 'LH-menu-en-HU.html')).text();
  const pages = [...new Set(menu.match(/LH-(?:ENR-[1-6](?:\.\d+)+|AD-1\.3|AD-2\.LH[A-Z]{2}|GEN-[0-3](?:\.\d+)+)-en-HU\.html/g) || [])];
  const strip = s => s.replace(/\b\d{1,2} (?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) \d{4}\b/g, '');
  async function units(u) {
    const r = await fetch(u); if (r.status !== 200) return null;
    const d = new DOMParser().parseFromString(await r.text(), 'text/html'), o = [];
    d.querySelectorAll('tr').forEach(tr => { if (tr.querySelector('tr')) return; const s = [...tr.children].map(c => c.textContent.replace(/\s+/g, ' ').trim()).join(' | '); if (s.replace(/[\s|]/g, '')) o.push(strip(s)); });
    d.querySelectorAll('p').forEach(p => { if (!p.closest('tr')) { const s = p.textContent.replace(/\s+/g, ' ').trim(); if (s) o.push(strip(s)); } });
    return o;
  }
  const res = {};
  for (const p of pages) {
    const a = await units(B(REGI) + p), b = await units(B(UJ) + p);
    if (!a || !b) { res[p] = (a ? '' : 'régiben nincs ') + (b ? '' : 'újban nincs'); continue; }
    const sa = new Set(a), sb = new Set(b), add = b.filter(x => !sa.has(x)), rem = a.filter(x => !sb.has(x));
    if (add.length || rem.length) res[p] = { uj: add, regi: rem };
  }
  console.log(JSON.stringify(res, null, 1));
})();
