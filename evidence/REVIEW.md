# Pedagogical and technical review

An internal quality record for the teaching prototype, not an independent expert review or a classroom outcome evaluation.

| Risk | Design correction | Validation / remaining limitation |
|---|---|---|
| I/O vocabulary without architecture understanding | Explicit request/component path, MMIO/PIO/DMA distinctions | Course diagram task and A1; hardware trace not performed |
| Interrupt and DMA assumptions reported as measurement | Separate model inputs, CPU demand and link time; use tail quantiles | Fixed-arrival and unit checks; no hardware instrumentation |
| Error detection confused with integrity/security or correction | Selected CRC/parity cases, all single-bit Hamming errors, failed double flip | 16 inputs × 7 injections verified; no guarantee for arbitrary corruption |
| Fictional disk values treated as specifications | Generic profiles, latency/bandwidth cap, explicit units | Bounds tested; physical models simplified |
| RAID failure model overinterpreted | Binomial no-repair ideal scenario and capacity/tolerance | Analytical checks; not real failure/rebuild model |
| Local file timing passed off as media benchmark | Temp files, controlled byte counts, repeats, verified contents, OS buffering and fsync boundary explicitly stated | Local observations executed; cache/device/filesystem backing not identified |
| TCP flow control mistaken for congestion or network capacity | BDP model, finite FIFO scenario, separate actual localhost TCP experiment | Route, BDP, queue and framing tests; no physical link or RDMA measurement |
| Assessment limited to following code | 14 measurable objectives, criterion-level 100-point rubric, independent tasks | Instructional design present; pilot/peer review pending |

Before release: independently review systems content, confirm references, test Jupyter/OS compatibility and accessibility, pilot instructional pacing with consent and approve publication/licensing. No external review, previous classroom use, production network or HPC hardware experiment is claimed.
