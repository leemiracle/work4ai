<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/INSTALLATION.md](docs/INSTALLATION.md)
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)
- [scripts/claude-seo](scripts/claude-seo)
- [scripts/runtime.py](scripts/runtime.py)
- [tests/test_pyproject_metadata.py](tests/test_pyproject_metadata.py)
- [tests/test_runtime.py](tests/test_runtime.py)
- [tests/test_runtime_installers.py](tests/test_runtime_installers.py)

</details>



This document provides an overview of how to install, configure, and begin using the **claude-seo** system. It covers essential prerequisites, the installation process, basic configuration, and how to run your first SEO analysis commands.

For detailed installation steps including Python dependency management and Playwright setup, see [Installation](#2.1). For comprehensive configuration of API keys and MCP integrations, see [Configuration](#2.2). For step-by-step workflow examples, see [Quick Start Guide](#2.3).

---

## Prerequisites

Before installing claude-seo, ensure your system meets these requirements:

| Requirement | Version Range | Purpose |
|------------|-----------------|---------|
| **Python** | 3.11 to 3.14 | Runs validation hooks, scripts, and MCP servers [install.ps1:14-15](), [scripts/runtime.py:30-31]() |
| **Claude Code CLI** | Latest | Provides the `/seo` command interface [docs/INSTALLATION.md:7]() |
| **Git** | Any | Clones the repository and submodules [install.sh:25](), [install.ps1:131-137]() |

**Optional but Recommended:**

| Component | Purpose | Impact if Missing |
|-----------|---------|-------------------|
| **Playwright Chromium** | Visual analysis & screenshots | Falls back to raw HTTP fetching [docs/INSTALLATION.md:10]() |
| **MCP Servers** | Live SEO data (DataForSEO, etc.) | Analysis relies on HTML-only inspection [CLAUDE.md:67]() |

Sources: [install.sh:25](), [install.ps1:14-15, 131-137](), [docs/INSTALLATION.md:3-10](), [scripts/runtime.py:30-31](), [CLAUDE.md:67]()

---

## Installation Overview

The installation process deploys a modular architecture consisting of 26 sub-skills and 19 sub-agents into the Claude Code environment [CLAUDE.md:7-9]().

### Installation Artifacts Mapping

```mermaid
graph TD
    subgraph "Source (Code Entity Space)"
        install_sh["install.sh"] -->|"Executes"| main_func["main() function"]
        install_ps1["install.ps1"] -->|"Executes"| main_ps_func["Main PowerShell Logic"]
    end
    
    subgraph "Target: ~/.claude/ (Natural Language Space)"
        main_func -->|"Copies to ~/.claude/skills/seo/"| OrchestratorSkill["Main Orchestrator Skill (seo)"]
        main_func -->|"Copies to ~/.claude/agents/"| AgentMDs["19 Specialist Subagent .md files"]
        main_ps_func -->|"Creates ~/.claude/skills/seo/.venv/"| PythonVenv["Isolated Python Virtual Environment"]
        main_func -->|"Copies to ~/.claude/skills/seo/scripts/"| RuntimeLauncher["claude-seo runtime launcher"]
    end

    subgraph "System Entities"
        OrchestratorSkill --- SKILL_MD["skills/seo/SKILL.md"]
        AgentMDs --- SEO_TECH_AGENT["agents/seo-technical.md"]
        PythonVenv --- VENV_PYTHON["~/.claude/skills/seo/.venv/bin/python"]
        RuntimeLauncher --- CLAUDE_SEO_SCRIPT["scripts/claude-seo"]
    end
```

**Installation Methods:**

1.  **Plugin Install (Recommended)**: Uses Claude Code's internal marketplace via `/plugin install claude-seo@agricidaniel-claude-seo` [docs/INSTALLATION.md:14-22](). This method is fixed in v2.5.0 [CHANGELOG.md:79-89]().
2.  **Automated Script**: The `install.sh` (Unix) or `install.ps1` (Windows) scripts automate directory creation, file copying, and virtual environment setup [install.sh:7-82](), [install.ps1:135-200]().
3.  **Manual Setup**: Cloning the repo and running the installer to create the managed runtime at `~/.claude/skills/seo/.venv/` [docs/INSTALLATION.md:53-76]().

Sources: [install.sh:7-92](), [install.ps1:135-210](), [docs/INSTALLATION.md:12-47](), [CLAUDE.md:7-9](), [CHANGELOG.md:79-89]()

---

## Python Dependencies

The system requires specific Python packages to handle parsing, network requests, and visual analysis. These are managed within an isolated virtual environment to avoid global conflicts [docs/INSTALLATION.md:70-72](). The `requirements.txt` file specifies pinned versions for security and compatibility [requirements.txt:1-3]().

| Component | Minimum Version | Purpose |
|---------|-----------------|------------------|
| `beautifulsoup4` | 4.15.0 | HTML Parsing [requirements.txt:5]() |
| `requests` | 2.34.2 | HTTP Client [requirements.txt:6]() |
| `playwright` | 1.62.0 | Browser Automation [requirements.txt:9]() |
| `pillow` | 13.0.0 | Image processing (transitive via matplotlib/weasyprint), fixes 28 advisories [requirements.txt:22](), [CHANGELOG.md:69]() |
| `numpy` | 2.2.6 | Numerical operations (direct import in `google_report.py`) [requirements.txt:19]() |

Sources: [docs/INSTALLATION.md:70-76](), [requirements.txt:1-23](), [CHANGELOG.md:69]()

---

## Configuration Overview

While the system works out-of-box via HTML parsing, connecting to external APIs through the Model Context Protocol (MCP) provides significantly deeper insights.

### Integration Tiers Diagram

```mermaid
graph TD
    subgraph "Tier 1: Local Analysis (Core)"
        LocalHTML["HTML/JS Source"]
        StaticAudit["Static File Audit"]
    end
    
    subgraph "Tier 2: Google API Integrations (Core)"
        GSC_API["seo-google (GSC, GA4, PSI, CrUX)"]
        PSI_API["seo-performance (PageSpeed Insights)"]
    end
    
    subgraph "Tier 3: External Data Extensions (MCP)"
        DFSEO_EXT["seo-dataforseo (SERP, Keywords, Backlinks)"]
        IMAGE_GEN_EXT["seo-image-gen (AI Image Generation)"]
        MOZ_EXT["moz_api.py (Moz Link Explorer)"]
        BING_EXT["bing_webmaster.py (Bing Webmaster Tools)"]
    end
    
    LocalHTML --> GSC_API
    StaticAudit --> PSI_API
    GSC_API --> DFSEO_EXT
    GSC_API --> MOZ_EXT
    GSC_API --> BING_EXT
    DFSEO_EXT --> IMAGE_GEN_EXT
```

**Configuration Storage:**
- **MCP Registration**: Configured in the Claude Code `settings.json` file [install.sh:146-152]() (for manual installs).
- **Runtime Setup**: The `/seo setup` command initializes the Python environment and Playwright Chromium [scripts/runtime.py:200-202]().
- **Google Credentials**: Managed by `google_auth.py` which supports OAuth, service accounts, API keys, and gcloud ADC [CLAUDE.md:92](). OAuth flow is hardened in v2.5.0 [CHANGELOG.md:98-103]().

Sources: [scripts/runtime.py:200-202](), [CLAUDE.md:92](), [install.sh:146-152](), [CHANGELOG.md:98-103]()

---

## First Commands

Once installed, the `/seo` command acts as the primary entry point.

### Common Workflows

*   **Full Site Audit**: `/seo audit <url>` — Crawls up to 500 pages, detects business type, and spawns parallel subagents [README.md:58-60]().
*   **Technical Deep Dive**: `/seo technical <url>` — Audits 9 categories including crawlability, security, and server stack CVE exposure [README.md:80](), [CHANGELOG.md:23-38]().
*   **Content & E-E-A-T**: `/seo content <url>` — Evaluates Experience, Expertise, Authoritativeness, and Trustworthiness [README.md:81]().
*   **Schema Check**: `/seo schema <url>` — Validates JSON-LD/Microdata against Google requirements [README.md:82]().

Sources: [README.md:58-82](), [CHANGELOG.md:23-38]()

---

## Verification Steps

To ensure a successful setup, perform the following checks:

1.  **Skill Loading**: Run `/seo` in Claude Code; it should return a help message [docs/INSTALLATION.md:102-108]().
2.  **Health Check**: Run `/seo doctor` to verify runtime, dependency, and Chromium readiness [scripts/runtime.py:200-202]().
3.  **File Integrity**: Verify `SKILL.md` exists at `~/.claude/skills/seo/SKILL.md` [docs/INSTALLATION.md:143-151]().
4.  **Runtime Verification**: Ensure the virtual environment is present at `~/.claude/skills/seo/.venv/` [docs/INSTALLATION.md:85-91]().

Sources: [docs/INSTALLATION.md:93-108, 143-151](), [scripts/runtime.py:200-202]()

---

## Next Steps

*   For detailed setup of API keys for Google Search Console or DataForSEO, see [Configuration](#2.2).
*   To learn about the 19 specialized subagents and how they process data, see [System Architecture](#4).
*   To explore the full list of available commands, see [Command Reference](#3).

---

