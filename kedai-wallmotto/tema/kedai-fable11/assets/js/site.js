/* Fable 11: laci menu telefon, butang carian, kiraan troli dan laci "Added to your cart". Tiada pustaka. */
(function () {
	'use strict';
	var d = document, cfg = window.f11cfg || {}, F = window.f11 = window.f11 || {};
	var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	var qa = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };

	/* v0.11.56: negara pelawat, supaya halaman produk, troli dan checkout papar ukuran cm, kos pos dan tarikh sampai ikut negara.
	   Halaman dicache, jadi negara dibaca di pelayar: 1) ?f11cc=XX (pratonton pemilik, untuk paparan itu sahaja);
	   2) negara yang pembeli pilih sendiri di troli atau checkout (localStorage f11cc, ditulis hanya bila pembeli menukarnya);
	   3) Cloudflare /cdn-cgi/trace (baris loc=XX; dijawab di pinggir rangkaian, tidak sampai ke pelayan kedai).
	   Tidak dapat dibaca = '' dan paparan kekal seperti dahulu (AS). */
	var ccV = null, ccQ = [], ccBusy = false;
	function ccOk(v) { return typeof v === 'string' && /^[A-Z]{2}$/.test(v) && v !== 'XX' && v !== 'T1' ? v : ''; }
	F.setCountry = function (cc) {
		cc = ccOk(cc);
		if (!cc) { return; }
		ccV = cc;
		try { localStorage.setItem('f11cc', cc); } catch (e) {}
	};
	F.country = function (cb) {
		if (ccV !== null) { cb(ccV); return; }
		ccQ.push(cb);
		if (ccBusy) { return; }
		ccBusy = true;
		var done = function (v) { ccV = ccOk(v); ccQ.splice(0).forEach(function (f) { f(ccV); }); };
		var m = /[?&]f11cc=([A-Za-z]{2})(?:&|$)/.exec(location.search), v = m ? ccOk(m[1].toUpperCase()) : '';
		if (!v) { try { v = ccOk(localStorage.getItem('f11cc') || ''); } catch (e) { v = ''; } }
		if (v || !window.fetch) { done(v); return; }
		fetch('/cdn-cgi/trace', { cache: 'no-store', credentials: 'omit' }).then(function (r) { return r.ok ? r.text() : ''; }).then(function (t) {
			var k = /^loc=([A-Z]{2})\s*$/m.exec(t || '');
			done(k ? k[1] : '');
		}).catch(function () { done(''); });
	};
	/* Nama negara dalam ayat Inggeris ("Germany", "the UK"). Pelayar tanpa Intl.DisplayNames: '' dan pemanggil menulis "your country". */
	F.cname = function (cc) {
		var n = { US: 'US', GB: 'UK', CD: 'DR Congo', CG: 'Congo' }[cc] || '';
		if (!n) { try { n = new Intl.DisplayNames(['en'], { type: 'region', style: 'short' }).of(cc) || ''; } catch (e) { n = ''; } }
		if (!n || n === cc || /^Unknown/.test(n)) { return ''; }
		return (/^(United |U[KS]$|UAE$|Netherlands$|Philippines$|Bahamas$|Maldives$|Seychelles$|Gambia$|Comoros$)|(Islands|Republic|Emirates|Territories)$/.test(n) ? 'the ' : '') + n;
	};

	/* Laci umum: buka, tutup, Esc, pulangkan fokus. */
	function Sheet(el, opener) {
		var last = null, off = [];
		/* v0.11.63 (Audit Web 7): selagi laci terbuka, halaman di belakangnya "inert", supaya Tab dan pembaca skrin kekal dalam laci. Kotak kuki dikecualikan. */
		function free() { off.forEach(function (n) { n.inert = false; }); off = []; }
		function hold() {
			free();
			for (var n = el; n && n.parentElement && n !== d.body; n = n.parentElement) {
				Array.prototype.forEach.call(n.parentElement.children, function (s) {
					if (s !== n && !s.inert && s.id !== 'f11-ck' && !/^(SCRIPT|STYLE|LINK|TEMPLATE)$/.test(s.tagName)) { s.inert = true; off.push(s); }
				});
			}
		}
		function close() {
			free();
			el.classList.remove('is-on');
			if (opener) { opener.setAttribute('aria-expanded', 'false'); }
			d.documentElement.style.overflow = '';
			setTimeout(function () { el.hidden = true; }, reduce ? 0 : 230);
			if (last && last.focus) { last.focus(); }
		}
		function open() {
			last = d.activeElement;
			el.hidden = false;
			requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add('is-on'); }); });
			if (opener) { opener.setAttribute('aria-expanded', 'true'); }
			d.documentElement.style.overflow = 'hidden';
			var c = el.querySelector('[data-f11-close]');
			if (c) { c.focus(); }
			hold();
		}
		el.addEventListener('click', function (e) { if (e.target.closest('[data-f11-close]')) { close(); } });
		d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !el.hidden) { close(); } });
		return { open: open, close: close };
	}

	/* Setiap butang [data-f11-open="id"] membuka lacinya sendiri (menu telefon, penapis senarai). */
	qa('[data-f11-open]').forEach(function (op) {
		var target = d.getElementById(op.getAttribute('data-f11-open'));
		if (target) { op.addEventListener('click', Sheet(target, op).open); }
	});

	/* Susun senarai: hantar borang sebaik pilihan ditukar. */
	d.addEventListener('change', function (e) {
		if (e.target.matches && e.target.matches('[data-f11-autosubmit]') && e.target.form) { e.target.form.submit(); }
	});

	/* Penapis senarai tanpa muat semula (Test Drive 13 Dis, dapatan 7): setiap pilihan masih pautan biasa (tanpa JS ia
	   memuat halaman), tetapi di sini halaman yang sama diambil di latar dan hanya senarai + pilihan diganti, jadi panel
	   kekal terbuka dan butang "Show N designs" menutupnya bila pembeli selesai memilih. */
	(function () {
		var box = d.getElementById('f11-filter'), seq = 0;
		if (!box || !window.fetch || !window.DOMParser || !window.history || !history.replaceState) { return; }
		var SWAP = ['.f11-crumb', '.f11-page-h', '.f11-pills', '.f11-sort', '.f11-list__main'];
		function label(doc) {
			var b = box.querySelector('[data-f11-fshow]'), sh = doc.querySelector('[data-f11-shown]');
			if (!b) { return; }
			var m = sh && /of (\d+) design/.exec(sh.textContent), n = m ? +m[1] : doc.querySelectorAll('[data-f11-grid] .f11-card').length;
			b.textContent = n ? 'Show ' + n + (n === 1 ? ' design' : ' designs') : 'No designs match';
		}
		function go(url) {
			var my = ++seq, body = box.querySelector('.f11-filter__body');
			box.classList.add('is-busy'); body.setAttribute('aria-busy', 'true');
			fetch(url, { credentials: 'same-origin' }).then(function (r) { if (!r.ok) { throw new Error('http'); } return r.text(); }).then(function (html) {
				if (my !== seq) { return; }
				var doc = new DOMParser().parseFromString(html, 'text/html'), nb = doc.querySelector('#f11-filter .f11-filter__body');
				if (!nb || !doc.querySelector('.f11-list__main')) { throw new Error('shape'); }
				var top = body.scrollTop;
				body.innerHTML = nb.innerHTML; body.scrollTop = top;
				SWAP.forEach(function (sel) {
					var o = d.querySelector(sel), n = doc.querySelector(sel);
					if (o && n) { o.replaceWith(d.importNode(n, true)); }
				});
				label(doc);
				d.title = doc.title;
				history.replaceState(null, '', url);
				box.classList.remove('is-busy'); body.removeAttribute('aria-busy');
			}).catch(function () { if (my === seq) { location.href = url; } });
		}
		box.addEventListener('click', function (e) {
			var a = e.target.closest('a.f11-fopt, a.f11-filter__clear');
			if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button || (a.getAttribute('href') || '#').charAt(0) === '#') { return; }
			e.preventDefault();
			if (a.classList.contains('f11-fopt')) { /* tanda serta-merta; jawapan pelayan mengesahkannya */
				if (a.querySelector('.f11-fopt__r')) {
					qa('a.f11-fopt', a.parentNode).forEach(function (x) { if (x.querySelector('.f11-fopt__r')) { x.classList.toggle('is-on', x === a); } });
				} else { a.classList.toggle('is-on'); }
			}
			go(a.href);
		});
		label(d);
	})();

	/* Tab laman utama (Our picks / New). */
	var tabs = qa('[data-f11-tab]');
	function pick(t) {
		tabs.forEach(function (x) {
			var on = x === t, panel = d.getElementById(x.getAttribute('aria-controls'));
			x.classList.toggle('is-on', on); x.setAttribute('aria-selected', on ? 'true' : 'false'); x.tabIndex = on ? 0 : -1;
			if (panel) { panel.hidden = !on; }
		});
	}
	tabs.forEach(function (t, i) {
		t.addEventListener('click', function () { pick(t); });
		t.addEventListener('keydown', function (e) {
			if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') { return; }
			var n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
			pick(n); n.focus();
		});
	});

	/* "Load more designs": ambil halaman seterusnya dan sambung grid; jika gagal, pautan biasa tetap berfungsi. */
	d.addEventListener('click', function (e) {
		var a = e.target.closest && e.target.closest('[data-f11-more-link]'), grid = d.querySelector('[data-f11-grid]');
		if (!a || !grid || !window.fetch || !window.DOMParser) { return; }
		e.preventDefault();
		if (a.classList.contains('is-busy')) { return; }
		a.classList.add('is-busy');
		fetch(a.href, { credentials: 'same-origin' }).then(function (r) { if (!r.ok) { throw new Error('http'); } return r.text(); }).then(function (html) {
			var doc = new DOMParser().parseFromString(html, 'text/html'), g = doc.querySelector('[data-f11-grid]');
			if (!g) { throw new Error('grid'); }
			var first = null;
			Array.prototype.slice.call(g.children).forEach(function (c) { var n = d.importNode(c, true); grid.appendChild(n); first = first || n; });
			var sh = doc.querySelector('[data-f11-shown]'), cur = d.querySelector('[data-f11-shown]'), nx = doc.querySelector('[data-f11-more-link]');
			if (sh && cur) { cur.textContent = sh.textContent; }
			if (nx) { a.href = nx.href; a.classList.remove('is-busy'); } else { a.remove(); }
			var link = first && first.querySelector('a');
			if (link) { link.focus({ preventScroll: true }); }
		}).catch(function () { window.location.href = a.href; });
	});

	var st = d.querySelector('[data-f11-search]'), head = d.getElementById('masthead');
	if (st && head) {
		st.addEventListener('click', function () {
			var on = head.classList.toggle('is-search');
			st.setAttribute('aria-expanded', on ? 'true' : 'false');
			if (on) { var i = d.getElementById('f11-s'); if (i) { i.focus(); } }
		});
	}

	/* Kiraan troli: hanya diminta jika kuki WooCommerce menunjukkan troli berisi. */
	F.setCount = function (n) {
		qa('[data-f11-count]').forEach(function (e) { e.textContent = n; });
		qa('[data-f11-cart]').forEach(function (e) { e.classList.toggle('has-items', n > 0); });
	};
	if (cfg.api && /(^|;\s*)woocommerce_items_in_cart=/.test(d.cookie) && !d.querySelector('.wp-block-woocommerce-cart, .wp-block-woocommerce-checkout')) {
		fetch(cfg.api + 'cart', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
			.then(function (r) { return r.json(); }).then(function (c) { F.setCount(c.items_count || 0); }).catch(function () {});
	}

	/* Laci troli selepas "Add to cart": dibina hanya bila diperlukan, daripada respons Store API. */
	var sheetEl = null, sheet = null;
	function money(v, t) { var m = t.currency_minor_unit || 0; return (t.currency_prefix || '$') + (parseInt(v, 10) / Math.pow(10, m)).toFixed(m) + (t.currency_suffix || ''); }
	function el(tag, cls, text) { var e = d.createElement(tag); if (cls) { e.className = cls; } if (text != null) { e.textContent = text; } return e; }
	function decode(s) { var t = d.createElement('textarea'); t.innerHTML = s || ''; return t.value; }
	F.showCart = function (cart) {
		if (!cart || !cart.items) { return; }
		F.setCount(cart.items_count || 0);
		if (!sheetEl) {
			sheetEl = el('div', 'f11-cs'); sheetEl.hidden = true;
			sheetEl.innerHTML = '<div class="f11-cs__panel" role="dialog" aria-modal="true" aria-labelledby="f11-cs-h"><div class="f11-cs__head"><h2 id="f11-cs-h">Added to your cart</h2><button type="button" class="f11-ib" aria-label="Close" data-f11-close><svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div><div class="f11-cs__body"></div><div class="f11-cs__foot"></div></div><div class="f11-cs__scrim" data-f11-close></div>';
			d.body.appendChild(sheetEl);
			sheet = Sheet(sheetEl, null);
		}
		var body = sheetEl.querySelector('.f11-cs__body'), foot = sheetEl.querySelector('.f11-cs__foot');
		body.textContent = ''; foot.textContent = '';
		cart.items.forEach(function (it) {
			var row = el('div', 'f11-cs__item');
			if (it.images && it.images[0]) { var im = el('img'); im.src = it.images[0].thumbnail || it.images[0].src; im.alt = ''; im.width = 56; im.height = 70; row.appendChild(im); }
			var tx = el('div', 'f11-cs__tx');
			tx.appendChild(el('div', 'f11-cs__n', decode(it.name)));
			var vt = (it.variation || []).map(function (v) { return decode(v.value); }).join(', ');
			/* v0.11.58: pembeli yang memilih unit cm di halaman produk (sessionStorage f11unit) nampak cm di laci juga: "18×24 in (46×61 cm)". */
			try { if (window.sessionStorage.getItem('f11unit') === 'cm') { vt = vt.replace(/(\d+)×(\d+) in\b/, function (m, a, b) { return m + ' (' + Math.round(a * 2.54) + '×' + Math.round(b * 2.54) + ' cm)'; }); } } catch (e) {}
			tx.appendChild(el('div', 'f11-cs__v', vt + (it.quantity > 1 ? ' × ' + it.quantity : '')));
			(it.item_data || []).forEach(function (x) { if (x.value) { tx.appendChild(el('div', 'f11-cs__v f11-cs__nf', decode(x.value))); } });
			row.appendChild(tx);
			row.appendChild(el('div', 'f11-cs__p', money(it.totals.line_subtotal, it.totals)));
			body.appendChild(row);
		});
		var sub = el('div', 'f11-cs__sub'); sub.appendChild(el('span', '', 'Subtotal')); sub.appendChild(el('span', '', money(cart.totals.total_items, cart.totals)));
		foot.appendChild(sub);
		if (cart.needs_shipping === false) {
			if (cfg.extraNote) { foot.appendChild(el('p', 'f11-cs__note f11-cs__note--extra', cfg.extraNote)); }
			foot.appendChild(el('p', 'f11-cs__note', 'Digital file: nothing is shipped. Your files are ready right after payment.'));
		}
		else if (cfg.shipNote) {
			/* v0.11.56: pelawat luar AS yang negaranya sudah diketahui membaca kos pos ke negaranya sendiri, bukan ayat umum yang bermula dengan AS. */
			var note = cfg.shipNote, zk = ccV && ccV !== 'US' && (cfg.noship || []).indexOf(ccV) < 0 ? ((cfg.vat || []).indexOf(ccV) >= 0 ? 'eu' : 'intl') : '', zr = zk && cfg.shipZ ? cfg.shipZ[zk] : null, usd = function (n) { return '$' + Number(n).toFixed(2); };
			if (zr) { note = 'Shipping to ' + (F.cname(ccV) || 'your country') + ' is ' + usd(zr[0]) + (zk === 'eu' ? ' with VAT' : '') + ' for the first print' + (zr[1] > zr[0] ? ' (' + usd(zr[1]) + ' for a 24×36)' : '') + ' and from ' + usd(zr[2]) + ' for each extra print. Your cart shows the exact amount.'; }
			foot.appendChild(el('p', 'f11-cs__note', note));
		}
		var a = el('a', 'f11-btn f11-btn--buy f11-btn--full', 'Checkout'); a.href = cfg.checkout; foot.appendChild(a);
		var b = el('a', 'f11-btn f11-btn--ghost f11-btn--full', 'View cart'); b.href = cfg.cart; foot.appendChild(b);
		sheet.open();
	};

	// Gambar muncul perlahan bila siap dimuat (tiada lompatan: ruang sudah ditempah oleh aspect-ratio).
	if (!reduce) {
		Array.prototype.forEach.call(document.querySelectorAll('.f11-card__img:not(.f11-card__img--room), .f11-gal__img, .f11-hero__img img'), function (im) {
			if (im.complete && im.naturalWidth) { return; }
			im.classList.add('f11-img-in');
			var on = function () { im.classList.add('is-in'); };
			im.addEventListener('load', on, { once: true });
			im.addEventListener('error', on, { once: true });
		});
	}
})();
/* Tetapan kuki: pilihan disimpan dalam pelayar; alat ukuran hanya boleh dimuat bila window.f11consent() === 'yes'.
   Isyarat Global Privacy Control dikira sebagai "tidak". Alat ukuran ditahan oleh inc/privasi.php dan dimuat di bawah. */
