<?php
/**
 * Plugin Name: Wallmotto Pin Publisher
 * Description: Connects wallmotto.com to Pinterest (API v5, OAuth) and publishes queued product Pins on a daily schedule.
 * Version: 0.7.0
 * Author: Wallmotto
 * Requires at least: 6.4
 * Requires PHP: 8.0
 * License: GPL-2.0-or-later
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'WMPP_VER', '0.7.0' );
define( 'WMPP_MAX_DAY', 30 ); // hard daily cap, whatever the settings say
define( 'WMPP_OPT', 'wmpp_settings' );
define( 'WMPP_TOK', 'wmpp_token' );
define( 'WMPP_Q', 'wmpp_queue' );
define( 'WMPP_LOG', 'wmpp_log' );
define( 'WMPP_DONE', 'wmpp_done' );
define( 'WMPP_SCOPES', 'boards:read,boards:write,pins:read,pins:write,user_accounts:read' );

/* ---------- settings + storage ---------- */

function wmpp_settings() {
	$d = array(
		'app_id'        => '',
		'app_secret'    => '',
		'mode'          => 'sandbox', // sandbox (Trial) | production (Standard)
		'sandbox_token' => '',
		'enabled'       => 0,
		'per_day'       => 1,
		'start_hour'    => 9, // site timezone; 9 AM MYT = 8 PM US Eastern
		'window_hours'  => 12,
		'vary_day'      => 1, // change the number of Pins a little from day to day (never above per_day)
		'spread'        => 'random', // even | random (posting times)
		'order'         => 'queue', // queue | random (which Pin goes next)
		'alert_email'   => '',
		'url_week_max'  => 2, // max Pins per product URL in 7 days (spam guard)
		'auto_add'      => 0, // queue a product's images when it is first published
		'image_match'   => '-pin-', // only product images whose file name contains this (2:3 Pin images)
		'board_map'     => array(), // product_cat term id => board id
		'default_board' => '',
		'title_tpl'     => "{category} Wall Art: {title} Poster\n{title} Poster | Typography Wall Art\n{title} | Printable Quote Wall Art\n{category} Wall Decor: {title} Print\n{title} | Minimalist Quote Poster\n{category} Room Decor Idea: {title}\n{title} | Black and White Typography Print",
		'desc_tpl'      => "{short} Choose a printed poster in 5 sizes or a digital download you print yourself. The frame is not included.\n{short} {category} wall art from Wallmotto: a matte printed poster, or print-ready digital files for 26 sizes. Frame not included.\n{short} Order the printed poster or download the files and print them yourself. The frame is shown for illustration only.\n{short} A typography poster for your wall, from {price}. Printed poster or digital download, frame not included.",
		'ramp_on'       => 0, // raise per_day automatically
		'ramp_step'     => 1,
		'ramp_days'     => 7,
		'ramp_max'      => 10,
		'ai_default'    => 1, // label new Pins as AI modified (mockup rooms may be AI generated)
		'pause_after'   => 3, // consecutive Pinterest errors before auto publish switches off
	);
	$o = (array) get_option( WMPP_OPT, array() );
	foreach ( array( 'title_tpl', 'desc_tpl' ) as $k ) { // templates saved by 0.6.0 and older still promised framed prints
		if ( isset( $o[ $k ] ) && '' !== wmpp_format_error( $o[ $k ] ) ) {
			unset( $o[ $k ] );
		}
	}
	$s             = array_merge( $d, $o );
	$s['per_day']  = min( WMPP_MAX_DAY, (int) $s['per_day'] );
	$s['ramp_max'] = min( WMPP_MAX_DAY, (int) $s['ramp_max'] );
	return $s;
}

function wmpp_save_settings( $in ) {
	$s = wmpp_settings();
	if ( isset( $in['window_hours'] ) ) {
		$s['window_hours'] = max( 1, min( 24, (int) $in['window_hours'] ) );
	}
	foreach ( array( 'app_id', 'mode', 'alert_email', 'spread', 'order' ) as $k ) {
		if ( isset( $in[ $k ] ) ) {
			$s[ $k ] = sanitize_text_field( $in[ $k ] );
		}
	}
	foreach ( array( 'app_secret', 'sandbox_token' ) as $k ) { // write-only: blank keeps old value
		if ( isset( $in[ $k ] ) && '' !== trim( $in[ $k ] ) ) {
			$s[ $k ] = trim( sanitize_text_field( $in[ $k ] ) );
		}
	}
	if ( isset( $in['enabled'] ) ) {
		$s['enabled'] = (int) ! empty( $in['enabled'] );
	}
	if ( isset( $in['per_day'] ) ) {
		$s['per_day'] = max( 1, min( WMPP_MAX_DAY, (int) $in['per_day'] ) );
	}
	if ( isset( $in['url_week_max'] ) ) {
		$s['url_week_max'] = max( 1, min( 7, (int) $in['url_week_max'] ) );
	}
	if ( isset( $in['start_hour'] ) ) {
		$s['start_hour'] = max( 0, min( 23, (int) $in['start_hour'] ) );
	}
	foreach ( array( 'auto_add', 'ramp_on', 'ai_default', 'vary_day' ) as $k ) {
		if ( isset( $in[ $k ] ) ) {
			$s[ $k ] = (int) ! empty( $in[ $k ] );
		}
	}
	foreach ( array( 'ramp_step' => 50, 'ramp_days' => 60, 'ramp_max' => WMPP_MAX_DAY, 'pause_after' => 20 ) as $k => $mx ) {
		if ( isset( $in[ $k ] ) ) {
			$s[ $k ] = max( 1, min( $mx, (int) $in[ $k ] ) );
		}
	}
	foreach ( array( 'image_match', 'default_board' ) as $k ) {
		if ( isset( $in[ $k ] ) ) {
			$s[ $k ] = sanitize_text_field( $in[ $k ] );
		}
	}
	foreach ( array( 'title_tpl', 'desc_tpl' ) as $k ) {
		if ( isset( $in[ $k ] ) && '' !== trim( $in[ $k ] ) ) {
			$s[ $k ] = sanitize_textarea_field( $in[ $k ] );
		}
	}
	if ( isset( $in['board_map'] ) && is_array( $in['board_map'] ) ) {
		$s['board_map'] = array();
		foreach ( $in['board_map'] as $tid => $bid ) {
			if ( '' !== trim( (string) $bid ) ) {
				$s['board_map'][ (int) $tid ] = sanitize_text_field( $bid );
			}
		}
	}
	if ( $s['ramp_on'] && ! get_option( 'wmpp_ramp_last' ) ) {
		update_option( 'wmpp_ramp_last', time(), false );
	}
	if ( ! $s['ramp_on'] ) {
		delete_option( 'wmpp_ramp_last' );
	}
	$s['spread'] = 'random' === $s['spread'] ? 'random' : 'even';
	$s['order']  = 'random' === $s['order'] ? 'random' : 'queue';
	$s['mode'] = in_array( $s['mode'], array( 'sandbox', 'production' ), true ) ? $s['mode'] : 'sandbox';
	update_option( WMPP_OPT, $s, false );
	return $s;
}

function wmpp_log( $msg, $ok = true ) {
	$l = (array) get_option( WMPP_LOG, array() );
	array_unshift( $l, array( 't' => current_time( 'mysql' ), 'ok' => $ok ? 1 : 0, 'm' => $msg ) );
	update_option( WMPP_LOG, array_slice( $l, 0, 200 ), false );
}

function wmpp_redirect_uri() {
	return home_url( '/' );
}

function wmpp_api_base( $for_pins = false ) {
	$s = wmpp_settings();
	if ( $for_pins && 'sandbox' === $s['mode'] ) {
		return 'https://api-sandbox.pinterest.com/v5';
	}
	return 'https://api.pinterest.com/v5';
}

/* ---------- OAuth ---------- */

function wmpp_token_request( $body ) {
	$s = wmpp_settings();
	if ( ! $s['app_id'] || ! $s['app_secret'] ) {
		return new WP_Error( 'wmpp', 'App ID / App secret missing' );
	}
	$r = wp_remote_post(
		'https://api.pinterest.com/v5/oauth/token',
		array(
			'timeout' => 30,
			'headers' => array( 'Authorization' => 'Basic ' . base64_encode( $s['app_id'] . ':' . $s['app_secret'] ) ),
			'body'    => $body,
		)
	);
	if ( is_wp_error( $r ) ) {
		return $r;
	}
	$j = json_decode( wp_remote_retrieve_body( $r ), true );
	if ( 200 !== wp_remote_retrieve_response_code( $r ) || empty( $j['access_token'] ) ) {
		return new WP_Error( 'wmpp', 'Token error ' . wp_remote_retrieve_response_code( $r ) . ': ' . substr( wp_remote_retrieve_body( $r ), 0, 200 ) );
	}
	return $j;
}

