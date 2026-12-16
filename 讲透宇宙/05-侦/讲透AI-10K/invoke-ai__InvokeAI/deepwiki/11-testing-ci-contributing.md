<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 11 Testing, CI & Contributing · fetched 2026-11-19 -->

# Testing, CI & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-metadata-checks.yml](.github/workflows/pr-metadata-checks.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [scripts/check_pr_metadata.py](scripts/check_pr_metadata.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_check_pr_metadata.py](tests/test_check_pr_metadata.py)

</details>



This section provides an overview of the test suites, continuous integration (CI) workflows, and contribution guidelines used across the InvokeAI codebase. It details how the system validates Python tests, enforces PR metadata rules, and structures code contributions.

For detailed documentation, refer to the child pages:
- [Python Test Suite & Fixtures](#11.1)
- [CI Workflows & Release Tooling](#11.2)
- [Contributing New Models & Nodes](#11.3)

---

## 11.1. Python Test Suite & Fixtures

The Python test suite is organized within the `tests/` directory and utilizes `pytest` as its runner, with global configurations and test fixtures defined in `tests/conftest.py` [tests/conftest.py:1-50](). The environment handles platform-specific constraints, device management, and database state initialization.

The test suite incorporates specialized testing fixtures for database states, model identification using a stripped-model corpus, end-to-end family scripts, and working-memory calibration benchmarks.

```mermaid
graph TD
    subgraph "Test Suite Layout"
        Conftest["tests/conftest.py"]
        TestNodes["tests/test_nodes.py"]
        TestMetadata["tests/test_check_pr_metadata.py"]
        ModelManagerFixtures["tests/backend/model_manager/"]
    end
    
    subgraph "Execution Context"
        PytestRunner["pytest"]
        TorchSDPA["torch._C._get_sdp_priority_order()"]
        SqliteDB["tests/fixtures/sqlite_database.py"]
    end
    
    PytestRunner --> Conftest
    Conftest --> TorchSDPA
    Conftest --> SqliteDB
    Conftest --> ModelManagerFixtures
```

For details, see [Python Test Suite & Fixtures](#11.1).

Sources:
- [tests/conftest.py:1-78]()

---

## 11.2. CI Workflows & Release Tooling

InvokeAI automates validation and testing via GitHub Actions workflows. The main python tests workflow (`.github/workflows/python-tests.yml`) executes tests across a matrix of operating systems (Linux CPU, macOS default, Windows CPU/ffmpeg/ARM64) [.github/workflows/python-tests.yml:46-58](). PR metadata enforcement is managed by `.github/workflows/pr-metadata-checks.yml` [.github/workflows/pr-metadata-checks.yml:1-10](), running the validation script `scripts/check_pr_metadata.py` [scripts/check_pr_metadata.py:1-10]() to verify conventional commit titles and template compliance [tests/test_check_pr_metadata.py:1-10]().

```mermaid
graph LR
    subgraph "CI & Metadata Validation"
        PRWorkflow[".github/workflows/pr-metadata-checks.yml"]
        PythonTestsWorkflow[".github/workflows/python-tests.yml"]
        CheckScript["scripts/check_pr_metadata.py"]
        TestMetadataScript["tests/test_check_pr_metadata.py"]
    end
    
    subgraph "Execution Rules"
        ConventionalCommits["Conventional Commit Title Check"]
        PRTemplateCheck["Template Section Order Check"]
        MatrixRunner["Matrix Platform Runners"]
    end
    
    PRWorkflow --> CheckScript
    TestMetadataScript --> CheckScript
    CheckScript --> ConventionalCommits
    CheckScript --> PRTemplateCheck
    PythonTestsWorkflow --> MatrixRunner
```

For details, see [CI Workflows & Release Tooling](#11.2).

Sources:
- [.github/workflows/python-tests.yml:1-125]()
- [.github/workflows/pr-metadata-checks.yml:1-46]()
- [scripts/check_pr_metadata.py:1-53]()
- [tests/test_check_pr_metadata.py:1-45]()

---

## 11.3. Contributing New Models & Nodes

Integrating new model architectures and custom node packs requires adherence to core architectural contracts. New model contributions involve configuring model loaders, registration factories, working memory estimations, and quantization support. Similarly, custom node development extends the execution graph via `BaseInvocation` patterns.

```mermaid
graph TD
    subgraph "Contribution Integration"
        ModelConfig["Model Configuration & Identification"]
        ModelLoader["Model Loader Registry"]
        NodeExtension["BaseInvocation Custom Nodes"]
    end
    
    subgraph "Validation & Testing"
        PytestSuite["pytest tests/"]
        MetadataCheck["scripts/check_pr_metadata.py"]
    end
    
    ModelConfig --> ModelLoader
    ModelLoader --> PytestSuite
    NodeExtension --> PytestSuite
    MetadataCheck --> PytestSuite
```

For details, see [Contributing New Models & Nodes](#11.3).

Sources:
- [scripts/check_pr_metadata.py:1-15](), [tests/conftest.py:30-50]()

---

