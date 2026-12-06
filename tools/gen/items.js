  var items = [];
  D.as.forEach(function(a){ var gp = grp(a.name); if (!st.layers['as_'+gp] || st.asOff[a.name]) return;
    var segs = parseLimits(a.txt); if (!segs.length) return;
    var poly = a.poly, step = Math.max(1, Math.ceil(poly.length/600)), pp = [];
    for (var i = 0; i < poly.length; i += step) pp.push(poly[i]);
    var mx = 0, my = 0; pp.forEach(function(q){ mx += q[0]; my += q[1]; }); mx /= pp.length; my /= pp.length;
    segs.forEach(function(sg){ var hi = Math.min(sg.hi, CAP); if (hi <= sg.lo) return; items.push({ name:a.name.replace(/ (TMA|CTR|TIZ|MTMA).*$/, '$&'), col:a.col, p:pp, lo:sg.lo, hi:hi, cut:sg.hi > CAP, mx:mx, my:my }); }); });
  if (HS) HS.forEach(function(q){ if (!spOn(q)) return; var m = spM(q), st2 = Math.max(1, Math.ceil(m.length/600)), pp = []; for (var i = 0; i < m.length; i += st2) pp.push(m[i]); var cn = spCen(q), hi = Math.min(spLim(q), CAP); if (hi > 0) items.push({ name:q.id, col:SPST[q.t][3], p:pp, lo:0, hi:hi, cut:false, mx:cn[0], my:cn[1] }); });
