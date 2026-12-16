<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 9 Development & Contributing · fetched 2026-11-19 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/cut_release.md](.github/ISSUE_TEMPLATE/cut_release.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/os_validation.md](.github/ISSUE_TEMPLATE/os_validation.md)
- [.github/workflows/issue-filter.yaml](.github/workflows/issue-filter.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MAINTAINERS](MAINTAINERS)
- [docs/contrib/code_conventions.md](docs/contrib/code_conventions.md)
- [docs/contrib/continuous_integration.md](docs/contrib/continuous_integration.md)
- [docs/contrib/development.md](docs/contrib/development.md)
- [docs/contrib/git_workflow.md](docs/contrib/git_workflow.md)

</details>



This page serves as the high-level guide for developers contributing to k3s, outlining the contribution guidelines, code structure, local development workflows, and architectural decision records. K3s relies on a community-driven development model governed by DCO requirements, rigorous continuous integration pipelines, and containerized build environments [CONTRIBUTING.md:1-70](), [docs/contrib/continuous_integration.md:1-50]().

As a parent page, this document provides a high-level overview of the development ecosystem. For detailed technical specifications, code conventions, and step-by-step instructions, please refer to the child sections below:
- For contribution workflows, DCO requirements, issue templates, and maintainer guidelines, see [Contributing Guidelines](#9.1).
- For repository layout, package organization, and architectural design patterns, see [Code Structure & Organization](#9.2).
- For local environment setup, build procedures, and test execution, see [Local Development Setup](#9.3).
- For design decisions (ADRs) and release documentation, see [Architecture Decision Records & Release Docs](#9.4).

Sources: [CONTRIBUTING.md:1-70](), [docs/contrib/development.md:1-76](), [docs/contrib/continuous_integration.md:1-50]()

---

## 9.1. Contributing Guidelines

Contributing code, documentation, and issues to k3s follows a structured open-source workflow. All code contributions must adhere to Go and POSIX shell coding standards defined in `docs/contrib/code_conventions.md`, respect the project branching model in `docs/contrib/git_workflow.md`, and carry a Developer Certificate of Origin (DCO) sign-off (`git commit -s`) [CONTRIBUTING.md:42-56](), [docs/contrib/code_conventions.md:1-37](), [docs/contrib/git_workflow.md:1-102](). Pull requests require review and approval from project maintainers listed in `MAINTAINERS` [MAINTAINERS:1-23](), [CONTRIBUTING.md:57-68]().

Issues and bug reports must utilize the standard templates provided under `.github/ISSUE_TEMPLATE/` (such as `bug_report.md` and `feature_request.md`) to ensure environmental reproducibility and proper categorization [CONTRIBUTING.md:17-20](), [.github/ISSUE_TEMPLATE/bug_report.md:1-37]().

For detailed documentation on DCO rules, PR lifecycle management, code conventions, and maintainer workflows, see [Contributing Guidelines](#9.1).

Sources: [CONTRIBUTING.md:1-100](), [MAINTAINERS:1-23](), [.github/ISSUE_TEMPLATE/bug_report.md:1-37](), [docs/contrib/code_conventions.md:1-37](), [docs/contrib/git_workflow.md:1-102]()

---

## 9.2. Code Structure & Organization

The k3s repository is structured to cleanly separate server control plane orchestration, agent runtime setup, embedded databases (`kine`, `etcd`), and integration controllers. Go modules leverage extensive `replace` directives in `go.mod` to pin upstream Kubernetes components (`k8s.io/*`) and specialized forks (such as `k3s-io/containerd` and `k3s-io/etcd`) [go.mod:1-76](), [docs/contrib/development.md:74-76]().

```mermaid
graph TB
    subgraph "Code Structure Space"
        CMD["cmd/<br/>server, agent, etcd-snapshot"]
        PKG["pkg/<br/>daemons, controllers, cluster, version"]
        TESTS["tests/<br/>integration, e2e, docker"]
        SCRIPTS["scripts/<br/>build, download, validate, package"]
        MANIFESTS["manifests/<br/>Embedded Kubernetes Addons"]
    end

    subgraph "Core Package Entity Space"
        DAEMONS["pkg/daemons/<br/>config, control, agent"]
        CONTROLLER["pkg/controller/<br/>manifest, helm"]
        ETCD["pkg/etcd/<br/>member management, snapshots"]
        TUNNEL["pkg/remotedialer/<br/>WebSocket tunnel system"]
    end

    CMD --> PKG
    PKG --> DAEMONS
    PKG --> CONTROLLER
    PKG --> ETCD
    PKG --> TUNNEL
    SCRIPTS --> CMD
    MANIFESTS --> CONTROLLER
```

For detailed explanations of repository directories, package hierarchies, and architectural patterns, see [Code Structure & Organization](#9.2).

Sources: [go.mod:1-76](), [docs/contrib/development.md:74-76](), [docs/contrib/code_conventions.md:28-34]()

---

## 9.3. Local Development Setup

Building and testing k3s locally can be performed directly using Go toolchains or via the containerized Dapper build environment defined in `Dockerfile.dapper` [docs/contrib/development.md:1-76](), [docs/contrib/continuous_integration.md:35-50](). Dapper ensures a reproducible GNU Linux toolchain with static linking capabilities (`musl-dev`, `libseccomp`, `sqlite-static`) across diverse host operating systems [Dockerfile.dapper:1-60](), [docs/contrib/development.md:15-48]().

```mermaid
graph LR
    subgraph "Build Execution Flow"
        DEV["Developer Workstation<br/>macOS / Linux / Windows WSL2"]
        DAPPER["Dockerfile.dapper<br/>Containerized Environment"]
        SCRIPTS["scripts/build<br/>& scripts/validate"]
        BIN["bin/k3s<br/>Static Binary Artifact"]
    end

    DEV -->|make / dapper| DAPPER
    DAPPER --> SCRIPTS
    SCRIPTS --> BIN
```

For comprehensive instructions on setting up your local environment, invoking build scripts, and executing unit/integration test suites, see [Local Development Setup](#9.3).

Sources: [Dockerfile.dapper:1-60](), [docs/contrib/development.md:1-76](), [docs/contrib/continuous_integration.md:1-50]()

---

## 9.4. Architecture Decision Records & Release Docs

Key architectural decisions—such as standalone containerd integration, dual-stack network policies, token rotation mechanisms, and etcd snapshot custom resources—are documented across design specifications and release guidelines [.github/ISSUE_TEMPLATE/os_validation.md:1-27](), [.github/ISSUE_TEMPLATE/cut_release.md:1-38](). Release automation is governed by release checklists and release captain workflows [.github/ISSUE_TEMPLATE/cut_release.md:1-38]().

For detailed surveys of architectural decision records, design rationale, and formal release processes, see [Architecture Decision Records & Release Docs](#9.4).

Sources: [.github/ISSUE_TEMPLATE/os_validation.md:1-27](), [.github/ISSUE_TEMPLATE/cut_release.md:1-38]()

---

