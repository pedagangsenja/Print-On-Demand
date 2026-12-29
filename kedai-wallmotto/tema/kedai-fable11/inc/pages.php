<?php
/**
 * Halaman maklumat (About hingga Accessibility): senarai halaman, shortcode nilai tunggal, borang Contact.
 * Teks halaman disimpan sebagai kandungan halaman WordPress (boleh diubah dalam admin); nilai yang berubah
 * (kos pos, masa sampai, emel) datang daripada shortcode supaya satu sumber sahaja.
 */
defined( 'ABSPATH' ) || exit;

/** Halaman bantuan ikut kumpulan: slug => tajuk pendek untuk menu sisi dan kaki laman. */
function f11_help_pages() {
	return apply_filters(
		'f11_help_pages',
		array(
			'Orders'             => array(
				'shipping-and-delivery'    => 'Shipping and delivery',
				'returns-and-replacements' => 'Returns and replacements',
				'faq'                      => 'FAQ',
				'contact'                  => 'Contact us',
			),
			'Sizes and printing' => array(
				'size-guide'   => 'Size guide',
				'how-to-print' => 'How to print a download',
				'license'      => 'Personal use license',
			),
			'About'              => array(
				'about'         => 'Our studio',
				'privacy'       => 'Privacy',
				'terms'         => 'Terms',
				'accessibility' => 'Accessibility',
			),
		)
	);
}

function f11_is_help_page() {
	if ( ! is_page() ) {
		return false;
	}
	$slug = get_post_field( 'post_name', get_queried_object_id() );
	foreach ( f11_help_pages() as $list ) {
		if ( isset( $list[ $slug ] ) ) {
			return true;
		}
	}
	return false;
}

/** Menu halaman bantuan (sisi pada desktop, bawah pada telefon). */
function f11_help_nav( $class = 'f11-doc__nav' ) {
	$cur = is_page() ? get_post_field( 'post_name', get_queried_object_id() ) : '';
	$out = '<nav class="' . esc_attr( $class ) . '" aria-label="Help pages">';
	foreach ( f11_help_pages() as $h => $list ) {
		$out .= '<div class="f11-doc__navg"><div class="f11-doc__navh">' . esc_html( $h ) . '</div><ul>';
		foreach ( $list as $slug => $t ) {
			$on   = $slug === $cur;
			$out .= '<li><a href="' . esc_url( f11_page_link( $slug ) ) . '"' . ( $on ? ' aria-current="page"' : '' ) . '>' . esc_html( $t ) . '</a></li>';
		}
		$out .= '</ul></div>';
	}
	return $out . '</nav>';
}

/** "4 to 8 business days" daripada tetapan f11_eta_days (nilai CONTOH sehingga masa pembekal disahkan). */
function f11_eta_days_text( $kind = 'unframed' ) {
	$eta = get_option( 'f11_eta_days' );
	if ( empty( $eta[ $kind ] ) ) {
		return 'about a week';
	}
	return (int) $eta[ $kind ][0] . ' to ' . (int) $eta[ $kind ][1] . ' business days';
}

function f11_sc_ship_table( $atts = array() ) {
	$zone = isset( $atts['zone'] ) && in_array( $atts['zone'], array( 'intl', 'eu' ), true ) ? $atts['zone'] : 'us';
	$t    = f11_ship_table( $zone );
	$cap  = array( 'us' => 'Shipping cost to US addresses by poster size', 'intl' => 'Shipping cost outside the United States by poster size', 'eu' => 'Shipping cost with VAT to the EU, the UK and Norway by poster size' );
	$out  = '<table class="f11-table"><caption class="f11-sr">' . $cap[ $zone ] . '</caption><thead><tr><th scope="col">Poster size</th><th scope="col">First print</th><th scope="col">Each extra print</th></tr></thead><tbody>';
	foreach ( f11_sizes() as $k => $z ) {
		if ( isset( $t['unframed'][ $k ] ) ) {
			$out .= '<tr><th scope="row">' . esc_html( $z['label'] ) . ' in</th><td>' . esc_html( f11_money( $t['unframed'][ $k ] ) ) . '</td><td>' . esc_html( f11_money( f11_ship_extra( $t, $k ) ) ) . '</td></tr>';
		}
	}
	$out .= '<tr><th scope="row">Digital file</th><td>No shipping</td><td>No shipping</td></tr></tbody></table>';
	return $out;
}

