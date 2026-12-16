<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-create-pr/SKILL.md](.agents/skills/gh-create-pr/SKILL.md)
- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/0_bug_report.yml](.github/ISSUE_TEMPLATE/0_bug_report.yml)
- [.github/ISSUE_TEMPLATE/1_feature_request.yml](.github/ISSUE_TEMPLATE/1_feature_request.yml)
- [.github/ISSUE_TEMPLATE/2_question.yml](.github/ISSUE_TEMPLATE/2_question.yml)
- [.github/ISSUE_TEMPLATE/3_others.yml](.github/ISSUE_TEMPLATE/3_others.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/issue-management.yml](.github/workflows/issue-management.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/core/application/README.md](src/main/core/application/README.md)
- [src/main/core/lifecycle/README.md](src/main/core/lifecycle/README.md)

</details>



This document provides a high-level overview for developers contributing to or extending Cherry Studio. It serves as a practical map linking to detailed child guides covering key development topics. The goal is to orient new and experienced contributors on how to work efficiently with the codebase, understand core patterns, and follow project conventions.

The Development Guide complements other technical documentation areas like [Application Architecture](#3), [Core Features](#4), and [AI Model Integration](#5) by focusing on practical developer workflows, environment setup, extension points, and quality assurance.

---

## Development Environment & Setup

Cherry Studio is built on Node.js and uses the `pnpm` package manager with a locked dependency tree for consistency. The build and development pipeline leverages `electron-vite` to compile the multi-process Electron app efficiently, managing separate bundles for main process, preload scripts, and renderer windows [package.json:11-21](). 

Development setup includes configuring the linting tools (eslint, oxlint), enabling hot reload, and preparing debugging workflows. Editor configuration files are provided for VSCode and Zed to streamline developer productivity.

For complete instructions on setting up your development environment, running the development server, debugging, and linting, see the dedicated child page: **[Development Setup](#11.1)**.

### Build and Development Architecture

This diagram illustrates how natural language concepts in the development workflow correspond to code artifacts in the repo:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "DevWorkflow"["Development Workflow"]
        "ProdBuild"["Production Packaging"]
    end

    subgraph "CodeEntitySpace"
        "ViteConfig"["electron.vite.config.ts"]
        "MainBundle"["src/main/main.ts"]
        "PreloadBundle"["src/preload/preload.ts"]
        "RendererBundle"["src/renderer/windows/main/index.html"]
        
        "AliasMain"["alias: @main"]
        "AliasShared"["alias: @shared"]
        "AliasApp"["alias: @application"]
        "AliasLogger"["alias: @logger"]
    end

    "DevWorkflow" --> "ViteConfig"
    "ProdBuild" --> "ViteConfig"
    "ViteConfig" --> "MainBundle"
    "ViteConfig" --> "PreloadBundle"
    "ViteConfig" --> "RendererBundle"
    
    "MainBundle" --> "AliasMain"
    "MainBundle" --> "AliasApp"
    "MainBundle" --> "AliasLogger"
    "RendererBundle" --> "AliasShared"
```

Sources: [package.json:11-21](), [CLAUDE.md:54-57](), [src/main/core/application/README.md:1-10]()

---

## Extending Providers and AI Integrations

### Adding a New Provider

Cherry Studio supports multiple LLM providers through a modular provider system. Adding a new provider involves defining the provider-registry entries, creating provider models, adding logos, configuring reasoning parameters, and wiring endpoint integration.

Detailed procedural guidance for this process is available on the child page: **[Adding a New Provider](#11.2)**.

### Creating Custom Assistants and Agents

Assistants and agents are central to Cherry Studio's conversational AI functionality. You can create and configure custom assistants and agents programmatically or via built-in provisioning and seeding mechanisms. These configurations handle settings like temperature, max tokens, tool permissions, and knowledge base integration.

For a complete developer guide to managing assistants and agents, see **[Creating Custom Assistants and Agents](#11.3)**.

### Extending MCP Integration

MCP (Model Context Protocol) is an extensible protocol enabling integration with external servers and custom tools. Developers can create new MCP servers, implement different transport layers, register custom tools, and troubleshoot MCP connections.

Refer to the guide **[Extending MCP Integration](#11.4)** for details.

Sources: [README.md:59-64,78-79](), [CLAUDE.md:1-73]()

---

## Data Management, Schemas, and Migrations

Cherry Studio manages persistence through a combination of non-SQLite stores (`PreferenceService`, `CacheService`, `BootConfigService`) and SQLite databases handled with Drizzle ORM via `DbService`. The data API framework exposes business data operations with patterns for handlers, middleware, and IPC adapters.

This architecture supports schema versioning and migration via a dedicated MigrationEngine to ensure smooth upgrades.

### Data Persistence Architecture

```mermaid
graph LR
    subgraph "LogicSpace"
        "StateService"["UI State (Cache/Preference Stores)"]
        "DataApi"["DataApi Framework (Business Data)"]
        "MigrationEngine"["MigrationEngine (v2 Migration System)"]
    end

    subgraph "CodeEntitySpace"
        "DbService"["src/main/data/DbService.ts"]
        "Drizzle"["migrations/sqlite-drizzle/"]
        "Application"["src/main/core/application/Application.ts"]
        "BootConfig"["src/main/data/BootConfigService.ts"]
        "LifecycleManager"["src/main/core/lifecycle/LifecycleManager.ts"]
    end

    "StateService" --> "DbService"
    "DataApi" --> "DbService"
    "DbService" --> "Drizzle"
    "Application" --> "DbService"
    "MigrationEngine" --> "DbService"
    "Application" --> "BootConfig"
    "LifecycleManager" --> "DbService"
```

For instructions on updating schemas, generating migration files, seeding data, and writing migration scripts, see **[Working with Data, Schemas and Migrations](#11.5)**.

Sources: [package.json:83](), [src/main/core/lifecycle/README.md:1-32]()

---

## Quality Assurance, Testing, and Localization

### Testing and Quality Assurance

Cherry Studio employs Vitest for unit and integration tests and Playwright for end-to-end testing. The test infrastructure is designed to avoid brittle "behavior-pinning" tests, emphasizing contract correctness and error conditions.

A standardized mock system and strict code review/commit guidelines ensure code quality and maintainability.

For detailed practices on test layouts, running tests, linting, and CI pipelines, refer to **[Testing and Quality Assurance](#11.6)**.

### Adding Localization

Localization support is built with `i18next`. Scripts automate synchronization between locale files, translation workflows, and glossary management. Locale data is maintained separately for the renderer and main processes.

To add new languages or adjust existing translations, see **[Adding Localization](#11.7)**.

### Skills Development

The Skills subsystem enables modular augmentation of agent capabilities. Skills are defined by a standard `SKILL.md` format and managed via a sync/check process. Built-in skills and marketplace workflows simplify contribution and usage.

See **[Skills Development](#11.8)** for complete developer guidelines.

Sources: [package.json:49-72](), [CLAUDE.md:1-80](), [.agents/skills/gh-create-pr/SKILL.md:1-5]()

---

## Core Infrastructure and Releases

### Adding New Services and Core Infrastructure

Internal services extend the lifecycle managed by the `ServiceContainer` and `LifecycleManager`. New services use decorators such as `@Injectable` and `@DependsOn` and implement lifecycle hooks, IPC handlers with proper cleanup, and job handling interfaces.

For recommended practices on service creation, activation phases, IPC registration, and job handler implementation, see **[Adding New Services and Core Infrastructure](#11.9)**.

### Release and CI/CD Workflows

The release pipeline automates builds for global and CN editions, manages release locks, and supports publishing approvals, nightly builds, backporting, code signing, and platform asset generation.

Developers working on or maintaining release processes should consult **[Release and CI/CD Workflows](#11.10)**.

Sources: [src/main/core/lifecycle/README.md:1-32](), [src/main/core/application/README.md:1-41](), [CONTRIBUTING.md:41-44](), [.github/pull_request_template.md:51-61]()

---

# Mapping Natural Language Concepts to Code Entities

The following diagrams bridge high-level system components and workflows mentioned in natural language to their corresponding code artifacts and runtime entities, aiding developer orientation for key development domains.

### Development Environment & Build System

```mermaid
graph TD
    "DevWorkflow"["Dev Environment Setup & Run"]
    "ProdBuild"["Production Build & Packaging"]

    "ViteConfig"["electron.vite.config.ts"]
    "MainEntry"["src/main/main.ts"]
    "PreloadEntry"["src/preload/preload.ts"]
    "RendererEntry"["src/renderer/windows/main/index.html"]

    "Alias_Main"["@main (imports)"]
    "Alias_Shared"["@shared (imports)"]
    "Alias_App"["@application (Application.ts)"]
    "Alias_Logger"["@logger (LoggerService)"]

    "DevWorkflow" --> "ViteConfig"
    "ProdBuild" --> "ViteConfig"
    "ViteConfig" --> "MainEntry"
    "ViteConfig" --> "PreloadEntry"
    "ViteConfig" --> "RendererEntry"

    "MainEntry" --> "Alias_Main"
    "MainEntry" --> "Alias_App"
    "MainEntry" --> "Alias_Logger"

    "RendererEntry" --> "Alias_Shared"
```

### Data Persistence & Lifecycle

```mermaid
graph LR
    "UIState"["CacheService/PreferenceService (UI state)"]
    "DataApi"["DataApi Framework (Business data)"]
    "Migration"["MigrationEngine (v2 system)"]

    "DbService"["src/main/data/DbService.ts"]
    "Drizzle"["migrations/sqlite-drizzle/"]
    "App"["Application.ts (app lifecycle control)"]
    "BootConfig"["BootConfigService"]
    "LifecycleMgr"["LifecycleManager.ts"]

    "UIState" --> "DbService"
    "DataApi" --> "DbService"
    "Migration" --> "DbService"
    "App" --> "DbService"
    "App" --> "BootConfig"
    "LifecycleMgr" --> "DbService"
```

---

This high-level guide should be your first stop before diving into detailed technical topics. Each sub-area listed here is covered thoroughly in its dedicated child page. Refer to these to understand mechanisms, workflows, and code conventions for specific development concerns.

Sources:  
[README.md:1-80](), [CLAUDE.md:1-80](), [package.json:1-129](),  
[src/main/core/application/README.md:1-41](), [src/main/core/lifecycle/README.md:1-32]()

---

