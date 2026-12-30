# HPC Input/Output Subsystems

**Computer architecture · Storage systems · Network communication · Reproducible performance analysis**

An independent English-language academic teaching and self-study portfolio prepared for Dr. Gönül Altay, computer engineer, vocational educator, Cisco Networking Academy instructor and researcher. The material connects processor-to-device interaction with data-intensive workloads, storage reliability and communication bottlenecks.

The focus is not memorizing device names or protocol layers, but learning to identify a bottleneck, choose appropriate metrics, design a controlled experiment and explain what the result actually supports.

## Twelve-hour learning pathway

| Module | Suggested time | Practical investigation |
|---|---:|---|
| [1. Basic Input/Output](modules/01-basic-io.md) | 4 h | [Notification, DMA and integrity](labs/01_basic_io.ipynb): polling versus interrupt notification, data-movement costs, CRC and Hamming(7,4) |
| [2. Storage Systems](modules/02-storage-systems.md) | 4 h | [Storage experiments](labs/02_storage.ipynb): synthetic device/RAID models, sequential/permuted buffered reads, write and fsync comparison |
| [3. Networking](modules/03-networking.md) | 4 h | [Networks and communication](labs/03_networking.ipynb): shortest and widest routes, bandwidth-delay product, finite queues, local TCP frames |

**Prerequisites:** memory hierarchy, basic operating-system concepts, TCP/IP fundamentals and elementary Python. Each experiment can be run on a local machine without access to a cluster, administrator privileges, proprietary software, raw block devices or external network endpoints.

## Inspectable evidence

### I/O completion and CPU overhead

Synthetic polling and interrupt-notification costs expose a measurable-design trade-off. The input assumptions are specified; these are not measurements of the OS interrupt handler.

![Synthetic completion notification tradeoff](results/notification_tradeoff.png)

### Storage: distinguish system observations from a device benchmark

The local file demonstration writes disposable 8 MiB files, verifies every read, uses three repeats, and distinguishes buffered writes from writes followed by a synchronization request. The underlying storage device and cache state are not controlled. These observations are useful for teaching timing and repeatability, **not as physical HDD, SSD, NVMe or cluster performance results**.

![Local buffered I/O observations](results/local_file_observations.png)

### Network: understand bandwidth, latency and congestion as distinct dimensions

The FIFO model exposes how larger buffers can exchange packet drops for longer queueing latency when offered load exceeds service. It does not implement TCP congestion control. A separate loopback TCP echo exercise measures application round trips on localhost; no external host is contacted.

![Finite queue loss and latency under offered load](results/queue_model.png)

## Reproduce the experiments

Python 3.11+; run from the repository root:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m io_labs.run_all
python -m io_labs.verify_notebooks
```

Use JupyterLab or VS Code to open the three notebooks (install Jupyter and an appropriate kernel separately). The project needs permission to write disposable files in its own directory and to bind a localhost socket. It never modifies existing files in its I/O experiments; temporary files are automatically cleaned up. Results files are overwritten by rerunning the main script, so copy them separately for multi-run comparisons. The supplied notebooks contain locally executed baseline code-cell output; interactive notebook UI behavior has not been verified.

- [Learning objectives](instructor/LEARNING_OUTCOMES.md) and [instructor guide](instructor/INSTRUCTOR_GUIDE.md)
- [Assessment and scoring rubric](assessment/ASSESSMENT.md) and [worked solutions](assessment/SOLUTIONS.md)
- [Technical and pedagogical review](evidence/REVIEW.md)
- [Verification report](evidence/VALIDATION.md), [test log](evidence/test_log.txt), [experiment summary](results/summary.json)
- [Scientific and technical references](REFERENCES.md)

## Academic context and publication boundaries

The content reflects computer engineering, networking and teaching topics relevant to Dr. Altay's academic and vocational background. The examples are independently prepared teaching demonstrations, with AI assistance for her review. No previously delivered course, external certification of these materials, production system experiment, HPC resource performance or independent peer review is claimed.

Related work: [academic and technical portfolio](https://github.com/GonulALTAY), including quantum computing and reproducible experiment examples. Credentials, institutional data and private research code are not included.
