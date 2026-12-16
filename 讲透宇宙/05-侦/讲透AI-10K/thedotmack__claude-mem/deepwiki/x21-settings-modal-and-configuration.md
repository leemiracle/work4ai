<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Settings Modal and Configuration · fetched 2026-11-19 -->

# Settings Modal and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/configuration.mdx](docs/public/configuration.mdx)
- [src/services/telemetry/error-scrub.ts](src/services/telemetry/error-scrub.ts)
- [src/services/worker/http/routes/SettingsRoutes.ts](src/services/worker/http/routes/SettingsRoutes.ts)
- [src/shared/SettingsDefaultsManager.ts](src/shared/SettingsDefaultsManager.ts)
- [src/shared/paths.ts](src/shared/paths.ts)
- [src/ui/viewer/components/ContextSettingsModal.tsx](src/ui/viewer/components/ContextSettingsModal.tsx)
- [src/ui/viewer/constants/settings.ts](src/ui/viewer/constants/settings.ts)
- [src/ui/viewer/hooks/useSettings.ts](src/ui/viewer/hooks/useSettings.ts)
- [src/ui/viewer/types.ts](src/ui/viewer/types.ts)
- [tests/telemetry/error-scrub.test.ts](tests/telemetry/error-scrub.test.ts)
- [tests/worker/http/routes/settings-routes-claude-code-path.test.ts](tests/worker/http/routes/settings-routes-claude-code-path.test.ts)

</details>



This page documents the `ContextSettingsModal` React component in the Web Viewer UI — its sub-components, the settings it exposes, state management, and how it connects to the backend settings API. For information about how the Web Viewer is structured at a higher level, see [3.8.1](). For the underlying settings file and configuration priority chain, see [2.2]().

---

## Overview

The Settings Modal is a full-screen overlay launched from the `Header` component's gear button. It provides a graphical interface for reading and writing all context-injection and AI provider settings that are persisted in `~/.claude-mem/settings.json` [src/shared/paths.ts:54-54](). Changes are sent to the worker via `POST /api/settings` [src/services/worker/http/routes/SettingsRoutes.ts:122-122]() and take effect on the next session start.

The modal is split into two columns:

- **Left column**: A live `TerminalPreview` that shows exactly what context block will be injected into Claude for a selected project, updating as settings are changed [src/ui/viewer/components/ContextSettingsModal.tsx:220-230]().
- **Right column**: Multiple collapsible settings panels covering Loading, Display, AI Providers, and System settings [src/ui/viewer/components/ContextSettingsModal.tsx:233-241]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:174-230](), [src/shared/paths.ts:54-54](), [src/services/worker/http/routes/SettingsRoutes.ts:122-122]()

---

## Component Hierarchy

**Component tree for the Settings Modal**

```mermaid
graph TD
    App["App"]
    Header["Header"]
    CSM["ContextSettingsModal"]
    CS["CollapsibleSection"]
    FF["FormField"]
    TS["ToggleSwitch"]
    TP["TerminalPreview"]
    uCP["useContextPreview (hook)"]
    uS["useSettings (hook)"]

    App -->|"renders"| Header
    App -->|"renders"| CSM
    Header -->|"onContextPreviewToggle"| App
    CSM -->|"left column"| TP
    CSM -->|"data"| uCP
    CSM -->|"right column"| CS
    CS -->|"each field"| FF
    CS -->|"Display section"| TS
    uS -->|"settings / saveSettings"| CSM
```

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:120-132](), [src/ui/viewer/hooks/useSettings.ts:7-67](), [src/ui/viewer/components/ContextSettingsModal.tsx:1-5]()

---

## Opening the Modal

The modal visibility is controlled by the `isOpen` prop. In the `ContextSettingsModal` implementation, it returns `null` immediately when `!isOpen`, ensuring no DOM overhead when closed [src/ui/viewer/components/ContextSettingsModal.tsx:171-171](). It also implements a `useEffect` to handle the `Escape` key for closing the modal [src/ui/viewer/components/ContextSettingsModal.tsx:161-169]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:161-171]()

