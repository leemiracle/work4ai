# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci-scanner.sh](.github/scripts/ci-scanner.sh)
- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODEBASE-GUIDE.md](docs/CODEBASE-GUIDE.md)
- [docs/codebase/reference-map.md](docs/codebase/reference-map.md)
- [docs/codebase/repository-map.md](docs/codebase/repository-map.md)

</details>



## Purpose and Scope

Engram is a local-first persistent memory system for AI coding agents. This parent page introduces its purpose, agent-agnostic interfaces, local storage, and optional sync; the child pages cover the details. [README.md:10-10](), [docs/CODEBASE-GUIDE.md:7-7]()

For the value proposition and session continuity, see [What is Engram?](#1.1). To install Engram and try a first save-and-search cycle, see [Quick Start Guide](#1.2). For the system flow from agents through the binary to storage and sync, see [Architecture Overview](#1.3).

**Sources:** [README.md:10-10](), [docs/CODEBASE-GUIDE.md:7-7]()

---

## What is Engram?

Engram gives coding agents a way to save and retrieve project memory instead of relying only on information in the current session. Its documented model centers on agent-selected memories: agents call `mem_save` after significant work, and Engram persists those memories for later retrieval. [README.md:42-46](), [docs/ARCHITECTURE.md:26-38]()

Engram is designed to work across agent platforms. Integrations can connect through MCP, HTTP, or host-specific plugins; the agent-facing tools and core memory behavior are provided by the Engram runtime rather than requiring each agent to own a separate memory store. [README.md:70-87](), [docs/CODEBASE-GUIDE.md:15-23](), [docs/CODEBASE-GUIDE.md:41-43]()

**Sources:** [README.md:42-46](), [README.md:70-87](), [docs/ARCHITECTURE.md:26-38](), [docs/CODEBASE-GUIDE.md:15-23](), [docs/CODEBASE-GUIDE.md:41-43]()

---

## System Architecture

The `engram` binary brings together user-facing interfaces and the local runtime. CLI commands, the MCP server, the local JSON API, and the terminal UI connect to `internal/store`, which owns local persistence; optional sync components extend that local system for collaboration. [cmd/engram/main.go:1-11](), [docs/CODEBASE-GUIDE.md:17-38]()

**Diagram: Agent and Interface Paths to Local Storage**

```mermaid
flowchart LR
    Agent["AI coding agent"]
    Plugin["Agent plugin"]
    MCP["internal/mcp"]
    API["internal/server"]
    CLI["cmd/engram CLI"]
    TUI["internal/tui"]
    Store["internal/store"]
    SQLite["SQLite + FTS5"]

    Agent --> Plugin
    Agent -->|"MCP stdio"| MCP
    Plugin -->|"local API"| API
    CLI --> Store
    MCP --> Store
    API --> Store
    TUI --> Store
    Store --> SQLite
```

Sources: [docs/CODEBASE-GUIDE.md:15-28](), [docs/CODEBASE-GUIDE.md:41-43](), [cmd/engram/main.go:1-11]()

### Core Components

| Area | Code entities | Role |
|---|---|---|
| Runtime and commands | `cmd/engram` | CLI entry point and composition of runtime components. [docs/CODEBASE-GUIDE.md:17-23]() |
| Agent interface | `internal/mcp` | Exposes `mem_*` tools to MCP clients. [docs/CODEBASE-GUIDE.md:20-21]() |
| Local API | `internal/server` | Provides the local JSON API. [docs/CODEBASE-GUIDE.md:20-22]() |
| Local persistence | `internal/store` | SQLite-backed memory data, including sessions, observations, prompts, relations, and sync mutations. [docs/CODEBASE-GUIDE.md:25-28]() |
| Git-friendly sync | `internal/sync` | Handles chunk-oriented sync and transport. [docs/CODEBASE-GUIDE.md:29-30]() |
| Cloud sync | `internal/cloud/autosync`, `internal/cloud/remote` | Coordinates optional background push/pull and remote transport. [docs/CODEBASE-GUIDE.md:29-38]() |
| Cloud runtime | `internal/cloud/cloudserver`, `internal/cloud/cloudstore` | Provides cloud HTTP services and PostgreSQL persistence. [docs/CODEBASE-GUIDE.md:33-38]() |

Sources: [docs/CODEBASE-GUIDE.md:17-38]()

**Diagram: Memory Concepts Mapped to Code Entities**

```mermaid
flowchart LR
    Work["Coding work"]
    Session["sessions"]
    Memory["observations"]
    Prompt["prompts"]
    Search["FTS5"]
    Store["internal/store"]
    DB["SQLite"]

    Work -->|"grouped as"| Session
    Work -->|"captured as"| Memory
    Work -->|"may include"| Prompt
    Session --> Store
    Memory --> Store
    Prompt --> Store
    Store --> DB
    Memory --> Search
```

Sources: [docs/CODEBASE-GUIDE.md:25-28](), [docs/ARCHITECTURE.md:26-38]()

---

## Data Model and Storage

The local store is the foundation of Engram’s memory system. Its core data includes sessions, observations, prompts, relations, and sync mutations; SQLite and FTS5 support local persistence and search. [docs/CODEBASE-GUIDE.md:25-28](), [docs/CODEBASE-GUIDE.md:41-43]()

Agents can use the MCP tools to capture and retrieve memory. The architecture documentation describes a progressive retrieval flow: search for compact results, inspect surrounding session events with `mem_timeline`, then fetch full observation content with `mem_get_observation` when needed. [docs/ARCHITECTURE.md:66-68](), [docs/ARCHITECTURE.md:72-80]()

For the entities and their relationships, see [Sessions and Observations](#2.1); for retrieval behavior, see [Progressive Disclosure Pattern](#2.3). The store implementation and schema are covered in [Store Module (SQLite + FTS5)](#5.1) and [Data Model and Schema](#5.5).

**Sources:** [docs/CODEBASE-GUIDE.md:25-28](), [docs/CODEBASE-GUIDE.md:41-43](), [docs/ARCHITECTURE.md:66-80]()

---

## Sync and Collaboration

Local SQLite is the source of truth; cloud is described as optional replication and shared access rather than the owner of local data. Engram provides both Git-friendly chunk sync and cloud sync, with cloud autosync coordinating background push and pull through remote transport. [docs/CODEBASE-GUIDE.md:29-43]()

**Diagram: Local Data and Optional Sync Paths**

```mermaid
flowchart LR
    Store["internal/store"]
    SQLite["SQLite"]
    GitSync["internal/sync"]
    Autosync["internal/cloud/autosync"]
    Remote["internal/cloud/remote"]
    CloudServer["internal/cloud/cloudserver"]
    CloudStore["internal/cloud/cloudstore"]
    Postgres["PostgreSQL"]

    Store --> SQLite
    SQLite --> GitSync
    SQLite --> Autosync
    Autosync --> Remote
    Remote -->|"HTTP"| CloudServer
    CloudServer --> CloudStore
    CloudStore --> Postgres
```

Sources: [docs/CODEBASE-GUIDE.md:25-38](), [docs/CODEBASE-GUIDE.md:41-43]()

For implementation details, see [Git Sync (Local Collaboration)](#5.2) and [Cloud Sync (Mutation-Based)](#5.3). For deployment and cloud services, see [Engram Cloud](#6).

**Sources:** [docs/CODEBASE-GUIDE.md:29-43]()

---

## Next Steps

- **[What is Engram?](#1.1)** — Explore the core value proposition and persistent memory model.
- **[Quick Start Guide](#1.2)** — Install Engram, configure an agent, and try memory capture and retrieval.
- **[Architecture Overview](#1.3)** — Follow the high-level flow from agent interfaces to local storage and sync.

**Sources:** [README.md:10-10](), [docs/CODEBASE-GUIDE.md:45-57]()

---

# Page: What is Engram?

# What is Engram?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

</details>



**Purpose and scope.** This page explains Engram’s core value proposition: preserving useful memory beyond an AI coding agent’s current session or context window. It focuses on the save-and-retrieve workflow, how agents reach Engram’s memory functions, and what “survives” means in practice. Setup instructions and the broader architecture are covered elsewhere. [README.md:10-10](), [README.md:42-46](), [docs/ARCHITECTURE.md:26-38]()

**Sources:** [README.md:10-10](), [README.md:42-46](), [docs/ARCHITECTURE.md:26-38]()

---

## The Problem: AI Agents Forget Everything

An agent’s working context is not durable: when a session ends, the agent may no longer have the details of prior work. Engram addresses that gap by giving the agent a place to save selected project knowledge and retrieve it later. [README.md:42-46](), [docs/ARCHITECTURE.md:26-38]()

Examples of work an agent may choose to preserve include a bug fix, an architectural decision, or another significant result. Engram’s model is agent-curated: the agent decides what is worth remembering instead of indiscriminately storing every raw tool call. [docs/ARCHITECTURE.md:26-36]()

**Sources:** [README.md:42-46](), [docs/ARCHITECTURE.md:26-38]()

---

## The Solution: Persistent Memory

Engram provides persistent memory for AI coding agents. After significant work, an agent can call `mem_save` with a structured summary; Engram stores it in SQLite and indexes it with FTS5. In a later session, the agent can search for relevant memories or request context. [README.md:10-10](), [docs/ARCHITECTURE.md:28-38]()

This persistence is distinct from keeping a conversation alive. Engram stores selected information outside the agent’s immediate conversation context, so it can be retrieved after a session boundary. The agent’s save and retrieval calls are the bridge between its natural-language work and the stored memory. [docs/ARCHITECTURE.md:28-38]()

**Sources:** [README.md:10-10](), [docs/ARCHITECTURE.md:28-38]()

### Save-and-retrieve flow

```mermaid
flowchart LR
    Work["Natural-language work: bug fix, decision, discovery"] --> Agent["Agent chooses what is worth remembering"]
    Agent --> Save["mem_save"]
    Save --> Store["SQLite with FTS5 indexing"]
    Store --> Later["Later session or context recovery"]
    Later --> Search["mem_search or mem_context"]
    Search --> Agent
```

**Sources:** [docs/ARCHITECTURE.md:26-38]()

---

## System Architecture: Agent-Agnostic Memory

Engram is presented as persistent memory for AI coding agents and supports use with listed agent integrations as well as MCP-compatible agents. Its command-line usage distinguishes `engram mcp` for an MCP server using stdio transport from `engram serve` for starting HTTP and MCP servers. [README.md:10-10](), [README.md:70-87](), [cmd/engram/main.go:1-10]()

The entry point imports the MCP, HTTP server, store, and TUI packages, showing the main binary’s connections to those implementation areas. The available source excerpt does not show the full server wiring, so the diagram below represents package-level entry points rather than every runtime call. [cmd/engram/main.go:33-51]()

**Title: Agent-facing interfaces and memory packages**

```mermaid
flowchart LR
    Agent["Natural-language coding agent"]
    MCPClient["MCP client"]
    MCPCommand["engram mcp"]
    MCPPackage["internal/mcp"]
    HTTPClient["HTTP-capable integration"]
    ServeCommand["engram serve"]
    ServerPackage["internal/server"]
    CLI["engram CLI"]
    StorePackage["internal/store"]

    Agent --> MCPClient
    MCPClient --> MCPCommand
    MCPCommand --> MCPPackage
    Agent --> HTTPClient
    HTTPClient --> ServeCommand
    ServeCommand --> ServerPackage
    CLI --> StorePackage
    MCPPackage --> StorePackage
    ServerPackage --> StorePackage
```

**Sources:** [cmd/engram/main.go:1-10](), [cmd/engram/main.go:33-51](), [README.md:70-87]()

### Natural-language work mapped to code entities

An agent’s request to preserve an important result maps to `mem_save`; later recall maps to `mem_search` or `mem_context`. The architecture guide describes these tools as agent actions and identifies SQLite with FTS5 as the persistence and indexing layer. [docs/ARCHITECTURE.md:28-38]()

**Title: Memory intent to implementation symbols**

```mermaid
flowchart LR
    IntentSave["Natural language: remember this bug fix"]
    AgentDecision["Agent decides the result is significant"]
    ToolSave["mem_save"]
    Persistence["SQLite"]
    Index["FTS5"]
    IntentRecall["Natural language: how was this fixed?"]
    ToolSearch["mem_search"]
    ContextTool["mem_context"]
    Result["Relevant stored context"]

    IntentSave --> AgentDecision
    AgentDecision --> ToolSave
    ToolSave --> Persistence
    Persistence --> Index
    IntentRecall --> ToolSearch
    IntentRecall --> ContextTool
    Index --> ToolSearch
    Persistence --> ContextTool
    ToolSearch --> Result
    ContextTool --> Result
```

**Sources:** [docs/ARCHITECTURE.md:28-38]()

---

## What Gets Remembered: Agent-Curated Memories

Engram’s documented workflow centers on structured observations saved by the agent after significant work. The example in the architecture guide uses a bug-fix title and a structured summary; the guide explicitly contrasts this with capturing every raw tool call. [docs/ARCHITECTURE.md:24-36]()

| Memory activity | What it does |
|---|---|
| `mem_save` | Records a structured summary of significant work for later retrieval. [docs/ARCHITECTURE.md:28-38]() |
| `mem_search` | Searches for relevant prior observations. [docs/ARCHITECTURE.md:72-80]() |
| `mem_context` | Requests prior context, including at session start or after compaction when the agent or integration uses it. [docs/ARCHITECTURE.md:52-62]() |

The available source excerpts establish these memory operations and their workflow but do not provide enough detail to document the complete database schema here. [docs/ARCHITECTURE.md:28-38](), [docs/ARCHITECTURE.md:66-80]()

**Sources:** [docs/ARCHITECTURE.md:24-38](), [docs/ARCHITECTURE.md:52-62](), [docs/ARCHITECTURE.md:66-80]()

---

## How Agents Use Memory: Save and Retrieve

Engram relies on the agent to decide what is valuable to save. A typical sequence is: complete meaningful work, save a structured memory, then retrieve relevant context in a later session. Retrieval can be explicit search or a request for recent project context. [docs/ARCHITECTURE.md:24-38](), [docs/ARCHITECTURE.md:52-62]()

**Title: Agent save and recall sequence**

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant mem_save
    participant SQLite_FTS5
    participant mem_context
    participant mem_search

    User->>Agent: "Request coding work"
    Agent->>Agent: "Complete significant work"
    Agent->>mem_save: "Save structured summary"
    mem_save->>SQLite_FTS5: "Persist and index memory"
    Note over Agent: "A later session or context reset"
    Agent->>mem_context: "Request prior context"
    mem_context->>SQLite_FTS5: "Read stored context"
    SQLite_FTS5-->>Agent: "Previous work context"
    Agent->>mem_search: "Search for a specific prior result"
    mem_search->>SQLite_FTS5: "Find relevant memories"
    SQLite_FTS5-->>Agent: "Relevant observations"
```

**Sources:** [docs/ARCHITECTURE.md:28-38](), [docs/ARCHITECTURE.md:52-62](), [docs/ARCHITECTURE.md:72-80]()

---

## Surviving Compaction: Context Reset Recovery

A compaction or other context reset can remove details from an agent’s immediate working context. Engram’s documented recovery mechanism is to request stored context with `mem_context`; the architecture guide describes this as a way to recover state after compaction. [docs/ARCHITECTURE.md:52-62]()

The guide also distinguishes the available integration behavior: a host plugin may inject prior context, while a bare MCP setup does not automatically inject it. In that case, the agent can request context with `mem_context`. Persistence therefore makes recovery possible, but automatic context injection depends on the integration. [docs/ARCHITECTURE.md:60-62]()

**Sources:** [docs/ARCHITECTURE.md:52-62]()

---

## Collaboration: Sharing Memory

Engram’s architecture guide identifies local Git sync and cloud sync as separate mechanisms. The provided excerpts establish those mechanisms at a high level, but do not include enough implementation detail to describe their complete workflows on this page. [docs/ARCHITECTURE.md:5-5](), [cmd/engram/main.go:33-46]()

**Sources:** [docs/ARCHITECTURE.md:5-5](), [cmd/engram/main.go:33-46]()

---

## Why SQLite + FTS5?

Engram’s documented save flow persists observations to SQLite and indexes them with FTS5. The architecture guide describes `mem_search` as a way to find relevant memories and presents retrieval as a drill-down rather than dumping all stored information into the agent’s context. [docs/ARCHITECTURE.md:28-38](), [docs/ARCHITECTURE.md:72-80]()

The retrieval pattern is progressive: first use `mem_search` for compact results, then use `mem_timeline` to inspect surrounding session events or `mem_get_observation` to retrieve full content. This lets the agent request detail when it needs it. [docs/ARCHITECTURE.md:72-80]()

| Design element | Role |
|---|---|
| SQLite | Persists saved memories. [docs/ARCHITECTURE.md:28-38]() |
| FTS5 | Indexes stored memories for search. [docs/ARCHITECTURE.md:28-38]() |
| `mem_search` | Returns compact search results. [docs/ARCHITECTURE.md:72-80]() |
| `mem_timeline` | Retrieves surrounding context for an observation. [docs/ARCHITECTURE.md:72-80]() |
| `mem_get_observation` | Retrieves the full, untruncated observation. [docs/ARCHITECTURE.md:72-80]() |

**Sources:** [docs/ARCHITECTURE.md:28-38](), [docs/ARCHITECTURE.md:72-80]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/cloud_daemon_probe.go](cmd/engram/cloud_daemon_probe.go)
- [cmd/engram/daemon_version.go](cmd/engram/daemon_version.go)
- [cmd/engram/daemon_version_test.go](cmd/engram/daemon_version_test.go)
- [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/RELEASE-POLICY.md](docs/RELEASE-POLICY.md)
- [docs/SESSION-OWNED-RELEASE-PAIR.md](docs/SESSION-OWNED-RELEASE-PAIR.md)
- [internal/daemon/probe_version_test.go](internal/daemon/probe_version_test.go)
- [internal/setup/pi_install.go](internal/setup/pi_install.go)
- [internal/setup/pi_install_boundary_test.go](internal/setup/pi_install_boundary_test.go)
- [internal/setup/pi_release_preparation_test.go](internal/setup/pi_release_preparation_test.go)
- [internal/setup/setup.go](internal/setup/setup.go)
- [internal/setup/setup_test.go](internal/setup/setup_test.go)
- [plugin/pi/cli.js](plugin/pi/cli.js)
- [plugin/pi/package-lock.json](plugin/pi/package-lock.json)
- [plugin/pi/package.json](plugin/pi/package.json)
- [plugin/pi/test/package-contract.test.mjs](plugin/pi/test/package-contract.test.mjs)

</details>



## Purpose and scope

This guide covers installing Engram, configuring an agent integration, and trying an initial memory save and search. It focuses on the supported setup paths and the tool names agents use; it does not document the full agent-specific behavior or storage implementation. [docs/INSTALLATION.md:24-35](), [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:153-164]()

Sources: [docs/INSTALLATION.md:24-35](), [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:153-164]()

---

## Quick Start Flow

This flow connects common user actions to named commands and components. Engram’s setup package handles agent integration, and the Memory Protocol lists `mem_save` and `mem_search` among the logical tool names. The available files do not specify the full implementation path from those tools to database operations, so the diagram does not infer one. [docs/INSTALLATION.md:24-35](), [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14](), [internal/setup/setup.go:153-164]()

**Diagram: User actions mapped to Engram code entities**

```mermaid
flowchart LR
    Install["Install Engram"] --> Binary["engram binary"]
    Setup["Configure agent"] --> SetupCommand["engram setup agent"]
    SetupCommand --> SetupPackage["internal/setup"]
    Agent["AI coding agent"] --> MCP["engram mcp"]
    Agent --> Save["mem_save"]
    Agent --> Search["mem_search"]
    Protocol["memoryProtocolMarkdown"] --> Save
    Protocol --> Search
```

Sources: [docs/INSTALLATION.md:24-35](), [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14](), [internal/setup/setup.go:153-164]()

---

## Installation

Engram’s installation guide documents Homebrew for macOS and Linux, Go installation or source builds for Windows, and downloadable binaries for all platforms. Choose the latest stable release for general or production use; release candidates are intended for prerelease validation and are not guaranteed to receive security support. [docs/INSTALLATION.md:18-20](), [docs/INSTALLATION.md:24-35](), [docs/INSTALLATION.md:45-74](), [docs/INSTALLATION.md:97-108](), [docs/RELEASE-POLICY.md:5-13]()

### macOS / Linux: Homebrew

The installation guide gives this Homebrew command: [docs/INSTALLATION.md:24-28]()

```bash
brew install gentleman-programming/tap/engram
```

Sources: [docs/INSTALLATION.md:24-28]()

### Windows: Go installation

For the current v3 line, the installation guide documents installing the command with Go and notes that the Go binary directory should be on `PATH`. [docs/INSTALLATION.md:47-65]()

```powershell
go install github.com/Gentleman-Programming/engram/v3/cmd/engram@latest
```

Sources: [docs/INSTALLATION.md:47-65]()

### All platforms: Download a binary

The installation guide also describes downloading a prebuilt binary from GitHub Releases, including a Windows archive example. Select the archive matching the target platform and architecture, then place the extracted executable somewhere available on `PATH`. [docs/INSTALLATION.md:97-108]()

Sources: [docs/INSTALLATION.md:97-108]()

---

## Data Directory and Initialization

On Windows, the installation guide identifies `%USERPROFILE%\.engram\engram.db` as the default data file and documents `ENGRAM_DATA_DIR` as an override. The provided installation excerpt does not show the default data path for macOS or Linux, so this guide does not specify one. [docs/INSTALLATION.md:130-134]()

Sources: [docs/INSTALLATION.md:130-134]()

---

## Agent Setup

Engram works with any MCP-compatible agent. For supported agents, `engram setup <agent>` configures the integration and Memory Protocol; setup is intended to be idempotent and preserves unrelated MCP server entries. It installs MCP or plugin integration only—it does not automatically run cloud configuration or enrollment. [docs/AGENT-SETUP.md:5-15](), [docs/AGENT-SETUP.md:17-41]()

### Automated setup commands

The quick reference lists these setup commands. Pi is a special case: its integration uses native tools rather than registering Engram MCP. [docs/AGENT-SETUP.md:17-41]()

| Agent | Setup command |
|---|---|
| Claude Code | `engram setup claude-code` |
| Pi | `engram setup pi` |
| OpenCode | `engram setup opencode` |
| Gemini CLI | `engram setup gemini-cli` |
| Codex | `engram setup codex` |
| Cursor | `engram setup cursor` |
| Windsurf | `engram setup windsurf` |
| Any MCP-compatible agent | `engram mcp` |

Sources: [docs/AGENT-SETUP.md:17-41]()

### What setup configures

The setup package describes integration-specific behavior: OpenCode gets an installed plugin and MCP registration; Claude Code uses its CLI for plugin installation and durable user-scope MCP registration; Gemini CLI and Codex receive MCP configuration; Pi installs its package and uses native tools for Engram writes. The documented setup command is `engram setup <agent>`. [internal/setup/setup.go:1-14](), [docs/AGENT-SETUP.md:37-41]()

Setup adds the Memory Protocol instructions to the integration. The protocol tells an agent to use the tools exposed by its host and names `mem_save`, `mem_search`, `mem_context`, and `mem_session_summary` as logical tools; actual host-specific names may differ. [internal/setup/setup.go:153-164]()

Sources: [internal/setup/setup.go:1-14](), [docs/AGENT-SETUP.md:37-41](), [internal/setup/setup.go:153-164]()

---

## First Memory Cycle

After configuring an agent, use a short prompt to exercise the memory tools exposed by that host. The Memory Protocol names `mem_save` and `mem_search` as logical tool names, while noting that the agent should call the host-specific registered names. [internal/setup/setup.go:153-164]()

### 1. Save a memory

Ask the agent to remember a specific fact relevant to your work—for example, a project decision or a task outcome. The protocol’s logical save tool is `mem_save`; use the name actually exposed by the agent. [internal/setup/setup.go:153-164]()

### 2. Search for it

Ask the agent to search for the fact you just saved. The protocol’s logical search tool is `mem_search`; the host may expose it under a different registered name. [internal/setup/setup.go:153-164]()

### 3. Understand the tool flow

The available setup code establishes the protocol’s logical tool names, but the supplied source excerpts do not show the definitions or call paths for memory persistence and search. The diagram therefore maps the protocol from agent prompt to logical tool names without asserting an undocumented storage implementation. [internal/setup/setup.go:153-164]()

**Diagram: Memory Protocol terms mapped to code entities**

```mermaid
flowchart TB
    User["User asks agent to remember a fact"] --> Agent["AI coding agent"]
    Agent --> Protocol["memoryProtocolMarkdown"]
    Protocol --> Save["mem_save"]
    UserSearch["User asks agent to find the fact"] --> Agent
    Protocol --> Search["mem_search"]
    Save --> HostTools["Host-specific registered tool names"]
    Search --> HostTools
```

Sources: [internal/setup/setup.go:153-164]()

---

## Implementation Mapping: From Setup to Agent Tools

`internal/setup` is the package responsible for agent plugin installation. Its comments identify the integration strategies for several agents, while the protocol text defines the logical memory tool names. The available excerpts do not establish the underlying store functions or database tables used by those tools. [internal/setup/setup.go:1-14](), [internal/setup/setup.go:153-164]()

**Diagram: Setup and protocol identifiers**

```mermaid
flowchart LR
    User["User runs setup"] --> Command["engram setup agent"]
    Command --> Package["internal/setup"]
    Package --> Integration["Agent MCP or plugin integration"]
    Integration --> Agent["AI coding agent"]
    Agent --> Protocol["memoryProtocolMarkdown"]
    Protocol --> Save["mem_save"]
    Protocol --> Search["mem_search"]
    Protocol --> Context["mem_context"]
    Protocol --> Summary["mem_session_summary"]
```

Sources: [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14](), [internal/setup/setup.go:153-164]()

---

## Troubleshooting

- **Agent does not see the integration:** Restart or reload the agent after setup so it can pick up its updated integration configuration. Setup configures the selected agent’s integration, and the setup guide advises refreshing stale executable registrations with `engram doctor` followed by `engram setup <agent>`. [docs/AGENT-SETUP.md:15](), [docs/AGENT-SETUP.md:37-41]()
- **The Engram executable moved:** For a generic MCP client that retained an old absolute executable path, run `engram doctor` to identify the affected client, then rerun `engram setup <agent>` to refresh its registration. Pi is an exception: its Engram MCP entry is user-owned and must be updated manually. [docs/AGENT-SETUP.md:15]()
- **Pi appears to have both native tools and an Engram MCP entry:** `engram setup pi` does not create or change `mcpServers.engram`. If an existing entry is present in Pi’s `mcp.json`, the setup guide says to remove only that key manually and reload Pi to ensure native-only writes. [docs/AGENT-SETUP.md:57-67]()
- **Cloud setup was expected to happen automatically:** Agent setup does not run `engram cloud config`, `engram cloud enroll`, or `engram cloud upgrade`; cloud onboarding remains CLI-first. [docs/AGENT-SETUP.md:7-13]()

Sources: [docs/AGENT-SETUP.md:7-15](), [docs/AGENT-SETUP.md:37-41](), [docs/AGENT-SETUP.md:57-67]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/diagrams/authentication.es.svg](docs/diagrams/authentication.es.svg)
- [docs/diagrams/authentication.svg](docs/diagrams/authentication.svg)
- [docs/diagrams/autosync.es.svg](docs/diagrams/autosync.es.svg)
- [docs/diagrams/autosync.svg](docs/diagrams/autosync.svg)
- [docs/diagrams/communication.es.svg](docs/diagrams/communication.es.svg)
- [docs/diagrams/communication.svg](docs/diagrams/communication.svg)
- [docs/diagrams/security.es.svg](docs/diagrams/security.es.svg)
- [docs/diagrams/security.svg](docs/diagrams/security.svg)

</details>



## Purpose and Scope

This page describes Engram’s high-level architecture: how agent-facing interfaces reach the local application, how memory operations are represented in the code, and how local storage relates to optional synchronization. Engram describes itself as persistent memory for AI coding agents; the local executable’s usage includes CLI commands, an HTTP-plus-MCP server mode, and an MCP-only stdio mode. [README.md:8-10](), [cmd/engram/main.go:1-10]()

**Sources:** [README.md:8-10](), [cmd/engram/main.go:1-10]()

---

## Architectural Principles

### One executable, multiple entry points

The `cmd/engram` executable is the application entry point. Its usage text documents CLI operations such as `search`, `save`, `context`, and `stats`, as well as `serve` and `mcp` server modes. The entry point imports the local server, MCP, store, sync, cloud autosync, and TUI packages, connecting these capabilities in one program. [cmd/engram/main.go:1-10](), [cmd/engram/main.go:33-50]()

**Sources:** [cmd/engram/main.go:1-10](), [cmd/engram/main.go:33-50]()

### Agent-facing interfaces

Engram’s documented interface options include MCP over stdio and an HTTP-plus-MCP server mode. The architecture documentation describes the MCP server as exposing memory capture, retrieval, session context, and administration tools; it also notes that project resolution occurs when a tool is called. [cmd/engram/main.go:5-6](), [docs/ARCHITECTURE.md:66-68]()

**Sources:** [cmd/engram/main.go:5-6](), [docs/ARCHITECTURE.md:66-68]()

### Local data with optional remote sync

The communication diagram identifies SQLite as the local source of truth and Postgres as the replica log. The cloud runtime constructs a `CloudStore`, configures project and authentication options, and starts a `CloudServer`; the local command imports autosync and remote-sync packages. [docs/diagrams/communication.svg:48-61](), [cmd/engram/main.go:33-45](), [cmd/engram/cloud.go:80-107]()

**Sources:** [docs/diagrams/communication.svg:48-61](), [cmd/engram/main.go:33-45](), [cmd/engram/cloud.go:80-107]()

---

## Component Overview

This diagram maps agent-facing concepts to code entities visible in the provided source: the `engram` executable dispatches to MCP and HTTP server components, while the memory tool flow reaches the store. [cmd/engram/main.go:33-45](), [cmd/engram/main.go:67-79](), [docs/ARCHITECTURE.md:66-68]()

### Diagram: Agent Interfaces to Engram Code Entities

```mermaid
graph LR
    Agent["AI coding agent"]
    MCPClient["MCP client"]
    HTTPClient["HTTP client"]
    Binary["cmd/engram"]
    MCPMode["mcp"]
    ServeMode["serve"]
    MCPPackage["internal/mcp"]
    HTTPPackage["internal/server"]
    StorePackage["internal/store"]
    SQLite["Local SQLite"]
    Agent --> MCPClient
    Agent --> HTTPClient
    MCPClient --> MCPMode
    HTTPClient --> ServeMode
    MCPMode --> Binary
    ServeMode --> Binary
    Binary --> MCPPackage
    Binary --> HTTPPackage
    MCPPackage --> StorePackage
    HTTPPackage --> StorePackage
    StorePackage --> SQLite
```

**Sources:** [cmd/engram/main.go:5-6](), [cmd/engram/main.go:33-45](), [cmd/engram/main.go:67-79](), [docs/ARCHITECTURE.md:66-68]()

### Diagram: Memory Operations and Their Code-Level Route

The documented memory workflow connects an agent’s decision to save a memory with `mem_save`, local persistence, and later retrieval. The architecture documentation names `mem_search`, `mem_timeline`, and `mem_get_observation` as retrieval steps. [docs/ARCHITECTURE.md:26-38](), [docs/ARCHITECTURE.md:72-80]()

```mermaid
flowchart LR
    Agent["Agent decides what to remember"]
    Tool["mem_save"]
    MCP["internal/mcp"]
    Store["internal/store"]
    SQLite["SQLite"]
    Search["mem_search"]
    Timeline["mem_timeline"]
    Get["mem_get_observation"]
    Agent --> Tool
    Tool --> MCP
    MCP --> Store
    Store --> SQLite
    SQLite --> Store
    Store --> Search
    Search --> Agent
    Agent --> Timeline
    Timeline --> Agent
    Agent --> Get
    Get --> Agent
```

**Sources:** [docs/ARCHITECTURE.md:26-38](), [docs/ARCHITECTURE.md:66-80]()

### Code entities

| Code entity | Architectural role |
|---|---|
| `main` in `cmd/engram` | Application entry point; the file documents CLI, HTTP-plus-MCP, and MCP-only modes. [cmd/engram/main.go:1-10]() |
| `store.New` and `store.DefaultConfig` | Store construction and default configuration are exposed through entry-point function variables. [cmd/engram/main.go:67-73]() |
| `server.New` and `(*server.Server).Start` | HTTP server construction and startup are exposed through entry-point function variables. [cmd/engram/main.go:70-73]() |
| `mcp.NewServer`, `mcp.NewServerWithTools`, `mcp.NewServerWithConfig` | MCP server constructors are wired into the executable. [cmd/engram/main.go:75-79]() |
| `runMCPStdio` | The stdio serving function is assigned to `serveMCP`; the configured listener delegates to `mcp-go`’s `StdioServer.Listen`. [cmd/engram/main.go:79-101]() |
| `project.DetectProjectFullWithOptions` | Project detection is configured for inspection-only status checks and separately exposed for commands needing unambiguous identity. [cmd/engram/main.go:104-113]() |
| `autosync`, `remote`, and `internal/sync` | Cloud autosync, remote communication, and local sync packages are imported by the executable. [cmd/engram/main.go:33-46]() |

**Sources:** [cmd/engram/main.go:33-46](), [cmd/engram/main.go:67-113]()

---

## Data Flow Architecture

### Memory persistence and retrieval

The documented write path begins when an agent completes significant work and calls `mem_save` with a structured summary. Engram persists that memory in SQLite with FTS5 indexing; a later session can search for relevant context. [docs/ARCHITECTURE.md:26-38]()

The MCP interface exposes memory capture and retrieval tools, while the executable wires MCP constructors and store operations into its command implementation. [docs/ARCHITECTURE.md:66-68](), [cmd/engram/main.go:75-79](), [cmd/engram/main.go:130-145]()

**Sources:** [docs/ARCHITECTURE.md:26-38](), [docs/ARCHITECTURE.md:66-68](), [cmd/engram/main.go:75-79](), [cmd/engram/main.go:130-145]()

### Diagram: Agent Save and Recall

```mermaid
sequenceDiagram
    participant Agent as "AI coding agent"
    participant MCP as "internal/mcp"
    participant Store as "internal/store"
    participant DB as "SQLite"
    Agent->>MCP: "mem_save structured summary"
    MCP->>Store: "Persist observation"
    Store->>DB: "Write memory and FTS5 index"
    DB-->>Store: "Stored memory"
    Agent->>MCP: "mem_search query"
    MCP->>Store: "Search memories"
    Store->>DB: "Read matching memories"
    DB-->>Store: "Search results"
    Store-->>MCP: "Results"
    MCP-->>Agent: "Relevant context"
```

**Sources:** [docs/ARCHITECTURE.md:26-38](), [docs/ARCHITECTURE.md:66-80]()

### Contextual retrieval

The documented progressive-disclosure workflow starts with `mem_search` for compact results, uses `mem_timeline` to inspect surrounding events, and calls `mem_get_observation` for full content. This separates broad discovery from detailed retrieval. [docs/ARCHITECTURE.md:72-80]()

**Sources:** [docs/ARCHITECTURE.md:72-80]()

---

## Interface Layer

### MCP and HTTP

The executable documents `engram serve` as starting HTTP and MCP servers, and `engram mcp` as starting the MCP server using stdio transport. The MCP architecture documentation describes its tools as supporting memory capture, retrieval, session context, and administration. [cmd/engram/main.go:3-10](), [docs/ARCHITECTURE.md:66-68]()

**Sources:** [cmd/engram/main.go:3-10](), [docs/ARCHITECTURE.md:66-68]()

### MCP stdio lifecycle

The executable configures `mcpStdioInput` from standard input and provides `listenMCPStdio` as a wrapper around `mcpserver.NewStdioServer(server).Listen`. Its comments specify that `runMCPStdio` wraps the input in one EOF-shutdown reader and that shutdown can stop autosync when the parent closes the stdio pipe or a termination signal arrives. [cmd/engram/main.go:81-102]()

**Sources:** [cmd/engram/main.go:81-102]()

### HTTP server and local operations

The entry point exposes `server.New` and `(*server.Server).Start` through function variables. It also wires store operations such as `Search`, `AddObservation`, `Timeline`, `FormatContext`, `Stats`, and export methods through local wrappers. [cmd/engram/main.go:67-73](), [cmd/engram/main.go:130-149]()

**Sources:** [cmd/engram/main.go:67-73](), [cmd/engram/main.go:130-149]()

---

## Project Resolution

Project detection is part of the local executable’s architecture. The `detectProject` wrapper calls `project.DetectProjectFullWithOptions` with `InspectOnly: true`, returning no project when detection errors or identifies an unbound Git project. The separate `detectProjectFull` function variable exposes full detection for commands that require unambiguous identity. [cmd/engram/main.go:104-113]()

The MCP documentation states that project resolution occurs at tool-call time. [docs/ARCHITECTURE.md:66-68]()

**Sources:** [cmd/engram/main.go:104-113](), [docs/ARCHITECTURE.md:66-68]()

---

## Synchronization Systems

Engram’s architecture includes local Git-oriented sync and optional cloud sync. The executable imports `internal/sync`, cloud autosync, and remote packages; the cloud runtime builds a PostgreSQL-backed `CloudStore` and a `CloudServer`. [cmd/engram/main.go:33-46](), [cmd/engram/cloud.go:13-22](), [cmd/engram/cloud.go:80-107]()

### Git-based sync

The executable imports `internal/sync` as `engramsync`, establishing the local sync package as part of the application. The architecture document describes MCP tools and session behavior, but the supplied excerpts do not show the implementation details of Git chunk export or import; those specifics are not expanded here. [cmd/engram/main.go:33-46]()

**Sources:** [cmd/engram/main.go:33-46]()

### Cloud sync

The cloud runtime creates a `CloudStore`, normalizes allowed projects, backfills allowed-project mutation chunks, configures dashboard project scope and authentication, then constructs a `CloudServer` with runtime options. The runtime’s `Start` method starts the server and closes the store afterward. [cmd/engram/cloud.go:70-107]()

Cloud server options include the configured host, project authorizer, admin identity store, principal state store, dashboard admin token, maximum push-body size, sync-status provider, and version. [cmd/engram/cloud.go:109-124]()

**Sources:** [cmd/engram/cloud.go:70-107](), [cmd/engram/cloud.go:109-124]()

### Diagram: Local Store and Cloud Runtime

```mermaid
flowchart LR
    Agent["Agent or local client"]
    Binary["cmd/engram"]
    Store["internal/store"]
    LocalDB["Local SQLite"]
    Autosync["internal/cloud/autosync"]
    Remote["internal/cloud/remote"]
    CloudStore["cloudstore.CloudStore"]
    CloudServer["cloudserver.CloudServer"]
    Agent --> Binary
    Binary --> Store
    Store --> LocalDB
    Binary --> Autosync
    Autosync --> Remote
    Remote --> CloudServer
    CloudServer --> CloudStore
```

**Sources:** [cmd/engram/main.go:33-46](), [cmd/engram/main.go:67-79](), [cmd/engram/cloud.go:70-107]()

### Diagram: Cloud Runtime Construction

```mermaid
sequenceDiagram
    participant Entry as "cmd/engram"
    participant Runtime as "newCloudRuntime"
    participant Store as "cloudstore.New"
    participant Auth as "buildRuntimeAuthenticator"
    participant Server as "cloudserver.New"
    Entry->>Runtime: "Create runtime from cloud.Config"
    Runtime->>Store: "Open CloudStore"
    Runtime->>Runtime: "Normalize projects and backfill mutation chunks"
    Runtime->>Runtime: "Set dashboard project scope"
    Runtime->>Auth: "Build authenticator"
    Runtime->>Server: "Construct CloudServer with options"
    Runtime-->>Entry: "defaultCloudRuntime"
    Entry->>Server: "Start"
```

**Sources:** [cmd/engram/cloud.go:80-107](), [cmd/engram/cloud.go:109-124](), [cmd/engram/cloud.go:127-169]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [docs/codebase/memory-core.md](docs/codebase/memory-core.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_save_relevance_test.go](internal/mcp/mcp_save_relevance_test.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/project/detect.go](internal/project/detect.go)
- [internal/project/detect_test.go](internal/project/detect_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/candidate_relevance.go](internal/store/candidate_relevance.go)
- [internal/store/candidate_relevance_equivalence_test.go](internal/store/candidate_relevance_equivalence_test.go)
- [internal/store/candidate_relevance_test.go](internal/store/candidate_relevance_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



This page defines Engram's fundamental conceptual model, including sessions, observations, prompts, the Memory Protocol, progressive disclosure, deduplication, and project identity resolution. As a high-level parent page, it provides an architectural overview of these concepts and links to detailed child pages for deeper technical dives.

For interface bindings, see [User Interfaces](#3). For database schema implementation details, see [Store Module (SQLite + FTS5)](#5.1).

---

## 2.1. Sessions and Observations

Engram's data model is anchored by three core entities: **sessions**, which group a contiguous unit of work; **observations**, which capture curated atomic memories (decisions, bugfixes, discoveries); and **prompts**, which record user instructions and goals [docs/codebase/memory-core.md:29-40](). All entities are persisted in SQLite with full-text search index support [internal/store/store.go:1-5]().

The relationship between natural language memory concepts and their underlying code implementations in `internal/store` is illustrated below.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Agent Session"] --> O["Curated Observation"]
        S --> P["User Prompt"]
    end

    subgraph "Code Entity Space"
        StoreGo["internal/store/store.go"] --> SessionsTable["sessions table"]
        StoreGo --> ObservationsTable["observations table"]
        StoreGo --> PromptsTable["user_prompts table"]
        StoreGo --> FTSIndex["observations_fts / prompts_fts"]
    end

    S -.-> SessionsTable
    O -.-> ObservationsTable
    P -.-> PromptsTable
```
*Diagram: Bridging Session and Observation concepts to `internal/store/store.go` entities.*

For complete data model specifications, field attributes, and state transitions, see [Sessions and Observations](#2.1).

Sources: [internal/store/store.go:1-5](), [docs/codebase/memory-core.md:29-40]()

---

## 2.2. Memory Protocol

The Memory Protocol establishes mandatory behavioral rules governing when and how AI coding agents interact with Engram [docs/codebase/memory-core.md:43-52](). It specifies rules for proactive saving upon completing tasks, reactive and proactive searching, closing sessions cleanly, and recovering context following a compaction event.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Agent["AI Coding Agent"] --> Save["Save Triggers"]
        Agent --> Search["Search Strategy"]
        Agent --> Close["Session Close"]
        Agent --> Recover["Post-Compaction"]
    end

    subgraph "Code Entity Space"
        MCPGo["internal/mcp/mcp.go"] --> Tools["mem_save, mem_search, mem_session_end"]
        StoreGo2["internal/store/store.go"] --> Persist["Store Operations"]
    end

    Save -.-> Tools
    Search -.-> Tools
    Close -.-> Tools
    Recover -.-> Tools
```
*Diagram: Bridging Memory Protocol actions to `internal/mcp/mcp.go` tool registrations.*

For detailed protocol specifications and agent behavioral constraints, see [Memory Protocol](#2.2).

Sources: [internal/mcp/mcp.go:1-14](), [docs/codebase/memory-core.md:43-52]()

---

## 2.3. Progressive Disclosure Pattern

To optimize token consumption, Engram implements a three-tier retrieval strategy known as the Progressive Disclosure Pattern [docs/codebase/memory-core.md:52](). Rather than injecting full observation histories into agent contexts, agents initially fetch compact search summaries (`mem_search`), optionally inspect chronological neighborhoods (`mem_timeline`), and retrieve full details (`mem_get_observation`) only when strictly necessary [docs/codebase/memory-core.md:26]().

For detailed tier definitions and search optimization workflows, see [Progressive Disclosure Pattern](#2.3).

Sources: [docs/codebase/memory-core.md:26](), [docs/codebase/memory-core.md:52]()

---

## 2.4. Topic Keys and Deduplication

Engram maintains memory hygiene through two primary mechanisms: **topic-key upserts**, which update existing records for evolving subjects rather than creating duplicate rows, and **content-based deduplication**, which detects identical content within a rolling time window (`DedupeWindow`) and increments duplicate counters [docs/codebase/memory-core.md:86]().

For deeper mechanics on revision tracking, upsert logic, and conflict resolution, see [Topic Keys and Deduplication](#2.4).

Sources: [internal/store/store_test.go:35](), [docs/codebase/memory-core.md:86]()

---

## 2.5. Project Detection, Identity and Aliases

Engram automatically resolves the canonical project context for any session or write operation by inspecting local git metadata (remotes, root directories), fallback directory basenames, or explicit process-level overrides (`ENGRAM_PROJECT` / `--project`) implemented in `internal/project` [internal/project/detect.go:36-58](). When multiple git repositories exist in the working directory without disambiguation, the system returns an ambiguous-project error to prevent incorrect data partitioning [internal/project/detect.go:24-26]().

For configuration precedence rules, alias administration, and ambiguity resolution, see [Project Detection, Identity and Aliases](#2.5).

Sources: [internal/project/detect.go:24-58]()

---

# Page: Sessions and Observations

# Sessions and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



## Purpose and scope

This page describes the session-and-observation relationship visible in the supplied store, MCP, server, and end-to-end test excerpts. In the demonstrated data flow, a session is created with an ID, project, and directory; observations are then written with a `session_id` and memory fields such as type, title, content, project, and scope. [internal/server/server_e2e_test.go:157-179]()

Sources: [internal/server/server_e2e_test.go:157-179]()

---

## Overview

The store package is described as Engram’s persistent memory engine: it uses SQLite with FTS5 to store and retrieve observations from AI coding sessions, and the HTTP server, MCP server, CLI, and plugins use it. [internal/store/store.go:1-6]()

The excerpts show two related records: a session registered through `CreateSession` or `POST /sessions`, and observations associated with that session through `AddObservation` or `POST /observations`. The end-to-end test demonstrates a session followed by two observations using the same session ID. [internal/server/server_e2e_test.go:157-201]()

### Natural Language to Code Entity Mapping

This diagram maps the concepts in this page to names and operations present in the supplied code excerpts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Work["A work session"]
        Memory["A saved observation"]
        Topic["A named memory topic"]
    end

    subgraph "Code Entity Space"
        Create["Store.CreateSession"]
        Add["Store.AddObservation"]
        Params["store.AddObservationParams"]
        Route["POST /sessions"]
        ObsRoute["POST /observations"]
        TopicKey["topic_key"]
    end

    Work --> Create
    Work --> Route
    Memory --> Add
    Memory --> Params
    Memory --> ObsRoute
    Topic --> TopicKey
    Route -->|"registers session_id"| ObsRoute
    Create -->|"session_id supplied to observation"| Add
    TopicKey -->|"same key returns same observation ID in test"| ObsRoute
```

Sources: [internal/server/server_e2e_test.go:157-201](), [internal/store/store_test.go:75-80]()

### Session-to-observation relationship

In the end-to-end example, `POST /sessions` registers `s-e2e` for project `engram` and directory `/tmp/engram`. Subsequent `POST /observations` requests use `session_id: "s-e2e"`, demonstrating the session ID as the association from each observation to its session. [internal/server/server_e2e_test.go:157-179]()

Sources: [internal/server/server_e2e_test.go:157-179]()

---

## Sessions

A session is created through `Store.CreateSession` in the shown tests, with an ID, project name, and directory. The HTTP end-to-end test uses the same three values in a `POST /sessions` request. [internal/store/store_test.go:75-80](), [internal/server/server_e2e_test.go:157-169]()

| Session input | Example | Evidence |
|---|---|---|
| `id` | `s-e2e` | The HTTP request creates a session with this ID. [internal/server/server_e2e_test.go:161-169]() |
| `project` | `engram` | The HTTP request associates the session with this project. [internal/server/server_e2e_test.go:161-165]() |
| `directory` | `/tmp/engram` | The HTTP request supplies this directory. [internal/server/server_e2e_test.go:161-165]() |

The excerpts do not show the complete session type definition or the full session lifecycle API. They do show that observation writes reference the session ID, and that store errors include `ErrSessionNotFound`, `ErrSessionIDRequired`, and `ErrSessionAlreadyEnded`. [internal/store/store.go:67-73]()

Sources: [internal/store/store.go:67-73](), [internal/store/store_test.go:75-80](), [internal/server/server_e2e_test.go:157-169]()

### Session registration and observation association

The test creates the session before posting observations that reference it. This documents the relationship and order exercised by the HTTP API test; it does not establish every runtime requirement or lifecycle rule. [internal/server/server_e2e_test.go:157-179]()

**Diagram: HTTP session registration followed by observation writes**

```mermaid
sequenceDiagram
    participant Client as "HTTP client"
    participant Sessions as "POST /sessions"
    participant Observations as "POST /observations"
    participant Store as "internal/store"

    Client->>Sessions: "id, project, directory"
    Sessions->>Store: "Create session s-e2e"
    Client->>Observations: "session_id s-e2e, observation fields"
    Observations->>Store: "Add observation"
    Client->>Observations: "session_id s-e2e, topic_key"
    Observations->>Store: "Add observation or update topic record"
```

Sources: [internal/server/server_e2e_test.go:157-201]()

---

## Observations

The store package describes observations as the persistent memories stored and retrieved from AI coding sessions. The end-to-end API test demonstrates observation fields including `session_id`, `type`, `title`, `content`, `project`, `scope`, and optional `topic_key`. [internal/store/store.go:1-6](), [internal/server/server_e2e_test.go:171-179]()

An observation write in the test is associated with the previously created session by `session_id`. The test checks that an observation created with a topic key and a later write using the same topic key return the same observation ID. [internal/server/server_e2e_test.go:171-201]()

Sources: [internal/store/store.go:1-6](), [internal/server/server_e2e_test.go:171-201]()

### Observation write data flow

The MCP package provides an interface for memory tools over MCP stdio, and its comments identify `mem_save` as a tool agents use. The supplied excerpts also show the HTTP observation route exercising the store through its API. The exact handler-to-store call path is not visible in these excerpts. [internal/mcp/mcp.go:1-13](), [internal/server/server_e2e_test.go:171-201]()

**Diagram: interface names and store operation**

```mermaid
flowchart LR
    Agent["AI agent"]
    MCP["internal/mcp"]
    Save["mem_save"]
    HTTP["POST /observations"]
    Store["internal/store"]
    Add["AddObservation"]
    Record["Observation associated by session_id"]

    Agent --> MCP
    MCP --> Save
    Save --> Store
    Agent --> HTTP
    HTTP --> Store
    Store --> Add
    Add --> Record
```

Sources: [internal/mcp/mcp.go:1-13](), [internal/server/server_e2e_test.go:171-201](), [internal/store/store.go:1-6]()

### Topic-key upsert behavior

The HTTP end-to-end test creates an observation with `topic_key: "architecture/auth-model"` and then submits another observation with the same session and topic key but changed content. It verifies that both responses contain the same observation ID. This demonstrates same-key identity reuse in that tested route scenario. [internal/server/server_e2e_test.go:171-201]()

| First write | Second write | Observed result |
|---|---|---|
| Topic key `architecture/auth-model`; initial content | Same topic key; revised content | Both response IDs are equal. [internal/server/server_e2e_test.go:171-201]() |

Sources: [internal/server/server_e2e_test.go:171-201]()

### Project ownership and guarded mutations

Store tests demonstrate creating a session for a project and adding an observation with project and scope values. They also test project-guarded observation updates and deletes: invalid or mismatching `expected_project` values are rejected, while a normalized matching project permits the tested mutation. [internal/store/store_test.go:70-120]()

The store defines sentinel errors for project requirements, session ownership mismatch, observation project mismatch, and immutable observation project ownership. These errors indicate that project association participates in write validation; the excerpts do not provide the complete resolution algorithm. [internal/store/store.go:76-90]()

Sources: [internal/store/store.go:76-90](), [internal/store/store_test.go:70-120]()

---

## Project Detection and Context

The supplied excerpts establish that sessions and observations carry project information in the exercised APIs and store calls. They do not include the project-detection implementation, so this page does not specify how Engram resolves a project from a working directory, Git metadata, configuration, or aliases. [internal/server/server_e2e_test.go:161-179](), [internal/store/store_test.go:75-80]()

Sources: [internal/server/server_e2e_test.go:161-179](), [internal/store/store_test.go:75-80]()

---

## Topic Keys and Upsert Behavior

In the HTTP test, `topic_key` identifies a topic-specific observation: a second write using the same key returns the first write’s observation ID. The test’s second payload changes the content, but the excerpt does not establish all revision-count or conflict behavior for topic-key writes. [internal/server/server_e2e_test.go:171-201]()

Sources: [internal/server/server_e2e_test.go:171-201]()

---

## Content Deduplication

The supplied store excerpt declares `ErrObservationOperationConflict` and related observation errors, but does not show the implementation of content deduplication or its time window. The test excerpt configures a one-hour `DedupeWindow` for a test store; that setup alone does not specify the complete deduplication behavior. [internal/store/store.go:89-99](), [internal/store/store_test.go:31-44]()

Sources: [internal/store/store.go:89-99](), [internal/store/store_test.go:31-44]()

---

## Observation Lifecycle State

The supplied excerpts do not show an observation lifecycle-state method or its implementation. They do show observation-related sentinel errors and test coverage for guarded update and delete operations, but those excerpts are insufficient to define states such as active or needs-review. [internal/store/store.go:73-99](), [internal/store/store_test.go:70-154]()

Sources: [internal/store/store.go:73-99](), [internal/store/store_test.go:70-154]()

---

# Page: Memory Protocol

# Memory Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [internal/mcp/activity.go](internal/mcp/activity.go)
- [internal/mcp/activity_test.go](internal/mcp/activity_test.go)
- [internal/setup/plugins/opencode/engram.ts](internal/setup/plugins/opencode/engram.ts)
- [plugin/canonical_project_resolution_test.go](plugin/canonical_project_resolution_test.go)
- [plugin/claude-code/.claude-plugin/plugin.json](plugin/claude-code/.claude-plugin/plugin.json)
- [plugin/claude-code/hooks/hooks.json](plugin/claude-code/hooks/hooks.json)
- [plugin/claude-code/scripts/_helpers.sh](plugin/claude-code/scripts/_helpers.sh)
- [plugin/claude-code/scripts/post-compaction.sh](plugin/claude-code/scripts/post-compaction.sh)
- [plugin/claude-code/scripts/session-start.sh](plugin/claude-code/scripts/session-start.sh)
- [plugin/claude-code/scripts/subagent-stop.sh](plugin/claude-code/scripts/subagent-stop.sh)
- [plugin/claude-code/scripts/user-prompt-submit.ps1](plugin/claude-code/scripts/user-prompt-submit.ps1)
- [plugin/claude-code/scripts/user-prompt-submit.sh](plugin/claude-code/scripts/user-prompt-submit.sh)
- [plugin/claude-code/skills/memory/SKILL.md](plugin/claude-code/skills/memory/SKILL.md)
- [plugin/claude_code_hook_behavior_test.go](plugin/claude_code_hook_behavior_test.go)
- [plugin/claude_code_hook_enforcement_test.go](plugin/claude_code_hook_enforcement_test.go)
- [plugin/claude_code_windows_user_prompt_test.go](plugin/claude_code_windows_user_prompt_test.go)
- [plugin/opencode/engram.test.mjs](plugin/opencode/engram.test.mjs)
- [plugin/opencode/engram.test.mts](plugin/opencode/engram.test.mts)
- [plugin/opencode/engram.ts](plugin/opencode/engram.ts)
- [plugin/opencode/engram.v2.real-server.test.mjs](plugin/opencode/engram.v2.real-server.test.mjs)
- [plugin/opencode/engram.v2.test.mjs](plugin/opencode/engram.v2.test.mjs)

</details>



## Purpose and Scope

The Memory Protocol is a set of behavioral instructions for agents using Engram. It governs selective memory writes, recall, significant session closure, and recovery after compaction. The protocol is delivered through agent integrations; the host or adapter may separately own session registration and lifecycle closure. [plugin/opencode/engram.ts:64-70]()[plugin/opencode/engram.ts:131-136]()[plugin/claude-code/skills/memory/SKILL.md:5-8]()

This page describes the agent-facing behavior supported by the provided OpenCode and Claude Code protocol instructions. It does not prescribe a save after every task: agents are instructed to retain verified, durable knowledge that is costly to reconstruct, and to avoid routine progress, speculation, secrets, and raw dumps. [plugin/opencode/engram.ts:85-94]()[plugin/claude-code/skills/memory/SKILL.md:22-31]()

Sources: [plugin/opencode/engram.ts:64-70]()[plugin/opencode/engram.ts:85-94]()[plugin/claude-code/skills/memory/SKILL.md:5-8]()[plugin/claude-code/skills/memory/SKILL.md:22-31]()

---

## Overview

The protocol is injected as instructions in an agent’s context. Its rules cover selective saving, searching when recall is materially useful, significant explicit closure or handoff, and compaction recovery. The OpenCode plugin’s `MEMORY_INSTRUCTIONS` block states that agents must follow the protocol without waiting for activation. [plugin/opencode/engram.ts:64-70]()[plugin/opencode/engram.ts:85-94]()[plugin/opencode/engram.ts:116-136]()

The behavioral contract is selective rather than event-driven:

- Save verified, durable knowledge that would be costly to reconstruct, such as decisions with rationale, non-obvious root causes, constraints, and resumption-relevant pending work. [plugin/opencode/engram.ts:85-90]()
- Do not save every task, response, or event; exclude secrets, private data, speculation, raw dumps, and routine progress. [plugin/opencode/engram.ts:87-94]()
- Search for recall or related work when materially useful; a mere project mention does not require a search. [plugin/opencode/engram.ts:116-125]()
- Report unavailable evidence honestly, do not claim unconfirmed persistence, and continue unrelated work if bookkeeping fails. [plugin/opencode/engram.ts:92-94]()[plugin/opencode/engram.ts:127-129]()

The OpenCode instructions distinguish logical tool names from host-registered names: agents must call the names actually exposed by OpenCode, which may qualify an MCP tool name, for example as `engram_mem_save`. [plugin/opencode/engram.ts:72-83]()

Sources: [plugin/opencode/engram.ts:64-94]()[plugin/opencode/engram.ts:116-129]()

---

## Mandatory Saving Triggers

The protocol does not require saving immediately after every task or event. It asks agents to persist selected, verified knowledge that is durable and costly to reconstruct, and to group related conclusions deliberately. Examples include decisions with rationale, non-obvious root causes, real constraints, and work that matters for resumption. [plugin/opencode/engram.ts:85-94]()[plugin/claude-code/skills/memory/SKILL.md:22-31]()

| Save when the result is… | Protocol guidance |
|---|---|
| A verified decision with rationale | Preserve the decision and why it was made. [plugin/opencode/engram.ts:87-89]() |
| A non-obvious root cause or discovery | Record knowledge that would be costly to reconstruct. [plugin/opencode/engram.ts:87-89]() |
| A real constraint | Capture constraints that affect future work. [plugin/opencode/engram.ts:87-89]() |
| Resumption-relevant pending work | Include it when it will help a later session continue. [plugin/opencode/engram.ts:87-89]() |
| Routine progress, speculation, secrets, private data, or raw output | Do not persist these as memories. [plugin/opencode/engram.ts:89-94]() |

### Structured Content Format

For a `mem_save`, the instructions specify a short, searchable title, a memory `type`, and a `scope`; `topic_key` is optional but recommended for evolving topics. Content should explain **What**, **Why**, and **Where**, with **Learned** for gotchas or surprising details when applicable. The listed types are `bugfix`, `decision`, `architecture`, `discovery`, `pattern`, `config`, and `preference`; the listed scopes are `project` (default), `personal`, and `global`. [plugin/opencode/engram.ts:96-105]()[plugin/claude-code/skills/memory/SKILL.md:33-42]()

| Field | Protocol guidance |
|---|---|
| `title` | Use a short, searchable verb-plus-subject title. [plugin/opencode/engram.ts:96-98]() |
| `type` | Choose from the listed memory types. [plugin/opencode/engram.ts:96-100]() |
| `scope` | Use `project` by default, or `personal` / `global` where appropriate. [plugin/opencode/engram.ts:98-100]() |
| `topic_key` | Use a deliberate stable key for an evolving topic when useful. [plugin/opencode/engram.ts:99-100]() |
| `content` | Include What, Why, Where, and Learned when there are learnings to capture. [plugin/opencode/engram.ts:101-105]() |

Sources: [plugin/opencode/engram.ts:85-105]()[plugin/claude-code/skills/memory/SKILL.md:22-42]()

---

## Data Flow and Protocol Injection

The protocol bridges natural-language instructions into tool calls exposed by the agent host. The OpenCode adapter defines `MEMORY_INSTRUCTIONS`; its text tells the agent which logical Engram tools to use and how to apply the protocol. OpenCode may expose those tools under qualified IDs such as `engram_mem_save`. [plugin/opencode/engram.ts:58-62]()[plugin/opencode/engram.ts:64-83]()

### Natural-Language Instructions to OpenCode Entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Recall["User asks to recall past work"]
        Durable["Verified durable learning"]
        Handoff["Significant closure or handoff"]
        Reset["Compaction or context reset"]
    end

    subgraph "Code Entity Space"
        Instructions["MEMORY_INSTRUCTIONS"]
        ContextTool["mem_context"]
        SearchTool["mem_search"]
        GetTool["mem_get_observation"]
        SaveTool["mem_save"]
        SummaryTool["mem_session_summary"]
        HostNames["OpenCode-qualified tool names"]
    end

    Recall --> Instructions
    Durable --> Instructions
    Handoff --> Instructions
    Reset --> Instructions
    Instructions --> ContextTool
    ContextTool --> SearchTool
    SearchTool --> GetTool
    Instructions --> SaveTool
    Instructions --> SummaryTool
    HostNames -. "example: engram_mem_save" .-> SaveTool
```

Sources: [plugin/opencode/engram.ts:58-83]()[plugin/opencode/engram.ts:85-105]()[plugin/opencode/engram.ts:116-136]()

The Claude Code integration similarly injects protocol text through its session-start hook. The hook registers the session, fetches project context when a project is resolved, and emits protocol text unless the protocol mode is `slim`. The source also identifies `post-compaction.sh` as the compaction hook configured for the `compact` matcher. [plugin/claude-code/scripts/session-start.sh:45-49]()[plugin/claude-code/scripts/session-start.sh:135-161]()[plugin/claude-code/hooks/hooks.json:41-50]()

### Natural-Language Lifecycle to Claude Code Hook Entities

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Start["Session begins or resumes"]
        Recall["Agent needs prior context"]
        Compact["Compaction occurs"]
        Close["Session lifecycle ends"]
    end

    subgraph "Code Entity Space"
        StartHook["SessionStart"]
        StartScript["scripts/session-start.sh"]
        ContextEndpoint["/context"]
        CompactHook["matcher: compact"]
        CompactScript["scripts/post-compaction.sh"]
        SummaryTool["mem_session_summary"]
        SessionEndHook["SessionEnd"]
        EndScript["scripts/session-end.sh"]
    end

    Start --> StartHook
    StartHook --> StartScript
    StartScript --> ContextEndpoint
    Recall --> ContextEndpoint
    Compact --> CompactHook
    CompactHook --> CompactScript
    CompactScript --> SummaryTool
    Close --> SessionEndHook
    SessionEndHook --> EndScript
```

Sources: [plugin/claude-code/hooks/hooks.json:17-50]()[plugin/claude-code/hooks/hooks.json:87-97]()[plugin/claude-code/scripts/session-start.sh:45-49]()[plugin/claude-code/scripts/session-start.sh:135-161]()[plugin/claude-code/scripts/post-compaction.sh:17-30]()[plugin/claude-code/scripts/post-compaction.sh:99-119]()

---

## Retrieval Strategy (Progressive Disclosure)

For recall requests or references to past work, the OpenCode protocol prescribes this order:

1. **`mem_context`** — check recent session history first. [plugin/opencode/engram.ts:116-121]()
2. **`mem_search`** — if context does not contain the answer, search relevant keywords. [plugin/opencode/engram.ts:120-123]()
3. **`mem_get_observation`** — when a search match is found, retrieve the full, untruncated observation. [plugin/opencode/engram.ts:120-123]()

Search is recommended when materially useful for recall or related work, not merely because the current conversation mentions a project. Agents may narrow by project or type as needed. [plugin/opencode/engram.ts:124-125]()

For selected writes on an evolving topic, the protocol adds an identity check: search the bounded topic in the intended project and scope, read candidates in full with `mem_get_observation`, and use `mem_update` by ID for the same topic. A failed read is not evidence that no matching memory exists. [plugin/opencode/engram.ts:107-114]()

Sources: [plugin/opencode/engram.ts:107-125]()

---

## Session Close Protocol

At significant explicit closure or handoff, call `mem_session_summary` with the fields **Goal**, **Instructions**, **Discoveries**, **Accomplished**, **Next Steps**, and **Relevant Files**. An ordinary task completion does not require a summary. [plugin/opencode/engram.ts:131-136]()[plugin/claude-code/skills/memory/SKILL.md:68-73]()

The summary is not itself session termination. The protocol says the adapter owns lifecycle registration and closure independently of the agent’s summary; the Claude skill likewise assigns lifecycle closure to Claude’s `SessionEnd` hook. [plugin/opencode/engram.ts:133-136]()[plugin/claude-code/skills/memory/SKILL.md:68-73]()

Memory operations are internal bookkeeping, not the user-facing answer. Complete required memory work before composing the completed-task reply; the final response should be the turn’s last message, with no later tool calls. If memory work fails or needs follow-up, still provide the answer. [plugin/opencode/engram.ts:127-129]()

Sources: [plugin/opencode/engram.ts:127-136]()[plugin/claude-code/skills/memory/SKILL.md:64-73]()

---

## Compaction Handling

Claude Code’s post-compaction hook emits a recovery instruction that requires the agent to perform these steps in order: persist the compacted summary using `mem_session_summary`, call `mem_context` for the project, search for additional detail if needed, and only then continue work. [plugin/claude-code/scripts/post-compaction.sh:99-114]()

The hook registers the session before requesting context. It uses `resume=true` through the Claude session registration helper because a root session may already have ended; it then fetches bounded context for the resolved project when one is available. [plugin/claude-code/scripts/post-compaction.sh:17-30]()

### Compaction Recovery Sequence

```mermaid
sequenceDiagram
    participant Hook as "post-compaction.sh"
    participant Agent as "Agent"
    participant Summary as "mem_session_summary"
    participant Context as "mem_context"
    participant Search as "mem_search"
    participant Continue as "Continue work"

    Hook->>Agent: "Inject ordered recovery instructions"
    Agent->>Summary: "Persist compacted summary"
    Agent->>Context: "Recover project context"
    opt "More topic detail is needed"
        Agent->>Search: "Search relevant keywords"
    end
    Agent->>Continue: "Resume the requested work"
```

Sources: [plugin/claude-code/scripts/post-compaction.sh:17-30]()[plugin/claude-code/scripts/post-compaction.sh:99-119]()

The protocol distinguishes compaction recovery from ordinary context retrieval: the compacted summary must be persisted first, then `mem_context` is called, and work resumes only after those steps. [plugin/claude-code/scripts/post-compaction.sh:102-114]()[plugin/claude-code/skills/memory/SKILL.md:86-93]()

Sources: [plugin/claude-code/scripts/post-compaction.sh:99-119]()[plugin/claude-code/skills/memory/SKILL.md:86-93]()

---

## Topic Keys and Upsert Behavior

For evolving topics, `topic_key` is a stable identifier to keep when updating the same bounded topic. The protocol requires agents to search the intended project and scope first, inspect candidate observations in full, and use `mem_update` by observation ID when the topic is the same. [plugin/opencode/engram.ts:99-100]()[plugin/opencode/engram.ts:107-114]()

When a topic is genuinely new, use `mem_save` with a deliberate, distinct `topic_key`; if the topic is already covered, write nothing. When updating, preserve still-valid facts and record superseded facts as history. Do not overwrite or create a duplicate save when identity is ambiguous or lookup fails. [plugin/opencode/engram.ts:107-114]()

A suggested key from `mem_suggest_topic_key` is a hint, not proof of identity. The protocol prohibits merging memories across projects or scopes. [plugin/opencode/engram.ts:107-114]()

Sources: [plugin/opencode/engram.ts:96-114]()[plugin/claude-code/skills/memory/SKILL.md:33-51]()

---

## Project Resolution Protocol

The protocol requires topic searches to be bounded to the intended project and scope, and it forbids merging across projects or scopes. [plugin/opencode/engram.ts:107-114]()

For Claude Code write and session MCP tools, the plugin binds `session_id` to Claude Code’s authoritative session identity before the tool runs. The agent must not invent, reuse, or override that value. The skill notes that read-only tools are unchanged and that generic or direct MCP clients retain their existing explicit-session contract. [plugin/claude-code/skills/memory/SKILL.md:95-100]()

Sources: [plugin/opencode/engram.ts:107-114]()[plugin/claude-code/skills/memory/SKILL.md:95-100]()

---

# Page: Progressive Disclosure Pattern

# Progressive Disclosure Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/context_history_test.go](cmd/engram/context_history_test.go)
- [internal/mcp/context_budget_test.go](internal/mcp/context_budget_test.go)
- [internal/mcp/context_history_test.go](internal/mcp/context_history_test.go)
- [internal/mcp/context_project_stats_test.go](internal/mcp/context_project_stats_test.go)
- [internal/mcp/context_stats_summary_test.go](internal/mcp/context_stats_summary_test.go)
- [internal/server/context_history_test.go](internal/server/context_history_test.go)
- [internal/store/context_budget_work_test.go](internal/store/context_budget_work_test.go)
- [internal/store/context_history.go](internal/store/context_history.go)
- [internal/store/context_history_test.go](internal/store/context_history_test.go)
- [internal/store/context_observations.go](internal/store/context_observations.go)
- [internal/store/context_projection_test.go](internal/store/context_projection_test.go)
- [internal/store/context_stats_test.go](internal/store/context_stats_test.go)
- [internal/store/stats_project_plan_test.go](internal/store/stats_project_plan_test.go)

</details>



## Purpose and Scope

This page describes how Engram’s context-rendering path limits the amount of memory presented to an agent, while offering compact output and optional older-history summaries. The covered implementation is the `mem_context` MCP handler and the store’s `FormatContextWithOptions` path; the provided source files do not document the implementation of the separate `mem_search`, `mem_timeline`, or `mem_get_observation` tools. [internal/mcp/context_budget_test.go:16-23]()

Sources: [internal/mcp/context_budget_test.go:16-23]()

---

## Overview

Engram’s context path provides progressively more information through three controls:

1. **Bounded context:** Render context under a byte budget, with the MCP handler applying a default budget and reserving space for its statistics suffix. [internal/mcp/context_budget_test.go:158-180]()
2. **Compact projection:** When `compact` is enabled, the store selects observation `type` and `title` rather than the full observation columns. This avoids reading observation bodies for that projection. [internal/store/context_observations.go:3-10](), [internal/store/context_projection_test.go:55-85]()
3. **Optional older-history overview:** When `older_history` is enabled, the store can append an aggregate overview of observations outside the recent set. The overview uses counts and a bounded number of title samples rather than loading old content bodies. [internal/store/context_history.go:58-60](), [internal/store/context_history.go:90-94](), [internal/store/context_history.go:131-145]()

These controls are independent options: compact projection changes the selected observation fields, the byte budget limits rendered output, and older history adds an opt-in summary. The supplied files do not establish a three-tool search sequence or specify a full-content retrieval tool’s behavior. [internal/store/context_observations.go:3-10](), [internal/store/context_history.go:58-60](), [internal/store/context_budget_work_test.go:101-117]()

Sources: [internal/mcp/context_budget_test.go:158-180](), [internal/store/context_observations.go:3-10](), [internal/store/context_projection_test.go:55-85](), [internal/store/context_history.go:58-60](), [internal/store/context_history.go:90-94](), [internal/store/context_history.go:131-145](), [internal/store/context_budget_work_test.go:101-117]()

---

## Three-Tier Architecture

The diagram maps the documented context controls from an agent’s request to the store functions and data they affect. It does not imply that `mem_context` implements the separate search, timeline, or full-observation tools. [internal/mcp/context_budget_test.go:90-106](), [internal/store/context_observations.go:12-34](), [internal/store/context_history.go:58-60]()

### Retrieval Flow: Natural Language to Code Entities

```mermaid
flowchart TD
    Agent["Agent requests project context"]
    Handler["handleContext"]
    Options["store.ContextOptions"]
    Format["Store.FormatContextWithOptions"]
    Recent["Recent observations"]
    Compact{"compact enabled?"}
    Projection["contextObservationColumns"]
    FullProjection["observationSelectColumns"]
    History{"older_history enabled?"}
    HistoryFn["Store.contextHistory"]
    Summary["renderContextHistory"]
    Budget["limitContextBytes"]
    Result["Context result plus Memory stats suffix"]

    Agent --> Handler
    Handler --> Options
    Options --> Format
    Format --> Recent
    Recent --> Compact
    Compact -->|"yes"| Projection
    Compact -->|"no"| FullProjection
    Projection --> History
    FullProjection --> History
    History -->|"yes"| HistoryFn
    HistoryFn --> Summary
    Summary --> Budget
    History -->|"no"| Budget
    Budget --> Result
```

Sources: [internal/mcp/context_budget_test.go:90-106](), [internal/mcp/context_budget_test.go:158-180](), [internal/store/context_observations.go:3-34](), [internal/store/context_history.go:58-60](), [internal/store/context_history.go:122-168]()

### Natural Language Requests and Store Entities

An agent’s request for concise project context maps to `handleContext`, `ContextOptions`, and the compact observation projection. The code-level names below are the symbols to follow when tracing that path. [internal/mcp/context_budget_test.go:90-106](), [internal/store/context_observations.go:3-34]()

```mermaid
flowchart LR
    Request["Natural language: give me concise project context"]
    Tool["mem_context request"]
    Handler["handleContext"]
    Options["ContextOptions.Compact"]
    Columns["contextObservationColumns"]
    Query["queryContextObservations"]
    Rows["observations: type and title"]
    Render["FormatContextWithOptions"]

    Request --> Tool
    Tool --> Handler
    Handler --> Options
    Options --> Columns
    Columns --> Query
    Query --> Rows
    Rows --> Render
```

Sources: [internal/mcp/context_budget_test.go:90-106](), [internal/store/context_observations.go:3-34]()

### Natural Language Requests and Older-History Entities

An explicit request to include older history maps to `older_history`, `ContextOptions.OlderHistory`, `contextHistory`, and `renderContextHistory`. The history path aggregates records outside the recent set and retrieves bounded title samples; it does not select old content bodies. [internal/mcp/context_history_test.go:60-70](), [internal/store/context_history.go:58-60](), [internal/store/context_history.go:90-94](), [internal/store/context_history.go:131-145]()

```mermaid
flowchart LR
    Request["Natural language: include a brief view of older memories"]
    Argument["mem_context.older_history"]
    Handler["handleContext"]
    Option["ContextOptions.OlderHistory"]
    History["Store.contextHistory"]
    Aggregate["historyAggregateSQL"]
    Samples["historySampleSQL: bounded id and title samples"]
    Renderer["renderContextHistory"]
    Output["Older History section"]

    Request --> Argument
    Argument --> Handler
    Handler --> Option
    Option --> History
    History --> Aggregate
    History --> Samples
    Aggregate --> Renderer
    Samples --> Renderer
    Renderer --> Output
```

Sources: [internal/mcp/context_history_test.go:60-70](), [internal/mcp/context_history_test.go:73-105](), [internal/store/context_history.go:90-94](), [internal/store/context_history.go:131-145](), [internal/store/context_history.go:171-194]()

---

## Layer 1: Bounded Context Output

The first control bounds the rendered context by bytes. The MCP tests define the default contract as a 16 KiB total result, including the statistics suffix, with 20 pinned rows and a truncation marker when the context exceeds the available space. The handler’s context portion is compared against `FormatContextWithOptions`, using a `MaxBytes` value reduced by the suffix length. [internal/mcp/context_budget_test.go:136-155](), [internal/mcp/context_budget_test.go:158-180]()

The test suite also exercises an oversized `max_bytes` argument that clamps to a 64 KiB ceiling, and verifies a pinned-row cap. These are tested handler behaviors; the provided excerpt does not show the argument-parsing implementation itself. [internal/mcp/context_budget_test.go:183-189]()

| Control | Documented behavior |
| --- | --- |
| Default budget | The full MCP result is at most 16 KiB, including the statistics suffix. [internal/mcp/context_budget_test.go:158-180]() |
| Pinned rows | The default context call passes `Pinned: 20` to the store formatter. [internal/mcp/context_budget_test.go:158-167]() |
| Oversized request | The test describes an extremely large `max_bytes` value as clamping to a 64 KiB ceiling. [internal/mcp/context_budget_test.go:183-189]() |
| Truncation | The bounded default output includes `[truncated]` when the fixture exceeds its budget. [internal/mcp/context_budget_test.go:158-180]() |
| UTF-8 | The bounded output is checked to remain valid UTF-8. [internal/mcp/context_budget_test.go:172-176]() |

Sources: [internal/mcp/context_budget_test.go:136-155](), [internal/mcp/context_budget_test.go:158-180](), [internal/mcp/context_budget_test.go:183-189]()

### MCP Tool: `mem_context`

The supplied handler tests invoke `handleContext` and verify its rendered result against a direct call to `Store.FormatContextWithOptions`. The tested arguments include `project`, `max_bytes`, `compact`, and `older_history`; `older_history` is explicitly tested as an optional boolean and as forwarded into `ContextOptions`. [internal/mcp/context_budget_test.go:90-106](), [internal/mcp/context_budget_test.go:148-155](), [internal/mcp/context_history_test.go:60-70](), [internal/mcp/context_history_test.go:73-105]()

| Argument or setting | Role evidenced by the provided files |
| --- | --- |
| `project` | Selects the project passed to the context handler and store formatter. [internal/mcp/context_budget_test.go:158-167]() |
| `max_bytes` | Requests a context byte limit; the tested handler reserves space for its statistics suffix. [internal/mcp/context_budget_test.go:136-155](), [internal/mcp/context_budget_test.go:158-180]() |
| `compact` | Selects the compact formatter projection when enabled. [internal/mcp/context_history_test.go:87-102](), [internal/store/context_observations.go:3-10]() |
| `older_history` | Optional boolean forwarded into `ContextOptions.OlderHistory`; absent and false values leave the tested output unchanged. [internal/mcp/context_history_test.go:60-70](), [internal/mcp/context_history_test.go:73-105]() |

Sources: [internal/mcp/context_budget_test.go:90-106](), [internal/mcp/context_budget_test.go:136-155](), [internal/mcp/context_history_test.go:60-70](), [internal/mcp/context_history_test.go:73-105](), [internal/store/context_observations.go:3-10]()

### Implementation: Budget and Truncation

The store’s option-based formatter is called as `FormatContextWithOptions`. The tests verify output against that method using the handler’s expected byte budget and pinned-row setting. The store tests verify that byte limiting matches `limitContextBytes`, including very small limits, multibyte text, and compact output. [internal/mcp/context_budget_test.go:148-155](), [internal/store/context_budget_work_test.go:92-123]()

The byte-budget tests also check that the formatter does not hide a later prompt-query error merely because the requested output budget is small. [internal/store/context_budget_work_test.go:125-138]()

Sources: [internal/mcp/context_budget_test.go:148-155](), [internal/store/context_budget_work_test.go:92-138]()

---

## Layer 2: Compact Projection

When `compact` is true, `contextObservationColumns` selects only `type` and `title`; otherwise it selects `observationSelectColumns`. `queryContextObservations` scans those two compact fields into an `Observation`, while the non-compact path uses `scanObservationRow`. [internal/store/context_observations.go:3-34]()

This is a projection choice for context rendering, not a change to the public pinned-observation API. The tests check that compact context does not read observation bodies, while `PinnedObservations` still returns full content. [internal/store/context_projection_test.go:55-103]()

Sources: [internal/store/context_observations.go:3-34](), [internal/store/context_projection_test.go:55-103]()

### Data Flow: Compact Context

```mermaid
flowchart TD
    Options["ContextOptions.Compact"]
    Select["contextObservationColumns"]
    Compact{"compact"}
    CompactColumns["type, title"]
    FullColumns["observationSelectColumns"]
    Query["queryContextObservations"]
    CompactScan["Scan type and title"]
    FullScan["scanObservationRow"]
    Observation["Observation rows for context rendering"]

    Options --> Select
    Select --> Compact
    Compact -->|"true"| CompactColumns
    Compact -->|"false"| FullColumns
    CompactColumns --> Query
    FullColumns --> Query
    Query --> CompactScan
    Query --> FullScan
    CompactScan --> Observation
    FullScan --> Observation
```

Sources: [internal/store/context_observations.go:3-34]()

---

## Layer 3: Optional Older-History Overview

`ContextOptions.OlderHistory` controls whether older-history output is included in the store formatter. The MCP tests verify that omitting `older_history` and setting it to `false` produce the same tested result, and that `true` is forwarded to the formatter. [internal/mcp/context_history_test.go:11-47](), [internal/mcp/context_history_test.go:73-105]()

The history implementation runs a read-only transaction. It selects recent, unpinned, non-deleted observations, aggregates older records by time period and type, and retrieves only bounded title samples for periods configured to have samples. The source explicitly notes that old content bodies are never selected. [internal/store/context_history.go:58-60](), [internal/store/context_history.go:67-94](), [internal/store/context_history.go:131-145]()

The rendered section is titled `Older History`; the tested output includes counts such as `2022: 5 observations`. [internal/store/context_history_test.go:156-176](), [internal/mcp/context_history_test.go:29-47]()

| History data | How it is produced |
| --- | --- |
| Recent membership | Recent, unpinned, non-deleted observations are selected in the read-only transaction. [internal/store/context_history.go:58-83]() |
| Aggregate counts | Older observations are grouped by period and type. [internal/store/context_history.go:90-117](), [internal/store/context_history.go:171-188]() |
| Samples | For periods with a sample allowance, the store fetches `id` and `title` with a limit. [internal/store/context_history.go:131-145](), [internal/store/context_history.go:190-192]() |
| Output | `renderContextHistory` renders the groups into an older-history section. [internal/store/context_history.go:196-196]() |

Sources: [internal/mcp/context_history_test.go:11-47](), [internal/mcp/context_history_test.go:73-105](), [internal/store/context_history.go:58-60](), [internal/store/context_history.go:67-94](), [internal/store/context_history.go:131-145](), [internal/store/context_history.go:171-196]()

---

## Token Optimization Strategy

The supplied implementation applies several controls to limit context payload and data read:

- `MaxBytes` caps the rendered context, and the MCP handler reserves part of the default budget for the statistics suffix. [internal/mcp/context_budget_test.go:136-155](), [internal/mcp/context_budget_test.go:158-180]()
- Compact mode selects only observation type and title instead of full observation columns. [internal/store/context_observations.go:3-10]()
- Older history is opt-in and summarizes older records using aggregates and bounded title samples. [internal/mcp/context_history_test.go:60-70](), [internal/store/context_history.go:90-94](), [internal/store/context_history.go:131-145]()
- The tests verify that the byte budget also bounds pinned-row hydration work: for a 4 KiB output budget, the fixture asserts no more than 410 pinned rows are hydrated across test sizes of 100, 1,000, and 5,000 pinned records. [internal/store/context_budget_work_test.go:41-70]()

Sources: [internal/mcp/context_budget_test.go:136-180](), [internal/store/context_observations.go:3-10](), [internal/mcp/context_history_test.go:60-70](), [internal/store/context_history.go:90-94](), [internal/store/context_history.go:131-145](), [internal/store/context_budget_work_test.go:41-70]()

### Disclosure Control Mapping

```mermaid
flowchart LR
    Store["Store observations"]
    Full["Full observation projection"]
    Compact["Compact type and title projection"]
    History["Optional older-history counts and title samples"]
    Budget["MaxBytes and limitContextBytes"]
    Handler["handleContext"]
    Agent["Agent receives bounded context"]

    Store --> Full
    Store --> Compact
    Store --> History
    Full --> Budget
    Compact --> Budget
    History --> Budget
    Budget --> Handler
    Handler --> Agent
```

Sources: [internal/store/context_observations.go:3-34](), [internal/store/context_history.go:58-60](), [internal/store/context_history.go:131-145](), [internal/mcp/context_budget_test.go:136-155](), [internal/store/context_budget_work_test.go:92-123]()

---

## Performance and Consistency

### Bounded Work

The byte-budget work test seeds up to 5,000 pinned observations and counts rows scanned by the pinned-observation query. With a 4 KiB budget, it asserts that no more than 410 rows are hydrated. The test also benchmarks `FormatContextWithOptions` with 100, 1,000, and 5,000 pinned rows. [internal/store/context_budget_work_test.go:12-32](), [internal/store/context_budget_work_test.go:34-89]()

Compact context has a separate projection test: with 40 observations containing large bodies, it checks that the compact path scans 40 rows and zero body bytes. [internal/store/context_projection_test.go:55-85]()

Sources: [internal/store/context_budget_work_test.go:12-89](), [internal/store/context_projection_test.go:55-85]()

### History Snapshot

`contextHistory` uses a read-only SQLite transaction for recent membership, aggregates, and title samples. The history tests coordinate concurrent writes between reads and assert that the output reflects a consistent snapshot rather than mixing pre-write and post-write data. [internal/store/context_history.go:58-60](), [internal/store/context_history.go:81-94](), [internal/store/context_history.go:131-168](), [internal/store/context_history_test.go:34-129]()

Sources: [internal/store/context_history.go:58-60](), [internal/store/context_history.go:81-94](), [internal/store/context_history.go:131-168](), [internal/store/context_history_test.go:34-129]()

### UTF-8 and Output Compatibility

The budget tests compare formatter output to `limitContextBytes`, including multibyte text and budgets around truncation boundaries, and check that output remains valid UTF-8. [internal/store/context_budget_work_test.go:92-123]()

The history tests verify that older-history output stays within its byte budget, that disabling the option preserves the existing output, and that context generation does not mutate the store. [internal/mcp/context_history_test.go:25-57](), [internal/store/context_history_test.go:156-176]()

Sources: [internal/store/context_budget_work_test.go:92-123](), [internal/mcp/context_history_test.go:25-57](), [internal/store/context_history_test.go:156-176]()

---

# Page: Topic Keys and Deduplication

# Topic Keys and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [docs/codebase/OBSERVATION-CONSOLIDATION.md](docs/codebase/OBSERVATION-CONSOLIDATION.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/consolidate.go](internal/store/consolidate.go)
- [internal/store/consolidate_ownership_test.go](internal/store/consolidate_ownership_test.go)
- [internal/store/consolidate_regression_test.go](internal/store/consolidate_regression_test.go)
- [internal/store/consolidate_test.go](internal/store/consolidate_test.go)
- [internal/store/local_soft_delete_test.go](internal/store/local_soft_delete_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)
- [internal/sync/local_soft_delete_test.go](internal/sync/local_soft_delete_test.go)
- [plugin/codex_windows_session_end_command_windows_test.go](plugin/codex_windows_session_end_command_windows_test.go)

</details>



## Purpose and scope

This page describes how Engram’s observation writes reuse an existing record through `topic_key`, collapse repeated content, track revisions and duplicate sightings, and combine observations through explicit consolidation. These are distinct operations: a topic-key write updates a matching observation, content deduplication records a repeated sighting, and consolidation merges multiple live observations into a survivor. [internal/store/store.go:67-100](), [internal/store/consolidate.go:14-17]()

Sources: [internal/store/store.go:67-100](), [internal/store/consolidate.go:14-17]()

---

## Overview: Two Deduplication Strategies

Engram exposes two distinct behaviors when saving observations: topic-key matching can update a prior observation, while content deduplication can identify a repeated save and increment its duplicate count. The store test suite exercises both a topic-key update and a later content-deduplication hit. [internal/store/local_soft_delete_test.go:86-127]()

| Mechanism | Trigger | Result |
|---|---|---|
| Topic-key upsert | A save uses an existing topic key | Reuses the observation ID and updates the observation; tests verify that `UpdatedAt` changes. [internal/store/local_soft_delete_test.go:86-115]() |
| Content deduplication | A save without a topic key matches an existing observation under the configured deduplication behavior | Reuses the observation ID and increments `DuplicateCount`. [internal/store/local_soft_delete_test.go:116-127]() |
| Consolidation | An explicit request selects at least two live observations | Produces one survivor and soft-deletes the selected sources in a transaction. [internal/store/consolidate.go:116-122]() |

**Sources:** [internal/store/local_soft_delete_test.go:86-127](), [internal/store/consolidate.go:116-122]()

---

## Topic-Based Upserts

### Purpose and behavior

`Store.AddObservation` accepts a `TopicKey` through `AddObservationParams`. The topic-upsert regression test shows a write with the same topic key returning the original observation ID, then checks the resulting observation’s update timestamp. A topic-key save can therefore revise an existing observation rather than create another row. [internal/store/local_soft_delete_test.go:86-115]()

The available end-to-end test also demonstrates the API-level behavior: two `POST /observations` requests use `topic_key: "architecture/auth-model"` with the same project, scope, and title but different content, and the test expects the same observation ID. [internal/server/server_e2e_test.go:157-202]()

**Diagram: From an evolving memory to the observation upsert**

Sources: [internal/server/server_e2e_test.go:157-202](), [internal/store/local_soft_delete_test.go:86-115]()

```mermaid
flowchart LR
    NaturalLanguage["Natural-language memory: auth architecture changed"]
    POSTobservations["POST /observations"]
    topic_key["topic_key: architecture/auth-model"]
    AddObservation["Store.AddObservation"]
    observationID["Existing observation ID"]
    UpdatedObservation["Updated observation content"]

    NaturalLanguage --> POSTobservations
    POSTobservations --> topic_key
    topic_key --> AddObservation
    AddObservation --> observationID
    observationID --> UpdatedObservation
```

### Topic-key boundaries and revisions

In the API end-to-end case, both writes specify project `engram`, scope `project`, and the same `topic_key`; the different content is associated with the same resulting ID. [internal/server/server_e2e_test.go:171-202]() The topic-key regression test verifies that an upsert preserves timestamp precision, and that an ordinary update increments `RevisionCount` when it changes the title. [internal/store/local_soft_delete_test.go:86-115]()

**Sources:** [internal/server/server_e2e_test.go:171-202](), [internal/store/local_soft_delete_test.go:86-115]()

### Topic-key suggestion

The MCP package exposes `SuggestTopicKey` through the `suggestTopicKey` package-level reference. That establishes a code-level suggestion entry point; the available source excerpt does not show its implementation or the detailed rules it uses to construct a key. [internal/mcp/mcp.go:75-76]()

| Code symbol | Role |
|---|---|
| `suggestTopicKey` | Package-level reference to `store.SuggestTopicKey`. [internal/mcp/mcp.go:75-76]() |

**Sources:** [internal/mcp/mcp.go:75-76]()

---

## Content-Based Deduplication

### Purpose and behavior

The store test configures a one-hour deduplication window in its test helper. Another test writes an observation with a topic key, writes the same content again without a topic key, and checks that the latter write returns the existing ID and increments `DuplicateCount`. [internal/store/store_test.go:31-36](), [internal/store/local_soft_delete_test.go:91-127]()

These tests establish the observed duplicate-count behavior; they do not, in the excerpts provided, establish every field used by the store’s deduplication match or the production default window. [internal/store/local_soft_delete_test.go:91-127]()

### Deduplication flow

**Diagram: From repeated content to duplicate tracking**

Sources: [internal/store/local_soft_delete_test.go:91-127](), [internal/store/store_test.go:31-36]()

```mermaid
flowchart LR
    NaturalLanguage["Repeated memory content"]
    AddObservation["Store.AddObservation"]
    TopicKeyAbsent["TopicKey omitted"]
    DedupeBehavior["Configured content deduplication"]
    ExistingID["Existing observation ID"]
    DuplicateCount["DuplicateCount incremented"]

    NaturalLanguage --> AddObservation
    AddObservation --> TopicKeyAbsent
    TopicKeyAbsent --> DedupeBehavior
    DedupeBehavior --> ExistingID
    ExistingID --> DuplicateCount
```

**Sources:** [internal/store/local_soft_delete_test.go:91-127](), [internal/store/store_test.go:31-36]()

---

## Revision and Duplicate Tracking

### Metadata semantics

The tests distinguish revision tracking from duplicate tracking: a normal update changes `RevisionCount`, while a repeated content save increments `DuplicateCount`. They also verify that `UpdatedAt` retains fractional timestamp precision for both update and deduplication writes. [internal/store/local_soft_delete_test.go:86-127]()

| Field | Behavior demonstrated by tests |
|---|---|
| `RevisionCount` | Increments when an observation is explicitly updated. [internal/store/local_soft_delete_test.go:101-115]() |
| `DuplicateCount` | Increments when a repeated content save is deduplicated. [internal/store/local_soft_delete_test.go:116-127]() |
| `UpdatedAt` | Retains fractional-second precision across update, topic-key upsert, and deduplication writes. [internal/store/local_soft_delete_test.go:95-127]() |

**Sources:** [internal/store/local_soft_delete_test.go:86-127]()

### Update versus duplicate sighting

A topic-key write and an explicit observation update represent changes to the saved observation, whereas the content-deduplication test treats a repeated save as a duplicate sighting. This distinction is reflected in the separate `RevisionCount` and `DuplicateCount` assertions. [internal/store/local_soft_delete_test.go:101-127]()

**Sources:** [internal/store/local_soft_delete_test.go:101-127]()

---

## Complete AddObservation Decision Flow

The following summarizes the two behaviors demonstrated by the supplied tests. It intentionally does not specify the full internal match predicate or claim a particular normalization algorithm, which are not shown in the supplied implementation excerpt. [internal/server/server_e2e_test.go:171-202](), [internal/store/local_soft_delete_test.go:91-127]()

**Diagram: Save-path behavior supported by the tests**

Sources: [internal/server/server_e2e_test.go:171-202](), [internal/store/local_soft_delete_test.go:91-127]()

```mermaid
flowchart TD
    SaveRequest["Observation save request"]
    AddObservation["Store.AddObservation"]
    HasTopicKey{"TopicKey supplied?"}
    TopicUpsert["Topic-key upsert path"]
    ContentDedup["Content-deduplication path"]
    ReuseID["Existing observation ID reused"]
    Revision["Observation revised"]
    Duplicate["DuplicateCount incremented"]
    NewObservation["Observation created"]

    SaveRequest --> AddObservation
    AddObservation --> HasTopicKey
    HasTopicKey -->|"Yes"| TopicUpsert
    TopicUpsert -->|"Matching topic"| ReuseID
    ReuseID --> Revision
    HasTopicKey -->|"No"| ContentDedup
    ContentDedup -->|"Duplicate found"| ReuseID
    ContentDedup -->|"No duplicate"| NewObservation
    ReuseID --> Duplicate
```

---

## Consolidation

### Purpose and preview-confirm protocol

`Store.ConsolidateObservations` merges at least two live observations into one survivor. It uses a plan-then-mutate flow: a preview resolves a plan without writing, and confirmation re-resolves the plan inside the mutation transaction. A fingerprint mismatch refuses the write and returns a fresh plan. [internal/store/consolidate.go:14-17](), [internal/store/consolidate.go:83-121](), [internal/store/consolidate.go:142-179]()

The operation rejects fewer than two sources, duplicate source IDs, missing or already-deleted sources, cross-project selections, provenance cycles, and stale fingerprints. [internal/store/consolidate.go:19-45]()

**Diagram: From related memories to a confirmed consolidation**

Sources: [internal/store/consolidate.go:83-121](), [internal/store/consolidate.go:142-179]()

```mermaid
flowchart LR
    NaturalLanguage["Several memories describe one topic"]
    SourceIDs["Source observation IDs"]
    ConsolidateObservations["Store.ConsolidateObservations"]
    Preview["Confirm=false: build plan"]
    Fingerprint["Plan fingerprint"]
    Confirm["Confirm=true with fingerprint"]
    Recheck["Re-resolve plan in transaction"]
    Survivor["Persisted survivor"]
    SoftDelete["Source observations soft-deleted"]

    NaturalLanguage --> SourceIDs
    SourceIDs --> ConsolidateObservations
    ConsolidateObservations --> Preview
    Preview --> Fingerprint
    Fingerprint --> Confirm
    Confirm --> Recheck
    Recheck --> Survivor
    Recheck --> SoftDelete
```

### Survivor fields and provenance

A consolidation plan includes selected IDs, source observations, a resolved survivor, project, and fingerprint. The survivor supports overrides for title, content, type, and topic key. Without overrides, the documented store contract says the survivor’s defaults are synthesized newest-first; the survivor inherits the newest source’s session, type, and scope, while `topic_key` is explicit-only. [internal/store/consolidate.go:62-92](), [docs/codebase/OBSERVATION-CONSOLIDATION.md:30-35]()

The survivor content carries a `consolidated_from` provenance footer. During execution, the store inserts the survivor, records its sync ID on the sources, soft-deletes the sources, and applies associated sync lifecycle changes in one transaction. [internal/store/consolidate.go:48-51](), [docs/codebase/OBSERVATION-CONSOLIDATION.md:37-43]()

| Consolidation property | Behavior |
|---|---|
| Minimum source count | At least two source observations. [internal/store/consolidate.go:19-26]() |
| Project scope | Sources must resolve to one canonical project. [internal/store/consolidate.go:32-35]() |
| Preview | `Confirm=false` returns a plan without writing. [internal/store/consolidate.go:142-155]() |
| Confirmation | `Confirm=true` requires the preview fingerprint; changed state requires replanning. [internal/store/consolidate.go:158-179]() |
| Atomicity | Survivor creation, source soft-deletes, and related lifecycle changes occur transactionally. [internal/store/consolidate.go:116-121]() |
| Topic key | Supplied explicitly as an override; not synthesized by default. [docs/codebase/OBSERVATION-CONSOLIDATION.md:30-35]() |

**Sources:** [internal/store/consolidate.go:19-51](), [internal/store/consolidate.go:62-92](), [internal/store/consolidate.go:116-179](), [docs/codebase/OBSERVATION-CONSOLIDATION.md:30-43]()

---

## MCP and HTTP Integration

### HTTP observation writes

The HTTP end-to-end test creates a session and posts observations to `/observations` with `topic_key`, project, and scope fields. It verifies that a second write with the same topic key returns the same observation ID. [internal/server/server_e2e_test.go:157-202]()

**Sources:** [internal/server/server_e2e_test.go:157-202]()

### MCP topic-key suggestion

The MCP package binds `suggestTopicKey` to `store.SuggestTopicKey`. The supplied excerpt identifies this binding but does not show the tool registration or detailed suggestion behavior. [internal/mcp/mcp.go:75-76]()

**Sources:** [internal/mcp/mcp.go:75-76]()

---

# Page: Project Detection, Identity and Aliases

# Project Detection, Identity and Aliases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/doctor_project_alias_test.go](cmd/engram/doctor_project_alias_test.go)
- [cmd/engram/project_alias.go](cmd/engram/project_alias.go)
- [cmd/engram/project_alias_test.go](cmd/engram/project_alias_test.go)
- [cmd/engram/project_canonicalization_test.go](cmd/engram/project_canonicalization_test.go)
- [cmd/engram/project_space_merge_test.go](cmd/engram/project_space_merge_test.go)
- [docs/PROJECT-ALIASES.md](docs/PROJECT-ALIASES.md)
- [docs/codebase/memory-core.md](docs/codebase/memory-core.md)
- [internal/diagnostic/project_alias_test.go](internal/diagnostic/project_alias_test.go)
- [internal/identityfile/publish_linux.go](internal/identityfile/publish_linux.go)
- [internal/identityfile/publish_linux_test.go](internal/identityfile/publish_linux_test.go)
- [internal/identityfile/publish_other.go](internal/identityfile/publish_other.go)
- [internal/identityfile/publish_test.go](internal/identityfile/publish_test.go)
- [internal/mcp/mcp_save_relevance_test.go](internal/mcp/mcp_save_relevance_test.go)
- [internal/project/detect.go](internal/project/detect.go)
- [internal/project/detect_test.go](internal/project/detect_test.go)
- [internal/project/git_inspection.go](internal/project/git_inspection.go)
- [internal/project/git_inspection_test.go](internal/project/git_inspection_test.go)
- [internal/project/identity.go](internal/project/identity.go)
- [internal/project/identity_test.go](internal/project/identity_test.go)
- [internal/project/routing_candidate.go](internal/project/routing_candidate.go)
- [internal/project/routing_candidate_test.go](internal/project/routing_candidate_test.go)
- [internal/store/candidate_relevance.go](internal/store/candidate_relevance.go)
- [internal/store/candidate_relevance_equivalence_test.go](internal/store/candidate_relevance_equivalence_test.go)
- [internal/store/candidate_relevance_test.go](internal/store/candidate_relevance_test.go)
- [internal/store/project_alias.go](internal/store/project_alias.go)
- [internal/store/project_alias_test.go](internal/store/project_alias_test.go)
- [internal/store/project_canonicalization_test.go](internal/store/project_canonicalization_test.go)

</details>



## Purpose and scope

Engram resolves a project name so that sessions and their memories have a consistent project identity. This page describes the detection inputs and precedence, Git repository identity bindings, `.engram/config.json`, project aliases, name canonicalization, and the behavior when detection cannot safely choose a project. Aliases are covered as a separate, local preview mechanism: they affect future derivation, not historical records or ordinary project detection. [internal/project/detect.go:24-57]() [internal/project/detect.go:135-145]() [internal/project/identity.go:23-47]() [docs/PROJECT-ALIASES.md:1-11]()

## Detection inputs and precedence

Detection is implemented in `internal/project`. `DetectProjectFull` is documented as a six-case algorithm, with config evaluated before Git and directory-name fallbacks. Entry points can also apply an override before working-directory detection: `ProcessOverride` prefers an explicit process argument over `ENGRAM_PROJECT`; a request-scoped project is resolved by the caller first and takes precedence over that process-level rule. [internal/project/detect.go:1-5]() [internal/project/detect.go:60-85]() [internal/project/detect.go:135-145]()

| Order | Candidate or source | Resolution behavior |
|---:|---|---|
| Before cwd detection | Request-scoped project | The caller resolves it before `ProcessOverride`; it wins over a process-level override. [internal/project/detect.go:73-76]() |
| Before cwd detection | Explicit process argument | `ProcessOverride` returns a nonempty trimmed argument first. [internal/project/detect.go:64-80]() |
| Before cwd detection | `ENGRAM_PROJECT` | Used when the explicit process argument is empty; the returned value is trimmed but not normalized. [internal/project/detect.go:60-62]() [internal/project/detect.go:73-84]() |
| Case 0 | `.engram/config.json` | The documented algorithm checks the nearest config inside the enclosing repo/root. An invalid config is represented by `ErrInvalidConfig`. [internal/project/detect.go:28-30]() [internal/project/detect.go:135-145]() |
| Case 1 | Git repository with `origin` | Establish an absent private binding from the remote name; otherwise reuse the binding. [internal/project/detect.go:135-145]() |
| Case 2 | Git repository without `origin` | Establish an absent private binding from the Git root basename; otherwise reuse the binding. [internal/project/detect.go:135-145]() |
| Case 3 | Exactly one child Git repository | Resolve the child’s canonical identity and promote it as the project; the result can include a warning. [internal/project/detect.go:38-40]() [internal/project/detect.go:114-125]() [internal/project/detect.go:135-145]() |
| Case 4 | Multiple child Git repositories | Return `ErrAmbiguousProject`; `AvailableProjects` is populated for this error. [internal/project/detect.go:24-26]() [internal/project/detect.go:127-129]() [internal/project/detect.go:135-145]() |
| Case 5 | No higher-priority match | Fall back to the directory basename. [internal/project/detect.go:40-42]() [internal/project/detect.go:135-145]() |

The `DetectionResult` carries the resolved `Project`, resolution `Source`, associated `Path`, optional `Warning`, optional `Error`, and `AvailableProjects` for ambiguity. `Org` is an optional grouping label populated for config-sourced results. [internal/project/detect.go:114-133]()

### Detection flow: request intent to project identity

This diagram connects the names used by callers and operators to the implementation entities that process them. The precedence distinction matters: request-scoped selection is handled by the caller before the process override, while cwd detection follows the documented cases. [internal/project/detect.go:64-85]() [internal/project/detect.go:114-145]() [docs/codebase/memory-core.md:15-23]()

**Diagram: Project selection from caller input to `DetectionResult`**

```mermaid
flowchart TD
    Request["Request-scoped project"]
    Explicit["Explicit process argument"]
    Env["ENGRAM_PROJECT"]
    Override["ProcessOverride"]
    Detect["DetectProjectFull"]
    Config[".engram/config.json"]
    Remote["origin remote"]
    Root["Git root"]
    Child["Single child Git repository"]
    Ambiguous["ErrAmbiguousProject"]
    Basename["filepath.Base(dir)"]
    Result["DetectionResult"]
    Session["sessions project"]

    Request -->|"caller resolves first"| Result
    Explicit -->|"first process-level choice"| Override
    Env -->|"fallback process-level choice"| Override
    Override -->|"no override"| Detect
    Detect -->|"case 0"| Config
    Config -->|"config source"| Result
    Detect -->|"case 1"| Remote
    Remote -->|"git_remote"| Result
    Detect -->|"case 2"| Root
    Root -->|"git_root"| Result
    Detect -->|"case 3"| Child
    Child -->|"git_child"| Result
    Detect -->|"case 4"| Ambiguous
    Ambiguous -->|"error and candidates"| Result
    Detect -->|"case 5"| Basename
    Basename -->|"dir_basename"| Result
    Result -->|"project identity used by memory flow"| Session
```

Sources: [internal/project/detect.go:64-85]() [internal/project/detect.go:114-145]() [docs/codebase/memory-core.md:15-23]()

## Git inspection and repository identity

Git-derived names are not always recalculated from mutable repository metadata on every detection. The documented `git_remote` and `git_root` cases initialize an absent private binding from the remote name or root basename, then reuse that binding. `ErrRepositoryBinding` indicates that automatic detection cannot safely use the private binding; callers are expected to surface the error rather than derive a potentially different name. [internal/project/detect.go:135-145]() [internal/project/identity.go:23-30]()

The binding is a versioned record containing an ID and project label. It is stored under the Git common directory as `engram-project-identity.json`. Creation uses a generated private identifier and a temporary file published through `identityfile.Publish`; if a concurrent publisher wins, the implementation reads the existing binding. [internal/project/identity.go:18-21]() [internal/project/identity.go:43-50]() [internal/project/identity.go:53-99]()

When reading a binding, the implementation validates its JSON and fields. A valid binding must use the supported version, have a 32-character hexadecimal ID, and have a project label accepted by `normalizeProjectName`; a returned label is normalized to Unicode NFC without rewriting the Git metadata or historical memories. [internal/project/identity.go:101-129]()

`DetectionOptions` can supply local history when establishing a Git binding. `InspectOnly` prevents binding initialization; an unbound candidate is explicitly not authority. The corresponding source constant is `SourceUnboundGit`. [internal/project/detect.go:135-145]() [internal/project/identity.go:23-31]()

Git metadata inspection is scoped to one detection rather than cached across requests. `inspectGitCheckoutRoot` attempts a bounded `git rev-parse` metadata query at checkout roots, and falls back when the marker, command, or parsed output is unsuitable. [internal/project/git_inspection.go:13-23]() [internal/project/git_inspection.go:27-50]()

### Natural language names and Git identity entities

The names `origin remote`, `Git root`, and `repository binding` correspond to separate implementation concepts. In particular, a Git source describes current remote presence while the project name may come from the stored binding. [internal/project/detect.go:114-123]() [internal/project/detect.go:135-145]() [internal/project/identity.go:18-30]()

**Diagram: Git metadata, private binding, and project result**

```mermaid
flowchart LR
    CWD["Working directory"]
    Inspect["inspectGitCheckoutRoot"]
    Git["git rev-parse"]
    Common["git common directory"]
    Remote["origin remote name"]
    Root["worktree root basename"]
    Binding["engram-project-identity.json"]
    Load["loadOrCreateRepositoryBinding"]
    Read["readRepositoryBinding"]
    Validate["validRepositoryBinding"]
    NFC["norm.NFC.String"]
    Unbound["SourceUnboundGit"]
    Result["DetectionResult.Project"]

    CWD --> Inspect
    Inspect --> Git
    Git -->|"common directory"| Common
    Common --> Binding
    Remote -->|"first binding candidate"| Load
    Root -->|"first binding candidate"| Load
    Binding --> Read
    Read --> Validate
    Validate --> NFC
    NFC --> Result
    Common --> Load
    Load -->|"binding established or reused"| Result
    Inspect -->|"InspectOnly: no binding authority"| Unbound
```

Sources: [internal/project/git_inspection.go:13-50]() [internal/project/identity.go:18-30]() [internal/project/identity.go:43-47]() [internal/project/identity.go:53-99]() [internal/project/identity.go:101-129]() [internal/project/detect.go:114-145]()

## `.engram/config.json`

The detection algorithm gives the nearest `.engram/config.json` inside the enclosing repository or root the first cwd-detection case, ahead of Git-derived naming. The documented config fields include `project_name` and optional `org`; a config-sourced result has `SourceConfig`, and its `Org` field is empty when unset. [internal/project/detect.go:49-50]() [internal/project/detect.go:127-132]() [internal/project/detect.go:135-145]()

A present but unusable config is not silently ignored: `ErrInvalidConfig` identifies that condition. Inspection tests verify that creating a config changes an inspect-only result to `SourceConfig`, and that malformed JSON returns `ErrInvalidConfig` instead of bypassing the config. [internal/project/detect.go:28-30]() [internal/project/git_inspection_test.go:55-78]()

Sources: [internal/project/detect.go:28-30]() [internal/project/detect.go:49-50]() [internal/project/detect.go:127-145]() [internal/project/git_inspection_test.go:55-78]()

## Canonicalization and historical project transitions

`ProcessOverride` trims whitespace but deliberately does not normalize the returned name; its comment directs callers to normalize with `store.NormalizeProject` so the operator can still see a normalization warning. Repository-binding initialization uses `normalizeProjectName` and refuses to establish a binding if the candidate is invalid or differs from its normalized form. [internal/project/detect.go:73-76]() [internal/project/identity.go:53-63]()

Binding reads apply NFC to the returned project label without rewriting the stored binding or historical memories. Separately, `ProjectTransitionError` communicates that Git would select a candidate while the directory has history under other project names; the error advises explicit selection or `engram init <project>` for future scope and says existing memories are not moved. [internal/project/identity.go:33-41]() [internal/project/identity.go:101-116]()

For explicit historical consolidation, the store tests demonstrate that `MergeExplicitProjectVariants` can migrate a specifically named source variant to a canonical name, including records and sync-related state. This is an explicit merge operation, not an effect of detection or alias configuration. [internal/store/project_canonicalization_test.go:65-94]() [internal/store/project_canonicalization_test.go:96-175]()

Sources: [internal/project/detect.go:73-76]() [internal/project/identity.go:33-41]() [internal/project/identity.go:53-63]() [internal/project/identity.go:101-116]() [internal/store/project_canonicalization_test.go:65-94]() [internal/store/project_canonicalization_test.go:96-175]()

## Project aliases

Project aliases map a candidate key or working directory to a project for **future derivation only**. They do not enroll projects, grant permissions, rename existing records, rewrite history, claim historical work, or backfill delivery. `resolve` is a read-only preview; aliases are local and are not exported or administered through HTTP/MCP. [docs/PROJECT-ALIASES.md:1-3]() [docs/PROJECT-ALIASES.md:33-33]()

The documented CLI operations are `engram projects alias set`, `list`, `remove`, and `resolve`. `set` and `remove` require exactly one selector: `--key` or `--cwd`. Names use strict project-name validation and canonicalization; cwd selectors are absolute, cleaned paths and do not infer symlinks or repository ownership. Relative cwd selectors are relative to the process working directory. [docs/PROJECT-ALIASES.md:13-33]()

Alias resolution has its own candidate rules and should not be confused with `DetectProjectFull`. Without an explicit `--designation`, the preview observes only the actual current Git repository root; it does not use the origin label, `.engram/config.json` project name, directory basename, historical ownership, or a fabricated designation. A cwd outside a Git repository has no Git candidate, and child repositories are neither promoted nor treated as ambiguous in this preview. [docs/PROJECT-ALIASES.md:35-47]()

The store’s `ResolveProjectAlias` behavior, as exercised by tests, returns a project for one matching alias or for agreeing key and cwd aliases. If both aliases exist and disagree, it reports `Conflict` and leaves `Project` empty. With no matching alias, the supplied key is returned as the preview project. [internal/store/project_alias_test.go:49-60]() [internal/store/project_alias_test.go:90-95]() [internal/store/project_alias_test.go:157-163]()

The CLI preview also considers local enrollment, but does not change it. A matching enrolled alias has disposition `enrolled` and the mapped project; otherwise the preview uses disposition `inbox`, retaining the candidate key or using `unsorted` when there is no candidate. Conflicting aliases do not select either project, even if one or both are enrolled. [docs/PROJECT-ALIASES.md:49-57]()

### Alias preview: designation and directory to store resolution

This diagram bridges the alias-command vocabulary to the store functions and result fields used to represent the preview. The alias preview does not reuse general detection’s config, remote-name, basename, child-promotion, or ambiguity behavior. [docs/PROJECT-ALIASES.md:35-57]() [internal/store/project_alias_test.go:37-60]()

**Diagram: `engram projects alias resolve` and alias resolution entities**

```mermaid
flowchart TD
    Command["engram projects alias resolve"]
    Designation["--designation"]
    CWD["--cwd"]
    Candidate["candidate key and source"]
    GitRoot["actual current Git root"]
    NoGit["unknown candidate"]
    KeyAlias["ProjectAliasKindKey"]
    CwdAlias["ProjectAliasKindCWD"]
    Resolve["Store.ResolveProjectAlias"]
    Conflict["ProjectAliasResolution.Conflict"]
    Project["ProjectAliasResolution.Project"]
    Preview["project and disposition preview"]
    Enrolled["local enrollment check"]

    Command --> Designation
    Command --> CWD
    Designation -->|"explicit name skips Git-root observation"| Candidate
    CWD --> GitRoot
    GitRoot -->|"root-only observation"| Candidate
    CWD --> NoGit
    NoGit -->|"no child promotion or basename key"| Candidate
    Candidate --> KeyAlias
    CWD --> CwdAlias
    KeyAlias --> Resolve
    CwdAlias --> Resolve
    Resolve -->|"agree or one match"| Project
    Resolve -->|"disagree"| Conflict
    Conflict -->|"no owner selected"| Preview
    Project --> Enrolled
    Enrolled --> Preview
```

Sources: [docs/PROJECT-ALIASES.md:35-57]() [internal/store/project_alias_test.go:37-60]() [internal/store/project_alias_test.go:90-95]()

### Alias persistence and safety boundaries

Aliases persist locally across CLI invocations. Store tests verify that setting key and cwd aliases does not change protected session, observation, or prompt state; aliases remain available after reopening the store. They also verify that invalid inputs are rejected without changing the alias set. [docs/PROJECT-ALIASES.md:22-33]() [internal/store/project_alias_test.go:14-45]() [internal/store/project_alias_test.go:63-89]() [internal/store/project_alias_test.go:97-119]()

Doctor can include relevant aliases in directory/manual-name mismatch evidence. Its repair planner rereads aliases and vetoes contradictory historical moves with `project_alias_contradicts_reclassification`; aliases do not themselves create repair actions. [docs/PROJECT-ALIASES.md:5-11]()

Sources: [docs/PROJECT-ALIASES.md:5-11]() [docs/PROJECT-ALIASES.md:22-33]() [internal/store/project_alias_test.go:14-45]() [internal/store/project_alias_test.go:63-89]() [internal/store/project_alias_test.go:97-119]()

## Ambiguous project errors and safe resolution

`ErrAmbiguousProject` means the working directory is a parent of multiple Git repositories and automatic selection is unsafe. `DetectionResult.AvailableProjects` is populated only for this error, allowing a caller to present candidates instead of silently choosing one. [internal/project/detect.go:24-26]() [internal/project/detect.go:127-129]() [internal/project/detect.go:135-145]()

The source constants distinguish ordinary explicit overrides, session-derived project identity, and a user selection made after an ambiguous result: `SourceExplicitOverride`, `SourceSessionProject`, and `SourceUserSelectedAfterAmbiguousProject`. They also distinguish `SourceConfig`, `SourceProcessOverride`, `SourceRequestBody`, and `SourceAllProjects`, so callers can preserve how a project was selected rather than treating every name as a cwd-derived result. [internal/project/detect.go:35-57]()

An unbound Git candidate is not authority when detection is inspection-only. Likewise, a repository binding that cannot be read or validated is an error rather than permission to derive a fresh name from mutable Git metadata. These safeguards avoid silently assigning new work to an uncertain identity. [internal/project/detect.go:144-145]() [internal/project/identity.go:23-30]() [internal/project/identity.go:101-116]()

Sources: [internal/project/detect.go:24-57]() [internal/project/detect.go:127-145]() [internal/project/identity.go:23-30]() [internal/project/identity.go:101-116]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

</details>



Engram exposes five distinct interfaces to the same underlying memory system: a **Command Line Interface** for scripting and manual operations, an **MCP Server** for AI agent integration, an **HTTP API** for plugins and programmatic access, a **Terminal User Interface** for interactive browsing, and an **Obsidian Integration** for knowledge graph visualization. All interfaces read and write to the same SQLite database via the shared `store.Store` engine [cmd/engram/main.go:44]().

This page provides an overview of each interface and their relationships. For detailed documentation of specific commands, tools, endpoints, or screens, see the child pages.

---

## Architecture Overview

All interfaces (except the Obsidian plugin itself) are exposed by the same Go binary. The command dispatcher in `cmd/engram/main.go` routes to the appropriate handler based on the first argument [cmd/engram/main.go:1-12]().

### Interface Routing and Core Binding Architecture

```mermaid
graph TB
    CLI["cmd/engram/main.go"] -->|"dispatches"| HandlerCLI["CLI Handlers"]
    CLI -->|"serve"| ServerHTTP["server.Server<br/>internal/server/server.go"]
    CLI -->|"mcp"| ServerMCP["mcp.Server<br/>internal/mcp/"]
    CLI -->|"tui"| ModelTUI["tui.Model<br/>internal/tui/model.go"]
    CLI -->|"obsidian"| ExporterObsidian["obsidian.Exporter<br/>internal/obsidian/"]

    ServerHTTP --> EngineStore["store.Store<br/>internal/store/"]
    ServerMCP --> EngineStore
    ModelTUI --> EngineStore
    ExporterObsidian --> EngineStore
    EngineStore --> SQLiteDB[("engram.db<br/>SQLite + FTS5")]
```

Sources: [cmd/engram/main.go:1-150](), [internal/server/server.go:1-50]()

| Interface | Entrypoint | Runtime Model | Primary Use Case |
|-----------|-----------|---------------|------------------|
| **CLI** | `engram <cmd>` | Single execution | Scripting, manual operations, one-off queries |
| **HTTP** | `engram serve` | Long-lived (Port 7437) | Plugin integration, session tracking, webhooks |
| **MCP** | `engram mcp` | Long-lived stdio | AI agent communication (Claude Code, Cursor, etc.) |
| **TUI** | `engram tui` | Interactive session | Human browsing, exploration, debugging |
| **Obsidian** | `engram obsidian` | Watcher or Export | Knowledge graph visualization and second brain |

---

## Command Line Interface (CLI)

The CLI provides direct access to memory operations via terminal commands. `cmd/engram/main.go` dispatches to commands like `search`, `save`, `timeline`, `context`, `stats`, `export`, and `import` [cmd/engram/main.go:5-10](). It also manages the `setup` command for installing agent-specific plugins [cmd/engram/main.go:43]() and the `cloud` subcommand tree for mutation-based sync.

For details, see [Command Line Interface (CLI)](#3.1).

Sources: [cmd/engram/main.go:3-118]()

---

## MCP Server (Agent Interface)

The MCP server exposes memory tools to AI coding agents via stdio transport [cmd/engram/main.go:6](). It implements the Model Context Protocol, allowing agents to perform semantic searches, save observations, and manage session context. The server can be configured with specific tool profiles to restrict available capabilities [cmd/engram/main.go:75-78]().

For details, see [MCP Server (Agent Interface)](#3.2).

Sources: [cmd/engram/main.go:69-78]()

---

## HTTP API Reference

The HTTP server provides a RESTful interface for the local runtime [cmd/engram/main.go:5](). It includes endpoints for session management, observation CRUD, and system stats. It supports optional Bearer-token authentication and serves as the backend for the Cloud dashboard when running in cloud mode.

### HTTP API Routing to Store Implementation

```mermaid
graph LR
    subgraph "HTTP Routing"
        RouteSessions["POST /sessions<br/>internal/server/server.go"]
        RouteObs["POST /observations<br/>internal/server/server.go"]
        RouteSearch["GET /search<br/>internal/server/server.go"]
    end

    subgraph "Store Layer"
        MethodCreateSession["CreateSession()<br/>internal/store/store.go"]
        MethodAddObservation["AddObservation()<br/>internal/store/store.go"]
        MethodSearch["Search()<br/>internal/store/store.go"]
    end

    RouteSessions --> MethodCreateSession
    RouteObs --> MethodAddObservation
    RouteSearch --> MethodSearch
```

Sources: [cmd/engram/main.go:39-45](), [internal/server/server.go:1-100]()

For details, see [HTTP API Reference](#3.3).

Sources: [cmd/engram/main.go:39-45](), [cmd/engram/main.go:65-67]()

---

## Terminal User Interface (TUI)

The TUI is a keyboard-driven interface built with the `bubbletea` framework [internal/tui/model.go:1](). It features a central view router for navigating between the Dashboard, Search Results, Observation Details, and Session Browsing.

- **Navigation**: Uses Vim-style `j/k` keys for navigation. Global quit is mapped to `ctrl+c`.
- **Dashboard**: Displays high-level stats including total sessions, observations, and project lists.
- **Styles**: Uses a color palette defined in `internal/tui/styles.go` [internal/tui/styles.go:5-21]().
- **Screens**: Includes specialized screens for cloud configuration, status, and enrollment.

For details, see [Terminal User Interface (TUI)](#3.4).

Sources: [cmd/engram/main.go:47](), [internal/tui/model.go:1-50]()

---

## Obsidian Integration

The Obsidian integration allows users to visualize their Engram memories as a knowledge graph. It supports two modes:
1. **Export**: One-time generation of Markdown files from the SQLite store via `newObsidianExporter` [cmd/engram/main.go:40]().
2. **Watcher**: Real-time sync that updates an Obsidian vault as new memories are saved via the obsidian internal package [cmd/engram/main.go:40]().

The integration leverages an exporter to transform relational data into linked Markdown files suitable for Obsidian's graph view.

For details, see [Obsidian Integration](#3.5).

Sources: [cmd/engram/main.go:40]()

---

# Page: Command Line Interface (CLI)

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/compatibility_fixture_test.go](cmd/engram/compatibility_fixture_test.go)
- [cmd/engram/compatibility_test.go](cmd/engram/compatibility_test.go)
- [cmd/engram/daemon_listener.go](cmd/engram/daemon_listener.go)
- [cmd/engram/daemon_listener_test.go](cmd/engram/daemon_listener_test.go)
- [cmd/engram/daemon_verbs.go](cmd/engram/daemon_verbs.go)
- [cmd/engram/daemon_verbs_test.go](cmd/engram/daemon_verbs_test.go)
- [cmd/engram/fixture_cleanup_windows_test.go](cmd/engram/fixture_cleanup_windows_test.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [cmd/engram/manual_fallback_test.go](cmd/engram/manual_fallback_test.go)
- [cmd/engram/pi_env_main_test.go](cmd/engram/pi_env_main_test.go)
- [cmd/engram/run.go](cmd/engram/run.go)
- [cmd/engram/run_test.go](cmd/engram/run_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [internal/daemon/listener_owner_other.go](internal/daemon/listener_owner_other.go)
- [internal/daemon/listener_owner_windows.go](internal/daemon/listener_owner_windows.go)
- [internal/daemon/listener_owner_windows_test.go](internal/daemon/listener_owner_windows_test.go)
- [internal/daemon/probe.go](internal/daemon/probe.go)
- [internal/daemon/probe_test.go](internal/daemon/probe_test.go)
- [internal/mcp/manual_fallback_test.go](internal/mcp/manual_fallback_test.go)
- [internal/store/manual_fallback_test.go](internal/store/manual_fallback_test.go)

</details>



## Purpose and Scope

This document provides a technical reference for the `engram` command-line interface. The CLI is the primary entry point for all Engram operations, including memory storage, search, synchronization, cloud infrastructure management, agent integration setup, and pidfile-tracked background daemon control (`engram run -d`, `engram ps`, `engram stop`, `engram logs`, `engram restart`). It exposes over twenty commands organized into functional categories, serving both human operators and automated AI coding agents.

The Engram CLI is implemented as a single Go binary in `cmd/engram/main.go` that manages persistent memory through a local SQLite database with FTS5 full-text search capabilities.

---

## CLI Architecture and Command Dispatch

The Engram CLI uses a command dispatch pattern in `main.go`. All commands share a common configuration lifecycle and access the same SQLite-backed store engine.

### Command Dispatch Flow

The following diagram illustrates how CLI arguments are routed from natural language intent to specific internal functions (`cmdServe`, `cmdPs`, `cmdStop`, `cmdSearch`, etc.) and the underlying data store.

```mermaid
graph TD
    subgraph NaturalLanguage ["User / Agent Intent"]
        CLIInput["cli_invocation"]
    end

    subgraph CodeSpace ["cmd/engram/main.go"]
        Main["main()"]
        ParseArgs["os.Args parsing"]
        Switch["Command Switch"]
    end

    subgraph Handlers ["Command Handlers"]
        CmdServe["cmdServe()"]
        CmdPs["cmdPs()"]
        CmdStop["cmdStop()"]
        CmdSearch["cmdSearch()"]
        CmdSave["cmdSave()"]
    end

    subgraph Storage ["internal/store"]
        StoreInstance["store.Store"]
        SQLiteDB["engram.db (SQLite + FTS5)"]
    end

    CLIInput --> Main
    Main --> ParseArgs
    ParseArgs --> Switch
    
    Switch -->|"serve"| CmdServe
    Switch -->|"ps"| CmdPs
    Switch -->|"stop"| CmdStop
    Switch -->|"search"| CmdSearch
    Switch -->|"save"| CmdSave
    
    CmdServe --> StoreInstance
    CmdSearch --> StoreInstance
    CmdSave --> StoreInstance
    CmdPs --> StoreInstance
    CmdStop --> StoreInstance
    StoreInstance --> SQLiteDB
```

**Sources:** [cmd/engram/main.go:1-155](), [cmd/engram/main.go:178-275]()

---

## Local Memory Commands

### `engram save`

Saves a new observation to the local store. While primarily used by agents via MCP, it allows manual memory entry from the terminal.

**Usage:**
```bash
engram save <title> <content> [flags]
```

**Implementation Details:**
- Uses `detectProject` [cmd/engram/main.go:105-111]() to resolve the current working directory to a project name if `--project` is omitted.
- Invokes `storeAddObservation` [cmd/engram/main.go:133-133]() with `store.AddObservationParams`.
- Automatically assigns the session ID `manual-save` for CLI-initiated entries.

**Sources:** [cmd/engram/main.go:105-133]()

### `engram search`

Performs full-text search across all observations using the SQLite FTS5 engine.

**Usage:**
```bash
engram search <query> [flags]
```

**Flags:**
| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--type` | string | `""` | Filter by type (e.g., `bugfix`, `decision`). |
| `--project` | string | `""` | Filter by specific project. |
| `--limit` | int | `10` | Number of results to return. |

**Sources:** [cmd/engram/main.go:130-132]()

---

## Server Modes and Daemon Verbs

Engram supports foreground server execution as well as a docker-style background daemon management lifecycle tracked via pidfiles and authenticated health probes.

### Daemon Verification and Lifecycle Flow

The following diagram illustrates the execution flow and validation steps when managing the background daemon via `engram run -d`, `engram ps`, and `engram stop`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Daemon Control Intent"]
        RunIntent["engram run -d"]
        PsIntent["engram ps"]
        StopIntent["engram stop"]
    end

    subgraph CodeSpace ["cmd/engram/daemon_verbs.go"]
        CmdPs["cmdPs()"]
        CmdStop["cmdStop()"]
        Confirm["daemonIdentityConfirmed()"]
        Probe["daemon.Probe()"]
    end

    subgraph DaemonPkg ["internal/daemon"]
        ReadPid["daemon.ReadPidfile()"]
        Alive["daemon.ProcessAlive()"]
        Signal["stopDaemonProcess()"]
    end

    RunIntent --> ReadPid
    PsIntent --> CmdPs
    StopIntent --> CmdStop

    CmdPs --> ReadPid
    CmdStop --> ReadPid
    
    ReadPid --> Alive
    Alive -->|"running"| Probe
    Probe --> Confirm
    Confirm -->|"valid token"| Signal
```

**Sources:** [cmd/engram/daemon_verbs.go:1-161](), [internal/daemon/probe.go:1-83]()

### `engram serve`

Starts the dual HTTP + MCP server in the foreground.

**Port Resolution Order:**
1. Command line argument: `engram serve 8080`.
2. Environment variable: `ENGRAM_PORT`.
3. Default: `7437`.

**Sources:** [cmd/engram/main.go:5-10]()

### `engram run -d`

Starts the HTTP and MCP server as a background daemon process, writing a token-bearing pidfile to the configured data directory under `.engram/`.

**Sources:** [cmd/engram/daemon_verbs.go:17-33]()

### `engram ps`

Reports whether the pidfile-tracked daemon is up, docker `ps` style. A missing or stale pidfile, or a recorded process that no longer answers, surfaces as an error after printing the status line.

**Usage:**
```bash
engram ps
```

**Implementation Details:**
- Reads the pidfile via `daemon.ReadPidfile` [cmd/engram/daemon_verbs.go:103-103]().
- Verifies process liveness using `daemon.ProcessAlive` [cmd/engram/daemon_verbs.go:114-114]().
- Probes the HTTP `/health` endpoint to confirm token identity using `daemonIdentityConfirmed` [cmd/engram/daemon_verbs.go:60-65]().

**Sources:** [cmd/engram/daemon_verbs.go:75-136]()

### `engram stop`

Stops the pidfile-tracked daemon gently via `SIGTERM`, then force-kills it if needed after a grace period. Unknown arguments are rejected upfront.

**Usage:**
```bash
engram stop
```

**Sources:** [cmd/engram/daemon_verbs.go:138-148]()

### `engram logs`

Tails or dumps the background daemon logs. Supports following output with `-f`.

**Sources:** [cmd/engram/daemon_verbs.go:17-33]()

### `engram restart`

Restarts the pidfile-tracked daemon by invoking stop sequence followed by run.

**Sources:** [cmd/engram/daemon_verbs.go:17-33]()

### `engram mcp`

Starts the Model Context Protocol (MCP) server using `stdio` transport. This is the standard mechanism for AI coding agents to communicate with Engram.

**Usage:**
```bash
engram mcp --tools=agent
```

**Key Functions:**
- `newMCPServerWithTools` [cmd/engram/main.go:76-76](): Initializes the server with a specific tool profile (`agent` or `admin`).
- `listenMCPStdio` [cmd/engram/main.go:100-102](): Starts the standard I/O communication loop.

**Sources:** [cmd/engram/main.go:75-102]()

---

## Compatibility Probes and Diagnostics

### `engram compatibility`

Executes compatibility probes and version verification checks against stored data structures and database migrations.

**Usage:**
```bash
engram compatibility --data-dir <absolute-directory> --json
```

**Implementation Details:**
- Early command dispatch ensures configuration parsing failures or mismatched schema versions are caught before initialization [cmd/engram/compatibility_test.go:30-47]().
- Validates fixture metadata and guards against unsafe or invalid data store layouts [cmd/engram/compatibility_test.go:23-28]().

**Sources:** [cmd/engram/compatibility_test.go:1-47]()

### `engram doctor`

Runs the diagnostic suite to identify and repair common database integrity issues, project directory mismatches, or sync journal corruption.

**Implementation Details:**
- Invokes `runDiagnostics` [cmd/engram/main.go:150-155]() utilizing `diagnostic.NewRunner()` to inspect store health.

**Sources:** [cmd/engram/main.go:150-155]()

---

## Agent Setup

### `engram setup`

The `setup` command automates the configuration of AI coding agents to use Engram, handling MCP registration and memory protocol injection.

**Supported Agents:**
- **Bespoke:** `opencode`, `pi`, `claude-code`, `gemini-cli`, `codex`. These use custom Go logic for adapter installation [cmd/engram/main.go:122-127]().
- **Declarative:** `antigravity-cli`, `windsurf`, `qwen`, `kiro`, `cursor`, `vscode-copilot`, `kilocode`. These use standardized MCP JSON and instruction file injection.

**Sources:** [cmd/engram/main.go:122-127]()

---

## Configuration Precedence

Engram resolves configuration using the following priority (highest to lowest):

1. **CLI Flags**: Explicitly passed during command execution (e.g., `--data-dir`).
2. **Environment Variables**:
   - `ENGRAM_DATA_DIR`: Path to the directory containing `engram.db`.
   - `ENGRAM_PORT`: Port for the HTTP server.
3. **Defaults**:
   - Data Directory: `~/.engram/` (Linux/macOS) or `%USERPROFILE%\.engram\` (Windows).

**Sources:** [cmd/engram/main_extra_test.go:137-237]()

---

# Page: MCP Server (Agent Interface)

# MCP Server (Agent Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [cmd/engram/mcp_stdio_eof_test.go](cmd/engram/mcp_stdio_eof_test.go)
- [cmd/engram/prompt_discard.go](cmd/engram/prompt_discard.go)
- [cmd/engram/prompt_discard_test.go](cmd/engram/prompt_discard_test.go)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/prompt_discard.go](internal/store/prompt_discard.go)
- [internal/store/prompt_discard_test.go](internal/store/prompt_discard_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



The purpose of this section is to document the Model Context Protocol (MCP) stdio server implementation in Engram (`internal/mcp/mcp.go` [internal/mcp/mcp.go:1-14]()), covering its stdio transport lifecycle, graceful EOF shutdown handling (`cmd/engram/mcp_stdio_eof_test.go` [cmd/engram/mcp_stdio_eof_test.go:98-104]()), tool profiles (agent vs admin), write serialization queues, and agent interaction patterns.

---

## Overview

The MCP server provides stdio-based access to Engram's memory system for AI coding agents. It exposes memory tools through the Model Context Protocol, enabling any MCP-compatible agent (Claude Code, Cursor, Windsurf, etc.) to use persistent memory without agent-specific plugins [internal/mcp/mcp.go:3-5](). All tool requests interact with the SQLite database via the `store.Store` engine [internal/mcp/mcp.go:28]().

### Data Flow: Natural Language to Code Entity

```mermaid
graph TD
    subgraph "Agent Space (Natural Language)"
        Agent["AI_Agent"]
        Goal["Remember_that_we_use_bcrypt"]
    end

    subgraph "Code Entity Space (Engram Binary)"
        MCP["internal/mcp/mcp.go"]
        Handler["handleSave()"]
        Store["internal/store/store.go"]
        DB[("SQLite_FTS5_DB")]
    end

    Agent -- "JSON-RPC (stdio)" --> MCP
    Goal -- "mem_save tool call" --> Handler
    Handler -- "AddObservation()" --> Store
    Store -- "INSERT INTO observations" --> DB
```
Sources: [internal/mcp/mcp.go:1-14](), [internal/mcp/mcp.go:169-171](), [internal/store/store.go:1-6]()

---

## Stdio Lifecycle and EOF Shutdown

The MCP server runs as a foreground subprocess spawned by the host agent. It communicates over standard input (`stdin`) and standard output (`stdout`) using JSON-RPC messages governed by the `mark3labs/mcp-go` server library [internal/mcp/mcp.go:30-38]().

### Stdio Lifecycle & EOF Shutdown Data Flow

```mermaid
graph TD
    subgraph "Agent Process"
        Parent["Parent_MCP_Client"]
        Pipe["Stdin_Stdout_Pipe"]
    end

    subgraph "Engram Binary Space"
        CmdMCP["cmd/engram/main.go"]
        StdioLoop["listenMCPStdio()"]
        Autosync["autosync.Manager"]
        Store["store.Store"]
    end

    Parent -- "JSON-RPC Request" --> Pipe
    Pipe -- "io.EOF / Close" --> StdioLoop
    StdioLoop -- "Trigger Shutdown" --> Autosync
    Autosync -- "Release Lease" --> Store
    StdioLoop -- "Exit Cleanly" --> CmdMCP
```
Sources: [cmd/engram/mcp_stdio_eof_test.go:98-143]()

When the parent process closes its end of the stdio pipe, the child reads `io.EOF`. This triggers a graceful shutdown sequence where pending background operations (such as autosync leases) are flushed and stopped before the listener unwinds, ensuring data integrity without leaving orphan processes or hanging on dead connections [cmd/engram/mcp_stdio_eof_test.go:98-143]().

Sources: [cmd/engram/mcp_stdio_eof_test.go:98-143]()

---

## Starting the MCP Server

### Default: All Tools
```bash
engram mcp
```
Registers all available tools by default [internal/mcp/mcp.go:9]().

### Tool Profiles
The server supports tool filtering via the `--tools` flag to minimize the context window for agents [internal/mcp/mcp.go:7-13]().

```bash
# Agent tools only
engram mcp --tools=agent

# Admin tools only
engram mcp --tools=admin

# Custom selection
engram mcp --tools=mem_save,mem_search
```

Sources: [internal/mcp/mcp.go:7-13]()

---

## Tool Profiles

### Agent Profile (`ProfileAgent`)
Contains tools required for the proactive memory protocol, lifecycle management, and conflict resolution during active coding sessions [internal/mcp/mcp.go:119-141]().

| Tool | Purpose |
| :--- | :--- |
| `mem_save` | Proactive persistence of decisions/bugs [internal/mcp/mcp.go:123]() |
| `mem_search` | FTS5 search across all sessions [internal/mcp/mcp.go:124]() |
| `mem_context` | Retrieves recent session context [internal/mcp/mcp.go:125]() |
| `mem_session_summary`| Mandatory end-of-session wrap-up [internal/mcp/mcp.go:126]() |
| `mem_session_start` | Register session start [internal/mcp/mcp.go:127]() |
| `mem_session_end` | Mark session completed [internal/mcp/mcp.go:128]() |
| `mem_get_observation`| Progressive disclosure (full content) [internal/mcp/mcp.go:129]() |
| `mem_suggest_topic_key`| Stable topic key for upserts [internal/mcp/mcp.go:130]() |
| `mem_capture_passive`| Extract learnings from text [internal/mcp/mcp.go:131]() |
| `mem_save_prompt` | Save user prompts [internal/mcp/mcp.go:132]() |
| `mem_update` | Update observation by ID [internal/mcp/mcp.go:133]() |
| `mem_current_project`| Detects project from CWD [internal/mcp/mcp.go:134]() |
| `mem_judge` | Records verdicts on memory conflicts [internal/mcp/mcp.go:135]() |
| `mem_compare` | Persist an agent-judged semantic verdict [internal/mcp/mcp.go:136]() |
| `mem_doctor` | Operational diagnostics for agents [internal/mcp/mcp.go:137]() |
| `mem_review` | List/mark observations whose review_after lifecycle is stale [internal/mcp/mcp.go:138]() |
| `mem_pin` / `mem_unpin` | Local context priority management [internal/mcp/mcp.go:139-140]() |

Sources: [internal/mcp/mcp.go:119-141](), [internal/mcp/mcp_test.go:117-176]()

### Admin Profile (`ProfileAdmin`)
Contains tools for maintenance and manual curation. These are generally not used by agents unless explicitly configured [internal/mcp/mcp.go:144-150]().

| Tool | Purpose |
| :--- | :--- |
| `mem_delete` | Soft/Hard deletion of observations [internal/mcp/mcp.go:146]() |
| `mem_stats` | Database and project statistics [internal/mcp/mcp.go:147]() |
| `mem_timeline` | Chronological neighborhood of an observation [internal/mcp/mcp.go:148]() |
| `mem_merge_projects` | Destructive merging of two project namespaces [internal/mcp/mcp.go:149]() |

Sources: [internal/mcp/mcp.go:144-150]()

---

## Implementation Details

### Server Initialization
The `NewServerWithConfig` function initializes the `MCPServer` with tool capabilities and specific system instructions that guide the agent's behavior [internal/mcp/mcp.go:169-175]().

Sources: [internal/mcp/mcp.go:169-175]()

### Write Queue for Serialization
To prevent race conditions and ensure data integrity when multiple write operations are requested concurrently, the MCP server employs a `writeQueue` [internal/mcp/write_queue.go:16-17](). This queue serializes write operations to the underlying SQLite store.

```mermaid
graph TD
    Agent1["AI_Agent_1"]
    Agent2["AI_Agent_2"]
    MCP["internal/mcp/mcp.go"]
    WQ["writeQueue"]
    Store["store.Store"]

    Agent1 -- "mem_save request" --> MCP
    Agent2 -- "mem_update request" --> MCP
    MCP -- "queuedWriteHandler()" --> WQ
    WQ -- "Serialized execution" --> Store
```
The `writeQueue` ensures that only one write operation is actively modifying the database at any given time. Read operations proceed concurrently without blocking.

Sources: [internal/mcp/write_queue.go:1-104]()

### Progressive Disclosure & Topic Keys
1. **Compact Search:** Search results are typically compact. Agents must use `mem_get_observation` to see the full, untruncated content of a memory [internal/mcp/mcp.go:129]().
2. **Topic Key Workflow:** When `mem_save` is called without a `topic_key`, the server suggests one based on the title and type to encourage upsert behavior for evolving topics [internal/mcp/mcp.go:61]().

Sources: [internal/mcp/mcp.go:61](), [internal/mcp/mcp.go:129]()

---

# Page: HTTP API Reference

# HTTP API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [cmd/engram/home_project_selection_test.go](cmd/engram/home_project_selection_test.go)
- [internal/diagnostic/caller_binding.go](internal/diagnostic/caller_binding.go)
- [internal/mcp/home_project_selection_test.go](internal/mcp/home_project_selection_test.go)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/caller_binding.go](internal/server/caller_binding.go)
- [internal/server/caller_binding_e2e_test.go](internal/server/caller_binding_e2e_test.go)
- [internal/server/caller_binding_test.go](internal/server/caller_binding_test.go)
- [internal/server/home_project_selection_test.go](internal/server/home_project_selection_test.go)
- [internal/server/prompt_capture_decision.go](internal/server/prompt_capture_decision.go)
- [internal/server/prompt_capture_decision_test.go](internal/server/prompt_capture_decision_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)
- [plugin/claude_code_desktop_prompt_test.go](plugin/claude_code_desktop_prompt_test.go)
- [plugin/pi/test/doctor-caller-binding.test.mjs](plugin/pi/test/doctor-caller-binding.test.mjs)

</details>



## Purpose and scope

This page documents Engram’s local JSON HTTP API: its server boundary, verified endpoint behavior, request flows, and caller-binding diagnostics. The HTTP server is an integration surface for external clients, while `internal/store` owns persistent memory operations. [internal/server/server.go:1-5]()

**Sources:** [internal/server/server.go:1-5]()

## Overview

`internal/server` implements the HTTP API and describes it as the interface used by external clients such as plugins and hooks. `Server` holds a `*store.Store`, an `http.ServeMux`, and optional callbacks and providers for write notifications, sync status, and semantic conflict scanning. [internal/server/server.go:1-5]()[internal/server/server.go:79-103]()

`New` constructs the server, creates its mux, registers routes, and configures an `http.Server` whose handler comes from `Server.Handler()`. The supplied code does not expose the route-registration implementation, so this reference documents routes whose behavior is evidenced by the supplied handler and tests; it does not infer additional route contracts from route names alone. [internal/server/server.go:114-123]()

### Key characteristics

| Aspect | Documented behavior |
|---|---|
| API format | The package describes a JSON REST API for external clients. [internal/server/server.go:1-5]() |
| Store boundary | `Server` holds the store used by its handlers. [internal/server/server.go:79-85]() |
| Sync integration | A `SyncStatusProvider` can be injected into the server. [internal/server/server.go:46-50]()[internal/server/server.go:153-156]() |
| Write integration | `SetOnWrite` configures a callback for successful local writes, for example to notify autosync. [internal/server/server.go:135-139]() |
| Session-owned authentication | `SetSessionOwnedToken` enables authentication on the entire handler, including health. [internal/server/server.go:126-128]() |
| Semantic conflict integration | A runner factory and prompt builder can be injected for semantic conflict scans. [internal/server/server.go:70-77]()[internal/server/server.go:158-168]() |

**Sources:** [internal/server/server.go:1-5]()[internal/server/server.go:46-50]()[internal/server/server.go:70-103]()[internal/server/server.go:114-168]()

### Security and authentication

The server exposes `SetSessionOwnedToken` to configure a private token for the handler. Its comment specifies that this protects the entire handler, including health, and that the token is immutable for the child server’s lifetime after configuration. [internal/server/server.go:126-128]()

The supplied snippets do not include the general HTTP authentication middleware or establish the behavior of `ENGRAM_HTTP_TOKEN`; consult the route/auth implementation before relying on token requirements for individual endpoints. The session-owned token behavior above is the authentication contract directly evidenced here. [internal/server/server.go:126-128]()

**Sources:** [internal/server/server.go:126-128]()

## Architecture and data flow

`Server` connects HTTP handling to `store.Store`. The server can also notify an injected write callback after successful local writes, provide sync-status responses through an injected `SyncStatusProvider`, and resolve semantic-runner dependencies through injected functions. [internal/server/server.go:79-103]()[internal/server/server.go:135-168]()

### HTTP request path: natural-language concepts to code entities

**Diagram: HTTP server construction and integration points**

```mermaid
graph TD
    Client["External client"] --> Handler["Server.Handler()"]
    Handler --> Mux["Server.mux"]
    Mux --> Routes["Server.routes()"]
    Routes --> Store["Server.store: *store.Store"]
    Routes --> Status["Server.syncStatus: SyncStatusProvider"]
    Routes --> WriteCallback["Server.onWrite"]
    Routes --> Runner["Server.runnerFactory"]
    ServerConstruction["New(s, port)"] --> Handler
    ServerConstruction --> Mux
```

The diagram maps the server’s documented fields and initialization calls to the HTTP integration concepts they implement. [internal/server/server.go:79-103]()[internal/server/server.go:114-123]()

**Sources:** [internal/server/server.go:79-103]()[internal/server/server.go:114-123]()

### Memory operations: routes to store concepts

**Diagram: verified HTTP flows and backing code entities**

```mermaid
graph LR
    CreateSessionRoute["POST /sessions"] --> StoreCreateSession["store.Store.CreateSession"]
    ObservationRoute["POST /observations"] --> StoreAddObservation["store.Store.AddObservation"]
    ObservationRoute --> TopicKey["topic_key upsert"]
    PromptDecisionRoute["POST /prompts/capture-decision"] --> DecisionHandler["Server.handlePromptCaptureDecision"]
    DecisionHandler --> ProjectResolve["projectpkg.Resolve"]
    PromptRoute["POST /prompts"] --> PromptPersistence["prompt persistence"]
    ContextRoute["GET /context"] --> ContextResponse["context response"]
    CallerDiagnosis["caller binding assessment"] --> AssessCallerBinding["diagnostic.AssessCallerBinding"]
```

The session and observation flows are exercised by end-to-end tests; the prompt decision handler resolves the current project without persisting a prompt, while prompt persistence is separately tested through `POST /prompts`. The caller-binding assessment is tested as a diagnostic operation. [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:157-204]()[internal/server/prompt_capture_decision.go:12-48]()[internal/server/caller_binding_test.go:29-100]()

**Sources:** [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:157-204]()[internal/server/prompt_capture_decision.go:12-48]()[internal/server/caller_binding_test.go:29-100]()

## Endpoint reference

### Session management

#### `POST /sessions`

Creates a session from a JSON body containing `id`, `project`, and `directory`. The end-to-end test expects `201 Created` for a new session. [internal/server/server_e2e_test.go:157-169]()

The session is subsequently used as the parent for an observation written with `POST /observations`. [internal/server/server_e2e_test.go:161-179]()

| Field | Meaning in the exercised request |
|---|---|
| `id` | Session identifier. [internal/server/server_e2e_test.go:161-165]() |
| `project` | Project associated with the session. [internal/server/server_e2e_test.go:161-165]() |
| `directory` | Session working directory. [internal/server/server_e2e_test.go:161-165]() |

**Sources:** [internal/server/server_e2e_test.go:157-179]()

#### `GET /sessions/recent`

The previous version of this page listed this route, but the supplied current file excerpts do not show its route registration, handler, or a test exercising it. Its query parameters and response contract therefore cannot be confirmed from the available code excerpts. [internal/server/server.go:114-123]()

**Sources:** [internal/server/server.go:114-123]()

### Observation operations

#### `POST /observations`

Creates an observation associated with a session. The exercised request includes `session_id`, `type`, `title`, `content`, `project`, `scope`, and optionally `topic_key`; the test expects `201 Created`. [internal/server/server_e2e_test.go:171-184]()

When the same project and `topic_key` are submitted again, the tested behavior returns the same observation ID, demonstrating topic-key upsert behavior at this endpoint. [internal/server/server_e2e_test.go:186-202]()

| Field | Role in the tested request |
|---|---|
| `session_id` | Parent session identifier. [internal/server/server_e2e_test.go:171-178]() |
| `type`, `title`, `content` | Observation classification and text. [internal/server/server_e2e_test.go:171-178]() |
| `project`, `scope` | Project identity and memory scope. [internal/server/server_e2e_test.go:171-178]() |
| `topic_key` | Key used by the tested repeat-write/upsert flow. [internal/server/server_e2e_test.go:171-202]() |

**Sources:** [internal/server/server_e2e_test.go:157-202]()

#### `GET /observations/{id}`

The end-to-end test retrieves an observation by its numeric ID after creation. The supplied excerpt establishes that the route is called, but does not show the complete response contract. [internal/server/server_e2e_test.go:204-208]()

**Sources:** [internal/server/server_e2e_test.go:204-208]()

#### `PATCH /observations/{id}`

Updates an observation’s content. The request must include the `expected_project` query parameter: the test expects `400 Bad Request` when it is absent, `409 Conflict` when it names a different owner, and `200 OK` when it matches the owner despite surrounding whitespace and case differences. [internal/server/server_e2e_test.go:106-155]()

A successful update returns an observation with the changed content and incremented `revision_count` in the tested case. [internal/server/server_e2e_test.go:148-152]()

**Sources:** [internal/server/server_e2e_test.go:106-155]()

#### `DELETE /observations/{id}`

Deletes an observation using the same `expected_project` ownership guard. The tested cases distinguish missing ownership (`400`), owner mismatch (`409`), successful deletion (`200`), and a subsequent lookup/deletion of the missing record (`404`). The test also exercises `hard=true`, including hard deletion after a prior delete. [internal/server/server_e2e_test.go:106-155]()

**Sources:** [internal/server/server_e2e_test.go:106-155]()

#### `POST /observations/passive`

The previous version of this page described this route as parsing unstructured content into observations. The supplied excerpts do not include its handler or a current test for that behavior, so this contract cannot be verified here. [internal/server/server.go:114-123]()

**Sources:** [internal/server/server.go:114-123]()

### Prompts

#### `POST /prompts/capture-decision`

Classifies a Claude Code prompt for capture without persisting it. The handler strictly decodes JSON, rejects unknown fields and trailing JSON, and requires `source` to be `"claude-code"`, a nonblank `cwd`, and a string `content`. [internal/server/prompt_capture_decision.go:12-32]()

After trimming whitespace, empty content and content beginning with `<task-notification>`, `<agent-message`, `<system-reminder>`, or `<ci-monitor-event>` returns `{"decision":"skip"}`. Other content is resolved against the current project using `projectpkg.Resolve`; a successful resolution returns project metadata with `decision:"capture"`. [internal/server/prompt_capture_decision.go:33-48]()

This endpoint is read-only: tests compare public stats before and after decision requests and confirm that the decision operation does not change them. [internal/server/prompt_capture_decision_test.go:27-47]()[internal/server/prompt_capture_decision_test.go:76-127]()

| Input | Requirement |
|---|---|
| `source` | Must be the string `claude-code`. [internal/server/prompt_capture_decision.go:14-18]()[internal/server/prompt_capture_decision.go:29-32]() |
| `cwd` | Must be a nonblank string. [internal/server/prompt_capture_decision.go:14-18]()[internal/server/prompt_capture_decision.go:29-32]() |
| `content` | Must be a string; whitespace-only content is skipped. [internal/server/prompt_capture_decision.go:14-18]()[internal/server/prompt_capture_decision.go:29-36]() |

**Sources:** [internal/server/prompt_capture_decision.go:12-48]()[internal/server/prompt_capture_decision_test.go:27-47]()[internal/server/prompt_capture_decision_test.go:76-127]()

#### `POST /prompts`

Persists a prompt using `session_id`, `project`, and `content`; the test expects `201 Created`. A subsequent `GET /prompts/recent?project=...` returns the stored prompt, whose content is whitespace-trimmed. [internal/server/prompt_capture_decision_test.go:129-152]()

The capture-decision step and persistence step are distinct operations: the decision handler itself does not persist, while the tested `POST /prompts` request does. [internal/server/prompt_capture_decision.go:12-13]()[internal/server/prompt_capture_decision_test.go:129-152]()

**Sources:** [internal/server/prompt_capture_decision.go:12-13]()[internal/server/prompt_capture_decision_test.go:129-152]()

#### `GET /prompts/recent`

The test queries recent prompts with a `project` parameter and decodes the response as a list containing prompt `content`. It verifies that the persisted prompt content is trimmed. [internal/server/prompt_capture_decision_test.go:138-152]()

**Sources:** [internal/server/prompt_capture_decision_test.go:138-152]()

### Search, context, and timeline

#### `GET /search`

The previous page listed this route and described FTS5 ranking, but the supplied current excerpts do not show its handler, query parameter contract, or route-specific tests. Those details should not be treated as verified by this reference. The store package documentation does establish that the persistent memory engine uses SQLite with FTS5 for storing and retrieving observations. [internal/store/store.go:1-5]()

**Sources:** [internal/store/store.go:1-5]()

#### `GET /context`

An end-to-end test calls `/context` with `project` and `scope` parameters and reads a string-valued `context` response field. The tested optional parameters include `older_history` and `max_bytes`: older history is excluded by default, can be enabled explicitly, and the resulting context respects small byte budgets while remaining valid UTF-8. [internal/server/server_e2e_test.go:41-80]()

| Query parameter | Tested behavior |
|---|---|
| `project` | Selects the project in the tested request. [internal/server/server_e2e_test.go:52-63]() |
| `scope` | Selects the scope in the tested request. [internal/server/server_e2e_test.go:52-63]() |
| `older_history` | Defaults to the legacy output; `true` enables an “Older History” section. [internal/server/server_e2e_test.go:64-73]() |
| `max_bytes` | Limits output size; tests cover budgets of 4096, 128, 32, and 1 byte. [internal/server/server_e2e_test.go:71-79]() |

**Sources:** [internal/server/server_e2e_test.go:41-80]()

#### Timeline

The previous page did not document the timeline route beyond an MCP reference. The provided current HTTP-server excerpts do not show the timeline route or its response contract, so no endpoint details can be confirmed here. [internal/server/server.go:114-123]()

**Sources:** [internal/server/server.go:114-123]()

### Export and import

The previous page stated that `/export` and `/import` are sensitive operations requiring authentication when configured. The supplied current excerpts do not include their route handlers or the authentication middleware, so their methods, payloads, response formats, and authorization behavior cannot be specified from the available implementation evidence. [internal/server/server.go:114-123]()

**Sources:** [internal/server/server.go:114-123]()

### Statistics and health

#### `GET /stats`

The server’s default stats loader calls `store.Stats()`. The server test also exercises `/stats?all_projects=true` to obtain public stats for comparison, including verifying that the prompt capture-decision endpoint does not mutate those stats. [internal/server/server.go:37-39]()[internal/server/server_test.go:30-58]()[internal/server/prompt_capture_decision_test.go:27-47]()

**Sources:** [internal/server/server.go:37-39]()[internal/server/server_test.go:30-58]()[internal/server/prompt_capture_decision_test.go:27-47]()

#### `GET /health`

`Server` stores a version and optional daemon token; the comments identify `/health` as the endpoint that reports them. The daemon token is omitted for non-daemon servers. [internal/server/server.go:101-107]()[internal/server/server.go:141-151]()

The server uses the store readiness check for health handling. A database-generation change causes a failed health response and a generation-invalidation notification; a transient readiness failure does not request shutdown, and a subsequent successful check can recover. [internal/server/server.go:33-35]()[internal/server/server_test.go:30-103]()

**Sources:** [internal/server/server.go:33-35]()[internal/server/server.go:101-107]()[internal/server/server.go:141-151]()[internal/server/server_test.go:30-103]()

### Sync status

#### `GET /sync/status`

`SyncStatusProvider` is an interface with `Status(project string) SyncStatus`; `SetSyncStatus` injects its implementation into the server. The `SyncStatus` JSON structure includes `enabled`, `phase`, `consecutive_failures`, and `deferred_count`, with optional error, timestamp, reason, and upgrade fields. [internal/server/server.go:46-68]()[internal/server/server.go:153-156]()

The server comments identify `/sync/status` as the endpoint using this provider. The supplied excerpts do not show its exact query parsing or response-handler implementation. [internal/server/server.go:153-156]()

**Sources:** [internal/server/server.go:46-68]()[internal/server/server.go:153-156]()

### Caller binding

Caller binding diagnoses whether a runtime’s root and effective session identities correspond to registered sessions and whether the host provides persistence-related capabilities. The test exercises missing caller context, missing sessions, project conflicts, invalid effective-session mappings, ended sessions, and unavailable lookup scenarios. [internal/server/caller_binding_test.go:29-75]()

The assessment’s JSON contract is tested to contain exactly `status`, `root_state`, `effective_state`, `reason_code`, `safe_next_step`, and `write_success_guaranteed`; the test also checks that private evidence such as project names and lookup-error text is not leaked. [internal/server/caller_binding_test.go:79-99]()

The supplied excerpt names a caller-binding HTTP handler file and end-to-end test as additional files, but does not provide their contents or the route name. Consequently, the route, method, request schema, and response envelope cannot be established here without inventing details. [internal/server/caller_binding_test.go:29-99]()

**Sources:** [internal/server/caller_binding_test.go:29-99]()

## Integration data flow

A client can register a session, write an observation using that session, then retrieve context for a project and scope. A separate prompt-capture decision request classifies candidate content, while prompt persistence occurs through its own endpoint. [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:157-202]()[internal/server/prompt_capture_decision.go:12-48]()[internal/server/prompt_capture_decision_test.go:129-152]()

**Diagram: client lifecycle mapped to handlers and storage**

```mermaid
sequenceDiagram
    participant Client as "Plugin or hook"
    participant Server as "server.Server"
    participant Store as "store.Store"

    Client->>Server: "POST /sessions"
    Server->>Store: "CreateSession"
    Server-->>Client: "201 Created"

    Client->>Server: "POST /observations"
    Server->>Store: "AddObservation"
    Note over Server,Store: "Repeated topic_key returns the existing observation ID"
    Server-->>Client: "201 Created with observation ID"

    Client->>Server: "GET /context?project=...&scope=..."
    Server->>Store: "Load context data"
    Server-->>Client: "JSON containing context"

    Client->>Server: "POST /prompts/capture-decision"
    Server-->>Client: "capture or skip decision"
    Client->>Server: "POST /prompts"
    Server->>Store: "Persist prompt"
    Server-->>Client: "201 Created"
```

The sequence reflects the tested session/observation/context routes and the separate decision and persistence prompt flows. The exact internal store method used by the context handler is not shown in the supplied excerpts. [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:157-202]()[internal/server/prompt_capture_decision.go:12-48]()[internal/server/prompt_capture_decision_test.go:129-152]()

**Sources:** [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:157-202]()[internal/server/prompt_capture_decision.go:12-48]()[internal/server/prompt_capture_decision_test.go:129-152]()

## Implementation details

### Server construction and injected services

`New` creates a `Server`, initializes its HTTP server and mux, records the store instance ID when a store is present, and calls `routes()` to register handlers. [internal/server/server.go:114-123]()

The server exposes setters for its release version, daemon token, sync provider, semantic-runner factory, prompt builder, session-owned token, and write callback. These setters provide integration points without requiring `internal/server` to import the concrete autosync or LLM implementations. [internal/server/server.go:126-168]()

**Sources:** [internal/server/server.go:114-168]()

### Writes and sync notification

`SetOnWrite` configures a callback described as running after every successful local write; its documented use is to notify `autosync.Manager` through `NotifyDirty()`. The exact handler call sites are not included in the provided excerpts. [internal/server/server.go:135-139]()

**Sources:** [internal/server/server.go:135-139]()

### Semantic conflict scanning

The server supports injected `SemanticRunnerFactory` and `SemanticPromptBuilder` functions for `POST /conflicts/scan` when semantic scanning is requested. The comments specify that semantic requests fail with HTTP 500 if no runner factory is configured; without a prompt builder, the server uses an empty-string builder. [internal/server/server.go:70-77]()[internal/server/server.go:96-101]()[internal/server/server.go:158-168]()

The provided excerpts do not include the scan handler’s request schema, response schema, or conflict-result semantics. [internal/server/server.go:158-168]()

**Sources:** [internal/server/server.go:70-77]()[internal/server/server.go:96-101]()[internal/server/server.go:158-168]()

### Testing

The supplied tests cover session/observation/context flows, observation ownership guards, prompt capture decisions, prompt persistence, health behavior, and caller-binding assessment. [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:106-155]()[internal/server/prompt_capture_decision_test.go:15-152]()[internal/server/server_test.go:30-103]()[internal/server/caller_binding_test.go:29-100]()

**Sources:** [internal/server/server_e2e_test.go:41-80]()[internal/server/server_e2e_test.go:106-155]()[internal/server/prompt_capture_decision_test.go:15-152]()[internal/server/server_test.go:30-103]()[internal/server/caller_binding_test.go:29-100]()

---

# Page: Terminal User Interface (TUI)

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/model.go](internal/tui/model.go)
- [internal/tui/model_test.go](internal/tui/model_test.go)
- [internal/tui/styles.go](internal/tui/styles.go)
- [internal/tui/update.go](internal/tui/update.go)
- [internal/tui/update_test.go](internal/tui/update_test.go)
- [internal/tui/view.go](internal/tui/view.go)
- [internal/tui/view_test.go](internal/tui/view_test.go)

</details>



The Terminal User Interface (TUI) provides an interactive, full-screen terminal application for browsing Engram memories, searching observations, viewing timelines, and managing cloud synchronization. It is built using the [Bubbletea](https://github.com/charmbracelet/bubbletea) framework and follows the Elm architecture pattern (Model-View-Update).

For command-line operations, see [Command Line Interface (CLI)](/3.1). For programmatic access, see [MCP Server (Agent Interface)](/3.2) and [HTTP API Reference](/3.3).

---

## Architecture Overview

The TUI implements the Bubbletea pattern with three core runtime entrypoints: `Init()` [internal/tui/model.go:262-268](), `Update()` [internal/tui/update.go:17-247](), and `View()` [internal/tui/view.go:63-108](). The architecture is organized around a single `Model` struct [internal/tui/model.go:152-234]() that holds all screen-specific state and a routing system that dispatches key presses and asynchronous data messages to screen-specific handlers.

### TUI Architecture and Data Flow

Title: TUI Architecture and Data Flow
```mermaid
graph TB
    subgraph "Bubbletea Runtime Space"
        Init["Init()<br/>internal/tui/model.go:262-268"]
        Update["Update(msg tea.Msg)<br/>internal/tui/update.go:17-247"]
        View["View()<br/>internal/tui/view.go:63-108"]
    end
    
    subgraph "Model State Space"
        ModelStruct["Model struct<br/>internal/tui/model.go:152-234"]
        Store["*store.Store"]
        CurrentScreen["Screen (iota)<br/>internal/tui/model.go:30-43"]
        ScreenData["Screen-specific fields<br/>(SearchResults, CloudStatus, etc.)"]
    end
    
    subgraph "Screen Routing Space"
        ViewRouter["View() router<br/>switch m.Screen"]
        UpdateRouter["Update() switch<br/>internal/tui/update.go:18-39"]
        
        ViewDashboard["viewDashboard()<br/>internal/tui/view.go:112-178"]
        ViewSearch["viewSearch()"]
        ViewResults["viewSearchResults()"]
        ViewCloud["viewCloudConfig()<br/>internal/tui/view.go:191-217"]
        ViewSetup["viewSetup()"]
    end
    
    subgraph "Store Integration Space"
        LoadStats["loadStats()<br/>internal/tui/model.go:264"]
        SearchMemories["searchMemories()"]
        LoadRecent["loadRecentObservations()"]
        PingCloud["pingCloudServer()"]
    end
    
    Init --> LoadStats
    Init --> ModelStruct
    
    Update --> UpdateRouter
    UpdateRouter --> ViewDashboard
    UpdateRouter --> ViewSearch
    UpdateRouter --> ViewResults
    UpdateRouter --> ViewCloud
    UpdateRouter --> ViewSetup
    
    View --> ViewRouter
    ViewRouter --> ViewDashboard
    ViewRouter --> ViewSearch
    ViewRouter --> ViewResults
    ViewRouter --> ViewCloud
    ViewRouter --> ViewSetup
    
    ModelStruct --> Store
    ModelStruct --> CurrentScreen
    ModelStruct --> ScreenData
    
    Update --> LoadStats
    Update --> SearchMemories
    Update --> LoadRecent
    Update --> PingCloud
```
**Sources:** [internal/tui/model.go:152-268](), [internal/tui/update.go:17-39](), [internal/tui/view.go:63-108]()

---

## Model State Structure

The `Model` struct defined in [internal/tui/model.go:152-234]() serves as the single source of truth for all TUI state. It tracks active screen routing, navigation history, terminal window bounds, and domain data models.

| Field | Type | Purpose |
|-------|------|---------|
| `store` | `*store.Store` | Database connection reference for querying observations, sessions, and stats [internal/tui/model.go:153]() |
| `Screen` | `Screen` | Current active screen enum (`ScreenDashboard`, `ScreenSearch`, etc.) [internal/tui/model.go:155]() |
| `PrevScreen` | `Screen` | Previous screen stored for back-navigation on escape keys [internal/tui/model.go:156]() |
| `Width`, `Height` | `int` | Current terminal window dimensions updated via `tea.WindowSizeMsg` [internal/tui/model.go:157-158]() |
| `Cursor`, `Scroll` | `int` | List navigation indices and viewport scroll offsets [internal/tui/model.go:159-160]() |
| `Stats` | `*store.Stats` | Dashboard aggregate metrics (session count, observation count, projects) [internal/tui/model.go:170]() |
| `SearchInput` | `textinput.Model` | Bubbletea text input component managing search queries [internal/tui/model.go:173]() |
| `SearchResults` | `[]store.SearchResult` | Active FTS5 search match collection [internal/tui/model.go:175]() |
| `CloudConfigInput` | `textinput.Model` | Text input component for configuring remote cloud server URLs [internal/tui/model.go:212]() |
| `CloudStatusHealth` | `string` | Connection status string (`reachable`, `unauthorized`, `unreachable`) [internal/tui/model.go:223]() |
| `CloudEnrollmentItems` | `[]cloudEnrollmentItem` | Project synchronization enrollment status list [internal/tui/model.go:231]() |
| `CopyFeedback` | `string` | Temporary clipboard copy notification banner (`✓ Copied!`) [internal/tui/model.go:197]() |

**Sources:** [internal/tui/model.go:152-234]()

---

## Screen Navigation Map

The TUI defines 13 distinct screens using an `iota` enum in [internal/tui/model.go:30-43](). Navigation flows hierarchically from the dashboard to specialized search, observation details, timeline inspectors, setup wizards, and cloud management views.

Title: TUI Screen Transitions
```mermaid
graph TB
    Dashboard["ScreenDashboard<br/>internal/tui/model.go:30"]
    Search["ScreenSearch<br/>internal/tui/model.go:31"]
    SearchResults["ScreenSearchResults<br/>internal/tui/model.go:32"]
    ObsDetail["ScreenObservationDetail<br/>internal/tui/model.go:34"]
    CloudSettings["ScreenCloudSettings<br/>internal/tui/model.go:39"]
    CloudConfig["ScreenCloudConfig<br/>internal/tui/model.go:40"]
    CloudStatus["ScreenCloudStatus<br/>internal/tui/model.go:41"]
    CloudEnroll["ScreenCloudEnrollment<br/>internal/tui/model.go:42"]
    Setup["ScreenSetup<br/>internal/tui/model.go:38"]
    
    Dashboard -->|"s or / key"| Search
    Dashboard -->|"menu selection"| CloudSettings
    Dashboard -->|"menu selection"| Setup
    
    Search -->|"enter key"| SearchResults
    SearchResults -->|"enter key"| ObsDetail
    
    CloudSettings -->|"menu selection"| CloudConfig
    CloudSettings -->|"menu selection"| CloudStatus
    CloudSettings -->|"menu selection"| CloudEnroll
    
    ObsDetail -->|"esc key"| PrevScreen["m.PrevScreen"]
    CloudConfig -->|"esc key"| CloudSettings
    CloudStatus -->|"esc key"| CloudSettings
```
**Sources:** [internal/tui/model.go:30-43](), [internal/tui/update.go:26-39]()

---

## Update and Message Handling

The `Update()` method in [internal/tui/update.go:17-247]() processes incoming Bubbletea messages via a type switch. User keystrokes are delegated to screen-specific key handlers, while asynchronous background commands (database queries, network health checks) return custom message types that update the `Model` state.

Title: Message to State Transition Mapping
```mermaid
graph TB
    UpdateFunc["Update(msg tea.Msg)<br/>internal/tui/update.go:17-247"]
    
    subgraph "Custom Message Space"
        StatsLoaded["statsLoadedMsg<br/>internal/tui/model.go:66-69"]
        SearchResultsMsg["searchResultsMsg<br/>internal/tui/model.go:71-75"]
        CloudPing["cloudPingMsg<br/>internal/tui/model.go:119-125"]
        CloudEnrollMsg["cloudEnrollmentLoadedMsg<br/>internal/tui/model.go:141-144"]
    end
    
    subgraph "Key Handler Space"
        SearchKeys["handleSearchInputKeys()<br/>internal/tui/update.go:32"]
        CloudKeys["handleCloudConfigInputKeys()<br/>internal/tui/update.go:35"]
        GlobalKeys["handleKeyPress()<br/>internal/tui/update.go:38"]
    end
    
    subgraph "State Mutation Space"
        UpdateModel["m.Stats = msg.stats"]
        ChangeScreen["m.Screen = ScreenSearchResults"]
        UpdateHealth["m.CloudStatusHealth = msg.status"]
    end

    UpdateFunc --> StatsLoaded
    UpdateFunc --> SearchResultsMsg
    UpdateFunc --> CloudPing
    UpdateFunc --> SearchKeys
    
    StatsLoaded --> UpdateModel
    SearchResultsMsg --> ChangeScreen
    CloudPing --> UpdateHealth
```
**Sources:** [internal/tui/model.go:66-149](), [internal/tui/update.go:17-247]()

---

## Dashboard and Visual Rendering

The main dashboard is rendered by `viewDashboard()` at [internal/tui/view.go:112-178](). It features an ASCII elephant banner generated by `renderLogo()` [internal/tui/view.go:17-59]() combined with statistical summary cards and interactive menu selections.

### Dashboard Component Breakdown

| Component | Rendering Function | Data Source |
|-----------|-------------------|-------------|
| ASCII Logo & Tagline | `renderLogo()` [internal/tui/view.go:17-59]() | Version string [internal/tui/view.go:17]() |
| Stats Card Container | `statCardStyle.Render()` [internal/tui/view.go:142]() | `m.Stats` (TotalSessions, TotalObservations, TotalPrompts) [internal/tui/view.go:130-141]() |
| Project List Preview | `listItemStyle.Render()` [internal/tui/view.go:154]() | `m.Stats.Projects` (capped at 5 items with overflow counter) [internal/tui/view.go:145-162]() |
| Menu Options | `renderMenu()` [internal/tui/view.go:172]() | `dashboardMenuItems` constant list |

**Sources:** [internal/tui/view.go:17-59](), [internal/tui/view.go:112-178]()

---

## Cloud Synchronization Interface

The TUI provides dedicated screens for configuring and inspecting Engram Cloud synchronization parameters, server reachability, and project enrollment.

### Cloud Configuration and Status Flow
*   **Configuration (`ScreenCloudConfig`)**: Allows entering and persisting remote server URLs through a focused text input [internal/tui/view.go:191-217]().
*   **Health Checks (`ScreenCloudStatus`)**: Asynchronously pings the configured cloud server endpoint to verify reachability and HTTP status [internal/tui/update.go:163-182]().
*   **Project Enrollment (`ScreenCloudEnrollment`)**: Enables filtering which local projects participate in cloud synchronization via `loadCloudEnrollmentCmd` [internal/tui/update.go:184-208]().

**Sources:** [internal/tui/view.go:180-217](), [internal/tui/update.go:150-208]()

---

## Clipboard Support (OSC 52)

Engram supports copying observation titles and content to the system clipboard using the OSC 52 terminal escape sequence. This enables clipboard sharing over SSH sessions without requiring X11 forwarding or local graphical server integration.

The escape sequence generation is handled by `osc52Sequence()` [internal/tui/clipboard.go:28-31](). When a user presses `c` while viewing an observation list item, `copyToClipboard()` emits a Bubbletea command returning the sequence [internal/tui/clipboard.go:35-39](). Visual feedback (`✓ Copied!`) is displayed on the screen for 2 seconds [internal/tui/clipboard.go:42-46]().

**Sources:** [internal/tui/clipboard.go:1-46]()

---

## Styling System

The TUI utilizes the `lipgloss` styling framework to maintain a cohesive "Engram Elephant" dark theme color palette across all view components [internal/tui/styles.go:5-21]().

| Palette Variable | Hex Code | Primary UI Role |
|------------------|----------|-----------------|
| `colorBase` | `#191724` | Deep background fill for application frame [internal/tui/styles.go:8]() |
| `colorLavender` | `#c4a7e7` | Primary brand purple for active borders and selected menus [internal/tui/styles.go:13]() |
| `colorGreen` | `#9ccfd8` | Success badges and numeric stat callouts [internal/tui/styles.go:14]() |
| `colorPeach` | `#f6c177` | Observation type badges (`bugfix`, `decision`) [internal/tui/styles.go:15]() |
| `colorRed` | `#eb6f92` | Error banners and failure notifications [internal/tui/styles.go:16]() |

**Sources:** [internal/tui/styles.go:5-21]()

---

# Page: Obsidian Integration

# Obsidian Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [SECURITY.md](SECURITY.md)
- [cmd/engram/obsidian_limit_preflight_test.go](cmd/engram/obsidian_limit_preflight_test.go)
- [cmd/engram/obsidian_limit_test.go](cmd/engram/obsidian_limit_test.go)
- [docs/beta/obsidian-brain.md](docs/beta/obsidian-brain.md)
- [internal/obsidian/exporter.go](internal/obsidian/exporter.go)
- [internal/obsidian/exporter_test.go](internal/obsidian/exporter_test.go)
- [internal/obsidian/scoped_topic_hubs_test.go](internal/obsidian/scoped_topic_hubs_test.go)
- [internal/obsidian/testhelpers_test.go](internal/obsidian/testhelpers_test.go)
- [plugin/obsidian/package-lock.json](plugin/obsidian/package-lock.json)
- [plugin/obsidian/package.json](plugin/obsidian/package.json)
- [plugin/obsidian/src/main.ts](plugin/obsidian/src/main.ts)
- [plugin/obsidian/src/sync.ts](plugin/obsidian/src/sync.ts)
- [plugin/obsidian/test/sync.test.mjs](plugin/obsidian/test/sync.test.mjs)

</details>



The Obsidian Integration (also known as **Obsidian Brain**) transforms Engram's persistent memory into an interactive, visual knowledge graph. By exporting observations as Markdown notes with YAML frontmatter and wikilinks, or by synchronizing via the `engram-brain` TypeScript plugin against the HTTP API, Engram enables users to navigate their AI agent's cognitive map using Obsidian's native Graph View [docs/beta/obsidian-brain.md:7-23]().

---

## 1. Overview & Architecture

The integration operates across two distinct ingestion surfaces:
1. **CLI Exporter (`engram obsidian-export`)**: A local Go engine reading directly from `internal/store` to mirror observations into a designated vault directory [docs/beta/obsidian-brain.md:30-38](), [internal/obsidian/exporter.go:28-41]().
2. **Obsidian Plugin (`engram-brain`)**: A TypeScript community plugin (`plugin/obsidian/src/main.ts`) that pulls snapshots from the Engram HTTP API (`/export`) and manages vault state [plugin/obsidian/src/main.ts:12-14](), [plugin/obsidian/src/sync.ts:48-90]().

### Data Flow Architecture

**System Data Flow: Store to Vault**
```mermaid
graph TD
    subgraph "Code Entity Space"
        DB[("SQLite engram.db")]
        Store["internal/store.Store"]
        Exporter["internal/obsidian.Exporter"]
        Watcher["internal/obsidian.Watcher"]
        Vault[("Obsidian Vault Files")]
    end

    subgraph "Natural Language Space"
        Memories["Agent Observations"]
        Graph["Obsidian Graph View"]
    end

    DB -->|Read| Store
    Store -->|Export data| Exporter
    Watcher -->|Trigger periodic sync| Exporter
    Exporter -->|Render markdown| Vault
    Vault -->|Index wikilinks| Graph
    Memories -.->|Persisted by agent| DB
```
Sources: [docs/beta/obsidian-brain.md:46-60](), [internal/obsidian/exporter.go:28-41]()

---

## 2. CLI Exporter and Sync Protocol (`obsidian-export`)

The `obsidian-export` command reads from the underlying store and writes files exclusively within the `{vault}/engram/` namespace [docs/beta/obsidian-brain.md:56-64](). 

### Configuration (`ExportConfig`)
The exporter is controlled by `ExportConfig` [internal/obsidian/exporter.go:16-24]():

| Flag / Setting | Struct Field | Description |
| :--- | :--- | :--- |
| `--vault <path>` | `VaultPath` | **Required**: Path to the Obsidian vault root. |
| `--project <name>`| `Project` | Optional: Filter export to a single project. |
| `--org <name>` | `Org` | Optional: Filter export to a single organization [internal/obsidian/exporter.go:19-19](). |
| `--since <date>` | `Since` | Optional: Export only observations updated after this timestamp [internal/obsidian/exporter.go:21-21](). |
| `--force` | `Force` | Ignore state file and perform a full re-export [internal/obsidian/exporter.go:22-22](). |
| `--graph-config` | `GraphConfig` | Controls `graph.json` generation (`preserve`, `force`, `skip`) [internal/obsidian/exporter.go:23-23](). |

To prevent path traversal vulnerabilities when generating file paths, component names are sanitized via `sanitizePathComponent()` [internal/obsidian/exporter.go:48-72]().

Sources: [docs/beta/obsidian-brain.md:153-159](), [internal/obsidian/exporter.go:16-72]()

---

## 3. Technical Implementation: Observation Transformation & Hubs

Observations are translated into standalone Markdown files containing YAML frontmatter, the primary content body, and structural wikilinks [docs/beta/obsidian-brain.md:98-131]().

**Entity Mapping: Observation to Markdown**
```mermaid
classDiagram
    class Observation {
        +int64 ID
        +string Type
        +string Title
        +string Content
        +string SessionID
        +string* TopicKey
    }
    class MarkdownFile {
        +YAML_Frontmatter
        +H1_Title
        +Body_Content
        +Wikilinks_Footer
    }
    class Exporter {
        +Export() *ExportResult
        +matchesFilters(Observation) bool
    }
    Exporter --> Observation : "Reads"
    Observation --> MarkdownFile : "Transforms via obsidian package"
```
Sources: [docs/beta/obsidian-brain.md:98-131](), [internal/obsidian/exporter.go:34-41](), [internal/obsidian/exporter.go:98-118]()

### Hub Notes
* **Session Hubs (`_sessions/`)**: One hub per session, containing backlinks to every observation captured during that work session [docs/beta/obsidian-brain.md:137-137]().
* **Topic Hubs (`_topics/`)**: One hub per `topic_key` prefix containing $\ge 2$ observations. Slashes in topic keys are normalized to `--` for filesystem safety [docs/beta/obsidian-brain.md:139-143]().

Sources: [docs/beta/obsidian-brain.md:133-144]()

---

## 4. Obsidian Community Plugin (`engram-brain`)

The TypeScript plugin (`plugin/obsidian`) enables synchronization directly inside Obsidian over HTTP [plugin/obsidian/package.json:2-5]().

### Core Plugin Classes and Functions
* **`EngramBrainPlugin` (`plugin/obsidian/src/main.ts`)**: Manages lifecycle hooks (`onload`, `onunload`), user settings, status bar rendering, and auto-sync intervals [plugin/obsidian/src/main.ts:12-203]().
* **`syncNow()` (`plugin/obsidian/src/sync.ts`)**: Fetches export payloads from `/export`, validates schema compatibility, computes content hashes, and performs vault create/modify operations [plugin/obsidian/src/sync.ts:48-90]().

```typescript
// Example status bar success formatting in plugin/obsidian/src/main.ts
private setStatusBarSuccess(count: number) {
    const timeStr = this.settings.lastSyncAt
        ? formatRelative(new Date(this.settings.lastSyncAt))
        : "just now";
    this.setStatusBar(`Engram: ${count} notes · synced ${timeStr}`);
}
```

Sources: [plugin/obsidian/src/main.ts:12-203](), [plugin/obsidian/src/sync.ts:48-90]()

---

## 5. Graph Visualization Control

Engram bundles default layout configurations for Obsidian's graph view via `.obsidian/graph.json` [docs/beta/obsidian-brain.md:72-73]().

### Graph Configuration Modes
Managed through `WriteGraphConfig()` with three modes [docs/beta/obsidian-brain.md:34-34]():
* **`preserve`**: Writes the default configuration only if `graph.json` does not already exist.
* **`force`**: Overwrites existing configuration files with Engram's default topology.
* **`skip`**: Bypasses graph configuration writes entirely.

Sources: [docs/beta/obsidian-brain.md:34-38](), [internal/obsidian/exporter.go:23-23]()

---

# Page: Agent Integration

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- [docs/RELEASE-POLICY.md](docs/RELEASE-POLICY.md)
- [docs/SESSION-OWNED-RELEASE-PAIR.md](docs/SESSION-OWNED-RELEASE-PAIR.md)
- [internal/setup/pi_install.go](internal/setup/pi_install.go)
- [internal/setup/pi_install_boundary_test.go](internal/setup/pi_install_boundary_test.go)
- [internal/setup/pi_release_preparation_test.go](internal/setup/pi_release_preparation_test.go)
- [internal/setup/setup.go](internal/setup/setup.go)
- [internal/setup/setup_test.go](internal/setup/setup_test.go)
- [plugin/pi/cli.js](plugin/pi/cli.js)
- [plugin/pi/package-lock.json](plugin/pi/package-lock.json)
- [plugin/pi/package.json](plugin/pi/package.json)
- [plugin/pi/test/package-contract.test.mjs](plugin/pi/test/package-contract.test.mjs)

</details>



## Purpose and scope

Engram integrates with coding agents through agent-specific plugins and configuration, native Pi tools, or the generic MCP interface. This page maps those integration styles and points to the detailed guides; it does not document individual hooks or tool parameters. For details on protocol behavior, see [Memory Protocol](#2.2). For the MCP server, see [MCP Server (Agent Interface)](#3.2).

Sources: [docs/AGENT-SETUP.md:5-15](), [internal/setup/setup.go:1-14]()

---

## Integration overview

`engram setup <agent>` installs or configures supported integrations. Most integrations register Engram as an MCP server; Pi instead uses native `mem_*` tools. Setup is designed to preserve unrelated configuration, and cloud enrollment remains a separate, manual CLI workflow. For installation and agent-specific setup details, see [Installation and Setup](#4.1).

| Integration style | Examples | High-level role | Details |
|---|---|---|---|
| Agent plugin | OpenCode, Claude Code | Connects agent lifecycle or plugin features to Engram | [OpenCode Plugin](#4.2), [Claude Code Integration](#4.3) |
| Config-based | Gemini CLI, Codex | Registers MCP and supplies agent-specific instructions or hooks | [Gemini CLI and Codex](#4.4) |
| Generic MCP | Other MCP-compatible clients | Connects through the `engram mcp` stdio server | [Generic MCP-Compatible Agents](#4.5) |
| Native agent package | Pi | Uses Pi-native `mem_*` tools rather than Engram MCP registration | [Pi Agent Plugin](#4.6) |

Sources: [docs/AGENT-SETUP.md:5-15](), [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14]()

### Agent names map to setup and runtime entities

This diagram connects user-facing agent names to setup entry points and the integration entities named in the codebase.

**Agent setup paths**

```mermaid
flowchart LR
    User["Agent user"] --> Setup["engram setup"]
    Setup --> OpenCode["opencode"]
    Setup --> Claude["claude-code"]
    Setup --> Gemini["gemini-cli"]
    Setup --> Codex["codex"]
    Setup --> Pi["pi"]
    OpenCode --> Plugin["plugin/opencode/engram.ts"]
    Claude --> Marketplace["Gentleman-Programming/engram"]
    Gemini --> Settings["~/.gemini/settings.json"]
    Codex --> Config["~/.codex/config.toml"]
    Pi --> Package["gentle-engram"]
    Pi --> NativeTools["mem_* tools"]
```

Sources: [docs/AGENT-SETUP.md:17-35](), [internal/setup/setup.go:1-14](), [internal/setup/setup.go:92-109]()

---

## Setup and configuration ownership

Setup uses different configuration owners depending on the agent. OpenCode, Gemini CLI, and Codex receive MCP configuration through their agent config; Claude Code setup delegates plugin and user-scope MCP registration to the Claude CLI. Pi setup installs the `gentle-engram` package and does not create or modify `mcpServers.engram`. If that key already exists in Pi’s `mcp.json`, setup warns that native-only writes are not guaranteed until the key is manually removed. For supported agents, setup behavior, and manual configuration, see [Installation and Setup](#4.1).

Setup installs integrations only; it does not automatically run `engram cloud config`, `engram cloud enroll`, or `engram cloud upgrade`. For the Pi extension’s behavior and transport, see [Pi Agent Plugin](#4.6).

Sources: [docs/AGENT-SETUP.md:7-15](), [internal/setup/setup.go:1-14](), [plugin/pi/cli.js:25-33](), [plugin/pi/cli.js:87-105]()

---

## Protocol delivery and enforcement

The Memory Protocol is supplied to agents through host-specific mechanisms. The setup package defines shared protocol instructions, while integrations determine how those instructions reach an agent. The protocol directs agents to use the tools exposed by their host; tool discovery and naming are host-dependent rather than universal. For protocol rules and adapter-specific delivery, see [Memory Protocol](#2.2) and the relevant integration guide.

**Protocol instructions connect agent behavior to tool identifiers**

```mermaid
flowchart LR
    Instructions["memoryProtocolMarkdown"] --> Host["Agent host"]
    Host --> Discovery["Host-specific tool discovery"]
    Discovery --> Save["mem_save"]
    Discovery --> Search["mem_search"]
    Discovery --> Context["mem_context"]
    Discovery --> Summary["mem_session_summary"]
    Setup["engram setup"] --> Instructions
```

Sources: [internal/setup/setup.go:153-164]()

---

## Agent runtime paths

The integrations converge on Engram memory operations, but use different runtime paths. MCP-compatible agents can connect to `engram mcp`; Pi’s package exposes native memory tools and has its own setup utility. For MCP profiles and lifecycle, see [MCP Server (Agent Interface)](#3.2). For tool names and parameters, see [Memory Tools Reference](#4.7).

**Agent-facing interfaces and code entities**

```mermaid
flowchart LR
    Generic["MCP-compatible agent"] --> MCP["engram mcp"]
    MCP --> AgentTools["--tools=agent"]
    Gemini["Gemini CLI"] --> GeminiSetup["injectGeminiMCP"]
    Codex["Codex"] --> CodexSetup["injectCodexMCP"]
    OpenCode["OpenCode"] --> OpenCodePlugin["plugin/opencode/engram.ts"]
    Pi["Pi agent"] --> Extension["plugin/pi/index.ts"]
    Pi --> PiCLI["pi-engram"]
    Pi --> Native["mem_* tools"]
```

Sources: [internal/setup/setup.go:1-14](), [internal/setup/setup.go:139-151](), [plugin/pi/package.json:14-18](), [plugin/pi/package.json:40-45]()

---

## Supported integration guides

The child pages provide the operational details for each integration area:

- [Installation and Setup](#4.1) — `engram setup`, supported agent registrations, and setup behavior.
- [OpenCode Plugin](#4.2) — OpenCode plugin and its runtime integration.
- [Claude Code Integration](#4.3) — Marketplace installation, hooks, and skills.
- [Gemini CLI and Codex](#4.4) — Configuration-based integrations and Codex hook dispatch.
- [Generic MCP-Compatible Agents](#4.5) — Connecting an MCP client to `engram mcp`.
- [Pi Agent Plugin](#4.6) — Pi extension, native tools, and `pi-engram`.
- [Memory Tools Reference](#4.7) — MCP and native `mem_*` tool reference.
- [Agent and Runtime Contracts](#4.8) — Versioned agent/runtime contracts and adapter qualification.

Sources: [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14](), [plugin/pi/package.json:14-18](), [plugin/pi/package.json:40-58]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/doctor_empty_mcp_test.go](cmd/engram/doctor_empty_mcp_test.go)
- [cmd/engram/setup_protocol_test.go](cmd/engram/setup_protocol_test.go)
- [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- [docs/RELEASE-POLICY.md](docs/RELEASE-POLICY.md)
- [docs/SESSION-OWNED-RELEASE-PAIR.md](docs/SESSION-OWNED-RELEASE-PAIR.md)
- [internal/setup/agents.go](internal/setup/agents.go)
- [internal/setup/pi_install.go](internal/setup/pi_install.go)
- [internal/setup/pi_install_boundary_test.go](internal/setup/pi_install_boundary_test.go)
- [internal/setup/pi_release_preparation_test.go](internal/setup/pi_release_preparation_test.go)
- [internal/setup/registry.go](internal/setup/registry.go)
- [internal/setup/registry_test.go](internal/setup/registry_test.go)
- [internal/setup/setup.go](internal/setup/setup.go)
- [internal/setup/setup_test.go](internal/setup/setup_test.go)
- [plugin/pi/cli.js](plugin/pi/cli.js)
- [plugin/pi/package-lock.json](plugin/pi/package-lock.json)
- [plugin/pi/package.json](plugin/pi/package.json)
- [plugin/pi/test/package-contract.test.mjs](plugin/pi/test/package-contract.test.mjs)

</details>



## Purpose and scope

This page covers the purpose and limits of `engram setup`, how the setup package represents supported agents, and the installation patterns used by the supplied adapters. Setup installs MCP or plugin integrations and agent-facing Memory Protocol instructions; it does **not** automate cloud configuration, enrollment, or upgrades. [docs/AGENT-SETUP.md:5-13]()

**Sources:** [docs/AGENT-SETUP.md:5-13]()

## Overview

`internal/setup` handles agent integration installation. Its documented patterns include copying the embedded OpenCode plugin, invoking the Claude Code CLI, injecting MCP configuration for Gemini CLI and Codex, and installing the Pi package. The agent registry also includes declarative adapters that describe MCP configuration and instruction-file locations for the generic installation machinery. [internal/setup/setup.go:1-14]()[internal/setup/agents.go:9-16]()

Setup integrations have different owners and behaviors. Most entries configure an MCP server, while Pi uses native memory tools and does not register Engram MCP. Claude Code is an exception to direct config writes: its CLI owns user-scope MCP registration. [docs/AGENT-SETUP.md:37-41]()

| Agent or adapter | Setup mechanism | Configuration or follow-up |
|---|---|---|
| `opencode` | Bespoke installer; embedded TypeScript plugin and MCP registration | Plugin file and `opencode.json` configuration [internal/setup/setup.go:1-7]() |
| `pi` | Bespoke installer for the `gentle-engram` package | Native memory tools; restart Pi and verify with `pi list` [internal/setup/agents.go:25-32]()[docs/AGENT-SETUP.md:37-41]() |
| `claude-code` | Claude CLI plugin installation and user-scope MCP registration | Claude plugin system owns the install [internal/setup/setup.go:8-10]()[internal/setup/agents.go:35-38]() |
| `gemini-cli` | Bespoke MCP and prompt installation | Restart and verify settings, system prompt, and environment file [internal/setup/agents.go:41-50]() |
| `codex` | Bespoke MCP, instruction-file, and plugin installation | Restart and verify MCP config and plugin [internal/setup/agents.go:52-62]() |
| `antigravity-cli` | Declarative MCP config and marker-managed protocol instructions | Shared Gemini config and `GEMINI.md` [internal/setup/agents.go:65-77]() |
| `windsurf` | Declarative MCP config and marker-managed protocol instructions | MCP config and `global_rules.md` [internal/setup/agents.go:79-91]() |
| `qwen` | Declarative MCP config and marker-managed protocol instructions | `settings.json` and `QWEN.md` [internal/setup/agents.go:93-105]() |
| `kiro` | Declarative MCP config and marker-managed protocol instructions | MCP config and steering file [internal/setup/agents.go:107-119]() |
| `cursor` | Declarative MCP config and whole-file protocol instructions | User must copy the protocol file into Cursor User Rules [internal/setup/agents.go:121-135]() |
| `vscode-copilot` | Declarative MCP config and whole-file instruction file | User-scope `mcp.json` and Copilot instructions file [internal/setup/agents.go:137-149]() |
| `kilocode` | Declarative MCP config and marker-managed protocol instructions | `opencode.json` and `AGENTS.md` [internal/setup/agents.go:151-163]() |
| `kimi` | Declarative MCP config and marker-managed protocol instructions | Included in the declarative adapter registry [internal/setup/agents.go:164-167]() |

**Sources:** [internal/setup/setup.go:1-14](), [internal/setup/agents.go:9-16](), [internal/setup/agents.go:25-167](), [docs/AGENT-SETUP.md:37-41]()

## Installation Command

Use `engram setup <agent>` to configure a supported integration. The documented quick reference includes `claude-code`, `pi`, `opencode`, `gemini-cli`, `codex`, `antigravity-cli`, `windsurf`, `qwen`, `kiro`, `cursor`, `vscode-copilot`, `kilocode`, `kimi`, and `commandcode`. A generic MCP-compatible client can instead connect to `engram mcp`. [docs/AGENT-SETUP.md:17-35]()

Setup preserves unrelated MCP server entries, and repeated setup is intended to be idempotent. If a generic client retains an absolute Engram executable path after the binary is moved or replaced, the documented recovery is to run `engram doctor` and then rerun setup for that agent. Pi is an exception: its Engram MCP entry is user-owned and must be updated manually. [docs/AGENT-SETUP.md:15]()

Cloud bootstrap is deliberately outside this command’s scope: setup does not run `engram cloud config`, `engram cloud enroll`, or `engram cloud upgrade`. Cloud onboarding remains CLI-first. [docs/AGENT-SETUP.md:7-13]()

### Binary resolution

The setup package defines seams for resolving the current executable, user home, and commands. Its package documentation says the OpenCode installer uses a resolved absolute binary path in MCP configuration and patches the embedded plugin’s `ENGRAM_BIN` as a fallback; the Codex installer likewise resolves its command before writing setup state. [internal/setup/setup.go:1-7]()[internal/setup/setup.go:35-45]()[internal/setup/setup.go:146-151]()

**Sources:** [docs/AGENT-SETUP.md:7-15](), [docs/AGENT-SETUP.md:17-35](), [internal/setup/setup.go:1-7](), [internal/setup/setup.go:35-45](), [internal/setup/setup.go:146-151]()

## Installation Workflows

### Diagram: Setup Registry and Installation Surfaces

This diagram connects user-facing setup names to the registry entities and installation surfaces described in the code. [internal/setup/agents.go:9-16]()[internal/setup/agents.go:17-77]()[internal/setup/agents.go:79-167]()

```mermaid
graph TD
    Setup["engram setup agent"]
    Registry["agentAdapters"]
    Bespoke["custom installer"]
    Declarative["mcpPath mcpFormat instructions"]
    OpenCode["opencode installOpenCode"]
    Pi["pi installPi"]
    Claude["claude-code installClaudeCode"]
    Gemini["gemini-cli installGeminiCLI"]
    Codex["codex installCodex"]
    Generic["injectMCP writeInstruction machinery"]
    PiNative["gentle-engram Pi-native mem_* tools"]
    Protocol["memoryProtocolMarkdown"]

    Setup --> Registry
    Registry --> Bespoke
    Registry --> Declarative
    Bespoke --> OpenCode
    Bespoke --> Pi
    Bespoke --> Claude
    Bespoke --> Gemini
    Bespoke --> Codex
    Declarative --> Generic
    Pi --> PiNative
    Declarative --> Protocol
```

**Sources:** [internal/setup/agents.go:9-16](), [internal/setup/agents.go:17-77](), [internal/setup/agents.go:79-167]()

### Registry model

`agentAdapters` returns the registry in display order. Its comment distinguishes agents with bespoke installation needs, represented by `custom`, from declarative agents, which specify MCP configuration and instruction surfaces for generic injection and instruction-writing machinery. [internal/setup/agents.go:9-16]()

The registry entries show both patterns. For example, `opencode` has `custom: installOpenCode`, while `windsurf` declares `mcpPath`, `mcpFormat`, and an instruction surface. The latter uses `markerBlock` for its Memory Protocol instructions. [internal/setup/agents.go:17-23]()[internal/setup/agents.go:79-91]()

**Sources:** [internal/setup/agents.go:9-16](), [internal/setup/agents.go:17-23](), [internal/setup/agents.go:79-91]()

### OpenCode installation

OpenCode is a bespoke adapter. The setup package documentation describes copying an embedded plugin into the OpenCode plugin directory, patching `ENGRAM_BIN` with an absolute path as a fallback, and injecting MCP registration into `opencode.json`. The plugin is embedded from `plugins/opencode/*` in `openCodeFS`. [internal/setup/setup.go:1-7]()[internal/setup/setup.go:73-74]()

The registry associates the `opencode` slug with `installOpenCode` and the OpenCode plugin directory. [internal/setup/agents.go:17-23]()

**Sources:** [internal/setup/setup.go:1-7](), [internal/setup/setup.go:73-74](), [internal/setup/agents.go:17-23]()

### Pi installation

Pi setup installs the `gentle-engram` package and uses Pi-native memory tools; it does not create or modify `mcpServers.engram`. The user-facing setup guide specifically warns that an existing `mcpServers.engram` entry can prevent a native-only guarantee; remove only that entry if native-only writes are required, preserving other MCP servers. [internal/setup/setup.go:11-14]()[docs/AGENT-SETUP.md:37-41]()[docs/AGENT-SETUP.md:57-67]()

The registry identifies Pi’s custom installer as `installPi` and recommends restarting Pi and verifying the package with `pi list`. [internal/setup/agents.go:25-32]()

**Sources:** [internal/setup/setup.go:11-14](), [docs/AGENT-SETUP.md:37-41](), [docs/AGENT-SETUP.md:57-67](), [internal/setup/agents.go:25-32]()

### Claude Code installation

Claude Code setup invokes `claude plugin marketplace add` and `claude plugin install`, then asks the Claude CLI to register a durable user-scope stdio MCP server using the resolved absolute Engram binary path. The registry identifies the installer as `installClaudeCode` and describes the plugin integration as including hooks, skills, and compaction recovery. [internal/setup/setup.go:8-10]()[internal/setup/agents.go:35-38]()

Setup derives the MCP tool permission names from the agent tool profile returned by `mcp.ResolveTools("agent")`. It sorts enabled tool names and generates allowlist entries for both `mcp__engram__` and the older plugin-scoped `mcp__plugin_engram_engram__` prefixes. [internal/setup/setup.go:111-137]()

**Sources:** [internal/setup/setup.go:8-10](), [internal/setup/setup.go:111-137](), [internal/setup/agents.go:35-38]()

### Gemini CLI and Codex installation

Gemini CLI setup injects MCP registration into `~/.gemini/settings.json`; its registry entry also describes system-prompt compaction recovery. The post-install guidance asks users to restart Gemini CLI and verify `settings.json`, `system.md`, and `.env`. [internal/setup/setup.go:11-12]()[internal/setup/agents.go:41-50]()

Codex setup injects MCP registration into `~/.codex/config.toml`; the registry also describes informational instruction files and a plugin with hooks. Its post-install guidance asks users to restart Codex, verify the `mcp_servers.engram` section, and check plugin installation. [internal/setup/setup.go:11-13]()[internal/setup/agents.go:52-62]()

**Sources:** [internal/setup/setup.go:11-13](), [internal/setup/agents.go:41-62]()

### Declarative adapter installation

Declarative adapters describe where MCP configuration belongs, which top-level configuration format to use, and where instructions should be written. Examples include `mcpServers` for Windsurf and Qwen, `servers` for VS Code Copilot, and `mcp` for Kilo Code. Their instruction surfaces may use marker-managed blocks or whole-file content. [internal/setup/agents.go:79-163]()

Some adapters require a manual follow-up because the host does not automatically consume the generated instruction file. Cursor setup, for example, instructs users to copy `~/.cursor/engram-memory-protocol.md` into Cursor’s User Rules. [internal/setup/agents.go:121-135]()

**Sources:** [internal/setup/agents.go:79-163](), [internal/setup/agents.go:121-135]()

## Memory Protocol Content

The setup package defines `memoryProtocolMarkdown` as the agent-facing Engram Persistent Memory protocol. The visible protocol text says agents must follow it without waiting for activation, and directs agents to use the Engram tools exposed by their host rather than assuming universal tool names or availability. [internal/setup/setup.go:153-164]()

### Diagram: Protocol Text to Agent Instruction Surfaces

This diagram connects the protocol’s code symbol to the instruction surfaces declared by registry entries. [internal/setup/setup.go:153-164]()[internal/setup/agents.go:65-77]()[internal/setup/agents.go:79-163]()

```mermaid
graph TD
    Protocol["memoryProtocolMarkdown"]
    Antigravity["antigravityContextPath"]
    Windsurf["windsurfRulesPath"]
    Qwen["qwenContextPath"]
    Kiro["kiroSteeringPath"]
    Cursor["cursorMemoryProtocolPath"]
    Kilo["kilocodeAgentsPath"]
    CommandCode["commandcodeAgentsPath"]
    Kimi["kimiAgentsPath"]
    Marker["markerBlock"]
    Whole["wholeFile"]

    Protocol --> Marker
    Protocol --> Whole
    Marker --> Antigravity
    Marker --> Windsurf
    Marker --> Qwen
    Marker --> Kiro
    Marker --> Kilo
    Marker --> CommandCode
    Marker --> Kimi
    Whole --> Cursor
```

**Sources:** [internal/setup/setup.go:153-164](), [internal/setup/agents.go:65-77](), [internal/setup/agents.go:79-163]()

### Protocol injection and preservation

Declarative registry entries associate instruction paths with a style such as `markerBlock` or `wholeFile`. For example, Windsurf uses a marker block in its rules file, while Cursor uses a whole-file protocol document. [internal/setup/agents.go:79-91]()[internal/setup/agents.go:121-135]()

The protocol’s visible text names logical tools such as `mem_save`, `mem_search`, `mem_context`, and `mem_session_summary`, while emphasizing that the host-specific registered names and actual availability determine how agents call them. [internal/setup/setup.go:153-164]()

**Sources:** [internal/setup/agents.go:79-91](), [internal/setup/agents.go:121-135](), [internal/setup/setup.go:153-164]()

## Platform Path Resolution

The setup package exposes runtime seams for OS detection, home-directory lookup, executable discovery, and command execution. Tests can replace these seams, including `runtimeGOOS`, `userHomeDir`, `lookPathFn`, and `osExecutable`. [internal/setup/setup.go:35-45]()[internal/setup/setup_test.go:41-71]()

The provided tests confirm that Gemini and Codex path resolution is exercised under Windows with an isolated profile. They validate that the resolved Gemini and Codex configuration and instruction paths remain inside that profile; the tests shown do not specify the full path-resolution implementation. [internal/setup/setup_test.go:121-159]()

| Setup concern | Code entity or evidence |
|---|---|
| OS and home lookup seams | `runtimeGOOS`, `userHomeDir` [internal/setup/setup.go:35-39]() |
| Executable and command seams | `osExecutable`, `runCommand`, `runCommandWithContext` [internal/setup/setup.go:38-45]() |
| Windows path isolation coverage | Gemini and Codex paths are checked against a disposable profile [internal/setup/setup_test.go:121-159]() |
| Agent-specific configuration paths | Registry entries reference functions such as `geminiConfigPath` and `codexConfigPath` [internal/setup/agents.go:41-55]() |

**Sources:** [internal/setup/setup.go:35-45](), [internal/setup/setup_test.go:41-71](), [internal/setup/setup_test.go:121-159](), [internal/setup/agents.go:41-55]()

## Troubleshooting

- **Moved or replaced Engram binary:** Run `engram doctor` to identify affected generic clients, then rerun `engram setup <agent>` to refresh their registration. Pi’s Engram MCP entry is user-owned and must be updated manually. [docs/AGENT-SETUP.md:15]()
- **Pi native-only setup:** Check whether Pi’s `mcp.json` already contains `mcpServers.engram`. If it does, remove only that key and reload Pi; other MCP server entries should be preserved. [docs/AGENT-SETUP.md:65-67]()
- **Claude Code slim protocol:** Slim mode is requested with `engram setup claude-code --protocol=slim`, but applies only to Claude Code and requires a supported clean tagged release and a sufficiently recent marketplace plugin. Setup warns when it cannot verify the plugin, and session-only `claude --plugin-dir ...` installs cannot be detected. [docs/AGENT-SETUP.md:45-55]()
- **Cloud onboarding:** Setup does not enroll or configure cloud services. Use the `engram cloud ...` commands manually. [docs/AGENT-SETUP.md:7-13]()
- **Post-install reload:** Agent-specific registry entries recommend restarting the relevant agent so its MCP configuration or plugin is reloaded. [internal/setup/agents.go:25-32]()[internal/setup/agents.go:41-62]()

**Sources:** [docs/AGENT-SETUP.md:7-15](), [docs/AGENT-SETUP.md:45-67](), [internal/setup/agents.go:25-32](), [internal/setup/agents.go:41-62]()

---

# Page: OpenCode Plugin

# OpenCode Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PLUGINS.md](docs/PLUGINS.md)
- [internal/mcp/activity.go](internal/mcp/activity.go)
- [internal/mcp/activity_test.go](internal/mcp/activity_test.go)
- [internal/setup/plugins/opencode/engram.ts](internal/setup/plugins/opencode/engram.ts)
- [plugin/opencode/engram.test.mjs](plugin/opencode/engram.test.mjs)
- [plugin/opencode/engram.test.mts](plugin/opencode/engram.test.mts)
- [plugin/opencode/engram.ts](plugin/opencode/engram.ts)
- [plugin/opencode/engram.v2.real-server.test.mjs](plugin/opencode/engram.v2.real-server.test.mjs)
- [plugin/opencode/engram.v2.test.mjs](plugin/opencode/engram.v2.test.mjs)

</details>



## Purpose and scope

The OpenCode integration is a TypeScript plugin that connects OpenCode’s event system to Engram’s local HTTP server. The plugin handles adapter-side session and event workflows; the Go binary handles persistence. OpenCode can also register Engram’s MCP tools, which the agent uses for explicit memory operations. [plugin/opencode/engram.ts:1-13]()[docs/PLUGINS.md:62-74]()

This page covers the plugin’s documented scope, configuration visible in the adapter, its memory instructions, and the responsibilities established by the provided sources. The plugin is not documented here as an automated cloud setup mechanism: cloud configuration, authentication, enrollment, and upgrades remain CLI-driven. [docs/PLUGINS.md:5-7]()

Sources: [plugin/opencode/engram.ts:1-13](), [docs/PLUGINS.md:5-7](), [docs/PLUGINS.md:62-74]()

---

## Architecture Overview

The adapter describes its data flow as OpenCode events passing through `engram.ts` to HTTP requests handled by `engram serve`; persistence is handled by the Go binary. The plugin’s instructions also refer to Engram MCP tools by their logical names, with OpenCode qualifying registered names—for example, `engram_mem_save`. [plugin/opencode/engram.ts:1-13]()[plugin/opencode/engram.ts:67-83]()

**OpenCode event and memory-tool paths**

```mermaid
flowchart LR
    OpenCode["OpenCode event system"] --> Plugin["plugin/opencode/engram.ts"]
    Plugin --> HTTP["Engram local HTTP server"]
    HTTP --> Go["Engram Go binary"]
    Go --> Persist["Persistence"]
    Agent["OpenCode agent"] --> MCP["Engram MCP tools"]
    MCP --> Go
```

Sources: [plugin/opencode/engram.ts:1-13](), [plugin/opencode/engram.ts:67-83]()

**Natural-language responsibilities mapped to plugin entities**

```mermaid
flowchart TB
    Events["OpenCode events"] --> Adapter["engram.ts plugin adapter"]
    Adapter --> Lifecycle["session hierarchy resolution"]
    Lifecycle --> Ensure["ensureSession()"]
    Ensure --> Writes["session-attributed writes"]
    Writes --> Server["engram serve"]
    Server --> Persistence["Go-owned persistence"]
    Agent["Agent memory workflow"] --> Instructions["MEMORY_INSTRUCTIONS"]
    Instructions --> ToolNames["mem_save and mem_search"]
    ToolNames --> MCPNames["engram_mem_save and other qualified names"]
```

Sources: [plugin/opencode/engram.ts:1-13](), [plugin/opencode/engram.ts:67-83]()

The plugin’s own tool-name sets distinguish Engram tools from other tool calls and identify a subset of session-attributed write tools. `canonicalEngramToolName()` lowercases a tool ID and removes the `engram_` prefix when present. [plugin/opencode/engram.ts:33-62]()

Sources: [plugin/opencode/engram.ts:33-62]()

---

## Installation and Configuration

The documented recommended installation command is `engram setup opencode`. The plugin can also be installed manually by copying `plugin/opencode/engram.ts` into OpenCode’s plugin directory. The documentation says the plugin automatically starts the HTTP server if it is not already running. [docs/PLUGINS.md:62-74]()

Sources: [docs/PLUGINS.md:62-74]()

### Path Resolution and File Deployment

The adapter reads `ENGRAM_PORT`, `ENGRAM_URL`, and `ENGRAM_BIN` from the environment. Blank or whitespace-only values are treated as unset by `optionalEnvironmentValue()`. The default port is `7437`; absent a configured URL, the adapter constructs `http://127.0.0.1:<port>`. The binary defaults to `engram` when `ENGRAM_BIN` is not set. [plugin/opencode/engram.ts:20-31]()

| Setting | Adapter behavior |
|---|---|
| `ENGRAM_PORT` | Parsed as an integer; defaults to `7437`. |
| `ENGRAM_URL` | Used when nonblank; otherwise the adapter builds a loopback URL from the port. |
| `ENGRAM_BIN` | Used when nonblank; otherwise the binary name is `engram`. |

Sources: [plugin/opencode/engram.ts:20-31]()

### MCP Server Registration

The plugin documentation describes OpenCode coverage as a TypeScript plugin plus MCP registration through `engram setup opencode`. The provided adapter instructions note that OpenCode may qualify registered MCP tool names, so the agent should call the names actually exposed by OpenCode rather than assuming the unqualified logical names. [docs/PLUGINS.md:16-23]()[plugin/opencode/engram.ts:72-83]()

Sources: [docs/PLUGINS.md:16-23](), [plugin/opencode/engram.ts:72-83]()

---

## Plugin Lifecycle and Session Resilience

The adapter’s header documents a session-resilience strategy: resolve OpenCode’s persisted session hierarchy before attributed writes, then use `ensureSession()` so plugin reloads and reconnects remain safe even if a `session.created` event is not replayed. The provided source excerpt establishes this design and names `ensureSession()`, but does not show its implementation. [plugin/opencode/engram.ts:10-13]()

OpenCode and Engram lifecycle responsibilities are separate from the agent’s summary operation. The injected instructions state that a `mem_session_summary` records a summary but does not end the session; the OpenCode adapter owns lifecycle registration and closure. [plugin/opencode/engram.ts:131-136]()

**Session-resilience mapping**

```mermaid
flowchart LR
    Reload["Plugin reload or reconnect"] --> Hierarchy["OpenCode persisted session hierarchy"]
    Event["session.created event may not replay"] --> Ensure["ensureSession()"]
    Hierarchy --> Ensure
    Ensure --> Writes["Session-attributed writes"]
    Summary["mem_session_summary"] --> Saved["Summary persistence"]
    Saved -.->|"does not end session"| Lifecycle["Adapter-owned lifecycle closure"]
```

Sources: [plugin/opencode/engram.ts:10-13](), [plugin/opencode/engram.ts:131-136]()

The plugin also identifies `mem_save`, `mem_save_prompt`, `mem_session_summary`, and `mem_capture_passive` as session-attributed write tools. This set is distinct from `ENGRAM_TOOLS`, which lists Engram tools so they can be excluded from ordinary tool-call tracking. [plugin/opencode/engram.ts:33-56]()

Sources: [plugin/opencode/engram.ts:33-56]()

---

## Event Hooks and Data Flow

The supplied source describes the plugin as an event-system adapter, but the provided excerpt does not include the event-hook registration or dispatch implementation. It does establish two relevant adapter responsibilities: supplying memory instructions and treating eligible completed delegated-task or subagent outputs as inputs for server-side passive extraction. Ordinary responses and non-delegation tool outputs are explicitly excluded from automatic capture. [plugin/opencode/engram.ts:1-8]()[plugin/opencode/engram.ts:64-65]()[plugin/opencode/engram.ts:138-146]()

### 1. Memory Protocol Injection

`MEMORY_INSTRUCTIONS` defines the protocol text provided to the agent. It instructs the agent to save verified, durable knowledge that is costly to reconstruct, avoid routine progress and sensitive data, and search before updating an existing bounded topic. The instructions name `mem_save`, `mem_search`, `mem_context`, `mem_get_observation`, and other logical tools, while warning that OpenCode may expose qualified names such as `engram_mem_save`. [plugin/opencode/engram.ts:64-114]()

For recall, the instructions specify a sequence: check recent session history with `mem_context`, search with `mem_search` if needed, and read a matching observation in full with `mem_get_observation`. [plugin/opencode/engram.ts:116-125]()

Sources: [plugin/opencode/engram.ts:64-125]()

### 2. Tool Tracking and Passive Capture

`ENGRAM_TOOLS` lists Engram tool names that should not count as ordinary tool calls for session statistics. `SESSION_ATTRIBUTED_WRITE_TOOLS` separately lists the memory-write operations that need session attribution. `canonicalEngramToolName()` normalizes tool IDs for Engram by lowercasing them and stripping the `engram_` prefix when present. [plugin/opencode/engram.ts:33-62]()

Passive capture is described as an adapter-specific safety net: eligible completed delegated-task or subagent outputs are forwarded for server-side extraction. It is not a substitute for explicit `mem_save`, and the instructions caution that the presence of a learning section alone does not guarantee storage. [plugin/opencode/engram.ts:138-146]()

Sources: [plugin/opencode/engram.ts:33-62](), [plugin/opencode/engram.ts:138-146]()

---

## Compaction Handling

The provided plugin tests check the wording of `MEMORY_INSTRUCTIONS` for compaction-related requirements, including an instruction to immediately call `mem_session_summary` with compacted summary content. They also check that session-only compaction context should not automatically trigger `mem_context`. These tests verify the instruction text, not model compliance. [plugin/opencode/engram.test.mjs:16-35]()

The visible portion of `MEMORY_INSTRUCTIONS` establishes that a session summary does not itself end the session and that the adapter independently owns lifecycle registration and closure. The compaction-specific instruction text is not included in the supplied excerpt of `plugin/opencode/engram.ts`, so this page does not infer its full recovery behavior. [plugin/opencode/engram.ts:131-136]()

**Compaction instruction contract**

```mermaid
sequenceDiagram
    participant Test["engram.test.mjs"]
    participant Instructions["MEMORY_INSTRUCTIONS"]
    participant Agent["OpenCode agent"]
    participant Summary["mem_session_summary"]
    Test->>Instructions: "Checks compaction instruction wording"
    Instructions-->>Agent: "Compacted-summary recovery instruction"
    Agent->>Summary: "Immediate summary call required by tested wording"
```

Sources: [plugin/opencode/engram.test.mjs:16-35](), [plugin/opencode/engram.ts:131-136]()

---

## Project Detection

The adapter’s visible memory instructions list `mem_current_project` as an available logical tool, but the supplied plugin excerpt does not show the implementation of project detection or an HTTP request to `/project/current`. Accordingly, this page does not assert a project-resolution algorithm or endpoint behavior. [plugin/opencode/engram.ts:72-83]()

Sources: [plugin/opencode/engram.ts:72-83]()

---

## HTTP Communication Reference

The adapter’s documented architecture says it sends HTTP calls to the local Engram server, and the visible configuration defines how the server URL is selected. The supplied source excerpt does not show the HTTP helper implementation or the plugin’s route call sites, so the table below lists only the HTTP endpoint that is directly evidenced in the provided tests. [plugin/opencode/engram.ts:1-8]()[plugin/opencode/engram.ts:20-31]()[plugin/opencode/engram.test.mjs:62-75]()

| Endpoint evidenced in supplied sources | Evidence |
|---|---|
| `GET /health` | The plugin tests construct health-check responses while setting up the test runtime. The supplied excerpt does not show the production call site or its timeout behavior. |

Sources: [plugin/opencode/engram.ts:1-8](), [plugin/opencode/engram.ts:20-31](), [plugin/opencode/engram.test.mjs:62-75]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [cmd/engram/hook_claude.go](cmd/engram/hook_claude.go)
- [cmd/engram/hook_claude_test.go](cmd/engram/hook_claude_test.go)
- [cmd/engram/hook_external_test.go](cmd/engram/hook_external_test.go)
- [cmd/engram/hook_local_identity_test.go](cmd/engram/hook_local_identity_test.go)
- [cmd/engram/hook_local_server.go](cmd/engram/hook_local_server.go)
- [cmd/engram/hook_local_server_test.go](cmd/engram/hook_local_server_test.go)
- [cmd/engram/hook_resume_scope_test.go](cmd/engram/hook_resume_scope_test.go)
- [cmd/engram/hook_socket_test.go](cmd/engram/hook_socket_test.go)
- [cmd/engram/hook_timeout_test.go](cmd/engram/hook_timeout_test.go)
- [cmd/engram/setup_memory_writes_test.go](cmd/engram/setup_memory_writes_test.go)
- [docs/codebase/integrations.md](docs/codebase/integrations.md)
- [internal/setup/claude_memory_writes_test.go](internal/setup/claude_memory_writes_test.go)
- [plugin/canonical_project_resolution_test.go](plugin/canonical_project_resolution_test.go)
- [plugin/claude-code/.claude-plugin/plugin.json](plugin/claude-code/.claude-plugin/plugin.json)
- [plugin/claude-code/hooks/hooks.json](plugin/claude-code/hooks/hooks.json)
- [plugin/claude-code/scripts/_helpers.sh](plugin/claude-code/scripts/_helpers.sh)
- [plugin/claude-code/scripts/post-compaction.sh](plugin/claude-code/scripts/post-compaction.sh)
- [plugin/claude-code/scripts/session-start.sh](plugin/claude-code/scripts/session-start.sh)
- [plugin/claude-code/scripts/subagent-stop.sh](plugin/claude-code/scripts/subagent-stop.sh)
- [plugin/claude-code/scripts/user-prompt-submit.ps1](plugin/claude-code/scripts/user-prompt-submit.ps1)
- [plugin/claude-code/scripts/user-prompt-submit.sh](plugin/claude-code/scripts/user-prompt-submit.sh)
- [plugin/claude-code/skills/memory/SKILL.md](plugin/claude-code/skills/memory/SKILL.md)
- [plugin/claude_code_hook_behavior_test.go](plugin/claude_code_hook_behavior_test.go)
- [plugin/claude_code_hook_enforcement_test.go](plugin/claude_code_hook_enforcement_test.go)
- [plugin/claude_code_windows_user_prompt_test.go](plugin/claude_code_windows_user_prompt_test.go)

</details>



## Purpose and scope

This page describes Engram’s Claude Code plugin: marketplace metadata, configured hooks, the `engram hook claude-*` dispatchers, session and memory data flow, and the memory skill. The plugin connects Claude Code to Engram’s MCP tools and lifecycle behavior; it does not replace the Go implementation of core memory semantics. [docs/codebase/integrations.md:5-10]()

**Sources:** [docs/codebase/integrations.md:5-10]()

---

## Installation and Marketplace

The marketplace manifest registers a plugin named `engram`, categorized as `productivity`, and points to `./plugin/claude-code`. The plugin manifest supplies its description, version, author, and repository metadata. Both manifests specify version `0.1.22`. [`.claude-plugin/marketplace.json:1-22]() [plugin/claude-code/.claude-plugin/plugin.json:1-11]()

| Manifest field | Value |
|---|---|
| Marketplace name | `engram` |
| Plugin source | `./plugin/claude-code` |
| Category | `productivity` |
| Version | `0.1.22` |
| Author | Gentleman Programming |

[`.claude-plugin/marketplace.json:3-19]() [plugin/claude-code/.claude-plugin/plugin.json:2-10]()

The repository’s setup guidance identifies Claude Code as a bespoke installer: setup drives the `claude` CLI rather than using only the generic MCP configuration writer. The memory skill advises rerunning `engram setup claude-code` and restarting Claude Code if tools are unexpectedly unavailable. [docs/codebase/integrations.md:32-42]() [plugin/claude-code/skills/memory/SKILL.md:102-106]()

**Sources:** [`.claude-plugin/marketplace.json:1-22]() [plugin/claude-code/.claude-plugin/plugin.json:1-11]() [docs/codebase/integrations.md:32-42]() [plugin/claude-code/skills/memory/SKILL.md:102-106]()

---

## Plugin Architecture

The integration combines Claude Code hook configuration, scripts under `plugin/claude-code/scripts/`, a memory skill, and Engram MCP tools. Hooks perform lifecycle work and can add context to Claude’s turn; the Go `engram` binary provides hook dispatch and session-confirmation behavior. [plugin/claude-code/hooks/hooks.json:1-98]() [docs/codebase/integrations.md:5-10]() [cmd/engram/hook_claude.go:66-109]()

### Component data flow

The following diagram relates Claude Code’s lifecycle events and user-facing memory actions to the plugin files and Go hook dispatcher. Session and context requests use the configured local or external HTTP endpoint; memory tool calls are exposed through MCP. [plugin/claude-code/hooks/hooks.json:4-97]() [plugin/claude-code/scripts/session-start.sh:17-20]() [plugin/claude-code/scripts/session-start.sh:135-160]() [plugin/claude-code/scripts/_helpers.sh:88-117]() [cmd/engram/hook_claude.go:66-109]()

**Diagram: Claude Code integration components and data flow**

```mermaid
flowchart LR
    subgraph "Claude_Code"
        "LifecycleEvents"["SessionStart, SessionEnd, compact"]
        "PromptEvents"["UserPromptSubmit"]
        "ToolEvents"["PreToolUse, SubagentStop"]
        "MCPClient"["Engram MCP tools"]
    end

    subgraph "plugin/claude-code"
        "HooksJSON"["hooks/hooks.json"]
        "SessionStartScript"["scripts/session-start.sh"]
        "PostCompactScript"["scripts/post-compaction.sh"]
        "PromptScript"["scripts/user-prompt-submit.sh"]
        "SubagentScript"["scripts/subagent-stop.sh"]
        "SessionEndScript"["scripts/session-end.sh"]
        "MemorySkill"["skills/memory/SKILL.md"]
    end

    subgraph "Engram"
        "HookDispatcher"["engram hook claude-*"]
        "HTTPAPI"["ENGRAM_URL / local endpoint"]
        "MCPTools"["mem_save, mem_search, mem_context"]
    end

    "LifecycleEvents" --> "HooksJSON"
    "PromptEvents" --> "HooksJSON"
    "ToolEvents" --> "HooksJSON"
    "HooksJSON" --> "SessionStartScript"
    "HooksJSON" --> "PostCompactScript"
    "HooksJSON" --> "PromptScript"
    "HooksJSON" --> "SubagentScript"
    "HooksJSON" --> "SessionEndScript"
    "HooksJSON" --> "HookDispatcher"
    "SessionStartScript" --> "HTTPAPI"
    "PostCompactScript" --> "HTTPAPI"
    "PromptScript" --> "HTTPAPI"
    "SubagentScript" --> "HTTPAPI"
    "MCPClient" --> "MCPTools"
    "MemorySkill" -.-> "MCPClient"
```

[plugin/claude-code/hooks/hooks.json:4-97]() [plugin/claude-code/scripts/session-start.sh:17-20]() [plugin/claude-code/scripts/session-start.sh:135-160]() [plugin/claude-code/scripts/post-compaction.sh:11-30]() [plugin/claude-code/scripts/_helpers.sh:88-117]() [cmd/engram/hook_claude.go:66-109]() [plugin/claude-code/skills/memory/SKILL.md:5-20]()

### Hook endpoint configuration

The shared shell helper selects the hook transport from environment configuration. A non-empty `ENGRAM_URL` is treated as an external endpoint; otherwise, `ENGRAM_SOCKET` selects a Unix socket, or the helper uses `http://127.0.0.1:${ENGRAM_PORT}` with default port `7437`. The helper’s `engram_curl` function applies the hook request timeout and warns to stderr if a Unix-socket request fails. [plugin/claude-code/scripts/_helpers.sh:88-117]()

**Sources:** [plugin/claude-code/scripts/_helpers.sh:88-117]()

---

## Lifecycle Hooks

`plugin/claude-code/hooks/hooks.json` maps Claude Code events to shell scripts or `engram hook` commands. In particular, PreToolUse invokes `engram hook claude-pre-tool-use` with `onFailure: "block"` and a five-second timeout; SessionStart also invokes `engram hook claude-bind-session`. [plugin/claude-code/hooks/hooks.json:4-38]()

**Sources:** [plugin/claude-code/hooks/hooks.json:4-38]()

### Session start (`session-start.sh`)

For `startup`, `resume`, `clear`, and `fork`, the SessionStart script reads `session_id` and `cwd` from the hook’s standard input. When running with the managed local endpoint, it resolves the local instance identity and checks that the health endpoint matches; if needed, it starts `engram serve` and checks ownership again. [plugin/claude-code/hooks/hooks.json:17-38]() [plugin/claude-code/scripts/session-start.sh:17-43]()

The script resolves a project and registers the Claude session through `engram_register_claude_session`. That helper uses the server’s `/sessions` endpoint and requests `resume: true`; it preserves a persisted project for an existing session rather than changing the session’s owner merely because the current working directory resolves differently. [plugin/claude-code/scripts/session-start.sh:45-50]() [plugin/claude-code/scripts/_helpers.sh:119-179]()

If `${CWD}/.engram/manifest.json` exists, the hook launches `engram sync --import` in the background. It uses a lock directory with metadata and stale-lock handling to avoid concurrent imports, and limits the import attempt to eight seconds. [plugin/claude-code/scripts/session-start.sh:9-11]() [plugin/claude-code/scripts/session-start.sh:51-133]()

For a resolved project, the hook requests `/context` with `compact=1`, `pinned=20`, and `max_bytes=16384`, with a three-second request limit. It then queries `engram protocol-mode claude-code`; only an exact `slim` response selects slim mode, and other results fall back to full protocol text. [plugin/claude-code/scripts/session-start.sh:135-156]()

**Sources:** [plugin/claude-code/hooks/hooks.json:17-38]() [plugin/claude-code/scripts/session-start.sh:9-11]() [plugin/claude-code/scripts/session-start.sh:17-50]() [plugin/claude-code/scripts/session-start.sh:51-156]() [plugin/claude-code/scripts/_helpers.sh:119-179]()

### PreToolUse and session binding

The PreToolUse matcher covers Engram tool names under both `mcp__engram__` and `mcp__plugin_engram_engram__` prefixes, for the listed write and session tools. The configured command is `engram hook claude-pre-tool-use`; failures block the tool call. [plugin/claude-code/hooks/hooks.json:4-15]()

`cmdHook` dispatches `claude-pre-tool-use` to `guardClaudePreToolUse`. The guard validates the hook input and tool name, passes through calls outside its write/session tool set, and requires `tool_input` for gated calls. It confirms the host session using `session_id` and `cwd` before allowing a gated call; confirmation failure returns a denial. [cmd/engram/hook_claude.go:66-109]() [cmd/engram/hook_claude.go:116-168]()

The session-confirmation budget defaults to four seconds and can be overridden by a positive Go duration in `ENGRAM_HOOK_SESSION_CONFIRMATION_TIMEOUT`. The integration documentation cautions that raising this budget also requires raising the host hook timeout to leave room for startup and verdict output. [cmd/engram/hook_claude.go:45-57]() [docs/codebase/integrations.md:75-91]()

The separate `engram hook claude-bind-session` command is configured for SessionStart. The available dispatcher excerpt confirms that this command routes to `cmdClaudeBindSession`; it does not include that function’s implementation, so its internal behavior is not detailed here. [plugin/claude-code/hooks/hooks.json:28-38]() [cmd/engram/hook_claude.go:66-81]()

**Sources:** [plugin/claude-code/hooks/hooks.json:4-15]() [plugin/claude-code/hooks/hooks.json:28-38]() [cmd/engram/hook_claude.go:45-57]() [cmd/engram/hook_claude.go:66-109]() [cmd/engram/hook_claude.go:116-168]() [docs/codebase/integrations.md:75-91]()

### User prompt submit (`user-prompt-submit.sh`)

UserPromptSubmit runs on each user message. On a session’s first message, the script emits a ToolSearch bootstrap in `hookSpecificOutput.additionalContext`, listing both plugin-scoped and direct-MCP tool name prefixes. This is deliberate: the script’s comments note that `systemMessage` is not delivered to the model for this hook. [plugin/claude-code/hooks/hooks.json:52-61]() [plugin/claude-code/scripts/user-prompt-submit.sh:74-88]()

On later messages, the script can nudge the agent to save when the session has been active for more than five minutes and the last save for the current project is at least fifteen minutes old. The nudge is debounced per session; the documented default cooldown is 900 seconds. The script states that it must always exit successfully and emit valid JSON so the prompt is not blocked. [plugin/claude-code/scripts/user-prompt-submit.sh:4-16]()

The script has a Windows Bash fast path that avoids forking helper processes; in that environment it preserves first-message tool loading and skips later save nudges. If `PI_CODING_AGENT` is set, it drains hook input and exits silently instead. [plugin/claude-code/scripts/user-prompt-submit.sh:18-37]()

**Sources:** [plugin/claude-code/hooks/hooks.json:52-61]() [plugin/claude-code/scripts/user-prompt-submit.sh:4-37]() [plugin/claude-code/scripts/user-prompt-submit.sh:74-88]()

### Post-compaction (`post-compaction.sh`)

The `compact` SessionStart matcher runs `post-compaction.sh`. The script reads the host session ID and working directory, resolves the project, registers the Claude session, and requests bounded context using the same compact, pinned, and byte-limit parameters as session start. [plugin/claude-code/hooks/hooks.json:41-50]() [plugin/claude-code/scripts/post-compaction.sh:11-30]()

The recovery instructions require the agent to call `mem_session_summary` with the compacted summary, then `mem_context`, and then use `mem_search` if additional detail is needed before continuing work. The recovery steps remain present even when the static protocol text is in slim mode. [plugin/claude-code/scripts/post-compaction.sh:33-47]() [plugin/claude-code/scripts/post-compaction.sh:99-119]()

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50]() [plugin/claude-code/scripts/post-compaction.sh:11-47]() [plugin/claude-code/scripts/post-compaction.sh:99-119]()

### Session end and passive capture

SessionEnd runs `bash "${CLAUDE_PLUGIN_ROOT}/scripts/session-end.sh"`. SubagentStop runs `subagent-stop.sh` asynchronously, and a PostToolUse hook runs the same script for `SubagentHandback`. [plugin/claude-code/hooks/hooks.json:63-97]()

The memory skill describes passive capture as an adapter-specific safety net: the SubagentStop hook forwards eligible delegated or subagent output for server-side extraction. Ordinary main-agent responses are not automatically captured by this hook, and explicit `mem_save` remains the primary path for significant, verified knowledge. The supplied file excerpt does not include the implementation of `subagent-stop.sh`, so this page does not specify its request payload or endpoint. [plugin/claude-code/skills/memory/SKILL.md:75-84]() [plugin/claude-code/hooks/hooks.json:63-85]()

**Sources:** [plugin/claude-code/hooks/hooks.json:63-97]() [plugin/claude-code/skills/memory/SKILL.md:75-84]()

---

## The Memory Protocol (Skill)

The plugin’s `skills/memory/SKILL.md` defines the memory protocol and describes the logical Engram tools available to Claude Code. It instructs the agent to use the registered names exposed by Claude Code rather than assuming a universal deferred-tool split. [plugin/claude-code/skills/memory/SKILL.md:5-20]()

### Selective memory and topic updates

The skill instructs the agent to persist verified knowledge that is durable and costly to reconstruct, such as decisions with rationale, non-obvious root causes, real constraints, and resumption-relevant pending work. It excludes secrets, private data, speculation, raw dumps, and routine progress. [plugin/claude-code/skills/memory/SKILL.md:22-31]()

Before writing about a bounded topic, the agent should search within the intended project and scope and read candidate observations in full. For an existing topic, it should update by observation ID, retain the topic key and still-valid facts, and record superseded facts as history. For a genuinely new topic, it should use `mem_save` with a distinct topic key; ambiguous identity or a failed lookup must not be treated as evidence that a duplicate save is appropriate. [plugin/claude-code/skills/memory/SKILL.md:44-51]()

The suggested content structure for `mem_save` includes **What**, **Why**, **Where**, and **Learned**, with a short, searchable title and a memory type. [plugin/claude-code/skills/memory/SKILL.md:33-42]()

### Recall and session close

For recall, the skill recommends `mem_context` first, then `mem_search` if needed, and `mem_get_observation` to retrieve a match’s full content. It says to search when materially useful, rather than merely because a project was mentioned. [plugin/claude-code/skills/memory/SKILL.md:53-62]()

At significant explicit closure or handoff, the agent should call `mem_session_summary` with Goal, Instructions, Discoveries, Accomplished, Next Steps, and Relevant Files. The summary does not end the session; the skill assigns lifecycle closure to Claude’s SessionEnd hook. [plugin/claude-code/skills/memory/SKILL.md:68-73]()

**Sources:** [plugin/claude-code/skills/memory/SKILL.md:5-20]() [plugin/claude-code/skills/memory/SKILL.md:22-51]() [plugin/claude-code/skills/memory/SKILL.md:53-73]()

---

## Tool Mapping and Entity Space

The diagram maps memory actions described in natural language to the tool names and hook configuration that the codebase exposes. It distinguishes tool calls from lifecycle hooks: a request to remember or recall uses MCP tools, while delegated-output capture is associated with Claude’s `SubagentStop` hook. [plugin/claude-code/skills/memory/SKILL.md:10-20]() [plugin/claude-code/skills/memory/SKILL.md:75-84]() [plugin/claude-code/hooks/hooks.json:63-85]()

**Diagram: Memory actions mapped to Claude Code entities**

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        "SaveKnowledge"["Preserve verified durable knowledge"]
        "RecallWork"["Recall earlier work"]
        "CloseOrHandoff"["Summarize significant closure"]
        "CaptureDelegatedWork"["Process eligible subagent output"]
    end

    subgraph "Code_Entity_Space"
        "SaveTool"["mem_save"]
        "ContextTool"["mem_context"]
        "SearchTool"["mem_search"]
        "GetObservationTool"["mem_get_observation"]
        "SummaryTool"["mem_session_summary"]
        "SubagentStopHook"["SubagentStop"]
        "SubagentScript"["scripts/subagent-stop.sh"]
        "SkillFile"["skills/memory/SKILL.md"]
    end

    "SaveKnowledge" --> "SaveTool"
    "RecallWork" --> "ContextTool"
    "ContextTool" --> "SearchTool"
    "SearchTool" --> "GetObservationTool"
    "CloseOrHandoff" --> "SummaryTool"
    "CaptureDelegatedWork" --> "SubagentStopHook"
    "SubagentStopHook" --> "SubagentScript"
    "SkillFile" -.-> "SaveTool"
    "SkillFile" -.-> "ContextTool"
    "SkillFile" -.-> "SummaryTool"
```

[plugin/claude-code/skills/memory/SKILL.md:10-20]() [plugin/claude-code/skills/memory/SKILL.md:53-60]() [plugin/claude-code/skills/memory/SKILL.md:68-84]() [plugin/claude-code/hooks/hooks.json:75-85]()

**Sources:** [plugin/claude-code/skills/memory/SKILL.md:10-20]() [plugin/claude-code/skills/memory/SKILL.md:53-60]() [plugin/claude-code/skills/memory/SKILL.md:68-84]() [plugin/claude-code/hooks/hooks.json:75-85]()

### Session identity mapped to code entities

Claude’s session identity flows from the host hook input through session registration and then through the PreToolUse confirmation gate. The skill explicitly says not to invent or override the bound `session_id` for Engram write and session tools. [plugin/claude-code/scripts/session-start.sh:17-20]() [plugin/claude-code/scripts/session-start.sh:45-50]() [cmd/engram/hook_claude.go:116-168]() [plugin/claude-code/skills/memory/SKILL.md:95-100]()

**Diagram: Claude session identity and write binding**

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        "ClaudeSession"["Current Claude Code session"]
        "MemoryWrite"["Save or mutate Engram memory"]
        "ReadOnlyCall"["Read-only Engram call"]
    end

    subgraph "Code_Entity_Space"
        "SessionStartInput"["session-start.sh: SESSION_ID, CWD"]
        "RegisterHelper"["engram_register_claude_session"]
        "SessionsEndpoint"["POST /sessions"]
        "PreToolHook"["engram hook claude-pre-tool-use"]
        "GuardFunction"["guardClaudePreToolUse"]
        "ConfirmationFunction"["confirmHookSession"]
        "AuthoritativeID"["session_id"]
        "ReadOnlyPassThrough"["transformClaudePreToolUse"]
    end

    "ClaudeSession" --> "SessionStartInput"
    "SessionStartInput" --> "RegisterHelper"
    "RegisterHelper" --> "SessionsEndpoint"
    "MemoryWrite" --> "PreToolHook"
    "PreToolHook" --> "GuardFunction"
    "GuardFunction" --> "ConfirmationFunction"
    "ConfirmationFunction" --> "AuthoritativeID"
    "ReadOnlyCall" --> "GuardFunction"
    "GuardFunction" --> "ReadOnlyPassThrough"
```

[plugin/claude-code/scripts/session-start.sh:17-20]() [plugin/claude-code/scripts/session-start.sh:45-50]() [plugin/claude-code/scripts/_helpers.sh:119-179]() [cmd/engram/hook_claude.go:66-109]() [cmd/engram/hook_claude.go:116-168]() [cmd/engram/hook_claude.go:179-182]() [plugin/claude-code/skills/memory/SKILL.md:95-100]()

**Sources:** [plugin/claude-code/scripts/session-start.sh:17-20]() [plugin/claude-code/scripts/session-start.sh:45-50]() [plugin/claude-code/scripts/_helpers.sh:119-179]() [cmd/engram/hook_claude.go:66-109]() [cmd/engram/hook_claude.go:116-168]() [cmd/engram/hook_claude.go:179-182]() [plugin/claude-code/skills/memory/SKILL.md:95-100]()

---

## Compaction Survival

On the `compact` event, `post-compaction.sh` re-registers the Claude session and requests bounded project context. It then instructs Claude to save the compacted summary using `mem_session_summary`, recover context using `mem_context`, and search for more detail if necessary. [plugin/claude-code/hooks/hooks.json:41-50]() [plugin/claude-code/scripts/post-compaction.sh:11-30]() [plugin/claude-code/scripts/post-compaction.sh:99-119]()

The script keeps the numbered recovery steps unconditional; only the repeated static protocol text is gated by the slim/full protocol mode. [plugin/claude-code/scripts/post-compaction.sh:33-47]() [plugin/claude-code/scripts/post-compaction.sh:99-114]()

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50]() [plugin/claude-code/scripts/post-compaction.sh:11-47]() [plugin/claude-code/scripts/post-compaction.sh:99-119]()

---

# Page: Gemini CLI and Codex

# Gemini CLI and Codex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/hook_codex.go](cmd/engram/hook_codex.go)
- [cmd/engram/hook_codex_compatibility_test.go](cmd/engram/hook_codex_compatibility_test.go)
- [cmd/engram/hook_codex_test.go](cmd/engram/hook_codex_test.go)
- [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- [docs/RELEASE-POLICY.md](docs/RELEASE-POLICY.md)
- [docs/SESSION-OWNED-RELEASE-PAIR.md](docs/SESSION-OWNED-RELEASE-PAIR.md)
- [internal/setup/pi_install.go](internal/setup/pi_install.go)
- [internal/setup/pi_install_boundary_test.go](internal/setup/pi_install_boundary_test.go)
- [internal/setup/pi_release_preparation_test.go](internal/setup/pi_release_preparation_test.go)
- [internal/setup/setup.go](internal/setup/setup.go)
- [internal/setup/setup_test.go](internal/setup/setup_test.go)
- [internal/setup/setup_windows_test.go](internal/setup/setup_windows_test.go)
- [plugin/codex/.codex-plugin/plugin.json](plugin/codex/.codex-plugin/plugin.json)
- [plugin/codex/hooks/hooks.json](plugin/codex/hooks/hooks.json)
- [plugin/codex/scripts/_helpers.sh](plugin/codex/scripts/_helpers.sh)
- [plugin/codex/scripts/post-compaction.sh](plugin/codex/scripts/post-compaction.sh)
- [plugin/codex/scripts/run-native-hook.ps1](plugin/codex/scripts/run-native-hook.ps1)
- [plugin/codex/scripts/session-end.ps1](plugin/codex/scripts/session-end.ps1)
- [plugin/codex/scripts/session-end.sh](plugin/codex/scripts/session-end.sh)
- [plugin/codex/scripts/session-start.sh](plugin/codex/scripts/session-start.sh)
- [plugin/codex/scripts/subagent-stop.ps1](plugin/codex/scripts/subagent-stop.ps1)
- [plugin/codex/scripts/subagent-stop.sh](plugin/codex/scripts/subagent-stop.sh)
- [plugin/codex/scripts/user-prompt-submit.sh](plugin/codex/scripts/user-prompt-submit.sh)
- [plugin/codex/skills/memory/SKILL.md](plugin/codex/skills/memory/SKILL.md)
- [plugin/codex_handoff_guard_test.go](plugin/codex_handoff_guard_test.go)
- [plugin/codex_session_handoff_test.go](plugin/codex_session_handoff_test.go)
- [plugin/codex_subagent_identity_test.go](plugin/codex_subagent_identity_test.go)
- [plugin/codex_subagent_stop_test.go](plugin/codex_subagent_stop_test.go)
- [plugin/codex_unix_session_end_isolation_test.go](plugin/codex_unix_session_end_isolation_test.go)
- [plugin/codex_unix_session_end_test.go](plugin/codex_unix_session_end_test.go)
- [plugin/codex_unix_user_prompt_test.go](plugin/codex_unix_user_prompt_test.go)
- [plugin/codex_windows_hook_dispatcher_test.go](plugin/codex_windows_hook_dispatcher_test.go)
- [plugin/codex_windows_powershell_command_windows_test.go](plugin/codex_windows_powershell_command_windows_test.go)
- [plugin/codex_windows_session_end_command_other_test.go](plugin/codex_windows_session_end_command_other_test.go)
- [plugin/codex_windows_user_prompt_test.go](plugin/codex_windows_user_prompt_test.go)
- [plugin/pi/cli.js](plugin/pi/cli.js)
- [plugin/pi/package-lock.json](plugin/pi/package-lock.json)
- [plugin/pi/package.json](plugin/pi/package.json)
- [plugin/pi/test/package-contract.test.mjs](plugin/pi/test/package-contract.test.mjs)

</details>



## Purpose and Scope

This page documents the config-based agent integrations for **Gemini CLI** and **Codex**. These agents differ from OpenCode and Claude Code by relying on static configuration files, system prompt instruction files, and hook scripts rather than active runtime plugin engines. The setup process (`engram setup`) injects the Memory Protocol into system prompt files that these agents read on startup and registers the Engram MCP server in their native configuration formats (JSON for Gemini, TOML for Codex). 

Additionally, this page covers the complete architecture of Codex lifecycle hook scripts (session start/end, user prompt submission, subagent stop, and post-compaction recovery) alongside the specialized Windows PowerShell dispatchers (`run-bash-hook.ps1`) that enable Unix shell hooks to execute reliably under Windows environments.

Sources: [docs/AGENT-SETUP.md:1-42](), [internal/setup/setup.go:1-15]()

## Overview: Config-Based Integration Pattern

Both Gemini CLI and Codex follow a **static configuration pattern**. The Engram binary acts as both the MCP server (stdio transport) and the orchestrator of configuration files. When `engram setup gemini-cli` or `engram setup codex` runs, the setup engine writes out both the MCP server block and the required Memory Protocol instructions into platform-specific configuration directories.

Title: GeminiAndCodexSetupFlow [internal/setup/setup.go:58-62]()
```mermaid
graph LR
    SetupCmd["cli.Execute engram setup"]
    SetupPkg["setup.Install internal/setup/setup.go"]
    
    GeminiBranch["Target: gemini-cli"]
    CodexBranch["Target: codex"]
    
    InjectGeminiMCP["internal/setup.injectGeminiMCP<br/>settings.json"]
    WriteGeminiPrompt["internal/setup.writeGeminiSystemPrompt<br/>system.md"]
    
    InjectCodexMCP["internal/setup.injectCodexMCP<br/>config.toml"]
    WriteCodexConfig["internal/setup.writeCodexMemoryInstructionFiles<br/>engram-instructions.md"]
    
    SetupCmd --> SetupPkg
    SetupPkg --> GeminiBranch
    SetupPkg --> CodexBranch
    
    GeminiBranch --> InjectGeminiMCP
    GeminiBranch --> WriteGeminiPrompt
    
    CodexBranch --> InjectCodexMCP
    CodexBranch --> WriteCodexConfig
```

Sources: [internal/setup/setup.go:58-62](), [internal/setup/setup_test.go:183-210]()

### Key Differences from Plugin-Based Agents

| Aspect | Gemini CLI / Codex | OpenCode / Claude Code |
|--------|-------------------|------------------------|
| **Protocol Delivery** | Static prompt files read on startup | Runtime injection via active hooks/scripts |
| **Config Format** | JSON (Gemini), TOML (Codex) | JSON (OpenCode) / CLI registration (Claude Code) |
| **MCP Registration** | Config file update via `internal/setup` | Automatic plugin-managed or CLI-owned registration |
| **Compaction Handling** | Static prompt file + hooks | Runtime hooks or shell dispatchers |
| **Files Managed** | 2 files (Gemini), 3+ files (Codex) | 1-2 plugin files |

Sources: [docs/AGENT-SETUP.md:17-41](), [internal/setup/setup.go:1-14]()

## Gemini CLI Integration

Gemini CLI integrates through its global settings file located at `~/.gemini/settings.json` (or under Windows AppData). The `internal/setup` package handles injecting the MCP server configuration and writing the system prompt instructions.

### Configuration Injection
The `injectGeminiMCP` function reads `settings.json`, ensures an `mcpServers` object exists, and adds or updates the `engram` entry with the absolute binary path and `["mcp", "--tools=agent"]` arguments [internal/setup/setup_test.go:183-210](). Simultaneously, `writeGeminiSystemPrompt` writes the Markdown-formatted Memory Protocol to the Gemini system prompt directory so that the agent loads memory awareness during initialization.

Sources: [internal/setup/setup.go:58-59](), [internal/setup/setup_test.go:141-159]()

## Codex Lifecycle Hooks and Scripts

Codex features an advanced hook system configured via `hooks.json` [plugin/codex/hooks/hooks.json:1-63]() and shell scripts located in `plugin/codex/scripts/`. These scripts handle session lifecycles, proactive memory nudges, subagent activity, and compaction survival.

### Session Management
When a session starts, Codex executes `session-start.sh`. This script verifies health against the Engram HTTP API, launches a local daemon if necessary, initializes a session via `POST /sessions`, and auto-imports any project memory chunks discovered in `.engram/manifest.json` [plugin/codex/scripts/session-start.sh:1-130](). Conversely, `session-end.sh` marks the session closed in the SQLite store via `POST /sessions/{id}/end` [plugin/codex/scripts/session-end.sh:1-4]().

Title: CodexSessionStartSequence [plugin/codex/scripts/session-start.sh:25-130]()
```mermaid
sequenceDiagram
    participant Codex as "Codex Agent"
    participant Script as "session-start.sh"
    participant API as "server.New Handle"
    participant Store as "store.Store Engine"

    Codex->>Script: Execute SessionStart Hook
    Script->>API: GET /health
    alt Server Unreachable
        Script->>API: Spawn background engram daemon
    end
    Script->>API: POST /sessions (Start Session)
    API->>Store: db.StartSession
    Script->>API: GET /context?project=...
    Script-->>Codex: Output Memory Protocol & Context
```

Sources: [plugin/codex/scripts/session-start.sh:25-130](), [plugin/codex/scripts/session-end.sh:4]()

### Proactive Nudging and Capture
The `UserPromptSubmit` hook executes `user-prompt-submit.sh`. On the first message, it forces MCP tool initialization [plugin/codex/scripts/user-prompt-submit.sh:19-21](). On subsequent messages, it calculates the elapsed time since the last `mem_save` operation [plugin/codex/scripts/user-prompt-submit.sh:157-185]() and injects a reminder nudge if the threshold is exceeded. Subagent terminations invoke `subagent-stop.sh`, which captures process output and posts it to `/observations/passive` [plugin/codex/scripts/subagent-stop.sh:28-39]().

Sources: [plugin/codex/scripts/user-prompt-submit.sh:1-185](), [plugin/codex/scripts/subagent-stop.sh:1-41]()

## Compaction Recovery

When Codex compacts its context window, it triggers `post-compaction.sh` [plugin/codex/hooks/hooks.json:16-26](). Because context compactions erase short-term memory state, this script injects a mandatory post-compaction protocol instructing the agent to execute two recovery steps:

1. **Persist Summary**: Invoke `mem_session_summary` with the summarized compaction content [plugin/codex/scripts/post-compaction.sh:74-75]().
2. **Re-fetch Context**: Invoke `mem_context` to rebuild the working memory state from the persistent SQLite store [plugin/codex/scripts/post-compaction.sh:76-77]().

Sources: [plugin/codex/scripts/post-compaction.sh:1-91](), [plugin/codex/hooks/hooks.json:16-26]()

## Windows PowerShell Dispatchers for Codex Hooks

Because Codex runs natively on Windows where Unix shell scripts (`.sh`) cannot execute directly without a POSIX shell, Engram provides a robust PowerShell dispatcher architecture in `run-bash-hook.ps1` [plugin/codex_windows_hook_dispatcher_test.go:83-116]().

### PowerShell Dispatcher Implementation
The manifest (`hooks.json`) registers Windows-specific command entries (`commandWindows`) that invoke `powershell.exe` with an encoded command payload. This payload locates `run-bash-hook.ps1`, which performs the following operations:
- Resolves Git for Windows `bash.exe` via `git.exe` path inspection or standard installation paths (`bin/bash.exe`, `usr/bin/bash.exe`) [plugin/codex_windows_hook_dispatcher_test.go:88-106]().
- Configures process redirection for standard input, output, and error streams using `[System.Diagnostics.ProcessStartInfo]` [plugin/codex_windows_hook_dispatcher_test.go:89-98]().
- Ensures UTF-8 encoding integrity (`[Console]::InputEncoding`) to prevent character corruption across command boundaries [plugin/codex_windows_hook_dispatcher_test.go:95]().
- Executes the target `.sh` script under `--noprofile --norc` flags and propagates exit codes [plugin/codex_windows_hook_dispatcher_test.go:102-106]().

Title: WindowsHookDispatchPipeline [plugin/codex_windows_hook_dispatcher_test.go:38-116]()
```mermaid
graph TD
    CodexWin["Codex Windows Event"] --> PowershellExec["powershell.exe -EncodedCommand"]
    PowershellExec --> DispatcherScript["run-bash-hook.ps1"]
    
    DispatcherScript --> ResolveGitBash["Locate Git for Windows bash.exe"]
    ResolveGitBash --> ConfigureProcess["Configure ProcessStartInfo<br/>Redirect stdio / UTF-8 Encoding"]
    ConfigureProcess --> SpawnBash["Execute Target Shell Script<br/>--noprofile --norc"]
    SpawnBash --> ReturnExitCode["Propagate ExitCode"]
```

Sources: [plugin/codex_windows_hook_dispatcher_test.go:38-116](), [plugin/codex/scripts/run-native-hook.ps1:1-40]()

---

# Page: Generic MCP-Compatible Agents

# Generic MCP-Compatible Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENT-SETUP.md](docs/AGENT-SETUP.md)
- [docs/RELEASE-POLICY.md](docs/RELEASE-POLICY.md)
- [docs/SESSION-OWNED-RELEASE-PAIR.md](docs/SESSION-OWNED-RELEASE-PAIR.md)
- [internal/setup/pi_install.go](internal/setup/pi_install.go)
- [internal/setup/pi_install_boundary_test.go](internal/setup/pi_install_boundary_test.go)
- [internal/setup/pi_release_preparation_test.go](internal/setup/pi_release_preparation_test.go)
- [internal/setup/setup.go](internal/setup/setup.go)
- [internal/setup/setup_test.go](internal/setup/setup_test.go)
- [plugin/pi/cli.js](plugin/pi/cli.js)
- [plugin/pi/package-lock.json](plugin/pi/package-lock.json)
- [plugin/pi/package.json](plugin/pi/package.json)
- [plugin/pi/test/package-contract.test.mjs](plugin/pi/test/package-contract.test.mjs)

</details>



## Purpose and Scope
This page covers technical implementation and setup for AI coding agents that support the Model Context Protocol (MCP) via stdio transport **without requiring custom Engram plugins**. These agents connect directly to `engram mcp` through their built-in MCP client and gain access to persistent memory tools through standard configuration files.

**Scope**: This page focuses on **generic MCP-compatible agents** like VS Code (Copilot), Antigravity, Cursor, Windsurf, and any other MCP client. These agents use **standard MCP stdio configuration only** — no custom plugins or HTTP server required.

Sources: [docs/AGENT-SETUP.md:5-35](), [internal/setup/setup.go:1-14]()

---

## Standard MCP Integration Architecture

Standard MCP-compatible agents connect to Engram via stdio transport, communicating through JSON-RPC messages over standard input/output. The `engram mcp` command spawns a server instance that implements the MCP specification. Engram provides a declarative setup registry to automate this configuration for many popular tools.

Title: Generic MCP Integration Architecture
```mermaid
graph TB
    subgraph "Agent_Runtime"
        Agent["AI_Agent_Process<br/>(VS_Code_/_Cursor_/_Windsurf)"]
        MCPClient["Native_MCP_Client"]
    end

    subgraph "Engram_Binary"
        MCPServer[""engram mcp"<br/>internal/mcp/mcp.go"]
        Store["store.Store<br/>internal/store/store.go"]
    end

    subgraph "Storage_Layer"
        DB[("~/.engram/engram.db<br/>SQLite_+_FTS5")]
    end

    Agent -->|"JSON-RPC_(stdio)"| MCPServer
    MCPServer -->|"Calls"| Store
    Store <-->|"SQL_/_FTS5"| DB
    
    Config["mcp_config.json<br/>mcp.json<br/>settings.json"] -.->|"Spawns_process"| MCPServer
```
Sources: [internal/mcp/mcp.go:1-14](), [internal/setup/setup.go:1-14]()

### Tool Profiles and Resolution
The MCP server uses **Tool Profiles** to control which capabilities are exposed to the agent. Generic agents typically use the `agent` profile, which provides the necessary tools to follow the Memory Protocol without exposing administrative functions.

| Profile | Purpose | Implementation |
|---------|---------|----------------|
| `agent` | Standard coding session tools (save, search, context, summary). | `ProfileAgent` in `internal/mcp/mcp.go` [internal/mcp/mcp.go:122-141]() |
| `admin` | Curation and diagnostics (delete, merge, stats). | `ProfileAdmin` in `internal/mcp/mcp.go` [internal/mcp/mcp.go:145-150]() |
| `all` | Every tool registered (Default). | Standard `engram mcp` [internal/mcp/mcp.go:117]() |

Sources: [internal/mcp/mcp.go:107-158](), [docs/AGENT-SETUP.md:31]()

---

## Declarative Agent Registry

Engram uses a setup module to handle MCP registration for generic agents. This module handles the config file paths, the JSON format, and the instruction surfaces for each agent.

### Supported Formats and Paths
Engram supports multiple JSON structures and configuration paths for these generic agents, managed via `engram setup <agent>`:

| Agent | Config Path | Setup Implementation |
|-------|-------------|---------------------|
| **Claude Code** | `~/.claude/mcp/engram.json` | `writeClaudeCodeUserMCPFn` [internal/setup/setup.go:64]() |
| **Gemini CLI** | `~/.gemini/settings.json` | `injectGeminiMCPFn` [internal/setup/setup.go:58]() |
| **Codex** | `~/.codex/config.toml` | `injectCodexMCPFn` [internal/setup/setup.go:61]() |
| **Windsurf** | Native MCP Config | `engram setup windsurf` [docs/AGENT-SETUP.md:27]() |
| **Cursor** | Native MCP Config | `engram setup cursor` [docs/AGENT-SETUP.md:30]() |

Sources: [internal/setup/setup.go:1-14](), [docs/AGENT-SETUP.md:17-31]()

---

## Data Flow: From Tool Call to SQLite

When an agent invokes a tool, the `MCPServer` routes the request to the internal store. Because generic agents may not have a plugin to manage sessions, the MCP server performs automatic project detection using the current working directory.

Title: Generic Agent Tool Execution
```mermaid
sequenceDiagram
    participant Agent as "Generic_AI_Agent"
    participant MCP as "internal/mcp/mcp.go"
    participant Detect as "internal/project/detect.go"
    participant Store as "internal/store/store.go"
    participant DB as "SQLite_(engram.db)"

    Agent->>MCP: JSON-RPC: mem_save(content, title)
    MCP->>Detect: DetectProjectFull(cwd)
    Detect-->>MCP: project_name
    MCP->>Store: AddObservation(params)
    Store->>DB: INSERT INTO observations...
    DB-->>Store: success
    Store-->>MCP: observation_id
    MCP-->>Agent: JSON-RPC_Response(success)
```
Sources: [internal/mcp/mcp.go:1-14](), [docs/AGENT-SETUP.md:35]()

### Instruction Injection
For generic agents, the Memory Protocol is often written to a file that the agent reads as part of its system prompt or configuration.

*   **Claude Code**: Uses skill files and `permissions.allow` in `settings.json` to prevent confirmation prompts [internal/setup/setup.go:115-136]().
*   **Gemini/Codex**: Setup injects the protocol into specific system prompt or instruction files [internal/setup/setup.go:59-62]().

Sources: [internal/setup/setup.go:35-71](), [docs/AGENT-SETUP.md:33-37]()

---

## The Memory Protocol for Generic Agents

Since generic agents lack lifecycle hooks, they must be strictly instructed via their system prompts to perform memory operations manually.

| Action | Mandatory Requirement |
|---------|----------------------|
| **When to Save** | Call `mem_save` IMMEDIATELY after bugfixes, decisions, discoveries, or pattern changes [internal/setup/setup.go:153-157]() |
| **Topic Updates** | Reuse the same `topic_key` for evolving topics; call `mem_suggest_topic_key` if unsure [internal/setup/setup.go:153-164]() |
| **When to Search** | When the user asks to recall something or proactively when starting new work [internal/setup/setup.go:153-164]() |
| **Session Close** | Call `mem_session_summary` before ending a session [internal/setup/setup.go:164]() |

Sources: [internal/setup/setup.go:153-164]()

### Project Detection Logic
For generic MCP agents, project resolution is critical as they often run in headless or stdio-only modes. The resolution follows a strict hierarchy:
1.  **Explicit Argument**: `project` parameter in the tool call.
2.  **Process Override**: `engram mcp --project NAME` or `ENGRAM_PROJECT` env var.
3.  **Config File**: `.engram/config.json` in the current directory.
4.  **Git Detection**: Current git remote or root name.
5.  **Fallback**: Directory basename.

Sources: [internal/setup/setup.go:1-14](), [docs/AGENT-SETUP.md:83-88]()

---

# Page: Pi Agent Plugin

# Pi Agent Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/pi/README.md](plugin/pi/README.md)
- [plugin/pi/index.ts](plugin/pi/index.ts)
- [plugin/pi/memory-tool-chrome.js](plugin/pi/memory-tool-chrome.js)
- [plugin/pi/test/index-source.test.mjs](plugin/pi/test/index-source.test.mjs)
- [plugin/pi/test/memory-tool-chrome.test.mjs](plugin/pi/test/memory-tool-chrome.test.mjs)
- [plugin/pi/test/native-tool-contract.test.mjs](plugin/pi/test/native-tool-contract.test.mjs)
- [plugin/pi/test/passive-capture.test.mjs](plugin/pi/test/passive-capture.test.mjs)
- [plugin/pi/test/project-provenance.test.mjs](plugin/pi/test/project-provenance.test.mjs)
- [plugin/pi/test/replay-recovery.test.mjs](plugin/pi/test/replay-recovery.test.mjs)
- [plugin/pi/test/shutdown-delivery-reproduction.test.mjs](plugin/pi/test/shutdown-delivery-reproduction.test.mjs)
- [plugin/pi/test/startup-lifecycle.test.mjs](plugin/pi/test/startup-lifecycle.test.mjs)
- [plugin/pi/test/support/shutdown-delivery-child.mjs](plugin/pi/test/support/shutdown-delivery-child.mjs)
- [plugin/pi/test/timeout-semantics.test.mjs](plugin/pi/test/timeout-semantics.test.mjs)

</details>



## Purpose and scope

The Pi integration is the `gentle-engram` TypeScript extension: a thin adapter that connects Pi session events to Engram over HTTP. The Go `engram` process owns persistence. Pi’s built-in MCP configuration is a separate path for memory-tool execution; the extension also registers native Pi `mem_*` tools and handles lifecycle work such as session registration, passive capture, and compaction recovery.[plugin/pi/index.ts:1-7]()

Sources: [plugin/pi/index.ts:1-7](), [plugin/pi/README.md:18-20]()

## Architecture Overview

The integration has two distinct paths. The extension handles Pi lifecycle events and communicates with the Engram HTTP server; Pi’s MCP client can independently connect to `engram mcp`. In session-owned mode, the extension starts and owns a private HTTP server child. Otherwise, it uses a configured URL or the default local endpoint.[plugin/pi/index.ts:25-45]()[plugin/pi/README.md:22-29]()[plugin/pi/README.md:31-49]()

**Diagram: Pi integration paths**

```mermaid
flowchart LR
    subgraph "Pi runtime"
        "Pi events" --> "plugin/pi/index.ts"
        "Pi native tool calls" --> "plugin/pi/index.ts"
        "Pi MCP client" --> "engram mcp"
    end
    subgraph "Engram"
        "plugin/pi/index.ts" --> "HTTP routes"
        "engram mcp" --> "memory tools"
        "HTTP routes" --> "Engram Go server"
        "memory tools" --> "Engram Go server"
        "Engram Go server" --> "SQLite store"
    end
    "plugin/pi/index.ts" --> "engram serve"
```

Sources: [plugin/pi/index.ts:1-7](), [plugin/pi/index.ts:25-45](), [plugin/pi/index.ts:88-114](), [plugin/pi/README.md:22-29]()

### Natural-language responsibilities mapped to code entities

This map connects the integration’s main responsibilities to names that can be searched in the source. The extension imports `extractCompactedSummary` and `buildRecoveryNotice` for compaction recovery, and defines the native tool-name set in `ENGRAM_TOOLS`.[plugin/pi/index.ts:13-19]()[plugin/pi/index.ts:88-114]()

**Diagram: Responsibilities and implementation symbols**

```mermaid
flowchart TB
    "Pi session lifecycle" --> "session_start"
    "Pi session lifecycle" --> "session_shutdown"
    "Session registration diagnostics" --> "traceSessionRegistration"
    "HTTP authentication headers" --> "transportHeaders"
    "Session-owned server" --> "startOwnedTransport"
    "Memory tool set" --> "ENGRAM_TOOLS"
    "Compaction recovery" --> "extractCompactedSummary"
    "Compaction recovery" --> "buildRecoveryNotice"
    "Private-data filtering" --> "redactPrivateTags"
    "Private-data filtering" --> "redactUrlPath"
    "Private-data filtering" --> "redactValue"
    "Tool call display" --> "renderCallText"
    "Tool result display" --> "renderResultText"
```

Sources: [plugin/pi/index.ts:13-19](), [plugin/pi/index.ts:36-45](), [plugin/pi/index.ts:54-67](), [plugin/pi/index.ts:88-114]()

## Key Components

### TypeScript adapter (`plugin/pi/index.ts`)

`plugin/pi/index.ts` is described as a thin adapter between Pi session events and an Engram HTTP server. The Go binary retains responsibility for persistence, while MCP tools are configured separately through Pi’s built-in MCP support.[plugin/pi/index.ts:1-7]()

Transport configuration is read from environment variables. `ENGRAM_PORT` defaults to `7437`; `ENGRAM_URL` can specify an endpoint; `ENGRAM_HTTP_TOKEN` supplies a bearer token for shared mode; and `ENGRAM_SERVER_MODE` selects the server mode. The literal value `session-owned` enables owned mode. Other supplied values are rejected by `transportHeaders` with a deterministic startup error.[plugin/pi/index.ts:21-45]()

The adapter’s timeout constants distinguish writes, reads, observation recovery lookups, doctor requests, and session registration. Writes use a single-attempt policy: once dispatched, a timeout can leave the server-side outcome unknown.[plugin/pi/index.ts:69-87]()

Sources: [plugin/pi/index.ts:1-7](), [plugin/pi/index.ts:21-45](), [plugin/pi/index.ts:69-87]()

### Shared and session-owned transport

In shared mode, the extension selects the configured `ENGRAM_URL` or builds a local URL from `ENGRAM_PORT`. Without a configured HTTP token, requests do not include an authorization header; with one, the adapter uses a bearer token.[plugin/pi/index.ts:25-45]()

In session-owned mode, the extension starts a non-detached `engram serve --session-owned` child, supplies a fresh token, and waits for a validated readiness record before using the endpoint. The readiness record identifies the endpoint and child process but does not carry credentials. The child is bound to loopback, requires bearer authentication on HTTP routes, and uses its retained stdin pipe for EOF-bound shutdown.[plugin/pi/README.md:31-67]()

Shared daemons and managed external URLs are not stopped by companion shutdown. For the default shared-daemon path, the companion uses `engram run -d` when available, with a bounded capability probe and fallback behavior described in the package README.[plugin/pi/README.md:22-29]()[plugin/pi/README.md:40-46]()

**Diagram: Transport selection and ownership**

```mermaid
flowchart TD
    "ENGRAM_SERVER_MODE unset" --> "shared mode"
    "shared mode" --> "ENGRAM_URL or 127.0.0.1:ENGRAM_PORT"
    "shared mode" --> "optional ENGRAM_HTTP_TOKEN"
    "ENGRAM_SERVER_MODE=session-owned" --> "owned mode"
    "ENGRAM_SERVER_MODE other supplied value" --> "deterministic startup error"
    "owned mode" --> "spawn engram serve --session-owned"
    "owned mode" --> "fresh ENGRAM_TOKEN"
    "engram readiness record" --> "owned endpoint and child identity"
    "Pi companion shutdown" --> "close retained stdin pipe"
    "retained stdin EOF" --> "owned server cleanup"
```

Sources: [plugin/pi/index.ts:25-45](), [plugin/pi/README.md:31-67]()

### Lifecycle hooks and session registration

The adapter registers Pi lifecycle hooks and keeps session-registration tracing deliberately limited to allowlisted metadata. `traceSessionRegistration` writes diagnostics only when `ENGRAM_PI_SESSION_TRACE=1`; it avoids logging request bodies, identities, and errors.[plugin/pi/index.ts:53-67]()

The plugin’s tests exercise `session_start` and `session_shutdown` hooks, including registration and shutdown behavior. The shutdown test fixture verifies that a registered session is ended by the shutdown hook; the session-owned tests verify readiness and EOF delivery when the owning hook shuts down.[plugin/pi/test/project-provenance.test.mjs:79-89]()[plugin/pi/test/startup-lifecycle.test.mjs:95-116]()

Session registration is checked against the server acknowledgement. Tests cover timeout, unknown transport outcome, and an acknowledgement with an unrelated ID; these cases fail closed and do not proceed to passive capture.[plugin/pi/test/passive-capture.test.mjs:10-27]()[plugin/pi/test/passive-capture.test.mjs:76-95]()

Sources: [plugin/pi/index.ts:53-67](), [plugin/pi/test/project-provenance.test.mjs:79-89](), [plugin/pi/test/startup-lifecycle.test.mjs:95-116](), [plugin/pi/test/passive-capture.test.mjs:10-27](), [plugin/pi/test/passive-capture.test.mjs:76-95]()

### Native memory tools

The extension declares a set of native Pi memory tools in `ENGRAM_TOOLS`. The names include search and save operations, session operations, project and diagnostic operations, passive capture, review, and conflict-related tools. `ENGRAM_DEFERRED_TOOLS` marks a subset for deferred exposure rather than normal per-turn declarations.[plugin/pi/index.ts:88-129]()

The injected `MEMORY_INSTRUCTIONS` defines a mandatory memory protocol. Its opening requires searching before writing and says that memories should be treated as evolving topics rather than log entries.[plugin/pi/index.ts:131-141]()

| Tool group | Names in `ENGRAM_TOOLS` |
|---|---|
| Search and retrieval | `mem_search`, `mem_search_prompts`, `mem_context`, `mem_get_observation` |
| Memory writes and maintenance | `mem_save`, `mem_update`, `mem_consolidate`, `mem_suggest_topic_key`, `mem_pin`, `mem_unpin` |
| Prompt and session lifecycle | `mem_save_prompt`, `mem_session_summary`, `mem_session_finalize`, `mem_session_start`, `mem_session_end` |
| Project and diagnostics | `mem_current_project`, `mem_list_projects`, `mem_doctor` |
| Capture and review | `mem_capture_passive`, `mem_review` |
| Judgement and comparison | `mem_judge`, `mem_judge_many`, `mem_compare` |

Sources: [plugin/pi/index.ts:88-141]()

The tool display helper `memory-tool-chrome.js` maps tool names to readable labels, selects compact argument values, and renders concise result statuses. For example, it summarizes search result counts and save outcomes; expanded rendering can include the returned text or formatted data.[plugin/pi/memory-tool-chrome.js:1-27]()[plugin/pi/memory-tool-chrome.js:29-60]()[plugin/pi/memory-tool-chrome.js:119-167]()

Sources: [plugin/pi/memory-tool-chrome.js:1-27](), [plugin/pi/memory-tool-chrome.js:29-60](), [plugin/pi/memory-tool-chrome.js:119-167]()

### HTTP requests, project provenance, and write outcomes

Lifecycle and tool operations use the extension’s HTTP transport. Project detection and writes preserve provenance evidence such as the detected source and Pi working directory; an explicit project override is represented distinctly from inferred project evidence.[plugin/pi/test/project-provenance.test.mjs:41-77]()

Writes are not blindly replayed after dispatch. Tests verify that a delayed observation response produces an error whose outcome is marked unknown, warns against blindly retrying, and makes only one request. A confirmed response within the tested timeout succeeds.[plugin/pi/test/timeout-semantics.test.mjs:23-29]()[plugin/pi/test/timeout-semantics.test.mjs:40-60]()

**Diagram: Tool and lifecycle data flow**

```mermaid
sequenceDiagram
    participant "Pi" as "Pi runtime"
    participant "Adapter" as "plugin/pi/index.ts"
    participant "HTTP" as "Engram HTTP server"

    "Pi"->>"Adapter": "lifecycle event or native mem_* call"
    "Adapter"->>"HTTP": "GET /project/current or POST session/observation/prompt route"
    "HTTP"-->>"Adapter": "HTTP acknowledgement or error"
    "Adapter"-->>"Pi": "tool result, status, or lifecycle warning"
    Note over "Adapter","HTTP": "A dispatched write is single-attempt; timeout can mean unknown outcome"
```

Sources: [plugin/pi/index.ts:1-7](), [plugin/pi/index.ts:69-87](), [plugin/pi/test/project-provenance.test.mjs:41-89](), [plugin/pi/test/timeout-semantics.test.mjs:23-60]()

## Compaction Recovery

The adapter imports `ArchiveOutcome`, `buildRecoveryNotice`, and `extractCompactedSummary` from `compaction-recovery.js`, making compaction recovery an explicit part of the Pi integration.[plugin/pi/index.ts:16-17]()

The recovery helpers provide the adapter with a compacted-summary extraction path and a notice-building path. Their detailed extraction rules and event-hook behavior are implemented in `plugin/pi/compaction-recovery.js`; the supplied source excerpt identifies the imports but does not include that module’s implementation.[plugin/pi/index.ts:16-17]()

Sources: [plugin/pi/index.ts:16-17]()

## Passive Capture and Redaction

Passive capture is invoked through Pi’s `tool_execution_end` lifecycle event. The test coverage shows that eligible non-Engram tool results can be submitted to `/observations/passive` with the session ID, content, source tool name, project, and project provenance. Engram-native tool results are excluded from passive scanning.[plugin/pi/test/passive-capture.test.mjs:98-123]()

The tests also cover serializable object results and the exclusion of undefined, short, or unserializable results. Before submission, private-tag content is redacted; the fixture verifies that text inside `<private>...</private>` becomes `[REDACTED]`.[plugin/pi/test/passive-capture.test.mjs:98-115]()[plugin/pi/test/passive-capture.test.mjs:125-144]()

The adapter imports `redactPrivateTags`, `redactUrlPath`, and `redactValue` from `private-redaction.js` for privacy handling.[plugin/pi/index.ts:16-19]()

Sources: [plugin/pi/index.ts:16-19](), [plugin/pi/test/passive-capture.test.mjs:98-144]()

## The `pi-engram` CLI

The package README identifies `gentle-engram` as the Pi companion package and documents its runtime and transport behavior. The supplied file excerpts do not include the `pi-engram` CLI implementation or its command definitions, so CLI command details are not specified here.[plugin/pi/README.md:1-20]()

Sources: [plugin/pi/README.md:1-20]()

---

# Page: Memory Tools Reference

# Memory Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [internal/mcp/agent_contract_pi.go](internal/mcp/agent_contract_pi.go)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/mcp/prompt_workspace.go](internal/mcp/prompt_workspace.go)
- [internal/mcp/prompt_workspace_test.go](internal/mcp/prompt_workspace_test.go)
- [internal/mcp/testdata/tool-contract-v1.json](internal/mcp/testdata/tool-contract-v1.json)
- [internal/mcp/tool_contract_test.go](internal/mcp/tool_contract_test.go)
- [internal/mcp/tool_contract_update_test.go](internal/mcp/tool_contract_update_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



## Purpose and scope

This page describes the MCP tool surface that can be established from the supplied code excerpts: the MCP server’s tool-profile model, selected input schemas in the v1 contract fixture, and how that fixture relates to the live registrations. The excerpts do not include the tool-registration and handler definitions needed to verify every tool’s complete parameter schema or execution path; accordingly, this page does not infer missing details. [internal/mcp/mcp.go:1-14]()[DOCS.md:59-63]()[internal/mcp/testdata/tool-contract-v1.json:1-153]()

Sources: [internal/mcp/mcp.go:1-14](), [DOCS.md:59-63](), [internal/mcp/testdata/tool-contract-v1.json:1-153]()

## Tool surface and profiles

Engram exposes its memory tools through an MCP server implemented in `internal/mcp`. The package describes stdio transport and profiles for selecting registered tools. Its introductory comments give a default of all 23 tools, an `agent` profile of 19 tools, an `admin` profile of 4 tools, and selection by individual tool names. Separately, the technical reference identifies the MCP inventory as 27 tools and names `internal/mcp/mcp.go` registrations plus `ProfileAgent` and `ProfileAdmin` as the code authority. These counts conflict in the supplied excerpts; consult the live registrations before relying on either count. [internal/mcp/mcp.go:1-14]()[DOCS.md:20-22]()[DOCS.md:59-63]()

| Profile or selection | Description supported by the supplied sources |
|---|---|
| Default | The package comment says `engram mcp` exposes all 23 tools. [internal/mcp/mcp.go:7-14]() |
| `agent` | The package comment says `engram mcp --tools=agent` exposes 19 tools used by agents. [internal/mcp/mcp.go:7-14]() |
| `admin` | The package comment says `engram mcp --tools=admin` exposes 4 tools for TUI/CLI use. [internal/mcp/mcp.go:7-14]() |
| Combined profiles | The package comment documents `--tools=agent,admin`. [internal/mcp/mcp.go:7-14]() |
| Individual names | The package comment documents `--tools=mem_save,mem_search`. [internal/mcp/mcp.go:7-14]() |

The v1 fixture is a schema baseline, not by itself a complete description of profile membership or tool behavior. `TestObserveMCPToolContract` obtains live tools from `NewServer(...).ListTools()` and observes the registrations; the fixture-writer test also derives its live input from that list. [internal/mcp/tool_contract_test.go:84-100]()[internal/mcp/tool_contract_update_test.go:13-30]()

Sources: [internal/mcp/mcp.go:7-14](), [DOCS.md:20-22](), [DOCS.md:59-63](), [internal/mcp/tool_contract_test.go:84-100](), [internal/mcp/tool_contract_update_test.go:13-30]()

## From agent intent to code entities

The first diagram maps a request expressed in natural-language terms to the code entities established in the excerpts. It does not assert which handler implements an individual tool: the supplied `mcp.go` excerpt defines the package and configuration but does not show registrations or handlers. [internal/mcp/mcp.go:1-14]()[internal/mcp/mcp.go:46-73]()

**Diagram: MCP request and tool-contract authority**

```mermaid
flowchart LR
    Intent["Agent asks to save or search memory"]
    MCP["MCP stdio server"]
    Config["MCPConfig"]
    Registry["NewServer and ListTools"]
    Contract["tool-contract-v1.json"]
    Store["internal/store.Store"]

    Intent --> MCP
    MCP --> Config
    MCP --> Registry
    Registry --> Contract
    MCP -. "store is an imported dependency" .-> Store
```

Sources: [internal/mcp/mcp.go:1-5](), [internal/mcp/mcp.go:31-38](), [internal/mcp/mcp.go:46-73](), [internal/mcp/tool_contract_test.go:84-100](), [internal/mcp/testdata/tool-contract-v1.json:1-3]()

The second diagram shows the contract-checking path: the live server’s tool registrations are observed by a test, while the Pi input-schema verifier compares a serialized registration capture with the Go agent contract and applies explicit projections. This is schema-shape validation; the verifier explicitly does not establish semantic or release parity. [internal/mcp/tool_contract_test.go:84-100]()[internal/mcp/agent_contract_pi.go:13-16]()

**Diagram: live registrations and schema verification**

```mermaid
flowchart LR
    AgentIntent["Agent invokes a named mem_* operation"]
    NewServer["NewServer"]
    ListTools["ListTools"]
    Observe["observeMCPToolContract"]
    Fixture["tool-contract-v1.json"]
    Capture["Serialized Pi registrations"]
    Verify["VerifyPiInputSchemas"]
    GoContract["AgentContractJSON"]
    Projection["piInputProjection"]

    AgentIntent --> NewServer
    NewServer --> ListTools
    ListTools --> Observe
    Observe --> Fixture
    Capture --> Verify
    GoContract --> Verify
    Verify --> Projection
```

Sources: [internal/mcp/tool_contract_test.go:84-100](), [internal/mcp/testdata/tool-contract-v1.json:1-3](), [internal/mcp/agent_contract_pi.go:13-16](), [internal/mcp/agent_contract_pi.go:41-72](), [internal/mcp/agent_contract_pi.go:75-205]()

## Input schemas in the supplied v1 fixture

The following table transcribes only schemas visible in the supplied fixture excerpt. “Required” lists fields the fixture marks as required; unlisted fields shown in the excerpt are optional. The fixture sets `additionalProperties` to `true` on the listed object schemas, so these fixture entries do not declare unknown properties forbidden. The fixture alone does not establish runtime validation behavior. [internal/mcp/testdata/tool-contract-v1.json:1-153]()

| Tool | Required parameters | Other listed parameters |
|---|---|---|
| `mem_capture_passive` | `content` (string) | `session_id` (string), `source` (string) [internal/mcp/testdata/tool-contract-v1.json:4-12]() |
| `mem_compare` | `confidence` (number), `memory_id_a` (number), `memory_id_b` (number), `reasoning` (string), `relation` (string) | `model` (string) [internal/mcp/testdata/tool-contract-v1.json:13-24]() |
| `mem_consolidate` | `expected_project` (string), `ids_to_delete` (array of integers), `new_content` (string), `new_title` (string) | `confirm` (boolean), `fingerprint` (string), `topic_key` (string), `type` (string) [internal/mcp/testdata/tool-contract-v1.json:25-41]() |
| `mem_context` | None listed | `compact` (boolean), `max_bytes` (number), `project` (string), `scope` (string) [internal/mcp/testdata/tool-contract-v1.json:42-50]() |
| `mem_current_project` | None listed | No properties listed in the excerpt. [internal/mcp/testdata/tool-contract-v1.json:51]() |
| `mem_delete` | `id` (number) | `hard_delete` (boolean) [internal/mcp/testdata/tool-contract-v1.json:52-59]() |
| `mem_doctor` | None listed | `check` (string), `project` (string) [internal/mcp/testdata/tool-contract-v1.json:60-66]() |
| `mem_get_observation` | `id` (number) | `history_cursor` (number), `include_history` (boolean), `project` (string) [internal/mcp/testdata/tool-contract-v1.json:67-76]() |
| `mem_judge` | `judgment_id` (string), `relation` (string) | `confidence` (number), `evidence` (string), `reason` (string), `session_id` (string) [internal/mcp/testdata/tool-contract-v1.json:77-88]() |
| `mem_list_projects` | None listed | No properties listed in the excerpt. [internal/mcp/testdata/tool-contract-v1.json:89]() |
| `mem_merge_projects` | `from` (string), `to` (string) | None listed. [internal/mcp/testdata/tool-contract-v1.json:90-97]() |
| `mem_pin` | `id` (number) | None listed. [internal/mcp/testdata/tool-contract-v1.json:98-104]() |
| `mem_review` | `action` (string) | `id` (number), `limit` (number), `observation_id` (number), `project` (string) [internal/mcp/testdata/tool-contract-v1.json:105-115]() |
| `mem_save` | `title` (string) | `capture_prompt` (boolean), `content` (string), `observation` (string), `org` (string), `project` (string), `project_choice_reason` (string), `recovery_token` (string), `scope` (string), `session_id` (string), `topic_key` (string), `type` (string) [internal/mcp/testdata/tool-contract-v1.json:116-133]() |
| `mem_save_prompt` | `content` (string) | `project` (string), `project_choice_reason` (string), `recovery_token` (string), `session_id` (string) [internal/mcp/testdata/tool-contract-v1.json:134-144]() |
| `mem_search` | None listed in the supplied excerpt | The excerpt begins its properties at line 145 and is cut off at line 153; the complete schema is not available here. [internal/mcp/testdata/tool-contract-v1.json:145-153]() |

Sources: [internal/mcp/testdata/tool-contract-v1.json:1-153]()

## Handler and storage flow

The MCP package imports `internal/store`, and its package comment describes the server as exposing Engram memory tools over stdio. The supplied excerpts do not show the tool-registration calls or handler implementations, so they do not support a tool-by-tool account of argument parsing, validation, store calls, response envelopes, or error mapping. The only concrete live-registration path shown is in tests: `NewServer(...).ListTools()` supplies the registrations to `observeMCPToolContract`. [internal/mcp/mcp.go:1-5]()[internal/mcp/mcp.go:31-38]()[internal/mcp/tool_contract_test.go:84-100]()

```mermaid
sequenceDiagram
    participant Client as "MCP client"
    participant Server as "internal/mcp server"
    participant Registry as "NewServer and ListTools"
    participant Store as "internal/store.Store"
    Client->>Server: "Invoke named tool"
    Server->>Store: "Handler-to-store call not shown in supplied excerpts"
    Server-->>Client: "Tool result format not shown in supplied excerpts"
    Registry-->>Server: "Live tool registrations"
```

Sources: [internal/mcp/mcp.go:1-5](), [internal/mcp/mcp.go:31-38](), [internal/mcp/tool_contract_test.go:84-100]()

## Contract checks and compatibility boundaries

`TestObserveMCPToolContract` checks that `observeMCPToolContract` accounts for every tool returned by `ListTools()`. The contract test helpers decode and normalize schema data, rejecting malformed JSON, duplicate members, and unsupported schema keywords in the cases covered by the tests. [internal/mcp/tool_contract_test.go:84-100]()[internal/mcp/tool_contract_test.go:112-127]()[internal/mcp/tool_contract_test.go:129-176]()

`VerifyPiInputSchemas` validates a serialized set of Pi registrations against `AgentContractJSON()`, applies `piInputProjection`, and compares projected input-schema shapes. Its documentation states that this is pure schema checking and grants no semantic or release parity. The projection has explicit transformations for selected tool inputs, including host-owned identity fields and `mem_context.max_bytes`; these are Pi-specific input projections, not a general claim that every MCP and native tool behaves identically. [internal/mcp/agent_contract_pi.go:13-16]()[internal/mcp/agent_contract_pi.go:41-72]()[internal/mcp/agent_contract_pi.go:75-80]()[internal/mcp/agent_contract_pi.go:146-179]()

The v1 fixture is treated as a compatibility baseline: `DOCS.md` identifies it as test-enforced and says it should change only when compatibility is intentionally changed. The fixture writer is guarded against CI writes and refuses incompatible v1 promotion. [DOCS.md:59-63]()[internal/mcp/tool_contract_update_test.go:13-30]()[internal/mcp/tool_contract_update_test.go:58-84]()

Sources: [internal/mcp/tool_contract_test.go:84-100](), [internal/mcp/tool_contract_test.go:112-176](), [internal/mcp/agent_contract_pi.go:13-16](), [internal/mcp/agent_contract_pi.go:41-80](), [internal/mcp/agent_contract_pi.go:146-179](), [DOCS.md:59-63](), [internal/mcp/tool_contract_update_test.go:13-30](), [internal/mcp/tool_contract_update_test.go:58-84]()

## Write truncation behavior verified by tests

The MCP tests exercise byte truncation for `mem_save`, `mem_update`, and `mem_save_prompt`. They assert that persisted content remains valid UTF-8 and that results include truncation metadata with `original_bytes`, `limit_bytes`, and `truncated`. This documents tested behavior for those write paths, not the full handler implementation or the schemas of every tool. [internal/mcp/mcp_test.go:110-116]()[internal/mcp/mcp_test.go:118-205]()

Sources: [internal/mcp/mcp_test.go:110-116](), [internal/mcp/mcp_test.go:118-205]()

---

# Page: Agent and Runtime Contracts

# Agent and Runtime Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/adapter-ci-evidence.mjs](.github/scripts/adapter-ci-evidence.mjs)
- [docs/AGENT-CONTRACT.md](docs/AGENT-CONTRACT.md)
- [docs/PI-TOOL-PROJECTIONS.md](docs/PI-TOOL-PROJECTIONS.md)
- [docs/RUNTIME-CONTRACT.md](docs/RUNTIME-CONTRACT.md)
- [docs/contracts/agent-contract-v1.json](docs/contracts/agent-contract-v1.json)
- [internal/mcp/agent_contract.go](internal/mcp/agent_contract.go)
- [internal/mcp/agent_contract_pi.go](internal/mcp/agent_contract_pi.go)
- [internal/mcp/agent_contract_test.go](internal/mcp/agent_contract_test.go)
- [internal/mcp/prompt_workspace.go](internal/mcp/prompt_workspace.go)
- [internal/mcp/prompt_workspace_test.go](internal/mcp/prompt_workspace_test.go)
- [internal/mcp/review_project_contract_test.go](internal/mcp/review_project_contract_test.go)
- [internal/mcp/testdata/agent-contract-canonical-v1.json](internal/mcp/testdata/agent-contract-canonical-v1.json)
- [internal/mcp/testdata/tool-contract-v1.json](internal/mcp/testdata/tool-contract-v1.json)
- [internal/mcp/tool_contract_test.go](internal/mcp/tool_contract_test.go)
- [internal/mcp/tool_contract_update_test.go](internal/mcp/tool_contract_update_test.go)
- [internal/server/project_org_test.go](internal/server/project_org_test.go)
- [internal/server/review_project_contract_test.go](internal/server/review_project_contract_test.go)
- [internal/store/review_project_guard_test.go](internal/store/review_project_guard_test.go)
- [plugin/pi/runtime-contract.js](plugin/pi/runtime-contract.js)
- [plugin/pi/test/org-inheritance.test.mjs](plugin/pi/test/org-inheritance.test.mjs)
- [plugin/pi/test/pinned-startup.test.mjs](plugin/pi/test/pinned-startup.test.mjs)
- [plugin/pi/test/real-agent-workflows.test.mjs](plugin/pi/test/real-agent-workflows.test.mjs)
- [plugin/pi/test/real-workflows-package.test.mjs](plugin/pi/test/real-workflows-package.test.mjs)
- [plugin/pi/test/runtime-contract.test.mjs](plugin/pi/test/runtime-contract.test.mjs)
- [plugin/pi/test/support/runtime-path-binary/main.go](plugin/pi/test/support/runtime-path-binary/main.go)
- [tools/agent-contract/canonical-vector.test.mjs](tools/agent-contract/canonical-vector.test.mjs)
- [tools/agent-contract/main_test.go](tools/agent-contract/main_test.go)

</details>



## Purpose and scope

This page describes Engram’s versioned agent and runtime contract artifacts, how MCP tool schemas are checked against test vectors, how Pi projects the Go-owned agent surface, and how the Pi adapter qualifies a server before dispatch. These artifacts document different boundaries: the agent contract is an MCP foundation, while the runtime contract describes Go HTTP handler bindings used by Pi’s runtime comparison. Neither artifact alone establishes semantic parity or release readiness. [docs/AGENT-CONTRACT.md:3-10](); [docs/RUNTIME-CONTRACT.md:3-5](); [docs/PI-TOOL-PROJECTIONS.md:3-11]()

Sources: [docs/AGENT-CONTRACT.md:3-10](); [docs/RUNTIME-CONTRACT.md:3-5](); [docs/PI-TOOL-PROJECTIONS.md:3-11]()

## Contract boundaries and authority

Engram separates three related but non-interchangeable artifacts:

| Artifact | Authority and purpose | What it does not establish |
| --- | --- | --- |
| `docs/contracts/agent-contract-v1.json` | A versioned description of the Go MCP `agent` profile: operations, input schemas, annotations, semantic rules, projection metadata, and a digest. Its status is `mcp-foundation`. [docs/AGENT-CONTRACT.md:3-10](); [docs/AGENT-CONTRACT.md:76-92]() | Runtime negotiation, Pi parity, or compatibility with an installed host. [docs/AGENT-CONTRACT.md:3-10](); [docs/AGENT-CONTRACT.md:73-74]() |
| `GET /runtime-contract` | A read-only Go-owned projection of selected existing HTTP handler bindings, consumed by Pi’s exact-only runtime comparison. [docs/RUNTIME-CONTRACT.md:3-5](); [docs/RUNTIME-CONTRACT.md:9-25]() | MCP or TypeBox schema equivalence, semantic parity, or release approval. [docs/RUNTIME-CONTRACT.md:70-74]() |
| `internal/mcp/testdata/tool-contract-v1.json` | A versioned fixture for normalized MCP tool schemas, including tool names, property types, required fields, and additional-property behavior. [internal/mcp/testdata/tool-contract-v1.json:1-24](); [internal/mcp/testdata/tool-contract-v1.json:116-153]() | Full operation semantics or a replacement for the Go-owned agent contract. The fixture excerpt describes schemas, while the agent contract includes semantic metadata. [internal/mcp/testdata/tool-contract-v1.json:1-24](); [docs/AGENT-CONTRACT.md:76-92]() |

The agent contract is generated from live Go MCP registrations and the separately declared semantics map. `AgentContractJSON()` constructs an MCP server, registers the `ProfileAgent` tools, checks that profile, registration, and semantics inventories agree, and serializes the registered tool descriptions, schemas, and annotations alongside operation semantics. It does not open a store, invoke handlers, or start a write worker. [internal/mcp/agent_contract.go:13-23](); [internal/mcp/agent_contract.go:25-47]()

The generated document identifies itself as `engram.agent-contract/v1`, revision `1`, status `mcp-foundation`, and profile `agent`. The profile is not the MCP `all` default. The contract digest is lowercase SHA-256 over the complete unsigned canonical document, excluding only the `digest` field. [internal/mcp/agent_contract.go:48-70](); [docs/AGENT-CONTRACT.md:76-92]()

The runtime projection has a separate identity: `engram.pi-http-runtime/v1`, revision `1`, and status `pi-http-server-contract`. Its 31 selected handler bindings describe 22 operation names, plus supporting routes. It includes a dynamic `instance_id` in the response, but excludes that value and release version from the digest. [docs/RUNTIME-CONTRACT.md:9-30]()

Sources: [internal/mcp/agent_contract.go:13-70](); [docs/AGENT-CONTRACT.md:3-10](); [docs/AGENT-CONTRACT.md:76-92](); [docs/RUNTIME-CONTRACT.md:9-30](); [internal/mcp/testdata/tool-contract-v1.json:1-24]()

### Natural language to code entities: contract generation

The names below connect contract concepts to the concrete implementation and artifacts that define them.

**Diagram: Agent contract generation path**

```mermaid
flowchart LR
    ProfileAgent["ProfileAgent"] --> registerTools["registerToolsWithQueue"]
    registerTools --> listTools["srv.ListTools"]
    listTools --> AgentContractJSON["AgentContractJSON"]
    semantics["agentContractSemantics"] --> AgentContractJSON
    AgentContractJSON --> canonicalContractJSON["canonicalContractJSON"]
    canonicalContractJSON --> digest["SHA-256 digest"]
    digest --> artifact["docs/contracts/agent-contract-v1.json"]
    AgentContractJSON --> generator["tools/agent-contract"]
    generator --> artifact
```

`AgentContractJSON()` takes operation inventory and registered tool definitions from the Go MCP profile, and semantic rules from `agentContractSemantics`. `canonicalContractJSON()` produces the bytes used for the digest; the generator writes the resulting document to the checked-in artifact. [internal/mcp/agent_contract.go:13-23](); [internal/mcp/agent_contract.go:25-70](); [internal/mcp/agent_contract.go:101-115]()

Sources: [internal/mcp/agent_contract.go:13-23](); [internal/mcp/agent_contract.go:25-70](); [internal/mcp/agent_contract.go:101-115]()

### Natural language to code entities: runtime qualification

Pi compares the server’s runtime metadata with the generated projection. The runtime contract documents that Pi requalifies before readiness, each memory dispatch and retry, and observation result lookup or replay. Qualification uses a private binding that retains the configured URL, effective credential, and dynamic instance; contract metadata does not replace local ownership checks. [docs/RUNTIME-CONTRACT.md:76-93]()

**Diagram: Runtime metadata from Go handler projection to Pi adapter**

```mermaid
flowchart LR
    runtimeContract["GET /runtime-contract"] --> runtimeProjection["RuntimeContractProjection"]
    runtimeProjection --> runtimeArtifact["plugin/pi/runtime-contract.json"]
    runtimeArtifact --> runtimeComparison["Pi exact-only runtime comparison"]
    runtimeComparison --> privateBinding["private binding: URL, credential, instance"]
    privateBinding --> dispatch["Pi memory dispatch and retry"]
    privateBinding --> lookup["observation result lookup or replay"]
    explicitURL["explicit URL"] --> ownershipCheck["local ownership checks"]
    privateBinding --> ownershipCheck
```

The Go endpoint exposes a read-only projection; the generator calls `server.RuntimeContractProjection()` without opening a store or starting a server. The generated Pi artifact excludes HTTP-only `instance_id`. A server’s instance ID identifies its configured server/store, not remote attestation or proof of local ownership. [docs/RUNTIME-CONTRACT.md:3-5](); [docs/RUNTIME-CONTRACT.md:42-45](); [docs/RUNTIME-CONTRACT.md:47-68](); [docs/RUNTIME-CONTRACT.md:76-93]()

Sources: [docs/RUNTIME-CONTRACT.md:3-5](); [docs/RUNTIME-CONTRACT.md:42-45](); [docs/RUNTIME-CONTRACT.md:47-68](); [docs/RUNTIME-CONTRACT.md:76-93]()

## Agent contract: versioning, generation, and digest

`docs/contracts/agent-contract-v1.json` is a checked-in, versioned snapshot of the current Go-owned MCP agent profile. Its `contract_id` is `engram.agent-contract/v1`; `revision` is an explicit semantic revision, not binary or npm SemVer. Its `digest` covers descriptions, schemas, annotations, semantics, status, and revision, but not itself. [docs/AGENT-CONTRACT.md:76-92]()

The generator is declared with `go:generate` in `internal/mcp/agent_contract.go`. The documented workflow regenerates with `go generate ./internal/mcp`, checks freshness with `go run ./tools/agent-contract -check`, and tests the MCP and generator packages. The generator uses Go registration metadata and does not open SQLite, invoke handlers, or start write workers. Check mode is read-only: missing or stale artifacts return exit code `1` with a diagnostic. [internal/mcp/agent_contract.go:13-14](); [docs/AGENT-CONTRACT.md:12-26]()

Canonicalization uses Go `encoding/json`, not RFC 8785/JCS. Object keys are sorted, arrays retain order, and numbers are preserved with `json.Number`, rather than converted through floating point. The digest is calculated from compact unsigned JSON bytes; the checked-in artifact is pretty-printed with a final newline, which is not part of the hash input. [internal/mcp/agent_contract.go:101-115](); [docs/AGENT-CONTRACT.md:87-92](); [docs/AGENT-CONTRACT.md:94-120]()

Cross-language canonicalization vectors pin the input JSON, exact unsigned `canonical_utf8` text, and SHA-256 digest. They cover string escaping, Unicode key ordering, array order, and number tokens including `1e+02`, `-0`, and an integer beyond JavaScript’s exact integer range. These synthetic vectors test encoding; they are not live MCP inventories. [docs/AGENT-CONTRACT.md:122-130]()

Sources: [internal/mcp/agent_contract.go:13-14](); [internal/mcp/agent_contract.go:101-115](); [docs/AGENT-CONTRACT.md:12-26](); [docs/AGENT-CONTRACT.md:76-92](); [docs/AGENT-CONTRACT.md:94-120](); [docs/AGENT-CONTRACT.md:122-130]()

## MCP tool-contract test vectors

`internal/mcp/tool_contract_test.go` defines the normalized schema representation used by its contract tests: types, properties, required fields, array items, enum values, and whether additional properties are allowed. [internal/mcp/tool_contract_test.go:17-24]()

The schema decoder uses `json.Decoder.UseNumber()` and recursively builds JSON values. It rejects duplicate object members, malformed JSON, and trailing JSON values. Duplicate-member errors include a JSON Pointer path; the tests cover root, nested property, array-item, and array-entry duplicates. Preserving `json.Number` is tested with a decimal and a large integer. [internal/mcp/tool_contract_test.go:26-53](); [internal/mcp/tool_contract_test.go:112-169]()

`normalizeMCPToolContract()` decodes a schema and passes it to `normalizeMCPToolSchema()`. The tests specify supported recursive structures and reject missing types, unknown schema keywords, malformed `properties`, invalid `required` entries, tuple-style `items`, and schema-valued `additionalProperties`. The cases also check escaped JSON Pointer components. [internal/mcp/tool_contract_test.go:55-82](); [internal/mcp/tool_contract_test.go:171-205]()

The test fixture is identified as `engram.mcp-tool-contract/v1`. The visible entries include `mem_capture_passive`, `mem_compare`, `mem_consolidate`, `mem_context`, `mem_current_project`, `mem_delete`, `mem_doctor`, `mem_get_observation`, `mem_judge`, `mem_list_projects`, `mem_merge_projects`, `mem_pin`, `mem_review`, `mem_save`, `mem_save_prompt`, and `mem_search`. For example, the fixture requires `content` for `mem_capture_passive`, requires `memory_id_a`, `memory_id_b`, `reasoning`, and `relation` for `mem_compare`, and requires `title` for `mem_save`. [internal/mcp/testdata/tool-contract-v1.json:1-24](); [internal/mcp/testdata/tool-contract-v1.json:42-59](); [internal/mcp/testdata/tool-contract-v1.json:67-104](); [internal/mcp/testdata/tool-contract-v1.json:116-153]()

`TestObserveMCPToolContract` observes the live `NewServer(...).ListTools()` registry and verifies that every registered tool is present in the normalized observation. This connects the fixture checks to the server’s live tool definitions rather than testing only standalone schema examples. [internal/mcp/tool_contract_test.go:84-101]()

The update test is explicitly gated by the `mcp_contract_update` build tag. Its writer refuses to run in CI, refuses to overwrite an existing fixture during `initial-v1`, and requires an existing compatible fixture for `promote-v1`; it validates the formatted fixture before replacing the target. [internal/mcp/tool_contract_update_test.go:1-2](); [internal/mcp/tool_contract_update_test.go:13-32](); [internal/mcp/tool_contract_update_test.go:58-103]()

Sources: [internal/mcp/tool_contract_test.go:17-24](); [internal/mcp/tool_contract_test.go:26-53](); [internal/mcp/tool_contract_test.go:55-82](); [internal/mcp/tool_contract_test.go:84-101](); [internal/mcp/tool_contract_test.go:112-205](); [internal/mcp/testdata/tool-contract-v1.json:1-24](); [internal/mcp/testdata/tool-contract-v1.json:42-59](); [internal/mcp/testdata/tool-contract-v1.json:67-104](); [internal/mcp/testdata/tool-contract-v1.json:116-153](); [internal/mcp/tool_contract_update_test.go:1-2](); [internal/mcp/tool_contract_update_test.go:13-32](); [internal/mcp/tool_contract_update_test.go:58-103]()

## Pi tool projections and parity limits

Go MCP definitions and HTTP handlers own the contracts and the agent/admin boundary. Pi’s schemas and dispatch are projections. The Pi inventory is intended to match Go’s `ProfileAgent`, and the registration regression compares the public native inventory against the current Go profile rather than freezing a second tool list. [docs/PI-TOOL-PROJECTIONS.md:5-11]()

Pi schemas describe model inputs, not every HTTP field. The adapter supplies project and session context and applies its own redaction, cancellation, timeout, and error policy; Go validates the received request. Optional fields generally preserve omission, with documented defaults as exceptions. `false` and zero are not treated as omission. [docs/PI-TOOL-PROJECTIONS.md:7-11]()

The contract’s operation semantics record transport differences and policy boundaries. For example, `mem_capture_passive` documents different default source labels for MCP and Pi, and Pi’s requirement for acknowledged host attribution. `mem_compare` documents that the HTTP decoding path requires integer IDs while the MCP handler converts numeric IDs to `int64`. These are explicit differences, not a declaration of parity. [docs/contracts/agent-contract-v1.json:34-50](); [docs/contracts/agent-contract-v1.json:98-112]()

The native Pi surface does not provide an administrative opt-in profile. Tools such as `mem_delete`, `mem_stats`, `mem_timeline`, and `mem_merge_projects` require deliberate administrative access in MCP; retained internal dispatchers or chrome entries do not register tools or authorize access. [docs/PI-TOOL-PROJECTIONS.md:5-11]()

Pi’s projection verification is deliberately scoped. `VerifyPiInputSchemas` accepts serialized registrations and compares inventory and base schemas against live `AgentContractJSON`/`ProfileAgent`; it does not use another registry or an expected-schema fixture. A successful comparison means scope-only shape acceptance, not semantic parity, installed-host compatibility, or release eligibility. [docs/PI-TOOL-PROJECTIONS.md:41-49]()

The real-schema diagnostic is separate from artifact generation and reads the checked-in agent contract; it does not regenerate it. Its output is explicitly diagnostic-only, and a zero exit status is not a parity certificate. Structural comparison does not infer semantic equivalence, and the current source can have expected differences. [docs/PI-TOOL-PROJECTIONS.md:13-39]()

Sources: [docs/PI-TOOL-PROJECTIONS.md:5-11](); [docs/PI-TOOL-PROJECTIONS.md:13-39](); [docs/PI-TOOL-PROJECTIONS.md:41-49](); [docs/contracts/agent-contract-v1.json:34-50](); [docs/contracts/agent-contract-v1.json:98-112]()

## Runtime contract: Go HTTP projection

`GET /runtime-contract` exposes a read-only projection for the default Pi HTTP adapter. A typed registry in `internal/server/runtime_contract.go` describes selected existing handler bindings and configured-token wrappers; the projection does not change Store algorithms, route paths, request limits, or error policies. [docs/RUNTIME-CONTRACT.md:3-11]()

The runtime response includes `contract_id`, `revision`, `status`, `digest`, `operations`, `supporting_routes`, and dynamic `instance_id`. The operation list describes the default Pi surface, while supporting bindings cover runtime-session resolution and end, prompt capture decisions, and compaction context. Composite operations list their actual bindings. [docs/RUNTIME-CONTRACT.md:13-25]()

The digest is SHA-256 over Go `encoding/json.Marshal` of the stable typed projection with `digest` omitted. Struct fields follow declared Go order, maps use Go JSON key order, and arrays retain their order. This is not the same canonicalization procedure as the agent contract’s `canonicalContractJSON()`. [docs/RUNTIME-CONTRACT.md:27-32](); [internal/mcp/agent_contract.go:101-115]()

Authentication follows existing endpoint policy. In session-owned mode, the existing bearer token is required for the runtime-contract handler; no new token or model-supplied authority is introduced. Metadata requests do not create observations, register sessions, or emit write notifications. [docs/RUNTIME-CONTRACT.md:34-45]()

The runtime artifact is generated from `server.RuntimeContractProjection()` by `tools/runtime-contract`. The generator does not open a store or start a server. Its `-check` mode compares exact artifact bytes without writing; missing or stale artifacts fail with a diagnostic. The generated artifact should not be edited by hand or treated as Pi negotiation. [docs/RUNTIME-CONTRACT.md:47-68]()

Sources: [docs/RUNTIME-CONTRACT.md:3-11](); [docs/RUNTIME-CONTRACT.md:13-32](); [docs/RUNTIME-CONTRACT.md:34-45](); [docs/RUNTIME-CONTRACT.md:47-68](); [internal/mcp/agent_contract.go:101-115]()

## How Pi qualifies a server before use

Pi packages `plugin/pi/runtime-contract.json` beside its comparison helper. Before readiness, each memory dispatch and retry, and observation result lookup or replay, the consumer requalifies the server. The contract states that the comparison is exact-only and rejects missing, malformed, older, unknown, or incompatible metadata; it does not fall back to SemVer or delegate digest authority to JavaScript. [docs/RUNTIME-CONTRACT.md:76-80]()

Qualification uses a private binding that retains the configured URL, effective shared or private credential, and dynamic instance. Metadata does not replace local ownership checks. An explicit URL skips local binary ownership and cannot authorize local recovery. [docs/RUNTIME-CONTRACT.md:80-83]()

Concurrent callers share a bounded probe: at most 64 KiB and three seconds for the whole probe. The probe is refreshed instead of cached indefinitely. Only definite connection refusal may enter the existing generation-bounded implicit recovery; HTTP, parsing, and compatibility failures cannot restart a server. A refusal that cannot be recovered remains transport-unavailable and schedules the existing read-only self-heal probe. [docs/RUNTIME-CONTRACT.md:84-90]()

Uncertain observation saves retain frozen destinations and cannot replay onto a new binding. This restriction prevents a changed qualification binding from becoming an implicit save destination after an uncertain result. The documented behavior does not prove installed SDK execution, semantic parity, hosted CI acceptance, or publication readiness. [docs/RUNTIME-CONTRACT.md:91-93]()

The runtime contract endpoint preserves existing authentication policy. Shared or local read-only metadata follows the existing health policy; session-owned mode requires the existing bearer token for the entire handler. `instance_id` identifies the configured server/store but is not remote attestation or proof of local ownership. [docs/RUNTIME-CONTRACT.md:34-45]()

Sources: [docs/RUNTIME-CONTRACT.md:34-45](); [docs/RUNTIME-CONTRACT.md:76-93]()

## Verification workflow and interpretation

The agent contract and Pi projections have separate verification paths:

| Check | What it checks | Interpretation |
| --- | --- | --- |
| `go run ./tools/agent-contract -check` | Exact freshness of the generated agent-contract artifact; it does not write the artifact. [docs/AGENT-CONTRACT.md:12-26]() | A current artifact check does not enable runtime negotiation or establish Pi parity. [docs/AGENT-CONTRACT.md:3-10]() |
| `go run ./tools/agent-contract -verify-pi <capture>` | A serialized Pi model-input registration capture against live Go authority. It does not open a store or write the artifact or capture. [docs/AGENT-CONTRACT.md:36-57]() | Success is scope-only projection acceptance, not semantic parity, installed-host compatibility, or release approval. [docs/AGENT-CONTRACT.md:55-74]() |
| `node --test plugin/pi/test/pi-schema-projections.test.mjs` | A regression that captures registrations with the disposable sandbox and pinned TypeBox dependency. [docs/AGENT-CONTRACT.md:41-53]() | This is a separate capture-and-verification path; the Go verifier remains authoritative for its comparison. [docs/AGENT-CONTRACT.md:55-74]() |
| `go run ./tools/runtime-contract -check` | Exact-byte freshness of the generated runtime projection artifact. [docs/RUNTIME-CONTRACT.md:47-68]() | Artifact freshness does not certify runtime behavior, schema parity, or release approval. [docs/RUNTIME-CONTRACT.md:70-74]() |
| `internal/mcp` tool-contract tests | Schema decoding, normalization, and observation of live MCP registrations. [internal/mcp/tool_contract_test.go:26-101]() | These checks exercise schema contract shape; they do not turn the MCP foundation into Pi runtime negotiation. [docs/AGENT-CONTRACT.md:3-10](); [docs/PI-TOOL-PROJECTIONS.md:41-49]() |

The raw Pi diagnostic, Go-owned input projection verification, artifact freshness, MCP schema ratchet, and runtime-contract comparison are intentionally distinct checks. A passing result in one does not imply that the others passed. [docs/PI-TOOL-PROJECTIONS.md:31-39](); [docs/PI-TOOL-PROJECTIONS.md:41-85](); [docs/AGENT-CONTRACT.md:55-74](); [docs/RUNTIME-CONTRACT.md:70-93]()

Sources: [docs/AGENT-CONTRACT.md:12-26](); [docs/AGENT-CONTRACT.md:36-74](); [docs/PI-TOOL-PROJECTIONS.md:31-39](); [docs/PI-TOOL-PROJECTIONS.md:41-85](); [docs/RUNTIME-CONTRACT.md:47-74](); [docs/RUNTIME-CONTRACT.md:70-93](); [internal/mcp/tool_contract_test.go:26-101]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



## Purpose and Scope

This page provides a high-level map of Engram’s internal components and how they relate. It is a parent page: subsystem details belong in the linked child pages.

Engram’s `internal/store` package describes itself as the persistent memory engine used by the HTTP server, MCP server, CLI, and plugins. The HTTP and MCP packages expose different client interfaces over that shared store, while sync and lifecycle concerns connect the local engine to other processes and remote services. [internal/store/store.go:1-6]()

For user-facing interfaces and commands, see [User Interfaces](#3). For agent integrations, see [Agent Integration](#4). For implementation details, see [Store Module (SQLite + FTS5)](#5.1), [Git Sync (Local Collaboration)](#5.2), [Cloud Sync (Mutation-Based)](#5.3), [TUI Implementation](#5.4), [Data Model and Schema](#5.5), [Conflict Detection and LLM Integration](#5.6), and [Daemon and Server Lifecycle](#5.7). [DOCS.md:29-45]()

Sources: [internal/store/store.go:1-6](), [DOCS.md:29-45]()

---

## Component Architecture

Engram’s internal architecture centers on the store and the interfaces that use it. The MCP package provides an MCP server, and the HTTP server package provides an HTTP API; the HTTP server also exposes integration points for sync status and semantic conflict scanning. [internal/mcp/mcp.go:1-5](), [internal/server/server.go:1-5](), [internal/server/server.go:46-77]()

### Core Package Structure

**Diagram: Client Interfaces and Store Integration**

```mermaid
graph TB
    Agent["Natural language: agent memory request"]
    MCP["internal/mcp/mcp.go"]
    HTTPClient["Natural language: plugin or HTTP client request"]
    Server["internal/server/server.go"]
    CLI["cmd/engram: CLI"]
    TUI["internal/tui: TUI"]
    Store["internal/store/store.go: Store"]
    Sync["Git sync and cloud sync"]
    Daemon["Daemon and server lifecycle"]

    Agent --> MCP
    HTTPClient --> Server
    MCP --> Store
    Server --> Store
    CLI --> Store
    TUI --> Store
    Store --> Sync
    Daemon --> Server
```

Sources: [internal/store/store.go:1-6](), [internal/mcp/mcp.go:1-5](), [internal/server/server.go:1-5](), [internal/server/server.go:46-77]()

The store is the shared persistence boundary named by the package documentation. The server accepts a `*store.Store`, records its instance identity, and can be configured with sync-status and semantic-runner providers. The latter are injected to avoid a direct dependency from `internal/server` on the LLM package. [internal/store/store.go:1-6](), [internal/server/server.go:70-77](), [internal/server/server.go:79-123]()

| Architecture concern | Code entity | Role at this level |
|---|---|---|
| Persistent memory | `internal/store` | Shared memory engine used by other interfaces. [internal/store/store.go:1-6]() |
| Agent-facing protocol | `internal/mcp` | Exposes memory tools through MCP stdio. [internal/mcp/mcp.go:1-5]() |
| HTTP interface | `internal/server` | Provides the JSON HTTP API and receives the store dependency. [internal/server/server.go:1-5](), [internal/server/server.go:79-123]() |
| Sync status | `SyncStatusProvider` | Lets the HTTP server surface sync status without importing the autosync implementation directly. [internal/server/server.go:46-68]() |
| Semantic conflict integration | `SemanticRunnerFactory`, `SemanticPromptBuilder` | Inject semantic-scan dependencies into the server. [internal/server/server.go:70-77]() |
| Process lifecycle | Daemon and server lifecycle | Covered in [Daemon and Server Lifecycle](#5.7). [DOCS.md:25-27]() |

Sources: [internal/store/store.go:1-6](), [internal/mcp/mcp.go:1-5](), [internal/server/server.go:1-5](), [internal/server/server.go:46-77](), [internal/server/server.go:79-123](), [DOCS.md:25-27]()

---

## Store Engine Architecture

The store package identifies itself as Engram’s persistent memory engine and states that the HTTP server, MCP server, CLI, and plugins use it. Its public operations and persistence details are covered in [Store Module (SQLite + FTS5)](#5.1); complete schema and migration details are covered in [Data Model and Schema](#5.5). [internal/store/store.go:1-6]()

The surrounding interfaces depend on the store rather than defining separate memory engines: the MCP package imports `internal/store`, and `server.New` receives a `*store.Store`. [internal/mcp/mcp.go:31-38](), [internal/server/server.go:114-123]()

Sources: [internal/store/store.go:1-6](), [internal/mcp/mcp.go:31-38](), [internal/server/server.go:114-123]()

### Natural Language Requests and Code Entities

This map connects common system responsibilities to identifiers that can be searched in the codebase. It is a navigation aid, not a complete call graph.

**Diagram: Agent Memory Request to Store Entry Points**

```mermaid
flowchart LR
    Save["Natural language: save a memory"]
    Search["Natural language: search memory"]
    MCP["internal/mcp/mcp.go"]
    SaveTool["mem_save"]
    SearchTool["mem_search"]
    Store["internal/store/store.go: Store"]
    HTTP["internal/server/server.go: Server"]
    Routes["Server.routes"]
    Persist["SQLite-backed store operations"]

    Save --> MCP
    Search --> MCP
    MCP --> SaveTool
    MCP --> SearchTool
    SaveTool --> Store
    SearchTool --> Store
    HTTP --> Routes
    Routes --> Store
    Store --> Persist
```

Sources: [internal/mcp/mcp.go:1-5](), [internal/mcp/mcp.go:31-38](), [internal/server/server.go:1-5](), [internal/server/server.go:79-123]()

### Data Hygiene and Upserts

Deduplication, topic-key behavior, revision tracking, and related memory hygiene belong to the store implementation. See [Store Module (SQLite + FTS5)](#5.1) for those mechanisms and [Data Model and Schema](#5.5) for the schema that supports them. [internal/store/store.go:1-6]()

Sources: [internal/store/store.go:1-6]()

---

## Sync Systems

Engram documents separate Git-based and cloud-based sync paths. The cloud autosync manager can be connected to the HTTP server through `SyncStatusProvider`, which lets the server report status without importing the manager directly. The protocol and persistence details are covered in [Git Sync (Local Collaboration)](#5.2) and [Cloud Sync (Mutation-Based)](#5.3). [internal/server/server.go:46-68]()

**Diagram: Sync Responsibilities and Server Status Boundary**

```mermaid
flowchart LR
    Store["internal/store/store.go: Store"]
    Git["Git sync: local collaboration"]
    Cloud["Cloud sync: mutation-based"]
    Manager["autosync.Manager"]
    Provider["server.SyncStatusProvider"]
    Server["internal/server/server.go: Server"]
    Status["HTTP sync status"]

    Store --> Git
    Store --> Cloud
    Cloud --> Manager
    Manager --> Provider
    Provider --> Server
    Server --> Status
```

Sources: [internal/store/store.go:1-6](), [internal/server/server.go:46-68]()

### Git Sync: Local Collaboration

Git sync is a distinct local-collaboration subsystem. Its chunk export/import flow and repository workflow are detailed in [Git Sync (Local Collaboration)](#5.2). [internal/store/store.go:1-6]()

Sources: [internal/store/store.go:1-6]()

### Cloud Sync: Mutation-Based

Cloud sync is represented at the HTTP boundary by the `SyncStatusProvider` interface and `SyncStatus` response shape. The mutation journal, autosync manager, transport, and push/pull behavior are covered in [Cloud Sync (Mutation-Based)](#5.3). [internal/server/server.go:46-68]()

Sources: [internal/server/server.go:46-68]()

---

## Conflict Detection and LLM Integration

The HTTP server defines injection points for semantic conflict scanning: `SemanticRunnerFactory` resolves a store-level semantic runner, and `SemanticPromptBuilder` constructs prompts for observation pairs. This keeps the server package from importing the LLM implementation directly. The detection pipeline and judging behavior are detailed in [Conflict Detection and LLM Integration](#5.6). [internal/server/server.go:70-77]()

Sources: [internal/server/server.go:70-77]()

---

## TUI Implementation

The TUI is a separate interface surface in Engram’s documentation. Its Bubbletea model, update loop, view rendering, screen routing, and pagination details belong in [TUI Implementation](#5.4). [DOCS.md:25-27]()

Sources: [DOCS.md:25-27]()

---

## Data Model and Schema

The store is the persistence engine for Engram’s memory system. This page keeps the data model at a high level; the complete schema, migrations, and compatibility details belong in [Data Model and Schema](#5.5). [internal/store/store.go:1-6]()

Sources: [internal/store/store.go:1-6]()

---

## Daemon and Server Lifecycle

The HTTP `Server` owns an `http.Server`, a listener, and lifecycle-related state. It also supports configuration for daemon identity, session-owned authentication, listener readiness, and callbacks after successful local writes. These are server integration points; startup, ownership, probing, and shutdown flows are covered in [Daemon and Server Lifecycle](#5.7). [internal/server/server.go:79-112](), [internal/server/server.go:126-155]()

Sources: [internal/server/server.go:79-112](), [internal/server/server.go:126-155]()

---

# Page: Store Module (SQLite + FTS5)

# Store Module (SQLite + FTS5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [cmd/engram/sqlite_temp.go](cmd/engram/sqlite_temp.go)
- [cmd/engram/sqlite_temp_failure_test.go](cmd/engram/sqlite_temp_failure_test.go)
- [cmd/engram/sqlite_temp_http_test.go](cmd/engram/sqlite_temp_http_test.go)
- [cmd/engram/sqlite_temp_paths_test.go](cmd/engram/sqlite_temp_paths_test.go)
- [cmd/engram/sqlite_temp_scope_test.go](cmd/engram/sqlite_temp_scope_test.go)
- [cmd/engram/sqlite_temp_test.go](cmd/engram/sqlite_temp_test.go)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/data_directory.go](internal/store/data_directory.go)
- [internal/store/data_directory_test.go](internal/store/data_directory_test.go)
- [internal/store/generation_fence.go](internal/store/generation_fence.go)
- [internal/store/generation_fence_cantopen_test.go](internal/store/generation_fence_cantopen_test.go)
- [internal/store/generation_fence_test.go](internal/store/generation_fence_test.go)
- [internal/store/generation_stat_other.go](internal/store/generation_stat_other.go)
- [internal/store/generation_stat_windows.go](internal/store/generation_stat_windows.go)
- [internal/store/generation_stat_windows_test.go](internal/store/generation_stat_windows_test.go)
- [internal/store/instance.go](internal/store/instance.go)
- [internal/store/instance_test.go](internal/store/instance_test.go)
- [internal/store/sqlite_cantopen.go](internal/store/sqlite_cantopen.go)
- [internal/store/startup_gate_test.go](internal/store/startup_gate_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



## Purpose and Scope

The Store module (`internal/store/store.go`) is the persistent memory engine for Engram. It utilizes SQLite with the FTS5 full-text search extension to manage the lifecycle of observations, sessions, and prompts. This module serves as the central data authority, providing the underlying implementation for the CLI, MCP server, HTTP API, and TUI. [internal/store/store.go:1-6]()

The store implements critical memory management logic, including content-based deduplication, topic-based upserts (versioning), soft-deletion, and a mutation journal for cloud synchronization. It also handles advanced features like generation fencing (`databaseGeneration`) to protect against database file replacement and SQLite temporary directory management. [internal/store/store.go:8-32](), [internal/store/generation_fence.go:16-18]()

**Sources:** [internal/store/store.go:1-32](), [internal/store/generation_fence.go:16-18]()

---

## Store Architecture

### High-Level Component Structure

The `Store` struct encapsulates the database connection and configuration, exposing high-level methods that abstract the underlying SQL complexity.

```mermaid
graph TB
    subgraph "Interface Layer"
        CLI["CLI Commands<br/>(cmd/engram/main.go)"]
        HTTP["HTTP Server<br/>(internal/server)"]
        MCP["MCP Server<br/>(internal/mcp)"]
        TUI["Terminal UI<br/>(internal/tui)"]
    end
    
    subgraph "Store Module internal/store/"
        Store["Store struct<br/>(internal/store/store.go)"]
        Config["Config struct<br/>(internal/store/store.go)"]
        Fence["databaseGeneration<br/>(internal/store/generation_fence.go)"]
        
        subgraph "Core Logic"
            Sessions["Session Management<br/>CreateSession()<br/>EndSession()"]
            Obs["Observation Engine<br/>AddObservation()<br/>Deduplication Logic<br/>Topic Upserts"]
            Search["Search Engine<br/>Search()<br/>sanitizeFTS()"]
        end
        
        subgraph "Memory Relations"
            Scan["ScanProject()<br/>(Background Conflict Search)"]
            Judge["JudgeRelation()<br/>(Semantic Verdicts)"]
        end
    end
    
    subgraph "Persistence Layer (SQLite)"
        DB[("sql.DB<br/>engram.db")]
        
        subgraph "Tables"
            T_Obs["observations"]
            T_Sess["sessions"]
            T_Rel["memory_relations"]
            T_Mut["sync_mutations"]
        end
        
        subgraph "Virtual Tables"
            V_FTS["observations_fts<br/>(FTS5)"]
        end
    end
    
    CLI --> Store
    HTTP --> Store
    MCP --> Store
    TUI --> Store
    
    Store --> Fence
    Store --> DB
    
    DB --> T_Obs
    DB --> T_Sess
    DB --> T_Rel
    DB --> T_Mut
    DB --> V_FTS
```

**Sources:** [internal/store/store.go:1-32](), [internal/store/generation_fence.go:34-84]()

---

## Core Types and Configuration

### Primary Entities and Configuration

The store operates on primary data types and configuration parameters defined in `internal/store/store.go`:

| Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Store** | `Store` | Central persistence engine holding `*sql.DB`, configuration, and synchronization hooks. [internal/store/store.go:1-32]() |
| **Session** | `Session` | Logical container for a work period, linked to a project and directory. [internal/store/store.go:1-32]() |
| **Observation** | `Observation` | A single unit of memory with metadata for sync, revisions, and deduplication. [internal/store/store.go:1-32]() |
| **Config** | `Config` | Configuration settings including `DataDir`, `DedupeWindow`, and `MaxObservationLength`. [internal/store/store_test.go:33-46]() |

### Generation Fencing
To prevent data corruption or stale handles when Engram's database files are replaced (e.g., during a cloud sync restore or manual move), the store implements a "Generation Fence". The `databaseGeneration` struct tracks the identity of the `.db`, `-wal`, and `-shm` files using `os.SameFile`. If the files are replaced, the store returns `ErrDatabaseGenerationChanged`, forcing a process restart. [internal/store/generation_fence.go:16-84]()

**Sources:** [internal/store/store.go:1-32](), [internal/store/generation_fence.go:16-84]()

---

## Observation Engine

### Topic-Based Upserts and Deduplication
The `AddObservation` method is the primary entry point for memory storage. It implements a multi-tier hygiene process:

1.  **Topic Upsert**: If a `TopicKey` is provided, the store looks for an existing active observation with the same key in the same project/scope. If found, it updates the content and increments `RevisionCount`. [internal/store/store.go:1-136]()
2.  **Content Deduplication**: If no topic match is found, the store checks for an identical `normalized_hash` within the `DedupeWindow` (configured in `Config`). If a match exists, it increments `DuplicateCount` and updates `LastSeenAt` instead of creating a new record. [internal/store/store_test.go:31-45]()
3.  **Soft Delete**: Observations are never physically deleted by default delete operations; they are marked with `DeletedAt` timestamps. [internal/store/store_test.go:70-144]()

```mermaid
sequenceDiagram
    participant A as Agent / CLI
    participant S as Store.AddObservation()
    participant DB as SQLite
    
    A->>S: AddObservation(params)
    S->>DB: Check for existing TopicKey
    alt Topic Match Found
        S->>DB: UPDATE observation SET content, revision_count++
    else No Topic Match
        S->>DB: Check normalized_hash (DedupeWindow)
        alt Hash Match Found
            S->>DB: UPDATE observation SET duplicate_count++, last_seen_at
        else New Memory
            S->>DB: INSERT INTO observations
        end
    end
    S->>DB: Enqueue sync_mutations
    S-->>A: Return Observation ID
```

**Sources:** [internal/store/store.go:1-136](), [internal/store/store_test.go:31-45]()

---

## Full-Text Search and SQLite Runtime Mechanics

### FTS5 Integration
The search engine leverages SQLite's FTS5 extension (`observations_fts`) for sub-millisecond full-text retrieval. Input queries are sanitized via `sanitizeFTS` to handle special characters safely. [internal/store/store.go:1-53]()

### Temporary Directories and WAL Integrity
Engram relies on modern SQLite runtimes (at least version 3.51.3) with persistent WAL settings to ensure safe handling under concurrent access and process lifecycle shifts. The database ensures that sidecar files (`-wal`, `-shm`) are correctly maintained and that temporary storage paths remain resilient even if inherited temporary directories are cleared or modified. [internal/store/startup_gate_test.go:29-143](), [cmd/engram/sqlite_temp_http_test.go:23-40]()

**Sources:** [internal/store/store.go:44-53](), [internal/store/startup_gate_test.go:29-143]()

---

## Conflict Detection and Relations

The store provides background conflict discovery via `ScanProject` and semantic judging via `JudgeRelation`. These subsystems identify overlapping memories, compute FTS similarity ranks, and manage relationship lifecycle records stored in `memory_relations` and enqueued into `sync_mutations`. [internal/store/store.go:103-125]()

**Sources:** [internal/store/store.go:103-125]()

---

# Page: Git Sync (Local Collaboration)

# Git Sync (Local Collaboration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.engram/chunks/9b3f59f6.jsonl.gz](.engram/chunks/9b3f59f6.jsonl.gz)
- [.engram/chunks/a8fe390b.jsonl.gz](.engram/chunks/a8fe390b.jsonl.gz)
- [.engram/chunks/a97a0cc7.jsonl.gz](.engram/chunks/a97a0cc7.jsonl.gz)
- [.engram/chunks/cd1c46cd.jsonl.gz](.engram/chunks/cd1c46cd.jsonl.gz)
- [.engram/chunks/d8b03196.jsonl.gz](.engram/chunks/d8b03196.jsonl.gz)
- [.engram/manifest.json](.engram/manifest.json)
- [docs/codebase/sync-and-cloud.md](docs/codebase/sync-and-cloud.md)
- [internal/sync/git_export_content.go](internal/sync/git_export_content.go)
- [internal/sync/git_export_content_test.go](internal/sync/git_export_content_test.go)
- [internal/sync/local_edit_export_test.go](internal/sync/local_edit_export_test.go)
- [internal/sync/sync.go](internal/sync/sync.go)
- [internal/sync/sync_test.go](internal/sync/sync_test.go)

</details>



## Purpose and Scope

Git Sync is Engram’s local collaboration mechanism: it represents exported memory as compressed chunks indexed by a manifest, so team members can share changes through a Git repository rather than a shared cloud service. The design uses new chunks instead of rewriting existing ones, and tracks imported chunks to avoid duplicate imports. [internal/sync/sync.go:1-19]()

This page covers the `.engram/` artifacts, the manifest and chunk data structures, project-scoped export behavior, and how Git fits into the local-first sync model. Git Sync and opt-in cloud sync are distinct paths; cloud sync uses an explicit project and a remote transport. [docs/codebase/sync-and-cloud.md:5-12]()

Sources: [internal/sync/sync.go:1-19](), [docs/codebase/sync-and-cloud.md:5-12]()

---

## Architecture Overview

Git Sync moves data between a local `store.Store` and repository files. Each export produces a chunk and updates the manifest; other developers obtain those files through Git and import them into their own local store. The local SQLite store remains authoritative. [internal/sync/sync.go:1-19](), [docs/codebase/sync-and-cloud.md:5-12]()

### Chunk-Based Sync Flow

**Diagram: Local store, Git artifacts, and import code entities**

```mermaid
flowchart LR
    subgraph "Natural language"
        A["Developer exports project memories"]
        B["Git shares manifest and chunks"]
        C["Developer imports shared memories"]
    end
    subgraph "Code entities"
        D["store.Store"]
        E["ExportProject"]
        F[".engram/manifest.json"]
        G[".engram/chunks/*.jsonl.gz"]
        H["Import"]
        I["ApplyPulledChunkForDomain"]
    end
    A --> E
    E --> D
    E --> F
    E --> G
    F --> B
    G --> B
    B --> H
    H --> I
    I --> D
    C --> H
```

The `.engram/` directory contains `manifest.json`, compressed chunk files under `chunks/`, and a local working database identified in the package’s documented layout as `engram.db`. [internal/sync/sync.go:11-19]() Chunk sync avoids a single large JSON file: each sync creates a new chunk, while the manifest serves as a small index. [internal/sync/sync.go:3-9]()

Sources: [internal/sync/sync.go:1-19](), [docs/codebase/sync-and-cloud.md:27-29]()

### Git Sync and Cloud Sync Are Separate Paths

**Diagram: Two sync paths from the local-first store**

```mermaid
flowchart TB
    A["Local SQLite"]
    A --> B["engram sync"]
    B --> C[".engram/manifest.json"]
    B --> D[".engram/chunks/*.jsonl.gz"]
    A --> E["engram sync --cloud --project"]
    E --> F["internal/cloud/remote"]
    F --> G["HTTP /sync/*"]
    G --> H["internal/cloud/cloudserver"]
    H --> I["internal/cloud/cloudstore Postgres"]
```

Git sync exports and imports repository chunks; cloud sync is an opt-in project-specific path using `internal/cloud/remote` and HTTP sync endpoints. [docs/codebase/sync-and-cloud.md:5-25]()

Sources: [docs/codebase/sync-and-cloud.md:5-25]()

---

## Directory Structure

The package documents the `.engram/` layout as a manifest, a `chunks/` directory containing compressed chunk files, and a local `engram.db` working database. [internal/sync/sync.go:11-19]()

### File Layout

```text
.engram/
├── manifest.json
├── chunks/
│   ├── <chunk-id>.jsonl.gz
│   └── ...
└── engram.db
```

The manifest indexes the chunks, and the chunk files contain compressed JSONL data. [internal/sync/sync.go:3-19]() The package describes chunks as immutable additions: each sync creates a new chunk rather than modifying old ones. [internal/sync/sync.go:3-9]()

**Important sharing note:** Git sync is not a redaction mechanism. Observations and other shared fields may contain sensitive data, and excluding prompts from a later export does not remove content already present in Git history. Inspect chunk contents before committing them. [docs/codebase/sync-and-cloud.md:39]()

Sources: [internal/sync/sync.go:3-19](), [docs/codebase/sync-and-cloud.md:39]()

---

## Data Structures

### Manifest and Chunk Schema

`Manifest` is the index of available chunks. Its `Version` and `Chunks` fields serialize as `version` and `chunks`; the package describes this manifest as small and append-only, and as the Git file intended for diffing and merging. [internal/sync/sync.go:80-99]()

Each `ChunkEntry` records an ID, creator identifier, creation timestamp, and counts for sessions, memories, and prompts. The ID is documented as an eight-character SHA-256 hash prefix. [internal/sync/sync.go:91-99]()

`ChunkData` represents the contents of one chunk: sessions, observations, prompts, optional sync mutations, and optional Git-only review-clear receipts. [internal/sync/sync.go:101-109]()

```text
Manifest
  Version
  Chunks: []ChunkEntry

ChunkEntry
  ID
  CreatedBy
  CreatedAt
  Sessions
  Memories
  Prompts

ChunkData
  Sessions
  Observations
  Prompts
  Mutations
  ReviewClears
```

Sources: [internal/sync/sync.go:80-109]()

### Chunk Decode Validation

`ChunkData.UnmarshalJSON` first decodes session entries as raw JSON, checks each session’s `ownership_mode`, and validates the directory for project-owned sessions before decoding the full chunk into the regular structure. This prevents JSON `null` from being accepted as a valid isolated directory for such sessions. [internal/sync/sync.go:111-140]()

Sources: [internal/sync/sync.go:111-140]()

### Result Types

`SyncResult` reports the chunk ID, chunk count, exported session/observation/prompt/mutation counts, and whether the export was empty. `ImportResult` reports imported and skipped chunk counts, imported record counts, relation replay/defer/dead counts, and any skipped relations. [internal/sync/sync.go:142-167]()

`ImportProgress` is a snapshot containing local, remote, and pending chunk counts plus a percentage; its documented percentage uses the pending count captured before import begins, so retries do not count as completed work. [internal/sync/sync.go:169-177]()

Sources: [internal/sync/sync.go:142-177]()

---

## Export Operation

Git export is project-scoped when using the project export path. The package exposes a `storeExportDataForProject` adapter for `Store.ExportProject`, along with adapters for exporting relation mutations and local-delete tombstones. [internal/sync/sync.go:47-56]()

### Export Data Flow and Code Entities

**Diagram: Project export from intent to chunk contents**

```mermaid
flowchart LR
    subgraph "Natural language"
        A["Select project memories for sharing"]
        B["Apply Git export rules"]
        C["Write chunk and update manifest"]
    end
    subgraph "Code entities"
        D["storeExportDataForProject"]
        E["Store.ExportProject"]
        F["buildGitExportChunk"]
        G["gitExportInputs"]
        H["ChunkData"]
        I["Manifest"]
    end
    A --> D
    D --> E
    E --> F
    G --> F
    F --> H
    H --> C
    I --> C
```

The Git export builder, `buildGitExportChunk`, receives already-read export data and `gitExportInputs`; its comment specifies that it does not access a `Store`, transport, or clock. [internal/sync/git_export_content.go:10-24]()

Project-scoped Git chunks carry sessions, observations, and non-orphaned relation graph data associated with observations in the project. Prompts are excluded by default; intentional sharing requires `engram sync --include-prompts`, implemented through `ExportWithOptions` and `GitExportOptions{IncludePrompts: true}`. [docs/codebase/sync-and-cloud.md:27-33]()

Prompt exclusion occurs before serialization, hashing, and counting, without changing local SQLite data. Prompt-delete tombstones still travel, but prompt content does not. Cloud replication and standalone `engram export` retain their existing prompt behavior, and the Git prompt opt-in is rejected in cloud mode before effects. Import remains compatible with historical chunks that contain prompts. [docs/codebase/sync-and-cloud.md:31-34]()

### Incremental Export and History

Incremental local project export does not rely solely on the latest manifest timestamp for observations. An observation absent from available chunk history bypasses the manifest watermark; for an observation with history, the latest readable creation or update timestamp is used to compare versions. This allows a local edit to be re-exported even if another machine has created a newer unrelated chunk. [docs/codebase/sync-and-cloud.md:35]()

When historical version evidence is missing or unreadable, export conservatively re-exports to establish evidence. A readable delete timestamp remains a floor against stale upserts; legacy undated tombstones use the manifest-watermark fallback. [docs/codebase/sync-and-cloud.md:35]()

For opted-in prompts, export uses stable-ID presence in available history instead of timestamps. Historical prompt arrays and prompt mutations establish presence, while tombstoned identities remain suppressed; prompts omitted by earlier exports remain eligible for later opt-in sharing. [docs/codebase/sync-and-cloud.md:35]()

Sessions retain timestamp filtering, while parent sessions required by emitted observations or prompts are included once per chunk for dependency closure. [docs/codebase/sync-and-cloud.md:35]()

### Relations, Deletes, and Review-Clear Receipts

Git chunks can include relation mutations and local-delete tombstones. The chunk builder filters relation mutations and delete mutations using export history, then appends review-clear receipts for qualifying events and synthesizes an observation mutation with `review_after` explicitly set to `null`. [internal/sync/git_export_content.go:10-73]()

Git-only review-clear receipts are represented by `ChunkData.ReviewClears`; the field comment distinguishes these receipts from cloud exports and legacy snapshots. [internal/sync/sync.go:101-109]()

### Restoring a Missing Current Chunk Payload

If an export generates a chunk ID already known to the manifest but its payload is missing, export restores that payload before recording sync success. It does not duplicate the manifest entry or change source records; an available payload is a no-op, while corruption or write failures remain errors. This recovery applies to the current chunk, not all missing historical payloads. [docs/codebase/sync-and-cloud.md:37]()

Sources: [internal/sync/sync.go:47-56](), [internal/sync/sync.go:91-109](), [internal/sync/git_export_content.go:10-73](), [docs/codebase/sync-and-cloud.md:27-37]()

---

## Import Operation

Import reads chunks represented by the repository’s manifest and applies them to the local store. Imported chunk tracking is based on chunk IDs, so already-imported chunks can be skipped rather than duplicated. [internal/sync/sync.go:3-9]()

The package provides adapters for retrieving synced chunk IDs, applying a pulled chunk for a target, recording a synced chunk, and enqueueing deferred relations. These adapters expose the store operations used by the sync implementation. [internal/sync/sync.go:47-72]()

### Import Flow with Code Entities

**Diagram: Git chunk import and store application**

```mermaid
flowchart LR
    subgraph "Natural language"
        A["Read shared Git manifest"]
        B["Skip chunks already imported"]
        C["Apply new chunk to local memory"]
        D["Replay or defer relations"]
    end
    subgraph "Code entities"
        E["Manifest"]
        F["storeGetSynced"]
        G["GetSyncedChunksForTarget"]
        H["ChunkData.UnmarshalJSON"]
        I["storeApplyPulledChunk"]
        J["ApplyPulledChunkForDomain"]
        K["storeRecordSynced"]
        L["RecordSyncedChunkForTarget"]
        M["storeEnqueueDeferredRelation"]
        N["EnqueueDeferredRelation"]
    end
    A --> E
    E --> F
    F --> G
    B --> F
    E --> H
    H --> I
    I --> J
    J --> K
    K --> L
    J --> M
    M --> N
    C --> I
    D --> M
```

`ChunkData.UnmarshalJSON` validates project-owned session directories before decoding the chunk. [internal/sync/sync.go:111-140]() Import result fields distinguish imported chunks from skipped chunks and report relation replay, deferral, dead relations, and skipped relations. [internal/sync/sync.go:153-167]()

Sources: [internal/sync/sync.go:47-72](), [internal/sync/sync.go:111-140](), [internal/sync/sync.go:153-167]()

---

## Git Team Workflow

A local team workflow shares the `.engram/manifest.json` and `.engram/chunks/` artifacts through the project repository. Each developer exports locally, commits the new chunk and manifest changes, and imports the shared repository state into their own local store. The package’s design aims to avoid conflicts by creating new chunks instead of modifying old ones. [internal/sync/sync.go:1-19]()

**Diagram: Team collaboration through append-only chunk files**

```mermaid
sequenceDiagram
    participant A as "Developer A"
    participant SA as "Syncer.ExportProject"
    participant R as "Git repository"
    participant IB as "Syncer.Import"
    participant B as "Developer B"
    A->>SA: "Export project data"
    SA->>R: "Add chunk and manifest entry"
    R-->>B: "Share repository changes"
    B->>IB: "Import repository chunks"
    IB-->>B: "Apply unseen chunks to local store"
    B->>R: "Commit B's new chunk and manifest entry"
    R-->>A: "Share B's repository changes"
    A->>IB: "Import B's chunk"
```

The manifest is described as the small, mergeable index of chunks, while chunks are separate files that are added rather than rewritten. [internal/sync/sync.go:3-9]()

Git sync is not redaction: shared observations and other shared fields may contain sensitive data. Inspect chunks before committing; prompt exclusion in a later export does not erase prompt content already retained in Git history. [docs/codebase/sync-and-cloud.md:39]()

Sources: [internal/sync/sync.go:1-19](), [docs/codebase/sync-and-cloud.md:39]()

---

# Page: Cloud Sync (Mutation-Based)

# Cloud Sync (Mutation-Based)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/autosync_e2e_test.go](cmd/engram/autosync_e2e_test.go)
- [cmd/engram/autosync_fake_store_test.go](cmd/engram/autosync_fake_store_test.go)
- [cmd/engram/cloud_upgrade_remirror_test.go](cmd/engram/cloud_upgrade_remirror_test.go)
- [cmd/engram/sync_cloud_auth_test.go](cmd/engram/sync_cloud_auth_test.go)
- [internal/cloud/autosync/manager.go](internal/cloud/autosync/manager.go)
- [internal/cloud/autosync/manager_test.go](internal/cloud/autosync/manager_test.go)
- [internal/cloud/remote/transport.go](internal/cloud/remote/transport.go)
- [internal/cloud/remote/transport_evidence_test.go](internal/cloud/remote/transport_evidence_test.go)
- [internal/cloud/remote/transport_mutations_test.go](internal/cloud/remote/transport_mutations_test.go)
- [internal/cloud/remote/transport_test.go](internal/cloud/remote/transport_test.go)
- [internal/store/chunk_delete_evidence.go](internal/store/chunk_delete_evidence.go)
- [internal/store/chunk_delete_evidence_test.go](internal/store/chunk_delete_evidence_test.go)
- [internal/store/export_project_benchmark_test.go](internal/store/export_project_benchmark_test.go)
- [internal/store/export_project_query_test.go](internal/store/export_project_query_test.go)
- [internal/store/remirror_test.go](internal/store/remirror_test.go)
- [internal/store/store_migration_test.go](internal/store/store_migration_test.go)
- [internal/store/sync_apply_test.go](internal/store/sync_apply_test.go)
- [internal/store/tombstone_generation_repair_test.go](internal/store/tombstone_generation_repair_test.go)
- [internal/store/tombstone_remote_repair_test.go](internal/store/tombstone_remote_repair_test.go)
- [internal/sync/import_delete_evidence.go](internal/sync/import_delete_evidence.go)
- [internal/sync/import_delete_evidence_test.go](internal/sync/import_delete_evidence_test.go)
- [internal/sync/remote_transport_contract_test.go](internal/sync/remote_transport_contract_test.go)
- [internal/sync/transport.go](internal/sync/transport.go)

</details>



## Purpose and Scope

This page describes Engram’s local-first cloud replication path: local mutations are journaled, an autosync manager transfers eligible entries, and pulled mutations are applied to the local store. The scope here is the mutation-based protocol and its implementation boundaries; the separate chunk-based sync transport is not the focus. [internal/cloud/autosync/manager.go:1-12]()

Sources: [internal/cloud/autosync/manager.go:1-12]()

---

## Mutation Journal Architecture

### Data Flow and Entity Mapping

The journal decouples local writes from cloud availability: the manager reads pending entries through `LocalStore`, sends them through `CloudTransport`, and applies remote entries through the store interface. The interfaces show the contract; the end-to-end test exercises the remote mutation endpoints and a manager round trip. [internal/cloud/autosync/manager.go:77-97]()[cmd/engram/autosync_e2e_test.go:66-174]()

**Mutation Lifecycle: from local write to replicated state**

```mermaid
flowchart LR
    LocalWrite["Local write"] --> Journal["sync_mutations"]
    Journal --> Pending["ListPendingSyncMutations"]
    Pending --> Manager["autosync.Manager"]
    Manager --> Push["PushMutations"]
    Push --> PushEndpoint["POST /sync/mutations/push"]
    PushEndpoint --> CloudJournal["Cloud mutation log"]
    CloudJournal --> PullEndpoint["GET /sync/mutations/pull"]
    PullEndpoint --> Pull["PullMutations"]
    Pull --> Apply["ApplyPulledMutation"]
    Apply --> LocalState["Local materialized state"]
    Manager --> State["GetSyncState"]
    Apply --> Deferred["sync_apply_deferred"]
```

Sources: [internal/cloud/autosync/manager.go:77-97]()[internal/cloud/autosync/manager.go:150-154]()[cmd/engram/autosync_e2e_test.go:76-129]()[internal/store/sync_apply_test.go:67-94]()

The diagram bridges the system concepts to the concrete interface names and endpoint paths exercised by the round-trip test. `sync_mutations` and `sync_apply_deferred` are store-side journal/apply concepts; the manager depends on `LocalStore` rather than on SQL details. [internal/cloud/autosync/manager.go:77-97]()[cmd/engram/autosync_e2e_test.go:76-129]()

Sources: [internal/cloud/autosync/manager.go:77-97]()[cmd/engram/autosync_e2e_test.go:76-129]()

### Mutation Structure

The autosync transport model represents outbound entries with `Project`, `Entity`, `EntityKey`, `Op`, and JSON `Payload`. A pulled entry adds its cloud sequence (`Seq`) and occurrence timestamp (`OccurredAt`); a pull response also carries `HasMore` and `LatestSeq`. [internal/cloud/autosync/manager.go:45-75]()

| Field | Role |
|---|---|
| `Project` | Project associated with the mutation; used by the sync manager’s enrollment and policy handling. [internal/cloud/autosync/manager.go:49-55]()[internal/cloud/autosync/manager.go:79-97]() |
| `Entity` | Entity category represented by the entry. [internal/cloud/autosync/manager.go:49-55]() |
| `EntityKey` | Entity identifier carried with the entry. [internal/cloud/autosync/manager.go:49-55]() |
| `Op` | Operation name carried with the entry, such as the `upsert` used in relation-apply test fixtures. [internal/cloud/autosync/manager.go:49-55]()[internal/store/sync_apply_test.go:169-190]() |
| `Payload` | JSON-encoded entity data. Outbound uses `json.RawMessage`; the local journal interface returns `store.SyncMutation`. [internal/cloud/autosync/manager.go:49-55]()[internal/cloud/autosync/manager.go:79-97]() |
| `Seq` | Cloud sequence on pulled entries; pulls use a `sinceSeq` cursor. [internal/cloud/autosync/manager.go:61-75]()[internal/cloud/autosync/manager.go:150-154]() |
| `OccurredAt` | Timestamp carried by pulled entries. [internal/cloud/autosync/manager.go:61-69]() |

Sources: [internal/cloud/autosync/manager.go:45-75]()[internal/store/sync_apply_test.go:169-190]()

---

## Autosync Manager

`autosync.Manager` is designed for long-lived local processes. Its package contract describes lease acquisition, mutation push and cursor-based pull, dirty-state wakeups, periodic checks, retry backoff, degraded-state tracking, and context-driven shutdown. [internal/cloud/autosync/manager.go:1-12]()

Sources: [internal/cloud/autosync/manager.go:1-12]()

### Sync State Machine

The manager exposes phase constants for idle, pushing, pulling, push failure, pull failure, backoff, healthy, and disabled states. The available source defines these phase names; the diagram summarizes their operational grouping without asserting a specific transition graph. [internal/cloud/autosync/manager.go:32-43]()

**Sync phases and manager operations**

```mermaid
flowchart LR
    Idle["PhaseIdle"] --> Pushing["PhasePushing"]
    Pushing --> Pulling["PhasePulling"]
    Pushing --> PushFailed["PhasePushFailed"]
    Pulling --> Healthy["PhaseHealthy"]
    Pulling --> PullFailed["PhasePullFailed"]
    PushFailed --> Backoff["PhaseBackoff"]
    PullFailed --> Backoff
    Backoff --> Idle
    Idle --> Disabled["PhaseDisabled"]
```

Sources: [internal/cloud/autosync/manager.go:32-43]()

### Lease and Backoff Management

`LocalStore` exposes `AcquireSyncLease(targetKey, owner, ttl, now)` and `ReleaseSyncLease(targetKey, owner)`, which let the manager coordinate ownership of a sync target through the local store. The package description identifies the lease as SQLite-backed and says it prevents duplicate workers. [internal/cloud/autosync/manager.go:1-8]()[internal/cloud/autosync/manager.go:79-97]()

The package description also specifies exponential backoff with jitter, bounded by a maximum retry policy, and graceful shutdown through context cancellation. The configuration values and exact timing defaults are not established by the provided implementation excerpt. [internal/cloud/autosync/manager.go:1-12]()

Sources: [internal/cloud/autosync/manager.go:1-12]()[internal/cloud/autosync/manager.go:79-97]()

---

## Project Enrollment

The manager’s local-store contract includes `CountPendingNonEnrolledSyncMutations`, making non-enrolled pending entries visible to sync policy and diagnostics. It also optionally detects an `EnsureEnrolledProjectSyncMutations` capability, indicating that enrolled-project repair may be available on stores that implement it. [internal/cloud/autosync/manager.go:79-101]()

Outbound policy handling distinguishes known per-entry blocks from other failures. `safeOutboundBlock` recognizes non-enrolled pending mutations and prompt preflight errors; for joined errors, it permits bypassing the push gate only when every child is a recognized safe block. [internal/cloud/autosync/manager.go:109-148]()

The manager’s tests check that policy failures are persisted with a reason and actionable project guidance, including naming the project denied by the server. [internal/cloud/autosync/manager_test.go:186-230]()

**Enrollment filtering: policy concepts to code entities**

```mermaid
flowchart LR
    EnrolledProject["Enrolled project"] --> PendingList["ListPendingSyncMutations"]
    PendingList --> Entries["MutationEntry"]
    NonEnrolled["Non-enrolled pending project"] --> Count["CountPendingNonEnrolledSyncMutations"]
    Count --> Block["nonEnrolledPendingError"]
    Preflight["promptPreflightError"] --> SafeBlock["safeOutboundBlock"]
    Block --> SafeBlock
    SafeBlock --> Guidance["nonEnrolledPendingMessage"]
    ServerDenied["HTTP 403 policy denial"] --> Failure["recordFailureWithReason"]
```

Sources: [internal/cloud/autosync/manager.go:49-55]()[internal/cloud/autosync/manager.go:79-83]()[internal/cloud/autosync/manager.go:109-148]()[internal/cloud/autosync/manager_test.go:186-230]()

---

## Push/Pull Protocol

### Implementation Details

The manager-facing transport contract separates outbound mutation batches from cursor-based pulls. `PushMutations` accepts entries and returns accepted sequence numbers; `PullMutations` accepts a cursor and limit and returns mutations, a `HasMore` flag, and the latest sequence. [internal/cloud/autosync/manager.go:45-75]()[internal/cloud/autosync/manager.go:150-154]()

| Phase | Manager-facing operation | Endpoint exercised by test | Protocol role |
|---|---|---|---|
| Push | `PushMutations(mutations)` | `POST /sync/mutations/push` | Sends entries and receives `accepted_seqs`. [internal/cloud/autosync/manager.go:57-59]()[internal/cloud/autosync/manager.go:150-154]()[cmd/engram/autosync_e2e_test.go:76-103]() |
| Pull | `PullMutations(sinceSeq, limit)` | `GET /sync/mutations/pull` | Fetches entries after a cursor; response includes mutations, `has_more`, and `latest_seq`. [internal/cloud/autosync/manager.go:61-75]()[internal/cloud/autosync/manager.go:150-154]()[cmd/engram/autosync_e2e_test.go:105-129]() |

The round-trip test models the server assigning monotonically increasing sequences during push, then returning entries whose sequence exceeds `since_seq` during pull. It starts the manager, calls `NotifyDirty`, and waits for the healthy phase. [cmd/engram/autosync_e2e_test.go:66-174]()

**Push and pull: manager interface to HTTP protocol**

```mermaid
sequenceDiagram
    participant Local as "LocalStore"
    participant Manager as "autosync.Manager"
    participant Adapter as "mutationTransportAdapter"
    participant Cloud as "Cloud mutation endpoints"
    Local->>Manager: "ListPendingSyncMutations"
    Manager->>Adapter: "PushMutations"
    Adapter->>Cloud: "POST /sync/mutations/push"
    Cloud-->>Adapter: "accepted_seqs"
    Adapter-->>Manager: "PushMutationsResult"
    Manager->>Adapter: "PullMutations(sinceSeq, limit)"
    Adapter->>Cloud: "GET /sync/mutations/pull"
    Cloud-->>Adapter: "mutations, has_more, latest_seq"
    Adapter-->>Manager: "PullMutationsResponse"
    Manager->>Local: "ApplyPulledMutation"
```

Sources: [internal/cloud/autosync/manager.go:45-75]()[internal/cloud/autosync/manager.go:79-97]()[internal/cloud/autosync/manager.go:150-154]()[cmd/engram/autosync_e2e_test.go:76-155]()

The manager’s `LocalStore` contract includes both high-level pending-list and per-sequence acknowledgement operations. It also includes `GetSyncState`, which provides the state needed by the manager’s target-specific synchronization workflow. [internal/cloud/autosync/manager.go:79-97]()

Sources: [internal/cloud/autosync/manager.go:79-97]()

### Materialization and Idempotency

Pulled entries are handed to the local store through `ApplyPulledMutation` or `ApplyPulledMutationPreservingSyncState`. The latter is a separate interface method so callers can preserve sync state while applying a remote mutation. [internal/cloud/autosync/manager.go:79-97]()

Relation mutations can be deferred when their referenced observations are missing or have incompatible effective projects. The tests verify that these cases produce diagnostic errors, are recorded as deferred, and are replayed by scope. At the retry cap, the test expects the row to become `dead` rather than applying the unsafe relation. [internal/store/sync_apply_test.go:12-99]()

The store contract exposes `ListDeferredProjectsForTarget`, `ReplayDeferredForScope`, and `CountDeferredAndDeadForScope`, which the manager can use to find and replay deferred work and report its status. [internal/cloud/autosync/manager.go:79-97]()

Sources: [internal/cloud/autosync/manager.go:79-97]()[internal/store/sync_apply_test.go:12-99]()

---

## Cloud Transport and Security

The provided cloud transport source defines `RemoteTransport` for a server URL, token, project, and HTTP clients. Its constructor normalizes the project and requires it to be non-empty. When a bearer token is present, the base URL must use HTTPS, and redirects are rejected if they would downgrade to HTTP. [internal/cloud/remote/transport.go:25-31]()[internal/cloud/remote/transport.go:93-135]()

`RemoteTransport` classifies HTTP status failures: `401` is an authentication failure, `403` is a policy failure, and response bodies may carry machine-readable error class and code fields. The autosync manager consumes optional auth/policy error capabilities without importing the remote package directly. [internal/cloud/remote/transport.go:40-90]()[internal/cloud/autosync/manager.go:173-179]()

The mutation transport integration test verifies that the adapter sends a bearer token over TLS and forwards session-authority and prompt-pair-claim requests to their respective sync routes. The mutation push/pull round-trip test separately verifies bearer authentication for the mutation endpoints. [cmd/engram/autosync_e2e_test.go:23-64]()[cmd/engram/autosync_e2e_test.go:76-83]()

Sources: [internal/cloud/remote/transport.go:25-31]()[internal/cloud/remote/transport.go:40-90]()[internal/cloud/remote/transport.go:93-135]()[internal/cloud/autosync/manager.go:173-179]()[cmd/engram/autosync_e2e_test.go:23-64]()[cmd/engram/autosync_e2e_test.go:76-83]()

---

# Page: TUI Implementation

# TUI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tui/model.go](internal/tui/model.go)
- [internal/tui/model_test.go](internal/tui/model_test.go)
- [internal/tui/styles.go](internal/tui/styles.go)
- [internal/tui/update.go](internal/tui/update.go)
- [internal/tui/update_test.go](internal/tui/update_test.go)
- [internal/tui/view.go](internal/tui/view.go)
- [internal/tui/view_test.go](internal/tui/view_test.go)

</details>



The TUI (Terminal User Interface) provides an interactive, full-screen terminal application for browsing Engram memories, sessions, and statistics. This implementation uses the Bubbletea framework and follows the Elm Architecture pattern (Model-Update-View).

## Bubbletea Architecture Pattern

The TUI implementation follows the **Elm Architecture** as enforced by the Bubbletea framework. This pattern separates state, event handling, and rendering into three pure functions.

**Diagram: Bubbletea Runtime Loop**

```mermaid
graph TB
    Init["Model.Init()"] --> InitCmd["tea.Cmd<br/>(loadStats, checkForUpdate)"]
    InitCmd --> Runtime["Bubbletea Runtime"]
    
    Runtime -->|"execute cmd"| LoadData["loadStats()<br/>checkForUpdate()"]
    LoadData -->|"return msg"| Update["Model.Update(msg)"]
    
    Update -->|"tea.KeyMsg"| KeyRouter["handleKeyPress(key)"]
    Update -->|"data loaded"| HandleData["Handle custom msg<br/>(statsLoadedMsg, etc)"]
    
    KeyRouter -->|"(Model, Cmd)"| Runtime
    HandleData -->|"(Model, Cmd)"| Runtime
    
    Runtime -->|"render"| View["Model.View()"]
    View -->|"string"| Terminal["Terminal Display"]
    
    Terminal -->|"user input"| Runtime
```

Sources: `[internal/tui/model.go:263-269]()`, `[internal/tui/update.go:17-152]`, `[internal/tui/view.go:61-106]()`

### The Three Core Functions

| Function | Signature | Purpose | File Location |
|----------|-----------|---------|---------------|
| `Init()` | `Model.Init() tea.Cmd` | Loads initial data (stats, update check), enters alt screen | `[internal/tui/model.go:263-269]()` |
| `Update(msg)` | `Model.Update(msg tea.Msg) (tea.Model, tea.Cmd)` | Handles all events (key presses, data loaded), returns updated model and optional command | `[internal/tui/update.go:17-247]()` |
| `View()` | `Model.View() string` | Renders current screen to string, applies app-wide styling | `[internal/tui/view.go:61-106]()` |

Sources: `[internal/tui/model.go:263-269]()`, `[internal/tui/update.go:17-247]()`, `[internal/tui/view.go:61-106]()`

## State Management (Model Struct)

All TUI state lives in a single `Model` struct. This includes the current screen, cursor position, scroll offset, loaded data, and screen-specific state.

**Diagram: Model State Organization**

```mermaid
graph TB
    subgraph "Model Struct [internal/tui/model.go:153-235]"
        
        subgraph "Core State"
            Screen["Screen: Screen"]
            PrevScreen["PrevScreen: Screen"]
            Cursor["Cursor: int"]
            Scroll["Scroll: int"]
        end
        
        subgraph "Dashboard State"
            Stats["Stats: *store.Stats"]
            UpdateMsg["UpdateMsg: string"]
        end
        
        subgraph "Search State"
            SearchInput["SearchInput: textInput"]
            SearchResults["SearchResults: []store.SearchResult"]
        end
        
        subgraph "Cloud State"
            CloudConfigInput["CloudConfigInput: textInput"]
            CloudStatusHealth["CloudStatusHealth: string"]
            CloudEnrollmentItems["CloudEnrollmentItems: []cloudEnrollmentItem"]
        end
        
        subgraph "Setup State"
            SetupAgents["SetupAgents: []setup.Agent"]
            SetupInstalling["SetupInstalling: bool"]
            SetupSpinner["SetupSpinner: spinner.Model"]
        end
    end
```

Sources: `[internal/tui/model.go:153-235]()`

### Screen Routing

The TUI defines several screens as a `Screen` type enumeration `[internal/tui/model.go:27-43]()`. The `View()` function acts as the main router, delegating to specific view functions based on the current `m.Screen` value `[internal/tui/view.go:63-95]()`.

| Screen Constant | View Function | Purpose |
|-----------------|---------------|---------|
| `ScreenDashboard` | `viewDashboard()` | Main landing page with stats and menu |
| `ScreenSearch` | `viewSearch()` | Keyword search input interface |
| `ScreenSearchResults` | `viewSearchResults()` | List of observations matching query |
| `ScreenRecent` | `viewRecent()` | Timeline of latest memories |
| `ScreenObservationDetail` | `viewObservationDetail()` | Full content of a specific memory |
| `ScreenTimeline` | `viewTimeline()` | Contextual neighborhood of a memory |
| `ScreenSessions` | `viewSessions()` | List of coding sessions |
| `ScreenSessionDetail` | `viewSessionDetail()` | Observations within a specific session |
| `ScreenSetup` | `viewSetup()` | Agent plugin installation wizard |
| `ScreenCloudSettings` | `viewCloudSettings()` | Cloud sync configuration menu |
| `ScreenCloudConfig` | `viewCloudConfig()` | Cloud server URL configuration |
| `ScreenCloudStatus` | `viewCloudStatus()` | Health and sync status for cloud |
| `ScreenCloudEnrollment`| `viewCloudEnrollment()`| Project selection for cloud sync |

Sources: `[internal/tui/model.go:30-43]`, `[internal/tui/view.go:64-93]()`

## Update Loop and Event Handling

The `Update()` function is the central event router. It handles global window resizing and `ctrl+c` quitting before delegating specific key presses to screen-specific handlers `[internal/tui/update.go:17-38]()`.

**Diagram: Update Message Flow**

```mermaid
graph TB
    Update["Update(msg tea.Msg) [internal/tui/update.go:17]"]
    
    Update -->|"tea.WindowSizeMsg"| WindowSize["m.Width = msg.Width<br/>m.Height = msg.Height"]
    Update -->|"tea.KeyMsg"| KeyRouter["handleKeyPress(key string)"]
    Update -->|"statsLoadedMsg"| SetStats["m.Stats = msg.stats"]
    Update -->|"searchResultsMsg"| SearchResults["m.SearchResults = msg.results<br/>m.Screen = ScreenSearchResults"]
    Update -->|"observationDetailMsg"| ObsDetail["m.SelectedObservation = msg.observation<br/>m.Screen = ScreenObservationDetail"]
    Update -->|"cloudPingMsg"| CloudPing["m.CloudConfigPingStatus = msg.status"]
    
    KeyRouter --> ScreenSwitch{"m.Screen?"}
    ScreenSwitch -->|"ScreenDashboard"| DashboardKeys["handleDashboardKeys(key)"]
    ScreenSwitch -->|"ScreenSearch"| SearchKeys["handleSearchInputKeys(msg)"]
```

Sources: `[internal/tui/update.go:17-152]`, `[internal/tui/update.go:209-247]()`

### Key Handler Patterns

Key handlers follow consistent patterns for navigation and selection:
- **Vim Keys**: `j`/`k` are used globally for vertical navigation.
- **Pagination**: List views calculate scroll offsets based on terminal `m.Height` to manage the `m.Scroll` offset.
- **Input Focus**: When `ScreenSearch` is active and the input is focused, `handleSearchInputKeys` intercepts keys to allow typing `[internal/tui/update.go:30-34]()`.
- **Back Navigation**: `esc` typically returns to the dashboard or previous list `[internal/tui/update_test.go:40-44]()`.

## Asynchronous Data Loading

Data is loaded via `tea.Cmd` functions that perform store queries in the background and return messages to the `Update` loop.

| Command | Store Method Called | Result Message |
|---------|---------------------|----------------|
| `loadStats()` | `s.Stats()` | `statsLoadedMsg` |
| `searchMemories()` | `s.Search()` | `searchResultsMsg` |
| `loadRecentObservations()` | `s.AllObservations()` | `recentObservationsMsg` |
| `loadObservationDetail()` | `s.GetObservation()` | `observationDetailMsg` |
| `loadTimeline()` | `s.Timeline()` | `timelineMsg` |
| `loadRecentSessions()` | `s.AllSessions()` | `recentSessionsMsg` |
| `loadCloudEnrollmentCmd()`| `s.GetProjects()` | `cloudEnrollmentLoadedMsg`|

Sources: `[internal/tui/model.go:67-149]`, `[internal/tui/update.go:40-208]()`

## Styling and View Rendering

The TUI uses `lipgloss` for a consistent visual identity. Styles are centralized in `styles.go` `[internal/tui/styles.go:7-213]()`.

### Layout and Components
- **Logo**: A multi-row ASCII art header with a color gradient (Mauve to Green) `[internal/tui/view.go:15-57]()`.
- **Stats Card**: A bordered container displaying session and observation counts on the dashboard `[internal/tui/view.go:130-143]()`.
- **Observation List**: A standard renderer for list items that includes a type badge (e.g., "bugfix"), title, and content preview `[internal/tui/view_test.go:39-78]()`.

### Scroll Implementation
For detail views like `ScreenObservationDetail`, the TUI tracks `m.DetailScroll` `[internal/tui/model.go:182]()`. In list views, it uses `m.Scroll` to determine the window of items to render from the underlying data slice.

Sources: `[internal/tui/styles.go:7-213]`, `[internal/tui/view.go:15-57]()`

## Cloud Sync Interface

The TUI provides several screens for managing Cloud Sync:
1. **Configuration**: `ScreenCloudConfig` allows users to set the Server URL and test connectivity via `pingCloudServer` `[internal/tui/update.go:179]()`.
2. **Status**: `ScreenCloudStatus` displays the last sync time, pending mutations, and server health `[internal/tui/update.go:163-182]()`.
3. **Enrollment**: `ScreenCloudEnrollment` allows users to toggle which local projects should be synced to the cloud `[internal/tui/update.go:184-199]()`.

Sources: `[internal/tui/model.go:40-43]`, `[internal/tui/update.go:149-247]()`

## Setup and Installation Wizard

The `ScreenSetup` interface manages agent plugin installation. It utilizes a `spinner.Model` to provide visual feedback during the installation process `[internal/tui/model.go:209]()`.

1. **Installation**: Triggered as a `tea.Cmd`, calling the installation logic in the `setup` package.
2. **Feedback**: `Update()` handles `spinner.TickMsg` to animate the UI while `m.SetupInstalling` is true `[internal/tui/update_test.go:146-151]()`.
3. **Completion**: `setupInstallMsg` transitions the UI to the result screen, showing destination paths and next steps `[internal/tui/update.go:133-148]()`.
4. **Claude Code Special Case**: For `claude-code`, the UI displays an additional allowlist prompt before marking setup as done `[internal/tui/update.go:142-146]()`.

Sources: `[internal/tui/update.go:132-148]`, `[internal/tui/view_test.go:127-155]()`

---

# Page: Data Model and Schema

# Data Model and Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [DOCS.md](DOCS.md)
- [cmd/engram/compatibility.go](cmd/engram/compatibility.go)
- [docs/bundled-upgrade.md](docs/bundled-upgrade.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/compatibility.go](internal/server/compatibility.go)
- [internal/server/compatibility_test.go](internal/server/compatibility_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/compatibility.go](internal/store/compatibility.go)
- [internal/store/compatibility_test.go](internal/store/compatibility_test.go)
- [internal/store/migrate_copy.go](internal/store/migrate_copy.go)
- [internal/store/migrate_copy_catalog_test.go](internal/store/migrate_copy_catalog_test.go)
- [internal/store/migrate_copy_quoted_test.go](internal/store/migrate_copy_quoted_test.go)
- [internal/store/migrate_copy_test.go](internal/store/migrate_copy_test.go)
- [internal/store/migrate_copy_upgrade_test.go](internal/store/migrate_copy_upgrade_test.go)
- [internal/store/migrate_copy_v340_test.go](internal/store/migrate_copy_v340_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)
- [internal/store/symlink_fixture_test.go](internal/store/symlink_fixture_test.go)
- [internal/store/testdata/migrate_copy_upgraded_catalog.json](internal/store/testdata/migrate_copy_upgraded_catalog.json)
- [internal/store/testdata/migrate_copy_upgraded_provenance.json](internal/store/testdata/migrate_copy_upgraded_provenance.json)
- [internal/store/testdata/migrate_copy_v3.4.0_catalog.json](internal/store/testdata/migrate_copy_v3.4.0_catalog.json)
- [internal/store/testdata/migrate_copy_v3.4.0_provenance.json](internal/store/testdata/migrate_copy_v3.4.0_provenance.json)

</details>



This document describes Engram’s local SQLite data model, schema ownership, search and synchronization structures, and the compatibility checks and copy-based migrations used when upgrading supported databases. The store package is the persistence layer used by the HTTP server, MCP server, CLI, and plugins. [internal/store/store.go:1-6]()

---

## Overview

Engram uses SQLite with FTS5 for local persistent memory. Its schema supports session-associated memory records, full-text search, and synchronization state. Schema creation and migration belong to `internal/store`; application interfaces use the store rather than defining their own persistence layer. [internal/store/store.go:1-6]()

The schema is organized into four logical areas:

1. **Core memory tables** — `sessions`, `observations`, and `user_prompts`.
2. **Memory relations** — `memory_relations` and deferred relation-apply state.
3. **Full-text search** — FTS5 indexes for observations and prompts.
4. **Sync metadata** — mutation records, per-target sync state, and project enrollment.

The table names and field descriptions below summarize the schema documented for this page. For migration compatibility, catalog admission is stricter than matching table names or `user_version`: it compares the complete normalized catalog against an accepted catalog shape. [docs/bundled-upgrade.md:45-87]()

| Concern | Representative schema objects | Role |
|---|---|---|
| Session and memory data | `sessions`, `observations`, `user_prompts` | Store sessions and the memories or prompts associated with them. |
| Memory relationships | `memory_relations`, `sync_apply_deferred` | Represent links between observations and defer relation application when dependencies are absent. |
| Search | `observations_fts`, `prompts_fts` | Provide full-text search indexes maintained alongside their source records. |
| Synchronization | `sync_mutations`, `sync_state`, `sync_enrolled_projects` | Record changes and maintain synchronization state and project enrollment. |

Sources: [internal/store/store.go:1-6](), [docs/bundled-upgrade.md:45-87]()

### SQLite and Store Ownership

`internal/store` is the core persistence package. Other components, including the HTTP and MCP servers, work through the store package. [internal/store/store.go:1-6]()

The supplied code excerpts do not include the store’s migration definitions or database-connection setup, so this page does not prescribe SQLite pragma values or enumerate every current column and constraint. For a recovery copy, the documented checks include SQLite integrity and complete catalog validation before the copied database is opened through ordinary `Store.New`. [docs/bundled-upgrade.md:45-47]()

Sources: [internal/store/store.go:1-6](), [docs/bundled-upgrade.md:45-47]()

---

## Database Entity Relationship

This diagram summarizes the documented relationships among core records, search indexes, relations, and synchronization metadata. It is a conceptual map, not a substitute for the complete SQL catalog used in compatibility checks. [docs/bundled-upgrade.md:45-87]()

```mermaid
erDiagram
    "sessions[sessions]" ||--o{ "observations[observations]" : "contains"
    "sessions[sessions]" ||--o{ "user_prompts[user_prompts]" : "contains"
    "observations[observations]" ||--o{ "memory_relations[memory_relations]" : "source_or_target"
    "observations[observations]" ||--o| "observations_fts[observations_fts]" : "search_index"
    "user_prompts[user_prompts]" ||--o| "prompts_fts[prompts_fts]" : "search_index"
    "sync_mutations[sync_mutations]" }o--|| "sync_state[sync_state]" : "target_state"
    "sync_enrolled_projects[sync_enrolled_projects]" ||--o{ "sync_mutations[sync_mutations]" : "project_sync_scope"
    "sync_apply_deferred[sync_apply_deferred]" }o--o{ "observations[observations]" : "awaits_observation_dependencies"
```

Sources: [internal/store/store.go:1-6](), [docs/bundled-upgrade.md:45-87]()

---

## Core Memory Tables

### `sessions`

Sessions provide a record associated with memory and prompt data. The bundled migration-copy fixtures demonstrate `sessions` records with an `id`, `project`, `ownership_mode`, `directory`, and `started_at`; those fixture columns should not be taken as a complete current-schema definition. [internal/store/migrate_copy_catalog_test.go:89-93]()

### `observations`

Observations are persistent memory records. The historical fixture exercises fields including `sync_id`, `session_id`, `type`, `title`, `content`, `project`, `scope`, and `deleted_at`. The same fixture documents `observations.org` as an additive migration: pre-existing rows retain `NULL` in the newly added column. [internal/store/migrate_copy_catalog_test.go:89-92](), [internal/store/migrate_copy_catalog_test.go:166-179]()

The store exposes errors and validation concepts for observation identity, project ownership, title and content requirements, replay operations, and find-and-replace updates. These are application-level contracts; the supplied excerpt does not expose the SQL constraints implementing them. [internal/store/store.go:85-100]()

### `user_prompts`

The bundled historical fixture inserts prompt data using `session_id`, `content`, and `project`, and identifies `user_prompts` as persistent state. [internal/store/migrate_copy_catalog_test.go:89-93]()

Sources: [internal/store/store.go:85-100](), [internal/store/migrate_copy_catalog_test.go:89-93](), [internal/store/migrate_copy_catalog_test.go:166-179]()

---

## Memory Relations and Conflict Resolution

### `memory_relations`

Relations connect observations. The store defines `ErrCrossProjectRelation` for a relation rejected because its source and target observations belong to different projects. It also defines `ErrRelationFKMissing` and `ErrRelationProjectMismatch` for relation-apply preconditions that can be handled as deferred synchronization dependencies. [internal/store/store.go:102-118]()

### `sync_apply_deferred`

When a relation’s referenced observations are missing locally, the store’s documented contract is to record the mutation in `sync_apply_deferred` and acknowledge the sequence so that the synchronization cursor does not stall. Invalid or undecodable relation payloads can be recorded with `apply_status='dead'` and are not automatically retried. [internal/store/store.go:102-124]()

### Relation Application Flow

The diagram connects synchronization behavior to the store’s relation-apply contracts. [internal/store/store.go:102-124]()

```mermaid
flowchart TD
    "PulledMutation[pulled_relation_mutation]" --> "ApplyRelation[apply_relation]"
    "ApplyRelation[apply_relation]" --> "CheckEndpoints[check_observation_endpoints]"
    "CheckEndpoints[check_observation_endpoints]" --> "EndpointsPresent[endpoints_present_and_project_matches]"
    "CheckEndpoints[check_observation_endpoints]" --> "Deferred[ sync_apply_deferred_deferred ]"
    "EndpointsPresent[endpoints_present_and_project_matches]" --> "PersistRelation[memory_relations]"
    "Deferred[ sync_apply_deferred_deferred ]" --> "RetryCursor[acknowledged_sequence_can_advance]"
    "ApplyRelation[apply_relation]" --> "Dead[ sync_apply_deferred_dead ]"
```

Sources: [internal/store/store.go:102-124]()

---

## Full-Text Search (FTS5)

The store package describes its persistence engine as SQLite with FTS5 full-text search for storing and retrieving observations. [internal/store/store.go:1-6]()

The schema’s search objects include `observations_fts` and `prompts_fts`. The bundled-upgrade documentation treats their definitions and related catalog objects as part of complete catalog validation. Consequently, a compatible database must match the accepted catalog shape, not merely contain tables with those names. [docs/bundled-upgrade.md:45-87]()

Sources: [internal/store/store.go:1-6](), [docs/bundled-upgrade.md:45-87]()

---

## Sync Metadata and Mutation Flow

The store defines synchronization-related errors and contracts for relation application. In particular, missing relation endpoints are dependency conditions, while cross-project relations are rejected. [internal/store/store.go:102-124]()

### Mutation and Relation Flow

This diagram relates the local store, persisted observations, and deferred relation application to the synchronization contracts documented in the store package. [internal/store/store.go:102-124]()

```mermaid
sequenceDiagram
    participant Agent as "Agent_or_runtime"
    participant Store as "internal/store.Store"
    participant Obs as "observations"
    participant Relation as "memory_relations"
    participant Deferred as "sync_apply_deferred"

    Agent->>Store: "write_memory"
    Store->>Obs: "persist_observation"
    Note over Store,Obs: "Store is the persistent memory engine"
    Store->>Relation: "apply_relation_when_dependencies_exist"
    Store->>Deferred: "defer_when_endpoint_missing"
    Note over Deferred: "Deferred dependency handling permits cursor progress"
```

Sources: [internal/store/store.go:1-6](), [internal/store/store.go:102-124]()

### Sync State and Project Enrollment

The named synchronization objects include `sync_mutations`, `sync_state`, and `sync_enrolled_projects`. Bundled migration-copy fixtures also verify preservation of synchronization state, including rows with target keys such as `cloud` and `cloud:inbox`, and a stored `last_error`. [internal/store/migrate_copy_catalog_test.go:89-99]()

Sources: [internal/store/migrate_copy_catalog_test.go:89-99](), [docs/bundled-upgrade.md:38-43]()

---

## Schema Migrations and Compatibility

### Migration Ownership and Versioning

Copy-based migration runs current migrations on a copied database, not on the original source. Before ordinary `Store.New` opens the output, read-only SQLite inspection of the copied logical database—including its WAL—must pass integrity and complete catalog checks. Current migrations then run on the copy, followed by integrity verification and a checked close. [docs/bundled-upgrade.md:45-47](), [docs/bundled-upgrade.md:82-87]()

A shared `user_version` is not sufficient evidence of compatibility. The documented admission process rejects unknown or missing objects, changes to columns, constraints or triggers, future versions, and rollback journals. [docs/bundled-upgrade.md:82-87]()

### Accepted Catalog Shapes

The documented compatibility profiles are bounded:

| Catalog shape | Admission basis |
|---|---|
| Current catalog | Complete catalog generated by the current store migrations. |
| Pre-`org` / pre-delete-evidence shape | Current catalog with the documented `observations.org` and `idx_obs_org` additions, and `sync_chunk_delete_evidence` table and autoindex absent. Other objects and constraints must match current exactly. |
| Legacy derived shape | Catalog without `session_finalizations` and without `superseded_by_sync_id` on `observations` and `sync_delete_tombstones`. |
| `v3.4.0` catalog | Exact complete catalog generated by the `v3.4.0` migration source. |
| `v3.6.0` catalog | Exact complete catalog generated by the `v3.6.0` migration source, before the documented lowercase-project indexes and accent-insensitive trigram FTS migration. |

Historical profiles use a fixed digest over the normalized catalog. The pre-`org` / pre-delete-evidence shape is derived from the current catalog instead of being selected by a release digest. Catalog object counts or inventory matches alone do not authorize migration. [docs/bundled-upgrade.md:47-73]()

The documented compatibility boundary is intentionally limited: it does not establish support for every historical upgrade path, arbitrary table-name quoting, or partial combinations of the `v3.6.0` catalog differences. A known `sync_chunks` table-name header produced by SQLite rebuild/rename is the only documented quoting equivalence; other catalog details remain subject to comparison. [docs/bundled-upgrade.md:49-80]()

### Compatibility Probing Flow

The migration-copy compatibility probe is distinct from opening the source with SQLite: source files are inspected and copied, then read-only SQLite validation is performed on the copy. Compatibility is decided from the complete catalog and integrity checks before `Store.New` runs migrations on that output. [internal/store/migrate_copy.go:33-37](), [internal/store/migrate_copy.go:95-120](), [docs/bundled-upgrade.md:38-47]()

```mermaid
flowchart TD
    "Source[source_directory]" --> "ManifestBefore[copy_manifest_before]"
    "ManifestBefore[copy_manifest_before]" --> "Copy[copy_directory_without_opening_source_sqlite]"
    "Copy[copy_directory_without_opening_source_sqlite]" --> "CopiedDB[output_engram.db_and_wal]"
    "CopiedDB[output_engram.db_and_wal]" --> "Probe[read_only_integrity_and_catalog_probe]"
    "Probe[read_only_integrity_and_catalog_probe]" --> "Accepted[accepted_complete_catalog]"
    "Probe[read_only_integrity_and_catalog_probe]" --> "Rejected[unknown_or_incompatible_catalog]"
    "Accepted[accepted_complete_catalog]" --> "Migrate[Store.New_runs_current_migrations_on_copy]"
    "Migrate[Store.New_runs_current_migrations_on_copy]" --> "Verify[copy_integrity_and_checked_close]"
    "Verify[copy_integrity_and_checked_close]" --> "ManifestAfter[copy_manifest_after]"
    "ManifestAfter[copy_manifest_after]" --> "Result[MigrateCopyResult]"
```

Sources: [internal/store/migrate_copy.go:33-37](), [internal/store/migrate_copy.go:95-120](), [internal/store/migrate_copy.go:122-149](), [docs/bundled-upgrade.md:38-47]()

---

## Bundled `migrate-copy` Upgrades

`engram migrate-copy` is an explicit operator recovery command. It does not stop clients, choose an active directory, register provenance, change Shell admission policy, or promote the output. Operators must stop every process using the source and keep both directories under exclusive control during the copy and any later promotion. `--confirm-quiescent` is explicit operator confirmation, not an inferred lease. [docs/bundled-upgrade.md:1-15](), [docs/bundled-upgrade.md:32-35]()

The implementation requires confirmation, canonical absolute source and output paths, disjoint directories, a nonexistent output path, and a source directory containing `engram.db` and a valid `.instance-id`. It rejects symlink path components and checks physical overlap with existing output ancestors before creating the output. [internal/store/migrate_copy.go:33-87]()

The operation copies the directory without opening source SQLite. It validates the copied database, checks the source manifest again, runs `New` on the output, performs an integrity check, verifies that the instance identity was preserved, closes the store, and checks the source manifest again. A failure after output creation retains that incomplete output; it must not be used or promoted. [internal/store/migrate_copy.go:33-37](), [internal/store/migrate_copy.go:87-94](), [internal/store/migrate_copy.go:95-149]()

### `MigrateCopy` Sequence

```mermaid
sequenceDiagram
    participant Operator as "operator"
    participant MigrateCopy as "store.MigrateCopy"
    participant Source as "source_directory"
    participant Output as "output_directory"
    participant SQLite as "copied_database"

    Operator->>MigrateCopy: "confirm_quiescent_and_paths"
    MigrateCopy->>Source: "copy_manifest_before"
    MigrateCopy->>Output: "create_new_private_output"
    MigrateCopy->>Source: "copy_files_without_opening_source_sqlite"
    MigrateCopy->>SQLite: "read_only_integrity_and_catalog_validation"
    MigrateCopy->>Source: "verify_manifest_unchanged"
    MigrateCopy->>Output: "New(Config{DataDir: output})"
    Output->>SQLite: "run_current_migrations"
    MigrateCopy->>SQLite: "verify_integrity_and_instance_identity"
    MigrateCopy->>Source: "verify_manifest_unchanged_again"
    MigrateCopy-->>Operator: "MigrateCopyResult"
```

Sources: [internal/store/migrate_copy.go:33-37](), [internal/store/migrate_copy.go:72-87](), [internal/store/migrate_copy.go:95-149]()

### Copy Scope and Result Contract

The copy preserves the complete directory state, including the database, WAL, configuration, local identity, replication cursors and journals, tombstones, and other non-exported state. The documented exception is `engram.db-shm`, which is omitted because SQLite regenerates it in the output. [docs/bundled-upgrade.md:36-43]()

`MigrateCopyResult` reports `SourceDir`, `OutputDir`, `InstanceID`, and `MigrationCompleted`. A successful result means migration completed, integrity passed, and the destination handle closed successfully. It does not mean Shell has admitted or promoted the output, that provenance was updated, or that the source will remain quiescent. [internal/store/migrate_copy.go:19-26](), [internal/store/migrate_copy.go:129-149](), [docs/bundled-upgrade.md:95-110]()

Sources: [internal/store/migrate_copy.go:19-26](), [internal/store/migrate_copy.go:129-149](), [docs/bundled-upgrade.md:36-43](), [docs/bundled-upgrade.md:95-110]()

---

## Diagnostic and Repair Data

The store defines errors for invalid or missing relation dependencies and for permanently failed relation application. Its comments specify that missing-relation dependencies are recorded in `sync_apply_deferred` and acknowledged so the synchronization cursor does not stall; permanently invalid payloads use `apply_status='dead'`. [internal/store/store.go:102-124]()

Bundled migration-copy regression fixtures verify historical catalog shapes and retained logical state. The catalog test checks a fixed digest for the `v3.6.0` fixture and reconstructs the expected catalog before using it for migration-copy tests. [internal/store/migrate_copy_catalog_test.go:16-33](), [internal/store/migrate_copy_catalog_test.go:46-87]()

Sources: [internal/store/store.go:102-124](), [internal/store/migrate_copy_catalog_test.go:16-33](), [internal/store/migrate_copy_catalog_test.go:46-87]()

---

# Page: Conflict Detection and LLM Integration

# Conflict Detection and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/conflicts.go](cmd/engram/conflicts.go)
- [cmd/engram/conflicts_scan_mode_test.go](cmd/engram/conflicts_scan_mode_test.go)
- [cmd/engram/conflicts_test.go](cmd/engram/conflicts_test.go)
- [internal/agentops/consolidate.go](internal/agentops/consolidate.go)
- [internal/agentops/judgments.go](internal/agentops/judgments.go)
- [internal/cloud/chunkcodec/review_sync_test.go](internal/cloud/chunkcodec/review_sync_test.go)
- [internal/mcp/consolidate.go](internal/mcp/consolidate.go)
- [internal/mcp/consolidate_test.go](internal/mcp/consolidate_test.go)
- [internal/mcp/mcp_compare_test.go](internal/mcp/mcp_compare_test.go)
- [internal/mcp/mcp_conflict_loop_test.go](internal/mcp/mcp_conflict_loop_test.go)
- [internal/mcp/search_query_limit_test.go](internal/mcp/search_query_limit_test.go)
- [internal/store/judge_by_semantic_test.go](internal/store/judge_by_semantic_test.go)
- [internal/store/relation_backfill_test.go](internal/store/relation_backfill_test.go)
- [internal/store/relations.go](internal/store/relations.go)
- [internal/store/relations_scan_batch.go](internal/store/relations_scan_batch.go)
- [internal/store/relations_test.go](internal/store/relations_test.go)
- [internal/store/review_events_test.go](internal/store/review_events_test.go)
- [internal/store/review_precision_test.go](internal/store/review_precision_test.go)
- [internal/store/review_sync_test.go](internal/store/review_sync_test.go)
- [internal/store/scan_batch_test.go](internal/store/scan_batch_test.go)
- [internal/store/scan_page_test.go](internal/store/scan_page_test.go)
- [internal/store/scan_query_limit_test.go](internal/store/scan_query_limit_test.go)
- [internal/store/scan_semantic_test.go](internal/store/scan_semantic_test.go)
- [internal/sync/review_equal_test.go](internal/sync/review_equal_test.go)

</details>



## Purpose and scope

This page describes how Engram surfaces potentially related memories, records pending relations for review, and supports semantic judgments and consolidation. It covers the store’s candidate and relation vocabulary, the save-to-judge lifecycle demonstrated by integration tests, semantic scan configuration, conflict CLI commands, and the MCP consolidation preview-and-confirm flow. [internal/store/relations.go:15-108](), [internal/mcp/mcp_conflict_loop_test.go:25-38](), [internal/mcp/consolidate.go:18-35]()

**Sources:** [internal/store/relations.go:15-108](), [internal/mcp/mcp_conflict_loop_test.go:25-38](), [internal/mcp/consolidate.go:18-35]()

## Conflict Surfacing Pipeline

Candidate discovery and semantic review are separate steps: candidate matching identifies observations worth reviewing, while a relation verdict records the result of that review. The store defines both the relation vocabulary and the semantic-scan requirements; integration tests exercise a complete save, judge, and search lifecycle. [internal/store/relations.go:17-23](), [internal/store/relations.go:28-69](), [internal/mcp/mcp_conflict_loop_test.go:25-38]()

**Sources:** [internal/store/relations.go:17-23](), [internal/store/relations.go:28-69](), [internal/mcp/mcp_conflict_loop_test.go:25-38]()

### 1. Candidate Discovery (FTS5)

`CandidateOptions` controls candidate lookup. It includes project and scope filters, a per-query `Limit`, BM25 rank controls, an optional query override, a save-relevance option, an option to skip relation insertion, and optional timing diagnostics. The default candidate limit is three; `DefaultScanLimit` is 100. [internal/store/relations.go:25-26](), [internal/store/relations.go:71-118]()

A candidate’s `BM25MaxRank` excludes ranks greater than the configured maximum; the comments specify that smaller raw FTS5 BM25 ranks are better matches. `BM25Floor` preserves a deprecated minimum-rank behavior and cannot be combined with `BM25MaxRank`. With neither option specified, the documented maximum-rank default is `0.0`. [internal/store/relations.go:77-93]()

`RequireSaveRelevance` enables title/topic relevance filtering before the candidate limit and pending-relation inserts. Its comment identifies MCP saves as enabling this option, while broad recall scans and other callers retain the default behavior. `SkipInsert` allows lookup to return candidates without writing rows to `memory_relations`. [internal/store/relations.go:94-104]()

For batched scans, `candidateTerms` converts title words into quoted FTS5 phrases and escapes embedded quotes. `scanCandidateBatch` issues one single-phrase FTS query for each distinct term across a page, collects matching observation row IDs, and then retrieves candidate metadata in bounded chunks. The documented scan candidate budget is 10 per source. [internal/store/relations_scan_batch.go:10-15](), [internal/store/relations_scan_batch.go:26-55](), [internal/store/relations_scan_batch.go:66-84](), [internal/store/relations_scan_batch.go:102-182]()

**Sources:** [internal/store/relations.go:25-26](), [internal/store/relations.go:71-118](), [internal/store/relations_scan_batch.go:10-15](), [internal/store/relations_scan_batch.go:26-55](), [internal/store/relations_scan_batch.go:66-84](), [internal/store/relations_scan_batch.go:102-182]()

### 2. Pending Relations

The store defines `pending` as both a relation value and a judgment status. `pending` is a default state, not an accepted final `mem_judge` verdict: the valid verdict set contains `related`, `compatible`, `scoped`, `conflicts_with`, `supersedes`, and `not_conflict`. [internal/store/relations.go:28-59]()

The save-to-judge integration test verifies that saving an observation with candidates returns `judgment_required: true`, candidate data including a `judgment_id`, and a result containing `CONFLICT REVIEW PENDING`. These test assertions document the surfaced review state and identifier; they do not establish that every save produces candidates. [internal/mcp/mcp_conflict_loop_test.go:65-110]()

**Sources:** [internal/store/relations.go:28-59](), [internal/mcp/mcp_conflict_loop_test.go:65-110]()

### 3. Semantic Judging

`ScanProject` supports semantic operation through `ScanOptions`: when `Semantic` is true, the store requires a non-nil `Runner` and `BuildPrompt` function, otherwise it returns the corresponding sentinel error. [internal/store/relations.go:15-23]()

The semantic scan tests exercise a runner implementing `Compare(context.Context, string)`, a prompt builder taking two `ObservationSnippet` values, and verdicts containing a relation, confidence, reasoning, and model. A successful applied scan is expected to persist a relation; a semantic dry run is tested separately as not writing relation or sync state. [internal/store/scan_semantic_test.go:13-60](), [internal/store/scan_semantic_test.go:100-152](), [internal/store/scan_semantic_test.go:154-208]()

Semantic scans require confidence to be finite and within `[0.0, 1.0]`; the store’s validator rejects NaN, infinities, and values outside that range. [internal/store/relations.go:66-69]()

**Sources:** [internal/store/relations.go:15-23](), [internal/store/relations.go:66-69](), [internal/store/scan_semantic_test.go:13-60](), [internal/store/scan_semantic_test.go:100-152](), [internal/store/scan_semantic_test.go:154-208]()

### 4. Verdict Types

The store’s accepted relation vocabulary is fixed in `relations.go`. `pending` is not accepted as a verdict; it represents the initial state awaiting judgment. The code defines the values but does not prescribe detailed natural-language semantics for each verb. [internal/store/relations.go:28-63]()

| Relation value | Role in the vocabulary |
|---|---|
| `pending` | Default relation state; not a verdict. |
| `related` | Accepted judgment verb. |
| `compatible` | Accepted judgment verb. |
| `scoped` | Accepted judgment verb. |
| `conflicts_with` | Accepted judgment verb. |
| `supersedes` | Accepted judgment verb. |
| `not_conflict` | Accepted judgment verb. |

[internal/store/relations.go:28-63]()

The lifecycle test demonstrates a `supersedes` judgment being persisted with `judgment_status` set to `judged`. It then checks that search output contains a `supersedes:` or `superseded_by:` annotation. [internal/mcp/mcp_conflict_loop_test.go:112-146](), [internal/mcp/mcp_conflict_loop_test.go:147-174]()

**Sources:** [internal/store/relations.go:28-63](), [internal/mcp/mcp_conflict_loop_test.go:112-146](), [internal/mcp/mcp_conflict_loop_test.go:147-174]()

---

## LLM Integration Architecture

This section separates two supported judgment paths evidenced in the provided code: an agent-facing save/judge lifecycle tested through MCP handlers, and a store-level semantic scan configured with a `Runner` and prompt builder. The provided excerpts do not include the MCP tool registration or the `AgentRunner` implementation, so they do not establish a specific provider, invocation command, or prompt format. [internal/mcp/mcp_conflict_loop_test.go:25-38](), [internal/store/relations.go:15-23](), [internal/store/scan_semantic_test.go:13-60]()

**Sources:** [internal/mcp/mcp_conflict_loop_test.go:25-38](), [internal/store/relations.go:15-23](), [internal/store/scan_semantic_test.go:13-60]()

### Semantic Judging Data Flow

The sequence below bridges the agent’s natural-language memory operations to the store entities exercised by the integration test. `handleSave`, `handleJudge`, and `handleSearch` are the test’s handler references; the diagram does not imply an unshown production call graph. [internal/mcp/mcp_conflict_loop_test.go:34-38](), [internal/mcp/mcp_conflict_loop_test.go:40-110](), [internal/mcp/mcp_conflict_loop_test.go:112-174]()

**Diagram: MCP save, judgment, and search lifecycle**

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Save as "handleSave"
    participant Store as "store.Store"
    participant Relations as "memory_relations"
    participant Judge as "handleJudge"
    participant Search as "handleSearch"

    Agent->>Save: "mem_save(title, content)"
    Save->>Store: "save observation and discover candidates"
    Store->>Relations: "pending relation evidence"
    Save-->>Agent: "judgment_required and candidates"
    Agent->>Judge: "mem_judge(judgment_id, relation)"
    Judge->>Relations: "persist judged relation"
    Agent->>Search: "mem_search(query)"
    Search->>Relations: "read relation annotations"
    Search-->>Agent: "search results with relation annotation"
```

**Sources:** [internal/mcp/mcp_conflict_loop_test.go:34-38](), [internal/mcp/mcp_conflict_loop_test.go:40-110](), [internal/mcp/mcp_conflict_loop_test.go:112-174]()

### The `mem_judge` Workflow

The integration test verifies these behaviors:

1. The first save returns a `sync_id`; the test expects no judgment requirement when there are no prior candidates. [internal/mcp/mcp_conflict_loop_test.go:40-63]()
2. A subsequent save with overlapping title terms is expected to return candidates and `judgment_required: true`. The test checks that a candidate includes `id`, `sync_id`, `title`, `type`, `score`, and `judgment_id`. [internal/mcp/mcp_conflict_loop_test.go:65-105]()
3. The test passes the candidate’s `judgment_id` and the `supersedes` relation to `handleJudge`, then verifies that `GetRelation` returns a judged relation. [internal/mcp/mcp_conflict_loop_test.go:112-146]()
4. The test searches for `sessions` and checks for a `supersedes:` or `superseded_by:` annotation in the results. [internal/mcp/mcp_conflict_loop_test.go:147-174]()

**Sources:** [internal/mcp/mcp_conflict_loop_test.go:40-63](), [internal/mcp/mcp_conflict_loop_test.go:65-105](), [internal/mcp/mcp_conflict_loop_test.go:112-146](), [internal/mcp/mcp_conflict_loop_test.go:147-174]()

### Semantic Scan and `AgentRunner` Bridge

`ScanProject` exposes semantic mode through `ScanOptions`. Its required dependencies are represented by `Runner` and `BuildPrompt`; enabling semantic mode without either is rejected using `ErrSemanticRunnerRequired` or `ErrSemanticPromptBuilderRequired`. [internal/store/relations.go:15-23]()

The semantic test doubles show the runner contract used by the store tests: `Compare` accepts a context and prompt string and returns a `SemanticVerdict` or an error. The prompt builder test helper accepts two `ObservationSnippet` values. [internal/store/scan_semantic_test.go:13-60]()

**Diagram: semantic scan from observation data to relation verdict**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        User as "Project observations"
        Prompt as "BuildPrompt(ObservationSnippet, ObservationSnippet)"
        Verdict as "SemanticVerdict"
    end

    subgraph "Code Entity Space"
        Scan as "Store.ScanProject(ScanOptions)"
        Options as "ScanOptions.Runner"
        Compare as "SemanticRunner.Compare(context.Context, string)"
        Persist as "JudgeBySemantic"
        Rows as "memory_relations"
    end

    User --> Scan
    Scan --> Prompt
    Prompt --> Compare
    Options --> Compare
    Compare --> Verdict
    Verdict --> Persist
    Persist --> Rows
```

**Sources:** [internal/store/relations.go:15-23](), [internal/store/scan_semantic_test.go:13-60](), [internal/store/scan_semantic_test.go:100-152]()

---

## Conflict Scanning and Backfill

The `engram conflicts` CLI dispatcher includes `list`, `show`, `stats`, `scan`, `deferred`, and `prune` subcommands. The scan usage supports project selection, time and page controls, dry-run/apply modes, insertion limits, semantic mode, concurrency, per-call timeout, maximum semantic judgments, and `--yes`. [cmd/engram/conflicts.go:14-39](), [cmd/engram/conflicts.go:42-57]()

**Sources:** [cmd/engram/conflicts.go:14-39](), [cmd/engram/conflicts.go:42-57]()

### Page-Based Candidate Scanning

`scanCandidateBatch` computes candidates for a scan page. Its documented contract preserves candidate recall and filters while using a deterministic conflict-specific score: the number of distinct source-title terms matched, ordered by score descending and candidate ID ascending. It falls back to a legacy per-source path when the batch returns an error. [internal/store/relations_scan_batch.go:66-84]()

The scan-page tests verify a default page of `DefaultScanLimit`, cursor-based continuation, and that dry-run scanning does not write relation or sync rows. They also verify that insertion or semantic caps mark a result as capped and do not emit an unsafe continuation cursor. [internal/store/scan_page_test.go:14-45]()

**Diagram: page-level scan and candidate ranking**

```mermaid
flowchart TD
    Scan as "Store.ScanProject"
    Page as "scanSourceRow page"
    Batch as "scanCandidateBatch"
    Terms as "candidateTerms"
    FTS as "observations_fts MATCH"
    Metadata as "observations metadata"
    Candidates as "Candidate lists"
    DryRun as "ScanResult dry run"
    Apply as "apply or semantic review"

    Scan --> Page
    Page --> Batch
    Batch --> Terms
    Terms --> FTS
    FTS --> Metadata
    Metadata --> Candidates
    Candidates --> DryRun
    Candidates --> Apply
```

**Sources:** [internal/store/relations_scan_batch.go:17-55](), [internal/store/relations_scan_batch.go:66-84](), [internal/store/relations_scan_batch.go:102-182](), [internal/store/scan_page_test.go:14-45]()

### Relation Sync Backfill

The backfill tests document `repairEnrolledProjectSyncMutations` as repairing missing mutation rows for eligible relations in enrolled projects. They verify that a judged relation with marker fields can receive a corresponding `sync_mutations` row, that orphaned relations are skipped, and that running the repair twice does not duplicate the mutation. [internal/store/relation_backfill_test.go:3-9](), [internal/store/relation_backfill_test.go:54-69](), [internal/store/relation_backfill_test.go:93-116](), [internal/store/relation_backfill_test.go:118-160]()

The test comments identify `marked_by_actor` and `marked_by_kind` as fields populated by the `JudgeRelation` and `JudgeBySemantic` paths, and explain that orphaned relation endpoints make the row unsuitable for syncing. [internal/store/relation_backfill_test.go:54-69](), [internal/store/relation_backfill_test.go:118-137]()

**Sources:** [internal/store/relation_backfill_test.go:3-9](), [internal/store/relation_backfill_test.go:54-69](), [internal/store/relation_backfill_test.go:93-160]()

---

## Conflict Inspection and Filtering

`engram conflicts list` builds `ListRelationsOptions` with `ActionableOnly` and `ExcludeNotConflict` enabled. Its list options also support project, judgment status, creation time, limit, and offset filters. The CLI list path defaults to a limit of 50 and rejects limits above 500. [cmd/engram/conflicts.go:70-140](), [internal/store/relations.go:122-140]()

`engram conflicts show <relation_id>` parses an integer ID and searches the `ListRelations` result for that ID. The CLI source notes that this is a full list scan and identifies a future `GetRelationByID` store method as a possible optimization. [cmd/engram/conflicts.go:172-231]()

**Sources:** [cmd/engram/conflicts.go:70-140](), [internal/store/relations.go:122-140](), [cmd/engram/conflicts.go:172-231]()

### Conflict CLI reference

| Command | Purpose and available controls |
|---|---|
| `engram conflicts list` | List relations; accepts project/all-project selection, status, RFC3339 `--since`, and `--limit`. The list excludes known cross-project pending pairs and `not_conflict` results. |
| `engram conflicts show <relation_id>` | Display one relation’s identifiers, status, timestamps, and endpoint titles. |
| `engram conflicts stats` | Show relation statistics for a project or all projects. |
| `engram conflicts scan` | Scan a project or all projects; supports paging, dry-run/apply, semantic mode, concurrency, timeout, and caps. |
| `engram conflicts deferred` | Inspect or replay deferred relation-apply work. |
| `engram conflicts prune` | Prune with age and per-scope limits; supports dry-run/apply. |

The dispatcher and usage text define these subcommands and options. The list and show behavior is implemented in the corresponding CLI handlers. [cmd/engram/conflicts.go:14-57](), [cmd/engram/conflicts.go:70-231]()

**Sources:** [cmd/engram/conflicts.go:14-57](), [cmd/engram/conflicts.go:70-231]()

---

## Consolidation

`mem_consolidate` is a distinct, destructive memory operation, not a relation verdict. The MCP tool requires at least two observation IDs, a new title and content, and an explicit `expected_project`; optional arguments include type and topic key. Preview is the default. Confirmation requires repeating the exact arguments with `confirm=true` and the preview’s opaque fingerprint. [internal/mcp/consolidate.go:18-35]()

The handler parses arguments and calls `Store.ConsolidateObservations`. A successful result is returned as a preview unless it includes a survivor, in which case the response reports `consolidated` and the soft-deleted source IDs. Fingerprint mismatch returns a replacement plan when available; project mismatch and missing expected project are classified separately. [internal/mcp/consolidate.go:37-90]()

The tool description warns that consolidation guarantees local atomicity, not remote visibility. On an uncertain response-encoding failure after a write, the handler explicitly warns not to retry the uncertain write. [internal/mcp/consolidate.go:22-25](), [internal/mcp/consolidate.go:80-90]()

**Diagram: consolidation preview and confirmation**

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Tool as "mem_consolidate"
    participant Handler as "handleConsolidate"
    participant Store as "Store.ConsolidateObservations"

    Agent->>Tool: "ids_to_delete and replacement fields"
    Tool->>Handler: "parseConsolidateArguments"
    Handler->>Store: "ConsolidateObservations"
    Store-->>Handler: "preview plan and fingerprint"
    Handler-->>Agent: "status preview"
    Agent->>Tool: "same arguments, confirm, fingerprint"
    Tool->>Handler: "handleConsolidate"
    Handler->>Store: "ConsolidateObservations"
    Store-->>Handler: "survivor and plan"
    Handler-->>Agent: "status consolidated and soft_deleted_ids"
```

**Sources:** [internal/mcp/consolidate.go:18-35](), [internal/mcp/consolidate.go:37-90]()

---

## Technical Constraints and Validation

- **Candidate query size:** `FindCandidates` uses the effective query source (the saved title unless overridden) and exposes `ErrFTSQueryTooLarge` in tests for oversized input. The batch scan validates every source title before issuing FTS work. [internal/store/relations.go:94-104](), [internal/store/relations_test.go:124-179](), [internal/store/relations_scan_batch.go:89-99]()
- **FTS phrase escaping:** `candidateTerms` quotes title terms and doubles embedded quote characters for FTS5. [internal/store/relations_scan_batch.go:26-55]()
- **Confidence validation:** confidence must be finite and between `0.0` and `1.0`, inclusive. [internal/store/relations.go:66-69]()
- **Semantic scan dependencies:** semantic mode requires a non-nil runner and prompt builder. [internal/store/relations.go:15-23]()
- **Consolidation safety:** confirmation is fingerprint-bound to a preview; a fingerprint mismatch can return a new plan, and the tool warns against automatically confirming a replacement plan or retrying an uncertain write. [internal/mcp/consolidate.go:22-25](), [internal/mcp/consolidate.go:45-90]()

**Sources:** [internal/store/relations.go:15-23](), [internal/store/relations.go:66-69](), [internal/store/relations.go:94-104](), [internal/store/relations_scan_batch.go:26-55](), [internal/store/relations_scan_batch.go:89-99](), [internal/store/relations_test.go:124-179](), [internal/mcp/consolidate.go:22-25](), [internal/mcp/consolidate.go:45-90]()

---

# Page: Daemon and Server Lifecycle

# Daemon and Server Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/daemon_listener.go](cmd/engram/daemon_listener.go)
- [cmd/engram/daemon_listener_test.go](cmd/engram/daemon_listener_test.go)
- [cmd/engram/daemon_verbs.go](cmd/engram/daemon_verbs.go)
- [cmd/engram/daemon_verbs_test.go](cmd/engram/daemon_verbs_test.go)
- [cmd/engram/hook_claude.go](cmd/engram/hook_claude.go)
- [cmd/engram/hook_claude_test.go](cmd/engram/hook_claude_test.go)
- [cmd/engram/hook_external_test.go](cmd/engram/hook_external_test.go)
- [cmd/engram/hook_local_identity_test.go](cmd/engram/hook_local_identity_test.go)
- [cmd/engram/hook_local_server.go](cmd/engram/hook_local_server.go)
- [cmd/engram/hook_local_server_other.go](cmd/engram/hook_local_server_other.go)
- [cmd/engram/hook_local_server_test.go](cmd/engram/hook_local_server_test.go)
- [cmd/engram/hook_local_server_windows.go](cmd/engram/hook_local_server_windows.go)
- [cmd/engram/hook_local_server_windows_test.go](cmd/engram/hook_local_server_windows_test.go)
- [cmd/engram/hook_resume_scope_test.go](cmd/engram/hook_resume_scope_test.go)
- [cmd/engram/hook_socket_test.go](cmd/engram/hook_socket_test.go)
- [cmd/engram/hook_timeout_test.go](cmd/engram/hook_timeout_test.go)
- [cmd/engram/run.go](cmd/engram/run.go)
- [cmd/engram/run_test.go](cmd/engram/run_test.go)
- [cmd/engram/serve_background.go](cmd/engram/serve_background.go)
- [cmd/engram/serve_background_test.go](cmd/engram/serve_background_test.go)
- [docs/codebase/integrations.md](docs/codebase/integrations.md)
- [internal/daemon/listener_owner_other.go](internal/daemon/listener_owner_other.go)
- [internal/daemon/listener_owner_windows.go](internal/daemon/listener_owner_windows.go)
- [internal/daemon/listener_owner_windows_test.go](internal/daemon/listener_owner_windows_test.go)
- [internal/daemon/probe.go](internal/daemon/probe.go)
- [internal/daemon/probe_test.go](internal/daemon/probe_test.go)
- [internal/version/check.go](internal/version/check.go)
- [internal/version/check_test.go](internal/version/check_test.go)

</details>



This wiki page documents Engram's background daemon and server lifecycle management. It covers the mechanics of `engram run -d`, process supervision via pidfiles, per-data-directory start locking, daemon health probing and token-based identity negotiation, listener ownership, background serving, local hook integration, and session-owned execution modes.

---

## 1. Background Daemon Spawning (`engram run -d`)

Engram supports running the HTTP server as a detached background daemon using the Docker-style invocation `engram run -d` [cmd/engram/run.go:38-42](). Argument parsing is handled by `parseRunArgs`, which resolves port precedence (explicit flag `-p` beats `ENGRAM_PORT` environment variable, defaulting to port `7437`) [cmd/engram/run.go:44-89]().

When `-d` or `--detach` is specified, `cmdRun` delegates to `runDetached` [cmd/engram/run.go:93-103]() which performs the following sequence:
1. Ensures the target data directory exists [cmd/engram/run.go:168-170]().
2. Acquires an exclusive per-data-directory start lock via `daemon.AcquireStartLock` to prevent concurrent daemon initialization races [cmd/engram/run.go:98]().
3. Performs admission checks via `assertDaemonStartable` to verify that no healthy daemon is already running [cmd/engram/run.go:114-162]().
4. Spawns a detached background child process passing a cryptographic start token and a temporary readiness handshake file (`.serve-ready.json`) [cmd/engram/run.go:22-30]().
5. Polls for the readiness file until the background child successfully binds its listener and reports health [cmd/engram/run.go:25-30]().

```mermaid
graph TD
    A["cmdRun"] --> B["parseRunArgs"]
    B --> C["runDetached"]
    C --> D["daemon.AcquireStartLock"]
    D --> E["assertDaemonStartable"]
    E --> F["SpawnDetachedChild"]
    F --> G["WriteReadyHandshake .serve-ready.json"]
    G --> H["ReadPidfile"]
```
*Sources: [cmd/engram/run.go:38-173]()*

---

## 2. Daemon Probe and Version Negotiation

To prevent accidental signaling or management of unrelated processes (such as PID reuse after an OS reboot), Engram implements token-bearing daemon identity verification.

The health probe mechanism (`daemon.Probe`) issues a bounded HTTP `GET` request to the local daemon's `/health` endpoint [internal/daemon/probe.go:47-83](). The resulting `ProbeResult` captures the daemon status, port, version metadata, and most importantly, the `daemon_token` [internal/daemon/probe.go:32-41]().

Before performing destructive lifecycle operations (like `engram stop` or `engram restart`), `daemonIdentityConfirmed` validates that the live process matches the recorded start token:
```go
func daemonIdentityConfirmed(record daemon.PidRecord, res daemon.ProbeResult) bool {
    if res.Status != daemon.StatusRunning {
        return false
    }
    return record.Token != "" && res.Token == record.Token
}
```
[cmd/engram/daemon_verbs.go:60-65]()

If a process is alive but lacks a matching start token (or is an unmanaged legacy record), it is classified as `errDaemonUnconfirmed` and is never signaled or automatically terminated [cmd/engram/daemon_verbs.go:49-59]().

```mermaid
stateDiagram-v2
    [*] --> ReadPidfile
    ReadPidfile --> CheckProcessAlive : "daemon.ReadPidfile"
    CheckProcessAlive --> StaleClear : "ProcessAlive == false"
    CheckProcessAlive --> ProbeDaemon : "ProcessAlive == true"
    ProbeDaemon --> IdentityMatch : "daemonIdentityConfirmed"
    IdentityMatch --> RunningState : "StatusRunning (Token Match)"
    IdentityMatch --> UnreachableState : "StatusUnreachable / Token Mismatch"
    StaleClear --> RemovePidfile : "daemon.RemovePidfile"
```
*Sources: [cmd/engram/daemon_verbs.go:60-73](), [internal/daemon/probe.go:47-83]()*

---

## 3. Listener Ownership and Conflict Resolution

Engram ensures that listener ports and Unix sockets are safely managed. When starting a daemon or foreground server, `assertDaemonStartable` inspects the existing pidfile record [cmd/engram/run.go:114-162]().

- **No Pidfile / Stale Pidfile**: If no pidfile exists, or if `daemon.ProcessAlive(record.Pid)` returns `false`, the old record is safely purged and port availability is checked via `listenerConflict` [cmd/engram/run.go:116-128]().
- **Unreachable State**: If the recorded port is bound but `/health` fails to answer with a valid daemon token (`StatusUnreachable`), the daemon start is blocked with an explicit error to avoid unmanaging a potentially busy or hung database process [cmd/engram/run.go:141-150]().
- **Platform-Specific Listeners**: Socket and port ownership semantics vary between POSIX and Windows. Platform-specific files handle listener owner validation (`internal/daemon/listener_owner_other.go` and `internal/daemon/listener_owner_windows.go`) to check active TCP socket bindings.

*Sources: [cmd/engram/run.go:114-162](), [internal/daemon/daemon_verbs.go:86-137]()*

---

## 4. Background Serve and Local Hook Server

When the background daemon initializes its HTTP server, it configures routes for both general API access and local agent hooks. 

The background serve runner (`serveWith`) initializes the SQLite store engine and attaches the HTTP router. If configured via environment variables such as `ENGRAM_SOCKET` or `ENGRAM_PORT`, the server binds accordingly. Local hook processes use these endpoints to verify host session registration, resolve project metadata, and capture user prompts before tool execution [cmd/engram/hook_claude.go:179-192]().

*Sources: [cmd/engram/run.go:93-103](), [cmd/engram/hook_claude.go:179-193]()*

---

## 5. Session-Owned Mode and Lifecycle Integration

Engram supports session-owned execution modes where the server or daemon lifecycle is closely tied to agent session boundaries. 

Control verbs such as `engram ps`, `engram stop`, `engram logs`, and `engram restart` manage exclusively the pidfile-tracked background daemon [cmd/engram/daemon_verbs.go:17-21](). Specifically, `cmdStop` relies on graceful-then-forced signal escalation bounded by timeouts (`stopTermGrace` and `stopKillGrace`):
```go
const (
	stopTermGrace    = 10 * time.Second
	stopKillGrace    = 5 * time.Second
	stopPollInterval = 100 * time.Millisecond
)
```
[cmd/engram/daemon_verbs.go:22-32]()

If a background daemon is commanded to stop, `stopDaemon` reads the pidfile, confirms identity via `/health`, sends `SIGTERM`, polls for exit, and escalates to `SIGKILL` if the process fails to terminate within the grace period.

```mermaid
graph TD
    A["cmdStop"] --> B["stopDaemon"]
    B --> C["ReadPidfile"]
    C --> D["daemonIdentityConfirmed"]
    D --> E["Send SIGTERM"]
    E --> F{"Process Exited?"}
    F -- Yes --> G["RemovePidfile"]
    F -- No -- > H["Send SIGKILL after stopTermGrace"]
    H --> G
```
*Sources: [cmd/engram/daemon_verbs.go:17-48, 138-161]()*

---

# Page: Engram Cloud

# Engram Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cloud/chunkcodec/chunkcodec.go](internal/cloud/chunkcodec/chunkcodec.go)
- [internal/cloud/chunkcodec/chunkcodec_test.go](internal/cloud/chunkcodec/chunkcodec_test.go)
- [internal/cloud/cloudserver/dashboard_session_test.go](internal/cloud/cloudserver/dashboard_session_test.go)
- [internal/cloud/cloudserver/mutations.go](internal/cloud/cloudserver/mutations.go)
- [internal/cloud/cloudserver/mutations_test.go](internal/cloud/cloudserver/mutations_test.go)
- [internal/cloud/cloudserver/principal_auth_test.go](internal/cloud/cloudserver/principal_auth_test.go)
- [internal/cloud/cloudstore/cloudstore.go](internal/cloud/cloudstore/cloudstore.go)
- [internal/cloud/cloudstore/cloudstore_test.go](internal/cloud/cloudstore/cloudstore_test.go)
- [internal/cloud/cloudstore/dashboard_principal_test.go](internal/cloud/cloudstore/dashboard_principal_test.go)
- [internal/cloud/cloudstore/dashboard_project_refresh.go](internal/cloud/cloudstore/dashboard_project_refresh.go)
- [internal/cloud/cloudstore/dashboard_project_refresh_test.go](internal/cloud/cloudstore/dashboard_project_refresh_test.go)
- [internal/cloud/cloudstore/dashboard_queries.go](internal/cloud/cloudstore/dashboard_queries.go)
- [internal/cloud/cloudstore/dashboard_queries_test.go](internal/cloud/cloudstore/dashboard_queries_test.go)
- [internal/cloud/cloudstore/prompt_delete_propagation_test.go](internal/cloud/cloudstore/prompt_delete_propagation_test.go)

</details>



## Purpose and scope

Engram Cloud is the self-hosted runtime for storing and viewing synchronized Engram memory. Its PostgreSQL-backed `CloudStore` stores project chunks and serves dashboard data; the `cloudserver` mutation handlers provide part of the HTTP synchronization interface. This parent page connects those pieces to the dashboard, security, deployment, and upgrade topics; the child pages cover their implementation details. [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudserver/mutations.go:79-85]()

Sources: [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudserver/mutations.go:79-85]()

## Overview

The cloud runtime brings together PostgreSQL persistence, HTTP synchronization, and a dashboard read model. The codebase has distinct storage paths for uploaded chunks and mutations, while dashboard query types expose project, contributor, session, observation, and prompt data. [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/dashboard_queries.go:35-114](), [internal/cloud/cloudserver/mutations.go:39-51]()

### Cloud Data Flow

The diagram connects the cloud-facing sync handler and dashboard data to the storage entities defined in the code. [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudstore/dashboard_queries.go:35-114]()

```mermaid
flowchart LR
    Client["Engram client"] -->|"sync request"| MutationHandler["handleMutationPush"]
    MutationHandler -->|"MutationStore"| CloudStore["CloudStore"]
    CloudStore -->|"PostgreSQL connection"| PostgreSQL["pgx database"]
    CloudStore -->|"dashboard queries"| ReadModel["dashboardReadModel"]
    ReadModel --> DashboardRows["DashboardProjectRow and entity rows"]
```

Sources: [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85](), [internal/cloud/cloudstore/cloudstore.go:22-30](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudstore/dashboard_queries.go:35-114]()

## Core Components

### CloudStore (PostgreSQL)

`CloudStore` owns the PostgreSQL connection and dashboard read-model state. `New` requires a DSN, opens the `pgx` driver, checks the connection, and runs migrations. Its manifest reader returns project chunk metadata; dashboard query types represent the data used for browsing. [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudstore/dashboard_queries.go:35-114]()

Chunk history and mutation history serve different synchronization needs: the chunk manifest enumerates project chunks, while the mutation handler exposes a `MutationStore` interface for batched insert and incremental listing. Chunk pushes can also materialize sessions, observations, and prompts as mutations, as demonstrated by the handler tests. [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations_test.go:55-81]()

Sources: [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:41-61](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations_test.go:55-81]()

### CloudServer (HTTP API)

The shown `cloudserver` mutation handlers process `POST /sync/mutations/push`. They validate and canonicalize project names, authorize each distinct project in a batch, and check whether sync is enabled before accepting the batch. The server-side mutation interface also includes incremental listing. [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85](), [internal/cloud/cloudserver/mutations.go:100-161]()

This page does not enumerate the complete cloud HTTP API. For details about routes, storage modes, and deployment, see [Cloud Architecture and Deployment](#6.1).

Sources: [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85](), [internal/cloud/cloudserver/mutations.go:100-161]()

## Deployment

The self-hosted cloud runtime is organized around `CloudStore` connecting to PostgreSQL. Deployment packaging and operational configuration are covered in the architecture and deployment child page. [internal/cloud/cloudstore/cloudstore.go:41-61]()

For details, see [Cloud Architecture and Deployment](#6.1).

Sources: [internal/cloud/cloudstore/cloudstore.go:41-61]()

## Authentication and Security

The mutation push handler applies project authorization to every distinct project in a batch before accepting entries. Its request path also enforces a body-size limit and a maximum batch size; project authorization and sync-pause checks are part of the handler flow. [internal/cloud/cloudserver/mutations.go:81-103](), [internal/cloud/cloudserver/mutations.go:113-161]()

For details on authentication mechanisms, tokens, project grants, and related controls, see [Cloud Authentication and Security](#6.3).

Sources: [internal/cloud/cloudserver/mutations.go:81-103](), [internal/cloud/cloudserver/mutations.go:113-161]()

## Cloud Dashboard

The dashboard read model represents projects, contributors, sessions, observations, and prompts. `CloudStore` tracks dashboard read-model state and allowed project scopes; its project-scope setter invalidates the read model when the allowed projects change. [internal/cloud/cloudstore/dashboard_queries.go:35-114](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:71-91]()

For dashboard pages, browsing behavior, and the read-model details, see [Cloud Dashboard](#6.2).

Sources: [internal/cloud/cloudstore/dashboard_queries.go:35-114](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:71-91]()

## Cloud synchronization paths

Cloud storage supports both chunk-oriented and mutation-oriented synchronization. Chunk identifiers are derived from payloads by `chunkcodec.ChunkID`; project canonicalization normalizes project fields in chunk payloads. The mutation push handler accepts batches, canonicalizes project names, and sends entries through the `MutationStore` interface. [internal/cloud/chunkcodec/chunkcodec.go:13-18](), [internal/cloud/chunkcodec/chunkcodec.go:41-83](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:100-161]()

### Chunk and mutation paths in code

The diagram maps the two synchronization concepts to code entities, without prescribing client-side workflow. [internal/cloud/chunkcodec/chunkcodec.go:13-18](), [internal/cloud/chunkcodec/chunkcodec.go:41-83](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51]()

```mermaid
flowchart TB
    ChunkPayload["chunk payload"] -->|"hash"| ChunkID["chunkcodec.ChunkID"]
    ChunkPayload -->|"project normalization"| Canonicalize["CanonicalizeForProject"]
    Canonicalize --> ChunkStore["CloudStore chunk storage"]
    ChunkStore --> Manifest["ReadManifest"]

    MutationBatch["mutation batch"] --> MutationPush["handleMutationPush"]
    MutationPush -->|"MutationStore"| MutationStore["InsertMutationBatch and ListMutationsSince"]
    MutationStore --> CloudStore
```

Sources: [internal/cloud/chunkcodec/chunkcodec.go:13-18](), [internal/cloud/chunkcodec/chunkcodec.go:41-83](), [internal/cloud/cloudstore/cloudstore.go:148-178](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:79-85]()

## Upgrade Path

The chunk codec’s `CanonicalizeForProject` normalizes project attribution across chunk entities and validates payload structure before encoding the normalized document. It also handles mutation lists embedded in chunks. The broader staged upgrade workflow is covered in the child page. [internal/cloud/chunkcodec/chunkcodec.go:18-38](), [internal/cloud/chunkcodec/chunkcodec.go:41-113]()

For details, see [Cloud Upgrade Path](#6.4).

Sources: [internal/cloud/chunkcodec/chunkcodec.go:18-38](), [internal/cloud/chunkcodec/chunkcodec.go:41-113]()

---

# Page: Cloud Architecture and Deployment

# Cloud Architecture and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cloud-image.yml](.github/workflows/cloud-image.yml)
- [docs/engram-cloud/README.md](docs/engram-cloud/README.md)
- [docs/engram-cloud/docker-compose.ghcr.yml](docs/engram-cloud/docker-compose.ghcr.yml)
- [docs/engram-cloud/production-checklist.md](docs/engram-cloud/production-checklist.md)
- [docs/engram-cloud/quickstart.md](docs/engram-cloud/quickstart.md)
- [docs/engram-cloud/troubleshooting.md](docs/engram-cloud/troubleshooting.md)
- [internal/cloud/auth/auth.go](internal/cloud/auth/auth.go)
- [internal/cloud/auth/auth_test.go](internal/cloud/auth/auth_test.go)
- [internal/cloud/chunkcodec/chunkcodec.go](internal/cloud/chunkcodec/chunkcodec.go)
- [internal/cloud/chunkcodec/chunkcodec_test.go](internal/cloud/chunkcodec/chunkcodec_test.go)
- [internal/cloud/chunkcodec/envelope.go](internal/cloud/chunkcodec/envelope.go)
- [internal/cloud/chunkcodec/envelope_test.go](internal/cloud/chunkcodec/envelope_test.go)
- [internal/cloud/cloudserver/cloudserver.go](internal/cloud/cloudserver/cloudserver.go)
- [internal/cloud/cloudserver/cloudserver_test.go](internal/cloud/cloudserver/cloudserver_test.go)
- [internal/cloud/cloudserver/dashboard_session_test.go](internal/cloud/cloudserver/dashboard_session_test.go)
- [internal/cloud/cloudserver/mutations.go](internal/cloud/cloudserver/mutations.go)
- [internal/cloud/cloudserver/mutations_test.go](internal/cloud/cloudserver/mutations_test.go)
- [internal/cloud/cloudserver/principal_auth_test.go](internal/cloud/cloudserver/principal_auth_test.go)
- [internal/cloud/cloudserver/push_gzip_content_type_test.go](internal/cloud/cloudserver/push_gzip_content_type_test.go)
- [internal/cloud/cloudstore/cloudstore.go](internal/cloud/cloudstore/cloudstore.go)
- [internal/cloud/cloudstore/cloudstore_test.go](internal/cloud/cloudstore/cloudstore_test.go)
- [internal/cloud/cloudstore/dashboard_principal_test.go](internal/cloud/cloudstore/dashboard_principal_test.go)
- [internal/cloud/cloudstore/dashboard_project_refresh.go](internal/cloud/cloudstore/dashboard_project_refresh.go)
- [internal/cloud/cloudstore/dashboard_project_refresh_test.go](internal/cloud/cloudstore/dashboard_project_refresh_test.go)
- [internal/cloud/cloudstore/dashboard_queries.go](internal/cloud/cloudstore/dashboard_queries.go)
- [internal/cloud/cloudstore/dashboard_queries_test.go](internal/cloud/cloudstore/dashboard_queries_test.go)
- [internal/cloud/cloudstore/prompt_delete_propagation_test.go](internal/cloud/cloudstore/prompt_delete_propagation_test.go)
- [internal/cloud/dashboard/dashboard.go](internal/cloud/dashboard/dashboard.go)
- [internal/cloud/dashboard/dashboard_test.go](internal/cloud/dashboard/dashboard_test.go)
- [tools/repair-missing-session-directory.sh](tools/repair-missing-session-directory.sh)

</details>



## Purpose and Scope

Engram Cloud is an optional, self-hosted replication service and browser-facing view over project-scoped memory. The local SQLite database remains authoritative; Cloud is a replication target, not a replacement for local storage. This page covers the Cloud runtime’s PostgreSQL-backed store, HTTP synchronization interfaces, chunk and mutation data models, deployment configuration, and operational troubleshooting. [docs/engram-cloud/README.md:3-7]()

Sources: [docs/engram-cloud/README.md:3-7]()

## System Architecture

The Cloud runtime centers on `cloudserver.CloudServer`, which depends on a storage interface for chunk operations and can also use a mutation-store interface. The server mounts HTTP endpoints and dashboard routes; `cloudstore.CloudStore` implements PostgreSQL persistence. The dashboard is mounted through `dashboard.Mount`. [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/cloudserver/cloudserver.go:72-94](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/dashboard/dashboard.go:148-160]()

### Code Entity Mapping: Cloud Runtime

This diagram maps system responsibilities to identifiers used in the codebase.

**Cloud runtime: system names to code entities**

```mermaid
graph TD
    subgraph "System responsibilities"
        SYNC["Chunk sync HTTP API"]
        MUTATION["Mutation sync HTTP API"]
        DASHBOARD["Browser dashboard"]
        PERSIST["PostgreSQL persistence"]
    end

    subgraph "Code entities"
        SERVER["CloudServer"]
        CHUNKSTORE["ChunkStore"]
        MUTATIONSTORE["MutationStore"]
        CLOUDSTORE["CloudStore"]
        MOUNT["dashboard.Mount"]
        DB["PostgreSQL via pgx"]
    end

    SYNC --> SERVER
    MUTATION --> SERVER
    SERVER --> CHUNKSTORE
    SERVER --> MUTATIONSTORE
    CHUNKSTORE --> CLOUDSTORE
    MUTATIONSTORE --> CLOUDSTORE
    DASHBOARD --> MOUNT
    MOUNT --> CLOUDSTORE
    CLOUDSTORE --> DB
```

Sources: [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/cloudserver/cloudserver.go:72-94](), [internal/cloud/cloudstore/cloudstore.go:14-19](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/dashboard/dashboard.go:148-160]()

### Data Flow: Local to Cloud Sync

At a high level, a local client enrolls a project and explicitly initiates Cloud sync. The Cloud runtime exposes chunk push/pull endpoints and separate mutation synchronization endpoints. [docs/engram-cloud/README.md:15-29](), [docs/engram-cloud/README.md:69-88]()

For chunk transport, the server’s storage contract includes `ReadManifest`, `WriteChunk`, `ReadChunk`, and `KnownSessionIDs`. `CloudStore.ReadManifest` queries `cloud_chunks` for a project and returns a version-2 sync manifest. [internal/cloud/cloudserver/cloudserver.go:28-33](), [internal/cloud/cloudstore/cloudstore.go:148-178]()

```mermaid
sequenceDiagram
    participant CLI as "Engram CLI"
    participant HTTP as "CloudServer HTTP API"
    participant STORE as "CloudStore"
    participant PG as "PostgreSQL"

    CLI->>HTTP: "POST /sync/push"
    HTTP->>STORE: "WriteChunk(project, chunkID, ...)"
    STORE->>PG: "Persist project chunk"
    PG-->>STORE: "Write result"
    STORE-->>HTTP: "Result"
    HTTP-->>CLI: "Push response"
    CLI->>HTTP: "GET /sync/pull"
    HTTP->>STORE: "ReadManifest(project)"
    STORE->>PG: "Query cloud_chunks"
    PG-->>STORE: "Chunk manifest rows"
    STORE-->>HTTP: "Manifest"
    HTTP-->>CLI: "Manifest response"
```

Sources: [docs/engram-cloud/README.md:75-88](), [internal/cloud/cloudserver/cloudserver.go:28-33](), [internal/cloud/cloudstore/cloudstore.go:148-178]()

## Storage Models: Chunks vs. Mutations

Cloud sync supports both chunk-oriented storage and mutation-oriented synchronization. The chunk interface exposes manifest reads and chunk reads/writes; `CloudStore.ReadManifest` reads project entries from `cloud_chunks`. Mutation handlers use a separate interface backed by `InsertMutationBatch`, `ListMutationsSince`, and `IsProjectSyncEnabled`. [internal/cloud/cloudserver/cloudserver.go:28-33](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudstore/cloudstore.go:148-178]()

| Model | Code-level boundary | Role |
|---|---|---|
| Chunk storage | `ChunkStore`; `cloud_chunks` in `CloudStore.ReadManifest` | Transfers and inventories project chunks. [internal/cloud/cloudserver/cloudserver.go:28-33](), [internal/cloud/cloudstore/cloudstore.go:156-177]() |
| Mutation storage | `MutationStore`; `InsertMutationBatch` and `ListMutationsSince` | Accepts and returns journal entries for incremental synchronization. [internal/cloud/cloudserver/mutations.go:39-51]() |

### Chunk transport

The Cloud documentation identifies `GET /sync/pull` and `POST /sync/push` as the chunk transport endpoints. Current clients may send the versioned gzip envelope; the server decompresses it before validation and storage. Chunk pulls use that envelope only when the client advertises it and the decoded chunk is at most 8 MiB; otherwise the server uses legacy JSON. Compression is not encryption, so deployments should use HTTPS. [docs/engram-cloud/README.md:75-92]()

### Mutation transport

`handleMutationPush` handles `POST /sync/mutations/push`. It limits request bodies, rejects batches larger than 100 entries and empty batches, canonicalizes project names, authorizes every distinct project in the batch, and checks project sync state before accepting mutations. [internal/cloud/cloudserver/mutations.go:59-60](), [internal/cloud/cloudserver/mutations.go:81-125](), [internal/cloud/cloudserver/mutations.go:136-161]()

The mutation-store interface is explicitly satisfied by `*cloudstore.CloudStore`; it supplies batch insertion, sequence-based listing, and per-project sync-enable checks. [internal/cloud/cloudserver/mutations.go:39-51]()

### Chunk and mutation relationship

Chunk and mutation sync are distinct interfaces. The mutation tests show a test fake that converts sessions, observations, and prompts from a pushed chunk into mutation entries, then verifies those entries can be pulled. That test demonstrates the expected relationship in the fake; it should not be treated as proof that the production chunk write path performs the same materialization. [internal/cloud/cloudserver/mutations_test.go:55-80](), [internal/cloud/cloudserver/mutations_test.go:83-133]()

**Chunk and mutation code paths**

```mermaid
graph LR
    subgraph "Chunk path"
        PUSH["POST /sync/push"]
        CHUNK["ChunkStore.WriteChunk"]
        CHUNKS["cloud_chunks"]
        MANIFEST["CloudStore.ReadManifest"]
        PULL["GET /sync/pull"]
    end

    subgraph "Mutation path"
        MPUSH["POST /sync/mutations/push"]
        BATCH["MutationStore.InsertMutationBatch"]
        JOURNAL["cloud_mutations mutation store"]
        LIST["MutationStore.ListMutationsSince"]
        MPULL["GET /sync/mutations/pull"]
    end

    PUSH --> CHUNK
    CHUNK --> CHUNKS
    CHUNKS --> MANIFEST
    MANIFEST --> PULL
    MPUSH --> BATCH
    BATCH --> JOURNAL
    JOURNAL --> LIST
    LIST --> MPULL
```

Sources: [docs/engram-cloud/README.md:75-88](), [internal/cloud/cloudserver/cloudserver.go:28-33](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:81-85](), [internal/cloud/cloudserver/mutations_test.go:117-133]()

## CloudStore (PostgreSQL)

`cloudstore.CloudStore` owns a `*sql.DB` connection and dashboard-related read-model state. `New` requires a non-empty DSN, opens the `pgx` SQL driver, pings PostgreSQL with a five-second timeout, and runs migrations before returning the store. `Close` closes the database handle. [internal/cloud/cloudstore/cloudstore.go:14-19](), [internal/cloud/cloudstore/cloudstore.go:22-35](), [internal/cloud/cloudstore/cloudstore.go:41-69]()

### Key Functions

- `New(cfg cloud.Config)` validates the DSN, opens and pings PostgreSQL, then invokes `migrate`. [internal/cloud/cloudstore/cloudstore.go:41-62]()
- `ReadManifest(ctx, project)` rejects an uninitialized store or empty project, queries `cloud_chunks`, and returns a version-2 manifest. [internal/cloud/cloudstore/cloudstore.go:148-178]()
- `toManifestEntries(rows)` sorts rows by server creation time and chunk ID, then maps them to sync manifest entries. [internal/cloud/cloudstore/cloudstore.go:180-205]()
- `CreateUser(username, email, ...)` inserts into `cloud_users`, updating the email on username conflict, and returns the stored user fields. [internal/cloud/cloudstore/cloudstore.go:93-114]()
- `GetUserByUsername(username)` queries `cloud_users`, returning `nil` when no row exists. [internal/cloud/cloudstore/cloudstore.go:116-130]()
- `GetUserByEmail(email)` queries `cloud_users`, returning `nil` when no row exists. [internal/cloud/cloudstore/cloudstore.go:132-146]()
- `SetDashboardAllowedProjects(projects)` configures the dashboard’s project scope; `"*"` enables all projects, and changes invalidate the dashboard read model. [internal/cloud/cloudstore/cloudstore.go:71-91]()

Sources: [internal/cloud/cloudstore/cloudstore.go:14-19](), [internal/cloud/cloudstore/cloudstore.go:41-69](), [internal/cloud/cloudstore/cloudstore.go:71-91](), [internal/cloud/cloudstore/cloudstore.go:93-178](), [internal/cloud/cloudstore/cloudstore.go:180-205]()

## Deployment and Infrastructure

Engram Cloud is published to GitHub Container Registry as a Linux multi-architecture image for `linux/amd64` and `linux/arm64`. The documented production example uses the versioned image `ghcr.io/gentleman-programming/engram:v2.0.0`; production deployments should select an exact version or immutable digest rather than `:latest` or an untagged image. [docs/engram-cloud/README.md:35-50](), [docs/engram-cloud/quickstart.md:72-84]()

### Container Image

- **Production image example:** `ghcr.io/gentleman-programming/engram:v2.0.0`. [docs/engram-cloud/quickstart.md:72-78]()
- **Immutable reference example:** `ghcr.io/gentleman-programming/engram@sha256:3f08b768aeb30d407d54a56827f8090ab506a8c11f0b346d31b9b52b75e4718a`. This digest identifies the published multi-architecture OCI manifest list. [docs/engram-cloud/quickstart.md:80-84]()
- **Deployment guidance:** use the published image for production rather than building from source. [docs/engram-cloud/quickstart.md:114-119]()

Sources: [docs/engram-cloud/README.md:35-50](), [docs/engram-cloud/quickstart.md:72-84](), [docs/engram-cloud/quickstart.md:114-119]()

### Docker Compose Setup

The local smoke profile starts the cloud runtime and PostgreSQL with `docker compose -f docker-compose.cloud.yml up -d`. Its documented defaults enable unauthenticated mode for smoke testing, allow only `smoke-project`, and publish the Cloud endpoint at `http://127.0.0.1:18080`. Do not use those smoke defaults as a production security configuration. [docs/engram-cloud/quickstart.md:11-22]()

The GHCR deployment guide points to `docker-compose.ghcr.yml` for a registry-based deployment. For a VPS layout, it recommends keeping the Compose file and `.env` together, with secrets provided through the environment rather than hardcoded in YAML. [docs/engram-cloud/README.md:96-103](), [docs/engram-cloud/quickstart.md:118-119](), [docs/engram-cloud/quickstart.md:141-169]()

**Compose deployment: runtime and database**

```mermaid
graph LR
    CLIENT["Engram CLI or browser"]
    CLOUD["cloud service"]
    POSTGRES["PostgreSQL service"]
    VOLUME["PostgreSQL persistent volume"]
    ENV["Compose environment"]

    CLIENT -->|"HTTP on published port"| CLOUD
    CLOUD -->|"ENGRAM_DATABASE_URL"| POSTGRES
    POSTGRES -->|"database persistence"| VOLUME
    ENV --> CLOUD
    ENV --> POSTGRES
```

Sources: [docs/engram-cloud/quickstart.md:11-22](), [docs/engram-cloud/quickstart.md:121-169](), [docs/engram-cloud/README.md:96-103]()

### Required Environment Variables

The documented authenticated runtime requires the following configuration. The Compose example also sets `ENGRAM_PORT=18080` and `ENGRAM_CLOUD_HOST=0.0.0.0`. [docs/engram-cloud/quickstart.md:121-132]()

| Variable | Purpose |
|---|---|
| `ENGRAM_DATABASE_URL` | PostgreSQL connection URL. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_CLOUD_TOKEN` | Runtime bearer token configuration. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_CLOUD_ADMIN` | Cloud admin configuration. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_JWT_SECRET` | Dashboard/session signing secret configuration. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_CLOUD_ALLOWED_PROJECTS` | Project allowlist configuration. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_CLOUD_HOST` | Bind address; the documented deployment sets this to `0.0.0.0`. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_PORT` | Cloud listener port; the documented deployment sets this to `18080`. [docs/engram-cloud/quickstart.md:121-128]() |
| `ENGRAM_CLOUD_MAX_PUSH_BYTES` | Optional push-body limit; documented default is `8388608` bytes. [docs/engram-cloud/quickstart.md:130-132]() |
| `ENGRAM_CLOUD_TOKEN_PEPPER` | Optional deployment variable required for managed-token authentication and the documented admin token-issuance flow. [docs/engram-cloud/quickstart.md:130-132]() |

Sources: [docs/engram-cloud/quickstart.md:121-132]()

## Cloud Server HTTP API

`CloudServer` holds the storage, authentication, project authorization, dashboard, host, port, and request-size configuration used by the HTTP runtime. Its `ChunkStore` interface defines chunk operations; the mutation handlers separately assert that the backing store satisfies `MutationStore`. [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/cloudserver/cloudserver.go:72-99](), [internal/cloud/cloudserver/mutations.go:39-51]()

The documented runtime endpoints include `GET /health`, `GET /sync/pull`, `POST /sync/push`, and `/dashboard/*`. Mutation synchronization adds `POST /sync/mutations/push` and `GET /sync/mutations/pull`. [docs/engram-cloud/README.md:75-88](), [internal/cloud/cloudserver/mutations.go:81-85](), [internal/cloud/cloudserver/mutations_test.go:117-133]()

### Mutation API

- `POST /sync/mutations/push` accepts a mutation batch. The handler enforces the configured body limit, a maximum batch size of 100, a non-empty batch, non-empty canonicalized project names, per-project authorization, and project sync enablement checks. [internal/cloud/cloudserver/mutations.go:59-60](), [internal/cloud/cloudserver/mutations.go:81-125](), [internal/cloud/cloudserver/mutations.go:136-161]()
- `GET /sync/mutations/pull` returns mutations after a requested sequence; the mutation-store contract uses `ListMutationsSince`. The test suite exercises the route with `since_seq` and `limit` query parameters. [internal/cloud/cloudserver/mutations.go:39-46](), [internal/cloud/cloudserver/mutations_test.go:117-133]()

### Security Model

Mutation pushes authorize each distinct project before accepting the batch; if project authorization fails, the handler returns without inserting the batch. The handler also checks the sync-enabled state for each entry’s project. [internal/cloud/cloudserver/mutations.go:136-161]()

Chunk and mutation endpoints use the server’s authentication and project-authorization interfaces. `CloudServer` defines `Authenticator`, `ProjectAuthorizer`, and principal-aware project authorization contracts. [internal/cloud/cloudserver/cloudserver.go:35-50]()

Sources: [docs/engram-cloud/README.md:75-88](), [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/cloudserver/cloudserver.go:72-99](), [internal/cloud/cloudserver/mutations.go:39-51](), [internal/cloud/cloudserver/mutations.go:59-161]()

## Production Checklist

1. **Pin the deployed image.** Select an exact release tag or immutable digest; avoid `latest` and untagged references. Record the effective image reference before upgrading so it is available for rollback. [docs/engram-cloud/quickstart.md:72-84](), [docs/engram-cloud/quickstart.md:86-98]()
2. **Use production authentication and strong secrets.** Configure the required runtime variables, use strong secret values, and do not expose the unauthenticated smoke profile publicly. [docs/engram-cloud/quickstart.md:19-22](), [docs/engram-cloud/quickstart.md:121-139]()
3. **Protect transport.** Use HTTPS in production; the gzip sync envelope is not encryption. [docs/engram-cloud/README.md:80-92]()
4. **Protect PostgreSQL state.** Configure the database URL to match the initialized PostgreSQL user and database. Changing initialization variables does not change credentials in an already-initialized volume. [docs/engram-cloud/quickstart.md:172-180]()
5. **Back up before upgrades or repairs.** Read release and migration notes and back up relevant state before deploying a new image. [docs/engram-cloud/quickstart.md:86-98]()
6. **Verify deployment after rollout.** Check `/health`, `engram cloud status`, and the enrolled project’s cloud sync status. [docs/engram-cloud/quickstart.md:99-114]()
7. **Keep local data authoritative.** Back up local SQLite before repair; do not delete local data merely because the dashboard has not received a sync. [docs/engram-cloud/troubleshooting.md:3-5](), [docs/engram-cloud/troubleshooting.md:33-35]()

Sources: [docs/engram-cloud/README.md:80-92](), [docs/engram-cloud/quickstart.md:19-22](), [docs/engram-cloud/quickstart.md:72-114](), [docs/engram-cloud/quickstart.md:121-139](), [docs/engram-cloud/quickstart.md:172-180](), [docs/engram-cloud/troubleshooting.md:3-5](), [docs/engram-cloud/troubleshooting.md:33-35]()

## Troubleshooting

### Initial triage

Check the client/server version, Cloud configuration, project-specific upgrade diagnosis, and sync status. `engram cloud status` reports effective server/auth configuration separately from project enrollment; use the project flag when checking enrollment. [docs/engram-cloud/troubleshooting.md:13-33](), [docs/engram-cloud/troubleshooting.md:68-72]()

| Signal | Interpretation |
|---|---|
| `engram version` | Check for client/server version skew. [docs/engram-cloud/troubleshooting.md:24-33]() |
| `engram cloud status` | Verify server configuration and auth readiness. [docs/engram-cloud/troubleshooting.md:24-33]() |
| `engram cloud upgrade doctor --project <project>` | Check local metadata and project-scoped upgrade blockers. [docs/engram-cloud/troubleshooting.md:24-33]() |
| `last_acked_seq` | Confirm that the cloud has accepted pending journal entries and that the acknowledgement advances after sync. [docs/engram-cloud/troubleshooting.md:24-33]() |

### Cloud has not received local saves

If the dashboard shows no observations while local saves exist, the server has not accepted the client’s pending sync yet. Do not delete local data; inspect status and retry synchronization after resolving the reported blocker. [docs/engram-cloud/troubleshooting.md:33-35]()

### Chunk ID does not match payload content hash

This error indicates that the legacy chunk endpoint rejected a payload whose client-supplied `chunk_id` did not match the server-computed canonical hash. The troubleshooting guide recommends upgrading both client and server to `v1.14.8` or newer, then retrying the project sync. [docs/engram-cloud/troubleshooting.md:90-115]()

### Missing session directory or observation fields

Legacy mutation payloads may be missing required upsert fields such as session `directory` or observation `title`. Run the project-scoped upgrade doctor and prefer the built-in repair flow when it can infer the missing value. Back up local SQLite before applying repairs; use the manual helper only for cases the built-in flow cannot resolve. [docs/engram-cloud/troubleshooting.md:9-11](), [tools/repair-missing-session-directory.sh:2-17]()

### PostgreSQL connection or credentials fail

For a fresh PostgreSQL volume, the initialization variables and `ENGRAM_DATABASE_URL` must refer to the same database, user, and password. Changing the initialization values in `.env` does not update credentials in an existing volume. Reserved characters in the password component of the URL must be percent-encoded. [docs/engram-cloud/quickstart.md:172-180]()

### Deployment upgrade or rollback

Before changing the image, record the running container’s effective image reference and check the client version. Pull and redeploy the selected Cloud image, then verify `/health`, Cloud status, and the project’s sync status. Container rollback means redeploying the previously recorded image; `engram cloud upgrade rollback` applies to local SQLite/bootstrap state, not to the container image. [docs/engram-cloud/quickstart.md:86-114]()

Sources: [docs/engram-cloud/troubleshooting.md:3-35](), [docs/engram-cloud/troubleshooting.md:68-72](), [docs/engram-cloud/troubleshooting.md:90-115](), [docs/engram-cloud/quickstart.md:86-114](), [docs/engram-cloud/quickstart.md:172-180](), [tools/repair-missing-session-directory.sh:2-17]()

---

# Page: Cloud Dashboard

# Cloud Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deadcode-baseline.txt](.deadcode-baseline.txt)
- [internal/cloud/cloudserver/admin_handlers.go](internal/cloud/cloudserver/admin_handlers.go)
- [internal/cloud/cloudserver/admin_handlers_test.go](internal/cloud/cloudserver/admin_handlers_test.go)
- [internal/cloud/cloudserver/dashboard_admin_users.go](internal/cloud/cloudserver/dashboard_admin_users.go)
- [internal/cloud/cloudserver/dashboard_admin_users_test.go](internal/cloud/cloudserver/dashboard_admin_users_test.go)
- [internal/cloud/cloudstore/DASHBOARD-READ-MODEL-BENCHMARK.md](internal/cloud/cloudstore/DASHBOARD-READ-MODEL-BENCHMARK.md)
- [internal/cloud/cloudstore/dashboard_cache_characterization_test.go](internal/cloud/cloudstore/dashboard_cache_characterization_test.go)
- [internal/cloud/cloudstore/dashboard_read_model_fold_test.go](internal/cloud/cloudstore/dashboard_read_model_fold_test.go)
- [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go](internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go)
- [internal/cloud/cloudstore/dashboard_read_model_rows_test.go](internal/cloud/cloudstore/dashboard_read_model_rows_test.go)
- [internal/cloud/cloudstore/dashboard_read_model_singleflight_test.go](internal/cloud/cloudstore/dashboard_read_model_singleflight_test.go)
- [internal/cloud/dashboard/components.templ](internal/cloud/dashboard/components.templ)
- [internal/cloud/dashboard/components_templ.go](internal/cloud/dashboard/components_templ.go)
- [internal/cloud/dashboard/helpers.go](internal/cloud/dashboard/helpers.go)
- [internal/cloud/dashboard/helpers_test.go](internal/cloud/dashboard/helpers_test.go)
- [internal/cloud/dashboard/layout.templ](internal/cloud/dashboard/layout.templ)
- [internal/cloud/dashboard/layout_templ.go](internal/cloud/dashboard/layout_templ.go)
- [internal/cloud/dashboard/login.templ](internal/cloud/dashboard/login.templ)
- [internal/cloud/dashboard/login_templ.go](internal/cloud/dashboard/login_templ.go)
- [internal/cloud/dashboard/pagination_recovery_test.go](internal/cloud/dashboard/pagination_recovery_test.go)
- [internal/cloud/dashboard/static/htmx.min.js](internal/cloud/dashboard/static/htmx.min.js)
- [internal/cloud/dashboard/static/pico.min.css](internal/cloud/dashboard/static/pico.min.css)
- [internal/cloud/dashboard/static/styles.css](internal/cloud/dashboard/static/styles.css)
- [internal/timeutil/timeutil.go](internal/timeutil/timeutil.go)
- [internal/timeutil/timeutil_test.go](internal/timeutil/timeutil_test.go)

</details>



This page provides full technical documentation for the Engram Cloud Dashboard (`6.2`), a templ-based web interface and runtime component [internal/cloud/dashboard/components.templ:131-142](). It covers authentication flows, layout composition, browsing semantics, read-model materialization, HTMX integration, administrative user/token/grant management, and robust pagination helpers.

Sources: [internal/cloud/dashboard/components.templ:131-142]()

---

## 1. Architecture and Visual System

The dashboard is structured around a "local-first authoritative, cloud-indexed" model. Local SQLite instances remain the source of truth, while the PostgreSQL-backed cloud server aggregates chunks and mutations into a shared queryable index rendered via Go templates generated by [templ](https://templ.guide/) [internal/cloud/dashboard/components.templ:136-137]().

### Visual System & Pico CSS
The dashboard style system layers the custom **Gentleman-Cute** design tokens on top of **Pico CSS** [internal/cloud/dashboard/static/styles.css:1-2](). It uses a strict dark theme (`[data-theme="dark"]`) with tailored color variables (starship, fish syntax, and herdr palettes) and enforces monospace variants for numbers, identifiers, and code blocks (`--font-mono`) [internal/cloud/dashboard/static/styles.css:6-81]().

### Core Layout Components
Every standard page wraps its content inside `Layout`, which sets up the base HTML shell, headers, and navigation bars [internal/cloud/dashboard/layout_templ.go:14-17]().

*   **Status Ribbon**: Displays a persistent indicator (`CLOUD ACTIVE`) alongside synchronization summaries [internal/cloud/dashboard/layout_templ.go:51-51]().
*   **Navigation Tabs (`NavTabs`)**: Renders top-level navigation tabs (`Dashboard`, `Browser`, `Projects`, `Contributors`, and conditionally `Admin`) based on principal permissions [internal/cloud/dashboard/components.templ:14-24]().
*   **User Info**: Displays the currently bound operator's display name and provides a POST-based logout button [internal/cloud/dashboard/layout_templ.go:51-64]().

```mermaid
graph TD
    subgraph "Layout [internal/cloud/dashboard/layout_templ.go]"
        Header["Header (Brand + UserInfo)"]
        Nav["NavTabs [internal/cloud/dashboard/components.templ]"]
        Main["Main Shell Content (templ.Component)"]
        Footer["Footer (Version Marker)"]
    end

    Nav --> T1["DashboardHome [internal/cloud/dashboard/components.templ]"]
    Nav --> T2["Browser View"]
    Nav --> T3["Projects View"]
    Nav --> T4["Contributors View"]
    Nav --> T5["Admin View (Conditional)"]

    Main --> Content["View Component"]
```
Sources: [internal/cloud/dashboard/static/styles.css:1-81](), [internal/cloud/dashboard/components.templ:14-24](), [internal/cloud/dashboard/layout_templ.go:14-64]()

---

## 2. Dashboard Read Model and Performance

To avoid expensive runtime scanning of raw mutation journals, the dashboard uses a materialized `dashboardReadModel` built from historical chunks and mutation batches [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go:26-36](). 

### Read Model Characteristics
*   **Deduplication & Folding**: Sessions and observations are upserted chronologically, merging summaries, status flags, and soft-delete markers (`DeletedAt`) [internal/cloud/cloudstore/DASHBOARD-READ-MODEL-BENCHMARK.md:21-27]().
*   **PostgreSQL Benchmarking**: Benchmark fixtures (`dashboardPGFixture`) measure read-model build latencies and `pg_stat_statements` invocation shapes across historical axes (such as extra empty chunks or repeated session upserts) to ensure linear scalability under high concurrency [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go:28-140]().

```mermaid
graph LR
    DB[("PostgreSQL Chunks & Mutations")] --> Fetch["Query Ordered Rows"]
    Fetch --> Build["buildDashboardReadModel [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go]"]
    
    subgraph "Materialization Pipeline"
        Build --> Sess["Upsert Sessions & Summaries"]
        Build --> Obs["Upsert Observations & Soft Deletes"]
        Build --> Stats["Aggregate Project Metrics"]
    end
    
    Stats --> Model["dashboardReadModel"]
    Model --> UI["templ Components"]
```
Sources: [internal/cloud/cloudstore/DASHBOARD-READ-MODEL-BENCHMARK.md:21-30](), [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go:28-140]()

---

## 3. HTMX Interactions and Pagination Helpers

The dashboard incorporates **HTMX** to enable partial DOM swaps, enhancing navigation speed without full-page reloads [internal/cloud/dashboard/components.templ:88-125]().

### Pagination Architecture
Pagination state is managed through the `Pagination` helper struct, which computes offsets, bounds, and ellipsis arrays for UI components [internal/cloud/dashboard/helpers.go:33-95]().

*   `parsePagination`: Extracts and clamps `page` and `pageSize` parameters against configured minimums and maximums [internal/cloud/dashboard/helpers.go:98-130]().
*   `parsePaginationRaw` & `reclampPagination`: Support split-phase queries where total row counts are determined after evaluating filters [internal/cloud/dashboard/helpers.go:132-172]().
*   `recoverPaginationRows`: Automatically retries fetching valid offsets upon encountering out-of-bounds page requests or stale dataset mutations [internal/cloud/dashboard/helpers.go:174-192]().
*   `HtmxPaginationBar`: Generates pagination anchor elements equipped with `hx-get`, `hx-target`, and `hx-include` attributes to swap target containers dynamically (e.g., `#browser-content`) [internal/cloud/dashboard/components.templ:88-125]().

```mermaid
sequenceDiagram
    participant Browser
    participant Server as CloudServer [internal/cloud/dashboard/dashboard.go]
    participant Store as DashboardStore [internal/cloud/dashboard/helpers.go]

    Browser->>Server: GET /dashboard/browser?page=2&pageSize=25 (HX-Request: true)
    Server->>Store: parsePagination & fetch slice
    Store-->>Server: Return paginated records & total count
    Server-->>Browser: Render Table Partial (HTMX Swap)
    Note over Browser: DOM updates target container without full reload
```
Sources: [internal/cloud/dashboard/helpers.go:33-192](), [internal/cloud/dashboard/components.templ:88-125]()

---

## 4. Authentication, Admin Users, and Security Controls

The dashboard supports both token-authenticated session cookies and dedicated administrative management surfaces for human users, principal tokens, and project grants [internal/cloud/cloudserver/dashboard_admin_users.go:16-30]().

### Authentication Middleware & Security Gates
*   `requireDashboardSession`: Intercepts unauthenticated requests, redirecting browsers to the login path or returning a `401` status with an `HX-Redirect` header for HTMX clients [internal/cloud/cloudserver/dashboard_admin_users.go:36-50]().
*   `parseDashboardMutationForm`: Enforces a hard size limit (`maxDashboardLoginBodyBytes`) on incoming POST form bodies before calling `r.ParseForm()`, returning `413 Request Entity TooLarge` if violated [internal/cloud/cloudserver/dashboard_admin_users.go:97-115]().
*   `requireManagedAdmin`: Validates that the requesting principal holds administrator privileges before executing sensitive mutations [internal/cloud/cloudserver/dashboard_admin_users_test.go:58-86]().
*   **Audit Logging**: Successful administrative actions (such as `user.create`, `token.create`, `grant.create`) record immutable audit events via `recordAdminAudit` without leaking sensitive credential material [internal/cloud/cloudserver/dashboard_admin_users_test.go:113-134]().

```mermaid
graph TD
    Req["HTTP Request (/dashboard/admin/users)"] --> Auth["requireDashboardSession [internal/cloud/cloudserver/dashboard_admin_users.go]"]
    Auth --> RoleCheck["requireManagedAdmin [internal/cloud/cloudserver/admin_handlers.go]"]
    RoleCheck --> BodyCap["parseDashboardMutationForm (Max Size Check)"]
    BodyCap --> StoreOp["AdminIdentityStore Mutation"]
    StoreOp --> Audit["recordAdminAudit [internal/cloud/cloudserver/admin_handlers.go]"]
    Audit --> Redirect["redirectDashboardAdmin (303 / HX-Redirect)"]
```
Sources: [internal/cloud/cloudserver/admin_handlers.go:30-44](), [internal/cloud/cloudserver/dashboard_admin_users.go:36-157](), [internal/cloud/cloudserver/dashboard_admin_users_test.go:58-134]()

---

## 5. Key Implementation Files

| File Path | Primary Responsibility |
| :--- | :--- |
| `internal/cloud/dashboard/static/styles.css` | Gentleman-Cute visual system tokens, color schemes, and Pico CSS variable mapping [internal/cloud/dashboard/static/styles.css:1-81]() |
| `internal/cloud/dashboard/helpers.go` | Pagination structs, range clamping, row recovery, and URL builders [internal/cloud/dashboard/helpers.go:19-205]() |
| `internal/cloud/dashboard/components.templ` | Reusable templ components including nav tabs, status badges, and HTMX pagination bars [internal/cloud/dashboard/components.templ:14-125]() |
| `internal/cloud/cloudserver/dashboard_admin_users.go` | Server-rendered admin forms, mutation form parsing, session guards, and HTMX redirects [internal/cloud/cloudserver/dashboard_admin_users.go:36-157]() |
| `internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go` | Read-model performance characterizations and benchmark assertions [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go:28-140]() |

Sources: [internal/cloud/dashboard/static/styles.css:1-81](), [internal/cloud/dashboard/helpers.go:19-205](), [internal/cloud/dashboard/components.templ:14-125](), [internal/cloud/cloudserver/dashboard_admin_users.go:36-157](), [internal/cloud/cloudstore/dashboard_read_model_postgres_benchmark_test.go:28-140]()

---

# Page: Cloud Authentication and Security

# Cloud Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/autosync_status_test.go](cmd/engram/autosync_status_test.go)
- [cmd/engram/cloud_bootstrap.go](cmd/engram/cloud_bootstrap.go)
- [cmd/engram/cloud_bootstrap_test.go](cmd/engram/cloud_bootstrap_test.go)
- [cmd/engram/cloud_runtime_auth.go](cmd/engram/cloud_runtime_auth.go)
- [cmd/engram/cloud_runtime_auth_test.go](cmd/engram/cloud_runtime_auth_test.go)
- [cmd/engram/cloud_runtime_authenticator_build_test.go](cmd/engram/cloud_runtime_authenticator_build_test.go)
- [cmd/engram/cloud_runtime_e2e_test.go](cmd/engram/cloud_runtime_e2e_test.go)
- [internal/cloud/auth/auth.go](internal/cloud/auth/auth.go)
- [internal/cloud/auth/auth_test.go](internal/cloud/auth/auth_test.go)
- [internal/cloud/auth/foundation.go](internal/cloud/auth/foundation.go)
- [internal/cloud/auth/foundation_test.go](internal/cloud/auth/foundation_test.go)
- [internal/cloud/auth/token_usage_test.go](internal/cloud/auth/token_usage_test.go)
- [internal/cloud/cloudserver/cloudserver.go](internal/cloud/cloudserver/cloudserver.go)
- [internal/cloud/cloudserver/cloudserver_test.go](internal/cloud/cloudserver/cloudserver_test.go)
- [internal/cloud/cloudserver/dashboard_session.go](internal/cloud/cloudserver/dashboard_session.go)
- [internal/cloud/cloudserver/login_audit_test.go](internal/cloud/cloudserver/login_audit_test.go)
- [internal/cloud/cloudstore/identity.go](internal/cloud/cloudstore/identity.go)
- [internal/cloud/cloudstore/identity_storage_test.go](internal/cloud/cloudstore/identity_storage_test.go)
- [internal/cloud/cloudstore/identity_token_usage_test.go](internal/cloud/cloudstore/identity_token_usage_test.go)
- [internal/cloud/cloudstore/project_grants_binding_test.go](internal/cloud/cloudstore/project_grants_binding_test.go)
- [internal/cloud/dashboard/dashboard.go](internal/cloud/dashboard/dashboard.go)
- [internal/cloud/dashboard/dashboard_test.go](internal/cloud/dashboard/dashboard_test.go)
- [plugin/hooks_quoting_test.go](plugin/hooks_quoting_test.go)

</details>



## Purpose and scope

This page describes the cloud authentication and authorization mechanisms visible in the provided code: dashboard-session signing, bearer-token authentication, managed principals and tokens, project authorization, request-size limits, and authentication audit events. The provided excerpts do not establish that cloud login uses bcrypt or that the server implements request-rate limiting; those mechanisms are not asserted here. [internal/cloud/auth/auth.go:20-45](), [internal/cloud/cloudserver/cloudserver.go:96-125](), [internal/cloud/cloudstore/identity.go:17-41]()

Sources: [internal/cloud/auth/auth.go:20-45](), [internal/cloud/cloudserver/cloudserver.go:96-125](), [internal/cloud/cloudstore/identity.go:17-41]()

## Security Model and Defense in Depth

The visible cloud controls span credential validation, project authorization, and request handling. `cloudserver.CloudServer` is wired with separate authentication and authorization interfaces, and it can carry a resolved `cloudauth.Principal` in request context. [internal/cloud/cloudserver/cloudserver.go:35-60]()

The server defines an 8 MiB default push-body limit and a 16 KiB dashboard-login-body limit. These are payload-size limits, not evidence of a request-rate limiter. [internal/cloud/cloudserver/cloudserver.go:96-100]()

### Defense Stages

1. **Request authentication**: `Authenticator` exposes `Authorize(*http.Request)`, while `principalResolver` resolves bearer tokens to a principal. [internal/cloud/cloudserver/cloudserver.go:35-41]()
2. **Principal context**: `WithPrincipal` and `PrincipalFromContext` attach and retrieve a resolved `cloudauth.Principal` on the request context. [internal/cloud/cloudserver/cloudserver.go:52-60]()
3. **Project authorization**: `ProjectAuthorizer` and `PrincipalProjectAuthorizer` define project-level authorization boundaries. [internal/cloud/cloudserver/cloudserver.go:43-50]()
4. **Request-size bounds**: `defaultMaxPushBodyBytes` and `maxDashboardLoginBodyBytes` provide configured size limits for push and dashboard-login request bodies. [internal/cloud/cloudserver/cloudserver.go:96-100]()
5. **Audit trail**: rejected request authentication and project-authorization events have named audit actions, actor source, and reason codes; request-auth audit insertion has a bounded timeout. [internal/cloud/cloudserver/cloudserver.go:103-125]()

**Sources:** [internal/cloud/cloudserver/cloudserver.go:35-60](), [internal/cloud/cloudserver/cloudserver.go:96-125]()

## Managed Identity and RBAC

The cloud identity model distinguishes human principals from service-account principals, and defines `admin` and `member` roles. [internal/cloud/cloudstore/identity.go:17-28]()

`Principal` records an identity’s ID, kind, display name, role, enabled state, and timestamps. `HumanUser` adds username and email fields and references its principal by ID. [internal/cloud/cloudstore/identity.go:43-73]()

### Principal Types and Roles

| Code constant | Value | Meaning |
|---|---|---|
| `PrincipalKindHuman` | `human` | Human principal. [internal/cloud/cloudstore/identity.go:17-19]() |
| `PrincipalKindServiceAccount` | `service_account` | Service-account principal. [internal/cloud/cloudstore/identity.go:17-19]() |
| `PrincipalRoleAdmin` | `admin` | Administrator role. [internal/cloud/cloudstore/identity.go:21-22]() |
| `PrincipalRoleMember` | `member` | Member role. [internal/cloud/cloudstore/identity.go:21-23]() |

`CreatePrincipal` validates the kind and role and requires a non-empty display name before inserting into `cloud_principals`. [internal/cloud/cloudstore/identity.go:143-168]()

### Administrative Safeguards

The identity store exposes `ErrLastActiveAdmin`, representing a guard against removing the last active administrator. The supplied storage test describes `UpdatePrincipal` as refusing to demote or disable the only active admin. [internal/cloud/cloudstore/identity.go:30-41](), [internal/cloud/cloudstore/identity_storage_test.go:83-115]()

The store’s auth-audit data model records event time, actor and target principal IDs, actor source, project, action, outcome, reason code, and metadata. [internal/cloud/cloudstore/identity.go:126-141]()

**Sources:** [internal/cloud/cloudstore/identity.go:17-73](), [internal/cloud/cloudstore/identity.go:143-168](), [internal/cloud/cloudstore/identity_storage_test.go:83-115]()

## Authentication Paths

The visible code has two related token flows: bearer tokens for cloud requests and signed dashboard-session tokens. The dashboard-session claims contain a token hash and issue/expiration timestamps; they do not contain the raw bearer token. [internal/cloud/auth/auth.go:53-78]()

The available excerpts do not show a bcrypt implementation or establish how dashboard login credentials are password-verified. They also do not demonstrate that the dashboard-session format is a standards-compliant JWT. [internal/cloud/auth/auth.go:53-57](), [internal/cloud/dashboard/dashboard.go:41-61]()

### Two-Path Authentication Flow

| Feature | Cloud request | Dashboard session |
|---|---|---|
| Credential presented | Bearer token, resolved through `principalResolver`. [internal/cloud/cloudserver/cloudserver.go:35-41]() | Signed session token parsed by `ParseDashboardSession`. [internal/cloud/auth/auth.go:81-108]() |
| Authentication boundary | `Authenticator.Authorize` accepts the HTTP request. [internal/cloud/cloudserver/cloudserver.go:35-37]() | `ParseDashboardSession` validates the signature and session claims. [internal/cloud/auth/auth.go:81-108]() |
| Principal/project context | Principal and project authorization interfaces are defined by `cloudserver`. [internal/cloud/cloudserver/cloudserver.go:39-50]() | The session parser returns a matching configured bearer token. [internal/cloud/auth/auth.go:110-126]() |
| Credential storage detail visible here | Managed principal token records include a prefix and token hash. [internal/cloud/cloudstore/identity.go:82-102]() | The session claims contain a derived token hash rather than the raw token. [internal/cloud/auth/auth.go:53-78]() |

### Code Entity Mapping: Authentication Paths

This diagram maps the request and dashboard concepts to the code interfaces and functions that represent them. [internal/cloud/cloudserver/cloudserver.go:35-60](), [internal/cloud/auth/auth.go:53-127](), [internal/cloud/cloudstore/identity.go:126-141]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        API["Cloud bearer-token request"]
        Web["Dashboard session"]
        Audit["Authentication audit event"]
    end

    subgraph "Code Entity Space"
        Authenticator["cloudserver.Authenticator"]
        Resolver["cloudserver.principalResolver"]
        PrincipalContext["WithPrincipal / PrincipalFromContext"]
        MintDash["Service.MintDashboardSession"]
        ParseDash["Service.ParseDashboardSession"]
        AuditEvent["cloudstore.AuthAuditEvent"]
    end

    API -->|"authorized by"| Authenticator
    API -->|"token resolved by"| Resolver
    Resolver -->|"principal available via"| PrincipalContext
    Web -->|"session created by"| MintDash
    Web -->|"session validated by"| ParseDash
    Authenticator -->|"rejections can be recorded as"| AuditEvent
    Audit -->|"represented by"| AuditEvent
```

**Sources:** [internal/cloud/cloudserver/cloudserver.go:35-60](), [internal/cloud/auth/auth.go:53-127](), [internal/cloud/cloudstore/identity.go:126-141]()

## API Key Management and Hashing

Managed API credentials are represented by `PrincipalToken`. Its fields include the owning principal, token prefix, token hash, name, creator, usage timestamp, and revocation information. [internal/cloud/cloudstore/identity.go:82-102]()

The supplied storage test verifies that token listings expose the prefix but omit the stored hash and raw token, while the database stores a hash-only verifier. The test uses an HMAC-SHA-256-formatted example; the provided excerpts do not show the `ManagedTokenHasher` implementation or support a bcrypt claim. [internal/cloud/cloudstore/identity_storage_test.go:145-162]()

The cloud server can be configured with a `ManagedTokenHasher`, and its request-auth audit vocabulary includes reasons for unknown or revoked tokens and disabled principals. [internal/cloud/cloudserver/cloudserver.go:72-83](), [internal/cloud/cloudserver/cloudserver.go:103-120]()

**Sources:** [internal/cloud/cloudstore/identity.go:82-102](), [internal/cloud/cloudstore/identity_storage_test.go:145-162](), [internal/cloud/cloudserver/cloudserver.go:72-83](), [internal/cloud/cloudserver/cloudserver.go:103-120]()

## Dashboard Security (JWT & Cookies)

The dashboard session mechanism in the supplied `auth.go` excerpt is a signed, opaque-to-clients token. Its claims contain a token hash, `iat`, and `exp`; the token is encoded as a payload part and a signature part. The code excerpt does not establish that this format is a standard JWT. [internal/cloud/auth/auth.go:53-78]()

### Session Minting and Parsing

1. **Minting**: `MintDashboardSession` trims and requires a bearer token, derives a dashboard token hash, and sets issuance and expiration times. [internal/cloud/auth/auth.go:59-78]()
2. **Lifetime**: the expiration is set to eight hours after issuance. [internal/cloud/auth/auth.go:66-71]()
3. **Signing**: `sign` computes an HMAC-SHA-256 signature using the configured `jwtSecret`. [internal/cloud/auth/auth.go:129-133]()
4. **Parsing**: `ParseDashboardSession` checks the token structure, decodes and compares the signature using `hmac.Equal`, decodes the claims, and rejects empty hashes or expired sessions. [internal/cloud/auth/auth.go:81-108]()
5. **Bearer matching**: after claim validation, parsing matches the claim’s token hash against the configured expected bearer token or configured dashboard-session tokens. [internal/cloud/auth/auth.go:110-126]()
6. **Secret requirement**: `NewService` rejects a JWT secret shorter than 32 bytes. [internal/cloud/auth/auth.go:20-22](), [internal/cloud/auth/auth.go:40-45]()

**Sources:** [internal/cloud/auth/auth.go:20-22](), [internal/cloud/auth/auth.go:40-45](), [internal/cloud/auth/auth.go:53-78](), [internal/cloud/auth/auth.go:81-139]()

## Project Access Controls and Rate Limiting

The code distinguishes project-scope authorization from authentication. `Service` and `ProjectScopeAuthorizer` maintain normalized project allowlists, support the wildcard `*`, and expose project-authorization methods. [internal/cloud/auth/auth.go:25-50](), [internal/cloud/auth/auth.go:157-184](), [internal/cloud/auth/auth.go:203-218]()

Per-principal grants are represented by `ProjectGrant`, which records the principal, project, granting principal, and creation time. [internal/cloud/cloudstore/identity.go:113-124]()

### Project Allowlisting

- **Normalization**: `SetAllowedProjects` normalizes project names using `store.NormalizeProject` and stores non-empty normalized names. [internal/cloud/auth/auth.go:157-172]()
- **Wildcard**: a configured `*` sets `allowedAll`, allowing any non-empty normalized project through the allowlist check. [internal/cloud/auth/auth.go:157-183]()
- **Enforcement**: `AuthorizeProject` either validates the required project under wildcard mode or delegates to the allowlist check. [internal/cloud/auth/auth.go:174-184]()
- **Per-principal grants**: the data model defines `ProjectGrant` and `CreateProjectGrantParams` for principal-to-project grants. [internal/cloud/cloudstore/identity.go:113-124]()
- **Request-level boundary**: `PrincipalProjectAuthorizer` provides authorization and enrolled-project lookup methods scoped to a `cloudauth.Principal`. [internal/cloud/cloudserver/cloudserver.go:43-50]()

### Request Limits and Principal State

- **Push body size**: the default maximum push-body size is 8 MiB, configurable through `WithMaxPushBodyBytes` when given a positive limit. [internal/cloud/cloudserver/cloudserver.go:96-100](), [internal/cloud/cloudserver/cloudserver.go:180-186]()
- **Dashboard login body size**: the server defines a 16 KiB login-body limit. [internal/cloud/cloudserver/cloudserver.go:96-100]()
- **Rate limiting**: the provided code excerpts establish request-body limits, but do not show a request-rate limiter. [internal/cloud/cloudserver/cloudserver.go:96-100]()

### Authorization Sequence

The following diagram shows the interfaces and state visible in the supplied excerpts. It is a conceptual mapping, not a claim about a specific route’s handler call sequence. [internal/cloud/cloudserver/cloudserver.go:35-50](), [internal/cloud/auth/auth.go:157-184]()

```mermaid
sequenceDiagram
    participant Client as "Cloud client"
    participant Server as "CloudServer"
    participant Auth as "Authenticator / principalResolver"
    participant Project as "PrincipalProjectAuthorizer"
    participant Store as "ChunkStore"

    Client->>Server: "HTTP request with bearer token"
    Server->>Auth: "Authorize request / resolve token"
    Auth-->>Server: "Authentication result"
    Server->>Project: "Authorize project for principal"
    Project-->>Server: "Project authorization result"
    alt "Project authorized"
        Server->>Store: "Perform project-scoped storage operation"
        Store-->>Server: "Storage result"
        Server-->>Client: "HTTP response"
    else "Project denied"
        Server-->>Client: "Authorization failure"
    end
```

**Sources:** [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/auth/auth.go:157-184]()

## Authentication Audit

`cloudserver.go` defines audit action and reason-code constants for request authentication and project authorization. The listed reasons include missing authorization headers, malformed bearer credentials, unknown or revoked tokens, disabled principals, token-principal mismatch, missing pepper, resolver errors, authorization errors, and forbidden projects. [internal/cloud/cloudserver/cloudserver.go:103-120]()

The request-auth audit insert timeout is three seconds. The code comments specify that insertion is best-effort after rejection and is bounded so that a stalled audit insert cannot delay the response indefinitely. [internal/cloud/cloudserver/cloudserver.go:122-125]()

The audit event model in `cloudstore` carries actor/source, target, project, action, outcome, reason code, metadata, and occurrence time. [internal/cloud/cloudstore/identity.go:126-141]()

**Sources:** [internal/cloud/cloudserver/cloudserver.go:103-125](), [internal/cloud/cloudstore/identity.go:126-141]()

## Login Audit and Bootstrap

The provided excerpts establish the audit-event structure and request-auth audit vocabulary, but do not show the dashboard login handler’s audit behavior. Therefore, they do not support a detailed claim about successful or failed dashboard-login audit events. [internal/cloud/cloudstore/identity.go:126-141](), [internal/cloud/cloudserver/cloudserver.go:103-125]()

The CLI bootstrap path defines `bootstrap.cli` as its audit action and records outcomes for bootstrap attempts. The bootstrap code also requires a dedicated cloud token pepper before attempting to issue a managed token. [cmd/engram/cloud_bootstrap.go:15-29](), [cmd/engram/cloud_bootstrap.go:111-130]()

For first-admin creation, `cmdCloudBootstrapAdmin` uses `CreateFirstAdminHumanUser` rather than a separate check-then-create sequence, avoiding the documented concurrent-bootstrap race. [cmd/engram/cloud_bootstrap.go:32-50](), [cmd/engram/cloud_bootstrap.go:139-151]()

**Sources:** [internal/cloud/cloudstore/identity.go:126-141](), [internal/cloud/cloudserver/cloudserver.go:103-125](), [cmd/engram/cloud_bootstrap.go:15-29](), [cmd/engram/cloud_bootstrap.go:32-50](), [cmd/engram/cloud_bootstrap.go:111-151]()

---

# Page: Cloud Upgrade Path

# Cloud Upgrade Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/autosync_status_test.go](cmd/engram/autosync_status_test.go)
- [cmd/engram/cloud_bootstrap.go](cmd/engram/cloud_bootstrap.go)
- [cmd/engram/cloud_bootstrap_test.go](cmd/engram/cloud_bootstrap_test.go)
- [cmd/engram/doctor_repair_orchestration_test.go](cmd/engram/doctor_repair_orchestration_test.go)
- [docs/codebase/sync-and-cloud.md](docs/codebase/sync-and-cloud.md)
- [internal/cloud/cloudstore/identity.go](internal/cloud/cloudstore/identity.go)
- [internal/cloud/cloudstore/identity_storage_test.go](internal/cloud/cloudstore/identity_storage_test.go)
- [internal/cloud/cloudstore/project_grants_binding_test.go](internal/cloud/cloudstore/project_grants_binding_test.go)
- [internal/diagnostic/mutation_project_test.go](internal/diagnostic/mutation_project_test.go)
- [internal/diagnostic/repair_sync_mutations_test.go](internal/diagnostic/repair_sync_mutations_test.go)
- [internal/store/sync_mutation_project_repair.go](internal/store/sync_mutation_project_repair.go)
- [internal/store/sync_mutation_project_repair_test.go](internal/store/sync_mutation_project_repair_test.go)
- [internal/sync/git_export_content.go](internal/sync/git_export_content.go)
- [internal/sync/git_export_content_test.go](internal/sync/git_export_content_test.go)
- [internal/sync/local_edit_export_test.go](internal/sync/local_edit_export_test.go)
- [internal/sync/sync.go](internal/sync/sync.go)
- [internal/sync/sync_test.go](internal/sync/sync_test.go)
- [plugin/hooks_quoting_test.go](plugin/hooks_quoting_test.go)

</details>



The Cloud Upgrade Path provides a multi-stage upgrade workflow for migrating existing local Engram projects and legacy databases to mutation-based cloud synchronization and managed authentication. This process ensures data integrity by running diagnostics, repairing legacy mutations, bootstrapping cloud enrollment, and supporting safe rollbacks.

## 1. Migration Workflow Overview

The upgrade path transitions a project from a local-only or legacy-git-sync state to the modern cloud replication model. The process uses dry-runs, planning modes, and backups to prevent data loss.

### Upgrade Stages
1. **Doctor Diagnosis**: Scans local `sync_mutations` and project records for blockers.
2. **Repair**: Patches missing fields in historical journal entries, directories, projects, and observation titles via `diagnostic.RepairSyncMutationRequiredFields` [internal/diagnostic/repair_sync_mutations_test.go:78]().
3. **Bootstrap Enrollment**: Registers the first administrator and project enrollment using `cloudBootstrapStore` [cmd/engram/cloud_bootstrap.go:44-51]().
4. **Remirror and Push**: Executes synchronization of the repaired mutation journal through chunk export and mutation replication [internal/sync/sync.go:58-63]().

### Code Entity Mapping

**Upgrade Workflow Entity Map**
```mermaid
graph TD
    subgraph "CLI Space"
        UP["engram cloud upgrade"]
        DOC["engram doctor repair"]
        ENR["engram cloud bootstrap admin"]
        ROL["engram cloud rollback"]
    end

    subgraph "Code Entity Space"
        DIAG["diagnostic.RepairSyncMutationRequiredFields"]
        BOOT["cmd.cmdCloudBootstrapAdmin"]
        STORE_BOOT["cloudBootstrapStore.CreateFirstAdminHumanUser"]
        STORE_REP["store.Store mutation repair methods"]
    end

    UP --> DIAG
    DOC --> DIAG
    DIAG --> STORE_REP
    ENR --> BOOT
    BOOT --> STORE_BOOT
```
Sources: [internal/diagnostic/repair_sync_mutations_test.go:60-127](), [cmd/engram/cloud_bootstrap.go:44-51](), [internal/sync/sync.go:58-63]()

---

## 2. Phase 1: Doctor Diagnosis and Repair

Legacy versions of Engram sometimes recorded mutations without fields now mandatory for cloud synchronization (e.g., session directories, project names, or observation titles). The `engram doctor repair` subcommand and underlying diagnostic runner identify and rectify these discrepancies.

### Repair Modes and Execution
The `diagnostic` package defines explicit repair modes that govern how structural inconsistencies are handled:
*   `RepairModePlan`: Inspects and builds the exact set of actions without executing modifications [internal/diagnostic/repair_sync_mutations_test.go:62]().
*   `RepairModeDryRun`: Simulates updates to verify schema compatibility and target impact [internal/diagnostic/repair_sync_mutations_test.go:62]().
*   `RepairModeApply`: Executes the repairs transactionally across the database store [internal/diagnostic/repair_sync_mutations_test.go:62]().

### Store-Level Repair Functions
The underlying storage engine provides dedicated routines to fix historical anomalies:
*   `RepairPendingSessionDirectories`: Patches missing session directory paths in pending mutations [internal/diagnostic/repair_sync_mutations_test.go:41-43]().
*   `RepairPendingSessionProjects`: Corrects project bindings on unassigned or misattributed mutations [internal/diagnostic/repair_sync_mutations_test.go:44-46]().
*   `RepairObservationMutationTitles`: Restores missing or malformed observation titles in sync payloads [internal/diagnostic/repair_sync_mutations_test.go:47-49]().
*   `SupersedeUnenrolledLegacyMutations`: Handles legacy mutations that predate enrollment [internal/diagnostic/repair_sync_mutations_test.go:50-52]().
*   `QuarantineIrreparableSyncMutations`: Isolates malformed mutations that cannot be automatically repaired (such as those with invalid session identities) into quarantine tables [internal/diagnostic/repair_sync_mutations_test.go:53-55]().

Sources: [internal/diagnostic/repair_sync_mutations_test.go:12-161](), [cmd/engram/doctor_repair_orchestration_test.go:14-58]()

---

## 3. Phase 2: Bootstrap Enrollment

Once the diagnostic suite confirms that project records and mutation journals are ready, the cloud deployment requires administrative bootstrapping and project enrollment.

### Bootstrap Architecture
The CLI command `engram cloud bootstrap admin` delegates to `cmdCloudBootstrapAdmin` [cmd/engram/cloud_bootstrap.go:102](), utilizing the `cloudBootstrapStore` interface [cmd/engram/cloud_bootstrap.go:44-51]() which is implemented by `*cloudstore.CloudStore`.

1.  **Token Pepper Validation**: Verifies that `ENGRAM_CLOUD_TOKEN_PEPPER` is configured before initializing store connections [cmd/engram/cloud_bootstrap.go:116-123]().
2.  **Atomic First-Admin Creation**: Executes `CreateFirstAdminHumanUser` under an atomic transaction and advisory lock to prevent race conditions during concurrent bootstrapping [cmd/engram/cloud_bootstrap.go:147-152]().
3.  **Audit Trail Recording**: Emits an audit event (`bootstrap.cli`) recording the outcome of the bootstrap attempt [cmd/engram/cloud_bootstrap.go:15-18]().

**Bootstrap Execution Sequence**
```mermaid
sequenceDiagram
    participant CLI as "cmd.cmdCloudBootstrapAdmin"
    participant CS as "cloudBootstrapStore"
    participant DB as "PostgreSQL CloudStore"

    CLI->>CS: "CreateFirstAdminHumanUser(params)"
    CS->>DB: "BEGIN TRANSACTION + pg_advisory_xact_lock"
    DB-->>CS: "Lock Acquired"
    CS->>DB: "SELECT COUNT(*) FROM cloud_principals WHERE role = 'admin'"
    DB-->>CS: "Zero Results"
    CS->>DB: "INSERT INTO cloud_principals & cloud_human_users"
    DB-->>CS: "User Created"
    CS-->>CLI: "HumanUser Object"
    CLI->>CS: "CreatePrincipalTokenWithAudit()"
    CS->>DB: "INSERT INTO cloud_principal_tokens & audit_log"
    DB-->>CS: "Committed"
    CS-->>CLI: "PrincipalToken"
```
Sources: [cmd/engram/cloud_bootstrap.go:102-167](), [cmd/engram/cloud_bootstrap_test.go:20-111]()

---

## 4. Phase 3: Sync, Remirror and Mutation Materialization

After repair and bootstrap enrollment, local changes are synchronized via mutation journals or gzipped JSONL chunks.

### Mutation Export and Acknowledgement
The `Syncer` coordinates local state with remote targets by listing pending mutations and advancing watermarks:
*   `storeListMutationsAfterSeq`: Retrieves pending sync mutations occurring after a given sequence number [internal/sync/sync.go:58-60]().
*   `storeAckMutationSeq`: Acknowledges mutation sequences after successful server ingestion [internal/sync/sync.go:61-63]().
*   `storeApplyPulledChunk`: Applies pulled chunks and mutations for a specific domain [internal/sync/sync.go:64-66]().

Sources: [internal/sync/sync.go:41-73](), [docs/codebase/sync-and-cloud.md:27-48]()

---

## 5. Rollback and Safety

If an upgrade encounters unrecoverable blockers or configuration drift, Engram provides safety mechanisms and isolation strategies.

### Quarantine and Invalid Identity Handling
Pulled mutations containing blank or malformed session identities are not silently dropped. Instead:
*   They are quarantined in `sync_apply_deferred` with the reason code `sync_session_identity_invalid` [docs/codebase/sync-and-cloud.md:78-80]().
*   The chunk application continues and the replication cursor advances, preventing synchronization stalls [docs/codebase/sync-and-cloud.md:76-80]().
*   `engram doctor` reports these quarantined items as warnings, adhering to the rule of failing loudly without auto-fabricating sensitive identity data [docs/codebase/sync-and-cloud.md:84-90]().

Sources: [docs/codebase/sync-and-cloud.md:62-92](), [internal/sync/sync.go:70-72]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/doctor.go](cmd/engram/doctor.go)
- [cmd/engram/doctor_test.go](cmd/engram/doctor_test.go)
- [docs/DOCTOR.md](docs/DOCTOR.md)
- [internal/diagnostic/checks.go](internal/diagnostic/checks.go)
- [internal/diagnostic/diagnostic_test.go](internal/diagnostic/diagnostic_test.go)
- [internal/diagnostic/registry.go](internal/diagnostic/registry.go)
- [internal/diagnostic/repair.go](internal/diagnostic/repair.go)
- [internal/diagnostic/repair_test.go](internal/diagnostic/repair_test.go)
- [internal/store/diagnostic.go](internal/store/diagnostic.go)
- [internal/store/diagnostic_repair_test.go](internal/store/diagnostic_repair_test.go)
- [internal/store/legacy_null_project_test.go](internal/store/legacy_null_project_test.go)
- [internal/store/session_ownership_test.go](internal/store/session_ownership_test.go)

</details>



This page covers advanced Engram usage patterns and system behaviors that extend beyond basic installation and operation. Topics include privacy controls, strategies for preserving memory across agent compaction events, team collaboration workflows, configuration precedence, and the doctor diagnostic system.

---

## Privacy and Security

Engram implements defense-in-depth privacy controls across multiple layers: content redaction, strict file permissions, and robust cloud authentication.

### Content Redaction (`<private>` Tags)
Sensitive content wrapped in `<private>...</private>` tags is stripped at the store layer to prevent accidental persistence.
- **Store-Level Stripping**: The redaction logic is enforced by `AddObservation` and `AddPrompt`.
- **Scope Isolation**: Observations can be scoped to `project` (shared), `personal` (local only), or `global`.

### Cloud Security
The cloud runtime implements standard security protocols for self-hosted deployments:
- **JWT & Bcrypt**: Authentication uses HMAC-SHA256 JWT tokens, with passwords hashed via `bcrypt` [internal/store/store.go:147-180]().
- **API Key Management**: Supports hashed API keys for programmatic access.
- **Access Control**: Environment variables control project enrollment and access boundaries.

For details, see [Privacy and Security](#7.1).

**Sources**: [internal/store/store.go:147-180]()

---

## Compaction Survival Strategies

Agent compaction (context reset) occurs when conversation context exceeds token limits. Engram provides tools to ensure memory continuity across these resets.

### Mandatory Summarization
The Memory Protocol requires agents to call `mem_session_summary` before a session ends or context is cleared. This creates a high-level narrative anchor for future sessions.

### Context Injection
Agents use `mem_context` to pull recent session history back into their active window immediately after a compaction event. This implements a **Progressive Disclosure** pattern to optimize token usage.

For details, see [Compaction Survival Strategies](#7.2).

**Sources**: [cmd/engram/main.go:105-107]()

---

## Team Collaboration Workflows

Engram supports two distinct mechanisms for sharing memories across a team.

### Git-Based Sync (Local)
Memories are exported as compressed chunks into a `.engram/` directory. Team members share memories by committing these files to Git.
- **Implementation**: Managed via `engramsync.Syncer` which handles `Import()` and `Export()` operations [cmd/engram/main.go:120-126]().

### Cloud-Based Sync (Mutation Journal)
A more robust approach using an append-only mutation journal synced to a central Postgres instance.
- **Mutation Tracking**: Changes are logged in the `sync_mutations` table [internal/store/diagnostic.go:47-49]().
- **Lifecycle**: Managed by the `autosync.Manager` which handles the push/pull protocol [cmd/engram/main.go:127-137]().

### System Mapping: Sync Architecture
The following diagram bridges the logical sync flow to code entities.

Diagram: Sync Architecture Flow
```mermaid
graph TD
    subgraph "Local Store [internal/store/]"
        DB[("SQLite DB")]
        MutTable["sync_mutations Table [internal/store/diagnostic.go:47]"]
        StateTable["sync_state Table [internal/store/diagnostic_repair_test.go:168]"]
    end

    subgraph "Sync Logic [internal/cloud/autosync/]"
        Manager["autosync.Manager [cmd/engram/main.go:135-137]"]
        Syncer["engramsync.Syncer [cmd/engram/main.go:120]"]
    end

    DB -->|"Triggers"| MutTable
    Manager -->|"Status()"| StateTable
    Syncer -->|"Export()"| Chunks["Git Chunks (.engram/)"]
    Manager -->|"Transport"| Remote[("Cloud Postgres")]
```

For details, see [Team Collaboration Workflows](#7.3).

**Sources**: [cmd/engram/main.go:120-137](), [internal/store/diagnostic.go:47-52](), [internal/store/diagnostic_repair_test.go:168-172]()

---

## Configuration Precedence

Engram resolves settings using a hierarchical resolution strategy to ensure flexibility across environments.

### Resolution Hierarchy
1. **CLI Flags**: Highest priority (e.g., `engram serve --port`).
2. **Environment Variables**: System-level overrides like `ENGRAM_CLOUD_TOKEN`.
3. **Local Config**: `~/.engram/cloud.json` or `.engram/config.json` at the repo root.
4. **Defaults**: Hardcoded system fallbacks from `store.DefaultConfig()` [cmd/engram/main_test.go:29-37]().

For details, see [Configuration Precedence](#7.4).

**Sources**: [cmd/engram/main_test.go:29-37]()

---

## Doctor Diagnostic System

The `engram doctor` command and `mem_doctor` MCP tool provide automated operational diagnostics against local SQLite stores and generic MCP client registrations [docs/DOCTOR.md:3-76]().

### Check Registry
Diagnostics are structured around a registry of checks initialized by `diagnostic.DefaultRegistry()` [internal/diagnostic/registry.go:36-49](). Registered check codes include `session_project_directory_mismatch`, `manual_session_name_project_mismatch`, `invalid_session_identity`, `orphaned_observation_session`, `orphaned_pending_relations`, `unowned_session_project`, `ambiguous_active_runtime_sessions`, `sync_mutation_required_fields`, `sync_target_closed_space`, and `sqlite_lock_contention` [internal/diagnostic/checks.go:17-26]().

### Repair Modes & Safeguards
The system supports structured repair workflows via `engram doctor repair` with explicit modes:
- **Plan**: `RepairModePlan` identifies issues without writing changes [internal/diagnostic/repair.go:14]().
- **Dry-Run**: `RepairModeDryRun` simulates reclassifications and data adjustments [internal/diagnostic/repair.go:15]().
- **Apply**: `RepairModeApply` executes corrections, backing up SQLite databases with restricted permissions (`0600`/`0700`) prior to mutation [docs/DOCTOR.md:45-48](), [internal/diagnostic/repair.go:16]().
- **Alias Veto**: Repair planning inspects local `project_aliases` evidence to veto contradictory reclassifications [docs/DOCTOR.md:30-44]().

### System Mapping: Diagnostic Pipeline
This diagram shows how diagnostics flow from CLI/MCP interfaces through the validation runner to persistence layers.

Diagram: Diagnostic Pipeline Execution
```mermaid
graph LR
    subgraph "Interfaces"
        CLI["cmdDoctor [cmd/engram/doctor.go:16]"]
        MCP["mem_doctor Tool [docs/DOCTOR.md:24]"]
    end

    subgraph "Diagnostic Engine [internal/diagnostic/]"
        Runner["Runner.RunAll() [cmd/engram/main.go:76]"]
        Registry["DefaultRegistry() [internal/diagnostic/registry.go:36]"]
        Plan["BuildRepairPlan() [internal/diagnostic/repair.go:170]"]
    end

    subgraph "Persistence [internal/store/]"
        Store["Store.ListDiagnosticSessions() [internal/store/diagnostic.go:172]"]
        Repair["RepairPendingSessionProjects() [internal/diagnostic/repair.go:54]"]
    end

    CLI --> Runner
    MCP --> Runner
    Runner --> Registry
    Runner --> Store
    CLI --> Plan
    Plan --> Repair
```

For details, see [Doctor Diagnostic System](#7.5).

**Sources**: [docs/DOCTOR.md:3-76](), [cmd/engram/doctor.go:16-153](), [internal/diagnostic/checks.go:17-26](), [internal/diagnostic/registry.go:36-49](), [internal/diagnostic/repair.go:14-170](), [internal/store/diagnostic.go:172-172]()

---

# Page: Privacy and Security

# Privacy and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [SECURITY.md](SECURITY.md)
- [cmd/engram/obsidian_limit_preflight_test.go](cmd/engram/obsidian_limit_preflight_test.go)
- [cmd/engram/obsidian_limit_test.go](cmd/engram/obsidian_limit_test.go)
- [docs/beta/obsidian-brain.md](docs/beta/obsidian-brain.md)
- [internal/cloud/auth/auth.go](internal/cloud/auth/auth.go)
- [internal/cloud/auth/auth_test.go](internal/cloud/auth/auth_test.go)
- [internal/cloud/cloudserver/cloudserver.go](internal/cloud/cloudserver/cloudserver.go)
- [internal/cloud/cloudserver/cloudserver_test.go](internal/cloud/cloudserver/cloudserver_test.go)
- [internal/cloud/dashboard/dashboard.go](internal/cloud/dashboard/dashboard.go)
- [internal/cloud/dashboard/dashboard_test.go](internal/cloud/dashboard/dashboard_test.go)
- [internal/obsidian/exporter.go](internal/obsidian/exporter.go)
- [internal/obsidian/exporter_test.go](internal/obsidian/exporter_test.go)
- [internal/obsidian/scoped_topic_hubs_test.go](internal/obsidian/scoped_topic_hubs_test.go)
- [internal/obsidian/testhelpers_test.go](internal/obsidian/testhelpers_test.go)
- [plugin/obsidian/package-lock.json](plugin/obsidian/package-lock.json)
- [plugin/obsidian/package.json](plugin/obsidian/package.json)
- [plugin/obsidian/src/main.ts](plugin/obsidian/src/main.ts)
- [plugin/obsidian/src/sync.ts](plugin/obsidian/src/sync.ts)
- [plugin/obsidian/test/sync.test.mjs](plugin/obsidian/test/sync.test.mjs)

</details>



## Purpose and Scope

This page documents privacy and security behavior supported by the supplied code: cloud authentication and project authorization, dashboard request scoping, request-size limits, authentication auditing, and Obsidian export path and file handling. The available file excerpts do not establish the implementation of private-tag redaction, local database permissions, or request rate limiting; those behaviors are therefore not specified here. [internal/cloud/auth/auth.go:20-45](), [internal/cloud/cloudserver/cloudserver.go:72-125](), [internal/cloud/dashboard/dashboard.go:41-61](), [internal/obsidian/exporter.go:48-72](), [internal/obsidian/exporter.go:120-150]()

Sources: [internal/cloud/auth/auth.go:20-45](), [internal/cloud/cloudserver/cloudserver.go:72-125](), [internal/cloud/dashboard/dashboard.go:41-61](), [internal/obsidian/exporter.go:48-72](), [internal/obsidian/exporter.go:120-150]()

---

## Privacy Model and Evidence Boundaries

The available excerpts do not show a private-tag parser or a store-side stripping function. They therefore do not support claims about whether tagged text is redacted before persistence, indexing, export, or transmission. The Obsidian exporter is explicitly a store reader that writes Markdown files to a vault, so exported memory should be treated as a separate copy of stored data rather than as a privacy filter. [internal/obsidian/exporter.go:26-45](), [internal/obsidian/exporter.go:120-179]()

No rate-limiter implementation or rate-limit configuration is shown in the supplied cloud server, authentication, or dashboard excerpts. The request-size limits described below bound specific request bodies; they are not evidence of request-rate limiting. [internal/cloud/cloudserver/cloudserver.go:96-100](), [internal/cloud/cloudserver/cloudserver.go:180-185](), [internal/cloud/dashboard/dashboard.go:41-61]()

Sources: [internal/obsidian/exporter.go:26-45](), [internal/obsidian/exporter.go:120-179](), [internal/cloud/cloudserver/cloudserver.go:96-100](), [internal/cloud/cloudserver/cloudserver.go:180-185](), [internal/cloud/dashboard/dashboard.go:41-61]()

---

## Cloud Authentication and Project Authorization

### Bearer-token authentication

`auth.Service` holds the cloud store, configured bearer token, dashboard authentication tokens, project allowlist, and JWT secret. `NewService` rejects a JWT secret shorter than 32 bytes. The service exposes `SetBearerToken` for configuring the expected bearer token. [internal/cloud/auth/auth.go:20-45](), [internal/cloud/auth/auth.go:142-155]()

The authentication tests exercise acceptance and rejection cases for `Authorize`, including missing configuration, missing headers, invalid tokens, and `Bearer` schemes with varying capitalization. The supplied excerpt does not include the `Authorize` implementation itself, so its parsing and comparison details should not be inferred from those tests alone. [internal/cloud/auth/auth_test.go:27-61]()

### Project allowlists

`SetAllowedProjects` normalizes configured project names and stores them in an allowlist. A configured `*` switches the service to allow-all mode. `AuthorizeProject` requires a non-empty normalized project in allow-all mode; otherwise it checks the project against the allowlist through `authorizeProjectAgainstAllowlist`. The tests verify normalized matching, rejection of projects outside the allowlist, and that an authorization error does not disclose the allowlist contents. [internal/cloud/auth/auth.go:157-184](), [internal/cloud/auth/auth_test.go:63-87]()

`EnrolledProjects` returns the sorted authorized project list for mutation-pull filtering; it returns `nil` for wildcard access, which its comments specify means no project filter. The authentication tests check that configured projects are normalized, sorted, and deduplicated. [internal/cloud/auth/auth.go:186-201](), [internal/cloud/auth/auth_test.go:105-164]()

### Natural Language Space to Code Entity Space: Cloud authorization

This diagram maps request and access-control concepts to the corresponding cloud code entities. The supplied excerpts establish the authorization interfaces and service methods, but do not show the complete handler call flow. [internal/cloud/cloudserver/cloudserver.go:35-50](), [internal/cloud/auth/auth.go:25-45](), [internal/cloud/auth/auth.go:157-201]()

**Diagram: Cloud identity and project scope**

```mermaid
flowchart LR
    Caller["Cloud caller"]
    Header["Authorization bearer header"]
    Service["auth.Service"]
    Token["SetBearerToken"]
    Project["AuthorizeProject"]
    Allowlist["SetAllowedProjects"]
    Enrolled["EnrolledProjects"]
    ServerAuth["cloudserver.Authenticator"]
    ProjectAuth["cloudserver.ProjectAuthorizer"]
    PrincipalAuth["cloudserver.PrincipalProjectAuthorizer"]

    Caller --> Header
    Header --> ServerAuth
    ServerAuth --> Service
    Token --> Service
    ProjectAuth --> Project
    PrincipalAuth --> Project
    Project --> Allowlist
    Project --> Enrolled
```

Sources: [internal/cloud/cloudserver/cloudserver.go:35-50](), [internal/cloud/auth/auth.go:25-45](), [internal/cloud/auth/auth.go:142-201]()

---

## Dashboard Sessions and Request Scoping

`Service.MintDashboardSession` creates a signed dashboard-session token whose claims contain a token hash, issue time, and expiration time. The session lifetime is eight hours. `ParseDashboardSession` verifies the token signature and expiry, then matches the stored hash against the configured expected token or dashboard authentication tokens. The tests verify that the minted token is not the raw bearer token and does not reveal it. [internal/cloud/auth/auth.go:53-79](), [internal/cloud/auth/auth.go:81-127](), [internal/cloud/auth/auth_test.go:166-185]()

The dashboard mount configuration accepts session-validation and cookie callbacks, along with a `StoreForRequest` callback. `requireScopedSession` first requires a session, copies the handler state, then resolves a request-local store before invoking the next dashboard handler. If store resolution fails, it renders an error and returns without calling the handler. This keeps principal-scoped store data out of the shared handler configuration. [internal/cloud/dashboard/dashboard.go:41-61](), [internal/cloud/dashboard/dashboard.go:130-146]()

`cloudserver` provides `WithPrincipal` and `PrincipalFromContext` to attach and retrieve a cloud-auth principal in a request context. It also defines interfaces for principal resolution and principal-specific project authorization. [internal/cloud/cloudserver/cloudserver.go:35-60]()

Sources: [internal/cloud/auth/auth.go:53-127](), [internal/cloud/auth/auth_test.go:166-185](), [internal/cloud/dashboard/dashboard.go:41-61](), [internal/cloud/dashboard/dashboard.go:130-146](), [internal/cloud/cloudserver/cloudserver.go:35-60]()

### Natural Language Space to Code Entity Space: Dashboard isolation

**Diagram: Authenticated dashboard request**

```mermaid
flowchart TD
    Browser["Dashboard browser request"]
    Require["requireScopedSession"]
    Session["MountConfig.RequireSession"]
    Copy["scoped handler copy"]
    Resolve["MountConfig.StoreForRequest"]
    ScopedStore["scoped.cfg.Store"]
    Handler["dashboard handler"]
    Error["renderStoreError"]

    Browser --> Require
    Require --> Session
    Session --> Copy
    Copy --> Resolve
    Resolve -->|"success"| ScopedStore
    ScopedStore --> Handler
    Resolve -->|"failure"| Error
```

Sources: [internal/cloud/dashboard/dashboard.go:41-61](), [internal/cloud/dashboard/dashboard.go:130-146]()

---

## Request Limits and Authentication Auditing

The cloud server defines a default maximum push-body size of 8 MiB and a maximum dashboard-login body size of 16 KiB. `WithMaxPushBodyBytes` replaces the push-body limit only when given a positive value. These constants bound request payload sizes; the supplied excerpt does not show a request-rate limiter. [internal/cloud/cloudserver/cloudserver.go:96-100](), [internal/cloud/cloudserver/cloudserver.go:174-185]()

The server defines audit action, actor-source, and reason-code constants for rejected request authentication and project authorization. The comments state that rejected sync/admin request authentication is audited best-effort through `AdminIdentityStore`; audit insertion is bounded by a three-second timeout so a stalled audit write cannot delay the response indefinitely. [internal/cloud/cloudserver/cloudserver.go:103-125]()

The server exposes interfaces for request authentication, project authorization, principal resolution, and principal-specific project authorization. Its `CloudServer` stores these collaborators alongside the chunk store and request-body limit configuration. [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/cloudserver/cloudserver.go:72-89]()

Sources: [internal/cloud/cloudserver/cloudserver.go:28-50](), [internal/cloud/cloudserver/cloudserver.go:72-125](), [internal/cloud/cloudserver/cloudserver.go:174-185]()

---

## Secret Handling

`auth.Service` rejects a JWT secret shorter than 32 bytes at construction. Dashboard sessions are signed using HMAC-SHA256; the dashboard token hash is also derived using HMAC-SHA256 with a `dashboard:` prefix. The claims store the token hash rather than the bearer token itself. [internal/cloud/auth/auth.go:20-45](), [internal/cloud/auth/auth.go:53-79](), [internal/cloud/auth/auth.go:129-140]()

`ParseDashboardSession` uses `hmac.Equal` to compare the provided signature with the expected signature, and to compare a claim’s token hash with candidate configured-token hashes. It rejects malformed tokens, invalid signatures, missing token hashes, expired sessions, and sessions that do not match a configured token. [internal/cloud/auth/auth.go:81-127]()

The available excerpts do not show how JWT secrets, bearer tokens, or managed tokens are loaded from disk or environment variables. They also do not establish a secret-storage or rotation policy; operators should not infer one from the signing and validation code alone. [internal/cloud/auth/auth.go:25-45](), [internal/cloud/auth/auth.go:142-155]()

Sources: [internal/cloud/auth/auth.go:20-45](), [internal/cloud/auth/auth.go:53-79](), [internal/cloud/auth/auth.go:81-140](), [internal/cloud/auth/auth.go:142-155]()

---

## Local Files and Obsidian Export

### Export path handling

The Obsidian exporter sanitizes project and observation-type path components before using them in paths. `sanitizePathComponent` replaces path separators and `..` sequences, applies `filepath.Clean`, then reapplies separator replacement; an empty or dot result becomes `_`. [internal/obsidian/exporter.go:48-72]()

`Exporter.engramRoot` places generated content under `{vault}/engram`, and `stateFilePath` locates its sync-state file at `{vault}/engram/.engram-sync-state.json`. `Export` requires a vault path, creates the Engram namespace and hub directories, reads the export state, and fetches data through the read-only `StoreReader` interface. [internal/obsidian/exporter.go:26-45](), [internal/obsidian/exporter.go:85-93](), [internal/obsidian/exporter.go:120-179]()

### File permissions

The exporter creates its namespace and hub directories using mode `0755`. This is the mode requested by `os.MkdirAll`; effective permissions may also be affected by the operating system’s umask. The supplied exporter excerpt does not establish permissions for the local SQLite database or its parent data directory. [internal/obsidian/exporter.go:140-150]()

The available file excerpts do not support a claim that local Engram storage is restricted to the current user. For local privacy, treat both the database and any exported vault as data locations whose effective access depends on their filesystem permissions and environment. [internal/obsidian/exporter.go:140-150]()

Sources: [internal/obsidian/exporter.go:26-45](), [internal/obsidian/exporter.go:48-72](), [internal/obsidian/exporter.go:85-93](), [internal/obsidian/exporter.go:120-179](), [internal/obsidian/exporter.go:140-150]()

---

## Natural Language Space to Code Entity Space: Export boundaries

**Diagram: Memory export path and filesystem boundary**

```mermaid
flowchart LR
    Memory["Stored memory"]
    Reader["StoreReader.Export"]
    Exporter["Exporter.Export"]
    Filter["matchesFilters"]
    Root["Exporter.engramRoot"]
    State["Exporter.stateFilePath"]
    Sanitize["sanitizePathComponent"]
    Vault["vault/engram filesystem"]

    Memory --> Reader
    Reader --> Exporter
    Exporter --> Filter
    Filter --> Sanitize
    Sanitize --> Root
    Root --> Vault
    Exporter --> State
    State --> Vault
```

Sources: [internal/obsidian/exporter.go:26-45](), [internal/obsidian/exporter.go:48-72](), [internal/obsidian/exporter.go:85-117](), [internal/obsidian/exporter.go:120-179]()

---

## Operational Security Summary

| Area | Behavior supported by the supplied excerpts |
|---|---|
| JWT secret | `NewService` rejects secrets shorter than 32 bytes. [internal/cloud/auth/auth.go:20-45]() |
| Dashboard session | Signed session carries a token hash and expires after eight hours. [internal/cloud/auth/auth.go:53-79]() |
| Dashboard scoping | Authenticated handlers can resolve a request-local store; failures return before the handler executes. [internal/cloud/dashboard/dashboard.go:130-146]() |
| Project authorization | Configured project names are normalized and checked against an allowlist, with `*` enabling wildcard access. [internal/cloud/auth/auth.go:157-184]() |
| Push body size | Default limit is 8 MiB; a positive option value can override it. [internal/cloud/cloudserver/cloudserver.go:96-100](), [internal/cloud/cloudserver/cloudserver.go:180-185]() |
| Dashboard login body size | The declared maximum is 16 KiB. [internal/cloud/cloudserver/cloudserver.go:96-100]() |
| Auth failure audit | Rejected request authentication and authorization have audit vocabulary and a bounded best-effort insert timeout. [internal/cloud/cloudserver/cloudserver.go:103-125]() |
| Obsidian export paths | Project/type path components are sanitized, and generated files live under `{vault}/engram`. [internal/obsidian/exporter.go:48-72](), [internal/obsidian/exporter.go:85-93]() |
| Directory mode | Export directories are created with requested mode `0755`. [internal/obsidian/exporter.go:140-150]() |
| Private tags, local DB permissions, rate limiting | Not established by the supplied excerpts. [internal/cloud/cloudserver/cloudserver.go:96-100](), [internal/obsidian/exporter.go:140-150]() |

Sources: [internal/cloud/auth/auth.go:20-45](), [internal/cloud/auth/auth.go:53-79](), [internal/cloud/auth/auth.go:157-184](), [internal/cloud/cloudserver/cloudserver.go:96-125](), [internal/cloud/cloudserver/cloudserver.go:180-185](), [internal/cloud/dashboard/dashboard.go:130-146](), [internal/obsidian/exporter.go:48-93](), [internal/obsidian/exporter.go:140-150]()

---

# Page: Compaction Survival Strategies

# Compaction Survival Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [plugin/canonical_project_resolution_test.go](plugin/canonical_project_resolution_test.go)
- [plugin/claude-code/.claude-plugin/plugin.json](plugin/claude-code/.claude-plugin/plugin.json)
- [plugin/claude-code/hooks/hooks.json](plugin/claude-code/hooks/hooks.json)
- [plugin/claude-code/scripts/_helpers.sh](plugin/claude-code/scripts/_helpers.sh)
- [plugin/claude-code/scripts/post-compaction.sh](plugin/claude-code/scripts/post-compaction.sh)
- [plugin/claude-code/scripts/session-start.sh](plugin/claude-code/scripts/session-start.sh)
- [plugin/claude-code/scripts/subagent-stop.sh](plugin/claude-code/scripts/subagent-stop.sh)
- [plugin/claude-code/scripts/user-prompt-submit.ps1](plugin/claude-code/scripts/user-prompt-submit.ps1)
- [plugin/claude-code/scripts/user-prompt-submit.sh](plugin/claude-code/scripts/user-prompt-submit.sh)
- [plugin/claude-code/skills/memory/SKILL.md](plugin/claude-code/skills/memory/SKILL.md)
- [plugin/claude_code_hook_behavior_test.go](plugin/claude_code_hook_behavior_test.go)
- [plugin/claude_code_hook_enforcement_test.go](plugin/claude_code_hook_enforcement_test.go)
- [plugin/claude_code_windows_user_prompt_test.go](plugin/claude_code_windows_user_prompt_test.go)
- [plugin/pi/README.md](plugin/pi/README.md)
- [plugin/pi/index.ts](plugin/pi/index.ts)
- [plugin/pi/test/index-source.test.mjs](plugin/pi/test/index-source.test.mjs)
- [plugin/pi/test/native-tool-contract.test.mjs](plugin/pi/test/native-tool-contract.test.mjs)
- [plugin/pi/test/startup-lifecycle.test.mjs](plugin/pi/test/startup-lifecycle.test.mjs)

</details>



## Purpose and Scope

This page describes how Engram helps agents preserve useful memory across context compaction: Claude Code’s post-compaction recovery instructions, context injected by its hooks, and the memory tools exposed by the Pi adapter. It focuses on the supplied Claude Code and Pi integration files; it does not assume that every adapter has the same compaction lifecycle. [plugin/claude-code/scripts/post-compaction.sh:1-6](), [plugin/pi/index.ts:15-16](), [plugin/pi/index.ts:88-100]()

**Sources:** [plugin/claude-code/scripts/post-compaction.sh:1-6](), [plugin/pi/index.ts:15-16](), [plugin/pi/index.ts:88-100]()

---

## The Compaction Problem

Compaction recovery must address two distinct needs: preserve information from work immediately before compaction, and restore enough relevant context for the agent to continue. Claude Code’s `compact` SessionStart hook runs `post-compaction.sh`; that script tells the agent to save the compacted summary with `mem_session_summary`, then retrieve context with `mem_context`. [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

The script also fetches project context before emitting its recovery instructions. That injected context is bounded: the request uses compact rendering, a pinned-item limit of 20, and a maximum of 16,384 bytes. [plugin/claude-code/scripts/post-compaction.sh:24-31]()

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:24-31](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

### Compaction Flow from Conversation to Code

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Work["Work before compaction"]
        Summary["Compacted summary"]
        Continuation["Continue the user's task"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HookConfig["plugin/claude-code/hooks/hooks.json"]
        PostCompaction["post-compaction.sh"]
        SessionSummary["mem_session_summary"]
        ContextTool["mem_context"]
        SearchTool["mem_search"]
    end

    HookConfig -->|"compact matcher"| PostCompaction
    PostCompaction -->|"instructs agent to persist"| SessionSummary
    PostCompaction -->|"injects project context"| Summary
    Summary -->|"summary content"| SessionSummary
    SessionSummary --> ContextTool
    ContextTool -->|"additional topic detail if needed"| SearchTool
    SearchTool --> Continuation
```

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:99-119]()

---

## Three-Layer Defense Architecture

The integrations shown here use several complementary mechanisms. Claude Code injects context on session start and after compaction, provides a first-message tool-loading instruction, and emits explicit recovery steps after compaction. These are related but distinct paths: the first-message bootstrap is not the post-compaction recovery sequence. [plugin/claude-code/scripts/session-start.sh:135-146](), [plugin/claude-code/scripts/user-prompt-submit.sh:74-87](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

| Layer | Mechanism | Implementation | Effect |
|---|---|---|---|
| Context injection | `/context` request | `session-start.sh` and `post-compaction.sh` | Supplies bounded project context to Claude Code. [plugin/claude-code/scripts/session-start.sh:135-146](), [plugin/claude-code/scripts/post-compaction.sh:24-31]() |
| Post-compaction recovery | Ordered recovery instructions | `post-compaction.sh` | Directs the agent to save the compacted summary, retrieve context, search for detail if needed, then continue. [plugin/claude-code/scripts/post-compaction.sh:99-114]() |
| Tool-loading bootstrap | `ToolSearch` additional context | `user-prompt-submit.sh` | On the first message, instructs Claude Code to load Engram tools; the injected text says to use existing session context and call `mem_context` only if it is absent or unhelpful. [plugin/claude-code/scripts/user-prompt-submit.sh:74-87]() |

### Context Injection

On session start, `session-start.sh` resolves a project, registers the Claude session, and requests `/context` for that project. The request uses compact rendering, `pinned=20`, and `max_bytes=16384`; the returned `.context` is retained for injection. [plugin/claude-code/scripts/session-start.sh:45-49](), [plugin/claude-code/scripts/session-start.sh:135-146]()

After compaction, `post-compaction.sh` performs a similar context request. It emits the fetched context when nonempty, in addition to its recovery instructions. [plugin/claude-code/scripts/post-compaction.sh:24-31](), [plugin/claude-code/scripts/post-compaction.sh:116-119]()

### First-Message Tool Loading

The `user-prompt-submit.sh` hook emits a `ToolSearch` instruction through `hookSpecificOutput.additionalContext`. Its instructions specify that the first action should load the listed Engram tools, and that previously injected SessionStart context should be used rather than redundantly calling `mem_context` when that context is already useful. [plugin/claude-code/scripts/user-prompt-submit.sh:74-87]()

This bootstrap is distinct from the post-compaction hook: it handles first-message tool availability, while `post-compaction.sh` supplies a compaction-specific recovery contract. [plugin/claude-code/scripts/user-prompt-submit.sh:74-87](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

**Sources:** [plugin/claude-code/scripts/session-start.sh:45-49](), [plugin/claude-code/scripts/session-start.sh:135-146](), [plugin/claude-code/scripts/post-compaction.sh:24-31](), [plugin/claude-code/scripts/post-compaction.sh:99-119](), [plugin/claude-code/scripts/user-prompt-submit.sh:74-87]()

---

## Post-Compaction Recovery Protocol

The Claude Code post-compaction hook emits four ordered steps. The first three are memory operations; the fourth is the instruction to resume the user’s task. The recovery lead-in and numbered steps are unconditional, even when the static protocol prose is omitted in slim mode. [plugin/claude-code/scripts/post-compaction.sh:33-46](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

1. **Persist the compacted summary.** Call `mem_session_summary` with the compacted summary content and the resolved project. [plugin/claude-code/scripts/post-compaction.sh:102-105]()
2. **Restore recent context.** Call `mem_context` for that project and review the returned context. [plugin/claude-code/scripts/post-compaction.sh:106-107]()
3. **Retrieve more detail when needed.** Use `mem_search` with relevant keywords for a specific topic. [plugin/claude-code/scripts/post-compaction.sh:108-110]()
4. **Resume work.** Continue only after the preceding recovery steps. [plugin/claude-code/scripts/post-compaction.sh:111-114]()

The hook first registers or resumes the Claude session. Its comments explain that Claude retains the session ID across compaction, and that allowing resume lets the server register a live continuation if the original session has ended. [plugin/claude-code/scripts/post-compaction.sh:17-22]()

### Post-Compaction Recovery Sequence

```mermaid
sequenceDiagram
    participant Claude as "Claude Code"
    participant Hooks as "hooks.json"
    participant Script as "post-compaction.sh"
    participant Server as "Engram HTTP server"
    participant Tools as "mem_session_summary / mem_context / mem_search"

    Claude->>Hooks: "SessionStart matcher compact"
    Hooks->>Script: "Run post-compaction.sh"
    Script->>Script: "Read session_id and cwd"
    Script->>Script: "Resolve project and register/resume session"
    Script->>Server: "GET /context?project=...&compact=1&pinned=20&max_bytes=16384"
    Server-->>Script: "Context response"
    Script-->>Claude: "Recovery instructions and available context"
    Claude->>Tools: "mem_session_summary using compacted summary"
    Claude->>Tools: "mem_context for project"
    Claude->>Tools: "mem_search when more detail is needed"
    Claude->>Claude: "Continue user task"
```

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:11-31](), [plugin/claude-code/scripts/post-compaction.sh:99-119]()

---

## Implementation Details

### Claude Code: `post-compaction.sh`

The `compact` SessionStart hook invokes `post-compaction.sh`. The script reads `session_id` and `cwd` from hook input, resolves the project, and calls `engram_register_claude_session` before fetching context. [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:11-22]()

The context request is made only when project resolution returns a nonempty project. The script then emits its recovery instructions, followed by the context if the response was nonempty. [plugin/claude-code/scripts/post-compaction.sh:24-31](), [plugin/claude-code/scripts/post-compaction.sh:99-119]()

The script asks for `protocol-mode claude-code`; anything other than `slim` defaults to `full`. In slim mode, the static protocol prose is omitted, but the compaction recovery lead-in and numbered recovery steps remain unconditional. [plugin/claude-code/scripts/post-compaction.sh:33-47](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

### Claude Code: Session-Start Context

`session-start.sh` resolves and registers the session, then requests project context using the same compact response settings as the post-compaction hook. It injects the Memory Protocol and context through hook output for Claude Code. [plugin/claude-code/scripts/session-start.sh:45-49](), [plugin/claude-code/scripts/session-start.sh:135-146](), [plugin/claude-code/scripts/session-start.sh:158-163]()

### Pi Agent: Memory Tools and Recovery Helpers

The Pi adapter imports `ArchiveOutcome`, `buildRecoveryNotice`, and `extractCompactedSummary` from `compaction-recovery.js`. It also includes `mem_session_summary` and `mem_context` in its registered Engram tool-name list. These references establish the recovery-related components available in the adapter; the supplied source excerpt does not show the event-handler flow that invokes the imported helpers. [plugin/pi/index.ts:15-16](), [plugin/pi/index.ts:88-100]()

The adapter’s injected `MEMORY_INSTRUCTIONS` describes Engram as persistent across sessions and compactions and says the agent must follow the memory protocol. [plugin/pi/index.ts:131-141]()

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:11-47](), [plugin/claude-code/scripts/post-compaction.sh:99-119](), [plugin/claude-code/scripts/session-start.sh:45-49](), [plugin/claude-code/scripts/session-start.sh:135-163](), [plugin/pi/index.ts:15-16](), [plugin/pi/index.ts:88-100](), [plugin/pi/index.ts:131-141]()

---

## Natural-Language Recovery and Code Entities

This mapping connects the recovery concepts presented to the agent with the hook and tool names that implement the Claude Code path. The post-compaction hook explicitly names the summary, context, and search steps; the hook configuration binds the `compact` event to the script. [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CompactEvent["Compaction event"]
        SaveSummary["Save compacted summary"]
        RestoreContext["Recover recent history"]
        FindDetail["Search for topic detail"]
        Resume["Continue user task"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HookMatcher["hooks.json compact matcher"]
        Script["post-compaction.sh"]
        SummaryTool["mem_session_summary"]
        ContextTool["mem_context"]
        SearchTool["mem_search"]
    end

    CompactEvent --> HookMatcher
    HookMatcher --> Script
    Script --> SaveSummary
    SaveSummary --> SummaryTool
    RestoreContext --> ContextTool
    FindDetail --> SearchTool
    SummaryTool --> RestoreContext
    ContextTool --> FindDetail
    FindDetail --> Resume
```

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:99-114]()

---

## Strategy Comparison

The supplied files show concrete compaction recovery behavior for Claude Code and recovery-related imports and tool names in Pi. They do not provide enough implementation detail to claim that Pi invokes those helpers on a particular event, or to compare OpenCode’s compaction behavior. [plugin/claude-code/scripts/post-compaction.sh:99-119](), [plugin/pi/index.ts:15-16](), [plugin/pi/index.ts:88-100]()

| Capability | Claude Code | Pi adapter |
|---|---|---|
| Compaction-related implementation | `compact` SessionStart hook runs `post-compaction.sh`. [plugin/claude-code/hooks/hooks.json:41-50]() | Imports `buildRecoveryNotice` and `extractCompactedSummary` from `compaction-recovery.js`; invocation details are not shown in the supplied excerpt. [plugin/pi/index.ts:15-16]() |
| Summary persistence tool | Recovery instructions require `mem_session_summary`. [plugin/claude-code/scripts/post-compaction.sh:102-105]() | `mem_session_summary` is included in `ENGRAM_TOOLS`. [plugin/pi/index.ts:88-100]() |
| Context recovery tool | Recovery instructions require `mem_context`; the hook also injects fetched project context when available. [plugin/claude-code/scripts/post-compaction.sh:106-107](), [plugin/claude-code/scripts/post-compaction.sh:116-119]() | `mem_context` is included in `ENGRAM_TOOLS`. [plugin/pi/index.ts:96-100]() |
| Additional detail | `mem_search` is the instructed follow-up for topic detail. [plugin/claude-code/scripts/post-compaction.sh:108-110]() | The supplied excerpt lists `mem_search`, but does not show compaction-specific search behavior. [plugin/pi/index.ts:88-100]() |

**Sources:** [plugin/claude-code/hooks/hooks.json:41-50](), [plugin/claude-code/scripts/post-compaction.sh:99-119](), [plugin/pi/index.ts:15-16](), [plugin/pi/index.ts:88-100]()

---

# Page: Team Collaboration Workflows

# Team Collaboration Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cloud-image.yml](.github/workflows/cloud-image.yml)
- [docs/codebase/sync-and-cloud.md](docs/codebase/sync-and-cloud.md)
- [docs/engram-cloud/README.md](docs/engram-cloud/README.md)
- [docs/engram-cloud/docker-compose.ghcr.yml](docs/engram-cloud/docker-compose.ghcr.yml)
- [docs/engram-cloud/production-checklist.md](docs/engram-cloud/production-checklist.md)
- [docs/engram-cloud/quickstart.md](docs/engram-cloud/quickstart.md)
- [internal/cloud/chunkcodec/envelope.go](internal/cloud/chunkcodec/envelope.go)
- [internal/cloud/chunkcodec/envelope_test.go](internal/cloud/chunkcodec/envelope_test.go)
- [internal/cloud/cloudserver/push_gzip_content_type_test.go](internal/cloud/cloudserver/push_gzip_content_type_test.go)
- [internal/sync/git_export_content.go](internal/sync/git_export_content.go)
- [internal/sync/git_export_content_test.go](internal/sync/git_export_content_test.go)
- [internal/sync/local_edit_export_test.go](internal/sync/local_edit_export_test.go)
- [internal/sync/sync.go](internal/sync/sync.go)
- [internal/sync/sync_test.go](internal/sync/sync_test.go)

</details>



## Purpose and scope

This page compares Engram’s Git-friendly chunk sync with its opt-in, project-scoped cloud sync. It describes their data flow, trade-offs, and a hybrid workflow. Both mechanisms replicate memory while local SQLite remains authoritative; cloud sync is optional rather than a replacement for local storage. [docs/codebase/sync-and-cloud.md:5-12]()

**Sources:** [docs/codebase/sync-and-cloud.md:5-12]()

## Git-Based Sync

Git-based sync exports memory from local SQLite to `.engram/manifest.json` and compressed chunk files under `.engram/chunks/`. Teams share these artifacts through their project’s Git repository; each machine imports chunks into its own local store. The documented sync directory also includes `engram.db`, identified as the local working database and gitignored. [internal/sync/sync.go:1-20]()

**Sources:** [internal/sync/sync.go:1-20]()

### Architecture

The `sync` package describes its format as compressed JSONL chunks indexed by a manifest. The package exposes `Manifest`, `ChunkEntry`, and `ChunkData` types; the available definitions identify chunk contents as sessions, observations, prompts, and optional mutations. The package also defines store adapters for exporting data and applying pulled chunks. [internal/sync/sync.go:41-72] [internal/sync/sync.go:80-109]()

**Diagram: From a developer’s local memory to Git artifacts**

```mermaid
flowchart LR
    LocalA["Developer A: local SQLite store"] -->|"export"| SyncA["internal/sync"]
    SyncA -->|"write compressed chunks"| ChunkFiles[".engram/chunks/*.jsonl.gz"]
    SyncA -->|"write index"| Manifest[".engram/manifest.json"]
    ChunkFiles -->|"commit and share"| Git["Git repository"]
    Manifest -->|"commit and share"| Git
    Git -->|"pull artifacts"| LocalFilesB["Developer B: .engram/"]
    LocalFilesB -->|"import chunks"| LocalB["Developer B: local SQLite store"]
```

**Sources:** [internal/sync/sync.go:1-20] [internal/sync/sync.go:41-72] [internal/sync/sync.go:80-109]()

**Diagram: Translating “share project memories” into sync package entities**

```mermaid
flowchart LR
    Intent["Natural language: share project memories"] -->|"exported representation"| ChunkData["ChunkData"]
    ChunkData --> Sessions["Sessions: []store.Session"]
    ChunkData --> Observations["Observations: []store.Observation"]
    ChunkData --> Prompts["Prompts: []store.Prompt"]
    ChunkData --> Mutations["Mutations: []store.SyncMutation"]
    Intent2["Natural language: index shared chunks"] -->|"manifest entry"| Manifest["Manifest"]
    Manifest --> Entry["ChunkEntry"]
    Entry --> ChunkID["ID"]
    Entry --> Creator["CreatedBy"]
    Entry --> Counts["Sessions, Memories, Prompts"]
```

**Sources:** [internal/sync/sync.go:80-109]()

### Chunk format and manifest

A `Manifest` contains a version and a list of `ChunkEntry` values. Each entry records a chunk ID, creator, creation time, and session, memory, and prompt counts. `ChunkData` represents chunk content; its JSON fields include sessions, observations, prompts, optional sync mutations, and optional Git-only `ReviewClears` receipts. [internal/sync/sync.go:80-109]()

Chunks are gzip-compressed JSONL artifacts. The package documentation says each sync creates a new chunk rather than modifying an old one, and describes the manifest as the small index Git needs to diff and merge. This append-style design reduces the chance that two developers edit the same memory file, though Git can still encounter conflicts when merging manifest changes. [internal/sync/sync.go:1-19] [internal/sync/sync.go:80-87]()

For project-scoped Git chunks, the sync guide says sessions, observations, and non-orphaned memory relations are included. Relation rows travel as `relation` sync mutations so imports can use the relation apply path. Prompts are excluded by default; sharing them requires `engram sync --include-prompts`, implemented through `ExportWithOptions` and `GitExportOptions{IncludePrompts: true}`. [docs/codebase/sync-and-cloud.md:27-33]()

**Sources:** [internal/sync/sync.go:1-19] [internal/sync/sync.go:80-109] [docs/codebase/sync-and-cloud.md:27-33]()

### Workflow and data-handling notes

The sync guide identifies export/import to `.engram/manifest.json` and `.engram/chunks/*.jsonl.gz` as the Git-sync mechanism. The chunk package defines result types for sync and import, including counts of exported or imported sessions, observations, prompts, mutations, and skipped chunks. [docs/codebase/sync-and-cloud.md:7-12] [internal/sync/sync.go:142-167]()

| Concern | Git-based behavior |
|---|---|
| Shared artifacts | `.engram/manifest.json` and `.engram/chunks/*.jsonl.gz`. [internal/sync/sync.go:11-19]() |
| Chunk changes | New chunks are created instead of modifying old ones. [internal/sync/sync.go:3-9]() |
| Repeat imports | Chunk IDs track what has already been imported. [internal/sync/sync.go:6-9]() |
| Prompt sharing | Prompts are excluded by default; opt in with `engram sync --include-prompts`. [docs/codebase/sync-and-cloud.md:31-33]() |
| Sensitive content | Git chunks are not a redaction mechanism; inspect them before committing. [docs/codebase/sync-and-cloud.md:39-39]() |

The Git sync guide warns that observations and other shared fields may contain sensitive data, and that excluding prompts now does not remove content already retained in Git history. Review the resulting artifacts and repository history as part of the team’s sharing policy. [docs/codebase/sync-and-cloud.md:39-39]()

**Sources:** [internal/sync/sync.go:3-19] [internal/sync/sync.go:142-167] [docs/codebase/sync-and-cloud.md:7-12] [docs/codebase/sync-and-cloud.md:31-39]()

## Cloud-Based Sync

Cloud sync is an opt-in alternative to sharing chunk files through Git. A client syncs an explicit project with `engram sync --cloud --project <name>`; the documented flow connects local SQLite to `internal/cloud/remote`, then uses HTTP `/sync/*` endpoints with `internal/cloud/cloudserver` and `internal/cloud/cloudstore` backed by PostgreSQL. [docs/codebase/sync-and-cloud.md:7-25] [docs/engram-cloud/README.md:54-65]()

Cloud sync and Git sync are distinct mechanisms: Git sync exchanges chunk files, while cloud sync pushes and pulls against a cloud runtime. The cloud runtime is self-hosted and optional; it provides project-scoped replication and browser visibility without replacing local SQLite. [docs/codebase/sync-and-cloud.md:9-12] [docs/engram-cloud/README.md:54-65]()

**Diagram: From “replicate an enrolled project” to named cloud components**

```mermaid
flowchart LR
    Intent["Natural language: replicate one explicit project"] -->|"engram sync --cloud --project"| CLI["engram sync"]
    CLI -->|"local memory source"| SQLite["Local SQLite"]
    CLI -->|"client transport"| Remote["internal/cloud/remote"]
    Remote -->|"HTTP /sync/*"| Server["internal/cloud/cloudserver"]
    Server -->|"cloud storage"| CloudStore["internal/cloud/cloudstore"]
    CloudStore -->|"persistent backend"| Postgres["PostgreSQL"]
```

**Sources:** [docs/codebase/sync-and-cloud.md:14-25] [docs/engram-cloud/README.md:54-65]()

### Cloud push, pull, and background coordination

The cloud sync guide describes `internal/cloud/autosync` as coordination for long-lived processes. Its responsibilities include a SQLite lease to avoid duplicate workers, pending mutation push, cursor-based pull, deferred replay, backoff with jitter, and a degraded state with a reason code and message. The stated operational rule is that blocked sync should fail visibly rather than silently dropping data. [docs/codebase/sync-and-cloud.md:49-60]()

Cloud sync pushes and pulls through the cloud runtime’s `/sync/*` surface. The cloud README names `GET /sync/pull` and `POST /sync/push` as cloud-runtime endpoints. The sync guide also says cloud exports split pending mutation replay into deterministic, dependency-complete chunks of at most 4 MiB, acknowledging each chunk’s mutation sequences only after a successful push so an interrupted sync can resume at unacknowledged work. [docs/engram-cloud/README.md:69-78] [docs/codebase/sync-and-cloud.md:41-41]()

**Diagram: “Keep enrolled-project replicas progressing” in autosync terms**

```mermaid
flowchart LR
    Store["Local SQLite"] -->|"pending mutations"| Manager["internal/cloud/autosync"]
    Manager -->|"push"| Remote["internal/cloud/remote"]
    Remote -->|"HTTP /sync/push"| Runtime["engram cloud serve"]
    Runtime -->|"persist cloud state"| Postgres["PostgreSQL"]
    Runtime -->|"HTTP /sync/pull"| Remote
    Remote -->|"pulled changes"| Manager
    Manager -->|"apply or defer"| Store
    Manager -->|"lease, backoff, degraded reason"| Status["Sync status and diagnostics"]
```

**Sources:** [docs/codebase/sync-and-cloud.md:14-25] [docs/codebase/sync-and-cloud.md:41-60] [docs/engram-cloud/README.md:69-78]()

### Cloud scope and guardrails

Cloud sync is tied to an explicit project, rather than an implicit “sync everything” mode. The cloud quickstart illustrates configuring a server, enrolling a project, then syncing with `--cloud --project`. [docs/engram-cloud/README.md:54-65] [docs/engram-cloud/quickstart.md:24-40]()

The sync guide documents an important identity edge case: pulled mutations with blank session identities are quarantined in `sync_apply_deferred` with reason code `sync_session_identity_invalid`; the rest of the chunk can apply and the cursor can advance. `engram doctor --check invalid_session_identity` reports quarantined pulled identities, and `engram conflicts deferred` lists the raw deferred row. [docs/codebase/sync-and-cloud.md:62-90]()

Cloud sync has a configurable maximum push size; the documented default is 8 MiB. The sync guide describes cloud client chunks of up to 4 MiB, allowing room within that server limit. [docs/codebase/sync-and-cloud.md:41-41] [docs/engram-cloud/quickstart.md:121-132]()

**Sources:** [docs/engram-cloud/README.md:54-65] [docs/engram-cloud/quickstart.md:24-40] [docs/engram-cloud/quickstart.md:121-132] [docs/codebase/sync-and-cloud.md:41-41] [docs/codebase/sync-and-cloud.md:62-90]()

## Comparison: Git vs. Cloud

| Dimension | Git-based sync | Cloud-based sync |
|---|---|---|
| Shared medium | Git-tracked manifest and compressed chunk files. [internal/sync/sync.go:11-19]() | Cloud runtime HTTP endpoints and cloud storage. [docs/codebase/sync-and-cloud.md:14-25]() |
| Sync representation | Chunk-based export/import. [docs/codebase/sync-and-cloud.md:7-12]() | Mutation-based replication coordinated by autosync. [docs/codebase/sync-and-cloud.md:49-60]() |
| Collaboration cadence | Developers share artifacts through repository operations. [internal/sync/sync.go:1-19]() | Explicit project sync, with background coordination available in long-lived processes. [docs/engram-cloud/README.md:54-65]() [docs/codebase/sync-and-cloud.md:49-60]() |
| Offline operation | Local files can be committed and imported through Git; the format supports multiple developers creating independent chunks. [internal/sync/sync.go:3-9]() | Cloud replication requires the configured cloud runtime and is opt-in. [docs/codebase/sync-and-cloud.md:14-25]() [docs/engram-cloud/README.md:61-65]() |
| Local authority | Local SQLite is the source of the exported chunks. [docs/codebase/sync-and-cloud.md:5-12]() | Local SQLite remains authoritative; cloud is replication and visibility. [docs/engram-cloud/README.md:5-7]() |
| Prompt handling | Git excludes prompts by default; sharing prompts requires explicit opt-in. [docs/codebase/sync-and-cloud.md:31-33]() | The Git-specific prompt exclusion does not define cloud replication behavior. [docs/codebase/sync-and-cloud.md:33-33]() |
| Operational visibility | Git artifacts are inspected through the repository and manifest. [internal/sync/sync.go:80-99]() | Cloud provides sync status and a browser dashboard. [docs/engram-cloud/README.md:54-59]() |

Git sync favors repository review, offline exchange, and a history of immutable chunk artifacts. Cloud sync favors project-scoped replication through a shared service and background coordination. These are architectural trade-offs; the available documentation does not claim that one is universally superior. [internal/sync/sync.go:3-19] [docs/codebase/sync-and-cloud.md:49-60] [docs/engram-cloud/README.md:54-65]()

**Sources:** [internal/sync/sync.go:3-19] [internal/sync/sync.go:80-99] [docs/codebase/sync-and-cloud.md:5-12] [docs/codebase/sync-and-cloud.md:14-25] [docs/codebase/sync-and-cloud.md:31-33] [docs/codebase/sync-and-cloud.md:49-60] [docs/engram-cloud/README.md:5-7] [docs/engram-cloud/README.md:54-65]()

## Hybrid Approaches

Git and cloud sync are separate paths from local SQLite: Git sync exports chunks to `.engram/`, while cloud sync uses an explicit project and the cloud runtime. A team can use Git artifacts for repository-visible sharing and cloud replication for projects that need a shared service, while keeping local SQLite authoritative. Treat this as a deliberate workflow choice: the documentation describes each path separately and does not define an automatic bridge or conversion between them. [docs/codebase/sync-and-cloud.md:5-25] [docs/engram-cloud/README.md:5-7]()

**Diagram: A hybrid team workflow with local SQLite as the common source**

```mermaid
flowchart TB
    Local["Local SQLite: authoritative memory"] -->|"Git export"| GitArtifacts[".engram/manifest.json and chunks"]
    GitArtifacts -->|"commit, review, pull"| TeamRepo["Team Git repository"]
    Local -->|"explicit project sync"| CloudPath["engram sync --cloud --project"]
    CloudPath -->|"HTTP /sync/*"| CloudRuntime["engram cloud serve"]
    CloudRuntime --> CloudDB["internal/cloud/cloudstore: PostgreSQL"]
    TeamRepo -->|"repository collaboration"| Team["Developers"]
    CloudDB -->|"project-scoped replication and visibility"| Team
```

**Sources:** [docs/codebase/sync-and-cloud.md:5-25] [docs/engram-cloud/README.md:5-7] [docs/engram-cloud/README.md:54-65]()

### Choosing a workflow

| Team requirement | Suitable path | Reason |
|---|---|---|
| Share memory artifacts through normal Git review | Git-based sync | The manifest and chunk files live under `.engram/` and are designed for Git sharing. [internal/sync/sync.go:11-19]() |
| Share project memory through a service | Cloud-based sync | Cloud replication is project-scoped and uses an explicit cloud endpoint. [docs/engram-cloud/README.md:54-65]() |
| Keep a local-first system | Either | Local SQLite remains authoritative in both documented sync designs. [docs/codebase/sync-and-cloud.md:5-12]() [docs/engram-cloud/README.md:5-7]() |
| Share prompts via Git | Git-based sync with opt-in | Git prompts are excluded unless `--include-prompts` is specified. [docs/codebase/sync-and-cloud.md:31-33]() |
| Operate background sync workers | Cloud-based sync | `internal/cloud/autosync` coordinates leases, push/pull, deferred replay, and backoff in long-lived processes. [docs/codebase/sync-and-cloud.md:49-60]() |

### Safe rollout and maintenance

For a new cloud setup, the documented quickstart sequence is: start the cloud runtime, configure the CLI server, enroll one explicit project, and run an explicit cloud sync. [docs/engram-cloud/quickstart.md:11-40]()

For an established local project, the quickstart recommends running cloud upgrade doctor and repair checks before bootstrap, then checking upgrade status. It also distinguishes rollback of local SQLite/bootstrap state from rollback of a deployed container image. [docs/engram-cloud/quickstart.md:56-68] [docs/engram-cloud/quickstart.md:86-114]()

For Git-based sharing, inspect chunks before committing: sync artifacts may contain sensitive observations, and prompt exclusion does not erase previously committed content. [docs/codebase/sync-and-cloud.md:39-39]()

**Sources:** [docs/engram-cloud/quickstart.md:11-40] [docs/engram-cloud/quickstart.md:56-68] [docs/engram-cloud/quickstart.md:86-114] [docs/codebase/sync-and-cloud.md:39-39]()

---

# Page: Configuration Precedence

# Configuration Precedence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/cloud_daemon_probe.go](cmd/engram/cloud_daemon_probe.go)
- [cmd/engram/daemon_version.go](cmd/engram/daemon_version.go)
- [cmd/engram/daemon_version_test.go](cmd/engram/daemon_version_test.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [internal/daemon/probe_version_test.go](internal/daemon/probe_version_test.go)

</details>



**Purpose and Scope**: This page documents the resolution hierarchy for Engram's configuration: CLI flags > environment variables > `~/.engram/cloud.json` > built-in defaults. It explains the technical implementation of how the system determines active settings across local and cloud runtimes.

---

## Overview

Engram employs a layered configuration model to ensure flexibility across different environments (local development, agent execution, and cloud hosting). The precedence hierarchy is strictly enforced:

```
CLI Flags > Environment Variables > ~/.engram/cloud.json > Built-in Defaults
```

This hierarchy allows transient overrides via the command line to supersede persistent environment settings or stored credentials.

Sources: [internal/cloudconfig/token.go:52-67](), [internal/cloudconfig/config.go:24-38]()

---

## Configuration Sources

### 1. CLI Flags (Highest Priority)
Flags are parsed at runtime and provide the most immediate override mechanism. In the CLI implementation, these are often resolved before checking environment variables or files. For example, project detection relies on `detectProjectFull` which prioritizes explicit flags.

| Flag | Target Parameter | Implementation Context |
|------|------------------|------------------------|
| `--project` | Project name | `resolveCLIProject` [cmd/engram/main.go:158-160]() |
| `--server` | Cloud Server URL | `EnvCloudServer` override [internal/cloudconfig/token.go:11-12]() |
| `--token` | Cloud Auth Token | `EnvCloudToken` override [internal/cloudconfig/token.go:8-9]() |

Sources: [cmd/engram/main.go:158-160](), [internal/cloudconfig/token.go:8-12]()

### 2. Environment Variables
Environment variables allow for "set-and-forget" configuration. The `internal/cloudconfig` package provides specific constants and functions to resolve these.

| Variable | Mapping | File Reference |
|----------|---------|----------------|
| `ENGRAM_CLOUD_TOKEN` | Cloud Auth Token | [internal/cloudconfig/token.go:9]() |
| `ENGRAM_CLOUD_SERVER` | Cloud Server URL | [internal/cloudconfig/token.go:12]() |
| `ENGRAM_CLOUD_INSECURE_NO_AUTH` | Disable Cloud Auth | [cmd/engram/cloud.go:91]() |
| `ENGRAM_CLOUD_TOKEN_PEPPER` | Managed Token Pepper | [cmd/engram/cloud.go:169]() |

Sources: [internal/cloudconfig/token.go:8-12](), [cmd/engram/cloud.go:89-91](), [cmd/engram/cloud.go:169-171]()

### 3. Configuration File (`~/.engram/cloud.json`)
Persistent client-side credentials and server preferences are stored in a JSON file. The `internal/cloudconfig` package manages the lifecycle of this file, ensuring it is stored with secure permissions (`0600`).

Sources: [internal/cloudconfig/config.go:19-21](), [internal/cloudconfig/config.go:49-57]()

### 4. Built-in Defaults (Lowest Priority)
If no other source provides a value, Engram falls back to hardcoded defaults. For the local store, this is managed by `store.DefaultConfig()`.

| Setting | Default Value | Reference |
|---------|---------------|-----------|
| Data Directory | `~/.engram` (implied) | [cmd/engram/main.go:142]() |
| Cloud Config File | `cloud.json` | [internal/cloudconfig/config.go:20]() |

Sources: [cmd/engram/main.go:142](), [internal/cloudconfig/config.go:20](), [cmd/engram/main_test.go:29-37]()

---

## Resolution Logic

### Cloud Token Resolution
The `EffectiveToken` function demonstrates the precedence logic for authentication tokens, checking the environment before falling back to the configuration file.

### Diagram: Token Resolution Hierarchy
```mermaid
graph TD
    A["Call EffectiveToken(dataDir)"] --> B["os.Getenv(EnvCloudToken)"]
    B -- "Non-empty" --> C["Return SourceEnv"]
    B -- "Empty" --> D["cloudconfig.Load(dataDir)"]
    D -- "File Exists" --> E["Check cfg.Token"]
    E -- "Non-empty" --> F["Return SourceFile"]
    E -- "Empty/Error" --> G["Return SourceNone"]
```
Sources: [internal/cloudconfig/token.go:55-67]()

### Cloud Server Runtime Initialization
When starting a cloud server via `newCloudRuntime`, the system resolves security settings like the Token Pepper and authentication mode based on environment variables.

### Diagram: Cloud Server Auth Config
```mermaid
graph TD
    A["newCloudRuntime(cfg)"] --> B["os.Getenv('ENGRAM_CLOUD_TOKEN')"]
    A --> C["os.Getenv('ENGRAM_CLOUD_INSECURE_NO_AUTH')"]
    C -- "true" --> D["auth = nil (Insecure)"]
    C -- "false" --> E["buildRuntimeAuthenticator()"]
    E --> F["cfg.TokenPepper"]
    F -- "Non-empty" --> G["auth.NewManagedTokenHasher(pepper)"]
```
Sources: [cmd/engram/cloud.go:79-106](), [cmd/engram/cloud.go:153-172]()

---

## Implementation Details

### Project Detection
Project names are resolved through `resolveCLIProject`, which uses the `detectProjectFull` injector. This allows the CLI to identify the current working project context unless explicitly overridden by the user.

Sources: [cmd/engram/main.go:75-78](), [cmd/engram/main.go:158-160]()

### Configuration Persistence
The `cloud.json` file is handled by the `cloudconfig` package. It uses `json.Unmarshal` for loading and `json.MarshalIndent` for saving, ensuring the file is human-readable while maintaining strict file permissions.

Sources: [internal/cloudconfig/config.go:24-38](), [internal/cloudconfig/config.go:41-57]()

### Server URL Validation
When a server URL is provided (via any source), it is passed through `ValidateServerURL`. This ensures the URL uses `http` or `https` schemes and does not contain ambiguous components like queries or fragments.

Sources: [internal/cloudconfig/server.go:9-34]()

### Home Directory Fallback
Engram uses `os.UserHomeDir()` to locate the base directory for both the SQLite database (`engram.db`) and the cloud configuration (`cloud.json`).

Sources: [cmd/engram/main.go:142](), [internal/cloudconfig/config.go:19-21]()

---

# Page: Doctor Diagnostic System

# Doctor Diagnostic System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engram/cloud_project_input_test.go](cmd/engram/cloud_project_input_test.go)
- [cmd/engram/doctor.go](cmd/engram/doctor.go)
- [cmd/engram/doctor_closed_space_severity_test.go](cmd/engram/doctor_closed_space_severity_test.go)
- [cmd/engram/doctor_test.go](cmd/engram/doctor_test.go)
- [docs/DOCTOR.md](docs/DOCTOR.md)
- [internal/diagnostic/checks.go](internal/diagnostic/checks.go)
- [internal/diagnostic/checks_closed_space_test.go](internal/diagnostic/checks_closed_space_test.go)
- [internal/diagnostic/diagnostic_test.go](internal/diagnostic/diagnostic_test.go)
- [internal/diagnostic/registry.go](internal/diagnostic/registry.go)
- [internal/diagnostic/repair.go](internal/diagnostic/repair.go)
- [internal/diagnostic/repair_test.go](internal/diagnostic/repair_test.go)
- [internal/store/cloud_inbox_test.go](internal/store/cloud_inbox_test.go)
- [internal/store/diagnostic.go](internal/store/diagnostic.go)
- [internal/store/diagnostic_repair_test.go](internal/store/diagnostic_repair_test.go)
- [internal/store/legacy_null_project_test.go](internal/store/legacy_null_project_test.go)
- [internal/store/session_identity_repair.go](internal/store/session_identity_repair.go)
- [internal/store/session_identity_repair_test.go](internal/store/session_identity_repair_test.go)
- [internal/store/session_ownership_test.go](internal/store/session_ownership_test.go)

</details>



The Doctor Diagnostic System is a specialized operational utility within Engram designed to detect, explain, and repair data integrity issues and system health bottlenecks [docs/DOCTOR.md:1-3](). It exposes a unified diagnostic interface through the `engram doctor` CLI command and the `mem_doctor` MCP tool, providing both human-readable text and a stable JSON envelope for AI agents [docs/DOCTOR.md:1-15]().

## System Overview

The system operates as a read-only engine by default, evaluating the local SQLite store against a registry of operational invariants [docs/DOCTOR.md:3-4](). When anomalies are detected, it provides a "Safe Next Step" and indicates if a finding requires human confirmation before repair [internal/diagnostic/checks.go:134-141]().

### Core Components

| Component | Role |
| :--- | :--- |
| `Registry` | Manages the collection of available `DiagnosticCheck` implementations [internal/diagnostic/registry.go:12-15](). |
| `Runner` | Executes checks (one or all) and aggregates results into a `Report` [internal/diagnostic/diagnostic_test.go:88-94](). |
| `DiagnosticCheck` | Interface defining a single diagnostic rule (e.g., `SQLiteLockContentionCheck`) [internal/diagnostic/checks.go:54-72](). |
| `RepairPlan` | A data structure describing proposed or executed mutations during a repair cycle [internal/diagnostic/repair.go:169-171](). |

### Data Flow: Diagnostic Evaluation

The following diagram illustrates the flow from a diagnostic request to the generation of a structured report.

**Diagnostic Evaluation Pipeline**
```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["cmdDoctor"]
    end

    subgraph "Diagnostic Engine"
        RUN["runDiagnostics"]
        REG["diagnostic.Registry"]
        SCOPE["diagnostic.Scope"]
    end

    subgraph "Check Implementations"
        C1["diagnostic.SessionProjectDirectoryMismatchCheck"]
        C2["diagnostic.SQLiteLockContentionCheck"]
        C3["diagnostic.SyncMutationRequiredFieldsCheck"]
        C4["diagnostic.OrphanedObservationSessionCheck"]
    end

    subgraph "Storage Layer"
        STORE["store.Store"]
        SQL["SQLite Tables"]
    end

    CMD --> RUN
    RUN --> REG
    RUN --> SCOPE
    SCOPE --> STORE
    REG --> C1 & C2 & C3 & C4
    C1 & C2 & C3 & C4 --> SQL
    RUN --> REPORT["diagnostic.Report"]
```
**Sources:** [cmd/engram/doctor.go:76-88](), [internal/diagnostic/registry.go:36-49](), [internal/diagnostic/checks.go:46-72]()

---

## Diagnostic Registry and Check Catalog

Engram maintains a `DefaultRegistry` containing the complete check catalog [internal/diagnostic/registry.go:36-49]().

### Check Catalog

| Check ID | Description | Severity | Repair Support |
| :--- | :--- | :--- | :--- |
| `session_project_directory_mismatch` | Detects when a session's project field disagrees with the project inferred from its directory [internal/diagnostic/checks.go:17](). | Warning | Yes [internal/diagnostic/repair.go:26]() |
| `manual_session_name_project_mismatch` | Warns when a `manual-save-{project}` session name contradicts the actual `sessions.project` value [internal/diagnostic/checks.go:18](). | Warning | Yes [internal/diagnostic/repair.go:27]() |
| `invalid_session_identity` | Detects corrupt session identities requiring resolution or replacement [internal/diagnostic/checks.go:21](). | Error | Yes [internal/diagnostic/repair.go:28]() |
| `orphaned_observation_session` | Warns when observations reference a session ID that does not exist in the `sessions` table [internal/diagnostic/checks.go:22](). | Warning | Yes [internal/diagnostic/repair.go:29]() |
| `orphaned_pending_relations` | Detects unresolved or orphaned pending relation records [internal/diagnostic/checks.go:23](). | Warning | Yes [internal/diagnostic/repair.go:30]() |
| `unowned_session_project` | Reports sessions that have a NULL or blank project field [internal/diagnostic/checks.go:24](). | Warning | No (Diagnostic-only) [cmd/engram/doctor.go:134]() |
| `sqlite_lock_contention` | Evaluates SQLite `wal_checkpoint(PASSIVE)` and journal modes [internal/diagnostic/checks.go:25](). | Warning/Error | No (Diagnostic-only) [cmd/engram/doctor.go:134]() |
| `ambiguous_active_runtime_sessions` | Reports multiple active runtime sessions matching the same project and directory [internal/diagnostic/checks.go:26](). | Warning | No (Diagnostic-only) [cmd/engram/doctor.go:134]() |
| `sync_mutation_required_fields` | Blocks when a pending mutation in `sync_mutations` is missing required fields [internal/diagnostic/checks.go:19](). | Blocking | Yes [internal/diagnostic/repair.go:31]() |
| `sync_target_closed_space` | Validates every sync target against the closed set of legitimate targets [internal/diagnostic/checks.go:20](). | Error | Yes [internal/diagnostic/repair.go:32]() |

**Sources:** [internal/diagnostic/checks.go:16-27](), [internal/diagnostic/registry.go:36-49](), [cmd/engram/doctor.go:133-134]()

---

## JSON Envelope Format

The diagnostic system uses a stable JSON envelope for both CLI `--json` output and the `mem_doctor` MCP tool response.

```json
{
  "status": "ok|warning|blocked|error",
  "project": "engram",
  "summary": { "total": 4, "ok": 4, "warnings": 0, "blocked": 0, "errors": 0 },
  "checks": [
    {
      "check_id": "sqlite_lock_contention",
      "result": "ok|warning|blocked|error",
      "severity": "info|warning|blocking|error",
      "reason_code": "stable_reason_code",
      "evidence": {},
      "safe_next_step": "No action required.",
      "requires_confirmation": false
    }
  ]
}
```
**Sources:** [docs/DOCTOR.md:71-76](), [internal/diagnostic/checks.go:132-141]()

---

## Repair System

The `engram doctor repair` command provides a mechanism for fixing specific data drifts, project reclassifications, and title restorations [docs/DOCTOR.md:64-74]().

### Repair Modes
The system supports three operational modes defined by `RepairMode` [internal/diagnostic/repair.go:14-17]():
1.  **Plan (`--plan`)**: Calculates necessary changes and counts affected rows without mutating the database [cmd/engram/doctor.go:128]().
2.  **Dry Run (`--dry-run`)**: Simulates the repair logic [cmd/engram/doctor.go:128]().
3.  **Apply (`--apply`)**: Creates a SQLite backup (reserved with mode `0600` on Unix) and executes mutations within a transaction [docs/DOCTOR.md:45-47](), [cmd/engram/doctor.go:128]().

### Repair Execution Pipeline

The following diagram bridges the high-level repair request to the internal `store.Store` mutation logic.

**Repair Execution Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        CLI["cmdDoctorRepair --apply"]
    end

    subgraph "Diagnostic Domain"
        BRP["diagnostic.BuildRepairPlan"]
        ACT["diagnostic.ProjectReclassifyAction"]
    end

    subgraph "Store Domain"
        EST["store.Store.RepairPendingSessionProjects"]
        APP["store.Store.RestoreOrphanedObservationSessions"]
        TIT["store.Store.RepairObservationMutationTitles"]
        QUA["store.Store.QuarantineIrreparableSyncMutations"]
    end

    subgraph "Persistence"
        BACKUP["SQLite Backup Snapshot"]
        TRANS["sql.Tx Transaction Update"]
    end

    CLI --> BRP
    CLI --> TIT
    CLI --> QUA
    BRP --> ACT
    ACT --> EST
    EST --> APP
    APP --> BACKUP
    APP --> TRANS
    TRANS --> S_TABLE["sessions table"]
    TRANS --> O_TABLE["observations table"]
    TRANS --> M_TABLE["sync_mutations table"]
```
**Sources:** [cmd/engram/doctor.go:21-24](), [internal/diagnostic/repair.go:77-130](), [internal/store/diagnostic.go:35-42]()

### Safety and Specialized Repairs

*   **Project Alias Evidence**: Directory and manual-name mismatch findings incorporate `project_aliases` evidence. Doctor resolves the exact session cwd and actual Git-root candidate key [docs/DOCTOR.md:30-34](). Conflicting key/cwd aliases produce a `project_alias_contradicts_reclassification` skip, preventing unintended reclassifications [docs/DOCTOR.md:37-41]().
*   **Automatic Repair Backup Privacy**: On Unix, automatic SQLite repair snapshots under `<ENGRAM_DATA_DIR>/backups/` are reserved with mode `0600` before SQLite writes to them, and parent directories are created with mode `0700` [docs/DOCTOR.md:45-47]().
*   **Enrolled Sync Journal Repair**: Before export or autosync push, missing journal entries are repaired in bounded atomic batches without compromising caller-owned atomic transactions [docs/DOCTOR.md:53-55]().

**Sources:** [docs/DOCTOR.md:30-55](), [internal/diagnostic/repair.go:132-158]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci-suite-priority.mjs](.github/scripts/ci-suite-priority.mjs)
- [.github/scripts/ci-technical-contracts.test.mjs](.github/scripts/ci-technical-contracts.test.mjs)
- [.github/scripts/ci-unit-node.test.mjs](.github/scripts/ci-unit-node.test.mjs)
- [.github/scripts/issue-refresh-router-workflow.test.mjs](.github/scripts/issue-refresh-router-workflow.test.mjs)
- [.github/scripts/merge-queue.test.mjs](.github/scripts/merge-queue.test.mjs)
- [.github/scripts/windows-suite.test.mjs](.github/scripts/windows-suite.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/ci-go-race.md](docs/ci-go-race.md)
- [docs/ci-macos.md](docs/ci-macos.md)

</details>



## Purpose and scope

This parent page summarizes how contribution workflow, project navigation, verification, releases, CI policy, and contributor guidance fit together. It is an overview; for details, see the linked child pages. Engram requires an issue-first workflow: changes begin with an approved issue before implementation [CONTRIBUTING.md:3-5]().  
Sources: [CONTRIBUTING.md:3-5]()

## Contribution workflow

The contribution path runs from finding or opening a canonical issue through maintainer investigation and approval, implementation, and PR review. New work requires an approved issue and an assignee before implementation; PRs link the issue and carry one `type:*` label [CONTRIBUTING.md:9-13](), [CONTRIBUTING.md:39-62](). See [CI/CD Pipelines and Policy Automation](#8.4) for automated policy checks and [Agent Skills and Contributor Playbooks](#8.5) for contributor guidance.

**Issue-to-PR workflow**

```mermaid
flowchart LR
    issue["Canonical issue"]
    investigate["Investigation and proportional approval"]
    implement["Implementation"]
    pr["Pull request linked with Closes #N or Refs #N"]
    label["One type:* label"]
    review["Review and merge"]
    issue --> investigate --> implement --> pr --> label --> review
```

Sources: [CONTRIBUTING.md:9-13](), [CONTRIBUTING.md:39-62]()

### Contribution concepts mapped to repository entities

The policy described in natural language is reflected in the repository’s contribution guide and CI workflow. The workflow is triggered for pull requests, merge groups, and pushes to `main` [CONTRIBUTING.md:9-13](), [.github/workflows/ci.yml:1-9](). See [CI/CD Pipelines and Policy Automation](#8.4) for the automation overview.

**Policy and automation entry points**

```mermaid
flowchart LR
    approved["Approved issue"]
    guide["CONTRIBUTING.md"]
    pullrequest["Pull request"]
    workflow[".github/workflows/ci.yml"]
    mergegroup["merge_group: checks_requested"]
    mainpush["push: main"]
    approved --> guide --> pullrequest
    pullrequest --> workflow
    mergegroup --> workflow
    mainpush --> workflow
```

Sources: [CONTRIBUTING.md:3-5](), [CONTRIBUTING.md:55-62](), [.github/workflows/ci.yml:1-9]()

## Project structure and development environment

Development work spans the Go codebase and agent/plugin-related tooling. This parent page does not attempt to enumerate packages or setup requirements; see [Project Structure](#8.1) for the codebase map and [Building and Testing](#8.2) for build and verification details.

**Contributor activity mapped to CI checks**

```mermaid
flowchart LR
    gochange["Go change"]
    gotests["go test ./..."]
    race["go test -race -timeout=20m ./..."]
    nodechange["Node or plugin change"]
    nodeci["Node 24 provisioned in CI"]
    gochange --> gotests
    gochange --> race
    nodechange --> nodeci
```

Sources: [.github/workflows/ci.yml:18-30](), [.github/workflows/ci.yml:118-120](), [.github/workflows/ci.yml:130-155]()

## Building and testing

CI is organized into multiple verification lanes. The supplied workflow defines a Go race-test job, while the CI contract tests also check that the unit-test job runs `go test ./...` and provisions Node.js 24 [ .github/workflows/ci.yml:18-30](), [.github/scripts/ci-unit-node.test.mjs:45-56](). For commands, test tags, platform suites, and other verification tools, see [Building and Testing](#8.2).

Sources: [.github/workflows/ci.yml:18-30](), [.github/workflows/ci.yml:118-120](), [.github/scripts/ci-unit-node.test.mjs:45-56]()

## Release process

Release-specific versioning, packaging, and publishing procedures are covered by [Release Process](#8.3). This overview keeps release instructions separate from contribution approval and CI policy.  
Sources: [CONTRIBUTING.md:3-5]()

## CI/CD and contributor guidance

CI and repository policy automation provide checks around changes, while contributor playbooks describe practices for working in the codebase. The workflow includes pull-request, merge-group, and `main`-push triggers [ .github/workflows/ci.yml:1-9](). See [CI/CD Pipelines and Policy Automation](#8.4) for workflow and policy details, and [Agent Skills and Contributor Playbooks](#8.5) for `skills/`, `AGENTS.md`, and maintainer guidance.  
Sources: [.github/workflows/ci.yml:1-9](), [CONTRIBUTING.md:9-13]()

## Child pages

- [Project Structure](#8.1) — Map `cmd/`, `internal/`, `plugin/`, `skills/`, `tools/`, `scripts/`, and codebase documentation.
- [Building and Testing](#8.2) — Build targets, generated files, test suites, platform coverage, and verification ratchets.
- [Release Process](#8.3) — Versioning, changelog, binary and image publishing, Pi npm releases, and release-candidate tooling.
- [CI/CD Pipelines and Policy Automation](#8.4) — GitHub Actions, merge queue, issue-first automation, labels, CI proof controls, and maintenance scanners.
- [Agent Skills and Contributor Playbooks](#8.5) — Contributor skills, architecture guardrails, `AGENTS.md`, and maintainer playbooks.

Sources: [CONTRIBUTING.md:9-13](), [.github/workflows/ci.yml:1-9]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/ci-scanner.sh](.github/scripts/ci-scanner.sh)
- [.github/scripts/label-policy.test.mjs](.github/scripts/label-policy.test.mjs)
- [.github/scripts/merge-queue.mjs](.github/scripts/merge-queue.mjs)
- [.github/workflows/pr-label-check.yml](.github/workflows/pr-label-check.yml)
- [AGENTS.md](AGENTS.md)
- [docs/CODEBASE-GUIDE.md](docs/CODEBASE-GUIDE.md)
- [docs/codebase/reference-map.md](docs/codebase/reference-map.md)
- [docs/codebase/repository-map.md](docs/codebase/repository-map.md)
- [docs/contribution-policy-transition.md](docs/contribution-policy-transition.md)
- [scripts/workflow_actions_test.go](scripts/workflow_actions_test.go)
- [skills/branch-pr/SKILL.md](skills/branch-pr/SKILL.md)
- [skills/issue-creation/SKILL.md](skills/issue-creation/SKILL.md)
- [skills/testing-coverage/SKILL.md](skills/testing-coverage/SKILL.md)

</details>



This page maps Engram’s main code areas to their responsibilities and shows how the major system components relate. It focuses on package ownership and navigation rather than duplicating the full CLI, API, or data-model references. [docs/CODEBASE-GUIDE.md:5-7]()

---

## Overview

Engram’s central product is a Go binary built around a local SQLite and FTS5 store. The CLI, MCP server, local HTTP API, TUI, agent plugins, sync systems, and cloud runtime are interfaces and services around that core. [docs/CODEBASE-GUIDE.md:7-7]()

| Directory or area | Responsibility | Useful starting points |
|---|---|---|
| `cmd/engram/` | Binary wiring, CLI commands, and local and cloud runtime composition | `main.go`, `cloud.go`, `doctor.go`, `conflicts.go` [docs/codebase/reference-map.md:40-43]() |
| `internal/store/` | Local persistence and memory operations | `store.go`, `relations.go` [docs/codebase/reference-map.md:44-46]() |
| `internal/mcp/`, `internal/server/`, `internal/tui/` | Agent tools, local JSON API, and terminal UI | `mcp.go`, `server.go`, `internal/tui/` [docs/codebase/reference-map.md:46-48](), [docs/codebase/reference-map.md:67-67]() |
| `internal/sync/`, `internal/cloud/` | Local chunk sync, cloud replication, cloud persistence, authentication, and dashboard | `sync.go`, `autosync/manager.go`, `cloudserver/`, `cloudstore/`, `dashboard/` [docs/codebase/reference-map.md:49-63]() |
| `internal/project/`, `internal/setup/`, `internal/obsidian/` | Project detection, agent installation, and Obsidian integration | `detect.go`, `setup.go`, `internal/obsidian/` [docs/codebase/reference-map.md:64-70]() |
| `plugin/` | Agent- and host-specific adapters | `plugin/opencode/engram.ts`, `plugin/claude-code/`, `plugin/obsidian/` [docs/codebase/reference-map.md:71-73]() |
| `skills/` | Agent-readable contributor rules and task workflows | `AGENTS.md` indexes skills and their triggers [AGENTS.md:7-13](), [AGENTS.md:16-38]() |
| `docs/` | Product, architecture, integration, and codebase documentation | `docs/CODEBASE-GUIDE.md`, `docs/codebase/*.md` [docs/codebase/reference-map.md:7-34]() |
| `.github/scripts/`, `.github/workflows/` | Repository automation and policy checks | For example, PR label policy is implemented by a workflow and tested by repository scripts [scripts/workflow_actions_test.go:20-63](), [.github/workflows/pr-label-check.yml:1-15]() |

`internal/` holds implementation packages; package ownership guidance assigns persistence to `internal/store`, agent tools to `internal/mcp`, local HTTP behavior to `internal/server`, and agent installation to `internal/setup`. [docs/codebase/repository-map.md:26-45]()

**Sources:** [docs/CODEBASE-GUIDE.md:5-7](), [docs/codebase/reference-map.md:40-73](), [docs/codebase/repository-map.md:26-45](), [AGENTS.md:7-38](), [scripts/workflow_actions_test.go:20-63](), [.github/workflows/pr-label-check.yml:1-15]()

---

## Codebase Map

The diagram connects product-level roles to the code entities named in the repository guide and reference map. [docs/CODEBASE-GUIDE.md:11-39](), [docs/codebase/reference-map.md:40-74]()

### System Component Mapping

```mermaid
graph TD
    Agent["Coding agent"]
    Binary["cmd/engram"]
    MCP["internal/mcp/mcp.go"]
    API["internal/server/server.go"]
    TUI["internal/tui/"]
    Setup["internal/setup/setup.go"]
    Store["internal/store/store.go"]
    Sync["internal/sync/sync.go"]
    Autosync["internal/cloud/autosync/manager.go"]
    Remote["internal/cloud/remote/transport.go"]
    CloudServer["internal/cloud/cloudserver/cloudserver.go"]
    CloudStore["internal/cloud/cloudstore/cloudstore.go"]
    Dashboard["internal/cloud/dashboard/dashboard.go"]
    Plugin["plugin/"]
    Skills["skills/"]
    Docs["docs/codebase/*.md"]

    Agent -->|"MCP tools"| MCP
    Agent -->|"local API or plugin hooks"| API
    Agent -->|"integration installation"| Setup
    Binary --> MCP
    Binary --> API
    Binary --> TUI
    MCP --> Store
    API --> Store
    TUI --> Store
    Plugin --> API
    Plugin --> MCP
    Store --> Sync
    Store --> Autosync
    Autosync --> Remote
    Remote --> CloudServer
    CloudServer --> CloudStore
    CloudServer --> Dashboard
    Skills -->|"contributor guidance"| Docs
```

The project guide describes a flow from coding agents through `cmd/engram` and its interface packages to `internal/store`; it also distinguishes local chunk sync from optional cloud autosync and the cloud runtime. [docs/CODEBASE-GUIDE.md:11-39]()

**Sources:** [docs/CODEBASE-GUIDE.md:11-39](), [docs/codebase/reference-map.md:40-74]()

---

## Directory Purposes

### `cmd/engram/`

`cmd/engram/` contains the main binary wiring and command-level entrypoints. The reference map identifies `main.go` as the main binary wiring, `cloud.go` as the cloud subcommand/runtime entry, `doctor.go` as the CLI diagnostic entry, and `conflicts.go` as the conflicts CLI entry. [docs/codebase/reference-map.md:40-43]()

The package-ownership guide assigns CLI parsing, runtime composition, flags, and user commands to `cmd/engram`; it cautions against placing SQL or deep business rules there. [docs/codebase/repository-map.md:26-32]()

**Sources:** [docs/codebase/reference-map.md:40-43](), [docs/codebase/repository-map.md:26-32]()

### `internal/`

`internal/` contains the Go implementation packages. The local store is the source of truth, while interfaces and services are separated by responsibility. [docs/codebase/repository-map.md:26-45](), [docs/CODEBASE-GUIDE.md:25-39]()

| Package | Ownership |
|---|---|
| `internal/store/` | Local SQLite persistence and memory-domain operations, including sessions, observations, prompts, relations, mutations, deduplication, topic upserts, and local diagnostics. [docs/codebase/repository-map.md:30-32]() |
| `internal/mcp/` | MCP tool exposure, project resolution by working directory, tool profiles, and translation of agent calls into store operations. [docs/codebase/repository-map.md:31-33]() |
| `internal/server/` | Local JSON API and autosync notification after writes. [docs/codebase/repository-map.md:32-34]() |
| `internal/sync/` | Chunk export/import, manifest handling, transport abstraction, and sync bootstrap or upgrade. [docs/codebase/repository-map.md:33-35]() |
| `internal/cloud/chunkcodec/` | Shared canonicalization of chunks and IDs, plus mutation-payload decoding. [docs/codebase/repository-map.md:34-36]() |
| `internal/cloud/remote/` | HTTP client for cloud chunks and mutations. [docs/codebase/repository-map.md:35-37]() |
| `internal/cloud/autosync/` | Background push/pull coordination, including leases, backoff, cursors, and degraded state. [docs/codebase/repository-map.md:36-38]() |
| `internal/cloud/cloudserver/` | Cloud HTTP runtime, sync routes, authentication boundary, dashboard mount, and server-side enforcement. [docs/codebase/repository-map.md:37-39]() |
| `internal/cloud/cloudstore/` | Postgres persistence, chunks, mutations, dashboard read model, controls, and audit data. [docs/codebase/repository-map.md:38-40]() |
| `internal/cloud/dashboard/` | Server-rendered browser UI, dashboard routes, HTMX, templates, and navigation. [docs/codebase/repository-map.md:39-41]() |
| `internal/cloud/auth/` | Bearer authentication, project-scope authorization, and signed dashboard sessions. [docs/codebase/repository-map.md:40-42]() |
| `internal/project/` | Project detection and normalization. [docs/codebase/repository-map.md:41-43]() |
| `internal/setup/` | Registry-driven agent installation, including adapters and installer machinery. [docs/codebase/repository-map.md:42-44]() |
| `internal/tui/` | Bubbletea terminal UI. The repository map points to `model.go`, `update.go`, `view.go`, and `styles.go` as the main navigation points. [docs/codebase/repository-map.md:21-24]() |
| `internal/diagnostic/`, `internal/llm/`, `internal/obsidian/` | Operational checks and repair, agent-CLI runners for semantic scanning, and Obsidian export/watch/hub functionality. [docs/codebase/reference-map.md:64-70]() |

The package boundary rule is to keep persistence in the store, local HTTP contracts in the server, agent tools in MCP, chunk exchange in sync, and cloud persistence in `cloudstore`; a change spanning areas should keep their contracts separated. [docs/codebase/repository-map.md:48-65]()

**Sources:** [docs/codebase/repository-map.md:21-45](), [docs/codebase/repository-map.md:48-65](), [docs/codebase/reference-map.md:64-70]()

### `plugin/`

`plugin/` contains thin adapters for agent or host environments; core behavior that belongs in Go should not be duplicated in these adapters. [docs/codebase/repository-map.md:43-45]()

The reference map identifies `plugin/opencode/engram.ts` as the OpenCode adapter and lists `plugin/claude-code/` and `plugin/obsidian/` as integration areas. [docs/codebase/reference-map.md:71-73]()

**Sources:** [docs/codebase/repository-map.md:43-45](), [docs/codebase/reference-map.md:71-73]()

### `skills/`

`skills/` contains contributor-agent guidance. `AGENTS.md` instructs contributors to load relevant skills before writing code, and indexes skills by task trigger and file path. [AGENTS.md:7-13](), [AGENTS.md:16-38]()

Examples include `engram-branch-pr` for preparing pull requests and `engram-testing-coverage` for behavior changes. The branch/PR skill describes PR workflow requirements, while the testing skill specifies a test-first loop and focused verification expectations. [AGENTS.md:21-22](), [AGENTS.md:33-33](), [skills/branch-pr/SKILL.md:21-45](), [skills/testing-coverage/SKILL.md:21-46]()

**Sources:** [AGENTS.md:7-13](), [AGENTS.md:16-38](), [skills/branch-pr/SKILL.md:21-45](), [skills/testing-coverage/SKILL.md:21-46]()

### `tools/` and `scripts/`

The available repository map does not assign a general-purpose `tools/` directory a package responsibility. The supplied file inventory does identify `scripts/workflow_actions_test.go`, a Go test package named `scripts` that validates workflow action references and workflow contracts. [scripts/workflow_actions_test.go:1-13](), [scripts/workflow_actions_test.go:20-63](), [scripts/workflow_actions_test.go:65-87]()

For repository automation, `.github/scripts/` includes `merge-queue.mjs`, which resolves associated pull requests and aggregates validation results, while `.github/workflows/pr-label-check.yml` runs the PR label policy check using `label-policy.mjs`. [ .github/scripts/merge-queue.mjs:83-100](), [.github/workflows/pr-label-check.yml:27-63]()

**Sources:** [scripts/workflow_actions_test.go:1-13](), [scripts/workflow_actions_test.go:20-87](), [.github/scripts/merge-queue.mjs:83-100](), [.github/workflows/pr-label-check.yml:27-63]()

### `docs/`

The documentation tree includes product references and contributor-facing codebase guides. `docs/CODEBASE-GUIDE.md` gives the recommended reading path, and `docs/codebase/` divides ownership and architecture guidance into topic pages. [docs/CODEBASE-GUIDE.md:45-57](), [docs/codebase/reference-map.md:76-87]()

| Guide | Use |
|---|---|
| `mental-model.md` | Product boundaries and the high-level architecture model. [docs/CODEBASE-GUIDE.md:47-50]() |
| `repository-map.md` | Package ownership and where to place changes. [docs/CODEBASE-GUIDE.md:49-51]() |
| `memory-core.md` | Store entities and memory save/retrieval flow. [docs/CODEBASE-GUIDE.md:50-52]() |
| `interfaces.md` | CLI, MCP, local API, and TUI responsibilities. [docs/CODEBASE-GUIDE.md:51-53]() |
| `sync-and-cloud.md` | Chunk sync, cloud sync, autosync, transport, and cloud persistence. [docs/CODEBASE-GUIDE.md:52-54]() |
| `dashboard.md` | Browser dashboard architecture. [docs/CODEBASE-GUIDE.md:53-55]() |
| `integrations.md` | Agent setup and plugin boundaries. [docs/CODEBASE-GUIDE.md:54-56]() |
| `maintainer-playbook.md` | Review, planning, and maintainer workflows. [docs/CODEBASE-GUIDE.md:55-57]() |
| `reference-map.md` | Traceable map from documentation and source files to their purpose. [docs/codebase/reference-map.md:3-5]() |

`DOCS.md` remains the complete technical reference for endpoints, schemas, MCP parameters, and CLI flags; the codebase guide is intended to explain ownership and flows rather than reproduce that reference. [docs/CODEBASE-GUIDE.md:80-82]()

**Sources:** [docs/CODEBASE-GUIDE.md:45-57](), [docs/CODEBASE-GUIDE.md:80-82](), [docs/codebase/reference-map.md:3-5](), [docs/codebase/reference-map.md:76-87]()

---

## Data Flow: Agent Interface to Local Store and Cloud

This diagram maps agent-facing system names to code entities. The codebase guide names the MCP, local API, store, sync, and autosync components; the package map defines their responsibilities and boundaries. [docs/CODEBASE-GUIDE.md:11-39](), [docs/codebase/repository-map.md:30-38]()

### Agent-to-Store and Cloud Flow

```mermaid
flowchart LR
    Agent["Coding agent"]
    MCP["internal/mcp/mcp.go"]
    API["internal/server/server.go"]
    Store["internal/store/store.go"]
    Sync["internal/sync/sync.go"]
    Autosync["internal/cloud/autosync/manager.go"]
    Remote["internal/cloud/remote/transport.go"]
    CloudServer["internal/cloud/cloudserver/cloudserver.go"]
    CloudStore["internal/cloud/cloudstore/cloudstore.go"]

    Agent -->|"MCP tools"| MCP
    Agent -->|"local JSON API"| API
    MCP -->|"store operations"| Store
    API -->|"local API operations"| Store
    Store -->|"chunk export and import"| Sync
    Store -->|"background replication coordination"| Autosync
    Autosync -->|"cloud HTTP client"| Remote
    Remote -->|"cloud requests"| CloudServer
    CloudServer -->|"cloud persistence"| CloudStore
```

The local store is documented as the source of truth; cloud is described as opt-in replication and shared access rather than the owner of local data. [docs/CODEBASE-GUIDE.md:41-43]()

**Sources:** [docs/CODEBASE-GUIDE.md:11-39](), [docs/CODEBASE-GUIDE.md:41-43](), [docs/codebase/repository-map.md:30-38]()

---

## Implementation Standards

### Local-First Invariant

The codebase guide states that local SQLite is the source of truth and cloud is opt-in replication and shared access, not the owner of the data. [docs/CODEBASE-GUIDE.md:41-43]()

**Sources:** [docs/CODEBASE-GUIDE.md:41-43]()

### Technical Boundaries

- `internal/store` owns local persistence and should not render HTML, call cloud HTTP directly, or decide UX. [docs/codebase/repository-map.md:30-32]()
- `internal/server` owns the local JSON API and should not expose cloud/dashboard routes or use Postgres. [docs/codebase/repository-map.md:32-34]()
- `internal/mcp` exposes agent tools and translates calls into store operations; it should not persist outside the store or duplicate store logic. [docs/codebase/repository-map.md:31-33]()
- `internal/cloud/dashboard` owns browser UI and should not be the sole enforcement point for a real policy; server-side enforcement belongs in the cloud runtime and persistence boundary. [docs/codebase/repository-map.md:37-41]()
- `plugin/` contains thin adapters; core behavior should live in Go. [docs/codebase/repository-map.md:43-45]()
- `skills/` supplies contributor guidance and should not replace specifications, tests, or implementation code. [docs/codebase/repository-map.md:43-46]()

**Sources:** [docs/codebase/repository-map.md:30-46]()

### Project Resolution

`internal/project` owns project detection and normalization. The repository map points to `internal/project/detect.go` as the starting point and `internal/project/similar.go` for name similarity or consolidation; the supplied codebase guide does not specify a complete project-resolution precedence order. [docs/codebase/reference-map.md:64-66](), [docs/codebase/repository-map.md:21-22](), [docs/codebase/repository-map.md:41-43]()

**Sources:** [docs/codebase/reference-map.md:64-66](), [docs/codebase/repository-map.md:21-22](), [docs/codebase/repository-map.md:41-43]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci-suite-priority.mjs](.github/scripts/ci-suite-priority.mjs)
- [.github/scripts/ci-technical-contracts.test.mjs](.github/scripts/ci-technical-contracts.test.mjs)
- [.github/scripts/ci-unit-node.test.mjs](.github/scripts/ci-unit-node.test.mjs)
- [.github/scripts/issue-refresh-router-workflow.test.mjs](.github/scripts/issue-refresh-router-workflow.test.mjs)
- [.github/scripts/merge-queue.test.mjs](.github/scripts/merge-queue.test.mjs)
- [.github/scripts/postgres-ci-evidence.mjs](.github/scripts/postgres-ci-evidence.mjs)
- [.github/scripts/postgres-ci.test.mjs](.github/scripts/postgres-ci.test.mjs)
- [.github/scripts/postgres-measurements.sh](.github/scripts/postgres-measurements.sh)
- [.github/scripts/prerequisite-coverage.mjs](.github/scripts/prerequisite-coverage.mjs)
- [.github/scripts/prerequisite-coverage.test.mjs](.github/scripts/prerequisite-coverage.test.mjs)
- [.github/scripts/windows-suite.test.mjs](.github/scripts/windows-suite.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.perf-baseline.txt](.perf-baseline.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/ci-go-race.md](docs/ci-go-race.md)
- [docs/ci-macos.md](docs/ci-macos.md)
- [docs/postgres-ci.md](docs/postgres-ci.md)
- [internal/cloud/dashboard/templ_policy.go](internal/cloud/dashboard/templ_policy.go)
- [internal/cloud/dashboard/templ_policy_test.go](internal/cloud/dashboard/templ_policy_test.go)
- [internal/store/relations_candidate_memory_bench_test.go](internal/store/relations_candidate_memory_bench_test.go)
- [internal/store/relations_candidate_memory_probe_test.go](internal/store/relations_candidate_memory_probe_test.go)
- [internal/store/relations_candidate_memory_startup_test.go](internal/store/relations_candidate_memory_startup_test.go)
- [internal/store/search_bench_test.go](internal/store/search_bench_test.go)
- [plugin/claude_passive_unicode_test.go](plugin/claude_passive_unicode_test.go)
- [plugin/claude_subagent_handback_test.go](plugin/claude_subagent_handback_test.go)
- [scripts/deadcode-ratchet.sh](scripts/deadcode-ratchet.sh)
- [scripts/perf-ratchet.sh](scripts/perf-ratchet.sh)
- [scripts/perf-ratchet_test.go](scripts/perf-ratchet_test.go)

</details>



## Purpose and scope

This page describes Engram’s developer build and verification workflow: Makefile entry points, generated dashboard templates, Go test selection, and the specialized race, PostgreSQL, and Windows suites. It also covers performance and dead-code ratchets, which guard measured or policy-defined limits rather than replacing functional tests. [Makefile:1-39]() [scripts/perf-ratchet.sh:1-200]() [scripts/deadcode-ratchet.sh:1-144]()

Sources: [Makefile:1-39]() [scripts/perf-ratchet.sh:1-200]() [scripts/deadcode-ratchet.sh:1-144]()

## Build and generation

### Makefile as the local entry point

Use the repository’s `Makefile` as the index of supported local build, generation, test, and ratchet tasks. The exact target definitions are the authority for what a target runs; in particular, distinguish generation and focused checks from the broader Go test suites. [Makefile:1-39]()

Engram’s cloud dashboard includes templ-related policy checks. When changing dashboard templates or their generated counterparts, follow the repository’s generation target and verify the resulting files are consistent with the templ policy tests. [internal/cloud/dashboard/templ_policy.go:1-15]() [internal/cloud/dashboard/templ_policy_test.go:1-200]() [Makefile:1-39]()

Sources: [Makefile:1-39]() [internal/cloud/dashboard/templ_policy.go:1-15]() [internal/cloud/dashboard/templ_policy_test.go:1-200]()

### Build and test flow

The local workflow is organized around the Makefile, while CI invokes the underlying tool commands directly. The standard Go unit job runs `go test ./...`; the race lane runs the full package set with `go test -race -timeout=20m ./...`. The latter requires CGO and GCC, and provisions Node.js 24 for lifecycle tests that need it. [Makefile:1-39]() [.github/workflows/ci.yml:18-30]() [.github/workflows/ci.yml:118-119]() [docs/ci-go-race.md:5-14]()

**Diagram: From developer tasks to verification code entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        "Build locally" --> "Makefile"
        "Generate dashboard templates" --> "templ generation target"
        "Run standard Go tests" --> "Unit Tests job"
        "Check concurrent behavior" --> "Go Race Tests job"
        "Check dashboard template policy" --> "templ_policy_test.go"
    end
    subgraph "Code Entity Space"
        "Makefile" --> "go build and test targets"
        "templ generation target" --> "internal/cloud/dashboard"
        "Unit Tests job" --> "go test ./..."
        "Go Race Tests job" --> "go test -race -timeout=20m ./..."
        "templ_policy_test.go" --> "templ_policy.go"
    end
```

Sources: [Makefile:1-39]() [.github/workflows/ci.yml:18-30]() [.github/workflows/ci.yml:118-119]() [internal/cloud/dashboard/templ_policy.go:1-15]() [internal/cloud/dashboard/templ_policy_test.go:1-200]()

## Go test selection

### Default test suite and tags

The ordinary unit suite uses Go’s default build-tag selection and runs `go test ./...`. The race suite also uses default tags: it does not include tests that require the `e2e` tag, Windows-only tests, or tests skipped because their prerequisites are absent. [ .github/workflows/ci.yml:118-119]() [docs/ci-go-race.md:5-14]()

The repository’s E2E tests are selected separately with the `e2e` build tag. Use the relevant Makefile target or inspect the test’s build constraints before assuming it is part of `go test ./...`. [Makefile:1-39]()

Sources: [.github/workflows/ci.yml:118-119]() [docs/ci-go-race.md:5-14]() [Makefile:1-39]()

### Choosing a test scope

| Verification need | Suite or mechanism | What it establishes |
|---|---|---|
| General Go behavior | Default `go test ./...` | Runs the ordinary package suite. [.github/workflows/ci.yml:18-30]() |
| Concurrency and data-race checks | `go test -race -timeout=20m ./...` | Runs the default-tag suite with Go’s race detector; CGO and GCC are required. [.github/workflows/ci.yml:27-30]() [.github/workflows/ci.yml:118-119]() |
| Cloud persistence integration | PostgreSQL integration job | Runs selected cloud packages against a disposable PostgreSQL service and checks test-event evidence. [docs/postgres-ci.md:3-28]() |
| Native Windows compatibility | Windows observational full suite | Runs `go test -json -count=1 ./...` on Windows and preserves evidence for inspection. [.github/scripts/windows-suite.test.mjs:10-63]() |
| Performance regression checks | Performance ratchet scripts and benchmarks | Checks benchmark-oriented limits and recorded baselines; it is not a substitute for functional tests. [scripts/perf-ratchet.sh:1-200]() [.perf-baseline.txt:1-76]() |
| Dead-code policy | Dead-code ratchet script | Enforces the repository’s configured dead-code policy. [scripts/deadcode-ratchet.sh:1-144]() |

Sources: [.github/workflows/ci.yml:18-30]() [.github/workflows/ci.yml:118-119]() [docs/postgres-ci.md:3-28]() [.github/scripts/windows-suite.test.mjs:10-63]() [scripts/perf-ratchet.sh:1-200]() [.perf-baseline.txt:1-76]() [scripts/deadcode-ratchet.sh:1-144]()

## Specialized verification suites

### Race suite

The `race-tests` CI job runs `go test -race -timeout=20m ./...` on Ubuntu with `CGO_ENABLED=1`, `CC=gcc`, and Go 1.26.11. The 20-minute Go timeout applies to each race-instrumented test binary; the CI job has a separate 30-minute ceiling that includes setup, compilation, and execution. [ .github/workflows/ci.yml:18-30]() [.github/workflows/ci.yml:118-119]() [docs/ci-go-race.md:5-24]() [docs/ci-go-race.md:96-102]()

The job’s cache is specific to race builds. Its compatibility identity includes the runner, Go and target versions, module files, CGO mode, and resolved compiler identity; only a successful push to the canonical `main` branch can save a cache. Cache availability does not change which tests run or make test failures non-fatal. [ .github/workflows/ci.yml:55-119]() [docs/ci-go-race.md:26-68]()

Sources: [.github/workflows/ci.yml:18-30]() [.github/workflows/ci.yml:55-119]() [docs/ci-go-race.md:5-24]() [docs/ci-go-race.md:26-68]() [docs/ci-go-race.md:96-102]()

### PostgreSQL integration suite

The PostgreSQL CI job uses a fresh, disposable `postgres:16-alpine` service and runs tests in `internal/cloud/cloudstore`, `internal/cloud/cloudserver`, and `cmd/engram` with `CLOUDSTORE_TEST_DSN` set. The evidence checker requires successful package completion and a database sentinel test in each package, and rejects DSN-related skips or failed tests. [docs/postgres-ci.md:3-28]()

Most test helpers create and drop a per-test schema; `openTestCloudStore` instead uses the default schema and closes its connection. Do not point this suite at a production or shared database: the CI service is discarded after the job. [docs/postgres-ci.md:19-28]()

Local reproduction requires Docker, `psql`, Go 1.26.11, and Node.js 24. The documented flow starts a disposable PostgreSQL container, waits for health, exports a local test DSN, runs the selected packages, and checks the captured Go JSON events. [docs/postgres-ci.md:53-91]()

Sources: [docs/postgres-ci.md:3-28]() [docs/postgres-ci.md:53-91]()

### Windows suite

The Windows job is an observational full-module suite on `windows-2025`. It runs `go test -json -count=1 ./...` without `-short`, package filtering, or test-selection flags, and records JSON events and stderr for failure diagnosis. It isolates user and temporary directories and verifies the native Windows toolchain and trusted Git Bash/jq prerequisites. [.github/scripts/windows-suite.test.mjs:10-63]()

The contract test also checks that the workflow’s command and environment protections remain intact. Its native Windows path-semantics test is skipped on non-Windows hosts, so a passing structural test on another platform is not equivalent to executing the Windows suite. [.github/scripts/windows-suite.test.mjs:65-90]()

Sources: [.github/scripts/windows-suite.test.mjs:10-63]() [.github/scripts/windows-suite.test.mjs:65-90]()

### CI evidence and coverage checks

Some CI suites capture Go’s JSON test events and validate them after execution. The prerequisite-coverage checker rejects missing, skipped, duplicated, failed, unfinished, or malformed required test evidence, as well as a nonzero Go exit status. [.github/scripts/prerequisite-coverage.test.mjs:25-89]()

Workflow contract tests independently inspect CI wiring, including the race job’s command and cache constraints and the Windows suite’s full-module command. These checks validate repository configuration; they do not themselves execute the hosted race, PostgreSQL, or Windows suites. [.github/scripts/ci-technical-contracts.test.mjs:18-34]() [.github/scripts/windows-suite.test.mjs:10-63]() [docs/postgres-ci.md:109-110]()

Sources: [.github/scripts/prerequisite-coverage.test.mjs:25-89]() [.github/scripts/ci-technical-contracts.test.mjs:18-34]() [.github/scripts/windows-suite.test.mjs:10-63]() [docs/postgres-ci.md:109-110]()

## Performance and dead-code ratchets

Performance benchmarks and ratchets are separate from correctness tests. The repository contains store search and candidate-memory benchmarks, a performance baseline, and scripts for checking performance limits. Use the corresponding Makefile entry point when available, and treat a ratchet result as a threshold check—not as a substitute for investigating benchmark methodology or running functional tests. [internal/store/search_bench_test.go:1-139]() [internal/store/relations_candidate_memory_bench_test.go:1-86]() [.perf-baseline.txt:1-76]() [scripts/perf-ratchet.sh:1-200]() [Makefile:1-39]()

The dead-code ratchet is a separate policy check driven by `scripts/deadcode-ratchet.sh`; it should be run through the repository’s documented target rather than treated as part of Go’s default test selection. [scripts/deadcode-ratchet.sh:1-144]() [Makefile:1-39]()

**Diagram: Ratchets and suites mapped to implementation entities**

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        "Catch performance regressions" --> "Performance ratchet"
        "Keep dead-code policy stable" --> "Dead-code ratchet"
        "Verify cloud database behavior" --> "PostgreSQL integration suite"
        "Verify native Windows behavior" --> "Windows full suite"
    end
    subgraph "Code Entity Space"
        "Performance ratchet" --> "scripts/perf-ratchet.sh"
        "Performance ratchet" --> ".perf-baseline.txt"
        "Performance ratchet" --> "internal/store/search_bench_test.go"
        "Performance ratchet" --> "internal/store/relations_candidate_memory_bench_test.go"
        "Dead-code ratchet" --> "scripts/deadcode-ratchet.sh"
        "PostgreSQL integration suite" --> "CLOUDSTORE_TEST_DSN"
        "PostgreSQL integration suite" --> "internal/cloud/cloudstore"
        "PostgreSQL integration suite" --> "internal/cloud/cloudserver"
        "PostgreSQL integration suite" --> "cmd/engram"
        "Windows full suite" --> "go test -json -count=1 ./..."
    end
```

Sources: [scripts/perf-ratchet.sh:1-200]() [.perf-baseline.txt:1-76]() [internal/store/search_bench_test.go:1-139]() [internal/store/relations_candidate_memory_bench_test.go:1-86]() [scripts/deadcode-ratchet.sh:1-144]() [docs/postgres-ci.md:11-28]() [.github/scripts/windows-suite.test.mjs:47-63]()

## Contributor verification workflow

Engram’s contribution process is issue-first: new work requires an approved issue and an assignee before implementation. For behavior changes, contributors are expected to verify regression tests before merge; high-risk changes also require the specified independent review. [CONTRIBUTING.md:39-53]()

A practical verification sequence is to identify the relevant Makefile targets, regenerate generated files when applicable, run focused tests while iterating, and then run the broader applicable suite. For changes involving cloud persistence, concurrency, platform-specific behavior, templates, performance, or dead-code policy, include the corresponding specialized suite or ratchet in the verification evidence. [Makefile:1-39]() [CONTRIBUTING.md:43-53]() [docs/ci-go-race.md:5-14]() [docs/postgres-ci.md:11-28]() [.github/scripts/windows-suite.test.mjs:47-63]()

Sources: [CONTRIBUTING.md:39-53]() [Makefile:1-39]() [docs/ci-go-race.md:5-14]() [docs/postgres-ci.md:11-28]() [.github/scripts/windows-suite.test.mjs:47-63]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci-scanners.integration.test.mjs](.github/scripts/ci-scanners.integration.test.mjs)
- [.github/scripts/ci-scanners.test.mjs](.github/scripts/ci-scanners.test.mjs)
- [.github/scripts/release-companion.mjs](.github/scripts/release-companion.mjs)
- [.github/workflows/publish-pi.yml](.github/workflows/publish-pi.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stage-release-candidate.yml](.github/workflows/stage-release-candidate.yml)
- [.goreleaser.yaml](.goreleaser.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [docker/cloud/Dockerfile](docker/cloud/Dockerfile)
- [docs/RELEASE-CANDIDATE.md](docs/RELEASE-CANDIDATE.md)
- [docs/RELEASE-STAGING.md](docs/RELEASE-STAGING.md)
- [docs/ci-scanners.md](docs/ci-scanners.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [plugin/pi/test/publish-workflow.test.mjs](plugin/pi/test/publish-workflow.test.mjs)
- [plugin/pi/test/release-companion.test.mjs](plugin/pi/test/release-companion.test.mjs)
- [plugin/pi/test/release-contract.mjs](plugin/pi/test/release-contract.mjs)
- [release_config_test.go](release_config_test.go)
- [release_staging_test.go](release_staging_test.go)
- [tools/cloud-sync-projects.ps1](tools/cloud-sync-projects.ps1)
- [tools/cloud-sync-projects.sh](tools/cloud-sync-projects.sh)
- [tools/cloud_sync_projects_test.go](tools/cloud_sync_projects_test.go)
- [tools/release-candidate/artifact_build.go](tools/release-candidate/artifact_build.go)
- [tools/release-candidate/artifact_core.go](tools/release-candidate/artifact_core.go)
- [tools/release-candidate/artifact_core.mjs](tools/release-candidate/artifact_core.mjs)
- [tools/release-candidate/artifact_core_test.go](tools/release-candidate/artifact_core_test.go)
- [tools/release-candidate/artifact_inputs.go](tools/release-candidate/artifact_inputs.go)
- [tools/release-candidate/artifact_inputs_test.go](tools/release-candidate/artifact_inputs_test.go)
- [tools/release-candidate/artifact_pi.mjs](tools/release-candidate/artifact_pi.mjs)
- [tools/release-candidate/artifact_pi_core.mjs](tools/release-candidate/artifact_pi_core.mjs)
- [tools/release-candidate/artifact_pi_test.go](tools/release-candidate/artifact_pi_test.go)
- [tools/release-candidate/artifact_workflows.go](tools/release-candidate/artifact_workflows.go)
- [tools/release-candidate/artifact_workflows.mjs](tools/release-candidate/artifact_workflows.mjs)
- [tools/release-candidate/artifact_workflows_test.go](tools/release-candidate/artifact_workflows_test.go)
- [tools/release-candidate/artifact_zip.go](tools/release-candidate/artifact_zip.go)
- [tools/release-candidate/main.go](tools/release-candidate/main.go)
- [tools/release-candidate/main_test.go](tools/release-candidate/main_test.go)
- [tools/release-candidate/package.go](tools/release-candidate/package.go)
- [tools/release-candidate/package_materialize_test.go](tools/release-candidate/package_materialize_test.go)
- [tools/release-candidate/pi_package_evidence.go](tools/release-candidate/pi_package_evidence.go)
- [tools/release-candidate/pi_package_evidence_test.go](tools/release-candidate/pi_package_evidence_test.go)
- [tools/release-candidate/pi_source_evidence.go](tools/release-candidate/pi_source_evidence.go)
- [tools/release-candidate/pi_source_evidence_test.go](tools/release-candidate/pi_source_evidence_test.go)
- [tools/release-candidate/published_core.go](tools/release-candidate/published_core.go)
- [tools/release-candidate/published_core_test.go](tools/release-candidate/published_core_test.go)
- [tools/release-candidate/published_pair.go](tools/release-candidate/published_pair.go)
- [tools/release-candidate/published_pair_test.go](tools/release-candidate/published_pair_test.go)
- [tools/release-candidate/source_evidence.go](tools/release-candidate/source_evidence.go)
- [tools/release-candidate/source_evidence_cancellation_test.go](tools/release-candidate/source_evidence_cancellation_test.go)
- [tools/release-candidate/staged_artifacts_test.go](tools/release-candidate/staged_artifacts_test.go)

</details>



This document describes the procedures for versioning, changelog management, binary cross-compilation via GoReleaser, GitHub Container Registry (GHCR) image publishing, Pi companion npm publishing, and release-candidate verification tooling.

---

## 1. Version Management and Changelog

Engram uses strict Semantic Versioning (`MAJOR.MINOR.PATCH`) with version strings embedded at compile time via Go linker flags. Version changes and notes are tracked in alignment with Conventional Commits.

### Version Stamping and Conventional Commits
The version string is injected into the binary using Go linker `-ldflags`. In the GoReleaser configuration (`[.goreleaser.yaml]`), the `main.version` variable is populated with the active Git tag via `{{.Version}}` [ .goreleaser.yaml:20-21 ](). Releases follow Conventional Commits where `feat:` and `fix:` commits appear in generated changelogs, while `docs:`, `test:`, and `ci:` commits are automatically excluded by GoReleaser's changelog filter rules [ CHANGELOG.md:1-15 ]().

Sources: [CHANGELOG.md:1-19](), [.goreleaser.yaml:20-21]()

---

## 2. Binary Distribution via GoReleaser

Engram uses **GoReleaser** to automate cross-compilation of binaries for all supported operating systems and architectures. All builds set `CGO_ENABLED=0` to guarantee pure Go compilation and maximize deployment portability without native system library dependencies [ .goreleaser.yaml:11-12 ]().

### Supported Platforms and Packaging
| Operating System | Architectures | Archive Format |
|------------------|---------------|----------------|
| `linux` | `amd64`, `arm64` | `.tar.gz` |
| `darwin` (macOS) | `amd64`, `arm64` | `.tar.gz` |
| `windows` | `amd64`, `arm64` | `.zip` |

Sources: [.goreleaser.yaml:13-36]()

### Binary Distribution Workflow

```mermaid
graph TD
    Tag[""Push Git Tag (v*)"" --> ReleaseWF[""GitHub Workflow (.github/workflows/release.yml)""]
    ReleaseWF --> GoReleaser[""GoReleaser Config (.goreleaser.yaml)""]
    
    subgraph ""Compilation Pipeline""
        GoReleaser --> Tidy[""go mod tidy -diff""]
        Tidy --> Companion[""release-companion.mjs check""]
        Companion --> Compile[""go build cmd/engram (CGO_ENABLED=0)""]
        Compile --> LDFlags[""Inject main.version via ldflags""]
        LDFlags --> CodeSign[""codesign (Darwin only)""]
    end
    
    subgraph ""Artifact Packaging""
        CodeSign --> Archives[""Create .tar.gz & .zip archives""]
        Archives --> Checksum[""Generate checksums.txt""]
    end
    
    subgraph ""Distribution Targets""
        Checksum --> GitHub[""Upload to GitHub Releases""]
        GitHub --> Homebrew[""Update homebrew-tap Formula""]
    end
```
Sources: [.goreleaser.yaml:8-60](), [.github/workflows/release.yml:1-43]()

---

## 3. Container Publishing (GHCR)

Engram Cloud is distributed as an immutable container image published to the GitHub Container Registry (`ghcr.io`). The build utilizes a multi-stage Dockerfile based on Alpine Linux [ docker/cloud/Dockerfile:1-24 ]().

### Image Build and Security Configuration
- **Builder Stage**: Uses `golang:1.26.11-alpine` to compile the static binary with disabled CGO (`CGO_ENABLED=0`) [ docker/cloud/Dockerfile:1-12 ]().
- **Runtime Stage**: Uses `alpine:3.21` equipped with `ca-certificates` and `tzdata` [ docker/cloud/Dockerfile:14-15 ]().
- **Non-Root Execution**: Creates and switches to the unprivileged `engram` user (UID `10001`) [ docker/cloud/Dockerfile:16-17 ]().
- **Default Entrypoint**: Configured to launch `engram cloud serve` exposing port `18080` [ docker/cloud/Dockerfile:20-23 ]().

Sources: [docker/cloud/Dockerfile:1-23]()

---

## 4. Pi Agent Companion Publishing

The Pi agent plugin (`gentle-engram`) is published independently to the npm registry using trusted OIDC publishing workflows [`[.github/workflows/publish-pi.yml]`]().

### Pi Release Verification Contract
Before publishing to npm, the workflow executes the Pi release contract validator (`plugin/pi/test/release-contract.mjs`). This script verifies that:
1. The Pi package version matches the installer pin definition in `internal/setup/setup.go` under `piGentleEngramPackage` [ plugin/pi/test/release-contract.mjs:5-21 ]().
2. The Git release reference aligns with the package version tag (`pi-v<version>`) [ plugin/pi/test/release-contract.mjs:22-27 ]().
3. The CLI help output references the correct package specifier [ plugin/pi/test/release-contract.mjs:28-32 ]().

Sources: [.github/workflows/publish-pi.yml:1-57](), [plugin/pi/test/release-contract.mjs:1-32]()

---

## 5. Release-Candidate Tooling and Staging Validation

Engram features a specialized verification tool (`tools/release-candidate`) that inspects candidate metadata, verifies Pi tool registries, and runs sandboxed artifact checks [ docs/RELEASE-CANDIDATE.md:1-43 ]().

### Candidate Checker Architecture

```mermaid
graph TD
    CLI[""CLI Invocation (tools/release-candidate/main.go)""] --> Flags[""Parse -core-ref & -pi-ref flags""]
    Flags --> ModeSelector{""Select Execution Mode""}
    
    ModeSelector -->|""Default / Assess""| MetaCheck[""Verify Strict SemVer & Metadata Pair""]
    ModeSelector -->|""-observe-contract""| SourceObs[""Clone/Read Trusted Git Commit Sources""]
    ModeSelector -->|""-observe-artifact-inputs""| StagingAdmission[""Materialize Staged ZIP & Manifest Bytes""]
    
    MetaCheck --> ExportJSON[""Export Live Go Agent Contract JSON""]
    SourceObs --> CoreCheck[""runArtifactCoreObservation() in Sandbox""]
    StagingAdmission --> SandboxRun[""Execute Containerized Workflow Checks""]
```
Sources: [tools/release-candidate/main.go:1-75](), [tools/release-candidate/artifact_core.go:59-72]()

### Core Observation and Sandbox Isolation
The function `runArtifactCoreObservation` initializes an isolated temporary directory with disabled Git replacement objects and cleared environment variables (`HOME`, `ENGRAM_DATA_DIR`, etc.) to execute binary probes safely without affecting host states [ tools/release-candidate/artifact_core.go:59-180 ]().

Sources: [tools/release-candidate/artifact_core.go:59-180](), [docs/RELEASE-CANDIDATE.md:88-120]()

---

## 6. Release Execution Steps

Maintainers execute core and companion releases through the following sequence:

1. **Verify Quality Gates**: Run the full test suite (`go test ./...`) and ensure module dependencies are tidy (`go mod tidy -diff`) [ .github/workflows/release.yml:25-26 ]().
2. **Tag Core Release**: Create and push a semantic tag initiating GoReleaser and GHCR builds:
   ```bash
   git tag -a v3.3.2 -m "Release v3.3.2"
   git push origin v3.3.2
   ```
3. **Tag Pi Companion**: Push a `pi-v*` tag to trigger OIDC-provenance publishing to npm via `.github/workflows/publish-pi.yml` [ .github/workflows/publish-pi.yml:4-7 ]().

Sources: [.github/workflows/release.yml:25-26](), [.github/workflows/publish-pi.yml:4-7]()

---

# Page: CI/CD Pipelines and Policy Automation

# CI/CD Pipelines and Policy Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs_improvement.yml](.github/ISSUE_TEMPLATE/docs_improvement.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/tracked_question.yml](.github/ISSUE_TEMPLATE/tracked_question.yml)
- [.github/ci-proof-controllers.json](.github/ci-proof-controllers.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labels.yml](.github/labels.yml)
- [.github/scripts/ci-suite-priority.mjs](.github/scripts/ci-suite-priority.mjs)
- [.github/scripts/ci-technical-contracts.test.mjs](.github/scripts/ci-technical-contracts.test.mjs)
- [.github/scripts/ci-unit-node.test.mjs](.github/scripts/ci-unit-node.test.mjs)
- [.github/scripts/issue-auto-assign.mjs](.github/scripts/issue-auto-assign.mjs)
- [.github/scripts/issue-auto-assign.test.mjs](.github/scripts/issue-auto-assign.test.mjs)
- [.github/scripts/issue-ci-concurrency.test.mjs](.github/scripts/issue-ci-concurrency.test.mjs)
- [.github/scripts/issue-ci-proof-adapter.mjs](.github/scripts/issue-ci-proof-adapter.mjs)
- [.github/scripts/issue-ci-proof-adapter.test.mjs](.github/scripts/issue-ci-proof-adapter.test.mjs)
- [.github/scripts/issue-ci-proof-ci-workflow.test.mjs](.github/scripts/issue-ci-proof-ci-workflow.test.mjs)
- [.github/scripts/issue-ci-proof-config.mjs](.github/scripts/issue-ci-proof-config.mjs)
- [.github/scripts/issue-ci-proof-config.test.mjs](.github/scripts/issue-ci-proof-config.test.mjs)
- [.github/scripts/issue-ci-proof-controls.mjs](.github/scripts/issue-ci-proof-controls.mjs)
- [.github/scripts/issue-ci-proof-controls.test.mjs](.github/scripts/issue-ci-proof-controls.test.mjs)
- [.github/scripts/issue-ci-proof-workflow.test.mjs](.github/scripts/issue-ci-proof-workflow.test.mjs)
- [.github/scripts/issue-go-race-ci.test.mjs](.github/scripts/issue-go-race-ci.test.mjs)
- [.github/scripts/issue-native-policy.mjs](.github/scripts/issue-native-policy.mjs)
- [.github/scripts/issue-native-policy.test.mjs](.github/scripts/issue-native-policy.test.mjs)
- [.github/scripts/issue-native-workflow.test.mjs](.github/scripts/issue-native-workflow.test.mjs)
- [.github/scripts/issue-reference-qualified.test.mjs](.github/scripts/issue-reference-qualified.test.mjs)
- [.github/scripts/issue-refresh-dispatch.mjs](.github/scripts/issue-refresh-dispatch.mjs)
- [.github/scripts/issue-refresh-dispatch.test.mjs](.github/scripts/issue-refresh-dispatch.test.mjs)
- [.github/scripts/issue-refresh-router-workflow.test.mjs](.github/scripts/issue-refresh-router-workflow.test.mjs)
- [.github/scripts/issue-refresh-router.mjs](.github/scripts/issue-refresh-router.mjs)
- [.github/scripts/issue-refresh-router.test.mjs](.github/scripts/issue-refresh-router.test.mjs)
- [.github/scripts/issue-status-fallback.test.mjs](.github/scripts/issue-status-fallback.test.mjs)
- [.github/scripts/issue-validation-composed.test.mjs](.github/scripts/issue-validation-composed.test.mjs)
- [.github/scripts/issue-validation-workflow.test.mjs](.github/scripts/issue-validation-workflow.test.mjs)
- [.github/scripts/issue-validation.mjs](.github/scripts/issue-validation.mjs)
- [.github/scripts/issue-validation.test.mjs](.github/scripts/issue-validation.test.mjs)
- [.github/scripts/label-policy.mjs](.github/scripts/label-policy.mjs)
- [.github/scripts/merge-queue.test.mjs](.github/scripts/merge-queue.test.mjs)
- [.github/scripts/pr-size-notice.mjs](.github/scripts/pr-size-notice.mjs)
- [.github/scripts/pr-size-notice.test.mjs](.github/scripts/pr-size-notice.test.mjs)
- [.github/scripts/transient-artifacts.mjs](.github/scripts/transient-artifacts.mjs)
- [.github/scripts/transient-artifacts.test.mjs](.github/scripts/transient-artifacts.test.mjs)
- [.github/scripts/windows-suite.test.mjs](.github/scripts/windows-suite.test.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/close-stale-issues.yml](.github/workflows/close-stale-issues.yml)
- [.github/workflows/issue-auto-assign.yml](.github/workflows/issue-auto-assign.yml)
- [.github/workflows/issue-policy.yml](.github/workflows/issue-policy.yml)
- [.github/workflows/issue-refresh-router.yml](.github/workflows/issue-refresh-router.yml)
- [.github/workflows/issue-status-fallback.yml](.github/workflows/issue-status-fallback.yml)
- [.github/workflows/issue-validation.yml](.github/workflows/issue-validation.yml)
- [.github/workflows/pr-check.yml](.github/workflows/pr-check.yml)
- [.github/workflows/pr-size-notice.yml](.github/workflows/pr-size-notice.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/transient-artifacts.yml](.github/workflows/transient-artifacts.yml)
- [.gitignore](.gitignore)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [coderabbit_config_test.go](coderabbit_config_test.go)
- [dependabot_config_test.go](dependabot_config_test.go)
- [docs/ci-go-race.md](docs/ci-go-race.md)
- [docs/ci-issue-native-policy.md](docs/ci-issue-native-policy.md)
- [docs/ci-issue-refresh-dispatch.md](docs/ci-issue-refresh-dispatch.md)
- [docs/ci-issue-refresh-rollout.md](docs/ci-issue-refresh-rollout.md)
- [docs/ci-issue-refresh-router.md](docs/ci-issue-refresh-router.md)
- [docs/ci-issue-validation.md](docs/ci-issue-validation.md)
- [docs/ci-macos.md](docs/ci-macos.md)
- [docs/ci-proof-controls.md](docs/ci-proof-controls.md)
- [docs/codebase/maintainer-playbook.md](docs/codebase/maintainer-playbook.md)
- [skills/backlog-triage/SKILL.md](skills/backlog-triage/SKILL.md)
- [skills/commit-hygiene/SKILL.md](skills/commit-hygiene/SKILL.md)

</details>



## Purpose and scope

This page describes Engram’s GitHub Actions CI entry points, pull-request and merge-queue validation, issue-first contribution requirements, label-policy validation, and selected CI proof controls. The available workflow excerpts establish some concrete behavior, while several related workflow and automation files are only identified by filename; their internal implementation is not described here.

Sources: [CONTRIBUTING.md:3-6](), [.github/workflows/ci.yml:1-18](), [.github/workflows/pr-check.yml:1-14](), [docs/ci-proof-controls.md:1-7]()

## CI pipeline and event model

The `CI` workflow runs for pull requests, merge-group `checks_requested` events, and pushes to `main`. Its top-level permissions grant `contents: read`. Workflow-level concurrency treats ordinary pull requests differently from protected runs: the grouping expression uses a PR-number group for eligible pull-request runs and a unique run-and-attempt group otherwise; cancellation is enabled only for eligible pull requests. The proof-control documentation describes the admission conditions and warns that these controls are orchestration safeguards, not proof of hosted gate selection or queue safety. [.github/workflows/ci.yml:1-17](), [docs/ci-proof-controls.md:9-35]()

The visible `race-tests` job depends on `unit-tests`, `e2e-tests`, and `plugin-tests`, but has an `if: ${{ !cancelled() }}` guard. It runs on `ubuntu-24.04` with read-only contents permission, Go race instrumentation enabled through `CGO_ENABLED: "1"`, and `CC: gcc`. The race suite itself is `go test -race -timeout=20m ./...`; its cache setup and save policy are described later in this page. [.github/workflows/ci.yml:19-30](), [.github/workflows/ci.yml:118-128]()

### CI event and concurrency flow

The diagram shows the event classes and concurrency policy documented by the workflow and the proof-control notes. It does not imply that a local workflow test proves GitHub-hosted scheduling or cancellation behavior. [.github/workflows/ci.yml:3-13](), [docs/ci-proof-controls.md:9-47]()

**Diagram: CI event routing and concurrency**

```mermaid
flowchart TD
    PR["pull_request"] --> ADMIT["CI workflow concurrency expression"]
    MG["merge_group checks_requested"] --> PROTECTED["run_id and run_attempt group"]
    PUSH["push to main"] --> PROTECTED
    ADMIT -->| "ordinary PR conditions" | PRGROUP["workflow and PR-number group"]
    ADMIT -->| "reserved branch or nonempty proof variable" | PROTECTED
    PRGROUP --> CANCEL["cancel-in-progress enabled"]
    PROTECTED --> NO_CANCEL["cancel-in-progress disabled"]
    PRGROUP --> CI["CI jobs"]
    PROTECTED --> CI
```

Sources: [.github/workflows/ci.yml:3-13](), [docs/ci-proof-controls.md:9-35]()

## Pull-request validation and merge queue

`PR Validation` runs for pull-request events `opened`, `edited`, `labeled`, `unlabeled`, `synchronize`, and `reopened`, and for merge-group `checks_requested` events. Its workflow permissions are read-only for contents, issues, and pull requests. [.github/workflows/pr-check.yml:1-13]()

The visible `check-issue-reference` job checks the pull-request body for closing or reference phrases followed by an issue number. It accepts `Closes`, `Fixes`, `Resolves`, or `Refs`; when a repository is specified in a reference, the workflow rejects references outside the current repository and `Gentleman-Programming/engram`. For merge groups, it imports `merge-queue.mjs`, calls `resolveAssociatedPullRequests`, and validates the associated pull requests through `aggregatePullRequestResults`. Pull-request events validate the event’s individual pull request directly. [.github/workflows/pr-check.yml:43-97]()

The merge-queue tests demonstrate why queue-aware resolution is used: the helper reads the queue for the requested base branch, handles pagination, obtains pull requests from queue entries, and aggregates validation failures. The tests also exercise malformed references, missing queue tails, empty queues, malformed pagination, and API failures. [.github/scripts/merge-queue.test.mjs:4-10](), [.github/scripts/merge-queue.test.mjs:65-149](), [.github/scripts/merge-queue.test.mjs:151-169]()

The visible start of `check-issue-approved` names the check as “Check Issue Has status:approved” and makes it depend on `check-issue-reference`. The excerpt does not include that job’s validation implementation, so this page does not specify its API calls or detailed approval-validation rules. [.github/workflows/pr-check.yml:119-134]()

### From merge-group event to policy validator

This diagram connects the merge-queue domain names to the workflow and helper symbols that implement the visible validation path. [.github/workflows/pr-check.yml:43-97](), [.github/scripts/merge-queue.test.mjs:4-10](), [.github/scripts/merge-queue.test.mjs:65-92]()

**Diagram: merge-queue issue-reference validation**

```mermaid
flowchart LR
    EVENT["merge_group checks_requested"] --> PRCHECK["pr-check.yml"]
    PRCHECK --> REF["check-issue-reference"]
    REF --> RESOLVE["resolveAssociatedPullRequests"]
    RESOLVE --> QUEUE["GitHub mergeQueue entries"]
    QUEUE --> PULLS["GitHub pulls.get"]
    PULLS --> AGG["aggregatePullRequestResults"]
    AGG --> VALIDATE["issuePattern and validate"]
    VALIDATE --> RESULT["core.setFailed when failures remain"]
```

Sources: [.github/workflows/pr-check.yml:43-97](), [.github/scripts/merge-queue.test.mjs:4-10](), [.github/scripts/merge-queue.test.mjs:65-92](), [.github/scripts/merge-queue.test.mjs:151-169]()

## Issue-first contribution policy

Engram documents an issue-first workflow: find the canonical issue, investigate proportionally, obtain approval, implement, then review and merge. The contribution guide says every change starts with an approved issue and a real assignee before implementation. It also distinguishes maintainer approval from CI: maintainers assess the evidence, while CI checks approval and assignment and cannot prevent a noncompliant pull request from being opened. [CONTRIBUTING.md:3-13](), [CONTRIBUTING.md:39-53]()

The contribution guide requires contributors to link the approved issue in the pull-request body using `Closes #N` or `Refs #N`, and to add exactly one `type:*` label to the pull request. The PR validation workflow’s visible reference check accepts the corresponding `Closes`, `Fixes`, `Resolves`, or `Refs` terms. [CONTRIBUTING.md:55-63](), [.github/workflows/pr-check.yml:60-74]()

For newly opened issues, the documented fallback behavior adds `status:needs-review` only when no `status:*` label exists. When no `type:*` label exists, it recovers a type only when the issue body uniquely matches required headings from a current form, outside fenced code. The fallback preserves existing labels and does not infer approval, priority, or effort; it does not backfill existing issues or react to later edits or label removals. [CONTRIBUTING.md:26-37]()

### Issue-first workflow: policy inputs and checks

This diagram links the contributor-facing policy to the visible PR validation check. It intentionally does not model the internals of issue approval or assignment validation, which are not shown in the supplied workflow excerpt. [CONTRIBUTING.md:39-63](), [.github/workflows/pr-check.yml:43-53](), [.github/workflows/pr-check.yml:119-134]()

**Diagram: issue-first change flow**

```mermaid
flowchart LR
    ISSUE["canonical issue"] --> EVIDENCE["proportional investigation evidence"]
    EVIDENCE --> APPROVAL["maintainer applies status:approved"]
    APPROVAL --> OWNER["issue has real assignee"]
    OWNER --> CHANGE["implementation and pull request"]
    CHANGE --> BODY["Closes or Refs issue reference"]
    BODY --> REF_CHECK["check-issue-reference"]
    CHANGE --> LABEL["exactly one type:* pull-request label"]
    REF_CHECK --> APPROVED_CHECK["check-issue-approved"]
```

Sources: [CONTRIBUTING.md:39-63](), [.github/workflows/pr-check.yml:43-53](), [.github/workflows/pr-check.yml:119-134]()

## Label policy

The contributor workflow requires exactly one `type:*` label on a pull request, and the merge-queue tests import `loadLabelPolicy` and `validateLabels` from `.github/scripts/label-policy.mjs`. The tests exercise aggregation of label-validation results across multiple pull requests, including an example where `type:chore` is present and another where only `size:exception` is present. The supplied excerpts do not show the canonical label definitions or the complete validation rules, so those specifics are not inferred here. [CONTRIBUTING.md:55-63](), [.github/scripts/merge-queue.test.mjs:4-10](), [.github/scripts/merge-queue.test.mjs:171-178]()

Sources: [CONTRIBUTING.md:55-63](), [.github/scripts/merge-queue.test.mjs:4-10](), [.github/scripts/merge-queue.test.mjs:171-178]()

## CI proof controls and workflow-contract tests

The proof-control documentation explicitly characterizes the manual-release controls as dormant and default-off, not hosted gate evidence. It states that local models do not establish native provenance, required-gate selection, or queue safety. Polling waits for an explicit release; elapsed time is not treated as a witness. [docs/ci-proof-controls.md:1-7]()

The documented workflow-admission guard isolates runs when the raw `vars.ISSUE_CI_PROOF_CI` value is nonempty or the pull-request head branch starts with `ci/proof-`. Protected runs receive unique workflow-namespaced `run_id`/`run_attempt` groups with cancellation disabled. The documentation stresses that local tests check expression shape and a limited routing model, not hosted admission, cancellation, or scheduling guarantees. [docs/ci-proof-controls.md:9-47]()

The `PR Validation` issue-reference check also contains a selected proof-manifest adapter path. For pull-request events, it parses `ENGRAM_CI_PROOF_MANIFEST`, builds a selector containing repository, PR number, head SHA, action, checkout, and phase, and invokes `createGitHubProof` only when the configured target matches that selector. [.github/workflows/pr-check.yml:99-115]()

`ci-technical-contracts.test.mjs` checks that `policy-helper-tests` runs both the technical-contract test and the `.github/scripts/issue-*.test.mjs` test glob. Its visible checks also assert selected `race-tests` wiring, including the test command, pinned cache actions, cache identity inputs, and the save predicate that restricts cache writes to successful pushes to trusted `main`. [.github/scripts/ci-technical-contracts.test.mjs:6-16](), [.github/scripts/ci-technical-contracts.test.mjs:18-34](), [.github/scripts/ci-technical-contracts.test.mjs:91-107]()

The issue-refresh router has a separate structural test suite. The tests require the workflow to subscribe only to `issues` labeled/unlabeled events, to dispatch only for the `status:approved` label on an issue rather than a pull request, and to use empty workflow permissions with the minimum repository Actions capability scoped to one job. The tests also check trusted workflow-SHA checkout and dispatch through `issue-refresh-dispatch.mjs`. [.github/scripts/issue-refresh-router-workflow.test.mjs:12-46]()

### Proof-control boundary and local evidence

This diagram connects the documented natural-language control boundary to the named workflow and test entities. Local structural tests are evidence about source wiring; they are not evidence that a hosted run received a required check or that GitHub applied a particular queue or cancellation outcome. [docs/ci-proof-controls.md:1-7](), [docs/ci-proof-controls.md:28-47](), [.github/workflows/pr-check.yml:99-115](), [.github/scripts/ci-technical-contracts.test.mjs:6-16]()

**Diagram: proof controls and verification boundary**

```mermaid
flowchart TD
    MANIFEST["ENGRAM_CI_PROOF_MANIFEST"] --> SELECTOR["PR selector: repo, prNumber, head, action, checkout, phase"]
    SELECTOR --> MATCH["proofConfig.target selector match"]
    MATCH --> ADAPTER["createGitHubProof"]
    ADAPTER --> PROOF["proof adapter completion"]
    CONTRACTS["ci-technical-contracts.test.mjs"] --> SOURCECHECK["local workflow source checks"]
    ROUTERTEST["issue-refresh-router-workflow.test.mjs"] --> ROUTERCHECK["router event and permission checks"]
    SOURCECHECK --> LIMIT["not hosted gate or queue proof"]
    ROUTERCHECK --> LIMIT
    PROOF --> LIMIT
```

Sources: [docs/ci-proof-controls.md:1-7](), [docs/ci-proof-controls.md:28-47](), [.github/workflows/pr-check.yml:99-115](), [.github/scripts/ci-technical-contracts.test.mjs:6-16](), [.github/scripts/issue-refresh-router-workflow.test.mjs:12-46]()

## Race-test cache identity and write policy

The visible `race-tests` job uses an explicit restore/save cache pair rather than relying on `setup-go`’s implicit cache. Before restore, its `race-cache` step validates scalar inputs, the tested revision, Go target and CGO settings, compiler identity, and absolute cache paths. It computes a compatibility descriptor from runner, toolchain, dependency, compiler, and race-mode inputs, then derives a prefix and a primary key that includes the tested revision. [.github/workflows/ci.yml:55-106]()

The restore action uses the generated primary key and the compatibility prefix as its restore key. The full race suite runs after restore. The save action is conditional: it runs only after success on a push to `refs/heads/main` in `Gentleman-Programming/engram`, and only when restore was not an exact hit. [.github/workflows/ci.yml:108-128]()

The CI contract tests encode the same safety properties: the restore and save actions must be uniquely owned by `race-tests`; the save predicate must match the trusted-main expression; and the cache identity must include toolchain and compiler inputs as well as `github.sha`. [.github/scripts/ci-technical-contracts.test.mjs:36-89](), [.github/scripts/ci-technical-contracts.test.mjs:91-107]()

Sources: [.github/workflows/ci.yml:55-128](), [.github/scripts/ci-technical-contracts.test.mjs:36-89](), [.github/scripts/ci-technical-contracts.test.mjs:91-107]()

## Platform and scanner coverage visible in the supplied excerpts

The supplied `CI` excerpt shows a separate native macOS ARM64 job beginning at `macos-native-tests`, with a `macos-15` runner and a read-only contents permission. The documentation describes native macOS and Windows test lanes as initially non-required or observational coverage, and warns that non-required does not mean failures are ignored. [.github/workflows/ci.yml:130-169](), [docs/ci-macos.md:83-99](), [.github/scripts/windows-suite.test.mjs:10-23]()

The CI technical-contract tests identify independent scanner jobs as part of the workflow’s change history, but the excerpt does not name those jobs or show their scanner commands. Likewise, stale-issue and Dependabot automation files are listed in the supplied file inventory without their contents. Their triggers, implementation, and policy are therefore not specified here. [.github/scripts/issue-refresh-router-workflow.test.mjs:48-60]()

Sources: [.github/workflows/ci.yml:130-169](), [docs/ci-macos.md:83-99](), [.github/scripts/windows-suite.test.mjs:10-23](), [.github/scripts/issue-refresh-router-workflow.test.mjs:48-60]()

---

# Page: Agent Skills and Contributor Playbooks

# Agent Skills and Contributor Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/label-policy.test.mjs](.github/scripts/label-policy.test.mjs)
- [.github/scripts/merge-queue.mjs](.github/scripts/merge-queue.mjs)
- [.github/scripts/pr-size-notice.mjs](.github/scripts/pr-size-notice.mjs)
- [.github/scripts/pr-size-notice.test.mjs](.github/scripts/pr-size-notice.test.mjs)
- [.github/scripts/transient-artifacts.mjs](.github/scripts/transient-artifacts.mjs)
- [.github/scripts/transient-artifacts.test.mjs](.github/scripts/transient-artifacts.test.mjs)
- [.github/workflows/pr-label-check.yml](.github/workflows/pr-label-check.yml)
- [.github/workflows/pr-size-notice.yml](.github/workflows/pr-size-notice.yml)
- [.github/workflows/transient-artifacts.yml](.github/workflows/transient-artifacts.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [docker-compose.beta.yml](docker-compose.beta.yml)
- [docker-compose.cloud.yml](docker-compose.cloud.yml)
- [docs/BETA_TESTING.md](docs/BETA_TESTING.md)
- [docs/codebase/maintainer-playbook.md](docs/codebase/maintainer-playbook.md)
- [docs/contribution-policy-transition.md](docs/contribution-policy-transition.md)
- [scripts/workflow_actions_test.go](scripts/workflow_actions_test.go)
- [skills/branch-pr/SKILL.md](skills/branch-pr/SKILL.md)
- [skills/commit-hygiene/SKILL.md](skills/commit-hygiene/SKILL.md)
- [skills/issue-creation/SKILL.md](skills/issue-creation/SKILL.md)
- [skills/testing-coverage/SKILL.md](skills/testing-coverage/SKILL.md)

</details>



## Purpose and scope

This page describes how Engram directs AI contributors and human contributors to task-specific guidance. It covers the skill index in `AGENTS.md`, the documented issue and pull-request workflows, and the automated checks represented in the supplied repository files. [AGENTS.md:1-38](); [skills/issue-creation/SKILL.md:1-41](); [skills/branch-pr/SKILL.md:1-45]()

The available skill details are uneven: `AGENTS.md` provides trigger descriptions for the skill catalog, while the supplied full skill contents cover issue creation and branch/PR preparation. This page documents other skills only to the extent their index entries support it. [AGENTS.md:16-38](); [skills/issue-creation/SKILL.md:1-41](); [skills/branch-pr/SKILL.md:1-45]()

Sources: [AGENTS.md:1-38](); [skills/issue-creation/SKILL.md:1-41](); [skills/branch-pr/SKILL.md:1-45]()

## Skill system: index, triggers, and loading

`AGENTS.md` is the repository’s agent skills index. It directs contributors to read `CONTRIBUTING.md`, notes that the contribution-policy transition is pre-cutover and not active, and instructs contributors to load relevant skills before writing code. Its usage steps are: match a task to a trigger, read the corresponding `SKILL.md`, follow its rules, and load multiple skills when needed. [AGENTS.md:1-14]()

The index maps task types to skill names and file paths. Its trigger column functions as the task-to-guidance lookup; it does not establish that only one skill can apply. For example, a server route change matches `engram-server-api`, while a behavior change also matches `engram-testing-coverage`; a TUI change can match both `engram-tui-quality` and `gentleman-bubbletea`. [AGENTS.md:31-38]()

| Skill | Indexed trigger | Path |
|---|---|---|
| `engram-architecture-guardrails` | Changes affecting system boundaries, ownership, state flow, or cross-package responsibilities | `skills/architecture-guardrails/SKILL.md` [AGENTS.md:20-20]() |
| `engram-business-rules` | Changes affecting sync behavior, project controls, permissions, or memory semantics | `skills/business-rules/SKILL.md` [AGENTS.md:22-22]() |
| `engram-docs-alignment` | Code or workflow changes affecting user or contributor behavior | `skills/docs-alignment/SKILL.md` [AGENTS.md:26-26]() |
| `engram-memory-protocol` | Decisions, bug fixes, discoveries, preferences, or session closure | `skills/memory-protocol/SKILL.md` [AGENTS.md:28-28]() |
| `engram-tui-quality` | Changes to model, update, view, navigation, or rendering | `skills/tui-quality/SKILL.md` [AGENTS.md:34-34]() |
| `engram-project-structure` | Creating files, packages, handlers, templates, styles, or tests | `skills/project-structure/SKILL.md` [AGENTS.md:31-31]() |
| `engram-server-api` | Route, handler, payload, or status-code modifications | `skills/server-api/SKILL.md` [AGENTS.md:32-32]() |
| `engram-testing-coverage` | Implementing behavior changes in any package | `skills/testing-coverage/SKILL.md` [AGENTS.md:33-33]() |
| `engram-plugin-thin` | Changes to Claude, OpenCode, Pi, Gemini, or Codex plugin scripts and hooks | `skills/plugin-thin/SKILL.md` [AGENTS.md:29-29]() |
| `engram-dashboard-htmx` | Changes to htmx attributes, partial updates, forms, or server-rendered browser UI | `skills/dashboard-htmx/SKILL.md` [AGENTS.md:25-25]() |
| `engram-ui-elements` | Dashboard components or connected browsing flows | `skills/ui-elements/SKILL.md` [AGENTS.md:35-35]() |
| `engram-visual-language` | Dashboard styling, typography, spacing, or visual identity | `skills/visual-language/SKILL.md` [AGENTS.md:36-36]() |
| `engram-branch-pr` | Creating a PR, opening one, or preparing changes for review | `skills/branch-pr/SKILL.md` [AGENTS.md:21-21]() |
| `engram-issue-creation` | Creating an issue, reporting a bug, or requesting a feature | `skills/issue-creation/SKILL.md` [AGENTS.md:27-27]() |
| `engram-commit-hygiene` | Creating or reviewing commits, or cleaning up a branch | `skills/commit-hygiene/SKILL.md` [AGENTS.md:23-23]() |
| `engram-pr-review-deep` | Reviewing internal or external contributions before merge | `skills/pr-review-deep/SKILL.md` [AGENTS.md:30-30]() |
| `engram-cultural-norms` | Starting substantial work, reviewing changes, or defining team conventions | `skills/cultural-norms/SKILL.md` [AGENTS.md:24-24]() |
| `engram-backlog-triage` | Auditing issues or PRs, triaging backlog, or reviewing submissions as a maintainer | `skills/backlog-triage/SKILL.md` [AGENTS.md:37-37]() |
| `gentleman-bubbletea` | Editing Go files in installer/internal/tui, working on TUI screens, or adding UI features | `skills/gentleman-bubbletea/SKILL.md` [AGENTS.md:38-38]() |

Sources: [AGENTS.md:1-38]()

### Task selection as a guidance flow

The index’s intended flow starts with a contributor task, matches it against one or more trigger descriptions, and then loads the relevant skill files before implementation. The index does not describe a separate runtime that executes the skills; it specifies a reading and compliance workflow. [AGENTS.md:7-14]()

**Diagram: Task trigger to skill file**

```mermaid
flowchart LR
    Task["Contributor task"] --> Match["Match trigger in AGENTS.md"]
    Match --> SkillA["Read matching skills/.../SKILL.md"]
    Match --> SkillB["Read additional matching SKILL.md"]
    SkillA --> Apply["Follow loaded patterns and rules"]
    SkillB --> Apply
    Apply --> Work["Implement or review change"]
```

Sources: [AGENTS.md:7-14]()

### Natural-language triggers mapped to indexed code entities

The following mapping connects task descriptions in natural language to the exact skill identifiers and paths searchable in the repository. The associations are the trigger entries in `AGENTS.md`; they should be read as routing guidance, not as a complete specification of each skill’s detailed contents. [AGENTS.md:20-38]()

**Diagram: System names and skill file entities**

```mermaid
flowchart LR
    BoundaryTask["Change system boundaries or ownership"] --> Architecture["engram-architecture-guardrails"]
    Architecture --> ArchitectureFile["skills/architecture-guardrails/SKILL.md"]

    MemoryTask["Change memory semantics or close a session"] --> MemoryProtocol["engram-memory-protocol"]
    MemoryProtocol --> MemoryFile["skills/memory-protocol/SKILL.md"]

    TuiTask["Change model, update, view, navigation, or rendering"] --> TuiQuality["engram-tui-quality"]
    TuiQuality --> TuiFile["skills/tui-quality/SKILL.md"]
    TuiTask --> Bubbletea["gentleman-bubbletea"]
    Bubbletea --> BubbleteaFile["skills/gentleman-bubbletea/SKILL.md"]

    BehaviorTask["Change user or contributor behavior"] --> DocsAlignment["engram-docs-alignment"]
    DocsAlignment --> DocsFile["skills/docs-alignment/SKILL.md"]

    ApiTask["Change route, handler, payload, or status code"] --> ServerApi["engram-server-api"]
    ServerApi --> ApiFile["skills/server-api/SKILL.md"]
```

Sources: [AGENTS.md:20-38]()

## Skill groups and practical overlap

The index groups guidance by engineering concern. The groupings below summarize only the supplied trigger text; they do not infer rules from skill files whose contents were not provided. [AGENTS.md:20-38]()

| Concern | Skills and relationship |
|---|---|
| Architecture and business behavior | `engram-architecture-guardrails` addresses system boundaries, ownership, state flow, and cross-package responsibilities; `engram-business-rules` covers sync, project controls, permissions, and memory semantics. [AGENTS.md:20-22]() |
| Memory behavior | `engram-memory-protocol` is triggered by decisions, bug fixes, discoveries, preferences, and session closure. [AGENTS.md:28-28]() |
| UI work | `engram-tui-quality` covers TUI model/update/view/navigation/rendering; `gentleman-bubbletea` applies to Go work in the listed TUI locations and UI feature work. Dashboard work has separate HTMX, UI-elements, and visual-language triggers. [AGENTS.md:25-25](); [AGENTS.md:34-38]() |
| Interfaces and structure | `engram-server-api` covers route, handler, payload, or status-code changes; `engram-project-structure` covers creating files and repository structures such as packages, templates, styles, and tests. [AGENTS.md:31-32]() |
| Verification | `engram-testing-coverage` is triggered for behavior implementation. [AGENTS.md:33-33]() |
| Contribution lifecycle | `engram-issue-creation`, `engram-branch-pr`, `engram-commit-hygiene`, `engram-pr-review-deep`, `engram-backlog-triage`, and `engram-cultural-norms` cover distinct issue, PR, commit, review, backlog, and team-convention tasks. [AGENTS.md:21-24](); [AGENTS.md:27-30](); [AGENTS.md:37-37]() |
| Documentation consistency | `engram-docs-alignment` is triggered by code or workflow changes that affect user or contributor behavior. [AGENTS.md:26-26]() |
| Agent integrations | `engram-plugin-thin` applies to plugin scripts and hooks for the listed agents. [AGENTS.md:29-29]() |

A single task may cross these concerns. For example, a behavior change can involve an architectural boundary, a server API, tests, and user-facing documentation; `AGENTS.md` explicitly allows multiple skills to apply. [AGENTS.md:11-14]()

Sources: [AGENTS.md:11-14](); [AGENTS.md:20-38]()

## Issue creation playbook

`engram-issue-creation` is intended for creating GitHub issues, helping contributors file issues, and maintainer triage or approval. Its stated policy says the contribution-policy transition is pre-cutover and not active, and directs contributors to continue following the active issue-first requirements. [skills/issue-creation/SKILL.md:12-28]()

The playbook establishes four core constraints: use the matching issue template rather than a blank issue; new issues receive `status:needs-review`; `status:approved` represents maintainer acceptance of proportional evidence; and general questions belong in Discussions unless they require tracked work. [skills/issue-creation/SKILL.md:21-28]()

Its workflow moves from searching for an existing canonical tracker, through selecting a template and recording the user consequence, to maintainer triage and evidence review. It distinguishes the issue reporter’s description of consequences from the investigator’s root-cause work. For bugs, the described evidence includes current-main reproduction and root cause; high-risk work calls for approved design/non-goals and an independent review plan. [skills/issue-creation/SKILL.md:32-41]()

| Issue type | Template | Initial labels |
|---|---|---|
| Bug report | `.github/ISSUE_TEMPLATE/bug_report.yml` | `type:bug`, `status:needs-review` [skills/issue-creation/SKILL.md:47-50]() |
| Feature request | `.github/ISSUE_TEMPLATE/feature_request.yml` | `type:feature`, `status:needs-review` [skills/issue-creation/SKILL.md:110-113]() |
| Documentation improvement | Template is listed in the skill’s automatic-label table | `type:docs`, `status:needs-review` [skills/issue-creation/SKILL.md:170-177]() |
| Tracked question | `.github/ISSUE_TEMPLATE/tracked_question.yml` | `type:question`, `status:needs-review` [skills/issue-creation/SKILL.md:157-164]() |

The bug template’s required information includes existing-issue search, observed consequence, reproduction steps, expected and actual behavior, operating system, release version, and agent/client. The feature template instead asks for the observed consequence, desired outcome, affected area, and release context. [skills/issue-creation/SKILL.md:45-63](); [skills/issue-creation/SKILL.md:110-123]()

Sources: [skills/issue-creation/SKILL.md:12-41](); [skills/issue-creation/SKILL.md:45-63](); [skills/issue-creation/SKILL.md:110-123](); [skills/issue-creation/SKILL.md:157-177]()

## Branch and pull-request playbook

`engram-branch-pr` applies when creating a pull request, preparing a branch, or helping a contributor submit a PR. Its critical rules require an approved linked issue, exactly one `type:*` label, passing required checks, and use of a fork for the contributor branch while targeting the canonical repository. The skill also says not to retry a push to the canonical repository if refused, and to ask a maintainer when label permissions prevent applying the type label. [skills/branch-pr/SKILL.md:12-30]()

The documented sequence is to verify issue approval, assignment, and proportional evidence; branch from canonical `main` (`upstream/main`) with `origin` pointing to the fork; implement and verify; check changed paths against the transient-artifact policy; push to the fork and open the PR against the canonical repository; request the type label from a maintainer when needed; and wait for hosted CI before reporting its results. [skills/branch-pr/SKILL.md:34-45]()

The branch naming rule shown by the skill accepts the prefixes `feat`, `fix`, `chore`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, and `revert`, followed by a lowercase description using only letters, digits, `.`, `_`, or `-`. [skills/branch-pr/SKILL.md:49-72]()

The PR body should use the canonical template rather than duplicating its structure. The template requests a problem/result description, a closing issue reference, observed verification outcomes, and a risk section only when applicable. Both the playbook and template distinguish actual local verification from hosted CI evidence and instruct contributors to identify checks not run. [skills/branch-pr/SKILL.md:76-95](); [.github/PULL_REQUEST_TEMPLATE.md:13-39]()

| Change type | Verification guidance |
|---|---|
| Behavior change | Run a focused regression test and affected package tests; record commands and observed outcomes. [skills/branch-pr/SKILL.md:37-45](); [.github/PULL_REQUEST_TEMPLATE.md:23-33]() |
| Documentation-only change | Verify the documentation and mark local Go tests `N/A` with a reason. [skills/branch-pr/SKILL.md:40-40](); [.github/PULL_REQUEST_TEMPLATE.md:25-33]() |
| High-risk change | Include the approved design, non-goals, and independent review evidence required by `CONTRIBUTING`. [skills/branch-pr/SKILL.md:87-95]() |
| Before hosted checks complete | Report local results as local; do not describe pending GitHub CI as passed. [skills/branch-pr/SKILL.md:89-101]() |

Sources: [skills/branch-pr/SKILL.md:12-45](); [skills/branch-pr/SKILL.md:49-72](); [skills/branch-pr/SKILL.md:76-101](); [.github/PULL_REQUEST_TEMPLATE.md:13-39]()

### Natural-language contribution flow mapped to repository entities

This flow connects contributor actions to the repository’s named skill files, PR template, and label-policy workflow. The PR playbook calls for an approved issue and a type label; the workflow validates labels on PR events and merge groups using the policy module. [skills/branch-pr/SKILL.md:21-45](); [.github/PULL_REQUEST_TEMPLATE.md:19-33](); [.github/workflows/pr-label-check.yml:1-18](); [.github/workflows/pr-label-check.yml:27-63]()

**Diagram: Issue-to-PR guidance and label validation**

```mermaid
flowchart LR
    IssueTask["Create or report tracked work"] --> IssueSkill["engram-issue-creation"]
    IssueSkill --> IssueFile["skills/issue-creation/SKILL.md"]
    IssueFile --> IssueTemplate[".github/ISSUE_TEMPLATE/*"]

    PrTask["Prepare branch or open PR"] --> PrSkill["engram-branch-pr"]
    PrSkill --> PrFile["skills/branch-pr/SKILL.md"]
    PrFile --> PrTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
    PrTemplate --> LinkedIssue["Closes #N"]
    LinkedIssue --> LabelRule["Exactly one type:* label"]

    LabelRule --> Workflow[".github/workflows/pr-label-check.yml"]
    Workflow --> Policy[".github/scripts/label-policy.mjs"]
    Policy --> Result["Check PR Has type:* Label"]
```

Sources: [skills/issue-creation/SKILL.md:21-41](); [skills/branch-pr/SKILL.md:21-45](); [.github/PULL_REQUEST_TEMPLATE.md:19-33](); [.github/workflows/pr-label-check.yml:1-18](); [.github/workflows/pr-label-check.yml:27-63]()

## Maintainer-facing policy and automation

The pull-request label workflow runs for `pull_request_target` events and merge-group checks. It checks out a trusted base revision, imports `label-policy.mjs`, fetches current pull-request metadata for an individual PR, and validates its labels for the `pull-request` target. In merge-group mode, it resolves associated PRs and aggregates their validation results. [`.github/workflows/pr-label-check.yml:3-29`](); [`.github/workflows/pr-label-check.yml:31-64`]()

The label-policy tests document expected policy behavior: canonical combinations are accepted without a global maximum; missing required labels, conflicting singleton namespaces, unknown labels, and deprecated aliases are rejected; and label applicability differs between issues and pull requests. The tests also assert that namespaces and labels declare maintainer ownership and that issue templates use canonical labels. [`.github/scripts/label-policy.test.mjs:13-45`](); [`.github/scripts/label-policy.test.mjs:47-107`]()

The supplied PR template reinforces the active admission expectations: a closing issue reference is required, linked issues must be approved and assigned, exactly one canonical type label is required, and required checks must pass. It also states that the policy transition is pre-cutover/not active. [`.github/PULL_REQUEST_TEMPLATE.md:1-11`]()

Sources: [.github/workflows/pr-label-check.yml:1-63](); [.github/scripts/label-policy.test.mjs:13-107](); [.github/PULL_REQUEST_TEMPLATE.md:1-11]()

## Repository hygiene for skill-related changes

The root `.gitignore` excludes generated AI-skill symlink roots such as `.claude/skills`, `.codex/skills`, `.github/skills`, and `.gemini/skills`, and identifies those links as generated by `setup.sh`. It also excludes local binaries and development artifacts, including root release output, databases, exports, and selected editor/OS files. [`.gitignore:1-37`]()

The transient-artifact tests classify generated agent-link roots and `.atl` artifacts as paths that should not appear as added or renamed PR files, while allowing reviewed documentation and fixtures under `fixtures/`. The tests also distinguish removed artifacts from renamed destinations: deleted artifacts are permitted by the tested classifier, whereas a renamed artifact destination is checked. [`.github/scripts/transient-artifacts.test.mjs:63-110`](); [`.github/scripts/transient-artifacts.test.mjs:112-151`]()

This matters when editing skills: the indexed source files are under `skills/`, while generated per-agent links are a separate category. The ignore rules and transient-artifact tests should be consulted to avoid submitting generated links or local artifacts as source changes. [AGENTS.md:16-38](); [`.gitignore:30-36`](); [`.github/scripts/transient-artifacts.test.mjs:63-110`]()

Sources: [.gitignore:1-37](); [.github/scripts/transient-artifacts.test.mjs:63-151](); [AGENTS.md:16-38]()

## Applying the playbooks

Use `AGENTS.md` as the task router, then read each matching skill before implementation or review. For issue and PR work, follow the more detailed supplied playbooks and use the canonical issue/PR templates. For skills whose detailed contents are not included here, consult their indexed `SKILL.md` files rather than inferring rules from their names or triggers. [AGENTS.md:7-14](); [AGENTS.md:16-38](); [skills/issue-creation/SKILL.md:12-41](); [skills/branch-pr/SKILL.md:34-45]()

A practical sequence for a code change is: identify affected boundaries and behavior, load matching architecture/business/API/UI or plugin skills, load testing and documentation guidance where applicable, then use the issue-first PR workflow for review submission. This sequence combines the index’s explicit multi-skill rule with its triggers and the documented PR workflow; it is a routing aid, not an additional repository policy. [AGENTS.md:11-14](); [AGENTS.md:20-38](); [skills/branch-pr/SKILL.md:34-45]()

Sources: [AGENTS.md:7-14](); [AGENTS.md:16-38](); [skills/issue-creation/SKILL.md:12-41](); [skills/branch-pr/SKILL.md:34-45]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/doctor.go](cmd/engram/doctor.go)
- [cmd/engram/doctor_test.go](cmd/engram/doctor_test.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/DOCTOR.md](docs/DOCTOR.md)
- [docs/codebase/sync-and-cloud.md](docs/codebase/sync-and-cloud.md)
- [internal/diagnostic/checks.go](internal/diagnostic/checks.go)
- [internal/diagnostic/diagnostic_test.go](internal/diagnostic/diagnostic_test.go)
- [internal/diagnostic/registry.go](internal/diagnostic/registry.go)
- [internal/diagnostic/repair.go](internal/diagnostic/repair.go)
- [internal/diagnostic/repair_test.go](internal/diagnostic/repair_test.go)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/diagnostic.go](internal/store/diagnostic.go)
- [internal/store/diagnostic_repair_test.go](internal/store/diagnostic_repair_test.go)
- [internal/store/legacy_null_project_test.go](internal/store/legacy_null_project_test.go)
- [internal/store/session_ownership_test.go](internal/store/session_ownership_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)
- [internal/sync/git_export_content.go](internal/sync/git_export_content.go)
- [internal/sync/git_export_content_test.go](internal/sync/git_export_content_test.go)
- [internal/sync/local_edit_export_test.go](internal/sync/local_edit_export_test.go)
- [internal/sync/sync.go](internal/sync/sync.go)
- [internal/sync/sync_test.go](internal/sync/sync_test.go)

</details>



This glossary defines the codebase-specific terms, domain concepts, jargon, abbreviations, and architectural components used throughout the Engram persistent memory system.

## Core Domain Concepts

### Observation
The fundamental unit of memory in Engram. It represents a single discrete event, decision, error fix, or architectural discovery captured during an AI coding session.
*   **Implementation**: Defined in `internal/store/store.go` [internal/store/store.go:1-6]().
*   **Attributes**: Includes memory type (e.g., bugfix, decision), title, content body, topic key, scope, and normalized hashes used for deduplication.
*   **Persistence**: Stored in SQLite and indexed via FTS5 virtual tables for ranked retrieval [internal/store/store.go:3-5]().

Sources: [internal/store/store.go:1-6]()

### Session
A logical container grouping a sequence of interactions and observations between a user and an AI coding agent. Sessions maintain chronological context and track ownership.
*   **Implementation**: Sessions are managed as primary database entities with unique identifiers (`session_id`) [internal/store/store.go:69-73]().
*   **Lifecycle**: Controlled through protocol tools such as session start, end, and summary generation [internal/mcp/mcp.go:1-14]().

Sources: [internal/store/store.go:69-73](), [internal/mcp/mcp.go:1-14]()

### Topic Key
A stable, human-readable namespaced identifier (typically formatted as `family/topic`) used to group evolving observations [internal/mcp/mcp.go:75-75](). Instead of creating duplicate memories for the same component, agents use topic keys to perform upsert operations.
*   **Helper**: `store.SuggestTopicKey` generates consistent keys using family-based heuristics [internal/mcp/mcp.go:75-75]().

Sources: [internal/mcp/mcp.go:75-75]()

### Scope
A visibility tier separating memories by accessibility and reuse context.
*   **Project**: Memories tied specifically to a local repository or workspace.
*   **Personal**: Memories that persist across different projects for a specific user.
*   **Global**: Memories shared across all users and repositories.
*   **Implementation**: Captured in the observation scope field [internal/store/store_test.go:70-74]().

Sources: [internal/store/store_test.go:70-74]()

### Memory Conflict and Relations
A condition where a new memory insertion (`mem_save`) semantically overlaps or conflicts with existing entries.
*   **Conflict Surfacing**: FTS5 search identifies candidates during saves [internal/mcp/mcp.go:58-72]().
*   **Judgment**: Recorded via `mem_judge` or `mem_compare`, creating rows in the relationship tables [cmd/engram/main.go:135-144]().
*   **Deferred Application**: Unresolved relation payloads referencing missing local observations are held in `sync_apply_deferred` [internal/store/store.go:103-113]().

Sources: [internal/store/store.go:103-113](), [internal/mcp/mcp.go:58-72](), [cmd/engram/main.go:135-144]()

---

## Technical Components

### Store Module (SQLite + FTS5)
The underlying persistence engine managing all SQLite operations, full-text indexing, WAL mode configuration, and migration pathways.
*   **Location**: `internal/store/store.go` [internal/store/store.go:1-6]().
*   **Engine**: Built using `modernc.org/sqlite` with robust busy timeout handling and query size limits [internal/store/store.go:36-52]().

Sources: [internal/store/store.go:1-52]()

### MCP Server
An implementation of the Model Context Protocol exposing persistent memory tools via standard I/O (stdio) transport.
*   **Location**: `internal/mcp/mcp.go` [internal/mcp/mcp.go:1-14]().
*   **Profiles**: Supports filtering tools into operational agent sets and administrative management sets [internal/mcp/mcp.go:7-14]().

Sources: [internal/mcp/mcp.go:1-14]()

### Cloud Sync (Mutation-Based)
A replication system maintaining an append-only journal of mutations pushed to or pulled from a PostgreSQL CloudStore instance.
*   **Implementation**: Managed via autosync routines and remote transport layers [cmd/engram/main.go:33-36]().

Sources: [cmd/engram/main.go:33-36]()

### Git Sync (Chunk-Based)
Collaboration sync utilizing compressed JSONL chunks stored within a `.engram/` directory, indexed via a lightweight `manifest.json` [internal/sync/sync.go:1-20]().
*   **Design**: Avoids merge conflicts by generating immutable, append-only chunk files [internal/sync/sync.go:6-9]().

Sources: [internal/sync/sync.go:1-20]()

### Terminal User Interface (TUI)
An interactive Bubbletea-based dashboard for browsing, searching, and curating memories directly from the terminal [cmd/engram/main.go:47-50]().
*   **Implementation**: Driven by the Elm Architecture pattern (Model/Update/View) [cmd/engram/main.go:115-117]().

Sources: [cmd/engram/main.go:47-50](), [cmd/engram/main.go:115-117]()

---

## Data Flow & Architecture Diagrams

### Diagram: Natural Language to Code Entities (Write Path)
This diagram illustrates how natural language agent intents translate into SQLite store operations and synchronization queues.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["\"Remember that we use JWT for auth\""] --> T1["mem_save(title, content, type)"]
    end

    subgraph "MCPEntrypoint [internal/mcp]"
        T1 --> H1["handleSave()"]
    end

    subgraph "PersistenceSpace [internal/store]"
        H1 --> S1["Store.AddObservation()"]
        S1 --> DB1[("SQLite: observations table")]
        S1 --> DB2[("SQLite: observations_fts table")]
        S1 --> MQ["Enqueue sync_mutations"]
    end
```
Sources: [internal/mcp/mcp.go:1-14](), [internal/store/store.go:1-6]()

### Diagram: Natural Language to Code Entities (Search and Sync Path)
This diagram maps search queries and synchronization triggers to internal package functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL2["\"What did we decide about auth?\""] --> T2["mem_search(query)"]
    end

    subgraph "MCPEntrypoint [internal/mcp]"
        T2 --> H2["handleSearch()"]
    end

    subgraph "SyncSpace [internal/sync]"
        H2 --> S2["Store.Search()"]
        S2 --> FTS["FTS5 Ranked Retrieval"]
        FTS --> SM["sync.Manifest & Chunks"]
    end
```
Sources: [internal/store/store.go:1-6](), [internal/sync/sync.go:1-20]()

---

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FTS5** | SQLite Full-Text Search extension version 5 used for ranked queries. | [internal/store/store.go:3-5]() |
| **WAL** | Write-Ahead Logging mode enabling concurrent SQLite access. | [internal/store/store.go:1-6]() |
| **TEA** | The Elm Architecture (Model/Update/View) powering the Bubbletea TUI. | [cmd/engram/main.go:47-50]() |
| **Dedupe** | Content hashing strategy preventing duplicate observations. | [internal/store/store_test.go:35-36]() |
| **Compaction** | Context window reset where older LLM conversation turns are pruned. | [README.md:38-46]() |
| **Topic Upsert** | Updating or inserting an observation associated with a specific topic key. | [internal/mcp/mcp.go:75-75]() |
| **Mutation** | A discrete CRUD event logged in the synchronization journal. | [internal/sync/sync.go:102-110]() |
| **Daemon** | Background service process managed via `engram run -d` [cmd/engram/main.go:5-6](). | [cmd/engram/main.go:5-6]() |

Sources: [internal/store/store.go:1-6](), [cmd/engram/main.go:5-50](), [internal/sync/sync.go:102-110](), [README.md:38-46]()