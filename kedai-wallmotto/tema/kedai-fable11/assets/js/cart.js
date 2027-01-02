/* Fable 11: troli dan checkout. Kiraan item ikut stor troli WooCommerce (wp.data); butang "Add" cadangan cetakan kedua. */
(function () {
	'use strict';
	/* v0.11.61: halaman bayar pesanan (inc/bayar.php). Fail digital ke EU, UK, Norway: butang bayar, termasuk butang PayPal, terkunci
	   sehingga kotak setuju ditanda, supaya pembeli tidak meluluskan bayaran di PayPal dan kemudian ditolak oleh pelayan. */
	var ok = document.getElementById('f11-digital-now'), btns = document.querySelector('[data-f11-pobtns]'), wait = document.querySelector('[data-f11-powait]');
	if (ok && btns && wait) {
		var lock = function () { btns.inert = !ok.checked; btns.classList.toggle('is-wait', !ok.checked); wait.hidden = ok.checked; wait.classList.remove('is-err'); };
		ok.addEventListener('change', lock);
		window.addEventListener('pageshow', lock); // Butang Back memulihkan keadaan kotak selepas skrip jalan.
		document.querySelector('[data-f11-pogo]').addEventListener('click', function () { if (!ok.checked) { wait.classList.add('is-err'); ok.focus(); } });
		lock();
	}
	/* v0.11.62: "Debit & Credit Cards" terpilih dahulu, tetapi skrip PayPal menyoroknya sehingga kad disahkan boleh dipakai pembeli ini.
	   Jika ia kekal tersorok (kad tidak layak, atau skrip PayPal disekat), pilih kaedah pertama yang kelihatan. */
	if (btns) {
		window.addEventListener('load', function () {
			setTimeout(function () {
				var all = [].slice.call(document.querySelectorAll('.f11-po input[name="payment_method"]')), seen = function (r) { return r.closest('li').offsetHeight > 0; };
				if (all.some(function (r) { return r.checked && seen(r); })) { return; }
				var first = all.filter(seen)[0];
				if (first) { first.click(); }
			}, 4000);
		});
	}
	var d = document, tries = 0;
	function paint(n) {
		if (window.f11 && window.f11.setCount) { window.f11.setCount(n); }
		var t = d.querySelector('[data-f11-cartn]');
		if (t) { t.textContent = n ? n + (n === 1 ? ' item' : ' items') : ''; }
		[].forEach.call(d.querySelectorAll('[data-f11-more]'), function (m) { m.hidden = n === 0; });
		/* v0.11.21 (G9): troli kosong = poster pilihan, tanpa pautan "Continue shopping" kedua. */
		var picks = d.querySelector('[data-f11-picks]'), end = d.querySelector('[data-f11-cartend]');
		if (picks) { picks.hidden = n > 0; }
		if (end) { end.hidden = n === 0; }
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
		var z = d.querySelectorAll('[data-f11-z]'), k = cc === 'US' ? 'data-us' : (cfg && cfg.vat && cfg.vat.indexOf(cc) >= 0 ? 'data-eu' : 'data-intl');
		for (var j = 0; j < z.length; j++) { var t = z[j].getAttribute(k) || (k === 'data-eu' ? z[j].getAttribute('data-intl') : null); if (t && z[j].textContent !== t) { z[j].textContent = t; } }
	}
	function boot() {
		var st = window.wp && window.wp.data && window.wp.data.select('wc/store/cart');
		if (!st) { if (tries++ < 40) { setTimeout(boot, 250); } return; }
		var last = -1, lastShip = null, lastCc = '', auto = '', tried = false;
		/* v0.11.56: pelawat baharu dari luar AS: negara pos dipilih awal ikut negara pelawat (window.f11.country), supaya troli dan
		   checkout memapar kos pos dan tarikh yang sama dengan halaman produk. Hanya bila troli ada cetakan, negara masih lalai (AS),
		   alamat belum diisi dan pembeli belum memilih negara sendiri. Pembeli boleh menukarnya bila-bila masa. */
		var fresh = function (c) { var a = (c && c.shippingAddress) || {}; return a.country === 'US' && !a.state && !a.address_1 && !a.city && !a.postcode; };
		var preselect = function (c) {
			if (tried || !c || !c.itemsCount || !c.needsShipping) { return; }
			tried = true;
			var F = window.f11, ds = window.wp.data.dispatch('wc/store/cart'), cfg = window.f11ship;
			if (!fresh(c) || !F || !F.country || !ds || !ds.updateCustomerData) { return; }
			F.country(function (cc) {
				if (!cc || cc === 'US' || !fresh(st.getCartData())) { return; }
				if (cfg && cfg.list && !cfg.list.some(function (x) { return x[0] === cc; })) { return; }
				auto = cc;
				var box = d.querySelector('.f11-shipto'), done = function () { if (box) { box.classList.remove('is-busy'); } };
				if (box) { box.classList.add('is-busy'); }
				ds.updateCustomerData({
					shipping_address: { country: cc, state: '', postcode: '', city: '' },
					billing_address: { country: cc, state: '', postcode: '', city: '' }
				}, false).then(done, function () { auto = ''; done(); });
			});
		};
		var read = function () {
			if (!st.hasFinishedResolution('getCartData')) { st.getCartData(); return; }
			var c = st.getCartData(), n = c ? c.itemsCount : 0;
			if (n !== last) { last = n; paint(n); }
			var ship = !!(c && c.needsShipping);
			if (n > 0 && ship !== lastShip) { lastShip = ship; assure(ship); }
			var cc = c && c.shippingAddress && c.shippingAddress.country;
			if (cc && cc !== lastCc) {
				/* Negara yang pembeli tukar sendiri (pilihan "Shipping to" atau borang alamat checkout) diingat untuk halaman produk. */
				if (lastCc && cc !== auto && window.f11 && window.f11.setCountry) { window.f11.setCountry(cc); }
				lastCc = cc; shipto(cc);
			}
			preselect(c);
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

/* Ketikan "Pay" yang hilang (Test Drive 13 Dis, dapatan 13). Bila kursor masih dalam kotak alamat, ketikan pada Pay
   mengeluarkan fokus dari kotak itu, WooCommerce mengira semula jumlah dan mematikan butang seketika, lalu klik itu
   jatuh pada bekas di belakang butang dan tiada apa berlaku. Di sini ketikan itu diingat: jika jari turun dan naik
   di atas butang tetapi tiada klik sampai kepadanya, butang ditekan sekali sebaik sahaja ia hidup semula. */
(function () {
	'use strict';
	var d = document, SEL = '.wc-block-components-checkout-place-order-button', arm = null, timer = 0;
	function btn() { return d.querySelector(SEL); }
	function inside(e, b) { var r = b.getBoundingClientRect(); return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom; }
	function busy() {
		try { var c = window.wp.data.select('wc/store/checkout'); return !!(c && c.isIdle && !c.isIdle()); } catch (x) { return false; }
	}
	function fire(tries) {
		var b = btn();
		if (!arm || !b) { arm = null; return; }
		if (b.disabled || b.getAttribute('aria-disabled') === 'true') {
			if (tries < 60) { timer = setTimeout(function () { fire(tries + 1); }, 100); } else { arm = null; }
			return;
		}
		arm = null;
		if (!busy()) { b.click(); }
	}
	d.addEventListener('pointerdown', function (e) {
		var b = btn(); clearTimeout(timer); arm = null;
		if (b && e.isPrimary !== false && inside(e, b) && !busy()) { arm = { x: e.clientX, y: e.clientY, t: Date.now(), up: false }; }
	}, true);
	d.addEventListener('pointerup', function (e) {
		var b = btn();
		if (!arm || !b) { return; }
		if (Date.now() - arm.t > 800 || Math.abs(e.clientX - arm.x) > 10 || Math.abs(e.clientY - arm.y) > 10) { arm = null; return; }
		arm.up = true;
		/* klik sebenar tiba dalam beberapa ms; jika ia sampai ke butang, pendengar klik di bawah membatalkan ini */
		timer = setTimeout(function () { fire(0); }, 350);
	}, true);
	d.addEventListener('pointercancel', function () { clearTimeout(timer); arm = null; }, true);
	d.addEventListener('click', function (e) {
		var b = e.target.closest && e.target.closest(SEL);
		if (b && !b.disabled) { clearTimeout(timer); arm = null; }
	}, true);
})();

/* v0.11.43: checkout Woo memapar "Please select a valid option" di bawah State sebaik halaman dibuka. Ralat itu disorok
   sehingga pembeli menyentuh medan State atau menekan Pay; pengesahan Woo sendiri tidak berubah. */
(function () {
	'use strict';
	var d = document, IDS = ['shipping_state', 'billing_state'], S = 'wc/store/validation', live = true, tries = 0, off = null;
	if (!d.body.classList.contains('woocommerce-checkout')) { return; }
	function stop() { live = false; if (off) { off(); off = null; } }
	function hide() {
		if (!live) { return; }
		var s = wp.data.select(S), a = wp.data.dispatch(S);
		IDS.forEach(function (id) {
			var e = s.getValidationError(id);
			if (e && !e.hidden) { a.hideValidationError(id); }
		});
	}
	(function start() {
		if (!live) { return; }
		if (window.wp && wp.data && wp.data.select(S) && wp.data.dispatch(S).hideValidationError) { off = wp.data.subscribe(hide); hide(); return; }
		if (++tries < 100) { setTimeout(start, 100); }
	})();
	function touch(e) {
		var t = e.target;
		if (t && t.closest && t.closest(e.type === 'focusin' ? '.wc-block-components-address-form__state' : '.wc-block-components-checkout-place-order-button')) { stop(); }
	}
	d.addEventListener('focusin', touch, true);
	d.addEventListener('click', touch, true);
	d.addEventListener('submit', stop, true);
})();
