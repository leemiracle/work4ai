<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · extra page Console Architecture and Rendering · fetched 2026-11-19 -->

# Console Architecture and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/ruflo-console-tour.gif](docs/assets/ruflo-console-tour.gif)
- [plugins/ruflo-console/.claude-plugin/plugin.json](plugins/ruflo-console/.claude-plugin/plugin.json)
- [plugins/ruflo-console/CHANGELOG.md](plugins/ruflo-console/CHANGELOG.md)
- [plugins/ruflo-console/README.md](plugins/ruflo-console/README.md)
- [plugins/ruflo-console/hooks/actions.ts](plugins/ruflo-console/hooks/actions.ts)
- [plugins/ruflo-console/hooks/bindings.ts](plugins/ruflo-console/hooks/bindings.ts)
- [plugins/ruflo-console/hooks/commands.ts](plugins/ruflo-console/hooks/commands.ts)
- [plugins/ruflo-console/hooks/controller.ts](plugins/ruflo-console/hooks/controller.ts)
- [plugins/ruflo-console/hooks/data/mcp-run.ts](plugins/ruflo-console/hooks/data/mcp-run.ts)
- [plugins/ruflo-console/hooks/dispatch.ts](plugins/ruflo-console/hooks/dispatch.ts)
- [plugins/ruflo-console/hooks/drill-logs.ts](plugins/ruflo-console/hooks/drill-logs.ts)
- [plugins/ruflo-console/hooks/gfx/boot-cyber.ts](plugins/ruflo-console/hooks/gfx/boot-cyber.ts)
- [plugins/ruflo-console/hooks/gfx/boot.ts](plugins/ruflo-console/hooks/gfx/boot.ts)
- [plugins/ruflo-console/hooks/gfx/orbital.ts](plugins/ruflo-console/hooks/gfx/orbital.ts)
- [plugins/ruflo-console/hooks/gfx/pictures.ts](plugins/ruflo-console/hooks/gfx/pictures.ts)
- [plugins/ruflo-console/hooks/harness.ts](plugins/ruflo-console/hooks/harness.ts)
- [plugins/ruflo-console/hooks/help-docs.ts](plugins/ruflo-console/hooks/help-docs.ts)
- [plugins/ruflo-console/hooks/host.ts](plugins/ruflo-console/hooks/host.ts)
- [plugins/ruflo-console/hooks/icon-layout.ts](plugins/ruflo-console/hooks/icon-layout.ts)
- [plugins/ruflo-console/hooks/menu-entry.ts](plugins/ruflo-console/hooks/menu-entry.ts)
- [plugins/ruflo-console/hooks/mission-control.ts](plugins/ruflo-console/hooks/mission-control.ts)
- [plugins/ruflo-console/hooks/mission-create.ts](plugins/ruflo-console/hooks/mission-create.ts)
- [plugins/ruflo-console/hooks/mission-ledger.ts](plugins/ruflo-console/hooks/mission-ledger.ts)
- [plugins/ruflo-console/hooks/mission-types.ts](plugins/ruflo-console/hooks/mission-types.ts)
- [plugins/ruflo-console/hooks/palette.ts](plugins/ruflo-console/hooks/palette.ts)
- [plugins/ruflo-console/hooks/register.ts](plugins/ruflo-console/hooks/register.ts)
- [plugins/ruflo-console/hooks/runner.ts](plugins/ruflo-console/hooks/runner.ts)
- [plugins/ruflo-console/hooks/self-check.ts](plugins/ruflo-console/hooks/self-check.ts)
- [plugins/ruflo-console/hooks/state.ts](plugins/ruflo-console/hooks/state.ts)
- [plugins/ruflo-console/hooks/themes.ts](plugins/ruflo-console/hooks/themes.ts)
- [plugins/ruflo-console/hooks/version.ts](plugins/ruflo-console/hooks/version.ts)
- [plugins/ruflo-console/hooks/views/card.ts](plugins/ruflo-console/hooks/views/card.ts)
- [plugins/ruflo-console/hooks/views/common.ts](plugins/ruflo-console/hooks/views/common.ts)
- [plugins/ruflo-console/hooks/views/frames.ts](plugins/ruflo-console/hooks/views/frames.ts)
- [plugins/ruflo-console/hooks/views/help.ts](plugins/ruflo-console/hooks/views/help.ts)
- [plugins/ruflo-console/hooks/views/menu.ts](plugins/ruflo-console/hooks/views/menu.ts)
- [plugins/ruflo-console/hooks/views/mission-control.ts](plugins/ruflo-console/hooks/views/mission-control.ts)
- [plugins/ruflo-console/hooks/views/nav.ts](plugins/ruflo-console/hooks/views/nav.ts)
- [plugins/ruflo-console/hooks/views/palette.ts](plugins/ruflo-console/hooks/views/palette.ts)
- [plugins/ruflo-console/hooks/views/pane.ts](plugins/ruflo-console/hooks/views/pane.ts)
- [plugins/ruflo-console/hooks/views/terminal.ts](plugins/ruflo-console/hooks/views/terminal.ts)
- [plugins/ruflo-console/hooks/views/themes.ts](plugins/ruflo-console/hooks/views/themes.ts)
- [plugins/ruflo-console/scripts/bench-theme.mjs](plugins/ruflo-console/scripts/bench-theme.mjs)
- [plugins/ruflo-console/scripts/smoke.sh](plugins/ruflo-console/scripts/smoke.sh)
- [plugins/ruflo-console/tests/actions.test.ts](plugins/ruflo-console/tests/actions.test.ts)
- [plugins/ruflo-console/tests/adr-integration.spec.ts](plugins/ruflo-console/tests/adr-integration.spec.ts)
- [plugins/ruflo-console/tests/behaviour.test.ts](plugins/ruflo-console/tests/behaviour.test.ts)
- [plugins/ruflo-console/tests/boot-cyber.spec.ts](plugins/ruflo-console/tests/boot-cyber.spec.ts)
- [plugins/ruflo-console/tests/card.spec.ts](plugins/ruflo-console/tests/card.spec.ts)
- [plugins/ruflo-console/tests/design.spec.ts](plugins/ruflo-console/tests/design.spec.ts)
- [plugins/ruflo-console/tests/diagrams.spec.ts](plugins/ruflo-console/tests/diagrams.spec.ts)
- [plugins/ruflo-console/tests/fixtures/mcp-exec/m-cancel-ok.code](plugins/ruflo-console/tests/fixtures/mcp-exec/m-cancel-ok.code)
- [plugins/ruflo-console/tests/fixtures/mcp-exec/m-cancel-ok.err](plugins/ruflo-console/tests/fixtures/mcp-exec/m-cancel-ok.err)
- [plugins/ruflo-console/tests/fixtures/world.ts](plugins/ruflo-console/tests/fixtures/world.ts)
- [plugins/ruflo-console/tests/learning.test.ts](plugins/ruflo-console/tests/learning.test.ts)
- [plugins/ruflo-console/tests/menu-entry.spec.ts](plugins/ruflo-console/tests/menu-entry.spec.ts)
- [plugins/ruflo-console/tests/mission-ledger-per-project.spec.ts](plugins/ruflo-console/tests/mission-ledger-per-project.spec.ts)
- [plugins/ruflo-console/tests/nav.spec.ts](plugins/ruflo-console/tests/nav.spec.ts)
- [plugins/ruflo-console/tests/nav.test.ts](plugins/ruflo-console/tests/nav.test.ts)
- [plugins/ruflo-console/tests/orbital.spec.ts](plugins/ruflo-console/tests/orbital.spec.ts)
- [plugins/ruflo-console/tests/palette-view.spec.ts](plugins/ruflo-console/tests/palette-view.spec.ts)
- [plugins/ruflo-console/tests/palette.test.ts](plugins/ruflo-console/tests/palette.test.ts)
- [plugins/ruflo-console/tests/pane-icons.spec.ts](plugins/ruflo-console/tests/pane-icons.spec.ts)
- [plugins/ruflo-console/tests/pane-order.spec.ts](plugins/ruflo-console/tests/pane-order.spec.ts)
- [plugins/ruflo-console/tests/render-smoke.spec.ts](plugins/ruflo-console/tests/render-smoke.spec.ts)
- [plugins/ruflo-console/tests/terminal.spec.ts](plugins/ruflo-console/tests/terminal.spec.ts)
- [plugins/ruflo-console/tests/themes-adversarial.spec.ts](plugins/ruflo-console/tests/themes-adversarial.spec.ts)
- [plugins/ruflo-console/tests/themes.spec.ts](plugins/ruflo-console/tests/themes.spec.ts)
- [plugins/ruflo-console/tests/views.test.ts](plugins/ruflo-console/tests/views.test.ts)
- [scripts/check-adr-links.mjs](scripts/check-adr-links.mjs)
- [scripts/check-adr-links.test.mjs](scripts/check-adr-links.test.mjs)
- [v3/docs/adr/ADR-422-console-cards-grouped-nav-and-page-scoped-asks.md](v3/docs/adr/ADR-422-console-cards-grouped-nav-and-page-scoped-asks.md)
- [v3/docs/adr/ADR-424-console-compact-nav-with-search.md](v3/docs/adr/ADR-424-console-compact-nav-with-search.md)
- [v3/docs/adr/ADR-430-console-menu-design.md](v3/docs/adr/ADR-430-console-menu-design.md)
- [v3/docs/adr/ADR-432-console-cyberpunk-boot-uplink-and-restart.md](v3/docs/adr/ADR-432-console-cyberpunk-boot-uplink-and-restart.md)
- [v3/docs/adr/ADR-433-console-menu-entry-and-page-title-strike-in.md](v3/docs/adr/ADR-433-console-menu-entry-and-page-title-strike-in.md)
- [v3/docs/adr/ADR-435-console-palette-page-design.md](v3/docs/adr/ADR-435-console-palette-page-design.md)
- [v3/docs/adr/ADR-446-plugins-as-mods.md](v3/docs/adr/ADR-446-plugins-as-mods.md)
- [v3/docs/adr/ADR-448-console-the-room-shared-activity-feed.md](v3/docs/adr/ADR-448-console-the-room-shared-activity-feed.md)

