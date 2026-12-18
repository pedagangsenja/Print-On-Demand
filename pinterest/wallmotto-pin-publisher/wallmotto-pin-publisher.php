<?php
/**
 * Plugin Name: Wallmotto Pin Publisher
 * Description: Connects wallmotto.com to Pinterest (API v5, OAuth) and publishes queued product Pins on a daily schedule.
 * Version: 0.2.0
 * Author: Wallmotto
 * Requires at least: 6.4
 * Requires PHP: 8.0
 * License: GPL-2.0-or-later
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'WMPP_VER', '0.2.0' );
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
		'alert_email'   => '',
		'url_week_max'  => 2, // max Pins per product URL in 7 days (spam guard)
	);
	return array_merge( $d, (array) get_option( WMPP_OPT, array() ) );
}

function wmpp_save_settings( $in ) {
	$s = wmpp_settings();
	foreach ( array( 'app_id', 'mode', 'alert_email' ) as $k ) {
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
		$s['per_day'] = max( 1, min( 25, (int) $in['per_day'] ) );
	}
	if ( isset( $in['url_week_max'] ) ) {
		$s['url_week_max'] = max( 1, min( 7, (int) $in['url_week_max'] ) );
	}
	if ( isset( $in['start_hour'] ) ) {
		$s['start_hour'] = max( 0, min( 23, (int) $in['start_hour'] ) );
	}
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
	$added = 0;
	$skip  = 0;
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
		$seen[ $img ] = 1;
		$q[]          = array(
			'qid'         => substr( md5( $img . microtime() ), 0, 10 ),
			'board_id'    => sanitize_text_field( $it['board_id'] ),
			'title'       => mb_substr( sanitize_text_field( $it['title'] ), 0, 100 ),
			'description' => mb_substr( sanitize_textarea_field( $it['description'] ), 0, 800 ),
			'link'        => esc_url_raw( $it['link'] ),
			'alt_text'    => mb_substr( sanitize_text_field( $it['alt_text'] ?? '' ), 0, 500 ),
			'image_url'   => $img,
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

function wmpp_publish_next( $why = 'schedule' ) {
	$q = wmpp_queue();
	if ( ! $q ) {
		wmpp_alert( 'Pin queue is empty. No Pin was published.' );
		return new WP_Error( 'wmpp', 'Queue empty' );
	}
	// Spam guard: skip items whose product URL already got url_week_max Pins in the last 7 days.
	$s     = wmpp_settings();
	$count = array();
	$since = time() - 7 * DAY_IN_SECONDS;
	foreach ( wmpp_done() as $d ) {
		if ( ! empty( $d['pin_id'] ) && ( $d['mode'] ?? '' ) === $s['mode'] && strtotime( $d['at'] ?? '' ) >= $since ) {
			$u           = strtok( $d['link'], '?' );
			$count[ $u ] = ( $count[ $u ] ?? 0 ) + 1;
		}
	}
	$idx = null;
	foreach ( $q as $i => $cand ) {
		if ( ( $count[ strtok( $cand['link'], '?' ) ] ?? 0 ) < (int) $s['url_week_max'] ) {
			$idx = $i;
			break;
		}
	}
	if ( null === $idx ) {
		$msg = 'No Pin published: every queued product already has ' . (int) $s['url_week_max'] . ' Pins this week. Add more products to the queue.';
		wmpp_log( $msg, false );
		wmpp_alert( $msg );
		return new WP_Error( 'wmpp', $msg );
	}
	if ( $idx > 0 ) { // move the chosen item to the front
		$pick = array_splice( $q, $idx, 1 );
		array_unshift( $q, $pick[0] );
	}
	$it = $q[0];
	$r  = wmpp_api(
		'POST',
		'/pins',
		array(
			'board_id'     => $it['board_id'],
			'title'        => $it['title'],
			'description'  => $it['description'],
			'link'         => $it['link'],
			'alt_text'     => $it['alt_text'],
			'media_source' => array(
				'source_type' => 'image_url',
				'url'         => $it['image_url'],
			),
		),
		true
	);
	if ( is_wp_error( $r ) ) {
		++$q[0]['tries'];
		$msg = 'Pin failed (' . $why . ', try ' . $q[0]['tries'] . '): ' . $it['title'] . ' | ' . $r->get_error_message();
		if ( $q[0]['tries'] >= 3 ) {
			$it['error'] = $r->get_error_message();
			$it['at']    = current_time( 'mysql' );
			$d           = wmpp_done();
			$d[]         = $it;
			update_option( WMPP_DONE, $d, false );
			array_shift( $q );
			$msg .= ' | removed from queue after 3 tries';
		}
		update_option( WMPP_Q, $q, false );
		wmpp_log( $msg, false );
		wmpp_alert( $msg );
		return $r;
	}
	array_shift( $q );
	update_option( WMPP_Q, $q, false );
	$it['pin_id'] = $r['id'] ?? '';
	$it['at']     = current_time( 'mysql' );
	$it['mode']   = wmpp_settings()['mode'];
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

register_activation_hook(
	__FILE__,
	function () {
		if ( ! wp_next_scheduled( 'wmpp_tick' ) ) {
			wp_schedule_event( time() + 300, 'hourly', 'wmpp_tick' );
		}
	}
);
register_deactivation_hook(
	__FILE__,
	function () {
		wp_clear_scheduled_hook( 'wmpp_tick' );
	}
);
add_action(
	'init',
	function () { // self-heal if the event was lost
		if ( ! wp_next_scheduled( 'wmpp_tick' ) ) {
			wp_schedule_event( time() + 300, 'hourly', 'wmpp_tick' );
		}
	}
);

// Posts inside a 12-hour window from start_hour, spaced evenly: per_day posts, gap = 12h / per_day.
function wmpp_due() {
	$s = wmpp_settings();
	if ( ! $s['enabled'] ) {
		return false;
	}
	$tz    = wp_timezone();
	$now   = new DateTimeImmutable( 'now', $tz );
	$start = $now->setTime( (int) $s['start_hour'], 0 );
	if ( $now < $start ) {
		$start = $start->modify( '-1 day' );
	}
	$since = $now->getTimestamp() - $start->getTimestamp();
	if ( $since >= 12 * HOUR_IN_SECONDS ) {
		return false;
	}
	$gap   = (int) floor( 12 * HOUR_IN_SECONDS / max( 1, (int) $s['per_day'] ) );
	$slot  = $start->getTimestamp() + (int) floor( $since / $gap ) * $gap;
	$last  = (int) get_option( 'wmpp_last_post', 0 );
	return $last < $slot;
}

add_action(
	'wmpp_tick',
	function () {
		update_option( 'wmpp_last_tick', time(), false );
		if ( wmpp_due() ) {
			wmpp_publish_next( 'schedule' );
		}
	}
);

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
						'connected'        => ! empty( $t['access_token'] ),
						'access_days_left' => isset( $t['expires_at'] ) ? floor( ( $t['expires_at'] - time() ) / DAY_IN_SECONDS ) : null,
						'refresh_days_left' => isset( $t['refresh_expires_at'] ) ? floor( ( $t['refresh_expires_at'] - time() ) / DAY_IN_SECONDS ) : null,
						'queue'            => count( wmpp_queue() ),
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
						return array( 'queue' => wmpp_queue(), 'done' => wmpp_done() );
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
		$in['enabled'] = empty( $in['enabled'] ) ? 0 : 1;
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

	echo '<h2>2. Publish</h2>';
	printf( '<p>Mode: <strong>%s</strong>. Queue: <strong>%d</strong> Pins waiting, %d done. Schedule: %s, %d Pin(s) per day from %02d:00 (%s).</p>',
		'sandbox' === $s['mode'] ? 'Sandbox (Trial access, Pins visible only to you)' : 'Production',
		count( $q ), count( $d ), $s['enabled'] ? 'ON' : 'OFF', (int) $s['per_day'], (int) $s['start_hour'], esc_html( wp_timezone_string() ) );
	if ( $q ) {
		$n = $q[0];
		printf( '<p>Next Pin: <img src="%s" style="height:80px;vertical-align:middle;margin-right:8px"> <strong>%s</strong> &rarr; <code>%s</code></p>',
			esc_url( $n['image_url'] ), esc_html( $n['title'] ), esc_html( $n['link'] ) );
	}
	printf(
		'<form method="post" action="%s"><input type="hidden" name="action" value="wmpp_publish">%s<button class="button" %s>Publish next Pin now</button></form>',
		esc_url( admin_url( 'admin-post.php' ) ),
		wp_nonce_field( 'wmpp_publish', '_wpnonce', true, false ),
		$q ? '' : 'disabled'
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

	echo '<h2>3. Settings</h2>';
	printf( '<form method="post" action="%s"><input type="hidden" name="action" value="wmpp_save">%s<table class="form-table">', esc_url( admin_url( 'admin-post.php' ) ), wp_nonce_field( 'wmpp_save', '_wpnonce', true, false ) );
	printf( '<tr><th>App ID</th><td><input name="app_id" value="%s" class="regular-text"></td></tr>', esc_attr( $s['app_id'] ) );
	printf( '<tr><th>App secret</th><td><input type="password" name="app_secret" value="" placeholder="%s" class="regular-text" autocomplete="off"></td></tr>', $s['app_secret'] ? 'saved (leave blank to keep)' : '' );
	printf( '<tr><th>Mode</th><td><select name="mode"><option value="sandbox" %s>Sandbox (Trial)</option><option value="production" %s>Production (Standard)</option></select></td></tr>', selected( $s['mode'], 'sandbox', false ), selected( $s['mode'], 'production', false ) );
	printf( '<tr><th>Sandbox token</th><td><input type="password" name="sandbox_token" value="" placeholder="%s" class="regular-text" autocomplete="off"></td></tr>', $s['sandbox_token'] ? 'saved (leave blank to keep)' : '' );
	printf( '<tr><th>Auto publish</th><td><label><input type="checkbox" name="enabled" value="1" %s> On</label></td></tr>', checked( $s['enabled'], 1, false ) );
	printf( '<tr><th>Pins per day</th><td><input type="number" min="1" max="25" name="per_day" value="%d"></td></tr>', (int) $s['per_day'] );
	printf( '<tr><th>Max Pins per product / 7 days</th><td><input type="number" min="1" max="7" name="url_week_max" value="%d"></td></tr>', (int) $s['url_week_max'] );
	printf( '<tr><th>First Pin hour</th><td><input type="number" min="0" max="23" name="start_hour" value="%d"> (%s)</td></tr>', (int) $s['start_hour'], esc_html( wp_timezone_string() ) );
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
