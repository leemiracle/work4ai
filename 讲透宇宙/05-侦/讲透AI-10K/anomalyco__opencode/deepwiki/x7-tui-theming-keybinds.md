<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page TUI Theming & Keybinds · fetched 2026-11-19 -->

# TUI Theming & Keybinds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/theme/src/tui/expand.ts](packages/theme/src/tui/expand.ts)
- [packages/theme/src/tui/index.ts](packages/theme/src/tui/index.ts)
- [packages/theme/src/tui/resolve.ts](packages/theme/src/tui/resolve.ts)
- [packages/theme/src/tui/schema.ts](packages/theme/src/tui/schema.ts)
- [packages/theme/src/tui/syntax.ts](packages/theme/src/tui/syntax.ts)
- [packages/theme/src/tui/types.ts](packages/theme/src/tui/types.ts)
- [packages/theme/src/tui/v1-migrate-new-designs.ts](packages/theme/src/tui/v1-migrate-new-designs.ts)
- [packages/theme/src/tui/v1-migrate.ts](packages/theme/src/tui/v1-migrate.ts)
- [packages/tui/src/component/command-palette.tsx](packages/tui/src/component/command-palette.tsx)
- [packages/tui/src/component/model-options.tsx](packages/tui/src/component/model-options.tsx)
- [packages/tui/src/component/session-tabs.tsx](packages/tui/src/component/session-tabs.tsx)
- [packages/tui/src/component/tab-pulse.tsx](packages/tui/src/component/tab-pulse.tsx)
- [packages/tui/src/config/v1/keybind.ts](packages/tui/src/config/v1/keybind.ts)
- [packages/tui/src/context/keymap.tsx](packages/tui/src/context/keymap.tsx)
- [packages/tui/src/context/session-tabs-model.ts](packages/tui/src/context/session-tabs-model.ts)
- [packages/tui/src/context/session-tabs.tsx](packages/tui/src/context/session-tabs.tsx)
- [packages/tui/src/context/theme.tsx](packages/tui/src/context/theme.tsx)
- [packages/tui/src/feature-plugins/system/storybook/footer.tsx](packages/tui/src/feature-plugins/system/storybook/footer.tsx)
- [packages/tui/src/feature-plugins/system/storybook/one-cell-spinner.tsx](packages/tui/src/feature-plugins/system/storybook/one-cell-spinner.tsx)
- [packages/tui/src/feature-plugins/system/storybook/session-tabs.tsx](packages/tui/src/feature-plugins/system/storybook/session-tabs.tsx)
- [packages/tui/src/mini/theme.ts](packages/tui/src/mini/theme.ts)
- [packages/tui/src/routes/session/message-navigation.ts](packages/tui/src/routes/session/message-navigation.ts)
- [packages/tui/src/theme/assets/v2/opencode.json](packages/tui/src/theme/assets/v2/opencode.json)
- [packages/tui/src/theme/assets/v2/opencode2.json](packages/tui/src/theme/assets/v2/opencode2.json)
- [packages/tui/src/theme/component.ts](packages/tui/src/theme/component.ts)
- [packages/tui/src/theme/index.ts](packages/tui/src/theme/index.ts)
- [packages/tui/src/theme/v1.ts](packages/tui/src/theme/v1.ts)
- [packages/tui/src/util/marquee.ts](packages/tui/src/util/marquee.ts)
- [packages/tui/test/cli/tui/command-palette.test.tsx](packages/tui/test/cli/tui/command-palette.test.tsx)
- [packages/tui/test/cli/tui/message-navigation.test.ts](packages/tui/test/cli/tui/message-navigation.test.ts)
- [packages/tui/test/cli/tui/theme-mode.test.tsx](packages/tui/test/cli/tui/theme-mode.test.tsx)
- [packages/tui/test/component/session-tabs-marquee.test.ts](packages/tui/test/component/session-tabs-marquee.test.ts)
- [packages/tui/test/component/session-tabs-mouse.test.tsx](packages/tui/test/component/session-tabs-mouse.test.tsx)
- [packages/tui/test/component/session-tabs-status.test.tsx](packages/tui/test/component/session-tabs-status.test.tsx)
- [packages/tui/test/component/tab-pulse.test.tsx](packages/tui/test/component/tab-pulse.test.tsx)
- [packages/tui/test/config.test.tsx](packages/tui/test/config.test.tsx)
- [packages/tui/test/context/session-tabs-model.test.ts](packages/tui/test/context/session-tabs-model.test.ts)
- [packages/tui/test/context/session-tabs.test.tsx](packages/tui/test/context/session-tabs.test.tsx)
- [packages/tui/test/keymap.test.tsx](packages/tui/test/keymap.test.tsx)
- [packages/tui/test/mini/footer.test.ts](packages/tui/test/mini/footer.test.ts)
- [packages/tui/test/mini/theme.test.ts](packages/tui/test/mini/theme.test.ts)
- [packages/tui/test/theme.test.ts](packages/tui/test/theme.test.ts)
- [packages/tui/test/theme/v2/component.test.ts](packages/tui/test/theme/v2/component.test.ts)
- [packages/tui/test/theme/v2/resolve.test.ts](packages/tui/test/theme/v2/resolve.test.ts)
- [packages/tui/test/theme/v2/select.test.ts](packages/tui/test/theme/v2/select.test.ts)
- [packages/tui/test/theme/v2/types.typecheck.ts](packages/tui/test/theme/v2/types.typecheck.ts)
- [packages/tui/test/theme/v2/v1-migrate.test.ts](packages/tui/test/theme/v2/v1-migrate.test.ts)
- [packages/tui/test/util/marquee.test.ts](packages/tui/test/util/marquee.test.ts)

