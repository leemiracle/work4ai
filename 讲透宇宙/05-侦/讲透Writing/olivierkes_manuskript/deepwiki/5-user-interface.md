<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 5 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/functions/__init__.py
- manuskript/logging.py
- manuskript/ui/collapsibleGroupBox.py
- manuskript/ui/editors/fullScreenEditor.py
- manuskript/ui/editors/mainEditor.py
- manuskript/ui/editors/mainEditor_ui.py
- manuskript/ui/editors/mainEditor_ui.ui
- manuskript/ui/editors/tabSplitter.py
- manuskript/ui/editors/themes.py
- manuskript/ui/highlighters/MMDHighlighter.py
- manuskript/ui/highlighters/__init__.py
- manuskript/ui/highlighters/basicHighlighter.py
- manuskript/ui/highlighters/markdownEnums.py
- manuskript/ui/highlighters/markdownHighlighter.py
- manuskript/ui/highlighters/markdownTokenizer.py
- manuskript/ui/style.py
- manuskript/ui/views/MDEditCompleter.py
- manuskript/ui/views/MDEditView.py
- manuskript/ui/views/corkDelegate.py
- manuskript/ui/views/corkView.py
- manuskript/ui/views/metadataView.py
- manuskript/ui/views/outlineDelegates.py
- manuskript/ui/views/textEditView.py
- manuskript/ui/views/treeDelegates.py
- manuskript/ui/views/webView.py

</details>



This page introduces Manuskript's UI component layer: the editing stack, custom text views, and the delegate system used to render outline items. It covers the widgets and classes found under `manuskript/ui/editors/`, `manuskript/ui/views/`, and `manuskript/ui/highlighters/`.

