<?php
/**
 * Emel pembeli dengan gaya yang sama. Empat emel utama:
 *   1. Pesanan disahkan           (WooCommerce "processing": pesanan dengan cetakan)
 *   2. Fail sedia dimuat turun    (WooCommerce "completed" bagi pesanan digital sahaja)
 *   3. Pesanan dihantar + jejak   (WooCommerce "completed" bagi pesanan dengan cetakan)
 *   4. Permintaan ganti diterima  (dihantar bila borang Contact dipilih "My poster arrived damaged")
 * Dan tujuh emel yang jarang dihantar (v0.11.61, Audit Web 6 no. 4): bayar balik, bayaran gagal, menunggu bayaran, pautan bayar / butiran
 * pesanan, nota, pesanan dibatalkan, permintaan batal diterima. Dahulu semuanya memakai teks asal WooCommerce.
 * Templat: woocommerce/emails/ dalam tema ini. Warna dan font ikut token Fable 11 (font sistem dalam emel).
 */
defined( 'ABSPATH' ) || exit;

/** Pesanan tanpa barang yang perlu dipos (digital sahaja). */
function f11_order_is_digital( $order ) {
	return $order instanceof WC_Order && ! f11_order_parts( $order )['prints'];
}

/** Jenis emel "completed": 'files' (digital sahaja) atau 'shipped'. */
function f11_completed_kind( $order ) {
	return f11_order_is_digital( $order ) ? 'files' : 'shipped';
}

// Subjek dan tajuk ikut jenis emel.
add_filter(
	'woocommerce_email_subject_customer_processing_order',
	static function ( $s, $order ) {
		return $order instanceof WC_Order ? sprintf( 'Order #%s confirmed', $order->get_order_number() ) : $s;
	},
	10,
	2
);
add_filter(
	'woocommerce_email_heading_customer_processing_order',
	static function () {
		return 'Thank you. Your order is confirmed.';
	}
);
add_filter(
	'woocommerce_email_subject_customer_completed_order',
	static function ( $s, $order ) {
		if ( ! $order instanceof WC_Order ) {
			return $s;
		}
		return 'files' === f11_completed_kind( $order ) ? sprintf( 'Your files are ready to download (order #%s)', $order->get_order_number() ) : sprintf( 'Your order #%s has shipped', $order->get_order_number() );
	},
	10,
	2
);
add_filter(
	'woocommerce_email_heading_customer_completed_order',
	static function ( $h, $order ) {
		if ( ! $order instanceof WC_Order ) {
			return $h;
		}
		return 'files' === f11_completed_kind( $order ) ? 'Your files are ready to download' : 'Your order is on its way';
	},
	10,
	2
);

// Emel yang jarang dihantar: subjek (%s = nombor pesanan) dan tajuk.
$f11_mails = array(
	'customer_failed_order'    => array( 'Your payment for order #%s didn’t go through', 'Your payment didn’t go through' ),
	'customer_on_hold_order'   => array( 'Order #%s: waiting for your payment to confirm', 'We are waiting for your payment' ),
	'customer_invoice'         => array( 'Order #%s is ready to pay', 'Your order is ready to pay' ),
	'customer_invoice_paid'    => array( 'Details for your order #%s', 'Your order details' ),
	'customer_note'            => array( 'A note about your order #%s', 'A note about your order' ),
	'customer_cancelled_order' => array( 'Your order #%s has been cancelled', 'Your order has been cancelled' ),
);
foreach ( array_keys( $f11_mails ) as $f11_id ) {
	add_filter(
		'woocommerce_email_subject_' . $f11_id,
		static function ( $s, $order ) use ( $f11_id, $f11_mails ) {
			return $order instanceof WC_Order ? sprintf( $f11_mails[ f11_mail_kind( $f11_id, $order ) ][0], $order->get_order_number() ) : $s;
		},
		10,
		2
	);
	add_filter(
		'woocommerce_email_heading_' . $f11_id,
		static function ( $h, $order = null ) use ( $f11_id, $f11_mails ) {
			return $f11_mails[ f11_mail_kind( $f11_id, $order ) ][1];
		},
		10,
		2
	);
}
/** Pautan bayar untuk pesanan yang bayarannya gagal memakai subjek dan tajuk bayaran gagal. */
function f11_mail_kind( $id, $order ) {
	return 'customer_invoice' === $id && $order instanceof WC_Order && $order->has_status( 'failed' ) ? 'customer_failed_order' : $id;
}
add_filter(
	'woocommerce_email_subject_customer_refunded_order',
	static function ( $s, $order, $email = null ) {
		return $order instanceof WC_Order ? sprintf( empty( $email->partial_refund ) ? 'Your order #%s has been refunded' : 'Part of your order #%s has been refunded', $order->get_order_number() ) : $s;
	},
	10,
	3
);
add_filter(
	'woocommerce_email_heading_customer_refunded_order',
	static function ( $h, $order, $email = null ) {
		return empty( $email->partial_refund ) ? 'Your order has been refunded' : 'Part of your order has been refunded';
	},
	10,
	3
);

