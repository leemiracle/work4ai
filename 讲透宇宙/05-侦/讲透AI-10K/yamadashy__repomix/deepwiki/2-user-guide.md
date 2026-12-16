<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 2 User Guide · fetched 2026-11-19 -->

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

