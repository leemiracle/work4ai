<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 1 QwenPaw Overview · fetched 2026-11-19 -->

# QwenPaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_vi.md](README_vi.md)
- [README_zh.md](README_zh.md)
- [src/qwenpaw/__version__.py](src/qwenpaw/__version__.py)
- [src/qwenpaw/cli/skills_cmd.py](src/qwenpaw/cli/skills_cmd.py)
- [website/public/docs/cli.en.md](website/public/docs/cli.en.md)
- [website/public/docs/cli.zh.md](website/public/docs/cli.zh.md)
- [website/public/docs/comparison.en.md](website/public/docs/comparison.en.md)
- [website/public/docs/comparison.zh.md](website/public/docs/comparison.zh.md)
- [website/public/docs/console.en.md](website/public/docs/console.en.md)
- [website/public/docs/console.zh.md](website/public/docs/console.zh.md)
- [website/public/docs/faq.en.md](website/public/docs/faq.en.md)
- [website/public/docs/faq.zh.md](website/public/docs/faq.zh.md)
- [website/public/docs/quickstart.en.md](website/public/docs/quickstart.en.md)
- [website/public/docs/quickstart.zh.md](website/public/docs/quickstart.zh.md)
- [website/public/docs/roadmap.en.md](website/public/docs/roadmap.en.md)
- [website/public/docs/roadmap.zh.md](website/public/docs/roadmap.zh.md)
- [website/public/docs/skills.en.md](website/public/docs/skills.en.md)
- [website/public/docs/skills.zh.md](website/public/docs/skills.zh.md)
- [website/public/release-notes/v2.0.1.md](website/public/release-notes/v2.0.1.md)
- [website/public/release-notes/v2.0.1.zh.md](website/public/release-notes/v2.0.1.zh.md)
- [website/public/release-notes/v2.1.0.md](website/public/release-notes/v2.1.0.md)
- [website/public/release-notes/v2.1.0.zh.md](website/public/release-notes/v2.1.0.zh.md)
- [website/public/release-notes/v2.2.2.md](website/public/release-notes/v2.2.2.md)
- [website/public/release-notes/v2.2.2.zh.md](website/public/release-notes/v2.2.2.zh.md)
- [website/src/index.css](website/src/index.css)
- [website/src/pages/ReleaseNotes.tsx](website/src/pages/ReleaseNotes.tsx)
- [website/src/pages/releaseNotesData.ts](website/src/pages/releaseNotesData.ts)

</details>



## Purpose and Scope

QwenPaw is a personal AI assistant designed to run in a user-controlled environment. It connects to messaging channels and direct-access interfaces, and extends its capabilities through Skills and plugins. This page introduces its main architectural themes and links to child pages covering setup, desktop packaging, and release information. [README.md:31-43]()

Sources: [README.md:31-43]()

## Architecture Pillars

QwenPaw’s high-level design brings together agents, memory, extensibility, model choices, security, and multiple ways to access the assistant. The project describes multi-agent operation, layered memory, local or cloud model options, security features, file workspaces, Skills and plugins, and messaging-platform connections. [README.md:32-43]()

| Pillar | Role at a glance |
|---|---|
| Agents and collaboration | Supports independent agents with their own memory and Skills, runtime sub-agents, and ACP-based orchestration. [README.md:39-39]() |
| Memory | Combines working context, conversation history, and a ReMe-powered knowledge base that stores readable and searchable Markdown. [README.md:36-36]() |
| Extensibility | Uses Skills and plugins to extend capabilities, with MCP integration for external tools. [README.md:41-41]() |
| Access and deployment | Offers local or cloud deployment, messaging-channel connectivity, and direct access through the Console, TUI, and desktop app. [README.md:32-32](), [README.md:37-43]() |
| Security and ownership | Highlights sandboxing, Tool Guard, File Guard, and Skill Scanner, alongside a local deployment option intended to keep data on the user’s machine. [README.md:38-38](), [README.md:43-43]() |

Sources: [README.md:32-43]()

## Conceptual Mapping: From Natural Language to Code Entities

These diagrams connect user-facing concepts to names and configuration entities documented in the repository. They are orientation aids; the linked child pages cover their subjects in greater detail. [README.md:31-43]()

### System Mapping Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        "UserIntent"["Ask for help"]
        "Message"["Send a message"]
        "Extend"["Add or configure capabilities"]
    end

    subgraph "Code Entity Space"
        "QwenPawCLI"["qwenpaw"]
        "GlobalConfig"["config.json"]
        "AgentConfig"["agent.json"]
        "WorkspaceSkills"["workspaces/{agent_id}/skills/"]
        "SkillPool"["skill_pool/"]
        "ProviderConfig"["providers.json"]
    end

    "UserIntent" --> "QwenPawCLI"
    "Message" --> "AgentConfig"
    "AgentConfig" --> "WorkspaceSkills"
    "Extend" --> "WorkspaceSkills"
    "Extend" --> "SkillPool"
    "GlobalConfig" --> "ProviderConfig"