</details>



## Purpose & Scope

This page documents the technical implementation of the Terminal User Interface (TUI) theming and keybinding subsystems in OpenCode. It covers the `packages/theme` TUI theme schema, v1 migration rules, token resolution pipelines, the SolidJS theme context, and the `packages/tui` keybinding configuration schema centered around the leader-key model.

Sources: [packages/tui/src/context/theme.tsx:1-125](), [packages/tui/src/config/v1/keybind.ts:1-35]()

---

## Theme Schema, Resolution & V1 Migration (`packages/theme`)

The theme layer specifies structure and validation for color tokens, syntax highlighting styles, and UI surface styling.

- **Schema Definition**: The theme schema validates theme definitions to ensure structural consistency and correctness of color tokens and surface styles (`packages/theme/src/tui/schema.ts`()).
- **Resolution**: The pipeline resolves user-supplied themes by merging base themes like `opencode` with user overrides, producing a fully resolved `ResolvedTheme` object with concrete `RGBA` colors for terminal rendering (`packages/theme/src/tui/resolve.ts`()).
- **V1 Migration**: Legacy theme documents in version 1 format are automatically migrated to the v2 schema using the `migrateV1` function (`packages/theme/src/tui/v1-migrate.ts`()). This migration includes semantic mapping of legacy color tokens to the new format's hues, categorical colors, and syntax styles, as tested in `[packages/tui/test/theme/v2/v1-migrate.test.ts:1-61]()`.

### Data Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserThemeReq["User specifies v1/v2 theme or custom JSON configuration"]
    end

    subgraph "Code Entity Space"
        LegacyInput["Legacy v1 Theme JSON\n(ThemeV1Json)"]
        UserThemeReq -->|Either| LegacyInput
        LegacyInput --> V1Migrate["migrateV1()\n(packages/theme/src/tui/v1-migrate.ts)"]
        UserThemeReq -->|Or Direct| ParseTheme["parseTheme()\n(packages/tui/src/theme/index.ts:69-79)"]
        V1Migrate --> ParseTheme
        ParseTheme --> ResolveThemeDoc["resolveThemeDocument()\n(packages/theme/src/tui/index.ts)"]
        ResolvedTheme["ResolvedTheme\n(packages/theme/src/tui/types.ts)"]
        ResolveThemeDoc --> ResolvedTheme
        ResolvedTheme --> ComponentTheme["createComponentTheme()\n(packages/tui/src/theme/component.ts)"]
    end
```
Sources: [packages/tui/src/context/theme.tsx:1-10](), [packages/theme/src/tui/v1-migrate.ts](), [packages/theme/src/tui/schema.ts](), [packages/theme/src/tui/resolve.ts](), [packages/tui/src/theme/index.ts:69-79](), [packages/tui/src/theme/component.ts:1-8](), [packages/tui/test/theme/v2/v1-migrate.test.ts:1-61]()

---

## Theme Context & State Management (`packages/tui/src/context/theme.tsx`)

The SolidJS theme context provides a reactive store and lifecycle management for theme state, exposed via a context (`ThemeProvider`) that wraps the TUI components (`packages/tui/src/context/theme.tsx:123-142`()).

### Core Responsibilities

- **Mode and Theme Selection**: Tracks `mode` states (`dark`, `light`, or `system`) and the currently active theme name (`store.active`) (`packages/tui/src/context/theme.tsx:113-118`()).
- **Locking and Override**: The theme mode can be pinned by user configuration to either dark or light mode (`store.lock`), otherwise it follows system preferences via renderer queries (`packages/tui/src/context/theme.tsx:135-159`()).
- **Theme Discovery and Subscription**: Uses a `ThemeSource` (e.g., file system discovery) for discovering custom theme definitions and supports dynamic refresh via `SIGUSR2` (`packages/tui/src/context/theme.tsx:63-76`()).
- **Terminal Palette Integration**: For `system` mode, queries the terminal renderer to detect the active CLI palette (16 colors) and synthesizes a matching theme. It caches and persists this palette (`packages/tui/src/context/theme.tsx:177-214`()).

### Reactive Data Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        SwitchTheme["User triggers theme change (UI, config, command)"]
    end

    subgraph "Code Entity Space"
        SwitchTheme --> ThemeContext["ThemeProvider State Store\n(packages/tui/src/context/theme.tsx:113-118)"]
        ThemeContext --> DiscoverThemes["ThemeSource.discover()\n(packages/tui/src/context/theme.tsx:68-76)"]
        ThemeContext --> SetSystemTheme["setSystemTheme()\n(packages/tui/src/theme/index.ts:93-96)"]
        SetSystemTheme --> Renderer["useRenderer()\n(@opentui/solid)"]
        Renderer --> Paint["Terminal Viewport Repaint"]
    end
```
Sources: [packages/tui/src/context/theme.tsx:63-118](), [packages/tui/src/context/theme.tsx:135-214](), [packages/tui/src/theme/index.ts:93-96]()

