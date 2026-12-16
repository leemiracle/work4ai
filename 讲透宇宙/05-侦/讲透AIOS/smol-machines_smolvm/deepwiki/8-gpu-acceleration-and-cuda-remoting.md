<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 8 GPU Acceleration and CUDA Remoting · fetched 2026-11-16 -->

# GPU Acceleration and CUDA Remoting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-cuda-codegen/Cargo.toml](crates/smolvm-cuda-codegen/Cargo.toml)
- [crates/smolvm-cuda-guest/Cargo.toml](crates/smolvm-cuda-guest/Cargo.toml)
- [crates/smolvm-cuda-guest/src/main.rs](crates/smolvm-cuda-guest/src/main.rs)
- [crates/smolvm-cuda-shim/Cargo.toml](crates/smolvm-cuda-shim/Cargo.toml)
- [crates/smolvm-cuda-shim/src/driver_stubs.rs](crates/smolvm-cuda-shim/src/driver_stubs.rs)
- [crates/smolvm-cuda-shim/src/lib.rs](crates/smolvm-cuda-shim/src/lib.rs)
- [crates/smolvm-cuda/Cargo.toml](crates/smolvm-cuda/Cargo.toml)
- [crates/smolvm-cuda/examples/gpu_loopback.rs](crates/smolvm-cuda/examples/gpu_loopback.rs)
- [crates/smolvm-cuda/src/client.rs](crates/smolvm-cuda/src/client.rs)
- [crates/smolvm-cuda/src/host.rs](crates/smolvm-cuda/src/host.rs)
- [crates/smolvm-cuda/src/host/gpu.rs](crates/smolvm-cuda/src/host/gpu.rs)
- [crates/smolvm-cuda/src/proto.rs](crates/smolvm-cuda/src/proto.rs)
- [crates/smolvm-cudart-shim/Cargo.toml](crates/smolvm-cudart-shim/Cargo.toml)
- [crates/smolvm-cudart-shim/src/lib.rs](crates/smolvm-cudart-shim/src/lib.rs)
- [src/cuda_daemon.rs](src/cuda_daemon.rs)
- [src/cuda_host.rs](src/cuda_host.rs)

</details>



Purpose and Scope: Overview of the GPU subsystem in `smolvm`, covering CUDA Driver and Runtime remoting over vsock, the shared `cuda-daemon` process, fork-clone VRAM and handle reconstruction, NVML shim integration, and Vulkan graphics support. This is a PARENT page; detailed deep dives are delegated to child pages.

