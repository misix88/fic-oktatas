/* FIC aloldalak: járatszalag-fejléc, beágyazott nézetben a „← Térkép” link elrejtése */
(function(){
  var P = { repterek:['AD','Repterek'], frekvenciak:['FRQ','Frekvenciák'], lajstrom:['REG','Lajstrom'], tipusok:['TYP','Típusok'] };
  var k = (location.pathname.split('/').pop() || '').replace(/\.html$/, ''), cfg = P[k], d = document.documentElement;
  function go(){
    var h1 = document.querySelector('header h1'); if (!h1) return;
    var t = h1.firstChild; if (t && t.nodeType === 3) t.nodeValue = t.nodeValue.replace(/^[\s☀-➿️‍]+|^(?:\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|\uD83E[\uDD00-\uDFFF]|️|\s)+/g, '');
    if (cfg && !h1.querySelector('.cd')) { var c = document.createElement('span'); c.className = 'cd'; c.textContent = cfg[0]; h1.insertBefore(c, h1.firstChild); }
    d.classList.add('fsub');
    var emb = false; try { emb = window.top !== window; } catch(e) { emb = true; }
    if (emb) { d.classList.add('emb'); [].forEach.call(document.querySelectorAll('a[href="./"], #bk'), function(a){ a.style.display = 'none'; }); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
