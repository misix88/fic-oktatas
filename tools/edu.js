/* ===== Oktatás: gyakorló feladatok, lejátszás, oktatói csomag ===== */
var EDU = { cur:null, ans:[], cand:[], res:null, pack:null, lvl:'' };
var SCN = [
  { id:'k1', lvl:'Kezdő', cs:'HA-SKA', ac:'c172', tx:'VFR N0100A035 LHUD DCT LHDC', t:'Szeged → Debrecen, VFR 3500 ft', d:'Egy C172 Szegedről Debrecenbe repül VFR, 3500 ft-on, egyenesen. Ki tartja vele a kapcsolatot útközben, és kiket kell hívni, milyen sorrendben?' },
  { id:'k2', lvl:'Kezdő', cs:'OE-DKA', ac:'c172', tx:'VFR N0100A035 LOWW DCT SOPRO DCT LHPR', t:'Bécsből Pérre, SOPRO-n át', d:'Osztrák VFR gép Bécs-Schwechatból Pérre tart, 3500 ft-on, a SOPRO ponton lép be. Milyen sorrendben jönnek az egységek?' },
  { id:'k3', lvl:'Kezdő', cs:'OM-KSA', ac:'c172', tx:'VFR N0100A040 LZKZ DCT LHNY', t:'Kassáról Nyíregyházára', d:'Szlovák VFR gép Kassáról Nyíregyházára repül 4000 ft-on.' },
  { id:'k4', lvl:'Kezdő', cs:'9A-DOS', ac:'c172', tx:'VFR N0100A030 LDOS DCT LHPP', t:'Eszékről Pécsre', d:'Horvát VFR gép Eszékről (Osijek) Pécs-Pogányba tart 3000 ft-on.' },
  { id:'k5', lvl:'Kezdő', cs:'HA-DEB', ac:'c172', tx:'VFR N0100A030 LHDC DCT LROD', t:'Debrecen → Nagyvárad (Oradea)', d:'Debrecenből Nagyváradra induló VFR gép, 3000 ft. Mire kell figyelni a román CTR-nél?' },
  { id:'h1', lvl:'Haladó', cs:'YR-SMA', ac:'c172', tx:'VFR N0100A030 LRSM DCT LHDC', t:'Szatmárnémetiből Debrecenbe', d:'Román VFR gép Szatmárnémetiből Debrecenbe, 3000 ft. A román oldalon is van egy szomszéd egység – melyik?' },
  { id:'h2', lvl:'Haladó', cs:'YR-ARD', ac:'c172', tx:'VFR N0100A025 LRAR DCT LHUD', t:'Arad → Szeged, alacsonyan', d:'Aradról Szegedre tartó VFR gép 2500 ft-on. Ki ad előzetest kinek, és ki hívja a szegedi AFIS-t?' },
  { id:'h3', lvl:'Haladó', cs:'HA-PNY', ac:'c172', tx:'VFR N0110A045 LHPP DCT LHNY', t:'Pécs → Nyíregyháza, 4500 ft', d:'Hosszú belföldi átrepülés 4500 ft-on, katonai légtereken át. Hány BFIC-szektort érint, és kiket kell hívni?' },
  { id:'h4', lvl:'Haladó', cs:'HA-DAX', ac:'da62', tx:'VFR N0120A045 LHBP DCT LHDC', t:'Budapest → Debrecen, DA62', d:'DA62 Ferihegyről Debrecenbe VFR, 4500 ft. Mikor kerül a BFIC-hez, és melyik szektortól melyikig?' },
  { id:'h5', lvl:'Haladó', cs:'HA-PKS', ac:'c172', tx:'VFR N0110A040 LHPR DCT LHKE DCT LHUD', t:'Pér → Kecskemét → Szeged', d:'Pérről Kecskeméten át Szegedre, 4000 ft. Polgári és katonai légterek váltják egymást.' },
  { id:'h6', lvl:'Haladó', cs:'HA-IFR', ac:'da62', tx:'IFR N0120A050 LHPR DCT LHBP', t:'IFR Pér → Budapest', d:'IFR repülés Pérről Ferihegyre 5000 ft-on. Mikor és kinek kell koordinálni?' },
  { id:'h7', lvl:'Haladó', cs:'HA-NYU', ac:'c172', tx:'VFR N0100A030 LHNY DCT LONLA', t:'Nyíregyházáról Ukrajna felé', d:'A pilóta a LONLA ponton át Ukrajnába repülne. Mit mondasz neki, és kiket hívsz?' }
];
var NMPS = 4; // 1× sebességnél ennyi NM/s a lejátszásban

function eduEsc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function eduLs(k, v){ if (v === undefined) { try { return JSON.parse(lsGet(k) || 'null'); } catch(e){ return null; } } lsSet(k, JSON.stringify(v)); }
function eduCustom(){ return eduLs('ficScen') || []; }
function eduAll(){ var a = SCN.map(function(x){ return Object.assign({ src:'beépített' }, x); }), ids = {};
  eduCustom().forEach(function(x){ a.push(Object.assign({ src:'saját' }, x)); });
  if (EDU.pack && EDU.pack.sc) EDU.pack.sc.forEach(function(x){ a.push(Object.assign({ src:'csomag' }, x)); });
  return a.filter(function(x){ if (ids[x.id]) return false; ids[x.id] = 1; return true; }); }

