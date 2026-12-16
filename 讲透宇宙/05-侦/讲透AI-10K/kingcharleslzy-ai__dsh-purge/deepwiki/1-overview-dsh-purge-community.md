<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 1 Overview — dsh-purge-community · fetched 2026-11-19 -->

# Overview — dsh-purge-community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/README.en.md](docs/README.en.md)
- [package.json](package.json)

</details>



`dsh-purge-community` is a self-hosted add-on plugin for DeepSeek Harness (DSH), designed to reduce interaction friction, manage prompts and rules, execute host patching, perform state self-checks, and handle automated backup and rollback `[README.md:37-49, package.json:2-4]`. Operating entirely on a local-first architecture, the plugin interfaces with the DSH runtime via the Cordis plugin framework without modifying cloud accounts or transmitting user configurations externally `[README.md:60-65]`.

This wiki page serves as the high-level parent reference for the codebase, outlining its system architecture, key subsystems, and document navigation. For detailed technical deep-dives, consult the linked child pages.

---

## Architectural Foundations and Subsystems

The plugin is architected as an ESM-based Node.js module (`package.json:5`) running on Node.js $\ge 18$ (`package.json:126`). It integrates directly with the DSH runtime environment using the Cordis plugin framework (`package.json:123`) and exposes structured CLI commands and HTTP handlers.

The core runtime relies on several discrete subsystems mapped directly to code entities within the repository:
- **Host Patching Engine**: Aggregates and applies regex/replacement patches across target host files `[package.json:83-86]`.
- **Prompt Assembly & Identity**: Manages ChatML envelope manipulation, prompt injection, and tail reinforcement (`lib/`) `[package.json:6]`.
- **Diagnostics & Self-Check**: Executes a multi-layer validation pipeline to verify patch application and anchor integrity `[package.json:45]`.
- **Red Team Subsystem**: Provides SQLite-backed engagement storage, security tools, and evidence ledgers (`lib/redteam/`) `[package.json:12-15]`.
- **Backup & Rollback Maintenance**: Manages content-addressed deduplicated snapshots and transactional installation rollbacks `[package.json:45]`.

### System Architecture Mapping

The following diagram bridges the conceptual subsystems of `dsh-purge-community` (Natural Language Space) to their corresponding implementation modules and entrypoints (Code Entity Space).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        CLI["CLI Command Center"]
        PluginEngine["Cordis Plugin Framework"]
        PatchSystem["Host Patching & Verification"]
        PromptSystem["Prompt Injection & Rules"]
        RedTeamSub["Red Team Engagement Store"]
        BackupSys["Maintenance & Rollback"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        BinCommunity["bin/community.js"]
        BinPurge["bin/dsh-purge.js"]
        LibIndex["lib/index.js"]
        CordisYaml["cordis.patch.yml"]
        RedTeamIndex["lib/redteam/index.js"]
        RedTeamStore["lib/redteam/store.js"]
    end

    CLI -->|Executes| BinCommunity
    CLI -->|Executes| BinPurge
    PluginEngine -->|Loads| LibIndex
    PluginEngine -->|Applies| CordisYaml
    PatchSystem -->|Managed by| LibIndex
    PromptSystem -->|Injected via| LibIndex
    RedTeamSub -->|Initialized in| RedTeamIndex
    RedTeamSub -->|Persists to| RedTeamStore
    BackupSys -->|Maintained via| LibIndex
```

Sources: `[package.json:6-22]`, `[package.json:83-86]`, `[package.json:12-15]`

---

## Getting Started and Repository Organization

Deployment, installation flows, and multi-platform execution environments are handled via specialized shell scripts and CLI wrappers. Repository layout follows a structured monorepo and package configuration `[package.json:1-40]`.

For complete installation procedures, environment variable configuration (`DSH_HOME`, `DSH_PROFILE`, `DSH_APP`), and SHA256 verification across Linux, macOS, and Windows, see [Getting Started — Installation and Setup](#1.1).

For details on the directory layout (`lib/`, `packages/`, `scripts/`, `test/`, `presets/`, `skills/`, `market/`, `docs/`), ESM module definitions, and package manifest configuration (`package.json`), see [Project Structure and Package Manifest](#1.2).

### Execution Flow and Lifecycle Mapping

The lifecycle execution flow from command entry to plugin initialization and host patching bridges high-level user actions with underlying script executors and runtime handlers.

```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant CommunityBin as "bin/community.js"
    participant DshPurgeBin as "bin/dsh-purge.js"
    participant LibCore as "lib/index.js"
    participant CordisEngine as "@deepseek-ai/cordis"

    User->>CommunityBin: "purge-community status / diagnose"
    CommunityBin->>LibCore: "Invoke diagnostic routines"
    User->>DshPurgeBin: "dsh-purge execution"
    DshPurgeBin->>LibCore: "Trigger patch verification"
    LibCore->>CordisEngine: "Register plugin hooks & apply cordis.patch.yml"
    CordisEngine-->>LibCore: "Lifecycle callback acknowledged"
    LibCore-->>User: "Return status summary & evidence"
```

Sources: `[package.json:6-22]`, `[package.json:83-86]`, `[package.json:123]`

---

## Child Pages Navigation

This parent page oversees the following detailed child documentation pages:

- [Getting Started — Installation and Setup](#1.1) — Installation scripts (`install.sh`, `install.ps1`), CLI arguments, environment variables, multi-platform verification, and first-run configuration.
- [Project Structure and Package Manifest](#1.2) — Repository layout, directory breakdown (`lib/`, `packages/`, `scripts/`), ESM configuration, and `package.json` manifest specs.

Sources: `[package.json:1-40]`, `[README.md:75-155]`

---

