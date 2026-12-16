<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [OWNERS](OWNERS)
- [SECURITY_CONTACTS](SECURITY_CONTACTS)
- [code-of-conduct.md](code-of-conduct.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/ci/build-all.sh](hack/ci/build-all.sh)
- [hack/make-rules/update/all.sh](hack/make-rules/update/all.sh)
- [hack/make-rules/update/deps.sh](hack/make-rules/update/deps.sh)
- [hack/make-rules/update/generated.sh](hack/make-rules/update/generated.sh)
- [hack/make-rules/update/gofmt.sh](hack/make-rules/update/gofmt.sh)
- [hack/make-rules/verify/all.sh](hack/make-rules/verify/all.sh)
- [hack/make-rules/verify/generated.sh](hack/make-rules/verify/generated.sh)
- [hack/make-rules/verify/lint.sh](hack/make-rules/verify/lint.sh)
- [hack/make-rules/verify/shellcheck.sh](hack/make-rules/verify/shellcheck.sh)
- [hack/tools/.golangci.yml](hack/tools/.golangci.yml)
- [hack/tools/go.mod](hack/tools/go.mod)
- [hack/tools/go.sum](hack/tools/go.sum)
- [hack/tools/tools.go](hack/tools/tools.go)
- [pkg/cluster/internal/create/actions/installcni/cni.go](pkg/cluster/internal/create/actions/installcni/cni.go)
- [site/content/docs/contributing/1.0-roadmap.md](site/content/docs/contributing/1.0-roadmap.md)
- [site/content/docs/contributing/getting-started.md](site/content/docs/contributing/getting-started.md)
- [site/content/docs/contributing/project-scope.md](site/content/docs/contributing/project-scope.md)
- [site/content/docs/user/auditing.md](site/content/docs/user/auditing.md)

</details>



## Overview

This document provides information for developers who want to contribute to KIND (Kubernetes IN Docker). It covers setting up a development environment, running tests locally, and understanding the CI/CD workflows used to maintain the project's quality.

