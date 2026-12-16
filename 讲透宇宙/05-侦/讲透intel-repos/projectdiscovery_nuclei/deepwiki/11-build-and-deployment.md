<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 11 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/compat-checks.yaml](.github/workflows/compat-checks.yaml)
- [.github/workflows/flamegraph.yaml](.github/workflows/flamegraph.yaml)
- [.github/workflows/fuzz.yaml](.github/workflows/fuzz.yaml)
- [.github/workflows/generate-docs.yaml](.github/workflows/generate-docs.yaml)
- [.github/workflows/generate-pgo.yaml](.github/workflows/generate-pgo.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/perf-regression.yaml](.github/workflows/perf-regression.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.goreleaser](Dockerfile.goreleaser)

</details>



This page describes the build system, release process, and deployment options for the Nuclei vulnerability scanner. It covers building from source, Docker image construction, and the CI/CD pipelines that manage testing and automated releases.

## 1. Building from Source

Nuclei is written in Go and utilizes a standard Go build toolchain. The project includes a `Makefile` that orchestrates compilation, dependency verification, and testing.

### 1.1 Prerequisites
- **Go Version**: Go 1.27 or newer is required as specified in the builder stage of the `Dockerfile` [[Dockerfile:2-2]()] and used in the release workflows [[.github/workflows/release.yaml:26-28]()].
- **Build Tools**: `build-base` (on Alpine) or equivalent C-compiler tools for certain dependencies [[Dockerfile:4-4]()].

### 1.2 Makefile Targets
The `Makefile` defines several key targets for developers:
- `make verify`: Downloads and verifies Go module dependencies [[Dockerfile:7-7]()].
- `make build`: Compiles the Nuclei CLI binary into `./bin/nuclei` [[Dockerfile:8-8]()].
- `make test`: Runs unit tests with the race detector enabled [[.github/workflows/tests.yaml:60-62]()].
- `make template-validate`: Validates the syntax of existing templates [[.github/workflows/tests.yaml:158-158]()].
- `make integration`: Executes the integration test suite [[.github/workflows/tests.yaml:122-122]()].
- `make functional`: Executes functional tests [[.github/workflows/tests.yaml:146-146]()].

