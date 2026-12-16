<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · page 4 Hardware Integration · fetched 2026-11-22 -->

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/shm/ipc/gpu/gpu_init.c](src/mpid/ch4/shm/ipc/gpu/gpu_init.c)
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c](src/mpid/ch4/shm/ipc/gpu/gpu_post.c)
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.h](src/mpid/ch4/shm/ipc/gpu/gpu_post.h)
- [src/mpid/ch4/shm/ipc/gpu/gpu_pre.h](src/mpid/ch4/shm/ipc/gpu/gpu_pre.h)
- [src/mpid/ch4/shm/ipc/gpu/gpu_types.h](src/mpid/ch4/shm/ipc/gpu/gpu_types.h)
- [src/mpid/ch4/shm/ipc/src/globals.c](src/mpid/ch4/shm/ipc/src/globals.c)
- [src/mpid/ch4/shm/ipc/src/ipc_control.c](src/mpid/ch4/shm/ipc/src/ipc_control.c)
- [src/mpid/ch4/shm/ipc/src/ipc_init.c](src/mpid/ch4/shm/ipc/src/ipc_init.c)
- [src/mpid/ch4/shm/ipc/src/ipc_p2p.h](src/mpid/ch4/shm/ipc/src/ipc_p2p.h)
- [src/mpid/ch4/shm/ipc/src/ipc_pre.h](src/mpid/ch4/shm/ipc/src/ipc_pre.h)
- [src/mpid/ch4/shm/ipc/src/ipc_send.h](src/mpid/ch4/shm/ipc/src/ipc_send.h)
- [src/mpid/ch4/shm/ipc/src/ipc_types.h](src/mpid/ch4/shm/ipc/src/ipc_types.h)
- [src/mpid/ch4/shm/ipc/src/ipc_win.c](src/mpid/ch4/shm/ipc/src/ipc_win.c)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_mem.c](src/mpid/ch4/shm/ipc/xpmem/xpmem_mem.c)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_post.h](src/mpid/ch4/shm/ipc/xpmem/xpmem_post.h)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_pre.h](src/mpid/ch4/shm/ipc/xpmem/xpmem_pre.h)
- [src/mpid/ch4/shm/posix/posix_coll_gpu_ipc.h](src/mpid/ch4/shm/posix/posix_coll_gpu_ipc.h)
- [src/mpid/ch4/src/mpidig.h](src/mpid/ch4/src/mpidig.h)
- [src/mpl/include/mpl_gpu.h](src/mpl/include/mpl_gpu.h)
- [src/mpl/include/mpl_gpu_cuda.h](src/mpl/include/mpl_gpu_cuda.h)
- [src/mpl/include/mpl_gpu_fallback.h](src/mpl/include/mpl_gpu_fallback.h)
- [src/mpl/include/mpl_gpu_hip.h](src/mpl/include/mpl_gpu_hip.h)
- [src/mpl/include/mpl_gpu_ze.h](src/mpl/include/mpl_gpu_ze.h)
- [src/mpl/src/gpu/mpl_gpu_cuda.c](src/mpl/src/gpu/mpl_gpu_cuda.c)
- [src/mpl/src/gpu/mpl_gpu_cuda_kernels.cu](src/mpl/src/gpu/mpl_gpu_cuda_kernels.cu)
- [src/mpl/src/gpu/mpl_gpu_fallback.c](src/mpl/src/gpu/mpl_gpu_fallback.c)
- [src/mpl/src/gpu/mpl_gpu_hip.c](src/mpl/src/gpu/mpl_gpu_hip.c)
- [src/mpl/src/gpu/mpl_gpu_ze.c](src/mpl/src/gpu/mpl_gpu_ze.c)

</details>



This page documents MPICH's hardware integration capabilities, which enable efficient utilization of specialized hardware including GPUs, hardware topology awareness, and device affinity management. The hardware integration layer provides mechanisms for detecting specialized hardware, managing device resources, and implementing optimized communication protocols.

## Overview

MPICH hardware integration enables MPI operations to work efficiently with diverse hardware configurations by:

1. **Hardware Topology Discovery**: Automatically detecting available hardware resources and their relationships
2. **Device Affinity Management**: Binding processes and memory to specific hardware devices
3. **GPU Integration**: Providing efficient inter-process communication (IPC) mechanisms for GPU buffers
4. **Multi-Backend Support**: Supporting multiple GPU backends (CUDA, HIP, Intel Level Zero) and fallback paths
5. **Performance Optimization**: Optimizing data transfer paths based on hardware capabilities and device locations

