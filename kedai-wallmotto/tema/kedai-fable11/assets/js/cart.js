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
	function boot() {
		var st = window.wp && window.wp.data && window.wp.data.select('wc/store/cart');
		if (!st) { if (tries++ < 40) { setTimeout(boot, 250); } return; }
		var last = -1, lastShip = null;
		var read = function () {
			if (!st.hasFinishedResolution('getCartData')) { st.getCartData(); return; }
			var c = st.getCartData(), n = c ? c.itemsCount : 0;
			if (n !== last) { last = n; paint(n); }
			var ship = !!(c && c.needsShipping);
			if (n > 0 && ship !== lastShip) { lastShip = ship; assure(ship); }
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
})();
