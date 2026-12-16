<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · extra page TUI Rendering and Layout · fetched 2026-11-16 -->

# TUI Rendering and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/layout.rs](src/tui/layout.rs)
- [src/tui/render.rs](src/tui/render.rs)
- [src/tui/splash.rs](src/tui/splash.rs)

</details>



This page details the rendering and layout mechanisms for the Terminal User Interface (TUI) in Knife. It covers how different panes (functions, sinks, driver, types, listing, pseudo, graph, xrefs, footer/help) are drawn, how their layout is computed dynamically based on terminal size and application state, and the implementation of the splash screen. The TUI rendering is handled by the `src/tui/render.rs` module, which reads the application state (`App`) and translates it into `ratatui` widgets.

## TUI Panes and Their Rendering

The TUI is composed of several distinct panes, each responsible for displaying specific information. The `draw` function in `src/tui/render.rs` orchestrates the rendering of these panes based on the current application state and available screen real estate.

```mermaid
graph TD
    A[App State] --> B{render.rs::draw(f, app)};
    B -- "app.splash == true" --> C[splash.rs::draw];
    B -- "app.splash == false" --> D{Terminal Size Check};
    D -- "Too Small" --> E[Display "terminal too small" message];
    D -- "Adequate Size" --> F[layout.rs::App::panes(f.area())];
    F --> G[header(f, panes.header, app)];
    F --> H{Left Pane Content};
    H -- "app.browser" --> H1[catalog(f, panes.functions, app, browser)];
    H -- "app.left == LeftView::Sinks" --> H2[sinks(f, panes.functions, app)];
    H -- "app.left == LeftView::Driver" --> H3[driver_view(f, panes.functions, app)];
    H -- "app.left == LeftView::Types" --> H4[type_browser(f, panes.functions, app)];
    H -- "Default (Functions)" --> H5[functions(f, panes.functions, app)];
    F --> I{Listing Pane Content};
    I -- "app.split == true" --> I1[listing(f, panes.listing, app, &left_view)];
    I1 --> I2[listing(f, panes.listing_right, app, &right_view)];
    I -- "app.split == false" --> I3[listing(f, panes.listing, app, &app.active_view())];
    I3 --> J{References Pane};
    J -- "panes.references.width > 0 && panes.references.height > 0" --> J1[xrefs(f, panes.references, app)];
    F --> K{Detail Pane Content};
    K -- "app.left == LeftView::Types" --> K1[type_detail(f, panes.detail, app)];
    K -- "Default" --> K2[evidence(f, panes.detail, app)];
    F --> L[footer(f, panes.footer, app)];
    L --> M{Help Screen};
    M -- "app.help == true" --> M1[help(f, f.area())];
```
**Diagram 1: TUI Rendering Flow**
Sources: [src/tui/render.rs:89-143]()

### Pane Types

*   **Header**: Displays general information about the loaded binary, including its format, architecture, total functions, named functions, and high-risk findings. [src/tui/render.rs:146-171]()
*   **Functions Pane**: Lists discovered functions. This pane can also display the `catalog`, `sinks`, `driver_view`, or `type_browser` depending on the `app.left` state. [src/tui/render.rs:173-190]()
    *   `FIXED_FUNCTION_COLUMNS` [src/tui/render.rs:71]() defines the fixed width for address and call count, allowing the function name to take the remaining space.
*   **Sinks Pane**: Shows security-relevant "sinks" or findings. [src/tui/render.rs:178-180]()
    *   `FIXED_SINK_COLUMNS` [src/tui/render.rs:75]() defines the fixed width for severity and address.
