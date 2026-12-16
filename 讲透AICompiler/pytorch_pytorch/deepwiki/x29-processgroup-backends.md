<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page ProcessGroup Backends · fetched 2026-11-17 -->

# ProcessGroup Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/distributed.md](docs/source/distributed.md)
- [test/cpp/c10d/ProcessGroupGlooTest.cpp](test/cpp/c10d/ProcessGroupGlooTest.cpp)
- [test/cpp/c10d/ProcessGroupNCCLTest.cpp](test/cpp/c10d/ProcessGroupNCCLTest.cpp)
- [test/distributed/c10d_backend_common.py](test/distributed/c10d_backend_common.py)
- [test/distributed/checkpoint/_experimental/test_checkpointer.py](test/distributed/checkpoint/_experimental/test_checkpointer.py)
- [test/distributed/checkpoint/test_async_process_executor.py](test/distributed/checkpoint/test_async_process_executor.py)
- [test/distributed/fsdp/test_fsdp_unshard_params.py](test/distributed/fsdp/test_fsdp_unshard_params.py)
- [test/distributed/tensor/debug/test_comm_mode.py](test/distributed/tensor/debug/test_comm_mode.py)
- [test/distributed/tensor/test_dtensor_compile.py](test/distributed/tensor/test_dtensor_compile.py)
- [test/distributed/test_c10d_collectives.py](test/distributed/test_c10d_collectives.py)
- [test/distributed/test_c10d_common.py](test/distributed/test_c10d_common.py)
- [test/distributed/test_c10d_gloo.py](test/distributed/test_c10d_gloo.py)
- [test/distributed/test_c10d_nccl.py](test/distributed/test_c10d_nccl.py)
- [test/distributed/test_c10d_nccl2.py](test/distributed/test_c10d_nccl2.py)
- [test/distributed/test_c10d_ops_nccl.py](test/distributed/test_c10d_ops_nccl.py)
- [test/distributed/test_c10d_process_group.py](test/distributed/test_c10d_process_group.py)
- [test/distributed/test_c10d_torchcomms.py](test/distributed/test_c10d_torchcomms.py)
- [test/distributed/test_c10d_ucc.py](test/distributed/test_c10d_ucc.py)
- [test/distributed/test_fake_pg.py](test/distributed/test_fake_pg.py)
- [torch/_C/_distributed_c10d.pyi](torch/_C/_distributed_c10d.pyi)
- [torch/csrc/distributed/c10d/Backend.hpp](torch/csrc/distributed/c10d/Backend.hpp)
- [torch/csrc/distributed/c10d/FakeProcessGroup.hpp](torch/csrc/distributed/c10d/FakeProcessGroup.hpp)
- [torch/csrc/distributed/c10d/Ops.cpp](torch/csrc/distributed/c10d/Ops.cpp)
- [torch/csrc/distributed/c10d/ProcessGroup.cpp](torch/csrc/distributed/c10d/ProcessGroup.cpp)
- [torch/csrc/distributed/c10d/ProcessGroup.hpp](torch/csrc/distributed/c10d/ProcessGroup.hpp)
- [torch/csrc/distributed/c10d/ProcessGroupGloo.cpp](torch/csrc/distributed/c10d/ProcessGroupGloo.cpp)
- [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp](torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp)
- [torch/csrc/distributed/c10d/ProcessGroupNCCL.hpp](torch/csrc/distributed/c10d/ProcessGroupNCCL.hpp)
- [torch/csrc/distributed/c10d/ProcessGroupUCC.cpp](torch/csrc/distributed/c10d/ProcessGroupUCC.cpp)
- [torch/csrc/distributed/c10d/ProcessGroupUCC.hpp](torch/csrc/distributed/c10d/ProcessGroupUCC.hpp)
- [torch/csrc/distributed/c10d/Utils.hpp](torch/csrc/distributed/c10d/Utils.hpp)
- [torch/csrc/distributed/c10d/Work.cpp](torch/csrc/distributed/c10d/Work.cpp)
- [torch/csrc/distributed/c10d/Work.hpp](torch/csrc/distributed/c10d/Work.hpp)
- [torch/csrc/distributed/c10d/init.cpp](torch/csrc/distributed/c10d/init.cpp)
- [torch/csrc/distributed/c10d/nccl2/NCCLBootstrap.cpp](torch/csrc/distributed/c10d/nccl2/NCCLBootstrap.cpp)
- [torch/csrc/distributed/c10d/nccl2/NCCLBootstrap.hpp](torch/csrc/distributed/c10d/nccl2/NCCLBootstrap.hpp)
- [torch/csrc/distributed/c10d/nccl2/NcclApi.cpp](torch/csrc/distributed/c10d/nccl2/NcclApi.cpp)
- [torch/csrc/distributed/c10d/nccl2/NcclApi.hpp](torch/csrc/distributed/c10d/nccl2/NcclApi.hpp)
- [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.cpp](torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.cpp)
- [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp](torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp)
- [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp](torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp)
- [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLUtils.cpp](torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLUtils.cpp)
- [torch/csrc/distributed/c10d/nccl2/ReconfigureNCCL.cpp](torch/csrc/distributed/c10d/nccl2/ReconfigureNCCL.cpp)
- [torch/csrc/distributed/c10d/nccl2/WorkNCCL.cpp](torch/csrc/distributed/c10d/nccl2/WorkNCCL.cpp)
- [torch/csrc/distributed/c10d/nccl2/WorkNCCL.hpp](torch/csrc/distributed/c10d/nccl2/WorkNCCL.hpp)
- [torch/distributed/distributed_c10d.py](torch/distributed/distributed_c10d.py)
- [torch/distributed/tensor/debug/_comm_mode.py](torch/distributed/tensor/debug/_comm_mode.py)