For the application shell that hosts this UI (the `MainWindow`, `QStackedWidget`, and dock widgets), see page [3.2](#3.2). For import/export dialogs, see pages [7](#7) and [8](#8).

---

## Component Overview

The UI is built from a layered set of cooperating widgets. At the top level, `mainEditor` acts as the root editing surface. Inside it, `tabSplitter` manages multiple open documents through tabs and split panes. Each pane holds one `editorWidget`, which selects among several view modes. The text views and highlighters operate at the lowest layer, closest to the model data.

**Diagram: UI Widget Hierarchy**

```mermaid
graph TD
    MainWindow["MainWindow\n(manuskript/mainWindow.py)"]
    ME["mainEditor\n(editors/mainEditor.py)"]
    TS["tabSplitter\n(editors/tabSplitter.py)"]
    EW["editorWidget\n(editors/editorWidget.py)"]
    FSE["fullScreenEditor\n(editors/fullScreenEditor.py)"]
    MV["metadataView\n(views/metadataView.py)"]
    CV["corkView\n(views/corkView.py)"]
    OV["outlineView\n(QTreeView subclass)"]
    TEV["textEditView\n(views/textEditView.py)"]
    MDEV["MDEditView\n(views/MDEditView.py)"]
    MDEC["MDEditCompleter\n(views/MDEditCompleter.py)"]
    BH["BasicHighlighter\n(highlighters/basicHighlighter.py)"]
    MH["MarkdownHighlighter\n(highlighters/markdownHighlighter.py)"]

    MainWindow --> ME
    ME --> TS
    ME --> FSE
    TS --> EW
    EW --> MV
    EW --> CV
    EW --> OV
    EW --> TEV
    TEV --> MDEV
    MDEV --> MDEC
    TEV --> BH
    MDEV --> MH
```

Sources: [manuskript/ui/editors/mainEditor.py:1-65](), [manuskript/ui/editors/tabSplitter.py:1-37](), [manuskript/ui/views/textEditView.py:26-90](), [manuskript/ui/views/MDEditView.py:20-53]()

---

## Editor Stack

### `mainEditor`

`mainEditor` ([manuskript/ui/editors/mainEditor.py]()) is the top-level widget for the writing tab. It owns a `tabSplitter` and a toolbar row containing:

| Widget | Purpose |
|---|---|
| `btnGoUp` | Navigate to the parent `outlineItem` |
| `btnRedacFolderText` | Switch folder view to scrolling text |
| `btnRedacFolderCork` | Switch folder view to cork board |
| `btnRedacFolderOutline` | Switch folder view to outline table |
| `sldCorkSizeFactor` | Scale cork cards (50–200%) |
| `lblRedacWC` | Live word/char count |
| `lblRedacProgress` | Goal progress bar pixmap |
| `btnRedacFullscreen` | Open `fullScreenEditor` |

Key methods:

| Method | Behavior |
|---|---|
| `setCurrentModelIndex(index, newTab, tabWidget)` | Opens an `outlineItem` in the current or new tab |
| `tabChanged()` | Syncs the toolbar state when the active tab changes |
| `selectionChanged()` | Responds to selection changes in `treeRedacOutline` |
| `updateStats()` | Recomputes `lblRedacWC` and `lblRedacProgress` |
| `showFullScreen()` | Constructs and shows a `fullScreenEditor` |
| `setFolderView(view)` | Delegates to `editorWidget.setFolderView()` |
| `closeAllTabs()` | Closes every tab across all splitters |

Sources: [manuskript/ui/editors/mainEditor.py:66-450]()

---

### `tabSplitter`

`tabSplitter` ([manuskript/ui/editors/tabSplitter.py]()) wraps a `QSplitter` containing a `QTabWidget` (`self.tab`). A second `tabSplitter` (`self.secondTab`) can be inserted into the splitter to create recursive horizontal or vertical split panes.

**Split states:**

| `splitState` | Orientation |
|---|---|
| `0` | No split (single pane) |
| `1` | Horizontal split |
| `2` | Vertical split |

Each `tabSplitter` has two overlay buttons:
- `btnSplit` — cycles through split states
- `btnTarget` — toggles `isTarget`; when set, this pane mirrors the selection from the outline tree

The `focusChanged` slot tracks which sub-pane (`focusTab = 1` or `2`) has keyboard focus and notifies `mainEditor.tabChanged()` accordingly.

`tabSplitter` supports drag-and-drop of outline items via `dragEnterEvent` and `dropEvent` ([manuskript/ui/editors/tabSplitter.py:86-96]()).

Sources: [manuskript/ui/editors/tabSplitter.py:17-274]()

---

### `editorWidget`

`editorWidget` (referenced in `mainEditor.py` but defined in `manuskript/ui/editors/editorWidget.py`) displays one `outlineItem` and switches between four view modes based on whether the item is a folder or text node:

| `folderView` value | Widget shown | Applicable to |
|---|---|---|
| `"text"` | Scrolling `textEditView` per child | Folders |
| `"cork"` | `corkView` (index card grid) | Folders |
| `"outline"` | `QTreeView` with outline delegates | Folders |
| *(default)* | Single `MDEditCompleter` + `metadataView` | Text items |

Sources: [manuskript/ui/editors/mainEditor.py:214-244]()

---

### `fullScreenEditor`

`fullScreenEditor` ([manuskript/ui/editors/fullScreenEditor.py]()) is an independent full-screen `QWidget` that wraps an `MDEditView` instance. It is created by `mainEditor.showFullScreen()` and destroyed via `leaveFullscreen()`.

**Diagram: `fullScreenEditor` Widget Composition**

```mermaid
graph TD
    FSE["fullScreenEditor"]
    Editor["MDEditView\n(self.editor)"]
    SB["myScrollBar\n(self.scrollBar)"]
    TP["myPanel\n(self.topPanel)"]
    BP["myPanel\n(self.bottomPanel)"]
    LP["myPanel\n(self.leftPanel)"]
    Locker["locker\n(self.locker)"]
    Path["myPath\n(self.wPath)"]
    Clock["myClockLabel\n(self.lblClock)"]
    Themes["lstThemes\n(QComboBox)"]

    FSE --> Editor
    FSE --> SB
    FSE --> TP
    FSE --> BP
    FSE --> LP
    LP --> Locker
    TP --> Path
    BP --> Clock
    BP --> Themes
```

Panels auto-hide by being moved off-screen to `geometry().bottomRight()` when the cursor is not over their region. Right-clicking a panel shows a context menu to toggle individual widgets and the auto-hide setting, stored in `settings.fullscreenSettings`.

Theme loading is handled by functions in `manuskript/ui/editors/themes.py`:
- `findThemePath(themeName)` — resolves a `.theme` filename to an absolute path
- `loadThemeDatas(themeFile)` — reads a `.theme` ini file into a dict
- `generateTheme(themeDatas, screenRect)` — renders a `QPixmap` background
- `setThemeEditorDatas(editor, themeDatas, pixmap, screenRect)` — applies font, block format, and geometry to the embedded `MDEditView`

Navigation between sibling items uses `previousTextItem()` / `nextTextItem()`, which walk the `outlineItem` tree to find the adjacent non-folder leaf.

Sources: [manuskript/ui/editors/fullScreenEditor.py:25-483](), [manuskript/ui/editors/themes.py:17-215]()

---

## Text Views

### `textEditView`

`textEditView` ([manuskript/ui/views/textEditView.py]()) subclasses `QTextEdit` and is the base for all model-bound text editors. It binds to a single column of an `outlineModel` (or any `QAbstractItemModel`) via `setCurrentModelIndex()`.

**Diagram: `textEditView` Model Binding and Data Flow**

```mermaid
sequenceDiagram
    participant Model as "outlineModel"
    participant TEV as "textEditView"
    participant Timer as "updateTimer (QTimer)"
    participant Doc as "QTextDocument"

    Model->>TEV: "dataChanged signal"
    TEV->>TEV: "update(topLeft, bottomRight)"
    TEV->>Doc: "setPlainText()"
    Note over TEV,Timer: "User types"
    Doc->>Timer: "contentsChanged → start()"
    Timer-->>TEV: "timeout → submit()"
    TEV->>Model: "setData(index, text)"
```

Key methods:

| Method | Role |
|---|---|
| `setCurrentModelIndex(index)` | Binds to a model index; calls `setupEditorForIndex` and `loadFontSettings` |
| `setCurrentModelIndexes(indexes)` | Binds to multiple indexes; shows "Various" placeholder if they differ |
| `updateText()` | Pulls current data from the model into the document |
| `submit()` | Pushes document text back to the model via `setData` |
| `loadFontSettings()` | Reads `settings.textEditor` and applies stylesheet, `QTextBlockFormat`, and cursor width |
| `toggleSpellcheck(v)` | Enables/disables spell checking and triggers rehighlight |
| `setDict(d)` | Swaps the active `Spellchecker` dictionary |

The update timer (`updateTimer`) is a 500 ms single-shot `QTimer`; typing restarts it. `submit()` is also called on `focusOutEvent` and on `Key_Space`. Ctrl+Scroll changes the font size globally across all `textEditView` instances ([manuskript/ui/views/textEditView.py:469-492]()).

The context menu (`createStandardContextMenu`) appends spell correction suggestions and quick-create actions for characters, plot items, and world items based on the selected word.

Sources: [manuskript/ui/views/textEditView.py:26-753]()

---

### `MDEditView`

`MDEditView` ([manuskript/ui/views/MDEditView.py]()) extends `textEditView` with Markdown-specific behavior:

- Forces `_highlighterClass = MarkdownHighlighter`
- Sets `_textFormat = "md"`
- Implements smart `handleCarriageReturn()` for continuing numbered lists, bullet lists, and blockquotes
- Provides inline formatting helpers: `bold()`, `italic()`, `strike()`, `verbatim()`, `blockquote()`, `orderedList()`, `unorderedList()`, `titleATX()`, `titleSetext()`
- Implements typewriter scrolling via `centerCursor()`, connected to `cursorPositionChanged`
- Detects clickable regions (links, images) via `getClickRects()` and opens them on Ctrl+Click
- Implements focus mode: dims text outside the current paragraph, line, or sentence depending on `settings.textEditor["focusMode"]`

### `MDEditCompleter`

`MDEditCompleter` ([manuskript/ui/views/MDEditCompleter.py]()) further extends `MDEditView` by adding an inline reference completer (`completer` widget). It detects `{C:`, `{P:`, `{W:` reference prefixes and pops up a completion list from the relevant models. It also detects and renders reference tags as clickable rectangles (`refRects`) in the editor viewport.

Sources: [manuskript/ui/views/MDEditView.py:20-578](), [manuskript/ui/views/MDEditCompleter.py:14-200]()

---

## Highlighters

All highlighters inherit from `BasicHighlighter` ([manuskript/ui/highlighters/basicHighlighter.py]()), which subclasses `QSyntaxHighlighter`.

**Diagram: Highlighter Class Hierarchy**

```mermaid
classDiagram
    class QSyntaxHighlighter {
        +highlightBlock(text)
    }
    class BasicHighlighter {
        +doHighlightBlock(text)
        +updateColorScheme()
        +spellCheck(text)
        +setDefaultBlockFormat(bf)
        +setMisspelledColor(color)
    }
    class MMDHighlighter {
        +MARKDOWN_REGEX dict
        +doHighlightBlock(text)
    }
    class MarkdownHighlighter {
        +tokenizer MarkdownTokenizer
        +doHighlightBlock(text)
        +unfocusConditions()
        +applyFormattingForToken(token, text)
        +updateColorScheme()
    }

    QSyntaxHighlighter <|-- BasicHighlighter
    BasicHighlighter <|-- MMDHighlighter
    BasicHighlighter <|-- MarkdownHighlighter
```

`BasicHighlighter` handles spell-check underlines using color codes from `_errorColors` (one per LanguageTool issue type), and draws reference link highlights. It reads font and color settings from `settings.textEditor` in `updateColorScheme()`.

`MarkdownHighlighter` uses `MarkdownTokenizer` ([manuskript/ui/highlighters/markdownTokenizer.py]()) to tokenize each block. The tokenizer is a port of GhostWriter's tokenizer; it produces a list of `Token` objects carrying position, length, and type. The highlighter then calls `applyFormattingForToken()` for each token to set character formats for headings, bold, italic, code, links, blockquotes, etc.

Block state is stored in `MarkdownState` enums ([manuskript/ui/highlighters/markdownEnums.py]()); it is used to propagate multi-block constructs (fenced code blocks, blockquotes) across `highlightBlock` calls.

Sources: [manuskript/ui/highlighters/basicHighlighter.py:18-200](), [manuskript/ui/highlighters/markdownHighlighter.py:33-400](), [manuskript/ui/highlighters/markdownTokenizer.py:35-200]()

---

## Custom Views and Delegates

### Cork Board

`corkView` ([manuskript/ui/views/corkView.py]()) is a `QListView` subclass that displays child `outlineItem`s as index cards. It uses `corkDelegate` ([manuskript/ui/views/corkDelegate.py]()) for all painting and editing.

`corkDelegate` supports two visual styles (`settings.corkStyle == "new"` selects `paint_v2`/`updateRects_v2`; the legacy style uses `paint_v1`/`updateRects_v1`). Each card renders:
- A background colored by the `settings.viewSettings["Cork"]["Background"]` mapping
- An icon (colorizable via `colorifyPixmap`)
- A title bar (with optional corner label color)
- A one-line summary (`Outline.summarySentence`) in the `mainLineRect`
- A full summary (`Outline.summaryFull`) in the `mainTextRect`
- A status watermark (rotated 35°) if `Outline.status` is set

Editing is region-hit-tested: clicking in `titleRect`, `mainLineRect`, or `mainTextRect` creates a `QLineEdit` or `QPlainTextEdit` editor targeting the corresponding model column.

Sources: [manuskript/ui/views/corkView.py:12-62](), [manuskript/ui/views/corkDelegate.py:16-600]()

---

### Outline View Delegates

`manuskript/ui/views/outlineDelegates.py` provides delegates for the outline table columns:

| Class | Column | Behavior |
|---|---|---|
| `outlineTitleDelegate` | `Outline.title` | Paints background, icon, text with per-item color from `outlineItemColors()` |
| `outlineCharacterDelegate` | `Outline.POV` | Paints character name+icon; creates `QComboBox` editor grouped by importance |
| `outlineLabelDelegate` | `Outline.label` | Paints label icon+text; creates `QComboBox` editor from `mdlLabels` |
| `outlineStatusDelegate` | `Outline.status` | Paints status text; creates `QComboBox` editor from `mdlStatus` |
| `outlineGoalPercentageDelegate` | `Outline.goalPercentage` | Draws a progress bar using `drawProgress()`, width scaled by nesting level |
| `outlineCompileDelegate` | `Outline.compile` | Suppresses display text |

### Tree View Delegates

`manuskript/ui/views/treeDelegates.py` provides `treeTitleDelegate` for the left-hand outline tree (`treeRedacOutline`). It paints item backgrounds and icon colorization using the same `outlineItemColors()` / `settings.viewSettings["Tree"]` mechanism as the outline delegates, but adapts layout for a `QTreeView` context.

Sources: [manuskript/ui/views/outlineDelegates.py:14-367](), [manuskript/ui/views/treeDelegates.py:15-200]()

---

### `metadataView`

`metadataView` ([manuskript/ui/views/metadataView.py]()) is a panel shown alongside the text editor for text items. It contains `textEditView` instances bound to `Outline.summarySentence`, `Outline.summaryFull`, and `Outline.notes`, plus a `properties` sub-widget and a `revisions` view. It updates via `selectionChanged()`, which accepts either a `QAbstractItemView` or a selection model as sender.

Sources: [manuskript/ui/views/metadataView.py:10-131]()

---

## Styling

`manuskript/ui/style.py` extracts palette colors from `qApp.palette()` at import time and provides a set of stylesheet-generating functions used across the UI:

| Function | Consumer |
|---|---|
| `mainWindowSS()` | `MainWindow` base stylesheet |
| `mainEditorTabSS()` | `tabSplitter` tab bar styling; adapts to `settings.textEditor["background"]` |
| `lineEditSS()` | `metadataView.txtSummarySentence` |
| `transparentSS()` | `metadataView.txtSummaryFull`, `txtNotes` |
| `simpleScrollBarV()` | Scrollbar styling applied to many views |
| `collapsibleGroupBoxButton()` | `collapsibleGroupBox` header |

Named color variables such as `highlight`, `textLight`, `textLighter`, `highlightLight`, and `mid` are used throughout delegate paint code and stylesheet strings.

Sources: [manuskript/ui/style.py:1-250]()

---

## Child Pages

Detailed documentation for each subsystem:

- [5.1 Main Editor](#5.1) — `mainEditor`, `tabSplitter`, `editorWidget` view modes, `metadataView`, `corkView`
- [5.2 Full Screen Editor](#5.2) — `fullScreenEditor`, theme system, status bar, navigation
- [5.3 Text Editing and Markdown Highlighting](#5.3) — `textEditView`, `MDEditView`, `BasicHighlighter`, `MarkdownHighlighter`, `MarkdownTokenizer`, `MDEditCompleter`
- [5.4 Views and Delegates](#5.4) — `corkDelegate`, `outlineTitleDelegate`, `treeTitleDelegate`, goal progress and search result rendering

---

