<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [README.md](README.md)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to Plannotator, establishing its role as an interactive plan review, code review, visual annotation, and asynchronous agent-messaging surface for AI coding agents [README.md:38-44](). Plannotator bridges natural language outputs from agents (Claude Code, OpenCode, Pi, Codex, Gemini CLI, Copilot CLI, Droid, Amp, Kiro CLI, DeepSeek Harness, and Qwen) and local codebases [README.md:38-42]().

Sources: [README.md:38-44]()

## System Overview & Core Pillars

Plannotator intercepts agent lifecycles via hooks, extensions, and protocol adapters, launching ephemeral local HTTP servers [apps/hook/server/index.ts:7-14](). These servers serve a bundled single-page application (SPA) that provides four central pillars:

1. **Plan Review**: Interactive markup of agent-proposed markdown plans with visual diffs and structured accept/deny gating [README.md:10-54]().
2. **Code Review**: A comprehensive git/vcs diff review interface supporting line-level comments, code suggestions, and AI-assisted reviews [README.md:66-77]().
3. **Annotate**: Universal document markup for local markdown, directories, rendered HTML assets, and external URLs [README.md:10-10,135-140]().
4. **The Inbox**: A local-first, asynchronous messaging and notification surface that decouples multi-agent interactions into background threads [README.md:40-41,89-106]().

### Architectural Pillars and Interfaces

```mermaid
graph TB
    subgraph "Natural Language Space (AI Agents)"
        CC["Claude Code"]
        OC["OpenCode"]
        PI["Pi"]
        CDX["Codex"]
        GEM["Gemini CLI"]
        COP["Copilot CLI"]
        DRO["Droid"]
        AMP["Amp"]
        KIR["Kiro CLI"]
        DSH["DeepSeek Harness"]
        QWN["Qwen"]
    end

    subgraph "Code Entity Space (Integration & Servers)"
        Hook["apps/hook/server/index.ts"]
        OCPlug["apps/opencode-plugin/index.ts"]
        PiExt["apps/pi-extension/index.ts"]
        ServerCore["packages/server/index.ts"]
        InboxSrv["packages/server/inbox.ts"]
    end

    subgraph "UI Space (SPA)"
        EditorApp["packages/editor/App.tsx"]
        ReviewApp["packages/review-editor/ReviewApp.tsx"]
        InboxApp["packages/inbox/App.tsx"]
    end

    CC --> Hook
    OC --> OCPlug
    PI --> PiExt
    CDX --> Hook
    GEM --> Hook
    COP --> Hook
    DRO --> Hook
    AMP --> Hook
    KIR --> Hook
    DSH --> OCPlug
    QWN --> Hook

    Hook --> ServerCore
    OCPlug --> ServerCore
    PiExt --> ServerCore
    InboxSrv --> InboxApp

    ServerCore --> EditorApp
    ServerCore --> ReviewApp
```

Sources: [README.md:38-44](), [apps/hook/server/index.ts:7-14](), [packages/server/package.json:37-44]()

## Agent Integration Model

Plannotator integrates into different agent harnesses via standardized protocol handlers and binaries. Each host plugin or hook translates agent tool calls or lifecycle events into local HTTP server sessions or structured IPC signals.

### Agent Interface Mapping

```mermaid
graph LR
    subgraph "Agent Hosts"
        A1["Claude Code (PermissionRequest)"]
        A2["OpenCode (submit_plan)"]
        A3["Pi (Extension API)"]
        A4["Codex / Gemini / Copilot / Droid"]
    end

    subgraph "Bridge & Runtime"
        B1["apps/hook/server/index.ts"]
        B2["apps/opencode-plugin/embedded.ts"]
        B3["apps/pi-extension/index.ts"]
    end

    subgraph "Execution & Decisions"
        D1["Exit Code / Result File"]
        D2["stdio / JSON Feedback"]
        D3["Async Inbox SSE Stream"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B1

    B1 --> D1
    B2 --> D2
    B3 --> D3
```

Sources: [apps/hook/server/index.ts:7-40](), [apps/opencode-plugin/index.ts:157-182](), [apps/pi-extension/index.ts:46-53]()

## Summary of Major Sections

- **Getting Started**: Installation paths (`install.sh`, `install.ps1`, `install.cmd`), per-agent setup guides, and Inbox initialization [README.md:35]().
- **Architecture**: Layered monorepo layout, Bun server lifecycles, and version control adapters [package.json:19-22]().
- **User Guide**: Workflows for plan reviews, code diffs, document annotations, and decision modes [README.md:50-77]().
- **Component Reference**: Detailed breakdown of `@plannotator/ui`, `packages/editor`, `packages/review-editor`, server APIs, and data types [packages/server/package.json:1-45]().
- **Development Guide**: Building from source, test suites, release workflows, and security scanning [package.json:23-50]().
- **Plugin Reference**: Technical specifications for the OpenCode plugin, Claude Code hook/mod, Pi extension, and CLI commands [apps/opencode-plugin/package.json:1-59]().
- **Operations**: Self-hosting, Tailscale/remote proxying, environment configurations, and update management [apps/hook/server/index.ts:81-84]().
- **Inbox**: The asynchronous messaging store, MCP server integration, SSE multiplexing, and Kanban board [README.md:89-106]().

Sources: [package.json:19-50](), [README.md:38-107](), [apps/hook/server/index.ts:81-84]()

---

