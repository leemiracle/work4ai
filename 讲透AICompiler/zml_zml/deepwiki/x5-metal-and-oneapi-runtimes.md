<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page Metal and OneAPI Runtimes · fetched 2026-11-17 -->

# 3.3.5 Metal and OneAPI Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/http_aea_archive.bzl](bazel/http_aea_archive.bzl)
- [platforms/metal/BUILD.bazel](platforms/metal/BUILD.bazel)
- [platforms/metal/metal_toolchain.BUILD.bazel](platforms/metal/metal_toolchain.BUILD.bazel)
- [platforms/oneapi/BUILD.bazel](platforms/oneapi/BUILD.bazel)
- [platforms/oneapi/libzml_oneapi.BUILD.bazel](platforms/oneapi/libzml_oneapi.BUILD.bazel)
- [platforms/oneapi/oneapi.bzl](platforms/oneapi/oneapi.bzl)
- [platforms/oneapi/oneapi.zig](platforms/oneapi/oneapi.zig)
- [platforms/oneapi/packages.lock.json](platforms/oneapi/packages.lock.json)
- [platforms/oneapi/packages.yaml](platforms/oneapi/packages.yaml)
- [platforms/oneapi/zmlxoneapi.zig](platforms/oneapi/zmlxoneapi.zig)
- [third_party/rules_distroless/accept-nospace-version-constraints.patch](third_party/rules_distroless/accept-nospace-version-constraints.patch)

</details>



This section documents the two hardware acceleration backends supported by ZML for Apple Metal and Intel OneAPI (Level-Zero) platforms. It covers the architecture, packaging, major components, runtime environment setup, and key code entities that implement these backends. Both aim to provide efficient ML model execution leveraging vendor-specific runtimes and device capabilities within ZML's extensible runtime system.

---

## Apple Metal Backend

The Metal runtime backend enables ZML to run on Apple platforms (macOS, iOS) using Apple's Metal API. This implementation involves specialized toolchains, dynamic libraries, and custom kernels for attention and mixture-of-experts (MoE) operators tailored for Metal devices.

### Key Features and Components

- **AEA toolchain archives**: Apple Encrypted Archive (AEA) format archives contain the Metal compiler toolchain assets. ZML integrates these pre-packaged archives into its build system, extracting and embedding the Metal toolchain for compiling and linking Metal shaders.
- **`libzml_metal` library**: A core dynamic library exposing Metal device management, buffer interaction, and custom kernel dispatch. This library is linked into the ZML binary on Metal-enabled builds.
- **Metal attention and MoE kernels**: Highly optimized Metal shader kernels are implemented to accelerate common ML primitives such as attention mechanisms and mixture of experts.

### Packaging and Build

In Bazel build files (`platforms/metal/BUILD.bazel`), the Metal runtime includes:

- A `copy_to_directory` rule that packages and exposes the Apple Metal toolchain binaries and libraries (e.g., the Metal compiler and runtime components) from the external `@metal_toolchain` dependency.
- A `cc_library` providing the `libzml_metal` interface, which depends on the packaged toolchain.
- A `zig_library` named `metal` that imports the Zig implementation (`metal.zig`), depending on core ZML components and the `libzml_metal` library.
- The toolchain and libraries are conditionally included based on the platform, activated on Apple macOS targets.

This arrangement bundles the compiler binaries and runtime libraries necessary for JIT-compiling and running Metal GPU kernels inside ZML.

### Build Snippet (key points):

