"""Synthetic device scenarios and small, bounded buffered-file observations."""
from __future__ import annotations
import math,os,tempfile,time,random
from pathlib import Path

def device_model(block_bytes,random_latency_us,sequential_latency_us,bandwidth_MBps,queue_depth,random_access=True):
    """Optimistic throughput bound: min(single-request service rate * Q, link B/s).
    Fixed latency+transfer, independent ideal concurrency; not a real queueing model.
    """
    if block_bytes<1 or min(random_latency_us,sequential_latency_us)<0 or bandwidth_MBps<=0 or queue_depth<1: raise ValueError("Invalid input")
    latency=random_latency_us if random_access else sequential_latency_us
    service_us=latency+block_bytes/bandwidth_MBps
    iops=min(queue_depth*1e6/service_us,bandwidth_MBps*1e6/block_bytes)
    return {'service_us':service_us,'optimistic_iops':iops,'optimistic_MBps':iops*block_bytes/1e6}

def failure_tail(n,tolerated,p):
    """Probability of >tolerated failures in one fixed interval, iid no repair."""
    if not 0<=tolerated<n or not 0<=p<=1: raise ValueError("Invalid array or probability")
    return sum(math.comb(n,k)*p**k*(1-p)**(n-k) for k in range(tolerated+1,n+1))

def raid_scenario(level,n,p):
    """Equal-capacity drives; RAID1 here only two copies, RAID5/6 ideal parity.
    Returns one-interval exceedance probability, NOT annual data loss rate.
    """
    if level==0 and n>=1: data,tol=n,0
    elif level==1 and n==2:data,tol=1,1
    elif level==5 and n>=3:data,tol=n-1,1
    elif level==6 and n>=4:data,tol=n-2,2
    else:raise ValueError("Unsupported level/drive count")
    return {'level':level,'drives':n,'data_drive_equivalents':data,'tolerated_failures':tol,'ideal_exceedance_probability':failure_tail(n,tol,p)}

def _write_all(file,payload):
    view=memoryview(payload)
    while view:
        n=file.write(view)
        if not n:raise OSError("short write")
        view=view[n:]

def file_observations(base_dir, repeats=3,size_MiB=8,block_bytes=4096,seed=2026):
    """Only disposable files beneath base_dir. No raw disk access, cache flushing,
    privileged operations, or existing-file modification. Read timing is buffered,
    warm-cache possible; write and fsync timing are separate.
    """
    if not 1<=repeats<=10 or not 1<=size_MiB<=32 or block_bytes<512:
        raise ValueError("Bounded demo: 1..10 repeats, 1..32 MiB, blocks >=512 bytes")
    total=size_MiB*1024**2
    if total%block_bytes:raise ValueError("Use an integral number of blocks")
    rows=[]; rng=random.Random(seed); payload=rng.randbytes(total)
    blocks=total//block_bytes
    with tempfile.TemporaryDirectory(prefix='io-teaching-',dir=base_dir) as tmp:
        for repeat in range(repeats):
            path=Path(tmp)/f'run-{repeat}.bin'
            with path.open('wb',buffering=0) as f:
                start=time.perf_counter_ns();_write_all(f,payload);mid=time.perf_counter_ns()
                os.fsync(f.fileno());end=time.perf_counter_ns()
            for name,ns in [('write_os_buffered',mid-start),('write_plus_fsync',end-start)]:
                sec=max(ns,1)/1e9
                # The write issues one large buffer, not one operation per read block.
                rows.append({'repeat':repeat,'operation':name,'total_bytes':total,'request_bytes':total,'requests':1,'seconds':sec,'MiB_per_s':total/1024**2/sec,'scope':'local filesystem; buffering and backing storage unknown'})
            order=list(range(blocks));shuffle=order.copy();rng.shuffle(shuffle)
            trials=[('sequential_read',order),('permuted_read',shuffle)]
            rng.shuffle(trials)
            for name,indices in trials:
                received=[]
                with path.open('rb',buffering=0) as f:
                    a=time.perf_counter_ns()
                    for i in indices:
                        f.seek(i*block_bytes);received.append(f.read(block_bytes))
                    b=time.perf_counter_ns()
                if not all(data==payload[i*block_bytes:(i+1)*block_bytes] for i,data in zip(indices,received)):
                    raise IOError("Read verification failed")
                sec=max(b-a,1)/1e9
                rows.append({'repeat':repeat,'operation':name,'total_bytes':total,'request_bytes':block_bytes,'requests':blocks,'seconds':sec,'MiB_per_s':total/1024**2/sec,'scope':'local buffered read; possible warm cache, not device IOPS'})
    return rows
