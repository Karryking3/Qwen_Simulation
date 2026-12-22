"""Closed-loop client replay and AISBench's request-start stable window, in ms."""
import heapq
import math
from statistics import fmean

TOKENS = 1024


def score(traces, concurrency):
    """Return per physical D card metrics. One card per D service in these four runs."""
    n = 0
    peaks = []
    events = [(t, sign) for s, f, e in traces for t,sign in ((s,1),(e,-1))]
    # All input timestamps are distinct at the endpoints. At a simulated tie
    # release the slot first. No averaging or clamping of the window length.
    for t, sign in sorted(events):
        n += sign
        assert 0 <= n <= concurrency
        if sign == 1 and n == concurrency:
            peaks.append(t)
    if len(peaks)<3 or peaks[-1]<=peaks[1]:
        raise ValueError('No positive stable window')
    left,right = peaks[1],peaks[-1]
    selected = [r for r in traces if left<=r[0]<=right]
    duration = max(t[2] for t in traces)-min(t[0] for t in traces)
    assert all(s < f < e for s,f,e in traces)
    def tpot(data):
        return fmean(e-f for s,f,e in data)/(TOKENS-1)
    st = len(selected)*TOKENS*1000/(right-left)
    full = len(traces)*TOKENS*1000/duration
    return dict(clients=concurrency,requests=len(traces),selected=len(selected),
        left_ms=left,right_ms=right,stable_s=(right-left)/1000,full_s=duration/1000,
        stable_output_count=len(selected)*TOKENS,total_output_count=len(traces)*TOKENS,
        stable_tps=st,total_tps=full,stable_tpot_ms=tpot(selected),total_tpot_ms=tpot(traces),
        stable_vs_total_pct=100*(st/full-1),late=sum(e>right for s,f,e in selected),
        earlier_done=sum(s<left<e<=right for s,f,e in traces),
        selected_first_after=sum(f>right for s,f,e in selected),
        avg_decode_in_stable=sum(max(0,min(e,right)-max(f,left)) for s,f,e in traces)/(right-left),
        peak_decode=peak_overlap(traces))


def peak_overlap(traces):
    n = top = 0
    for t,sign in sorted((t,sign) for s,f,e in traces for t,sign in ((f,1),(e,-1))):
        n += sign
        top = max(top,n)
    return top


def recover(traces, clients, cost):
    """Each request has its own empirical demand in virtual service time.

    The first-to-last client interval proxies decode residency. cost[n] is
    the modeled ms per unit progress at n simultaneously decoding clients.
    Only relative costs matter. Per-request deviations, including MTP scatter,
    are retained. They are not measurements of kernel or committed token counts.
    """
    timeline=sorted((t,sign,i) for i,(s,f,e) in enumerate(traces) for t,sign in ((f,1),(e,-1)))
    clock = 0.
    n = 0
    begin = {}
    weights = {}
    last = 0.
    for t,sign,i in timeline:
        if n:
            clock += (t-last)/cost[n]
        last = t
        n += sign
        if sign>0:
            begin[i]=clock
        else:
            weights[i]=clock-begin[i]
    ends=sorted(v[2] for v in traces)
    template=[]
    for i,(s,f,e) in enumerate(traces):
        # For the initial clients use absolute offsets. Subsequently release
        # one client on each response and preserve its observed replacement gap.
        delay = s if i<clients else s-ends[i-clients]
        assert delay>=0 and weights[i]>0 and (i<clients or delay>0)
        template.append((delay,f-s,weights[i]))
    assert len(template)==4*clients and template[0][0]==0
    return template


def resize(template,c,method='linear',ttft_mult=1.):
    """Resample each 1/4 of launch ranks without copying measured completion times."""
    n=len(template)//4
    assert c>=2 and method in ('linear','nearest')
    items=[]
    for wave in range(4):
        for j in range(c):
            x=j*(n-1)/(c-1)
            i=int(x)
            a,z=template[wave*n+i],template[wave*n+min(i+1,n-1)]
            q=x-i
            # Keep initial offsets ordered. Preserve paired TTFT/demand.
            d=a[0]+q*(z[0]-a[0])
            if method=='nearest':
                q=float(q>=.5)
            ttft=a[1]+q*(z[1]-a[1])
            work=a[2]+q*(z[2]-a[2])
            items.append((d,ttft*ttft_mult,work))
    # Linear resampling can attenuate the tail. Preserve each quarter's
    # drift in mean TTFT and work, and compare against nearest separately.
    if c!=n:
        for i in range(4):
            src=template[i*n:(i+1)*n]
            dst=items[i*c:(i+1)*c]
            tw=fmean(t[1] for t in src)*ttft_mult/fmean(t[1] for t in dst)
            dw=fmean(t[2] for t in src)/fmean(t[2] for t in dst)
            items[i*c:(i+1)*c]=[(d,t*tw,w*dw) for d,t,w in dst]
    return items


def simulate(items,c,cost):
    """Fluid processor sharing. Active batch changes on first and last tokens.

    Each completion schedules the next client. A real TTFT delay runs before
    joining the decode batch; different requests can overtake each other.
    """
    size=len(items)
    clocks=[None]*size
    upcoming=[]
    decoding=[]
    def schedule(i,now):
        gap,ft,work=items[i]
        s=now+gap
        clocks[i]=[s,s+ft,None]
        heapq.heappush(upcoming,(s+ft,i))
    for j in range(c):
        schedule(j,0.)
    now = vtime = 0.
    finished = 0
    while finished<size:
        tick=upcoming[0][0] if upcoming else math.inf
        n=len(decoding)
        end=now+max(0.,decoding[0][0]-vtime)*cost[n] if n else math.inf
        if end<=tick:
            vt,i=heapq.heappop(decoding)
            vtime=max(vtime,vt)
            now=end
            clocks[i][2]=now
            if c+finished<size:
                schedule(c+finished,now)
            finished+=1
        else:
            t,i=heapq.heappop(upcoming)
            if n:
                vtime+=(t-now)/cost[n]
            now=t
            heapq.heappush(decoding,(vtime+items[i][2],i))
    return sorted(map(tuple,clocks))
