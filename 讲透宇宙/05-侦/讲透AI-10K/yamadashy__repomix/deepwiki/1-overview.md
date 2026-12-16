<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [browser/package-lock.json](browser/package-lock.json)
- [browser/package.json](browser/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/cli/actions/defaultAction.ts](src/cli/actions/defaultAction.ts)
- [src/cli/actions/remoteAction.ts](src/cli/actions/remoteAction.ts)
- [src/cli/cliRun.ts](src/cli/cliRun.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/config/configSchema.ts](src/config/configSchema.ts)
- [tests/cli/actions/defaultAction.test.ts](tests/cli/actions/defaultAction.test.ts)
- [tests/cli/actions/remoteAction.test.ts](tests/cli/actions/remoteAction.test.ts)
- [tests/cli/cliRun.test.ts](tests/cli/cliRun.test.ts)
- [tests/config/configSchema.test.ts](tests/config/configSchema.test.ts)
- [website/client/package-lock.json](website/client/package-lock.json)
- [website/client/package.json](website/client/package.json)
- [website/client/src/de/index.md](website/client/src/de/index.md)
- [website/client/src/en/index.md](website/client/src/en/index.md)
- [website/client/src/es/index.md](website/client/src/es/index.md)
- [website/client/src/fr/index.md](website/client/src/fr/index.md)
- [website/client/src/hi/index.md](website/client/src/hi/index.md)
- [website/client/src/id/index.md](website/client/src/id/index.md)
- [website/client/src/ja/index.md](website/client/src/ja/index.md)
- [website/client/src/ko/index.md](website/client/src/ko/index.md)
- [website/client/src/pt-br/index.md](website/client/src/pt-br/index.md)
- [website/client/src/vi/index.md](website/client/src/vi/index.md)
- [website/client/src/zh-cn/index.md](website/client/src/zh-cn/index.md)
- [website/client/src/zh-tw/index.md](website/client/src/zh-tw/index.md)
- [website/server/package-lock.json](website/server/package-lock.json)
- [website/server/package.json](website/server/package.json)

</details>



Repomix is a powerful tool designed to pack entire repositories into a single, AI-friendly file [README.md:62-64](). It streamlines the process of feeding codebase context to Large Language Models (LLMs) like Claude, ChatGPT, DeepSeek, and Gemini by providing structured, token-optimized, and security-scanned output [README.md:62-64](). 

The system is built as a monorepo containing a core CLI tool, a web platform (`repomix.com`), and a browser extension [package.json:2-4](), [README.md:39](), [browser/package.json:3](). It supports various output formats including XML, Markdown, JSON, and Plain Text, all optimized for high-density information retrieval by AI models [src/cli/cliRun.ts:103-104](). As a parent overview page, this document provides a high-level summary of Repomix's architecture, processing pipeline, and capabilities. For detailed guides, see the child pages linked below.

Sources: [README.md:39](), [README.md:62-64](), [package.json:2-4](), [browser/package.json:3](), [src/cli/cliRun.ts:103-104]()

## System Architecture

