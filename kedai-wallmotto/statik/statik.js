(function(){var d=document,x;
function dlg(t){if(!x){x=d.createElement('dialog');x.className='statik-dlg';x.innerHTML='<p class="statik-dlg__t"></p><p>Ini versi statik untuk pratonton pantas. Di laman sebenar butang ini berfungsi.</p><p class="statik-dlg__a"><a href="cart.html">Gambar troli</a><a href="checkout.html">Gambar checkout</a></p><button type="button">Tutup</button>';d.body.appendChild(x);x.querySelector('button').addEventListener('click',function(){x.close()});x.addEventListener('click',function(e){if(e.target===x)x.close()});}
x.querySelector('.statik-dlg__t').textContent=t;if(x.showModal){x.showModal()}else{x.setAttribute('open','')}}
var TROLI='Add to cart tidak berfungsi dalam versi statik ini.';
d.addEventListener('submit',function(e){var f=e.target,b=f.querySelector('[data-f11-submit]');if(b&&b.classList.contains('is-wait'))return;e.preventDefault();e.stopImmediatePropagation();dlg(b?TROLI:'Carian tidak berfungsi dalam versi statik ini.')},true);
d.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-f11-st-btn],[data-f11-add],a[href^="#statik-off"]');if(!t)return;
if(t.hasAttribute('data-f11-st-btn')&&t.classList.contains('is-wait'))return;e.preventDefault();e.stopImmediatePropagation();
dlg(t.tagName==='A'?'Pautan ini hanya berfungsi di laman sebenar.':TROLI)},true);
d.addEventListener('change',function(e){var s=e.target;if(!(s.matches&&s.matches('[data-f11-autosubmit]')))return;e.stopImmediatePropagation();
var m={'date':'shop-new.html','menu_order':'shop.html','':'shop.html'};if(s.name==='orderby'&&m[s.value]!==undefined){location.href=m[s.value];return}dlg('Susunan dan penapis tidak berfungsi dalam versi statik ini.')},true);
})();
