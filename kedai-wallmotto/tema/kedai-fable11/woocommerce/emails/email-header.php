<?php
/**
 * Kepala emel Fable 11 untuk SEMUA emel WooCommerce. Ganti templat email-header.php (versi 10.7.0).
 * Susunan: nama kedai, tajuk, kandungan. Gaya dalam email-styles.php tema ini.
 *
 * @var string $email_heading
 */
defined( 'ABSPATH' ) || exit;

$store_name = $store_name ?? get_bloginfo( 'name', 'display' );
$f11_logo   = get_option( 'woocommerce_email_header_image' );
$f11_pre    = function_exists( 'f11_mail_pre' ) ? f11_mail_pre() : '';
?>
<!DOCTYPE html>
<html <?php language_attributes(); ?>>
	<head>
		<meta http-equiv="Content-Type" content="text/html; charset=<?php bloginfo( 'charset' ); ?>" />
		<meta content="width=device-width, initial-scale=1.0" name="viewport">
		<meta name="color-scheme" content="light">
		<meta name="supported-color-schemes" content="light">
		<title><?php echo esc_html( $store_name ); ?></title>
	</head>
	<body leftmargin="0" marginwidth="0" topmargin="0" marginheight="0" offset="0">
		<?php if ( $f11_pre ) : ?>
		<div id="f11_pre"><?php echo esc_html( $f11_pre ); ?></div>
		<?php endif; ?>
		<table role="presentation" width="100%" id="f11_outer" border="0" cellpadding="0" cellspacing="0">
			<tr>
				<td align="center" id="f11_gutter">
					<table role="presentation" width="600" id="f11_card" border="0" cellpadding="0" cellspacing="0">
						<tr>
							<td id="f11_brand" class="f11-pad">
								<a href="<?php echo esc_url( home_url( '/' ) ); ?>" target="_blank"><?php echo $f11_logo ? '<img src="' . esc_url( $f11_logo ) . '" alt="' . esc_attr( $store_name ) . '" height="28">' : esc_html( $store_name ); ?></a>
							</td>
						</tr>
						<tr>
							<td id="f11_head" class="f11-pad">
								<h1><?php echo esc_html( $email_heading ); ?></h1>
							</td>
						</tr>
						<tr>
							<td id="body_content_inner" class="f11-pad">
