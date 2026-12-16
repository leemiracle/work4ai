<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · extra page TUI Engine and Rendering · fetched 2026-12-14 -->

# TUI Engine and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tui/src/observability/local-observability.ts](packages/tui/src/observability/local-observability.ts)
- [packages/tui/src/tui/controller/interaction/external-editor-flow.ts](packages/tui/src/tui/controller/interaction/external-editor-flow.ts)
- [packages/tui/src/tui/controller/projection/turn-live-projection.ts](packages/tui/src/tui/controller/projection/turn-live-projection.ts)
- [packages/tui/src/tui/engine/LOCAL_CHANGES.json](packages/tui/src/tui/engine/LOCAL_CHANGES.json)
- [packages/tui/src/tui/engine/LOCAL_CHANGES.md](packages/tui/src/tui/engine/LOCAL_CHANGES.md)
- [packages/tui/src/tui/engine/components/markdown.ts](packages/tui/src/tui/engine/components/markdown.ts)
- [packages/tui/src/tui/engine/components/scroll-view.ts](packages/tui/src/tui/engine/components/scroll-view.ts)
- [packages/tui/src/tui/engine/terminal.ts](packages/tui/src/tui/engine/terminal.ts)
- [packages/tui/src/tui/engine/tui-alt-screen.ts](packages/tui/src/tui/engine/tui-alt-screen.ts)
- [packages/tui/src/tui/engine/tui-main-screen.ts](packages/tui/src/tui/engine/tui-main-screen.ts)
- [packages/tui/src/tui/engine/tui.ts](packages/tui/src/tui/engine/tui.ts)
- [packages/tui/src/tui/features/transcript/panel.ts](packages/tui/src/tui/features/transcript/panel.ts)
- [packages/tui/src/tui/platform/observed-terminal.ts](packages/tui/src/tui/platform/observed-terminal.ts)
- [packages/tui/src/tui/renderer/interactive-renderer.ts](packages/tui/src/tui/renderer/interactive-renderer.ts)
- [packages/tui/src/tui/shell/chat-layout.ts](packages/tui/src/tui/shell/chat-layout.ts)
- [packages/tui/src/tui/shell/frame.ts](packages/tui/src/tui/shell/frame.ts)
- [packages/tui/src/tui/shell/interaction-surface.ts](packages/tui/src/tui/shell/interaction-surface.ts)
- [packages/tui/src/tui/shell/surface-host.ts](packages/tui/src/tui/shell/surface-host.ts)
- [packages/tui/src/tui/transcript/model.ts](packages/tui/src/tui/transcript/model.ts)
- [packages/tui/src/tui/transcript/presentation/literal-text.ts](packages/tui/src/tui/transcript/presentation/literal-text.ts)
- [packages/tui/src/tui/transcript/view.ts](packages/tui/src/tui/transcript/view.ts)
- [packages/tui/test/unit/tui-background-work-panel.test.ts](packages/tui/test/unit/tui-background-work-panel.test.ts)
- [packages/tui/test/unit/tui-engine-local-deltas.test.ts](packages/tui/test/unit/tui-engine-local-deltas.test.ts)
- [packages/tui/test/unit/tui-feature-viewport-contract.test.ts](packages/tui/test/unit/tui-feature-viewport-contract.test.ts)
- [packages/tui/test/unit/tui-scrollbar-interaction.test.ts](packages/tui/test/unit/tui-scrollbar-interaction.test.ts)
- [packages/tui/test/unit/tui-surface-host.test.ts](packages/tui/test/unit/tui-surface-host.test.ts)
- [packages/tui/test/unit/tui-terminal-output.test.ts](packages/tui/test/unit/tui-terminal-output.test.ts)
- [packages/tui/test/unit/tui-transcript-view.test.ts](packages/tui/test/unit/tui-transcript-view.test.ts)
- [packages/tui/test/unit/tui/transcript/panel-literal-user-text.test.ts](packages/tui/test/unit/tui/transcript/panel-literal-user-text.test.ts)
- [packages/tui/test/unit/tui/transcript/presentation/literal-text.test.ts](packages/tui/test/unit/tui/transcript/presentation/literal-text.test.ts)

</details>



This leaf page documents the architecture and implementation of the text-based user interface (TUI) engine and rendering pipeline in `packages/tui`, covering the terminal abstraction layer, differential rendering (`TuiBase` and `TuiMainScreen`), layout containers (`TuiChatLayout` and `TuiSurfaceHost`), scrolling mechanisms (`ScrollView`), transcript projections (`TranscriptView`), and editor widgets (`Editor`).

