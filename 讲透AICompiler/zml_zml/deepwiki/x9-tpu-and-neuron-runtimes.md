<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page TPU and Neuron Runtimes · fetched 2026-11-17 -->

# TPU and Neuron Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/zml-smi/platforms/nvml/BUILD.bazel](bin/zml-smi/platforms/nvml/BUILD.bazel)
- [platforms/cuda/BUILD.bazel](platforms/cuda/BUILD.bazel)
- [platforms/cuda/compat_probe.zig](platforms/cuda/compat_probe.zig)
- [platforms/neuron/BUILD.bazel](platforms/neuron/BUILD.bazel)
- [platforms/neuron/neuron.bzl](platforms/neuron/neuron.bzl)
- [platforms/neuron/nki_kernel.zig](platforms/neuron/nki_kernel.zig)
- [platforms/neuron/requirements.lock.txt](platforms/neuron/requirements.lock.txt)
- [platforms/rocm/BUILD.bazel](platforms/rocm/BUILD.bazel)
- [platforms/tpu/BUILD.bazel](platforms/tpu/BUILD.bazel)
- [platforms/tpu/tpu.bzl](platforms/tpu/tpu.bzl)
- [tools/neuron/ingest.sh](tools/neuron/ingest.sh)
- [tools/neuron/profile.sh](tools/neuron/profile.sh)
- [tools/neuron/server.sh](tools/neuron/server.sh)
- [tools/neuron/summary.sh](tools/neuron/summary.sh)
- [zml/attention/nki/BUILD.bazel](zml/attention/nki/BUILD.bazel)

</details>



## Purpose and Scope

This page documents ZML’s support for Google Cloud TPUs and AWS Neuron (Trainium/Inferentia) runtimes. These specialized AI accelerators are integrated into ZML’s runtime system as PJRT plugins, enabling efficient execution of ML models. This includes details on runtime discovery, plugin loading, platform detection, custom kernel compilation (NKI kernels for Neuron), and TPU-specific ragged paged attention support. 

---

## Runtime Plugin Architecture

ZML treats TPU and Neuron as dynamic PJRT backend plugins loaded at runtime. Each runtime maintains a sandbox environment bundling necessary shared libraries, compiler binaries, and resources. The runtime enables ZML to interface uniformly with TPU and Neuron devices through a PJRT `Api` interface.

The diagram below illustrates the plugin loading process, bridging concepts like system platform checks to the Zig loader functions and shared libraries:

```mermaid
graph TD
    subgraph "ZML Platform Discovery"
        Platform["zml.Platform.loadRuntime()"] --> NLoad["platforms/neuron/neuron.zig::load()"]
        Platform --> TLoad["platforms/tpu/tpu.zig::load()"]
    end

    subgraph "Neuron Runtime Plugin Loading"
        NLoad --> EC2Check["platforms/neuron/neuron.zig::isRunningOnEC2()"]
        EC2Check --> DevCheck["/dev/neuron0 check"]
        DevCheck --> RLoc["bazel.runfiles.rlocation()"]
        RLoc --> Dlopen["pjrt.Api.loadFrom(path)"]
        Dlopen --> LibNeuron["libpjrt_neuron.so (PJRT Neuron Plugin)"]
    end

    subgraph "TPU Runtime Plugin Loading"
        TLoad --> GCPCheck["platforms/tpu/tpu.zig::isOnGCP()"]
        GCPCheck --> RLocTPU["bazel.runfiles.rlocation()"]
        RLocTPU --> DlopenTPU["pjrt.Api.loadFrom(path)"]
        DlopenTPU --> LibTPU["libpjrt_tpu.so (PJRT TPU Plugin)"]
    end

    LibNeuron --> PJRTApi["PJRT_Api interface"]
    LibTPU --> PJRTApi
```

**Sources:** [platforms/neuron/neuron.zig:101-149](), [platforms/tpu/tpu.zig:20-60]()

---

## Google TPU Runtime

### Overview

The Google TPU runtime enables ZML to utilize TPU accelerators via a well-packaged PJRT plugin based on Google's `libtpu`. The plugin is distributed as a Python wheel, which the Bazel build extracts and repackages. At runtime, the plugin is loaded dynamically, and ZML performs environment checks to avoid hanging calls on non-GCP platforms.

