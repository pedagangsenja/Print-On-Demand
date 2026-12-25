<?php
/**
 * Halaman maklumat Fable 11 (About, Contact, Shipping, Returns, FAQ, Size guide, How to print, Licence,
 * Privacy, Terms, Accessibility): tajuk, satu ayat pembuka, kandungan, menu halaman bantuan.
 * Halaman akaun WooCommerce (tidak dipakai: kedai tanpa akaun) kekal dengan templat Kadence.
 */
defined( 'ABSPATH' ) || exit;

$f11_hak = f11_is_hak_view(); // v0.11.51: borang batal pesanan (EU, UK) ialah satu-satunya halaman akaun yang dibuka kepada pembeli.
if ( function_exists( 'is_account_page' ) && is_account_page() && ! $f11_hak ) {
	include get_template_directory() . '/page.php';
	return;
}

get_header();
the_post();
$f11_slug = get_post_field( 'post_name', get_the_ID() );
$f11_help = f11_is_help_page();
$f11_name = $f11_hak ? 'Withdraw from an order' : get_the_title();
$f11_lead = $f11_hak ? 'For orders to the EU, the UK, Norway, Iceland and Liechtenstein, where you have 14 days to change your mind.' : ( has_excerpt() ? do_shortcode( get_post_field( 'post_excerpt', get_the_ID() ) ) : '' );
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
<div class="f11 f11-doc<?php echo $f11_help ? '' : ' f11-doc--narrow'; ?>">
	<div class="f11-con f11-doc__in">
		<nav class="f11-crumb" aria-label="Breadcrumb"><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a> / <span><?php echo esc_html( $f11_name ); ?></span></nav>
		<div class="f11-doc__cols">
			<?php echo $f11_help ? f11_help_nav( 'f11-doc__nav f11-doc__nav--side' ) : ''; ?>
			<div class="f11-doc__main" id="main">
				<h1 class="f11-doc__h"><?php echo esc_html( $f11_name ); ?></h1>
				<?php if ( $f11_lead ) : ?>
				<p class="f11-doc__lead"><?php echo wp_kses_post( $f11_lead ); ?></p>
				<?php endif; ?>
				<div class="f11-prose<?php echo $f11_hak ? ' f11-hak' : ''; ?>">
					<?php echo $f11_hak ? f11_hak_intro() : ''; ?>
					<?php the_content(); ?>
				</div>
				<?php if ( $f11_help && 'contact' !== $f11_slug ) : ?>
				<aside class="f11-doc__ask" aria-labelledby="f11-ask-h">
					<?php echo f11_icon( 'mail', 26, '1.5' ); ?>
					<div>
						<h2 id="f11-ask-h">Still have a question?</h2>
						<p>Write to <?php echo esc_html( f11_brand_email() ); ?> or use the contact form. We aim to reply within 24 hours.</p>
						<a class="f11-btn f11-btn--ghost f11-btn--sm" href="<?php echo esc_url( f11_page_link( 'contact' ) ); ?>">Contact us</a>
					</div>
				</aside>
				<?php endif; ?>
			</div>
		</div>
	</div>
</div>
<?php
get_footer();
