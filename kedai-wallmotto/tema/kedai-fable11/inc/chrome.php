<?php
/**
 * Kepala dan kaki laman Fable 11.
 */
defined( 'ABSPATH' ) || exit;

function f11_nav_items( $class ) {
	if ( has_nav_menu( 'f11_main' ) ) {
		return wp_nav_menu(
			array(
				'theme_location' => 'f11_main',
				'container'      => false,
				'menu_class'     => $class,
				'depth'          => 1,
				'echo'           => false,
				'fallback_cb'    => false,
			)
		);
	}
	$out = '';
	// Tiada menu WordPress ditetapkan: guna pautan kedai yang sama dengan kaki laman.
	foreach ( f11_shop_links() as $t => $u ) {
		$out .= '<li><a href="' . esc_url( $u ) . '">' . esc_html( $t ) . '</a></li>';
	}
	return '<ul class="' . esc_attr( $class ) . '">' . $out . '</ul>';
}

function f11_util_links( $more = false ) {
	$out  = '';
	$list = array( 'Shipping' => 'shipping-and-delivery', 'Returns' => 'returns-and-replacements', 'Contact' => 'contact' );
	if ( $more ) { // menu telefon: pautan bantuan penuh (bar atas desktop kekal tiga)
		$list = array( 'Track your order' => 'track-order', 'Shipping and delivery' => 'shipping-and-delivery', 'Returns and replacements' => 'returns-and-replacements', 'Size guide' => 'size-guide', 'FAQ' => 'faq', 'Our studio' => 'about', 'Contact us' => 'contact' );
	}
	foreach ( $list as $t => $slug ) {
		$p    = get_page_by_path( $slug );
		$out .= '<a href="' . esc_url( $p ? get_permalink( $p ) : '#' ) . '">' . esc_html( $t ) . '</a>';
	}
	return $out;
}

/**
 * Pautan troli. Kiraan diisi oleh skrip (selamat untuk halaman yang dicache).
 * Blok Mini-Cart WooCommerce sengaja tidak dipakai di sini: ia menambah kira-kira 144 KB CSS dan 75 KB skrip pada setiap halaman.
 */
function f11_cart_link() {
	if ( ! function_exists( 'WC' ) ) {
		return '';
	}
	return '<a class="f11-cart" href="' . esc_url( wc_get_cart_url() ) . '" data-f11-cart>' . f11_icon( 'bag', 22 ) . '<span class="f11-cart__t">Cart (<span data-f11-count>0</span>)</span><span class="f11-cart__n" data-f11-count aria-hidden="true">0</span></a>';
}

function f11_header() {
	if ( function_exists( 'f11_is_slim' ) && f11_is_slim() ) {
		f11_header_slim();
		return;
	}
	$t      = f11_ship_table();
	$first  = f11_money( min( $t['unframed'] ) );
	$extra  = f11_money( $t['extra'] );
	$ti     = f11_ship_table( 'intl' );
	$first_i = f11_money( min( $ti['unframed'] ) );
	$open   = function_exists( 'is_shop' ) && ( is_front_page() || is_shop() || is_product_taxonomy() || is_search() );
	$simple = function_exists( 'is_checkout' ) && is_checkout();
	?>
	<div class="f11-util" role="region" aria-label="Shipping information">
		<div class="f11-con f11-util__in">
			<span class="f11-util__d">Made to order and shipped to the US and most other countries. US orders are printed in the USA. US shipping from <?php echo esc_html( $first ); ?>, international from <?php echo esc_html( $first_i ); ?>.</span>
			<span class="f11-util__m"><span class="f11-util__mx">Printed to order. </span>US orders are printed in the USA.</span>
			<span class="f11-util__links"><?php echo f11_util_links(); // phpcs:ignore ?></span>
		</div>
	</div>
	<header class="f11-head<?php echo $open ? ' is-open' : ''; ?><?php echo $simple ? ' is-simple' : ''; ?>" id="masthead">
		<div class="f11-con f11-head__top">
			<div class="f11-head__left"><button type="button" class="f11-ib" aria-label="Menu" aria-controls="f11-drawer" aria-expanded="false" data-f11-open="f11-drawer"><?php echo f11_icon( 'menu', 23 ); // phpcs:ignore ?></button></div>
			<a class="f11-logo" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php bloginfo( 'name' ); ?></a>
			<form role="search" aria-label="Site search" method="get" class="f11-search" id="f11-search" action="<?php echo esc_url( home_url( '/' ) ); ?>">
				<label class="f11-sr" for="f11-s">Search posters</label>
				<input type="search" id="f11-s" name="s" value="<?php echo esc_attr( get_search_query() ); ?>" placeholder="Search by word or theme" autocomplete="off">
				<input type="hidden" name="post_type" value="product">
				<button type="submit" aria-label="Search"><?php echo f11_icon( 'search', 20, '1.8' ); // phpcs:ignore ?></button>
			</form>
			<div class="f11-head__right">
				<button type="button" class="f11-ib f11-head__stoggle" aria-label="Search" aria-controls="f11-search" aria-expanded="false" data-f11-search><?php echo f11_icon( 'search', 23 ); // phpcs:ignore ?></button>
				<?php echo f11_cart_link(); // phpcs:ignore ?>
			</div>
		</div>
		<nav class="f11-nav" aria-label="Shop categories"><div class="f11-con"><?php echo f11_nav_items( 'f11-nav__list' ); // phpcs:ignore ?></div></nav>
	</header>
	<div class="f11-drawer" id="f11-drawer" hidden>
		<div class="f11-drawer__panel" role="dialog" aria-modal="true" aria-label="Menu">
			<div class="f11-drawer__head"><span class="f11-logo"><?php bloginfo( 'name' ); ?></span><button type="button" class="f11-ib" aria-label="Close menu" data-f11-close><?php echo f11_icon( 'x', 23 ); // phpcs:ignore ?></button></div>
			<?php
			// Menu telefon bermula dengan "All posters" (Test Drive 13 Dis, dapatan 11): jalur kategori tiada pautan ke semua poster.
			echo preg_replace( '/^\s*(<ul[^>]*>)/', '$1<li><a href="' . esc_url( wc_get_page_permalink( 'shop' ) ) . '">All posters</a></li>', f11_nav_items( 'f11-drawer__list' ), 1 ); // phpcs:ignore
			?>
			<div class="f11-drawer__sub"><?php echo f11_util_links( true ); // phpcs:ignore ?></div>
		</div>
		<div class="f11-drawer__scrim" data-f11-close></div>
	</div>
	<?php
}

