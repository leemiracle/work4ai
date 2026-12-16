<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 11 Testing Infrastructure · fetched 2026-11-25 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_placeholder.py](tests/test_placeholder.py)

</details>



The `pydantic-ai-harness` test suite is designed to ensure the reliability of agent capabilities across various runtimes, including standard async environments and durable execution platforms. The infrastructure prioritizes safety by disabling real LLM requests by default and providing standardized fixtures for capability testing.

This page provides a high-level overview of the testing infrastructure. For detailed information on specific aspects, refer to the child pages:
- [Test Fixtures and Patterns](#11.1)
- [Documentation Parity and Snippet Tests](#11.2)
- [Live Integration Tests](#11.3)

### Testing Philosophy and Safety

The codebase follows a strict "no accidental requests" policy. By default, `pydantic_ai.models.ALLOW_MODEL_REQUESTS` is set to `False` at the module level in the test configuration [tests/conftest.py:36](). This prevents tests from inadvertently incurring costs or leaking data to external LLM providers.

To verify logic without real models, the suite extensively uses the `pydantic_ai.models.test.TestModel` class, which allows for deterministic mocking of agent responses [tests/conftest.py:41-43](). The `test_model` fixture provides a fresh instance for each test [tests/conftest.py:41-43](), and the `test_agent` fixture provides a minimal agent wired to `TestModel` [tests/conftest.py:46-48](). For the rare cases where real API interaction is required, the `allow_model_requests` fixture temporarily overrides this setting [tests/conftest.py:57-60]().

### Test Suite Structure

The testing infrastructure is organized into unit tests and integration tests. Unit tests for capabilities are typically mirrored in a `tests/<capability>/` directory structure, reflecting the `pydantic_ai_harness/<capability>/` layout.

| Directory/File | Description |
| --- | --- |
| `tests/conftest.py` | Global pytest fixtures and safety configurations [tests/conftest.py:1-36](). |
| `tests/test_docs_parity.py` | Ensures documentation consistency and linking. |
| `tests/test_doc_snippets.py` | Validates code snippets in documentation. |
| `tests/test_readme_quick_start.py` | Tests the quick start example in the main README. |
| `tests/test_docs_installation.py` | Verifies installation instructions. |
| `tests/test_skill_examples.py` | Checks examples for skills. |
| `integration_tests/` | Contains live integration tests that interact with external services. |

### Infrastructure Overview

The following diagram illustrates how the testing infrastructure bridges the gap between the `pydantic_ai` framework and the harness-specific capability tests.

**Test Infrastructure Relationship**
```mermaid
graph TD
    subgraph "Pytest Environment"
        CF["tests/conftest.py"]
        TM["test_model fixture"]
        TA["test_agent fixture"]
        AMR_OVERRIDE["allow_model_requests fixture"]
    end

    subgraph "Pydantic AI Core"
        PAM["pydantic_ai.models"]
        AMR_DEFAULT["ALLOW_MODEL_REQUESTS = False"]
        TEST_MODEL_CLASS["TestModel class"]
    end

    subgraph "Harness Test Suites"
        CAP_TESTS["tests/<capability>/test_*.py"]
        DOC_PARITY["tests/test_docs_parity.py"]
        DOC_SNIPPETS["tests/test_doc_snippets.py"]
        INTEGRATION_TESTS["integration_tests/"]
    end

    CF -->|Sets default| AMR_DEFAULT
    CF -->|Provides| TM
    CF -->|Provides| TA
    CF -->|Provides| AMR_OVERRIDE
    TM -->|Instantiates| TEST_MODEL_CLASS
    TA -->|Uses| TM
    AMR_DEFAULT -->|Prevents real requests by default| PAM
    AMR_OVERRIDE -->|Temporarily enables real requests| PAM
    CAP_TESTS -->|Utilizes| TM
    CAP_TESTS -->|Utilizes| TA
    DOC_PARITY -->|Verifies| DOC_SNIPPETS
    DOC_SNIPPETS -->|Executes code from| DOC_PARITY
    INTEGRATION_TESTS -->|May use| AMR_OVERRIDE
```
Sources: [tests/conftest.py:1-60](), [pydantic_ai_harness/models/test.py]()

### Shared Fixtures and Patterns

The `conftest.py` file defines the core fixtures used across the repository. These include `test_model` for LLM simulation [tests/conftest.py:41-43](), `test_agent` for a pre-configured minimal agent [tests/conftest.py:46-48](), and `allow_model_requests` for the rare cases where real API interaction is required [tests/conftest.py:57-60](). The `tmp_dir` fixture is an alias for `tmp_path` for convenience [tests/conftest.py:52-54](). The `instrument_all_agents` fixture ensures all `Agent` instances, including those created internally by capabilities, are instrumented for observability [tests/conftest.py:63-75]().

For details on how to use these fixtures and other testing conventions, see [Test Fixtures and Patterns](#11.1).

### Documentation Parity and Snippet Tests

A significant part of the test suite is dedicated to ensuring the accuracy and consistency of the project's documentation. This includes `tests/test_docs_parity.py` which enforces rules about READMEs and their linking in `docs/index.md`, and `tests/test_doc_snippets.py` which executes code examples found in the documentation to ensure they are functional.

For a comprehensive understanding of how documentation is kept honest, see [Documentation Parity and Snippet Tests](#11.2).

### Live Integration Tests

Beyond unit and documentation tests, the `integration_tests/` directory houses tests that interact with live external services. These tests are typically gated in CI by path-change detection and the availability of necessary secrets. They cover scenarios involving services like LocalStack, MongoDB, and Redis.

For more information on these service-backed suites and how they are managed, see [Live Integration Tests](#11.3).

**Code Entity to Test Space Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        C_CAP["pydantic_ai_harness/<capability>/_capability.py"]
        C_TOOLSET["pydantic_ai_harness/<capability>/_toolset.py"]
        C_DOCS["docs/"]
        C_README["pydantic_ai_harness/<capability>/README.md"]
    end

    subgraph "Test Suites"
        T_UNIT["tests/<capability>/test_*.py"]
        T_DOC_PARITY["tests/test_docs_parity.py"]
        T_DOC_SNIPPETS["tests/test_doc_snippets.py"]
        T_INTEGRATION["integration_tests/test_*.py"]
    end

    C_CAP -->|Tested by| T_UNIT
    C_TOOLSET -->|Tested by| T_UNIT
    C_README -->|Checked by| T_DOC_PARITY
    C_DOCS -->|Checked by| T_DOC_PARITY
    C_DOCS -->|Snippets executed by| T_DOC_SNIPPETS
    C_CAP -->|Integrated by| T_INTEGRATION
```
Sources: [tests/test_placeholder.py:1-30](), [tests/conftest.py:1-38]()

---
Sources: [tests/conftest.py:1-88](), [tests/test_placeholder.py:1-90]()

---

