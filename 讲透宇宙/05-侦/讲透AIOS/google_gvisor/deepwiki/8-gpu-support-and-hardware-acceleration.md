<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 8 GPU Support and Hardware Acceleration · fetched 2026-11-16 -->

# GPU Support and Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/gpu/stable-diffusion-xl/Dockerfile.x86_64](images/gpu/stable-diffusion-xl/Dockerfile.x86_64)
- [images/gpu/stable-diffusion-xl/download_checkpoints.py](images/gpu/stable-diffusion-xl/download_checkpoints.py)
- [images/gpu/stable-diffusion-xl/generate_image](images/gpu/stable-diffusion-xl/generate_image)
- [images/gpu/stable-diffusion-xl/generate_image.py](images/gpu/stable-diffusion-xl/generate_image.py)
- [images/tpu/jax/Dockerfile.x86_64](images/tpu/jax/Dockerfile.x86_64)
- [pkg/abi/nvgpu/classes.go](pkg/abi/nvgpu/classes.go)
- [pkg/abi/nvgpu/ctrl.go](pkg/abi/nvgpu/ctrl.go)
- [pkg/abi/nvgpu/frontend.go](pkg/abi/nvgpu/frontend.go)
- [pkg/abi/nvgpu/nvgpu.go](pkg/abi/nvgpu/nvgpu.go)
- [pkg/abi/nvgpu/uvm.go](pkg/abi/nvgpu/uvm.go)
- [pkg/abi/tpu/tpu.go](pkg/abi/tpu/tpu.go)
- [pkg/sentry/devices/nvproxy/BUILD](pkg/sentry/devices/nvproxy/BUILD)
- [pkg/sentry/devices/nvproxy/frontend.go](pkg/sentry/devices/nvproxy/frontend.go)
- [pkg/sentry/devices/nvproxy/frontend_unsafe.go](pkg/sentry/devices/nvproxy/frontend_unsafe.go)
- [pkg/sentry/devices/nvproxy/nvproxy.go](pkg/sentry/devices/nvproxy/nvproxy.go)
- [pkg/sentry/devices/nvproxy/object.go](pkg/sentry/devices/nvproxy/object.go)
- [pkg/sentry/devices/nvproxy/save_restore.go](pkg/sentry/devices/nvproxy/save_restore.go)
- [pkg/sentry/devices/nvproxy/save_restore_unsafe.go](pkg/sentry/devices/nvproxy/save_restore_unsafe.go)
- [pkg/sentry/devices/nvproxy/seccomp_filters.go](pkg/sentry/devices/nvproxy/seccomp_filters.go)
- [pkg/sentry/devices/nvproxy/uvm.go](pkg/sentry/devices/nvproxy/uvm.go)
- [pkg/sentry/devices/nvproxy/uvm_unsafe.go](pkg/sentry/devices/nvproxy/uvm_unsafe.go)
- [pkg/sentry/devices/nvproxy/version.go](pkg/sentry/devices/nvproxy/version.go)
- [pkg/test/dockerutil/gpu.go](pkg/test/dockerutil/gpu.go)
- [runsc/boot/nvproxy.go](runsc/boot/nvproxy.go)
- [runsc/cmd/chroot.go](runsc/cmd/chroot.go)
- [runsc/cmd/util/BUILD](runsc/cmd/util/BUILD)
- [runsc/cmd/util/tpu.go](runsc/cmd/util/tpu.go)
- [runsc/specutils/nvidia.go](runsc/specutils/nvidia.go)
- [test/gpu/BUILD](test/gpu/BUILD)
- [test/gpu/cuda_test.go](test/gpu/cuda_test.go)
- [test/gpu/gvisor.png](test/gpu/gvisor.png)
- [test/gpu/imagegen_test.go](test/gpu/imagegen_test.go)
- [test/gpu/nccl_test.go](test/gpu/nccl_test.go)
- [test/gpu/ollama/ollama.go](test/gpu/ollama/ollama.go)
- [test/gpu/pytorch_test.go](test/gpu/pytorch_test.go)
- [test/gpu/smoke_test.go](test/gpu/smoke_test.go)
- [test/gpu/sr_test.go](test/gpu/sr_test.go)
- [test/gpu/stablediffusion/BUILD](test/gpu/stablediffusion/BUILD)
- [test/gpu/stablediffusion/stablediffusion.go](test/gpu/stablediffusion/stablediffusion.go)
- [test/gpu/textgen_test.go](test/gpu/textgen_test.go)
- [test/gpu/vllm/vllm_test.go](test/gpu/vllm/vllm_test.go)

