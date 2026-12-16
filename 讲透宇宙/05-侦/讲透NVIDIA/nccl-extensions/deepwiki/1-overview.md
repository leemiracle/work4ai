<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-format-ignore](.clang-format-ignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [nccl_ep/LICENSE.txt](nccl_ep/LICENSE.txt)
- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/ThirdPartyNotices.txt](nccl_ep/ThirdPartyNotices.txt)
- [nccl_ep/device/cft.cuh](nccl_ep/device/cft.cuh)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)
- [nccl_m2n/README.md](nccl_m2n/README.md)
- [nccl_m2n/src/reshard_staging.cu](nccl_m2n/src/reshard_staging.cu)
- [nccl_m2n/tests/basic_api_test_core.h](nccl_m2n/tests/basic_api_test_core.h)
- [python/pyproject.toml](python/pyproject.toml)

</details>



`nccl-extensions` is a repository of high-performance tensor communication patterns for advanced AI workloads, implemented on top of the NCCL host and device APIs [README.md:1-5](). The codebase provides two specialized C/C++ communication add-on libraries alongside a unified Python package:

* **`nccl_ep`**: An Expert Parallelism (EP) communication library optimized for token dispatch and combine operations in Mixture-of-Experts (MoE) neural network architectures [nccl_ep/README.md:1-5]().
* **`nccl_m2n`**: A Mesh-to-Mesh (M2N) tensor resharding library designed to redistribute distributed tensors across disjoint groups of GPU processes (e.g., trainer ranks and inference ranks) [nccl_m2n/README.md:3-8]().
* **Python Bindings (`python/`)**: A unified Python package (`nccl-extensions`) exposing `nccl.ep` and `nccl.m2n` facades built on top of `nccl4py` and Cython [README.md:22-25](), [python/pyproject.toml:9-11]().

```mermaid
graph TD
    subgraph PythonNamespace["Python Package (nccl-extensions)"]
        PyEp["nccl.ep Facade [python/pyproject.toml:84-92]()"]
        PyM2n["nccl.m2n Facade [python/pyproject.toml:93-97]()"]
    end

    subgraph NativeLibraries["Native C/C++ Add-on Libraries"]
        LibEp["libnccl_ep.so [nccl_ep/README.md:1-5]()"]
        LibM2n["libnccl_m2n.so [nccl_m2n/README.md:9-13]()"]
    end

    subgraph CoreNCCL["NCCL Underlying Runtime"]
        NcclDevice["NCCL Device API (LSA & GIN) [nccl_ep/README.md:63-64]()"]
        NcclWindow["NCCL Window API [nccl_m2n/README.md:17-20]()"]
    end

    PyEp --> LibEp
    PyM2n --> LibM2n
    LibEp --> NcclDevice
    LibM2n --> NcclWindow
```

Sources: [README.md:1-25](), [nccl_ep/README.md:1-5](), [nccl_m2n/README.md:3-20](), [python/pyproject.toml:84-97]()

---

## 1.1. Getting Started and Build Systems

The repository vendors NCCL as a git submodule located under `third_party/nccl` [README.md:73-77](). Building the project requires a compatible CUDA toolkit (CUDA 12 or CUDA 13) and matching NCCL headers [README.md:38-54](). 

The top-level `Makefile` orchestrates builds for both extensions. By default, running `make` or specific targets initializes the vendored NCCL submodule and places compiled libraries under `build/lib` and headers under `build/include` [README.md:81-95]() at the repository root. Users can customize build paths using environment variables such as `NCCL_HOME`, `NCCL_BUILDDIR`, and `BUILDDIR` [README.md:97-107]().

For detailed instructions on cloning with submodules, target options for Make and CMake, environment variables, and the final installation layout, see [Getting Started and Build Systems](#1.1).

Sources: [README.md:71-110]()

---

## 1.2. Repository Conventions and Docs

The codebase follows strict structural and coding standards. C and CUDA source files adhere to K&R brace formatting with 2-space indentation, camelCase function naming (`ncclCamelCase`), and UPPER_CASE macro conventions [CONTRIBUTING.md:76-90](). Public entry points return `ncclResult_t` and wrap external calls with appropriate error-checking macros [CONTRIBUTING.md:97-100]().

Documentation, developer guides, and release notes are maintained within subproject trees (e.g., `nccl_ep/docs/documentation/`) [nccl_ep/README.md:38-50](). Contributions are governed by the Developer Certificate of Origin (DCO) and the Apache-2.0 license, with specific third-party components (such as DeepSeek DP elements or NVTX) tracked separately [CONTRIBUTING.md:142-155](), [nccl_ep/ThirdPartyNotices.txt:1-5]().

For the full documentation tree layout, coding conventions, contributing workflows, security policies, and third-party notices, see [Repository Conventions and Docs](#1.2).

Sources: [CONTRIBUTING.md:1-166](), [nccl_ep/README.md:38-50](), [nccl_ep/ThirdPartyNotices.txt:1-5]()

---