function wmpp_store_token( $j, $old = array() ) {
	$now = time();
	$t   = array(
		'access_token'       => $j['access_token'],
		'expires_at'         => $now + (int) ( $j['expires_in'] ?? 2592000 ),
		'scope'              => $j['scope'] ?? ( $old['scope'] ?? '' ),
		'refresh_token'      => $j['refresh_token'] ?? ( $old['refresh_token'] ?? '' ),
		'refresh_expires_at' => isset( $j['refresh_token'] ) ? $now + (int) ( $j['refresh_token_expires_in'] ?? 0 ) : ( $old['refresh_expires_at'] ?? 0 ),
		'updated'            => $now,
	);
	update_option( WMPP_TOK, $t, false );
	return $t;
}

function wmpp_access_token() {
	$t = (array) get_option( WMPP_TOK, array() );
	if ( empty( $t['access_token'] ) ) {
		return new WP_Error( 'wmpp', 'Not connected to Pinterest' );
	}
	if ( $t['expires_at'] - time() < 3 * DAY_IN_SECONDS ) {
		$j = wmpp_token_request(
			array(
				'grant_type'         => 'refresh_token',
				'refresh_token'      => $t['refresh_token'],
				'continuous_refresh' => 'true',
			)
		);
		if ( is_wp_error( $j ) ) {
			wmpp_alert( 'Token refresh failed: ' . $j->get_error_message() );
			return $j;
		}
		$t = wmpp_store_token( $j, $t );
		wmpp_log( 'Token refreshed' );
	}
	return $t['access_token'];
}

// Start OAuth (admin button).
add_action(
	'admin_post_wmpp_connect',
	function () {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Not allowed' );
		}
		check_admin_referer( 'wmpp_connect' );
		$s     = wmpp_settings();
		$state = wp_generate_password( 24, false );
		set_transient( 'wmpp_state_' . get_current_user_id(), $state, 15 * MINUTE_IN_SECONDS );
		$url = add_query_arg(
			array(
				'client_id'     => rawurlencode( $s['app_id'] ),
				'redirect_uri'  => rawurlencode( wmpp_redirect_uri() ),
				'response_type' => 'code',
				'scope'         => rawurlencode( WMPP_SCOPES ),
				'state'         => rawurlencode( $state ),
			),
			'https://www.pinterest.com/oauth/'
		);
		wp_redirect( $url ); // phpcs:ignore WordPress.Security.SafeRedirect
		exit;
	}
);

// OAuth callback: Pinterest redirects to https://wallmotto.com/?code=...&state=...
add_action(
	'init',
	function () {
		if ( empty( $_GET['code'] ) || empty( $_GET['state'] ) || ! is_user_logged_in() || ! current_user_can( 'manage_options' ) ) {
			return;
		}
		$key   = 'wmpp_state_' . get_current_user_id();
		$saved = get_transient( $key );
		if ( ! $saved || ! hash_equals( $saved, (string) wp_unslash( $_GET['state'] ) ) ) {
			return;
		}
		delete_transient( $key );
		$j = wmpp_token_request(
			array(
				'grant_type'   => 'authorization_code',
				'code'         => sanitize_text_field( wp_unslash( $_GET['code'] ) ),
				'redirect_uri' => wmpp_redirect_uri(),
			)
		);
		if ( is_wp_error( $j ) ) {
			wmpp_log( 'Connect failed: ' . $j->get_error_message(), false );
			$res = 'fail';
		} else {
			wmpp_store_token( $j );
			wmpp_log( 'Connected to Pinterest (scope: ' . ( $j['scope'] ?? '' ) . ')' );
			$res = 'ok';
		}
		nocache_headers();
		wp_safe_redirect( admin_url( 'admin.php?page=wmpp&connected=' . $res ) );
		exit;
	},
	1
);

/* ---------- Pinterest API ---------- */

function wmpp_api( $method, $path, $body = null, $for_pins = false ) {
	$s = wmpp_settings();
	if ( $for_pins && 'sandbox' === $s['mode'] ) {
		$tok = $s['sandbox_token'];
		if ( ! $tok ) {
			return new WP_Error( 'wmpp', 'Sandbox token missing' );
		}
	} else {
		$tok = wmpp_access_token();
		if ( is_wp_error( $tok ) ) {
			return $tok;
		}
	}
	$args = array(
		'method'  => $method,
		'timeout' => 60,
		'headers' => array(
			'Authorization' => 'Bearer ' . $tok,
			'Content-Type'  => 'application/json',
		),
	);
	if ( null !== $body ) {
		$args['body'] = wp_json_encode( $body );
	}
	$r = wp_remote_request( wmpp_api_base( $for_pins ) . $path, $args );
	if ( is_wp_error( $r ) ) {
		return $r;
	}
	$code = wp_remote_retrieve_response_code( $r );
	$j    = json_decode( wp_remote_retrieve_body( $r ), true );
	if ( $code >= 300 ) {
		return new WP_Error( 'wmpp', 'Pinterest ' . $code . ': ' . substr( wp_remote_retrieve_body( $r ), 0, 300 ) );
	}
	return $j;
}

/* ---------- queue ---------- */

function wmpp_queue() {
	return (array) get_option( WMPP_Q, array() );
}

function wmpp_done() {
	return (array) get_option( WMPP_DONE, array() );
}

function wmpp_add_items( $items ) {
	$q    = wmpp_queue();
	$seen = array();
	foreach ( array_merge( $q, wmpp_done() ) as $it ) {
		if ( 'sandbox' === ( $it['mode'] ?? '' ) ) {
			continue; // sandbox test Pins are invisible to the public: the image can still be used in production
		}
		$seen[ $it['image_url'] ] = 1;
	}
	$hashes = wmpp_pinned_hashes();
	foreach ( $q as $it ) {
		if ( ! empty( $it['hash'] ) ) {
			$hashes[ $it['hash'] ] = 1;
		}
	}
	$ai_def = (int) wmpp_settings()['ai_default'];
	$added  = 0;
	$skip   = 0;
	foreach ( (array) $items as $it ) {
		$req = array( 'board_id', 'title', 'description', 'link', 'image_url' );
		foreach ( $req as $k ) {
			if ( empty( $it[ $k ] ) ) {
				++$skip;
				continue 2;
			}
		}
		$img = esc_url_raw( $it['image_url'] );
		if ( isset( $seen[ $img ] ) ) { // never pin the same image twice
			++$skip;
			continue;
		}
		$hash = wmpp_image_hash( $img );
		if ( $hash && isset( $hashes[ $hash ] ) ) { // same picture under another file name
			++$skip;
			continue;
		}
		if ( $hash ) {
			$hashes[ $hash ] = 1;
		}
		$seen[ $img ] = 1;
		$q[]          = array(
			'qid'         => substr( md5( $img . microtime() ), 0, 10 ),
			'board_id'    => sanitize_text_field( $it['board_id'] ),
			'title'       => mb_substr( sanitize_text_field( $it['title'] ), 0, 100 ),
			'description' => mb_substr( sanitize_textarea_field( $it['description'] ), 0, 800 ),
			'link'        => esc_url_raw( $it['link'] ),
			'alt_text'    => mb_substr( sanitize_text_field( $it['alt_text'] ?? '' ), 0, 500 ),
			'image_url'   => $img,
			'pid'         => (int) ( $it['pid'] ?? 0 ),
			'hash'        => $hash,
			'ai'          => isset( $it['ai'] ) ? (int) ! empty( $it['ai'] ) : $ai_def,
			'ok'          => 0, // set only by an administrator on the Pin Publisher page
			'tries'       => 0,
		);
		++$added;
	}
	update_option( WMPP_Q, $q, false );
	return array(
		'added'   => $added,
		'skipped' => $skip,
		'queued'  => count( $q ),
	);
}

