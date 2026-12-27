<?php
/**
 * Carian poster (v0.11.61, Audit Web 6 no. 1 dan 2). Satu set peraturan untuk tiga tempat yang mencari poster:
 *   1. halaman hasil carian (?s=),
 *   2. cadangan semasa menaip dalam kotak carian (Store API WooCommerce),
 *   3. pembeli AI (WooCommerce UCP, POST /wc/ucp/v1/catalog/search, yang memakai Store API yang sama).
 * Dahulu 1 tidak kenal kata biasa pembeli ("inspirational", "quotes", "8x10"), manakala 2 dan 3 hanya memadan TAJUK,
 * jadi "gym" kosong walaupun ada tema Gym.
 *
 * Peraturan: poster dipapar jika MANA-MANA kata padan dengan tajuk, huraian, tema (kategori, tag), jenis atau ayat pada poster.
 *   - Kata umum (poster, quote, printable, saiz yang memang dijual ...) benar bagi semua poster kedai ini, jadi ia tidak menapis;
 *     jika hanya kata umum yang ditaip, semua poster dipapar.
 *   - Kata seerti ditukar kepada kata yang memang dipakai dalam katalog (f11_search_synonyms).
 *   - Perkara yang tiada dalam kedai (kitchen, christmas, bible, canvas ...) kekal tanpa hasil: jangan tambah di sini sehingga posternya ada.
 * Susunan: padan paling banyak kata, kemudian tajuk, kemudian susunan kedai.
 */
defined( 'ABSPATH' ) || exit;

/** Saiz (inci) yang kedai ini ada: lima saiz poster cetak + semua saiz dalam fail digital. Setiap satu array( lebar, tinggi ). */
function f11_search_sizes() {
	static $out = null;
	if ( null === $out ) {
		$out = array();
		foreach ( f11_sizes() as $z ) {
			$out[] = array( (float) $z['w'], (float) $z['h'] );
		}
		foreach ( f11_digital_files() as $f ) {
			preg_match_all( '/(\d+(?:\.\d+)?)×(\d+(?:\.\d+)?)(\s*cm)?/u', preg_replace( '/\([^)]*\)/u', '', $f[2] ), $m, PREG_SET_ORDER );
			foreach ( $m as $x ) {
				$k     = empty( $x[3] ) ? 1 : 2.54;
				$out[] = array( $x[1] / $k, $x[2] / $k );
			}
		}
	}
	return $out;
}

/** Saiz yang ditaip ada dalam kedai? Diterima dalam inci atau cm bulat ("30x40" = 12×16 in), mana-mana sisi dahulu. */
function f11_search_has_size( $a, $b ) {
	$w = min( (float) $a, (float) $b );
	$h = max( (float) $a, (float) $b );
	foreach ( f11_search_sizes() as $z ) {
		if ( ( abs( $z[0] - $w ) < 0.01 && abs( $z[1] - $h ) < 0.01 ) || ( abs( $z[0] * 2.54 - $w ) <= 1.5 && abs( $z[1] * 2.54 - $h ) <= 1.5 ) ) {
			return true;
		}
	}
	return false;
}

/** Kata penghubung dan kata niat membeli: diabaikan. */
function f11_search_stopwords() {
	return explode( ' ', 'the and for with that this these those your you are from our his her its out not but can has have was were will all any some who what which when where how why there here they them then also just only been being does did doing let lets into over under less than about near around on off per plus very really most more much many find show looking look search want need get buy shop shopping order store online price prices priced cheap cheaper affordable budget dollar dollars usd sale discount deal deals best good great nice cool top new newest popular trending unique beautiful pretty amazing perfect ideal quality premium free shipping ship like something anything thing things please help' );
}

