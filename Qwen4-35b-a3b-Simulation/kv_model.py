"""Capacity and traffic assumptions for Ascend Decode sensitivity runs."""
import math


def capacity(a3, bits, length, index8=True, group=32):
    saving = 11*2*2*256*(2-bits/8-1/group) + (10*(256-132)/4 if index8 else 0)
    end = length + 1024 + 3
    if a3:
        pool = 33.89*2**30
        cost = math.ceil(end/1024)*1024*(pool/1239311-saving)
        replicas, limit = 2, 32
    else:
        page = 15089728
        pool = 3846*page
        cost = math.ceil(end/640)*(page-640*saving)+17*page
        replicas, limit = 1, 128
    raw = int(pool//cost)
    batch = min(raw,limit)
    return replicas*batch, replicas*raw, (pool-batch*cost)/2**30, (pool-(batch+1)*cost)/2**30


def adjust(events, a3, bits):
    bandwidth, peak = (1759218604441.6,353.9e12) if a3 else (4398046511104,432e12)
    ratios = {'tensor_cast.qsa_sparse_attention.default':(bits/8+1/32)/2,
              'tensor_cast.qsa_indexer.default':132/256}
    for event in events:
        if event['name'] not in ratios:
            continue
        p = event['args']['qwen_op_properties']
        old = p['readwrite_bytes']
        p['readwrite_bytes'] = round(old*ratios[event['name']])
        floor = sum(p['mma_ops'].values())/peak*1e6
        saving = (old-p['readwrite_bytes'])/bandwidth*1e6
        event['dur'] = min(event['dur'],max(floor,event['dur']-saving))


if __name__ == '__main__':
    for a3,bits in [(True,8),(False,8),(False,4)]:
        for length in [16384,131072]:
            print('A3' if a3 else '950',bits,length,capacity(a3,bits,length))