(function () {
	'use strict';
	var d = document, KEY = 'f11consent', box = d.getElementById('f11-ck');
	// Peranti pasukan (v0.11.44): buka laman dengan ?team=1 sekali pada setiap peranti sendiri, lawatannya tidak dikira oleh GA4 / Clarity. ?team=0 = kira semula.
	// Admin yang sedang log masuk juga tidak dikira.
	var team = false, ask = /[?&]team=([01])(?:&|$)/.exec(location.search);
	try {
		if (ask) { if (ask[1] === '1') { localStorage.setItem('f11team', '1'); } else { localStorage.removeItem('f11team'); } }
		team = localStorage.getItem('f11team') === '1';
	} catch (e) {}
	if (ask) {
		var note = d.createElement('p');
		note.setAttribute('role', 'status');
		note.style.cssText = 'position:fixed;left:16px;right:16px;top:16px;z-index:99999;margin:0;padding:14px 16px;background:#111;color:#fff;font-size:16px;line-height:1.4;text-align:center';
		note.textContent = team ? 'Team device: visits from this browser are not counted.' : 'Visits from this browser are counted again.';
		d.body.appendChild(note);
		setTimeout(function () { note.remove(); }, 8000);
	}
	team = team || !!d.getElementById('wpadminbar');
	function get() {
		if (team || navigator.globalPrivacyControl) { return 'no'; }
		try { return localStorage.getItem(KEY) || ''; } catch (e) { return ''; }
	}
	window.f11consent = get;
	// Alat ukuran (v0.11.6): dimuat hanya selepas "Allow measurement". Tema menahan gtag.js dan Clarity (inc/privasi.php).
	var loaded = false;
	// Atribusi pesanan WooCommerce (kuki sbjs_*): tema hidupkan hanya selepas setuju (v0.11.15, inc/privasi.php).
	function attrib(on) {
		var run = function () { var a = window.wc_order_attribution; if (a && a.setOrderTracking) { try { a.setOrderTracking(on); } catch (e) {} } };
		if (d.readyState === 'loading') { d.addEventListener('DOMContentLoaded', run); } else { run(); }
	}
	function measure(on) {
		var w = window;
		attrib(on);
		if (!on) {
			if (w.gtag) { w.gtag('consent', 'update', { analytics_storage: 'denied' }); }
			if (w.clarity) { w.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'denied' }); }
			return;
		}
		if (loaded) { return; }
		loaded = true;
		var g = d.querySelector('script[data-f11-consent-src]'), m = d.querySelector('meta[name="f11-clarity"]');
		if (g) {
			if (w.gtag) { w.gtag('consent', 'update', { analytics_storage: 'granted' }); }
			var s = d.createElement('script'); s.async = true; s.src = g.getAttribute('data-f11-consent-src'); d.head.appendChild(s);
		}
		if (m && m.content) {
			w.clarity = w.clarity || function () { (w.clarity.q = w.clarity.q || []).push(arguments); };
			var c = d.createElement('script'); c.async = true; c.src = 'https://www.clarity.ms/tag/' + encodeURIComponent(m.content) + '?ref=wordpress'; d.head.appendChild(c);
			w.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
		}
	}
	if (get() === 'yes') { measure(true); }
	d.addEventListener('f11:consent', function (e) { measure(e.detail === 'yes'); });
	if (!box) { return; }
	var state = box.querySelector('[data-f11-ck-state]'), opener = null;
	function paint() {
		var v = get();
		state.textContent = navigator.globalPrivacyControl ? 'Your browser sends a Global Privacy Control signal, so measurement stays off.' : (v === 'yes' ? 'Current choice: measurement allowed.' : (v === 'no' ? 'Current choice: measurement off.' : 'Current choice: measurement off until you allow it.'));
	}
	function close() { box.hidden = true; if (opener) { opener.focus(); } }
	d.addEventListener('click', function (e) {
		var o = e.target.closest('[data-f11-cookie]'), b = e.target.closest('[data-f11-ck]');
		if (o) { opener = o; paint(); box.classList.remove('f11-ck--first'); box.hidden = false; box.querySelector('button').focus(); return; }
		if (b) {
			try { localStorage.setItem(KEY, b.getAttribute('data-f11-ck')); } catch (er) {}
			d.dispatchEvent(new CustomEvent('f11:consent', { detail: get() }));
			close();
		}
	});
	d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !box.hidden) { close(); } });
	// Lawatan pertama (tiada pilihan, tiada GPC): kotak dibuka tanpa curi fokus, hanya selepas pelawat mula menatal (v0.11.33, supaya butang pilihan tidak tertutup).
	if (!get() && !navigator.globalPrivacyControl) {
		var first = function () {
			if (window.pageYOffset < 40) { return; }
			window.removeEventListener('scroll', first);
			if (!get() && box.hidden) { paint(); box.classList.add('f11-ck--first'); box.hidden = false; }
		};
		window.addEventListener('scroll', first, { passive: true }); first();
	}
})();