/** Kata umum: benar bagi semua poster kedai ini. */
function f11_search_is_generic( $w ) {
	$words = '(?:poster|print|printed|printing|printable|wall|art|arts|artwork|decor|decoration|decorative|sign|signage|quote|quotation|saying|phrase|slogan|word|wording|text|lettering|letter|font|typographic|typography|typographical|graphic|design|picture|pic|image|piece'
		. '|minimal|minimalist|minimalism|minimalistic|simple|modern|contemporary|clean|aesthetic'
		. '|digital|download|downloadable|instant|file|jpg|jpeg|pdf|unframed|matte|paper'
		. '|size|sized|inch|inche|small|medium|large|big|huge|giant|oversized|vertical|portrait'
		. '|home|house|apartment|room|living|space|gallery|set|bundle|collection'
		. '|gift|present|giftable|housewarming|men|man|women|woman|him|dad|father|mom|mum|mother|husband|wife|boyfriend|girlfriend|brother|sister|son|daughter|teen|teenager|adult)';
	if ( preg_match( '/^' . $words . '(?:s|es)?$/', $w ) ) {
		return true;
	}
	// Sedang menaip ("quo", "print") atau tersilap satu huruf pada kata yang paling biasa.
	foreach ( array( 'quotes', 'poster', 'printable', 'typography', 'minimalist', 'digital', 'download', 'decor' ) as $g ) {
		if ( 0 === strpos( $g, $w ) || f11_search_close( $w, $g ) ) {
			return true;
		}
	}
	return false;
}

/** Majlis: diabaikan bila pembeli mencari hadiah ("christmas gift", "birthday gift for dad"), kerana poster mana pun boleh jadi hadiah. */
function f11_search_occasions() {
	return explode( ' ', 'christmas xmas holiday birthday anniversary wedding valentine valentines easter graduation graduate retirement farewell mothers fathers day secret santa stocking' );
}

/**
 * Kata seerti: array( kata dalam katalog dipisah "|", awalan kata pembeli ).
 * Awalan "motivat" padan motivation, motivational, motivated ... Tanda "=" = kata itu tepat sahaja, kerana ia serupa kata lain
 * (mental / metal, college / collage, script / scripture). Setiap kata katalog di sini mesti memang wujud dalam huraian, tema atau jenis poster.
 */
function f11_search_synonyms() {
	return apply_filters(
		'f11_search_synonyms',
		array(
			array( 'motivat', 'motivat inspir encourag uplift positiv affirm mindset empower life lifestyle believe' ),
			array( 'gym', 'gym fitness workout exercis training trainer athlet sport bodybuild weightlift weights =crossfit lifting muscle runner running' ),
			array( 'funny|joke', 'funny fun humor humour joke sarcas hilarious comedy comic witty laugh snark silly prank' ),
			array( 'office', 'office workplace workspace cubicle corporate boss manager coworker colleague cowork meeting employee staff career conference' ),
			array( 'work|ambition|earn|goal', 'work working hard hustl grind success discipline entrepreneur business achiev winne ambitio ceo money wealth' ),
			array( 'courage', 'courage brave bravery strong strength fear fearless warrior resilien confiden' ),
			array( 'hope|courage|kinder|rest', 'hope hopeful comfort heal healing grief sympathy recovery anxiety depression care caring support =mental' ),
			array( 'study|learn|dorm|first step', 'classroom teacher teaching school student studen study studying =college dorm university graduat education homeschool learn' ),
			array( 'quit|patient|work|step|progress', 'persever persist consisten patien focus habit routine commit determin' ),
			array( 'future|goal|ambition', 'future goal dream plan planning vision' ),
			array( 'start', 'start begin beginning starting' ),
			array( 'peace|calm|gentle', 'peace peaceful calm calming zen relax mindful meditat serene soothing' ),
			array( 'gratitude|thankful', 'gratitude grateful thankful thankfulness blessed blessing appreciat' ),
			array( 'rest|bedroom', 'rest resting sleep nap tired burnout bedtime cozy cosy' ),
			array( 'kinder|gentle', 'kind kinder kindness gentle compassion' ),
			array( 'joy|good', 'joy joys joyful happy happiness =cheerful' ),
			array( 'progress|step', 'progress step steps growth improv' ),
			array( 'gym|calm', 'yoga pilates' ),
			array( 'ambition|courage|manifesto', 'leader leadership' ),
			array( 'definition', 'definition dictionary meaning noun' ),
			array( 'manifesto|rules', 'manifesto rule rules list' ),
			array( 'script', '=script cursive calligraph handwrit handletter brush' ),
			array( 'cream', 'cream beige neutral ivory tan warm' ),
			array( 'black', 'black dark monochrom' ),
			array( 'navy|blue', 'navy blue indigo =colorful colourful' ),
			array( 'green', 'green sage forest emerald olive' ),
			array( 'pink', 'pink blush rose =girly pastel' ),
			array( 'red', '=red burgundy maroon wine brick rust terracotta' ),
		)
	);
}

