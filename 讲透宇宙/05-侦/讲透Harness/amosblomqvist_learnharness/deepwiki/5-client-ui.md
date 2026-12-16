<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 5 Client UI · fetched 2026-11-13 -->

# Client UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation.tsx](components/dictation.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [components/sidebar.tsx](components/sidebar.tsx)
- [electron/main.cjs](electron/main.cjs)
- [electron/preload.cjs](electron/preload.cjs)
- [tests/desktop-platform.test.ts](tests/desktop-platform.test.ts)
- [tests/file-path-preload.test.ts](tests/file-path-preload.test.ts)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)

</details>



This page provides a high-level overview of the Next.js client architecture within the `learnharness` codebase. The client application acts as a single-page style interface embedded inside either standard browser windows or an Electron desktop shell. It handles state synchronization, markdown stream rendering, knowledge graph integration, interactive training docks, and global keyboard shortcuts.

For deep implementation details, see the child pages:
- [App Shell, Sidebar & Keyboard](#5.1)
- [Session Entry Surfaces](#5.2)
- [Chat Session View](#5.3)
- [Plan Diagrams](#5.4)
- [Artifacts & Job Cards](#5.5)
- [Settings UI & Model Picker](#5.6)

---

## Client UI Architecture & Layout Subsystems

The client UI is structured around a persistent layout shell (`SidebarProvider`) that maintains sidebar open states across page reloads via `localStorage` [components/sidebar.tsx:32-114](). Global keyboard event handlers capture commands at the window level using a pure action registry [src/core/keyboard.ts:57-88]() to drive navigation and shortcuts without component tight-coupling.

```mermaid
graph TD
    RootLayout["Root Layout"] --> SidebarProv["SidebarProvider\n[components/sidebar.tsx:98]"]
    SidebarProv --> AppShell["AppShell & Inline Sidebar\n[components/sidebar.tsx:27]"]
    SidebarProv --> KeyShortcuts["KeyboardShortcuts\n[components/keyboard-shortcuts.tsx:46]"]
    KeyShortcuts --> KeyRegistry["effectiveKeymap()\n[src/core/keyboard.ts:122]"]
    AppShell --> HomeSurface["Home Surface\n[app/page.tsx:10]"]
    AppShell --> NewSessionDraft["New Session Draft\n[app/chat/new/page.tsx:18]"]
    AppShell --> ChatView["Chat Session View\n[components/chat.tsx:1]"]
```
*Figure 1: Client UI subsystem mapping natural language architecture to code entities.*

Sources: `components/sidebar.tsx:32-114`, `components/sidebar.tsx:98`, `components/sidebar.tsx:27`, `components/keyboard-shortcuts.tsx:46`, `src/core/keyboard.ts:57-131`, `app/page.tsx:10-22`

---

## 5.1 App Shell, Sidebar & Keyboard

The app shell wraps all views with an inline, toggleable sidebar (`SidebarProvider`) that avoids modal focus theft and persists visibility states [components/sidebar.tsx:25-114](). Narrow-window behavior automatically collapses the sidebar below specified pixel thresholds (`SIDEBAR_AUTOCLOSE = 928`) and restores it when widened [components/sidebar.tsx:35-50](). Window-level keyboard listeners intercept key combinations (`KeyboardShortcuts`), suppressing default browser behaviors like Tab navigation while mapping custom shortcuts (`mod+b`, `mod+k`, `shift+tab`) to window events via a unified registry [components/keyboard-shortcuts.tsx:60-144](), [src/core/keyboard.ts:22-88](). Styling and visual tokens are governed by design variables defined in `app/globals.css` [app/globals.css:32-103]().

For details, see [App Shell, Sidebar & Keyboard](#5.1).

Sources: `components/sidebar.tsx:25-144`, `components/keyboard-shortcuts.tsx:60-144`, `src/core/keyboard.ts:22-88`, `app/globals.css:32-103`

---

## 5.2 Session Entry Surfaces

Session creation starts at entry surfaces such as the root home page (`HomePage`) [app/page.tsx:10-22]() and the draft creation view (`NewSessionPage`) [app/chat/new/page.tsx:18-30](). Sessions are sessionless until the first message is dispatched, at which point a chat record is initialized server-side with titles derived from user prompts [app/chat/new/page.tsx:8-17](). Setup dialogs and BYOK (Bring Your Own Key) model slot gates enforce configuration preconditions (`slotsConfigured`) before allowing interaction [app/page.tsx:15-20](), [app/chat/new/page.tsx:26]().

For details, see [Session Entry Surfaces](#5.2).

Sources: `app/page.tsx:10-22`, `app/chat/new/page.tsx:8-30`

---

## 5.3 Chat Session View

The chat view coordinates real-time server synchronization, transcript projections, and complex interaction docks via `Chat` [components/chat.tsx:1](). It houses state machines for quiz/probe/ask/explain workflows (`QuestionDock`) [components/question-dock.tsx:102](), an input composer supporting dictation mirror patterns (`ChatSessionComposer`, `Composer`, `enterAction`) [components/composer.tsx:24-40](), and robust markdown rendering pipelines utilizing streamdown, KaTeX math delimiters, and mermaid diagram overlays. 

```mermaid
graph TD
    ChatView["Chat Component\n[components/chat.tsx:1]"] --> TransProj["Transcript Projection\n[components/chat.tsx:11]"]
    ChatView --> QuestionDock["Question Dock\n[components/question-dock.tsx:102]"]
    ChatView --> Composer["ChatSessionComposer\n[components/composer.tsx:46]"]
    Composer --> EnterAction["enterAction()\n[components/composer.tsx:24]"]
    ChatView --> DictationBar["DictationBar & STT\n[components/dictation.tsx:96]"]
```
*Figure 2: Chat Session View sub-components mapping layout elements to code structures.*

For details, see [Chat Session View](#5.3).

Sources: `components/chat.tsx:1`, `components/question-dock.tsx:102`, `components/composer.tsx:24-46`, `components/dictation.tsx:96`

---

## 5.4 Plan Diagrams

Plans are rendered via a Directed Acyclic Graph (DAG) layout engine that projects hierarchical execution trees, milestone dependencies, and marginalia. Components such as `PlanBlock` [components/plan-block.tsx:51]() and `PlanPopup` render execution steps and node states directly within the client interface alongside marginalia containers [components/plan-window.tsx:52]().

For details, see [Plan Diagrams](#5.4).

Sources: `components/plan-block.tsx:51`, `components/plan-window.tsx:52`, `src/core/keyboard.ts:43-54`

---

## 5.5 Artifacts & Job Cards

The artifacts layer manages dispatch, job execution, tool calls, visual renders, demos, and live steering cards (`LiveToolCard`, `SubagentSteerCard`, `AnsweredCard`) [components/chat.tsx:21-26](). These interactive UI cards present background execution results and subagent outputs within dedicated routes and expandable panels.

For details, see [Artifacts & Job Cards](#5.5).

Sources: `components/chat.tsx:21-26`, `components/sidebar.tsx:55-70`

---

## 5.6 Settings UI & Model Picker

The settings interface centralizes configuration management across agent behaviors, API keys, keyboard map overrides, and appearance themes through `SettingsDialog` [components/settings/settings-dialog.tsx:15](). It provides a model selection control backed by pricing resolution and cost summaries.

For details, see [Settings UI & Model Picker](#5.6).

Sources: `components/sidebar.tsx:15-18`, `components/settings/settings-dialog.tsx:15`, `src/core/keyboard.ts:95-144`

---

