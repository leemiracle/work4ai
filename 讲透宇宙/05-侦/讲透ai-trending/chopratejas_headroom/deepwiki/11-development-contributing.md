<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 11 Development & Contributing · fetched 2026-11-19 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/act/docker-version.json](.github/act/docker-version.json)
- [.github/act/pr-governance-invalid.json](.github/act/pr-governance-invalid.json)
- [.github/act/pr-governance-valid.json](.github/act/pr-governance-valid.json)
- [.github/act/release-published.json](.github/act/release-published.json)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.release-please-config.json](.release-please-config.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [crates/headroom-py/Cargo.toml](crates/headroom-py/Cargo.toml)
- [docker-bake.hcl](docker-bake.hcl)
- [docs/README.md](docs/README.md)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [headroom/_ort.py](headroom/_ort.py)
- [headroom/cli/copilot_auth.py](headroom/cli/copilot_auth.py)
- [headroom/release_version.py](headroom/release_version.py)
- [scripts/changelog-gen.py](scripts/changelog-gen.py)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [scripts/tests/test_changelog_gen.py](scripts/tests/test_changelog_gen.py)
- [scripts/validate-workflows.sh](scripts/validate-workflows.sh)
- [tests/test_cli/test_copilot_auth.py](tests/test_cli/test_copilot_auth.py)
- [tests/test_install/test_paths.py](tests/test_install/test_paths.py)
- [tests/test_release_version.py](tests/test_release_version.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)
- [tests/test_transforms/test_ort_dylib.py](tests/test_transforms/test_ort_dylib.py)

</details>



This page provides technical guidance for developers contributing to Headroom. It covers development environment setup, testing workflows, CI/CD pipelines, and architectural principles that guide design decisions. Headroom is a high-performance system combining a Python frontend with a Rust core, necessitating a setup that handles both ecosystems.

---

## Development Environment Setup

### Requirements & Tooling
Headroom supports Python 3.10 through 3.13 [.github/workflows/ci.yml:34](). Development requires **Node 18+** for commitlint hooks [CONTRIBUTING.md:95]() and the **Rust toolchain** (specifically version 1.95.0 or 1.96.0) to compile the performance-critical extension modules [.github/workflows/rust.yml:53](), [.github/workflows/ci.yml:107]().

### Local Setup Workflow
The recommended workflow uses `uv` for dependency management or a standard `venv`. Running `scripts/install-git-hooks.sh` is mandatory for contributors to ensure local checks match CI gates [CONTRIBUTING.md:76]().

```bash
git clone https://github.com/chopratejas/headroom.git
cd headroom
python -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
# Builds the Rust extension 'headroom._core' via maturin
python -m pip install -e ".[dev,relevance,proxy]"
# Install pre-commit, commit-msg, and pre-push hooks
./scripts/install-git-hooks.sh
```

The `install-git-hooks.sh` script sets up a `pre-push` hook that runs `make ci-precheck`, catching failures like `cargo fmt` drift or lint violations before they reach GitHub.

For detailed instructions on multi-version testing and coverage requirements, see [Development Setup & Testing](#11.1).

**Sources:** [CONTRIBUTING.md:89-104](), [.github/workflows/ci.yml:1-119](), [.github/workflows/rust.yml:45-63]()

---

## Testing & Evaluation Strategy

### Test Suites
Headroom employs a multi-tiered testing strategy:
- **Core Tests**: Unit and integration tests for transformation logic and CLI [CONTRIBUTING.md:98]().
- **Rust Parity Tests**: Nightly jobs ensuring the Rust implementation of `SmartCrusher` behaves identically to the Python reference [.github/workflows/rust.yml:125-150]().
- **Evaluation Suite**: A specialized suite in `headroom/evals/` that measures compression ratios and CCR (Compress-Cache-Retrieve) lossless integrity [.github/workflows/eval.yml:47-56]().
- **Release Smoke Tests**: Runtime gates that install built wheels into representative customer environments to verify `headroom._core` imports before publishing [.github/workflows/release.yml:51-55]().

### Contribution Requirements
Every bug fix must include a reproduction and a test that fails before the fix [CONTRIBUTING.md:27-31](). PRs require a **"Real behavior proof"**—terminal output or logs proving the change works in a live environment, not just in mocks [CONTRIBUTING.md:34-46]().

**Sources:** [CONTRIBUTING.md:25-46](), [.github/workflows/eval.yml:1-135](), [tests/test_release_workflows.py:51-64]()

---

## CI/CD Pipeline

The CI/CD architecture is designed for speed and safety, using parallel shards and a "build-once" philosophy for the Rust extension.

### Pipeline Architecture
1. **Lint & Change Detection**: Skips heavy work for docs-only changes [.github/workflows/ci.yml:39-72]().
2. **Build Wheel**: Compiles the Rust extension once using a fast `ci` profile and shares it as an artifact [.github/workflows/ci.yml:97-120]().
3. **Parallel Sharding**: Tests are split into 4 parallel shards using `pytest-split` to minimize wall-clock time [.github/workflows/ci.yml:154-157]().
4. **Automated Releases**: Managed via `release-please` and `release.yml`. Merging a release PR triggers a multi-package publish to PyPI, npm, and GHCR [.github/workflows/release.yml:28-36]().

### High-Level CI/CD Flow
```mermaid
graph TD
    subgraph "Local Checks"
        [scripts/install-git-hooks.sh] --> GitHooks["pre-commit / pre-push"]
    end

    subgraph "GitHub Actions CI (.github/workflows/ci.yml)"
        Changes["changes (paths-filter)"] --> BuildWheel["build-wheel (maturin)"]
        BuildWheel --> TestShards["test (4 shards)"]
        BuildWheel --> Lint["lint (ruff/mypy)"]
    end

    subgraph "Release Pipeline (.github/workflows/release.yml)"
        ReleaseTrigger["release: published"] --> DetectVer["detect-version"]
        DetectVer --> BuildWheels["build-wheels (cross-platform)"]
        BuildWheels --> SmokeTest["smoke-import-wheels"]
        SmokeTest --> Publish["publish-pypi / publish-npm"]
    end

    GitHooks -->|git push| Changes
    TestShards -->|Merge Release PR| ReleaseTrigger
```

For detailed workflow definitions and gate requirements, see [CI/CD Pipeline](#11.2).

**Sources:** [.github/workflows/ci.yml:1-196](), [.github/workflows/release.yml:1-122](), [docs/content/docs/releases.mdx:63-76]()

---

## Architecture & Design Principles

### Core Invariants
- **Safety First**: Never drop user/assistant content. Prefer false negatives (no compression) over data loss [CONTRIBUTING.md:129]().
- **Performance**: P99 latency for transforms must remain under 50ms [CONTRIBUTING.md:131]().
- **No OpenSSL Dependency**: To ensure cross-platform wheel portability, the build tree is gated to prevent `openssl-sys` from being pulled, favoring `rustls` [tests/test_release_workflows.py:80-97]().

### Mapping Values to Code
The following diagram bridges high-level architectural goals to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Natural Language Goals"
        LowLatency["'Low Latency (<50ms)'"]
        Safety["'Safety: No Data Loss'"]
        Portability["'Cross-Platform Portability'"]
    end

    subgraph "Code Entity Space"
        RustSC["SmartCrusher (crates/headroom-py)"]
        TransPipe["TransformPipeline (headroom/transforms/pipeline.py)"]
        NoSSL["test_no_openssl_sys (tests/test_release_workflows.py)"]
        Maturin["pyproject.toml (maturin build)"]
    end

    LowLatency --> RustSC
    Safety --> TransPipe
    Portability --> NoSSL
    Portability --> Maturin
```

For a deep dive into the "Safety First" implementation and performance benchmarks, see [Architecture & Design Principles](#11.3).

**Sources:** [CONTRIBUTING.md:127-132](), [tests/test_release_workflows.py:80-104](), [.github/workflows/rust.yml:88-93]()

---

## Coding Standards

| Standard | Requirement | Tooling |
| :--- | :--- | :--- |
| **Linting** | PEP 8, 100 char line limit | `ruff==0.15.17` [.github/workflows/ci.yml:89-91]() |
| **Typing** | Strict type hints for public APIs | `mypy==1.20.2` [.github/workflows/ci.yml:89-95]() |
| **Commits** | Conventional Commits | `commitlint` [CONTRIBUTING.md:85]() |
| **Documentation** | Google-style docstrings | Manual Review [CONTRIBUTING.md:123]() |

**Sources:** [CONTRIBUTING.md:121-126](), [.github/workflows/ci.yml:89-95]()

---

## Child Pages
- [Development Setup & Testing](#11.1) — Detailed local environment and test execution guide.
- [CI/CD Pipeline](#11.2) — Deep dive into GitHub Actions and release automation.
- [Architecture & Design Principles](#11.3) — Core philosophies and system invariants.

---

