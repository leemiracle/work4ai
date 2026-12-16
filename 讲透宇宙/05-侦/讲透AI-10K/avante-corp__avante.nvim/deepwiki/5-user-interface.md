<!-- source: DeepWiki mcp.deepwiki.com · repo avante-corp/avante.nvim · page 5 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lua/avante/sidebar.lua](lua/avante/sidebar.lua)

</details>



This section covers the user interface architecture of `avante.nvim`, providing an overview of the sidebar layout, interactive UI components, inline editing and ghost text suggestions, diff conflict resolution flows, and file/completion selectors. 

As a PARENT page, this document outlines the high-level design and relationships between UI sub-systems. For deep technical implementation details, refer to the child pages:
- [Sidebar](#5.1) — Container layout, rendering pipeline, keymaps, code block application, todos, state spinner.
- [UI Components and Selector/Input Providers](#5.2) — `ui/line`, confirm, button groups, `prompt_input`, selector & input provider adapters (native, snacks, telescope, fzf, mini.pick), ftplugins.
- [Inline Editing, Suggestions and Diff Conflicts](#5.3) — `selection.lua`, `suggestion.lua`, `diff.lua` conflict resolution, highlights.
- [File Selector and Completion Sources](#5.4) — `FileSelector` context management, `cmp_avante` commands/mentions/shortcuts, slash commands, clipboard/image paste.

---

## Sidebar

The `Sidebar` serves as the primary interactive control center for `avante.nvim`. Implemented as a vertical arrangement of distinct `nui.nvim` split windows, it manages multiple specialized buffers (`AvanteInput`, `AvanteResult`, `AvanteSelectedCode`, etc.) [lua/avante/sidebar.lua:1-114](). 

The sidebar lifecycle is managed by the `Sidebar` class, which handles window splits, buffer state synchronizations, keymap bindings, token counts, and animations like the state spinner during LLM generation. Users can apply code changes directly from the sidebar, navigate between history prompts, and manage selected context files [lua/avante/sidebar.lua:116-150]().

```mermaid
graph TD
    UserReq["User Input Request"] --> SidebarClass["avante.Sidebar"]
    SidebarClass --> ResultSplit["NuiSplit: AvanteResult"]
    SidebarClass --> SelectedCodeSplit["NuiSplit: AvanteSelectedCode"]
    SidebarClass --> SelectedFilesSplit["NuiSplit: AvanteSelectedFiles"]
    SidebarClass --> TodosSplit["NuiSplit: AvanteTodos"]
    SidebarClass --> InputSplit["NuiSplit: AvanteInput"]

    sub-sidebar["Sidebar Layout Architecture"]
    style SidebarClass fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [lua/avante/sidebar.lua:1-150]()*

For details, see [Sidebar](#5.1).

---

## UI Components and Selector/Input Providers

`avante.nvim` features a modular UI component library (`avante.ui`) that builds custom line renderers (`ui/line`), confirmation dialogs, button groups, and prompt input boxes [lua/avante/sidebar.lua:88](). 

To maintain flexibility across different Neovim environments, the plugin implements a selector and input provider abstraction layer. This layer dynamically delegates file selections and user prompts to native Neovim UI or popular third-party pickers such as `telescope.nvim`, `snacks.nvim`, `fzf-lua`, and `mini.pick`.

```mermaid
graph LR
    API["Avante API / UI Request"] --> SelectorLayer["avante.file_selector"]
    SelectorLayer --> Native["Native UI Adapter"]
    SelectorLayer --> Snacks["Snacks Picker Adapter"]
    SelectorLayer --> Telescope["Telescope Adapter"]
    SelectorLayer --> Fzf["Fzf-lua Adapter"]
    SelectorLayer --> Mini["Mini.pick Adapter"]
```
*Sources: [lua/avante/file_selector.lua:1-50]()*

For details, see [UI Components and Selector/Input Providers](#5.2).

---

## Inline Editing, Suggestions and Diff Conflicts

Inline workflows empower users to modify code directly in their buffers without jumping to the sidebar. The suggestion engine (`suggestion.lua`) renders ghost-text predictions and inline diffs, while `selection.lua` captures visual selections to seed prompts [lua/avante/sidebar.lua:30-45]().

When AI changes are applied to files, `diff.lua` manages conflict resolution blocks. Users can navigate conflicts with standard keymaps (`]x`, `[x`) and resolve them using actions like choosing ours (`co`), theirs (`ct`), or both (`cb`) [lua/avante/sidebar.lua:52-62]().

```mermaid
graph TD
    Selection["avante.selection"] --> PromptGen["Prompt Context"]
    PromptGen --> LLMStream["LLM Stream Engine"]
    LLMStream --> Suggestion["avante.suggestion (Ghost Text)"]
    LLMStream --> DiffResolve["avante.diff (Conflict Resolution)"]
    DiffResolve --> Buffer["Neovim Buffer Edit"]
```
*Sources: [lua/avante/sidebar.lua:30-62]()*

For details, see [Inline Editing, Suggestions and Diff Conflicts](#5.3).

---

## File Selector and Completion Sources

Context gathering is crucial for agentic code generation. The `FileSelector` manages context files, clipboard images, and active buffers [lua/avante/sidebar.lua:85](). 

Completion sources (`cmp_avante`) integrate with Neovim completion frameworks to provide context-aware triggers, such as `@` mentions for files/symbols, `/` slash commands, and custom shortcuts directly inside the prompt input box.

```mermaid
graph TD
    InputBuffer["AvanteInput Buffer"] --> CmpAvante["cmp_avante Completion Source"]
    CmpAvante --> Mentions["@ Mention Resolver"]
    CmpAvante --> SlashCmd["/ Slash Commands"]
    CmpAvante --> Shortcuts["Custom Shortcuts"]
    FileSelector["avante.file_selector"] --> ContextFiles["Selected Context Files"]
```
*Sources: [lua/avante/file_selector.lua:1-60]()*

For details, see [File Selector and Completion Sources](#5.4).

---

