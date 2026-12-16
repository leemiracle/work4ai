<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides a high-level guide for contributors working on the OpenSpec codebase. It covers environment setup, the build and test systems, CI/CD pipelines, security audits, release mechanics, and documentation site maintenance. 

As a parent page, this guide outlines the core development lifecycle and links to detailed child pages for each sub-topic. For technical specifications, command structures, and core engine architecture, consult the child pages linked below.

---

## Development Environment

OpenSpec development relies on modern Node.js environments managed via `pnpm`, with optional devcontainers [.devcontainer/devcontainer.json:1-68]() and Nix development shells for fully reproducible builds.

### Requirements & Setup
- **Node.js**: Version `>= 22.12.0` is required [CONTRIBUTING.md:38] [.devcontainer/README.md:7]().
- **pnpm**: Fast, disk space efficient package manager [.devcontainer/README.md:8] specified for dependency installation and script execution.
- **Dev Container / Nix**: Configuration files support isolated development via Docker containerization [.devcontainer/devcontainer.json:1-68]() or Nix flakes.

To quickly initialize a local development copy:
```bash
git clone https://github.com/Fission-AI/OpenSpec.git
cd OpenSpec
pnpm install
pnpm run build
```

For a comprehensive guide covering IDE recommendations, devcontainers, and Nix setup, see [Development Environment](#10.1).

Sources: [CONTRIBUTING.md:36-47](), [.devcontainer/README.md:1-80](), [.devcontainer/devcontainer.json:1-68]()

---

## Build System

The build system compiles TypeScript source files into distributable JavaScript modules, generates CLI binaries, and bundles AI tool integration skills.

### Diagram: Build Pipeline Architecture (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Source["TypeScript Source Files"]
        NL_Compiler["Build Orchestrator"]
        NL_Guard["Version Compliance Guard"]
        NL_Output["Distribution Bundle"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Src["src/**/*.ts"]
        CE_Build["build.js"]
        CE_Pkg["package.json"]
        CE_GuardScript["scripts/pack-version-check.mjs"]
        CE_Dist["dist/index.js"]
        CE_Bin["bin/openspec.js"]
    end

    NL_Source --> CE_Src
    NL_Compiler --> CE_Build
    CE_Src --> CE_Build
    CE_Pkg -- "version metadata" --> CE_Bin
    CE_Build --> CE_Dist
    CE_Build --> CE_Bin
    NL_Guard --> CE_GuardScript
    CE_Dist --> CE_GuardScript
```
Sources: [CONTRIBUTING.md:36-47](), [.devcontainer/README.md:43-62]()

The build is driven by package scripts for production packaging, incremental compilation via `tsc --watch`, and version integrity checks [CONTRIBUTING.md:36-47]() [.devcontainer/README.md:43-62]().

For detailed script breakdowns and maintenance utilities, see [Build System](#10.2).

Sources: [CONTRIBUTING.md:36-47](), [.devcontainer/README.md:43-62]()

---

## Testing

Testing ensures correctness across core parsing logic, command-line interfaces, and workflow validation rules. OpenSpec uses Vitest as its primary test runner.

### Test Suite Structure
- **Unit Tests**: Validate isolated modules, parsers, and validation rules [CONTRIBUTING.md:43-45]().
- **Integration & E2E Tests**: Verify command flows, template parity hashes, and documentation claims [.github/workflows/ci.yml:183-197]().
- **Coverage**: Captured using test coverage engines to track test completeness across modules [.github/workflows/ci.yml:144-150]().

Run the test suite locally with:
```bash
pnpm test          # Run tests once
pnpm test:watch    # Run in watch mode
pnpm run build     # Compile code before running tests
```

For complete details on test layouts, helper utilities, and coverage thresholds, see [Testing](#10.3).

Sources: [CONTRIBUTING.md:36-47](), [.github/workflows/ci.yml:139-197]()

---

## CI Pipeline

Automated workflows ensure code quality, type correctness, security compliance, and package buildability across multiple operating systems.

### Diagram: CI & Release Pipeline Architecture (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_CI["Continuous Integration Matrix"]
        NL_Sec["Dependency & Security Audit"]
        NL_Rel["Release & Version Management"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_CI_Workflow[".github/workflows/ci.yml"]
        CE_Sec_Workflow[".github/workflows/security.yml"]
        CE_Rel_Workflow[".github/workflows/release-prepare.yml"]
        CE_Changeset[".changeset/"]
    end

    NL_CI --> CE_CI_Workflow
    NL_Sec --> CE_Sec_Workflow
    NL_Rel --> CE_Rel_Workflow
    NL_Rel --> CE_Changeset
```
Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170]()

### Key Workflows
- **`ci.yml`**: Runs multi-OS test matrices (`ubuntu-latest`, `macos-latest`, `windows-latest`) across supported Node versions, checks types with `tsc --noEmit`, and lints code [.github/workflows/ci.yml:71-143]().
- **`security.yml`**: Executes `pnpm audit` and dependency reviews weekly and on pull requests [.github/workflows/security.yml:1-120]().
- **`release-prepare.yml`**: Automates Changesets-based version bumping, version PR generation, and npm OIDC publishing [.github/workflows/release-prepare.yml:1-170]().
- **Dependabot**: Manages automated dependency updates with scheduled cooldowns and grouping [.github/dependabot.yml:1-102]().

For detailed workflow configurations and debugging guidance, see [CI Pipeline](#10.4).

Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170](), [.github/dependabot.yml:1-102]()

---

## Release Process

OpenSpec uses **Changesets** for automated version management, changelog generation, and package publishing.

Releases follow a structured flow from creating a changeset via `pnpm changeset`, through automated PR generation via GitHub Actions (`release-prepare.yml`), to publishing via secure npm OIDC trusted publishing [.github/workflows/release-prepare.yml:1-170]().

For the complete release checklist, versioning policies, and prerelease workflows, see [Release Process](#10.5).

Sources: [.github/workflows/release-prepare.yml:1-170](), [CONTRIBUTING.md:50-51]()

---

## Contributing Guidelines

Contributions to OpenSpec follow standard open-source conventions with strict attention to startup performance and type safety.

### Contribution Essentials
- **Issue-First Policy**: Start by discussing changes on a GitHub issue before implementation [CONTRIBUTING.md:7-18]().
- **Changesets**: Include a changeset for any user-facing code or documentation modification via `pnpm changeset` [CONTRIBUTING.md:50-51]().
- **Quality Checks**: Run `pnpm lint`, `pnpm build`, and `pnpm exec tsc --noEmit` before opening pull requests [CONTRIBUTING.md:36-47]().
- **CLI Startup Performance**: Keep the CLI startup fast by importing heavy modules lazily inside command actions rather than at top-level definitions [CONTRIBUTING.md:52-60]().

For full coding standards, commit conventions, and pull request workflows, see [Contributing Guidelines](#10.6).

Sources: [CONTRIBUTING.md:1-67]()

---

## Documentation Website

The official documentation site lives under `website/` and is built using Next.js and Fumadocs.

- Documentation content syncs dynamically from `docs/` and `docs-lab/` through an MDX processing pipeline.
- Integrates specialized routing for LLM discoverability (`llms.txt`) and high-performance search.
- Deployed via Cloudflare Workers with a custom router configuration.

For instructions on running the documentation site locally and writing agent documentation skills, see [Documentation Website](#10.7).

---

## Child Pages Overview

| Topic | Description | Link |
|---|---|---|
| **Development Environment** | Setup requirements, pnpm configuration, Nix dev shells, and IDE tooling | [Development Environment](#10.1) |
| **Build System** | Compilation scripts, output structures, and pack version checks | [Build System](#10.2) |
| **Testing** | Vitest configuration, unit/integration suites, and coverage policies | [Testing](#10.3) |
| **CI Pipeline** | GitHub Actions workflows, matrix testing, and security checks | [CI Pipeline](#10.4) |
| **Release Process** | Changesets workflow, version PRs, and npm OIDC publishing | [Release Process](#10.5) |
| **Contributing Guidelines** | Coding standards, commit conventions, and PR requirements | [Contributing Guidelines](#10.6) |
| **Documentation Website** | Fumadocs/Next.js site architecture, MDX pipeline, and deployment | [Documentation Website](#10.7) |

Sources: [CONTRIBUTING.md:1-67](), [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170]()

---