// Product URL without tracking parameters.
function wmpp_base_url( $link ) {
	return remove_query_arg( array( 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content' ), $link );
}

/* ---------- QC before every Pin ---------- */

// The shop sells a digital file and an unframed printed poster only. Returns the wording that promises something else, or ''.
// "The frame is not included" and "in an oak frame" (alt text of a mockup) are fine.
function wmpp_format_error( $text ) {
	$bad = '/\b(?<!un)framed\s+(?:[\w-]+\s+){0,2}(?:print|poster|art|wall)|\b(?:comes with|includes|including|with) (?:a |the )?frame\b|\b(?:canvas|metal|acrylic)\s+(?:print|poster|wall|art)/iu';
	return preg_match( $bad, (string) $text, $m ) ? $m[0] : '';
}

// Returns '' when the item passes, otherwise the reason it failed.
function wmpp_qc( $it ) {
	$home = wp_parse_url( home_url(), PHP_URL_HOST );
	$ok_h = array( $home, 'www.' . preg_replace( '/^www\./', '', $home ), preg_replace( '/^www\./', '', $home ) );
	if ( '' === trim( $it['title'] ) || mb_strlen( $it['title'] ) > 100 ) {
		return 'QC: title empty or over 100 characters';
	}
	if ( mb_strlen( $it['description'] ) > 800 ) {
		return 'QC: description over 800 characters';
	}
	if ( '' === trim( $it['alt_text'] ?? '' ) || mb_strlen( $it['alt_text'] ) > 500 ) {
		return 'QC: alt text missing or over 500 characters';
	}
	$bad = wmpp_format_error( $it['title'] . "\n" . $it['description'] . "\n" . $it['alt_text'] );
	if ( '' !== $bad ) {
		return 'QC: text mentions a format the shop does not sell ("' . $bad . '")';
	}
	if ( substr_count( $it['title'] . $it['description'], '#' ) > 2 ) {
		return 'QC: too many hashtags';
	}
	if ( 'https' !== wp_parse_url( $it['link'], PHP_URL_SCHEME ) && 'https' === wp_parse_url( home_url(), PHP_URL_SCHEME ) ) {
		return 'QC: link is not https';
	}
	if ( empty( $it['ok'] ) ) {
		return 'QC: Pin was not approved by the shop owner';
	}
	if ( ! in_array( wp_parse_url( $it['image_url'], PHP_URL_HOST ), $ok_h, true ) ) {
		return 'QC: image is not hosted on this site (only approved shop images may be pinned)';
	}
	if ( ! in_array( wp_parse_url( $it['link'], PHP_URL_HOST ), $ok_h, true ) ) {
		return 'QC: link does not point to this site';
	}
	if ( 'yes' === get_option( 'woocommerce_coming_soon' ) ) {
		return 'QC: shop is in Coming soon mode';
	}
	// Image: must be a real attachment (or reachable image), at least 600 px wide, under 20 MB.
	$aid = attachment_url_to_postid( $it['image_url'] );
	if ( $aid ) {
		$m = wp_get_attachment_metadata( $aid );
		if ( ! empty( $m['width'] ) && $m['width'] < 600 ) {
			return 'QC: image narrower than 600 px';
		}
		$f = get_attached_file( $aid );
		if ( $f && file_exists( $f ) && filesize( $f ) > 20 * MB_IN_BYTES ) {
			return 'QC: image over 20 MB';
		}
	}
	$h = wp_remote_head( $it['image_url'], array( 'timeout' => 15, 'redirection' => 2 ) );
	if ( is_wp_error( $h ) || 200 !== wp_remote_retrieve_response_code( $h ) || 0 !== strpos( (string) wp_remote_retrieve_header( $h, 'content-type' ), 'image/' ) ) {
		return 'QC: image URL does not load as an image';
	}
	// The same picture must never be pinned twice, even under another file name.
	$hash = ! empty( $it['hash'] ) ? $it['hash'] : wmpp_image_hash( $it['image_url'] );
	if ( ! $hash ) {
		return 'QC: could not read the image to check for duplicates';
	}
	if ( 'sandbox' !== wmpp_settings()['mode'] && isset( wmpp_pinned_hashes()[ $hash ] ) ) {
		return 'QC: this image was already pinned';
	}
	// Product page: published, visible and purchasable.
	$pid = ! empty( $it['pid'] ) ? (int) $it['pid'] : url_to_postid( wmpp_base_url( $it['link'] ) );
	if ( ! $pid || 'publish' !== get_post_status( $pid ) ) {
		return 'QC: product page not found or not published';
	}
	if ( function_exists( 'wc_get_product' ) ) {
		$p = wc_get_product( $pid );
		if ( ! $p || ! $p->is_visible() || ! $p->is_purchasable() ) {
			return 'QC: product hidden or not purchasable';
		}
		if ( ! $p->is_in_stock() ) {
			return 'QC: product out of stock';
		}
	}
	// The link must open the product page directly: 200, no redirect.
	$g = wp_remote_get( $it['link'], array( 'timeout' => 20, 'redirection' => 0, 'limit_response_size' => 4096 ) );
	$c = is_wp_error( $g ) ? 0 : (int) wp_remote_retrieve_response_code( $g );
	if ( $c >= 300 && $c < 400 ) {
		return 'QC: link redirects (' . $c . '); Pins must link straight to the product page';
	}
	if ( 200 !== $c ) {
		return 'QC: product page does not answer 200';
	}
	return '';
}

function wmpp_hold( $it, $reason ) {
	$h          = (array) get_option( 'wmpp_held', array() );
	$it['why']  = $reason;
	$it['at']   = current_time( 'mysql' );
	$h[]        = $it;
	update_option( 'wmpp_held', $h, false );
	wmpp_log( 'Held (not pinned): ' . $it['title'] . ' | ' . $reason, false );
	wmpp_alert( 'A Pin was held back by QC: ' . $it['title'] . ' | ' . $reason );
}

/* ---------- publish ---------- */

function wmpp_publish_next( $why = 'schedule' ) {
	$s = wmpp_settings();
	for ( $guard = 0; $guard < 20; $guard++ ) {
		$q = wmpp_queue();
		if ( ! $q ) {
			wmpp_alert( 'Pin queue is empty. No Pin was published.' );
			return new WP_Error( 'wmpp', 'Queue empty' );
		}
		// Spam guard: skip items whose product URL already got url_week_max Pins in the last 7 days.
		$count = array();
		$since = time() - 7 * DAY_IN_SECONDS;
		foreach ( wmpp_done() as $d ) {
			if ( ! empty( $d['pin_id'] ) && ( $d['mode'] ?? '' ) === $s['mode'] && strtotime( $d['at'] ?? '' ) >= $since ) {
				$u           = wmpp_base_url( $d['link'] );
				$count[ $u ] = ( $count[ $u ] ?? 0 ) + 1;
			}
		}
		$cands = array();
		if ( ! array_filter( $q, function ( $x ) {
			return ! empty( $x['ok'] );
		} ) ) {
			$msg = 'No Pin published: no approved Pins in the queue. Open Pin Publisher and tick the Pins to publish.';
			wmpp_log( $msg, false );
			wmpp_alert( $msg );
			return new WP_Error( 'wmpp', $msg );
		}
		foreach ( $q as $i => $cand ) {
			if ( empty( $cand['ok'] ) ) {
				continue;
			}
			if ( ( $count[ wmpp_base_url( $cand['link'] ) ] ?? 0 ) < (int) $s['url_week_max'] ) {
				$cands[] = $i;
			}
		}
		if ( ! $cands ) {
			$msg = 'No Pin published: every approved product already has ' . (int) $s['url_week_max'] . ' Pins this week. Approve Pins of other products.';
			wmpp_log( $msg, false );
			wmpp_alert( $msg );
			return new WP_Error( 'wmpp', $msg );
		}
		$idx = 'random' === $s['order'] ? $cands[ array_rand( $cands ) ] : $cands[0];
		$it  = $q[ $idx ];
		$bad = wmpp_qc( $it );
		if ( $bad ) {
			array_splice( $q, $idx, 1 );
			update_option( WMPP_Q, $q, false );
			wmpp_hold( $it, $bad );
			continue; // try the next item
		}
		break;
	}
	$body = array(
		'board_id'     => $it['board_id'],
		'title'        => $it['title'],
		'description'  => $it['description'],
		'link'         => $it['link'],
		'alt_text'     => $it['alt_text'],
		'media_source' => array(
			'source_type' => 'image_url',
			'url'         => $it['image_url'],
		),
	);
	if ( ! empty( $it['ai'] ) ) {
		$body['ai_disclosures'] = array( 'values' => array( 'AI_MODIFIED' ) );
	}
	$r = wmpp_api( 'POST', '/pins', $body, true );
	if ( is_wp_error( $r ) ) {
		$streak = (int) get_option( 'wmpp_fail_streak', 0 ) + 1;
		update_option( 'wmpp_fail_streak', $streak, false );
		// Only errors about this Pin count against it; account errors (401/403/429/5xx, network) do not.
		$code = preg_match( '/^Pinterest (\d+)/', $r->get_error_message(), $mm ) ? (int) $mm[1] : 0;
		if ( $code >= 400 && $code < 500 && ! in_array( $code, array( 401, 403, 429 ), true ) ) {
			++$q[ $idx ]['tries'];
		}
		$msg = 'Pin failed (' . $why . ', try ' . $q[ $idx ]['tries'] . '): ' . $it['title'] . ' | ' . $r->get_error_message();
		if ( $q[ $idx ]['tries'] >= 3 ) {
			array_splice( $q, $idx, 1 );
			update_option( WMPP_Q, $q, false );
			wmpp_hold( $it, 'Pinterest refused it 3 times: ' . $r->get_error_message() );
			$msg .= ' | moved to Held after 3 tries';
		} else {
			update_option( WMPP_Q, $q, false );
		}
		if ( $streak >= (int) $s['pause_after'] && $s['enabled'] ) {
			wmpp_save_settings( array( 'enabled' => 0 ) );
			$msg .= ' | AUTO PUBLISH SWITCHED OFF after ' . $streak . ' errors in a row. Check the Pinterest account, then switch it on again.';
		}
		wmpp_log( $msg, false );
		wmpp_alert( $msg );
		return $r;
	}
	update_option( 'wmpp_fail_streak', 0, false );
	array_splice( $q, $idx, 1 );
	update_option( WMPP_Q, $q, false );
	$it['pin_id'] = $r['id'] ?? '';
	$it['hash']   = ! empty( $it['hash'] ) ? $it['hash'] : wmpp_image_hash( $it['image_url'] );
	$it['at']     = current_time( 'mysql' );
	$it['mode']   = $s['mode'];
	$d            = wmpp_done();
	$d[]          = $it;
	update_option( WMPP_DONE, $d, false );
	update_option( 'wmpp_last_post', time(), false );
	wmpp_log( 'Pin published (' . $why . ', ' . $it['mode'] . '): ' . $it['pin_id'] . ' ' . $it['title'] );
	return $it;
}

function wmpp_alert( $msg ) {
	$s  = wmpp_settings();
	$to = $s['alert_email'] ? $s['alert_email'] : get_option( 'admin_email' );
	if ( get_transient( 'wmpp_alert_' . md5( $msg ) ) ) {
		return; // one mail per message per 12 h
	}
	set_transient( 'wmpp_alert_' . md5( $msg ), 1, 12 * HOUR_IN_SECONDS );
	wp_mail( $to, '[Wallmotto] Pin Publisher alert', $msg . "\n\n" . admin_url( 'admin.php?page=wmpp' ) );
}

/* ---------- schedule ---------- */

add_filter(
	'cron_schedules',
	function ( $x ) {
		$x['wmpp_5min'] = array(
			'interval' => 5 * MINUTE_IN_SECONDS,
			'display'  => 'Every 5 minutes (Pin Publisher)',
		);
		return $x;
	}
);
function wmpp_ensure_cron() {
	$e = wp_get_scheduled_event( 'wmpp_tick' );
	if ( $e && 'wmpp_5min' === $e->schedule ) {
		return;
	}
	wp_clear_scheduled_hook( 'wmpp_tick' );
	wp_schedule_event( time() + 60, 'wmpp_5min', 'wmpp_tick' );
}
register_activation_hook( __FILE__, 'wmpp_ensure_cron' );
register_deactivation_hook(
	__FILE__,
	function () {
		wp_clear_scheduled_hook( 'wmpp_tick' );
	}
);
add_action( 'init', 'wmpp_ensure_cron' ); // self-heal if the event was lost

// Daily plan: per_day slot times inside the window [start_hour, start_hour + window_hours).
// spread=even: equal gaps; spread=random: random minutes (at least 3 min apart when possible).
function wmpp_plan() {
	$s     = wmpp_settings();
	$tz    = wp_timezone();
	$now   = new DateTimeImmutable( 'now', $tz );
	$start = $now->setTime( (int) $s['start_hour'], 0 );
	if ( $now < $start ) {
		$start = $start->modify( '-1 day' );
	}
	$key  = $start->format( 'Y-m-d' );
	$len  = (int) $s['window_hours'] * HOUR_IN_SECONDS;
	$max  = (int) $s['per_day'];
	$vary = ! empty( $s['vary_day'] ) && $max > 1;
	$plan = (array) get_option( 'wmpp_plan', array() );
	if ( ( $plan['key'] ?? '' ) === $key && ( $plan['max'] ?? 0 ) === $max && ( $plan['vary'] ?? null ) === $vary && ( $plan['spread'] ?? '' ) === $s['spread'] && ( $plan['len'] ?? 0 ) === $len ) {
		return $plan;
	}
	$n     = $vary ? wp_rand( (int) ceil( $max * 0.6 ), $max ) : $max; // 60-100% of the daily number
	$t0    = $start->getTimestamp();
	$slots = array();
	if ( 'random' === $s['spread'] ) {
		$pool = range( 0, (int) floor( $len / 60 ) - 1 );
		shuffle( $pool );
		$gap = ( $len / 60 ) / max( 1, $n ) >= 6 ? 3 : 0; // keep random Pins a few minutes apart
		foreach ( $pool as $m ) {
			$near = false;
			foreach ( $slots as $x ) {
				if ( abs( $x - $m ) < $gap ) {
					$near = true;
					break;
				}
			}
			if ( ! $near ) {
				$slots[] = $m;
			}
			if ( count( $slots ) >= $n ) {
				break;
			}
		}
		sort( $slots );
		$slots = array_map( function ( $m ) use ( $t0 ) {
			return $t0 + $m * 60 + wp_rand( 0, 59 );
		}, $slots );
	} else {
		$gap = $len / max( 1, $n );
		for ( $i = 0; $i < $n; $i++ ) {
			$slots[] = $t0 + (int) floor( $i * $gap );
		}
	}
	$plan = array(
		'key'    => $key,
		'n'      => $n,
		'max'    => $max,
		'vary'   => $vary,
		'spread' => $s['spread'],
		'len'    => $len,
		'slots'  => $slots,
		'posted' => ( $plan['key'] ?? '' ) === $key ? (int) ( $plan['posted'] ?? 0 ) : 0,
		'end'    => $t0 + $len,
	);
	update_option( 'wmpp_plan', $plan, false );
	return $plan;
}

add_action(
	'wmpp_tick',
	function () {
		update_option( 'wmpp_last_tick', time(), false );
		$s = wmpp_settings();
		if ( ! $s['enabled'] || get_transient( 'wmpp_lock' ) ) {
			return;
		}
		set_transient( 'wmpp_lock', 1, 4 * MINUTE_IN_SECONDS );
		if ( $s['ramp_on'] && $s['per_day'] < $s['ramp_max'] && time() - (int) get_option( 'wmpp_ramp_last', time() ) >= (int) $s['ramp_days'] * DAY_IN_SECONDS ) {
			$new = min( (int) $s['ramp_max'], (int) $s['per_day'] + (int) $s['ramp_step'] );
			wmpp_save_settings( array( 'per_day' => $new ) );
			update_option( 'wmpp_ramp_last', time(), false );
			wmpp_log( 'Ramp: Pins per day raised from ' . $s['per_day'] . ' to ' . $new );
		}
		$plan = wmpp_plan();
		if ( time() < $plan['end'] ) {
			$due = count( array_filter( $plan['slots'], function ( $t ) {
				return $t <= time();
			} ) ) - (int) $plan['posted'];
			for ( $i = 0; $i < min( 3, $due ); $i++ ) { // at most 3 per tick, so Pins are never bunched
				$r = wmpp_publish_next( 'schedule' );
				if ( is_wp_error( $r ) ) {
					break;
				}
				$plan['posted'] = (int) $plan['posted'] + 1;
				update_option( 'wmpp_plan', $plan, false );
			}
		}
		delete_transient( 'wmpp_lock' );
	}
);

/* ---------- products -> queue (templates, category boards, auto add, bulk) ---------- */

function wmpp_lines( $text ) {
	return array_values( array_filter( array_map( 'trim', preg_split( '/\r?\n/', (string) $text ) ) ) );
}

function wmpp_cut( $text, $max ) {
	$text = trim( preg_replace( '/\s+/', ' ', $text ) );
	if ( mb_strlen( $text ) <= $max ) {
		return $text;
	}
	$cut = mb_substr( $text, 0, $max );
	$sp  = mb_strrpos( $cut, ' ' );
	return rtrim( $sp > $max * 0.6 ? mb_substr( $cut, 0, $sp ) : $cut, " |,.-" );
}

// Builds one queue item per matching gallery image of a product. Returns array of items, or WP_Error.
function wmpp_items_for_product( $pid ) {
	if ( ! function_exists( 'wc_get_product' ) ) {
		return new WP_Error( 'wmpp', 'WooCommerce is not active' );
	}
	$p = wc_get_product( $pid );
	if ( ! $p || 'publish' !== $p->get_status() ) {
		return new WP_Error( 'wmpp', 'Product ' . $pid . ' is not published' );
	}
	$s     = wmpp_settings();
	$terms = get_the_terms( $pid, 'product_cat' );
	$terms = is_array( $terms ) ? $terms : array();
	$boards = array();
	foreach ( $terms as $t ) {
		if ( ! empty( $s['board_map'][ $t->term_id ] ) ) {
			$boards[] = $s['board_map'][ $t->term_id ];
		}
	}
	$boards = array_values( array_unique( $boards ) );
	if ( ! $boards && $s['default_board'] ) {
		$boards = array( $s['default_board'] );
	}
	if ( ! $boards ) {
		return new WP_Error( 'wmpp', 'No board set for "' . $p->get_name() . '" (set a category board or a default board)' );
	}
	$cat    = $terms ? $terms[0]->name : 'Typography';
	$short  = wp_strip_all_tags( $p->get_short_description() );
	$price  = html_entity_decode( wp_strip_all_tags( wc_price( $p->is_type( 'variable' ) ? $p->get_variation_price( 'min' ) : $p->get_price() ) ) );
	$titles = wmpp_lines( $s['title_tpl'] );
	$descs  = wmpp_lines( $s['desc_tpl'] );
	// Gallery images, plus images attached to the product but kept out of the gallery (2:3 Pin images).
	$kids   = get_posts( array( 'post_type' => 'attachment', 'post_mime_type' => 'image', 'post_parent' => $pid, 'numberposts' => -1, 'fields' => 'ids', 'orderby' => 'ID', 'order' => 'ASC' ) );
	$ids    = array_values( array_unique( array_filter( array_merge( array( $p->get_image_id() ), $p->get_gallery_image_ids(), $kids ) ) ) );
	$items  = array();
	$n      = 0;
	foreach ( $ids as $aid ) {
		$src = wp_get_attachment_url( $aid );
		if ( ! $src || ( '' !== $s['image_match'] && false === strpos( basename( $src ), $s['image_match'] ) ) ) {
			continue;
		}
		++$n;
		$alt = trim( (string) get_post_meta( $aid, '_wp_attachment_image_alt', true ) );
		$rep = array(
			'{title}'    => $p->get_name(),
			'{category}' => $cat,
			'{short}'    => $short,
			'{price}'    => $price,
			'{alt}'      => $alt,
		);
		$items[] = array(
			'board_id'    => $boards[ ( $n - 1 ) % count( $boards ) ],
			'title'       => wmpp_cut( strtr( $titles[ ( $n - 1 + $pid ) % count( $titles ) ], $rep ), 100 ),
			'description' => wmpp_cut( strtr( $descs[ ( $n - 1 + $pid ) % count( $descs ) ], $rep ), 800 ),
			'link'        => add_query_arg(
				array(
					'utm_source'   => 'pinterest',
					'utm_medium'   => 'social',
					'utm_campaign' => 'autopost',
					'utm_content'  => 'p' . $pid . '-m' . $n,
				),
				get_permalink( $pid )
			),
			'alt_text'    => $alt ? $alt : $p->get_name() . ' poster',
			'image_url'   => $src,
			'pid'         => (int) $pid,
		);
	}
	return $items;
}

// Adds several products; items are interleaved so consecutive Pins show different products.
function wmpp_add_products( $pids ) {
	$per  = array();
	$errs = array();
	foreach ( array_map( 'intval', (array) $pids ) as $pid ) {
		$it = wmpp_items_for_product( $pid );
		if ( is_wp_error( $it ) ) {
			$errs[] = $it->get_error_message();
		} elseif ( $it ) {
			$per[] = $it;
		}
	}
	$all = array();
	while ( $per ) {
		foreach ( $per as $k => $list ) {
			$all[] = array_shift( $per[ $k ] );
			if ( ! $per[ $k ] ) {
				unset( $per[ $k ] );
			}
		}
	}
	$r           = wmpp_add_items( $all );
	$r['errors'] = $errs;
	if ( $r['added'] ) {
		wmpp_log( 'Queue: added ' . $r['added'] . ' Pins from ' . count( (array) $pids ) . ' product(s)' );
	}
	foreach ( $errs as $e ) {
		wmpp_log( 'Queue: ' . $e, false );
	}
	return $r;
}

// Auto add: when a product is published for the first time, queue its images two minutes later.
add_action(
	'transition_post_status',
	function ( $new, $old, $post ) {
		if ( 'product' === $post->post_type && 'publish' === $new && 'publish' !== $old && wmpp_settings()['auto_add'] ) {
			wp_schedule_single_event( time() + 120, 'wmpp_autoadd', array( (int) $post->ID ) );
		}
	},
	10,
	3
);
add_action(
	'wmpp_autoadd',
	function ( $pid ) {
		wmpp_add_products( array( $pid ) );
	}
);

// Bulk action in Products list.
add_filter(
	'bulk_actions-edit-product',
	function ( $a ) {
		$a['wmpp_queue'] = 'Add to Pin queue';
		return $a;
	}
);
add_filter(
	'handle_bulk_actions-edit-product',
	function ( $url, $action, $ids ) {
		if ( 'wmpp_queue' !== $action || ! current_user_can( 'manage_options' ) ) {
			return $url;
		}
		$r = wmpp_add_products( $ids );
		return add_query_arg( array( 'wmpp_added' => $r['added'], 'wmpp_skipped' => $r['skipped'] + count( $r['errors'] ) ), $url );
	},
	10,
	3
);
add_action(
	'admin_notices',
	function () {
		if ( isset( $_GET['wmpp_added'] ) ) {
			printf( '<div class="notice notice-success is-dismissible"><p>Pin Publisher: %d Pins added to the queue, %d skipped (already pinned or queued, or no board).</p></div>', (int) $_GET['wmpp_added'], (int) ( $_GET['wmpp_skipped'] ?? 0 ) );
		}
	}
);
add_action(
	'admin_post_wmpp_addall',
	function () {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Not allowed' );
		}
		check_admin_referer( 'wmpp_addall' );
		$ids = get_posts( array( 'post_type' => 'product', 'post_status' => 'publish', 'numberposts' => -1, 'fields' => 'ids', 'orderby' => 'ID', 'order' => 'ASC' ) );
		$r   = wmpp_add_products( $ids );
		wp_safe_redirect( admin_url( 'admin.php?page=wmpp&wmpp_added=' . $r['added'] . '&wmpp_skipped=' . ( $r['skipped'] + count( $r['errors'] ) ) ) );
		exit;
	}
);

function wmpp_boards_cached( $fresh = false ) {
	$b = $fresh ? false : get_transient( 'wmpp_boards' );
	if ( false === $b ) {
		$r = wmpp_api( 'GET', '/boards?page_size=100' );
		if ( is_wp_error( $r ) ) {
			return array();
		}
		$b = array();
		foreach ( $r['items'] ?? array() as $x ) {
			$b[ $x['id'] ] = $x['name'];
		}
		set_transient( 'wmpp_boards', $b, 10 * MINUTE_IN_SECONDS );
	}
	return $b;
}

/* ---------- approval (the shop owner picks every Pin) + image hash ---------- */

// sha256 of the image bytes; local file when the image is in the media library.
function wmpp_image_hash( $url ) {
	$aid = attachment_url_to_postid( $url );
	$f   = $aid ? get_attached_file( $aid ) : '';
	if ( $f && file_exists( $f ) ) {
		return hash_file( 'sha256', $f );
	}
	$r = wp_remote_get( $url, array( 'timeout' => 30, 'redirection' => 2, 'limit_response_size' => 25 * MB_IN_BYTES ) );
	if ( is_wp_error( $r ) || 200 !== wp_remote_retrieve_response_code( $r ) ) {
		return '';
	}
	return hash( 'sha256', wp_remote_retrieve_body( $r ) );
}

// Hashes of images already pinned for real (sandbox test Pins do not count).
function wmpp_pinned_hashes() {
	$h = array();
	foreach ( wmpp_done() as $d ) {
		if ( ! empty( $d['pin_id'] ) && ! empty( $d['hash'] ) && 'sandbox' !== ( $d['mode'] ?? '' ) ) {
			$h[ $d['hash'] ] = 1;
		}
	}
	return $h;
}

add_action(
	'admin_post_wmpp_review',
	function () {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Not allowed' );
		}
		check_admin_referer( 'wmpp_review' );
		$ids = isset( $_POST['qid'] ) ? array_map( 'sanitize_text_field', (array) wp_unslash( $_POST['qid'] ) ) : array();
		$do  = isset( $_POST['do'] ) ? sanitize_text_field( wp_unslash( $_POST['do'] ) ) : '';
		$q   = wmpp_queue();
		$n   = 0;
		$who = wp_get_current_user()->user_login;
		foreach ( $q as $i => $it ) {
			if ( ! in_array( $it['qid'], $ids, true ) ) {
				continue;
			}
			++$n;
			if ( 'approve' === $do ) {
				$q[ $i ]['ok']    = 1;
				$q[ $i ]['ok_by'] = $who;
				$q[ $i ]['ok_at'] = current_time( 'mysql' );
			} elseif ( 'unapprove' === $do ) {
				$q[ $i ]['ok'] = 0;
			} elseif ( 'remove' === $do ) {
				unset( $q[ $i ] );
			}
		}
		update_option( WMPP_Q, array_values( $q ), false );
		if ( $n ) {
			wmpp_log( ucfirst( $do ) . ': ' . $n . ' Pin(s) by ' . $who );
		}
		wp_safe_redirect( admin_url( 'admin.php?page=wmpp&reviewed=' . $n . '#wmpp-review' ) );
		exit;
	}
);

