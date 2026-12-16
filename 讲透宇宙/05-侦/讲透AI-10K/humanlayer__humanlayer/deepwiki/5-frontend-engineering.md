<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 5 Frontend Engineering · fetched 2026-11-19 -->

# Frontend Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/react-doctor/SKILL.md](.claude/skills/react-doctor/SKILL.md)
- [.claude/skills/show-me-the-components/SKILL.md](.claude/skills/show-me-the-components/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the frontend engineering architecture across the HumanLayer (RIPTIDE) monorepo. It covers the shared component design, routing and reactive state synchronization, code health tooling, and keyboard-first navigation systems. 

For detailed specifications, refer to the child pages:
- For shared component libraries and styling, see [Shared UI Component Library](#5.1).
- For TanStack Router route trees, TanStack DB collections, and state services, see [Routing, Collections and State](#5.2).
- For React house rules, diagnostics, and `react-doctor` integrations, see [React Conventions and Code Health](#5.3).
- For keyboard navigation patterns and `hotkeysCatalog` scope management, see [Hotkeys and Keyboard-First UX](#5.4).

---

## Frontend Architecture Overview

The frontend layer is anchored by `apps/riptide-ui` and `apps/riptide-cloud`, consuming shared primitives from `packages/ui`. Data synchronization relies on Electric SQL collections backed by TanStack DB, communicating via oRPC contracts with the backend services.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["WebUIAndCloudApp"]
        SHAREDUI["SharedComponentLibrary"]
        STATE["ReactiveStateAndRouting"]
    end

    subgraph "CodeEntitySpace"
        RIPTIDEUI["apps/riptide-ui"]
        RIPTIDECLOUD["apps/riptide-cloud"]
        PACKAGESUI["packages/ui"]
        TANSTACKDB["TanStack DB Collections"]
        TANSTACKROUTER["TanStack Router"]
        REACTDOCTOR["react-doctor Skill"]
    end

    UI --> RIPTIDEUI
    UI --> RIPTIDECLOUD
    SHAREDUI --> PACKAGESUI
    STATE --> TANSTACKDB
    STATE --> TANSTACKROUTER
    REACTDOCTOR --> [.claude/skills/react-doctor/SKILL.md:1-51]()
```

**Sources:** [.claude/skills/react-doctor/SKILL.md:1-51]()

---

## 5.1 Shared UI Component Library

The shared component library (`packages/ui`) houses atomic UI elements built on top of shadcn/ui and Tailwind CSS. These components are consumed by both `apps/riptide-ui` and `apps/riptide-cloud` to maintain consistent design tokens, accessibility standards, and styling conventions. 

For details on component implementation, Storybook setups, and design token sharing, see [Shared UI Component Library](#5.1).

**Sources:** [.claude/skills/show-me-the-components/SKILL.md:1-15]()

---

## 5.2 Routing, Collections and State

Client-side navigation in `apps/riptide-ui` is managed via TanStack Router, establishing a strongly-typed route tree. Real-time data sync leverages TanStack DB collections updated via Electric SQL shapes. Mutations follow an optimistic update pattern with rollback capabilities coordinated through dedicated query/action/service layers.

For details on route structures, collection synchronization, and optimistic mutation patterns, see [Routing, Collections and State](#5.2).

**Sources:** [.claude/skills/show-me-the-components/SKILL.md:1-15]()

---

## 5.3 React Conventions and Code Health

Frontend code health is continuously enforced through automated diagnostics and house rules. The primary diagnostic and triage tool is `react-doctor`, which scans React codebases for security, performance, correctness, and architectural anti-patterns, outputting a health score.

```mermaid
graph LR
    subgraph "DiagnosticsPipeline"
        COMMAND["npx react-doctor@latest --verbose --scope changed"]
        SCAN["ScanReactCodebase"]
        SCORE["CalculateHealthScore"]
        TRIAGE["LocalTriagePlaybook"]
    end

    COMMAND --> SCAN
    SCAN --> SCORE
    SCORE --> TRIAGE
    TRIAGE --> [.claude/skills/react-doctor/SKILL.md:21-34]()
```

For details on house rules, strict prop-typing, and lint workflows, see [React Conventions and Code Health](#5.3).

**Sources:** [.claude/skills/react-doctor/SKILL.md:1-51]()

---

## 5.4 Hotkeys and Keyboard-First UX

The UI is engineered for keyboard-first workflows across sessions, tasks, and board views. Scopes and shortcuts are centrally defined via the `hotkeysCatalog`, ensuring predictable navigation, vim-style movement, and hierarchical context isolation.

For details on scope management, global shortcuts, and navigation patterns, see [Hotkeys and Keyboard-First UX](#5.4).

**Sources:** [.claude/skills/react-doctor/SKILL.md:1-51]()

---

