"""Materialize exactly the audited replay inputs from this checkout, offline."""
import hashlib
import json
from pathlib import Path


ARCHIVE = Path(__file__).resolve().parent
REPO = ARCHIVE.parents[1]
INDEX = ARCHIVE.parent / "data/archive-dependencies.json"
BUNDLED = Path("Calibrated-Limits/rerun4_12")
INDEX_SHA256 = "f744c9f30346f81d613a1356c00e93101e49816f49b9b303ecd215ba4015407e"


def checked(root, relative, digest):
    path = root / relative
    if path.resolve() != path or not path.is_file():
        raise SystemExit(f"Missing or redirected input: {relative}")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"SHA-256 mismatch: {relative}")
    return data


def rebuild():
    # Pin the allowlist before interpreting any paths. Preflight every source
    # and existing destination before creating any generated files.
    entries = json.loads(checked(REPO, INDEX.relative_to(REPO), INDEX_SHA256))
    pending = {}
    for name, digest in entries.items():
        relative = Path(name)
        source = ARCHIVE if BUNDLED in relative.parents else REPO
        data = checked(source, relative, digest)
        target = ARCHIVE / relative
        if source == ARCHIVE:
            continue
        if target.resolve() != target:
            raise SystemExit(f"Redirected archive path: {name}")
        if target.exists():
            checked(ARCHIVE, relative, digest)
        else:
            pending[relative] = data

    for relative, data in pending.items():
        target = ARCHIVE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
        checked(ARCHIVE, relative, entries[relative.as_posix()])
    print(f"Verified {len(entries)} inputs, created {len(pending)} files.")


if __name__ == "__main__":
    rebuild()