function wmpp_review_table( $q ) {
	$boards = wmpp_boards_cached();
	$wait   = count( array_filter( $q, function ( $it ) {
		return empty( $it['ok'] );
	} ) );
	echo '<h2 id="wmpp-review">2. Choose the Pins to publish</h2>';
	printf( '<p><strong>%d</strong> waiting for your approval, <strong>%d</strong> approved. Only Pins you tick and approve here are ever published.</p>', $wait, count( $q ) - $wait );
	if ( ! $q ) {
		echo '<p>The queue is empty.</p>';
		return;
	}
	printf( '<form method="post" action="%s"><input type="hidden" name="action" value="wmpp_review">%s', esc_url( admin_url( 'admin-post.php' ) ), wp_nonce_field( 'wmpp_review', '_wpnonce', true, false ) );
	echo '<p><button class="button button-primary" name="do" value="approve">Approve selected</button> <button class="button" name="do" value="unapprove">Un-approve selected</button> <button class="button" name="do" value="remove">Remove selected</button> &nbsp; <label><input type="checkbox" onclick="document.querySelectorAll(\'.wmpp-w\').forEach(function(c){c.checked=this.checked}.bind(this))"> select all waiting</label></p>';
	echo '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px;max-width:1400px">';
	foreach ( array_slice( $q, 0, 300 ) as $it ) {
		$ok = ! empty( $it['ok'] );
		printf(
			'<label style="display:block;background:#fff;border:2px solid %s;border-radius:6px;padding:8px;cursor:pointer"><span style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px"><input type="checkbox" name="qid[]" value="%s" class="%s"><strong style="color:%s">%s</strong></span><img loading="lazy" src="%s" style="width:100%%;height:auto;display:block;border-radius:3px"><span style="display:block;margin-top:6px;font-weight:600;line-height:1.3">%s</span><span style="display:block;color:#646970;font-size:12px;margin-top:4px">Board: %s%s</span><span style="display:block;color:#646970;font-size:12px;word-break:break-all">%s</span></label>',
			$ok ? '#1a7f37' : '#dcdcde',
			esc_attr( $it['qid'] ),
			$ok ? 'wmpp-a' : 'wmpp-w',
			$ok ? '#1a7f37' : '#996800',
			$ok ? 'Approved' : 'Waiting',
			esc_url( $it['image_url'] ),
			esc_html( $it['title'] ),
			esc_html( $boards[ $it['board_id'] ] ?? $it['board_id'] ),
			! empty( $it['ai'] ) ? ' &middot; AI label' : '',
			esc_html( wp_parse_url( $it['link'], PHP_URL_PATH ) )
		);
	}
	echo '</div></form>';
}

