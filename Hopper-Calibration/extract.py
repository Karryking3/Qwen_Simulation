"""Stream PyTorch pretty-printed CUDA traces. Cache only derived events locally."""

import gzip
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def extract(f):
    dst = f.with_suffix(".pkl")
    if dst.exists():
        return
    ks, steps = [], []
    with gzip.open(f) as stream:
        data = stream.read(1 << 20)
        device = json.loads(
            data.split(b'"traceEvents":')[0].rstrip().rstrip(b",") + b"}"
        )["deviceProperties"][0]["name"]
        while data:
            parts = data.split(b"\n  },\n  {")
            for part in parts[:-1]:
                if not any(
                    s in part[:110]
                    for s in (
                        b'"kernel"',
                        b'"gpu_memcpy"',
                        b'"gpu_memset"',
                        b'"user_annotation"',
                    )
                ):
                    continue
                e = json.loads(b"{" + part + b"}")
                a = e.get("args", {})
                if e["cat"] == "user_annotation":
                    if e["name"].startswith("execute_context"):
                        steps.append(
                            (e["ts"], e["dur"], e["name"], a.get("External id"))
                        )
                    continue
                ks.append(
                    (
                        e["ts"],
                        e["dur"],
                        sys.intern(e["name"]),
                        e["tid"],
                        a.get("External id"),
                        tuple(a.get("grid", [])),
                    )
                )
            chunk = stream.read(2 << 20)
            if not chunk:
                assert b"Record Window End" in parts[-1], f
                break
            data = parts[-1] + chunk
    assert ks and steps, f
    with dst.open("wb") as fp:
        pickle.dump((device, sorted(steps), sorted(ks)), fp)
    print(f.parent, f.name[:30], device, len(steps), len(ks), flush=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        files = list(Path(sys.argv[1]).glob("*/*rank*.json.gz"))
        list(
            pool.map(
                extract,
                sorted(files, key=lambda p: ("rank0" not in p.name, p.stat().st_size)),
            )
        )
