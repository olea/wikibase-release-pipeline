#!/usr/bin/env python3

import argparse
import fcntl
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

MEDIAWIKI_VERSION = "1.46.2"
EXTENSION_RELEASE = MEDIAWIKI_VERSION.rsplit(".", 1)[0]
DEFAULT_DOWNLOADER = Path.home() / "2026-cosas-tmp/mw-extension-download/mw-extension-download"
SCRIPT_DIR = Path(__file__).resolve().parent
PHP_ITEM = re.compile(
    rb"(?<![\w>:])wfLoadExtension\s*\(\s*(?P<quote>['\"])"
    rb"(?P<path>extensions/[A-Za-z][A-Za-z0-9_-]*)(?P=quote)\s*\)\s*;"
    rb"|'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|/\*.*?\*/"
    rb"|(?://|\#)(?:(?!\?>)[^\r\n])*|(?P<close>\?>)",
    re.S,
)


def archive_extension(name, downloader, staging):
    download = staging / "downloads" / name
    download.mkdir(parents=True)
    subprocess.run([sys.executable, str(downloader), name, EXTENSION_RELEASE], cwd=download, check=True)
    archives = list(download.glob("*.tar.gz"))
    if len(archives) != 1 or archives[0].is_symlink() or not archives[0].is_file():
        raise ValueError(f"Expected one downloaded tarball for {name}.")

    unpack = staging / "unpacked"
    unpack.mkdir(exist_ok=True)
    with tarfile.open(archives[0], "r:gz") as archive:
        members = archive.getmembers()
        paths = set()
        for member in members:
            path = PurePosixPath(member.name)
            if (
                not path.parts
                or path.parts[0] != name
                or any(part in {"..", ".git"} for part in path.parts)
                or not (member.isdir() or member.isfile())
                or path in paths
            ):
                raise ValueError(f"Unexpected archive entry for {name}: {member.name!r}")
            paths.add(path)
        archive.extractall(unpack, members=members, filter="data")
    validate_extension(unpack / name)
    return unpack / name


def validate_extension(directory):
    manifest = directory / "extension.json"
    if directory.is_symlink() or manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"Expected a regular extension.json in {directory.name}.")
    if not isinstance(json.loads(manifest.read_text(encoding="utf-8")), dict):
        raise ValueError(f"Expected an extension manifest object in {directory.name}.")


def register_extensions(current, names):
    if not re.match(rb"(?:\xef\xbb\xbf)?\s*<\?php(?=\s|$)", current):
        raise ValueError("config/Extensions.php must start with a PHP opening tag.")

    # Scan complete strings and comments so examples inside them are ignored.
    items = list(PHP_ITEM.finditer(current))
    existing = {match["path"] for match in items if match["path"]}
    registrations = []
    for name in names:
        path = f"extensions/{name}".encode("ascii")
        if path not in existing:
            registrations.append(b"wfLoadExtension( '" + path + b"' );")
    if not registrations:
        return current

    closes = [match for match in items if match["close"]]
    if len(closes) > 1 or (closes and current[closes[0].end():].strip()):
        raise ValueError("config/Extensions.php must use a single PHP block.")
    boundary = closes[0].start() if closes else len(current)
    body = current[:boundary]
    newline = b"\r\n" if b"\r\n" in body else b"\n"
    if not body.endswith(b"\n"):
        body += newline
    return body + newline.join(registrations) + newline + current[boundary:]


def install_extensions(names, downloader):
    config = SCRIPT_DIR.parent / "config"
    extensions = config / "extensions"
    registry = config / "Extensions.php"
    if config.is_symlink() or extensions.is_symlink() or not extensions.is_dir():
        raise ValueError("Expected a real config/extensions directory in the deployment repository.")

    # Serialize installers without leaving a lock file in the checkout.
    directory = os.open(config, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        if registry.is_symlink() or (registry.exists() and not registry.is_file()):
            raise ValueError("Expected config/Extensions.php to be a regular file.")
        current = registry.read_bytes() if registry.exists() else b"<?php\n"
        updated = register_extensions(current, names)

        with tempfile.TemporaryDirectory(prefix=".monumenta-extensions-", dir=config) as temporary:
            staging = Path(temporary)
            prepared = []
            for name in names:
                destination = extensions / name
                if destination.exists() or destination.is_symlink():
                    validate_extension(destination)
                else:
                    prepared.append((archive_extension(name, downloader, staging), destination))

            new_registry = staging / registry.name
            if updated != current:
                mode = 0o644
                if registry.exists():
                    mode = stat.S_IMODE(registry.stat().st_mode) & 0o777
                descriptor = os.open(new_registry, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
                with os.fdopen(descriptor, "wb") as handle:
                    handle.write(updated)

            moved = []
            try:
                for source, destination in prepared:
                    source.rename(destination)
                    moved.append((source, destination))
                if updated != current:
                    new_registry.replace(registry)
            except OSError:
                for source, destination in reversed(moved):
                    destination.rename(source)
                raise
    finally:
        os.close(directory)


def main():
    parser = argparse.ArgumentParser(description=f"Install non-bundled extensions for MediaWiki {MEDIAWIKI_VERSION}.")
    parser.add_argument("names", nargs="+", metavar="EXTENSION", help="Canonical extension directory names")
    parser.add_argument("--downloader", type=Path, default=DEFAULT_DOWNLOADER, help="Path to mw-extension-download")
    args = parser.parse_args()
    names = list(dict.fromkeys(args.names))
    for name in names:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", name):
            parser.error(f"Invalid extension directory name: {name!r}")

    try:
        inventory = (SCRIPT_DIR / "monumenta-bundled-extensions.txt").read_text(encoding="utf-8")
        bundled = {line.casefold() for line in inventory.splitlines() if line and not line.startswith("#")}
        for name in names:
            if name.casefold() in bundled:
                raise ValueError(f"{name} already ships with Wikibase Suite. Enable the bundled copy if needed.")
        install_extensions(names, args.downloader.expanduser().resolve())
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        print(f"Extension installation failed: {error}", file=sys.stderr)
        return 1
    print(f"Registered extensions for MediaWiki {MEDIAWIKI_VERSION}: {', '.join(names)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
