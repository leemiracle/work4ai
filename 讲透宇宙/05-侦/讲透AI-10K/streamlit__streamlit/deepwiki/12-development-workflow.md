<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 12 Development Workflow · fetched 2026-11-19 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitignore](.claude/.gitignore)
- [.claude/agents/qa-testing-feature.md](.claude/agents/qa-testing-feature.md)
- [.claude/agents/reviewing-local-changes.md](.claude/agents/reviewing-local-changes.md)
- [.claude/agents/simplifying-local-changes.md](.claude/agents/simplifying-local-changes.md)
- [.claude/commands/qa-testing-feature.md](.claude/commands/qa-testing-feature.md)
- [.claude/skills/AGENTS.md](.claude/skills/AGENTS.md)
- [.claude/skills/finalizing-pr/SKILL.md](.claude/skills/finalizing-pr/SKILL.md)
- [.claude/skills/implementing-feature/SKILL.md](.claude/skills/implementing-feature/SKILL.md)
- [.cursor/.gitignore](.cursor/.gitignore)
- [.cursor/rules/overview.mdc](.cursor/rules/overview.mdc)
- [.cursor/rules/python.mdc](.cursor/rules/python.mdc)
- [.cursor/rules/skills.mdc](.cursor/rules/skills.mdc)
- [.cursor/rules/typescript.mdc](.cursor/rules/typescript.mdc)
- [.github/.gitignore](.github/.gitignore)
- [.github/actions/make_init/action.yml](.github/actions/make_init/action.yml)
- [.github/actions/playwright_install/action.yml](.github/actions/playwright_install/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/python.instructions.md](.github/instructions/python.instructions.md)
- [.github/instructions/skills.instructions.md](.github/instructions/skills.instructions.md)
- [.github/instructions/typescript.instructions.md](.github/instructions/typescript.instructions.md)
- [.github/workflows/cli-regression.yml](.github/workflows/cli-regression.yml)
- [.github/workflows/enforce-pre-commit.yml](.github/workflows/enforce-pre-commit.yml)
- [.github/workflows/ensure-relative-imports.yml](.github/workflows/ensure-relative-imports.yml)
- [.github/workflows/js-tests.yml](.github/workflows/js-tests.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/playwright-changed-files.yml](.github/workflows/playwright-changed-files.yml)
- [.github/workflows/playwright-custom-components.yml](.github/workflows/playwright-custom-components.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-preview.yml](.github/workflows/pr-preview.yml)
- [.github/workflows/python-bare-executions.yml](.github/workflows/python-bare-executions.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-labels.yml](.github/workflows/require-labels.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/snapshot-hygiene.yml](.github/workflows/snapshot-hygiene.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [lib/AGENTS.md](lib/AGENTS.md)
- [scripts/assets/code-review-instructions.md](scripts/assets/code-review-instructions.md)
- [scripts/generate_agent_rules.py](scripts/generate_agent_rules.py)
- [wiki/README.md](wiki/README.md)
- [wiki/code-style-guide.md](wiki/code-style-guide.md)
- [wiki/new-feature-guide.md](wiki/new-feature-guide.md)
- [wiki/release-process.md](wiki/release-process.md)

</details>



This document provides a high-level overview of the complete development lifecycle for Streamlit, from local environment setup and coding standards to automated testing, CI/CD pipelines, and final package distribution.

For detailed information about specific workflow areas, see the following child pages:
- **[Development Environment & Tools](#12.1)**: Setting up the dev environment, `uv` and `yarn` usage, pre-commit hooks, and the specs/wiki authoring process.
- **[CI/CD Pipeline](#12.2)**: Detailed breakdown of GitHub Actions workflows, test execution matrix, PR preview system, and the release process.
- **[Testing Infrastructure](#18)**: Deep dive into the multi-layer testing strategy including `AppTest`, Vitest, and Playwright.

## Overview of the Development Lifecycle

The Streamlit development process is orchestrated primarily through a `Makefile` that abstracts complex build and test sequences across the Python backend and TypeScript frontend.

```mermaid
graph TD
    subgraph "Local Development Space"
        SETUP["make init"] --> CODE["Edit Code"]
        CODE --> LINT["make python-lint<br/>make frontend-lint"]
        LINT --> UNIT["make python-tests<br/>make frontend-tests"]
        UNIT --> E2E["make run-e2e-test"]
    end

    subgraph "Code Entity Space"
        CODE_PY["lib/streamlit/"]
        CODE_TS["frontend/"]
        CODE_PROTO["proto/streamlit/proto/"]
        
        LINT_TOOL["ruff / oxlint"]
        UNIT_TOOL["pytest / vitest"]
        E2E_TOOL["playwright"]
    end

    CODE -.-> CODE_PY
    CODE -.-> CODE_TS
    CODE -.-> CODE_PROTO
    LINT -.-> LINT_TOOL
    UNIT -.-> UNIT_TOOL
    E2E -.-> E2E_TOOL

    E2E --> PR["Create Pull Request"]

    subgraph "CI/CD Space"
        PR --> GHA["GitHub Actions"]
        GHA --> MATRIX["Test Matrix<br/>(Python 3.9 - 3.12)"]
        MATRIX --> PREVIEW["PR Preview App"]
    end

    PREVIEW --> MERGE["Merge to develop"]
    MERGE --> RELEASE["Release Workflow"]
```

**Sources:** [CONTRIBUTING.md:78-91](), [.github/copilot-instructions.md:3-33](), [.github/workflows/pr-preview.yml:1-18]()

## Core Development Commands

The repository utilizes `uv` for Python dependency management and `yarn` for the frontend. The `Makefile` provides a unified interface for these tools.

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `make init` | Full environment setup | `python-init`, `frontend-init`, `protobuf` [Makefile:66-68]() |
| `make protobuf` | Recompile communication layer | `protoc` for Python and JS [Makefile:100-125]() |
| `make python-tests` | Run backend unit tests | `uv run pytest lib/tests/` [Makefile:180-185]() |
| `make frontend-tests` | Run frontend unit tests | `yarn vitest` in `frontend/` [Makefile:227-231]() |
| `make run-e2e-test` | Run specific Playwright test | `uv run pytest e2e_playwright/` [Makefile:244-250]() |
| `make package` | Build distributable wheel | Compiles frontend and runs `setup.py` [Makefile:296-304]() |

**Sources:** [CONTRIBUTING.md:100-112](), [.github/copilot-instructions.md:43-79]()

## Automated Quality Gates (CI/CD)

Every pull request triggers a series of GitHub Actions to ensure stability across supported environments.

```mermaid
flowchart LR
    TRIGGER["PR / Push"] --> PY_TEST["python-tests.yml"]
    TRIGGER --> JS_TEST["js-tests.yml"]
    TRIGGER --> PW_TEST["playwright.yml"]
    TRIGGER --> PW_CHANGED["playwright-changed-files.yml"]
    
    subgraph "Verification Layer"
        PY_TEST --> PY_MAT["Matrix: Python 3.9-3.12<br/>Linters, Types, Unit Tests"]
        JS_TEST --> JS_COV["Vitest Coverage<br/>Knip Analysis, Linters, Types"]
        PW_TEST --> PW_BRW["Chromium / Firefox / Webkit<br/>Full E2E Suite"]
        PW_CHANGED --> PW_SUBSET["Subset of E2E Tests<br/>(Changed Files)"]
    end

    subgraph "Deployment Layer"
        PY_MAT --> WHL["Build .whl"]
        WHL --> S3["Upload to S3"]
        S3 --> COMMENT["Post PR Link"]
    end
```

### Key Workflows
- **`python-tests.yml`**: Executes the backend test suite across the full matrix of supported Python versions, including linters and type checkers [ .github/workflows/python-tests.yml:59-109]().
- **`js-tests.yml`**: Handles frontend linting, type checking, and unit testing with Vitest, along with Knip analysis for unused code [ .github/workflows/js-tests.yml:23-112]().
- **`playwright.yml`**: Runs the full suite of end-to-end tests to verify the integration between the React frontend and the Tornado backend across different browsers [ .github/workflows/playwright.yml:23-75]().
- **`playwright-changed-files.yml`**: Optimizes E2E testing by running only relevant tests based on changed files in a pull request, improving feedback speed [ .github/workflows/playwright-changed-files.yml:53-170]().
- **`pr-preview.yml`**: Builds a temporary version of Streamlit and generates a preview link for reviewers, facilitating easier review of UI changes [ .github/workflows/pr-preview.yml:135-210]().

**Sources:** [.github/workflows/python-tests.yml:1-109](), [.github/workflows/js-tests.yml:1-112](), [.github/workflows/playwright.yml:1-75](), [.github/workflows/playwright-changed-files.yml:1-170](), [.github/workflows/pr-preview.yml:1-210]()

## Release Process

Streamlit follows two primary release tracks:
1. **Nightly Builds**: Automated daily releases to `streamlit-nightly` on PyPI, triggered by a cron schedule [ .github/workflows/nightly.yml:1-6](). This workflow creates a new tag, updates version information, runs all tests, and then builds and uploads the wheel to S3 [ .github/workflows/nightly.yml:41-196]().
2. **Stable Releases**: Manually triggered workflows that perform final validations before publishing to the main `streamlit` package [ .github/workflows/release.yml:3-5](). This process includes running all tests, verifying the git tag against the codebase version, building the package, uploading to PyPI, and creating a GitHub release [ .github/workflows/release.yml:8-126]().

The release workflow ensures that the version defined in the git tag matches the version in the codebase via `scripts/verify_version.py` [ .github/workflows/release.yml:97-100]().

**Sources:** [.github/workflows/nightly.yml:1-196](), [.github/workflows/release.yml:1-128]()

---

