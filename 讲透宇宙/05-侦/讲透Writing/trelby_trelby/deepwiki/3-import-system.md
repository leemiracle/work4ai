<!-- source: DeepWiki mcp.deepwiki.com · repo trelby/trelby · page 3 Import System · fetched 2026-11-12 -->

# Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/test_copypaste.py
- tests/test_ismodified.py
- tests/test_myimport.py
- trelby/importdlg.py
- trelby/indent.py
- trelby/line.py
- trelby/myimport.py
- trelby/undo.py

</details>



The Import System in Trelby is responsible for converting external screenplay formats into Trelby's internal representation. This system enables users to work with screenplays created in other applications by providing parsers for various industry-standard formats.

For information about exporting to different formats, see [Export and Rendering](#4).

## Overview

The Import System provides format-specific importers that convert screenplay content from different file formats into Trelby's internal `Line` objects. Each importer handles the unique characteristics of its target format, whether it's XML-based (like Final Draft), markdown-based (like Fountain), or plain text files that require indentation analysis.

```mermaid
graph TD
    subgraph "External Formats"
        PlainText["Plain Text (.txt)"]
        FDX["Final Draft (.fdx)"]
        Fountain["Fountain (.fountain)"]
        Celtx["Celtx (.celtx)"]
        FadeIn["Fade In (.fadein)"]
        ASTX["Adobe Story (.astx)"]
    end
    
    subgraph "Import System"
        ImportText["importTextFile()"]
        ImportFDX["importFDX()"]
        ImportFountain["importFountain()"]
        ImportCeltx["importCeltx()"]
        ImportFadeIn["importFadein()"]
        ImportASTX["importAstx()"]
    end
    
    subgraph "Internal Representation"
        LineObjects["Line Objects"]
        Screenplay["Screenplay Model"]
    end
    
    PlainText --> ImportText
    FDX --> ImportFDX
    Fountain --> ImportFountain
    Celtx --> ImportCeltx
    FadeIn --> ImportFadeIn
    ASTX --> ImportASTX
    
    ImportText --> LineObjects
    ImportFDX --> LineObjects
    ImportFountain --> LineObjects
    ImportCeltx --> LineObjects
    ImportFadeIn --> LineObjects
    ImportASTX --> LineObjects
    
    LineObjects --> Screenplay
```

Sources: [trelby/myimport.py:757-903](), [trelby/myimport.py:293-384](), [trelby/myimport.py:387-753](), [trelby/myimport.py:216-290](), [trelby/myimport.py:98-213](), [trelby/myimport.py:28-95]()

## Supported Import Formats

Trelby supports importing the following screenplay formats:

| Format | File Extension | Import Function | Description |
|--------|---------------|-----------------|-------------|
| Plain Text | .txt | `importTextFile()` | Uses indentation analysis to infer element types |
| Final Draft XML | .fdx | `importFDX()` | Industry standard screenplay format |
| Fountain | .fountain | `importFountain()` | Markdown-like plain text format |
| Celtx | .celtx | `importCeltx()` | Screenplay writing tool format (ZIP archive containing HTML) |
| Fade In | .fadein | `importFadein()` | Fade In Pro screenplay editor format (ZIP archive with XML) |
| Adobe Story | .astx | `importAstx()` | Adobe's screenplay editor format (XML-based) |

Sources: [trelby/myimport.py:1-14]()

## Import Process Architecture

The general flow of the import process follows these steps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant MyCtrl as "MyCtrl"
    participant Importer as "Format-specific Importer"
    participant Dialog as "ImportDlg (for text)"
    participant LineCreation as "Line Creation"
    participant Screenplay as "Screenplay"
    
    User->>MyCtrl: Select file to import
    MyCtrl->>Importer: Call format-specific import function
    Importer->>Importer: Load file
    
    alt Plain Text Format
        Importer->>Importer: Analyze indentation
        Importer->>Dialog: Create ImportDlg
        Dialog->>User: Present element type choices
        User->>Dialog: Adjust element types
        Dialog->>Importer: Return adjusted mappings
    else XML/Structured Format
        Importer->>Importer: Parse format-specific structure
        Importer->>Importer: Map elements to line types
    end
    
    Importer->>LineCreation: Create Line objects
    LineCreation->>MyCtrl: Return list of Lines
    MyCtrl->>Screenplay: Add imported lines
    Screenplay->>User: Display imported screenplay
```

Sources: [trelby/myimport.py:757-903](), [trelby/myimport.py:293-384](), [trelby/myimport.py:387-753]()

## Line Type Mapping

Each import function maps the source format's elements to Trelby's line types through element mappings defined for each format:

```mermaid
graph LR
    subgraph "Celtx Element Names"
        CeltxAction["action"]
        CeltxCharacter["character"]
        CeltxDialog["dialog"]
        CeltxParen["parenthetical"]
        CeltxScene["sceneheading"]
        CeltxShot["shot"]
        CeltxTransition["transition"]
        CeltxAct["act"]
    end
    
    subgraph "Trelby Line Types"
        ACTION
        CHARACTER
        DIALOGUE
        PAREN
        SCENE
        SHOT
        TRANSITION
        ACTBREAK
    end
    
    CeltxAction --> ACTION
    CeltxCharacter --> CHARACTER
    CeltxDialog --> DIALOGUE
    CeltxParen --> PAREN
    CeltxScene --> SCENE
    CeltxShot --> SHOT
    CeltxTransition --> TRANSITION
    CeltxAct --> ACTBREAK
```

Sources: [trelby/myimport.py:243-252](), [trelby/myimport.py:119-127](), [trelby/myimport.py:296-302](), [trelby/myimport.py:45-52]()

## Plain Text Import

The plain text import process is the most complex, as it relies on indentation analysis to infer screenplay element types:

```mermaid
graph TD
    TextFile["Text File"] --> LoadFile["Load File"]
    LoadFile --> SplitLines["Split into Lines"]
    SplitLines --> ProcessLines["Expand Tabs & Identify Empty Lines"]
    ProcessLines --> IndentAnalysis["Analyze Indentation Levels"]
    
    IndentAnalysis --> SceneAction["Detect SCENE_ACTION (-2)"]
    IndentAnalysis --> Dialogue["Detect DIALOGUE"]
    IndentAnalysis --> Character["Detect CHARACTER"]
    IndentAnalysis --> Transition["Detect TRANSITION"]
    IndentAnalysis --> Parenthetical["Detect PAREN"]
    
    SceneAction --> ImportDlg["Show ImportDlg"]
    Dialogue --> ImportDlg
    Character --> ImportDlg
    Transition --> ImportDlg
    Parenthetical --> ImportDlg
    
    ImportDlg --> UserAdjustment["User Adjusts Line Types"]
    UserAdjustment --> CreateLines["Create Line Objects"]
    CreateLines --> FinalProcessing["Final Line Processing"]
    FinalProcessing --> ReturnLines["Return Line List"]
```

The plain text import uses several heuristics to determine line types:
- Lines starting with "EXT." or "INT." are likely scene headings
- Lines containing "CUT TO:" or "DISSOLVE TO:" are likely transitions
- Lines matching the pattern "^ +\(.*\)$" are likely parentheticals
- The indent level with most lines is likely dialogue
- The next most common indent level is likely character names

Sources: [trelby/myimport.py:757-903](), [trelby/myimport.py:905-934](), [trelby/indent.py:1-23]()

### Special Line Types

The import system uses two special line types for processing:

| Constant | Value | Description |
|----------|-------|-------------|
| `SCENE_ACTION` | -2 | Indicates indent contains both action and scene lines |
| `IGNORE` | -3 | Lines that should not be imported (e.g., page numbers) |

Sources: [trelby/myimport.py:19-25]()

### Indent Class

The `Indent` class is used during plain text import to track information about each indentation level:

```mermaid
classDiagram
    class Indent {
        +int indent
        +List~str~ lines
        +int lt
        +int sceneStart
        +int trans
        +int paren
        +__init__(indent)
    }
```

The `Indent` class stores:
- The indentation level (number of spaces)
- A list of lines at this indentation (with leading spaces removed)
- The assigned line type (initially -1, unassigned)
- Counts of scene heading indicators, transitions, and parentheticals

Sources: [trelby/indent.py:1-23]()

## Import Dialog

The `ImportDlg` class provides a user interface for adjusting detected line types during plain text import:

```mermaid
graph TD
    ImportDlg["ImportDlg Class"] --> InputList["Input List (indentation levels)"]
    ImportDlg --> StyleCombo["Style Combo Box (line types)"]
    ImportDlg --> LinesPreview["Lines Preview"]
    ImportDlg --> OKCancel["OK/Cancel Buttons"]
    
    InputList -- "Select" --> StyleCombo
    InputList -- "Select" --> LinesPreview
    StyleCombo -- "Change" --> UpdateLineType["Update Line Type"]
    OKCancel -- "OK" --> ReturnDialog["Return to Import Process"]
```

The dialog shows:
- A list of indentation levels found in the document with line counts
- A dropdown to select the screenplay element type for each level
- A preview of lines with the selected indentation
- OK/Cancel buttons to confirm or abort the import

Sources: [trelby/importdlg.py:8-90]()

## XML-based Import

For XML-based formats (FDX, ASTX), the import process follows this pattern:

```mermaid
graph TD
    XMLFile["XML File"] --> LoadFile["Load File"]
    LoadFile --> ParseXML["Parse XML with etree"]
    ParseXML --> ElementMap["Apply Element Map"]
    
    ElementMap --> IterateElements["Iterate Over Elements"]
    IterateElements --> ExtractText["Extract Text"]
    ExtractText --> ProcessSpecial["Process Special Cases"]
    ProcessSpecial --> CreateLines["Create Line Objects"]
    CreateLines --> ReturnLines["Return Line List"]
    
    subgraph "Special Cases"
        Notes["Script Notes"]
        Cont["(CONT'D) Handling"]
        DualDialogue["Dual Dialogue"]
    end
```

The XML importers extract text from the appropriate XML elements and map them to Trelby's line types. They also handle special cases like script notes, continued dialogue, and formatting.

Sources: [trelby/myimport.py:293-384](), [trelby/myimport.py:28-95]()

## Zip-based Import

For formats stored as ZIP archives (Celtx, Fade In), the import process involves:

```mermaid
graph TD
    ZipFile["ZIP File"] --> ExtractContent["Extract Content File"]
    ExtractContent --> ParseContent["Parse Content"]
    ParseContent --> ElementMap["Apply Element Map"]
    ElementMap --> CreateLines["Create Line Objects"]
    CreateLines --> ReturnLines["Return Line List"]
    
    subgraph "Celtx"
        FindScript["Find script-*.html"]
        ParseHTML["Parse HTML"]
    end
    
    subgraph "Fade In"
        ExtractXML["Extract document.xml"]
        ParseXML["Parse XML"]
    end
```

Sources: [trelby/myimport.py:216-290](), [trelby/myimport.py:98-213]()

## Fountain Import

The Fountain importer handles the markdown-like Fountain format with these steps:

```mermaid
graph TD
    FountainFile["Fountain File"] --> LoadFile["Load File"]
    LoadFile --> ImportOptions["Show Import Options"]
    ImportOptions --> PreProcess["Pre-process (fix newlines, remove boneyard)"]
    PreProcess --> CheckTitles["Check for Title Page"]
    CheckTitles --> ProcessLines["Process Lines"]
    
    ProcessLines --> IdentifyLineTypes["Identify Line Types"]
    IdentifyLineTypes --> ApplyMarkdown["Apply/Remove Markdown"]
    ApplyMarkdown --> FixLineBreaks["Fix Line Breaks"]
    FixLineBreaks --> ReturnLines["Return Line List and Titles"]
    
    subgraph "Line Type Detection"
        SceneLine["Scene Headings (. or INT/EXT)"]
        Character["Character (all caps + dialogue)"]
        Transition["Transitions (TO:)"]
        Centered["Centered (> <)"]
        Parenthetical["Parentheticals (())"]
        Note["Notes ([[]])"]
        Section["Sections (#)"]
        Synopsis["Synopsis (=)"]
    end
```

The Fountain importer has the most complex parsing logic, as it needs to identify various elements based on Fountain's markdown-like syntax rules.

Sources: [trelby/myimport.py:387-753]()

## Line Class

The `Line` class is the fundamental data structure used in the import process:

```mermaid
classDiagram
    class Line {
        +int lb
        +int lt
        +str text
        +__init__(lb, lt, text)
        +__str__()
        +__eq__(other)
        +__ne__(other)
        +fromStr(s) static
    }
```

Each import function creates a list of `Line` objects representing the screenplay:
- `lb`: Line break type (e.g., `LB_LAST`, `LB_FORCED`)
- `lt`: Line type (e.g., `ACTION`, `CHARACTER`, `DIALOGUE`)
- `text`: The text content of the line

Sources: [trelby/line.py:9-41]()

## Integration with Screenplay

The import system returns a list of `Line` objects that are integrated into the `Screenplay` data model. From there, the screenplay can be reformatted, edited, and saved in Trelby's native format or exported to other formats.

## Error Handling

The import system includes error handling for various scenarios:
- Empty files
- Invalid file formats
- XML parsing errors
- ZIP extraction failures

Each importer returns `None` if an error occurs, allowing the calling code to handle the failure gracefully.

Sources: [trelby/myimport.py:107-110](), [trelby/myimport.py:382-383](), [trelby/myimport.py:439-441]()

## Testing

The import system includes unit tests that verify the functionality of each importer against test fixtures:
- `testImportCeltx()`: Tests the Celtx importer
- `testImportTextFile()`: Tests the plain text importer with a custom matcher to account for known limitations

Sources: [tests/test_myimport.py:19-79]()

## Known Limitations

Plain text import has some inherent limitations due to the unstructured nature of the source material:
- Case preservation may be unreliable depending on the original export configuration
- Line break types cannot always be reliably detected
- Distinguishing ACTION from SCENE elements may be imperfect

The `TextImportMatcher` class in the tests accounts for these limitations when comparing imported lines to expected results.

Sources: [tests/test_myimport.py:57-76]()

---