---

## Keybind Configuration & Leader-Key Model (`packages/tui/src/config/v1/keybind.ts`)

The TUI keybinding system maps keyboard event sequences to internal action commands, supporting single and multi-key bindings with a configurable leader key mechanism (`packages/tui/src/config/v1/keybind.ts:1-35`()).

### Key Concepts

- **Binding Schema**: The keybind schema accepts simple strings (e.g., `"ctrl+x"`), objects with detailed keystroke and event modifiers (`KeyStroke`), arrays of items, or explicit `false`/`none` disabling. This is defined by `BindingValueSchema` (`packages/tui/src/config/v1/keybind.ts:28-34`()).
- **Leader Key**: A configurable leader key (default `"ctrl+x"`) acts as a prefix (`packages/tui/src/config/v1/keybind.ts:41`). After pressing the leader key, subsequent keypresses are interpreted as leader sequences within a timeout window (`leader.timeout` in `packages/tui/test/config.test.tsx:21-43`()).
- **Default Keybinds**: The `Definitions` object enumerates all recognized commands and their default key assignments, including session tab management, editor commands, application controls, and debugging aids (`packages/tui/src/config/v1/keybind.ts:45-131`()).

### Example Default Bindings

| Action | Default Binding(s) | Description |
|---|---|---|
| `leader` | `ctrl+x` | Leader key used for multi-key combos |
| `session_new` | `<leader>n` | Create a new session |
| `session_tab_next` | `ctrl+tab,alt+down` | Switch to next tab |
| `session_tab_close` | `<leader>w` | Close current tab |
| `app_exit` | `ctrl+c,ctrl+d,<leader>q` | Exit the application |

Sources: [packages/tui/src/config/v1/keybind.ts:28-131](), [packages/tui/test/config.test.tsx:21-43]()

---

## Integration Overview

Both theme and keybind systems integrate into TUI contexts enabling reactive usage:

- Themes are provided via `ThemeProvider` which resolves colors and tokens dynamically (`packages/tui/src/context/theme.tsx:123-214`()).
- Keybinds are configured via the TUI configuration schema (`packages/tui/test/config.test.tsx:79-90`) and parsed/migrated from v1 definitions (`packages/tui/src/config/v1/keybind.ts`).
- User interaction is handled by key event dispatchers that interpret keybinds, including leader sequences, and execute corresponding application commands.

```mermaid
flowchart LR
  Themes["Theme Provider\n(packages/tui/src/context/theme.tsx)"] --> TUI["TUI Components & Renderer"]
  Keybinds["Keybind Config & Parsing\n(packages/tui/src/config/v1/keybind.ts)"] --> InputHandler["Input Event Handler\n(@opentui/solid)"]
  InputHandler --> TUI
  TUI --> Renderer["Render Terminal Output"]
```
Sources: [packages/tui/src/context/theme.tsx:123-214](), [packages/tui/src/config/v1/keybind.ts:1-131](), [packages/tui/test/config.test.tsx:79-90]()

---

# Summary Table

| Aspect | Location / Module | Notes |
|---|---|---|
| Theme Schema | `packages/theme/src/tui/schema.ts` | Validation and parsing |
| V1 Migration | `packages/theme/src/tui/v1-migrate.ts` | Migrate legacy theme JSON |
| Theme Resolution | `packages/theme/src/tui/resolve.ts` | Produce resolved theme tokens |
| Theme Context Provider | `packages/tui/src/context/theme.tsx` | Reactive theme management & palette |
| Keybind Schema & Defaults | `packages/tui/src/config/v1/keybind.ts` | Key binding definitions & leader key |
| Keybind Config Resolve | `packages/tui/test/config.test.tsx` | Merge config and apply leader-timeout |

Sources:
[packages/tui/src/context/theme.tsx:1-125](),
[packages/theme/src/tui/v1-migrate.ts](),
[packages/theme/src/tui/schema.ts](),
[packages/theme/src/tui/resolve.ts](),
[packages/tui/src/config/v1/keybind.ts:1-131](),
[packages/tui/test/config.test.tsx:21-90]()

---

