<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 9 Build System and Platform Backends · fetched 2026-11-19 -->

# Build System and Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [apps/host/server/native-resources.mjs](apps/host/server/native-resources.mjs)
- [apps/host/tests/resource-ram.test.mjs](apps/host/tests/resource-ram.test.mjs)
- [include/strata/prefill/prefill.hpp](include/strata/prefill/prefill.hpp)
- [include/strata/spec/window_rule.hpp](include/strata/spec/window_rule.hpp)
- [metal/CMakeLists.txt](metal/CMakeLists.txt)
- [metal/src/engine/stubs_0291.cpp](metal/src/engine/stubs_0291.cpp)
- [packaging/build_dsv41_hip_linux.sh](packaging/build_dsv41_hip_linux.sh)
- [packaging/build_hip_linux.sh](packaging/build_hip_linux.sh)
- [src/prefill/prefill.cpp](src/prefill/prefill.cpp)
- [src/program/generate.cpp](src/program/generate.cpp)
- [src/spec/window_rule_test.cpp](src/spec/window_rule_test.cpp)

</details>



This page provides a high-level overview of the Strata build system, CMake target boundaries, configuration flags, and the modular platform backends (CUDA, HIP, SYCL, and Metal) as well as containerized deployment paths. Strata's build infrastructure is designed to cleanly separate platform-independent parsing and planning logic from hardware-accelerated execution runtimes [CMakeLists.txt:1-11]().

