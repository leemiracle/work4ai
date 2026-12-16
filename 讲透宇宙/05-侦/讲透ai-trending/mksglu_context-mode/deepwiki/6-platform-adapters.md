<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 6 Platform Adapters · fetched 2026-11-19 -->

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/core/tool-naming.mjs](hooks/core/tool-naming.mjs)
- [src/adapters/client-map.ts](src/adapters/client-map.ts)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/adapters/detect.ts](src/adapters/detect.ts)
- [src/adapters/types.ts](src/adapters/types.ts)
- [tests/adapters/client-map.test.ts](tests/adapters/client-map.test.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/adapters/detect-config-dir.test.ts](tests/adapters/detect-config-dir.test.ts)
- [tests/adapters/detect.test.ts](tests/adapters/detect.test.ts)

</details>



Platform adapters enable `context-mode` to support 17+ AI coding platforms using a single codebase. Each adapter implements platform-specific behaviors for hook registration, settings management, session storage, and routing instruction delivery. The adapter pattern isolates platform differences while maintaining a consistent internal API across three distinct hook paradigms.

For information about the hook system that adapters configure, see [Hook System](#5). For platform-specific setup instructions, see [Platform-Specific Setup](#2.2).

---

## Overview

The adapter system consists of three layers that bridge the gap between the host AI platform and the `context-mode` core:

1.  **Detection Layer** — Identifies which platform is running using environment variables and filesystem checks [src/adapters/detect.ts:1-22]().
2.  **HookAdapter Interface** — Defines the contract all platform adapters must implement [src/adapters/types.ts:172-205]().
3.  **Platform Paradigms** — Categorizes platforms into JSON stdin/stdout, TS Plugin, or MCP-only groups [docs/platform-support.md:7-13]().

### Platform to Code Entity Mapping

This diagram bridges the Natural Language names of platforms to their specific implementation classes and ID constants used in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Claude Code"]
        P2["Gemini CLI"]
        P3["Codex CLI"]
        P4["OpenCode"]
        P5["Zed"]
    end

    subgraph "Code Entity Space (src/adapters/)"
        A1["ClaudeCodeAdapter"]
        A2["GeminiCLIAdapter"]
        A3["CodexAdapter"]
        A4["OpenCodeAdapter"]
        A5["ZedAdapter"]
        
        ID1["claude-code"]
        ID2["gemini-cli"]
        ID3["codex"]
        ID4["opencode"]
        ID5["zed"]
    end

    P1 --> A1
    P2 --> A2
    P3 --> A3
    P4 --> A4
    P5 --> A5

    A1 -.-> ID1
    A2 -.-> ID2
    A3 -.-> ID3
    A4 -.-> ID4
    A5 -.-> ID5
```
Sources: [src/adapters/client-map.ts:12-45](), [src/adapters/types.ts:172-175]()

---

## Platform Detection

The `detectPlatform()` function uses a prioritized algorithm to identify the host environment. It checks high-confidence environment variables first, then medium-confidence configuration directories, and finally falls back to a low-confidence default.

### Detection Logic Flow

The following diagram maps the detection logic to specific environment variables and directory checks defined in the `detect.ts` registry.

```mermaid
graph TB
    Start["detectPlatform()"]
    
    EnvCheck["High Confidence: Check PLATFORM_ENV_VARS"]
    DirCheck["Medium Confidence: Check ~/.<platform>"]
    Fallback["Low Confidence: Fallback to claude-code"]

    subgraph "Env Vars (PLATFORM_ENV_VARS)"
        CC_ENV["CLAUDE_PROJECT_DIR"]
        GEM_ENV["GEMINI_PROJECT_DIR"]
        KILO_ENV["KILO_PID"]
    end

    subgraph "Config Dirs"
        CC_DIR["~/.claude"]
        CODEX_DIR["~/.codex"]
        KIRO_DIR["~/.kiro"]
    end

    Start --> EnvCheck
    EnvCheck --> CC_ENV
    EnvCheck --> GEM_ENV
    EnvCheck --> KILO_ENV
    
    EnvCheck -- "No Match" --> DirCheck
    DirCheck --> CC_DIR
    DirCheck --> CODEX_DIR
    DirCheck --> KIRO_DIR
    
    DirCheck -- "No Match" --> Fallback
```
Sources: [src/adapters/detect.ts:132-151](), [tests/adapters/detect-config-dir.test.ts:52-69]()

### Disambiguation (Issue #539)
A critical feature is disambiguating Claude Code from VS Code. Since Claude Code often runs in VS Code's integrated terminal, it inherits `VSCODE_PID`. To prevent misidentification, the system checks `CLAUDE_CODE_ENTRYPOINT` or scans `~/.claude/plugins/installed_plugins.json` for the `context-mode` entry before concluding the platform is VS Code Copilot [src/adapters/detect.ts:31-66]().

---

## Hook Paradigms

Platforms are grouped into three paradigms, which dictate how `context-mode` interacts with them:

| Paradigm | Description | Key Platforms |
| :--- | :--- | :--- |
| **JSON stdin/stdout** | Communication via JSON over standard streams. | Claude Code, Gemini CLI, Codex CLI, Cursor [docs/platform-support.md:11]() |
| **TS Plugin** | In-process TypeScript plugin execution. | OpenCode, KiloCode, OpenClaw [docs/platform-support.md:12]() |
| **MCP-only** | No hook support; relies on tool routing files. | Zed, Pi, Antigravity IDE [docs/platform-support.md:13]() |

For details, see [Adapter Architecture](#6.1).

---

## Platform Comparison

The system supports varying levels of integration depending on the platform's extensibility. For example, while most platforms support `PreToolUse`, only a subset like Claude Code and Gemini CLI support `SessionStart` [docs/platform-support.md:35-42]().

| Capability | Claude Code | Codex CLI | Zed |
| :--- | :---: | :---: | :---: |
| **PreToolUse** | Yes | Yes | No |
| **PostToolUse** | Yes | Yes | No |
| **Can Modify Args** | Yes | No | No |
| **Paradigm** | json-stdio | json-stdio | mcp-only |

Sources: [docs/platform-support.md:37-43](), [src/adapters/codex/index.ts:73-75]()

For a full comparison, see [Platform Comparison](#6.2).

---

## Child Pages
- [Adapter Architecture](#6.1) — Detail the `HookAdapter` interface, `BaseAdapter` class, and the three hook paradigms.
- [Platform Comparison](#6.2) — Compare hook support, capabilities, and context savings across all 17 platforms.
- [JSON stdin/stdout Adapters](#6.3) — Detail adapters for Claude Code, Gemini CLI, Cursor, and others using the JSON wire protocol.
- [TS Plugin and MCP-only Adapters](#6.4) — Detail in-process plugins (OpenCode) and platforms without hook support (Zed, Pi).

---

