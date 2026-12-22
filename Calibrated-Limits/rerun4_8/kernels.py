"""Reproducible per-operator envelopes for the 4.8 scenarios.

The denominators are measured durations. Numerators are conditional compute
or tensor-traffic lower bounds, not measured HBM, nor whole-model MFU.
Each target comes from the same hardware, phase and operator. Combining the
best observations across shapes is an optimistic engineering assumption.

Normal use needs only this checkout. Rebuild the supplementary, anonymized
A5 measurements with python3 -B kernels.py --extract /path/to/archives
(the output goes to stdout). No raw timestamps or hardware identifiers.
"""
import argparse
import csv
import hashlib
import json
import re
import runpy
import tarfile
from collections import defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from statistics import median, mean, quantiles

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CASES = {'P16': 'P1', 'P128': 'P2', 'P3': 'P3', 'D16': 'D1', 'D128': 'D2'}
OPS = ('GMM1', 'GMM2', 'QSA', 'GDN', 'Indexer')
PROFILE = HERE / 'kernel_profiles.json'
BIN_FIELDS = ('model', 'hw', 'case', 'rank', 'op', 'active', 'slots', 'tokens', 'pages',
              'samples', 'median_ms', 'p25_ms', 'time_ratio')
A5 = ROOT.parent / 'A5-C8-C4-Calibration/data/486t_nostack'
ARCHIVES = {
    'q4-a5.tar.gz':
        ('Q4', 'b54dd5118bfa9e2dc14a9cc1af087d3c3a2c4e6f95b65e7fee04acfe8c6edd02'),
    'q38-a5-2.tar.gz':
        ('Q38', '8cccfb0263512269502722c5b1c3d7bf2495b2270df482896904e110c2022405'),
    'q38-a5-3.tar.gz':
        ('Q38', '5b270a364947a7b26effcd2cff48c77f46d58c197bba092609c7bf3fadcf0c44'),
}


def _read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def _name(op):
    return 'Indexer' if op == 'IndexScore' else op.split('+')[0]


@lru_cache(None)
def _holdout():
    return runpy.run_path(str(ROOT / 'rerun4/holdout.py'))


@lru_cache(None)
def _fit():
    fits = json.loads((ROOT/'rerun4_2/results/fit.json').read_text(encoding='utf-8'))
    out = defaultdict(list)
    for key, data in fits.items():
        hw, case, stage = key.split('/')
        for op in OPS:
            out[hw, case, op].append(data[op])
    return {k: median(v) for k, v in out.items()}


@lru_cache(None)
def _observations():
    """One vote per workload shape. A3 rank/split and A5 repeat medians."""
    h = _holdout()
    out = []
    for hw in ('A3', 'A5'):
        for tag, groups in h['_' + hw.lower()]().items():
            case = CASES[tag]
            if hw == 'A5' and case.startswith('D'):
                continue  # 1536 RecoverSSM is not the 1152 RecurrentGatedDeltaRule path
            for shape, samples in groups.items():
                decode = case.startswith('D')
                roof = h['_roof'](hw, decode, shape, None)
                for op, lower in roof.items():
                    duration = median(x[0][op] for x in samples)
                    eta = lower / duration
                    if not 0 < eta <= 1:
                        raise ValueError((hw, case, shape, op, eta))
                    layout, active = shape
                    out.append(dict(hw=hw, case=case, op=_name(op), scope=op,
                                    history=any(end > q for q, end, n in layout),
                                    layout=json.dumps(layout), active=active,
                                    samples=len(samples), ideal_us=lower, observed_us=duration,
                                    eta=eta, source='a3_752t' if hw == 'A3' else '486t_nostack'))
    return out + _hc_decode()


