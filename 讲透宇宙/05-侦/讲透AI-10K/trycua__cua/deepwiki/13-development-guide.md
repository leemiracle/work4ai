<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/README.md](docs/README.md)
- [docs/component-release-workflow.md](docs/component-release-workflow.md)
- [libs/cua-driver/tests/runners/windows-sandbox/README.md](libs/cua-driver/tests/runners/windows-sandbox/README.md)
- [libs/cua-driver/tests/runners/windows-sandbox/run-tests-in-sandbox.ps1](libs/cua-driver/tests/runners/windows-sandbox/run-tests-in-sandbox.ps1)
- [libs/cua-driver/tests/runners/windows-sandbox/sandbox-runner.ps1](libs/cua-driver/tests/runners/windows-sandbox/sandbox-runner.ps1)
- [libs/cua-driver/tests/runners/windows/README.md](libs/cua-driver/tests/runners/windows/README.md)
- [libs/cua-driver/tests/runners/windows/run-all.ps1](libs/cua-driver/tests/runners/windows/run-all.ps1)
- [scripts/docs-generators/runner.test.ts](scripts/docs-generators/runner.test.ts)
- [scripts/docs-generators/runner.ts](scripts/docs-generators/runner.ts)

</details>



This page serves as the parent section for contributing to the Cua repository at `https://github.com/trycua/cua`. It provides a high-level overview of the development ecosystem, component toolchains, and contributor workflows, pointing to dedicated child pages for deep technical details.

Sources: [AGENTS.md:1-5](), [docs/README.md:1-6]()

## Overview and Component Toolchains

The Cua repository is structured as a monorepo containing multiple SDK packages, daemon runtimes, client applications, and system drivers across Rust, Python, TypeScript, Swift, and Nix. Development spans multiple toolchains coordinated by workspace managers (`uv`, `pnpm`, `cargo`, and `swift`).

```mermaid
graph TD
    subgraph "Workspace Root"
        Root["Cua Monorepo<br/>trycua/cua"]
    end

    subgraph "Languages & Runtimes"
        Rust["libs/cua, libs/cua-driver<br/>(Rust, Cargo, UniFFI)"]
        Python["libs/python/*, libs/cua<br/>(Python 3.12, uv workspace)"]
        TypeScript["libs/typescript/*, docs<br/>(TypeScript, pnpm, tsdown)"]
        Swift["libs/lume, apps/cua-spaces-macos<br/>(Swift, Xcode, Virtualization)"]
        Nix["nix/, flake.nix<br/>(NixOS, portal-libei)"]
    end

    Root --> Rust
    Root --> Python
    Root --> TypeScript
    Root --> Swift
    Root --> Nix
```

Sources: [AGENTS.md:49-67](), [docs/README.md:88-99]()

---

## 13.1 Development Environment Setup

Setting up a local development environment involves cloning the repository, configuring toolchains (`uv`, `pnpm`, `cargo`), establishing `.env.local` settings, and aligning with repository conventions outlined in `AGENTS.md` and `docs/contributing/Development.md`. Contributors also utilize RFC workflows under `docs/rfcs/`, cursor configurations under `.cursor`, and agent skills under `skills/`.

For details, see [Development Environment Setup](#13.1).

Sources: [AGENTS.md:17-42](), [docs/README.md:7-16]()

---

## 13.2 Package Development (Python and TypeScript)

Package development covers the Python packages under `libs/python/` managed via `pyproject.toml` and `uv` workspace configurations, as well as TypeScript packages under `libs/typescript/` using `pnpm` workspaces, `tsdown`, and `vitest`. This section details editable installs, dependency pinning, and inter-package version synchronization.

For details, see [Package Development (Python and TypeScript)](#13.2).

Sources: [AGENTS.md:49-67](), [docs/README.md:7-16]()

---

## 13.3 Testing and Code Quality

Code quality and testing rely on comprehensive runners including `pytest`, `vitest`, top-level integration suites under `tests/` (such as `e2e cua-sdk`, `local-runtimes`, `compat`, and `agent_loop_testing`), and Rust e2e testkits. Local validation before pushing code is driven by `bin/ci`, pre-commit hooks, ruff, black, and prettier linting gates.

For details, see [Testing and Code Quality](#13.3).

Sources: [AGENTS.md:68-99](), [docs/README.md:17-61]()

---

## 13.4 CI Pipelines

Continuous integration is enforced via strict CI gates, scoping scripts, component-specific workflows (covering `sdk`, `spaces`, `spacesd`, driver contract clients, and `jev-use`), and reusable GitHub actions. These pipelines handle attribution checks, automated status verification, and preflight checks.

For details, see [CI Pipelines](#13.4).

Sources: [AGENTS.md:68-99](), [docs/component-release-workflow.md:1-15]()

---

## 13.5 Release Process

Releases are managed using Release Please configurations and manifests across version validations, release attribution, nightly channels, and multi-platform publishing to npm, PyPI, and GitHub releases. This includes signing, notarization, Docker image publishing, and installers release manifest generation.

For details, see [Release Process](#13.5).

Sources: [docs/component-release-workflow.md:1-33](), [docs/README.md:100-104]()

---

## 13.6 Nix Packaging and NixOS Integration

Nix packaging provides reproducible builds for `cua-driver`, including the `portal-libei` feature flag, NixOS system modules, virtual machine integration tests, and dedicated Nix CI workflows.

For details, see [Nix Packaging and NixOS Integration](#13.6).

Sources: [docs/README.md:80-87]()

---

## 13.7 Documentation Site and Generators

The documentation site is built with Next.js and Fumadocs under `docs/`, featuring MDX components, a navigation structure defined in `meta.json`, and automated document generation pipelines in `scripts/docs-generators`. It also includes link and image validators, CLI spec generation, and corpus indexing for the documentation MCP server.

For details, see [Documentation Site and Generators](#13.7).

Sources: [docs/README.md:1-113](), [scripts/docs-generators/runner.ts:1-71]()

---