### Build and Packaging

- `tpu_packages` is a Bazel module extension that fetches the TPU Python wheel containing `libtpu-*.whl` from Google Storage [platforms/tpu/tpu.bzl:3-20]().
- The wheel artifact is unpacked, and the relevant shared library `libpjrt_tpu.so` is made available in an isolated sandboxed directory.
- The `platforms/tpu/BUILD.bazel` file declares the `libzml_tpu` and `tpu` Zig library targets that depend on this.

### Platform Validation

Due to the TPU runtime querying the GCP metadata server (which can block indefinitely on non-GCP machines), a strict platform check is performed before loading:

- `isOnGCP()` reads `/sys/devices/virtual/dmi/id/product_name` and returns true if it equals `"Google Compute Engine"` [platforms/tpu/tpu.zig:20-33]().
- This prevents loading the plugin on unsupported hardware, avoiding hangs.

### Ragged Paged Attention

ZML includes a TPU-specific "ragged paged" attention implementation for efficient memory usage and kernel dispatch:

- Implemented as a Zig library `ragged_paged` in `platforms/tpu/ragged_paged.zig`.
- Depends on the `mosaic_tpu_builder` kernel builder and MLIR bindings [platforms/tpu/BUILD.bazel:29-39]().

---

## AWS Neuron Runtime (Trainium/Inferentia)

### Overview

ZML supports AWS Neuron devices (`inf1`, `inf2`, `trn1`, `trn2`) with a robust runtime integration that includes:

- Neuron runtime library management (NRT and NCFW).
- A proxy PJRT plugin that loads the Neuron PJRT implementation and exposes a uniform API.
- Integration with the Neuron compiler toolchain, exposing hermetic compiler binaries (`neuronx-cc`, `nki-cc`) sandboxed for secure compilation of NKI kernels.
- Python language shims and support libraries to run Neuron's compiler infrastructure within Bazel.

### Hardware Detection and Instance Enumeration

- `Family` (enum) defines Neuron hardware families like `inf2`, `trn1`, `trn2` [platforms/neuron/neuron.zig:21-49]().
- `Instance` struct represents local hardware instance, querying via `nrt_get_instance_info()` [platforms/neuron/neuron.zig:64-80]().
- `instance()` is the accessor function returning the current Neuron instance or error [platforms/neuron/neuron.zig:82-95]().

### Plugin Structure and Sandbox

The Neuron integration is composed of multiple components:

```mermaid
graph TB
    subgraph "Neuron PJRT Plugin Components"
        LibPJRTNeuron["libpjrt_neuron.so"] --> ZigLib["platforms/neuron/neuron.zig"]
        ZigLib --> ZmlxNeuron["libzmlxneuron.so (runtime wrapper)"]
        ZigLib --> NrtLib["libneuron_nrt.so"]
        NrtLib --> NcfwLib["libneuron_ncfw.so"]

        Compiler["neuronx-cc (Python Binary)"] --> Shim["neuronx_cc_shim.py"]
        Compiler --> LibPython["libpython.so via libpython zig_library"]
        
        NKICompiler["nki-cc (NKI Compiler)"] --> NKIKernelCompiler["nki_kernel_compiler.py"]
        NKICompiler --> LibPython
    end
```

- `libpjrt_neuron.so` is a proxy PJRT plugin implemented in Zig (`platforms/neuron/libzml_neuron.zig`) that initializes the environment and loads Neuron runtime libraries [platforms/neuron/BUILD.bazel:12-34]().
- The runtime libraries `libneuron_nrt.so` and `libneuron_ncfw.so` come from AWS Neuron Debian packages managed and patch-elfed to avoid symbol conflicts [platforms/neuron/BUILD.bazel:85-110]().
- The Neuron compiler (`neuronx-cc`) and NKI compiler (`nki-cc`) are Python binaries wrapped by Zig launchers, dependent on a Python embedding library (`libpython`) to perform compilation tasks in the sandbox [platforms/neuron/BUILD.bazel:36-47, 63-72, 106-122]().
- The NKI kernel compilation code (`nki_kernel.zig`) provides facilities to compile custom kernels via subprocess calls to `nki-cc`, managing JSON-based requests and results [platforms/neuron/nki_kernel.zig:11-160]().

