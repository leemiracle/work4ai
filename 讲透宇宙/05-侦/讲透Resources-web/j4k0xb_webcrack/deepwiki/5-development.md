<!-- source: DeepWiki mcp.deepwiki.com · repo j4k0xb/webcrack · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [.vscode/transform.code-snippets](.vscode/transform.code-snippets)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page provides high-level guidance for developers who want to contribute to or modify `webcrack`. It outlines the development environment setup, contribution workflows, build and deployment pipelines, and troubleshooting steps. 

As a parent page, this document provides an overview of the development process. For deep technical details, refer to the child pages:
- [Getting Started](#5.1) — Environment setup, `pnpm install`, and monorepo layout.
- [Contributing Guidelines](#5.2) — Creating transforms, writing tests, debugging configs, snippets, and performance optimizations.
- [Build and Deployment](#5.3) — Turborepo, esbuild, TypeScript compiler, GitHub Actions, and publishing.
- [Troubleshooting](#5.4) — isolated-vm issues, module resolution failures, and memory limits.

---

## Getting Started

The project is structured as a pnpm workspace monorepo [CONTRIBUTING.md:5-7](). Developers clone the repository, install workspace dependencies using `pnpm install` [CONTRIBUTING.md:11](), and verify their setup by launching the local development environment (`pnpm dev`) [CONTRIBUTING.md:12](). 

The repository layout comprises the core library ([packages/webcrack]()), the interactive web playground ([apps/playground]()), and documentation ([apps/docs]()).

```mermaid
graph TB
    subgraph "WorkspacePackages"
        WEBCRACK["packages/webcrack"]
        PLAYGROUND["apps/playground"]
        DOCS["apps/docs"]
    end
    
    subgraph "ConfigurationAndTools"
        PNPM["pnpm-workspace.yaml"]
        TURBO["turbo.json"]
    end
    
    TURBO -->|orchestrates| WEBCRACK
    TURBO -->|orchestrates| PLAYGROUND
    TURBO -->|orchestrates| DOCS
    PNPM -->|manages| WEBCRACK
    PNPM -->|manages| PLAYGROUND
    PNPM -->|manages| DOCS
    PLAYGROUND -->|dependsOn| WEBCRACK
```
*Diagram 1: Monorepo Package Structure Overview*

For complete environment setup instructions and workspace details, see [Getting Started](#5.1).

Sources: [CONTRIBUTING.md:5-13](), [pnpm-workspace.yaml:1-8]()

---

## Contributing Guidelines

Contributing to `webcrack` involves creating or modifying AST transforms, writing robust tests with Vitest, and ensuring code quality via linters and formatters [CONTRIBUTING.md:14-43](). Developers can use VSCode debugging configurations ([.vscode/launch.json:1-35]()) and code snippets ([.vscode/transform.code-snippets:1-64]()) to accelerate transform development.

```mermaid
graph LR
    subgraph "DevelopmentWorkflow"
        BRANCH["git checkout -b some-feature"]
        EDIT["Edit AST Transforms"]
        TEST["pnpm test"]
        LINT["pnpm lint:fix format typecheck"]
    end
    
    BRANCH --> EDIT
    EDIT --> TEST
    TEST --> LINT
```
*Diagram 2: Contribution Workflow Sequence*

For detailed guidance on authoring transforms, performance tips (such as `renameFast` and visitor merging), and test snapshot workflows, see [Contributing Guidelines](#5.2).

Sources: [CONTRIBUTING.md:14-105](), [.vscode/launch.json:1-35](), [.vscode/transform.code-snippets:1-64]()

---

## Build and Deployment

The build system relies on Turborepo and `esbuild`/`tsc` to orchestrate builds across packages. Continuous Integration workflows (GitHub Actions) automate linting, typechecking, testing, and deployment of the web playground to Netlify alongside npm publishing.

For details on the build pipeline, CI/CD setup, and release procedures, see [Build and Deployment](#5.3).

Sources: [.github/workflows/ci.yml:1-57](), [packages/webcrack/esbuild.config.js:1-74]()

---

## Troubleshooting

Common development hurdles include native dependency compilation issues with `isolated-vm`, pnpm module resolution discrepancies in monorepo sub-packages, and Node.js heap exhaustion during large AST traversals.

For solutions to these common issues, see [Troubleshooting](#5.4).

Sources: [CONTRIBUTING.md:1-113]()

---

