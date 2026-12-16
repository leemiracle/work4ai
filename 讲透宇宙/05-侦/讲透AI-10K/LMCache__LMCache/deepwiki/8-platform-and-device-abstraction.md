<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 8 Platform and Device Abstraction · fetched 2026-11-19 -->

# Platform and Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/musa/ac_dec_musa.mu](csrc/musa/ac_dec_musa.mu)
- [csrc/musa/ac_enc_musa.mu](csrc/musa/ac_enc_musa.mu)
- [csrc/musa/cachegen_kernels_musa.h](csrc/musa/cachegen_kernels_musa.h)
- [csrc/musa/cal_cdf_musa.mu](csrc/musa/cal_cdf_musa.mu)
- [csrc/musa/pybind_musa.mu](csrc/musa/pybind_musa.mu)
- [lmcache/v1/platform/cache_context.py](lmcache/v1/platform/cache_context.py)
- [lmcache/v1/platform/devices/cpu/cache_context.py](lmcache/v1/platform/devices/cpu/cache_context.py)
- [lmcache/v1/platform/devices/cuda/cache_context.py](lmcache/v1/platform/devices/cuda/cache_context.py)
- [lmcache/v1/platform/devices/musa/cache_context.py](lmcache/v1/platform/devices/musa/cache_context.py)
- [lmcache/v1/platform/devices/musa/device_ops.py](lmcache/v1/platform/devices/musa/device_ops.py)
- [lmcache/v1/platform/devices/npu/cache_context.py](lmcache/v1/platform/devices/npu/cache_context.py)
- [setup_extensions/build_profiles/musa.py](setup_extensions/build_profiles/musa.py)
- [tests/v1/multiprocess/test_mq_handler_helpers.py](tests/v1/multiprocess/test_mq_handler_helpers.py)
- [tests/v1/multiprocess/test_native_state_lookup.py](tests/v1/multiprocess/test_native_state_lookup.py)
- [tests/v1/platform/devices/musa/test_cachegen_musa.py](tests/v1/platform/devices/musa/test_cachegen_musa.py)
- [tests/v1/platform/test_device_ops.py](tests/v1/platform/test_device_ops.py)

</details>



## Purpose and Scope

This page provides a high-level overview of LMCache's multi-hardware platform layer, which handles device detection, hardware abstraction via the `DeviceOps` plugin architecture, native compiled kernels, and KV format layout invariance [docs/design/v1/platform/device_ops_design.md:1-16](). 

Key responsibilities include:
1. **Device Detection and Ops Abstraction (`DeviceOps`):** Decoupling hardware-specific operations via a strategy base class (`DeviceOps`) and dynamic registry lookup (`resolve_device_ops`) [docs/design/v1/platform/device_ops_design.md:7-16]().
2. **External Device Plugins:** Allowing third-party hardware accelerators to register via standard Python entry points (`lmcache.device_plugins`) [docs/design/v1/platform/device-plugin-architecture.md:21-30]().
3. **Native Kernels & KV Formats:** Managing compiled C++ kernels (`csrc`) and layout-invariant KV cache specifications [docs/design/v1/platform/device_ops_design.md:24-27]().

