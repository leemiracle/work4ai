<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 7 Testing and CI/CD · fetched 2026-11-19 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/.codemapignore](.github/workflows/.codemapignore)
- [.github/workflows/Makefile](.github/workflows/Makefile)
- [.github/workflows/build-test-core-x86.jsonnet](.github/workflows/build-test-core-x86.jsonnet)
- [.github/workflows/build-test-core-x86.yml](.github/workflows/build-test-core-x86.yml)
- [.github/workflows/build-test-docker.jsonnet](.github/workflows/build-test-docker.jsonnet)
- [.github/workflows/build-test-docker.yml](.github/workflows/build-test-docker.yml)
- [.github/workflows/build-test-osx-arm64.jsonnet](.github/workflows/build-test-osx-arm64.jsonnet)
- [.github/workflows/build-test-osx-arm64.yml](.github/workflows/build-test-osx-arm64.yml)
- [.github/workflows/build-test-osx-x86.jsonnet](.github/workflows/build-test-osx-x86.jsonnet)
- [.github/workflows/build-test-osx-x86.yml](.github/workflows/build-test-osx-x86.yml)
- [.github/workflows/libs/actions.libsonnet](.github/workflows/libs/actions.libsonnet)
- [.github/workflows/libs/docker.libsonnet](.github/workflows/libs/docker.libsonnet)
- [.github/workflows/libs/gha.libsonnet](.github/workflows/libs/gha.libsonnet)
- [.github/workflows/libs/semgrep.libsonnet](.github/workflows/libs/semgrep.libsonnet)
- [.github/workflows/libs/util.libsonnet](.github/workflows/libs/util.libsonnet)
- [.github/workflows/libs/windows.libsonnet](.github/workflows/libs/windows.libsonnet)
- [.github/workflows/lint.jsonnet](.github/workflows/lint.jsonnet)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/semgrep.jsonnet](.github/workflows/semgrep.jsonnet)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/sync-with-PRO.jsonnet](.github/workflows/sync-with-PRO.jsonnet)
- [.github/workflows/sync-with-PRO.yml](.github/workflows/sync-with-PRO.yml)
- [.github/workflows/tests.jsonnet](.github/workflows/tests.jsonnet)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/trigger-semgrep-comparison-argo.jsonnet](.github/workflows/trigger-semgrep-comparison-argo.jsonnet)
- [.github/workflows/trigger-semgrep-comparison-argo.yml](.github/workflows/trigger-semgrep-comparison-argo.yml)
- [languages/bash/generic/Bash_to_generic.mli](languages/bash/generic/Bash_to_generic.mli)
- [languages/bash/tree-sitter/Parse_bash_tree_sitter.mli](languages/bash/tree-sitter/Parse_bash_tree_sitter.mli)
- [languages/dockerfile/ast/AST_dockerfile.ml](languages/dockerfile/ast/AST_dockerfile.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.ml](languages/dockerfile/ast/AST_dockerfile_loc.ml)
- [languages/dockerfile/ast/AST_dockerfile_loc.mli](languages/dockerfile/ast/AST_dockerfile_loc.mli)
- [languages/dockerfile/generic/Dockerfile_to_generic.ml](languages/dockerfile/generic/Dockerfile_to_generic.ml)
- [languages/dockerfile/generic/Dockerfile_to_generic.mli](languages/dockerfile/generic/Dockerfile_to_generic.mli)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.ml)
- [languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli](languages/dockerfile/tree-sitter/Parse_dockerfile_tree_sitter.mli)
- [languages/php/menhir/lexer_php.mll](languages/php/menhir/lexer_php.mll)
- [libs/lib_parsing/Parsing_helpers.ml](libs/lib_parsing/Parsing_helpers.ml)
- [libs/lib_parsing/Pos.ml](libs/lib_parsing/Pos.ml)
- [libs/lib_parsing/Pos.mli](libs/lib_parsing/Pos.mli)
- [libs/lib_parsing/Tok.ml](libs/lib_parsing/Tok.ml)
- [libs/lib_parsing/Tok.mli](libs/lib_parsing/Tok.mli)
- [libs/lib_parsing/Unit_tok.ml](libs/lib_parsing/Unit_tok.ml)
- [src/core/Core_error.ml](src/core/Core_error.ml)
- [src/core/Core_error.mli](src/core/Core_error.mli)
- [src/engine/tests/Test_compare_matches.ml](src/engine/tests/Test_compare_matches.ml)
- [src/engine/tests/Test_engine.ml](src/engine/tests/Test_engine.ml)
- [src/engine/tests/Unit_engine.ml](src/engine/tests/Unit_engine.ml)
- [src/metachecking/Check_rule.mli](src/metachecking/Check_rule.mli)
- [src/metachecking/Test_metachecking.ml](src/metachecking/Test_metachecking.ml)
- [src/metachecking/Unit_metachecking.ml](src/metachecking/Unit_metachecking.ml)
- [src/osemgrep/core/Error.ml](src/osemgrep/core/Error.ml)
- [src/osemgrep/core/Error.mli](src/osemgrep/core/Error.mli)
- [src/osemgrep/core/Migration.ml](src/osemgrep/core/Migration.ml)
- [src/osemgrep/core/Migration.mli](src/osemgrep/core/Migration.mli)
- [src/reporting/Nosemgrep.ml](src/reporting/Nosemgrep.ml)
- [tests/patterns/dockerfile/cmd-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-ellipsis.sgrep](tests/patterns/dockerfile/cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile](tests/patterns/dockerfile/cmd-named-ellipsis.dockerfile)
- [tests/patterns/dockerfile/cmd-named-ellipsis.sgrep](tests/patterns/dockerfile/cmd-named-ellipsis.sgrep)
- [tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile](tests/patterns/dockerfile/entrypoint-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-ellipsis.sgrep)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.dockerfile)
- [tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep](tests/patterns/dockerfile/healthcheck-options-cmd-ellipsis.sgrep)
- [tests/patterns/dockerfile/strings.dockerfile](tests/patterns/dockerfile/strings.dockerfile)
- [tests/patterns/dockerfile/strings.sgrep](tests/patterns/dockerfile/strings.sgrep)