function f11_paybadges() {
	$uri = get_stylesheet_directory_uri() . '/assets/img/pay/';
	$out = '';
	foreach ( f11_pay_methods() as $f => $n ) {
		$out .= '<span class="f11-pay__b f11-pay__b--' . esc_attr( $f ) . '"><img src="' . esc_url( $uri . $f . '.svg' ) . '" alt="' . esc_attr( $n ) . '" width="40" height="26" loading="lazy" decoding="async"></span>';
	}
	return '<div class="f11-pay" aria-label="Accepted payment methods">' . $out . '</div>';
}

function f11_trust_strip( $digital = false ) {
	$out = '';
	foreach ( f11_trust_rows( $digital ) as $r ) {
		if ( ! $digital && 'mail' === $r[0] ) { // v0.11.12: emel sudah ada di kaki laman tepat di bawah jalur ini (Audit Web 3: ulangan)
			continue;
		}
		$out .= '<div class="f11-trust__i">' . f11_icon( $r[0], 26, '1.5' ) . '<div><div class="f11-trust__t">' . esc_html( $r[1] ) . '</div><div class="f11-trust__d">' . esc_html( $r[2] ) . '</div></div></div>';
	}
	return '<section class="f11-con f11-trust" aria-label="Why buy from us">' . $out . '</section>';
}

function f11_footer() {
	if ( function_exists( 'f11_is_slim' ) && f11_is_slim() ) {
		f11_footer_slim();
		return;
	}
	$name = get_bloginfo( 'name' );
	?>
	<footer class="f11-foot" id="colophon">
		<div class="f11-con f11-foot__grid">
			<div class="f11-foot__brand">
				<div class="f11-logo"><?php echo esc_html( $name ); ?></div>
				<p>Typography posters designed by an independent studio and printed to order.</p>
				<p><a class="f11-link" href="mailto:<?php echo esc_attr( f11_brand_email() ); ?>"><?php echo esc_html( f11_brand_email() ); ?></a></p>
				<p><a class="f11-link" href="<?php echo esc_url( F11_PINTEREST ); ?>" target="_blank" rel="me noopener">Follow us on Pinterest</a></p>
			</div>
			<?php foreach ( f11_footer_cols() as $h => $links ) : ?>
			<nav class="f11-foot__col" aria-label="<?php echo esc_attr( $h ); ?>">
				<div class="f11-foot__h"><?php echo esc_html( $h ); ?></div>
				<?php foreach ( $links as $l => $u ) : ?>
				<a href="<?php echo esc_url( $u ); ?>"><?php echo esc_html( $l ); ?></a>
				<?php endforeach; ?>
			</nav>
			<?php endforeach; ?>
		</div>
		<div class="f11-con"><div class="f11-foot__bar">
			<span>© <?php echo esc_html( gmdate( 'Y' ) . ' ' . $name ); ?>. Designed independently. Printed to order. Prices in US dollars. <button type="button" class="f11-foot__ck" data-f11-cookie aria-haspopup="dialog">Cookie settings</button></span>
			<?php echo f11_paybadges(); // phpcs:ignore ?>
		</div></div>
	</footer>
	<div class="f11-ck" id="f11-ck" role="dialog" aria-modal="false" aria-labelledby="f11-ck-h" hidden>
		<h2 class="f11-ck__h" id="f11-ck-h">Cookie settings</h2>
		<p class="f11-ck__p">The cart cookie is always on, because the shop needs it. Measurement tools load only if you allow them. They help us see how visitors find and use the shop.</p>
		<p class="f11-ck__s" data-f11-ck-state></p>
		<?php /* v0.11.12 (Audit Web 3, 19 Dis): lawatan pertama = jalur nipis di bawah skrin supaya tajuk, harga dan butang tidak tertutup. */ ?>
		<p class="f11-ck__q">Allow optional measurement cookies? <a href="<?php echo esc_url( home_url( '/privacy/' ) ); ?>">Privacy</a></p>
		<div class="f11-ck__b"><button type="button" class="f11-btn f11-btn--dark f11-btn--sm" data-f11-ck="yes"><span class="f11-ck__l">Allow measurement</span><span class="f11-ck__t">Allow</span></button><button type="button" class="f11-btn f11-btn--ghost f11-btn--sm" data-f11-ck="no">No thanks</button></div>
	</div>
	<?php
}
