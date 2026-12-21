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

	function topicHint() { if (hint) { hint.hidden = topic.value !== 'damaged'; } }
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
	function fail(text, names) {
		err.textContent = text;
		err.hidden = false;
		var first = mark(names || []);
		if (first) { first.focus(); }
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
		btn.disabled = true;
		btn.textContent = 'Sending…';
		fetch(form.getAttribute('data-f11-contact'), { method: 'POST', body: new FormData(form), credentials: 'omit' })
			.then(function (r) { return r.json().then(function (j) { return { status: r.status, body: j }; }); })
			.then(function (r) {
				if (r.body && r.body.ok) {
					form.hidden = true;
					ok.hidden = false;
					ok.setAttribute('tabindex', '-1');
					ok.focus();
					return;
				}
				var mail = err.getAttribute('data-f11-mail') || '';
				// Token Turnstile hanya sah sekali: minta token baharu selepas setiap cubaan yang gagal.
				if (window.turnstile && form.querySelector('.cf-turnstile')) { try { window.turnstile.reset(form.querySelector('.cf-turnstile')); } catch (x) { /* tiada widget */ } }
				var fields = (r.body && r.body.fields) || [];
				if (fields.indexOf('captcha') !== -1) { fail('Please wait for the security check above the button to finish, then send again.'); return; }
				if (r.status === 429) { fail('You have sent several messages in a short time. Try again in an hour, or email us at ' + mail + '.'); return; }
				if (r.status >= 500) { fail('Your message could not be sent. Please email us at ' + mail + '.'); return; }
				fail('Please check the highlighted fields and send again.', fields);
			})
			.catch(function () { fail('Your message could not be sent. Check your connection and try again, or email us at ' + (err.getAttribute('data-f11-mail') || '') + '.'); })
			.then(function () { btn.disabled = false; btn.textContent = label; });
	});
})();
