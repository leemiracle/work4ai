<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 10 Development, Testing & Release · fetched 2026-11-24 -->

# Development, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [pyproject.toml](pyproject.toml)
- [tests/models/anthropic/test_openapi_schema.py](tests/models/anthropic/test_openapi_schema.py)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of the contributor workflow for PrivateGPT, encompassing dependency management, development tooling, test suites, continuous integration, release automation, and documentation publishing. 

PrivateGPT relies on modular optional dependencies, automated quality checks, and robust CI pipelines to ensure stability across its Anthropic-compatible API surface, RAG pipelines, and background worker systems.

```mermaid
graph TD
    sub5["Developer Action"] --> |"make check; make test"| sub6["Local Quality Tooling"]
    sub5 --> |"Git Push / PR"| sub7["GitHub Actions CI"]
    sub7 --> |"tests.yml"| sub8["Pytest Test Suite"]
    sub7 --> |"release-please"| sub9["Release Automation"]
    
    sub6 --> |"pyproject.toml extras"| sub10["pyproject.toml"]
    sub8 --> |"Schema validation"| sub11["tests/models/anthropic/test_openapi_schema.py"]
    sub9 --> |"Issue tracking"| sub12[".github/ISSUE_TEMPLATE/bug.yml"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [pyproject.toml:1-231](), [tests/models/anthropic/test_openapi_schema.py:1-42](), [.github/ISSUE_TEMPLATE/bug.yml:1-50]()

---

## 10.1. Project Tooling & Dependency Extras

PrivateGPT uses a structured `pyproject.toml` file to manage core requirements and optional extras (such as LLM providers, embedding backends, vector stores, and database integrations) [pyproject.toml:1-231](). Dependency locking is handled via `uv.lock`. Code formatting, linting, and type checking are orchestrated through quality targets in the project's Makefile.

For details, see Project Tooling & Dependency Extras (Child Page #10.1).

Sources: [pyproject.toml:1-231](), [uv.lock:1-10]()

---

## 10.2. Test Suite & Fixtures

The test infrastructure leverages `pytest` alongside custom fixtures, an injector mock overrides mechanism, and isolated test configurations (such as `settings-test.yaml`). Specialized tests also validate API schema compatibility against remote OpenAPI specs, ensuring drift protection for Anthropic-compatible endpoints [tests/models/anthropic/test_openapi_schema.py:1-42]().

```mermaid
graph TD
    sub13["Test Execution"] --> |"pytest run"| sub14["pytest Setup"]
    sub14 --> |"conftest.py"| sub15["FastAPI Test Client"]
    sub14 --> |"Mock Injector"| sub16["DI Container Overrides"]
    sub14 --> |"Schema Tests"| sub17["tests/models/anthropic/test_openapi_schema.py"]
    
    sub17 --> |"Fetch remote spec"| sub18["OPENAPI_SPEC_URL"]
    sub17 --> |"Load whitelist"| sub19["OPENAPI_DRIFT_WHITELIST_PATH"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [tests/models/anthropic/test_openapi_schema.py:1-42]()

For details, see Test Suite & Fixtures (Child Page #10.2).

---

## 10.3. CI/CD Workflows & Release Automation

Continuous integration runs via GitHub Actions workflows (including `tests.yml`). Release automation is managed through tools like `release-please` and custom release generation scripts that bundle wheel distributions, package indexes, Docker images, and Homebrew formulae. Contributor interactions and bug reports are guided by standardized issue templates [.github/ISSUE_TEMPLATE/bug.yml:1-105]().

```mermaid
graph TD
    sub20["PR / Release Trigger"] --> |"GitHub Actions"| sub21["tests.yml Workflow"]
    sub20 --> |"Release PR"| sub22["release-please Action"]
    sub22 --> |"Tag Creation"| sub23["generate-release Script"]
    
    sub23 --> |"Build Artifacts"| sub24["Wheels / Docker / Homebrew"]
    sub21 --> |"Issue Submissions"| sub25[".github/ISSUE_TEMPLATE/bug.yml"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-105]()

For details, see CI/CD Workflows & Release Automation (Child Page #10.3).

---

## 10.4. Documentation Site (Fern)

Documentation is published using Fern configurations and generators defined in project navigation files like `docs.yml`. The site aggregates guides, reference manuals, and automatically generated OpenAPI specifications (`openapi.json`) to provide a complete developer portal.

For details, see Documentation Site (Fern) (Child Page #10.4).

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-8]()

---

