<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page TUI Components & Dialogs · fetched 2026-11-19 -->

# TUI Components & Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [packages/tui/src/attention.ts](packages/tui/src/attention.ts)
- [packages/tui/src/component/dialog-debug.tsx](packages/tui/src/component/dialog-debug.tsx)
- [packages/tui/src/component/dialog-error-details.tsx](packages/tui/src/component/dialog-error-details.tsx)
- [packages/tui/src/component/dialog-experiments.tsx](packages/tui/src/component/dialog-experiments.tsx)
- [packages/tui/src/component/dialog-highlights.tsx](packages/tui/src/component/dialog-highlights.tsx)
- [packages/tui/src/component/dialog-image-preview.tsx](packages/tui/src/component/dialog-image-preview.tsx)
- [packages/tui/src/component/dialog-mcp.tsx](packages/tui/src/component/dialog-mcp.tsx)
- [packages/tui/src/component/dialog-open.tsx](packages/tui/src/component/dialog-open.tsx)
- [packages/tui/src/component/dialog-pair.tsx](packages/tui/src/component/dialog-pair.tsx)
- [packages/tui/src/component/dialog-session-list.tsx](packages/tui/src/component/dialog-session-list.tsx)
- [packages/tui/src/component/dialog-shell-output.tsx](packages/tui/src/component/dialog-shell-output.tsx)
- [packages/tui/src/component/dialog-status.tsx](packages/tui/src/component/dialog-status.tsx)
- [packages/tui/src/component/dialog-update.tsx](packages/tui/src/component/dialog-update.tsx)
- [packages/tui/src/component/dialog-workspace-file-changes.tsx](packages/tui/src/component/dialog-workspace-file-changes.tsx)
- [packages/tui/src/component/error-component.tsx](packages/tui/src/component/error-component.tsx)
- [packages/tui/src/component/fade-in-text.tsx](packages/tui/src/component/fade-in-text.tsx)
- [packages/tui/src/component/masked-text.ts](packages/tui/src/component/masked-text.ts)
- [packages/tui/src/component/panel-host.tsx](packages/tui/src/component/panel-host.tsx)
- [packages/tui/src/component/patch-diff.tsx](packages/tui/src/component/patch-diff.tsx)
- [packages/tui/src/component/prompt/autocomplete.tsx](packages/tui/src/component/prompt/autocomplete.tsx)
- [packages/tui/src/component/reconnecting.tsx](packages/tui/src/component/reconnecting.tsx)
- [packages/tui/src/component/shimmer-text.tsx](packages/tui/src/component/shimmer-text.tsx)
- [packages/tui/src/component/spinner.tsx](packages/tui/src/component/spinner.tsx)
- [packages/tui/src/component/startup-loading.tsx](packages/tui/src/component/startup-loading.tsx)
- [packages/tui/src/context/interactivity.tsx](packages/tui/src/context/interactivity.tsx)
- [packages/tui/src/context/panel.tsx](packages/tui/src/context/panel.tsx)
- [packages/tui/src/context/update-notification.tsx](packages/tui/src/context/update-notification.tsx)
- [packages/tui/src/feature-plugins/system/diff-viewer-file-tree.tsx](packages/tui/src/feature-plugins/system/diff-viewer-file-tree.tsx)
- [packages/tui/src/feature-plugins/system/diff-viewer.tsx](packages/tui/src/feature-plugins/system/diff-viewer.tsx)
- [packages/tui/src/feature-plugins/system/notifications.ts](packages/tui/src/feature-plugins/system/notifications.ts)
- [packages/tui/src/feature-plugins/system/plugins.tsx](packages/tui/src/feature-plugins/system/plugins.tsx)
- [packages/tui/src/mini/footer.form.tsx](packages/tui/src/mini/footer.form.tsx)
- [packages/tui/src/mini/footer.permission.tsx](packages/tui/src/mini/footer.permission.tsx)
- [packages/tui/src/routes/session/dialog-fork.tsx](packages/tui/src/routes/session/dialog-fork.tsx)
- [packages/tui/src/routes/session/form.tsx](packages/tui/src/routes/session/form.tsx)
- [packages/tui/src/routes/session/permission.tsx](packages/tui/src/routes/session/permission.tsx)
- [packages/tui/src/ui/dialog-alert.tsx](packages/tui/src/ui/dialog-alert.tsx)
- [packages/tui/src/ui/dialog-confirm.tsx](packages/tui/src/ui/dialog-confirm.tsx)
- [packages/tui/src/ui/dialog-export-options.tsx](packages/tui/src/ui/dialog-export-options.tsx)
- [packages/tui/src/ui/dialog-export-result.tsx](packages/tui/src/ui/dialog-export-result.tsx)
- [packages/tui/src/ui/dialog-help.tsx](packages/tui/src/ui/dialog-help.tsx)
- [packages/tui/src/ui/dialog-prompt.tsx](packages/tui/src/ui/dialog-prompt.tsx)
- [packages/tui/src/ui/dialog-select.tsx](packages/tui/src/ui/dialog-select.tsx)
- [packages/tui/src/ui/dialog.tsx](packages/tui/src/ui/dialog.tsx)
- [packages/tui/src/util/diff.ts](packages/tui/src/util/diff.ts)
- [packages/tui/test/cli/cmd/tui/notifications.test.ts](packages/tui/test/cli/cmd/tui/notifications.test.ts)
- [packages/tui/test/cli/tui/__snapshots__/inline-tool-wrap-snapshot.test.tsx.snap](packages/tui/test/cli/tui/__snapshots__/inline-tool-wrap-snapshot.test.tsx.snap)
- [packages/tui/test/cli/tui/dialog-mcp.test.tsx](packages/tui/test/cli/tui/dialog-mcp.test.tsx)
- [packages/tui/test/cli/tui/dialog-open.test.tsx](packages/tui/test/cli/tui/dialog-open.test.tsx)
- [packages/tui/test/cli/tui/dialog-select.test.tsx](packages/tui/test/cli/tui/dialog-select.test.tsx)
- [packages/tui/test/cli/tui/diff-viewer-file-tree.test.tsx](packages/tui/test/cli/tui/diff-viewer-file-tree.test.tsx)
- [packages/tui/test/cli/tui/diff-viewer.test.tsx](packages/tui/test/cli/tui/diff-viewer.test.tsx)
- [packages/tui/test/cli/tui/form.test.tsx](packages/tui/test/cli/tui/form.test.tsx)
- [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx](packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx)
- [packages/tui/test/cli/tui/input-scope.test.tsx](packages/tui/test/cli/tui/input-scope.test.tsx)
- [packages/tui/test/cli/tui/plugins-dialog.test.tsx](packages/tui/test/cli/tui/plugins-dialog.test.tsx)
- [packages/tui/test/component/dialog-highlights.test.tsx](packages/tui/test/component/dialog-highlights.test.tsx)
- [packages/tui/test/component/dialog-shell-output.test.tsx](packages/tui/test/component/dialog-shell-output.test.tsx)
- [packages/tui/test/component/dialog-update.test.tsx](packages/tui/test/component/dialog-update.test.tsx)
- [packages/tui/test/fixture/app.ts](packages/tui/test/fixture/app.ts)
- [packages/tui/test/interactivity.test.tsx](packages/tui/test/interactivity.test.tsx)
- [packages/tui/test/keymap-scope.test.tsx](packages/tui/test/keymap-scope.test.tsx)
- [packages/tui/test/panel.test.ts](packages/tui/test/panel.test.ts)
- [packages/tui/test/session-panel.test.tsx](packages/tui/test/session-panel.test.tsx)
- [packages/tui/test/util/added-patch.test.ts](packages/tui/test/util/added-patch.test.ts)
- [specs/v2/session.md](specs/v2/session.md)

