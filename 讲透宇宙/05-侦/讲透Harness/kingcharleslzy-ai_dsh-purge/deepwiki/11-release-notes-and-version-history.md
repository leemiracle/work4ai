<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 11 Release Notes and Version History · fetched 2026-11-13 -->

# Release Notes and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.85.md](docs/releases/1.6.85.md)
- [docs/releases/1.6.86.md](docs/releases/1.6.86.md)
- [release-notes.md](release-notes.md)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the release documentation structure for the `dsh-purge-community` codebase. It outlines how release notes, per-version documentation, and maintenance guides are organized to track feature milestones, patch engine modifications, platform-specific adaptations (such as Windows ASAR handoffs), and red-team subsystem upgrades. 

For detailed changelogs, structural layouts, and troubleshooting histories, refer to the respective child pages:
- For current changelogs and subsystem change tracking, see [Current Release Notes and Changelog](#11.1).
- For diagnostic guides, maintenance logs, and issue documentations, see [Maintenance Guides and Issue Documentation](#11.2).

```mermaid
graph TD
    A["Release Documentation Space"] --> B["Current Release Notes docs/releases/"]
    A --> C["Changelog Ledger release-notes.md"]
    A --> D["Maintenance Guides docs/maintenance"]
    
    B --> E["Version Markdown files"]
    C --> F["Version Milestones 1.6.75 - 1.6.86"]
    D --> G["Issue Handlers & PR Reviews"]
```
Sources: `release-notes.md:1-141`, `docs/releases/1.6.86.md:1-9`, `docs/releases/1.6.85.md:1-10`

---

## 11.1 Current Release Notes and Changelog

The release documentation centers around `release-notes.md` at the repository root [release-notes.md:1-141] and detailed per-version markdowns within `docs/releases/` [docs/releases/1.6.86.md:1-9]. These documents capture incremental improvements across core subsystems—such as patch engine invariants, Windows ASAR handoff execution, evidence ledger validations, refusal retry mechanics, and opt-in patch definitions. 

For a comprehensive breakdown of version histories, struct changes across patch iterations (e.g., v1.6.75 through v1.6.86), and specific patch identifiers (such as `#151`, `#154`, `#155`, `#162`, `#163`, `#164`, and `#165`), see [Current Release Notes and Changelog](#11.1).

Sources: `release-notes.md:1-141`, `docs/releases/1.6.86.md:1-9`, `docs/releases/1.6.85.md:1-10`

---

## 11.2 Maintenance Guides and Issue Documentation

In addition to user-facing release notes, the repository incorporates technical maintenance guides and issue documentation under the `docs/` directory. These files record complex diagnostics, peer review histories, and post-mortem analyses for specific pull requests and edge cases (such as Electron Job Object termination monitoring and dependency resolution conflicts).

For deep-dive documentation on maintenance workflows, diagnostic troubleshooting scripts, and issue-tracking artifacts, see [Maintenance Guides and Issue Documentation](#11.2).

Sources: `release-notes.md:27-55`

---

## Key Version Milestones and Subsystem Evolution

The evolution of `dsh-purge-community` is tracked through transactional updates and rigorous validation pipelines. The diagram below bridges the natural language release events to their underlying code modules and update control files.

```mermaid
graph TD
    A["Natural Language Milestone release-notes.md"] -->|Version Match| B["lib/update-policy.js"]
    B -->|Check Update Status| C["lib/update-http.js"]
    C -->|Trigger Transaction| D["lib/maintenance.js"]
    D -->|Windows ASAR Replacement| E["lib/windows-asar-handoff.js"]
    D -->|Evidence Ledger Tracking| F["lib/redteam/evidence-ledger.mjs"]
```
Sources: `release-notes.md:1-141`, `docs/releases/1.6.86.md:1-9`

---

