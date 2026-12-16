<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MFlashKV · page 3 CUDA Initiator Backend · fetched 2026-12-14 -->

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

