"""Read original RARs into a fresh local cache; leave sources intact."""

import subprocess
import sys
from pathlib import Path

base, cache, unrar = map(Path, sys.argv[1:4])
names = (
    Path(__file__).with_name("cases.txt").read_text(encoding="utf-8-sig").splitlines()
)
cache.mkdir(parents=True, exist_ok=False)
for i, name in enumerate(names):
    if i < 5:
        folder = base / "Qwen3.8_next" / "profiling" / ("H20" if i == 0 else "H200")
    else:
        folder = base / "Qwen4-35b-a3b" / "profiling"
    dst = cache / str(i)
    dst.mkdir()
    subprocess.run(
        [
            str(unrar),
            "e",
            "-inul",
            "-o-",
            str(folder / name),
            "*rank*.json.gz",
            str(dst) + "\\",
        ],
        check=True,
    )
    assert len(list(dst.glob("*rank*.json.gz"))) == (4 if i < 5 else 1)
