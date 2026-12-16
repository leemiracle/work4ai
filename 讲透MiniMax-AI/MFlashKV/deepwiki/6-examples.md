<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MFlashKV · page 6 Examples · fetched 2026-12-14 -->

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

