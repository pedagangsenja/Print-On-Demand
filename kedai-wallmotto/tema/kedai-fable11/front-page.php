<?php
/**
 * Laman utama Fable 11 versi 2. Tiada gerakan sendiri, tiada popup; gambar hero dimuat dahulu.
 */
defined( 'ABSPATH' ) || exit;

get_header();

$f11_shop  = wc_get_page_permalink( 'shop' );
$f11_hero  = (int) get_option( 'f11_hero_image' );
$f11_room  = f11_attachment_by_file( 'home-sizes-courage-definition' ); // v0.11.59: bilik berbeza daripada hero (My mockup M1293)
if ( ! $f11_room ) {
	$f11_room = f11_attachment_by_file( 'hope-is-a-small-light-poster-framed-6' );
}
$f11_all   = array( 'status' => 'publish', 'limit' => 7, 'orderby' => 'menu_order', 'order' => 'ASC', 'type' => 'variable' );
$f11_picks = wc_get_products( $f11_all + array( 'featured' => true ) ); // v0.11.59: senarai SAMA dengan /shop/?show=picks (produk bertanda Featured)
if ( count( $f11_picks ) < 4 ) {
	$f11_picks = wc_get_products( $f11_all );
}
$f11_new   = wc_get_products( array( 'status' => 'publish', 'limit' => 7, 'orderby' => 'date', 'order' => 'DESC', 'type' => 'variable' ) );
$f11_ship  = f11_three_ship();
$f11_min   = array( 'digital' => 0, 'unframed' => 0 );
$f11_img   = array( 'digital' => 0, 'unframed' => 0 );
foreach ( $f11_picks as $f11_i => $f11_p ) {
	$f11_d = f11_product_data( $f11_p );
	foreach ( array( 'digital', 'unframed' ) as $f11_k ) {
		if ( ! empty( $f11_d['from'][ $f11_k ] ) && ( ! $f11_min[ $f11_k ] || $f11_d['from'][ $f11_k ] < $f11_min[ $f11_k ] ) ) {
			$f11_min[ $f11_k ] = $f11_d['from'][ $f11_k ];
		}
	}
}
$f11_last = array_slice( $f11_picks, -2 );
if ( isset( $f11_last[0] ) ) {
	$f11_img['unframed'] = (int) $f11_last[0]->get_image_id();
}
if ( isset( $f11_last[1] ) ) {
	$f11_img['digital'] = (int) $f11_last[1]->get_image_id();
}
// v0.11.59: gambar kecil dua cara beli = bilik sendiri, supaya poster hero tidak berulang.
foreach ( array( 'digital' => 'home-way-digital', 'unframed' => 'home-way-printed' ) as $f11_k => $f11_f ) {
	$f11_id = f11_attachment_by_file( $f11_f );
	if ( $f11_id ) {
		$f11_img[ $f11_k ] = $f11_id;
	}
}
$f11_see = '<a class="f11-tile f11-tile--band f11-tile--see" href="' . esc_url( $f11_shop ) . '"><span class="f11-tile__h">See all designs</span><span class="f11-tile__go">' . f11_icon( 'chev', 18, '2' ) . '</span></a>';
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<div id="main" class="f11 f11-home">
	<section class="f11-con f11-hero">
		<div class="f11-hero__img"><?php echo $f11_hero ? wp_get_attachment_image( $f11_hero, 'full', false, array( 'loading' => 'eager', 'fetchpriority' => 'high', 'decoding' => 'async', 'sizes' => '(min-width: 1024px) 700px, (min-width: 768px) 60vw, 100vw' ) ) : ''; ?></div>
		<div class="f11-hero__tx">
			<h1>Motivational wall art for the room you work in</h1>
			<p>Pick a design, then choose how you want it: an instant download to print today, or a matte print in five sizes.</p>
			<div class="f11-hero__cta">
				<a class="f11-btn f11-btn--dark" href="<?php echo esc_url( add_query_arg( 'show', 'picks', $f11_shop ) ); ?>">Shop our picks</a>
				<a class="f11-link" href="<?php echo esc_url( add_query_arg( 'show', 'digital', $f11_shop ) ); ?>">How digital downloads work</a>
			</div>
		</div>
	</section>

	<section class="f11-con f11-themes" aria-labelledby="f11-themes-h">
		<h2 class="f11-h2" id="f11-themes-h">Browse by theme</h2>
		<?php echo f11_theme_tiles(); ?>
	</section>

	<section class="f11-con f11-ways" aria-label="Two ways to buy">
		<a class="f11-way" href="<?php echo esc_url( add_query_arg( 'show', 'digital', $f11_shop ) ); ?>">
			<?php echo $f11_img['digital'] ? wp_get_attachment_image( $f11_img['digital'], 'woocommerce_thumbnail', false, array( 'loading' => 'lazy', 'sizes' => '88px', 'alt' => '' ) ) : ''; ?>
			<span class="f11-way__tx"><span class="f11-way__h">Digital file <b><?php echo esc_html( f11_money( $f11_min['digital'] ) ); ?></b></span><span class="f11-way__d">26 print sizes, ready right after payment.</span></span>
		</a>
		<a class="f11-way" href="<?php echo esc_url( $f11_shop ); ?>">
			<?php echo $f11_img['unframed'] ? wp_get_attachment_image( $f11_img['unframed'], 'woocommerce_thumbnail', false, array( 'loading' => 'lazy', 'sizes' => '88px', 'alt' => '' ) ) : ''; ?>
			<span class="f11-way__tx"><span class="f11-way__h">Printed poster <b>From <?php echo esc_html( f11_money( $f11_min['unframed'] ) ); ?></b></span><span class="f11-way__d">Matte poster paper in five sizes. Frame not included.</span></span>
		</a>
	</section>

	<section class="f11-con f11-shopsec" aria-labelledby="f11-shop-h">
		<div class="f11-shopsec__head">
			<h2 class="f11-h2" id="f11-shop-h">Shop posters</h2>
			<a class="f11-link f11-link--sm f11-d" href="<?php echo esc_url( $f11_shop ); ?>">View all designs</a>
		</div>
		<div class="f11-tabs" role="tablist" aria-label="Poster lists">
			<button type="button" class="f11-tab is-on" role="tab" id="f11-tab-picks" aria-selected="true" aria-controls="f11-panel-picks" data-f11-tab>Our picks</button>
			<button type="button" class="f11-tab" role="tab" id="f11-tab-new" aria-selected="false" aria-controls="f11-panel-new" tabindex="-1" data-f11-tab>New</button>
		</div>
		<div class="f11-grid f11-grid--4 f11-grid--home" role="tabpanel" id="f11-panel-picks" aria-labelledby="f11-tab-picks">
			<?php
			foreach ( $f11_picks as $f11_p ) {
				echo f11_card( $f11_p );
			}
			echo $f11_see;
			?>
		</div>
		<div class="f11-grid f11-grid--4 f11-grid--home" role="tabpanel" id="f11-panel-new" aria-labelledby="f11-tab-new" hidden>
			<?php
			foreach ( $f11_new as $f11_p ) {
				echo f11_card( $f11_p );
			}
			echo $f11_see;
			?>
		</div>
	</section>

	<section class="f11-con">
		<div class="f11-band3" data-f11-band3>
			<div>
				<h2 class="f11-band3__h">Three prints ship for <?php echo esc_html( f11_money( $f11_ship['sum'] ) ); ?> in the US</h2>
				<p>That is <?php echo esc_html( f11_money( $f11_ship['each'] ) ); ?> each, instead of <?php echo esc_html( f11_money( $f11_ship['first'] ) ); ?> for one. Mix any designs and sizes up to 18×24.</p>
			</div>
			<a class="f11-btn f11-btn--dark" href="<?php echo esc_url( $f11_shop ); ?>">Shop all posters</a>
		</div>
	</section>

	<section class="f11-con f11-sizes" aria-labelledby="f11-sizes-h">
		<div class="f11-sizes__img"><?php echo $f11_room ? wp_get_attachment_image( $f11_room, 'large', false, array( 'loading' => 'lazy', 'sizes' => '(min-width: 1024px) 560px, 100vw', 'alt' => 'A framed typography poster above a wooden sideboard with a lamp and tulips' ) ) : ''; ?></div>
		<div class="f11-sizes__tx">
			<h2 class="f11-h2" id="f11-sizes-h">Five sizes, from desk to sofa wall</h2>
			<ul class="f11-sizes__list">
				<?php foreach ( f11_sizes() as $f11_z ) : ?>
				<li><b><?php echo esc_html( $f11_z['label'] ); ?> in <small><?php echo esc_html( f11_size_cm_round( $f11_z ) ); ?> cm</small></b> <span><?php echo esc_html( ucfirst( trim( substr( $f11_z['hint'], strlen( $f11_z['label'] ) ) ) ) ); ?></span></li>
				<?php endforeach; ?>
			</ul>
			<a class="f11-link" href="<?php echo esc_url( f11_page_link( 'size-guide' ) ); ?>">See all five sizes to scale</a>
		</div>
	</section>

	<?php echo f11_trust_strip(); ?>
</div>
<?php
get_footer();
