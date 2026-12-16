<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 14 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/args.cpp](llamafile/args.cpp)
- [llamafile/main.cpp](llamafile/main.cpp)
- [llamafile/tinyblas_cpu.h](llamafile/tinyblas_cpu.h)
- [llamafile/tinyblas_cpu_mixmul.inc](llamafile/tinyblas_cpu_mixmul.inc)
- [llamafile/tinyblas_cpu_sgemm.inc](llamafile/tinyblas_cpu_sgemm.inc)
- [tests/BUILD.mk](tests/BUILD.mk)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/integration/pyproject.toml](tests/integration/pyproject.toml)
- [tests/integration/tests/test_help.py](tests/integration/tests/test_help.py)
- [tests/integration/tests/test_ssl.py](tests/integration/tests/test_ssl.py)

</details>



The llamafile project employs a multi-layered testing strategy to ensure the reliability of its "Actually Portable Executable" (APE) format, the accuracy of its high-performance compute kernels, and the stability of its HTTP server and CLI components. Testing ranges from low-level unit tests for specific mathematical kernels to high-level integration tests that simulate user interactions across different operating systems.

## Overview of Test Suites

The infrastructure is divided into two primary categories:
1.  **Unit Tests:** Fast-running C++ tests targeting individual components like the SGEMM (Single-precision General Matrix Multiplication) kernels, GPU backend probing, and the sandboxing engine. These are typically invoked via `make check` and defined in [tests/BUILD.mk:1-172]().
2.  **Integration Tests:** A comprehensive Python-based suite using `pytest` that validates the end-to-end behavior of the llamafile executable, including server API compliance, GPU acceleration, and multi-platform compatibility. These are managed via [tests/run_integration_tests.sh:1-60]() and [tests/integration/run_tests.sh:1-28]().

### Testing Architecture

The following diagram illustrates how the testing infrastructure interacts with the core codebase and bridges the gap between test harnesses and internal logic.

**Test System to Code Mapping**

```mermaid
graph TD
    subgraph "Test Suites"
        UT["Unit Tests (tests/BUILD.mk)"]
        IT["Integration Tests (run_tests.sh)"]
    end

    subgraph "Core Logic"
        SGEMM["llamafile_sgemm() [llamafile/sgemm.cpp]"]
        BACKEND["GpuBackend [llamafile/gpu_backend.h]"]
        SANDBOX["llamafile_sandbox() [llamafile/sandbox.c]"]
        SRV["server_main() [llamafile/main.cpp]"]
        ARGS["parse_llamafile_args() [llamafile/args.cpp]"]
    end

    UT -->|"fa_helpers_test"| SGEMM
    UT -->|"gpu_backend_test"| BACKEND
    UT -->|"sandbox_test"| SANDBOX
    IT -->|"v1/chat/completions"| SRV
    IT -->|"Argument Filtering"| ARGS
    IT -->|"Numerical Parity"| SGEMM
```
**Sources:** [tests/BUILD.mk:53-143](), [tests/run_integration_tests.sh:5-30](), [llamafile/sgemm.h:26-38](), [llamafile/args.cpp:44-125]()

---

## Unit Tests

Unit tests focus on the mathematical correctness and security properties of the system. A critical component is the **fa_helpers_test**, which compares llamafile's AVX-512F optimized flash-attention implementations against upstream GGML references [tests/BUILD.mk:53-62]().

*   **SGEMM and TinyBLAS:** Tests ensure that the optimized kernels in `tinyblas_cpu_sgemm.inc` and `tinyblas_cpu_mixmul.inc` produce results consistent with baseline implementations across various architectures [llamafile/tinyblas_cpu_sgemm.inc:45-72](), [llamafile/tinyblas_cpu_mixmul.inc:158-180]().
*   **Security Validation:** The `sandbox_test` forks children to install `pledge()` and `SECCOMP` filters, asserting that blocked syscalls fail with `EPERM` [tests/BUILD.mk:124-131]().
*   **GPU Probing:** The `gpu_backend_test` exercises the crash-guard and out-of-process probe mechanisms to ensure hardware detection is robust [tests/BUILD.mk:102-108]().
*   **Data URIs:** The `extract_data_uris_test` validates the parsing of base64-encoded images used in multimodal inference [tests/BUILD.mk:16-40]().

