<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)

</details>



## Purpose and Scope

This page serves as a high-level overview for developers who want to contribute to Jan, build the application from source, configure their local development environment, execute the test suites, and author custom extensions. 

As a parent page, this guide summarizes core development workflows and references dedicated child pages for deep technical details:
- [Building from Source](#13.1) — Step-by-step instructions for building Jan, including prerequisites (`Node.js ≥ 20.0.0`, `Yarn ≥ 4.5.3`, `Rust`), engine variants (`JAN_ENGINE_VARIANT`), cloning the repo, installing dependencies, and running make targets [README.md:103-126]().
- [Development Environment](#13.2) — Explanation of the repository structure, monorepo organization with Yarn workspaces, and key directories (`web-app/`, `core/`, `src-tauri/`, `extensions/`) [CONTRIBUTING.md:111-132]().
- [Testing](#13.3) — Overview of the testing infrastructure including Vitest unit tests, Rust cargo tests, and `insta` snapshot tests [src-tauri/CONTRIBUTING.md:47-68]().
- [Extension Development](#13.4) — Guide to creating custom extensions using the `@janhq/core` SDK, `BaseExtension` class, lifecycle hooks, and Rolldown packaging [extensions/CONTRIBUTING.md:40-75]().

Sources: [README.md:103-126](), [CONTRIBUTING.md:111-132](), [extensions/CONTRIBUTING.md:40-75]()

---

## Build System and Orchestration

Jan uses a combination of `Make` and `Yarn` workspaces to orchestrate builds across TypeScript packages and Rust native components. The build process follows a strict dependency hierarchy to ensure core SDKs and native bindings are compiled before the frontend or desktop shell starts.

### Build Orchestration to Code Entities
The diagram below bridges natural language build concepts to the exact build targets and files defined in the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MakeDev["Full Development Setup"]
        BuildCore["Core SDK Compilation"]
        BuildExt["Extension Packaging"]
    end

    subgraph "CodeEntitySpace"
        MakefileRecipes["Makefile:make dev"] --> YarnWorkspaces["package.json:yarn workspaces"]
        YarnWorkspaces --> CoreBuild["core/package.json:build"]
        YarnWorkspaces --> ExtBuild["extensions/*/package.json:build"]
        MakefileRecipes --> TauriDev["src-tauri/Cargo.toml"]
    end

    MakeDev -.-> MakefileRecipes
    BuildCore -.-> CoreBuild
    BuildExt -.-> ExtBuild
```

Sources: [Makefile:1-126](), [package.json:1-15]()

---

## Monorepo Architecture and Environment

The codebase is organized as a monorepo containing the React frontend, TypeScript core SDK, Tauri Rust backend, and various JavaScript extensions. Developers must set up their environment with Node.js, Yarn, and a Rust toolchain.

### Monorepo Mapping
The following diagram associates the high-level monorepo layout with its physical directory structure in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FrontendUI["Frontend Web UI"]
        TypeScriptSDK["Core TypeScript SDK"]
        RustBackend["Native Tauri Backend"]
        ExtensionsLayer["JavaScript Extensions"]
    end

    subgraph "CodeEntitySpace"
        WebAppDir["web-app/src/"]
        CoreDir["core/src/"]
        TauriDir["src-tauri/src/"]
        ExtensionsDir["extensions/"]
    end

    FrontendUI -.-> WebAppDir
    TypeScriptSDK -.-> CoreDir
    RustBackend -.-> TauriDir
    ExtensionsLayer -.-> ExtensionsDir
```

For complete setup instructions, environment variables, and tooling configuration, see [Development Environment](#13.2).

Sources: [CONTRIBUTING.md:111-132](), [web-app/CONTRIBUTING.md:7-14]()

---

## Testing Infrastructure

Jan employs a multi-tiered testing strategy spanning unit tests, integration tests, and UI verification. JavaScript and TypeScript packages use Vitest, while Rust components and native plugins use Cargo test harnesses alongside `insta` for snapshot testing of terminal user interfaces (TUI).

For detailed instructions on running test suites, code coverage reports, and executing end-to-end specs, see [Testing](#13.3).

Sources: [src-tauri/CONTRIBUTING.md:43-68](), [core/CONTRIBUTING.md:25-34]()

---

## Extension Architecture

Extensions allow developers to modularize features such as assistant management, chat handling, model downloads, and inference engines (e.g., LlamaCPP or MLX). Extensions extend the `Extension` base class from `@janhq/core` and register lifecycle hooks (`onLoad`, `onUnload`).

For a comprehensive guide on authoring, bundling with Rolldown, and distributing custom extensions, see [Extension Development](#13.4).

Sources: [extensions/CONTRIBUTING.md:40-75](), [core/CONTRIBUTING.md:5-12]()

---

