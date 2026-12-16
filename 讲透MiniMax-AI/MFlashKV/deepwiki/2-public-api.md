<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MFlashKV · page 2 Public API · fetched 2026-12-14 -->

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

