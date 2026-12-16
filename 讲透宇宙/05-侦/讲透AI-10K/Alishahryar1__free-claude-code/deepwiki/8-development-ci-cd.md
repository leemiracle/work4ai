<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 8 Development & CI/CD · fetched 2026-11-19 -->

# Development & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-environment/action.yml](.github/actions/ci-environment/action.yml)
- [.github/workflows/post-merge.yml](.github/workflows/post-merge.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/version-policy.yml](.github/workflows/version-policy.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/ci.ps1](scripts/ci.ps1)
- [scripts/ci.sh](scripts/ci.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/update/fcc-update](scripts/update/fcc-update)
- [scripts/update/fcc-update.cmd](scripts/update/fcc-update.cmd)
- [smoke/installers/test_installers.py](smoke/installers/test_installers.py)
- [tests/contracts/test_uv_policy.py](tests/contracts/test_uv_policy.py)
- [tests/scripts/test_ci_scripts.py](tests/scripts/test_ci_scripts.py)

</details>



This parent page provides a high-level overview of the development environment requirements, automated CI/CD pipeline, code quality standards, and logging architecture for `free-claude-code`. The project relies on a zero-defect engineering philosophy enforced via strict static analysis, managed Python environments, and sharded workflows.

For detailed breakdowns, refer to the child pages:
- [CI Pipeline, Sharding & Releases](#8.1)
- [Code Quality & Architectural Constraints](#8.2)
- [Logging & Tracing](#8.3)

---

## Development Environment

The project standardizes on Python 3.14 and utilizes `astral-sh/uv` for package management, dependency locking, and managed Python runtime execution [CONTRIBUTING.md:21-29](), [tests/contracts/test_uv_policy.py:4-23]().

### Prerequisites and Setup
- **Python 3.14**: Required runtime version specified in `pyproject.toml` and enforced by `uv` [CONTRIBUTING.md:58-58]().
- **uv**: Minimum required version constraints are validated via contract tests and CI scripts [tests/contracts/test_uv_policy.py:134-151]().
- **Initialization**: Developers clone the repository and run commands via `uv run` to ensure isolation [CONTRIBUTING.md:21-29](). Local verification replicates GitHub Actions checks using `scripts/ci.sh` or `scripts/ci.ps1` [CONTRIBUTING.md:33-42]().

**Sources:** [CONTRIBUTING.md:21-29](), [tests/contracts/test_uv_policy.py:134-151]()

---

## CI Pipeline, Sharding & Releases

The automated CI pipeline runs on GitHub Actions (.github/workflows/tests.yml) and executes a multi-stage quality check sequence including suppression bans, formatting checks, static analysis via `ty`, and sharded `pytest` and Playwright suites [CONTRIBUTING.md:33-54](). 

Sharding for test suites is dynamically generated using `scripts/ci_shards.py` and timed via `scripts/ci_timings.py` [.github/workflows/tests.yml:95-113](). Releases and version enforcement are governed by `.github/workflows/post-merge.yml` and `.github/workflows/version-policy.yml` [.github/workflows/post-merge.yml:80-111](), [.github/workflows/version-policy.yml:16-49]().

For detailed workflows, sharding matrices, local execution scripts, and release protocols, see **[CI Pipeline, Sharding & Releases](#8.1)**.

**Title: Development Tooling & Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        D1["AGENTS.mdDirectives"]
        D2["ZeroDefectPhilosophy"]
        D3["VersioningProtocol"]
    end

    subgraph "CodeEntitySpace"
        P1["pyproject_toml[pyproject.toml]"]
        P2["ci_environment[.github/actions/ci-environment/action.yml]"]
        P3["tests_workflow[.github/workflows/tests.yml]"]
        P4["ci_shards_script[scripts/ci_shards.py]"]
    end

    subgraph "ExecutionLayer"
        T1["ruff_format[scripts/ci.sh]"]
        T2["ty_check[scripts/ci.sh]"]
        T3["pytest_shards[scripts/ci_shards.py]"]
        T4["version_policy[.github/workflows/version-policy.yml]"]
    end

    D1 -->|DefinesConstraints| P3
    D2 -->|Enforces| T1
    D3 -->|Bumps| P1
    P1 -->|Configures| T2
    P2 -->|RestoresManagedPython| P3
    P4 -->|AllocatesShards| T3
```
**Sources:** [.github/workflows/tests.yml:79-113](), [.github/workflows/version-policy.yml:46-49](), [scripts/ci.sh:1-222](), [tests/contracts/test_uv_policy.py:1-51]()

---

## Code Quality & Architectural Constraints

The repository enforces strict coding standards and import boundaries as documented in `AGENTS.md` and `CONTRIBUTING.md`. Key policies include:
- **No Suppressions**: `# type: ignore` and `# ty: ignore` comments are explicitly banned [.github/workflows/tests.yml:41-47]().
- **Native Annotations**: Target Python 3.14 native lazy annotations without importing `from __future__ import annotations` [CONTRIBUTING.md:58-58]().
- **Versioning Protocol**: Production file updates require appropriate semver change prefixes (`patch:`, `minor:`, `major:`) in pull request titles [CONTRIBUTING.md:13-18]().

For detailed encapsulation rules, DRY protocol requirements, and import boundaries, see **[Code Quality & Architectural Constraints](#8.2)**.

**Sources:** [.github/workflows/tests.yml:41-47](), [CONTRIBUTING.md:13-58]()

---

## Logging & Tracing

Observability across the application is handled via `loguru` configured centrally in the codebase, integrated with uvicorn server logging, and bridged to `pytest` via `caplog`. Privacy flags such as `log_raw_api_payloads` and `log_raw_sse_events` control sensitive payload inspection.

For configuration details, structured tracing helpers in `core/`, and credential masking rules, see **[Logging & Tracing](#8.3)**.

**Title: CI/CD Workflow & Sharding Hierarchy**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["BranchProtectionRules"]
        NL2["LocalVerification"]
        NL3["DependencyCaching"]
    end

    subgraph "CodeEntitySpace"
        W_TESTS["tests_yml[.github/workflows/tests.yml]"]
        W_POST["post_merge_yml[.github/workflows/post-merge.yml]"]
        S_CI["ci_script[scripts/ci.sh]"]
        T_UV["uv_policy_test[tests/contracts/test_uv_policy.py]"]
    end

    subgraph "ToolingAndExecution"
        UV["setup_uv[.github/actions/ci-environment/action.yml]"]
        ACT["github_cache[actions/cache]"]
        RUN["github_runner[actions/runner]"]
    end

    NL1 --> W_TESTS
    NL2 --> S_CI
    NL3 --> W_POST
    W_TESTS -->|Restores| ACT
    W_POST -->|Saves| ACT
    W_TESTS -->|Uses| UV
    T_UV -->|Validates| W_TESTS
    RUN --> W_TESTS
```
**Sources:** [.github/workflows/tests.yml:1-136](), [.github/workflows/post-merge.yml:23-80](), [tests/contracts/test_uv_policy.py:1-51]()

---