</details>



## Purpose and Scope

This page documents the internal architecture and rendering design of the Ruflo Console cockpit (`ruflo-console`). It covers the core `register`/`createController`/`paneView` execution model, immutable state management (`State`), asynchronous host filesystem and CLI probing, multi-look theme engines (`bbs`, `plain`, `orbital`), responsive navigation/menu/bar layouts, rasterized boot graphics, the color palette system, event dispatch, and the confirm-gated command runner.

---

## 1. Register, CreateController, and PaneView Architecture

The console plugin initializes through `plugins/ruflo-console/hooks/register.ts`, which wires the underlying Claude Code `EngineInterface` into a sanitized `Host` abstraction layer. This isolates all side-effects, process spawns, and filesystem reads [plugins/ruflo-console/hooks/register.ts:35-136]().

The central orchestrator is `createController`, defined in `plugins/ruflo-console/hooks/controller.ts`. It manages background disk synchronization (`readAll`), throttle-controlled CLI probes (`ALL_PROBES`), animation ticks, and the lifecycle of confirm-gated runner tasks [plugins/ruflo-console/hooks/controller.ts:72-171]().

The presentation layer is anchored by `paneView` in `plugins/ruflo-console/hooks/views/pane.ts`, which composes title strips, adaptive navigation tabs, the active view body, approval prompts, and an informative footer [plugins/ruflo-console/hooks/views/pane.ts:1-141]().

