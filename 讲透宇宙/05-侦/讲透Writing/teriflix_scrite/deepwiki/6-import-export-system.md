<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 6 Import/Export System · fetched 2026-11-12 -->

# Import/Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/sonnet/sonnet/src/core/guesslanguage.cpp
- qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml
- qml/screenplay/ScreenplayBreakElementsContextMenu.qml
- qml/screenplay/ScreenplaySceneElementsContextMenu.qml
- src/exporters/fountainexporter.cpp
- src/exporters/fountainexporter.h
- src/exporters/htmlexporter.h
- src/exporters/odtexporter.h
- src/exporters/textexporter.cpp
- src/exporters/textexporter.h
- src/importers/fountainimporter.cpp
- src/importers/fountainimporter.h
- src/importers/htmlimporter.cpp
- src/interfaces/abstractexporter.cpp
- src/interfaces/abstractexporter.h
- src/interfaces/abstractimporter.cpp
- src/interfaces/abstractimporter.h
- src/interfaces/abstractreportgenerator.cpp
- src/utils/fountain.cpp
- src/utils/fountain.h

</details>



The Import/Export System handles reading screenplay files from external formats into Scrite's internal document model, and writing Scrite documents to various external formats. This system also encompasses report generation capabilities that can export structured information and statistics from screenplays.

