"""Run the course models plus bounded local filesystem and TCP observations."""
from pathlib import Path
import csv,json,platform,statistics
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io_labs import basic_io as b,storage as s,network as n
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results'

def write_csv(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run():
    OUT.mkdir(exist_ok=True)
    rng=np.random.default_rng(2026)
    notification=[]
    for count in (100,500,2000):
        a=np.sort(rng.uniform(np.nextafter(0,1),100000,count))
        for period in (5,10,25,50,100,250):
            notification.append({'events_per_100ms':count,'poll_period_us':period,**b.notification_metrics(a,100000,period)})
    write_csv('notification_model.csv',notification)
    fig,ax=plt.subplots(figsize=(8,4.5))
    subset=[r for r in notification if r['events_per_100ms']==500]
    ax.plot([100*r['poll_demand_fraction'] for r in subset],[r['poll_p95_delay_us'] for r in subset],'o-',label='Periodic polling')
    for r in subset:ax.annotate(f"{r['poll_period_us']} μs",(100*r['poll_demand_fraction'],r['poll_p95_delay_us']),xytext=(4,4),textcoords='offset points',fontsize=8)
    ax.scatter([100*subset[0]['irq_demand_fraction']],[subset[0]['irq_p95_delay_us']],marker='D',s=75,label='Interrupt model')
    ax.set(xlabel='Illustrative CPU demand (%)',ylabel='95th-percentile notification delay (μs)',title='Completion-notification trade-off (synthetic, 500 events/100 ms)')
    ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(OUT/'notification_tradeoff.png',dpi=160);plt.close(fig)
    dma=[b.transfer_cost(size,1000,10,2,1) for size in (64,256,4096,65536,1048576)]
    write_csv('dma_model.csv',dma)
    payload=b'educational payload';one=b.flip_bits(payload,[0]);two=b.flip_bits(payload,[0,1])
    integ={'parity_one_detected':b.even_parity(payload)!=b.even_parity(one),'parity_two_detected':b.even_parity(payload)!=b.even_parity(two),'crc_one_detected':b.crc32(payload)!=b.crc32(one),'crc_two_detected':b.crc32(payload)!=b.crc32(two)}
    profiles=json.loads((ROOT/'labs/synthetic_devices.json').read_text())['profiles'];dev=[]
    for p in profiles:
        for bs in (4096,65536,1048576):
            for q in (1,4,16,64):
                for random in (True,False):
                    dev.append({'profile':p['name'],'block_bytes':bs,'queue_depth':q,'access':'random' if random else 'sequential',**s.device_model(bs,p['random_latency_us'],p['sequential_latency_us'],p['bandwidth_MBps'],q,random)})
    write_csv('device_model.csv',dev)
    fig,ax=plt.subplots(figsize=(7.5,4.5))
    for p,marker in zip(profiles,['o','s','^']):
        sub=[r for r in dev if r['profile']==p['name'] and r['block_bytes']==4096 and r['access']=='random']
        ax.plot([r['queue_depth'] for r in sub],[r['optimistic_iops'] for r in sub],marker=marker,label=p['name'])
    ax.set(xscale='log',yscale='log',xticks=[1,4,16,64],xticklabels=['1','4','16','64'],xlabel='Assumed concurrent requests',ylabel='Optimistic IOPS bound',title='4 KiB random access: synthetic device profiles');ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(OUT/'device_queue_model.png',dpi=160);plt.close(fig)
    raid=[{'per_drive_failure_probability':p,**s.raid_scenario(level,drives,p)} for p in (.001,.01,.05,.1) for level,drives in ((0,4),(1,2),(5,4),(6,4))]
    write_csv('raid_model.csv',raid)
    local=s.file_observations(ROOT,repeats=3,size_MiB=8);write_csv('local_file_observations.csv',local)
    labels=['write_os_buffered','write_plus_fsync','sequential_read','permuted_read']
    fig,ax=plt.subplots(figsize=(8,4.5))
    vals=[[r['MiB_per_s'] for r in local if r['operation']==lab] for lab in labels]
    ax.boxplot(vals,tick_labels=['OS buffered\nwrite','Write + fsync','Sequential\nread','Permuted\nread'])
    for i,labvals in enumerate(vals,1):ax.scatter([i]*len(labvals),labvals,alpha=.75,color='#006D77',s=30,zorder=4)
    ax.set(ylabel='Application-measured MiB/s',title='Local buffered file observations (3 repeats; 8 MiB/file)');ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(OUT/'local_file_observations.png',dpi=160);plt.close(fig)

    edges=[('A','B',.1,10),('B','D',.1,10),('A','C',.3,100),('C','D',.3,100)]
    routes=[{'objective':obj,**n.route(edges,'A','D',obj)} for obj in ('latency','widest')]
    write_csv('routing_model.csv',[{**r,'path':'-'.join(r['path'])} for r in routes])
    window=[{'link_Gbps':10,'rtt_ms':rtt,'window_bytes':w,**n.window_bound(10,rtt,w)} for rtt in (.1,1,10) for w in (16384,65536,262144,1048576,1250000,12500000)]
    write_csv('window_model.csv',window)
    fig,ax=plt.subplots(figsize=(7.5,4.5))
    for rtt,marker in zip((.1,1,10),['o','s','^']):
        sub=[r for r in window if r['rtt_ms']==rtt]
        ax.plot([r['window_bytes']/1024 for r in sub],[r['ideal_Gbps'] for r in sub],marker=marker,label=f'RTT {rtt} ms')
    ax.set(xscale='log',xlabel='Assumed in-flight window (KiB)',ylabel='Ideal payload rate ceiling (Gbit/s)',title='Window constraint on a 10 Gbit/s path');ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(OUT/'window_model.png',dpi=160);plt.close(fig)
    queues=[]
    for load in (.5,.9,1.1,1.5):
        service=1500*8/(1*1e6)
        a=np.arange(2000)*service/load
        for cap in (8,32,128):queues.append({'offered_load_ratio':load,'capacity_packets':cap,**n.fifo_queue(a,1500,1,cap)})
    write_csv('queue_model.csv',queues)
    fig,axes=plt.subplots(1,2,figsize=(9,4))
    for cap,marker in zip((8,32,128),('o','s','^')):
        sub=[r for r in queues if r['capacity_packets']==cap]
        axes[0].plot([r['offered_load_ratio'] for r in sub],[100*r['drop_fraction'] for r in sub],marker=marker,label=f'{cap} packets')
        axes[1].plot([r['offered_load_ratio'] for r in sub],[r['p95_queue_wait_ms'] for r in sub],marker=marker,label=f'{cap} packets')
    axes[0].set(xlabel='Offered load / link capacity',ylabel='Dropped packets (%)');axes[1].set(xlabel='Offered load / link capacity',ylabel='P95 queue wait (ms)')
    for ax in axes:ax.grid(alpha=.2);ax.legend()
    fig.suptitle('Finite FIFO buffer: loss versus delay (deterministic arrivals)');fig.tight_layout();fig.savefig(OUT/'queue_model.png',dpi=160);plt.close(fig)
    echo=[]
    for size in (64,1024,4096):echo+=n.loopback_observation(size,30)
    write_csv('local_tcp_echo.csv',echo)
    report={'python':platform.python_version(),'numpy':np.__version__,'matplotlib':matplotlib.__version__,'os_family':platform.system(),
            'integrity_demo':integ,'notification_rows':len(notification),'device_rows':len(dev),'raid_rows':len(raid),'local_file_rows':len(local),
            'file_median_MiBps':{lab:statistics.median(v) for lab,v in zip(labels,vals)},'routes':routes,'network_queue_rows':len(queues),
            'loopback_median_rtt_us':{str(size):statistics.median(r['rtt_us'] for r in echo if r['payload_bytes']==size) for size in (64,1024,4096)},
            'scope':'Models are synthetic; local observations are one process/environment, not HPC, SSD/HDD, RDMA, production network or cluster benchmarks.'}
    (OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':run()
