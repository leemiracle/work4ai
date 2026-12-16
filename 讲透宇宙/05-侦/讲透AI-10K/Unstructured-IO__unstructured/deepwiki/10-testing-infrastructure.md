<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 10 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chroma-test-helpers/create-and-check-chroma.sh](scripts/chroma-test-helpers/create-and-check-chroma.sh)
- [test_unstructured/unit_utils.py](test_unstructured/unit_utils.py)
- [test_unstructured_ingest/check-diff-expected-output.sh](test_unstructured_ingest/check-diff-expected-output.sh)
- [test_unstructured_ingest/check-num-dirs-output.sh](test_unstructured_ingest/check-num-dirs-output.sh)
- [test_unstructured_ingest/check-num-files-expected-output.sh](test_unstructured_ingest/check-num-files-expected-output.sh)
- [test_unstructured_ingest/check-num-files-output.sh](test_unstructured_ingest/check-num-files-output.sh)
- [test_unstructured_ingest/src/mongodb.sh](test_unstructured_ingest/src/mongodb.sh)
- [test_unstructured_ingest/test-ingest-dest.sh](test_unstructured_ingest/test-ingest-dest.sh)
- [test_unstructured_ingest/test-ingest-src.sh](test_unstructured_ingest/test-ingest-src.sh)

</details>



## Purpose and Scope

This document describes the comprehensive testing infrastructure used to validate document partitioning accuracy, ingestion pipelines, and connector functionality in the `unstructured` repository. The testing system ensures quality control through fixture-based regression testing, parallel execution, and automated evaluation metrics.