/* ---------- Kepingan HTML emel (jadual + gaya sebaris, selamat untuk klien emel) ---------- */

function f11_mail_colors() {
	return array( 'ink' => '#17201C', 'sub' => '#57605B', 'line' => '#DDE0DB', 'band' => '#F3F4F1', 'buy' => '#0A7D52' );
}

function f11_mail_font() {
	return "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif";
}

function f11_mail_button( $label, $url, $ghost = false ) {
	$c  = f11_mail_colors();
	$bg = $ghost ? '#ffffff' : $c['ink'];
	$fg = $ghost ? $c['ink'] : '#ffffff';
	return '<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:0"><tr><td bgcolor="' . $bg . '" style="padding:0;border-radius:6px;border:1px solid ' . $c['ink'] . ';"><a href="' . esc_url( $url ) . '" style="display:inline-block;padding:14px 26px;font-family:' . f11_mail_font() . ';font-size:16px;font-weight:600;line-height:1;color:' . $fg . ';text-decoration:none;border-radius:6px;">' . esc_html( $label ) . '</a></td></tr></table>';
}

function f11_mail_h2( $text ) {
	$c = f11_mail_colors();
	return '<h2 style="margin:32px 0 10px;font-family:' . f11_mail_font() . ';font-size:19px;line-height:1.25;font-weight:600;color:' . $c['ink'] . ';">' . esc_html( $text ) . '</h2>';
}

function f11_mail_p( $html, $sub = false ) {
	$c = f11_mail_colors();
	return '<p style="margin:0 0 14px;font-family:' . f11_mail_font() . ';font-size:16px;line-height:1.55;color:' . ( $sub ? $c['sub'] : $c['ink'] ) . ';">' . $html . '</p>';
}

/** Kotak maklumat berbaris (tajuk tebal + satu ayat). $rows: senarai array( tajuk, ayat HTML ). */
function f11_mail_rows( $rows ) {
	$c   = f11_mail_colors();
	$out = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid ' . $c['line'] . ';border-radius:6px;border-collapse:separate;">';
	$i   = 0;
	foreach ( $rows as $r ) {
		$out .= '<tr><td style="padding:13px 16px;' . ( $i ? 'border-top:1px solid ' . $c['line'] . ';' : '' ) . 'font-family:' . f11_mail_font() . ';font-size:15px;line-height:1.45;color:' . $c['sub'] . ';"><strong style="display:block;font-weight:600;color:' . $c['ink'] . ';">' . esc_html( $r[0] ) . '</strong>' . $r[1] . '</td></tr>';
		++$i;
	}
	return $out . '</table>';
}