function f11_sc_size_table() {
	$out = '<table class="f11-table f11-table--size"><caption class="f11-sr">Poster sizes in inches and centimeters</caption><thead><tr><th scope="col">Size</th><th scope="col">Centimeters</th><th scope="col">Where it works</th></tr></thead><tbody>';
	foreach ( f11_sizes() as $z ) {
		$hint = preg_replace( '/^\S+\s+/', '', $z['hint'] );
		$out .= '<tr><th scope="row">' . esc_html( $z['label'] ) . ' in</th><td>' . esc_html( number_format( $z['w'] * 2.54, 1 ) . ' × ' . number_format( $z['h'] * 2.54, 1 ) ) . ' cm</td><td>' . esc_html( ucfirst( rtrim( $hint, '.' ) ) ) . '</td></tr>';
	}
	return $out . '</tbody></table>';
}

/** Tujuh bentuk dalam pek digital, satu warna = warna design asal (keputusan pemilik 25 Dis 2026; 300 DPI, sRGB). 26 saiz: 6 + 4 + 4 + 4 + 2 + 1 + 5. */
function f11_digital_files() {
	return apply_filters(
		'f11_digital_files',
		array(
			array( '2:3 ratio', '7200 × 10800 px', '4×6, 8×12, 12×18, 16×24, 20×30 and 24×36 in' ),
			array( '3:4 ratio', '5400 × 7200 px', '6×8, 9×12, 12×16 and 18×24 in' ),
			array( '4:5 ratio', '7200 × 9000 px', '4×5, 8×10, 16×20 and 24×30 in' ),
			array( '5:7 ratio', '6000 × 8400 px', '5×7, 10×14 and 20×28 in, and 50×70 cm (19¾×27½ in)' ),
			array( '11:14 ratio', '6600 × 8400 px', '11×14 and 22×28 in' ),
			array( 'US Letter', '2550 × 3300 px', '8.5×11 in' ),
			array( 'A sizes', '7016 × 9933 px', 'A5, A4, A3, A2 and A1' ),
		)
	);
}

function f11_sc_file_table() {
	$out = '<table class="f11-table f11-table--files"><caption class="f11-sr">The seven shapes in every digital download</caption><thead><tr><th scope="col">File</th><th scope="col">Prints at</th><th scope="col">Pixels</th></tr></thead><tbody>';
	foreach ( f11_digital_files() as $f ) {
		$out .= '<tr><th scope="row">' . esc_html( $f[0] ) . '</th><td>' . esc_html( $f[2] ) . '</td><td>' . esc_html( $f[1] ) . '</td></tr>';
	}
	return $out . '</tbody></table>';
}

add_action(
	'init',
	static function () {
		$t = f11_ship_table();
		add_shortcode( 'f11_brand', static function () { return esc_html( get_bloginfo( 'name' ) ); } );
		add_shortcode( 'f11_email', 'f11_sc_email' );
		$ti = f11_ship_table( 'intl' );
		add_shortcode( 'f11_ship_first_i', static function () use ( $ti ) { return esc_html( f11_money( min( $ti['unframed'] ) ) ); } );
		add_shortcode( 'f11_ship_large_i', static function () use ( $ti ) { return esc_html( f11_money( max( $ti['unframed'] ) ) ); } );
		add_shortcode( 'f11_ship_extra_i', static function () use ( $ti ) { return esc_html( f11_money( $ti['extra'] ) ); } );
		$te = f11_ship_table( 'eu' );
		add_shortcode( 'f11_ship_first_e', static function () use ( $te ) { return esc_html( f11_money( min( $te['unframed'] ) ) ); } );
		add_shortcode( 'f11_ship_large_e', static function () use ( $te ) { return esc_html( f11_money( max( $te['unframed'] ) ) ); } );
		add_shortcode( 'f11_ship_extra_e', static function () use ( $te ) { return esc_html( f11_money( $te['extra'] ) ); } );
		add_shortcode( 'f11_eta_i', static function () { return esc_html( f11_eta_weeks_text( 'intl' ) ); } );
		add_shortcode( 'f11_ship_first', static function () use ( $t ) { return esc_html( f11_money( min( $t['unframed'] ) ) ); } );
		add_shortcode( 'f11_ship_large', static function () use ( $t ) { return esc_html( f11_money( max( $t['unframed'] ) ) ); } );
		add_shortcode( 'f11_ship_extra', static function () use ( $t ) { return esc_html( f11_money( $t['extra'] ) ); } );
		add_shortcode( 'f11_ship_two', static function () use ( $t ) { return esc_html( f11_money( min( $t['unframed'] ) + $t['extra'] ) ); } );
		add_shortcode( 'f11_ship_three', static function () use ( $t ) { return esc_html( f11_money( min( $t['unframed'] ) + 2 * $t['extra'] ) ); } );
		add_shortcode( 'f11_eta', static function () { return esc_html( f11_eta_days_text() ); } );
		add_shortcode( 'f11_ship_table', 'f11_sc_ship_table' );
		add_shortcode( 'f11_size_table', 'f11_sc_size_table' );
		add_shortcode( 'f11_file_table', 'f11_sc_file_table' );
		add_shortcode( 'f11_sizechart', static function () { return '<figure class="f11-doc__fig">' . f11_sizechart( 640, '', true, true ) . '<figcaption>All five sizes drawn to scale above a 7 ft sofa.</figcaption></figure>'; } );
		add_shortcode( 'f11_contact_form', 'f11_contact_form' );
		add_shortcode( 'f11_track', 'f11_track_form' );
		add_shortcode(
			'f11_photo',
			static function ( $a ) {
				$a  = shortcode_atts( array( 'file' => '', 'alt' => '' ), $a );
				$id = f11_attachment_by_file( $a['file'] );
				return $id ? '<figure class="f11-doc__photo">' . wp_get_attachment_image( $id, 'large', false, array( 'loading' => 'lazy', 'sizes' => '(min-width: 1024px) 520px, 100vw', 'alt' => $a['alt'] ) ) . '</figure>' : '';
			}
		);
		add_shortcode( 'f11_updated', static function () { return '<p class="f11-doc__date">Last updated ' . esc_html( get_the_modified_date( 'F j, Y' ) ) . '</p>'; } );
	}
);

