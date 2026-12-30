# Reproducibility and verification

**Local environment:** Python 3.12.16, NumPy 2.3.5, Matplotlib 3.10.8; Linux execution environment. The checked-in measurement samples were collected in the local execution environment on 30 December 2026. No system hostname, IP address other than literal localhost, institutional data or private hardware identifiers are recorded.

| Command | Result |
|---|---|
| `python -m unittest discover -s tests -v` | 20 tests passed, including bit-error injections, model units, path objectives, queue drops, bounded file observations and localhost frame echo. |
| `python -m io_labs.run_all` | Synthetic model tables, 12 local filesystem observations (3 repeats × 4 operations), 90 loopback application round trips (3 payloads × 30), six generated plots and JSON summary. |
| `python -m io_labs.verify_notebooks` | All 14 code cells across three notebooks executed in separate Python namespaces. The bundled notebook outputs capture a separate local run; their variable measurements need not equal the main results CSVs. |

## Types of evidence

**Deterministic/synthetic models:** notification delays, PIO/DMA CPU demands, bit-flip injection, device performance bounds, binomial array exceedance, abstract routing, window bounds and FIFO queues. Inputs are pedagogical assumptions; models are reproducible from code and data.

**Actual bounded local observations:** application-measured write/read timing in disposable files, and framed TCP round trips via localhost only. The local filesystem backing and OS cache state are not controlled. No raw device, physical network, cluster, RDMA adapter or HPC service is measured. Timing varies with CPU, OS, runtime, scheduling and storage environment; compare methods, not absolute performance across systems. The loopback measurements are application RTT, not IP ping or fabric latency. Tail results from small samples are descriptive, not precision estimates.

The tests cover correctness and invariants, not speed thresholds. The workflow will repeat the code checks on GitHub Actions when pushed; it has not been executed there yet. The interactive notebook UI, fresh installations on different platforms and classroom outcomes remain unverified.
