function open3D(){
  var CAP = 20000, ov = document.createElement('div');
  ov.style.cssText = 'position:fixed;inset:0;z-index:9999;background:radial-gradient(ellipse at 50% 30%,#16324f,#07111c);font:13px system-ui,sans-serif;color:#dfe9f3';
  ov.innerHTML = '<canvas id="v3g" style="position:absolute;inset:0;width:100%;height:100%;cursor:grab;touch-action:none"></canvas><canvas id="v3o" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none"></canvas>'
   + '<div style="position:absolute;left:16px;top:12px;max-width:62%"><b style="font-size:18px">3D légtérnézet – Budapest FIR és szomszédok</b><br><span id="v3help" style="opacity:.78"></span></div>'
   + '<div id="v3h" style="position:absolute;right:16px;top:52px;text-align:right;background:rgba(5,15,25,.7);padding:6px 10px;border-radius:8px;font-variant-numeric:tabular-nums"></div>'
   + '<div id="v3c" style="position:absolute;left:16px;bottom:14px;right:16px;display:flex;gap:10px 14px;align-items:center;flex-wrap:wrap;background:rgba(5,15,25,.75);padding:8px 12px;border-radius:8px">'
   + '<label>Mód <select id="v3m"><option value="orbit">Körbenézés (orbit)</option><option value="fly">Szabad repülés (WASD)</option></select></label>'
   + '<label>Magasság ×<input id="v3z" type="range" min="1" max="30" step="1" value="8"></label>'
   + '<label>Sebesség<input id="v3v" type="range" min="-1" max="3" step="0.05" value="1.5"></label>'
   + '<label><input id="v3l" type="checkbox" checked> Feliratok</label><label><input id="v3w" type="checkbox" checked> Vizek</label><label><input id="v3a" type="checkbox" checked> Repterek, futópályák</label><label><input id="v3tx" type="checkbox" checked> Domborzat (árnyékolt)</label><label><input id="v3r" type="checkbox"> Forgás</label>'
   + '<button id="v3t">Felülnézet</button><button id="v3s">Oldalnézet</button><button id="v3b">Repülés Budapest fölött</button></div>'
   + '<button id="v3x" style="position:absolute;right:16px;top:12px;font-size:15px;padding:6px 14px">✕ Bezár</button>';
  document.body.appendChild(ov);
  var cv = ov.querySelector('#v3g'), oc = ov.querySelector('#v3o'), g = oc.getContext('2d');
  var gl = cv.getContext('webgl2', { antialias:true });
  if (!gl) { ov.querySelector('#v3help').textContent = 'A böngésző nem támogatja a WebGL2-t, a 3D nézet nem érhető el.'; ov.querySelector('#v3x').addEventListener('click', function(){ ov.remove(); }); return; }
  var KX = D.KX;
  function W3(x, y){ return [(x/KX - 19.5)*75.6, (y - 47.2)*111.2]; }
  function LL(lon, lat){ return [(lon - 19.5)*75.6, (lat - 47.2)*111.2]; }
  var FT = 0.0003048;