/* ---------- Semak pesanan (halaman Track your order) ---------- */

/** Status pesanan dalam ayat pembeli. */
function f11_track_status( $order, $parts, $track ) {
	if ( $order->has_status( array( 'pending', 'on-hold' ) ) ) {
		return array( 'Waiting for payment', 'We confirm your order as soon as the payment arrives.' );
	}
	if ( $order->has_status( 'failed' ) ) {
		return array( 'Payment did not go through', 'Nothing was charged. You can order again, or write to us and we will help.' );
	}
	if ( $order->has_status( 'cancelled' ) ) {
		return array( 'Cancelled', 'This order was cancelled.' );
	}
	if ( $order->has_status( 'refunded' ) ) {
		return array( 'Refunded', 'This order was refunded.' );
	}
	if ( $parts['prints'] ) {
		return $track ? array( 'Shipped', 'Your poster is on its way.' ) : ( $order->has_status( 'completed' ) ? array( 'Shipped', 'Your poster has left the printer. The tracking number is in your email.' ) : array( 'Being printed', 'Your poster is in production.' ) );
	}
	return array( 'Ready to download', 'Your files are unlocked.' );
}

/**
 * Alamat IP pelawat untuk had cubaan (v0.11.16).
 * Laman di belakang Cloudflare: alamat yang sampai ke pelayan ialah pelayan Cloudflare (berubah setiap permintaan),
 * jadi had tidak pernah kena. Cloudflare menulis IP sebenar dalam CF-Connecting-IP (pelawat tidak boleh menukarnya).
 */
