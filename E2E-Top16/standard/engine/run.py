"""Replay the original Top16 calculation with checkout-local inputs."""
import argparse
from pathlib import Path
import runpy
from shutil import copyfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def replay(out):
    if not __debug__:
        raise SystemExit("Run without -O to keep archive assertions enabled.")
    out = out.expanduser().absolute()
    if out.exists() or out.is_symlink():
        raise SystemExit(f"Use a new output directory: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    # The producer hashes its own source, loads ../run.py and writes ./data.
    # Preserve those conventions without writing into the source checkout.
    with TemporaryDirectory(prefix=".top16-", dir=out.parent) as temp:
        root = Path(temp)
        job = root / "ideal"
        job.mkdir()
        (root / "run.py").write_text(
            "from archive_local import (a, ds, paired, ROOT, REPO, HW, "
            "read, hashlib, json, utilization)\n", encoding="utf-8")
        script = job / "run.py"
        copyfile(HERE / "ideal/run.py", script)
        runpy.run_path(str(script), run_name="__main__")
        (job / "data").rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New result directory")
    replay(parser.parse_args().out)
