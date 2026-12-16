# Page: Overview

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

# Page: Architecture and Design Rationale

# Architecture and Design Rationale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the architectural design and rationale behind MFlashKV's link and batch transport model [README.md:12-19] [DESIGN.md:1-3]. MFlashKV enables accelerator kernels (NVIDIA CUDA and Huawei Ascend AIV) to issue direct 4 KiB block I/O operations against an NVMe SSD over remote direct memory access (RDMA/UDMA), completely bypassing the Linux kernel filesystem layer [README.md:1-19] [DESIGN.md:1-3]. 

---

## Core Concepts and Topology

MFlashKV decouples host-side orchestration from device-side execution via three primary primitives:
* **`IoLink`**: Represents a logical connection binding an accelerator context to a single, dedicated NVMe I/O queue pair (submission and completion queues) on the target SSD controller [README.md:12-13] [DESIGN.md:1-3].
* **`IoBatch`**: Encapsulates work destined for a specific `IoLink`, containing a host/device-accessible list of block I/O requests, a device-side request count, and an array of completion results [README.md:19] [DESIGN.md:5-7].
* **Waves**: Sub-divisions of a large batch that fit within limited queue depth constraints or hardware WQE (Work Queue Element) windows. Device-side logic processes batches in iterative waves [README.md:12] [DESIGN.md:9-12].

```mermaid
graph TD
    subcode["Code Entity Space"]
    InitiatorApp["Application Host"] -->|Calls| HostAPI["mflashkv::cuda / mflashkv::ascend"]
    HostAPI -->|Submits| IoBatchStruct["IoBatch struct (include/mflashkv/batch.hpp)"]
    IoBatchStruct -->|Drives| IoLink["IoLink NVMe Queue Pair"]
    IoLink -->|RDMA/UDMA| SSDTarget["mflashkv_target.ko (target/mflashkv_target.c)"]
    SSDTarget -->|Direct Block I/O| NVMeController["NVMe SSD Controller NSID 1"]
```
*Sources: [README.md:12-19]*, *[DESIGN.md:1-24]*

---

## The Submit/Finish Split and Wave Scheduling

To maximize accelerator throughput and overlap host-device execution, MFlashKV implements a strict two-stage split across native accelerator streams: `submit_batches` and `finish_batches` [README.md:12] [DESIGN.md:5-11].

```mermaid
sequenceDiagram
    participant App as "Application Stream"
    participant Sub as "submit_batches()"
    participant Fin as "finish_batches()"
    participant Dev as "Accelerator Device Kernel"
    participant Tgt as "mflashkv_target.ko"

    App->>Sub: Launch first wave
    Sub->>Dev: Read link count & issue WQE wave 1
    Dev->>Tgt: Transmit NVMe commands (RoCEv2 / UDMA)
    Note over App,Tgt: Independent accelerator compute can run here
    App->>Fin: Launch completion & remaining waves
    Fin->>Dev: Complete wave 1, issue wave 2+
    Dev->>Tgt: Transmit remaining NVMe commands
    Dev->>Fin: Drain final completions
    Fin-->>App: Results ready for inspection
```
*Sources: [README.md:12]*, *[DESIGN.md:5-12]*

### Execution Phases
1. **Submit Phase (`submit_batches`)**: Reads each link's active request count from device memory and immediately dispatches the initial wave of NVMe block requests [DESIGN.md:9-10]. This allows host and device applications to execute independent compute workloads while the SSD processes the first wave [DESIGN.md:9-10].
2. **Finish Phase (`finish_batches`)**: Awaits and finalizes the first wave, dynamically issues any subsequent waves required to clear the total batch count, and drains completions until all requested blocks settle [DESIGN.md:11-12].

*Sources: [README.md:12]*, *[DESIGN.md:5-12]*

---

## Graph Replay and State Mutation

Wave scheduling state resides entirely within device-accessible memory. Rather than rebuilding command structures for identical access patterns, MFlashKV allows applications to mutate request buffers and execution counts directly in device memory, enabling high-performance GPU/NPU graph replay [DESIGN.md:12]. 

If an `IoLink` has an active request count of zero, kernels bypass transport logic entirely, maintaining zero-overhead idle states [DESIGN.md:12].

*Sources: [DESIGN.md:1-24]*

---

## Backend Abstraction

MFlashKV decouples the transport layer from the abstract batch descriptors via a pluggable backend interface [README.md:19] [DESIGN.md:14-22]. Both the NVIDIA CUDA and Huawei Ascend backends consume identical shared batch descriptors (`mflashkv`) while implementing target-specific link setup and execution routines on native streams [README.md:19] [DESIGN.md:14-22].

| Backend Component | Hardware Target | Transport Protocol | Host API Header |
|-------------------|-----------------|--------------------|-----------------|
| NVIDIA CUDA | Hopper or newer GPU (SM90+) [README.md:35] | RoCEv2 via DOCA GPUNetIO [README.md:16] | `include/mflashkv/cuda.hpp` [README.md:16] [DESIGN.md:20] |
| Ascend AIV | Ascend 950 AIV [README.md:36] | UDMA to local CPU URMA endpoint [README.md:17] | `include/mflashkv/ascend.hpp` [README.md:17] [DESIGN.md:21] |

*Sources: [README.md:14-38]*, *[DESIGN.md:14-24]*

---

# Page: Getting Started and Build System

# Getting Started and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [src/ascend/Makefile](src/ascend/Makefile)
- [src/cuda/Makefile](src/cuda/Makefile)
- [target/Makefile](target/Makefile)

</details>



This page covers the prerequisites, Makefile targets, configuration parameters like `DEPTH`, output artifacts, and end-to-end execution workflows for building and running MFlashKV across both CUDA and Ascend backends.

## Purpose and Scope

MFlashKV provides a high-performance storage acceleration framework bypassing traditional OS filesystems to issue direct 4 KiB NVMe block I/O over RDMA (Verbs/DOCA GPUNetIO) or UDMA (URMA). This document details how to provision the build environment, invoke target-specific Makefiles, manage build configurations, and verify the installation using the included read and write examples.

Sources: `[Makefile:1-25]()`, `[src/cuda/Makefile:1-51](), `[src/ascend/Makefile:1-39]()`, `[target/Makefile:1-26]()`

---

## Prerequisites

Building MFlashKV requires distinct toolchains depending on the target backend and hardware platform:

*   **CUDA Backend (`src/cuda`)**:
    *   NVIDIA CUDA Toolkit (`/usr/local/cuda`, nvcc) `[src/cuda/Makefile:2,16]()`.
    *   NVIDIA DOCA SDK (`/opt/mellanox/doca`) with GPUNetIO support `[src/cuda/Makefile:3,18]()`.
    *   Standard C++17 compiler (`g++`) `[src/cuda/Makefile:12-15]()`.
    *   InfiniBand/RDMA headers and libraries (`libverbs`, `mlx5`, `doca_verbs`, `doca_common`) `[src/cuda/Makefile:28]()`.
*   **Ascend Backend (`src/ascend`)**:
    *   Huawei CANN Toolkit (`ASCEND_HOME_PATH`) `[src/ascend/Makefile:4]()`.
    *   Bisheng compiler (`bisheng`) targeting Davinci architecture (`--npu-arch=dav-3510`) `[src/ascend/Makefile:8-9]()`.
    *   URMA and ACLSHMEM libraries (`-lurma`, `-lascendcl`, `-lshmem`) `[src/ascend/Makefile:5,14]()`.
*   **SSD Target Kernel Module (`target`)**:
    *   Linux kernel build system headers (`/lib/modules/$(uname -r)/build`) `[target/Makefile:6]()`.
    *   Optional OFED stack (`/usr/src/ofa_kernel/default`) when building with `TRANSPORT=verbs` `[target/Makefile:3,8-10]()`.

Sources: `[src/cuda/Makefile:1-51](), `[src/ascend/Makefile:1-39](), `[target/Makefile:1-26]()`

---

## Makefile Targets and Configuration

The build infrastructure is organized around a root `Makefile` that delegates to backend-specific sub-makefiles `[Makefile:1-26]`.

### Root Makefile Targets

| Target | Description | Source Reference |
| :--- | :--- | :--- |
| `make cuda` | Builds the CUDA static library (`libmflashkv_cuda.a`) and verification binaries (`read`, `write`) | `[Makefile:5](), `[src/cuda/Makefile:34]()` |
| `make ascend` | Builds the Ascend shared library (`libmflashkv_ascend.so`) and verification binaries | `[Makefile:6](), `[src/ascend/Makefile:21]()` |
| `make target TRANSPORT=verbs` | Builds the kernel module `mflashkv_target.ko` and `target_ctl` using InfiniBand Verbs | `[Makefile:7](), `[target/Makefile:1-20]()` |
| `make target TRANSPORT=urma` | Builds the kernel module `mflashkv_target.ko` and `target_ctl` using URMA | `[Makefile:8](), `[target/Makefile:12-20]()` |
| `make target-hbm` | Builds the CUDA HBM target management utility (`target_hbm`) | `[Makefile:9](), `[target/Makefile:21-23]()` |
| `make clean` | Removes the root `build/` directory and compiled target artifacts | `[Makefile:24-25](), `[.gitignore:1-10]()` |

Sources: `[Makefile:1-25](), `[target/Makefile:1-26]()`

```mermaid
graph TD
    RootMake["Makefile"] -->|make cuda| CUDA_Sub["src/cuda/Makefile"]
    RootMake -->|make ascend| Ascend_Sub["src/ascend/Makefile"]
    RootMake -->|make target TRANSPORT=*| Target_Sub["target/Makefile"]
    RootMake -->|make target-hbm| Target_HBM["target/Makefile (target_hbm)"]

    CUDA_Sub --> CUDA_Artifacts["build/cuda/sm_90/d2048/"]
    Ascend_Sub --> Ascend_Artifacts["build/ascend/"]
    Target_Sub --> Target_Artifacts["target/mflashkv_target.ko & target_ctl"]

    Sources: "Makefile, src/cuda/Makefile, src/ascend/Makefile, target/Makefile"
```

### The `DEPTH` Parameter

In `src/cuda/Makefile`, the queue depth parameter `DEPTH` dictates the maximum queue depth a link may use for storage sizing `[src/cuda/Makefile:5-7]()`:
```make
DEPTH ?= 2048
```
Each link runs at the depth reported by its endpoint (256, 512, 1024, or 2048, bounded by `DEPTH`). This value is passed to the compiler via `-DMFLASHKV_IO_DEPTH=$(DEPTH)` to size device-side circular buffers and completion queues `[src/cuda/Makefile:18]()`.

Sources: `[src/cuda/Makefile:1-51]()`

---

## Output Artifacts

Compiling the codebase places output files into structured directories:

*   **CUDA Backend Artifacts**:
    *   Library: `build/cuda/<ARCH>/d<DEPTH>/libmflashkv_cuda.a` `[src/cuda/Makefile:10,34]()`
    *   Examples: `build/cuda/<ARCH>/d<DEPTH>/read`, `build/cuda/<ARCH>/d<DEPTH>/write` `[src/cuda/Makefile:31]()`
*   **Ascend Backend Artifacts**:
    *   Library: `build/ascend/libmflashkv_ascend.so` `[src/ascend/Makefile:3,15]()`
    *   Examples: `build/ascend/read`, `build/ascend/write` `[src/ascend/Makefile:21]()`
*   **Target Module Artifacts**:
    *   Kernel Module: `target/mflashkv_target.ko` `[target/Makefile:1]()`
    *   Control Tool: `target/target_ctl` `[target/Makefile:20]()`
    *   HBM Management Tool: `target/target_hbm` `[target/Makefile:23]()`

Sources: `[src/cuda/Makefile:1-51](), `[src/ascend/Makefile:1-39](), `[target/Makefile:1-26]()`, `[.gitignore:1-12]()`

---

## End-to-End Execution Workflow

Running the I/O examples requires loading the target kernel module, configuring the NVMe controller endpoints via `target_ctl`, and invoking the host-side verification binaries.

```mermaid
graph LR
    Step1["insmod target/mflashkv_target.ko"] --> Step2["target_ctl prepare / connect"]
    Step2 --> Step3["Run Initiator Binary (read / write)"]
    Step3 --> Step4["libmflashkv_cuda.a / libmflashkv_ascend.so"]
    Step4 --> Step5["Direct NVMe block I/O over RDMA/UDMA"]

    Sources: "Makefile, src/cuda/Makefile, src/ascend/Makefile, target/Makefile"
```

1.  **Build the Target Module**:
    ```bash
    make target TRANSPORT=verbs
    ```
    This generates `target/mflashkv_target.ko` and `target/target_ctl` `[target/Makefile:1-20]()`.
2.  **Load the Kernel Module and Prepare Endpoints**:
    ```bash
    sudo insmod target/mflashkv_target.ko
    ./target/target_ctl prepare
    ./target/target_ctl connect
    ```
3.  **Build the Initiator Library and Examples**:
    *   For CUDA:
        ```bash
        make cuda
        ```
    *   For Ascend:
        ```bash
        source ${ASCEND_HOME_PATH}/bin/set_env.sh
        make ascend
        ```
4.  **Run the Verification Binaries**:
    *   Execute the read/write binaries from the respective build directories (`build/cuda/.../write`, `build/ascend/write`) to issue direct 4 KiB block operations bypassing the OS filesystem `[src/cuda/Makefile:31](), `[src/ascend/Makefile:21]()`.

Sources: `[Makefile:1-25](), `[src/cuda/Makefile:1-51](), `[src/ascend/Makefile:1-39](), `[target/Makefile:1-26]()`

---

# Page: Public API

# Public API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_IOLINK.md](API_IOLINK.md)
- [include/mflashkv/batch.hpp](include/mflashkv/batch.hpp)

</details>



The public API headers located in `include/mflashkv` provide the foundational data structures and host-facing functions required to drive direct NVMe block I/O from GPU and NPU device code. Host applications configure and submit operations through unifies batch descriptors (`mflashkv::IoBatch`), while specific accelerator backends (`mflashkv::cuda` and `mflashkv::ascend`) manage the underlying transport connections and stream integration [API_IOLINK.md:3-16]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared Batch Descriptors"]
        B["CUDA Initiator Host API"]
        C["Ascend Initiator Host API"]
    end
    subgraph "Code Entity Space"
        D["mflashkv::IoBatch"]
        E["mflashkv::cuda::submit_batches"]
        F["mflashkv::ascend::open_link"]
    end
    A --> D
    B --> E
    C --> F

    classDef default stroke:#000,fill:none;