The hardware integration is primarily implemented through the MPICH Portable Layer (MPL) which abstracts hardware differences, and the shared memory (SHM) communication path for specialized IPC mechanisms.

## Architecture

The hardware integration in MPICH follows a layered design that provides abstractions for different hardware types while maintaining a consistent interface for the upper layers.

### Hardware Integration Architecture

```mermaid
flowchart TB
    MPI["MPI Application Layer"]
    CH4["MPICH CH4 Device Layer"]
    
    subgraph "Hardware Abstraction"
        SHMIPC["CH4 SHM IPC Module"]
        GPULAYER["GPU IPC Layer"]
        MPLGPU["MPL GPU Abstraction"]
        MPLMEM["MPL Memory Management"]
        MPLTHREAD["MPL Threading"]
    end
    
    subgraph "Hardware Discovery"
        HWLOC["Hardware Topology Discovery\n(HWLOC Integration)"]
        AFFINITY["Device Affinity Management"]
        ENUMERATION["Device Enumeration"]
    end
    
    subgraph "GPU Backends"
        CUDA["CUDA Backend\n(NVIDIA)"]
        HIP["HIP Backend\n(AMD)"]
        ZE["Level Zero Backend\n(Intel)"]
        FB["Fallback Backend\n(CPU-only)"]
    end
    
    MPI --> CH4
    CH4 --> SHMIPC
    CH4 --> MPLMEM
    CH4 --> MPLTHREAD
    SHMIPC --> GPULAYER
    GPULAYER --> MPLGPU
    MPLGPU --> HWLOC
    MPLGPU --> AFFINITY
    MPLGPU --> ENUMERATION
    MPLGPU --> CUDA
    MPLGPU --> HIP
    MPLGPU --> ZE
    MPLGPU --> FB
```

Sources: [src/mpl/include/mpl_gpu.h](), [src/mpl/src/gpu/mpl_gpu_ze.c:276-278](), [src/mpl/include/mpl_gpu_cuda.h](), [src/mpl/include/mpl_gpu_hip.h](), [src/mpl/include/mpl_gpu_ze.h](), [src/mpl/include/mpl_gpu_fallback.h]()

### Hardware Abstraction Layer Components

```mermaid
flowchart TD
    subgraph "MPL Hardware Interface"
        MPL_GPU_INIT["MPL_gpu_init"]
        MPL_GPU_GET_DEV_COUNT["MPL_gpu_get_dev_count"]
        MPL_GPU_GET_DEV_LIST["MPL_gpu_get_dev_list"]
        MPL_GPU_DEV_AFFINITY["MPL_gpu_dev_affinity_to_env"]
        MPL_GPU_QUERY["MPL_gpu_query_pointer_attr"]
        MPL_GPU_GET_ROOT_DEVICE["MPL_gpu_get_root_device"]
    end
    
    subgraph "Device Management"
        DEVICE_MAPPING["local_to_global_map\nglobal_to_local_map"]
        SUBDEVICE_MAP["subdevice_map"]
        DEVICE_STATES["device_states"]
        PHYSICAL_DEVICES["physical_device_states"]
    end
    
    subgraph "Hardware Discovery Functions"
        PARSE_AFFINITY["parse_affinity_mask"]
        INIT_MAPPINGS["init_device_mappings"]
        SEARCH_PHYSICAL["search_physical_devices"]
    end
    
    MPL_GPU_INIT --> DEVICE_MAPPING
    MPL_GPU_GET_DEV_COUNT --> DEVICE_STATES
    MPL_GPU_GET_DEV_LIST --> SUBDEVICE_MAP
    MPL_GPU_DEV_AFFINITY --> PARSE_AFFINITY
    MPL_GPU_GET_ROOT_DEVICE --> PHYSICAL_DEVICES
    PARSE_AFFINITY --> INIT_MAPPINGS
    INIT_MAPPINGS --> SEARCH_PHYSICAL
```

Sources: [src/mpl/src/gpu/mpl_gpu_ze.c:294-305](), [src/mpl/src/gpu/mpl_gpu_ze.c:418-533](), [src/mpl/src/gpu/mpl_gpu_ze.c:700-715](), [src/mpl/include/mpl_gpu.h:143-145]()