---

## Props Interface

```typescript
interface ContextSettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  settings: Settings;
  onSave: (settings: Settings) => void;
  isSaving: boolean;
  saveStatus: string;
}
```

`settings` is the current state fetched from the backend via the `useSettings` hook [src/ui/viewer/hooks/useSettings.ts:8-10](). `onSave` maps to `saveSettings` in the hook, which performs the `POST` request to `API_ENDPOINTS.SETTINGS` [src/ui/viewer/hooks/useSettings.ts:28-50]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:6-13](), [src/ui/viewer/hooks/useSettings.ts:28-50]()

---

## Internal State and Update Pattern

The modal maintains a local `formState` copy of the incoming `settings` prop via `useState`. This allows users to tweak values and see the live preview without immediately committing changes to the filesystem [src/ui/viewer/components/ContextSettingsModal.tsx:128-132]().

`handleSave` calls the `onSave` prop with the current `formState` [src/ui/viewer/components/ContextSettingsModal.tsx:151-153]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:128-160]()

---

## Sub-Components

### `CollapsibleSection`
An accordion wrapper that stores its own `isOpen` state. It uses a button header with a chevron SVG that rotates based on state [src/ui/viewer/components/ContextSettingsModal.tsx:15-54]().

### `FormField`
A layout component that renders a label and an optional tooltip (question mark icon). The tooltip uses the native HTML `title` attribute for descriptions [src/ui/viewer/components/ContextSettingsModal.tsx:56-82]().

### `ToggleSwitch`
A custom toggle component that maps boolean logic to the strings `"true"` and `"false"`, which is how the backend expects configuration flags [src/ui/viewer/components/ContextSettingsModal.tsx:84-118]().

---

## Settings Sections

**Settings sections and their associated configuration keys**

```mermaid
graph LR
    modal["ContextSettingsModal"]

    subgraph loading["Loading (CollapsibleSection)"]
        obs["CLAUDE_MEM_CONTEXT_OBSERVATIONS"]
        sess["CLAUDE_MEM_CONTEXT_SESSION_COUNT"]
    end

    subgraph display["Display (CollapsibleSection)"]
        fullcnt["CLAUDE_MEM_CONTEXT_FULL_COUNT"]
        fullfield["CLAUDE_MEM_CONTEXT_FULL_FIELD"]
        readtok["CLAUDE_MEM_CONTEXT_SHOW_READ_TOKENS"]
        worktok["CLAUDE_MEM_CONTEXT_SHOW_WORK_TOKENS"]
        savings["CLAUDE_MEM_CONTEXT_SHOW_SAVINGS_PERCENT"]
    end

    subgraph advanced["AI Provider (CollapsibleSection)"]
        provider["CLAUDE_MEM_PROVIDER"]
        model["CLAUDE_MEM_MODEL"]
        gemkey["CLAUDE_MEM_GEMINI_API_KEY"]
        orkey["CLAUDE_MEM_OPENROUTER_API_KEY"]
    end

    modal --> loading
    modal --> display
    modal --> advanced
```

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:235-241](), [src/ui/viewer/types.ts:68-94](), [src/shared/SettingsDefaultsManager.ts:7-88]()

### Loading and Context Volume
Controls the density of the injected `MEMORY.md`.
- `CLAUDE_MEM_CONTEXT_OBSERVATIONS`: Number of recent observations to include (default 50) [src/shared/SettingsDefaultsManager.ts:50-50]().
- `CLAUDE_MEM_CONTEXT_SESSION_COUNT`: Number of recent sessions to include in the timeline (default 10) [src/shared/SettingsDefaultsManager.ts:52-52]().

### Display and Token Economics
Controls how much detail is shown and whether token savings are visible.
- `CLAUDE_MEM_CONTEXT_FULL_COUNT`: Number of observations to show with full narrative/facts (default 0) [src/shared/SettingsDefaultsManager.ts:51-51]().
- `CLAUDE_MEM_CONTEXT_SHOW_SAVINGS_PERCENT`: Toggles the display of token savings from context injection [src/shared/SettingsDefaultsManager.ts:49-49]().

