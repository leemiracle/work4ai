<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 8 Testing and Quality Assurance · fetched 2026-11-19 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/liteparse/tests/integration_test.rs](crates/liteparse/tests/integration_test.rs)
- [packages/python/tests/__init__.py](packages/python/tests/__init__.py)
- [packages/python/tests/conftest.py](packages/python/tests/conftest.py)
- [packages/python/tests/test_batch_e2e.py](packages/python/tests/test_batch_e2e.py)
- [packages/python/tests/test_parse_e2e.py](packages/python/tests/test_parse_e2e.py)
- [packages/python/tests/test_screenshot_e2e.py](packages/python/tests/test_screenshot_e2e.py)
- [packages/python/uv.lock](packages/python/uv.lock)

</details>



LiteParse employs a multi-layered testing and quality assurance strategy to ensure parsing accuracy, performance stability, and regression prevention across its Rust core, multi-language bindings, and OCR subsystems. The strategy spans from low-level Rust unit tests to high-level LLM-based evaluations.

### Testing Ecosystem Overview

The LiteParse quality pipeline is divided into three primary tiers:

1.  **Unit and Integration Testing**: Rust-based tests for core logic (grid projection, coordinate math) and system integration tests involving file conversion and OCR.
2.  **E2E Regression Testing**: A "Gold Standard" baseline system that compares current parser output against known good outputs stored in a HuggingFace dataset (`llamaindex/liteparse_cicd_data`).
3.  **Evaluation Framework**: A Python-based toolkit (`dataset_eval_utils`) for benchmarking LiteParse against other industry parsers and using LLMs to judge extraction quality.

The following diagram illustrates how testing entities interact with the codebase:

**Testing Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "Testing_Space"
        CARGO_TEST["Cargo Test Runner"]
        PYTEST["Pytest (packages/python/tests)"]
        GH_ACTIONS["GitHub Actions (ci.yml)"]
        HF_DATASET["HF: llamaindex/liteparse_cicd_data"]
    end

    subgraph "Code_Entity_Space"
        INT_TESTS["crates/liteparse/tests/integration_test.rs"]
        PY_E2E["packages/python/tests/test_parse_e2e.py"]
        E2E_SCRIPTS["scripts/compare-outputs.sh"]
        EVAL_UTILS["dataset_eval_utils/evaluation.py"]
    end

    subgraph "System_Under_Test"
        LP_STRUCT["LiteParse Struct (crates/liteparse/src/parser.rs)"]
        CONV_LAYER["conversion.rs"]
        OCR_ENGINES["ocr/tesseract.rs"]
    end

    CARGO_TEST --> INT_TESTS
    PYTEST --> PY_E2E
    INT_TESTS --> LP_STRUCT
    INT_TESTS --> CONV_LAYER
    PY_E2E --> LP_STRUCT
    GH_ACTIONS --> E2E_SCRIPTS
    E2E_SCRIPTS --> HF_DATASET
    EVAL_UTILS --> LP_STRUCT
```
Sources: [crates/liteparse/tests/integration_test.rs:1-184](), [packages/python/tests/test_parse_e2e.py:1-176]()

---

### 8.1 Unit and Integration Tests
LiteParse uses the native Rust test runner for unit tests and a dedicated integration suite. Because the parser relies on heavy external dependencies (Tesseract, PDFium, LibreOffice), integration tests are often gated by the `SKIP_INTEGRATION_TESTS` environment variable [crates/liteparse/tests/integration_test.rs:13-18]().

Key areas covered include:
*   **Format Conversion**: `test_convert_data_to_pdf_integration` validates that images (e.g., `receipt.png`) are correctly converted to PDF via internal logic or external tools [crates/liteparse/tests/integration_test.rs:83-98]().
*   **Input Handling**: Verifying `PdfInput::Bytes` and `PdfInput::Path` workflows [crates/liteparse/tests/integration_test.rs:102-121]().
*   **Screenshot Engine**: `test_screenshot_pdf_integration` ensures PDFium-based rendering produces valid image buffers [crates/liteparse/tests/integration_test.rs:32-40]().
*   **Batch Processing**: `test_batch_parse_matches_whole_document` ensures that `open_batch_session` results match standard parsing [crates/liteparse/tests/integration_test.rs:146-184]().
*   **Python E2E**: A `pytest` suite in `packages/python/tests/` validates that the PyO3 bindings correctly map Rust structures to Python dataclasses like `ParseResult` and `TextItem` [packages/python/tests/test_parse_e2e.py:20-38]().

For details, see [Unit and Integration Tests](#8.1).

### 8.2 E2E Regression Testing and Dataset Management
To prevent regressions in layout reconstruction, LiteParse uses a HuggingFace-backed regression suite. Every PR triggers a workflow that parses a standard set of documents and compares the results to a "baseline."

*   **Comparison Logic**: `scripts/compare-outputs.sh` and `scripts/compare-dataset.sh` detect structural and text-content diffs between the current build and the baseline.
*   **Dataset Lifecycle**: Includes scripts for creating (`create-dataset.sh`), uploading (`upload-dataset.sh`), and synchronizing the test fixtures.
*   **Gatekeeping**: GitHub Actions (via `e2e-output.yml`) use PR labels like `output-changed` and `output-approved` to manage merges when parsing logic updates alter the baseline.

For details, see [E2E Regression Testing and Dataset Management](#8.2).

### 8.3 Evaluation Framework (dataset_eval_utils)
The evaluation framework is a specialized Python toolkit located in `dataset_eval_utils/`. It provides a higher-level "Ground Truth" comparison using LLMs.

| CLI Command | Purpose |
| :--- | :--- |
| `lp-process` | Generates ground truth from documents using Claude Vision via `processing.py`. |
| `lp-evaluate` | Uses an LLM judge to score parser output against ground truth, calculating pass rates. |
| `lp-benchmark` | Compares LiteParse latency and accuracy against `pymupdf`, `pypdf`, and `markitdown`. |

The framework abstracts parsers into a `ParserProvider` base class, allowing the evaluation of different OCR strategies and provider implementations.

For details, see [Evaluation Framework (dataset_eval_utils)](#8.3).

---

### CI/CD Integration
All tests are integrated into the GitHub Actions pipeline. The `ci.yml` workflow ensures that every push and pull request passes linting, formatting, and unit tests across Ubuntu, macOS, and Windows.

**CI Pipeline Flow**
```mermaid
graph LR
    START["Trigger: Push/PR"] --> LINT["cargo fmt / clippy"]
    LINT --> BUILD["cargo build"]
    BUILD --> TEST["cargo test (Rust)"]
    TEST --> PY_TEST["pytest (Python Bindings)"]
    PY_TEST --> E2E["E2E Regression (e2e-output.yml)"]
    E2E --> SUCCESS["Merge Ready"]
```
Sources: [crates/liteparse/tests/integration_test.rs:10-26](), [packages/python/tests/test_parse_e2e.py:1-57]()

**Test Fixture Mapping**
| Fixture Path | Format | Usage |
| :--- | :--- | :--- |
| `integration_tests_data/sample.pdf` | PDF | Basic parsing and screenshot tests [crates/liteparse/tests/integration_test.rs:35]() |
| `integration_tests_data/receipt.png` | PNG | OCR and Image-to-PDF conversion tests [crates/liteparse/tests/integration_test.rs:21]() |
| `integration_tests_data/filled_acroform.pdf` | PDF | Batching and page selection tests [crates/liteparse/tests/integration_test.rs:133]() |

Sources: [crates/liteparse/tests/integration_test.rs:21-152](), [packages/python/tests/conftest.py:24-45]()

---