### Component Relationships

```mermaid
flowchart TD
    subgraph "MPICH Core"
        MPI_API["MPI API Functions"]
        MPI_SEND["MPI_Send/Isend"]
        MPI_WIN["MPI_Win_create"]
        MPI_API --> MPI_SEND
        MPI_API --> MPI_WIN
    end
    
    subgraph "CH4 Device"
        CH4_SEND["CH4 Send Path"]
        CH4_WIN["CH4 Window Creation"]
        MPI_SEND --> CH4_SEND
        MPI_WIN --> CH4_WIN
    end
    
    subgraph "SHM Layer"
        SHM_SEND["SHM Send"]
        SHM_WIN["SHM Window"]
        CH4_SEND --> SHM_SEND
        CH4_WIN --> SHM_WIN
    end
    
    subgraph "IPC Layer"
        IPC_SEND["IPC Send"]
        IPC_WIN["IPC Window"]
        GPU_ATTR["GPU IPC Attribute"]
        GPU_HANDLE["GPU IPC Handle"]
        SHM_SEND --> IPC_SEND
        SHM_WIN --> IPC_WIN
        IPC_SEND --> GPU_ATTR
        IPC_WIN --> GPU_ATTR
        GPU_ATTR --> GPU_HANDLE
    end
    
    subgraph "MPL GPU Layer"
        MPL_GPU_INIT["MPL_gpu_init"]
        MPL_GPU_QUERY["MPL_gpu_query_pointer_attr"]
        MPL_GPU_IPC_CREATE["MPL_gpu_ipc_handle_create"]
        MPL_GPU_IPC_MAP["MPL_gpu_ipc_handle_map"]
        GPU_ATTR --> MPL_GPU_QUERY
        GPU_HANDLE --> MPL_GPU_IPC_CREATE
        GPU_HANDLE --> MPL_GPU_IPC_MAP
    end
```

Sources: [src/mpid/ch4/shm/ipc/src/ipc_send.h](), [src/mpid/ch4/shm/ipc/src/ipc_win.c](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c]()

## Hardware Topology Discovery and Device Affinity

MPICH integrates with hardware topology discovery mechanisms to efficiently manage device resources and process placement. This is particularly important for multi-GPU systems and complex hardware hierarchies.

### Device Enumeration and Affinity Management

```mermaid
flowchart TD
    INIT["Hardware Initialization"]
    DISCOVER["Device Discovery"]
    AFFINITY_PARSE["Parse Affinity Masks"]
    MAPPING["Create Device Mappings"]
    PHYSICAL["Identify Physical Devices"]
    SUBDEVICE["Handle Subdevices"]
    
    subgraph "Device Information"
        DEV_COUNT["Device Count"]
        DEV_LIST["Device List"]
        GLOBAL_MAP["Global Device Mapping"]
        LOCAL_MAP["Local Device Mapping"]
        PCI_INFO["PCI Address Information"]
    end
    
    subgraph "Affinity Sources"
        ENV_VAR["ZE_AFFINITY_MASK\nCUDA_VISIBLE_DEVICES\nHIP_VISIBLE_DEVICES"]
        HWLOC_LIB["HWLOC Library Integration"]
        SYS_TOPOLOGY["System Topology"]
    end
    
    INIT --> DISCOVER
    DISCOVER --> AFFINITY_PARSE
    AFFINITY_PARSE --> MAPPING
    MAPPING --> PHYSICAL
    PHYSICAL --> SUBDEVICE
    
    AFFINITY_PARSE --> ENV_VAR
    PHYSICAL --> HWLOC_LIB
    PHYSICAL --> SYS_TOPOLOGY
    
    SUBDEVICE --> DEV_COUNT
    SUBDEVICE --> DEV_LIST
    MAPPING --> GLOBAL_MAP
    MAPPING --> LOCAL_MAP
    PHYSICAL --> PCI_INFO
```

Sources: [src/mpl/src/gpu/mpl_gpu_ze.c:126-148](), [src/mpl/src/gpu/mpl_gpu_ze.c:418-577](), [src/mpl/src/gpu/mpl_gpu_ze.c:276-278](), [src/mpl/src/gpu/mpl_gpu_cuda.c:321-354](), [src/mpl/src/gpu/mpl_gpu_hip.c:338-373]()

