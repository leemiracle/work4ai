<!-- source: DeepWiki mcp.deepwiki.com · repo FWGS/freevgui · page 4 Controls Library · fetched 2026-11-16 -->

# Controls Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildgroup.h](buildgroup.h)
- [controls/frame.h](controls/frame.h)
- [controls/header.h](controls/header.h)
- [controls/image.h](controls/image.h)
- [controls/label.h](controls/label.h)
- [controls/list.h](controls/list.h)

</details>



The `controls/` directory houses the concrete user interface widgets built on top of the FreeVGUI core `Panel` system. These classes provide standard desktop elements like text labels [controls/label.h:13-57], input buttons, window frames [controls/frame.h:12-58], lists [controls/list.h:12-28], headers [controls/header.h:12-39], and image views [controls/image.h:12-20]. Widgets inherit from `Panel` either directly or through intermediate base classes, leveraging the event dispatch, layout, and rendering pipelines established in the core framework.

```mermaid
graph TD
    Panel["vgui::Panel"] --> Label["vgui::Label"]
    Panel --> Frame["vgui::Frame"]
    Panel --> HeaderPanel["vgui::HeaderPanel"]
    Panel --> ListPanel["vgui::ListPanel"]
    Panel --> ImagePanel["vgui::ImagePanel"]
    Label --> IntLabel["vgui::IntLabel"]
    Frame --> Client["Client Panel"]
```
*Figure 4.1: Widget Class Taxonomy spanning core Panel derivatives.*

Sources: `controls/label.h:13-71`, `controls/list.h:12-28`, `controls/frame.h:12-58`, `controls/image.h:12-22`, `controls/header.h:12-39`

---

## 4.1 Basic Widgets: Label, Button, ProgressBar

Basic widgets form the atomic building blocks of any VGUI interface. The `Label` class [controls/label.h:13-57] handles static text and image rendering with various alignment rules (`TOPLEFT`, `CENTER`, `BOTTOMRIGHT`), and can automatically fit its content dimensions via `contentFitted` [controls/label.h:38]. Specialized variations like `IntLabel` combine a label with `IntChangeSignal` to reflect numeric states [controls/label.h:60-70]. Other widgets in this category include buttons (`Button`, `CheckButton`, `RadioButton`) which manage interactive toggle and click states, and `ProgressBar` which visually represents completion percentages.

For details on text alignment, button state machines, and progress indicators, see [Basic Widgets: Label, Button, ProgressBar](#4.1).

Sources: `controls/label.h:13-71`

---

## 4.2 Text Input Controls

Text input controls provide editable text regions, multiline text areas, and embedded text-image renderers. Classes such as `TextEntry` and `TextPanel` manage user keyboard input, cursor positioning, text selection ranges, and horizontal/vertical scrolling within constrained viewport boundaries. `TextImage` coordinates individual character glyph rendering and string truncation.

For details on caret management, text selection, and editing mechanics, see [Text Input Controls](#4.2).

Sources: `controls/label.h:52-52`

---

## 4.3 Containers: Frames, Tabs, Scroll, Menus

Containers organize spatial layouts and manage groupings of child panels. The `Frame` class [controls/frame.h:12-58] provides top-level or internal window chrome complete with title bars, sizing grips, and title/minimizing/closing buttons [controls/frame.h:38-54]. Other essential containers include `TabPanel` for tabbed views, `ScrollBar` and `ScrollPanel` for overflow handling, and `Menu` / `ListPanel` [controls/list.h:12-28] for drop-down selections and vertical lists.

```mermaid
graph TD
    Frame["vgui::Frame"] --> TopGrip["topGrip"]
    Frame --> Client["client Panel"]
    Frame --> CloseBtn["closeButton"]
    ListPanel["vgui::ListPanel"] --> ScrollBar["scrollBar"]
    ListPanel --> ItemPanel["itemPanel"]
```
*Figure 4.2: Container and Window Structural Composition.*

For details on window decorations, tab flows, scroll views, and menus, see [Containers: Frames, Tabs, Scroll, Menus](#4.3).

Sources: `controls/frame.h:12-58`, `controls/list.h:12-28`

---

## 4.4 Data Views: Table, Header, TreeFolder

Data view controls present structured or hierarchical information. `TablePanel` handles tabular data cell rendering, inline editing, and row selection. `HeaderPanel` [controls/header.h:12-39] manages resizable column headers using interactive slider panels (`sliderPanels`, `sectionPanels`) and fires change signals when column boundaries are adjusted [controls/header.h:20-24, 30]. `TreeFolder` organizes collapsible hierarchical node trees.

For details on cell rendering, column resizing, and tree node management, see [Data Views: Table, Header, TreeFolder](#4.4).

Sources: `controls/header.h:12-39`

---

## 4.5 Dialogs and Wizards

Dialogs encapsulate modal or transient popup workflows. `MessageBox` provides standard alert and confirmation dialogs. `Wizard` and `WizardPanel` orchestrate multi-page sequential workflows, frequently utilized by configuration utilities such as `ConfigWizard`.

For details on dialog popups and multi-step wizard navigation, see [Dialogs and Wizards](#4.5).

Sources: `buildgroup.h:44-44`

---

## 4.6 Desktop Environment

The desktop environment module provides window management infrastructure mimicking a lightweight window manager. Components include `Desktop`, `TaskBar`, `TrayClock`, `DesktopIcon`, and `MiniApp` instances, allowing multiple application frames to run concurrently within the VGUI surface environment.

For details on taskbars, tray elements, and mini-application lifecycle management, see [Desktop Environment](#4.6).

Sources: `controls/frame.h:28-36`

---