*   **Driver View Pane**: Displays information specific to kernel drivers. [src/tui/render.rs:181-183]()
*   **Types Pane**: Allows browsing of recovered types. [src/tui/render.rs:184-186]()
*   **Listing Pane**: The primary disassembly view. It can operate in a single column or split mode (`listing_right`) for side-by-side comparison. [src/tui/render.rs:124-127]()
*   **Pseudo Pane**: Displays decompiled pseudocode. (Implicitly part of the listing view, not a separate pane in `render.rs`'s top-level `draw` function, but rather a rendering mode for the listing).
*   **Graph Pane**: Visualizes control flow or call graphs. (Not explicitly a top-level pane in `render.rs`'s `draw` function, but `graph_layout` and `graph_view_offset` are used for graph rendering within a pane).
*   **Xrefs Pane**: Shows cross-references to the currently selected instruction or data. [src/tui/render.rs:128-131]()
*   **Detail Pane**: Provides additional details, such as type information (`type_detail`) or evidence for findings (`evidence`). [src/tui/render.rs:132-138]()
*   **Footer/Help**: Displays status messages, command prompts, and a help screen. [src/tui/render.rs:139-143]()

### Monochrome Palette

The TUI uses a carefully chosen monochrome palette to emphasize hierarchy and focus rather than decorative syntax. Key colors include `accent()`, `critical()`, `muted()`, `faint()`, `mint()`, `amber()`, `canvas()`, and `panel()`. [src/tui/render.rs:19-42]() The `selected()` style is used for highlighted items. [src/tui/render.rs:43-47]()

The `pane()` function [src/tui/render.rs:50-67]() creates a `ratatui::widgets::Block` with borders and a title, dynamically adjusting its style based on whether the pane is currently focused.

Sources: [src/tui/render.rs:19-67]()

## Layout Computation

The layout of the TUI panes is dynamically calculated by the `App::panes` method in `src/tui/layout.rs`. This function takes the total available `Rect` (terminal area) and the current `App` state to determine the size and position of each pane.

```mermaid
graph TD
    A[App::panes(area)] --> B{Is Zoomed?};
    B -- "Yes (self.pane_settings.zoom.is_some())" --> B1[Determine active pane based on self.focus];
    B1 --> B2[Return Panes with active pane filling content area, others default Rect];
    B -- "No" --> C[Calculate header and footer rows];
    C --> D{Calculate detail_height};
    D -- "LeftView::Sinks & !sinks.is_empty()" --> D1[detail_height = 6];
    D -- "LeftView::Types" --> D2[detail_height = 7];
    D -- "Else" --> D3[detail_height = 0];
    D --> E[Calculate left_width];
    E -- "left pane enabled or focused" --> E1[left_width = self.pane_settings.left_width.min(area.width / 2)];
    E -- "Else" --> E2[left_width = 0];
    E --> F{Is Split Mode?};
    F -- "Yes (self.split)" --> F1[Layout columns: left_width, min(1), min(1)];
    F1 --> F2[Layout center rows: min(1), detail_height];
    F2 --> F3[Return Panes with listing and listing_right];
    F -- "No" --> G{Calculate references pane visibility};
    G -- "references enabled & !xref_rows.is_empty() OR Focus::Xrefs" --> G1[refs = true];
    G -- "Else" --> G2[refs = false];
    G --> H[Check if terminal is wide (area.width >= 132)];
    H --> I[Layout columns: left_width, min(1), reference_width (if refs and wide)];
    I --> J[Layout center rows: min(1), detail_height, references_height (if refs and not wide)];
    J --> K[Return Panes with references in cols[2] if wide, else center[2]];
```
**Diagram 2: Pane Layout Computation**
Sources: [src/tui/layout.rs:37-143]()

The `PaneSettings` struct [src/tui/layout.rs:6-12]() holds user-configurable preferences for pane visibility and width, such as `functions`, `references`, `left_width`, and `reference_width`.

The layout process involves:
1.  **Initial Row Split**: The total area is split vertically into three rows: header (1 line), content (remaining), and footer (1 line). [src/tui/layout.rs:39-46]()
2.  **Zoom Mode**: If a pane is "zoomed" (`self.pane_settings.zoom` is `Some`), that pane takes up the entire content area, and other panes are rendered as `Rect::default()` (zero-sized). [src/tui/layout.rs:47-72]()
3.  **Detail Pane Height**: The height of the `detail` pane is determined by the `LeftView` state and whether there's content to display (e.g., sinks or types). [src/tui/layout.rs:74-79]()
4.  **Left Pane Width**: The width of the left pane (functions, sinks, etc.) is either `self.pane_settings.left_width` or 0 if it's not visible. [src/tui/layout.rs:80-84]()
5.  **Split Mode**: If `self.split` is true, the content area is split horizontally into three columns: left pane, main listing, and right listing. The references pane is effectively replaced by the right listing. [src/tui/layout.rs:87-108]()
6.  **Normal Mode**: If not in split mode, the layout considers the visibility of the references pane.
    *   The references pane is only shown if `self.pane_settings.references` is true and there are `xref_rows`, or if it's currently focused. [src/tui/layout.rs:111-113]()
    *   If the terminal is `wide` (width >= 132), the references pane is placed as a right-hand column. Otherwise, it's placed below the main listing. [src/tui/layout.rs:114-143]()

### Pane Management

*   `App::close_pane()`: Closes the currently focused pane by setting its visibility flag in `pane_settings` to `false` or handling split mode closure. [src/tui/layout.rs:146-162]()
*   `App::resize_pane()`: Adjusts the width of the focused pane (left or references) or the center listing pane. Resizing the center listing pane inversely affects the side panes. [src/tui/layout.rs:164-189]()

Sources: [src/tui/layout.rs:1-223]()

## Splash Screen

The TUI features an animated splash screen that is displayed for the first `SPLASH_FRAMES` (80 frames) or until any key is pressed. [src/tui/splash.rs:16]()

```mermaid
graph TD
    A[render.rs::draw] -- "app.splash == true" --> B[splash.rs::draw(f, area, app.frame, false)];
    B --> C[Block with "knife" title and borders];
    C --> D[frame_lines(frame, analysing)];
    D -- "Calculates knife orientation (rot90)" --> D1[BITMAP];
    D -- "Calculates sparkle position" --> D2[canvas];
    D -- "Generates progress bar and hints" --> D3[lines];
    C --> E[Layout for vertical centering];
    E --> F[Layout for horizontal centering];
    F --> G[Render Paragraph with generated lines];
```
**Diagram 3: Splash Screen Rendering**
Sources: [src/tui/render.rs:90-93](), [src/tui/splash.rs:1-198]()

The splash screen animation is generated programmatically:
*   A 10x10 ASCII art knife (`BITMAP`) [src/tui/splash.rs:23-34]() rotates through four 90-degree orientations using the `rot90` function. [src/tui/splash.rs:53-62]()
*   A sparkle orbits the blade, its position synchronized with the knife's rotation. [src/tui/splash.rs:90-98]()
*   A progress bar and hints ("parsing bytes...", "analysing | press q to quit") are displayed. The progress bar sweeps if analysis is ongoing or fills if the splash is just waiting for user input. [src/tui/splash.rs:125-158]()
*   The `frame_lines` function [src/tui/splash.rs:89-160]() generates the `ratatui::text::Line` objects for each frame.
*   The `draw` function [src/tui/splash.rs:166-198]() centers the splash content within a bordered block.

Sources: [src/tui/splash.rs:1-208]()

---

