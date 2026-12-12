/* Fable 11: troli dan checkout. Kiraan item ikut stor troli WooCommerce (wp.data); butang "Add" cadangan cetakan kedua. */
(function () {
	'use strict';
	var d = document, tries = 0;
	function paint(n) {
		if (window.f11 && window.f11.setCount) { window.f11.setCount(n); }
		var t = d.querySelector('[data-f11-cartn]');
		if (t) { t.textContent = n ? n + (n === 1 ? ' item' : ' items') : ''; }
		var more = d.querySelector('[data-f11-more]');
		if (more) { more.hidden = n === 0; }
	}
	/* Baris jaminan: troli digital sahaja tidak dihantar, jadi papar ayat muat turun, bukan ayat ganti cetakan. */
	function assure(ship) {
		var a = d.querySelectorAll('[data-f11-as]');
		for (var i = 0; i < a.length; i++) { a[i].hidden = (a[i].getAttribute('data-f11-as') === 'ship') !== ship; }
	}
	/* Negara pos di troli: ikut stor (alamat boleh berubah di checkout), nota kastam hanya di luar AS. */
	function shipto(cc) {
		var s = d.querySelector('[data-f11-shipto]'), n = d.querySelector('[data-f11-shipto-note]'), cfg = window.f11ship;
		if (s && cfg && cfg.list && !s.getAttribute('data-ready')) {
			s.textContent = '';
			for (var i = 0; i < cfg.list.length; i++) {
				var o = d.createElement('option'); o.value = cfg.list[i][0]; o.textContent = cfg.list[i][1]; s.appendChild(o);
			}
			s.setAttribute('data-ready', '1');
		}
		if (s && s.value !== cc && s.querySelector('option[value="' + cc + '"]')) { s.value = cc; }
		if (n) { n.hidden = cc === 'US'; }
		var z = d.querySelectorAll('[data-f11-z]'), k = cc === 'US' ? 'data-us' : 'data-intl';
		for (var j = 0; j < z.length; j++) { var t = z[j].getAttribute(k); if (t && z[j].textContent !== t) { z[j].textContent = t; } }
	}
	function boot() {
		var st = window.wp && window.wp.data && window.wp.data.select('wc/store/cart');
		if (!st) { if (tries++ < 40) { setTimeout(boot, 250); } return; }
		var last = -1, lastShip = null, lastCc = '';
		var read = function () {
			if (!st.hasFinishedResolution('getCartData')) { st.getCartData(); return; }
			var c = st.getCartData(), n = c ? c.itemsCount : 0;
			if (n !== last) { last = n; paint(n); }
			var ship = !!(c && c.needsShipping);
			if (n > 0 && ship !== lastShip) { lastShip = ship; assure(ship); }
			var cc = c && c.shippingAddress && c.shippingAddress.country;
			if (cc && cc !== lastCc) { lastCc = cc; shipto(cc); }
		};
		window.wp.data.subscribe(read);
		read();
	}
	boot();
	d.addEventListener('click', function (e) {
		var b = e.target.closest('[data-f11-add]');
		if (!b || b.disabled) { return; }
		e.preventDefault();
		var ds = window.wp && window.wp.data && window.wp.data.dispatch('wc/store/cart');
		if (!ds) { return; }
		var old = b.textContent;
		b.disabled = true; b.classList.add('is-busy');
		ds.addItemToCart(+b.getAttribute('data-f11-add'), 1).then(function () {
			b.classList.remove('is-busy'); b.classList.add('is-done'); b.textContent = 'Added';
		}).catch(function () {
			b.classList.remove('is-busy'); b.disabled = false; b.textContent = old;
		});
	});
	d.addEventListener('change', function (e) {
		var s = e.target.closest && e.target.closest('[data-f11-shipto]');
		if (!s) { return; }
		var ds = window.wp && window.wp.data && window.wp.data.dispatch('wc/store/cart');
		if (!ds || !ds.updateCustomerData) { return; }
		var v = s.value, box = s.closest('.f11-shipto');
		shipto(v);
		if (box) { box.classList.add('is-busy'); }
		var done = function () { if (box) { box.classList.remove('is-busy'); } };
		ds.updateCustomerData({
			shipping_address: { country: v, state: '', postcode: '', city: '' },
			billing_address: { country: v, state: '', postcode: '', city: '' }
		}, false).then(done, done);
	});
})();
