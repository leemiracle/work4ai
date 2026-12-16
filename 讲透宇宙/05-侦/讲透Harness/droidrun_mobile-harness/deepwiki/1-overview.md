<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobile-harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



`mobile-harness` is a portable Markdown instruction harness designed to guide AI agents in controlling Android and iOS devices—either locally via ADB, HTTP portals, and simulators, or remotely on cloud infrastructure [README.md:13-17](). The core architectural pattern of the harness relies on a **policy-versus-execution split**: human-readable Markdown files (`AGENTS.md`, app cards, and platform guides) dictate agent policy, routing, and operational strategies, while execution is strictly funneled through Python's `mobilerun_core` package [README.md:15-17](), [AGENTS.md:3-6]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL_ANDROID[""AndroidTaskExecution""`User requests Android ADB or Portal control`]
    NL_IOS[""IoSTaskExecution""`User requests iOS Simulator or Device control`]
    NL_CLOUD[""CloudTaskExecution""`User requests Mobilerun Cloud orchestration`]
    end

    subgraph "CodeEntitySpace"
        CORE[""MobilerunCore""`mobilerun_core.Mobilerun`]
        CONNECT[""ConnectMethod""`Mobilerun.connect()`"]
        LOCAL_ANDROID[""LocalAndroidDriver""`backend='local-android-adb'`"]
        LOCAL_IOS[""LocalIOSDriver""`backend='local-ios-http'`"]
        CLOUD_BACKEND[""CloudBackend""`backend='cloud'`"]
    end

    NL_ANDROID -->|"triggers"| CORE
    NL_IOS -->|"triggers"| CORE
    NL_CLOUD -->|"triggers"| CORE
    
    CORE --> CONNECT
    CONNECT --> LOCAL_ANDROID
    CONNECT --> LOCAL_IOS
    CONNECT --> CLOUD_BACKEND

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Bridging Natural Language Task Requests to Python Code Entities in `mobilerun_core`.*

Sources: `[README.md:13-17]`, `[AGENTS.md:3-6]`

---

## 1.1 Repository Layout and File Roles

The mobile-harness repository is organized into specific operational domains, separating agent instruction files from runtime code and state directories [AGENTS.md:10-35](). Top-level files such as `AGENTS.md`, `SKILL.md`, `install.md`, and `UPDATE.md` govern agent loading sequence, runtime configuration, environment bootstrap, and update policies [README.md:44-96](), [AGENTS.md:1-35](). Subdirectories segregate platform control guides (`platforms/`), application-specific behavioral cards (`apps/`), core security/memory policies (`core/`), user-local state (`local/`), plugin metadata (`.claude-plugin/`), and visual assets (`assets/`) [README.md:2-73]().

```mermaid
graph TD
    ROOT[""HarnessRoot""`mobile-harness/`]
    
    ROOT --> AGENTS[""AgentsFile""`AGENTS.md`]
    ROOT --> SKILL[""SkillFile""`SKILL.md`]
    ROOT --> INSTALL[""InstallFile""`install.md`]
    ROOT --> UPDATE[""UpdateFile""`UPDATE.md`]
    
    ROOT --> CORE_DIR[""CoreDir""`core/`]
    ROOT --> PLATFORMS_DIR[""PlatformsDir""`platforms/`]
    ROOT --> APPS_DIR[""AppsDir""`apps/`]
    ROOT --> LOCAL_DIR[""LocalStateDir""`local/`]
    ROOT --> PLUGIN_DIR[""PluginDir""`.claude-plugin/`]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Top-level Repository Layout Mapped to Physical Code and Documentation Entities.*

For detailed breakdowns of every top-level path and file role, see [Repository Layout and File Roles](#1.1).

Sources: `[README.md:1-73]`, `[AGENTS.md:1-35]`

---

## 1.2 Installation and Environment Setup

Setting up the harness involves creating a Python virtual environment using Python versions 3.11 through 3.13, installing the primary control package with local extensions (`mobilerun-core[local]`), and configuring necessary environment variables for cloud or local backend operations [README.md:74-115,163-166](). Secret handling and cloud authentication rely on explicit environment variables (`MOBILERUN_CLOUD_API_KEY` and `MOBILERUN_API_BASE_URL`) [README.md:163-166]().

```mermaid
graph TD
    ENV[""PythonEnvironment""`Python 3.11-3.13`] --> VENV[""VirtualEnv""`.venv/`]
    VENV --> PIP[""PipInstall""`pip install mobilerun-core[local]`"]
    PIP --> VERIFY[""Verification""`from mobilerun_core import Mobilerun`]
    
    VERIFY --> CLOUD_SETUP[""CloudConfig""`MOBILERUN_CLOUD_API_KEY`]
    VERIFY --> LOCAL_SETUP[""LocalConfig""`local-android-adb / local-ios-http`]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: Environment Setup and Initialization Flow.*

For detailed setup steps, virtualenv parameters, and secret management, see [Installation and Environment Setup](#1.2).

Sources: `[README.md:74-115]`, `[README.md:163-166]`

---

## 1.3 Agent Runtime Integration (Claude Code, Codex, OpenClaw, Skills CLI)

The harness registers as an installable agent capability via standard mechanisms such as the `skills` CLI (`npx skills add`) or Claude Code plugin commands (`/plugin marketplace add`) [README.md:52-73](). It manages filesystem paths dynamically by resolving `<harness-root>` (the source installation directory) against `<state-root>` (the runtime state directory where `.venv/` and `local/` reside) [AGENTS.md:10-12](), [SKILL.md:14-23]().

```mermaid
graph TD
    CLI[""SkillsCLI""`npx skills add`] --> PLUGIN[""PluginManifest""`.claude-plugin/plugin.json`]
    PLUGIN --> RESOLVE[""PathResolution""`harness-root vs state-root`]
    RESOLVE --> STATE[""StateStorage""`local/ & .venv/`]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 4: Integration Manifest and State Root Resolution Flow.*

For detailed registration instructions and manifest structures, see [Agent Runtime Integration (Claude Code, Codex, OpenClaw, Skills CLI)](#1.3).

Sources: `[README.md:52-73]`, `[AGENTS.md:10-12]`, `[SKILL.md:14-23]`

---

## 1.4 Updating the Harness and Packages

Updates are strictly governed to prevent breaking active agent sessions. Agents distinguish between soft updates (routine session checks) and forced updates (user-requested or compatibility-driven fixes) [README.md:93-96](), [AGENTS.md:17-20](). Update operations via `npx skills update` or plugin management preserve existing user directories like `local/` and Python environments like `.venv/` while updating package distributions [README.md:60-61,70-72]().

```mermaid
graph TD
    REQ[""UpdateRequest""`User requested update or version clash`] --> CHECK_UPDATE[""ReadUpdateGuide""`UPDATE.md`]
    CHECK_UPDATE --> SOFT_VS_FORCE[""UpdateTypeSelection""`Soft update vs Force update`]
    SOFT_VS_FORCE --> PRESERVE[""PreserveState""`Retain local/ and .venv/`]
    PRESERVE --> UPGRADE[""PackageUpgrade""`pip install --upgrade mobilerun-core`]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 5: Safe Update Workflow and State Preservation.*

For detailed instructions on soft vs. force updates, package version pinning, and verification procedures, see [Updating the Harness and Packages](#1.4).

Sources: `[README.md:60-96]`, `[AGENTS.md:17-20]`

---

