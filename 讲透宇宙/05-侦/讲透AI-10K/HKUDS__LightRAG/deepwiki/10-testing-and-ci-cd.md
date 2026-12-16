<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/LightRAG · page 10 Testing and CI/CD · fetched 2026-11-19 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/docker-build-lite.yml](.github/workflows/docker-build-lite.yml)
- [.github/workflows/docker-build-manual.yml](.github/workflows/docker-build-manual.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/linting.yaml](.github/workflows/linting.yaml)
- [.github/workflows/pg-smoke.yml](.github/workflows/pg-smoke.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [docs/design/PipelineConcurrencyContract.md](docs/design/PipelineConcurrencyContract.md)
- [lightrag/parser/registry.py](lightrag/parser/registry.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/kg/test_graph_storage.py](tests/kg/test_graph_storage.py)
- [tests/llm/bedrock_impl/test_bedrock_llm.py](tests/llm/bedrock_impl/test_bedrock_llm.py)
- [tests/llm/gemini_impl/test_gemini_llm.py](tests/llm/gemini_impl/test_gemini_llm.py)
- [tests/llm/ollama_impl/test_ollama_truncation.py](tests/llm/ollama_impl/test_ollama_truncation.py)
- [tests/llm/openai_impl/test_openai_length_finish_reason.py](tests/llm/openai_impl/test_openai_length_finish_reason.py)
- [tests/parser/test_registry.py](tests/parser/test_registry.py)
- [tests/pipeline/test_admin_write_gate.py](tests/pipeline/test_admin_write_gate.py)
- [tests/pipeline/test_chunk_options_regex_scrub.py](tests/pipeline/test_chunk_options_regex_scrub.py)
- [tests/pipeline/test_strict_capability_gate.py](tests/pipeline/test_strict_capability_gate.py)
- [tests/test_dotenv_isolation.py](tests/test_dotenv_isolation.py)
- [tests/utils/test_deferred_cancellation_stamp.py](tests/utils/test_deferred_cancellation_stamp.py)
- [tests/utils/test_merge_source_ids.py](tests/utils/test_merge_source_ids.py)

</details>



The LightRAG project maintains a comprehensive testing and automation infrastructure to ensure the reliability and quality of its dual-level Knowledge Graph and vector RAG architecture. This infrastructure covers a broad spectrum from local unit and integration tests to automated GitHub Actions workflows that build, lint, test, and publish Docker images and PyPI packages.

---

## Test Suite Overview

The test suite is structured to validate the core components of LightRAG, including engine orchestration, document parsing, storage backends, and API endpoints. It aims to balance fast local testing with thorough integration validation that involves external services.

### Test Suite Structure and Execution

- **Directory Organization:** Tests are arranged in subdirectories mirroring the core `lightrag/` architecture, such as `tests/api`, `tests/kg`, `tests/parser`, `tests/pipeline`, `tests/llm`, `tests/chunker`, `tests/setup`, and `tests/workspace` [tests/conftest.py:1-5]().
- **Test Categories:**
  - **Offline Tests:** Hermetic unit and functional tests requiring no external services.
  - **Integration Tests:** Require live database or API connections (e.g., PostgreSQL smoke tests via [.github/workflows/pg-smoke.yml:1-63]()).
- **Execution:** Automated in CI using `uv sync --frozen` to install dependencies with precise lockfile pinning [.github/workflows/pg-smoke.yml:51-60]().

For detailed organization, test categories, fixtures, and execution instructions, see the child page [Test Suite](#10.1).

Sources: [tests/conftest.py:1-5](), [.github/workflows/pg-smoke.yml:1-63]()

---

## CI/CD Workflows and Release Process

LightRAG’s continuous integration and delivery leverage GitHub Actions to enforce code quality, run tests, and automate multi-platform builds and publishing workflows.

### Key CI/CD Workflows

- **Linting and Pre-Commit Checks:** Validates Python formatting and linting using `pre-commit` and `ruff` [.github/workflows/linting.yaml:1-68]().
- **PostgreSQL Smoke Tests:** Runs targeted integration smoke tests against PostgreSQL database service containers [.github/workflows/pg-smoke.yml:1-63]().
- **Docker Image Builds and Publishing:** Builds multi-architecture container images, signs them with `cosign`, and publishes to GitHub Container Registry [.github/workflows/docker-publish.yml:14-120](), [.github/workflows/docker-build-manual.yml:1-109]().
- **PyPI Package Publishing:** Builds frontend React components via Bun, verifies distribution assets, and publishes packages to PyPI [.github/workflows/pypi-publish.yml:21-101]().

### CI/CD High-Level Workflow Interaction

```mermaid
graph TD
    subgraph "Natural Language Space"
        RELEASE_TAG["GitTagRelease[vX.Y.Z]"]
        DEV_PUSH["DeveloperPushOrPR"]
    end

    subgraph "Code Entity Space"
        VERS_FILE["lightrag/_version.py"]
        LINT_WORKFLOW[".github/workflows/linting.yaml"]
        PG_SMOKE[".github/workflows/pg-smoke.yml"]
        DOCKER_PUBLISH[".github/workflows/docker-publish.yml"]
        PYPI_PUBLISH[".github/workflows/pypi-publish.yml"]
        SET_VERSION_SCRIPT["scripts/release/set_version.py"]
    end

    DEV_PUSH --> LINT_WORKFLOW
    LINT_WORKFLOW --> PG_SMOKE
    RELEASE_TAG --> SET_VERSION_SCRIPT
    SET_VERSION_SCRIPT --> VERS_FILE
    VERS_FILE --> PYPI_PUBLISH
    VERS_FILE --> DOCKER_PUBLISH
```

Sources: [.github/workflows/linting.yaml:1-68](), [.github/workflows/pg-smoke.yml:1-63](), [.github/workflows/docker-publish.yml:14-120](), [.github/workflows/pypi-publish.yml:21-101]()

For full details, see the child page [CI/CD Workflows and Release Process](#10.2).

---

## Contribution Guidelines for Testing and CI/CD

To maintain code quality and system stability, contributors should adhere to project testing conventions, environment isolation fixtures, and pre-commit checks.

### Test Environment Isolation

- The `tests/conftest.py` module enforces a hermetic test environment by neutralizing parser-routing and endpoint environment variables (e.g., clearing `MINERU_API_MODE`, `LIGHTRAG_PARSER`, and `DOCLING_ENDPOINT`) [tests/conftest.py:55-126]().
- Pytest fixtures automatically clear process-wide chunk separator caches between test runs to ensure state independence [tests/conftest.py:128-148]().

### Test Fixture and Option Summary

```mermaid
graph TD
    subgraph "Natural Language Space"
        TEST_ISOLATION["HermeticTestIsolation"]
        LOG_CAPTURE["LogRecordCollection"]
    end

    subgraph "Code Entity Space"
        CONFT["tests/conftest.py"]
        HERMETIC_ENV["_hermetic_mineru_env"]
        RESET_CACHES["_reset_r_separator_caches"]
        LOG_RECORDER["lightrag_log_records"]
    end

    TEST_ISOLATION --> CONFT
    CONFT --> HERMETIC_ENV
    CONFT --> RESET_CACHES
    LOG_CAPTURE --> CONFT
    CONFT --> LOG_RECORDER
```

Sources: [tests/conftest.py:16-148]()

For thorough explanations on test fixtures, contract tests, and execution steps, see the child page [Test Suite](#10.1).

---

This page provides an overarching view of the LightRAG testing and continuous integration/deployment practices. For detailed instructions, internal structures, and specific command invocations, consult the following child pages:

- [Test Suite](#10.1)
- [CI/CD Workflows and Release Process](#10.2)

---