/* ---------- REST (admins only; used by Claude with an Application Password) ---------- */

add_action(
	'rest_api_init',
	function () {
		$admin = function () {
			return current_user_can( 'manage_options' );
		};
		register_rest_route(
			'wmpp/v1',
			'/status',
			array(
				'methods'             => 'GET',
				'permission_callback' => $admin,
				'callback'            => function () {
					$s = wmpp_settings();
					$t = (array) get_option( WMPP_TOK, array() );
					return array(
						'version'          => WMPP_VER,
						'app_id'           => $s['app_id'],
						'has_secret'       => (bool) $s['app_secret'],
						'has_sandbox'      => (bool) $s['sandbox_token'],
						'mode'             => $s['mode'],
						'enabled'          => (bool) $s['enabled'],
						'per_day'          => $s['per_day'],
						'url_week_max'     => $s['url_week_max'],
						'start_hour'       => $s['start_hour'],
						'window_hours'     => $s['window_hours'],
						'spread'           => $s['spread'],
						'order'            => $s['order'],
						'held'             => count( (array) get_option( 'wmpp_held', array() ) ),
						'auto_add'         => (bool) $s['auto_add'],
						'image_match'      => $s['image_match'],
						'board_map'        => $s['board_map'],
						'default_board'    => $s['default_board'],
						'ramp'             => array( 'on' => (bool) $s['ramp_on'], 'step' => $s['ramp_step'], 'days' => $s['ramp_days'], 'max' => $s['ramp_max'] ),
						'pause_after'      => $s['pause_after'],
						'fail_streak'      => (int) get_option( 'wmpp_fail_streak', 0 ),
						'plan'             => get_option( 'wmpp_plan', array() ),
						'connected'        => ! empty( $t['access_token'] ),
						'access_days_left' => isset( $t['expires_at'] ) ? floor( ( $t['expires_at'] - time() ) / DAY_IN_SECONDS ) : null,
						'refresh_days_left' => isset( $t['refresh_expires_at'] ) ? floor( ( $t['refresh_expires_at'] - time() ) / DAY_IN_SECONDS ) : null,
						'queue'            => count( wmpp_queue() ),
						'approved'         => count( array_filter( wmpp_queue(), function ( $x ) {
							return ! empty( $x['ok'] );
						} ) ),
						'ai_default'       => (bool) $s['ai_default'],
						'done'             => count( wmpp_done() ),
						'next_tick'        => wp_next_scheduled( 'wmpp_tick' ),
						'last_tick'        => (int) get_option( 'wmpp_last_tick', 0 ),
						'last_post'        => (int) get_option( 'wmpp_last_post', 0 ),
						'log'              => array_slice( (array) get_option( WMPP_LOG, array() ), 0, 20 ),
					);
				},
			)
		);
		register_rest_route(
			'wmpp/v1',
			'/settings',
			array(
				'methods'             => 'POST',
				'permission_callback' => $admin,
				'callback'            => function ( $req ) {
					$s = wmpp_save_settings( (array) $req->get_json_params() );
					return array( 'ok' => true, 'mode' => $s['mode'], 'enabled' => $s['enabled'], 'per_day' => $s['per_day'] );
				},
			)
		);
		register_rest_route(
			'wmpp/v1',
			'/queue',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => function () {
						return array( 'queue' => wmpp_queue(), 'done' => wmpp_done(), 'held' => (array) get_option( 'wmpp_held', array() ) );
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'callback'            => function ( $req ) {
						return wmpp_add_items( $req->get_json_params()['items'] ?? array() );
					},
				),
				array(
					'methods'             => 'DELETE',
					'permission_callback' => $admin,
					'callback'            => function ( $req ) {
						$qid = (string) $req->get_param( 'qid' );
						$q   = array_values( array_filter( wmpp_queue(), function ( $it ) use ( $qid ) {
							return 'all' !== $qid && $it['qid'] !== $qid;
						} ) );
						update_option( WMPP_Q, $q, false );
						return array( 'queued' => count( $q ) );
					},
				),
			)
		);
		register_rest_route(
			'wmpp/v1',
			'/queue-products',
			array(
				'methods'             => 'POST',
				'permission_callback' => $admin,
				'callback'            => function ( $req ) {
					$ids = $req->get_json_params()['ids'] ?? array();
					if ( 'all' === $ids ) {
						$ids = get_posts( array( 'post_type' => 'product', 'post_status' => 'publish', 'numberposts' => -1, 'fields' => 'ids', 'orderby' => 'ID', 'order' => 'ASC' ) );
					}
					return wmpp_add_products( $ids );
				},
			)
		);
		register_rest_route(
			'wmpp/v1',
			'/publish',
			array(
				'methods'             => 'POST',
				'permission_callback' => $admin,
				'callback'            => function () {
					$r = wmpp_publish_next( 'manual' );
					return is_wp_error( $r ) ? new WP_REST_Response( array( 'error' => $r->get_error_message() ), 502 ) : $r;
				},
			)
		);
		register_rest_route(
			'wmpp/v1',
			'/boards',
			array(
				array(
					'methods'             => 'GET',
					'permission_callback' => $admin,
					'callback'            => function () {
						$r = wmpp_api( 'GET', '/boards?page_size=100' );
						return is_wp_error( $r ) ? new WP_REST_Response( array( 'error' => $r->get_error_message() ), 502 ) : $r;
					},
				),
				array(
					'methods'             => 'POST',
					'permission_callback' => $admin,
					'callback'            => function ( $req ) {
						$p = $req->get_json_params();
						$r = wmpp_api( 'POST', '/boards', array(
							'name'        => sanitize_text_field( $p['name'] ?? '' ),
							'description' => sanitize_textarea_field( $p['description'] ?? '' ),
							'privacy'     => 'PUBLIC',
						) );
						return is_wp_error( $r ) ? new WP_REST_Response( array( 'error' => $r->get_error_message() ), 502 ) : $r;
					},
				),
			)
		);
	}
);