</details>



## Purpose and Scope

This page details the backend implementations and abstraction layer for PyTorch's `c10d` distributed collective communication library. The `ProcessGroup` abstraction defines the core interface for distributed coordination and collective primitives (e.g., `allreduce`, `broadcast`, `allgather`, `reduce_scatter`). This page covers concrete backend implementations—specifically emphasizing the modern `nccl2` backend (`c10d::nccl2::ProcessGroupNCCL`), Gloo, MPI, UCC, FakeProcessGroup, and TorchComms integrations—as well as asynchronous work objects (`Work`, `WorkNCCL`, `CompletedWork`), communication options, network reconfiguration/fault tolerance, and the `init_process_group` initialization flow.

---

## ProcessGroup Abstraction and Core Interface

### Interface Definition

The `ProcessGroup` class in C++ (exposed via Python in `torch.distributed`) is the abstract base class governing distributed communication state and process topologies (`rank`, `size`, `group_name`) [torch/csrc/distributed/c10d/ProcessGroup.hpp](). Concrete backends inherit from the C++ `Backend` subclass (`c10d::Backend`) to implement collective operations [torch/csrc/distributed/c10d/Backend.hpp:37-60](). 

The `Backend::Options` struct configures basic backend settings like operation timeouts, group names, global ranks, and experimental flags such as `enable_reconfigure` and `use_pg_for_symm_mem_rendezvous` [torch/csrc/distributed/c10d/Backend.hpp:83-130](). Feature macros like `C10D_BACKEND_HAS_RECONFIGURE`, `C10D_BACKEND_HAS_WINDOW`, and `C10D_BACKEND_HAS_HOOKS` allow downstream backends to cleanly guard optional advanced features [torch/csrc/distributed/c10d/Backend.hpp:21-35]().

```mermaid
classDiagram
    class ProcessGroup {
        <<abstract>>
        +int rank()
        +int size()
        +string get_backend_name()
    }
    
    class Backend {
        <<abstract>>
        +Work broadcast(tensors, opts)
        +Work allreduce(tensors, opts)
        +Work allgather(outputTensors, inputTensors, opts)
        +Work reduce_scatter(outputTensor, inputTensors, opts)
        +Work barrier(opts)
    }
    
    class ProcessGroupNCCL {
        +ncclComm_t nccl_comm_
        +std::shared_ptr<NcclApi> nccl_api_
        +Work allreduce(tensors, opts)
        +void syncStream(device, event, stream)
    }
    
    class ProcessGroupGloo {
        +gloo::Context context
        +Work allreduce(tensors, opts)
    }
    
    class FakeProcessGroup {
        +Work allreduce(tensors, opts)
    }
    
    ProcessGroup <|-- Backend
    Backend <|-- ProcessGroupNCCL
    Backend <|-- ProcessGroupGloo
    ProcessGroup <|-- FakeProcessGroup
```
*Figure 1: Code entity hierarchy bridging `ProcessGroup` and its backend implementations.*

