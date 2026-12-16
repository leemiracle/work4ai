<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pt.md](README_pt.md)
- [README_zh.md](README_zh.md)
- [docs/guide/analytics/discover.md](docs/guide/analytics/discover.md)
- [docs/guide/analytics/gain.md](docs/guide/analytics/gain.md)
- [docs/guide/getting-started/installation.md](docs/guide/getting-started/installation.md)
- [docs/guide/getting-started/quick-start.md](docs/guide/getting-started/quick-start.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/resources/telemetry.md](docs/guide/resources/telemetry.md)
- [docs/guide/resources/troubleshooting.md](docs/guide/resources/troubleshooting.md)
- [docs/guide/resources/what-rtk-covers.md](docs/guide/resources/what-rtk-covers.md)

</details>



This page guides users through the initial setup of RTK, covering installation methods, basic configuration, AI agent integration, and first-time usage. As a parent page, it provides a high-level overview of each sub-topic; for comprehensive details, please refer to the dedicated child pages:
- Installation methods: [Installation](#2.1)
- Configuration options: [Configuration](#2.2)
- Agent hook setup: [Claude Code Integration](#2.3)
- Hands-on usage examples: [Quick Start Examples](#2.4)

---

## 1. Installation Overview

RTK can be installed via several channels depending on your operating system and preferred toolchain [INSTALL.md:44-70](). 

| Method | Command / Action | Target Environment |
|--------|------------------|--------------------|
| **Quick Install script** | `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/master/install.sh \| sh` | Linux / macOS [INSTALL.md:44-48]() |
| **Homebrew** | `brew install rtk-ai/tap/rtk` | macOS / Linux [docs/guide/getting-started/installation.md:40-44]() |
| **winget** | `winget install rtk-ai.rtk` | Windows [INSTALL.md:55-59]() |
| **Cargo (Git URL)** | `cargo install --git https://github.com/rtk-ai/rtk --branch master rtk` | Cargo workspace [INSTALL.md:61-69]() |

### ⚠️ Name Collision Warning
There are two completely different projects named `rtk`. Ensure you install **Rust Token Killer** (`rtk-ai/rtk`) rather than **Rust Type Kit** (`reachingforthejack/rtk`) [INSTALL.md:3-14](). Verify your installation immediately by running `rtk gain`, which should display the token savings dashboard rather than returning "command not found" or an unrelated error [INSTALL.md:23-28]().

For detailed instructions on pre-built binaries, Apache-2.0 editions without the BUSL-1.1 compression engine, and troubleshooting installation issues, see [Installation](#2.1).

```mermaid
graph TD
    UserAction[""User Installation Intent""` --> Script[""install.sh / Homebrew / winget / Cargo""`
    Script --> Binary[""RTK Binary Compilation / Download""`
    Binary --> Verify[""Verify via 'rtk gain' (INSTALL.md:23-28)"`
    Verify --> CorrectPackage[""Rust Token Killer Active""`
```

Sources: [INSTALL.md:3-69](), [docs/guide/getting-started/installation.md:28-84]()

---

## 2. Configuration System

RTK relies on hierarchical configuration resolution combining environment variables, project-level settings, user-global configuration files (`config.toml`), and built-in defaults [docs/guide/getting-started/installation.md:140-146](). 

Key configuration aspects include:
- **Environment Controls**: Temporarily bypass RTK using `RTK_DISABLED=1` or suppress telemetry via `RTK_TELEMETRY_DISABLED=1` [docs/guide/resources/troubleshooting.md:176]().
- **Database Path**: Customizing the SQLite history tracking path via environment overrides or config sections [docs/guide/analytics/gain.md:126-128]().

For a complete breakdown of configuration sections (`[tracking]`, `[display]`, `[filters]`, `[retriever]`, `[telemetry]`, `[hooks]`, `[awareness]`) and environment variable bindings, see [Configuration](#2.2).

Sources: [docs/guide/getting-started/quick-start.md:135](), [docs/guide/analytics/gain.md:126-128]()

---

## 3. Claude Code & Agent Integration

To achieve transparent command optimization without manual invocation, RTK integrates with AI coding assistants (such as Claude Code, Cursor, and others) using a hook-based architecture [docs/guide/getting-started/quick-start.md:23-44]().

Using `rtk init --global` registers a native binary hook (`rtk hook claude`) into your agent's configuration (e.g., `settings.json`), installs an awareness file (`RTK.md`), and enables automatic command rewriting [INSTALL.md:113-132]().

```mermaid
graph TB
    Agent[Claude Code Integration](#2.3).

Sources: [INSTALL.md:113-151](), [docs/guide/getting-started/quick-start.md:23-45]()

---

## 4. Quick Start & First Usage

Once RTK is installed and initialized, tools operate normally while token output is intelligently filtered [docs/guide/getting-started/quick-start.md:63-69](). 

### Basic Usage Workflow
1. **Run commands normally**: Commands like `git status`, `cargo test`, or `pytest` are intercepted and filtered [docs/guide/getting-started/quick-start.md:63-69]().
2. **Inspect token savings**: Run `rtk gain` to review accumulated metrics, daily/weekly breakdowns, and estimated compression ratios [docs/guide/analytics/gain.md:10-24]().
3. **Handle unsupported commands**: Run unrecognized tools via passthrough mode or bypass them explicitly using `rtk bypass <command>` [docs/guide/getting-started/quick-start.md:123-129]().

```bash
# Verify savings dashboard
rtk gain

# Execute a bypassed command when needed
rtk bypass make install
```[docs/guide/analytics/gain.md:18](), [docs/guide/getting-started/quick-start.md:127-129]()

For hands-on examples across ecosystems with before/after comparisons, see [Quick Start Examples](#2.4).

Sources: [docs/guide/getting-started/quick-start.md:63-129](), [docs/guide/analytics/gain.md:10-24]()

---

## 5. Uninstallation

To completely remove RTK, clean up agent hooks, and purge configuration registry entries:

```bash
# Remove global hooks and settings patches
rtk init --global --uninstall

# Remove the RTK binary depending on install method
cargo uninstall rtk
brew uninstall rtk
winget uninstall rtk-ai.rtk
```[docs/guide/getting-started/installation.md:154-161]()

Sources: [docs/guide/getting-started/installation.md:154-161]()

---

