<!-- source: DeepWiki mcp.deepwiki.com · repo hiroi-sora/Umi-OCR · page 4 OCR Features · fetched 2026-11-19 -->

# OCR Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/py_src/mission/mission.py](UmiOCR-data/py_src/mission/mission.py)
- [UmiOCR-data/py_src/mission/mission_ocr.py](UmiOCR-data/py_src/mission/mission_ocr.py)
- [UmiOCR-data/py_src/server/doc_server.py](UmiOCR-data/py_src/server/doc_server.py)
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py](UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py)
- [UmiOCR-data/py_src/utils/thread_pool.py](UmiOCR-data/py_src/utils/thread_pool.py)
- [UmiOCR-data/py_src/utils/utils.py](UmiOCR-data/py_src/utils/utils.py)

</details>



This page provides a comprehensive overview of the core OCR (Optical Character Recognition) functionality in Umi-OCR. It covers the main OCR modes, the processing pipeline, and key OCR capabilities. For specific implementation details of each OCR mode, see their respective dedicated pages ([Screenshot OCR](#4.1), [Batch OCR](#4.2), [Document OCR](#4.3), and [QR Code Processing](#4.4)).

## OCR System Architecture

Umi-OCR implements a mission-based architecture for OCR processing. This approach allows for efficient handling of various types of OCR requests with a unified processing pipeline.

### Mission System for OCR

The OCR functionality is built on a mission management system that handles task queuing, execution, and callback management.

```mermaid
classDiagram
    class Mission {
        -_msnInfoDict
        -_msnListDict
        -_msnPausedDict
        +addMissionList(msnInfo, msnList)
        +stopMissionList(msnIDs)
        +pauseMissionList(msnIDs)
        +resumeMissionList(msnIDs)
        +getMissionListsLength()
        +addMissionWait(argd, msnList)
        #msnPreTask(msnInfo)
        #msnTask(msnInfo, msn)
    }
    
    class MissionOCR {
        -_apiKey
        -_api
        +addMissionList(msnInfo, msnList)
        +msnPreTask(msnInfo)
        +msnTask(msnInfo, msn)
        +getStatus()
        +setApi(apiKey, info)
        -_dictShortKey(d)
        +getLocalOptions()
    }
    
    Mission <|-- MissionOCR
```

Sources: [UmiOCR-data/py_src/mission/mission.py](), [UmiOCR-data/py_src/mission/mission_ocr.py]()

The base `Mission` class provides core functionality for managing task queues, while `MissionOCR` extends it with OCR-specific capabilities. This design allows for:

- **Asynchronous processing**: OCR tasks run in the background without blocking the UI
- **Task management**: Tasks can be paused, resumed, or stopped
- **Prioritization**: Different task queues can be scheduled in sequential or round-robin modes
- **Status tracking**: Progress information is available for UI updates

### OCR Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        Screenshot["Screenshot"]
        ImageFiles["Image Files"]
        Documents["PDF/Documents"]
        QRCodes["QR Codes"]
    end
    
    subgraph "Mission Management"
        MissionCtrl["MissionOCR"]
        TaskQueue["Task Queue Management"]
    end
    
    subgraph "OCR Processing"
        OCREngine["OCR Engine API"]
        TBPU["Text Block Post-Processing"]
    end
    
    subgraph "Output Formats"
        TextOutput["Text"]
        CSV["CSV/Excel"]
        JSON["JSON/JSONL"]
        PDF["Searchable PDF"]
    end
    
    Screenshot --> MissionCtrl
    ImageFiles --> MissionCtrl
    Documents --> MissionCtrl
    QRCodes --> MissionCtrl
    
    MissionCtrl --> TaskQueue
    TaskQueue --> OCREngine
    OCREngine --> TBPU
    
    TBPU --> TextOutput
    TBPU --> CSV
    TBPU --> JSON
    TBPU --> PDF
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py](), [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py]()

This pipeline demonstrates how OCR requests flow through the system:

1. Input is collected from various sources
2. The mission controller queues tasks
3. Tasks are processed by the OCR engine
4. Text block post-processing organizes the results
5. Results are formatted for output

## OCR Modes

Umi-OCR provides four main OCR modes to handle different types of content recognition needs.

### Screenshot OCR

Screenshot OCR enables capturing screen content and extracting text from it.

```mermaid
flowchart TB
    subgraph "User Interaction"
        Hotkey["Hotkey Trigger"]
        Clipboard["Clipboard Paste"]
    end
    
    subgraph "ScreenshotOCR Class"
        ScreenOCR["ScreenshotOCR.py"]
        ocrImgID["ocrImgID()"]
        _msnImage["_msnImage()"]
    end
    
    subgraph "Processing"
        PixmapProvider["PixmapProvider"]
        MissionOCR["MissionOCR"]
        Callbacks["OCR Callbacks"]
    end
    
    Hotkey --> ScreenOCR
    Clipboard --> ScreenOCR
    
    ScreenOCR --> ocrImgID
    ocrImgID --> PixmapProvider
    PixmapProvider --> _msnImage
    _msnImage --> MissionOCR
    MissionOCR --> Callbacks
```

Sources: [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py]()

Key features:
- Hotkey activation for screen area selection
- Clipboard integration for pasting images
- Preview of captured content
- Interactive text selection from results
- Support for mathematical formula recognition

### Batch OCR

Batch OCR allows processing multiple image files in a single operation.

```mermaid
flowchart TB
    subgraph "Input"
        ImageFiles["Image Files (.jpg, .png, .bmp, etc.)"]
    end
    
    subgraph "Processing"
        MissionOCR["MissionOCR"]
        ConfigOptions["OCR Configuration"]
        IgnoreArea["Ignore Areas"]
    end
    
    subgraph "Output"
        TXT["TXT Files"]
        JSONL["JSONL Files"]
        MD["Markdown Files"]
        CSV["CSV (Excel) Files"]
    end
    
    ImageFiles --> MissionOCR
    ConfigOptions --> MissionOCR
    IgnoreArea --> MissionOCR
    
    MissionOCR --> TXT
    MissionOCR --> JSONL
    MissionOCR --> MD
    MissionOCR --> CSV
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py]()

Key features:
- Support for various image formats: JPG, PNG, WEBP, BMP, TIFF, etc.
- Multiple output formats: TXT, JSONL, MD, CSV (Excel)
- No limit on batch size
- Ability to exclude specific areas from recognition (ignore areas)
- Auto shutdown/sleep on completion

### Document OCR

Document OCR processes PDF and other document formats to extract text or create searchable documents.

```mermaid
flowchart TB
    subgraph "Input"
        PDF["PDF Files"]
        XPS["XPS Files"]
        EPUB["EPUB/MOBI/FB2/CBZ"]
    end
    
    subgraph "Processing"
        DocServer["doc_server.py"]
        MissionDOC["MissionDOC"]
        ExtractionModes["Extraction Modes:
        - Mixed OCR/Text
        - Full Page OCR
        - Image Only OCR
        - Text Only Copy"]
    end
    
    subgraph "Output"
        SearchablePDF["Searchable PDF"]
        TextOutput["Text Files"]
        JsonlOutput["JSONL Output"]
    end
    
    PDF --> DocServer
    XPS --> DocServer
    EPUB --> DocServer
    
    DocServer --> MissionDOC
    ExtractionModes --> MissionDOC
    
    MissionDOC --> SearchablePDF
    MissionDOC --> TextOutput
    MissionDOC --> JsonlOutput
```

Sources: [UmiOCR-data/py_src/server/doc_server.py]()

Key features:
- Support for PDF, XPS, EPUB, MOBI, FB2, CBZ
- Multiple extraction modes for mixed content documents
- Searchable PDF output
- Page range selection
- Ignore area functionality for headers/footers
- Password protection support

### QR Code Processing

QR Code functionality for scanning and generating QR codes and barcodes.

```mermaid
flowchart TB
    subgraph "Scanning"
        ImageInput["Image with QR/Barcode"]
        Scanner["QR/Barcode Scanner"]
        DecodedText["Decoded Text"]
    end
    
    subgraph "Generation"
        TextInput["Input Text"]
        Generator["QR Code Generator"]
        QROutput["Generated QR Code"]
        Protocols["19 Supported Protocols"]
    end
    
    ImageInput --> Scanner
    Scanner --> DecodedText
    
    TextInput --> Generator
    Protocols --> Generator
    Generator --> QROutput
```

Sources: [README.md:168-234]()

Key features:
- Scanning QR codes and barcodes from images
- Support for 19 protocols including QRCode, DataMatrix, PDF417, etc.
- Generate QR codes with configurable parameters
- Multi-code detection within a single image
- Error correction level configuration

## Common OCR Features

### Text Block Post-Processing

Text Block Post-Processing Unit (TBPU) is a key component that organizes OCR results into readable text.

```mermaid
flowchart LR
    subgraph "OCR Engine Output"
        RawBlocks["Raw Text Blocks
        with Coordinates"]
    end
    
    subgraph "TBPU Processing"
        IgnoreFilter["Ignore Area Filter"]
        LayoutParser["Layout Parser"]
        ParsingSchemes["Parsing Schemes:
        - Multi-column
        - Single-column
        - Code block
        - Vertical text"]
    end
    
    subgraph "Final Output"
        FormattedText["Formatted Text"]
    end
    
    RawBlocks --> IgnoreFilter
    IgnoreFilter --> LayoutParser
    ParsingSchemes --> LayoutParser
    LayoutParser --> FormattedText
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:105-114]()

OCR text post-processing organizes raw text blocks into readable formats with various layout options:

- **Multi-column with natural paragraph breaks**: Detects column layouts and formats text with paragraph breaks
- **Single-column options**: Various formatting options for single-column text
- **Code block preservation**: Maintains indentation and spacing for code snippets
- **Vertical text support**: Handles vertical text layouts (requires OCR engine support)

### Ignore Areas

Ignore Areas functionality allows excluding specific regions from OCR processing.

```mermaid
flowchart TB
    subgraph "Original Image"
        Image["Image with Watermarks/Headers"]
    end
    
    subgraph "Ignore Area Configuration"
        Editor["Ignore Area Editor"]
        Rectangles["Rectangle Selection"]
        PageRange["Page Range Setting"]
    end
    
    subgraph "OCR Processing"
        FilteredImage["Filtered Image Content"]
        OCREngine["OCR Engine"]
    end
    
    Image --> Editor
    Editor --> Rectangles
    Editor --> PageRange
    
    Rectangles --> FilteredImage
    PageRange --> FilteredImage
    FilteredImage --> OCREngine
```

Sources: [README.md:192-202]()

Key aspects:
- Define rectangular areas to exclude from OCR
- Particularly useful for watermarks, logos, headers/footers
- Works by filtering text blocks that fall within ignore areas
- For documents, page range can be specified for ignore areas
- Rectangle areas can be drawn visually in the editor

## OCR Engine Integration

Umi-OCR supports multiple OCR engines through a plugin architecture.

```mermaid
flowchart TB
    subgraph "OCR Engines"
        PaddleOCR["PaddleOCR-json"]
        RapidOCR["RapidOCR-json"]
        PluginAPI["Plugin API"]
    end
    
    subgraph "Integration Layer"
        OCRApi["OCR API Interface"]
        MissionOCR["MissionOCR"]
    end
    
    subgraph "Configuration"
        GlobalSettings["Global Settings"]
        EngineOptions["Engine-specific Options"]
    end
    
    PaddleOCR --> PluginAPI
    RapidOCR --> PluginAPI
    PluginAPI --> OCRApi
    
    GlobalSettings --> MissionOCR
    EngineOptions --> MissionOCR
    
    OCRApi --> MissionOCR
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:124-142]()

Features:
- Support for multiple OCR engines (PaddleOCR-json, RapidOCR-json)
- Extensible plugin architecture
- Engine-specific configuration options
- Common API interface
- Language recognition libraries bundled with engines

## Integration and API

Umi-OCR can be integrated with other applications through command line and HTTP interfaces.

```mermaid
flowchart LR
    subgraph "External Systems"
        Scripts["Scripts"]
        Apps["Applications"]
        WebServices["Web Services"]
    end
    
    subgraph "Integration Interfaces"
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end
    
    subgraph "Umi-OCR Core"
        MissionSystem["Mission System"]
        OCRFeatures["OCR Features"]
    end
    
    Scripts --> CLI
    Apps --> CLI
    Apps --> HTTP
    WebServices --> HTTP
    
    CLI --> MissionSystem
    HTTP --> MissionSystem
    MissionSystem --> OCRFeatures
```

Sources: [README.md:249-252]()

Both interfaces provide access to the core OCR functionality:
- Screenshot capturing and OCR
- Batch image processing
- Document OCR
- QR code scanning and generation
- Text post-processing options

## Supported File Formats

| Feature | Input Formats | Output Formats |
|---------|--------------|----------------|
| Screenshot OCR | Screen capture, clipboard images | Text, clipboard text |
| Batch OCR | JPG, JPEG, PNG, WEBP, BMP, TIFF | TXT, JSONL, MD, CSV(Excel) |
| Document OCR | PDF, XPS, EPUB, MOBI, FB2, CBZ | Searchable PDF, TXT, JSONL, CSV |
| QR Code | Images with QR/barcodes, text input | Text, QR code images |

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:20-30](), [README.md:210-214]()

## Threading and Performance

Umi-OCR uses a thread pool for asynchronous OCR processing, enabling non-blocking operation.

```mermaid
flowchart LR
    subgraph "UI Thread"
        UI["User Interface"]
        Events["User Events"]
    end
    
    subgraph "Thread Pool"
        GlobalThreadPool["GlobalThreadPool"]
        Runnable["OCR Runnable Tasks"]
    end
    
    subgraph "OCR Processing"
        MissionManager["Mission Manager"]
        OCREngine["OCR Engine"]
    end
    
    UI --> Events
    Events --> GlobalThreadPool
    GlobalThreadPool --> Runnable
    Runnable --> MissionManager
    MissionManager --> OCREngine
    OCREngine -.-> UI
```

Sources: [UmiOCR-data/py_src/utils/thread_pool.py]()

Key aspects:
- Asynchronous task execution through `QThreadPool`
- Automatic thread pool expansion when needed
- Non-blocking UI during OCR processing
- Task callbacks for progress updates and results notification

In conclusion, Umi-OCR provides a comprehensive set of OCR features with a flexible and efficient architecture. The mission-based design allows for handling various types of OCR tasks with a consistent interface, while the modular components like text post-processing and ignore areas enhance the quality and usability of OCR results.

---

