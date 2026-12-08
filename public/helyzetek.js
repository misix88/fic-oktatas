/* ===== Forgalmi helyzetek – frazeológiai katalógus és feladatok =====
   Független modul. Megnyitás: window.ficTsOpen(). A „Forgalmi tájékoztatás gyakorló” 2. szintje.
   Források: AMC1 SERA.14001 1. függelék (923/2012/EU), ICAO Doc 4444 12. fejezet, ICAO Doc 9432 (Manual of Radiotelephony) 4.6 és 6.4.
   Ahol egy kifejezés nem szabványos SERA-elem (pl. PARALLEL, CONVERGING, DIVERGING), azt a katalógus külön jelöli. */
(function(){
'use strict';
var R = Math.PI/180;
function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function f(n){ return (Math.round(n*1000)/1000).toString(); }
function P(a){ return a[Math.floor(Math.random()*a.length)]; }
function rnd(a, b){ return a + Math.random()*(b-a); }
function ri(a, b){ return Math.floor(rnd(a, b+1)); }
function shuf(a){ a = a.slice(); for (var i = a.length-1; i > 0; i--) { var j = Math.floor(Math.random()*(i+1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function F(){ return window.__fic || {}; }
function lsG(k){ try { return localStorage.getItem(k); } catch(e){ return null; } }
function lsS(k, v){ try { localStorage.setItem(k, v); } catch(e){} }

var SRC = {
  sera:'AMC1 SERA.14001, 1. függelék 2.1.8 (forgalmi tájékoztatás és kitérés)',
  sera17:'AMC1 SERA.14001, 1. függelék 1.1.7 (forgalmi tájékoztatás)',
  seraAd:'AMC1 SERA.14001, 1. függelék 1.4.13–1.4.14 (forgalmi kör)',
  sera132:'AMC1 SERA.14001, 1. függelék 1.3.2 o) (PRECEDING)',
  d9432:'ICAO Doc 9432, 4.6 (forgalmi kör) és 6.4 (forgalmi tájékoztatás)',
  d4444:'ICAO Doc 4444, 12. fejezet',
  plain:'Nem szabványos SERA-kulcsszó: legfeljebb kiegészítő, köznyelvi (plain language) leírás'
};
/* Katalógus: st = SERA (szabványos elem) | KIEG (kiegészítő leírás) | AD (repülőtéri forgalmi kör) | NC (nem mérvadó / lezárás) */
var S = [
 { k:'same', ic:'⇈', hu:'Azonos irány', en:'SAME DIRECTION', st:'SERA', src:'sera', d:'A forgalom nagyjából veled egy irányba halad (a gyakorlóban legfeljebb 45° eltérés).', ex:'TRAFFIC 11 O\'CLOCK, 3 MILES, SAME DIRECTION, CESSNA 172, 2500 FEET.' },
 { k:'opp', ic:'⇅', hu:'Szemben', en:'OPPOSITE DIRECTION', st:'SERA', src:'sera', d:'A forgalom feléd, ellentétes irányban halad (legalább 135° eltérés). A közeledési sebesség a két sebesség összege, ezért ez a leggyorsabban fogyó távolság.', ex:'TRAFFIC 12 O\'CLOCK, 6 MILES, OPPOSITE DIRECTION, PIPER PA-28, 3000 FEET.' },
 { k:'l2r', ic:'→', hu:'Keresztez balról jobbra', en:'CROSSING LEFT TO RIGHT', st:'SERA', src:'sera', d:'A forgalom bal oldalról a pilóta szemszögéből jobb felé halad át előtted.', ex:'TRAFFIC 10 O\'CLOCK, 4 MILES, CROSSING LEFT TO RIGHT, DIAMOND DA40, 2000 FEET.' },
 { k:'r2l', ic:'←', hu:'Keresztez jobbról balra', en:'CROSSING RIGHT TO LEFT', st:'SERA', src:'sera', d:'A forgalom jobb oldalról bal felé halad át előtted.', ex:'TRAFFIC 2 O\'CLOCK, 5 MILES, CROSSING RIGHT TO LEFT, ROBIN DR400, 3500 FEET.' },
 { k:'ovt', ic:'⏩', hu:'Előz (hátulról utolér)', en:'OVERTAKING', st:'SERA', src:'sera', d:'A forgalom mögötted, veled egy irányba, nálad gyorsabban halad: utolér. Hátulról a pilóta nem látja, ezért különösen fontos szólni.', ex:'TRAFFIC 6 O\'CLOCK, 2 MILES, OVERTAKING, CIRRUS SR22, 2500 FEET.' },
 { k:'clo', ic:'↘↙', hu:'Összetartó, közeledik (converging)', en:'CLOSING', st:'SERA', src:'sera', d:'A két pálya ferdén összefut, a távolság fogy. A szabványos kifejezés a jelleg (keresztez/szemben) mellett a CLOSING. A „CONVERGING” nem SERA-kulcsszó.', ex:'TRAFFIC 2 O\'CLOCK, 4 MILES, CLOSING, CROSSING RIGHT TO LEFT, CESSNA 182, 3000 FEET.' },
 { k:'slow', ic:'🐢', hu:'Lassú (pl. helikopter, ballon, vitorlázó)', en:'SLOW MOVING', st:'SERA', src:'sera', d:'A forgalom alig mozog a radaron (lebegő helikopter, ballon, termikelő vitorlázó). A pilóta „álló” célt keres.', ex:'TRAFFIC 1 O\'CLOCK, 3 MILES, SLOW MOVING, ROBINSON R44, 1500 FEET.' },
 { k:'fast', ic:'⚡', hu:'Gyors (pl. katonai gép)', en:'FAST MOVING', st:'SERA', src:'sera', d:'A forgalom nálad sokkal gyorsabb: a helyzet gyorsan változik, korán kell szólni.', ex:'TRAFFIC 9 O\'CLOCK, 8 MILES, FAST MOVING, CROSSING LEFT TO RIGHT, 4000 FEET.' },
 { k:'unk', ic:'❓', hu:'Ismeretlen (azonosítatlan)', en:'UNKNOWN', st:'SERA', src:'sera', d:'Nincs azonosítás és rádiókapcsolat (pl. csak primer cél vagy ismeretlen transzponderkód). Ha a magasság sem ismert, azt nem mondjuk be.', ex:'TRAFFIC 12 O\'CLOCK, 5 MILES, UNKNOWN, OPPOSITE DIRECTION.' },
 { k:'par', ic:'∥', hu:'Párhuzamos', en:'SAME DIRECTION', st:'KIEG', src:'plain', d:'A forgalom melletted, párhuzamos pályán, hasonló sebességgel halad (3 vagy 9 óra). A szabványos elem a SAME DIRECTION; a „PARALLEL” nem SERA-kulcsszó (a SERA csak a párhuzamos útvonal-eltolásnál használja: PARALLEL OFFSET).', ex:'TRAFFIC 9 O\'CLOCK, 1 MILE, SAME DIRECTION, ZLIN 42, 2500 FEET.' },
 { k:'pre', ic:'⬆', hu:'Előtted halad (preceding)', en:'SAME DIRECTION', st:'KIEG', src:'sera132', d:'A forgalom előtted, 12 óránál, veled egy irányba halad. Ha gyorsabb vagy, utoléred: ekkor kell szólni. A PRECEDING a SERA-ban a megközelítésnél és a forgalmi körnél használt szó (pl. MAINTAIN OWN SEPARATION FROM PRECEDING …), útközben a SAME DIRECTION a szabványos.', ex:'TRAFFIC 12 O\'CLOCK, 3 MILES, SAME DIRECTION, CESSNA 152, 2500 FEET.' },
 { k:'fol', ic:'⬇', hu:'Mögötted halad (following), lassabb', en:'—', st:'NC', src:'d4444', d:'A forgalom mögötted, veled egy irányba, de lassabban vagy ugyanolyan sebességgel halad: a távolság nem fogy, nem mérvadó. Ha gyorsabb nálad, akkor OVERTAKING.', ex:'Nincs forgalmi tájékoztatás.' },
 { k:'div', ic:'↖↗', hu:'Távolodik (diverging)', en:'CLEAR OF TRAFFIC', st:'NC', src:'sera', d:'A pályák szétválnak, a távolság nő. Ha még nem szóltál, nem kell tájékoztatás. Ha korábban szóltál, jelezd, hogy a konfliktus megszűnt: CLEAR OF TRAFFIC. A „DIVERGING” nem SERA-kulcsszó.', ex:'HA-ABC, CLEAR OF TRAFFIC.' },
 { k:'join', ic:'⤵', hu:'Forgalmi körbe lép (joining)', en:'JOINING', st:'AD', src:'seraAd', d:'A forgalom belép a repülőtér forgalmi körébe (pl. hosszú fordulóba / downwind). A TWR a JOIN … [TRAFFIC (részletek)] és a NUMBER … FOLLOW … kifejezést használja; a FIC csak tájékoztat, utasítást nem ad.', ex:'HA-ABC, NUMBER 2, FOLLOW CESSNA 172 ON BASE.' },
 { k:'ess', ic:'🕒', hu:'Radar nélküli tájékoztatás (becsült idővel)', en:'… BOUND … ESTIMATED … AT …', st:'SERA', src:'sera17', d:'Ha nincs radarkép (vagy a cél nem látható), a forgalmat a haladási iránnyal, típussal, magassággal és egy ponton való becsült idővel írjuk le. Óraállás itt nincs, mert az csak radarral adható.', ex:'HA-ABC, TRAFFIC EASTBOUND CESSNA 172, 3500 FEET, ESTIMATED SZOLNOK AT 35.' }
];
function sit(k){ for (var i = 0; i < S.length; i++) if (S[i].k === k) return S[i]; return null; }
var AC = [['C172','CESSNA 172',95,120],['C152','CESSNA 152',80,100],['P28A','PIPER PA-28',95,125],['DA40','DIAMOND DA40',110,135],['Z42','ZLIN 42',90,115],['DR40','ROBIN DR400',100,130],['C182','CESSNA 182',120,145],['SR22','CIRRUS SR22',140,170]];
var HEL = [['R44','ROBINSON R44'],['EC35','EUROCOPTER EC135'],['R22','ROBINSON R22']];
var TOWNS = ['SZOLNOK','KECSKEMÉT','GYÖNGYÖS','SZÉKESFEHÉRVÁR','VESZPRÉM','CEGLÉD','PAKS','SIÓFOK','TATA','VÁC'];
var DIRW = ['NORTHBOUND','EASTBOUND','SOUTHBOUND','WESTBOUND'];
function cs(){ var L = 'ABCDEFGHIJKLMNOPRSTUVXYZ'; return 'HA-'+P(L)+P(L)+P(L); }
function mi(d){ return d+(d === 1 ? ' MILE' : ' MILES'); }
function clk(deg){ deg = ((deg % 360)+360) % 360; return Math.round(deg/30) % 12 || 12; }
/* SERA 2.1.8 a) sorrend: óraállás, távolság, majd a kiegészítő elemek a felsorolás rendjében */
var ORD = ['UNKNOWN','SLOW MOVING','FAST MOVING','CLOSING','OPPOSITE DIRECTION','SAME DIRECTION','OVERTAKING','CROSSING LEFT TO RIGHT','CROSSING RIGHT TO LEFT'];
function msg(c, o){ var kw = (o.kw || []).slice().sort(function(a, b){ return ORD.indexOf(a) - ORD.indexOf(b); });
  var s = c+', TRAFFIC '+o.cl+' O\'CLOCK, '+mi(o.d)+(kw.length ? ', '+kw.join(', ') : '')+(o.typ ? ', '+o.typ : '')+(o.alt ? ', '+o.alt+' FEET' : '')+(o.vt ? ', '+o.vt : '');
  return s+'.'; }

/* ---- jelenet: saját gép középen, pályája felfelé ---- */
function scene(z){ var o = [], Rr = 9.2, i, own = z.own;
  o.push('<svg viewBox="-10 -10 20 20" class="tsv" role="img" aria-label="Sematikus radarkép"><circle r="'+Rr+'" fill="#10283a"/>');
  for (i = 2; i <= 8; i += 2) o.push('<circle r="'+i+'" fill="none" stroke="#24475f" stroke-width="0.04"/><text x="'+f(i*0.707+0.1)+'" y="'+f(-i*0.707-0.1)+'" font-size="0.5" fill="#5d84a0">'+i+'</text>');
  var nr = -own.trk*R, sx = Math.sin(nr), cy = -Math.cos(nr); o.push('<g transform="translate(-8.3 -8.3)"><circle r="1.15" fill="#0d1f2d" stroke="#3d6680" stroke-width="0.05"/><line x1="'+f(-0.45*sx)+'" y1="'+f(-0.45*cy)+'" x2="'+f(0.5*sx)+'" y2="'+f(0.5*cy)+'" stroke="#9fc0d6" stroke-width="0.12"/><circle cx="'+f(0.5*sx)+'" cy="'+f(0.5*cy)+'" r="0.12" fill="#9fc0d6"/><text x="'+f(0.82*sx)+'" y="'+f(0.82*cy)+'" font-size="0.5" font-weight="700" fill="#9fc0d6" text-anchor="middle" dominant-baseline="central">É</text></g>');
  o.push('<text x="0" y="9.75" font-size="0.6" fill="#9fc0d6" text-anchor="middle">saját pálya '+('00'+own.trk).slice(-3)+'° · gyűrűk 2 NM</text>');
  var vec = function(x, y, t, gs, col){ var q = gs/60*2; return '<line x1="'+f(x)+'" y1="'+f(-y)+'" x2="'+f(x+q*Math.sin(t*R))+'" y2="'+f(-(y+q*Math.cos(t*R)))+'" stroke="'+col+'" stroke-width="0.09"/>'; };
  o.push(vec(0, 0, 0, own.gs, '#ffd23f')+'<path transform="scale(0.45)" d="M0,-1 C0.12,-1 0.14,-0.75 0.14,-0.45 L1,0.05 L1,0.22 L0.14,0.02 L0.1,0.62 L0.38,0.82 L0.38,0.95 L0,0.86 L-0.38,0.95 L-0.38,0.82 L-0.1,0.62 L-0.14,0.02 L-1,0.22 L-1,0.05 L-0.14,-0.45 C-0.14,-0.75 -0.12,-1 0,-1Z" fill="#ffd23f"/>');
  o.push('<text x="0.6" y="1.2" font-size="0.6" fill="#ffd23f">'+esc(own.cs)+' A'+('00'+own.alt/100).slice(-3)+'</text>');
  (z.tg || []).forEach(function(t){ var a = t.cl*30*R, x = t.d*Math.sin(a), y = t.d*Math.cos(a);
    o.push(vec(x, y, t.rt, t.gs, '#e8f1f8')+'<rect x="'+f(x-0.2)+'" y="'+f(-y-0.2)+'" width="0.4" height="0.4" fill="'+(t.unk ? 'none' : '#e8f1f8')+'" stroke="#e8f1f8" stroke-width="0.08"/>');
    var lab = t.unk ? (t.alt ? 'A'+('00'+t.alt/100).slice(-3) : '7000 ?') : t.icao+' A'+('00'+t.alt/100).slice(-3)+(t.vt === 'CLIMBING' ? '↑' : t.vt === 'DESCENDING' ? '↓' : '');
    var lx = x + (x > 4 ? -0.4 : 0.45), anc = x > 4 ? 'end' : 'start'; o.push('<text x="'+f(lx)+'" y="'+f(-y-0.45)+'" font-size="0.6" fill="#e8f1f8" text-anchor="'+anc+'">'+esc(lab)+'</text>');
    for (var k = 1; k <= 4; k++) { var q = t.gs/3600*12*k; o.push('<circle cx="'+f(x-q*Math.sin(t.rt*R))+'" cy="'+f(-(y-q*Math.cos(t.rt*R)))+'" r="'+f(0.11-k*0.015)+'" fill="#e8f1f8" opacity="'+(0.8-k*0.15)+'"/>'); } });
  o.push('</svg>'); return o.join(''); }

/* ---- forgalmi helyzet generálása: rt = a forgalom pályája a saját pályához képest (fok, + = jobbra) ---- */
function gen(k){ var a = P(AC), own = { cs:cs(), trk:ri(0, 35)*10, alt:ri(4, 9)*500, gs:ri(95, 120) }, t = { icao:a[0], typ:a[1], gs:ri(a[2], a[3]), alt:own.alt + P([-500, 0, 500, -1000, 1000]) }, kw = [];
  if (t.alt < 1500) t.alt = 1500;
  if (k === 'same') { t.cl = P([11, 12, 1]); t.d = ri(2, 5); t.rt = ri(-2, 2)*10; t.gs = own.gs - ri(20, 40); kw = ['SAME DIRECTION']; }
  else if (k === 'opp') { t.cl = P([11, 12, 1]); t.d = ri(4, 8); t.rt = 180 + ri(-2, 2)*10; kw = ['OPPOSITE DIRECTION']; }
  else if (k === 'l2r') { t.cl = P([9, 10, 11]); t.d = ri(3, 6); t.rt = ri(7, 11)*10; kw = ['CROSSING LEFT TO RIGHT']; }
  else if (k === 'r2l') { t.cl = P([1, 2, 3]); t.d = ri(3, 6); t.rt = -ri(7, 11)*10; kw = ['CROSSING RIGHT TO LEFT']; }
  else if (k === 'ovt') { t.cl = P([5, 6, 7]); t.d = ri(1, 3); t.rt = ri(-1, 1)*10; t.gs = own.gs + ri(40, 70); kw = ['OVERTAKING']; }
  else if (k === 'clo') { var r2 = Math.random() < 0.5; t.cl = r2 ? P([2, 3]) : P([9, 10]); t.d = ri(3, 6); t.rt = r2 ? -ri(9, 12)*10 : ri(9, 12)*10; kw = ['CLOSING', r2 ? 'CROSSING RIGHT TO LEFT' : 'CROSSING LEFT TO RIGHT']; }
  else if (k === 'slow') { var h = P(HEL); t.icao = h[0]; t.typ = h[1]; t.gs = ri(0, 2)*10; t.cl = P([11, 12, 1, 2, 10]); t.d = ri(2, 5); t.rt = ri(0, 35)*10; t.alt = Math.max(1000, own.alt - P([0, 500, 1000])); kw = ['SLOW MOVING']; }
  else if (k === 'fast') { t.icao = 'MIL'; t.typ = ''; t.gs = ri(300, 420); t.cl = P([9, 10, 2, 3]); t.d = ri(6, 9); t.rt = t.cl > 6 ? ri(8, 10)*10 : -ri(8, 10)*10; kw = ['FAST MOVING', t.cl > 6 ? 'CROSSING LEFT TO RIGHT' : 'CROSSING RIGHT TO LEFT']; }
  else if (k === 'unk') { t.unk = 1; t.typ = ''; t.alt = 0; t.cl = P([11, 12, 1]); t.d = ri(3, 7); t.rt = 180 + ri(-1, 1)*10; kw = ['UNKNOWN', 'OPPOSITE DIRECTION']; }
  else if (k === 'par') { t.cl = P([3, 9]); t.d = ri(1, 2); t.rt = 0; t.gs = own.gs; kw = ['SAME DIRECTION']; }
  else if (k === 'pre') { t.cl = 12; t.d = ri(2, 4); t.rt = 0; t.gs = own.gs - ri(30, 45); kw = ['SAME DIRECTION']; }
  else if (k === 'fol') { t.cl = P([5, 6, 7]); t.d = ri(2, 4); t.rt = 0; t.gs = own.gs - ri(15, 35); kw = []; }
  else if (k === 'div') { var lft = Math.random() < 0.5; t.cl = lft ? P([7, 8]) : P([4, 5]); t.d = ri(2, 4); t.rt = lft ? -ri(10, 14)*10 : ri(10, 14)*10; kw = []; }
  if (Math.random() < 0.25 && !t.unk && k !== 'slow' && t.alt !== own.alt) { t.vt = t.alt < own.alt ? 'CLIMBING' : 'DESCENDING'; }
  t.rt = ((t.rt % 360)+360) % 360; t.kw = kw;
  return { k:k, own:own, tg:[t], t:t }; }
function truth(z){ var t = z.t; return msg(z.own.cs, { cl:t.cl, d:t.d, kw:t.kw, typ:t.typ, alt:t.alt, vt:t.vt }); }

/* ---- feladattípusok ---- */
var DIRK = ['SAME DIRECTION','OPPOSITE DIRECTION','CROSSING LEFT TO RIGHT','CROSSING RIGHT TO LEFT','OVERTAKING'];
function qDir(){ var k = P(['same', 'opp', 'l2r', 'r2l', 'ovt', 'par', 'pre']), z = gen(k), s = sit(k), ok = z.t.kw.filter(function(w){ return DIRK.indexOf(w) >= 0; })[0];
  var opts = shuf([ok].concat(shuf(DIRK.filter(function(w){ return w !== ok; })).slice(0, 3)));
  return { kind:'Jelleg', svg:scene(z), q:'Melyik szabványos kifejezés írja le a fehér forgalom haladását '+esc(z.own.cs)+' szemszögéből?', opts:opts, ok:opts.indexOf(ok), sit:s,
    why:'<b>'+esc(s.hu)+'</b>: '+esc(s.d)+'<br>Helyes üzenet: <code>'+esc(truth(z))+'</code>' }; }
function qKw(){ var k = P(['slow', 'fast', 'unk', 'clo', 'ovt']), z = gen(k), s = sit(k), ok = { slow:'SLOW MOVING', fast:'FAST MOVING', unk:'UNKNOWN', clo:'CLOSING', ovt:'OVERTAKING' }[k];
  var pool = ['SLOW MOVING', 'FAST MOVING', 'UNKNOWN', 'CLOSING', 'OVERTAKING'].filter(function(w){ return w !== ok; });
  var opts = shuf([ok].concat(shuf(pool).slice(0, 3)));
  var hint = k === 'unk' ? 'A cél üres négyzet: nincs azonosítás, rádiókapcsolat és magasságadat.' : k === 'slow' ? 'Nézd a sebességvektort és a pontsort.' : k === 'fast' ? 'Nézd a vektor hosszát: 2 perc alatt megtett út.' : '';
  return { kind:'Kiegészítő elem', svg:scene(z), q:'Melyik kiegészítő elemet teszed az üzenetbe? '+hint, opts:opts, ok:opts.indexOf(ok), sit:s,
    why:'<b>'+esc(s.hu)+'</b>: '+esc(s.d)+'<br>Helyes üzenet: <code>'+esc(truth(z))+'</code>' }; }
function qMsg(){ var k = P(['same', 'opp', 'l2r', 'r2l', 'ovt', 'clo', 'slow', 'pre']), z = gen(k), t = z.t, s = sit(k), c = z.own.cs, good = truth(z), bad = [];
  var mir = (12 - t.cl) % 12 || 12; if (mir !== t.cl) bad.push([msg(c, { cl:mir, d:t.d, kw:t.kw.map(function(w){ return w.replace('LEFT TO RIGHT', '§').replace('RIGHT TO LEFT', 'LEFT TO RIGHT').replace('§', 'RIGHT TO LEFT'); }), typ:t.typ, alt:t.alt, vt:t.vt }), 'tükrözött óraállás (jobb és bal felcserélve)']);
  var nc = clk(t.cl*30 + z.own.trk); if (nc !== t.cl && z.own.trk >= 40) bad.push([msg(c, { cl:nc, d:t.d, kw:t.kw, typ:t.typ, alt:t.alt, vt:t.vt }), 'az óraállást északhoz mérte, nem a saját pályához']);
  if (t.alt !== z.own.alt) bad.push([msg(c, { cl:t.cl, d:t.d, kw:t.kw, typ:t.typ, alt:z.own.alt, vt:t.vt }), 'a saját magasságot mondja a forgalomé helyett']);
  var wk = t.kw.map(function(w){ return w === 'SAME DIRECTION' ? 'OPPOSITE DIRECTION' : w === 'OPPOSITE DIRECTION' ? 'SAME DIRECTION' : w === 'OVERTAKING' ? 'OPPOSITE DIRECTION' : w === 'SLOW MOVING' ? 'FAST MOVING' : w === 'CLOSING' ? 'SAME DIRECTION' : w; });
  if (wk.join() !== t.kw.join()) bad.push([msg(c, { cl:t.cl, d:t.d, kw:wk, typ:t.typ, alt:t.alt, vt:t.vt }), 'rossz jelleg']);
  bad.push([msg(c, { cl:t.cl, d:t.d + P([3, 4]), kw:t.kw, typ:t.typ, alt:t.alt, vt:t.vt }), 'rossz távolság']);
  if (t.vt) bad.push([msg(c, { cl:t.cl, d:t.d, kw:t.kw, typ:t.typ, alt:t.alt, vt:t.vt === 'CLIMBING' ? 'DESCENDING' : 'CLIMBING' }), 'emelkedik/süllyed felcserélve']);
  var seen = {}; seen[good] = 1; bad = shuf(bad).filter(function(b){ if (seen[b[0]]) return false; seen[b[0]] = 1; return true; }).slice(0, 3);
  var all = shuf([[good, '']].concat(bad));
  return { kind:'Teljes üzenet', svg:scene(z), q:'Melyik a helyes forgalmi tájékoztatás '+esc(c)+' részére?', opts:all.map(function(x){ return x[0]; }), ok:all.map(function(x){ return x[0]; }).indexOf(good), code:1, sit:s,
    why:'Helyes: <code>'+esc(good)+'</code><br>A rossz válaszok hibái: '+bad.map(function(b){ return esc(b[1]); }).join('; ')+'.<br><small>Sorrend: óraállás, távolság, majd a kiegészítő elemek a SERA 2.1.8 a) felsorolása szerint (jelleg, típus, magasság, emelkedik/süllyed).</small>' }; }
function qRel(){ var k = P(['fol', 'div', 'div', 'ovt', 'opp', 'pre', 'par']), z = gen(k), s = sit(k), prev = k === 'div' && Math.random() < 0.6;
  var O = ['Forgalmi tájékoztatás kell', 'Nem mérvadó – nem szólok', 'CLEAR OF TRAFFIC – a konfliktus megszűnt'];
  var ok = k === 'fol' ? 1 : k === 'div' ? (prev ? 2 : 1) : 0;
  return { kind:'Mérvadó?', svg:scene(z), q:(prev ? 'Egy perccel ezelőtt tájékoztattad '+esc(z.own.cs)+'-t erről a forgalomról, a pilóta: „LOOKING OUT”. ' : '')+'Mit teszel most?', opts:O, ok:ok, sit:s,
    why:'<b>'+esc(s.hu)+'</b>: '+esc(s.d)+(ok === 0 ? '<br>Helyes üzenet: <code>'+esc(truth(z))+'</code>' : ok === 2 ? '<br><code>'+esc(z.own.cs)+', CLEAR OF TRAFFIC.</code> (SERA 2.1.8 d)' : '') }; }
var DLG = [
 { p:'A pilóta látja a forgalmat. Mit mond?', o:['TRAFFIC IN SIGHT', 'LOOKING OUT', 'NEGATIVE CONTACT', 'ROGER TRAFFIC'], ok:0, w:'TRAFFIC IN SIGHT: a forgalmat látja (SERA 1.1.7 d). A ROGER csak a vételt nyugtázza, nem mond semmit a látásról.' },
 { p:'A pilóta keresi, de még nem látja a forgalmat. Mit mond?', o:['LOOKING OUT', 'TRAFFIC IN SIGHT', 'NEGATIVE CONTACT', 'WILCO'], ok:0, w:'LOOKING OUT: figyel, keresi (SERA 1.1.7 c).' },
 { p:'A pilóta kereste, de nem találja a forgalmat. Mit mond?', o:['NEGATIVE CONTACT', 'LOOKING OUT', 'NO REPORTED TRAFFIC', 'UNABLE'], ok:0, w:'NEGATIVE CONTACT [indok]: nem látja (SERA 1.1.7 e). A NO REPORTED TRAFFIC az irányító/FIS kifejezése, ha nincs ismert forgalom.' },
 { p:'A pilóta kérdezi, van-e forgalom az útvonalán, de nincs ismert forgalom. Mit mondasz?', o:['NO REPORTED TRAFFIC', 'NEGATIVE CONTACT', 'CLEAR OF TRAFFIC', 'TRAFFIC NOT IN SIGHT'], ok:0, w:'NO REPORTED TRAFFIC (SERA 1.1.7 b).' },
 { p:'Korábban tájékoztattál, a forgalom elhaladt, a távolság nő. Mit mondasz?', o:['CLEAR OF TRAFFIC', 'NO REPORTED TRAFFIC', 'TRAFFIC IN SIGHT', 'TRAFFIC DIVERGING'], ok:0, w:'CLEAR OF TRAFFIC [megfelelő utasítások] – SERA 2.1.8 d). A „DIVERGING” nem szabványos.' },
 { p:'Több forgalomról kell szólnod. Hogyan kezded a második forgalomról szóló közlést?', o:['ADDITIONAL TRAFFIC …', 'SECOND TRAFFIC …', 'ALSO TRAFFIC …', 'NEXT TRAFFIC …'], ok:0, w:'[ADDITIONAL] TRAFFIC – SERA 1.1.7 f).' },
 { p:'A pilóta G légtérben: „NEGATIVE CONTACT, REQUEST VECTORS”. Te FIC vagy. Mi a helyes hozzáállás?', o:['FIS-ként nem adok kötelező utasítást; frissített forgalmi tájékoztatást adok, a döntés a pilótáé', 'Kitérési utasítást adok: AVOIDING ACTION TURN LEFT IMMEDIATELY', 'Nem válaszolok, mert G légtérben ez nem az én dolgom', 'Átküldöm a TWR-re'], ok:0, w:'A FIS tájékoztatást és tanácsot ad, irányítói utasítást (vektort, kitérési utasítást) nem (SERA, Part-ATS). Az AVOIDING ACTION az irányító szolgálat kifejezése (SERA 2.1.8 e–f). A helyi eljárás az irányadó.' },
 { p:'Nincs radarkép a forgalomról, csak a bejelentett adatai: keletre tart, C172, 3500 ft, Szolnok felett 35-kor. Melyik a helyes?', o:['TRAFFIC EASTBOUND CESSNA 172, 3500 FEET, ESTIMATED SZOLNOK AT 35', 'TRAFFIC 2 O\'CLOCK, CESSNA 172, 3500 FEET, SZOLNOK', 'TRAFFIC CESSNA 172 SOMEWHERE AROUND SZOLNOK', 'TRAFFIC EAST, 3500 FEET, CLOSING'], ok:0, w:'[ADDITIONAL] TRAFFIC (direction) BOUND (type) (level) ESTIMATED (or OVER) (significant point) AT (time) – SERA 1.1.7 f). Radar nélkül óraállás nem adható.' }
];
function qDlg(){ var d = P(DLG), o = d.o.map(function(x, i){ return [x, i]; }), sh = shuf(o);
  return { kind:'Rádióváltás', svg:'', q:d.p, opts:sh.map(function(x){ return x[0]; }), ok:sh.map(function(x){ return x[1]; }).indexOf(d.ok), code:1, why:esc(d.w) }; }
function circ(st){ var o = ['<svg viewBox="-11.5 -7 23 14" class="tsv" role="img" aria-label="Forgalmi kör vázlata"><rect x="-11.5" y="-7" width="23" height="14" fill="#eaf2e3"/>'];
  o.push('<rect x="-4" y="1.6" width="8" height="0.8" fill="#555"/><text x="-4.6" y="2.3" font-size="0.6" text-anchor="end">'+st.rw[0]+'</text><text x="4.6" y="2.3" font-size="0.6">'+st.rw[1]+'</text>');
  o.push('<path d="M-4 2 L-7 2 Q-8.5 2 -8.5 0.5 L-8.5 -2.5 Q-8.5 -4 -7 -4 L7 -4 Q8.5 -4 8.5 -2.5 L8.5 0.5 Q8.5 2 7 2 L4 2" fill="none" stroke="#7f8c8d" stroke-width="0.07" stroke-dasharray="0.3 0.2"/>');
  o.push('<text x="0" y="-3.2" font-size="0.6" text-anchor="middle" fill="#566573">DOWNWIND</text><text x="-8.9" y="-0.8" font-size="0.6" text-anchor="end" fill="#566573">BASE</text><text x="-6" y="3.2" font-size="0.6" text-anchor="middle" fill="#566573">FINAL</text>');
  var pl = function(x, y, rot, col, lab){ return '<path transform="translate('+x+' '+y+') rotate('+rot+') scale(0.5)" d="M0,-1 C0.12,-1 0.14,-0.75 0.14,-0.45 L1,0.05 L1,0.22 L0.14,0.02 L0.1,0.62 L0.38,0.82 L0.38,0.95 L0,0.86 L-0.38,0.95 L-0.38,0.82 L-0.1,0.62 L-0.14,0.02 L-1,0.22 L-1,0.05 L-0.14,-0.45 C-0.14,-0.75 -0.12,-1 0,-1Z" fill="'+col+'" stroke="#333" stroke-width="0.06"/><text x="'+(x > 5 ? x-0.7 : x+0.7)+'" y="'+(y-0.6)+'" font-size="0.6" font-weight="700" text-anchor="'+(x > 5 ? 'end' : 'start')+'">'+esc(lab)+'</text>'; };
  st.ac.forEach(function(a){ o.push(pl(a[0], a[1], a[2], a[3], a[4])); });
  o.push('</svg>'); return o.join(''); }
function qAd(){ var a = P(AC), b = P(AC.filter(function(x){ return x !== a; })), c = cs(), v = ri(0, 2);
  var rw = ['31', '13']; /* bal oldali küszöb: 31, a leszállás balról jobbra, a kör felül: bal kéz szerinti */
  if (v === 0) { /* belépő gép, előtte egy a bázison */
    var ok = c+', NUMBER 2, FOLLOW '+a[1]+' ON BASE.';
    var o = shuf([ok, c+', NUMBER 1, FOLLOW '+a[1]+' ON BASE.', c+', NUMBER 2, PRECEDING '+a[1]+' ON DOWNWIND.', c+', TRAFFIC '+a[1]+' ON BASE, YOU ARE NUMBER 1.']);
    return { kind:'Forgalmi kör', svg:circ({ rw:rw, ac:[[-8.5, -1.2, 180, '#fff', a[0]], [3, -4, 270, '#ffd23f', c]] }), q:'Repülőtéri irányító (TWR) frazeológia: '+esc(c)+' a hosszú fordulóban (downwind), a bázison (base) egy '+esc(a[1])+' van, ő száll le először. Melyik a helyes?', opts:o, ok:o.indexOf(ok), code:1, sit:sit('join'),
      why:'NUMBER … FOLLOW (típus és helyzet) – SERA 1.4.14 b), ICAO Doc 9432 4.6.4 mintája: „NUMBER 2 FOLLOW CHEROKEE ON BASE”. A pilóta válasza: NUMBER 2, TRAFFIC IN SIGHT.' }; }
  if (v === 1) { var ok2 = c+', JOIN LEFT HAND DOWNWIND RUNWAY 31, TRAFFIC '+a[1]+' ON FINAL.';
    var o2 = shuf([ok2, c+', JOIN LEFT HAND DOWNWIND RUNWAY 31, TRAFFIC 9 O\'CLOCK.', c+', JOINING DOWNWIND, FOLLOW TRAFFIC.', c+', TRAFFIC '+a[1]+' ON FINAL, JOIN AS YOU LIKE.']);
    return { kind:'Forgalmi kör', svg:circ({ rw:rw, ac:[[-6.5, 2, 90, '#fff', a[0]], [9.8, -5.4, 225, '#ffd23f', c]] }), q:'TWR frazeológia: '+esc(c)+' a 31-es pályához érkezik, a bal hosszú fordulóba (left hand downwind) léptetnéd be. Egy '+esc(a[1])+' a végső egyenesen (final) van. Melyik a helyes?', opts:o2, ok:o2.indexOf(ok2), code:1, sit:sit('join'),
      why:'JOIN [(kör iránya)] (helyzet a körben) (pálya) … [TRAFFIC (részletek)] – SERA 1.4.13 b). A forgalmat a helyzetével (ON FINAL, ON BASE, DOWNWIND) írjuk le. A FIC ilyen utasítást nem ad: FIS-ként csak tájékoztatunk, pl. „TRAFFIC '+esc(a[1])+' ON FINAL RUNWAY 31”.' }; }
  var ok3 = c+', TRAFFIC '+a[1]+' TAKING OFF RUNWAY 31 AND A '+b[1]+' DOWNWIND.';
  var o3 = shuf([ok3, c+', TRAFFIC TWO AIRCRAFT IN THE CIRCUIT.', c+', TRAFFIC '+a[1]+' 6 O\'CLOCK AND '+b[1]+' 12 O\'CLOCK, CLOSING.', c+', NO REPORTED TRAFFIC.']);
  return { kind:'Forgalmi kör', svg:circ({ rw:rw, ac:[[-1, 2, 90, '#fff', a[0]], [0, -4, 270, '#fff', b[0]], [9.8, -5.4, 225, '#ffd23f', c]] }), q:esc(c)+' a repülőtér felé közeledik. Egy '+esc(a[1])+' éppen felszáll a 31-esről, egy '+esc(b[1])+' a hosszú fordulóban van. Melyik tájékoztatás a pontos?', opts:o3, ok:o3.indexOf(ok3), code:1, sit:sit('join'),
    why:'A forgalmi körben a gépeket a helyzetükkel írjuk le, nem óraállással (ICAO Doc 9432 4.6.2: „TRAFFIC CHEROKEE TAKING OFF RUNWAY 34 AND A LEARJET DOWNWIND”). A pilóta: TRAFFIC IN SIGHT.' }; }
function qEss(){ var a = P(AC), c = cs(), dw = P(DIRW), tw = P(TOWNS), alt = ri(5, 9)*500, mm = ('0'+ri(0, 59)).slice(-2);
  var ok = c+', TRAFFIC '+dw+' '+a[1]+', '+alt+' FEET, ESTIMATED '+tw+' AT '+mm+'.';
  var o = shuf([ok, c+', TRAFFIC '+P([1, 2, 10, 11])+' O\'CLOCK, '+a[1]+', '+alt+' FEET, '+tw+'.', c+', TRAFFIC '+a[1]+' NEAR '+tw+'.', c+', TRAFFIC '+dw+', '+alt+' FEET, CLOSING.']);
  return { kind:'Radar nélkül', svg:'', q:'A forgalom nem látszik a radaron, de bejelentkezett: '+dw.replace('BOUND', '').toLowerCase().replace('north', 'észak').replace('east', 'kelet').replace('south', 'dél').replace('west', 'nyugat')+' felé tart, '+esc(a[1])+', '+alt+' ft, '+esc(tw)+' felett várhatóan '+mm+'-kor. Útvonala keresztezi '+esc(c)+' útvonalát. Melyik a helyes tájékoztatás?', opts:o, ok:o.indexOf(ok), code:1, sit:sit('ess'),
    why:'[ADDITIONAL] TRAFFIC (direction) BOUND (type) (level) ESTIMATED (or OVER) (significant point) AT (time) – SERA 1.1.7 f). Radar nélkül óraállás nem adható, a CLOSING radaros megfigyelésen alapul.' }; }
var GEN = { dir:qDir, kw:qKw, msg:qMsg, rel:qRel, dlg:qDlg, ad:qAd, ess:qEss };
var GL = { dir:'Jelleg felismerése', kw:'Kiegészítő elemek (lassú, gyors, ismeretlen…)', msg:'Teljes üzenet összeállítása', rel:'Mérvadó-e, lezárás', dlg:'Pilóta válaszai, rádióváltás', ad:'Repülőtéri forgalmi kör', ess:'Radar nélküli tájékoztatás' };

/* ---- felület ---- */
var CSS = '.tsp{position:fixed;inset:0;z-index:9500;background:#eef2f6;color:#1b2631;overflow:auto;font:16px/1.45 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}.tsp .tsc{max-width:1100px;margin:0 auto;padding:12px 14px 40px}.tsp .tsh{display:flex;align-items:center;gap:10px;color:#566573;font-size:15px}.tsp .tsh b{color:#14324a}.tsp .tsx{margin-left:auto;font-size:20px;border:0;background:none;cursor:pointer;min-width:44px;min-height:44px}.tsp h2{margin:10px 0 8px;font-size:21px;color:#14324a}.tsp .tsk{background:#fff;border:1px solid #cfd8e3;border-radius:14px;padding:12px 14px;margin-bottom:10px}.tsp .tsg{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:10px}.tsp .tsi{background:#fff;border:1px solid #cfd8e3;border-radius:12px;padding:10px 12px}.tsp .tsi h3{margin:0 0 4px;font-size:16px}.tsp .tsi code,.tsp .tsr code{display:block;background:#f4f6f8;border-left:4px solid #14324a;padding:5px 8px;margin-top:6px;font:13.5px/1.4 ui-monospace,Menlo,Consolas,monospace;white-space:normal}.tsp .tst{display:inline-block;font-size:11.5px;font-weight:700;padding:1px 7px;border-radius:9px;margin-left:6px;vertical-align:middle}.tsp .tst.SERA{background:#d4efdf;color:#145a32}.tsp .tst.KIEG{background:#fdebd0;color:#7e5109}.tsp .tst.AD{background:#d6eaf8;color:#1b4f72}.tsp .tst.NC{background:#e5e8e8;color:#424949}.tsp .tsrc{font-size:12px;color:#707b7c;margin-top:4px}.tsp .tsq{display:grid;grid-template-columns:minmax(260px,420px) 1fr;gap:14px;align-items:start}.tsp .tsq.nos{grid-template-columns:1fr}.tsp .tsv{width:100%;height:auto;border-radius:12px;display:block}.tsp .tso button{display:block;width:100%;text-align:left;font:inherit;font-size:15px;margin:6px 0;padding:10px 12px;border:1.5px solid #c5d0dc;border-radius:10px;background:#f7f9fb;color:#1b2631;cursor:pointer;min-height:44px}.tsp .tso.code button{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13.5px}.tsp .tso button:hover{border-color:#14324a}.tsp .tso button.ok{background:#1e8449;border-color:#1e8449;color:#fff}.tsp .tso button.bad{background:#c0392b;border-color:#c0392b;color:#fff}.tsp .tso button.sol{outline:3px solid #2ecc71;outline-offset:1px}.tsp .tsr{margin-top:8px;padding:10px 12px;border-radius:10px;background:#f4f6f8;font-size:14.5px}.tsp .pri{background:#14324a;color:#fff;border:0;border-radius:10px;padding:11px 20px;font:inherit;font-size:15px;cursor:pointer;min-height:44px}.tsp .sec2{background:#fff;color:#14324a;border:1.5px solid #14324a;border-radius:10px;padding:10px 18px;font:inherit;font-size:15px;cursor:pointer;min-height:44px}.tsp label.tsc2{display:flex;gap:8px;align-items:center;margin:4px 0}.tsp .tsbar{display:flex;gap:8px;align-items:center;margin:4px 0}.tsp .tsbar span:first-child{width:260px}.tsp .tsbar .bb{flex:1;height:10px;background:#e5e8e8;border-radius:5px;overflow:hidden}.tsp .tsbar .bb i{display:block;height:100%;background:#1e8449}@media(max-width:720px){.tsp .tsq{grid-template-columns:1fr}}@media print{.tsp{position:static}.tsp .tsx,.tsp .pri,.tsp .sec2{display:none}}';
var TS = null;
function el(id){ return TS && TS.box.querySelector('#'+id); }
function head(t){ return '<div class="tsh"><span>Forgalmi tájékoztatás · <b>2. szint: helyzetek és frazeológia</b></span>'+(t || '')+'<button class="tsx" id="tsX" title="Bezár (Esc)" aria-label="Bezár">✕</button></div>'; }
function open(tab){ if (TS) close(); if (!document.getElementById('tsstyle')) { var s = document.createElement('style'); s.id = 'tsstyle'; s.textContent = CSS; document.head.appendChild(s); }
  var b = document.createElement('div'); b.className = 'tsp'; b.id = 'tsBox'; document.body.appendChild(b);
  TS = { box:b, n:+(lsG('ficTsN') || 10), ty:(lsG('ficTsTy') || 'dir,kw,msg,rel,dlg,ad,ess').split(','), i:0, pts:0, Q:null, st:{} };
  b.addEventListener('keydown', function(e){ if (e.key === 'Escape') close(); });
  document.addEventListener('keydown', key);
  if (tab === 'cat') cat(); else setup(); }
function close(){ if (!TS) return; TS.box.remove(); document.removeEventListener('keydown', key); TS = null; }
function key(e){ if (!TS || e.ctrlKey || e.metaKey || e.altKey) return; if (e.key === 'Escape') { close(); return; }
  if (e.key === 'Enter') { var n = el('tsNx'); if (n) { e.preventDefault(); n.click(); } return; }
  var d = +e.key; if (d >= 1 && d <= 4 && TS.Q && !TS.Q.done) { var bt = TS.box.querySelectorAll('.tso button')[d-1]; if (bt) { e.preventDefault(); bt.click(); } } }
function setup(){ var b = TS.box;
  b.innerHTML = '<div class="tsc">'+head()+'<h2>🛩️ Forgalmi helyzetek és frazeológia</h2>'
   + '<div class="tsk"><div>A radaros óraállás-gyakorló után itt a forgalmi tájékoztatás teljes eszköztárát gyakorolod: előzés, összetartó és távolodó forgalom, párhuzamos és előtted haladó gép, lassú, gyors és ismeretlen cél, a pilóta válaszai, a forgalmi kör és a radar nélküli tájékoztatás. Minden válasz után megkapod a magyarázatot és a forrást.</div>'
   + '<div style="margin-top:10px"><b>Feladattípusok</b>'+Object.keys(GL).map(function(k){ return '<label class="tsc2"><input type="checkbox" data-ty="'+k+'"'+(TS.ty.indexOf(k) >= 0 ? ' checked' : '')+'> '+GL[k]+'</label>'; }).join('')+'</div>'
   + '<div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:10px"><label>Feladatok <select id="tsN" style="font-size:16px;padding:6px"><option>5</option><option>10</option><option>20</option></select></label><label>Neved <input id="tsNm" type="text" maxlength="20" style="font-size:16px;padding:6px" value="'+esc(qn().name || '')+'"></label></div>'
   + '<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:12px"><button class="pri" id="tsGo">Gyakorlás indítása</button><button class="sec2" id="tsCat">📖 Helyzetkatalógus (minden helyzet egy lapon)</button></div>'
   + '<div class="tsrc" style="margin-top:10px">Források: '+[SRC.sera, SRC.sera17, SRC.seraAd, SRC.d4444, SRC.d9432].map(esc).join(' · ')+'. Oktatási segédlet; a hatályos hazai frazeológia és a helyi eljárás az irányadó.</div></div>'
   + (F().sc ? '<h2>🏆 Ranglista – Forgalmi helyzetek</h2><div id="tsLb" class="tsk" style="max-width:520px">'+F().sc.board('tis', 10)+'</div>' : '')+'</div>';
  el('tsX').onclick = close; el('tsN').value = String(TS.n); el('tsCat').onclick = cat;
  el('tsGo').onclick = function(){ var ty = [].map.call(b.querySelectorAll('[data-ty]:checked'), function(x){ return x.getAttribute('data-ty'); }); if (!ty.length) ty = Object.keys(GL);
    TS.ty = ty; TS.n = +el('tsN').value; lsS('ficTsTy', ty.join(',')); lsS('ficTsN', String(TS.n)); var nm = el('tsNm').value.trim().slice(0, 20); qn().name = nm; lsS('ficQuizName', nm);
    TS.i = 0; TS.pts = 0; TS.st = {}; TS.bag = []; next(); };
  if (F().sc) F().sc.load(function(){ var l = el('tsLb'); if (l) l.innerHTML = F().sc.board('tis', 10); });
  el('tsGo').focus(); }
function qn(){ return F().qn ? F().qn() : (TS.qn = TS.qn || { name:lsG('ficQuizName') || '' }); }
function pick(){ if (!TS.bag.length) TS.bag = shuf(TS.ty.slice()); return TS.bag.pop(); }
function next(){ if (TS.i >= TS.n) { end(); return; } var ty = pick(), Q = GEN[ty](); Q.ty = ty; Q.done = false; TS.Q = Q; var b = TS.box;
  b.innerHTML = '<div class="tsc">'+head('<span style="margin-left:auto">'+(TS.i+1)+' / '+TS.n+' · pont: <b>'+TS.pts+'</b></span>')
   + '<div class="tsk"><div class="tsq'+(Q.svg ? '' : ' nos')+'">'+(Q.svg ? '<div>'+Q.svg+'</div>' : '')+'<div><div class="tsrc" style="margin:0 0 4px">'+esc(Q.kind)+'</div><div style="font-size:16px;font-weight:600">'+Q.q+'</div>'
   + '<div class="tso'+(Q.code ? ' code' : '')+'">'+Q.opts.map(function(o, i){ return '<button type="button" data-i="'+i+'"><b>'+(i+1)+'.</b> '+esc(o)+'</button>'; }).join('')+'</div><div id="tsRs"></div></div></div></div></div>';
  el('tsX').onclick = close;
  [].forEach.call(b.querySelectorAll('.tso button'), function(bt){ bt.onclick = function(){ answer(+bt.getAttribute('data-i')); }; });
  b.scrollTop = 0; }
function answer(i){ var Q = TS.Q; if (Q.done) return; Q.done = true; var ok = i === Q.ok, bs = TS.box.querySelectorAll('.tso button');
  bs[i].classList.add(ok ? 'ok' : 'bad'); if (!ok) bs[Q.ok].classList.add('sol');
  if (ok) TS.pts++; var s = TS.st[Q.ty] = TS.st[Q.ty] || [0, 0]; s[1]++; if (ok) s[0]++;
  var sc = Q.sit ? '<div class="tsrc">Forrás: '+esc(SRC[Q.sit.src])+'</div>' : '';
  el('tsRs').innerHTML = '<div class="tsr"><b>'+(ok ? '✔ Helyes.' : '✘ Nem ez.')+'</b> '+Q.why+sc+'</div><button class="pri" id="tsNx" style="margin-top:10px;width:100%">'+(TS.i+1 >= TS.n ? 'Eredmény' : 'Következő (Enter)')+'</button>';
  el('tsNx').onclick = function(){ TS.i++; next(); }; el('tsNx').focus(); }
function end(){ var b = TS.box, p = Math.round(TS.pts/TS.n*100), nm = qn().name;
  b.innerHTML = '<div class="tsc">'+head()+'<h2>Eredmény: '+p+'% ('+TS.pts+' / '+TS.n+')</h2><div class="tsk">'
   + Object.keys(TS.st).map(function(k){ var s = TS.st[k], q = Math.round(s[0]/s[1]*100); return '<div class="tsbar"><span>'+GL[k]+'</span><span class="bb"><i style="width:'+q+'%"></i></span><b>'+s[0]+'/'+s[1]+'</b></div>'; }).join('')
   + '<div class="tsrc" id="tsSv">'+(nm && F().sc ? 'Eredmény mentése a ranglistára…' : 'Névvel a ranglistára is felkerülsz.')+'</div>'
   + '<div style="display:flex;gap:10px;margin-top:10px;flex-wrap:wrap"><button class="pri" id="tsAg">Új kör</button><button class="sec2" id="tsCat">📖 Helyzetkatalógus</button><button class="sec2" id="tsCl">Bezár</button></div></div></div>';
  el('tsX').onclick = close; el('tsCl').onclick = close; el('tsAg').onclick = setup; el('tsCat').onclick = cat;
  if (nm && F().sc && TS.n >= 5) F().sc.post('tis', nm, TS.pts, TS.n).then(function(ok){ var s = el('tsSv'); if (s) s.textContent = ok ? '✔ Felkerültél a ranglistára.' : 'A ranglista most nem érhető el.'; });
  try { var bs = JSON.parse(lsG('ficQuizBest') || '{}'); if (!(bs.tis >= p)) { bs.tis = p; lsS('ficQuizBest', JSON.stringify(bs)); } } catch(e){} }
var TAG = { SERA:'SERA-elem', KIEG:'kiegészítő leírás', AD:'forgalmi kör', NC:'nem mérvadó / lezárás' };
function demo(k){ if (k === 'join') return circ({ rw:['31', '13'], ac:[[-8.5, -1.2, 180, '#fff', 'C172'], [3, -4, 270, '#ffd23f', 'HA-ABC']] }); if (k === 'ess') return '';
  var z = gen(k); z.own.trk = 0; return scene(z); }
function cat(){ var b = TS.box;
  b.innerHTML = '<div class="tsc">'+head()+'<h2>📖 Helyzetkatalógus</h2><div class="tsk">Az üzenet felépítése radarral (SERA 2.1.8 a): <code>(hívójel), TRAFFIC (óraállás) O\'CLOCK, (távolság) MILES, (jelleg és kiegészítő elemek), (típus), (magasság), [CLIMBING / DESCENDING].</code><div style="margin-top:6px">Kiegészítő elemek a SERA felsorolásában: UNKNOWN · SLOW MOVING · FAST MOVING · CLOSING · OPPOSITE (or SAME) DIRECTION · OVERTAKING · CROSSING LEFT TO RIGHT (or RIGHT TO LEFT) · típus · magasság · CLIMBING (or DESCENDING). Pilóta: LOOKING OUT · TRAFFIC IN SIGHT · NEGATIVE CONTACT. Lezárás: CLEAR OF TRAFFIC.</div>'
   + '<div style="margin-top:6px"><span class="tst SERA">SERA-elem</span> szabványos kifejezés · <span class="tst KIEG">kiegészítő leírás</span> a helyzet neve, de a rádióban a szabványos elemet mondjuk · <span class="tst AD">forgalmi kör</span> TWR/AFIS-frazeológia · <span class="tst NC">nem mérvadó / lezárás</span></div>'
   + '<div style="display:flex;gap:10px;margin-top:10px;flex-wrap:wrap"><button class="pri" id="tsGo2">Feladatok indítása</button><button class="sec2" id="tsPr">🖨️ Nyomtatás</button></div></div>'
   + '<div class="tsg">'+S.map(function(s){ var sv = demo(s.k); return '<div class="tsi"><h3>'+s.ic+' '+esc(s.hu)+'<span class="tst '+s.st+'">'+TAG[s.st]+'</span></h3>'+(sv ? '<div style="max-width:220px;margin:4px auto">'+sv+'</div>' : '')+'<div>'+esc(s.d)+'</div><code>'+esc(s.ex)+'</code><div class="tsrc">Forrás: '+esc(SRC[s.src])+'</div></div>'; }).join('')+'</div>'
   + '<div class="tsrc" style="margin-top:10px">Az ábrák sematikusak: a saját gép (sárga) pályája mindig felfelé mutat, a vektor 2 perc alatt megtett út. Oktatási segédlet; a hatályos hazai frazeológia és a helyi eljárás az irányadó.</div></div>';
  el('tsX').onclick = close; el('tsGo2').onclick = setup; el('tsPr').onclick = function(){ window.print(); }; b.scrollTop = 0; }
window.ficTsOpen = open;
window.__tsGen = GEN; window.__tsCat = S; window.__tsState = function(){ return TS; };
})();
