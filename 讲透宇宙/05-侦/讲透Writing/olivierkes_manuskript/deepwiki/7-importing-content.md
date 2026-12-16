<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 7 Importing Content · fetched 2026-11-12 -->

# Importing Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/importer/__init__.py
- manuskript/importer/abstractImporter.py
- manuskript/importer/folderImporter.py
- manuskript/importer/markdownImporter.py
- manuskript/importer/opmlImporter.py
- manuskript/importer/pandocImporters.py
- manuskript/ui/importers/generalSettings.py
- manuskript/ui/importers/generalSettings_ui.py
- manuskript/ui/importers/generalSettings_ui.ui
- manuskript/ui/importers/importer.py

</details>



This page covers the import subsystem: the dialog UI, the abstract importer interface, all concrete importer implementations, and the general settings that apply across all formats. For information about exporting content, see [Exporting Content](#8).

---

## Overview

The import system lets a user bring external documents into a Manuskript project as `outlineItem` nodes in the outline model. The flow is:

1. The user opens the `importerDialog`, selects a format, and picks a file or folder.
2. A format-specific `abstractImporter` subclass parses the source and builds a tree of `outlineItem` objects.
3. The `generalSettings` widget applies post-processing transformations (folder wrapping, title trimming, scene splitting).
4. The result is inserted into `outlineModel` — either for preview or as a real import.

**Import subsystem entry point:** `manuskript/importer/__init__.py` registers all available importers in the `importers` list, which `importerDialog` consumes directly.

Sources: [manuskript/importer/__init__.py:1-28](), [manuskript/ui/importers/importer.py:1-30]()

---

## Registered Importers

The global `importers` list in `manuskript/importer/__init__.py` defines the order in which formats appear in the dialog.

| Importer Class | Engine | Format | File Filter |
|---|---|---|---|
| `markdownImporter` | Internal | Markdown | `*.md *.txt *` |
| `folderImporter` | Internal | Folder | `<<folder>>` |
| `opmlImporter` | Internal | OPML | `*.opml *.xml` |
| `mindMapImporter` | Internal | Mind Map | — |
| `markdownPandocImporter` | Pandoc | Markdown | `*.md *.txt *` |
| `odtPandocImporter` | Pandoc | ODT | `*.odt` |
| `ePubPandocImporter` | Pandoc | ePub | `*.epub` |
| `docXPandocImporter` | Pandoc | DocX | `*.docx` |
| `HTMLPandocImporter` | Pandoc | HTML | `*.htm *.html` |
| `rstPandocImporter` | Pandoc | reStructuredText | `*.rst` |
| `LaTeXPandocImporter` | Pandoc | LaTeX | `*.tex` |
| `OPMLPandocImporter` | Pandoc | OPML (via Pandoc) | `*.opml *.xml` |

Sources: [manuskript/importer/__init__.py:1-28]()

---

## Architecture

**Class hierarchy and data flow**

```mermaid
graph TD
    subgraph "UI Layer"
        importerDialog["importerDialog\n(manuskript/ui/importers/importer.py)"]
        generalSettings["generalSettings\n(manuskript/ui/importers/generalSettings.py)"]
    end

    subgraph "Importer Base"
        abstractImporter["abstractImporter\n(manuskript/importer/abstractImporter.py)"]
    end

    subgraph "Internal Importers"
        markdownImporter["markdownImporter"]
        folderImporter["folderImporter"]
        opmlImporter["opmlImporter"]
    end

    subgraph "Pandoc Importers"
        pandocImporter["pandocImporter\n(base)"]
        markdownPandocImporter["markdownPandocImporter"]
        ePubPandocImporter["ePubPandocImporter"]
        docXPandocImporter["docXPandocImporter"]
        odtPandocImporter["odtPandocImporter"]
        rstPandocImporter["rstPandocImporter"]
        HTMLPandocImporter["HTMLPandocImporter"]
        LaTeXPandocImporter["LaTeXPandocImporter"]
        OPMLPandocImporter["OPMLPandocImporter"]
    end

    subgraph "Output"
        outlineItem["outlineItem\n(manuskript/models)"]
        outlineModel["outlineModel\n(manuskript/models)"]
    end

    importerDialog --> generalSettings
    importerDialog --> abstractImporter
    abstractImporter --> markdownImporter
    abstractImporter --> folderImporter
    abstractImporter --> opmlImporter
    abstractImporter --> pandocImporter
    pandocImporter --> markdownPandocImporter
    pandocImporter --> ePubPandocImporter
    pandocImporter --> docXPandocImporter
    pandocImporter --> odtPandocImporter
    pandocImporter --> rstPandocImporter
    pandocImporter --> HTMLPandocImporter
    pandocImporter --> LaTeXPandocImporter
    pandocImporter --> OPMLPandocImporter
    markdownImporter --> outlineItem
    folderImporter --> outlineItem
    opmlImporter --> outlineItem
    pandocImporter --> opmlImporter
    pandocImporter --> markdownImporter
    outlineItem --> outlineModel
```

Sources: [manuskript/importer/__init__.py:1-28](), [manuskript/importer/abstractImporter.py:14-43](), [manuskript/importer/pandocImporters.py:13-50]()

---

## `importerDialog`

**File:** `manuskript/ui/importers/importer.py`  
**Class:** `importerDialog(QWidget, Ui_importer)`

The dialog is the top-level UI for the import workflow. It is opened from the main window and contains:

- A combo box (`cmbImporters`) listing all registered formats, grouped by engine.
- A file/folder selector that changes its behavior (`QFileDialog.getExistingDirectory` vs `getOpenFileName`) depending on whether `fileFormat == "<<folder>>"`.
- A `grpSettings` area that hosts the `generalSettings` widget plus format-specific additions provided by the active importer.
- A preview panel (`grpPreview`) with a `tree` view and an `editor` for inspecting imported items before committing.
- **Preview** and **Import** buttons.

### Format Combo Box Population

[manuskript/ui/importers/importer.py:66-98]()

Importers in `importer.importers` are iterated. A header row is inserted whenever `f.engine` changes. If an importer's `isValid()` returns `False`, its item is disabled (`Qt.NoItemFlags`). If `pandocExporter().isValid()` returns `False`, a warning entry with a link to the Pandoc install page is appended.

### Import Flow

**Import sequence diagram**

```mermaid
sequenceDiagram
    actor User
    participant importerDialog
    participant generalSettings
    participant "abstractImporter subclass" as F
    participant outlineModel

    User->>importerDialog: "selects format"
    importerDialog->>importerDialog: "updateSettings() — instantiates generalSettings + F.settingsWidget()"
    User->>importerDialog: "selectFile() / folder chosen"
    importerDialog->>importerDialog: "setFileName(fileName)"
    User->>importerDialog: "btnPreview clicked"
    importerDialog->>outlineModel: "clone current mdlOutline (previewModel)"
    importerDialog->>importerDialog: "startImport(previewModel)"
    importerDialog->>generalSettings: "importUnderID() → parentItem"
    importerDialog->>generalSettings: "importInTopLevelFolder()"
    importerDialog->>F: "startImport(filePath, parentItem, settingsWidget)"
    F-->>importerDialog: "list of outlineItems"
    importerDialog->>importerDialog: "doTransformations(items)"
    importerDialog->>importerDialog: "render tree in preview panel"
    User->>importerDialog: "btnImport clicked"
    importerDialog->>importerDialog: "startImport(mw.mdlOutline)"
    importerDialog->>outlineModel: "layoutChanged.emit()"
    importerDialog->>User: "statusMessage('Import complete!')"
```

Sources: [manuskript/ui/importers/importer.py:116-322]()

### `startImport` and `doTransformations`

[manuskript/ui/importers/importer.py:266-322]()

`startImport(outlineModel)` is called by both `preview()` and `doImport()`:

1. Reads the target parent item from `generalSettings.importUnderID()`.
2. Optionally creates a top-level folder `outlineItem` from the filename.
3. Delegates to the concrete importer's `startImport(filePath, parentItem, settingsWidget)`.
4. Calls `doTransformations(items)`.

`doTransformations` applies two post-processing steps controlled by `generalSettings`:

| Option | Effect |
|---|---|
| `trimLongTitles()` | Truncates any title longer than 32 characters |
| `splitScenes()` | Calls `outlineItem.split(marker)` on each imported item |

---

## `generalSettings`

**File:** `manuskript/ui/importers/generalSettings.py`  
**Class:** `generalSettings(QWidget, Ui_generalSettings)`

This widget is always instantiated and passed to each format's `settingsWidget(widget)` method, which may augment it with format-specific controls.

| Setting | Widget | Method | Description |
|---|---|---|---|
| Import under | `chkGeneralParent` + `treeGeneralParent` | `importUnderID()` | Select a folder in the existing outline as the destination parent. Uses a `QSortFilterProxyModel` filtering on `Outline.type == "folder"`. |
| Top-level folder | `chkGeneralTopLevel` | `importInTopLevelFolder()` | Wraps all imported items in a new folder named after the source file. |
| Split scenes at | `chkGeneralSplitScenes` + `txtGeneralSplitScenes` | `splitScenes()` | Splits imported text items at a given delimiter (default `\n---\n`). |
| Trim long titles | `chkGeneralTrimTitles` | `trimLongTitles()` | Caps all titles at 32 characters. |

`importUnderID()` returns `"0"` (the root) when no parent is selected.

Sources: [manuskript/ui/importers/generalSettings.py:16-91](), [manuskript/ui/importers/generalSettings_ui.py:11-68]()

---

## `abstractImporter`

**File:** `manuskript/importer/abstractImporter.py`  
**Class:** `abstractImporter`

The base class that every concrete importer extends.

### Class Attributes

| Attribute | Purpose |
|---|---|
| `name` | Display name shown in the combo box |
| `description` | Optional description string |
| `fileFormat` | Qt file dialog filter string, or `"<<folder>>"` for directory import |
| `icon` | XDG icon name |
| `engine` | Group header label (`"Internal"` or `"Pandoc"`) |

### Interface Methods

| Method | Signature | Notes |
|---|---|---|
| `startImport` | `(filePath, parentItem, settingsWidget) → [outlineItem]` | Must be overridden. Returns a flat list of all created `outlineItem` nodes. |
| `isValid` | `classmethod → bool` | Returns `False` by default. Internal importers override to return `True`; Pandoc importers check `pandocExporter().isValid()`. |
| `settingsWidget` | `(widget: generalSettings) → generalSettings` | Optional. Augments the settings widget with format-specific controls. |

### Settings Infrastructure

`abstractImporter` bundles its own lightweight settings system for format-specific options. Settings are declared with `addSetting(name, type, label, ...)` and retrieved via `getSetting(name).value()`.

Supported setting types:

| Type string | Widget | `value()` return type |
|---|---|---|
| `"checkbox"` | `QCheckBox` | `bool` |
| `"number"` | `QSpinBox` | `int` |
| `"combo"` | `QComboBox` | `str` |
| `"text"` | `QLineEdit` | `str` |
| `"label"` | `QLabel` | — (display only) |

`addGroup(parent, title)` and `addPage(widget, title)` are convenience helpers for organizing settings inside the `generalSettings.toolBox`.

Sources: [manuskript/importer/abstractImporter.py:14-210]()

---

## Concrete Importers

### `markdownImporter`

**File:** `manuskript/importer/markdownImporter.py`

Parses a Markdown file into a hierarchy of `outlineItem` nodes based on ATX-style (`#`) and setext-style (`===`/`---`) headers.

**Algorithm:**

1. Reads the file (or accepts a `fromString` argument for in-memory use).
2. Iterates line by line. When a header is detected, saves any pending text content as a child `outlineItem`, then creates a new `outlineItem` for the header.
3. Tracks nesting with a `__miLevel` attribute set on each item; walks back up the parent chain when a header's depth is not deeper than the current parent's depth.
4. Post-processes: any folder item with exactly one text child is collapsed into a single text `outlineItem`.

**Limitation:** OPML-level structural constraints (no skipping hierarchy levels) are imposed on Markdown, which can have arbitrary header depth jumps. The importer handles this gracefully by re-parenting.

Format-specific settings added to `generalSettings`:

- An informational label only; no additional controls.

Sources: [manuskript/importer/markdownImporter.py:13-189]()

---

### `folderImporter`

**File:** `manuskript/importer/folderImporter.py`

Walks a directory tree using `os.walk` and mirrors it into `outlineItem` nodes. Subdirectories become folder items; supported text files become text (`"md"` type) items.

**Format-specific settings:**

| Setting name | Type | Default | Description |
|---|---|---|---|
| `ext` | text | `*.txt, *.md` | Comma-separated list of file extensions to include |
| `sortItems` | checkbox | `True` | Sort entries alphabetically within each directory |
| `separateFolderFiles` | checkbox | `True` | List all subdirectories before files (vs. interleaved) |

Files that raise `UnicodeDecodeError` on open (i.e., binary files) are silently skipped.

Sources: [manuskript/importer/folderImporter.py:13-124]()

---

### `opmlImporter`

**File:** `manuskript/importer/opmlImporter.py`

Parses OPML XML using `lxml.etree`. The OPML `<body>` element's `<outline>` children are recursively converted to `outlineItem` nodes.

**Mapping:**

| OPML attribute | `outlineItem` field |
|---|---|
| `text` | title |
| `_note` | `Outline.text` (body content, leaf nodes only) |
| Child `<outline>` elements | Child `outlineItem` nodes (folder type) |

A node becomes a text item (`Outline.type = 'md'`) only when it has no child `<outline>` elements. Nodes with children become folders.

The importer accepts either a file path or a raw string (`fromString`) to support being called by `pandocImporter` with in-memory output.

Sources: [manuskript/importer/opmlImporter.py:12-126]()

---

### Pandoc Importers

**File:** `manuskript/importer/pandocImporters.py`  
**Base class:** `pandocImporter(abstractImporter)`

All Pandoc-based importers share a single `startImport` method in `pandocImporter`. They set `engine = "Pandoc"` and are only enabled when `pandocExporter().isValid()` returns `True`.

**How it works:**

1. Reads `formatTo` (user-selectable: `"markdown"` or `"opml"`) and `wrap` settings.
2. Invokes `pandocExporter().run(args)` with `--from=<formatFrom>` and `--to=<formatTo>`.
3. Pipes the result to either `opmlImporter.startImport(..., fromString=r)` or `markdownImporter.startImport(..., fromString=r)`.

The `settingsWidget` for Pandoc importers appends both `markdownImporter` and `opmlImporter` settings sections, since either may be used depending on the `formatTo` selection.

**Concrete subclasses — `formatFrom` mapping:**

| Class | `formatFrom` |
|---|---|
| `markdownPandocImporter` | `"markdown"` |
| `ePubPandocImporter` | `"epub"` |
| `docXPandocImporter` | `"docx"` |
| `odtPandocImporter` | `"odt"` |
| `rstPandocImporter` | `"rst"` |
| `HTMLPandocImporter` | `"html"` |
| `LaTeXPandocImporter` | `"latex"` |
| `OPMLPandocImporter` | `"opml"` |

**Pandoc import pipeline:**

```mermaid
flowchart LR
    source["Source File\n(epub, docx, odt, etc.)"]
    pandocRun["pandocExporter.run(args)\n--from=formatFrom\n--to=markdown or opml"]
    branch{"formatTo\nsetting"}
    mdImport["markdownImporter.startImport\n(fromString=r)"]
    opmlImport["opmlImporter.startImport\n(fromString=r)"]
    items["outlineItem list"]

    source --> pandocRun
    pandocRun --> branch
    branch -->|"markdown"| mdImport
    branch -->|"opml"| opmlImport
    mdImport --> items
    opmlImport --> items
```

Sources: [manuskript/importer/pandocImporters.py:13-161]()

---

## Mapping to `outlineItem`

All importers return a flat `list` of every `outlineItem` they create (including intermediate folder nodes). Nodes are linked into the tree via `parent=` constructor arguments — the list itself is used only for post-processing by `doTransformations`. Insertion into `outlineModel` happens implicitly because each `outlineItem` is constructed with a `parent` reference that attaches it to the tree.

**How item type is determined during import:**

| Condition | `Outline.type` set to |
|---|---|
| Node has child items | `"folder"` (default) |
| Node is a leaf (Markdown/OPML) | `"md"` |
| File item from `folderImporter` | `"md"` |

For previewing, `importerDialog.preview()` clones the current `outlineModel` via `saveToXML`/`loadFromXML` and inserts the imported items into the clone. This ensures the real project is unaffected until the user clicks **Import**.

Sources: [manuskript/ui/importers/importer.py:227-265](), [manuskript/importer/markdownImporter.py:80-90](), [manuskript/importer/opmlImporter.py:74-98](), [manuskript/importer/folderImporter.py:45-61]()

---

