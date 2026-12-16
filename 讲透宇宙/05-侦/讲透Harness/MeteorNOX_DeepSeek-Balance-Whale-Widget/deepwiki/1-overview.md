<!-- source: DeepWiki mcp.deepwiki.com · repo MeteorNOX/DeepSeek-Balance-Whale-Widget · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/DSH2.png](assets/DSH2.png)
- [package.json](package.json)

</details>



`dsh-whale-widget` is a standard DSH (DeepSeek Harness) bundle plugin that injects a floating, interactive whale widget into the DSH Web interface [README.md:1-6](), [package.json:29-33](). It delivers real-time balance monitoring, daily expenditure accounting using precise fixed-point math, per-turn cost evaluation from model token usage, peak and off-peak pricing support [README.md:24-32](), and a modular bubble system with custom click sequences and weighted random sampling [README.md:42-55]().

Sources: [package.json:1-35](), [README.md:1-6]()

## System Architecture & Component Map

The codebase is structured around a server-side host plugin that interfaces with the DSH environment, a backend accounting kernel handling precise financial ledgers, a client-side browser runtime managing widget interactions and DOM state, and static resource assets.

Title: Component Architecture Map
```mermaid
graph TD
    subgraph "Host and Integration"
        MF["Manifest (\"package.json\")"] --> HP["HostPlugin (\"lib/index.js\")"]
        PT["Patch (\"cordis.patch.yml\")"] --> HP
    end

    subgraph "Core Logic & Runtime"
        HP --> AK["AccountingKernel (\"lib/accounting.mjs\")"]
        HP --> BW["BrowserWidget (\"assets/whale-widget.js\")"]
    end
```

Sources: [package.json:1-35](), [README.md:103-109]()

## Child Pages & Detailed Guides

This parent page provides a high-level overview of the `dsh-whale-widget` architecture. For specific implementation mechanics and operational procedures, refer to the following child pages:

- **[Getting Started & Installation](#1.1)** — Instructions for installing the plugin into DSH environments, understanding `$DSH_HOME` state file structures, handling API key credentials via DSH credential services, and modifying configuration properties in `size.json` and `usage-settings.json`.
- **[Plugin Packaging & Cordis Integration](#1.2)** — Technical breakdown of `package.json` manifest properties, ECMAScript module organization, asset bundling rules, and the `cordis.patch.yml` hook mechanism utilized by DSH bundles.

Sources: [package.json:1-35](), [README.md:10-18]()

---

