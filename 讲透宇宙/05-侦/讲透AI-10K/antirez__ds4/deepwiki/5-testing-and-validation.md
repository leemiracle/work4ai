<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 5 Testing and Validation · fetched 2026-11-19 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [ds4.h](ds4.h)
- [ds4_server.c](ds4_server.c)
- [tests/ds4_test.c](tests/ds4_test.c)

</details>



The purpose of this page is to provide a high-level overview of the test and QA infrastructure in DwarfStar (`ds4`), covering the C test runner, backend-specific kernel tests, Python integration tests, test vectors, and the mandatory pre-release gate.

The `ds4` codebase includes a multi-layered testing infrastructure designed to ensure numerical parity between Metal, CUDA, and ROCm GPU kernels and CPU references, validate long-context stability, and verify model output against official DeepSeek and GLM API ground truths.

The testing system is primarily split between a dedicated test runner (`tests/ds4_test.c`) and a vector-based validation system used to detect regressions in model weights or inference logic. Before any release, the `QA_BEFORE_RELEASES.md` document serves as a mandatory gate, detailing specific manual and automated checks across all supported hardware backends [docs/TESTING.md:6-8]().

## Test Infrastructure Overview

The test suite is designed to be run against a real model file, typically `ds4flash.gguf`, which can be specified via the `DS4_TEST_MODEL` environment variable [tests/ds4_test.c:18-21](). It utilizes the same `ds4_engine` and `ds4_session` abstractions used by the CLI and Server, but wraps them in assertion-heavy test cases.

### Core Components

*   **ds4_test Binary**: The primary test runner that executes unit tests, kernel regression tests, and logprob vector validation [tests/ds4_test.c:1-3]().
*   **Metal/CUDA/ROCm Smoke Tests**: Backend-specific routines that validate GPU kernels against reference calculations to prevent hardware-specific regressions [tests/ds4_test.c:95-103](), [docs/TESTING.md:20-27]().
*   **Logprob Vector Validation**: A system that compares the local model's output probabilities against "official" vectors captured from the DeepSeek or OpenRouter APIs to ensure bit-compatible intelligence [docs/TESTING.md:31-32]().
*   **DSpark Acceptance**: Specialized scripts that verify speculative decoding acceptance rates and output identity.
*   **QA Release Gate**: A comprehensive checklist in `QA_BEFORE_RELEASES.md` covering repository sanity, multi-GPU placement, and SSD streaming quality [docs/TESTING.md:6-8]().

### System Architecture

The following diagram illustrates how the test runner interacts with the core engine and external validation data, bridging the natural language domain to code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Official API Ground Truth"]
        B["Long Context Prompts"]
        C["Backend-Specific Kernel Behavior"]
    end

    subgraph "Code Entity Space"
        D["tests/ds4_test.c"]
        E["ds4_engine"]
        F["ds4_gpu.h"]
        G["official.vec Fixtures"]
        H["fetch_official_vectors.py"]
        I["tests/test_session_state_gpu"]
        J["tests/test_glm53_kda"]
        K["tests/test_mxfp4_metal"]
    end

    A -- "captured by" --> H
    H -- "generates" --> G
    G -- "parsed by" --> D
    D -- "instantiates" --> E
    E -- "calls" --> F
    B -- "loaded into" --> D
    D -- "validates" --> E
    C -- "tested by" --> I
    C -- "tested by" --> J
    C -- "tested by" --> K
```
Sources: [tests/ds4_test.c:105-129](), [docs/TESTING.md:20-27]()

---

## Test Suite and Harnesses

The `ds4_test` utility is a standalone binary built from `tests/ds4_test.c`. It includes the server logic via `DS4_SERVER_TEST` to allow testing of high-level features like tool-call parsing and KV disk-cache bookkeeping alongside low-level kernel validation [tests/ds4_test.c:1-4]().

### Key Test Categories
*   **Numerical Parity**: Validates that optimized GPU kernels produce results within a small epsilon of reference calculations. It tracks ULP and absolute error stats [tests/ds4_test.c:155-186]().
*   **DSpark Verification**: Ensures speculative decoding output remains consistent with greedy-decode baselines while maintaining target acceptance rates.
*   **Multi-GPU & TP**: Validates device placement and refusal logic, ensuring that invalid VRAM budgets or device counts reach the shared GPU parser.
*   **CLI Option Parsing**: A dedicated shell script `tests/test_gpu_args_cli.sh` ensures all frontend binaries (`ds4`, `ds4-server`, `ds4-bench`, `ds4-agent`) correctly handle GPU configuration flags.

For details, see **[Test Suite and Harnesses](#5.1)**.

Sources: [tests/ds4_test.c:1-4](), [docs/TESTING.md:15-18]()

---

## Test Vectors and Reference Comparison

The test-vector system ensures that the `ds4` implementation remains aligned with official model providers. This is critical for verifying that quantization and custom kernels do not degrade model intelligence.

### Vector Categories
The system uses primary prompt categories to exercise different model capabilities, such as short factual prompts, code completion, reasoning sequences, and long memory archives.

### Tooling and Formats
*   **`official.vec`**: A compact C fixture format storing the best logprob slices provided by reference APIs.
*   **`fetch_official_vectors.py`**: A Python script used to regenerate the official fixtures from remote providers.
*   **Quality Scorer**: The `score_official` tool in `gguf-tools` measures Average NLL and top-logprob agreement against stored manifests to block releases with material quality regressions [docs/TESTING.md:55-57]().

For details, see **[Test Vectors and Reference Comparison](#5.2)**.

Sources: [docs/TESTING.md:31-32](), [docs/TESTING.md:55-57]()

---

## Release QA Gate

The release QA gate (`QA_BEFORE_RELEASES.md`) outlines the mandatory pre-release procedure, build sanity rules, and regression matrices across backends (Metal, CUDA/DGX Spark, and ROCm/Strix Halo) [docs/TESTING.md:6-8]().

```mermaid
sequenceDiagram
    participant U as "Developer"
    participant T as "ds4_test"
    participant E as "ds4_engine"
    participant G as "ds4_gpu"
    participant V as "official.vec"

    U->>T: "Run --logprob-vectors"
    T->>V: "Load ground truth tokens"
    T->>E: "ds4_engine_open()"
    E->>G: "ds4_gpu_init()"
    T->>E: "Generate tokens for prompt"
    E->>G: "Execute GPU Kernels"
    G-->>E: "Return Logits"
    E-->>T: "Return Logprobs"
    T->>T: "Compare Logprobs vs Vector"
    T-->>U: "PASS / FAIL"
```
Sources: [tests/ds4_test.c:105-137](), [docs/TESTING.md:31-32]()

For details, see **[Release QA Gate](#5.3)**.

Sources: [docs/TESTING.md:6-8]()

---

