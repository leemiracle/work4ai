<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 4 Terminal UI (pi-tui) · fetched 2026-11-19 -->

# Terminal UI (pi-tui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/docs/keybindings.md](packages/coding-agent/docs/keybindings.md)
- [packages/coding-agent/docs/tui.md](packages/coding-agent/docs/tui.md)
- [packages/coding-agent/src/core/keybindings.ts](packages/coding-agent/src/core/keybindings.ts)
- [packages/coding-agent/test/interactive-tui.test.ts](packages/coding-agent/test/interactive-tui.test.ts)
- [packages/coding-agent/test/keybindings.test.ts](packages/coding-agent/test/keybindings.test.ts)
- [packages/tui/README.md](packages/tui/README.md)
- [packages/tui/src/index.ts](packages/tui/src/index.ts)
- [packages/tui/src/keybindings.ts](packages/tui/src/keybindings.ts)
- [packages/tui/src/tui-alt-screen.ts](packages/tui/src/tui-alt-screen.ts)
- [packages/tui/src/tui-main-screen.ts](packages/tui/src/tui-main-screen.ts)
- [packages/tui/src/tui.ts](packages/tui/src/tui.ts)
- [packages/tui/test/keybindings.test.ts](packages/tui/test/keybindings.test.ts)
- [packages/tui/test/tui-alt-screen.test.ts](packages/tui/test/tui-alt-screen.test.ts)
- [packages/tui/test/tui-render.test.ts](packages/tui/test/tui-render.test.ts)

</details>



## Purpose and scope

`@earendil-works/pi-tui` is a minimal terminal UI framework for interactive CLI applications. It combines a component model with differential rendering and synchronized output to update the terminal without redrawing unchanged content [packages/tui/README.md:1-15](). This parent page introduces the package’s main parts and links to the detailed child pages.

Sources: [packages/tui/README.md:1-15]()

## Overview and Architecture

The package exposes a shared `TUI` interface and two renderer implementations: `TuiMainScreen`, which uses the terminal’s main buffer, and `TuiAltScreen`, which provides an application-owned viewport. Both work with `Component` instances that render lines and may handle input or invalidate cached output. The `Terminal` interface and `ProcessTerminal` provide the terminal boundary [packages/tui/README.md:55-62]()[packages/tui/src/index.ts:119-120]()[packages/tui/src/index.ts:158-186]()[packages/tui/src/tui.ts:124-155]().

The package also exports built-in components, key parsing and keybindings, terminal color utilities, and image-protocol support. These pieces let applications compose interfaces while keeping terminal rendering and input handling in the TUI layer [packages/tui/src/index.ts:39-78]()[packages/tui/src/index.ts:83-109]()[packages/tui/src/index.ts:122-157]().

**Diagram: pi-tui concepts mapped to package entities**

```mermaid
graph TD
  Terminal["Terminal"] -->|"implemented by"| ProcessTerminal["ProcessTerminal"]
  ProcessTerminal -->|"used by"| TuiMainScreen["TuiMainScreen"]
  ProcessTerminal -->|"used by"| TuiAltScreen["TuiAltScreen"]
  TuiMainScreen -->|"renders"| Component["Component"]
  TuiAltScreen -->|"renders"| Component
  Component -->|"composed with"| Container["Container"]
  Component -->|"composed with"| ScrollView["ScrollView"]
  TUI_KEYBINDINGS["TUI_KEYBINDINGS"] -->|"managed by"| KeybindingsManager["KeybindingsManager"]
  KeybindingsManager -->|"uses"| parseKey["parseKey"]
```

Sources: [packages/tui/src/index.ts:83-109]()[packages/tui/src/index.ts:119-120]()[packages/tui/src/index.ts:158-186]()[packages/tui/src/keybindings.ts:61-92]()

## Sub-Topics and Child Pages

### 4.1 TUI Core: Rendering and Terminal Abstraction

The core covers renderer behavior, terminal interaction, and viewport rendering. `TuiMainScreen` and `TuiAltScreen` share the public `TUI` surface, while the alternate-screen renderer supports an application-owned scrollable viewport. The package overview describes differential updates and synchronized output as central rendering features [packages/tui/README.md:3-10]()[packages/tui/src/index.ts:119-120]()[packages/tui/src/index.ts:184-186]().

For details, see [TUI Core: Rendering and Terminal Abstraction](#4.1).

Sources: [packages/tui/README.md:3-10]()[packages/tui/src/index.ts:119-120]()[packages/tui/src/index.ts:184-186]()

### 4.2 Editor, Input, and Keybindings

`Editor` and `Input` provide text-entry components; key parsing and `KeybindingsManager` support mapping terminal input to semantic actions. The keybinding namespace includes editor, input, selection, and alternate-screen actions [packages/tui/src/index.ts:42-52]()[packages/tui/src/index.ts:83-109]()[packages/tui/src/keybindings.ts:7-59]()[packages/tui/src/keybindings.ts:61-92]().

For details, see [Editor, Input, and Keybindings](#4.2).

Sources: [packages/tui/src/index.ts:42-52]()[packages/tui/src/index.ts:83-109]()[packages/tui/src/keybindings.ts:7-59]()[packages/tui/src/keybindings.ts:61-92]()

### 4.3 TUI Components Library

The component library includes content, layout, selection, scrolling, and loading components, including `Text`, `Markdown`, `SelectList`, `SettingsList`, `ScrollView`, `Box`, `VStack`, and `HStack`. Components follow the `Component` interface; the package also exports focus-related interfaces and terminal styling utilities [packages/tui/src/index.ts:39-78]()[packages/tui/src/index.ts:158-184]()[packages/tui/src/tui.ts:124-155]().

For details, see [TUI Components Library](#4.3).

Sources: [packages/tui/src/index.ts:39-78]()[packages/tui/src/index.ts:158-184]()[packages/tui/src/tui.ts:124-155]()

## Rendering Flow and Input Handling Sequence

The diagram connects terminal input and application UI concepts to package entities. A terminal implementation is supplied to a renderer; the renderer manages components and writes output. In fullscreen mode, `TuiAltScreen` also provides application-owned scrolling [packages/tui/README.md:55-62]()[packages/tui/src/index.ts:119-120]()[packages/tui/src/index.ts:184-186]().

**Diagram: terminal interaction mapped to pi-tui entities**

```mermaid
sequenceDiagram
  participant User as "User input"
  participant ProcessTerminal as "ProcessTerminal"
  participant Renderer as "TuiMainScreen or TuiAltScreen"
  participant Component as "Component"
  participant KeybindingsManager as "KeybindingsManager"

  User->>ProcessTerminal: "terminal input"
  ProcessTerminal->>Renderer: "input callback"
  Renderer->>KeybindingsManager: "resolve semantic key action"
  Renderer->>Component: "handleInput(data)"
  Renderer->>Component: "render(width)"
  Component-->>Renderer: "terminal lines"
  Renderer->>ProcessTerminal: "write updated output"
```

Sources: [packages/tui/src/index.ts:119-120]()[packages/tui/src/index.ts:158-186]()[packages/tui/src/tui.ts:124-155]()[packages/tui/src/keybindings.ts:61-92]()

Sources:
- [packages/tui/README.md:1-15]()
- [packages/tui/src/index.ts:39-78]()
- [packages/tui/src/index.ts:83-120]()
- [packages/tui/src/index.ts:158-196]()
- [packages/tui/src/keybindings.ts:7-92]()
- [packages/tui/src/tui.ts:124-155]()

---

