"""Replay MTP3 with continuous replacement and three measured simulation anchors."""
import csv
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROB = (0.8779203599129881, 0.5754307777240667, 0.257537315154578)


def trial(batch, replicas, length, times, seed):
    rng = random.Random(seed)
    age = [0] * batch
    start = [0.] * batch
    finished = []
    now = delivered = 0
    begin = None
    while len(finished) < 16 * batch:
        if begin is None and len(finished) >= 4 * batch:
            begin = now
        pos = sum(age) / batch + 1
        mid = length // 2
        i, left, right = (0, 0, mid) if pos < mid else (1, mid, length - 1)
        now += times[i] + (times[i+1] - times[i]) * (pos-left) / (right-left)
        for j in range(batch):
            u = rng.random()
            delta = min(length-1-age[j], 1+(u<PROB[0])+(u<PROB[1])+(u<PROB[2]))
            age[j] += delta
            if begin is not None:
                delivered += delta
            if age[j] == length-1:
                finished.append((now-start[j])/(length-1))
                age[j], start[j] = 0, now
    return statistics.mean(finished[5*batch:]), replicas*1000*delivered/(now-begin)


def main():
    with (ROOT/'decode.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('trace nvfp4 input output total_bs mean_ms worst_ms net_tps pass_latency'.split())
        for line in (ROOT/'anchors.txt').read_text().splitlines():
            tag, q, length, output, *times = line.split()
            total = int(tag.split('-')[3])
            dp = 2 if tag.startswith('A3EP') else 1
            tt, tps = zip(*(trial(total//dp, dp, int(output), list(map(float,times)), seed)
                            for seed in (17,29,43)))
            out.writerow([tag,q,length,output,total,round(statistics.mean(tt),5),
                          round(max(tt),5),round(statistics.mean(tps),2),max(tt)<20])


if __name__ == '__main__':
    main()
