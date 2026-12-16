<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-code · extra page Diff Pane Rendering & Layout · fetched 2026-11-13 -->

# Diff Pane Rendering & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/diff/hooks/ask/ask-cut-note/ask-cut-note.ts](mods/diff/hooks/ask/ask-cut-note/ask-cut-note.ts)
- [mods/diff/hooks/ask/ask-cut-note/index.ts](mods/diff/hooks/ask/ask-cut-note/index.ts)
- [mods/diff/hooks/ask/fitted-ask-text-of.ts](mods/diff/hooks/ask/fitted-ask-text-of.ts)
- [mods/diff/hooks/ask/index.ts](mods/diff/hooks/ask/index.ts)
- [mods/diff/hooks/git/fetch-diff/index.ts](mods/diff/hooks/git/fetch-diff/index.ts)
- [mods/diff/hooks/git/parse/parse-numstat.ts](mods/diff/hooks/git/parse/parse-numstat.ts)
- [mods/diff/hooks/git/probes/kind-walk-of/kind-walk-of.ts](mods/diff/hooks/git/probes/kind-walk-of/kind-walk-of.ts)
- [mods/diff/hooks/limits/columns/dialog-path-reserve.ts](mods/diff/hooks/limits/columns/dialog-path-reserve.ts)
- [mods/diff/hooks/limits/columns/index.ts](mods/diff/hooks/limits/columns/index.ts)
- [mods/diff/hooks/limits/columns/pane-right-pad-columns.ts](mods/diff/hooks/limits/columns/pane-right-pad-columns.ts)
- [mods/diff/hooks/limits/columns/path-floor.ts](mods/diff/hooks/limits/columns/path-floor.ts)
- [mods/diff/hooks/limits/columns/stat-cells.ts](mods/diff/hooks/limits/columns/stat-cells.ts)
- [mods/diff/hooks/limits/dialog-path-floor.ts](mods/diff/hooks/limits/dialog-path-floor.ts)
- [mods/diff/hooks/limits/index.ts](mods/diff/hooks/limits/index.ts)
- [mods/diff/hooks/limits/sizes/index.ts](mods/diff/hooks/limits/sizes/index.ts)
- [mods/diff/hooks/limits/sizes/pane/index.ts](mods/diff/hooks/limits/sizes/pane/index.ts)
- [mods/diff/hooks/limits/sizes/prompt-context-max-chars.ts](mods/diff/hooks/limits/sizes/prompt-context-max-chars.ts)
- [mods/diff/hooks/limits/todo-bar-cells.ts](mods/diff/hooks/limits/todo-bar-cells.ts)
- [mods/diff/hooks/limits/todo-bar-reserve.ts](mods/diff/hooks/limits/todo-bar-reserve.ts)
- [mods/diff/hooks/pane-state/dialog-focus/dialog-focus.ts](mods/diff/hooks/pane-state/dialog-focus/dialog-focus.ts)
- [mods/diff/hooks/pane-state/dialog-focus/index.ts](mods/diff/hooks/pane-state/dialog-focus/index.ts)
- [mods/diff/hooks/pane-state/index.ts](mods/diff/hooks/pane-state/index.ts)
- [mods/diff/hooks/views/body/body-scrolled-by.ts](mods/diff/hooks/views/body/body-scrolled-by.ts)
- [mods/diff/hooks/views/body/index.ts](mods/diff/hooks/views/body/index.ts)
- [mods/diff/hooks/views/body/is-wheel-over-list.ts](mods/diff/hooks/views/body/is-wheel-over-list.ts)
- [mods/diff/hooks/views/body/list-scrolled-by.ts](mods/diff/hooks/views/body/list-scrolled-by.ts)
- [mods/diff/hooks/views/body/plan/body-layout-of.ts](mods/diff/hooks/views/body/plan/body-layout-of.ts)
- [mods/diff/hooks/views/body/types/body-layout.ts](mods/diff/hooks/views/body/types/body-layout.ts)
- [mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts](mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts)
- [mods/diff/hooks/views/detail/detail-view.tsx](mods/diff/hooks/views/detail/detail-view.tsx)
- [mods/diff/hooks/views/detail/leading-hunk-of/leading-hunk-of.ts](mods/diff/hooks/views/detail/leading-hunk-of/leading-hunk-of.ts)
- [mods/diff/hooks/views/detail/sub-hunks-of/first-line-cut/first-line-cut.ts](mods/diff/hooks/views/detail/sub-hunks-of/first-line-cut/first-line-cut.ts)
- [mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts](mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts)
- [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts](mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts)
- [mods/diff/hooks/views/dialog-pane/dialog-pane.tsx](mods/diff/hooks/views/dialog-pane/dialog-pane.tsx)
- [mods/diff/hooks/views/dialog-pane/dialog-rows-of.ts](mods/diff/hooks/views/dialog-pane/dialog-rows-of.ts)
- [mods/diff/hooks/views/dialog-pane/dialog-window-of/dialog-window-of.ts](mods/diff/hooks/views/dialog-pane/dialog-window-of/dialog-window-of.ts)
- [mods/diff/hooks/views/dialog-pane/index.ts](mods/diff/hooks/views/dialog-pane/index.ts)
- [mods/diff/hooks/views/inset-of/inset-of.ts](mods/diff/hooks/views/inset-of/inset-of.ts)
- [mods/diff/hooks/views/kit/kit.ts](mods/diff/hooks/views/kit/kit.ts)
- [mods/diff/hooks/views/layout/index.ts](mods/diff/hooks/views/layout/index.ts)
- [mods/diff/hooks/views/layout/truncate-start/truncate-start.ts](mods/diff/hooks/views/layout/truncate-start/truncate-start.ts)
- [mods/diff/hooks/views/layout/wrapped-lines/index.ts](mods/diff/hooks/views/layout/wrapped-lines/index.ts)
- [mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts](mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts)
- [mods/diff/hooks/views/pane-view.tsx](mods/diff/hooks/views/pane-view.tsx)
- [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx](mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx)
- [mods/diff/hooks/views/sections/divider.tsx](mods/diff/hooks/views/sections/divider.tsx)
- [mods/diff/hooks/views/sections/file-row/file-row.ts](mods/diff/hooks/views/sections/file-row/file-row.ts)
- [mods/diff/hooks/views/sections/header-view.tsx](mods/diff/hooks/views/sections/header-view.tsx)
- [mods/diff/tests/fixtures/pane-view/body-rows.ts](mods/diff/tests/fixtures/pane-view/body-rows.ts)
- [mods/diff/tests/fixtures/pane-view/engine-head-rows.ts](mods/diff/tests/fixtures/pane-view/engine-head-rows.ts)
- [mods/diff/tests/fixtures/pane-view/index.ts](mods/diff/tests/fixtures/pane-view/index.ts)
- [mods/diff/tests/fixtures/wheel-over-list-margin.ts](mods/diff/tests/fixtures/wheel-over-list-margin.ts)
- [mods/diff/tests/fixtures/wheel-over-list-top.ts](mods/diff/tests/fixtures/wheel-over-list-top.ts)

