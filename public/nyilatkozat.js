/* FIC térkép – jogi nyilatkozat és felhasználási feltételek.
   Első megnyitáskor (és a szöveg minden új változatánál) elfogadásra vár; később a „Jogi nyilatkozat” linkről vagy a #nyilatkozat címről olvasható.
   window.ficDisclOpen(force), window.ficDisclText(), window.FIC_DISCL_V */
(function(){
var V = '2026-12-21', KEY = 'ficDiscl';
function lg(){ try { return localStorage.getItem(KEY); } catch(e) { return null; } }
function ls(v){ try { localStorage.setItem(KEY, v); } catch(e) {} }
var S = [
 ['Az oldal jellege', 'A FIC térkép magánkezdeményezésre készült, nem hivatalos szemléltető segédlet a Budapest FIR légtérszerkezetének és a szomszédos egységeknek az áttekintéséhez. Nem a HungaroControl Zrt., nem légiforgalmi hatóság és nem más légiforgalmi szolgáltató kiadványa: ezek a szervezetek nem készítették, nem ellenőrizték és nem hagyták jóvá, a tartalmáért nem felelnek.'],
 ['Nem műveleti célú', 'Az oldal nem használható légiforgalmi szolgáltatás nyújtására vagy támogatására, repülés tervezésére vagy végrehajtására, navigációra, sem bármilyen üzemi vagy biztonsági döntés alapjául. Műveleti célra kizárólag a hatályos AIP, AIP SUP, AIC, NOTAM, valamint az egységre vonatkozó érvényes előírások és utasítások az irányadók.'],
 ['Nem hivatalos képzési anyag', 'Az oldal nem jóváhagyott képzési anyag: nem része semmilyen hatóság vagy szolgáltató által elfogadott képzési programnak, és nem helyettesíti a hivatalos képzést, gyakorlatot, értékelést, vizsgát vagy kézikönyvet. A gyakorlók és kvízek eredménye nem igazol jártasságot vagy képesítést.'],
 ['Az adatok', 'Az adatok nyilvános hivatalos forrásokból (elsősorban az AIP-kből, a megjelölt AIRAC-ciklus szerint) származnak, saját feldolgozásban és egyszerűsítve. Hibát, hiányt vagy elavult adatot tartalmazhatnak, és a hivatalos kiadások változását késve vagy egyáltalán nem követhetik. Az élő adatok (forgalom, időjárás, radarkép) harmadik féltől származnak, késhetnek, hiányosak vagy pontatlanok lehetnek.'],
 ['A felelősség kizárása', 'Az oldal díjmentesen, „ahogy van” alapon érhető el, a pontosságára, teljességére, időszerűségére vagy egy adott célra való alkalmasságára vonatkozó bármilyen szavatosság vagy garancia nélkül. A készítő a jogszabályok által megengedett legteljesebb mértékben kizárja a felelősségét az oldal használatából vagy a használat lehetetlenségéből eredő közvetlen vagy közvetett kárért. A felelősség nem zárható ki ott, ahol ezt jogszabály tiltja, így különösen a szándékosan vagy súlyos gondatlansággal okozott, illetve az életet, testi épséget vagy egészséget megsértő károkozásért.'],
 ['Szellemi tulajdon', 'A felhasznált AIP-adatok a kiadó légiforgalmi szolgáltatók (a magyar AIP esetén a HungaroControl Zrt.) szerzői jogi védelme alatt állnak. Az oldal felépítése, szövegei, ábrái, gyakorlói és kvízei a készítő szellemi alkotásai. Ezek másolása, terjesztése, átdolgozása vagy kereskedelmi felhasználása csak a készítő előzetes írásos engedélyével megengedett. A térképalapok és az élő adatok a saját licencük szerint, a feltüntetett forrásmegjelöléssel használhatók.'],
 ['Adatkezelés', 'A beállítások, a haladás és az elfogadás ténye csak a böngésződben tárolódik. A ranglistára csak az általad megadott becenév és az eredmény kerül. Az oldal nem kér és nem tárol személyes adatot; a tárhelyszolgáltató a működéshez szükséges technikai naplókat (például IP-címet) a saját feltételei szerint kezelheti.'],
 ['Elfogadás', 'Az „Elfogadom” gombbal kijelented, hogy a nyilatkozatot elolvastad, tudomásul vetted, és az oldalt kizárólag ennek megfelelően, saját felelősségedre használod. Ha nem fogadod el, kérjük, ne használd az oldalt. A nyilatkozat módosulásakor az oldal újra kéri az elfogadást.']
];
function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); }
function text(){ return S.map(function(x, i){ return (i+1)+'. '+x[0]+'\n'+x[1]; }).join('\n\n'); }
function css(){ if (document.getElementById('dsCss')) return; var s = document.createElement('style'); s.id = 'dsCss';
 s.textContent = '#dsM{position:fixed;inset:0;z-index:99995;background:rgba(10,20,30,.6);display:flex;align-items:center;justify-content:center;padding:14px}'
  + '#dsM .bx{background:var(--pn,#fff);color:var(--tx,#1b2631);border-radius:14px;max-width:640px;width:100%;max-height:92vh;display:flex;flex-direction:column;box-shadow:0 12px 44px rgba(0,0,0,.4);font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}'
  + '#dsM .hd{display:flex;align-items:center;gap:10px;padding:16px 18px 8px}#dsM h2{flex:1;margin:0;font-size:19px}'
  + '#dsM .ld{margin:0 18px 8px;padding:9px 12px;border-left:5px solid #c0392b;background:rgba(192,57,43,.08);border-radius:6px;font-size:13.5px}'
  + '#dsM .bd{overflow:auto;padding:0 18px;flex:1;min-height:80px}#dsM .bd h3{font-size:14px;margin:12px 0 2px}#dsM .bd p{margin:0;font-size:13.5px;color:var(--tx,#2c3e50)}'
  + '#dsM .ft{padding:12px 18px 16px;border-top:1px solid var(--pb,#dde3e8)}#dsM label{display:flex;gap:8px;align-items:flex-start;cursor:pointer;font-size:13.5px;margin-bottom:10px}#dsM label input{margin-top:3px;width:18px;height:18px}'
  + '#dsM .ok{width:100%;min-height:46px;border:0;border-radius:10px;background:#1f4e79;color:#fff;font:700 15px system-ui,sans-serif;cursor:pointer}#dsM .ok:disabled{opacity:.4;cursor:not-allowed}'
  + '#dsM .vr{font-size:11.5px;color:var(--tm,#6b7a87);margin-top:8px;text-align:center}'
  + '@media print{#dsM{display:none!important}}';
 document.head.appendChild(s); }