**Sources:**  
[torch/csrc/distributed/c10d/ProcessGroup.hpp]()  
[torch/csrc/distributed/c10d/Backend.hpp:21-130]()  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp:119-170]()  

---

### Options Classes for Collectives

Each collective invocation accepts a strongly-typed options object configured on the host before dispatching to the underlying backend engine:

| Options Class | Purpose | Key Fields |
|--------------|---------|------------|
| `AllreduceOptions` | Configures allreduce operations | `reduceOp`, `timeout`, `asyncOp`, `sparseIndices` [torch/_C/_distributed_c10d.pyi:170-178]() |
| `BroadcastOptions` | Configures broadcast operations | `rootRank`, `rootTensor`, `timeout`, `asyncOp` [torch/_C/_distributed_c10d.pyi:167-171]() |
| `ReduceOptions` | Configures point-to-root reduction | `reduceOp`, `rootRank`, `rootTensor`, `timeout`, `asyncOp` [torch/_C/_distributed_c10d.pyi:181-187]() |
| `AllgatherOptions` | Configures all-gather operations | `timeout`, `asyncOp` [torch/_C/_distributed_c10d.pyi:188-191]() |
| `BarrierOptions` | Configures barrier synchronization | `timeout`, `asyncOp` (inherited) |

**Sources:**  
[torch/_C/_distributed_c10d.pyi:167-200]()  
[torch/distributed/distributed_c10d.py:44-62]()

---

## Backend Implementations

### NCCL and the Modern `nccl2` Backend (`ProcessGroupNCCL`)

The `nccl2` backend (`c10d::nccl2::ProcessGroupNCCL`) is the in-tree refactored NCCL communication engine [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp:3-10](). It bypasses external wrapper layers and interacts directly with `ncclComm_t` and `NcclApi` [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp:43-44]().

```mermaid
graph TB
    subgraph "Python API Space"
        Init["dist.init_process_group(backend='nccl2')"]
        DistCall["dist.all_reduce(tensor, op=ReduceOp.SUM)"]
    end

    subgraph "C++ Code Entity Space"
        PGNCCL["c10d::nccl2::ProcessGroupNCCL"]
        BackendBase["c10d::Backend"]
        NcclApi["c10d::nccl2::NcclApi"]
        WorkNCCL["c10d::nccl2::WorkNCCL"]
        NCCLComm["ncclComm_t"]
    end

    Init --> PGNCCL
    DistCall --> PGNCCL
    PGNCCL -- "inherits" --> BackendBase
    PGNCCL --> NcclApi
    PGNCCL --> WorkNCCL
    PGNCCL --> NCCLComm
```
*Figure 2: Natural language to code entity mapping for the `nccl2` backend.*

#### Key Implementation Details

- **Lazy & Explicit Initialization**: Communicator bootstrap happens either lazily upon device binding or explicitly via configuration [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp:125-131](). When `enable_reconfigure` is set, `reconfigure()` manages rank adjustments [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:171-176]().
- **Stream Synchronization (`syncStream`)**: Ensures that NCCL execution streams wait for pending user-stream tensor allocations before launching kernels, while recording streams via `CUDACachingAllocator::recordStream` to prevent premature garbage collection [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:166-184]().
- **Reduction Operators & `PREMUL_SUM`**: Maps standard PyTorch `ReduceOp` enum values to `ncclRedOp_t` [torch/csrc/distributed/c10d/ProcessGroupNCCL.cpp:46-52](). Supports specialized scaling factors through `ncclRedOpCreatePreMulSum` [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLUtils.cpp:90-110]().

**Sources:**  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.hpp:1-173]()  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.cpp:1-210]()  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLUtils.cpp:1-157]()  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:113-178]()

---

### Gloo Backend (`ProcessGroupGloo`)

The Gloo backend (`c10d::ProcessGroupGloo`) provides fallback communication over TCP/sockets or shared memory for CPU tensors, and stages CUDA tensors through host memory when necessary [torch/csrc/distributed/c10d/init.cpp:27-30]().

**Sources:**  
[torch/csrc/distributed/c10d/init.cpp:27-30]()  

---

### MPI, UCC, FakeProcessGroup, and TorchComms

