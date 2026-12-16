<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page Remote and Distributed Backends · fetched 2026-11-19 -->

# Remote and Distributed Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-alloc.h](ggml/include/ggml-alloc.h)
- [ggml/include/ggml-backend.h](ggml/include/ggml-backend.h)
- [ggml/include/ggml-rpc.h](ggml/include/ggml-rpc.h)
- [ggml/src/ggml-alloc.c](ggml/src/ggml-alloc.c)
- [ggml/src/ggml-backend-impl.h](ggml/src/ggml-backend-impl.h)
- [ggml/src/ggml-backend-meta.cpp](ggml/src/ggml-backend-meta.cpp)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [ggml/src/ggml-rpc/CMakeLists.txt](ggml/src/ggml-rpc/CMakeLists.txt)
- [ggml/src/ggml-rpc/ggml-rpc.cpp](ggml/src/ggml-rpc/ggml-rpc.cpp)
- [ggml/src/ggml-rpc/transport-apple.cpp](ggml/src/ggml-rpc/transport-apple.cpp)
- [ggml/src/ggml-rpc/transport-apple.h](ggml/src/ggml-rpc/transport-apple.h)
- [ggml/src/ggml-rpc/transport.cpp](ggml/src/ggml-rpc/transport.cpp)
- [ggml/src/ggml-rpc/transport.h](ggml/src/ggml-rpc/transport.h)

</details>



## Purpose and Scope
This page documents the remote and distributed computation architecture provided by `ggml` and utilized by `whisper.cpp`. This subsystem enables scaling inference workloads beyond a single host or local hardware accelerator. It covers the **RPC backend** (`ggml-rpc`) for executing computation on remote server nodes, the **Meta backend** (`ggml-backend-meta`) for orchestrating tensor parallelism across multiple devices or nodes, and the **paravirtualized/hardware transports** (including TCP, Linux InfiniBand/RoCE, and Apple RDMA-over-Thunderbolt) used to transport tensor data across machines and virtualized environments [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-backend-meta.cpp:1-83](), [ggml/src/ggml-rpc/transport.cpp:1-125]().

Sources: [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-backend-meta.cpp:1-83](), [ggml/src/ggml-rpc/transport.cpp:1-125]()

---

## 1. The RPC Backend (`ggml-rpc`)

The RPC backend implements a client-server proxy pattern over the standard `ggml_backend_t` interface. This allows a local `whisper.cpp` client instance to offload tensor memory allocation, buffer management, and graph computation to one or more remote servers over a network socket [ggml/include/ggml-rpc.h:1-35]().

### Core Components and Data Structures
- **`ggml_backend_rpc_init`**: Defined in [ggml/include/ggml-rpc.h:20](), this function initializes a client backend instance connected to a remote endpoint and selects a target device index on that server.
- **`rpc_tensor`**: To transmit tensor graphs and descriptors across the network, `ggml_tensor` structures are packed into a serialized `rpc_tensor` layout [ggml/src/ggml-rpc/ggml-rpc.cpp:38-56](). Every field including dimensions (`ne`), strides (`nb`), operator type (`op`), operator parameters (`op_params`), and source pointer IDs is serialized with strict 8-byte alignment assertions [ggml/src/ggml-rpc/ggml-rpc.cpp:58]().
- **`rpc_cmd` Protocol Enum**: Defines the command set transmitted from client to server, including buffer allocation (`RPC_CMD_ALLOC_BUFFER`), tensor transfer (`RPC_CMD_SET_TENSOR`, `RPC_CMD_GET_TENSOR`), and graph execution (`RPC_CMD_GRAPH_COMPUTE`) [ggml/src/ggml-rpc/ggml-rpc.cpp:61-82]().

```mermaid
graph TD
    ClientApp["whisper.cpp Client"] -->| "ggml_backend_rpc_init" | RpcBackend["ggml_backend_t (ggml-rpc)"]
    RpcBackend -->| "socket_t::connect" | Transport["socket_t & Transport Layer"]
    Transport -->| "send_msg (RPC_CMD_GRAPH_COMPUTE)" | Server["ggml_backend_rpc_start_server"]
    Server -->| "Dispatch to Local Device" | LocalBackend["Local ggml_backend_t"]
    LocalBackend -->| "Return Computation Result" | Transport
    Transport -->| "Response Data" | RpcBackend
```
*Diagram: Code Entity Architecture for the RPC Client-Server Pipeline*

Sources: [ggml/include/ggml-rpc.h:1-35](), [ggml/src/ggml-rpc/ggml-rpc.cpp:38-82](), [ggml/src/ggml-rpc/transport.cpp:1-35]()

---

## 2. Meta Backend and Tensor Parallelism (`ggml-backend-meta`)

The meta backend (`ggml-backend-meta`) acts as an aggregator and scheduler that unites multiple underlying simple backends (`simple_devs`) into a single logical device [ggml/src/ggml-backend-meta.cpp:54-83](). It is primarily used for **tensor parallelism**, splitting large model layers across multiple local accelerators or remote RPC endpoints.

