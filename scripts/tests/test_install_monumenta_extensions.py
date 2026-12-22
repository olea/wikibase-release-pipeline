import io
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
INSTALLER = "install-monumenta-extensions.py"


class InstallationTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.scripts = self.root / "scripts"
        self.scripts.mkdir()
        for name in (INSTALLER, "monumenta-bundled-extensions.txt"):
            shutil.copyfile(SCRIPTS / name, self.scripts / name)
        self.extensions = self.root / "config" / "extensions"
        self.extensions.mkdir(parents=True)
        self.registry = self.extensions.parent / "Extensions.php"
        self.downloader = self.root / "fixture-downloader.py"
        self.calls = self.root / "calls"
        self.downloader.write_text(
            "import shutil, sys\n"
            "from pathlib import Path\n"
            "name, version = sys.argv[1:]\n"
            "assert version == '1.46', version\n"
            "root = Path(__file__).parent\n"
            "with (root / 'calls').open('a') as calls:\n"
            "    calls.write(f'{name} {version}\\n')\n"
            "shutil.copyfile(root / f'{name}.tar.gz', f'{name}-REL1_46.tar.gz')\n"
        )

    def installer(self, *names):
        return [
            sys.executable,
            str(self.scripts / INSTALLER),
            "--downloader",
            str(self.downloader),
            *names,
        ]

    def install(self, *names, succeeds=True):
        result = subprocess.run(self.installer(*names), text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, succeeds, result.stderr)
        return result

    def fixture(self, name, extra_entry=None):
        with tarfile.open(self.root / f"{name}.tar.gz", "w:gz") as archive:
            body = b'{"name": "Monumenta test fixture", "manifest_version": 2}\n'
            manifest = tarfile.TarInfo(f"{name}/extension.json")
            manifest.size = len(body)
            archive.addfile(manifest, io.BytesIO(body))
            if extra_entry:
                archive.addfile(extra_entry)

    def test_installs_and_registers_only_once(self):
        self.fixture("Example")
        self.install("Example", "Example")
        self.assertTrue((self.extensions / "Example" / "extension.json").is_file())
        expected = "<?php\nwfLoadExtension( 'extensions/Example' );\n"
        self.assertEqual(self.registry.read_text(), expected)
        self.install("Example")
        self.assertEqual(self.registry.read_text(), expected)
        self.assertEqual(self.calls.read_text(), "Example 1.46\n")

    def test_installs_subpagelist3_from_the_mediawiki_146_release(self):
        self.fixture("SubPageList3")
        self.install("SubPageList3")
        self.assertTrue((self.extensions / "SubPageList3" / "extension.json").is_file())
        self.assertEqual(
            self.registry.read_text(),
            "<?php\nwfLoadExtension( 'extensions/SubPageList3' );\n",
        )
        self.assertEqual(self.calls.read_text(), "SubPageList3 1.46\n")

    def test_installs_pdfhandler_and_wikieditor_as_non_bundled(self):
        self.fixture("PdfHandler")
        self.fixture("WikiEditor")
        self.install("PdfHandler", "WikiEditor")
        self.assertTrue((self.extensions / "PdfHandler" / "extension.json").is_file())
        self.assertTrue((self.extensions / "WikiEditor" / "extension.json").is_file())
        self.assertEqual(
            self.registry.read_text(),
            "<?php\n"
            "wfLoadExtension( 'extensions/PdfHandler' );\n"
            "wfLoadExtension( 'extensions/WikiEditor' );\n",
        )
        self.assertEqual(self.calls.read_text(), "PdfHandler 1.46\nWikiEditor 1.46\n")

    def test_preserves_existing_php_and_ignores_commented_registration(self):
        self.fixture("Example")
        original = "<?php\n/*\nwfLoadExtension( 'extensions/Example' );\n*/\n?>\n"
        self.registry.write_text(original)
        self.install("Example")
        self.assertEqual(
            self.registry.read_text(),
            original.replace("?>", "wfLoadExtension( 'extensions/Example' );\n?>"),
        )

    def test_existing_registration_on_opening_tag_line_is_preserved(self):
        self.fixture("Example")
        original = '<?php wfLoadExtension("extensions/Example"); ?>\n'
        self.registry.write_text(original)
        self.install("Example")
        self.assertEqual(self.registry.read_text(), original)

    def test_rejects_bundled_and_invalid_names_before_downloading(self):
        self.assertIn(
            "already ships",
            self.install("Example", "TemplateData", succeeds=False).stderr,
        )
        self.assertIn(
            "Invalid extension", self.install("Example;", succeeds=False).stderr
        )
        self.assertFalse(self.calls.exists())

    def test_rejects_archive_entries_outside_the_extension(self):
        self.fixture("Example", tarfile.TarInfo("AnotherExtension/file.txt"))
        self.assertIn(
            "Unexpected archive entry", self.install("Example", succeeds=False).stderr
        )
        self.assertFalse(self.registry.exists())
        self.assertEqual(list(self.extensions.iterdir()), [])

    def test_rejects_nested_git_metadata(self):
        self.fixture("Example", tarfile.TarInfo("Example/.git/config"))
        self.assertIn(
            "Unexpected archive entry", self.install("Example", succeeds=False).stderr
        )
        self.assertEqual(list(self.extensions.iterdir()), [])

    def test_rejects_archive_links(self):
        entry = tarfile.TarInfo("Example/link")
        entry.type = tarfile.SYMTYPE
        entry.linkname = "extension.json"
        self.fixture("Example", entry)
        self.assertIn(
            "Unexpected archive entry", self.install("Example", succeeds=False).stderr
        )
        self.assertFalse(self.registry.exists())

    def test_failed_batch_preserves_checkout(self):
        original = "<?php\n// existing user configuration\n"
        self.registry.write_text(original)
        self.fixture("Example")
        self.install("Example", "Unavailable", succeeds=False)
        self.assertEqual(self.registry.read_text(), original)
        self.assertEqual(list(self.extensions.iterdir()), [])

    def test_concurrent_runs_share_one_registration_and_download(self):
        self.fixture("Example")
        with subprocess.Popen(
            self.installer("Example"), text=True, stderr=subprocess.PIPE
        ) as first:
            self.install("Example")
            _, stderr = first.communicate(timeout=10)
            self.assertEqual(first.returncode, 0, stderr)
        self.assertEqual(self.registry.read_text().count("wfLoadExtension"), 1)
        self.assertEqual(self.calls.read_text(), "Example 1.46\n")


if __name__ == "__main__":
    unittest.main()
