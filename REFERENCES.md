# Scientific and technical references

External material is linked for independent study; the experiments and numerical profiles in the repository are original pedagogical examples, not hardware specifications or reproduced benchmarks.

| ID | Source | Scope |
|---|---|---|
| R1 | Linux kernel documentation, [Dynamic DMA mapping guide](https://docs.kernel.org/core-api/dma-api-howto.html) | DMA addresses, coherent and streaming mappings, synchronization |
| R2 | Linux kernel documentation, [MSI Driver Guide](https://docs.kernel.org/PCI/msi-howto.html) | PCI/PCIe message-signaled interrupts, interrupt vectors |
| R3 | Linux kernel documentation, [Multi-Queue Block IO](https://docs.kernel.org/block/blk-mq.html) | Block-layer software/hardware queues and modern storage parallelism |
| R4 | Linux manual pages, [fsync(2)](https://man7.org/linux/man-pages/man2/fsync.2.html) | Synchronization semantics and limits |
| R5 | Flexible I/O Tester, [fio documentation](https://fio.readthedocs.io/en/latest/fio_doc.html) | Workload parameters, buffering and achieved I/O depth |
| R6 | Patterson, D. A., Gibson, G. A., & Katz, R. H. (1988). [A case for redundant arrays of inexpensive disks (RAID)](https://doi.org/10.1145/50202.50214), SIGMOD, 109–116. | Redundant storage concepts and trade-offs |
| R7 | NERSC, [I/O resources](https://docs.nersc.gov/performance/io/) and [Lustre striping](https://docs.nersc.gov/performance/io/lustre/) | Practical parallel-filesystem patterns; site-specific guidance is not universal |
| R8 | IETF, [RFC 9293: Transmission Control Protocol](https://datatracker.ietf.org/doc/html/rfc9293) | TCP byte stream, reliability, receive window and congestion control context |
| R9 | IETF, [RFC 5681: TCP Congestion Control](https://datatracker.ietf.org/doc/rfc5681/) | Classic TCP congestion-control algorithms and reference context |
| R10 | IETF, [RFC 768: User Datagram Protocol](https://www.rfc-editor.org/info/rfc768/) | Datagram service |
| R11 | NVIDIA, [RDMA Aware Networks Programming User Manual](https://docs.nvidia.com/rdma-aware-networks-programming-user-manual-1-7.pdf) | Work queues, completion queues, memory registration and permissions |
| R12 | IETF, [RFC 9846: TLS 1.3](https://www.rfc-editor.org/info/rfc9846/) | Authenticated and confidential transport context |
| R13 | Hamming, R. W. (1950). Error detecting and error correcting codes. *Bell System Technical Journal*, 29(2), 147–160. | Classical parity-check and single-error correction principles. |

The network experiments use the Python socket interface to a localhost connection. No RDMA implementation, external socket service, or physical-network measurement is claimed.
