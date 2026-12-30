# Worked answers and verification notes

## A — I/O

A1: A file request goes through the API and OS, with potential page-cache hit. A miss maps file data into underlying storage requests, enqueues commands, transfers via controller/interconnect and reports completion. Completion does not automatically imply durable persistence.

A2: for 4096 bytes at 1,000 MB/s, link time=4.096 μs. Programmed CPU demand=40.96 μs; DMA CPU demand=3 μs; break-even=300 bytes (1000×3/10). CPU demand is not elapsed time. Mapping, descriptor, ordering, queue, synchronization and contention may affect the comparison.

A3: CPU from polling 0.5/P gives 10%, 2%, and 0.5% respectively at P=5,25,100 μs. Interrupt model demand=2000×3/100000=6%; dispatch 2 μs. Tail polling delay depends on the exact fixed arrival set; use the model and compare p95. No contention, interrupt grouping or handler scheduling modeled. Batched notifications can lower per-event overhead but add waiting.

A4: Even parity detects one flipped bit, misses a selected two-bit flip. The included CRC detects the selected cases but is not authentication or proof that all multi-bit corruption is detected. Every single-bit Hamming(7,4) pattern is corrected in the test. Two flips can produce the syndrome of a third bit, creating an incorrect message. Extra parity and decoder design are needed for SECDED.

## B — Storage

B1: HDD mechanical seek and rotation differ fundamentally from an SSD flash translation layer: erase block granularity, garbage collection, write amplification and wear. SATA/NVMe are interface/protocol considerations, not synonyms for media. Queue concurrency may increase throughput but can increase response time.

B2: profile B at random 4 KiB: service time = 90+4096/550 ≈97.447 μs. At Q=1, service limit ~10,262 IOPS or ~42.03 MB/s; Q=4 approximately 41,048 IOPS or 168.13 MB/s. At Q=64 the synthetic bandwidth cap applies: 550 MB/s ≈134,277 IOPS. Round-off accepted. This is an optimistic bound, not a measured result.

B3: with p=0.05 the nominal data-drive equivalents are 4,1,3,2 respectively. RAID0 exceedance = 1−0.95^4=0.18549375; RAID1=0.0025; RAID5 (at least two of four)=0.01401875; RAID6 (at least three)=0.00048125. Do not describe these as measured data-loss probabilities. Independent fixed-interval failures with no repair omit shared faults, rebuild, latent errors and actual protection behavior. RAID does not restore files deleted by mistake.

B4: sample values are in results/local_file_observations.csv, not universal. Same bytes and read-block sizes for sequential/permutation, three repeats, validated reads, explicit synchronization call, OS cache not controlled. A stronger experiment would record actual storage and filesystem, separate cache regimes under authorization, define direct/buffered I/O and achieved concurrency, collect latency distributions, and verify data. The fsync comparison does not prove crash durability.

B5: 64×256 MiB=16 GiB. 16 GiB/(2 GiB/s)=8 s lower bound under ideal aggregate transfer; metadata, synchronization, concurrent demand and patterns add costs. Collective I/O/striping may help depending on layout and facility guidance; backup policy is separate.

## C — Networking

C1: application defines messages, transport handles its delivery semantics, network routes packets and data link frames local hops. Oversubscribed uplinks can limit aggregate traffic even when access links are fast.

C2: A-B-D minimum base latency=0.2 ms, bottleneck 10 Gbit/s. A-C-D widest=100 Gbit/s, base latency 0.6 ms. BDP = 10e9×0.001/8=1,250,000 bytes. 64 KiB window ceiling = 65,536×8/0.001 ≈0.524288 Gbit/s. Assumes steady rate/RTT, no headers/loss/ramp-up or sharing.

C3: flow control prevents overwhelming the receiver; congestion control responds to network conditions. The deterministic FIFO model has a fixed service rate and finite packet capacity. Consult results/queue_model.csv: at offered load 1.5 the larger buffer accepts more during a finite run but increases queue delay; persistent overload cannot be solved by buffering. No ACK or sender response is modeled.

C4: the receiver reads an exact four-byte big-endian length followed by the bounded payload, rather than assuming a single recv returns a message. Values are actual localhost application RTT observations; median/p95 depend on scheduling and sample size. UDP preserves datagram boundaries, not TCP delivery semantics; RDMA uses registered memory permissions, adapter resources, queues and completions. The experiment does not use RDMA or a physical network.

C5: specify approved endpoints/resources, no unapproved stress workload, payload sizes, topology, process placement, transport, repetitions and timing boundaries. Verify data integrity, limit resource use, protect access and identities, and avoid logging credentials. Measure latency and throughput independently; record variance and contextual factors. A genuine fabric measurement must not be inferred from loopback data.
