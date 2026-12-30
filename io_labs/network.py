"""Synthetic routing/queue models and a bounded TCP loopback experiment."""
from __future__ import annotations
import collections,heapq,socket,struct,threading,time
import numpy as np

def adjacency(edges):
    """Undirected teaching graph: (node A,node B,one-way latency ms,capacity Gbit/s)."""
    g={}
    for a,b,ms,gbps in edges:
        if a==b or ms<=0 or gbps<=0:raise ValueError("Invalid edge")
        if b in g.get(a,{}):raise ValueError("Duplicate edge")
        g.setdefault(a,{})[b]=(ms,gbps);g.setdefault(b,{})[a]=(ms,gbps)
    return g

def route(edges,source,dest,objective='latency'):
    """Dijkstra for minimum additive base latency, or widest-path bottleneck.
    Widest-path ties are resolved deterministically by traversal order, not latency.
    """
    g=adjacency(edges)
    if source==dest or source not in g or dest not in g or objective not in ('latency','widest'):
        raise ValueError("Invalid route request")
    q=[(0.,(source,))] if objective=='latency' else [(-float('inf'),(source,))]
    done=set()
    while q:
        cost,path=heapq.heappop(q);n=path[-1]
        if n in done:continue
        done.add(n)
        if n==dest:
            links=[g[a][b] for a,b in zip(path,path[1:])]
            return {'path':path,'one_way_ms':sum(x[0] for x in links),'bottleneck_Gbps':min(x[1] for x in links)}
        for nxt,(ms,cap) in sorted(g[n].items()):
            if nxt in done:continue
            score=cost+ms if objective=='latency' else -min(-cost,cap)
            heapq.heappush(q,(score,path+(nxt,)))
    raise ValueError("Unreachable")

def window_bound(link_Gbps,rtt_ms,window_bytes):
    """Ideal steady-state throughput cap ignoring loss, headers and ramp-up."""
    if min(link_Gbps,rtt_ms,window_bytes)<=0:raise ValueError("Positive inputs needed")
    return {'bdp_bytes':link_Gbps*1e9*rtt_ms/1000/8,
            'ideal_Gbps':min(link_Gbps,window_bytes*8/(rtt_ms/1000)/1e9)}

def fifo_queue(arrival_ms,packet_bytes,rate_Gbps,capacity_packets):
    """Single FIFO queue, fixed packet size, deterministic service.
    Capacity includes packet in service; no TCP feedback or propagation.
    """
    a=np.asarray(arrival_ms,dtype=float)
    if not len(a) or np.any(a<0) or np.any(np.diff(a)<0) or min(packet_bytes,rate_Gbps,capacity_packets)<=0:raise ValueError("Invalid input")
    service=packet_bytes*8/(rate_Gbps*1e6) # ms
    end=collections.deque();wait=[];drops=0;peak=0
    for t in a:
        while end and end[0]<=t:end.popleft()
        if len(end)>=capacity_packets:drops+=1;continue
        start=max(t,end[-1] if end else t);wait.append(float(start-t));end.append(start+service);peak=max(peak,len(end))
    return {'offered':len(a),'accepted':len(wait),'dropped':drops,'drop_fraction':drops/len(a),
            'mean_queue_wait_ms':float(np.mean(wait)) if wait else 0.,
            'p95_queue_wait_ms':float(np.percentile(wait,95)) if wait else 0.,
            'peak_packets_in_system':peak}

def recv_exact(sock,n):
    data=bytearray()
    while len(data)<n:
        chunk=sock.recv(n-len(data))
        if not chunk:raise EOFError("Peer closed within frame")
        data.extend(chunk)
    return bytes(data)

MAX_FRAME=65536
def send_frame(sock,data):
    if len(data)>MAX_FRAME:raise ValueError("Frame exceeds demo cap")
    sock.sendall(struct.pack('!I',len(data))+data)

def recv_frame(sock):
    n=struct.unpack('!I',recv_exact(sock,4))[0]
    if n>MAX_FRAME:raise ValueError("Peer frame exceeds demo cap")
    return recv_exact(sock,n)

def loopback_observation(payload_bytes=1024,rounds=30):
    """One TCP connection, localhost only, echo round trips. No network scan or external traffic."""
    if not 1<=payload_bytes<=MAX_FRAME or not 1<=rounds<=200:raise ValueError("Bounded demo")
    data=bytes([0x5a])*payload_bytes;errors=[];measure=[]
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.settimeout(5);listener.bind(('127.0.0.1',0));listener.listen(1)
        port=listener.getsockname()[1]
        def echo():
            try:
                conn,_=listener.accept()
                with conn:
                    conn.settimeout(5)
                    for _ in range(rounds):send_frame(conn,recv_frame(conn))
            except Exception as e:errors.append(e)
        worker=threading.Thread(target=echo,daemon=True);worker.start()
        try:
            with socket.create_connection(('127.0.0.1',port),timeout=5) as c:
                for i in range(rounds):
                    begin=time.perf_counter_ns();send_frame(c,data);reply=recv_frame(c);end=time.perf_counter_ns()
                    if reply!=data:raise IOError("Echo validation failed")
                    measure.append({'trial':i,'payload_bytes':payload_bytes,'rtt_us':(end-begin)/1000,'scope':'localhost TCP echo; application round trip, not NIC/fabric latency'})
        finally:worker.join(timeout=6)
        if worker.is_alive() or errors:raise RuntimeError("Loopback experiment failed") from (errors[0] if errors else None)
    return measure
