<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/combine_tessdata.1.asc](doc/combine_tessdata.1.asc)
- [doc/tesseract.1.asc](doc/tesseract.1.asc)
- [include/tesseract/baseapi.h](include/tesseract/baseapi.h)
- [include/tesseract/capi.h](include/tesseract/capi.h)
- [include/tesseract/export.h](include/tesseract/export.h)
- [include/tesseract/ltrresultiterator.h](include/tesseract/ltrresultiterator.h)
- [include/tesseract/ocrclass.h](include/tesseract/ocrclass.h)
- [include/tesseract/osdetect.h](include/tesseract/osdetect.h)
- [include/tesseract/pageiterator.h](include/tesseract/pageiterator.h)
- [include/tesseract/publictypes.h](include/tesseract/publictypes.h)
- [include/tesseract/renderer.h](include/tesseract/renderer.h)
- [include/tesseract/resultiterator.h](include/tesseract/resultiterator.h)
- [include/tesseract/unichar.h](include/tesseract/unichar.h)
- [src/api/baseapi.cpp](src/api/baseapi.cpp)
- [src/api/capi.cpp](src/api/capi.cpp)
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)
- [src/training/combine_tessdata.cpp](src/training/combine_tessdata.cpp)
- [tesseract.pc.cmake](tesseract.pc.cmake)
- [tesseract.pc.in](tesseract.pc.in)

</details>



This document provides a high-level introduction to the Tesseract OCR system architecture, its core components, and fundamental capabilities. It covers both the modern LSTM-based neural network recognition engine and the optional legacy pattern-matching engine.