</details>



This page documents the architecture and implementation of the Terminal User Interface (TUI) components and dialog subsystems within `packages/tui`. It covers the core generic dialog controller, specialized application dialogs (`DialogSelect`, `DialogSessionList`, `DialogOpen`, `DialogMcp`, `PluginsDialog`), the prompt autocomplete engine (`Autocomplete`), session management, notification mechanisms, the diff viewer feature plugin (`DiffViewer`), and snapshot test suites.

---

## 1. Dialog System & Concrete Dialogs

The OpenCode TUI dialog system is centered on a generic modal dialog stack controlled via the `useDialog()` hook and the `DialogSelect<T>` reusable component [packages/tui/src/ui/dialog-select.tsx:138-144] [packages/tui/src/ui/dialog-select.tsx:26-123]. This system supports fuzzy search filtering, keyboard navigation, categorized sections, and user actions. It acts as the container base for multiple domain-specific dialogs that integrate closely with the client API and session state.

### Key Dialog Components and Flows

- **`DialogSelect<T>`**: A parametrized component rendering a modal selection list with optional filtering, action bindings, and category grouping [packages/tui/src/ui/dialog-select.tsx:26-123]. It uses `fuzzysort` for fuzzy matching [packages/tui/src/ui/dialog-select.tsx:8] and manages focus reconciliation and scroll positioning.

