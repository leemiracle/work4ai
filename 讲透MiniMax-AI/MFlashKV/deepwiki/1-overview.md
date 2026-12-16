<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MFlashKV · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [docs/MFlashKV-MiniMax.pdf](docs/MFlashKV-MiniMax.pdf)

</details>



MFlashKV is a high-performance framework that enables accelerator kernels (NVIDIA CUDA and Ascend AIV) to perform direct 4 KiB NVMe block I/O over RDMA or UDMA transports, completely bypassing the OS kernel filesystem stack [README.md:1-12](). By shifting queue management and wave scheduling directly to the accelerator device, MFlashKV achieves ultra-low latency block access for accelerator-centric workloads [README.md:12-19]().

## System Topology and Core Concepts

The architecture separates the workload into an **Initiator** (running on the accelerator host) and an **SSD Target** (running the kernel module `mflashkv_target.ko` on the storage controller host) [README.md:12-13](). 

The fundamental abstraction bridging host and device code is the **IoLink**, which maps an accelerator connection directly to a dedicated NVMe I/O queue pair [README.md:12-12](). Workloads are organized into **IoBatch** structures containing request lists, device-side request counts, and execution results [DESIGN.md:5-7](). Execution is structured around **waves**, where the accelerator issues an initial wave of I/O requests during the submit phase and drains remaining waves during the finish phase [README.md:12-12](), [DESIGN.md:8-13]().

```mermaid
graph TD
    subgraph Initiator["Initiator Host"]
        App["Application Process"] -->|Calls API| HostAPI["mflashkv::cuda / mflashkv::ascend"]
        HostAPI -->|Submits Work| Stream["Native Stream"]
        Stream -->|Kernel Execution| DeviceKernel["Device Kernels (batch.cuh / queue_udma.cpp)"]
    end

    subgraph SSDTarget["SSD Target Host"]
        KernelMod["mflashkv_target.ko"] -->|Takes Control| NVMeCtrl["NVMe Controller & Namespaces"]
        KernelMod -->|Exports Queues| Transport["Transports (transport_verbs.h / transport_urma.h)"]
    end

    DeviceKernel -->|RDMA / UDMA 4 KiB Blocks| Transport
```
*Diagram 1: Topology mapping natural language components to code-level namespaces and kernel modules.*
Sources: [README.md:12-18](), [DESIGN.md:14-22](), [src/ascend/queue_udma.cpp:1-50](), [target/mflashkv_target.c:1-50]()

## Repository Layout

The codebase is organized into modular components separating public interfaces, initiator runtime implementations for different hardware platforms, the target-side kernel module, and verification examples:

* `include/mflashkv/`: Public headers defining shared batch descriptors (`batch.hpp`), NVMe command definitions (`nvme.hpp`), and backend APIs (`cuda.hpp`, `ascend.hpp`) [README.md:16-19]().
* `src/cuda/`: NVIDIA CUDA initiator backend, including host connection setup (`host.cc`) and device-side RDMA kernels (`batch.cuh`, `rdma.cuh`) [README.md:16-16]().
* `src/ascend/`: Ascend AIV initiator backend, handling URMA/HCCP link management and UDMA kernel execution (`queue_udma.cpp`, `queue.hpp`) [README.md:17-17]().
* `target/`: Linux kernel module (`mflashkv_target.ko`), control tool (`target_ctl`), and transport layers supporting Verbs and URMA [README.md:23-27](), [README.md:37-37]().
* `examples/`: End-to-end verification binaries demonstrating read and write operations for both CUDA and Ascend architectures [README.md:44-90]().

```mermaid
graph LR
    Root["MFlashKV Repository"] --> Include["include/mflashkv/"]
    Root --> SrcCUDA["src/cuda/"]
    Root --> SrcAscend["src/ascend/"]
    Root --> Target["target/"]
    Root --> Examples["examples/"]

    Include --> BatchHpp["batch.hpp"]
    Include --> CudaHpp["cuda.hpp"]
    Include --> AscendHpp["ascend.hpp"]

    SrcCUDA --> CudaHost["host.cc"]
    SrcCUDA --> CudaKernels["batch.cuh"]

    SrcAscend --> AscendUdma["queue_udma.cpp"]
    SrcAscend --> AscendQueue["queue.hpp"]

    Target --> TargetKo["mflashkv_target.c"]
    Target --> TargetCtl["target_ctl"]
```
*Diagram 2: Repository structure mapping directories to core source files.*
Sources: [README.md:1-90](), [DESIGN.md:1-23]()

## Child Pages

For comprehensive technical details, consult the following child pages:

- **1.1 Architecture and Design Rationale** — Detailed breakdown of the link/batch transport model, per-link NVMe queue pair configuration, device-side wave scheduling, graph replay mechanics, submit/finish split, and backend abstractions.
- **1.2 Getting Started and Build System** — Prerequisites, Makefile build targets (`cuda`, `ascend`, `target TRANSPORT=verbs|urma`), queue depth configuration (`DEPTH`), output artifacts, and step-by-step instructions for running read/write examples end-to-end.

Sources: [README.md:1-90](), [DESIGN.md:1-23]()

---

