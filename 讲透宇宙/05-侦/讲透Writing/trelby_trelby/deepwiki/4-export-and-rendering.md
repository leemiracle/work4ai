<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 4 Export and Rendering · fetched 2026-11-12 -->

# Export and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/fixtures/custom-font/Jost-400-Book.ttf
- tests/fixtures/custom-font/LICENSE.md
- tests/test_renderscreenplay.py
- tests/u.py
- trelby/screenplay.py
- trelby/trelbyctrl.py

</details>



This document outlines the export and rendering system in Trelby, which converts screenplays from the internal data format to various output formats. This system is responsible for generating properly formatted screenplay documents that can be shared, printed, or imported into other screenwriting applications.

For information about importing screenplays into Trelby, see [Import System](#3).

## Table of Contents
- [Overview](#overview)
- [Export Formats](#export-formats)
- [Export Process](#export-process)
- [PDF Generation](#pdf-generation)
- [Custom Font Support](#custom-font-support)
- [UI Integration](#ui-integration)

## Overview

Trelby's export system transforms the internal screenplay representation (the `Screenplay` class) into various industry-standard formats. The system provides consistent formatting across all output formats while respecting screenplay-specific conventions.

### Export Format Diagram

```mermaid
flowchart TD
    subgraph "Internal Format"
        screenplay["Screenplay Object"]
    end
    
    subgraph "Export Formats"
        pdf["PDF (.pdf)"]
        rtf["RTF (.rtf)"]
        fdx["Final Draft XML (.fdx)"]
        html["HTML (.html)"]
        fountain["Fountain (.fountain)"]
        text["Formatted Text (.txt)"]
    end
    
    screenplay --> pdf
    screenplay --> rtf
    screenplay --> fdx
    screenplay --> html
    screenplay --> fountain
    screenplay --> text
```

Sources: [trelby/screenplay.py:444-746](), [trelby/trelbyctrl.py:1033-1090]()

## Export Formats

Trelby supports the following export formats:

| Format | File Extension | Description | Method |
|--------|---------------|-------------|--------|
| PDF | .pdf | Portable Document Format for high-quality print and on-screen viewing | `generatePDF()` |
| RTF | .rtf | Rich Text Format for word processors | `generateRTF()` |
| Final Draft XML | .fdx | XML format compatible with Final Draft | `generateFDX()` |
| HTML | .html | Web page format | `generateHtml()` |
| Fountain | .fountain | Plain text markup format for screenplays | `generateFountain()` |
| Formatted Text | .txt | Simple text with formatting | `generateText()` |

Sources: [trelby/screenplay.py:450-746](), [trelby/trelbyctrl.py:1040-1074]()

### Export Process Flow

```mermaid
sequenceDiagram
    participant UI as "TrelbyCtrl"
    participant SP as "Screenplay"
    participant FM as "Format Methods"
    participant FS as "File System"
    
    UI->>SP: getExportable("export")
    Note over SP: Validate script<br>Remove notes if needed<br>Paginate
    SP-->>UI: Validated Screenplay
    UI->>UI: Show export dialog
    UI->>FM: Call format-specific method
    
    alt PDF Export
        FM->>SP: generatePDF(isExport=True)
        SP->>SP: generatePML(isExport=True)
    else RTF Export
        FM->>SP: generateRTF()
    else FDX Export
        FM->>SP: generateFDX()
    else HTML Export
        FM->>SP: generateHtml(includeNotes)
    else Fountain Export
        FM->>SP: generateFountain()
    else Text Export
        FM->>SP: generateText(doPages)
    end
    
    FM-->>UI: Formatted data
    UI->>FS: writeToFile(fileName, data)
```

Sources: [trelby/trelbyctrl.py:394-426](), [trelby/trelbyctrl.py:1033-1082]()

## PDF Generation

PDF generation is the most complex export process in Trelby. It uses an intermediate format called PML (PDF Markup Language) to define the document structure before final PDF rendering.

### PDF Generation Process

```mermaid
flowchart TD
    subgraph "PDF Generation Flow"
        screenplay["Screenplay"] --> genPML["generatePML()"]
        genPML --> pmlDoc["PML Document"]
        pmlDoc --> pdf["pdf.generate()"]
        pdf --> pdfOutput["PDF Binary Data"]
    end
    
    subgraph "PML Document Structure"
        pmlDoc2["PML Document"] --> titlePages["Title Pages"]
        pmlDoc2 --> scriptPages["Script Pages"]
        scriptPages --> header["Headers"]
        scriptPages --> content["Page Content"]
        scriptPages --> sceneCont["Scene Continueds"]
        scriptPages --> dialogueCont["Dialogue Continueds"]
        scriptPages --> pageNum["Page Numbers"]
    end
    
    subgraph "Page Elements"
        content --> textOps["TextOp Objects"]
        content --> lineOps["LineOp Objects"]
        content --> specialOps["Special Ops (Notes, etc.)"]
    end
```

Sources: [trelby/screenplay.py:851-854](), [trelby/screenplay.py:855-879](), [trelby/screenplay.py:894-1134]()

The PDF generation process involves several key steps:

1. The `generatePDF()` method calls `generatePML()` to create a PML document
2. The PML document is populated with:
   - Title pages
   - Script pages with proper formatting
   - Headers and page numbers
   - Special elements like scene continueds and dialogue continueds
3. The PML document is then passed to `pdf.generate()` to produce the final PDF

Each screenplay element type (scene heading, action, dialogue, etc.) is formatted according to the screenplay configuration, with proper capitalization, indentation, and spacing.

Sources: [trelby/screenplay.py:851-879](), [trelby/screenplay.py:894-1134]()

## Custom Font Support

Trelby supports custom fonts in PDF exports, allowing screenwriters to use specific fonts for their documents.

```mermaid
flowchart LR
    subgraph "Custom Font Configuration"
        cfg["script.cfg"] --> pdfFonts["PDF Font Settings"]
        pdfFonts --> fontInfo["Font Info"]
        fontInfo --> pdfName["PDF Font Name"]
        fontInfo --> filename["Font File Path"]
    end
    
    subgraph "PDF Generation"
        screenplay["Screenplay"] --> generatePML["generatePML()"]
        generatePML --> doc["PML Document"]
        pdfFonts --> doc
        doc --> addFont["addFont(style, PDFFontInfo)"]
        addFont --> generate["pdf.generate()"]
        generate --> pdf["PDF Output"]
    end
```

Custom fonts are implemented by:

1. Storing font information in the script configuration
2. For each configured PDF font, adding it to the PML document with `addFont()`
3. Embedding the font in the generated PDF

The test file demonstrates how to set a custom font for PDF generation:

```python
def testRenderScreenplayWithCustomFont() -> None:
    sp = u.load()
    for pfi in sp.cfg.getPDFFontIds():
        pf = sp.cfg.getPDFFont(pfi)
        pf.pdfName = "Jost"
        pf.filename = u.fixtureFilePath("custom-font/Jost-400-Book.ttf")

    data = sp.generatePDF(True)

    assert len(data) > 200
    assert data[:8] == util.toLatin1("%PDF-1.5")
```

Sources: [trelby/screenplay.py:872-876](), [tests/test_renderscreenplay.py:13-23]()

## UI Integration

The export system is integrated with Trelby's user interface through several methods in the `MyCtrl` class.

### Export UI Flow

```mermaid
flowchart TD
    subgraph "Export User Interface Flow"
        OnExportScript["OnExportScript()"] --> getExportable["getExportable('export')"]
        getExportable --> ShowFileDialog["Show File Dialog"]
        ShowFileDialog --> SelectFormat["User Selects Format"]
        SelectFormat --> GenerateData["Generate Format Data"]
        GenerateData --> SaveFile["Save File"]
    end
    
    subgraph "Format Specific Methods"
        GenerateData --> |PDF| genPDF["generatePDF(true)"]
        GenerateData --> |RTF| genRTF["generateRTF()"]
        GenerateData --> |FDX| genFDX["generateFDX()"]
        GenerateData --> |HTML| getExportHtml["getExportHtml()"]
        GenerateData --> |Fountain| genFountain["generateFountain()"]
        GenerateData --> |Text| getExportText["getExportText()"]
    end
    
    subgraph "Export Options Dialogs"
        getExportHtml --> HTMLOptions["Include Notes?"]
        getExportText --> TextOptions["Include Page Markers?"]
    end
```

The UI integration provides:

1. An export dialog accessible via the `OnExportScript()` method
2. Format-specific options where applicable:
   - For HTML: Option to include or exclude notes
   - For plain text: Option to include or exclude page markers
3. Before export, a script validation check (if enabled in preferences)
4. Option to remove notes from the exported document

Sources: [trelby/trelbyctrl.py:194-222](), [trelby/trelbyctrl.py:394-426](), [trelby/trelbyctrl.py:1033-1082]()

### Print Functionality

Printing in Trelby is implemented as a special case of PDF export:

1. The `OnPrint()` method calls `getExportable("print")` to get a printable screenplay
2. It generates a PDF with `generatePDF(False)` (the `False` parameter indicates it's not an export operation)
3. The resulting PDF is displayed using a temporary file and the system's PDF viewer via `gutil.showTempPDF()`

This approach ensures that printed output matches what would be seen in an exported PDF.

Sources: [trelby/trelbyctrl.py:1083-1090]()

## Element Type Formatting

Each screenplay element type has specific formatting rules for export, defined in the script configuration:

```mermaid
flowchart TD
    subgraph "Element Type Export Configuration"
        cfg["script.cfg"] --> types["Element Types"]
        types --> export["Export Formatting"]
        export --> isCaps["CAPS?"]
        export --> isBold["Bold?"]
        export --> isItalic["Italic?"]
        export --> isUnderlined["Underlined?"]
    end
    
    subgraph "Format-Specific Rendering"
        screenplay["Screenplay"] --> TextGeneration["Text Generation"]
        Element["Element Type"] --> Formatting["Apply Formatting"]
        Formatting --> |PDF| PDFFormatting["PDF Formatting"]
        Formatting --> |RTF| RTFFormatting["RTF Formatting"]
        Formatting --> |HTML| HTMLFormatting["HTML Formatting"]
        Formatting --> |FDX| FDXFormatting["XML Formatting"]
    end
```

When rendering elements to each format, the export system:

1. Gets the element type configuration from the script's config
2. Applies the appropriate formatting (capitalization, bold, italic, etc.)
3. Handles indentation and spacing according to the format-specific requirements

For example, in HTML export, a mapping is created to convert Trelby's element types to HTML classes:

```python
# We save space by shorter class names in html.
htmlMap = {
    ACTION: "ac",
    CHARACTER: "ch",
    DIALOGUE: "di",
    PAREN: "pa",
    SCENE: "sc",
    SHOT: "sh",
    TRANSITION: "tr",
    NOTE: "nt",
    ACTBREAK: "ab",
}
```

A similar mapping exists for Final Draft XML export:

```python
xmlMap = {
    ACTION: "Action",
    CHARACTER: "Character",
    DIALOGUE: "Dialogue",
    PAREN: "Parenthetical",
    SCENE: "Scene Heading",
    SHOT: "Shot",
    TRANSITION: "Transition",
    NOTE: "Action",
    ACTBREAK: "New Act",
}
```

Sources: [trelby/screenplay.py:488-498](), [trelby/screenplay.py:609-618]()

---

