/* Fable 11: kotak beli (4 keadaan), galeri, bar beli melekat, tambah ke troli melalui Store API WooCommerce. Tiada pustaka. */
(function () {
	'use strict';
	var d = document, el = d.getElementById('f11-product-data'), form = d.querySelector('[data-f11-buy]');
	if (!el || !form) { return; }
	var D = JSON.parse(el.textContent);
	var q = function (s, r) { return (r || d).querySelector(s); };
	var qa = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };
	var money = function (n) { return '$' + Number(n).toFixed(2); };
	var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	var priceEl = q('[data-f11-price]', form), subEl = q('[data-f11-sub]', form), noteEl = q('[data-f11-note]', form);
	var sizeFs = q('[data-f11-size]', form), frameFs = q('[data-f11-frame]', form), fmtFs = q('[data-f11-format]', form), hintEl = q('[data-f11-hint]', form);
	var btn = q('[data-f11-submit]', form), btnT = q('[data-f11-submit-t]', form), msg = q('[data-f11-msg]', form), shipRow = q('[data-f11-shiprow]', form), sumEl = q('[data-f11-sum]', form);
	var sticky = q('[data-f11-sticky]'), stA = q('[data-f11-st-a]'), stB = q('[data-f11-st-b]'), stBtn = q('[data-f11-st-btn]');
	var GSM = {}; try { GSM = JSON.parse((q('[data-f11-paper]') || d.documentElement).getAttribute('data-f11-gsm') || '{}') || {}; } catch (e) { GSM = {}; }
	var NOTES = {
		/* v0.11.27: kotak "You get" (keputusan pemilik 22 Dis 2026). Setiap baris: [awalan, kata tebal, akhiran]; baris terakhir = apa yang TIDAK termasuk. {size} = saiz dipilih. */
		digital: [['', 'Instant download', ' after payment'], ['Prints ', '26 sizes', ', {dsz}'], ['', '7 JPG files', ' in the color shown'], ['', 'PDF guide', ' shows which file fits each frame size'], ['', 'Nothing is shipped.', ' No refunds on files.']],
		unframed: [['', '1 matte poster', ', {size} in'], ['', 'Museum-grade paper', ', no shine{gsm}'], ['', 'Ships rolled', ' in a protective tube'], ['Fits ', 'standard US frames', ''], ['', 'Frame not included.', '']],
		framed: [['', '1 framed poster', ', {size} in'], ['', 'Ready to hang', ''], ['', 'Black or white', ' frame'], ['', 'Nothing else to buy.', '']]
	};
	var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
	var busy = false, nonce = null, swapT = 0;
	/* v0.11.56: negara pelawat (window.f11.country dalam site.js). zone 'us' = AS atau tidak diketahui (paparan lama);
	   'eu' = EU, UK, Norway (kos pos termasuk VAT); 'intl' = negara lain. Ukuran cm, jumlah, kos pos dan tarikh sampai ikut negara ini. */
	var G = { cc: '', zone: 'us', name: '' };
	/* v0.11.58 (pemilik 26 Dis 2026): unit saiz. Lalai inci untuk SEMUA pelawat; butang in / cm menukar butang saiz, kotak "You get",
	   baris harga, kapsyen dan bar beli. Diingat untuk lawatan ini sahaja (sessionStorage). HTML lama dalam cache tiada butang: kekal inci. */
	var unitEl = q('[data-f11-unit]', form), U = 'in';
	try { if (unitEl && window.sessionStorage.getItem('f11unit') === 'cm') { U = 'cm'; } } catch (e) {}
	/* v0.11.60 (pemilik 26 Dis 2026, 9:11 AM): Digital file juga ikut butang unit. {dsz} dalam NOTES.digital = julat saiz fail dalam unit
	   yang dipilih; mesti sama dengan f11_dsize_range() dalam inc/product.php (cm bulat, pembundaran sama dengan butang saiz). */
	var DSZ = { 'in': 'from 4×5 to 24×36 in', cm: 'from 10×13 to 61×91 cm' };

	function val(name) { var i = form.querySelector('input[name="' + name + '"]:checked'); return i ? i.value : ''; }
	function state() {
		var f = val('f11_format'), s = val('f11_size'), c = val('f11_frame') || 'black', v = null;
		if (f === 'digital') { v = D.digital; } else if (f === 'unframed') { v = (D.unframed || {})[s]; } else if (f === 'framed') { v = ((D.framed || {})[c] || {})[s]; }
		return { f: f, s: s, c: c, v: v || null };
	}
	/* v0.11.24: kira dari tarikh UTC, sama dengan f11_add_bdays() + gmdate() di pelayan, supaya produk, troli dan checkout papar tarikh yang sama (dahulu jam pelawat). */
	function bdays(n) { var x = new Date(), t = new Date(Date.UTC(x.getUTCFullYear(), x.getUTCMonth(), x.getUTCDate(), 12)); while (n > 0) { t.setUTCDate(t.getUTCDate() + 1); if (t.getUTCDay() !== 0 && t.getUTCDay() !== 6 && (D.hol || []).indexOf(t.toISOString().slice(0, 10)) < 0) { n--; } } return t; }
	function eta(f) {
		if (!D.eta || !D.eta[f]) { return ''; }
		var a = bdays(+D.eta[f][0]), b = bdays(+D.eta[f][1]);
		return 'Estimated delivery ' + MON[a.getUTCMonth()] + ' ' + a.getUTCDate() + '–' + (a.getUTCMonth() === b.getUTCMonth() ? '' : MON[b.getUTCMonth()] + ' ') + b.getUTCDate();
	}
	/* Jadual kos pos zon pelawat (luar AS sahaja) dan kadar paling rendah di dalamnya. */
	function ztab() { return G.zone === 'us' ? null : (D[G.zone] || null); }
	function zmin(t) { return Math.min.apply(null, Object.keys(t.ship).map(function (k) { return t.ship[k]; })); }
	function minFrom() { return Math.min.apply(null, Object.keys(D.from).map(function (k) { return D.from[k]; })); }
	function setPrice(p, s, animate) {
		var box = priceEl.parentNode;
		if (priceEl.textContent === p && subEl.textContent === s) { return; }
		clearTimeout(swapT);
		if (!animate || reduce) { priceEl.textContent = p; subEl.textContent = s; box.classList.remove('is-swap'); return; }
		box.classList.add('is-swap');
		swapT = setTimeout(function () { priceEl.textContent = p; subEl.textContent = s; box.classList.remove('is-swap'); }, 150);
	}
	function say(t, err) { msg.textContent = t; msg.classList.toggle('is-err', !!err); }

	function render(animate) {
		var st = state(), f = st.f, v = st.v, sz = D.sizes[st.s] || {}, print = f === 'unframed' || f === 'framed';
		sizeFs.hidden = !print;
		if (frameFs) { frameFs.hidden = f !== 'framed'; }
		if (print) {
			var tbl = f === 'unframed' ? D.unframed : ((D.framed || {})[st.c] || {});
			qa('[data-f11-sp]', form).forEach(function (e) {
				var o = tbl[e.getAttribute('data-f11-sp')];
				e.textContent = o ? money(o.price) : '';
				e.closest('.f11-chip').hidden = !o;
			});
			hintEl.textContent = sz.hint ? (U === 'cm' ? sz.hint.replace(sz.label, sz.cmr + ' cm') : sz.hint) : ''; hintEl.hidden = !sz.hint;
		}
		/* v0.11.45: berat kertas hanya untuk saiz yang ada angka sah daripada pembekal (data-f11-gsm, lihat f11_paper_gsm). Tiada angka = baris berat + lukisan banding disorok. */
		var gsm = f === 'unframed' && st.s && GSM[st.s] ? +GSM[st.s] : 0;
		qa('[data-f11-paper]').forEach(function (pk) {
			qa('[data-f11-gsm-row]', pk).forEach(function (e) { e.hidden = !gsm; });
			if (!gsm) { return; }
			qa('[data-f11-gsm-v]', pk).forEach(function (e) { e.textContent = gsm; });
			qa('[data-f11-gsm-x]', pk).forEach(function (e) { e.textContent = Math.round(gsm / 75 * 2) / 2; });
			qa('[data-f11-gsm-bar]', pk).forEach(function (e) { e.style.height = Math.round(gsm / 75 * 4) + 'px'; });
		});
		if (f && NOTES[f]) {
			noteEl.textContent = '';
			var gh = d.createElement('div'); gh.className = 'f11-get__h'; gh.textContent = 'You get'; noteEl.appendChild(gh);
			/* v0.11.60: Digital file tiada pemilih saiz, jadi butang unit duduk di kepala kotak ini, DI ATAS baris saiz yang ditukarnya
			   (tidak beranjak bila diketik). Salinan butang PHP (f11_unit_pill); HTML lama dalam cache tiada butang itu: tiada salinan. */
			if (f === 'digital' && unitEl) {
				var gt = d.createElement('span'), gu = unitEl.cloneNode(true);
				gt.textContent = 'You get'; gu.removeAttribute('data-f11-unit');
				gh.textContent = ''; gh.className = 'f11-get__h f11-get__h--u'; gh.appendChild(gt); gh.appendChild(gu);
			}
			var gl = d.createElement('ul'); gl.className = 'f11-get__l';
			var rows = NOTES[f];
			/* v0.11.58: unit cm dipilih = poster dalam cm, dan "standard US frames" diganti saiz bingkai sebenar (24×36 in dijual sebagai
			   61×91 cm). Baris sengaja pendek: tinggi kotak sama dalam dua-dua unit, jadi butang unit tidak beranjak bila diketik (skrin 320).
			   v0.11.56 membuat ini ikut negara; kini ikut butang unit sahaja. Ukuran tepat (45.7 × 61.0 cm) ada pada kapsyen carta saiz. */
			if (f === 'unframed' && U === 'cm') {
				rows = rows.slice();
				rows[0] = [rows[0][0], rows[0][1], ', {size} cm'];
				rows[3] = !sz.label ? ['', 'US frame sizes', ', shown in cm'] : (sz.fcm ? ['Fits ', sz.fcm + ' cm frames', ' (' + sz.label + '\u00a0in)'] : ['Fits ', sz.label + ' in frames', '']);
			}
			rows.forEach(function (r, i) {
				var li = d.createElement('li'), b = d.createElement('strong');
				if (i === rows.length - 1 && f !== 'framed') { li.className = 'f11-get__no'; }
				b.textContent = r[1];
				var tx = (sz.label ? r[2].replace('{size} cm', sz.cmr + ' cm').replace('{size}', sz.label) : r[2].replace(/\{size\} (in|cm)/, 'in the size you choose')).replace('{gsm}', gsm ? ', ' + gsm + ' gsm' : ''), di = tx.indexOf('{dsz}');
				li.appendChild(d.createTextNode(r[0])); li.appendChild(b);
				if (di < 0) { li.appendChild(d.createTextNode(tx)); }
				else {
					/* Julat saiz Digital: dua-dua unit dalam satu petak (.f11-uw), yang tidak dipilih disorok tetapi kekal mengambil ruang. Jadi baris ini
					   sama tinggi dalam inci dan cm pada semua lebar skrin, dan butang unit di jadual fail (di bawah kotak ini) tidak beranjak bila diketik. */
					var uw = d.createElement('span'); uw.className = 'f11-uw';
					['in', 'cm'].forEach(function (k) { var x = d.createElement('span'); x.setAttribute('data-f11-u', k); x.textContent = DSZ[k]; x.hidden = k !== U; uw.appendChild(x); });
					li.appendChild(d.createTextNode(tx.slice(0, di))); li.appendChild(uw);
				}
				gl.appendChild(li);
			});
			noteEl.appendChild(gl);
			noteEl.hidden = false;
		} else { noteEl.hidden = true; }
		var p, s;
		if (!f) { var two = D.from && D.from.digital != null && D.from.unframed != null; p = two ? 'Digital ' + money(D.from.digital) : 'From ' + money(minFrom()); s = two ? 'Printed poster from ' + money(D.from.unframed) : 'Choose below'; }
		else if (f === 'digital' && v) { p = money(v.price); s = 'Digital file, 26 sizes'; }
		else if (v) { p = money(v.price); s = (f === 'unframed' ? 'Printed poster, ' : 'Framed print, ') + (U === 'cm' ? sz.cmr + ' cm' : sz.label + ' in') + (f === 'framed' ? ', ' + st.c + ' frame' : ''); }
		else { p = 'From ' + money(D.from[f]); s = (f === 'unframed' ? 'Printed poster, ' : 'Framed print, ') + Object.keys(f === 'unframed' ? D.unframed : ((D.framed || {})[st.c] || {})).length + ' sizes'; }
		setPrice(p, s, animate);
		var ready = !!v;
		btn.classList.toggle('is-wait', !ready);
		/* v0.11.33: jumlah satu poster ke AS (harga + pos) di atas butang beli. Luar AS: kadar berbeza ikut negara, jadi dirujuk ke troli. */
		/* v0.11.56: pelawat luar AS nampak jumlah ke negaranya sendiri (kadar zon yang sama dengan troli). */
		var zt = ztab(), zs = zt ? zt.ship[st.s] : (v ? v.ship : null);
		if (sumEl) {
			var tot = f === 'unframed' && v && zs != null;
			sumEl.hidden = !tot;
			if (tot) {
				/* v0.11.84: jumlah besar di atas, pecahan di bawahnya. HTML lama dalam cache tiada label: kekal satu ayat "a + b = c". */
				var sl = q('[data-f11-sum-l]', sumEl);
				q('[data-f11-sum-a]', sumEl).textContent = money(v.price) + (sl ? ' poster + ' : ' + ') + money(zs) + (zt ? ' shipping to ' + G.name : ' US shipping') + (sl ? '' : ' = '); q('strong', sumEl).textContent = money(+v.price + +zs);
				/* v0.11.85: tarikh sampai dalam kotak yang sama (baris pos di bawah butang tidak mengulangnya). */
				var sd = q('[data-f11-sum-d]', sumEl), de = eta(zt ? 'intl' : f);
				if (sd) { sd.hidden = !de; sd.innerHTML = ''; if (de) { sd.appendChild(d.createTextNode('Estimated delivery ')); var db = d.createElement('b'); db.textContent = de.replace('Estimated delivery ', ''); sd.appendChild(db); } }
				var sx = q('[data-f11-sum-x]', sumEl);
				if (sx) { sx.textContent = zt ? (G.zone === 'eu' ? 'VAT included. ' : '') + 'Shipping somewhere else? Change the country in your cart.' : 'Outside the US? Your cart shows the shipping for your country.'; }
			}
		}
		if (!busy) { btnT.textContent = ready ? 'Add to cart' : (f ? 'Choose a size' : 'Choose a format'); }
		var key = f || 'landing';
		var root = form.closest('.f11-pdp'); if (root) { root.setAttribute('data-f11-fmt', key); root.setAttribute('data-f11-zone', zt ? G.zone : 'us'); } // v0.11.12: CSS ubah nota, In your space dan cadangan ikut format; v0.11.58: data-f11-zone = zon pos pelawat (us / eu / intl)
		/* v0.11.60: seluruh halaman, bukan borang sahaja: senarai "What you get" Digital dan dialog Size guide berada di luar borang. */
		qa('[data-f11-u]', d).forEach(function (e) { e.hidden = e.getAttribute('data-f11-u') !== U; });
		qa('[data-f11-u-set]', d).forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-f11-u-set') === U ? 'true' : 'false'); });
		if (unitEl) {
			sizeFs.setAttribute('aria-label', U === 'cm' ? 'Size, in centimeters' : 'Size, in inches');
			/* Carta lima saiz (SVG) di bawah butang: label setiap poster dan sofa rujukan ikut unit yang sama. */
			qa('.f11-sc__t[data-size]', sizeFs).forEach(function (e) { var z = D.sizes[e.getAttribute('data-size')]; if (z) { e.textContent = U === 'cm' ? z.cmr : z.label; } });
			var sofa = q('.f11-sc__st', sizeFs); if (sofa) { sofa.textContent = U === 'cm' ? '213 cm sofa' : '7 ft sofa'; }
		}
		qa('[data-f11-show]', form.closest('.f11-pdp__box') || form).forEach(function (r) { r.hidden = r.getAttribute('data-f11-show').split(' ').indexOf(key) < 0; });
		/* v0.11.56: "usually 2 to 8 weeks" diganti tarikh sebenar (hari bekerja yang sama dengan troli dan emel); luar AS: baris ini tentang negara pelawat sahaja. */
		var etaI = eta('intl'), vat = G.zone === 'eu' ? ' with VAT' : '';
		if (shipRow && print && zt && f === 'unframed') {
			q('.f11-tb__t', shipRow).textContent = etaI ? etaI + ' in ' + G.name : 'Printed to order';
			q('.f11-tb__d', shipRow).textContent = v && zs != null ? 'Shipping ' + money(zs) + vat + ', each extra print from ' + money(zt.extra) + '.' + (G.zone === 'intl' ? ' Your country may charge import duties or taxes on delivery.' : '') : 'Shipping from ' + money(zmin(zt)) + vat + '. Choose a size to see the total.';
		} else if (shipRow && print) {
			q('.f11-tb__t', shipRow).textContent = eta(f) ? eta(f) + ' in the US' : 'Printed to order';
			var wi = f === 'unframed' && D.intl && D.intl.ship && D.intl.ship[st.s] != null ? ' Outside the US: ' + money(D.intl.ship[st.s]) + ', ' + (etaI ? etaI.replace('Estimated', 'estimated') : 'usually ' + D.intl.weeks) + '.' + (D.eu && D.eu.ship && D.eu.ship[st.s] != null ? ' EU, UK and Norway: ' + money(D.eu.ship[st.s]) + ' with VAT.' : '') : '';
			q('.f11-tb__d', shipRow).textContent = v && v.ship != null ? (f === 'unframed' ? 'US shipping ' + money(v.ship) + ', each extra print ' + money(D.extra) + '.' + wi : 'US shipping ' + money(v.ship) + ' for a framed print.') : (f === 'unframed' && D.shipFrom != null ? 'US shipping from ' + money(D.shipFrom) + '. Choose a size to see the total.' : '');
		}
		/* Baris "ships to most countries" (sebelum format dipilih): luar AS ditulis untuk negara pelawat. Teks asal pelayan kekal untuk AS. */
		/* v0.11.85: tarikh sudah dalam kotak jumlah, jadi baris pos menonjolkan kos poster tambahan. */
		var sdOn = sumEl && !sumEl.hidden ? q('[data-f11-sum-d]', sumEl) : null;
		if (shipRow && sdOn && !sdOn.hidden) {
			q('.f11-tb__t', shipRow).textContent = 'Each extra poster: ' + (zt ? 'from ' + money(zt.extra) : money(D.extra)) + ' shipping';
			q('.f11-tb__d', shipRow).textContent = 'When you order them together.' + (zt ? (G.zone === 'intl' ? ' Your country may charge import duties or taxes on delivery.' : '') : (wi || '').replace('Outside the US: ', 'Outside the US, the first poster ships for '));
		}
		var land = q('[data-f11-landship]', form);
		if (land && zt) {
			q('.f11-tb__t', land).textContent = 'Printed poster: ships to ' + G.name;
			q('.f11-tb__d', land).textContent = 'Shipping from ' + money(zmin(zt)) + vat + '. ' + (etaI ? etaI + '. ' : '') + 'Prices in US dollars.';
		}
		qa('.f11-sc [data-size], .f11-sg [data-size]').forEach(function (e) { e.classList.toggle('is-on', print && e.getAttribute('data-size') === st.s); });
		var cap = q('[data-f11-sizecap]', form);
		if (cap && print) { cap.textContent = sz.label ? (U === 'cm' ? 'Shown: ' + sz.cm + ' cm (' + sz.label + ' in)' : 'Shown: ' + sz.label + ' in (' + sz.cm + ' cm)') : 'All five sizes, shown to scale'; }
		sizeView(print, st.s, sz);
		if (sticky) {
			if (ready) {
				stA.textContent = f === 'digital' ? 'Digital file' : (U === 'cm' ? (f === 'unframed' ? 'Poster, ' : 'Framed, ') + sz.cmr + ' cm' : (f === 'unframed' ? 'Printed poster, ' : 'Framed, ') + sz.label); // cm: "Poster, 46×61 cm" (bar sempit: "Printed poster, 46×61" terpotong pada skrin 360, dan unit perlu jelas)
				stB.textContent = f === 'unframed' && zs != null ? money(+v.price + +zs) + ' with shipping' : money(v.price); // v0.11.84: bar bawah sama dengan jumlah di atas butang utama
				if (!busy) { stBtn.textContent = 'Add to cart'; }
			} else {
				stA.textContent = f === 'unframed' ? 'Printed poster' : (f === 'framed' ? 'Framed print' : D.name); stB.textContent = p;
				stBtn.textContent = f ? 'Choose a size' : 'Choose a format';
			}
			stBtn.classList.toggle('is-wait', !ready);
			sticky.classList.toggle('is-set', ready);
		}
	}

	/* v0.11.83 (Azim 31 Dis 2026): satu saiz dipilih = poster saiz ITU sahaja, bentuk dan ruang tepi sebenar (D.sv = gambar dari fail induk,
	   inc/saiz.php), dengan ukuran di tepi dan poster yang sama ikut skala di atas sofa. Carta lima saiz kekal selagi saiz belum dipilih.
	   Design rata dalam galeri (dan zumnya) ikut saiz yang sama. HTML lama dalam cache tiada bekas ini: tiada apa berubah. */
	var svEl = q('[data-f11-sv]', form), flat = q('.f11-gal__slide--fit a'), flatI = flat ? q('img', flat) : null, flat0 = null, svOn = '', svS = '';
	function sizeView(print, s, sz) {
		var V = D.sv || {}, v = print && s ? V[s] : null;
		if (!svEl) { return; }
		if (print) { qa('.f11-sc__i[data-href]', sizeFs).forEach(function (e) { e.setAttribute('href', e.getAttribute('data-href')); e.removeAttribute('data-href'); }); }
		var why = q('[data-f11-sv-why]', form), chart = q('.f11-sizeprev > .f11-sc', form), cap = q('[data-f11-sizecap]', form);
		svS = print ? s : '';
		var all = q('[data-f11-sv-all]', form), zl = q('[data-f11-sv-z]', form);
		if (all) { all.hidden = !v; } if (zl) { zl.hidden = !!v && !!all; }
		svEl.hidden = !v; if (why) { why.hidden = !v; } if (chart) { chart.style.display = v ? 'none' : ''; }
		if (flatI) {
			if (!flat0) { flat0 = { href: flat.href, src: flatI.getAttribute('src'), set: flatI.getAttribute('srcset') }; }
			var on = v ? s : '';
			if (on !== svOn) {
				svOn = on;
				if (v) { flatI.removeAttribute('srcset'); flatI.src = flat.href = v[0]; flatI.style.aspectRatio = v[1] + '/' + v[2]; }
				else { flatI.src = flat0.src; if (flat0.set) { flatI.setAttribute('srcset', flat0.set); } flat.href = flat0.href; flatI.style.aspectRatio = ''; }
			}
		}
		if (!v) { return; }
		var cm = U === 'cm', wh = (cm ? sz.cm : sz.label).split('×').map(function (x) { return x.trim(); }), u = cm ? ' cm' : ' in', wi = sz.label.split('×').map(Number);
		var im = q('[data-f11-sv-i]', svEl), a = q('[data-f11-sv-a]', svEl), t = wh[0] + ' × ' + wh[1] + u;
		if (im.getAttribute('src') !== v[0]) { im.width = v[1]; im.height = v[2]; im.src = v[0]; a.href = v[0]; }
		im.alt = D.name + ', printed poster, ' + t; a.setAttribute('aria-label', 'Zoom in on the ' + t + ' poster');
		svEl.style.setProperty('--ar', wi[0] / wi[1]);
		q('[data-f11-sv-w]', svEl).textContent = wh[0] + u; q('[data-f11-sv-h]', svEl).textContent = wh[1] + u;
		q('[data-f11-sv-sofa]', svEl).textContent = cm ? '213 cm' : '7 ft';
		var k = +svEl.getAttribute('data-s'), pw = wi[0] * k, ph = wi[1] * k, box = { x: 65 - pw / 2, y: 79 - ph, width: pw, height: ph }, mi = q('[data-f11-sv-m]', svEl), o = q('[data-f11-sv-o]', svEl);
		if (wi[1] < 24) { box.y = 79 - ph - (24 - wi[1]) * k / 3; } /* poster kecil digantung sedikit lebih tinggi, pada paras mata */
		Object.keys(box).forEach(function (n) { mi.setAttribute(n, box[n].toFixed(2)); o.setAttribute(n, box[n].toFixed(2)); });
		mi.setAttribute('href', v[0]);
		if (cap) { cap.textContent = 'Your ' + (cm ? t + ' poster (' + sz.label + ' in)' : sz.label + ' in poster (' + sz.cm + ' cm)'); }
	}

	/* Store API: nonce diambil daripada respons troli, jadi selamat untuk halaman yang dicache. */
	function api(path, opts) {
		opts = opts || {};
		opts.credentials = 'same-origin';
		opts.headers = Object.assign({ Accept: 'application/json' }, opts.headers || {});
		return fetch(D.api + path, opts).then(function (r) {
			var n = r.headers.get('Nonce');
			if (n) { nonce = n; }
			return r.json().then(function (j) {
				if (!r.ok) { var t = d.createElement('textarea'); t.innerHTML = (j && j.message) || 'Something went wrong. Please try again.'; throw new Error(t.value.replace(/<[^>]+>/g, '')); }
				return j;
			});
		});
	}
	function getNonce() { return nonce ? Promise.resolve(nonce) : api('cart').then(function () { return nonce; }); }
	function addItem(id) {
		return getNonce().then(function (n) {
			return api('cart/add-item', { method: 'POST', headers: { 'Content-Type': 'application/json', Nonce: n }, body: JSON.stringify({ id: id, quantity: 1 }) });
		});
	}
	/* v0.11.56: pelawat baharu dari luar AS: sebaik cetakan masuk troli, negara pos sesi ditukar kepada negara pelawat di latar belakang,
	   supaya troli dan checkout terus memapar kos pos dan tarikh yang sama dengan halaman ini. Hanya bila negara sesi masih lalai (AS)
	   dan alamat belum diisi; cart.js membuat semakan yang sama jika panggilan ini belum sempat siap. Gagal = tiada apa berubah. */
	function shipHome(cart) {
		var a = (cart && cart.shipping_address) || {};
		if (G.zone === 'us' || !G.cc || !cart || !cart.needs_shipping || a.country !== 'US' || a.state || a.address_1 || a.city || a.postcode) { return; }
		var adr = { country: G.cc, state: '', postcode: '', city: '' };
		getNonce().then(function (n) {
			return api('cart/update-customer', { method: 'POST', headers: { 'Content-Type': 'application/json', Nonce: n }, body: JSON.stringify({ shipping_address: adr, billing_address: adr }) });
		}).catch(function () {});
	}
	/* Selepas item masuk troli: muat skrip troli dan checkout semasa pelayar melahu, supaya halaman seterusnya cepat. */
	var warmed = false;
	function warm() {
		if (warmed || !window.fetch) { return; }
		warmed = true;
		var go = function () {
			fetch(D.api.replace('wc/store/v1/', 'f11/v1/warm'), { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) {
				var can = false;
				try { can = d.createElement('link').relList.supports('prefetch'); } catch (e) {}
				(j.urls || []).forEach(function (u) {
					if (can) { var l = d.createElement('link'); l.rel = 'prefetch'; l.as = 'script'; l.href = u; d.head.appendChild(l); }
					else { fetch(u, { credentials: 'same-origin', priority: 'low' }).catch(function () {}); }
				});
			}).catch(function () {});
		};
		if (window.requestIdleCallback) { window.requestIdleCallback(go, { timeout: 2500 }); } else { setTimeout(go, 600); }
	}
	function doAdd(id, b, label, done) {
		if (busy) { return; }
		busy = true; shineStop(); b.classList.add('is-busy'); b.setAttribute('aria-busy', 'true'); say('', false);
		label.textContent = 'Adding\u2026'; /* tanda sedang tambah: tulisan + gelang berpusing (Test Drive 13 Dis, dapatan 8) */
		addItem(id).then(function (cart) {
			label.textContent = 'Added'; b.classList.add('is-done'); say('Added to your cart.', false); warm(); shipHome(cart);
			if (window.f11 && window.f11.showCart) { setTimeout(function () { window.f11.showCart(cart); }, reduce ? 0 : 350); }
			setTimeout(function () { b.classList.remove('is-done'); busy = false; done(); }, 1800);
		}).catch(function (err) {
			say(err.message, true); busy = false; done();
		}).then(function () { b.classList.remove('is-busy'); b.removeAttribute('aria-busy'); });
	}
	function nudge() {
		var st = state(), target = st.f ? sizeFs : fmtFs, i = q('input', target);
		target.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
		if (i) { i.focus({ preventScroll: true }); }
		say(st.f ? 'Choose a size first.' : 'Choose a format first.', false);
	}

	/* v0.11.39: kilauan pada butang beli utama dan bar melekat: sekali sebaik pilihan lengkap, kemudian setiap 30 saat (Azim 23 Dis 2026).
	   Berhenti bila belum lengkap, tab tidak dilihat, atau item sudah masuk troli. */
	var shineT = 0, shineI = 0, SHINE_MS = 30000;
	function shine(on) {
		clearTimeout(shineT);
		[btn, stBtn].forEach(function (b) { if (b) { b.classList.toggle('is-shine', on); } });
		if (on) { shineT = setTimeout(function () { shine(false); }, 1200); }
	}
	function shineStop() { clearInterval(shineI); shineI = 0; shine(false); }
	function shineLoop() {
		clearInterval(shineI); shineI = 0;
		if (reduce || btn.classList.contains('is-wait')) { return; }
		shineI = setInterval(function () { if (!busy && !d.hidden) { shine(true); } }, SHINE_MS);
	}
	/* v0.11.58: butang unit in / cm. Tidak mengubah pilihan saiz atau harga; hanya tulisan ukuran.
	   v0.11.60: didengar pada dokumen, kerana butang yang sama ada di kepala kotak "You get" Digital, tajuk jadual fail dan dialog Size guide. */
	if (unitEl) {
		d.addEventListener('click', function (e) {
			var b = e.target && e.target.closest ? e.target.closest('[data-f11-u-set]') : null, u = b ? b.getAttribute('data-f11-u-set') : '';
			if (!u || u === U) { return; }
			var inGet = !!b.closest('.f11-get');
			U = u;
			try { window.sessionStorage.setItem('f11unit', U); } catch (er) {}
			render(false);
			/* Kotak "You get" dibina semula oleh render(), jadi butang yang diketik hilang: pulangkan fokus kepada gantinya (papan kekunci). */
			if (inGet) { var nb = q('.f11-get [data-f11-u-set="' + U + '"]', form); if (nb) { try { nb.focus({ preventScroll: true }); } catch (er2) { nb.focus(); } } }
		});
	}
	form.addEventListener('change', function (e) {
		var wasReady = !btn.classList.contains('is-wait');
		say('', false); render(true); stShow();
		var ready = !btn.classList.contains('is-wait');
		if (!ready || busy) { shineStop(); } else if (!wasReady && !reduce) { shine(true); }
		if (!busy) { shineLoop(); }
		/* v0.11.33: di telefon bar beli naik dan menutup butang format; tatal sedikit supaya pilihan, "You get" dan saiz nampak bersama. */
		if (e.isTrusted && e.target.name === 'f11_format' && sticky && sticky.classList.contains('is-on') && window.innerWidth < 600) {
			if (fmtFs.getBoundingClientRect().bottom > window.innerHeight - sticky.offsetHeight) { window.scrollBy({ top: fmtFs.getBoundingClientRect().top - 72, behavior: reduce ? 'auto' : 'smooth' }); }
		}
	});
	/* v0.11.83 (Azim 31 Dis 2026, 1:59 PM): saiz boleh dilepaskan. Ketik saiz yang sama sekali lagi, atau "Compare all five sizes" = tiada saiz
	   dipilih, dan carta lima saiz keluar semula. svS = saiz sebelum ketikan ini (click tiba sebelum change). */
	function dropSize() {
		var i = form.querySelector('input[name="f11_size"]:checked');
		if (!i || busy) { return; }
		i.checked = false; say('', false); shineStop(); render(true); stShow();
	}
	if (svEl) {
		sizeFs.addEventListener('click', function (e) {
			var t = e.target;
			if (t.name === 'f11_size' && t.checked && svS && t.value === svS) { dropSize(); }
			if (t.closest && t.closest('[data-f11-sv-all]')) { dropSize(); var fi = q('input[name="f11_size"]', sizeFs); if (fi) { fi.focus({ preventScroll: true }); } }
		});
	}
	form.addEventListener('submit', function (e) {
		e.preventDefault();
		var st = state();
		if (!st.v) { nudge(); return; }
		doAdd(st.v.id, btn, btnT, function () { render(false); });
	});
	if (stBtn) {
		stBtn.addEventListener('click', function () {
			var st = state();
			if (!st.v) { nudge(); return; }
			doAdd(st.v.id, stBtn, stBtn, function () { render(false); });
		});
	}
	d.addEventListener('click', function (e) {
		var b = e.target.closest('[data-f11-add]');
		if (!b) { return; }
		e.preventDefault();
		var old = b.textContent;
		doAdd(+b.getAttribute('data-f11-add'), b, b, function () { b.textContent = old; });
	});

	/* Bar beli melekat: naik selepas butang utama ditatal ke atas skrin. v0.11.20 (Audit GUI 1, G1): juga naik apabila butang utama
	   berada di BAWAH skrin selepas format dipilih (rajah saiz menolak butang ke bawah lipatan pada desktop dan telefon). */
	var stPos = 'in';
	function stShow() {
		if (!sticky) { return; }
		var on = stPos === 'above' || (stPos === 'below' && !!state().f);
		sticky.classList.toggle('is-on', on);
		sticky.setAttribute('aria-hidden', on ? 'false' : 'true');
		stBtn.tabIndex = on ? 0 : -1;
		/* Lawatan pertama: jalur cookie (z-index lebih tinggi) duduk di bawah skrin; bar beli naik di atasnya supaya butang tidak tertutup. */
		sticky.style.bottom = ck && !ck.hidden && ck.classList.contains('f11-ck--first') ? ck.offsetHeight + 'px' : '';
	}
	var ck = d.getElementById('f11-ck');
	if (ck && sticky && window.MutationObserver) { new MutationObserver(stShow).observe(ck, { attributes: true, attributeFilter: ['hidden', 'class'] }); }
	if (sticky && 'IntersectionObserver' in window) {
		new IntersectionObserver(function (es) {
			es.forEach(function (en) {
				/* v0.11.25: butang yang separuh terpotong di tepi skrin dikira tidak nampak, supaya bar beli naik (dahulu sebarang piksel = nampak). */
				stPos = en.isIntersecting && en.intersectionRatio >= 0.95 ? 'in' : (en.boundingClientRect.top < 0 ? 'above' : 'below');
				stShow();
			});
		}, { threshold: [0, 0.95] }).observe(btn);
	}

	/* Galeri: leret (scroll-snap) atau tekan gambar kecil. */
	var track = q('[data-f11-track]'), ths = qa('[data-f11-slide]'), raf = 0;
	/* Lebar satu langkah = jarak antara dua slaid (telefon: slaid 80% + sela, desktop: 100%). Slaid terakhir tidak boleh sampai ke kiri, jadi kedudukan hujung = slaid terakhir. */
	function step() { var c = track.children; return c.length > 1 ? (c[1].offsetLeft - c[0].offsetLeft) || track.clientWidth : track.clientWidth; }
	if (track) {
		ths.forEach(function (t) {
			t.addEventListener('click', function () { track.scrollTo({ left: +t.getAttribute('data-f11-slide') * step(), behavior: reduce ? 'auto' : 'smooth' }); });
		});
		track.addEventListener('scroll', function () {
			cancelAnimationFrame(raf);
			raf = requestAnimationFrame(function () {
				var i = Math.round(track.scrollLeft / step()); if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 2) { i = track.children.length - 1; }
				ths.forEach(function (t) { var on = +t.getAttribute('data-f11-slide') === i, p = t.parentNode; t.classList.toggle('is-on', on); if (on && p.scrollWidth > p.clientWidth) { p.scrollLeft = t.offsetLeft - (p.clientWidth - t.offsetWidth) / 2; } });
			});
		}, { passive: true });
	}

	/* Zum design rata: klik buka paparan penuh; klik gambar = zum masuk/keluar di titik klik; cubit skrin juga berfungsi. Esc atau Close menutup. */
	(function () {
		if (!window.HTMLDialogElement) { return; }
		/* v0.11.20 (Audit GUI 1, G3): gambar bilik juga boleh zum. Slaid yang hanya ada <img> dibalut pautan zum ke fail saiz penuh. */
		var hint0 = q('.f11-zoom__hint');
		/* v0.11.21 (G7): gambar "In your space" juga boleh zum. */
		qa('.f11-gal__slide, .f11-space__slide').forEach(function (s) {
			var g = s.firstElementChild;
			if (!g || g.tagName !== 'IMG' || !g.getAttribute('src')) { return; }
			var a = d.createElement('a'); a.className = 'f11-zoom'; a.href = g.getAttribute('src'); a.setAttribute('data-f11-zoom', ''); a.setAttribute('aria-label', 'Zoom in on this photo');
			s.insertBefore(a, g); a.appendChild(g);
			if (hint0) { a.appendChild(hint0.cloneNode(true)); }
		});
		var links = qa('[data-f11-zoom]');
		if (!links.length) { return; }
		var TIP = 'Tap or click the image to zoom in';
		var dlg = d.createElement('dialog'); dlg.className = 'f11-zb'; dlg.setAttribute('aria-label', 'Full size image');
		dlg.innerHTML = '<div class="f11-zb__s"><img class="f11-zb__img" alt=""></div><button type="button" class="f11-zb__x">Close</button><p class="f11-zb__tip"></p>';
		d.body.appendChild(dlg);
		var sc = q('.f11-zb__s', dlg), im = q('.f11-zb__img', dlg), tip = q('.f11-zb__tip', dlg);
		var shut = function () { dlg.classList.remove('is-in'); dlg.close(); };
		q('.f11-zb__x', dlg).addEventListener('click', shut);
		/* Zum tidak melebihi piksel sebenar fail (gambar bilik lebih kecil daripada design rata 2000 px), supaya tidak kabur. */
		im.addEventListener('load', function () { im.style.setProperty('--f11-zw', Math.min(2000, im.naturalWidth) + 'px'); });
		im.addEventListener('click', function (e) {
			var r = im.getBoundingClientRect(), fx = (e.clientX - r.left) / r.width, fy = (e.clientY - r.top) / r.height;
			var on = dlg.classList.toggle('is-in');
			tip.textContent = on ? 'Tap or click again to zoom out' : TIP;
			if (on) { sc.scrollLeft = fx * im.offsetWidth - sc.clientWidth / 2; sc.scrollTop = fy * im.offsetHeight - sc.clientHeight / 2; }
		});
		links.forEach(function (a) {
			a.addEventListener('click', function (e) {
				e.preventDefault();
				var g = q('img', a);
				im.alt = g ? g.alt : ''; im.src = a.href;
				dlg.classList.remove('is-in'); tip.textContent = TIP;
				dlg.showModal();
			});
		});
	})();
	/* v0.11.29: semua pautan "Size guide" di halaman produk buka dialog yang sama; isi ikut format dipilih (CSS data-f11-fmt). */
	(function () {
		var g = q('[data-f11-sgd]');
		if (!g || !g.showModal) { return; }
		qa('[data-f11-sg]').forEach(function (a) {
			a.addEventListener('click', function (e) { e.preventDefault(); g.showModal(); q('.f11-sg__s', g).scrollTop = 0; });
		});
		q('[data-f11-sgx]', g).addEventListener('click', function () { g.close(); });
		g.addEventListener('click', function (e) { if (e.target === g) { g.close(); } });
	})();
	/* v0.11.30: datang dari senarai Digital downloads (#digital) = Digital file sudah dipilih. */
	if (location.hash === '#digital' && !val('f11_format') && D.digital) { q('input[name="f11_format"][value="digital"]', form).checked = true; }
	render(false);
	/* v0.11.56: negara pelawat tiba selepas render pertama (halaman dicache). Negara yang tidak dilayan atau tidak diketahui = paparan lama. */
	if (window.f11 && window.f11.country && D.unframed && Object.keys(D.unframed).length) {
		window.f11.country(function (cc) {
			/* Tanpa senarai negara (HTML lama daripada cache bersama skrip baharu) zon tidak dapat ditentukan: kekal paparan lama. */
			if (!cc || cc === 'US' || !D.vat || !D.noship || D.noship.indexOf(cc) >= 0) { return; }
			var z = D.vat.indexOf(cc) >= 0 ? 'eu' : 'intl';
			if (!D[z] || !D[z].ship || !Object.keys(D[z].ship).length) { return; }
			G = { cc: cc, zone: z, name: (window.f11.cname && window.f11.cname(cc)) || 'your country' };
			render(false);
		});
	}
	/* Butang Back: pelayar memulihkan pilihan SELEPAS skrip ini jalan, jadi harga, kotak "You get" dan bar beli dikira semula. */
	window.addEventListener('pageshow', function () { render(false); if (!shineI) { shineLoop(); } });

	/* "In your space": semua mockup produk; leret (scroll-snap) atau butang kiri/kanan. Titik dan butang ikut slaid semasa. */
	var spTrack = q('[data-f11-space-track]');
	if (spTrack) {
		var spBox = spTrack.parentNode, spDots = qa('.f11-space__dots span', spBox), spNav = qa('[data-f11-space-go]', spBox), spRaf = 0, spI = 0;
		var spStep = function () { var c = spTrack.children; return c.length > 1 ? (c[1].offsetLeft - c[0].offsetLeft) || spTrack.clientWidth : spTrack.clientWidth; };
		var spSet = function () {
			var n = spTrack.children.length;
			spI = Math.round(spTrack.scrollLeft / spStep()); if (spTrack.scrollLeft + spTrack.clientWidth >= spTrack.scrollWidth - 2) { spI = n - 1; }
			spDots.forEach(function (e, k) { e.classList.toggle('is-on', k === spI); });
			spNav.forEach(function (b) { b.disabled = +b.getAttribute('data-f11-space-go') < 0 ? spI <= 0 : spI >= n - 1; });
		};
		spNav.forEach(function (b) {
			b.addEventListener('click', function () { spTrack.scrollTo({ left: (spI + +b.getAttribute('data-f11-space-go')) * spStep(), behavior: reduce ? 'auto' : 'smooth' }); });
		});
		spTrack.addEventListener('scroll', function () { cancelAnimationFrame(spRaf); spRaf = requestAnimationFrame(spSet); }, { passive: true });
	}
})();
