<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 8 Testing, CI, and Governance · fetched 2026-11-28 -->

# Testing, CI, and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [pytest.ini](pytest.ini)
- [requirements-dev.txt](requirements-dev.txt)
- [service/scripts/setup_ctrlregen.ps1](service/scripts/setup_ctrlregen.ps1)
- [tests/fixtures/sample_ai.html](tests/fixtures/sample_ai.html)
- [tests/fixtures/sample_ai.md](tests/fixtures/sample_ai.md)
- [tests/fixtures/sample_meta.svg](tests/fixtures/sample_meta.svg)

</details>



The `watermarks-remover` repository maintains a rigorous quality infrastructure encompassing an extensive `pytest` test suite, cross-platform GitHub Actions continuous integration, automated static analysis, and strict repository governance policies. This framework guarantees that watermark removal operations across text, image, audio, video, container, and PDF formats remain robust, secure, and regression-free.

The testing infrastructure bridges user requirements (Natural Language Space) to execution components and validation mechanisms (Code Entity Space).

**CI & Quality Infrastructure Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request / Push Workflow"]
    end

    subgraph "Code Entity Space"
        CI[".github/workflows/ci.yml"] --> TEST["python -m pytest -q"]
        CI --> LINT["python -m ruff check service tests"]
        CI --> SPEC["python -c server.openapi_spec()"]
        CI --> AUDIT["python -m pip_audit"]
        DEV["requirements-dev.txt"] --> TEST
        INI["pytest.ini"] --> TEST
    end

    PR --> CI
```
*Sources: [.github/workflows/ci.yml:1-103](), [requirements-dev.txt:1-6](), [pytest.ini:1-4]()*

---

## 8.1. Test Suite and Fixtures

The test suite is organized into over 80 test modules covering distinct functional areas including text cleaning, image/AV metadata parsing, container traversal, PDF remediation, HTTP server endpoints, detection heuristics, git hooks, and agent skills. Test execution is governed by `pytest.ini` which sets test discovery paths and default CLI options [[pytest.ini:1-4]().

Test fixtures located under `tests/fixtures/` supply standardized assets such as watermarked text samples [tests/fixtures/sample_ai.md](), AI-generated HTML/SVG markup [tests/fixtures/sample_ai.html](), [tests/fixtures/sample_meta.svg](), and structural metadata samples. For comprehensive details on module organization, fixture payloads, and roundtrip assertions, see [Test Suite and Fixtures](#8.1).

**Component Coverage Map**
```mermaid
graph LR
    subgraph "Test Configuration"
        TP["pytest.ini"]
    end

    subgraph "Test Fixtures"
        TF1["tests/fixtures/sample_ai.md"]
        TF2["tests/fixtures/sample_ai.html"]
        TF3["tests/fixtures/sample_meta.svg"]
    end

    subgraph "Execution Target"
        SUT["pytest test suite"]
    end

    TP --> SUT
    TF1 --> SUT
    TF2 --> SUT
    TF3 --> SUT
```
*Sources: [pytest.ini:1-4](), [tests/fixtures/sample_ai.md:1-8](), [tests/fixtures/sample_ai.html:1-12](), [tests/fixtures/sample_meta.svg:1-5]()*

*Sources: [pytest.ini:1-4](), [tests/fixtures/sample_ai.md:1-8](), [tests/fixtures/sample_ai.html:1-12](), [tests/fixtures/sample_meta.svg:1-5]()*

---

## 8.2. Security Hardening and Robustness Tests

Security-focused test suites enforce strict execution boundaries and defensive coding invariants across all parser layers. Key invariants verified include ReDoS-safe linear-time scanning, strict zip-bomb budgets, decompression caps, safe handling of truncated or malformed inputs, stdout purity guarantees, backup preservation, and binary execution guards.

These tests ensure that processing untrusted files or adversarial inputs cannot trigger denial-of-service conditions, memory exhaustion, or unexpected side effects. For a complete analysis of security invariants and test implementations, see [Security Hardening and Robustness Tests](#8.2).

*Sources: [.github/workflows/ci.yml:34-43](), [.github/workflows/codeql.yml:1-28]()*

---

## 8.3. CI Workflows and Repository Governance

Continuous integration is orchestrated via GitHub Actions workflows defined in `.github/workflows/ci.yml` and `.github/workflows/codeql.yml`. The primary CI pipeline executes a matrix across `ubuntu-latest`, `windows-latest`, and `macos-latest` running Python 3.12 [[.github/workflows/ci.yml:13-16](). 

The CI checks include:
*   **Test Execution**: Running `python -m pytest -q` across all platforms [[.github/workflows/ci.yml:26-27]().
*   **Static Analysis & Formatting**: Validating code style and lint rules using `ruff check` and `ruff format --check` via `requirements-dev.txt` dependencies [[requirements-dev.txt:6](), [.github/workflows/ci.yml:74-78]().
*   **OpenAPI Validation**: Ensuring the HTTP server's OpenAPI specification remains valid [[.github/workflows/ci.yml:29-32]().
*   **Security Auditing**: Scanning dependencies for known vulnerabilities using `pip-audit` [[requirements-dev.txt:4](), [.github/workflows/ci.yml:57-62]()].
*   **Static Code Analysis**: Scheduled and push-based analysis via CodeQL [[.github/workflows/codeql.yml:1-28]().

Repository governance is maintained through pinned development dependencies, automated dependency updates via Dependabot, issue and PR templates, and explicit codes of conduct and security reporting guidelines. For deep dives into CI workflows, matrix configurations, dependency dry-runs, and governance documents, see [CI Workflows and Repository Governance](#8.3).

*Sources: [.github/workflows/ci.yml:1-103](), [.github/workflows/codeql.yml:1-28](), [requirements-dev.txt:1-6]() *

---