- [CUDA Daemon and Host RPC Server](#8.1)
- [Guest CUDA Shims (libcudart and libcuda)](#8.2)
- [Fork-Clone GPU Reconstruction](#8.3)
- [Graphics: Virtio-GPU, Venus and Remote Display](#8.4)

---

### Architecture Overview

The GPU subsystem is split between guest-side shims that masquerade as standard NVIDIA libraries (`libcuda.so.1` and `libcudart.so`) and a host-side RPC server that executes the actual GPU commands via `smolvm_cuda::host::serve` [crates/smolvm-cuda/src/host.rs:1-16](). This architecture bypasses traditional full GPU virtualization overhead, proxying calls over `AF_VSOCK` to a shared host daemon [src/cuda_daemon.rs:1-12]().

#### System Components and Code Entities

```mermaid
graph TD
    subgraph "Guest Space (VM)"
        GUEST_APP["Guest App"] --> |"CUDA Runtime API"| LIBCUDART_SHIM["libcudart.so"]
        GUEST_APP --> |"CUDA Driver API"| LIBCUDA_SHIM["libcuda.so.1"]
        LIBCUDART_SHIM --> |"Lower to Driver API"| LIBCUDA_SHIM
        LIBCUDA_SHIM --> |"RPC Client"| CLIENT_MOD["smolvm_cuda::client"]
    end

    subgraph "Host Space"
        CLIENT_MOD -.-> |"vsock (Port 7000)"| CUDA_HOST_RELAY["src/cuda_host.rs"]
        CUDA_HOST_RELAY --> |"Unix Socket"| CUDA_DAEMON["src/cuda_daemon.rs"]
        
        subgraph "CUDA Daemon Process"
            CUDA_DAEMON --> SERVE_LOOP["smolvm_cuda::host::serve"]
            SERVE_LOOP --> GPU_BACKEND["smolvm_cuda::host::GpuBackend"]
            SERVE_LOOP --> CPU_BACKEND["smolvm_cuda::host::CpuBackend"]
            GPU_BACKEND --> |"dlopen"| REAL_CUDA["libcuda.so.1 / nvcuda.dll"]
        end
    end

    LIBCUDART_SHIM -- "defined in" --> CRATE_CUDART["crates/smolvm-cudart-shim"]
    LIBCUDA_SHIM -- "defined in" --> CRATE_CUDA_SHIM["crates/smolvm-cuda-shim"]
    CUDA_DAEMON -- "implements" --> DAEMON_CMD["smolvm _cuda-daemon"]
```
Sources: [crates/smolvm-cuda-shim/Cargo.toml:1-11](), [crates/smolvm-cudart-shim/Cargo.toml:1-11](), [src/cuda_daemon.rs:1-12](), [crates/smolvm-cuda/src/host.rs:10-16]()

---

### CUDA Daemon and Host RPC Server

The `cuda-daemon` is a long-lived host process managing a shared primary `CUcontext` for all connected VMs [src/cuda_daemon.rs:1-12](). Centralizing the GPU context enables multiple microVMs to share physical GPU resources efficiently and permits forked clones to inherit memory handles from parent sessions [src/cuda_daemon.rs:3-7]().

- **Shared Context Model**: A single primary context is retained, allowing cloned worker sessions to safely reattach to already-allocated device memory [src/cuda_daemon.rs:3-7]().
- **Handle Translation**: Host-side dispatch (`smolvm_cuda::host::serve`) maps opaque guest handles to raw driver pointers, preventing pointer forgery [crates/smolvm-cuda/src/host.rs:1-16]().
- **Relay Mechanism**: `cuda_host` relays guest vsock streams from per-VM AF_UNIX sockets to the central daemon socket [src/cuda_daemon.rs:36-41]().

For details, see [CUDA Daemon and Host RPC Server](#8.1).

Sources: [src/cuda_daemon.rs:1-41](), [crates/smolvm-cuda/src/host.rs:1-16]()

---

### Guest CUDA Shims (libcudart and libcuda)

Guest applications interact with drop-in shared libraries provided by `smolvm-cuda-shim` and `smolvm-cudart-shim` [crates/smolvm-cuda-shim/Cargo.toml:8-11](), [crates/smolvm-cudart-shim/Cargo.toml:8-11]().

- **Runtime Lowering**: `smolvm-cudart-shim` translates CUDA Runtime API calls into Driver API calls [crates/smolvm-cudart-shim/Cargo.toml:1-6]().
- **Driver Remoting**: `smolvm-cuda-shim` marshals Driver API calls over `AF_VSOCK` via `smolvm_cuda::client::Client` [crates/smolvm-cuda-shim/Cargo.toml:1-6](), [crates/smolvm-cuda/src/client.rs:1-10]().
- **Zero-Copy Transfers**: Supports shared-memory or guest-physical-address (GPA) direct DMA memcpy routines (`memcpy_gpa_htod`, `memcpy_gpa_dtoh`) [crates/smolvm-cuda/src/proto.rs:150-160]().

For details, see [Guest CUDA Shims (libcudart and libcuda)](#8.2).

Sources: [crates/smolvm-cuda-shim/Cargo.toml:1-11](), [crates/smolvm-cudart-shim/Cargo.toml:1-11](), [crates/smolvm-cuda/src/proto.rs:150-160]()

---

### Fork-Clone GPU Reconstruction

Fork-clone capabilities allow instant scaling of AI inference workers by leveraging copy-on-write memory and VRAM handle preservation.

- **Lineage and Preamble**: Cloned connections transmit a `CLONE_PREAMBLE_MAGIC` followed by clone IDs and sharing flags to bind to isolated worker streams [crates/smolvm-cuda/src/proto.rs:30-40]().
- **Weight Sharing**: Immutable allocations are published as `DeviceTensorBundle` instances, allowing worker processes to share model weights via `TENSOR_BUNDLE_PUBLISHER` [crates/smolvm-cuda/src/host.rs:59-77]().

For details, see [Fork-Clone GPU Reconstruction](#8.3).

Sources: [crates/smolvm-cuda/src/proto.rs:30-40](), [crates/smolvm-cuda/src/host.rs:59-77]()

---

### Graphics: Virtio-GPU, Venus and Remote Display

Beyond accelerated compute, `smolvm` supports graphical workloads inside microVMs.

- **Vulkan-over-Virtio-GPU (Venus)**: Guest Vulkan drivers render via `virglrenderer` and Venus pass-through capabilities [Page 8.4].
- **Remote Display Stack**: Host-side VNC and WebSocket servers stream display framebuffers [Page 8.4].

For details, see [Graphics: Virtio-GPU, Venus and Remote Display](#8.4).

Sources: [crates/smolvm-cuda/Cargo.toml:1-15]()

---

### Data Flow: Guest Call to Host Execution

```mermaid
sequenceDiagram
    participant App as "Guest Application"
    participant Shim as "libcuda.so.1 (Shim)"
    participant Client as "smolvm_cuda::client"
    participant HostRelay as "smolvm (cuda_host)"
    participant Daemon as "smolvm _cuda-daemon"
    participant Backend as "smolvm_cuda::host::Backend"
    participant GPU as "NVIDIA Driver"

    App->>Shim: "cuLaunchKernel(...)"
    Note over Shim: "Intercepts call"
    Shim->>Client: "Client::launch_kernel(...)"
    Note over Client: "Encodes request"
    Client->>HostRelay: "Write [len][payload] to vsock"
    Note over HostRelay: "Listens on per-VM AF_UNIX socket"
    HostRelay->>Daemon: "Relay payload to daemon's Unix socket"
    Note over Daemon: "`smolvm _cuda-daemon` process"
    Daemon->>Backend: "serve(request)"
    Note over Backend: "Decodes request, translates IDs to host pointers"
    Backend->>GPU: "cuLaunchKernel_v2(real_func, ...)"
    GPU-->>Backend: "CUDA_SUCCESS"
    Backend-->>Daemon: "Encodes response"
    Daemon-->>HostRelay: "Write response"
    HostRelay-->>Client: "Relay via vsock"
    Client-->>Shim: "Decodes response"
    Shim-->>App: "return CUDA_SUCCESS"
```
Sources: [crates/smolvm-cuda/src/host.rs:1-16](), [src/cuda_daemon.rs:1-12]()

---

### Feature Matrix

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Zero-Copy** | Direct DMA from guest RAM to GPU | `memcpy_gpa_htod` and `memcpy_gpa_dtoh` operations [crates/smolvm-cuda/src/proto.rs:150-160]() |
| **CPU Fallback** | Test CUDA code on non-GPU hosts | `CpuBackend` emulation engine [crates/smolvm-cuda/src/host.rs:10-16]() |
| **Weight Sharing** | Immutable tensor bundles for fork-clones | `DeviceTensorBundle` and `TENSOR_BUNDLE_PUBLISHER` [crates/smolvm-cuda/src/host.rs:59-77]() |

Sources: [crates/smolvm-cuda/src/host.rs:10-77](), [crates/smolvm-cuda/src/proto.rs:150-160]()

---

