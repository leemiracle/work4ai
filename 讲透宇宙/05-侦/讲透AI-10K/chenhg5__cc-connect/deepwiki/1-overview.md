<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [changelogs/v1.3.3-beta.5.md](changelogs/v1.3.3-beta.5.md)
- [changelogs/v1.3.3.md](changelogs/v1.3.3.md)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)
- [npm/package.json](npm/package.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to cc-connect, explaining its purpose, architecture, and key capabilities. It is intended for developers who need to understand how the system works before diving into specific subsystems.

For detailed configuration options, see [Configuration](#2). For platform-specific integration details, see [Platform Integrations](#4). For agent integration details, see [Agent Integrations](#5). For system architecture deep-dive, see [System Architecture](#1.1).

**Sources:** [README.md:1-50](), [README.zh-CN.md:1-50]()

## What is cc-connect

cc-connect is a bridge system that connects local AI coding agents (such as Claude Code, Cursor Agent, Gemini CLI, Codex, Qoder, OpenCode, and iFlow CLI) to messaging platforms (Feishu, DingTalk, Telegram, Slack, Discord, LINE, WeChat Work, QQ, QQ Bot, and personal WeChat). It enables users to interact with AI coding agents running on their development machine from any device with a chat application, allowing code review, research, automation, and data analysis to be performed remotely. [README.md:54-56](), [npm/package.json:2-16](), [INSTALL.md:5-9]()

The system acts as a bidirectional message router: incoming chat messages from platforms are transformed into agent prompts, and agent responses (including thinking steps, tool executions, and results) are formatted and sent back to the user through the messaging platform. [README.md:54-56](), [CHANGELOG.md:121-122]()

**Sources:** [README.md:12-14](), [INSTALL.md:5-9](), [npm/package.json:1-16]()

## System Components

cc-connect consists of three primary component categories:

| Component Type | Purpose |
|----------------|---------|
| **Platforms** | Messaging platform adapters (Feishu, DingTalk, Telegram, Slack, Discord, LINE, WeChat Work, QQ, QQ Bot, Weixin, Cloud Web, Weibo) |
| **Agents** | AI coding agent adapters (Claude Code, Codex, Cursor Agent, Gemini CLI, Qoder CLI, OpenCode, iFlow CLI, Pi, Devin, Antigravity, Reasonix, Copilot) |
| **Core System** | Central orchestration engine, session management, i18n, and cross-cutting subsystems |

Each component type is implemented through a plugin-style registry pattern, allowing new platforms and agents to be added without modifying the core system. Recent additions include the **Reasonix agent** [CHANGELOG.md:7](), **GitHub Copilot agent** [CHANGELOG.md:34](), and **Cloud Web platform** [CHANGELOG.md:8]().

**Sources:** [Makefile:36-40](), [CHANGELOG.md:1-40](), [CLAUDE.md:7-32]()

### Component Instantiation Flow

```mermaid
graph TB
    Main["cmd/cc-connect/main.go"]
    ConfigLoad["config.Load()"]
    ConfigFile["config.toml<br/>or ~/.cc-connect/config.toml"]
    
    CreateEngine["core.NewEngine()<br/>for each [[projects]]"]
    
    RegistryAgent["core.CreateAgent()<br/>agent factory"]
    RegistryPlatform["core.CreatePlatform()<br/>platform factory"]
    
    AgentInstance["Agent instance<br/>(claudecode, codex, devin, reasonix, etc)"]
    PlatformInstance["Platform instance(s)<br/>(feishu, telegram, cloud_web, etc)"]
    
    EngineInstance["Engine<br/>core.Engine struct"]
    
    Main --> ConfigLoad
    ConfigLoad --> ConfigFile
    ConfigFile --> CreateEngine
    
    CreateEngine --> RegistryAgent
    CreateEngine --> RegistryPlatform
    
    RegistryAgent --> AgentInstance
    RegistryPlatform --> PlatformInstance
    
    AgentInstance --> EngineInstance
    PlatformInstance --> EngineInstance
```

At startup, the binary loads the configuration file. For each project defined in the configuration, the system instantiates an `Engine` by calling factory functions `core.CreateAgent()` and `core.CreatePlatform()` which look up registered implementations in the `core` registry. [CLAUDE.md:38-39](), [INSTALL.md:142-168]()

**Sources:** [CLAUDE.md:7-39](), [AGENTS.md:7-39](), [INSTALL.md:132-170]()

## Core Architecture

### The Engine Hub Pattern

The system uses a hub-and-spoke architecture with `Engine` as the central orchestrator. Each project gets its own `Engine` instance that manages message routing, session lifecycle, and command dispatch. [CLAUDE.md:49-54]()

```mermaid
graph TB
    subgraph "External Layer"
        Feishu["feishu.Platform"]
        CloudWeb["cloud_web.Platform"]
        Telegram["telegram.Platform"]
    end
    
    subgraph "Core Engine"
        Engine["core.Engine struct"]
        HandleMessage["Engine.handleMessage()"]
        ProcessInteractive["Engine.processInteractiveMessage()"]
    end
    
    subgraph "Session Management"
        SessionManager["core.SessionManager"]
        AgentSession["core.AgentSession interface"]
    end
    
    subgraph "Agent Layer"
        ClaudeCode["claudecode.Agent"]
        Reasonix["reasonix.Agent"]
        DevinAgent["devin.Agent"]
    end
    
    Feishu --> HandleMessage
    CloudWeb --> HandleMessage
    Telegram --> HandleMessage
    
    HandleMessage --> ProcessInteractive
    ProcessInteractive --> SessionManager
    ProcessInteractive --> ClaudeCode
    ProcessInteractive --> Reasonix
    ProcessInteractive --> DevinAgent
    
    Engine --> AgentSession
```

The `Engine` handles filtering, rate limiting, and command resolution (such as `/new`, `/model`, or `/mode`) before dispatching to agent interactions. [CHANGELOG.md:38-41](), [docs/usage.md:32-51]()

**Sources:** [CLAUDE.md:49-54](), [AGENTS.md:49-54](), [docs/usage.md:30-51]()

### Multi-Project Isolation

A single cc-connect process can manage multiple projects simultaneously, each with its own isolated `Engine`, `Agent`, and platform connections. [INSTALL.md:142-144]()

```mermaid
graph TB
    MainProcess["cmd/cc-connect"]
    
    subgraph "Shared Resources"
        I18n["core.I18n"]
        Registry["core.Registry"]
    end
    
    subgraph "Project 1"
        E1["core.Engine"]
        A1["claudecode.Agent"]
        P1["feishu.Platform"]
    end
    
    subgraph "Project 2"
        E2["core.Engine"]
        A2["reasonix.Agent"]
        P2["telegram.Platform"]
    end
    
    MainProcess --> E1
    MainProcess --> E2
    E1 --> A1
    E2 --> A2
```

Each project's configuration is defined by a `[[projects]]` entry in `config.toml`, allowing different working directories and agent types per project. [INSTALL.md:142-150]()

**Sources:** [INSTALL.md:132-170](), [CLAUDE.md:7-32]()

## Key Capabilities

### Platform Flexibility
cc-connect supports over 15 platforms, including **Feishu**, **Telegram**, **Discord**, **DingTalk**, and **Cloud Web**. Most platforms support rich interactions like cards, inline keyboards, and file transfers. [CHANGELOG.md:19-25](), [INSTALL.md:7-9]()

### Advanced Features
- **Session Idle Timeout**: Automatically close idle agent processes after a configurable period (`agent_session_idle_timeout_mins`) while preserving conversation state. [CHANGELOG.md:6]()
- **Voice Processing**: Supports Speech-to-Text (STT) for incoming voice messages and Text-to-Speech (TTS) for agent replies. [docs/usage.md:16-17](), [CHANGELOG.md:14]()
- **Permission Control**: Granular permission modes (e.g., `yolo`, `plan`, `default`) switchable at runtime via `/mode`. [docs/usage.md:73-120]()
- **Cron Scheduler**: Schedule recurring tasks and automation directly through the agent. [docs/usage.md:19](), [CHANGELOG.md:17]()

### Management Interface
Beyond chat, cc-connect provides a **Web Admin Dashboard** for visual project management, session browsing, and direct chat via the **Bridge** interface. [docs/usage.md:24-25](), [INSTALL.md:108]()

For details on architecture, see [System Architecture](#1.1).
For installation steps, see [Installation and Setup](#1.2).

**Sources:** [CHANGELOG.md:1-40](), [docs/usage.md:1-27](), [INSTALL.md:106-116]()

---

