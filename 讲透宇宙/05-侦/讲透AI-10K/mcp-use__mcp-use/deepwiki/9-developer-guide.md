<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 9 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/typescript-release.yml](.github/workflows/typescript-release.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [libraries/typescript/.changeset/README.md](libraries/typescript/.changeset/README.md)
- [libraries/typescript/package.json](libraries/typescript/package.json)
- [libraries/typescript/scripts/release-artifact.mjs](libraries/typescript/scripts/release-artifact.mjs)
- [libraries/typescript/scripts/release-channel.mjs](libraries/typescript/scripts/release-channel.mjs)
- [libraries/typescript/scripts/release-channel.test.mjs](libraries/typescript/scripts/release-channel.test.mjs)

</details>





This guide is for contributors and maintainers working on the mcp-use codebase itself. It covers repository structure, development workflows, testing practices, CI/CD automation, and release management. For information about using mcp-use in your applications, see the Python SDK ([Python SDK](#3)) and TypeScript SDK ([TypeScript SDK](#4)) sections. For specific tools like the Inspector or CLI, see Development Tools ([Development Tools](#5)).

## Purpose and Scope

This document provides an overview of the development infrastructure for the mcp-use monorepo. It explains:

- Repository organization and workspace configuration.
- Local development setup and tooling for both Python and TypeScript.
- Build, test, and lint workflows.
- Automated release processes for TypeScript packages via changesets.
- Contribution guidelines and code standards.

Detailed information for each topic is covered in the following subsections:
- [Monorepo Structure](#9.1) — Explain the repository organization, workspace setup, and package interdependencies.
- [Contributing](#9.2) — Guidelines for contributing to mcp-use, including code style, testing, and changesets.
- [Testing Strategy](#9.3) — Document the comprehensive testing approach: unit tests, integration tests, transport tests, primitive tests.
- [CI/CD Pipeline](#9.4) — Explain the GitHub Actions workflows for continuous integration, path-based test execution, and fork PR handling.
- [Release Process](#9.5) — Document the TypeScript release workflow: changesets, canary releases, stable releases, and version transitions.
- [Documentation Site](#9.6) — Explain the docs/ Mintlify site structure, versioned v2 docs, auto-generated Python API reference (generate_docs.py), and link checking.

---

## Monorepo Architecture

The mcp-use repository is organized as a dual-language monorepo with independent Python and TypeScript workspaces.

### Repository Structure

```mermaid
graph TB
    Root["mcp-use (root)"]
    
    subgraph "libraries/python/"
        PyPkg["Python Package<br/>pyproject.toml"]
        PySrc["mcp_use/"]
        PyTests["tests/"]
    end
    
    subgraph "libraries/typescript/"
        TSRoot["TypeScript Monorepo<br/>pnpm-workspace.yaml"]
        TSPkgJson["package.json<br/>workspaces: ['packages/*']"]
        
        subgraph "packages/"
            MCPUse["mcp-use<br/>Core Framework"]
            Client["@mcp-use/client<br/>MCP Client"]
            Agent["@mcp-use/agent<br/>MCP Agent"]
            Inspector["@mcp-use/inspector<br/>Debug UI"]
            CreateApp["create-mcp-use-app<br/>Scaffolding"]
        end
    end
    
    subgraph ".github/workflows/"
        TSRelease["typescript-release.yml"]
        CI["ci.yml"]
    end
    
    Root --> PyPkg
    Root --> TSRoot
    Root --> TSRelease
    Root --> CI
    
    TSRoot --> TSPkgJson
    TSPkgJson --> MCPUse
    TSPkgJson --> Client
    TSPkgJson --> Agent
    TSPkgJson --> Inspector
    TSPkgJson --> CreateApp
```

**Sources:** [CONTRIBUTING.md:34-45](), [libraries/typescript/package.json:16-18]()

### TypeScript Workspace Configuration

The TypeScript side uses `pnpm` workspaces for managing multiple packages. For details, see [Monorepo Structure](#9.1).

| Configuration | Details |
|---------------|---------|
| **Package Manager** | `pnpm@11.13.1` ([libraries/typescript/package.json:77]()) |
| **Node Version** | `22+` (24 recommended in CI) ([.github/workflows/typescript-release.yml:45]()) |
| **Scripts** | `build`, `test`, `lint`, `changeset`, `release` ([libraries/typescript/package.json:19-42]()) |
| **Release Tool** | `@changesets/cli` ([libraries/typescript/package.json:53]()) |

**Sources:** [libraries/typescript/package.json:1-81](), [.github/workflows/typescript-release.yml:30-55]()

---

## Development Workflow

### Local Development Commands

The following diagram bridges natural language development tasks to the specific code entities and tools used in the monorepo:

```mermaid
graph LR
    subgraph "Natural Language Tasks"
        TaskSetupPy["'Python Setup'"]
        TaskSetupTS["'TypeScript Setup'"]
        TaskLintPy["'Python Lint & Format'"]
        TaskLintTS["'TypeScript Lint & Format'"]
        TaskTestPy["'Run Python Tests'"]
        TaskTestTS["'Run TypeScript Tests'"]
        TaskBuildTS["'Build TypeScript Packages'"]
        TaskChangesetTS["'Create Changeset'"]
    end

    subgraph "Code Entities & Tools"
        PyUV["uv venv"]
        PyInstall["uv pip install -e \".[dev]\""]
        PyRuff["ruff check ."]
        PyPytest["pytest tests/unit"]
        TSInstall["pnpm install"]
        TSLint["pnpm lint"]
        TSFormat["pnpm format"]
        TSTest["pnpm run -r test"]
        TSBuild["pnpm build"]
        TSChangeset["pnpm changeset"]
    end

    TaskSetupPy --> PyUV
    TaskSetupPy --> PyInstall
    TaskSetupTS --> TSInstall
    TaskLintPy --> PyRuff
    TaskLintTS --> TSLint
    TaskLintTS --> TSFormat
    TaskTestPy --> PyPytest
    TaskTestTS --> TSTest
    TaskBuildTS --> TSBuild
    TaskChangesetTS --> TSChangeset
```

**Sources:** [CONTRIBUTING.md:58-90](), [CONTRIBUTING.md:212-254](), [libraries/typescript/package.json:19-42]()

### Common Development Tasks

| Task | TypeScript Command (in `libraries/typescript`) | Python Command (in `libraries/python`) |
|------|-------------------|----------------|
| **Setup** | `pnpm install` | `uv venv` && `uv pip install -e ".[dev]"` |
| **Build** | `pnpm build` | N/A (Source-based) |
| **Run tests** | `pnpm test` | `pytest tests/unit` |
| **Lint** | `pnpm lint` | `ruff check .` |
| **Format** | `pnpm format` | `ruff format .` |
| **Versioning** | `pnpm changeset` | Manual version bump in `pyproject.toml` |

For details, see [Contributing](#9.2).

**Sources:** [CONTRIBUTING.md:51-176](), [libraries/typescript/package.json:19-42]()

---

## Release Management Overview

The TypeScript packages use an automated release strategy based on Changesets and GitHub Actions. For details, see [Release Process](#9.5).

### Release Workflow

1.  **Changeset Creation**: Developers run `pnpm changeset` to describe changes and specify semver impact ([libraries/typescript/package.json:37]()).
2.  **Canary Releases**: Pushes to the `canary` branch trigger the `TypeScript Release` workflow, entering prerelease mode via `pnpm changeset pre enter canary` ([.github/workflows/typescript-release.yml:69-75]()).
3.  **Stable Releases**: Pushes to `main` trigger the production release, which publishes to npm and creates GitHub releases ([.github/workflows/typescript-release.yml:1-7]()).

### Versioning Patterns

- **Canary**: Uses `pnpm release-channel snapshot --channel canary` to plan the prerelease version ([.github/workflows/typescript-release.yml:131-134]()).
- **Stable**: Standard semver transition via `changeset publish` ([libraries/typescript/package.json:42]()).
- **Trusted Publishing**: Uses npm OIDC for publishing without secret tokens ([.github/workflows/typescript-release.yml:50-52](), [.github/workflows/typescript-release.yml:136-145]()).

**Sources:** [.github/workflows/typescript-release.yml:1-192](), [libraries/typescript/package.json:37-43](), [libraries/typescript/scripts/release-channel.mjs:193-218]()

---

## Testing Infrastructure

Tests are mandatory for all new functionality. The monorepo uses path-based filtering in CI to optimize execution. For details, see [Testing Strategy](#9.3).

### Test Categories

| Type | Python (`pytest`) | TypeScript (`pnpm test`) |
|------|-------------------|----------------------|
| **Unit** | `tests/unit/` ([CONTRIBUTING.md:133]()) | Root script `pnpm run -r test` ([libraries/typescript/package.json:25]()) |
| **Integration** | `tests/integration/` ([CONTRIBUTING.md:134]()) | Package-specific integration suites (e.g., `packages/server/tests/usage.test.ts`) |
| **Transport** | `tests/integration/client/transports/` ([CONTRIBUTING.md:135]()) | `typescript/tunnel` integration tests ([.github/workflows/ci.yml:36]()) |
| **Scaffolding** | N/A | `create-app-tests` in CI ([.github/workflows/ci.yml:41-45]()) |

**Sources:** [CONTRIBUTING.md:114-151](), [.github/workflows/ci.yml:123-200](), [libraries/typescript/package.json:25]()

---

## Contributing Guidelines

### Core Standards

- **Code Quality**: 
    - **Python**: Uses `Ruff` for linting and formatting ([CONTRIBUTING.md:74-90]()).
    - **TypeScript**: Uses `ESLint` and `Prettier` ([CONTRIBUTING.md:238-254]()).
- **Documentation**: Write docstrings using Google-style format for Python ([CONTRIBUTING.md:158-175]()).
- **Changesets**: Required for all TypeScript changes that affect package versions ([libraries/typescript/.changeset/README.md:14]()).

### Pre-commit Enforcement
- **Python**: `pre-commit` hooks run Ruff and type checking ([CONTRIBUTING.md:92-107]()).
- **TypeScript**: `Husky` integration for linting and formatting ([libraries/typescript/package.json:67](), [libraries/typescript/package.json:36]()).

For details, see [Contributing](#9.2).

**Sources:** [CONTRIBUTING.md:5-260](), [libraries/typescript/package.json:51-73](), [libraries/typescript/.changeset/README.md:1-66]()

---

## Child Pages

For deep dives into specific areas of the mcp-use development environment, refer to:

- **[Monorepo Structure](#9.1)**: Deep dive into package interdependencies and `pnpm` workspace setup.
- **[Contributing](#9.2)**: Detailed setup instructions, coding standards, and PR requirements.
- **[Testing Strategy](#9.3)**: Comprehensive guide to writing unit and integration tests for MCP components.
- **[CI/CD Pipeline](#9.4)**: Explanation of GitHub Actions, path-based execution, and OIDC publishing.
- **[Release Process](#9.5)**: Step-by-step guide to the Changeset workflow and version transitions.
- **[Documentation Site](#9.6)**: Details on the documentation generation and deployment process.

---

