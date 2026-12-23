"""Validate and package the FreshRSS theme using only the standard library."""
import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "obsidian"
VERSION_PATTERN = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"


def validate(root: Path, tag: str | None = None) -> tuple[str, list[Path]]:
    theme = root / NAME
    metadata = json.loads((theme / "metadata.json").read_text(encoding="utf-8"))
    for field in ("name", "author", "description", "version", "theme-color"):
        if not isinstance(metadata.get(field), str) or not metadata[field].strip():
            raise ValueError(f"Missing or invalid metadata field: {field}")
    version = metadata["version"]
    if re.fullmatch(VERSION_PATTERN, version) is None:
        raise ValueError(f"Expected version X.Y.Z, got {version!r}")
    if tag is not None and tag != f"v{version}":
        raise ValueError(f"Tag {tag!r} does not match metadata version v{version}")
    css = theme / f"{NAME}.css"
    if metadata.get("files") != [
        "_frss.css", "../Origine/origine.css", "../Dark/dark.css", css.name
    ]:
        raise ValueError("Unexpected stylesheet stack in metadata")
    if not css.read_text(encoding="utf-8").strip():
        raise ValueError("Empty stylesheet")
    thumbnail = theme / "thumbs" / "original.png"
    if not thumbnail.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Invalid PNG thumbnail")
    icons = sorted((theme / "icons").glob("*.svg"))
    if not icons:
        raise ValueError("No SVG icons found")
    for icon in icons:
        if ET.parse(icon).getroot().tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"Invalid SVG: {icon.name}")
    files = sorted([theme / "metadata.json", css, thumbnail, *icons])
    if any(p.is_symlink() or not p.is_file() for p in files):
        raise ValueError("Theme assets must be regular files")
    return version, files


def build(root: Path, output: Path, tag: str | None = None) -> Path:
    version, files = validate(root, tag)
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"freshrss-obsidian-v{version}.zip"
    with ZipFile(archive, "w") as bundle:
        for path in files:
            info = ZipInfo(path.relative_to(root).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(archive) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("ZIP integrity check failed")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(
        f"{digest}  {archive.name}\n", encoding="ascii"
    )
    return archive


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--tag", help="Require a matching release tag (vX.Y.Z)")
    args = parser.parse_args()
    try:
        archive = build(ROOT, args.out, args.tag)
    except (OSError, ValueError, ET.ParseError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        return 1
    print(archive)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