function rtLoad(tx, ac){ if (!RT.on) rtSet(true); if (ac && ACT[ac]) RT.ac = ac; var r = rtParse(tx); RT.warn = r.warn; RT.pts = r.pts; RT.txDirty = false; RT.txVal = tx; rtCompute(); rtDraw(); render(); }
function seqNorm(a){ return a.map(function(x){ return String(x).trim(); }); }
function lcs(a, b){ var m = [], i, j; for (i = 0; i <= a.length; i++) { m[i] = []; for (j = 0; j <= b.length; j++) m[i][j] = !i || !j ? 0 : a[i-1] === b[j-1] ? m[i-1][j-1]+1 : Math.max(m[i-1][j], m[i][j-1]); } return m[a.length][b.length]; }
function rnd(seed){ var x = 0; for (var i = 0; i < seed.length; i++) x = (x*31+seed.charCodeAt(i)) >>> 0; return function(){ x = (x*1103515245+12345) >>> 0; return (x >>> 8)/16777216; }; }

/* --- jelöltek a hívási sorrendhez: a helyes egységek + közeli csalik --- */
function eduCands(){ var S = RT.data ? RT.data.s.S : [], right = seqNorm(RT.callSeq || []), set = {}, out = [];
  right.forEach(function(x){ set[x] = 1; });
  var near = function(lon, lat, nm){ for (var i = 0; i < S.length; i += 3) if (hav({ lat:S[i].lat, lon:S[i].lon }, { lat:lat, lon:lon }) < nm) return true; return false; };
  var pool = ['BFIC'];
  D.as.forEach(function(a){ if (!a.freq || /^LDTR/.test(a.name)) return; if (near(a.lx/D.KX, a.ly, 30)) pool.push(a.freq); });
  Object.keys(FICN).forEach(function(c){ var pt = (D.pts || []).filter(function(p){ return p.nb === c; }).filter(function(p){ return near(p.x/D.KX, p.y, 45); })[0]; if (pt) pool.push(ficLab(c, { y:pt.y })); });
  var r = rnd((EDU.cur && EDU.cur.id) || 'x'), extra = pool.filter(function(x, i){ return !set[x] && pool.indexOf(x) === i; });
  extra.sort(function(){ return r()-0.5; });
  Object.keys(set).concat(extra.slice(0, 4)).forEach(function(x){ out.push(x); });
  out.sort(function(){ return r()-0.5; });
  return out; }

/* --- Oktatás fül --- */
function eduDraw(){ var h = document.getElementById('eduHost'); if (!h) return; var all = eduAll(), cur = EDU.cur, lv = EDU.lvl;
  var o = '';
  if (EDU.pack) o += '<div style="margin:8px 14px;padding:8px 10px;background:#ede7f6;border-left:5px solid #5e35b1;border-radius:6px"><b>📦 Oktatói csomag: '+eduEsc(EDU.pack.t || 'névtelen')+'</b>'+(EDU.pack.n ? '<div style="white-space:pre-wrap;margin-top:4px;font-size:12.5px">'+eduEsc(EDU.pack.n)+'</div>' : '')+'<div style="margin-top:4px"><button id="edPackX" style="font-size:11px">Csomag bezárása</button></div></div>';
  o += '<details class="sec" open data-k="edu1"><summary>Gyakorló feladatok</summary><div class="secb">';
  o += '<div class="note" style="margin-top:0">Válassz egy feladatot: a rendszer betölti az útvonalat és elrejti a megoldást. Állítsd össze, <b>kiket és milyen sorrendben</b> kell hívni, majd ellenőrizd – utána le is játszhatod a térképen.</div>';
  o += '<div class="row" style="align-items:center"><span style="font-size:12px">Szint:</span>'+['', 'Kezdő', 'Haladó'].map(function(x){ return '<button class="edLv" data-v="'+x+'" style="'+(lv === x ? 'background:var(--ac);color:var(--acf)' : '')+'">'+(x || 'Mind')+'</button>'; }).join('')+'</div>';
  o += '<div>'+all.filter(function(x){ return !lv || x.lvl === lv; }).map(function(x){ var on = cur && cur.id === x.id;
    return '<div style="border:1px solid var(--pb);border-radius:8px;padding:6px 8px;margin:5px 0;'+(on ? 'background:var(--pn2);border-color:var(--ac)' : '')+'"><div style="display:flex;justify-content:space-between;gap:6px;align-items:start"><div><b>'+eduEsc(x.t)+'</b><div style="font-size:11px;color:var(--tm)">'+eduEsc(x.lvl || '')+' · '+eduEsc(x.src)+'</div></div><button class="edGo" data-id="'+eduEsc(x.id)+'">'+(on ? 'Újra' : 'Indítás')+'</button></div></div>'; }).join('')+'</div>';
  if (cur) o += eduTaskHtml();
  o += '</div></details>';
  // saját feladat
  var cu = eduCustom();
  o += '<details class="sec" data-k="edu2"><summary>Saját feladat mentése (oktató)</summary><div class="secb"><div class="note" style="margin-top:0">Az <b>Útvonal</b> fülön összeállított aktuális útvonalat (Item 15 szöveg, légijármű) menti feladatként. A megoldást a rendszer mindig az aktuális szabályokból számolja.</div>'
    +'<input type="text" id="edT" placeholder="Feladat címe" style="margin:3px 0"><textarea id="edD" placeholder="Leírás a növendéknek (helyzet, kérdés)" style="height:54px;font-family:inherit;font-size:12px"></textarea>'
    +'<div class="row"><select id="edL"><option>Kezdő</option><option>Haladó</option></select><input type="text" id="edC" placeholder="Hívójel (pl. HA-SKA)" style="flex:1"><button id="edSave" class="pri">Mentés</button></div><div class="note" id="edMsg"></div>'
    +(cu.length ? '<div style="margin-top:4px">'+cu.map(function(x){ return '<div style="display:flex;justify-content:space-between;gap:6px;font-size:12px;padding:2px 0;border-bottom:1px solid var(--pb)"><span>'+eduEsc(x.t)+' <code style="font-size:10.5px">'+eduEsc(x.tx)+'</code></span><a class="edDel" data-id="'+eduEsc(x.id)+'" style="cursor:pointer;color:#b71c1c">törlés</a></div>'; }).join('')+'</div>' : '')
    +'</div></details>';
  // csomag
  o += '<details class="sec" data-k="edu3"><summary>Oktatói csomag (megosztás)</summary><div class="secb"><div class="note" style="margin-top:0">A csomag a kiválasztott nézetet, rétegeket, témát, a saját feladatokat, egy útvonalat és az oktatói jegyzetet viszi át a növendékhez. A növendék a kódot beillesztve vagy a fájlt betöltve pontosan ezt kapja.</div>'
    +'<input type="text" id="pkT" placeholder="Csomag címe (pl. 3. óra – Szeged és Arad)" style="margin:3px 0"><textarea id="pkN" placeholder="Oktatói jegyzet / feladatleírás" style="height:60px;font-family:inherit;font-size:12px"></textarea>'
    +'<label><input type="checkbox" id="pkV" checked> aktuális nézet, rétegek és téma</label><label><input type="checkbox" id="pkS" checked> saját feladatok ('+cu.length+')</label><label><input type="checkbox" id="pkR"'+(RT.pts.length > 1 ? ' checked' : ' disabled')+'> aktuális útvonal</label>'
    +'<div class="row"><button id="pkMake" class="pri">Csomag készítése</button></div><textarea id="pkOut" readonly placeholder="Itt jelenik meg a kód" style="height:54px"></textarea>'
    +'<div class="row"><button id="pkCopy">Kód másolása</button><button id="pkFile">Letöltés (.json)</button><button id="pkLink">Link (offline fájlhoz)</button></div><div class="note" id="pkMsg"></div>'
    +'<div style="margin-top:8px;font-weight:600;font-size:12px">Csomag betöltése (növendék)</div><textarea id="pkIn" placeholder="Illeszd be a kapott kódot vagy linket" style="height:44px"></textarea><div class="row"><button id="pkLoad" class="pri">Betöltés</button><label style="font-size:12px">vagy fájl: <input type="file" id="pkF" accept=".json,application/json" style="font-size:11px;max-width:160px"></label></div><div class="note" id="pkMsg2"></div>'
    +'</div></details>';
  h.innerHTML = o;
  h.querySelectorAll('details.sec').forEach(function(d){ var k = 'ficSec:'+d.getAttribute('data-k'), v = lsGet(k); if (v !== null && v !== undefined) d.open = v === '1'; d.addEventListener('toggle', function(){ lsSet(k, d.open ? '1' : '0'); }); });
  eduBind(h); }

