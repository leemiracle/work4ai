<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/ghostwriter · page 4 UI Components and Styling · fetched 2026-11-12 -->

# UI Components and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- resources/banner.png
- resources/widgets.qss
- src/appmain.cpp
- src/mainwindow.h

</details>



This document provides a technical overview of ghostwriter's user interface components and styling system. It explains the core UI elements, their organization, and how theming is applied across the application. For information about the Markdown editor implementation specifically, see [Markdown Editor and Highlighting](#2.2).

## UI Architecture

Ghostwriter follows a modular UI architecture where components are organized hierarchically with the `MainWindow` as the container for all other UI elements. The UI is designed to be clean, distraction-free, and highly customizable through themes.

```mermaid
graph TD
    subgraph "MainWindow"
        MW["MainWindow"] --> ED["MarkdownEditor"]
        MW --> HP["HtmlPreview"]
        MW --> SB["Sidebar"]
        MW --> STB["StatusBar"]
        
        SB --> OW["OutlineWidget"]
        SB --> DSW["DocumentStatisticsWidget"]
        SB --> SSW["SessionStatisticsWidget"]
        SB --> CSW["CheatSheetWidget"]
        
        STB --> SI["StatisticsIndicator"]
        STB --> TI["TimeIndicator"]
        STB --> STAI["StatusIndicator"]
        
        HP --> PP["PreviewProxy"]
        
        ED --> FR["FindReplace"]
        ED --> SC["SpellCheckDecorator"]
    end
    
    subgraph "Theming"
        TR["ThemeRepository"] --> TH["Theme"]
        TH --> CSS["QSS Stylesheets"]
    end
    
    TR --> MW
```

Sources: [src/mainwindow.h:46-100]()

## Main UI Components

The ghostwriter interface consists of several key components that work together to provide a distraction-free editing experience.

### MainWindow

The `MainWindow` class serves as the primary container for all UI components. It manages the layout and coordinates interactions between different parts of the application.

Key responsibilities of `MainWindow`:
- Creating and initializing all UI components
- Setting up actions and menus
- Managing the theme application
- Coordinating document handling
- Toggling UI modes (focus mode, full screen, etc.)

```mermaid
classDiagram
    class MainWindow {
        -MarkdownEditor* editor
        -SpellCheckDecorator* spelling
        -FindReplace* findReplace
        -QSplitter* previewSplitter
        -QSplitter* splitter
        -DocumentManager* documentManager
        -ThemeRepository* themeRepo
        -Theme theme
        -Sidebar* sidebar
        -HtmlPreview* htmlPreview
        -SvgIconTheme* primaryIconTheme
        -SvgIconTheme* secondaryIconTheme
        +setupGui()
        +setupMenuBar()
        +setupStatusBar()
        +setupSidebar()
        +toggleHtmlPreview(bool)
        +toggleFocusMode(bool)
        +toggleFullScreen(bool)
        +applyTheme()
    }
```

Sources: [src/mainwindow.h:98-149]()

### Editing Area

The editing area consists of the `MarkdownEditor` and optional `HtmlPreview`, arranged in a splitter for flexible sizing:

- **MarkdownEditor**: The primary text editing component with Markdown syntax highlighting
- **HtmlPreview**: A live preview of the rendered Markdown content
- **FindReplace**: A pane for search and replace functionality
- **SpellCheckDecorator**: Provides spell checking functionality for the editor

The main editor is styled to provide a clean, distraction-free writing environment with customizable font, colors, and spacing.

Sources: [src/mainwindow.h:98-100](), [resources/widgets.qss:226-254]()

### Sidebar

The `Sidebar` provides additional functionality through several specialized widgets:

| Widget | Purpose |
|--------|---------|
| OutlineWidget | Displays document headings and structure |
| DocumentStatisticsWidget | Shows document statistics (word count, etc.) |
| SessionStatisticsWidget | Displays writing session statistics |
| CheatSheetWidget | Provides Markdown syntax reference |

The sidebar can be toggled to be visible or hidden, allowing users to focus on writing when needed.

```mermaid
graph LR
    SB["Sidebar"] --> AB["ActivityBar"]
    SB --> SW["StackedWidget"]
    
    AB --> OB["OutlineButton"]
    AB --> DSB["DocStatsButton"]
    AB --> SSB["SessionStatsButton"]
    AB --> CSB["CheatSheetButton"]
    
    SW --> OW["OutlineWidget"]
    SW --> DSW["DocumentStatisticsWidget"]
    SW --> SSW["SessionStatisticsWidget"]
    SW --> CSW["CheatSheetWidget"]
    
    OB --> OW
    DSB --> DSW
    SSB --> SSW
    CSB --> CSW
```

Sources: [src/mainwindow.h:111-117](), [resources/widgets.qss:257-370]()

### Status Bar

The status bar provides information and quick access to common functions:

- **StatisticsIndicator**: Displays current writing statistics
- **StatusIndicator**: Shows application status messages
- **TimeIndicator**: Displays the current time (optional)

The status bar is styled to be minimal and non-intrusive, with subtle separator lines and appropriate spacing.

Sources: [src/mainwindow.h:107-109](), [resources/widgets.qss:371-483]()

## Theming System

Ghostwriter implements a flexible theming system that allows customization of the application's appearance.

### Theme Repository

The `ThemeRepository` class manages a collection of available themes. It's responsible for:
- Loading built-in and user-created themes
- Providing a list of available themes
- Retrieving theme details