For information about the evaluation metrics calculations themselves, see [Metrics and Evaluation](#9). For details on CI/CD workflows and build infrastructure, see [Build System and CI/CD](#11.2).

---

## Test Organization and Structure

The testing infrastructure is organized into three primary test suites with distinct purposes:

**Source Connector Tests** validate document ingestion from various sources (S3, Azure, local files, etc.) and verify that partitioned output matches expected fixtures.

**Destination Connector Tests** validate writing processed documents to various destinations (MongoDB, Elasticsearch, vector databases, etc.).

**Evaluation Metrics Tests** calculate quantitative quality metrics (text extraction accuracy, element type detection, table structure) against ground truth datasets.

### Directory Structure

```mermaid
graph TB
    TestRoot["test_unstructured_ingest/"]
    
    TestRoot --> SrcScripts["src/<br/>Source test scripts"]
    TestRoot --> DestScripts["dest/<br/>Destination test scripts"]
    TestRoot --> ExpectedJSON["expected-structured-output/<br/>JSON fixtures"]
    TestRoot --> ExpectedText["expected-text-output/<br/>Text fixtures"]
    TestRoot --> WorkDir["workdir/<br/>Processing artifacts"]
    TestRoot --> Download["download/<br/>Downloaded source files"]
    TestRoot --> Output["structured-output/<br/>Test output"]
    
    SrcScripts --> LocalSH["local.sh"]
    SrcScripts --> AzureSH["azure.sh"]
    SrcScripts --> S3SH["s3-minio.sh"]
    
    DestScripts --> MongoSH["mongodb.sh"]
    DestScripts --> ElasticSH["elasticsearch.sh"]
    
    ExpectedJSON --> LocalFixtures["local/<br/>layout-parser-paper.pdf.json"]
    ExpectedText --> TextFixtures["local/<br/>layout-parser-paper.pdf.txt"]
    
    style TestRoot stroke-dasharray: 5 5
    style ExpectedJSON stroke-dasharray: 5 5
    style ExpectedText stroke-dasharray: 5 5
```

**Sources:**
- [test_unstructured_ingest/test-ingest-src.sh:1-91]()
- [test_unstructured_ingest/test-ingest-dest.sh:1-92]()

---

## Fixture Management System

Test fixtures are pre-generated expected outputs stored in version control. The system uses these to detect regressions by comparing current run results against "known good" outputs.

### Comparison and Validation Logic

The `check-diff-expected-output.sh` script serves as the primary validator for ingestion tests. It handles both direct JSON comparison and fallback text-based comparison.

| Component | Description |
|-----------|-------------|
| `OVERWRITE_FIXTURES` | Env var that, when not "false", causes the script to copy current outputs into the `expected-structured-output` directory [test_unstructured_ingest/check-diff-expected-output.sh:4-5](). |
| `json-to-clean-text-folder.sh` | Converts JSON output to plain text for a more stable comparison when minor JSON structure changes occur [test_unstructured_ingest/check-diff-expected-output.sh:49-50](). |
| `diffstat` | Used to provide a summary of changes if differences are detected [test_unstructured_ingest/check-diff-expected-output.sh:54](). |

### Output Verification Helpers

The infrastructure includes specialized scripts to verify the integrity of the output directory structure:
- **`check-num-files-output.sh`**: Validates the count of files created matches the expected integer [test_unstructured_ingest/check-num-files-output.sh:3-7]().
- **`check-num-dirs-output.sh`**: Ensures the directory hierarchy matches the expected count [test_unstructured_ingest/check-num-dirs-output.sh:3-7]().
- **`check-num-files-expected-output.sh`**: Sanity check for the fixtures themselves, ensuring they aren't empty or truncated [test_unstructured_ingest/check-num-files-expected-output.sh:3-8]().

**Sources:**
- [test_unstructured_ingest/check-diff-expected-output.sh:1-69]()
- [test_unstructured_ingest/check-num-files-output.sh:1-24]()
- [test_unstructured_ingest/check-num-dirs-output.sh:1-28]()
- [test_unstructured_ingest/check-num-files-expected-output.sh:1-31]()

---

## Test Orchestration Scripts

### Source Orchestration: test-ingest-src.sh

The `test-ingest-src.sh` script automates the execution of the entire source connector suite. It includes logic to handle environment-specific skips and logging.

```mermaid
graph TD
    subgraph "Orchestration Logic (test-ingest-src.sh)"
        Start["Start Loop"] --> RunScript["./test_unstructured_ingest/src/$test"]
        RunScript --> RC8{"rc == 8?"}
        RC8 -- "Yes (Missing Env)" --> LogSkip["Log to skipped-files.txt"]
        RC8 -- "No" --> CheckIgnore{"In tests_to_ignore?"}
        CheckIgnore -- "Yes" --> Continue["Continue Loop"]
        CheckIgnore -- "No" --> FailCheck{"rc != 0?"}
        FailCheck -- "Yes" --> Exit["exit $rc"]
        FailCheck -- "No" --> Continue
    end
```

**Key Execution Parameters:**
- **`OMP_THREAD_LIMIT=1`**: Exported to limit Tesseract to a single thread, ensuring reproducible OCR output across different environments [test_unstructured_ingest/test-ingest-src.sh:18]().
- **`all_eval`**: After connector tests, the script triggers `evaluation-metrics.sh` for `text-extraction` and `element-type` [test_unstructured_ingest/test-ingest-src.sh:81-90]().

**Sources:**
- [test_unstructured_ingest/test-ingest-src.sh:17-32]()
- [test_unstructured_ingest/test-ingest-src.sh:52-77]()

### Destination Orchestration: test-ingest-dest.sh

The `test-ingest-dest.sh` script manages tests for writing to external databases. It includes a version-gating mechanism to optimize CI runtimes.

- **Python Version Gating**: Only a subset of tests (`full_python_matrix_tests`) runs on all Python versions (3.11, 3.12, 3.13). Others only run on Python 3.10 [test_unstructured_ingest/test-ingest-dest.sh:72-77]().
- **Matrix Tests**: Includes `azure.sh`, `gcs.sh`, and `s3.sh` [test_unstructured_ingest/test-ingest-dest.sh:42-46]().

**Sources:**
- [test_unstructured_ingest/test-ingest-dest.sh:17-40]()
- [test_unstructured_ingest/test-ingest-dest.sh:70-91]()

---

## Unit Testing Utilities

For low-level testing, `test_unstructured/unit_utils.py` provides helpers for document manipulation and mock management.

### Key Utilities
- **`assert_round_trips_through_JSON`**: Validates that elements can be serialized and deserialized without data loss [test_unstructured/unit_utils.py:44-66]().
- **`example_doc_path`**: Resolves absolute paths to the `example-docs` corpus used in tests [test_unstructured/unit_utils.py:86-90]().
- **Mocking Fixtures**: Provides type-safe wrappers for `unittest.mock` including `class_mock`, `function_mock`, and `instance_mock` [test_unstructured/unit_utils.py:119-190]().

**Sources:**
- [test_unstructured/unit_utils.py:1-213]()

---

## Child Pages

For more granular details on specific parts of the testing system, refer to the following:

- **[Unit and Integration Tests](#10.1)**: Details on the internal pytest structure, organization of the `expected-structured-output` directory, and how complex documents like the LayoutParser paper are analyzed across formats.
- **[Ingest Test Orchestration](#10.2)**: Deep dive into the shell-based orchestration, including how `OVERWRITE_FIXTURES` workflow functions and how evaluation metrics are integrated into the pipeline.

---