/** Frasa: disemak sebelum kata satu-satu. Kunci = regex, nilai = kata dalam katalog. */
function f11_search_phrases() {
	return array(
		'new year(?:\'?s)?(?: resolutions?)?|resolutions?'            => 'start|future|goal',
		'mental health|self[ -]?(?:love|care|worth|esteem)'           => 'hope|courage|peace|kinder|rest|gentle',
		'never (?:give up|quit)|(?:don\'?t|do not) (?:give up|quit)|keep going|hold on' => 'quit|hold on|next step',
		'first (?:step|day|job)|fresh start|new (?:beginnings?|start|job|chapter)'      => 'start|first step',
		'off[ -]?white'                                               => 'cream',
		'b ?& ?w|b\/w'                                                => 'black',
	);
}

/** Kata $w sama dengan $key, sedang ditaip ke arahnya (4 huruf ke atas), atau tersilap satu huruf (kata 6 huruf ke atas). */
function f11_search_close( $w, $key ) {
	$k = strlen( $key );
	$n = strlen( $w );
	if ( 0 === strpos( $w, $key ) || ( $n >= 4 && 0 === strpos( $key, $w ) ) ) {
		return true;
	}
	return $k >= 6 && $n >= 5 && $w[0] === $key[0] && levenshtein( substr( $w, 0, $k ), $key ) <= 1;
}

/** Kata seerti bagi satu kata pembeli: senarai kata katalog, atau null. Padanan tepat dan awalan dahulu, kemudian yang hampir. */
function f11_search_synonym( $w ) {
	$near = null;
	foreach ( f11_search_synonyms() as $row ) {
		foreach ( explode( ' ', $row[1] ) as $key ) {
			// Kata pendek mesti sama tepat (atau jamak): "tan" bukan "tango", "list" bukan "listen".
			$exact = '=' === $key[0] || strlen( $key ) <= 4;
			$key   = ltrim( $key, '=' );
			if ( $exact ? preg_match( '/^' . $key . 's?$/', $w ) : 0 === strpos( $w, $key ) ) {
				return explode( '|', $row[0] );
			}
			if ( null === $near && ! $exact && f11_search_close( $w, $key ) ) {
				$near = explode( '|', $row[0] );
			}
		}
	}
	return $near;
}

/**
 * Pecahkan ayat carian. Pulangkan array( 'groups' => senarai kumpulan kata (padan mana-mana satu), 'all' => true jika semua poster dipapar ).
 */
