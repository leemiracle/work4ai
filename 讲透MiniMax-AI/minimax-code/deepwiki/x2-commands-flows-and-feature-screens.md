<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · extra page Commands, Flows and Feature Screens · fetched 2026-12-14 -->

# Commands, Flows and Feature Screens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-core/src/pi-turn-runner/defaults.ts](packages/agent-core/src/pi-turn-runner/defaults.ts)
- [packages/agent-core/src/pi-turn-runner/index.ts](packages/agent-core/src/pi-turn-runner/index.ts)
- [packages/agent-core/src/pi-turn-runner/llm-stream-timeout.ts](packages/agent-core/src/pi-turn-runner/llm-stream-timeout.ts)
- [packages/agent-core/src/pi-turn-runner/types.ts](packages/agent-core/src/pi-turn-runner/types.ts)
- [packages/agent-core/test/unit/pi-turn-runner/llm-stream-timeout.test.ts](packages/agent-core/test/unit/pi-turn-runner/llm-stream-timeout.test.ts)
- [packages/tui/docs/status-line-config.md](packages/tui/docs/status-line-config.md)
- [packages/tui/docs/theme-config.md](packages/tui/docs/theme-config.md)
- [packages/tui/src/application/run-coordinator.ts](packages/tui/src/application/run-coordinator.ts)
- [packages/tui/src/host/tui-settings.ts](packages/tui/src/host/tui-settings.ts)
- [packages/tui/src/tui/automation/status-store.ts](packages/tui/src/tui/automation/status-store.ts)
- [packages/tui/src/tui/commands/catalog.ts](packages/tui/src/tui/commands/catalog.ts)
- [packages/tui/src/tui/controller/interaction/interaction-flow.ts](packages/tui/src/tui/controller/interaction/interaction-flow.ts)
- [packages/tui/src/tui/controller/product/chrome-flow.ts](packages/tui/src/tui/controller/product/chrome-flow.ts)
- [packages/tui/src/tui/controller/product/command-flow.ts](packages/tui/src/tui/controller/product/command-flow.ts)
- [packages/tui/src/tui/controller/product/goal-flow.ts](packages/tui/src/tui/controller/product/goal-flow.ts)
- [packages/tui/src/tui/controller/product/session-mutation-flow.ts](packages/tui/src/tui/controller/product/session-mutation-flow.ts)
- [packages/tui/src/tui/controller/product/theme-setup.ts](packages/tui/src/tui/controller/product/theme-setup.ts)
- [packages/tui/src/tui/engine/components/editor.ts](packages/tui/src/tui/engine/components/editor.ts)
- [packages/tui/src/tui/features/composer/draft-recovery.ts](packages/tui/src/tui/features/composer/draft-recovery.ts)
- [packages/tui/src/tui/features/model/picker.ts](packages/tui/src/tui/features/model/picker.ts)
- [packages/tui/src/tui/features/session-mutation/copy.en.ts](packages/tui/src/tui/features/session-mutation/copy.en.ts)
- [packages/tui/src/tui/features/session-mutation/copy.zh-Hans.ts](packages/tui/src/tui/features/session-mutation/copy.zh-Hans.ts)
- [packages/tui/src/tui/features/settings/status-line-copy.ts](packages/tui/src/tui/features/settings/status-line-copy.ts)
- [packages/tui/src/tui/features/settings/theme-picker.ts](packages/tui/src/tui/features/settings/theme-picker.ts)
- [packages/tui/src/tui/goal-composition.ts](packages/tui/src/tui/goal-composition.ts)
- [packages/tui/src/tui/platform/terminal-program-status.ts](packages/tui/src/tui/platform/terminal-program-status.ts)
- [packages/tui/src/tui/shell/chrome.ts](packages/tui/src/tui/shell/chrome.ts)
- [packages/tui/src/tui/shell/contracts.ts](packages/tui/src/tui/shell/contracts.ts)
- [packages/tui/src/tui/shell/regular-feature-presenter.ts](packages/tui/src/tui/shell/regular-feature-presenter.ts)
- [packages/tui/src/tui/shell/status-line-items.ts](packages/tui/src/tui/shell/status-line-items.ts)
- [packages/tui/src/tui/theme/contracts.ts](packages/tui/src/tui/theme/contracts.ts)
- [packages/tui/src/tui/theme/controller.ts](packages/tui/src/tui/theme/controller.ts)
- [packages/tui/src/tui/transcript/presentation/visibility.ts](packages/tui/src/tui/transcript/presentation/visibility.ts)
- [packages/tui/src/tui/widgets/editor/editor.ts](packages/tui/src/tui/widgets/editor/editor.ts)
- [packages/tui/src/types/runtime-models.ts](packages/tui/src/types/runtime-models.ts)
- [packages/tui/test/unit/headless-invocation.test.ts](packages/tui/test/unit/headless-invocation.test.ts)
- [packages/tui/test/unit/run-coordinator.test.ts](packages/tui/test/unit/run-coordinator.test.ts)
- [packages/tui/test/unit/tui-model-picker.test.ts](packages/tui/test/unit/tui-model-picker.test.ts)
- [packages/tui/test/unit/tui-runtime-adapter.test.ts](packages/tui/test/unit/tui-runtime-adapter.test.ts)
- [packages/tui/test/unit/tui-status-line-items.test.ts](packages/tui/test/unit/tui-status-line-items.test.ts)
- [packages/tui/test/unit/tui-workspace-status-line.test.ts](packages/tui/test/unit/tui-workspace-status-line.test.ts)
- [packages/tui/test/unit/tui/controller/product/chrome-flow.test.ts](packages/tui/test/unit/tui/controller/product/chrome-flow.test.ts)
- [packages/tui/test/unit/tui/controller/product/command-flow.test.ts](packages/tui/test/unit/tui/controller/product/command-flow.test.ts)
- [packages/tui/test/unit/tui/features/settings/status-line-picker.test.ts](packages/tui/test/unit/tui/features/settings/status-line-picker.test.ts)
- [packages/tui/test/unit/tui/features/settings/theme-picker.test.ts](packages/tui/test/unit/tui/features/settings/theme-picker.test.ts)

