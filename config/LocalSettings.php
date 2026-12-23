<?php

require_once __DIR__ . '/Extensions.php';

$wgSitename = 'Monumenta';
$wgMetaNamespace = 'Proiektu';
$wgLanguageCode = 'eu';

$wgLogos = [
	'1x' => "$wgScriptPath/Logo_MLV.png",
];

$wgWBRepoSettings['enableMulLanguageCode'] = true;
$wgWBRepoSettings['formatterUrlProperty'] = 'P7';
$wgWBRepoSettings['propertyOrderUrl'] = $wgServer . $wgScriptPath . '/index.php?title=MediaWiki:Wikibase-SortedProperties&action=raw&sp_ver=1';
$wgWBRepoSettings['statementSections'] = [
	'item' => [
		'statements' => null,
		'identifiers' => [
			'type' => 'dataType',
			'dataTypes' => [ 'external-id' ],
		],
	],
];

$wgMakeUserPageFromBio = false;
$wgAutoWelcomeNewUsers = true;
$wgConfirmAccountRequestFormItems = [
	'UserName'        => [ 'enabled' => true ],
	'RealName'        => [ 'enabled' => true ],
	'Biography'       => [ 'enabled' => false, 'minWords' => 50 ],
	'AreasOfInterest' => [ 'enabled' => false ],
	'CV'              => [ 'enabled' => false ],
	'Notes'           => [ 'enabled' => true ],
	'Links'           => [ 'enabled' => false ],
	'TermsOfService'  => [ 'enabled' => true ],
];

$wgMaxUploadSize = 1024 * 1024 * 200;
$wgGroupPermissions['autoconfirmed']['upload_by_url'] = false;
$wgAllowCopyUploads = true;
$wgCopyUploadsFromSpecialUpload = true;
# $wgCopyUploadsDomains = '';

// Default site content rights; file upload options remain in MediaWiki:Licenses.
$wgRightsUrl = 'https://creativecommons.org/licenses/by-sa/4.0/';
$wgRightsText = 'Creative Commons Attribution-ShareAlike 4.0 International';

// Project namespaces, with even IDs for content and the following odd IDs for talk.
define( 'NS_ADMIN', 3000 );
define( 'NS_ADMIN_TALK', 3001 );
define( 'NS_BERTSIO', 3002 );
define( 'NS_BERTSIO_TALK', 3003 );
define( 'NS_ERAUZKIN', 3004 );
define( 'NS_ERAUZKIN_TALK', 3005 );
define( 'NS_KOLAZIO', 3006 );
define( 'NS_KOLAZIO_TALK', 3007 );

$wgContentNamespaces[] = NS_BERTSIO;
$wgContentNamespaces[] = NS_ERAUZKIN;
$wgContentNamespaces[] = NS_KOLAZIO;

$wgExtraNamespaces[NS_ADMIN] = 'Admin';
$wgExtraNamespaces[NS_ADMIN_TALK] = 'Admin_talk';
$wgExtraNamespaces[NS_BERTSIO] = 'Bertsio';
$wgExtraNamespaces[NS_BERTSIO_TALK] = 'Bertsio_talk';
$wgExtraNamespaces[NS_ERAUZKIN] = 'Erauzkin';
$wgExtraNamespaces[NS_ERAUZKIN_TALK] = 'Erauzkin_talk';
$wgExtraNamespaces[NS_KOLAZIO] = 'Kolazio';
$wgExtraNamespaces[NS_KOLAZIO_TALK] = 'Kolazio_talk';

$wgNamespaceProtection[NS_ADMIN] = [ 'editadmin' ];
$wgNamespacesWithSubpages[NS_ADMIN] = true;
$wgGroupPermissions['sysop']['editadmin'] = true;

// Rename the existing ProofreadPage namespace without changing its ID.
define( 'NS_PROOFREAD_PAGE', 250 );
define( 'NS_PROOFREAD_PAGE_TALK', 251 );
$wgProofreadPageNamespaceIds['page'] = NS_PROOFREAD_PAGE;
$wgExtraNamespaces[NS_PROOFREAD_PAGE] = 'Iturri';
$wgExtraNamespaces[NS_PROOFREAD_PAGE_TALK] = 'Iturri_talk';
$wgNamespacesWithSubpages[NS_PROOFREAD_PAGE] = true;
$wgNamespacesWithSubpages[NS_PROOFREAD_PAGE_TALK] = true;
$wgNamespaceAliases['Orrialde'] = NS_PROOFREAD_PAGE;
$wgNamespaceAliases['Orrialde_eztabaida'] = NS_PROOFREAD_PAGE_TALK;

// Allow only sysops to add or change Wikibase properties.
$wgNamespaceProtection[WB_NS_PROPERTY] = [ 'editwbprop' ];
$wgGroupPermissions['sysop']['editwbprop'] = true;

// Enable VisualEditor in the approved Monumenta namespaces.
$wgVisualEditorAvailableNamespaces = [
	'Project' => true,
	'File' => false,
	'Extra' => true,
	'Proiektu' => true,
	'Fitxategi' => false,
	'Page' => false,
	'Bertsio' => true,
	'Admin' => true,
	'Erauzkin' => false,
	'Index' => false,
	'_merge_strategy' => 'array_plus',
];

// Enable the enhanced WikiEditor toolbar by default and hide its preference toggle.
$wgDefaultUserOptions['usebetatoolbar'] = 1;
$wgHiddenPrefs[] = 'usebetatoolbar';

// Media settings for ImageMap.
$wgEnableUploads = true;
$wgUseImageMagick = true;
$wgImageMagickConvertCommand = '/usr/bin/convert';