def _hc_decode():
    """A5 Q4 HC 1152, 102/102 and 34/35. Prompt + 512 is a context estimate."""
    _, work, bound = _holdout()['_helpers']()
    out = []
    for r in _profiles():
        if r['model'] != 'Q4' or r['case'][0] != 'D':
            continue
        active, slots = int(r['mean_active']), r['min_slots']
        if slots != r['max_slots'] or (active, slots) not in ((102, 102), (34, 35)):
            raise ValueError('HC shape mismatch')
        end = (16384 if r['case'] == 'D1' else 131072) + 512
        layout = ((3, end, slots),)
        w = work(layout, decode=True, active_batch=active)
        lower = {k: bound(v)['roof_us'] for k, v in w.items()}
        lower['GMM1'] += lower['RoutedSwiGLU']
        lower['Indexer'] = lower['IndexScore']
        # BF16 checkpoint in/out for RecurrentGatedDeltaRule in this capture,
        # 16 K heads, 32 V heads, 128x128 state, BF16 Q/K/V/output. Reuse the
        # same state across the three verify positions, no separate commit.
        state = 2 * active * 32 * 128 * 128
        acts = 2 * slots * 3 * 128 * (2*16 + 2*32)
        lower['GDN'] = max(4*active*3*32*128*128/432e6, (2*state+acts)*1e6/(4*2**40))
        for op, n in zip(OPS, (40, 40, 10, 30, 10)):
            observed = r[op + '_raw_median_ms'] * 1000 / n
            eta = lower[op] / observed
            if not 0 < eta <= 1:
                raise ValueError(('1152 HC', op, eta))
            scope = {'GMM1': 'GMM1+SwiGLU', 'GDN': 'RecurrentGatedDeltaRule'}.get(op, op)
            out.append(dict(hw='A5', case=r['case'], op=op, scope=scope, history=True,
                            layout=json.dumps(layout), active=active, samples=r['cycles'],
                            ideal_us=lower[op], observed_us=observed, eta=eta,
                            source='kernel_profiles.json/Q4/1152'))
    return out


@lru_cache(None)
def _targets(hw, case):
    origin = 'P2' if (hw, case) == ('A3', 'P3') else case
    rows = []
    for op in OPS:
        # An empty-history GBSA tile has no dispersed reads from prior KV.
        # Do not propagate its favorable locality into long-context cases.
        pool = [r for r in _observations() if r['hw'] == hw and r['op'] == op
                and r['case'][0] == case[0]
                and (case not in ('P2', 'P3') or op != 'QSA' or r['history'])]
        best = max(pool, key=lambda r: r['eta'])
        if hw == 'A5' and case.startswith('D'):
            base = next(r['eta'] for r in pool if r['case'] == case)
        else:
            base = _fit()[hw, origin, op]
        target = max(base, best['eta'])
        rows.append(dict(hw=hw, case=case, op=op, base_case=origin, base_eta=base,
                         target_eta=target, time_ratio=base/target, ref_case=best['case'],
                         ref_eta=best['eta'], ref_scope=best['scope'], ref_layout=best['layout'],
                         ref_active=best['active'], ref_n=best['samples'], source=best['source'],
                         ref_ideal_us=best['ideal_us'], ref_actual_us=best['observed_us'],
                         kept_base=base >= best['eta']))
    return rows


def targets(hw, case):
    """Conditional efficiency goals (fraction), not speed multipliers."""
    return {r['op']: r['target_eta'] for r in _targets(hw, case)}


def ratios(hw, case):
    """Optimized local operator time / current time. Never apply to whole steps."""
    return {r['op']: r['time_ratio'] for r in _targets(hw, case)}


def evidence():
    return [dict(r) for hw in ('A3', 'A5') for case in CASES.values() for r in _targets(hw, case)]


def observation_evidence():
    """All shape-level observations from which Q4 engineering targets were selected."""
    return [dict(r) for r in _observations()]


@lru_cache(None)
def _profiles():
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    if data['sha256'] != {k: v[1] for k, v in ARCHIVES.items()}:
        raise ValueError('A5 profiling source mismatch')
    return data['ranks']


def profile_evidence():
    return [dict(r) for r in _profiles()]