function eduTaskHtml(){ var x = EDU.cur, done = !!EDU.res, cand = EDU.cand, a = EDU.ans;
  var o = '<div style="margin-top:8px;padding:8px 10px;border:2px solid var(--ac);border-radius:10px;background:var(--pn)">';
  o += '<div style="font-weight:700">📝 '+eduEsc(x.t)+'</div>';
  if (x.d) o += '<div style="margin:4px 0;font-size:12.5px;white-space:pre-wrap">'+eduEsc(x.d)+'</div>';
  o += '<div style="font-size:12px;margin:4px 0">Hívójel: <b>'+eduEsc(x.cs || 'HA-ABC')+'</b> · légijármű: <b>'+eduEsc(ACT[x.ac] ? ACT[x.ac].n : 'általános')+'</b><br>Útvonal: <code style="font-size:11px">'+eduEsc(x.tx)+'</code></div>';
  if (!RT.data) return o+'<div class="note">Az útvonal betöltése…</div></div>';
  o += '<div style="font-weight:600;margin-top:6px;font-size:12.5px">1. Kiket hívsz, milyen sorrendben? <span style="font-weight:400;color:var(--tm)">(kattints sorban az egységekre; a BFIC is számít, ha a gép a mi légterünkben repül)</span></div>';
  o += '<div class="row" style="margin:4px 0">'+cand.map(function(c, i){ return '<button class="edC" data-i="'+i+'"'+(done ? ' disabled' : '')+' style="font-size:11.5px">'+eduEsc(c)+'</button>'; }).join('')+'</div>';
  o += '<div style="min-height:28px;padding:5px;border:1px dashed var(--pb);border-radius:6px;font-size:12px">'+(a.length ? a.map(function(c, i){ return '<span style="display:inline-block;margin:2px;padding:2px 6px;border-radius:999px;background:var(--pn2);border:1px solid var(--pb)"><b>'+(i+1)+'.</b> '+eduEsc(c)+'</span>'; }).join(' → ') : '<i style="color:var(--tm)">A választott sorrend itt jelenik meg.</i>')+'</div>';
  if (!done) o += '<div class="row"><button id="edUndo">↶ Visszavon</button><button id="edClr">Törlés</button><button id="edChk" class="pri">Ellenőrzés</button></div>';
  else { var r = EDU.res, col = r.pct === 100 ? '#1e8449' : r.pct >= 60 ? '#b9770e' : '#b71c1c';
    o += '<div style="margin-top:6px;padding:6px 8px;border-radius:6px;background:var(--pn2);border-left:5px solid '+col+'"><b style="color:'+col+'">'+(r.pct === 100 ? '✔ Hibátlan!' : r.pct >= 60 ? 'Majdnem – ' : 'Nézd át még egyszer – ')+r.pct+'%</b>'
      +'<div style="font-size:12px;margin-top:3px">Helyes sorrend: <b>'+(RT.callSeqX || RT.callSeq).map(eduEsc).join(' → ')+'</b></div>'
      +(r.miss.length ? '<div style="font-size:12px">Kimaradt: '+r.miss.map(eduEsc).join(', ')+'</div>' : '')+(r.extra.length ? '<div style="font-size:12px">Fölösleges: '+r.extra.map(eduEsc).join(', ')+'</div>' : '')
      +'<div style="font-size:11.5px;color:var(--tm);margin-top:3px">A magyarázat és a koordinációs pontok az <b>Útvonal</b> fülön láthatók. A megoldás a térkép szabályaiból számolt – a hatályos LoA/helyi utasítás az irányadó.</div></div>';
    o += '<div class="row"><button id="edPlay" class="pri">▶ Lejátszás</button><button id="edShow">Magyarázat (Útvonal fül)</button><button id="edNext">Következő feladat</button></div>'; }
  return o+'</div>'; }

