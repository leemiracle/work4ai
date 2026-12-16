<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/cuvs · page 8 Code Examples & Notebooks · fetched 2026-11-22 -->

# Code Examples & Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/scripts/run-cmake-format.sh](cpp/scripts/run-cmake-format.sh)
- [cpp/tests/distance/masked_nn.cu](cpp/tests/distance/masked_nn.cu)
- [examples/build.sh](examples/build.sh)
- [examples/cpp/src/brute_force_bitmap.cu](examples/cpp/src/brute_force_bitmap.cu)
- [examples/cpp/src/cagra_persistent_example.cu](examples/cpp/src/cagra_persistent_example.cu)
- [examples/cpp/src/dynamic_batching_example.cu](examples/cpp/src/dynamic_batching_example.cu)
- [examples/cpp/src/ivf_flat_example.cu](examples/cpp/src/ivf_flat_example.cu)
- [examples/cpp/src/ivf_pq_example.cu](examples/cpp/src/ivf_pq_example.cu)

</details>



## Purpose and scope

This page provides a high-level guide to cuVS examples and notebooks. It connects example categories to their source-code entry points and describes the shared C/C++ example build script. For detailed programs and language-specific run instructions, see [C & C++ Examples](#8.1) and [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/build.sh:74-105`, `examples/cpp/src/ivf_flat_example.cu:110-136`

---

## Overview of Examples

The examples illustrate how application code uses cuVS operations such as building and searching an index. The C++ examples shown here use RAFT device resources and device matrices; for algorithm walkthroughs and other example categories, see [C & C++ Examples](#8.1). Rust, Go, Java, and notebook examples are covered in [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/cpp/src/ivf_flat_example.cu:110-136`

### Language-specific examples

| Category | Where to go |
|---|---|
| C and C++ | [C & C++ Examples](#8.1) |
| Rust, Go, and Java | [Rust, Go, Java & Notebook Examples](#8.2) |
| Jupyter notebooks | [Rust, Go, Java & Notebook Examples](#8.2) |

Sources: `examples/build.sh:74-105`

### Jupyter notebooks

Notebook-specific topics and run instructions belong to the child page [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/build.sh:74-105`

---

## C & C++ Examples

The C++ examples include complete index build-and-search flows. For example, `ivf_flat_example.cu` creates a `raft::device_resources` object, builds an IVF-Flat index, and searches it; `ivf_pq_example.cu` demonstrates IVF-PQ search followed by refinement. See [C & C++ Examples](#8.1) for the full set of algorithm examples and the standalone build details.

Sources: `examples/cpp/src/ivf_flat_example.cu:19-53`, `examples/cpp/src/ivf_pq_example.cu:17-73`

### Build and run orientation

`examples/build.sh` configures and builds the `c` and `cpp` example directories with CMake. It defaults the CUDA architecture selection to `NATIVE`, supports `--gpu-arch` or `--allgpuarch`, and allows a `clean` argument to remove the example build directories. Consult [C & C++ Examples](#8.1) for the complete instructions and standalone CPM build details.

Sources: `examples/build.sh:18-58`, `examples/build.sh:60-105`

---

## Rust, Go, Java & Notebook Examples

This child page groups examples outside the C/C++ build flow: Rust, Go, and Java programs, plus Jupyter notebooks. For language-specific prerequisites and instructions for running them, see [Rust, Go, Java & Notebook Examples](#8.2).

Sources: `examples/build.sh:74-105`

---

## Mapping Concepts to Code

The diagrams below connect common example concepts to code entities visible in the supplied C++ sources.

### Example operations and resources

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Build an IVF-Flat index"]
        B["Search for nearest neighbors"]
        C["Provide GPU resources"]
    end

    subgraph "Code Entity Space"
        D["ivf_flat::build"]
        E["ivf_flat::search"]
        F["raft::device_resources"]
        G["ivf_flat_build_search_simple"]
    end

    A --> G
    B --> G
    G --> D
    G --> E
    C --> F
```

Sources: `examples/cpp/src/ivf_flat_example.cu:19-53`, `examples/cpp/src/ivf_flat_example.cu:110-130`

### Build script flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Choose CUDA architecture"]
        B["Configure each example"]
        C["Build example targets"]
    end

    subgraph "Code Entity Space"
        D["gpuArch"]
        E["build_example"]
        F["cmake -S"]
        G["cmake --build"]
        H["build_example c"]
        I["build_example cpp"]
    end

    A --> D
    B --> E
    E --> F
    C --> G
    E --> H
    E --> I
```

Sources: `examples/build.sh:24-58`, `examples/build.sh:88-105`

---

