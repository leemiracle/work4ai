<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 8 CI/CD & Infrastructure · fetched 2026-11-13 -->

# CI/CD & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/community_code.yml](.github/workflows/community_code.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/kotlin_agent_sdk_build_and_test.yml](.github/workflows/kotlin_agent_sdk_build_and_test.yml)
- [.github/workflows/presubmit-lint.yml](.github/workflows/presubmit-lint.yml)
- [.github/workflows/python_ci.yml](.github/workflows/python_ci.yml)
- [.github/workflows/run_evals.yml](.github/workflows/run_evals.yml)
- [.github/workflows/swift_build_and_test.yml](.github/workflows/swift_build_and_test.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [.github/workflows/validate_blueprints.yml](.github/workflows/validate_blueprints.yml)
- [.github/workflows/validate_specifications.yml](.github/workflows/validate_specifications.yml)
- [.github/workflows/web_ci.yml](.github/workflows/web_ci.yml)
- [.github/workflows/weekly-audit.yml](.github/workflows/weekly-audit.yml)
- [scripts/triage.mjs](scripts/triage.mjs)
- [scripts/triage.test.mjs](scripts/triage.test.mjs)
- [swift/core/Sources/A2UICore/Models/Resolved+Conformances.swift](swift/core/Sources/A2UICore/Models/Resolved+Conformances.swift)

</details>



The A2UI project utilizes a robust CI/CD system based on GitHub Actions to manage its multi-language monorepo. The infrastructure is designed to handle complex build dependencies across TypeScript/JavaScript, Python, Kotlin, Swift, and Dart, ensuring that changes to core protocol logic are validated across all downstream renderers and SDKs.

## Infrastructure Overview

The repository manages dependencies using a combination of `yarn` (for web renderers and tools), `uv` (for Python SDKs and evals), `gradle` (for Kotlin), and `flutter` (for Dart packages). A key characteristic of the build system is the **dependency graph**, where `@a2ui/web_core` serves as the foundation for framework-specific renderers, which in turn support sample applications and developer tools.

### Build Dependency Graph
The following diagram illustrates how core packages propagate through the build system and are associated with specific CI triggers.

**Build Propagation and CI Logic**
```mermaid
graph TD
    subgraph "Specification Layer"
        spec["specification/vX_Y"]
    end

    subgraph "Core Logic"
        web_core["@a2ui/web_core"]
        md_it["@a2ui/markdown-it"]
    end

    subgraph "Framework Renderers"
        ang["@a2ui/angular"]
        lit["@a2ui/lit"]
        react["@a2ui/react"]
    end

    subgraph "Tools & Samples"
        editor["@a2ui/editor"]
        composer["A2UI Composer"]
        samples["Client Samples"]
    end

    spec --> web_core
    web_core --> ang
    web_core --> lit
    web_core --> react
    md_it --> react
    lit --> editor
    lit --> composer
    ang --> samples
    react --> samples

    style spec stroke-dasharray: 5 5
```
Sources: [.github/workflows/web_ci.yml:50-75](), [.github/workflows/validate_specifications.yml:20-28](), [.github/workflows/python_ci.yml:20-38]()

## Workflow Pipelines

The CI system is divided into granular workflows triggered by path-specific changes using `dorny/paths-filter` [.github/workflows/web_ci.yml:46-47](). This prevents unnecessary builds while ensuring full coverage for affected components.

- **Web and Node.js CI**: The primary pipeline for web assets, covering `ci-renderers`, `ci-tools`, and `ci-samples` [.github/workflows/web_ci.yml:76-148]().
- **Python CI**: Validates Python SDKs, conformance, and agent-related components via `python_ci.yml` [.github/workflows/python_ci.yml:15](). It also includes checks for generated Express parsers and Python runtime tests for the Dart CLI.
- **Kotlin Agent SDK**: Builds and tests the Kotlin agent SDK, including formatting checks, using `kotlin_agent_sdk_build_and_test.yml` [.github/workflows/kotlin_agent_sdk_build_and_test.yml:15]().
- **Swift Core**: Validates the Swift core SDK, including running tests, via `swift_build_and_test.yml` [.github/workflows/swift_build_and_test.yml:15]().
- **Documentation**: The `docs.yml` workflow builds and deploys the MkDocs documentation site, including schema copying and admonition conversion [.github/workflows/docs.yml:24-28]().
- **Evaluation Framework**: The `run_evals.yml` workflow executes LLM-based evaluations for Python, TypeScript, and Dart SDKs, with scheduled runs to catch regressions [.github/workflows/run_evals.yml:15-46]().
- **Presubmit Lint**: The `presubmit-lint.yml` workflow performs static checks, license header validation, and formatting checks across all languages using `fix_format.sh` [.github/workflows/presubmit-lint.yml:15-101]().
- **Triage**: The `triage.yml` workflow automates flagging and unflagging issues and PRs based on predefined rules, ensuring timely attention to items needing review [.github/workflows/triage.yml:23-45]().

For details, see [Workflow Pipelines](#8.1).

## Workspace Management & Caching

The project employs a multi-layered caching strategy to optimize build times in GitHub Actions, specifically targeting `node_modules`, `uv` environments, and `wireit` execution states.

| Tool | Purpose | Configuration Site |
| :--- | :--- | :--- |
| **yarn** | Manages web workspaces and dependencies with `corepack` [.github/workflows/validate_specifications.yml:51](). | `package.json` |
| **uv** | Manages Python environments and SDK builds [.github/workflows/python_ci.yml:86](). | `pyproject.toml` [[tool.uv.workspace]] [pyproject.toml:25-44]() |
| **wireit** | Provides incremental build capabilities and caching [.github/workflows/web_ci.yml:115](). | `package.json` scripts |
| **gradle** | Manages Kotlin SDK builds and testing [.github/workflows/kotlin_agent_sdk_build_and_test.yml:67](). | `kotlin/agent_sdk_legacy/gradlew` [kotlin/agent_sdk_legacy/gradlew]() |

### GitHub Actions Cache Strategy
The CI workflows use `google/wireit` action to persist the `.wireit` directory [.github/workflows/web_ci.yml:115](), and `actions/setup-node` to cache `yarn` dependencies [.github/workflows/validate_specifications.yml:57-59](). Python environments are managed by `uv`, which uses `uv.lock` for deterministic resolution [uv.lock:1-36]().

Sources: [.github/workflows/web_ci.yml:115](), [.github/workflows/validate_specifications.yml:57-59](), [.github/workflows/python_ci.yml:86](), [pyproject.toml:25-44]()

## Repository Scripts

Standardized scripts in the `scripts/` directory ensure environment consistency across developer machines and CI runners.

- **`fix_format.sh`**: A unified formatter orchestrating `prettier` (JS/TS), `pyink` (Python), `dart format` (Flutter), `swift-format` (Swift), and `ktfmt` (Kotlin) [scripts/fix_format.sh:42-160]().
- **`create_issue.sh`**: Automatically generates GitHub issues when scheduled CI tasks (like E2E or Evals) fail on the `main` branch [.github/workflows/run_evals.yml:113]().
- **`setup-node` Action**: A composite action that configures Corepack, Node.js, and Yarn with immutable installs.
- **`run_skills_tests.py`**: Executes unit tests for agent skills, ensuring their functionality [.github/workflows/python_ci.yml:126]().

**Code Entity Association**
```mermaid
graph LR
    subgraph "Scripts & CI Entities"
        fmt_script["scripts/fix_format.sh"]
        issue_script["scripts/create_issue.sh"]
        license_check["addlicense"]
        uv_tool["uv"]
        run_skills_tests["scripts/run_skills_tests.py"]
    end

    subgraph "CI Workflows"
        fmt_wf["Presubmit Lint (format-check)"]
        lic_wf["Presubmit Lint (static-checks)"]
        eval_wf["Run A2UI Evals"]
        python_ci_wf["Python CI"]
    end

    fmt_script -- "Called by" --> fmt_wf
    issue_script -- "Reports failures for" --> eval_wf
    license_check -- "Used by" --> lic_wf
    uv_tool -- "Used in" --> python_ci_wf
    run_skills_tests -- "Called by" --> python_ci_wf
```
Sources: [scripts/fix_format.sh:28-31](), [.github/workflows/presubmit-lint.yml:15-101](), [.github/workflows/run_evals.yml:113](), [.github/workflows/python_ci.yml:126]()

## Releases & Publishing

The project includes release pipelines for publishing packages to various ecosystems. The `ci-renderers` job explicitly verifies the NPM publish script integrity by running `publish_npm.test.mjs` [.github/workflows/web_ci.yml:123](). Python packages are similarly built using `uv build --all` in CI [.github/workflows/python_ci.yml:124]().

For details, see [Releases & Publishing](#8.2).

## Spec-Driven Development (SDD) & Blueprints

The CI infrastructure supports the SDD methodology by running `validate_specifications.yml` [.github/workflows/validate_specifications.yml:15]() to ensure that all JSON examples in the `specification/` directory adhere to the latest schema definitions. Additionally, `validate_blueprints.yml` ensures the integrity and correctness of the `blueprints/` directory, which defines module and feature structures.

For details, see [Spec-Driven Development (SDD) & Blueprints](#8.3).

Sources: [.github/workflows/web_ci.yml:123](), [.github/workflows/python_ci.yml:124](), [.github/workflows/validate_specifications.yml:68](), [.github/workflows/validate_blueprints.yml]()

---

