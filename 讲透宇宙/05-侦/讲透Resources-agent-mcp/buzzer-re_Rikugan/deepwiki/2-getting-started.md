<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/clean_ctf.png](assets/clean_ctf.png)
- [ida-plugin.json](ida-plugin.json)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [plugin.json](plugin.json)
- [requirements.txt](requirements.txt)
- [rikugan/constants.py](rikugan/constants.py)
- [rikugan/providers/gemini_provider.py](rikugan/providers/gemini_provider.py)

</details>



This page guides you through the complete installation and initial setup of Rikugan, from running the installer to sending your first message to the agent. By the end of this guide, you will have Rikugan integrated into IDA Pro and/or Binary Ninja with a configured LLM provider.

For detailed platform-specific installation steps, see [Installation](#2.1). For comprehensive provider configuration, see [Initial Configuration](#2.2). For a walkthrough of the chat interface and basic interactions, see [First Steps](#2.3).

---

## Overview

Rikugan installation follows a three-stage process:

1. **Install** — Run a platform-specific installer that clones the repository and integrates it into your reverse engineering host(s)
2. **Configure** — Set up at least one LLM provider (Anthropic, OpenAI, Gemini, etc.) via the Settings Dialog
3. **Launch** — Open the chat panel with `Ctrl+Shift+I` and start interacting with the agent

The entire process typically takes 2-5 minutes depending on your network speed and whether you already have API keys.

---

## Prerequisites

Before installing Rikugan, ensure your system meets these requirements:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Host Platform** | IDA Pro 9.0+ with Hex-Rays decompiler<br/>**OR**<br/>Binary Ninja (UI mode) | At least one required; both supported |
| **Python** | 3.10 or higher | Bundled with IDA/BN; standalone not required |
| **LLM Provider** | API key or OAuth for at least one:<br/>• Anthropic (Claude)<br/>• OpenAI (GPT)<br/>• Google (Gemini)<br/>• Ollama (local)<br/>• OpenAI-compatible endpoint | See [Provider System](#5) for details |
| **Operating System** | Windows, macOS, or Linux | All three platforms supported |
| **Git** | Any recent version | Required for installation |

**Python 3.14+ on IDA Pro:** There is a known UAF bug in Shiboken that affects Python 3.14+. Rikugan includes a workaround, but Python 3.10 remains the safest option. See the [upstream report](https://community.hex-rays.com/t/ida-9-3-b1-macos-arm64-uaf-crash/646) for details.

**Sources:** [README.md:85-92](), [ida-plugin.json:19-27](), [plugin.json:23-29]()

---

## Quick Start

### Installation Command

Run the appropriate one-liner for your platform. The installer auto-detects whether you have IDA Pro, Binary Ninja, or both installed.

**Linux / macOS:**
```bash
curl -fsSL https://raw.githubusercontent.com/buzzer-re/Rikugan/main/install.sh | bash
```

**Windows (PowerShell):**
```powershell
irm https://raw.githubusercontent.com/buzzer-re/Rikugan/main/install.ps1 | iex
```

The installer performs the following actions:
1. Clones the repository to `~/.rikugan` (configurable via `RIKUGAN_DIR`)
2. Detects installed hosts (IDA Pro and/or Binary Ninja)
3. Runs host-specific integration scripts that:
   - Locate the bundled Python interpreter
   - Install Python dependencies ([requirements.txt:1-13]())
   - Symlink or copy plugin files to the host's plugin directory

**Sources:** [README.md:11-25](), [install.sh:1-219](), [install.ps1:1-211]()

---

### Installation Flow Diagram

```mermaid
graph TB
    User["User runs curl/irm"]
    MainInstaller["Main Installer<br/>(install.sh / install.ps1)"]
    Clone["Clone Repository<br/>~/.rikugan"]
    Detect["Host Detection"]
    IDAFound{"IDA Pro<br/>detected?"}
    BNFound{"Binary Ninja<br/>detected?"}
    
    IDAInstaller["install_ida.sh/bat"]
    IDAPlugin["Symlink to<br/>~/.idapro/plugins/rikugan"]
    IDADeps["Install dependencies<br/>using IDA Python"]
    
    BNInstaller["install_binaryninja.sh/bat"]
    BNPlugin["Symlink to<br/>~/.binaryninja/plugins/rikugan"]
    BNDeps["Install dependencies<br/>using BN Python"]
    
    Complete["Installation Complete"]
    
    User --> MainInstaller
    MainInstaller --> Clone
    Clone --> Detect
    Detect --> IDAFound
    Detect --> BNFound
    
    IDAFound -->|Yes| IDAInstaller
    IDAInstaller --> IDAPlugin
    IDAPlugin --> IDADeps
    
    BNFound -->|Yes| BNInstaller
    BNInstaller --> BNPlugin
    BNPlugin --> BNDeps
    
    IDADeps --> Complete
    BNDeps --> Complete
```

**Sources:** [install.sh:158-219](), [install.ps1:150-211]()

---

## First Launch Workflow

Once installed, Rikugan is accessible from within your reverse engineering host. This diagram shows the initialization sequence from hotkey press to active chat interface:

```mermaid
sequenceDiagram
    participant User
    participant Host as "IDA Pro / Binary Ninja"
    participant Plugin as "rikugan_plugin.py /<br/>rikugan_binaryninja.py"
    participant Config as "ConfigManager"
    participant UI as "RikuganPanelCore"
    participant Settings as "SettingsDialog"
    
    User->>Host: Press Ctrl+Shift+I
    Host->>Plugin: plugin_loaded() / init()
    
    Plugin->>Config: Load config.json
    Config-->>Plugin: Provider configs
    
    alt No providers configured
        Plugin->>Settings: show()
        Settings->>User: "Configure at least one provider"
        User->>Settings: Enter API key, select model
        Settings->>Config: save()
    end
    
    Plugin->>UI: __init__(host_integration)
    UI->>UI: Create multi-tab layout
    UI->>UI: Initialize SessionController
    UI->>Host: Show as dockable widget
    
    Host-->>User: Chat panel visible
```

**Sources:** [rikugan/constants.py:11](), [README.md:38]()

---

## Post-Installation Verification

After installation, verify Rikugan is correctly integrated:

### In IDA Pro
1. Launch IDA Pro and open any database (or create a new one)
2. Press **`Ctrl+Shift+I`** or navigate to **View → Open subviews → Rikugan**
3. The Rikugan chat panel should appear as a dockable widget

### In Binary Ninja
1. Launch Binary Ninja and open any binary
2. Press **`Ctrl+Shift+I`** or navigate to **Plugins → Rikugan → Show Panel**
3. The Rikugan sidebar should appear on the right side of the window

### Common Issues

| Issue | Solution |
|-------|----------|
| Plugin doesn't load | Check that symlink was created correctly in `~/.idapro/plugins/` or `~/.binaryninja/plugins/` |
| Import errors on startup | Manually install dependencies: `<host_python> -m pip install -r ~/.rikugan/requirements.txt` |
| No providers available | Open Settings Dialog (gear icon) and configure at least one LLM provider |
| Hotkey doesn't work | Check **View** menu for manual activation, or reassign hotkey in host settings |

**Sources:** [rikugan/constants.py:11](), [plugin.json:31-35]()

---

## Configuration Paths

Rikugan stores its configuration and persistent data in these locations:

```mermaid
graph LR
    subgraph "Configuration Directory"
        ConfigRoot["~/.config/rikugan<br/>(Linux/macOS)<br/>%APPDATA%/rikugan<br/>(Windows)"]
        ConfigJSON["config.json<br/>Provider settings"]
        Checkpoints["checkpoints/sessions/<br/>Auto-saved sessions"]
        MCPConfig["mcp.json<br/>MCP server configs"]
        Skills["skills/<br/>Custom skill definitions"]
    end
    
    subgraph "Database-Specific"
        DBPath["Binary database location"]
        Memory["RIKUGAN.md<br/>Persistent memory"]
    end
    
    ConfigRoot --> ConfigJSON
    ConfigRoot --> Checkpoints
    ConfigRoot --> MCPConfig
    ConfigRoot --> Skills
    
    DBPath --> Memory
```

| Path | Purpose | Schema Version |
|------|---------|----------------|
| `~/.config/rikugan/config.json` | Provider configurations, UI preferences | `CONFIG_SCHEMA_VERSION = 2` ([constants.py:25]()) |
| `~/.config/rikugan/checkpoints/sessions/` | Auto-saved session history (JSON) | `SESSION_SCHEMA_VERSION = 1` ([constants.py:26]()) |
| `<database_dir>/RIKUGAN.md` | Persistent facts learned during analysis | Markdown (unversioned) |
| `~/.config/rikugan/mcp.json` | MCP server definitions | JSON (see [MCP Integration](#6.4)) |
| `~/.config/rikugan/skills/` | Custom skill Markdown files | YAML frontmatter + Markdown |

**Sources:** [rikugan/constants.py:14-31](), [README.md:62]()

---

## Minimal Configuration Example

To get started quickly, you need only configure a single LLM provider. Here's the minimal `config.json` structure:

```json
{
  "schema_version": 2,
  "providers": {
    "anthropic": {
      "api_key": "sk-ant-...",
      "model": "claude-opus-4-20250514"
    }
  },
  "default_provider": "anthropic",
  "default_max_tokens": 16384,
  "default_temperature": 0.2
}
```

**You do not need to create this file manually.** The Settings Dialog ([Initial Configuration](#2.2)) provides a GUI for all configuration options.

**Sources:** [rikugan/constants.py:18-20](), [rikugan/constants.py:25]()

---

## Dependency Installation Details

The host-specific installers automatically install these Python packages using the bundled interpreter:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `anthropic` | `>= 0.39.0` | Claude API client (OAuth + streaming) |
| `openai` | `>= 1.50.0` | OpenAI and compatible endpoints |
| `google-genai` | `>= 1.0.0` | Gemini API client |
| `mcp` | `>= 1.0.0` | Multi-Client Protocol for external tools |
| `tomli` | `>= 2.0.0` | TOML parsing (Python <3.11 compatibility) |
| `ida-domain` | `>= 0.1.0` | IDA-specific deobfuscation (optional) |

These dependencies are defined in [requirements.txt:1-13]() and mirrored in [ida-plugin.json:20-27]() and [plugin.json:24-29]().

**Sources:** [requirements.txt:1-13](), [ida-plugin.json:20-27](), [plugin.json:24-29]()

---

## Next Steps

Once installation is complete:

1. **Configure Providers** — Follow [Initial Configuration](#2.2) to set up your preferred LLM(s) and adjust defaults
2. **First Interaction** — Follow [First Steps](#2.3) to open the chat panel and send your first message
3. **Explore Tools** — Read the [Tool System](#6) documentation to understand what the agent can do
4. **Try Advanced Features** — Experiment with [Exploration Mode](#7.1), [Natural Language Patches](#7.2), and [Skills](#7.4)

For troubleshooting and advanced installation scenarios (manual setup, custom Python paths, etc.), refer to the full [Installation](#2.1) documentation.

**Sources:** [README.md:25]()

---