- **`DialogSessionList`**: Displays a filterable session list optionally scoped to all projects or the current working directory [packages/tui/src/component/dialog-session-list.tsx:43-112]. It supports quick switch slots, pinned sessions, deletion confirmation, and client-side session querying with debounced search [packages/tui/src/component/dialog-session-list.tsx:41].

- **`DialogOpen`**: Provides a multi-view modal interface for opening recent sessions, browsing projects, and switching git worktrees [packages/tui/src/component/dialog-open.tsx:38-120].

- **`DialogMcp`**: Manages Model Context Protocol (MCP) integrations, allowing users to inspect connection statuses, view errors via `DialogErrorDetails`, and manage authentication states [packages/tui/src/component/dialog-mcp.tsx:36-116].

- **`PluginsDialog`**: Lists TUI and server-side plugins, showing activation state, update availability, and error diagnostics [packages/tui/src/feature-plugins/system/plugins.tsx:26-81].

- **`DialogLayout` & `DialogHeader`**: Provide consistent structure, insets, and action hints across modal dialogs [packages/tui/src/ui/dialog.tsx:92-177].

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UD["DialogSystemController"] --> DS["SelectableDialogList"]
    UD --> DP["PromptInputDialog"]
  end

  subgraph "CodeEntitySpace"
    U["useDialog()"] --> DSComp["DialogSelect<T> [packages/tui/src/ui/dialog-select.tsx:138-144]"]
    DSComp --> DSL["DialogSessionList [packages/tui/src/component/dialog-session-list.tsx:27-159]"]
    DSComp --> DO["DialogOpen [packages/tui/src/component/dialog-open.tsx:38-120]"]
    DSComp --> DMCP["DialogMcp [packages/tui/src/component/dialog-mcp.tsx:36-116]"]
    DSComp --> DPlu["PluginsDialog [packages/tui/src/feature-plugins/system/plugins.tsx:26-81]"]
  end

  DSL --> API1["client.api.session.list"]
  DO --> API2["client.api.worktree.list"]
  DMCP --> API3["client.api.experimental.mcp"]
  DPlu --> API4["client.plugin.list"]
