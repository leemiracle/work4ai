<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 3 Security Plugins — Offensive Operations · fetched 2026-11-16 -->

# Security Plugins — Offensive Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



This section provides a high-level overview of the offensive security plugins included within the SpecterOps skills repository. These plugins encapsulate specialized operational capabilities, including attack path analysis, Command and Control (C2) frameworks, platform-specific tradecraft, reconnaissance, social engineering, and operational infrastructure. 

For comprehensive technical implementation details, query workflows, and collector architecture, refer to the respective child pages linked throughout this document.

```mermaid
graph TD
    A["OffensiveOperationsRoot"] --> B["BloodHoundCategory"]
    A --> C["C2FrameworksCategory"]
    A --> D["TradecraftCategory"]
    A --> E["ReconPayloadsCategory"]
    B --> F["bloodhound (README.md:119)"]
    C --> G["c2-cobaltstrike (.claude-plugin/marketplace.json:132)"]
    C --> H["c2-outflankc2 (.claude-plugin/marketplace.json:146)"]
    C --> I["c2-mythic (.claude-plugin/marketplace.json:124)"]
    D --> J["tradecraft-windows (.claude-plugin/marketplace.json:212)"]
    D --> K["tradecraft-linux (.claude-plugin/marketplace.json:260)"]
    D --> L["tradecraft-mac (.claude-plugin/marketplace.json:248)"]
    E --> M["ops-reconnaissance (.claude-plugin/marketplace.json:33)"]
    E --> N["payloads (.claude-plugin/marketplace.json:61)"]
```
Sources: README.md:110-133, .claude-plugin/marketplace.json:33-260

---

## 3.1. BloodHound Plugin and OpenHound Development

The `bloodhound` plugin delivers specialized workflows for BloodHound, AzureHound, and OpenGraph attack-path query analysis, alongside SCIM bridge references and optional Model Context Protocol (MCP) packaging (`[README.md:119]`, `[.claude-plugin/marketplace.json:54-59]`). It equips AI assistants with snapshot querying capabilities and reference materials to navigate complex Active Directory and Azure environments.

Additionally, the plugin establishes the OpenHound collector development framework, covering the ingestion pipeline, pre-processing, conversion, Directed Logical Trees (DLT), and OpenGraph structures.

For details, see [BloodHound Plugin and OpenHound Development](#3.1).

Sources: README.md:119, .claude-plugin/marketplace.json:54-59

---

## 3.2. C2 Frameworks — Cobalt Strike, Outflank C2, Mythic, and Extensions

The repository integrates a robust set of Command and Control (C2) plugins designed to support implant development, profile customization, and custom loader workflows (`[.claude-plugin/marketplace.json:68-73]`, `[.claude-plugin/marketplace.json:124-150]`). These plugins span multiple enterprise frameworks:

* **Cobalt Strike (`c2-cobaltstrike`)**: Comprehensive Malleable C2 profile reference system, Aggressor scripts, Beacon Object File (BOF) loaders, and post-exploitation indicators (`[README.md:109-133]`, `[.claude-plugin/marketplace.json:131-136]`).
* **Outflank C2 (`c2-outflankc2`)**: BOF script development, event-driven bot mechanics, runtime APIs, and V2-to-V3 migration guides (`[.claude-plugin/marketplace.json:145-150]`).
* **Mythic (`c2-mythic`)**: Implant development guides, payload type definitions, C2 profiles, and translation container protocols (`[.claude-plugin/marketplace.json:124-129]`).
* **Extensions (`c2-extensions`)**: Generic BOF development and modular C2 extension workflows (`[README.md:121]`, `[.claude-plugin/marketplace.json:68-73]`).

```mermaid
graph TD
    T["CatalogManifest"] --> U["catalog.toml:28"]
    T --> V["catalog.toml:95"]
    T --> W["catalog.toml:103"]
    T --> X["catalog.toml:75"]
    U --> Y["BloodhoundPlugin"]
    V --> Z["CobaltStrikePlugin"]
    W --> AA["OutflankPlugin"]
    X --> AB["TradecraftWindowsPlugin"]
```
Sources: tools/maintenance/catalog.toml:28-105, .claude-plugin/marketplace.json:68-150

For details, see [C2 Frameworks — Cobalt Strike, Outflank C2, Mythic, and Extensions](#3.2).

Sources: README.md:121, .claude-plugin/marketplace.json:68-150, tools/maintenance/catalog.toml:28-105

---

## 3.3. Tradecraft Plugins — Linux, macOS, and Windows

Platform-specific tradecraft plugins provide operators and AI assistants with validated execution, persistence, and triage mechanisms across major operating systems:

* **Windows (`tradecraft-windows`)**: Focuses on COM proxy triage, execution validation, and post-exploitation workflows (`[.claude-plugin/marketplace.json:212-221]`).
* **Linux (`tradecraft-linux`)**: Encompasses advanced process injection techniques, `ptrace` usage, and `/proc/pid/mem` manipulation (`[.agents/plugins/marketplace.json:260-267]`).
* **macOS (`tradecraft-mac`)**: Covers initial access methods, application bundles, installer packages, and disk image distribution strategies (`[README.md:133]`, `[.agents/plugins/marketplace.json:248-258]`).

For details, see [Tradecraft Plugins — Linux, macOS, and Windows](#3.3).

Sources: README.md:133, .claude-plugin/marketplace.json:212-221, .agents/plugins/marketplace.json:248-267

---

## 3.4. Reconnaissance, Social Engineering, and Payloads

Operational support plugins provide foundational capabilities for external intelligence gathering, target pretexts, payload distribution, and network pivoting:

* **Reconnaissance (`ops-reconnaissance`, `ops-sccm`)**: OSINT, Shodan, Nmap integration, service enumeration, and Microsoft Configuration Manager (SCCM) takeover validation (`[README.md:113-118]`, `[.claude-plugin/marketplace.json:33-52]`).
* **Social Engineering (`social-engineering`)**: Phishing pretexts, vishing frameworks, and social engineering research workflows (`[README.md:127]`, `[.claude-plugin/marketplace.json:110-115]`).
* **Payloads (`payloads`)**: Electron application auditing, repackaging, and persistence workflows (`[README.md:120]`, `[.claude-plugin/marketplace.json:61-66]`).
* **Infrastructure (`ops-infrastructure`)**: SSH management, proxychains, tunneling, firewalls, and offensive Infrastructure-as-Code (IaC) attack surfaces (`[README.md:126]`, `[.claude-plugin/marketplace.json:103-108]`).

For details, see [Reconnaissance, Social Engineering, and Payloads](#3.4).

Sources: README.md:113-127, .claude-plugin/marketplace.json:33-115

---