For detailed sub-topics, see the child pages:
- [Device Ops and Plugin Architecture](#8.1) — DeviceOps interface, device specs and detection, per-device plugins (CUDA, ROCm, SYCL/XPU, MUSA, MLU, NPU, RBLN, Neuron), cache contexts and streams.
- [Native Kernels (csrc)](#8.2) — CUDA/SYCL/MUSA kernels in csrc: block transfer, blend kernels, cachegen codec, event recorder, lmcache_native module and torch_ops fallbacks.
- [KV Formats and Layout Invariance](#8.3) — gpu_connector/kv_format specs and detectors, layout-invariant design, per-layer tuple formats and format normalization.
- [GPU Direct Storage Backends](#8.4) — gds_backends (cufile, hipfile, mufile, phx, ugds), driver discovery, gds_context and GDS-backed L1 memory.

Sources: [docs/design/v1/platform/device_ops_design.md:1-16](), [docs/design/v1/platform/device-plugin-architecture.md:21-30]()

---

## System Architecture and Platform Abstraction

The platform and device abstraction layer uses an inheritance-based strategy pattern where `DeviceOps` supplies a pure-torch baseline and hardware subclasses selectively bind compiled native modules [docs/design/v1/platform/device_ops_design.md:12-16]().

Title: Platform and Device Abstraction Architecture
```mermaid
graph TB
    subgraph "Detection_Layer"
        Detect["_device_detect.py"] --> Reg["_build_backend_registry()"]
        Reg --> Spec["DeviceSpec Base Class"]
    end

    subgraph "Ops_Abstraction"
        Spec --> Ops["DeviceOps Base Class"]
        Ops --> TorchBase["torch_ops.py Baseline"]
        Ops -. subclass .-> CudaOps["CudaDeviceOps"]
        Ops -. subclass .-> MusaOps["MusaDeviceOps"]
        Ops -. subclass .-> XpuOps["XpuDeviceOps"]
    end

    subgraph "Plugin_System"
        Plugins["lmcache.device_plugins EntryPoints"] -.-> Spec
    end
```
Sources: [docs/design/v1/platform/device_ops_design.md:12-16](), [docs/design/v1/platform/device-plugin-architecture.md:21-30](), [lmcache/v1/platform/__init__.py:50-54]()

For interface specifications, see [Device Ops and Plugin Architecture](#8.1). For native execution details, see [Native Kernels (csrc)](#8.2).

---

## Device Discovery and Resolution Flow

Device and backend resolution occurs dynamically at runtime, prioritizing explicit environment configuration (`LMCACHE_DEVICE_BACKEND`) over automatic availability probing [docs/design/v1/platform/device-plugin-architecture.md:63-90]().

Title: Device Resolution Sequence
```mermaid
sequenceDiagram
    participant Caller as "Client / Runtime"
    participant Platform as "lmcache.v1.platform"
    participant Registry as "_build_backend_registry()"
    participant Spec as "DeviceSpec"

    Caller->>Platform: "resolve_device_ops(device_type)"
    Platform->>Registry: "_resolve_device_spec(device_type)"
    Registry->>Spec: "Check is_available() & Environment Variables"
    Spec-->>Registry: "Selected DeviceSpec"
    Registry-->>Platform: "Cached DeviceSpec Instance"
    Platform->>Spec: "get_ops() / ensure_native()"
    Spec-->>Caller: "Initialized DeviceOps Instance"
```
Sources: [docs/design/v1/platform/__init__.py:130-181](), [docs/design/v1/platform/device-plugin-architecture.md:63-90]()

For format normalization and layout handling, see [KV Formats and Layout Invariance](#8.3). For direct storage mechanisms, see [GPU Direct Storage Backends](#8.4).

---

## Summary of Sub-Topics and Navigation

| Sub-Topic | Description | See Page |
|---|---|---|
| Device Ops and Plugin Architecture | DeviceOps interface, device specs and detection, per-device plugins, cache contexts. | [Device Ops and Plugin Architecture](#8.1) |
| Native Kernels (csrc) | CUDA/SYCL/MUSA kernels, block transfer, blend kernels, cachegen codec, torch fallbacks. | [Native Kernels (csrc)](#8.2) |
| KV Formats and Layout Invariance | gpu_connector/kv_format specs, layout-invariant design, per-layer tuple formats. | [KV Formats and Layout Invariance](#8.3) |
| GPU Direct Storage Backends | gds_backends (cufile, hipfile, mufile, phx, ugds), driver discovery, GDS L1 memory. | [GPU Direct Storage Backends](#8.4) |

Sources: [docs/design/v1/platform/device_ops_design.md:1-16](), [docs/design/v1/platform/device-plugin-architecture.md:1-30]()

---