```bazel
copy_to_directory(
    name = "metal_toolchain",
    srcs = [
        "@metal_toolchain//:metal_compile_runtime",
        "@metal_toolchain//:metal_compile_tools",
    ],
    out = "metal_toolchain",
    include_external_repositories = ["**"],
    replace_prefixes = {
        "Metal.xctoolchain/usr/metal/32023": ".",
    },
    target_compatible_with = ["@platforms//os:macos"],
)

cc_library(
    name = "libzml_metal",
    hdrs = ["metal.h"],
    data = [":metal_toolchain"],
    tags = ["manual"],
    deps = ["@libzml_metal"],
)

zig_library(
    name = "metal",
    import_name = "platforms/metal",
    main = "metal.zig",
    tags = ["manual"],
    visibility = ["//visibility:public"],
    deps = [
        "//pjrt",
        "//platforms:options",
        ":libzml_metal",
        "//bazel",
        "//stdx",
        "@rules_zig//zig/runfiles",
    ],
)
```

Sources: `platforms/metal/BUILD.bazel` [lines 1-46]()

---

## Intel OneAPI / Level-Zero Backend

ZML supports acceleration on Intel GPUs using Intel's OneAPI stack, especially leveraging the Level-Zero driver model. The OneAPI runtime encapsulates environment setup, dynamic library loading shims, and packaging of the requisite Intel OneAPI runtime ecosystem.

### Packaging and Runtime Setup

- The OneAPI runtime and dependencies are packaged as a sandboxed Bazel package (`platforms/oneapi/libzml_oneapi.BUILD.bazel`), which bundles shared libraries from the Intel OneAPI suite such as DNNL, TBB, MKL, CCL, SYCL runtimes, Level-Zero, and supporting libraries.
- Patchelf steps adjust sonames and rpaths to enable relocatable loading within the sandbox.
- Additional transitive dependencies like system libraries (libnl, libnuma) and Intel-specific drivers (libigc, libigdgmm) are included for Linux AMD64 compatibility.
- The sandbox is assembled to provide the runtime components necessary to run SYCL/DPC++ compiled ZML code and Level-Zero GPU management.

### OneAPI Loader Shim (`zmlxoneapi`)

- To avoid dynamic loader conflicts with system-installed libraries, a Zig-written loader wrapper `zmlxoneapi.zig` provides the `zmlxoneapi_dlopen` function.
- This shim intercepts dynamic library load calls, rewriting library paths to point into ZML's runtime sandbox directory, ensuring correct linkage of libraries like `libze_loader.so.1`, `libsycl.so.9`, and `libmkl_core.so.3`.
- It reduces runtime dependency issues and facilitates shipping a consistent, tested OneAPI runtime bundle with ZML.

### OneAPI Runtime Initializer (`oneapi.zig`)

- The `oneapi.zig` file contains functions that detect the presence of OneAPI capable devices on the host by checking the render nodes in `/dev/dri`.
- It also configures environment variables critical for OneAPI's runtime behavior such as `CCL_LOG_LEVEL`, `CCL_ATL_TRANSPORT`, and Level-Zero driver paths.
- The runtime loader performs runfiles resolution to locate the OneAPI sandbox directory, sets up driver symbolic links, and loads the OneAPI PJRT plugin shared library.

### Build Snippet (key points):

```bazel
zig_shared_library(
    name = "zmlxoneapi",
    main = "zmlxoneapi.zig",
    shared_lib_name = "libzmlxoneapi.so.0",
    target_compatible_with = ["@platforms//os:linux"],
    visibility = ["@libzml_oneapi//:__subpackages__"],
    zigopts = ["-fno-stack-check"],
    deps = ["//stdx"],
)

cc_library(
    name = "libzml_oneapi",
    hdrs = ["oneapi.h"],
    tags = ["manual"],
    deps = ["@libzml_oneapi"],
)

zig_library(
    name = "oneapi",
    import_name = "platforms/oneapi",
    main = "oneapi.zig",
    tags = ["manual"],
    visibility = ["//visibility:public"],
    deps = [
        "//bazel",
        "//pjrt",
        "//platforms:options",
        "//stdx",
        "@rules_zig//zig/runfiles",
        ":libzml_oneapi",
    ],
)
```

### Key environment variables set in `setupOneAPIEnv`:

