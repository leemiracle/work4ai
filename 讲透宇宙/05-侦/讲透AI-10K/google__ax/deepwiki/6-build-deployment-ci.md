<!-- source: DeepWiki mcp.deepwiki.com · repo google/ax · page 6 Build, Deployment & CI · fetched 2026-11-19 -->

# Build, Deployment & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-binaries.yml](.github/workflows/check-binaries.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.golangci.yaml](.golangci.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [hack/tools/golangci-lint/go.mod](hack/tools/golangci-lint/go.mod)
- [hack/tools/golangci-lint/go.sum](hack/tools/golangci-lint/go.sum)

</details>



## Purpose and Scope

This page provides a high-level overview of how the AX control plane and worker components are built, containerized, deployed to Kubernetes, validated via continuous integration, and documented for automated agents. AX relies on standard Go tooling, container runtimes (`podman` or `docker`), Makefiles, and Kubernetes manifests [Makefile:1-39](), [CONTRIBUTING.md:36-41]().

For comprehensive details on each sub-topic, refer to the child pages:
- [Makefile, Codegen & Container Images](#6.1) — Makefile targets, container CLI detection, cross-compilation, digest extraction, `Dockerfile.server`, and `Dockerfile.task-runner`.
- [Kubernetes Deployment Manifests](#6.2) — Manifests in `deploy/`, `ax-system` namespace, image substitution, and environment configurations.
- [Unit & Integration Testing](#6.3) — Test organization (`server_test.go`, mock servers, postgres store tests, `make test`).
- [End-to-End Tests on Kind](#6.4) — `test/e2e` suite, `hack/` provisioning scripts, harnesses, and runner images.
- [CI Workflows, Rulesets & Contributing](#6.5) — GitHub Actions workflows (`go.yml`, `check-binaries.yml`), `CONTRIBUTING.md`, golangci-lint config, and licensing.
- [Agent Skills & AGENTS.md](#6.6) — Agent-facing documentation conventions, `AGENTS.md`, and skill symlinks (`.gemini/`, `.claude/`, `.agents/`).

Sources: [Makefile:1-39](), [CONTRIBUTING.md:36-41]()

---

## 6.1. Makefile, Codegen & Container Images

The build and packaging mechanics of AX are centralized in the root `Makefile`. It defines targets for compiling local binaries (`cmd/ax`, `cmd/ax-server`), cross-compiling isolated runners (`cmd/ax-task-runner`), detecting container CLI tools (`podman` or `docker`), and extracting container image digests for reliable orchestration [Makefile:38-73](), [Makefile:87-103]().

```mermaid
title "Build System Code Entities"
graph TD
    subgraph "Makefile Targets"
        TargetBuild["make build"]
        TargetImages["make images"]
    end
    subgraph "Go Packages & Binaries"
        CmdAx["cmd/ax"]
        CmdServer["cmd/ax-server"]
        CmdRunner["cmd/ax-task-runner"]
    end
    subgraph "Container Artifacts"
        DockerServer["Dockerfile.server"]
        DockerRunner["Dockerfile.task-runner"]
        DigestFiles["bin/*.digest"]
    end

    TargetBuild -->|compiles| CmdAx
    TargetBuild -->|compiles| CmdServer
    TargetImages -->|cross-compiles| CmdRunner
    TargetImages -->|uses| DockerServer
    TargetImages -->|uses| DockerRunner
    DockerServer -->|generates digest| DigestFiles
```
Sources: [Makefile:38-103]()

For details on Makefile targets, cross-compilation with `CGO_ENABLED=0`, environment variables like `AX_IMAGE_REPO`, and buf-based protobuf generation, see [Makefile, Codegen & Container Images](#6.1).

---

## 6.2. Kubernetes Deployment Manifests

AX components are deployed into the `ax-system` Kubernetes namespace [Makefile:124-126](). The deployment configuration utilizes raw manifests in the `deploy/` directory, including `postgres.yaml` (StatefulSet and `ax-postgres` secret configuration) and `ax-server.yaml` [Makefile:128-143]().

For details on manifest structures, secret management, image tag substitution, and component configurations, see [Kubernetes Deployment Manifests](#6.2).

Sources: [Makefile:124-143]()

---

## 6.3. Unit & Integration Testing

Validation of the codebase relies on Go unit and integration tests [CONTRIBUTING.md:63-75](). Test execution covers loopback gRPC server semantics (`server_test.go`), reconciler logic with mock control servers, and PostgreSQL store implementations [CONTRIBUTING.md:63-75](), [.github/workflows/go.yml:60-69]().

For deeper insights into test organization, mock structures, and running tests via `make test`, see [Unit & Integration Testing](#6.3).

Sources: [CONTRIBUTING.md:63-75](), [.github/workflows/go.yml:60-69]()

---

## 6.4. End-to-End Tests on Kind

End-to-end validation utilizes a local Kind cluster provisioned via scripts in `hack/` (such as `setup-e2e-kind.sh`) [Makefile:44](). The `test/e2e` suite runs scenario-based validations against a live Substrate environment and dedicated runner images (`Dockerfile.task-runner.e2e`) [Makefile:44]().

For details on cluster provisioning, harness execution, and cleanup scripts, see [End-to-End Tests on Kind](#6.4).

Sources: [Makefile:44]()

---

## 6.5. CI Workflows, Rulesets & Contributing

Continuous integration is enforced via GitHub Actions workflows (`go.yml` for build and test validation, and `check-binaries.yml` to prevent accidental binary commits) [.github/workflows/go.yml:1-69](), [.github/workflows/check-binaries.yml:1-44](). Contribution standards, CLA requirements, and local development loops are documented in `CONTRIBUTING.md` [CONTRIBUTING.md:1-133](), alongside linter configs in `.golangci.yaml` [.golangci.yaml:1-23]().

```mermaid
title "Testing and CI Workflows Code Entities"
graph TD
    subgraph "CI Workflows"
        GoWorkflow[".github/workflows/go.yml"]
        CheckBinaries[".github/workflows/check-binaries.yml"]
    end
    subgraph "Verification Actions"
        GoTest["go test -v ./..."]
        TidyCheck["make verify"]
        BinaryCheck["git diff --numstat"]
    end

    GoWorkflow -->|executes| GoTest
    GoWorkflow -->|enforces| TidyCheck
    CheckBinaries -->|detects binaries| BinaryCheck
```
Sources: [.github/workflows/go.yml:1-69](), [.github/workflows/check-binaries.yml:1-44](), [CONTRIBUTING.md:1-133](), [.golangci.yaml:1-23]()

For instructions on contributing, setting up your local environment, and reporting security issues, see [CI Workflows, Rulesets & Contributing](#6.5).

---

## 6.6. Agent Skills & AGENTS.md

The repository includes native agent-facing documentation and executable skills to guide coding agents working within the codebase. This encompasses conventions defined in `AGENTS.md`, task execution skills under `skills/substrate` and `skills/sync-contract`, and corresponding symlinks (`.gemini/`, `.claude/`, `.agents/`).

For details on agent conventions and available skills, see [Agent Skills & AGENTS.md](#6.6).

Sources: [CONTRIBUTING.md:1-133]()

---