/**
 * Gambar kecil produk untuk emel sebagai JPEG (v0.11.18). Gambar laman ialah WebP, dan sesetengah aplikasi emel
 * (cth. Outlook desktop) tidak memaparkan WebP. Salinan JPEG 224x280 dibuat sekali di sebelah fail asal
 * (<nama>-email.jpg) dan URL-nya disimpan dalam meta lampiran. Jika gagal, pulang URL WebP seperti dahulu.
 */
function f11_mail_thumb( $id ) {
	$id = (int) $id;
	if ( ! $id ) {
		return '';
	}
	$web = (string) wp_get_attachment_image_url( $id, 'f11_card' );
	$url = (string) get_post_meta( $id, '_f11_mail_jpg', true );
	if ( '' !== $url ) {
		return $url;
	}
	$src = get_attached_file( $id );
	if ( ! $src || ! file_exists( $src ) ) {
		return $web;
	}
	$ed = wp_get_image_editor( $src );
	if ( is_wp_error( $ed ) ) {
		return $web;
	}
	$ed->resize( 224, 280, true );
	$ed->set_quality( 82 );
	$dest = preg_replace( '/\.[a-z0-9]+$/i', '', $src ) . '-email.jpg';
	$res  = $ed->save( $dest, 'image/jpeg' );
	if ( is_wp_error( $res ) || empty( $res['path'] ) || ! file_exists( $res['path'] ) ) {
		return $web;
	}
	$base = wp_get_attachment_url( $id );
	$url  = $base ? trailingslashit( dirname( $base ) ) . basename( $res['path'] ) : '';
	if ( '' === $url ) {
		return $web;
	}
	update_post_meta( $id, '_f11_mail_jpg', $url );
	return $url;
}

/** Senarai item + jumlah. */
function f11_mail_summary( $order ) {
	$c   = f11_mail_colors();
	$ff  = f11_mail_font();
	$out = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;">';
	foreach ( $order->get_items() as $item ) {
		$p   = $item->get_product();
		$img = $p ? f11_mail_thumb( $p->get_image_id() ) : '';
		$out .= '<tr><td width="56" valign="top" style="padding:12px 12px 12px 0;border-bottom:1px solid ' . $c['line'] . ';">' . ( $img ? '<img src="' . esc_url( $img ) . '" width="56" height="70" alt="" style="display:block;margin:0;width:56px;height:70px;border-radius:3px;object-fit:cover;background:' . $c['band'] . ';">' : '' ) . '</td>';
		$out .= '<td valign="top" style="padding:12px 0;border-bottom:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;line-height:1.4;color:' . $c['ink'] . ';"><strong style="font-weight:600;">' . esc_html( f11_item_title( $item ) ) . '</strong><br><span style="font-size:14px;color:' . $c['sub'] . ';">' . esc_html( f11_item_variant( $item ) ) . ( $item->get_quantity() > 1 ? ' × ' . (int) $item->get_quantity() : '' ) . '</span></td>';
		$out .= '<td valign="top" align="right" style="padding:12px 0 12px 12px;border-bottom:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;font-weight:600;white-space:nowrap;color:' . $c['ink'] . ';">' . wp_kses_post( $order->get_formatted_line_subtotal( $item ) ) . '</td></tr>';
	}
	$out .= '</table><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:8px;border-collapse:collapse;">';
	$rows = array( array( 'Subtotal', wc_price( $order->get_subtotal(), array( 'currency' => $order->get_currency() ) ), false ) );
	if ( $order->needs_shipping_address() || (float) $order->get_shipping_total() > 0 ) {
		$rows[] = array( 'Shipping', wc_price( $order->get_shipping_total(), array( 'currency' => $order->get_currency() ) ), false );
	}
	if ( (float) $order->get_total_tax() > 0 ) {
		$rows[] = array( 'Tax', wc_price( $order->get_total_tax(), array( 'currency' => $order->get_currency() ) ), false );
	}
	$rows[] = array( 'Total', wc_price( $order->get_total(), array( 'currency' => $order->get_currency() ) ), true );
	$back   = (float) $order->get_total_refunded();
	if ( $back > 0 ) {
		$rows[] = array( 'Refunded', '-' . wc_price( $back, array( 'currency' => $order->get_currency() ) ), false );
		$rows[] = array( 'Total after refund', wc_price( (float) $order->get_total() - $back, array( 'currency' => $order->get_currency() ) ), true );
	}
	foreach ( $rows as $r ) {
		$st   = $r[2] ? 'padding:12px 0 4px;border-top:1px solid ' . $c['line'] . ';font-size:17px;font-weight:600;color:' . $c['ink'] . ';' : 'padding:4px 0;font-size:15px;color:' . $c['sub'] . ';';
		$out .= '<tr><td style="font-family:' . $ff . ';' . $st . '">' . esc_html( $r[0] ) . '</td><td align="right" style="font-family:' . $ff . ';' . $st . ( $r[2] ? '' : 'color:' . $c['ink'] . ';' ) . '">' . wp_kses_post( $r[1] ) . '</td></tr>';
	}
	return $out . '</table>';
}