| Variable                      | Value                         | Effect                                                                        |
|-------------------------------|-------------------------------|-------------------------------------------------------------------------------|
| `CCL_LOG_LEVEL`                | Default `error` or inherited | Control Collective Communication Library (CCL) logging level                 |
| `CCL_ATL_TRANSPORT`            | `"ofi"`                      | Network transport used by CCL                                                  |
| `FI_PROVIDER`                  | `"shm"`                      | Fabric interface provider                                                     |
| `XLA_ONECCL_COLLECTIVE_PERMUTE_BYPASS_SYCL_P2P` | `"1"`                  | Workaround for known SYCL peer-to-peer memcpy issue                           |
| `ONEAPI_DEVICE_SELECTOR`       | `"level_zero:*"`              | Use Level-Zero selector for devices                                           |
| `ZE_ENABLE_ALT_DRIVERS`        | Path to `libze_intel_gpu.so.1` | Enable alternate Level-Zero driver                                           |

### Dynamic Loading Shim Behavior

The loader shim `zmlxoneapi_dlopen` rewrites requested library names to sandbox paths ensuring that when the runtime or plugins call `dlopen` for `libsycl.so` or Level-Zero libraries, it loads the sandboxed version instead of the system-installed one.

Example replacement mapping:

| Requested Library         | Mapped Sandbox Path                    |
|--------------------------|---------------------------------------|
| `libOpenCL.so`           | `${sandbox_dir}/lib/libOpenCL.so.1`   |
| `libze_loader.so`        | `${sandbox_dir}/lib/libze_loader.so.1`|
| `libsycl.so`             | `${sandbox_dir}/lib/libsycl.so.9`     |
| `libmkl_core.so`         | `${sandbox_dir}/lib/libmkl_core.so.3` |

Sources:  
- `platforms/oneapi/oneapi.bzl` [lines 1-201]()  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` [lines 1-155]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  

---

## Data Flow and Runtime Interactions

### Apple Metal Backend Flow

```mermaid
flowchart LR
    A[ZML Application] -->|Link| B[libzml_metal.so]
    B -->|Uses| C[Metal Toolchain (AEA archives)]
    B --> D[Metal API Runtime]
    D -->|Dispatch| E[Metal Attention/MoE Kernels]
    E --> F[GPU Execution]

    subgraph Apple Metal Toolchain Packaging
        C
    end

    subgraph Metal Kernel Invocation
        D --> E
    end
```

- ZML loads `libzml_metal` which embeds the Apple Metal toolchain extracted from encrypted archives (AEA format).
- The Metal runtime uses Metal API to manage GPU resources and dispatch highly optimized attention and MoE kernels.
- These kernels are implemented in Metal shading language and JIT-compiled using the embedded Metal toolchain.
- The GPU executes the kernels, returning results to ZML buffers.

Sources: `platforms/metal/BUILD.bazel` [lines 1-46]()

### Intel OneAPI Backend Flow

```mermaid
flowchart LR
    A[ZML Application] -->|Load| B[OneAPI PJRT Plugin: libzml_oneapi.so]
    B -->|Uses| C[OneAPI Runtime Sandbox]
    C --> D[Intel Level-Zero & SYCL Libraries]
    D --> E[Intel GPU Device]
    B --> F[zmlxoneapi_dlopen shim]
    F --> C

    subgraph OneAPI Packaging Sandbox
        C -->|Contains| D
    end

    subgraph Dynamic Loader Shim
        F
    end
```

- The ZML runtime attempts to load the OneAPI PJRT plugin via `libzml_oneapi.so`.
- This library depends on many Intel OneAPI runtime libraries packaged inside a sandbox directory to ensure consistent environment and versioning.
- The `zmlxoneapi_dlopen` shim intercepts dynamic linker calls, adjusting library paths to mapped sandbox paths for correct library resolution.
- Level-Zero and SYCL runtimes manage the Intel GPU device and kernel dispatch.
- The PJRT API exposed by this plugin integrates with ZML runtime scheduling and execution.

Sources:  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` [lines 1-155]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  