</details>



This page documents the user-facing command infrastructure, UI chrome state management, feature screen coordinators, session mutation flows (fork, rewind, edit), interactive pickers (model and theme), plugin mentions, and status line projection systems found in `packages/tui`.

---

## 1. Slash Command Catalog and Input Routing

The interactive TUI command system centers on `TuiCommand` definitions declared in the command catalog (`[packages/tui/src/tui/commands/catalog.ts:65-100]()`). Commands are grouped by category (`Session`, `Runtime`, `Capability`, `Input`, `Transcript`, `Decision`, `Application`) and filtered by discovery levels (`primary`, `contextual`, `search-only`) (`[packages/tui/src/tui/commands/catalog.ts:7-17]`).

When a user interacts with side sessions or temporary "by-the-way" (BTW) projections, the command surface restricts mutations using `SIDE_MODE_COMMANDS`, permitting read-only diagnosis, help, export, and navigation commands while blocking structural mutations (`[packages/tui/src/tui/commands/catalog.ts:50-63]()`).

### Diagram: Natural Language Space to Code Entity Space (Command Execution Flow)

```mermaid
graph TD
  UserCommand["User Slash Token / Input"] --> TuiInputIntent["resolveTuiComposerInputIntent()\npackages/tui/src/tui/commands/input-intent.ts"]
  TuiInputIntent --> CatalogLookup["TuiCommandCatalog\npackages/tui/src/tui/commands/catalog.ts"]
  CatalogLookup --> CheckSideMode{"Side Mode Active?"}
  CheckSideMode -- Yes --> ValidateSide["SIDE_MODE_COMMANDS Check\npackages/tui/src/tui/commands/catalog.ts"]
  CheckSideMode -- No --> ExecuteHandler["TuiCommandHandler\npackages/tui/src/tui/commands/catalog.ts"]
  ValidateSide --> ExecuteHandler
  ExecuteHandler --> FeatureFlow["TuiFeatureFlow\npackages/tui/src/tui/controller/product/feature-flow.ts"]
  ExecuteHandler --> SessionMutation["TuiSessionMutationFlow\npackages/tui/src/tui/controller/product/session-mutation-flow.ts"]
```
Sources: `packages/tui/src/tui/commands/catalog.ts:1-63`, `packages/tui/src/tui/controller/product/feature-flow.ts:1-165`, `packages/tui/src/tui/controller/product/session-mutation-flow.ts:1-172`

---

## 2. Chrome, Feature, and Session Mutation Flows