---

## 1. Terminal Abstraction and Engine Core

The TUI engine is built on top of a canonical Pi TUI framework fork (recorded in `packages/tui/src/tui/engine/LOCAL_CHANGES.json`) adapted for strict TypeScript (`ES2022`) and NodeNext module semantics. The core terminal abstraction resides in `packages/tui/src/tui/engine/terminal.ts` and `packages/tui/src/tui/engine/tui.ts` [packages/tui/src/tui/engine/tui.ts:1-65]().

The `Terminal` abstraction decouples rendering logic from raw process I/O, managing terminal resizing, alternate and main screen modes, mouse event dispatch (SGR protocol), and color capability detection. The base renderer `TuiBase` coordinates component trees, focus tracking, and input distribution [packages/tui/src/tui/engine/tui.ts:1-65]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    Terminal["Terminal (terminal.ts)"]
    TuiBase["TuiBase (tui.ts)"]
    TuiMainScreen["TuiMainScreen (tui-main-screen.ts)"]
    TuiAltScreen["TuiAltScreen (tui-alt-screen.ts)"]
    Component["Component (tui.ts)"]
  end

  Terminal -->|"drives I/O & resize"| TuiBase
  TuiBase -->|"extends"| TuiMainScreen
  TuiBase -->|"extends"| TuiAltScreen
  TuiBase -->|"manages tree"| Component
  TuiMainScreen -->|"renders to main scrollback"| Terminal