function f11_client_ip() {
	if ( ! empty( $_SERVER['HTTP_CF_CONNECTING_IP'] ) ) {
		$ip = filter_var( wp_unslash( $_SERVER['HTTP_CF_CONNECTING_IP'] ), FILTER_VALIDATE_IP ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized
		if ( $ip ) {
			return $ip;
		}
	}
	return class_exists( 'WC_Geolocation' ) ? WC_Geolocation::get_ip_address() : ( isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '' );
}

/**
 * Borang semak pesanan untuk pembeli tetamu: nombor pesanan + emel. Tiada akaun diperlukan.
 * Hanya membaca; jawapan salah sama untuk "tiada pesanan" dan "emel tidak padan" supaya nombor pesanan tidak boleh diteka.
 */
function f11_track_form() {
	$num  = isset( $_POST['f11_t_order'] ) ? preg_replace( '/[^0-9]/', '', (string) wp_unslash( $_POST['f11_t_order'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	$mail = isset( $_POST['f11_t_email'] ) ? sanitize_email( wp_unslash( $_POST['f11_t_email'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	$sent = isset( $_POST['f11_t_order'] ); // phpcs:ignore WordPress.Security.NonceVerification
	$bot  = ! empty( $_POST['f11_website'] ); // phpcs:ignore WordPress.Security.NonceVerification
	$order = null;
	// Had cubaan (v0.11.15): 10 semakan sejam bagi setiap alamat IP, supaya nombor pesanan + emel tidak boleh diteka beramai-ramai.
	// IP tidak disimpan, hanya cincangnya. Semakan yang berjaya tidak dikira.
	$slow = false;
	if ( $sent && ! $bot ) {
		$ip   = f11_client_ip();
		$rkey = 'f11_tk_' . substr( md5( wp_salt() . $ip ), 0, 20 );
		$slow = (int) get_transient( $rkey ) >= (int) apply_filters( 'f11_track_limit', 10 );
	}
	if ( $sent && ! $bot && ! $slow && '' !== $num && is_email( $mail ) && function_exists( 'wc_get_order' ) ) {
		$o = wc_get_order( (int) $num );
		if ( $o && is_a( $o, 'WC_Order' ) && 0 === strcasecmp( (string) $o->get_billing_email(), $mail ) ) {
			$order = $o;
		}
	}
	$out = '';
	if ( $order ) {
		$parts = f11_order_parts( $order );
		$track = f11_order_tracking( $order );
		$date  = $order->get_date_created() ? $order->get_date_created()->getTimestamp() : time();
		$st    = f11_track_status( $order, $parts, $track );
		$out  .= '<section class="f11-track" aria-labelledby="f11-track-h"><p class="f11-track__k">Order #' . esc_html( $order->get_order_number() ) . ', placed ' . esc_html( gmdate( 'M j, Y', $date ) ) . '</p>';
		$out  .= '<h2 class="f11-track__h" id="f11-track-h">' . esc_html( $st[0] ) . '</h2><p class="f11-track__d">' . esc_html( $st[1] ) . '</p><div class="f11-tb f11-tb--open">';
		if ( $parts['prints'] && $order->is_paid() ) {
			if ( $track ) {
				$out .= f11_tracking_rows( $track );
			} else {
				$eta  = f11_eta_text( $date, f11_order_eta_kind( $order ) );
				$out .= '<div class="f11-tb__r">' . f11_icon( 'truck', 20 ) . '<div><div class="f11-tb__t">' . ( $eta ? 'Estimated arrival ' . esc_html( $eta ) : 'Printed to order' ) . '</div><div class="f11-tb__d">We email your tracking number as soon as it ships.</div></div></div>';
			}
			if ( f11_order_two_parcels( $order ) && ( ! $track || count( $track['all'] ) < 2 ) ) {
				$out .= '<div class="f11-tb__r">' . f11_icon( 'help', 20 ) . '<div><div class="f11-tb__t">Two parcels</div><div class="f11-tb__d">' . esc_html( F11_TWO_PARCELS ) . '</div></div></div>';
			}
		}
		if ( $parts['digital'] && $order->is_paid() ) {
			$out .= '<div class="f11-tb__r">' . f11_icon( 'download', 20 ) . '<div><div class="f11-tb__t">Your downloads</div><div class="f11-tb__d"><a class="f11-link" href="' . esc_url( f11_downloads_url( $order ) ) . '">Open your download page</a></div></div></div>';
		}
		$out .= '</div><h3 class="f11-track__s">Order summary</h3>' . f11_order_summary_html( $order ) . '</section>';
	}
	$err  = $sent && ! $order;
	if ( $err && ! $bot && ! $slow ) {
		set_transient( $rkey, (int) get_transient( $rkey ) + 1, HOUR_IN_SECONDS );
	}
	$out .= '<form class="f11-form f11-form--track" method="post" action="' . esc_url( f11_page_link( 'track-order' ) ) . '">';
	if ( $order ) {
		$out .= '<p class="f11-track__again">Check another order</p>';
	}
	$out .= $slow ? '<p class="f11-form__err" role="alert">Too many tries from this connection. Please wait an hour and try again, or write to ' . esc_html( f11_brand_email() ) . ' and we will help.</p>' : '<p class="f11-form__err" role="alert"' . ( $err ? '' : ' hidden' ) . '>We can’t find an order with that number and email. Check both in your receipt email, or write to ' . esc_html( f11_brand_email() ) . ' and we will help.</p>';
	$out .= '<div class="f11-form__row"><label for="f11-t-order">Order number</label><input type="text" id="f11-t-order" name="f11_t_order" inputmode="numeric" maxlength="12" autocomplete="off" value="' . esc_attr( $err ? $num : '' ) . '" required><span class="f11-form__hint">For example 1042. It is in your receipt email.</span></div>';
	$out .= '<div class="f11-form__row"><label for="f11-t-email">Email address</label><input type="email" id="f11-t-email" name="f11_t_email" autocomplete="email" inputmode="email" maxlength="120" value="' . esc_attr( $err ? $mail : '' ) . '" required><span class="f11-form__hint">The one you used at checkout.</span></div>';
	$out .= '<div class="f11-form__hp" aria-hidden="true"><label for="f11-t-web">Leave this field empty</label><input type="text" id="f11-t-web" name="f11_website" tabindex="-1" autocomplete="off"></div>';
	$out .= '<button type="submit" class="f11-btn f11-btn--dark">Check order</button></form>';
	return $out;
}

/*
 * Kedai tiada akaun pembeli (checkout tetamu). Halaman My account WooCommerce tidak digayakan,
 * jadi pelawat yang tidak log masuk dihantar ke halaman semak pesanan.
 */
add_action(
	'template_redirect',
	static function () {
		if ( function_exists( 'is_account_page' ) && is_account_page() && ! is_user_logged_in() && ! f11_is_hak_view() ) {
			wp_safe_redirect( f11_page_link( 'track-order' ) );
			exit;
		}
	}
);

/* ---------- Borang Contact ---------- */

/**
 * Pautan emel kedai (v0.11.77). Cloudflare menyorok alamat dalam HTML, tetapi tidak dalam jawapan REST (/wp-json/wp/v2/pages),
 * jadi bot boleh membacanya di situ. Dalam REST, pelawat mendapat pautan borang Contact sahaja.
 */
function f11_sc_email() {
	if ( defined( 'REST_REQUEST' ) && REST_REQUEST && ! current_user_can( 'edit_pages' ) ) {
		return '<a class="f11-link" href="' . esc_url( f11_page_link( 'contact' ) ) . '">our contact form</a>';
	}
	return '<a class="f11-link" href="mailto:' . esc_attr( f11_brand_email() ) . '">' . esc_html( f11_brand_email() ) . '</a>';
}

function f11_contact_topics() {
	return array(
		'before'  => 'A question before I buy',
		'bulk'    => 'A bulk order', // v0.11.71 (pemilik 28 Dis 2026)
		'custom'  => 'A custom order',
		'order'   => 'My order',
		'damaged' => 'My poster arrived damaged',
		'digital' => 'My digital download',
		'other'   => 'Something else',
	);
}

/**
 * v0.11.71: petunjuk di bawah topik "bulk" dan "custom", supaya mesej pertama cukup untuk memberi harga.
 * Tiada diskaun, kuantiti minimum atau janji jenis custom: pemilik belum menetapkannya.
 */
function f11_contact_quote_hints() {
	return array(
		'bulk'   => 'Tell us which posters, the sizes, how many of each and the country they ship to. We email you a price before you pay anything.',
		'custom' => 'Tell us what you have in mind, the size, how many and the country it ships to. We email you to say if we can make it and what it costs, before you pay anything. A custom poster is replaced or refunded only if it arrives damaged or we made a mistake.',
	);
}

/** Pautan ke borang Contact dengan topik sudah dipilih. */
function f11_contact_url( $topic ) {
	$u = f11_page_link( 'contact' );
	return '#' === $u ? $u : add_query_arg( 'topic', $topic, $u );
}

function f11_contact_to() {
	// Peti hello@: app Hostinger Mail di telefon pemilik memberi notifikasi untuk peti ini sahaja; salinan dimajukan ke Gmail (26 Dis 2026).
	return apply_filters( 'f11_contact_to', f11_brand_email() );
}

/**
 * Kunci tapak Cloudflare Turnstile untuk borang Contact (v0.11.14).
 * Guna kunci plugin Simple Cloudflare Turnstile; kosong = plugin tiada atau kunci belum diisi (borang tetap jalan dengan perangkap bot).
 * Sebab: 20 Dis 2026 MailChannels (penapis emel keluar Hostinger) menyekat satu mesej borang sebagai "Spam Content".
 */
function f11_contact_ts_key() {
	if ( ! function_exists( 'cfturnstile_check' ) || ! get_option( 'cfturnstile_secret' ) ) {
		return '';
	}
	return (string) apply_filters( 'f11_contact_ts_key', sanitize_text_field( (string) get_option( 'cfturnstile_key' ) ) );
}

/** Bilangan pautan web dalam teks (http, https, www). */
function f11_contact_links( $text ) {
	return (int) preg_match_all( '~(?:https?://|www\.)\S+~i', (string) $text );
}

/**
 * Mesej umpan tanpa soalan (v0.11.77), cth. "Hi is anyone available to response now?": pendek dan hanya salam atau "ada orang?".
 * Penghantar diminta menulis soalannya; tiada mesej dibuang senyap. Mesej dengan nombor pesanan tidak disekat.
 */
function f11_contact_vague( $msg, $ord ) {
	if ( '' !== $ord || mb_strlen( $msg ) > 90 ) {
		return false;
	}
	$t = ' ' . trim( preg_replace( '/[^a-z0-9]+/', ' ', strtolower( str_replace( array( "'", '’' ), '', $msg ) ) ) ) . ' ';
	if ( '  ' === $t ) {
		return false; // Bahasa bukan Latin: jangan teka.
	}
	$t = preg_replace( '/ (?:is|are|am|any|anyone|anybody|someone|somebody|there|here|you|available|online|active|open|to|for|a|the|response|respond|reply|chat|talk|speak|assist|help|me|now|today|right|please|pls|can|could|may|i|we|with|hi|hii|hello|helo|hey|dear|sir|madam|maam|team|good|morning|afternoon|evening|day|how|doing|test|testing|this|store|shop|website|owner)(?= )/', '', $t );
	return '' === trim( $t );
}

/** Ciri tawaran servis kepada kedai (SEO, trafik, iklan). Mesej TETAP dihantar, cuma ditanda dalam subjek. */
function f11_contact_pitch( $msg ) {
	return (bool) preg_match( '/\b(?:seo|backlinks?|guest posts?|(?:first|1st) page of google|google rankings?|rank(?:ing)? (?:higher|your)|(?:increase|boost|grow|drive) (?:your |more )?(?:website |store |shop |online )?(?:sales|traffic|revenue)|website (?:traffic|redesign|audit)|web design services|lead generation|(?:shopify|woocommerce|wordpress) (?:expert|developer)|digital marketing|marketing agency|your store (?:has|have) (?:potential|issues))\b/i', $msg );
}

function f11_contact_form() {
	$sent = isset( $_GET['sent'] ); // phpcs:ignore WordPress.Security.NonceVerification
	$err  = isset( $_GET['err'] ); // phpcs:ignore WordPress.Security.NonceVerification
	$pick = isset( $_GET['topic'] ) ? sanitize_key( wp_unslash( $_GET['topic'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	$out  = '<div class="f11-form__ok" id="f11-contact-ok" role="status"' . ( $sent ? '' : ' hidden' ) . '>' . f11_icon( 'check', 22, '2' ) . '<div><strong>Thanks, your message is with us.</strong><span>We aim to reply within 24 hours, to the email address you gave.</span></div></div>';
	$out .= '<form class="f11-form" id="f11-contact" method="post" action="' . esc_url( admin_url( 'admin-post.php' ) ) . '" data-f11-contact="' . esc_url( rest_url( 'f11/v1/contact' ) ) . '"' . ( $sent ? ' hidden' : '' ) . ' novalidate>';
	$out .= '<input type="hidden" name="action" value="f11_contact">';
	$fail = $err && 'send' === sanitize_key( wp_unslash( $_GET['err'] ) ); // phpcs:ignore WordPress.Security.NonceVerification
	$out .= '<p class="f11-form__err" role="alert" data-f11-err data-f11-m="' . esc_attr( base64_encode( f11_brand_email() ) ) . '"' . ( $err ? '' : ' hidden' ) . '>' . ( $fail ? 'Your message could not be sent. Please email us at ' . esc_html( f11_brand_email() ) . '.' : 'Please check the highlighted fields and send again.' ) . '</p>';
	$out .= '<div class="f11-form__row"><label for="f11-c-name">Your name</label><input type="text" id="f11-c-name" name="f11_name" autocomplete="name" maxlength="80" required></div>';
	$out .= '<div class="f11-form__row"><label for="f11-c-email">Email address</label><input type="email" id="f11-c-email" name="f11_email" autocomplete="email" maxlength="120" inputmode="email" required><span class="f11-form__hint">We reply to this address.</span></div>';
	$out .= '<div class="f11-form__row"><label for="f11-c-topic">What is it about?</label><select id="f11-c-topic" name="f11_topic" required>';
	foreach ( f11_contact_topics() as $k => $t ) {
		$out .= '<option value="' . esc_attr( $k ) . '"' . selected( $pick, $k, false ) . '>' . esc_html( $t ) . '</option>';
	}
	$out  .= '</select>';
	$quote = f11_contact_quote_hints();
	foreach ( $quote as $k => $t ) {
		$out .= '<span class="f11-form__hint" data-f11-quote="' . esc_attr( $k ) . '"' . ( $k === $pick ? '' : ' hidden' ) . '>' . esc_html( $t ) . '</span>';
	}
	$out .= '</div>';
	// Bulk dan custom belum ada nombor pesanan: medan itu disorok.
	$out .= '<div class="f11-form__row" data-f11-orderrow' . ( isset( $quote[ $pick ] ) ? ' hidden' : '' ) . '><label for="f11-c-order">Order number <span class="f11-form__opt">(optional)</span></label><input type="text" id="f11-c-order" name="f11_order" inputmode="numeric" maxlength="20" autocomplete="off"><span class="f11-form__hint">It is in your order email, for example #1042.</span></div>';
	$out .= '<div class="f11-form__row"><label for="f11-c-msg">Message</label><textarea id="f11-c-msg" name="f11_message" rows="6" maxlength="3000" required></textarea><span class="f11-form__hint" data-f11-damaged hidden>For a damaged poster, send this form first. We reply by email, and you can attach your photo to that reply.</span></div>';
	$out .= '<div class="f11-form__hp" aria-hidden="true"><label for="f11-c-web">Leave this field empty</label><input type="text" id="f11-c-web" name="f11_website" tabindex="-1" autocomplete="off"></div>';
	$ts = f11_contact_ts_key();
	if ( '' !== $ts ) {
		// Widget Turnstile (lukisan automatik): skrip Cloudflare menambah medan cf-turnstile-response ke dalam borang.
		wp_enqueue_script( 'f11-turnstile', 'https://challenges.cloudflare.com/turnstile/v0/api.js', array(), null, array( 'strategy' => 'defer', 'in_footer' => true ) ); // phpcs:ignore WordPress.WP.EnqueuedResourceParameters.MissingVersion
		$out .= '<div class="f11-form__row f11-form__ts"><div class="cf-turnstile" data-sitekey="' . esc_attr( $ts ) . '" data-action="contact" data-size="flexible" data-theme="light"></div></div>';
	}
	$out .= '<button type="submit" class="f11-btn f11-btn--dark">Send message</button>';
	$out .= '</form>';
	return $out;
}

/** Hantar emel borang Contact. Dipakai oleh borang dan semakan berkala (inc/semak.php), supaya semakan menguji laluan yang sama. */
function f11_contact_mail( $name, $email, $topic, $ord, $msg ) {
	$brand = wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES );
	$host  = wp_parse_url( home_url( '/' ), PHP_URL_HOST );
	$body  = "New message from the Contact form on $host.\nReply to this email to answer the customer.\n\n"
		. "Topic: $topic\nName: $name\nEmail: $email\nOrder: " . ( $ord ? $ord : '-' ) . "\n\n"
		. "Message:\n$msg\n\n-- \nSent by the $brand website contact form.\n";
	$rname = trim( preg_replace( '/[",;:<>\\\\]+/', ' ', $name ) );
	$subj  = '[' . $brand . '] Contact form: ' . $topic . ( $ord ? ' (order ' . $ord . ')' : '' );
	if ( f11_contact_pitch( $msg ) ) {
		$subj = '[Possible sales pitch] ' . $subj;
	}
	return (bool) wp_mail( f11_contact_to(), $subj, $body, array( 'Content-Type: text/plain; charset=UTF-8', 'Reply-To: ' . $rname . ' <' . $email . '>' ) );
}

/** Semak dan hantar mesej. Pulangkan true atau senarai medan yang salah. */
function f11_contact_handle( $in ) {
	$name  = isset( $in['f11_name'] ) ? sanitize_text_field( wp_unslash( $in['f11_name'] ) ) : '';
	$email = isset( $in['f11_email'] ) ? sanitize_email( wp_unslash( $in['f11_email'] ) ) : '';
	$topic = isset( $in['f11_topic'] ) ? sanitize_key( wp_unslash( $in['f11_topic'] ) ) : '';
	$ord   = isset( $in['f11_order'] ) ? preg_replace( '/[^0-9A-Za-z#-]/', '', (string) wp_unslash( $in['f11_order'] ) ) : '';
	$msg   = isset( $in['f11_message'] ) ? sanitize_textarea_field( wp_unslash( $in['f11_message'] ) ) : '';
	if ( ! empty( $in['f11_website'] ) ) {
		return true; // Bot: pura-pura berjaya, tiada emel dihantar.
	}
	$topics = f11_contact_topics();
	$bad    = array();
	if ( '' === $name || mb_strlen( $name ) > 80 ) {
		$bad[] = 'f11_name';
	}
	if ( ! is_email( $email ) ) {
		$bad[] = 'f11_email';
	}
	if ( ! isset( $topics[ $topic ] ) ) {
		$bad[] = 'f11_topic';
	}
	if ( mb_strlen( $msg ) < 5 || mb_strlen( $msg ) > 3000 ) {
		$bad[] = 'f11_message';
	}
	if ( $bad ) {
		return $bad;
	}
	if ( f11_contact_vague( $msg, $ord ) ) {
		return array( 'f11_message', 'vague' );
	}
	// Mesej berisi banyak pautan = ciri utama spam bot: pura-pura berjaya, tiada emel (elak MailChannels sekat hello@).
	if ( f11_contact_links( $msg . ' ' . $name ) > 2 ) {
		return true;
	}
	if ( '' !== f11_contact_ts_key() ) {
		$tok = isset( $in['cf-turnstile-response'] ) ? sanitize_text_field( wp_unslash( $in['cf-turnstile-response'] ) ) : '';
		$chk = '' === $tok ? array( 'success' => false ) : cfturnstile_check( $tok, 'f11-contact' );
		if ( empty( $chk['success'] ) ) {
			return array( 'captcha' );
		}
	}
	// Had: 3 mesej sejam bagi setiap alamat IP (IP tidak disimpan, hanya cincangnya).
	$ip  = f11_client_ip();
	$key = 'f11_ct_' . substr( md5( wp_salt() . $ip ), 0, 20 );
	$n   = (int) get_transient( $key );
	if ( $n >= 3 ) {
		return array( 'rate' );
	}
	set_transient( $key, $n + 1, HOUR_IN_SECONDS );

	$sent = f11_contact_mail( $name, $email, $topics[ $topic ], $ord, $msg );
	if ( ! $sent ) {
		return array( 'send' ); // Mesej tidak keluar: beritahu pembeli, jangan pura-pura berjaya.
	}
	if ( 'damaged' === $topic && function_exists( 'f11_mail_replacement' ) ) {
		f11_mail_replacement( $email, $name, $ord );
	}
	return true;
}

add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'f11/v1',
			'/contact',
			array(
				'methods'             => 'POST',
				'permission_callback' => '__return_true',
				'callback'            => static function ( WP_REST_Request $req ) {
					$r = f11_contact_handle( $req->get_params() );
					if ( true === $r ) {
						return rest_ensure_response( array( 'ok' => true ) );
					}
					return new WP_REST_Response( array( 'ok' => false, 'fields' => $r ), in_array( 'rate', $r, true ) ? 429 : ( in_array( 'send', $r, true ) ? 500 : 400 ) );
				},
			)
		);
	}
);

// Sandaran tanpa skrip: borang dihantar terus dan pelayar dibawa balik ke halaman Contact.
function f11_contact_post() {
	$r    = f11_contact_handle( $_POST ); // phpcs:ignore WordPress.Security.NonceVerification
	$back = f11_page_link( 'contact' );
	$err  = true === $r ? '' : ( in_array( 'send', $r, true ) || in_array( 'rate', $r, true ) ? 'send' : '1' );
	wp_safe_redirect( add_query_arg( true === $r ? 'sent' : 'err', true === $r ? '1' : $err, '#' === $back ? home_url( '/' ) : $back ) . '#f11-contact-ok' );
	exit;
}
add_action( 'admin_post_nopriv_f11_contact', 'f11_contact_post' );
add_action( 'admin_post_f11_contact', 'f11_contact_post' );

// Semua carian di laman ini ialah carian poster (kedai tanpa blog): "?s=kata" dilayan seperti "?s=kata&post_type=product",
// supaya halaman senarai tema ini yang dipakai, bukan halaman carian blog.
add_filter(
	'request',
	static function ( $qv ) {
		if ( ! is_admin() && isset( $qv['s'] ) && empty( $qv['post_type'] ) ) {
			$qv['post_type'] = 'product';
		}
		return $qv;
	}
);