```
Sources: [API_IOLINK.md:13-16](), [API_IOLINK.md:47-53]()

---

## 2.1. Shared Batch Descriptors and NVMe Definitions

The shared batch layer defines backend-agnostic structures used by both CUDA and Ascend host code to specify I/O requests. Each request transfers a single 4 KiB block (`mflashkv::kBlockBytes`) relative to a link's address space [API_IOLINK.md:3](), [include/mflashkv/batch.hpp:15-29](). 

An `mflashkv::IoBatch` bundles a device link handle (`IoLinkDevice*`), a request view (`RequestView`), and a device-side result array (`IoStatus*`) [include/mflashkv/batch.hpp:35-40](). Each `mflashkv::IoRequest` contains a block ID, a local memory address, and a local key (`lkey`) for NIC registration [include/mflashkv/batch.hpp:25-29](). Results are reported via `mflashkv::IoStatus`, which is 64-byte aligned to ensure individual entries occupy distinct cache lines on device cores [API_IOLINK.md:20](), [include/mflashkv/batch.hpp:19-24]().

For deep dives into alignment requirements, NVMe command/completion structures in `nvme.hpp`, and request state transitions, see [Shared Batch Descriptors and NVMe Definitions](#2.1).

Sources: [API_IOLINK.md:3](), [API_IOLINK.md:20](), [include/mflashkv/batch.hpp:15-40]()

---

## 2.2. CUDA Host API

The CUDA public header (`include/mflashkv/cuda.hpp`) provides host-side functions to establish connection contexts, register memory buffers, and launch submission/completion kernels within `cudaStream_t` execution flows [API_IOLINK.md:7-9](). 

Host code initializes an initiator context via `cuda::create_context`, prepares and activates transport links using `cuda::prepare_link` and `cuda::activate_link`, and registers GPU memory allocations with `cuda::register_buffer` to acquire necessary `lkey` credentials [API_IOLINK.md:41-43](). I/O operations are driven by pairing `mflashkv::cuda::submit_batches` and `mflashkv::cuda::finish_batches` on a native CUDA stream [API_IOLINK.md:48-52](). Developers can select between `Fused` and `Pipelined` read completion policies [API_IOLINK.md:57-60]().

```mermaid
graph TD
    subgraph "Host Control Flow"
        H1["cuda::create_context"] --> H2["cuda::prepare_link"]
        H2 --> H3["cuda::activate_link"]
        H3 --> H4["cuda::register_buffer"]
        H4 --> H5["mflashkv::cuda::submit_batches"]
        H5 --> H6["mflashkv::cuda::finish_batches"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: [API_IOLINK.md:41-52]()

For detailed specifications on CUDA context management, buffer registration rules, and ReadPolicy behaviors, see [CUDA Host API](#2.2).

Sources: [API_IOLINK.md:41-62]()

---

## 2.3. Ascend Host API

The Ascend public header (`include/mflashkv/ascend.hpp`) manages device links and stream integration for Huawei NPU environments using `aclrtStream` [API_IOLINK.md:7-9](). 

Ascend integration revolves around calculating storage requirements using `link_storage_bytes`, establishing connections via `open_link` and `close_link`, and executing asynchronous batch transfers directly on Ascend streams [API_IOLINK.md:8](). Unlike CUDA, Ascend UDMA requests utilize zero `lkey` values and coordinate directly with CPU URMA endpoints and HCCP fabrics [API_IOLINK.md:19]().

For detailed workflows regarding symmetric HBM allocations, ACL stream launching, and URMA endpoint wire formats, see [Ascend Host API](#2.3).

Sources: [API_IOLINK.md:7-9](), [API_IOLINK.md:19]()

---

## 2.4. Error Handling and Status Codes

MFlashKV communicates transport and device status through the `mflashkv::IoCode` enumeration stored inside `mflashkv::IoStatus` [include/mflashkv/batch.hpp:17-24](). Status codes include `Pending`, `Success`, `NvmeError`, `TransportError`, and `NotCompleted` [include/mflashkv/batch.hpp:17-24](). When an SSD reports a controller-level failure, `nvme_sct` and `nvme_sc` fields capture the exact NVMe status details [include/mflashkv/batch.hpp:21-22]().

Link-level faults isolate failures to specific queue pairs, halting further I/O on faulted links while preserving state on healthy links [API_IOLINK.md:68](). 

For full details on status code semantics, NVMe status mapping, fault isolation, and process-exit-required cleanup rules, see [Error Handling and Status Codes](#2.4).

Sources: [API_IOLINK.md:68](), [include/mflashkv/batch.hpp:17-24]()

---

# Page: Shared Batch Descriptors and NVMe Definitions

# Shared Batch Descriptors and NVMe Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_IOLINK.md](API_IOLINK.md)
- [include/mflashkv/batch.hpp](include/mflashkv/batch.hpp)
- [include/mflashkv/nvme.hpp](include/mflashkv/nvme.hpp)

</details>



## Purpose and Scope

This page documents the core shared structures and wire protocols defined in `include/mflashkv/batch.hpp` and `include/mflashkv/nvme.hpp`. These headers provide backend-agnostic data layouts (`IoBatch`, `IoRequest`, `IoStatus`, and `RequestView`) and portable NVMe command/completion specifications (`Command`, `Completion`) utilized by both the CUDA and Ascend initiator backends and the SSD target.

Sources: `API_IOLINK.md:1-17`, `include/mflashkv/batch.hpp:1-12`, `include/mflashkv/nvme.hpp:1-11`

---

## Shared Batch Data Structures

The backend-agnostic batch structures allow host and device code to construct I/O request queues identically regardless of whether the underlying hardware accelerator is a CUDA GPU or an Ascend NPU. 

### Core Structures

- `mflashkv::IoLinkDevice`: An opaque forward-declared handle representing the device-side state of an open link [include/mflashkv/batch.hpp:14-14]().
- `mflashkv::Operation`: An enumeration defining `Read` (0) and `Write` (1) operations [include/mflashkv/batch.hpp:16-16]().
- `mflashkv::IoRequest`: Represents a single 4 KiB block I/O request [include/mflashkv/batch.hpp:25-29](). It contains:
  - `block_id`: A 64-bit zero-based block number relative to the link's range [include/mflashkv/batch.hpp:26-26]().
  - `address`: An absolute local device address pointing to a 4 KiB page, qualified with `MFLASHKV_GM` to handle Ascend address spaces [include/mflashkv/batch.hpp:5-10](), [include/mflashkv/batch.hpp:27-27]().
  - `lkey`: A CUDA local memory registration key (unused by Ascend UDMA) [include/mflashkv/batch.hpp:28-28]().
- `mflashkv::RequestView`: Describes a contiguous block of requests on device [include/mflashkv/batch.hpp:30-34](). It packages pointers to `items`, a device scalar `count`, and a host-known `capacity` [include/mflashkv/batch.hpp:31-33]().
- `mflashkv::IoBatch`: Binds an `IoLinkDevice` handle to a `RequestView` and a results array [include/mflashkv/batch.hpp:35-40]().

```cpp
mflashkv::IoBatch batch{link.device, {d_items, d_count, capacity}, d_results};
```
Sources: `API_IOLINK.md:11-24`, `include/mflashkv/batch.hpp:12-45`

### Alignment and Memory Layout Rules

- **Block Size**: Each request transfers exactly one 4 KiB block (`kBlockBytes = 4096`) [API_IOLINK.md:3](), [include/mflashkv/batch.hpp:15-15]().
- **Result Alignment**: `IoStatus` objects are strictly aligned to 64 bytes (`alignof(IoStatus) == 64`) and occupy 64 bytes (`sizeof(IoStatus) == 64`) [include/mflashkv/batch.hpp:19-24](), [include/mflashkv/batch.hpp:42-42](). This guarantees that adjacent per-link results reside on separate AIV cache lines on Ascend hardware [API_IOLINK.md:20]().
- **Request Size**: `IoRequest` is precisely 24 bytes (`sizeof(IoRequest) == 24`) [include/mflashkv/batch.hpp:41-41]().
- **Trivial Copyability**: `IoBatch` and all underlying request/status components satisfy `std::is_trivially_copyable_v` to allow direct device memory copies and graph capture [include/mflashkv_target.ko](), [include/mflashkv/batch.hpp:43-43]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BatchDescriptor"] --> B["LinkHandle"]
        A --> C["RequestArray"]
        A --> D["ResultArray"]
    end
    subgraph "CodeEntitySpace"
        B --> E["mflashkv::IoLinkDevice"]
        C --> F["mflashkv::RequestView"]
        F --> G["mflashkv::IoRequest"]
        D --> H["mflashkv::IoStatus"]
        H --> I["alignas(64) IoCode code"]
    end
    A -.-> E
    C -.-> F
    D -.-> H
```
Sources: `API_IOLINK.md:11-24`, `include/mflashkv/batch.hpp:1-45`

---

## Execution Semantics and Status Codes

Each request in a batch yields an `IoStatus` entry mapped directly from command execution outcomes.

### Status Code Semantics (`IoCode`)

| `IoCode` | Meaning |
|---|---|
| `Pending` | The request has been submitted and awaits completion [API_IOLINK.md:29-29](). |
| `Success` | The request succeeded. Read data can be consumed once stream dependencies clear [API_IOLINK.md:30-30](). |
| `NvmeError` | The SSD returned an error. Refer to `nvme_sct` and `nvme_sc` for controller-specific status [API_IOLINK.md:31-31](). |
| `TransportError` | A transport failure, invalid CQE, timeout, or prior link fault occurred [API_IOLINK.md:32-32](). |
| `NotCompleted` | The request was never submitted or did not complete (e.g., wave rejected or skipped due to an earlier error) [API_IOLINK.md:33-33](). |

`IoStatus` encapsulates these states alongside NVMe status codes:
```cpp
struct alignas(64) IoStatus {
    IoCode code = IoCode::NotCompleted;
    uint8_t nvme_sct = 0;
    uint8_t nvme_sc = 0;
    uint16_t reserved = 0;
};
```
Sources: `API_IOLINK.md:25-36`, `include/mflashkv/batch.hpp:17-24`

---

## NVMe Command and Completion Structures

Low-level wire communication with the target NVMe controller is defined in `include/mflashkv/nvme.hpp` [include/mflashkv/nvme.hpp:1-10](). The implementation assumes a little-endian host architecture [include/mflashkv/nvme.hpp:5-7]().

### Wire Structures

- `Command`: A 64-byte aligned structure representing an NVMe submission queue entry (SQE) [include/mflashkv/nvme.hpp:12-28](). Critical offsets include `prp1` at offset 24, `slba` at 40, `nlb` at 48, and `control` at 50 [include/mflashkv/nvme.hpp:84-85]().
- `Completion`: A 16-byte aligned structure representing an NVMe completion queue entry (CQE) [include/mflashkv/nvme.hpp:29-36](). Key offsets include `sq_head` at 8 and `status` at 14 [include/mflashkv/nvme.hpp:86-86]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["NVMeCommandQueueEntry"] --> K["SubmissionLayout"]
        L["NVMeCompletionQueueEntry"] --> M["CompletionLayout"]
    end
    subgraph "CodeEntitySpace"
        K --> N["mflashkv::nvme::Command"]
        N --> O["prp1"]
        N --> P["slba"]
        M --> Q["mflashkv::nvme::Completion"]
        Q --> R["sq_head"]
        Q --> S["status"]
    end
    J -.-> N
    L -.-> Q
```
Sources: `include/mflashkv/nvme.hpp:1-36`, `include/mflashkv/nvme.hpp:83-88`

### Protocol Helper Functions

The namespace `mflashkv::nvme` provides inline constexpr constants and host/device helper routines for ring management and command population [include/mflashkv/nvme.hpp:9-89]().

- `kWrite` (`0x01`) and `kRead` (`0x02`): Operation opcodes [include/mflashkv/nvme.hpp:37-38]().
- `kForceUnitAccess` (`1u << 14`): NVMe control flag applied to write operations [include/mflashkv/nvme.hpp:39-39]().
- `advance_cid(uint16_t cid, uint32_t count)`: Computes wrapped Command ID increments within the valid range `[0, 65534]` [include/mflashkv/nvme.hpp:40-52]().
- `cid_slot(uint16_t cid, uint16_t base)`: Maps a command ID to its relative slot index [include/mflashkv/nvme.hpp:53-56]().
- `wave_size(uint32_t remaining, uint32_t depth)`: Calculates the batch issuance window size for wave scheduling [include/mflashkv/nvme.hpp:57-60]().
- `ring_advance(uint32_t position, uint32_t count, uint32_t depth)`: Computes circular queue head/tail advances [include/mflashkv/nvme.hpp:61-64]().
- `fill_rw(...)`: Populates a target `Command` structure for read or write actions, setting opcodes, namespaces, PRP pointers, starting LBA (`slba`), number of logical blocks (`nlb`), and control flags [include/mflashkv/nvme.hpp:66-81]().

Sources: `include/mflashkv/nvme.hpp:37-89`

---

# Page: CUDA Host API

# CUDA Host API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_IOLINK.md](API_IOLINK.md)
- [include/mflashkv/cuda.hpp](include/mflashkv/cuda.hpp)
- [include/mflashkv/cuda_link.hpp](include/mflashkv/cuda_link.hpp)

</details>



The CUDA Host API exposes host-side functions and data structures in `mflashkv::cuda` to configure contexts, register GPU memory regions, provision links, and enqueue direct NVMe block I/O operations over GPUDirect RDMA. Host interactions utilize standard CUDA streams and custom batch descriptors to drive device-side execution.

## Context Creation and Management

The CUDA initiator backend roots its resources in an `IoContext` managed by `mflashkv::cuda::create_context` [include/mflashkv/cuda.hpp:52](). The context owns protection domains, queue pairs, and associated memory allocations. Host operations on a single context must be serialized by the caller [include/mflashkv/cuda.hpp:51]().

Configuration is passed via `ContextOptions` [include/mflashkv/cuda.hpp:16-25](), which specifies the target GPU index, HCAs, GID index, timeout, and RDMA parameters:

```cpp
struct ContextOptions {
    int gpu = 0;
    const char* hca = nullptr;
    int gid_index = -1;
    uint64_t timeout_ns = 5000000000ULL;
    uint32_t rd_atomic = 16;
    uint32_t port = 1;
    uint32_t path_mtu = 0;
    uint32_t traffic_class = 0;
};
``` [include/mflashkv/cuda.hpp:16-25]()

Context teardown is handled by `close_context`, which isolates every NIC queue pair and releases resources [include/mflashkv/cuda.hpp:63-67](). If an unrecoverable failure occurs, it returns `kProcessExitRequired` (`-EOWNERDEAD`) [include/mflashkv/cuda.hpp:66]().

```mermaid
graph TD
    A["UserHostCode"] -->|"Calls"| B["mflashkv::cuda::create_context"]
    B -->|"Allocates"| C["IoContext"]
    C -->|"Owns"| D["ProtectionDomain"]
    C -->|"Owns"| E["RdmaQueuePool"]
    A -->|"Calls"| F["mflashkv::cuda::close_context"]
    F -->|"Isolates QPs & Releases"| C
```
*Figure 1: Context Lifecycle Management Flow*

Sources: [include/mflashkv/cuda.hpp:16-75](), [API_IOLINK.md:41-44]()

## Buffer Registration

Payload memory used for read and write blocks must be registered with the network interface card (NIC) to enable GPUDirect RDMA. The host allocates GPU memory and registers it using `mflashkv::cuda::register_buffer` [include/mflashkv/cuda.hpp:55]().

The registration maps host-owned GPU allocations into the context's protection domain, returning a `BufferView` struct containing the local key (`lkey`) required by individual `IoRequest` descriptors [API_IOLINK.md:19](), [API_IOLINK.md:43]().

```cpp
struct BufferView {
    uint8_t* address = nullptr;
    uint64_t bytes = 0;
    uint32_t lkey = 0;
};
``` [include/mflashkv/cuda.hpp:34-38]()

An `IoBuffer` tracks the underlying resources and association with the `IoContext` [include/mflashkv/cuda.hpp:42-49](). Cleanup is performed via `unregister_buffer`, which must be called after retiring graph references and completing all associated DMAs [include/mflashkv/cuda.hpp:54-56]().

Sources: [include/mflashkv/cuda.hpp:32-56](), [API_IOLINK.md:43]()

## Link Preparation and Activation

An `IoLink` bridges the CUDA host application to a remote NVMe namespace and its dedicated network queue pair [API_IOLINK.md:42](). Establishing a link follows a multi-step sequence:

1. **Preparation**: Call `prepare_link` with `LinkOptions` to establish local queue structures and retrieve the `local_peer` endpoint descriptor [include/mflashkv/cuda.hpp:57](), [include/mflashkv/cuda_link.hpp:130-140]().
2. **Exchange**: Exchange the local peer descriptor out-of-band with the SSD target host [API_IOLINK.md:42]().
3. **Activation**: Call `activate_link` once the target acknowledges connection establishment [include/mflashkv/cuda.hpp:58-59](), [API_IOLINK.md:42]().

```cpp
struct LinkOptions {
    uint32_t ssd_id = 0;
    mflashkv_endpoint endpoint{};
    uint64_t first_block = 0, block_count = 0;
};
``` [include/mflashkv/cuda.hpp:26-30]()

Link status and statistics are tracked in `DeviceLink`, which embeds `LinkStatistics` and `LinkStateDevice` structures [include/mflashkv/cuda_link.hpp:104-110]().

```mermaid
graph TD
    A["LinkOptions"] -->|"Passed to"| B["mflashkv::cuda::prepare_link"]
    B -->|"Populates"| C["IoLink"]
    C -->|"Generates"| D["mflashkv_endpoint local_peer"]
    D -->|"Out-of-band Exchange"| E["SSDTargetHost"]
    E -->|"Target Acknowledgment"| F["mflashkv::cuda::activate_link"]
    F -->|"Ready State"| G["DeviceLink active"]
```
*Diagram 2: Link Preparation and Activation Flow*

Sources: [include/mflashkv/cuda.hpp:26-61](), [include/mflashkv/cuda_link.hpp:36-110](), [API_IOLINK.md:42]()

## Batch Submission and Completion

Execution is driven by enqueuing batch descriptors onto a native `cudaStream_t` using `submit_batches` and `finish_batches` [include/mflashkv/cuda.hpp:71-74](). 

Each `IoBatch` references an open link's device structure, a request view array (`d_items`), request counts (`d_count`), and a results array (`d_results`) [API_IOLINK.md:13-17]().

```cpp
[[nodiscard]] int submit_batches(const IoBatch* d_batches, uint32_t num_batches, cudaStream_t stream,
                                 Operation op);
[[nodiscard]] int finish_batches(const IoBatch* d_batches, uint32_t num_batches, cudaStream_t stream,
                                 ReadPolicy policy = ReadPolicy::Fused);
``` [include/mflashkv/cuda.hpp:71-74]()

### Read Policies

`finish_batches` accepts a `ReadPolicy` parameter governing how payload reads and completion queues are synchronized [include/mflashkv/cuda.hpp:10](), [include/mflashkv/cuda.hpp:74]() :

* **`ReadPolicy::Fused` (Default)**: Posts completion queue polling and payload reads in a single NIC submission, optimizing latency [API_IOLINK.md:59]().
* **`ReadPolicy::Pipelined`**: Reads the completion queue first, then fetches data pages for successful NVMe commands in discrete windows [API_IOLINK.md:60]().

Sources: [include/mflashkv/cuda.hpp:8-11](), [include/mflashkv/cuda.hpp:71-74](), [API_IOLINK.md:48-62]()

---

# Page: Ascend Host API

# Ascend Host API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_IOLINK.md](API_IOLINK.md)
- [include/mflashkv/ascend.hpp](include/mflashkv/ascend.hpp)
- [include/mflashkv/urma_uapi.h](include/mflashkv/urma_uapi.h)

</details>



The purpose of this page is to document the Ascend host API for MFlashKV, covering link storage requirements, link lifecycle management (`open_link` and `close_link`), asynchronous execution on `aclrtStream` (`submit_batches` and `finish_batches`), and the URMA endpoint wire format used to communicate with the Ascend/URMA backend target.

## Scope and Overview

The Ascend host API enables NPU-initiated direct block I/O operations targeting NVMe storage over URMA (Unified Remote Memory Access) and HCCP (High-Performance Communication Protocol). Host code drives operations using standard Ascend runtime streams (`aclrtStream`) while execution happens via AIV (AI Vector) kernels.

| Aspect | Ascend API Details |
|---|---|
| Public Header | [include/mflashkv/ascend.hpp](include/mflashkv/ascend.hpp)() |
| Wire Format & Regions | [include/mflashkv/urma_uapi.h](include/mflashkv/urma_uapi.h)() |
| Read/Write Examples | [examples/ascend/read.cc](examples/ascend/read.cc)(), [examples/ascend/write.cc](examples/ascend/write.cc)(), [examples/ascend/block_io.hpp](examples/ascend/block_io.hpp)() |

---

## 1. Link Lifecycle and Storage (`link_storage_bytes`, `open_link`, `close_link`)

The Ascend backend requires symmetric High Bandwidth Memory (HBM) allocated via ACLSHMEM [include/mflashkv/ascend.hpp:28-30](). 

- **`link_storage_bytes()`**: Returns the number of bytes of 64-byte aligned symmetric HBM required by each link [include/mflashkv/ascend.hpp:32](). This storage must be provided to `open_link` and retained until `close_link` succeeds [include/mflashkv/ascend.hpp:29-30]().
- **`open_link()`**: Initializes the link using `LinkOptions`, an `mflashkv_urma_endpoint` descriptor from the target, symmetric link storage, and outputs an initialized `IoLink` [include/mflashkv/ascend.hpp:33-34]().
- **`close_link()`**: Cleans up device work and URMA resources [include/mflashkv/ascend.hpp:35-41](). If it returns `-EIO`, CPU URMA resources are retained for a retry [include/mflashkv/ascend.hpp:36-37](). If it or `open_link` returns `kProcessExitRequired` (`-EOWNERDEAD`), HCCP teardown failed and symmetric HBM must be kept alive until process exit [include/mflashkv/ascend.hpp:38-40]().

```
+-------------------------------------------------------+
|                 Ascend Link Lifecycle                 |
+-------------------------------------------------------+
| link_storage_bytes() -> size                          |
| open_link(Opts, Endpoint, SymStorage, &IoLink)        |
| submit_batches / finish_batches on aclrtStream        |
| close_link(&IoLink)                                   |
+-------------------------------------------------------+
```

Sources: [API_IOLINK.md](API_IOLINK.md:1-41)(), [include/mflashkv/ascend.hpp:11-41]()

---

## 2. Asynchronous Stream Execution (`submit_batches` and `finish_batches`)

I/O operations are driven by submitting batches and finishing them on a designated `aclrtStream` [include/mflashkv/ascend.hpp:43-48](). 

- **`submit_batches()`**: Enqueues the submission kernel on the `aclrtStream` for the specified number of batches and operation type (`Operation::Read` or `Operation::Write`) [include/mflashkv/ascend.hpp:45-46]().
- **`finish_batches()`**: Enqueues the completion wave kernel on the same `aclrtStream` [include/mflashkv/ascend.hpp:47-48]().

```
+-----------------------------------------------------------------+
|              Ascend Stream Execution Control Flow               |
+-----------------------------------------------------------------+
| Host Code                                                       |
|   |-> mflashkv::ascend::submit_batches(batches, n, stream, op)  |
|   |-> mflashkv::ascend::finish_batches(batches, n, stream)      |
|                                                                 |
| aclrtStream Execution                                           |
|   |-> Submit AIV Kernel (Publishes NVMe commands)               |
|   |-> Finish AIV Kernel (Polls CQ & copies payload via UDMA)    |
+-----------------------------------------------------------------+
```

Sources: [API_IOLINK.md](API_IOLINK.md:11-36)(), [include/mflashkv/ascend.hpp:43-48]()

---

## 3. URMA Endpoint Wire Format

Communication between the Ascend initiator and the target relies on `mflashkv_urma_endpoint` defined in [include/mflashkv/urma_uapi.h:20-26](). It aggregates NVMe geometry with an array of URMA memory regions covering submission/completion queues, doorbells, and data chunks [include/mflashkv/urma_uapi.h:6-10, 20-26]().

| Region Enum ID (`mflashkv_urma_region_id`) | Description |
|---|---|
| `MFLASHKV_URMA_SQ` | Submission Queue region |
| `MFLASHKV_URMA_CQ` | Completion Queue region |
| `MFLASHKV_URMA_SQDB` | Submission Queue Doorbell |
| `MFLASHKV_URMA_CQDB` | Completion Queue Doorbell |
| `MFLASHKV_URMA_DATA` to `... + MFLASHKV_URMA_DATA_CHUNKS` | Data chunk regions for direct 4 KiB transfers |

```
+-------------------------------------------------------------------+
|                     mflashkv_urma_endpoint                        |
+-------------------------------------------------------------------+
| abi (uint32_t)                                                    |
| data_chunks (uint32_t)                                            |
| nvme (struct mflashkv_endpoint)                                   |
| regions[MFLASHKV_URMA_REGIONS]                                    |
|   +-- eid[16], va, len, attr, token_id, token, addr, bytes        |
+-------------------------------------------------------------------+
```

Sources: [include/mflashkv/urma_uapi.h:4-30]()

---

# Page: Error Handling and Status Codes

# Error Handling and Status Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_IOLINK.md](API_IOLINK.md)
- [src/ascend/queue_protocol.hpp](src/ascend/queue_protocol.hpp)

</details>



## Purpose and Scope

This page documents the error handling architecture, status code semantics, NVMe status mapping (`sct`/`sc`), link fault isolation, and resource cleanup rules for MFlashKV. Because MFlashKV bypasses the OS filesystem and drives NVMe block I/O directly over RDMA/UDMA fabrics, error management must operate deterministically at the device and queue layer without OS intervention.

Sources: [API_IOLINK.md:1-4](), [src/ascend/queue_protocol.hpp:1-18]()

---

## Status Code Semantics

Each `mflashkv::IoRequest` processed by a link maps to a corresponding `mflashkv::IoStatus` entry. The public and device-side protocols define five distinct result states:

| `IoStatus.code` | Semantic Meaning |
|---|---|
| `Pending` | The request has been published to the submission queue and awaits completion [API_IOLINK.md:29](). |
| `Success` | The request completed successfully. For reads, data can be safely consumed once stream dependencies synchronize [API_IOLINK.md:30](). |
| `NvmeError` | The NVMe controller encountered an error. The exact cause is captured via `nvme_sct` and `nvme_sc` [API_IOLINK.md:31](). |
| `TransportError` | A transport-level failure, invalid completion queue entry (CQE), doorbell ring failure, or timeout occurred, causing the link to fault [API_IOLINK.md:32](). |
| `NotCompleted` | The request was never submitted or did not complete. This covers waves rejected due to invalid block ranges, queue capacity exhaustion, or waves skipped following an earlier error [API_IOLINK.md:33](). |

Sources: [API_IOLINK.md:25-36]()

---

## NVMe Status Extraction (`nvme_sct` and `nvme_sc`)

When an NVMe command fails on the target device, the completion queue entry (CQE) reports a raw status field. Device-side protocol libraries extract the Status Command Type (`sct`) and Status Code (`sc`) using bitwise operations.

In `mflashkv::ascend::protocol::set_status`, the raw 16-bit status from the CQE is parsed as follows:
- `nvme_sct`: Bits [11:9] masked to 3 bits (`(raw >> 9) & 7`) [src/ascend/queue_protocol.hpp:13-18]().
- `nvme_sc`: Bits [8:1] shifted right by 1 (`uint8_t(raw >> 1)`) [src/ascend/queue_protocol.hpp:13-18]().

```mermaid
graph TD
  A["CQE Raw Status"] --> B["set_status"]
  B --> C["Result code = NvmeError"]
  B --> D["nvme_sct = (raw >> 9) & 7"]
  B --> E["nvme_sc = uint8_t(raw >> 1)"]
```
Sources: [src/ascend/queue_protocol.hpp:13-18]()

---

## Link Fault Isolation

MFlashKV enforces strict link fault isolation. A failure on a specific `IoLink` does not corrupt state on other active links or terminate unrelated host streams.

When a transport timeout, invalid CQE sequence, or doorbell ring failure occurs:
1. The device or host routine sets the link fault flag (`l->fault = 1` or `link.device->state.fault`) [API_IOLINK.md:68](), [src/ascend/queue_protocol.hpp:41,53,120]().
2. The link ceases further submission waves [API_IOLINK.md:68]().
3. Uncompleted requests remaining in the active batch are explicitly marked with `Result::TransportError` [src/ascend/queue_protocol.hpp:120-124]().
4. Results from earlier completed waves and from completely independent links remain intact and accessible [API_IOLINK.md:35]().

```mermaid
graph TD
  A["retire / publish"] -->|Transport Failure| B["l->fault = 1"]
  B --> C["retire loop aborts"]
  C --> D["Set Pending requests to Result::TransportError"]
  D --> E["Preserve completed wave results"]
```
Sources: [API_IOLINK.md:68](), [src/ascend/queue_protocol.hpp:65-127]()

---

## Cleanup, Process-Exit, and Owner-Dead Rules

Because direct hardware queues and memory registrations are bound to host processes and GPU/NPU contexts, unrecoverable link faults require deterministic teardown:

- **Asynchronous Faults**: If an ordinary enqueue fails midway, an asynchronous device error occurs, or a link faults, the caller must immediately stop issuing new work to that link [API_IOLINK.md:70]().
- **Resource Retention**: All referenced memory allocations and NIC registrations must remain alive until the execution stream synchronizes and the link context is fully closed [API_IOLINK.md:70]().
- **Context Teardown**: Callers must invoke context cleanup routines (`close_context`) to isolate queue pairs, release hardware protection domains, and deallocate remote endpoints safely [API_IOLINK.md:70]().
- **Process Exit**: If fatal hardware isolation states or ownership faults occur (comparable to `-EOWNERDEAD` semantics in robust mutexes), the affected process must exit or clean up all associated queue pairs to prevent kernel-level lockups on the NVMe controller or HCAs.

Sources: [API_IOLINK.md:66-70]()

---

# Page: CUDA Initiator Backend

# CUDA Initiator Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cuda/batch_kernels.cu](src/cuda/batch_kernels.cu)
- [src/cuda/host.cc](src/cuda/host.cc)

</details>



The `src/cuda` directory implements the CUDA and DOCA GPUNetIO / RoCEv2 initiator backend for MFlashKV. Its core responsibility is bridging host-side connection setup, InfiniBand/DOCA verb queue pair (QP) management, and GPU buffer registration with device-side CUDA kernels that directly issue and finalize NVMe block I/O operations over RDMA, completely bypassing the OS kernel and host CPU during the data path.

For host connection lifecycle details, see [CUDA Host Setup and Connection](#3.1). For device-side warp coordination and queue execution details, see [CUDA Device Kernels and RDMA Queues](#3.2).

```mermaid
title "CUDA Initiator Backend Architecture"
graph TD
    HostCode["Host Application Code"] -->|Calls| HostAPI["mflashkv::cuda::submit_batches\n[src/cuda/batch_kernels.cu:68-75]()"]
    HostAPI -->|Launches| KernelIssue["issue<<<n, 32>>>\n[src/cuda/batch_kernels.cu:7-22]()"]
    KernelIssue -->|Submits Waves| DeviceLink["DeviceLink Structure\n[src/cuda/batch_kernels.cu:10]()"]
    HostCode -->|Calls| HostFinish["mflashkv::cuda::finish_batches\n[src/cuda/batch_kernels.cu:77-93]()"]
    HostFinish -->|Launches| KernelFinish["finish<Pipelined><<<n, 32>>>\n[src/cuda/batch_kernels.cu:24-57]()"]
    HostContext["IoContext and LinkResources\n[src/cuda/host.cc:1-64]()"] -->|Manages QPs| DeviceLink
```
Sources: [src/cuda/batch_kernels.cu:7-93](), [src/cuda/host.cc:1-64]()

---

## 3.1. CUDA Host Setup and Connection

The host-side infrastructure coordinates context creation, QP preparation, InfiniBand verb operations, and GPU host-register memory mapping (`host.cc` and `host_internal.hpp`). It handles robust failure domains, tracking whether hardware errors require process termination (`kProcessExitRequired`) or permit safe context teardown [src/cuda/host.cc:65-94](). Link resources are cleanly isolated upon transport failures by modifying QP states to error (`DOCA_VERBS_QP_STATE_ERR`) via DOCA verbs bridges [src/cuda/host.cc:25-36]().

Buffers are registered using `cudaHostRegister` with support for mapped IO memory flags, establishing direct device pointers (`cudaHostGetDevicePointer`) so that device-side kernels can directly target application buffers without intermediate staging [src/cuda/host.cc:147-178]().

For deep technical details on QP attributes, endpoint file exchange, buffer registration, and teardown flows, see [CUDA Host Setup and Connection](#3.1).

```mermaid
title "Host Connection and Resource Management Flow"
graph LR
    ContextCreate["IoContext Creation\n[src/cuda/host.cc:55-64]()"] --> QPIsolate["isolate_qp\n[src/cuda/host.cc:25-36]()"]
    QPIsolate --> CUDAErrorCheck["cuda_failure\n[src/cuda/host.cc:65-94]()"]
    CUDAErrorCheck --> BufferReg["map_gpu / cudaHostRegister\n[src/cuda/host.cc:147-178]()"]
```
Sources: [src/cuda/host.cc:25-178]()

---

## 3.2. CUDA Device Kernels and RDMA Queues

Device-side execution is driven by warp-centric CUDA kernels (`batch_kernels.cu`, `batch.cuh`, `rdma.cuh`, `rdma_queue.hpp`) that manage submission waves and completion polling (`finish_batches`) [src/cuda/batch_kernels.cu:24-93](). The `issue` kernel calculates wave sizing against remote NVMe queue depths and triggers batch request posting [src/cuda/batch_kernels.cu:7-22]().

The `finish` kernel template supports both `Fused` and `Pipelined` `ReadPolicy` modes [src/cuda/batch_kernels.cu:24-28](). It tracks seen completions using shared memory bitmaps (`__shared__ uint32_t seen[...]`) and handles transport errors by propagating `IoCode::TransportError` codes across request result arrays [src/cuda/batch_kernels.cu:25-46]().

For details on warp-driven WQE posting, completion queue (CQ) polling, doorbell rings, and fused vs. pipelined pipeline architectures, see [CUDA Device Kernels and RDMA Queues](#3.2).

```mermaid
title "Batch Kernel Execution Code Mapping"
graph TD
    SubmitEntry["submit_batches\n[src/cuda/batch_kernels.cu:68-75]()"] --> IssueKernel["issue\n[src/cuda/batch_kernels.cu:7-22]()"]
    FinishEntry["finish_batches\n[src/cuda/batch_kernels.cu:77-93]()"] --> FinishKernel["finish<Pipelined>\n[src/cuda/batch_kernels.cu:24-57]()"]
    FinishKernel --> FinishWave["detail::finish_wave\n[src/cuda/batch_kernels.cu:37]()"]
```
Sources: [src/cuda/batch_kernels.cu:7-93]()

---

# Page: CUDA Host Setup and Connection

# CUDA Host Setup and Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mflashkv/target_uapi.h](include/mflashkv/target_uapi.h)
- [src/cuda/host.cc](src/cuda/host.cc)
- [src/cuda/host_internal.hpp](src/cuda/host_internal.hpp)

</details>



This page details the implementation of the CUDA host-side runtime in MFlashKV, focusing on context creation, Queue Pair (QP) preparation, endpoint file exchange, GPU buffer registration, and robust resource teardown. The primary implementation resides in `src/cuda/host.cc` and `src/cuda/host_internal.hpp`.

---

## 1. Context Creation and DOCA Verbs Initialization

The host runtime initializes through `IoContext`, which encapsulates the CUDA device selection, NVIDIA DOCA verbs context, protection domains, and active resource ledgers.

```
IoContext Initialization & Verbs Binding
----------------------------------------
[IoContext] --> "options" [ContextOptions]
[IoContext] --> "verbs" [doca_verbs_context]
[IoContext] --> "verbs_pd" [doca_verbs_pd]
[IoContext] --> "nic" [ibv_context]
```
Sources: `src/cuda/host_internal.hpp:41-56`

The `IoContext` struct stores configuration parameters such as the target HCA device name, out-of-order read preferences (`ooo_reads`), closure status flags, and tracking collections for memory mappings (`mappings`), link resources (`links`), and buffer allocations (`buffers`).

- **Context Options**: Specifies target GPU ID and HCA device identifiers.
- **Verbs Context**: Managed via DOCA Verbs (`doca_verbs_context` and `doca_verbs_pd`), providing low-level access to the RoCEv2 / InfiniBand adapter.
- **Error States**: Tracks `closing` and `process_exit_required` flags to handle fatal CUDA errors (e.g., `cudaErrorIllegalAddress`, `cudaErrorHardwareStackError`) by isolating active QPs and enforcing process termination where hardware context is corrupted [src/cuda/host.cc:65-94]().

---

## 2. Link Preparation and Queue Pair (QP) Setup

Links represent individual NVMe queue connections between the initiator host and the SSD target. A link resource (`LinkResources`) tracks lifecycle states, memory allocations, GPU storage backing, and associated DOCA verbs QPs and Completion Queues (CQs).

```
Link Resource Architecture & Mapping
------------------------------------
[LinkResources] --> "qp" [doca_verbs_qp]
[LinkResources] --> "cq" [doca_verbs_cq]
[LinkResources] --> "storage" [GpuAllocation]
[LinkResources] --> "mappings" [std::vector<uintptr_t>]
```
Sources: `src/cuda/host_internal.hpp:22-34`, `src/cuda/host.cc:147-178`

### GPU Memory Mapping and Mmio
Host-side virtual memory regions (including doorbell pages and queue buffers) are registered into CUDA space using `cudaHostRegister` with `cudaHostRegisterMapped` and `cudaHostRegisterIoMemory` flags [src/cuda/host.cc:158-160](). 
- `map_gpu()` checks alignment, tracks page references, and retrieves corresponding device pointers via `cudaHostGetDevicePointer()` [src/cuda/host.cc:147-178]().
- `VerbsAttribute` pattern ensures safe RAII cleanup of temporary DOCA attribute structures during QP state transitions (such as setting state to `DOCA_VERBS_QP_STATE_ERR` during isolation) [src/cuda/host.cc:15-37]().

---

## 3. Endpoint File Exchange and Connection Establishment

Connection setup relies on exchanging endpoint serialization files generated by the target control plane (`target_ctl`) and the kernel module (`mflashkv_target.ko`).

| Field / Structure | Type | Description |
| :--- | :--- | :--- |
| `mflashkv_endpoint` | struct | Carries ABI version, QPN, GID, queue/data region metadata, and SSD DMA addresses [include/mflashkv/target_uapi.h:29-38]() |
| `sq`, `cq`, `data` | `mflashkv_region` | Base address, rkey, and byte size for Submission Queues, Completion Queues, and data buffers [include/mflashkv/target_uapi.h:27-32]() |
| `data_dma` | `__u64[]` | Direct SSD DMA addresses for each queue slot up to `MFLASHKV_DEPTH` [include/mflashkv/target_uapi.h:34]() |

The host runtime parses these endpoint descriptions to configure remote QP parameters, establish transport connections, and map remote data buffers for GPUDirect RDMA operations.

```
Endpoint Exchange & Connection Data Flow
-----------------------------------------
[target_ctl] -- "Writes Endpoint File" --> [Host Filesystem]
[Host Filesystem] -- "Parses mflashkv_endpoint" --> [src/cuda/host.cc]
[src/cuda/host.cc] -- "Modifies QP State" --> [doca_verbs_qp]
```
Sources: `include/mflashkv/target_uapi.h:29-38`, `src/cuda/host.cc:25-37`

---

## 4. Buffer Registration

Initiator GPU buffers used for zero-copy block I/O must be registered with the InfiniBand/RoCE adapter to generate memory regions (`ibv_mr`) capable of RDMA reads and writes.

- **Buffer Resources**: Tracked via `BufferResources` containing the underlying `ibv_mr` handle [src/cuda/host_internal.hpp:35-37]().
- **Registration & Deregistration**: `release_buffer()` unregisters memory regions using `ibv_dereg_mr()` while leaving borrowed GPU memory allocations intact [src/cuda/host.cc:46-54]().
- **Range Checking**: `check_gpu_range()` verifies that target pointers fall within valid CUDA device memory ranges belonging to the active device context (`c->options.gpu`) prior to registration [src/cuda/host.cc:113-132]().

---

## 5. Teardown, Error Isolation, and Cleanup

When an `IoContext` or link encounters a fatal failure or closes, MFlashKV executes a strict teardown sequence to isolate faulty hardware and reclaim host/device resources without crashing uncorrupted processes.

```
Error Isolation & Teardown Control Flow
----------------------------------------
[IoContext] -- "cuda_failure" --> [isolate_context]
[isolate_context] --> [isolate_qp]
[isolate_qp] -- "DOCA_VERBS_QP_STATE_ERR" --> [doca_verbs_qp]
```
Sources: `src/cuda/host.cc:25-64`, `src/cuda/host.cc:65-94`

- **QP Isolation**: `isolate_qp()` forces individual DOCA verbs QPs into the error state (`DOCA_VERBS_QP_STATE_ERR`) via attribute modification to abort inflight transport transactions safely [src/cuda/host.cc:25-37]().
- **Process Exit Check**: If CUDA encounters unrecoverable errors (such as `cudaErrorIllegalAddress` or `cudaErrorECCUncorrectable`), `cuda_failure()` flags `process_exit_required = true` and returns `kProcessExitRequired` to prompt process termination [src/cuda/host.cc:73-94]().
- **Resource Deallocation**: `release_link()` and `free_gpu()` clean up memory mappings, GPU backing storage, and transport handles in reverse order of creation [src/cuda/host.cc:105-112]().

Sources: `src/cuda/host.cc:1-180`, `src/cuda/host_internal.hpp:1-58`, `include/mflashkv/target_uapi.h:1-56`

---

# Page: CUDA Device Kernels and RDMA Queues

# CUDA Device Kernels and RDMA Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cuda/batch.cuh](src/cuda/batch.cuh)
- [src/cuda/batch_kernels.cu](src/cuda/batch_kernels.cu)
- [src/cuda/rdma.cuh](src/cuda/rdma.cuh)
- [src/cuda/rdma_queue.hpp](src/cuda/rdma_queue.hpp)

</details>



This page documents the implementation of the CUDA device-side initiator backend, specifically focusing on warp-driven Work Queue Element (WQE) posting, Completion Queue (CQ) polling, doorbell management, and the execution of fused versus pipelined read and write batches utilizing NVIDIA DOCA GPUNetIO primitives.

---

## 1. Warp-Driven RDMA Transport Abstraction (`rdma.cuh`, `rdma_queue.hpp`)

The MFlashKV CUDA backend relies on a cooperative warp-driven model where each Cooperative Thread Array (CTA) dedicates a warp (32 threads) to manage a single `DeviceLink` [src/cuda/rdma.cuh:9-13](). 

### Thread Organization and Synchronization
Thread lanes within the warp are abstracted via the `Lanes` struct [src/cuda/rdma.cuh:10-13](). The warp leader (`rank == 0`) handles queue head/tail updates, NVMe doorbells, and NIC operations, while the entire warp participates in parallel SGL preparation and CQ consumption.
- `group()`: Captures the active lane ID and configures warp size (up to 32 threads) [src/cuda/rdma.cuh:14-19]().
- `sync()`: Issues `__syncwarp()` to coordinate memory visibility [src/cuda/rdma.cuh:20-22]().
- `bcast()`: Performs warp shuffles (`__shfl_sync`) combined with memory barriers to broadcast leader values across all lanes [src/cuda/rdma.cuh:23-33]().

### Queue Sizing and Structure
The RNIC SQ and CQ entry counts per link are bounded by `kRnicRing` [src/cuda/rdma_queue.hpp:7-11](). `RdmaQueue` embeds the DOCA GPUNetIO queue pair object (`doca_gpu_dev_verbs_qp`) alongside an ordering scratchpad used to linearize doorbell rings [src/cuda/rdma_queue.hpp:15-19]().

```mermaid
graph TD
    sub5["Natural-to-Code: Warp Execution & WQE Posting"]
    sub5_A["group()" -->|Returns| sub5_B["Lanes Struct"]]
    sub5_B -->|Warp Leader rank 0| sub5_C["prepare() / prepare_sgl()"]
    sub5_C -->|Queue Submission| sub5_D["submit_wqes()"]
    sub5_D -->|NIC Hardware Doorbell| sub5_E["doca_gpu_dev_verbs_qp"]

    Sources: src/cuda/rdma.cuh:10-89, src/cuda/rdma_queue.hpp:15-19
```
*Sources: `src/cuda/rdma.cuh:10-89`, `src/cuda/rdma_queue.hpp:15-19`*

---

## 2. Batch Submission Logic (`batch.cuh`, `batch_kernels.cu`)

Batch submission is driven by the `issue` kernel which processes batches concurrently across CTA blocks [src/cuda/batch_kernels.cu:7-22](). 

### Wave Calculation and Validation
`submit_wave()` validates request bounds against remote block counts, checks transport faults, and calculates WQE resource requirements [src/cuda/batch.cuh:30-80](). If write requests are contiguous, `submit_wave()` optimizes the RDMA SGL into a single direct remote memory write [src/cuda/batch.cuh:37-52](). Otherwise, it invokes `scatter_pages()` to format multi-segment scatter-gather lists [src/cuda/batch.cuh:53-54]().

- **NVMe Command Staging**: NVMe read/write commands are populated into `local.storage->nvme_sq_staging` [src/cuda/batch.cuh:57-63]().
- **Doorbell Ringing**: The SQ tail is advanced, the NVMe SQ doorbell value is updated [src/cuda/batch.cuh:64-67](), and `publish_nvme_sq()` pushes the work to the controller [src/cuda/batch.cuh:68-70]().

```mermaid
graph TD
    sub6["Natural-to-Code: Batch Submission Pipeline"]
    sub6_A["submit_batches()" -->|Launches| sub6_B["issue Kernel"]]
    sub6_B -->|Evaluates| sub6_C["submit_wave()"]
    sub6_C -->|Contiguous Check| sub6_D["enqueue() / scatter_pages()"]
    sub6_D -->|Staging & Ringing| sub6_E["publish_nvme_sq()"]

    Sources: src/cuda/batch_kernels.cu:68-75, src/cuda/batch.cuh:30-80
```
*Sources: `src/cuda/batch_kernels.cu:68-75`, `src/cuda/batch.cuh:30-80`*

---

## 3. Completion Polling and Read Policies (`batch.cuh`, `batch_kernels.cu`)

Completion handling is divided into two execution models determined by `ReadPolicy`: **Fused** (`finish<false>`) and **Pipelined** (`finish<true>`) [src/cuda/batch_kernels.cu:24-93]().

### Completion Queue Consumer Flow
- `consume_cq()` scans the NVMe CQ snapshot using warp ballot intrinsics (`__ballot_sync`) to locate valid entries matching the current phase bit [src/cuda/batch.cuh:94-140]().
- Completed CIDs are mapped back to request slots using `nvme::cid_slot()` [src/cuda/batch.cuh:112](), and status codes (`IoCode::Success`, `IoCode::NvmeError`) are written to the batch results array [src/cuda/batch.cuh:122-126]().

### Read Policies
1. **Fused (`ReadPolicy::Fused`)**: Processes completion waves sequentially without overlapping subsequent wave submissions with active completions [src/cuda/batch_kernels.cu:83-85]().
2. **Pipelined (`ReadPolicy::Pipelined`)**: Interleaves CQ consumption and subsequent wave submissions, maximizing link saturation by overlapping networking and NVMe execution [src/cuda/batch_kernels.cu:86-88]().

```table
| ReadPolicy | Kernel Template | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| **Fused** | `finish<false>` | Synchronous wave completion before next submission | [src/cuda/batch_kernels.cu:83-85]() |
| **Pipelined** | `finish<true>` | Overlapped submission and completion polling | [src/cuda/batch_kernels.cu:86-88]() |
```
*Sources: `src/cuda/batch_kernels.cu:77-93`*

---

# Page: Ascend Initiator Backend

# Ascend Initiator Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ascend/link.cc](src/ascend/link.cc)
- [src/ascend/queue_udma.cpp](src/ascend/queue_udma.cpp)

</details>



The Ascend Initiator Backend (`src/ascend`) implements connection management and acceleration device (AIV) kernels that drive User Data Memory Access (UDMA) over Unified Remote Memory Access (URMA) and Huawei Cluster Communication Protocol (HCCP) layers to CPU-hosted URMA endpoints. This backend allows Ascend NPUs to execute direct NVMe block I/O operations bypassing the host OS filesystem.

For detailed breakdown, this backend is divided into three major components:
- [Link Setup: URMA, HCCP and UDMA](#4.1) — Covers link lifecycle, EID discovery, and context initialization.
- [Queue State and NVMe Protocol](#4.2) — Covers shared queue layout and protocol wave mechanics.
- [AIV UDMA Kernels](#4.3) — Covers `UdmaTransfers` and core ratio kernel launching via ACL.

---

## 4.1. Link Setup: URMA, HCCP and UDMA

Establishing an Ascend storage link requires initializing both CPU-side URMA structures and NPU-side HCCP contexts. The connection state encapsulates a CPU URMA context, completion queues (`cq`), receive queues (`rq`), and jetties, alongside NPU-side control blocks and imported CTP routing properties [src/ascend/link.cc:17-27]().

The initialization pipeline discovers source endpoint identifiers (EIDs) using `RaGetDevEidInfoList` [src/ascend/link.cc:44](), creates CPU contexts via `urma_create_context` [src/ascend/link.cc:74](), sets up NPU device contexts through `RaCtxInit` [src/ascend/link.cc:111](), and imports target queue pairs via `RaCtxQpImport` [src/ascend/link.cc:193](). 

For full technical details, including `open_link`/`close_link` pipelines, EID discovery, and `DeviceLink` memory copies, see [Link Setup: URMA, HCCP and UDMA](#4.1).

```mermaid
graph TD
    sub:LinkSetup[""Link Setup Pipeline""]
    sub:LinkSetup --> FindSrc[""find_source (src/ascend/link.cc:30)""]
    sub:LinkSetup --> OpenCpu[""open_cpu (src/ascend/link.cc:55)""]
    sub:LinkSetup --> OpenNpu[""open_npu (src/ascend/link.cc:102)""]
    sub:LinkSetup --> ImportTarget[""import_target (src/ascend/link.cc:146)""]
    
    FindSrc -->|""Options & EID""| OpenCpu
    OpenCpu -->|""CPU Context & Jetty""| OpenNpu
    OpenNpu -->|""NPU RA & QP""| ImportTarget
```
Sources: `src/ascend/link.cc:17-197`

---

## 4.2. Queue State and NVMe Protocol

The Ascend backend relies on a shared layout for queue geometry, doorbell locations, and submission/completion structures defined in header files like `queue.hpp` and `queue_protocol.hpp`. The `Connection` struct coordinates state between host setup routines and NPU execution phases [src/ascend/link.cc:17-27]().

Wave machinery handles publishing, retiring, submitting, and finishing batches of I/O requests across SQ/CQ structures. Because both device and host paths rely on these geometry definitions, queue depths and doorbell registers are mapped to ensure cache coherence and low-latency doorbell ringing.

For comprehensive layout details, queue geometries, and wave state machines, see [Queue State and NVMe Protocol](#4.2).

```mermaid
graph TD
    sub:QueueState[""Queue and Protocol Layer""]
    sub:QueueState --> QueueLayout[""Link Geometry & Doorbells (queue.hpp)""]
    sub:QueueState --> WaveMachinery[""Publish/Retire/Submit/Finish Waves (queue_protocol.hpp)""]
    
    QueueLayout -->|""SQ/CQ Buffers & Doorbells""| WaveMachinery
```
Sources: `src/ascend/link.cc:17-27`, `src/ascend/queue_udma.cpp:1-6`

---

## 4.3. AIV UDMA Kernels

The AIV execution path is driven by the `UdmaTransfers` class implemented in `src/ascend/queue_udma.cpp`. AIV cores construct Work Queue Elements (WQEs), manage cache lines using `dcci_cacheline` and `dcci_entire_cache`, and handle doorbell ringing (`st_dev`) to drive UDMA transfers [src/ascend/queue_udma.cpp:11-111]().

Kernels such as `udma_submit_kernel` and `udma_finish_kernel` are launched asynchronously across Ascend streams using Ascend Compute Language (ACL) symbol lookups via `aclrtGetFuncBySymbol` and `aclrtLaunchKernelWithArgsArray` [src/ascend/queue_udma.cpp:113-153]().

For deep technical details on WQE construction, cache maintenance primitives, and host launchers, see [AIV UDMA Kernels](#4.3).

```mermaid
graph TD
    sub:KernelExec[""AIV Kernel Execution & Launch""]
    sub:KernelExec --> SubmitBatches[""submit_batches (src/ascend/queue_udma.cpp:137)""]
    sub:KernelExec --> FinishBatches[""finish_batches (src/ascend/queue_udma.cpp:146)""]
    
    SubmitBatches -->|""ACL Symbol Lookup""| SubmitKernel[""udma_submit_kernel (src/ascend/queue_udma.cpp:113)""]
    FinishBatches -->|""ACL Symbol Lookup""| FinishKernel[""udma_finish_kernel (src/ascend/queue_udma.cpp:121)""]
    
    SubmitKernel --> UdmaXfers[""UdmaTransfers (src/ascend/queue_udma.cpp:11)""]
    FinishKernel --> UdmaXfers
    
    UdmaXfers -->|""WQE & Doorbells""| DeviceEndpoint[""UdmaEndpoint""]
```
Sources: `src/ascend/queue_udma.cpp:11-153`

---

# Page: Link Setup: URMA, HCCP and UDMA

# Link Setup: URMA, HCCP and UDMA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mflashkv/urma_uapi.h](include/mflashkv/urma_uapi.h)
- [src/ascend/link.cc](src/ascend/link.cc)
- [src/ascend/udma.hpp](src/ascend/udma.hpp)
- [src/ascend/urma_host.cc](src/ascend/urma_host.cc)

</details>



This page covers the Ascend initiator backend link setup pipeline, detailing how host-side URMA (Unified Remote Memory Access) contexts, HCCP (Huawei Chip Communication Protocol) NPU contexts, and UDMA (User Direct Memory Access) queues are established, imported, and initialized. It serves as the deep technical reference for `src/ascend/link.cc`, `src/ascend/urma_host.cc`, `src/ascend/udma.hpp`, and `include/mflashkv/urma_uapi.h`.

---

## 1. Overview and Connection Architecture

The Ascend backend manages NVMe block I/O by bridging host URMA endpoints with NPU-driven UDMA queues. The core orchestration state is maintained via the internal `Connection` structure (`[src/ascend/link.cc:17-27]()`), which aggregates host URMA contexts, Completion Queues (`urma_jfc_t`), Receive Queues (`urma_jfr_t`), jetties (`urma_jetty_t`), NPU control handles (`ra`), NPU completion queues (`npu_cq`), NPU jetties (`npu_jetty`), and imported target transport points (`imported`).

The public-facing device link state is encapsulated in `DeviceLink`, which extends `IoLinkDevice` with an `UdmaEndpoint` containing registered remote regions, queue memory addresses, and the Transport Point Number (`tpn`) (`[src/ascend/udma.hpp:19-23]`).

```mermaid
graph TD
    subgraph "Host Context Space"
        A["Connection"] --> B["urma_context_t cpu"]
        A --> C["urma_jfc_t cq"]
        A --> d["urma_jfr_t rq"]
        A --> E["urma_jetty_t jetty"]
    end
    subgraph "NPU Context Space"
        A --> F["void* ra"]
        A --> G["void* npu_cq"]
        A --> H["void* npu_jetty"]
        A --> I["void* imported"]
    end
    subgraph "Device Link Output"
        J["DeviceLink"] --> K["Link link"]
        J --> L["UdmaEndpoint endpoint"]
        J --> M["uint32_t max_polls"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `[src/ascend/link.cc:17-27]()`, `[src/ascend/udma.hpp:19-26]()`.

---

## 2. EID Discovery and CPU URMA Context Setup

Before initiating transport channels, the host must discover the local Endpoint Identifier (EID) matching the user-configured options and initialize the CPU-side URMA context, Completion Queue (`JFC`), Receive Queue (`JFR`), and Jetty (`urma_jetty_t`).

### Endpoint Discovery (`find_source`)
The function `find_source` parses the IPv6 EID string from `LinkOptions`, queries the offline network device information via `RaGetDevEidInfoNum` and `RaGetDevEidInfoList`, and matches the byte sequence against `HccpDevEidInfo` entries (`[src/ascend/link.cc:30-53]()`).

### CPU URMA Initialization (`open_cpu`)
Once the device and source EID are identified, `open_cpu` performs the following setup:
1. Retrieves the URMA device via `urma_get_device_by_name` (`[src/ascend/link.cc:57-59]()`).
2. Obtains the EID index through `urma_get_eid_list` (`[src/ascend/link.cc:60-71]()`).
3. Creates the URMA context with `urma_create_context` (`[src/ascend/link.cc:74-76]()`).
4. Configures and creates a Jetty File Completion (`JFC`) of depth 64 using `urma_create_jfc` (`[src/ascend/link.cc:78-82]()`).
5. Creates a shared Receive Queue (`JFR`) configured for reliable messaging (`URMA_TM_RM`) of depth 32 using `urma_create_jfr` (`[src/ascend/link.cc:83-90]()`).
6. Creates the local `urma_jetty_t` sharing the JFR with a JFS depth of 32 (`[src/ascend/link.cc:91-100]()`).

```mermaid
graph TD
    A["find_source"] -->|options.source_eid| B["RaGetDevEidInfoList"]
    B -->|match EID| C["open_cpu"]
    C -->|urma_get_device_by_name| D["urma_create_context"]
    D --> E["urma_create_jfc"]
    E --> F["urma_create_jfr"]
    F --> G["urma_create_jetty"]
```

*Sources:* `[src/ascend/link.cc:30-100]()`.

---

## 3. NPU Context and QP Import via HCCP

NPU-side resources are established concurrently with CPU structures using the HCCP Runtime API (`RaCtxInit`, `RaCtxCqCreate`, `RaCtxQpCreate`), followed by target transport point resolution and import (`RaCtxQpImport`).

### NPU Context & Queue Creation (`open_npu`)
The `open_npu` routine sets up the NPU context and hardware queues:
1. Initializes the NPU context via `RaCtxInit` under `NETWORK_OFFLINE` mode (`[src/ascend/link.cc:105-112]()`).
2. Creates an NPU completion queue via `RaCtxCqCreate` with depth `shm::UDMA_CQ_DEPTH_DEFAULT` and normal user control mode (`[src/ascend/link.cc:114-118]()`).
3. Provisions a queue pair via `RaCtxQpCreate`, linking SQ depth (`shm::UDMA_SQ_DEPTH_DEFAULT`), RQ depth, completion queues, and error-suspend flags (`[src/ascend/link.cc:119-133]()`).
4. Extracts buffer virtual addresses, doorbells, and queue depths into `UdmaOwnedQueue` (`[src/ascend/link.cc:134-143]()`).

### Target Import (`import_target`)
To establish bidirectional communication with the target SSD/Host:
1. Queries target transport info asynchronously using `RaGetTpInfoListAsync` and polls completion via `RaGetAsyncReqResult` (`[src/ascend/link.cc:146-164]()`).
2. Queries the CPU-side transport list with `urma_get_tp_list` (`[src/ascend/link.cc:166-176]()`).
3. Packages the target jetty ID and reliable connection mode into an `ImportKey` structure (`[src/ascend/link.cc:178-185]()`).
4. Imports the QP handle into the NPU context via `RaCtxQpImport` using explicit import mode (`JETTY_IMPORT_MODE_EXP`) and extracts the Transport Point Number (`tpn`) (`[src/ascend/link.cc:186-197]()`).

```mermaid
graph TD
    A["open_npu"] -->|RaCtxInit| B["RaCtxCqCreate"]
    B -->|RaCtxQpCreate| C["Extract UdmaOwnedQueue"]
    C --> D["import_target"]
    D -->|RaGetTpInfoListAsync| E["urma_get_tp_list"]
    E -->|RaCtxQpImport| F["Extract tpn"]
```

*Sources:* `[src/ascend/link.cc:102-197]()`.

---

## 4. DeviceLink Image Copy and Wire Format Validation

When the host receives the endpoint metadata structure from the control plane (`mflashkv_urma_endpoint` defined in `[include/mflashkv/urma_uapi.h:20-26]()`), it invokes `initialize_udma_link` (`[src/ascend/urma_host.cc:8-61]()`).

### Validation Pipeline
The `initialize_udma_link` function performs strict validation checks before binding the remote memory regions:
* Verifies ABI compatibility (`MFLASHKV_URMA_ABI` and `MFLASHKV_ABI`) (`[src/ascend/urma_host.cc:12-14]()`).
* Validates queue depths, data chunk counts, queue IDs (`n.qid <= MFLASHKV_QPS`), and buffer kinds (`MFLASHKV_BUFFER_DRAM`) (`[src/ascend/urma_host.cc:13-14]()`).
* Confirms LBA block alignment against page sizes (`[src/ascend/urma_host.cc:16-20]()`).
* Iterates through all URMA regions (`MFLASHKV_URMA_SQ`, `MFLASHKV_URMA_CQ`, `MFLASHKV_URMA_SQDB`, `MFLASHKV_URMA_CQDB`, `MFLASHKV_URMA_DATA`), ensuring correct segment lengths, token policies (`URMA_TOKEN_PLAIN_TEXT`), and access permissions (`[src/ascend/urma_host.cc:39-49]()`).
* Reverses byte order for target EIDs as required by UDMA WQEs and stores token IDs and base addresses into `UdmaEndpoint` (`[src/ascend/urma_host.cc:51-59]()`).

```mermaid
graph TD
    A["mflashkv_urma_endpoint wire"] --> B["initialize_udma_link"]
    B -->|Validate ABI & Geometry| C["initialize_link"]
    B -->|Iterate Regions 0..DATA| D["Verify Segments & Tokens"]
    D --> E["Populate UdmaEndpoint structure"]
```

*Sources:* `[include/mflashkv/urma_uapi.h:1-32]`, `[src/ascend/udma.hpp:1-26]`, `[src/ascend/urma_host.cc:8-61]`.

---

## Summary of Key Code Entities

| Symbol / Class / Function | File Path | Role / Description |
| :--- | :--- | :--- |
| `Connection` | `[src/ascend/link.cc:17-27]()` | Private container for local URMA context, CQs, RQs, jetties, and NPU handles. |
| `find_source` | `[src/ascend/link.cc:30-53]()` | Resolves `LinkOptions` source EID string to `HccpDevEidInfo`. |
| `open_cpu` | `[src/ascend/link.cc:55-100]()` | Creates host URMA context, JFC, JFR, and Jetty. |
| `open_npu` | `[src/ascend/link.cc:102-144]()` | Initializes NPU context, CQ, and UDMA SQ/CQ queue buffers. |
| `import_target` | `[src/ascend/link.cc:146-197]()` | Resolves target TPs asynchronously and executes `RaCtxQpImport`. |
| `initialize_udma_link` | `[src/ascend/urma_host.cc:8-61]()` | Validates wire endpoint structures, segment attributes, and configures `UdmaEndpoint`. |
| `mflashkv_urma_endpoint` | `[include/mflashkv/urma_uapi.h:20-26]()` | Wire format struct holding NVMe geometry and URMA region descriptors. |

*Sources:* `[src/ascend/link.cc:1-213]()`, `[include/mflashkv/urma_uapi.h:1-31]()`, `[src/ascend/udma.hpp:1-26]`, `[src/ascend/urma_host.cc:1-62]()`.

---

# Page: Queue State and NVMe Protocol

# Queue State and NVMe Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ascend/queue.hpp](src/ascend/queue.hpp)
- [src/ascend/queue_host.cc](src/ascend/queue_host.cc)
- [src/ascend/queue_protocol.hpp](src/ascend/queue_protocol.hpp)

</details>



## Purpose and Scope
This page details the queue state representations and the NVMe command/completion protocol shared between host paths and device-side AIV kernels in the Ascend initiator backend. Specifically, it covers the layout of link descriptors, geometry configuration, doorbell management defined in `src/ascend/queue.hpp` [src/ascend/queue.hpp:1-32](), and the wave scheduling machinery (`publish`, `retire`, `submit`, `finish`) implemented in `src/ascend/queue_protocol.hpp` [src/ascend/queue_protocol.hpp:1-161]().

---

## 1. Link and Geometry Data Structures (`queue.hpp`)

The Ascend queue transport revolves around a fixed-depth queue model configured via `Geometry` and maintained inside a per-link state structure (`Link`) [src/ascend/queue.hpp:15-30]().

### Core Layout Definitions
- **`depth`**: Fixed queue capacity of 256 entries [src/ascend/queue.hpp:6]().
- **`Doorbell`**: A 64-byte aligned structure containing a single 32-bit `value` representing the ring index [src/ascend/queue.hpp:12-14]().
- **`Geometry`**: Contains block boundaries (`first_block`, `block_count`), namespace ID (`nsid`), queue ID (`qid`), LBA size (`lba_bytes`), and an array of DMA slot addresses (`slot_dma`) [src/ascend/queue.hpp:15-19]().
- **`Link`**: Holds the underlying `geometry`, queue pointers (`tail`, `head`, `phase`, `next_cid`), batch tracking fields (`batch_count`, `count`, `base_cid`, `opcode`, `fault`), staging NVMe commands, completion snapshots, the `doorbell`, and an `ordering_word` [src/ascend/queue.hpp:22-30]().

| Field / Struct | Type | Description |
| :--- | :--- | :--- |
| `Geometry::nsid` | `uint32_t` | NVMe Namespace Identifier [src/ascend/queue.hpp:17]() |
| `Geometry::qid` | `uint32_t` | NVMe Queue Identifier [src/ascend/queue.hpp:17]() |
| `Geometry::slot_dma` | `uint64_t[depth]` | Array of DMA slot addresses mapped for the queue [src/ascend/queue.hpp:18]() |
| `Link::staging` | `alignas(64) nvme::Command[depth]` | Command staging area before SQ write [src/ascend/queue.hpp:26]() |
| `Link::snapshot` | `alignas(64) nvme::Completion[depth]` | Completion snapshot buffer read from CQ [src/ascend/queue.hpp:27]() |
| `Link::phase` | `uint32_t` | Expected CQ phase bit for completion validation [src/ascend/queue.hpp:24]() |

### Initialization Logic
Links are initialized on the host side via `initialize_link`, which validates block ranges, namespace/queue parameters, LBA granularities (512, 1024, 2048, or 4096 bytes), and sets up the initial phase bit to `1` [src/ascend/queue_host.cc:6-19]().

```mermaid
graph TD
    A["initialize_link"] --> B["Validate Geometry Parameters"]
    B --> C["Check LBA Granularity (512-4096)"]
    C --> D["Set phase = 1"]
    D --> E["Initialize next_cid & zero Link struct"]
```
*Sources: `src/ascend/queue.hpp` [src/ascend/queue.hpp:1-32](), `src/ascend/queue_host.cc` [src/ascend/queue_host.cc:1-20]()*

---

## 2. Wave Protocol Machinery (`queue_protocol.hpp`)

Because I/O request batches may exceed the fixed queue depth (`depth = 256`), requests are broken down into sub-batches called "waves". The `queue_protocol.hpp` header defines four core template functions operating over any valid transport implementation: `publish`, `retire`, `submit`, and `finish` [src/ascend/queue_protocol.hpp:12-161]().

### Protocol Functions Overview
1. **`publish`**: Constructs NVMe read/write commands in `l->staging`, copies write payloads via transport hooks (`xfer.write_page`), stages the SQ entries, issues an SQ read ordering fence, and rings the doorbell [src/ascend/queue_protocol.hpp:25-63]().
2. **`retire`**: Polls completion queues (`xfer.read_cq`), validates CQ phase bits against `l->phase`, checks command identifiers and slot maps, retrieves read data pages via `xfer.read_pages`, and handles ring head updates [src/ascend/queue_protocol.hpp:65-127]().
3. **`submit`**: Resets link active counts, validates capacities/faults, calculates the initial wave size via `nvme::wave_size`, and calls `publish` [src/ascend/queue_protocol.hpp:129-144]().
4. **`finish`**: Executes an active polling loop calling `retire`, then chains subsequent submission waves if the total batch count exceeds queue depth [src/ascend/queue_protocol.hpp:146-160]().

```mermaid
graph TD
    sub5["mflashkv::ascend::protocol"]
    sub5 --> S["submit"]
    S --> P["publish"]
    P --> R["retire"]
    R --> F["finish"]

    S -->|"Calculate Wave"| P
    P -->|"Ring Doorbell & SQ Write"| R
    R -->|"Poll CQ & Read Pages"| F
    F -->|"Next Wave Chain"| P
```
*Sources: `src/ascend/queue_protocol.hpp` [src/ascend/queue_protocol.hpp:12-161]()*

---

## 3. Error Handling and Status Integration

Status codes are mapped using transport helpers and status setters to ensure fault isolation across link boundaries [src/ascend/queue_protocol.hpp:13-22]().

- **`set_status`**: Populates `IoStatus` with an `IoCode` (`Pending`, `Success`, `NvmeError`, `TransportError`, `NotCompleted`) alongside extracted NVMe Status Code Type (`sct`) and Status Code (`sc`) fields [src/ascend/queue_protocol.hpp:13-18]().
- **Fault Isolation**: If a transport write, SQ update, doorbell ring, or CQ check fails, `l->fault` is flagged to `1`, marking pending requests with `Result::TransportError` [src/ascend/queue_protocol.hpp:41-54](), [src/ascend/queue_protocol.hpp:119-124]().

```mermaid
graph TD
    ErrCheck["Transport or NVMe Error Encountered"] --> SetFault["Set l->fault = 1"]
    SetFault --> MarkTransErr["Mark Pending Requests as TransportError"]
    MarkTransErr --> AbortBatch["Hort/Device Link Isolated"]
```
*Sources: `src/ascend/queue_protocol.hpp` [src/ascend/queue_protocol.hpp:13-124]()*

---

# Page: AIV UDMA Kernels

# AIV UDMA Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ascend/Makefile](src/ascend/Makefile)
- [src/ascend/queue_udma.cpp](src/ascend/queue_udma.cpp)

</details>



## Purpose and Scope

This page details the implementation of AIV (AI Vector) UDMA kernels and host launchers in `src/ascend/queue_udma.cpp`. It covers the `UdmaTransfers` class, raw Work Queue Element (WQE) construction for Huawei Cloud Container-Engine / Communication Protocol (HCCP) and User-Mode RDMA (URMA) endpoints, cache maintenance primitives (`dcci_cacheline`, `dcci_entire_cache`), device-side `submit` and `finish` kernels, and host-side dynamic symbol lookup via the Ascend Compute Language (ACL) runtime.

Sources: `[src/ascend/queue_udma.cpp:1-154]`, `[src/ascend/Makefile:1-39]()`

---

## 1. The `UdmaTransfers` Class and WQE Construction

The `UdmaTransfers` class is instantiated on the Ascend AI Core (AICore) to manage direct UDMA data transfers over dedicated HCCP jetties [src/ascend/queue_udma.cpp:10-111](). It translates high-level storage block operations and NVMe queue submissions into raw hardware WQEs consumed by the remote host or target SSD controller.

```mermaid
graph TD
    UT["UdmaTransfers"] --> Prep["prepare()"]
    UT --> Saw["submit_and_wait()"]
    UT --> Xfer["transfer()"]
    Xfer --> Prep
    Xfer --> Saw
    UT --> WP["write_page()"]
    UT --> RP["read_pages()"]
    UT --> WSQ["write_sq()"]
    UT --> RSQ["read_sq_word()"]
    UT --> RCQ["read_cq()"]
    UT --> Ring["ring()"]
    WP --> Xfer
    RP --> Prep
    RP --> Saw
    WSQ --> Xfer
    RSQ --> Xfer
    RCQ --> Xfer
    Ring --> Xfer

    sub: "Sources: [src/ascend/queue_udma.cpp:11-111]()"
```

### Key Methods and Data Flow
- **`prepare()`**: Constructs a 64-byte WQE layout directly in the Send Queue (`q.sq`) memory region. It packs URMA transport flags, target endpoint ID (`r.eid`), token (`r.token`), remote target ID (`r.tid`), and local/remote addresses [src/ascend/queue_udma.cpp:16-33]().
- **`submit_and_wait()`**: Updates the queue head pointer, issues cacheline clean operations (`dcci_cacheline`), rings the SQ doorbell (`st_dev`), and polls the Completion Queue (`q.cq`) for completion or error codes with a retry limit of 1,000,000 iterations [src/ascend/queue_udma.cpp:36-57]().
- **`transfer()`**: Combines `prepare()`, local cacheline flushing (`dcci_cachelines`), `submit_and_wait()`, and post-transfer invalidation for incoming reads [src/ascend/queue_udma.cpp:59-72]().
- **Batch Operations**: `read_pages()` handles multi-page scatter-gather reads by issuing sequential WQEs with completion flags set only on the final WQE, followed by an entire cache invalidation (`dcci_entire_cache`) [src/ascend/queue_udma.cpp:79-98]().

Sources: `[src/ascend/queue_udma.cpp:11-111]()`

---

## 2. Submit and Finish Kernels

The file defines two `__global__ __aicore__` entry points compiled via the Bisheng toolchain (`bisheng`) [src/ascend/Makefile:27-28](): `udma_submit_kernel` and `udma_finish_kernel`. These kernels execute across block indices corresponding to active batches.

```mermaid
graph TD
    Batch["IoBatch Array"] --> SubKer["udma_submit_kernel()"]
    Batch --> FinKer["udma_finish_kernel()"]
    SubKer --> DevLink["DeviceLink *dev"]
    FinKer --> DevLink
    DevLink --> UTrans["UdmaTransfers xfer"]
    UTrans --> ProtoSub["protocol::submit()"]
    UTrans --> ProtoFin["protocol::finish()"]

    sub: "Sources: [src/ascend/queue_udma.cpp:113-126]()"
```

- **`udma_submit_kernel`**: Retrieves the `IoBatch` structure for the current block, instantiates `UdmaTransfers` using the device endpoint, and invokes `protocol::submit(...)` to post new NVMe submission queue entries and ring submission doorbells [src/ascend/queue_udma.cpp:113-120]().
- **`udma_finish_kernel`**: Retrieves the batch and invokes `protocol::finish(...)` to poll completion queues and retire finished requests [src/ascend/queue_udma.cpp:121-126]().

Sources: `[src/ascend/queue_udma.cpp:113-126]()`

---

## 3. Host Launchers and ACL Symbol Lookup

Host-side C++ functions (`submit_batches` and `finish_batches`) drive kernel execution on Ascend streams using explicit ACL symbol resolution rather than static kernel stubs [src/ascend/queue_udma.cpp:130-153]().

- **`launch()` Helper**: Resolves compiled kernel function pointers using `aclrtGetFuncBySymbol()` and dispatches them via `aclrtLaunchKernelWithArgsArray()` [src/ascend/queue_udma.cpp:130-135]().
- **`submit_batches()`**: Validates input arguments, maps `Operation::Read` and `Operation::Write` to NVMe opcodes (`nvme::kRead`, `nvme::kWrite`), packages kernel arguments, and launches `udma_submit_kernel` across `n` blocks [src/ascend/queue_udma.cpp:137-145]().
- **`finish_batches()`**: Dispatches `udma_finish_kernel` to poll and finalize completed I/O requests [src/ascend/queue_udma.cpp:146-153]().

Sources: `[src/ascend/queue_udma.cpp:128-154]()`

---

# Page: SSD Target (Kernel Module and Control Tool)

# SSD Target (Kernel Module and Control Tool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [target/README.md](target/README.md)
- [target/mflashkv_target.c](target/mflashkv_target.c)

</details>



This page provides an overview of `mflashkv_target.ko`, the kernel module that takes exclusive ownership of offline NVMe controllers on the storage host, bypassing the OS filesystem [target/README.md:1-3](). It manages transport connections, queues, and Direct Memory Access (DMA) resources for both CUDA (via InfiniBand/RoCE verbs) and Ascend (via URMA) initiator backends [target/README.md:16-23](). Control operations, parameter configuration, and connection handshakes are driven by the `target_ctl` user-space tool [target/README.md:14]().

For deep technical dives into individual areas, refer to the child pages:
- [Kernel Module Internals](#5.1) — Controller takeover, queue provisioning, DMA slots, HBM import, NVMe QoS (`target/mflashkv_target.c`, `dma_slots.h`, `nvme_qos.h`, `target_hbm.c`).
- [Transports: verbs and URMA](#5.2) — Build-time selection between `TRANSPORT=verbs` and `TRANSPORT=urma`, MTU, traffic class, `rd_atomic`, and DRAM vs HBM placement (`target/README.md:16-23]`).
- [target_ctl and the Control UAPI](#5.3) — The `prepare`, `prepare-urma`, `connect`, and `stop` workflows, endpoint file formats, and ABI versioning (`target/target_uapi.h`).

---

## 5.1 Kernel Module Internals

The `mflashkv_target.ko` kernel module is responsible for binding directly to NVMe PCI controllers, bypassing standard OS block device layers to expose ultra-low latency direct block I/O [target/README.md:1-3](). The module accepts parameters specifying target PCI Bus/Device/Function (`bdfs`) and serial numbers (`serials`) [target/mflashkv_target.c:34-37](). Internally, controllers and their provisioned I/O queue pairs are tracked via the `kt_target` data structure [target/mflashkv_target.c:122-153](), managing states such as `INITIALIZING`, `READY`, `RECOVERY_ONLY`, and `DEAD` [target/mflashkv_target.c:158-159]().

Queue depth provisioning, arbitration schemes (Round Robin vs Weighted Round Robin), and command credit distribution are configured through module parameters [target/mflashkv_target.c:57-105]() and managed via NVMe QoS headers [target/mflashkv_target.c:30]().

```mermaid
graph TD
    sub51_NLS["Natural Language Space: Target Kernel State"] --> sub51_CES["Code Entity Space: mflashkv_target.c"]
    
    sub51_CES --> sub51_Target["struct kt_target\n[target/mflashkv_target.c:122-153]()"]
    sub51_CES --> sub51_Lifecycle["enum target_lifecycle\n[target/mflashkv_target.c:158-159]()"]
    sub51_CES --> sub51_Params["Module Parameters\n[target/mflashkv_target.c:34-68]()"]

    sub51_Target --> sub51_PCI["struct pci_dev *ssd\n[target/mflashkv_target.c:123]()"]
    sub51_Target --> sub51_Bar["void __iomem *bar\n[target/mflashkv_target.c:124]()"]
    sub51_Target --> sub51_Queues["void *queues\n[target/mflashkv_target.c:125]()"]

    sub51_Lifecycle --> sub51_States["INITIALIZING, READY, RECOVERY_ONLY, DEAD\n[target/mflashkv_target.c:158-159]()"]
```
*Figure 5.1: Mapping of target kernel structures to code entities in `mflashkv_target.c`.*

For details on controller takeover sequences, queue provisioning, DMA slot maps, HBM import, and NVMe QoS enforcement, see [Kernel Module Internals](#5.1).

**Sources:** `target/README.md:1-3`, `target/mflashkv_target.c:30-159`

---

## 5.2 Transports: verbs and URMA

`mflashkv_target.ko` supports two mutually exclusive transport backends selected at build time: InfiniBand/RoCE verbs for CUDA platforms and URMA for Ascend platforms [target/README.md:16-23](). 

The Verbs target utilizes OFED headers and configures parameters such as `path_mtu`, `traffic_class`, and `rd_atomic` [target/README.md:26-31](). It can operate in a standard DRAM mode or import GPU DMA-BUFs via `hbm=1` when PCIe peer-to-peer DMA is supported [target/README.md:32-33](). Conversely, the URMA target integrates with UBCORE and UDMA headers, allocating coherent CPU memory and exposing segment tokens for AIV initiators [target/README.md:44-50]().

| Parameter | Verbs Backend (`TRANSPORT=verbs`) | URMA Backend (`TRANSPORT=urma`) |
|---|---|---|
| **HCA / Device** | RoCEv2 NIC (`hca`, `ssd_hcas`) [target/README.md:19,26]() | CPU URMA device (`hca`, `urma_eid`) [target/README.md:19,46]() |
| **Data Placement** | DRAM or imported GPU DMA-BUF (`hbm=1`) [target/README.md:21,32]() | DRAM segment registrations [target/README.md:21,46]() |
| **Connection Setup** | `target_ctl prepare` + exchange files [target/README.md:22]() | `target_ctl prepare-urma` + local endpoint [target/README.md:22,48]() |

For details on build-time transport selection, MTU negotiation, buffer placement rules, and token security, see [Transports: verbs and URMA](#5.2).

**Sources:** `target/README.md:16-50`

---

## 5.3 target_ctl and the Control UAPI

The `target_ctl` CLI utility coordinates the connection handshake between the SSD target kernel module and the host initiator [target/README.md:14](). It communicates with the kernel module via control IOCTLs defined in `target_uapi.h` [target/README.md:34]().

The workflow proceeds through distinct lifecycle commands: initializing endpoint contexts via `prepare` or `prepare-urma`, exchanging peer endpoint binary files securely over a controlled channel, establishing connections via `connect`, and tearing down resources via `stop` [target/README.md:14-22](). Endpoint files contain sensitive RDMA addresses and access keys, and are strictly created with `0600` permissions [target/README.md:34-38]().

```mermaid
graph TD
    sub53_NLS["Natural Language Space: Control Workflow"] --> sub53_CES["Code Entity Space: target_ctl & UAPI"]
    
    sub53_CES --> sub53_Tool["target_ctl CLI\n[target/README.md:14]()"]
    sub53_CES --> sub53_UAPI["target_uapi.h ABI Definitions\n[target/README.md:34]()"]

    sub53_Tool --> sub53_Prep["prepare / prepare-urma\n[target/README.md:22,38]()"]
    sub53_Tool --> sub53_Conn["connect\n[target/README.md:22]()"]
    sub53_Tool --> sub53_Stop["stop INDEX\n[target/README.md:14]()"]

    sub53_Prep --> sub53_Bin["Endpoint Binaries 0600\n[target/README.md:34,38]()"]
```
*Figure 5.2: Control flow bridging user CLI commands to UAPI definitions.*

For details on the command-line interface, ABI versioning rules, file formats, and security considerations, see [target_ctl and the Control UAPI](#5.3).

**Sources:** `target/README.md:14-38`

---

# Page: Kernel Module Internals

# Kernel Module Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [target/dma_slots.h](target/dma_slots.h)
- [target/mflashkv_target.c](target/mflashkv_target.c)
- [target/nvme_qos.h](target/nvme_qos.h)
- [target/target_hbm.c](target/target_hbm.c)

</details>



## Purpose and Scope
This page details the implementation of the MFlashKV target kernel module (`mflashkv_target.ko`) and its associated userspace control tools (`target_hbm.c`). The kernel module handles offline laboratory NVMe controller takeover, queue provisioning over RDMA/URMA transports, scatter-gather DMA slot translation, GPU HBM import via Linux `dma-buf`, and Weighted Round-Robin (WRR) NVMe Quality of Service (QoS). It operates without a CPU per-I/O proxy, allowing direct device-to-device and NIC-to-SSD block data paths.

Sources: `[target/mflashkv_target.c:1-160]()`, `[target/dma_slots.h:1-60]`, `[target/nvme_qos.h:1-46]`, `[target/target_hbm.c:1-126]()`

---

## 1. Controller Takeover and State Management

The `mflashkv_target` kernel module controls direct NVMe devices specified via PCI BDF or serial parameters [target/mflashkv_target.c:34-37] and associates them with network HCAs [target/mflashkv_target.c:38-43]. It manages target lifecycles using the `kt_target` state tracking structure, enforcing strict synchronization across initialization, ready, recovery, and teardown states.

```mermaid
graph TD
    Init["INITIALIZING"] -->|mflashkv_target_init| Ready["READY"]
    Ready -->|mflashkv_target_fault| Recovery["RECOVERY_ONLY"]
    Recovery -->|kt_target_teardown| Dead["DEAD"]
    
    subgraph "Target Control Structures"
        KtTarget["struct kt_target"] --> PciDev["struct pci_dev *ssd"]
        KtTarget --> BarSpace["void __iomem *bar"]
        KtTarget --> Queues["void *queues"]
        KtTarget --> HbmBuf["struct dma_buf *hbm_buffer"]
    end

    Sources["Sources: target/mflashkv_target.c:135-159"]
```

The target driver uses module parameters to configure parameters such as queue counts (`queue_count`, defaulting to `MFLASHKV_QPS`) [target/mflashkv_target.c:58-60], queue depths (`queue_depth`) [target/mflashkv_target.c:64], and round-robin versus WRR arbitration `arbitration` [target/mflashkv_target.c:71,95]. Each initialized queue pair map is encapsulated in arrays of `struct kt_target targets[MFLASHKV_MAX_TARGETS][MFLASHKV_QPS]` [target/mflashkv_target.c:154].

Sources: `[target/mflashkv_target.c:32-160]()`

---

## 2. Queue Provisioning and DMA Slot Translation

NVMe queues require strict physical or device-mapped address continuity to fulfill commands via PC=1 (Physically Contiguous) configurations. The header `target/dma_slots.h` provides inline helper functions that translate virtual, scatter-gather, and device addresses into validated DMA slot arrays.

```mermaid
graph TD
    SG["Scatter-Gather Segments"] --> Append["mflashkv_append_dma_slots"]
    Append --> Slots["unsigned long long *slots"]
    Slots --> Check["mflashkv_contiguous_dma_slots"]
    Check --> Slice["mflashkv_slice_dma_segment"]
    Slice --> ValidSQ["Validated NVMe Queue/Payload Space"]

    Sources["Sources: target/dma_slots.h:10-59"]
```

Key functions in this translation layer include:
* `mflashkv_append_dma_slots`: Expands each device-mapped scatter-gather segment independently into 4 KiB page slots, ensuring no segment boundaries are crossed incorrectly [target/dma_slots.h:10-23].
* `mflashkv_contiguous_dma_slots`: Validates address continuity in the SSD's mapped address space independently of CUDA virtual addresses and NIC DMA mappings [target/dma_slots.h:27-38].
* `mflashkv_slice_dma_segment`: Selects requested byte ranges from already device-mapped segments while maintaining `skip` and `remaining` state across scatter-gather boundaries [target/dma_slots.h:46-59].

Sources: `[target/dma_slots.h:1-59]()`

---

## 3. GPU HBM Import via DMA-BUF

When the module is loaded with `hbm=true` [target/mflashkv_target.c:51,67], GPU High Bandwidth Memory (HBM) is imported directly into the target via Linux `dma-buf` descriptors. The userspace component `target_hbm.c` allocates primary GPU context memory, pins it, exports it as a `dma_buf` file descriptor, and registers it with the kernel target driver via ioctl [target/target_hbm.c:75-95].

```mermaid
sequenceDiagram
    participant User as target_hbm.c
    participant CUDA as CUDA Driver Runtime
    participant Driver as mflashkv_target.c
    
    User->>CUDA: cuMemAlloc(&buffers[qid], MFLASHKV_HBM_BYTES)
    CUDA--is->User: Device Memory Allocated
    User->>CUDA: cuMemGetHandleForAddressRange(&export_fd, ...)
    CUDA--is->User: DMA-BUF File Descriptor (export_fd)
    User->>Driver: ioctl(fd, MFLASHKV_SET_HBM, &h)
    Driver->>Driver: Import dma_buf, attach, pin SG table
    Note over Driver,User: Zero-copy NIC/SSD access to GPU HBM established
```

The allocation lifetime is strictly guarded: the HBM owner process loops on `MFLASHKV_QUERY` and delays cleanup until teardown, guaranteeing that CUDA allocations are never freed while SSD or RDMA NIC DMA operations are still in flight [target/target_hbm.c:101-125].

Sources: `[target/target_hbm.c:1-126]()`, `[target/mflashkv_target.c:117-151]()`

---

## 4. NVMe QoS and Weighted Round-Robin (WRR) Configuration

To support multi-tenant or prioritized I/O workloads, `target/nvme_qos.h` implements NVMe controller arbitration and queue priority configuration [target/nvme_qos.h:8-45].

```mermaid
graph TD
    CapCheck["mflashkv_qos_check_cap"] -->|Validates CAP.AMS bit 17| ConfigWRR["mflashkv_qos_config"]
    ConfigWRR -->|Encodes Weights & Burst Exponent| SqFlags["mflashkv_qos_sq_flags"]
    SqFlags -->|Sets SQ Priority Bits 2:1| NVMeSQ["NVMe Submission Queue Setup"]

    Sources["Sources: target/nvme_qos.h:14-45"]
```

Important helpers in `nvme_qos.h` include:
* `mflashkv_qos_check_cap`: Inspects controller capabilities (`CAP.AMS`) to ensure Weighted Round-Robin is supported by the hardware device [target/nvme_qos.h:14-18].
* `mflashkv_qos_config`: Validates effective command credits (`1..256`) for High, Medium, and Low queues, and calculates the encoded burst exponent parameter (`0..7`) [target/nvme_qos.h:20-39].
* `mflashkv_qos_sq_flags`: Generates submission queue creation flags, incorporating priority assignments (`MFLASHKV_QOS_HIGH` or `MFLASHKV_QOS_LOW`) into bits 2:1 of the queue creation command [target/nvme_qos.h:41-45].

Sources: `[target/nvme_qos.h:1-45]()`, `[target/mflashkv_target.c:69-106]()`

---

# Page: Transports: verbs and URMA

# Transports: verbs and URMA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [target/README.md](target/README.md)
- [target/transport_urma.h](target/transport_urma.h)
- [target/transport_verbs.h](target/transport_verbs.h)

</details>



This page details the transport layer abstractions implemented in the MFlashKV SSD target module (`mflashkv_target.ko`). It covers build-time transport selection between InfiniBand/RoCEv2 verbs (`transport_verbs.h`) and UBCORE/URMA (`transport_urma.h`), connection parameters such as MTU, traffic class, and RDMA read/atomic limits (`rd_atomic`), and memory placement choices between host DRAM and GPU High Bandwidth Memory (HBM).

---

## 1. Build-Time Transport Selection and Configuration

The target module supports two distinct transport backends selected at build time via the `TRANSPORT` makefile variable [target/README.md:16-23]():

- `TRANSPORT=verbs`: Uses OFED/mlx5 InfiniBand verbs headers to establish reliable connected (RC) queue pairs over RoCEv2 NICs on the SSD host [target/README.md:18-26]().
- `TRANSPORT=urma`: Uses UBCORE and UDMA headers to register memory segments and export URMA endpoints via CPU URMA devices [target/README.md:18-19, 44-46]().

The transport choice dictates the target control workflow (`target_ctl prepare` versus `target_ctl prepare-urma`) and whether GPU HBM peer-to-peer mappings are supported [target/README.md:21-23]().

```mermaid
graph TD
    Build["Build Command"] -->|make target TRANSPORT=verbs| Verbs["transport_verbs.h (RC Queue Pairs)"]
    Build -->|make target TRANSPORT=urma| Urma["transport_urma.h (UBCORE / UDMA Segments)"]
    Verbs -->|target_ctl prepare| VerbsEp["Verbs Endpoint File (ABI v6)"]
    Urma -->|target_ctl prepare-urma| UrmaEp["URMA Endpoint File (urma_uapi.h)"]

    style Build fill:none,stroke:#333,stroke-width:2px
    style Verbs fill:none,stroke:#333,stroke-width:2px
    style Urma fill:none,stroke:#333,stroke-width:2px
    style VerbsEp fill:none,stroke:#333,stroke-width:2px
    style UrmaEp fill:none,stroke:#333,stroke-width:2px
```
*Sources: [target/README.md:14-23]()*

---

## 2. Verbs Transport Implementation (`transport_verbs.h`)

The verbs transport initializes an InfiniBand Reliable Connected (RC) queue pair for each NVMe queue pair (QID) [target/transport_verbs.h:115-146](). 

### Key Functions and Initialization Flow

- `transport_prepare(struct kt_target *t, const char *target_hca)`: Retrieves the IB device by name, queries port attributes to determine active MTU, allocates a protection domain (`ib_alloc_pd`), creates a completion queue (`ib_alloc_cq`), and instantiates the RC queue pair (`ib_create_qp`) [target/transport_verbs.h:115-142]().
- `qp_event(struct ib_event *event, void *context)`: Asynchronous event handler that flags queue pair faults (`IB_EVENT_QP_FATAL`, `IB_EVENT_QP_REQ_ERR`, `IB_EVENT_QP_ACCESS_ERR`) into `t->faulted` [target/transport_verbs.h:87-100]().
- `target_state(struct kt_target *t)`: Validates the QP state under `target_lock` to detect hardware faults not yet delivered via asynchronous callbacks [target/transport_verbs.h:101-114]().

### Memory Registration (`prepare_mr` & `prepare_data_mr`)
Verbs memory regions are set up using FastReg memory regions (`IB_MR_TYPE_MEM_REG`). The payload pool uses `prepare_data_mr` to map scattered data chunks into a contiguous virtual address space (`ib_map_mr_sg`) accessible via remote RDMA read/write [target/transport_verbs.h:40-86]().

```mermaid
sequenceDiagram
    participant Host as target_ctl / Host
    participant Tgt as transport_verbs.h
    participant IB as ib_device / mlx5

    Host->>Tgt: transport_prepare()
    Tgt->>IB: ib_device_get_by_name()
    Tgt->>IB: ib_query_port()
    Tgt->>IB: ib_alloc_pd()
    Tgt->>IB: ib_alloc_cq()
    Tgt->>IB: ib_create_qp()
    Tgt->>IB: ib_modify_qp(INIT)
    Tgt->>Tgt: prepare_mr() / prepare_data_mr()
    Tgt-->>Host: Endpoint (qpn, rkey, addr, path_mtu)
```
*Sources: [target/transport_verbs.h:40-146]*

---

## 3. URMA Transport Implementation (`transport_urma.h`)

The URMA transport backend uses UBCORE interfaces to register memory segments and expose them via Unified Data Movement Architecture (UDMA) [target/transport_urma.h:1-128]().

### Key Functions and Segment Registration

- `transport_prepare(struct kt_target *t, const char *target_hca)`: Looks up the UDMA device by its EID using `ubcore_get_device_by_eid` and resolves the local EID index [target/transport_verbs.h:49-61]().
- `urma_region(...)`: Wraps `ubcore_register_seg` to register submission queues (`MFLASHKV_URMA_SQ`), completion queues (`MFLASHKV_URMA_CQ`), payload data chunks (`MFLASHKV_URMA_DATA`), and MMIO doorbells (`MFLASHKV_URMA_SQDB`) with `UBCORE_TOKEN_PLAIN_TEXT` policies and non-pinned memory flags (`non_pin=1`) [target/transport_urma.h:30-48, 64-83]().
- `transport_stop(struct kt_target *t)`: Unregisters all active UBCORE segments via `ubcore_unregister_seg` and releases the device reference [target/transport_verbs.h:93-106]().

```mermaid
graph TD
    Sub["transport_prepare()"] --> GetDev["ubcore_get_device_by_eid()"]
    GetDev --> RegSQ["urma_region(SQ)"]
    RegSQ --> RegCQ["urma_region(CQ)"]
    RegCQ --> RegData["urma_region(DATA chunks)"]
    RegData --> RegDB["urma_region(SQDB doorbells)"]
    RegDB --> Ready["t->state = MFLASHKV_PREPARED"]

    style Sub fill:none,stroke:#333,stroke-width:2px
    style GetDev fill:none,stroke:#333,stroke-width:2px
    style RegSQ fill:none,stroke:#333,stroke-width:2px
    style RegCQ fill:none,stroke:#333,stroke-width:2px
    style RegData fill:none,stroke:#333,stroke-width:2px
    style RegDB fill:none,stroke:#333,stroke-width:2px
    style Ready fill:none,stroke:#333,stroke-width:2px
```
*Sources: [target/transport_urma.h:49-87]*

---

## 4. DRAM vs HBM Placement Strategies

The MFlashKV target supports two distinct physical memory backing strategies for queues and data slots [target/README.md:21-23, 32-37]:

- **DRAM Placement (`hbm=0`, Default)**: Queues, completion structures, and data payload slots reside in host DRAM. The Verbs target maps coherent memory using the Linux single-buffer DMA API (`ib_dma_map_single`), requiring directly mapped CPU addresses [target/README.md:36]().
- **HBM Placement (`hbm=1`, Verbs Only)**: Queues and data slots are allocated in GPU High Bandwidth Memory (HBM). The target imports GPU DMA-BUFs on the SSD host via `hbm_map` and builds bounded FastReg memory regions (`prepare_hbm_mr`) over specific slices of the GPU allocation [target/README.md:32, 42] [target/transport_verbs.h:2-37](). This requires PCIe peer-to-peer DMA support between the SSD, RNIC, and GPU [target/README.md:32]().

Sources: [target/README.md:1-50](), [target/transport_verbs.h:1-146](), [target/transport_urma.h:1-128]()

---

# Page: target_ctl and the Control UAPI

# target_ctl and the Control UAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mflashkv/target_uapi.h](include/mflashkv/target_uapi.h)
- [target/README.md](target/README.md)
- [target/target_ctl.c](target/target_ctl.c)

</details>



## Purpose and Scope
This page details the control plane architecture for the `mflashkv_target.ko` kernel module, centering on the control UAPI (`include/mflashkv/target_uapi.h`) and the command-line utility `target_ctl` (`target/target_ctl.c`). It covers the endpoint data structures, ABI versioning, the `prepare` / `prepare-urma` / `connect` / `stop` control flow, and security considerations for handling sensitive connection files.

---

## 1. Control UAPI and ABI Versioning (`target_uapi.h`)

The control interface communicates with `/dev/mflashkv_target` using specific `ioctl` commands defined in `include/mflashkv/target_uapi.h`. 

### ABI Definition and Constants
* `MFLASHKV_ABI` is set to `6`, indicating the current revision which includes path MTU fields [include/mflashkv/target_uapi.h:4].
* System scaling constraints allow up to `MFLASHKV_MAX_TARGETS` (8) controllers and `MFLASHKV_QPS` (160) queue pairs per controller [include/mflashkv/target_uapi.h:10-11].
* Queue depth is defined by `MFLASHKV_DEPTH` (2048 entries max) [include/mflashkv/target_uapi.h:14].
* Size calculations for queue submission queues (`MFLASHKV_SQ_BYTES`), completion queues (`MFLASHKV_CQ_BYTES`), and data buffers (`MFLASHKV_DATA_BYTES`) are derived from the queue depth [include/mflashkv/target_uapi.h:17-20]. Total HBM memory requirements per queue pair are defined by `MFLASHKV_HBM_BYTES` [include/mflashkv/target_uapi.h:21].

### Path MTU Validation
The helper `mflashkv_valid_path_mtu` ensures that RoCE path MTU sizes fall within valid Ethernet/InfiniBand constraints (256 to 4096 bytes, power of two) [include/mflashkv/target_uapi.h:6-9]:
```c
static inline int mflashkv_valid_path_mtu(__u32 bytes)
{
    return bytes >= 256 && bytes <= 4096 && !(bytes & (bytes - 1));
}
```

### Core UAPI Data Structures
* `enum mflashkv_target_state`: Tracks connection states including `MFLASHKV_NVME_READY`, `MFLASHKV_PREPARED`, `MFLASHKV_CONNECTED`, and `MFLASHKV_FAULTED` [include/mflashkv/target_uapi.h:24-26].
* `struct mflashkv_region`: Represents remote memory regions with base address, rkey, and byte size [include/mflashkv/target_uapi.h:27].
* `struct mflashkv_endpoint`: Carries hardware addresses, queue pair number (`qpn`), GID, region descriptors (`sq`, `cq`, `data`, `sqdb`, `cqdb`), SSD DMA slots (`data_dma`), namespace block counts, buffer kinds (`MFLASHKV_BUFFER_DRAM` vs `MFLASHKV_BUFFER_HBM`), and path MTU [include/mflashkv/target_uapi.h:29-38].
* `struct mflashkv_request` and `struct mflashkv_hbm_request`: Handle parameter passing for target ioctl operations [include/mflashkv/target_uapi.h:39-48].
* Ioctl Commands: `MFLASHKV_QUERY`, `MFLASHKV_PREPARE`, `MFLASHKV_CONNECT`, `MFLASHKV_STOP`, and `MFLASHKV_SET_HBM` [include/mflashkv/target_uapi.h:51-55].

Sources: `include/mflashkv/target_uapi.h`

---

## 2. The `target_ctl` CLI and Control Workflow

The `target_ctl` utility (`target/target_ctl.c`) provides the CLI interface to drive target setup workflows. It parses input parameters, interacts with the character device `/dev/mflashkv_target`, and safely exports endpoint metadata files.

### Workflow Commands
1. **`prepare` / `prepare-urma`**: Initializes a target queue pair index, allocates necessary resources on the SSD kernel module, and dumps local endpoint connection metadata into a target-specified binary file [target/README.md:22, 38, 48].
2. **`connect`**: Consumes the peer's endpoint metadata file, passing the initiator's connection parameters back to the kernel module via `MFLASHKV_CONNECT` [target/target_ctl.c:90-95].
3. **`stop`**: Tears down an active controller or queue mapping via `MFLASHKV_STOP` [target/target_ctl.c:76].
4. **`query`**: Retrieves current status or exports active endpoints [target/README.md:38].

### Implementation Details in `target_ctl.c`
* Argument parsing and validation are enforced using `parse_id` [target/target_ctl.c:11-20].
* Endpoint files are written reliably using `write_endpoint` [target/target_ctl.c:21-32].
* `target_ioctl` opens `/dev/mflashkv_target` with `O_RDWR | O_CLOEXEC` [target/target_ctl.c:37] and enforces strict file creation permissions (`0600`) for exported capability metadata files [target/target_ctl.c:42].

```
Title: "Control Workflow Code Mapping"

[target_ctl.c:main] --> [target_ctl.c:parse_id]
[target_ctl.c:main] --> [target_ctl.c:target_ioctl]
[target_ctl.c:target_ioctl] -->|MFLASHKV_PREPARE| [/dev/mflashkv_target]
[target_ctl.c:target_ioctl] -->|MFLASHKV_CONNECT| [/dev/mflashkv_target]
[target_ctl.c:target_ioctl] -->|MFLASHKV_STOP| [/dev/mflashkv_target]
[target_ctl.c:target_ioctl] -->|MFLASHKV_URMA_PREPS| [target_ctl.c:prepare_urma]
[/dev/mflashkv_target] -->|Kernel Driver UAPI| [target_uapi.h:mflashkv_endpoint]
```

Sources: `target/target_ctl.c`, `target/README.md`, `include/mflashkv/target_uapi.h`

---

## 3. Transport Modes (Verbs vs. URMA) and Security Considerations

Depending on whether the accelerator backend is CUDA/Verbs or Ascend/URMA, the control flow varies during the preparation phase [target/README.md:16-23].

### Verbs vs. URMA Setup Paths
* **Verbs / CUDA Backend**: Driven by `target_ctl prepare`, peer file exchange, and `target_ctl connect` [target/README.md:22]. Utilizes RoCEv2 headers and maps DRAM or GPU HBM buffers.
* **URMA / Ascend Backend**: Driven by `target_ctl prepare-urma INDEX QID ENDPOINT`. It exposes a CPU URMA device segment with token IDs, token values, and extent information for the AIV initiator [target/README.md:22, 48].

### Security of Key Files and Failure Recovery
* Endpoint files contain sensitive access keys (`rkey`), UDMA token values, and direct RDMA memory addresses. Consequently, `target_ctl` creates these files with strict permissions (`0600`) using `O_CREAT | O_EXCL` flags [target/target_ctl.c:42].
* These files must be transferred across a controlled, secure channel between hosts [target/README.md:34].
* If an endpoint write fails after a queue has been successfully prepared in the kernel, the target must be stopped using `target_ctl stop` and re-initialized prior to retrying [target/README.md:38, 48, 50].

```
Title: "Security Boundary and Endpoint File Exchange Flow"

[mflashkv_target.ko] -->|ioctl MFLASHKV_PREPARE| [target_ctl.c:target_ioctl]
[target_ctl.c:target_ioctl] -->|O_CREAT O_EXCL mode 0600| [EndpointFile.bin]
[EndpointFile.bin] -->|Secure Channel Transfer| [InitiatorHost]
[InitiatorHost] -->|Read Peer Metadata| [target_ctl.c:main]
[target_ctl.c:main] -->|ioctl MFLASHKV_CONNECT| [mflashkv_target.ko]
```

Sources: `target/target_ctl.c`, `target/README.md`, `include/mflashkv/target_uapi.h`

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ascend/block_io.hpp](examples/ascend/block_io.hpp)
- [examples/cuda/common.hpp](examples/cuda/common.hpp)

</details>



The `examples/` directory provides verification binaries and reference usage patterns demonstrating how host applications construct, submit, and complete direct 4 KiB NVMe block I/O operations using the MFlashKV public API. These binaries function as end-to-end integration tests for both CUDA and Ascend hardware backends, validating device-side queue protocols, buffer registration, and asynchronous execution pipelines.

Sources: `examples/cuda/common.hpp:1-120`, `examples/ascend/block_io.hpp:1-139`

```mermaid
graph TD
    sub5[""VerificationBinaries""]
    sub5 -->|CUDA| node1[""Session_examples_cuda_common_hpp""]
    sub5 -->|Ascend| node2[""run_block_io_examples_ascend_block_io_hpp""]
    node1 -->|Registers| node3[""register_buffer_include_mflashkv_cuda_hpp""]
    node1 -->|Captures| node4[""run_graph_examples_cuda_common_hpp""]
    node2 -->|Allocates| node5[""aclshmem_malloc_examples_ascend_block_io_hpp""]
    node2 -->|Transfers| node6[""transfer_examples_ascend_block_io_hpp""]
```
Sources: `examples/cuda/common.hpp:31-98`, `examples/ascend/block_io.hpp:38-136`

---

## 6.1 CUDA Examples

The CUDA verification examples (`examples/cuda/common.hpp`, `read.cc`, and `write.cc`) illustrate the complete lifecycle of a host-driven GPU direct I/O session. The common session manager (`example::Session`) handles context creation via `mflashkv::cuda::create_context`, remote endpoint file exchange, GPU buffer registration using `mflashkv::cuda::register_buffer`, and CUDA Graph capture [examples/cuda/common.hpp:31-118](). 

By wrapping batch submission inside a CUDA Graph (`cudaStreamBeginCapture` and `cudaStreamEndCapture`), applications can amortize host launch overheads and replay pre-compiled WQE submission graphs across multiple iterations [examples/cuda/common.hpp:85-98]().

For deep technical details, implementation specifics, and execution workflows, see [CUDA Examples](#6.1).

Sources: `examples/cuda/common.hpp:1-120`

---

## 6.2 Ascend Examples

The Ascend verification examples (`examples/ascend/block_io.hpp`, `read.cc`, and `write.cc`) demonstrate host-orchestrated block I/O using Ascend compute streams and ACLSHMEM symmetric memory allocation [examples/ascend/block_io.hpp:82-136](). The `run_block_io` function initializes ACL, sets up symmetric HBM segments with `aclshmem_malloc`, and opens an URMA-backed link via `mflashkv::ascend::open_link` [examples/ascend/block_io.hpp:91-108]().

The core transaction helper (`transfer`) constructs host batch structures, copies them to device memory with `aclrtMemcpy`, and drives execution using `mflashkv::ascend::submit_batches` and `finish_batches` over an `aclrtStream` [examples/ascend/block_io.hpp:38-80]().

For complete architecture details, URMA wire format integration, and AIV kernel scheduling, see [Ascend Examples](#6.2).

Sources: `examples/ascend/block_io.hpp:1-139`

---

# Page: CUDA Examples

# CUDA Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cuda/common.hpp](examples/cuda/common.hpp)
- [examples/cuda/read.cc](examples/cuda/read.cc)
- [examples/cuda/write.cc](examples/cuda/write.cc)

</details>



## Purpose and Scope
This section details the CUDA example binaries located in `examples/cuda/`, which demonstrate how host code drives direct 4 KiB NVMe block I/O over RDMA using the `mflashkv::cuda` API. Specifically, this page covers `common.hpp`, `read.cc`, and `write.cc`, illustrating patterns for CUDA Graph capture, remote endpoint exchange, GPU memory buffer registration, and result verification.

Sources: `[examples/cuda/common.hpp:1-119]()`, `[examples/cuda/read.cc:1-28]`, `[examples/cuda/write.cc:1-33]()`

---

## Shared Session Infrastructure (`common.hpp`)

The `example::Session` structure encapsulates all lifecycle management tasks required to execute a block I/O operation on the GPU, including context initialization, link activation, buffer registration, and stream capture preparation.

```
+---------------------------------------------------------------------------------+
|                       Session Initialization & Setup                            |
+---------------------------------------------------------------------------------+
| parse argv -> io::create_context() -> io::prepare_link() -> save target.bin     |
|          |                                                                      |
|          +---> activate_link() -> cudaMalloc() -> io::register_buffer()         |
+---------------------------------------------------------------------------------+
```
Sources: `[examples/cuda/common.hpp:31-83]()`

### Key Fields and Initialization
* **`Session::Input`**: Packs the `IoRequest`, `count`, `IoStatus` result, and `IoBatch` descriptor into a unified structure destined for device memory (`[examples/cuda/common.hpp:33-38]()`).
* **`Session::open(char** argv)`**: Parses arguments (`RUN_DIRECTORY`, `GPU`, `HCA`, `GID_INDEX`, `BLOCK_ID`), creates an `io::IoContext`, loads the remote target endpoint from `<RUN_DIRECTORY>/target.bin`, prepares the link via `io::prepare_link()`, writes the peer representation to `peer.bin`, and activates the link once the target acknowledges connection (`[examples/cuda/common.hpp:50-73]()`).
* **Buffer Registration**: Allocates a 4 KiB block (`kBlockBytes`) in GPU memory via `cudaMalloc` and registers it with the RDMA transport layer using `io::register_buffer()` to obtain an lkey for direct DMA transfers (`[examples/cuda/common.hpp:75-78]()`).

Sources: `[examples/cuda/common.hpp:31-84]()`

---

## Read Workflow (`read.cc`)

The read example retrieves a 4 KiB block from a specified block ID on the NVMe SSD target, copying the resulting block into host-accessible storage or writing it directly to a local binary file.

```
+---------------------------------------------------------------------------------+
|                              Read Operation Flow                                |
+---------------------------------------------------------------------------------+
| main() -> Session::open() -> Session::run_graph(Operation::Read)                |
|          |                                                                      |
|          +---> cudaMemcpy(page -> host_block) -> save("block.bin")              |
+---------------------------------------------------------------------------------+
```
Sources: `[examples/cuda/read.cc:1-27]()`, `[examples/cuda/common.hpp:85-98]()`

### Execution steps in `read.cc`:
1. Validates input arguments (`RUN_DIRECTORY`, `GPU`, `HCA`, `GID_INDEX`, `BLOCK_ID`) (`[examples/cuda/read.cc:5-9]()`).
2. Opens the session and invokes `run_graph` with a lambda function that submits a `Read` batch using `mflashkv::cuda::submit_batches()` and finishes it using `mflashkv::cuda::finish_batches()` (`[examples/cuda/read.cc:14-17]()`).
3. Copies the populated block from GPU memory (`session.page`) back to host memory and saves it to `<RUN_DIRECTORY>/block.bin` (`[examples/cuda/read.cc:19-21]()`).

Sources: `[examples/cuda/read.cc:1-27]()`

---

## Write Workflow (`write.cc`)

The write example reads a local 4 KiB source file (`INPUT_FILE`), uploads its contents to GPU memory, and issues a `Write` command to push the block directly to the NVMe storage target over RDMA.

```
+---------------------------------------------------------------------------------+
|                              Write Operation Flow                               |
+---------------------------------------------------------------------------------+
| main() -> validate INPUT_FILE (4096 bytes) -> Session::open()                   |
|          |                                                                      |
|          +---> cudaMemcpyAsync(host_block -> session.page)                      |
|          |                                                                      |
|          +---> Session::run_graph(Operation::Write)                             |
+---------------------------------------------------------------------------------+
```
Sources: `[examples/cuda/write.cc:1-33]()`, `[examples/cuda/common.hpp:85-98]()`

### Execution steps in `write.cc`:
1. Validates that `INPUT_FILE` contains precisely 4,096 bytes (`[examples/cuda/write.cc:13-19]()`).
2. Opens the session, copying the input file block data asynchronously into the registered GPU buffer (`session.page`) (`[examples/cuda/write.cc:21-23]()`).
3. Invokes `run_graph` using `Operation::Write` to execute the submission and completion batch workflow (`[examples/cuda/write.cc:24-27]()`).

Sources: `[examples/cuda/write.cc:1-33]()`

---

## CUDA Graph Capture and Replay Integration

To minimize host CPU overhead and latency, `Session::run_graph` wraps the I/O submission logic inside a CUDA Graph capture block.

```
+---------------------------------------------------------------------------------+
|                       CUDA Graph Capture & Replay Flow                          |
+---------------------------------------------------------------------------------+
| cudaStreamBeginCapture() -> enqueue(&device->batch, stream)                     |
|          |                                                                      |
|          +---> cudaStreamEndCapture() -> cudaGraphInstantiate()                 |
|          |                                                                      |
|          +---> cudaGraphLaunch() -> cudaMemcpyAsync(result)                     |
|          |                                                                      |
|          +---> cudaStreamSynchronize() -> Verify IoCode::Success                |
+---------------------------------------------------------------------------------+
```
Sources: `[examples/cuda/common.hpp:85-98]()`

### Graph Execution Mechanics
* **Capture Initiation**: `cudaStreamBeginCapture()` starts stream capture under `cudaStreamCaptureModeThreadLocal` (`[examples/cuda/common.hpp:86]()`).
* **Enqueue Callback**: The provided enqueue closure invokes backend routines like `mflashkv::cuda::submit_batches()` and `mflashkv::cuda::finish_batches()` (`[examples/cuda/common.hpp:87]()`, `[examples/cuda/read.cc:14-17]()`).
* **Instantiation and Launch**: The captured graph is finalized with `cudaStreamEndCapture()`, instantiated into a `cudaGraphExec_t` via `cudaGraphInstantiate()`, and launched asynchronously (`[examples/cuda/common.hpp:88-92]()`).
* **Status Verification**: Results are copied back to host memory, synchronized, and checked to ensure `IoCode::Success` (`[examples/cuda/common.hpp:93-98]()`).

Sources: `[examples/cuda/common.hpp:85-118]()`

---

# Page: Ascend Examples

# Ascend Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ascend/block_io.hpp](examples/ascend/block_io.hpp)
- [examples/ascend/read.cc](examples/ascend/read.cc)
- [examples/ascend/write.cc](examples/ascend/write.cc)

</details>



## Purpose and Scope

This page documents the Ascend example binaries located in `examples/ascend/`, specifically `read.cc`, `write.cc`, and their shared implementation header `block_io.hpp`. These examples demonstrate how to initialize ACL (Ascend Computing Language) and ACLSHMEM for symmetric HBM allocation, open an `ascend::IoLink`, upload block I/O batch descriptors to device memory, and drive AIV (AI Vector Engine) batch submission and completion over UDMA.

---

## 1. Example Entry Points: Read and Write Binaries

The Ascend frontend provides two distinct command-line binaries for executing direct block I/O operations:
- `examples/ascend/read.cc`: Invokes `run_block_io()` with `mflashkv::Operation::Read` [examples/ascend/read.cc:1-6]().
- `examples/ascend/write.cc`: Invokes `run_block_io()` with `mflashkv::Operation::Write` [examples/ascend/write.cc:1-6]().

Both binaries rely on `examples/ascend/block_io.hpp` to parse command-line arguments, manage runtime contexts, and handle host-device communication.

Sources: [examples/ascend/read.cc:1-6](), [examples/ascend/write.cc:1-6]()

---

## 2. ACLSHMEM Symmetric HBM Allocation and Initialization

The core execution orchestrator is `run_block_io()` [examples/ascend/block_io.hpp:82-136](). It expects a specific 9-parameter command-line signature: `RANK`, `DEVICE`, `BOOTSTRAP_URI`, `ENDPOINT`, `CPU_UDMA`, `PHYSICAL_DEVICE`, `NPU_EID`, `BLOCK`, and `FILE`.

### Initialization Sequence
1. **ACL Context & Stream:** Initializes the Ascend runtime using `aclInit()`, sets the active device via `aclrtSetDevice()`, and creates an execution stream (`aclrtCreateStream()`) [examples/ascend/block_io.hpp:91-94]().
2. **ACLSHMEM Symmetric Context:** Configures an `aclshmemx_init_attr_t` structure specifying 2 PEs (`n_pes = 2`), local memory size of 16 MiB (`local_mem_size = 16u << 20`), and sets the data operation engine type to `ACLSHMEM_DATA_OP_UDMA` [examples/ascend/block_io.hpp:96-105]().
3. **Symmetric Allocation:** Allocates symmetric HBM buffers using `aclshmem_malloc()` for both the link storage bytes (`ascend::link_storage_bytes()`) and the `BatchStorage` payload [examples/ascend/block_io.hpp:107-108]().

```
+-----------------------------------------------------------------+
|                       run_block_io()                            |
|                                                                 |
|  aclInit() -> aclrtSetDevice() -> aclrtCreateStream()           |
|                                                                 |
|  aclshmemx_init_attr_t attr {                                   |
|    .my_pe = rank,                                               |
|    .n_pes = 2,                                                  |
|    .local_mem_size = 16 MiB,                                    |
|    .data_op_engine_type = ACLSHMEM_DATA_OP_UDMA                 |
|  }                                                              |
|                                                                 |
|  aclshmemx_init_attr(ACLSHMEMX_INIT_WITH_DEFAULT, &attr)        |
|                                                                 |
|  void* storage = aclshmem_malloc(ascend::link_storage_bytes())  |
|  BatchStorage* device = aclshmem_malloc(sizeof(BatchStorage))   |
+-----------------------------------------------------------------+
```
Sources: [examples/ascend/block_io.hpp:82-136]()

---

## 3. Transfer Lifecycle and AIV Batch Submission

Once symmetric memory is established, rank 0 executes the `transfer()` function [examples/ascend/block_io.hpp:38-80]() to perform the block I/O request.

### `BatchStorage` Layout
The `BatchStorage` structure bundles all necessary metadata and page buffers into a single device-accessible block:
- `mflashkv::IoBatch batch`: Links the device request pointer and result status [examples/ascend/block_io.hpp:31]().
- `mflashkv::IoRequest request`: Specifies target block number, buffer address, and flags [examples/ascend/block_io.hpp:32]().
- `mflashkv::IoStatus result`: Receives completion status and NVMe status codes [examples/ascend/block_io.hpp:33]().
- `uint8_t page[mflashkv::kBlockBytes]`: 4 KiB aligned payload buffer [examples/ascend/block_io.hpp:35]().

### Transfer Execution Steps
1. **Endpoint Loading:** Reads the `mflashkv_urma_endpoint` structure from disk [examples/ascend/block_io.hpp:42-44]().
2. **Write Payload Loading:** If operating in `Operation::Write` mode, exactly 4 KiB is read from the input file into `host.page` [examples/ascend/block_io.hpp:53-57]().
3. **Link Opening:** Calls `ascend::open_link()` with parsed options, endpoint descriptor, and symmetric storage [examples/ascend/block_io.hpp:59-60]().
4. **Host-to-Device Upload:** Populates the `BatchStorage` descriptor on the host and copies it to device symmetric memory via `aclrtMemcpy()` [examples/ascend/block_io.hpp:61-64]().
5. **Batch Submission & Completion:** Submits the batch using `ascend::submit_batches()` and waits for completion using `ascend::finish_batches()` on the provided `aclrtStream` [examples/ascend/block_io.hpp:65-67]().
6. **Result Validation:** Downloads `BatchStorage` back to host memory, verifies `IoCode::Success`, and writes out the 4 KiB page if performing a Read operation [examples/ascend/block_io.hpp:69-79]().

Sources: [examples/ascend/block_io.hpp:30-80]()

---

## 4. Architecture and Code Flow Diagrams

### Diagram: Ascend Example Execution Flow
This diagram maps the natural language execution phases to the concrete code entities in `examples/ascend/block_io.hpp`.

```mermaid
graph TD
    A["CLI Invocation"] --> B["run_block_io()"]
    B --> C["aclshmemx_init_attr()"]
    C --> D["aclshmem_malloc() [storage & BatchStorage]"]
    D --> E["aclshmem_barrier_all()"]
    E --> F["transfer() [Rank 0 Only]"]
    
    F --> G["ascend::open_link()"]
    G --> H["aclrtMemcpy(HOST_TO_DEVICE)"]
    H --> I["ascend::submit_batches()"]
    I --> J["ascend::finish_batches()"]
    J --> K["aclrtSynchronizeStream()"]
    K --> L["ascend::close_link()"]
    L --> M["aclrtMemcpy(DEVICE_TO_HOST)"]
    M --> N["Verify IoStatus::Success"]

    Sources["Sources: examples/ascend/block_io.hpp:38-136"]
```
Sources: [examples/ascend/block_io.hpp:38-136]()

### Diagram: Data Structures and Memory Layout
Shows the interaction between host buffers, symmetric HBM storage, and the AIV execution pipeline.

```mermaid
graph LR
    subgraph Host_Memory
        HP["host.page (4 KiB)"]
        HB["host.batch / host.request"]
    end

    subgraph Symmetric_HBM_Device
        DS["BatchStorage* device"]
        DS_Batch["mflashkv::IoBatch batch"]
        DS_Req["mflashkv::IoRequest request"]
        DS_Res["mflashkv::IoStatus result"]
        DS_Page["page[4096]"]
    end

    HP -- "aclrtMemcpy" --> DS_Page
    HB -- "aclrtMemcpy" --> DS_Batch
    
    DS_Batch --> ascend_submit["ascend::submit_batches()"]
    ascend_submit --> aiv_engine["AIV UDMA Engine"]
    aiv_engine --> target_ssd["NVMe SSD Target"]

    Sources["Sources: examples/ascend/block_io.hpp:30-80"]
```
Sources: [examples/ascend/block_io.hpp:30-80]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API_IOLINK.md](API_IOLINK.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/ascend/queue_protocol.hpp](src/ascend/queue_protocol.hpp)

</details>



## Purpose and Scope

This glossary defines the core data structures, protocol primitives, hardware acceleration components, transport mechanisms, and host tools that comprise the MFlashKV codebase. Each entry details the technical role of the term within the system and references the specific files where it is implemented, initialized, or driven.

---

## 1. Core Data Structures and Protocol Primitives

### IoLink
An `IoLink` represents a dedicated bidirectional communication and queuing channel between an accelerator initiator (GPU or NPU) and a single NVMe I/O queue pair on the SSD target. It encapsulates device state, queue geometry, head/tail pointers, phase bits, and completion structures.
- **Implementation:** `include/mflashkv/cuda.hpp`, `include/mflashkv/ascend.hpp`, and `src/ascend/queue.hpp` [README.md:12-19]()

### IoBatch
An `IoBatch` groups a set of individual block I/O requests (`IoRequest` items) associated with a specific `IoLink`, along with a device-side count (`d_count`) and a parallel array of `IoStatus` result structures (`d_results`).
- **Implementation:** `include/mflashkv/batch.hpp` [API_IOLINK.md:13-20]()

### wave
A `wave` is a sub-batch of NVMe commands issued within the physical capacity limits (`depth`) of an NVMe Submission Queue. Because accelerator request batches can exceed the queue depth, MFlashKV breaks execution into discrete waves managed by `submit` and `finish` loops.
- **Implementation:** `src/ascend/queue_protocol.hpp:140-144` [src/ascend/queue_protocol.hpp:13-160]()

### CID (Command Identifier)
An integer tag assigned to each NVMe command in the Submission Queue. MFlashKV uses advancing CIDs (`nvme::advance_cid`) to track in-flight commands and map completion queue entries (CQEs) back to their original request slots via `nvme::cid_slot`.
- **Implementation:** `src/ascend/queue_protocol.hpp:35-58` [src/ascend/queue_protocol.hpp:13-160]()

### phase bit
A single-bit toggle stored in NVMe Completion Queue Entries (CQEs) and tracked in link state (`l->phase`). Because circular queues wrap around without clearing entries, the phase bit flips each time the queue head wraps, distinguishing CQEs from the current polling epoch versus stale ones from previous epochs.
- **Implementation:** `src/ascend/queue_protocol.hpp:83-86` [src/ascend/queue_protocol.hpp:13-160]()

### SQ/CQ (Submission Queue / Completion Queue)
Circular ring buffers defined by the NVMe specification. The Submission Queue (SQ) holds commands posted by the initiator, and the Completion Queue (CQ) receives completion notices written by the target controller.
- **Implementation:** `src/ascend/queue_protocol.hpp:46-52` [src/ascend/queue_protocol.hpp:13-160]()

### doorbell
Memory-mapped registers or doorbell structures (`l->doorbell`) written by the initiator to notify the target controller or NIC that new commands have been enqueued in the SQ or that completions have been processed on the CQ.
- **Implementation:** `src/ascend/queue_protocol.hpp:47-52` [src/ascend/queue_protocol.hpp:13-160]()

### WQE/CQE (Work Queue Element / Completion Queue Element)
Transport-level descriptors used by RDMA or UDMA network layers (Verbs/URMA). WQEs instruct the NIC to transmit commands/data, while CQEs report the completion status of network-layer transfers.
- **Implementation:** `API_IOLINK.md:25-34` [API_IOLINK.md:1-71]()

### DMA slot
Pre-allocated, fixed-size physical memory regions (or DMA buffer descriptors) on the target controller used to stage data payloads for direct DMA transfers between the network adapter and the NVMe controller or host/HBM memory.
- **Implementation:** `src/ascend/queue_protocol.hpp:36` [src/ascend/queue_protocol.hpp:13-160]()

### lkey (Local Key)
A memory protection key generated by the network interface card (NIC) registration subsystem (e.g., ibverbs memory region registration) that grants a CUDA memory allocation permission for RDMA data movement.
- **Implementation:** `API_IOLINK.md:42-43` [API_IOLINK.md:1-71]()

### ReadPolicy Fused / Pipelined
Defines how completion polling and data payload reading are ordered during read operations on CUDA links:
- `Fused` (default): Posts CQ polling and payload reads in a single NIC operation.
- `Pipelined`: Polls the CQ first, then fetches data pages for successful commands in windows.
- **Implementation:** `API_IOLINK.md:57-62` [API_IOLINK.md:1-71]()

Sources: `README.md`, `API_IOLINK.md`, `include/mflashkv/batch.hpp`, `src/ascend/queue_protocol.hpp`

---

## 2. Transport, Network, and Accelerator Subsystems

### UDMA (User Data Movement Accelerator)
A high-performance hardware DMA engine utilized on Huawei Ascend processors to transfer data between AI Vector Cores (AIV) and memory or network endpoints with minimal CPU involvement.
- **Implementation:** `README.md:16-17` [README.md:1-90]()

### URMA (User-mode RDMA)
Huawei's high-performance user-mode RDMA transport framework providing low-latency, kernel-bypass communication primitives for distributed and accelerated applications.
- **Implementation:** `README.md:36-37` [README.md:1-90]()

### jetty
A core transport abstraction in URMA representing a bidirectional communication endpoint combining send, receive, and read/write queue contexts.
- **Implementation:** `README.md:17` [README.md:1-90]()

### EID (Endpoint Identifier)
A network address identifier in URMA used to uniquely address communication nodes within a fabric.
- **Implementation:** `README.md:36` [README.md:1-90]()

### TPN (Transport Port Number)
A transport-layer port identifier utilized in networking and RDMA connections to route messages to specific queue pairs or endpoints.
- **Implementation:** `README.md:36-37` [README.md:1-90]()

### HCCP (Huawei Collective Communication Protocol)
Interconnect protocol stack and header set used by Huawei Ascend infrastructure for high-speed device-to-device and device-to-host communication.
- **Implementation:** `README.md:36` [README.md:1-90]()

### AIV (AI Vector Core)
The vector processing core on Huawei Ascend NPUs (such as Ascend 950) that executes kernel code, constructs UDMA work requests, and drives link queue protocols.
- **Implementation:** `README.md:7` [README.md:1-90]()

### DOCA GPUNetIO
NVIDIA DOCA software framework component enabling GPU threads (warps) to directly interact with RoCEv2 network adapters (NICs) via hardware work-request posting and CQ polling.
- **Implementation:** `README.md:16` [README.md:1-90]()

### GPUDirect RDMA
A technology allowing direct data transfers between GPU memory and third-party PCIe devices (like InfiniBand/RoCEv2 NICs or NVMe controllers) over the PCIe bus without staging data through host CPU memory.
- **Implementation:** `README.md:35` [README.md:1-90]()

### RoCEv2 (RDMA over Converged Ethernet Version 2)
An encapsulation of RDMA transport packets over UDP/IP (UDP port 4791), enabling high-performance RDMA over standard Ethernet infrastructure.
- **Implementation:** `README.md:16` [README.md:1-90]()

Sources: `README.md`

---

## 3. Hardware, System Identifiers, and Target Management

### BDF (Bus Device Function)
The standard PCI Express hierarchical address (`domain:bus:device.function`) used to uniquely identify hardware devices such as NVMe controllers and network interface cards.
- **Implementation:** `README.md:42` [README.md:1-90]()

### NSID (Namespace Identifier)
An integer ID assigned by an NVMe controller to a formatted logical block storage volume (namespace). MFlashKV I/O requests target specific block ranges within an NSID.
- **Implementation:** `src/ascend/queue_protocol.hpp:35-36` [src/ascend/queue_protocol.hpp:13-160]()

### LBA (Logical Block Address)
The logical addressing unit used by storage controllers to reference blocks of data. MFlashKV standardizes on 4 KiB block operations mapped across underlying LBA sectors.
- **Implementation:** `src/ascend/queue_protocol.hpp:29` [src/ascend/queue_protocol.hpp:13-160]()

### target_ctl
The command-line control utility (`target/target_ctl`) used on the SSD host to prepare controllers, manage endpoint connection files, and handle the handshake lifecycle with initiators.
- **Implementation:** `README.md:42-60` [README.md:1-90]()

### mflashkv_target.ko
The kernel module running on the SSD host that takes exclusive ownership of NVMe controllers, provisions direct I/O queues, manages DMA slots/HBM memory, and exposes control endpoints via `/dev/mflashkv_target`.
- **Implementation:** `README.md:23-24` [README.md:1-90]()

Sources: `README.md`, `src/ascend/queue_protocol.hpp`

---

## 4. Architecture-to-Code Mapping Diagrams

The following diagrams bridge natural language concepts to their concrete code entities within the MFlashKV codebase.

### Diagram 1: Connection and Link Architecture Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Link["IoLink Connection"]
        NL_Batch["IoBatch Request Group"]
        NL_TargetCtrl["target_ctl Utility"]
        NL_KernelMod["mflashkv_target.ko Module"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_CUDA_Link["mflashkv::cuda::IoLink"]:::code
        C_Ascend_Link["mflashkv::ascend::IoLink"]:::code
        C_Batch["mflashkv::IoBatch"]:::code
        C_TargetCtl["target/target_ctl"]:::code
        C_KernelMod["target/mflashkv_target.c"]:::code
    end

    NL_Link --> C_CUDA_Link
    NL_Link --> C_Ascend_Link
    NL_Batch --> C_Batch
    NL_TargetCtrl --> C_TargetCtl
    NL_KernelMod --> C_KernelMod

    classDef code font-family:monospace;
```
Sources: `README.md:12-42`, `API_IOLINK.md:1-20`

### Diagram 2: Protocol Wave and Execution Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Wave["Wave Scheduling"]
        NL_CID["Command Identifier CID"]
        NL_Phase["Phase Bit Tracking"]
        NL_Policy["Fused vs Pipelined ReadPolicy"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C_Publish["mflashkv::ascend::protocol::publish"]:::code
        C_Retire["mflashkv::ascend::protocol::retire"]:::code
        C_AdvCID["nvme::advance_cid"]:::code
        C_Phase["Link::phase"]:::code
        C_PolicyEnum["mflashkv::cuda::ReadPolicy"]:::code
    end

    NL_Wave --> C_Publish
    NL_Wave --> C_Retire
    NL_CID --> C_AdvCID
    NL_Phase --> C_Phase
    NL_Policy --> C_PolicyEnum

    classDef code font-family:monospace;
```
Sources: `API_IOLINK.md:57-62`, `src/ascend/queue_protocol.hpp:26-127`