function open(force){
 if (document.getElementById('dsM')) return;
 var acc = lg() === V; if (!force && acc) return; css();
 var m = document.createElement('div'); m.id = 'dsM'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'dsT');
 m.innerHTML = '<div class="bx"><div class="hd"><h2 id="dsT">Jogi nyilatkozat és felhasználási feltételek</h2>'+(acc ? '<button class="ldx" id="dsX" title="Bezár" aria-label="Bezárás">✕</button>' : '')+'</div>'
  + '<div class="ld"><b>Nem éles és nem hivatalos oktatási célú oldal.</b> Ez egy nem hivatalos szemléltető segédlet: sem műveleti (éles) használatra, sem hivatalos képzési célra nem készült. Műveleti célra mindig a hatályos AIP és NOTAM, valamint az érvényes előírások az irányadók.</div>'
  + '<div class="bd">'+S.map(function(x, i){ return '<h3>'+(i+1)+'. '+esc(x[0])+'</h3><p>'+esc(x[1])+'</p>'; }).join('')+'<div style="height:6px"></div></div>'
  + '<div class="ft">'+(acc ? '<div class="vr">Elfogadva ebben a böngészőben. Változat: '+V+'</div>'
    : '<label><input type="checkbox" id="dsC"> Elolvastam és tudomásul veszem: az oldalt nem műveleti és nem hivatalos képzési célra, saját felelősségemre használom.</label><button class="ok" id="dsOk" disabled>Elfogadom</button><div class="vr">Változat: '+V+'</div>')+'</div></div>';
 document.body.appendChild(m);
 var close = function(){ m.remove(); document.removeEventListener('keydown', kd, true); };
 var kd = function(e){ if (e.key === 'Escape' && lg() === V) { e.stopPropagation(); close(); } };
 document.addEventListener('keydown', kd, true);
 if (acc) { m.querySelector('#dsX').onclick = close; m.addEventListener('click', function(e){ if (e.target === m) close(); }); m.querySelector('#dsX').focus(); return; }
 var c = m.querySelector('#dsC'), b = m.querySelector('#dsOk');
 c.onchange = function(){ b.disabled = !c.checked; };
 b.onclick = function(){ if (!c.checked) return; ls(V); close(); };
 c.focus();
}
window.ficDisclOpen = open; window.ficDisclText = text; window.FIC_DISCL_V = V;
document.addEventListener('click', function(e){ var a = e.target.closest && e.target.closest('[data-discl]'); if (a) { e.preventDefault(); open(true); } });
function boot(){
 if (/^#nyilatkozat$/.test(location.hash)) { open(true); return; }
 /* automatizált (fejlesztői) tesztben csak kérésre (?discl=1), hogy a többi tesztet ne takarja el */
 if (navigator.webdriver && !/[?&]discl=1/.test(location.search)) return;
 if (window.FIC_DISCL_NOAUTO) return;
 open(false);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
