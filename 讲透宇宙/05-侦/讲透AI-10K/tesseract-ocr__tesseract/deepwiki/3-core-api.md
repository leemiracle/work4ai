<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 3 Core API · fetched 2026-11-19 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This page provides an overview of Tesseract's public C++ and C APIs for integrating OCR functionality into applications. The Core API serves as the primary interface layer between external applications and Tesseract's internal OCR engine.

For detailed documentation of specific API components, see the child pages:
- [TessBaseAPI](#3.1) — Document the main TessBaseAPI class including initialization, configuration, image input, recognition, and result retrieval methods
- [C API Wrapper](#3.2) — Document the C-compatible API wrapper including TessBaseAPI C functions and integration with other languages
- [Result Iterators](#3.3) — Document the iterator hierarchy (PageIterator, LTRResultIterator, ResultIterator, ChoiceIterator) for navigating OCR results at different granularities
- [Output Renderers](#3.4) — Document the renderer framework and specific renderers for TEXT, hOCR, ALTO, PAGE, TSV, PDF, and box file formats

For information about the OCR processing pipeline itself, see [OCR Pipeline](#4).

---

## API Architecture

The Core API is organized into layers that progressively abstract Tesseract's internal structures:

```mermaid
graph TB
    subgraph "External Applications"
        CPP_APP["C++ Application"]
        C_APP["C Application"]
        LANG_BIND["Language Bindings<br/>(Python, Go, etc.)"]
    end
    
    subgraph "C API Layer (capi.h/cpp)"
        CAPI_CREATE["TessBaseAPICreate()<br/>TessBaseAPIDelete()"]
        CAPI_INIT["TessBaseAPIInit3()<br/>TessBaseAPISetVariable()"]
        CAPI_IMAGE["TessBaseAPISetImage2()<br/>TessBaseAPISetRectangle()"]
        CAPI_RECOG["TessBaseAPIRecognize()<br/>TessBaseAPIGetUTF8Text()"]
        CAPI_ITER["TessBaseAPIGetIterator()<br/>TessResultIteratorNext()"]
        CAPI_RENDER["TessTextRendererCreate()<br/>TessPDFRendererCreate()"]
    end
    
    subgraph "C++ API Layer (baseapi.h)"
        BASEAPI["class TessBaseAPI"]
        BASEAPI_INIT["Init()<br/>SetVariable()<br/>ReadConfigFile()"]
        BASEAPI_IMG["SetImage()<br/>SetRectangle()<br/>SetSourceResolution()"]
        BASEAPI_RECOG["Recognize()<br/>AnalyseLayout()"]
        BASEAPI_RESULT["GetUTF8Text()<br/>GetHOCRText()<br/>GetIterator()"]
    end
    
    subgraph "Iterator Hierarchy"
        PAGE_IT["class PageIterator"]
        LTR_IT["class LTRResultIterator"]
        RESULT_IT["class ResultIterator"]
        CHOICE_IT["class ChoiceIterator"]
    end
    
    subgraph "Renderer Framework"
        BASE_RENDERER["class TessResultRenderer"]
        CONCRETE_RENDERERS["TessTextRenderer<br/>TessHOcrRenderer<br/>TessPDFRenderer<br/>TessAltoRenderer<br/>TessTsvRenderer"]
    end
    
    subgraph "Internal Engine"
        TESSERACT["class Tesseract"]
        THRESHOLDER["class ImageThresholder"]
        PAGE_RES["PAGE_RES hierarchy"]
    end
    
    CPP_APP --> BASEAPI
    C_APP --> CAPI_CREATE
    C_APP --> CAPI_INIT
    C_APP --> CAPI_IMAGE
    C_APP --> CAPI_RECOG
    LANG_BIND --> CAPI_CREATE
    
    CAPI_CREATE -.wraps.-> BASEAPI
    CAPI_INIT -.wraps.-> BASEAPI_INIT
    CAPI_IMAGE -.wraps.-> BASEAPI_IMG
    CAPI_RECOG -.wraps.-> BASEAPI_RECOG
    CAPI_ITER -.wraps.-> BASEAPI_RESULT
    CAPI_RENDER -.wraps.-> BASE_RENDERER
    
    BASEAPI --> BASEAPI_INIT
    BASEAPI --> BASEAPI_IMG
    BASEAPI --> BASEAPI_RECOG
    BASEAPI --> BASEAPI_RESULT
    
    BASEAPI_RESULT --> PAGE_IT
    PAGE_IT -.extends.-> LTR_IT
    LTR_IT -.extends.-> RESULT_IT
    LTR_IT -.creates.-> CHOICE_IT
    
    BASEAPI_RESULT --> BASE_RENDERER
    BASE_RENDERER -.inherited by.-> CONCRETE_RENDERERS
    
    BASEAPI -.owns.-> TESSERACT
    BASEAPI -.owns.-> THRESHOLDER
    BASEAPI -.accesses.-> PAGE_RES
    PAGE_IT -.accesses.-> PAGE_RES
```

Sources: [include/tesseract/baseapi.h:76-186](), [include/tesseract/capi.h:140-199](), [src/api/baseapi.cpp:164-167](), [include/tesseract/renderer.h:47-155]()

---

## Core API Components

The following table maps high-level concepts to concrete code entities:

| Component | Primary Classes | Key Files | Purpose |
|-----------|----------------|-----------|---------|
| **C++ Main API** | `TessBaseAPI` | [baseapi.h:76](), [baseapi.cpp:164]() | Main interface for C++ applications |
| **C Wrapper** | Function set (no classes) | [capi.h:1](), [capi.cpp:1]() | C-compatible wrappers for language bindings |
| **Iterator Hierarchy** | `PageIterator`, `LTRResultIterator`, `ResultIterator` | [pageiterator.h:50](), [ltrresultiterator.h:45](), [resultiterator.h:32]() | Navigate results at block/line/word/symbol levels |
| **Choice Iteration** | `ChoiceIterator` | [ltrresultiterator.h:46]() | Access alternative character recognition choices |
| **Output Rendering** | `TessResultRenderer` + subclasses | [renderer.h:47]() | Generate formatted output (TEXT, hOCR, PDF, ALTO, TSV) |
| **Type System** | Enumerations | [publictypes.h:51]() | `OcrEngineMode`, `PageSegMode`, `PageIteratorLevel` |
| **Progress Monitoring** | `ETEXT_DESC` | [ocrclass.h:102]() | Monitor and cancel long-running operations |

Sources: [include/tesseract/baseapi.h:39-58](), [include/tesseract/publictypes.h:51-185](), [include/tesseract/renderer.h:30-33]()

---

## API Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "TessBaseAPI()"<br/>"or TessBaseAPICreate()"
    
    Created --> Initialized: "Init(datapath, language, oem)"
    
    Initialized --> ImageSet: "SetImage(imagedata)"<br/>"or SetImage(pix)"
    
    ImageSet --> ImageSet: "SetRectangle(x,y,w,h)"
    ImageSet --> Recognized: "Recognize()"
    ImageSet --> LayoutAnalyzed: "AnalyseLayout()"
    
    LayoutAnalyzed --> LayoutAnalyzed: "GetIterator()"
    LayoutAnalyzed --> ImageSet: "SetImage()"
    
    Recognized --> ResultsAvailable: "success"
    
    ResultsAvailable --> ResultsAvailable: "GetUTF8Text()"<br/>"GetHOCRText()"<br/>"GetIterator()"
    ResultsAvailable --> ImageSet: "SetImage()"<br/>"(new image)"
    ResultsAvailable --> Initialized: "Init()"<br/>"(new language)"
    
    Initialized --> [*]: "End()"<br/>"~TessBaseAPI()"
    Created --> [*]: "~TessBaseAPI()"
```

**Typical Usage Pattern (C++):**

```cpp
// 1. Create and initialize
tesseract::TessBaseAPI api;
api.Init(datapath, "eng", tesseract::OEM_LSTM_ONLY);

// 2. Configure (optional)
api.SetPageSegMode(tesseract::PSM_AUTO);
api.SetVariable("tessedit_char_whitelist", "0123456789");

// 3. Set image
Pix* image = pixRead("image.png");
api.SetImage(image);

// 4. Recognize
api.Recognize(nullptr);

// 5. Extract results
char* text = api.GetUTF8Text();
// or use iterators:
tesseract::ResultIterator* iter = api.GetIterator();

// 6. Cleanup
delete[] text;
delete iter;
pixDestroy(&image);
api.End();
```

**Typical Usage Pattern (C):**

```c
// 1. Create and initialize
TessBaseAPI* handle = TessBaseAPICreate();
TessBaseAPIInit3(handle, datapath, "eng");

// 2. Set image
TessBaseAPISetImage2(handle, pix);

// 3. Recognize and extract
char* text = TessBaseAPIGetUTF8Text(handle);

// 4. Cleanup
TessDeleteText(text);
TessBaseAPIDelete(handle);
```

Sources: [include/tesseract/baseapi.h:76-186](), [include/tesseract/capi.h:140-199](), [src/api/capi.cpp:136-215]()

---

## Public Type System

The API uses several enumeration types to configure behavior and interpret results:

### OcrEngineMode
Determines which OCR engine(s) to use (`OEM_TESSERACT_ONLY`, `OEM_LSTM_ONLY`, `OEM_TESSERACT_LSTM_COMBINED`, `OEM_DEFAULT`). Defined in [capi.h:65-70]().

### PageSegMode
Controls page layout analysis behavior (`PSM_OSD_ONLY`, `PSM_AUTO_OSD`, `PSM_AUTO_ONLY`, `PSM_AUTO`, `PSM_SINGLE_COLUMN`, `PSM_SINGLE_BLOCK`, `PSM_SINGLE_LINE`, `PSM_SINGLE_WORD`, `PSM_SINGLE_CHAR`, etc.). Defined in [publictypes.h:157-173]().

### PageIteratorLevel
Specifies granularity for result iteration (`RIL_BLOCK`, `RIL_PARA`, `RIL_TEXTLINE`, `RIL_WORD`, `RIL_SYMBOL`). Defined in [publictypes.h:179-185]().

### PolyBlockType
Indicates the type of a text block (`PT_UNKNOWN`, `PT_FLOWING_TEXT`, `PT_HEADING_TEXT`, `PT_TABLE`, `PT_EQUATION`, `PT_VERTICAL_TEXT`, etc.). Defined in [publictypes.h:51-68]().

Sources: [include/tesseract/publictypes.h:51-185](), [include/tesseract/capi.h:65-112]()

---

## Main API Class: TessBaseAPI

The `TessBaseAPI` class ([include/tesseract/baseapi.h:76]()) provides the primary interface for C++ applications. For detailed usage, see [TessBaseAPI](#3.1).

Sources: [include/tesseract/baseapi.h:76-186]()

---

## Iterator Pattern for Result Navigation

Tesseract uses a three-level iterator hierarchy (`PageIterator`, `LTRResultIterator`, `ResultIterator`, plus `ChoiceIterator`) to access OCR results at different granularities. For detailed usage, see [Result Iterators](#3.3).

Sources: [include/tesseract/pageiterator.h:50](), [include/tesseract/ltrresultiterator.h:45](), [include/tesseract/resultiterator.h:32]()

---

## Renderer Framework

The renderer framework (`TessResultRenderer` and its subclasses) supports multiple output formats including TEXT, hOCR, ALTO, PAGE, TSV, PDF, and box files. For detailed usage, see [Output Renderers](#3.4).

Sources: [include/tesseract/renderer.h:47-155]()

---

## C API Wrapper

The C API (`capi.h`/`capi.cpp`) provides a flat, C-compatible interface wrapping `TessBaseAPI` for language bindings. For detailed usage, see [C API Wrapper](#3.2).

Sources: [include/tesseract/capi.h:1-199](), [src/api/capi.cpp:1-215]()

---

## Progress Monitoring and Cancellation

The `ETEXT_DESC` structure ([include/tesseract/ocrclass.h:102]()) enables monitoring and cancellation of long-running operations via callbacks.

Sources: [include/tesseract/ocrclass.h:102-143]()

---

## Thread Safety

The API design supports thread safety through instance isolation:
- Each `TessBaseAPI` instance is fully independent.
- Multiple `TessBaseAPI` instances can run in parallel threads.
- Avoid calling `SetVariable()` on global parameters from multiple threads concurrently.

Sources: [include/tesseract/baseapi.h:160-166]()

---

