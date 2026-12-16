<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-create-pr/SKILL.md](.agents/skills/gh-create-pr/SKILL.md)
- [.changeset/vitest-5-toolchain.md](.changeset/vitest-5-toolchain.md)
- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/0_bug_report.yml](.github/ISSUE_TEMPLATE/0_bug_report.yml)
- [.github/ISSUE_TEMPLATE/1_feature_request.yml](.github/ISSUE_TEMPLATE/1_feature_request.yml)
- [.github/ISSUE_TEMPLATE/2_question.yml](.github/ISSUE_TEMPLATE/2_question.yml)
- [.github/ISSUE_TEMPLATE/3_others.yml](.github/ISSUE_TEMPLATE/3_others.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/issue-management.yml](.github/workflows/issue-management.yml)
- [.node-version](.node-version)
- [.nvmrc](.nvmrc)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [electron-builder.yml](electron-builder.yml)
- [package.json](package.json)
- [packages/ai-sdk-provider/CHANGELOG.md](packages/ai-sdk-provider/CHANGELOG.md)
- [packages/ai-sdk-provider/package.json](packages/ai-sdk-provider/package.json)
- [packages/aiCore/CHANGELOG.md](packages/aiCore/CHANGELOG.md)
- [packages/aiCore/package.json](packages/aiCore/package.json)
- [packages/dsh-bridge/package.json](packages/dsh-bridge/package.json)
- [packages/extension-table-plus/CHANGELOG.md](packages/extension-table-plus/CHANGELOG.md)
- [packages/extension-table-plus/package.json](packages/extension-table-plus/package.json)
- [packages/provider-registry/package.json](packages/provider-registry/package.json)
- [packages/remote-protocol/package.json](packages/remote-protocol/package.json)
- [packages/remote-transport/package.json](packages/remote-transport/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [patches/@napi-rs__system-ocr@1.2.0.patch](patches/@napi-rs__system-ocr@1.2.0.patch)
- [patches/@opeoginni__github-copilot-openai-compatible@1.0.0.patch](patches/@opeoginni__github-copilot-openai-compatible@1.0.0.patch)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [resources/builtin-agents/cherry-assistant/product-manifest.json](resources/builtin-agents/cherry-assistant/product-manifest.json)
- [resources/cherry-studio/release-history.json](resources/cherry-studio/release-history.json)
- [scripts/__tests__/before-pack.test.ts](scripts/__tests__/before-pack.test.ts)
- [scripts/before-pack.js](scripts/before-pack.js)
- [src/main/ai/provider/__tests__/copilotEndpointPatch.test.ts](src/main/ai/provider/__tests__/copilotEndpointPatch.test.ts)
- [src/main/core/application/README.md](src/main/core/application/README.md)
- [src/main/core/lifecycle/README.md](src/main/core/lifecycle/README.md)
- [src/main/features/fileProcessing/processors/system/imageToText/__tests__/handler.test.ts](src/main/features/fileProcessing/processors/system/imageToText/__tests__/handler.test.ts)
- [src/main/features/fileProcessing/processors/system/imageToText/handler.ts](src/main/features/fileProcessing/processors/system/imageToText/handler.ts)

</details>



Cherry Studio is a cross-platform desktop application designed as a unified client for interacting with multiple Large Language Model (LLM) providers [README.md:37](). It provides a professional-grade interface for AI assistants, autonomous agents, and knowledge base management, built on a modern Electron and React stack.

## Purpose and Scope

Cherry Studio aims to be a powerful AI assistant for producers [package.json:5](), consolidating fragmented AI services into a single desktop environment to eliminate the need for managing multiple web tabs or complex CLI configurations.

The application is identified by application ID `com.kangfenmao.CherryStudio` [electron-builder.yml:1-2](). It supports a wide range of use cases from conversational chat to Retrieval-Augmented Generation (RAG), autonomous agent workflows, and Model Context Protocol (MCP) integrations.

### Licensing
- **Community Edition**: Licensed under open-source terms.
- **Commercial/Enterprise Edition**: Available for enterprise deployment and proprietary use.

**Support Contact**: `support@cherry-ai.com` [package.json:7]()

Sources: [package.json:5](), [package.json:7](), [electron-builder.yml:1-2](), [README.md:37]()

---

## Repository & Monorepo Layout

Cherry Studio uses a `pnpm` workspace [pnpm-workspace.yaml:1-3]() to manage its monorepo architecture. The codebase is organized into core Electron process directories, shared UI and AI packages, and migration handlers:

- **`src/main`**: Privileged Electron main process containing service logic, IoC container, and database orchestration.
- **`src/renderer`**: React-based frontend application and UI components.
- **src/preload**: Secure IPC bridge and context bridge scripts.
- **`packages/`**: Shared internal packages such as `@cherrystudio/ai-core` [packages/aiCore/package.json:2]() and `@cherrystudio/ai-sdk-provider` [packages/ai-sdk-provider/package.json:2]().
- **`migrations/`**: Drizzle ORM schema definitions and SQLite journal files [package.json:52-53]().

For a detailed walkthrough of top-level directories and production versus refactor boundaries, see [Repository & Monorepo Layout](#1.1).

Sources: [package.json:52-53](), [pnpm-workspace.yaml:1-3](), [packages/aiCore/package.json:2](), [packages/ai-sdk-provider/package.json:2]()

---

## Key Runtime Concepts (Lifecycle, IPC, Data)

The application relies on a modular service architecture and clear inter-process boundaries:

- **Electron Multi-Process**: Strict isolation between the privileged main process, sandboxed preload scripts, and the React renderer process.
- **Service Lifecycle & IoC**: Main process services managed via containerized bootstrapping and dependency injection [CLAUDE.md:55-56]().
- **IPC RPC Boundaries**: Type-safe communication channels connecting the renderer and main processes.
- **Multi-Tier Data Systems**: Separation of startup configuration (`BootConfig`), ephemeral state (`CacheService`), user preferences (`PreferenceService`), and business entities (`DataApiService` with SQLite/LibSQL).

For details on the service lifecycle and architecture, see [Key Runtime Concepts (Lifecycle, IPC, Data)](#1.2).

Sources: [package.json:8-9](), [CLAUDE.md:55-56]()

---

## Technology Stack and Code Entity Mapping

The project emphasizes type safety, high-performance local data handling, and robust build pipelines. The diagram below bridges the natural language architecture concepts to exact codebase entities.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ElectronRuntime["Electron Desktop Runtime"]
        FrontendFramework["React UI Framework"]
        DatabaseEngine["SQLite Persistence Engine"]
        AISDKBridge["Vercel AI SDK Integration"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        MainEntry["package.json:8"]
        WorkspaceConfig["pnpm-workspace.yaml:1"]
        DatabaseConfig["migrations/sqlite-drizzle.config.ts"]
        AiCorePkg["packages/aiCore/package.json:2"]
    end

    ElectronRuntime --> MainEntry
    FrontendFramework --> WorkspaceConfig
    DatabaseEngine --> DatabaseConfig
    AISDKBridge --> AiCorePkg
```

**Key Frameworks**:
- **Electron**: Core desktop container [package.json:8]()
- **LibSQL & Drizzle ORM**: Local persistence and migration management [package.json:52-53]()
- **i18next**: Multi-language internationalization system [electron-builder.yml:5-14]()
- **Vitest & Oxlint**: Testing and code quality toolchains [package.json:12-77]()

Sources: [package.json:8](), [package.json:12-77](), [pnpm-workspace.yaml:1](), [package.json:52-53](), [electron-builder.yml:5-14]()

---

## Core Data Entities and System Mapping

Application features are supported by robust domain models spanning assistants, agents, knowledge bases, and tool protocols. The following diagram maps high-level feature domains to core code definitions and configuration manifests.

```mermaid
graph LR
    subgraph "DomainSpace" ["Domain Concepts"]
        AssistantsAndAgents["Assistants and Agents"]
        ReleaseVersioning["Release History and Notes"]
        NativePackaging["Native Platform Binaries"]
        KnowledgeBuilding["Knowledge Pipelines"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        ProductManifest["resources/builtin-agents/cherry-assistant/product-manifest.json:1"]
        ReleaseHistory["resources/cherry-studio/release-history.json:3"]
        BeforePackScript["scripts/before-pack.js"]
        BuildScript["package.json:18"]
    end

    AssistantsAndAgents --> ProductManifest
    ReleaseVersioning --> ReleaseHistory
    NativePackaging --> BeforePackScript
    KnowledgeBuilding --> BuildScript
```

**Key Data Systems**:
- **Assistant & Agent Provisioning**: Defined via product manifests and built-in templates [resources/builtin-agents/cherry-assistant/product-manifest.json:1-10]().
- **Release Tracking**: Managed through release history structures [resources/cherry-studio/release-history.json:3-7]().
- **Native Binary Management**: Automated platform packaging and asset handling, managing packages like `@anthropic-ai/claude-agent-sdk` and `@firecrawl/anydoc` [electron-builder.yml:99-103](). The `scripts/before-pack.js` script is executed before packaging.
- **Knowledge Building**: The `build:builtin-knowledge` script [package.json:18]() is used to generate built-in knowledge.

Sources: [resources/builtin-agents/cherry-assistant/product-manifest.json:1-10](), [resources/cherry-studio/release-history.json:3-7](), [electron-builder.yml:99-103](), [package.json:18]()

---

## Supported Platforms

Cherry Studio supports cross-platform builds across major desktop environments with deep-linking support via the `cherrystudio://` custom protocol [electron-builder.yml:18-21]().

| Platform | Supported Formats | Architectures |
|---|---|---|
| **Windows** | NSIS Installer, Portable | x64, arm64 [electron-builder.yml:110-117](), [package.json:37-42]() |
| **macOS** | DMG, ZIP | arm64, x64 [electron-builder.yml:141-149](), [package.json:28-32]() |
| **Linux** | AppImage, DEB, RPM | x64, arm64 [electron-builder.yml:22-26](), [package.json:22-27]()

Sources: [electron-builder.yml:18-149](), [package.json:22-42]()

---

