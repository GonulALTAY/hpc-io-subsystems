# Module 3 — Networking

**Estimated guided study:** 240 minutes | **Prerequisites:** I/O architecture, elementary graphs and TCP/IP fundamentals

## 1. Network layers, topologies and paths (45 min)

For a networked application, user data becomes a transport-layer stream or datagram, is carried by network-layer packets and finally by local link frames. The OSI model is a conceptual separation of responsibilities. TCP/IP implementations need not contain seven strictly separate components.

| OSI layer | Typical responsibility | Teaching examples |
|---|---|---|
| 7 Application | Application protocol semantics | HTTP, SSH, distributed I/O |
| 6 Presentation | Representation, encoding, encryption concepts | serialization, compression, cryptographic representation |
| 5 Session | Application session lifecycle concepts | session coordination, reconnect policies |
| 4 Transport | End-to-end data delivery | TCP byte stream; UDP datagrams |
| 3 Network | Logical addressing and forwarding | IPv4/IPv6, routing |
| 2 Data link | Local frame addressing and error detection | Ethernet, VLAN, frame CRC |
| 1 Physical | Signaling on the medium | fiber, copper, radio link |

Encapsulation and MTU constrain payload size; headers and link encoding consume overhead. Distinguish switches forwarding frames from routers forwarding packets, although modern hardware may implement multiple layers.

Network topology shapes possible paths: star and tree, leaf–spine or fat-tree fabrics, torus and mesh. A hierarchical topology may have oversubscription if aggregate edge demand exceeds uplink capacity. A torus can give predictable neighbor structure but longer routes for some distant communications. Equal-cost multipath can distribute traffic across multiple paths; hashing may cause flow imbalance.

### Routing metrics

Model each link as a base delay and payload capacity. Minimum-latency routing minimizes a sum of link weights; a Dijkstra algorithm with nonnegative weights finds a shortest path. A widest path maximizes the minimum capacity along the path. These objectives can choose different routes. Real routing may use policies, metrics, congestion information, dynamic state and equal-cost choices. In the synthetic graph, A-B-D has base delay 0.2 ms and 10 Gbit/s bottleneck; A-C-D has 0.6 ms and 100 Gbit/s. A latency-sensitive small exchange may favor the former, while sustained large transfer capacity might favor the latter, subject to queueing and shared demand.

## 2. Flow control, congestion and the bandwidth-delay product (50 min)

TCP provides an ordered, reliable byte stream with sequence numbers, acknowledgments and retransmission mechanisms. An application must define its own message boundaries. TCP receiver-advertised window protects receiver capacity (flow control); congestion control adjusts sending to network conditions. The effective amount in flight may be constrained by both, along with implementation limits. Classic congestion algorithms include slow start, congestion avoidance and loss-recovery mechanisms; actual implementations can differ. See [R8–R9](../REFERENCES.md).

For link payload capacity B bits/s and round-trip time RTT seconds, bandwidth-delay product B·RTT/8 gives bytes in flight needed to occupy the path under ideal steady-state assumptions. If an effective window of W bytes limits outstanding data, an ideal throughput ceiling is min(B, 8W/RTT). This neglects startup dynamics, headers, ACK behavior, retransmission, multiple bottlenecks and congestion-window adaptation. It is a useful diagnostic bound, not a TCP performance simulator.

A 10 Gbit/s path with 1 ms RTT needs about 1.25 MB of in-flight data to fill the modeled path. With an effective window of 64 KiB, the ideal payload ceiling is approximately 0.524288 Gbit/s. At greater RTT the same window occupies less potential bandwidth.

![Window-limited ideal throughput](../results/window_model.png)

### Queueing and buffering

A finite FIFO buffer can accept arrivals until full; new arrivals are dropped in this model when capacity is reached. Serialization time for a packet is packet bits divided by link rate. When offered load is persistently above service capacity, larger buffers may reduce observed drops over a finite run while raising delay; they cannot increase link capacity. Large buffers can create excess latency. Real systems use congestion control, scheduling, active queue management and traffic classification. The laboratory uses deterministic arrivals, a constant service time and a capacity including the packet currently being served. It is not an implementation of TCP or a production traffic generator.

![Queue occupancy trade-offs](../results/queue_model.png)

## 3. Protocol behavior and HPC communication (45 min)

UDP provides datagrams without TCP's ordered reliable stream semantics ([R10](../REFERENCES.md)); an application requiring reliability must account for losses, duplication, reordering and congestion obligations. TCP is a stream; calls to send and recv do not create application-message boundaries. Use an explicit length prefix or delimiter with bounded size and validate before allocation.

RDMA allows appropriately authorized and registered memory access through network adapters, often reducing CPU involvement in data movement. It uses resources such as queue pairs, work requests, completion queues and memory region permissions. RDMA does not imply that communication is free, durable, always zero-copy or unrestricted, and memory registration and synchronization costs matter ([R11](../REFERENCES.md)). InfiniBand and RDMA-capable Ethernet deployments have different transport, fabric and congestion configurations. MPI libraries may choose underlying transports depending on configuration. Do not infer RDMA latency from the TCP echo exercise.

A distributed computation may communicate small control messages, collective reductions and large tensor or checkpoint payloads. For a toy communication expression T≈α+β·S, startup α dominates small payloads and per-byte transfer cost βS dominates large payloads. This model should be calibrated for a particular transport, message-size range, process placement and contention conditions.

## 4. Integrity, security and QoS (35 min)

Frame checksums detect accidental corruption at the relevant layer. They are not a cryptographic authentication mechanism. Use appropriate authenticated encryption, verified peer identity, access control and isolation on real networks. TLS provides a secure channel under correct authentication and configuration ([R12](../REFERENCES.md)); the localhost framing demonstration intentionally does not implement encryption.

For HPC fabrics, consider management-plane separation, least privilege, segmentation, authorization of communication endpoints and safe key handling. RDMA keys/permissions must be carefully scoped. Collect measurements only on systems you are authorized to use. Never regard a local TCP echo server as a production service: it binds loopback, limits the frame, checks payload equality and shuts down after a fixed number of trials.

Quality of service concerns latency, loss, throughput, jitter and fairness under competing workloads. A latency quantile needs a defined sample population and timing boundary. Small-sample tail estimates are unstable, and application-measured loopback round-trip time includes scheduling, socket, protocol and both application endpoints rather than physical NIC or switch traversal.

## 5. Laboratory and assessment (45 + 20 min)

Open [Lab 3](../labs/03_networking.ipynb). Analyze shortest versus widest paths, calculate window-limited throughput for three RTTs and observe finite-queue overload. Run a bounded TCP localhost frame/echo experiment; compare median and tail observations at fixed payload sizes. Explain why the result cannot be extrapolated to an interconnect. Propose an authorized cluster communication benchmark with controls and evidence capture, including separate latency and throughput objectives. Submit [Assessment C](../assessment/ASSESSMENT.md).