### Device Mapping and Hierarchy Management

The system maintains mappings between local and global device identifiers to handle complex device hierarchies:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MPL_gpu_get_dev_count` | Get total device count and maximum device IDs | [src/mpl/src/gpu/mpl_gpu_ze.c:294-305]() |
| `MPL_gpu_get_dev_list` | Enumerate available devices | [src/mpl/src/gpu/mpl_gpu_ze.c:307-395]() |
| `MPL_gpu_local_to_global_dev_id` | Convert local to global device ID | [src/mpl/src/gpu/mpl_gpu_ze.c:525]() |
| `MPL_gpu_global_to_local_dev_id` | Convert global to local device ID | [src/mpl/src/gpu/mpl_gpu_ze.c:521]() |
| `MPL_gpu_get_root_device` | Get root device for subdevices | [src/mpl/src/gpu/mpl_gpu_ze.c:701-704]() |

Sources: [src/mpl/include/mpl_gpu.h:135-143](), [src/mpl/src/gpu/mpl_gpu_ze.c:294-705]()

## GPU Integration and Memory Detection

GPU integration is a key component of MPICH's hardware support, enabling efficient communication when operating on GPU memory.

### GPU Memory Detection and Buffer Attributes

MPICH needs to detect when communication involves GPU memory to apply appropriate protocols. This is done through the MPL abstraction layer which provides functions to query memory attributes.

### GPU Pointer Attributes

The system categorizes memory into several types:

| Memory Type | Description | Used for |
|-------------|-------------|----------|
| MPL_GPU_POINTER_UNREGISTERED_HOST | Regular host memory | Normal CPU operations |
| MPL_GPU_POINTER_REGISTERED_HOST | Host memory registered with GPU | Fast CPU-GPU transfers |
| MPL_GPU_POINTER_DEV | GPU device memory | GPU computations |
| MPL_GPU_POINTER_MANAGED | Unified/managed memory | Automatic memory migration |

Sources: [src/mpl/include/mpl_gpu.h:25-30](), [src/mpl/src/gpu/mpl_gpu_cuda.c:84-106](), [src/mpl/src/gpu/mpl_gpu_hip.c:76-148]()

### GPU Buffer Detection Flow

```mermaid
sequenceDiagram
    participant APP as Application
    participant MPI as MPI Layer
    participant IPC as IPC Layer
    participant GPU as GPU IPC Layer
    participant MPL as MPL GPU Layer

    APP->>MPI: MPI_Isend(buf, ...)
    MPI->>IPC: MPIDI_IPCI_try_lmt_isend()
    IPC->>GPU: MPIDI_GPU_get_ipc_attr()
    GPU->>MPL: MPL_gpu_query_pointer_attr()
    MPL-->>GPU: pointer attributes
    
    Note over GPU: Check if GPU buffer
    
    GPU->>MPL: MPL_gpu_get_buffer_bounds()
    MPL-->>GPU: base address & size
    
    Alt GPU buffer above threshold
        GPU-->>IPC: ipc_attr with type=GPU
        IPC->>GPU: MPIDI_GPU_fill_ipc_handle()
        GPU->>MPL: MPL_gpu_ipc_handle_create()
        MPL-->>GPU: IPC handle
        GPU-->>IPC: Filled IPC handle
        IPC-->>MPI: Use GPU IPC protocol
    Else Not GPU or below threshold
        GPU-->>IPC: ipc_attr with type=NONE
        IPC-->>MPI: Use regular protocol
    End
