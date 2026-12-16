<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 6 Project Persistence · fetched 2026-11-12 -->

# Project Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/loadSave.py
- manuskript/load_save/__init__.py
- manuskript/load_save/version_0.py
- manuskript/load_save/version_1.py
- manuskript/models/characterModel.py
- manuskript/ui/views/characterTreeView.py

</details>



This page covers how Manuskript projects are saved to and loaded from disk. It describes the `loadSave.py` version dispatcher, the version detection algorithm, the version 1 on-disk folder format (the current standard), and the legacy version 0 zip format.

For information about the data models that persistence populates (e.g., `outlineModel`, `characterModel`), see [Data Models](#4). For settings that are serialized as part of a project, see [Settings and Configuration](#3.3).

---

## Architecture Overview

The persistence layer is split into three modules:

| Module | Role |
|---|---|
| `manuskript/loadSave.py` | Public entry point; dispatches to the correct version handler |
| `manuskript/load_save/version_1.py` | Current folder-based (or zip-based) format |
| `manuskript/load_save/version_0.py` | Legacy zip-only format for backward compatibility |

**Dispatch and version detection diagram:**

```mermaid
flowchart TD
    caller["Caller\n(MainWindow / tests)"]
    dispatcher["loadSave.py\nsaveProject() / loadProject()"]
    v0["version_0.py\nsaveProject() / loadProject()"]
    v1["version_1.py\nsaveProject() / loadProject()"]
    disk[("Disk\n.msk file + folder\nor .msk zip")]

    caller --> dispatcher
    dispatcher -->|"version == 0"| v0
    dispatcher -->|"version >= 1 (default)"| v1
    v0 --> disk
    v1 --> disk
```

Sources: [manuskript/loadSave.py:1-90]()

---

## Version Dispatcher (`loadSave.py`)

`loadSave.py` exposes three public functions:

| Function | Signature | Description |
|---|---|---|
| `saveProject` | `saveProject(version=None)` | Delegates to `v0.saveProject()` if `version == 0`, otherwise to `v1.saveProject()` |
| `loadProject` | `loadProject(project)` | Runs version detection, then delegates to the appropriate loader |
| `clearSaveCache` | `clearSaveCache()` | Resets `v1.cache` to `{}` — used before loading a new project |

### Version Detection Logic

`loadProject` inspects the `.msk` file to determine the format version before delegating:

```mermaid
flowchart TD
    start["loadProject(project)"]
    iszip{"Is the file\na valid zip?"}
    hasVERSION{"zip contains\n'VERSION'?"}
    hasMANUSKRIPT{"zip contains\n'MANUSKRIPT'?"}
    readplain["Read plain-text\n.msk file content"]
    isdigit{"content.isdigit()?"}
    v0call["v0.loadProject(project)"]
    v1call["v1.loadProject(project, zip=isZip)"]
    error["Append error,\nreturn errors"]

    start --> iszip
    iszip -->|"Yes"| hasVERSION
    iszip -->|"No"| readplain
    hasVERSION -->|"Yes — read int"| decide
    hasVERSION -->|"No"| hasMANUSKRIPT
    hasMANUSKRIPT -->|"Yes — read int"| decide
    hasMANUSKRIPT -->|"No (oldest zip)"| v0call
    readplain --> isdigit
    isdigit -->|"Yes — parse int"| decide
    isdigit -->|"No"| error
    decide{"version == 0?"}
    decide -->|"Yes"| v0call
    decide -->|"No"| v1call
```

Sources: [manuskript/loadSave.py:30-89]()

The `MANUSKRIPT` marker (replacing the older `VERSION` marker) is the canonical indicator for version 1+ projects. Plain, non-zip `.msk` files simply contain the format version number as a string (e.g., `"1"`).

---

## Version 1 Format (Current)

Version 1 is the primary save format. It stores a project either as a **directory of plain-text files** (default, enables version control and third-party editing) or as a **single zip archive** (portable, enabled by `settings.saveToZip`).

### On-Disk Structure

For a project file at `~/projects/mynovel.msk`, the associated data lives in `~/projects/mynovel/`:

```
mynovel.msk                  ← plain text file containing "1" (format version)
mynovel/
  MANUSKRIPT                 ← marker, content: "1"
  infos.txt                  ← MMD headers: Title, Subtitle, Author, etc.
  summary.txt                ← MMD headers: Situation, Sentence, Paragraph, Page, Full
  labels.txt                 ← one label per line, optional hex color suffix
  status.txt                 ← one status value per line
  settings.txt               ← JSON-serialized project settings (protocol=0)
  plots.xml                  ← XML tree of plot items and resolution steps
  world.opml                 ← OPML XML tree of world elements
  revisions.xml              ← (optional) XML of all outline item revisions
  characters/
    {ID}-{slugName}.txt      ← one MMD file per character (e.g., "0-Arthur_Dent.txt")
  outline/
    0-Chapter_One/           ← folder item → subfolder named {row}-{slugTitle}
      folder.txt             ← MMD metadata for the folder item
      0-Scene_One.md         ← text item → MMD file
      1-Scene_Two.md
    1-Epilogue.md
```

Sources: [manuskript/load_save/version_1.py:99-445](), [manuskript/load_save/version_1.py:588-636]()

### MMD Header Format

Most plain-text files use a MultiMarkdown-style header block parsed by `parseMMDFile`. Key rules:

- Each header line: `Key:          Value`
- Multi-line values are indented by `tabLength + 1` spaces on continuation lines
- A blank line separates headers from the body text
- Colons in key names are escaped as `_.._`

The `formatMetaData` function [manuskript/load_save/version_1.py:61-78]() produces this format. The `parseMMDFile` function [manuskript/load_save/version_1.py:1078-]() parses it back, returning either a list of `(description, value)` tuples or an `OrderedDict`.

---

### File-by-File Format Reference

| File | Format | Key Fields |
|---|---|---|
| `MANUSKRIPT` | Plain text | Integer version number |
| `infos.txt` | MMD headers | `Title`, `Subtitle`, `Serie`, `Volume`, `Genre`, `License`, `Author`, `Email` |
| `summary.txt` | MMD headers | `Situation`, `Sentence`, `Paragraph`, `Page`, `Full` |
| `labels.txt` | Line-delimited | `LabelName:   #rrggbb` |
| `status.txt` | Line-delimited | `StatusName` |
| `settings.txt` | JSON (pickle protocol 0) | All `settings` module fields |
| `characters/{id}-{slug}.txt` | MMD headers | Fields from `characterMap`, then `Color`, then custom infos |
| `outline/**/*.md` | MMD headers + body | `Outline` enum fields in header; scene text in body |
| `outline/**/folder.txt` | MMD headers | `Outline` enum fields for folder metadata |
| `plots.xml` | XML (`<root><plot>`) | `Plot` enum attributes; `<step>` children for `PlotStep` |
| `world.opml` | OPML XML | `World` enum attributes as XML attributes |
| `revisions.xml` | XML | `<outlineItem ID="..."><revision timestamp="..." text="..."/>` |

Sources: [manuskript/load_save/version_1.py:130-303]()

---

### Save Process (`v1.saveProject`)

`saveProject` builds two lists — `files` (path → content pairs to write) and `moves` (old path → new path for renames) — then writes them all at once.

**Save pipeline diagram:**

```mermaid
flowchart LR
    subgraph "Data Sources (MainWindow)"
        mdlFlatData["mw.mdlFlatData\n(infos + summary)"]
        mdlStatus["mw.mdlStatus"]
        mdlLabels["mw.mdlLabels"]
        mdlCharacter["mw.mdlCharacter"]
        mdlOutline["mw.mdlOutline"]
        mdlWorld["mw.mdlWorld"]
        mdlPlots["mw.mdlPlots"]
        settingsmod["settings module"]
    end

    subgraph "Serializers"
        formatMetaData["formatMetaData()"]
        outlineToMMD["outlineToMMD()"]
        exportOutlineItem["exportOutlineItem()"]
        addWorldItem["addWorldItem()"]
        addPlotItem["addPlotItem()"]
        settingssave["settings.save(protocol=0)"]
    end

    subgraph "Output Files"
        infostxt["infos.txt"]
        summarytxt["summary.txt"]
        statustxt["status.txt"]
        labelstxt["labels.txt"]
        chartxt["characters/{id}-{slug}.txt"]
        outlinemd["outline/**/*.md\noutline/**/folder.txt"]
        worldopml["world.opml"]
        plotsxml["plots.xml"]
        settingstxt["settings.txt"]
    end

    mdlFlatData --> formatMetaData --> infostxt
    mdlFlatData --> formatMetaData --> summarytxt
    mdlStatus --> statustxt
    mdlLabels --> labelstxt
    mdlCharacter --> formatMetaData --> chartxt
    mdlOutline --> exportOutlineItem --> outlineToMMD --> outlinemd
    mdlWorld --> addWorldItem --> worldopml
    mdlPlots --> addPlotItem --> plotsxml
    settingsmod --> settingssave --> settingstxt
```

Sources: [manuskript/load_save/version_1.py:99-444]()

#### Write Cache

Version 1 maintains a module-level `cache` dict (`v1.cache`) that maps relative file paths to their last-written content. On each save, only files whose content has changed are written to disk. This avoids unnecessary disk writes and prevents spurious changes in version control.

- Cache is populated from disk on `loadProject` [manuskript/load_save/version_1.py:707-709]()
- Cache is cleared by `loadSave.clearSaveCache()` [manuskript/loadSave.py:26-27]()
- Files present in the cache but absent from the current `files` list are **deleted** from disk [manuskript/load_save/version_1.py:401-412]()

#### Outline File Naming

`outlineItemPath` [manuskript/load_save/version_1.py:588-615]() produces the path for each `outlineItem`:

- Path is relative to the `outline/` directory
- Each path component is `{zeropadded-row}-{slugifiedTitle}` (or `{slugifiedTitle}-{ID}` if siblings share a name)
- Folders produce a subdirectory; text items append `.md`
- `slugify` [manuskript/load_save/version_1.py:81-96]() converts spaces to `_` and non-alphanumeric characters to `-`

When an item is renamed, `exportOutlineItem` records the old and new paths in the `moves` list, which the save routine uses to call `os.replace()` before writing new content.

---

### Load Process (`v1.loadProject`)

`loadProject` first reads all files into a `dict[path → content]` (either by walking the directory or unzipping), then populates each model in sequence.

**Load sequence:**

```mermaid
sequenceDiagram
    participant caller as "loadProject()"
    participant disk as "Disk / Zip"
    participant settings as "settings.load()"
    participant mdlLabels as "mw.mdlLabels"
    participant mdlStatus as "mw.mdlStatus"
    participant mdlFlatData as "mw.mdlFlatData"
    participant mdlPlots as "mw.mdlPlots"
    participant mdlWorld as "mw.mdlWorld"
    participant mdlCharacter as "mw.mdlCharacter"
    participant mdlOutline as "mw.mdlOutline"

    caller->>disk: walk dir (or unzip)
    disk-->>caller: files dict
    caller->>settings: load settings.txt
    caller->>mdlLabels: parse labels.txt
    caller->>mdlStatus: parse status.txt
    caller->>mdlFlatData: parseMMDFile(infos.txt)
    caller->>mdlFlatData: parseMMDFile(summary.txt)
    caller->>mdlPlots: ET.fromstring(plots.xml)
    caller->>mdlWorld: ET.fromstring(world.opml)
    caller->>mdlCharacter: parseMMDFile per characters/*.txt
    caller->>mdlOutline: addTextItems() from outline/**
    caller->>mdlOutline: appendRevisions() from revisions.xml
    caller->>mdlOutline: rootItem.checkIDs()
```

Sources: [manuskript/load_save/version_1.py:642-939]()

#### Outline Tree Reconstruction

The outline files are sorted alphabetically (which preserves the zero-padded numeric order) and reconstructed into a nested `OrderedDict` tree by `loadProject` [manuskript/load_save/version_1.py:888-920](). The `addTextItems` function [manuskript/load_save/version_1.py:942-977]() recursively walks this dict to create `outlineItem` instances via `outlineFromMMD` [manuskript/load_save/version_1.py:980-1009]().

`outlineFromMMD` also handles legacy file type migration: items stored as `html`, `txt`, or `t2t` are converted to plain text and their type reset to `md`.

#### Revision Loading

If `revisions.xml` is present, `appendRevisions` [manuskript/load_save/version_1.py:1012-1042]() matches each `<revision>` element to an `outlineItem` by `ID` and calls `item.appendRevision(timestamp, text)`. The outline folder takes precedence over revisions for item content.

---

## Version 0 Format (Legacy)

Version 0 is a zip-only format with no folder expansion. All data is stored as XML inside a single `.msk` zip archive.

| File in zip | Contents |
|---|---|
| `flatModel.xml` | `QStandardItemModel` XML for book info and summary |
| `perso.xml` | `QStandardItemModel` XML for characters (note: v0 save skips this with a logged error) |
| `world.xml` | `QStandardItemModel` XML for world |
| `labels.xml` | `QStandardItemModel` XML for labels |
| `status.xml` | `QStandardItemModel` XML for status |
| `plots.xml` | `QStandardItemModel` XML for plots |
| `outline.xml` | `outlineModel.saveToXML()` output |
| `settings.pickle` | Pickle-serialized settings (no longer loaded; ignored with log warning) |

The `loadFilesFromZip` helper [manuskript/load_save/version_0.py:182-191]() is shared with version 1 (imported by `version_1.py` for zip loading).

Sources: [manuskript/load_save/version_0.py:1-299]()

---

## Character File Format (Detail)

Each character is stored as a single MMD file under `characters/`. The file name is `{ID}-{slugName}.txt` (e.g., `0-Arthur_Dent.txt`). The `characterMap` ordered dict [manuskript/load_save/version_1.py:45-58]() defines the standard fields and their file header names:

| Enum field | Header key in file |
|---|---|
| `Character.name` | `Name` |
| `Character.ID` | `ID` |
| `Character.importance` | `Importance` |
| `Character.pov` | `POV` |
| `Character.motivation` | `Motivation` |
| `Character.goal` | `Goal` |
| `Character.conflict` | `Conflict` |
| `Character.epiphany` | `Epiphany` |
| `Character.summarySentence` | `Phrase Summary` |
| `Character.summaryPara` | `Paragraph Summary` |
| `Character.summaryFull` | `Full Summary` |
| `Character.notes` | `Notes` |

After standard fields, a `Color` header stores the hex color. Any additional headers are loaded as `CharacterInfo` entries (freeform key-value pairs).

Sources: [manuskript/load_save/version_1.py:45-58](), [manuskript/load_save/version_1.py:218-251](), [manuskript/load_save/version_1.py:852-879]()

---

## Plot and World XML Formats

### `plots.xml`

Serialized by `addPlotItem` [manuskript/load_save/version_1.py:477-533](). Structure:

```xml
<root>
  <plot name="..." id="..." importance="..." ...>
    <step name="..." notes="..." ... />
  </plot>
</root>
```

Plot character IDs are stored as a comma-separated string in the `characters` attribute.

### `world.opml`

Serialized by `addWorldItem` [manuskript/load_save/version_1.py:447-474](). Structure:

```xml
<opml version="1.0">
  <body>
    <outline name="..." passion="..." ...>
      <outline name="..." ... />
    </outline>
  </body>
</opml>
```

Both formats are parsed back using `getStandardItemRowFromXMLEnum` [manuskript/load_save/version_1.py:1061-1076](), which cross-references the `Plot`, `PlotStep`, and `World` enums to map XML attribute names to model column indices.

Sources: [manuskript/load_save/version_1.py:275-295](), [manuskript/load_save/version_1.py:447-533]()

---

