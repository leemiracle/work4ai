<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 8 Exporting Content · fetched 2026-11-12 -->

# Exporting Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/exporter/basic.py
- manuskript/exporter/manuskript/HTML.py
- manuskript/exporter/manuskript/__init__.py
- manuskript/exporter/manuskript/markdown.py
- manuskript/exporter/manuskript/plainText.py
- manuskript/exporter/pandoc/HTML.py
- manuskript/exporter/pandoc/PDF.py
- manuskript/exporter/pandoc/__init__.py
- manuskript/exporter/pandoc/abstractOutput.py
- manuskript/exporter/pandoc/abstractPlainText.py
- manuskript/exporter/pandoc/outputFormats.py
- manuskript/exporter/pandoc/plainText.py
- manuskript/ui/exporters/exporter.py
- manuskript/ui/views/PDFViewer.py

</details>



This page describes the architecture of Manuskript's export system: how the UI dialog, exporter registry, format classes, and settings widgets work together to produce output files. This page covers the full pipeline from user action to file on disk.

For details on the built-in (Manuskript-native) exporters, see [Built-in Exporters](#8.1). For the Pandoc-based pipeline, see [Pandoc Exporters](#8.2). For the import counterpart, see [Importing Content](#7).

---

## Overview

Manuskript provides two parallel export tracks:

| Track | Entry Class | Formats |
|---|---|---|
| Built-in | `manuskriptExporter` | Plain Text, Markdown, HTML |
| Pandoc | `pandocExporter` | Markdown, LaTeX, HTML, ePub, ODT, DocX, PDF, reST, OPML |

Both tracks share a common base class hierarchy rooted in `basicExporter` and `basicFormat`, and both surface through the same `exporterDialog` UI. Pandoc formats require an external `pandoc` binary; built-in formats have no external dependencies (except HTML, which needs the Python `markdown` package).

Sources: [manuskript/exporter/basic.py:16-66](), [manuskript/exporter/manuskript/__init__.py:14-28](), [manuskript/exporter/pandoc/__init__.py:19-44]()

---

## Class Hierarchy

**Exporter base classes** (one instance per export engine):

**Format base classes** (one instance per output format):

**Diagram: Export Class Hierarchy**

```mermaid
classDiagram
    class basicExporter {
        +name: str
        +description: str
        +exportTo: list
        +cmd: str
        +customPath: str
        +isValid() int
        +path() str
        +run(args) str
        +getFormatByName(name) basicFormat
        +setCustomPath(path)
    }

    class manuskriptExporter {
        +name = "Manuskript"
        +exportTo: [plainText, markdown, HTML, OPML]
        +isValid() True
    }

    class pandocExporter {
        +name = "Pandoc"
        +cmd = "pandoc"
        +absentTip: str
        +absentURL: str
        +exportTo: [markdown, latex, HTML, ePub, ODT, DocX, PDF, reST, OPML]
        +version() str
        +convert(src, args, outputfile) str
    }

    class basicFormat {
        +implemented: bool
        +requires: dict
        +icon: str
        +settingsWidget() QWidget
        +previewWidget() QWidget
        +preview(settingsWidget, previewWidget)
        +export(settingsWidget)
        +isValid() bool
    }

    class plainText {
        +name = "Plain text"
        +exportVarName: str
        +exportFilter: str
        +output(settingsWidget) str
        +concatenate(item, settings) str
        +processTitle(text, level, settings) str
        +processText(content, settings) str
        +export(settingsWidget)
        +preview(settingsWidget, previewWidget)
    }

    class markdown_msk ["markdown (manuskript)"] {
        +name = "Markdown"
        +processTitle(text, level, settings) str
    }

    class HTML_msk ["HTML (manuskript)"] {
        +name = "HTML"
        +isValid() bool
        +output(settingsWidget) str
    }

    class abstractPlainText {
        +toFormat: str
        +src(settingsWidget) str
        +output(settingsWidget, outputfile) str
        +settingsWidget() pandocSettings
    }

    class abstractOutput {
        +requires: Settings=True, Preview=False
        +export(settingsWidget)
    }

    class PDF {
        +name = "PDF"
        +toFormat = "pdf"
        +isValid() bool
        +previewWidget() PDFViewer
        +preview(settingsWidget, previewWidget)
    }

    basicExporter <|-- manuskriptExporter
    basicExporter <|-- pandocExporter
    basicFormat <|-- plainText
    plainText <|-- markdown_msk
    markdown_msk <|-- HTML_msk
    markdown_msk <|-- abstractPlainText
    abstractPlainText <|-- abstractOutput
    abstractOutput <|-- PDF
```

Sources: [manuskript/exporter/basic.py:16-140](), [manuskript/exporter/manuskript/__init__.py:14-28](), [manuskript/exporter/pandoc/__init__.py:19-44](), [manuskript/exporter/pandoc/abstractPlainText.py:16-63](), [manuskript/exporter/pandoc/abstractOutput.py:6-24](), [manuskript/exporter/pandoc/PDF.py:14-52]()

---

## Exporter Registry

The `exporter` package (referred to in the dialog as `exporter.exporters`) is a list of instantiated exporter objects. The `exporterDialog` iterates over this list to populate the combo box.

- `exporter.getExporterByName(name)` — resolves an exporter by name string
- Each exporter's `exportTo` list contains instantiated format objects
- `basicExporter.getFormatByName(name)` — resolves a format within an exporter

`basicExporter.isValid()` returns:
- `2` if the command is found on `PATH` via `shutil.which`
- `1` if a custom path is set and exists
- `0` if neither is available

For Pandoc, when `isValid()` returns `0`, the dialog shows a warning entry linking to the Pandoc install page instead of showing format options.

Sources: [manuskript/exporter/basic.py:43-66](), [manuskript/ui/exporters/exporter.py:40-66]()

---

## The Export Dialog

`exporterDialog` in [manuskript/ui/exporters/exporter.py:17-156]() is the single UI entry point for all exports.

**Diagram: exporterDialog Data Flow**

```mermaid
flowchart TD
    User["User opens Export tab"]
    Dialog["exporterDialog\n(exporter.py)"]
    CmbExporters["cmbExporters\n(QComboBox)"]
    getSelectedExporter["getSelectedExporter()"]
    ExporterObj["basicExporter instance\n(manuskriptExporter / pandocExporter)"]
    FormatObj["basicFormat instance\n(plainText / markdown / HTML / ...)"]
    SettingsW["F.settingsWidget()\n→ placed in grpSettings"]
    PreviewW["F.previewWidget()\n→ placed in grpPreview"]
    BtnPreview["btnPreview clicked\n→ F.preview(settingsWidget, previewWidget)"]
    BtnExport["btnExport clicked\n→ F.export(settingsWidget)"]
    FileOutput["Output file on disk"]

    User --> Dialog
    Dialog --> CmbExporters
    CmbExporters --> getSelectedExporter
    getSelectedExporter --> ExporterObj
    getSelectedExporter --> FormatObj
    FormatObj --> SettingsW
    FormatObj --> PreviewW
    SettingsW --> BtnPreview
    PreviewW --> BtnPreview
    SettingsW --> BtnExport
    BtnExport --> FileOutput
```

Key methods on `exporterDialog`:

| Method | Purpose |
|---|---|
| `populateExportList()` | Fills `cmbExporters` from `exporter.exporters`; adds warning rows for absent exporters |
| `updateUi(index)` | When selection changes: instantiates `settingsWidget` and `previewWidget` for the chosen format |
| `preview()` | Calls `F.preview(settingsWidget, previewWidget)` on the current format |
| `export()` | Calls `F.export(settingsWidget)` on the current format |
| `getSelectedExporter()` | Returns `(exporter, format)` tuple from current combo state |
| `openManager()` | Opens `exportersManager` dialog for configuring exporter paths |

The `requires` dictionary on each `basicFormat` subclass controls which panels are shown:

```python
requires = {
    "Settings": True,   # show grpSettings panel
    "Preview": True,    # show grpPreview panel and btnPreview
}
```

Sources: [manuskript/ui/exporters/exporter.py:17-156](), [manuskript/exporter/basic.py:83-140]()

---

## Built-in Export Pipeline

The `manuskriptExporter` hosts three implemented formats and one stub:

| Format Class | Module | Output |
|---|---|---|
| `plainText` | `manuskript/exporter/manuskript/plainText.py` | `.txt` |
| `markdown` | `manuskript/exporter/manuskript/markdown.py` | `.md` |
| `HTML` | `manuskript/exporter/manuskript/HTML.py` | `.html` |
| `basicFormat("OPML")` | inline in `__init__.py` | not implemented |

The core logic lives in `plainText.concatenate()`, which performs a recursive walk of `outlineItem` nodes. `markdown` and `HTML` both subclass `plainText` and override `processTitle()`.

**Diagram: Built-in Export Text Processing**

```mermaid
flowchart LR
    rootItem["mdlOutline.rootItem\n(outlineItem)"]
    concatenate["plainText.concatenate(item, settings)"]
    processTitle["processTitle(text, level, settings)\n(overridden by markdown)"]
    processText["processText(content, settings)\n(applies Transform settings)"]
    separator["Separator insertion\nFF / TT / FT / TF"]
    output["output(settingsWidget)\n→ final string"]
    previewWidget["QPlainTextEdit.setPlainText(r)"]
    fileWrite["open(filename).write(content)"]

    rootItem --> concatenate
    concatenate --> processTitle
    concatenate --> processText
    concatenate --> separator
    processTitle --> output
    processText --> output
    separator --> output
    output --> previewWidget
    output --> fileWrite
```

`processText()` in [manuskript/exporter/manuskript/plainText.py:184-219]() applies these optional transforms from the settings:

| Setting Key | Transform |
|---|---|
| `Dash` | `---` → `—` |
| `Ellipse` | `...` → `…` |
| `Spaces` | collapse multiple spaces |
| `DoubleQuotes` | wrap with custom open/close quote characters |
| `SingleQuote` | wrap with custom open/close quote characters |
| `Custom` | user-defined find/replace or regex substitution rules |

The separator settings (`FF`, `TT`, `FT`, `TF`) control the string inserted between consecutive items depending on whether they are folders or text nodes.

Sources: [manuskript/exporter/manuskript/plainText.py:122-219](), [manuskript/exporter/manuskript/markdown.py:12-50](), [manuskript/exporter/manuskript/HTML.py:18-90](), [manuskript/exporter/manuskript/__init__.py:14-28]()

---

## Pandoc Export Pipeline

`pandocExporter` wraps the external `pandoc` binary. All pandoc-based formats inherit from `abstractPlainText`, which in turn inherits from the Manuskript-native `markdown` class.

**Diagram: Pandoc Export Pipeline**

```mermaid
flowchart TD
    settingsWidget["pandocSettings.runnableSettings()\n→ list of CLI args"]
    srcMethod["abstractPlainText.src(settingsWidget)\n→ calls markdown.output() for Markdown source"]
    convertMethod["pandocExporter.convert(src, args, outputfile)\n→ subprocess.Popen(pandoc ...)"]
    stdin["src encoded as UTF-8\n→ pandoc stdin"]
    stdout["pandoc stdout\n→ decoded UTF-8 output string"]
    outputfile["--output=filename\n(for binary formats)"]
    metadataInject["--variable=title:...\n--variable=author:...\n--metadata=title:...\n(from mdlFlatData)"]

    settingsWidget --> convertMethod
    srcMethod --> convertMethod
    metadataInject --> convertMethod
    convertMethod --> stdin
    stdin --> stdout
    convertMethod --> outputfile
```

`pandocExporter.convert()` in [manuskript/exporter/pandoc/__init__.py:52-114]() handles:
1. Building the argument list from `runnableSettings()` output
2. Injecting `--variable=` arguments for title, subtitle, author, etc. from `mdlFlatData`
3. Always appending `--metadata=title:` to satisfy pandoc ≥ 2.x requirements
4. Piping the Markdown source string to `stdin`
5. Logging stderr as WARNING or ERROR depending on the return code

### Pandoc Format Classes

| Class | Module | `toFormat` | Inherits |
|---|---|---|---|
| `markdown` | `pandoc/plainText.py` | `markdown` | `abstractPlainText` |
| `reST` | `pandoc/plainText.py` | `rst` | `abstractPlainText` |
| `latex` | `pandoc/plainText.py` | `latex` | `abstractPlainText` |
| `OPML` | `pandoc/plainText.py` | `opml` | `abstractPlainText` |
| `HTML` | `pandoc/HTML.py` | `html` | `abstractPlainText` |
| `ePub` | `pandoc/outputFormats.py` | `epub` | `abstractOutput` |
| `OpenDocument` | `pandoc/outputFormats.py` | `odt` | `abstractOutput` |
| `DocX` | `pandoc/outputFormats.py` | `docx` | `abstractOutput` |
| `PDF` | `pandoc/PDF.py` | `pdf` (via `latex`) | `abstractOutput` |

`abstractPlainText` formats use a `QPlainTextEdit` preview widget and return a string from `output()`. `abstractOutput` formats write directly to a file; their `requires["Preview"]` is `False` by default.

`PDF` is a special case: its `output()` removes `--to=pdf` and substitutes `--to=latex`, then passes an `outputfile` path so pandoc writes the PDF directly to disk. Preview uses `PDFViewer`.

Sources: [manuskript/exporter/pandoc/__init__.py:19-114](), [manuskript/exporter/pandoc/abstractPlainText.py:16-63](), [manuskript/exporter/pandoc/abstractOutput.py:6-24](), [manuskript/exporter/pandoc/outputFormats.py:1-39](), [manuskript/exporter/pandoc/plainText.py:1-55](), [manuskript/exporter/pandoc/PDF.py:14-52]()

---

## pandocSettings and pandocSetting

`pandocSettings` (in [manuskript/exporter/pandoc/abstractPlainText.py:149-405]()) is the settings widget used by all pandoc formats. It extends `markdownSettings` and adds a `Pandoc` section to the `toolBox`.

Each option is described by a `pandocSetting` instance, which carries:

| Attribute | Purpose |
|---|---|
| `arg` | The CLI flag string (e.g., `--standalone`). Prefix `EXT` signals a format extension rather than a flag. |
| `type` | Widget type: `checkbox`, `number`, or `combo` |
| `formats` | Space-separated list of format names this setting applies to (empty = all) |
| `minVersion` / `maxVersion` | Pandoc version range for the setting. Incompatible settings are dropped at construction time. |
| `specific` | If `True`, placed in the "Custom settings for {format}" group |
| `toc` | If `True`, placed in the "Table of Content" group |

`runnableSettings()` in [manuskript/exporter/pandoc/abstractPlainText.py:362-405]() converts the widget state into a list of CLI argument strings, including format extension handling (e.g., disabling `yaml_metadata_block`, enabling `hard_line_breaks`).

Sources: [manuskript/exporter/pandoc/abstractPlainText.py:91-148](), [manuskript/exporter/pandoc/abstractPlainText.py:149-405]()

---

## PDF Preview

`PDFViewer` in [manuskript/ui/views/PDFViewer.py:1-57]() provides an in-app PDF preview. It adapts to whichever Qt web engine is available:

| Engine | Class Used |
|---|---|
| `QtWebKit` | `PDFViewer(QWebView)` |
| `QtWebEngine` | `PDFViewer(QWebEngineView)` |
| Neither | `PDFViewer(QLabel)` with a "no web engine" message |

In all cases, `loadPDF(filename)` loads the file through the bundled `pdf.js` viewer at `libs/pdf.js/web/viewer.html` via a local `file://` URL.

Sources: [manuskript/ui/views/PDFViewer.py:1-57](), [manuskript/exporter/pandoc/PDF.py:43-52]()

---

## Adding a New Export Format

To add a new format to the built-in exporter:

1. Subclass `plainText` (or `markdown`) in `manuskript/exporter/manuskript/`.
2. Set `name`, `icon`, `exportVarName`, `exportFilter`, `exportDefaultSuffix`, and `requires`.
3. Override `output()`, `settingsWidget()`, and `previewWidget()` as needed.
4. Append an instance to `manuskriptExporter.exportTo` in [manuskript/exporter/manuskript/__init__.py:18-23]().

To add a new Pandoc output format:

1. Subclass `abstractPlainText` (for text output) or `abstractOutput` (for binary/file output).
2. Set `toFormat` to the pandoc `--to=` value, plus the other metadata attributes.
3. Append an instance to `pandocExporter.exportTo` in [manuskript/exporter/pandoc/__init__.py:33-43]().

Sources: [manuskript/exporter/manuskript/__init__.py:14-28](), [manuskript/exporter/pandoc/__init__.py:30-43](), [manuskript/exporter/pandoc/abstractOutput.py:6-24]()

---

