<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [pkg/npm/README.md](pkg/npm/README.md)

</details>



This page provides a concise, high-level introduction to setting up and using `codebase-memory-mcp`. It covers the main phases of the initial setup: installation of the native executable, integration with AI coding clients, and the first indexing of your code project. For detailed platform-specific instructions, rich configuration examples, and instructions on your preferred client, please refer to the linked child pages.

The main child pages for step-by-step guidance are:
- [Installation](#2.1) — how to obtain the binary, platform support, installation commands, and package managers.
- [Integrating with AI Clients](#2.2) — configured support for 45 client surfaces including Claude Code, Codex CLI, Cursor, VS Code, and more.
- [First Index and Basic Usage](#2.3) — how to index your first project, index modes, query basics, and interacting via CLI or assistant.

---

## Prerequisites

Make sure your environment meets these requirements before installing:

| Requirement     | Details                                                    | Verification                     |
|-----------------|------------------------------------------------------------|---------------------------------|
| **Supported OS**| Linux (amd64, ARM64), macOS (Intel & Apple Silicon), Windows (amd64) | `uname -a` or PowerShell system info |
| **Disk space**  | ~20 MB for binary plus additional space for index data    | `df -h`                         |
| **Shell**       | POSIX: bash, zsh, fish; PowerShell for Windows            | `$SHELL` environment or PowerShell prompt |
| **AI Clients**  | 45 supported agent surfaces including Claude Code, Zed, Cursor, etc. | N/A                             |

`codebase-memory-mcp` is distributed as a single static binary with no external runtime dependencies. It embeds an SQLite graph database internally, requiring no network connectivity nor API keys during operation [README.md:17-19](). 

---

## Setup Workflow Overview

The initial setup proceeds in three coordinated phases:

1. **Binary Installation**  
   Download and verify the platform-specific static executable and supporting assets. The installer script also adjusts your environment `$PATH` as needed for easy command access.

2. **AI Client Integration**  
   Automatic detection of supported AI coding clients is performed, with documented MCP server registration and lifecycle hook installation customized per client.

3. **First Project Indexing**  
   Build a persistent knowledge graph of your codebase stored locally in SQLite. This unlocks extremely fast structural queries for AI assistants or CLI tools.

These phases are orchestrated transparently via the `install` command, or through platform-appropriate one-line installers (`install.sh` on macOS/Linux, `install.ps1` on Windows).

### High-Level System Entry Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs `install` command or script"]
    end

    subgraph "Code Entity Space"
        Script["install.sh / install.ps1"]
        Main["main.c (command routing)"]
        CBM_CMD_INSTALL["cbm_cmd_install()"]
        DETECT_AGENTS["cbm_detect_agents()"]
    end

    User --> Script
    Script --> Main
    Main --> CBM_CMD_INSTALL
    CBM_CMD_INSTALL --> DETECT_AGENTS
```

*This diagram illustrates the control flow from the user's installation command through the native installation scripts and internal command handlers.*

Sources: [README.md:44-82](), [install.sh:1-221](), [install.ps1:1-180](), [pkg/go/cmd/codebase-memory-mcp/main.go:60-76]()

---

## Phase 1: Binary Setup

The installer securely downloads a verified static binary tailored to your platform architecture and installs it into a local user directory for convenience.

| Platform     | Default Install Location                      | How `$PATH` is updated                         |
|--------------|----------------------------------------------|------------------------------------------------|
| macOS/Linux  | `~/.local/bin`                               | Exporting PATH in supported shell rc files    |
| Windows      | `%LOCALAPPDATA%\Programs\codebase-memory-mcp` | Modifies user environment PATH via PowerShell |

The install script performs platform detection, HTTPS download, SHA-256 checksum verification, and shell-specific environment setup to ensure `codebase-memory-mcp` is in your command path [install.sh:175-210]().

Verify installation success by checking the installed binary version:

```bash
codebase-memory-mcp --version
```

---

## Phase 2: MCP Registration (AI Client Integration)

Following binary installation, the system auto-detects from 45 documented AI client surfaces including Claude Code, Codex CLI, VS Code, Cursor, Zed, and more. The `install` command writes the appropriate MCP server entry points into client config files and installs lifecycle hooks safely restricting permissions [README.md:37-39]().

### Client Integration Workflow Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        Editor["Installed AI Coding Editor or Client"]
    end

    subgraph "Code Entity Space"
        INSTALL_CMD["cbm_cmd_install()"]
        UPSERT_CODEX["cbm_upsert_codex_mcp()"]
        INSTALL_EDITOR["cbm_install_editor_mcp()"]
        CLAUDE_HOOKS["cbm_upsert_claude_hooks()"]
    end

    Editor -- "Detected by installer" --> INSTALL_CMD
    INSTALL_CMD --> UPSERT_CODEX
    INSTALL_CMD --> INSTALL_EDITOR
    INSTALL_CMD --> CLAUDE_HOOKS
```

*This shows detection of installed editors triggering client-specific MCP configuration and hook installation functions.*

Sources: [README.md:103-105](), [pkg/npm/README.md:32-38]()

---

## Phase 3: First Index and Basic Usage

After setup, you can initiate your first indexing pass to generate the knowledge graph stored inside an embedded SQLite database. This graph represents parsed code elements (functions, classes, calls, HTTP routes, and more), enabling sub-millisecond structural queries for AI-coded assistance or CLI tool use [README.md:33](), [pkg/npm/README.md:64-64]().

Typically, querying or indexing a project begins with the voice or textual command **"Index this project"** via your integrated AI assistant. Alternatively, use CLI commands:

```bash
# List indexed projects
codebase-memory-mcp cli list_projects

# Index a local repository path
codebase-memory-mcp cli index_repository '{"repo_path": "/path/to/repo"}'

# Launch built-in 3D graph visualization UI:
codebase-memory-mcp --ui=true --port=9749
```

Sources: [README.md:49-52](), [pkg/npm/README.md:52-57]()

---

## Keeping Your Installation Updated

Periodically update your installation to get the latest features and fixes by running the `update` subcommand. It fetches and verifies the newest binary safely:

```bash
codebase-memory-mcp update
```

---

## Summary

This chapter outlined the essential steps to start using `codebase-memory-mcp`:

- **Installation**: Secure, platform-sensitive binary setup with minimal manual steps.  
- **Client Integration**: Automatic detection and configuration of 45 AI coding clients with documented MCP endpoints and lifecycle hooks.  
- **First Index and Queries**: Building a persistent knowledge graph enabling ultra-fast structural code queries.

For in-depth instructions and platform-specific commands, please consult these child pages:

- [Installation](#2.1)  
- [Integrating with AI Clients](#2.2)  
- [First Index and Basic Usage](#2.3)  

---

Sources:  
[README.md:1-86](), [install.sh:1-221](), [install.ps1:1-180](), [pkg/go/cmd/codebase-memory-mcp/main.go:1-215](), [pkg/npm/README.md:1-97]()

---