- **MPI Backend**: Wraps standard MPI environments for cluster-wide communications [torch/csrc/distributed/c10d/init.cpp:47-49]().
- **UCC Backend**: Implements Unified Collective Communications primitives [torch/csrc/distributed/c10d/init.cpp:51-53]().
- **FakeProcessGroup**: Simulates distributed topologies locally without actual network sockets, used extensively in compiler testing and `DTensor` tracing [torch/csrc/distributed/c10d/FakeProcessGroup.hpp]().
- **TorchComms Integration**: The Python layer provides `_use_torchcomms_enabled()` and `_is_torchcomms_backend()` to check if modular communication backends from `torchcomms` should handle specific backend strings, falling back to standard `ProcessGroup` implementations for custom c10d plugins (e.g., `mooncake` or `ucc`) [torch/distributed/distributed_c10d.py:228-247]().

**Sources:**  
[torch/distributed/distributed_c10d.py:228-247]()  
[torch/csrc/distributed/c10d/init.cpp:47-53]()  
[torch/csrc/distributed/c10d/FakeProcessGroup.hpp]()

---

## Asynchronous Work Objects

Collective methods return an intrusive pointer to a `Work` object [torch/_C/_distributed_c10d.pyi:250-270](). For NCCL, this returns `WorkNCCL` [torch/csrc/distributed/c10d/nccl2/WorkNCCL.hpp](), which coordinates asynchronous GPU events, child works in coalescing mode [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:100-110](), and tensor lifecycle safety. Additionally, trivial completions (such as empty coalescing windows) utilize `CompletedWork` [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:78-98]().

| Method | Role in `Work` / `WorkNCCL` |
|--------|-----------------------------|
| `isCompleted()` | Queries whether the underlying asynchronous tasks have finished [torch/_C/_distributed_c10d.pyi:253]() |
| `isSuccess()` | Returns `true` if execution completed without error [torch/_C/_distributed_c10d.pyi:254]() |
| `wait(timeout)` | Blocks execution until completion or timeout expiration [torch/_C/_distributed_c10d.pyi:255-258]() |
| `result()` | Retrieves output tensors produced by the collective [torch/_C/_distributed_c10d.pyi:261]() |
| `synchronize()` | Synchronizes device streams associated with the work item [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:91-91]() |

**Sources:**  
[torch/_C/_distributed_c10d.pyi:250-270]()  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:78-98]()

---

## Reconfiguration and Fault Tolerance

Modern distributed backends (such as `nccl2` on NCCL 2.28+) support dynamic rank reconfigurations and error containment [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:139-145](). 

- **Watchdog Threads**: Continuously monitor communicator health, querying asynchronous errors via `commGetAsyncError` [torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.cpp:56-80]().
- **Ephemeral Timeouts**: Allow adjusting operational timeouts dynamically without rebuilding the entire process group (`_add_ephemeral_timeout_for_all_pgs`) [test/distributed/test_c10d_nccl2.py:184-192]().

**Sources:**  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCL.cpp:56-84]()  
[torch/csrc/distributed/c10d/nccl2/ProcessGroupNCCLBackend.cpp:139-145]()  
[test/distributed/test_c10d_nccl2.py:184-192]()

---

## Initialization Path (`init_process_group`)

The initialization of process groups is orchestrated through `init_process_group` in Python, bridging rendezvous configuration, store establishment, and C++ backend binding [torch/distributed/distributed_c10d.py:134-134]().

```mermaid
graph LR
    Call["dist.init_process_group(backend, rank, world_size, init_method)"] --> Rend["rendezvous(init_method)"]
    Rend --> Store["c10d::Store Creation (TCPStore/FileStore)"]
    Store --> Resolve["_resolve_process_group(backend)"]
    Resolve --> Register["_register_process_group(...)"]
    Register --> DefaultGroup["GroupMember.WORLD Assignment"]
```
*Figure 3: Initialization flow for `init_process_group`.*

### Initialization Steps
1. **Rendezvous Parsing**: Parses environment variables (`env://`) or custom URLs to establish connection parameters [test/distributed/test_c10d_nccl.py:145-217]().
2. **Store Initialization**: Creates a shared `Store` (e.g., `TCPStore`) for rank coordination [torch/csrc/distributed/c10d/init.cpp:4-10]().
3. **Backend Resolution & Registration**: Maps the backend string (e.g., `"nccl2"`, `"gloo"`) to its C++ implementation class and registers it globally [torch/distributed/distributed_c10d.py:38-43]().

**Sources:**  
[torch/distributed/distributed_c10d.py:134-187]()  
[torch/csrc/distributed/c10d/init.cpp:1-60]()  
[test/distributed/test_c10d_nccl.py:145-217]()

---