/** Butang muat turun: satu baris bagi setiap fail + ZIP + pautan ke halaman "Your downloads". */
function f11_mail_downloads( $order ) {
	$c   = f11_mail_colors();
	$ff  = f11_mail_font();
	$dls = f11_order_downloads( $order );
	if ( ! $dls ) {
		return '';
	}
	$out = '';
	foreach ( $dls as $d ) {
		$out .= '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 14px;border:1px solid ' . $c['line'] . ';border-radius:6px;border-collapse:separate;">';
		$out .= '<tr><td colspan="2" style="padding:14px 16px 10px;font-family:' . $ff . ';font-size:16px;font-weight:600;color:' . $c['ink'] . ';">' . esc_html( $d['title'] ) . '<br><span style="font-size:13.5px;font-weight:400;color:' . $c['sub'] . ';">' . count( $d['files'] ) . ' JPG files, 300 DPI</span></td></tr>';
		$pairs = f11_download_pairs( $d['files'] );
		foreach ( $pairs as $label => $urls ) {
			$l = array();
			foreach ( $urls as $col => $url ) {
				$l[] = '<a href="' . esc_url( $url ) . '" style="font-weight:600;color:' . $c['ink'] . ';text-decoration:underline;">' . esc_html( $col ) . '</a>';
			}
			$out .= '<tr><td style="padding:11px 8px 11px 16px;border-top:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;line-height:1.35;color:' . $c['ink'] . ';">' . esc_html( $label ) . '</td><td align="right" style="padding:11px 16px 11px 8px;border-top:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;white-space:nowrap;">' . implode( ' &nbsp;&nbsp; ', $l ) . '</td></tr>';
		}
		foreach ( $pairs ? array() : $d['files'] as $f ) {
			$out .= '<tr><td style="padding:11px 8px 11px 16px;border-top:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;line-height:1.35;color:' . $c['ink'] . ';">' . esc_html( $f['name'] ) . '</td><td align="right" style="padding:11px 16px 11px 8px;border-top:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;white-space:nowrap;"><a href="' . esc_url( $f['url'] ) . '" style="font-weight:600;color:' . $c['ink'] . ';text-decoration:underline;">Download</a></td></tr>';
		}
		if ( $d['zip'] ) {
			$out .= '<tr><td colspan="2" style="padding:11px 16px 13px;border-top:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;"><a href="' . esc_url( $d['zip'] ) . '" style="font-weight:600;color:' . $c['ink'] . ';text-decoration:underline;">Download all ' . count( $d['files'] ) . ' files as a ZIP</a> <span style="color:' . $c['sub'] . ';">(easier on a computer)</span></td></tr>';
		}
		if ( ! empty( $d['guide'] ) ) {
			$out .= '<tr><td colspan="2" style="padding:11px 16px 13px;border-top:1px solid ' . $c['line'] . ';font-family:' . $ff . ';font-size:15px;color:' . $c['sub'] . ';"><a href="' . esc_url( $d['guide'] ) . '" style="font-weight:600;color:' . $c['ink'] . ';text-decoration:underline;">Printing guide (PDF)</a> shows which file fits your frame.</td></tr>';
		}
		$out .= '</table>';
	}
	return $out;
}

