/* Légtérosztályok – összefoglaló táblázat és gyakorló kérdések.
   Források: SERA (923/2012/EU végrehajtási rendelet) 4. függelék és SERA.5001 (S5-1 táblázat),
   SERA.5005, SERA.5010, valamint a magyar AIP ENR 1.4 (AIRAC 2026-11-26).
   Megnyitás: window.ficLtOpen(), közvetlen link: #legter */
(function(){
  'use strict';
  var SRC_SERA = 'SERA 4. függelék (923/2012/EU)', SRC_VMC = 'SERA.5001, S5-1 táblázat', SRC_HU = 'AIP Hungary ENR 1.4 (AIRAC 2026-11-26)';
  var COL = { A:'#7b1fa2', B:'#3949ab', C:'#1565c0', D:'#00838f', E:'#2e7d32', F:'#9e9d24', G:'#6d4c41' };
  /* [osztály, repülés, elkülönítés, szolgálat, sebességkorlát, rádió, folyamatos kétoldalú hang, ATC-engedély] */
  var T = [
    ['A', 'IFR', 'Minden légijármű egymástól', 'Légiforgalmi irányító szolgálat', 'Nincs', 'Igen', 'Igen', 'Igen'],
    ['A', 'VFR', '—', 'VFR nem megengedett', '—', '—', '—', '—'],
    ['B', 'IFR', 'Minden légijármű egymástól', 'Légiforgalmi irányító szolgálat', 'Nincs', 'Igen', 'Igen', 'Igen'],
    ['B', 'VFR', 'Minden légijármű egymástól', 'Légiforgalmi irányító szolgálat', 'Nincs', 'Igen', 'Igen', 'Igen'],
    ['C', 'IFR', 'IFR–IFR és IFR–VFR', 'Légiforgalmi irányító szolgálat', 'Nincs', 'Igen', 'Igen', 'Igen'],
    ['C', 'VFR', 'VFR–IFR', 'ATC az IFR-től való elkülönítéshez; VFR/VFR forgalmi tájékoztatás (kérésre kitérési tanács)', '250 kt IAS 10 000 ft AMSL alatt¹', 'Igen', 'Igen', 'Igen'],
    ['D', 'IFR', 'IFR–IFR', 'ATC; forgalmi tájékoztatás a VFR-járatokról (kérésre kitérési tanács)', '250 kt IAS 10 000 ft AMSL alatt¹', 'Igen', 'Igen', 'Igen'],
    ['D', 'VFR', 'Nincs', 'IFR/VFR és VFR/VFR forgalmi tájékoztatás (kérésre kitérési tanács)', '250 kt IAS 10 000 ft AMSL alatt¹', 'Igen', 'Igen', 'Igen'],
    ['E', 'IFR', 'IFR–IFR', 'ATC; a VFR-járatokról forgalmi tájékoztatás, amennyire lehetséges', '250 kt IAS 10 000 ft AMSL alatt¹', 'Igen', 'Igen', 'Igen'],
    ['E', 'VFR', 'Nincs', 'Forgalmi tájékoztatás, amennyire lehetséges', '250 kt IAS 10 000 ft AMSL alatt¹', 'Nem²', 'Nem²', 'Nem'],
    ['F', 'IFR', 'IFR–IFR, amennyire lehetséges', 'Légiforgalmi tanácsadó szolgálat; repüléstájékoztató szolgálat (FIS) kérésre', '250 kt IAS 10 000 ft AMSL alatt¹', 'Igen³', 'Nem³', 'Nem'],
    ['F', 'VFR', 'Nincs', 'Repüléstájékoztató szolgálat (FIS) kérésre', '250 kt IAS 10 000 ft AMSL alatt¹', 'Nem²', 'Nem²', 'Nem'],
    ['G', 'IFR', 'Nincs', 'Repüléstájékoztató szolgálat (FIS) kérésre', '250 kt IAS 10 000 ft AMSL alatt¹', 'Igen²', 'Nem²', 'Nem'],
    ['G', 'VFR', 'Nincs', 'Repüléstájékoztató szolgálat (FIS) kérésre', '250 kt IAS 10 000 ft AMSL alatt¹', 'Nem²', 'Nem²', 'Nem']
  ];
  var TFOOT = [
    '¹ Ha az átváltási magasság 10 000 ft AMSL alatt van, a 10 000 ft helyett az FL100 a határ. Az illetékes hatóság mentesítést adhat azoknak a légijármű-típusoknak, amelyek műszaki vagy biztonsági okból nem tudják tartani ezt a sebességet.',
    '² Rádiós kötelező légtérben (RMZ) a pilóta folyamatos hallgatási készenlétet tart, és szükség esetén kétoldalú összeköttetést létesít a megfelelő csatornán.',
    '³ A légiforgalmi tanácsadó szolgálatot igénybe vevő járatoknak kötelező a hangalapú rádióösszeköttetés.',
    'Az A osztály a legszigorúbb, a G a legkevésbé szabályozott. Az A–E osztály ellenőrzött légtér, az F és a G nem ellenőrzött légtér. Riasztó szolgálatot minden légtérosztályban kapnak azok a járatok, amelyekről az ATS-egység tud.'
  ];
  /* VMC: [magassági sáv, osztály, látástávolság, felhőtávolság] */
  var V = [
    ['FL100 és felette', 'A*–G', '8 km', '1500 m vízszintesen, 300 m (1000 ft) függőlegesen'],
    ['FL100 alatt, 900 m (3000 ft) AMSL vagy 300 m (1000 ft) terep feletti magasság (a kettő közül a nagyobb) felett', 'A*–G', '5 km', '1500 m vízszintesen, 300 m (1000 ft) függőlegesen'],
    ['900 m (3000 ft) AMSL vagy 300 m (1000 ft) terep feletti magasság (a kettő közül a nagyobb) és alatta', 'A*–E', '5 km', '1500 m vízszintesen, 300 m (1000 ft) függőlegesen'],
    ['900 m (3000 ft) AMSL vagy 300 m (1000 ft) terep feletti magasság (a kettő közül a nagyobb) és alatta', 'F, G', '5 km**', 'Felhőmentesen, a földfelszín látásával']
  ];
  var VFOOT = [
    '* Az A osztályban VFR-repülés nem megengedett; a táblázat ezt a sort csak a teljesség miatt tartalmazza.',
    '** Az illetékes hatóság előírhatja, hogy a látástávolság legalább 1500 m-re csökkenthető, ha a járat legfeljebb 140 kt IAS sebességgel repül, és így a többi forgalmat és az akadályt időben észleli, vagy ha a találkozás valószínűsége kicsi (pl. kis forgalmú terület, kis magasságú légimunka). Helikopter 1500 m alatt, de legalább 800 m látástávolsággal is repülhet, ha olyan sebességgel halad, amellyel az ütközés elkerülhető.',
    'Irányított körzetben (CTR) VFR-járat ATC-engedély nélkül nem szállhat fel, nem szállhat le és nem léphet be a forgalmi körbe, ha a felhőalap 450 m (1500 ft) alatt van, vagy a talajlátás 5 km-nél kisebb (SERA.5005).',
    'Különleges VFR (SVFR) a CTR-ben: ATC-engedéllyel, felhőmentesen, a földfelszín látásával; a talajlátás legalább 1500 m (helikopternél 800 m), a sebesség legfeljebb 140 kt IAS (SERA.5010).'
  ];
  /* Magyarország, Budapest FIR */
  var HU = [
    ['C', 'Az ellenőrzött légtér FL660 alatt (pl. CTR-ek, TMA-k, CTA), a Košice TMA 2 kivételével.', 'IFR és VFR is. Minden járat ATC-szolgálatot kap; a VFR-t az IFR-től elkülönítik. VFR-látástávolság: 8 km 10 000 ft AMSL-en és felette, 5 km alatta; felhőtávolság 1500 m / 1000 ft.'],
    ['D', 'A Košice TMA 2 ellenőrzött légtere (magyar terület felett).', 'IFR–IFR elkülönítés, VFR-ről forgalmi tájékoztatás. VFR: 5 km, 1500 m / 1000 ft.'],
    ['G', 'A nem ellenőrzött légtér 9500 ft (2900 m) AMSL alatt, valamint a TIZ-ek, a koordinált légterek és a műrepülő légterek.', 'Nincs elkülönítés, FIS kérésre. Rádió (folyamatos kétoldalú) és repülési terv VFR-nél 4000 és 9500 ft AMSL között, illetve a TIZ-ben (repülési terv a TIZ-be, onnan és az átrepüléshez); 4000 ft AMSL alatt nem kell, kivéve az éjszakai VFR-t. A nem motoros légijárműre ez nem vonatkozik, de felhőrepüléshez neki is kell rádió és repülési terv. IFR-nél mindig kell rádió és repülési terv.']
  ];
  var HUNOTE = [
    'Az A, B, E és F osztályt a Budapest FIR-ben nem alkalmazzák.',
    'VFR-repülés FL285 felett tilos; útvonalon repülő általános légiforgalmi (GAT) VFR-járat FL195 felett tilos.',
    'Sebességkorlát: 250 kt IAS 10 000 ft AMSL alatt a C, D és G osztályban, IFR-re és VFR-re is. A G osztályban az elfogó légijármű túllépheti.',
    'A nem ellenőrzött légtérben az IFR-járatok legkisebb repülési magassága 4000 ft (1200 m) AMSL.',
    'Ahol rádió kötelező, ott 8,33 kHz-es csatornatávolságú rádió kell.',
    'Repüléstájékoztató és riasztó szolgálat mindenhol van, kivéve a koordinált légtereket, az ejtőernyős ugrási körzeteket és a műrepülő légtereket.'
  ];
  /* Kérdések: q, o (első a helyes), e magyarázat, s forrás */
  var QB = [
    { q:'Melyik légtérosztályban NEM megengedett a VFR-repülés?', o:['A', 'B', 'C', 'G'], e:'Az A osztályban csak IFR-repülés megengedett.', s:SRC_SERA },
    { q:'Melyik osztályban kap minden járat (IFR és VFR) elkülönítést mindenki mástól?', o:['B', 'C', 'D', 'E'], e:'A B osztályban minden légijárművet elkülönítenek egymástól, a VFR-t is.', s:SRC_SERA },
    { q:'C osztályban a VFR-járatot kitől választják el?', o:['Csak az IFR-járatoktól', 'Minden járattól', 'Senkitől', 'Csak a többi VFR-járattól'], e:'C osztályban a VFR–IFR elkülönítés kötelező, a VFR-ek egymásról forgalmi tájékoztatást kapnak (kérésre kitérési tanácsot).', s:SRC_SERA },
    { q:'D osztályban a VFR-járat milyen szolgálatot kap?', o:['IFR/VFR és VFR/VFR forgalmi tájékoztatást (kérésre kitérési tanácsot)', 'Elkülönítést az IFR-től', 'Csak FIS-t kérésre', 'Légiforgalmi tanácsadó szolgálatot'], e:'D osztályban csak az IFR-eket választják el egymástól; a VFR forgalmi tájékoztatást kap.', s:SRC_SERA },
    { q:'Melyik a legszigorúbb osztály, amelyben a VFR-járatnak még NEM kell ATC-engedély?', o:['E', 'D', 'C', 'B'], e:'E osztály ellenőrzött légtér, de a VFR-nek nem kell engedély, és rádió sem kötelező (RMZ kivételével).', s:SRC_SERA },
    { q:'E osztályban az IFR-járat a VFR-ekről…', o:['amennyire lehetséges, forgalmi tájékoztatást kap', 'elkülönítést kap', 'semmilyen tájékoztatást nem kap', 'kitérési tanácsot kap mindig'], e:'E osztályban IFR–IFR elkülönítés van; a VFR-ekről csak „amennyire lehetséges” forgalmi tájékoztatás.', s:SRC_SERA },
    { q:'Melyik osztály jellemző szolgálata a légiforgalmi tanácsadó szolgálat?', o:['F', 'E', 'G', 'D'], e:'F osztályban az IFR-járatok tanácsadó szolgálatot kapnak, az elkülönítés csak „amennyire lehetséges”.', s:SRC_SERA },
    { q:'G osztályban az IFR-járat milyen elkülönítést kap?', o:['Semmilyet', 'IFR–IFR elkülönítést', 'IFR–VFR elkülönítést', 'Amennyire lehetséges IFR–IFR elkülönítést'], e:'G osztályban senki sem kap elkülönítést, csak kérésre repüléstájékoztató szolgálatot.', s:SRC_SERA },
    { q:'Melyik osztályok számítanak ellenőrzött légtérnek?', o:['A–E', 'A–D', 'A–C', 'A–F'], e:'Az A–E osztály ellenőrzött légtér, az F és a G nem ellenőrzött légtér.', s:SRC_SERA },
    { q:'Melyik osztályban NINCS 250 kt IAS sebességkorlát 10 000 ft alatt?', o:['A és B (valamint C-ben az IFR)', 'Csak G', 'D és E', 'Minden osztályban van'], e:'Az A és B osztályban, valamint a C osztályú IFR-nél nincs sebességkorlát; a többi esetben 250 kt IAS 10 000 ft AMSL alatt.', s:SRC_SERA },
    { q:'Ha az átváltási magasság 10 000 ft alatt van, honnan érvényes a 250 kt-s korlát?', o:['FL100 alatt', 'Az átváltási magasság alatt', 'FL95 alatt', 'Nincs korlát'], e:'Ilyenkor a 10 000 ft AMSL helyett az FL100 a határ.', s:SRC_SERA },
    { q:'G osztályban kell-e az IFR-járatnak rádió?', o:['Igen, rádió kell, de folyamatos kétoldalú hangösszeköttetés nem kötelező', 'Nem kell', 'Csak RMZ-ben', 'Csak éjjel'], e:'A SERA szerint G osztályban az IFR-nek kötelező a rádió. A magyar AIP ennél szigorúbb: IFR-nél folyamatos kétoldalú rádió és repülési terv is kell.', s:SRC_SERA+'; '+SRC_HU },
    { q:'Mit kell tennie a VFR-pilótának RMZ-ben?', o:['Folyamatos hallgatási készenlétet tart, szükség esetén kétoldalú összeköttetést létesít', 'ATC-engedélyt kér', 'Transzpondert kapcsol ki', 'Nincs teendője'], e:'Az RMZ rádiós kötelező légtér: hallgatás és szükség szerinti kétoldalú összeköttetés.', s:SRC_SERA },
    { q:'FL100 felett mekkora a VMC látástávolság?', o:['8 km', '5 km', '1500 m', '10 km'], e:'FL100 és felette 8 km, 1500 m / 1000 ft felhőtávolsággal.', s:SRC_VMC },
    { q:'Mekkora a VMC felhőtávolság az A–E osztályban?', o:['1500 m vízszintesen, 300 m (1000 ft) függőlegesen', '1000 m vízszintesen, 150 m függőlegesen', 'Felhőmentesen', '600 m vízszintesen, 300 m függőlegesen'], e:'Az A–E osztályban minden magasságon 1500 m / 300 m (1000 ft).', s:SRC_VMC },
    { q:'G osztályban, 3000 ft AMSL (vagy 1000 ft AGL, a nagyobb) alatt mi a VMC felhőtávolság?', o:['Felhőmentesen, a földfelszín látásával', '1500 m / 1000 ft', '1000 m / 500 ft', 'Nincs előírás'], e:'F és G osztályban ezen a szinten és alatta 5 km látás, felhőmentesen, a földfelszín látásával.', s:SRC_VMC },
    { q:'Mennyire csökkenthető a VMC látástávolság az F, G osztályban alacsonyan, legfeljebb 140 kt IAS-sel?', o:['Legalább 1500 m-re', 'Legalább 800 m-re', 'Legalább 3 km-re', 'Nem csökkenthető'], e:'Ha a hatóság előírja: 1500 m-re csökkenthető 140 kt IAS-ig. Helikopternél akár 800 m.', s:SRC_VMC },
    { q:'Mi a feltétele, hogy VFR-járat ATC-engedély nélkül, a CTR-ben leszálljon vagy felszálljon?', o:['A felhőalap legalább 1500 ft, a talajlátás legalább 5 km', 'A felhőalap legalább 1000 ft, a talajlátás 3 km', 'A talajlátás 1500 m', 'Nincs feltétel'], e:'1500 ft alatti felhőalap vagy 5 km alatti talajlátás esetén ATC-engedély kell (pl. SVFR).', s:'SERA.5005' },
    { q:'Mi a különleges VFR (SVFR) legkisebb talajlátása repülőgépnél?', o:['1500 m', '800 m', '3000 m', '5 km'], e:'SVFR: legalább 1500 m (helikopternél 800 m), legfeljebb 140 kt IAS, felhőmentesen, a földfelszín látásával.', s:'SERA.5010' },
    { q:'Mely légtérosztályokat alkalmazzák a Budapest FIR-ben?', o:['C, D és G', 'A, C, D és G', 'C, E és G', 'B, C és G'], e:'A Budapest FIR-ben csak a C, a D és a G osztályt alkalmazzák; az A, B, E és F osztályt nem.', s:SRC_HU },
    { q:'Mi D osztályú a Budapest FIR-ben?', o:['A Košice TMA 2', 'A budapesti CTR', 'A TIZ-ek', 'A Budapest TMA'], e:'A Košice TMA 2 ellenőrzött légtere D osztályú; minden más ellenőrzött légtér FL660 alatt C osztályú.', s:SRC_HU },
    { q:'Milyen osztályú a TIZ Magyarországon?', o:['G', 'D', 'C', 'E'], e:'A TIZ G osztályú; a VFR-nek benne folyamatos kétoldalú rádió kell, és repülési terv a TIZ-be, onnan és az átrepüléshez.', s:SRC_HU },
    { q:'Meddig tart a G osztályú, nem ellenőrzött légtér a Budapest FIR-ben?', o:['9500 ft AMSL alatt', 'FL195-ig', '4000 ft AMSL-ig', 'FL100-ig'], e:'A nem ellenőrzött légtér 9500 ft (2900 m) AMSL alatt G osztályú; fölötte ellenőrzött (C osztály).', s:SRC_HU },
    { q:'G osztályban, Magyarországon, milyen magasságtól kötelező a VFR-járatnak a rádió és a repülési terv?', o:['4000 ft AMSL és 9500 ft AMSL között', '3000 ft AMSL felett', '1000 ft AGL felett', 'Sehol'], e:'4000 és 9500 ft AMSL között (és a TIZ-ben) kell; 4000 ft alatt nem, kivéve az éjszakai VFR-t. A nem motoros légijárműre nem vonatkozik, kivéve a felhőrepülést.', s:SRC_HU },
    { q:'Éjszakai VFR-járat G osztályban, 4000 ft AMSL alatt: kell-e rádió és repülési terv?', o:['Igen, mindkettő', 'Nem kell egyik sem', 'Csak repülési terv', 'Csak rádió'], e:'A 4000 ft alatti mentesség az éjszakai VFR-re nem vonatkozik.', s:SRC_HU },
    { q:'Milyen szint felett tilos a VFR-repülés a Budapest FIR-ben?', o:['FL285', 'FL195', 'FL245', 'FL660'], e:'VFR FL285 felett tilos; útvonalon repülő GAT VFR-járat FL195 felett tilos.', s:SRC_HU },
    { q:'Mekkora a VFR látástávolság C osztályban, 10 000 ft AMSL alatt?', o:['5 km', '8 km', '3 km', '1500 m'], e:'C osztályban 10 000 ft AMSL alatt 5 km, felette 8 km.', s:SRC_HU },
    { q:'Mi az IFR-járatok legkisebb repülési magassága a nem ellenőrzött légtérben (Magyarország)?', o:['4000 ft AMSL', '3000 ft AMSL', '2000 ft AGL', '9500 ft AMSL'], e:'A magyar AIP szerint a nem ellenőrzött légtérben az IFR legkisebb repülési magassága 4000 ft (1200 m) AMSL.', s:SRC_HU },
    { q:'Hol NEM nyújtanak repüléstájékoztató és riasztó szolgálatot Magyarországon?', o:['A koordinált légterekben, az ejtőernyős ugrási körzetekben és a műrepülő légterekben', 'A TIZ-ekben', 'A G osztályban 4000 ft alatt', 'A C osztályban'], e:'Ez a három kivétel; minden más légtérben van FIS és riasztó szolgálat.', s:SRC_HU },
    { q:'Ki lépheti túl a 250 kt IAS korlátot a G osztályban (Magyarország)?', o:['Az elfogó légijármű', 'Bármely IFR-járat', 'A mentőhelikopter', 'Senki'], e:'A magyar AIP szerint G osztályban az elfogó légijármű túllépheti a 250 kt-t.', s:SRC_HU }
  ];
  var CSS = '.lt .ltc{max-width:1100px;margin:0 auto;padding:10px 12px 40px}.lt .lttab{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}.lt .lttab button{padding:9px 14px;min-height:42px;border-radius:20px;border:2px solid #1f4e79;background:#fff;color:#1f4e79;font:inherit;font-size:15px;cursor:pointer}.lt .lttab button.on{background:#1f4e79;color:#fff}'
    + '.lt .ltw{overflow-x:auto;-webkit-overflow-scrolling:touch;background:#fff;border-radius:12px;box-shadow:0 1px 4px rgba(0,0,0,.12)}.lt table{border-collapse:collapse;width:100%;font-size:14px;min-width:760px}.lt th,.lt td{padding:7px 8px;border-bottom:1px solid #e1e7ef;text-align:left;vertical-align:top}.lt th{background:#1f4e79;color:#fff;font-weight:600;position:sticky;top:0}'
    + '.lt td.ltk{font-weight:800;color:#fff;text-align:center;font-size:18px;width:38px}.lt td.ltf{font-weight:700;width:44px}.lt tr.ltv td{background:#f7f9fc}.lt .ltyes{color:#1b5e20;font-weight:700}.lt .ltno{color:#8d6e63}.lt .ltfn{font-size:13px;color:#455a64;margin:8px 2px;line-height:1.45}.lt .ltsrc{font-size:12px;color:#607d8b;margin-top:6px}'
    + '.lt .ltcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}.lt .ltcard{background:#fff;border-radius:12px;padding:12px;border-left:8px solid #999;box-shadow:0 1px 4px rgba(0,0,0,.12)}.lt .ltcard b.k{font-size:22px;margin-right:6px}'
    + '.lt .ltleg{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 10px}.lt .ltleg span{padding:3px 9px;border-radius:12px;color:#fff;font-weight:700;font-size:13px}.lt ul{margin:6px 0;padding-left:20px}.lt li{margin:3px 0}'
    + '.lt .ltqf{padding:10px 12px;border-radius:10px;margin-top:10px;font-size:15px}.lt .ltok{background:#e8f5e9;border-left:5px solid #2e7d32}.lt .ltbad{background:#ffebee;border-left:5px solid #c62828}'
    + '@media (max-width:600px){.lt table{font-size:13px}.lt th,.lt td{padding:6px 5px}}';
  var LT = null;
  function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return { '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;' }[c]; }); }
  function yn(v){ var t = esc(v); return /^Igen/.test(v) ? '<span class="ltyes">'+t+'</span>' : /^Nem/.test(v) ? '<span class="ltno">'+t+'</span>' : t; }
  function shuf(a){ a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random()*(i+1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function tabTable(){
    var o = '<div class="ltleg">'+'ABCDEFG'.split('').map(function(k){ return '<span style="background:'+COL[k]+'">'+k+(k <= 'E' ? ' ellenőrzött' : ' nem ellenőrzött')+'</span>'; }).join('')+'</div>';
    o += '<div class="ltw"><table id="ltTbl"><thead><tr><th>Oszt.</th><th>Rep.</th><th>Elkülönítés</th><th>Nyújtott szolgálat</th><th>Sebességkorlát</th><th>Rádió</th><th>Folyamatos kétoldalú hang</th><th>ATC-engedély</th></tr></thead><tbody>';
    T.forEach(function(r){ o += '<tr class="'+(r[1] === 'VFR' ? 'ltv' : '')+'">'+(r[1] === 'IFR' ? '<td class="ltk" rowspan="2" style="background:'+COL[r[0]]+'">'+r[0]+'</td>' : '')+'<td class="ltf">'+r[1]+'</td><td>'+esc(r[2])+'</td><td>'+esc(r[3])+'</td><td>'+esc(r[4])+'</td><td>'+yn(r[5])+'</td><td>'+yn(r[6])+'</td><td>'+yn(r[7])+'</td></tr>'; });
    o += '</tbody></table></div>'+TFOOT.map(function(f){ return '<div class="ltfn">'+esc(f)+'</div>'; }).join('')+'<div class="ltsrc">Forrás: '+SRC_SERA+'. A táblázat szövege saját magyar összefoglaló; vitás esetben a rendelet szövege a mérvadó.</div>';
    return o; }
  function tabVmc(){
    var o = '<div class="ltw"><table id="ltVmc"><thead><tr><th>Magassági sáv</th><th>Osztály</th><th>Repülési látástávolság</th><th>Távolság a felhőtől</th></tr></thead><tbody>';
    V.forEach(function(r){ o += '<tr><td>'+esc(r[0])+'</td><td><b>'+esc(r[1])+'</b></td><td><b>'+esc(r[2])+'</b></td><td>'+esc(r[3])+'</td></tr>'; });
    return o + '</tbody></table></div>'+VFOOT.map(function(f){ return '<div class="ltfn">'+esc(f)+'</div>'; }).join('')+'<div class="ltsrc">Forrás: '+SRC_VMC+', SERA.5005, SERA.5010.</div>'; }
  function tabHu(){
    var o = '<div class="ltcards">'+HU.map(function(r){ return '<div class="ltcard" style="border-left-color:'+COL[r[0]]+'"><div><b class="k" style="color:'+COL[r[0]]+'">'+r[0]+'</b><b>'+esc(r[1])+'</b></div><div style="margin-top:6px;font-size:14.5px">'+esc(r[2])+'</div></div>'; }).join('')+'</div>';
    o += '<div class="ltcard" style="margin-top:10px;border-left-color:#1f4e79"><b>Fontos tudnivalók</b><ul>'+HUNOTE.map(function(n){ return '<li>'+esc(n)+'</li>'; }).join('')+'</ul></div>';
    return o + '<div class="ltsrc">Forrás: '+SRC_HU+'. Az AIP a HungaroControl szerzői joga; itt csak saját összefoglaló szerepel. Mindig az érvényes AIP a mérvadó.</div>'; }
  function qStart(){ LT.q = { list:shuf(QB).slice(0, 10).map(function(x){ var ok = x.o[0], o = shuf(x.o); return { q:x.q, o:o, a:o.indexOf(ok), e:x.e, s:x.s }; }), i:0, pts:0, ans:null }; }
  function tabQuiz(){ var Z = LT.q; if (!Z) { qStart(); Z = LT.q; }
    if (Z.i >= Z.list.length) { var p = Math.round(Z.pts/Z.list.length*100);
      return '<h2>Eredmény: '+Z.pts+' / '+Z.list.length+' ('+p+'%)</h2><div class="ltqf '+(p >= 80 ? 'ltok' : 'ltbad')+'">'+(p >= 80 ? 'Szép munka! A légtérosztályok jól mennek.' : 'Érdemes átnézni a Táblázat és a Magyarországon fület, majd újra próbálni.')+'</div><button class="qzb pri" id="ltAgain">Új kérdéssor</button>'; }
    var c = Z.list[Z.i], o = '<div class="qzm">'+(Z.i+1)+'. kérdés / '+Z.list.length+' · pont: '+Z.pts+'</div><div class="qzq">'+esc(c.q)+'</div>';
    c.o.forEach(function(t, k){ var st = ''; if (Z.ans != null) { if (k === c.a) st = 'background:#e8f5e9;border-color:#2e7d32'; else if (k === Z.ans) st = 'background:#ffebee;border-color:#c62828'; } o += '<button class="qzo ltO" data-k="'+k+'"'+(Z.ans != null ? ' disabled' : '')+' style="'+st+'">'+esc(t)+'</button>'; });
    if (Z.ans != null) o += '<div class="ltqf '+(Z.ans === c.a ? 'ltok' : 'ltbad')+'"><b>'+(Z.ans === c.a ? '✔ Helyes.' : '✘ Nem jó.')+'</b> '+esc(c.e)+'<div class="ltsrc">Forrás: '+esc(c.s)+'</div></div><button class="qzb pri" id="ltNext">'+(Z.i+1 < Z.list.length ? 'Következő kérdés' : 'Eredmény')+'</button>';
    return o; }
  var TABS = [['t', 'Táblázat (SERA)', tabTable], ['v', 'VMC-minimumok', tabVmc], ['h', 'Magyarországon', tabHu], ['q', 'Kérdések', tabQuiz]];
  function draw(){ var b = LT.box, cur = LT.tab;
    var o = '<div class="ltc"><div class="qzh"><span class="qzm">Gyakorlás · Légtérosztályok</span><button class="qzx" id="ltX" title="Bezár (Esc)">✕</button></div><h2>Légtérosztályok</h2>'
      + '<div class="lttab">'+TABS.map(function(t){ return '<button data-t="'+t[0]+'" class="'+(t[0] === cur ? 'on' : '')+'">'+t[1]+'</button>'; }).join('')+'</div><div id="ltBody">';
    TABS.forEach(function(t){ if (t[0] === cur) o += t[2](); });
    b.innerHTML = o + '</div></div>';
    b.querySelector('#ltX').onclick = close;
    b.querySelectorAll('.lttab button').forEach(function(x){ x.onclick = function(){ LT.tab = x.getAttribute('data-t'); try { localStorage.setItem('ficLtTab', LT.tab); } catch(e){} draw(); b.scrollTop = 0; }; });
    b.querySelectorAll('.ltO').forEach(function(x){ x.onclick = function(){ var Z = LT.q; if (Z.ans != null) return; Z.ans = +x.getAttribute('data-k'); if (Z.ans === Z.list[Z.i].a) Z.pts++; draw(); }; });
    var nx = b.querySelector('#ltNext'); if (nx) nx.onclick = function(){ LT.q.i++; LT.q.ans = null; draw(); b.scrollTop = 0; };
    var ag = b.querySelector('#ltAgain'); if (ag) ag.onclick = function(){ qStart(); draw(); }; }
  function key(e){ if (e.key === 'Escape') close(); }
  function close(){ if (!LT) return; LT.box.remove(); document.removeEventListener('keydown', key); LT = null; }
  function open(tab){ if (LT) return; if (typeof window.qStyle === 'function') window.qStyle();
    if (!document.getElementById('ltstyle')) { var s = document.createElement('style'); s.id = 'ltstyle'; s.textContent = CSS; document.head.appendChild(s); }
    var b = document.createElement('div'); b.className = 'qzp lt'; b.id = 'ltBox'; document.body.appendChild(b);
    var t0 = tab; if (!t0) { try { t0 = localStorage.getItem('ficLtTab'); } catch(e){} }
    LT = { box:b, tab:/^[tvhq]$/.test(t0 || '') ? t0 : 't', q:null }; document.addEventListener('keydown', key); draw(); }
  window.ficLtOpen = open; window.ficLtClose = close; window.__ltQB = QB; window.__ltT = T;
})();