/* v0.11.12 (Audit Web 3): pautan ke soalan FAQ (#change, #paper) membuka jawapan, bukan soalan tertutup. */
(function () {
	'use strict';
	function openHash() {
		var id = location.hash.slice(1), el = id && document.getElementById(id);
		if (el && el.tagName === 'DETAILS') { el.open = true; el.scrollIntoView({ block: 'start' }); }
	}
	window.addEventListener('hashchange', openHash);
	if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', openHash); } else { openHash(); }
})();

/* v0.11.21 (Audit GUI 1, G8): kepala ringkas melekat. Baris atas (logo, carian, troli) jadi position:fixed selepas kepala asal
   keluar skrin; ia muncul bila pembeli skrol ke atas dan hilang bila skrol ke bawah. Tinggi asal diganti padding supaya halaman tidak melompat. */
(function () {
	'use strict';
	var d = document, head = d.getElementById('masthead'), top = head && head.querySelector('.f11-head__top');
	if (!top || head.classList.contains('is-simple')) { return; }
	var lastY = window.pageYOffset, stuck = false, shown = false, tick = false;
	function set(s, v) {
		if (s !== stuck) {
			if (s) { head.style.setProperty('--f11-hh', top.offsetHeight + 'px'); }
			head.classList.toggle('is-stuck', s);
			if (!s) { head.classList.remove('is-hide'); }
			stuck = s;
		}
		if (v !== shown) {
			head.classList.toggle('is-show', v);
			head.classList.toggle('is-hide', stuck && !v);
			d.documentElement.classList.toggle('f11-hs', v); /* panel sisi melekat turun di bawah kepala (f11-pages.css) */
			shown = v;
		}
	}
	function run() {
		tick = false;
		var y = window.pageYOffset, dy = y - lastY, max = d.documentElement.scrollHeight - window.innerHeight;
		if (y <= head.offsetTop) { lastY = y; set(false, false); return; }
		if (!stuck) { lastY = y; if (y > head.offsetTop + head.offsetHeight) { set(true, false); } return; }
		if (Math.abs(dy) < 6 || y > max - 2) { return; }
		lastY = y;
		if (dy < 0) { set(true, true); } else if (d.activeElement !== d.getElementById('f11-s')) { set(true, false); }
	}
	window.addEventListener('scroll', function () { if (!tick) { tick = true; window.requestAnimationFrame(run); } }, { passive: true });
	/* Papan kekunci: fokus masuk ke baris yang tersorok = papar. */
	head.addEventListener('focusin', function (e) { if (stuck && top.contains(e.target)) { set(true, true); } });
	run();
})();

