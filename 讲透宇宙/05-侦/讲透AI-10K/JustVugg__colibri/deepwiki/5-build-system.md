<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 5 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [c/Makefile](c/Makefile)
- [c/colibri.c](c/colibri.c)
- [c/tests/test_inkling_prefix_serve.py](c/tests/test_inkling_prefix_serve.py)
- [c/tools/oracle-requirements.txt](c/tools/oracle-requirements.txt)

</details>



The colibrì build system is designed for high-performance C compilation with minimal dependencies. It focuses on leveraging platform-specific SIMD instructions (AVX2/AVX-512 on x86-64, NEON/i8mm on ARM) and OpenMP for parallelizing weight dequantization and I/O operations. The primary build interface is a standard `Makefile` that supports cross-compilation and multi-backend (CPU/CUDA/HIP/Metal) configurations.

## Overview of the Build Pipeline

The build process transforms the C source files into optimized binaries for inference and benchmarking. It uses `-dumpmachine` to detect the target triplet, allowing it to apply the most efficient compiler flags for the specific CPU architecture and operating system [c/Makefile:1-12]().

### Compilation Flow
The following diagram illustrates how source files and headers are composed into the final binaries:

**Binary Dependency Graph**
```mermaid
graph TD
    subgraph "Headers"
        ST["st.h (Safetensors)"]
        JSON["json.h (Parser)"]
        TOK["tok.h (Tokenizer)"]
        COMPAT["compat.h (Portability)"]
        RANS["rans.h (Entropy Codec)"]
    end

    subgraph "Source Files"
        COLIBRI_C["colibri.c (GLM-5.2 Engine)"]
        OLMOE_C["olmoe.c (Stage-A Engine)"]
        INKLING_C["inkling.c (975B Engine)"]
        KIMI_C["kimi_k3.c (2.8T Engine)"]
    end

    subgraph "Binaries"
        COLIBRI_BIN["colibri (Executable)"]
        OLMOE_BIN["olmoe (Executable)"]
        INKLING_BIN["inkling (Executable)"]
        KIMI_BIN["kimi_k3 (Executable)"]
    end

    COLIBRI_C --> COLIBRI_BIN
    ST --> COLIBRI_C
    JSON --> COLIBRI_C
    TOK --> COLIBRI_C
    COMPAT --> ST
    RANS --> COLIBRI_C

    OLMOE_C --> OLMOE_BIN
    INKLING_C --> INKLING_BIN
    KIMI_C --> KIMI_BIN
```
**Sources:** [c/Makefile:180-210](), [c/colibri.c:20-65]()

## Platform Detection and Toolchains

The `Makefile` distinguishes between **Darwin** (macOS), **Windows** (MinGW-w64/MSYS2), and **Linux** (x86-64/AARCH64/PPC64) to handle differences in compiler availability and OpenMP linking.

| Feature | macOS (Darwin) | Windows (MinGW) | Linux (x86-64) | Linux (AARCH64) |
| :--- | :--- | :--- | :--- | :--- |
| **Compiler** | `clang` [c/Makefile:45]() | `gcc` [c/Makefile:80]() | `gcc` [c/Makefile:136]() | `gcc` [c/Makefile:111]() |
| **SIMD** | NEON/i8mm [c/Makefile:59]() | AVX2/VNNI [c/Makefile:76]() | AVX2/AVX-512 [c/Makefile:142]() | NEON/i8mm [c/Makefile:117]() |
| **OpenMP** | `libomp` (Brew) [c/Makefile:49]() | `libgomp` [c/Makefile:82]() | `libgomp` [c/Makefile:142]() | `libgomp` [c/Makefile:131]() |
| **Default ARCH** | native [c/Makefile:60]() | `x86-64-v3` [c/Makefile:81]() | `native` [c/Makefile:141]() | `native` [c/Makefile:112]() |

### SIMD and Feature Detection
On `aarch64`, the system probes `/proc/cpuinfo` for `asimddp` (Dot Product) and `i8mm` (Matrix Multiply) features if the compiler does not automatically enable them with `-mcpu=native` [c/Makefile:115-125](). On x86-64, `ARCH=native` unlocks `AVX-VNNI` kernels (e.g., `dot_i8i8`) which are otherwise compiled out for portability [c/Makefile:76-79]().

**Sources:** [c/Makefile:1-146]()

## Makefile Targets

The build system provides specific targets for different model architectures and distribution needs.

*   **`make colibri`**: The primary target for the GLM-5.2 engine [c/Makefile:180]().
*   **`make portable`**: Forces `ARCH=x86-64-v3` to ensure the binary runs on any modern x86-64 CPU without requiring the specific instructions of the build host [c/Makefile:214]().
*   **`make olmoe` / `make inkling` / `make kimi_k3`**: Targets for alternative model engines [c/Makefile:188-202]().
*   **`make rans` / `make iq3`**: Builds the entropy codec and lattice quantization utilities [c/Makefile:220-230]().
*   **`make test-c`**: Executes the C-side unit test suite [c/Makefile:244]().

For details on GPU backend flags (CUDA=1, HIP=1, METAL=1, CUDA_DLL=1), see **[Makefile Targets and Compiler Flags](#5.1)**.

**Sources:** [c/Makefile:180-245]()

## Continuous Integration (CI)

Colibrì uses GitHub Actions to verify engine integrity across platforms. The `CI` workflow builds every engine on Linux, macOS, and Windows to prevent platform-specific regressions [ .github/workflows/ci.yml:58-74]().

### Verification Steps
*   **Engine Build Matrix**: Builds `colibri`, `inkling`, `kimi_k3`, and `olmoe` on all three major OSs [ .github/workflows/ci.yml:93-102]().
*   **Windows Backend Loader**: A dedicated step verifies the `backend_loader.c` contract using stub DLLs to ensure GPU detection logic works even without a physical GPU present in the CI runner [ .github/workflows/ci.yml:114-150]().
*   **CUDA Syntax Check**: Uses `nvcc` to perform a syntax-only check of `backend_cuda.cu` on standard Linux runners [ .github/workflows/ci.yml:151-169]().
*   **Docker Validation**: Builds `docker/Dockerfile.slim` and verifies the binary is executable within the container [ .github/workflows/ci.yml:34-56]().

For details on the full release flow, see **[Release Pipeline and Versioning](#5.2)**.

**Sources:** [.github/workflows/ci.yml:1-170]()

## Containerization and Reproducibility

The project supports containerized deployment and reproducible builds via Docker and Nix.

*   **Docker**: Provides `Dockerfile.slim` for a minimal production image and `docker-compose.yml` for multi-service setups [ .github/workflows/ci.yml:39-40]().
*   **Nix**: A `flake.nix` is provided to ensure reproducible build environments and dependencies across different Linux distributions and macOS.

For details, see **[Docker and NixOS Packaging](#5.3)**.

**Sources:** [.github/workflows/ci.yml:34-57](), [.gitignore:12-24]()

---

