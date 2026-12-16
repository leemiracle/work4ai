<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)
- [uv.lock](uv.lock)

</details>



This page covers the installation of `reverse-api-engineer`, dependency management, post-installation configuration, and environment setup. For information about actually using the tool once installed, see [Usage Guide](#3). For contributing to the project as a developer, see [Development Guide](#9).

---

## Prerequisites

Before installing `reverse-api-engineer`, ensure your system meets the following requirements:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Python | 3.11+ | Python 3.11, 3.12, or 3.13 supported |
| Package Manager | uv or pip | uv recommended for faster installs |
| Operating System | Linux, macOS, Windows | Playwright browsers support all platforms |

**Python Version Enforcement**: The package strictly requires Python 3.11 or higher, as specified in [pyproject.toml:6]().

Sources: [pyproject.toml:6](), [README.md:488]()

---

## Installation Methods

The tool can be installed as a standard Python package using either `uv` (recommended) or `pip`. The installation comes in multiple variants depending on which features you need.

### Installation Decision Flow

```mermaid
flowchart TB
    Start["Installation Decision"]
    
    UseUV{"Use uv?"}
    NeedAgent{"Need Agent Mode?"}
    NeedPricing{"Need Extended Pricing?"}
    NeedCollector{"Need Collector Mode?"}
    
    BasicUV["uv tool install reverse-api-engineer"]
    AgentUV["uv tool install 'reverse-api-engineer[agent]'<br/>+ browser-use from git"]
    PricingUV["uv tool install 'reverse-api-engineer[pricing]'"]
    CollectorUV["uv tool install 'reverse-api-engineer[collector]'"]
    
    BasicPip["pip install reverse-api-engineer"]
    AgentPip["pip install 'reverse-api-engineer[agent]'<br/>+ browser-use from git"]
    PricingPip["pip install 'reverse-api-engineer[pricing]'"]
    CollectorPip["pip install 'reverse-api-engineer[collector]'"]
    
    PlaywrightInstall["playwright install chromium"]
    
    Start --> UseUV
    
    UseUV -->|Yes| NeedAgent
    UseUV -->|No| NeedAgent
    
    NeedAgent -->|Yes, with uv| AgentUV
    NeedAgent -->|Yes, with pip| AgentPip
    NeedAgent -->|No, with uv| BasicUV
    NeedAgent -->|No, with pip| BasicPip
    
    BasicUV --> NeedPricing
    BasicPip --> NeedPricing
    AgentUV --> NeedPricing
    AgentPip --> NeedPricing
    
    NeedPricing -->|Yes| PricingUV
    NeedPricing -->|Yes| PricingPip
    NeedPricing -->|No| NeedCollector
    
    PricingUV --> NeedCollector
    PricingPip --> NeedCollector
    
    NeedCollector -->|Yes| CollectorUV
    NeedCollector -->|Yes| CollectorPip
    NeedCollector -->|No| PlaywrightInstall
    
    CollectorUV --> PlaywrightInstall
    CollectorPip --> PlaywrightInstall
```

Sources: [README.md:59-103]()

### Using uv (Recommended)

The `uv` package manager provides faster installation and better dependency resolution. The package is installed as a standalone tool that can be invoked via `reverse-api-engineer`.

**Basic Installation:**
```bash
uv tool install reverse-api-engineer
```

**With Agent Mode Support:**
```bash
uv tool install 'reverse-api-engineer[agent]' \
  --with 'browser-use @ git+https://github.com/browser-use/browser-use.git@49a345fb19e9f12befc5cc1658e0033873892455'
```

**With Extended Pricing Support:**
```bash
uv tool install 'reverse-api-engineer[pricing]'
```

**With Collector Mode Support:**
```bash
uv tool install 'reverse-api-engineer[collector]'
```

The `agent` extra includes the `stagehand` library but requires `browser-use` to be installed separately from the specific git commit, as PyPI does not allow git dependencies in package metadata.

Sources: [README.md:61-68](), [README.md:86-96](), [pyproject.toml:38-50]()

### Using pip

Standard `pip` installation is also supported for environments without `uv`.

**Basic Installation:**
```bash
pip install reverse-api-engineer
```

**With Agent Mode Support:**
```bash
pip install 'reverse-api-engineer[agent]'
pip install git+https://github.com/browser-use/browser-use.git@49a345fb19e9f12befc5cc1658e0033873892455
```

**With Extended Pricing Support:**
```bash
pip install 'reverse-api-engineer[pricing]'
```

**With Collector Mode Support:**
```bash
pip install 'reverse-api-engineer[collector]'
```

Sources: [README.md:70-78]()

### Optional Extras Explained

The package defines three optional dependency groups in [pyproject.toml:38-50]():

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `agent` | Enables Agent Mode with AI-driven browser automation | `stagehand` (browser-use must be installed separately) |
| `pricing` | Extends cost tracking to 100+ models via LiteLLM | `litellm>=1.0.0` |
| `collector` | Enables Collector Mode for web data extraction | `markdownify>=0.12.0`, `beautifulsoup4>=4.12.0` |

**Why browser-use is separate**: PyPI package metadata does not support git dependencies, so `browser-use` must be installed as a separate command referencing the specific commit hash that includes HAR recording support.

Sources: [pyproject.toml:38-50](), [README.md:86-103]()

---

## Post-Installation Steps

### Browser Installation

After installing the Python package, Playwright browsers must be installed separately. This is a required step for all modes that involve browser automation (Manual, Agent, Auto).

```bash
playwright install chromium
```

This command downloads the Chromium browser binary that Playwright uses. The `chromium` browser is sufficient for all use cases. The tool uses Playwright version `>=1.40.0` as specified in [pyproject.toml:24]().

**Why is this separate?** Playwright requires platform-specific browser binaries that cannot be bundled in a Python wheel. The `playwright install` command downloads the correct binary for your OS.

Sources: [README.md:81-84](), [pyproject.toml:24]()

### Verifying Installation

After installation, verify that the tool is correctly installed by checking the version:

```bash
reverse-api-engineer --version
```

This should display the current version. The CLI entry point is defined in [pyproject.toml:57-58]() as `reverse_api.cli:main`.

The version is read dynamically from package metadata in [src/reverse_api/__init__.py:3-9]() using `importlib.metadata.version()`, ensuring a single source of truth in `pyproject.toml`.

Sources: [pyproject.toml:57-58](), [src/reverse_api/__init__.py:3-9]()

---

## Configuration System

### Directory Structure

Upon first run, the tool creates a configuration directory at `~/.reverse-api/` with the following structure:

```mermaid
graph TB
    HomeDir["~/.reverse-api/<br/>(Configuration Root)"]
    
    ConfigFile["config.json<br/>(Runtime Settings)"]
    HistoryFile["history.json<br/>(Session Records)"]
    
    RunsDir["runs/<br/>(Capture Sessions)"]
    CollectedDir["collected/<br/>(Collector Output)"]
    
    ScriptsDir["runs/scripts/<br/>(HAR + Generated Code)"]
    MessagesDir["runs/messages/<br/>(LLM Conversation Logs)"]
    
    RunFolder["runs/scripts/{run_id}/<br/>(Individual Session)"]
    HARFile["recording.har<br/>(Network Traffic)"]
    ActionsFile["actions.json<br/>(Browser Actions)"]
    MetadataFile["metadata.json<br/>(Session Info)"]
    OutputScripts["*.py / *.js / *.ts<br/>(Generated API Clients)"]
    
    HomeDir --> ConfigFile
    HomeDir --> HistoryFile
    HomeDir --> RunsDir
    HomeDir --> CollectedDir
    
    RunsDir --> ScriptsDir
    RunsDir --> MessagesDir
    
    ScriptsDir --> RunFolder
    RunFolder --> HARFile
    RunFolder --> ActionsFile
    RunFolder --> MetadataFile
    RunFolder --> OutputScripts
```

**Local Mirroring**: When real-time sync is enabled, generated scripts are also mirrored to `./scripts/{descriptive_name}/` in the current working directory for easy access. See [File Synchronization](#7.4) for details.

Sources: [README.md:143-146](), [README.md:184-187]()

### Configuration File Structure

The primary configuration file is `~/.reverse-api/config.json`, which controls runtime behavior across all modes. Here is the complete structure with default values:

```json
{
  "agent_provider": "auto",
  "browser_use_model": "bu-llm",
  "claude_code_model": "claude-sonnet-4-5",
  "collector_model": "claude-sonnet-4-5",
  "opencode_model": "claude-sonnet-4-5",
  "opencode_provider": "anthropic",
  "output_dir": null,
  "output_language": "python",
  "real_time_sync": true,
  "sdk": "claude",
  "stagehand_model": "openai/computer-use-preview-2025-03-11"
}
```

**Configuration Fields:**

| Field | Type | Purpose | Default Value |
|-------|------|---------|---------------|
| `agent_provider` | string | Agent framework for Agent Mode | `"auto"` |
| `browser_use_model` | string | Model for browser-use provider | `"bu-llm"` |
| `claude_code_model` | string | Model for Claude SDK | `"claude-sonnet-4-5"` |
| `collector_model` | string | Model for Collector Mode | `"claude-sonnet-4-5"` |
| `opencode_model` | string | Model for OpenCode SDK | `"claude-sonnet-4-5"` |
| `opencode_provider` | string | Provider for OpenCode | `"anthropic"` |
| `output_dir` | string or null | Custom output directory | `null` (uses ~/.reverse-api/runs) |
| `output_language` | string | Generated code language | `"python"` |
| `real_time_sync` | boolean | Enable real-time file mirroring | `true` |
| `sdk` | string | SDK backend (claude or opencode) | `"claude"` |
| `stagehand_model` | string | Model for Stagehand provider | `"openai/computer-use-preview-2025-03-11"` |

**Editing Configuration**: The configuration can be modified in three ways:
1. Directly editing `~/.reverse-api/config.json`
2. Using the `/settings` command in the CLI
3. Passing command-line arguments (e.g., `--model`)

Configuration management is handled by the `ConfigManager` class. For details, see [Configuration Management](#7.1).

Sources: [README.md:243-258]()

### Session History

Session metadata is stored in `~/.reverse-api/history.json`. This file tracks all runs with the following information:

- `run_id`: Unique identifier generated by `generate_run_id()`
- `mode`: Operation mode (manual, agent, engineer, collector, auto)
- `timestamp`: ISO 8601 timestamp
- `prompt`: User's natural language prompt
- `cost`: Calculated token cost
- `usage`: Token usage statistics (input/output/cache tokens)
- `output_dir`: Path to generated files
- `tag`: Optional descriptive tag for the run

This history enables the `/history` and `/messages` commands for reviewing past sessions. For details, see [Session Management](#7.2).

Sources: [README.md:343-349]()

---

## Environment Variables

Several operational modes require API keys to be set as environment variables. The tool checks for these keys at runtime based on the selected mode and configuration.

### API Key Requirements by Mode

```mermaid
graph TB
    subgraph "Core SDK Keys"
        AnthropicKey["ANTHROPIC_API_KEY<br/>(Required for Claude SDK)"]
    end
    
    subgraph "Agent Mode Keys"
        BrowserUseKey["BROWSER_USE_API_KEY<br/>(For bu-llm model)"]
        OpenAIKey["OPENAI_API_KEY<br/>(For OpenAI models)"]
        GoogleKey["GOOGLE_API_KEY<br/>(For Google models)"]
    end
    
    subgraph "OpenCode SDK"
        OpenCodeService["OpenCode Server<br/>(localhost:4096)<br/>Provides own API key management"]
    end
    
    ManualMode["Manual Mode"]
    AgentMode["Agent Mode"]
    EngineerMode["Engineer Mode"]
    CollectorMode["Collector Mode"]
    AutoMode["Auto Mode"]
    
    ManualMode -->|Uses| AnthropicKey
    ManualMode -->|Or uses| OpenCodeService
    
    AgentMode -->|auto provider| AnthropicKey
    AgentMode -->|auto provider| OpenCodeService
    AgentMode -->|browser-use| BrowserUseKey
    AgentMode -->|browser-use| OpenAIKey
    AgentMode -->|browser-use| GoogleKey
    AgentMode -->|stagehand| OpenAIKey
    AgentMode -->|stagehand| AnthropicKey
    
    EngineerMode -->|Uses| AnthropicKey
    EngineerMode -->|Or uses| OpenCodeService
    
    CollectorMode -->|Uses| AnthropicKey
    
    AutoMode -->|Uses| AnthropicKey
    AutoMode -->|Or uses| OpenCodeService
```

**Setting API Keys:**

```bash
# For Claude SDK (most modes)
export ANTHROPIC_API_KEY="your-api-key"

# For Agent Mode with browser-use
export BROWSER_USE_API_KEY="your-api-key"  # For bu-llm model
export OPENAI_API_KEY="your-api-key"       # For OpenAI models
export GOOGLE_API_KEY="your-api-key"       # For Google models

# OpenCode SDK uses its own API key management
# Configure keys via OpenCode interface, not environment variables
```

**Auto Provider**: The `auto` agent provider (default) uses MCP-based browser automation and works with either Claude SDK (requires `ANTHROPIC_API_KEY`) or OpenCode SDK (manages keys internally). No additional agent-specific keys are needed.

Sources: [README.md:296-304]()

### Key Management Best Practices

- **Never commit keys to version control**: Add `.env` files to `.gitignore`
- **Use environment files**: Create a `.env` file and source it: `source .env`
- **Validate keys on startup**: The tool will fail fast with clear error messages if required keys are missing
- **OpenCode alternative**: If you prefer not to manage Anthropic keys directly, use the OpenCode SDK backend which handles authentication separately

Sources: [README.md:296-304]()

---

## Dependency Management

The project uses `uv` for reproducible dependency management with exact version pinning.

### Core Dependency Structure

```mermaid
graph TB
    subgraph "Core Dependencies"
        Playwright["playwright >= 1.40.0<br/>(Browser Automation)"]
        PlaywrightStealth["playwright-stealth >= 1.0.0<br/>(Bot Detection Evasion)"]
        ClaudeSDK["claude-agent-sdk >= 0.1.0<br/>(AI Agent Framework)"]
        Anthropic["anthropic >= 0.40.0<br/>(Claude API Client)"]
        Click["click >= 8.1.0<br/>(CLI Framework)"]
        Rich["rich >= 13.0.0<br/>(Terminal UI)"]
        Questionary["questionary >= 2.0.0<br/>(Interactive Prompts)"]
        Requests["requests >= 2.32.5<br/>(HTTP Client)"]
        Aiohttp["aiohttp >= 3.12.15<br/>(Async HTTP)"]
        Brotli["brotli >= 1.2.0<br/>(Compression)"]
        Watchdog["watchdog >= 3.0.0<br/>(File System Monitoring)"]
        Setproctitle["setproctitle >= 1.3.0<br/>(Process Naming)"]
    end
    
    subgraph "Optional: agent Extra"
        Stagehand["stagehand<br/>(Computer Use Agent)"]
        BrowserUse["browser-use<br/>(Must install from git)"]
    end
    
    subgraph "Optional: pricing Extra"
        LiteLLM["litellm >= 1.0.0<br/>(100+ Model Pricing)"]
    end
    
    subgraph "Optional: collector Extra"
        Markdownify["markdownify >= 0.12.0<br/>(HTML to Markdown)"]
        BeautifulSoup["beautifulsoup4 >= 4.12.0<br/>(HTML Parsing)"]
    end
    
    Package["reverse-api-engineer<br/>pyproject.toml"]
    
    Package --> Playwright
    Package --> PlaywrightStealth
    Package --> ClaudeSDK
    Package --> Anthropic
    Package --> Click
    Package --> Rich
    Package --> Questionary
    Package --> Requests
    Package --> Aiohttp
    Package --> Brotli
    Package --> Watchdog
    Package --> Setproctitle
    
    Package -.->|Optional| Stagehand
    Package -.->|Optional| BrowserUse
    Package -.->|Optional| LiteLLM
    Package -.->|Optional| Markdownify
    Package -.->|Optional| BeautifulSoup
```

Sources: [pyproject.toml:23-50]()

### Lock File and Reproducibility

The project uses `uv.lock` for exact dependency resolution. This file contains:
- Exact package versions
- SHA256 hashes for all packages
- Complete transitive dependency tree
- Platform-specific builds

**Why this matters**: The lock file ensures that installations on different machines produce identical environments, preventing "works on my machine" issues.

**Example from uv.lock:**
```
[[package]]
name = "aiohttp"
version = "3.12.15"
...
sdist = { url = "...", hash = "sha256:...", size = 7823716 }
```

The lock file tracks all 500+ transitive dependencies with complete hash verification.

Sources: [uv.lock:1-16](), [CHANGELOG.md:136-141]()

### Build System

The project uses the `hatchling` build backend as specified in [pyproject.toml:60-62]():

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

This enables:
- Modern PEP 517/518 compliant builds
- Support for direct git references (for browser-use)
- Clean separation of build and runtime dependencies

Sources: [pyproject.toml:60-68]()

---

## Development Setup

For contributors or those who want to run the tool from source, follow these additional steps.

### Cloning and Environment Setup

```bash
# Clone the repository
git clone https://github.com/kalil0321/reverse-api-engineer.git
cd reverse-api-engineer

# Install all dependencies (including dev dependencies)
uv sync

# Install Playwright browsers
playwright install chromium
```

The `uv sync` command:
- Creates a virtual environment (if not already present)
- Installs all dependencies from `uv.lock`
- Installs dev dependencies from [pyproject.toml:70-74]() (mypy, ruff)

Sources: [README.md:467-474](), [CONTRIBUTING.md:7-17]()

### Running from Source

```bash
# Run the CLI directly
uv run reverse-api-engineer

# Or activate the virtual environment first
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
reverse-api-engineer
```

Sources: [README.md:476-479](), [CONTRIBUTING.md:19-22]()

### Clean Build Process

Before publishing or testing builds, use the clean build script to remove stale artifacts:

```bash
./scripts/clean_build.sh
```

This script [scripts/clean_build.sh:1-32]():
1. Removes all `__pycache__` directories
2. Deletes compiled `.pyc` and `.pyo` files
3. Cleans `dist/`, `build/`, and `.egg-info` directories
4. Runs `uv build` to create fresh wheel and source distributions

**Why is this important?** Python bytecode caching can cause stale version numbers or outdated code to persist in builds. This script ensures clean builds every time.

Sources: [scripts/clean_build.sh:1-32](), [CHANGELOG.md:156-164]()

### Version Management

The project uses a single source of truth for versioning:

1. **Version defined in**: [pyproject.toml:3]()
2. **Version read by**: [src/reverse_api/__init__.py:3-9]() via `importlib.metadata.version()`

**During development** (before package installation), the version shows as `"0.0.0.dev"` as a fallback. After installation, it correctly reads the version from package metadata.

For release procedures, see [RELEASING.md:1-50]().

Sources: [pyproject.toml:3](), [src/reverse_api/__init__.py:3-9](), [RELEASING.md:1-50]()

---

## Verification Checklist

After completing installation and setup, verify your environment with this checklist:

| Step | Command | Expected Result |
|------|---------|----------------|
| **1. Check version** | `reverse-api-engineer --version` | Displays current version (e.g., 0.3.2) |
| **2. Verify Playwright** | `playwright --version` | Displays Playwright version |
| **3. Check browsers** | `playwright show-browsers` | Lists installed browsers (should include chromium) |
| **4. Test CLI** | `reverse-api-engineer` | Opens interactive REPL with mode selection |
| **5. Verify config** | `cat ~/.reverse-api/config.json` | Shows configuration JSON |
| **6. Check API key** | `echo $ANTHROPIC_API_KEY` | (If using Claude SDK) Shows your API key |

If any step fails, review the relevant section above or see [Contributing](#9.3) for troubleshooting.

Sources: [README.md:105-129]()

---

## Next Steps

After successful installation:
- **Learn the basics**: See [Usage Guide](#3) for an overview of operational modes
- **Try Manual Mode**: See [Manual Mode](#3.1) for a guided walkthrough
- **Configure settings**: See [Configuration Management](#7.1) for detailed settings
- **Understand pricing**: See [Pricing System](#7.3) for cost tracking setup

Sources: [README.md:105-129]()

---