### Diagram: Console Component Architecture

```mermaid
graph TD
  Engine["EngineInterface ($)"] -->|"Wrapped by hostOf"| Host["Host (hooks/register.ts)"]
  Host -->|"Injected into"| Controller["Controller (createController, hooks/controller.ts)"]
  Controller -->|"Mutates via pure actions"| State["Immutable State (hooks/state.ts)"]
  Controller -->|"Executes via"| Runner["Runner & Dispatch (hooks/runner.ts, hooks/dispatch.ts)"]
  State -->|"Passed to"| PaneView["PaneView (hooks/views/pane.ts)"]
  PaneView -->|"Renders VIEWS"| ViewBodies["View Catalog (menu, swarm, memory, etc.)"]
```
Sources: `plugins/ruflo-console/hooks/register.ts:35-136`, `plugins/ruflo-console/hooks/controller.ts:72-171`, `plugins/ruflo-console/hooks/views/pane.ts:1-141`, `plugins/ruflo-console/hooks/state.ts:1-68`

---

## 2. Immutable State Management

All UI configuration, active views, navigation styles, cached snapshots, CLI probe outcomes, and user preferences reside in an immutable `State` object initialized via `state.ts`. 

- **Views & Navigation:** Tracks the active `ViewId`, drill-down selections (`state.select`), and navigation styles (`nav: 'auto' | 'icons' | 'brief' | 'full'`) [plugins/ruflo-console/hooks/state.ts:26-68]().
- **Caching & Persistence:** Maintains file read caches, background job statuses, mission control ledgers, and toast notification queues.
- **Pure Rendering:** Views take the immutable `State` as input and return a pure render tree (`RenderElement`), ensuring deterministic UI frames.

Sources: `plugins/ruflo-console/hooks/state.ts:1-68`

---

## 3. Host Filesystem and CLI Probes

Data collection is decoupled from UI rendering through asynchronous probes and Host wrappers:

