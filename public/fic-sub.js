/* FIC aloldalak: járatszalag-fejléc, beágyazott nézetben a „← Térkép” link elrejtése */
(function(){
  var P = { repterek:['AD','Repterek'], frekvenciak:['FRQ','Frekvenciák'], lajstrom:['REG','Lajstrom'], tipusok:['TYP','Típusok'] };
  var k = (location.pathname.split('/').pop() || '').replace(/\.html$/, ''), cfg = P[k], d = document.documentElement;
  function go(){
    var h1 = document.querySelector('header h1'); if (!h1) return;
    var t = h1.firstChild; if (t && t.nodeType === 3) t.nodeValue = t.nodeValue.replace(/^[\s☀-➿️‍]+|^(?:\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|\uD83E[\uDD00-\uDFFF]|️|\s)+/g, '');
    if (cfg && !h1.querySelector('.cd')) { var c = document.createElement('span'); c.className = 'cd'; c.textContent = cfg[0]; h1.insertBefore(c, h1.firstChild); }
    d.classList.add('fsub');
    var hd = document.querySelector('header'); function hh(){ if (hd) d.style.setProperty('--hh', (getComputedStyle(hd).position === 'sticky' ? hd.offsetHeight : 0)+'px'); }
    hh(); if (window.ResizeObserver && hd) new ResizeObserver(hh).observe(hd); window.addEventListener('resize', hh);
    var emb = false; try { emb = window.top !== window; } catch(e) { emb = true; }
    if (emb) { d.classList.add('emb'); /* érintőképernyőn ne nyíljon ki magától a billentyűzet */ if (window.matchMedia && matchMedia('(pointer: coarse)').matches && document.activeElement && document.activeElement.blur) document.activeElement.blur(); [].forEach.call(document.querySelectorAll('a[href="./"], #bk'), function(a){ a.style.display = 'none'; }); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