</details>



This page details the rendering and layout mechanisms for the `/diff` pane within Claude Code. It covers how the diff pane adapts its display based on whether it's docked or inline, the structure of its various views (pane, header, detail), how content is windowed and scrolled, the rendering of individual file rows, the todo bar, and the legend. It also explains utility functions for text manipulation like `wrappedLines` and `truncateStart`, and the constants defining column limits.

The diff pane is a core component of the `diff` mod, providing a visual representation of uncommitted changes in the user's workspace. Its rendering logic is crucial for presenting complex git diff information in an understandable and navigable terminal UI.

## Pane Views: Docked vs. Inline

The diff pane can be displayed in two primary modes: docked or inline. The choice between these modes, and further refinements within them, depends on the terminal's width and the session's fullscreen status.

*   **Docked Pane (`sidebarPane`)**: When the pane is docked (`seat.placement === 'dock'`), it renders as a sidebar. This view is typically used when there's sufficient terminal width. The content is padded at the top and right [mods/diff/hooks/views/pane-view.tsx:43-45]().
*   **Inline Dialog Pane (`dialogPane`)**: When not docked, the pane can appear as an inline dialog. This is the default for narrower terminals or when the session is not fullscreen.
*   **Narrow Terminal Line**: If the session is fullscreen (`model.isFullscreen !== false`) and the terminal is very narrow (`seat.terminalColumns < Limits.OPEN_MIN_COLUMNS`), the pane displays a simple message indicating that the terminal needs to be resized [mods/diff/hooks/views/pane-view.tsx:37-41](). This prevents a poorly formatted or unreadable diff view.

The `paneView` function [mods/diff/hooks/views/pane-view.tsx:29-51]() is the entry point for determining which rendering strategy to use based on the `PaneSeat` and `PaneState.PaneModel`.