</details>



Semgrep employs a multi-layered testing infrastructure across both GitHub Actions and CircleCI to ensure code quality, catch regressions, and validate performance. This page provides an overview of the testing systems and CI/CD pipelines.

**Key Components:**
- **Testing Framework**: OCaml unit tests via Testo, Python pytest suite, snapshot testing ([page 7.1](#7.1))
- **GitHub Actions**: Main CI pipeline for building, testing, and releasing across platforms ([page 7.2](#7.2))
- **CircleCI**: Dogfooding, benchmarks, and scheduled validation ([page 7.3](#7.3))
- **E2E Testing**: Integration tests that simulate real CI usage ([page 7.4](#7.4))
- **Benchmarking**: Performance monitoring and regression detection ([page 7.5](#7.5))

## 1. Testing Layers

Semgrep's testing infrastructure consists of multiple layers, each serving a specific purpose:

```mermaid
graph TB
    Unit["Unit Tests<br/>(Unit_engine.ml, pytest)"]
    Integration["Integration Tests<br/>(Test_engine.ml)"]
    E2E["E2E Tests<br/>(test-e2e-semgrep-ci.yml)"]
    QA["QA Tests<br/>(Real repos)"]
    Bench["Benchmarks<br/>(perf/run-benchmarks)"]
    
    Unit --> Integration
    Integration --> E2E
    E2E --> QA
    
    Bench -.monitors.-> Unit
    Bench -.monitors.-> Integration
    Bench -.monitors.-> E2E
    
    style Unit fill:#f9f9f9
    style Integration fill:#f9f9f9
    style E2E fill:#f9f9f9
    style QA fill:#f9f9f9
    style Bench fill:#f9f9f9
```

### 1.1. Test Categories

| Test Type | Implementation | Purpose | Runs On |
|-----------|---------------|---------|---------|
| **OCaml Unit Tests** | [src/engine/tests/Unit_engine.ml]() | Test pattern matching, taint analysis, etc. | Every commit |
| **Python CLI Tests** | [cli/tests/default/]() | Test CLI commands, output formatting | Every commit |
| **Snapshot Tests** | [cli/tests/default/e2e/snapshots/]() | Verify output consistency | Every commit |
| **QA Tests** | [cli/tests/qa/]() | Test on real public repositories | Every commit |
| **E2E Tests** | [.github/workflows/test-e2e-semgrep-ci.yml]() | Simulate real CI workflows | On specific triggers |
| **Benchmarks** | [perf/run-benchmarks]() | Monitor performance | Scheduled & on-demand |
| **Metachecker Tests** | [src/metachecking/Test_metachecking.ml]() | Validate rules themselves | Every commit |

For details on the testing framework organization and test execution, see [Testing Framework (page 7.1)](#7.1).

### 1.2. Test Execution Flow

**Unit Test Execution:**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant Core as build-test-core-x86
    participant CLI as test-cli
    
    Dev->>GHA: Push commit
    GHA->>Core: Build semgrep-core
    Core->>Core: Run Unit_engine.ml tests
    Core->>Core: make test
    Core->>GHA: Upload semgrep-core artifact
    
    GHA->>CLI: Download artifact
    CLI->>CLI: Run pytest
    CLI->>CLI: PYTEST_EXTRA_ARGS="--snapshot-update"
    CLI->>CLI: make ci-test
    CLI->>GHA: Report results
```

Sources: [.github/workflows/tests.yml:1-296](), [.github/workflows/tests.jsonnet:1-442](), [src/engine/tests/Unit_engine.ml:1-50]()

## 2. CI/CD Systems Overview

Semgrep uses two primary CI systems working in tandem:

### 2.1. GitHub Actions (Primary CI)

GitHub Actions handles all build, test, and release workflows. Workflows are generated from Jsonnet templates for maintainability.

**Main CI Flow (`tests.yml`):**

```mermaid
graph TB
    Trigger["Pull Request / Push to develop"]
    
    Trigger --> TestCore["test-semgrep-core"]
    Trigger --> TestOsemgrep["test-osemgrep"]
    Trigger --> BuildCore["build-test-core-x86"]
    
    BuildCore --> Artifact["semgrep-core-x86-artifact"]
    
    Artifact --> TestCLI["test-cli<br/>(Python 3.10-3.14)"]
    Artifact --> TestQA["test-qa<br/>(splits 1-4)"]
    Artifact --> BenchLite["benchmarks-lite"]
    
    Trigger --> BuildDocker["build-test-docker"]
    BuildDocker --> DockerPerf["build-test-docker-performance-tests"]
    
    Trigger --> BuildOSX["build-test-osx-x86<br/>build-test-osx-arm64"]
    
    TestCLI --> SnapshotUpdate["Auto-update snapshots<br/>(if needed)"]
```

**Key Workflow Files:**
- [.github/workflows/tests.yml](): Main test orchestration (generated from [.github/workflows/tests.jsonnet]())
- [.github/workflows/lint.yml](): Pre-commit hooks, actionlint, jsonnet validation
- [.github/workflows/build-test-core-x86.yml](): Core OCaml build on Alpine Linux
- [.github/workflows/build-test-osx-x86.yml]() / [.github/workflows/build-test-osx-arm64.yml](): macOS builds
- [.github/workflows/build-test-docker.yml](): Multi-arch Docker image builds

For detailed workflow orchestration, see [GitHub Actions Workflows (page 7.2)](#7.2).

### 2.2. CircleCI (Dogfooding & Scheduled Jobs)

CircleCI serves a complementary role, primarily for dogfooding and scheduled validation. It runs Semgrep on the Semgrep codebase itself and executes scheduled benchmarks.

For CircleCI pipeline details, see [CircleCI Pipeline (page 7.3)](#7.3).

### 2.3. Workflow Generation

Workflows are maintained as Jsonnet templates and compiled to YAML:

```mermaid
graph LR
    Jsonnet["tests.jsonnet<br/>lint.jsonnet<br/>etc."]
    Libs["libs/*.libsonnet<br/>(semgrep, actions, gha)"]
    Makefile[".github/workflows/Makefile"]
    YAML["tests.yml<br/>lint.yml<br/>etc."]
    
    Jsonnet --> Makefile
    Libs --> Makefile
    Makefile -->|"scripts/jsonnet_to_yaml.sh"| YAML
    
    style Jsonnet fill:#f9f9f9
    style YAML fill:#f9f9f9
```

The [.github/workflows/Makefile]() compiles `.jsonnet` files to `.yml` using [scripts/jsonnet_to_yaml.sh](). Library functions in [.github/workflows/libs/]() provide reusable building blocks.

Sources: [.github/workflows/tests.jsonnet:1-442](), [.github/workflows/Makefile:1-42](), [.github/workflows/libs/semgrep.libsonnet:1-441](), [.github/workflows/libs/actions.libsonnet:1-346](), [.github/workflows/libs/gha.libsonnet:1-133]()

## 3. Platform Coverage

Semgrep is built and tested across multiple platforms and architectures:

| Platform | Architecture | Container/Runner | Build Workflow | Notes |
|----------|--------------|------------------|----------------|-------|
| **Linux** | x86_64 | `alpine:3.23` | [build-test-core-x86.yml]() | Primary platform, static linking |
| **macOS** | x86_64 (Intel) | `macos-15-intel` | [build-test-osx-x86.yml]() | Last Intel runner image |
| **macOS** | arm64 (Apple Silicon) | `macos-latest` | [build-test-osx-arm64.yml]() | Native ARM64 |
| **Docker** | Multi-arch | Depot + `alpine:3.23` | [build-test-docker.yml]() | linux/amd64, linux/arm64 |

**Build Process Per Platform:**

```mermaid
graph TB
    Checkout["actions/checkout<br/>(with submodules)"]
    OpamSetup["semgrep/setup-ocaml@...<br/>(ocaml-compiler: 5.3.0)"]
    InstallDeps["opam exec -- make install-deps"]
    Build["opam exec -- make"]
    Test["opam exec -- make test"]
    Artifact["Create artifacts.tgz"]
    Upload["actions/upload-artifact"]
    
    Checkout --> OpamSetup
    OpamSetup --> InstallDeps
    InstallDeps --> Build
    Build --> Test
    Test --> Artifact
    Artifact --> Upload
    
    style Checkout fill:#f9f9f9
    style Build fill:#f9f9f9
    style Test fill:#f9f9f9
```

All platform workflows follow this structure with platform-specific adjustments for dependencies and compilers.

Sources: [.github/workflows/build-test-core-x86.yml:1-46](), [.github/workflows/build-test-osx-x86.yml:1-44](), [.github/workflows/build-test-osx-arm64.yml:1-41](), [.github/workflows/libs/semgrep.libsonnet:53-82]()

## 4. Artifact Flow

Artifacts are the primary mechanism for sharing build outputs between jobs:

```mermaid
graph TB
    BuildCore["build-test-core-x86"]
    BuildOSXx86["build-test-osx-x86"]
    BuildOSXarm64["build-test-osx-arm64"]
    
    ArtifactCore["semgrep-core-x86-artifact"]
    ArtifactOSXx86["semgrep-osx-${{github.sha}}"]
    ArtifactOSXarm64["semgrep-osx-arm64-${{github.sha}}"]
    
    TestCLI["test-cli"]
    TestQA["test-qa"]
    BenchLite["benchmarks-lite"]
    
    BuildCore -->|"actions/upload-artifact"| ArtifactCore
    BuildOSXx86 -->|"actions/upload-artifact"| ArtifactOSXx86
    BuildOSXarm64 -->|"actions/upload-artifact"| ArtifactOSXarm64
    
    ArtifactCore -->|"actions/download-artifact"| TestCLI
    ArtifactCore -->|"actions/download-artifact"| TestQA
    ArtifactCore -->|"actions/download-artifact"| BenchLite
    
    TestCLI -->|Install to /usr/bin| RunPytest["pytest tests"]
    TestQA -->|Install to /usr/bin| RunQA["pytest tests/qa"]
```

Artifacts contain the compiled `semgrep-core` binary packaged as `artifacts.tgz`. Consuming jobs download, extract, and install them before running tests.

Sources: [.github/workflows/tests.yml:17-41](), [.github/workflows/tests.yml:97-104](), [.github/workflows/tests.jsonnet:130-140]()

## 5. Quality Gates

### 5.1. Linting Workflow

The [.github/workflows/lint.yml]() workflow enforces code quality:

**Lint Jobs:**

| Job | Tool | Purpose | Workflow Step |
|-----|------|---------|---------------|
| **pre-commit** | pre-commit hooks | Run formatters, linters, semgrep rules | [lint.yml:26-50]() |
| **github-actions** | actionlint | Validate GHA workflow syntax | [lint.yml:3-13]() |
| **jsonnet-gha** | jsonnet + diff | Ensure `.yml` files match `.jsonnet` sources | [lint.yml:14-25]() |

The pre-commit job runs with `SKIP: check-opam-conflicts` to avoid false positives in CI that wouldn't occur locally.

Sources: [.github/workflows/lint.yml:1-65](), [.github/workflows/lint.jsonnet:1-109]()

### 5.2. Dogfooding

Semgrep analyzes its own codebase via [.github/workflows/semgrep.yml]():

```mermaid
graph LR
    Trigger["Pull Request Target"]
    
    Trigger --> SemgrepCI["semgrep-ci<br/>(container: semgrep/semgrep:canary)"]
    Trigger --> SemgrepCIOSS["semgrep-ci-oss<br/>(--oss-only)"]
    Trigger --> SemgrepCIDebug["semgrep-ci-debug<br/>(--debug)"]
    
    SemgrepCI -->|checkout| Run1["semgrep ci"]
    SemgrepCIOSS -->|checkout| Run2["semgrep ci --oss-only"]
    SemgrepCIDebug -->|checkout| Run3["semgrep ci --debug"]
```

This workflow uses `pull_request_target` to allow fork PRs to access secrets, and runs three variants to test different modes. The canary image is used to catch issues before stable releases.

Sources: [.github/workflows/semgrep.yml:1-45](), [.github/workflows/semgrep.jsonnet:1-61]()

## 6. Snapshot Testing

The CLI tests use pytest snapshots to verify output consistency. When tests fail due to intentional changes:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Test as test-cli Job
    participant Git as Git Repository
    participant PR as Pull Request
    
    Dev->>Test: Push commit
    Test->>Test: Run pytest with --snapshot-update
    Test->>Test: Tests fail (snapshots differ)
    
    Test->>Git: Detect snapshot changes
    Test->>Git: git config fetch.recurseSubmodules false
    Test->>Git: Create branch: snapshot-updates-${{run_id}}
    
    Test->>Git: Commit: cli/tests/default/e2e/snapshots
    Test->>Git: Push to branch
    
    Test->>PR: Comment with instructions
    PR->>Dev: "Accept snapshots with:<br/>git cherry-pick ..."
```

The snapshot update process is automated via [EndBug/add-and-commit]() action. Failed tests trigger automatic snapshot commits to a temporary branch, with instructions posted as PR comments.

Sources: [.github/workflows/tests.yml:113-156](), [.github/workflows/tests.jsonnet:31-93]()

## 4. CI/CD Infrastructure

### 4.1. GitHub Actions

All CI/CD workflows use GitHub Actions, with workflows defined in `.github/workflows`. These workflows are actually generated from `.jsonnet` templates for better maintainability.

The workflows use several patterns:
- Reusable workflows (with `workflow_call`)
- Matrix builds for testing on multiple platforms
- Artifact sharing between jobs
- Caching for faster builds

Sources: [.github/workflows/libs/semgrep.libsonnet](), [.github/workflows/libs/actions.libsonnet](), [.github/workflows/libs/gha.libsonnet]()

### 4.2. Self-Testing

Semgrep tests itself (dogfooding) in several ways:

1. Running `semgrep` on its own codebase via GitHub Actions
2. Using pre-commit hooks with Semgrep rules
3. Running `make check` that executes Semgrep on the codebase

This self-testing helps find bugs and ensures Semgrep works correctly on real-world code.

Sources: [.github/workflows/semgrep.yml](), [.pre-commit-config.yaml:215-308](), [Makefile:463-483]()

## 5. Benchmarking

Semgrep includes benchmarking infrastructure to monitor performance:

1. Basic benchmarks run on every PR to detect regressions
2. More extensive benchmarks run on merges to develop
3. Performance is tracked over time via metrics collection

```mermaid
flowchart TD
    PR["Pull Request"] --> Bench["benchmarks-lite"]
    Bench --> Run["Run Basic Benchmarks"]
    
    Merge["Merge to develop"] --> Full["Full Benchmarks"]
    Full --> RunFull["Run Extended Benchmarks"]
    RunFull --> Compare["Compare to Previous"]
    Compare --> Report["Report Performance Changes"]
```

Sources: [.github/workflows/tests.yml:279-316](), [Makefile:432-438]()

## 6. Building from Source

To build Semgrep from source:

```bash
# Install dependencies
make install-deps

# Build semgrep-core
make core

# Build the Python CLI
make copy-core-for-cli
cd cli && pipenv install --dev
```

Platform-specific notes:
- **MacOS**: Uses `brew` for dependencies
- **Linux**: Uses native package managers
- **Windows**: Requires special handling for dependencies

Docker builds follow a multi-stage process defined in the Dockerfile.

Sources: [Makefile:83-126](), [Dockerfile]()

## 7. Automated Testing Examples

Here's how the testing systems work together to validate a rule in the Semgrep test infrastructure:

```mermaid
flowchart TD
    Rule["Rule: eqeq.yaml"] --> TestEngine["Test Engine"]
    Target["Target File: eqeq.py"] --> TestEngine
    
    TestEngine --> ParseRule["Parse Rule"]
    TestEngine --> ParseTarget["Parse Target"]
    ParseRule --> FindPattern["Extract Patterns"]
    ParseTarget --> AST["Generate AST"]
    
    FindPattern --> Match["Pattern Matcher"]
    AST --> Match
    
    Match --> ActualMatches["Actual Matches"]
    
    Target --> Annotations["Parse Annotations"]
    Annotations --> ExpectedMatches["Expected Matches"]
    
    ActualMatches --> Compare["Compare Results"]
    ExpectedMatches --> Compare
    
    Compare --> Report["Generate Test Report"]
```

This testing approach allows rule authors to write tests for their rules by:

1. Creating a rule file (e.g., `useless-if.yaml`)
2. Creating a target file with the same name (e.g., `useless-if.py`)
3. Adding annotations in the target file that indicate where matches should occur
4. Running `semgrep test` to validate the rule

Sources: [src/osemgrep/cli_test/Test_subcommand.ml](), [src/osemgrep/cli_test/Test_annotation.ml]()

---