/* ---------- admin page ---------- */

add_action(
	'admin_menu',
	function () {
		add_menu_page( 'Pin Publisher', 'Pin Publisher', 'manage_options', 'wmpp', 'wmpp_page', 'dashicons-pinterest', 58 );
	}
);

add_action(
	'admin_post_wmpp_save',
	function () {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Not allowed' );
		}
		check_admin_referer( 'wmpp_save' );
		$in            = wp_unslash( $_POST );
		$in['enabled']  = empty( $in['enabled'] ) ? 0 : 1;
		$in['auto_add'] = empty( $in['auto_add'] ) ? 0 : 1;
		$in['ramp_on']  = empty( $in['ramp_on'] ) ? 0 : 1;
		$in['ai_default'] = empty( $in['ai_default'] ) ? 0 : 1;
		if ( ! isset( $in['board_map'] ) ) {
			$in['board_map'] = array();
		}
		wmpp_save_settings( $in );
		wp_safe_redirect( admin_url( 'admin.php?page=wmpp&saved=1' ) );
		exit;
	}
);

add_action(
	'admin_post_wmpp_publish',
	function () {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'Not allowed' );
		}
		check_admin_referer( 'wmpp_publish' );
		$r = wmpp_publish_next( 'manual' );
		$a = is_wp_error( $r ) ? 'fail' : 'ok&pin=' . rawurlencode( $r['pin_id'] );
		wp_safe_redirect( admin_url( 'admin.php?page=wmpp&published=' . $a ) );
		exit;
	}
);