```
Sources: `packages/tui/src/ui/dialog-select.tsx:8`, `packages/tui/src/ui/dialog-select.tsx:26-123`, `packages/tui/src/ui/dialog-select.tsx:138-144`, `packages/tui/src/component/dialog-session-list.tsx:27-159`, `packages/tui/src/component/dialog-session-list.tsx:41-112`, `packages/tui/src/component/dialog-open.tsx:38-120`, `packages/tui/src/component/dialog-mcp.tsx:36-116`, `packages/tui/src/feature-plugins/system/plugins.tsx:26-81`, `packages/tui/src/ui/dialog.tsx:92-177`

---

## 2. Autocomplete Engine

The autocomplete subsystem powers inline command and reference suggestions within prompt inputs. The central component is `Autocomplete` [packages/tui/src/component/prompt/autocomplete.tsx:75-108].

### Core Mechanisms and Data Flow

- **Trigger Detection:** Uses utility indices like `mentionTriggerIndex` and `slashTriggerIndex` to detect when to activate specific autocomplete modes (references, commands, directories) [packages/tui/src/component/prompt/autocomplete.tsx:38].

- **Search & Filtering:** Combines fuzzy text matching via `fuzzysort` [packages/tui/src/component/prompt/autocomplete.tsx:9] and adaptive frecency scores from usage statistics (`useFrecency`) [packages/tui/src/component/prompt/autocomplete.tsx:99] to rank options such as file references, skills, and agents.

- **Insertion:** Inserts selected completion text into the editable prompt, tracking bounds for decorations and updates using `input.insertText()` and extmarks [packages/tui/src/component/prompt/autocomplete.tsx:171-195].

- **Reactive Positioning:** Tracks anchor renderable positions and updates the autocomplete popup as the prompt scrolls or resizes [packages/tui/src/component/prompt/autocomplete.tsx:114-133].

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NLTrigger["PromptMentionOrSlashTrigger"] --> NLSearch["AsyncFuzzySearchAndFrecencyRanking"]
  end

  subgraph "CodeEntitySpace"
    B["mentionTriggerIndex & slashTriggerIndex [packages/tui/src/component/prompt/autocomplete.tsx:38]"] --> C["Autocomplete [packages/tui/src/component/prompt/autocomplete.tsx:75-108]"]
    C --> D["fuzzysort [packages/tui/src/component/prompt/autocomplete.tsx:9]"]
    C --> E["useFrecency [packages/tui/src/component/prompt/autocomplete.tsx:99]"]
    D & E --> F["FilteredAutocompleteOptions"]
    F --> G["TextInsertionExtmarks [packages/tui/src/component/prompt/autocomplete.tsx:171-195]"]
  end
```
Sources: `packages/tui/src/component/prompt/autocomplete.tsx:9`, `packages/tui/src/component/prompt/autocomplete.tsx:38`, `packages/tui/src/component/prompt/autocomplete.tsx:75-108`, `packages/tui/src/component/prompt/autocomplete.tsx:99`, `packages/tui/src/component/prompt/autocomplete.tsx:114-133`, `packages/tui/src/component/prompt/autocomplete.tsx:171-195`

---

## 3. Diff Viewer Feature Plugin

OpenCode provides a diff viewer plugin for reviewing session or version control code differences, accessible via the TUI [packages/tui/src/feature-plugins/system/diff-viewer.tsx:91-171].

### Design Highlights

- **Modes & Sources:** Supports diff modes including branch, committed, working changes, and last session turn with base commit selection derived lazily [packages/tui/src/feature-plugins/system/diff-viewer.tsx:80-145].

- **Resource Loading:** Uses `createResource` to fetch diffs and base commit info asynchronously, caching base lookups and reacting to mode or location changes [packages/tui/src/feature-plugins/system/diff-viewer.tsx:146-171].

- **File Tree & UI:** Implements a collapsible file tree (`DiffViewerFileTree`) with selection capabilities (`DiffFileMenu`), plus patch rendering (`PatchDiff`) and image diff support (`DiffViewerImage`) [packages/tui/src/feature-plugins/system/diff-viewer.tsx:17-30].

Sources: `packages/tui/src/feature-plugins/system/diff-viewer.tsx:17-30`, `packages/tui/src/feature-plugins/system/diff-viewer.tsx:80-145`, `packages/tui/src/feature-plugins/system/diff-viewer.tsx:146-171`

---

## 4. Testing Infrastructure & Snapshot Suites

TUI components and dialog flows are tested extensively using Bun's test framework alongside SolidJS and OpenTUI test render utilities:

- **Snapshot Testing:** Tests capture terminal render output frames to verify visual consistency for prompts, dialogs, and tool wraps [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx:111-123].

- **Component Integration Tests:** Suites such as `dialog-select.test.tsx` mount full harnesses with theme, keymap, and dialog providers to verify option filtering, ref exposure, and keyboard interaction [packages/tui/test/cli/tui/dialog-select.test.tsx:22-90].

Sources: `packages/tui/test/cli/tui/dialog-select.test.tsx:22-90`, `packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx:111-123`

---

