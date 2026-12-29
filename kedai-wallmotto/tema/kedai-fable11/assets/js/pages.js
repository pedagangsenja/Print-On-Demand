/* Kedai Fable 11: borang Contact. Tanpa skrip, borang dihantar terus ke pelayan (admin-post). */
(function () {
	'use strict';
	var form = document.getElementById('f11-contact');
	if (!form || !window.fetch) { return; }
	var ok = document.getElementById('f11-contact-ok');
	var err = form.querySelector('[data-f11-err]');
	var btn = form.querySelector('button[type="submit"]');
	var topic = form.querySelector('[name="f11_topic"]');
	var hint = form.querySelector('[data-f11-damaged]');
	var label = btn.textContent;

	var quotes = form.querySelectorAll('[data-f11-quote]');
	var orderRow = form.querySelector('[data-f11-orderrow]');

	// v0.11.71: "bulk" dan "custom" ada petunjuk sendiri dan tiada nombor pesanan.
	function topicHint() {
		var quote = false;
		if (hint) { hint.hidden = topic.value !== 'damaged'; }
		Array.prototype.forEach.call(quotes, function (el) {
			var on = el.getAttribute('data-f11-quote') === topic.value;
			el.hidden = !on;
			quote = quote || on;
		});
		if (orderRow) {
			orderRow.hidden = quote;
			if (quote) { form.elements.f11_order.value = ''; }
		}
	}
	topic.addEventListener('change', topicHint);
	topicHint();

	function mark(names) {
		var first = null;
		Array.prototype.forEach.call(form.querySelectorAll('[name^="f11_"]'), function (el) {
			var bad = names.indexOf(el.name) !== -1;
			if (bad) { el.setAttribute('aria-invalid', 'true'); first = first || el; } else { el.removeAttribute('aria-invalid'); }
		});
		return first;
	}
	var mail = '';
	try { mail = window.atob(err.getAttribute('data-f11-m') || ''); } catch (x) { /* tiada alamat */ }
	// Pautan emel berisi mesej yang sudah ditaip, supaya pembeli masih boleh menghubungi kedai walaupun borang gagal.
	function mailLink() {
		var v = function (n) { return (form.elements[n].value || '').trim(); };
		var a = document.createElement('a');
		var ord = v('f11_order');
		a.className = 'f11-link';
		a.textContent = mail;
		a.href = 'mailto:' + mail + '?subject=' + encodeURIComponent(topic.options[topic.selectedIndex].text + (ord ? ' (order ' + ord + ')' : '')) + '&body=' + encodeURIComponent(v('f11_message').slice(0, 1200).replace(/[\uD800-\uDBFF]$/, ''));
		return a;
	}
	// text berakhir sebelum alamat emel jika withMail = true.
	function fail(text, names, withMail) {
		err.textContent = text;
		if (withMail && mail) { err.appendChild(mailLink()); err.appendChild(document.createTextNode('.')); }
		// Ralat dipapar di tempat pembeli sedang melihat: di atas medan yang salah, atau di atas butang Send. Di atas borang ia di luar skrin.
		var first = mark(names || []);
		var at = (first && first.closest('.f11-form__row')) || btn;
		at.parentNode.insertBefore(err, at);
		err.hidden = false;
		if (first) { first.focus({ preventScroll: true }); }
		err.scrollIntoView({ block: first ? 'start' : 'center' });
	}
	// Token Turnstile hanya sah sekali: minta token baharu selepas setiap cubaan yang gagal.
	function resetCheck() {
		var w = form.querySelector('.cf-turnstile');
		if (window.turnstile && w) { try { window.turnstile.reset(w); } catch (x) { /* tiada widget */ } }
	}
	function check() {
		var bad = [];
		var v = function (n) { return (form.elements[n].value || '').trim(); };
		if (!v('f11_name')) { bad.push('f11_name'); }
		if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v('f11_email'))) { bad.push('f11_email'); }
		if (v('f11_message').length < 5) { bad.push('f11_message'); }
		return bad;
	}

	form.addEventListener('submit', function (e) {
		e.preventDefault();
		var bad = check();
		if (bad.length) { fail('Please check the highlighted fields and send again.', bad); return; }
		err.hidden = true;
		mark([]);
		// Semakan keselamatan tidak dimuat (penyekat iklan, rangkaian pejabat): jangan biar pembeli menunggu tanpa jalan lain.
		if (form.querySelector('.cf-turnstile') && !window.turnstile) { fail('The security check on this page did not load, so the form can’t send. Please email us at ', [], true); return; }
		btn.disabled = true;
		btn.textContent = 'Sending…';
		fetch(form.getAttribute('data-f11-contact'), { method: 'POST', body: new FormData(form), credentials: 'same-origin' })
			.then(function (r) { return r.json().then(function (j) { return { status: r.status, body: j }; }); })
			.then(function (r) {
				if (r.body && r.body.ok) {
					form.hidden = true;
					ok.hidden = false;
					ok.setAttribute('tabindex', '-1');
					ok.focus();
					return;
				}
				resetCheck();
				var fields = (r.body && r.body.fields) || [];
				if (fields.indexOf('captcha') !== -1) { fail('Please wait for the security check above the button to finish, then send again.'); return; }
				if (fields.indexOf('vague') !== -1) { fail('Please write your question in the message, for example the poster name or the size you want. We can then answer it in one reply.', ['f11_message']); return; }
				if (r.status === 429) { fail('You have sent several messages in a short time. Try again in an hour, or email us at ', [], true); return; }
				if (r.status >= 500) { fail('Your message could not be sent. Please email us at ', [], true); return; }
				fail('Please check the highlighted fields and send again.', fields);
			})
			.catch(function () { resetCheck(); fail('Your message could not be sent. Check your connection and try again, or email us at ', [], true); })
			.then(function () { btn.disabled = false; btn.textContent = label; });
	});
})();