For detailed technical specifications, refer to the following child pages:
- [CMake Targets and Libraries](#9.1) — Detailed breakdown of `strata_artifact`, `strata_plan`, `strata_core`, `strata_kernels`, `strata_engine`, `strata_prefill`, `strata_kernels_cpu`, `strata_spec`, parity binaries, `sm_80`/`sm_120` constraints, `STRATA_PORTABLE`, and `ggml-tq` overlay.
- [AMD HIP Backend](#9.2) — AMD ROCm / HIP support via `cmake/hip_backend.cmake`, `hip_compat` shims, `gfx` architecture defaults, WMMA/matrix-core kernels, Strix Halo / Radeon 780M hardware, and hipBLASLt/rocBLAS tuning tables.
- [Intel Arc / SYCL Port](#9.3) — The `sycl/` subtree, oneAPI build (`setup_intel.py`, `tools/build.sh`), migrated `.dp.cpp` units, `sycl_queue` abstractions, XMX/ESIMD MoE kernels, and Arc benchmarks.
- [Apple Silicon / Metal Backend](#9.4) — The `metal/` subtree, `setup_mac.py`, Window decode controller, `strata::gpu` runtime over Metal, MSL kernels (`moe_mm`, `qsa`, `gdn`, `gemv`, `gr`, `dense_mm`, `sample`), and packaging.
- [Docker, CI and Other Platforms](#9.5) — `Dockerfile`(s), `docker/` entrypoint, compose files, GitHub Actions workflows, DGX Spark Linux tooling, and older-GPU / V100 setup paths.

---

## Build System Architecture and Target Boundaries

The top-level `CMakeLists.txt` orchestrates target creation, enforcing minimal toolchain requirements (CMake 3.24+, C++20) and applying strict architecture capability guards (such as requiring compute capability `sm_80` or newer for advanced CUDA kernels) [CMakeLists.txt:10-11](). 

The build pipeline isolates pure parsing and layout planning from hardware-specific kernels through explicit library boundaries, mapping natural architecture concepts directly into compiled core and execution components.

Title: "Strata Build Target Topology"
```mermaid
graph TD
    Root["CMakeLists.txt"] --> Artifact["strata_artifact\n(include/strata/artifact/gguf_reader.hpp)"]
    Root --> Plan["strata_plan\n(src/core/weights.cpp, layout.cpp)"]
    Plan --> Core["strata_core\n(src/core/session.cpp, layer.cpp)"]
    Core --> Kernels["strata_kernels\n(CUDA/HIP/Metal/SYCL)"]
    Core --> CPUKernels["strata_kernels_cpu\n(src/kernels/cpu/expert.hpp)"]
    Core --> Prefill["strata_prefill\n(src/prefill/prefill.cpp)"]
    Core --> Spec["strata_spec\n(include/strata/spec/window_rule.hpp)"]
    Kernels --> Engine["strata_engine\n(src/program/generate.cpp)"]
    CPUKernels --> Engine
    Prefill --> Engine
    Spec --> Engine
```

Sources:
- [CMakeLists.txt:1-11]()
- [src/program/generate.cpp:1-179]()
- [include/strata/spec/window_rule.hpp:1-27]()

---

## Platform Backends and Configuration Flags

Strata supports multiple hardware backends controlled via CMake options and environment configurations. The build system supports native NVIDIA CUDA, AMD HIP (both wave32 RDNA and wave64 gfx906 via `STRATA_HIP_GFX906`), Intel SYCL (`STRATA_ENABLE_SYCL`), and Apple Metal (`STRATA_GPU_METAL`) [CMakeLists.txt:12-93]().

Title: "Platform Backend Compilation Flags"
```mermaid
graph TD
    Config["CMake Configuration Flags"] --> CUDA["STRATA_ENABLE_CUDA\n(CMakeLists.txt)"]
    Config --> HIP["STRATA_ENABLE_HIP\n(cmake/hip_backend.cmake)"]
    Config --> GFX906["STRATA_HIP_GFX906\n(Compat Layer)"]
    Config --> SYCL["STRATA_ENABLE_SYCL\n(sycl/CMakeLists.txt)"]
    Config --> Metal["STRATA_GPU_METAL\n(metal/CMakeLists.txt)"]

    CUDA --> NvTarget["NVIDIA Ampere/Ada/Blackwell"]
    HIP --> HipTarget["AMD ROCm / RDNA"]
    GFX906 --> Gfx9Target["AMD MI50 / gfx906"]
    SYCL --> SyclTarget["Intel Arc / oneAPI"]
    Metal --> MetalTarget["Apple Silicon / mtl_rt"]
```

Sources:
- [CMakeLists.txt:12-93]()
- [metal/CMakeLists.txt:1-40]()

---

## 9.1 CMake Targets and Libraries

Strata defines distinct static and shared library boundaries to separate header-only GGUF parsing (`strata_artifact`), arithmetic weight planning (`strata_plan`), core session execution (`strata_core`), and compute implementations (`strata_kernels`, `strata_kernels_cpu`) [CMakeLists.txt:3-11](). 

For full details on target dependencies, compiler constraints (`sm_80`/`sm_120`), release portability flags (`STRATA_PORTABLE`), and the `ggml-tq` CMake overlay, see [CMake Targets and Libraries](#9.1).

Sources:
- [CMakeLists.txt:3-11]()
- [CMakeLists.txt:34-49]()

---

## 9.2 AMD HIP Backend

The AMD HIP backend compiles CUDA-shaped execution paths for AMD ROCm hardware via compatibility headers (`include/strata/hip_compat/`) and `cmake/hip_backend.cmake` [CMakeLists.txt:80-93](). It supports wave32 RDNA architectures (`gfx1100`, `gfx1201`) and wave64 legacy MI cards [CMakeLists.txt:93]().

For detailed documentation on arch defaults, WMMA kernel support, Strix Halo optimization, and tuning tables, see [AMD HIP Backend](#9.2).

Sources:
- [CMakeLists.txt:80-93]()
- [packaging/build_hip_linux.sh:1-40]()

---

## 9.3 Intel Arc / SYCL Port

The experimental Intel Arc backend (`sycl/`) leverages oneAPI (`icpx`), oneMKL, and specialized queue abstractions (`sycl_queue`) to run XMX/ESIMD MoE kernels [CMakeLists.txt:12-22](). 

For configuration scripts, migrated `.dp.cpp` modules, and benchmark tools, see [Intel Arc / SYCL Port](#9.3).

Sources:
- [CMakeLists.txt:12-22]()

---

## 9.4 Apple Silicon / Metal Backend

The Apple Silicon backend (`metal/`) implements the `strata::gpu` runtime over Apple Metal, featuring Metal Shading Language (MSL) kernels (`moe_mm`, `qsa`, `gdn`, `gemv`, `gr`, `dense_mm`, `sample`), window decode controllers, and ExpertStream SSD streaming [src/program/generate.cpp:129-131]().

For bootstrap workflows (`setup_mac.py`), notarization, and packaging scripts, see [Apple Silicon / Metal Backend](#9.4).

Sources:
- [metal/CMakeLists.txt:1-40]()
- [src/program/generate.cpp:129-131]()

---

## 9.5 Docker, CI and Other Platforms

Containerized execution, CI/CD pipelines, and enterprise deployment utilities are organized around modular Dockerfiles, docker-compose profiles for NVIDIA, AMD, and Intel hardware, and GitHub Actions workflows.

For instructions on DGX Spark Linux tooling, V100/older-GPU fallback paths, and image distribution, see [Docker, CI and Other Platforms](#9.5).

Sources:
- [CMakeLists.txt:1-11]()

---