### Implementation and Sharding Logic
- **`ggml_backend_meta_device_context`**: Manages a vector of underlying device pointers (`simple_devs`), a custom splitting state callback (`get_split_state`), and a unified device name and description string [ggml/src/ggml-backend-meta.cpp:54-83]().
- **`ggml_backend_meta_split_axis`**: Defines how tensor operations and weights are partitioned across parallel devices. Supported axes include:
  - `GGML_BACKEND_SPLIT_AXIS_0` through `3`: Split tensor dimensions along axes 0 to 3 [ggml/src/ggml-backend-meta.cpp:27-36]().
  - `GGML_BACKEND_SPLIT_AXIS_MIRRORED`: Replicates identical weights/tensors across all devices for redundant execution [ggml/src/ggml-backend-meta.cpp:37-38]().
  - `GGML_BACKEND_SPLIT_AXIS_PARTIAL`: Partitions reduction operations or partial sums across devices [ggml/src/ggml-backend-meta.cpp:39-40]().

```mermaid
graph TD
    MetaInit["ggml_backend_meta_device_init_backend"] --> MetaCtx["ggml_backend_meta_device_context"]
    MetaCtx --> SupportsOp["ggml_backend_meta_device_supports_op"]
    MetaCtx --> GetProps["ggml_backend_meta_device_get_props"]
    GetProps --> Dev0["simple_devs[0] (ggml_backend_t)"]
    GetProps --> Dev1["simple_devs[1] (ggml_backend_t)"]
    GetProps --> DevN["simple_devs[N] (ggml_backend_t)"]
```
*Diagram: Meta Backend Device Aggregation and Sharding Flow*

Sources: [ggml/src/ggml-backend-meta.cpp:1-167]()

---

## 3. Transports and Low-Latency Network Layers

Communication between the RPC client and server is handled by the `socket_t` abstraction layer located in `ggml/src/ggml-rpc/transport.cpp` [ggml/src/ggml-rpc/transport.h:1-38](), [ggml/src/ggml-rpc/transport.cpp:1-152](). It supports standard TCP sockets as a fallback, alongside specialized high-performance RDMA transports [ggml/src/ggml-rpc/CMakeLists.txt:1-49]().

### Transport Modes
1. **TCP Sockets**: Default fallback transport using standard BSD sockets with `TCP_NODELAY` enabled to minimize packetization latency [ggml/src/ggml-rpc/transport.cpp:11-19]().
2. **Linux RDMA / RoCE (`ibverbs`)**: Enabled via `GGML_RPC_RDMA`, utilizing `libibverbs` to perform Zero-Copy RDMA data transfers over InfiniBand or RoCEv2 interfaces [ggml/src/ggml-rpc/CMakeLists.txt:21-49](), [ggml/src/ggml-rpc/transport.cpp:49-122]().
3. **Apple RDMA-over-Thunderbolt (`transport-apple.cpp`)**: A specialized paravirtualized transport optimized for Apple Silicon machines interconnected via Thunderbolt bridges [ggml/src/ggml-rpc/transport-apple.cpp:16-35](). 
   - Uses Unreliable Connection (UC) queue pairs with a fixed 128 KiB stride frame structure [ggml/src/ggml-rpc/transport-apple.cpp:21-32]().
   - Manages hardware credit-based flow control matching Apple's TN3205 low-latency recommendations [ggml/src/ggml-rpc/transport-apple.cpp:21-27]().

Sources: [ggml/src/ggml-rpc/transport.h:1-38](), [ggml/src/ggml-rpc/transport.cpp:1-152](), [ggml/src/ggml-rpc/CMakeLists.txt:1-49](), [ggml/src/ggml-rpc/transport-apple.cpp:16-35]()

---

## 4. Execution Flow & Data Movement

When a computation graph is executed over distributed backends, tensors are mapped to remote memory buffers, and operations are dispatched asynchronously or synchronously across the network link.

```mermaid
sequenceDiagram
    participant App as whisper.cpp Engine
    participant RPC as ggml_backend_rpc
    participant Trans as socket_t & Transport
    participant Srv as Remote Server Node

    App->>RPC: ggml_backend_graph_compute(backend, cgraph)
    Note over RPC: Serialize cgraph and rpc_tensors
    RPC->>Trans: send_msg(RPC_CMD_GRAPH_COMPUTE)
    Trans->>Srv: Stream Network Packets (TCP / RDMA / Thunderbolt)
    Note over Srv: Deserialize graph and resolve remote pointers
    Srv->>Srv: Execute local hardware graph compute
    Srv->>Trans: Send execution status and output tensors
    Trans->>RPC: Receive response payload
    RPC->>App: Return GGML_STATUS_SUCCESS
```
*Diagram: Sequence Flow of Distributed Graph Execution*

Sources: [ggml/src/ggml-rpc/ggml-rpc.cpp:1-85](), [ggml/src/ggml-rpc/transport.h:1-35](), [ggml/src/ggml-rpc/transport-apple.cpp:43-129]()

---

