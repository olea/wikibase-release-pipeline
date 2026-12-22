# Wikibase Suite configuration

This directory contains configuration files used by Wikibase Suite (WBS). Some files are generated during first setup. Back up this folder regularly, because it can contain local changes, passwords, and generated service configuration.

Monumenta tracks its non-secret MediaWiki customizations in `LocalSettings.php`. Keep the WBS setup-generated `require_once __DIR__ . '/Extensions.php';` include at the top so registrations in `Extensions.php` load. Keep credentials in the Ansible Vault or generated `.env`, not in this file. Ansible copies the committed file into persistent configuration and restarts `wikibase` and `wikibase-jobrunner` when it changes.

Find information on how to run WBS in the [top-level README](../README.md).

## Monumenta extensions

From the deployment checkout, use Python 3.12 or later to install non-bundled extensions for MediaWiki `1.46.2`. Pass the canonical extension directory names.

```bash
python3 scripts/install-monumenta-extensions.py TemplateSandbox
```

The installer uses `~/2026-cosas-tmp/mw-extension-download/mw-extension-download` by default. Use `--downloader /path/to/mw-extension-download` for another checkout of that tool. The installer passes `1.46` to select the `REL1_46` extension release. Verify extension compatibility on the pinned MediaWiki `1.46.2` runtime.

The script extracts extensions into `config/extensions/` and registers them in `config/Extensions.php`. A retry preserves existing extension directories and registrations. For bundled extensions, use the image copy. Review and track the extracted directories and `config/Extensions.php` in Git.

Run the local tests with `python3 -B -m unittest discover -s scripts/tests -p test_install_monumenta_extensions.py`. The tests use local archives and a fixture downloader.
