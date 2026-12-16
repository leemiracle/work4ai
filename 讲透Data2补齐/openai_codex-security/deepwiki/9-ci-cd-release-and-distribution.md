<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 9 CI/CD, Release, and Distribution · fetched 2026-11-22 -->

# CI/CD, Release, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-ci-results.mjs](.github/scripts/check-ci-results.mjs)
- [.github/scripts/select-ci-checks.mjs](.github/scripts/select-ci-checks.mjs)
- [.github/scripts/test-ci-selection.mjs](.github/scripts/test-ci-selection.mjs)
- [.github/scripts/test-verify-pr-source.mjs](.github/scripts/test-verify-pr-source.mjs)
- [.github/scripts/verify-pr-source.mjs](.github/scripts/verify-pr-source.mjs)
- [.github/workflows/node-ci.yml](.github/workflows/node-ci.yml)
- [.github/workflows/test-quality.yml](.github/workflows/test-quality.yml)
- [docs/ci.md](docs/ci.md)
- [sdk/typescript/TESTING.md](sdk/typescript/TESTING.md)
- [sdk/typescript/tests-ts/container-ci-workflow.test.ts](sdk/typescript/tests-ts/container-ci-workflow.test.ts)
- [sdk/typescript/tests-ts/skeleton.test.ts](sdk/typescript/tests-ts/skeleton.test.ts)
- [sdk/typescript/tests-ts/workflow-quality.test.ts](sdk/typescript/tests-ts/workflow-quality.test.ts)

</details>



This page provides an overview of the automation, testing, release, and distribution infrastructure for Codex Security. The system utilizes GitHub Actions workflows, Bun and pnpm monorepo tooling, automated container builds, and rigorous validation gates to ensure cross-platform compatibility, secure credential handling, and reproducible artifact distribution.

For detailed information, refer to the child pages covering CI pipelines, release automation, the GitHub Action package, testing infrastructure, and evaluation harnesses.

---

## 9.1. GitHub Actions CI Pipelines

The primary validation pipeline is defined in `.github/workflows/node-ci.yml`, which orchestrates change classification, static checks, native module compilation, multi-platform test shards, and security evaluation contracts [.github/workflows/node-ci.yml:1-161](). The workflow dynamically selects required checks based on the pull request diff using `.github/scripts/select-ci-checks.mjs` [.github/workflows/node-ci.yml:58-64]().

Key pipeline stages include:
* **classify changes**: Analyzes modified paths to determine required test matrices [.github/workflows/node-ci.yml:23-46]().
* **static-checks**: Runs TypeScript typechecking, formatting checks, and dependency lockfile audits [.github/workflows/node-ci.yml:86-133]().
* **native**: Compiles and caches native Rust modules via `native-artifacts.yml` [.github/workflows/node-ci.yml:134-145]().
* **test**: Executes sharded test suites across Linux, macOS, and Windows runners [.github/workflows/node-ci.yml:135-149]().

For deep technical details, see [GitHub Actions CI Pipelines](#9.1).

Sources: [.github/workflows/node-ci.yml:1-161](), [.github/scripts/select-ci-checks.mjs:1-175]().

## 9.2. Release Automation and Publishing

Release automation manages rolling release PRs, semantic version calculations, and secure artifact distribution. Publishing workflows enforce strict dependency verification and generate cryptographic provenance for npm packages and container images.

Releases are governed by instructions in `RELEASING.md` and executed via GitHub workflows that build packages, verify packaging integrity using `sdk/typescript/scripts/check-package.mjs`, and publish to registries with SLSA provenance [sdk/typescript/TESTING.md:66-82]().

For deep technical details, see [Release Automation and Publishing](#9.2).

Sources: [sdk/typescript/TESTING.md:66-82]().

## 9.3. GitHub Action

The `github-action/` package wraps the Codex Security CLI and SDK for consumption as a standard GitHub Action. It parses action inputs via `action.yml`, executes main runner workflows in `main.ts`, manages runtime resolution, and posts scan results back to pull requests as comments or SARIF uploads. The package bundles its output into `dist/index.cjs` for execution [.github/workflows/node-ci.yml:79-85]().

For deep technical details, see [GitHub Action](#9.3).

Sources: [.github/workflows/node-ci.yml:79-85]().

## 9.4. Testing Infrastructure

The testing architecture is centered around `sdk/typescript/tests-ts/`, leveraging Bun's test runner for high-performance test execution with sharding and randomized seeds [sdk/typescript/TESTING.md:33-120](). It incorporates dependency injection patterns for CLI and API integration tests, Python `pytest` suites for plugin validation, and isolated devcontainer configurations.

For deep technical details, see [Testing Infrastructure](#9.4).

Sources: [sdk/typescript/TESTING.md:1-140]().

## 9.5. Evaluation Harnesses

The `evals/` directory houses evaluation suites including the `triage-finding` Promptfoo suite (assertions, calibration datasets, SASTbench), secret-discovery, standard-time-budget, check-skills, and workflow-routing evals [sdk/typescript/TESTING.md:41](). These harnesses validate model response quality and execute automatically via the `eval-contracts` job in CI [.github/workflows/node-ci.yml:42]().

For deep technical details, see [Evaluation Harnesses](#9.5).

Sources: [.github/workflows/node-ci.yml:1-46](), [sdk/typescript/TESTING.md:33-42]().

---

## CI/CD and Distribution Entity Mapping

The following diagrams illustrate the relationship between workflow definitions, selection scripts, and release execution components within the codebase.

### CI Workflow Job Topology
```mermaid
graph TD
    classDef file fill:none,stroke:none;
    
    Workflow["node-ci.yml"] --> Classify["classify-changes job"]
    Classify --> Select["select-ci-checks.mjs"]
    Select --> Static["static-checks job"]
    Select --> Native["native job"]
    Native --> Package["package job"]
    Package --> Test["test shards"]
    
    subgraph "Sources"
        Workflow --- CIFile[".github/workflows/node-ci.yml"]
        Select --- SelectScript[".github/scripts/select-ci-checks.mjs"]
        Test --- TestDir["sdk/typescript/tests-ts/"]
    end
    
    class CIFile,SelectScript,TestDir file;
```
Sources: [.github/workflows/node-ci.yml:22-155](), [.github/scripts/select-ci-checks.mjs:70-132]().

### Release and Packaging Flow
```mermaid
graph LR
    classDef file fill:none,stroke:none;

    Source["TypeScript Source"] --> Build["pnpm build"]
    Build --> Pack["pnpm pack"]
    Pack --> Tarball["Release Tarball .tgz"]
    Tarball --> Check["check-package.mjs"]
    Check --> Publish["npm publish --provenance"]

    subgraph "Code Entities"
        Check --- CheckScript["sdk/typescript/scripts/check-package.mjs"]
        Publish --- TestFile["sdk/typescript/TESTING.md"]
    end

    class CheckScript,TestFile file;
```
Sources: [sdk/typescript/TESTING.md:54-82]().

---

