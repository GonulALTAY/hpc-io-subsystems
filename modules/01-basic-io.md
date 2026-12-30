# Module 1 — Basic Input/Output

**Estimated guided study:** 240 minutes | **Prerequisites:** memory hierarchy and operating-system fundamentals

## 1. The I/O system as a chain of responsibility (40 min)

A program cannot treat an input/output device as an ordinary CPU register or simple byte array. Its operations pass through a software interface, the kernel or a user-space driver, a device controller and a link or bus. A storage device might need command submissions, data transfer and completion notification; a network device may maintain descriptors for receive and transmit queues.

Trace a typical buffered file read through these layers:

1. The application issues a library call or system call.
2. The operating system resolves the file and checks access permissions. A page-cache hit may be serviced without performing a new physical read.
3. For a miss, the file system maps the request to blocks and the storage stack organizes it into device requests.
4. A driver submits commands to device queue structures; a controller performs the required transfer.
5. Completion may be observed by polling or notified using interrupts. The operating system wakes or schedules the waiting application as needed.
6. The data is returned; the application records completion according to its API semantics.

This abstract path depends on operating system, caching, asynchronous APIs, memory mappings and actual device configuration. It should not be mistaken for an invariant physical sequence.

### Components and interfaces

| Component | Function | Example of a performance concern |
|---|---|---|
| CPU, memory and memory controller | Request creation, processing, buffers, DMA visibility | CPU time and memory bandwidth can limit I/O |
| System interconnect | Transactions among CPU, memory, controllers and peripherals | PCIe lane/link capacity, topology and shared resources |
| Device controller | Coordinates commands, transfers and completions | Queue depth, controller service and firmware |
| Device protocol | Defines commands or framing | NVMe command queues, USB transfer types, SATA commands |
| Driver | Translates requests and enforces device/OS constraints | Interrupt affinity, batching, ordering, backpressure |
| Application API | Defines what completion means to user code | Blocking, buffering, asynchronous completion, durability |

PCIe is a switched point-to-point interconnect, while a classic shared bus uses a different arbitration model. Link throughput depends on lane count, signaling rate, encoding, protocol overhead, traffic direction and realized transaction patterns. Do not substitute advertised signaling rate for application payload throughput.

## 2. Register access, programmed I/O and DMA (40 min)

Control registers are often exposed through memory-mapped I/O (MMIO); some architectures have a separate port I/O address space. MMIO accesses may have ordering and caching rules different from normal memory. A driver programs device registers, populates descriptors, communicates readiness, and reads completion/status.

Programmed I/O can involve repeated CPU-mediated interactions. DMA enables a device or controller to transfer memory data with less CPU involvement in the bulk copy. The CPU still sets up, maps and synchronizes buffers and handles completion; DMA is not free or always faster for short transfers.

DMA addresses are not automatically interchangeable with CPU virtual or physical addresses. The IOMMU, DMA masks, mappings, coherency and ownership determine safe access. Drivers use operating-system DMA APIs and memory-ordering guarantees. A coherent DMA mapping does not remove the need for ordering barriers between descriptor writes and doorbell notifications. Read [R1](../REFERENCES.md).

For a synthetic transaction carrying N bytes, let B be ideal link payload capacity in decimal MB/s, p be programmed-I/O CPU demand in ns/byte, and d be DMA setup plus completion CPU demand in μs:

- Link time lower bound: N/B μs.
- Programmed I/O CPU demand: Np/1000 μs.
- DMA CPU demand: d μs.

The break-even CPU-demand threshold is N=1000d/p. This is not end-to-end latency: overlap, descriptor count, mapping costs, buffer synchronization and controller capacity can change realized results. Our exercise explicitly separates link time from CPU demand and does not add them into a measured runtime.

## 3. Polling, interrupts and batching (45 min)

Polling periodically checks whether work completed. A smaller interval may reduce detection delay while increasing CPU demand even when no work arrives. Interrupts notify the CPU when an event occurs; they avoid continuous checking but impose dispatch, context and service overhead. For many devices, MSI/MSI-X supports message-based interrupt delivery and multiple interrupt vectors ([R2](../REFERENCES.md)). Modern high-throughput software may use interrupt moderation, coalescing, queues and hybrid polling/interrupt methods.

For the simplified notification model, generated event time t_i is detected on the next polling time ceil(t_i/P)P. Detection delay is the difference. If each poll costs c microseconds, normalized periodic CPU demand is c/P. If each interrupt costs h and N events occur in horizon T, demand is Nh/T. A fixed dispatch delay in the model is an assumption, not measured hardware latency.

Compare median/mean and tail latency. A low average may hide occasional long waits. A simulated ratio above one means the budget is infeasible under the simplified assumptions; the model does not simulate backlog or interrupt contention. Real systems depend on completion service, workload burstiness, scheduling, CPU affinity, wakeups and device-specific mechanisms. Examine the implications for a high-rate inference pipeline or checkpoint phase, where many completions may arrive together.

![Illustrative completion notification trade-off](../results/notification_tradeoff.png)

## 4. Error detection, correction and integrity (45 min)

A parity bit detects odd numbers of flipped bits but can miss even numbers. A CRC computes a polynomial remainder over GF(2) to detect classes of accidental corruption; the guaranteed detection properties depend on the polynomial and message length. The laboratory uses Python's CRC-32 and explicitly tests selected single and double flips, without claiming detection of all corruption patterns. Neither parity nor CRC authenticates a sender or protects against malicious replacement.

Hamming(7,4) encodes four bits into seven using three parity checks whose syndrome identifies a single flipped position. Label bit positions 1 through 7. Parity positions 1,2,4 cover positions that have the respective binary index bit set. Use even parity. A nonzero syndrome in the single-error model identifies one bit to toggle. With two errors the same decoder may miscorrect; Hamming(7,4) is not SECDED without an added overall parity bit and appropriate decoding logic.

Modern systems may use ECC memory, link CRCs/retransmission, protection information, storage checksums, replicated data and end-to-end validation. These mechanisms address different fault models; one successful checksum never proves the data was durably stored or semantically correct.

## 5. Laboratory and system-design task (45 + 25 min)

Open [Lab 1](../labs/01_basic_io.ipynb). Inspect synthetic notification times and sweep polling intervals under fixed arrivals. Calculate DMA break-even and compare control overheads for small and large transfers. Inject selected bit flips, verify CRC behavior, and run every single-bit Hamming error through the correction algorithm.

Design a completion strategy for a workload with 2,000 completions per 100 ms and a strict tail-delay target. Identify which model assumptions are unrealistic. Draw the path from application request to the device and back, marking ownership, buffering, completion and integrity. Submit an explanation and the calculated outputs using [Assessment A](../assessment/ASSESSMENT.md).