For detailed build instructions, requirements, and compilation flags, see **[Building from Source](#11.1)**.

Sources: [[Dockerfile:1-9]()] [[.github/workflows/tests.yaml:57-62]()] [[.github/workflows/tests.yaml:122-122]()] [[.github/workflows/tests.yaml:146-146]()]

---

## 2. Docker Deployment

Nuclei provides official Docker images based on Alpine Linux. These images are designed to be lightweight while including all necessary dependencies for full protocol support (including headless scanning).

### 2.1 Multi-Stage Build
The `Dockerfile` uses a multi-stage approach to ensure the final image contains only the necessary runtime artifacts:
1.  **Builder Stage**: Uses `golang:1.27-alpine` to compile the binary [[Dockerfile:2-9]()].
2.  **Release Stage**: Uses `alpine:latest` and installs runtime dependencies:
    - `chromium`: Required for the Headless browser protocol [[Dockerfile:13-13]()].
    - `bind-tools`: Provides DNS utilities [[Dockerfile:13-13]()].
    - `ca-certificates`: For secure HTTPS communication [[Dockerfile:13-13]()].
    - The compiled `nuclei` binary is copied to `/usr/local/bin/` [[Dockerfile:14-14]()].

### 2.2 Container Orchestration
A Helm chart is available for deploying Nuclei within Kubernetes environments. Official images are built for multiple architectures including `amd64` and `arm64` using Docker `buildx` [[.goreleaser.yml:57-80]()].

For Docker usage patterns and Helm details, see **[Docker and Kubernetes Deployment](#11.2)**.

Sources: [[Dockerfile:1-16]()] [[.goreleaser.yml:50-80]()]

---

## 3. CI/CD Integration

Nuclei utilizes GitHub Actions for a comprehensive automation pipeline that covers linting, testing, and multi-platform releases.

### 3.1 Pipeline Flow (tests.yaml)
The primary CI workflow executes the following stages:
- **Linting**: Uses `golangci-lint` and `make vet` to enforce code quality [[.github/workflows/tests.yaml:20-32]()].
- **Security**: Runs `CodeQL` analysis [[.github/workflows/tests.yaml:160-201]()] and `govulncheck` [[.github/workflows/govulncheck.yaml:9-30]()] to identify vulnerabilities.
- **Testing**: Executes unit, integration, and functional tests across Ubuntu, Windows, and macOS [[.github/workflows/tests.yaml:34-147]()].
- **Performance**: Tracks performance regressions [[.github/workflows/perf-regression.yaml:8-39]()] and generates flamegraphs [[.github/workflows/flamegraph.yaml:7-61]()].

### 3.2 Release Process
Automated releases are handled by `GoReleaser` [[.goreleaser.yml:1-125]()].
- **PGO (Profile-Guided Optimization)**: The release workflow triggers a PGO generation step [[.github/workflows/generate-pgo.yaml:8-50]()] to optimize the binary using `-pgo=auto` [[.goreleaser.yml:26-26]()]. Real-world CPU profiles are collected by running Nuclei against a target [[.github/workflows/generate-pgo.yaml:31-44]()].
- **Cross-Platform**: Binaries are built for Linux, Windows, and Darwin across multiple architectures (amd64, arm64, 386, arm) [[.goreleaser.yml:15-16]()].

### 3.3 System Mapping: CI to Code
The following diagram illustrates how GitHub Action workflows interact with specific code entities and build tools.

**CI/CD Entity Mapping**
```mermaid
graph TD
    subgraph "GitHub_Actions_Space"
        T_WF["tests.yaml"]
        R_WF["release.yaml"]
        P_WF["generate-pgo.yaml"]
        G_WF["govulncheck.yaml"]
    end

    subgraph "Code_&_Build_Space"
        MK["Makefile"]
        GR[".goreleaser.yml"]
        PGO["cmd/nuclei/default.pgo"]
        MAIN["cmd/nuclei/main.go"]
        TESTS["internal/tests/functional/"]
    end

    T_WF -- "calls" --> MK
    R_WF -- "triggers" --> P_WF
    R_WF -- "configures" --> GR
    P_WF -- "outputs" --> PGO
    G_WF -- "scans" --> MAIN
    GR -- "builds" --> MAIN
    MK -- "runs" --> TESTS
```

For details on the pipeline stages and PGO, see **[CI/CD Integration](#11.3)**.

Sources: [[.github/workflows/tests.yaml:1-201]()] [[.github/workflows/release.yaml:1-40]()] [[.goreleaser.yml:8-30]()] [[.github/workflows/generate-pgo.yaml:15-15]()] [[.github/workflows/govulncheck.yaml:1-30]()]

---

## 4. Build Architecture Overview

The following diagram bridges high-level build concepts to the specific files and configurations used in the Nuclei repository.

**Build System Component Map**
```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        B_SRC["Building from Source"]
        D_IMG["Docker Image"]
        REL["Automated Release"]
        OPT["Optimization (PGO)"]
    end

    subgraph "Code_Entity_(File/Path)"
        F_MK["/Makefile"]
        F_DF["/Dockerfile"]
        F_GR[".goreleaser.yml"]
        F_PGO["cmd/nuclei/default.pgo"]
        F_GH[".github/workflows/"]
    end

    B_SRC <--> F_MK
    D_IMG <--> F_DF
    REL <--> F_GR
    REL <--> F_GH
    OPT <--> F_PGO
    OPT <--> F_GH
```

Sources: [[Dockerfile:1-10]()] [[.goreleaser.yml:1-10]()] [[.github/workflows/release.yaml:1-10]()] [[.github/workflows/generate-pgo.yaml:15-15]()]

---

