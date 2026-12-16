<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MFlashKV · page 4 Ascend Initiator Backend · fetched 2026-12-14 -->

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