function f11_search_parse( $raw ) {
	$s = str_replace( array( '’', '‘', '`', '´', '“', '”' ), array( "'", "'", "'", "'", '"', '"' ), html_entity_decode( (string) $raw, ENT_QUOTES, 'UTF-8' ) );
	$s = remove_accents( trim( $s ) );
	$s = function_exists( 'mb_strtolower' ) ? mb_strtolower( $s ) : strtolower( $s );

	$groups = array();
	$any    = false;
	$add    = static function ( $needles ) use ( &$groups ) {
		$groups[ implode( '|', $needles ) ] = $needles;
	};

	// Saiz: "8x10", "8 by 10 inch", "30 × 40 cm", "A4".
	$unit = '(?:"|\'\'|in(?:ch(?:es)?)?\b|cm\b)?';
	$s    = preg_replace_callback(
		'/(\d+(?:\.\d+)?)\s*' . $unit . '\s*(?:x|×|\*|by\b)\s*(\d+(?:\.\d+)?)\s*' . $unit . '/u',
		static function ( $m ) use ( &$any, $add ) {
			if ( f11_search_has_size( $m[1], $m[2] ) ) {
				$any = true;
			} else {
				$add( array( $m[1] . 'x' . $m[2] ) );
			}
			return ' ';
		},
		$s
	);
	if ( preg_match( '/\ba[1-5]\b/', $s ) ) { // f11_digital_files(): A5 hingga A1.
		$any = true;
	}
	foreach ( f11_search_phrases() as $re => $needles ) {
		$n = 0;
		$s = preg_replace( '/(?<![\w\'])(?:' . $re . ')(?![\w])/u', ' ', $s, -1, $n );
		if ( $n ) {
			$add( explode( '|', $needles ) );
		}
	}

	$gift = (bool) preg_match( '/\b(?:gift|present)s?\b/', $s );
	$raws = array();
	foreach ( preg_split( '/[^\p{L}\p{N}\']+/u', $s, -1, PREG_SPLIT_NO_EMPTY ) as $w ) {
		$w = str_replace( "'", '', preg_replace( "/'(?:s|ll|re|ve|d|t|m)?$/", '', trim( $w, "'" ) ) );
		if ( ( function_exists( 'mb_strlen' ) ? mb_strlen( $w ) : strlen( $w ) ) < 3 || is_numeric( $w ) ) {
			continue;
		}
		$raws[] = $w;
		if ( in_array( $w, f11_search_stopwords(), true ) || ( $gift && in_array( $w, f11_search_occasions(), true ) ) ) {
			continue;
		}
		if ( f11_search_is_generic( $w ) ) {
			$any = true;
			continue;
		}
		$syn = f11_search_synonym( $w );
		$add( $syn ? $syn : array( strlen( $w ) > 4 ? preg_replace( '/(?<![su])s$/', '', $w ) : $w ) );
	}
	if ( ! $groups && ! $any ) { // Hanya kata penghubung ("you", "all"): cari seperti yang ditaip.
		foreach ( $raws ? $raws : array( trim( $s ) ) as $w ) {
			if ( '' !== $w ) {
				$add( array( $w ) );
			}
		}
	}
	return array( 'groups' => array_slice( array_values( $groups ), 0, 8 ), 'all' => ! $groups );
}

/**
 * Syarat SQL: satu lajur mengandungi satu kata, dari AWAL kata ("round" bukan "background", "cow" bukan "coworker").
 * Kata 3 huruf mesti sama tepat atau jamak ("car" bukan "carry"). LIKE dahulu supaya REGEXP hanya diuji pada baris yang mungkin.
 */
function f11_search_col( $col, $n ) {
	global $wpdb;
	$re = '(^|[^[:alnum:]])' . preg_quote( $n ) . ( strlen( $n ) <= 3 ? 's?([^[:alnum:]]|$)' : '' ); // phpcs:ignore WordPress.PHP.PregQuoteDelimiter
	return $wpdb->prepare( "($col LIKE %s AND $col REGEXP %s)", '%' . $wpdb->esc_like( $n ) . '%', $re ); // phpcs:ignore WordPress.DB.PreparedSQL
}

/** Syarat SQL bagi satu kumpulan kata: mana-mana kata ada dalam tajuk, huraian, tema, jenis atau ayat poster. */
function f11_search_sql( $needles ) {
	global $wpdb;
	$p  = $wpdb->posts;
	$or = array();
	foreach ( $needles as $n ) {
		foreach ( array( "$p.post_title", "$p.post_excerpt", "$p.post_content" ) as $col ) {
			$or[] = f11_search_col( $col, $n );
		}
		$or[] = "EXISTS (SELECT 1 FROM {$wpdb->term_relationships} f11tr INNER JOIN {$wpdb->term_taxonomy} f11tt ON f11tt.term_taxonomy_id = f11tr.term_taxonomy_id INNER JOIN {$wpdb->terms} f11t ON f11t.term_id = f11tt.term_id WHERE f11tr.object_id = $p.ID AND f11tt.taxonomy IN ('product_cat','product_tag') AND " . f11_search_col( 'f11t.name', $n ) . ')';
		$or[] = "EXISTS (SELECT 1 FROM {$wpdb->postmeta} f11pm WHERE f11pm.post_id = $p.ID AND f11pm.meta_key IN ('_f11_words','_f11_kind') AND " . f11_search_col( 'f11pm.meta_value', $n ) . ')';
	}
	return '(' . implode( ' OR ', $or ) . ')';
}