def profile_bins():
    """Recover P25 / median for each shape without needing any raw archives."""
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    if tuple(data['bin_fields']) != BIN_FIELDS:
        raise ValueError('Unexpected kernel bin schema')
    return [dict(zip(BIN_FIELDS, row)) for row in data['bins']]


def profile_ratios(model, hw, case):
    """Matched-profile local P25/median, unmeasured Q38 P3 borrows Q38 P2."""
    origin = 'P2' if (model, hw, case) == ('Q38', 'A5', 'P3') else case
    rows = [r for r in _profiles() if (r['model'], r['hw'], r['case']) == (model, hw, origin)]
    if not rows:
        raise ValueError(('No matched A5 capture', model, hw, case))
    return {op: mean(r[op + '_q1_ratio'] for r in rows) for op in OPS}


def shares(model, hw, case):
    """Main-model kernel shares of whole cycles, averaged across ranks."""
    rows = [r for r in _profiles() if (r['model'], r['hw'], r['case']) == (model, hw, case)]
    return {op: mean(r[op + '_share'] for r in rows) for op in OPS} if rows else {}


@lru_cache(None)
def _gap_row(hw, case, model='Q4'):
    """Observed in-span idle variation. Never count inter-step or HCOM time."""
    if hw not in ('A3', 'A5') or case not in CASES.values() or model not in ('Q4', 'Q38'):
        raise ValueError((hw, case, model))
    grouped = defaultdict(list)
    if hw == 'A3' and model == 'Q4' and case != 'P3':
        source = 'a3_752t/a3_rank_timing.csv'
        for row in _read(ROOT / source):
            if CASES[row['case']] != case or int(row['step']) == 0:
                continue
            if case[0] == 'P' and int(row['query']) != 7680:
                continue
            grouped[row['rank']].append(float(row['gap_with_hcom_ms'])/float(row['span_with_hcom_ms']))
    elif hw == 'A5' and case == 'P3' and model == 'Q4':
        source = '486t_nostack/workloads.csv'
        for row in _read(A5 / 'workloads.csv'):
            if row['case'] == 'p90' and int(row['step']) > 0:
                grouped['0'].append(float(row['gap_ms'])/float(row['span_ms']))
    elif hw == 'A5' and case != 'P3':
        rows = [r for r in _profiles() if (r['model'], r['case']) == (model, case)]
        return dict(hw=hw, case=case, model=model, source='kernel_profiles.json',
                    rank_steps=sum(r['cycles'] for r in rows), ranks=len(rows),
                    median_idle=mean(r['median_idle'] for r in rows),
                    best_idle=mean(r['best_idle'] for r in rows),
                    gap_ratio=mean(r['median_idle'] - r['best_idle'] for r in rows))
    else:
        source = 'no matched trace'
    mids = [median(values) for values in grouped.values()]
    lows = [min(values) for values in grouped.values()]
    return dict(hw=hw, case=case, model=model, source=source,
                rank_steps=sum(map(len, grouped.values())), ranks=len(mids),
                median_idle=mean(mids or [0]), best_idle=mean(lows or [0]),
                gap_ratio=mean(mids or [0])-mean(lows or [0]))


def gap(hw, case, model='Q4'):
    """Fraction of a device step saved by matching best observed idle share."""
    return _gap_row(hw, case, model)['gap_ratio']


def gap_evidence(model='Q4'):
    return [dict(_gap_row(hw, case, model)) for hw in ('A3', 'A5') for case in CASES.values()]


