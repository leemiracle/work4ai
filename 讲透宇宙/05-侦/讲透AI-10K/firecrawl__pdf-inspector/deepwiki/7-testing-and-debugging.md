<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 7 Testing and Debugging · fetched 2026-11-19 -->

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration_tests.rs](tests/integration_tests.rs)
- [tests/ocr_tests.rs](tests/ocr_tests.rs)

</details>



The `pdf-inspector` project maintains a robust testing infrastructure designed to handle the inherent complexity of PDF parsing, font encoding, and layout analysis. The system combines unit tests for core logic, extensive integration tests using real-world PDF fixtures, and specialized debugging tools for inspecting low-level PDF content streams and OCR pipelines.

## Test Infrastructure Overview

The testing suite is primarily located in the `tests/` directory and is integrated into the project's CI/CD pipeline. It ensures that changes to the extraction engine do not regress on complex document layouts or font mappings.

### CI Pipeline
The project uses GitHub Actions to enforce code quality and correctness. The CI workflow includes:
*   **Automated Testing**: Runs `cargo test --verbose` on every push to ensure no regressions [ .github/workflows/ci.yml:30-31]().
*   **Linting and Formatting**: Enforces `rustfmt` and `clippy` standards across the main crate and the WASM bindings [ .github/workflows/ci.yml:48-53](), [ .github/workflows/ci.yml:71-72]().
*   **Cross-Platform Builds**: Validates builds on both Linux and macOS [ .github/workflows/ci.yml:78-79]().
*   **WASM Validation**: Ensures WebAssembly bindings compile and pass tests in a Node.js environment [ .github/workflows/ci.yml:128-129]().

### Test Organization
The codebase separates tests into four main categories:

| Test Category | Location | Purpose |
| :--- | :--- | :--- |
| **Unit Tests** | Inline in `src/` files | Validates individual functions like `group_into_lines` or `DetectionConfig` defaults [ tests/integration_tests.rs:3-6](). |
| **Integration Tests** | `tests/integration_tests.rs` | End-to-end validation of the processing pipeline using PDF files [ tests/integration_tests.rs:1-14](). |
| **OCR Tests** | `tests/ocr_tests.rs` | Validates the OCR routing logic, model loading, and fusion of native/OCR text [ tests/ocr_tests.rs:1-11](). |
| **Regression Snapshots** | `tests/snapshots/` | Golden files used to compare Markdown output against known good versions. |

**Sources:** [ .github/workflows/ci.yml:1-130](), [ tests/integration_tests.rs:1-14](), [ tests/ocr_tests.rs:1-11]()

## Integration and Regression Testing

The integration test suite is the primary defense against regressions in layout analysis and table detection. It utilizes a set of fixture PDFs to verify that the library correctly identifies document types via `detect_pdf_type`, extracts text in specific regions, and generates accurate Markdown [ tests/integration_tests.rs:7-14](). The suite includes utilities like `make_text_pdf` and `make_recurring_contextual_folio_pdf` to generate minimal PDF files programmatically for targeted testing of edge cases like malformed pages or recurring footers [ tests/integration_tests.rs:17-82](), [ tests/integration_tests.rs:84-156]().

Specialized OCR integration tests in `tests/ocr_tests.rs` verify the `process_pdf_with_ocr_mem` pipeline, ensuring that pages are correctly routed to OCR when native text is garbled and that the results are fused appropriately [ tests/ocr_tests.rs:108-144]().

For details on how to add new fixtures and update golden files, see **[Integration Tests and Snapshot Regression](#7.1)**.

### Testing Workflow Diagram
The following diagram illustrates how the `integration_tests.rs` suite interacts with the core library entities.

**Integration Test Data Flow**
```mermaid
graph TD
    subgraph "Test_Fixtures"
        ["tests/fixtures/*.pdf"]
        ["tests/snapshots/*.snap"]
    end

    subgraph "Integration_Test_Suite_[tests/integration_tests.rs]"
        ["test_process_pdf_mem"]
        ["test_extract_tables_in_regions"]
        ["test_detection_logic"]
    end

    subgraph "Core_Library_API_[src/lib.rs]"
        ["process_pdf_mem"]
        ["extract_tables_in_regions_mem"]
        ["detect_pdf_type"]
    end

    ["tests/fixtures/*.pdf"] --> ["test_process_pdf_mem"]
    ["tests/fixtures/*.pdf"] --> ["test_extract_tables_in_regions"]
    ["tests/fixtures/*.pdf"] --> ["test_detection_logic"]

    ["test_process_pdf_mem"] --> ["process_pdf_mem"]
    ["test_extract_tables_in_regions"] --> ["extract_tables_in_regions_mem"]
    ["test_detection_logic"] --> ["detect_pdf_type"]

    ["process_pdf_mem"] -- "Compare Result" --> ["tests/snapshots/*.snap"]
```
**Sources:** [ tests/integration_tests.rs:7-14](), [ tests/integration_tests.rs:17-82]()

## Debugging and Inspection Tools

When extraction fails or produces "garbage" text, the project provides several layers of debugging tools.

### Structured Logging
The library uses the `log` and `env_logger` crates. By setting the `RUST_LOG` environment variable, developers can see detailed traces of:
*   **Content Stream Parsing**: Individual PDF operators (e.g., `Tj`, `Tm`, `Do`) as they are processed.
*   **Font Mapping**: Decisions made by the `CMapDecisionCache` and `ToUnicode` parser.
*   **Table Detection**: Scoring and clustering logic for rectangle-based and line-based detection.
*   **OCR Routing**: Decisions to skip or invoke OCR based on text quality signals [ tests/ocr_tests.rs:148-168]().

### The dump_ops Binary
For low-level inspection, the `dump_ops` utility allows developers to see the raw sequence of PDF operators within a page's content stream. This is essential for identifying whether a problem lies in the PDF's encoding or the library's state machine.

For specific debugging workflows and logging targets, see **[Debugging Techniques](#7.2)**.

### Debugging Entity Mapping
This diagram bridges the high-level debugging concepts to the specific code entities responsible for providing diagnostic data.

**Debugging and Logging Architecture**
```mermaid
graph LR
    subgraph "Diagnostic_Tools"
        ["bin/dump_ops.rs"]
        ["RUST_LOG_Variable"]
    end

    subgraph "Internal_Observability"
        ["content_stream.rs:ContentStreamParser"]
        ["tounicode.rs:ToUnicode"]
        ["detect_rects.rs:TableDetection"]
        ["vision/mod.rs:OcrPipeline"]
    end

    ["bin/dump_ops.rs"] -- "Parses" --> ["content_stream.rs:ContentStreamParser"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["content_stream.rs:ContentStreamParser"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["tounicode.rs:ToUnicode"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["detect_rects.rs:TableDetection"]
    ["RUST_LOG_Variable"] -- "Traces" --> ["vision/mod.rs:OcrPipeline"]
```
**Sources:** [ tests/integration_tests.rs:1-14](), [ tests/ocr_tests.rs:4-11](), [ .github/workflows/ci.yml:30-31]()

---
**Child Pages:**
*   [Integration Tests and Snapshot Regression](#7.1)
*   [Debugging Techniques](#7.2)

---