### Pane View Decision Flow

```mermaid
graph TD
    A["paneView(kit, model, seat)"] --> B{"isDocked?"};
    B -- Yes --> C["sidebarPane(insetOf(kit), model)"];
    B -- No --> D{"isNarrow?"};
    D -- Yes --> E["dimNote(kit, RESIZE_TERMINAL_TEXT)"];
    D -- No --> F["dialogPane(kit, model)"];

    style A fill:none,stroke:#333,stroke-width:2px;
    style C fill:none,stroke:#333,stroke-width:2px;
    style E fill:none,stroke:#333,stroke-width:2px;
    style F fill:none,stroke:#333,stroke-width:2px;
```
Sources:
* [mods/diff/hooks/views/pane-view.tsx:29-51]()
* [mods/diff/hooks/limits/columns/index.ts]()

## Header View

The header view [mods/diff/hooks/views/sections/header-view.tsx:24-44]() is the first line of the diff pane. It displays a summary of changes, such as "N files changed +A -R", where N is the number of files, A is lines added, and R is lines removed.

*   **File Count and Diff Stat**: If there are changes (`totals` is not null), it shows the number of files changed and a `diffStat` [mods/diff/hooks/views/sections/diff-stat.tsx]() indicating lines added and removed. The `Layout.plural` helper is used for correct pluralization of "file".
*   **Controls**: Optional controls (e.g., source pickers) can be displayed on the right edge of the header.
*   **Empty State**: If there are no changes, the header remains empty.

The `headerView` function [mods/diff/hooks/views/sections/header-view.tsx:24-44]() uses `kit.ui.Box` and `kit.ui.Text` for layout and text rendering.

Sources:
* [mods/diff/hooks/views/sections/header-view.tsx:24-44]()
* [mods/diff/hooks/views/sections/diff-stat.tsx]()

## Detail View

The detail view [mods/diff/hooks/views/detail/detail-view.tsx]() is responsible for rendering the actual diff content for a selected file. It breaks down the diff into code blocks and sub-hunks.

*   **Code Blocks**: The `codeBlocksOf` function [mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts]() processes the diff content into renderable code blocks.
*   **Sub-hunks**: `subHunksOf` [mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts]() further organizes these blocks into sub-hunks, which represent contiguous changed sections within a file.

Sources:
* [mods/diff/hooks/views/detail/detail-view.tsx]()
* [mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts]()
* [mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts]()

## Body Windowing and Scrolling

To handle potentially large diffs efficiently, the diff pane employs windowing and scrolling mechanisms. This ensures that only the visible portion of the diff is rendered, improving performance and user experience.

*   **Body Layout**: `bodyLayoutOf` [mods/diff/hooks/views/body/plan/body-layout-of.ts:17-64]() determines the overall layout of the diff body, calculating visible rows, extent, and top offsets for file sections based on `PaneState.PaneModel` and `DockPlan`.
*   **Scrolling**: Functions like `listScrolledBy` and `bodyScrolledBy` manage the scrolling behavior, updating the visible window based on user input.

Sources:
* [mods/diff/hooks/views/body/plan/body-layout-of.ts:17-64]()
* [mods/diff/hooks/views/body/list-scrolled-by.ts]()
* [mods/diff/hooks/views/body/body-scrolled-by.ts]()

## File Rows

File rows represent individual files with changes in the diff. Their rendering differs slightly between docked and inline modes.

### Docked File Row (`fileRow`)

In the docked sidebar, `fileRow` [mods/diff/hooks/views/sections/file-row/file-row.ts:23-41]() displays a start-truncated file name and its `diffStat` (lines added/removed).

*   **Truncation**: The file name is truncated from the start using `Layout.truncateStart` [mods/diff/hooks/views/layout/truncate-start/truncate-start.ts]() to fit within the available column width, considering the space needed for the diff statistics.
*   **Padding**: The label is padded to align the diff statistics consistently.
*   **Pressable**: The entire row acts as a pressable element, which, when activated, scrolls the main diff body to that file.

### Inline Dialog File Row (`dialogFileRow`)

In the inline dialog, `dialogFileRow` [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:23-58]() includes a pointer for the selected file and can display a note or diff statistics.

*   **Pointer**: A `POINTER` character indicates the currently selected file [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:35]().
*   **Truncation**: Similar to `fileRow`, the `displayPath` is truncated from the start [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:36]().
*   **Note or Diff Stat**: It can display either a `note` (e.g., for untracked files) or the `diffStat` for added/removed lines [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:45]().
*   **Focus**: The `dialogFocusOf` function [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:20-46]() manages the focus ring for the dialog, handling selection and window re-centering.