def _measure(step, limit, model, case):
    """One marker-to-marker cycle. Only non-overlapped main kernels receive credit."""
    decode = case[0] == 'D'
    layers = 40 if model == 'Q4' else 48
    hidden = 2048 if model == 'Q4' else 2560
    calls = dict(GMM1=layers, SwiGLU=layers, GMM2=layers, QSA=layers//4,
                 Indexer=layers//4, GDN=3*layers//4)
    names = {'GenericBlockSparseAttention': 'QSA', 'QuantLightningIndexerV2': 'Indexer',
             'RecurrentGatedDeltaRule' if decode else 'ChunkGatedDeltaRuleFwd': 'GDN'}
    counters = defaultdict(int)
    times = defaultdict(int)
    raw = defaultdict(int)
    pages = 0
    events = []
    start = step[0][0]
    stop = start
    for a, b, name, shape in step:
        op = names.get(name)
        if name == 'GroupedMatmul':
            k = int(shape.split(';')[0].split(',')[1])
            op = {hidden: 'GMM1', hidden//4: 'GMM2'}[k]
        elif name == 'SwigluGroupQuant' and shape.split(';')[-1]:
            # Routed and shared activations have different expert-list inputs.
            op = 'SwiGLU'
        elif name == '_prepare_pos_seq_lens_kernel':
            active, offsets, _ = map(int, shape.split(';'))
        elif name == '_probabilistic_rejection_kernel':
            if any(counters[k] != n for k, n in calls.items()):
                raise ValueError(('incomplete main before rejection', counters))
        if op:
            counters[op] += 1
            if counters[op] > calls[op]:
                op = None  # draft
            if op == 'SwiGLU':
                op = 'GMM1'
        if op == 'Indexer':
            tokens = int(shape.split(',')[0])
        if op == 'QSA' and not decode:
            pages = int(shape.split(';')[1].split(',')[0])
        if op:
            raw[op] += b - a
        if b > a and a < limit:
            events.append((a, 1, op or 'other'))
            events.append((min(b, limit), -1, op or 'other'))
            stop = max(stop, min(b, limit))
    for op, count in calls.items():
        extra = (2 if decode else 1) if op not in ('Indexer', 'GDN') else 0
        if counters[op] != count + extra:
            raise ValueError((case, model, op, counters, count + extra))
    if decode and tokens != 3 * (offsets - 1):
        raise ValueError(('Unexpected verify size', tokens, offsets))
    # Exclusive occupancy avoids double credit with unrelated work, in
    # particular HCCL running alongside one of the selected operators.
    busy, prev, depth = 0, start, 0
    running = defaultdict(int)
    for ts, delta, op in sorted(events):
        if depth:
            busy += ts - prev
            if depth == 1:
                for key in OPS:
                    if running[key]:
                        times[key] += ts - prev
        prev = ts
        running[op] += delta
        depth += delta
    cycle = limit - start
    idle = stop - start - busy  # excludes end-of-cycle slack
    if depth or not (0 <= idle < cycle and 0 < sum(times.values()) <= busy <= cycle):
        raise ValueError(('cycle accounting', depth, idle, times, busy, cycle))
    return dict(cycle=cycle, idle=idle, tokens=tokens, active=active, pages=pages, raw=dict(raw),
                slots=offsets-1, **{op: times[op] for op in OPS})


def _rank(stream, model, case, rank):
    reader = csv.reader(line.decode('utf-8') for line in stream)
    head = next(reader)
    if [head[i] for i in (5, 8, 9, 14)] != ['Type', 'Start Time(us)', 'Duration(us)', 'Input Shapes']:
        raise ValueError('Unexpected kernel CSV')
    marker = '_expand_idx_mapping_kernel' if case[0] == 'D' else '_prepare_pos_seq_lens_kernel'
    steps = []
    for row in reader:
        if model == 'Q4' and row[5] == 'RecurrentGatedDeltaRule':
            if row[15].split(';')[4] != 'DT_BF16' or row[18].split(';')[1] != 'DT_BF16':
                raise ValueError('Expected BF16 HC recurrent state')
        if row[5] == marker:
            steps.append([])
        if steps:
            start = int(Decimal(row[8].strip()) * 1000)
            duration = int(Decimal(row[9].strip()) * 1000)
            steps[-1].append((start, start+duration, row[5], row[14].strip('"')))
    # Discard initial capture boundary and final cycle with no next marker.
    rows = [_measure(a, b[0][0], model, case) for a, b in zip(steps[1:], steps[2:])]
    if len(rows) < 2:
        raise ValueError('Insufficient complete cycles')
    groups = defaultdict(list)
    for r in rows:
        groups[r['active'], r['slots'], r['tokens']].append(r)
    def weighted(stat):
        return sum(len(group) * stat(group) for group in groups.values()) / len(rows)
    def idle(group):
        return [r['idle'] / r['cycle'] for r in group]
    stats = dict(model=model, hw='A5', case=case, rank=rank, cycles=len(rows),
                 mean_ms=mean(r['cycle'] for r in rows)/1e6,
                 median_idle=weighted(lambda g: median(idle(g))),
                 best_idle=weighted(lambda g: min(idle(g))),
                 mean_active=mean(r['active'] for r in rows),
                 min_slots=min(r['slots'] for r in rows), max_slots=max(r['slots'] for r in rows),
                 min_tokens=min(r['tokens'] for r in rows), max_tokens=max(r['tokens'] for r in rows))
    details = []
    for op in OPS:
        # Each op's time is the non-overlapped main-model time for all layers.
        stats[op + '_ms'] = mean(r[op] for r in rows)/1e6
        stats[op + '_share'] = sum(r[op] for r in rows)/sum(r['cycle'] for r in rows)
        stats[op + '_raw_median_ms'] = median(r['raw'][op] for r in rows)/1e6
        # P1/P2 GBSA and Indexer depend on restored page count. Do not
        # conflate two adjacent chunks with the same query length.
        bins = defaultdict(list)
        for r in rows:
            pages = r['pages'] if op in ('QSA', 'Indexer') else 0
            bins[r['active'], r['slots'], r['tokens'], pages].append(r['raw'][op])
        matched, savings = 0, 0.
        for shape, values in sorted(bins.items()):
            mid = median(values) / 1e6
            p25, ratio = None, 1.
            if len(values) >= 4:
                p25_ns = quantiles(values, n=4, method='inclusive')[0]
                p25 = p25_ns / 1e6
                ratio = p25_ns / median(values)
                matched += len(values)
                savings += len(values) * (1 - ratio)
            details.append([model, 'A5', case, rank, op, *shape, len(values), mid, p25, ratio])
        stats[op + '_matched'] = matched
        stats[op + '_q1_ratio'] = 1 - savings / len(rows)
    return stats, details


def extract(folder):
    data, hashes, bins = [], {}, []
    for name, (model, sha) in ARCHIVES.items():
        path = folder / name
        digest = hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1 << 20), b''):
                digest.update(block)
        if digest.hexdigest() != sha:
            raise ValueError('Unexpected archive: ' + name)
        hashes[name] = sha
        with tarfile.open(path, 'r|gz') as tar:
            for entry in tar:
                p = Path(entry.name)
                if p.name != 'kernel_details.csv' or not entry.isfile():
                    continue
                phase, length, ident = p.parts[:3]
                case = phase + {'16384': '1', '131072': '2'}[length]
                rank = re.match(r'dp[01]_pp0_tp[01]_', ident).group(0)[:-1]
                stats, details = _rank(tar.extractfile(entry), model, case, rank)
                data.append(stats)
                bins.extend(details)
    data.sort(key=lambda r: (r['model'], r['case'], r['rank']))
    if len({(r['model'], r['case'], r['rank']) for r in data}) != len(data) or len(data) != 20:
        raise ValueError('A5 rank coverage')
    return dict(sha256=hashes, ranks=data, bin_fields=BIN_FIELDS, bins=sorted(bins))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', type=Path, required=True)
    args = parser.parse_args()
    data = extract(args.extract)
    # One line per shape avoids deep indentation for the compact bins.
    bins = data.pop('bins')
    print(json.dumps(data, indent=2, allow_nan=False)[:-2] + ',\n  "bins": [')
    print(',\n'.join('    '+json.dumps(b, allow_nan=False) for b in bins))
    print('  ]\n}')
