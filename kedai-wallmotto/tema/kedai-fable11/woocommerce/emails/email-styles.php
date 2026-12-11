<?php
/**
 * Gaya emel Fable 11. Ganti templat email-styles.php WooCommerce (versi 10.6.0); WooCommerce menyebariskan CSS ini.
 * Bahagian pertama: bingkai tema ini. Bahagian kedua: kandungan lalai WooCommerce (emel admin, bayaran balik, nota).
 */
defined( 'ABSPATH' ) || exit;

$c  = function_exists( 'f11_mail_colors' ) ? f11_mail_colors() : array( 'ink' => '#17201C', 'sub' => '#57605B', 'line' => '#DDE0DB', 'band' => '#F3F4F1', 'buy' => '#0A7D52' );
$ff = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif";
// phpcs:disable WordPress.Security.EscapeOutput.OutputNotEscaped
?>
body { margin: 0; padding: 0; background-color: <?php echo $c['band']; ?>; -webkit-text-size-adjust: 100%; }
#f11_pre { max-height: 0; overflow: hidden; opacity: 0; font-size: 1px; line-height: 1px; color: <?php echo $c['band']; ?>; }
#f11_outer { background-color: <?php echo $c['band']; ?>; }
#f11_gutter { padding: 24px 12px; }
#f11_card { width: 100%; max-width: 600px; background-color: #ffffff; border: 1px solid <?php echo $c['line']; ?>; border-radius: 6px; }
.f11-pad { padding-left: 32px; padding-right: 32px; }
#f11_brand { padding-top: 24px; padding-bottom: 18px; border-bottom: 1px solid <?php echo $c['line']; ?>; font-family: <?php echo $ff; ?>; font-size: 20px; line-height: 1.2; font-weight: 600; letter-spacing: .01em; text-align: left; }
#f11_brand a { color: <?php echo $c['ink']; ?>; font-weight: 600; text-decoration: none; }
#f11_brand img { display: block; margin: 0; height: 28px; width: auto; }
#f11_head { padding-top: 28px; padding-bottom: 0; }
h1 { margin: 0; font-family: <?php echo $ff; ?>; font-size: 26px; line-height: 1.2; font-weight: 600; letter-spacing: -.01em; color: <?php echo $c['ink']; ?>; text-align: left; }
#body_content_inner { padding-top: 16px; padding-bottom: 32px; font-family: <?php echo $ff; ?>; font-size: 16px; line-height: 1.55; color: <?php echo $c['ink']; ?>; text-align: left; }
#f11_foot { padding-top: 20px; padding-bottom: 24px; border-top: 1px solid <?php echo $c['line']; ?>; font-family: <?php echo $ff; ?>; font-size: 13.5px; line-height: 1.5; color: <?php echo $c['sub']; ?>; text-align: left; }
#f11_foot p { margin: 0 0 8px; }
#f11_foot a { color: <?php echo $c['sub']; ?>; font-weight: 400; text-decoration: underline; }

h2 { display: block; margin: 28px 0 10px; font-family: <?php echo $ff; ?>; font-size: 19px; line-height: 1.25; font-weight: 600; color: <?php echo $c['ink']; ?>; text-align: left; }
h3 { display: block; margin: 16px 0 8px; font-family: <?php echo $ff; ?>; font-size: 16px; line-height: 1.3; font-weight: 600; color: <?php echo $c['ink']; ?>; text-align: left; }
p { margin: 0 0 14px; }
a { color: <?php echo $c['ink']; ?>; font-weight: 400; text-decoration: underline; }
img { border: 0; outline: none; max-width: 100%; height: auto; vertical-align: middle; }
table.td { width: 100%; border-collapse: collapse; border: 1px solid <?php echo $c['line']; ?>; }
th.td, td.td { padding: 10px 12px; border: 1px solid <?php echo $c['line']; ?>; color: <?php echo $c['ink']; ?>; font-family: <?php echo $ff; ?>; font-size: 15px; line-height: 1.4; vertical-align: middle; }
#addresses td { padding: 0 12px 0 0; }
.address { padding: 12px; border: 1px solid <?php echo $c['line']; ?>; color: <?php echo $c['ink']; ?>; font-style: normal; line-height: 1.5; overflow-wrap: anywhere; word-break: break-word; }
.address-email { word-break: break-all; }
ul.wc-item-meta { margin: 6px 0 0; padding: 0; list-style: none; font-size: 14px; color: <?php echo $c['sub']; ?>; }
ul.wc-item-meta li { margin: 2px 0 0; padding: 0; }
ul.wc-item-meta li p { margin: 0; display: inline; }
.wc-item-meta-label { font-weight: 400; margin-right: .25em; }
.text-align-left { text-align: left; }
.text-align-right { text-align: right; }

@media only screen and (max-width: 620px) {
	#f11_gutter { padding: 0 !important; }
	#f11_card { border-left: 0 !important; border-right: 0 !important; border-radius: 0 !important; }
	.f11-pad { padding-left: 20px !important; padding-right: 20px !important; }
	h1 { font-size: 23px !important; }
}
<?php