KIND is a [CNCF](https://www.cncf.io/) project and follows the standard [Kubernetes contributor guidelines][site/content/docs/contributing/getting-started.md:19-19](). Before contributing, you must sign the [CNCF CLA][site/content/docs/contributing/getting-started.md:30-31]().

## Development Environment Setup

KIND is written in [Go][site/content/docs/contributing/getting-started.md:75-75](). While the Makefiles automatically handle Go versions, it is recommended to install the version specified in the [`.go-version`][site/content/docs/contributing/getting-started.md:79-79]() file.

To set up a development environment:

1.  **Install Git and Docker**: Required for source control and cluster creation [site/content/docs/contributing/getting-started.md:48-60]().
2.  **Clone the repository**:
    ```bash
    git clone https://github.com/kubernetes-sigs/kind
    cd kind
    ```
3.  **Build KIND**:
    ```bash
    make build
    ```

Sources: [site/content/docs/contributing/getting-started.md:44-84](), [OWNERS:1-10]()

## Development Workflow

The typical development cycle involves local development, unit testing, and then running end-to-end (E2E) tests.

```mermaid
flowchart TD
    subgraph "LocalDevelopment"["Local Development"]
        Clone["Clone Repository"]
        Dev["Develop Features / Fix Bugs"]
        UnitTest["Run Unit Tests (go test)"]
        LocalBuild["Build kind Binary (make build)"]
    end

    subgraph "TestingValidation"["Testing & Validation"]
        E2E["Run e2e.sh"]
        K8sE2E["Run e2e-k8s.sh (Conformance)"]
    end

    subgraph "CI_CD"["CI/CD Workflows"]
        PR["Submit Pull Request"]
        GHA["GitHub Actions"]
        DockerWF["Docker Workflow"]
        PodmanWF["Podman Workflow"]
        VMWF["VM Workflow (Rootless)"]
    end

    Clone --> Dev
    Dev --> UnitTest
    UnitTest --> LocalBuild
    LocalBuild --> E2E
    E2E --> K8sE2E
    K8E2E --> PR
    PR --> GHA
    GHA --> DockerWF & PodmanWF & VMWF
```

Sources: [site/content/docs/contributing/getting-started.md:123-132](), [site/content/docs/contributing/project-scope.md:29-33]()

## Child Pages

For detailed information on specific areas of development and testing, refer to the following child pages:

### [CI/CD Workflows](#6.1)
Details the continuous integration and delivery workflows. KIND uses GitHub Actions to test across various runtimes (Docker, Podman, Nerdctl) and environments (IPv4, IPv6, Rootless).
*   **Key Files**: `.github/workflows/docker.yaml`, `.github/workflows/podman.yml`, `.github/workflows/vm.yaml`.

### [End-to-End Testing](#6.2)
Explains how KIND is used for Kubernetes E2E testing. This includes the `e2e-k8s.sh` script which automates building node images, creating clusters, and running Ginkgo-based conformance tests.
*   **Key Files**: `hack/ci/e2e-k8s.sh`, `hack/ci/e2e.sh`.

### [Release Process](#6.3)
Documents how KIND releases are created. This covers versioning, cross-compilation for different architectures (AMD64, ARM64), and the automated publishing of node images.
*   **Key Goals**: Automated publishing of release-based node images [site/content/docs/contributing/1.0-roadmap.md:47-47]().

## Project Priorities and Roadmap

The project's development is guided by specific priorities:
1.  **P-1**: Bootstrapping KIND (tooling, documentation, conformance) [site/content/docs/contributing/project-scope.md:19-34]().
2.  **P0**: Support testing Kubernetes (kubeadm, node skew, CI jobs) [site/content/docs/contributing/project-scope.md:36-54]().
3.  **P1**: Support testing Kubernetes applications (improving "kind as a library") [site/content/docs/contributing/project-scope.md:57-77]().

For the full list of goals, see the [1.0 Roadmap][site/content/docs/contributing/1.0-roadmap.md:15-50]().

## System Entity Mapping

This diagram bridges the conceptual testing stages to the specific scripts and tools used in the codebase.

```mermaid
flowchart LR
    subgraph "ToolSpace"["Tool Space"]
        KIND_CLI["kind CLI"]
        GINKGO["Ginkgo"]
        KUBEADM["kubeadm"]
        SHELLCHECK["shellcheck"]
        GOLANGCI_LINT["golangci-lint"]
        GOTESTSUM["gotestsum"]
        DEEPCOPY_GEN["deepcopy-gen"]
    end

    subgraph "ScriptSpace"["Script Space (hack/ci/, hack/make-rules/)"]
        E2E_SH["hack/ci/e2e.sh"]
        E2E_K8S_SH["hack/ci/e2e-k8s.sh"]
        BUILD_ALL_SH["hack/ci/build-all.sh"]
        SHELLCHECK_SH["hack/make-rules/verify/shellcheck.sh"]
        LINT_SH["hack/make-rules/verify/lint.sh"]
        GENERATED_SH["hack/make-rules/update/generated.sh"]
        DEPS_SH["hack/make-rules/update/deps.sh"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        NODE_IMG["Node Image"]
        CONF_TEST["Conformance Tests"]
        ARTIFACTS["_artifacts/"]
        GO_MOD["go.mod"]
        GO_SUM["go.sum"]
        TOOLS_GO["hack/tools/tools.go"]
        ZZ_GENERATED_DEEPCOPY_GO["zz_generated.deepcopy.go"]
        KINDNETD_CNI_GO["pkg/cluster/internal/create/actions/installcni/cni.go"]
    end

    E2E_SH -- "calls" --> E2E_K8S_SH
    E2E_K8S_SH -- "triggers" --> BUILD_ALL_SH
    BUILD_ALL_SH -- "uses" --> KIND_CLI
    KIND_CLI -- "builds" --> NODE_IMG
    E2E_K8S_SH -- "executes" --> GINKGO
    GINKGO -- "runs" --> CONF_TEST
    E2E_K8S_SH -- "collects to" --> ARTIFACTS

    SHELLCHECK_SH -- "uses" --> SHELLCHECK
    LINT_SH -- "uses" --> GOLANGCI_LINT
    GENERATED_SH -- "uses" --> DEEPCOPY_GEN
    DEPS_SH -- "manages" --> GO_MOD
    DEPS_SH -- "manages" --> GO_SUM
    TOOLS_GO -- "defines" --> GOLANGCI_LINT
    TOOLS_GO -- "defines" --> DEEPCOPY_GEN
    TOOLS_GO -- "defines" --> GOTESTSUM
    GENERATED_SH -- "generates" --> ZZ_GENERATED_DEEPCOPY_GO
    KINDNETD_CNI_GO -- "references" --> ZZ_GENERATED_DEEPCOPY_GO
```

Sources: [hack/ci/e2e-k8s.sh:72-85](), [hack/ci/e2e.sh:1-20](), [site/content/docs/contributing/project-scope.md:48-53](), [hack/make-rules/verify/shellcheck.sh:1-86](), [hack/make-rules/verify/lint.sh:1-100](), [hack/make-rules/update/generated.sh:1-41](), [hack/make-rules/update/deps.sh:1-100](), [hack/tools/tools.go:1-33](), [go.mod:1-37](), [go.sum:1-44](), [pkg/cluster/internal/create/actions/installcni/cni.go:1-134]()

## Contributing Documentation

Documentation is managed via Hugo and is located in the `site/` directory [site/content/docs/contributing/getting-started.md:130-132](). Contributors are encouraged to improve documentation as part of the "Beta" and "GA" requirements [site/content/docs/contributing/1.0-roadmap.md:19-22]().

Sources: [site/content/docs/contributing/getting-started.md:160-161](), [site/content/docs/contributing/1.0-roadmap.md:19-20]()

---