For information about command-line usage, config files in `tessdata/configs` and `tessconfigs`, `TESSDATA_PREFIX`, and the parameter system (`params.h`, `ccutil`), see [Command-Line Usage and Configuration](#1.1). For details on source directory mapping, contribution guidelines, documentation generation, and code style, see [Repository Layout and Contribution Workflow](#1.2). For building and installation, see [Building and Installation](#2). For detailed API usage, see [Core API](#3). For the complete OCR pipeline internals, see [OCR Pipeline](#4). For training new models, see [Training System](#5).

Sources: [README.md:1-132](), [configure.ac:9-12]()

## What is Tesseract

Tesseract is an open-source Optical Character Recognition (OCR) engine that converts images of text into machine-readable text. The system consists of a core library (`libtesseract`) and a command-line program (`tesseract`), as described in [README.md:25]().

The current major version supports:
- **Unicode (UTF-8)** text in over 100 languages [README.md:33]()
- **Multiple input formats**: PNG, JPEG, TIFF [README.md:35]()
- **Multiple output formats**: plain text, hOCR (HTML), PDF, ALTO XML, PAGE XML, TSV [README.md:37]()
- **Dual recognition engines**: LSTM neural network and legacy pattern matcher [README.md:27]()

**Key Design Principle**: Tesseract is designed as a library first. The command-line tool is a thin wrapper around the core API (`src/api/baseapi.cpp:164-167]()`), allowing developers to integrate OCR capabilities into any application.

Sources: [README.md:1-132](), [configure.ac:9-12]()

## System Architecture

Title: "System Architecture and Code Entity Mapping"
```mermaid
graph TB
    subgraph "External Applications"
        APP["ApplicationCode"]
    end
    
    subgraph "Public API Layer"
        BASEAPI["TessBaseAPI<br/>include/tesseract/baseapi.h<br/>Main C++ Interface"]
        CAPI["CAPIWrapper<br/>include/tesseract/capi.h<br/>Language Bindings"]
        RENDERER["TessResultRenderer<br/>include/tesseract/renderer.h<br/>Output Renderers"]
    end
    
    subgraph "Core Engine"
        TESS["Tesseract<br/>src/ccmain/tesseractclass.h<br/>Main Engine State"]
        THRESH["ImageThresholder<br/>src/ccmain/thresholder.h<br/>Image Binarization"]
    end
    
    subgraph "Recognition Engines"
        LSTM["LSTMRecognizer<br/>src/lstm/lstmrecognizer.h<br/>Neural Network Engine"]
        DECODE["RecodeBeamSearch<br/>src/lstm/recodebeam.h<br/>CTC Decoder"]
        LEGACY["Classify<br/>src/classify/classify.h<br/>Pattern Matcher"]
    end
    
    subgraph "Data Structures"
        PAGERES["PAGE_RES<br/>src/ccstruct/pageres.h<br/>Recognition Results"]
        ITERATORS["ResultIterator<br/>include/tesseract/resultiterator.h"]
    end
    
    subgraph "External Dependencies"
        LEPT["Leptonica<br/>Image Processing<br/>Required"]
    end
    
    APP --> BASEAPI
    APP --> CAPI
    CAPI --> BASEAPI
    BASEAPI --> TESS
    BASEAPI --> RENDERER
    
    TESS --> THRESH
    TESS --> LSTM
    TESS --> LEGACY
    
    LSTM --> DECODE
    
    TESS --> PAGERES
    PAGERES --> ITERATORS
    ITERATORS --> RENDERER
    
    THRESH --> LEPT
```

**Architecture Overview: Core Components and Data Flow**

The architecture follows a layered design that separates the public API from internal implementation details:

1. **API Layer**: `TessBaseAPI` class provides the primary interface [include/tesseract/baseapi.h:76](), with `capi.h` offering C-compatible wrappers [include/tesseract/capi.h:17]()
2. **Engine Layer**: `Tesseract` class [src/ccmain/tesseractclass.h:78]() coordinates all recognition operations
3. **Recognition Layer**: Either `LSTMRecognizer` [src/lstm/lstmrecognizer.h:51]() or legacy classifier performs character recognition
4. **Results Layer**: `PAGE_RES` hierarchy stores results, accessed via iterator classes [include/tesseract/resultiterator.h]()

Sources: [src/api/baseapi.h:76-82](), [src/ccmain/tesseractclass.h:78-107](), [src/lstm/lstmrecognizer.h:51-55](), [include/tesseract/capi.h:17-27]()

## Core Components

### TessBaseAPI: The Public Interface

The `TessBaseAPI` class [include/tesseract/baseapi.h:76]() is the main entry point for all Tesseract operations. It encapsulates the entire engine and provides a clean interface that hides internal complexity.

**Key Responsibilities**:
- Engine initialization and configuration [src/api/baseapi.cpp:164-167]()
- Image input and preprocessing [src/api/baseapi.cpp:102-105]()
- Recognition execution [src/api/baseapi.cpp:731-735]()
- Result extraction in multiple formats [include/tesseract/renderer.h:47-82]()

**Critical Methods**:
- `Init()`: Initialize with language data [include/tesseract/baseapi.h:167]()
- `SetImage()`: Provide input image (`Pix` or raw bytes) [include/tesseract/baseapi.h:103]()
- `Recognize()`: Execute OCR [include/tesseract/baseapi.h:720-730]()
- `GetUTF8Text()`: Extract recognized text [include/tesseract/baseapi.h:725-735]()
- `GetIterator()`: Access detailed results [include/tesseract/baseapi.h:740-750]()

Sources: [include/tesseract/baseapi.h:76-186](), [src/api/baseapi.cpp:164-175]()

### Tesseract Engine: Core Orchestration

The `Tesseract` class [src/ccmain/tesseractclass.h:78]() is the central engine that coordinates all OCR operations. It inherits from `Wordrec` which inherits from `Classify` and `CCStruct`, forming a hierarchy that provides access to all recognition subsystems.

**Key Components Managed**:
- **Trained data**: Loaded via `TessdataManager` [src/ccmain/tessedit.cpp:76-95]()
- **Language models**: UNICHARSET, dictionaries, ambiguities [src/ccmain/tessedit.cpp:112-117]()
- **Recognition engines**: LSTM and/or legacy classifiers [src/ccmain/tessedit.cpp:164-178]()
- **Page layout**: Blocks, lines, words hierarchy [src/ccmain/tesseractclass.h:56-68]()

**OcrEngineMode Configuration** [include/tesseract/publictypes.h:65-70]():
- `OEM_TESSERACT_ONLY`: Legacy pattern matching only
- `OEM_LSTM_ONLY`: LSTM neural network only (default for modern models)
- `OEM_TESSERACT_LSTM_COMBINED`: Both engines with voting
- `OEM_DEFAULT`: Automatic based on available data

Sources: [src/ccmain/tesseractclass.h:78-116](), [src/ccmain/tessedit.cpp:76-178](), [include/tesseract/publictypes.h:65-70]()

### Recognition Engines

#### LSTM Neural Network Engine

The `LSTMRecognizer` class [src/lstm/lstmrecognizer.h:51]() implements a modern neural network-based recognition engine using Long Short-Term Memory (LSTM) networks.

**Architecture** [src/lstm/lstmrecognizer.cpp:55-72]():
- `network_`: The neural network (loaded from traineddata) [src/lstm/lstmrecognizer.cpp:155-160]()
- `recoder_`: Unicode compression for CJK and complex scripts [src/lstm/lstmrecognizer.h:29]()
- `search_`: Beam search decoder with dictionary integration [src/lstm/lstmrecognizer.h:27]()
- `dict_`: Optional dictionary for word validation [src/lstm/lstmrecognizer.h:40]()

**Recognition Process**:
1. Line image is normalized and converted to `NetworkIO` [src/lstm/lstmrecognizer.cpp:50-72]()
2. Network forward pass generates character probabilities [src/lstm/lstmrecognizer.cpp:55-72]()
3. Beam search decodes probabilities using CTC algorithm [src/lstm/lstmrecognizer.h:27]()
4. Dictionary validates words and adjusts scores [src/lstm/lstmrecognizer.h:40]()

Sources: [src/lstm/lstmrecognizer.h:51-97](), [src/lstm/lstmrecognizer.cpp:50-112]()

#### Legacy Pattern Matching Engine

The legacy engine uses template-based pattern matching with adaptive learning capabilities [src/ccmain/tesseractclass.h:35-37]().

**Key Components**:
- **Feature Extraction**: Converts blobs to normalized feature vectors [src/api/baseapi.cpp:40-42]()
- **Classification**: Matches features against trained templates [src/ccmain/tessedit.cpp:34-38]()
- **Adaptive Learning**: Creates character-specific templates during recognition [src/ccmain/tesseractclass.h:118-131]()

Sources: [src/ccmain/tesseractclass.h:35-47](), [src/ccmain/tessedit.cpp:34-38]()

## Key Capabilities

### Multi-Language Support

Tesseract supports 100+ languages through trained model files (`*.traineddata`) stored in the `tessdata` directory [README.md:33]().

**Language Loading**:
- Single language: `tesseract image.png output -l eng`
- Multiple languages: `tesseract image.png output -l eng+fra` [include/tesseract/baseapi.h:176-180]()
- Language dependencies loaded automatically [src/ccmain/tessedit.cpp:76-95]()

**Available Languages Discovery**: The available languages are scanned recursively from the datadir [src/api/baseapi.cpp:152-162]().

Sources: [README.md:33-36](), [src/api/baseapi.cpp:152-162](), [src/ccmain/tessedit.cpp:76-95]()

### Page Segmentation Modes

The `PageSegMode` enum [include/tesseract/capi.h:71-87]() controls how Tesseract interprets page layout:

| Mode | Value | Description | Use Case |
|------|-------|-------------|----------|
| `PSM_OSD_ONLY` | 0 | Orientation/script detection only | Preprocessing |
| `PSM_AUTO_OSD` | 1 | Auto with orientation detection | Unknown layout |
| `PSM_AUTO` | 3 | Automatic page segmentation | General documents |
| `PSM_SINGLE_COLUMN` | 4 | Single column of text | Simple layouts |
| `PSM_SINGLE_BLOCK` | 6 | Single uniform text block | Cropped regions |
| `PSM_SINGLE_LINE` | 7 | Single text line | Pre-segmented lines |
| `PSM_SINGLE_WORD` | 8 | Single word | Individual words |
| `PSM_RAW_LINE` | 13 | Raw line, bypass layout | LSTM training |

Sources: [include/tesseract/capi.h:71-87]()

### Output Formats

All renderers inherit from `TessResultRenderer` [include/tesseract/renderer.h:47]() and implement:
- `BeginDocument()`: Initialize output [include/tesseract/renderer.h:66]()
- `AddImage()`: Process one page [include/tesseract/renderer.h:76]()
- `EndDocument()`: Finalize output [include/tesseract/renderer.h:82]()

**Available Formats**:
- **Text**: Plain UTF-8 text [src/api/capi.cpp:55-57]()
- **hOCR**: HTML with word coordinates and confidence [src/api/capi.cpp:59-65]()
- **ALTO**: Library interchange format [src/api/capi.cpp:67-69]()
- **PAGE**: PAGE XML with polygon boundaries [src/api/capi.cpp:71-73]()
- **TSV**: Tab-separated values for parsing [src/api/capi.cpp:75-77]()
- **PDF**: Searchable PDF with invisible text layer [src/api/capi.cpp:79-82]()

Sources: [include/tesseract/renderer.h:47-155](), [src/api/capi.cpp:55-98]()

## Recognition Data Flow

Title: "EndToEndRecognitionFlow"
```mermaid
flowchart TD
    START["Application calls<br/>SetImage"]
    THRESH["ImageThresholder<br/>Binary conversion"]
    LAYOUT["Layout Analysis<br/>SegmentPage<br/>Detect blocks and lines"]
    SETUP["Setup Recognition<br/>Prepare WERD_RES"]
    
    BRANCH{"OcrEngineMode"}
    
    LSTM_REC["LSTMRecognizer<br/>Neural network<br/>forward pass"]
    LEGACY_REC["Classify<br/>Feature extraction<br/>template matching"]
    
    STORE["Store Results<br/>PAGE_RES hierarchy<br/>WERD_RES structures"]
    ITER["Create Iterators<br/>ResultIterator"]
    RENDER["Render Output<br/>TessResultRenderer<br/>Multiple formats"]
    
    START --> THRESH
    THRESH --> LAYOUT
    LAYOUT --> SETUP
    SETUP --> BRANCH
    
    BRANCH -->|OEM_LSTM_ONLY| LSTM_REC
    BRANCH -->|OEM_TESSERACT_ONLY| LEGACY_REC
    BRANCH -->|OEM_COMBINED| LSTM_REC
    BRANCH -->|OEM_COMBINED| LEGACY_REC
    
    LSTM_REC --> STORE
    LEGACY_REC --> STORE
    STORE --> ITER
    ITER --> RENDER
```

**End-to-End Recognition Flow**

1. **Phase 1: Image Input**: Application provides image via `SetImage()` [include/tesseract/baseapi.h:103](), and `ImageThresholder` processes the image [src/api/baseapi.cpp:57()].
2. **Phase 2: Layout Analysis**: `SegmentPage` identifies page structure, blocks, paragraphs, lines, and words [src/ccmain/tesseractclass.h:45()].
3. **Phase 3: Recognition Setup**: Prepares words for recognition and initializes `WERD_RES` structures [src/ccmain/tesseractclass.h:40()].
4. **Phase 4: Character Recognition**: Executed via `LSTMRecognizer` [src/lstm/lstmrecognizer.h:51]() or legacy classifier.
5. **Phase 5: Results Storage**: Stored in `PAGE_RES` containing `WERD_RES` structures [src/ccmain/tesseractclass.h:40()].
6. **Phase 6: Result Access**: Iterators and renderers convert internal results to standard output formats [include/tesseract/renderer.h:47]().

Sources: [include/tesseract/baseapi.h:103-104](), [src/ccmain/tesseractclass.h:40-47](), [src/lstm/lstmrecognizer.h:51-55](), [include/tesseract/renderer.h:47-50]()

---

This overview provides the foundation for understanding Tesseract's architecture. For deeper dives into specific subsystems, refer to the child pages:
- [Command-Line Usage and Configuration](#1.1)
- [Repository Layout and Contribution Workflow](#1.2)

---

