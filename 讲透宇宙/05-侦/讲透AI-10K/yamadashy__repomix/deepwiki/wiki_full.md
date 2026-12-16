# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [src/cli/actions/initAction.ts](src/cli/actions/initAction.ts)
- [src/core/treeSitter/queries/queryCSharp.ts](src/core/treeSitter/queries/queryCSharp.ts)
- [src/core/treeSitter/queries/queryTypescript.ts](src/core/treeSitter/queries/queryTypescript.ts)
- [website/client/src/de/guide/installation.md](website/client/src/de/guide/installation.md)
- [website/client/src/en/guide/installation.md](website/client/src/en/guide/installation.md)
- [website/client/src/es/guide/installation.md](website/client/src/es/guide/installation.md)
- [website/client/src/fr/guide/installation.md](website/client/src/fr/guide/installation.md)
- [website/client/src/hi/guide/installation.md](website/client/src/hi/guide/installation.md)
- [website/client/src/id/guide/installation.md](website/client/src/id/guide/installation.md)
- [website/client/src/ja/guide/installation.md](website/client/src/ja/guide/installation.md)
- [website/client/src/ko/guide/installation.md](website/client/src/ko/guide/installation.md)
- [website/client/src/pt-br/guide/installation.md](website/client/src/pt-br/guide/installation.md)
- [website/client/src/vi/guide/installation.md](website/client/src/vi/guide/installation.md)
- [website/client/src/zh-cn/guide/installation.md](website/client/src/zh-cn/guide/installation.md)
- [website/client/src/zh-tw/guide/installation.md](website/client/src/zh-tw/guide/installation.md)

</details>



This document provides a technical guide to installing Repomix and performing initial configuration. It details the system requirements, various distribution channels (npm, Homebrew, Docker, and browser extensions), and the internal mechanics of the initialization process and configuration file structure.

## Purpose and Scope

Repomix is designed to be highly portable, supporting multiple installation vectors to fit different developer workflows. This page covers:

- **System Requirements**: Minimum Node.js and environment prerequisites.
- **Installation Methods**: Global and local installation via package managers, Homebrew, and containerized execution.
- **Initial Setup**: The technical implementation of the configuration file generation and initialization actions via `runInitAction` [src/cli/actions/initAction.ts:19]().
- **Extension Ecosystem**: Integration with IDEs and browsers.

Sources: [src/cli/actions/initAction.ts:19](), [website/client/src/en/guide/installation.md:1-79]()

## System Requirements

### Node.js Compatibility
Repomix targets modern Node.js runtimes to leverage performance features like worker threads and optimized ESM support.

| Requirement | Value | Source |
|-----------|------------------------|--------|
| Minimum Node.js | `>= 22.0.0` | [website/client/src/en/guide/installation.md:77]() |
| Git | Required for remote repository processing | [website/client/src/en/guide/installation.md:78]() |

Sources: [website/client/src/en/guide/installation.md:75-79]()

## Installation Methods

Repomix is distributed across multiple channels to ensure accessibility in CI/CD, local development, and browser-based workflows.

### Diagram: Natural Language to Code Entity Mapping: Installation Flow

```mermaid
graph TB
    User["User"]
    
    subgraph DistributionChannels["Distribution Channels"]
        NPM_Inst["npm_install_global"]
        NPX_Run["npx_repomix"]
        Brew_Inst["brew_install"]
        Docker_Run["docker_run_container"]
        Browser_Ext["Browser_Extension_WXT"]
    end
    
    subgraph RegistrySource["Registry Source"]
        Registry["npm_Registry"]
        Brew_Formula["Homebrew_Core"]
        GHCR["ghcr_container_registry"]
        WebStores["Store_APIs"]
    end
    
    subgraph CodeEntryPoints["Code Entry Points"]
        CLI_Entry["bin_repomix_cjs"]
        MCP_Entry["MCP_Server_Mode"]
    end
    
    User --> NPM_Inst
    User --> NPX_Run
    User --> Brew_Inst
    User --> Docker_Run
    User --> Browser_Ext
    
    NPM_Inst --> Registry
    NPX_Run --> Registry
    Brew_Inst --> Brew_Formula
    Docker_Run --> GHCR
    Browser_Ext --> WebStores
    
    Registry --> CLI_Entry
    Brew_Formula --> CLI_Entry
    GHCR --> CLI_Entry
    
    CLI_Entry --> MCP_Entry
```

Sources: [website/client/src/en/guide/installation.md:8-74]()

### Package Managers
- **npx (No installation)**: `npx repomix@latest` [website/client/src/en/guide/installation.md:11]().
- **Global Install**: Supports `npm`, `yarn`, `pnpm`, and `bun` [website/client/src/en/guide/installation.md:16-28]().
- **Homebrew**: For macOS/Linux: `brew install repomix` [website/client/src/en/guide/installation.md:30]().

Sources: [website/client/src/en/guide/installation.md:8-33]()

### Docker
Docker execution avoids local environment issues. The image is built using [Dockerfile:1-25]() and hosted at `ghcr.io/yamadashy/repomix` [website/client/src/en/guide/installation.md:40]().

| Command Type | Syntax | Source |
|--------------|--------|--------|
| Current Dir | `docker run -v .:/app -it --rm ghcr.io/yamadashy/repomix` | [website/client/src/en/guide/installation.md:40]() |
| Specific Dir | `docker run -v .:/app -it --rm ghcr.io/yamadashy/repomix path/to/directory` | [website/client/src/en/guide/installation.md:43]() |
| Remote Repo | `docker run -v ./output:/app -it --rm ghcr.io/yamadashy/repomix --remote yamadashy/repomix` | [website/client/src/en/guide/installation.md:46]() |

Sources: [Dockerfile:1-25](), [website/client/src/en/guide/installation.md:34-47]()

## Initial Setup and Configuration

The setup process is handled by `runInitAction` [src/cli/actions/initAction.ts:19](), which utilizes `@clack/prompts` [src/cli/actions/initAction.ts:3]() for an interactive terminal configuration experience.

### Diagram: Code Entity Mapping: Configuration Initialization

```mermaid
graph TD
    subgraph EntryPoint["Entry Point"]
        InitAction["runInitAction"]
    end

    subgraph InternalFunctions["Internal Functions"]
        CreateConfig["createConfigFile"]
        CreateIgnore["createIgnoreFile"]
        OnCancel["onCancelOperation"]
    end

    subgraph ConfigurationEntities["Configuration Entities"]
        DefaultConfig["defaultConfig"]
        FilePathMap["defaultFilePathMap"]
        GlobalDir["getGlobalDirectory"]
    end

    InitAction --> CreateConfig
    InitAction --> CreateIgnore
    
    CreateConfig --> GlobalDir
    CreateConfig --> DefaultConfig
    CreateConfig --> FilePathMap
    
    CreateConfig -- "prompts.isCancel" --> OnCancel
    CreateIgnore -- "prompts.isCancel" --> OnCancel
    
    CreateConfig -- "fs.writeFile" --> ConfigFile["repomix.config.json"]
    CreateIgnore -- "fs.writeFile" --> IgnoreFile[".repomixignore"]
```

Sources: [src/cli/actions/initAction.ts:19-178](), [src/config/configSchema.ts:6-10]()

### Initialization Steps
The `runInitAction` function orchestrates two primary steps:

1. **Configuration File Creation**: `createConfigFile` [src/cli/actions/initAction.ts:41-126]() prompts the user to create a `repomix.config.json`.
   - It checks for existing files using `fs.access` [src/cli/actions/initAction.ts:57-62]() and asks for overwrite permission if necessary [src/cli/actions/initAction.ts:64-76]().
   - It prompts for `outputStyle` (XML, Markdown, JSON, Plain) [src/cli/actions/initAction.ts:80-91]().
   - It suggests a default `outputFilePath` based on the selected style using `defaultFilePathMap` [src/cli/actions/initAction.ts:92-99]().
   - The resulting file includes the `$schema` reference for IDE validation [src/cli/actions/initAction.ts:107]().

2. **Ignore File Creation**: `createIgnoreFile` [src/cli/actions/initAction.ts:128-178]() creates a `.repomixignore` file.
   - This is skipped for global configurations [src/cli/actions/initAction.ts:129-132]().
   - It writes a default template containing example comment patterns [src/cli/actions/initAction.ts:166-172]().

Sources: [src/cli/actions/initAction.ts:41-178]()

### Global vs Local Configuration
- **Local**: Created in the specified `rootDir` (usually project root) as `repomix.config.json` [src/cli/actions/initAction.ts:42]().
- **Global**: Created in the user-level global directory resolved by `getGlobalDirectory()` [src/cli/actions/initAction.ts:11]() via [src/config/globalDirectory.ts]().

Sources: [src/cli/actions/initAction.ts:19-178](), [src/config/globalDirectory.ts:1-15]()

## Extension Ecosystem
- **VSCode**: The community-maintained "Repomix Runner" extension provides a GUI for packing folders and support for `repomix.config.json` [website/client/src/en/guide/installation.md:49-59]().
- **Browser**: Extensions for Chrome and Firefox add a "Repomix" button directly to GitHub repository pages [website/client/src/en/guide/installation.md:61-73]().

Sources: [website/client/src/en/guide/installation.md:49-73]()

## Verification
After installation, the CLI setup can be verified using:
- `repomix --version` [website/client/src/en/guide/installation.md:85]()
- `repomix --help` [website/client/src/en/guide/installation.md:86]()

Sources: [website/client/src/en/guide/installation.md:80-88]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/actions/defaultAction.ts](src/cli/actions/defaultAction.ts)
- [src/cli/actions/remoteAction.ts](src/cli/actions/remoteAction.ts)
- [src/cli/cliRun.ts](src/cli/cliRun.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/config/configSchema.ts](src/config/configSchema.ts)
- [tests/cli/actions/defaultAction.test.ts](tests/cli/actions/defaultAction.test.ts)
- [tests/cli/actions/remoteAction.test.ts](tests/cli/actions/remoteAction.test.ts)
- [tests/cli/cliRun.test.ts](tests/cli/cliRun.test.ts)
- [tests/config/configSchema.test.ts](tests/config/configSchema.test.ts)
- [website/client/src/de/guide/index.md](website/client/src/de/guide/index.md)
- [website/client/src/de/guide/use-cases.md](website/client/src/de/guide/use-cases.md)
- [website/client/src/en/guide/index.md](website/client/src/en/guide/index.md)
- [website/client/src/es/guide/index.md](website/client/src/es/guide/index.md)
- [website/client/src/es/guide/use-cases.md](website/client/src/es/guide/use-cases.md)
- [website/client/src/fr/guide/index.md](website/client/src/fr/guide/index.md)
- [website/client/src/fr/guide/use-cases.md](website/client/src/fr/guide/use-cases.md)
- [website/client/src/hi/guide/index.md](website/client/src/hi/guide/index.md)
- [website/client/src/hi/guide/use-cases.md](website/client/src/hi/guide/use-cases.md)
- [website/client/src/id/guide/index.md](website/client/src/id/guide/index.md)
- [website/client/src/id/guide/use-cases.md](website/client/src/id/guide/use-cases.md)
- [website/client/src/ja/guide/index.md](website/client/src/ja/guide/index.md)
- [website/client/src/ja/guide/use-cases.md](website/client/src/ja/guide/use-cases.md)
- [website/client/src/ko/guide/index.md](website/client/src/ko/guide/index.md)
- [website/client/src/ko/guide/use-cases.md](website/client/src/ko/guide/use-cases.md)
- [website/client/src/pt-br/guide/index.md](website/client/src/pt-br/guide/index.md)
- [website/client/src/pt-br/guide/use-cases.md](website/client/src/pt-br/guide/use-cases.md)
- [website/client/src/vi/guide/index.md](website/client/src/vi/guide/index.md)
- [website/client/src/vi/guide/use-cases.md](website/client/src/vi/guide/use-cases.md)
- [website/client/src/zh-cn/guide/index.md](website/client/src/zh-cn/guide/index.md)
- [website/client/src/zh-cn/guide/use-cases.md](website/client/src/zh-cn/guide/use-cases.md)
- [website/client/src/zh-tw/guide/index.md](website/client/src/zh-tw/guide/index.md)
- [website/client/src/zh-tw/guide/use-cases.md](website/client/src/zh-tw/guide/use-cases.md)

</details>



This page details Repomix's core features and capabilities, focusing on technical implementation, architectural data flows, and code components. For information on system architecture, see [System Architecture Overview](1.5) []. For command-line usage of these features, see [Command Line Interface](2.1) [].

Sources: [website/client/src/en/guide/index.md:74-81]()

## Feature Overview

Repomix packages codebases into single AI-friendly outputs. The major capabilities and their primary code components include:

| Feature Category | Key Capabilities | Primary Components |
|-----------------|------------------|-------------------|
| **AI Optimization** | Multiple output formats (XML, Markdown, JSON, Plain), Parsable mode, Template-based rendering | `produceOutput`, `XMLBuilder`, Handlebars templates |
| **Token Counting** | Tiktoken integration, Per-file and total counts, Multiple encoding models (`o200k_base`, `cl100k_base`), caching | `TokenCounter`, `calculateFileMetrics`, `tokenCountCache` |
| **Git Integration** | `.gitignore` awareness, Diff extraction, Commit logs, Change-based sorting | `getGitDiffs`, `getGitLogs`, `sortPaths`, `searchFiles` |
| **Security** | Secretlint integration, Sensitive data detection, Worker-based scanning | `validateFileSafety`, `securityCheck` worker |
| **Code Compression** | Tree-sitter parsing, Signature extraction, ~70% token reduction | `parseFile`, `LanguageParser`, `ParseStrategy` |
| **Agent Skills** | Automated skill generation for Claude, tech stack detection, documentation extraction | `packSkill`, `skillSectionGenerators` |
| **File Processing** | Comment removal, Empty line removal, Line numbering, Base64 truncation, External Processors | `getFileManipulator`, `fileProcess` worker, `FileProcessor` |
| **Customization** | Multi-format config files, CLI overrides, Global/local configs | `loadFileConfig`, `mergeConfigs`, `repomixConfigBaseSchema` |

Sources: [website/client/src/en/guide/index.md:74-81](), [src/config/configSchema.ts:5-120]()

## AI Optimization Features

Repomix structures codebase data to maximize LLM comprehension across four primary output styles: `xml`, `markdown`, `json`, and `plain` [src/config/configSchema.ts:6-7]().

### Output Format Generation Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserStyleConfig["UserStyleConfig(--style)"]
        ParsableModeFlag["ParsableModeFlag(--parsable-style)"]
    end

    subgraph "CodeEntitySpace"
        OutputGeneratorContext["OutputGeneratorContext"]
        
        subgraph "RenderEngine"
            XMLBuilder["XMLBuilder<br/>(fast-xml-builder)"]
            JSONStringify["JSON.stringify()<br/>Structured output"]
            HandlebarsTemplates["HandlebarsTemplates<br/>(Handlebars.compile)"]
        end
        
        StyleCheck{{"config.output.style +<br/>config.output.parsableStyle"}}
    end
    
    subgraph "OutputFormats"
        XMLOutput["XMLOutput<br/>repomix-output.xml"]
        MarkdownOutput["MarkdownOutput<br/>repomix-output.md"]
        JSONOutput["JSONOutput<br/>repomix-output.json"]
        PlainTextOutput["PlainTextOutput<br/>repomix-output.txt"]
    end
    
    UserStyleConfig --> OutputGeneratorContext
    ParsableModeFlag --> OutputGeneratorContext
    OutputGeneratorContext --> StyleCheck
    
    StyleCheck -->|"xml + parsable"| XMLBuilder
    StyleCheck -->|"json"| JSONStringify
    StyleCheck -->|"xml/markdown/plain"| HandlebarsTemplates
    
    XMLBuilder --> XMLOutput
    JSONStringify --> JSONOutput
    HandlebarsTemplates --> MarkdownOutput
    HandlebarsTemplates --> PlainTextOutput
    HandlebarsTemplates --> XMLOutput
```

**Diagram: Output Format Generation Pipeline**

Sources: [src/config/configSchema.ts:14-19](), [src/cli/cliRun.ts:101-103](), [src/core/packager.ts:48-48]()

### Parsable Output Mode

The `parsableStyle` configuration option (CLI flag `--parsable-style`) enforces machine-readable output by escaping special characters [src/cli/cliRun.ts:111-114](), [src/config/configSchema.ts:71-71]().

- **XML Parsable Mode**: Produces well-formed XML for automated prompt parsing.
- **JSON Mode**: Serializes data structures directly.
- **Template Mode**: Renders via Handlebars templates for human readability.

Sources: [src/config/configSchema.ts:71-71](), [src/cli/cliRun.ts:111-114]()

### File Manipulation and Cleanup

Repomix processes files via file manipulators to minimize noise:
- **Comment Removal**: Strips code comments via `output.removeComments` [src/config/configSchema.ts:77-77]().
- **Empty Line Removal**: Removes blank lines via `output.removeEmptyLines` [src/config/configSchema.ts:78-78]().
- **Base64 Truncation**: Truncates long base64 strings via `output.truncateBase64` [src/config/configSchema.ts:83-83]().
- **Line Numbering**: Prefixes lines via `output.showLineNumbers` [src/config/configSchema.ts:82-82]().
- **External Processors**: Runs custom commands on matching files via `input.processors` and `fileProcessorSchema` [src/config/configSchema.ts:40-55]().

Sources: [src/config/configSchema.ts:40-55](), [src/config/configSchema.ts:77-83](), [src/cli/cliRun.ts:118-124]()

## Token Counting System

Token counting relies on `tiktoken` and `gpt-tokenizer` integration to manage context limits [website/client/src/en/guide/index.md:77-77]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TokenConfiguration["TokenConfiguration(--token-count-encoding)"]
    end

    subgraph "CodeEntitySpace"
        ConfigEncoding["config.tokenCount.encoding<br/>Default: o200k_base"]
        
        TokenCounter["TokenCounter class<br/>(src/core/metrics/TokenCounter.ts)"]
        
        subgraph "TokenizerIntegration"
            ResolveEncodingAsync["resolveEncodingAsync<br/>(gpt-tokenizer)"]
            GptEncodingApi["GptEncoding.getEncodingApi"]
            Models["o200k_base (GPT-4o)<br/>cl100k_base (GPT-4)"]
        end
        
        TokenCountCache["tokenCountCache.ts<br/>(On-disk persistence)"]
        
        subgraph "OutputMetrics"
            FileTokenCounts["fileTokenCounts"]
            TotalTokens["totalTokens"]
        end
    end
    
    TokenConfiguration --> ConfigEncoding
    ConfigEncoding --> TokenCounter
    TokenCounter --> ResolveEncodingAsync
    ResolveEncodingAsync --> GptEncodingApi
    GptEncodingApi --> Models
    TokenCounter --> TokenCountCache
    TokenCountCache --> FileTokenCounts
    TokenCountCache --> TotalTokens
```

**Diagram: Token Counting System Architecture**

Sources: [src/config/configSchema.ts:115-119](), [src/config/configSchema.ts:157-157]()

### Performance Optimization and Budgeting
1. **Parallel Execution**: Worker threads calculate metrics via worker task runners [src/core/metrics/calculateMetrics.ts:84-88]().
2. **Worker Warm-up**: Pre-warms metrics workers to mitigate BPE parse latency [src/core/metrics/calculateMetrics.ts:49-52]().
3. **Summary Reporting**: `output.topFilesLength` lists the largest files by token count [src/config/configSchema.ts:140-140]().
4. **Budget Enforcement**: Throws an error if output exceeds `output.tokenBudget` [src/config/configSchema.ts:89-89]().
5. **Visual Tree**: `--token-count-tree` generates a hierarchical token distribution report [src/cli/cliRun.ts:78-89]().

Sources: [src/config/configSchema.ts:81-89](), [src/cli/cliRun.ts:78-99](), [src/core/metrics/calculateMetrics.ts:39-99]()

## Git Integration Features

Repomix integrates with Git for context-aware filtering and temporal analysis [website/client/src/en/guide/index.md:78-78]().

### Git-Aware File Filtering

- **Ignore Handling**: Automatically evaluates `.gitignore`, `.ignore`, and `.repomixignore` via `ignore.useGitignore` and `ignore.useDotIgnore` [src/config/configSchema.ts:104-105](), [website/client/src/en/guide/index.md:78-78]().
- **Change Sorting**: Sorts files by git change frequency via `output.git.sortByChanges` [src/config/configSchema.ts:92-92]().

Sources: [src/config/configSchema.ts:92-92](), [src/config/configSchema.ts:104-105](), [website/client/src/en/guide/index.md:78-78]()

### Git History and Diffs

- **Git Diffs**: Extracts working tree and staged changes via `output.git.includeDiffs` [src/config/configSchema.ts:94-94]().
- **Git Logs**: Retrieves commit histories via `output.git.includeLogs` and `output.git.includeLogsCount` [src/config/configSchema.ts:95-96]().

Sources: [src/config/configSchema.ts:90-98](), [src/cli/cliRun.ts:139-153]()

## Security System

Repomix integrates [Secretlint](https://github.com/secretlint/secretlint) via `security.enableSecurityCheck` to flag credentials and sensitive strings [website/client/src/en/guide/index.md:79-79](), [src/config/configSchema.ts:112-112](). File safety is verified by security scanning workers [src/config/configSchema.ts:110-114]().

Sources: [src/config/configSchema.ts:110-114](), [website/client/src/en/guide/index.md:79-79]()

## Code Compression with Tree-sitter

The `--compress` flag executes structural parsing via [Tree-sitter](https://github.com/tree-sitter/tree-sitter) to extract classes, interfaces, and function signatures [website/client/src/en/guide/index.md:80-80](), [src/config/configSchema.ts:79-79]().

### Compression Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CompressionFlag["CompressionFlag(--compress)"]
    end

    subgraph "CodeEntitySpace"
        SourceCodeContent["SourceCodeContent"]
        FilePath["FilePath"]
        
        subgraph "LanguageParser"
            GuessTheLang["guessTheLang(filePath)"]
            PrepareLang["prepareLang(name)"]
            LoadLanguage["loadLanguage(name)<br/>(WASM binary)"]
        end
        
        subgraph "ParseExecution"
            ParserParse["Parser.parse(content)"]
            QueryCaptures["Query.captures(rootNode)"]
            ParseStrategy["ParseStrategy.parseCapture()"]
        end
        
        subgraph "Strategies"
            TypeScriptParseStrategy["TypeScriptParseStrategy"]
            PythonParseStrategy["PythonParseStrategy"]
            GoParseStrategy["GoParseStrategy"]
            DefaultParseStrategy["DefaultParseStrategy"]
        end
    end
    
    CompressionFlag --> SourceCodeContent
    SourceCodeContent --> ParserParse
    FilePath --> GuessTheLang
    GuessTheLang --> PrepareLang
    PrepareLang --> LoadLanguage
    LoadLanguage --> ParserParse
    ParserParse --> QueryCaptures
    QueryCaptures --> ParseStrategy
    ParseStrategy --> TypeScriptParseStrategy
    ParseStrategy --> PythonParseStrategy
    ParseStrategy --> GoParseStrategy
    ParseStrategy --> DefaultParseStrategy
    
    TypeScriptParseStrategy --> CompressedOutput["CompressedOutput<br/>(Signatures only)"]
```

**Diagram: Tree-sitter Compression Pipeline**

Sources: [website/client/src/en/guide/index.md:80-80](), [src/cli/cliRun.ts:115-117](), [src/config/configSchema.ts:79-79]()

## Agent Skills Generation

The `--skill-generate` CLI option produces Claude Agent Skills packages [src/cli/actions/defaultAction.ts:113-129]().

- **Tech Stack Detection**: Identifies frameworks and libraries automatically.
- **Skill Name Generation**: Computes default names from directory paths or remote URLs [src/cli/actions/defaultAction.ts:115-118]().
- **Interactive Prompts**: Resolves output locations via `promptSkillLocation` and `resolveAndPrepareSkillDir` [src/cli/actions/defaultAction.ts:124-128]().
- **Project Context**: Applies custom descriptions via `--skill-project-name` [src/cli/actions/defaultAction.ts:100-102]().
- **Force Overwrite**: Skips confirmation prompts when `--force` is provided [src/cli/actions/defaultAction.ts:97-99]().

Sources: [src/cli/actions/defaultAction.ts:92-129](), [src/cli/actions/remoteAction.ts:127-162](), [src/cli/types.ts:70-76]()

---

# Page: Distribution Channels

# Distribution Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/mcp-registry-publish.yml](.github/workflows/mcp-registry-publish.yml)
- [Dockerfile](Dockerfile)
- [LICENSE](LICENSE)
- [browser/package-lock.json](browser/package-lock.json)
- [browser/package.json](browser/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server.json](server.json)
- [src/core/treeSitter/queries/queryCSharp.ts](src/core/treeSitter/queries/queryCSharp.ts)
- [src/core/treeSitter/queries/queryTypescript.ts](src/core/treeSitter/queries/queryTypescript.ts)
- [tests/mcp/serverJson.test.ts](tests/mcp/serverJson.test.ts)
- [website/client/package-lock.json](website/client/package-lock.json)
- [website/client/package.json](website/client/package.json)
- [website/server/package-lock.json](website/server/package-lock.json)
- [website/server/package.json](website/server/package.json)

</details>



## Purpose and Scope

This document describes the various distribution channels through which Repomix is made available to users. Repomix provides multiple deployment options to accommodate different use cases and integration scenarios, from command-line automation and CI/CD pipelines to web-based experimentation, Model Context Protocol (MCP) integrations, and browser-integrated workflows.

For information about the core packaging functionality that powers these channels, see [Core Packager System](3.1). For details on the web platform implementation specifically, see [Website Platform](4). For MCP-specific tools and capabilities, see [7. MCP Tools and Prompts](7).

Sources: [package.json:1-130](), [Dockerfile:1-25](), [server.json:1-41]()

---

## Distribution Architecture Overview

Repomix employs a multi-channel distribution strategy where a single core library powers multiple user-facing interfaces. The system is published through several primary channels, each optimized for specific deployment contexts and user workflows.

### High-Level Distribution Model and Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CoreEngine["Core Library Engine"]
        CLI_Dist["CLI Binaries"]
        ContainerDist["Container Image"]
        MCPDist["MCP Registry Metadata"]
    end

    subgraph "CodeEntitySpace"
        PkgJson["package.json"]
        BinEntry["bin/repomix.cjs"]
        DockerFile["Dockerfile"]
        ServerJson["server.json"]
        WebPkg["website/server/package.json"]
        BrowserPkg["browser/package.json"]
    end

    CoreEngine --> PkgJson
    CLI_Dist --> BinEntry
    ContainerDist --> DockerFile
    MCPDist --> ServerJson
    
    PkgJson --> BinEntry
    DockerFile -->|"npm ci && npm link"| BinEntry
    ServerJson -->|"mcpName mapping"| PkgJson
```

Sources: [package.json:20-22](), [Dockerfile:1-25](), [server.json:1-41](), [website/server/package.json:24](), [browser/package.json:3-4]()

---

## npm Package Distribution

Repomix is primarily distributed via the npm registry as a standard Node.js package. The package is configured as an ES module and exposes a command-line interface.

### Package Configuration
*   **CLI Entrypoint**: The `bin` field points to `./bin/repomix.cjs` [package.json:21]().
*   **Engines**: The package requires Node.js >= 22.0.0 [package.json:127-130]().
*   **Build Process**: The build script `rimraf lib && tsc -p tsconfig.build.json` compiles TypeScript source into the `lib/` directory [package.json:24]().
*   **Published Files**: Only `lib/`, `bin/`, `README.md`, and `LICENSE` are included in the published package [package.json:73-78]().

### Runtime Compatibility
The package is built to run on modern JavaScript environments:
*   **Node.js**: Explicitly requires version 22 or higher [package.json:128]().
*   **Bun**: Supported via `build-bun` and `time-bun` scripts [package.json:25-37]().
*   **Dependencies**: Key dependencies include `commander` for CLI parsing [package.json:88](), `tinypool` for worker management [package.json:105](), and `valibot` for validation [package.json:106]().

Sources: [package.json:20-131](), [package-lock.json:6-65]()

---

## Homebrew Distribution

For macOS and Linux users, Repomix is available via Homebrew. The distribution is automated to ensure the formula remains synchronized with npm releases. The project maintains compatibility with standard Unix-like environments, relying on system-level `git` for remote repository processing.

Sources: [package.json:1-131]()

---

## Docker Container Distribution

Repomix is packaged as a Docker image, providing a portable environment with all necessary dependencies pre-installed.

### CLI Docker Environment
The main `Dockerfile` provides a production-ready environment based on `node:22-slim` [Dockerfile:1]().

| Step | Implementation | Source |
|------|----------------|--------|
| OS Dependencies | `apt-get install git ca-certificates` | [Dockerfile:3-6]() |
| Build Process | `npm ci && npm link` | [Dockerfile:14-15]() |
| Optimization | `npm prune --omit=dev` | [Dockerfile:16]() |
| Entrypoint | `ENTRYPOINT ["repomix"]` | [Dockerfile:25]() |

### Website Server Docker Environment
The website server uses a specialized setup utilizing a multi-stage build to bundle server code.

*   **Bundling**: The `node --run bundle` command executes bundling scripts [website/server/package.json:8]().
*   **Runtime Dependencies**: `tinypool` is explicitly utilized as it spawns worker threads using file paths [website/server/package-lock.json:40-50]().

Sources: [Dockerfile:1-25](), [website/server/package.json:1-38](), [website/server/package-lock.json:40-50]()

---

## GitHub Actions Distribution

Repomix is available as a GitHub Action, allowing users to integrate codebase packing directly into their CI/CD workflows.

### Action Parameters and Data Flow

```mermaid
graph LR
    subgraph "ActionInputs"
        In_Dirs["directories"]
        In_Inc["include"]
        In_Ign["ignore"]
        In_Out["output"]
        In_Style["style"]
    end

    subgraph "ExecutionLogic"
        Setup["actions/setup-node"]
        Install["npm install -g repomix"]
        Exec["repomix CLI Execution"]
    end

    subgraph "ActionOutputs"
        Out_File["output_file"]
    end

    In_Dirs --> Exec
    In_Inc --> Exec
    In_Ign --> Exec
    In_Out --> Exec
    In_Style --> Exec
    Setup --> Install
    Install --> Exec
    Exec --> Out_File
```

Sources: [.github/actions/repomix/action.yml:1-117]()

---

## MCP Registry Distribution & Code Validation

Repomix publishes its Model Context Protocol (MCP) server metadata via `server.json` to the official MCP Registry (`https://registry.modelcontextprotocol.io/`) [.github/workflows/mcp-registry-publish.yml:3-6]().

### MCP Publishing Workflow and Code Entity Bridge

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PublishWorkflow["MCP Registry Publish Workflow"]
        ServerMetadata["Server Metadata JSON"]
        TestVerification["Test Verification Suite"]
    end

    subgraph "CodeEntitySpace"
        WorkflowFile[".github/workflows/mcp-registry-publish.yml"]
        ServerJsonFile["server.json"]
        TestFile["tests/mcp/serverJson.test.ts"]
        CliSource["src/cli/cliRun.ts"]
        PkgJson["package.json"]
    end

    PublishWorkflow --> WorkflowFile
    ServerMetadata --> ServerJsonFile
    TestVerification --> TestFile
    
    WorkflowFile -->|"reads mcpName"| PkgJson
    TestFile -->|"getDeclaredCliFlags()"| CliSource
    TestFile -->|"validates structure"| ServerJsonFile
```

*   **Metadata Validation**: The `mcp-publisher` tool validates `server.json` against the registry schema [.github/workflows/mcp-registry-publish.yml:47-59]().
*   **Ownership Verification**: The registry checks that `mcpName` in `package.json` matches `name` in `server.json` [tests/mcp/serverJson.test.ts:43-45](), and verifies ownership against npm [.github/workflows/mcp-registry-publish.yml:65-99]().
*   **OIDC Publishing**: Uses GitHub OIDC authentication (`id-token: write`) to securely publish the server entry [.github/workflows/mcp-registry-publish.yml:23-28]().
*   **Code Entity Validation**: Integrity between CLI flags defined in `src/cli/cliRun.ts` and `server.json` is verified via `tests/mcp/serverJson.test.ts` [tests/mcp/serverJson.test.ts:19-74]().

Sources: [server.json:1-41](), [.github/workflows/mcp-registry-publish.yml:1-146](), [tests/mcp/serverJson.test.ts:1-98](), [src/cli/cliRun.ts:1-100]()

---

## Browser Extension Distribution

The Repomix browser extension is built using the **WXT** framework [browser/package.json:43](). It provides a one-click "Repomix" button on GitHub repositories.

### Extension Build Targets
The extension is distributed for multiple browsers. The build process targets:
*   **Chrome**: Built using `wxt build -b chrome` [browser/package.json:10]().
*   **Firefox**: Built using `wxt build -b firefox` [browser/package.json:11]().
*   **Edge**: Built using `wxt build -b edge` [browser/package.json:12]().

The extension project includes a `generate-icons` script using `sharp` to produce required browser assets [browser/package.json:18, 39]().

Sources: [browser/package.json:1-48](), [browser/package-lock.json:1-22]()

---

## Website Platform Distribution

Repomix is distributed as a web service consisting of a Vue.js client and a Hono-based server.

### Server Implementation
The server (`website/server`) utilizes the Hono framework [website/server/package.json:22]() and integrates the Repomix core library [website/server/package.json:24]().

*   **Client**: Built with Vue 3 and VitePress for documentation [website/client/package.json:12-27]().
*   **Server**: Built with Hono, using `@hono/node-server` for execution [website/server/package.json:18, 22]().
*   **Deployment**: Deployment to Google Cloud Run is managed via `gcloud builds` [website/server/package.json:15]().

Sources: [website/server/package.json:1-38](), [website/client/package.json:1-28]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/package-lock.json](browser/package-lock.json)
- [browser/package.json](browser/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/cli/cliSpinner.ts](src/cli/cliSpinner.ts)
- [src/index.ts](src/index.ts)
- [src/shared/logger.ts](src/shared/logger.ts)
- [tests/cli/actions/initAction.test.ts](tests/cli/actions/initAction.test.ts)
- [tests/cli/cliSpinner.test.ts](tests/cli/cliSpinner.test.ts)
- [tests/core/treeSitter/parseFile.css.test.ts](tests/core/treeSitter/parseFile.css.test.ts)
- [website/client/package-lock.json](website/client/package-lock.json)
- [website/client/package.json](website/client/package.json)
- [website/server/package-lock.json](website/server/package-lock.json)
- [website/server/package.json](website/server/package.json)

</details>



This document describes the organization of the Repomix repository, detailing the monorepo structure, core CLI package, website components (client and server), and the browser extension package. For information about the core processing pipeline and system architecture, see [System Architecture Overview](1.5).

## Repository Layout Overview

The Repomix repository is organized as a monorepo containing three independently buildable packages: the main CLI package (root), a browser extension, and a website with client and server packages.

**Top-Level Directory Structure:**

| Directory | Purpose | Package Manager | Build Output |
|-----------|---------|-----------------|--------------|
| `src/` | Core library and CLI source (TypeScript) | npm (root) [package.json:1-131]() | `lib/` [package.json:24-24]() |
| `tests/` | Unit and integration tests mirroring `src/` structure | npm (root) [package.json:1-131]() | Not compiled |
| `bin/` | CLI entry point `repomix.cjs` [package.json:21-21]() | npm (root) [package.json:1-131]() | Shipped as-is |
| `browser/` | Browser extension (WXT framework) [browser/package.json:43-43]() | npm (isolated) [browser/package.json:1-48]() | `browser/.output/` |
| `website/client/` | VitePress documentation site (Vue 3) [website/client/package.json:24-24]() | npm (isolated) [website/client/package.json:1-28]() | `website/client/.vitepress/dist/` |
| `website/server/` | Hono API server for remote packing [website/server/package.json:13-13]() | npm (isolated) [website/server/package.json:1-38]() | `website/server/dist/` |
| `lib/` | Compiled JavaScript from `src/` (generated) | N/A | Output directory [package.json:24-24]() |

**Package Relationships:**
- The root package (`package.json`) defines `repomix` as a library (`main: "./lib/index.js"`) and a CLI tool (`bin: "./bin/repomix.cjs"`) [package.json:6-21]().
- The website server depends on the root Repomix package via `github:yamadashy/repomix#main` [website/server/package.json:24-24]().
- The browser extension and website client operate as isolated packages with their own dependency graphs [browser/package.json:1-48](), [website/client/package.json:1-28]().

Sources: [package.json:1-131](), [website/server/package.json:1-38](), [browser/package.json:1-48](), [website/client/package.json:1-28]()

---

## Main Package Architecture

The root `repomix` package exposes core components through `src/index.ts` [src/index.ts:1-73]() and handles execution paths via CLI entry points and actions [src/index.ts:49-65]().

Title: Main Package Structure and Build Flow
```mermaid
graph TB
    subgraph "SourceCode"
        CLI["src/cli/cliRun.ts"]
        Config["src/config/configLoad.ts"]
        Core["src/core/packager.ts"]
        Shared["src/shared/logger.ts"]
        Index["src/index.ts"]
    end
    
    subgraph "BuildOutput"
        LibIndex["lib/index.js"]
        LibCLI["lib/cli/"]
    end
    
    subgraph "Distribution"
        BinScript["bin/repomix.cjs"]
        PackageJson["package.json"]
    end
    
    CLI -->|"compiles to"| LibCLI
    Config -->|"compiles to"| LibIndex
    Core -->|"compiles to"| LibIndex
    Shared -->|"compiles to"| LibIndex
    Index -->|"compiles to"| LibIndex
    
    LibIndex -->|"exposed via"| PackageJson
    BinScript -->|"referenced by"| PackageJson
```

Sources: [src/index.ts:1-73](), [package.json:1-131]()

### Source Directory Breakdown

- **`src/cli/`**: Contains command handlers (`initAction.ts`, `defaultAction.ts`, `remoteAction.ts`), option parsing, and UI utilities such as the `Spinner` class in `src/cli/cliSpinner.ts` [src/cli/cliSpinner.ts:4-42]() powered by `picospinner` [src/cli/cliSpinner.ts:1-1](). The `Spinner` class manages console feedback, suppressing output in quiet, verbose, or stdout modes [src/cli/cliSpinner.ts:7-11]().
- **`src/config/`**: Manages configuration loading, schema validation with Zod/Valibot, and loading via `jiti` [package.json:80-108]().
- **`src/core/`**: Houses core subsystems including file collection, Git integration, tree-sitter compression, security scanning, token metrics, and MCP server handling [src/index.ts:4-33]().
- **`src/shared/`**: Provides logging implementations (`RepomixLogger` in `src/shared/logger.ts`) [src/shared/logger.ts:15-87]() and global type definitions [src/shared/logger.ts:13-13](). The `RepomixLogger` supports various log levels from `SILENT` to `DEBUG` [src/shared/logger.ts:5-11]() and can be configured via `setLogLevel` [src/shared/logger.ts:91-93]() or `setLogLevelByWorkerData` [src/shared/logger.ts:109-127]().

Sources: [src/index.ts:1-73](), [src/cli/cliSpinner.ts:1-42](), [src/shared/logger.ts:1-127](), [package.json:1-131]()

---

## Build System and Output Artifacts

The compilation script processes TypeScript files using `tsconfig.build.json` to generate clean `lib/` artifacts [package.json:23-24]().

**Build Commands:**
- `npm run build`: Executes `rimraf lib && tsc -p tsconfig.build.json` [package.json:24-24]().
- Library Entry Point: `lib/index.js` with type definitions at `lib/index.d.ts` [package.json:6-7]().
- Executable Binary: `bin/repomix.cjs` [package.json:21-21]().

**Published Files Array:**
The `files` property in `package.json` restricts npm publication contents to:
- `lib/` [package.json:74-74]()
- `bin/` [package.json:75-75]()
- `README.md` [package.json:76-76]()
- `LICENSE` [package.json:77-77]()

Sources: [package.json:1-131]()

---

## Sub-Package Structures

### Browser Extension Package

Located in `browser/`, the extension integrates directly with GitHub via the WXT framework [browser/package.json:43-43]().
- Build Targets: Chrome, Firefox, Edge via `wxt build -b <browser>` [browser/package.json:10-12]().
- Testing: Vitest with JSDOM [browser/package.json:38-42]().

Sources: [browser/package.json:1-48]()

### Website Client Package

Located in `website/client/`, the client implements a VitePress documentation system [website/client/package.json:24-24]() combined with an interactive Vue.js app.
- Key Libraries: `lucide-vue-next`, `vue3-ace-editor`, and `fflate` [website/client/package.json:13-16]().

Sources: [website/client/package.json:1-28]()

### Website Server Package

Located in `website/server/`, this Hono-based HTTP server exposes endpoints for remote repository packing [website/server/package.json:13-13]().
- Adapters: `@hono/node-server` [website/server/package.json:9-9]().
- Deployment: Google Cloud Run via `cloudbuild.yaml` [website/server/package.json:15-15]().

Sources: [website/server/package.json:1-38]()

---

## Interface to Code Entity Mapping

Title: Interface to Code Entity Mapping
```mermaid
graph TB
    subgraph "UserInterfaces"
        CLIUser["Command Line Interface"]
        LibUser["Node.js Library API"]
        BrowserUser["Browser Extension"]
        WebUser["Website Try-It"]
    end
    
    subgraph "EntryPointFiles"
        BinFile["bin/repomix.cjs"]
        LibIndex["src/index.ts"]
        BrowserEntry["browser/"]
        WebServerIndex["website/server/src/index.ts"]
    end
    
    subgraph "CoreProcessing"
        CLIRun["src/cli/cliRun.ts::runCli"]
        PackFunction["src/core/packager.ts::pack"]
    end
    
    CLIUser -->|"invokes"| BinFile
    LibUser -->|"imports"| LibIndex
    BrowserUser -->|"calls extension API"| BrowserEntry
    WebUser -->|"requests"| WebServerIndex
    
    BinFile -->|"executes"| CLIRun
    BinFile -->|"calls pack"| PackFunction
    LibIndex -->|"exports"| PackFunction
    WebServerIndex -->|"invokes"| PackFunction
    CLIRun -->|"triggers"| PackFunction
```

Sources: [package.json:5-21](), [src/index.ts:4-5](), [website/server/package.json:6-13]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/cliSpinner.ts](src/cli/cliSpinner.ts)
- [src/core/metrics/calculateMetrics.ts](src/core/metrics/calculateMetrics.ts)
- [src/core/output/outputGeneratorTypes.ts](src/core/output/outputGeneratorTypes.ts)
- [src/core/packager.ts](src/core/packager.ts)
- [src/index.ts](src/index.ts)
- [src/shared/logger.ts](src/shared/logger.ts)
- [tests/cli/actions/initAction.test.ts](tests/cli/actions/initAction.test.ts)
- [tests/cli/cliSpinner.test.ts](tests/cli/cliSpinner.test.ts)
- [tests/core/metrics/calculateMetrics.test.ts](tests/core/metrics/calculateMetrics.test.ts)
- [tests/core/metrics/diffTokenCount.test.ts](tests/core/metrics/diffTokenCount.test.ts)
- [tests/core/output/diffsInOutput.test.ts](tests/core/output/diffsInOutput.test.ts)
- [tests/core/output/outputGenerateDiffs.test.ts](tests/core/output/outputGenerateDiffs.test.ts)
- [tests/core/packager.test.ts](tests/core/packager.test.ts)
- [tests/core/packager/diffsFunctionality.test.ts](tests/core/packager/diffsFunctionality.test.ts)
- [tests/core/treeSitter/parseFile.css.test.ts](tests/core/treeSitter/parseFile.css.test.ts)
- [tests/integration-tests/packager.test.ts](tests/integration-tests/packager.test.ts)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of Repomix's system design, describing how the major components interact to transform repositories into AI-friendly output files. It covers the three-tier architecture (CLI, Website, Browser Extension), the core packager engine, worker-based concurrency model, website streaming API, and deployment infrastructure.

Sources: [src/core/packager.ts:76-83]()

## Three-Tier Architecture

Repomix consists of three user-facing interfaces that all feed into the same core engine. The CLI is the primary local interface, while the Website and Browser Extension provide cloud-based or interactive alternatives.

Title: "High-Level System Architecture"
```mermaid
graph TB
    subgraph "User_Interfaces"
        CLI["CLI Tool bin/repomix.cjs"]
        WebClient["Website Client website/client"]
        BrowserExt["Browser Extension browser"]
    end
    
    subgraph "Entry_Points"
        CliRun["run() src/cli/cliRun.ts"]
        DefaultAction["runDefaultAction() src/cli/actions/defaultAction.ts"]
        RemoteAction["runRemoteAction() src/cli/actions/remoteAction.ts"]
        WebServer["Hono Server website/server/src/index.ts"]
    end
    
    subgraph "Core_Engine"
        PackFunc["pack() src/core/packager.ts"]
        SearchFiles["searchFiles() src/core/file/fileSearch.ts"]
        CollectFiles["collectFiles() src/core/file/fileCollect.ts"]
        ProcessFiles["processFiles() src/core/file/fileProcess.ts"]
        ValidateSafety["validateFileSafety() src/core/security/validateFileSafety.ts"]
        ProduceOutput["produceOutput() src/core/packager/produceOutput.ts"]
        CalcMetrics["calculateMetrics() src/core/metrics/calculateMetrics.ts"]
    end
    
    subgraph "Configuration"
        LoadConfig["loadFileConfig() src/config/configLoad.ts"]
        MergeConfigs["mergeConfigs() src/config/configLoad.ts"]
    end
    
    CLI --> CliRun
    WebClient --> WebServer
    BrowserExt -.-> WebServer
    
    CliRun --> DefaultAction
    CliRun --> RemoteAction
    RemoteAction --> DefaultAction
    WebServer --> PackFunc
    
    DefaultAction --> LoadConfig
    DefaultAction --> MergeConfigs
    DefaultAction --> PackFunc
    
    PackFunc --> SearchFiles
    PackFunc --> CollectFiles
    PackFunc --> ProcessFiles
    PackFunc --> ValidateSafety
    PackFunc --> ProduceOutput
    PackFunc --> CalcMetrics
```

Sources: [src/core/packager.ts:76-83](), [src/index.ts:51-64]()

## Core Packager Pipeline

The central `pack` function orchestrates a multi-phase pipeline [src/core/packager.ts:76-83](). A notable performance feature is the pre-initialization of the metrics worker pool to overlap `gpt-tokenizer` loading with subsequent pipeline stages like security checks and file processing [src/core/metrics/calculateMetrics.ts:79-99]().

Title: "Core Packager Pipeline (Natural Language to Code Entity Space)"
```mermaid
graph LR
    subgraph "Phase_1_Discovery"
        P1Start["searchFiles() src/core/file/fileSearch.ts"]
        P1Sort["sortPaths() src/core/file/filePathSort.ts"]
        P1Collect["collectFiles() src/core/file/fileCollect.ts"]
    end
    
    subgraph "Phase_2_Git_Integration"
        P2Diffs["getGitDiffs() src/core/git/gitDiffHandle.ts"]
        P2Logs["getGitLogs() src/core/git/gitLogHandle.ts"]
    end
    
    subgraph "Phase_3_Security"
        P3Validate["validateFileSafety() src/core/security/validateFileSafety.ts"]
    end
    
    subgraph "Phase_4_Processing"
        P4Process["processFiles() src/core/file/fileProcess.ts"]
        P4Apply["applyFileProcessors() src/core/file/fileProcessorRun.ts"]
    end
    
    subgraph "Phase_5_Output"
        P5Produce["produceOutput() src/core/packager/produceOutput.ts"]
        P5Skill["packSkill() src/core/skill/packSkill.ts"]
    end
    
    subgraph "Phase_6_Metrics"
        P6Calc["calculateMetrics() src/core/metrics/calculateMetrics.ts"]
    end
    
    P1Start --> P1Sort
    P1Sort --> P1Collect
    P1Collect --> P2Diffs
    P1Collect --> P2Logs
    P1Collect --> P4Apply
    P4Apply --> P3Validate
    P3Validate --> P4Process
    P4Process --> P5Produce
    P5Produce --> P5Skill
    P5Produce --> P6Calc
```

Sources: [src/core/packager.ts:42-63](), [src/core/packager.ts:91-200](), [src/core/metrics/calculateMetrics.ts:149-157]()

## Component Breakdown

### User Interface Layer

| Component | Technology | Entry Point | Purpose |
|-----------|------------|-------------|---------|
| CLI | Node.js + Commander.js | `bin/repomix.cjs` | Primary command-line interface for local execution. |
| Website Client | Vue.js + VitePress | `website/client/` | Browser-based interface for interactive packing. |
| Website Server | Hono + Node.js | `website/server/src/index.ts` | API backend for website, handles streaming and security guards. |
| Browser Extension | WXT Framework | `browser/` | Adds a Repomix button to GitHub repositories. |

Sources: [src/index.ts:51-64]()

### Core Engine Components

The core engine is organized around the central `pack` function and its dependency object [src/core/packager.ts:42-63]():

| Component | Module | Key Functions | Description |
|-----------|--------|---------------|-------------|
| File Search | `src/core/file/fileSearch.ts` | `searchFiles()` | Glob pattern matching and file filtering [src/core/packager.ts:43-43](). |
| File Collection | `src/core/file/fileCollect.ts` | `collectFiles()` | Reads file contents from disk with concurrency control [src/core/packager.ts:44-44](). |
| File Processing | `src/core/file/fileProcess.ts` | `processFiles()` | Comment removal, tree-sitter compression, and transforms [src/core/packager.ts:46-46](). |
| Security Validation | `src/core/security/validateFileSafety.ts` | `validateFileSafety()` | Orchestrates secret scanning via validation utilities [src/core/packager.ts:47-47](). |
| Output Generation | `src/core/packager/produceOutput.ts` | `produceOutput()` | Renders the final output file [src/core/packager.ts:48-48](). |
| Metrics Calculation | `src/core/metrics/calculateMetrics.ts` | `calculateMetrics()` | Token counting with Tiktoken across multiple threads [src/core/metrics/calculateMetrics.ts:149-157](). |
| Agent Skills | `src/core/skill/packSkill.ts` | `packSkill()` | Generates Claude Agent Skills directories [src/core/packager.ts:59-62](). |

Sources: [src/core/packager.ts:42-63](), [src/core/metrics/calculateMetrics.ts:149-157]()

## Worker Concurrency and Website API Streaming

The system leverages worker threads for CPU-intensive tasks like token counting and security scanning via `tinypool` [src/core/metrics/calculateMetrics.ts:79-88](). Additionally, the website server implements streaming responses to pass progress and results back to clients [src/core/packager.ts:76-83]().

Title: "Internal Concurrency and Website API Streaming (Code Entity Space)"
```mermaid
graph TB
    subgraph "Worker_Pool_Management"
        Tinypool["Tinypool package.json"]
        WorkerTypes["Worker Types: fileProcess, securityCheck, calculateMetrics"]
    end
    
    subgraph "Resource_Management"
        Runner["initTaskRunner() src/shared/processConcurrency.ts"]
        PoolSize["getWorkerThreadCount() src/shared/processConcurrency.ts"]
    end
    
    subgraph "Task_Dispatchers"
        MetricsRunner["createMetricsTaskRunner() src/core/metrics/calculateMetrics.ts"]
    end

    subgraph "Website_API_Streaming"
        HonoServer["Hono Server website/server/src/index.ts"]
    end

    Runner --> Tinypool
    Runner --> PoolSize
    MetricsRunner --> Runner
    Runner --> WorkerTypes
    HonoServer --> MetricsRunner
```

Sources: [src/core/metrics/calculateMetrics.ts:79-99](), [src/shared/processConcurrency.ts:3-6]()

## Performance Optimizations

1. **Parallel Execution**: Git operations (`getGitDiffs`, `getGitLogs`) run in parallel with file collection to maximize I/O and CPU utilization [src/core/packager.ts:14-15]().
2. **Worker Warmup**: The metrics task runner warms up worker threads by triggering `gpt-tokenizer` initialization during the early stages of the pipeline to hide module loading latency [src/core/metrics/calculateMetrics.ts:79-99]().
3. **Fast Path Metrics**: A "Fast path" exists for output tokenization that reuses per-file token counts plus a cheap tokenization of the output "wrapper" via `extractOutputWrapper` instead of re-tokenizing the entire output [src/core/metrics/calculateMetrics.ts:121-140](), [src/core/metrics/calculateMetrics.ts:142-147]().
4. **Token Count Cache**: Background loading of token count caches starts early to overlap with search operations [src/core/packager.ts:91-96]().
5. **Git Prefetch**: Sorting data based on git change frequency is prefetched early via `prefetchSortData` [src/core/packager.ts:98-101]().
6. **Smart Warmup**: The system detects if a repository has been seen before using `tokenCountCacheSeenMarkerExistsSync` to decide between "cold" (full) or "warm" (minimal) worker warmup [src/core/metrics/calculateMetrics.ts:91-92]().
7. **Selective Loading**: Heavy modules like `packSkill` are lazy-loaded to keep startup times fast for common use cases [src/core/packager.ts:56-62]().

Sources: [src/core/packager.ts:14-15](), [src/core/metrics/calculateMetrics.ts:79-99](), [src/core/metrics/calculateMetrics.ts:121-147](), [src/core/packager.ts:91-96](), [src/core/packager.ts:98-101](), [src/core/metrics/calculateMetrics.ts:91-92](), [src/core/packager.ts:56-62]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/client/src/de/guide/index.md](website/client/src/de/guide/index.md)
- [website/client/src/de/guide/usage.md](website/client/src/de/guide/usage.md)
- [website/client/src/en/guide/index.md](website/client/src/en/guide/index.md)
- [website/client/src/en/guide/usage.md](website/client/src/en/guide/usage.md)
- [website/client/src/es/guide/index.md](website/client/src/es/guide/index.md)
- [website/client/src/es/guide/usage.md](website/client/src/es/guide/usage.md)
- [website/client/src/fr/guide/index.md](website/client/src/fr/guide/index.md)
- [website/client/src/fr/guide/usage.md](website/client/src/fr/guide/usage.md)
- [website/client/src/hi/guide/index.md](website/client/src/hi/guide/index.md)
- [website/client/src/hi/guide/usage.md](website/client/src/hi/guide/usage.md)
- [website/client/src/id/guide/index.md](website/client/src/id/guide/index.md)
- [website/client/src/id/guide/usage.md](website/client/src/id/guide/usage.md)
- [website/client/src/ja/guide/index.md](website/client/src/ja/guide/index.md)
- [website/client/src/ja/guide/usage.md](website/client/src/ja/guide/usage.md)
- [website/client/src/ko/guide/index.md](website/client/src/ko/guide/index.md)
- [website/client/src/ko/guide/usage.md](website/client/src/ko/guide/usage.md)
- [website/client/src/pt-br/guide/index.md](website/client/src/pt-br/guide/index.md)
- [website/client/src/pt-br/guide/usage.md](website/client/src/pt-br/guide/usage.md)
- [website/client/src/vi/guide/index.md](website/client/src/vi/guide/index.md)
- [website/client/src/vi/guide/usage.md](website/client/src/vi/guide/usage.md)
- [website/client/src/zh-cn/guide/index.md](website/client/src/zh-cn/guide/index.md)
- [website/client/src/zh-cn/guide/usage.md](website/client/src/zh-cn/guide/usage.md)
- [website/client/src/zh-tw/guide/index.md](website/client/src/zh-tw/guide/index.md)
- [website/client/src/zh-tw/guide/usage.md](website/client/src/zh-tw/guide/usage.md)

</details>



This document serves as the high-level parent guide for end users on how to operate Repomix to pack codebases into AI-friendly formats. It outlines the core subsystems and points to dedicated child pages for deep technical dives into individual features.

**Scope**: This page introduces the Command Line Interface, configuration hierarchy, output styles, remote repository fetching, Model Context Protocol (MCP) server mode, AI assistant integrations, file filtering, agent skill generation, and Claude Code plugins. For installation instructions, see [Installation and Setup](#1.1). For internal engine architectures, see [Architecture and Implementation](#3).

## Core Workflows and Entry Points

Repomix provides multiple entry points depending on whether you are analyzing a local directory, a remote GitHub repository, streaming file lists via standard input, or generating Claude Agent Skills. The execution flow coordinates configuration loading and engine packing routines [src/cli/actions/defaultAction.ts:38-77](), [src/cli/actions/remoteAction.ts:21-170]().

### Natural Language to Code Entity Mapping: Execution Pathways

The following diagram bridges user-facing execution modes to their corresponding internal TypeScript functions and modules in the codebase.

```mermaid
flowchart TD
    UserCmd["UserCommand"]
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        LC["LocalDirectoryPack"]
        RC["RemoteRepositoryPack"]
        SC["SkillGeneration"]
        IC["ConfigInitialization"]
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        RDA["runDefaultAction"]
        RRC["runRemoteAction"]
        PRK["pack"]
        LFC["loadFileConfig"]
        RIA["runInitAction"]
        RPS["resolveAndPrepareSkillDir"]
    end
    
    LC --> RDA
    RC --> RRC
    SC --> RPS
    IC --> RIA
    
    RDA --> LFC
    RDA --> PRK
    RRC --> RDA
    
    style UserCmd fill:none,stroke:#000,stroke-width:1px
    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/cli/actions/defaultAction.ts:38-176](), [src/cli/actions/remoteAction.ts:21-170](), [src/cli/actions/initAction.ts:1-50]()

### System Workflow Mapping: User Intent to Engine Execution

The second mapping diagram connects high-level user execution requests to concrete modules handling configuration merging, remote fetching, and core packaging logic.

```mermaid
flowchart TD
    UserReq["UserRequest"]
    
    subgraph UserIntentSpace ["User Intent Space"]
        CLIExec["CLIExecution"]
        RemoteExec["RemoteRepoFetch"]
        ConfigInit["ConfigInit"]
    end
    
    subgraph CodeEngineSpace ["Code Engine Space"]
        RunCli["cliRun"]
        DefAction["runDefaultAction"]
        RemAction["runRemoteAction"]
        LoadConf["loadFileConfig"]
        MergeConf["mergeConfigs"]
        PackEng["pack"]
    end
    
    UserReq --> CLIExec
    CLIExec --> RunCli
    RunCli --> DefAction
    RunCli --> RemAction
    
    DefAction --> LoadConf
    DefAction --> MergeConf
    DefAction --> PackEng
    RemAction --> DefAction
    
    style UserReq fill:none,stroke:#000,stroke-width:1px
    style UserIntentSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEngineSpace fill:none,stroke:#000,stroke-width:1px
```

Sources: [src/cli/cliRun.ts:51-216](), [src/cli/actions/defaultAction.ts:38-77]()

---

## 2.1. Command Line Interface

The Command Line Interface (CLI) is constructed using Commander.js and handles parsing options, displaying semantic suggestions for mistyped flags, and managing output options [src/cli/cliRun.ts:4-49](). Users can invoke Repomix directly via `repomix` or `npx repomix@latest` [website/client/src/en/guide/index.md:41-47]().

For detailed documentation on all available CLI flags, watch mode (`-w, --watch`), clipboard copying (`--copy`), stream input (`--stdin`), and execution examples, see [Command Line Interface](#2.1).

Sources: [src/cli/cliRun.ts:51-160](), [website/client/src/en/guide/index.md:41-47]()

---

## 2.2. Configuration System

Repomix supports file-based configuration using TypeScript, JavaScript, or JSON5 formats (`repomix.config.ts`, `repomix.config.js`, `repomix.config.json`) [src/config/configSchema.ts:58-120](). Configuration resolution follows a strict priority order: CLI options override local file configuration, which overrides global configuration and built-in defaults [src/cli/actions/defaultAction.ts:38-77]().

For details on schema validation via Valibot, custom file processors (`input.processors`), output patterns, and configuration merging, see [Configuration System](#2.2).

Sources: [src/config/configSchema.ts:58-172](), [src/cli/actions/defaultAction.ts:38-77]()

---

## 2.3. Output Formats and Styles

Repomix generates four distinct output formats: **XML** (default), **Markdown**, **JSON**, and **Plain text** [src/config/configSchema.ts:6-19](). Users can customize how file paths are displayed (`--output-file-path-style`), apply parsable escaping (`--parsable-style`), show line numbers, or split large outputs into multiple files using `--split-output` [website/client/src/en/guide/usage.md:33-47]().

For comprehensive formatting options, template structures, and size-based splitting rules, see [Output Formats and Styles](#2.3).

Sources: [src/cli/cliRun.ts:103-133](), [src/config/configSchema.ts:6-19](), [website/client/src/en/guide/usage.md:33-47]()

---

## 2.4. Remote Repository Processing

Remote repositories can be packed directly via URL or shorthand (e.g., `yamadashy/repomix`) using `--remote` [website/client/src/en/guide/usage.md:51-65](). Repomix checks for GitHub repository structure to download optimized archives via `downloadGitHubArchive()` or falls back to shallow cloning via Git [src/cli/actions/remoteAction.ts:21-170]().

For information regarding branch/tag selection, remote configuration trust prompts, and secure temporary directory cleanup, see [Remote Repository Processing](#2.4).

Sources: [src/cli/actions/remoteAction.ts:21-170](), [website/client/src/en/guide/usage.md:51-65]()

---

## 2.5. Model Context Protocol (MCP) Server Integration

Repomix includes a built-in Model Context Protocol server mode (`--mcp`) designed for direct communication with AI assistants [src/cli/types.ts:69](). This integration exposes tools such as `pack_codebase`, `pack_remote_repository`, `read_repomix_output`, and `grep_repomix_output`.

For complete tool schemas, lifecycle management of packed outputs, and prompt templates, see [MCP Server Integration](#2.5).

Sources: [src/cli/types.ts:69]()

---

## 2.6. Using Repomix with AI Assistants

Packed codebases generated by Repomix are tailored for Large Language Models such as Claude, ChatGPT, Gemini, and DeepSeek [website/client/src/en/guide/index.md:3-15](). Best practices involve leveraging `--compress` for Tree-sitter code reduction [website/client/src/en/guide/usage.md:113-122](), `--token-count-tree` for token distribution analysis [website/client/src/en/guide/usage.md:149-179](), and `--instruction-file-path` for injecting custom prompt directives [src/cli/cliRun.ts:79-127]().

For prompt engineering templates, token budgeting strategies, and context window optimization, see [Using Repomix with AI Assistants](#2.6).

Sources: [website/client/src/en/guide/index.md:3-15](), [src/cli/cliRun.ts:79-127](), [website/client/src/en/guide/usage.md:113-122](), [website/client/src/en/guide/usage.md:149-179]()

---

## 2.7. File Selection and Filtering

File inclusion and exclusion are controlled through `--include`, `--ignore`, `.gitignore` parsing, `.ignore`, and built-in default ignore patterns [src/config/configSchema.ts:102-109](), [website/client/src/en/guide/usage.md:22-31](). Additionally, the `--stdin` flag enables piping file lists from tools like `find`, `git ls-files`, `ripgrep`, or `fzf` directly into Repomix [website/client/src/en/guide/usage.md:67-104]().

For details on glob pattern matching precedence and custom exclusion rules, see [File Selection and Filtering](#2.7).

Sources: [src/config/configSchema.ts:102-109](), [website/client/src/en/guide/usage.md:22-104]()

---

## 2.8. Agent Skills Generation

The `--skill-generate` option compiles codebase summaries and documentation into structured Claude Agent Skills directories [src/cli/actions/defaultAction.ts:93-129](). This feature supports non-interactive output configuration via `--skill-output` and force-overwriting via `--force` [src/cli/actions/defaultAction.ts:93-129]().

For details on skill directory structures, tech stack detection, and filesystem output generation, see [Agent Skills Generation](#2.8).

Sources: [src/cli/actions/defaultAction.ts:93-129]()

---

## 2.9. Claude Code Plugins

Repomix provides official plugins (`repomix-mcp`, `repomix-commands`, `repomix-explorer`) installable via the plugin marketplace to integrate directly into Claude Code environments. These plugins enable interactive repository exploration and agent-driven packing workflows.

For installation procedures, tool definitions, and agentic workspace integration patterns, see [Claude Code Plugins](#2.9).

Sources: [src/cli/cliRun.ts:51-160]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/actions/defaultAction.ts](src/cli/actions/defaultAction.ts)
- [src/cli/actions/remoteAction.ts](src/cli/actions/remoteAction.ts)
- [src/cli/actions/watch/watchIgnore.ts](src/cli/actions/watch/watchIgnore.ts)
- [src/cli/actions/watchAction.ts](src/cli/actions/watchAction.ts)
- [src/cli/cliRun.ts](src/cli/cliRun.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/config/configSchema.ts](src/config/configSchema.ts)
- [src/shared/urlRedact.ts](src/shared/urlRedact.ts)
- [tests/cli/actions/defaultAction.test.ts](tests/cli/actions/defaultAction.test.ts)
- [tests/cli/actions/remoteAction.test.ts](tests/cli/actions/remoteAction.test.ts)
- [tests/cli/actions/watch/watchIgnore.test.ts](tests/cli/actions/watch/watchIgnore.test.ts)
- [tests/cli/actions/watchAction.test.ts](tests/cli/actions/watchAction.test.ts)
- [tests/cli/cliRun.test.ts](tests/cli/cliRun.test.ts)
- [tests/config/configSchema.test.ts](tests/config/configSchema.test.ts)
- [tests/shared/urlRedact.test.ts](tests/shared/urlRedact.test.ts)
- [website/client/src/de/guide/command-line-options.md](website/client/src/de/guide/command-line-options.md)
- [website/client/src/en/guide/command-line-options.md](website/client/src/en/guide/command-line-options.md)
- [website/client/src/es/guide/command-line-options.md](website/client/src/es/guide/command-line-options.md)
- [website/client/src/fr/guide/command-line-options.md](website/client/src/fr/guide/command-line-options.md)
- [website/client/src/hi/guide/command-line-options.md](website/client/src/hi/guide/command-line-options.md)
- [website/client/src/id/guide/command-line-options.md](website/client/src/id/guide/command-line-options.md)
- [website/client/src/ja/guide/command-line-options.md](website/client/src/ja/guide/command-line-options.md)
- [website/client/src/ko/guide/command-line-options.md](website/client/src/ko/guide/command-line-options.md)
- [website/client/src/pt-br/guide/command-line-options.md](website/client/src/pt-br/guide/command-line-options.md)
- [website/client/src/vi/guide/command-line-options.md](website/client/src/vi/guide/command-line-options.md)
- [website/client/src/zh-cn/guide/command-line-options.md](website/client/src/zh-cn/guide/command-line-options.md)
- [website/client/src/zh-tw/guide/command-line-options.md](website/client/src/zh-tw/guide/command-line-options.md)

</details>



This document describes Repomix's command-line interface, including the command structure, available options, option parsing logic, semantic suggestions, and execution flow. For configuration file settings and how CLI options override them, see [Configuration System](2.2). For output format details, see [Output Formats and Styles](2.3).

## Purpose and Architecture

The CLI serves as the primary interface for Repomix, built using `commander` for argument parsing and providing multiple execution modes. The CLI implementation is located in `[src/cli/cliRun.ts:1-160]()` and defines option groups organized by functional category. It includes semantic mapping for CLI suggestions, mapping conceptually related terms (e.g., `exclude`, `omit`) to valid options like `--ignore` `[src/cli/cliRun.ts:16-49]`.

### CLI Entry Point and Execution Flow

The `run()` function in `[src/cli/cliRun.ts:51-51]` initializes the Commander program, defines all flags, and sets up the action router. The `runCli()` function `[tests/cli/cliRun.test.ts:10-10]` is invoked to handle parsed options and dispatch to specific action handlers like `runDefaultAction()` `[src/cli/actions/defaultAction.ts:79-84]`, `runRemoteAction()` `[src/cli/actions/remoteAction.ts:21-35]`, or `runWatchAction()` `[src/cli/actions/watchAction.ts:58-63]`.

Title: CLI Execution Flow Bridge
```mermaid
graph TB
    User["User invokes CLI command"]
    
    Entry["run() function<br/>src/cli/cliRun.ts:51"]
    Program["Commander.js program instance<br/>src/cli/cliRun.ts:53"]
    
    ParseArgs["program.parseAsync()<br/>src/cli/cliRun.ts"]
    
    RunCli["runCli() dispatcher<br/>tests/cli/cliRun.test.ts:10"]
    
    LogLevel["Set log level<br/>verbose/quiet/stdout<br/>src/cli/cliRun.ts"]
    
    subgraph "Action Router"
        CheckMCP{"options.mcp?"}
        CheckVersion{"options.version?"}
        CheckInit{"options.init?"}
        CheckWatch{"options.watch?"}
        CheckRemote{"options.remote?"}
        CheckAutoRemote{"isExplicitRemoteUrl?"}
    end
    
    MCPAction["runMcpAction()<br/>src/cli/actions/mcpAction.ts"]
    VersionAction["runVersionAction()<br/>src/cli/actions/versionAction.ts"]
    InitAction["runInitAction()<br/>src/cli/actions/initAction.ts"]
    WatchAction["runWatchAction()<br/>src/cli/actions/watchAction.ts"]
    RemoteAction["runRemoteAction()<br/>src/cli/actions/remoteAction.ts"]
    DefaultAction["runDefaultAction()<br/>src/cli/actions/defaultAction.ts"]
    
    User --> Entry
    Entry --> Program
    Program --> ParseArgs
    ParseArgs --> RunCli
    
    RunCli --> LogLevel
    LogLevel --> CheckMCP
    
    CheckMCP -->|Yes| MCPAction
    CheckMCP -->|No| CheckVersion
    CheckVersion -->|Yes| VersionAction
    CheckVersion -->|No| CheckInit
    CheckInit -->|Yes| InitAction
    CheckInit -->|No| CheckWatch
    CheckWatch -->|Yes| WatchAction
    CheckWatch -->|No| CheckRemote
    CheckRemote -->|Yes| RemoteAction
    CheckRemote -->|No| CheckAutoRemote
    CheckAutoRemote -->|Yes| RemoteAction
    CheckAutoRemote -->|No| DefaultAction
```

Sources: `[src/cli/cliRun.ts:16-160]`, `[src/cli/actions/defaultAction.ts:79-84]`, `[tests/cli/cliRun.test.ts:10-10]`, `[src/cli/actions/watchAction.ts:58-63]`

### Type Definitions

All CLI options are defined in the `CliOptions` interface `[src/cli/types.ts:4-88]`, which extends Commander's `OptionValues`.

| Option Category | Key Options | Type |
|----------------|-------------|------|
| Basic | `version` | `boolean` |
| Output Control | `output`, `stdout`, `style`, `compress`, `splitOutput` | `string`, `boolean`, `RepomixOutputStyle`, `number` |
| Display Options | `verbose`, `quiet`, `copy`, `tokenCountTree` | `boolean`, `boolean \| number` |
| File Selection | `include`, `ignore`, `stdin` | `string`, `boolean` |
| Filtering Flags | `gitignore`, `dotIgnore`, `defaultPatterns` | `boolean` |
| Remote Repos | `remote`, `remoteBranch`, `remoteTrustConfig` | `string`, `boolean` |
| Configuration | `config`, `init`, `global` | `string`, `boolean` |
| Security | `securityCheck` | `boolean` |
| Git Integration | `gitSortByChanges`, `includeDiffs`, `includeLogs` | `boolean` |
| Agent Skills | `skillGenerate`, `skillOutput`, `force` | `string \| boolean`, `string`, `boolean` |
| Watch Mode | `watch` | `boolean` |

Sources: `[src/cli/types.ts:4-88]`

## Option Groups, Semantic Suggestions, and Commander.js Setup

### Option Group Registration and Suggestions

The CLI defines several option groups using `.optionsGroup()` `[src/cli/cliRun.ts:57-160]` to structure help documentation. Additionally, `semanticSuggestionMap` provides helpful error corrections when users input related terms (e.g., suggesting `--ignore` when a user types `--exclude`) `[src/cli/cliRun.ts:16-49]`.

Title: Commander.js Option Groups
```mermaid
graph TB
    subgraph "Commander.js Program"
        Program["program<br/>Commander instance"]
        
        BasicGroup["Basic Options<br/>--version"]
        IOGroup["CLI Input/Output<br/>--verbose, --quiet, --stdout, --stdin"]
        OutputGroup["Repomix Output<br/>--output, --style, --compress, --split-output"]
        FileGroup["File Selection<br/>--include, --ignore"]
        RemoteGroup["Remote Repository<br/>--remote, --remote-branch"]
        ConfigGroup["Configuration<br/>--config, --init"]
        SecurityGroup["Security<br/>--no-security-check"]
        TokenGroup["Token Count<br/>--token-count-encoding"]
        MCPGroup["MCP<br/>--mcp, --sandbox"]
        SkillGroup["Skill Generation<br/>--skill-generate, --skill-output"]
        WatchGroup["Watch Mode<br/>--watch"]
    end
    
    Program --> BasicGroup
    Program --> IOGroup
    Program --> OutputGroup
    Program --> FileGroup
    Program --> RemoteGroup
    Program --> ConfigGroup
    Program --> SecurityGroup
    Program --> TokenGroup
    Program --> MCPGroup
    Program --> SkillGroup
    Program --> WatchGroup
```

Sources: `[src/cli/cliRun.ts:16-160]`

### Option Conflict Management

Commander enforces mutually exclusive options using `.conflicts()` `[src/cli/cliRun.ts:65-74]`.

| Conflicting Pair | Reason |
|-----------------|--------|
| `--verbose` ↔ `--quiet` | Logging level cannot be both debug and silent `[src/cli/cliRun.ts:65-69]` |
| `--stdout` ↔ `--output` | Cannot write to both stdout and file simultaneously `[src/cli/cliRun.ts:70-75]` |

Additional conflicts and requirements are validated programmatically in `runDefaultAction()` `[src/cli/actions/defaultAction.ts:91-111]`. For example, `--skill-output`, `--force`, and `--skill-project-name` require `--skill-generate` to be present `[src/cli/actions/defaultAction.ts:94-102]`. Watch mode incompatibilities are validated in `runWatchAction()` `[src/cli/actions/watchAction.ts:82-101]`.

Sources: `[src/cli/cliRun.ts:65-75]`, `[src/cli/actions/defaultAction.ts:91-111]`, `[src/cli/actions/watchAction.ts:82-101]`

## Logging and Output Modes

### Log Level Configuration

The CLI supports log levels defined in `repomixLogLevels` `[src/shared/logger.ts:9]`. Log levels are set based on CLI flags.

Title: Log Level Selection Logic
```mermaid
graph LR
    CheckQuiet{"options.quiet?"}
    CheckVerbose{"options.verbose?"}
    CheckStdout{"options.stdout?"}
    
    SetSilent["logger.setLogLevel(SILENT)<br/>-1"]
    SetDebug["logger.setLogLevel(DEBUG)<br/>3"]
    SetInfo["logger.setLogLevel(INFO)<br/>2"]
    
    CheckQuiet -->|Yes| SetSilent
    CheckQuiet -->|No| CheckVerbose
    CheckVerbose -->|Yes| SetDebug
    CheckVerbose -->|No| CheckStdout
    CheckStdout -->|Yes| SetSilent
    CheckStdout -->|No| SetInfo
```

Sources: `[src/cli/cliRun.ts:1-160]`, `[src/shared/logger.ts:9-9]`

## CLI Option to Configuration Mapping

### Configuration Pipeline and buildCliConfig

The `buildMergedConfig()` function in `[src/cli/actions/defaultAction.ts:38-77]` orchestrates configuration creation by handling migrations via `runMigrationAction()` `[src/cli/actions/defaultAction.ts:47-49]`, loading configuration files via `loadFileConfig()` `[src/cli/actions/defaultAction.ts:58-61]`, building CLI options via `buildCliConfig()` `[src/cli/actions/defaultAction.ts:65]`, and merging them via `mergeConfigs()` `[src/cli/actions/defaultAction.ts:69]`.

Title: CLI Option Mapping and Configuration Pipeline
```mermaid
graph TB
    CliOptions["CliOptions<br/>Commander parsed values"]
    BuildCliConfig["buildCliConfig()<br/>src/cli/actions/defaultAction.ts:65"]
    LoadFileConfig["loadFileConfig()<br/>src/config/configLoad.ts:3"]
    MergeConfigs["mergeConfigs()<br/>src/config/configLoad.ts:3"]
    ConfigSchema["repomixConfigCliSchema<br/>src/config/configSchema.ts:10"]
    MergedConfig["RepomixConfigMerged<br/>src/config/configSchema.ts:7"]

    CliOptions --> BuildCliConfig
    BuildCliConfig -->|CliConfig| MergeConfigs
    LoadFileConfig -->|FileConfig| MergeConfigs
    ConfigSchema --> BuildCliConfig
    MergeConfigs --> MergedConfig
```

Sources: `[src/cli/actions/defaultAction.ts:38-77]`, `[src/config/configLoad.ts:3-3]`, `[src/config/configSchema.ts:1-12]`

### Commander.js Negation Flag Behavior

When a flag like `--no-gitignore` is used, Commander sets the value to `false`. The CLI respects configuration file values that might otherwise be overridden by Commander's default `true` state `[src/cli/actions/defaultAction.ts:38-77]`.

Sources: `[src/cli/actions/defaultAction.ts:38-77]`

## Action Execution Paths

### Default Action: Local Directory Processing

`runDefaultAction()` `[src/cli/actions/defaultAction.ts:79-84]` orchestrates the processing of local directories, managing configuration loading, stdin reading via `readFilePathsFromStdin()` `[src/cli/actions/defaultAction.ts:142-145]`, and execution of `pack()` `[src/core/packager.ts:14-14]`.

Title: Default Action Pipeline
```mermaid
graph TB
    RunDefault["runDefaultAction()<br/>src/cli/actions/defaultAction.ts:79"]
    
    BuildConfig["buildMergedConfig()<br/>src/cli/actions/defaultAction.ts:38"]
    Migration["runMigrationAction()<br/>Config file migration<br/>src/cli/actions/defaultAction.ts:47"]
    LoadConfig["loadFileConfig()<br/>Read repomix.config.*<br/>src/cli/actions/defaultAction.ts:58"]
    BuildCli["buildCliConfig()<br/>Parse CLI options<br/>src/cli/actions/defaultAction.ts:65"]
    MergeConfigs["mergeConfigs()<br/>Default + File + CLI<br/>src/cli/actions/defaultAction.ts:69"]
    
    HandleStdin["readFilePathsFromStdin()<br/>If --stdin flag<br/>src/cli/actions/defaultAction.ts:142"]
    
    PackCore["pack()<br/>Core packaging engine<br/>src/core/packager.ts:14"]
    
    RunDefault --> BuildConfig
    BuildConfig --> Migration
    Migration --> LoadConfig
    LoadConfig --> BuildCli
    BuildCli --> MergeConfigs
    MergeConfigs --> HandleStdin
    HandleStdin --> PackCore
```

Sources: `[src/cli/actions/defaultAction.ts:38-148]`, `[src/core/packager.ts:14-14]`

### Remote Repository Action

`runRemoteAction()` `[src/cli/actions/remoteAction.ts:21-35]` processes remote repositories by creating a temporary directory and fetching contents via archive download or shallow clone fallback, while handling configuration trust confirmation `[src/cli/actions/remoteAction.ts:107-121]`.

Title: Remote Repository Action Flow Bridge
```mermaid
graph TB
    RunRemote["runRemoteAction()<br/>src/cli/actions/remoteAction.ts:21"]
    
    CreateTemp["createTempDirectory()<br/>mkdtemp in tmpdir"]
    
    CheckArchive{"isArchiveDownloadSupported"}
    
    subgraph "Archive Download Path"
        DownloadArchive["downloadGitHubArchive()<br/>HTTP download"]
    end
    
    subgraph "Git Clone Fallback"
        ArchiveFail["Archive download failed"]
        GitClone["performGitClone()<br/>git clone --depth 1"]
    end
    
    TrustCheck["confirmRemoteConfigTrust()<br/>src/cli/actions/remoteAction.ts:114"]
    ProcessSkill["Skill generation setup<br/>If --skill-generate"]
    
    RunDefault2["runDefaultAction(tempDir)<br/>Process cloned repo"]
    
    CleanupFinal["cleanupTempDirectory()<br/>Remove temp dir"]
    
    RunRemote --> CreateTemp
    CreateTemp --> CheckArchive
    
    CheckArchive -->|Yes| DownloadArchive
    DownloadArchive -->|Success| TrustCheck
    DownloadArchive -->|Fail| ArchiveFail
    
    CheckArchive -->|No| GitClone
    ArchiveFail --> TrustCheck
    
    TrustCheck --> ProcessSkill
    ProcessSkill --> RunDefault2
    RunDefault2 --> CleanupFinal
```

Sources: `[src/cli/actions/remoteAction.ts:21-162]`

### Watch Mode Action

`runWatchAction()` `[src/cli/actions/watchAction.ts:58-63]` provides continuous feedback by monitoring the filesystem using `chokidar` `[src/cli/actions/watchAction.ts:31-34]`. It debounces rapid file changes (300ms) to ensure stability `[src/cli/actions/watchAction.ts:17-22, 137-163]`.

Title: Watch Mode Lifecycle
```mermaid
graph TB
    InitWatch["runWatchAction()<br/>src/cli/actions/watchAction.ts:58"]
    InitialPack["runPack()<br/>Initial repository pack<br/>src/cli/actions/watchAction.ts:36"]
    
    StartWatcher["chokidar.watch()<br/>src/cli/actions/watchAction.ts:115"]
    
    Event["File Change Event<br/>add, change, unlink"]
    
    Debounce["Debounce Timer<br/>300ms<br/>src/cli/actions/watchAction.ts:19"]
    
    RebuildGuard{"isRebuilding?"}
    
    PerformRebuild["runPack()<br/>Re-pack repository<br/>src/cli/actions/watchAction.ts:36"]
    
    InitWatch --> InitialPack
    InitialPack --> StartWatcher
    StartWatcher --> Event
    Event --> Debounce
    Debounce --> RebuildGuard
    RebuildGuard -->|No| PerformRebuild
    RebuildGuard -->|Yes| QueueRebuild["Set pendingRebuild = true"]
    PerformRebuild --> CheckPending{"pendingRebuild?"}
    CheckPending -->|Yes| PerformRebuild
```

Sources: `[src/cli/actions/watchAction.ts:17-163]`

## Complete Option Reference

### Basic and I/O Options

| Option | Type | Description |
|--------|------|-------------|
| `-v, --version` | boolean | Show version information and exit `[src/cli/cliRun.ts:58-58]` |
| `--verbose` | boolean | Enable detailed debug logging `[src/cli/cliRun.ts:63-65]` |
| `--quiet` | boolean | Suppress all console output except errors `[src/cli/cliRun.ts:68-68]` |
| `--stdout` | boolean | Write packed output directly to stdout `[src/cli/cliRun.ts:72-74]` |
| `--stdin` | boolean | Read file paths from stdin, one per line `[src/cli/cliRun.ts:76-76]` |
| `--copy` | boolean | Copy generated output to system clipboard `[src/cli/cliRun.ts:77-77]` |
| `--token-count-tree [threshold]` | number\|bool | Show file tree with token counts; optional threshold to show only files with ≥N tokens `[src/cli/cliRun.ts:79-89]` |
| `--top-files-len <number>` | number | Number of largest files to show in summary (default: 5) `[src/cli/cliRun.ts:92-99]` |

Sources: `[src/cli/cliRun.ts:58-99]`

### Repomix Output Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-o, --output <file>` | string | `repomix-output.xml` | Output file path (use `"-"` for stdout) `[src/cli/cliRun.ts:103-103]` |
| `--style <type>` | enum | `xml` | Output format: xml, markdown, json, or plain `[src/cli/cliRun.ts:104-104]` |
| `--output-file-path-style <style>` | enum | `target-relative` | How file paths are shown in output: `target-relative` or `cwd-relative` `[src/cli/cliRun.ts:106-109]` |
| `--parsable-style` | boolean | false | Escape special characters to ensure valid XML/Markdown `[src/cli/cliRun.ts:112-114]` |
| `--compress` | boolean | false | Extract essential code structure (classes, functions, interfaces) using Tree-sitter parsing `[src/cli/cliRun.ts:116-118]` |
| `--output-show-line-numbers` | boolean | false | Prefix each line with its line number in the output `[src/cli/cliRun.ts:119-119]` |
| `--no-file-summary` | boolean | true | Omit the file summary section from output `[src/cli/cliRun.ts:120-120]` |
| `--no-directory-structure` | boolean | true | Omit the directory tree visualization from output `[src/cli/cliRun.ts:121-121]` |
| `--no-files` | boolean | true | Generate metadata only without file contents `[src/cli/cliRun.ts:122-122]` |
| `--remove-comments` | boolean | false | Strip all code comments before packing `[src/cli/cliRun.ts:123-123]` |
| `--remove-empty-lines` | boolean | false | Remove blank lines from all files `[src/cli/cliRun.ts:124-124]` |
| `--truncate-base64` | boolean | false | Truncate long base64 data strings to reduce output size `[src/cli/cliRun.ts:125-125]` |
| `--header-text <text>` | string | - | Custom text to include at the beginning of the output `[src/cli/cliRun.ts:126-126]` |
| `--instruction-file-path <path>` | string | - | Path to file containing custom instructions to include in output `[src/cli/cliRun.ts:127-127]` |
| `--split-output <size>` | bytes | - | Split output into multiple numbered files (e.g., `repomix-output.1.xml`); size like `500kb`, `2mb`, or `1.5mb` `[src/cli/cliRun.ts:129-133]` |
| `--include-empty-directories` | boolean | false | Include folders with no files in directory structure `[src/cli/cliRun.ts:134-134]` |
| `--include-full-directory-structure` | boolean | false | Show entire repository tree in the Directory Structure section, even when using `--include` patterns `[src/cli/cliRun.ts:136-138]` |
| `--no-git-sort-by-changes` | boolean | true | Don't sort files by git change frequency (default: most changed files first) `[src/cli/cliRun.ts:140-142]` |
| `--include-diffs` | boolean | false | Add git diff section showing working tree and staged changes `[src/cli/cliRun.ts:143-143]` |
| `--include-logs` | boolean | false | Add git commit history with messages and changed files `[src/cli/cliRun.ts:144-144]` |
| `--include-logs-count <count>` | number | 50 | Number of recent commits to include with `--include-logs` `[src/cli/cliRun.ts:146-153]` |

Sources: `[src/cli/cliRun.ts:103-154]`

### File Selection and Filtering

| Option | Description |
|--------|-------------|
| `--include <patterns>` | Include only files matching these glob patterns (comma-separated, e.g., `"src/**/*.js,*.md"`) `[src/cli/cliRun.ts:157-160]` |
| `-i, --ignore <patterns>` | Additional patterns to exclude (comma-separated, e.g., `"*.test.js,docs/**"`) `[src/cli/cliRun.ts:161-164]` |
| `--no-gitignore` | Don't use `.gitignore` rules for filtering files `[src/cli/cliRun.ts:165-165]` |
| `--no-dot-ignore` | Don't use `.ignore` rules for filtering files `[src/cli/cliRun.ts:166-166]` |
| `--no-default-patterns` | Don't apply built-in ignore patterns (`node_modules`, `.git`, build dirs, etc.) `[src/cli/cliRun.ts:167-167]` |

Sources: `[src/cli/cliRun.ts:157-167]`

### Remote and Advanced Options

| Option | Description |
|--------|-------------|
| `--remote <url>` | Clone and pack a remote repository (GitHub URL or `user/repo` format) `[src/cli/cliRun.ts:171-171]` |
| `--remote-branch <name>` | Specific branch, tag, or commit to use (default: repository's default branch) `[src/cli/cliRun.ts:172-172]` |
| `--remote-trust-config` | Trust and load config files from remote repositories. A trusted config can run commands and read local files, so use it only for repositories you fully trust (disabled by default for security). On an interactive terminal, the config is shown and you are asked to confirm `[src/cli/cliRun.ts:173-173]` |
| `-c, --config <path>` | Use custom config file instead of `repomix.config.json` `[src/cli/cliRun.ts:177-177]` |
| `--init` | Create a new `repomix.config.json` file with defaults `[src/cli/cliRun.ts:178-178]` |
| `--global` | With `--init`, create config in home directory instead of current directory `[src/cli/cliRun.ts:179-179]` |
| `--no-security-check` | Skip scanning for sensitive data like API keys and passwords (use with caution; may expose secrets in output) `[src/cli/cliRun.ts:183-183]` |
| `--token-count-encoding <encoding>` | Tokenizer model for counting: o200k_base (GPT-4o), cl100k_base (GPT-3.5/4), etc. (default: o200k_base) `[src/cli/cliRun.ts:187-187]` |
| `--token-budget <number>` | Fail with a non-zero exit code when the packed output exceeds N tokens. Useful as a guard in CI pipelines and agent workflows to keep output within a target model's context window. The output is still generated; only the exit code signals the overflow. `[src/cli/cliRun.ts:188-188]` |
| `--mcp` | Run as Model Context Protocol server for AI tool integration `[src/cli/cliRun.ts:192-192]` |
| `--sandbox [dir]` | (with `--mcp`) Confine the MCP server's file tools to a workspace directory (defaults to the working directory; e.g. `--sandbox path/to/project`). Every path is relative to that root, absolute/host paths are refused, and remote packing, skill generation, and attaching external outputs are disabled. `[src/cli/cliRun.ts:193-193]` |
| `--skill-generate [name]` | Generate Claude Agent Skills format output to `.claude/skills/<name>/` directory (name auto-generated if omitted) `[src/cli/cliRun.ts:197-197]` |
| `--skill-project-name <name>` | Override the project name used in generated Skills descriptions `[src/cli/cliRun.ts:198-198]` |
| `--skill-output <path>` | Specify skill output directory path directly (skips location prompt) `[src/cli/cliRun.ts:199-199]` |
| `-f, --force` | Skip all confirmation prompts (skill directory overwrite, remote config trust) `[src/cli/cliRun.ts:200-200]` |
| `-w, --watch` | Watch for file changes and automatically re-pack. New, changed, and deleted files are detected, rapid changes are debounced (300 ms), and a timestamp is printed after each rebuild. Press `Ctrl+C` to stop. `[src/cli/cliRun.ts:204-204]` |

Sources: `[src/cli/cliRun.ts:171-204]`

## Usage Examples

### Local Repository Packing
```bash
# Basic usage
repomix

# Markdown format with compression and no comments
repomix --style markdown --compress --remove-comments

# Process specific files via stdin
find src -name "*.ts" | repomix --stdin

# Watch mode for continuous packing
repomix --watch
```

Sources: `[README.md:101-103]`, `[README.md:136-136]`

### Remote Repository Packing
```bash
# GitHub shorthand
repomix yamadashy/repomix

# Full URL with specific branch
repomix --remote https://github.com/yamadashy/repomix --remote-branch main

# Positional URL auto-detection
repomix https://github.com/yamadashy/repomix
```

Sources: `[src/cli/cliRun.ts:171-171]`

### Agent Skills Generation
```bash
# Generate skill in interactive mode
repomix --skill-generate

# Generate skill for remote repo with specific output path
repomix --remote user/repo --skill-generate --skill-output ./my-skills/repo-skill
```

Sources: `[src/cli/actions/defaultAction.ts:113-129]`, `[src/cli/cliRun.ts:197-199]`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/configLoad.ts](src/config/configLoad.ts)
- [tests/config/configLoad.integration.test.ts](tests/config/configLoad.integration.test.ts)
- [tests/config/configLoad.test.ts](tests/config/configLoad.test.ts)
- [tests/fixtures/config-js/repomix-dynamic.config.js](tests/fixtures/config-js/repomix-dynamic.config.js)
- [tests/fixtures/config-js/repomix.config.js](tests/fixtures/config-js/repomix.config.js)
- [tests/fixtures/config-js/repomix.config.mjs](tests/fixtures/config-js/repomix.config.mjs)
- [tests/fixtures/config-ts/repomix-dynamic.config.ts](tests/fixtures/config-ts/repomix-dynamic.config.ts)
- [tests/fixtures/config-ts/repomix.config.cts](tests/fixtures/config-ts/repomix.config.cts)
- [tests/fixtures/config-ts/repomix.config.mts](tests/fixtures/config-ts/repomix.config.mts)
- [tests/fixtures/config-ts/repomix.config.ts](tests/fixtures/config-ts/repomix.config.ts)
- [tests/website/normalizeJsonSchema.test.ts](tests/website/normalizeJsonSchema.test.ts)
- [tsconfig.build.json](tsconfig.build.json)
- [tsconfig.json](tsconfig.json)
- [website/client/scripts/generateSchema.ts](website/client/scripts/generateSchema.ts)
- [website/client/scripts/normalizeJsonSchema.ts](website/client/scripts/normalizeJsonSchema.ts)
- [website/client/src/de/guide/configuration.md](website/client/src/de/guide/configuration.md)
- [website/client/src/en/guide/configuration.md](website/client/src/en/guide/configuration.md)
- [website/client/src/es/guide/configuration.md](website/client/src/es/guide/configuration.md)
- [website/client/src/fr/guide/configuration.md](website/client/src/fr/guide/configuration.md)
- [website/client/src/hi/guide/configuration.md](website/client/src/hi/guide/configuration.md)
- [website/client/src/id/guide/configuration.md](website/client/src/id/guide/configuration.md)
- [website/client/src/ja/guide/configuration.md](website/client/src/ja/guide/configuration.md)
- [website/client/src/ko/guide/configuration.md](website/client/src/ko/guide/configuration.md)
- [website/client/src/pt-br/guide/configuration.md](website/client/src/pt-br/guide/configuration.md)
- [website/client/src/public/schemas/1.10.2/schema.json](website/client/src/public/schemas/1.10.2/schema.json)
- [website/client/src/public/schemas/1.11.0/schema.json](website/client/src/public/schemas/1.11.0/schema.json)
- [website/client/src/public/schemas/1.13.1/schema.json](website/client/src/public/schemas/1.13.1/schema.json)
- [website/client/src/public/schemas/1.14.1/schema.json](website/client/src/public/schemas/1.14.1/schema.json)
- [website/client/src/public/schemas/1.16.0/schema.json](website/client/src/public/schemas/1.16.0/schema.json)
- [website/client/src/public/schemas/1.17.0/schema.json](website/client/src/public/schemas/1.17.0/schema.json)
- [website/client/src/public/schemas/1.7.0/schema.json](website/client/src/public/schemas/1.7.0/schema.json)
- [website/client/src/public/schemas/1.8.0/schema.json](website/client/src/public/schemas/1.8.0/schema.json)
- [website/client/src/public/schemas/latest/schema.json](website/client/src/public/schemas/latest/schema.json)
- [website/client/src/vi/guide/configuration.md](website/client/src/vi/guide/configuration.md)
- [website/client/src/zh-cn/guide/configuration.md](website/client/src/zh-cn/guide/configuration.md)
- [website/client/src/zh-tw/guide/configuration.md](website/client/src/zh-tw/guide/configuration.md)

</details>



## Purpose and Scope

The Configuration System manages how Repomix loads, validates, and merges settings from multiple sources to create a unified configuration object. This system implements a priority-based layering approach where CLI arguments override file-based configurations, which override global configurations, and finally override defaults.

The system supports multiple file formats including TypeScript, JavaScript, and JSON5, providing a flexible developer experience with full type safety via Valibot schemas [src/config/configLoad.ts:160-184]().

Sources: [src/config/configLoad.ts:160-184]()

---

## Configuration Source Hierarchy

Repomix supports four distinct configuration sources, applied in strict priority order:

1. **CLI Arguments** - Highest priority, parsed from command-line flags in `src/cli/cliRun.ts`.
2. **Local Config Files** - Project-specific configuration in the current directory.
3. **Global Config Files** - User-wide fallback configuration loaded from the global directory.
4. **Default Values** - Lowest priority, built-in defaults defined in `src/config/configSchema.ts` [src/config/configSchema.ts:123-162]().

### Configuration Priority and Data Flow

The configuration resolution orchestrates the loading and merging of these sources, bridging natural language workflow to the underlying code entities.

Title: "Configuration Priority and Data Flow"
```mermaid
flowchart TB
    subgraph "1_CLI_Arguments"
        CLIFlags["CLI Flags (commander)"]
        CLIConfig["RepomixConfigCli"]
    end
    
    subgraph "2_Local_Config_Files"
        LocalSearch["Search Priority: repomix.config.*"]
        LocalLoader["loadFileConfig() src/config/configLoad.ts"]
        LocalConfig["RepomixConfigFile"]
    end
    
    subgraph "3_Global_Config_Files"
        GlobalSearch["getGlobalDirectory() src/config/globalDirectory.ts"]
        GlobalLoader["loadFileConfig() global search phase"]
        GlobalConfig["RepomixConfigFile"]
    end
    
    subgraph "4_Default_Values"
        DefaultSchema["repomixConfigDefaultSchema src/config/configSchema.ts"]
        DefaultValues["defaultConfig src/config/configSchema.ts"]
    end
    
    subgraph "Merge_Process"
        MergeFunc["mergeConfigs() src/config/configLoad.ts"]
        Validation["Valibot Schema Validation repomixConfigMergedSchema"]
        FinalConfig["RepomixConfigMerged"]
    end
    
    CLIFlags --> CLIConfig
    
    LocalSearch --> LocalLoader
    LocalLoader --> LocalConfig
    
    GlobalSearch --> GlobalLoader
    GlobalLoader --> GlobalConfig
    
    DefaultSchema --> DefaultValues
    
    DefaultValues --> MergeFunc
    GlobalConfig --> MergeFunc
    LocalConfig --> MergeFunc
    CLIConfig --> MergeFunc
    
    MergeFunc --> Validation
    Validation --> FinalConfig
```

Sources: [src/config/configLoad.ts:20-30](), [src/config/configLoad.ts:85-139](), [src/config/configSchema.ts:123-162](), [website/client/src/en/guide/configuration.md:14-18]()

---

## File Format Support

### Supported File Types and Search Order

The configuration system searches for files using the `defaultConfigPaths` constant, which defines the priority order [src/config/configLoad.ts:20-30]():

| Priority | File Extensions | Module Type | Implementation |
| :--- | :--- | :--- | :--- |
| 1 | `.ts`, `.mts`, `.cts` | TypeScript | Loaded via `jiti` [src/config/configLoad.ts:170-174]() |
| 2 | `.js`, `.mjs`, `.cjs` | JavaScript | Loaded via `jiti` [src/config/configLoad.ts:170-174]() |
| 3 | `.json5`, `.jsonc`, `.json` | JSON/JSON5 | Parsed via `JSON5.parse()` [src/config/configLoad.ts:194-201]() |

### TypeScript/JavaScript Configuration

Files using `.ts`, `.js`, and their variants are loaded using `jiti` (a TypeScript/ESM loader). This provides:
* **Dynamic Values**: Ability to use `new Date()`, environment variables, or complex logic [website/client/src/en/guide/configuration.md:68-84]().
* **Fresh Loads**: The system disables the module cache via `moduleCache: false` in `defaultJitiImport` to ensure configuration is reloaded accurately [src/config/configLoad.ts:80]().
* **ESM/CJS Interop**: The system explicitly handles ESM default exports and CJS module exports [src/config/configLoad.ts:174-183]().
* **IDE Support**: Full autocompletion via the `defineConfig` helper [src/config/configSchema.ts:175]().

### JSON Configuration

JSON files are parsed using `JSON5`, allowing for comments and trailing commas [src/config/configLoad.ts:199-200](). Users can initialize these files using `repomix --init` [website/client/src/en/guide/configuration.md:23-25]().

Sources: [src/config/configLoad.ts:20-30](), [src/config/configLoad.ts:77-83](), [src/config/configLoad.ts:160-203](), [website/client/src/en/guide/configuration.md:14-18]()

---

## Configuration Options Detail

Repomix provides a comprehensive set of options to control input processing and output formatting.

| Category | Option | Default | Description |
| :--- | :--- | :--- | :--- |
| **Input** | `input.maxFileSize` | `50000000` | Max file size in bytes [website/client/src/en/guide/configuration.md:93]() |
| | `input.processors` | `[]` | External commands to transform files [website/client/src/en/guide/configuration.md:94]() |
| **Output** | `output.style` | `"xml"` | Output format (`xml`, `markdown`, `json`, `plain`) [website/client/src/en/guide/configuration.md:96]() |
| | `output.compress` | `false` | Tree-sitter intelligent extraction [website/client/src/en/guide/configuration.md:99]() |
| | `output.parsableStyle` | `false` | Enable schema-based escaping [website/client/src/en/guide/configuration.md:98]() |
| | `output.tokenBudget` | `null` | Exit with error if token count exceeded [website/client/src/en/guide/configuration.md:112]() |
| | `output.splitOutput` | `null` | Split into multiple files by size [website/client/src/en/guide/configuration.md:111]() |
| **Git** | `output.git.sortByChanges` | `true` | Sort files by Git activity [website/client/src/en/guide/configuration.md:116]() |
| | `output.git.includeDiffs` | `false` | Include working tree/staged diffs [website/client/src/en/guide/configuration.md:118]() |
| **Ignore** | `ignore.useGitignore` | `true` | Respect `.gitignore` rules [website/client/src/en/guide/configuration.md:122]() |
| | `ignore.customPatterns` | `[]` | Additional glob patterns to ignore [website/client/src/public/schemas/latest/schema.json:201-206]() |

Sources: [website/client/src/en/guide/configuration.md:91-126](), [website/client/src/public/schemas/latest/schema.json:1-232]()

---

## Remote Repository Security

When processing remote repositories via `--remote`, Repomix implements strict security measures regarding configuration files.

### The Trust Prompt
By default, Repomix skips local config files found in cloned remote repositories to prevent execution of untrusted code [src/config/configLoad.ts:110-118](). To use a remote repository's configuration, the `--remote-trust-config` flag is required. 

In interactive environments, this triggers `confirmRemoteConfigTrust` [src/cli/prompts/remoteConfigTrustPrompt.ts:135](), mapping exact code functions to validate safety:

Title: "Remote Config Trust and Security Pipeline"
```mermaid
flowchart TB
    subgraph "Remote_Execution_Space"
        RemoteAction["runRemoteAction() remoteAction.ts"]
        LoadConfig["loadFileConfig() configLoad.ts"]
    end
    
    subgraph "Trust_Validation_Space"
        TrustPrompt["confirmRemoteConfigTrust() remoteConfigTrustPrompt.ts"]
        Sanitize["sanitizeForDisplay() remoteConfigTrustPrompt.ts"]
        Containment["assertConfigIsContained() remoteConfigTrustPrompt.ts"]
        ExecCheck["isExecutableConfigPath() configLoad.ts"]
    end
    
    RemoteAction --> LoadConfig
    LoadConfig --> TrustPrompt
    TrustPrompt --> Sanitize
    TrustPrompt --> Containment
    TrustPrompt --> ExecCheck
    ExecCheck --> FinalDecision["Load or Block Configuration"]
```

1. **Sanitizes Output**: Renders the config content safely to the terminal using `sanitizeForDisplay`, escaping control characters to prevent terminal injection attacks [src/cli/prompts/remoteConfigTrustPrompt.ts:53-59]().
2. **Validates Containment**: The `assertConfigIsContained` function ensures the config is a regular file (not a symlink) and resides within the temporary clone directory [src/cli/prompts/remoteConfigTrustPrompt.ts:104-122]().
3. **Identifies Executable Code**: Warns specifically if the config is a `.ts` or `.js` file capable of running arbitrary code using `isExecutableConfigPath` [src/config/configLoad.ts:154-155]().

### Config Path Restrictions
In remote mode, if the `--config` flag is used, it **must** be an absolute path to ensure the user is providing a local, trusted file rather than accidentally pointing to a file within the untrusted clone [src/cli/actions/remoteAction.ts:37-43]().

Sources: [src/config/configLoad.ts:110-118](), [src/cli/prompts/remoteConfigTrustPrompt.ts:53-193](), [src/cli/prompts/remoteConfigTrustPrompt.ts:104-122](), [src/cli/actions/remoteAction.ts:37-43]()

---

## Schema Architecture

Repomix uses Valibot to define its configuration structure, ensuring runtime type safety and clear error messages [src/config/configSchema.ts:1-17]().

Title: "Configuration Schema Relationships"
```mermaid
flowchart TB
    subgraph "Base_Schemas"
        BaseSchema["repomixConfigBaseSchema src/config/configSchema.ts"]
    end
    
    subgraph "Specialized_Schemas"
        FileSchema["repomixConfigFileSchema src/config/configSchema.ts"]
        CLISchema["repomixConfigCliSchema src/config/configSchema.ts"]
        DefaultSchema["repomixConfigDefaultSchema src/config/configSchema.ts"]
    end
    
    subgraph "Final_Result"
        MergedSchema["repomixConfigMergedSchema src/config/configSchema.ts"]
    end
    
    BaseSchema --> FileSchema
    BaseSchema --> CLISchema
    BaseSchema --> DefaultSchema
    
    DefaultSchema --> MergedSchema
    FileSchema --> MergedSchema
    CLISchema --> MergedSchema
```

### Key Schema Types

* **`repomixConfigFileSchema`**: Used to validate files loaded from disk [src/config/configSchema.ts:150]().
* **`repomixConfigCliSchema`**: Extends the base schema with CLI-only options like `stdout` and `skillGenerate` [src/config/configSchema.ts:153-163]().
* **`repomixConfigMergedSchema`**: An intersection of default, file, and CLI schemas used to validate the final configuration [src/config/configSchema.ts:164-172]().

Sources: [src/config/configSchema.ts:123-162](), [src/config/configSchema.ts:164-172](), [website/client/src/en/guide/configuration.md:91-126]()

---

## Configuration Merging Process

The `mergeConfigs` function implements the logic for layering different configuration sources [src/config/configLoad.ts:220]().

### Merge Logic Implementation

1. **Object Merging**: `input`, `output`, and `ignore` objects are merged using the spread operator, ensuring CLI values take precedence over file values, which take precedence over defaults [src/config/configLoad.ts:247-268]().
2. **Path Auto-Adjustment**: If the user changes the `style` but does not explicitly set a `filePath`, Repomix automatically updates the extension using `defaultFilePathMap` [src/config/configLoad.ts:274-278]().

Title: "mergeConfigs Logic"
```mermaid
flowchart LR
    Default["defaultConfig"]
    File["fileConfig"]
    CLI["cliConfig"]
    
    Merge["mergeConfigs() configLoad.ts"]
    
    Default --> Merge
    File --> Merge
    CLI --> Merge
    
    Merge --> Result["RepomixConfigMerged"]
    
    subgraph "Logic"
        Spread["Spread Objects {...base, ...file, ...cli}"]
        Adjust["Adjust filePath extension based on style"]
    end
```

Sources: [src/config/configLoad.ts:220-278](), [src/config/configSchema.ts:14-19]()

---

## Validation and Error Handling

Repomix ensures that configurations are not only syntactically correct but also semantically valid.

### Valibot Validation

The `loadAndValidateConfig` function calls `v.parse(repomixConfigFileSchema, config)` [src/config/configLoad.ts:207](). If validation fails, `rethrowValidationErrorIfSchemaError` is used to provide a readable error message by mapping the Valibot issue paths to dot-notation strings [src/shared/errorHandle.ts:126-159]().

### Syntax Errors

The system explicitly catches `SyntaxError` during parsing (especially for JSON/JSON5) to provide clear feedback about malformed configuration files [src/config/configLoad.ts:210-212]().

Sources: [src/config/configLoad.ts:207-217](), [src/shared/errorHandle.ts:126-159]()

---

## TypeScript and JSON Schema Integration

### defineConfig Helper

For TypeScript and JavaScript users, Repomix provides a `defineConfig` helper. This allows for full type hints in IDEs [src/config/configSchema.ts:175]().

### JSON Schema

The project provides a JSON schema that allows JSON editors to provide real-time validation and autocompletion. Users can enable this by adding the `$schema` property to their configuration file [website/client/src/en/guide/configuration.md:133-138](). The latest schema definition is maintained in `website/client/src/public/schemas/latest/schema.json` [website/client/src/public/schemas/latest/schema.json:1-232]().

Sources: [src/config/configSchema.ts:175](), [website/client/src/en/guide/configuration.md:133-141](), [website/client/src/public/schemas/latest/schema.json:1-232]()

---

# Page: Output Formats and Styles

# Output Formats and Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/output/outputGenerate.ts](src/core/output/outputGenerate.ts)
- [src/core/output/outputStyleDecorate.ts](src/core/output/outputStyleDecorate.ts)
- [src/core/output/outputStyles/markdownStyle.ts](src/core/output/outputStyles/markdownStyle.ts)
- [src/core/output/outputStyles/plainStyle.ts](src/core/output/outputStyles/plainStyle.ts)
- [src/core/output/outputStyles/xmlStyle.ts](src/core/output/outputStyles/xmlStyle.ts)
- [tests/core/output/outputGenerate.test.ts](tests/core/output/outputGenerate.test.ts)
- [tests/core/output/outputStyleDecorate.test.ts](tests/core/output/outputStyleDecorate.test.ts)
- [tests/core/output/outputStyles/markdownStyle.test.ts](tests/core/output/outputStyles/markdownStyle.test.ts)
- [tests/core/output/outputStyles/plainStyle.test.ts](tests/core/output/outputStyles/plainStyle.test.ts)
- [tests/core/output/outputStyles/xmlStyle.test.ts](tests/core/output/outputStyles/xmlStyle.test.ts)
- [tests/integration-tests/fixtures/packager/outputs/simple-project-output.txt](tests/integration-tests/fixtures/packager/outputs/simple-project-output.txt)
- [tests/integration-tests/fixtures/packager/outputs/simple-project-output.xml](tests/integration-tests/fixtures/packager/outputs/simple-project-output.xml)
- [website/client/src/de/guide/output.md](website/client/src/de/guide/output.md)
- [website/client/src/en/guide/output.md](website/client/src/en/guide/output.md)
- [website/client/src/es/guide/output.md](website/client/src/es/guide/output.md)
- [website/client/src/fr/guide/output.md](website/client/src/fr/guide/output.md)
- [website/client/src/hi/guide/output.md](website/client/src/hi/guide/output.md)
- [website/client/src/id/guide/output.md](website/client/src/id/guide/output.md)
- [website/client/src/ja/guide/output.md](website/client/src/ja/guide/output.md)
- [website/client/src/ko/guide/output.md](website/client/src/ko/guide/output.md)
- [website/client/src/pt-br/guide/output.md](website/client/src/pt-br/guide/output.md)
- [website/client/src/vi/guide/output.md](website/client/src/vi/guide/output.md)
- [website/client/src/zh-cn/guide/output.md](website/client/src/zh-cn/guide/output.md)
- [website/client/src/zh-tw/guide/output.md](website/client/src/zh-tw/guide/output.md)

</details>



## Purpose and Scope

This document details the four output formats supported by Repomix: XML, Markdown, JSON, and Plain Text. It explains the technical implementation of the generation pipeline, the distinction between template-based and parsable modes, and how the system handles content decoration, metadata, output splitting, and template caching.

For a deep dive into the orchestration of these formats within the overall packing process, see [Core Packager System](3.1).

Sources: [src/core/output/outputGenerate.ts:36-48](), [src/core/output/outputGenerate.ts:84-116]()

---

## Available Output Formats

Repomix provides diverse formats to cater to both AI model consumption and human readability. The format is determined by the `output.style` configuration option [src/core/output/outputGenerate.ts:36-48]().

| Format | Style Value | Technical Implementation | Best For |
|--------|-------------|--------------------------|----------|
| **XML** | `xml` | Handlebars or `fast-xml-builder` | AI (Claude/Gemini/GPT) |
| **Markdown** | `markdown` | Handlebars Template | Documentation, GitHub |
| **JSON** | `json` | `JSON.stringify` | Programmatic Tooling |
| **Plain Text** | `plain` | Handlebars Template | Universal Compatibility |

Sources: [src/core/output/outputGenerate.ts:36-48](), [src/core/output/outputGenerate.ts:22-24]()

---

## Output Generation Architecture

The generation logic is centralized in `src/core/output/outputGenerate.ts`. The system branches between a **Template-Based** approach (using Handlebars) and a **Parsable** approach (using specialized builders).

### Data Flow and Entity Mapping

The following diagram maps the logical flow from configuration to the final string output, bridging natural language requests to code entity functions and modules.

Title: "Output Generation Pipeline"
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        UserRequest["User Export Request"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Config["RepomixConfigMerged<br/>(configSchema.js)"]
        Files["ProcessedFile[]<br/>(fileTypes.js)"]
        Sort["sortOutputFiles()<br/>(outputSort.ts)"]
        GenCtx["OutputGeneratorContext<br/>(outputGeneratorTypes.js)"]
        RenderCtx["createRenderContext()<br/>(outputGenerate.ts)"]
        Choice{{"style & parsableStyle"}}
        XMLB["FastXmlBuilder<br/>(fast-xml-builder)"]
        JSONS["JSON.stringify()"]
        ParsableXML["generateParsableXmlOutput()<br/>(outputGenerate.ts)"]
        ParsableJSON["generateParsableJsonOutput()<br/>(outputGenerate.ts)"]
        HBS["Handlebars.compile()"]
        Cache["compiledTemplateCache<br/>(outputGenerate.ts)"]
        XmlTpl["getXmlTemplate()<br/>(xmlStyle.ts)"]
        MdTpl["getMarkdownTemplate()<br/>(markdownStyle.ts)"]
        PlainTpl["getPlainTemplate()<br/>(plainStyle.ts)"]
    end

    UserRequest --> Config
    Config --> Sort
    Files --> Sort
    Sort --> GenCtx
    GenCtx --> RenderCtx
    RenderCtx --> Choice

    Choice -->|"xml + parsable"| ParsableXML
    Choice -->|"json"| ParsableJSON
    Choice -->|"template styles"| HBS

    ParsableXML --> XMLB
    ParsableJSON --> JSONS
    HBS --> Cache
    Cache -.-> XmlTpl
    Cache -.-> MdTpl
    Cache -.-> PlainTpl

    XMLB --> Result["Output String"]
    JSONS --> Result
    HBS --> Result
```

Sources: [src/core/output/outputGenerate.ts:27-53](), [src/core/output/outputGenerate.ts:84-116](), [src/core/output/outputGenerate.ts:118-173](), [src/core/output/outputSort.ts:13](), [src/core/output/outputGeneratorTypes.js:6-14]()

---

## XML Format (Default)

XML is the recommended format for AI models like Claude, which are specifically trained to handle XML-tagged prompts.

### Parsable vs. Template Mode
1. **Template Mode (`parsableStyle: false`)**: Uses `getXmlTemplate()` [src/core/output/outputStyles/xmlStyle.ts:1](). It generates a human-friendly XML with whitespace and nested tags like `<file path="...">` [src/core/output/outputStyles/xmlStyle.ts:48]().
2. **Parsable Mode (`parsableStyle: true`)**: Uses `FastXmlBuilder` [src/core/output/outputGenerate.ts:120-121](). This creates a strict document structure where file contents are text nodes and paths are attributes (`@_path`) [src/core/output/outputGenerate.ts:141-144]().

Sources: [src/core/output/outputStyles/xmlStyle.ts:1-89](), [src/core/output/outputGenerate.ts:118-173]()

---

## Markdown Format

Markdown generation focuses on visual clarity and proper code fencing for AI context windows.

### Delimiter Calculation
To prevent conflicts when repository files contain backticks, Repomix dynamically calculates a safe delimiter using `calculateMarkdownDelimiter` [src/core/output/outputGenerate.ts:60-65](). It scans all `processedFiles`, tree strings, and git diffs for backtick sequences and returns a string of backticks one longer than the longest found sequence (minimum 3) [src/core/output/outputGenerate.ts:61-64]().

### Template Structure
The template includes specific sections for:
- **File Summary**: Purpose, Format, Usage Guidelines, and Notes [src/core/output/outputStyles/markdownStyle.ts:8-28]().
- **Directory Structure**: Rendered in a standard code block using the calculated delimiter [src/core/output/outputStyles/markdownStyle.ts:34-40]().
- **Files**: Each file gets a `## File: path` header and a code block with the appropriate language extension determined by the `getFileExtension` Handlebars helper [src/core/output/outputStyles/markdownStyle.ts:44-50]().

Sources: [src/core/output/outputGenerate.ts:60-65](), [src/core/output/outputStyles/markdownStyle.ts:1-87](), [src/core/output/outputGenerate.ts:103-108]()

---

## JSON Format

JSON is always generated in a parsable mode via `generateParsableJsonOutput` [src/core/output/outputGenerate.ts:175]().

### Data Structure
The JSON output uses a structured object where:
- `fileSummary` contains metadata [src/core/output/outputGenerate.ts:177-184]().
- `files` is a dictionary where keys are file paths and values are contents [src/core/output/outputGenerate.ts:187-192]().
- `gitDiffs` and `gitLogs` are included if enabled [src/core/output/outputGenerate.ts:195-207]().

This format is ideal for programmatic extraction using tools like `jq`.

Sources: [src/core/output/outputGenerate.ts:175-214]()

---

## Plain Text Format

The Plain Text format provides a simple, human-readable output with clear separators.

### Template Structure
The `getPlainTemplate` function [src/core/output/outputStyles/plainStyle.ts:4]() defines the structure using `PLAIN_SEPARATOR` and `PLAIN_LONG_SEPARATOR` for visual distinction [src/core/output/outputStyles/plainStyle.ts:1-2]().
- **File Summary**: Includes purpose, file format, usage guidelines, and notes, similar to other formats [src/core/output/outputStyles/plainStyle.ts:7-34]().
- **Directory Structure**: Presented clearly under a long separator [src/core/output/outputStyles/plainStyle.ts:44-50]().
- **Files**: Each file is introduced with a `File: path` header, enclosed by `PLAIN_SEPARATOR` lines, followed by its content [src/core/output/outputStyles/plainStyle.ts:56-62]().
- **Git Diffs and Logs**: If enabled, these sections are also clearly delineated with separators [src/core/output/outputStyles/plainStyle.ts:65-78](), [src/core/output/outputStyles/plainStyle.ts:80-96]().

Sources: [src/core/output/outputStyles/plainStyle.ts:1-109](), [tests/integration-tests/fixtures/packager/outputs/simple-project-output.txt:1-162]()

---

## Output Splitting Logic

Repomix can split output into multiple files if the content exceeds a specified byte limit (`maxBytesPerPart`). This logic is handled in `src/core/output/outputSplit.ts`.

### Partitioning Strategy
The system builds `OutputSplitGroup` entities based on the root entry of file paths [src/core/output/outputSplit.ts:78-106](). If a group exceeds the size limit, Repomix attempts to `subdivideSplitGroup` by descending one directory level deeper [src/core/output/outputSplit.ts:44-76](). This subdivision ensures that large folders are broken down into smaller chunks without cutting individual files in half.

Title: "Output Splitting and Subdivision"
```mermaid
graph TD
    subgraph NaturalLanguage2["Partition Request Space"]
        PartitionReq["Exceeds maxBytesPerPart"]
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
        Start["generateSplitOutputParts()<br/>(outputSplit.ts)"]
        Build["buildOutputSplitGroups()<br/>(outputSplit.ts)"]
        Queue["Processing Queue"]
        CheckSize{"Exceeds maxBytes?"}
        Subdivide["subdivideSplitGroup()<br/>(outputSplit.ts)"]
        Finalize["renderGroups()<br/>(outputSplit.ts)"]
    end

    PartitionReq --> Start
    Start --> Build
    Build --> Queue
    Queue --> CheckSize
    CheckSize -->|"Yes"| Subdivide
    Subdivide -->|"Success"| Queue
    Subdivide -->|"Indivisible File"| Error["RepomixError: File exceeds max size"]
    CheckSize -->|"No"| Finalize
```

Sources: [src/core/output/outputSplit.ts:44-106](), [src/core/output/outputSplit.ts:167-209]()

---

## Content Decoration and Metadata

The metadata sections are generated by `outputStyleDecorate.ts` to provide context to the AI about how the files were processed.

### Content Analysis Logic
The `analyzeContent` function [src/core/output/outputStyleDecorate.ts:25-54]() transforms the merged configuration into a `ContentInfo` object. This object drives the conditional text generation for the header:
- **Selection Description**: Describes if the output is the entire codebase or a subset based on include/ignore patterns [src/core/output/outputStyleDecorate.ts:56-72]().
- **Processing Notes**: Informs the AI if comments were removed, empty lines stripped, or if line numbers were added [src/core/output/outputStyleDecorate.ts:75-96]().
- **Compression**: Notes if content has been compressed, indicating the use of the `⋮----` delimiter [src/core/output/outputStyleDecorate.ts:88-90]().

### Summary Components
- `generateSummaryPurpose`: Explains that the file is a packed representation for AI consumption [src/core/output/outputStyleDecorate.ts:101-113]().
- `generateSummaryUsageGuidelines`: Injects instructions regarding read-only status and path-based file distinction [src/core/output/outputStyleDecorate.ts:137-148]().
- `generateSummaryNotes`: Dynamically builds a list of exclusion rules based on the active configuration [src/core/output/outputStyleDecorate.ts:150-206]().

Sources: [src/core/output/outputStyleDecorate.ts:25-99](), [src/core/output/outputStyleDecorate.ts:101-113](), [src/core/output/outputStyleDecorate.ts:137-206]()

---

## Git Integration in Output

Repomix can include Git-specific metadata such as diffs and commit logs to provide temporal context to AI models.

### Git Diffs
If `output.git.includeDiffs` is enabled, the system captures working tree and staged changes [src/core/output/outputGenerate.ts:109-111](). These are rendered into the output based on the selected style:
- **XML**: Inside `<git_diffs>` with `<git_diff_work_tree>` and `<git_diff_staged>` tags [src/core/output/outputStyles/xmlStyle.ts:56-65]().
- **Markdown**: Under `# Git Diffs` using `diff` code blocks [src/core/output/outputStyles/markdownStyle.ts:53-65]().
- **Plain**: Separated by long equals-sign delimiters [src/core/output/outputStyles/plainStyle.ts:65-78]().

### Git Logs
When `output.git.includeLogs` is active, the output includes commit history [src/core/output/outputGenerate.ts:112-115](). Each commit entry includes the date, message, and list of affected files [src/core/output/outputStyles/markdownStyle.ts:70-79]().

Sources: [src/core/output/outputGenerate.ts:109-115](), [src/core/output/outputStyles/xmlStyle.ts:56-81](), [src/core/output/outputStyles/markdownStyle.ts:53-80]()

---

## Technical Constraints and Performance

### Template Caching
To optimize performance, compiled Handlebars templates are stored in `compiledTemplateCache` [src/core/output/outputGenerate.ts:27](). The `getCompiledTemplate` function ensures that a template for a specific style is only compiled once per execution [src/core/output/outputGenerate.ts:29-53]().

Title: "Template Caching Logic"
```mermaid
graph LR
    subgraph Template_Cache_System ["Template Cache System"]
        Call["getCompiledTemplate()<br/>(outputGenerate.ts)"]
        Map["compiledTemplateCache<br/>(outputGenerate.ts)"]
        Hit{"In Cache?"}
        Compile["Handlebars.compile()"]
        Style["getXmlTemplate()<br/>getMarkdownTemplate()<br/>getPlainTemplate()"]
    end

    Call --> Hit
    Hit -->|"Yes"| Return["TemplateDelegate"]
    Hit -->|"No"| Style
    Style --> Compile
    Compile --> Map
    Map --> Return
```

### Metrics Calculation
During generation, the system calculates line counts for each file via `calculateFileLineCounts` [src/core/output/outputGenerate.ts:67-82](). This metadata is passed to the `RenderContext` [src/core/output/outputGenerate.ts:98]() and can be used by templates or parsable builders to provide additional context to the AI.

Sources: [src/core/output/outputGenerate.ts:27-53](), [src/core/output/outputGenerate.ts:67-82](), [src/core/output/outputGenerate.ts:84-116]()

---

# Page: Remote Repository Processing

# Remote Repository Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/git/archiveEntryFilter.ts](src/core/git/archiveEntryFilter.ts)
- [src/core/git/gitHubArchive.ts](src/core/git/gitHubArchive.ts)
- [src/core/git/gitHubArchiveApi.ts](src/core/git/gitHubArchiveApi.ts)
- [src/core/git/gitMetadataEndpoint.ts](src/core/git/gitMetadataEndpoint.ts)
- [src/core/git/gitRemoteParse.ts](src/core/git/gitRemoteParse.ts)
- [src/core/git/gitRemoteUrl.ts](src/core/git/gitRemoteUrl.ts)
- [tests/core/git/archiveEntryFilter.test.ts](tests/core/git/archiveEntryFilter.test.ts)
- [tests/core/git/gitHubArchive.test.ts](tests/core/git/gitHubArchive.test.ts)
- [tests/core/git/gitHubArchiveApi.test.ts](tests/core/git/gitHubArchiveApi.test.ts)
- [tests/core/git/gitMetadataEndpoint.test.ts](tests/core/git/gitMetadataEndpoint.test.ts)
- [tests/core/git/gitRemoteParse.test.ts](tests/core/git/gitRemoteParse.test.ts)
- [website/client/src/de/guide/remote-repository-processing.md](website/client/src/de/guide/remote-repository-processing.md)
- [website/client/src/en/guide/remote-repository-processing.md](website/client/src/en/guide/remote-repository-processing.md)
- [website/client/src/es/guide/remote-repository-processing.md](website/client/src/es/guide/remote-repository-processing.md)
- [website/client/src/fr/guide/remote-repository-processing.md](website/client/src/fr/guide/remote-repository-processing.md)
- [website/client/src/it/guide/remote-repository-processing.md](website/client/src/it/guide/remote-repository-processing.md)
- [website/client/src/ja/guide/remote-repository-processing.md](website/client/src/ja/guide/remote-repository-processing.md)
- [website/client/src/ko/guide/remote-repository-processing.md](website/client/src/ko/guide/remote-repository-processing.md)
- [website/client/src/pt-br/guide/remote-repository-processing.md](website/client/src/pt-br/guide/remote-repository-processing.md)
- [website/client/src/ru/guide/remote-repository-processing.md](website/client/src/ru/guide/remote-repository-processing.md)
- [website/client/src/tr/guide/remote-repository-processing.md](website/client/src/tr/guide/remote-repository-processing.md)
- [website/client/src/zh-cn/guide/remote-repository-processing.md](website/client/src/zh-cn/guide/remote-repository-processing.md)
- [website/client/src/zh-tw/guide/remote-repository-processing.md](website/client/src/zh-tw/guide/remote-repository-processing.md)

</details>



## Purpose and Scope
This page details the implementation of Repomix's remote repository processing subsystem. It covers how remote Git and GitHub repositories are parsed, downloaded via streaming archives or shallow clones, validated under strict security constraints (including cloud metadata endpoint blocking), and integrated with trust management, configuration isolation, and fallback mechanisms.

Sources: [src/cli/actions/remoteAction.ts:21-105](), [src/core/git/gitRemoteParse.ts:52-129]()

## Overview and Supported Repository Formats
Remote repository processing is triggered when the `--remote` flag is provided or when an `owner/repo` shorthand matches a positional argument. The subsystem handles multiple repository formats, normalizing shorthand and explicit URLs before dispatching them to the appropriate retrieval handler.

| Format | Example | Description |
|--------|---------|-------------|
| GitHub Shorthand | `yamadashy/repomix` | Quickest way to target a repository [src/core/git/gitRemoteParse.ts:151-154](). |
| HTTPS URL | `https://github.com/user/repo` | Standard web URL [src/core/git/gitRemoteParse.ts:157-160](). |
| Branch URL | `.../tree/develop` | Targets a specific branch [src/core/git/gitRemoteParse.ts:171-173](). |
| Tag/Commit | `.../tree/v1.0.0` or `.../commit/SHA` | Targets a specific release or commit hash [src/core/git/gitRemoteParse.ts:171-173](). |
| Git SSH | `git@github.com:user/repo.git` | Standard Git SSH format [src/core/git/gitRemoteParse.ts:67-74](). |

Sources: [src/core/git/gitRemoteParse.ts:52-129](), [src/core/git/gitRemoteParse.ts:151-173]()

## Download Method Architecture & Bridge Diagram
The system attempts the most efficient download method first (GitHub Archive API streaming via `codeload.github.com`), falling back to a shallow Git clone if the archive download fails or if the target is not a GitHub repository.

Diagram 1: Natural Language Space to Code Entity Space - Remote Download Flow
```mermaid
flowchart TB
    Start["User CLI Input"] --> RunRemoteAction["runRemoteAction() \n src/cli/actions/remoteAction.ts"]
    RunRemoteAction --> ValidateConfig["path.isAbsolute(cliOptions.config) \n src/cli/actions/remoteAction.ts"]
    ValidateConfig --> ParseRepo["parseGitHubRepoInfo() \n src/core/git/gitRemoteParse.ts"]
    ParseRepo --> CheckArchive{"isArchiveDownloadSupported() \n src/core/git/gitHubArchive.ts"}
    
    CheckArchive -->|Yes| TryArchive["downloadGitHubArchive() \n src/core/git/gitHubArchive.ts"]
    TryArchive -->|Success| ExtractStream["Stream tar.gz to Disk via tarExtract() \n src/core/git/gitHubArchive.ts"]
    TryArchive -->|Fail| FallbackClone["execGitShallowClone() \n src/core/git/gitCommand.ts"]
    
    CheckArchive -->|No| FallbackClone
    
    ExtractStream --> TrustCheck["confirmRemoteConfigTrust() \n src/cli/prompts/remoteConfigTrustPrompt.ts"]
    FallbackClone --> TrustCheck
    TrustCheck --> RunDefault["runDefaultAction() \n src/cli/actions/defaultAction.ts"]
```
Sources: [src/core/git/gitHubArchive.ts:51-104](), [src/core/git/gitRemoteParse.ts:148-204]()

## GitHub Archive API & Fallback Mechanism
The archive downloader streams data directly from `codeload.github.com` via gzip extraction, filtering out binary entries to minimize disk I/O without writing temporary files to disk [src/core/git/gitHubArchive.ts:107-177]().

Key functions:
- `buildGitHubArchiveUrl()`: Constructs the primary archive URL using `codeload.github.com` [src/core/git/gitHubArchiveApi.ts:11-15]().
- `buildGitHubMasterArchiveUrl()`: Generates a fallback URL for the `master` branch when no explicit ref is provided [src/core/git/gitHubArchiveApi.ts:20-27]().
- `checkGitHubResponse()`: Validates HTTP responses, throwing structured `RepomixError` instances for 404, rate limits (403), or server faults [src/core/git/gitHubArchiveApi.ts:40-68]().

If errors occur during archive extraction, `downloadGitHubArchive` implements an exponential backoff retry mechanism (default 3 attempts) before failing over [src/core/git/gitHubArchive.ts:58-104]().

Sources: [src/core/git/gitHubArchive.ts:51-192](), [src/core/git/gitHubArchiveApi.ts:11-68]()

## Security, Metadata Endpoint Blocking, and Config Trust Systems
When processing remote repositories, Repomix enforces strict isolation and validation policies:
1. **Metadata Endpoint Blocking**: Repomix explicitly blocks attempts to clone from known cloud instance metadata endpoints (e.g., `169.254.169.254`, `metadata.google.internal`) [src/core/git/gitMetadataEndpoint.ts:18-22](). The `assertNotMetadataEndpoint()` function evaluates and normalizes hosts—handling IPv4 aliases, IPv6 literals, and trailing FQDN dots—to protect AI agents from prompt-injection-driven credential exfiltration [src/core/git/gitMetadataEndpoint.ts:83-126]().
2. **Config Path Validation**: When `--config` is passed alongside `--remote`, the path must be absolute to prevent loading an arbitrary configuration file [src/cli/actions/remoteAction.ts:38-44]().
3. **Local Config Skipping**: Local configuration files discovered inside the cloned repository are skipped by default (`skipLocalConfig: true`) to prevent arbitrary code execution via `repomix.config.ts`.
4. **Trust Prompt & Store**: Users can opt-in to trusting remote configs via `--remote-trust-config` or `REPOMIX_REMOTE_TRUST_CONFIG=true` [website/client/src/en/guide/remote-repository-processing.md:78-85]().

Diagram 2: Natural Language Space to Code Entity Space - Remote Config Trust Verification
```mermaid
flowchart TD
    ConfigLoaded["Local Config Found"] --> CheckTrustFlag["Remote Trust Enabled?"]
    CheckTrustFlag -->|Yes| AssertContained["assertConfigIsContained() \n src/cli/prompts/remoteConfigTrustPrompt.ts"]
    AssertContained --> ReadConfig["fs.readFile() (Raw Buffer)"]
    ReadConfig --> CalcHash["sha256(configContent) \n src/cli/prompts/remoteConfigTrustStore.ts"]
    CalcHash --> CheckStore["isRemoteConfigTrusted() \n src/cli/prompts/remoteConfigTrustStore.ts"]
    
    CheckStore -->|Trusted Match| Proceed["Load and Validate Config"]
    CheckStore -->|Mismatch or None| Sanitizer["sanitizeForDisplay() \n src/cli/prompts/remoteConfigTrustPrompt.ts"]
    Sanitizer --> Interactive["Interactive Clack Prompt \n @clack/prompts"]
    Interactive -->|User Chooses Always| StoreTrust["markRemoteConfigTrusted() \n src/cli/prompts/remoteConfigTrustStore.ts"]
    StoreTrust --> Proceed
    Interactive -->|User Declines| Abort["Throw OperationCancelledError \n src/shared/errorHandle.ts"]
```
Sources: [src/core/git/gitMetadataEndpoint.ts:18-22](), [src/core/git/gitMetadataEndpoint.ts:83-126]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llms-install.md](llms-install.md)
- [src/mcp/mcpServer.ts](src/mcp/mcpServer.ts)
- [src/mcp/prompts/packRemoteRepositoryPrompts.ts](src/mcp/prompts/packRemoteRepositoryPrompts.ts)
- [src/mcp/tools/attachPackedOutputTool.ts](src/mcp/tools/attachPackedOutputTool.ts)
- [tests/mcp/mcpServer.test.ts](tests/mcp/mcpServer.test.ts)
- [tests/mcp/tools/attachPackedOutputTool.test.ts](tests/mcp/tools/attachPackedOutputTool.test.ts)
- [website/client/src/de/guide/mcp-server.md](website/client/src/de/guide/mcp-server.md)
- [website/client/src/en/guide/mcp-server.md](website/client/src/en/guide/mcp-server.md)
- [website/client/src/es/guide/mcp-server.md](website/client/src/es/guide/mcp-server.md)
- [website/client/src/fr/guide/mcp-server.md](website/client/src/fr/guide/mcp-server.md)
- [website/client/src/hi/guide/mcp-server.md](website/client/src/hi/guide/mcp-server.md)
- [website/client/src/id/guide/mcp-server.md](website/client/src/id/guide/mcp-server.md)
- [website/client/src/ja/guide/mcp-server.md](website/client/src/ja/guide/mcp-server.md)
- [website/client/src/ko/guide/mcp-server.md](website/client/src/ko/guide/mcp-server.md)
- [website/client/src/pt-br/guide/mcp-server.md](website/client/src/pt-br/guide/mcp-server.md)
- [website/client/src/vi/guide/mcp-server.md](website/client/src/vi/guide/mcp-server.md)
- [website/client/src/zh-cn/guide/mcp-server.md](website/client/src/zh-cn/guide/mcp-server.md)
- [website/client/src/zh-tw/guide/mcp-server.md](website/client/src/zh-tw/guide/mcp-server.md)

</details>



This page documents the Model Context Protocol (MCP) server integration in Repomix, enabling AI assistants to directly interact with local and remote codebases on demand. When run in MCP server mode, Repomix acts as a persistent backend service communicating via stdio, exposing specialized tools and prompts for codebase packing, searching, filesystem exploration, and agent skill generation.

---

## 1. Core Architecture and Server Lifecycle

The MCP server is initialized via `createMcpServer` and executed via `runMcpServer` [src/mcp/mcpServer.ts:53-125](). It leverages the official `@modelcontextprotocol/sdk` to manage communication over `StdioServerTransport` [src/mcp/mcpServer.ts:2](). 

Depending on whether sandbox mode is enabled (`config.sandboxed`), the server conditionally registers a restricted or full suite of tools [src/mcp/mcpServer.ts:64-84]().

Title: MCP Server Initialization and Tool Registration Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        AI["AIAssistantClient"]
    end

    subgraph "Code Entity Space"
        CLI["cliRun.ts\nrunCli()"]
        RunServer["mcpServer.ts\nrunMcpServer()"]
        CreateServer["mcpServer.ts\ncreateMcpServer()"]
        Transport["StdioServerTransport\n@modelcontextprotocol/sdk"]
        ServerInst["McpServer\n@modelcontextprotocol/sdk"]
        
        subgraph "Tool Registrations"
            PackCode["packCodebaseTool.ts\nregisterPackCodebaseTool()"]
            ReadOut["readRepomixOutputTool.ts\nregisterReadRepomixOutputTool()"]
            GrepOut["grepRepomixOutputTool.ts\nregisterGrepRepomixOutputTool()"]
            PackRemote["packRemoteRepositoryTool.ts\nregisterPackRemoteRepositoryTool()"]
            GenSkill["generateSkillTool.ts\nregisterGenerateSkillTool()"]
            AttachOut["attachPackedOutputTool.ts\nregisterAttachPackedOutputTool()"]
            FsRead["fileSystemReadFileTool.ts\nregisterFileSystemReadFileTool()"]
            FsDir["fileSystemReadDirectoryTool.ts\nregisterFileSystemReadDirectoryTool()"]
        end
    end

    AI -->|"stdio transport"| Transport
    Transport --> ServerInst
    RunServer -->|"calls"| CreateServer
    CreateServer -->|"instantiates"| ServerInst
    ServerInst --> PackCode
    ServerInst --> ReadOut
    ServerInst --> GrepOut
    ServerInst --> PackRemote
    ServerInst --> GenSkill
    ServerInst --> AttachOut
    ServerInst --> FsRead
    ServerInst --> FsDir

    PackCode -->|"invokes"| CLI
    PackRemote -->|"invokes"| CLI
```
Sources: [src/mcp/mcpServer.ts:53-125]()

---

## 2. Server Modes and Configuration

Repomix can be run as an MCP server using the `--mcp` CLI flag [website/client/src/en/guide/mcp-server.md:15-19]().

### Sandbox Mode (`--sandbox`)
When exposed to untrusted clients or agents, the `--sandbox` flag confines all file operations to a single workspace root [website/client/src/en/guide/mcp-server.md:25-33](). 
- **Path Confinement**: All paths must be relative to the workspace root. Absolute paths, `~`, `..`, and Windows drive/UNC prefixes are rejected [website/client/src/en/guide/mcp-server.md:37]().
- **Tool Restriction**: Under sandbox mode, only read-only, root-confined tools are registered (`pack_codebase`, `read_repomix_output`, `grep_repomix_output`, `file_system_read_file`, and `file_system_read_directory`) [src/mcp/mcpServer.ts:72-75](). Network-dependent tools (remote packing), writing tools (skill generation), and arbitrary-path tools (attach) are disabled [src/mcp/mcpServer.ts:79-84]().

### Client Configuration Examples
To integrate the Repomix MCP server with AI editors and clients, configure your MCP client settings file:

**Cline / Claude Desktop (`cline_mcp_settings.json` / `claude_desktop_config.json`):**
```json
{
  "mcpServers": {
    "repomix": {
      "command": "npx",
      "args": [
        "-y",
        "repomix",
        "--mcp"
      ]
    }
  }
}
```

**Docker Configuration:**
```json
{
  "mcpServers": {
    "repomix-docker": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "ghcr.io/yamadashy/repomix",
        "--mcp"
      ]
    }
  }
}
```

Sources: [website/client/src/en/guide/mcp-server.md:13-124](), [src/mcp/mcpServer.ts:30-87]()

---

## 3. Available MCP Tools

Repomix registers up to 8 core tools depending on whether sandbox mode is active [src/mcp/mcpServer.ts:64-84]().

### Codebase Packing & Remote Tools

| Tool Name | Registration File | Description |
|-----------|-------------------|-------------|
| `pack_codebase` | `packCodebaseTool.ts` | Packages a local code directory into a consolidated XML/Markdown/JSON/Plain file [website/client/src/en/guide/mcp-server.md:130-132](). |
| `pack_remote_repository` | `packRemoteRepositoryTool.ts` | Clones and packages a remote GitHub repository or branch [website/client/src/en/guide/mcp-server.md:163-165](). *(Disabled in sandbox)* |

#### Parameter Matrix for `pack_codebase` / `pack_remote_repository`:
- `directory` / `remote` (Required): Target path or repository URL/specifier.
- `compress` (boolean, default: `false`): Enables Tree-sitter compression to reduce token usage by ~70% [website/client/src/en/guide/mcp-server.md:139]().
- `includePatterns` / `ignorePatterns` (string): Comma-separated fast-glob patterns [website/client/src/en/guide/mcp-server.md:140-141]().
- `outputPatterns` (array): Per-file inclusion levels (`{ pattern, compress, directoryStructureOnly }`) [website/client/src/en/guide/mcp-server.md:142]().
- `style` (string, default: `xml`): Output formatting style (`xml`, `markdown`, `json`, `plain`) [website/client/src/en/guide/mcp-server.md:144]().

### Output Access & Search Tools

| Tool Name | Registration File | Description |
|-----------|-------------------|-------------|
| `read_repomix_output` | `readRepomixOutputTool.ts` | Reads content from a registered output file ID, supporting partial line ranges (`startLine`, `endLine`) [website/client/src/en/guide/mcp-server.md:196-204](). |
| `grep_repomix_output` | `grepRepomixOutputTool.ts` | Searches packed output using JavaScript regular expressions with context line support [src/mcp/tools/grepRepomixOutputTool.ts:89-93](). |
| `attach_packed_output` | `attachPackedOutputTool.ts` | Registers and analyzes an existing packed output file or directory from the host filesystem [src/mcp/tools/attachPackedOutputTool.ts:18-44](). *(Disabled in sandbox)* |

### Filesystem & Skill Tools

| Tool Name | Registration File | Description |
|-----------|-------------------|-------------|
| `file_system_read_file` | `fileSystemReadFileTool.ts` | Reads a raw file within the workspace root [src/mcp/mcpServer.ts:73](). *(Sandbox-only)* |
| `file_system_read_directory` | `fileSystemReadDirectoryTool.ts` | Lists directory contents within the workspace root [src/mcp/mcpServer.ts:74](). *(Sandbox-only)* |
| `generate_skill` | `generateSkillTool.ts` | Generates Claude Agent Skills from codebases [src/mcp/mcpServer.ts:82](). *(Disabled in sandbox)* |

Sources: [src/mcp/mcpServer.ts:64-84](), [src/mcp/tools/attachPackedOutputTool.ts:18-44](), [website/client/src/en/guide/mcp-server.md:126-204]()

---

## 4. Prompts and Guidance

The MCP server registers prompt providers to assist AI agents in formulating correct requests. For instance, `registerPackRemoteRepositoryPrompt` provides structured guidance on how to fetch and analyze remote repositories [src/mcp/mcpServer.ts:80](), [src/mcp/prompts/packRemoteRepositoryPrompts.ts]().

Sources: [src/mcp/mcpServer.ts:80](), [src/mcp/prompts/packRemoteRepositoryPrompts.ts]()

---

## 5. Output Registry and Workspace Flow

Generated output files are managed through an internal runtime registry (`outputFileRegistry`) that maps unique `outputId` hashes to filesystem paths and security tracking flags [src/mcp/tools/mcpToolRuntime.ts:98-115]().

Title: MCP Registry and Temporary Workspace Data Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        Agent["AIAgentClient"]
    end

    subgraph "Code Entity Space"
        PackTool["packCodebaseTool.ts\npack_codebase"]
        RunCli["cliRun.ts\nrunCli()"]
        Runtime["mcpToolRuntime.ts\nregisterOutputFile()"]
        Registry["outputFileRegistry\nMap<outputId, OutputFileEntry>"]
        ReadTool["readRepomixOutputTool.ts\nread_repomix_output"]
        TempDir["TempWorkspace\n/tmp/repomix/mcp-outputs/"]
    end

    Agent -->|"1. Request pack"| PackTool
    PackTool -->|"2. Execute"| RunCli
    RunCli -->|"3. Output XML"| TempDir
    PackTool -->|"4. Register path"| Runtime
    Runtime -->|"5. Store entry"| Registry
    Agent -->|"6. Request read(outputId)"| ReadTool
    ReadTool -->|"7. Lookup path"| Registry
    Registry -->|"8. Return file path"| ReadTool
```
Sources: [src/mcp/tools/mcpToolRuntime.ts:98-115](), [src/mcp/tools/packCodebaseTool.ts:150-165]()

---

## 6. Security and Validation

Repomix enforces security via two primary layers:
1. **Path Scoping**: In sandbox mode, `resolveWithinRoot` ensures paths cannot traverse outside the workspace root, throwing a `PathScopeError` upon violation [src/mcp/tools/mcpToolRuntime.ts:23-40]().
2. **Content Scanning**: Files registered from untrusted or external paths undergo automated secret scanning via `runSecretLint` prior to being read or grepped [src/mcp/tools/readRepomixOutputTool.ts:88-97](), [src/mcp/tools/grepRepomixOutputTool.ts:144-145]().

Sources: [src/mcp/tools/mcpToolRuntime.ts:18-62](), [src/mcp/tools/readRepomixOutputTool.ts:88-97]()

---

# Page: Using Repomix with AI Assistants

# Using Repomix with AI Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/client/src/de/guide/faq.md](website/client/src/de/guide/faq.md)
- [website/client/src/de/guide/use-cases.md](website/client/src/de/guide/use-cases.md)
- [website/client/src/en/guide/faq.md](website/client/src/en/guide/faq.md)
- [website/client/src/es/guide/faq.md](website/client/src/es/guide/faq.md)
- [website/client/src/es/guide/use-cases.md](website/client/src/es/guide/use-cases.md)
- [website/client/src/fr/guide/faq.md](website/client/src/fr/guide/faq.md)
- [website/client/src/fr/guide/use-cases.md](website/client/src/fr/guide/use-cases.md)
- [website/client/src/hi/guide/faq.md](website/client/src/hi/guide/faq.md)
- [website/client/src/hi/guide/use-cases.md](website/client/src/hi/guide/use-cases.md)
- [website/client/src/id/guide/faq.md](website/client/src/id/guide/faq.md)
- [website/client/src/id/guide/use-cases.md](website/client/src/id/guide/use-cases.md)
- [website/client/src/it/guide/faq.md](website/client/src/it/guide/faq.md)
- [website/client/src/ja/guide/faq.md](website/client/src/ja/guide/faq.md)
- [website/client/src/ja/guide/use-cases.md](website/client/src/ja/guide/use-cases.md)
- [website/client/src/ko/guide/faq.md](website/client/src/ko/guide/faq.md)
- [website/client/src/ko/guide/use-cases.md](website/client/src/ko/guide/use-cases.md)
- [website/client/src/pt-br/guide/faq.md](website/client/src/pt-br/guide/faq.md)
- [website/client/src/pt-br/guide/use-cases.md](website/client/src/pt-br/guide/use-cases.md)
- [website/client/src/ru/guide/faq.md](website/client/src/ru/guide/faq.md)
- [website/client/src/tr/guide/faq.md](website/client/src/tr/guide/faq.md)
- [website/client/src/vi/guide/use-cases.md](website/client/src/vi/guide/use-cases.md)
- [website/client/src/zh-cn/guide/use-cases.md](website/client/src/zh-cn/guide/use-cases.md)
- [website/client/src/zh-tw/guide/use-cases.md](website/client/src/zh-tw/guide/use-cases.md)

</details>



This page covers best practices, architectural data flows, and configuration patterns for effectively using Repomix-generated output with AI assistants such as ChatGPT, Claude, Gemini, DeepSeek, Perplexity, Grok, and local LLMs. It details how Repomix packages codebases to fit within LLM context windows, how output formats map to specific AI models, and how to configure custom instructions and security checks.

For Model Context Protocol (MCP) server integration where AI assistants query local repositories interactively, see [website/client/src/en/guide/faq.md:24-32]().

Sources: [website/client/src/en/guide/faq.md:24-32]()

## Overview and Integration Architecture

Repomix transforms local or remote repository files into a single, structured, AI-consumable document through a configurable packaging pipeline [website/client/src/en/guide/faq.md:12-15](). The system bridges local code repositories and the context windows of Large Language Models (LLMs) by executing orchestration routines via `cliRun.ts` [src/cli/cliRun.ts:51-167](), `defaultAction.ts` [src/cli/actions/defaultAction.ts:79-156](), and `packager.ts` [src/core/packager.ts:14-15]().

Title: "Repomix to AI Assistant Data Flow"
```mermaid
flowchart LR
    subgraph InputSpace["\"Input Space\""]
        Repo["\"RepositoryFiles\""]
        Config["\"repomixConfig<br/>configLoad.ts\""]
        Stdin["\"stdinFileList<br/>cliRun.ts:76\""]
    end
    
    subgraph CodeEntitySpace["\"Code Entity Space Processing\""]
        CLI["\"cliRun<br/>cliRun.ts:51\""]
        DefaultAction["\"runDefaultAction<br/>defaultAction.ts:79\""]
        Pack["\"pack()<br/>packager.ts:14\""]
        Compress["\"codeCompress<br/>cliRun.ts:116\""]
        Security["\"securityCheck<br/>cliRun.ts:167\""]
        GitInt["\"gitIntegration<br/>cliRun.ts:143\""]
    end
    
    subgraph NaturalLanguageSpaceOutput["\"Natural Language Space Output\""]
        XML["\"XMLOutput<br/>configSchema.ts:15\""]
        MD["\"MarkdownOutput<br/>configSchema.ts:16\""]
        JSON["\"JSONOutput<br/>configSchema.ts:18\""]
        Plain["\"PlainOutput<br/>configSchema.ts:17\""]
    end
    
    subgraph AIAssistants["\"AI Assistants\""]
        Claude["\"Claude<br/>Best:XML/Markdown\""]
        ChatGPT["\"ChatGPT<br/>Best:Markdown/XML\""]
        Gemini["\"Gemini<br/>Best:Markdown\""]
        Grok["\"Grok<br/>Best:XML/MD\""]
    end
    
    Repo --> CLI
    Config --> CLI
    Stdin --> CLI
    CLI --> DefaultAction
    DefaultAction --> Pack
    Pack --> Security
    Pack --> GitInt
    Pack --> Compress
    Compress --> XML
    Compress --> MD
    Compress --> JSON
    Compress --> Plain
    
    XML --> Claude
    XML --> Grok
    MD --> ChatGPT
    MD --> Gemini
    JSON --> Other["\"OtherLLMs\""]
    Plain --> Other
```

Sources: [src/cli/cliRun.ts:51-167](), [src/cli/actions/defaultAction.ts:79-156](), [src/core/packager.ts:14-15](), [src/config/configSchema.ts:14-19](), [website/client/src/en/guide/faq.md:12-15]()

## Output Format Selection and AI Pairing

Different AI assistants favor specific input structures. Repomix supports four distinct output styles (`xml`, `markdown`, `json`, `plain`), configurable via CLI flags or configuration files [src/cli/cliRun.ts:104-104](). These configurations are validated against the `repomixOutputStyleSchema` defined in [src/config/configSchema.ts:6-7]().

### Format Comparison Matrix

| Format | CLI Flag | Best For | Contextual Awareness | Default Filename |
|--------|----------|----------|----------------------|------------------|
| **XML** | `--style xml` | Claude, ChatGPT, Grok | High (Default) | `repomix-output.xml` |
| **Markdown** | `--style markdown` | Gemini, ChatGPT | Medium | `repomix-output.md` |
| **JSON** | `--style json` | Programmatic access | Very High | `repomix-output.json` |
| **Plain** | `--style plain` | Simple queries | Low | `repomix-output.txt` |

Sources: [src/cli/cliRun.ts:104-104](), [src/config/configSchema.ts:6-19](), [website/client/src/en/guide/faq.md:102-110]()

### XML Format (Default)

XML is recommended for advanced LLMs due to hierarchical tags that structure metadata and code separation. Frontier models parse XML tags effectively to distinguish between system instructions, directory trees, and file contents.

Title: "XML Output Structure Mapping"
```mermaid
graph TB
    subgraph CodeEntitySpace["\"Code Entity Space\""]
        PackResult["\"PackResult<br/>packager.ts:14\""]
        FileMetrics["\"TokenCountTree<br/>cliRun.ts:79\""]
        GitData["\"GitIntegration<br/>cliRun.ts:143\""]
    end

    subgraph NaturalLanguageSpaceXMLTags["\"Natural Language Space XML Tags\""]
        XMLOutput["\"repomix-output.xml\""]
        FileSummary["\"file_summary<br/>Metadata\""]
        DirStructure["\"directory_structure<br/>Tree\""]
        Files["\"files<br/>Container\""]
        FileTag["\"file_path_content<br/>Content\""]
    end
    
    PackResult --> XMLOutput
    FileMetrics --> FileSummary
    GitData --> FileSummary
    XMLOutput --> FileSummary
    XMLOutput --> DirStructure
    XMLOutput --> Files
    Files --> FileTag
```

Sources: [src/core/packager.ts:14-15](), [src/cli/cliRun.ts:79-144](), [website/client/src/en/guide/faq.md:102-110]()

## Optimizing for Context Limits and Token Economy

For large codebases, context window limits can be reached quickly. Repomix provides multiple optimization features:

1. **Code Compression**: The `--compress` option uses Tree-sitter integration to extract essential structures (classes, functions, interfaces), lowering token counts while keeping architectural maps intact [src/cli/cliRun.ts:116-118]().
2. **Token Counting and Visualization**: The `--token-count-tree` option reports token distribution across projects [src/cli/cliRun.ts:79-80](). You can target heavy files with a threshold like `repomix --token-count-tree 1000` [website/client/src/en/guide/faq.md:164-164]().
3. **Output Splitting**: Use `--split-output` to segment outputs automatically into part files when hitting platform size boundaries (e.g., `1mb`) [src/cli/cliRun.ts:129-133]().
4. **File Selection and Cleaning**: Narrow scope using `--include`, `--ignore`, stdin input lists [src/cli/cliRun.ts:76-161](), and clean boilerplate via `--remove-comments` and `--remove-empty-lines` [src/cli/cliRun.ts:123-124]().

Sources: [src/cli/cliRun.ts:76-161](), [website/client/src/en/guide/faq.md:130-167]()

## Custom Instructions and Project Guidance

To ensure AI assistants adhere to specific coding standards, architecture notes, or review criteria when reading packed outputs, you can inject custom instructions [website/client/src/en/guide/faq.md:122-126](). 

Configure `output.instructionFilePath` or inline header instructions in `repomix.config.json`:

```json
{
  "output": {
    "instructionFilePath": "AI_INSTRUCTIONS.md"
  }
}
```

This guarantees that every generated package leads with project-specific guidance before presenting the file summary and directory structure.

Sources: [website/client/src/en/guide/faq.md:122-126]()

## Practical AI Workflows and Agent Integration

Repomix output enables comprehensive repository interactions across different engineering tasks, ranging from one-off file uploads to persistent MCP and Agent Skill workflows [website/client/src/en/guide/faq.md:22-58]().

| Category | Use Case | Example Workflow / Command |
|----------|----------|----------------------------|
| **Interactive CLI / LLM Tools** | Simon Willison's `llm` CLI | `npx repomix && llm -m claude-3.5-sonnet -t "Review codebase" -f repomix-output.xml` [website/client/src/en/guide/faq.md:24-25]() |
| **Remote Repositories** | Analyzing public libraries without cloning | `npx repomix --remote owner/repo --include "src/**"` [website/client/src/en/guide/faq.md:72-88]() |
| **Agent Integration** | Hermes Agent / OpenClaw stdio MCP | Add repomix stdio config to `~/.hermes/config.yaml` [website/client/src/en/guide/faq.md:34-43]() |

Sources: [website/client/src/en/guide/faq.md:22-58](), [website/client/src/zh-cn/guide/use-cases.md:29-37]()

## Security, Sanitization, and Privacy Best Practices

1. **Security Check**: Secretlint integration detects known credential and token formats, omitting them from outputs by default through `repomixConfigDefaultSchema` [src/config/configSchema.ts:217-217]().
2. **Ignore Patterns**: Git-aware scanning respects `.gitignore`, `.ignore`, and `.repomixignore` [src/cli/cliRun.ts:161-161]().
3. **Remote Trust**: Remote repository processing prompts for trust configuration or requires explicit approval to prevent executing arbitrary configurations from external repositories [src/cli/actions/defaultAction.ts:40-49]().

Sources: [src/config/configSchema.ts:217-217](), [src/cli/cliRun.ts:161-161](), [src/cli/actions/defaultAction.ts:40-49]()

---

# Page: File Selection and Filtering

# File Selection and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/base.instructions.md](.github/instructions/base.instructions.md)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [src/cli/actions/migrationAction.ts](src/cli/actions/migrationAction.ts)
- [src/config/defaultIgnore.ts](src/config/defaultIgnore.ts)
- [src/core/file/fileSearch.ts](src/core/file/fileSearch.ts)
- [src/core/file/fileStdin.ts](src/core/file/fileStdin.ts)
- [tests/cli/actions/migrationAction.test.ts](tests/cli/actions/migrationAction.test.ts)
- [tests/core/file/fileSearch.test.ts](tests/core/file/fileSearch.test.ts)
- [tests/core/file/fileSearchConfineSymlink.test.ts](tests/core/file/fileSearchConfineSymlink.test.ts)
- [tests/core/file/fileStdin.test.ts](tests/core/file/fileStdin.test.ts)
- [tests/integration-tests/fixtures/packager/inputs/simple-project/build/test.js](tests/integration-tests/fixtures/packager/inputs/simple-project/build/test.js)
- [tests/integration-tests/fixtures/packager/inputs/simple-project/src/build/test.js](tests/integration-tests/fixtures/packager/inputs/simple-project/src/build/test.js)
- [tests/mcp/tools/sandbox.contract.test.ts](tests/mcp/tools/sandbox.contract.test.ts)

</details>



This page describes the file selection and filtering system in Repomix, which determines which files from a repository are included in or excluded from the generated output. This system implements a multi-layered pattern matching approach with configurable priorities, ensuring that AI models receive relevant code while ignoring noise, sensitive data, and out-of-scope files.

For configuration options related to file filtering, see [2.2. Configuration System](). For information about how filtered files are processed after selection, see [3.2. File System and Search Operations]().

---

## Overview

The file selection system in Repomix uses glob patterns to include files and multiple ignore pattern sources to exclude files. The primary entry point is the `searchFiles` function in `src/core/file/fileSearch.ts`, which orchestrates the entire filtering pipeline [src/core/file/fileSearch.ts:128-133](). Additionally, users can pipe file lists dynamically via stdin using `readFilePathsFromStdin` in `src/core/file/fileStdin.ts` [src/core/file/fileStdin.ts:69-75]().

**Key Components:**
- **Include Patterns**: Specify which files to process using glob patterns [src/core/file/fileSearch.ts:130]().
- **Ignore Patterns**: A multi-source exclusion system merging local, global, and default patterns [src/config/defaultIgnore.ts:1-163]().
- **Stdin Input Processing**: Direct ingestion and path resolution of piped file streams [src/core/file/fileStdin.ts:21-36]().
- **Permission & Sandbox Validation**: Ensures directory access rights [src/core/file/fileSearch.ts:144-150]() and path confinement via `confineToBaseDir` [tests/core/file/fileSearch.test.ts:167-175]().
- **Special Handling**: Logic for Git worktrees [src/core/file/fileSearch.ts:46-58]() and empty directories [src/core/file/fileSearch.ts:30-43]().

### File Discovery Data Flow

The following diagram illustrates how the system transitions from configuration inputs to the final list of discovered files, mapping natural language concepts to core code entities.

Title: "File Discovery Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        InputConfig[""Configuration Inputs""]
        FileSystem[""Target Directory""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        searchFiles[""searchFiles() (fileSearch.ts:128)""]
        pathCheck[""fs.stat() / checkDirectoryPermissions() (fileSearch.ts:135)""]
        normalizeGlobPattern[""normalizeGlobPattern() (fileSearch.ts:78)""]
        escapeGlobPattern[""escapeGlobPattern() (fileSearch.ts:64)""]
        globby[""globby() (fileSearch.ts:4)""]
        sortPaths[""sortPaths() (filePathSort.ts:12)""]
        FileSearchResult[""FileSearchResult (fileSearch.ts:16)""]
    end

    InputConfig --> searchFiles
    FileSystem --> searchFiles
    searchFiles --> pathCheck
    searchFiles --> normalizeGlobPattern
    searchFiles --> escapeGlobPattern
    escapeGlobPattern --> globby
    normalizeGlobPattern --> globby
    globby --> sortPaths
    sortPaths --> FileSearchResult
```

Sources: [src/core/file/fileSearch.ts:4-169]()

---

## Include Patterns

Include patterns specify which files should be considered for processing. They use glob pattern syntax and are evaluated through the `globby` library [src/core/file/fileSearch.ts:4]().

### Configuration Sources

Include patterns can come from multiple sources, merged in order of priority:

1. **Config file `include` array**: `RepomixConfigMerged.include` [src/core/file/fileSearch.ts:130]().
2. **Explicit files from CLI/Stdin**: Files passed via the `explicitFiles` parameter [src/core/file/fileSearch.ts:131]().
3. **Default fallback**: `['**/*']` if no patterns are specified.

### Pattern Escaping

Special characters in paths (such as parentheses in framework directories) are escaped to prevent incorrect glob interpretation using `escapeGlobPattern` [src/core/file/fileSearch.ts:64-69]():

| Character | Escaped As | Reason |
|-----------|-----------|--------|
| `\` | `\\` | Backslash escape [src/core/file/fileSearch.ts:66]() |
| `(` | `\(` | Prevents glob grouping [src/core/file/fileSearch.ts:68]() |
| `)` | `\)` | Prevents glob grouping [src/core/file/fileSearch.ts:68]() |
| `[` | `\[` | Prevents glob character class [src/core/file/fileSearch.ts:68]() |
| `]` | `\]` | Prevents glob character class [src/core/file/fileSearch.ts:68]() |

**Note:** Curly braces `{}` are not escaped as they are intentionally used for glob alternatives [src/core/file/fileSearch.ts:68]().

Sources: [src/core/file/fileSearch.ts:64-90]()

---

## Ignore Pattern Sources and Priority

Repomix implements a multi-level ignore pattern hierarchy. Custom patterns and specific ignore files are merged to create a comprehensive exclusion list.

### Priority Order (Highest to Lowest)

1. **Custom Patterns (`ignore.customPatterns`)**: Specified directly in configuration or via CLI flags.
2. **`.repomixignore` File**: Repomix-specific ignore file, always checked if present [src/core/file/fileSearch.ts:25]().
3. **`.ignore` File**: Tool-agnostic ignore file controlled by `config.ignore.useDotIgnore` [src/core/file/fileSearch.ts:25]().
4. **`.gitignore` File**: Git standard ignore file, handled via `globby`'s gitignore option [src/core/file/fileSearch.ts:25](). Rules inside `.gitignore` are also deferred and post-filtered via `filterDeferredIgnoredFiles` [src/core/file/fileSearch.ts:109-125]().
5. **Default Patterns**: Built-in exclusions defined in `defaultIgnoreList` covering dependency directories (`node_modules`), build artifacts, logs, and sensitive files [src/config/defaultIgnore.ts:1-163]().

Sources: [src/core/file/fileSearch.ts:25](), [src/core/file/fileSearch.ts:109-125](), [src/config/defaultIgnore.ts:1-163]()

---

## Stdin Input Processing

When using the `--stdin` flag, Repomix bypasses standard glob searching and instead reads file paths piped from standard input. This enables seamless integration with tools like `git status`, `find`, or interactive fuzzy finders like `fzf`.

### Implementation Details

Stdin processing is managed by `readFilePathsFromStdin` in `src/core/file/fileStdin.ts`, which executes the following pipeline [src/core/file/fileStdin.ts:69-75]():
1. **TTY Check**: Throws a `RepomixError` if executed interactively in a TTY terminal without piped data [src/core/file/fileStdin.ts:81-84]().
2. **Stream Reading**: Collects lines asynchronously using `readLinesFromStream` until EOF [src/core/file/fileStdin.ts:43-62]().
3. **Line Filtering**: `filterValidLines` trims whitespace, drops empty lines, and ignores comment lines starting with `#` [src/core/file/fileStdin.ts:21-23]().
4. **Path Resolution & Deduplication**: `resolveAndDeduplicatePaths` converts relative paths into absolute paths based on `cwd` and removes duplicates using a JavaScript `Set` [src/core/file/fileStdin.ts:28-36]().

Title: "Stdin Input Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        StdinStream[""Piped Stdin Stream""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        readFilePathsFromStdin[""readFilePathsFromStdin() (fileStdin.ts:69)""]
        readLinesFromStream[""readLinesFromStream() (fileStdin.ts:43)""]
        filterValidLines[""filterValidLines() (fileStdin.ts:21)""]
        resolveAndDeduplicatePaths[""resolveAndDeduplicatePaths() (fileStdin.ts:28)""]
        StdinFileResult[""StdinFileResult (fileStdin.ts:7)""]
    end

    StdinStream --> readFilePathsFromStdin
    readFilePathsFromStdin --> readLinesFromStream
    readLinesFromStream --> filterValidLines
    filterValidLines --> resolveAndDeduplicatePaths
    resolveAndDeduplicatePaths --> StdinFileResult
```

Sources: [src/core/file/fileStdin.ts:21-116](), [tests/core/file/fileStdin.test.ts:18-105]()

---

## Pattern Normalization and Sandbox Confinement

### Pattern Normalization
Before patterns are used for filtering, they undergo normalization via `normalizeGlobPattern` to ensure consistent cross-platform behavior [src/core/file/fileSearch.ts:78-90]():
- Trailing slashes are stripped (except `**/`) [src/core/file/fileSearch.ts:80-82]().
- Paths starting with `**/folder` are normalized to `**/folder/**` [src/core/file/fileSearch.ts:85-87]().

### Git Worktree Support
Git worktrees use a reference file rather than a directory for `.git`. Repomix detects worktrees via `isGitWorktreeRef` so that git reference files are correctly handled without throwing directory errors [src/core/file/fileSearch.ts:46-58]().

### Sandbox Confinement (`confineToBaseDir`)
To prevent path traversal exploits (especially when operating via Model Context Protocol or untrusted remote inputs), `searchFiles` accepts a `confineToBaseDir` flag [src/core/file/fileSearch.ts:133](). Any file matching glob patterns that resolves outside `rootDir` (including symlink escapes) is explicitly dropped [tests/core/file/fileSearch.test.ts:167-175](), [tests/core/file/fileSearchConfineSymlink.test.ts:8-14]().

Sources: [src/core/file/fileSearch.ts:46-90](), [tests/core/file/fileSearch.test.ts:167-175](), [tests/core/file/fileSearchConfineSymlink.test.ts:8-14]()

---

## Summary of Filtering Logic

| Feature | Implementation | Source |
|---------|----------------|--------|
| **Core Search** | `searchFiles` | [src/core/file/fileSearch.ts:128]() |
| **Stdin Input** | `readFilePathsFromStdin` | [src/core/file/fileStdin.ts:69]() |
| **Line Filtering** | `filterValidLines` | [src/core/file/fileStdin.ts:21]() |
| **Path Resolution** | `resolveAndDeduplicatePaths` | [src/core/file/fileStdin.ts:28]() |
| **Glob Matching** | `globby` library | [src/core/file/fileSearch.ts:4]() |
| **Default List** | `defaultIgnoreList` | [src/config/defaultIgnore.ts:1]() |
| **Worktree Check** | `isGitWorktreeRef` | [src/core/file/fileSearch.ts:46]() |
| **Sandbox Backstop** | `confineToBaseDir` | [tests/core/file/fileSearch.test.ts:167]() |

Sources: [src/core/file/fileSearch.ts:1-549](), [src/core/file/fileStdin.ts:1-116](), [src/config/defaultIgnore.ts:1-163]()

---

# Page: Agent Skills Generation

# Agent Skills Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/output/outputStyleUtils.ts](src/core/output/outputStyleUtils.ts)
- [src/core/skill/packSkill.ts](src/core/skill/packSkill.ts)
- [src/core/skill/skillSectionGenerators.ts](src/core/skill/skillSectionGenerators.ts)
- [src/core/skill/skillStyle.ts](src/core/skill/skillStyle.ts)
- [src/core/skill/skillTechStack.ts](src/core/skill/skillTechStack.ts)
- [src/core/skill/skillUtils.ts](src/core/skill/skillUtils.ts)
- [src/core/skill/writeSkillOutput.ts](src/core/skill/writeSkillOutput.ts)
- [src/mcp/tools/generateSkillTool.ts](src/mcp/tools/generateSkillTool.ts)
- [tests/core/skill/packSkill.test.ts](tests/core/skill/packSkill.test.ts)
- [tests/core/skill/skillSectionGenerators.test.ts](tests/core/skill/skillSectionGenerators.test.ts)
- [tests/core/skill/skillStyle.test.ts](tests/core/skill/skillStyle.test.ts)
- [tests/core/skill/skillTechStack.test.ts](tests/core/skill/skillTechStack.test.ts)
- [tests/core/skill/skillUtils.test.ts](tests/core/skill/skillUtils.test.ts)
- [tests/core/skill/writeSkillOutput.test.ts](tests/core/skill/writeSkillOutput.test.ts)
- [website/client/src/de/guide/agent-skills-generation.md](website/client/src/de/guide/agent-skills-generation.md)
- [website/client/src/en/guide/agent-skills-generation.md](website/client/src/en/guide/agent-skills-generation.md)
- [website/client/src/es/guide/agent-skills-generation.md](website/client/src/es/guide/agent-skills-generation.md)
- [website/client/src/fr/guide/agent-skills-generation.md](website/client/src/fr/guide/agent-skills-generation.md)
- [website/client/src/hi/guide/agent-skills-generation.md](website/client/src/hi/guide/agent-skills-generation.md)
- [website/client/src/id/guide/agent-skills-generation.md](website/client/src/id/guide/agent-skills-generation.md)
- [website/client/src/ja/guide/agent-skills-generation.md](website/client/src/ja/guide/agent-skills-generation.md)
- [website/client/src/ko/guide/agent-skills-generation.md](website/client/src/ko/guide/agent-skills-generation.md)
- [website/client/src/pt-br/guide/agent-skills-generation.md](website/client/src/pt-br/guide/agent-skills-generation.md)
- [website/client/src/vi/guide/agent-skills-generation.md](website/client/src/vi/guide/agent-skills-generation.md)
- [website/client/src/zh-cn/guide/agent-skills-generation.md](website/client/src/zh-cn/guide/agent-skills-generation.md)
- [website/client/src/zh-tw/guide/agent-skills-generation.md](website/client/src/zh-tw/guide/agent-skills-generation.md)

</details>



## Purpose and Scope

Repomix provides the `--skill-generate` feature to package local or remote codebases into [Claude Agent Skills](https://docs.anthropic.com/en/docs/claude-code/skills) format [website/client/src/en/guide/agent-skills-generation.md:8-8](). Instead of generating a single monolithic file, Agent Skills generation builds a structured multi-file directory optimized for progressive disclosure, AI comprehension, and grep-friendly searching [website/client/src/en/guide/agent-skills-generation.md:12-12](). This page documents the generated structure, CLI options, storage workflows, internal architecture, tech stack detection, security validations, and MCP integration.

Sources: [website/client/src/en/guide/agent-skills-generation.md:8-12]()

## Basic Usage and CLI Options

The skill generation feature is invoked via CLI flags, supporting local directories, specific subpaths, and remote repositories [website/client/src/en/guide/agent-skills-generation.md:21-32]().

### CLI Options
| Option | Description |
| --- | --- |
| `--skill-generate [name]` | Enable skill generation and optionally specify a custom skill name [website/client/src/en/guide/agent-skills-generation.md:23-26](). |
| `--skill-output <path>` | Specify the target output directory directly, bypassing interactive prompts [website/client/src/en/guide/agent-skills-generation.md:55-56](). |
| `-f, --force` | Skip confirmation prompts (such as directory overwrite warnings) [website/client/src/en/guide/agent-skills-generation.md:58-59](). |

Sources: [website/client/src/en/guide/agent-skills-generation.md:17-69]()

## Storage Locations and Prompt Workflows

When running interactively, Repomix prompts users to select a storage location via `promptSkillLocation` [src/cli/prompts/skillPrompts.ts:47-70](). 

### Storage Locations
Repomix resolves skill output directories into two primary locations managed by `getSkillBaseDir` [src/cli/prompts/skillPrompts.ts:23-28]():
1. **Personal Skills**: Saved to `~/.claude/skills/`, making them available across all local projects [src/cli/prompts/skillPrompts.ts:24-26]().
2. **Project Skills**: Saved to `<project-root>/.claude/skills/`, allowing team sharing via version control [src/cli/prompts/skillPrompts.ts:27-28]().

### Non-Interactive and Overwrite Handling
For automated pipelines or CI environments, `prepareSkillDir` validates whether the target path exists, throwing a `RepomixError` if the directory already exists unless `--force` is provided [src/cli/prompts/skillPrompts.ts:110-139](). If `--force` is active, the existing directory is recursively removed before regeneration [src/cli/prompts/skillPrompts.ts:127-128]().

Sources: [src/cli/prompts/skillPrompts.ts:23-139]()

## System Architecture and Execution Pipeline

The skill generation pipeline is orchestrated in `packSkill.ts`, coordinating file processing, dependency detection, statistics computation, and Handlebars-based template rendering [src/core/skill/packSkill.ts:190-205]().

### Data Flow Diagram: Generation Pipeline

Title: "Repomix Skill Generation Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        User["UserCLICommand"]
        Claude["ClaudeAIAssistant"]
    end

    subgraph CodeEntitySpace
        Files["ProcessedFile[]"]
        Packer["packSkill.ts:packSkill"]
        Detector["skillTechStack.ts:detectTechStack"]
        Sections["skillSectionGenerators.ts"]
        Writer["writeSkillOutput.ts:writeSkillOutput"]
    end

    User -->|"--skill-generate"| Packer
    Files --> Packer
    Packer --> Detector
    Detector -->| "TechStackInfo[]" | Sections
    Sections -->| "MarkdownStrings" | Writer
    Writer -->| "FileSystemOperations" | SkillDir[".claude/skills/name/"]
    SkillDir -->| "ImportAndReference" | Claude
```
Sources: [src/core/skill/packSkill.ts:190-217](), [src/core/skill/skillTechStack.ts:26-38](), [src/core/skill/writeSkillOutput.ts:23-23]()

### Logic and Implementation
The generation process follows a two-step rendering architecture to compute final token metrics before generating the `SKILL.md` entry point [src/core/skill/packSkill.ts:67-69]():
1. **Reference Generation**: `generateSkillReferences` constructs the core content files (`summary.md`, `project-structure.md`, `files.md`, and optional `tech-stacks.md`). It validates and normalizes the skill name via `validateSkillName` and determines the project title using `generateProjectName` [src/core/skill/packSkill.ts:70-89]().
2. **Metadata Generation**: `generateSkillMdFromReferences` compiles `SKILL.md` using the collected references and total token metrics calculated by `calculateMetrics` [src/core/skill/packSkill.ts:149-162]().

Sources: [src/core/skill/packSkill.ts:70-168](), [src/core/skill/skillUtils.ts:26-65]()

## Generated Directory Structure and File Generators

Generated skill packages adhere to a strict layout containing an entry point metadata file and a references subdirectory [website/client/src/en/guide/agent-skills-generation.md:72-82]().

| File | Code Generator | Purpose |
| --- | --- | --- |
| `SKILL.md` | `generateSkillMd` | Main metadata, token counts, version info, and usage instructions [src/core/skill/skillStyle.ts:109-113](). |
| `references/summary.md` | `generateSummarySection` | Project overview, statistics breakdown, and layout guidelines [src/core/skill/skillSectionGenerators.ts:13-48](). |
| `references/project-structure.md` | `generateStructureSection` | Directory tree annotated with per-file line counts [src/core/skill/skillSectionGenerators.ts:54-71](). |
| `references/files.md` | `generateFilesSection` | Concatenated file contents with path headers for grep searchability [src/core/skill/skillSectionGenerators.ts:77-94](). |
| `references/tech-stacks.md` | `generateTechStackMd` | Detected languages, frameworks, and dependency manifests [src/core/skill/skillTechStack.ts:26-38](). |

Sources: [website/client/src/en/guide/agent-skills-generation.md:72-92](), [src/core/skill/skillStyle.ts:109-113](), [src/core/skill/skillSectionGenerators.ts:13-94]()

## Tech Stack Detection System

Repomix automatically detects underlying technology stacks by scanning processed files for standard dependency manifests [src/core/skill/skillTechStack.ts:26-38]().

### Supported Ecosystems
The dependency registry maps manifest filenames to dedicated parsing functions [src/core/skill/skillTechStack.ts:26-38]():
* **Node.js**: `package.json` (extracts `dependencies`, `devDependencies`, `packageManager`, and infers frontend/backend frameworks) [src/core/skill/skillTechStack.ts:40-94]().
* **Python**: `requirements.txt`, `pyproject.toml`, and `Pipfile` [src/core/skill/skillTechStack.ts:96-167]().
* **Go**: `go.mod` [src/core/skill/skillTechStack.ts:169-192]().
* **Rust**: `Cargo.toml` [src/core/skill/skillTechStack.ts:194-210]().
* **Other**: Java (`pom.xml`, `build.gradle`), PHP (`composer.json`), and Ruby (`Gemfile`) [src/core/skill/skillTechStack.ts:33-37]().

### Detection Data Flow

Title: "Tech Stack Detection Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserQuery["ProjectAnalysisRequest"]
        Assistant["AIAssistantIntegration"]
    end

    subgraph CodeEntitySpace
        PJ["packageJsonFile"]
        RT["requirementsTxtFile"]
        GM["goModFile"]
        DTS["skillTechStack.ts:detectTechStack"]
        PPJ["skillTechStack.ts:parsePackageJson"]
        PRT["skillTechStack.ts:parseRequirementsTxt"]
        PGM["skillTechStack.ts:parseGoMod"]
        TSI["TechStackInfo"]
    end

    UserQuery --> PJ & RT & GM
    PJ --> PPJ
    RT --> PRT
    GM --> PGM
    PPJ & PRT & PGM --> DTS
    DTS --> TSI
    TSI --> Assistant
```
Sources: [src/core/skill/skillTechStack.ts:26-192](), [tests/core/skill/skillTechStack.test.ts:126-152]()

## Security and Validation Mechanisms

To ensure robust handling of user-provided or auto-generated skill names, `validateSkillName` enforces strict safety invariants [src/core/skill/skillUtils.ts:26-44]():
* **Path Traversal Protection**: Rejects any name containing path separators (`/`, `\`) or null bytes (`\0`) [src/core/skill/skillUtils.ts:28-30]().
* **Dot-Only Rejection**: Rejects names consisting solely of dots (`.`, `..`) [src/core/skill/skillUtils.ts:33-35]().
* **Normalization**: Converts strings to kebab-case via `toKebabCase` and truncates names to a maximum length of 64 characters [src/core/skill/skillUtils.ts:11-43]().

Sources: [src/core/skill/skillUtils.ts:11-44]()

## Model Context Protocol (MCP) Integration

The Agent Skills feature is exposed directly to AI agents through the Model Context Protocol server via the `generate_skill` tool [src/mcp/tools/generateSkillTool.ts:48-50]().

### `generate_skill` Tool Implementation
The tool allows AI assistants to autonomously package repositories into project skills [src/mcp/tools/generateSkillTool.ts:52-67]().

* **Input Schema**: Expects an absolute `directory` path, an optional `skillName`, a `compress` flag (Tree-sitter), and glob pattern filters (`includePatterns`, `ignorePatterns`) [src/mcp/tools/generateSkillTool.ts:12-38]().
* **Execution Flow**: Validates that paths are absolute and normalized, checks target accessibility, computes or validates the skill name using `validateSkillName`, and invokes execution routines under the hood [src/mcp/tools/generateSkillTool.ts:79-130]().
* **Safety Checks**: Because MCP execution is non-interactive, the tool explicitly verifies via `fs.access` whether the target skill directory already exists, returning an error response if a collision is detected to prevent accidental overwrites [src/mcp/tools/generateSkillTool.ts:109-117]().

Sources: [src/mcp/tools/generateSkillTool.ts:12-151](), [src/cli/prompts/skillPrompts.ts:23-28]()

---

# Page: Claude Code Plugins

# Claude Code Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude/plugins/repomix-commands/.claude-plugin/plugin.json](.claude/plugins/repomix-commands/.claude-plugin/plugin.json)
- [.claude/plugins/repomix-commands/commands/pack-local.md](.claude/plugins/repomix-commands/commands/pack-local.md)
- [.claude/plugins/repomix-commands/commands/pack-remote.md](.claude/plugins/repomix-commands/commands/pack-remote.md)
- [.claude/plugins/repomix-explorer/.claude-plugin/plugin.json](.claude/plugins/repomix-explorer/.claude-plugin/plugin.json)
- [.claude/plugins/repomix-explorer/agents/explorer.md](.claude/plugins/repomix-explorer/agents/explorer.md)
- [.claude/plugins/repomix-explorer/commands/explore-local.md](.claude/plugins/repomix-explorer/commands/explore-local.md)
- [.claude/plugins/repomix-explorer/commands/explore-remote.md](.claude/plugins/repomix-explorer/commands/explore-remote.md)
- [.claude/plugins/repomix-mcp/.claude-plugin/plugin.json](.claude/plugins/repomix-mcp/.claude-plugin/plugin.json)
- [.claude/plugins/repomix-mcp/.mcp.json](.claude/plugins/repomix-mcp/.mcp.json)
- [website/client/src/de/guide/claude-code-plugins.md](website/client/src/de/guide/claude-code-plugins.md)
- [website/client/src/en/guide/claude-code-plugins.md](website/client/src/en/guide/claude-code-plugins.md)
- [website/client/src/en/guide/repomix-explorer-skill.md](website/client/src/en/guide/repomix-explorer-skill.md)
- [website/client/src/es/guide/claude-code-plugins.md](website/client/src/es/guide/claude-code-plugins.md)
- [website/client/src/fr/guide/claude-code-plugins.md](website/client/src/fr/guide/claude-code-plugins.md)
- [website/client/src/hi/guide/claude-code-plugins.md](website/client/src/hi/guide/claude-code-plugins.md)
- [website/client/src/id/guide/claude-code-plugins.md](website/client/src/id/guide/claude-code-plugins.md)
- [website/client/src/ja/guide/claude-code-plugins.md](website/client/src/ja/guide/claude-code-plugins.md)
- [website/client/src/ja/guide/repomix-explorer-skill.md](website/client/src/ja/guide/repomix-explorer-skill.md)
- [website/client/src/ko/guide/claude-code-plugins.md](website/client/src/ko/guide/claude-code-plugins.md)
- [website/client/src/pt-br/guide/claude-code-plugins.md](website/client/src/pt-br/guide/claude-code-plugins.md)
- [website/client/src/vi/guide/claude-code-plugins.md](website/client/src/vi/guide/claude-code-plugins.md)
- [website/client/src/zh-cn/guide/claude-code-plugins.md](website/client/src/zh-cn/guide/claude-code-plugins.md)
- [website/client/src/zh-tw/guide/claude-code-plugins.md](website/client/src/zh-tw/guide/claude-code-plugins.md)

</details>



## Purpose and Scope

This page documents the official Repomix plugins designed for [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview). It covers the plugin ecosystem architecture defined in `.claude-plugin/marketplace.json` [.claude-plugin/marketplace.json:1-27](), the three core plugins (`repomix-mcp`, `repomix-commands`, and `repomix-explorer`), installation procedures, command definitions, and the agent-based workflows used to safely analyze large codebases without exhausting token limits [website/client/src/en/guide/claude-code-plugins.md:1-8]().

Sources: [.claude-plugin/marketplace.json:1-27](), [website/client/src/en/guide/claude-code-plugins.md:1-8]()

## Architecture and Plugin Ecosystem

The Repomix plugin ecosystem is anchored by a central marketplace manifest located at `.claude-plugin/marketplace.json`, which publishes three extension packages [.claude-plugin/marketplace.json:1-27](). 

The following diagram bridges the **Natural Language Space** (user prompts) to the **Code Entity Space** (plugin command scripts and agent definitions).

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Pack local codebase as markdown"]
        NL2["Analyze remote repository on GitHub"]
        NL3["Explore and search codebase structure"]
    end

    subgraph "CodeEntitySpace"
        CE1[".claude/plugins/repomix-commands/commands/pack-local.md"]
        CE2[".claude/plugins/repomix-commands/commands/pack-remote.md"]
        CE3[".claude/plugins/repomix-explorer/agents/explorer.md"]
    end

    NL1 -- "repomix-commands" --> CE1
    NL2 -- "repomix-commands" --> CE2
    NL3 -- "repomix-explorer" --> CE3
```
Sources: [.claude/plugins/repomix-commands/commands/pack-local.md:9-18](), [.claude/plugins/repomix-commands/commands/pack-remote.md:9-18](), [.claude/plugins/repomix-explorer/agents/explorer.md:1-20]()

### Plugin Runtime and System Binding

The marketplace manifest configures each plugin source directory, binding them to runtime code entities such as the MCP server runtime (`src/mcp/mcpServer.ts`), tool handlers, and CLI invocation commands [.claude-plugin/marketplace.json:1-27](), [.claude/plugins/repomix-mcp/.claude-plugin/plugin.json:1-12](), [src/mcp/mcpServer.ts:64-84]().

**Plugin Runtime and Code Entity Architecture**
```mermaid
graph TD
    subgraph "PluginMarketplaceSpace"
        Market["MarketplaceManifest:.claude-plugin/marketplace.json"]
    end

    subgraph "PluginRuntimeSpace"
        PluginMCP["Plugin:repomix-mcp"]
        PluginCmd["Plugin:repomix-commands"]
        PluginExp["Plugin:repomix-explorer"]
    end

    subgraph "CodeEntitySpace"
        Server["ServerRuntime:src/mcp/mcpServer.ts"]
        Tool["ToolHandler:src/mcp/tools/attachPackedOutputTool.ts"]
        Exec["CliProcess:npx repomix@latest"]
        AgentDef["AgentLogic:.claude/plugins/repomix-explorer/agents/explorer.md"]
    end

    Market --> PluginMCP
    Market --> PluginCmd
    Market --> PluginExp

    PluginMCP --> Server
    Server --> Tool
    PluginCmd --> Exec
    PluginExp --> AgentDef
```
Sources: [.claude-plugin/marketplace.json:1-27](), [.claude/plugins/repomix-mcp/.claude-plugin/plugin.json:1-12](), [src/mcp/mcpServer.ts:64-84](), [src/mcp/tools/attachPackedOutputTool.ts:1-25]()

## Core Plugins

### 1. repomix-mcp (Foundation Plugin)
The `repomix-mcp` plugin acts as the foundation layer, providing Model Context Protocol (MCP) server integration for AI-powered codebase analysis [website/client/src/en/guide/claude-code-plugins.md:51-55]().

*   **Implementation**: Configured via `.mcp.json` to launch the MCP server using `npx -y repomix@latest --mcp` [.claude/plugins/repomix-mcp/.mcp.json:1-12]().
*   **Capabilities**: Enables packing local/remote repositories, automatic Tree-sitter compression (~70% token reduction), and secure file retrieval [website/client/src/en/guide/claude-code-plugins.md:56-60]().
*   **Tools Registered**: Exposes tools such as `pack_codebase`, `pack_remote_repository`, `attach_packed_output`, `read_repomix_output`, and `grep_repomix_output` [src/mcp/mcpServer.ts:64-84]().

Sources: [website/client/src/en/guide/claude-code-plugins.md:51-60](), [.claude/plugins/repomix-mcp/.mcp.json:1-12](), [src/mcp/mcpServer.ts:64-84]()

### 2. repomix-commands (Productivity Plugin)
The `repomix-commands` plugin provides slash commands that parse natural language prompts and execute corresponding Repomix CLI operations [.claude/plugins/repomix-commands/.claude-plugin/plugin.json:1-12](), [website/client/src/en/guide/claude-code-plugins.md:61-63]().

*   **`pack-local`**: Translates intents into local directory packing commands, extracting flags like `--style`, `--include`, `--ignore`, `--compress`, and `--copy` [.claude/plugins/repomix-commands/commands/pack-local.md:21-40]().
*   **`pack-remote`**: Handles remote GitHub repositories specified as `owner/repo`, full URLs, or specific branch/commit paths using the `--remote` option [.claude/plugins/repomix-commands/commands/pack-remote.md:21-47]().

Sources: [.claude/plugins/repomix-commands/.claude-plugin/plugin.json:1-12](), [website/client/src/en/guide/claude-code-plugins.md:61-68](), [.claude/plugins/repomix-commands/commands/pack-local.md:21-40](), [.claude/plugins/repomix-commands/commands/pack-remote.md:21-47]()

### 3. repomix-explorer (Analysis Agent Plugin)
The `repomix-explorer` plugin provides specialized AI agent logic to explore packed codebases incrementally without flooding context windows [website/client/src/en/guide/claude-code-plugins.md:69-77]().

*   **Execution Strategy**: Packs the repository using `npx repomix@latest`, then delegates analysis to an explorer agent that queries the output using incremental grep and targeted file reads [.claude/plugins/repomix-commands/commands/pack-remote.md:73-85](), [website/client/src/en/guide/claude-code-plugins.md:83-87]().
*   **Commands**: Provides `/repomix-explorer:explore-local` and `/repomix-explorer:explore-remote` [website/client/src/en/guide/claude-code-plugins.md:80-81]().

Sources: [website/client/src/en/guide/claude-code-plugins.md:69-87](), [.claude/plugins/repomix-commands/commands/pack-remote.md:73-85]()

## Installation and Setup

Users install the Repomix plugin suite inside Claude Code by adding the official marketplace and installing desired plugins [website/client/src/en/guide/claude-code-plugins.md:10-33]().

| Step | Command | Description |
| :--- | :--- | :--- |
| 1 | `/plugin marketplace add yamadashy/repomix` | Registers the official Repomix plugin marketplace [website/client/src/en/guide/claude-code-plugins.md:17]() |
| 2 | `/plugin install repomix-mcp@repomix` | Installs the foundation MCP server plugin [website/client/src/en/guide/claude-code-plugins.md:26]() |
| 3 | `/plugin install repomix-commands@repomix` | Installs slash commands for local/remote packing [website/client/src/en/guide/claude-code-plugins.md:29]() |
| 4 | `/plugin install repomix-explorer@repomix` | Installs the AI repository exploration agent [website/client/src/en/guide/claude-code-plugins.md:32]() |

Sources: [website/client/src/en/guide/claude-code-plugins.md:10-33](), [.claude-plugin/marketplace.json:1-27]()

## Technical Implementation Details

### MCP Tool Implementation: attachPackedOutputTool
The `attach_packed_output` tool allows the MCP server to inspect existing packed output files directly without re-invoking the pack engine [src/mcp/tools/attachPackedOutputTool.ts:76-83](). It validates file existence, extracts metrics across XML, Markdown, JSON, and Plain formats, and returns formatted summaries [src/mcp/tools/attachPackedOutputTool.ts:18-23](), [src/mcp/tools/attachPackedOutputTool.ts:52-94]().

**Output Attachment and Metrics Extraction Flow**
```mermaid
sequenceDiagram
    participant Agent as "ClaudeAgent"
    participant Tool as "src/mcp/tools/attachPackedOutputTool.ts"
    participant FS as "FileSystem"
    participant RT as "src/mcp/mcpToolRuntime.ts"

    Agent->>Tool: "path dir or file"
    Tool->>FS: resolveOutputFilePath()
    FS-->>Tool: "filePath & format"
    Tool->>FS: readFile(filePath)
    FS-->>Tool: "rawContent"
    Tool->>Tool: extractFileMetrics(rawContent, format)
    Tool->>RT: formatPackToolResponse(metrics, filePath)
    RT-->>Agent: "JSON Metrics + Summary"
```
Sources: [src/mcp/tools/attachPackedOutputTool.ts:52-94](), [src/mcp/tools/attachPackedOutputTool.ts:131-148](), [tests/mcp/tools/attachPackedOutputTool.test.ts:74-106]()

### Large Output Handling and Sub-Agent Delegation
Generated packed files can be exceedingly large and exhaust context limits if read naively [.claude/plugins/repomix-commands/commands/pack-remote.md:74-77](). To mitigate this, commands enforce strict delegation rules:
1. **Execution**: The main command runs `npx repomix@latest` [.claude/plugins/repomix-commands/commands/pack-local.md:46-47]().
2. **Delegation**: Instead of reading the whole file, the system invokes the `repomix-explorer` sub-agent [.claude/plugins/repomix-commands/commands/pack-local.md:73-77]().
3. **Incremental Reading**: The sub-agent uses `grep_repomix_output` and `read_repomix_output` tools to inspect targeted sections [website/client/src/en/guide/claude-code-plugins.md:73-87]().

**Output Analysis Strategy Flow**
```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "ClaudeCode"
    participant P as ".claude/plugins/repomix-commands/commands/pack-local.md"
    participant E as ".claude/plugins/repomix-explorer/agents/explorer.md"
    participant CLI as "npx repomix"

    U->>C: "pack-local and analyze"
    C->>P: "Process Intent"
    P->>CLI: "npx repomix@latest"
    CLI-->>P: "repomix-output.xml created"
    P->>E: "Launch explorer.md agent"
    E->>CLI: "Grep tool for patterns"
    CLI-->>E: "Matching lines/blocks"
    E->>CLI: "Read tool specific sections"
    E-->>U: "Comprehensive Analysis Result"
```
Sources: [.claude/plugins/repomix-commands/commands/pack-local.md:65-91](), [.claude/plugins/repomix-commands/commands/pack-remote.md:73-106](), [website/client/src/en/guide/claude-code-plugins.md:78-87]()

---

# Page: Architecture and Implementation

# Architecture and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/metrics/calculateMetrics.ts](src/core/metrics/calculateMetrics.ts)
- [src/core/output/outputGeneratorTypes.ts](src/core/output/outputGeneratorTypes.ts)
- [src/core/packager.ts](src/core/packager.ts)
- [tests/core/metrics/calculateMetrics.test.ts](tests/core/metrics/calculateMetrics.test.ts)
- [tests/core/metrics/diffTokenCount.test.ts](tests/core/metrics/diffTokenCount.test.ts)
- [tests/core/output/diffsInOutput.test.ts](tests/core/output/diffsInOutput.test.ts)
- [tests/core/output/outputGenerateDiffs.test.ts](tests/core/output/outputGenerateDiffs.test.ts)
- [tests/core/packager.test.ts](tests/core/packager.test.ts)
- [tests/core/packager/diffsFunctionality.test.ts](tests/core/packager/diffsFunctionality.test.ts)
- [tests/integration-tests/packager.test.ts](tests/integration-tests/packager.test.ts)

</details>



This page provides a high-level overview of Repomix's internal architecture, design patterns, and core subsystems. Repomix is structured as a modular TypeScript engine designed to discover, process, validate, and package codebases into AI-friendly representations.

For detailed technical dives into individual components, refer to the child pages linked throughout this document.

For information about command-line usage, see [Command Line Interface](#2.1). For web platform details, see [Website Platform](#4).

Sources: [src/core/packager.ts:42-63](), [src/core/packager.ts:76-83]()

## Core Architecture Overview

Repomix centers around a main orchestrator function (`pack`) defined at [src/core/packager.ts:76-83]() that coordinates multiple specialized subsystems through a dependency injection pattern [src/core/packager.ts:42-63](). The system processes repositories through a sequential pipeline with parallel worker-based execution for CPU-intensive tasks.

Title: "Repomix System Architecture"
```mermaid
graph TB
    subgraph "Entry Point"
        [PackFunction]:::code --> ["pack()<br/>src/core/packager.ts"]
    end

    subgraph "Pipeline Stages"
        [Search]:::code --> ["searchFiles()<br/>src/core/packager.ts"]
        [Collect]:::code --> ["collectFiles()<br/>src/core/packager.ts"]
        [Validate]:::code --> ["validateFileSafety()<br/>src/core/packager.ts"]
        [Process]:::code --> ["processFiles()<br/>src/core/packager.ts"]
        [Output]:::code --> ["produceOutput()<br/>src/core/packager.ts"]
        [Metrics]:::code --> ["calculateMetrics()<br/>src/core/metrics/calculateMetrics.ts"]
    end

    subgraph "Parallel Execution Infrastructure"
        [TinypoolMgr]:::code --> ["initTaskRunner()<br/>src/shared/processConcurrency.js"]
        [FileWorker]:::code --> ["fileProcessWorker.js"]
        [SecurityWorker]:::code --> ["securityCheckWorker.js"]
        [MetricsWorker]:::code --> ["calculateMetricsWorker.js"]
    end

    subgraph "Support Systems"
        [Git]:::code --> ["Git Integration<br/>src/core/git/"]
        [Config]:::code --> ["Configuration<br/>src/config/"]
        [TokenCounter]:::code --> ["TokenCounter<br/>src/core/metrics/TokenCounter.js"]
        [SkillGen]:::code --> ["Agent Skills<br/>src/core/skill/packSkill.js"]
    end

    [PackFunction] --> [Search]
    [Search] --> [Collect]
    [Collect] --> [Git]
    [Git] --> [Validate]
    [Validate] --> [Process]
    [Process] --> [Output]
    [Output] --> [Metrics]

    [Process] --> [TinypoolMgr]
    [Validate] --> [TinypoolMgr]
    [Metrics] --> [TinypoolMgr]

    [TinypoolMgr] --> [FileWorker]
    [TinypoolMgr] --> [SecurityWorker]
    [TinypoolMgr] --> [MetricsWorker]

    [Config] --> [PackFunction]
    [Git] --> [PackFunction]
    [TokenCounter] --> [Metrics]
    [SkillGen] --> [PackFunction]

    classDef code font-family:monospace,font-weight:bold;
```

Sources: [src/core/packager.ts:42-83](), [src/shared/processConcurrency.js]()

## Subsystem Architecture and Code Mapping

To bridge natural language concepts to concrete codebase entities, the following diagram illustrates how high-level architectural responsibilities map directly to module paths and primary functions in the repository.

Title: "Subsystem Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [CoreOrchestration]
        [FileOperations]
        [WorkerConcurrency]
        [SecurityScanning]
        [TokenCounting]
        [GitOperations]
        [OutputGeneration]
    end

    subgraph "CodeEntitySpace"
        [pack]:::code --> ["src/core/packager.ts"]
        [searchFiles]:::code --> ["src/core/packager.ts"]
        [initTaskRunner]:::code --> ["src/shared/processConcurrency.js"]
        [validateFileSafety]:::code --> ["src/core/packager.ts"]
        [TokenCounter]:::code --> ["src/core/metrics/TokenCounter.js"]
        [getGitDiffs]:::code --> ["src/core/packager.ts"]
        [produceOutput]:::code --> ["src/core/packager.ts"]
    end

    [CoreOrchestration] --> [pack]
    [FileOperations] --> [searchFiles]
    [WorkerConcurrency] --> [initTaskRunner]
    [SecurityScanning] --> [validateFileSafety]
    [TokenCounting] --> [TokenCounter]
    [GitOperations] --> [getGitDiffs]
    [OutputGeneration] --> [produceOutput]

    classDef code font-family:monospace,font-weight:bold;
```

Sources: [src/core/packager.ts:1-63](), [src/core/packager.ts:76-83](), [src/shared/processConcurrency.js]()

## Core Subsystems and Child Pages

Repomix functionality is organized into specialized subsystems, each detailed in its respective child page:

### 3.1 Core Packager System
The core packager coordinates the execution lifecycle via the `pack()` function [src/core/packager.ts:76-83](). It manages dependency injection through `defaultDeps` [src/core/packager.ts:42-63]() and builds the final `PackResult` structure [src/core/packager.ts:25-40](). For details, see [Core Packager System](#3.1).

Sources: [src/core/packager.ts:25-83]()

### 3.2 File System and Search Operations
Handles directory traversal, glob pattern matching, `.gitignore` parsing, permission checking, and file reading. The `searchFiles` function [src/core/packager.ts:11-11]() is a key entry point for discovering files. For details, see [File System and Search Operations](#3.2).

Sources: [src/core/packager.ts:11-11](), [src/core/packager.ts:103-143]()

### 3.3 Worker-Based Processing Pipeline
Manages worker threads using `Tinypool` via `initTaskRunner` [src/shared/processConcurrency.js]() for parallel file processing, security checks, and metrics calculation. The `createMetricsTaskRunner` function [src/core/metrics/calculateMetrics.ts:79-99]() specifically initializes workers for token counting. For details, see [Worker-Based Processing Pipeline](#3.3).

Sources: [src/shared/processConcurrency.js](), [src/core/metrics/calculateMetrics.ts:79-99]()

### 3.4 Output Generation and Formatting
Responsible for assembling `OutputGeneratorContext` [src/core/output/outputGeneratorTypes.ts:6-14]() and `RenderContext` [src/core/output/outputGeneratorTypes.ts:16-38]() to produce final outputs using Handlebars templates or parsable serializers. The `produceOutput` function [src/core/packager.ts:19-19]() orchestrates this phase. For details, see [Output Generation and Formatting](#3.4).

Sources: [src/core/packager.ts:19-19](), [src/core/output/outputGeneratorTypes.ts:6-38]()

### 3.5 Security and Validation Systems
Integrates Secretlint to scan files and diffs for secrets, validating file safety via `validateFileSafety` [src/core/packager.ts:22-22]() prior to output generation. For details, see [Security and Validation Systems](#3.5).

Sources: [src/core/packager.ts:22-22]()

### 3.6 Git Integration
Extracts Git diffs via `getGitDiffs` [src/core/packager.ts:14-14]() and logs via `getGitLogs` [src/core/packager.ts:15-15](), enabling change-based file sorting and repository metadata inclusion. These results are passed to the `PackResult` [src/core/packager.ts:34-35]() and output contexts. For details, see [Git Integration](#3.6).

Sources: [src/core/packager.ts:14-15](), [src/core/packager.ts:34-35]()

### 3.7 Configuration Loading and Merging
Discovers and loads configuration files using `loadFileConfig`, `jiti` for TypeScript/JavaScript support, JSON5 parsing, schema validation, and priority merging via `mergeConfigs`. For details, see [Configuration Loading and Merging](#3.7).

Sources: [src/config/configSchema.js]()

### 3.8 Code Compression with Tree-sitter
Integrates Tree-sitter to parse source files, extract code signatures, and significantly reduce token counts while preserving code structure. This is part of the file processing worker workflow. For details, see [Code Compression with Tree-sitter](#3.8).

Sources: [src/core/packager.ts:9-10]()

### 3.9 Token Counting and Metrics
Leverages `tiktoken` via `TokenCounter`, alongside persistent caching and fast-path output estimation to calculate accurate token metrics. The `calculateMetrics` function [src/core/metrics/calculateMetrics.ts:149-157]() orchestrates this, including loading and saving the token cache [src/core/packager.ts:17-17](). For details, see [Token Counting and Metrics](#3.9).

Sources: [src/core/packager.ts:17-17](), [src/core/metrics/calculateMetrics.ts:149-157]()

### 3.10 Agent Skills System
Automates the generation of Claude Agent Skills directories (`packSkill` [src/core/packager.ts:59-62]()), detecting tech stacks and generating structured documentation. For details, see [Agent Skills System](#3.10).

Sources: [src/core/packager.ts:59-62]()

### 3.11 Sandbox Mode and Trust Model
Enforces confinement models (`confineToBaseDir` [src/core/packager.ts:73-73]()), remote configuration trust verification, and display sanitization for secure execution. This option is passed to `searchFiles` [src/core/packager.ts:107-107](). For details, see [Sandbox Mode and Trust Model](#3.11).

Sources: [src/core/packager.ts:70-74](), [src/core/packager.ts:107-107]()

---

# Page: Core Packager System

# Core Packager System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/file/fileProcessContent.ts](src/core/file/fileProcessContent.ts)
- [src/core/metrics/calculateMetrics.ts](src/core/metrics/calculateMetrics.ts)
- [src/core/output/outputGeneratorTypes.ts](src/core/output/outputGeneratorTypes.ts)
- [src/core/packager.ts](src/core/packager.ts)
- [src/core/packager/copyToClipboardIfEnabled.ts](src/core/packager/copyToClipboardIfEnabled.ts)
- [src/core/packager/writeOutputToDisk.ts](src/core/packager/writeOutputToDisk.ts)
- [tests/core/file/fileProcessContent.test.ts](tests/core/file/fileProcessContent.test.ts)
- [tests/core/metrics/calculateMetrics.test.ts](tests/core/metrics/calculateMetrics.test.ts)
- [tests/core/metrics/diffTokenCount.test.ts](tests/core/metrics/diffTokenCount.test.ts)
- [tests/core/output/diffsInOutput.test.ts](tests/core/output/diffsInOutput.test.ts)
- [tests/core/output/outputGenerateDiffs.test.ts](tests/core/output/outputGenerateDiffs.test.ts)
- [tests/core/packager.test.ts](tests/core/packager.test.ts)
- [tests/core/packager/copyToClipboardIfEnabled.test.ts](tests/core/packager/copyToClipboardIfEnabled.test.ts)
- [tests/core/packager/diffsFunctionality.test.ts](tests/core/packager/diffsFunctionality.test.ts)
- [tests/core/packager/writeOutputToDisk.test.ts](tests/core/packager/writeOutputToDisk.test.ts)
- [tests/core/treeSitter/parseFile.errorHandling.test.ts](tests/core/treeSitter/parseFile.errorHandling.test.ts)
- [tests/integration-tests/packager.test.ts](tests/integration-tests/packager.test.ts)

</details>



## Purpose and Scope

The Core Packager System is the central orchestration layer of Repomix, responsible for coordinating the entire repository packing process. This document details the `pack()` function, its dependency injection architecture, the six-phase processing pipeline, and the `PackResult` data structure.

The system is designed to transform a raw repository into an AI-optimized context through file discovery, collection, security filtering, content processing, and structured output generation.

Sources: `[src/core/packager.ts:1-361]()`

## Architecture Overview

The packager system follows a dependency injection pattern where the `pack()` function orchestrates multiple subsystems through a unified interface. Each subsystem can be overridden for testing or alternative implementations.

### System Orchestration Diagram
The following diagram maps the high-level orchestration logic to specific code entities within the `src/core` directory, bridging natural language concepts to concrete code identifiers.

```mermaid
graph TB
    subgraph "Entry_Points"
        CLI["defaultActionWorker<br/>src/cli/actions/workers/defaultActionWorker.ts"]
        Tests["Test_Suite<br/>tests/core/packager.test.ts"]
    end
    
    subgraph "Core_Orchestrator"
        Pack["pack()<br/>src/core/packager.ts"]
        DefaultDeps["defaultDeps<br/>Dependency_Registry"]
    end
    
    subgraph "Injected_Dependencies"
        SearchFiles["searchFiles<br/>src/core/file/fileSearch.ts"]
        CollectFiles["collectFiles<br/>src/core/file/fileCollect.ts"]
        SortPaths["sortPaths<br/>src/core/file/filePathSort.ts"]
        ProcessFiles["processFiles<br/>src/core/file/fileProcess.ts"]
        ValidateFileSafety["validateFileSafety<br/>src/core/security/validateFileSafety.ts"]
        ProduceOutput["produceOutput<br/>src/core/packager/produceOutput.ts"]
        CalculateMetrics["calculateMetrics<br/>src/core/metrics/calculateMetrics.ts"]
        CreateMetricsRunner["createMetricsTaskRunner<br/>src/core/metrics/calculateMetrics.ts"]
        GetGitDiffs["getGitDiffs<br/>src/core/git/gitDiffHandle.ts"]
        GetGitLogs["getGitLogs<br/>src/core/git/gitLogHandle.ts"]
        PackSkill["packSkill<br/>src/core/skill/packSkill.ts"]
    end
    
    subgraph "Output_Entity"
        PackResult["PackResult_interface<br/>src/core/packager.ts"]
    end
    
    CLI --> Pack
    Tests --> Pack
    
    Pack --> DefaultDeps
    DefaultDeps --> SearchFiles
    DefaultDeps --> CollectFiles
    DefaultDeps --> SortPaths
    DefaultDeps --> ProcessFiles
    DefaultDeps --> ValidateFileSafety
    DefaultDeps --> ProduceOutput
    DefaultDeps --> CalculateMetrics
    DefaultDeps --> CreateMetricsRunner
    DefaultDeps --> GetGitDiffs
    DefaultDeps --> GetGitLogs
    DefaultDeps --> PackSkill
    
    Pack --> PackResult
```

Sources: `[src/core/packager.ts:42-63]`, `[src/core/packager.ts:76-83]`, `[tests/core/packager.test.ts:22-82]()`

## The pack() Function

The `pack()` function is the primary entry point for repository packing operations. It accepts configuration, orchestrates the six-phase pipeline, and returns comprehensive metrics and results.

### Function Signature

```typescript
export const pack = async (
  rootDirs: string[],
  config: RepomixConfigMerged,
  progressCallback: RepomixProgressCallback = () => {},
  overrideDeps: Partial<typeof defaultDeps> = {},
  explicitFiles?: string[],
  options: PackOptions = {},
): Promise<PackResult>
```

Sources: `[src/core/packager.ts:76-83]()`

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `rootDirs` | `string[]` | Array of root directory paths to process. Supports multi-root packing. |
| `config` | `RepomixConfigMerged` | Merged configuration object combining defaults, file config, and CLI options. |
| `progressCallback` | `RepomixProgressCallback` | Optional callback for progress updates (used by CLI spinner). |
| `overrideDeps` | `Partial<typeof defaultDeps>` | Optional dependency overrides for testing or customization. |
| `explicitFiles` | `string[]` | Optional array of explicit file paths (e.g., from stdin). |
| `options` | `PackOptions` | Additional options including skill generation parameters and base dir confinement. |

Sources: `[src/core/packager.ts:65-74]`, `[src/core/packager.ts:76-83]()`

### Return Type: PackResult

The `PackResult` interface contains comprehensive metrics, processed files, and security information:

```typescript
export interface PackResult {
  totalFiles: number;
  totalCharacters: number;
  totalTokens: number;
  fileCharCounts: Record<string, number>;
  fileTokenCounts: Record<string, number>;
  gitDiffTokenCount: number;
  gitLogTokenCount: number;
  outputFiles?: string[];
  suspiciousFilesResults: SuspiciousFileResult[];
  suspiciousGitDiffResults: SuspiciousFileResult[];
  suspiciousGitLogResults: SuspiciousFileResult[];
  processedFiles: ProcessedFile[];
  safeFilePaths: string[];
  skippedFiles: SkippedFileInfo[];
}
```

Sources: `[src/core/packager.ts:25-40]()`

## Dependency Injection Pattern

The packager uses a functional dependency injection pattern that enables testing, customization, and clear separation of concerns.

### Default Dependencies

All subsystems are registered in the `defaultDeps` object. Notably, `packSkill` is lazy-loadable to defer importing the skill module chain (Handlebars, etc.) which adds ~25ms to module loading:

```typescript
const defaultDeps = {
  searchFiles,
  collectFiles,
  applyFileProcessors,
  processFiles,
  validateFileSafety,
  produceOutput,
  calculateMetrics,
  createMetricsTaskRunner,
  sortPaths,
  sortOutputFiles,
  prefetchSortData,
  getGitDiffs,
  getGitLogs,
  packSkill: async (params: PackSkillParams) => {
    const { packSkill } = await import('./skill/packSkill.js');
    return packSkill(params);
  },
};
```

Sources: `[src/core/packager.ts:42-63]()`

### Dependency Merging

The function merges default and override dependencies at runtime:

```typescript
  const deps = {
    ...defaultDeps,
    ...overrideDeps,
  };
```

This pattern allows tests to inject mock implementations while production code uses real implementations.

Sources: `[src/core/packager.ts:84-87]`, `[tests/core/packager.test.ts:38-78]()`

## Six-Phase Pipeline

The `pack` function orchestrates six sequential phases. Memory usage is logged at key transition points using `logMemoryUsage` and `withMemoryLogging`.

### Data Flow Diagram
This diagram shows how data transforms from raw file paths to the final `PackResult` through specific core functions, mapping data flow to code execution entities.

```mermaid
graph TB
    Start([pack_entry]) --> Phase1
    
    subgraph Phase1["Phase_1_File_Discovery"]
        Prefetch["deps.prefetchSortData()<br/>src/core/output/outputSort.ts"]
        Search["deps.searchFiles()<br/>src/core/file/fileSearch.ts"]
        Sort["deps.sortPaths()<br/>src/core/file/filePathSort.ts"]
        Prefetch -.-> Search
        Search --> Sort
    end
    
    subgraph Phase2["Phase_2_File_Collection"]
        Collect["deps.collectFiles()<br/>src/core/file/fileCollect.js"]
        Collect --> RawFiles["rawFiles[]<br/>skippedFiles[]"]
    end
    
    subgraph Phase3["Phase_3_Git_Integration"]
        GitDiffs["deps.getGitDiffs()<br/>src/core/git/gitDiffHandle.js"]
        GitLogs["deps.getGitLogs()<br/>src/core/git/gitLogHandle.js"]
        GitDiffs --> GitData["gitDiffResult<br/>gitLogResult"]
        GitLogs --> GitData
    end
    
    subgraph Phase4["Phase_4_Security_Validation"]
        Validate["deps.validateFileSafety()<br/>src/core/security/validateFileSafety.js"]
        Validate --> SafeFiles["safeFilePaths[]<br/>suspiciousResults[]"]
    end
    
    subgraph Phase5["Phase_5_File_Processing"]
        ApplyProc["deps.applyFileProcessors()<br/>src/core/file/fileProcessorRun.js"]
        Process["deps.processFiles()<br/>src/core/file/fileProcess.js"]
        ApplyProc --> Process
        Process --> ProcessedFiles["processedFiles[]"]
    end
    
    subgraph Phase6["Phase_6_Output_Generation"]
        Decision{config.skillGenerate?}
        PackSkillPath["deps.packSkill()<br/>src/core/skill/packSkill.js"]
        ProduceOutputPath["deps.produceOutput()<br/>src/core/packager/produceOutput.js"]
        CalcMetrics["deps.calculateMetrics()<br/>src/core/metrics/calculateMetrics.js"]
        Decision -->|Yes| PackSkillPath
        Decision -->|No| ProduceOutputPath
        ProduceOutputPath --> CalcMetrics
    end
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
    Phase5 --> Phase6
    
    PackSkillPath --> Result
    CalcMetrics --> Result([PackResult])
```

Sources: `[src/core/packager.ts:89-361]()`

### Phase 1: File Discovery
1. Calls `prefetchSortData()` to fetch git file-change counts while search and collection are in flight `[src/core/packager.ts:98-101]()`.
2. Calls `searchFiles()` for each root directory to find eligible files and empty directories `[src/core/packager.ts:104-111]()`.
3. Computes unique display labels for multi-root packing using `buildRootLabels` to prevent path collisions `[src/core/packager/rootDisplayPath.js:20-20]()`.
4. Calls `sortPaths()` to establish consistent file ordering `[src/core/packager.ts:140-143]()`.

Sources: `[src/core/packager.ts:98-143]`, `[src/core/packager/rootDisplayPath.js:20-20]()`

### Phase 2: File Collection
1. Calls `collectFiles()` for each root directory to read contents from disk `[src/core/packager.ts:176-181]()`.
2. During this phase, a `metricsTaskRunner` is pre-initialized to overlap `gpt-tokenizer` loading with subsequent pipeline stages (security check, file processing, output generation) `[src/core/packager.ts:161-168]()`.

Sources: `[src/core/packager.ts:161-181]()`

### Phase 3: Git Integration
1. Calls `getGitDiffs()` to retrieve work tree and staged changes `[src/core/packager.ts:193-196]()`.
2. Calls `getGitLogs()` to retrieve commit history `[src/core/packager.ts:197-200]()`.
3. These operations run in parallel with file collection using `Promise.all` `[src/core/packager.ts:176-201]()`.

Sources: `[src/core/packager.ts:176-201]()`

### Phase 4: Security Validation
1. Calls `validateFileSafety()` with raw files and git data to detect secrets `[src/core/packager.ts:229-235]()`.
2. This phase runs concurrently with Phase 5 to maximize throughput `[src/core/packager.ts:228-242]()`.

Sources: `[src/core/packager.ts:228-242]()`

### Phase 5: File Processing
1. Calls `applyFileProcessors()` to apply per-root relative path transformations `[src/core/packager.ts:203-207]()`.
2. Calls `processFiles()` with raw files to perform transformations like comment removal or code compression `[src/core/packager.ts:236-241]()`.
3. Suspicious files identified in Phase 4 are filtered out from the final processed set `[src/core/packager.ts:252-255]()`.

Sources: `[src/core/packager.ts:203-255]()`

### Phase 6: Output Generation and Metrics
1. If `skillName` is present in options, it delegates to `packSkill()` and returns early `[src/core/packager.ts:260-279]()`.
2. Otherwise, it calls `produceOutput()` to generate the final packed file(s) `[src/core/packager.ts:292-302]()`.
3. Calls `calculateMetrics()` to compute token counts and statistics `[src/core/packager.ts:307-315]()`.
4. If `config.output.copyToClipboard` is enabled, the generated output is copied to the system clipboard using `copyToClipboardIfEnabled()` `[src/core/packager.ts:317-320]()`. This function attempts to use `wl-copy` on Wayland, falling back to `tinyclip` if `wl-copy` fails or is not available `[src/core/packager/copyToClipboardIfEnabled.ts:15-30]()`.
5. Finally, if `config.output.filePath` is specified, the output is written to disk using `writeOutputToDisk()` `[src/core/packager.ts:322-325]()`.

Sources: `[src/core/packager.ts:260-325]`, `[src/core/packager/copyToClipboardIfEnabled.ts:7-40]`, `[src/core/packager/writeOutputToDisk.ts:7-20]()`

## Metrics Calculation

The `calculateMetrics` function computes statistics for the processed files and the final output using a worker pool.

### Implementation Details
- **Worker Pool Warmup:** `createMetricsTaskRunner` initializes worker threads early `[src/core/metrics/calculateMetrics.ts:79-98]()`. It uses a "warm-likely" heuristic by checking `tokenCountCacheFileExistsSync` and `tokenCountCacheSeenMarkerExistsSync` to decide whether to pre-warm one or all available threads `[src/core/metrics/calculateMetrics.ts:91-96]()`.
- **Fast Path Tokenization:** If output is not split or parsable, the system uses `extractOutputWrapper` to isolate the template "wrapper" (headers/footers) from file content `[src/core/metrics/calculateMetrics.ts:120-140]()`. It then sums pre-calculated file tokens with the wrapper token count, avoiding full re-tokenization of large outputs `[src/core/metrics/calculateMetrics.ts:142-147]()`.
- **Parallel Calculation:** Output-independent metrics (file metrics, git diffs, git logs) start immediately so they can overlap with output generation `[src/core/metrics/calculateMetrics.ts:149-186]()`.

Sources: `[src/core/metrics/calculateMetrics.ts:46-205]`, `[src/core/metrics/tokenCountCache.js:19-21]()`

## Worker-Based Processing Pipeline

Repomix utilizes a `unifiedWorker` entry point to manage concurrent tasks via `Tinypool`. This allows for efficient distribution of CPU-intensive work across multiple threads.

### Worker Task Distribution
The `unifiedWorker` dynamically imports handlers based on the `workerType` or infers the type from the task structure.

```mermaid
graph LR
    subgraph "Main_Thread"
        TaskRunner["initTaskRunner<br/>src/shared/processConcurrency.js"]
    end

    subgraph "Worker_Thread"
        Entry["unifiedWorker.ts<br/>default export"]
        Inference["inferWorkerTypeFromTask"]
        
        subgraph "Handlers"
            FP["fileProcessWorker.ts"]
            SC["securityCheckWorker.ts"]
            CM["calculateMetricsWorker.ts"]
        end
    end

    TaskRunner -- "Dispatch_Task" --> Entry
    Entry -- "Determine_Type" --> Inference
    Inference -- "Import_Handler" --> FP
    Inference -- "Import_Handler" --> SC
    Inference -- "Import_Handler" --> CM
```

Sources: `[src/shared/unifiedWorker.ts:1-151]`, `[src/core/metrics/workers/calculateMetricsWorker.ts:1-82]()`

## Content Processing and Compression

The `processContent` function handles heavy transformations that benefit from worker threads, specifically comment removal and intelligent compression using Tree-sitter.

- **Comment Removal:** Uses `getFileManipulator` to apply language-specific regex or AST-based comment stripping `[src/core/file/fileProcessContent.ts:24-30]()`.
- **Code Compression:** When the file inclusion level is set to `compress`, it invokes `parseFile` to extract signatures and remove implementation details `[src/core/file/fileProcessContent.ts:32-53]()`. Compression is best-effort; if `parseFile` fails or returns `undefined`, the system falls back to uncompressed content `[src/core/file/fileProcessContent.ts:44-48]()`.

Sources: `[src/core/file/fileProcessContent.ts:17-59]`, `[src/core/treeSitter/parseFile.js:2-166]()`

## Output Splitting

For large codebases, Repomix can split the output into multiple parts to respect AI context window limits.

- **Grouping:** Files are grouped by root directory entries using `buildOutputSplitGroups` `[src/core/output/outputSplit.ts:79-107]()`.
- **Subdivision:** If a group exceeds the byte limit, `subdivideSplitGroup` re-partitions it one directory level deeper `[src/core/output/outputSplit.ts:45-77]()`.
- **Naming:** Part files follow the pattern `filename.index.ext` generated by `buildOutputSplitFilePath` `[src/core/output/outputSplit.ts:109-116]()`.
- **Chunk Config:** For non-first chunks, git diffs and logs are disabled via `makeChunkConfig` to avoid repeating large sections `[src/core/output/outputSplit.ts:120-139]()`.

Sources: `[src/core/output/outputSplit.ts:12-298]()`

---

# Page: File System and Search Operations

# File System and Search Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/base.instructions.md](.github/instructions/base.instructions.md)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [src/core/file/fileManipulate.ts](src/core/file/fileManipulate.ts)
- [src/core/file/filePathSort.ts](src/core/file/filePathSort.ts)
- [src/core/file/fileRead.ts](src/core/file/fileRead.ts)
- [src/core/file/fileSearch.ts](src/core/file/fileSearch.ts)
- [src/core/file/fileTreeGenerate.ts](src/core/file/fileTreeGenerate.ts)
- [tests/cli/cliReport.binaryFiles.test.ts](tests/cli/cliReport.binaryFiles.test.ts)
- [tests/core/file/binaryDetectionSpec.test.ts](tests/core/file/binaryDetectionSpec.test.ts)
- [tests/core/file/dotIgnoreSpec.test.ts](tests/core/file/dotIgnoreSpec.test.ts)
- [tests/core/file/emptyDirectorySpec.test.ts](tests/core/file/emptyDirectorySpec.test.ts)
- [tests/core/file/fileManipulate.test.ts](tests/core/file/fileManipulate.test.ts)
- [tests/core/file/fileRead.test.ts](tests/core/file/fileRead.test.ts)
- [tests/core/file/fileSearch.gitignoreSpec.test.ts](tests/core/file/fileSearch.gitignoreSpec.test.ts)
- [tests/core/file/fileSearch.test.ts](tests/core/file/fileSearch.test.ts)
- [tests/core/file/fileSearchConfineSymlink.test.ts](tests/core/file/fileSearchConfineSymlink.test.ts)
- [tests/core/file/processOrderSpec.test.ts](tests/core/file/processOrderSpec.test.ts)
- [tests/core/packager/multiRootSpec.test.ts](tests/core/packager/multiRootSpec.test.ts)
- [tests/core/security/securityScanSpec.test.ts](tests/core/security/securityScanSpec.test.ts)
- [tests/mcp/tools/sandbox.contract.test.ts](tests/mcp/tools/sandbox.contract.test.ts)

</details>



This document describes the file discovery and search system that identifies which files to include in the repository package. The system handles glob pattern matching, ignore file processing, permission verification, file reading, tree generation, and Git worktree handling. For configuration of search behavior, see [Configuration System](3.7). For the overall packing pipeline, see [Core Packager System](3.1).

## Overview

The file search system is the first stage of the packaging pipeline, responsible for discovering files in the target directory that match the user's criteria. It uses the `globby` library for pattern matching and implements a sophisticated ignore cascade that respects `.gitignore`, `.ignore`, `.repomixignore`, and custom patterns.

Sources: [src/core/file/fileSearch.ts:1-94]()

## Core Data Structures

### FileSearchResult

The main output structure returned by file search operations:

```typescript
export interface FileSearchResult {
  filePaths: string[];      // Relative paths to files matching criteria
  emptyDirPaths: string[];  // Relative paths to empty directories (if enabled)
}
```

Sources: [src/core/file/fileSearch.ts:16-19]()

### FileReadResult

The result of reading a single file, including potential skip reasons:

```typescript
export type FileSkipReason = 'binary-extension' | 'binary-content' | 'size-limit' | 'encoding-error';

export interface FileReadResult {
  content: string | null;
  skippedReason?: FileSkipReason;
}
```

Sources: [src/core/file/fileRead.ts:20-25]()

## File Search Architecture and Flow

The following diagram illustrates the flow from initial input to the final `FileSearchResult`, bridging natural language concepts to concrete code entities like `searchFiles` and `checkDirectoryPermissions`.

**Diagram: Search Execution Flow**
```mermaid
graph TB
    Input["searchFiles(rootDir, config, ...)"]
    PathValidation["fs.stat(rootDir)"]
    PermCheck["checkDirectoryPermissions(rootDir)"]
    PrepareIgnore["getIgnorePatterns()"]
    PrepareInclude["getIncludePatterns()"]
    
    GlobbyCall["globby(patterns, options)"]
    FilterDeferred["filterDeferredIgnoredFiles()"]
    
    FilterEmpty["findEmptyDirectories()"]
    SortPaths["sortPaths()"]
    
    Result["FileSearchResult"]
    
    Input --> PathValidation
    PathValidation -->|"isDirectory()"| PermCheck
    PathValidation -->|"ENOENT"| ErrorENOENT["RepomixError: Target path does not exist"]
    PathValidation -->|"EPERM/EACCES"| ErrorPerm["PermissionError: Permission denied"]
    
    PermCheck -->|"!details.read"| ErrorNoRead["RepomixError: Directory not readable"]
    PermCheck -->|"details.read=true"| PrepareIgnore
    
    PrepareIgnore --> PrepareInclude
    PrepareInclude --> GlobbyCall
    
    GlobbyCall --> FilterDeferred
    FilterDeferred -->|"config.output.includeEmptyDirectories"| FilterEmpty
    FilterDeferred --> SortPaths
    
    FilterEmpty --> SortPaths
    
    SortPaths --> Result
```

Sources: [src/core/file/fileSearch.ts:128-169](), [src/core/file/permissionCheck.ts:27-90](), [src/core/file/fileSearch.ts:109-125]()

## Main Search Functions

### searchFiles()

The primary entry point for file discovery defined in `src/core/file/fileSearch.ts`. It orchestrates path validation, permission checking, pattern preparation, and glob execution.

**Function Signature:**
```typescript
export const searchFiles = async (
  rootDir: string,
  config: RepomixConfigMerged,
  explicitFiles?: string[],
  confineToBaseDir = false,
): Promise<FileSearchResult>
```

**Key Steps:**

1.  **Path Validation** [src/core/file/fileSearch.ts:135-160]()
    *   Uses `fs.stat()` to verify path exists [src/core/file/fileSearch.ts:137]().
    *   Checks `isDirectory()` to ensure target is a directory [src/core/file/fileSearch.ts:163-167]().
    *   Throws `RepomixError` for `ENOENT` (not found) [src/core/file/fileSearch.ts:141-143]().
    *   Throws `PermissionError` for `EPERM`/`EACCES` (access denied) [src/core/file/fileSearch.ts:144-150]().

2.  **Directory Validation** [src/core/file/fileSearch.ts:170-179]()
    *   Calls `checkDirectoryPermissions()` to verify read access.
    *   Throws error if directory is not readable or permission check fails.

3.  **Pattern Preparation** [src/core/file/fileSearch.ts:64-90]()
    *   Processes `config.include` patterns through `escapeGlobPattern()` to handle special characters like parentheses [src/core/file/fileSearch.ts:64-69]().
    *   Normalizes glob patterns using `normalizeGlobPattern()` [src/core/file/fileSearch.ts:78-90]().

4.  **Glob Execution & Empty Directory Detection** [src/core/file/fileSearch.ts:30-43]()
    *   Uses `findEmptyDirectories()` with bounded concurrency (`EMPTY_DIR_CHECK_CONCURRENCY = 20`) to prevent file descriptor exhaustion [src/core/file/fileSearch.ts:24-31]().
    *   Checks `fs.readdir()` for each directory to ensure no visible contents (ignoring dotfiles) [src/core/file/fileSearch.ts:34-36]().

Sources: [src/core/file/fileSearch.ts:24-169]()

## Glob Pattern Matching and Normalization

Repomix provides helper functions to sanitize and standardize glob patterns before passing them to `globby`:

*   `escapeGlobPattern`: Escapes special characters such as parentheses `()` and square brackets `[]` while preserving brace expansion `{}` [src/core/file/fileSearch.ts:64-69]().
*   `normalizeGlobPattern`: Normalizes trailing slashes and converts patterns like `**/folder` to `**/folder/**` for consistent ignore behavior [src/core/file/fileSearch.ts:78-90]().

Sources: [src/core/file/fileSearch.ts:64-90]()

## .gitignore Parsing and Ignore Control Files

The file search implementation uses a multi-level ignore system handling `.gitignore`, `.ignore`, and `.repomixignore`.

*   **Deferred Ignore Logic:** Repomix uses a deferred ignore strategy for ignore control files themselves. Patterns matching `.gitignore`, `.ignore`, or `.repomixignore` are dropped from `globby`'s initial ignore list so that `globby` can read them to apply internal rules, then filtered out via `filterDeferredIgnoredFiles` [src/core/file/fileSearch.ts:25-27](), [src/core/file/fileSearch.ts:109-125](). This ensures that the rules within these files are applied, but the files themselves are not included in the output unless explicitly requested.
*   **Git Worktrees:** `isGitWorktreeRef` checks if `.git` is a file containing a `gitdir:` reference, correctly resolving Git worktree paths [src/core/file/fileSearch.ts:46-58]().

Sources: [src/core/file/fileSearch.ts:25-58](), [src/core/file/fileSearch.ts:109-125](), [tests/core/file/fileSearch.gitignoreSpec.test.ts:57-87]()

## File Reading and Binary Detection

The `readRawFile` function in `src/core/file/fileRead.ts` implements a high-performance reading strategy minimizing syscalls and handling complex encodings.

**Diagram: readRawFile Execution Flow**
```mermaid
graph TD
    Start["readRawFile(filePath, maxFileSize)"]
    BinaryExt["isBinaryPath(filePath)"]
    ReadFile["fs.readFile(filePath)"]
    SizeCheck["buffer.length > maxFileSize"]
    NullProbe["hasTextBom(buffer) || buffer.indexOf(0) === -1"]
    UTF8Fast["TextDecoder('utf-8', { fatal: true }).decode(buffer)"]
    BinaryContent["isBinaryFile(buffer)"]
    EncodingSlow["getEncodingDeps().then(jschardet.detect)"]
    DecodeSlow["iconv.decode(buffer, encoding)"]

    Start --> BinaryExt
    BinaryExt -->|"Match"| SkipExt["Return { content: null, skippedReason: 'binary-extension' }"]
    BinaryExt -->|"No Match"| ReadFile
    ReadFile --> SizeCheck
    SizeCheck -->|"True"| SkipSize["Return { content: null, skippedReason: 'size-limit' }"]
    SizeCheck -->|"False"| NullProbe
    NullProbe -->|"False (Null byte found & no BOM)"| SkipNull["Return { content: null, skippedReason: 'binary-content' }"]
    NullProbe -->|"True (No Null byte or has BOM)"| UTF8Fast
    UTF8Fast -->|"Success"| ReturnContent["Return { content: string }"]
    UTF8Fast -->|"Error (Not valid UTF-8)"| BinaryContent
    BinaryContent -->|"True"| SkipContent["Return { content: null, skippedReason: 'binary-content' }"]
    BinaryContent -->|"False"| EncodingSlow
    EncodingSlow --> DecodeSlow
    DecodeSlow -->|"Contains U+FFFD"| SkipEncodingError["Return { content: null, skippedReason: 'encoding-error' }"]
    DecodeSlow -->|"No U+FFFD"| ReturnContent
```

Sources: [src/core/file/fileRead.ts:11-151](), [tests/core/file/fileRead.test.ts:140-161]()

### High-Performance Strategies
*   **Fast Path:** Repomix attempts UTF-8 decoding first using native `TextDecoder`, covering ~99% of source files without overhead [src/core/file/fileRead.ts:112-121]().
*   **NULL-byte Probe:** A SIMD-backed `buffer.indexOf(0)` check quickly identifies binary files. Known text BOMs (UTF-16/32/GB18030) are exempted via `hasTextBom` [src/core/file/fileRead.ts:36-62](), [src/core/file/fileRead.ts:107-110](). This avoids expensive `isBinaryFile` calls for common cases [src/core/file/fileRead.ts:98-106]().
*   **Lazy Loading:** Legacy encoding detection libraries (`jschardet`, `iconv-lite`) are lazy-loaded via `getEncodingDeps` only when the UTF-8 fast path fails [src/core/file/fileRead.ts:11-18]().
*   **Single `fs.readFile` call:** The file is read once into a buffer, avoiding a separate `stat()` syscall to check size [src/core/file/fileRead.ts:81-83]().

Sources: [src/core/file/fileRead.ts:11-151]()

## File Manipulation

The `fileManipulate.ts` module provides utilities for modifying file content, primarily for removing comments and empty lines. This is used to reduce token count and improve readability for AI models.

The `getFileManipulator` function returns an appropriate `FileManipulator` based on the file extension.
*   `BaseManipulator`: Provides a default `removeEmptyLines` implementation [src/core/file/fileManipulate.ts:15-25]().
*   `StripCommentsManipulator`: Uses the `@repomix/strip-comments` library for language-specific comment removal [src/core/file/fileManipulate.ts:28-43]().
*   `HashCommentManipulator`: A specialized manipulator for `shell` and `yaml` files that handles `#` comments, respecting quoted strings, heredocs, and YAML block scalars to avoid corrupting content [src/core/file/fileManipulate.ts:59-170]().
*   `CompositeManipulator`: Combines multiple manipulators, applying them in sequence [src/core/file/fileManipulate.ts:173-184]().

Sources: [src/core/file/fileManipulate.ts:1-244](), [tests/core/file/fileManipulate.test.ts:1-325]()

## Path Sorting Logic

To guarantee deterministic output, file paths are sorted using a directory-aware algorithm in `sortPaths` [src/core/file/filePathSort.ts:1-37]().

*   **Decorate-Sort-Undecorate:** Splits paths into segments once to prevent repeated `path.split()` operations during comparisons.
*   **Directory Priority:** Directories are sorted ahead of files sharing the same level prefix.
*   **POSIX Normalization:** Paths use POSIX separators (`/`) for cross-platform consistency.

Sources: [src/core/file/filePathSort.ts:1-37]()

## File Tree Generation

The system builds a hierarchical visual representation of the file structure using `generateFileTree` defined in `src/core/file/fileTreeGenerate.ts`.

### generateFileTree()
Constructs a `TreeNode` structure from file paths and empty directory lists. It uses a `WeakMap` (`childLookupCache`) for $O(1)$ child lookups during construction [src/core/file/fileTreeGenerate.ts:9-21]().

```typescript
export interface TreeNode {
  name: string;
  children: TreeNode[];
  isDirectory: boolean;
}
```

The tree supports rendering with `treeToString`, `treeToStringWithLineCounts`, and multi-root handling via `generateTreeStringWithRoots` [src/core/file/fileTreeGenerate.ts:74-191]().

Sources: [src/core/file/fileTreeGenerate.ts:3-207]()

## Permission and Access Checks

Before searching, Repomix performs permission checks via `checkDirectoryPermissions` in `src/core/file/permissionCheck.ts` to validate read, write, and execute permissions using `fs.access`.

Sources: [src/core/file/permissionCheck.ts:1-90]()

---

# Page: Worker-Based Processing Pipeline

# Worker-Based Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/file/fileCollect.ts](src/core/file/fileCollect.ts)
- [src/core/file/fileProcess.ts](src/core/file/fileProcess.ts)
- [src/core/file/workers/fileProcessWorker.ts](src/core/file/workers/fileProcessWorker.ts)
- [src/core/metrics/calculateOutputMetrics.ts](src/core/metrics/calculateOutputMetrics.ts)
- [src/core/metrics/workers/calculateMetricsWorker.ts](src/core/metrics/workers/calculateMetricsWorker.ts)
- [src/core/output/outputSplit.ts](src/core/output/outputSplit.ts)
- [src/core/packager/produceOutput.ts](src/core/packager/produceOutput.ts)
- [src/core/security/securityCheck.ts](src/core/security/securityCheck.ts)
- [src/core/security/validateFileSafety.ts](src/core/security/validateFileSafety.ts)
- [src/core/security/workers/securityCheckWorker.ts](src/core/security/workers/securityCheckWorker.ts)
- [src/core/treeSitter/queries/querySolidity.ts](src/core/treeSitter/queries/querySolidity.ts)
- [src/shared/processConcurrency.ts](src/shared/processConcurrency.ts)
- [src/shared/unifiedWorker.ts](src/shared/unifiedWorker.ts)
- [tests/core/file/fileCollect.test.ts](tests/core/file/fileCollect.test.ts)
- [tests/core/file/fileProcess.test.ts](tests/core/file/fileProcess.test.ts)
- [tests/core/metrics/calculateGitDiffMetrics.test.ts](tests/core/metrics/calculateGitDiffMetrics.test.ts)
- [tests/core/metrics/calculateGitLogMetrics.test.ts](tests/core/metrics/calculateGitLogMetrics.test.ts)
- [tests/core/metrics/calculateOutputMetrics.test.ts](tests/core/metrics/calculateOutputMetrics.test.ts)
- [tests/core/output/flagFullDirectoryStructure.test.ts](tests/core/output/flagFullDirectoryStructure.test.ts)
- [tests/core/output/outputSplit.test.ts](tests/core/output/outputSplit.test.ts)
- [tests/core/output/outputStyles/jsonStyle.test.ts](tests/core/output/outputStyles/jsonStyle.test.ts)
- [tests/core/packager/produceOutput.test.ts](tests/core/packager/produceOutput.test.ts)
- [tests/core/packager/splitOutput.test.ts](tests/core/packager/splitOutput.test.ts)
- [tests/core/security/securityCheck.test.ts](tests/core/security/securityCheck.test.ts)
- [tests/core/security/validateFileSafety.test.ts](tests/core/security/validateFileSafety.test.ts)
- [tests/core/treeSitter/LanguageParser.test.ts](tests/core/treeSitter/LanguageParser.test.ts)
- [tests/shared/processConcurrency.test.ts](tests/shared/processConcurrency.test.ts)

</details>



The purpose and scope of this page is to document the internal worker-based processing architecture of Repomix. This includes the Tinypool worker architecture, task distribution strategies, concurrency management formulas, runtime compatibility adaptations (such as Bun and child processes), and the three primary worker types: `fileProcess`, `securityCheck`, and `calculateMetrics` [src/shared/processConcurrency.ts:70-111]().

Sources: [src/shared/processConcurrency.ts:70-111](), [src/core/file/workers/fileProcessWorker.ts:12-26](), [src/core/security/workers/securityCheckWorker.ts:75-83](), [src/core/metrics/calculateOutputMetrics.ts:11-64]()

---

## Architecture Overview

The worker system implements parallel execution for CPU-intensive and I/O-bound operations across Repomix. It employs two distinct concurrency mechanisms:
1. **Tinypool Worker Pool** — Used by `processFiles`, `runSecurityCheck`, and metrics calculation for CPU-bound tasks across multiple worker threads or child processes [src/shared/processConcurrency.ts:70-111]().
2. **Main-Thread Promise Pool** — Used by `collectFiles` for concurrent I/O file reads without spawning worker threads [src/core/file/fileCollect.ts:23-37]().

### System Components and Code Mapping

The following diagram bridges the high-level worker subsystem concepts to their exact code implementations in the codebase:

```mermaid
graph TB
    subgraph NaturalLanguage["System Components"]
        Packer["Core Packager Orchestration"]
        FileCollect["File Collection I/O Pool"]
        FileProc["File Processing Worker"]
        SecCheck["Security Check Worker"]
        MetricsCalc["Metrics Calculation Worker"]
    end

    subgraph CodeSpace["Code Entities"]
        PackerFn["pack() in packager.ts"]
        CollectFn["collectFiles() in fileCollect.ts"]
        ProcFn["processFiles() in fileProcess.ts"]
        SecFn["runSecurityCheck() in securityCheck.ts"]
        MetricsFn["calculateOutputMetrics() in calculateOutputMetrics.ts"]
    end

    Packer --> PackerFn
    FileCollect --> CollectFn
    FileProc --> ProcFn
    SecCheck --> SecFn
    MetricsCalc --> MetricsFn
```

Sources: [src/shared/processConcurrency.ts:147-153](), [src/core/file/fileProcess.ts:84-155](), [src/core/security/securityCheck.ts:24-130](), [src/core/metrics/calculateOutputMetrics.ts:11-64]()

### Concurrency Architecture Flow

```mermaid
graph TB
    subgraph MainThread["Main Thread"]
        Packager["pack() in packager.ts"]
        CollectCaller["collectFiles() in fileCollect.ts"]
        ProcessCaller["processFiles() in fileProcess.ts"]
        SecurityCaller["runSecurityCheck() in securityCheck.ts"]
        MetricsCaller["calculateOutputMetrics() in calculateOutputMetrics.ts"]
    end

    subgraph Infrastructure["Worker Infrastructure in processConcurrency.ts"]
        InitTaskRunner["initTaskRunner()"]
        CreatePool["createWorkerPool()"]
        GetThreadCount["getWorkerThreadCount()"]
        GetWorkerPath["getWorkerPath()"]
    end

    subgraph WorkerPool["Tinypool Worker Pool"]
        Thread1["Worker Thread 1"]
        Thread2["Worker Thread 2"]
        ThreadN["Worker Thread N"]
    end

    subgraph Workers["Worker Implementations"]
        ProcessWorker["fileProcessWorker.ts"]
        SecurityWorker["securityCheckWorker.ts"]
        MetricsWorker["calculateMetricsWorker.ts"]
    end

    Packager --> CollectCaller
    Packager --> ProcessCaller
    Packager --> SecurityCaller
    Packager --> MetricsCaller

    ProcessCaller --> InitTaskRunner
    SecurityCaller --> InitTaskRunner
    MetricsCaller --> InitTaskRunner

    InitTaskRunner --> CreatePool
    CreatePool --> GetThreadCount
    CreatePool --> GetWorkerPath
    CreatePool --> WorkerPool

    Thread1 -.-> ProcessWorker
    Thread2 -.-> SecurityWorker
    ThreadN -.-> MetricsWorker
```

Sources: [src/shared/processConcurrency.ts:70-153](), [src/core/file/fileProcess.ts:84-155](), [src/core/security/securityCheck.ts:24-130](), [src/core/metrics/calculateOutputMetrics.ts:11-64]()

---

## Worker Pool Infrastructure

The `processConcurrency.ts` module provides the core infrastructure for managing worker pools using [Tinypool](https://github.com/tinylibs/tinypool), supporting both `worker_threads` and `child_process` execution runtimes [src/shared/processConcurrency.ts:70-111]().

### TaskRunner Interface

The `TaskRunner` interface defines the contract for executing tasks and cleaning up underlying worker resources [src/shared/processConcurrency.ts:142-145]():

```mermaid
classDiagram
    class TaskRunner~T,R~ {
        +run(task: T) Promise~R~
        +cleanup() Promise~void~
    }
    
    class WorkerOptions {
        +numOfTasks: number
        +workerType: WorkerType
        +runtime: WorkerRuntime
        +maxWorkerThreads: number
    }
    
    class Tinypool {
        +run(task: any) Promise~any~
        +destroy() Promise~void~
    }
    
    TaskRunner ..> WorkerOptions : created with
    TaskRunner --> Tinypool : wraps
```

Sources: [src/shared/processConcurrency.ts:11-16](), [src/shared/processConcurrency.ts:142-153]()

The `initTaskRunner<T, R>()` function creates a `TaskRunner` instance from `WorkerOptions` [src/shared/processConcurrency.ts:147-153]().

### Thread Count Calculation

Thread allocation follows a dynamic formula implemented in `getWorkerThreadCount()` to balance initialization overhead against parallelism benefits [src/shared/processConcurrency.ts:49-68]():

| Formula Component | Implementation | Purpose |
| ----------------- | -------------- | ------- |
| `TASKS_PER_THREAD` | `100` constant | Amortizes thread initialization cost [src/shared/processConcurrency.ts:43]() |
| `maxThreads` | `Math.max(minThreads, Math.min(effectiveConcurrency, Math.ceil(numOfTasks / 100)))` | Limits threads by CPU cores and task count [src/shared/processConcurrency.ts:62]() |
| `minThreads` | `1` | Always maintain at least one thread [src/shared/processConcurrency.ts:55]() |
| `processConcurrency` | `os.availableParallelism()` | System CPU capability [src/shared/processConcurrency.ts:45-47]() |

Sources: [src/shared/processConcurrency.ts:43-68]()

### Worker Path Resolution

The `getWorkerPath()` function supports both bundled (via `REPOMIX_WORKER_PATH`) and unbundled (development) environments [src/shared/processConcurrency.ts:23-40]().

| `WorkerType` value | Worker file |
| ------------------ | ----------- |
| `'fileProcess'` | `src/core/file/workers/fileProcessWorker.js` [src/shared/processConcurrency.ts:31-32]() |
| `'securityCheck'` | `src/core/security/workers/securityCheckWorker.js` [src/shared/processConcurrency.ts:33-34]() |
| `'calculateMetrics'` | `src/core/metrics/workers/calculateMetricsWorker.js` [src/shared/processConcurrency.ts:35-36]() |

Sources: [src/shared/processConcurrency.ts:23-40]()

---

## File Collection (Promise Pool)

File collection does **not** use Tinypool workers to avoid the overhead of spawning threads for simple disk I/O. Instead, `collectFiles()` uses a custom `promisePool` helper that runs up to `FILE_COLLECT_CONCURRENCY = 50` concurrent file reads on the main thread [src/core/file/fileCollect.ts:9-37]().

**`collectFiles()` task flow:**

```mermaid
graph TD
    CollectFiles["collectFiles() in fileCollect.ts"]
    PromisePool["promisePool() in fileCollect.ts"]
    ReadRawFile["readRawFile() in fileRead.js"]

    CollectFiles --> PromisePool
    PromisePool -->|"up to 50 concurrent"| ReadRawFile
```

Sources: [src/core/file/fileCollect.ts:9-82]()

---

## File Processing Worker (`fileProcess`)

The file processing stage applies transformations in two distinct phases [src/core/file/fileProcess.ts:72-83]():

1. **Heavy Transforms (Worker Threads):** AST manipulation for comment removal (`removeComments`) and Tree-sitter code compression (`compress`). These justify worker thread overhead [src/core/file/fileProcess.ts:117-155]().
2. **Lightweight Transforms (Main Thread):** Base64 truncation (`truncateBase64`), empty line removal (`removeEmptyLines`), trimming, and line numbering (`showLineNumbers`) [src/core/file/fileProcess.ts:21-70]().

### `FileProcessTask` Structure

| Field | Type | Purpose |
| ----- | ---- | ------- |
| `rawFile` | `RawFile` | File path and original uncompressed content [src/core/file/fileTypes.ts]() |
| `config` | `RepomixConfigMerged` | Merged configuration options for transformations [src/core/file/workers/fileProcessWorker.ts:14]() |
| `level` | `FileInclusionLevel` | Precomputed inclusion level (e.g., `'compress'`) [src/core/file/workers/fileProcessWorker.ts:17]() |

Sources: [src/core/file/fileProcess.ts:121-134](), [src/core/file/workers/fileProcessWorker.ts:12-18]()

---

## Security Check Worker (`securityCheck`)

The security check stage scans file content, Git diffs, and Git logs for exposed secrets and credentials using Secretlint [src/core/security/securityCheck.ts:33-71]().

### Batching for IPC Efficiency

To reduce Inter-Process Communication (IPC) round-trip overhead across many files, `runSecurityCheck` groups items into coarse-grained batches of `BATCH_SIZE = 50` [src/core/security/securityCheck.ts:22]().

**`SecurityCheckTask` structure:**
```typescript
export interface SecurityCheckTask {
  items: SecurityCheckItem[]; // Batch of items
}
```
Sources: [src/core/security/securityCheck.ts:95-98](), [src/core/security/workers/securityCheckWorker.ts:75-77]()

### Performance Optimizations
- **Concurrency Cap:** The security check pool is capped at a maximum of `2` workers to prevent resource contention with the metrics worker pool running concurrently [src/core/security/securityCheck.ts:84]().
- **Profiler Neutralization:** Inside the worker, `performance.mark` is patched to a no-op to eliminate $O(n^2)$ profiling overhead caused by `@secretlint/profiler` during large repository scans [src/core/security/workers/securityCheckWorker.ts:12-64]().

Sources: [src/core/security/securityCheck.ts:81-84](), [src/core/security/workers/securityCheckWorker.ts:54-64]()

---

## Metrics Calculation Worker (`calculateMetrics`)

The metrics calculation stage counts tokens using Tiktoken. Parallelization is applied to large outputs by splitting content into chunks [src/core/metrics/calculateOutputMetrics.ts:11-18]().

| Constant | Value | Purpose |
| -------- | ----- | ------- |
| `MIN_CONTENT_LENGTH_FOR_PARALLEL` | `1,000,000` bytes | 1MB threshold required to trigger parallel chunking [src/core/metrics/calculateOutputMetrics.ts:9]() |
| `TARGET_CHARS_PER_CHUNK` | `200,000` characters | Target chunk size balancing tokenization throughput and IPC overhead [src/core/metrics/calculateOutputMetrics.ts:8]() |

If content exceeds `MIN_CONTENT_LENGTH_FOR_PARALLEL`, it is sliced into chunks and evaluated in parallel via `calculateMetrics` workers [src/core/metrics/calculateOutputMetrics.ts:25-53]().

Sources: [src/core/metrics/calculateOutputMetrics.ts:8-64]()

---

## Runtime Compatibility

### Bun Compatibility
When running under Bun, the system detects the runtime environment and skips Tinypool's `pool.destroy()` method during cleanup, as Bun's underlying thread lifecycle differs from Node.js [src/shared/processConcurrency.ts:126-131]().

### Child Process Runtime
When configured with `runtime: 'child_process'`, configuration and environment context are passed via environment variables because `workerData` is not directly accessible in child process workers [src/shared/processConcurrency.ts:95-110]():
* `REPOMIX_WORKER_TYPE`: Identifies the task worker type [src/shared/processConcurrency.ts:100]().
* `REPOMIX_LOG_LEVEL`: Syncs logging verbosity [src/shared/processConcurrency.ts:102]().
* `FORCE_COLOR`: Preserves color output support in child processes [src/shared/processConcurrency.ts:104]().
* `TERM` / `COLUMNS`: Maintains terminal capabilities for progress spinner rendering [src/shared/processConcurrency.ts:106-108]().

Sources: [src/shared/processConcurrency.ts:70-120]()

---

# Page: Output Generation and Formatting

# Output Generation and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/metrics/workers/calculateMetricsWorker.ts](src/core/metrics/workers/calculateMetricsWorker.ts)
- [src/core/output/outputGenerate.ts](src/core/output/outputGenerate.ts)
- [src/core/output/outputSplit.ts](src/core/output/outputSplit.ts)
- [src/core/output/outputStyleDecorate.ts](src/core/output/outputStyleDecorate.ts)
- [src/core/output/outputStyles/markdownStyle.ts](src/core/output/outputStyles/markdownStyle.ts)
- [src/core/output/outputStyles/plainStyle.ts](src/core/output/outputStyles/plainStyle.ts)
- [src/core/output/outputStyles/xmlStyle.ts](src/core/output/outputStyles/xmlStyle.ts)
- [src/core/packager/produceOutput.ts](src/core/packager/produceOutput.ts)
- [src/shared/unifiedWorker.ts](src/shared/unifiedWorker.ts)
- [tests/core/metrics/calculateGitDiffMetrics.test.ts](tests/core/metrics/calculateGitDiffMetrics.test.ts)
- [tests/core/metrics/calculateGitLogMetrics.test.ts](tests/core/metrics/calculateGitLogMetrics.test.ts)
- [tests/core/output/flagFullDirectoryStructure.test.ts](tests/core/output/flagFullDirectoryStructure.test.ts)
- [tests/core/output/outputGenerate.test.ts](tests/core/output/outputGenerate.test.ts)
- [tests/core/output/outputSplit.test.ts](tests/core/output/outputSplit.test.ts)
- [tests/core/output/outputStyleDecorate.test.ts](tests/core/output/outputStyleDecorate.test.ts)
- [tests/core/output/outputStyles/jsonStyle.test.ts](tests/core/output/outputStyles/jsonStyle.test.ts)
- [tests/core/output/outputStyles/markdownStyle.test.ts](tests/core/output/outputStyles/markdownStyle.test.ts)
- [tests/core/output/outputStyles/plainStyle.test.ts](tests/core/output/outputStyles/plainStyle.test.ts)
- [tests/core/output/outputStyles/xmlStyle.test.ts](tests/core/output/outputStyles/xmlStyle.test.ts)
- [tests/core/packager/produceOutput.test.ts](tests/core/packager/produceOutput.test.ts)
- [tests/core/packager/splitOutput.test.ts](tests/core/packager/splitOutput.test.ts)
- [tests/integration-tests/fixtures/packager/outputs/simple-project-output.txt](tests/integration-tests/fixtures/packager/outputs/simple-project-output.txt)
- [tests/integration-tests/fixtures/packager/outputs/simple-project-output.xml](tests/integration-tests/fixtures/packager/outputs/simple-project-output.xml)

</details>



## Purpose and Scope

This document details the output generation and formatting subsystem of Repomix, which transforms processed files and repository metadata into final packaged text or machine-parsable representations. This encompasses the Handlebars template rendering engine, direct serialization for parsable formats, file manipulation, output splitting, sorting, and decorative metadata generation.

For information about core packaging orchestration, see [3.1 Core Packager System](). For details on file processing prior to output generation, see [3.3 Worker-Based Processing Pipeline]().

Sources: [src/core/output/outputGenerate.ts:1-116]()

## Overview

The output generation subsystem takes an array of `ProcessedFile` objects alongside repository configuration and constructs a cohesive document in one of four output styles: XML, Markdown, JSON, or Plain text. The system supports two distinct rendering pathways:

- **Template-Based Rendering**: Utilizes pre-compiled Handlebars templates with registered helpers to produce human-readable documents (`xml`, `markdown`, `plain`).
- **Direct Serialization**: Bypasses templates to construct strict schema structures using libraries like `FastXmlBuilder` or `JSON.stringify` for machine-parsable modes (`parsableStyle: true`).

Sources: [src/core/output/outputGenerate.ts:26-53](), [src/core/output/outputGenerate.ts:118-163]()

## Output Generation Pipeline

The following diagram illustrates the transformation flow from file sorting and context assembly to final output rendering across the codebase entities.

### Output Generation Pipeline & Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A[""File Sorting""] --> B[""Context Assembly""]
        B --> C[""Template Rendering""]
        B --> D[""Direct Serialization""]
    end

    subgraph "CodeEntitySpace"
        E["sortOutputFiles<br/>src/core/output/outputSort.ts"] --> F["generateOutput<br/>src/core/output/outputGenerate.ts"]
        F --> G["createRenderContext<br/>src/core/output/outputGenerate.ts"]
        G --> H["generateHandlebarOutput<br/>src/core/output/outputGenerate.ts"]
        G --> I["generateParsableXmlOutput<br/>src/core/output/outputGenerate.ts"]
        G --> J["generateParsableJsonOutput<br/>src/core/output/outputGenerate.ts"]
    end

    A -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    D -.-> J
```

Sources: [src/core/output/outputGenerate.ts:84-116]()

## Two Rendering Paths

### Template-Based Rendering (Handlebars)

Human-readable formats rely on Handlebars. Templates are fetched and compiled through `getCompiledTemplate()`, which caches compiled templates in `compiledTemplateCache` to avoid repeated compilation overhead [src/core/output/outputGenerate.ts:26-53]().

| Style | Template Function | Source File |
| :--- | :--- | :--- |
| `xml` | `getXmlTemplate()` | [src/core/output/outputStyles/xmlStyle.ts:1-89]() |
| `markdown` | `getMarkdownTemplate()` | [src/core/output/outputStyles/markdownStyle.ts:6-87]() |
| `plain` | `getPlainTemplate()` | [src/core/output/outputStyles/plainStyle.ts:4-109]() |

Sources: [src/core/output/outputGenerate.ts:26-53](), [src/core/output/outputStyles/xmlStyle.ts:1-89](), [src/core/output/outputStyles/markdownStyle.ts:6-87](), [src/core/output/outputStyles/plainStyle.ts:4-109]()

### Direct Serialization

When `parsableStyle` is enabled, the system circumvents text templates to output structured data directly.

- **Parsable XML**: Uses `fast-xml-builder` (`FastXmlBuilder`) with `ignoreAttributes: false` to generate valid XML elements containing attributes for file paths (`@_path`) [src/core/output/outputGenerate.ts:118-146]().
- **Parsable JSON**: Serializes the `RenderContext` directly using `JSON.stringify(..., null, 2)` to build structured JSON outputs [src/core/output/outputGenerate.ts:165-215]().

Sources: [src/core/output/outputGenerate.ts:118-215]()

## RenderContext Construction and Data Flow

The `RenderContext` serves as the data payload passed to Handlebars templates or serializers [src/core/output/outputGenerate.ts:84-116](). It is built via `createRenderContext()`, which computes line counts, safe Markdown backtick delimiters, and header blocks.

### RenderContext Mapping & Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1[""Line Count Calculation""] --> NL3[""RenderContext Construction""]
        NL2[""Markdown Delimiter Calculation""] --> NL3
        NL4[""Decorative Header & Summary Generation""] --> NL3
    end

    subgraph "CodeEntitySpace"
        CE1["calculateFileLineCounts<br/>src/core/output/outputGenerate.ts"] --> CE3["createRenderContext<br/>src/core/output/outputGenerate.ts"]
        CE2["calculateMarkdownDelimiter<br/>src/core/output/outputGenerate.ts"] --> CE3
        CE4["generateHeader<br/>src/core/output/outputStyleDecorate.ts"] --> CE3
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL4 -.-> CE4
```

- `calculateFileLineCounts()`: Computes line counts for each processed file, handling empty files and trailing newlines [src/core/output/outputGenerate.ts:67-82]().
- `calculateMarkdownDelimiter()`: Dynamically determines the length of code fence backticks by scanning all file contents, directory trees, and git diffs to prevent nested markdown code blocks from prematurely terminating the outer code fence [src/core/output/outputGenerate.ts:60-65]().

Sources: [src/core/output/outputGenerate.ts:60-116](), [src/core/output/outputStyleDecorate.ts:56-99]()

## Output Splitting and Grouping

When output size exceeds specified limits, `outputSplit.ts` divides the package into manageable parts [src/core/output/outputSplit.ts:167-193]().

- **`buildOutputSplitGroups()`**: Aggregates processed files and file paths into groups keyed by their root directory entry [src/core/output/outputSplit.ts:78-106]().
- **`subdivideSplitGroup()`**: Repartitions oversized groups one directory level deeper (e.g., splitting `src` into `src/components`, `src/utils`) when a single root group exceeds `maxBytesPerPart` [src/core/output/outputSplit.ts:44-76]().
- **`generateSplitOutputParts()`**: Iteratively renders chunk files up to the configured byte threshold [src/core/output/outputSplit.ts:167-193]().

Sources: [src/core/output/outputSplit.ts:44-193]()

## Output Sorting

Output file order can be customized via `sortOutputFiles()`, which handles sorting alphabetically by path or sorting based on Git change frequency when `sortByChanges` is enabled in configuration [tests/core/output/outputGenerate.test.ts:26-66]().

Sources: [tests/core/output/outputGenerate.test.ts:26-66]()

## Decorative Content Generation

The `outputStyleDecorate.ts` module constructs explanatory headers, summaries, and usage guidelines based on configuration analysis (`analyzeContent()`) [src/core/output/outputStyleDecorate.ts:25-54]().

- **`generateHeader()`**: Describes codebase scope (entire repository vs. subset) and lists active processing flags [src/core/output/outputStyleDecorate.ts:56-99]().
- **`generateSummaryPurpose()`**: Details the AI-friendly intent of the packaged document [src/core/output/outputStyleDecorate.ts:101-113]().
- **`generateSummaryUsageGuidelines()`**: Outlines read-only compliance, path conventions, and custom prompt/instruction alerts [src/core/output/outputStyleDecorate.ts:137-148]().
- **`generateSummaryNotes()`**: Enumerates exclusion rules, gitignore application status, and binary file exclusions [src/core/output/outputStyleDecorate.ts:150-177]().

Sources: [src/core/output/outputStyleDecorate.ts:1-213]()

## Error Handling

The subsystem handles Node.js string length boundaries. If a `RangeError` (Invalid string length) occurs during Handlebars template rendering, the system isolates the largest files in the repository and raises a structured `RepomixError` advising the user to ignore large files or enable output splitting [src/core/output/outputGenerate.ts:226-244]().

Sources: [src/core/output/outputGenerate.ts:226-244]()

---

# Page: Security and Validation Systems

# Security and Validation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/file/fileCollect.ts](src/core/file/fileCollect.ts)
- [src/core/file/fileProcess.ts](src/core/file/fileProcess.ts)
- [src/core/file/truncateBase64.ts](src/core/file/truncateBase64.ts)
- [src/core/metrics/calculateOutputMetrics.ts](src/core/metrics/calculateOutputMetrics.ts)
- [src/core/security/securityCheck.ts](src/core/security/securityCheck.ts)
- [src/shared/errorHandle.ts](src/shared/errorHandle.ts)
- [src/shared/processConcurrency.ts](src/shared/processConcurrency.ts)
- [tests/core/file/fileCollect.test.ts](tests/core/file/fileCollect.test.ts)
- [tests/core/file/fileProcess.test.ts](tests/core/file/fileProcess.test.ts)
- [tests/core/file/truncateBase64.test.ts](tests/core/file/truncateBase64.test.ts)
- [tests/core/metrics/calculateOutputMetrics.test.ts](tests/core/metrics/calculateOutputMetrics.test.ts)
- [tests/core/metrics/workers/calculateMetricsWorker.test.ts](tests/core/metrics/workers/calculateMetricsWorker.test.ts)
- [tests/core/security/securityCheck.test.ts](tests/core/security/securityCheck.test.ts)
- [tests/mcp/tools/packRemoteRepositoryTool.test.ts](tests/mcp/tools/packRemoteRepositoryTool.test.ts)
- [tests/shared/errorHandle.test.ts](tests/shared/errorHandle.test.ts)
- [tests/shared/logger.test.ts](tests/shared/logger.test.ts)
- [tests/shared/memoryUtils.test.ts](tests/shared/memoryUtils.test.ts)
- [tests/shared/processConcurrency.test.ts](tests/shared/processConcurrency.test.ts)
- [tests/shared/unifiedWorker.test.ts](tests/shared/unifiedWorker.test.ts)

</details>



This page details Repomix's security scanning, Secretlint worker architecture, base64 content truncation, permission/path validation, and error handling mechanics. These subsystems ensure sensitive information is filtered out prior to packaging, file inputs are safely validated, and execution faults are robustly handled across worker boundaries.

---

## 1. Security Scanning and Secretlint Architecture

Repomix integrates Secretlint to detect sensitive data (such as API keys, tokens, and passwords) within source files, Git diffs, and Git logs [src/core/security/securityCheck.ts:38-65](). Security scanning is orchestrated by `runSecurityCheck` and executed concurrently via Tinypool worker threads running `securityCheckWorker` [src/core/security/securityCheck.ts:87-117]().

### Security Validation and Worker Pipeline

The diagram below bridges natural language descriptions with exact code entities involved in the security checking pipeline.

Title: "Security Validation Pipeline Code Entities"
```mermaid
flowchart TB
    subgraph SecurityCheck["src/core/security/securityCheck.ts"]
        RunSecCheck["runSecurityCheck()"]
        Batching["Batching (BATCH_SIZE = 50)"]
    end

    subgraph ProcessConcurrency["src/shared/processConcurrency.ts"]
        InitTaskRunner["initTaskRunner()"]
        CreateWorkerPool["createWorkerPool()"]
    end

    subgraph Worker["src/core/security/workers/securityCheckWorker.ts"]
        SecWorker["securityCheckWorker default export"]
        RunLint["runSecretLint()"]
        ConfigCreate["createSecretLintConfig()"]
    end

    subgraph External["External Dependencies"]
        LintSource["lintSource() @secretlint/core"]
        PresetRecommend["creator @secretlint/secretlint-rule-preset-recommend"]
    end

    RunSecCheck --> InitTaskRunner
    InitTaskRunner --> CreateWorkerPool
    RunSecCheck --> Batching
    Batching --> SecWorker
    SecWorker --> RunLint
    RunLint --> ConfigCreate
    ConfigCreate --> PresetRecommend
    RunLint --> LintSource
```
Sources: [src/core/security/securityCheck.ts:24-130](), [src/shared/processConcurrency.ts:70-153]()

### `securityCheckWorker` Implementation Details

The security check worker optimizes execution performance within the thread pool:

1.  **Preset Configuration**: `createSecretLintConfig` initializes the recommendation preset bundle (`@secretlint/secretlint-rule-preset-recommend`).
2.  **Batching Strategy**: `runSecurityCheck` groups items into batches of `BATCH_SIZE = 50` to reduce IPC overhead across worker thread communication, capping worker thread usage at `Math.min(2, deps.getProcessConcurrency())` to prevent contention with concurrent worker pools [src/core/security/securityCheck.ts:22-84]().
3.  **Task Runner Integration**: `runSecurityCheck` initializes a task runner via `deps.initTaskRunner` to execute the batch processing asynchronously across worker threads [src/core/security/securityCheck.ts:87-92]().

Sources: [src/core/security/securityCheck.ts:22-130](), [src/shared/processConcurrency.ts:147-153]()

---

## 2. Base64 Content Truncation

To prevent large encoded payloads (such as embedded images or binary blobs) from bloating packed output and consuming excessive AI token windows, Repomix applies heuristic base64 truncation during lightweight file transformations.

When configured via `output.truncateBase64`, `applyLightweightTransforms` processes each file's content through `truncateBase64Content` to compress long base64 strings into concise placeholders [src/core/file/fileProcess.ts:38-40](). The `truncateBase64Content` function uses regular expressions to identify `data:` URIs and standalone base64 strings.

Sources: [src/core/file/fileProcess.ts:38-40](), [tests/core/file/truncateBase64.test.ts:8-43]()

---

## 3. Permission and Path Validation

Repomix enforces rigorous checks when discovering, collecting, and reading file assets to guarantee safety and performance:

-   **File Collection Concurrency**: `collectFiles` uses a promise pool bounded by `FILE_COLLECT_CONCURRENCY = 50` to balance I/O throughput and file descriptor limits [src/core/file/fileCollect.ts:9-11](), [src/core/file/fileCollect.ts:55-64]().
-   **Size and Binary Gating**: `collectFiles` reads raw files using `deps.readRawFile` while enforcing `maxFileSize` constraints derived from configuration parameters [src/core/file/fileCollect.ts:53-57]().

Sources: [src/core/file/fileCollect.ts:9-82]()

---

## 4. Error Handling and Schema Validation Architecture

Repomix relies on a hierarchical error system defined in `src/shared/errorHandle.ts` to categorize operational, configuration, and user-cancelled states [src/shared/errorHandle.ts:5-24]().

### Error Hierarchy and Validation Code Entities

Title: "Error Handling and Schema Validation Code Entities"
```mermaid
flowchart TD
    subgraph ErrorClasses["src/shared/errorHandle.ts"]
        RepomixErr["RepomixError"]
        ConfigValErr["RepomixConfigValidationError"]
        CancelErr["OperationCancelledError"]
    end

    subgraph Handlers["Error Processing"]
        HandleErr["handleError()"]
        RethrowSchema["rethrowValidationErrorIfSchemaError()"]
    end

    subgraph Validators["Schema Parsers"]
        ZodErr["ZodError (duck-typed)"]
        ValiErr["ValiError (duck-typed)"]
    end

    ZodErr --> RethrowSchema
    ValiErr --> RethrowSchema
    RethrowSchema --> ConfigValErr

    RepomixErr --> HandleErr
    ConfigValErr --> HandleErr
    CancelErr --> HandleErr
```
Sources: [src/shared/errorHandle.ts:5-176]()

### Cross-Boundary Error Handling and Duck Typing

-   **Worker Serialization Recovery**: Errors crossing worker thread boundaries lose prototype chain bindings (`instanceof Error`). Repomix implements duck-typing checkers (`isError`, `isRepomixError`, `isOperationCancelledError`) to reliably inspect error object shape (`name`, `message`) across process boundaries [src/shared/errorHandle.ts:93-134]().
-   **Schema Validation Formatting**: `rethrowValidationErrorIfSchemaError` inspects Zod and Valibot validation exceptions (handling Valibot's `{ key }` object path structures and stripping empty path segments) to formulate clean, readable `RepomixConfigValidationError` messages [src/shared/errorHandle.ts:143-176]().

Sources: [src/shared/errorHandle.ts:93-176]()

---

# Page: Git Integration

# Git Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/git/archiveEntryFilter.ts](src/core/git/archiveEntryFilter.ts)
- [src/core/git/gitCommand.ts](src/core/git/gitCommand.ts)
- [src/core/git/gitDiffHandle.ts](src/core/git/gitDiffHandle.ts)
- [src/core/git/gitHubArchive.ts](src/core/git/gitHubArchive.ts)
- [src/core/git/gitHubArchiveApi.ts](src/core/git/gitHubArchiveApi.ts)
- [src/core/git/gitLogHandle.ts](src/core/git/gitLogHandle.ts)
- [src/core/git/gitMetadataEndpoint.ts](src/core/git/gitMetadataEndpoint.ts)
- [src/core/git/gitRemoteHandle.ts](src/core/git/gitRemoteHandle.ts)
- [src/core/git/gitRemoteParse.ts](src/core/git/gitRemoteParse.ts)
- [src/core/git/gitRemoteUrl.ts](src/core/git/gitRemoteUrl.ts)
- [src/core/git/gitRepositoryHandle.ts](src/core/git/gitRepositoryHandle.ts)
- [src/core/metrics/calculateGitDiffMetrics.ts](src/core/metrics/calculateGitDiffMetrics.ts)
- [src/core/metrics/calculateGitLogMetrics.ts](src/core/metrics/calculateGitLogMetrics.ts)
- [src/core/output/outputSort.ts](src/core/output/outputSort.ts)
- [tests/core/git/archiveEntryFilter.test.ts](tests/core/git/archiveEntryFilter.test.ts)
- [tests/core/git/gitCommand.test.ts](tests/core/git/gitCommand.test.ts)
- [tests/core/git/gitHubArchive.test.ts](tests/core/git/gitHubArchive.test.ts)
- [tests/core/git/gitHubArchiveApi.test.ts](tests/core/git/gitHubArchiveApi.test.ts)
- [tests/core/git/gitLogHandle.test.ts](tests/core/git/gitLogHandle.test.ts)
- [tests/core/git/gitMetadataEndpoint.test.ts](tests/core/git/gitMetadataEndpoint.test.ts)
- [tests/core/git/gitRemoteHandle.test.ts](tests/core/git/gitRemoteHandle.test.ts)
- [tests/core/git/gitRemoteParse.test.ts](tests/core/git/gitRemoteParse.test.ts)
- [tests/core/output/outputSort.test.ts](tests/core/output/outputSort.test.ts)

</details>



This page documents the Git subsystem in Repomix, covering command wrappers and hardening (`src/core/git/gitCommand.ts`), remote URL parsing and security validation (`src/core/git/gitRemoteParse.ts`), GitHub archive streaming downloads (`src/core/git/gitHubArchive.ts`), Git log and diff extraction (`src/core/git/gitLogHandle.ts`, `src/core/git/gitDiffHandle.ts`), change-based file sorting (`src/core/output/outputSort.ts`), and metric calculations.

For context on how the Git subsystem is invoked by the top-level orchestrator, see the Core Packager System page ([3.1]()). For remote repository processing from the user's perspective, see ([2.4]()).

Sources: [src/core/git/gitCommand.ts:1-198](), [src/core/git/gitRemoteParse.ts:1-204](), [src/core/git/gitHubArchive.ts:1-197](), [src/core/git/gitHubArchiveApi.ts:1-68](), [src/core/output/outputSort.ts:1-139]()

---

## Module Architecture

The Git subsystem is partitioned into modular utilities, each managing a specific domain of Git interaction, remote URL resolution, metadata protection, and archive streaming.

### Git Subsystem Architecture

```mermaid
graph TD
    subgraph "Core Orchestrator"
        packager["packager.ts"]
    end

    subgraph "Git Subsystem"
        gitCommand["gitCommand.ts\nexecGitShallowClone()\nexecGitLogFilenames()\nexecGitDiff()\nexecGitRevParse()"]
        gitLogHandle["gitLogHandle.ts\ngetGitLogs()\nparseGitLog()"]
        gitDiffHandle["gitDiffHandle.ts\ngetGitDiff()"]
        gitRemoteParse["gitRemoteParse.ts\nparseRemoteValue()\nparseGitHubRepoInfo()"]
        gitHubArchive["gitHubArchive.ts\ndownloadGitHubArchive()"]
        gitMetadataEndpoint["gitMetadataEndpoint.ts\nassertNotMetadataEndpoint()"]
        outputSort["outputSort.ts\nsortOutputFiles()\nprefetchSortData()"]
    end

    packager --> gitCommand
    packager --> gitLogHandle
    packager --> gitDiffHandle
    packager --> gitHubArchive
    packager --> outputSort

    gitLogHandle --> gitCommand
    gitDiffHandle --> gitCommand
    gitHubArchive --> gitRemoteParse
    gitRemoteParse --> gitMetadataEndpoint
    gitCommand --> gitMetadataEndpoint
    outputSort --> gitCommand
```

Sources: [src/core/git/gitCommand.ts:42-198](), [src/core/git/gitLogHandle.ts:62-114](), [src/core/git/gitDiffHandle.ts:1-30](), [src/core/git/gitRemoteParse.ts:52-123](), [src/core/git/gitHubArchive.ts:51-104](), [src/core/output/outputSort.ts:94-130]()

---

## Git Command Wrappers and Hardening (`gitCommand.ts`)

All Git operations are executed via Node's `execFile` (promisified as `execFileAsync`) to prevent shell injection vulnerabilities [src/core/git/gitCommand.ts:1-9](). Each helper function accepts a dependency injection parameter (`deps`) for testability.

### Security Hardening Against Untrusted Repositories
A repository's own `.git/config` can name executables that Git executes while reading history (such as `gpg.program`, `diff.external`, per-attribute textconv drivers, and `core.fsmonitor`). Because Repomix runs read-only Git commands inside directories it did not create (such as local packs of untrusted checkouts), malicious repositories could otherwise turn `git log` or `git diff` into remote code execution on the host. 

To neutralize this vector, Repomix applies strict hardening flags:
- `GIT_UNTRUSTED_CONFIG_ARGS = ['-c', 'core.fsmonitor=']`: Overrides `core.fsmonitor` to empty [src/core/git/gitCommand.ts:28-28]().
- `GIT_LOG_HARDENING_ARGS = ['--no-show-signature', '--no-ext-diff', '--no-textconv']`: Disables signature verification and external diff/textconv drivers during log operations [src/core/git/gitCommand.ts:29-29]().
- `GIT_DIFF_HARDENING_ARGS = ['--no-ext-diff', '--no-textconv']`: Disables external diff and textconv drivers during diff operations [src/core/git/gitCommand.ts:30-30]().

| Function | Underlying Git Command | Behavior on Error |
|---|---|---|
| `execGitLogFilenames` | `git -C <dir> -c core.fsmonitor= log --no-show-signature --no-ext-diff --no-textconv --pretty=format: --name-only -n <n>` | Returns `[]`, records trace log [src/core/git/gitCommand.ts:42-67]() |
| `execGitDiff` | `git -C <dir> -c core.fsmonitor= diff --no-color [options] --no-ext-diff --no-textconv` | Re-throws error [src/core/git/gitCommand.ts:69-95]() |
| `execGitVersion` | `git --version` | Re-throws error [src/core/git/gitCommand.ts:97-109]() |
| `execGitRevParse` | `git -C <dir> -c core.fsmonitor= rev-parse --is-inside-work-tree` | Re-throws error [src/core/git/gitCommand.ts:111-130]() |
| `execLsRemote` | `git ls-remote --heads --tags -- <url>` | Re-throws error [src/core/git/gitCommand.ts:132-147]() |
| `execLsRemoteHead` | `git ls-remote -- <url> HEAD` | Probe with 5s timeout [src/core/git/gitCommand.ts:153-168]() |
| `execGitShallowClone` | `git clone --depth 1` or `init` + `fetch` | Re-throws with short-SHA fallback [src/core/git/gitCommand.ts:170-198]() |

Remote-touching operations (`execLsRemote`, `execGitShallowClone`) use a shared options object `gitRemoteOpts` configured with a 30-second timeout and `GIT_TERMINAL_PROMPT: '0'` [src/core/git/gitCommand.ts:32-34](). Existence probes use a faster 5-second timeout and suppress Windows Git Credential Manager GUI prompts via `GCM_INTERACTIVE: 'never'` [src/core/git/gitCommand.ts:39-40]().

Sources: [src/core/git/gitCommand.ts:1-198]()

---

## Remote URL Parsing, Validation, and Metadata Security

Repomix handles shorthand repository names, standard HTTP/SSH URLs, and cloud instance metadata protection.

### Metadata Endpoint Protection (`gitMetadataEndpoint.ts`)
To prevent AI agent injections from forcing Repomix to clone cloud instance metadata endpoints (e.g., AWS IMDS, GCP metadata), `assertNotMetadataEndpoint` inspects remote values before execution [src/core/git/gitMetadataEndpoint.ts:3-12](). 

It rejects hosts matching `BLOCKED_HOSTS` or the `LINK_LOCAL_IPV4_RE` range (`169.254.0.0/16`). It accounts for obfuscation techniques including IPv4 hex/octal/decimal aliases, IPv6 literals, and SCP-like syntax.

Sources: [src/core/git/gitMetadataEndpoint.ts:3-12](), [tests/core/git/gitMetadataEndpoint.test.ts:76-102]()

### Remote Repository Parsing (`gitRemoteParse.ts` and `gitRemoteUrl.ts`)
`parseRemoteValue` processes remote inputs, expanding GitHub shorthands (e.g., `yamadashy/repomix`) and supporting Azure DevOps URLs (`dev.azure.com`, `*.visualstudio.com`) [src/core/git/gitRemoteParse.ts:52-85](). `parseGitHubRepoInfo` extracts the repository `owner`, `repo`, and optional `ref` (branch, tag, or commit SHA) [src/core/git/gitRemoteParse.ts:148-204](). `isExplicitRemoteUrl` and `isValidShorthand` provide lightweight prefix and shorthand validation without pulling in `git-url-parse` [src/core/git/gitRemoteUrl.ts:1-44]().

Sources: [src/core/git/gitRemoteParse.ts:1-204](), [src/core/git/gitRemoteUrl.ts:1-44](), [tests/core/git/gitRemoteParse.test.ts:37-165]()

---

## Shallow Clone and Git Worktree Support

`execGitShallowClone` handles cloning remote repositories based on whether a `remoteBranch` ref is specified [src/core/git/gitCommand.ts:170-198]().

### Git Shallow Clone and Worktree Execution

```mermaid
graph TD
    subgraph "Execution Pipeline"
        execShallow["execGitShallowClone()"]
        revParse["execGitRevParse()"]
    end

    subgraph "Operations"
        cloneDirect["git clone --depth 1"]
        fetchRef["git fetch --depth 1 origin"]
        fallbackSha["git fetch origin"]
        removeGit["fs.rm('.git', { recursive: true })"]
        checkWorktree["git rev-parse --is-inside-work-tree"]
    end

    execShallow --> hasBranch{"remoteBranch\nspecified?"}
    hasBranch -- "No" --> cloneDirect --> removeGit
    hasBranch -- "Yes" --> fetchRef --> fetchSucceeded{"Succeeded?"}
    fetchSucceeded -- "Yes" --> removeGit
    fetchSucceeded -- "No: Ref Not Found" --> isShortSha{"Is Short SHA?\n/^[0-9a-f]{4,39}$/i"}
    isShortSha -- "Yes" --> fallbackSha --> removeGit
    isShortSha -- "No" --> err["Throw Error"]
    
    revParse --> checkWorktree
```

Sources: [src/core/git/gitCommand.ts:111-198](), [tests/core/git/gitCommand.test.ts:131-188]()

### Safety Guarantee on `.git` Removal
After cloning or fetching, the `.git` directory is unconditionally removed (`await fs.rm(path.join(directory, '.git'), ...)`). This is a critical security measure: packing operations execute `git log` by default, and Git honors the repository's local `.git/config` settings (such as `gpg.program`). Removing `.git` prevents a cloned repository from executing arbitrary host commands during packing [src/core/git/gitCommand.ts:188-196]().

### Git Worktree Support
Repomix verifies local repositories using `execGitRevParse`, which runs `git rev-parse --is-inside-work-tree` [src/core/git/gitCommand.ts:111-130](). This successfully validates standard working trees as well as linked Git worktrees.

Sources: [src/core/git/gitCommand.ts:111-198](), [tests/core/git/gitCommand.test.ts:131-188]()

---

## Git Log Retrieval, Diff Extraction, and Change-Based File Sorting

Repomix extracts Git commit logs and diffs to provide historical context and change metrics in packed outputs.

### Git Log Retrieval (`gitLogHandle.ts`)
`getGitLogs` checks if `config.output.git.includeLogs` is enabled and fetches logs using `execGitLog` [src/core/git/gitLogHandle.ts:62-114](). 
- **Separator Strategy**: To safely parse commit messages that contain newlines, Git logs are formatted with a null character record separator (`GIT_LOG_RECORD_SEPARATOR = '\x00'`, `--pretty=format:%x00%ad|%s`) [src/core/git/gitLogHandle.ts:7-13]().
- `parseGitLog` splits the raw output by `\x00` and extracts commit dates, messages, and modified file lists [src/core/git/gitLogHandle.ts:26-60]().

Sources: [src/core/git/gitLogHandle.ts:1-114](), [tests/core/git/gitLogHandle.test.ts:1-100]()

### Change-Based File Sorting (`outputSort.ts`)
When configured (`output.git.sortByChanges`), Repomix invokes `sortOutputFiles` [src/core/output/outputSort.ts:94-114](), which uses `getFileChangeCounts` [src/core/output/outputSort.ts:28-60]() backed by `getFileChangeCount` and `isGitInstalled` [src/core/output/outputSort.ts:6-6](). Counts are cached in memory via `fileChangeCountsCache` to avoid spawning repeated Git subprocesses [src/core/output/outputSort.ts:10-17](). Additionally, `prefetchSortData` can pre-load change metrics on the critical path [src/core/output/outputSort.ts:121-130](). Files are then sorted by modification frequency (`sortFilesByChangeCounts`) to elevate frequently changed files in packed LLM outputs [src/core/output/outputSort.ts:132-139]().

Sources: [src/core/output/outputSort.ts:1-139](), [tests/core/output/outputSort.test.ts:1-140]()

### Git Diff Extraction (`gitDiffHandle.ts`)
`getGitDiff` retrieves the Git diff for the current working tree or staged changes, applying hardening flags via `execGitDiff` [src/core/git/gitDiffHandle.ts:1-30](). This ensures that external diff tools or text converters defined in the repository's `.git/config` are not executed.

Sources: [src/core/git/gitDiffHandle.ts:1-30](), [src/core/git/gitCommand.ts:69-95]()

---

## GitHub Archive Streaming Download (`gitHubArchive.ts`)

For remote GitHub repositories, Repomix bypasses cloning by downloading and streaming a `.tar.gz` archive directly via `codeload.github.com` [src/core/git/gitHubArchiveApi.ts:5-15]().

### Streaming Pipeline (`gitHubArchive.ts`)
`downloadGitHubArchive` manages retries (default 3 attempts) and fallback URLs (HEAD, master, tags) [src/core/git/gitHubArchive.ts:51-104](). `downloadAndExtractArchive` pipes the HTTP response through gunzip and tar extraction directly to disk without writing temporary archive files [src/core/git/gitHubArchive.ts:111-192]().

### GitHub Archive Streaming Pipeline

```mermaid
graph LR
    fetch["globalThis.fetch"]
    nodeStream["Readable.fromWeb"]
    progressStream["Transform"]
    gunzipStream["zlib.createGunzip"]
    extractStream["tar.extract"]
    disk["Files on Disk"]

    fetch --> nodeStream --> progressStream --> gunzipStream --> extractStream --> disk
```

Sources: [src/core/git/gitHubArchive.ts:51-192](), [src/core/git/gitHubArchiveApi.ts:1-36]()

- **Progress Tracking**: A `Transform` stream calculates download progress every 100ms [src/core/git/gitHubArchive.ts:140-156]().
- **Entry Filtering**: Binary files and unwanted paths are skipped via `createArchiveEntryFilter` during extraction [src/core/git/gitHubArchive.ts:171-177]().

Sources: [src/core/git/gitHubArchive.ts:51-192](), [src/core/git/gitHubArchiveApi.ts:1-36](), [tests/core/git/gitHubArchive.test.ts:99-131]()

---

## Git Metrics Calculation

Repomix computes token metrics for Git diffs and logs when enabled in the configuration.

`calculateGitDiffMetrics` evaluates work tree and staged diff contents, dispatching token counting tasks to worker threads (`runTokenCount`) to maintain CLI responsiveness [src/core/metrics/calculateGitDiffMetrics.ts:9-58](). Similarly, Git log content token counts are processed asynchronously during log retrieval.

Sources: [src/core/metrics/calculateGitDiffMetrics.ts:1-58](), [src/core/git/gitLogHandle.ts:62-114]()

---

# Page: Configuration Loading and Merging

# Configuration Loading and Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/actions/defaultAction.ts](src/cli/actions/defaultAction.ts)
- [src/cli/actions/remoteAction.ts](src/cli/actions/remoteAction.ts)
- [src/cli/cliRun.ts](src/cli/cliRun.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/config/configLoad.ts](src/config/configLoad.ts)
- [src/config/configSchema.ts](src/config/configSchema.ts)
- [tests/cli/actions/defaultAction.test.ts](tests/cli/actions/defaultAction.test.ts)
- [tests/cli/actions/remoteAction.test.ts](tests/cli/actions/remoteAction.test.ts)
- [tests/cli/cliRun.test.ts](tests/cli/cliRun.test.ts)
- [tests/config/configLoad.integration.test.ts](tests/config/configLoad.integration.test.ts)
- [tests/config/configLoad.test.ts](tests/config/configLoad.test.ts)
- [tests/config/configSchema.test.ts](tests/config/configSchema.test.ts)
- [tests/fixtures/config-js/repomix-dynamic.config.js](tests/fixtures/config-js/repomix-dynamic.config.js)
- [tests/fixtures/config-js/repomix.config.js](tests/fixtures/config-js/repomix.config.js)
- [tests/fixtures/config-js/repomix.config.mjs](tests/fixtures/config-js/repomix.config.mjs)
- [tests/fixtures/config-ts/repomix-dynamic.config.ts](tests/fixtures/config-ts/repomix-dynamic.config.ts)
- [tests/fixtures/config-ts/repomix.config.cts](tests/fixtures/config-ts/repomix.config.cts)
- [tests/fixtures/config-ts/repomix.config.mts](tests/fixtures/config-ts/repomix.config.mts)
- [tests/fixtures/config-ts/repomix.config.ts](tests/fixtures/config-ts/repomix.config.ts)
- [tsconfig.build.json](tsconfig.build.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document details the configuration discovery, loading, parsing, security verification, schema validation, and merging subsystem within Repomix. It covers the implementation of the `loadFileConfig` discovery algorithm [src/config/configLoad.ts:85-139](), dynamic module loading via `jiti` for TypeScript and JavaScript files [src/config/configLoad.ts:77-83](), JSON5 parsing with comment support [src/config/configLoad.ts:4](), Valibot-based schema validation [src/config/configSchema.ts:1-120](), and the multi-source priority merging architecture.

---

## Configuration File Discovery

The configuration system executes a priority-based discovery search algorithm across local project directories and global configuration paths. This is orchestrated by `loadFileConfig` [src/config/configLoad.ts:85-139]() and utilizes `findLocalConfigPath` [src/config/configLoad.ts:66-69]().

### Search Order and Priority

When no explicit configuration path (`--config`) is provided via the CLI, Repomix searches for configuration files in a specific order of precedence:
1. Local workspace configuration files matching `defaultConfigPaths` [src/config/configLoad.ts:20-30]().
2. Global configuration files located inside the global directory resolved by `getGlobalDirectory()` [src/config/configLoad.ts:32-35]().

Title: "Configuration Discovery and Loading Bridge"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ConfigDiscovery["Configuration File Discovery"]
        JSLdr["TypeScript and JS Execution"]
        Parser["JSON5 Static Parsing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        LoadFileConfig["loadFileConfig"]
        FindLocal["findLocalConfigPath"]
        DefaultPaths["defaultConfigPaths"]
        JitiImport["defaultJitiImport"]
        LoadAndVal["loadAndValidateConfig"]
    end

    ConfigDiscovery --> LoadFileConfig
    LoadFileConfig --> FindLocal
    FindLocal --> DefaultPaths
    JSLdr --> JitiImport
    JitiImport --> LoadAndVal
```
Sources: [src/config/configLoad.ts:20-30](), [src/config/configLoad.ts:66-69](), [src/config/configLoad.ts:77-83](), [src/config/configLoad.ts:85-139](), [src/config/configLoad.ts:160-183]()

### File Extension Priority Order

The system checks for configuration files matching the following prioritized list of extensions (`defaultConfigPaths`) [src/config/configLoad.ts:20-30]():
- TypeScript: `repomix.config.ts`, `repomix.config.mts`, `repomix.config.cts`
- JavaScript: `repomix.config.js`, `repomix.config.mjs`, `repomix.config.cjs`
- JSON/JSON5: `repomix.config.json5`, `repomix.config.jsonc`, `repomix.config.json`

Sources: [src/config/configLoad.ts:20-30]()

---

## File Format Support and Parsing

Repomix supports both programmable (TypeScript/JavaScript) and static declarative (JSON5) configuration files.

### TypeScript and JavaScript Loading via `jiti`

For executable configuration formats (`.ts`, `.mts`, `.cts`, `.js`, `.mjs`, `.cjs`), Repomix lazy-loads `jiti` through the `defaultJitiImport` function [src/config/configLoad.ts:77-83](). This design avoids loading the heavy TypeScript transformation toolchain when parsing standard JSON/JSON5 configurations. Module caching is disabled (`moduleCache: false`) to ensure fresh evaluations on each run [src/config/configLoad.ts:79-81]().

The `loadAndValidateConfig` function safely unwraps ESM namespace wrappers (`{ default: config }`) while preserving CommonJS export structures [src/config/configLoad.ts:160-183]().

Sources: [src/config/configLoad.ts:77-83](), [src/config/configLoad.ts:160-183]()

### JSON and JSON5 Parsing

Static configuration formats are parsed using `JSON5.parse`, allowing inline comments (`//`, `/* */`), unquoted keys, and trailing commas [src/config/configLoad.ts:4]().

Sources: [src/config/configLoad.ts:4]()

---

## Remote Configuration Security and Trust Architecture

When processing remote repositories (`runRemoteAction`), Repomix enforces strict security controls to prevent arbitrary code execution from untrusted configuration files [src/cli/actions/remoteAction.ts:106-121]().

### Trust Verification Workflow

1. **Local Config Exclusion**: Local configuration files discovered inside cloned remote repositories are ignored by default (`skipLocalConfig: true`) [src/cli/actions/remoteAction.ts:107-113]().
2. **Explicit Trust Flag**: When `--remote-trust-config` or `REPOMIX_REMOTE_TRUST_CONFIG=true` is provided, `confirmRemoteConfigTrust` is invoked [src/cli/actions/remoteAction.ts:107-121]().
3. **Container Safeguards**: `assertConfigIsContained` verifies that the configuration file is a regular file and does not escape the repository boundary via symbolic links [src/cli/prompts/remoteConfigTrustPrompt.ts:104-122]().
4. **Content-Pinned Trust Store**: Approved configurations are recorded in a per-user trust store (`$TMPDIR/repomix/trusted-remotes/`) keyed by the SHA-256 hash of the normalized remote URL and the configuration byte content [src/cli/prompts/remoteConfigTrustStore.ts:15-44]().

Title: "Remote Config Security Flow"
```mermaid
flowchart TD
    subgraph SecurityCheck ["Security Check Subsystem"]
        REMOTE["runRemoteAction"] --> TRUST_FLAG{"--remote-trust-config enabled?"}
        TRUST_FLAG -->|No| SKIP["skipLocalConfig = true"]
        TRUST_FLAG -->|Yes| PROMPT["confirmRemoteConfigTrust"]
    end

    subgraph Validation ["Containment Validation"]
        PROMPT --> LSTAT["assertConfigIsContained"]
        LSTAT --> SANITIZE["sanitizeForDisplay"]
    end

    subgraph Persistence ["Trust Store Integration"]
        SANITIZE --> CHOICE{"User Trust Choice"}
        CHOICE -->|Once / Always| STORE["markRemoteConfigTrusted"]
        CHOICE -->|No| CANCEL["Throw OperationCancelledError"]
        STORE --> PROCEED["Proceed with Loading"]
    end
```
Sources: [src/cli/actions/remoteAction.ts:106-121](), [src/cli/prompts/remoteConfigTrustPrompt.ts:104-122](), [src/cli/prompts/remoteConfigTrustStore.ts:15-44]()

---

## Configuration Merging System

Configurations from default definitions, configuration files, and command-line interface arguments are unified into a single configuration structure.

### Priority Architecture

Title: "Configuration Priority System Bridge"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Defaults["Default Configuration"]
        FileConfig["File Configuration"]
        CliConfig["CLI Configuration Options"]
        MergedResult["Merged Final Configuration"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DefConfig["defaultConfig"]
        FileObj["RepomixConfigFile"]
        CliObj["RepomixConfigCli"]
        MergeFn["mergeConfigs"]
        Schema["repomixConfigMergedSchema"]
    end

    Defaults --> DefConfig
    FileConfig --> FileObj
    CliConfig --> CliObj
    DefConfig --> MergeFn
    FileObj --> MergeFn
    CliObj --> MergeFn
    MergeFn --> Schema
```
Sources: [src/config/configSchema.ts:123-149](), [src/cli/actions/defaultAction.ts:68-70]()

### Implementation Mechanics

1. **Hierarchical Precedence**: Overrides are applied sequentially: `defaultConfig` -> `fileConfig` -> `cliConfig`.
2. **CLI Mapping**: Command-line flags are parsed into a `RepomixConfigCli` object before merging [src/cli/actions/defaultAction.ts:64-66]().
3. **Path Auto-Adjustment**: If `output.style` is modified without an explicit output file path, `defaultFilePathMap` supplies the appropriate default extension [src/config/configSchema.ts:13-19]().

Sources: [src/cli/actions/defaultAction.ts:64-70](), [src/config/configSchema.ts:13-19]()

---

## Schema Validation with Valibot

Runtime validation is enforced using `valibot` schemas to ensure type safety across all configuration inputs [src/config/configSchema.ts:1-6]().

| Schema Identifier | Target Purpose | Code Location |
| :---------------- | :------------- | :------------ |
| `repomixConfigFileSchema` | Validates file-based configurations | [src/config/configSchema.ts:1-120]() |
| `repomixConfigMergedSchema` | Validates final merged configuration state | [src/config/configSchema.ts:1-227]() |
| `repomixConfigCliSchema` | Validates CLI-derived configuration options | [src/config/configSchema.ts:1-227]() |

Sources: [src/config/configSchema.ts:1-227]()

---

## Error Handling

Validation failures invoke `rethrowValidationErrorIfSchemaError` to translate Valibot diagnostic issues into descriptive error messages [src/cli/actions/defaultAction.ts:16](), [src/shared/errorHandle.ts:126-159]().

Key error types include:
- `RepomixError`: General exception class for CLI failures [src/shared/errorHandle.ts:5-10]().
- `RepomixConfigValidationError`: Specialized exception thrown upon configuration schema violations [src/shared/errorHandle.ts:12-17]().

Syntax errors encountered during `JSON5.parse` or module loading are caught and wrapped with contextual file path details.

Sources: [src/cli/actions/defaultAction.ts:16](), [src/shared/errorHandle.ts:5-17](), [src/shared/errorHandle.ts:126-159]()

---

# Page: Code Compression with Tree-sitter

# Code Compression with Tree-sitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/treeSitter/languageConfig.ts](src/core/treeSitter/languageConfig.ts)
- [src/core/treeSitter/languageParser.ts](src/core/treeSitter/languageParser.ts)
- [src/core/treeSitter/loadLanguage.ts](src/core/treeSitter/loadLanguage.ts)
- [src/core/treeSitter/parseFile.ts](src/core/treeSitter/parseFile.ts)
- [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts](src/core/treeSitter/parseStrategies/BaseParseStrategy.ts)
- [src/core/treeSitter/parseStrategies/CssParseStrategy.ts](src/core/treeSitter/parseStrategies/CssParseStrategy.ts)
- [src/core/treeSitter/parseStrategies/DefaultParseStrategy.ts](src/core/treeSitter/parseStrategies/DefaultParseStrategy.ts)
- [src/core/treeSitter/parseStrategies/GoParseStrategy.ts](src/core/treeSitter/parseStrategies/GoParseStrategy.ts)
- [src/core/treeSitter/parseStrategies/PythonParseStrategy.ts](src/core/treeSitter/parseStrategies/PythonParseStrategy.ts)
- [src/core/treeSitter/parseStrategies/TypeScriptParseStrategy.ts](src/core/treeSitter/parseStrategies/TypeScriptParseStrategy.ts)
- [src/core/treeSitter/parseStrategies/VueParseStrategy.ts](src/core/treeSitter/parseStrategies/VueParseStrategy.ts)
- [tests/core/treeSitter/loadLanguage.test.ts](tests/core/treeSitter/loadLanguage.test.ts)
- [tests/core/treeSitter/parseFile.comments.test.ts](tests/core/treeSitter/parseFile.comments.test.ts)
- [tests/core/treeSitter/parseFile.cpp.test.ts](tests/core/treeSitter/parseFile.cpp.test.ts)
- [tests/core/treeSitter/parseFile.go.test.ts](tests/core/treeSitter/parseFile.go.test.ts)
- [tests/core/treeSitter/parseFile.java.test.ts](tests/core/treeSitter/parseFile.java.test.ts)
- [tests/core/treeSitter/parseFile.javascript.test.ts](tests/core/treeSitter/parseFile.javascript.test.ts)
- [tests/core/treeSitter/parseFile.php.test.ts](tests/core/treeSitter/parseFile.php.test.ts)
- [tests/core/treeSitter/parseFile.python.test.ts](tests/core/treeSitter/parseFile.python.test.ts)
- [tests/core/treeSitter/parseFile.rust.test.ts](tests/core/treeSitter/parseFile.rust.test.ts)
- [tests/core/treeSitter/parseFile.test.ts](tests/core/treeSitter/parseFile.test.ts)
- [tests/core/treeSitter/parseFile.typescript.test.ts](tests/core/treeSitter/parseFile.typescript.test.ts)

</details>



## Purpose and Scope

This document details the Tree-sitter-based code compression system in Repomix. This feature enables intelligent token reduction (typically ~70%) by extracting structural signatures—such as function headers, class definitions, and interface declarations—while omitting implementation details like function bodies [src/core/treeSitter/parseFile.ts:1-19]().

The system utilizes `web-tree-sitter` (WASM) instead of native bindings to provide cross-platform, syntax-aware parsing without requiring native build tools like Python or C++ compilers [src/core/treeSitter/parseFile.ts:4-10](). This approach ensures compatibility across different Node.js versions and operating systems (e.g., avoiding native compilation issues on Node.js v23) while bundling all language parsers in a single package (`@repomix/tree-sitter-wasms`) [src/core/treeSitter/parseFile.ts:12-18]().

Sources: [src/core/treeSitter/parseFile.ts:1-19]()

## Architecture and Data Flow

The compression logic is orchestrated by the `parseFile` function [src/core/treeSitter/parseFile.ts:44-48](), which is called during the file processing phase. It leverages a singleton instance of the `LanguageParser` class [src/core/treeSitter/parseFile.ts:129-140](). It operates by converting source code into an Abstract Syntax Tree (AST), applying language-specific queries, and processing the resulting "captures" through specialized strategies [src/core/treeSitter/parseFile.ts:54-101]().

### Component Architecture

```mermaid
graph TD
    subgraph "CoreOrchestration"
        parseFile["parseFile"]
        getLanguageParserSingleton["getLanguageParserSingleton"]
    end

    subgraph "LanguageManagement"
        LanguageParser["LanguageParser"]
        languageConfig["languageConfig.ts"]
        loadLanguage["loadLanguage.ts"]
    end

    subgraph "ParsingEngine"
        WTS["web-tree-sitter"]
        WASMS["@repomix/tree-sitter-wasms"]
    end

    subgraph "ExtractionLogic"
        ParseStrategy["ParseStrategy"]
        TypeScriptParseStrategy["TypeScriptParseStrategy"]
        PythonParseStrategy["PythonParseStrategy"]
        GoParseStrategy["GoParseStrategy"]
        VueParseStrategy["VueParseStrategy"]
        DefaultParseStrategy["DefaultParseStrategy"]
    end

    parseFile --> getLanguageParserSingleton
    getLanguageParserSingleton --> LanguageParser
    LanguageParser --> languageConfig
    LanguageParser --> loadLanguage
    loadLanguage --> WASMS
    LanguageParser --> WTS
    parseFile --> ParseStrategy
    ParseStrategy --> TypeScriptParseStrategy
    ParseStrategy --> PythonParseStrategy
    ParseStrategy --> GoParseStrategy
    ParseStrategy --> VueParseStrategy
    ParseStrategy --> DefaultParseStrategy
```

**Diagram: Tree-sitter Component Architecture**

Sources: [src/core/treeSitter/languageParser.ts:17-116](), [src/core/treeSitter/parseFile.ts:44-127](), [src/core/treeSitter/languageConfig.ts:64-161]()

## Key Components

### LanguageParser Class
The `LanguageParser` manages the lifecycle of Tree-sitter parsers and queries. It caches `LanguageResources` (Parser, Query, and Strategy) per language in a `loadedResources` map to optimize performance across multiple files of the same type [src/core/treeSitter/languageParser.ts:17-18]().

- `init()`: Initializes the WASM-based `Parser` [src/core/treeSitter/languageParser.ts:94-106]().
- `guessTheLang(filePath)`: Determines the `SupportedLang` based on file extension [src/core/treeSitter/languageParser.ts:85-92]().
- `prepareLang(name)`: Loads the WASM binary using `loadLanguage(name)`, initializes the `Parser`, sets the language, and creates the specific `ParseStrategy` [src/core/treeSitter/languageParser.ts:25-56]().
- `dispose()`: Frees WASM memory by calling `delete()` on each loaded parser and clearing resources [src/core/treeSitter/languageParser.ts:108-115]().

Sources: [src/core/treeSitter/languageParser.ts:17-116]()

### Parse Strategies
Strategies define how specific AST nodes are converted into compressed text. All strategies implement the `ParseStrategy` interface and extend `BaseParseStrategy` [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts:12-36]().

- **Stateless Design**: Strategy instances are shared across all files of the same language. They must remain stateless, relying only on the `ParseContext` [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts:32-35]().
- **Capture Processing**: The `parseCapture` method receives a Tree-sitter capture and decides whether to return a signature, a comment, or null [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts:40-45]().
- **Common Helpers**: `BaseParseStrategy` provides utilities like `checkAndAddToProcessed` to avoid duplicate signatures and `extractLines` for safe range extraction [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts:75-107]().

Sources: [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts:12-124]()

## Implementation Detail: The Parsing Pipeline

When `parseFile` is invoked, it follows a multi-stage pipeline to transform raw code into a compressed structural representation [src/core/treeSitter/parseFile.ts:44-109]().

```mermaid
flowchart TD
    Start["parseFile"] --> Lang["guessTheLang"]
    Lang --> AST["parser.parse"]
    AST --> Query["query.captures"]
    
    subgraph "SignatureExtraction"
        Sort["SortCaptures"]
        Loop["ForLoop"]
        Strat["parseCapture"]
        Chunk["CapturedChunks"]
    end
    
    Query --> Sort
    Sort --> Loop
    Loop --> Strat
    Strat --> Chunk
    
    Chunk --> Filter["filterDuplicatedChunks"]
    Filter --> Merge["mergeAdjacentChunks"]
    Merge --> Join["JoinChunks"]
    Join --> End["ReturnCompressedString"]
```

**Diagram: parseFile Execution Pipeline**

Sources: [src/core/treeSitter/parseFile.ts:36-109](), [src/core/treeSitter/parseFile.ts:157-178]()

### Chunk Management
- **Duplicate Filtering**: `filterDuplicatedChunks` groups chunks by their start row and keeps the one with the most content (longest length) to ensure the most descriptive signature is preserved [src/core/treeSitter/parseFile.ts:157-178]().
- **Adjacency Merging**: `mergeAdjacentChunks` combines signatures that appear on consecutive lines into a single chunk to produce a cleaner, continuous block of code [src/core/treeSitter/parseFile.ts:104-104]().
- **Separation**: Distinct code blocks are separated by the `CHUNK_SEPARATOR` (`⋮----`) to indicate omitted code to the AI [src/core/treeSitter/parseFile.ts:36-36]().

Sources: [src/core/treeSitter/parseFile.ts:36-109](), [src/core/treeSitter/parseFile.ts:157-178]()

## Natural Language to Code Entity Mapping

### Strategy-Level Entity Association

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ClassDefinition["ClassDefinition"]
        FunctionSignature["FunctionSignature"]
        InterfaceDeclaration["InterfaceDeclaration"]
        MethodDefinition["MethodDefinition"]
        PropertyDeclaration["PropertyDeclaration"]
    end

    subgraph "CodeEntitySpace"
        TypeScriptParseStrategy["TypeScriptParseStrategy"]
        PythonParseStrategy["PythonParseStrategy"]
        GoParseStrategy["GoParseStrategy"]
        VueParseStrategy["VueParseStrategy"]
        DefaultParseStrategy["DefaultParseStrategy"]
    end

    ClassDefinition --- TypeScriptParseStrategy
    FunctionSignature --- GoParseStrategy
    InterfaceDeclaration --- DefaultParseStrategy
    MethodDefinition --- PythonParseStrategy
    PropertyDeclaration --- VueParseStrategy
```

**Diagram: Strategy-Level Code Entity Mapping**

Sources: [src/core/treeSitter/languageConfig.ts:64-161](), [src/core/treeSitter/parseStrategies/BaseParseStrategy.ts:58-67](), [src/core/treeSitter/parseStrategies/GoParseStrategy.ts:5-17]()

### Configuration and Resource Loading Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LanguageName["LanguageNameConfig"]
        WasmModule["WasmBinaryLoading"]
        QueryString["SExpressionQuery"]
    end

    subgraph "CodeEntitySpace"
        LANGUAGE_CONFIGS["LANGUAGE_CONFIGS"]
        LanguageParser["LanguageParser"]
        loadLanguage["loadLanguage"]
    end

    LanguageName --- LANGUAGE_CONFIGS
    WasmModule --- loadLanguage
    QueryString --- LanguageParser
```

**Diagram: Configuration and Resource Loading Mapping**

Sources: [src/core/treeSitter/languageConfig.ts:64-161](), [src/core/treeSitter/languageParser.ts:17-116](), [src/core/treeSitter/loadLanguage.ts:30-42]()

## Supported Languages and Queries

Repomix uses S-expression based Tree-sitter queries to identify structural elements.

| Language | Config Name | Strategy | Key Patterns |
| :--- | :--- | :--- | :--- |
| **TypeScript/JS** | `javascript`, `typescript` | `TypeScriptParseStrategy` | `interface_declaration`, `class_declaration`, `method_definition` [src/core/treeSitter/languageConfig.ts:64-76]() |
| **Python** | `python` | `PythonParseStrategy` | `class_definition`, `function_definition`, `docstring` [src/core/treeSitter/languageConfig.ts:78-82]() |
| **Go** | `go` | `GoParseStrategy` | `method_declaration`, `struct_type`, `interface_type` [src/core/treeSitter/languageConfig.ts:84-88](), [src/core/treeSitter/parseStrategies/GoParseStrategy.ts:5-17]() |
| **Vue** | `vue` | `VueParseStrategy` | Script blocks, template structures [src/core/treeSitter/languageConfig.ts:150-154]() |
| **CSS** | `css` | `CssParseStrategy` | `comment`, `rule_set` (selectors) [src/core/treeSitter/languageConfig.ts:138-142]() |
| **C#** | `c_sharp` | `DefaultParseStrategy` | Classes, Interfaces, Generics [src/core/treeSitter/languageConfig.ts:102-106]() |

Sources: [src/core/treeSitter/languageConfig.ts:64-161]()

## Error Handling and Robustness

Compression is designed to be "best-effort." If a file cannot be parsed or compressed, the system falls back to the original content to ensure the overall pack process completes [src/core/treeSitter/parseFile.ts:38-43]().

- **WASM Aborts**: Pathological files that trigger WASM runtime aborts (e.g., "table index out of bounds") are caught, and the file is used uncompressed [src/core/treeSitter/parseFile.ts:110-123]().
- **Tree Cleanup**: The system explicitly calls `tree.delete()` in a `finally` block to prevent WASM memory leaks [src/core/treeSitter/parseFile.ts:124-126]().
- **Init Retry**: If `LanguageParser.init()` fails, the singleton remains `null`, allowing the next file processing attempt to retry initialization [src/core/treeSitter/parseFile.ts:129-140]().

Sources: [src/core/treeSitter/parseFile.ts:38-140]()

## Technical Constraints and Fallbacks

1. **WASM vs Native**: `web-tree-sitter` is preferred for its cross-platform compatibility and zero-build installation [src/core/treeSitter/parseFile.ts:4-13]().
2. **Language Detection**: If `guessTheLang` returns `undefined` (unsupported extension), the system falls back to uncompressed content quietly [src/core/treeSitter/parseFile.ts:56-60]().
3. **Memory Management**: The `cleanupLanguageParser` function deletes all loaded parsers when worker threads are destroyed [src/core/treeSitter/parseFile.ts:144-155]().
4. **WASM Loading**: Parsers are loaded from the `@repomix/tree-sitter-wasms` package. The path is resolved via `require.resolve` or a custom `REPOMIX_WASM_DIR` environment variable [src/core/treeSitter/loadLanguage.ts:43-54]().

Sources: [src/core/treeSitter/parseFile.ts:1-155](), [src/core/treeSitter/languageParser.ts:108-115](), [src/core/treeSitter/loadLanguage.ts:43-54]()

---

# Page: Token Counting and Metrics

# Token Counting and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.npmrc](.npmrc)
- [.tool-versions](.tool-versions)
- [src/cli/reporters/tokenCountTreeReporter.ts](src/cli/reporters/tokenCountTreeReporter.ts)
- [src/core/metrics/TokenCounter.ts](src/core/metrics/TokenCounter.ts)
- [src/core/metrics/calculateFileMetrics.ts](src/core/metrics/calculateFileMetrics.ts)
- [src/core/metrics/tokenCountCache.ts](src/core/metrics/tokenCountCache.ts)
- [src/core/metrics/tokenCounterFactory.ts](src/core/metrics/tokenCounterFactory.ts)
- [src/core/metrics/tokenEncodings.ts](src/core/metrics/tokenEncodings.ts)
- [src/core/tokenCount/buildTokenCountStructure.ts](src/core/tokenCount/buildTokenCountStructure.ts)
- [src/shared/tmpDir.ts](src/shared/tmpDir.ts)
- [tests/cli/actions/defaultAction.tokenCountTree.test.ts](tests/cli/actions/defaultAction.tokenCountTree.test.ts)
- [tests/cli/reporters/tokenCountTreeReporter.test.ts](tests/cli/reporters/tokenCountTreeReporter.test.ts)
- [tests/core/metrics/TokenCounter.test.ts](tests/core/metrics/TokenCounter.test.ts)
- [tests/core/metrics/calculateFileMetrics.test.ts](tests/core/metrics/calculateFileMetrics.test.ts)
- [tests/core/metrics/tokenCountCache.test.ts](tests/core/metrics/tokenCountCache.test.ts)
- [tests/core/tokenCount/buildTokenCountStructure.test.ts](tests/core/tokenCount/buildTokenCountStructure.test.ts)
- [tests/shared/tmpDir.test.ts](tests/shared/tmpDir.test.ts)
- [tests/testing/vitestSetup.ts](tests/testing/vitestSetup.ts)
- [vitest.config.ts](vitest.config.ts)
- [website/client/Dockerfile](website/client/Dockerfile)
- [website/compose.bundle.yml](website/compose.bundle.yml)
- [website/compose.yml](website/compose.yml)
- [website/server/Dockerfile](website/server/Dockerfile)
- [website/server/scripts/bundle.mjs](website/server/scripts/bundle.mjs)
- [website/server/warmup.mjs](website/server/warmup.mjs)

</details>



The token counting and metrics system calculates character counts, token counts, and git-related metrics for packed repositories. This provides users with insights into AI model context window usage and resource consumption.

For overall packager orchestration, see [3.1 Core Packager System](). For worker pool infrastructure, see [3.3 Worker-Based Processing Pipeline]().

## Overview

The metrics system provides:

-   **Token counting** via the `gpt-tokenizer` library for accurate LLM context window estimation [src/core/metrics/TokenCounter.ts:35-37]().
-   **Character counting** for all processed files [src/core/metrics/calculateFileMetrics.ts:1-40]().
-   **Selective optimization** to calculate token counts only for top files by default to reduce overhead.
-   **Git metrics** for diffs and commit logs when enabled in the configuration.
-   **Persistent Caching** of token counts using content-addressed hashing to speed up repeated runs [src/core/metrics/tokenCountCache.ts:9-39]().
-   **Warm-up Heuristics**: Eagerly initializes workers based on whether a repository has been seen before to hide BPE (Byte Pair Encoding) initialization latency [src/core/metrics/tokenCountCache.ts:151-158]().

Sources: [src/core/metrics/TokenCounter.ts:35-37](), [src/core/metrics/tokenCountCache.ts:9-39](), [src/core/metrics/calculateFileMetrics.ts:1-40]()

## Core Architecture and Calculation Pipeline

The metrics calculation system orchestrates character and token counting across multiple files utilizing worker threads.

Title: "MetricsCalculationPipeline"
```mermaid
graph TD
    pack["pack()"] --> calcMetrics["calculateMetrics()"]
    calcMetrics --> createRunner["createMetricsTaskRunner()"]
    createRunner --> taskRunner["TaskRunner"]
    calcMetrics --> calcFile["calculateFileMetrics()"]
    calcFile --> aggregate["Aggregate CalculateMetricsResult"]
    aggregate --> cleanup["taskRunner.cleanup()"]
    cleanup --> pack
```
Sources: [src/core/metrics/tokenCountCache.ts:91-158](), [src/core/metrics/TokenCounter.ts:47-95]()

Execution steps:

1.  **Background Cache Loading**: `pack` loads token count caches concurrently with file collection.
2.  **Worker pool initialization**: `createMetricsTaskRunner` initializes the pool, checking for a "seen marker" via `tokenCountCacheSeenMarkerExistsSync` to optimize start behavior [src/core/metrics/tokenCountCache.ts:151-158]().
3.  **Parallel execution**: File metrics and token counts run in parallel across worker threads.
4.  **Results aggregation**: Combines data into summary metrics.
5.  **Cleanup**: Destroys the worker pool and saves the token cache to disk [src/core/metrics/tokenCountCache.ts:160-188]().

Sources: [src/core/metrics/tokenCountCache.ts:91-188]()

## Persistent Token Cache

Repomix implements a content-addressed disk cache for token counts to optimize consecutive runs [src/core/metrics/tokenCountCache.ts:1-39]().

-   **Key Generation**: Keys are built using the format `${encoding}:${byteLength}:${md5_16}` [src/core/metrics/tokenCountCache.ts:37-38]().
-   **Persistence**: The cache is saved to the temporary directory path provided by `getCacheFilePath()` [src/core/metrics/tokenCountCache.ts:68-72]().
-   **Capacity**: Bounded to a maximum of 100,000 entries (`MAX_CACHE_ENTRIES`) with FIFO eviction [src/core/metrics/tokenCountCache.ts:21]().
-   **Seen Markers**: A per-repo "seen" marker (MD5 of absolute root paths via `getRepoSeenMarkerPath`) predicts if a run will hit the cache, skipping expensive worker pre-warming when absent [src/core/metrics/tokenCountCache.ts:110-158]().

Sources: [src/core/metrics/tokenCountCache.ts:1-188]()

## Gpt-tokenizer Integration and TokenCounter

Token counting relies on the `gpt-tokenizer` library abstracted through the `TokenCounter` class [src/core/metrics/TokenCounter.ts:47]().

Title: "TokenizationSystemArchitecture"
```mermaid
graph TB
    subgraph Main_Process
        tokenCounter["TokenCounter"]
    end

    subgraph Dependency_Resolution
        loadEncoding["loadEncoding()"]
        resolveEncoding["resolveEncodingAsync()"]
    end

    subgraph Tokenization_Engine
        gptEncoding["GptEncoding.getEncodingApi()"]
        tokenizer["gpt-tokenizer"]
    end

    tokenCounter --> loadEncoding
    loadEncoding --> resolveEncoding
    resolveEncoding --> gptEncoding
    gptEncoding --> tokenizer
```
Sources: [src/core/metrics/TokenCounter.ts:23-45]()

### TokenCounter Implementation
The `TokenCounter` class uses `resolveEncodingAsync` to lazily load BPE rank data [src/core/metrics/TokenCounter.ts:35-36](). It applies `PLAIN_TEXT_OPTIONS` to ensure special tokens like `<|endoftext|>` are tokenized as ordinary text [src/core/metrics/TokenCounter.ts:18, 74]().

### Supported Encodings
The system supports standard OpenAI encodings configured via `tokenCount.encoding` [src/core/metrics/tokenEncodings.ts:1-4](), defaulting to modern encodings like `o200k_base`.

Sources: [src/core/metrics/TokenCounter.ts:35-74](), [src/core/metrics/tokenEncodings.ts:1-4]()

## Metrics Reporting and Token Count Tree

After calculation, metrics are reported to the user via specialized reporters such as the token count tree reporter [src/cli/reporters/tokenCountTreeReporter.ts:11-39]().

### Token Count Tree
If `output.tokenCountTree` is enabled, `reportTokenCountTree` displays a hierarchical view of the repository with token counts per file and directory [src/cli/reporters/tokenCountTreeReporter.ts:11-39]().

-   **Structure Generation**: Builds a `TokenCountTreeNode` hierarchy using `buildTokenCountTree` [src/core/tokenCount/buildTokenCountStructure.ts:20-55]().
-   **Roll-up Aggregation**: `calculateTokenSums` recursively aggregates token counts from files and subdirectories [src/core/tokenCount/buildTokenCountStructure.ts:57-68]().
-   **Threshold Filtering**: Filters entries based on user-defined minimum token count thresholds [src/cli/reporters/tokenCountTreeReporter.ts:16-17]().

Title: "TokenCountTreeGeneration"
```mermaid
graph LR
    subgraph Data_Input
        filesWithTokens["FileWithTokens[]"]
    end

    subgraph Core_Logic
        buildTree["buildTokenCountTree()"]
        calcSums["calculateTokenSums()"]
        reportTree["reportTokenCountTree()"]
    end

    subgraph Data_Structures
        node["TokenCountTreeNode"]
    end

    filesWithTokens --> buildTree
    buildTree --> node
    node --> calcSums
    calcSums --> node
    node --> reportTree
```
Sources: [src/cli/reporters/tokenCountTreeReporter.ts:11-39](), [src/core/tokenCount/buildTokenCountStructure.ts:20-68]()

---

# Page: Agent Skills System

# Agent Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/cliReport.ts](src/cli/cliReport.ts)
- [src/cli/prompts/skillPrompts.ts](src/cli/prompts/skillPrompts.ts)
- [src/core/output/outputStyleUtils.ts](src/core/output/outputStyleUtils.ts)
- [src/core/skill/packSkill.ts](src/core/skill/packSkill.ts)
- [src/core/skill/skillSectionGenerators.ts](src/core/skill/skillSectionGenerators.ts)
- [src/core/skill/skillStyle.ts](src/core/skill/skillStyle.ts)
- [src/core/skill/skillTechStack.ts](src/core/skill/skillTechStack.ts)
- [src/core/skill/skillUtils.ts](src/core/skill/skillUtils.ts)
- [src/core/skill/writeSkillOutput.ts](src/core/skill/writeSkillOutput.ts)
- [src/mcp/tools/generateSkillTool.ts](src/mcp/tools/generateSkillTool.ts)
- [tests/cli/cliReport.test.ts](tests/cli/cliReport.test.ts)
- [tests/cli/prompts/skillPrompts.test.ts](tests/cli/prompts/skillPrompts.test.ts)
- [tests/core/skill/packSkill.test.ts](tests/core/skill/packSkill.test.ts)
- [tests/core/skill/skillSectionGenerators.test.ts](tests/core/skill/skillSectionGenerators.test.ts)
- [tests/core/skill/skillStyle.test.ts](tests/core/skill/skillStyle.test.ts)
- [tests/core/skill/skillTechStack.test.ts](tests/core/skill/skillTechStack.test.ts)
- [tests/core/skill/skillUtils.test.ts](tests/core/skill/skillUtils.test.ts)
- [tests/core/skill/writeSkillOutput.test.ts](tests/core/skill/writeSkillOutput.test.ts)
- [tests/mcp/tools/generateSkillTool.test.ts](tests/mcp/tools/generateSkillTool.test.ts)

</details>



The Agent Skills System in Repomix is a specialized generation pipeline designed to create **Claude Agent Skills**. These skills are structured directory packages that allow AI agents (like Claude) to navigate, search, and understand a codebase through a "progressive disclosure" pattern. Instead of providing one massive file, the system breaks the codebase into logical reference components.

## Overview and Purpose

The primary goal of the Agent Skills System is to transform a raw codebase into a format optimized for the Claude Agent Skills specification. This involves:
1.  **Tech Stack Detection**: Automatically identifying languages, frameworks, and dependencies via `detectTechStack()` [src/core/skill/skillTechStack.ts:16]().
2.  **Section Generation**: Creating distinct Markdown files for summary, structure, and file contents via `generateSummarySection()`, `generateStructureSection()`, and `generateFilesSection()` [src/core/skill/skillSectionGenerators.ts:13-94]().
3.  **Template Rendering**: Using Handlebars to generate a standardized `SKILL.md` entry point via `generateSkillMd()` [src/core/skill/skillStyle.ts:109-113]().
4.  **Filesystem Orchestration**: Writing the structured output to specific local or global directories via `writeSkillOutput()` [src/core/skill/writeSkillOutput.ts:7-16]().

Sources: [src/mcp/tools/generateSkillTool.ts:51-67](), [src/core/skill/packSkill.ts:28-33](), [src/core/skill/skillTechStack.ts:16](), [src/core/skill/skillSectionGenerators.ts:13-94](), [src/core/skill/skillStyle.ts:109-113](), [src/core/skill/writeSkillOutput.ts:7-16]()

---

## Data Flow: Codebase to Skill

The generation process follows a linear pipeline that bridges the gap between raw file data and a structured AI skill.

### High-Architecture: Bridging Spaces
The following diagram illustrates how the system components interact to produce a skill package, bridging natural language spaces with internal code entities.

**Agent Skill Generation Pipeline**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        SKILL["SKILL.md"]
        SUM["summary.md"]
        STR["project-structure.md"]
        FILES["files.md"]
        TECH["tech-stacks.md"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PF["ProcessedFile[]"]
        RC["RenderContext"]
        TSD["detectTechStack()"]
        SGS["generateSummarySection()"]
        SGS_STR["generateStructureSection()"]
        SGS_FILES["generateFilesSection()"]
        SGS_TECH["generateTechStackMd()"]
        GSK["generateSkillMd()"]
    end

    PF --> TSD
    TSD --> TECH
    PF --> RC
    RC --> SGS
    RC --> SGS_STR
    RC --> SGS_FILES
    TSD --> SGS_TECH

    SGS --> SUM
    SGS_STR --> STR
    SGS_FILES --> FILES
    SGS_TECH --> TECH

    SUM & STR & FILES & TECH --> GSK
    GSK --> SKILL

    SKILL & SUM & STR & FILES & TECH --> WSO["writeSkillOutput()"]
    WSO --> FS["Filesystem"]
```
Sources: [src/core/skill/packSkill.ts:125-130](), [src/core/skill/writeSkillOutput.ts:7-16](), [src/core/skill/skillSectionGenerators.ts:13-94](), [src/core/skill/skillStyle.ts:109-113]()

---

## Tech Stack Detection

The `detectTechStack` function analyzes the `ProcessedFile` array to identify the project's technological profile. It scans for specific manifest files and applies specialized parsers [src/core/skill/skillTechStack.ts:26-38]().

### Supported Manifests and Parsers
The system uses a mapping of filenames to parser functions defined in `DEPENDENCY_FILES` [src/core/skill/skillTechStack.ts:26-38]().

| File | Language/Platform | Parser Function |
| :--- | :--- | :--- |
| `package.json` | Node.js | `parsePackageJson` [src/core/skill/skillTechStack.ts:40-94]() |
| `requirements.txt` | Python | `parseRequirementsTxt` [src/core/skill/skillTechStack.ts:96-121]() |
| `pyproject.toml` | Python | `parsePyprojectToml` [src/core/skill/skillTechStack.ts:123-149]() |
| `Pipfile` | Python | `parsePipfile` [src/core/skill/skillTechStack.ts:151-167]() |
| `go.mod` | Go | `parseGoMod` [src/core/skill/skillTechStack.ts:169-192]() |
| `Cargo.toml` | Rust | `parseCargoToml` [src/core/skill/skillTechStack.ts:194-220]() |
| `composer.json` | PHP | `parseComposerJson` [src/core/skill/skillTechStack.ts:222-254]() |
| `Gemfile` | Ruby | `parseGemfile` [src/core/skill/skillTechStack.ts:256-279]() |
| `pom.xml` | Java | `parsePomXml` [src/core/skill/skillTechStack.ts:281-313]() |
| `build.gradle` | Java/Kotlin | `parseBuildGradle` [src/core/skill/skillTechStack.ts:315-347]() |
| `build.gradle.kts` | Kotlin | `parseBuildGradle` [src/core/skill/skillTechStack.ts:315-347]() |

Sources: [src/core/skill/skillTechStack.ts:26-38](), [src/core/skill/skillTechStack.ts:40-94](), [src/core/skill/skillTechStack.ts:96-121](), [src/core/skill/skillTechStack.ts:123-149](), [src/core/skill/skillTechStack.ts:151-167](), [src/core/skill/skillTechStack.ts:169-192](), [src/core/skill/skillTechStack.ts:194-220](), [src/core/skill/skillTechStack.ts:222-254](), [src/core/skill/skillTechStack.ts:256-279](), [src/core/skill/skillTechStack.ts:281-313](), [src/core/skill/skillTechStack.ts:315-347]()

### Implementation Details
*   **Recursive Detection**: The system detects tech stacks in subdirectories (e.g., monorepos) and groups them by package directory [tests/core/skill/skillTechStack.test.ts:110-153]().
*   **Framework Logic**: Parsers look for specific strings in dependency lists (e.g., `react`, `express`, `django`, `gin-gonic/gin`) to populate the `frameworks` array [src/core/skill/skillTechStack.ts:53-62](), [src/core/skill/skillTechStack.ts:112-116](), [src/core/skill/skillTechStack.ts:184-187]().
*   **Package Managers**: It identifies tools like `pnpm`, `yarn`, `npm`, or `bun` from the `packageManager` field in `package.json` [src/core/skill/skillTechStack.ts:76-83]().
*   **Sorting**: Root entries are sorted first (using `.` path), followed by subdirectories alphabetically [tests/core/skill/skillTechStack.test.ts:188-195]().

Sources: [src/core/skill/skillTechStack.ts:26-38](), [src/core/skill/skillTechStack.ts:40-94](), [src/core/skill/skillTechStack.ts:112-116](), [tests/core/skill/skillTechStack.test.ts:110-153](), [tests/core/skill/skillTechStack.test.ts:188-195]()

---

## Generation Pipeline Implementation

The core logic resides in `packSkill.ts`, which orchestrates the generation in two main steps.

### 1. Reference Generation (`generateSkillReferences`)
This function prepares the individual Markdown components that will reside in the `references/` directory [src/core/skill/packSkill.ts:70-143]().
*   **Normalization**: Validates the skill name using `validateSkillName` to ensure kebab-case, length limits (64 chars), and safety against path traversal [src/core/skill/skillUtils.ts:26-44]().
*   **Context Building**: Uses `buildOutputGeneratorContext` to create a `RenderContext` specifically for Markdown style [src/core/skill/packSkill.ts:106-114]().
*   **Sectioning**: Calls specific generators for each reference file:
    *   `generateSummarySection`: Purpose and usage guidelines [src/core/skill/skillSectionGenerators.ts:13-48]().
    *   `generateStructureSection`: Directory tree with line counts using `generateTreeStringWithLineCounts` [src/core/skill/skillSectionGenerators.ts:54-71]().
    *   `generateFilesSection`: All file contents with syntax highlighting [src/core/skill/skillSectionGenerators.ts:77-94]().
    *   `generateTechStackMd`: Generates the tech stack markdown if `detectTechStack` finds any relevant files [src/core/skill/packSkill.ts:121-122]().

Sources: [src/core/skill/packSkill.ts:70-143](), [src/core/skill/skillUtils.ts:26-44](), [src/core/skill/skillSectionGenerators.ts:13-94]()

### 2. Output Orchestration (`packSkill`)
The `packSkill` function is the entry point called by the main packager. It handles the final assembly and token counting [src/core/skill/packSkill.ts:190-218]().

### Execution Flow: Natural Language to Code Entity Space
The following sequence diagram maps runtime execution from package orchestration down to filesystem persistence, linking natural language outputs to code functions.

**Skill Assembly Execution Flow**
```mermaid
sequenceDiagram
    participant P as "packager.ts"
    participant PS as "packSkill()"
    participant GSR as "generateSkillReferences()"
    participant GSM as "generateSkillMdFromReferences()"
    participant WSO as "writeSkillOutput()"

    P->>PS: "packSkill(params)"
    PS->>GSR: "generateSkillReferences()"
    GSR->>GSR: "validateSkillName()"
    GSR->>GSR: "detectTechStack()"
    GSR->>GSR: "generateSummarySection()"
    GSR-->>PS: "SkillReferencesResult"

    PS->>PS: "calculateMetrics()"
    PS->>GSM: "generateSkillMdFromReferences()"
    GSM-->>PS: "SkillOutputResult"

    PS->>WSO: "writeSkillOutput()"
    WSO->>WSO: "fs.mkdir()/fs.writeFile()"
    WSO-->>PS: "void"

    PS-->>P: "PackResult"
```
Sources: [src/core/skill/packSkill.ts:70-143](), [src/core/skill/packSkill.ts:190-218](), [src/core/skill/writeSkillOutput.ts:7-16]()

---

## Templates and Styles

The system uses **Handlebars** for all Markdown generation.

### SKILL.md Template
The `getSkillTemplate` function returns the primary entry point template [src/core/skill/skillStyle.ts:19-104](). It follows Claude's "How to Use" and "Common Use Cases" best practices, including sections for understanding features, debugging errors, and finding usages [src/core/skill/skillStyle.ts:77-90](). The template dynamically includes the `tech-stacks.md` reference if a tech stack was detected [src/core/skill/skillStyle.ts:44-46](), [src/core/skill/skillStyle.ts:96-98]().

Sources: [src/core/skill/skillStyle.ts:19-104](), [src/core/skill/skillStyle.ts:44-46](), [src/core/skill/skillStyle.ts:77-90](), [src/core/skill/skillStyle.ts:96-98]()

### Handlebars Helpers
The `registerHandlebarsHelpers` function ensures that custom helpers are available for templates [src/core/output/outputStyleUtils.ts:239-249](). Notably, `getFileExtension` is registered to provide appropriate syntax highlighting language hints for code blocks based on file paths [src/core/output/outputStyleUtils.ts:244-246](). This helper uses `getLanguageFromFilePath` which maps common file extensions to syntax highlighting language names [src/core/output/outputStyleUtils.ts:221-229]().

Sources: [src/core/output/outputStyleUtils.ts:221-249]()

### Filesystem Interface (`writeSkillOutput`)
The `writeSkillOutput` function ensures the generated strings are persisted correctly to the disk [src/core/skill/writeSkillOutput.ts:7-16](). It enforces a specific directory hierarchy:
*   `<skillDir>/SKILL.md`
*   `<skillDir>/references/summary.md`
*   `<skillDir>/references/project-structure.md`
*   `<skillDir>/references/files.md`
*   `<skillDir>/references/tech-stacks.md` (optional)

**Error Handling**: It specifically catches `EPERM` and `EACCES` errors to provide user-friendly permission warnings [src/core/skill/writeSkillOutput.ts:46-57]().

Sources: [src/core/skill/writeSkillOutput.ts:7-16]()

---

## CLI and MCP Integration

The system is accessible via two main interfaces:

1.  **CLI Interface**: Handled via `skillPrompts.ts`, which allows users to choose between "Personal Skills" (`~/.claude/skills`) or "Project Skills" (`.claude/skills`) [src/cli/prompts/skillPrompts.ts:23-28](). It includes `promptSkillLocation` for interactive selection and `prepareSkillDir` for handling directory existence/overwrite logic [src/cli/prompts/skillPrompts.ts:47-139](). The `resolveAndPrepareSkillDir` function is used for non-interactive mode to resolve the output path and prepare the directory [src/cli/prompts/skillPrompts.ts:145-149]().
2.  **MCP Tool**: The `registerGenerateSkillTool` function provides a non-interactive way for AI agents to trigger this entire pipeline [src/mcp/tools/generateSkillTool.ts:48-76](). It validates absolute paths and ensures the `skillDir` is normalized before execution [src/mcp/tools/generateSkillTool.ts:77-108](). The tool handler executes the generation logic via `runCli()` and returns success or error metrics [src/mcp/tools/generateSkillTool.ts:120-145]().

Sources: [src/cli/prompts/skillPrompts.ts:23-149](), [src/mcp/tools/generateSkillTool.ts:48-151]()

---

# Page: Sandbox Mode and Trust Model

# Sandbox Mode and Trust Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/base.instructions.md](.github/instructions/base.instructions.md)
- [.gitignore](.gitignore)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [src/cli/prompts/remoteConfigTrustPrompt.ts](src/cli/prompts/remoteConfigTrustPrompt.ts)
- [src/cli/prompts/remoteConfigTrustStore.ts](src/cli/prompts/remoteConfigTrustStore.ts)
- [src/core/file/fileProcessorRun.ts](src/core/file/fileProcessorRun.ts)
- [src/core/file/fileSearch.ts](src/core/file/fileSearch.ts)
- [src/shared/stderrWrite.ts](src/shared/stderrWrite.ts)
- [tests/cli/prompts/remoteConfigTrustPrompt.test.ts](tests/cli/prompts/remoteConfigTrustPrompt.test.ts)
- [tests/cli/prompts/remoteConfigTrustStore.test.ts](tests/cli/prompts/remoteConfigTrustStore.test.ts)
- [tests/core/file/fileProcessorRun.test.ts](tests/core/file/fileProcessorRun.test.ts)
- [tests/core/file/fileSearch.test.ts](tests/core/file/fileSearch.test.ts)
- [tests/core/file/fileSearchConfineSymlink.test.ts](tests/core/file/fileSearchConfineSymlink.test.ts)
- [tests/mcp/tools/sandbox.contract.test.ts](tests/mcp/tools/sandbox.contract.test.ts)

</details>



This page documents Repomix's security mechanisms, focusing on the `--sandbox` confinement model, the remote configuration trust prompt and trust store, file processors gating, and terminal display sanitization. These features protect users from malicious codebases or configurations, especially when processing remote repositories or running within agent environments.

## Purpose and Scope

When Repomix packages codebases or integrates with AI assistants via Model Context Protocol (MCP) or remote repository URLs (`--remote`), it may ingest untrusted code and configuration files. This subsystem provides defense-in-depth through:
1. Lexical and post-processing path confinement (`--sandbox` / `confineToBaseDir`) [src/core/file/fileSearch.ts:128-133]().
2. Interactive consent gating and cryptographic pinning for remote configurations (`confirmRemoteConfigTrust`) [src/cli/prompts/remoteConfigTrustPrompt.ts:135-137]().
3. Secure ownership verification and restricted POSIX permissions for the remote trust store (`isStoreDirSafe`) [src/cli/prompts/remoteConfigTrustStore.ts:71-73]().
4. Strict opt-in gating for external process execution (`enableFileProcessors`) [src/core/file/fileProcessorRun.ts:9-11]().
5. Terminal display sanitization (`sanitizeForDisplay`) to mitigate ANSI injection and BiDi spoofing attacks [src/cli/prompts/remoteConfigTrustPrompt.ts:53-59]().

Sources:
* [src/core/file/fileSearch.ts:128-133]()
* [src/cli/prompts/remoteConfigTrustPrompt.ts:53-59]()
* [src/cli/prompts/remoteConfigTrustPrompt.ts:135-137]()
* [src/cli/prompts/remoteConfigTrustStore.ts:71-73]()
* [src/core/file/fileProcessorRun.ts:9-11]()

## Sandbox Confinement (`--sandbox`)

The `--sandbox` flag restricts file system access and disables execution features. This mode secures environments where the processed codebase is untrusted, such as AI agent integrations (e.g., Model Context Protocol).

### `confineToBaseDir` and `canonicalizeSandboxRoot`

When `--sandbox` is active, Repomix restricts file discovery to the target base directory:

1.  **`confineToBaseDir`**: Passed to `searchFiles()` [src/core/file/fileSearch.ts:128-133](), this boolean flag requires all resolved paths to reside strictly within `rootDir`. Paths attempting traversal outside the base directory are filtered out.
    *   **Implementation**: After `globby` resolves entries, `searchFiles()` verifies that each file path resolves inside the canonicalized `rootDir`.
    *   **Example**: If `rootDir` is `/repo` and a glob resolves to `/etc/passwd` or `../sibling/secret.txt`, it is excluded [tests/core/file/fileSearch.test.ts:167-175]().

2.  **`canonicalizeSandboxRoot`**: Resolves `rootDir` via `fs.realpath` before path checks, preventing attackers from using symlinked root directories to escape sandbox boundaries [src/core/file/fileSearch.ts:128-133]() [tests/core/file/fileSearchConfineSymlink.test.ts:1-56]().

### Disabling Features in Sandbox Mode

Sandbox mode explicitly deactivates features posing remote code execution risks:
*   **File Processors**: `input.processors` execution is disabled [src/core/file/fileProcessorRun.ts:9-11](). `applyFileProcessors()` checks `config.enableFileProcessors`, returning files unprocessed if disabled or omitted [tests/core/file/fileProcessorRun.test.ts:32-62]().
*   **Executable Configuration Files**: JavaScript/TypeScript configs (`.js`, `.ts`) are blocked. `loadFileConfig()` uses `skipGlobalConfig` under sandbox restrictions to prevent loading executable global files [src/config/configLoad.ts:85-92]() [src/config/configLoad.ts:120-125]().

```mermaid
graph TD
    runCli["runCli()"] --> loadFileConfig["loadFileConfig()"]
    loadFileConfig --> checkExec["IsConfigExecutable()"]
    checkExec -- Yes --> rejectConfig["RejectConfig()"]
    checkExec -- No --> searchFiles["searchFiles()"]
    searchFiles --> globbyCall["globby()"]
    globbyCall --> checkDescendant["IsPathDescendantOfCanonicalRoot()"]
    checkDescendant -- No --> filterOut["FilterOutPath()"]
    checkDescendant -- Yes --> includeResult["IncludeInFileSearchResult()"]
    includeResult --> applyProc["applyFileProcessors()"]
    applyProc --> proceedPipeline["ProceedWithPackPipeline()"]
```
**Diagram: Sandbox Confinement Code Execution and Path Filtering Flow**

Sources:
* [src/core/file/fileSearch.ts:128-133]()
* [src/core/file/fileProcessorRun.ts:9-11]()
* [tests/core/file/fileSearch.test.ts:167-175]()
* [tests/core/file/fileSearchConfineSymlink.test.ts:1-56]()
* [tests/core/file/fileProcessorRun.test.ts:32-62]()

## Remote Configuration Trust Prompt and Trust Store

When executing against remote URLs (`--remote <url>`), Repomix prompts users before loading remote configuration files (`repomix.config.*`) to prevent malicious configurations from executing arbitrary instructions.

### Trust Prompt (`confirmRemoteConfigTrust`)

Managed by `confirmRemoteConfigTrust()` [src/cli/prompts/remoteConfigTrustPrompt.ts:135-137](), triggered when remote configurations are evaluated [src/cli/actions/remoteAction.ts:107-120]().

*   **Prompt Gating**: Evaluates `isInteractive()` and `isPromptRenderable()` [src/cli/prompts/remoteConfigTrustPrompt.ts:64-69](), checks if `--force` is set, verifies that an explicit absolute `--config` is absent, and confirms that a remote config hash is untrusted.
*   **Containment Check**: `assertConfigIsContained()` verifies that the config file is a regular file and does not use symlinks pointing outside the repository checkout [src/cli/prompts/remoteConfigTrustPrompt.ts:104-122]() [tests/cli/prompts/remoteConfigTrustPrompt.test.ts:115-123]().
*   **Actions**: Offers choices: **Trust Once**, **Trust Always**, or **Do Not Trust** (throwing `OperationCancelledError`) [tests/cli/actions/remoteAction.test.ts:118-129]().

### Trust Store (`remoteConfigTrustStore.ts`)

Persists remote config trust approvals:
*   **Location**: Stored in `$TMPDIR/repomix/trusted-remotes/` [src/cli/prompts/remoteConfigTrustStore.ts:26-30]().
*   **Hashing**: Files are indexed by SHA256 hashes of their raw content to ensure single-byte modifications invalidate trust [src/cli/prompts/remoteConfigTrustStore.ts:28]() [tests/cli/prompts/remoteConfigTrustStore.test.ts:29-34]().
*   **Permissions**: Files and directories enforce restricted POSIX modes (`0o600` and `0o700`) and verify directory ownership via `isStoreDirSafe()` to prevent local tampering [src/cli/prompts/remoteConfigTrustStore.ts:71-73]() [src/cli/prompts/remoteConfigTrustStore.ts:109]() [tests/cli/prompts/remoteConfigTrustStore.test.ts:130-150]().

```mermaid
graph TD
    runRemoteAction["runRemoteAction()"] --> confirmTrust["confirmRemoteConfigTrust()"]
    confirmTrust --> checkExplicit["HasExplicitConfig()"]
    checkExplicit -- Yes --> skipPrompt["SkipPromptAndLoadExplicitConfig()"]
    checkExplicit -- No --> assertContained["assertConfigIsContained()"]
    assertContained --> computeSha["sha256()"]
    computeSha --> isTrusted["isRemoteConfigTrusted()"]
    isTrusted -- Trusted --> proceedNoPrompt["ProceedWithoutPrompting()"]
    isTrusted -- Untrusted --> sanitizeDisplay["sanitizeForDisplay()"]
    sanitizeDisplay --> promptUser["ClackSelectPrompt()"]
    promptUser -- "Trust Always" --> markTrusted["markRemoteConfigTrusted()"]
    promptUser -- "Do Not Trust" --> throwCancel["ThrowOperationCancelledError()"]
    markTrusted --> loadAndPack["LoadConfigurationAndPack()"]
```
**Diagram: Remote Configuration Trust and Store Workflow**

Sources:
* [src/cli/prompts/remoteConfigTrustPrompt.ts:104-122]()
* [src/cli/prompts/remoteConfigTrustPrompt.ts:135-137]()
* [src/cli/prompts/remoteConfigTrustStore.ts:26-30]()
* [src/cli/prompts/remoteConfigTrustStore.ts:28]()
* [src/cli/prompts/remoteConfigTrustStore.ts:71-73]()
* [src/cli/prompts/remoteConfigTrustStore.ts:109]()
* [tests/cli/prompts/remoteConfigTrustPrompt.test.ts:115-123]()
* [tests/cli/prompts/remoteConfigTrustStore.test.ts:130-150]()
* [tests/cli/prompts/remoteConfigTrustStore.test.ts:29-34]()

## File Processors Gating

File processors permit transforming file contents via external shell commands via `runProcessorCommand()` [src/core/file/fileProcessorRun.ts:66-101]().
*   **`enableFileProcessors`**: Gated by `config.enableFileProcessors` [src/core/file/fileProcessorRun.ts:9-11]().
*   **Default State**: Defaults to `undefined` (disabled) across library and MCP usage.
*   **Enforcement**: `applyFileProcessors()` immediately returns raw files unmodified if `enableFileProcessors` is falsy [src/core/file/fileProcessorRun.ts:151-155]() [tests/core/file/fileProcessorRun.test.ts:32-62]().
*   **Command Validation**: `validateProcessors()` ensures every configured processor command contains the `{file}` placeholder [src/core/file/fileProcessorRun.ts:140-149]().

Sources:
* [src/core/file/fileProcessorRun.ts:9-11]()
* [src/core/file/fileProcessorRun.ts:66-101]()
* [src/core/file/fileProcessorRun.ts:140-149]()
* [src/core/file/fileProcessorRun.ts:151-155]()
* [tests/core/file/fileProcessorRun.test.ts:32-62]()

## Display Sanitization

Terminal outputs displaying untrusted configurations pass through display sanitization to protect against visual spoofing and ANSI injection attacks.
*   **`sanitizeForDisplay`**: Escapes C0/C1 control codes, Bidi formatting controls, and invisible characters using `CONTROL_CHARS_RE` [src/cli/prompts/remoteConfigTrustPrompt.ts:36-40]() [src/cli/prompts/remoteConfigTrustPrompt.ts:53-59]().
*   **Purpose**: Prevents malicious repos from repainting the terminal screen, hiding configuration keys, or spoofing prompt output lines.

Sources:
* [src/cli/prompts/remoteConfigTrustPrompt.ts:36-40]()
* [src/cli/prompts/remoteConfigTrustPrompt.ts:53-59]()

---

# Page: Website Platform

# Website Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/client/components/Home.vue](website/client/components/Home.vue)
- [website/client/components/Home/Hero.vue](website/client/components/Home/Hero.vue)
- [website/client/components/Home/SupportMessage.vue](website/client/components/Home/SupportMessage.vue)
- [website/client/components/Home/TryIt.vue](website/client/components/Home/TryIt.vue)
- [website/client/components/Home/TryItPackOptions.vue](website/client/components/Home/TryItPackOptions.vue)
- [website/client/components/Home/TryItResult.vue](website/client/components/Home/TryItResult.vue)
- [website/client/components/Home/TryItResultContent.vue](website/client/components/Home/TryItResultContent.vue)
- [website/client/components/Home/TryItResultErrorContent.vue](website/client/components/Home/TryItResultErrorContent.vue)
- [website/client/components/utils/analytics.ts](website/client/components/utils/analytics.ts)
- [website/client/components/utils/requestHandlers.ts](website/client/components/utils/requestHandlers.ts)
- [website/client/components/utils/resultViewer.ts](website/client/components/utils/resultViewer.ts)
- [website/client/composables/usePackOptions.ts](website/client/composables/usePackOptions.ts)
- [website/client/utils/urlParams.ts](website/client/utils/urlParams.ts)
- [website/server/cloudbuild.yaml](website/server/cloudbuild.yaml)
- [website/server/src/actions/packAction.ts](website/server/src/actions/packAction.ts)
- [website/server/src/domains/pack/utils/fileUtils.ts](website/server/src/domains/pack/utils/fileUtils.ts)
- [website/server/src/domains/pack/utils/validation.ts](website/server/src/domains/pack/utils/validation.ts)
- [website/server/src/index.ts](website/server/src/index.ts)
- [website/server/src/middlewares/bodyLimit.ts](website/server/src/middlewares/bodyLimit.ts)
- [website/server/src/middlewares/cloudflareGuard.ts](website/server/src/middlewares/cloudflareGuard.ts)
- [website/server/src/middlewares/rateLimit.ts](website/server/src/middlewares/rateLimit.ts)
- [website/server/src/utils/dailyRateLimit.ts](website/server/src/utils/dailyRateLimit.ts)
- [website/server/src/utils/http.ts](website/server/src/utils/http.ts)
- [website/server/src/utils/logger.ts](website/server/src/utils/logger.ts)
- [website/server/src/utils/memory.ts](website/server/src/utils/memory.ts)

</details>



The Repomix website platform provides both documentation and an interactive web interface for packing repositories directly in the browser. This platform bridges the local CLI tool and a zero-install web experience supporting remote GitHub URLs, local folder uploads, and ZIP file archives [website/client/components/Home/TryIt.vue:1-132](), [website/server/src/index.ts:1-77]().

For detailed information on specific child pages:
- [Interactive Try-It Interface](#4.1) — Detail the Vue.js client components, composable state management (`usePackRequest`, `usePackOptions`), input modes (URL, folder, file), file selection, and result display with Ace editor.
- [Server-Side API](#4.2) — Explain the Hono server implementation, pack actions, ZIP/remote repo handling, request validation, rate limiting, Turnstile/bot guards, caching, logging.
- [Cloud Deployment](#4.3) — Document Google Cloud Run deployment, Cloud Build pipeline, Docker images, bundling scripts, and resource configuration.
- [Multi-language Documentation System](#4.4) — Explain VitePress-based documentation with 14+ language support, per-locale config shards, theme customization, sponsors sections, and JSON schema publishing.

---

## Architecture Overview

The website platform is split into two primary packages under the `website/` directory:

| Component | Directory | Package Name | Runtime | Framework |
|---|---|---|---|---|
| Client | `website/client/` | `repomix-website-client` | Browser (static) | VitePress + Vue 3 |
| Server | `website/server/` | `repomix-website-server` | Node.js | Hono 4.x + `@hono/node-server` [website/server/src/index.ts:1-77] |

**Execution Strategy:** The server instantiates a `Hono` application equipped with various middleware layers for security, telemetry, and rate limiting [website/server/src/index.ts:39-67](). It supports a warmup mode to pre-generate V8 compile caches and produces structured JSON logs via `winston` optimized for Cloud Logging [website/server/src/index.ts:17-20](), [website/server/src/utils/logger.ts:1-36]().

Sources: [website/client/components/Home/TryIt.vue:1-132](), [website/server/src/index.ts:1-77](), [website/server/src/utils/logger.ts:1-36]()

---

## System Component Map

The following diagrams bridge natural language interface concepts to concrete source code entities within the website client and server packages.

### Website Component Interaction

```mermaid
graph TD
  subgraph "FrontendClient["Frontend (Vue 3 / VitePress)"]"
    TryItVue["TryIt.vue"]
    TryItResultVue["TryItResult.vue"]
    TryItUrlInputVue["TryItUrlInput.vue"]
    TryItFileUploadVue["TryItFileUpload.vue"]
    TryItFolderUploadVue["TryItFolderUpload.vue"]
    TryItPackOptionsVue["TryItPackOptions.vue"]
    
    subgraph "StateManagement["Composables"]"
      usePackRequestTs["usePackRequest.ts"]
      usePackOptionsTs["usePackOptions.ts"]
    end
  end

  subgraph "BackendServer["Backend (Hono / Node.js)"]"
    HonoApp["Hono"]
    packActionTs["packAction.ts"]
    
    subgraph "SecurityMiddlewares["Middlewares"]"
      rateLimitMiddlewareTs["rateLimit.ts"]
      cloudLoggerMiddlewareTs["cloudLogger.ts"]
      botGuardMiddlewareTs["botGuard.ts"]
      turnstileMiddlewareTs["turnstile.ts"]
      cloudflareGuardMiddlewareTs["cloudflareGuard.ts"]
      bodyLimitMiddlewareTs["bodyLimit.ts"]
    end
  end

  TryItVue --> usePackRequestTs
  TryItVue --> TryItUrlInputVue
  TryItVue --> TryItFileUploadVue
  TryItVue --> TryItFolderUploadVue
  TryItVue --> TryItResultVue
  
  TryItVue -- "submitRequest()" --> HonoApp
  
  HonoApp --> cloudflareGuardMiddlewareTs
  HonoApp --> cloudLoggerMiddlewareTs
  HonoApp --> botGuardMiddlewareTs
  HonoApp --> rateLimitMiddlewareTs
  HonoApp --> turnstileMiddlewareTs
  HonoApp --> bodyLimitMiddlewareTs
  HonoApp -- "/api/pack" --> packActionTs
```

Sources: [website/client/components/Home/TryIt.vue:1-132](), [website/client/components/Home/TryItResult.vue:1-61](), [website/client/components/Home/TryItUrlInput.vue:1-97](), [website/client/components/Home/TryItFolderUpload.vue:1-72](), [website/client/composables/usePackOptions.ts:1-72](), [website/server/src/index.ts:1-77](), [website/server/src/actions/packAction.ts:1-83](), [website/server/src/middlewares/rateLimit.ts:1-69]()

---

## Interactive Try-It Interface

The browser-based Try-It interface provides three input modes (URL, folder, ZIP file) [website/client/components/Home/TryIt.vue:1-42]() backed by composables like `usePackRequest` and `usePackOptions` [website/client/components/Home/TryIt.vue:150-182](), [website/client/composables/usePackOptions.ts:29-72](). Results are rendered via asynchronous component loading using `TryItResultContent.vue` with an embedded editor [website/client/components/Home/TryItResult.vue:11-20](). URL query parameter synchronization allows sharing customized packing configurations directly [website/client/utils/urlParams.ts:91-200]().

For details, see [Interactive Try-It Interface](#4.1).

Sources: [website/client/components/Home/TryIt.vue:1-132](), [website/client/components/Home/TryItResult.vue:1-61](), [website/client/composables/usePackOptions.ts:29-72](), [website/client/utils/urlParams.ts:91-200]()

---

## Server-Side API

The backend API is implemented using `Hono` and exposes the `/api/pack` endpoint handled by `packAction` [website/server/src/index.ts:67](), [website/server/src/actions/packAction.ts:17-83](). It applies layered security controls including `cloudflareGuardMiddleware`, `botGuardMiddleware`, `rateLimitMiddleware`, and `turnstileMiddleware`, streaming NDJSON responses using zlib compression with `Z_SYNC_FLUSH` [website/server/src/index.ts:45-67](), [website/server/src/actions/packAction.ts:113-148]().

### Backend Request Processing Pipeline

```mermaid
graph LR
    subgraph "RequestPipeline["Request Processing"]"
      IncomingReq["Hono Route /api/pack"]
      RateLimit["rateLimit.ts (rateLimitMiddleware)"]
      Validate["packAction.ts (validateRequest)"]
      Stream["packAction.ts (stream)"]
    end

    IncomingReq --> RateLimit
    RateLimit --> Validate
    Validate --> Stream
```

For details, see [Server-Side API](#4.2).

Sources: [website/server/src/index.ts:1-77](), [website/server/src/actions/packAction.ts:1-83](), [website/server/src/middlewares/rateLimit.ts:1-69]()

---

## Cloud Deployment

Deployment is orchestrated via Google Cloud Build (`cloudbuild.yaml`) targeting Google Cloud Run [website/server/cloudbuild.yaml:1-89](). The build pipeline compiles Docker containers, pushes images to Google Artifact Registry, and deploys managed instances configured with specific CPU, memory, timeout, and secret bindings [website/server/cloudbuild.yaml:3-63]().

For details, see [Cloud Deployment](#4.3).

Sources: [website/server/cloudbuild.yaml:1-89]()

---

## Multi-language Documentation System

The documentation site uses VitePress to deliver localized guides across 14+ languages. It maintains state synchronization through URL parameter encoding via `updateUrlParameters` and `parseUrlParameters` to allow sharing customized packing configurations [website/client/utils/urlParams.ts:91-200]().

For details, see [Multi-language Documentation System](#4.4).

Sources: [website/client/utils/urlParams.ts:91-200]()

---

# Page: Interactive Try-It Interface

# Interactive Try-It Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/client/components/Home.vue](website/client/components/Home.vue)
- [website/client/components/Home/FileSelectionWarning.vue](website/client/components/Home/FileSelectionWarning.vue)
- [website/client/components/Home/Hero.vue](website/client/components/Home/Hero.vue)
- [website/client/components/Home/PackButton.vue](website/client/components/Home/PackButton.vue)
- [website/client/components/Home/PackIcon.vue](website/client/components/Home/PackIcon.vue)
- [website/client/components/Home/SupportMessage.vue](website/client/components/Home/SupportMessage.vue)
- [website/client/components/Home/TryIt.vue](website/client/components/Home/TryIt.vue)
- [website/client/components/Home/TryItFileSelection.vue](website/client/components/Home/TryItFileSelection.vue)
- [website/client/components/Home/TryItFileUpload.vue](website/client/components/Home/TryItFileUpload.vue)
- [website/client/components/Home/TryItFolderUpload.vue](website/client/components/Home/TryItFolderUpload.vue)
- [website/client/components/Home/TryItPackOptions.vue](website/client/components/Home/TryItPackOptions.vue)
- [website/client/components/Home/TryItResult.vue](website/client/components/Home/TryItResult.vue)
- [website/client/components/Home/TryItResultContent.vue](website/client/components/Home/TryItResultContent.vue)
- [website/client/components/Home/TryItResultErrorContent.vue](website/client/components/Home/TryItResultErrorContent.vue)
- [website/client/components/Home/TryItUrlInput.vue](website/client/components/Home/TryItUrlInput.vue)
- [website/client/components/api/client.ts](website/client/components/api/client.ts)
- [website/client/components/utils/analytics.ts](website/client/components/utils/analytics.ts)
- [website/client/components/utils/resultViewer.ts](website/client/components/utils/resultViewer.ts)
- [website/client/composables/turnstileSubmit.ts](website/client/composables/turnstileSubmit.ts)
- [website/client/composables/useFileUpload.ts](website/client/composables/useFileUpload.ts)
- [website/client/composables/usePackOptions.ts](website/client/composables/usePackOptions.ts)
- [website/client/composables/usePackRequest.ts](website/client/composables/usePackRequest.ts)
- [website/client/composables/usePreMintDebounce.ts](website/client/composables/usePreMintDebounce.ts)
- [website/client/composables/useTurnstile.ts](website/client/composables/useTurnstile.ts)
- [website/client/composables/useTurnstileScript.ts](website/client/composables/useTurnstileScript.ts)
- [website/client/composables/useTurnstileTokenCache.ts](website/client/composables/useTurnstileTokenCache.ts)
- [website/client/composables/useZipProcessor.ts](website/client/composables/useZipProcessor.ts)
- [website/client/constants/fileSelection.ts](website/client/constants/fileSelection.ts)
- [website/client/types/ui.ts](website/client/types/ui.ts)
- [website/client/utils/urlParams.ts](website/client/utils/urlParams.ts)
- [website/server/src/middlewares/turnstile.ts](website/server/src/middlewares/turnstile.ts)
- [website/server/src/types.ts](website/server/src/types.ts)
- [website/server/tests/turnstile.test.ts](website/server/tests/turnstile.test.ts)

</details>



## Purpose and Scope

The Interactive Try-It Interface is the web-based user interface for the Repomix platform, enabling users to package codebases directly within their web browser without installing the CLI tool. This document details the Vue.js client-side implementation, covering the component hierarchy, composable state management (`usePackRequest`, `usePackOptions`, `useTurnstile`), input modes (URL, folder, ZIP file), Cloudflare Turnstile bot protection, request lifecycle management, result display via the Ace editor (`TryItResultContent.vue`), and selective file re-packing (`TryItFileSelection.vue`).

For server-side API execution, see [Server-Side API](4.2). For the CLI tool that this interface models, see [Command Line Interface](2.1).

Sources: `[website/client/components/Home/TryIt.vue:1-132]`, `[website/client/composables/usePackOptions.ts:29-72]()`

---

## Component Architecture

The Try-It interface is structured as a hierarchical Vue.js component tree managed through the Composition API. The root orchestrator `TryIt.vue` coordinates all input sources, configuration options, and output displays.

### Component Hierarchy and Code Mapping

```mermaid
graph TB
    TryIt["TryIt.vue"] --> UrlInput["TryItUrlInput.vue"]
    TryIt --> FolderUpload["TryItFolderUpload.vue"]
    TryIt --> FileUpload["TryItFileUpload.vue"]
    TryIt --> PackOptions["TryItPackOptions.vue"]
    TryIt --> PackButton["PackButton.vue"]
    TryIt --> Result["TryItResult.vue"]
    
    Result --> ResultContent["TryItResultContent.vue"]
    Result --> ResultError["TryItResultErrorContent.vue"]
    Result --> FileSelection["TryItFileSelection.vue"]
    Result --> Loading["TryItLoading.vue"]
    
    ResultContent --> Support["SupportMessage.vue"]
    FileSelection --> PackIcon["PackIcon.vue"]
```

Sources: `[website/client/components/Home/TryIt.vue:1-132]()`, `[website/client/components/Home/TryItResult.vue:1-61]()`, `[website/client/components/Home/TryItResultContent.vue:1-171]()`

---

## State Management with Composables (Bridge to Code Entities)

State management is decoupled from UI components using dedicated Vue composables. The core state orchestrator (`usePackRequest`) coordinates state across input fields, options, and server streams. This bridges high-level user actions into specific code entities and data structures.

### Composable State Management and Code Entities

```mermaid
graph TB
    TryItComp["TryIt.vue"] -->|calls| PackRequest["usePackRequest()"]
    PackRequest -->|invokes| PackOptions["usePackOptions()"]
    
    subgraph "StateEntities"
        InputState["inputUrl, mode, uploadedFile"]
        OptionsState["packOptions, DEFAULT_PACK_OPTIONS"]
        RequestState["loading, error, result, progressStage"]
    end
    
    PackRequest --> InputState
    PackRequest --> RequestState
    PackOptions --> OptionsState
    
    subgraph "Actions"
        SubmitAction["submitRequest()"]
        RepackAction["repackWithSelectedFiles()"]
    end
    
    PackRequest --> SubmitAction
    PackRequest --> RepackAction
```

The composable `usePackRequest` in `[website/client/composables/usePackRequest.ts:21-182]()` manages inputs (`inputUrl`, `inputRepositoryUrl`, `mode`, `uploadedFile`), user intent tracking (`userTouched`), and execution lifecycle states (`loading`, `error`, `result`, `progressStage`). Concurrently, `usePackOptions` (`[website/client/composables/usePackOptions.ts:29-72]()`) handles pack formatting preferences, comment/empty line removal, and inclusion/exclusion glob patterns.

Sources: `[website/client/composables/usePackOptions.ts:29-72]()`, `[website/client/composables/usePackRequest.ts:21-182]()`, `[website/client/components/Home/TryIt.vue:134-182]()`

---

## Input Modes and Processing

The interface supports three input sources, toggled via a tab-based selector inside `TryIt.vue` (`[website/client/components/Home/TryIt.vue:5-42]()`):

| Mode | Component | Input Target | Processing Mechanism |
|------|-----------|--------------|----------------------|
| `url` | `TryItUrlInput.vue` (`[website/client/components/Home/TryItUrlInput.vue:99-127]()`) | GitHub repository URL or `owner/repo` | Validated via `isValidRemoteValue()` (`[website/client/components/Home/TryItUrlInput.vue:25-28]()`); history persisted in `localStorage` (`[website/client/components/Home/TryItUrlInput.vue:40-52]()`) |
| `folder` | `TryItFolderUpload.vue` (`[website/client/components/Home/TryItFolderUpload.vue:74-127]()`) | Local directory (via drag-and-drop or picker) | Recursive directory traversal and archiving via `useZipProcessor` (limited to 10MB) (`[website/client/components/Home/TryItFolderUpload.vue:33-53]()`) |
| `file` | `TryItFileUpload.vue` (`[website/client/components/Home/TryIt.vue:50-55]()`) | ZIP archive | File extension validation; submitted directly as a binary `File` object in `FormData` (`[website/client/components/api/client.ts:109-115]()`) |

Sources: `[website/client/components/Home/TryIt.vue:4-71]()`, `[website/client/components/Home/TryItUrlInput.vue:1-127]()`, `[website/client/components/Home/TryItFolderUpload.vue:1-72]()`, `[website/client/components/api/client.ts:109-115]()`

---

## Bot Protection (Cloudflare Turnstile)

The application integrates Cloudflare Turnstile to block automated scraping and API abuse through `useTurnstile` (`[website/client/composables/useTurnstile.ts:32-141]()`) and `turnstileSubmit.ts`.

### Verification Pipeline (Bridge to Code Entities)

```mermaid
graph TD
    WidgetInit["Widget Initialization"] -->|mounts container| TurnstileContainer["turnstileContainer ref in TryIt.vue"]
    TokenRetrieval["Token Retrieval"] -->|calls| AcquireToken["acquireTurnstileToken() in turnstileSubmit.ts"]
    Transport["Transport Layer"] -->|attaches header| Header["X-Turnstile-Token in client.ts"]
    ServerValidation["Server Validation"] -->|invokes middleware| Middleware["turnstileMiddleware in turnstile.ts"]
```

1. **Widget Initialization**: A template reference `turnstileContainer` mounts the invisible widget directly beneath the form (`[website/client/components/Home/TryIt.vue:126-130]()`, `[website/client/components/Home/TryIt.vue:184-188]()`).
2. **Token Retrieval**: During submission, tokens are acquired dynamically via single-flight guarantees and token caching (`[website/client/composables/useTurnstile.ts:76-131]()`).
3. **Transport**: The verification token is attached to requests via the `X-Turnstile-Token` HTTP header (`[website/client/components/api/client.ts:119-122]()`).
4. **Server Validation**: The server-side middleware (`turnstileMiddleware` in `[website/server/tests/turnstile.test.ts:5-6]()`) validates the token against Cloudflare's backend verification endpoints.

Sources: `[website/client/components/Home/TryIt.vue:126-190]()`, `[website/client/composables/useTurnstile.ts:32-141]()`, `[website/client/components/api/client.ts:119-122]()`, `[website/server/tests/turnstile.test.ts:1-200]()`

---

## Request Lifecycle Management

Requests are dispatched asynchronously through client-side API definitions (`[website/client/components/api/client.ts:104-180]()`).

- **Streaming Progress**: The server responds with an NDJSON event stream parsed by `packRepository()` (`[website/client/components/api/client.ts:137-174]()`). Progress stages (`cache-check`, `cloning`, `repository-fetch`, `extracting`, `processing`, and client-side `verifying`) update the loading display dynamically (`[website/client/components/api/client.ts:63-80]()`).
- **Error Propagation**: Non-200 responses or stream errors trigger `ApiError` instances containing explicit error messages from the backend (`[website/client/components/api/client.ts:132-135]()`, `[website/client/components/api/client.ts:166-168]()`).

Sources: `[website/client/components/api/client.ts:63-180]()`

---

## Result Display and Ace Editor

Once packing completes, `TryItResultContent.vue` renders the results (`[website/client/components/Home/TryItResultContent.vue:1-171]()`).

### Ace Editor Integration
- **Component**: Utilizes `VAceEditor` wrapped in a deferred asynchronous component (`defineAsyncComponent`) to load the ~480KB editor bundle lazily (`[website/client/components/Home/TryItResult.vue:11-20]()`).
- **Theming**: Dynamically toggles between `tomorrow` (light) and `tomorrow_night` (dark) themes based on the VitePress `isDark` state (`[website/client/components/Home/TryItResultContent.vue:42-51]()`).
- **Configuration**: Enforces read-only mode, hides print margins, and disables background web workers via `getEditorOptions()` (`[website/client/components/utils/resultViewer.ts:108-117]()`).

Sources: `[website/client/components/Home/TryItResult.vue:11-20]()`, `[website/client/components/Home/TryItResultContent.vue:36-51]()`, `[website/client/components/utils/resultViewer.ts:108-117]()`

### Export and Sharing Operations
Users can interact with generated packs through utility functions in `resultViewer.ts`:
- **Copy**: Copies the output buffer via `navigator.clipboard.writeText()` (`[website/client/components/utils/resultViewer.ts:15-24]()`).
- **Download**: Constructs a `Blob` object and triggers an automated anchor click to download files with sanitized repository names (`[website/client/components/utils/resultViewer.ts:43-58]()`).
- **Web Share**: Leverages `navigator.share()` on supported mobile platforms (`[website/client/components/utils/resultViewer.ts:63-88]()`).

Sources: `[website/client/components/utils/resultViewer.ts:15-88]()`

---

## File Selection and Re-packing

The interface allows selective filtering of packed files via `TryItFileSelection.vue` (`[website/client/components/Home/TryItFileSelection.vue:1-104]()`).

### Selective Re-packing Flow
1. **Metadata Ingestion**: The initial pack result provides a complete manifest of all discovered files (`allFiles`) alongside character counts (`[website/client/components/api/client.ts:47-47]()`).
2. **Interactive Selection**: Users check or uncheck individual files, updating character contribution metrics in real time (`[website/client/components/Home/TryItFileSelection.vue:40-94]()`). The `localFiles` ref maintains deep-copied reactivity separate from props (`[website/client/components/Home/TryItFileSelection.vue:128-142]()`).
3. **Triggering Repack**: Clicking "Re-pack Selected" emits the filtered file list to `TryItResult.vue` (`[website/client/components/Home/TryItFileSelection.vue:168-171]()`).
4. **Execution**: Selected file subsets are packaged for subsequent requests.

Sources: `[website/client/components/Home/TryItFileSelection.vue:1-104]()`, `[website/client/components/Home/TryItFileSelection.vue:128-142]()`, `[website/client/components/Home/TryItFileSelection.vue:168-171]()`, `[website/client/components/api/client.ts:47-47]()`

---

# Page: Server-Side API

# Server-Side API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/client/.vitepress/theme/component.d.ts](website/client/.vitepress/theme/component.d.ts)
- [website/client/.vitepress/theme/style.css](website/client/.vitepress/theme/style.css)
- [website/client/components/utils/requestHandlers.ts](website/client/components/utils/requestHandlers.ts)
- [website/client/utils/botDetect.ts](website/client/utils/botDetect.ts)
- [website/server/cloudbuild.yaml](website/server/cloudbuild.yaml)
- [website/server/src/actions/packAction.ts](website/server/src/actions/packAction.ts)
- [website/server/src/actions/packEventSchema.ts](website/server/src/actions/packEventSchema.ts)
- [website/server/src/actions/packRequestMessages.ts](website/server/src/actions/packRequestMessages.ts)
- [website/server/src/actions/packRequestSchema.ts](website/server/src/actions/packRequestSchema.ts)
- [website/server/src/domains/pack/processZipFile.ts](website/server/src/domains/pack/processZipFile.ts)
- [website/server/src/domains/pack/remoteRepo.ts](website/server/src/domains/pack/remoteRepo.ts)
- [website/server/src/domains/pack/utils/cache.ts](website/server/src/domains/pack/utils/cache.ts)
- [website/server/src/domains/pack/utils/fileUtils.ts](website/server/src/domains/pack/utils/fileUtils.ts)
- [website/server/src/domains/pack/utils/sharedInstance.ts](website/server/src/domains/pack/utils/sharedInstance.ts)
- [website/server/src/domains/pack/utils/untrustedPackOptions.ts](website/server/src/domains/pack/utils/untrustedPackOptions.ts)
- [website/server/src/domains/pack/utils/validation.ts](website/server/src/domains/pack/utils/validation.ts)
- [website/server/src/domains/pack/validateRemoteRepoUrl.ts](website/server/src/domains/pack/validateRemoteRepoUrl.ts)
- [website/server/src/index.ts](website/server/src/index.ts)
- [website/server/src/middlewares/bodyLimit.ts](website/server/src/middlewares/bodyLimit.ts)
- [website/server/src/middlewares/botGuard.ts](website/server/src/middlewares/botGuard.ts)
- [website/server/src/middlewares/cloudflareGuard.ts](website/server/src/middlewares/cloudflareGuard.ts)
- [website/server/src/middlewares/rateLimit.ts](website/server/src/middlewares/rateLimit.ts)
- [website/server/src/utils/dailyRateLimit.ts](website/server/src/utils/dailyRateLimit.ts)
- [website/server/src/utils/errorHandler.ts](website/server/src/utils/errorHandler.ts)
- [website/server/src/utils/http.ts](website/server/src/utils/http.ts)
- [website/server/src/utils/logger.ts](website/server/src/utils/logger.ts)
- [website/server/src/utils/memory.ts](website/server/src/utils/memory.ts)
- [website/server/src/utils/validation.ts](website/server/src/utils/validation.ts)
- [website/server/tests/isGitInternalEntry.test.ts](website/server/tests/isGitInternalEntry.test.ts)
- [website/server/tests/processZipFile.configExecution.test.ts](website/server/tests/processZipFile.configExecution.test.ts)
- [website/server/tests/processZipFile.gitConfigExecution.test.ts](website/server/tests/processZipFile.gitConfigExecution.test.ts)
- [website/server/tests/processZipFile.test.ts](website/server/tests/processZipFile.test.ts)
- [website/server/tests/remoteRepo.test.ts](website/server/tests/remoteRepo.test.ts)
- [website/server/tests/untrustedPackOptions.test.ts](website/server/tests/untrustedPackOptions.test.ts)
- [website/server/tests/validateRemoteRepoUrl.test.ts](website/server/tests/validateRemoteRepoUrl.test.ts)

</details>



This page documents the server-side HTTP API implementation powering the Repomix web platform. Built with the **Hono** web framework [website/server/src/index.ts:3](), the server provides robust endpoints for packaging local ZIP archives and remote GitHub repositories. It coordinates request validation via **Valibot**, structured logging with **winston**, memory-efficient ZIP security limits using **fflate**, anti-abuse layers (Cloudflare Turnstile, bot guards, rate limiters), and real-time progressive responses via **NDJSON** and Gzip streaming [website/server/src/index.ts:1-77](), [website/server/src/domains/pack/processZipFile.ts:32-38](), [website/server/src/actions/packAction.ts:110-116]().

---

## Server Architecture and Middleware Pipeline

The server runs as a Node.js application initialized through `website/server/src/index.ts`. In production or standard startup, it sets up an instance of `Hono` [website/server/src/index.ts:39] and applies a strict sequence of security, performance, and logging middlewares before hitting route actions.

**Diagram: Server Middleware & Request Flow (Code Entity Space)**

```mermaid
graph TB
    subgraph "Server_Initialization"
        Index[""website/server/src/index.ts"<br/>Hono App Entrypoint"]
        Warmup[""isWarmupMode()"<br/>V8 Compile Cache Warmup"]
    end

    subgraph "Middleware_Pipeline"
        CORS[""corsMiddleware"<br/>Cross-Origin Header Injection"]
        CloudGuard[""cloudflareGuardMiddleware"<br/>API Origin Validation"]
        Compress[""compress()"<br/>Response Compression"]
        Timeout[""timeout(API_TIMEOUT_MS)"<br/>35s API Request Boundary"]
        CloudLog[""cloudLoggerMiddleware()"<br/>Structured GCP Logging"]
        BotGuard[""botGuardMiddleware()"<br/>Crawler / Bot Block"]
        RateLimit[""rateLimitMiddleware()"<br/>Short-term & Upstash Limit"]
        Turnstile[""turnstileMiddleware()"<br/>Cloudflare Turnstile Check"]
        BodyLimit[""bodyLimitMiddleware"<br/>Payload Size Enforcement"]
    end

    subgraph "Endpoint_Action"
        PackAction[""packAction"<br/>website/server/src/actions/packAction.ts"]
    end

    Index --> Warmup
    Index --> CORS
    CORS --> CloudGuard
    CloudGuard --> Compress
    Compress --> Timeout
    Timeout --> CloudLog
    CloudLog --> BotGuard
    BotGuard --> RateLimit
    RateLimit --> Turnstile
    Turnstile --> BodyLimit
    BodyLimit --> PackAction
```

Sources: [website/server/src/index.ts:1-77](), [website/server/src/actions/packAction.ts:17-67]()

---

## Pack Actions and Processing Pipelines

The primary API entrypoint is `POST /api/pack`, mapped to `packAction` [website/server/src/index.ts:67](). It ingests multipart form data containing either a target `url` or an uploaded `file` (`ZIP`), along with `format` and serialization `options` [website/server/src/actions/packAction.ts:27-54]().

### Request Validation & Streaming Architecture
1. **Parsing & Validation**: The form payload is parsed, verifying option JSON structures and applying schema validation via `validateRequest` and `packRequestSchema` [website/server/src/actions/packAction.ts:27-61](). Sanitization of glob patterns is executed via `sanitizePattern` [website/server/src/actions/packAction.ts:63-70]().
2. **NDJSON Stream with Gzip Flush**: To give clients immediate feedback on large repositories without buffering entire pack payloads in memory, the server streams newline-delimited JSON (`application/x-ndjson`) wrapped in Gzip (`Content-Encoding: gzip`) [website/server/src/actions/packAction.ts:110-118](). By utilizing Node's `zlib.createGzip()` with explicit `zlib.constants.Z_SYNC_FLUSH`, progress events reach clients instantly while final text payloads stay fully compressed [website/server/src/actions/packAction.ts:121-148]().

**Diagram: Pack Request Execution Path (Code Entity Space)**

```mermaid
sequenceDiagram
    participant Client as "Client / Browser"
    participant HonoApp as "website/server/src/index.ts"
    participant PackAct as "website/server/src/actions/packAction.ts"
    participant Remote as "website/server/src/domains/pack/remoteRepo.ts"
    participant ZipProc as "website/server/src/domains/pack/processZipFile.ts"
    participant CoreEngine as "repomix core"

    Client->>HonoApp: POST /api/pack (FormData)
    HonoApp->>PackAct: packAction(c)
    PackAct->>PackAct: validateRequest(packRequestSchema)
    alt Remote URL Target
        PackAct->>Remote: processRemoteRepo(repoUrl, format, options, onProgress)
        Remote->>Remote: assertPublicHttpsRepoUrl() & cloneRepository()
        Remote->>CoreEngine: runDefaultAction()
    else Local ZIP File Target
        PackAct->>ZipProc: processZipFile(file, format, options, onProgress)
        ZipProc->>ZipProc: extractZipWithSecurity()
        ZipProc->>CoreEngine: runDefaultAction()
    end
    CoreEngine-->>PackAct: PackResult & Metadata
    PackAct-->>Client: Stream NDJSON (Gzip Chunks + Flush)
```

Sources: [website/server/src/actions/packAction.ts:17-148](), [website/server/src/domains/pack/remoteRepo.ts:45-94](), [website/server/src/domains/pack/processZipFile.ts:43-80]()

---

## ZIP and Remote Repository Handling

When processing untrusted user inputs (such as arbitrary remote git repositories or uploaded archives), the server applies rigorous security containment protocols.

### Remote Repository Processing (`processRemoteRepo`)
- **Cache Lookup**: Computes a cache key using `generateCacheKey` and queries the in-memory Brotli-compressed `RequestCache` instance (`cache.get(cacheKey)`) [website/server/src/domains/pack/remoteRepo.ts:55-63](), [website/server/src/domains/pack/utils/cache.ts:16-102]().
- **SSRF Prevention**: Validates that remote repository URLs conform strictly to public HTTPS requirements via `assertPublicHttpsRepoUrl` [website/server/src/domains/pack/remoteRepo.ts:71]().
- **Hardened Git Clones**: Clones repositories shallowly (`--depth 1 --single-branch`) using `execFileAsync` with strict security flags (`http.followRedirects=false`, `protocol.allow=never`, `protocol.https.allow=always`) to prevent protocol smuggling and SSRF redirection [website/server/src/domains/pack/remoteRepo.ts:17-43]().

### ZIP Archive Processing (`processZipFile`)
- **Security Extraction**: Uses `fflate` via `extractZipWithSecurity` to parse archives under hard constraints [website/server/src/domains/pack/processZipFile.ts:43-163]():
  - `MAX_FILES`: 10,000 files [website/server/src/domains/pack/processZipFile.ts:33]().
  - `MAX_UNCOMPRESSED_SIZE`: 100MB [website/server/src/domains/pack/processZipFile.ts:34]().
  - `MAX_COMPRESSION_RATIO`: 100:1 (ZIP bomb protection) [website/server/src/domains/pack/processZipFile.ts:35]().
- **Git Internal Guard**: Drops embedded `.git` directories and gitfiles using `isGitInternalEntry` to prevent arbitrary command execution during Repomix's change-frequency analysis pass [website/server/src/domains/pack/processZipFile.ts:28-29]().

Sources: [website/server/src/domains/pack/remoteRepo.ts:17-166](), [website/server/src/domains/pack/processZipFile.ts:1-195](), [website/server/src/domains/pack/utils/cache.ts:16-102]()

---

## Validation, Rate Limiting, and Bot Guards

The server incorporates multi-layered defense mechanisms against automated abuse and malformed input.

### Request Validation & Sanitization
- **Schema Validation**: Form options and parameters are validated using Valibot schemas to ensure strict field typing and prevent boundary overruns [website/server/src/actions/packAction.ts:56-61](), [website/server/src/actions/packRequestSchema.ts:1]()
- **Error Classification**: Validation failures are mapped to stable metrics labels via `classifyRejectReason` to surface rejection patterns in logs [website/server/src/actions/packEventSchema.ts:34-79]().

### Rate Limiting (`rateLimitMiddleware`)
- **Short-term Limiting**: Uses an in-memory sliding window or bucket (`rateLimiter.isAllowed(clientInfo.ip)`) to absorb burst traffic [website/server/src/middlewares/rateLimit.ts:22-34]().
- **Daily Quotas**: Integrates with **Upstash Redis** (`dailyRateLimiter.limit(clientInfo.ip)`) to enforce daily pack limits [website/server/src/middlewares/rateLimit.ts:36-53](). The implementation fails open with throttled warnings if Upstash experiences network disruptions [website/server/src/middlewares/rateLimit.ts:54-65]().

### Cloudflare Turnstile & Bot Protection
- **Turnstile Verification**: `turnstileMiddleware` validates the `X-Turnstile-Token` header against Cloudflare's `siteverify` API [website/server/tests/turnstile.test.ts:114-135](). It asserts success and matches the `pack` action string, failing closed in production if verification secrets are unset [website/server/tests/turnstile.test.ts:45-58]().
- **Bot Guards**: `botGuardMiddleware` blocks automated crawlers from initiating pack executions [website/server/src/index.ts:57]().

Sources: [website/server/src/actions/packEventSchema.ts:34-79](), [website/server/src/middlewares/rateLimit.ts:1-69](), [website/server/tests/turnstile.test.ts:1-200]()

---

## Caching and Logging Systems

### Request Caching (`RequestCache`)
- Implemented in `website/server/src/domains/pack/utils/cache.ts` [website/server/src/domains/pack/utils/cache.ts:16-87]().
- Caches serialized `PackResult` objects keyed by repository identifier, format, and options [website/server/src/domains/pack/utils/cache.ts:90-102]().
- Utilizes **Brotli compression** at quality level 4 (`BROTLI_QUALITY = 4`) to store cached text payloads efficiently in memory [website/server/src/domains/pack/utils/cache.ts:5-14]().
- Includes a background cleanup interval timer with unref semantics to evict expired cache entries [website/server/src/domains/pack/utils/cache.ts:18-28]().

### Structured Logging (`winston` & GCP)
- Configured via `website/server/src/utils/logger.ts` to map Winston log levels to Google Cloud Logging severity mappings (`error` -> `ERROR`, `warn` -> `WARNING`, `info` -> `INFO`) [website/server/src/utils/logger.ts:7-16]().
- Outputs structured JSON logs in production environments [website/server/src/utils/logger.ts:26-29]().
- Tracks memory consumption metrics before and after pack operations via `logMemoryUsage()` and `getMemoryUsage()` [website/server/src/utils/logger.ts:94-102]().
- Emits lifecycle event logs under `PACK_EVENT` (`pack_completed`) capturing outcomes such as `success`, `validation_error`, `rate_limited`, and `pack_error` alongside Cloudflare tracing fields (`buildCfLogField`) [website/server/src/actions/packEventSchema.ts:15-17](), [website/server/src/utils/logger.ts:81-89]().

Sources: [website/server/src/domains/pack/utils/cache.ts:1-102](), [website/server/src/utils/logger.ts:1-102](), [website/server/src/actions/packEventSchema.ts:1-17]()

---

## Deployment Configuration

The server is containerized and deployed to **Google Cloud Run** via Google Cloud Build [website/server/cloudbuild.yaml:1-89]().

### Cloud Build Pipeline (`cloudbuild.yaml`)
1. **Build Step**: Builds the production Docker image using `website/server/Dockerfile` [website/server/cloudbuild.yaml:3-15]().
2. **Push Step**: Pushes versioned and `latest` tags to Google Artifact Registry [website/server/cloudbuild.yaml:18-23](), [website/server/cloudbuild.yaml:64-77]().
3. **Cloud Run Deployment**: Deploys the service with fixed resource boundaries (1024Mi memory, 2 CPUs, 35s timeout, 0-10 auto-scaling instances) [website/server/cloudbuild.yaml:25-49]().
4. **Least-Privilege Identity**: Runs under a dedicated service account (`repomix-server-run`) restricted to secret access [website/server/cloudbuild.yaml:53-58]().
5. **Secret Mounting**: Mounts secure runtime secrets including Upstash Redis credentials, Cloudflare origin secrets, and Turnstile secret keys [website/server/cloudbuild.yaml:61-62]().

Sources: [website/server/cloudbuild.yaml:1-89]()

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.npmrc](.npmrc)
- [.tool-versions](.tool-versions)
- [src/core/metrics/TokenCounter.ts](src/core/metrics/TokenCounter.ts)
- [src/core/metrics/tokenCounterFactory.ts](src/core/metrics/tokenCounterFactory.ts)
- [src/core/metrics/tokenEncodings.ts](src/core/metrics/tokenEncodings.ts)
- [tests/core/metrics/TokenCounter.test.ts](tests/core/metrics/TokenCounter.test.ts)
- [website/client/Dockerfile](website/client/Dockerfile)
- [website/compose.bundle.yml](website/compose.bundle.yml)
- [website/compose.yml](website/compose.yml)
- [website/server/.dockerignore](website/server/.dockerignore)
- [website/server/.gcloudignore](website/server/.gcloudignore)
- [website/server/.gitignore](website/server/.gitignore)
- [website/server/Dockerfile](website/server/Dockerfile)
- [website/server/monitoring/README.md](website/server/monitoring/README.md)
- [website/server/monitoring/dashboard.json](website/server/monitoring/dashboard.json)
- [website/server/monitoring/metrics/turnstile_siteverify_duration.yaml](website/server/monitoring/metrics/turnstile_siteverify_duration.yaml)
- [website/server/monitoring/metrics/turnstile_siteverify_outcomes.yaml](website/server/monitoring/metrics/turnstile_siteverify_outcomes.yaml)
- [website/server/scripts/bundle.mjs](website/server/scripts/bundle.mjs)
- [website/server/src/middlewares/cloudLogger.ts](website/server/src/middlewares/cloudLogger.ts)
- [website/server/src/utils/clientInfo.ts](website/server/src/utils/clientInfo.ts)
- [website/server/src/worker-entry.ts](website/server/src/worker-entry.ts)
- [website/server/warmup.mjs](website/server/warmup.mjs)

</details>



## Purpose and Scope

This document details the cloud deployment infrastructure for Repomix, focusing on the containerization of the website platform backend (`website/server`), automated bundling strategies via Rolldown [website/server/scripts/bundle.mjs:1-10](), runtime cold-start optimizations through V8 compile caching [website/server/warmup.mjs:1-15](), and cloud monitoring and logging instrumentation [website/server/monitoring/dashboard.json:1-200]().

Sources: [website/server/Dockerfile:1-62](), [website/server/scripts/bundle.mjs:1-147](), [website/server/warmup.mjs:1-35]()

---

## Website Platform Deployment

The Repomix website server is optimized for serverless execution on Google Cloud Run, utilizing pre-compiled code bundles and build-time V8 caching to achieve minimal cold-start latencies.

### Server Bundling Strategy

To minimize container size and runtime dependencies, `website/server/scripts/bundle.mjs` uses **Rolldown** to compile and bundle the TypeScript output into production-ready ESM packages [website/server/scripts/bundle.mjs:1-55]().

- **Entry Points**: Rolldown consumes `dist/index.js` to produce `server.mjs` and `dist/worker-entry.js` to produce `worker.mjs` [website/server/scripts/bundle.mjs:48-52]().
- **External Dependencies**: `tinypool` is explicitly marked as external because it spawns worker threads using physical file paths on disk, requiring it to reside within `node_modules` [website/server/scripts/bundle.mjs:54](), [website/server/Dockerfile:40-41]().
- **WASM Collection**: The bundling script copies `web-tree-sitter.wasm` and language-specific grammar WASM files from `@repomix/tree-sitter-wasms` into `dist-bundled/wasm` [website/server/scripts/bundle.mjs:96-128]().

Sources: [website/server/scripts/bundle.mjs:1-147](), [website/server/Dockerfile:40-41]()

### Server Containerization and Warmup

The container image is built using a multi-stage Docker setup based on `node:24-alpine` [website/server/Dockerfile:4-26](). 

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        DockerfileBuilder["website/server/Dockerfile::builder"]
        BundleScript["website/server/scripts/bundle.mjs"]
        WarmupScript["website/server/warmup.mjs"]
        DockerfileRuntime["website/server/Dockerfile::runtime"]
    end

    subgraph "Natural_Language_Space"
        MultiStageBuild["Multi-Stage Build Pipeline"]
        RolldownBundles["Rolldown ESM Bundles & WASM Assets"]
        CompileCacheGen["V8 Compile Cache Warmup"]
        ProductionImage["Production Container Runtime"]
    end

    DockerfileBuilder -.->|Executes| MultiStageBuild
    BundleScript -.->|Produces| RolldownBundles
    WarmupScript -.->|Invokes| CompileCacheGen
    DockerfileRuntime -.->|Deploys| ProductionImage
```
Sources: [website/server/Dockerfile:1-62](), [website/server/scripts/bundle.mjs:1-147](), [website/server/warmup.mjs:1-35]()

**Runtime Optimizations:**
- **V8 Compile Cache**: The runtime image defines `NODE_COMPILE_CACHE=/app/.compile-cache` [website/server/Dockerfile:52]().
- **Warmup Execution**: During the Docker build phase, `website/server/warmup.mjs` enables compile caching via `enableCompileCache()`, imports all modules from `dist-bundled/` to trigger bytecode compilation, flushes the cache to disk via `flushCompileCache()`, and exits [website/server/warmup.mjs:11-35](). This ensures zero parse-time overhead on initial incoming requests.

Sources: [website/server/Dockerfile:46-57](), [website/server/warmup.mjs:1-35]()

---

## Cloud Infrastructure and Monitoring

Production logging and monitoring integrate directly with Google Cloud operations suite, tracing requests and tracking platform health.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        CloudLogger["website/server/src/middlewares/cloudLogger.ts::cloudLoggerMiddleware"]
        GetClientInfo["website/server/src/utils/clientInfo.ts::getClientInfo"]
        DashboardJson["website/server/monitoring/dashboard.json"]
    end

    subgraph "Natural_Language_Space"
        TraceCorrelation["Cloud Trace Correlation"]
        ClientMetadataExtraction["Client Metadata & IP Resolution"]
        CloudMonitoringDashboard["Cloud Monitoring Operations Dashboard"]
    end

    CloudLogger -.->|Formats| TraceCorrelation
    GetClientInfo -.->|Parses headers| ClientMetadataExtraction
    DashboardJson -.->|Defines metrics| CloudMonitoringDashboard
```
Sources: [website/server/src/middlewares/cloudLogger.ts:1-134](), [website/server/src/utils/clientInfo.ts:24-72](), [website/server/monitoring/dashboard.json:1-200]()

**Implementation Details:**
- **Client Metadata Resolution**: `getClientInfo()` inspects `x-forwarded-for`, `cf-ray`, `cf-ipcountry`, and `cf-asn` headers to construct a `ClientInfo` object for structured logging and request tagging [website/server/src/utils/clientInfo.ts:24-72]().
- **Cloud Monitoring Dashboard**: The configuration file `website/server/monitoring/dashboard.json` establishes a 12-column mosaic dashboard tracking request rates, instance counts, memory utilization percentiles, and OOM terminations [website/server/monitoring/dashboard.json:1-200](). Log-based metrics for Turnstile siteverify latencies and outcomes are managed via `gcloud logging metrics create` [website/server/monitoring/README.md:9-23]().

Sources: [website/server/src/utils/clientInfo.ts:1-72](), [website/server/monitoring/dashboard.json:1-200](), [website/server/monitoring/README.md:9-23]()

---

## Cloud Build and Run Configuration

Local simulation of the production cloud environment is supported via Docker Compose configurations.

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        TokenCounter["src/core/metrics/TokenCounter.ts::TokenCounter"]
        ComposeBundle["website/compose.bundle.yml"]
    end

    subgraph "Natural_Language_Space"
        LazyTokenCounting["Lazy BPE Token Encoding"]
        LocalProductionSimulation["Local Production Simulation Stack"]
    end

    TokenCounter -.->|Executes| LazyTokenCounting
    ComposeBundle -.->|Spawns| LocalProductionSimulation
```
Sources: [src/core/metrics/TokenCounter.ts:47-95](), [website/compose.bundle.yml:1-51]()

- **Token Counting Efficiency**: `TokenCounter` loads encoding rank data asynchronously using `resolveEncodingAsync` and relies on `gpt-tokenizer`'s pure JavaScript execution model, avoiding native binary compilation issues within Alpine containers [src/core/metrics/TokenCounter.ts:33-45](), [src/src/core/metrics/TokenCounter.ts:93-95]().
- **Local Simulation**: `website/compose.bundle.yml` orchestrates the client, server (running in bundled mode), Redis, and `serverless-redis-http` containers to validate Rolldown bundles and rate-limiting features locally [website/compose.bundle.yml:1-51]().

Sources: [src/core/metrics/TokenCounter.ts:33-95](), [website/compose.bundle.yml:1-51]()

---

## Deployment Summary

| Component | Implementation | File Reference |
| :--- | :--- | :--- |
| **Runtime Image** | Node.js 24 on Alpine Linux | [website/server/Dockerfile:26]() |
| **Bundler** | Rolldown (ESM bundles + Worker split) | [website/server/scripts/bundle.mjs:45-52]() |
| **Startup Optimization** | V8 Compile Cache (`NODE_COMPILE_CACHE`) | [website/server/Dockerfile:52-56](), [website/server/warmup.mjs:1-35]() |
| **WASM Distribution** | Bundled grammar assets in `dist-bundled/wasm` | [website/server/scripts/bundle.mjs:96-128]() |
| **Request Logging** | Cloud Trace Context + Winston | [website/server/src/middlewares/cloudLogger.ts:1-134]() |
| **Monitoring Dashboard** | Cloud Run operations mosaic layout | [website/server/monitoring/dashboard.json:1-200]() |

Sources: [website/server/Dockerfile:1-62](), [website/server/scripts/bundle.mjs:1-147](), [website/server/warmup.mjs:1-35](), [website/server/src/middlewares/cloudLogger.ts:1-134](), [website/server/monitoring/dashboard.json:1-200]()

---

# Page: Multi-language Documentation System

# Multi-language Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/website/normalizeJsonSchema.test.ts](tests/website/normalizeJsonSchema.test.ts)
- [website/client/.gitignore](website/client/.gitignore)
- [website/client/.vitepress/config.ts](website/client/.vitepress/config.ts)
- [website/client/.vitepress/config/configDe.ts](website/client/.vitepress/config/configDe.ts)
- [website/client/.vitepress/config/configEnUs.ts](website/client/.vitepress/config/configEnUs.ts)
- [website/client/.vitepress/config/configEs.ts](website/client/.vitepress/config/configEs.ts)
- [website/client/.vitepress/config/configFr.ts](website/client/.vitepress/config/configFr.ts)
- [website/client/.vitepress/config/configHi.ts](website/client/.vitepress/config/configHi.ts)
- [website/client/.vitepress/config/configId.ts](website/client/.vitepress/config/configId.ts)
- [website/client/.vitepress/config/configJa.ts](website/client/.vitepress/config/configJa.ts)
- [website/client/.vitepress/config/configKo.ts](website/client/.vitepress/config/configKo.ts)
- [website/client/.vitepress/config/configPtBr.ts](website/client/.vitepress/config/configPtBr.ts)
- [website/client/.vitepress/config/configShard.ts](website/client/.vitepress/config/configShard.ts)
- [website/client/.vitepress/config/configVi.ts](website/client/.vitepress/config/configVi.ts)
- [website/client/.vitepress/config/configZhCn.ts](website/client/.vitepress/config/configZhCn.ts)
- [website/client/.vitepress/config/configZhTw.ts](website/client/.vitepress/config/configZhTw.ts)
- [website/client/.vitepress/theme/custom.css](website/client/.vitepress/theme/custom.css)
- [website/client/.vitepress/theme/index.ts](website/client/.vitepress/theme/index.ts)
- [website/client/components/Home/TryItLoading.vue](website/client/components/Home/TryItLoading.vue)
- [website/client/components/NavBarGitHubStar.vue](website/client/components/NavBarGitHubStar.vue)
- [website/client/scripts/generateSchema.ts](website/client/scripts/generateSchema.ts)
- [website/client/scripts/normalizeJsonSchema.ts](website/client/scripts/normalizeJsonSchema.ts)
- [website/client/src/de/guide/sponsors.md](website/client/src/de/guide/sponsors.md)
- [website/client/src/en/guide/sponsors.md](website/client/src/en/guide/sponsors.md)
- [website/client/src/es/guide/sponsors.md](website/client/src/es/guide/sponsors.md)
- [website/client/src/fr/guide/sponsors.md](website/client/src/fr/guide/sponsors.md)
- [website/client/src/hi/guide/sponsors.md](website/client/src/hi/guide/sponsors.md)
- [website/client/src/id/guide/sponsors.md](website/client/src/id/guide/sponsors.md)
- [website/client/src/ja/guide/sponsors.md](website/client/src/ja/guide/sponsors.md)
- [website/client/src/ko/guide/sponsors.md](website/client/src/ko/guide/sponsors.md)
- [website/client/src/pt-br/guide/sponsors.md](website/client/src/pt-br/guide/sponsors.md)
- [website/client/src/public/schemas/1.10.2/schema.json](website/client/src/public/schemas/1.10.2/schema.json)
- [website/client/src/public/schemas/1.11.0/schema.json](website/client/src/public/schemas/1.11.0/schema.json)
- [website/client/src/public/schemas/1.13.1/schema.json](website/client/src/public/schemas/1.13.1/schema.json)
- [website/client/src/public/schemas/1.14.1/schema.json](website/client/src/public/schemas/1.14.1/schema.json)
- [website/client/src/public/schemas/1.16.0/schema.json](website/client/src/public/schemas/1.16.0/schema.json)
- [website/client/src/public/schemas/1.17.0/schema.json](website/client/src/public/schemas/1.17.0/schema.json)
- [website/client/src/public/schemas/1.7.0/schema.json](website/client/src/public/schemas/1.7.0/schema.json)
- [website/client/src/public/schemas/1.8.0/schema.json](website/client/src/public/schemas/1.8.0/schema.json)
- [website/client/src/public/schemas/latest/schema.json](website/client/src/public/schemas/latest/schema.json)
- [website/client/src/shared/sponsors-section.md](website/client/src/shared/sponsors-section.md)
- [website/client/src/vi/guide/sponsors.md](website/client/src/vi/guide/sponsors.md)
- [website/client/src/zh-cn/guide/sponsors.md](website/client/src/zh-cn/guide/sponsors.md)

</details>



The multi-language documentation system provides comprehensive documentation for Repomix across multiple languages using VitePress as the static site generator. This system manages content across 15 distinct locales: English, Japanese, Chinese (Simplified and Traditional), Korean, German, Portuguese, Spanish, French, Hindi, Indonesian, Russian, Vietnamese, Turkish, and Italian [website/client/.vitepress/config/configShard.ts:57-73]().

For information about the interactive Try-It interface and web-based processing features, see [Interactive Try-It Interface](#4.1). For server-side API details, see [Server-Side API](#4.2).

## VitePress Architecture and Configuration Sharding

The documentation system uses VitePress configured via a modular, sharded configuration system to manage the complexity of numerous locales. VitePress processes Markdown files in `website/client/src/` and outputs static HTML with client-side hydration.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SrcMD["MarkdownFiles \"website/client/src/{lang}/**/*.md\""]
        SponsorsMD["SponsorsMarkdown \"website/client/src/shared/sponsors-section.md\""]
    end

    subgraph "CodeEntitySpace"
        VPConfig["VitePressConfig \"website/client/.vitepress/config.ts\""]
        ConfigShard["ConfigShard \"website/client/.vitepress/config/configShard.ts\""]
        LangConfigs["LanguageConfig \"website/client/.vitepress/config/config{Lang}.ts\""]
        VitePressEngine["VitePressEngine \"vitepress build\""]
    end

    SrcMD --> VitePressEngine
    SponsorsMD --> VitePressEngine
    VPConfig --> VitePressEngine
    ConfigShard --> VPConfig
    LangConfigs --> VPConfig
    
    subgraph "OutputSpace"
        DistHTML["StaticOutput \"website/client/.vitepress/dist/*.html\""]
    end

    VitePressEngine --> DistHTML
```
Sources: [website/client/.vitepress/config/configShard.ts:1-146](), [website/client/.vitepress/config/configEnUs.ts:1-65](), [website/client/.vitepress/config/configJa.ts:1-63](), [website/client/.vitepress/config.ts:1-59]()

The configuration is partitioned into specific files to maintain separation of concerns:
- `configShard.ts`: Houses shared metadata, PWA settings, global search configurations, JSON-LD schema factories, and locale mapping dictionaries (`localeConfig`) [website/client/.vitepress/config/configShard.ts:19-183]().
- `config{Lang}.ts`: Defines language-specific navigation bars (`nav`) and sidebar menus (`sidebar`) (e.g., `configEnUs.ts`, `configJa.ts`, `configFr.ts`) [website/client/.vitepress/config/configEnUs.ts:3-65](), [website/client/.vitepress/config/configJa.ts:3-64](), [website/client/.vitepress/config/configFr.ts:3-69]().
- `config.ts`: The central entry point that imports all individual language configurations and merges them into the final VitePress configuration object via `defineConfig` [website/client/.vitepress/config.ts:1-59](). It also enforces production environment validation for Cloudflare deployment keys [website/client/.vitepress/config.ts:16-22]().

Sources: [website/client/.vitepress/config/configShard.ts:1-183](), [website/client/.vitepress/config/configEnUs.ts:1-65](), [website/client/.vitepress/config/configJa.ts:1-64](), [website/client/.vitepress/config.ts:1-59]()

## Multi-language Directory Structure and URL Resolution

Documentation content is organized under `website/client/src/` with subdirectories corresponding to each locale code. The system uses a rewrite strategy where the English (`en`) locale resides on disk at `en/` but is served directly from the site root, omitting the locale prefix in canonical URLs [website/client/.vitepress/config/configShard.ts:86-98]().

The `localeConfig` mapping table in `configShard.ts` defines all supported locales, their BCP-47 tags (`hreflang`), and OpenGraph locale strings (`og:locale`) [website/client/.vitepress/config/configShard.ts:57-73]().

| Language | Directory | Config Identifier | BCP-47 Tag | OpenGraph Locale |
|----------|-----------|-------------------|------------|------------------|
| English (Root) | `src/en/` | `root` [website/client/.vitepress/config.ts:43]() | `en` [website/client/.vitepress/config/configShard.ts:58]() | `en_US` [website/client/.vitepress/config/configShard.ts:58]() |
| Japanese | `src/ja/` | `ja` [website/client/.vitepress/config.ts:46]() | `ja` [website/client/.vitepress/config/configShard.ts:61]() | `ja_JP` [website/client/.vitepress/config/configShard.ts:61]() |
| Chinese (Simplified) | `src/zh-cn/` | `zh-cn` [website/client/.vitepress/config.ts:44]() | `zh-CN` [website/client/.vitepress/config/configShard.ts:59]() | `zh_CN` [website/client/.vitepress/config/configShard.ts:59]() |
| Portuguese (Brazil) | `src/pt-br/` | `pt-br` [website/client/.vitepress/config.ts:48]() | `pt-BR` [website/client/.vitepress/config/configShard.ts:63]() | `pt_BR` [website/client/.vitepress/config/configShard.ts:63]() |
| German | `src/de/` | `de` [website/client/.vitepress/config.ts:50]() | `de` [website/client/.vitepress/config/configShard.ts:65]() | `de_DE` [website/client/.vitepress/config/configShard.ts:65]() |
| French | `src/fr/` | `configFr` [website/client/.vitepress/config.ts:51]() | `fr` [website/client/.vitepress/config/configShard.ts:66]() | `fr_FR` [website/client/.vitepress/config/configShard.ts:66]() |
| Spanish | `src/es/` | `es` [website/client/.vitepress/config.ts:47]() | `es` [website/client/.vitepress/config/configShard.ts:60]() | `es_ES` [website/client/.vitepress/config/configShard.ts:60]() |
| Korean | `src/ko/` | `ko` [website/client/.vitepress/config.ts:49]() | `ko` [website/client/.vitepress/config/configShard.ts:62]() | `ko_KR` [website/client/.vitepress/config/configShard.ts:62]() |
| Hindi | `src/hi/` | `hi` [website/client/.vitepress/config.ts:53]() | `hi` [website/client/.vitepress/config/configShard.ts:68]() | `hi_IN` [website/client/.vitepress/config/configShard.ts:68]() |
| Indonesian | `src/id/` | `id` [website/client/.vitepress/config.ts:54]() | `id` [website/client/.vitepress/config/configShard.ts:69]() | `id_ID` [website/client/.vitepress/config/configShard.ts:69]() |
| Vietnamese | `src/vi/` | `vi` [website/client/.vitepress/config.ts:55]() | `vi` [website/client/.vitepress/config/configShard.ts:70]() | `vi_VN` [website/client/.vitepress/config/configShard.ts:70]() |
| Russian | `src/ru/` | `ru` [website/client/.vitepress/config.ts:56]() | `ru` [website/client/.vitepress/config/configShard.ts:71]() | `ru_RU` [website/client/.vitepress/config/configShard.ts:71]() |
| Turkish | `src/tr/` | `tr` [website/client/.vitepress/config.ts:57]() | `tr` [website/client/.vitepress/config/configShard.ts:72]() | `tr_TR` [website/client/.vitepress/config/configShard.ts:72]() |
| Italian | `src/it/` | `it` [website/client/.vitepress/config.ts:52]() | `it` [website/client/.vitepress/config/configShard.ts:67]() | `it_IT` [website/client/.vitepress/config/configShard.ts:67]() |
| Chinese (Traditional) | `src/zh-tw/` | `zh-tw` [website/client/.vitepress/config.ts:45]() | `zh-TW` [website/client/.vitepress/config/configShard.ts:60]() | `zh_TW` [website/client/.vitepress/config/configShard.ts:60]() |

Sources: [website/client/.vitepress/config/configShard.ts:57-73](), [website/client/.vitepress/config/configEnUs.ts:1-4](), [website/client/.vitepress/config/configJa.ts:1-4](), [website/client/.vitepress/config.ts:40-59]()

### Locale Resolution Functions

Inside `website/client/.vitepress/config/configShard.ts`, two core helper functions manage path resolution and URL generation:
- `resolvePageLocale(page: string)`: Iterates through `supportedLocales` to determine the active `Locale` and strips filename suffixes (`.md`, `index`) to yield the route-relative remainder [website/client/.vitepress/config/configShard.ts:90-98]().
- `buildLocaleUrl(locale: Locale, rest: string)`: Constructs absolute URLs combining `siteUrl`, an optional locale prefix (omitted for root English), and the page route [website/client/.vitepress/config/configShard.ts:100-106]().

Sources: [website/client/.vitepress/config/configShard.ts:79-106]()

Sources: [website/client/.vitepress/config/configShard.ts:57-106]()

## Navigation, Sidebar, and Localized Search

Each language configuration defines localized `nav` and `sidebar` structures. The standard sidebar organizes documentation into four sections:
1. **Introduction**: Getting Started, Installation, Basic Usage, Prompt Examples, Use Cases, FAQ [website/client/.vitepress/config/configEnUs.ts:18-26]().
2. **Guide**: Output Formats, Command Line Options, Watch Mode, Configuration, Custom Instructions, Remote Repositories, Comment Removal, Code Compression, Security [website/client/.vitepress/config/configEnUs.ts:29-39]().
3. **Advanced**: MCP Server, Claude Code Plugins, Agent Skills Generation, Repomix Explorer Skill, GitHub Actions, Library Usage, AI-Assisted Development Tips [website/client/.vitepress/config/configEnUs.ts:42-51]().
4. **Community**: Community Projects, Contributing, Sponsors, Privacy Policy [website/client/.vitepress/config/configEnUs.ts:54-60]().

Localized search providers are configured via language-specific objects like `configJaSearch` [website/client/.vitepress/config/configJa.ts:66-86]() and `configFrSearch` [website/client/.vitepress/config/configFr.ts:71-91](), translating modal UI elements (`buttonText`, `noResultsText`, `selectText`) for each language.

Sources: [website/client/.vitepress/config/configEnUs.ts:15-63](), [website/client/.vitepress/config/configJa.ts:66-86](), [website/client/.vitepress/config/configFr.ts:71-91]()

## SEO, Metadata, and Structured JSON-LD

Metadata generation is centralized in `createPageHead` within `website/client/.vitepress/config/configShard.ts` [website/client/.vitepress/config/configShard.ts:108-167]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PageMeta["PageMetadata \"title, description, pageData\""]
    end

    subgraph "CodeEntitySpace"
        CreateHead["createPageHead \"configShard.ts\""]
        ResolveLocale["resolvePageLocale \"configShard.ts\""]
        BuildUrl["buildLocaleUrl \"configShard.ts\""]
        JsonLdGen["jsonLdGenerator \"schema.org\""]
    end

    subgraph "OutputSpace"
        HeadTags["HeadTags \"HeadConfig[]\""]
        ArticleJsonLd["TechArticleJsonLd \"application/ld+json\""]
    end

    PageMeta --> CreateHead
    CreateHead --> ResolveLocale
    CreateHead --> BuildUrl
    CreateHead --> JsonLdGen
    JsonLdGen --> ArticleJsonLd
    CreateHead --> HeadTags
```
Sources: [website/client/.vitepress/config/configShard.ts:108-167]()

- **Canonical and Alternates**: Automatically emits `<link rel="canonical" href="...">`, localized `hreflang` alternates for every supported BCP-47 tag, an `x-default` fallback pointing to English, and `og:locale:alternate` meta tags [website/client/.vitepress/config/configShard.ts:117-146]().
- **JSON-LD Schema**: For documentation pages, `createPageHead` injects a `TechArticle` schema block linked to a global `WebSite` node via `@id` (`https://repomix.com#website`) to prevent entity duplication in search engines [website/client/.vitepress/config/configShard.ts:27-30](), [website/client/.vitepress/config/configShard.ts:151-164]().

Sources: [website/client/.vitepress/config/configShard.ts:27-30](), [website/client/.vitepress/config/configShard.ts:108-167]()

## Sponsors Section and Theme Customization

Branding, styling, and sponsor displays are integrated across the documentation and web client:
- **Shared Sponsors Component**: Located at `website/client/src/shared/sponsors-section.md`, this Markdown shard renders featured sponsors (Warp and CodeRabbit) via jsDelivr CDN links and image assets, along with GitHub sponsors [website/client/src/shared/sponsors-section.md:1-46]().
- **Loading State Sponsorship**: The Vue component `TryItLoading.vue` embeds sponsor messaging and logos during repository packing stages [website/client/components/Home/TryItLoading.vue:37-53]().
- **Custom Styles**: `website/client/.vitepress/theme/custom.css` defines brand colors (`--vp-c-brand-1`, `#f97316`), hero gradients, and navigation bar ordering rules [website/client/.vitepress/theme/custom.css:1-43]().

Sources: [website/client/src/shared/sponsors-section.md:1-46](), [website/client/components/Home/TryItLoading.vue:37-53](), [website/client/.vitepress/theme/custom.css:1-43]()

## JSON Schema Publishing Pipeline

The documentation publishing pipeline includes automated generation of JSON configuration schemas derived from the core Valibot definitions [website/client/scripts/generateSchema.ts:1-49]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ValibotSchema["repomixConfigFileSchema \"src/config/configSchema.js\""]
        ToJsonSchema["toJsonSchema \"@valibot/to-json-schema\""]
        NormalizeSchema["normalizeObjectNode \"normalizeJsonSchema.ts\""]
        GenerateScript["generateSchema \"generateSchema.ts\""]
    end

    subgraph "OutputSpace"
        VersionedSchema["VersionedSchemaPath \"schemas/{version}/schema.json\""]
        LatestSchema["LatestSchemaPath \"schemas/latest/schema.json\""]
    end

    ValibotSchema --> ToJsonSchema
    ToJsonSchema --> NormalizeSchema
    NormalizeSchema --> GenerateScript
    GenerateScript --> VersionedSchema
    GenerateScript --> LatestSchema
```
Sources: [website/client/scripts/generateSchema.ts:1-49](), [website/client/src/public/schemas/latest/schema.json:1-232]()

The `generateSchema.ts` script reads the package version, converts the Valibot configuration schema (`repomixConfigFileSchema`) to Draft-07 JSON Schema format, normalizes object nodes, and writes the output to both versioned directories (`website/client/src/public/schemas/{version}/schema.json`) and a `latest/` symlink alias (`website/client/src/public/schemas/latest/schema.json`) [website/client/scripts/generateSchema.ts:14-46](), [website/client/src/public/schemas/latest/schema.json:1-232]().

Sources: [website/client/scripts/generateSchema.ts:1-49](), [website/client/src/public/schemas/latest/schema.json:1-232]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/.gitignore](browser/.gitignore)
- [browser/README.md](browser/README.md)
- [browser/entrypoints/background.ts](browser/entrypoints/background.ts)
- [browser/entrypoints/content.ts](browser/entrypoints/content.ts)
- [browser/entrypoints/styles.css](browser/entrypoints/styles.css)
- [browser/public/_locales/de/detailed-description.txt](browser/public/_locales/de/detailed-description.txt)
- [browser/public/_locales/de/messages.json](browser/public/_locales/de/messages.json)
- [browser/public/_locales/en/detailed-description.txt](browser/public/_locales/en/detailed-description.txt)
- [browser/tests/repomix-integration.test.ts](browser/tests/repomix-integration.test.ts)
- [browser/utils/github-navigation.ts](browser/utils/github-navigation.ts)
- [browser/wxt.config.ts](browser/wxt.config.ts)

</details>



This page documents the Repomix browser extension: its high-level purpose, core architecture, and security model. The extension is a sub-project located in the `browser/` directory of the monorepo, maintaining its own dependency tree and build lifecycle separate from the core CLI and website.

As a parent page, this document provides an architectural overview. For deep technical details, refer to the following child pages:
- [Extension Architecture and Build](#5.1) — Detail the WXT framework setup, entrypoints (`browser/entrypoints/background.ts`, `browser/entrypoints/content.ts`), multi-browser build targets, TypeScript config, and the GitHub integration mechanism (`findNavigationContainer`).
- [Extension Localization and Assets](#5.2) — Describe the multi-locale message files (`browser/public/_locales/`), promotional assets, and icon generation for the browser extension.

Sources: `[browser/README.md:1-80]`, `[browser/wxt.config.ts:1-47]()`

---

## Overview

The Repomix browser extension enhances the GitHub user experience by injecting a **"Repomix" button into repository headers**. This button provides a one-click redirect to the Repomix web platform (`https://repomix.com`), automatically encoding and passing the target repository URL (`url`) for immediate packing. It is built using the [WXT (Web Extension Toolkit)](https://wxt.dev/) and targets Manifest V3 for modern browser compliance across multiple engines.

**Key Specifications:**

| Property | Value |
|---|---|
| Location | `browser/` |
| Framework | `WXT` |
| Language | TypeScript (`esnext`) |
| Supported Browsers | Chrome, Firefox, Edge |
| Manifest Version | `MV3` |
| Node Requirement | `>=22` |

Sources: `[browser/README.md:21-21]`, `[browser/wxt.config.ts:5-43]()`

---

## Architecture and Data Flow

The extension utilizes a standard Web Extension architecture managed via WXT. It relies on `browser/entrypoints/content.ts` for DOM manipulation on GitHub and `browser/entrypoints/background.ts` for extension-wide tab orchestration and script injection.

### System Component Diagram

```mermaid
graph TD
    subgraph "GitHub_Page_Context"
        GHDOM["GitHub DOM"]
        CS["content.ts<br/>(browser/entrypoints/content.ts)"]
        BTN["Repomix Button<br/>(createRepomixButton)"]
        CSS["Styles<br/>(browser/entrypoints/styles.css)"]
    end

    subgraph "Extension_Environment"
        BS["background.ts<br/>(browser/entrypoints/background.ts)"]
        WXT_C["wxt.config.ts<br/>(browser/wxt.config.ts)"]
    end

    subgraph "External"
        WEB["Repomix Website<br/>(REPOMIX_BASE_URL)"]
    end

    CS -- "Matches github.com/*" --> GHDOM
    CS -- "Injects" --> BTN
    BTN -- "Applies" --> CSS
    BTN -- "User Click" --> CS
    CS -- "extractRepositoryInfo" --> CS
    CS -- "Redirects" --> WEB
    BS -- "injectContentToTab" --> CS
    WXT_C -- "Configures Manifest" --> BS
```
Sources: `[browser/entrypoints/content.ts:151-163]`, `[browser/entrypoints/background.ts:1-56]`, `[browser/wxt.config.ts:1-47]()`

### Logic Flow: Repository Redirect

The extension identifies the active repository by evaluating `window.location.pathname` and dynamically constructing a target redirection payload for the web platform. For implementation specifics, see [Extension Architecture and Build](#5.1).

```mermaid
sequenceDiagram
    participant U as "User"
    participant G as "GitHub Page"
    participant C as "content.ts (initRepomixIntegration)"
    participant R as "Repomix Web (https://repomix.com)"

    U->>G: "Navigate to /owner/repo"
    Note over C: "findNavigationContainer (ul[data-testid='repo-header-actions'] or ul.pagehead-actions)"
    C->>G: "addRepomixButton (Prepend to container)"
    U->>C: "Click Button"
    Note over C: "extractRepositoryInfo parsing window.location"
    C->>R: "Redirect to repomix.com/?repo=..."
```
Sources: `[browser/entrypoints/content.ts:59-74]`, `[browser/entrypoints/content.ts:102-117]`, `[browser/utils/github-navigation.ts:4-8]()`

---

## Implementation Details

The extension code is modularized into dedicated entrypoints and utility modules.
- **Background Orchestration**: Handled by `browser/entrypoints/background.ts` via `defineBackground`, managing tab query loops and runtime script insertion. `[browser/entrypoints/background.ts:1-56]()`
- **Content Integration**: Handled by `browser/entrypoints/content.ts` via `defineContentScript`, containing DOM mutation observers (`observePageChanges`) and button injectors (`addRepomixButton`). `[browser/entrypoints/content.ts:125-163]()`
- **Header Selection**: The utility `browser/utils/github-navigation.ts` resolves legacy and React-based GitHub DOM hierarchies (`findNavigationContainer`). `[browser/utils/github-navigation.ts:4-8]()`

For full details on WXT setup and build configurations, see [Extension Architecture and Build](#5.1).

Sources: `[browser/entrypoints/content.ts:1-163]`, `[browser/entrypoints/background.ts:1-56]`, `[browser/utils/github-navigation.ts:1-8]()`

---

## Build System and Asset Pipeline

Building and packaging the browser extension relies on WXT tasks defined in `browser/README.md`.
- **Cross-Browser Targets**: Supports building distinct extension artifacts for Chrome, Firefox, and Edge via `package.json` scripts. `[browser/README.md:34-41]()`
- **Localization & Assets**: Multi-locale message structures (`_locales/`) and icon generation pipelines supply branding resources. `[browser/wxt.config.ts:11-19]()`, `[browser/public/_locales/en/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/messages.json:1-10]()`

For detailed instructions on asset compilation, localization strings, and packaging pipelines, see [Extension Localization and Assets](#5.2).

Sources: `[browser/README.md:27-54]`, `[browser/wxt.config.ts:1-47]()`, `[browser/public/_locales/en/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/messages.json:1-10]()`

---

## Privacy and Security

- **Manifest V3**: Complies with modern browser security policies, employing `chrome.scripting` APIs for controlled injection. `[browser/entrypoints/background.ts:28-40]`, `[browser/README.md:68-68]`
- **Host Permissions**: Restricted strictly to `https://github.com/*` matching patterns to adhere to the principle of least privilege. `[browser/wxt.config.ts:22-22]`, `[browser/entrypoints/content.ts:152-152]`
- **Zero Data Collection**: The extension runs locally without telemetry or tracking, functioning purely as a navigation utility forwarding users to the primary web interface. `[browser/entrypoints/content.ts:108-108]`, `[browser/README.md:75-79]`

Sources: `[browser/wxt.config.ts:21-22]`, `[browser/entrypoints/content.ts:151-163]`, `[browser/README.md:75-79]()`

---

# Page: Extension Architecture and Build

# Extension Architecture and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/.gitignore](browser/.gitignore)
- [browser/README.md](browser/README.md)
- [browser/entrypoints/background.ts](browser/entrypoints/background.ts)
- [browser/entrypoints/content.ts](browser/entrypoints/content.ts)
- [browser/entrypoints/styles.css](browser/entrypoints/styles.css)
- [browser/public/_locales/de/detailed-description.txt](browser/public/_locales/de/detailed-description.txt)
- [browser/public/_locales/de/messages.json](browser/public/_locales/de/messages.json)
- [browser/public/_locales/en/detailed-description.txt](browser/public/_locales/en/detailed-description.txt)
- [browser/tests/repomix-integration.test.ts](browser/tests/repomix-integration.test.ts)
- [browser/tsconfig.json](browser/tsconfig.json)
- [browser/types.d.ts](browser/types.d.ts)
- [browser/utils/github-navigation.ts](browser/utils/github-navigation.ts)
- [browser/wxt.config.ts](browser/wxt.config.ts)

</details>



The Repomix browser extension provides a seamless bridge between GitHub's web interface and the Repomix web platform. It is designed as a lightweight tool that injects a "Repomix" button into GitHub repository headers, allowing users to pack a repository for AI consumption with a single click [browser/README.md:7-9]().

Sources: [browser/README.md:1-79]()

---

## WXT Framework and Multi-Browser Build

The extension is built using the **WXT (Web Extension Toolbox)** framework [browser/wxt.config.ts:1-4](). WXT abstracts the complexities of Manifest V3 and provides a unified development experience for multiple browser targets including Chrome, Firefox, and Edge [browser/README.md:10-10](). TypeScript compilation is configured via `browser/tsconfig.json` which extends WXT's generated config [browser/tsconfig.json:1-16](). Custom type declarations for WXT global functions and definitions reside in `browser/types.d.ts` [browser/types.d.ts:1-17]().

### Build Targets and Commands
The build system supports different browsers through npm scripts that invoke the WXT CLI [browser/README.md:35-41]().

| Browser | Build Command | Output Directory |
| :--- | :--- | :--- |
| **Chrome** | `npm run build chrome` | `dist/chrome` [browser/README.md:51-51]() |
| **Firefox** | `npm run build firefox` | `dist/firefox` [browser/README.md:52-52]() |
| **Edge** | `npm run build edge` | `dist/edge` [browser/README.md:53-53]() |
| **All** | `npm run build-all` | `dist/*` [browser/README.md:48-48]() |

### Configuration and Manifest
The extension configuration is managed via `browser/wxt.config.ts` [browser/wxt.config.ts:4-47](). Key manifest settings include:
*   **Permissions**: Requests `scripting` for script injection and `host_permissions` for `https://github.com/*` [browser/wxt.config.ts:21-22]().
*   **Web Accessible Resources**: Icons are made accessible to GitHub pages to allow the injected button to display the Repomix logo [browser/wxt.config.ts:23-36]().
*   **Browser Specific Settings**: Includes Gecko (Firefox) specific IDs and version requirements [browser/wxt.config.ts:37-42]().

Title: "WXT Build Pipeline and Asset Mapping"
```mermaid
graph LR
    subgraph "Source_Space"
        BackgroundSource["browser/entrypoints/background.ts"]
        ContentSource["browser/entrypoints/content.ts"]
        NavUtil["browser/utils/github-navigation.ts"]
        Config["browser/wxt.config.ts"]
    end

    subgraph "WXT_Build_Process"
        WXT_Build_Engine["WXT_Build_Engine"]
    end

    subgraph "Distribution_Space"
        Manifest["manifest.json"]
        BackgroundJS["background.js"]
        ContentJS["content.js"]
        StylesCSS["styles.css"]
    end

    BackgroundSource --> WXT_Build_Engine
    ContentSource --> WXT_Build_Engine
    NavUtil --> ContentSource
    Config --> WXT_Build_Engine
    
    WXT_Build_Engine --> Manifest
    WXT_Build_Engine --> BackgroundJS
    WXT_Build_Engine --> ContentJS
    WXT_Build_Engine --> StylesCSS
```
Sources: [browser/wxt.config.ts:1-47](), [browser/tsconfig.json:1-16](), [browser/types.d.ts:1-17](), [browser/README.md:10-53]()

---

## Extension Entrypoints

The extension architecture is divided into primary entrypoints managed by WXT: the Background Script (`browser/entrypoints/background.ts`) and the Content Script (`browser/entrypoints/content.ts`).

### Background Script (`background.ts`)
The background script handles tab updates and ensures the content script is injected even during manual navigation or tab refreshes [browser/entrypoints/background.ts:1-56]().

*   **`injectContentToTab`**: A function that validates if a tab is a GitHub URL and is not discarded before using `chrome.scripting` to insert CSS and execute the content script [browser/entrypoints/background.ts:2-44]().
*   **Tab Query**: On initialization, it queries all open tabs using `chrome.tabs.query` to apply the injection to existing GitHub pages [browser/entrypoints/background.ts:47-55]().

### Content Script (`content.ts`)
The content script is the primary integration point that manipulates the GitHub DOM. It is defined using `defineContentScript` with `runAt: 'document_start'` to minimize UI flickering [browser/entrypoints/content.ts:151-163]().

*   **Initialization**: The `main()` function waits for `DOMContentLoaded` or runs immediately if the DOM is already ready, calling `initRepomixIntegration()` [browser/entrypoints/content.ts:155-162]().
*   **State Management**: It uses `isRepomixButtonAlreadyExists()` to prevent duplicate button injection during GitHub's dynamic page transitions [browser/entrypoints/content.ts:24-26](). Styles are imported directly via `./styles.css` [browser/entrypoints/content.ts:2-2]() and defined in `browser/entrypoints/styles.css` [browser/entrypoints/styles.css:1-14]().

Title: "Extension Component Interaction"
```mermaid
graph TD
    subgraph "Browser_Extension_Context"
        WXT_Framework["WXT_Framework"] --> Background["browser/entrypoints/background.ts"]
        WXT_Framework --> Content["browser/entrypoints/content.ts"]
    end

    subgraph "GitHub_Web_Page"
        DOM_Tree["DOM_Tree"]
        Repomix_Button["Repomix_Button_.repomix-button"]
    end

    subgraph "External"
        Repomix_Com["repomix.com"]
    end

    Background -->|"chrome.scripting.executeScript"| Content
    Content -->|"initRepomixIntegration()"| AddButton["addRepomixButton()"]
    AddButton -->|"findNavigationContainer()"| DOM_Tree
    AddButton -->|"createRepomixButton()"| Repomix_Button
    Repomix_Button -->|"Append_to_Header"| DOM_Tree
    Repomix_Button -->|"Redirect_with_URL_param"| Repomix_Com
    Content -->|"observePageChanges()"| Observer["MutationObserver"]
    Observer -->|"Re-trigger"| AddButton
```
Sources: [browser/entrypoints/content.ts:24-163](), [browser/entrypoints/background.ts:1-56](), [browser/entrypoints/styles.css:1-14](), [browser/wxt.config.ts:1-47]()

---

## GitHub Integration Mechanism

The integration relies on detecting repository context and finding the correct DOM injection point.

### 1. Repository Context Extraction
*   **`isRepositoryPage`**: Filters out non-repository pages (like user profiles or organization pages) by checking the path structure [browser/entrypoints/content.ts:76-80]().
*   **`extractRepositoryInfo`**: Uses regex `^\/([^/]+)\/([^/]+)` on `window.location.pathname` to capture the `owner` and `repo` names [browser/entrypoints/content.ts:59-74]().

### 2. Navigation Container Discovery
GitHub frequently updates its UI, requiring a robust selector mechanism. The `findNavigationContainer` utility handles this by checking for two specific selectors [browser/utils/github-navigation.ts:4-8]():
1.  `ul[data-testid="repo-header-actions"]`: The modern React-based header [browser/utils/github-navigation.ts:6-6]().
2.  `ul.pagehead-actions`: The legacy repository header [browser/utils/github-navigation.ts:6-6]().

### 3. Dynamic Navigation Handling
GitHub uses Turbo/PJAX for navigation, meaning full page reloads often don't occur.
*   **MutationObserver**: The `observePageChanges` function monitors `document.body` for child list changes to re-inject the button when the UI updates [browser/entrypoints/content.ts:127-134]().
*   **Popstate Listener**: Listens for back/forward navigation (`popstate`) to ensure the button persists [browser/entrypoints/content.ts:137-140]().

Sources: [browser/entrypoints/content.ts:59-140](), [browser/utils/github-navigation.ts:1-8](), [browser/wxt.config.ts:1-47]()

---

## Quality Assurance and Testing

The extension includes a testing suite using Vitest (`browser/tests/repomix-integration.test.ts`) to ensure integration logic remains functional as GitHub changes its UI.

### Unit Testing
The integration test suite verifies core helper logic:
*   **URL Parsing**: Verifies `extractRepositoryInfo` correctly parses the owner and repo from the URL [browser/tests/repomix-integration.test.ts:24-35]().
*   **URL Construction**: Ensures the redirect URL to `repomix.com` is correctly encoded [browser/tests/repomix-integration.test.ts:37-42]().
*   **Container Detection**: Mocks the DOM to verify `findNavigationContainer` identifies both legacy (`ul.pagehead-actions`) and React-based (`ul[data-testid="repo-header-actions"]`) GitHub headers [browser/tests/repomix-integration.test.ts:44-69]().

### Development Workflow
*   **Icon Generation**: The `npm run generate-icons` command creates the multi-size icon set required by the manifest [browser/README.md:31-32]().
*   **Dev Mode**: Developers can run `npm run dev chrome` or `npm run dev firefox` to start a development server with hot-module reloading (HMR) for the extension [browser/README.md:35-39]().

Sources: [browser/tests/repomix-integration.test.ts:1-70](), [browser/README.md:31-39]()

---

# Page: Extension Localization and Assets

# Extension Localization and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/.gitignore](browser/.gitignore)
- [browser/README.md](browser/README.md)
- [browser/entrypoints/background.ts](browser/entrypoints/background.ts)
- [browser/entrypoints/content.ts](browser/entrypoints/content.ts)
- [browser/entrypoints/styles.css](browser/entrypoints/styles.css)
- [browser/package-lock.json](browser/package-lock.json)
- [browser/package.json](browser/package.json)
- [browser/public/_locales/de/detailed-description.txt](browser/public/_locales/de/detailed-description.txt)
- [browser/public/_locales/de/messages.json](browser/public/_locales/de/messages.json)
- [browser/public/_locales/en/detailed-description.txt](browser/public/_locales/en/detailed-description.txt)
- [browser/tests/repomix-integration.test.ts](browser/tests/repomix-integration.test.ts)
- [browser/utils/github-navigation.ts](browser/utils/github-navigation.ts)
- [browser/wxt.config.ts](browser/wxt.config.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/client/package-lock.json](website/client/package-lock.json)
- [website/client/package.json](website/client/package.json)
- [website/server/package-lock.json](website/server/package-lock.json)
- [website/server/package.json](website/server/package.json)

</details>



This page details the implementation of localization for the Repomix browser extension, covering how multi-locale message files are structured and consumed. It also describes the management of promotional assets and the process for generating and handling various icon dimensions across target browsers.

Sources: [browser/README.md:1-79]()

## Localization with Message Files

The Repomix browser extension utilizes the standard WebExtension internationalization (i18n) API, relying on JSON message files stored within the `browser/public/_locales/` directory. Each supported locale features a subdirectory containing a `messages.json` file.

The `messages.json` file defines key-value maps where keys serve as identifiers and values contain a `message` property alongside an optional `description` for context. For instance, the German locale (`de`) defines messages for the application description and tooltip actions:

```json
{
  "appDescription": {
    "message": "Fügt eine Schaltfläche hinzu, um schnell von GitHub-Repositories auf Repomix zuzugreifen",
    "description": "The description of the extension"
  },
  "openWithRepomix": {
    "message": "Mit Repomix öffnen",
    "description": "Button tooltip text for opening repository with Repomix"
  }
}
```
[browser/public/_locales/de/messages.json:1-10]()

These localization keys integrate directly into the WXT build configuration via manifest placeholders like `__MSG_appDescription__` in `browser/wxt.config.ts` [browser/wxt.config.ts:5-10](), or programmatically in content scripts via `chrome.i18n.getMessage('openWithRepomix')` [browser/entrypoints/content.ts:31-36]().

### Localization Data Flow

**Diagram: Localization Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        L_EN["browser/public/_locales/en/messages.json"]
        L_DE["browser/public/_locales/de/messages.json"]
    end

    subgraph "Code_Entity_Space"
        WXT_CONFIG["browser/wxt.config.ts"]
        DEFINE_CS["defineContentScript (browser/entrypoints/content.ts)"]
        CREATE_REPOMIX_BUTTON["createRepomixButton (browser/entrypoints/content.ts)"]
    end

    L_EN -- "provides 'appDescription'" --> WXT_CONFIG
    L_DE -- "provides 'appDescription'" --> WXT_CONFIG

    L_EN -- "provides 'openWithRepomix'" --> CREATE_REPOMIX_BUTTON
    L_DE -- "provides 'openWithRepomix'" --> CREATE_REPOMIX_BUTTON

    WXT_CONFIG -- "sets manifest.description" --> EXT_MANIFEST[("Extension Manifest")]
    CREATE_REPOMIX_BUTTON -- "calls chrome.i18n.getMessage('openWithRepomix')" --> BUTTON_TITLE["button.title"]
    BUTTON_TITLE -- "sets tooltip" --> GITHUB_DOM_ELEMENT[("GitHub DOM Element")]

    EXT_MANIFEST -- "uses default_locale 'en'" --> BROWSER_STORE[("Browser Extension Store")]
    GITHUB_DOM_ELEMENT -- "displays localized tooltip" --> END_USER[("End User")]
```
Sources: [browser/wxt.config.ts:5-10](), [browser/entrypoints/content.ts:31-36](), [browser/public/_locales/de/messages.json:1-10]()

---

## Promotional Assets

Promotional and descriptive metadata for distribution platforms (e.g., Chrome Web Store, Firefox Add-ons) are localized similarly inside the `_locales` directory using `detailed-description.txt` files [browser/public/_locales/en/detailed-description.txt:1-24]() [browser/public/_locales/de/detailed-description.txt:1-24](). These files outline the extension's feature set—such as one-click repository access to Repomix—in plain text format.

Build targets and distribution workflows are managed via WXT scripts documented in `browser/README.md` [browser/README.md:44-54]().

Sources: [browser/public/_locales/en/detailed-description.txt:1-24](), [browser/public/_locales/de/detailed-description.txt:1-24](), [browser/README.md:44-54]()

---

## Icon Generation and Management

The extension requires multiple icon dimensions for toolbars, extension management screens, and store listings. These are declared in the WXT configuration file (`browser/wxt.config.ts`) under the `icons` manifest property [browser/wxt.config.ts:11-19](). 

The following icon dimensions are supported and bundled:
- `16`, `19`, `32`, `38`, `48`, `64`, `128` pixels [browser/wxt.config.ts:11-19]()

Icon assets are generated using the command `npm run generate-icons` as outlined in `browser/README.md` [browser/README.md:31-32]().

### Icon Usage in Content Scripts

Content scripts resolve these image assets dynamically at runtime using `chrome.runtime.getURL(DEFAULT_ICON_PATH)` where `DEFAULT_ICON_PATH` points to `images/icon-64.png` [browser/entrypoints/content.ts:21-44](). To allow GitHub pages to render these resources securely, they are explicitly registered under `web_accessible_resources` in `browser/wxt.config.ts` [browser/wxt.config.ts:23-36]().

| Component | Code Entity / File Path | Role |
| :--- | :--- | :--- |
| **Default Icon** | `DEFAULT_ICON_PATH` | Resolves to `images/icon-64.png` [browser/entrypoints/content.ts:21-21](). |
| **Manifest Icons** | `browser/wxt.config.ts` | Maps specific dimensions to extension UI states [browser/wxt.config.ts:11-19](). |
| **Web Accessible** | `web_accessible_resources` | Grants GitHub access to load bundled icons [browser/wxt.config.ts:23-36](). |
| **DOM Injection** | `createRepomixButton` | Constructs the `<img>` element with the resolved URL [browser/entrypoints/content.ts:44-45](). |

Sources: [browser/wxt.config.ts:11-36](), [browser/entrypoints/content.ts:21-45]()

### Icon Generation and Usage Pipeline

**Diagram: Icon Generation and Usage**
```mermaid
graph TD
    subgraph "Source_Assets"
        SOURCE_ICON["source-icon.png"]
    end

    subgraph "Generation_Process"
        GENERATE_ICONS_SCRIPT["generate-icons.ts"]
        NPM_RUN_GENERATE_ICONS["npm run generate-icons (browser/README.md)"]
    end

    subgraph "Code_Entities"
        WXT_CONFIG["browser/wxt.config.ts"]
        CONTENT_SCRIPT["browser/entrypoints/content.ts"]
        BACKGROUND_SCRIPT["browser/entrypoints/background.ts"]
    end

    SOURCE_ICON -- "processed by" --> GENERATE_ICONS_SCRIPT
    GENERATE_ICONS_SCRIPT -- "executed via" --> NPM_RUN_GENERATE_ICONS
    NPM_RUN_GENERATE_ICONS -- "outputs" --> PUBLIC_IMAGES["browser/public/images/icon-*.png"]
    
    PUBLIC_IMAGES -- "manifest.icons" --> WXT_CONFIG
    PUBLIC_IMAGES -- "manifest.web_accessible_resources" --> WXT_CONFIG
    
    PUBLIC_IMAGES -- "chrome.runtime.getURL(DEFAULT_ICON_PATH)" --> CONTENT_SCRIPT
    CONTENT_SCRIPT -- "injects into" --> GITHUB_UI[("GitHub UI")]
    
    WXT_CONFIG -- "builds" --> DIST_MANIFEST["dist/chrome/manifest.json"]
```
Sources: [browser/README.md:31-32](), [browser/wxt.config.ts:11-36](), [browser/entrypoints/content.ts:21-45]()

---

# Page: GitHub Action

# GitHub Action

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/repomix/action.yml](.github/actions/repomix/action.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci-quality.yml](.github/workflows/ci-quality.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude-issue-similar.yml](.github/workflows/claude-issue-similar.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pack-repository.yml](.github/workflows/pack-repository.yml)
- [.github/workflows/perf-benchmark-history.yml](.github/workflows/perf-benchmark-history.yml)
- [.github/workflows/perf-benchmark.yml](.github/workflows/perf-benchmark.yml)
- [.github/workflows/pinact.yml](.github/workflows/pinact.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/test-action.yml](.github/workflows/test-action.yml)

</details>



This page covers the official Repomix GitHub Action wrapper, located at `.github/actions/repomix/action.yml`. It provides a high-level overview of the action's purpose, configuration inputs, execution lifecycle, artifact handling, and CI/CD workflow integration.

As a parent page, this document outlines core concepts. For a complete catalog of all input parameters and outputs, see [Action Inputs and Outputs](#6.1). For concrete, copy-pasteable CI/CD workflow examples ranging from minimal setups to advanced release pipelines, see [Action Usage Examples](#6.2).

---

## Overview

The Repomix GitHub Action is a **composite action** that automates installing the `repomix` npm package and executing it against a target repository or subdirectory during a workflow run. The resulting output is a unified package file tailored for Large Language Model (LLM) consumption.

The action is defined as a composite action (`runs.using: "composite"`), executing a predictable sequence of bash steps rather than running inside a container or standalone Node script.

### Composite Action Execution Architecture
```mermaid
flowchart TD
    WorkflowJob["WorkflowJob"] --> Action["ActionYmlCompositeAction"]
    Action --> SetupNode["SetupNodeAndDependencies"]
    SetupNode --> InstallRepomix["InstallGlobalRepomix"]
    InstallRepomix --> ExecuteCli["ExecuteRepomixCliWithOptions"]
    ExecuteCli --> SurfaceOutput["SurfaceOutputFileViaGithubOutput"]
```
Sources: [.github/workflows/pack-repository.yml:14-26]()

---

## Action Inputs and Outputs

The action accepts several optional inputs to customize directory selection, glob patterns, compression, output styling, and additional CLI flags. It exposes an `output_file` property indicating the path of the generated bundle.

For a complete reference table of all parameters (including `directories`, `include`, `ignore`, `output`, `style`, `compress`, `additional-args`, `repomix-version`, and `node-version`) along with validation rules and usage examples, see [Action Inputs and Outputs](#6.1).

Sources: [.github/workflows/pack-repository.yml:22-26]()

---

## Execution Pipeline

The composite action runs through a series of shell steps to prepare the environment and invoke the `repomix` command safely:

1. **Setup Node.js**: Provisions the requested Node runtime (defaults to version `24`) using `actions/setup-node`.
2. **Install Dependencies**: Conditionally runs `npm install` if a `package.json` file is present in the workspace, ensuring local configuration files can resolve dependencies properly.
3. **Install Repomix**: Globally installs the specified `repomix` version from npm.
4. **Run Repomix**: Parses inputs into a safe bash array and executes the CLI to generate the bundle.
5. **Set Output**: Writes the output path to `$GITHUB_OUTPUT` for downstream steps.

### Action Execution Sequence
```mermaid
sequenceDiagram
    participant GH as "GithubActionsRunner"
    participant Action as "ActionYmlCompositeAction"
    participant NPM as "NpmRegistry"
    participant CLI as "RepomixCli"

    GH->>+Action: "ExecuteStep"
    Action->>+NPM: "NpmInstallGlobalRepomix"
    NPM-->>-Action: "PackageInstalled"
    Action->>+CLI: "RepomixCliArgsArray"
    CLI-->>-Action: "PackedFileCreated"
    Action-->>-GH: "SetsOutputFile"
```
Sources: [.github/workflows/pack-repository.yml:14-32]()

---

## Artifact Handling and Workflows

Once Repomix generates the packed file, CI/CD workflows commonly upload it as an artifact using `actions/upload-artifact` so it can be retrieved for external code review, auditing, or automated AI ingestion. An example of this can be seen in the `pack-repository.yml` workflow, which uploads the `repomix-output.xml` artifact [.github/workflows/pack-repository.yml:27-32]().

For complete workflow configurations covering minimal, basic, full, and matrix-based integration patterns (including artifact retention policies), see [Action Usage Examples](#6.2).

Sources: [.github/workflows/pack-repository.yml:14-32]()

---

# Page: Action Inputs and Outputs

# Action Inputs and Outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/repomix/action.yml](.github/actions/repomix/action.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci-quality.yml](.github/workflows/ci-quality.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude-issue-similar.yml](.github/workflows/claude-issue-similar.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pack-repository.yml](.github/workflows/pack-repository.yml)
- [.github/workflows/perf-benchmark-history.yml](.github/workflows/perf-benchmark-history.yml)
- [.github/workflows/perf-benchmark.yml](.github/workflows/perf-benchmark.yml)
- [.github/workflows/pinact.yml](.github/workflows/pinact.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/test-action.yml](.github/workflows/test-action.yml)
- [website/client/src/de/guide/github-actions.md](website/client/src/de/guide/github-actions.md)
- [website/client/src/en/guide/github-actions.md](website/client/src/en/guide/github-actions.md)
- [website/client/src/es/guide/github-actions.md](website/client/src/es/guide/github-actions.md)
- [website/client/src/fr/guide/github-actions.md](website/client/src/fr/guide/github-actions.md)
- [website/client/src/ja/guide/github-actions.md](website/client/src/ja/guide/github-actions.md)
- [website/client/src/ko/guide/github-actions.md](website/client/src/ko/guide/github-actions.md)
- [website/client/src/pt-br/guide/github-actions.md](website/client/src/pt-br/guide/github-actions.md)
- [website/client/src/zh-cn/guide/github-actions.md](website/client/src/zh-cn/guide/github-actions.md)
- [website/client/src/zh-tw/guide/github-actions.md](website/client/src/zh-tw/guide/github-actions.md)

</details>



This page details the input parameters and output definitions of the Repomix GitHub Action wrapper. The GitHub Action provides an automated way to integrate Repomix into CI/CD pipelines for codebase packaging, analysis, and preparation for Large Language Models (LLMs).

## GitHub Action Inputs

The Repomix GitHub Action [`.github/actions/repomix/action.yml:1-118`]() exposes several input parameters that map directly to underlying CLI options and environment settings.

### `directories`
* **Description**: A space-separated list of directories within the repository to process.
* **Type**: `string`
* **Default**: `.` (root directory) [`.github/actions/repomix/action.yml:12`]()
* **Usage**: Restricts processing scope to specific subfolders.
* **Implementation Details**: Read into `INPUT_DIRECTORIES` and parsed into the shell argument array `ARGS` [`.github/actions/repomix/action.yml:71-82`]().

### `include`
* **Description**: Comma-separated glob patterns for files to include.
* **Type**: `string`
* **Default**: `""` [`.github/actions/repomix/action.yml:16`]()
* **Implementation Details**: Appended as `--include` to the command array if provided [`.github/actions/repomix/action.yml:84-86`]().

### `ignore`
* **Description**: Comma-separated glob patterns for files to ignore.
* **Type**: `string`
* **Default**: `""` [`.github/actions/repomix/action.yml:20`]()
* **Implementation Details**: Appended as `--ignore` if specified [`.github/actions/repomix/action.yml:88-90`]().

### `output`
* **Description**: Path where the packed output file is written.
* **Type**: `string`
* **Default**: `repomix-output.xml` [`.github/actions/repomix/action.yml:24`]()
* **Implementation Details**: Passed via `--output` and exported to `$GITHUB_OUTPUT` [`.github/actions/repomix/action.yml:100-112`]().

### `style`
* **Description**: Output format style (`xml`, `markdown`, `plain`, `json`).
* **Type**: `string`
* **Default**: `xml` [`.github/actions/repomix/action.yml:32`]()
* **Implementation Details**: Appended via `--style` [`.github/actions/repomix/action.yml:96-98`]().

### `compress`
* **Description**: Enables or disables smart code compression via Tree-sitter.
* **Type**: `string` (`"true"` or `"false"`)
* **Default**: `"true"` [`.github/actions/repomix/action.yml:28`]()
* **Implementation Details**: Adds `--compress` when set to `"true"` [`.github/actions/repomix/action.yml:92-94`]().

### `additional-args`
* **Description**: Extra raw CLI arguments.
* **Type**: `string`
* **Default**: `""` [`.github/actions/repomix/action.yml:36`]()
* **Implementation Details**: Split and appended to the execution array [`.github/actions/repomix/action.yml:103-107`]().

### `repomix-version`
* **Description**: Version tag of the `repomix` npm package to install globally.
* **Type**: `string`
* **Default**: `latest` [`.github/actions/repomix/action.yml:40`]()
* **Implementation Details**: Used in `npm install --global "repomix@${REPOMIX_VERSION}"` [`.github/actions/repomix/action.yml:63-66`]().

### `node-version`
* **Description**: Node.js runtime version.
* **Type**: `string`
* **Default**: `24` [`.github/actions/repomix/action.yml:44`]()
* **Implementation Details**: Supplied to `actions/setup-node` [`.github/actions/repomix/action.yml:49-52`]().

Sources:
- [`.github/actions/repomix/action.yml:8-45`]()
- [`.github/actions/repomix/action.yml:49-52`]()
- [`.github/actions/repomix/action.yml:63-66`]()
- [`.github/actions/repomix/action.yml:71-112`]()

### Diagram: Action Input to CLI Command Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        IN_DIR["inputs.directories"]
        IN_INC["inputs.include"]
        IN_IGN["inputs.ignore"]
        IN_OUT["inputs.output"]
        IN_COM["inputs.compress"]
        IN_STY["inputs.style"]
        IN_ARG["inputs.additional-args"]
    end

    subgraph "CodeEntitySpace"
        ENV_DIR["INPUT_DIRECTORIES"]
        ENV_INC["INPUT_INCLUDE"]
        ENV_IGN["INPUT_IGNORE"]
        ENV_OUT["INPUT_OUTPUT"]
        ENV_COM["INPUT_COMPRESS"]
        ENV_STY["INPUT_STYLE"]
        ENV_ARG["INPUT_ADDITIONAL_ARGS"]
        CLI_ARRAY["ARGS Array Construction"]
        EXEC["repomix ${ARGS[@]}"]
    end

    IN_DIR --> ENV_DIR --> CLI_ARRAY
    IN_INC --> ENV_INC --> CLI_ARRAY
    IN_IGN --> ENV_IGN --> CLI_ARRAY
    IN_OUT --> ENV_OUT --> CLI_ARRAY
    IN_COM --> ENV_COM --> CLI_ARRAY
    IN_STY --> ENV_STY --> CLI_ARRAY
    IN_ARG --> ENV_ARG --> CLI_ARRAY
    CLI_ARRAY --> EXEC
```
*Diagram: Action Input to CLI Command Mapping bridging Natural Language and Code Entity Space*

Sources:
- [`.github/actions/repomix/action.yml:71-77`]()
- [`.github/actions/repomix/action.yml:82-110`]()

## GitHub Action Outputs

The Repomix GitHub Action provides a single output parameter to support subsequent workflow steps.

### `output_file`
* **Description**: File path pointing to the generated output file.
* **Type**: `string`
* **Value**: Matches the configured `output` parameter [`.github/actions/repomix/action.yml:112`]().
* **Implementation Details**: Registered in the workflow execution environment via `$GITHUB_OUTPUT` [`.github/actions/repomix/action.yml:112`]().

Sources:
- [`.github/actions/repomix/action.yml:112`]()
- [`.github/actions/repomix/action.yml:115-117`]()

## Data Flow and Execution Pipeline

The action uses a composite action workflow structure to initialize the environment, resolve local dependencies if a configuration or project file requires it, install the CLI engine, and execute packaging [`.github/actions/repomix/action.yml:46-118`]().

### Diagram: Action Execution Sequence

```mermaid
sequenceDiagram
    participant GH as "GitHubRunner"
    participant ACT as "RepomixCompositeAction"
    participant NPM as "NPMRegistry"
    participant CLI as "RepomixCLIExecution"

    GH->>ACT: "Invoke with inputs"
    ACT->>GH: "setup-node (node-version)"
    opt "package.json exists"
        ACT->>GH: "npm install (local dependencies)"
    end
    ACT->>NPM: "npm install -g repomix@latest"
    ACT->>ACT: "Parse environment variables into ARGS array"
    ACT->>CLI: "Run repomix ${ARGS[@]}"
    CLI-->>ACT: "Write output file"
    ACT->>GH: "Export output_file to $GITHUB_OUTPUT"
```
*Diagram: Repomix Action Execution Sequence*

Sources:
- [`.github/actions/repomix/action.yml:46-118`]()

## Usage Example

Below is a standard CI/CD workflow example integrating the Repomix action and uploading the generated artifact:

```yaml
- name: Pack repository with Repomix
  id: repomix_run
  uses: yamadashy/repomix/.github/actions/repomix@main
  with:
    output: repomix-output.xml
    style: xml
    compress: true

- name: Upload Repomix output
  uses: actions/upload-artifact@v4
  with:
    name: repomix-output
    path: ${{ steps.repomix_run.outputs.output_file }}
```

Sources:
- [`.github/actions/repomix/action.yml:112-117`]()
- [`.github/workflows/pack-repository.yml:1-33`]()

---

# Page: Action Usage Examples

# Action Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/repomix/action.yml](.github/actions/repomix/action.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci-quality.yml](.github/workflows/ci-quality.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude-issue-similar.yml](.github/workflows/claude-issue-similar.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pack-repository.yml](.github/workflows/pack-repository.yml)
- [.github/workflows/perf-benchmark-history.yml](.github/workflows/perf-benchmark-history.yml)
- [.github/workflows/perf-benchmark.yml](.github/workflows/perf-benchmark.yml)
- [.github/workflows/pinact.yml](.github/workflows/pinact.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/test-action.yml](.github/workflows/test-action.yml)
- [website/client/src/hi/guide/github-actions.md](website/client/src/hi/guide/github-actions.md)
- [website/client/src/id/guide/code-compress.md](website/client/src/id/guide/code-compress.md)
- [website/client/src/id/guide/comment-removal.md](website/client/src/id/guide/comment-removal.md)
- [website/client/src/id/guide/custom-instructions.md](website/client/src/id/guide/custom-instructions.md)
- [website/client/src/id/guide/development/using-repomix-as-a-library.md](website/client/src/id/guide/development/using-repomix-as-a-library.md)
- [website/client/src/id/guide/github-actions.md](website/client/src/id/guide/github-actions.md)
- [website/client/src/id/guide/prompt-examples.md](website/client/src/id/guide/prompt-examples.md)
- [website/client/src/id/guide/tips/best-practices.md](website/client/src/id/guide/tips/best-practices.md)
- [website/client/src/vi/guide/github-actions.md](website/client/src/vi/guide/github-actions.md)

</details>



This page provides concrete CI/CD workflow examples for integrating the Repomix GitHub Action into your projects. It covers minimal, basic, and full configurations, demonstrating how to use various inputs and how to handle the generated artifacts.

## Repomix Action Workflow Overview

The Repomix GitHub Action [`.github/workflows/pack-repository.yml:22-26`]() wraps the Repomix CLI, allowing you to pack repository contents directly within your CI/CD pipelines. It simplifies the process of preparing your codebase for AI processing by handling installation and execution of Repomix.

The action exposes several inputs to control its behavior:
*   `directories`: Space-separated list of directories to process. Defaults to `.` [website/client/src/en/guide/github-actions.md:79]()
*   `include`: Comma-separated glob patterns to include [website/client/src/en/guide/github-actions.md:80]()
*   `ignore`: Comma-separated glob patterns to ignore [website/client/src/en/guide/github-actions.md:81]()
*   `output`: Relative path to write the packed file. Defaults to `repomix-output.xml` [website/client/src/en/guide/github-actions.md:82]()
*   `compress`: Set to `false` to disable smart compression. Defaults to `true` [website/client/src/en/guide/github-actions.md:84]()
*   `style`: Output style (`xml`, `markdown`, `json`, `plain`). Defaults to `xml` [website/client/src/en/guide/github-actions.md:83]()
*   `additional-args`: Any extra raw arguments to pass directly to the `repomix` CLI [website/client/src/en/guide/github-actions.md:85]()
*   `repomix-version`: Version (or tag) of the npm package to install. Defaults to `latest` [website/client/src/en/guide/github-actions.md:86]()
*   `node-version`: Node.js version to use [`.github/workflows/ci.yml:97-100`]()

The action outputs `output_file`, which is the path to the generated Repomix file [website/client/src/en/guide/github-actions.md:91]().

### Natural Language to Code Mapping: Action Inputs

| Natural Language | Code Entity / Input Key | Default Value |
| :--- | :--- | :--- |
| Target Folders | `directories` | `.` |
| File Inclusion | `include` | `""` |
| File Exclusion | `ignore` | `""` |
| Output Path | `output` | `repomix-output.xml` |
| Smart Compression | `compress` | `true` |
| Visual Format | `style` | `xml` |
| Raw CLI Flags | `additional-args` | `""` |

#### GitHub Action Internal Execution Flow
```mermaid
graph TD
    Trigger["ActionTriggered"] --> NodeSetup["SetupNodeJS"]
    NodeSetup --> CheckPkg["CheckPackageJSON"]
    CheckPkg -- "Exists" --> NPMInstall["NPMInstallLocalDeps"]
    CheckPkg -- "Not Found" --> GlobalInstall["GlobalInstallRepomix"]
    NPMInstall --> GlobalInstall
    GlobalInstall --> BuildArgs["ConstructARGSArray"]
    BuildArgs --> ExecCLI["ExecuteRepomixARGS"]
    ExecCLI --> SetOutput["SetOutputFile"]
    SetOutput --> Artifact["UploadArtifact"]
```
Sources:
- [`.github/workflows/pack-repository.yml:1-33`]()
- [website/client/src/en/guide/github-actions.md:77-87]()

## Minimal Configuration Example

This example demonstrates the simplest way to use the Repomix action. It packs the entire repository using default settings and uploads the resulting file [.github/workflows/pack-repository.yml:1-32]().

```yaml
name: Pack repository with Repomix

on:
  workflow_dispatch:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  pack-repo:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false

      - name: Pack repository with Repomix
        uses: ./.github/actions/repomix
        with:
          output: repomix-output.xml

      - name: Upload Repomix output
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: repomix-output.xml
          path: repomix-output.xml
          retention-days: 30
```

In this setup, the action defaults to processing the current directory (`.`) [website/client/src/en/guide/github-actions.md:79]() and using `xml` style [website/client/src/en/guide/github-actions.md:83]().

Sources:
- [.github/workflows/pack-repository.yml:1-32]()
- [website/client/src/en/guide/github-actions.md:79]()
- [website/client/src/en/guide/github-actions.md:83]()

## Basic Configuration Example

This example demonstrates how to specify directories and include patterns while ensuring compression is active [website/client/src/en/guide/github-actions.md:79-84]().

```yaml
name: Repomix Basic Workflow

on:
  workflow_dispatch:
  push:
    branches: [main]

jobs:
  pack-basic:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false

      - name: Run Repomix Action (Basic)
        uses: ./.github/actions/repomix
        with:
          directories: "src"
          include: "**/*.ts"
          output: "repomix-basic-output.txt"
          compress: "true"

      - name: Upload result
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: repomix-basic-output
          path: repomix-basic-output.txt
```

In this basic setup, `include: "**/*.ts"` ensures only TypeScript source files are processed [website/client/src/en/guide/github-actions.md:80]().

Sources:
- [website/client/src/en/guide/github-actions.md:79-84]()

## Full Configuration Example

This example showcases a comprehensive configuration, including multiple directories, complex patterns, and raw CLI arguments [website/client/src/en/guide/github-actions.md:79-86]().

```yaml
name: Repomix Full Workflow

on:
  workflow_dispatch:

jobs:
  pack-full:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false

      - name: Run Repomix Action (Full)
        uses: ./.github/actions/repomix
        with:
          directories: "src tests"
          include: "**/*.ts,**/*.md"
          ignore: "**/*.test.ts"
          output: "repomix-full-output.txt"
          compress: "true"
          additional-args: "--no-file-summary"

      - name: Upload result
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: repomix-full-output
          path: repomix-full-output.txt
```

The `additional-args` input allows passing flags like `--no-file-summary` directly to the CLI [website/client/src/en/guide/github-actions.md:85]().

Sources:
- [website/client/src/en/guide/github-actions.md:79-86]()

## Artifact Upload Patterns

The Repomix action provides the path to the generated file via the `output_file` output [website/client/src/en/guide/github-actions.md:91](). This allows dynamic path referencing in the upload step.

```yaml
      - name: Pack repository with Repomix
        id: pack_step
        uses: yamadashy/repomix/.github/actions/repomix@main
        with:
          directories: src
          output: repomix-output.xml
          compress: true

      - name: Upload Repomix output
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: repomix-output
          path: ${{ steps.pack_step.outputs.output_file }}
```

#### Artifact Generation and Upload Data Flow
```mermaid
graph LR
    subgraph Repomix_Action_Context
        CLI["repomixCLI"] -- "writes to" --> FS["FileSystem"]
        CLI -- "sets" --> OUT["StepOutputFilePath"]
    end
    FS -- "read by" --> UPLOAD["UploadArtifactAction"]
    OUT -- "path input for" --> UPLOAD
    UPLOAD --> GHA["GitHubArtifactStorage"]
```

Sources:
- [website/client/src/en/guide/github-actions.md:91]()
- [website/client/src/en/guide/github-actions.md:61-73]()

## CI Performance and Verification

Repomix itself uses GitHub Actions for rigorous testing and performance benchmarking. This ensures the action and CLI remain stable across different environments [.github/workflows/ci.yml:86-125]().

### Matrix Testing
The Repomix CI workflow uses a matrix strategy to test builds across multiple Node.js versions (`22.x`, `24.x`, `26.x`) and operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`) [.github/workflows/ci.yml:88-92]().

### AI-Powered Workflows
Repomix leverages several AI-powered GitHub Actions for code quality and maintenance:
*   **Claude Code**: The [`.github/workflows/claude.yml:1-25`]() workflow uses `anthropics/claude-code-action` to enable AI assistance on issue comments and PR reviews [`.github/workflows/claude.yml:1-25`]().
*   **Claude Code Review**: The [`.github/workflows/claude-code-review.yml:1-6`]() workflow automatically triggers AI-powered code reviews for pull requests [`.github/workflows/claude-code-review.yml:1-6`]().
*   **Claude Similar Issues**: The [`.github/workflows/claude-issue-similar.yml:11-76`]() workflow identifies and suggests similar issues for newly opened issues [`.github/workflows/claude-issue-similar.yml:11-76`]().

### Code Quality and Security
*   **CodeQL**: The [`.github/workflows/codeql.yml:1-27`]() workflow performs static analysis using GitHub CodeQL for TypeScript/JavaScript [`.github/workflows/codeql.yml:1-27`]().
*   **Linting**: The [`.github/workflows/ci-quality.yml:22-33`]() workflow includes steps for linting GitHub Actions workflows using `actionlint` [`.github/workflows/ci-quality.yml:22-33`]() and `zizmor` [`.github/workflows/ci-quality.yml:35-47`]().

Sources:
- [.github/workflows/ci.yml:86-125]()
- [`.github/workflows/claude.yml:1-25`]()
- [`.github/workflows/claude-code-review.yml:1-6`]()
- [`.github/workflows/claude-issue-similar.yml:11-76`]()
- [`.github/workflows/codeql.yml:1-27`]()
- [`.github/workflows/ci-quality.yml:22-33`]()
- [`.github/workflows/ci-quality.yml:35-47`]()

---

# Page: MCP Tools and Prompts

# MCP Tools and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llms-install.md](llms-install.md)
- [src/mcp/mcpServer.ts](src/mcp/mcpServer.ts)
- [src/mcp/prompts/packRemoteRepositoryPrompts.ts](src/mcp/prompts/packRemoteRepositoryPrompts.ts)
- [src/mcp/tools/attachPackedOutputTool.ts](src/mcp/tools/attachPackedOutputTool.ts)
- [tests/mcp/mcpServer.test.ts](tests/mcp/mcpServer.test.ts)
- [tests/mcp/tools/attachPackedOutputTool.test.ts](tests/mcp/tools/attachPackedOutputTool.test.ts)

</details>



This page provides a high-level overview of the Model Context Protocol (MCP) server implementation in Repomix. Repomix includes a built-in MCP server that enables AI assistants (such as Claude Desktop, Cline, or Claude Code) to interact with repositories programmatically through a standardized protocol, leveraging specialized tools and pre-configured prompt templates.

Sources: [src/mcp/mcpServer.ts:1-87](), [llms-install.md:1-52]()

## MCP Server Overview

Repomix implements an MCP server activated via the `--mcp` CLI flag, which invokes `runMcpServer()` [src/mcp/mcpServer.ts:95-125](). The server relies on the `@modelcontextprotocol/sdk` library [src/mcp/mcpServer.ts:1-2]() using `StdioServerTransport` for stdio communication [src/mcp/mcpServer.ts:101]().

The server supports a **Sandbox Mode** (via `--sandbox`), which restricts tools to a specified workspace root, virtualizes paths, and prevents host path disclosure [src/mcp/mcpServer.ts:30-51]().

### Server Initialization Flow

The MCP server initializes through a structured sequence managed by `createMcpServer()` [src/mcp/mcpServer.ts:53-87]():
1. CLI triggers `runMcpServer()` [src/mcp/mcpServer.ts:95-125]().
2. `createMcpServer()` configures the `McpServer` instance with appropriate instructions based on the sandbox state [src/mcp/mcpServer.ts:53-62]().
3. Read-only core tools (`pack_codebase`, `read_repomix_output`, `grep_repomix_output`) are registered [src/mcp/mcpServer.ts:65-67]().
4. Conditional tools are registered depending on sandbox constraints (e.g., file system exploration tools under sandbox, or remote packing, skill generation, and output attachment when unrestricted) [src/mcp/mcpServer.ts:72-84]().
5. The server connects via `StdioServerTransport` [src/mcp/mcpServer.ts:101,119]().

Diagram: MCP Server Architecture

```mermaid
graph TB
    subgraph "Natural_Language_Space" ["Natural Language Space (AI Client)"]
        AI_Assistant["AI Assistant"] -- "JSON-RPC (stdio)" --> StdioServerTransport["StdioServerTransport"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space (MCP Server Layer)"]
        McpServer_Instance["McpServer"]
        registerPackCodebaseTool["registerPackCodebaseTool"]
        registerPackRemoteRepositoryTool["registerPackRemoteRepositoryTool"]
        registerGenerateSkillTool["registerGenerateSkillTool"]
        registerAttachPackedOutputTool["registerAttachPackedOutputTool"]
        registerReadRepomixOutputTool["registerReadRepomixOutputTool"]
        registerGrepRepomixOutputTool["registerGrepRepomixOutputTool"]
        registerFileSystemReadFileTool["registerFileSystemReadFileTool"]
        registerFileSystemReadDirectoryTool["registerFileSystemReadDirectoryTool"]
        registerPackRemoteRepositoryPrompt["registerPackRemoteRepositoryPrompt"]
    end

    subgraph "Runtime_Entities" ["Runtime & Core (Internal Entities)"]
        createToolWorkspace["createToolWorkspace"]
        outputFileRegistry_Map["outputFileRegistry"]
        formatPackToolResponse["formatPackToolResponse"]
        runCli_Function["runCli"]
    end

    McpServer_Instance --> registerPackCodebaseTool
    McpServer_Instance --> registerReadRepomixOutputTool
    McpServer_Instance --> registerGrepRepomixOutputTool
    McpServer_Instance --> registerFileSystemReadFileTool
    McpServer_Instance --> registerFileSystemReadDirectoryTool
    McpServer_Instance --> registerPackRemoteRepositoryTool
    McpServer_Instance --> registerGenerateSkillTool
    McpServer_Instance --> registerAttachPackedOutputTool
    McpServer_Instance --> registerPackRemoteRepositoryPrompt

    registerPackCodebaseTool --> createToolWorkspace
    registerPackCodebaseTool --> runCli_Function
    runCli_Function --> formatPackToolResponse
    formatPackToolResponse --> outputFileRegistry_Map
    registerReadRepomixOutputTool --> outputFileRegistry_Map
    registerGrepRepomixOutputTool --> outputFileRegistry_Map
    registerAttachPackedOutputTool --> outputFileRegistry_Map
```

Sources: [src/mcp/mcpServer.ts:1-125](), [src/mcp/tools/mcpToolRuntime.ts:1-126](), [llms-install.md:1-52]()

## Tool Runtime Infrastructure

The tool runtime manages execution state, workspace isolation, and security filtering. When tools generate outputs, temporary directories are provisioned via `createToolWorkspace()` within the temporary path space `getRepomixTmpDir()` [src/mcp/tools/mcpToolRuntime.ts:8,144-154]().

Generated outputs are tracked in the `outputFileRegistry` map using unique IDs generated by `generateOutputId()` [src/mcp/tools/mcpToolRuntime.ts:99,159-161](). Additionally, error messages in sandbox mode are sanitized via `sandboxErrorReason()` to prevent host path leaks [src/mcp/tools/mcpToolRuntime.ts:39-62]().

Sources: [src/mcp/tools/mcpToolRuntime.ts:1-161]()

## Core Pack and Retrieve Tools

Repomix provides tools for packing codebases into consolidated files and retrieving content incrementally. This architecture prevents context window exhaustion through a "pack-then-retrieve" pattern using unique `outputId` references. These tools include `pack_codebase`, `pack_remote_repository`, `read_repomix_output`, and `grep_repomix_output`. The `attach_packed_output` tool also integrates with this flow.

For complete technical details, implementation specifics, and lifecycle management, see [Core Pack and Retrieve Tools](#7.1).

Sources: [src/mcp/tools/packCodebaseTool.ts:1-224](), [src/mcp/tools/packRemoteRepositoryTool.ts:1-136](), [src/mcp/tools/readRepomixOutputTool.ts:1-157](), [src/mcp/tools/grepRepomixOutputTool.ts:1-335](), [src/mcp/tools/attachPackedOutputTool.ts:1-319](), [llms-install.md:54-149]()

## File System and Skill Tools

In addition to repository packing, Repomix exposes file system interaction tools and agent skill generators. These tools allow AI assistants to inspect individual files or directories directly, and to generate Claude Agent Skills from analyzed codebases. These include `file_system_read_file`, `file_system_read_directory`, and `generate_skill`.

For complete technical details, security scanning implementation, and sandbox rules, see [File System and Skill Tools](#7.2).

Diagram: Tool to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Natural Language Intent"]
        Read_File_Intent["Read File Intent"]
        Read_Directory_Intent["Read Directory Intent"]
        Search_Code_Intent["Search Code Intent"]
        Pack_Remote_Intent["Pack Remote Intent"]
        Attach_Output_Intent["Attach Output Intent"]
        Generate_Skill_Intent["Generate Skill Intent"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        registerFileSystemReadFileTool["registerFileSystemReadFileTool"]
        registerFileSystemReadDirectoryTool["registerFileSystemReadDirectoryTool"]
        registerGrepRepomixOutputTool["registerGrepRepomixOutputTool"]
        registerPackRemoteRepositoryTool["registerPackRemoteRepositoryTool"]
        registerAttachPackedOutputTool["registerAttachPackedOutputTool"]
        registerGenerateSkillTool["registerGenerateSkillTool"]
        runSecretLint["runSecretLint"]
        performGrepSearch["performGrepSearch"]
        runCli["runCli"]
        registerOutputFile["registerOutputFile"]
        formatPackToolResponse["formatPackToolResponse"]
        requiresSecretScan["requiresSecretScan"]
        generateSkill["generateSkill"]
    end

    Read_File_Intent --> registerFileSystemReadFileTool
    registerFileSystemReadFileTool --> runSecretLint

    Read_Directory_Intent --> registerFileSystemReadDirectoryTool
    registerFileSystemReadDirectoryTool --> runSecretLint

    Search_Code_Intent --> registerGrepRepomixOutputTool
    registerGrepRepomixOutputTool --> performGrepSearch
    registerGrepRepomixOutputTool --> requiresSecretScan

    Pack_Remote_Intent --> registerPackRemoteRepositoryTool
    registerPackRemoteRepositoryTool --> runCli

    Attach_Output_Intent --> registerAttachPackedOutputTool
    registerAttachPackedOutputTool --> registerOutputFile
    registerAttachPackedOutputTool --> formatPackToolResponse

    Generate_Skill_Intent --> registerGenerateSkillTool
    registerGenerateSkillTool --> generateSkill
```

Sources: [src/mcp/tools/fileSystemReadFileTool.ts:1-126](), [src/mcp/tools/fileSystemReadDirectoryTool.ts:1-117](), [src/mcp/tools/attachPackedOutputTool.ts:1-319](), [src/mcp/mcpServer.ts:72-84](), [src/mcp/tools/grepRepomixOutputTool.ts:1-335](), [src/mcp/tools/generateSkillTool.ts:1-100]()

## MCP Prompts

Repomix includes prompt templates designed to guide AI assistants through complex workflows. For example, the `pack_remote_repository` prompt provides a guided structure for fetching external GitHub repositories and executing systemic code reviews [src/mcp/prompts/packRemoteRepositoryPrompts.ts:23-52]().

Sources: [src/mcp/prompts/packRemoteRepositoryPrompts.ts:1-54]()

---

# Page: Core Pack and Retrieve Tools

# Core Pack and Retrieve Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/tools/fileSystemReadDirectoryTool.ts](src/mcp/tools/fileSystemReadDirectoryTool.ts)
- [src/mcp/tools/fileSystemReadFileTool.ts](src/mcp/tools/fileSystemReadFileTool.ts)
- [src/mcp/tools/grepRepomixOutputTool.ts](src/mcp/tools/grepRepomixOutputTool.ts)
- [src/mcp/tools/mcpToolRuntime.ts](src/mcp/tools/mcpToolRuntime.ts)
- [src/mcp/tools/packCodebaseTool.ts](src/mcp/tools/packCodebaseTool.ts)
- [src/mcp/tools/packRemoteRepositoryTool.ts](src/mcp/tools/packRemoteRepositoryTool.ts)
- [src/mcp/tools/readRepomixOutputTool.ts](src/mcp/tools/readRepomixOutputTool.ts)
- [tests/mcp/tools/fileSystemReadDirectoryTool.test.ts](tests/mcp/tools/fileSystemReadDirectoryTool.test.ts)
- [tests/mcp/tools/fileSystemReadFileTool.test.ts](tests/mcp/tools/fileSystemReadFileTool.test.ts)
- [tests/mcp/tools/grepRepomixOutputTool.test.ts](tests/mcp/tools/grepRepomixOutputTool.test.ts)
- [tests/mcp/tools/mcpToolRuntime.test.ts](tests/mcp/tools/mcpToolRuntime.test.ts)
- [tests/mcp/tools/packCodebaseTool.test.ts](tests/mcp/tools/packCodebaseTool.test.ts)
- [tests/mcp/tools/readRepomixOutputTool.test.ts](tests/mcp/tools/readRepomixOutputTool.test.ts)

</details>



The purpose and scope of this document is to provide a deep technical dive into the Repomix Model Context Protocol (MCP) server's core packaging and retrieval tools (`pack_codebase`, `pack_remote_repository`, `read_repomix_output`, and `grep_repomix_output`). It details the "pack-then-retrieve" pattern, the `outputId` lifecycle, temporary workspace generation, security scanning integration, and error handling mechanics.

Sources: [src/mcp/tools/packCodebaseTool.ts:1-125](), [src/mcp/tools/packRemoteRepositoryTool.ts:1-76](), [src/mcp/tools/readRepomixOutputTool.ts:1-58](), [src/mcp/tools/grepRepomixOutputTool.ts:1-103]()

---

## The Pack-Then-Retrieve Pattern

In environments with large codebases, sending the entire repository content in a single LLM context window is often impractical due to token limits or cost. Repomix solves this through a two-stage lifecycle:

1.  **Packing Phase**: The `pack_codebase` or `pack_remote_repository` tools analyze the target repository and generate a single consolidated file (typically XML). Instead of returning the full content immediately, the tool returns an `outputId` and a metrics summary [src/mcp/tools/mcpToolRuntime.ts:166-180]().
2.  **Retrieval Phase**: The AI assistant uses the `outputId` with `read_repomix_output` (for line-range access) or `grep_repomix_output` (for pattern-based searching) to pull only the relevant code sections into its active context [src/mcp/tools/readRepomixOutputTool.ts:59-69](), [src/mcp/tools/grepRepomixOutputTool.ts:111-137]().

### Output Lifecycle and Registry
The system maintains an internal `outputFileRegistry` (a `Map<string, OutputFileEntry>`) that maps a unique `outputId` to the absolute path of a temporary file [src/mcp/tools/mcpToolRuntime.ts:98-104](). This registry allows interaction where the assistant only needs to remember the ID to perform subsequent operations.

A key aspect of the `outputFileRegistry` is the `requiresSecretScan` flag [src/mcp/tools/mcpToolRuntime.ts:90-96](). This flag is set to `true` for outputs registered via tools that handle untrusted paths (like `attach_packed_output`), indicating that their content must be re-scanned for secrets every time it is accessed [src/mcp/tools/readRepomixOutputTool.ts:88-97](), [src/mcp/tools/grepRepomixOutputTool.ts:144-157]().

### Data Flow: Packing to Retrieval
The following diagram illustrates how the Natural Language request from an AI agent triggers specific code entities to manage the codebase lifecycle, bridging natural language space to code entity space.

**System Component Interaction**
```mermaid
sequenceDiagram
    participant AI as "AI_Assistant"
    participant PC as "packCodebaseTool.ts"
    participant RC as "cliRun.ts:runCli()"
    participant RT as "mcpToolRuntime.ts"
    participant FS as "Node_FS_Promises"
    participant RRO as "readRepomixOutputTool.ts"
    participant SCL as "securityCheckWorker.ts"

    AI->>PC: "pack_codebase(directory)"
    PC->>RT: "createToolWorkspace()"
    RT->>FS: "mkdir() / mkdtemp()"
    PC->>RC: "runCli(cliOptions)"
    RC-->>PC: "packResult"
    PC->>RT: "formatPackToolResponse(packResult)"
    RT->>RT: "generateOutputId()"
    RT->>RT: "registerOutputFile(id, path, requiresSecretScan=false)"
    RT-->>AI: "{ outputId, metrics, directoryStructure }"
    
    Note over AI, FS: "Retrieval Phase"
    
    AI->>RRO: "read_repomix_output(outputId, startLine, endLine)"
    RRO->>RT: "getOutputFilePath(outputId)"
    RRO->>RT: "requiresSecretScan(outputId)"
    alt "If requiresSecretScan is true"
        RRO->>SCL: "runSecretLint(filePath, content)"
        SCL-->>RRO: "securityCheckResult"
        RRO->>AI: "Error: Security check failed"
    end
    RRO->>FS: "readFile(path)"
    FS-->>RRO: "Content"
    RRO-->>AI: "Partial Content"
```
Sources: [src/mcp/tools/packCodebaseTool.ts:116-155](), [src/mcp/tools/mcpToolRuntime.ts:144-154](), [src/mcp/tools/readRepomixOutputTool.ts:59-149](), [src/mcp/tools/mcpToolRuntime.ts:98-115](), [src/mcp/tools/readRepomixOutputTool.ts:88-97]()

---

## Core Packing Tools

### pack_codebase
This tool packages a local directory. It leverages the core `runCli` function to execute the packing logic with a specific set of `CliOptions` optimized for MCP usage, such as `quiet: true` and `securityCheck: true` [src/mcp/tools/packCodebaseTool.ts:7-8](). In sandbox mode, it performs checks to ensure `includePatterns` and `ignorePatterns` do not escape the workspace root via `patternsEscapeRoot` and `resolveWithinRoot` [src/mcp/tools/packCodebaseTool.ts:36-40](), [src/mcp/tools/packCodebaseTool.ts:133-141]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `directory` | string | Path to the directory to pack. Relative to the workspace root in sandbox mode (e.g., "." or "src"). Absolute path otherwise [src/mcp/tools/packCodebaseTool.ts:91-99](). |
| `compress` | boolean | Enables Tree-sitter compression (~70% token reduction) [src/mcp/tools/packCodebaseTool.ts:43-48](). |
| `includePatterns` | string | Comma-separated fast-glob patterns for inclusion [src/mcp/tools/packCodebaseTool.ts:49-54](). |
| `ignorePatterns` | string | Comma-separated fast-glob patterns for exclusion [src/mcp/tools/packCodebaseTool.ts:55-60](). |
| `outputPatterns` | array | Per-file inclusion levels (compression/structure only) [src/mcp/tools/mcpToolRuntime.ts:70-88](). |
| `topFilesLength` | number | Number of largest files to display in metrics summary (default: 10) [src/mcp/tools/packCodebaseTool.ts:63-68](). |
| `style` | enum | Output format: `xml`, `markdown`, `json`, or `plain` [src/mcp/tools/packCodebaseTool.ts:69-74](). |

Sources: [src/mcp/tools/packCodebaseTool.ts:41-75](), [src/mcp/tools/mcpToolRuntime.ts:70-88](), [src/mcp/tools/packCodebaseTool.ts:130-140]()

### pack_remote_repository
Automates the lifecycle of remote repository analysis. It accepts GitHub URLs, clones the repository into a temporary workspace via `createToolWorkspace` [src/mcp/tools/packRemoteRepositoryTool.ts:95](), and then processes it using the same core engine as the local tool via `runCli` [src/mcp/tools/packRemoteRepositoryTool.ts:112](). The `remote` URL is redacted using `redactUrl` in the output to prevent credential leakage [src/mcp/tools/packRemoteRepositoryTool.ts:8](), [src/mcp/tools/packRemoteRepositoryTool.ts:122-123]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `remote` | string | GitHub repository URL or user/repo format (e.g., "yamadashy/repomix") [src/mcp/tools/packRemoteRepositoryTool.ts:18-22](). |
| `compress` | boolean | Enables Tree-sitter compression (~70% token reduction) [src/mcp/tools/packRemoteRepositoryTool.ts:23-28](). |
| `includePatterns` | string | Comma-separated fast-glob patterns for inclusion [src/mcp/tools/packRemoteRepositoryTool.ts:29-34](). |
| `ignorePatterns` | string | Comma-separated fast-glob patterns for exclusion [src/mcp/tools/packRemoteRepositoryTool.ts:35-40](). |
| `outputPatterns` | array | Per-file inclusion levels (compression/structure only) [src/mcp/tools/mcpToolRuntime.ts:70-88](). |
| `topFilesLength` | number | Number of largest files to display in metrics summary (default: 10) [src/mcp/tools/packRemoteRepositoryTool.ts:43-48](). |
| `style` | enum | Output format: `xml`, `markdown`, `json`, or `plain` [src/mcp/tools/packRemoteRepositoryTool.ts:49-54](). |

Sources: [src/mcp/tools/packRemoteRepositoryTool.ts:17-55](), [src/mcp/tools/packRemoteRepositoryTool.ts:92-134](), [src/mcp/tools/packRemoteRepositoryTool.ts:122-123]()

---

## Retrieval and Analysis Tools

### read_repomix_output
Used to retrieve specific chunks of a previously packed codebase. It supports pagination through `startLine` and `endLine` parameters [src/mcp/tools/readRepomixOutputTool.ts:17-27]().

**Implementation Detail**: The tool reads the file content [src/mcp/tools/readRepomixOutputTool.ts:83](), validates the requested line range [src/mcp/tools/readRepomixOutputTool.ts:107-126](), and uses `Array.prototype.slice()` on the split content to extract the requested lines [src/mcp/tools/readRepomixOutputTool.ts:137-141](). It also performs a security check using `runSecretLint` if the output was registered from an untrusted path [src/mcp/tools/readRepomixOutputTool.ts:88-97]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `outputId` | string | ID of the Repomix output file to read [src/mcp/tools/readRepomixOutputTool.ts:18](). |
| `startLine` | number | Starting line number (1-based, inclusive). If not specified, reads from beginning [src/mcp/tools/readRepomixOutputTool.ts:19-22](). |
| `endLine` | number | Ending line number (1-based, inclusive). If not specified, reads to end [src/mcp/tools/readRepomixOutputTool.ts:23-26](). |

Sources: [src/mcp/tools/readRepomixOutputTool.ts:40-58](), [src/mcp/tools/readRepomixOutputTool.ts:99-141](), [src/mcp/tools/readRepomixOutputTool.ts:88-97]()

### grep_repomix_output
Provides a search interface over the packed output using JavaScript `RegExp` syntax [src/mcp/tools/grepRepomixOutputTool.ts:19](). The core search logic is encapsulated in `performGrepSearch` and `searchInContent` [src/mcp/tools/grepRepomixOutputTool.ts:166-172](), which utilize `createRegexPattern` for regex construction.

*   **Context Support**: Supports `beforeLines` and `afterLines` to provide surrounding code for matched patterns [src/mcp/tools/grepRepomixOutputTool.ts:26-33]().
*   **Security**: For outputs marked `requiresSecretScan`, it performs a `runSecretLint` check before performing the search [src/mcp/tools/grepRepomixOutputTool.ts:144-157]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `outputId` | string | ID of the Repomix output file to search [src/mcp/tools/grepRepomixOutputTool.ts:18](). |
| `pattern` | string | Search pattern (JavaScript RegExp regular expression syntax) [src/mcp/tools/grepRepomixOutputTool.ts:19](). |
| `contextLines` | number | Number of context lines to show before and after each match (default: 0) [src/mcp/tools/grepRepomixOutputTool.ts:20-25](). |
| `beforeLines` | number | Number of context lines to show before each match (like grep -B) [src/mcp/tools/grepRepomixOutputTool.ts:26-29](). |
| `afterLines` | number | Number of context lines to show after each match (like grep -A) [src/mcp/tools/grepRepomixOutputTool.ts:30-33](). |
| `ignoreCase` | boolean | Perform case-insensitive matching (default: false) [src/mcp/tools/grepRepomixOutputTool.ts:34](). |

Sources: [src/mcp/tools/grepRepomixOutputTool.ts:84-102](), [src/mcp/tools/grepRepomixOutputTool.ts:159-172](), [src/mcp/tools/grepRepomixOutputTool.ts:17-35]()

---

## Implementation Details

### Workspace Management
The `createToolWorkspace` function ensures that all MCP operations happen in a dedicated subdirectory within the system's temporary directory (`mcp-outputs`) [src/mcp/tools/mcpToolRuntime.ts:144-154]().

### Metric Generation
When a codebase is packed, the `formatPackToolResponse` function aggregates metadata including:
*   **Token Counts**: Total tokens in the output file [src/mcp/tools/mcpToolRuntime.ts:120]().
*   **Top Files**: A list of the largest files by character count [src/mcp/tools/mcpToolRuntime.ts:121]().
*   **Directory Structure**: A visual tree representation generated by `generateTreeString` [src/mcp/tools/mcpToolRuntime.ts:6]().

### Code Entity Mapping
The following diagram maps the logical MCP tool names to the internal TypeScript functions and storage mechanisms that implement them, bridging natural language capability names to codebase code entities.

**Tool to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["pack_codebase"]
        T2["read_repomix_output"]
        T3["grep_repomix_output"]
        T4["pack_remote_repository"]
    end

    subgraph "CodeEntitySpace"
        F1["runCli"]
        F2["getOutputFilePath"]
        F3["performGrepSearch"]
        F4["formatPackToolResponse"]
        F5["createToolWorkspace"]
        F6["registerOutputFile"]
        F7["requiresSecretScan"]
        F8["runSecretLint"]
        F9["resolveToolPath"]
    end

    subgraph "StorageSpace"
        D1[("outputFileRegistry")]
        D2[/"TemporaryFiles"/]
    end

    T1 --> F1
    T1 --> F4
    F4 --> F6
    F6 --> D1
    F4 --> D2

    T2 --> F2
    F2 --> D1
    T2 --> F7
    F7 --> D1
    T2 --> F8
    T2 --> D2

    T3 --> F2
    F2 --> D1
    T3 --> F7
    F7 --> D1
    T3 --> F8
    T3 --> F3
    F3 --> D2

    T4 --> F5
    T4 --> F1
    T4 --> F4
```
Sources: [src/mcp/tools/packCodebaseTool.ts:155](), [src/mcp/tools/mcpToolRuntime.ts:98-115](), [src/mcp/tools/readRepomixOutputTool.ts:59-80](), [src/mcp/tools/grepRepomixOutputTool.ts:111-137](), [src/mcp/tools/packRemoteRepositoryTool.ts:112-125]()

### Error Handling and Validation
The MCP tools use `zod` for strict input validation [src/mcp/tools/packCodebaseTool.ts:41-75](). In sandbox mode, `sandboxErrorReason` provides path-free error messages to prevent information leakage by whitelisting specific error codes like `ENOENT` or `EACCES` and mapping them to safe strings [src/mcp/tools/mcpToolRuntime.ts:39-62](). The `resolveToolPath` function is used in sandboxed environments to confine paths to the workspace root and virtualize them for display, preventing path traversal attacks [src/mcp/tools/mcpToolRuntime.ts:18-25]().

Sources: [src/mcp/tools/mcpToolRuntime.ts:39-62](), [src/mcp/tools/packCodebaseTool.ts:41-75](), [src/mcp/tools/mcpToolRuntime.ts:18-25]()

---

# Page: File System and Skill Tools

# File System and Skill Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llms-install.md](llms-install.md)
- [src/core/output/outputStyleUtils.ts](src/core/output/outputStyleUtils.ts)
- [src/core/skill/packSkill.ts](src/core/skill/packSkill.ts)
- [src/core/skill/skillSectionGenerators.ts](src/core/skill/skillSectionGenerators.ts)
- [src/core/skill/skillStyle.ts](src/core/skill/skillStyle.ts)
- [src/core/skill/skillTechStack.ts](src/core/skill/skillTechStack.ts)
- [src/core/skill/skillUtils.ts](src/core/skill/skillUtils.ts)
- [src/core/skill/writeSkillOutput.ts](src/core/skill/writeSkillOutput.ts)
- [src/mcp/mcpServer.ts](src/mcp/mcpServer.ts)
- [src/mcp/prompts/packRemoteRepositoryPrompts.ts](src/mcp/prompts/packRemoteRepositoryPrompts.ts)
- [src/mcp/tools/attachPackedOutputTool.ts](src/mcp/tools/attachPackedOutputTool.ts)
- [src/mcp/tools/fileSystemReadDirectoryTool.ts](src/mcp/tools/fileSystemReadDirectoryTool.ts)
- [src/mcp/tools/fileSystemReadFileTool.ts](src/mcp/tools/fileSystemReadFileTool.ts)
- [src/mcp/tools/generateSkillTool.ts](src/mcp/tools/generateSkillTool.ts)
- [src/mcp/tools/grepRepomixOutputTool.ts](src/mcp/tools/grepRepomixOutputTool.ts)
- [src/mcp/tools/mcpToolRuntime.ts](src/mcp/tools/mcpToolRuntime.ts)
- [src/mcp/tools/packCodebaseTool.ts](src/mcp/tools/packCodebaseTool.ts)
- [src/mcp/tools/packRemoteRepositoryTool.ts](src/mcp/tools/packRemoteRepositoryTool.ts)
- [src/mcp/tools/readRepomixOutputTool.ts](src/mcp/tools/readRepomixOutputTool.ts)
- [tests/core/skill/packSkill.test.ts](tests/core/skill/packSkill.test.ts)
- [tests/core/skill/skillSectionGenerators.test.ts](tests/core/skill/skillSectionGenerators.test.ts)
- [tests/core/skill/skillStyle.test.ts](tests/core/skill/skillStyle.test.ts)
- [tests/core/skill/skillTechStack.test.ts](tests/core/skill/skillTechStack.test.ts)
- [tests/core/skill/skillUtils.test.ts](tests/core/skill/skillUtils.test.ts)
- [tests/core/skill/writeSkillOutput.test.ts](tests/core/skill/writeSkillOutput.test.ts)
- [tests/mcp/mcpServer.test.ts](tests/mcp/mcpServer.test.ts)
- [tests/mcp/tools/attachPackedOutputTool.test.ts](tests/mcp/tools/attachPackedOutputTool.test.ts)
- [tests/mcp/tools/fileSystemReadDirectoryTool.test.ts](tests/mcp/tools/fileSystemReadDirectoryTool.test.ts)
- [tests/mcp/tools/fileSystemReadFileTool.test.ts](tests/mcp/tools/fileSystemReadFileTool.test.ts)
- [tests/mcp/tools/grepRepomixOutputTool.test.ts](tests/mcp/tools/grepRepomixOutputTool.test.ts)
- [tests/mcp/tools/mcpToolRuntime.test.ts](tests/mcp/tools/mcpToolRuntime.test.ts)
- [tests/mcp/tools/packCodebaseTool.test.ts](tests/mcp/tools/packCodebaseTool.test.ts)
- [tests/mcp/tools/readRepomixOutputTool.test.ts](tests/mcp/tools/readRepomixOutputTool.test.ts)

</details>



This page documents the Model Context Protocol (MCP) tools provided by Repomix for granular file system access, output attachment, and the generation of Claude Agent Skills. These tools extend the core packing capabilities by allowing AI assistants to explore directories, read specific files with security scanning, attach external archives, and package codebases into structured "Skills" optimized for the Claude platform.

## Overview of MCP Tools

The Repomix MCP server provides specialized tools that bridge the gap between a local file system and an AI assistant's context. While the core pack tools (`pack_codebase`, `pack_remote_repository`) are designed for bulk ingestion, the File System and Skill tools focus on targeted access, incremental file reading, and structured long-term storage of codebase knowledge.

| Tool Name | Purpose | Key Capability |
| :--- | :--- | :--- |
| `file_system_read_file` | Read a specific file | Includes automatic Secretlint security scanning [src/mcp/tools/fileSystemReadFileTool.ts:93-102]() |
| `file_system_read_directory` | List directory contents | Provides an overview with `[FILE]`/`[DIR]` indicators [src/mcp/tools/fileSystemReadDirectoryTool.ts:71-80]() |
| `read_repomix_output` | Read packed content | Supports partial reading via `startLine` and `endLine` [src/mcp/tools/readRepomixOutputTool.ts:107-141]() |
| `grep_repomix_output` | Search packed content | Regex search with context lines (A/B/C) [src/mcp/tools/grepRepomixOutputTool.ts:166-172]() |
| `generate_skill` | Create a Claude Agent Skill | Generates `.claude/skills/` structure via CLI [src/mcp/tools/generateSkillTool.ts:48-76]() |
| `attach_packed_output` | Link existing output | Extracts metrics and structure from an existing file [src/mcp/tools/attachPackedOutputTool.ts:52-94]() |

Sources: [src/mcp/tools/fileSystemReadFileTool.ts:49-61](), [src/mcp/tools/fileSystemReadDirectoryTool.ts:25-29](), [src/mcp/tools/readRepomixOutputTool.ts:44-58](), [src/mcp/tools/grepRepomixOutputTool.ts:88-102](), [src/mcp/tools/generateSkillTool.ts:48-76](), [src/mcp/tools/attachPackedOutputTool.ts:18-31]()

## Sandbox Mode and Path Scoping

Repomix implements a **Sandbox Mode** (`--sandbox`) to ensure security when the MCP server is used by untrusted agents. In this mode, tools are confined to a specific workspace root, and paths are virtualized to prevent leaking host system information [src/mcp/mcpServer.ts:30-35]().

- **Path Confinement**: The `resolveToolPath` function ensures that in sandbox mode, all paths resolve within the `config.root` [src/mcp/tools/mcpToolRuntime.ts:18-25](). It throws a `PathScopeError` if a path attempts to escape the root [src/mcp/pathScope.js:48-52]().
- **Virtualization**: Paths are converted to virtual paths relative to the root (e.g., `.` instead of `/Users/name/repo`) for display to the agent [src/mcp/pathScope.js:74-78]().
- **Error Masking**: The `sandboxErrorReason` function maps internal Node.js errors (like `ENOENT` or `EACCES`) to safe, path-free descriptions to prevent leaking the host file structure [src/mcp/tools/mcpToolRuntime.ts:39-62]().

Sources: [src/mcp/mcpServer.ts:30-35](), [src/mcp/tools/mcpToolRuntime.ts:18-25](), [src/mcp/tools/mcpToolRuntime.ts:39-62](), [src/mcp/pathScope.js:48-52]()

## File System and Output Tools

These tools provide the AI assistant with the ability to perform targeted exploration and incremental reading of packed data.

### file_system_read_file
This tool reads the content of a single file. In standard mode, it requires an absolute path; in sandbox mode, it uses a relative path from the workspace root [src/mcp/tools/fileSystemReadFileTool.ts:38-46]().

1.  **Path Resolution**: Calls `resolveToolPath` to determine the actual system path and the virtual path for display [src/mcp/tools/fileSystemReadFileTool.ts:69-69]().
2.  **Existence Check**: Verifies the file exists and is not a directory [src/mcp/tools/fileSystemReadFileTool.ts:74-88]().
3.  **Security Scan**: Before returning content, it runs `runSecretLint` using `createSecretLintConfig()` [src/mcp/tools/fileSystemReadFileTool.ts:94-95](). If secrets are detected, the tool returns an error instead of the content [src/mcp/tools/fileSystemReadFileTool.ts:98-102]().
4.  **Metrics**: Returns the content along with file size and line count [src/mcp/tools/fileSystemReadFileTool.ts:105-114]().

Sources: [src/mcp/tools/fileSystemReadFileTool.ts:31-126](), [src/mcp/tools/fileSystemReadFileTool.ts:94-102](), [src/mcp/tools/mcpToolRuntime.ts:18-25]()

### file_system_read_directory
This tool lists the contents of a directory. It is primarily used for exploration within the sandbox [src/mcp/mcpServer.ts:72-75]().

1.  **Path Validation**: Confines the path to the workspace root if sandboxed [src/mcp/tools/fileSystemReadDirectoryTool.ts:49-53]().
2.  **Listing**: Reads directory entries using `fs.readdir` with `withFileTypes: true` [src/mcp/tools/fileSystemReadDirectoryTool.ts:69-69]().
3.  **Formatting**: Entries are sorted and prefixed with `[DIR]` or `[FILE]` to indicate the type [src/mcp/tools/fileSystemReadDirectoryTool.ts:71-80]().

Sources: [src/mcp/tools/fileSystemReadDirectoryTool.ts:24-100](), [src/mcp/mcpServer.ts:72-75]()

### read_repomix_output
Designed for reading Repomix-generated output files, particularly for incremental retrieval of large codebases.

1.  **Path Retrieval**: Uses `getOutputFilePath(outputId)` to retrieve the actual file path from the internal registry [src/mcp/tools/readRepomixOutputTool.ts:64-64]().
2.  **Security Scan for Untrusted Files**: If the file was registered via `attach_packed_output`, it is marked as `requiresSecretScan`. The tool runs `runSecretLint` on every read to ensure no sensitive data is leaked if the external file changed [src/mcp/tools/readRepomixOutputTool.ts:88-97]().
3.  **Line Range Processing**: Supports `startLine` and `endLine` parameters to return specific slices of the file [src/mcp/tools/readRepomixOutputTool.ts:107-141]().

Sources: [src/mcp/tools/readRepomixOutputTool.ts:40-157](), [src/mcp/tools/readRepomixOutputTool.ts:88-97](), [src/mcp/tools/mcpToolRuntime.ts:113-115]()

### grep_repomix_output
This tool searches for patterns in a Repomix output file using JavaScript RegExp syntax.

1.  **Search Execution**: Calls `performGrepSearch` to find matches in the file content [src/mcp/tools/grepRepomixOutputTool.ts:166-172]().
2.  **Context Support**: Allows specifying `beforeLines` and `afterLines` (similar to `grep -A` and `grep -B`) to provide surrounding code context [src/mcp/tools/grepRepomixOutputTool.ts:160-161]().
3.  **Security**: Like `read_repomix_output`, it enforces a secret scan if the file is untrusted [src/mcp/tools/grepRepomixOutputTool.ts:144-157]().

Sources: [src/mcp/tools/grepRepomixOutputTool.ts:84-196](), [src/mcp/tools/grepRepomixOutputTool.ts:144-157]()

### Tool Interaction Diagram: Natural Language to Code Entity (File Reading)

```mermaid
graph TD
    UserNL["User: Read file src/index.ts"] -->|"MCP Request"| McpServer["McpServer (src/mcp/mcpServer.ts)"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        McpServer -->|"Calls file_system_read_file"| RegisterReadFile["registerFileSystemReadFileTool (src/mcp/tools/fileSystemReadFileTool.ts)"]
        RegisterReadFile -->|"Confines Path"| ResolveToolPath["resolveToolPath (src/mcp/tools/mcpToolRuntime.ts)"]
        ResolveToolPath -->|"Validates Scope"| ResolveWithinRoot["resolveWithinRoot (src/mcp/pathScope.js)"]
        RegisterReadFile -->|"Reads content"| FsReadFile["fs.readFile (node:fs/promises)"]
        RegisterReadFile -->|"Scans for secrets"| RunSecretLint["runSecretLint (src/core/security/workers/securityCheckWorker.js)"]
        RegisterReadFile -->|"Builds response"| BuildSuccessResponse["buildMcpToolSuccessResponse (src/mcp/tools/mcpToolRuntime.ts)"]
    end
    
    ResolveWithinRoot -->|"Safe Abs Path"| ResolveToolPath
    FsReadFile -->|"Content"| RegisterReadFile
    RunSecretLint -->|"Scan Result"| RegisterReadFile
    BuildSuccessResponse -->|"MCP Response"| UserNL
```
Sources: [src/mcp/tools/fileSystemReadFileTool.ts:62-125](), [src/mcp/tools/mcpToolRuntime.ts:18-25](), [src/mcp/pathScope.js:48-52]()

---

## Agent Skill Generation

The `generate_skill` tool packages a codebase into a format specifically designed for **Claude Agent Skills**, allowing persistent knowledge across sessions [src/mcp/tools/generateSkillTool.ts:48-76]().

### Implementation Detail
The `registerGenerateSkillTool` function registers this tool [src/mcp/tools/generateSkillTool.ts:48-76](). It triggers a specialized pipeline:

-   **Tech Stack Detection**: Identifies languages and frameworks by parsing dependency files like `package.json`, `requirements.txt`, `go.mod`, etc. [src/core/skill/skillTechStack.ts:26-38](). The `detectTechStack` function groups these by package directory [tests/core/skill/skillTechStack.test.ts:126-136]().
-   **Framework Identification**: Specific logic identifies frameworks such as React, Vue, Express, or Hono based on dependency names [src/core/skill/skillTechStack.ts:52-62]().
-   **CLI Execution**: Triggers `runCli` with the `skillGenerate` option [src/mcp/tools/generateSkillTool.ts:120-130]().
-   **Output Writing**: `writeSkillOutput` creates the standardized directory structure under `.claude/skills/<skill-name>/` [src/core/skill/writeSkillOutput.ts:17-45]().

Sources: [src/mcp/tools/generateSkillTool.ts:48-76](), [src/core/skill/skillTechStack.ts:26-38](), [src/core/skill/writeSkillOutput.ts:17-45]()

### Generated Structure
The output follows a strict hierarchy [src/core/skill/writeSkillOutput.ts:32-48]():
-   `SKILL.md`: Entry point with metadata and usage instructions [src/core/skill/skillStyle.ts:7-42]().
-   `references/summary.md`: Statistics and project purpose [src/core/skill/skillSectionGenerators.ts:13-48]().
-   `references/project-structure.md`: Directory tree with line counts [src/core/skill/skillSectionGenerators.ts:54-71]().
-   `references/files.md`: The consolidated codebase content [src/core/skill/skillSectionGenerators.ts:77-94]().
-   `references/tech-stacks.md`: Detected languages, frameworks, and dependencies [src/core/skill/skillTechStack.ts:14-23]().

Sources: [src/core/skill/writeSkillOutput.ts:32-48](), [src/core/skill/skillStyle.ts:7-42](), [src/core/skill/skillSectionGenerators.ts:13-94]()

### Tool Interaction Diagram: Natural Language to Code Entity (Skill Generation)

```mermaid
graph TD
    UserNL["User: Generate agent skill for this codebase"] -->|"MCP Request"| McpServer["McpServer (src/mcp/mcpServer.ts)"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        McpServer -->|"Calls generate_skill"| RegisterGenerateSkill["registerGenerateSkillTool (src/mcp/tools/generateSkillTool.ts)"]
        RegisterGenerateSkill -->|"Executes CLI"| RunCli["runCli (src/cli/cliRun.js)"]
        RunCli -->|"Detects Tech Stack"| DetectTechStack["detectTechStack (src/core/skill/skillTechStack.ts)"]
        RegisterGenerateSkill -->|"Writes Output"| WriteSkillOutput["writeSkillOutput (src/core/skill/writeSkillOutput.ts)"]
    end
    
    DetectTechStack -->|"Tech Stack Info"| RunCli
    WriteSkillOutput -->|"Skill Files (.claude/skills/)"| UserNL
```
Sources: [src/mcp/tools/generateSkillTool.ts:48-76](), [src/core/skill/skillTechStack.ts:26-38](), [src/core/skill/writeSkillOutput.ts:17-45]()

---

## Output Management and Attachment

The `attach_packed_output` tool allows an AI to work with existing Repomix output files that were generated outside the current MCP session [src/mcp/tools/attachPackedOutputTool.ts:18-31]().

### attach_packed_output
This tool resolves a path to a Repomix output file (XML, Markdown, JSON, or Plain Text) and extracts its metrics and structure without re-packing the repository [src/mcp/tools/attachPackedOutputTool.ts:52-94]().

1.  **Format Detection**: Identifies the format via file extension or by looking for default filenames in a directory [src/mcp/tools/attachPackedOutputTool.ts:52-94]().
2.  **Metric Extraction**: Uses regex-based parsers like `extractFileMetricsXml` [src/mcp/tools/attachPackedOutputTool.ts:166-179]() or `extractFileMetricsMarkdown` [src/mcp/tools/attachPackedOutputTool.ts:184-199]() to calculate file counts and character lengths.
3.  **Registration**: Uses `registerOutputFile` with `requiresSecretScan: true` [src/mcp/tools/mcpToolRuntime.ts:102-104](). This ensures that the content is scanned for secrets every time it is read via `read_repomix_output` or `grep_repomix_output`, protecting against malicious modifications to the external file [src/mcp/tools/readRepomixOutputTool.ts:88-97]().

Sources: [src/mcp/tools/attachPackedOutputTool.ts:18-124](), [src/mcp/tools/mcpToolRuntime.ts:102-104](), [src/mcp/tools/readRepomixOutputTool.ts:88-97]()

### Output Lifecycle and Registry
The `mcpToolRuntime.ts` manages a runtime registry for output files. When a tool like `pack_codebase` or `attach_packed_output` is called, it generates a unique `outputId` using `generateOutputId()` [src/mcp/tools/mcpToolRuntime.ts:159-161]() and registers the path using `registerOutputFile(id, filePath, requiresSecretScan)` [src/mcp/tools/mcpToolRuntime.ts:102-104]().

```mermaid
sequenceDiagram
    participant Tool as attach_packed_output (src/mcp/tools/attachPackedOutputTool.ts)
    participant Registry as outputFileRegistry (src/mcp/tools/mcpToolRuntime.ts)
    participant Reader as read_repomix_output (src/mcp/tools/readRepomixOutputTool.ts)
    participant Security as runSecretLint (src/core/security/workers/securityCheckWorker.js)

    Tool->>Registry: registerOutputFile(id, path, requiresSecretScan=true)
    Note over Registry: Stores path and scan flag
    Reader->>Registry: getOutputFilePath(id)
    Registry-->>Reader: path
    Reader->>Registry: requiresSecretScan(id)
    Registry-->>Reader: true
    Reader->>Security: runSecretLint(path, content)
    Security-->>Reader: Scan Result
```
Sources: [src/mcp/tools/mcpToolRuntime.ts:98-115](), [src/mcp/tools/readRepomixOutputTool.ts:88-97]()

---

## Security Scanning in MCP
Security is enforced at multiple levels in the MCP implementation.

-   **Forced Security Checks**: When `pack_codebase` [src/mcp/tools/packCodebaseTool.ts:168-168]() or `pack_remote_repository` [src/mcp/tools/packRemoteRepositoryTool.ts:107-107]() are called, `securityCheck: true` is explicitly passed to the CLI options.
-   **File-Level Protection**: Tools reading the file system directly (`file_system_read_file`) or indirectly (`read_repomix_output`, `grep_repomix_output` for attached files) run standalone `runSecretLint` checks. If issues are found, content is blocked [src/mcp/tools/fileSystemReadFileTool.ts:98-102](), [src/mcp/tools/readRepomixOutputTool.ts:89-97](), [src/mcp/tools/grepRepomixOutputTool.ts:145-157]().

Sources: [src/mcp/tools/fileSystemReadFileTool.ts:98-102](), [src/mcp/tools/readRepomixOutputTool.ts:89-97](), [src/mcp/tools/grepRepomixOutputTool.ts:145-157]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [website/README.md](website/README.md)
- [website/client/src/de/guide/development/index.md](website/client/src/de/guide/development/index.md)
- [website/client/src/en/guide/development/index.md](website/client/src/en/guide/development/index.md)
- [website/client/src/es/guide/development/index.md](website/client/src/es/guide/development/index.md)
- [website/client/src/fr/guide/development/index.md](website/client/src/fr/guide/development/index.md)
- [website/client/src/hi/guide/development/index.md](website/client/src/hi/guide/development/index.md)
- [website/client/src/id/guide/development/index.md](website/client/src/id/guide/development/index.md)
- [website/client/src/it/guide/development/index.md](website/client/src/it/guide/development/index.md)
- [website/client/src/ja/guide/development/index.md](website/client/src/ja/guide/development/index.md)
- [website/client/src/ko/guide/development/index.md](website/client/src/ko/guide/development/index.md)
- [website/client/src/pt-br/guide/development/index.md](website/client/src/pt-br/guide/development/index.md)
- [website/client/src/ru/guide/development/index.md](website/client/src/ru/guide/development/index.md)
- [website/client/src/tr/guide/development/index.md](website/client/src/tr/guide/development/index.md)
- [website/client/src/zh-cn/guide/development/index.md](website/client/src/zh-cn/guide/development/index.md)
- [website/client/src/zh-tw/guide/development/index.md](website/client/src/zh-tw/guide/development/index.md)

</details>



This document provides a high-level overview of the Repomix development lifecycle, encompassing the build system, testing infrastructure, CI/CD pipelines, and development practices. It serves as a guide for contributors to understand how the project is maintained and deployed across various platforms.

For detailed technical implementation of each area, please refer to the child pages:
- [Build System and Testing](#8.1) — Explain TypeScript compilation, vitest testing, test utilities and fixtures, test matrix, and coverage reporting
- [CI/CD Pipeline](#8.2) — Detail GitHub Actions workflows for linting, testing, publishing, Docker builds, CodeQL, and website/browser CI
- [Performance and Optimization](#8.3) — Discuss worker pool tuning, concurrency limits, template caching, memory benchmark tooling, and PR benchmark workflow
- [Development Guidelines](#8.4) — Coding standards, commit conventions, DI patterns, PR requirements, agent workflows (`.agents/`, `.claude/`), devcontainer, IDE rules

---

## Build System and Tooling

Repomix is built using TypeScript, targeting multiple JavaScript runtimes including Node.js and Bun. The build process is designed to produce both a library and a CLI executable. The core build process uses the TypeScript compiler to generate JavaScript files via `npm run build` [website/client/src/en/guide/development/index.md:56](), with the CLI entry point located at `bin/repomix.cjs`.

Repomix employs a multi-layered linting approach to ensure code quality and security, including Biome for formatting and style checks [CONTRIBUTING.md:61-66](), Oxlint, TypeScript static type checks, and Secretlint. For more details on compilation settings and linting configurations, see **[Build System and Testing](#8.1)**.

Sources: [CONTRIBUTING.md:61-66](), [website/client/src/en/guide/development/index.md:56]()

---

## Testing Strategy

The testing infrastructure is built on **Vitest**, focusing on high coverage across a test matrix of operating systems (Ubuntu, Windows, macOS) and runtime environments [CONTRIBUTING.md:69-70](). 

Beyond functional unit and integration testing, the repository features specialized performance and memory benchmarking tools that track memory usage, garbage collection behavior, and performance regressions on pull requests. For details on test organization and coverage reporting, see **[Build System and Testing](#8.1)**. For performance optimization details, see **[Performance and Optimization](#8.3)**.

Sources: [CONTRIBUTING.md:69-70]()

---

## CI/CD Pipeline Architecture

The project utilizes GitHub Actions workflows to automate the entire lifecycle from pull request validation to multi-platform deployment. Continuous Integration workflows execute linters and the multi-OS test matrix on pushes and pull requests to `main`, while specialized workflows perform CodeQL security analysis.

Repomix is continuously deployed through several channels, including npm publishing with provenance support [website/client/src/en/guide/development/index.md:179-181](), multi-architecture Docker images pushed to GHCR, GitHub Actions composite actions, and automated configuration JSON schema updates. For a deep dive into workflow definitions and publishing security, see **[CI/CD Pipeline](#8.2)**.

Sources: [website/client/src/en/guide/development/index.md:179-181]()

---

## System-to-Code Mapping

The following diagrams illustrate how the CI/CD pipelines and automation scripts interact with the codebase execution targets.

### CI/CD Pipeline Flow
```mermaid
graph TD
    subgraph "Workflows [.github/workflows/]"
        CI["ci.yml"]
        DOCKER["docker.yml"]
        BENCH["benchmark.yml"]
        PERF["perf-benchmark.yml"]
    end

    subgraph "Execution & Distribution"
        VT["vitest (npm run test)"]
        BUILD["npm run build"]
        GHCR["ghcr.io/yamadashy/repomix"]
        MEM_TEST["memory-test.js"]
        PERF_RUN["bench-run.mjs"]
    end

    CI -->|"Triggers"| VT
    CI -->|"Runs"| BUILD
    DOCKER -->|"Pushes"| GHCR
    BENCH -->|"Runs"| MEM_TEST
    PERF -->|"Runs"| PERF_RUN
```
Sources: [CONTRIBUTING.md:73](), [website/client/src/en/guide/development/index.md:56]()

### Automation and Maintenance
```mermaid
graph LR
    subgraph "Triggers"
        PUSH["push: main"]
        PR["pull_request"]
        ISSUE_OPENED["issues: opened"]
        ISSUE_COMMENT["issue_comment"]
        PR_REVIEW["pull_request_review"]
    end

    subgraph "Quality & Maintenance"
        SCHEMA["schema-update.yml"]
        CODEQL["codeql.yml"]
        CLAUDE_REVIEW["claude-code-review.yml"]
        CLAUDE_ISSUE_TRIAGE["claude-issue-triage.yml"]
        CLAUDE_SIMILAR_ISSUES["claude-issue-similar.yml"]
        CLAUDE_CODE["claude.yml"]
    end

    subgraph "Tools"
        QL["CodeQL Analyze"]
        GEN_SCHEMA["website-generate-schema"]
        CLAUDE_ACTION["anthropics/claude-code-action"]
    end

    PUSH --> SCHEMA
    SCHEMA --> GEN_SCHEMA

    PR --> CODEQL
    CODEQL --> QL

    PR --> CLAUDE_REVIEW
    CLAUDE_REVIEW --> CLAUDE_ACTION

    ISSUE_OPENED --> CLAUDE_ISSUE_TRIAGE
    CLAUDE_ISSUE_TRIAGE --> CLAUDE_ACTION

    ISSUE_OPENED --> CLAUDE_SIMILAR_ISSUES
    CLAUDE_SIMILAR_ISSUES --> CLAUDE_ACTION

    ISSUE_COMMENT --> CLAUDE_CODE
    PR_REVIEW --> CLAUDE_CODE
    CLAUDE_CODE --> CLAUDE_ACTION
```
Sources: [website/client/src/en/guide/development/index.md:179-181]()

---

## Development Guidelines

Contributors are expected to follow established standards to maintain consistency across the project, including Biome linting and formatting rules [CONTRIBUTING.md:61-62](), dependency injection patterns for testability, and Conventional Commits.

The contributor workflow starts by cloning the repository and running `npm install` [CONTRIBUTING.md:36-38](), followed by local development using `npm run repomix` [CONTRIBUTING.md:43]() or containerized setups. Before submitting pull requests, developers must validate their code using `npm run test` and `npm run lint` [CONTRIBUTING.md:27-28](). AI automation via Claude is also integrated for automated PR reviews and issue triage. For comprehensive coding standards, `.agents/`/`.claude/` agent workflows, and PR requirements, see **[Development Guidelines](#8.4)**.

Sources: [CONTRIBUTING.md:27-28](), [CONTRIBUTING.md:36-38](), [CONTRIBUTING.md:43](), [CONTRIBUTING.md:61-62](), [CONTRIBUTING.md:69-70]()

---

# Page: Build System and Testing

# Build System and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/package-lock.json](browser/package-lock.json)
- [browser/package.json](browser/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/metrics/calculateFileMetrics.ts](src/core/metrics/calculateFileMetrics.ts)
- [src/core/metrics/tokenCountCache.ts](src/core/metrics/tokenCountCache.ts)
- [src/shared/tmpDir.ts](src/shared/tmpDir.ts)
- [tests/core/file/fileSearch.gitignoreBackslash.test.ts](tests/core/file/fileSearch.gitignoreBackslash.test.ts)
- [tests/core/metrics/calculateFileMetrics.test.ts](tests/core/metrics/calculateFileMetrics.test.ts)
- [tests/core/metrics/tokenCountCache.test.ts](tests/core/metrics/tokenCountCache.test.ts)
- [tests/fixtures/gitignore/data-formulator.gitignore](tests/fixtures/gitignore/data-formulator.gitignore)
- [tests/shared/tmpDir.test.ts](tests/shared/tmpDir.test.ts)
- [tests/testing/testUtils.ts](tests/testing/testUtils.ts)
- [tests/testing/vitestSetup.ts](tests/testing/vitestSetup.ts)
- [typos.toml](typos.toml)
- [vitest.config.ts](vitest.config.ts)
- [website/client/package-lock.json](website/client/package-lock.json)
- [website/client/package.json](website/client/package.json)
- [website/client/tsconfig.json](website/client/tsconfig.json)
- [website/client/tsconfig.node.json](website/client/tsconfig.node.json)
- [website/server/package-lock.json](website/server/package-lock.json)
- [website/server/package.json](website/server/package.json)

</details>



## Purpose and Scope

This document details the build toolchain and testing infrastructure for the Repomix codebase. It covers TypeScript compilation targets, script definitions, Vitest testing configurations, test utilities and fixtures (`tests/testing/testUtils.ts`), cross-platform and runtime test matrices (Node.js and Bun across OS combinations), coverage reporting, and integrated code quality tools.

Sources: [vitest.config.ts:1-17](), [tests/testing/testUtils.ts:1-67]()

---

## Build Toolchain Architecture

The Repomix project utilizes targeted compilation scripts for its distribution artifacts. The primary build process converts modern TypeScript source code into standard JavaScript modules under the `lib/` directory using the TypeScript compiler `tsc` driven by build configurations.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PkgJson["package.json"]
        TSBuild["tsconfig.build.json"]
        TSC["tsc"]
        BinScript["bin/repomix.cjs"]
        LibOut["lib/index.js"]
    end

    PkgJson -->|"npm_run_build"| TSBuild
    TSBuild --> TSC
    TSC --> LibOut
    BinScript --> LibOut

    subgraph "Natural Language Space"
        CLI["CLI_Tool_Compilation"]
        Artifacts["Distributable_Artifacts"]
    end

    CLI -.-> PkgJson
    Artifacts -.-> LibOut
```

Sources: [package.json:24-24]()

---

## TypeScript Compilation

The CLI tool compilation pipeline is driven by scripts defined in project configurations and customized via `tsconfig.build.json` and `tsconfig.json`.

### Build Scripts and Configuration

- **Build Script**: `npm run build` deletes the previous `lib` output directory via `rimraf lib` and invokes `tsc -p tsconfig.build.json` [package.json:24-24]().
- **Bun Build**: `bun run build` provides an identical compilation flow using the Bun runtime [package.json:25-25]().
- **Compiler Options**: `tsconfig.build.json` anchors compilation at `./src`, removing comments (`"removeComments": true`) and omitting declarations or source maps unfit for release while leveraging strict type-checking flags. `tsconfig.json` defines base options including NodeNext modules and strict typing.

Sources: [package.json:24-25]()

---

## Testing Infrastructure

Repomix relies on **Vitest** as its primary test runner, configured via `vitest.config.ts` [vitest.config.ts:1-17](). Tests are structured to validate individual modules, integration behaviors, and edge cases across operating systems.

```mermaid
graph TD
    subgraph "Code Entity Space"
        VitestRunner["vitest.config.ts"]
        TestUtils["tests/testing/testUtils.ts"]
        GitignoreTest["tests/core/file/fileSearch.gitignoreBackslash.test.ts"]
        MockCfg["createMockConfig"]
        WriteFix["writeFixture"]
        TokenCacheTest["tests/core/metrics/tokenCountCache.test.ts"]
        CalculateMetricsTest["tests/core/metrics/calculateFileMetrics.test.ts"]
        TmpDirTest["tests/shared/tmpDir.test.ts"]
    end

    VitestRunner --> GitignoreTest
    VitestRunner --> TokenCacheTest
    VitestRunner --> CalculateMetricsTest
    VitestRunner --> TmpDirTest

    GitignoreTest --> TestUtils
    TestUtils --> MockCfg
    TestUtils --> WriteFix

    subgraph "Natural Language Space"
        TestEngine["Vitest_Execution_Engine"]
        FixtureSpace["Temporary_Directory_Fixtures"]
    end

    TestEngine -.-> VitestRunner
    FixtureSpace -.-> WriteFix
```

Sources: [vitest.config.ts:1-17](), [tests/testing/testUtils.ts:1-67](), [tests/core/file/fileSearch.gitignoreBackslash.test.ts:1-105](), [tests/core/metrics/tokenCountCache.test.ts:1-200](), [tests/core/metrics/calculateFileMetrics.test.ts:1-100](), [tests/shared/tmpDir.test.ts:1-13]()

---

## Test Utilities and Fixtures

To facilitate robust unit and integration testing without disk clutter, `tests/testing/testUtils.ts` exposes helper utilities:
- `createMockConfig(config)`: Generates merged configuration objects adhering to `RepomixConfigMerged` by layering partial overrides over `defaultConfig` [tests/testing/testUtils.ts:17-50]().
- `writeFixture(rootDir, files)`: Writes a flat dictionary of relative paths to file contents into a temporary directory tree for search and parsing tests [tests/testing/testUtils.ts:61-67]().
- **Platform Flags**: Exposes boolean constants like `isWindows`, `isMac`, and `isLinux` for platform-specific test gating [tests/testing/testUtils.ts:52-54]().

Sources: [tests/testing/testUtils.ts:1-67]()

---

## Specialized Testing Examples

- **Behavior-Level Regression Specs**: Specialized test suites like `tests/core/file/fileSearch.gitignoreBackslash.test.ts` enforce correctness for complex gitignore patterns (such as backslash escapes from real-world repositories like `microsoft/data-formulator`) across platforms [tests/core/file/fileSearch.gitignoreBackslash.test.ts:1-105](). The `data-formulator.gitignore` fixture is used to ensure real-world scenarios are covered [tests/core/file/fileSearch.gitignoreBackslash.test.ts:68-71]().
- **Token Count Cache Tests**: `tests/core/metrics/tokenCountCache.test.ts` verifies the functionality of the token count cache, including its persistence, eviction policy, and interaction with temporary directories [tests/core/metrics/tokenCountCache.test.ts:1-200](). This includes testing `tokenCountCacheFileExistsSync` and `tokenCountCacheSeenMarkerExistsSync` [src/core/metrics/tokenCountCache.ts:92-99](), [src/core/metrics/tokenCountCache.ts:151-158]().
- **File Metrics Calculation Tests**: `tests/core/metrics/calculateFileMetrics.test.ts` ensures accurate calculation of file metrics, including token counts and other relevant statistics [tests/core/metrics/calculateFileMetrics.test.ts:1-100]().
- **Temporary Directory Management Tests**: `tests/shared/tmpDir.test.ts` validates the creation and cleanup of temporary directories used by Repomix [tests/shared/tmpDir.test.ts:1-13]().

Sources: [tests/core/file/fileSearch.gitignoreBackslash.test.ts:1-105](), [tests/core/file/fileSearch.gitignoreBackslash.test.ts:68-71](), [tests/core/metrics/tokenCountCache.test.ts:1-200](), [src/core/metrics/tokenCountCache.ts:92-99](), [src/core/metrics/tokenCountCache.ts:151-158](), [tests/core/metrics/calculateFileMetrics.test.ts:1-100](), [tests/shared/tmpDir.test.ts:1-13]()

---

## Test Matrix and Execution Environments

The continuous integration architecture ensures cross-platform and cross-runtime correctness by executing the test suite across multiple combinations of runtimes and operating systems.

| Matrix Dimension | Target Values |
|------------------|---------------|
| **Runtimes** | Node.js (`>=22.0.0`), Bun (`>=1.0.0`) |
| **Operating Systems** | `ubuntu-latest`, `windows-latest`, `macos-latest` |
| **Execution Scripts** | `npm run test` (Vitest run), `npm run test-coverage` |

Sources: [package.json:31-32](), [package.json:61-64]()

---

## Coverage Reporting

Code coverage is handled via Vitest’s integrated coverage provider (`@vitest/coverage-v8`), configured in `vitest.config.ts` [vitest.config.ts:9-13]().

- **Execution**: Run via `npm run test-coverage`, which invokes `vitest run --coverage` [package.json:32-32]().
- **Scope**: Targets source files under `src/**/*` while excluding top-level entrypoints and type definitions to maintain metric accuracy [vitest.config.ts:10-11]().

Sources: [vitest.config.ts:9-13](), [package.json:32-32]()

---

## Linting and Code Quality Tools

Code quality is enforced via a multi-tool linting suite executed prior to build and test finalization.

| Tool | Script Command | Purpose |
|------|----------------|---------|
| **Biome** | `node --run lint-biome` (`biome check --write`) | Fast style linting and formatting across the monorepo [package.json:27-27]() |
| **oxlint** | `node --run lint-oxlint` (`oxlint --fix`) | High-performance Rust-based linter [package.json:28-28]() |
| **TypeScript** | `node --run lint-ts` (`tsc --noEmit`) | Strict type checking without emitting files [package.json:29-29]() |
| **Secretlint** | `node --run lint-secretlint` | Scans files against `.gitignore` to prevent secret leakage [package.json:30-30]() |
| **Typos** | `typos` | Source code spell checker configured via `typos.toml` [typos.toml:1-19]() |

Sources: [package.json:26-30](), [typos.toml:1-19]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/init-firewall.sh](.devcontainer/init-firewall.sh)
- [.github/ISSUE_TEMPLATE/01_feature_request.yml](.github/ISSUE_TEMPLATE/01_feature_request.yml)
- [.github/ISSUE_TEMPLATE/02_bug_report.yml](.github/ISSUE_TEMPLATE/02_bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/actions/repomix/action.yml](.github/actions/repomix/action.yml)
- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/ci-browser.yml](.github/workflows/ci-browser.yml)
- [.github/workflows/ci-quality.yml](.github/workflows/ci-quality.yml)
- [.github/workflows/ci-website.yml](.github/workflows/ci-website.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude-issue-similar.yml](.github/workflows/claude-issue-similar.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/jev-issue-labeler.yml](.github/workflows/jev-issue-labeler.yml)
- [.github/workflows/jev-pr-labeler.yml](.github/workflows/jev-pr-labeler.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pack-repository.yml](.github/workflows/pack-repository.yml)
- [.github/workflows/perf-benchmark-history.yml](.github/workflows/perf-benchmark-history.yml)
- [.github/workflows/perf-benchmark.yml](.github/workflows/perf-benchmark.yml)
- [.github/workflows/pinact.yml](.github/workflows/pinact.yml)
- [.github/workflows/schema-update.yml](.github/workflows/schema-update.yml)
- [.github/workflows/test-action.yml](.github/workflows/test-action.yml)
- [.github/zizmor.yml](.github/zizmor.yml)
- [scripts/bench-cores.sh](scripts/bench-cores.sh)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for Repomix, detailing the GitHub Actions workflows that automate code quality enforcement, testing, building, deployment across multiple distribution channels, security analysis, and AI assistance. For information about the build system and testing configuration, see [Build System and Testing](8.1). For deployment infrastructure specifics for the website, see [Cloud Deployment](4.3).

The CI/CD pipeline encompasses:
- **Quality Gates**: Linting with multiple tools (Biome, Oxlint, TypeScript, Secretlint, actionlint, zizmor, and typos) [.github/workflows/ci.yml:26-85](), [.github/workflows/ci-quality.yml:22-55]().
- **Testing**: Multi-platform and multi-runtime test matrix (Node.js and Bun) across Ubuntu, macOS, and Windows [.github/workflows/ci.yml:88-125]().
- **Build Verification**: Cross-platform build validation and performance benchmarking [.github/workflows/ci.yml:158-206](), [.github/workflows/perf-benchmark.yml:60-114]().
- **Publishing**: Automated deployment to npm (with provenance and strict three-job isolation) and Docker registries (multi-arch via digest merging) [.github/workflows/npm-publish.yml:1-171](), [.github/workflows/docker.yml:1-145]().
- **AI Automation**: Claude-powered code review, issue triage, and similar issue discovery using a secure two-phase least-privilege pattern [.github/workflows/claude-code-review.yml:1-52](), [.github/workflows/claude-issue-similar.yml:1-138]().

Sources: [.github/workflows/ci.yml:1-206](), [.github/workflows/ci-quality.yml:1-55](), [.github/workflows/npm-publish.yml:1-171](), [.github/workflows/docker.yml:1-145]()

---

## CI/CD Architecture Overview

The following diagram illustrates the relationship between GitHub events and the automated workflows, mapping natural language concepts directly to workflow file entities and job definitions.

Title: "Repomix Workflow Event Mapping to Workflow Entities"
```mermaid
graph TB
    subgraph "Trigger_Events"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
        Release["Release Published"]
        Manual["Manual Dispatch"]
        IssueEvent["Issue/PR Comment"]
    end
    
    subgraph "CI_Workflows"
        CI["ci.yml<br/>(lint-biome, test, build-and-run)"]
        CIQuality["ci-quality.yml<br/>(lint-actionlint, lint-zizmor, check-typos)"]
        Docker["docker.yml<br/>(build, merge)"]
        CodeQL["codeql.yml<br/>(analyze)"]
        PerfBench["perf-benchmark.yml<br/>(benchmark, comment)"]
        PerfBenchHistory["perf-benchmark-history.yml<br/>(benchmark, store)"]
        PackRepo["pack-repository.yml<br/>(pack-repo)"]
        CIWebsite["ci-website.yml<br/>(build-website)"]
        CIBrowser["ci-browser.yml<br/>(build-browser)"]
    end
    
    subgraph "CD_Workflows"
        NPMPublish["npm-publish.yml<br/>(check, build, publish)"]
    end
    
    subgraph "Automation"
        Claude["claude.yml<br/>(claude)"]
        ClaudeReview["claude-code-review.yml<br/>(claude-review)"]
        ClaudeSimilar["claude-issue-similar.yml<br/>(find, comment)"]
        SchemaUpdate["schema-update.yml<br/>(generate-schema)"]
        Autofix["autofix.yml<br/>(autofix)"]
        Pinact["pinact.yml<br/>(pin-actions)"]
        JevIssueLabeler["jev-issue-labeler.yml<br/>(label-issue)"]
        JevPRLabeler["jev-pr-labeler.yml<br/>(label-pr)"]
    end
    
    PushMain --> CI
    PushMain --> CIQuality
    PushMain --> Docker
    PushMain --> SchemaUpdate
    PushMain --> PerfBenchHistory
    PushMain --> PackRepo
    PushMain --> CIWebsite
    PushMain --> CIBrowser
    PushMain --> Autofix
    PushMain --> Pinact
    
    PullRequest --> CI
    PullRequest --> CIQuality
    PullRequest --> Docker
    PullRequest --> ClaudeReview
    PullRequest --> PerfBench
    PullRequest --> PackRepo
    PullRequest --> CIWebsite
    PullRequest --> CIBrowser
    
    Release --> NPMPublish
    Release --> Docker
    
    Manual --> NPMPublish
    Manual --> SchemaUpdate
    Manual --> PackRepo
    Manual --> CIWebsite
    Manual --> CIBrowser
    Manual --> Autofix
    Manual --> Pinact
    
    IssueEvent --> Claude
    IssueEvent --> ClaudeSimilar
    IssueEvent --> JevIssueLabeler
    IssueEvent --> JevPRLabeler
```

Sources: [.github/workflows/ci.yml:3-20](), [.github/workflows/ci-quality.yml:3-17](), [.github/workflows/docker.yml:3-19](), [.github/workflows/claude-code-review.yml:3-5](), [.github/workflows/perf-benchmark.yml:3-5](), [.github/workflows/claude.yml:3-11](), [.github/workflows/claude-issue-similar.yml:3-5](), [.github/workflows/schema-update.yml:3-7](), [.github/workflows/perf-benchmark-history.yml:3-9](), [.github/workflows/pack-repository.yml:3-8]()

---

## Continuous Integration: Main CI and Quality Workflows

The primary CI workflow is defined in [.github/workflows/ci.yml]() and executes on every push to `main` and all pull requests (excluding documentation and website changes via `paths-ignore`) [.github/workflows/ci.yml:6-19](). Additionally, [.github/workflows/ci-quality.yml]() enforces GitHub Actions security and repo-wide typo checks [.github/workflows/ci-quality.yml:1-55]().

### Linting Phase

The linting phase runs multiple static analysis tools in parallel to enforce code quality standards:

| Job | Tool | Target | Command / Action |
|-----|------|-------|------------------|
| `lint-biome` | Biome | All JS/TS | `node --run lint-biome` [.github/workflows/ci.yml:39]() |
| `lint-oxlint` | Oxlint | All JS/TS | `node --run lint-oxlint` [.github/workflows/ci.yml:54]() |
| `lint-ts` | TypeScript | All TS | `node --run lint-ts` [.github/workflows/ci.yml:69]() |
| `lint-secretlint` | Secretlint | Secrets/Credentials | `node --run lint-secretlint` [.github/workflows/ci.yml:84]() |
| `lint-actionlint` | actionlint | Workflow YAMLs | `rhysd/actionlint` [.github/workflows/ci-quality.yml:22-32]() |
| `lint-zizmor` | zizmor | Actions Security | `zizmorcore/zizmor-action` [.github/workflows/ci-quality.yml:34-47]() |
| `check-typos` | typos | Spellcheck | `crate-ci/typos` [.github/workflows/ci-quality.yml:48-55]() |

Title: "Linting Execution Pipeline and Code Entity Mapping"
```mermaid
graph LR
    Start["CI Triggered<br/>ci.yml"] --> Setup["Setup Node.js<br/>actions/setup-node"]
    Setup --> Install["npm ci"]
    Install --> Parallel["Run Jobs in Parallel"]
    
    Parallel --> Biome["lint-biome<br/>node --run lint-biome"]
    Parallel --> Oxlint["lint-oxlint<br/>node --run lint-oxlint"]
    Parallel --> TS["lint-ts<br/>node --run lint-ts"]
    Parallel --> Secret["lint-secretlint<br/>node --run lint-secretlint"]
    
    Biome --> Check1["git diff --exit-code"]
    Oxlint --> Check2["git diff --exit-code"]
    TS --> Validate["Type Validation"]
    Secret --> ScanResults["Security Scan"]
```

Sources: [.github/workflows/ci.yml:26-85](), [.github/workflows/ci-quality.yml:21-55]()

### Testing Matrix

The testing phase validates functionality across multiple environments using a comprehensive matrix strategy covering OS (`ubuntu-latest`, `windows-latest`, `macos-latest`) and Node.js (`22.x`, `24.x`, `26.x`) versions [.github/workflows/ci.yml:88-92]().

Title: "Test Matrix Coverage Architecture"
```mermaid
graph TB
    subgraph "Node_Testing_Job_test"
        UbuntuNode["ubuntu-latest<br/>Node 22.x, 24.x, 26.x"]
        WinNode["windows-latest<br/>Node 22.x, 24.x, 26.x"]
        MacNode["macos-latest<br/>Node 22.x, 24.x, 26.x"]
    end
    
    subgraph "Bun_Testing_Job_test-bun"
        BunUbuntu["ubuntu-latest<br/>Bun latest"]
        BunWin["windows-latest<br/>Bun latest"]
        BunMac["macos-latest<br/>Bun latest"]
    end
```

The test execution uses `vitest` via the `test` script:
`node --run test -- --reporter=verbose` [.github/workflows/ci.yml:102]().

**Coverage Collection**: A dedicated `test-coverage` job runs on Ubuntu, generating coverage reports, uploading to CodeCov [.github/workflows/ci.yml:145-150](), and publishing JUnit test results via `codecov/test-results-action` [.github/workflows/ci.yml:151-157]().

Sources: [.github/workflows/ci.yml:86-158]()

### Build and Run Verification

Build verification ensures the application compiles and executes correctly across all target platforms and runtimes (`build-and-run` and `build-and-run-bun`) [.github/workflows/ci.yml:158-206]().

**Build Commands**:
1. `node --run build -- --sourceMap --declaration` [.github/workflows/ci.yml:174]()
2. `npm prune --omit=dev` [.github/workflows/ci.yml:176]()
3. `node bin/repomix.cjs` [.github/workflows/ci.yml:177]()
4. `node bin/repomix.cjs --version` [.github/workflows/ci.yml:178]()

Sources: [.github/workflows/ci.yml:159-206]()

---

## Continuous Deployment: Release Pipeline

### npm Publishing with Provenance

The `npm-publish.yml` workflow handles publishing the `repomix` package to npm [.github/workflows/npm-publish.yml:1](). To maximize supply chain security, the workflow is strictly split into three isolated jobs:

1. **`check`**: Runs linting and the test suite over the entire dependency tree [.github/workflows/npm-publish.yml:32-60](). Holds *no* publish permissions and never touches the tarball.
2. **`build`**: Produces the package tarball via `npm pack` [.github/workflows/npm-publish.yml:61-136](). It verifies that the version is not already published (`npm view`) [.github/workflows/npm-publish.yml:100-108](), checks npm audit signatures (`npm audit signatures`) [.github/workflows/npm-publish.yml:110-115](), and exports the tarball SHA256 digest as a job output [.github/workflows/npm-publish.yml:71]().
3. **`publish`**: Holds `id-token: write` permissions for OIDC trusted publishing [.github/workflows/npm-publish.yml:143-146](). It deliberately performs **no checkout** and runs **no `npm ci`** [.github/workflows/npm-publish.yml:148-151](); it downloads the artifact, cryptographically verifies its SHA256 digest against the output from the build job [.github/workflows/npm-publish.yml:160-164](), and publishes to npm with provenance [.github/workflows/npm-publish.yml:1-171]().

Title: "npm Publishing Three-Job Isolation and Data Flow"
```mermaid
graph TD
    subgraph "Job_Check"
        CheckCheckout["Checkout"] --> CheckInstall["npm ci"]
        CheckInstall --> CheckLint["node --run lint"]
        CheckLint --> CheckTest["node --run test-coverage"]
    end
    
    subgraph "Job_Build"
        BuildCheckout["Checkout"] --> BuildInstall["npm ci"]
        BuildInstall --> BuildView["npm view repomix@version"]
        BuildView --> BuildAudit["npm audit signatures"]
        BuildAudit --> BuildPack["npm pack --pack-destination ."]
        BuildPack --> BuildOutput["Export sha256 and Tarball Artifact"]
    end
    
    subgraph "Job_Publish"
        PubDownload["Download Artifact"] --> PubVerify["sha256sum --check --strict"]
        PubVerify --> PubNodeSetup["Setup Node.js"]
        PubNodeSetup --> PubCommand["npm publish --provenance"]
    end
    
    CheckTest -- "Passes" --> PubCommand
    BuildOutput -- "npm-tarball" --> PubDownload
```

Sources: [.github/workflows/npm-publish.yml:1-171]()

### Docker Multi-Architecture Build

The Docker workflow [.github/workflows/docker.yml]() builds and publishes container images for multiple architectures using a multi-stage digest-and-merge architecture.

**Build Configuration**:
- **Platforms**: `linux/amd64` (ubuntu-latest), `linux/arm64` (ubuntu-24.04-arm), `linux/arm/v7` (ubuntu-24.04-arm) [.github/workflows/docker.yml:33-39]().
- **Strategy**: Builds are performed per platform using `docker/build-push-action` pushed by digest to `ghcr.io/yamadashy/repomix` [.github/workflows/docker.yml:73-83](). Digested artifacts are uploaded [.github/workflows/docker.yml:92-99](), and a final `merge` job downloads all platform digests and creates a multi-arch manifest list using `docker buildx imagetools create` [.github/workflows/docker.yml:101-145]().

Sources: [.github/workflows/docker.yml:1-145]()

---

## Quality and Maintenance Workflows

### Performance Benchmarking

Repomix uses advanced performance tracking workflows:
1. **PR Regression Testing**: The `perf-benchmark.yml` workflow compares the performance of the current PR branch against `main` across Ubuntu, macOS, and Windows [.github/workflows/perf-benchmark.yml:60-114](). It posts a pending status comment [.github/workflows/perf-benchmark.yml:15-59]() and updates it with comparative benchmark statistics upon completion [.github/workflows/perf-benchmark.yml:116-165]().
2. **Performance History Tracking**: The `perf-benchmark-history.yml` workflow benchmarks pushes on `main` or tuning branches and records historical metrics to the `gh-pages` branch [.github/workflows/perf-benchmark-history.yml:1-128]().
3. **Repository Packing Test**: The `pack-repository.yml` workflow acts as a functional smoke test by packing the Repomix repository itself using the local GitHub Action wrapper [.github/workflows/pack-repository.yml:22-26]().
4. **Schema Maintenance**: The `schema-update.yml` workflow automatically regenerates configuration JSON schemas on pushes to `main` (`node --run website-generate-schema`) and submits updates via a pull request using `peter-evans/create-pull-request` [.github/workflows/schema-update.yml:20-61]().

Sources: [.github/workflows/perf-benchmark.yml:1-165](), [.github/workflows/perf-benchmark-history.yml:1-128](), [.github/workflows/pack-repository.yml:1-32](), [.github/workflows/schema-update.yml:1-61]()

### Website and Browser Extension CI

Dedicated workflows ensure the continuous integration of the website and browser extension components:
- **Website CI**: The `ci-website.yml` workflow builds the website, ensuring it compiles correctly.
- **Browser Extension CI**: The `ci-browser.yml` workflow builds the browser extension, verifying its integrity.

Sources: [.github/workflows/ci-website.yml](), [.github/workflows/ci-browser.yml]()

---

## AI Automation and Developer Assistance

Repomix integrates Claude AI directly into the development workflow to handle code reviews, triage, and issue matching securely.

### Claude AI Integration

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `claude-code-review.yml` | PR Opened/Sync/Ready | Automatic PR review using Opus model via `/git:pr-review` prompt [.github/workflows/claude-code-review.yml:4-48]() |
| `claude-issue-similar.yml` | Issue Opened | Two-phase discovery: Finds similar issues with Claude [.github/workflows/claude-issue-similar.yml:14-77]() then posts a comment via script [.github/workflows/claude-issue-similar.yml:81-138]() |
| `claude.yml` | `@claude` mention | Interactive assistant for PR/Issue comments and reviews [.github/workflows/claude.yml:4-25]() |

Sources: [.github/workflows/claude-code-review.yml:1-52](), [.github/workflows/claude-issue-similar.yml:1-138](), [.github/workflows/claude.yml:1-55]()

### AI Similarity Implementation (Least Privilege)

To mitigate prompt injection risks when processing untrusted issue titles and bodies, the AI workflows employ a strict two-phase separation of concerns:

Title: "AI Similarity Job Separation and Data Flow"
```mermaid
graph TD
    subgraph "Phase_1_Untrusted_Context"
        SimilarFind["find job<br/>.github/workflows/claude-issue-similar.yml"]
        FetchData["gh issue view / gh search issues"]
    end
    
    subgraph "Phase_2_Trusted_Action"
        PostComment["comment job<br/>gh issue comment"]
    end
    
    FetchData --> SimilarFind
    SimilarFind -- "JSON Output" --> PostComment
```

**Security Controls**:
- **Read-Only Context**: Phase 1 jobs operate with read-only permissions (`contents: read`, `issues: read`) and have zero write tokens or network access channels [.github/workflows/claude-issue-similar.yml:20-22]().
- **Disallowed Tools**: Claude is explicitly invoked with `--disallowedTools "Bash,Edit,Write,MultiEdit,NotebookEdit,WebFetch,WebSearch,Task"` to prevent execution or exfiltration [.github/workflows/claude-issue-similar.yml:62]().
- **Structured JSON Schema**: Model output is constrained strictly to predefined schemas (e.g., array of integer issue IDs) [.github/workflows/claude-issue-similar.yml:63]().
- **Post-Validation**: Phase 2 jobs take the untrusted model output and intersect/validate it against real repository state before performing any write operations [.github/workflows/claude-issue-similar.yml:90-138]().

Sources: [.github/workflows/claude-issue-similar.yml:1-138]()

### Security Analysis (CodeQL)

The `codeql.yml` workflow performs static analysis for security vulnerabilities in the `javascript-typescript` codebase on a weekly schedule (`25 11 * * 0`) and on every push or pull request to `main` [.github/workflows/codeql.yml:1-10]().

Sources: [.github/workflows/codeql.yml:1-53]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/commands/code/perf-tuning.md](.agents/commands/code/perf-tuning.md)
- [.github/scripts/perf-benchmark-history/bench-run.mjs](.github/scripts/perf-benchmark-history/bench-run.mjs)
- [.github/scripts/perf-benchmark/bench-comment.mjs](.github/scripts/perf-benchmark/bench-comment.mjs)
- [.github/scripts/perf-benchmark/bench-pending.mjs](.github/scripts/perf-benchmark/bench-pending.mjs)
- [.github/scripts/perf-benchmark/bench-run.mjs](.github/scripts/perf-benchmark/bench-run.mjs)
- [.github/scripts/perf-benchmark/bench-utils.mjs](.github/scripts/perf-benchmark/bench-utils.mjs)
- [scripts/memory/.gitignore](scripts/memory/.gitignore)
- [scripts/memory/README.md](scripts/memory/README.md)
- [scripts/memory/package-lock.json](scripts/memory/package-lock.json)
- [scripts/memory/package.json](scripts/memory/package.json)
- [scripts/memory/src/memory-test.ts](scripts/memory/src/memory-test.ts)
- [scripts/memory/src/types.ts](scripts/memory/src/types.ts)
- [scripts/memory/tsconfig.json](scripts/memory/tsconfig.json)

</details>



Repomix is engineered to handle large-scale codebases efficiently by leveraging multi-core architectures, implementing intelligent batching, and enforcing strict concurrency limits. This document details the technical implementation of worker pools, file collection strategies, security check optimizations, memory benchmark tooling, and the CI benchmarking pipelines used to ensure high performance.

---

## Worker Pool Architecture

Repomix utilizes `tinypool` to manage a pool of workers, offloading CPU-intensive tasks from the main event loop. The system supports both `worker_threads` and `child_process` runtimes to ensure compatibility across Node.js and Bun environments.

### Dynamic Thread Management

The number of threads is calculated dynamically in `getWorkerThreadCount` based on the total number of tasks and available hardware parallelism. To minimize the expensive overhead of worker initialization, Repomix uses a heuristic defined by `TASKS_PER_THREAD = 100` [src/shared/processConcurrency.ts:43]().

**Diagram: Worker Pool Initialization and Scaling**

```mermaid
graph TD
    subgraph "Main Thread [src/shared/processConcurrency.ts]"
        A["numOfTasks"] --> B["getProcessConcurrency"]
        B --> C["getWorkerThreadCount"]
        C --> D["minThreads=1"]
        C --> E["maxThreads"]
        D & E --> F["createWorkerPool"]
    end

    subgraph "Tinypool Instance [tinypool]"
        F --> G["Worker_1"]
        F --> H["Worker_2"]
        F --> I["Worker_N"]
    end

    subgraph "Worker Environment [src/shared/processConcurrency.ts]"
        G --> J["getWorkerPath"]
        J --> K["REPOMIX_WORKER_TYPE"]
    end
```

Sources: [src/shared/processConcurrency.ts:43-43](), [src/shared/processConcurrency.ts:49-68](), [src/shared/processConcurrency.ts:70-119]()

### Runtime Isolation and Cleanup

The `createWorkerPool` function configures the pool with an `idleTimeout` of 5000ms [src/shared/processConcurrency.ts:88](). In the `child_process` runtime, critical context like log levels and terminal capabilities are passed via environment variables since `workerData` is unavailable [src/shared/processConcurrency.ts:95-110]().

| Component | Responsibility | Implementation |
| :--- | :--- | :--- |
| `initTaskRunner` | High-level API for running tasks and cleaning up. | [src/shared/processConcurrency.ts:147-153]() |
| `cleanupWorkerPool` | Safely terminates workers (skips `destroy()` in Bun). | [src/shared/processConcurrency.ts:121-140]() |
| `getWorkerPath` | Resolves worker file or uses `REPOMIX_WORKER_PATH`. | [src/shared/processConcurrency.ts:23-40]() |

Sources: [src/shared/processConcurrency.ts:83-111](), [src/shared/processConcurrency.ts:121-140]()

---

## File Collection Concurrency

Initial file discovery and reading occur on the main thread. To prevent I/O saturation and "Too many open files" (EMFILE) errors, Repomix implements a `promisePool` to throttle filesystem operations.

### Concurrency Limits

The `collectFiles` function enforces a limit of **50 parallel file reads** via `FILE_COLLECT_CONCURRENCY` [src/core/file/fileCollect.ts:11](). This balance ensures high throughput while maintaining memory safety across different machines.

**Diagram: File Collection Pipeline**

```mermaid
flowchart LR
    subgraph "File Collection [src/core/file/fileCollect.ts]"
        A["filePaths"] --> B["promisePool"]
        C["FILE_COLLECT_CONCURRENCY"] --> B
        B --> D["readRawFile"]
    end

    subgraph "File Read [src/core/file/fileRead.ts]"
        D --> E["CheckMaxFileSize"]
        E --> F["CheckBinary"]
        F --> G["ReturnRawFile"]
    end
```

Sources: [src/core/file/fileCollect.ts:9-11](), [src/core/file/fileCollect.ts:55-64]()

---

## Security Check Optimization

Security scanning uses `Secretlint` to process potentially thousands of files. To minimize the overhead of Inter-Process Communication (IPC), Repomix groups files into batches.

### Batching and Resource Capping

The `runSecurityCheck` function uses a `BATCH_SIZE` of 50 [src/core/security/securityCheck.ts:28](). This ensures that the round-trip cost of sending messages to worker threads does not dominate the processing time. Furthermore, security workers are capped at 2 to reduce contention with the metrics worker pool that often runs concurrently [src/core/security/securityCheck.ts:90]().

Sources: [src/core/security/securityCheck.ts:28-28](), [src/core/security/securityCheck.ts:90-90](), [src/core/security/securityCheck.ts:101-104]()

---

## Metrics and Token Counting Optimization

Token counting is one of the most CPU-intensive stages. Repomix optimizes this through parallelization for large output files.

### Output Tokenization Parallelism

For large output files (exceeding `MIN_CONTENT_LENGTH_FOR_PARALLEL = 1MB`), the `calculateOutputMetrics` function splits the content into chunks of approximately 200,000 characters [src/core/metrics/calculateOutputMetrics.ts:8-9](). These chunks are processed in parallel across the worker pool [src/core/metrics/calculateOutputMetrics.ts:34-42]().

**Diagram: Output Metrics Calculation Strategy**

```mermaid
graph TD
    subgraph "Output Metrics [src/core/metrics/calculateOutputMetrics.ts]"
        A["CheckContentLength"] -- "> 1MB" --> B["SplitIntoChunks"]
        B --> C["TARGET_CHARS_PER_CHUNK"]
        C --> D["ParallelRunTokenCount"]
        A -- "< 1MB" --> E["DirectRunTokenCount"]
        D & E --> F["AggregateResults"]
    end
```

Sources: [src/core/metrics/calculateOutputMetrics.ts:8-9](), [src/core/metrics/calculateOutputMetrics.ts:25-45]()

---

## File Processing Pipeline

Repomix implements a two-phase pipeline to balance heavy AST manipulations with lightweight string transforms.

1. **Phase 1: Heavy Transforms**: Performed in worker threads if `compress` or `removeComments` are enabled [src/core/file/fileProcess.ts:88-90](). This utilizes `fileProcessWorker.js`.
2. **Phase 2: Lightweight Transforms**: Performed on the thread via `applyLightweightTransforms` [src/core/file/fileProcess.ts:130](). This includes `truncateBase64`, `removeEmptyLines`, and `showLineNumbers`.

Sources: [src/core/file/fileProcess.ts:87-112](), [src/core/file/fileProcess.ts:130-136]()

---

## Memory Management and Benchmark Tooling

Repomix includes specialized scripts for monitoring memory consumption and identifying potential leaks, located in `scripts/memory/`.

### Memory Benchmark Tooling
The memory benchmark suite uses `asciichart` for visual reporting [scripts/memory/package.json:18]() and requires `--expose-gc` to ensure accurate measurements by triggering garbage collection between runs [scripts/memory/package.json:12-14](). The `scripts/memory/src/memory-test.ts` script orchestrates these tests, supporting a `--full` mode for detailed analysis and a `--continuous` mode for leak detection [scripts/memory/package.json:13-14]().

| Script | Purpose | Command |
| :--- | :--- | :--- |
| `test` | Basic memory usage test. | `node --expose-gc dist/memory-test.js` [scripts/memory/package.json:12]() |
| `test:full` | Comprehensive analysis. | `node --expose-gc dist/memory-test.js --full` [scripts/memory/package.json:13]() |
| `test:continuous` | Long-running leak detection. | `node --expose-gc dist/memory-test.js --continuous` [scripts/memory/package.json:14]() |

The `memory-test.ts` script [scripts/memory/src/memory-test.ts:1-390]() defines `getMemoryUsage()` [scripts/memory/src/memory-test.ts:81-96]() to capture `heapUsed`, `heapTotal`, `external`, and `rss` metrics. It also includes `forceGC()` [scripts/memory/src/memory-test.ts:98-103]() to explicitly trigger garbage collection. The `logMemoryUsage()` function [scripts/memory/src/memory-test.ts:105-133]() records these metrics over iterations, storing them in `memoryHistory` [scripts/memory/src/memory-test.ts:55](). For visual analysis, `displayMemoryGraphs()` [scripts/memory/src/memory-test.ts:145-170]() uses `asciichart.plot` to render ASCII charts of heap and RSS usage. `analyzeMemoryTrends()` [scripts/memory/src/memory-test.ts:172-196]() provides a summary of memory growth, comparing post-warmup baseline with recent usage and issuing warnings if growth exceeds `WARNING_THRESHOLD` [scripts/memory/src/memory-test.ts:36]().

Sources: [scripts/memory/package.json:7-15](), [scripts/memory/src/memory-test.ts:7-54](), [scripts/memory/src/memory-test.ts:1-390](), [scripts/memory/src/memory-test.ts:81-96](), [scripts/memory/src/memory-test.ts:98-103](), [scripts/memory/src/memory-test.ts:105-133](), [scripts/memory/src/memory-test.ts:55](), [scripts/memory/src/memory-test.ts:145-170](), [scripts/memory/src/memory-test.ts:172-196](), [scripts/memory/src/memory-test.ts:36]()

### PR-level Performance Benchmark Workflow
Repomix employs a dedicated GitHub Actions workflow (`.github/workflows/perf-benchmark.yml`) to automatically benchmark pull requests against the `main` branch. This workflow helps prevent performance regressions before they are merged.

**Diagram: Performance Benchmark Pipeline**

```mermaid
graph TD
    subgraph "GitHub Actions [.github/workflows/perf-benchmark.yml]"
        A["pull_request_trigger"] --> B["PostPendingComment"]
        B --> C["BenchmarkJob"]
        C --> D["CommentResults"]
    end

    subgraph "Benchmark Implementation [.github/scripts/perf-benchmark/bench-run.mjs]"
        C --> C1["CheckoutPrBranch"]
        C --> C2["CheckoutMainBranch"]
        C1 & C2 --> C3["WarmupRuns"]
        C3 --> C4["InterleavedMeasurement"]
        C4 --> C5["CalculateMedianAndIQR"]
    end

    subgraph "Comment Logic [.github/scripts/perf-benchmark/bench-comment.mjs]"
        D --> D1["ExtractHistory"]
        D1 --> D2["FormatResultsTable"]
        D2 --> D3["UpdatePrComment"]
    end
```

The workflow operates as follows:
1. **`post-pending` Job**: Immediately posts a "pending" comment on the PR using `.github/scripts/perf-benchmark/bench-pending.mjs` [`.github/workflows/perf-benchmark.yml:15-58`](). This script extracts existing history from the comment body using `extractHistory` [.github/scripts/perf-benchmark/bench-pending.mjs:9]() and updates the comment with a "Benchmark in progress..." status [.github/scripts/perf-benchmark/bench-pending.mjs:39]().
2. **`benchmark` Job**: Runs on a matrix of operating systems (Ubuntu, macOS, Windows) [`.github/workflows/perf-benchmark.yml:61-73`]().
    * It checks out both the PR branch and the `main` branch into separate directories [`.github/workflows/perf-benchmark.yml:76-85`]().
    * Installs dependencies and builds Repomix for both branches [`.github/workflows/perf-benchmark.yml:95-101`]().
    * Executes `bench-run.mjs` [`.github/workflows/perf-benchmark.yml:107-107`](), which performs interleaved runs (alternating PR and main) to neutralize ordering bias and environmental noise [.github/scripts/perf-benchmark/bench-run.mjs:30-59](). It calculates median and IQR for both branches [.github/scripts/perf-benchmark/bench-run.mjs:67-72]() and writes the results to a JSON file [.github/scripts/perf-benchmark/bench-run.mjs:82]().
3. **`comment` Job**: After all `benchmark` jobs complete, it uses `bench-comment.mjs` to format a comparison table showing execution time changes [`.github/workflows/perf-benchmark.yml:116-166`](). This script reads the benchmark results [.github/scripts/perf-benchmark/bench-comment.mjs:13-20]() and formats them into a human-readable string [.github/scripts/perf-benchmark/bench-comment.mjs:22-31](), then updates the PR comment with the complete results and an archived history [.github/scripts/perf-benchmark/bench-comment.mjs:39-57]().

### Performance History Tracking
For long-term tracking, the `perf-benchmark-history.yml` workflow runs on every push to `main` [`.github/workflows/perf-benchmark-history.yml:4-5`](). It uses the `benchmark-action/github-action-benchmark` to store results in the `gh-pages` branch and triggers alerts if a performance regression exceeding 30% is detected [`.github/workflows/perf-benchmark-history.yml:116-126`](). The `bench-run.mjs` script for history tracking [.github/scripts/perf-benchmark-history/bench-run.mjs:1-55]() is similar to the PR benchmark, but it runs only on a single branch and outputs results in a format compatible with `github-action-benchmark` [.github/scripts/perf-benchmark-history/bench-run.mjs:44-52]().

Sources: [scripts/memory/package.json:1-34](), [.github/workflows/perf-benchmark.yml:1-165](), [.github/workflows/perf-benchmark-history.yml:1-128](), [.github/scripts/perf-benchmark/bench-pending.mjs:9](), [.github/scripts/perf-benchmark/bench-pending.mjs:39](), [.github/scripts/perf-benchmark/bench-run.mjs:30-59](), [.github/scripts/perf-benchmark/bench-run.mjs:67-72](), [.github/scripts/perf-benchmark/bench-run.mjs:82](), [.github/scripts/perf-benchmark/bench-comment.mjs:13-20](), [.github/scripts/perf-benchmark/bench-comment.mjs:22-31](), [.github/scripts/perf-benchmark/bench-comment.mjs:39-57](), [.github/scripts/perf-benchmark-history/bench-run.mjs:1-55](), [.github/scripts/perf-benchmark-history/bench-run.mjs:44-52]()

---

# Page: Development Guidelines

# Development Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/agents/reviewer-code-quality.md](.agents/agents/reviewer-code-quality.md)
- [.agents/agents/reviewer-conventions.md](.agents/agents/reviewer-conventions.md)
- [.agents/agents/reviewer-cross-platform.md](.agents/agents/reviewer-cross-platform.md)
- [.agents/agents/reviewer-docs-i18n.md](.agents/agents/reviewer-docs-i18n.md)
- [.agents/agents/reviewer-holistic.md](.agents/agents/reviewer-holistic.md)
- [.agents/agents/reviewer-performance.md](.agents/agents/reviewer-performance.md)
- [.agents/agents/reviewer-security.md](.agents/agents/reviewer-security.md)
- [.agents/agents/reviewer-test-coverage.md](.agents/agents/reviewer-test-coverage.md)
- [.agents/commands/code/review-loop.md](.agents/commands/code/review-loop.md)
- [.agents/commands/git/pr-address-feedback.md](.agents/commands/git/pr-address-feedback.md)
- [.agents/commands/git/pr-review.md](.agents/commands/git/pr-review.md)
- [.agents/rules/base.md](.agents/rules/base.md)
- [.cursor/rules/base.mdc](.cursor/rules/base.mdc)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.kiro/steering/base.md](.kiro/steering/base.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [repomix-instruction.md](repomix-instruction.md)
- [website/README.md](website/README.md)

</details>



## Purpose and Scope
This page documents the development standards, coding conventions, dependency injection patterns, automated verification requirements, and AI agent workflows enforced across the Repomix codebase. These practices ensure consistency, security, and high code quality throughout development, testing, and maintenance phases.

Sources: [CLAUDE.md:1-11](), [.agents/rules/base.md:1-10]()

---

## Coding Standards and Architecture Principles

### Biome Style and Linter
Repomix uses **Biome** as its primary linter and formatter to enforce strict code style consistency and eliminate formatting debates [CLAUDE.md:21-21](), [.agents/rules/base.md:21-21](). Developers must run code style checks locally using `npm run lint` before committing changes [CLAUDE.md:30-30](), [.agents/rules/base.md:30-30](). The linter rules, formatting options, and project path exclusions are managed centrally via the root configuration file.

Sources: [CLAUDE.md:21-32](), [.agents/rules/base.md:21-32]()

### Dependency Injection Pattern
To ensure robust unit testing without relying on heavy module-level mocking (`vi.mock()`), the codebase enforces a strict **dependency injection pattern** [CLAUDE.md:64-83](), [.agents/rules/base.md:64-83](), [repomix-instruction.md:61-77]() via an optional `deps` object parameter. Functions accept their dependencies as an optional final argument:

```typescript
export const functionName = async (
  param1: Type1,
  param2: Type2,
  deps = {
    defaultFunction1,
    defaultFunction2,
  }
) => {
  // Use deps.defaultFunction1() instead of direct call
};
```
Test doubles are passed directly through the `deps` object rather than mutating module state or using complex runtime module mocks [CLAUDE.md:81-82](), [.agents/rules/base.md:81-82]().

Title: "Code Entity Space and Dependency Injection Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConceptDI["Dependency Injection Pattern"]
        ConceptLayout["Feature-Based Code Organization"]
    end

    subgraph "CodeEntitySpace"
        FnParam["deps parameter in src/core/packager/"]
        TestDouble["Test doubles passed to deps = { ... }"]
        FeatureSrc["src/cli/ /src/config/ /src/core/ /src/shared/"]
        BiomeLint["biome.json linter rules"]
    end

    ConceptDI -->|ImplementedVia| FnParam
    ConceptDI -->|TestedVia| TestDouble
    ConceptLayout -->|StructuredAs| FeatureSrc
    BiomeLint -->|Enforces| FeatureSrc
```

Sources: [CLAUDE.md:12-87](), [.agents/rules/base.md:12-87](), [repomix-instruction.md:17-28]()

### File Cohesion and Structure
- **Single Responsibility**: Each file must focus on a single cohesive responsibility [CLAUDE.md:22-25](), [.agents/rules/base.md:22-25](). Treat ~250 lines as a threshold to review cohesion: split files when multiple distinct concerns are mixed, but leave large data or configuration tables intact [CLAUDE.md:22-25](), [.agents/rules/base.md:22-25]().
- **Comments**: Non-obvious logic must include clear explanations written in English [CLAUDE.md:26-26](), [.agents/rules/base.md:26-26]().
- **Module Layout**: Code is organized into a feature-based structure (`src/cli/`, `src/config/`, `src/core/`, `src/shared/`), avoiding cross-feature circular dependencies [CLAUDE.md:14-14](), [.agents/rules/base.md:14-14](), [repomix-instruction.md:17-28]().

Sources: [CLAUDE.md:12-33](), [.agents/rules/base.md:12-33](), [repomix-instruction.md:11-45]()

---

## Development Environment and Security

### Devcontainer Setup
The project provides a fully containerized development environment defined in `.devcontainer/devcontainer.json` and `.devcontainer/Dockerfile`.

- **Base Environment**: Built on Node.js 24 (`node:24`) with pre-installed diagnostic and development binaries including `gh`, `ripgrep`, `fzf`, `ast-grep`, `jq`, `hyperfine`, and `git-delta`.
- **Firewall Enforcement**: A container startup script (`/usr/local/bin/init-firewall.sh`) configures `iptables` and `ipset` rules to govern and restrict outbound network traffic.
- **AI Tooling Integration**: Claude Code is pre-installed via the native installer and mapped with persistent configuration volumes and history mounts.
- **Multi-IDE Rules**: Rule configuration files guide assistant behavior across editors (e.g., Cursor rules `.cursor/rules/base.mdc`, Kiro steering `.kiro/steering/base.md`, and agent guidelines [.agents/rules/base.md:1-4]()).

Title: "Devcontainer and Firewall Network Topology"
```mermaid
graph TD
    subgraph "ContainerEnvironment"
        Workspace["/workspace/repomix"]
        ClaudeCLI["Claude Code CLI"]
        ZshShell["Zsh with Powerlevel10k"]
    end

    subgraph "SecurityEnforcement"
        FirewallScript["init-firewall.sh"]
        IptablesNet["iptables / ipset rules"]
    end

    subgraph "AllowedExternalEndpoints"
        GitHub["api.github.com"]
        NPM["registry.npmjs.org"]
        Anthropic["api.anthropic.com"]
    end

    FirewallScript -->|Applies| IptablesNet
    IptablesNet -->|Whitelists| GitHub
    IptablesNet -->|Whitelists| NPM
    IptablesNet -->|Whitelists| Anthropic
    ClaudeCLI -->|Outbound API| Anthropic
    Workspace -->|Bind Mount| LocalFolder["localWorkspaceFolder"]
```

Sources: [.agents/rules/base.md:1-4]()

---

## AI Automation and Agent-Based Workflows

Repomix leverages automated agents to handle code reviews, triage, and pull request hygiene via definitions located under `.agents/` and `.claude/`.

### Automated Review and Triage Loops
- **Review Loop (`.agents/commands/code/review-loop.md`)**: An iterative validation cycle executing up to 3 iterations, spawning parallel reviewer agents, triaging findings into `Fix` or `Skip`, executing minimal fixes, and validating changes with `npm run test` and `npm run lint` [.agents/commands/code/review-loop.md:5-19]().
- **PR Review Orchestration (`.agents/commands/git/pr-review.md`)**: Analyzes pull request diffs and spawns targeted reviewer agents in parallel [.agents/commands/git/pr-review.md:10-21]():
  - `reviewer-code-quality`: Evaluates control flow, bugs, async behavior, and type safety [.agents/agents/reviewer-code-quality.md:1-84]().
  - `reviewer-security`: Scans process execution, file I/O, network layers, and dependency configurations [.agents/agents/reviewer-security.md:1-84]().
  - `reviewer-performance`: Checks algorithmic complexity, memory pressure, and event loop blocking [.agents/agents/reviewer-performance.md:1-77]().
  - `reviewer-test-coverage`: Audits production behavior changes and test suite quality [.agents/agents/reviewer-test-coverage.md:1-84]().
  - `reviewer-conventions`: Ensures adherence to Biome standards and directory layouts [.agents/agents/reviewer-conventions.md:1-76]().
  - `reviewer-holistic`: Validates architectural patterns and public contracts [.agents/agents/reviewer-holistic.md:1-84]().
  - `reviewer-cross-platform`: Verifies path handling and OS-specific behavior [.agents/agents/reviewer-cross-platform.md:1-84]().
  - `reviewer-docs-i18n`: Validates updates across all 15 localization shards [.agents/agents/reviewer-docs-i18n.md:1-80](), [CLAUDE.md:39-40]().

Title: "AI Agent Review and Code Entity Execution Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageCommands"
        ReviewLoopCmd["/code:review-loop"]
        PRReviewCmd["/git:pr-review"]
    end

    subgraph "CommandImplementationFiles"
        ReviewLoopFile[".agents/commands/code/review-loop.md"]
        PRReviewFile[".agents/commands/git/pr-review.md"]
    end

    subgraph "ReviewerAgentFiles"
        QualAgent[".agents/agents/reviewer-code-quality.md"]
        PerfAgent[".agents/agents/reviewer-performance.md"]
        SecAgent[".agents/agents/reviewer-security.md"]
        TestAgent[".agents/agents/reviewer-test-coverage.md"]
    end

    subgraph "ExecutionVerification"
        LintCheck["npm run lint"]
        TestCheck["npm run test"]
    end

    ReviewLoopCmd --> ReviewLoopFile
    PRReviewCmd --> PRReviewFile
    ReviewLoopFile --> QualAgent
    ReviewLoopFile --> PerfAgent
    PRReviewFile --> SecAgent
    PRReviewFile --> TestAgent
    QualAgent --> TriageEngine["Filter Fix vs Skip"]
    PerfAgent --> TriageEngine
    SecAgent --> TriageEngine
    TestAgent --> TriageEngine
    TriageEngine --> LintCheck
    TriageEngine --> TestCheck
```

Sources: [.agents/commands/code/review-loop.md:1-19](), [.agents/commands/git/pr-review.md:1-85](), [.agents/agents/reviewer-code-quality.md:1-84](), [.agents/agents/reviewer-performance.md:1-77]()

### AI Bot Inline Comment Evaluation
During pull request reviews, Claude automatically reviews existing bot inline comments (e.g., from `coderabbitai[bot]`, `gemini-code-assist[bot]`) to minimize maintainer cognitive overhead [.agents/commands/git/pr-review.md:25-39]():
- Evaluates whether bot comments are classified as `Required`, `Recommended`, or `Not needed` [.agents/commands/git/pr-review.md:40-43]().
- Automatically replies via GitHub API (`gh api`) with structured priority justifications [.agents/commands/git/pr-review.md:45-48]().

Sources: [.agents/commands/git/pr-review.md:25-85]()

---

## Commit Conventions and Pull Request Requirements

### Conventional Commits
All commits must follow the **Conventional Commits** specification with a required scope format: `type(scope): Description` [CLAUDE.md:48-50](), [.agents/rules/base.md:48-50]().
- **Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`.
- **Scopes**: Affected package or subsystem (e.g., `cli`, `core`, `website`, `security`) [CLAUDE.md:53-53](), [.agents/rules/base.md:53-53]().
- **Commit Body**: Detailed context and rationale must follow the project's contextual commit guidelines [CLAUDE.md:55-55](), [.agents/rules/base.md:55-55]().

Sources: [CLAUDE.md:48-56](), [.agents/rules/base.md:48-56]()

### Pull Request Guidelines
1. **Template Adherence**: Pull requests must follow `.github/pull_request_template.md` with clear summaries and linked issue references [CLAUDE.md:57-62](), [.agents/rules/base.md:57-62]().
2. **Verification Gate**: All PRs must pass local linting and testing checks (`npm run lint` and `npm run test`) [CLAUDE.md:28-32](), [.agents/rules/base.md:28-32](), [CONTRIBUTING.md:25-28]().
3. **Localization Synchronization**: Any user-facing feature or option changes must update documentation across all 15 language directories under `website/client/src/` [CLAUDE.md:39-40](), [.agents/rules/base.md:39-40]().

Sources: [CLAUDE.md:39-40](), [CLAUDE.md:57-63](), [.agents/rules/base.md:39-40](), [.agents/rules/base.md:57-63]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/actions/defaultAction.ts](src/cli/actions/defaultAction.ts)
- [src/cli/actions/remoteAction.ts](src/cli/actions/remoteAction.ts)
- [src/cli/cliRun.ts](src/cli/cliRun.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/config/configSchema.ts](src/config/configSchema.ts)
- [src/core/file/fileCollect.ts](src/core/file/fileCollect.ts)
- [src/core/file/fileProcess.ts](src/core/file/fileProcess.ts)
- [src/core/metrics/calculateMetrics.ts](src/core/metrics/calculateMetrics.ts)
- [src/core/metrics/calculateOutputMetrics.ts](src/core/metrics/calculateOutputMetrics.ts)
- [src/core/output/outputGeneratorTypes.ts](src/core/output/outputGeneratorTypes.ts)
- [src/core/packager.ts](src/core/packager.ts)
- [src/core/security/securityCheck.ts](src/core/security/securityCheck.ts)
- [src/shared/processConcurrency.ts](src/shared/processConcurrency.ts)
- [tests/cli/actions/defaultAction.test.ts](tests/cli/actions/defaultAction.test.ts)
- [tests/cli/actions/remoteAction.test.ts](tests/cli/actions/remoteAction.test.ts)
- [tests/cli/cliRun.test.ts](tests/cli/cliRun.test.ts)
- [tests/config/configSchema.test.ts](tests/config/configSchema.test.ts)
- [tests/core/file/fileCollect.test.ts](tests/core/file/fileCollect.test.ts)
- [tests/core/file/fileProcess.test.ts](tests/core/file/fileProcess.test.ts)
- [tests/core/metrics/calculateMetrics.test.ts](tests/core/metrics/calculateMetrics.test.ts)
- [tests/core/metrics/calculateOutputMetrics.test.ts](tests/core/metrics/calculateOutputMetrics.test.ts)
- [tests/core/metrics/diffTokenCount.test.ts](tests/core/metrics/diffTokenCount.test.ts)
- [tests/core/output/diffsInOutput.test.ts](tests/core/output/diffsInOutput.test.ts)
- [tests/core/output/outputGenerateDiffs.test.ts](tests/core/output/outputGenerateDiffs.test.ts)
- [tests/core/packager.test.ts](tests/core/packager.test.ts)
- [tests/core/packager/diffsFunctionality.test.ts](tests/core/packager/diffsFunctionality.test.ts)
- [tests/core/security/securityCheck.test.ts](tests/core/security/securityCheck.test.ts)
- [tests/integration-tests/packager.test.ts](tests/integration-tests/packager.test.ts)
- [tests/shared/processConcurrency.test.ts](tests/shared/processConcurrency.test.ts)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Repomix project. It serves as a technical reference for engineers to understand the underlying implementation and data flow.

Sources: [src/core/packager.ts:25-83](), [src/cli/actions/defaultAction.ts:33-77]()

---

## Core Concepts

### Pack / Packaging
The central operation of Repomix. It refers to the orchestration of searching, collecting, filtering, and formatting a repository's files into a single output string or set of files [src/core/packager.ts:76-83](). The process is managed by the `pack` function, which coordinates several sub-systems via dependency injection [src/core/packager.ts:42-63]().

Sources: [src/core/packager.ts:42-83]()

### PackResult
The standardized object returned after a successful packaging operation. It contains not only the processed file data but also comprehensive metrics and security audit results [src/core/packager.ts:25-40]().

| Property | Description | Code Pointer |
| :--- | :--- | :--- |
| `totalTokens` | Total LLM token count for the entire output. | [src/core/packager.ts:28]() |
| `processedFiles` | Array of files after comment removal and compression. | [src/core/packager.ts:37]() |
| `suspiciousFilesResults` | Results from the security/secret scanning phase. | [src/core/packager.ts:34]() |
| `safeFilePaths` | List of files that passed security checks. | [src/core/packager.ts:38]() |
| `skippedFiles` | Metadata about files excluded due to size or binary status. | [src/core/packager.ts:39]() |

Sources: [src/core/packager.ts:25-40]()

---

## Execution Pipeline

Repomix uses a multi-phase pipeline to transform a raw repository into an AI-friendly format.

### 1. Search & Filter
The system identifies files using glob patterns and respects ignore rules (`.gitignore`, `.ignore`, and `.repomixignore`) [src/core/packager.ts:104-109]().
*   **Entity**: `searchFiles` [src/core/packager.ts:11]()
*   **Logic**: Uses `rootDir` and `config` to find valid file paths and empty directories [src/core/packager.ts:104-109](). It handles path normalization and escapes glob patterns for paths with special characters like parentheses [src/core/file/fileSearch.ts:64-70](). It also includes logic to detect empty directories if configured [src/core/packager.ts:119-136]().

Sources: [src/core/packager.ts:11](), [src/core/packager.ts:104-136](), [src/core/file/fileSearch.ts:64-70]()

### 2. Collection
Files are read from the disk into memory [src/core/packager.ts:171-181]().
*   **Entity**: `collectFiles` [src/core/packager.ts:6]()
*   **Logic**: Reads file contents and handles skipping logic for large or binary files [src/core/packager.ts:176-181]().

Sources: [src/core/packager.ts:6](), [src/core/packager.ts:171-181]()

### 3. Security Validation
Scans file contents for secrets or sensitive data using `Secretlint` integrated via worker threads [src/core/packager.ts:21-22]().
*   **Entity**: `validateFileSafety` [src/core/packager.ts:22]()
*   **Behavior**: Filters out "suspicious" files from the final output to prevent data leaks [src/core/packager.ts:21-22](). The implementation uses `runSecurityCheck` which groups files into batches to reduce IPC overhead [src/core/security/securityCheck.ts:24-25]().

Sources: [src/core/packager.ts:21-22](), [src/core/security/securityCheck.ts:24-25]()

### 4. Processing
Applies transformations like comment removal, empty line stripping, and Tree-sitter based compression [src/core/packager.ts:9-10]().
*   **Entity**: `processFiles` [src/core/packager.ts:9]()
*   **Logic**: Operates on `rawFiles` to produce `processedFiles` [src/core/packager.ts:187-195](). This phase can utilize worker threads for heavy transforms like compression or comment removal, or run lightweight transforms directly on the main thread [src/core/file/fileProcess.ts:117-164]().

Sources: [src/core/packager.ts:9-10](), [src/core/file/fileProcess.ts:117-164]()

### 5. Output Generation
Formats the processed data into XML, Markdown, JSON, or Plain text [src/core/packager.ts:19]().
*   **Entity**: `produceOutput` [src/core/packager.ts:19]()
*   **Mechanism**: Supports single or split output files based on size limits [src/config/configSchema.ts:87]() [src/core/packager.ts:19]().

Sources: [src/core/packager.ts:19](), [src/config/configSchema.ts:87]()

### 6. Metrics Calculation
Calculates character and token counts for the final generated output [src/core/packager.ts:16]().
*   **Entity**: `calculateMetrics` [src/core/packager.ts:16]()
*   **Tooling**: Utilizes a worker-based task runner [src/core/metrics/calculateMetrics.ts:13-22](). This phase includes a "warm-up" mechanism for the metrics worker pool to pre-initialize the tokenizer in parallel [src/core/metrics/calculateMetrics.ts:79-99]().

Sources: [src/core/packager.ts:16](), [src/core/metrics/calculateMetrics.ts:13-99]()

---

## Architecture Diagrams

### Code Entity Space: The `pack` Pipeline
This diagram maps the high-level "Natural Language" stages to the specific code entities that execute them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FindFiles"]
        B["ReadData"]
        C["ScanSecrets"]
        D["CleanCode"]
        E["FormatOutput"]
        F["CalculateMetrics"]
    end

    subgraph "CodeEntitySpace"
        A --> searchFiles["searchFiles() [src/core/packager.ts:11]"]
        B --> collectFiles["collectFiles() [src/core/packager.ts:6]"]
        C --> validateFileSafety["validateFileSafety() [src/core/packager.ts:22]"]
        D --> processFiles["processFiles() [src/core/packager.ts:9]"]
        E --> produceOutput["produceOutput() [src/core/packager.ts:19]"]
        F --> calculateMetrics["calculateMetrics() [src/core/packager.ts:16]"]
    end

    searchFiles -->|"filePaths"| collectFiles
    collectFiles -->|"rawFiles"| validateFileSafety
    validateFileSafety -->|"safeRawFiles"| processFiles
    processFiles -->|"processedFiles"| produceOutput
    produceOutput -->|"output"| calculateMetrics
```
Sources: [src/core/packager.ts:6-22](), [src/core/packager.ts:104-182]()

### Code Entity Space: Metrics Worker Management
This diagram shows the relationship between the metrics orchestration and the worker threads, including the concurrency management and cache integration.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["StartMetricsCalculation"]
        W["WorkerPoolManagement"]
        C["TokenCountCache"]
    end

    subgraph "CodeEntitySpace"
        M --> calculateMetrics["calculateMetrics() [src/core/metrics/calculateMetrics.ts:149]"]
        calculateMetrics --> createMetricsTaskRunner["createMetricsTaskRunner() [src/core/metrics/calculateMetrics.ts:79]"]
        createMetricsTaskRunner --> initTaskRunner["initTaskRunner() [src/shared/processConcurrency.ts:3]"]
        calculateMetrics --> loadTokenCountCache["loadTokenCountCache() [src/core/packager.ts:17]"]
        createMetricsTaskRunner --> tokenCountCacheSeenMarkerExistsSync["tokenCountCacheSeenMarkerExistsSync() [src/core/metrics/calculateMetrics.ts:20]"]
        initTaskRunner --> createWorkerPool["createWorkerPool() [src/shared/processConcurrency.js:3]"]
    end

    calculateMetrics -->|"calls"| createMetricsTaskRunner
    calculateMetrics -->|"awaits"| loadTokenCountCache
    createMetricsTaskRunner -->|"creates"| initTaskRunner
    initTaskRunner -->|"uses"| createWorkerPool
    createMetricsTaskRunner -->|"checks cache status"| tokenCountCacheSeenMarkerExistsSync
```
Sources: [src/core/metrics/calculateMetrics.ts:13-99](), [src/core/metrics/calculateMetrics.ts:149-160](), [src/core/packager.ts:17](), [src/shared/processConcurrency.js:3]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CWD** | Current Working Directory. The base path for all file operations and config discovery. | [src/cli/actions/defaultAction.ts:38]() |
| **Tree-sitter** | An incremental parsing library used for "intelligent" code compression by extracting signatures. | [README.md:93]() |
| **Skill Generation** | A feature to generate Claude Agent Skills (structured instructions) from codebases using `--skill-generate`. | [src/core/packager.ts:59-62]() |
| **MCP** | Model Context Protocol. A standard for AI assistants to interact with local tools provided by Repomix. | [src/cli/actions/defaultAction.ts:53-57]() |
| **Split Output** | Breaking the packed output into multiple files when a size threshold is reached. | [src/config/configSchema.ts:87]() |
| **Metrics Task Runner** | A worker-pool based system to parallelize token counting, optimized with a "warmup" phase. | [src/core/metrics/calculateMetrics.ts:79-99]() |
| **Token Count Cache** | A mechanism to store and reuse per-file token counts, reducing CPU usage on subsequent runs. | [src/core/packager.ts:17]() |
| **Valibot** | Schema validation library used for configuration and data integrity. | [src/cli/actions/defaultAction.ts:2]() |
| **Git Worktree** | Support for identifying if a path is a git worktree reference file. | [src/core/file/fileSearch.ts:45-58]() |
| **Semantic Suggestion Map** | A mapping of conceptually related terms (e.g., "blacklist" to "--ignore") used to provide CLI suggestions. | [src/cli/cliRun.ts:16-49]() |
| **Migration Action** | Logic to upgrade legacy `repopack.config.json` files to the current `repomix.config.*` format. | [src/cli/actions/defaultAction.ts:47-49]() |
| **Parsable Style** | A mode that escapes special characters to ensure output validity (e.g., XML/Markdown) when containing breaking code. | [src/cli/cliRun.ts:112-114]() |
| **Confine To Base Dir** | A security measure used in sandboxed environments (like MCP) to drop files resolving outside the target directory. | [src/core/packager.ts:70-74]() |
| **File Processor** | An external command defined in the configuration that transforms file content before packing. | [src/config/configSchema.ts:40-55]() |
| **WorkerType** | An identifier used to load and execute specific worker modules in the concurrency pipeline. | [src/shared/processConcurrency.js:3]() |
| **Jiti** | A utility used to load TypeScript and JavaScript configuration files dynamically, avoiding Node.js module cache issues. | [src/config/configLoad.ts:77-82]() |
| **Executable Config Path** | Refers to configuration files (e.g., `.ts`, `.js`) that contain executable code, as opposed to static data files (e.g., `.json`). This distinction is important for security prompts in remote operations. | [src/config/configLoad.ts:154-155]() |

Sources: [src/core/packager.ts:17-74](), [src/core/metrics/calculateMetrics.ts:79-99](), [src/cli/actions/defaultAction.ts:2-57](), [src/cli/cliRun.ts:16-114](), [src/config/configSchema.ts:40-87](), [src/core/file/fileSearch.ts:45-58](), [src/shared/processConcurrency.js:3](), [README.md:93](), [src/config/configLoad.ts:77-82](), [src/config/configLoad.ts:154-155]()