/** Teks pratonton peti masuk. Templat menetapkannya sebelum kepala emel dicetak; kepala emel mengambilnya sekali. */
function f11_mail_pre( $set = null ) {
	static $t = '';
	if ( null !== $set ) {
		$t = (string) $set;
		return '';
	}
	$o = $t;
	$t = '';
	return $o;
}

function f11_mail_link( $label, $url ) {
	$c = f11_mail_colors();
	return '<a href="' . esc_url( $url ) . '" style="font-weight:600;color:' . $c['ink'] . ';text-decoration:underline;">' . esc_html( $label ) . '</a>';
}

/** Alamat pos dalam satu blok. */
function f11_mail_address( $order ) {
	if ( ! $order->needs_shipping_address() || ! $order->get_formatted_shipping_address() ) {
		return '';
	}
	$c = f11_mail_colors();
	return '<p style="margin:18px 0 0;font-family:' . f11_mail_font() . ';font-size:15px;line-height:1.5;color:' . $c['ink'] . ';"><span style="display:block;font-size:13.5px;color:' . $c['sub'] . ';">Shipping to</span>' . wp_kses_post( $order->get_formatted_shipping_address() ) . '</p>';
}

/**
 * Badan emel pesanan. $kind: 'confirmed' (emel 1), 'files' (emel 2) atau 'shipped' (emel 3).
 * Ayat sama dengan halaman "Order received" supaya pembeli membaca janji yang sama di dua tempat.
 */