### Platform Validation for Neuron

To validate that the runtime is running on a proper Neuron instance, the loader checks:

- The system vendor is `"Amazon EC2"` by reading `/sys/devices/virtual/dmi/id/sys_vendor` [platforms/neuron/neuron.zig:106-119]() to confirm execution on an EC2 Neuron instance.
- The device file `/dev/neuron0` exists to confirm hardware visibility [platforms/neuron/neuron.zig:101-104]().
- These checks guard against loading the Neuron runtime on incompatible platforms.

---

## Integration and Build Configuration

### Bazel Build Integration

- `platforms/neuron/BUILD.bazel` defines Zig shared libraries, Python binaries, and C imports that collectively compose the Neuron runtime sandbox [platforms/neuron/BUILD.bazel:12-184]().
- `platforms/tpu/BUILD.bazel` includes the TPU Zig libraries and links to the external `libzml_tpu` dependency resolved from the Python wheel [platforms/tpu/BUILD.bazel:1-39]().

### Runtime Enablement

- The Neuron runtime defines an `isEnabled()` function that returns `true` if the `ZML_RUNTIME_NEURON` C define is present [platforms/neuron/neuron.zig:97-99]().
- The TPU runtime has a similar `isEnabled()` returning true if `ZML_RUNTIME_TPU` define is present [platforms/tpu/tpu.zig:12-14]().

These flags enable runtime conditional inclusion and plugin loading by the `zml.Platform` abstraction.

---

## References Summary Diagram: Runtime System to Code Entities

```mermaid
graph LR
    subgraph RuntimeSystem["ZML Runtime System"]
        Platform["zml.Platform"]
        PJRTApi["pjrt.Api"]
    end

    subgraph TPUBackend["Google TPU Runtime"]
        TpuLib["libpjrt_tpu.so"]
        TpuLoad["platforms/tpu/tpu.zig::load()"]
        RaggedPaged["platforms/tpu/ragged_paged.zig"]
    end

    subgraph NeuronBackend["AWS Neuron Runtime"]
        NeuronLib["libpjrt_neuron.so"]
        NeuronLoad["platforms/neuron/neuron.zig::load()"]
        NkiKernel["platforms/neuron/nki_kernel.zig"]
        NeuronXCC["neuronx-cc (Python)"]
        NkiCC["nki-cc (Python)"]
        LibPython["libpython (embedding)"]
    end

    Platform -->|loads| TpuLoad --> TpuLib --> PJRTApi
    Platform -->|loads| NeuronLoad --> NeuronLib --> PJRTApi
    NeuronLoad --> NkiKernel
    NkiKernel -.-> NkiCC
    NkiCC -.-> LibPython
    NeuronXCC -.-> LibPython
```

---

## Summary

- ZML supports TPU and Neuron runtimes as PJRT plugins loaded dynamically.
- TPU runtime depends on GCP environment checks and packages Google’s `libtpu` PJRT plugin baked from wheels.
- Neuron runtime integrates AWS Neuron hardware info, runtime libraries, and a sandboxed compiler toolchain including NKI kernel compilation.
- Both runtimes include infrastructure for runtime detection, environment verification, and Bazel build system packaging.
- TPU-specific ragged paged attention kernels enable efficient memory access patterns on TPU hardware.
- The Neuron backend includes complex tooling like Python-based compilers (`neuronx-cc`, `nki-cc`), and tightly manages runtime dependencies inside Bazel sandboxes.

---

**Sources:**
- [platforms/neuron/neuron.zig:81-149]()
- [platforms/neuron/nki_kernel.zig:10-160]()
- [platforms/neuron/BUILD.bazel:12-184]()
- [platforms/tpu/tpu.zig:12-60]()
- [platforms/tpu/BUILD.bazel:1-39]()
- [platforms/tpu/tpu.bzl:3-20]()

---

