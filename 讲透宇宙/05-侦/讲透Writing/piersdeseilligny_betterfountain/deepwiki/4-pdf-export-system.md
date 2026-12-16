<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 4 PDF Export System · fetched 2026-11-12 -->

# PDF Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/configloader.ts
- src/noisetexture.png
- src/pdf/pdf.ts
- src/pdf/pdfmaker.ts

</details>



## Purpose and Scope

The PDF Export System is responsible for converting parsed Fountain screenplay documents into formatted PDF files that conform to industry-standard screenplay formatting. This system handles font loading, page layout, text rendering with inline formatting (bold, italic, underline), scene numbering, title pages, dual dialogue, and various print profiles (US Letter, A4).

This document covers the PDF generation pipeline, configuration options, and rendering implementation. For information about the underlying document parsing, see [Fountain Document Processing](#3). For PDF preview functionality, see [PDF Preview](#5.2). For statistics generation during PDF export, see [Statistics System](#6).

## Architecture Overview

The PDF export system consists of three main components organized across two primary files:

| Component | File | Responsibility |
|-----------|------|----------------|
| Entry Point | `src/pdf/pdf.ts` | Document preparation, token filtering, line conversion |
| PDF Generator | `src/pdf/pdfmaker.ts` | PDF document creation, text rendering, page layout |
| Print Profiles | `src/pdf/print.ts` | Paper size definitions, margin specifications |

The system operates in three modes:
1. **File Export** - Writes PDF to disk at specified path
2. **Statistics Mode** - Generates page/line mapping without file output (`$STATS$`)
3. **Preview Mode** - Returns base64-encoded PDF for webview display (`$PREVIEW$`)

**PDF Export System Architecture**

```mermaid
graph TB
    subgraph "Entry Point: pdf.ts"
        GeneratePdf["GeneratePdf()"]
        Liner["Liner class"]
        TokenFilter["Token Filtering Logic"]
    end
    
    subgraph "Core Generator: pdfmaker.ts"
        Options["Options class"]
        initDoc["initDoc()"]
        generate["generate()"]
        finishDoc["finishDoc()"]
        get_pdf["get_pdf()"]
        get_pdf_stats["get_pdf_stats()"]
        get_pdf_base64["get_pdf_base64()"]
    end
    
    subgraph "External Dependencies"
        PDFDocument["PDFDocument (pdfkit)"]
        fontFinder["font-finder"]
        addTextbox["textbox-for-pdfkit"]
    end
    
    subgraph "Configuration"
        FountainConfig["FountainConfig"]
        ExportConfig["ExportConfig"]
        PrintProfile["PrintProfile (print.ts)"]
    end
    
    subgraph "Input/Output"
        ParsedDoc["parsedDocument"]
        PDFFile["PDF File"]
        PdfStats["pdfstats"]
        PdfAsBase64["PdfAsBase64"]
    end
    
    ParsedDoc --> GeneratePdf
    FountainConfig --> GeneratePdf
    ExportConfig --> GeneratePdf
    
    GeneratePdf --> TokenFilter
    TokenFilter --> Liner
    Liner --> Options
    
    PrintProfile --> Options
    Options --> get_pdf
    Options --> get_pdf_stats
    Options --> get_pdf_base64
    
    get_pdf --> initDoc
    get_pdf_stats --> initDoc
    get_pdf_base64 --> initDoc
    
    initDoc --> fontFinder
    initDoc --> PDFDocument
    
    initDoc --> generate
    generate --> addTextbox
    
    get_pdf --> finishDoc
    
    finishDoc --> PDFFile
    get_pdf_stats --> PdfStats
    get_pdf_base64 --> PdfAsBase64
```

**Sources:** [src/pdf/pdf.ts:1-102](), [src/pdf/pdfmaker.ts:1-917]()

## Generation Entry Point

The `GeneratePdf()` function serves as the main entry point for PDF generation. It accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `outputpath` | `string` | File path for output, or `"$STATS$"` / `"$PREVIEW$"` for special modes |
| `config` | `FountainConfig` | Configuration object with 36+ properties |
| `exportconfig` | `ExportConfig` | Highlighting settings for characters and changes |
| `parsedDocument` | `any` | Output from afterwriting-parser |
| `progress` | `vscode.Progress<...>` | Optional progress reporter |

**Token Filtering and Preparation Pipeline**

```mermaid
graph LR
    subgraph "Token Filtering: pdf.ts:29-66"
        ParsedTokens["parsedDocument.tokens"]
        FilterLoop["Token Filter Loop"]
        InvisibleSections["invisibleSections array"]
        FilteredTokens["Filtered Token Stream"]
    end
    
    subgraph "Filtering Rules"
        RemoveDualDialogue["Remove dual_dialogue_begin/end"]
        RemoveByConfig["Remove based on config flags:<br/>print_actions<br/>print_notes<br/>print_headers<br/>print_sections<br/>print_synopsis<br/>print_dialogues"]
        MergeEmpty["Merge consecutive separators<br/>if merge_empty_lines"]
        AddSpacing["Add separator if<br/>double_space_between_scenes"]
    end
    
    subgraph "Line Conversion: pdf.ts:80-85"
        LinerInstance["new Liner()"]
        LineMethod["liner.line()"]
        Lines["parsedDocument.lines"]
    end
    
    ParsedTokens --> FilterLoop
    FilterLoop --> RemoveDualDialogue
    FilterLoop --> RemoveByConfig
    FilterLoop --> MergeEmpty
    FilterLoop --> AddSpacing
    FilterLoop --> InvisibleSections
    FilterLoop --> FilteredTokens
    
    FilteredTokens --> LinerInstance
    LinerInstance --> LineMethod
    LineMethod --> Lines
```

**Sources:** [src/pdf/pdf.ts:9-102]()

### Title Page Metadata Extraction

The system extracts metadata from the parsed document's title page to override configuration settings:

```mermaid
graph TB
    TitlePage["parsedDocument.title_page['hidden']"]
    
    WatermarkToken["type: 'watermark'"]
    HeaderToken["type: 'header'"]
    FooterToken["type: 'footer'"]
    FontToken["type: 'font'"]
    
    ConfigOverride["Override config if not set"]
    
    TitlePage --> WatermarkToken
    TitlePage --> HeaderToken
    TitlePage --> FooterToken
    TitlePage --> FontToken
    
    WatermarkToken --> ConfigOverride
    HeaderToken --> ConfigOverride
    FooterToken --> ConfigOverride
    FontToken --> ConfigOverride
```

**Sources:** [src/pdf/pdf.ts:17-28]()

## PDF Document Initialization

The `initDoc()` function creates and configures a PDFKit document with custom text rendering methods.

**Document Initialization Flow**

```mermaid
graph TB
    subgraph "initDoc: pdfmaker.ts:97-327"
        CreateDoc["new PDFDocument()"]
        SetPaperSize["Set paper size:<br/>A4 or LETTER"]
        SetMargins["Set margins to 0<br/>(custom margins in print profile)"]
    end
    
    subgraph "Font Registration: pdfmaker.ts:119-146"
        LoadCourierPrime["Load Courier Prime fonts<br/>from /courierprime/"]
        CheckCustomFont["Check if custom font requested"]
        QueryFontFinder["fontFinder.listVariants()"]
        RegisterVariants["Register font variants:<br/>ScriptNormal<br/>ScriptBold<br/>ScriptOblique<br/>ScriptBoldOblique"]
    end
    
    subgraph "Custom Methods: pdfmaker.ts:151-287"
        reset_format["doc.reset_format()"]
        simple_text["doc.simple_text()"]
        format_text["doc.format_text()"]
        text2["doc.text2()"]
        text2withImages["doc.text2withImages()"]
    end
    
    CreateDoc --> SetPaperSize
    SetPaperSize --> SetMargins
    SetMargins --> LoadCourierPrime
    
    LoadCourierPrime --> CheckCustomFont
    CheckCustomFont --> QueryFontFinder
    QueryFontFinder --> RegisterVariants
    
    RegisterVariants --> reset_format
    reset_format --> simple_text
    simple_text --> format_text
    format_text --> text2
    text2 --> text2withImages
```

**Sources:** [src/pdf/pdfmaker.ts:97-327]()

### Font Registration System

The system registers four font variants for screenplay text:

| Font Name | Purpose | Default File |
|-----------|---------|--------------|
| `ScriptNormal` | Regular text | `courier-prime.ttf` |
| `ScriptBold` | Bold text (scene headers, character names) | `courier-prime-bold.ttf` |
| `ScriptOblique` | Italic text (parentheticals, notes) | `courier-prime-italic.ttf` |
| `ScriptBoldOblique` | Bold+Italic text | `courier-prime-bold-italic.ttf` |

When a custom font is specified in the title page (via `Font: <fontname>`), the system uses `font-finder` to locate installed system fonts and replace the variants if available. Font variants are matched by style property: `regular`, `bold`, `italic`, `boldItalic`.

**Sources:** [src/pdf/pdfmaker.ts:119-146]()

## Text Rendering System

The PDF generator implements a sophisticated text rendering pipeline that handles inline formatting markup.

### Format State Machine

The `doc.format_state` object tracks the current formatting state:

```typescript
doc.format_state = {
    bold: boolean,
    italic: boolean,
    underline: boolean,
    override_color: string | null
}
```

**Inline Markup Processing Pipeline**

```mermaid
graph TB
    subgraph "text2 Method: pdfmaker.ts:171-287"
        InputText["Input text with markup"]
        ExtractLinks["Extract links using regex.link"]
        SplitFormatting["Split by formatting tokens:<br/>*, **, ***, _, [[, ]]"]
        ProcessTokens["Process each token"]
    end
    
    subgraph "Token Processing: pdfmaker.ts:232-272"
        CheckToken{"Token type?"}
        Toggle1["***<br/>Toggle bold + italic"]
        Toggle2["**<br/>Toggle bold"]
        Toggle3["*<br/>Toggle italic"]
        Toggle4["_<br/>Toggle underline"]
        NoteStart["[[<br/>Set override_color"]
        NoteEnd["]]<br/>Clear override_color"]
        TextSegment["Text segment<br/>Create text object"]
    end
    
    subgraph "Text Object Creation: pdfmaker.ts:264-270"
        SelectFont["Select font based on state:<br/>ScriptBoldOblique<br/>ScriptBold<br/>ScriptOblique<br/>ScriptNormal"]
        CreateTextObj["Create textobject:<br/>{text, link, font, underline, color}"]
    end
    
    subgraph "Rendering: pdfmaker.ts:281-285"
        addTextboxCall["addTextbox(textobjects, doc, x, y, width)"]
    end
    
    InputText --> ExtractLinks
    ExtractLinks --> SplitFormatting
    SplitFormatting --> ProcessTokens
    ProcessTokens --> CheckToken
    
    CheckToken --> Toggle1
    CheckToken --> Toggle2
    CheckToken --> Toggle3
    CheckToken --> Toggle4
    CheckToken --> NoteStart
    CheckToken --> NoteEnd
    CheckToken --> TextSegment
    
    TextSegment --> SelectFont
    SelectFont --> CreateTextObj
    CreateTextObj --> addTextboxCall
```

**Sources:** [src/pdf/pdfmaker.ts:165-287]()

### Supported Markup

| Markup | Effect | Example |
|--------|--------|---------|
| `*text*` | Italic | `*This is italic*` |
| `**text**` | Bold | `**This is bold**` |
| `***text***` | Bold + Italic | `***This is both***` |
| `_text_` | Underline | `_This is underlined_` |
| `[[text]]` | Note color | `[[This is a note]]` |
| `\_` or `\*` | Escape character | `\*Not italic\*` |
| `text` | Hyperlink | `[Click here](http://example.com)` |

**Sources:** [src/pdf/pdfmaker.ts:221-226](), [src/pdf/pdfmaker.ts:233-246]()

## Main Generation Loop

The `generate()` function processes the line-by-line document and renders it to PDF.

**Generation Loop Structure**

```mermaid
graph TB
    subgraph "Setup: pdfmaker.ts:360-607"
        ExtractTitleMeta["Extract title/author metadata"]
        SetPDFInfo["Set doc.info properties"]
        RenderTitlePage["Render title page if enabled"]
        InitializeVars["Initialize variables:<br/>y=0, page=1<br/>scene_number, outline"]
    end
    
    subgraph "Line Processing Loop: pdfmaker.ts:612-843"
        ForEachLine["for each line in parsed.lines"]
        CheckLineType{"line.type?"}
        
        PageBreak["page_break<br/>Handle page breaks"]
        Separator["separator<br/>Increment y"]
        ContentLine["Other types<br/>Render content"]
    end
    
    subgraph "Page Break Handler: pdfmaker.ts:614-655"
        SceneContinuedBottom["Print (CONTINUED) if<br/>scene_continuation_bottom"]
        UpdateLineStruct["Update lineStructs map"]
        AddPage["doc.addPage()"]
        IncrementPage["page++"]
        SceneContinuedTop["Print scene continuation<br/>if scene_continuation_top"]
        PrintPageNumber["Print page number<br/>if show_page_numbers"]
        PrintWatermark["print_watermark()"]
        PrintHeaderFooter["print_header_and_footer()"]
    end
    
    subgraph "Content Rendering: pdfmaker.ts:665-826"
        GetTextColor["Get color from print profile"]
        GetTextProps["get_text_properties():<br/>highlight, bold, asteriskMargin"]
        CheckCentered{"line.type == 'centered'?"}
        CenterText["center() text"]
        CalculateFeed["Calculate feed position"]
        HandleSection["Process section tokens"]
        HandleSceneHeading["Process scene heading"]
        RenderText["doc.text2()"]
        RenderDualDialogue["Render dual dialogue<br/>if line.token.dual"]
        RenderSceneNumber["Render scene number<br/>if line.number"]
    end
    
    ExtractTitleMeta --> SetPDFInfo
    SetPDFInfo --> RenderTitlePage
    RenderTitlePage --> InitializeVars
    InitializeVars --> ForEachLine
    
    ForEachLine --> CheckLineType
    CheckLineType --> PageBreak
    CheckLineType --> Separator
    CheckLineType --> ContentLine
    
    PageBreak --> SceneContinuedBottom
    SceneContinuedBottom --> UpdateLineStruct
    UpdateLineStruct --> AddPage
    AddPage --> IncrementPage
    IncrementPage --> SceneContinuedTop
    SceneContinuedTop --> PrintPageNumber
    PrintPageNumber --> PrintWatermark
    PrintWatermark --> PrintHeaderFooter
    
    ContentLine --> GetTextColor
    GetTextColor --> GetTextProps
    GetTextProps --> CheckCentered
    CheckCentered --> CenterText
    CheckCentered --> CalculateFeed
    CalculateFeed --> HandleSection
    HandleSection --> HandleSceneHeading
    HandleSceneHeading --> RenderText
    RenderText --> RenderDualDialogue
    RenderDualDialogue --> RenderSceneNumber
```

**Sources:** [src/pdf/pdfmaker.ts:360-845]()

### Line Struct Tracking

When generating PDF statistics or preview mode, the system builds a `lineStruct` map that associates each source line number with its rendered location:

```typescript
type lineStruct = {
    sections: string[],      // Current section hierarchy
    scene: string,           // Current scene heading
    page: number,            // Page number
    cumulativeDuration: number  // Total duration up to this line
}
```

This mapping is created at three points:
1. **Page breaks** - [src/pdf/pdfmaker.ts:622-626]()
2. **Separators** - [src/pdf/pdfmaker.ts:658-662]()
3. **Content lines** - [src/pdf/pdfmaker.ts:827-832]()

**Sources:** [src/pdf/pdfmaker.ts:855-866]()

## Text Property Calculation

The `get_text_properties()` function determines rendering properties for each line based on configuration and export settings.

**Text Properties Logic**

```mermaid
graph TB
    subgraph "get_text_properties: pdfmaker.ts:677-699"
        BaseProps["general_text_properties:<br/>color, highlight=false<br/>bold=false, highlightcolor<br/>asteriskMargin=false"]
        CopyProps["Copy to new_text_properties"]
    end
    
    subgraph "Character Highlighting: pdfmaker.ts:679-690"
        IsCharacter{"line.type == 'character'?"}
        ExtractName["Extract character name<br/>trimCharacterExtension()"]
        CheckHighlighted{"character in<br/>highlighted_characters?"}
        SetHighlight["highlight = true<br/>highlightcolor = wordToColor()"]
        CheckEmbolden{"embolden_character_names?"}
        SetBold["bold = true"]
    end
    
    subgraph "Change Highlighting: pdfmaker.ts:691-697"
        IsChanged{"line.token.original_line in<br/>highlighted_changes.lines?"}
        CheckColor{"highlightColor<br/>defined?"}
        SetChangeHighlight["highlight = true<br/>highlightcolor = configured"]
        SetAsterisk["asteriskMargin = true"]
    end
    
    BaseProps --> CopyProps
    CopyProps --> IsCharacter
    
    IsCharacter --> ExtractName
    ExtractName --> CheckHighlighted
    CheckHighlighted --> SetHighlight
    SetHighlight --> CheckEmbolden
    CheckEmbolden --> SetBold
    
    CopyProps --> IsChanged
    IsChanged --> CheckColor
    CheckColor --> SetChangeHighlight
    SetChangeHighlight --> SetAsterisk
```

**Sources:** [src/pdf/pdfmaker.ts:677-699]()

## Title Page Rendering

The title page uses a 6-region layout system with flexible positioning.

**Title Page Layout Regions**

```mermaid
graph TB
    subgraph "Title Page: pdfmaker.ts:408-472"
        TL["TL (Top Left)<br/>parsed.title_page['tl']<br/>width: innerwidth/3<br/>align: left"]
        TC["TC (Top Center)<br/>parsed.title_page['tc']<br/>width: innerwidth/3<br/>align: center"]
        TR["TR (Top Right)<br/>parsed.title_page['tr']<br/>width: innerwidth/3<br/>align: right"]
        
        CC["CC (Center Center)<br/>parsed.title_page['cc']<br/>width: innerwidth<br/>align: center<br/>vertically centered"]
        
        BL["BL (Bottom Left)<br/>parsed.title_page['bl']<br/>width: innerwidth/2<br/>align: left"]
        BR["BR (Bottom Right)<br/>parsed.title_page['br']<br/>width: innerwidth/2<br/>align: right"]
    end
    
    Page["Page"] --> TL
    Page --> TC
    Page --> TR
    Page --> CC
    Page --> BL
    Page --> BR
```

Each region:
1. Extracts tokens from `parsed.title_page[region]`
2. Sorts by index using `helpers.sort_index`
3. Joins text with `\n\n` separator
4. Calculates height with `doc.heightOfString()`
5. Renders with `doc.text2()` including link support

The center-center region is vertically centered based on the heights of top and bottom regions.

**Sources:** [src/pdf/pdfmaker.ts:408-472]()

## Section and Scene Numbering

The system supports hierarchical section numbering and scene numbering with multiple display modes.

**Section Processing**

```mermaid
graph TB
    subgraph "processSection: pdfmaker.ts:716-744"
        GetLevel["current_section_level = token.level"]
        UpdateArray["currentSections.length = level - 1<br/>currentSections.push(text)"]
        CalcIndent["feed += level * section.level_indent"]
    end
    
    subgraph "Section Numbering: pdfmaker.ts:724-732"
        CheckNumbering{"number_sections?"}
        GenerateNumber["section_number(level)"]
        PrependNumber["text = number + '. ' + text"]
    end
    
    subgraph "Bookmark Creation: pdfmaker.ts:734-739"
        CheckBookmarks{"create_bookmarks?"}
        CheckInvisible{"invisible section?<br/>AND invisible_section_bookmarks?"}
        GetOutlineChild["getOutlineChild(outline, level-1, 0)"]
        AddItem["oc.addItem(text)"]
    end
    
    GetLevel --> UpdateArray
    UpdateArray --> CalcIndent
    CalcIndent --> CheckNumbering
    CheckNumbering --> GenerateNumber
    GenerateNumber --> PrependNumber
    PrependNumber --> CheckBookmarks
    CheckBookmarks --> CheckInvisible
    CheckInvisible --> GetOutlineChild
    GetOutlineChild --> AddItem
```

**Scene Number Rendering Modes**

| `scenes_numbers` | Left Number | Right Number |
|------------------|-------------|--------------|
| `'none'` | No | No |
| `'left'` | Yes | No |
| `'right'` | No | Yes |
| `'both'` | Yes | Yes |

Scene numbers are positioned using character-based offsets:
- **Left:** `feed - (scene_text_length + 4) * font_width`
- **Right:** `feed + (scene_heading.max + 1) * font_width`

**Sources:** [src/pdf/pdfmaker.ts:716-824](), [src/pdf/pdfmaker.ts:803-824]()

## Page Headers and Footers

The system renders custom headers and footers on each page, with special handling for scene continuation headers.

**Header/Footer Rendering: pdfmaker.ts:531-552**

```mermaid
graph LR
    CheckHeader{"print_header<br/>configured?"}
    CalcOffset["Calculate offset for<br/>continuation_header"]
    RenderHeader["doc.format_text() at<br/>y = page_number_top_margin - 0.1<br/>color: #777777"]
    
    CheckFooter{"print_footer<br/>configured?"}
    RenderFooter["doc.format_text() at<br/>y = page_height - 0.5<br/>color: #777777"]
    
    CheckHeader --> CalcOffset
    CalcOffset --> RenderHeader
    CheckFooter --> RenderFooter
```

The offset calculation ensures the header text doesn't overlap with scene continuation text by prepending blank spaces.

**Sources:** [src/pdf/pdfmaker.ts:531-552]()

## Watermark Rendering

Watermarks are rendered diagonally across the entire page using calculated font size and rotation.

**Watermark Calculation: pdfmaker.ts:555-584**

```mermaid
graph TB
    CheckWatermark{"print_watermark<br/>configured?"}
    CleanText["Remove underscores and<br/>bold/italic markers"]
    CalcDiagonal["diagonal = sqrt(width² + height²) - 4"]
    CalcAngle["angle = atan(height/width) * 180/π"]
    CalcFontSize["font_size = (1.667 * diagonal) / len * 72"]
    SetFontSize["doc.fontSize(font_size)"]
    RotateDoc["doc.rotate(angle)"]
    RenderText["doc.format_text() at (2, -font_size/2/72)<br/>color: #eeeeee"]
    RotateBack["doc.rotate(-angle)"]
    RestoreFontSize["doc.fontSize(12)"]
    
    CheckWatermark --> CleanText
    CleanText --> CalcDiagonal
    CalcDiagonal --> CalcAngle
    CalcAngle --> CalcFontSize
    CalcFontSize --> SetFontSize
    SetFontSize --> RotateDoc
    RotateDoc --> RenderText
    RenderText --> RotateBack
    RotateBack --> RestoreFontSize
```

**Sources:** [src/pdf/pdfmaker.ts:555-584]()

## Output Modes

The system supports three distinct output modes controlled by the `outputpath` parameter.

**Output Mode Routing: pdf.ts:96-101**

```mermaid
graph TB
    GeneratePdf["GeneratePdf(outputpath, ...)"]
    CheckPath{"outputpath value?"}
    
    ModeStats["outputpath == '$STATS$'"]
    ModePreview["outputpath == '$PREVIEW$'"]
    ModeFile["outputpath == filepath"]
    
    CallStats["pdfmaker.get_pdf_stats()"]
    CallPreview["pdfmaker.get_pdf_base64()"]
    CallFile["pdfmaker.get_pdf()"]
    
    ReturnStats["Return pdfstats:<br/>{pagecount, pagecountReal, linemap}"]
    ReturnPreview["Return PdfAsBase64:<br/>{data: base64, stats: pdfstats}"]
    WriteFile["Write to disk<br/>Show success notification"]
    
    GeneratePdf --> CheckPath
    CheckPath --> ModeStats
    CheckPath --> ModePreview
    CheckPath --> ModeFile
    
    ModeStats --> CallStats
    ModePreview --> CallPreview
    ModeFile --> CallFile
    
    CallStats --> ReturnStats
    CallPreview --> ReturnPreview
    CallFile --> WriteFile
```

**Sources:** [src/pdf/pdf.ts:96-101](), [src/pdf/pdfmaker.ts:847-917]()

### Statistics Mode

Returns a `pdfstats` object without generating a file:

```typescript
type pdfstats = {
    pagecount: number,        // Estimated page count
    pagecountReal: number,    // Actual page count after rendering
    linemap: Map<number, lineStruct>  // Line-to-page mapping
}
```

The `pagecountReal` is calculated by listening to the `'pageAdded'` event on the PDFDocument.

**Sources:** [src/pdf/pdfmaker.ts:872-882]()

### Preview Mode

Returns a base64-encoded PDF string with statistics:

```typescript
type PdfAsBase64 = {
    data: string,      // Base64-encoded PDF
    stats: pdfstats    // Page and line statistics
}
```

The base64 encoding is performed by piping the PDF stream through `Base64Encode` from the `base64-stream` package.

**Sources:** [src/pdf/pdfmaker.ts:884-917]()

### File Export Mode

Writes the PDF to disk using a custom stream implementation. The stream:
1. Collects PDF chunks in memory
2. Opens a file write stream when `end()` is called
3. Writes all chunks as base64-decoded buffers
4. Shows VS Code notification with "Open" and "Reveal in File Explorer" options
5. Handles errors (ENOENT, EPERM) with appropriate error messages

**Sources:** [src/pdf/pdfmaker.ts:27-95](), [src/pdf/pdfmaker.ts:339-342](), [src/pdf/pdfmaker.ts:847-853]()

## Dual Dialogue Rendering

Dual dialogue splits the page horizontally to render two characters speaking simultaneously.

**Dual Dialogue Layout: pdfmaker.ts:784-796**

```mermaid
graph TB
    CheckDual{"line.token.dual?"}
    
    subgraph "Right Column"
        ProcessRightLines["for each line in<br/>line.right_column"]
        CalcRightFeed["feed_right = (feed - left_margin) / 2<br/>+ (page_width - right_margin - left_margin) / 2"]
        RenderRight["doc.text2(right_line.text,<br/>feed_right, y_right++)"]
    end
    
    subgraph "Left Column"
        CalcLeftFeed["feed = feed - (feed - left_margin) / 2"]
        RenderLeft["doc.text2(text, feed, y)"]
    end
    
    CheckDual --> ProcessRightLines
    ProcessRightLines --> CalcRightFeed
    CalcRightFeed --> RenderRight
    
    CheckDual --> CalcLeftFeed
    CalcLeftFeed --> RenderLeft
```

The feed positions are calculated to split the usable page width in half while maintaining the character's relative position within their half.

**Sources:** [src/pdf/pdfmaker.ts:784-796]()

## Export Configuration

The `ExportConfig` class provides additional rendering options beyond the main `FountainConfig`.

**ExportConfig Structure: configloader.ts:42-45**

```typescript
class ExportConfig {
    highlighted_characters: Array<String>;
    highlighted_changes: { 
        lines: Array<number>, 
        highlightColor: Array<number> 
    };
}
```

| Property | Type | Purpose |
|----------|------|---------|
| `highlighted_characters` | `string[]` | Characters to highlight with color-coded backgrounds |
| `highlighted_changes.lines` | `number[]` | Line numbers to mark as changed |
| `highlighted_changes.highlightColor` | `number[]` | RGB array for change highlight color |

When a character is highlighted, the system:
1. Extracts the character name using `trimCharacterExtension()`
2. Removes any numbering prefix (e.g., "1 - ")
3. Generates a unique color using `wordToColor()`
4. Applies background highlight using `doc.highlight()`

When a line is marked as changed:
1. Applies the specified highlight color (if configured)
2. Renders an asterisk in the right margin using `asteriskMargin` property

**Sources:** [src/configloader.ts:42-45](), [src/pdf/pdfmaker.ts:679-697]()

## PDF Configuration Options

The `FountainConfig` class contains 26 PDF-specific settings accessed via the `fountain.pdf` namespace in VS Code settings.

### Print Control Settings

| Setting | Type | Description |
|---------|------|-------------|
| `print_title_page` | boolean | Include title page |
| `print_sections` | boolean | Include section headings |
| `print_synopsis` | boolean | Include synopsis text |
| `print_actions` | boolean | Include action lines |
| `print_headers` | boolean | Include scene headings |
| `print_dialogues` | boolean | Include dialogue |
| `print_notes` | boolean | Include notes marked with `[[ ]]` |

**Sources:** [src/configloader.ts:3-126]()

### Formatting Settings

| Setting | Type | Description |
|---------|------|-------------|
| `embolden_scene_headers` | boolean | Render scene headings in bold |
| `embolden_character_names` | boolean | Render character names in bold |
| `underline_scene_headers` | boolean | Underline scene headings |
| `show_page_numbers` | boolean | Display page numbers |
| `split_dialogue` | boolean | Allow dialogue to split across pages |
| `double_space_between_scenes` | boolean | Add extra separator between scenes |
| `merge_empty_lines` | boolean | Collapse consecutive separators |

**Sources:** [src/configloader.ts:92-112]()

### Scene and Section Settings

| Setting | Type | Values | Description |
|---------|------|--------|-------------|
| `scenes_numbers` | string | `'none'`, `'left'`, `'right'`, `'both'` | Scene number display mode |
| `number_sections` | boolean | - | Number section headings |
| `each_scene_on_new_page` | boolean | - | Force page break before each scene |

**Sources:** [src/configloader.ts:110-111]()

### Print Profile

| Setting | Type | Values | Description |
|---------|------|--------|-------------|
| `print_profile` | string | `'a4'`, `'usletter'` | Paper size and margins |

The print profile determines:
- Paper dimensions (A4: 210x297mm, US Letter: 8.5x11in)
- Top/bottom/left/right margins
- Font size and character width
- Line spacing and lines per page
- Feed positions for different element types (dialogue, character, parenthetical, etc.)

**Sources:** [src/pdf/pdfmaker.ts:80-85](), [src/pdf/pdf.ts:81]()

### Continuation Text

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `text_more` | string | `'(MORE)'` | Text for split dialogue continuation |
| `text_contd` | string | `"(CONT'D)"` | Text for character continuation |
| `text_scene_continued` | string | `'CONTINUED'` | Text for scene continuation |
| `scene_continuation_top` | boolean | - | Show scene continuation at top of page |
| `scene_continuation_bottom` | boolean | - | Show scene continuation at bottom of page |

**Sources:** [src/configloader.ts:116-120]()

### Bookmarks

| Setting | Type | Description |
|---------|------|-------------|
| `create_bookmarks` | boolean | Generate PDF bookmarks from sections/scenes |
| `invisible_section_bookmarks` | boolean | Include bookmarks for sections excluded by `print_sections: false` |

When enabled, the system builds a hierarchical bookmark tree using `doc.outline.addItem()`, with sections determining the hierarchy depth.

**Sources:** [src/configloader.ts:114-115](), [src/pdf/pdfmaker.ts:734-739]()

### Header and Footer

| Setting | Type | Description |
|---------|------|-------------|
| `print_header` | string | Text to display in page header |
| `print_footer` | string | Text to display in page footer |
| `print_watermark` | string | Text to display as diagonal watermark |

These can be set in VS Code settings or overridden via title page metadata using `Header:`, `Footer:`, or `watermark:` keys.

**Sources:** [src/configloader.ts:107-109](), [src/pdf/pdf.ts:21-24]()

---

