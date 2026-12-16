<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/stores/useMultiRunStore.test.ts](packages/ui/src/stores/useMultiRunStore.test.ts)
- [packages/ui/src/stores/useMultiRunStore.ts](packages/ui/src/stores/useMultiRunStore.ts)
- [packages/ui/src/types/multirun.ts](packages/ui/src/types/multirun.ts)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)

</details>



This page serves as the parent overview for the advanced subsystems of the OpenChamber UI package: **Multi-Run** parallel model execution, the **Keyboard Shortcut** registry and dispatcher, **Mobile UI** adaptations, **Voice, TTS, and Dictation**, the **Skills Catalog**, **Scheduled Tasks** automation, the **Agent Manager** view, guest extensions via the **OpenChamber SDK**, references and source board tracking, and integration with third-party platforms like **GitHub** and **Linear**.

These features represent key ways OpenChamber extends beyond basic chat and coding assistance, enabling parallel AI workflows, efficient UI interactions, rich mobile experiences, voice control, extensible agent behaviors, automated routines, and seamless integration with popular development tools.

For the underlying Zustand stores that manage state for these features, see [State Management](#4). For worktree mechanics utilized by Multi-Run and session orchestration, see [Git Worktree Integration](#3.3.1).

---

## 8.1 Multi-Run

Multi-Run is a capability for executing the same user prompt concurrently against multiple AI models, typically up to five at once. This allows users to perform side-by-side comparisons, benchmark models, and experiment with different model behaviors in isolation.

Each Multi-Run dispatch spawns separate git worktrees and corresponding OpenCode sessions, all grouped under a user-defined label or agent group. This isolation protects each run’s environment, ensuring runs cannot interfere with one another and simplifying state and context management. Orchestration is driven by `useMultiRunStore` [packages/ui/src/stores/useMultiRunStore.ts:149-177]().

### Multi-Run Natural Language to Code Entity Space

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_MR["Parallel Model Execution (Multi-Run)"]
        NL_WM["Worktree Isolation"]
        NL_MS["Multi-Model Selection"]
        NL_AG["Agent Group Management"]
    end
    subgraph "Code Entity Space (packages/ui)"
        MRL["MultiRunLauncher.tsx"]
        MRS["useMultiRunStore.ts"]
        MMS["ModelMultiSelect.tsx"]
        AMES["AgentManagerEmptyState.tsx"]
        AGS["useAgentGroupsStore.ts"]
    end
    NL_MR --- MRL
    NL_MR --- AMES
    NL_WM --- MRS
    NL_MS --- MMS
    NL_AG --- AGS
```

Sources:  
[packages/ui/src/components/multirun/MultiRunLauncher.tsx:1-150](),  
[packages/ui/src/stores/useMultiRunStore.ts:149-177](),  
[packages/ui/src/types/multirun.ts:1-30]()

For details, see [Multi-Run](#8.1).

---

## 8.2 Keyboard Shortcuts

OpenChamber’s keyboard shortcut subsystem structures and manages keyboard interactions via a registry of named shortcut actions and platform-adaptive shortcut combos.

- Typings like `ShortcutAction` and `ShortcutCombo` define the schema of shortcuts, supporting flexible modifier keys (e.g., `mod` maps to `Cmd` on macOS and `Ctrl` on Windows/Linux).  
- At runtime, the `useKeyboardShortcuts` hook attaches global event listeners that capture keypresses and dispatch corresponding actions only when appropriate, allowing extensible and conflict-checked shortcut execution [packages/ui/src/hooks/useKeyboardShortcuts.ts:100-138]().  
- User-facing UI components like `HelpDialog` and `CommandPalette` provide discovery, documentation, and execution interface for shortcuts [packages/ui/src/components/ui/HelpDialog.tsx:46-214]().

Sources:  
[packages/ui/src/hooks/useKeyboardShortcuts.ts:100-138](),  
[packages/ui/src/components/ui/HelpDialog.tsx:46-214]()

For details, see [Keyboard Shortcuts](#8.2).

---

## 8.3 Mobile UI

OpenChamber adapts its desktop UI paradigm to mobile platforms, supporting iOS and Android via Capacitor, and providing a touch-friendly interface optimized for smaller screens.

Core mobile-specific components include `MobileSessionStatusBar` for session grouping, `MobileAgentButton`, `MobileModelButton`, `UnifiedControlsDrawer`, and `MobileOverlayPanel`. Mobile-specific layout adaptations refine base components like `ChatInput` and the top-level `MainLayout` to ensure responsiveness and usability on touch devices.

### Mobile UI Natural Language to Code Entity Space

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_AS["Agent Selection"]
        NL_SS["Session Switcher"]
        NL_MOD["Model Selection"]
        NL_CTR["Unified Controls Drawer"]
    end
    subgraph "Code Entity Space (packages/ui)"
        MAB["MobileAgentButton.tsx"]
        MSSB["MobileSessionStatusBar.tsx"]
        MMB["MobileModelButton.tsx"]
        UCD["UnifiedControlsDrawer.tsx"]
        MOP["MobileOverlayPanel.tsx"]
    end
    NL_AS --- MAB
    NL_SS --- MSSB
    NL_MOD --- MMB
    NL_MOD --- MOP
    NL_CTR --- UCD
```

Sources:  
[packages/ui/src/components/sections/agents/ModelSelector.tsx:138-160](),  
[packages/ui/src/hooks/useKeyboardShortcuts.ts:60-68]()

For details, see [Mobile UI](#8.3).

---

## 8.4 Voice, TTS, and Dictation

Voice integration enhances OpenChamber with natural voice input and output, supporting hands-free interaction and accessibility.

- The Dictation subsystem streams speech-to-text recognition over a WebSocket STT protocol, supporting local models or OpenAI-compatible fallback servers.  
- Text-to-speech (TTS) functionality is provided both via browser-native APIs and server-side services through hooks like `useServerTTS` and `useMessageTTS`.  
- The `VoiceSettings` UI lets users configure voice features, preferred voices, and underlying endpoints.

Sources:  
[packages/ui/src/components/ui/HelpDialog.tsx:72-76]()

For details, see [Voice, TTS, and Dictation](#8.4).

---

## 8.5 Skills Catalog

The Skills Catalog is a centralized system for managing a curated collection of AI agent skills—specialized behaviors or commands that extend OpenChamber’s capabilities.

Features include searching and browsing curated remote sources (such as `ClawHub`), client stores `useSkillsStore` and `useSkillsCatalogStore`, and server-side logic for secure skill installation and conflict resolution.

Sources:  
[CHANGELOG.md:1-26]()

For details, see [Skills Catalog](#8.5).

---

## 8.6 Scheduled Tasks

Scheduled Tasks automate recurring or background jobs such as repository maintenance, session upkeep, or report generation.

System capabilities include editors and listing dialogs for task creation, support for daily, weekly, once, or cron-based schedules, execution lifecycle tracking, and project-config storage interpreting `.agents/loops` markdown loop files.

Sources:  
[changelog/index.json:1-20]()

For details, see [Scheduled Tasks](#8.6).

---

## 8.7 GitHub and Linear Integrations

OpenChamber supports third-party integrations with GitHub and Linear to interconnect AI workflows with development and issue tracking platforms.

- The GitHub integration manages OAuth authentication, rate limits, and PR status tracking via Octokit and `useGitHubPrStatusStore`.  
- The Linear integration operates via OAuth (`useLinearAuthStore`), provides `LinearIssuesView`, and supports converting issues into active chat sessions.

Sources:  
[packages/web/package.json:30-33]()

For details, see [GitHub and Linear Integrations](#8.7).

---

## 8.8 Guest Extensions and the OpenChamber SDK

OpenChamber supports user-extendable AI agent features through guest extensions implemented via the OpenChamber SDK (`@openchamber/sdk`).

The SDK defines the guest contract including manifest parsing using Zod schemas, iframe host communication via `connectHost`, and runtime protocol envelopes. On the host side, components like `PluginPane` and `GuestHosts` embed guests within UI surfaces, with built-in extensions built via `scripts/build-builtin-extensions.mjs` [package.json:31]().

Sources:  
[packages/sdk/package.json:1-55](),  
[package.json:31]()

For details, see [Guest Extensions and the OpenChamber SDK](#8.8).

---

## 8.9 References, Source Board, and Trackers

The reference system (`ReferenceBrowser`, `ReferencePreview`, `referenceSources`, `referenceCache`) provides robust document and snippet referencing across sessions. It works alongside the Source Board view, `TrackerItemView`, and server-side tracked-items services to keep track of external sources and state items.

Sources:  
[packages/ui/package.json:44-50]()

For details, see [References, Source Board, and Trackers](#8.9).

---

# Advanced Features — Overview Diagram

```mermaid
flowchart TD
    subgraph "Advanced Features (Natural Language)"
        MR["Multi-Run Parallel Model Execution"]
        KS["Keyboard Shortcuts System"]
        MUI["Mobile UI Adaptations"]
        VTD["Voice, TTS, and Dictation"]
        SC["Skills Catalog"]
        ST["Scheduled Tasks Automation"]
        GIL["GitHub and Linear Integrations"]
        AMV["Agent Manager View & Agent Groups"]
        GEX["Guest Extensions and SDK"]
        REF["References and Source Board"]
    end

    subgraph "Code Entity Space (packages/ui & stores)"
        MRL["MultiRunLauncher.tsx"]
        MRS["useMultiRunStore.ts"]
        AGS["useAgentGroupsStore.ts"]
        KSH["useKeyboardShortcuts.ts"]
        HDG["HelpDialog.tsx / CommandPalette.tsx"]
        MUIX["MobileAgentButton.tsx etc."]
        VTX["Voice/TTS modules"]
        SKC["SkillsCatalogPage & stores"]
        STS["ScheduledTasks runtime & UI"]
        GIT["GitHub & Linear stores/UI"]
        SDK["@openchamber/sdk package & host components"]
        REFB["ReferenceBrowser.tsx & Trackers"]
    end

    MR --- MRL
    MR --- MRS
    MR --- AGS
    AMV --- AGS

    KS --- KSH
    KS --- HDG

    MUI --- MUIX
    VTD --- VTX
    SC --- SKC
    ST --- STS
    GIL --- GIT
    GEX --- SDK
    REF --- REFB
```

Sources: Composite from codebase package layout.

---

For detailed, in-depth technical documentation on each topic, please navigate to the linked child pages:  
- [Multi-Run](#8.1)  
- [Keyboard Shortcuts](#8.2)  
- [Mobile UI](#8.3)  
- [Voice, TTS, and Dictation](#8.4)  
- [Skills Catalog](#8.5)  
- [Scheduled Tasks](#8.6)  
- [GitHub and Linear Integrations](#8.7)  
- [Guest Extensions and the OpenChamber SDK](#8.8)  
- [References, Source Board, and Trackers](#8.9)

# End of Advanced Features

---

