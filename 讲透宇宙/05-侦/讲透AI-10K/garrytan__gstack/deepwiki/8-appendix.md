<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gstack · page 8 Appendix · fetched 2026-11-19 -->

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [package.json](package.json)

</details>



## Purpose and Scope

This appendix provides supplementary reference material for gstack, covering version history, planned features, and licensing. It functions as a high-level entry point linking to dedicated child pages for each topic:

- [Changelog](#8.1) — comprehensive version history and evolution of gstack features.
- [Roadmap](#8.2) — strategic plans and future directions drawn from the TODO backlog.
- [License](#8.3) — licensing terms and bundled third-party software licenses.

This page avoids deep technical detail and instead presents overviews and relationships among these areas to complete the project documentation landscape.

---

## 8.1 Changelog

The changelog traces gstack’s development through incremental releases recorded in `CHANGELOG.md` alongside the current version noted in `VERSION`. Each release documents critical bug fixes, feature enhancements, and security patches.

The current stable version is:

```
1.87.3.0
```
(from [VERSION:1]())

### Key Changelog Themes

- **Review Freshness Enforcement**: The `/review` and `/ship` skills strictly bind review passes to code snapshots taken at pass start, preventing stale or unverified results from being marked as current. This reform clarifies when a review is genuinely complete and ready for merge, improving code quality safeguards. ([CHANGELOG.md:3-33]())

- **Browser Session Isolation**: Headless and headed browser daemon sessions are now better isolated. Headless commands no longer terminate or interfere with a user’s persistent headed browser instance, enabling smoother concurrent project workflows. Lockfile management optimizations prevent orphaned browser states. ([CHANGELOG.md:36-64]())

- **Security Dependency Updates**: Key dependencies such as `sharp` and `adm-zip` were patched to address known CVEs related to image processing and archive extraction, improving the security posture of the entire system. ([CHANGELOG.md:71-99]())

These snapshots are representative of ongoing attention to stability, security, and developer experience across releases.

For the full chronological changelog and version upgrade notes, see the child page [Changelog](#8.1).

---

## 8.2 Roadmap

The roadmap aggregates planned features, refactors, and technical debt items captured primarily in `TODOS.md`. It structures future work by priority tiers (P0 to P3) and thematic areas, providing a strategic outlook for the gstack project evolution.

### Summary of Key Priorities

- **P0 (Critical)**: Essential infrastructure upgrades including SQLite enhancements for `/learn`, resolving stability issues with AskUserQuestion hooks, and completing `/scrape` and `/skillify` phases.
- **P1 (Integration & Skills)**: Expanding host integrations such as improved GitLab support for `/land-and-deploy`, advancing machine learning classifiers, and solidifying the iOS QA Daemon.
- **P2/P3 (Maintenance and Incremental Improvements)**: Strengthening test reliability, telemetry policies, and polish across browser skills and sandboxing.

```mermaid
graph TD
    subgraph P0["P0: Critical Infrastructure"]
        P0_1["/scrape & /skillify Phase 1"]
        P0_2["SQLite upgrades for /learn"]
        P0_3["AskUserQuestion Hook Stability"]
    end
    
    subgraph P1["P1: Integration & Skills"]
        P1_1["GitLab support for /land-and-deploy"]
        P1_2["ML Classifier Improvements"]
        P1_3["iOS QA Daemon Hardening"]
    end

    subgraph P2["P2: Maintenance"]
        P2_1["CI Suite Exit Code Fixes"]
        P2_2["Telemetry RLS Policies"]
    end
    
    P0 --> P1
    P1 --> P2
```

This roadmap guides contribution focus and prioritizes technical investment to keep gstack robust and forward-compatible.

For exhaustive planned features and backlog detail, see the child page [Roadmap](#8.2).

---

## 8.3 License

gstack is distributed under the permissive MIT License, as declared in `package.json` and included in the root `licenses/` directory. This license permits free use, modification, and distribution with minimal conditions.

### License Overview

| Aspect          | Details                   |
|-----------------|---------------------------|
| License Type    | MIT                       |
| Permits         | Commercial use, modification, distribution, private use |
| Restrictions    | No warranty or liability, no trademark grant |
| Included Third-Party Licenses | Bundled and documented in `licenses/` |

The primary copyright holder is:

```
Copyright (c) 2026 Garry Tan
```

This licensing clarity ensures users can confidently incorporate gstack into varied development contexts.

For exact terms and third-party license listings, see the child page [License](#8.3).

---

## Natural Language to Code Entity Mapping Diagrams

Below are two diagrams bridging conceptual terms frequently used when discussing gstack with their associated code entities. This helps developers locate relevant sources and understand how abstract notions map onto implementation details.

### Diagram 1: Skill Generation and Host-Specific Output

```mermaid
graph TD
    SKILL_Template["SKILL.md.tmpl"] -->|Read| GenDocs["scripts/gen-skill-docs.ts"]
    
    subgraph "Template Resolution"
        GenDocs --> RESOLVERS["scripts/resolvers/index.ts"]
        RESOLVERS --> BrowseCommands["browse/src/commands.ts"]
        RESOLVERS --> SnapshotFlags["browse/src/snapshot.ts"]
    end
    
    subgraph "Host-Specific Configuration"
        GenDocs --> HostConfig["hosts/index.ts"]
        HostConfig --> FilteredSkillMD["SKILL.md (per Host)"]
        GenDocs --> ModelOverlay["model-overlays/*.md"]
    end
```

This shows how skill documentation is generated from templates, refined by resolvers, customized with host config, and overlaid with model variants.

### Diagram 2: Key Components in Browser Automation and CLI

```mermaid
graph TD
    CLI["browse (browse/src/cli.ts)"] -->|starts| Server["browse/src/server.ts (Bun HTTP server)"]
    Server --> BrowserMgr["BrowserManager (browse/src/browser-manager.ts)"]
    BrowserMgr --> Playwright["Playwright API"]
    Server --> CmdHandlers["Command Handlers (browse/src/commands/*)"]
    CmdHandlers --> SnapshotSys["Snapshot System (browse/src/snapshot.ts)"]
    BrowserMgr --> StatePers["State & Persistence (browse/src/state.ts)"]

    CLI -->|configures via flags| Config["CLI flags & environment variables (package.json)"]
```

This clarifies the flow from CLI command invocation through server to browser automation and state management.

---

## Summary

The Appendix provides a centralized gateway for auxiliary yet critical information that complements the rest of the gstack documentation. It connects users and developers to the ongoing version history, upcoming enhancements, and legal terms governing use, enabling informed and effective engagement with the codebase.

For detailed exploration, follow these child pages:

- [Changelog](#8.1)
- [Roadmap](#8.2)
- [License](#8.3)

---

**Sources:**  
- [CHANGELOG.md:1-101]()  
- [VERSION:1]()  
- [package.json:1-96]()

---

