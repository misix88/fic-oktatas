  /* ---- geometria ---- */
  function hex2rgb(h){ var n = parseInt(h.slice(1), 16); return [(n>>16&255)/255, (n>>8&255)/255, (n&255)/255]; }
  function earTri(p){
    var n = p.length, idx = [], V = [], i; for (i = 0; i < n; i++) V.push(i);
    var ar = 0; for (i = 0; i < n; i++) { var j = (i+1)%n; ar += p[i][0]*p[j][1] - p[j][0]*p[i][1]; } if (ar < 0) V.reverse();
    var guard = 0, k = 0;
    while (V.length > 3 && guard++ < n*4) { var ear = false, L = V.length;
      for (var t = 0; t < L; t++) { k = (k+1)%L; var a = V[(k+L-1)%L], b = V[k], c = V[(k+1)%L];
        var ax = p[a][0], ay = p[a][1], bx = p[b][0], by = p[b][1], cx = p[c][0], cy = p[c][1];
        if ((bx-ax)*(cy-ay) - (by-ay)*(cx-ax) <= 1e-12) continue;
        var ok = true; for (var m = 0; m < L; m++) { var q = V[m]; if (q === a || q === b || q === c) continue; var px = p[q][0], py = p[q][1];
          var d1 = (bx-ax)*(py-ay) - (by-ay)*(px-ax), d2 = (cx-bx)*(py-by) - (cy-by)*(px-bx), d3 = (ax-cx)*(py-cy) - (ay-cy)*(px-cx);
          if (d1 >= 0 && d2 >= 0 && d3 >= 0) { ok = false; break; } }
        if (ok) { idx.push(a, b, c); V.splice(k, 1); k = Math.max(0, k-1); ear = true; break; } }
      if (!ear) break; }
    if (V.length === 3) idx.push(V[0], V[1], V[2]); return idx;
  }
  var TR = [], LN = [], WT = [], AR = [];
  function pv(arr, x, y, z, c, a){ arr.push(x, y, z, c[0], c[1], c[2], a); }
  function line(arr, a, b, c, al){ pv(arr, a[0], a[1], a[2], c, al); pv(arr, b[0], b[1], b[2], c, al); }
  items.forEach(function(it){
    var c = hex2rgb(it.col), n = it.p.length, w = it.p.map(function(q){ return W3(q[0], q[1]); }), zl = it.lo*FT, zh = it.hi*FT, i;
    for (i = 0; i < n; i++) { var j = (i+1)%n, sh = Math.abs(Math.sin(Math.atan2(w[j][1]-w[i][1], w[j][0]-w[i][0]))), al = 0.13 + 0.14*sh;
      pv(TR, w[i][0], w[i][1], zl, c, al); pv(TR, w[j][0], w[j][1], zl, c, al); pv(TR, w[j][0], w[j][1], zh, c, al);
      pv(TR, w[i][0], w[i][1], zl, c, al); pv(TR, w[j][0], w[j][1], zh, c, al); pv(TR, w[i][0], w[i][1], zh, c, al);
      line(LN, [w[i][0], w[i][1], zh], [w[j][0], w[j][1], zh], c, 1);
      line(LN, [w[i][0], w[i][1], zl], [w[j][0], w[j][1], zl], c, 0.55); }
    var vs = Math.max(1, Math.ceil(n/14)); for (i = 0; i < n; i += vs) line(LN, [w[i][0], w[i][1], zl], [w[i][0], w[i][1], zh], c, 0.5);
    var cs = Math.max(1, Math.ceil(n/150)), cp = [], cw = []; for (i = 0; i < n; i += cs) { cp.push(w[i]); }
    var ix = earTri(cp); for (i = 0; i < ix.length; i++) { var q = cp[ix[i]]; pv(TR, q[0], q[1], zh, c, 0.2); }
    if (it.lo > 0) for (i = 0; i < ix.length; i++) { var q2 = cp[ix[i]]; pv(TR, q2[0], q2[1], zl, c, 0.1); }
  });
  var ccol = { hu:[1, 1, 1], ot:[0.65, 0.72, 0.8] };
  Object.keys(D.countries).forEach(function(k){ var hu = k === 'Hungary'; D.countries[k].forEach(function(r){ var m = r.length; for (var i = 0; i < m; i++) { var a = W3(r[i][0], r[i][1]), b = W3(r[(i+1)%m][0], r[(i+1)%m][1]);
      line(LN, [a[0], a[1], 0.002], [b[0], b[1], 0.002], hu ? ccol.hu : ccol.ot, hu ? 0.95 : 0.35);
      if (hu) line(LN, [a[0], a[1], 9500*FT], [b[0], b[1], 9500*FT], ccol.hu, 0.4); } }); });
  var wcol = [0.36, 0.68, 0.89];
  function waterAdd(G, a){ if (!G) return; G.rivers.forEach(function(r){ for (var i = 0; i < r.p.length-1; i++) { var p = W3(r.p[i][0], r.p[i][1]), q = W3(r.p[i+1][0], r.p[i+1][1]); line(WT, [p[0], p[1], 0.003], [q[0], q[1], 0.003], wcol, a); } });
    G.lakes.forEach(function(k){ var m = k.p.length; for (var i = 0; i < m; i++) { var p = W3(k.p[i][0], k.p[i][1]), q = W3(k.p[(i+1)%m][0], k.p[(i+1)%m][1]); line(WT, [p[0], p[1], 0.003], [q[0], q[1], 0.003], [0.55, 0.8, 0.95], 0.95); } }); }
  waterAdd(G2, 0.9); waterAdd(W2, 0.6);
  var APL = [];
  if (AP) AP.forEach(function(a){ var rd = RWD && RWD[a.i], p = LL(a.x, a.y), big = a.t === 'L' || a.t === 'M';
    line(AR, [p[0], p[1], 0], [p[0], p[1], 1.2], big ? [1, 0.72, 0.3] : [0.75, 0.85, 0.55], 0.8);
    if (rd) rd.r.forEach(function(r){ if (!r[7] || r[8]) return; var A = LL(r[7][1], r[7][0]), B = LL(r[7][3], r[7][2]), dx = B[0]-A[0], dy = B[1]-A[1], L = Math.hypot(dx, dy) || 1, hw = Math.max((r[3] || 30)*2, 150)/2000, nx = -dy/L*hw, ny = dx/L*hw, c = [1, 0.93, 0.5], z = 0.004;
      [[A[0]+nx, A[1]+ny], [A[0]-nx, A[1]-ny], [B[0]-nx, B[1]-ny], [A[0]+nx, A[1]+ny], [B[0]-nx, B[1]-ny], [B[0]+nx, B[1]+ny]].forEach(function(q){ pv(AR, q[0], q[1], z, c, 1); }); });
    APL.push({ a:a, p:p, rd:rd }); });
  /* ---- WebGL ---- */
  function sh(type, src){ var o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); return o; }
  function prog(vs, fs){ var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); return p; }
  var P1 = prog('#version 300 es\nin vec3 aP; in vec4 aC; uniform mat4 uM; uniform float uEx; out vec4 vC; void main(){ vC = aC; gl_Position = uM*vec4(aP.xy, aP.z*uEx, 1.0); }',
                '#version 300 es\nprecision mediump float; in vec4 vC; out vec4 o; void main(){ o = vC; }');
  var P2 = prog('#version 300 es\nin vec2 aP; in vec2 aT; uniform mat4 uM; out vec2 vT; void main(){ vT = aT; gl_Position = uM*vec4(aP, 0.0, 1.0); }',
                '#version 300 es\nprecision mediump float; in vec2 vT; uniform sampler2D uS; uniform float uU; out vec4 o; void main(){ vec3 base = vec3(0.10, 0.16, 0.2); if (uU > 0.5) { vec4 t = texture(uS, vT); base = mix(base, t.rgb*1.15, t.a*0.9); } o = vec4(base, 1.0); }');
  function buf(a){ var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(a), gl.STATIC_DRAW); return { b:b, n:a.length/7 }; }
  var BT = buf(TR), BL = buf(LN), BW = buf(WT), BA = buf(AR);
  var vaoCache = {};
  function bindV(P, B){ gl.bindBuffer(gl.ARRAY_BUFFER, B.b); var a = gl.getAttribLocation(P, 'aP'), c = gl.getAttribLocation(P, 'aC');
    gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 3, gl.FLOAT, false, 28, 0); gl.enableVertexAttribArray(c); gl.vertexAttribPointer(c, 4, gl.FLOAT, false, 28, 12); }
  var e = D.extent, lo0 = e[0]/KX, lo1 = e[1]/KX, la0 = e[2], la1 = e[3], A0 = LL(lo0, la0), A1 = LL(lo1, la1);
  var gq = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, gq);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([A0[0], A0[1], 0, 1,  A1[0], A0[1], 1, 1,  A0[0], A1[1], 0, 0,  A1[0], A0[1], 1, 1,  A1[0], A1[1], 1, 0,  A0[0], A1[1], 0, 0]), gl.STATIC_DRAW);
  var tex = gl.createTexture(), texOk = false, im = new Image();
  im.onload = function(){ gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); texOk = true; };
  im.src = 'terrain.png';
  /* ---- matek ---- */
  function mMul(a, b){ var o = new Array(16); for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) { var s = 0; for (var k = 0; k < 4; k++) s += a[k*4+i]*b[j*4+k]; o[j*4+i] = s; } return o; }
  function mPersp(f, a, n, fr){ var t = 1/Math.tan(f/2); return [t/a, 0, 0, 0,  0, t, 0, 0,  0, 0, (fr+n)/(n-fr), -1,  0, 0, 2*fr*n/(n-fr), 0]; }
  function nrm3(v){ var l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0]/l, v[1]/l, v[2]/l]; }
  function mLook(ey, c){ var z = nrm3([ey[0]-c[0], ey[1]-c[1], ey[2]-c[2]]), x = nrm3([z[1], -z[0], 0]), y = [z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]];
    return [x[0], y[0], z[0], 0,  x[1], y[1], z[1], 0,  x[2], y[2], z[2], 0,  -(x[0]*ey[0]+x[1]*ey[1]+x[2]*ey[2]), -(y[0]*ey[0]+y[1]*ey[1]+y[2]*ey[2]), -(z[0]*ey[0]+z[1]*ey[1]+z[2]*ey[2]), 1]; }
  /* ---- kamera ---- */
  var S = { mode:'orbit', yaw:20, pit:-42, dist:780, tgt:[0, 0, 0], pos:[0, -300, 120], ex:8, spd:1.5, auto:false, keys:{}, drag:null }, M = null, EYE = [0, 0, 0], W, H, dpr = window.devicePixelRatio || 1, raf = 0, last = 0;
  function dirv(){ var y = S.yaw*Math.PI/180, p = S.pit*Math.PI/180; return [Math.sin(y)*Math.cos(p), Math.cos(y)*Math.cos(p), Math.sin(p)]; }
  function size(){ W = cv.clientWidth; H = cv.clientHeight; cv.width = W*dpr; cv.height = H*dpr; oc.width = W*dpr; oc.height = H*dpr; }
  size();
  function setHelp(){ ov.querySelector('#v3help').innerHTML = S.mode === 'fly' ? 'Szabad repülés: egér húzása – körbenézés · <b>W/S</b> előre/hátra · <b>A/D</b> oldalra · <b>Q/E</b> (vagy Space/C) le/fel · <b>Shift</b> gyorsabb · görgő: sebesség' : 'Húzd: forgatás · görgő: nagyítás · <b>WASD</b>: mozgatás · Shift: gyorsabb · a magasságok függőlegesen túlnagyítva · felső korlát: FL200'; }
  setHelp();
  function spdKm(){ return Math.pow(10, S.spd); }
  function setMode(m){ if (m === S.mode) return; var d = dirv();
    if (m === 'fly') { S.pos = EYE.slice(); } else { S.tgt = [S.pos[0]+d[0]*S.dist, S.pos[1]+d[1]*S.dist, Math.max(0, S.pos[2]+d[2]*S.dist)]; if (S.pit > -3) S.pit = -20; }
    S.mode = m; ov.querySelector('#v3m').value = m; setHelp(); }
  function proj(x, y, z){ var zz = z*S.ex, c0 = M[0]*x+M[4]*y+M[8]*zz+M[12], c1 = M[1]*x+M[5]*y+M[9]*zz+M[13], c3 = M[3]*x+M[7]*y+M[11]*zz+M[15];
    if (c3 <= 0.01) return null; return [(c0/c3*0.5+0.5)*W, (1-(c1/c3*0.5+0.5))*H, c3]; }
  function step(dt){
    var k = S.keys, fast = k.shift ? 4 : 1, d = dirv(), yy = S.yaw*Math.PI/180, r = [Math.cos(yy), -Math.sin(yy), 0], mv = [0, 0, 0];
    var f = (k.w ? 1 : 0) - (k.s ? 1 : 0), rt = (k.d ? 1 : 0) - (k.a ? 1 : 0), up = (k.e || k.space ? 1 : 0) - (k.q || k.c ? 1 : 0);
    if (S.mode === 'fly') { var v = spdKm()*fast*dt; S.pos[0] += (d[0]*f + r[0]*rt)*v; S.pos[1] += (d[1]*f + r[1]*rt)*v; S.pos[2] += (d[2]*f + up)*v; if (S.pos[2] < 0.03*S.ex) S.pos[2] = 0.03*S.ex; }
    else { var vo = S.dist*0.7*fast*dt, hd = [Math.sin(yy), Math.cos(yy)]; S.tgt[0] += (hd[0]*f + r[0]*rt)*vo; S.tgt[1] += (hd[1]*f + r[1]*rt)*vo; S.tgt[2] = Math.max(0, S.tgt[2] + up*vo*0.3); if (S.auto && !S.drag) S.yaw += dt*8; }
  }
  var lastTxt = '';
  function frame(t){
    if (!document.body.contains(ov)) return; var dt = Math.min(0.1, (t-last)/1000 || 0.016); last = t; step(dt);
    var d = dirv(), eye, cen;
    if (S.mode === 'fly') { eye = S.pos; cen = [eye[0]+d[0], eye[1]+d[1], eye[2]+d[2]]; } else { cen = S.tgt; eye = [cen[0]-d[0]*S.dist, cen[1]-d[1]*S.dist, cen[2]-d[2]*S.dist]; if (eye[2] < 0.03*S.ex) eye[2] = 0.03*S.ex; }
    EYE = eye;
    var near = Math.max(0.02, Math.min(5, eye[2]*0.06)), pm = mPersp(60*Math.PI/180, W/H, near, 4000), vm = mLook(eye, cen); M = mMul(pm, vm);
    gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0.03, 0.07, 0.11, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(P2); gl.uniformMatrix4fv(gl.getUniformLocation(P2, 'uM'), false, new Float32Array(M)); gl.uniform1f(gl.getUniformLocation(P2, 'uU'), texOk && ov.querySelector('#v3tx').checked ? 1 : 0);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(gl.getUniformLocation(P2, 'uS'), 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gq); var pa = gl.getAttribLocation(P2, 'aP'), ta = gl.getAttribLocation(P2, 'aT'); gl.enableVertexAttribArray(pa); gl.vertexAttribPointer(pa, 2, gl.FLOAT, false, 16, 0); gl.enableVertexAttribArray(ta); gl.vertexAttribPointer(ta, 2, gl.FLOAT, false, 16, 8);
    gl.drawArrays(gl.TRIANGLES, 0, 6); gl.disableVertexAttribArray(ta);
    gl.useProgram(P1); gl.uniformMatrix4fv(gl.getUniformLocation(P1, 'uM'), false, new Float32Array(M)); gl.uniform1f(gl.getUniformLocation(P1, 'uEx'), S.ex);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    if (ov.querySelector('#v3w').checked) { gl.depthMask(true); bindV(P1, BW); gl.drawArrays(gl.LINES, 0, BW.n); }
    bindV(P1, BL); gl.drawArrays(gl.LINES, 0, BL.n);
    gl.depthMask(false); bindV(P1, BT); gl.drawArrays(gl.TRIANGLES, 0, BT.n); gl.depthMask(true);
    bindV(P1, BL); gl.drawArrays(gl.LINES, 0, BL.n);
    if (ov.querySelector('#v3a').checked) { gl.disable(gl.DEPTH_TEST); bindV(P1, BA); var nl = AR.length/7; gl.drawArrays(gl.TRIANGLES, 0, nl); }
    drawLabels();
    var lon = 19.5 + eye[0]/75.6, lat = 47.2 + eye[1]/111.2, alt = Math.round(eye[2]/S.ex/FT/10)*10;
    var hd = (Math.round(S.yaw) % 360 + 360) % 360, txt = (S.mode === 'fly' ? 'Szabad repülés' : 'Körbenézés') + '<br>Pozíció: ' + lat.toFixed(3) + '°É, ' + lon.toFixed(3) + '°K<br>Magasság: ' + alt.toLocaleString('hu-HU') + ' ft (FL' + Math.round(alt/100) + ') · irány ' + hd + '°<br><small style="opacity:.7">Sebesség: ' + Math.round(spdKm()*(S.keys.shift ? 4 : 1)) + ' km/s · domborzat: csak árnyékolt textúra</small>';
    if (txt !== lastTxt) { ov.querySelector('#v3h').innerHTML = txt; lastTxt = txt; }
    raf = requestAnimationFrame(frame);
  }
  function drawLabels(){
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); if (!ov.querySelector('#v3l').checked) return;
    g.textAlign = 'center'; g.lineJoin = 'round'; g.lineWidth = 3; g.font = '600 11px system-ui';
    var cand = [], seen = {};
    items.forEach(function(it){ if (seen[it.name]) return; var p = proj(W3(it.mx, it.my)[0], W3(it.mx, it.my)[1], it.hi*FT); if (!p || p[0] < -40 || p[0] > W+40 || p[1] < -10 || p[1] > H+10) return; seen[it.name] = 1; cand.push({ t:it.name + ' ' + (it.lo ? it.lo + '–' : 'GND–') + it.hi + (it.cut ? '+' : ''), x:p[0], y:p[1], d:p[2], c:it.col }); });
    cand.sort(function(a, b){ return a.d - b.d; });
    var maxN = 40, boxes = [];
    cand.slice(0, maxN).forEach(function(c){ var w = g.measureText(c.t).width, bx = [c.x-w/2-2, c.y-12, c.x+w/2+2, c.y+3], hit = boxes.some(function(b){ return bx[0] < b[2] && bx[2] > b[0] && bx[1] < b[3] && bx[3] > b[1]; }); if (hit) return; boxes.push(bx);
      g.strokeStyle = 'rgba(5,15,25,.85)'; g.strokeText(c.t, c.x, c.y); g.fillStyle = c.c; g.fillText(c.t, c.x, c.y); });
    if (ov.querySelector('#v3a').checked) {
      var near = [];
      APL.forEach(function(q){ var p = proj(q.p[0], q.p[1], 0.3); if (!p || p[0] < -40 || p[0] > W+40 || p[1] < -10 || p[1] > H+10) return; var dk = Math.hypot(q.p[0]-EYE[0], q.p[1]-EYE[1], EYE[2]/S.ex - 0.1); q.sx = p[0]; q.sy = p[1]; q.dk = dk; near.push(q); });
      near.sort(function(a, b){ return a.dk - b.dk; });
      g.font = '600 11px system-ui'; var shown = 0, ab = [];
      near.forEach(function(q){ if (q.dk > 260 && !(q.a.t === 'L' || q.a.t === 'M')) return; if (shown > 60) return;
        var lines = [q.a.i], full = q.dk < 45 && q.rd && shown < 6;
        if (full) { lines = [q.a.i + ' · ' + q.a.n + (q.rd.e != null ? ' · ' + q.rd.e + ' m' : '')]; q.rd.r.forEach(function(r){ lines.push('RWY ' + r[0] + '/' + r[1] + ' · ' + (r[2] || '?') + '×' + (r[3] || '?') + ' m · ' + (r[4] || '?') + (r[5] != null ? ' · ' + r[5] + '°/' + r[6] + '°T' : '') + (r[8] ? ' (zárva)' : '')); }); }
        var w = 0; lines.forEach(function(l){ w = Math.max(w, g.measureText(l).width); });
        var bx = [q.sx-w/2-3, q.sy-lines.length*14-8, q.sx+w/2+3, q.sy-6]; if (!full && ab.some(function(b){ return bx[0] < b[2] && bx[2] > b[0] && bx[1] < b[3] && bx[3] > b[1]; })) return; ab.push(bx); shown++;
        if (full) { g.fillStyle = 'rgba(5,15,25,.78)'; g.fillRect(bx[0], bx[1], bx[2]-bx[0], bx[3]-bx[1]); }
        lines.forEach(function(l, i){ var y = q.sy - 10 - (lines.length-1-i)*14; if (!full) { g.strokeStyle = 'rgba(5,15,25,.85)'; g.strokeText(l, q.sx, y); } g.fillStyle = i ? '#fff3c4' : '#ffcc80'; g.fillText(l, q.sx, y); }); });
    }
    var ax = 28, ay0 = H - 90; g.textAlign = 'left'; g.fillStyle = '#9fb7cc'; g.font = '11px system-ui';
  }
  /* ---- események ---- */
  cv.addEventListener('pointerdown', function(ev){ S.drag = { x:ev.clientX, y:ev.clientY, yaw:S.yaw, pit:S.pit }; cv.setPointerCapture(ev.pointerId); cv.style.cursor = 'grabbing'; });
  cv.addEventListener('pointermove', function(ev){ if (!S.drag) return; var dx = ev.clientX-S.drag.x, dy = ev.clientY-S.drag.y;
    if (S.mode === 'fly') { S.yaw = S.drag.yaw + dx*0.25; S.pit = Math.max(-89, Math.min(89, S.drag.pit - dy*0.25)); } else { S.yaw = S.drag.yaw - dx*0.3; S.pit = Math.max(-89, Math.min(-3, S.drag.pit + dy*0.3)); } });
  cv.addEventListener('pointerup', function(){ S.drag = null; cv.style.cursor = 'grab'; });
  cv.addEventListener('wheel', function(ev){ ev.preventDefault(); var u = ev.deltaY < 0 ? 1 : -1;
    if (S.mode === 'fly') { S.spd = Math.max(-1, Math.min(3, S.spd + u*0.08)); ov.querySelector('#v3v').value = S.spd; } else S.dist = Math.max(2, Math.min(2500, S.dist*(u > 0 ? 0.9 : 1.1))); }, { passive:false });
  var KM = { w:'w', a:'a', s:'s', d:'d', q:'q', e:'e', c:'c', ' ':'space', Shift:'shift', ArrowUp:'w', ArrowDown:'s', ArrowLeft:'a', ArrowRight:'d' };
  function onKD(ev){ if (ev.key === 'Escape') { close(); return; } var k = KM[ev.key.length === 1 ? ev.key.toLowerCase() : ev.key]; if (k) { S.keys[k] = true; if (ev.key === ' ' || ev.key.indexOf('Arrow') === 0) ev.preventDefault(); } }
  function onKU(ev){ var k = KM[ev.key.length === 1 ? ev.key.toLowerCase() : ev.key]; if (k) S.keys[k] = false; }
  document.addEventListener('keydown', onKD); document.addEventListener('keyup', onKU);
  window.addEventListener('blur', function(){ S.keys = {}; });
  ov.querySelector('#v3m').addEventListener('change', function(){ setMode(this.value); });
  ov.querySelector('#v3z').addEventListener('input', function(){ var o = S.ex; S.ex = +this.value; if (S.mode === 'fly') S.pos[2] *= S.ex/o; });
  ov.querySelector('#v3v').addEventListener('input', function(){ S.spd = +this.value; });
  ov.querySelector('#v3r').addEventListener('change', function(){ S.auto = this.checked; });
  ov.querySelector('#v3t').addEventListener('click', function(){ setMode('orbit'); S.pit = -89; S.yaw = 0; S.dist = 950; S.tgt = [0, 0, 0]; S.auto = false; ov.querySelector('#v3r').checked = false; });
  ov.querySelector('#v3s').addEventListener('click', function(){ setMode('orbit'); S.pit = -12; S.dist = 1100; S.tgt = [0, 0, 0]; S.auto = false; ov.querySelector('#v3r').checked = false; });
  ov.querySelector('#v3b').addEventListener('click', function(){ var p = LL(19.2556, 47.4369); setMode('fly'); S.pos = [p[0]+14, p[1]-34, 1.6*S.ex]; S.yaw = -20; S.pit = -6; });
  var onR = function(){ size(); }; window.addEventListener('resize', onR);
  function close(){ cancelAnimationFrame(raf); window.removeEventListener('resize', onR); document.removeEventListener('keydown', onKD); document.removeEventListener('keyup', onKU); try { gl.getExtension('WEBGL_lose_context').loseContext(); } catch (er) {} ov.remove(); }
  ov.querySelector('#v3x').addEventListener('click', close);
  raf = requestAnimationFrame(frame);
}

