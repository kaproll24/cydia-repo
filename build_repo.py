#!/usr/bin/env python3
"""Rebuild a flat Cydia APT repo; Python 3, no external dependencies."""
import bz2
import gzip
import hashlib
import io
import re
import tarfile
from email.utils import formatdate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_NAME = "My Cydia Repo"  # Change this if you like.
INDEX_FILES = ("Packages", "Packages.gz", "Packages.bz2")


def control_fields(deb: bytes) -> str:
    if deb[:8] != b"!<arch>\n":
        raise ValueError("Invalid DEB header")
    offset = 8
    while offset + 60 <= len(deb):
        header = deb[offset:offset + 60]
        name = header[:16].decode("ascii").strip().rstrip("/")
        size = int(header[48:58].strip())
        if header[58:60] != b"`\n" or offset + 60 + size > len(deb):
            raise ValueError("Invalid DEB archive member")
        data = deb[offset + 60:offset + 60 + size]
        offset += 60 + size + size % 2
        if name == "control.tar" or name.startswith("control.tar."):
            try:
                with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as tf:
                    for member in tf.getmembers():
                        if member.name.removeprefix("./") == "control" and member.isfile():
                            body = tf.extractfile(member).read().decode("utf-8").strip()
                            if not all(re.search(r"^" + f + r":\s*\S", body, re.M) for f in ("Package", "Version", "Architecture")):
                                raise ValueError("Missing Package, Version or Architecture")
                            # Remove index-derived fields if already present.
                            return re.sub(r"^(?:Filename|Size|MD5sum|SHA1|SHA256):[^\n]*(?:\n[ \t][^\n]*)*\n?", "", body, flags=re.M | re.I).strip()
            except tarfile.ReadError as exc:
                raise ValueError("Unsupported control archive compression; use a DEB with gzip, bzip2 or xz") from exc
    raise ValueError("Missing control file")


def hashfields(data: bytes):
    return {
        "MD5sum": hashlib.md5(data).hexdigest(),
        "SHA1": hashlib.sha1(data).hexdigest(),
        "SHA256": hashlib.sha256(data).hexdigest(),
    }


def main():
    stanzas, architectures = [], set()
    for deb in sorted((ROOT / "debs").glob("*.deb")):
        try:
            data = deb.read_bytes()
            control = control_fields(data)
            filename = deb.relative_to(ROOT).as_posix()
            if not re.fullmatch(r"[A-Za-z0-9._+~/-]+", filename):
                raise ValueError("DEB filename must use URL-safe ASCII characters")
            arch = re.search(r"^Architecture:\s*(\S+)", control, re.M).group(1)
            architectures.add(arch)
            metadata = hashfields(data)
            lines = [control, f"Filename: {filename}", f"Size: {len(data)}"]
            lines += [f"{k}: {v}" for k, v in metadata.items()]
            stanzas.append("\n".join(lines))
        except Exception as exc:
            raise SystemExit(f"Could not index {deb.name}: {exc}") from exc
    index = ("\n\n".join(stanzas) + "\n\n").encode("utf-8") if stanzas else b""
    contents = {"Packages": index,
                "Packages.gz": gzip.compress(index, mtime=0),
                "Packages.bz2": bz2.compress(index)}
    for name, blob in contents.items():
        (ROOT / name).write_bytes(blob)
    release = [
        f"Origin: {REPO_NAME}", f"Label: {REPO_NAME}",
        "Suite: stable", "Version: 1.0", "Codename: stable",
        f"Date: {formatdate(usegmt=True)}",
        "Architectures: " + " ".join(sorted(architectures) or ["iphoneos-arm"]),
        "Components: main", "Description: Personal Cydia repository"
    ]
    for title, algorithm in (("MD5Sum", "md5"), ("SHA1", "sha1"), ("SHA256", "sha256")):
        release.append(title + ":")
        for name in INDEX_FILES:
            blob = contents[name]
            release.append(f" {hashlib.new(algorithm, blob).hexdigest()} {len(blob)} {name}")
    (ROOT / "Release").write_text("\n".join(release) + "\n", encoding="utf-8", newline="\n")
    print(f"Indexed {len(stanzas)} DEB package(s). Upload debs/, Packages, Packages.gz, Packages.bz2 and Release.")

if __name__ == "__main__":
    main()
