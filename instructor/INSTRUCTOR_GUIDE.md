# Instructor guide

Suggested audience: undergraduate/graduate computing learners and practicing technical professionals. The 12 hours below include guided exercises and assessment preparation; completion times are design estimates, not measured learning data.

| Session | Minutes | Approach | Evidence |
|---|---:|---|---|
| 1 | 40 | Trace an I/O request; label roles of controller, memory and protocols | Architecture diagram |
| 1 | 40 | Compare MMIO/PIO and DMA; calculate CPU demand | Unit-consistent table |
| 1 | 45 | Predict notification delay and CPU demand under changing event rate | Model interpretation |
| 1 | 45 | Classical parity, CRC and Hamming syndrome | Single/double-flip observations |
| 1 | 45 | Execute Lab 1 and modify a single parameter | Reproducible model results |
| 1 | 25 | Review design scenario and feedback | Assessment A |
| 2 | 45 | Compare HDD and flash internal operations, interfaces and metrics | Device comparison |
| 2 | 40 | Derive ideal RAID capacity/failure exceedance | Scenario table |
| 2 | 45 | Discuss page cache, fsync and measurement control | Experimental plan |
| 2 | 40 | Analyze shared storage and HPC checkpoint patterns | Data-path and metadata map |
| 2 | 50 | Execute bounded local file observations; compare raw measurements | Repeat table and median |
| 2 | 20 | Interpret result scope; feedback | Assessment B |
| 3 | 45 | Trace layers and topologies; analyze path metrics | Graph decision |
| 3 | 50 | Window/RTT, queue service, congestion and flow control | Correct calculations |
| 3 | 45 | Distinguish TCP, UDP, RDMA and MPI contexts | Protocol comparison |
| 3 | 35 | Integrity, identity and authorization, QoS | Threat/control map |
| 3 | 45 | Execute routing, queue, and localhost echo lab | Tables and round-trip values |
| 3 | 20 | Evaluate measurement design | Assessment C |
| **Total** | **720** | | |

## Preparation and readiness

Use a short diagnostic on decimal MB vs binary MiB, request vs completion, Python arrays, units of latency/throughput, and basic TCP concepts. Provide remediation on missing topics. Create an isolated Python environment using the requirements file. All experiments are bounded; ensure a writable repository directory and loopback sockets permitted by the local environment. No administrator access or physical cluster access should be required.

## Teaching method: prediction, measurement, interpretation

For each lab, ask the learner to predict the effect of one parameter. Preserve the baseline, change one factor, report input and output units, check correctness, describe the model omissions, and write a conclusion proportional to evidence. For live observations include all repeats and explain variability; never grade exact performance equality with bundled run logs.

### Misconception-targeted feedback

- **"DMA requires no CPU."** Ask the learner to allocate/setup a descriptor, map buffers and handle completion.
- **"Interrupts are always faster."** Ask under which event rate, dispatch and power conditions; compare the two model costs.
- **"Hamming corrects all two-bit errors."** Run a double-error pattern and contrast the available syndrome with a true SECDED code.
- **"Faster buffered reads prove faster SSD."** Require cache-state controls and hardware identity; inspect which timing boundary is used.
- **"RAID is backup."** Provide a shared-failure or accidental deletion case and ask about restore independence.
- **"Bandwidth and latency are the same."** Compute different route and BDP outcomes for small and large transfers.
- **"A bigger buffer solves congestion."** Run finite FIFO overload and explain the loss/tail-delay trade-off.
- **"One recv returns one application message."** Trace the length-prefixed frame parser and short-read behavior.
- **"Loopback RTT is fabric latency."** Require a timing-boundary diagram identifying processes, OS and absence of hardware link traversal.

## Accessibility and validation

Provide tabular CSVs, labeled plots, readable text and alternative written architecture descriptions. Instructors can use scripts if learners have no notebook UI. Test installations and assistive technologies on intended platforms. Ask learners to annotate outcomes rather than rely on plot color. Do not run stress workloads or unauthorized network experiments.

## Planned pilot and revision

Review the technical content with an appropriate systems expert and test the notebook interface before delivery. Administer matched anonymous pre/post questions, report criterion-level achievement and completion time, and collect consent-based usability feedback. Avoid treating a small uncontrolled pilot as causal evidence. Use the results to revise misconceptions, examples and timings. No learner performance data have yet been collected.