For information about the document model that this system operates on, see [Document System](#4). For details about text processing and formatting that supports import/export operations, see [Text Processing & Formatting](#5).

## Architecture Overview

The import/export system is built around a plugin-style architecture using abstract base classes that define common interfaces for different types of I/O operations. The system supports three main categories of operations:

- **Import Operations**: Converting external formats into Scrite's document model
- **Export Operations**: Converting Scrite documents to external formats  
- **Report Generation**: Creating formatted reports and statistics from screenplay data

```mermaid
graph TB
    subgraph "Abstract Framework"
        AIO["AbstractDeviceIO<br/>Base I/O Class"]
        AI["AbstractImporter<br/>Import Interface"] 
        AE["AbstractExporter<br/>Export Interface"]
        ARG["AbstractReportGenerator<br/>Report Interface"]
    end
    
    subgraph "Format Handlers"
        FI["FountainImporter"]
        HI["HtmlImporter"]
        FE["FountainExporter"] 
        HE["HtmlExporter"]
        TE["TextExporter"]
        OE["OdtExporter"]
    end
    
    subgraph "Report Generators"
        RG1["SceneListReport"]
        RG2["StatisticsReport"] 
        RG3["TwoColumnReport"]
        RG4["StructureExporter"]
    end
    
    subgraph "Core Engine"
        FP["Fountain::Parser"]
        FW["Fountain::Writer"]
        STD["ScreenplayTextDocument"]
    end
    
    subgraph "Document Model"
        DOC["ScriteDocument"]
        SCRIPT["Screenplay"]
        STRUCT["Structure"]
    end
    
    AIO --> AI
    AIO --> AE
    AIO --> ARG
    
    AI --> FI
    AI --> HI
    AE --> FE
    AE --> HE
    AE --> TE
    AE --> OE
    ARG --> RG1
    ARG --> RG2
    ARG --> RG3
    ARG --> RG4
    
    FI --> FP
    FE --> FW
    ARG --> STD
    
    AI --> DOC
    AE --> DOC
    ARG --> DOC
    DOC --> SCRIPT
    DOC --> STRUCT
```

**Sources:** [src/interfaces/abstractimporter.h](), [src/interfaces/abstractexporter.h](), [src/interfaces/abstractreportgenerator.cpp](), [src/utils/fountain.h]()

## Import/Export Framework

### AbstractDeviceIO Base Class

All import, export, and report generation classes inherit from `AbstractDeviceIO`, which provides common infrastructure for file I/O operations, progress reporting, and error handling.

```mermaid
classDiagram
    class AbstractDeviceIO {
        +ScriteDocument* document()
        +QString fileName()
        +ProgressReport* progress()
        +ErrorReport* error()
        +setDocument(ScriteDocument*)
        +setFileName(QString)
    }
    
    class AbstractImporter {
        +QString format()
        +QString nameFilters()
        +bool featureEnabled()
        +bool read()
        +bool canImport(QString)
        #bool doImport(QIODevice*)
        #Scene* createScene(QString)
        #SceneElement* addSceneElement()
    }
    
    class AbstractExporter {
        +QString format()
        +QString nameFilters() 
        +bool featureEnabled()
        +bool write(Target)
        +bool canCopyToClipboard()
        +bool canBundleFonts()
        #bool doExport(QIODevice*)
    }
    
    class AbstractReportGenerator {
        +QString title()
        +QString description()
        +QIcon icon()
        +Format format()
        +bool generate()
        +setWatermark(QString)
        +setComment(QString)
        #bool doGenerate(QTextDocument*)
    }
    
    AbstractDeviceIO <|-- AbstractImporter
    AbstractDeviceIO <|-- AbstractExporter
    AbstractDeviceIO <|-- AbstractReportGenerator
```

**Sources:** [src/interfaces/abstractimporter.cpp:25-55](), [src/interfaces/abstractexporter.cpp:23-89](), [src/interfaces/abstractreportgenerator.cpp:34-120]()

### Feature Management and Authentication

The system includes feature-based access control that requires user authentication for import/export operations:

| Component | Feature Check | Authentication Required |
|-----------|---------------|------------------------|
| `AbstractImporter` | `Scrite::ImportFeature` + specific format | Yes |
| `AbstractExporter` | `Scrite::ExportFeature` + specific format | Yes |
| `AbstractReportGenerator` | `Scrite::ReportFeature` + specific report | Yes |

**Sources:** [src/interfaces/abstractimporter.cpp:44-55](), [src/interfaces/abstractexporter.cpp:52-62](), [src/interfaces/abstractreportgenerator.cpp:82-92]()

## Format Handlers

### Fountain Format Support

The Fountain format is a plain-text markup for screenplays. Scrite provides comprehensive support through dedicated parser and writer classes:

```mermaid
graph LR
    subgraph "Fountain Processing Pipeline"
        FT["Fountain Text"]
        FP["Fountain::Parser"]
        FE_ELM["Fountain::Element[]"]
        SD["ScriteDocument"]
        FW["Fountain::Writer"]
        
        FT --> FP
        FP --> FE_ELM
        FE_ELM --> SD
        SD --> FW
        FW --> FT
    end
    
    subgraph "Element Types"
        SH["SceneHeading"]
        ACT["Action"] 
        CHAR["Character"]
        DIAL["Dialogue"]
        PAREN["Parenthetical"]
        TRANS["Transition"]
        SHOT["Shot"]
    end
    
    FE_ELM --> SH
    FE_ELM --> ACT
    FE_ELM --> CHAR
    FE_ELM --> DIAL
    FE_ELM --> PAREN
    FE_ELM --> TRANS
    FE_ELM --> SHOT
```

The `Fountain::Parser` class processes Fountain syntax with configurable options:

| Option | Purpose |
|--------|---------|
| `IgnoreLeadingWhitespaceOption` | Remove leading whitespace from lines |
| `IgnoreTrailingWhiteSpaceOption` | Remove trailing whitespace from lines |
| `JoinAdjacentElementOption` | Merge adjacent elements of same type |
| `ResolveEmphasisOption` | Process **bold**, *italic*, _underline_ markup |

**Sources:** [src/utils/fountain.cpp:109-188](), [src/utils/fountain.h:86-98](), [src/importers/fountainimporter.cpp:66-157]()

### HTML Import Support

The `HtmlImporter` processes HTML files with specific class-based element identification:

```mermaid
graph TB
    HTML["HTML Document"]
    BODY["&lt;body&gt; element"]
    PARAS["&lt;p&gt; elements"]
    
    subgraph "CSS Class Mapping"
        H["class='heading' → SceneHeading"]
        A["class='action' → Action"]
        C["class='character' → Character"] 
        D["class='dialog' → Dialogue"]
        P["class='parenthetical' → Parenthetical"]
        S["class='shot' → Shot"]
        T["class='transition' → Transition"]
    end
    
    HTML --> BODY
    BODY --> PARAS
    PARAS --> H
    PARAS --> A
    PARAS --> C
    PARAS --> D
    PARAS --> P
    PARAS --> S
    PARAS --> T
```

**Sources:** [src/importers/htmlimporter.cpp:81-135]()

### Export Format Options

Multiple export formats are supported with different capabilities:

| Exporter | Format | Copy to Clipboard | Bundle Fonts | Configuration Required |
|----------|--------|-------------------|--------------|----------------------|
| `FountainExporter` | `.fountain` | ✓ | ✗ | ✗ |
| `TextExporter` | `.txt` | ✓ | ✗ | ✓ |
| `HtmlExporter` | `.html` | ✗ | ✓ | ✓ |
| `OdtExporter` | `.odt` | ✗ | ✗ | ✓ |

**Sources:** [src/exporters/fountainexporter.h:45-47](), [src/exporters/textexporter.h:31-33](), [src/exporters/htmlexporter.h:45-46]()

## Report Generation System

### Report Generation Architecture

Reports are generated through a two-stage process: document generation and format output:

```mermaid
graph TB
    subgraph "Input Data"
        DOC["ScriteDocument"]
        SCRIPT["Screenplay"]
        CONFIG["Report Configuration"]
    end
    
    subgraph "Generation Process"
        ARG["AbstractReportGenerator"]
        TXT_DOC["QTextDocument"]
        STD["ScreenplayTextDocument"]
    end
    
    subgraph "Output Formats"  
        PDF["PDF Output<br/>(QPdfWriter/QPrinter)"]
        ODT["ODT Output<br/>(QTextDocumentWriter)"]
    end
    
    subgraph "Rendering Pipeline"
        QTDPP["QTextDocumentPagedPrinter"]
        HEADER["Header Configuration"]
        FOOTER["Footer Configuration"] 
        WATERMARK["Watermark Configuration"]
    end
    
    DOC --> ARG
    SCRIPT --> ARG
    CONFIG --> ARG
    ARG --> TXT_DOC
    ARG --> STD
    
    TXT_DOC --> PDF
    TXT_DOC --> ODT
    
    PDF --> QTDPP
    QTDPP --> HEADER
    QTDPP --> FOOTER
    QTDPP --> WATERMARK
```

**Sources:** [src/interfaces/abstractreportgenerator.cpp:160-287]()

### Report Configuration System

Reports support dynamic configuration through a form-based system using Qt's meta-object properties and class info annotations:

```cpp
// Example configuration annotations
Q_CLASSINFO("maxLettersPerLine_FieldLabel", "Number of characters per line:")
Q_CLASSINFO("maxLettersPerLine_FieldEditor", "IntegerSpinBox")
Q_CLASSINFO("maxLettersPerLine_FieldMinValue", "30")
Q_CLASSINFO("maxLettersPerLine_FieldMaxValue", "150")
```

The configuration system supports multiple editor types including:
- `CheckBox` for boolean options
- `IntegerSpinBox` for numeric ranges
- `MultipleSceneSelector` for scene selection
- `ComboBox` for enumerated choices

**Sources:** [src/interfaces/abstractreportgenerator.cpp:289-314](), [qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml:33-256]()

### Scene Selection and Filtering

Reports can be configured to include specific scenes based on multiple criteria:

```mermaid
graph TB
    subgraph "Scene Selection Criteria"
        LOC_TYPE["Location Type Filter<br/>(INT, EXT, etc.)"]
        LOCATION["Location Filter<br/>(Specific locations)"]
        MOMENT["Moment Filter<br/>(DAY, NIGHT, etc.)"]
        EPISODE["Episode Filter<br/>(Episode numbers)"]
    end
    
    subgraph "Selection Process"
        FILTER["Scene Filter Logic"]
        INDEX["Element Index Selection"]
        CONFIG["Report Configuration"]
    end
    
    LOC_TYPE --> FILTER
    LOCATION --> FILTER
    MOMENT --> FILTER
    EPISODE --> FILTER
    
    FILTER --> INDEX
    INDEX --> CONFIG
```

**Sources:** [qml/dialogs/reportconfigurationdialog/editor_MultipleSceneSelector.qml:136-175]()

## Integration with Document System

### Document Access Patterns

The import/export system integrates deeply with Scrite's document model:

| Operation | Document Access | Structure Modification | Screenplay Modification |
|-----------|----------------|----------------------|------------------------|
| Import | `document()->reset()` | Creates `StructureElement`s | Creates `ScreenplayElement`s |
| Export | Read-only access | Read-only | Read-only |
| Report Generation | Read-only access | Read-only | Read-only |

**Sources:** [src/interfaces/abstractimporter.cpp:82-124](), [src/interfaces/abstractimporter.cpp:143-182]()

### Canvas Configuration for Imports

When importing screenplays, the system automatically configures the visual canvas to accommodate the imported structure:

```cpp
void AbstractImporter::configureCanvas(int nrBlocks)
{
    Structure *structure = this->document()->structure();
    const qreal requiredSpace = nrBlocks * elementYSpacing + canvasSpaceBuffer;
    if (structure->canvasHeight() < requiredSpace) {
        structure->setCanvasWidth(requiredSpace);
        structure->setCanvasHeight(requiredSpace);
    }
}
```

**Sources:** [src/interfaces/abstractimporter.cpp:133-141]()

### Error Handling and Progress Reporting

All I/O operations provide comprehensive error reporting and progress tracking:

```mermaid
graph TB
    subgraph "Error Management"
        ER["ErrorReport"]
        ERR_MSG["Error Messages"]
        ERR_CLEAR["error()->clear()"]
    end
    
    subgraph "Progress Tracking"
        PR["ProgressReport"] 
        PROG_START["progress()->start()"]
        PROG_TICK["progress()->tick()"]
        PROG_FINISH["progress()->finish()"]
        PROG_TEXT["progress()->setProgressText()"]
    end
    
    subgraph "I/O Operations"
        IMPORT["Import Process"]
        EXPORT["Export Process"]
        REPORT["Report Generation"]
    end
    
    IMPORT --> ER
    EXPORT --> ER
    REPORT --> ER
    
    IMPORT --> PR
    EXPORT --> PR
    REPORT --> PR
```

**Sources:** [src/interfaces/abstractimporter.cpp:64-125](), [src/interfaces/abstractexporter.cpp:97-169](), [src/interfaces/abstractreportgenerator.cpp:130-287]()

---