### AI Provider Configuration
The modal allows selecting the active LLM backend [src/shared/SettingsDefaultsManager.ts:29-29]().
- **Claude**: Selection of model versions (e.g., `claude-haiku-4-5-20251001`) [src/shared/SettingsDefaultsManager.ts:23-23]().
- **Gemini**: Requires `CLAUDE_MEM_GEMINI_API_KEY` and offers model selection (e.g., `gemini-2.5-flash-lite`) [src/shared/SettingsDefaultsManager.ts:31-32]().
- **OpenRouter**: Allows custom model strings and `CLAUDE_MEM_OPENROUTER_API_KEY` [src/shared/SettingsDefaultsManager.ts:34-35]().

---

## Live Context Preview

The left column uses the `useContextPreview` hook to fetch a mock `MEMORY.md` injection block [src/ui/viewer/components/ContextSettingsModal.tsx:134-144](). This hook takes the current `formState` as an argument, meaning every slider move or toggle flip triggers a preview update.

Users can switch the "Source" and "Project" using dropdowns in the modal header to see how context differs across different repositories [src/ui/viewer/components/ContextSettingsModal.tsx:180-203]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:134-144](), [src/ui/viewer/components/ContextSettingsModal.tsx:180-203]()

---

## Save Flow

**Settings save data flow from UI to Filesystem**

```mermaid
sequenceDiagram
    participant User
    participant CSM as "ContextSettingsModal"
    participant uS as "useSettings (Hook)"
    participant Worker as "SettingsRoutes (API)"
    participant SDM as "SettingsDefaultsManager"

    User->>CSM: "clicks Save"
    CSM->>uS: "saveSettings(formState)"
    uS->>Worker: "POST /api/settings"
    Worker->>Worker: "handleUpdateSettings(req.body)"
    Worker->>SDM: "writeFileSync(settingsPath)"
    Worker-->>uS: "{ success: true }"
    uS-->>CSM: "setSaveStatus('✓ Saved')"
```

The backend handles the update in `SettingsRoutes.handleUpdateSettings` by reading the existing file, merging whitelisted keys from the request body, and writing back to the user settings path [src/services/worker/http/routes/SettingsRoutes.ts:140-170](). The `SettingsDefaultsManager` provides the default values and handles environment variable overrides [src/shared/SettingsDefaultsManager.ts:22-137](). Note that certain keys, like `CLAUDE_CODE_PATH`, are explicitly not HTTP-writable and will not be persisted via `POST /api/settings` [src/services/worker/http/routes/SettingsRoutes.ts:65-67](), [tests/worker/http/routes/settings-routes-claude-code-path.test.ts:91-112]().

Sources: [src/ui/viewer/hooks/useSettings.ts:28-50](), [src/services/worker/http/routes/SettingsRoutes.ts:140-170](), [src/shared/SettingsDefaultsManager.ts:22-137](), [src/services/worker/http/routes/SettingsRoutes.ts:65-67](), [tests/worker/http/routes/settings-routes-claude-code-path.test.ts:91-112]()

---

## Configuration Data Structures

The system uses a set of keys defined in the `Settings` interface. The UI components refer to these same keys to ensure compatibility with the backend `SettingsDefaultsManager`.

| Code Entity | File Path | Role |
|---|---|---|
| `DEFAULT_SETTINGS` | `src/ui/viewer/constants/settings.ts` | UI-side fallback values [src/ui/viewer/constants/settings.ts:1-27]() |
| `Settings` | `src/ui/viewer/types.ts` | TypeScript interface for the React frontend [src/ui/viewer/types.ts:68-97]() |
| `SettingsDefaults` | `src/shared/SettingsDefaultsManager.ts` | Backend schema for all supported settings [src/shared/SettingsDefaultsManager.ts:22-137]() |

Sources: [src/ui/viewer/constants/settings.ts:1-27](), [src/ui/viewer/types.ts:68-97](), [src/shared/SettingsDefaultsManager.ts:22-137]()

---

