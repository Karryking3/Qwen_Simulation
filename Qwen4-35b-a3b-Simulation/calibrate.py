import csv
from pathlib import Path

with Path(__file__).with_name("capacity.csv").open("w", newline="") as f:
    out = csv.writer(f)
    out.writerow("device,input,page_tokens,pool_pages,request_pages,replicas,per_replica,total,next_remaining_pages".split(","))
    for device, page, pool, extra, dp, limit in [
        ("A3", 1024, 1239311 // 1024, 0, 2, 32),
        ("950", 640, 3847 - 1, 17, 1, 128),
    ]:
        for length in (16384, 131072):
            cost = (length + 1024 + 3 + page - 1) // page + extra
            n = min(limit, pool // cost)
            out.writerow([device, length, page, pool, cost, dp, n, dp*n, pool-(n+1)*cost])