The application shell coordinates user intent across several persistent controllers:
- **`TuiChromeFlow`**: Synchronizes transient hints, server startup states, connection phases, LLM retries, and active prompt/skill draft intents (`[packages/tui/src/tui/controller/product/chrome-flow.ts:38-96]()`).
- **`TuiFeatureFlow`**: Manages modal feature screens including the model picker, provider manager, changelogs, inspection panels for MCP tools and runtime diagnostics, and plugin configuration (`[packages/tui/src/tui/controller/product/feature-flow.ts:1-165]()`).
- **`TuiSessionMutationFlow`**: Orchestrates state-mutating actions on history such as `/fork`, `/rewind`, and `/edit` with confirmation panels and safety checks (`[packages/tui/src/tui/controller/product/session-mutation-flow.ts:1-172]()`).

### Diagram: Natural Language Space to Code Entity Space (Mutation & Feature Architecture)

```mermaid
graph TD
  FeatureInvocation["User Screen Request (/model, /fork, /changelog)"] --> FeatureFlow["TuiFeatureFlow Dispatch\npackages/tui/src/tui/controller/product/feature-flow.ts"]
  FeatureFlow --> ModelPickerComp["TuiModelPicker\npackages/tui/src/tui/features/model/picker.ts"]
  FeatureFlow --> PluginManagerComp["TuiPluginManager\npackages/tui/src/tui/features/plugin/manager.ts"]
  FeatureFlow --> ChangelogComp["TuiChangelogPanel\npackages/tui/src/tui/features/changelog/panel.ts"]
  
  MutationInvocation["User Mutation Request (/fork, /rewind)"] --> MutationFlow["TuiSessionMutationFlow\npackages/tui/src/tui/controller/product/session-mutation-flow.ts"]
  MutationFlow --> HistoryPicker["TuiSessionMutationHistoryPicker\npackages/tui/src/tui/features/session-mutation/history-picker.ts"]
  MutationFlow --> RewindPreview["TuiSessionMutationRewindPreviewPanel\npackages/tui/src/tui/features/session-mutation/rewind-preview-panel.ts"]
  MutationFlow --> ScopePicker["TuiSessionMutationScopePicker\npackages/tui/src/tui/features/session-mutation/scope-picker.ts"]
```
Sources: `packages/tui/src/tui/controller/product/feature-flow.ts:1-165`, `packages/tui/src/tui/controller/product/session-mutation-flow.ts:1-172`, `packages/tui/src/tui/features/model/picker.ts:48-116`, `packages/tui/src/tui/features/plugin/manager.ts:1-50`

---

## 3. Model Picker, Theme Picker, and Plugin Mentions

Interactive features provide UI pickers and autocomplete extensions:
- **Model Picker**: Implemented in `TuiModelPicker`, allowing users to select official models, configure thinking/reasoning parameters (`[packages/tui/src/tui/features/model/picker.ts:15-25]()`), context window limits (`[packages/tui/src/tui/features/model/picker.ts:26-27]()`), and handle BYOK credentials (`[packages/tui/src/tui/features/model/picker.ts:48-116]()`).
- **Theme Picker**: Managed via `theme-picker.ts`, supporting visual theme customization and rendering state adjustments (`[packages/tui/src/tui/features/settings/theme-picker.ts:1-50]()`).
- **Plugin Mentions**: Plugin autocomplete helpers (`[packages/tui/src/tui/commands/plugin-autocomplete.ts:1-30]()`) and editor bindings (`[packages/tui/src/tui/widgets/editor/editor.ts:1-120]()`) parse installed plugins and expose them as contextual tokens in the composer.

Sources: `packages/tui/src/tui/features/model/picker.ts:1-116`, `packages/tui/src/tui/features/settings/theme-picker.ts:1-50`, `packages/tui/src/tui/widgets/editor/editor.ts:1-120`

---

## 4. Status Line Configuration and Machine Program Status

The bottom status line supports customized item orders, conditional widget rendering, and a dedicated machine-readable automation protocol (`[packages/tui/docs/status-line-config.md:1-31]()`).

- **`TuiAutomationStatusStore`**: Projects canonical runtime/controller facts into stable status snapshots for the `[V]` machine-readable protocol (`[packages/tui/src/tui/automation/status-store.ts:1-60]()`).
- **`TuiTerminalProgramStatus`**: Transmits OSC 7501 control sequences to update terminal titles and application state flags (`[packages/tui/src/tui/platform/terminal-program-status.ts:1-40]()`).

Sources: `packages/tui/docs/status-line-config.md:1-50`, `packages/tui/src/tui/automation/status-store.ts:1-60`, `packages/tui/src/tui/platform/terminal-program-status.ts:1-40`

---

