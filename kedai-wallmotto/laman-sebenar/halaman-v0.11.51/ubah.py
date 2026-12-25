# Ayat halaman v0.11.51 (Audit Web 5 no. 2, 4, 5, 6, 8, 9). Baca halaman live, tukar ayat, simpan <id>.html
import json,os,subprocess,sys
O='/tmp/aud/hal'; S='/mnt/project-files/kedai-web/audit-web-5/sandaran'
EU='EU, the UK and Norway'
R={
10:[('Outside the US, your country may charge import duties or taxes on delivery.','For the EU, the UK and Norway, shipping includes VAT. Other countries may charge import duties or taxes on delivery.'),
 ('<!-- wp:woocommerce/checkout-additional-information-block -->','<!-- wp:woocommerce/checkout-additional-information-block {"title":"Your digital files","showStepNumber":false} -->'),
 ('"text":"By paying you agree','"text":"Prices are in US dollars. By paying you agree')],
185:[('<div><dt>Outside the US</dt><dd>[f11_ship_first_i] for the first print, from [f11_ship_extra_i] for each extra print</dd></div>\n<div><dt>EU, UK and Norway</dt><dd>[f11_ship_first_e] for the first print, VAT included</dd></div>',
      '<div><dt>EU, UK and Norway</dt><dd>[f11_ship_first_e] for the first print, VAT included</dd></div>\n<div><dt>Other countries</dt><dd>[f11_ship_first_i] for the first print, from [f11_ship_extra_i] for each extra print</dd></div>'),
 ('<h3>Outside the United States</h3>\n[f11_ship_table zone="intl"]\n<h3>To the EU, the UK and Norway (VAT included)</h3>\n[f11_ship_table zone="eu"]\n<p>For these countries the shipping price already includes the VAT on your order, which our print partner pays in advance.</p>',
  '<h3>To the EU, the UK and Norway (VAT included)</h3>\n[f11_ship_table zone="eu"]\n<p>For these countries the shipping price already includes the VAT on your order, which our print partner pays in advance.</p>\n<h3>To all other countries</h3>\n[f11_ship_table zone="intl"]'),
 ('is [f11_ship_large] in the US and [f11_ship_large_i] elsewhere.</p>','is [f11_ship_large] in the US, [f11_ship_large_e] in the EU, the UK and Norway, and [f11_ship_large_i] elsewhere. All prices are in US dollars.</p>'),
 ('<p>We email your tracking number as soon as your order ships.</p>','<p>We email your tracking number as soon as your order ships. In the US, a 24×36 is made at a different print shop from our other sizes. If you order one together with a smaller size, you get two parcels, each with its own tracking number, and they may arrive on different days. You still pay shipping once.</p>')],
186:[('<div><dt>Digital downloads</dt><dd>Not refundable</dd></div>','<div><dt>Digital downloads</dt><dd>Not refundable</dd></div>\n<div><dt>EU, UK and Norway</dt><dd><a class="f11-link" href="#withdraw">14 days to withdraw</a>, shipping refunded too</dd></div>'),
 ('The original shipping cost is not refunded.</li>','The original shipping cost is not refunded, unless you <a class="f11-link" href="#withdraw">withdraw within 14 days in the EU, the UK or Norway</a>.</li>'),
 ('<h2 id="digital">Digital downloads</h2>','''<h2 id="withdraw">EU, UK and Norway: your 14-day right to withdraw</h2>
<p>If your order goes to a country in the EU, the UK, Norway, Iceland or Liechtenstein, you can withdraw from it without giving a reason. This right comes from the law and is separate from our 30-day promise.</p>
<ul>
<li><strong>Printed posters.</strong> You can withdraw from the day you order until 14 days after the day your poster arrives. We refund the poster and the standard shipping you paid. You don’t need to send the poster back.</li>
<li><strong>Digital downloads.</strong> At checkout you ask us to deliver the files right away and agree that the right to withdraw ends when the download starts.</li>
<li><strong>How to do it.</strong> Use the <a class="f11-link" href="/my-account/withdraw-order/">withdrawal form</a>, or write to [f11_email] with your name and order number. We email you a confirmation, and refund you within 14 days through the payment method you used.</li>
</ul>

<h2 id="digital">Digital downloads</h2>'''),
 ('If tracking shows no movement, or your order has not arrived 30 days after it shipped, write to us with your order number.','Write to us with your order number if tracking shows no movement, or if your order has not arrived 30 days after it shipped to a US address, or 8 weeks after it shipped to any other country.')],
187:[('Outside the US, the first print ships for [f11_ship_first_i], or [f11_ship_large_i] for a 24×36. Your cart','To the EU, the UK and Norway, the first print ships for [f11_ship_first_e], or [f11_ship_large_e] for a 24×36, with VAT included. To other countries, it ships for [f11_ship_first_i], or [f11_ship_large_i] for a 24×36. Your cart'),
 ('<p>Not in the US. Outside the US, your country may charge import duties or taxes when the poster arrives. They are not included in our prices and are paid by the person receiving the parcel.</p>','<p>Not in the US. For the EU, the UK and Norway, VAT is already included in the shipping price, so it is normally not charged again on delivery. Other countries may charge import duties or taxes when the poster arrives. Those are not included in our prices and are paid by the person receiving the parcel.</p>'),
 ('<p>Yes. We email your tracking number as soon as your order ships.</p>','<p>Yes. We email your tracking number as soon as your order ships, and you can look it up on <a class="f11-link" href="/track-order/">Track your order</a>. In the US, a 24×36 ordered with a smaller size ships as two parcels, each with its own tracking number.</p>'),
 ('Payments are processed by PayPal, and we never see or store your card number.</p>','Payments are processed by PayPal, and we never see or store your card number. All prices are in US dollars. If your card uses another currency, PayPal or your bank converts the amount.</p>'),
 ('is replaced for free. See <a class="f11-link" href="/returns-and-replacements/">Returns and replacements</a>.</p>','is replaced for free. In the EU, the UK and Norway you also have a <a class="f11-link" href="/returns-and-replacements/#withdraw">14-day right to withdraw</a>. See <a class="f11-link" href="/returns-and-replacements/">Returns and replacements</a>.</p>')],
191:[('<li>To keep the records that tax and accounting rules require.</li>\n</ul>','''<li>To keep the records that tax and accounting rules require.</li>
</ul>

<h2 id="legal">Our legal reasons (EU and UK)</h2>
<p>If you live in the EU, the UK, Norway, Iceland or Liechtenstein, the law asks us to name the legal reason for each use:</p>
<ul>
<li><strong>Contract:</strong> taking payment, making and sending your order, and answering questions about it.</li>
<li><strong>Legal duty:</strong> keeping tax and accounting records, and handling withdrawals and refunds.</li>
<li><strong>Our legitimate interest:</strong> keeping the site secure, preventing fraud, and answering general questions.</li>
<li><strong>Your consent:</strong> measurement tools and marketing email. You can withdraw your consent at any time.</li>
</ul>'''),
 ('<li><strong>Our hosting and email providers</strong> store order data and deliver our emails.</li>\n</ul>','<li><strong>Our hosting and email providers</strong> store order data and deliver our emails.</li>\n<li><strong>Cloudflare</strong> carries and protects the traffic to this site. It sees technical data such as your IP address, and its Turnstile check keeps spam out of our contact form.</li>\n<li><strong>Google and Microsoft</strong> receive measurement data, only if you allow it. See “Cookies and measurement” below.</li>\n</ul>'),
 ('<h2 id="cookies">Cookies and measurement</h2>','''<h2 id="abroad">Where your data goes</h2>
<p>We run the shop from Malaysia, and several of our providers, such as PayPal, our print partner, Cloudflare, Google and Microsoft, work in the United States and other countries. Your information is therefore handled outside your own country, where privacy law may be different. For data from the EU and the UK, these transfers are needed to carry out your order, or are covered by safeguards in the provider’s own terms, such as the European Commission’s standard contractual clauses.</p>

<h2 id="cookies">Cookies and measurement</h2>'''),
 ('ask us to correct it, or ask us to delete it. Write to','ask us to correct it, or ask us to delete it. You can also object to how we use it, ask us to limit that use, or ask for your data in a file you can move to another service. If you gave us your consent, you can withdraw it at any time. Write to'),
 ('that the law requires us to keep, such as invoices.</p>','that the law requires us to keep, such as invoices.</p>\n<p>If you think we have handled your information wrongly, please tell us first so we can put it right. You also have the right to complain to the data protection authority in your country.</p>')],
192:[('Outside the US, import duties and taxes charged by your country are not included in our prices and are your responsibility.</li>','For the EU, the UK and Norway, the shipping price includes VAT. For all other countries outside the US, import duties and taxes charged by your country are not included in our prices and are your responsibility.</li>'),
 ('and digital downloads are not refundable.</p>','and digital downloads are not refundable.</p>\n<p>If your order goes to the EU, the UK, Norway, Iceland or Liechtenstein, you can also withdraw from a printed poster until 14 days after it arrives, without giving a reason, and we refund the poster and the standard shipping. For digital downloads, you agree at checkout that this right ends when the download starts. <a class="f11-link" href="/returns-and-replacements/#withdraw">How to withdraw</a>.</p>')],
}
for i,rs in R.items():
    c=json.load(open(f'{S}/halaman-{i}.json'))['content']['raw']
    for a,b in rs:
        assert c.count(a)==1,(i,a[:70],c.count(a)); c=c.replace(a,b)
    assert '—' not in c
    open(f'{O}/{i}.html','w').write(c); print(i,len(c))
