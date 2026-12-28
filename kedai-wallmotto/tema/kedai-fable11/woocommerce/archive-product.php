<?php
/**
 * Halaman senarai Fable 11 versi 2: kedai, kategori, hasil carian produk.
 */
defined( 'ABSPATH' ) || exit;

get_header( 'shop' );

global $wp_query;
$f11_total = (int) $wp_query->found_posts;
$f11_paged = max( 1, (int) get_query_var( 'paged' ) );
$f11_shown = min( $f11_total, $f11_paged * f11_per_page() );
$f11_show  = isset( $_GET['show'] ) ? sanitize_title( wp_unslash( $_GET['show'] ) ) : ''; // phpcs:ignore
if ( is_search() ) {
	$f11_title = 'Results for “' . get_search_query() . '”';
} elseif ( is_product_taxonomy() ) {
	$f11_title = single_term_title( '', false ) . ' posters';
} elseif ( 'picks' === $f11_show ) {
	$f11_title = 'Our picks';
} elseif ( 'digital' === $f11_show ) {
	$f11_title = 'Digital downloads';
} elseif ( isset( $_GET['orderby'] ) && 'date' === $_GET['orderby'] ) { // phpcs:ignore
	$f11_title = 'New posters'; // pautan menu "New"
} else {
	$f11_title = 'All posters';
}
$f11_next = ( $f11_paged < (int) $wp_query->max_num_pages ) ? get_pagenum_link( $f11_paged + 1 ) : '';
// Carian tanpa hasil: tiada penapis atau susunan, hanya cadangan jalan keluar.
$f11_blank = is_search() && ! $f11_total;
$f11_showc = $f11_total >= f11_count_min(); // kiraan hanya dipapar bila katalog besar (kedai kecil nampak lemah)
if ( $f11_blank ) {
	$f11_title = 'No results for “' . get_search_query() . '”';
}
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<div id="main" class="f11 f11-list">
	<div class="f11-con">
		<nav class="f11-crumb" aria-label="Breadcrumb"><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a> / <span><?php echo esc_html( $f11_title ); ?></span></nav>
		<div class="f11-list__head">
			<h1 class="f11-page-h"><?php echo esc_html( $f11_title ); ?><?php if ( ! $f11_blank && $f11_showc ) : ?> <span class="f11-page-h__n"><?php echo esc_html( $f11_total . ( 1 === $f11_total ? ' design' : ' designs' ) ); ?></span><?php endif; ?></h1>
			<?php if ( ! $f11_blank ) : ?>
			<div class="f11-list__tools">
				<button type="button" class="f11-btn f11-btn--ghost f11-list__fbtn" aria-controls="f11-filter" aria-expanded="false" data-f11-open="f11-filter"><?php echo f11_icon( 'filter', 20 ); ?>Filter</button>
				<?php echo f11_sort_form(); ?>
			</div>
			<?php endif; ?>
		</div>
		<?php if ( 'digital' === $f11_show ) : ?>
		<p class="f11-list__note">Every design comes as an instant download for <?php echo esc_html( f11_money( 9.90 ) ); ?>: 26 print sizes from 4×5 to 24×36 in. Open a design and the digital file is already selected.</p>
		<?php endif; ?>
		<?php echo f11_koleksi_intro(); ?>
		<?php echo f11_theme_pills(); ?>
		<?php if ( $f11_blank ) : ?>
		<div class="f11-list__blank">
			<p>Check the spelling, try one word instead of a phrase, or pick a theme from the menu.</p>
			<a class="f11-btn f11-btn--dark" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">See all posters</a>
		</div>
		<?php
			$f11_picks = wc_get_products( array( 'featured' => true, 'limit' => 4, 'status' => 'publish', 'orderby' => 'menu_order', 'order' => 'ASC' ) );
			if ( $f11_picks ) :
				echo '<section class="f11-list__picks" aria-labelledby="f11-picks-h"><h2 class="f11-h2" id="f11-picks-h">Our picks</h2><div class="f11-grid f11-grid--4">';
				foreach ( $f11_picks as $f11_pk ) {
					echo f11_card( $f11_pk );
				}
				echo '</div></section>';
			endif;
		else :
			?>
		<div class="f11-list__body">
			<?php echo f11_filter_panel(); ?>
			<div class="f11-list__main">
				<?php if ( have_posts() ) : ?>
				<div class="f11-grid f11-grid--list" data-f11-grid>
					<?php
					$f11_i = 0;
					$GLOBALS['f11_eager_cards'] = 4; // Baris pertama: 2 kad di telefon, 4 di desktop.
					while ( have_posts() ) {
						the_post();
						$f11_p = wc_get_product( get_the_ID() );
						if ( ! $f11_p ) {
							continue;
						}
						echo f11_card( $f11_p );
						$f11_i++;
						if ( 1 === $f11_paged && 4 === $f11_i && 'digital' !== $f11_show ) {
							echo f11_tile_three();
						}
						if ( 1 === $f11_paged && 8 === $f11_i && 'digital' !== $f11_show ) {
							echo f11_tile_size();
						}
					}
					?>
				</div>
				<div class="f11-list__more">
					<p data-f11-shown<?php echo ( $f11_next || $f11_showc ) ? '' : ' hidden'; ?>>Showing <?php echo (int) $f11_shown; ?> of <?php echo (int) $f11_total; ?> designs</p>
					<?php if ( $f11_next ) : ?>
					<a class="f11-btn f11-btn--ghost" href="<?php echo esc_url( $f11_next ); ?>" data-f11-more-link>Load more designs</a>
					<?php endif; ?>
				</div>
				<?php else : ?>
				<div class="f11-list__none">
					<p>No designs match this yet.</p>
					<a class="f11-btn f11-btn--dark" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">See all posters</a>
				</div>
				<?php endif; ?>
			</div>
		</div>
		<?php echo f11_koleksi_about(); ?>
		<?php endif; ?>
	</div>
	<?php echo f11_trust_strip( 'digital' === $f11_show ); ?>
</div>
<?php
get_footer( 'shop' );