The main window interacts with the theme repository to apply selected themes to the UI.

```mermaid
sequenceDiagram
    participant MW as "MainWindow"
    participant TR as "ThemeRepository"
    participant TH as "Theme"
    participant UI as "UI Components"
    
    MW->>TR: Request theme by name
    TR->>TH: Load theme
    TR-->>MW: Return theme
    MW->>MW: applyTheme()
    MW->>UI: Apply CSS styling
```

Sources: [src/mainwindow.h:104](), [src/mainwindow.h:144]()

### Theme Application

The theme application process involves:

1. Loading the theme from the repository
2. Applying CSS variables to the stylesheet
3. Updating icon themes based on the selected theme
4. Refreshing all UI components with the new styling

Sources: [src/mainwindow.h:144]()

## CSS Styling System

The ghostwriter UI is styled using Qt Style Sheets (QSS), which is similar to CSS but adapted for Qt widgets.

### Stylesheet Structure

The stylesheet is organized by component sections:

1. Scrollbars
2. Menu Bar
3. Popup Menus
4. Editor
5. Sidebar and Activity Bar
6. Status Bar
7. Find and Replace Pane

Each section contains specific styling for its respective components, including colors, spacing, borders, and interaction states (hover, pressed, etc.).

```mermaid
graph TD
    QSS["widgets.qss"] --> SC["Scrollbars Styling"]
    QSS --> MB["Menu Bar Styling"]
    QSS --> PM["Popup Menus Styling"]
    QSS --> ED["Editor Styling"]
    QSS --> SB["Sidebar Styling"]
    QSS --> STB["Status Bar Styling"]
    QSS --> FR["Find/Replace Styling"]
    
    SB --> ACT["Activity Bar Tabs"]
    SB --> BTN["Activity Bar Buttons"]
    SB --> SW["Stacked Widgets"]
```

Sources: [resources/widgets.qss:7-605]()

### Theme Variables

The stylesheet uses variables (prefixed with `$`) that are replaced with theme-specific values when a theme is applied:

| Variable | Purpose |
|----------|---------|
| $background-color | Main application background |
| $text-color | Main text color |
| $label-color | Color for labels and headings |
| $secondary-label-color | Color for secondary text |
| $selected-text-bg-color | Background for selected text |
| $selected-text-fg-color | Foreground for selected text |
| $fill-color, $fill-color-hover | Background for interactive elements |
| $accent-color | Highlight color for emphasis |
| $editor-font-family | Font family for the editor |
| $editor-font-size | Font size for the editor |

These variables allow consistent styling across the application while enabling easy theme switching.

Sources: [resources/widgets.qss:233-238](), [resources/widgets.qss:143-152]()

## Widget-Specific Styling

### Editor Styling

The Markdown editor is styled for optimal readability with customizable font family and size. It uses the theme's text and background colors, with specific selection colors for highlighting.

```
QMainWindow QPlainTextEdit {
    border: 0;
    margin: 0;
    padding: 5px;
    background-color: $background-color;
    color: $text-color;
    selection-color: $selected-text-fg-color;
    selection-background-color: $selected-text-bg-color;
    font-family: $editor-font-family;
    font-size: $editor-font-size;
}
```

Sources: [resources/widgets.qss:229-239]()

### Sidebar Styling

The sidebar is styled with a clean, minimal design that includes:
- Activity bar tabs with icon-based navigation
- Distinct styling for selected and hover states
- List widgets for content display
- Custom scrollbars that match the theme

The sidebar uses consistent spacing and subtle visual cues to indicate active elements without distracting from the content.

Sources: [resources/widgets.qss:261-370]()

### Find and Replace Styling

The Find and Replace panel has custom styling for its buttons and text inputs:
- Text inputs with themed background and border
- Buttons with appropriate hover and pressed states
- Clear visual distinction between regular and toggle buttons

```
ghostwriter--FindReplace QLineEdit {
    color: $text-color;
    background-color: $tertiary-fill-color;
    border: 0px;
    border-radius: 3px;
    selection-color: $selected-text-fg-color;
    selection-background-color: $selected-text-bg-color;
}
```

Sources: [resources/widgets.qss:487-604]()

## Application Initialization

During application initialization, the UI components are created and styled based on the selected theme:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant App as "QApplication"
    participant MW as "MainWindow"
    participant AS as "AppSettings"
    participant TR as "ThemeRepository"
    
    Main->>App: Create QApplication
    Main->>AS: Initialize AppSettings
    Main->>MW: Create MainWindow
    MW->>TR: Initialize ThemeRepository
    MW->>MW: setupGui()
    MW->>MW: setupMenuBar()
    MW->>MW: setupStatusBar()
    MW->>MW: setupSidebar()
    MW->>TR: Get theme
    MW->>MW: applyTheme()
    Main->>MW: show()
    Main->>App: exec()
```

Sources: [src/appmain.cpp:179-182]()

## Key UI Customization Options

Ghostwriter provides several UI customization options via the `AppSettings`:

- Editor width (narrow, medium, wide, full)
- Interface style (light, dark, system)
- Focus mode (sentence, paragraph, none)
- Full screen mode
- Menu bar visibility in full screen
- HTML preview visibility

These settings influence how the UI components are displayed and how the theme is applied.

Sources: [src/mainwindow.h:65-94]()

---