function eduStart(id){ var x = eduAll().filter(function(s){ return s.id === id; })[0]; if (!x) return; anStop();
  EDU.cur = x; EDU.ans = []; EDU.res = null; RT.quiz = true; RT.quizShow = false; if (x.cs) CO.st.cs = x.cs;
  rtLoad(x.tx, x.ac); if (window.__showTabN) window.__showTabN('edu');
  EDU.cand = RT.data ? eduCands() : []; eduDraw();
  var t = document.getElementById('eduHost'); if (t) { var c = t.querySelector('.edGo[data-id="'+id+'"]'); if (c) c.scrollIntoView({ block:'nearest' }); } }
function eduCheck(){ var right = seqNorm(RT.callSeq || []), a = EDU.ans.slice(), l = lcs(a, right), n = Math.max(a.length, right.length) || 1;
  var pct = a.join('|') === right.join('|') ? 100 : Math.round(l/n*100), miss = right.filter(function(x){ return a.indexOf(x) < 0; }), extra = a.filter(function(x){ return right.indexOf(x) < 0; });
  EDU.res = { pct:pct, miss:miss, extra:extra }; RT.quizShow = true; rtDraw();
  var hist = eduLs('ficEduRes') || []; hist.push({ id:EDU.cur.id, pct:pct, t:Date.now() }); eduLs('ficEduRes', hist.slice(-200)); eduDraw(); }

function eduBind(h){ var q = function(s){ return h.querySelector(s); };
  h.querySelectorAll('.edLv').forEach(function(b){ b.onclick = function(){ EDU.lvl = b.getAttribute('data-v'); eduDraw(); }; });
  h.querySelectorAll('.edGo').forEach(function(b){ b.onclick = function(){ eduStart(b.getAttribute('data-id')); }; });
  h.querySelectorAll('.edC').forEach(function(b){ b.onclick = function(){ EDU.ans.push(EDU.cand[+b.getAttribute('data-i')]); eduDraw(); }; });
  if (q('#edUndo')) q('#edUndo').onclick = function(){ EDU.ans.pop(); eduDraw(); };
  if (q('#edClr')) q('#edClr').onclick = function(){ EDU.ans = []; eduDraw(); };
  if (q('#edChk')) q('#edChk').onclick = eduCheck;
  if (q('#edPlay')) q('#edPlay').onclick = function(){ anStart(); };
  if (q('#edShow')) q('#edShow').onclick = function(){ if (window.__showTabN) window.__showTabN('route'); };
  if (q('#edNext')) q('#edNext').onclick = function(){ var all = eduAll().filter(function(x){ return !EDU.lvl || x.lvl === EDU.lvl; }), i = all.map(function(x){ return x.id; }).indexOf(EDU.cur.id); eduStart(all[(i+1) % all.length].id); };
  if (q('#edPackX')) q('#edPackX').onclick = function(){ EDU.pack = null; eduDraw(); };
  q('#edSave').onclick = function(){ var t = q('#edT').value.trim(), m = q('#edMsg'); if (RT.pts.length < 2) { m.textContent = 'Előbb állíts össze egy legalább kétpontos útvonalat az Útvonal fülön.'; return; } if (!t) { m.textContent = 'Adj címet a feladatnak.'; return; }
    var tx = RT.txDirty ? RT.txVal : rtText(), a = eduCustom(); a.push({ id:'c'+Date.now().toString(36), t:t, d:q('#edD').value.trim(), lvl:q('#edL').value, cs:q('#edC').value.trim() || 'HA-ABC', tx:tx, ac:RT.ac }); eduLs('ficScen', a); eduDraw(); };
  h.querySelectorAll('.edDel').forEach(function(b){ b.onclick = function(){ eduLs('ficScen', eduCustom().filter(function(x){ return x.id !== b.getAttribute('data-id'); })); eduDraw(); }; });
  q('#pkMake').onclick = function(){ var p = packMake(q('#pkT').value.trim(), q('#pkN').value.trim(), q('#pkV').checked, q('#pkS').checked, q('#pkR').checked); q('#pkOut').value = packEnc(p); q('#pkMsg').textContent = 'Kész – '+q('#pkOut').value.length+' karakter. Küldd el a kódot vagy a fájlt a növendéknek.'; };
  q('#pkCopy').onclick = function(){ var t = q('#pkOut'); if (!t.value) q('#pkMake').onclick(); t.select(); var ok = false; try { ok = document.execCommand('copy'); } catch(e){} if (navigator.clipboard) navigator.clipboard.writeText(t.value).then(function(){ q('#pkMsg').textContent = 'Kód a vágólapon.'; }, function(){ q('#pkMsg').textContent = ok ? 'Kód a vágólapon.' : 'A másolás nem engedélyezett – jelöld ki a kódot és másold kézzel (Ctrl/Cmd+C).'; }); else q('#pkMsg').textContent = ok ? 'Kód a vágólapon.' : 'Jelöld ki a kódot és másold kézzel.'; };
  q('#pkFile').onclick = function(){ if (!q('#pkOut').value) q('#pkMake').onclick(); var v = q('#pkOut').value; if (v.indexOf('#pack=') >= 0) v = v.slice(v.indexOf('#pack=')+6); var p = packDec(v), js = JSON.stringify(p, null, 1), fn = 'FIC_csomag_'+(p.t || 'oktatas').replace(/[^\wáéíóöőúüűÁÉÍÓÖŐÚÜŰ-]+/g, '_').slice(0, 40)+'.json', m = q('#pkMsg');
    var plain = function(){ var b = new Blob([js], { type:'application/json' }), a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = fn; document.body.appendChild(a); a.click(); setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); }, 500); m.textContent = 'Letöltés elindítva.'; };
    if (window.claude && window.claude.use) window.claude.use('downloads').then(function(dl){ if (!dl) { plain(); return; } dl.save({ filename:fn, data:js }).then(function(){ m.textContent = 'Fájl mentve.'; }, function(){ m.textContent = 'A mentés megszakadt – használd a „Kód másolása” gombot.'; }); }, plain); else plain(); };
  q('#pkLink').onclick = function(){ if (!q('#pkOut').value) q('#pkMake').onclick(); var l = location.href.split('#')[0]+'#pack='+q('#pkOut').value; q('#pkOut').value = l; q('#pkMsg').textContent = 'Link a kimeneti mezőben. Csak az offline (letöltött) HTML-fájllal működik; a claude.ai-os hivatkozásnál a kódot vagy a fájlt használd.'; };
  q('#pkLoad').onclick = function(){ var v = q('#pkIn').value.trim(), m = q('#pkMsg2'); try { var i = v.indexOf('#pack='); if (i >= 0) v = v.slice(i+6); packApply(v.charAt(0) === '{' ? JSON.parse(v) : packDec(v)); } catch(e){ m.textContent = 'Nem sikerült beolvasni: '+e.message; } };
  q('#pkF').onchange = function(){ var f = this.files[0]; if (!f) return; var r = new FileReader(); r.onload = function(){ try { packApply(JSON.parse(r.result)); } catch(e){ q('#pkMsg2').textContent = 'Hibás fájl: '+e.message; } }; r.readAsText(f); };
}

