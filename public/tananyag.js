/* ===== Tananyag: első indítás (szerep + nyilatkozat) és tanulási útvonal =====
   Független modul: az index.html Tanulás csoportjában a „Tananyag” fülbe (#tanHost) rajzol.
   A tartalom forrásai a leckéknél; minden lecke csak hivatalos forrásra (AIP, SERA, ICAO) hivatkozik. */
(function(){
'use strict';
var NOTICE_V = '2026-12';
function F(){ return window.__fic || {}; }
var AIP14 = ['AIP Hungary ENR 1.4 (AIRAC 2026-11-26)', 'https://ais-en.hungarocontrol.hu/aip/2026-11-26/2026-11-26-AIRAC/html/eAIP/LH-ENR-1.4-en-HU.html'];
var SERA = ['SERA – 923/2012/EU végrehajtási rendelet', 'https://eur-lex.europa.eu/eli/reg_impl/2012/923/oj'];
var R373 = ['2017/373/EU végrehajtási rendelet (Part-ATS)', 'https://eur-lex.europa.eu/eli/reg_impl/2017/373/oj'];
var ANX11 = ['ICAO Annex 11 – Air Traffic Services, 5. fejezet', ''];
var D4444 = ['ICAO Doc 4444 (PANS-ATM)', ''];
var D8643 = ['ICAO Doc 8643 – típusjelölők', 'https://www.icao.int/publications/doc-8643-aircraft-type-designators'];
var APP = ['A térkép saját adatai (AIP ENR 2.1–2.2, ENR 4.4.1, ENR 6)', ''];

/* --- leckék --- */
var L = [
 { id:'fis', lvl:'Kezdő', min:8, t:'Mit csinál a FIC?', goal:'Megérted, mit ad és mit nem ad a repüléstájékoztató szolgálat.',
   pts:[
    ['A repüléstájékoztató szolgálat (FIS) tanácsot és információt ad a repülés biztonságos és hatékony végrehajtásához. Engedélyt nem ad, elkülönítést nem végez.', R373],
    ['A Budapest FIR-ben FIS és riasztó szolgálat minden légtérosztályban jár, kivéve a koordinált légtereket, az ugrózónákat és a műrepülő légtereket.', AIP14],
    ['A G légtérben IFR és VFR között sincs elkülönítés: a FIS kérésre jár, az összeütközés elkerülése a pilóta felelőssége. A FIC forgalmi tájékoztatással segít.', AIP14],
    ['A riasztó szolgálat három fázisa: bizonytalansági (INCERFA), riasztási (ALERFA), vészhelyzeti (DETRESFA).', ANX11]
   ],
   act:[['🗺️ Térkép tanuló nézetben', 'preset:tan'], ['🧭 Szektor eszköz', 'tab:sec']],
   qs:[
    { q:'Ad-e a FIC elkülönítést a G légtérben?', o:['Igen, IFR és IFR között', 'Nem, információt és tanácsot ad', 'Csak VFR és VFR között'], a:1, e:'G légtérben az elkülönítés „NIL” IFR-re és VFR-re is (ENR 1.4).' },
    { q:'Melyik a riasztó szolgálat második fázisa?', o:['INCERFA', 'ALERFA', 'DETRESFA'], a:1, e:'Sorrend: INCERFA → ALERFA → DETRESFA.' },
    { q:'Hol NEM jár FIS és riasztó szolgálat a Budapest FIR-ben?', o:['TIZ-ben', 'Koordinált légtérben, ugrózónában, műrepülő légtérben', '4000 ft AMSL alatt'], a:1, e:'Ez a három kivétel az ENR 1.4-ben.' }
   ] },
 { id:'air', lvl:'Kezdő', min:10, t:'A Budapest FIR légtérszerkezete', goal:'Tudod, melyik légtérosztály hol van, és miért 9500 ft a térkép teteje.',
   pts:[
    ['C osztály: az ellenőrzött légtér FL660 alatt (kivéve a Kosice TMA2-t). D osztály: csak a Kosice TMA2. G osztály: a nem ellenőrzött légtér 9500 ft (2900 m) AMSL alatt.', AIP14],
    ['A, B, E és F osztályú légtér a Budapest FIR-ben nincs.', AIP14],
    ['Ezért mutatja a térkép a GND–9500 ft sávot: ez a FIC munkaterülete, fölötte C osztály és légiforgalmi irányítás van.', APP],
    ['TIZ-ben (repülőtéri forgalmi tájékoztató körzet) VFR-nél is folyamatos kétoldalú rádió kell (a nem motoros gépek kivételével), és repülési terv kell a TIZ-be, onnan és az átrepüléshez.', AIP14]
   ],
   act:[['🗺️ Rétegek a térképen', 'tab:map'], ['🛡️ Kvíz: Légterek', 'quiz:as']],
   qs:[
    { q:'Hol a G légtér teteje a Budapest FIR-ben?', o:['FL95', '9500 ft AMSL', '10 000 ft AMSL'], a:1, e:'AMSL-ben van megadva, nem repülési szintben: 9500 ft (2900 m) AMSL.' },
    { q:'Melyik légtérosztály NINCS a Budapest FIR-ben?', o:['C', 'D', 'E'], a:2, e:'A, B, E és F nincs; D csak a Kosice TMA2.' },
    { q:'Mikor kell repülési terv a TIZ miatt?', o:['Csak éjszaka', 'TIZ-be, onnan és átrepüléshez', 'Soha, ha VFR'], a:1, e:'ENR 1.4, G osztály: FPL kell a TIZ-be, onnan és az átrepüléshez (nem motoros gépek kivételével).' }
   ] },
 { id:'vfr', lvl:'Kezdő', min:10, t:'VFR a G légtérben', goal:'Fejből tudod a látási minimumokat, a rádió- és sebességszabályokat.',
   pts:[
    ['3000 ft AMSL felett 10 000 ft AMSL-ig: 5 km látástávolság, felhőtől 1500 m vízszintesen és 1000 ft függőlegesen.', AIP14],
    ['3000 ft AMSL vagy 1000 ft terep feletti magasság alatt (a kettő közül a magasabb): 5 km, felhőmentesen, földlátással. Engedéllyel 1500 m-ig, helikopterrel 800 m-ig csökkenthető.', AIP14],
    ['Rádió: 4000 ft és 9500 ft AMSL között, valamint TIZ-ben folyamatos kétoldalú rádió kell (nem motoros gépek kivételével). 4000 ft alatt nem kell, kivéve éjszakai VFR-nél.', AIP14],
    ['Sebesség: 10 000 ft AMSL alatt legfeljebb 250 kt IAS.', SERA],
    ['Ahol rádió kötelező, ott 8,33 kHz-es rádió kell. Nem ellenőrzött légtérben a legalacsonyabb IFR-magasság 4000 ft AMSL.', AIP14]
   ],
   act:[['📘 Kvíz: SERA / VFR', 'quiz:sera']],
   qs:[
    { q:'Mi a VFR minimum 3000 ft AMSL alatt (vagy 1000 ft terep felett, ha az magasabb) a G légtérben?', o:['8 km, felhőtől 1500 m', '5 km, felhőmentesen, földlátással', '1500 m, felhőmentesen'], a:1, e:'Az 1500 m csak külön engedéllyel alkalmazható.' },
    { q:'Kell-e rádió egy motoros VFR gépnek 5000 ft AMSL-en, G légtérben?', o:['Igen, folyamatos kétoldalú', 'Nem', 'Csak TIZ-ben'], a:0, e:'4000 és 9500 ft AMSL között kötelező (nem motoros gépek kivételével).' },
    { q:'Mi a legalacsonyabb IFR-magasság nem ellenőrzött légtérben?', o:['3000 ft AMSL', '4000 ft AMSL', '9500 ft AMSL'], a:1, e:'ENR 1.4: 4000 ft (1200 m) AMSL.' }
   ] },
 { id:'nb', lvl:'Középhaladó', min:15, t:'Szomszédos egységek és ki-/belépőpontok', goal:'Bármelyik határponthoz megmondod a szomszéd egységet és a frekvenciát.',
   pts:[
    ['Minden ki-/belépőpont dobozában a szomszéd oldal magassági sávjai, az egység vagy szektor neve és a frekvencia áll. A magasabb sáv van felül, ahogy a légtérben.', APP],
    ['Ha a szomszéd szektor 9500 ft fölé nyúlik, a doboz a valós tetejét mutatja (például 8000–FL660).', APP],
    ['A dobozban a MIN IFR elöl a szomszéd ország közzétett minimuma, ez számít a kifelé koordinációnál. Mellette kisebb betűvel a magyar oldalé: HU 4000 ft (ENR 1.3, nem ellenőrzött légtér). Piros, ha a túloldali érték magasabb 4000 ft-nál, vagy nem ismert. A területi minimum (AMA) és a radarminimum a pont adatlapján, a Tudnivalókban van.', APP],
    ['A Szektor eszközben pont és magasság alapján egy lépésben kapod meg a szomszéd egységet.', APP]
   ],
   act:[['🧭 Szektor eszköz', 'tab:sec'], ['🧭 Kvíz: Szomszédos egységek', 'quiz:nb'], ['📻 Kvíz: Frekvenciák', 'quiz:fq']],
   qs:[
    { q:'Mit jelent a dobozban a „8000–FL660” sáv?', o:['A szomszéd szektor valós teteje FL660', 'Hibás adat, 9500 ft-nál véget ér', 'A FIC felelőssége FL660-ig tart'], a:0, e:'A térkép 9500 ft-ig ábrázol, de a szomszéd szektor valós határait mutatja.' },
    { q:'Mit jelent a dobozban a „SK 4700 / HU 4000”?', o:['A repülőtéri MSA két értéke', 'A legkisebb IFR magasság a szlovák és a magyar oldalon', 'A pilóta által választott magasságok'], a:1, e:'A magyar 4000 ft az ENR 1.3-ból, a túloldali érték a szomszéd AIP-ből való.' }
   ] },
 { id:'ad', lvl:'Középhaladó', min:10, t:'Repülőterek, TIZ, frekvenciák', goal:'Tudod, hol keresd a repülőtéri adatokat és a frekvenciákat.',
   pts:[
    ['A Repterek oldal repülőterenként mutatja a pályát, a frekvenciát, az üzemadatokat és a térképeket.', APP],
    ['A Frekvenciák oldal egy helyen gyűjti a Budapest FIC, az ACC és a repülőterek frekvenciáit.', APP],
    ['A TIZ-es repterek külön rétegként kapcsolhatók a térképen; TIZ-ben VFR-nél is kötelező a rádió.', AIP14]
   ],
   act:[['🛬 Repterek', 'tab:ap'], ['📻 Frekvenciák', 'tab:freq'], ['📻 Kvíz: Frekvenciák', 'quiz:fq']],
   qs:[
    { q:'Kell-e rádió egy motoros VFR gépnek TIZ-ben 2000 ft-on?', o:['Igen', 'Nem, mert 4000 ft alatt van', 'Csak éjszaka'], a:0, e:'TIZ-ben a magasságtól függetlenül kötelező (nem motoros gépek kivételével).' }
   ] },
 { id:'rte', lvl:'Haladó', min:20, t:'Útvonal és hívási sorrend', goal:'Egy útvonalhoz összeállítod, kiket és milyen sorrendben kell hívni.',
   pts:[
    ['Az Útvonal eszközben a repülési terv 15. mezőjét lehet beírni; a program kiszámolja a magassági profilt és az érintett egységeket.', APP],
    ['A Gyakorlás fül feladataiban a megoldás rejtve van: te állítod össze a hívási sorrendet, utána ellenőrzöd és lejátszod.', APP],
    ['A megoldást a térkép szabályaiból számolja a program. Műveleti helyzetben a hatályos előírások az irányadók.', APP]
   ],
   act:[['✈️ Útvonaltervező', 'tab:route'], ['🎓 Gyakorló feladatok', 'tab:edu']],
   qs:[] },
 { id:'ti', lvl:'Haladó', min:15, t:'Forgalmi tájékoztatás', goal:'Gyorsan és pontosan adsz forgalmi tájékoztatást, több gépnél jó sorrendben.',
   pts:[
    ['A gyakorlóban az óraállás a saját gép haladási irányához viszonyított irány: 12 óra előre, 3 óra jobbra.', APP],
    ['A gyakorló elemsorrendje: óraállás, magasság, jelleg, típus, távolság (NM vagy perc), emelkedik/süllyed, ha releváns. Az ICAO-minta a távolságot közvetlenül az óraállás után hozza.', D4444],
    ['Kitérési elsőbbség: a motoros, levegőnél nehezebb légijármű kitér a léghajó, a vitorlázó és a ballon elől.', SERA],
    ['A QDM-mérővel (Q billentyű) két gép távolsága és iránya mérhető feladat közben.', APP],
    ['A SERA szerinti kiegészítő elemek: UNKNOWN, SLOW MOVING, FAST MOVING, CLOSING, OPPOSITE (vagy SAME) DIRECTION, OVERTAKING, CROSSING LEFT TO RIGHT (vagy RIGHT TO LEFT), típus, magasság, CLIMBING (vagy DESCENDING). A PARALLEL, a CONVERGING és a DIVERGING nem szabványos kulcsszó. A gyakorlóban ezek közül az OVERTAKING, a SLOW/FAST MOVING és az UNKNOWN is szerepel.', ['AMC1 SERA.14001, 1. függelék 2.1.8', 'https://www.easa.europa.eu/en/document-library/easy-access-rules/online-publications/easy-access-rules-standardised-european']]
   ],
   act:[['📡 Forgalmi tájékoztatás gyakorló', 'ti']],
   qs:[
    { q:'Ki tér ki: motoros repülőgép vagy vitorlázó?', o:['A vitorlázó', 'A motoros repülőgép', 'Aki jobbról jön'], a:1, e:'SERA.3210: a motoros, levegőnél nehezebb légijármű kitér a vitorlázó elől.' },
    { q:'Hol van a „3 óra” a saját géphez képest?', o:['Előre', 'Jobbra', 'Balra'], a:1, e:'12 előre, 3 jobbra, 6 hátra, 9 balra.' }
   ] },
 { id:'typ', lvl:'Mindenkinek', min:10, t:'Típusismeret', goal:'Ismered a gyakori típusokat, a jelölőjüket és a teljesítményüket.',
   pts:[
    ['A repülési terv 9. mezőjében az ICAO-típusjelölő és a turbulenciakategória áll (pl. C172/L).', D8643],
    ['A teljesítményjel két sávja a sebességet (kék) és az emelkedőképességet (narancs) mutatja, 5 fokozatban.', APP],
    ['A Típusok oldalon 2–4 típus összehasonlítható; a program kiszámolja, mennyi idő alatt fogy el a távolság szemből, keresztezésnél és utolérésnél.', APP]
   ],
   act:[['🛩️ Típusok', 'tab:typ']],
   qs:[
    { q:'Mi kerül a repülési terv 9. mezőjébe egy Cessna 172-nél?', o:['C172/L', 'CESSNA/L', 'C72/M'], a:0, e:'ICAO-jelölő + turbulenciakategória (Doc 8643).' }
   ] }
];

var ROLES = {
 tanulo: { t:'Tanulok', ic:'🎓', d:'Kezdő vagyok, lépésről lépésre haladnék.', preset:'tan', start:'tan', path:['fis','air','vfr','nb','ad','rte','ti','typ'] },
 fic:    { t:'Gyakorló FIC vagyok', ic:'🧭', d:'Ismétlés, gyors keresés, gyakorlás.', preset:'', start:'', path:['nb','vfr','ti','rte','typ','air','fis','ad'] },
 oktato: { t:'Oktató vagyok', ic:'👩‍🏫', d:'Feladatok, nyomtatható lapok, oktatói csomag.', adm:1, preset:'okt', start:'tan', path:['fis','air','vfr','nb','ad','rte','ti','typ'] }
};

/* --- tárolás --- */
function lg(k){ try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch(e){ return null; } }
function ls(k, v){ try { localStorage.setItem(k, JSON.stringify(v)); } catch(e){} }
function prog(){ return lg('ficTan') || {}; }
/* az oktatói szerep csak admin módban választható és érvényes; enélkül tanulóként viselkedik */
function admOn(){ return !!(window.__admOn && window.__admOn()); }
function role(){ var r = lg('ficRole'); if (!ROLES[r]) return ''; return ROLES[r].adm && !admOn() ? 'tanulo' : r; }
function roleKeys(){ return Object.keys(ROLES).filter(function(k){ return !ROLES[k].adm || admOn(); }); }
function esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function byId(id){ for (var i = 0; i < L.length; i++) if (L[i].id === id) return L[i]; return null; }
function ordered(){ var r = ROLES[role()] || ROLES.tanulo; return r.path.map(byId).filter(Boolean); }
function nextLesson(){ var p = prog(), o = ordered(); for (var i = 0; i < o.length; i++) if (!p[o[i].id]) return o[i]; return null; }

/* --- műveletek a többi modul felé --- */
function act(a){
 var k = a.split(':')[0], v = a.split(':')[1];
 if (k === 'tab' && window.__showTabN) { window.__showTabN(v); if (window.innerWidth > 860) return; document.body.classList.add('menu'); }
 else if (k === 'preset' && F().applyPreset) { try { F().applyPreset(v); } catch(e){} if (window.__showTabN) window.__showTabN('map'); }
 else if (k === 'quiz' && F().openQuiz) { try { F().openQuiz(); } catch(e){} setTimeout(function(){ var b = document.querySelector('.qzk[data-t="'+v+'"]'); if (b) b.click(); }, 250); }
 else if (k === 'ti' && F().tiOpen) { try { F().tiOpen(); } catch(e){} }
}

/* --- stílus --- */
function style(){ if (document.getElementById('tanCss')) return; var s = document.createElement('style'); s.id = 'tanCss';
 s.textContent = ''
 + '#tanHost{padding:8px 14px 24px;color:var(--tx)}#tanHost h3{margin:6px 0 4px;font-size:17px}'
 + '.tn-card{border:1px solid var(--pb);border-radius:10px;padding:10px 12px;margin:8px 0;background:var(--pn2)}'
 + '.tn-bar{height:8px;border-radius:4px;background:var(--pb);overflow:hidden;margin:6px 0 2px}.tn-bar i{display:block;height:100%;background:var(--ac)}'
 + '.tn-l{display:flex;gap:10px;align-items:center;width:100%;text-align:left;border:1px solid var(--pb);border-radius:10px;padding:9px 10px;margin:6px 0;background:transparent;color:var(--tx);cursor:pointer;font:inherit}'
 + '.tn-l:hover{border-color:var(--ac)}.tn-l .n{flex:0 0 26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;border:2px solid var(--pb)}'
 + '.tn-l.ok .n{background:var(--ac);border-color:var(--ac);color:var(--acf)}.tn-l b{display:block;font-size:14px}.tn-l small{color:var(--tm);font-size:12px}'
 + '.tn-chip{display:inline-block;font-size:11px;padding:1px 7px;border-radius:9px;border:1px solid var(--pb);color:var(--tm);margin-right:4px}'
 + '.tn-pri{width:100%;padding:12px;font-size:15px;font-weight:700;border-radius:10px;border:0;background:var(--ac);color:var(--acf);cursor:pointer;min-height:46px}'
 + '.tn-sec{padding:7px 10px;border-radius:8px;border:1px solid var(--pb);background:transparent;color:var(--tx);cursor:pointer;font:inherit;font-size:13px;margin:3px 4px 3px 0}'
 + '.tn-pts{margin:6px 0;padding-left:18px}.tn-pts li{margin:6px 0;line-height:1.45;font-size:13.5px}.tn-src{display:block;font-size:11px;color:var(--tm)}.tn-src a{color:inherit}'
 + '.tn-q{border-top:1px solid var(--pb);padding:8px 0}.tn-q label{display:flex;gap:6px;align-items:flex-start;font-size:13.5px;margin:4px 0;cursor:pointer}'
 + '.tn-q .fb{font-size:12.5px;margin-top:4px}.tn-q .fb.ok{color:#1e7d32}.tn-q .fb.no{color:#b3261e}'
 + '#tanModal{position:fixed;inset:0;background:rgba(10,20,30,.55);z-index:99990;display:flex;align-items:center;justify-content:center;padding:16px}'
 + '#tanModal .bx{background:var(--pn,#fff);color:var(--tx,#1b2631);border-radius:14px;max-width:520px;width:100%;max-height:92vh;overflow:auto;padding:18px 18px 14px;box-shadow:0 10px 40px rgba(0,0,0,.35)}'
 + '#tanModal h2{margin:0 0 4px;font-size:20px}#tanModal .warn{border-left:5px solid #c0392b;background:rgba(192,57,43,.08);padding:8px 10px;border-radius:6px;font-size:13px;line-height:1.45;margin:10px 0}'
 + '#tanModal .rl{display:flex;gap:10px;align-items:center;width:100%;text-align:left;border:2px solid var(--pb,#ccd);border-radius:12px;padding:10px 12px;margin:6px 0;background:transparent;color:inherit;cursor:pointer;font:inherit}'
 + '#tanModal .rl:disabled{opacity:.45;cursor:not-allowed}#tanModal .rl:not(:disabled):hover{border-color:var(--ac,#1f618d)}#tanModal .rl span.i{font-size:26px}#tanModal .rl b{display:block;font-size:15px}#tanModal .rl small{color:var(--tm,#566573)}';
 document.head.appendChild(s); }

/* --- első indítás: nyilatkozat + szerep --- */
function welcome(force){
 if (document.getElementById('tanModal')) return;
 var accepted = lg('ficNotice') === NOTICE_V;
 if (!force && accepted && role()) return;
 var ds = F().DSTAT || {};
 var m = document.createElement('div'); m.id = 'tanModal'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'tanMt');
 m.innerHTML = '<div class="bx"><h2 id="tanMt">Üdv a FIC oktatási térképen</h2>'
  + '<div style="font-size:13.5px;color:var(--tm,#566573)">Budapest FIR, GND–9500 ft: légterek, ki- és belépőpontok, szomszédos egységek, gyakorlók.</div>'
  + '<div class="warn"><b>Nem éles és nem hivatalos oktatási célú oldal.</b> Nem hivatalos szemléltető segédlet: sem műveleti (éles) használatra, sem hivatalos képzési célra nem készült. Műveleti célra mindig a hatályos AIP és NOTAM, valamint az érvényes előírások az irányadók. <a href="#nyilatkozat" data-discl="1">A teljes jogi nyilatkozat</a>'
  + (ds.airac ? '<br>Adatállapot: AIRAC '+esc(ds.airac)+(ds.next ? ', következő kiadás: '+esc(ds.next) : '')+'.' : '') + '</div>'
  + '<label style="display:flex;gap:8px;align-items:flex-start;font-size:13.5px;margin:4px 0 10px;cursor:pointer"><input type="checkbox" id="tanAcc"'+(accepted ? ' checked' : '')+' style="margin-top:3px"> Elolvastam és tudomásul veszem a jogi nyilatkozatot: az oldalt nem műveleti és nem hivatalos képzési célra, saját felelősségemre használom.</label>'
  + '<div style="font-weight:700;margin:4px 0 2px">Mivel kezdenéd?</div>'
  + roleKeys().map(function(k){ var r = ROLES[k]; return '<button class="rl" data-r="'+k+'"'+(accepted ? '' : ' disabled')+'><span class="i">'+r.ic+'</span><span><b>'+esc(r.t)+'</b><small>'+esc(r.d)+'</small></span></button>'; }).join('')
  + '<div style="font-size:12px;color:var(--tm,#566573);margin-top:8px">A szerepet később a Tananyag fülön módosíthatod. A választás csak ebben a böngészőben tárolódik.</div></div>';
 document.body.appendChild(m);
 var cb = m.querySelector('#tanAcc'); cb.onchange = function(){ m.querySelectorAll('.rl').forEach(function(b){ b.disabled = !cb.checked; }); };
 m.querySelectorAll('.rl').forEach(function(b){ b.onclick = function(){ if (!cb.checked) return; var k = b.getAttribute('data-r'), r = ROLES[k]; if (!r || (r.adm && !admOn())) return;
  ls('ficNotice', NOTICE_V); ls('ficRole', k); try { if (window.FIC_DISCL_V) localStorage.setItem('ficDiscl', window.FIC_DISCL_V); } catch(e){} m.remove();
  if (r.preset && F().applyPreset) { try { F().applyPreset(r.preset); } catch(e){} }
  if (r.start && window.__showTabN) window.__showTabN(r.start); else if (window.__showTab) window.__showTab(-1);
  draw(); }; });
 if (accepted) { var f = m.querySelector('.rl'); if (f) f.focus(); } else cb.focus();
}

/* --- Tananyag fül --- */
var cur = null;
function draw(){ var h = document.getElementById('tanHost'); if (!h) return; style();
 if (cur) { h.innerHTML = lessonHtml(cur); bindLesson(h, cur); return; }
 var p = prog(), o = ordered(), done = o.filter(function(x){ return p[x.id]; }).length, nx = nextLesson(), rk = role(), r = ROLES[rk];
 var x = '<div class="tn-card"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span>'+(r ? r.ic+' <b>'+esc(r.t)+'</b>' : '<b>Nincs kiválasztott szerep</b>')+'</span><button class="tn-sec" data-x="role">Szerepváltás</button></div>'
  + '<div class="tn-bar" role="progressbar" aria-valuemin="0" aria-valuemax="'+o.length+'" aria-valuenow="'+done+'"><i style="width:'+Math.round(100*done/o.length)+'%"></i></div><small style="color:var(--tm)">'+done+' / '+o.length+' lecke kész</small></div>';
 x += nx ? '<button class="tn-pri" data-l="'+nx.id+'">▶ Következő: '+esc(nx.t)+'</button>' : '<div class="tn-card">🎉 Minden leckét teljesítettél. Ismételj a kvízekkel vagy a forgalmi tájékoztatás gyakorlóval.</div>';
 if (rk === 'oktato') x += '<div class="tn-card"><b>Oktatói eszközök</b><div style="margin-top:4px"><button class="tn-sec" data-a="tab:edu">🎓 Gyakorlás: feladatok, oktatói csomag</button><button class="tn-sec" data-a="tab:print">🖨️ Nyomtatható üres lap</button><button class="tn-sec" data-a="quiz:all">🎲 Vegyes kvíz</button></div></div>';
 if (rk === 'fic') x += '<div class="tn-card"><b>Gyors elérés</b><div style="margin-top:4px"><button class="tn-sec" data-a="tab:sec">🧭 Szektor</button><button class="tn-sec" data-a="ti">📡 Forgalmi tájékoztatás</button><button class="tn-sec" data-a="quiz:all">🎲 Vegyes kvíz</button></div></div>';
 x += '<h3>Leckék</h3>' + o.map(function(l, i){ return '<button class="tn-l'+(p[l.id] ? ' ok' : '')+'" data-l="'+l.id+'"><span class="n">'+(p[l.id] ? '✓' : (i+1))+'</span><span><b>'+esc(l.t)+'</b><small><span class="tn-chip">'+esc(l.lvl)+'</span>'+l.min+' perc · '+esc(l.goal)+'</small></span></button>'; }).join('');
 x += '<div class="note" style="margin-top:10px;font-size:12px">A haladás csak ebben a böngészőben tárolódik. <a href="#" data-x="reset">Haladás törlése</a></div>';
 h.innerHTML = x;
 h.querySelectorAll('[data-l]').forEach(function(b){ b.onclick = function(){ cur = byId(b.getAttribute('data-l')); draw(); h.scrollTop = 0; var c = document.getElementById('ctl'); if (c) c.scrollTop = 0; }; });
 h.querySelectorAll('[data-a]').forEach(function(b){ b.onclick = function(){ act(b.getAttribute('data-a')); }; });
 var rb = h.querySelector('[data-x=role]'); if (rb) rb.onclick = function(){ welcome(true); };
 var rs = h.querySelector('[data-x=reset]'); if (rs) rs.onclick = function(e){ e.preventDefault(); ls('ficTan', {}); draw(); };
}
function src(s){ return s && s[0] ? '<span class="tn-src">Forrás: '+(s[1] ? '<a href="'+esc(s[1])+'" target="_blank" rel="noopener">'+esc(s[0])+'</a>' : esc(s[0]))+'</span>' : ''; }
function lessonHtml(l){ var p = prog();
 var x = '<button class="tn-sec" data-x="back">‹ Leckék</button><h3>'+esc(l.t)+'</h3><div><span class="tn-chip">'+esc(l.lvl)+'</span><small style="color:var(--tm)">'+l.min+' perc</small></div>'
  + '<div class="tn-card" style="font-size:13.5px"><b>Cél:</b> '+esc(l.goal)+'</div>'
  + '<ol class="tn-pts">'+l.pts.map(function(t){ return '<li>'+esc(t[0])+src(t[1])+'</li>'; }).join('')+'</ol>';
 if (l.act.length) x += '<div class="tn-card"><b>Gyakorold</b><div style="margin-top:4px">'+l.act.map(function(a){ return '<button class="tn-sec" data-a="'+esc(a[1])+'">'+esc(a[0])+'</button>'; }).join('')+'</div></div>';
 if (l.qs.length) x += '<h3>Ellenőrző kérdések</h3>' + l.qs.map(function(q, qi){ return '<div class="tn-q" data-q="'+qi+'"><div style="font-weight:600;font-size:13.5px">'+(qi+1)+'. '+esc(q.q)+'</div>'+q.o.map(function(o, oi){ return '<label><input type="radio" name="tq'+qi+'" value="'+oi+'"> '+esc(o)+'</label>'; }).join('')+'<div class="fb" aria-live="polite"></div></div>'; }).join('')
  + '<button class="tn-pri" data-x="check" style="margin-top:6px">Ellenőrzés</button>';
 else x += '<button class="tn-pri" data-x="done" style="margin-top:6px">'+(p[l.id] ? '✓ Teljesítve' : 'Megvan, teljesítettem')+'</button>';
 x += '<div class="note" style="margin-top:10px;font-size:11.5px">Oktatási segédlet. Műveleti célra a hatályos AIP, NOTAM és a vonatkozó előírások az irányadók.</div>';
 return x; }
function bindLesson(h, l){
 h.querySelector('[data-x=back]').onclick = function(){ cur = null; draw(); };
 h.querySelectorAll('[data-a]').forEach(function(b){ b.onclick = function(){ act(b.getAttribute('data-a')); }; });
 var dn = h.querySelector('[data-x=done]'); if (dn) dn.onclick = function(){ var p = prog(); p[l.id] = { at:Date.now() }; ls('ficTan', p); cur = null; draw(); };
 var ck = h.querySelector('[data-x=check]'); if (ck) ck.onclick = function(){
  var ok = 0, all = true;
  l.qs.forEach(function(q, qi){ var box = h.querySelector('[data-q="'+qi+'"]'), sel = box.querySelector('input:checked'), fb = box.querySelector('.fb');
   if (!sel) { all = false; fb.className = 'fb no'; fb.textContent = 'Válassz egy lehetőséget.'; return; }
   var good = +sel.value === q.a; if (good) ok++;
   fb.className = 'fb ' + (good ? 'ok' : 'no'); fb.textContent = (good ? '✓ Helyes. ' : '✗ Nem ez. Helyes: ' + q.o[q.a] + '. ') + q.e; });
  if (!all) return;
  if (ok === l.qs.length) { var p = prog(); p[l.id] = { at:Date.now(), s:ok }; ls('ficTan', p); ck.textContent = '✓ Minden válasz helyes – vissza a leckékhez'; ck.onclick = function(){ cur = null; draw(); }; }
  else ck.textContent = ok + ' / ' + l.qs.length + ' helyes – javíts, és ellenőrizd újra';
 };
}

/* --- indítás --- */
window.__tan = { draw:draw, welcome:welcome, lessons:L, roles:ROLES, open:function(id){ cur = byId(id); if (window.__showTabN) window.__showTabN('tan'); draw(); } };
window.addEventListener('fic-adm', function(){ if (!cur) draw(); });
function boot(){ style(); draw(); if (!/[?&]nowelcome\b/.test(location.search)) welcome(false); }
if (document.readyState === 'complete') setTimeout(boot, 0); else window.addEventListener('load', function(){ setTimeout(boot, 50); });
})();