For detailed information on running and adding unit tests, see **[Unit Tests (#14.1)]**.

**Sources:** [tests/BUILD.mk:1-172](), [llamafile/tinyblas_cpu_sgemm.inc:45-72](), [llamafile/tinyblas_cpu.h:74-81]()

---

## Integration Tests

Integration testing is handled by a Python-based harness that executes the final `llamafile` binary in various modes. This suite is essential for verifying the complex interactions between Cosmopolitan Libc and the host operating system.

*   **Model Coverage:** The suite runs against a wide array of models including Qwen, Llama, Ministral, and LLaVA vision models [tests/run_integration_tests.sh:5-30]().
*   **Functional Markers:** Tests are categorized using markers such as `thinking`, `multimodal`, `tool_calling`, and `determinism` [tests/integration/pyproject.toml:18-35]().
*   **Network & Security:** Includes specialized tests for SSL serving and online connectivity. The `test_ssl.py` suite covers HTTPS serving via `--ssl-cert-file` and model downloads from Hugging Face using the `-hf` flag [tests/integration/tests/test_ssl.py:1-25]().
*   **CLI & Help:** The `test_help.py` suite ensures that `--help` output correctly delegates to the underlying `llama.cpp` argument parser to show all available sampling and context flags [tests/integration/tests/test_help.py:1-11](), [llamafile/main.cpp:130-154]().

For detailed information on the integration test categories and the `run_tests.sh` harness, see **[Integration Tests (#14.2)]**.

**Sources:** [tests/run_integration_tests.sh:1-60](), [tests/integration/pyproject.toml:10-35](), [tests/integration/tests/test_help.py:48-55]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to automate testing across different environments. The CI pipeline performs the following steps:
1.  **Build:** Compiles the project using the Cosmocc toolchain.
2.  **Package:** Creates a functional llamafile by embedding models into the binary using `zipalign`.
3.  **Execute:** Runs both the C++ unit test suite (`make check`) and the Python integration suite.

### CI Workflow Data Flow

```mermaid
graph LR
    subgraph "CI Pipeline"
        S1["make check (Unit)"] --> S2["make -j (Build)"]
        S2 --> S3["zipalign (Package)"]
        S3 --> S4["pytest (Integration)"]
    end

    subgraph "Artifacts"
        APE["llamafile (APE Binary)"]
        TEST_RESULTS["Test Reports"]
    end

    S3 --> APE
    S1 --> TEST_RESULTS
    S4 --> TEST_RESULTS
    S4 -->|"Invokes"| APE
```
**Sources:** [tests/BUILD.mk:1-9](), [tests/run_integration_tests.sh:32-34]()

## Diagnostic Tools for Testing

To assist in debugging test failures, llamafile provides several diagnostic features:
*   **Numerical Debugging:** The `fa_helpers_test` provides detailed logs for numerical equivalence failures in AVX-512F implementations [tests/BUILD.mk:53-61]().
*   **TinyBLAS Logs:** The `tinylogf` macro allows for low-level logging within compute kernels without introducing heavy dependencies [llamafile/tinyblas_cpu.h:51-52]().
*   **Not Supported Guards:** Kernels use `NOT_SUPPORTED` and `NOT_PROFITABLE` macros to signal when specific SIMD paths are bypassed [llamafile/tinyblas_cpu.h:74-81]().
*   **Signal Diagnostics:** A `diag_signal_log` handler is installed to capture and log asynchronous signals that might interrupt thread synchronization [llamafile/main.cpp:61-96]().

**Sources:** [llamafile/tinyblas_cpu.h:51-81](), [tests/BUILD.mk:53-61](), [llamafile/main.cpp:61-71]()

---