/* --- csomag --- */
function packMake(t, n, v, sc, rt){ var p = { v:1, t:t, n:n, at:new Date().toISOString().slice(0, 16) };
  if (v) { p.L = {}; Object.keys(LCHK).forEach(function(k){ p.L[k] = LCHK[k] ? 1 : 0; }); p.G = {}; Object.keys(LGOFF).forEach(function(k){ if (LGOFF[k]) p.G[k] = 1; }); p.asOff = {}; Object.keys(st.asOff).forEach(function(k){ if (st.asOff[k]) p.asOff[k] = 1; }); p.view = st.view ? st.view.slice() : null; p.th = lsGet('ficTheme') || ''; }
  if (sc) p.sc = eduCustom();
  if (rt && RT.pts.length > 1) p.rt = { tx:RT.txDirty ? RT.txVal : rtText(), ac:RT.ac };
  return p; }
function packEnc(p){ return btoa(unescape(encodeURIComponent(JSON.stringify(p)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
function packDec(c){ c = c.replace(/-/g, '+').replace(/_/g, '/'); while (c.length % 4) c += '='; return JSON.parse(decodeURIComponent(escape(atob(c)))); }
function packApply(p){ if (!p || typeof p !== 'object') throw new Error('üres csomag'); EDU.pack = p;
  if (p.th != null && window.__setTh) window.__setTh(p.th);
  if (p.L) { Object.keys(p.L).forEach(function(k){ if (k in LCHK) LCHK[k] = !!p.L[k]; }); qSync(); }
  if (p.G || p.L) { Object.keys(LGOFF).forEach(function(k){ LGOFF[k] = !!(p.G && p.G[k]); }); document.querySelectorAll('[data-g]').forEach(function(i){ var g = i.getAttribute('data-g'); i.checked = !LGOFF[g]; var dt = i.closest('details'); if (dt) dt.classList.toggle('goff', !!LGOFF[g]); }); }
  if (p.asOff) { Object.keys(st.asOff).forEach(function(k){ st.asOff[k] = false; }); Object.keys(p.asOff).forEach(function(k){ st.asOff[k] = true; }); document.querySelectorAll('[data-as]').forEach(function(i){ i.checked = !st.asOff[i.getAttribute('data-as')]; }); }
  if (p.view !== undefined) { st.view = p.view ? p.view.slice() : null; if (window.__setView) window.__setView(window.__curView()); }
  if (p.rt && p.rt.tx) rtLoad(p.rt.tx, p.rt.ac);
  render(); if (window.__showTabN) window.__showTabN('edu'); eduDraw(); }

/* --- lejátszás --- */
var AN = { on:false, d:0, spd:1, step:false, raf:0, last:0, ev:[], k:0, hold:0, p:null, lab1:'', lab2:'', col:'#c2185b', box:null, msg:null, unit:'', gs:120 };
function anUnitAt(d){ var seg = RT.seg || [], g = null; seg.forEach(function(x){ if (!x.virt && x.d0 <= d+1e-6) g = x; }); return g; }
function anLab(g, p){ if (!g) return 'BFIC'; if (g.key === 'BFIC') { var k = rtBfis(p); return bfisTxt(k); } return g.key === 'EXT' ? (g.ua ? "L'VIV FIR – ZÁRVA" : 'külföld (nem a mi egységünk)') : g.lab+(g.an ? ' – '+g.an : ''); }
function anEvents(){ var seg = RT.seg || [], S = RT.data.s.S, ev = [], co = RT.coEv || [];
  var coIdx = function(g){ for (var i = 0; i < co.length; i++) if (co[i].g === g) return i; return -1; };
  var lvl = function(i){ return rtLvTxt(S[i].alt)+' '+S[i].fr; };
  seg.forEach(function(g, j){ var p = j ? seg[j-1] : null, nx = seg[j+1] || null;
    if (!j) ev.push({ d:0, ty:'start', h:'Indulás', m:'A gép itt van: <b>'+eduEsc(anLab(g, S[g.i0]))+'</b> ('+lvl(g.i0)+').'+(g.key === 'BFIC' ? ' A BFIC tájékoztatja; a gép a BFIC frekvenciáján van.' : '') });
    if (g.key === 'BFIC' && g.sec) g.sec.forEach(function(x, k){ if (!k) return; ev.push({ d:x.d, ty:'info', h:'Szektorváltás a BFIC-en belül', m:'Frekvenciaváltás: <b>'+eduEsc(bfisTxt(x.n))+'</b> – belső átadás, nincs külső koordináció.' }); });
    if (!p) return;
    if (g.ua) { ev.push({ d:g.d0, ty:'warn', stop:1, h:'⚠ Lezárt légtér', m:"Az ukrán L'viv FIR a polgári légiforgalom elől le van zárva (NOTAM A0021/26, EASA CZIB-2022-01R14). Ide nem léphet a gép – a BFIC figyelmezteti a pilótát." }); return; }
    if (g.virt) { ev.push({ d:g.d0, ty:'co', stop:1, h:'Külföldről közvetlenül TIZ-be', m:'A külföldi egység (<b>'+eduEsc(p.lab)+'</b>) a <b>BFIC</b>-et hívja (becslés/revízió) – a gép jellemzően nem is lép a BFIC légterébe. A BFIC'+(g.sec && g.sec[0] ? ' ('+eduEsc(BFISA[g.sec[0].n])+')' : '')+' ennek alapján hívja: <b>'+eduEsc(nx ? nx.lab : '')+'</b>.' }); return; }
    if (g.key === 'BFIC') { var k0 = g.sec && g.sec[0] ? g.sec[0].n : null;
      ev.push({ d:g.d0, ty:'in', stop:1, h:'Belépés a BFIC légterébe', m:(p.key === 'EXT' ? 'Külföldről érkezik.' : p.fic ? 'A szomszéd FIC (<b>'+eduEsc(p.lab)+'</b>) becslést/revíziót ad a BFIC-nek.' : 'Kilép: <b>'+eduEsc(p.lab)+'</b> ('+eduEsc(p.an || '')+') – az átadó egység adja át a gépet.')+' A gép a <b>'+eduEsc(bfisTxt(k0))+'</b> frekvenciájára jön ('+lvl(g.i0)+').' }); return; }
    if (p.key === 'BFIC') { var ks = p.sec && p.sec.length ? p.sec[p.sec.length-1].n : null, ci = coIdx(g);
      ev.push({ d:g.d0, ty:'co', stop:1, ci:ci, h:'Koordináció: BFIC → '+(g.fic ? 'szomszéd FIC' : g.an), m:'A <b>BFIC'+(ks ? ' '+eduEsc(BFISA[ks]) : '')+'</b> hívja: <b>'+eduEsc(g.lab)+'</b>'+(g.an ? ' ('+eduEsc(g.an)+')' : '')+' – '+lvl(g.i0)+'. Tartalom: hívójel, típus, SSR-kód, útvonal és magasság, becsült idő a határon / belépési ponton.'+(S[g.i0].fr === 'VFR' && /TMA|CTR|CTA/.test(g.an || '') ? ' <b>VFR belépés szabályozott légtérbe: ATC-engedély kell.</b>' : '') }); return; }
    ev.push({ d:g.d0, ty:'info', h:'Egységváltás (nem a mi koordinációnk)', m:eduEsc(p.lab)+' → <b>'+eduEsc(g.lab)+'</b> – a két egység egymás között oldja meg.' }); });
  ev.push({ d:RT.data.s.tot, ty:'end', stop:1, h:'Érkezés', m:'Vége az útvonalnak. Hívási sorrend: <b>'+(RT.callSeqX || RT.callSeq || []).map(eduEsc).join(' → ')+'</b>' });
  ev.sort(function(a, b){ return a.d-b.d; }); return ev; }
function anStart(){ if (!RT.data || !RT.seg) { alert('Előbb adj meg egy útvonalat (legalább két pont).'); return; }
  if (RT.quiz && !RT.quizShow) { alert('Gyakorló módban a lejátszás az ellenőrzés után indítható (különben elárulná a megoldást).'); return; }
  anStop(true); var m = /^N0*(\d+)/.exec(RT.spd || ''); AN.gs = m ? +m[1] : 120;
  AN.on = true; AN.d = 0; AN.k = 0; AN.hold = 0; AN.last = 0; AN.ev = anEvents(); AN.unit = '';
  var spd = document.getElementById('rtspd'), stp = document.getElementById('rtstep'); if (spd) AN.spd = +spd.value || 1; if (stp) AN.step = stp.checked;
  anZoom(); anBox(); anUpd(true); AN.raf = requestAnimationFrame(anFrame); }
function anZoom(){ var S = RT.data.s.S, e = D.extent, W = e[1]-e[0], H = e[3]-e[2], x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  S.forEach(function(p){ x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); });
  var z = Math.max(1, Math.min(6, W/((x1-x0)*1.5+0.3), H/((y1-y0)*1.5+0.3))); viewTo([(x0+x1)/2/D.KX, (y0+y1)/2, z]); }
function anStop(keep){ AN.on = false; cancelAnimationFrame(AN.raf); AN.p = null; if (AN.box && !keep) { AN.box.remove(); AN.box = null; } if (!keep) { X.hl = null; } if (D) render(); }
function anFrame(ts){ if (!AN.on) return; if (!RT.data || !RT.seg) { anStop(); return; } var dt = AN.last ? Math.min(0.1, (ts-AN.last)/1000) : 0; AN.last = ts; var tot = RT.data.s.tot;
  if (AN.paused) { AN.raf = requestAnimationFrame(anFrame); return; }
  if (AN.hold > 0) { if (!AN.step) AN.hold -= dt; } else AN.d = Math.min(tot, AN.d+dt*AN.spd*NMPS);
  if (AN.hold <= 0) while (AN.k < AN.ev.length && AN.ev[AN.k].d <= AN.d+1e-6) { var e = AN.ev[AN.k++]; anShow(e); if (e.stop) { AN.d = Math.max(AN.d, e.d); AN.hold = AN.step ? 1e9 : (e.ty === 'end' ? 0 : 2.6/Math.sqrt(AN.spd)); anBoxBtns(); break; } }
  anUpd(false);
  if (AN.d >= tot && AN.k >= AN.ev.length && AN.hold <= 0) { AN.on = false; anBoxBtns(); return; }
  AN.raf = requestAnimationFrame(anFrame); }
function anShow(e){ if (!AN.msg) return; var c = { co:'#e65100', in:'#1e8449', warn:'#b71c1c', info:'#455a64', start:'#1565c0', end:'#1565c0' }[e.ty] || '#333';
  AN.msg.innerHTML = '<div style="border-left:5px solid '+c+';padding:4px 8px;background:rgba(0,0,0,.03);border-radius:4px"><b style="color:'+c+'">'+eduEsc(e.h)+'</b> <span style="color:#777;font-size:11px">~'+e.d.toFixed(0)+' NM</span><div style="margin-top:2px">'+e.m+'</div>'+(e.ci >= 0 ? '<button class="anCo" data-e="'+e.ci+'" style="margin-top:4px;font-size:11px">📋 Koordinációs adatlap</button>' : '')+'</div>';
  var b = AN.msg.querySelector('.anCo'); if (b) b.onclick = function(){ AN.paused = true; anBoxBtns(); coOpen(+b.getAttribute('data-e')); };
  anBoxBtns(); }
function anUpd(force){ var S = RT.data.s.S, d = AN.d, i = 0; while (i < S.length-2 && S[i+1].d < d) i++; var a = S[i], b = S[Math.min(i+1, S.length-1)], t = b.d > a.d ? Math.max(0, Math.min(1, (d-a.d)/(b.d-a.d))) : 0;
  var p = { x:a.x+(b.x-a.x)*t, y:a.y+(b.y-a.y)*t, alt:a.alt+(b.alt-a.alt)*t, fr:a.fr, hd:Math.atan2(-(b.y-a.y), (b.x-a.x))*180/Math.PI }; AN.p = p;
  var g = anUnitAt(d), u = anLab(g, p), sec = g && g.key === 'BFIC' ? rtBfis(p) : null;
  AN.lab1 = (CO.st.cs || 'HA-ABC')+'  '+rtLvTxt(p.alt)+' '+p.fr; AN.lab2 = u.replace(/^BUDAPEST INFORMATION /, 'BFIC ');
  AN.col = g && g.key === 'BFIC' ? (BFISC[sec] || '#1e8449') : g && g.ua ? '#b71c1c' : g && g.key === 'EXT' ? '#7f8c8d' : g && g.fic ? '#1565c0' : '#e65100';
  if (force || u !== AN.unit) { AN.unit = u; var hl = null;
    if (g && g.key === 'BFIC' && sec) hl = { x:BFISL[sec][0]*D.KX, y:BFISL[sec][1], l:'BUDAPEST INFORMATION '+sec, poly:D.bfis[sec] };
    else if (g && g.an) { var A = D.as.filter(function(x){ return x.name === g.an; })[0]; if (A) hl = { x:A.lx, y:A.ly, l:A.name, poly:A.poly }; }
    X.hl = hl; render(); }
  else { var mk = document.getElementById('anmk'); if (mk) { mk.setAttribute('transform', 'translate('+f(p.x)+','+f(sy(p.y))+')'); var pl = mk.querySelector('.anpl'); if (pl) pl.setAttribute('transform', 'rotate('+p.hd.toFixed(1)+') scale('+f(1.5*PT*anK())+')'); var ts = mk.querySelectorAll('.anlb tspan'); if (ts[0]) ts[0].textContent = AN.lab1; if (ts[1]) ts[1].textContent = AN.lab2; } }
  var sv = RT.box && RT.box.querySelector('#rthv'); if (sv) { var x = 46+d/RT.data.s.tot*(620-46-8); sv.setAttribute('x1', x); sv.setAttribute('x2', x); sv.setAttribute('visibility', 'visible'); }
  if (AN.st) { var mins = d/AN.gs*60; AN.st.innerHTML = 'Most: <b style="color:'+AN.col+'">'+eduEsc(u)+'</b><br>'+rtLvTxt(p.alt)+' · '+p.fr+' · '+d.toFixed(0)+' / '+RT.data.s.tot.toFixed(0)+' NM · T+'+Math.floor(mins)+':'+('0'+Math.floor((mins % 1)*60)).slice(-2)+' ('+AN.gs+' kt GS)'; }
  if (AN.seq) { var cs = RT.callSeqX || RT.callSeq || [], segs = (RT.seg || []).filter(function(x){ return x.key !== 'EXT'; }), ci = -1; segs.forEach(function(x, k){ if (x.d0 <= d+1e-6) ci = k; });
    AN.seq.innerHTML = cs.map(function(c, k){ return '<span style="display:inline-block;margin:1px 2px;padding:1px 6px;border-radius:999px;font-size:11px;'+(k === ci ? 'background:'+AN.col+';color:#fff;font-weight:700' : k < ci ? 'background:#e0e0e0;color:#555' : 'border:1px solid #bbb')+'">'+eduEsc(c)+'</span>'; }).join('→'); } }
function anBox(){ if (AN.box) AN.box.remove(); var b = document.createElement('div'); b.id = 'anbox'; AN.box = b;
  b.style.cssText = 'position:fixed;bottom:14px;right:14px;width:min(520px,94vw);z-index:9300;background:#fff;color:#1b2631;border:2px solid #1565c0;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,.35);padding:8px 10px;font:13px system-ui,sans-serif';
  b.innerHTML = '<div style="display:flex;justify-content:space-between;align-items:center"><b>✈ Lejátszás – koordináció lépésről lépésre</b><a id="anx" style="cursor:pointer;font-size:16px">✕</a></div><div id="anst" style="margin:4px 0"></div><div id="anseq" style="margin:2px 0 6px"></div><div id="anmsg" style="min-height:44px"></div><div id="anbt" style="display:flex;gap:6px;margin-top:6px;flex-wrap:wrap;align-items:center"></div>';
  document.body.appendChild(b); AN.st = b.querySelector('#anst'); AN.seq = b.querySelector('#anseq'); AN.msg = b.querySelector('#anmsg'); b.querySelector('#anx').onclick = function(){ anStop(); };
  makeDrag(b, 'ficAnPos', function(t){ return !/^(BUTTON|INPUT|SELECT|LABEL|OPTION|A)$/i.test(t.tagName); }); anBoxBtns(); }
function anBoxBtns(){ var w = AN.box && AN.box.querySelector('#anbt'); if (!w) return; var running = AN.on && !AN.paused;
  w.innerHTML = (AN.on ? '<button id="anP">'+(running ? '⏸ Szünet' : '▶ Folytatás')+'</button>' : '<button id="anR" class="pri">↻ Újra</button>')+(AN.on && AN.hold > 0 ? '<button id="anN" class="pri">⏭ Tovább</button>' : '')
    +'<label style="font-size:12px">Sebesség <select id="anS">'+[0.5, 1, 2, 4].map(function(v){ return '<option value="'+v+'"'+(v === AN.spd ? ' selected' : '')+'>'+String(v).replace('.', ',')+'×</option>'; }).join('')+'</select></label><label style="font-size:12px"><input type="checkbox" id="anT"'+(AN.step ? ' checked' : '')+'> lépésenként</label>';
  var g = function(s){ return w.querySelector(s); };
  if (g('#anP')) g('#anP').onclick = function(){ AN.paused = !AN.paused; AN.last = 0; anBoxBtns(); };
  if (g('#anR')) g('#anR').onclick = function(){ anStart(); };
  if (g('#anN')) g('#anN').onclick = function(){ AN.hold = 0; AN.paused = false; anBoxBtns(); };
  g('#anS').onchange = function(){ AN.spd = +this.value; };
  g('#anT').onchange = function(){ AN.step = this.checked; if (!AN.step && AN.hold > 1e8) AN.hold = 0.5; }; }
function anK(){ var e = D.extent, W = e[1]-e[0]; return Math.max(0.3, Math.sqrt((st.view ? st.view[2] : W)/W)); }
function anSvg(){ var p = AN.p; if (!p) return ''; var c = AN.col, k = anK();
  return '<g id="anmk" pointer-events="none" transform="translate('+f(p.x)+','+f(sy(p.y))+')"><circle r="'+f(7*PT*k)+'" fill="'+c+'" fill-opacity=".16" stroke="'+c+'" stroke-width="'+f(0.9*PT)+'"/>'
    +'<g class="anpl" transform="rotate('+p.hd.toFixed(1)+') scale('+f(1.5*PT*k)+')"><path d="M6,0 L1,-1 L-1,-6 L-2.4,-6 L-1.2,-1 L-4,-0.9 L-5.2,-2.6 L-6,-2.6 L-5.4,0 L-6,2.6 L-5.2,2.6 L-4,0.9 L-1.2,1 L-2.4,6 L-1,6 L1,1 Z" fill="#111" stroke="#fff" stroke-width="0.4"/></g>'
    +'<g class="anlb">'+textLines(9*PT*k, -8*PT*k, [AN.lab1, AN.lab2], 4.4*PT*k, { c:'#111', b:1, halo:1.6*PT, anchor:'start' })+'</g></g>'; }
document.addEventListener('click', function(ev){ var t = ev.target; if (!t || !t.id) return;
  if (t.id === 'rtplay') anStart();
  if (t.id === 'rtspd') return; });
document.addEventListener('change', function(ev){ var t = ev.target; if (!t) return; if (t.id === 'rtspd') AN.spd = +t.value || 1; if (t.id === 'rtstep') AN.step = t.checked; });

/* --- indítás --- */
window.__edu = { rtLoad:rtLoad, eduStart:eduStart, anStart:anStart, anStop:anStop, packEnc:packEnc, packDec:packDec, packApply:packApply, packMake:packMake, eduCheck:eduCheck, EDU:EDU, AN:AN, SCN:SCN };
var eduT0 = Date.now();
(function eduInit(){ if (!document.getElementById('eduHost') || !D || !D.as || ((!AP || !WP || !NV) && Date.now()-eduT0 < 9000)) { setTimeout(eduInit, 300); return; }
  eduDraw();
  var hs = location.hash || ''; if (hs.indexOf('#pack=') === 0) { try { packApply(packDec(hs.slice(6))); } catch(e){ console.log('pack', e); } } })();