### Dialog Focus Calculation Flow

```mermaid
graph TD
    A["dialogFocusOf(model, element)"] --> B["dialogEntriesOf(model)"];
    B --> C["dialogWindowOf(model, paths)"];
    C --> D{"isWrap?"};
    D -- Yes --> E["Return 'stay'"];
    D -- No --> F{"isRow?"};
    F -- Yes --> G["Return {selectedPath, landing}"];
    F -- No --> H["Return null"];

    style A fill:none,stroke:#333,stroke-width:2px;
    style B fill:none,stroke:#333,stroke-width:2px;
    style C fill:none,stroke:#333,stroke-width:2px;
    style E fill:none,stroke:#333,stroke-width:2px;
    style G fill:none,stroke:#333,stroke-width:2px;
    style H fill:none,stroke:#333,stroke-width:2px;
```
Sources:
* [mods/diff/hooks/views/sections/file-row/file-row.ts:23-41]()
* [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:23-58]()
* [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:20-46]()

## Todo Bar

The `todoBar` displays the progress of a todo list, if one exists, using block characters and rendering only when `todos.total > 0`. Its width is bounded by specific column limits [mods/diff/hooks/limits/todo-bar-cells.ts](), [mods/diff/hooks/limits/todo-bar-reserve.ts]().

Sources:
* [mods/diff/hooks/views/sections/todo-bar.tsx:18-45]()
* [mods/diff/hooks/limits/todo-bar-cells.ts]()
* [mods/diff/hooks/limits/todo-bar-reserve.ts]()

## Legend

The `legendRow` provides a key for understanding the diff output, typically explaining the meaning of symbols like `+` for added lines and `-` for removed lines.

Sources:
* [mods/diff/hooks/views/sections/legend-row.tsx]()

## Layout Helpers

Several utility functions assist in formatting text for display within the terminal UI.

### `wrappedLines`

The `wrappedLines` function [mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts:14-75]() takes a single line of text and wraps it into multiple rows based on a specified column width. It prioritizes breaking at spaces and handles words wider than a row by cutting across character boundaries.

Sources:
* [mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts:14-75]()

### `truncateStart`

The `truncateStart` function truncates a string from its beginning if it exceeds a specified length, prepending an ellipsis (`…`) to retain the file path suffix.

Sources:
* [mods/diff/hooks/views/layout/truncate-start/truncate-start.ts]()

## Column Limit Constants

The `mods/diff/hooks/limits/columns/` directory defines various constants that dictate column widths and reserved spaces for different UI elements:

*   `Limits.OPEN_MIN_COLUMNS`: Minimum terminal columns required for the docked pane to open [mods/diff/hooks/limits/columns/index.ts]().
*   `Limits.PANE_RIGHT_PAD_COLUMNS`: Right padding for the docked pane [mods/diff/hooks/views/pane-view.tsx:43](), [mods/diff/hooks/views/inset-of/inset-of.ts:16]().
*   `Limits.DIALOG_PATH_FLOOR`, `Limits.DIALOG_PATH_RESERVE`: Minimum path width and reserved space for dialog file rows [mods/diff/hooks/limits/dialog-path-floor.ts](), [mods/diff/hooks/limits/columns/dialog-path-reserve.ts]().
*   `Limits.STAT_CELLS`: Number of cells reserved for diff statistics [mods/diff/hooks/limits/columns/stat-cells.ts]().
*   `Limits.PATH_FLOOR`: Minimum path width for docked file rows [mods/diff/hooks/limits/columns/path-floor.ts]().
*   `Limits.MAX_VISIBLE_FILES`: Maximum number of files visible in the dialog pane's window [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:32]().

Sources:
* [mods/diff/hooks/limits/columns/index.ts]()
* [mods/diff/hooks/views/pane-view.tsx:43]()
* [mods/diff/hooks/views/inset-of/inset-of.ts:16]()
* [mods/diff/hooks/limits/columns/dialog-path-reserve.ts]()
* [mods/diff/hooks/limits/dialog-path-floor.ts]()
* [mods/diff/hooks/limits/columns/stat-cells.ts]()
* [mods/diff/hooks/limits/columns/path-floor.ts]()
* [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:32]()
* [mods/diff/hooks/limits/index.ts]()

---

