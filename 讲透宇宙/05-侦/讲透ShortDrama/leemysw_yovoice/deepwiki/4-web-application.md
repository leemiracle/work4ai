<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 4 Web Application · fetched 2026-11-12 -->

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/browser-tests/performances.spec.ts
- web/src/app/app.tsx
- web/src/app/workbench-chrome.tsx
- web/src/features/library/characters.tsx
- web/src/features/library/projects.tsx

</details>



The `web/src` directory contains the React and TypeScript workbench UI for `yovoice`. It serves as the primary graphical interface for local-first audio and music creation, communicating with the Go backend service over HTTP and Server-Sent Events (SSE). 

This is a parent page providing a high-level overview of the workbench architecture, app shell, creation studios, project types, asset management, and design systems. Detailed technical breakdowns are maintained in the respective child pages linked below.

---

## 4.1 App Shell, Navigation and State Session

The application entry point initializes global state subscriptions and restores the active drafting session before mounting the chrome layout. The shell provides collapsible sidebar navigation, top-level routing, notification banners, and draft persistence through local storage and backend synchronization.

For details, see [App Shell, Navigation and State Session](#4.1).

Sources:
- `web/src/app/app.tsx:1-40`
- `web/src/app/workbench-chrome.tsx:1-102`

---

## 4.2 Speech Creation Studio

The speech creation studio (`features/create`) manages text and story-based synthesis workflows. It provides a rich text editing interface, speaker assignment avatars, subtitle parsing tools, pronunciation customization, and model-specific configuration parameters for backends such as Kokoro and Vox.

For details, see [Speech Creation Studio](#4.2).

Sources:
- `web/src/app/workbench-chrome.tsx:1-102`
- `web/src/features/library/projects.tsx:22-65`

---

## 4.3 Media Timeline and Playback

The media feature set (`features/media`) implements a multi-track timeline editor supporting audio clip splitting, ripple deletion, audio ducking, snapping, and timeline rendering. It integrates with a waveform audio player, voice picker dialogs, and real-time level meters.

For details, see [Media Timeline and Playback](#4.3).

Sources:
- `web/src/app/workbench-chrome.tsx:78-81`

---

## 4.4 Music Projects

Music projects (`features/music`) provide an editing workspace tailored for song creation. This includes lyric alignment, style preset management, history takes, instrumental toggles, and a now-playing stage with specialized song cover graphics.

For details, see [Music Projects](#4.4).

Sources:
- `web/src/features/library/projects.tsx:78-85`

---

## 4.5 Score Projects

Score projects (`features/score`) deliver a MIDI-compatible arrangement canvas and score inspector. Users can edit multi-track musical compositions, adjust tempos, handle SoundFont assignments, and execute import/export workflows directly from the browser UI.

For details, see [Score Projects](#4.5).

Sources:
- `web/src/features/library/projects.tsx:81-85`

---

## 4.6 Library, Projects and Characters

The library module (`features/library`) coordinates media archives, project templates, character definitions, and voice editors. It features specialized visual metaphors such as ticket stamps, record covers, and tape sleeves to distinguish content categories.

For details, see [Library, Projects and Characters](#4.6).

Sources:
- `web/src/features/library/projects.tsx:22-135`
- `web/src/features/library/characters.tsx:21-91`

---

## 4.7 Settings and AI Composer UI

The settings module (`features/settings`) manages general application preferences, AI provider connections, model package catalogs, storage locations, and software update channels. It also exposes shared AI composer widgets and Orca integration controls.

For details, see [Settings and AI Composer UI](#4.7).

Sources:
- `web/src/app/workbench-chrome.tsx:42-76`

---

## 4.8 Design System, Styles and i18n

The UI is styled using CSS cascade layers, layout tokens, and the `yovoice-paper` theme (`styles.css`). It relies on a shared primitive library from `@astryxdesign/core` and provides dual-language localization catalogs (`en` and `zh-cn`) with specialized formatting utilities.

For details, see [Design System, Styles and i18n](#4.8).

Sources:
- `web/src/app/workbench-chrome.tsx:47`
- `web/src/features/library/projects.tsx:26-59`

---

## UI Architecture & Code Mapping

The following diagram bridges the natural language space of the workbench interface to the underlying React component structure.

Title: Workbench Component Topology

```mermaid
graph TD
  App["App"] --> LocaleShell["LocaleShell"]
  LocaleShell --> WorkbenchChrome["WorkbenchChrome"]
  
  WorkbenchChrome --> SidebarNav["SidebarNav"]
  WorkbenchChrome --> NewProject["NewProject"]
  WorkbenchChrome --> ProjectsView["Projects"]
  WorkbenchChrome --> CharacterEditor["CharacterEditor"]
  WorkbenchChrome --> Settings["Settings"]
  
  CharacterEditor --> Studio["Studio"]
  CharacterEditor --> Inspector["Inspector"]
  CharacterEditor --> Player["Player"]

  classDef component fill:#fff,stroke:#000,stroke-width:1px;
  class App,LocaleShell,WorkbenchChrome,SidebarNav,NewProject,ProjectsView,CharacterEditor,Settings,Studio,Inspector,Player component;
```

Sources:
- `web/src/app/app.tsx:11-40`
- `web/src/app/workbench-chrome.tsx:46-102`
- `web/src/features/library/projects.tsx:22-97`
- `web/src/features/library/characters.tsx:21-91`

---

## Library and Editing Workflow Mapping

This second diagram illustrates how the project management and character editing layers map to their respective module implementations.

Title: Library and Character Entity Flow

```mermaid
graph LR
  UserAction["User Action"] --> NewProj["NewProject"]
  NewProj --> ReadImport["readImport"]
  NewProj --> CreateDraft["createDraft"]
  
  UserAction --> ProjList["Projects"]
  ProjList --> FilterDrafts["Filtered Drafts"]
  ProjList --> SaveDraft["save()"]
  
  UserAction --> CharEdit["CharacterEditor"]
  CharEdit --> GenPreview["character.preview"]
  CharEdit --> SaveChar["character.save"]

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class UserAction,NewProj,ReadImport,CreateDraft,ProjList,FilterDrafts,SaveDraft,CharEdit,GenPreview,SaveChar codeEntity;
```

Sources:
- `web/src/features/library/projects.tsx:22-97`
- `web/src/features/library/characters.tsx:21-91`

---