/* v0.11.22 (Audit GUI 1, G10): cadangan semasa menaip dalam kotak carian. Sumber: Store API WooCommerce (awam), 5 poster.
   Papan kekunci: anak panah atas/bawah pilih, Enter buka, Esc tutup. Tanpa JS atau tanpa rangkaian, borang carian biasa tetap jalan. */
(function () {
	'use strict';
	var d = document, cfg = window.f11cfg || {}, form = d.getElementById('f11-search'), inp = d.getElementById('f11-s');
	var host = form && form.parentNode;
	if (!form || !inp || !cfg.api || !window.fetch) { return; }
	var box = d.createElement('div'), cache = {}, timer = 0, seq = 0, act = -1, dec = d.createElement('textarea');
	box.className = 'f11-sug'; box.id = 'f11-sug'; box.setAttribute('role', 'listbox'); box.setAttribute('aria-label', 'Suggested posters'); box.hidden = true;
	host.appendChild(box);
	inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-autocomplete', 'list'); inp.setAttribute('aria-controls', 'f11-sug'); inp.setAttribute('aria-expanded', 'false');
	function txt(s) { dec.innerHTML = String(s || ''); return dec.value; }
	function place() { box.style.left = form.offsetLeft + 'px'; box.style.top = (form.offsetTop + form.offsetHeight) + 'px'; box.style.width = form.offsetWidth + 'px'; }
	function opts() { return Array.prototype.slice.call(box.querySelectorAll('a')); }
	function mark(i) {
		var o = opts(); act = o.length ? (i + o.length) % o.length : -1;
		o.forEach(function (a, k) { a.classList.toggle('is-on', k === act); a.setAttribute('aria-selected', k === act ? 'true' : 'false'); });
		if (act >= 0) { inp.setAttribute('aria-activedescendant', o[act].id); } else { inp.removeAttribute('aria-activedescendant'); }
	}
	function close() { box.hidden = true; act = -1; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); }
	function show(q, list) {
		box.textContent = '';
		list.forEach(function (p, i) {
			var a = d.createElement('a'), im = p.images && p.images[0];
			a.href = p.permalink; a.id = 'f11-sug-' + i; a.setAttribute('role', 'option');
			if (im && im.thumbnail) { var g = d.createElement('img'); g.src = im.thumbnail; g.alt = ''; g.width = 40; g.height = 50; g.loading = 'lazy'; a.appendChild(g); }
			var t = d.createElement('span'); t.textContent = txt(p.name); a.appendChild(t);
			box.appendChild(a);
		});
		if (list.length) {
			var all = d.createElement('a'); all.className = 'f11-sug__all'; all.id = 'f11-sug-all'; all.setAttribute('role', 'option');
			all.href = form.action + (form.action.indexOf('?') < 0 ? '?' : '&') + 's=' + encodeURIComponent(q) + '&post_type=product';
			all.textContent = 'See all results for \u201c' + q + '\u201d'; box.appendChild(all);
		} else {
			var n = d.createElement('p'); n.className = 'f11-sug__none'; n.textContent = 'No posters match \u201c' + q + '\u201d. Try one word, such as gym or courage.'; box.appendChild(n);
		}
		place(); box.hidden = false; act = -1; inp.setAttribute('aria-expanded', 'true');
	}
	/* v0.11.61: kata yang baru separuh ditaip (bawah 4 huruf) dan tiada padanan = tutup, bukan "No posters match". */
	function done(q) { if (cache[q].length || q.length > 3) { show(q, cache[q]); } else { close(); } }
	function ask() {
		var q = inp.value.trim(), my = ++seq;
		if (q.length < 2) { close(); return; }
		if (cache[q]) { done(q); return; }
		fetch(cfg.api + 'products?per_page=5&search=' + encodeURIComponent(q), { credentials: 'omit' })
			.then(function (r) { return r.ok ? r.json() : []; })
			.then(function (list) { cache[q] = Array.isArray(list) ? list : []; if (my === seq && d.activeElement === inp) { done(q); } })
			.catch(function () { /* tiada rangkaian: borang carian biasa masih jalan */ });
	}
	inp.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(ask, 180); });
	inp.addEventListener('focus', function () { if (inp.value.trim().length >= 2) { ask(); } });
	inp.addEventListener('keydown', function (e) {
		if (e.key === 'Escape') { if (!box.hidden) { e.preventDefault(); close(); } return; }
		if (box.hidden) { return; }
		if (e.key === 'ArrowDown') { e.preventDefault(); mark(act + 1); }
		else if (e.key === 'ArrowUp') { e.preventDefault(); mark(act < 0 ? -1 : act - 1); }
		else if (e.key === 'Enter' && act >= 0) { e.preventDefault(); window.location.href = opts()[act].href; }
	});
	box.addEventListener('mousedown', function (e) { e.preventDefault(); }); /* fokus kekal di kotak carian supaya klik pada cadangan tidak terlepas */
	d.addEventListener('click', function (e) { if (!box.hidden && !box.contains(e.target) && e.target !== inp) { close(); } });
	inp.addEventListener('blur', function () { setTimeout(function () { if (!box.contains(d.activeElement)) { close(); } }, 150); });
	window.addEventListener('resize', function () { if (!box.hidden) { place(); } });
})();

