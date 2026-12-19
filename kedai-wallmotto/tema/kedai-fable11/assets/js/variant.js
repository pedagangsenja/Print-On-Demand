/* Pautan variasi (?attribute_pa_format=unframed-print&attribute_pa_size=11x14): pilih format dan saiz itu semasa halaman dibuka,
   supaya harga pada skrin sama dengan harga variasi dalam schema (inc/google.php). Dimuat selepas product.js. */
(function () {
	'use strict';
	var form = document.querySelector('[data-f11-buy]');
	if (!form || !window.URLSearchParams) { return; }
	var p = new URLSearchParams(location.search), f = p.get('attribute_pa_format') || '', s = p.get('attribute_pa_size') || '', frame = '';
	if (!/^[a-z0-9-]+$/.test(f) || (s && !/^[a-z0-9-]+$/.test(s))) { return; }
	if (f === 'digital-download') { f = 'digital'; } else if (f === 'unframed-print') { f = 'unframed'; } else if (f.indexOf('framed-') === 0) { frame = f.slice(7); f = 'framed'; } else { return; }
	function pick(name, value) {
		var i = form.querySelector('input[name="' + name + '"][value="' + value + '"]');
		if (!i || i.disabled) { return false; }
		i.checked = true;
		return true;
	}
	if (!pick('f11_format', f)) { return; }
	if (frame) { pick('f11_frame', frame); }
	if (f !== 'digital' && s) { pick('f11_size', s); }
	var e;
	if (typeof Event === 'function') { e = new Event('change', { bubbles: true }); } else { e = document.createEvent('Event'); e.initEvent('change', true, false); }
	form.dispatchEvent(e);
})();