/** Tapisan dan susunan bagi satu ayat carian: array( 'where' => syarat atau '', 'order' => susunan ikut kaitan ). */
function f11_search_clauses( $raw ) {
	global $wpdb;
	$q     = f11_search_parse( $raw );
	$parts = array_map( 'f11_search_sql', $q['groups'] );
	$score = array();
	foreach ( $parts as $sql ) {
		$score[] = "(CASE WHEN $sql THEN 1 ELSE 0 END)";
	}
	$title = array( $wpdb->prepare( "(CASE WHEN {$wpdb->posts}.post_title LIKE %s THEN 2 ELSE 0 END)", '%' . $wpdb->esc_like( trim( (string) $raw ) ) . '%' ) );
	foreach ( $q['groups'] as $g ) {
		$title[] = $wpdb->prepare( "(CASE WHEN {$wpdb->posts}.post_title LIKE %s THEN 1 ELSE 0 END)", '%' . $wpdb->esc_like( $g[0] ) . '%' );
	}
	return array(
		'where' => $parts ? '(' . implode( ' OR ', $parts ) . ')' : '',
		'order' => ( count( $score ) > 1 ? '(' . implode( ' + ', $score ) . ') DESC, ' : '' ) . '(' . implode( ' + ', $title ) . ") DESC, {$wpdb->posts}.menu_order ASC",
	);
}

/* ---------- 1. Halaman hasil carian ---------- */

/** Carian utama laman (bukan wp-admin)? */
function f11_search_is_main( $q ) {
	return ! is_admin() && $q->is_main_query() && $q->is_search() && '' !== trim( (string) $q->get( 's' ) );
}

add_filter(
	'posts_search',
	static function ( $search, $q ) {
		global $wpdb;
		if ( ! f11_search_is_main( $q ) ) {
			return $search;
		}
		$c = f11_search_clauses( $q->get( 's' ) );
		return ( $c['where'] ? ' AND ' . $c['where'] : '' ) . ( is_user_logged_in() ? '' : " AND ({$wpdb->posts}.post_password = '') " );
	},
	20,
	2
);

// Susunan ikut kaitan hanya bila pembeli tidak memilih susunan lain (Newest, A to Z).
add_filter(
	'posts_search_orderby',
	static function ( $orderby, $q ) {
		if ( ! f11_search_is_main( $q ) || ! in_array( (string) $q->get( 'orderby' ), array( '', 'relevance' ), true ) ) {
			return $orderby;
		}
		return f11_search_clauses( $q->get( 's' ) )['order'];
	},
	20,
	2
);

/* ---------- 2, 3. Store API (cadangan semasa menaip) dan pembeli AI ---------- */

// WooCommerce (StoreApi\Utilities\ProductQuery) memadan "search" dengan tajuk dan SKU sahaja, dalam posts_clauses keutamaan 10.
// Nilai itu dialih ke medan sendiri supaya padanan tajuk itu tidak jalan, kemudian carian kedai ditambah di bawah.
add_action(
	'pre_get_posts',
	static function ( $q ) {
		$s = $q->get( 'search' );
		if ( is_string( $s ) && '' !== trim( $s ) && 'product' === $q->get( 'post_type' ) ) {
			$q->set( 'f11_search', trim( $s ) );
			$q->set( 'search', '' );
		}
	}
);

add_filter(
	'posts_clauses',
	static function ( $c, $q ) {
		global $wpdb;
		$s = (string) $q->get( 'f11_search' );
		if ( '' === $s ) {
			return $c;
		}
		$f = f11_search_clauses( $s );
		if ( $f['where'] ) {
			$or = array( $f['where'] );
			if ( preg_match( '/^\S*\d\S*$/', $s ) ) { // Satu kata dengan nombor: mungkin SKU.
				$or[] = $wpdb->prepare( "EXISTS (SELECT 1 FROM {$wpdb->prefix}wc_product_meta_lookup f11l WHERE f11l.product_id = {$wpdb->posts}.ID AND f11l.sku LIKE %s)", '%' . $wpdb->esc_like( $s ) . '%' );
			}
			$c['where'] .= ' AND (' . implode( ' OR ', $or ) . ')';
		}
		if ( in_array( $q->get( 'orderby' ), array( '', 'date', 'date ID' ), true ) ) { // Susunan lalai API; susunan yang diminta (harga, tajuk ...) kekal.
			$c['orderby'] = $f['order'] . ( '' !== trim( (string) $c['orderby'] ) ? ', ' . $c['orderby'] : '' );
		}
		return $c;
	},
	20,
	2
);