function f11_mail_order_body( $order, $kind, $sent_to_admin = false, $plain_text = false, $email = null ) {
	$parts = f11_order_parts( $order );
	$no    = $order->get_order_number();
	$dl    = f11_mail_downloads( $order );
	$one   = 1 === count( $parts['prints'] ) && 1 === (int) $parts['prints'][0]->get_quantity();
	$date  = $order->get_date_created() ? $order->get_date_created()->getTimestamp() : time();
	$page  = f11_downloads_url( $order );
	$repl  = array( '30-day promise on every print', 'Damaged, or not happy with it? Tell us within 30 days of delivery and we reprint it or refund it.' );
	// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped

	echo f11_mail_hi( $order );

	if ( 'files' === $kind ) {
		echo f11_mail_p( 'Thank you for your order #' . esc_html( $no ) . '. Your files are ready. Pick the one that matches your frame.' );
		echo $dl;
		echo '<div style="margin:22px 0 10px;">' . f11_mail_button( 'Open your downloads page', $page ) . '</div>';
		echo f11_mail_p( 'That page stays open for this order. Keep this email so you can find your files again.', true );
		echo '<div style="margin-top:22px;">' . f11_mail_rows(
			array(
				array( 'First time printing a download?', 'Print at home, at a print shop or online. ' . f11_mail_link( 'How to print your files', f11_page_link( 'how-to-print' ) ) ),
				array( 'For personal use', 'Print the files for your own home or as a gift. They are not for resale. ' . f11_mail_link( 'Personal use license', f11_page_link( 'license' ) ) ),
				array( 'Problem with a file?', 'Reply to this email and we will fix it.' ),
			)
		) . '</div>';
	} elseif ( 'shipped' === $kind ) {
		$t = f11_order_tracking( $order );
		echo f11_mail_p( 'Your order #' . esc_html( $no ) . ' has shipped.' . ( $t && count( $t['all'] ) > 1 ? ' It comes in ' . count( $t['all'] ) . ' parcels, and they may arrive on different days.' : '' ) );
		if ( $t ) {
			$rows = array();
			$n    = count( $t['all'] );
			foreach ( $t['all'] as $i => $s ) {
				$num    = $s['url'] ? f11_mail_link( $s['number'], $s['url'] ) : esc_html( $s['number'] );
				$rows[] = array( ( $n > 1 ? 'Parcel ' . ( $i + 1 ) . ' of ' . $n . ', shipped' : 'Shipped' ) . ( $s['carrier'] ? ' with ' . $s['carrier'] : '' ), 'Tracking number ' . $num . ( $i === $n - 1 ? '<br>Tracking can take a day or two to show its first update.' : '' ) );
			}
			echo f11_mail_rows( $rows );
			if ( 1 === $n && $t['url'] ) {
				echo '<div style="margin:18px 0 0;">' . f11_mail_button( 'Track your parcel', $t['url'] ) . '</div>';
			}
		} else {
			echo f11_mail_rows( array( array( 'No tracking number for this parcel', 'If it has not arrived ' . ( 'us' === f11_ship_zone( $order->get_shipping_country() ) ? '30 days' : '8 weeks' ) . ' after today, reply to this email and we will look into it.' ) ) );
		}
		echo f11_mail_address( $order );
		echo '<div style="margin-top:22px;">' . f11_mail_rows( array( $repl ) ) . '</div>';
		if ( $parts['digital'] && $dl ) {
			echo f11_mail_h2( 'Your downloads' );
			echo f11_mail_p( 'The files from this order are still on your downloads page.' );
			echo f11_mail_button( 'Open your downloads page', $page, true );
		}
	} else {
		echo f11_mail_p( 'We have your order #' . esc_html( $no ) . '. Here is what happens next.' );
		if ( $parts['digital'] ) {
			echo f11_mail_h2( 'Your downloads' );
			if ( $dl ) {
				echo f11_mail_p( 'Pick the file that matches your frame. ' . f11_mail_link( 'How to print your files', f11_page_link( 'how-to-print' ) ) );
				echo $dl;
			} else {
				echo f11_mail_p( 'Your files unlock as soon as your payment is confirmed. We email the download links.' );
			}
		}
		if ( $parts['prints'] ) {
			$eta = f11_eta_text( $date, f11_order_eta_kind( $order ) );
			echo f11_mail_h2( $one ? 'Your print' : 'Your prints' );
			echo f11_mail_rows(
				array(
					array( $eta ? 'Estimated arrival ' . $eta : 'Printed to order', f11_print_origin( f11_ship_zone( $order->get_shipping_country() ) ) . ' We email your tracking number as soon as it ships.' . ( f11_order_two_parcels( $order ) ? ' ' . F11_TWO_PARCELS : '' ) ),
					array( 'Need to change something?', 'Reply to this email within 12 hours of ordering and we will change or cancel it. After that it may already be printing.' ),
					$repl,
				)
			);
			echo f11_mail_address( $order );
		}
	}

	// v0.11.51: hak batal 14 hari (EU, UK, Norway) + pengesahan kotak fail digital, supaya pembeli menyimpannya dalam emel.
	$hak = f11_hak_url() ? f11_hak_text( $order ) : null;
	if ( $hak ) {
		echo '<div style="margin-top:22px;">' . f11_mail_rows( array( array( $hak[0], esc_html( $hak[1] ) . ' ' . f11_mail_link( 'Withdraw from this order', f11_hak_url() ) ) ) ) . '</div>';
	}
	f11_mail_order_end( $order, $sent_to_admin, $plain_text, $email );
	// phpcs:enable
}

/** Baris sapaan. */
function f11_mail_hi( $order ) {
	$first = trim( (string) $order->get_billing_first_name() );
	return f11_mail_p( $first ? 'Hi ' . esc_html( $first ) . ',' : 'Hi,' );
}