function wmpp_page() {
	$s  = wmpp_settings();
	$t  = (array) get_option( WMPP_TOK, array() );
	$q  = wmpp_queue();
	$d  = wmpp_done();
	$lg = array_slice( (array) get_option( WMPP_LOG, array() ), 0, 15 );
	$connected = ! empty( $t['access_token'] );
	echo '<div class="wrap"><h1>Wallmotto Pin Publisher</h1>';
	if ( isset( $_GET['connected'] ) ) {
		$ok = 'ok' === $_GET['connected'];
		printf( '<div class="notice notice-%s"><p>%s</p></div>', $ok ? 'success' : 'error', $ok ? 'Connected to Pinterest.' : 'Connection failed. See log below.' );
	}
	if ( isset( $_GET['published'] ) ) {
		$ok = 'ok' === $_GET['published'];
		$pin = isset( $_GET['pin'] ) ? sanitize_text_field( wp_unslash( $_GET['pin'] ) ) : '';
		printf(
			'<div class="notice notice-%s"><p>%s</p></div>',
			$ok ? 'success' : 'error',
			$ok ? 'Pin published: <a target="_blank" href="https://www.pinterest.com/pin/' . esc_attr( $pin ) . '/">' . esc_html( $pin ) . '</a>' : 'Publishing failed. See log below.'
		);
	}
	if ( isset( $_GET['saved'] ) ) {
		echo '<div class="notice notice-success"><p>Settings saved.</p></div>';
	}

	echo '<h2>1. Pinterest account</h2>';
	if ( $connected ) {
		$days = floor( ( $t['expires_at'] - time() ) / DAY_IN_SECONDS );
		$me   = get_transient( 'wmpp_me' );
		if ( false === $me ) {
			$me = wmpp_api( 'GET', '/user_account' );
			$me = is_wp_error( $me ) ? array() : $me;
			set_transient( 'wmpp_me', $me, HOUR_IN_SECONDS );
		}
		printf(
			'<p><span class="dashicons dashicons-yes-alt" style="color:#1a7f37"></span> Connected%s. Access token renews automatically (%d days left). Scope: <code>%s</code></p>',
			! empty( $me['username'] ) ? ' as <strong>' . esc_html( $me['username'] ) . '</strong> (' . esc_html( $me['account_type'] ?? '' ) . ')' : '',
			(int) $days,
			esc_html( $t['scope'] ?? '' )
		);
	} else {
		echo '<p>Not connected.</p>';
	}
	printf(
		'<form method="post" action="%s"><input type="hidden" name="action" value="wmpp_connect">%s<button class="button button-primary" %s>%s</button></form>',
		esc_url( admin_url( 'admin-post.php' ) ),
		wp_nonce_field( 'wmpp_connect', '_wpnonce', true, false ),
		( $s['app_id'] && $s['app_secret'] ) ? '' : 'disabled',
		$connected ? 'Reconnect Pinterest' : 'Connect Pinterest'
	);

	if ( isset( $_GET['reviewed'] ) ) {
		printf( '<div class="notice notice-success"><p>%d Pin(s) updated.</p></div>', (int) $_GET['reviewed'] );
	}
	wmpp_review_table( $q );

	echo '<h2>3. Publish</h2>';
	$held = (array) get_option( 'wmpp_held', array() );
	printf( '<p>Mode: <strong>%s</strong>. Queue: <strong>%d</strong> Pins waiting, %d done, %d held by QC.</p>',
		'sandbox' === $s['mode'] ? 'Sandbox (Trial access, Pins visible only to you)' : 'Production',
		count( $q ), count( $d ), count( $held ) );
	printf( '<p>Schedule: <strong>%s</strong>, %d Pin(s) per day, %s times, between %02d:00 and %02d:00 (%s). Next Pin chosen %s. Max %d Pins per product in 7 days.</p>',
		$s['enabled'] ? 'ON' : 'OFF', (int) $s['per_day'], 'random' === $s['spread'] ? 'random' : 'evenly spaced',
		(int) $s['start_hour'], ( (int) $s['start_hour'] + (int) $s['window_hours'] ) % 24, esc_html( wp_timezone_string() ),
		'random' === $s['order'] ? 'at random' : 'in queue order', (int) $s['url_week_max'] );
	if ( $s['enabled'] ) {
		$pl   = wmpp_plan();
		$next = array_values( array_filter( $pl['slots'], function ( $t ) {
			return $t > time();
		} ) );
		printf( '<p>Today: %d of %d planned Pins published. Next slot: %s.</p>', (int) $pl['posted'], count( $pl['slots'] ),
			$next ? esc_html( wp_date( 'j M H:i', $next[0] ) ) : 'tomorrow' );
	}
	$appr = array_values( array_filter( $q, function ( $x ) {
		return ! empty( $x['ok'] );
	} ) );
	if ( $appr && 'random' !== $s['order'] ) {
		$n = $appr[0];
		printf( '<p>Next Pin: <img src="%s" style="height:80px;vertical-align:middle;margin-right:8px"> <strong>%s</strong> &rarr; <code>%s</code></p>',
			esc_url( $n['image_url'] ), esc_html( $n['title'] ), esc_html( $n['link'] ) );
	}
	printf(
		'<form method="post" action="%s"><input type="hidden" name="action" value="wmpp_publish">%s<button class="button" %s>Publish next Pin now</button></form>',
		esc_url( admin_url( 'admin-post.php' ) ),
		wp_nonce_field( 'wmpp_publish', '_wpnonce', true, false ),
		$appr ? '' : 'disabled'
	);
	printf(
		'<form method="post" action="%s" style="margin-top:8px"><input type="hidden" name="action" value="wmpp_addall">%s<button class="button">Add all published products to the queue</button> <span class="description">Images already pinned or queued are skipped. You can also tick products in Products and choose "Add to Pin queue".</span></form>',
		esc_url( admin_url( 'admin-post.php' ) ),
		wp_nonce_field( 'wmpp_addall', '_wpnonce', true, false )
	);
	$recent = array_slice( array_reverse( $d ), 0, 10 );
	if ( $recent ) {
		echo '<table class="widefat striped" style="max-width:1000px;margin-top:12px"><thead><tr><th>When</th><th>Pin</th><th>Title</th><th>Link</th></tr></thead><tbody>';
		foreach ( $recent as $it ) {
			printf( '<tr><td>%s</td><td>%s</td><td>%s</td><td><code>%s</code></td></tr>',
				esc_html( $it['at'] ?? '' ),
				! empty( $it['pin_id'] ) ? '<a target="_blank" href="https://www.pinterest.com/pin/' . esc_attr( $it['pin_id'] ) . '/">' . esc_html( $it['pin_id'] ) . '</a>' : '<span style="color:#b32d2e">' . esc_html( $it['error'] ?? 'failed' ) . '</span>',
				esc_html( $it['title'] ), esc_html( $it['link'] ) );
		}
		echo '</tbody></table>';
	}

	if ( $held ) {
		echo '<h3>Held by QC (not pinned)</h3><table class="widefat striped" style="max-width:1000px"><thead><tr><th>When</th><th>Title</th><th>Reason</th></tr></thead><tbody>';
		foreach ( array_slice( array_reverse( $held ), 0, 20 ) as $it ) {
			printf( '<tr><td>%s</td><td>%s</td><td style="color:#b32d2e">%s</td></tr>', esc_html( $it['at'] ?? '' ), esc_html( $it['title'] ), esc_html( $it['why'] ?? '' ) );
		}
		echo '</tbody></table>';
	}
	echo '<p class="description">QC before every Pin: approved by you; text only mentions what the shop sells (digital file or unframed printed poster); image never pinned before (file hash); link opens the product page directly (no redirect); image hosted on this shop, loads, at least 600 px wide, under 20 MB; product page published, visible, in stock and answering 200; title, description and alt text within Pinterest limits; image never pinned before; product limit per week.</p>';

	echo '<h2>4. Settings</h2>';
	printf( '<form method="post" action="%s"><input type="hidden" name="action" value="wmpp_save">%s<table class="form-table">', esc_url( admin_url( 'admin-post.php' ) ), wp_nonce_field( 'wmpp_save', '_wpnonce', true, false ) );
	printf( '<tr><th>App ID</th><td><input name="app_id" value="%s" class="regular-text"></td></tr>', esc_attr( $s['app_id'] ) );
	printf( '<tr><th>App secret</th><td><input type="password" name="app_secret" value="" placeholder="%s" class="regular-text" autocomplete="off"></td></tr>', $s['app_secret'] ? 'saved (leave blank to keep)' : '' );
	printf( '<tr><th>Mode</th><td><select name="mode"><option value="sandbox" %s>Sandbox (Trial)</option><option value="production" %s>Production (Standard)</option></select></td></tr>', selected( $s['mode'], 'sandbox', false ), selected( $s['mode'], 'production', false ) );
	printf( '<tr><th>Sandbox token</th><td><input type="password" name="sandbox_token" value="" placeholder="%s" class="regular-text" autocomplete="off"></td></tr>', $s['sandbox_token'] ? 'saved (leave blank to keep)' : '' );
	printf( '<tr><th>Auto publish</th><td><label><input type="checkbox" name="enabled" value="1" %s> On</label></td></tr>', checked( $s['enabled'], 1, false ) );
	printf( '<tr><th>Pins per day</th><td><input type="number" min="1" max="%d" name="per_day" value="%d"> <span class="description">Hard limit %d. New accounts: start with 1 a day and raise slowly. Each Pin needs its own image.</span></td></tr>', WMPP_MAX_DAY, (int) $s['per_day'], WMPP_MAX_DAY );
	printf( '<tr><th>Vary the number</th><td><input type="hidden" name="vary_day" value="0"><label><input type="checkbox" name="vary_day" value="1" %s> Publish 60-100%% of the daily number, different each day</label></td></tr>', checked( $s['vary_day'], 1, false ) );
	printf( '<tr><th>Posting times</th><td><select name="spread"><option value="even" %s>Evenly spaced</option><option value="random" %s>Random</option></select></td></tr>', selected( $s['spread'], 'even', false ), selected( $s['spread'], 'random', false ) );
	printf( '<tr><th>Next Pin</th><td><select name="order"><option value="queue" %s>Queue order (products take turns)</option><option value="random" %s>Random from queue</option></select></td></tr>', selected( $s['order'], 'queue', false ), selected( $s['order'], 'random', false ) );
	printf( '<tr><th>Posting window</th><td><input type="number" min="1" max="24" name="window_hours" value="%d"> hours from the first Pin hour (24 = all day)</td></tr>', (int) $s['window_hours'] );
	printf( '<tr><th>Max Pins per product / 7 days</th><td><input type="number" min="1" max="7" name="url_week_max" value="%d"></td></tr>', (int) $s['url_week_max'] );
	printf( '<tr><th>First Pin hour</th><td><input type="number" min="0" max="23" name="start_hour" value="%d"> (%s)</td></tr>', (int) $s['start_hour'], esc_html( wp_timezone_string() ) );
	printf( '<tr><th>Raise automatically</th><td><label><input type="checkbox" name="ramp_on" value="1" %s> Add</label> <input type="number" min="1" max="50" name="ramp_step" value="%d" style="width:70px"> Pin(s) per day every <input type="number" min="1" max="60" name="ramp_days" value="%d" style="width:70px"> days, up to <input type="number" min="1" max="%d" name="ramp_max" value="%d" style="width:80px"> per day</td></tr>', checked( $s['ramp_on'], 1, false ), (int) $s['ramp_step'], (int) $s['ramp_days'], WMPP_MAX_DAY, (int) $s['ramp_max'] );
	printf( '<tr><th>Stop automatically</th><td>Switch auto publish off after <input type="number" min="1" max="20" name="pause_after" value="%d" style="width:70px"> Pinterest errors in a row</td></tr>', (int) $s['pause_after'] );
	echo '<tr><th colspan="2"><h3 style="margin:0">New products</h3></th></tr>';
	printf( '<tr><th>Auto add</th><td><label><input type="checkbox" name="auto_add" value="1" %s> Queue a product&#8217;s images when it is published</label></td></tr>', checked( $s['auto_add'], 1, false ) );
	printf( '<tr><th>AI label</th><td><label><input type="checkbox" name="ai_default" value="1" %s> Label new Pins as &#8220;AI modified&#8221; on Pinterest</label> <span class="description">(keep on while mockup room photos may be AI generated)</span></td></tr>', checked( $s['ai_default'], 1, false ) );
	printf( '<tr><th>Images to pin</th><td>File name contains <input name="image_match" value="%s" class="regular-text" style="width:160px"> <span class="description">(-pin- = 2:3 Pin images attached to the product; -framed = gallery mockups; empty = every image)</span></td></tr>', esc_attr( $s['image_match'] ) );
	$boards = $connected ? wmpp_boards_cached() : array();
	$opts   = function ( $sel ) use ( $boards ) {
		$h = '<option value="">&mdash;</option>';
		foreach ( $boards as $id => $name ) {
			$h .= sprintf( '<option value="%s" %s>%s</option>', esc_attr( $id ), selected( $sel, (string) $id, false ), esc_html( $name ) );
		}
		if ( $sel && ! isset( $boards[ $sel ] ) ) {
			$h .= sprintf( '<option value="%s" selected>%s</option>', esc_attr( $sel ), esc_html( $sel ) );
		}
		return $h;
	};
	printf( '<tr><th>Default board</th><td><select name="default_board">%s</select></td></tr>', $opts( (string) $s['default_board'] ) );
	$cats = get_terms( array( 'taxonomy' => 'product_cat', 'hide_empty' => false ) );
	if ( is_array( $cats ) ) {
		foreach ( $cats as $c ) {
			printf( '<tr><th>Board for &#8220;%s&#8221;</th><td><select name="board_map[%d]">%s</select></td></tr>', esc_html( $c->name ), (int) $c->term_id, $opts( (string) ( $s['board_map'][ $c->term_id ] ?? '' ) ) );
		}
	}
	printf( '<tr><th>Title templates</th><td><textarea name="title_tpl" rows="4" class="large-text code">%s</textarea><p class="description">One per line, used in turn. Placeholders: {title} {category} {short} {price} {alt}. Max 100 characters.</p></td></tr>', esc_textarea( $s['title_tpl'] ) );
	printf( '<tr><th>Description templates</th><td><textarea name="desc_tpl" rows="4" class="large-text code">%s</textarea><p class="description">One per line, used in turn. Max 800 characters.</p></td></tr>', esc_textarea( $s['desc_tpl'] ) );
	printf( '<tr><th>Alert email</th><td><input type="email" name="alert_email" value="%s" placeholder="%s" class="regular-text"></td></tr>', esc_attr( $s['alert_email'] ), esc_attr( get_option( 'admin_email' ) ) );
	echo '</table>';
	submit_button( 'Save settings' );
	echo '</form>';

	echo '<h2>Log</h2><ul>';
	foreach ( $lg as $l ) {
		printf( '<li style="color:%s">%s &middot; %s</li>', $l['ok'] ? '#1d2327' : '#b32d2e', esc_html( $l['t'] ), esc_html( $l['m'] ) );
	}
	echo '</ul><p style="color:#646970">Redirect URI registered in the Pinterest app: <code>' . esc_html( wmpp_redirect_uri() ) . '</code></p></div>';
}