```
*Figure 1: Terminal Abstraction and Engine Core Architecture*

Sources: `packages/tui/src/tui/engine/tui.ts`, `packages/tui/src/tui/engine/terminal.ts`, `packages/tui/src/tui/engine/tui-main-screen.ts`

---

## 2. Differential Rendering Engine (`TuiBase` & `TuiMainScreen`)

`TuiMainScreen` (`packages/tui/src/tui/engine/tui-main-screen.ts`) renders directly into the terminal's main screen and scrollback buffer using differential updates. Unlike alternate-screen UIs that clear the screen on every frame, `TuiMainScreen` compares previous and current line arrays to output minimal ANSI cursor movements and line rewrites.

Key mechanisms in `TuiMainScreen`:
- **BoundedTerminalWriter**: Chunks large render writes up to 1MB (`MAX_RENDER_WRITE_CHARS`) to prevent exceeding V8 maximum string length during massive transcripts [packages/tui/src/tui/engine/tui-main-screen.ts:28-78]().
- **Frame Wrappers**: Emits `BEGIN_RENDER_FRAME` (`\x1b[?2026h\x1b[?7l`) to disable autowrap temporarily during frame painting and prevent soft-wrapping artifact bugs [packages/tui/src/tui/engine/tui-main-screen.ts:21-22]().
- **OSC 133 / Semantic Zone Filtering**: Strips internal navigation marks and zone prefixes to keep raw terminal emulators clean during cursor differential updates [packages/tui/src/tui/engine/tui-main-screen.ts:9-14]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    RenderTrigger["requestRender() / renderNow()"] --> BuildLines["Component.render(width)"]
    BuildLines --> MainScreen["TuiMainScreen.render()"]
    MainScreen --> DiffEngine["Line-by-line diff comparison"]
    DiffEngine --> BoundedWriter["BoundedTerminalWriter"]
    BoundedWriter --> TermWrite["terminal.write(ansiSequence)"]
  end
```
*Figure 2: Differential Rendering Data Flow*

Sources: `packages/tui/src/tui/engine/tui-main-screen.ts`, `packages/tui/src/tui/engine/LOCAL_CHANGES.json`

---

## 3. Scroll View and Viewport Management

`ScrollView` (`packages/tui/src/tui/engine/components/scroll-view.ts`) manages scroll offsets, wheel events, and scrollbar rendering. It supports widened mouse hit spans for scrollbar thumbs, overscroll containment, and following end state (`follow: 'end'`) during streaming agent responses.

```mermaid
graph TD
  subgraph "Code Entity Space"
    ScrollView["ScrollView (scroll-view.ts)"] --> Scrollbar["Scrollbar Rendering & Hit Detection"]
    ScrollView --> Viewport["Virtual Viewport Management"]
    ScrollView --> MouseEvents["handleMouse() SGR dispatch"]
  end
```
*Figure 3: ScrollView Architecture*

Sources: `packages/tui/src/tui/engine/components/scroll-view.ts`, `packages/tui/test/unit/tui-scrollbar-interaction.test.ts`

---

## 4. Chat Layout and Surface Host

Layout management is split between generic layout composition primitives (`ScrollView`, `VStack`) and application-specific chrome like `TuiChatLayout` and `TuiSurfaceHost`.

### Chat Layout
`TuiChatLayout` (`packages/tui/src/tui/shell/chat-layout.ts`) coordinates the main conversational surface. It arranges welcome banners, notice notifications, the scrolling transcript, interaction panels, activity indicators, goals, follow-ups, background tasks, the composer widget, and status bars into a unified flexible layout structure [packages/tui/src/tui/shell/chat-layout.ts:85-168]().

### Surface Host
`TuiSurfaceHost` (`packages/tui/src/tui/shell/surface-host.ts`) manages switching between the chat view and full-screen feature screens (such as settings, model pickers, theme selectors, or plan reviews). It maintains a feature stack (`pushFeature`, `popFeature`, `clearFeatures`) and layered chat overlays (`pushChatLayer`), managing focus restoration and mode transitions [packages/tui/src/tui/shell/surface-host.ts:57-136]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    SurfaceHost["TuiSurfaceHost (surface-host.ts)"]
    ChatLayout["TuiChatLayout (chat-layout.ts)"]
    ScrollView["ScrollView (scroll-view.ts)"]
    FeatureStack["featureStack / pushFeature()"]
  end

  SurfaceHost -->|"hosts chat root"| ChatLayout
  ChatLayout -->|"wraps body in"| ScrollView
  SurfaceHost -->|"manages overlays/screens"| FeatureStack
```
*Figure 4: Surface and Layout Hierarchy*

Sources: `packages/tui/src/tui/shell/chat-layout.ts`, `packages/tui/src/tui/shell/surface-host.ts`, `packages/tui/src/tui/engine/components/scroll-view.ts`

---

## 5. Transcript View and Rendering

`TranscriptView` (`packages/tui/src/tui/transcript/view.ts`) is responsible for rendering conversation turns, assistant messages, tool invocations, and execution blocks. 

### Projection and Caching
- **TranscriptProjectionWindow**: Limits the active rendering scope to prevent unbounded memory growth over long sessions (`maxInitialTurns`, `maxProjectedCells`) [packages/tui/src/tui/transcript/view.ts:134-142]().
- **Unit Cache**: Caches rendered lines per cell unit, indexed by content signatures and terminal widths to optimize frame generation times [packages/tui/src/tui/transcript/view.ts:68-75]().
- **Streaming Presentation Pacer**: Paces re-presentation of streaming assistant text to maintain smooth frame delivery rates [packages/tui/src/tui/transcript/view.ts:124-127]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    TranscriptStore["TranscriptStore"] --> TranscriptView["TranscriptView (view.ts)"]
    TranscriptView --> ProjectionWindow["TranscriptProjectionWindow"]
    ProjectionWindow --> UnitCache["unitCache (Map<string, lines>)"]
    UnitCache --> MarkdownComp["Markdown / Text Components"]
    MarkdownComp --> TerminalOutput["Terminal Frame Output"]
  end
```
*Figure 5: Transcript View Projection and Caching Pipeline*

Sources: `packages/tui/src/tui/transcript/view.ts`

---

## 6. Editor Widgets and Input Handling

The `Editor` class (`packages/tui/src/tui/widgets/editor/editor.ts`) wraps Pi's underlying editor engine (`packages/tui/src/tui/engine/components/editor.ts`) to provide feature-rich prompt composer capabilities.

### Key Enhancements over Base Pi Editor
- **Plugin Mentions**: Encodes and decodes `@plugin` mentions (`packages/tui/src/tui/widgets/editor/plugin-mentions.ts`), tracking inline mention ranges and autocomplete triggers.
- **Attachment Placeholders**: Manages serializable attachment elements and placeholder markup within draft snapshots.
- **Undo Extension State**: Captures and restores custom attachment and plugin collections across undo/redo history trees.
- **Paste Normalization**: Intercepts clipboard pastes through `normalizeComposerPasteText` to clean carriage returns and control characters.

```mermaid
graph TD
  subgraph "Code Entity Space"
    EditorWidget["Editor (editor.ts)"] --> PiEditor["PiEditor (components/editor.ts)"]
    EditorWidget --> PluginMentions["plugin-mentions.ts"]
    EditorWidget --> PasteNorm["normalizeComposerPasteText()"]
    EditorWidget --> UndoExt["captureUndoExtensionState()"]
  end
```
*Figure 6: Editor Widget Architecture*

Sources: `packages/tui/src/tui/widgets/editor/editor.ts`, `packages/tui/src/tui/engine/components/editor.ts`

---

