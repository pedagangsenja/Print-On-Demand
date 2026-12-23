<?php
/**
 * Kandungan halaman produk Fable 11 versi 2 (halaman mendarat pin).
 */
defined( 'ABSPATH' ) || exit;

global $product;

do_action( 'woocommerce_before_single_product' );
if ( post_password_required() ) {
	echo get_the_password_form(); // phpcs:ignore
	return;
}
if ( ! $product->is_type( 'variable' ) ) {
	echo '<div class="f11 f11-con f11-plain"><h1 class="f11-buy__h">' . esc_html( get_the_title() ) . '</h1>';
	woocommerce_template_single_price();
	woocommerce_template_single_add_to_cart();
	echo '</div>';
	return;
}

$d      = f11_product_data( $product );
$main   = (int) $product->get_image_id();
$gal    = array_map( 'intval', $product->get_gallery_image_ids() );
$f11_sz = 0; // imej semua saiz (fail ...-poster-sizes): dipapar sebagai slaid saiz, bukan slaid biasa
foreach ( $gal as $f11_k => $f11_g ) {
	if ( false !== strpos( (string) get_post_meta( $f11_g, '_wp_attached_file', true ), '-poster-sizes' ) ) {
		$f11_sz = (int) $f11_g;
		unset( $gal[ $f11_k ] );
	}
}
$gal    = array_values( $gal );
$slides = array_values( array_filter( array_merge( array( $main ), $gal ) ) );
$cats   = get_the_terms( $product->get_id(), 'product_cat' );
$cat    = ( $cats && ! is_wp_error( $cats ) ) ? $cats[0] : null;
$room   = $main; // gambar bilik penuh (mockup lulus QC), tidak dipotong
foreach ( array_reverse( $gal ) as $f11_g ) { // mockup pandangan jauh terakhir dalam galeri, jika ada
	$f11_gm = wp_get_attachment_metadata( $f11_g );
	if ( ! empty( $f11_gm['width'] ) && $f11_gm['height'] <= 1.2 * $f11_gm['width'] ) { $room = (int) $f11_g; break; }
}
$f11_si = f11_size_images( $product ); // design setiap saiz untuk carta (pratonton saiz hidup)
$cross  = $product->get_cross_sell_ids();
if ( ! $cross ) {
	$cross = wc_get_related_products( $product->get_id(), 4 );
}
$cross = array_slice( $cross, 0, 4 );
$name  = $product->get_name();
if ( function_exists( 'WC' ) && WC()->structured_data ) {
	WC()->structured_data->generate_product_data( $product );
}
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<div id="product-<?php the_ID(); ?>" <?php wc_product_class( 'f11 f11-pdp', $product ); ?>>
	<nav class="f11-con f11-crumb" aria-label="Breadcrumb">
		<a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a> /
		<?php if ( $cat ) : ?>
		<a href="<?php echo esc_url( get_term_link( $cat ) ); ?>"><?php echo esc_html( $cat->name ); ?></a> /
		<?php endif; ?>
		<span aria-current="page"><?php echo esc_html( $name ); ?></span>
	</nav>

	<div class="f11-con f11-pdp__top">
		<div class="f11-pdp__media">
			<div class="f11-gal" data-f11-gal>
				<div class="f11-gal__thumbs">
					<?php foreach ( $slides as $i => $id ) : ?>
					<button type="button" class="f11-gal__th<?php echo 0 === $i ? ' is-on' : ''; ?>" aria-label="Photo <?php echo (int) $i + 1; ?>" data-f11-slide="<?php echo (int) $i; ?>"><?php echo wp_get_attachment_image( $id, 'medium', false, array( 'alt' => '', 'loading' => 'eager', 'fetchpriority' => 'low', 'decoding' => 'async', 'sizes' => '64px' ) ); // v0.11.22 (G13): gambar kecil dimuat terus, saiz ikut kotak sebenar ?></button>
					<?php endforeach; ?>
					<button type="button" class="f11-gal__th f11-gal__th--chart" aria-label="All sizes" data-f11-slide="<?php echo count( $slides ); ?>"><?php echo $f11_sz ? wp_get_attachment_image( $f11_sz, 'medium', false, array( 'alt' => '', 'loading' => 'eager', 'fetchpriority' => 'low', 'decoding' => 'async', 'sizes' => '110px' ) ) : f11_sizechart( 62, '', false, false ); ?><span class="f11-gal__th26">26<br>sizes</span></button>
					<button type="button" class="f11-gal__th f11-gal__th--chart f11-gal__th--get" aria-label="What you get" data-f11-slide="<?php echo count( $slides ) + 1; ?>"><span class="f11-only--pr"><?php echo f11_wyg_icon(); ?></span><span class="f11-only--dg"><?php echo f11_wyg_icon( true ); ?></span></button>
				</div>
				<div class="f11-gal__main">
					<div class="f11-gal__track" data-f11-track tabindex="0" aria-label="Product photos">
						<?php $f11_flat = 0; foreach ( $slides as $i => $id ) : ?>
						<?php $f11_m = wp_get_attachment_metadata( $id ); $f11_tall = ! empty( $f11_m['height'] ) && $f11_m['height'] > 1.2 * $f11_m['width']; ?>
						<?php $f11_img = wp_get_attachment_image( $id, $f11_tall ? 'large' : 'full', false, array( 'class' => 'f11-gal__img', 'loading' => 0 === $i ? 'eager' : 'lazy', 'fetchpriority' => 0 === $i ? 'high' : 'auto', 'decoding' => 'async', 'sizes' => F11_GAL_SIZES ) ); ?>
						<?php if ( $f11_tall ) { $f11_flat = $id; } ?>
						<?php if ( $f11_tall ) : // Design rata (tanpa bingkai, tanpa mockup): WAJIB boleh zum supaya tulisan kecil terbaca. ?>
						<div class="f11-gal__slide f11-gal__slide--fit"><a class="f11-zoom" href="<?php echo esc_url( wp_get_original_image_url( $id ) ); // fail asal: WordPress mengecilkan gambar > 2560 px ?>" data-f11-zoom aria-label="Zoom in on the full design"><?php echo $f11_img; ?><span class="f11-zoom__hint"><?php echo f11_icon( 'search', 16, '1.8' ); ?>Zoom</span></a></div>
						<?php else : ?>
						<div class="f11-gal__slide"><?php echo $f11_img; ?><?php if ( 0 === $i ) : ?><span class="f11-gal__nf">Frame not included</span><?php endif; ?></div>
						<?php endif; ?>
						<?php endforeach; ?>
						<?php if ( $f11_sz ) : // dari 5 fail cetak sebenar; boleh zum supaya label + design 8x10 terbaca ?>
						<div class="f11-gal__slide f11-gal__slide--chart f11-gal__slide--sizes"><a class="f11-zoom" href="<?php echo esc_url( wp_get_original_image_url( $f11_sz ) ); ?>" data-f11-zoom aria-label="Zoom in on all five sizes"><?php echo wp_get_attachment_image( $f11_sz, 'full', false, array( 'class' => 'f11-gal__img', 'loading' => 'lazy', 'decoding' => 'async', 'sizes' => F11_GAL_SIZES ) ); ?><span class="f11-zoom__hint"><?php echo f11_icon( 'search', 16, '1.8' ); ?>Zoom</span></a><?php echo f11_sizes_panels( $f11_sz ); ?></div>
						<?php else : ?>
						<div class="f11-gal__slide f11-gal__slide--chart"><?php echo f11_sizechart( 330, '', true, true, $f11_si ); ?></div>
						<?php endif; ?>
						<div class="f11-gal__slide f11-gal__slide--chart f11-gal__slide--get"><?php echo f11_whatyouget( $product, $f11_flat ); ?></div>
					</div>
					<a class="f11-btn f11-btn--ghost f11-gal__pin" aria-label="Save to Pinterest" href="<?php echo esc_url( f11_pin_url( $product ) ); ?>" target="_blank" rel="noopener"><?php echo f11_icon( 'save', 17, '1.8' ); ?><span>Save<span class="f11-gal__pin-x"> to Pinterest</span></span></a>
				</div>
			</div>
			<p class="f11-gal__note f11-gal__note--d"><?php echo f11_photo_note(); ?></p>
			<div class="f11-studio f11-studio--d"><?php echo f11_studio(); ?></div>
		</div>

		<div class="f11-pdp__box">
			<?php f11_buybox( $product, $d ); ?>
			<?php /* Telefon: nota ilustrasi di bawah kotak beli supaya tajuk + harga masuk skrin pertama. */ ?>
			<p class="f11-gal__note f11-gal__note--m"><?php echo f11_photo_note(); ?></p>
			<?php echo f11_product_about( $product ); ?>
			<div class="f11-acc">
				<?php foreach ( f11_accordion_items( $d ) as $f11_it ) : ?>
				<?php list( $t, $body, $f11_show ) = $f11_it; ?>
				<details class="f11-acc__i" data-f11-show="<?php echo esc_attr( $f11_show ); ?>"<?php echo 'What you get' === $t ? ' open' : ''; ?><?php echo false === strpos( $f11_show, 'landing' ) ? ' hidden' : ''; ?>>
					<summary><span><?php echo esc_html( $t ); ?></span><span class="f11-acc__x" aria-hidden="true"></span></summary>
					<div class="f11-acc__b"><p><?php echo esc_html( $body ); ?></p></div>
				</details>
				<?php endforeach; ?>
			</div>
		</div>
	</div>

	<section class="f11-con f11-space" id="f11-space">
		<?php if ( $room ) : ?>
		<?php
		// "In your space": semua mockup produk boleh dileret (pemilik 19 Dis). Bilik pandangan jauh dahulu, kemudian mockup lain.
		// Fail sama dengan slaid galeri (85vw tanpa 'auto': telefon 3x memilih 1024, bukan 1536), jadi tiada muat turun tambahan.
		$f11_rooms = array( $room );
		foreach ( $slides as $f11_g ) {
			$f11_gm = wp_get_attachment_metadata( $f11_g );
			if ( (int) $f11_g !== (int) $room && ! empty( $f11_gm['width'] ) && $f11_gm['height'] <= 1.2 * $f11_gm['width'] ) {
				$f11_rooms[] = (int) $f11_g;
			}
		}
		$f11_rn = count( $f11_rooms );
		?>
		<div class="f11-space__img"<?php echo $f11_rn > 1 ? ' data-f11-space' : ''; ?>>
			<div class="f11-space__track"<?php echo $f11_rn > 1 ? ' data-f11-space-track tabindex="0" aria-label="Poster shown in ' . (int) $f11_rn . ' rooms"' : ''; ?>>
				<?php foreach ( $f11_rooms as $f11_g ) : ?>
				<div class="f11-space__slide"><?php echo str_replace( 'sizes="auto, ', 'sizes="', wp_get_attachment_image( $f11_g, 'full', false, array( 'loading' => 'lazy', 'decoding' => 'async', 'sizes' => '(min-width: 1024px) 709px, 85vw' ) ) ); ?></div>
				<?php endforeach; ?>
			</div>
			<?php if ( $f11_rn > 1 ) : ?>
			<button type="button" class="f11-space__nav f11-space__nav--prev" data-f11-space-go="-1" aria-label="Previous photo" disabled><?php echo f11_icon( 'chev', 18, '2' ); ?></button>
			<button type="button" class="f11-space__nav f11-space__nav--next" data-f11-space-go="1" aria-label="Next photo"><?php echo f11_icon( 'chev', 18, '2' ); ?></button>
			<div class="f11-space__dots" aria-hidden="true"><?php echo '<span class="is-on"></span>' . str_repeat( '<span></span>', $f11_rn - 1 ); ?></div>
			<?php endif; ?>
		</div>
		<?php endif; ?>
		<div class="f11-space__txt">
			<h2 class="f11-h2">In your space</h2>
			<?php $f11_cap = trim( wp_get_attachment_caption( $room ) ); // v0.11.11: carta saiz kedua dibuang (pemilik 19 Dis); pratonton saiz hidup kekal di bawah butang saiz. ?>
			<?php if ( $f11_cap ) : ?><p><?php echo esc_html( $f11_cap ); ?></p><?php endif; ?>
		</div>
	</section>

	<?php if ( $cross ) : ?>
	<section class="f11-con f11-rel">
		<div class="f11-rel__h"><h2 class="f11-h2"><span class="f11-rel__pr">Add a second print, it ships for <?php echo esc_html( f11_money( $d['extra'] ) ); ?> in the US</span><span class="f11-rel__dg">More designs to download</span></h2><a class="f11-link" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">View all</a></div>
		<div class="f11-grid f11-grid--4">
			<?php
			foreach ( $cross as $cid ) {
				$cp = wc_get_product( $cid );
				if ( $cp && $cp->is_visible() ) {
					echo f11_card( $cp, true );
				}
			}
			?>
		</div>
	</section>
	<?php endif; ?>

	<?php echo f11_size_guide_dialog( $product, $d ); ?>
	<div class="f11-sticky" data-f11-sticky aria-hidden="true">
		<?php echo wp_get_attachment_image( $main, 'medium', false, array( 'class' => 'f11-sticky__img', 'alt' => '', 'loading' => 'lazy' ) ); ?>
		<div class="f11-sticky__t"><div class="f11-sticky__a" data-f11-st-a><?php echo esc_html( $name ); ?></div><div class="f11-sticky__b" data-f11-st-b>From <?php echo esc_html( f11_money( $d['from'] ? min( $d['from'] ) : 0 ) ); ?></div><div class="f11-sticky__nf">Frame not included</div></div>
		<button type="button" class="f11-btn f11-btn--buy" data-f11-st-btn tabindex="-1">Choose a format</button>
	</div>
</div>
<?php
$json           = $d;
$json['shipFrom'] = min( f11_ship_table()['unframed'] );
$json['sizes']  = array_map(
	function ( $z ) {
		return array( 'label' => $z['label'], 'hint' => $z['hint'], 'cm' => f11_size_cm( $z ) );
	},
	f11_sizes()
);
$json['api']    = esc_url_raw( rest_url( 'wc/store/v1/' ) );
$json['cartUrl'] = wc_get_cart_url();
echo '<script type="application/json" id="f11-product-data">' . wp_json_encode( $json ) . '</script>';
// phpcs:enable
do_action( 'woocommerce_after_single_product' );