```

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:270-337](), [src/mpid/ch4/shm/ipc/src/ipc_send.h:16-69]()

## GPU IPC Mechanism

The GPU IPC mechanism allows a process to share GPU memory with other processes on the same node. This is done through creating shareable handles that can be sent to other processes, which then map these handles to access the memory.

### IPC Handle Creation and Mapping

```mermaid
flowchart TD
    subgraph "Sender Process"
        DETECT["Detect GPU Buffer"]
        CREATE["Create IPC Handle"]
        SEND["Send with IPC Handle"]
        DETECT --> CREATE
        CREATE --> SEND
    end
    
    subgraph "Receiver Process"
        RECV["Receive IPC Handle"]
        MAP["Map Remote Buffer"]
        COPY["Copy Data"]
        UNMAP["Unmap Buffer"]
        ACK["Send Acknowledgment"]
        RECV --> MAP
        MAP --> COPY
        COPY --> UNMAP
        UNMAP --> ACK
    end
    
    SEND --> RECV
    ACK --> CLEANUP["Complete Send Request"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Sender Process" process;
    class "Receiver Process" process;
```

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:358-426](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:468-546](), [src/mpid/ch4/shm/ipc/src/ipc_control.c:42-134]()

### IPC Cache Mechanism

To optimize performance, MPICH caches IPC handles and mapped buffers:

```mermaid
flowchart TD
    CHECK["Check for Cached Handle"]
    CREATE["Create New IPC Handle"]
    CACHE["Cache Handle"]
    USE["Use Handle"]
    
    CHECK -->|"Not Found"| CREATE
    CREATE --> CACHE
    CACHE --> USE
    CHECK -->|"Found"| USE
    
    MAPCHECK["Check for Mapped Buffer"]
    MAP["Map Remote Buffer"]
    MAPCACHE["Cache Mapped Buffer"]
    USEPTR["Use Mapped Pointer"]
    
    MAPCHECK -->|"Not Found"| MAP
    MAP --> MAPCACHE
    MAPCACHE --> USEPTR
    MAPCHECK -->|"Found"| USEPTR
```

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:127-179](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:182-268](), [src/mpl/src/gpu/mpl_gpu_ze.c:897-940]()

## GPU-Specific Communication Paths

MPICH provides different communication paths depending on the memory locations and hardware capabilities.

### Send Path Decision Tree

```mermaid
flowchart TD
    START["Send Request"]
    CHECKGPU["Check Buffer Location"]
    CHECKSIZE["Check Message Size"]
    REGCOPY["Regular Copy Path"]
    GPUPATH["GPU IPC Path"]
    COMPLETE["Complete Request"]
    
    START --> CHECKGPU
    CHECKGPU -->|"Host Memory"| REGCOPY
    CHECKGPU -->|"GPU Memory"| CHECKSIZE
    CHECKSIZE -->|"< Threshold"| REGCOPY
    CHECKSIZE -->|">= Threshold"| GPUPATH
    REGCOPY --> COMPLETE
    GPUPATH --> COMPLETE
```

Sources: [src/mpid/ch4/shm/src/shm_p2p.h:13-39](), [src/mpid/ch4/shm/ipc/src/ipc_send.h:16-92]()

### Engine Selection for Data Transfer

For GPU-to-GPU transfers, MPICH can select different types of engines based on transfer characteristics:

| Engine Type | Use Case | Priority |
|-------------|----------|----------|
| Compute Engine | General purpose | Low |
| High Bandwidth Copy Engine | Same device, host-device | High for large transfers |
| Low Latency Copy Engine | Between different devices | High for cross-device |

The selection logic is implemented in:

```mermaid
flowchart TD
    START["Engine Selection"]
    CVAR["Check User Setting"]
    AUTO["Auto Selection"]
    DEV_CHECK["Check Devices"]
    SIZE_CHECK["Check Message Size"]
    
    START --> CVAR
    CVAR -->|"Auto"| AUTO
    CVAR -->|"Compute"| COMPUTE["Use Compute Engine"]
    CVAR -->|"High Bandwidth"| HBW["Use High Bandwidth Copy Engine"]
    CVAR -->|"Low Latency"| LL["Use Low Latency Copy Engine"]
    
    AUTO --> DEV_CHECK
    DEV_CHECK -->|"Host Buffer or Same Device"| HBW
    DEV_CHECK -->|"Different Devices"| LL
```

Sources: [src/mpid/ch4/shm/ipc/src/ipc_p2p.h:183-208](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:428-466]()

## Backend-Specific Implementation Details

MPICH supports multiple GPU backends, each with specific implementation details.

### CUDA (NVIDIA)

- Uses `cudaIpcGetMemHandle` and `cudaIpcOpenMemHandle` for IPC
- Attributes are determined using `cudaPointerGetAttributes`
- Memory mapping/unmapping with `cudaIpcOpenMemHandle`/`cudaIpcCloseMemHandle`

Sources: [src/mpl/src/gpu/mpl_gpu_cuda.c:137-203]()

### HIP (AMD)

- Similar to CUDA, uses `hipIpcGetMemHandle` and `hipIpcOpenMemHandle`
- Attributes are determined using `hipPointerGetAttributes`
- Handles pre-ROCm 6.0 changes in the memory type API

Sources: [src/mpl/src/gpu/mpl_gpu_hip.c:167-234]()

### Level Zero (Intel)

- More complex due to Intel's multi-device/sub-device architecture
- Uses either `zeMemGetIpcHandle` or a file descriptor-based approach for shareable handles
- Supports both device mapping and host mapping (mmap) approaches
- Handles implicit scaling with multiple tiles

Sources: [src/mpl/src/gpu/mpl_gpu_ze.c:6-200](), [src/mpid/ch4/shm/ipc/src/ipc_fd.c:1-100]()

## GPU Window Support for Remote Memory Access (RMA)

MPICH extends GPU integration to RMA operations by supporting GPU memory in MPI windows.

```mermaid
flowchart TD
    CREATE["MPI_Win_create"]
    CHECK["Check Buffer Type"]
    SHARE["Create Shareable Handles"]
    EXCHANGE["Exchange Handles"]
    MAP["Map Remote Memories"]
    USE["Use for RMA Operations"]
    
    CREATE --> CHECK
    CHECK -->|"GPU Memory"| SHARE
    SHARE --> EXCHANGE
    EXCHANGE --> MAP
    MAP --> USE
    CHECK -->|"Host Memory"| USE
```

Sources: [src/mpid/ch4/shm/ipc/src/ipc_win.c:57-262]()

During window creation:
1. The system detects if window memory is in GPU memory
2. If so, it creates IPC handles for the memory
3. Handles are exchanged among processes in the communicator
4. Each process maps remote GPU memory into its address space
5. RMA operations can then use these mapped addresses

## Configuration Variables

Several configuration variables control hardware integration behavior:

### GPU Integration Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| MPIR_CVAR_CH4_IPC_GPU_HANDLE_CACHE | Control IPC handle caching mechanism | specialized |
| MPIR_CVAR_CH4_IPC_GPU_MAX_CACHE_ENTRIES | Maximum number of cached IPC handles per device | 16 |
| MPIR_CVAR_CH4_IPC_GPU_CACHE_SIZE | IPC cache size policy (unlimited/limited/disabled) | limited |
| MPIR_CVAR_CH4_IPC_GPU_P2P_THRESHOLD | Message size threshold to use GPU IPC | 1048576 |
| MPIR_CVAR_CH4_IPC_ZE_SHAREABLE_HANDLE | Level Zero handle type (pidfd/drmfd) | drmfd |
| MPIR_CVAR_CH4_IPC_GPU_ENGINE_TYPE | Engine selection (auto/compute/copy) | auto |
| MPIR_CVAR_CH4_IPC_GPU_READ_WRITE_PROTOCOL | Protocol selection (read/write/auto) | read |
| MPIR_CVAR_CH4_IPC_GPU_RMA_ENGINE_TYPE | RMA engine selection (yaksa/auto/compute/copy) | auto |

### Hardware Topology Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| MPIR_CVAR_CH4_IPC_MAP_REPEAT_ADDR | Track repeated buffer addresses for optimization | true |
| MPIR_CVAR_ENABLE_GPU | Enable GPU support globally | true |

### Device Affinity Environment Variables

| Variable | Backend | Description |
|----------|---------|-------------|
| `ZE_AFFINITY_MASK` | Intel Level Zero | Specify visible Intel GPU devices |
| `CUDA_VISIBLE_DEVICES` | NVIDIA CUDA | Specify visible CUDA devices |
| `HIP_VISIBLE_DEVICES` | AMD HIP | Specify visible HIP devices |

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:7-116](), [src/mpid/ch4/shm/ipc/src/globals.c:12-30](), [src/mpl/include/mpl_gpu_ze.h:57](), [src/mpl/include/mpl_gpu_cuda.h:27](), [src/mpl/include/mpl_gpu_hip.h:30]()

## Limitations

- GPU-to-GPU communication optimization is currently only available for intra-node communication
- Different GPU types cannot communicate directly through GPU IPC mechanisms
- Some optimizations are vendor-specific and may not be available on all platforms

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:428-466](), [src/mpid/ch4/shm/ipc/src/ipc_p2p.h:183-208]()

---