</details>



This document explains how gVisor provides hardware acceleration for sandboxed containers, primarily focusing on NVIDIA GPU support via `nvproxy` and TPU support via `tpuproxy`. These mechanisms allow containers to leverage hardware capabilities for compute, machine learning, and graphics operations by proxying driver requests from the sandbox to the host's hardware drivers.

## Overview

gVisor's hardware acceleration strategy is based on **ioctl proxying**. Instead of providing direct hardware access, the Sentry kernel emulates device files (like `/dev/nvidia0` or `/dev/vfio/vfio`) and intercepts device-specific system calls. These calls are validated against a version-specific ABI and then forwarded to the host's actual device drivers.

### Key Components

*   **nvproxy**: Proxies the NVIDIA GPU Linux kernel driver. It manages complex object lifecycles and handles the unstable NVIDIA driver ABI [pkg/sentry/devices/nvproxy/nvproxy.go:15-25]().
*   **tpuproxy**: Provides access to Google TPUs by proxying the Gasket and VFIO driver interfaces [runsc/cmd/chroot.go:158-170]().
*   **ABI Versioning**: A system to track and support specific versions of host drivers, ensuring that the Sentry correctly understands the structure of intercepted ioctls [pkg/sentry/devices/nvproxy/version.go:88-107]().

**Hardware Acceleration Architecture**

```mermaid
graph TB
    subgraph Sandbox["gVisor Sandbox"]
        App["Application Process<br>(CUDA / PyTorch / JAX)"]
        Sentry["Sentry Kernel<br>(pkg/sentry/kernel)"]
        App -->|"ioctl / mmap"| Sentry
    end

    subgraph Proxies["Proxy Subsystem"]
        NVProxy["nvproxy<br>(pkg/sentry/devices/nvproxy)"]
        TPUProxy["tpuproxy<br>(runsc/cmd/util/tpu.go)"]
        Sentry --> NVProxy
        Sentry --> TPUProxy
    end

    subgraph Host["Host OS"]
        NVDriver["NVIDIA Driver<br>(/dev/nvidia*)"]
        TPUDriver["TPU Driver<br>(/dev/vfio/*)"]
        NVProxy -->|"Forwarded ioctl"| NVDriver
        TPUProxy -->|"Forwarded ioctl"| TPUDriver
    end

    subgraph Hardware["Physical Hardware"]
        GPU["NVIDIA GPU"]
        TPU["Google TPU"]
        NVDriver --> GPU
        TPUDriver --> TPU
    end
```

Sources: [pkg/sentry/devices/nvproxy/nvproxy.go:15-25](), [runsc/cmd/chroot.go:158-170]()

## nvproxy: NVIDIA Driver Proxy

The `nvproxy` package implements proxying for the NVIDIA GPU Linux kernel driver. It supports specific GPU architectures including T4, L4, A100, A10G, and H100 [pkg/sentry/devices/nvproxy/nvproxy.go:15-19](). Because the NVIDIA driver interface is unstable and changes between versions, `nvproxy` implements a strict ABI matching system.

### Architecture and Lifecycle
`nvproxy` registers several device implementations in the Sentry's VFS:
*   **Frontend Devices**: `/dev/nvidia#` and `/dev/nvidiactl`, implemented by `frontendDevice` [pkg/sentry/devices/nvproxy/frontend.go:44-47]().
*   **UVM Device**: `/dev/nvidia-uvm`, implemented by `uvmDevice` [pkg/sentry/devices/nvproxy/uvm.go:39-41]().

When an application opens these files, `nvproxy` opens the corresponding file on the host and maintains a mapping between the sandboxed file description (`frontendFD` or `uvmFD`) and the host file descriptor [pkg/sentry/devices/nvproxy/frontend.go:61-87]().

### Driver ABI Management
The Sentry maintains a global map of supported driver versions [pkg/sentry/devices/nvproxy/version.go:133-134](). Each version defines a `driverABI` struct which contains dispatch tables for:
*   **Frontend Ioctls**: Handlers for base NVIDIA driver commands [pkg/sentry/devices/nvproxy/version.go:92]().
*   **UVM Ioctls**: Handlers for Unified Virtual Memory commands [pkg/sentry/devices/nvproxy/version.go:93]().
*   **Control Commands**: Nested commands within `NV_ESC_RM_CONTROL` [pkg/sentry/devices/nvproxy/version.go:94]().
*   **Allocation Classes**: Handlers for resource allocation based on class ID [pkg/sentry/devices/nvproxy/version.go:95]().

