# Assessment: I/O systems (100 points)

## A. Basic Input/Output (30 points)

- **A1 (8):** Draw or describe the application-to-device path of a file request, differentiating memory, controller, interconnect, command protocol, driver, page cache and completion. Explain the difference between a cache hit and a device request.
- **A2 (6):** At link capacity 1,000 MB/s, programmed-I/O CPU demand 10 ns/byte and DMA demand 3 μs, calculate link time for 4096 bytes, both CPU demands and break-even size. Explain two omitted overheads.
- **A3 (8):** For 2,000 events in 100 ms, fixed 0.5 μs/poll, 3 μs/interrupt, 2 μs dispatch, compare 5, 25, 100 μs polling intervals using one fixed seeded arrival set. Report CPU demand and modeled tail delays with units; discuss batching and model limits.
- **A4 (8):** Show parity and CRC results for one and two flipped bits, demonstrate single-error Hamming correction and a double-error miscorrection. Explain detection versus correction and authentication.

## B. Storage Systems (35 points)

- **B1 (7):** Contrast HDD mechanics and SSD flash translation/erase granularity; distinguish media from interfaces. Explain caching and queue depth.
- **B2 (7):** Using synthetic profile B, calculate optimistic IOPS/MB/s at 4 KiB random requests and Q=1,4,64. Explain the capacity ceiling and why these are not achieved rates.
- **B3 (7):** At p=0.05, compare RAID0(4), RAID1(2), RAID5(4), RAID6(4) using data-drive equivalents and binomial exceedance. Discuss correlated failures, rebuilds and backup independence.
- **B4 (9):** Run the local bounded experiment and report three repeats per operation, medians, file/block size and limits of buffering/synchronization. Explain why this does not identify a real HDD/SSD performance result; describe improved benchmark controls.
- **B5 (5):** Calculate the payload transfer lower bound for a 64-rank checkpoint (256 MiB/rank, 2 GiB/s aggregate), then identify metadata, contention, collective I/O and backup/restore implications.

## C. Networking (35 points)

- **C1 (6):** Describe application, transport, network and link duties, plus one relevant architecture/oversubscription trade-off.
- **C2 (8):** Compare min-latency and widest paths in the supplied graph; compute BDP and window cap at 10 Gbit/s, RTT 1 ms, 64 KiB effective in-flight window. State assumptions.
- **C3 (8):** Explain flow versus congestion control (including a receiver window vs sender congestion window); analyze the queue rows at offered load 1.5 for capacities 8 and 128. Describe finite-run behavior and why the model is not TCP.
- **C4 (7):** Execute loopback trials with two payload sizes, report median/p95 with sample count, describe framing and short reads, distinguish TCP/UDP/RDMA and local vs fabric measurements.
- **C5 (6):** Propose a secure and authorized HPC communications experiment with controlled variables, isolation, timing boundaries, repeats, access authorization, integrity and QoS metrics.

## Criteria

Allocate points proportionally for correct calculation, reproducible evidence, technical explanation and scope. Full credit requires correct units and clearly stated assumptions. Suggested mastery: 70/100 plus essential correctness gates:
- A4: error correction and authentication distinguished.
- B4: local observations not presented as physical media or cluster benchmarks.
- C3/C4: flow control, congestion and TCP stream framing distinguished; no loopback extrapolation.

Permit targeted remediation and resubmission. Performance measurements vary by environment; assess the controlled method and interpretation rather than proximity to the bundled timing values.