---

## Code Entities Bridging Concepts and Implementation

### Mapping System Components to Code Symbols

```mermaid
graph TD
    ZML_App["ZML Application"]
    Metal_Lib["libzml_metal (cc_library)"]
    Metal_Zig["platforms/metal:metal (zig_library)"]
    Metal_Toolchain["Apple Metal AEA Archives"]
    Metal_Kernels["Metal Attention/MoE Kernels"]

    OneAPI_PJRT["libzml_oneapi.so"]
    Zmlx_OneAPI_Shim["zmlxoneapi_dlopen (zmlxoneapi.zig)"]
    OneAPI_Libs["Intel OneAPI Sandbox (libdnnl.so, libze_loader.so, etc)"]
    OneAPI_Env["oneapi.zig: setupOneAPIEnv, load()"]

    ZML_App --> Metal_Lib
    Metal_Lib --> Metal_Toolchain
    Metal_Lib --> Metal_Kernels
    Metal_Zig --> Metal_Lib

    ZML_App --> OneAPI_PJRT
    OneAPI_PJRT --> OneAPI_Libs
    OneAPI_PJRT --> Zmlx_OneAPI_Shim
    OneAPI_Env --> OneAPI_PJRT
```

- `libzml_metal` is the core Metal backend C library, wrapped by the Zig library `platforms/metal:metal`.
- `metal_toolchain` archives provide the compiler toolchain packaged for macOS.
- Metal-specific attention and MoE kernels operate within this backend.
- The OneAPI backend provides `libzml_oneapi.so` created via Bazel cc and Zig libraries.
- The dynamic loader shim function `zmlxoneapi_dlopen` redirects `dlopen` calls to sandboxed runtime libs.
- Environment setup and device detection are handled in `platforms/oneapi/oneapi.zig`.

Sources:  
- `platforms/metal/BUILD.bazel` [lines 1-46]()  
- `platforms/oneapi/BUILD.bazel` [lines 1-40]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  

---

## Summary

| Aspect                         | Apple Metal Backend                           | Intel OneAPI Backend                        |
|-------------------------------|----------------------------------------------|---------------------------------------------|
| Platform                      | macOS (Apple Silicon and Intel Macs)         | Linux (Intel GPUs via Level-Zero / SYCL)   |
| Packaging                    | Pre-compiled Apple Encrypted Archive (AEA) toolchain archives for Metal tooling | Sandboxed Intel OneAPI runtime libraries and dependencies, packed with Bazel |
| Core Library                 | `libzml_metal` exposing Metal API bindings  | `libzml_oneapi` with PJRT OneAPI loader    |
| Kernel Support               | Metal shaders for attention and MoE primitives | OneAPI runtime uses compiled SYCL/DPC++ kernels, leveraging Level-Zero |
| Runtime Shim                 | Not required                                 | `zmlxoneapi_dlopen` intercepts `dlopen` for sandboxed libs |
| Environment Setup            | Bundled toolchain, runtime binary embedding  | Environment variables configured in `setupOneAPIEnv()` |
| Device detection             | Conditional build for macOS only              | Linux device detection under `/dev/dri`    |
| Language & Build             | Bazel rules, Zig integration                   | Bazel, Zig, plus patchelf tooling for rpaths|

---

This detailed treatment should help developers understand how ZML implements Metal and OneAPI acceleration, the packaging of vendor runtimes, and the runtime mechanics enabling efficient ML workloads on these platforms.

Sources:  
- `platforms/metal/BUILD.bazel` [lines 1-46]()  
- `platforms/oneapi/libzml_oneapi.BUILD.bazel` [lines 1-155]()  
- `platforms/oneapi/oneapi.bzl` [lines 1-201]()  
- `platforms/oneapi/oneapi.zig` [lines 1-73]()  
- `platforms/oneapi/zmlxoneapi.zig` [lines 1-32]()  
- `bazel/http_aea_archive.bzl` [lines 1-165]()

---

