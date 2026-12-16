<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 5 Text Processing & Formatting · fetched 2026-11-12 -->

# Text Processing & Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qml/dialogs/reportconfigurationdialog/editor_MultipleEpisodeSelector.qml
- scrite_icons.qrc
- src/document/formatting.cpp
- src/document/formatting.h
- src/document/screenplaytextdocument.cpp
- src/document/screenplaytextdocument.h
- src/document/transliteration.cpp
- src/document/transliteration.h
- src/interfaces/abstractscreenplaysubsetreport.cpp
- src/interfaces/abstractscreenplaysubsetreport.h
- src/interfaces/abstracttextdocumentexporter.cpp
- src/interfaces/abstracttextdocumentexporter.h

</details>



The Text Processing & Formatting system in Scrite handles the conversion of screenplay content into properly formatted, paginated documents suitable for display, printing, and export. This system manages typography, layout, multi-language support, and document generation across various output formats.

This page provides an overview of the text processing architecture. For detailed information about specific subsystems, see:
- [Formatting System](#5.1) - Core formatting classes and screenplay element styling
- [Text Document Generation](#5.2) - Document rendering and pagination engine  
- [Spell Checking](#5.3) - Integrated spell checking services

## Architecture Overview

The text processing system consists of three main layers: formatting configuration, document generation, and multi-language support.

**Text Processing Architecture**
```mermaid
graph TB
    subgraph "Content Layer"
        SCENE[Scene]
        SCREENPLAY[Screenplay] 
        ELEMENT[SceneElement]
    end
    
    subgraph "Formatting Layer"
        SEF[SceneElementFormat]
        SF[ScreenplayFormat]
        SPL[ScreenplayPageLayout]
        TF[TextFormat]
    end
    
    subgraph "Generation Layer"
        STD[ScreenplayTextDocument]
        QTDOC[QTextDocument]
        INJECTION[InjectionInterface]
    end
    
    subgraph "Language Layer"
        TE[TransliterationEngine]
        TRANS[Transliterator]
        FONTS[Font Management]
    end
    
    subgraph "Output Layer"
        REPORTS[Report Generators]
        EXPORTERS[Document Exporters]
        PRINT[Print System]
    end
    
    SCENE --> SEF
    SCREENPLAY --> SF
    ELEMENT --> SEF
    
    SEF --> STD
    SF --> STD
    SPL --> STD
    TF --> STD
    
    STD --> QTDOC
    INJECTION --> STD
    
    TE --> SF
    TRANS --> STD
    FONTS --> SF
    
    STD --> REPORTS
    STD --> EXPORTERS
    QTDOC --> PRINT
```

Sources: [src/document/formatting.h:35-453](), [src/document/screenplaytextdocument.h:68-387](), [src/document/transliteration.h:41-315]()

## Core Components

### Formatting Classes

The formatting system provides hierarchical style configuration for screenplay elements:

- **`ScreenplayFormat`** - Central formatting coordinator managing element formats, fonts, and page layout
- **`SceneElementFormat`** - Individual formatting rules for each screenplay element type (Action, Character, Dialogue, etc.)
- **`ScreenplayPageLayout`** - Page dimensions, margins, and layout calculations
- **`TextFormat`** - Basic text formatting properties (bold, italic, colors)

**Formatting Class Relationships**
```mermaid
graph TB
    SF[ScreenplayFormat] --> SEF1[SceneElementFormat Action]
    SF --> SEF2[SceneElementFormat Character] 
    SF --> SEF3[SceneElementFormat Dialogue]
    SF --> SEF4[SceneElementFormat Parenthetical]
    SF --> SEF5[SceneElementFormat Shot]
    SF --> SEF6[SceneElementFormat Transition]
    SF --> SEF7[SceneElementFormat Heading]
    
    SF --> SPL[ScreenplayPageLayout]
    SF --> TE[TransliterationEngine]
    
    SEF1 --> QTF1[QTextCharFormat]
    SEF1 --> QBF1[QTextBlockFormat]
    SEF2 --> QTF2[QTextCharFormat] 
    SEF2 --> QBF2[QTextBlockFormat]
    
    SPL --> MARGINS[Page Margins]
    SPL --> RESOLUTION[DPI Resolution]
    SPL --> PAPERSIZE[Paper Size]
```

Sources: [src/document/formatting.h:314-453](), [src/document/formatting.cpp:91-177]()

### Document Generation Engine

The `ScreenplayTextDocument` class serves as the primary document generation engine, converting screenplay content into formatted `QTextDocument` objects:

**Document Generation Flow**
```mermaid
graph LR
    SCREENPLAY[Screenplay] --> STD[ScreenplayTextDocument]
    FORMAT[ScreenplayFormat] --> STD
    
    STD --> LOAD[loadScreenplay]
    LOAD --> ELEMENT_LOOP[Process Elements]
    
    ELEMENT_LOOP --> SCENE_FRAME[Create Text Frames]
    ELEMENT_LOOP --> FORMAT_BLOCKS[Format Text Blocks]
    ELEMENT_LOOP --> INJECT[Apply Injections]
    
    SCENE_FRAME --> QTDOC[QTextDocument]
    FORMAT_BLOCKS --> QTDOC
    INJECT --> QTDOC
    
    QTDOC --> PAGINATION[Calculate Page Boundaries]
    QTDOC --> TIMING[Calculate Timing]
    
    PAGINATION --> OUTPUT[Formatted Output]
    TIMING --> OUTPUT
```

Sources: [src/document/screenplaytextdocument.cpp:196-350](), [src/document/screenplaytextdocument.cpp:285-350]()

## Multi-Language Support

The text processing system includes comprehensive multi-language support through the `TransliterationEngine`:

- **Language Detection** - Automatic script detection and font assignment
- **Text Transliteration** - Conversion between writing systems using PhTranslateLib
- **Font Management** - Language-specific font loading and application
- **Input Method Integration** - System text input source coordination

The engine supports 12 languages including English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Gujarati, Marathi, Oriya, Punjabi, and Sanskrit.

Sources: [src/document/transliteration.cpp:75-141](), [src/document/transliteration.h:53-66]()

## Document Rendering Features

The text processing system supports extensive document customization options:

| Feature | Purpose | Configuration Class |
|---------|---------|-------------------|
| Title Page Generation | Cover page with screenplay metadata | `ScreenplayTextDocument` |
| Scene Numbers | Automatic scene numbering | `ScreenplayTextDocument` |
| Page Breaks | Scene and act pagination control | `ScreenplayElement` |
| Character Highlighting | Visual emphasis for specific characters | `ScreenplayTextDocument` |
| Synopsis Integration | Scene synopsis inclusion | `ScreenplayTextDocument` |
| Comments Integration | Scene comments display | `ScreenplayTextDocument` |
| Multi-column Layout | Two-column report formatting | Report generators |
| Watermarks | Document protection features | `QTextDocumentPagedPrinter` |

Sources: [src/document/screenplaytextdocument.h:99-194](), [src/interfaces/abstractscreenplaysubsetreport.h:26-185]()

## Integration with Export System

The text processing system integrates with Scrite's export and reporting infrastructure through injection interfaces:

**Export Integration Architecture**
```mermaid
graph TB
    STD[ScreenplayTextDocument] --> INJECTION[AbstractScreenplayTextDocumentInjectionInterface]
    
    INJECTION --> REPORTS[AbstractScreenplaySubsetReport]
    INJECTION --> EXPORTS[AbstractTextDocumentExporter]
    
    REPORTS --> PDF_REPORT[PDF Reports]
    REPORTS --> HTML_REPORT[HTML Reports]  
    REPORTS --> ODT_REPORT[ODT Reports]
    
    EXPORTS --> PDF_EXPORT[PDF Export]
    EXPORTS --> HTML_EXPORT[HTML Export]
    EXPORTS --> FOUNTAIN[Fountain Export]
    EXPORTS --> FDX[Final Draft Export]
    
    PDF_REPORT --> PRINTER[QTextDocumentPagedPrinter]
    PDF_EXPORT --> PRINTER
```

Sources: [src/document/screenplaytextdocument.h:33-62](), [src/interfaces/abstractscreenplaysubsetreport.h:20-25](), [src/interfaces/abstracttextdocumentexporter.h:20-24]()

## Performance Considerations

The text processing system includes several performance optimizations:

- **Lazy Loading** - Document generation triggered only when needed via `loadScreenplayLater()`
- **Incremental Updates** - Scene-level change tracking and selective regeneration
- **Format Caching** - Cached `QTextBlockFormat` and `QTextCharFormat` objects to avoid repeated creation
- **Progress Reporting** - Long-running operations provide progress feedback via `ProgressReport`

Sources: [src/document/screenplaytextdocument.cpp:286-294](), [src/document/formatting.cpp:314-355](), [src/document/screenplaytextdocument.cpp:195-217]()

---