```

The project publishes the `qwenpaw` command. Its configuration documentation distinguishes global `config.json` from per-agent `agent.json`; the documented workspace layout includes agent-local `skills/`, a shared `skill_pool/`, and a secret-directory `providers.json`. [README.md:31-43]()

Sources: [README.md:31-43]()

### User Access and Workspace Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Ask"["Ask a question"]
        "Reach"["Reach the assistant"]
        "Remember"["Keep or retrieve knowledge"]
    end

    subgraph "Code Entity Space"
        "DingTalk"["DingTalk"]
        "Feishu"["Feishu"]
        "QQ"["QQ"]
        "Discord"["Discord"]
        "Console"["Console"]
        "TUI"["TUI"]
        "DesktopApp"["Desktop app"]
        "MemoryFile"["MEMORY.md"]
        "DailyMemory"["memory/"]
        "AgentWorkspace"["workspaces/{agent_id}/"]
    end

    "Ask" --> "DingTalk"
    "Ask" --> "Feishu"
    "Ask" --> "QQ"
    "Ask" --> "Discord"
    "Ask" --> "Console"
    "Ask" --> "TUI"
    "Ask" --> "DesktopApp"
    "Reach" --> "DingTalk"
    "Reach" --> "Feishu"
    "Reach" --> "QQ"
    "Reach" --> "Discord"
    "Reach" --> "Console"
    "Reach" --> "TUI"
    "Reach" --> "DesktopApp"
    "Remember" --> "MemoryFile"
    "Remember" --> "DailyMemory"
    "MemoryFile" --> "AgentWorkspace"
    "DailyMemory" --> "AgentWorkspace"
```

The README lists messaging platforms and the Console, TUI, and desktop app as access paths. The workspace documentation identifies `MEMORY.md` and `memory/` as locations for agent memory. [README.md:36-36](), [README.md:42-42]()

Sources: [README.md:36-36](), [README.md:42-42]()

## Workspace and Data Persistence Mapping

QwenPaw documents a structured configuration layout: global configuration and individual agent configuration. Its working directory layout is organized under agent workspaces and skill pools. [README.md:31-43]()

| Path or file | High-level purpose |
|---|---|
| `config.json` | Global configuration, including provider configuration and the agent list. [README.md:31-43]() |
| `workspaces/{agent_id}/agent.json` | Agent-specific configuration. [README.md:31-43]() |
| `workspaces/{agent_id}/chats.json` | Conversation history. [README.md:31-43]() |
| `workspaces/{agent_id}/MEMORY.md` and `memory/` | Long-term and daily memory files. [README.md:36-36]() |
| `workspaces/{agent_id}/skills/` | Skills available in the agent workspace. [README.md:41-41]() |
| `skill_pool/` | Local shared Skills pool. [README.md:41-41]() |
| `providers.json` | Model provider configuration and API keys, stored under the secret directory. [README.md:37-43]() |

Sources: [README.md:31-43]()

## Key Capabilities

The project describes QwenPaw as a personal assistant with extensible Skills, local and cloud model options, and multiple access channels. The following summarizes its advertised capabilities; implementation details belong in the linked subsystem pages. [README.md:32-43]()

- **Skills and workflows:** Skills are the stated mechanism for extending what the assistant can do, and can be combined with plugins and scheduled tasks into workflows. [README.md:41-41](), [README.md:50-55]()
- **Memory:** The README describes layered memory, including working context, conversation history, and a ReMe-powered personal knowledge base. [README.md:36-36]()
- **Model options:** QwenPaw advertises local model use as well as support for Ollama, LM Studio, and cloud providers. [README.md:37-37]()
- **Security features:** The overview names Sandbox, Tool Guard, File Guard, and Skill Scanner among its built-in security features. [README.md:38-38]()
- **Multiple access paths:** Messaging channels are complemented by the Console, TUI, and desktop app. [README.md:42-42]()

Sources: [README.md:36-55]()

## Subsystem Navigation and Further Reading

This parent page provides orientation rather than implementation guidance. Follow the child pages for practical setup, desktop packaging, and project history. [README.md:31-43]()

- **Getting Started** — Installation options, first-run initialization with `qwenpaw init`, and a quick-start guide. For details, see [Getting Started](#1.1). [README.md:31-43]()
- **Desktop Application** — Desktop application build and distribution topics, including Tauri, PyInstaller, installer hooks, computer-use server, and CI release workflow. For details, see [Desktop Application](#1.2).
- **Release Notes & Roadmap** — Versioned release notes and roadmap/comparison documents. For details, see [Release Notes & Roadmap](#1.3). The version module currently identifies the package as `2.3.0b3`. [src/qwenpaw/__version__.py:1-3]()

Sources: [src/qwenpaw/__version__.py:1-3](), [README.md:31-43]()

---