Repomix consists of several primary user-facing interfaces that all delegate to a shared core processing engine. The architecture is designed for high concurrency and modularity. For technical implementation details of these components, see [System Architecture Overview](#1.5) and [Project Structure](#1.4).

### System Components and Code Entities
```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Tool<br/>"bin/repomix.cjs"<br/>"runDefaultAction""]
        Website["Website Platform<br/>"website/client"<br/>"website/server""]
        Browser["Browser Extension<br/>"WXT" Framework<br/>"browser/package.json""]
        MCP["MCP Server<br/>"@modelcontextprotocol/sdk""]
    end
    
    subgraph "Core Processing Engine"
        Packager[""pack()" path<br/>"src/core/packager.ts""]
        FileSearch[""searchFiles()"<br/>"src/core/file/fileSearch.ts""]
        FileCollect[""collectFiles()"<br/>"src/core/file/fileCollect.ts""]
        FileProcess[""processFiles()"<br/>"src/core/file/fileProcess.ts""]
        Security[""runSecurityCheck()"<br/>"src/core/security/securityCheck.ts""]
        Metrics[""TokenCounter"<br/>"gpt-tokenizer""]
        Skills[""Agent Skills System"<br/>"src/core/skill""]
    end
    
    subgraph "Configuration & Validation"
        ConfigLoad[""loadFileConfig()" / "mergeConfigs()""]
        ConfigSchema[""repomixConfigSchema"<br/>"src/config/configSchema.ts""]
        Validation[""zod" / "valibot" Validation"]
    end
    
    subgraph "Concurrency Management"
        UnifiedWorker[""unifiedWorkerHandler"<br/>"src/shared/unifiedWorker.ts""]
        Workers[""tinypool" Worker Pool<br/>"WorkerType""]
    end
    
    CLI --> ConfigLoad
    Website --> ConfigLoad
    ConfigLoad --> ConfigSchema
    
    CLI --> Packager
    Website --> Packager
    MCP --> Packager
    
    Packager --> FileSearch
    Packager --> FileCollect
    Packager --> FileProcess
    Packager --> Security
    Packager --> Metrics
    Packager --> Skills
    
    FileProcess --> UnifiedWorker
    Security --> UnifiedWorker
    UnifiedWorker --> Workers
```

Sources: [package.json:80-109](), [website/server/package.json:17-27](), [browser/package.json:35-44](), [package-lock.json:13](), [package-lock.json:36](), [src/cli/actions/defaultAction.ts:14]()

## Core Processing Pipeline

The `pack()` function orchestrates a multi-phase pipeline that transforms repository files into packaged output [src/cli/actions/defaultAction.ts:14](). This pipeline handles everything from initial file discovery to final token counting, utilizing worker threads for CPU-intensive tasks.

### Data Flow Pipeline
```mermaid
flowchart LR
    Input["Local Path<br/>or Remote URL"] --> Phase1["Phase 1<br/>Discovery<br/>"searchFiles()""]
    
    Phase1 --> Phase2["Phase 2<br/>Collection<br/>"collectFiles()""]
    
    Phase2 --> Phase3["Phase 3<br/>Security<br/>"runSecurityCheck()""]
    
    Phase3 --> Phase4["Phase 4<br/>Transformation<br/>"processFiles()""]
    
    Phase4 --> Phase5["Phase 5<br/>Formatting<br/>"OutputGenerator""]
    
    Phase5 --> Phase6["Phase 6<br/>Metrics<br/>"TokenCounter""]
    
    Phase6 --> Result[""PackResult"<br/>"totalTokens"<br/>"processedFiles""]
```

The pipeline is highly configurable via CLI flags and configuration files [src/cli/cliRun.ts:51-160](). For more details on these phases, see [Features and Capabilities](#1.2) and [System Architecture Overview](#1.5).

Sources: [package.json:80-109](), [src/cli/cliRun.ts:51-160](), [src/cli/actions/defaultAction.ts:79-148]()

## User Interface Entry Points

### Command-Line Interface
The primary entry point for developers is the CLI, which supports both local and remote repository processing. The CLI is exposed via the `repomix` binary [package.json:21](), [src/cli/cliRun.ts:51-55]().

| Action | Purpose |
|----------------|---------|
| `runDefaultAction` | Processes local directories and manages the CLI spinner [src/cli/actions/defaultAction.ts:79](). |
| `runMigrationAction` | Automatically migrates legacy configurations [src/cli/actions/defaultAction.ts:48](). |

Sources: [package.json:21](), [README.md:97-122](), [src/cli/actions/defaultAction.ts:48](), [src/cli/actions/defaultAction.ts:79](), [src/cli/cliRun.ts:51-55]()

### Website and Browser Extension
Repomix provides a web-based interface at `repomix.com` and a browser extension for seamless GitHub integration [README.md:39](), [README.md:80]().
- **Website Server**: Powered by `hono` and `@hono/node-server`, providing a REST API for packing remote repositories [website/server/package.json:17-27]().
- **Browser Extension**: Built using the `wxt` framework, integrating directly with the GitHub UI [browser/package.json:3](), [browser/package.json:43]().

For more on how these are structured, see [Project Structure](#1.4) and [System Architecture Overview](#1.5).

Sources: [README.md:39](), [README.md:80](), [website/server/package.json:17-27](), [browser/package.json:3](), [browser/package.json:43]()

## Key Features

- **AI Optimization**: Generates structured output (e.g., XML via `fast-xml-builder`) that LLMs can parse effectively [package.json:89](), [src/cli/cliRun.ts:104]().
- **Security Scanning**: Uses `Secretlint` via `runSecurityCheck` to ensure no sensitive credentials are leaked [package.json:85-86](), [package-lock.json:16-17]().
- **Code Compression**: Utilizes `Tree-sitter` (via `web-tree-sitter` and `@repomix/tree-sitter-wasms`) to extract key code elements while reducing token counts [package.json:84](), [package.json:107](), [src/cli/cliRun.ts:116-118]().
- **Git Awareness**: Respects `.gitignore`, `.ignore`, and `.repomixignore` files automatically [package.json:91]().
- **Token Counting**: Integrated token estimation using `gpt-tokenizer` [package.json:92](), [package-lock.json:23]().
- **Agent Skills**: The `--skill-generate` feature creates specialized directories from codebases for AI-powered agent workflows [src/cli/actions/defaultAction.ts:113-130](), [README.md:93]().

For a deep dive into these features, see [Features and Capabilities](#1.2).

Sources: [package.json:84-109](), [README.md:93](), [package-lock.json:16-23](), [src/cli/actions/defaultAction.ts:113-130](), [src/cli/cliRun.ts:79-160]()

## Concurrency and Performance
Repomix is optimized for performance using a worker-based concurrency model. Heavy tasks like token counting and security scanning are offloaded to a worker pool managed by `tinypool` [package.json:105](). This ensures that the main thread remains responsive while processing large codebases.

Sources: [package.json:105]()

---

## Sub-Pages and Detailed Guides

- [Installation and Setup](#1.1) — Guide users through installing Repomix via npm, yarn, bun, Homebrew, or Docker, and explain initial setup including configuration file creation
- [Features and Capabilities](#1.2) — Detail Repomix's key features including AI optimization, Git awareness, security checks, token counting, code compression, and the Agent Skills Generation feature
- [Distribution Channels](#1.3) — Explain how Repomix is distributed via npm, Homebrew, Docker, GitHub Actions, MCP registry, and the browser extension
- [Project Structure](#1.4) — Describe the monorepo structure with core CLI, website (client/server), and browser extension packages
- [System Architecture Overview](#1.5) — Provide high-level architectural diagrams showing how the CLI, website, browser extension, and core engine components interact

---

