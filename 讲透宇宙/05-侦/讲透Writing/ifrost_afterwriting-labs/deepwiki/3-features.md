<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 3 Features · fetched 2026-11-12 -->

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- afterwriting.zip
- bundle/js/afterwriting.js
- html/afterwriting.html
- html/index.html
- index.html
- js/utils/common.js
- js/utils/pdfmaker.js
- package-lock.json
- package.json

</details>



This document provides an overview of the core features available in afterwriting-labs, an open-source tool for processing and converting Fountain screenplays into industry-standard PDF documents. It covers the main components and capabilities of the application, including screenplay editing, PDF generation, text analysis, and storage options. For information about the architectural design, see [Core Architecture](#2).

## Core Features Overview

Afterwriting-labs offers a comprehensive set of features designed for screenwriters, providing tools to write, format, and analyze screenplays.

```mermaid
graph TD
    subgraph "Feature Groups"
        A["PDF Generation"] --> A1["Standard Screenplay Format"]
        A --> A2["Custom Formatting Options"]
        A --> A3["Title Page Generation"]
        A --> A4["Page Numbering"]
        A --> A5["Scene Numbering"]
        A --> A6["Watermarks"]
        
        B["Fountain Processing"] --> B1["Syntax Highlighting"]
        B --> B2["Screenplay Elements Recognition"]
        B --> B3["Text Formatting"]
        
        C["Statistics & Analysis"] --> C1["Scene Length"]
        C --> C2["Page Count"]
        C --> C3["Dialogue Distribution"]
        C --> C4["Character Analysis"]
        
        D["Storage Options"] --> D1["Local Files"]
        D --> D2["Dropbox Integration"]
        D --> D3["Google Drive Integration"]
        
        E["User Interface"] --> E1["Editor"]
        E --> E2["PDF Preview"]
        E --> E3["Settings Management"]
        E --> E4["Statistics View"]
    end
```

Sources: 
- [package.json:1-87]()
- [html/index.html:1-21]()
- [js/utils/pdfmaker.js:1-506]()

## Fountain Format Processing

Afterwriting-labs provides comprehensive support for the Fountain screenplay markup syntax, enabling writers to focus on content rather than formatting.

### Fountain Syntax Support

The application recognizes and processes all standard Fountain syntax elements:

| Element Type | Fountain Syntax | Description |
|--------------|-----------------|-------------|
| Scene Heading | INT. LOCATION - TIME | Automatically recognized when starting with INT., EXT., etc. |
| Action | Regular text | Default paragraph type |
| Character | NAME (centered, uppercase) | Automatically recognized when centered and in uppercase |
| Dialogue | Text following character | Automatically formatted with proper indentation |
| Parenthetical | (text in parentheses) | Direction for actors, formatted appropriately |
| Transitions | > FADE OUT | Moves to right margin |
| Notes | [[note text]] | Can be formatted differently in output |
| Sections | #, ##, ### Section text | Hierarchical organization |
| Dual Dialogue | Character^ | Creates side-by-side dialogue |

Sources:
- [js/utils/pdfmaker.js:99-154]()
- [js/utils/pdfmaker.js:391-483]()

## PDF Generation

One of the most powerful features of afterwriting-labs is its PDF generation capability, which transforms Fountain text into professionally formatted screenplay documents.

```mermaid
graph LR
    subgraph "PDF Generation Pipeline"
        FountainText["Fountain Text"]
        PDFMakerInit["PDF Initialization"]
        TextProcessing["Text Processing"]
        FormatApply["Format Application"]
        PDFOutput["Final PDF"]
        
        FountainText --> PDFMakerInit
        PDFMakerInit --> TextProcessing
        TextProcessing --> FormatApply
        FormatApply --> PDFOutput
    end
    
    subgraph "PDF Features"
        TitlePage["Title Page"]
        PageNumbering["Page Numbering"]
        SceneHeaders["Scene Headers"]
        DialogueFormat["Dialogue Formatting"]
        TextEmphasis["Text Emphasis"]
        HeaderFooter["Headers & Footers"]
        Watermarks["Watermarks"]
        SceneContinuations["Scene Continuations"]
    end
    
    PDFOutput --> TitlePage
    PDFOutput --> PageNumbering
    PDFOutput --> SceneHeaders
    PDFOutput --> DialogueFormat
    PDFOutput --> TextEmphasis
    PDFOutput --> HeaderFooter
    PDFOutput --> Watermarks
    PDFOutput --> SceneContinuations
```

Sources:
- [js/utils/pdfmaker.js:48-175]()
- [js/utils/pdfmaker.js:189-496]()

### Title Page Generation

The PDF generator creates professional title pages with customizable elements:

- Title (automatically capitalized)
- Author information
- Contact details
- Copyright information
- Registration numbers
- Positioning of information on left and right sides

```javascript
// Title page element positioning
title_page_main(parsed, 'title', {
    capitalize: true
});
title_page_main();
title_page_main();
title_page_main(parsed, 'credit');
title_page_main();
title_page_main(parsed, 'author');
```

Sources:
- [js/utils/pdfmaker.js:177-276]()

### Screenplay Formatting

The PDF generator applies industry-standard formatting rules:

- Scene headings (optionally emboldened or underlined)
- Action paragraphs
- Character names (automatically capitalized)
- Dialogue with proper indentation
- Parentheticals
- Transitions
- Centered text
- Notes (with optional styling)

Sources:
- [js/utils/pdfmaker.js:395-483]()

### Text Formatting

The generator supports text emphasis within the script:

- **Bold text** (using `**text**` in Fountain)
- *Italic text* (using `*text*` in Fountain)
- _Underlined text_ (using `_text_` in Fountain)
- Combinations of formatting (e.g., ***bold italic***)
- Colored notes (using `[[note text]]`)

Sources:
- [js/utils/pdfmaker.js:99-154]()

### Page Features

The PDF generator includes professional page management features:

- Automatic page breaks
- Page numbering
- Custom headers and footers
- Scene continuations ("CONTINUED" text at page breaks)
- Watermarks
- Scene numbers (left, right, or both margins)
- Section numbering and hierarchical indentation

Sources:
- [js/utils/pdfmaker.js:283-493]()

## Storage Integration

Afterwriting-labs provides multiple options for saving and loading screenplays.

```mermaid
graph TD
    subgraph "Storage System"
        Editor["Editor Component"]
        StorageController["Storage Controller"]
        
        StorageController --> LocalStorage["Local Storage"]
        StorageController --> DropboxAPI["Dropbox API"]
        StorageController --> GoogleDriveAPI["Google Drive API"]
        
        Editor --> StorageController
    end
    
    subgraph "File Operations"
        SaveOperation["Save Operation"]
        LoadOperation["Load Operation"]
        AutoSave["Auto Save"]
        
        SaveOperation --> StorageController
        LoadOperation --> StorageController
        AutoSave --> SaveOperation
    end
```

Sources:
- [package.json:74-85]()

### Local Storage

The application can save and load files from:
- Browser's localStorage (for web application)
- Local filesystem (for CLI and offline use)
- Downloaded files (for web application)

### Cloud Storage

Afterwriting-labs integrates with popular cloud storage services:

- **Dropbox Integration**: Allows direct saving and loading from Dropbox accounts
- **Google Drive Integration**: Enables seamless integration with Google Drive

Sources:
- [package.json:74-85]()

## User Interface Components

The application provides a comprehensive user interface for all aspects of screenplay creation and processing.

```mermaid
graph TD
    subgraph "User Interface Components"
        MainInterface["Main Interface"]
        
        MainInterface --> Editor["Editor"]
        MainInterface --> Preview["PDF Preview"]
        MainInterface --> Stats["Statistics View"]
        MainInterface --> Settings["Settings Panel"]
        MainInterface --> FileIO["File Operations Panel"]
        
        Editor --> EditorFeatures["Syntax Highlighting<br/>Auto-completion<br/>Format Recognition"]
        Preview --> PreviewFeatures["Real-time PDF Preview<br/>Page Navigation<br/>Zoom Controls"]
        Stats --> StatsFeatures["Page Count<br/>Scene Statistics<br/>Character Analysis<br/>Dialogue Distribution"]
        Settings --> SettingsFeatures["PDF Options<br/>Editor Preferences<br/>Theme Selection"]
        FileIO --> FileOperations["Open<br/>Save<br/>Export<br/>Cloud Integration"]
    end
```

Sources:
- [html/index.html:1-21]()
- [html/afterwriting.html:1-19]()

### Editor

The screenplay editor provides a distraction-free writing environment with:

- Fountain syntax highlighting
- Auto-recognition of screenplay elements
- Real-time formatting
- Auto-save capability
- Keyboard shortcuts

### PDF Preview

The application offers immediate PDF preview functionality:

- Real-time rendering of screenplay as formatted PDF
- Page navigation
- Zoom controls
- Page display options

### Statistics and Analysis

The statistics feature provides valuable insights into the screenplay:

- Page count and scene count
- Dialogue distribution by character
- Scene length analysis
- Character interactions
- Location usage

## Deployment Options

Afterwriting-labs can be used in multiple ways to fit various workflows.

### Web Application

The web application offers a full-featured interface accessible from any modern browser:

- No installation required
- Cross-platform compatibility
- Cloud storage integration
- Real-time preview

Sources:
- [html/index.html:1-21]()
- [html/afterwriting.html:1-19]()

### Command Line Interface

The application also provides a command-line interface for automation and integration:

- Direct PDF generation from Fountain files
- Batch processing capability
- Integration with other tools and scripts
- Silent mode for automation

```
afterwriting [options] [fountain-file]
```

Sources:
- [package.json:16-19]()

## Configuration Options

Afterwriting-labs offers extensive configuration options to customize the behavior and output.

### PDF Settings

- Paper size (Letter/A4)
- Font selection and size
- Margin control
- Page number placement
- Scene number options (none/left/right/both)
- Custom headers and footers
- Watermark text

### Editor Settings

- Theme selection (light/dark)
- Font preferences
- Auto-save interval
- Syntax highlighting options
- Keyboard shortcuts

Sources:
- [js/utils/pdfmaker.js:48-74]()
- [js/utils/common.js:1-8]()

## Conclusion

Afterwriting-labs provides a comprehensive set of features for screenwriters, from writing and editing to formatting and analysis. Its flexible deployment options and extensive configuration capabilities make it suitable for a wide range of users and workflows.

---

