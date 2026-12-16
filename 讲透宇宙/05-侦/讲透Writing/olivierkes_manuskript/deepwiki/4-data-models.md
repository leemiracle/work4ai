<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 4 Data Models · fetched 2026-11-12 -->

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/enums.py
- manuskript/loadSave.py
- manuskript/load_save/__init__.py
- manuskript/load_save/version_0.py
- manuskript/load_save/version_1.py
- manuskript/models/abstractItem.py
- manuskript/models/abstractModel.py
- manuskript/models/characterModel.py
- manuskript/models/outlineItem.py
- manuskript/models/outlineModel.py
- manuskript/models/persosProxyModel.py
- manuskript/models/plotModel.py
- manuskript/models/plotsProxyModel.py
- manuskript/models/references.py
- manuskript/models/worldModel.py
- manuskript/ui/editors/editorWidget.py
- manuskript/ui/views/characterTreeView.py
- manuskript/ui/views/outlineBasics.py
- manuskript/ui/views/outlineView.py
- manuskript/ui/views/plotDelegate.py
- manuskript/ui/views/plotTreeView.py
- manuskript/ui/views/storylineView.py
- manuskript/ui/views/storylineView_ui.ui
- manuskript/ui/views/treeView.py

</details>



This page describes the Qt model layer of Manuskript: the base classes that all models share, the concrete models that represent each domain of project data, and how they are related. Child pages cover specific models in depth: [Outline Model](#4.1), [Character Model](#4.2), [Plot and World Models](#4.3), and the [References System](#4.4). For how models are persisted to disk, see [Project Persistence](#6).

---

## Overview

Manuskript uses the Qt Model/View architecture throughout. Every major domain of writing data—scenes, characters, plots, world elements—is backed by a Qt model class. The models are held as named attributes on the `MainWindow` instance and are passed to views that display and edit them.

**Model instances on MainWindow:**

| Attribute | Class | Module |
|---|---|---|
| `mw.mdlOutline` | `outlineModel` | `manuskript/models/outlineModel.py` |
| `mw.mdlCharacter` | `characterModel` | `manuskript/models/characterModel.py` |
| `mw.mdlPlots` | `plotModel` | `manuskript/models/plotModel.py` |
| `mw.mdlWorld` | `worldModel` | `manuskript/models/worldModel.py` |
| `mw.mdlFlatData` | `QStandardItemModel` | *(Qt built-in)* |
| `mw.mdlLabels` | `QStandardItemModel` | *(Qt built-in)* |
| `mw.mdlStatus` | `QStandardItemModel` | *(Qt built-in)* |

Sources: [manuskript/models/outlineModel.py:1-33](), [manuskript/models/characterModel.py:1-20](), [manuskript/models/plotModel.py:1-25](), [manuskript/models/worldModel.py:1-20]()

---

## Enum Column Definitions

Every model uses an `IntEnum` from `manuskript/enums.py` to name its column indices. This enum is referenced throughout the model, load/save, and UI code to avoid magic numbers.

**Model-to-Enum mapping:**

| Model | Enum class | Example columns |
|---|---|---|
| `outlineModel` / `outlineItem` | `Outline` | `title=0`, `ID=1`, `POV=5`, `text=10`, `wordCount=11` |
| `characterModel` / `Character` | `Character` | `name=0`, `ID=1`, `importance=2`, `pov=11` |
| `plotModel` | `Plot` | `name=0`, `ID=1`, `importance=2`, `steps=6` |
| `plotModel` subplot rows | `PlotStep` | `name=0`, `ID=1`, `meta=2`, `summary=3` |
| `worldModel` | `World` | `name=0`, `ID=1`, `description=2`, `passion=3`, `conflict=4` |
| `abstractItem` internal | `Abstract` | `title=0`, `ID=1`, `type=2` |

All enums are defined at [manuskript/enums.py:1-85]().

The `Outline` enum is the most extensive, covering 19 fields:

```
title=0, ID=1, type=2, summarySentence=3, summaryFull=4,
POV=5, notes=6, label=7, status=8, compile=9, text=10,
wordCount=11, goal=12, goalPercentage=13, setGoal=14,
textFormat=15, revisions=16, customIcon=17, charCount=18
```

Sources: [manuskript/enums.py:1-85]()

---

## Class Hierarchy

**Model class hierarchy diagram:**

```mermaid
graph TD
    subgraph "Qt Base Classes"
        QAbstractItemModel["QAbstractItemModel"]
        QStandardItemModel["QStandardItemModel"]
        QSortFilterProxyModel["QSortFilterProxyModel"]
    end

    subgraph "manuskript/models/"
        abstractModel["abstractModel\n(abstractModel.py)"]
        searchableModel["searchableModel\n(searchableModel.py)"]
        abstractItem["abstractItem\n(abstractItem.py)"]
        searchableItem["searchableItem\n(searchableItem.py)"]

        outlineModel["outlineModel\n(outlineModel.py)"]
        outlineItem["outlineItem\n(outlineItem.py)"]

        characterModel["characterModel\n(characterModel.py)"]
        Character["Character\n(characterModel.py)"]
        CharacterInfo["CharacterInfo\n(characterModel.py)"]

        plotModel["plotModel\n(plotModel.py)"]
        worldModel["worldModel\n(worldModel.py)"]

        plotsProxyModel["plotsProxyModel\n(plotsProxyModel.py)"]
        persosProxyModel["persosProxyModel\n(persosProxyModel.py)"]
    end

    QAbstractItemModel --> abstractModel
    QAbstractItemModel --> characterModel
    abstractModel --> searchableModel
    abstractModel --> outlineModel
    searchableModel --> outlineModel

    abstractItem --> outlineItem
    searchableItem --> outlineItem
    searchableItem --> Character

    QStandardItemModel --> plotModel
    QStandardItemModel --> worldModel
    searchableModel --> plotModel
    searchableModel --> worldModel

    QSortFilterProxyModel --> plotsProxyModel
    QSortFilterProxyModel --> persosProxyModel

    outlineModel -.->|"rootItem"| outlineItem
    outlineItem -.->|"childItems[]"| outlineItem

    characterModel -.->|"characters[]"| Character
    Character -.->|"infos[]"| CharacterInfo
```

Sources: [manuskript/models/abstractModel.py:33-50](), [manuskript/models/abstractItem.py:19-57](), [manuskript/models/outlineModel.py:8-12](), [manuskript/models/outlineItem.py:29-38](), [manuskript/models/characterModel.py:14-20](), [manuskript/models/plotModel.py:19-23](), [manuskript/models/worldModel.py:17-20](), [manuskript/models/plotsProxyModel.py:15-25]()

---

## Base Classes: `abstractItem` and `abstractModel`

### `abstractItem`

Defined in [manuskript/models/abstractItem.py:19-341](), `abstractItem` is the base for tree node objects. It is not itself a Qt model; it is the data container that models hold.

**Key responsibilities:**

- Stores data in `self._data` — a `dict` keyed by enum values (e.g., `Outline.title`, `Abstract.ID`).
- Manages a `childItems` list for tree structure, with `appendChild`, `insertChild`, `removeChild`, `parent`, `children`, `row`, `level`.
- Tracks `_model` reference so items can trigger `dataChanged` signals via `emitDataChanged`.
- Maintains `_lastPath` for use by the load/save layer to detect renames.
- Manages unique IDs: `getUniqueID`, `checkIDs`, `listAllIDs` delegate to the model's `requestNewID`.
- Serializes to/from XML via `toXML` / `setFromXML`, using `lxml.etree`. Subclasses can override `toXMLProcessItem` and `setFromXMLProcessMore`.
- Defines `XMLExclude` and `XMLForce` class attributes (lists of enum values) to control XML serialization.

The `enum` class attribute (default `enums.Abstract`) determines which columns are valid. Subclasses replace this with a richer enum.

### `abstractModel`

Defined in [manuskript/models/abstractModel.py:33-500](), `abstractModel` extends `QAbstractItemModel` and implements the Qt model interface using an `abstractItem` tree.

**Key responsibilities:**

- Translates between `QModelIndex` and `abstractItem` references via `index`, `parent`, `rowCount`, `columnCount`, `data`, `setData`, `indexFromItem`, `getItemByID`, `getIndexByID`.
- Manages a `nextAvailableID` counter; `requestNewID` returns a unique string ID and increments the counter. `updateAvailableIDs` advances the counter when loading existing IDs from disk.
- Implements drag-and-drop via `mimeData` / `dropMimeData` using `application/xml` MIME encoding of XML-serialized `outlineItem` subtrees. Includes a `canDropMimeData` guard that prevents dropping an item into its own descendant.
- Provides `findItemsContaining` for full-text search across the tree.
- Provides `appendItem`, `insertItem`, `removeIndex`, `removeIndexes` for programmatic modification that emits correct Qt signals.
- Saves and loads the entire tree as XML via `saveToXML` / `loadFromXML`.

Sources: [manuskript/models/abstractItem.py:19-341](), [manuskript/models/abstractModel.py:33-500]()

---

## `outlineModel` and `outlineItem`

### `outlineItem`

Defined in [manuskript/models/outlineItem.py:29-560](), `outlineItem` extends `abstractItem` with outline-specific logic. Each item is either a **folder** (type `"folder"`) or a **text** scene (type `"md"`).

**Notable additions over `abstractItem`:**

| Method/Property | Purpose |
|---|---|
| `isFolder()` / `isText()` | Type checks |
| `text()` | Returns `Outline.text` data |
| `compile()` | Whether this item should be included in export; inherits from parent if unset |
| `POV()`, `status()`, `label()`, `customIcon()` | Field accessors using `Outline` enum |
| `wordCount()`, `charCount()` | Cached counts, recomputed by `updateWordCount()` |
| `updateWordCount()` | Propagates word/char counts up the tree to parent folders |
| `split()`, `splitAt()` | Splits a text item at a mark or cursor position |
| `mergeWith(items)` | Merges multiple text items together |
| `findItemsByPOV(POV)` | Recursively finds items whose `Outline.POV` matches a character ID |
| `findItemsContaining(text, columns)` | Recursively searches for text in given columns |
| `appendRevision()`, `addRevision()`, `cleanRevisions()` | Manages time-stamped revision history |

The `setData` override handles special cases: setting `Outline.text` triggers a word count recompute and appends a revision snapshot; setting `Outline.compile` propagates down children recursively.

### `outlineModel`

Defined in [manuskript/models/outlineModel.py:8-33](), `outlineModel` extends both `abstractModel` and `searchableModel`. Its constructor creates the root sentinel: `self.rootItem = outlineItem(model=self, title="Root", ID="0")`.

Additional methods:
- `findItemsByPOV(POV)` — delegates to `rootItem.findItemsByPOV`.
- `searchableItems()` — returns a flat list of all non-root items for the search system.

Sources: [manuskript/models/outlineItem.py:29-560](), [manuskript/models/outlineModel.py:8-33]()

---

## `characterModel`, `Character`, and `CharacterInfo`

### Data structure

`characterModel` (defined in [manuskript/models/characterModel.py:14-252]()) extends `QAbstractItemModel` directly (not `abstractModel`). It stores characters in a flat `self.characters` list of `Character` objects. Each `Character` has an `infos` list of `CharacterInfo` objects.

The model presents a **two-level tree**:
- **Top-level rows**: one row per `Character`, with columns mapped to the `Character` enum (name, ID, importance, etc.).
- **Child rows**: one row per `CharacterInfo` entry, each with two columns: `description` and `value`.

**`Character` class** ([manuskript/models/characterModel.py:258-394]()): stores its data in `self._data` (a dict keyed by `Character` enum int values). Key fields: `C.name`, `C.ID`, `C.importance`, `C.pov`. The `icon` attribute is a `QIcon` with a colored 32×32 pixmap.

**`CharacterInfo` class** ([manuskript/models/characterModel.py:396-401]()): a plain data container with `description`, `value`, and a back-reference `character`.

### Key methods

| Method | Purpose |
|---|---|
| `addCharacter(importance, name)` | Creates a `Character`, appends to `self.characters`, emits `rowsInserted` |
| `removeCharacter(ID)` | Finds by ID, emits `rowsRemoved` |
| `getCharacterByID(ID)` | Linear scan of `self.characters` |
| `getCharactersByImportance()` | Returns `[[main], [secondary], [minor]]` buckets |
| `addCharacterInfo(ID)` / `removeCharacterInfo(ID)` | Mutate the `infos` list on a `Character` |

Sources: [manuskript/models/characterModel.py:14-401]()

---

## `plotModel` and `worldModel`

Both models extend `QStandardItemModel` rather than `abstractModel`, using Qt's built-in item storage.

### `plotModel`

Defined in [manuskript/models/plotModel.py:19-350](), `plotModel` has one row per plot, with columns per the `Plot` enum. Subplots (resolution steps) are stored as child rows under column `Plot.steps`, with columns per the `PlotStep` enum.

**Key methods:**

| Method | Purpose |
|---|---|
| `addPlot(name)` | Appends a new row with default `QStandardItem` values |
| `removePlot(index)` | Calls `takeRow` |
| `addSubPlot()` | Appends a child row under `Plot.steps` of the current plot |
| `getPlotsByImportance()` | Returns `[[main IDs], [secondary IDs], [minor IDs]]` |
| `getPlotNameByID(ID)` | Linear scan by `Plot.ID` column |
| `getIndexFromID(ID)` | Returns `QModelIndex` for a given ID string |
| `getSubPlotsByID(ID)` | Returns list of `(ID, name, summary)` tuples for steps |

### `worldModel`

Defined in [manuskript/models/worldModel.py:17-500](), `worldModel` extends `QStandardItemModel` with a variable-depth tree. Each row has columns per the `World` enum: `name`, `ID`, `description`, `passion`, `conflict`.

**Key methods:**

| Method | Purpose |
|---|---|
| `addItem(title, parent)` | Appends a new row to the selected or specified parent |
| `removeItem()` | Removes selected rows |
| `itemByID(ID)` | Recursive descent to find an item by ID |
| `indexByID(ID)` | `indexFromItem(itemByID(ID))` |
| `listAll()` | Returns `[(name, ID, path), ...]` for all items |
| `path(item)` | Returns `"ancestor > ... > parent"` string |
| `dataSets()` | Returns template structures for guided world-building |

`worldModel` also provides `mimeData` / `dropMimeData` using a custom MIME type `application/x.manuskript.worldmodel` for internal drag-and-drop.

Sources: [manuskript/models/plotModel.py:19-350](), [manuskript/models/worldModel.py:17-500]()

---

## Proxy Models

Two proxy models add category-header rows to flat model data for display in the UI.

**`plotsProxyModel`** ([manuskript/models/plotsProxyModel.py:15-180]()) wraps `plotModel`. It inserts three category `QStandardItem` headers (`"Main"`, `"Secondary"`, `"Minors"`) into the row map. When `Plot.importance` changes, `mapModel()` rebuilds `self._map`, a list that interleaves category items with integer row indices from the source model. `mapToSource` / `mapFromSource` translate indices through this map.

**`persosProxyModel`** ([manuskript/models/persosProxyModel.py:8-150]()) applies the same pattern to an older character model. It uses `Perso.importance` for sorting into the same three categories.

Sources: [manuskript/models/plotsProxyModel.py:15-180](), [manuskript/models/persosProxyModel.py:8-150]()

---

## Data Flow: Models to Views and Persistence

**Data flow diagram:**

```mermaid
graph LR
    subgraph "manuskript/enums.py"
        OutlineEnum["Outline enum"]
        CharacterEnum["Character enum"]
        PlotEnum["Plot enum"]
        WorldEnum["World enum"]
    end

    subgraph "manuskript/models/"
        abstractItem["abstractItem\n_data dict"]
        abstractModel["abstractModel\nQAbstractItemModel"]
        outlineItem["outlineItem"]
        outlineModel["outlineModel\nrootItem: outlineItem"]
        charModel["characterModel\ncharacters: list"]
        Character["Character\n_data dict"]
        plotModel["plotModel\nQStandardItemModel"]
        worldModel["worldModel\nQStandardItemModel"]
    end

    subgraph "manuskript/ui/views/"
        treeView["treeView\n(outlineBasics)"]
        outlineView["outlineView\n(outlineBasics)"]
        characterTreeView["characterTreeView"]
        plotTreeView["plotTreeView"]
        editorWidget["editorWidget"]
    end

    subgraph "manuskript/load_save/"
        version1["version_1.py\nsaveProject / loadProject"]
    end

    OutlineEnum -->|"column keys"| outlineItem
    CharacterEnum -->|"column keys"| Character
    PlotEnum -->|"column keys"| plotModel
    WorldEnum -->|"column keys"| worldModel

    abstractItem -->|"extends"| outlineItem
    abstractModel -->|"rootItem"| outlineModel
    outlineModel -->|"tree of"| outlineItem
    charModel -->|"list of"| Character

    outlineModel -->|"setModel()"| treeView
    outlineModel -->|"setModel()"| outlineView
    outlineModel -->|"setCurrentModelIndex()"| editorWidget
    charModel -->|"setCharactersModel()"| characterTreeView
    plotModel -->|"setPlotModel()"| plotTreeView

    outlineModel <-->|"saveToXML / loadFromXML\noutlineToMMD / outlineFromMMD"| version1
    charModel <-->|"characterMap\naddCharacter / setData"| version1
    plotModel <-->|"addPlotItem / loadPlots"| version1
    worldModel <-->|"addWorldItem / loadWorld"| version1
```

Sources: [manuskript/models/abstractModel.py:33-60](), [manuskript/models/abstractItem.py:30-57](), [manuskript/load_save/version_1.py:99-940](), [manuskript/ui/views/treeView.py:14-32](), [manuskript/ui/views/outlineView.py:14-55](), [manuskript/ui/views/characterTreeView.py:13-40](), [manuskript/ui/views/plotTreeView.py:14-44]()

---

## ID Management

All models share a convention of **string integer IDs** that uniquely identify items within their model.

- `abstractModel.requestNewID()` returns `str(self.nextAvailableID)` and increments the counter ([manuskript/models/abstractModel.py:56-59]()).
- `abstractModel.updateAvailableIDs(addedID)` advances `nextAvailableID` past any ID loaded from disk ([manuskript/models/abstractModel.py:62-64]()).
- After loading, `rootItem.checkIDs()` verifies uniqueness and repairs any duplicates or missing IDs ([manuskript/models/abstractItem.py:218-243]()).
- `characterModel` uses its own `Character.assignUniqueID()` method that scans `self._model.characters` directly ([manuskript/models/characterModel.py:342-352]()).
- `plotModel` and `worldModel` each have a `getUniqueID()` method that scans existing IDs in the model ([manuskript/models/plotModel.py:119-132](), [manuskript/models/worldModel.py:146-163]()).

---

## Cross-Model References

The `references` module ([manuskript/models/references.py:1-670]()) provides the glue that links across model boundaries. References are compact strings of the form `{T:42:}`, `{C:5:}`, `{P:3:}`, `{W:7:}`, where the letter identifies the target model and the number is the entity ID. The module provides:

- `textReference(ID)`, `characterReference(ID)`, `plotReference(ID)`, `worldReference(ID)` — construct reference strings.
- `infos(ref)` — resolves a reference string to an HTML summary panel by querying the appropriate model via `mainWindow()`.
- `tooltip(ref)` — shorter HTML tooltip.
- `findReferencesTo(ref)` — searches `Outline.notes` fields for back-references.

See [References System](#4.4) for full documentation.

Sources: [manuskript/models/references.py:1-100]()

---

