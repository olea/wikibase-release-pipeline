<?php

wfLoadExtension( 'extensions/WikibaseLexeme' );
wfLoadExtension( 'extensions/WikibaseLexemeCirrusSearch' );
$wgLexemeUseCirrus = true;

wfLoadExtension( 'extensions/Wikisource' );
wfLoadExtension( 'extensions/ProofreadPage' );
$wgWikisourceEnableOcr = false;

wfLoadExtension( 'extensions/TemplateSandbox' );
wfLoadExtension( 'TemplateData' );

wfLoadExtension( 'MultimediaViewer' );
wfLoadExtension( 'PageImages' );
wfLoadExtension( 'extensions/PdfHandler' );
$wgFileExtensions[] = 'pdf';

wfLoadExtension( 'extensions/MediaSearch' );
// Use Monumenta's own APIs for results and entity autocomplete.
$wgMediaSearchExternalSearchUri = '';
$wgMediaSearchExternalEntitySearchBaseUri = '';

wfLoadExtension( 'extensions/CommonsMetadata' );
$wgCommonsMetadataSetTrackingCategories = true;

wfLoadExtension( 'extensions/PagedTiffHandler' );
wfLoadExtension( 'extensions/VipsScaler' );
// Use VIPS for TIFF thumbnails at half the original width or smaller.
$wgVipsOptions = [
	[
		'conditions' => [
			'mimeType' => 'image/tiff',
			'minShrinkFactor' => 2,
		],
	],
];
wfLoadExtension( 'extensions/ConfirmAccount' );
wfLoadExtension( 'extensions/SubPageList3' );
wfLoadExtension( 'extensions/WikiEditor' );