- **Filesystem Access:** Controlled through `host.fs.read`, `host.fs.stat`, and `host.fs.list`, anchored securely within the project root directory (`rootedPath`) [plugins/ruflo-console/hooks/register.ts:65-66]().
- **CLI Probes:** Executed in parallel batches (up to `MAX_PARALLEL_PROBES = 2`) via `host.run()` or `host.toolCall()`, querying metrics across agents, swarm topologies, memory health, and federation status [plugins/ruflo-console/hooks/controller.ts:6-150]().
- **Snapshot Reading:** The function `readSnapshot` parses local `.claude-flow/` and state artifacts, generating diff events that feed the timeline and notification streams [plugins/ruflo-console/hooks/controller.ts:128-138]().

Sources: `plugins/ruflo-console/hooks/controller.ts:6-150`, `plugins/ruflo-console/hooks/register.ts:65-115`

---

## 4. Theme Support: bbs / plain / orbital

The console supports three distinct visual themes ("looks") configured via `plugin.json` and handled by the theme subsystem:

- **bbs (Classic BBS):** Neon ASCII-art banners, block-letter titles, cyberpunk palettes featuring `▓▒░` shading, and vibrant contrast.
- **plain:** Minimal styling adhering to default terminal colors, optimized for light terminal backgrounds.
- **orbital:** Telemetry-style dark black panels with square red borders, muted values, green health accents, and a rotating ASCII globe masthead (`orbitalGlobe`) [plugins/ruflo-console/hooks/gfx/orbital.ts:1-129]().

### Diagram: Theme and Graphics Rendering Pipeline

```mermaid
graph LR
  State["State (state.ts)"] -->|Provides theme & timeMs| Themes["Active Theme (themes.ts)"]
  Themes -->|Selects palette & motion| Gfx["Graphics Engine (gfx/orbital.ts, gfx/boot.ts)"]
  Gfx -->|Rasterizes Grid cells| Raster["Raster / SVG Output"]
  Raster -->|Blitted via host.blit| Terminal["Terminal Host"]
```
Sources: `plugins/ruflo-console/hooks/themes.ts`, `plugins/ruflo-console/hooks/gfx/orbital.ts:1-129`, `plugins/ruflo-console/hooks/views/common.ts:1-58`

Sources: `plugins/ruflo-console/hooks/gfx/orbital.ts:1-129`, `plugins/ruflo-console/hooks/views/common.ts:1-58`

---

## 5. Navigation, Menu, and Bar Layout

### Navigation Structure
- **Core Tabs & Views:** Defined in `VIEWS`, covering primary dashboards (`menu`, `overview`, `swarm`, `workflows`, `hive`, `claims`, `federation`, `plugins`, `learning`, `metaharness`, `memory`, `cost`, `timeline`, `approvals`, `events`, `room`, `xruv`, `terminal`, `skills`) [plugins/ruflo-console/hooks/state.ts:31-68]().
- **Responsive Adaptability:** Below `NARROW` (44 columns), tabs collapse into a single summary line. Above `WIDE_TABS` (140 columns), tabs expand from emoji icons to full labels [plugins/ruflo-console/hooks/views/pane.ts:62-140]().

### Bar and Menu
- **Bar:** A configurable band rendered above the prompt (`auto`, `on`, `off`), displaying workspace state and alerts.
- **Menu View:** Serves as the primary keyboard-driven dashboard index (`id: 'menu'`, hotkey `'0'`) [plugins/ruflo-console/hooks/state.ts:45]().

Sources: `plugins/ruflo-console/hooks/views/pane.ts:62-140`, `plugins/ruflo-console/hooks/state.ts:26-68`

---

## 6. Palette and Dispatcher

- **Color Palettes:** Defined in `palette.ts` and theme modules, supplying constants for `head`, `ok`, `info`, `background`, `bad`, and `dim` states to maintain high contrast.
- **Dispatch Engine:** Manages UI events, view routing, and action closures (`actionsOf` in `bindings.ts`), mapping user keypresses and button clicks to state modifications [plugins/ruflo-console/hooks/bindings.ts:63-122]().

Sources: `plugins/ruflo-console/hooks/bindings.ts:63-122`, `plugins/ruflo-console/hooks/dispatch.ts`

---

## 7. Confirm-Gated Runner

Critical write operations, claim handoffs, workflow triggers, and mod mutations require explicit human confirmation via the `runner` module:

- **Pending State:** Sensitive actions are held in `state.pending` with strict TTL expiry timers (`EXPIRY_TIMER`).
- **Confirmation Flow:** Pressing `y` or invoking `confirm()` validates the active card ID, executes the side effect through the `Host` interface, and records audit trails.
- **Safety Isolation:** Unconfirmed or expired actions are automatically rejected, preventing unattended agent mutations.

Sources: `plugins/ruflo-console/hooks/runner.ts`, `plugins/ruflo-console/hooks/bindings.ts:100-120`

---

