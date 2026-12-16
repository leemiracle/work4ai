<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 9 Continuous Integration · fetched 2026-11-19 -->

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/build-zephyr.sh](.github/scripts/build-zephyr.sh)
- [.mergify.yml](.mergify.yml)
- [dockerfiles/Dockerfile](dockerfiles/Dockerfile)
- [dockerfiles/README.md](dockerfiles/README.md)
- [scripts/check-tracegen.sh](scripts/check-tracegen.sh)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)

</details>



The Continuous Integration (CI) and deployment infrastructure for Chipyard automates code verification, dependency management, artifact caching, container image generation, and release workflows. This parent page provides a high-level overview of the CI/CD pipeline components. 

For detailed technical documentation, refer to the following child pages:
- [Workflows & CI Scripts](#9.1) — Details of `.github/workflows` jobs, caching, conda env setup, and helper scripts used in CI.
- [Contributing & Release Process](#9.2) — Branching policy, submodule bumping, changelog, licensing, and git hooks.

Sources: [dockerfiles/Dockerfile:1-17](), [.github/workflows/chipyard-run-tests.yml:1-12]()

---

## CI Architecture Overview

The Chipyard CI pipeline coordinates automated checks across pull requests, weekly scheduled full-flow runs, and release branches. It combines GitHub Actions workflows with containerized environments, automated dependency updaters, and merge automation to guarantee framework stability across hardware generators and software toolchains.

```mermaid
flowchart TD
    subgraph "CI Automation Architecture"
        PR[Pull Request] --> GHA["GitHub Actions Workflows (.github/workflows/)"]
        Submodules[".gitmodules / Submodules"] --> Dependabot[".github/dependabot.yml"]
        MergedPR[Merged PR with 'Please Backport'] --> Mergify[".mergify.yml"]
        
        GHA --> Tests["Run Tests & Build RTL"]
        GHA --> Docker["dockerfiles/Dockerfile"]
        Dependabot -->|Weekly Bumps| SubmodulePR["Submodule Bumps"]
        Mergify -->|Automated Backport| ReleaseBranch["Release Branches (e.g. 1.6.x)"]
    end
```

Sources: [.github/workflows/chipyard-run-tests.yml:1-12](), [.github/dependabot.yml:1-32](), [.mergify.yml:1-24]()

---

## Docker Images & Containerization

To ensure reproducible builds across GitHub Actions runners and local developer setups, Chipyard provides container build specifications in `dockerfiles/Dockerfile` and documentation in `dockerfiles/README.md`. 

The build pipeline relies on a multi-stage architecture (`base` and `base-with-tools`) that installs host dependencies, bootstraps Miniforge conda environments, compiles RISC-V toolchains via `build-setup.sh`, and invokes `scripts/entrypoint.sh` to configure environment variables on container startup.

```mermaid
flowchart LR
    subgraph "Docker Build Stages"
        Base["ubuntu:24.04 (Dockerfile:7)"] -->|"Apt Dependencies & Conda"| BaseStage["base Stage (Dockerfile:7)"]
        BaseStage -->|"build-setup.sh riscv-tools"| ToolsStage["base-with-tools Stage (Dockerfile:89)"]
        ToolsStage -->|"entrypoint.sh"| Entry["Container Runtime (dockerfiles/Dockerfile:152)"]
    end
```

Sources: [dockerfiles/Dockerfile:1-156](), [dockerfiles/README.md:1-24](), [scripts/entrypoint.sh:1-8]()

---

## Dependency Management & Automation

Chipyard utilizes automated bots to manage external dependencies and backports:

* **Dependabot (`.github/dependabot.yml`)**: Configured to run weekly package-ecosystem updates for Git submodules (such as `sims/firesim`, `software/firemarshal`, `toolchains/riscv-tools/riscv-isa-sim`, and others) and GitHub Actions dependencies [.github/dependabot.yml:1-32]().
* **Mergify (`.mergify.yml`)**: Automatically backports merged PRs from `main` to the latest minor release branch (e.g., `1.6.x`) when labeled with `"Please Backport"` [.mergify.yml:1-24]().

Sources: [.github/dependabot.yml:1-32](), [.mergify.yml:1-24]()

---

## Issue & Pull Request Templates

Issue and PR management are standardized through templates located under `.github/ISSUE_TEMPLATE/` and `.github/PULL_REQUEST_TEMPLATE.md`. 

The pull request template enforces strict contributor checklists, impact classification (RTL, software, build system), and specific changelog labels (`changelog:added`, `changelog:changed`, `changelog:fixed`, `changelog:removed`, `changelog:omit`) [.github/PULL_REQUEST_TEMPLATE.md:1-40](). It also provides CI control flags such as `ci:fpga-deploy`, `ci:local-fpga-buildbitstream-deploy`, and `ci:disable` to customize workflow behavior per PR [.github/PULL_REQUEST_TEMPLATE.md:47-53]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-53](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-27]()

---

## Child Pages

For detailed information on specific CI/CD topics, see the following sub-pages:
- [Workflows & CI Scripts](#9.1) — Details of `.github/workflows` jobs, caching, conda env setup, and helper scripts used in CI.
- [Contributing & Release Process](#9.2) — Branching policy, submodule bumping, changelog, licensing, and git hooks.

---

