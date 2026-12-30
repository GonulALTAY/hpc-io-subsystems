# Module 2 — Storage Systems

**Estimated guided study:** 240 minutes | **Prerequisites:** basic I/O, memory hierarchy

## 1. HDD and SSD internals (45 min)

A magnetic hard disk reads and writes sectors on rotating platters using an actuator and read/write heads. Service time depends on seek distance, rotational latency, transfer time, queue scheduling and caching. Sequential access is often favorable because the head need not reposition for each unrelated block. Random access to dispersed blocks can be dominated by positioning overhead.

A flash SSD stores data in pages organized in erase blocks. NAND generally cannot overwrite a page in place without an erase cycle at larger granularity. A flash translation layer maps logical block addresses to physical locations and manages garbage collection, wear leveling and bad blocks. Overprovisioning and workload history affect performance, endurance and write amplification. An SSD may still show substantial tail latency despite having no mechanical seek.

SATA is an interface/protocol ecosystem; NVMe is an optimized storage command protocol usually transported over PCIe in a local machine. They are not different storage media by themselves. NVMe uses submission and completion queues; the OS block layer can support multiple hardware and software queues. Linux blk-mq is described in [R3](../REFERENCES.md).

### Compare the appropriate metrics

- IOPS: completed I/O operations per second. Always state request size, access pattern, read/write mix and queue depth.
- Throughput: bytes per second. For fixed-size requests, IOPS × block bytes = bytes/s. Use decimal MB/s versus binary MiB/s consistently.
- Service and response time: response includes queue wait and service; average and tail quantiles may differ.
- Endurance, write amplification, recovery time and data integrity: different dimensions from raw speed.

For fixed request size S, illustrative device latency L and bandwidth B, a simple service-time estimate is t = L + S/B. Under optimistic independent concurrency Q, an IOPS ceiling is min(Q/t, B/S) in consistent units. This bound does not account for contention, seek scheduling, controller limits, queue wait, write amplification or cache. It is neither a prediction of real SSD performance nor a derivation of actual achieved queue depth.

![Synthetic storage concurrency model](../results/device_queue_model.png)

## 2. Reliability, RAID and backup boundaries (40 min)

Equal-sized drives of capacity C illustrate simple capacity trade-offs. RAID 0 stripes data across n drives, provides nC data capacity but no redundancy. RAID 1 (two copies in this module) provides C usable capacity and can tolerate loss of either one drive. RAID 5 (single parity) provides (n−1)C capacity and typically tolerates one failed drive; RAID 6 (dual independent parity) provides (n−2)C and typically tolerates two failed drives. Actual implementations have layout, controller and rebuild details. Parity updates can make small writes costly; degraded reads and rebuilds can affect performance.

Suppose n drives independently fail in a single observation interval with identical probability p. No repair occurs in that interval, and the array ideally tolerates m failures. The probability of exceeding that count is

`P(K>m) = sum_{k=m+1}^n C(n,k) p^k (1−p)^(n−k)`.

This is a binomial scenario model, not an annualized probability of actual data loss. In practice failures correlate, rebuilds change exposure, parity/correction can encounter uncorrectable read errors, and controllers, firmware, infrastructure or operator mistakes create different failure paths.

RAID availability is not a backup. Backups, independent failure domains, version history, restore testing and end-to-end checksums are separate design concerns. For scientific results retain data provenance, checksums, the schema or format version and an independent reproducible copy. See the foundational RAID work [R6](../REFERENCES.md).

## 3. OS caching, synchronization and durability (45 min)

Application buffering and OS page caching are distinct. Python opening a file with buffering=0 avoids Python's buffering but does not disable the OS page cache. A completed buffered write may initially update memory rather than storage media. A subsequent fsync requests synchronization of file data and required metadata, with operating-system/file-system semantics; after a crash, a new directory entry may require syncing the containing directory as well. Power-loss protection and device behavior matter. No local timing alone proves crash durability ([R4](../REFERENCES.md)).

A sound benchmark documents allocation, total data, access size/alignment, repeated trials, cache state, read/write ratio, queue depth, filesystem, time boundaries, and observed variability. Tools such as fio can be useful for controlled workloads; desired and achieved I/O depth may differ, especially with synchronous APIs or buffered asynchronous operations ([R5](../REFERENCES.md)). This portfolio does not issue raw device writes, drop system caches, or execute privileged benchmark commands.

### Why the local exercise intentionally avoids device claims

The local script creates disposable 8 MiB files, generates data before timing, measures one large write then a write-plus-fsync interval, and reads 4 KiB blocks in sequential and permuted order. Each read uses the same total bytes and verifies the expected contents after the timer. It randomizes the order of the two read trials. It does not establish cold cache, physical backing hardware, or queue depth beyond single synchronous requests. Local values are application-observed throughput and can exceed real media bandwidth because caching and virtual storage may satisfy requests.

![Local buffered I/O measurement with three repeat observations](../results/local_file_observations.png)

## 4. Storage for scientific computing (40 min)

A checkpoint for a distributed simulation can create an intense synchronized write burst from many ranks. Compute nodes may access a parallel filesystem with metadata servers and storage targets; file striping can distribute bulk data among targets. Many small files can overload metadata operations, while excessively wide striping can waste resources. NERSC's guidance illustrates how these decisions depend on the filesystem and workload ([R7](../REFERENCES.md)).

Consider one 64-rank job writing 256 MiB per rank. Total 16 GiB. A sustained 2 GiB/s aggregate filesystem transfer ceiling implies at least 8 s for payload transfer alone; per-rank advertised disk throughput does not independently apply to shared resources. Additional costs may include serialization, file open/create, metadata, synchronization and contention. Collective I/O (e.g., MPI-IO, parallel HDF5) may aggregate requests depending on access pattern. Neither collective I/O nor striping automatically improves every workload.

Design a checkpoint, restart and archive policy. Identify metadata vs data-path operations. Explain how to benchmark the pattern safely on an authorized system and which facility-specific constraints must be consulted before load testing.

## 5. Lab and assessment (50 + 20 min)

Open [Lab 2](../labs/02_storage.ipynb). Analyze fictional devices under request-size and concurrency changes, estimate ideal RAID failure exceedance, then run bounded local buffered-file trials. Report per-run values and median rather than a single best number. Compare sequential and permuted reads with identical byte counts and block sizes, stating what remains uncontrolled. Propose a scientifically sound follow-up under authorization if actual cluster access becomes available. Complete [Assessment B](../assessment/ASSESSMENT.md).