/** Bayaran gagal: ayat, butang ke halaman bayar pesanan (inc/bayar.php) dan bantuan. */
function f11_mail_pay_again( $order ) {
	return f11_mail_p( 'The payment for your order #' . esc_html( $order->get_order_number() ) . ' didn’t go through and nothing was charged. We saved the order, so you can try again.' )
		. '<div style="margin:4px 0 22px;">' . f11_mail_button( 'Try payment again', $order->get_checkout_payment_url() ) . '</div>'
		. f11_mail_rows(
			array(
				array( 'Paying by card?', 'Check the card number and the billing address, or choose PayPal instead. To keep your order private, the page may ask for this email address first.' ),
				array( 'Still not working?', 'Reply to this email and we will help.' ),
			)
		);
}

/** Penutup setiap emel pesanan: ringkasan, cara bayar dan cangkuk WooCommerce. */
function f11_mail_order_end( $order, $sent_to_admin = false, $plain_text = false, $email = null ) {
	// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
	echo f11_mail_h2( 'Order summary' );
	do_action( 'woocommerce_email_before_order_table', $order, $sent_to_admin, $plain_text, $email );
	echo f11_mail_summary( $order );
	if ( $order->get_payment_method_title() ) {
		echo '<p style="margin:10px 0 0;font-family:' . f11_mail_font() . ';font-size:14px;line-height:1.5;color:' . f11_mail_colors()['sub'] . ';">' . ( $order->is_paid() || $order->has_status( 'refunded' ) ? 'Paid with ' : 'Payment method: ' ) . esc_html( wp_strip_all_tags( $order->get_payment_method_title() ) ) . '</p>';
	}
	do_action( 'woocommerce_email_after_order_table', $order, $sent_to_admin, $plain_text, $email );
	do_action( 'woocommerce_email_order_meta', $order, $sent_to_admin, $plain_text, $email );
	// phpcs:enable
}

/** Teks pratonton ikut jenis emel. */
function f11_mail_order_pre( $order, $kind ) {
	$parts = f11_order_parts( $order );
	if ( 'files' === $kind ) {
		return 'Order #' . $order->get_order_number() . ': download links inside.';
	}
	if ( 'shipped' === $kind ) {
		$t = f11_order_tracking( $order );
		return $t ? ( count( $t['all'] ) > 1 ? 'Tracking numbers ' . implode( ', ', wp_list_pluck( $t['all'], 'number' ) ) : 'Tracking number ' . $t['number'] ) : 'Order #' . $order->get_order_number() . ' is on its way.';
	}
	$eta = $parts['prints'] ? f11_eta_text( $order->get_date_created() ? $order->get_date_created()->getTimestamp() : time(), f11_order_eta_kind( $order ) ) : '';
	return 'Order #' . $order->get_order_number() . ( $eta ? ': estimated arrival ' . $eta . '.' : ' is confirmed.' );
}

// Kaki emel lalai WooCommerce ialah "{site_title}<br />{store_address}". Alamat kedai TIDAK dicetak dalam emel pesanan.
add_filter(
	'woocommerce_email_footer_text',
	static function () {
		return '{site_title}';
	}
);

/** Emel 4: permintaan ganti diterima. Dihantar dengan bingkai emel WooCommerce; balasan pergi ke emel kedai. */
function f11_mail_replacement( $to, $name, $order_no = '' ) {
	if ( ! function_exists( 'WC' ) || ! is_email( $to ) ) {
		return false;
	}
	$mailer  = WC()->mailer();
	$first   = trim( (string) strtok( (string) $name, ' ' ) );
	$heading = 'We got your replacement request';
	$subject = $heading . ( $order_no ? ' (order ' . $order_no . ')' : '' );
	ob_start();
	wc_get_template( 'emails/f11-replacement.php', array( 'first_name' => $first, 'order_no' => $order_no, 'email_heading' => $heading ) );
	$body    = ob_get_clean();
	$wrap    = new WC_Email();
	$headers = "Content-Type: text/html\r\n";
	$reply   = f11_brand_email();
	if ( is_email( $reply ) ) {
		$headers .= 'Reply-To: ' . wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES ) . ' <' . $reply . ">\r\n";
	}
	return $mailer->send( $to, $subject, $wrap->style_inline( $body ), $headers );
}