/* v0.11.59: laman utama, jalur "Three prints ship for ..." ikut negara pelawat (kadar zon dari f11cfg.shipZ). AS atau tidak dapat dibaca = ayat asal. */
(function () {
	'use strict';
	var b = document.querySelector('[data-f11-band3]'), cfg = window.f11cfg || {}, F = window.f11 || {};
	if (!b || !F.country || !cfg.shipZ || !cfg.vat || !cfg.noship) { return; }
	F.country(function (cc) {
		if (!cc || cc === 'US' || cfg.noship.indexOf(cc) >= 0) { return; }
		var eu = cfg.vat.indexOf(cc) >= 0, z = cfg.shipZ[eu ? 'eu' : 'intl'], h = b.querySelector('h2'), p = b.querySelector('p');
		if (!z || !h || !p) { return; }
		var sum = z[0] + 2 * z[2], usd = function (n) { return '$' + n.toFixed(2); };
		h.textContent = 'Three prints ship for ' + usd(sum) + ' to ' + (F.cname(cc) || 'your country');
		p.textContent = 'That is ' + usd(sum / 3) + ' each, instead of ' + usd(z[0]) + ' for one' + (eu ? ', VAT included' : '') + '. Mix any designs and sizes up to 18\u00d724.';
	});
})();