For details on the proxying pipeline and object tracking, see [nvproxy: NVIDIA Driver Proxy](#8.1).

Sources: [pkg/sentry/devices/nvproxy/nvproxy.go:15-19](), [pkg/sentry/devices/nvproxy/version.go:88-107](), [pkg/sentry/devices/nvproxy/frontend.go:41-60]()

## TPU Proxy Support

gVisor provides TPU acceleration by proxying the Gasket (Google ASIC Software, Kernel Extensions, and Tools) and VFIO interfaces. This allows sandboxed workloads (like those using JAX or TensorFlow) to communicate with TPU hardware.

### TPU Proxy Components
The `tpuproxy` implementation focuses on proxying the necessary system calls to the host TPU drivers. It handles:
*   **VFIO Ioctls**: Commands for memory management and device control [pkg/abi/tpu/tpu.go:1-50]().
*   **Chroot Integration**: `runsc` sets up a minimal procfs and mounts TPU device files into the sandbox's chroot to allow the Sentry to access host devices [runsc/cmd/chroot.go:158-170]().
*   **Memory Mapping**: Securely forwarding `mmap` requests to the host TPU file descriptors.

### Seccomp Isolation
TPU support includes specific seccomp filter extensions that allow the Sentry to perform necessary host operations while maintaining isolation. These filters permit the `ioctl` commands required by the TPU runtime [pkg/sentry/devices/nvproxy/seccomp_filters.go:129-145]().

Sources: [runsc/cmd/chroot.go:158-170](), [pkg/abi/tpu/tpu.go:1-50]()

## Hardware Acceleration Code Map

This diagram maps the high-level hardware acceleration concepts to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Sentry Code Space"
        NVP["nvproxy.nvproxy<br>(pkg/sentry/devices/nvproxy/nvproxy.go)"]
        DABI["nvproxy.driverABI<br>(pkg/sentry/devices/nvproxy/version.go)"]
        FFD["nvproxy.frontendFD<br>(pkg/sentry/devices/nvproxy/frontend.go)"]
        UFD["nvproxy.uvmFD<br>(pkg/sentry/devices/nvproxy/uvm.go)"]
        SF["nvproxy.Filters<br>(pkg/sentry/devices/nvproxy/seccomp_filters.go)"]
    end

    subgraph "ABI Definition Space"
        NVGPU["pkg/abi/nvgpu"]
        TPU_ABI["pkg/abi/tpu"]
        NV_ALLOC["nvgpu.NV_ESC_RM_ALLOC<br>(pkg/abi/nvgpu/frontend.go)"]
        UVM_INIT["nvgpu.UVM_INITIALIZE<br>(pkg/abi/nvgpu/uvm.go)"]
    end

    FFD -->|"uses"| DABI
    UFD -->|"uses"| DABI
    NVP -->|"manages"| DABI
    DABI -->|"references"| NV_ALLOC
    DABI -->|"references"| UVM_INIT
    SF -->|"references"| NVGPU
```

Sources: [pkg/sentry/devices/nvproxy/version.go:88-107](), [pkg/sentry/devices/nvproxy/nvproxy.go:83-91](), [pkg/sentry/devices/nvproxy/seccomp_filters.go:129-145]()

## GPU and TPU Testing

Hardware acceleration is validated through a specialized test infrastructure that includes:
*   **CUDA Compatibility Matrix**: Ensuring various CUDA toolkit versions (e.g., 12.8) work correctly with proxied driver versions [test/gpu/cuda_test.go:114-125]().
*   **Workload Integration Tests**: Running real-world applications like PyTorch, Ollama, Stable Diffusion, and vLLM inside the sandbox [test/gpu/BUILD:22-53]().
*   **Ioctl Sniffer**: A tool used to record and analyze driver ioctls to aid in supporting new driver versions [test/gpu/BUILD:155-164]().
*   **Parity Testing**: Tests that ensure `nvproxy`'s internal ABI definitions match the actual NVIDIA driver source code [pkg/sentry/devices/nvproxy/BUILD:116-128]().

For details on the testing framework and benchmark tests, see [GPU and TPU Testing](#8.2).

Sources: [test/gpu/BUILD:8-193](), [pkg/sentry/devices/nvproxy/BUILD:116-128](), [test/gpu/cuda_test.go:114-125]()

## Child Pages

- [nvproxy: NVIDIA Driver Proxy](#8.1): Detailed documentation on the ioctl proxying pipeline, ABI versioning, and object lifecycle tracking.
- [GPU and TPU Testing](#8.2): Overview of the GPU/TPU test infrastructure, compatibility matrices, and integration tests.

---

