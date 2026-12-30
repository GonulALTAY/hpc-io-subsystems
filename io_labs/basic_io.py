"""Deterministic teaching models of completion notification and data integrity."""
import math,zlib
import numpy as np

def notification_metrics(arrivals_us,horizon_us,poll_us,poll_cost_us=0.5,irq_cost_us=3.0,irq_dispatch_us=2.0):
    """Assume instantaneous completions, periodic checks, no service contention.
    Poll cost and interrupt service cost are illustrative CPU demand, not measured.
    Each polling period may notice multiple completions. Polls at t=period,2*period,...
    """
    a=np.asarray(arrivals_us,dtype=float)
    if not (horizon_us>0 and poll_us>0 and min(poll_cost_us,irq_cost_us,irq_dispatch_us)>=0) or np.any((a<=0)|(a>horizon_us)) or not len(a):
        raise ValueError("Positive interval and completion times in (0,horizon] required")
    detected=np.ceil(a/poll_us)*poll_us
    delay=detected-a; checks=math.ceil(horizon_us/poll_us)
    # Normalize the poll demand by the full rounded observation interval.
    return {
        'events':len(a),'polls':checks,'poll_mean_delay_us':float(np.mean(delay)),
        'poll_p95_delay_us':float(np.percentile(delay,95)),
        'poll_demand_fraction':checks*poll_cost_us/(checks*poll_us),
        'irq_mean_delay_us':float(irq_dispatch_us),
        'irq_p95_delay_us':float(irq_dispatch_us),
        'irq_demand_fraction':len(a)*irq_cost_us/horizon_us}

def transfer_cost(n_bytes,bandwidth_MBps,pio_cpu_ns_per_byte,dma_setup_us,dma_completion_us):
    """Teaching scenario: device transfer time separate from CPU active demand.
    MB/s is decimal, so bytes / MB/s gives microseconds.
    No overlap/scheduling prediction is claimed, CPU overheads are model inputs.
    """
    if n_bytes<1 or bandwidth_MBps<=0 or min(pio_cpu_ns_per_byte,dma_setup_us,dma_completion_us)<0:
        raise ValueError("Invalid parameter")
    return {'bytes':n_bytes,'link_time_us':n_bytes/bandwidth_MBps,
            'pio_cpu_demand_us':n_bytes*pio_cpu_ns_per_byte/1000,
            'dma_cpu_demand_us':dma_setup_us+dma_completion_us}

def crc32(data): return zlib.crc32(data) & 0xffffffff
def even_parity(data): return sum(x.bit_count() for x in data)%2
def flip_bits(data,indices):
    out=bytearray(data)
    for i in indices:
        if not 0<=i<8*len(data): raise ValueError("Bit outside message")
        out[i//8]^=1<<(i%8)
    return bytes(out)

def hamming_encode(nibble):
    """Hamming(7,4), even parity; tuple coordinates are positions 1 through 7."""
    if not 0<=nibble<=15: raise ValueError("Four-bit integer required")
    a=[0]*8
    for pos,bit in zip((3,5,6,7),range(3,-1,-1)):a[pos]=(nibble>>bit)&1
    for p in (1,2,4):a[p]=sum(a[i] for i in range(1,8) if i&p)%2
    return tuple(a[1:])

def hamming_decode(bits):
    """Correct one-bit errors only; double flips may be silently miscorrected."""
    if len(bits)!=7 or any(x not in (0,1) for x in bits): raise ValueError("Seven binary bits required")
    a=[0]+list(bits)
    syndrome=sum(p for p in (1,2,4) if sum(a[i] for i in range(1,8) if i&p)%2)
    if syndrome:a[syndrome]^=1
    n=0
    for p in (3,5,6,7):n=(n<<1)|a[p]
    return n,syndrome,tuple(a[1:])
