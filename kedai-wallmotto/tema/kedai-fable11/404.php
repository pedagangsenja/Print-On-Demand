<?php
/**
 * Halaman 404 Fable 11: carian + pautan ke pilihan kedai.
 */
defined( 'ABSPATH' ) || exit;

get_header();
$f11_picks = function_exists( 'wc_get_products' ) ? wc_get_products( array( 'featured' => true, 'limit' => 4, 'status' => 'publish', 'orderby' => 'menu_order', 'order' => 'ASC' ) ) : array();
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<div class="f11 f11-doc f11-nf">
	<div class="f11-con">
		<div class="f11-nf__top" id="main">
			<h1 class="f11-doc__h">We can’t find that page</h1>
			<p class="f11-doc__lead">The link may be old, or the address may have a typo. Search for a poster, or start from one of these.</p>
			<form role="search" aria-label="Search posters" method="get" class="f11-nf__search" action="<?php echo esc_url( home_url( '/' ) ); ?>">
				<label class="f11-sr" for="f11-nf-s">Search posters</label>
				<input type="search" id="f11-nf-s" name="s" placeholder="Search posters" autocomplete="off">
				<input type="hidden" name="post_type" value="product">
				<button type="submit" class="f11-btn f11-btn--dark">Search</button>
			</form>
			<p class="f11-nf__links">
				<a class="f11-link" href="<?php echo esc_url( function_exists( 'wc_get_page_permalink' ) ? wc_get_page_permalink( 'shop' ) : home_url( '/' ) ); ?>">All posters</a>
				<a class="f11-link" href="<?php echo esc_url( f11_page_link( 'faq' ) ); ?>">FAQ</a>
				<a class="f11-link" href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Contact us</a>
			</p>
		</div>
		<?php if ( $f11_picks ) : ?>
		<section class="f11-nf__picks" aria-labelledby="f11-nf-h">
			<h2 class="f11-h2" id="f11-nf-h">Our picks</h2>
			<div class="f11-grid f11-grid--4">
				<?php
				foreach ( $f11_picks as $f11_p ) {
					echo f11_card( $f11_p );
				}
				?>
			</div>
		</section>
		<?php endif; ?>
	</div>
</div>
<?php
get_footer();
