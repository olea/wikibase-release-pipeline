<?php

// Enable the extensions supplied by the WBS image.
wfLoadExtension( 'Cite' );
wfLoadExtension( 'CiteThisPage' );
wfLoadExtension( 'WikiEditor' );
wfLoadExtension( 'CodeEditor' );
wfLoadExtension( 'ImageMap' );
wfLoadExtension( 'Poem' );
wfLoadExtension( 'TemplateData' );
wfLoadExtension( 'MultimediaViewer' );
wfLoadExtension( 'PageImages' );
wfLoadExtension( 'PdfHandler' );
wfLoadExtension( 'Thanks' );
$wgFileExtensions[] = 'pdf';

wfLoadExtension( 'extensions/WikibaseLexeme' );
wfLoadExtension( 'extensions/WikibaseLexemeCirrusSearch' );
$wgLexemeUseCirrus = true;

wfLoadExtension( 'extensions/Wikisource' );
wfLoadExtension( 'extensions/ProofreadPage' );
$wgWikisourceEnableOcr = false;

wfLoadExtension( 'extensions/TemplateSandbox' );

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
