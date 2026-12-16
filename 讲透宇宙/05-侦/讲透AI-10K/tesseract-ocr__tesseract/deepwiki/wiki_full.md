# Page: Overview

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

# Page: Command-Line Usage and Configuration

# Command-Line Usage and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/combine_tessdata.1.asc](doc/combine_tessdata.1.asc)
- [doc/tesseract.1.asc](doc/tesseract.1.asc)
- [src/ccutil/ccutil.cpp](src/ccutil/ccutil.cpp)
- [src/ccutil/ccutil.h](src/ccutil/ccutil.h)
- [src/ccutil/params.cpp](src/ccutil/params.cpp)
- [src/ccutil/params.h](src/ccutil/params.h)
- [src/training/combine_tessdata.cpp](src/training/combine_tessdata.cpp)
- [tessdata/Makefile.am](tessdata/Makefile.am)
- [tessdata/configs/Makefile.am](tessdata/configs/Makefile.am)
- [tessdata/configs/ambigs.train](tessdata/configs/ambigs.train)
- [tessdata/configs/box.train](tessdata/configs/box.train)
- [tessdata/configs/box.train.stderr](tessdata/configs/box.train.stderr)
- [tessdata/configs/digits](tessdata/configs/digits)
- [tessdata/configs/get.images](tessdata/configs/get.images)
- [tessdata/configs/hocr](tessdata/configs/hocr)
- [tessdata/configs/inter](tessdata/configs/inter)
- [tessdata/configs/kannada](tessdata/configs/kannada)
- [tessdata/configs/lstm.train](tessdata/configs/lstm.train)
- [tessdata/configs/makebox](tessdata/configs/makebox)
- [tessdata/configs/pdf](tessdata/configs/pdf)
- [tessdata/configs/tsv](tessdata/configs/tsv)
- [tessdata/configs/txt](tessdata/configs/txt)
- [tessdata/configs/unlv](tessdata/configs/unlv)
- [tesseract.pc.cmake](tesseract.pc.cmake)
- [tesseract.pc.in](tesseract.pc.in)
- [unittest/bitvector_test.cc](unittest/bitvector_test.cc)
- [unittest/networkio_test.cc](unittest/networkio_test.cc)
- [unittest/pagesegmode_test.cc](unittest/pagesegmode_test.cc)
- [unittest/stridemap_test.cc](unittest/stridemap_test.cc)
- [unittest/tatweel_test.cc](unittest/tatweel_test.cc)

</details>



This document details the Tesseract command-line interface (CLI), its option flags, configuration file management under `tessdata/configs`, environment and runtime data directory resolution via `TESSDATA_PREFIX`, and the underlying parameter system implemented in `ccutil` via `params.h`.

---

## 1. Tesseract Command-Line Interface (CLI)

The `tesseract` binary provides a command-line interface for performing optical character recognition on image inputs or text lists of images [doc/tesseract.1.asc:23-30](). 

### Basic Invocation Syntax
```bash
tesseract imagename outputbase [-l lang] [--oem ocrenginemode] [--psm pagesegmode] [configfiles...]
```
* `imagename`: The input image file path, a text file listing multiple image paths line-by-line, `stdin`, or `-` [doc/tesseract.1.asc:23-30]().
* `outputbase`: The basename for generated output files [doc/tesseract.1.asc:32-37]().
* `-l LANG`: Language or script code(s) (e.g., `eng`, `eng+deu`) using ISO 639-2 codes [doc/tesseract.1.asc:52-58]().
* `--oem N`: OCR Engine Mode (`0` for legacy, `1` for LSTM, `2` for combined, `3` for default) [doc/tesseract.1.asc:80-87]().
* `--psm N`: Page Segmentation Mode (`0` through `13`) controlling layout analysis boundaries [doc/tesseract.1.asc:60-78]().
* `-c CONFIGVAR=VALUE`: Overrides or sets individual parameters inline [doc/tesseract.1.asc:43-44]().
* `configfiles`: One or more configuration files specifying bulk parameter sets [doc/tesseract.1.asc:97-125]().

```mermaid
graph TD
    CLI["User CLI Arguments"] -->|"-l LANG"| Engine["TessBaseAPI Init"]
    CLI -->|"--psm N"| Layout["Page Segmentation"]
    CLI -->|"--oem N"| Recognizer["LSTM / Legacy Engine"]
    CLI -->|"-c VAR=VAL"| SetP["ParamUtils::SetParam()"]
    CLI -->|"[configfiles]"| ReadP["ParamUtils::ReadParamsFile()"]
    
    subgraph "Code Entity Space"
        SetP
        ReadP
        Engine
    end

    Sources: "Sources: doc/tesseract.1.asc:41-125, src/ccutil/params.cpp:41-128"
```

Sources: `doc/tesseract.1.asc:41-125`, `src/ccutil/params.cpp:41-128`, `README.md:68-73`

---

## 2. Configuration Files (`tessdata/configs` and `tessconfigs`)

Tesseract utilizes plain-text configuration files to adjust parameters in batches. A configuration file consists of parameter names followed by their target values, separated by whitespace, ignoring blank lines and comments starting with `#` [doc/tesseract.1.asc:101-102](), [src/ccutil/params.cpp:58-60]().

### Common Built-in Configuration Files
Located in `tessdata/configs/` [tessdata/configs/Makefile.am:1-7]():
* `alto`: Generates XML output in ALTO format (`.xml`) [doc/tesseract.1.asc:105]()
* `hocr`: Generates HTML-based hOCR output (`.hocr`) [doc/tesseract.1.asc:106]()
* `pdf`: Generates searchable PDF output (`.pdf`) [doc/tesseract.1.asc:111]()
* `tsv`: Generates Tab-Separated Values output (`.tsv`) [doc/tesseract.1.asc:112]()
* `txt`: Generates plain text output (`.txt`) [doc/tesseract.1.asc:113]()
* `makebox`: Outputs training box files (`.box`) [doc/tesseract.1.asc:117]()
* `lstm.train`: Outputs features used during LSTM training (`.lstmf`) [doc/tesseract.1.asc:116]()

Multiple config files can be stacked sequentially on the command line to combine output formats or parameter tweaks [doc/tesseract.1.asc:120-122]().

Sources: `doc/tesseract.1.asc:97-125`, `tessdata/configs/Makefile.am:1-7`

---

## 3. Data Path Resolution and `TESSDATA_PREFIX`

The location of language models, DAWGs, and configuration files (`tessdata`) is dynamically resolved at runtime by `CCUtil::main_setup()` [src/ccutil/ccutil.cpp:35-98]().

### Search Order for `datadir`
1. **Command Line / Explicit Path**: If an explicit path argument (`argv0`) is provided to `main_setup`, it takes precedence [src/ccutil/ccutil.cpp:55-57]().
2. **Environment Variable**: The environment variable `TESSDATA_PREFIX` is inspected. If set and valid on the filesystem, its path is used [src/ccutil/ccutil.cpp:47-53](), [src/ccutil/ccutil.cpp:58-60]().
3. **Windows Executable Directory**: On Windows (`_WIN32`), Tesseract checks if a `tessdata` subdirectory exists adjacent to the running executable module [src/ccutil/ccutil.cpp:61-77]().
4. **Compile-time Macro**: Falls back to the preprocessor definition `-DTESSDATA_PREFIX` if defined during compilation [src/ccutil/ccutil.cpp:81-87]().
5. **Current Working Directory**: Defaults to `./` if all other resolution strategies fail [src/ccutil/ccutil.cpp:88-90]().

Sources: `src/ccutil/ccutil.cpp:35-98`, `src/ccutil/ccutil.h:43-77`

---

## 4. The Parameter System (`params.h`, `ccutil`)

Tesseract maintains a global and instance-level configuration state through a robust typed parameter system defined in `src/ccutil/params.h` and anchored in `CCUtil` [src/ccutil/params.h:30-209](), [src/ccutil/ccutil.h:43-77]().

### Parameter Classes
All tunable settings inherit from the base `Param` class [src/ccutil/params.h:113-146]():
* `IntParam`: Manages 32-bit signed integer configurations [src/ccutil/params.h:148-188]().
* `BoolParam`: Manages boolean toggles [src/ccutil/params.h:190-209]().
* `StringParam`: Manages text string options.
* `DoubleParam`: Manages floating-point values.

Each parameter registers itself into a `ParamsVectors` container instance belonging to `CCUtil` upon construction, enabling centralized lookups, serialization, and file parsing via `ParamUtils` [src/ccutil/params.h:46-110](), [src/ccutil/ccutil.h:69-77]().

```mermaid
classDiagram
    class Param {
        #const char* name_
        #const char* info_
        #bool init_
        #bool debug_
        +name_str() const
        +constraint_ok() bool
    }
    class IntParam {
        -int32_t value_
        -int32_t default_
        +operator int32_t()
        +set_value(int32_t)
    }
    class BoolParam {
        -bool value_
        -bool default_
        +operator bool()
        +set_value(bool)
    }
    class StringParam {
        -std::string value_
    }
    class DoubleParam {
        -double value_
    }
    class ParamsVectors {
        +vector<IntParam*> int_params
        +vector<BoolParam*> bool_params
        +vector<StringParam*> string_params
        +vector<DoubleParam*> double_params
    }
    class ParamUtils {
        +ReadParamsFile(const char*, SetParamConstraint, ParamsVectors*) bool
        +SetParam(const char*, const char*, SetParamConstraint, ParamsVectors*) bool
        +FindParam(const char*, const vector<T*>&, const vector<T*>&) T*
        +GetParamAsString(const char*, const ParamsVectors*, std::string*) bool
    }

    Param <|-- IntParam
    Param <|-- BoolParam
    Param <|-- StringParam
    Param <|-- DoubleParam
    ParamsVectors --> IntParam : contains
    ParamsVectors --> BoolParam : contains
    ParamUtils ..> ParamsVectors : operates on

    style Param fill:none,stroke:#000,stroke-width:1px
    style ParamUtils fill:none,stroke:#000,stroke-width:1px
```

Sources: `src/ccutil/params.h:30-209`, `src/ccutil/params.cpp:34-182`, `src/ccutil/ccutil.h:43-77`

### Parameter Constraints and Initialization
`ParamUtils::SetParam()` enforces rules on when parameters can be modified through `SetParamConstraint` [src/ccutil/params.h:38-44](), [src/ccutil/params.cpp:81-128]():
* `SET_PARAM_CONSTRAINT_NONE`: No restrictions.
* `SET_PARAM_CONSTRAINT_DEBUG_ONLY`: Restricted to parameters with names containing `debug` or `display`.
* `SET_PARAM_CONSTRAINT_NON_INIT_ONLY`: Prevents modification of parameters that must be locked prior to engine initialization (`init_` flag is true) [src/ccutil/params.h:123-144]().

Sources: `src/ccutil/params.h:30-146`, `src/ccutil/params.cpp:81-128`

---

# Page: Repository Layout and Contribution Workflow

# Repository Layout and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitmodules](.gitmodules)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.GIT.md](INSTALL.GIT.md)
- [cmake/templates/TesseractConfig.cmake.in](cmake/templates/TesseractConfig.cmake.in)
- [doc/Doxyfile](doc/Doxyfile)
- [doc/cntraining.1.asc](doc/cntraining.1.asc)
- [doc/dawg2wordlist.1.asc](doc/dawg2wordlist.1.asc)
- [doc/mftraining.1.asc](doc/mftraining.1.asc)
- [doc/shapeclustering.1.asc](doc/shapeclustering.1.asc)
- [doc/unicharambigs.5.asc](doc/unicharambigs.5.asc)
- [doc/unicharset.5.asc](doc/unicharset.5.asc)
- [doc/unicharset_extractor.1.asc](doc/unicharset_extractor.1.asc)
- [doc/wordlist2dawg.1.asc](doc/wordlist2dawg.1.asc)
- [unittest/README.md](unittest/README.md)
- [unittest/scanutils_test.cc](unittest/scanutils_test.cc)

</details>



The purpose of this page is to document the structural organization of the Tesseract OCR codebase, map its source directories to underlying subsystems, outline the guidelines for building from Git, detail the contribution workflow, explain documentation generation, and describe the code style standards enforced in the repository.

---

## Repository Layout and Subsystem Mapping

Tesseract is structured into several core directories, separating foundational utilities, geometric data structures, the text recognition pipeline, LSTM neural networks, training tools, and unit testing suites. 

The following diagram bridges natural language subsystem names to code entity paths and directories within the repository:

```mermaid
graph TD
    Root["Tesseract Repository Root"] --> CCUtil["ccutil (Fundamental Utilities)"]
    Root --> CCStruct["ccstruct (Geometric & Structural Data)"]
    Root --> CCMain["ccmain (OCR Engine & API Coordination)"]
    Root --> LSTM["lstm (Neural Network Engine)"]
    Root --> TextOrd["textord (Layout Analysis & Page Segmentation)"]
    Root --> WordRec["wordrec (Legacy Word Recognition & Chopping)"]
    Root --> Viewer["viewer (ScrollView Visualization)"]
    Root --> Training["training (Training Tools & Utilities)"]
    Root --> Unittest["unittest (Google Test Suite)"]

    CCUtil --> CCUtilFiles["ccutil/params.h, ccutil/unicharset.h, ccutil/serialis.h"]
    CCStruct --> CCStructFiles["ccstruct/blobs.h, ccstruct/pageres.h"]
    CCMain --> CCMainFiles["ccmain/tessbaseapi.cpp, ccmain/control.cpp"]
    LSTM --> LSTMFiles["lstm/lstmrecognizer.h, lstm/lstmtrainer.h"]
    TextOrd --> TextOrdFiles["textord/ocrblock.h, textord/linefind.cpp"]
    WordRec --> WordRecFiles["wordrec/wordrec.h, wordrec/chopper.cpp"]
    Training --> TrainingFiles["training/lstmtraining.cpp, training/unicharset_extractor.cpp"]
    Unittest --> UnittestFiles["unittest/scanutils_test.cc, unittest/third_party/googletest"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [.gitmodules:1-6](), [unittest/README.md:1-68]()*

The source directories correspond to specific architectural responsibilities:

| Directory | Subsystem Name | Key Classes / Functions | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| `ccutil/` | Core Utilities | `UNICHARSET`, `GenericVector`, `ERRCODE` | Memory management, parameter systems, character sets, and serialization. |
| `ccstruct/` | Core Structure | `PAGE_RES`, `BLOCK`, `ROW`, `WERD`, `TBLOB` | Geometric primitives, bounding boxes, layout structures, and segmentation data. |
| `ccmain/` | Main Pipeline | `TessBaseAPI`, `Tesseract` | Public API wrapper, recognition control loops, and configuration state initialization. |
| `lstm/` | LSTM Engine | `LSTMRecognizer`, `LSTMTrainer`, `RecodeBeamSearch` | Recurrent neural network forward passes, CTC decoding, and beam search. |
| `textord/` | Text Ordering & Layout | `LineFind`, `Block`, `TabFind` | Page segmentation, line/word finding, and baseline determination. |
| `wordrec/` | Word Recognition | `Wordrec`, `Chopper`, `Dict` | Legacy character segmentation, chopping, graph searching, and DAWG checks. |
| `training/` | Training Systems | `unicharset_extractor`, `lstmtraining` | Tools for generating `traineddata` files, extracting unicharsets, and training models. |
| `unittest/` | Unit Tests | `ScanutilsTest`, `GoogleTest` | Automated test suites verifying individual subsystem correctness. |

Sources: [.gitmodules:1-6](), [unittest/README.md:1-68]()

---

## Contribution Workflow and Git Setup

Contributing to Tesseract requires managing external submodules and adhering to structured pull request workflows. When cloning Tesseract from GitHub, the repository requires initialized submodules for Google Test (`unittest/third_party/googletest`) and testing assets (`test`).

The following diagram illustrates the workflow from cloning with submodules to executing validation checks before submitting a Pull Request:

```mermaid
graph TD
    Clone["git clone --recurse-submodules https://github.com/tesseract-ocr/tesseract.git"] --> InitSub["Initialize Submodules: unittest/third_party/googletest & test"]
    InitSub --> Configure["Build Configuration: autogen.sh / configure or cmake -B build"]
    Configure --> Build["Compile Library and Binaries: make or cmake --build build"]
    Build --> Test["Run Tests: make check or ctest --test-dir build"]
    Test --> Fork["Push Changes to Forked Repository Branch"]
    Fork --> PR["Submit Pull Request on GitHub"]
    PR --> CI["Automated CI/CD Pipelines & Static Analysis Checks"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [CONTRIBUTING.md:71-83](), [.gitmodules:1-6]*

### Key Guidelines for Contributors
1. **Submodule Management**: Always initialize submodules (`git submodule update --init --recursive`) or clone with `--recurse-submodules` [CONTRIBUTING.md:75]().
2. **Testing**: Run test suites locally using `make check` (Autotools) or `ctest` (CMake) before opening a pull request [CONTRIBUTING.md:79]().
3. **Issue Targeting**: Ensure issues and pull requests are reproducible on supported platforms (Linux, Windows 7+, recent macOS) [CONTRIBUTING.md:17-21]().

Sources: [CONTRIBUTING.md:1-83](), [.gitmodules:1-6]()

---

## Building from Git

Building Tesseract directly from a Git checkout requires generating build scripts and acquiring external dependencies (such as Leptonica $\ge 1.74.2$ and C++17 compilers) [INSTALL.GIT.md:9-13].

### Autotools Build Steps
For Unix/Linux and MSYS environments:
```bash
./autogen.sh
./configure
make
sudo make install
sudo ldconfig
make training
sudo make training-install
```
*Sources: [INSTALL.GIT.md:20-28]*

### CMake Build Steps
```bash
mkdir build
cd build
cmake -S .. -B . -DBUILD_TESTS=ON
cmake --build .
ctest --output-on-failure
```
*Sources: [INSTALL.GIT.md:57-61](), [unittest/README.md:80-89]*

Sources: [INSTALL.GIT.md:1-65](), [unittest/README.md:80-123]()

---

## Documentation Generation

Tesseract uses [Doxygen](https://www.doxygen.org/) to generate API reference documentation from source comments. The project Doxyfile configuration is located at `doc/Doxyfile` [doc/Doxyfile:1-61].

To configure and run documentation generation:
1. Ensure `doxygen` and `graphviz` are installed.
2. Adjust project name and version variables or run Doxygen directly:
   ```bash
   doxygen doc/Doxyfile
   ```

The Doxyfile controls output formatting, including output directories (`OUTPUT_DIRECTORY = doc/`), brief member descriptions, and extraction parameters [doc/Doxyfile:35-61].

Sources: [doc/Doxyfile:1-61]()

---

## Code Style and Formatting Standards

Tesseract enforces a consistent C++ code style using Clang-Format, derived from the Google C++ Style Guide with specific modifications [.[clang-format:1]().

The style rules are defined in the repository root [.clang-format]():
```yaml
BasedOnStyle: Google

# Modifications for Tesseract.
AllowShortFunctionsOnASingleLine: Empty
AllowShortIfStatementsOnASingleLine: false
IndentPPDirectives: AfterHash

AccessModifierOffset: -2
AllowShortLoopsOnASingleLine: false
DerivePointerAlignment: false
IncludeBlocks: Preserve
PointerAlignment: Right
SpacesBeforeTrailingComments: 1
```
*Sources: [.[clang-format:1-20]()*

Developers should run `clang-format` on modified source files prior to submission to maintain compliance with CI style checks.

Sources: [.[clang-format:1-20]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [Makefile.am](Makefile.am)
- [VERSION](VERSION)
- [cmake/Configure.cmake](cmake/Configure.cmake)
- [cmake/SourceLists.cmake](cmake/SourceLists.cmake)
- [configure.ac](configure.ac)
- [src/training/CMakeLists.txt](src/training/CMakeLists.txt)
- [sw.cpp](sw.cpp)

</details>



## Purpose and Scope

This section provides a high-level overview of the build systems, platform support, dependencies, architecture optimizations, continuous integration pipelines, and distribution formats for Tesseract OCR. Tesseract supports multiple build systems (`CMakeLists.txt`, `configure.ac`, `sw.cpp`) and targets diverse platforms with CPU-specific optimizations.

Since this is a parent page, detailed documentation is delegated to specialized child pages:
- For the traditional Unix build setup, see [Autotools Build System](#2.1).
- For the modern cross-platform configuration, see [CMake Build System](#2.2).
- For hardware acceleration and vector instruction sets, see [SIMD Optimization](#2.3).
- For automated testing and continuous integration, see [CI/CD Pipelines](#2.4).
- For installers, packages, and pkg-config integration, see [Packaging and Distribution](#2.5).

Sources: `[CMakeLists.txt:1-50]()`, `[configure.ac:1-30]()`, `[Makefile.am:1-20]()`, `[sw.cpp:1-15]()`

---

## Build Systems Overview

Tesseract provides multiple independent build pathways to accommodate different host environments, compiler toolchains, and package managers. The core library (`libtesseract`) and associated executables (`tesseract`, training tools) can be compiled via CMake, Autotools, or the `sw` build system.

Title: "Build System Architecture and Code Entities"
```mermaid
graph TB
    subgraph "CMakePath"
    CMAKE["CMakeLists.txt"]
    CMAKE_CFG["cmake/Configure.cmake"]
    end

    subgraph "AutotoolsPath"
    AUTOGEN["autogen.sh"]
    CONFIG["configure.ac"]
    MAKEFILE["Makefile.am"]
    end

    subgraph "SWPath"
    SW["sw.cpp"]
    end

    subgraph "CoreCompilation"
    ARCH["src/arch/simddetect.cpp"]
    LIB["libtesseract"]
    EXE["src/tesseract.cpp"]
    end

    CMAKE --> CMAKE_CFG
    AUTOGEN --> CONFIG
    CONFIG --> MAKEFILE
    SW --> LIB
    CMAKE_CFG --> ARCH
    MAKEFILE --> ARCH
    ARCH --> LIB
    LIB --> EXE
```
Sources: `[CMakeLists.txt:46-50]()`, `[configure.ac:9-25]()`, `[Makefile.am:9-20]()`, `[sw.cpp:8-15]()`

---

## 2.1 Autotools Build System

The Autotools-based build system provides traditional Unix configuration and compilation support via `autogen.sh`, `configure.ac`, and `Makefile.am`. It performs feature detection, manages conditional compilation flags for optional modules, and generates standard `Makefile` outputs.

For detailed configuration flags, platform-specific setups, and bootstrap procedures, see [Autotools Build System](#2.1).

Sources: `[configure.ac:1-117]()`, `[Makefile.am:1-100]()`

---

## 2.2 CMake Build System

CMake serves as the modern, cross-platform build configuration system defined by `CMakeLists.txt` and auxiliary scripts in the `cmake/` directory. It supports advanced features such as precompiled headers, unity builds, link-time optimization (LTO), and granular control over optional dependencies like Leptonica, ICU, and libarchive.

For comprehensive CMake options, generator workflows, and integration examples, see [CMake Build System](#2.2).

Sources: `[CMakeLists.txt:1-120]()`, `[cmake/Configure.cmake:1-30]()`

---

## 2.3 SIMD Optimization

Tesseract implements high-performance CPU-specific optimizations for vector instruction sets including AVX, AVX2, AVX512F, SSE4.1, ARM NEON, and RISC-V Vector (RVV) extensions. The `SIMDDetect` class dynamically identifies CPU capabilities at runtime, routing matrix operations to specialized dot-product and integer SIMD kernels (`dotproduct.cpp`, `intsimdmatrix.cpp`).

For detailed implementation of vector kernels and hardware feature dispatching, see [SIMD Optimization](#2.3).

Title: "SIMD Architecture and Dispatch Flow"
```mermaid
graph LR
    DETECT["src/arch/simddetect.cpp"] -->|RuntimeCheck| KERNELS
    subgraph KERNELS ["SIMDKernels"]
    DP["src/arch/dotproduct.cpp"]
    AVX2["src/arch/intsimdmatrixavx2.cpp"]
    SSE["src/arch/dotproductsse.cpp"]
    NEON["src/arch/dotproductneon.cpp"]
    end
    KERNELS --> LIBTESS["libtesseract"]
```
Sources: `[CMakeLists.txt:175-210]()`, `[Makefile.am:147-210]()`, `[src/arch/simddetect.cpp:1-30]()`

---

## 2.4 CI/CD Pipelines

Continuous integration is handled across multiple platforms using GitHub Actions, AppVeyor, and the `sw` build system. Build matrices validate compilation across various operating systems (Linux, macOS, Windows), compiler versions, and sanitizers, alongside automated unit test execution using Google Test.

For full workflow definitions, build matrix configurations, and testing strategies, see [CI/CD Pipelines](#2.4).

Sources: `[sw.cpp:1-50]()`

---

## 2.5 Packaging and Distribution

Tesseract supports packaging via standard mechanisms including `pkg-config` (`tesseract.pc.in`), CMake package configuration files, Snap packages, and NSIS Windows installers. These facilitate downstream consumption and system-wide deployment of libraries, headers, and model data directories.

For packaging scripts, installer configurations, and distribution formats, see [Packaging and Distribution](#2.5).

Sources: `[Makefile.am:65-80]()`, `[CMakeLists.txt:989]()`

---

# Page: Autotools Build System

# Autotools Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [Makefile.am](Makefile.am)
- [VERSION](VERSION)
- [autogen.sh](autogen.sh)
- [cmake/Configure.cmake](cmake/Configure.cmake)
- [cmake/SourceLists.cmake](cmake/SourceLists.cmake)
- [configure.ac](configure.ac)
- [m4/ax_check_compile_flag.m4](m4/ax_check_compile_flag.m4)
- [m4/ax_split_version.m4](m4/ax_split_version.m4)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [src/training/CMakeLists.txt](src/training/CMakeLists.txt)
- [sw.cpp](sw.cpp)

</details>



## Purpose and Scope

This document describes the Autotools-based build system for Tesseract OCR, which uses GNU Autoconf (`configure.ac`) and Automake (`Makefile.am`) to configure and compile the project on Unix-like systems (Linux, macOS, BSD variants) [configure.ac:1-25](), [Makefile.am:1-15](). The Autotools build system provides platform detection, dependency checking, configuration header generation (`include/config_auto.h`), and architecture-specific SIMD optimization compilation.

For information about the cross-platform CMake build system, see [CMake Build System](#2.2). For details on instruction set detection and kernels, see [SIMD Optimization](#2.3).

Sources: [configure.ac:1-25](), [Makefile.am:1-15]()

## Overview

The Autotools build system is bootstrapped via `autogen.sh` and driven by `configure.ac` and `Makefile.am`:

| File | Purpose | Line Range |
|------|---------|------------|
| `autogen.sh` | Shell script wrapping `aclocal`, `libtoolize`, `autoconf`, `autoheader`, and `automake` | [autogen.sh:1-126]() |
| `configure.ac` | Autoconf configuration script that detects platform capabilities and dependencies | [configure.ac:1-627]() |
| `Makefile.am` | Automake template defining build targets, source hierarchies, and compilation flags | [Makefile.am:1-1738]() |

The build process follows the traditional GNU build chain:

```
./autogen.sh → ./configure → make → make install
```

**Build Process Flow and Code Entities**

```mermaid
flowchart TD
    autogen["autogen.sh<br/>aclocal / libtoolize / autoconf / autoheader / automake"]
    configure["configure.ac<br/>AC_INIT / AC_CANONICAL_HOST / AC_CHECK_COMPILE_FLAG"]
    config_h["include/config_auto.h<br/>Generated via config/config.h.in"]
    makefiles["Makefile<br/>Generated from Makefile.am templates"]
    make["make<br/>Compilation target execution"]
    libtesseract["libtesseract.la<br/>Main Shared Library"]
    simd_libs["SIMD LTLibraries<br/>libtesseract_avx.la<br/>libtesseract_sse.la<br/>libtesseract_neon.la"]
    cli["tesseract<br/>CLI Executable src/tesseract.cpp"]
    install["make install<br/>System Installation"]
    
    autogen --> configure
    configure --> config_h
    configure --> makefiles
    makefiles --> make
    make --> libtesseract
    make --> simd_libs
    make --> cli
    libtesseract --> install
    simd_libs --> install
    cli --> install
    
    style configure fill:#f9f9f9
    style libtesseract fill:#f9f9f9
    style cli fill:#f9f9f9
```

Sources: [autogen.sh:1-126](), [configure.ac:1-627](), [Makefile.am:1-1738]()

## Configuration Script (`configure.ac`)

The `configure.ac` script handles environment inspection, version stamping, SIMD capability probing, and external package discovery.

### Version and Initialization

The package version is resolved dynamically via Git describe or fallback to the `VERSION` file [configure.ac:9-12](). 

```autoconf
AC_INIT([tesseract],
        [m4_esyscmd_s([test -d .git && git describe --abbrev=4 2>/dev/null || cat VERSION])],
        [https://github.com/tesseract-ocr/tesseract/issues],,
        [https://github.com/tesseract-ocr/tesseract/])
```

Version numbers are split using `AX_SPLIT_VERSION` [configure.ac:49-53]() and exposed as preprocessor definitions like `PACKAGE_VERSION` [configure.ac:37]().

Sources: [configure.ac:9-69](), [m4/ax_split_version.m4:1-38]()

### Platform Detection and Configuration

Target operating systems are detected using `AC_CANONICAL_HOST` [configure.ac:88](). Platform branches configure link flags like `-no-undefined` for Windows/MinGW [configure.ac:89-96]() or system-specific libraries for Solaris [configure.ac:101-104]().

**Platform-Specific Compilation Setup**

```mermaid
flowchart TD
    host["AC_CANONICAL_HOST<br/>Detect host_os & host_cpu"]
    mingw["mingw*<br/>Configure MINGW / T_WIN"]
    solaris["solaris*<br/>Link -lsocket -lnsl -lrt -lxnet"]
    darwin["*darwin*<br/>macOS specific setup"]
    other["Other Unix<br/>Default RT flags"]
    
    host --> mingw
    host --> solaris
    host --> darwin
    host --> other
    
    mingw --> mingw_flags["AM_CONDITIONAL([T_WIN], true)<br/>AC_SUBST([AM_LDFLAGS], ['-no-undefined'])"]
    solaris --> solaris_flags["LIBS=\"$LIBS -lsocket -lnsl -lrt -lxnet\""]
    darwin --> darwin_flags["AM_CONDITIONAL([ADD_RT], false)"]
    other --> other_flags["AM_CONDITIONAL([ADD_RT], true)"]
    
    style host fill:#f9f9f9
    style mingw_flags fill:#f9f9f9
```

Sources: [configure.ac:88-117]()

### SIMD Architecture Detection

`configure.ac` uses `AX_CHECK_COMPILE_FLAG` to test whether the target compiler supports specific instruction set flags (`-mavx`, `-mavx2`, `-mavx512f`, `-mfma`, `-msse4.1`, `-mfpu=neon`, `-march=rv64gcv`) [configure.ac:136-200]().

The detected flags define conditional compilation Automake variables (`HAVE_AVX`, `HAVE_AVX2`, `HAVE_SSE4_1`, `HAVE_NEON`, `HAVE_RVV`) [configure.ac:128-135]() and corresponding preprocessor definitions [configure.ac:143]().

Sources: [configure.ac:126-229]()

## Build File Organization (`Makefile.am`)

The `Makefile.am` file coordinates the compilation of `libtesseract.la`, auxiliary SIMD convenience libraries, and training utilities [Makefile.am:1-1738]().

### Library Architecture

**Libtesseract Modular Layout**

```mermaid
flowchart TD
    libtesseract["libtesseract.la<br/>Main Shared Library<br/>Makefile.am:120"]
    
    api_src["API Sources<br/>src/api/baseapi.cpp<br/>src/api/capi.cpp<br/>Makefile.am:135-144"]
    native_simd["libtesseract_native.la<br/>src/arch/dotproduct.cpp<br/>Makefile.am:153-160"]
    avx_simd["libtesseract_avx.la<br/>src/arch/dotproductavx.cpp<br/>Makefile.am:162-168"]
    sse_simd["libtesseract_sse.la<br/>src/arch/dotproductsse.cpp<br/>Makefile.am:194-200"]
    neon_simd["libtesseract_neon.la<br/>src/arch/dotproductneon.cpp<br/>Makefile.am:202-212"]
    
    libtesseract --> api_src
    libtesseract --> native_simd
    libtesseract --> avx_simd
    libtesseract --> sse_simd
    libtesseract --> neon_simd
    
    style libtesseract fill:#f9f9f9
    style native_simd fill:#f9f9f9
```

Sources: [Makefile.am:109-215]()

### SIMD Library Compilation Rules

Architecture-specific sub-libraries are defined as no-install LTLibraries (`noinst_LTLIBRARIES`) and linked into `libtesseract_la_LIBADD` when respective Automake conditionals are true [Makefile.am:149-209]().

| Convenience Library | Compiler Flag | Source Files |
|---------------------|---------------|--------------|
| `libtesseract_native.la` | `-O3 -ffast-math` | `src/arch/dotproduct.cpp` [Makefile.am:155-160]() |
| `libtesseract_avx.la` | `-mavx` | `src/arch/dotproductavx.cpp` [Makefile.am:163-165]() |
| `libtesseract_avx2.la` | `-mavx2` | `src/arch/intsimdmatrixavx2.cpp` [Makefile.am:171-173]() |
| `libtesseract_avx512.la` | `-mavx512f` | `src/arch/dotproductavx512.cpp` [Makefile.am:179-181]() |
| `libtesseract_fma.la` | `-mfma` | `src/arch/dotproductfma.cpp` [Makefile.am:187-189]() |
| `libtesseract_sse.la` | `-msse4.1` | `src/arch/dotproductsse.cpp`, `src/arch/intsimdmatrixsse.cpp` [Makefile.am:195-197]() |
| `libtesseract_neon.la` | `$(NEON_CXXFLAGS)` | `src/arch/dotproductneon.cpp`, `src/arch/intsimdmatrixneon.cpp` [Makefile.am:203-207]() |

Sources: [Makefile.am:149-212]()

## Runtime SIMD Detection

While Autotools builds architecture-specific static convenience libraries, runtime dispatch is managed by `SIMDDetect` in `src/arch/simddetect.cpp`.

**Runtime SIMD Selection Flow**

```mermaid
flowchart TD
    constructor["SIMDDetect::SIMDDetect()<br/>Executed at startup"]
    cpuid["Check CPUID / HWCAP"]
    detect_x86["x86 Feature Bits:<br/>AVX, AVX2, AVX512F, SSE4.1"]
    detect_arm["ARM Feature Bits:<br/>NEON capability"]
    set_pointers["Set Global Function Pointers:<br/>DotProduct / IntSimdMatrix"]
    
    constructor --> cpuid
    cpuid --> detect_x86
    cpuid --> detect_arm
    detect_x86 --> set_pointers
    detect_arm --> set_pointers
    
    style constructor fill:#f9f9f9
    style set_pointers fill:#f9f9f9
```

Sources: [src/arch/simddetect.cpp:150-293]()

## Summary

The Autotools build system provides robust POSIX-compliant script generation via `autogen.sh`, deep platform capability checks via `configure.ac`, and structured library assembly via `Makefile.am`.

Sources: [autogen.sh:1-126](), [configure.ac:1-627](), [Makefile.am:1-1738]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/issue-bug.yml](.github/ISSUE_TEMPLATE/issue-bug.yml)
- [.gitmodules](.gitmodules)
- [.mailmap](.mailmap)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ChangeLog](ChangeLog)
- [INSTALL.GIT.md](INSTALL.GIT.md)
- [Makefile.am](Makefile.am)
- [VERSION](VERSION)
- [cmake/CheckFunctions.cmake](cmake/CheckFunctions.cmake)
- [cmake/Configure.cmake](cmake/Configure.cmake)
- [cmake/SourceLists.cmake](cmake/SourceLists.cmake)
- [cmake/templates/TesseractConfig.cmake.in](cmake/templates/TesseractConfig.cmake.in)
- [configure.ac](configure.ac)
- [src/training/CMakeLists.txt](src/training/CMakeLists.txt)
- [src/training/unicharset/validate_myanmar.cpp](src/training/unicharset/validate_myanmar.cpp)
- [sw.cpp](sw.cpp)
- [unittest/README.md](unittest/README.md)
- [unittest/scanutils_test.cc](unittest/scanutils_test.cc)

</details>



This document describes Tesseract's CMake-based build system, which provides modern cross-platform compilation support for Windows, Linux, macOS, and other target platforms. CMake generates native build systems (Make, Ninja, Visual Studio, Xcode) from a single unified configuration (`CMakeLists.txt`).

For information about the Autotools build system, see [Autotools Build System](#2.1). For SIMD-specific optimizations, see [SIMD Optimization](#2.3). For CI/CD integration, see [CI/CD Pipelines](#2.4).

---

## Build System Architecture

The CMake build system is organized into a hierarchical structure where the root `CMakeLists.txt` orchestrates the overall build, handles target definitions, detects compiler flags and architecture-specific SIMD kernels, and delegates sub-components to auxiliary files and subdirectories.

### CMake File Structure and Code Entity Mapping

```mermaid
graph TB
    ROOT["CMakeLists.txt"]
    CONFIGURE["cmake/Configure.cmake<br/>check_includes / check_functions"]
    BUILDOPT["cmake/BuildOptimizations.cmake<br/>apply_modern_optimizations"]
    TRAINING["src/training/CMakeLists.txt<br/>add_library(common_training)"]
    CONFIGTEMPLATE["cmake/templates/TesseractConfig.cmake.in<br/>find_package(Tesseract)"]
    PCTEMPLATE["tesseract.pc.cmake<br/>pkg-config generator"]
    VERSIONH["include/tesseract/version.h.in<br/>TESSERACT_VERSION_STR"]
    AUTO_H["config_auto.h<br/>Autoconf-like definitions"]

    ROOT --> CONFIGURE
    ROOT --> BUILDOPT
    ROOT --> TRAINING
    ROOT --> CONFIGTEMPLATE
    ROOT --> PCTEMPLATE
    ROOT --> VERSIONH
    CONFIGURE --> AUTO_H

    style ROOT fill:#f9f9f9
    style CONFIGURE fill:#e8e8e8
    style TRAINING fill:#f9f9f9
    style CONFIGTEMPLATE fill:#e8e8e8
```

**Sources:** [CMakeLists.txt:1-115](), [cmake/Configure.cmake:1-132](), [src/training/CMakeLists.txt:1-130]()

---

## CMake Requirements and Initial Setup

### Version and Policies

The build system requires CMake 3.22 or later for modern features, including precompiled headers, unity builds, and improved target management [CMakeLists.txt:11-12]().

```cmake
cmake_minimum_required(VERSION 3.22 FATAL_ERROR)
```

**Key policies configured:**
- **CMP0091**: MSVC runtime library selection (set to `NEW` on Windows) [CMakeLists.txt:36-39]()
- **CMP0069**: Link-time optimization support via `check_ipo_supported` [CMakeLists.txt:151-153]()
- **CMP0074**: Package root variables for external find modules (like ICU) [src/training/CMakeLists.txt:4-6]()

In-source builds are explicitly prohibited to prevent tree contamination:

```cmake
if("${CMAKE_CURRENT_SOURCE_DIR}" STREQUAL "${CMAKE_CURRENT_BINARY_DIR}")
  message(FATAL_ERROR "CMake generation is not possible within the source directory!")
endif()
```

**Sources:** [CMakeLists.txt:11-25](), [CMakeLists.txt:36-39](), [src/training/CMakeLists.txt:4-6]()

### Version Detection

Version information is read from the `VERSION` file [CMakeLists.txt:49-55](). If a `.git` directory exists, git metadata is queried via `git describe --abbrev=4` [CMakeLists.txt:56-63]().

**Sources:** [CMakeLists.txt:49-64]()

---

## Build Options

The build system defines several configuration options controlling compilation features, optional dependencies, and code paths via `option()` calls:

| Option | Default | Purpose |
|--------|---------|---------|
| `OPENMP_BUILD` | `OFF` | Build with OpenMP parallel support [CMakeLists.txt:91]() |
| `GRAPHICS_DISABLED` | `OFF` | Disable ScrollView interactive graphics [CMakeLists.txt:92]() |
| `DISABLED_LEGACY_ENGINE` | `OFF` | Exclude legacy OCR engine code [CMakeLists.txt:93]() |
| `ENABLE_LTO` | `OFF` | Enable link-time optimization (IPO) [CMakeLists.txt:94]() |
| `FAST_FLOAT` | `ON` | Enable float operations for LSTM [CMakeLists.txt:95]() |
| `ENABLE_NATIVE` | `OFF` | Enable host CPU optimization (`-march=native`) [CMakeLists.txt:96-99]() |
| `BUILD_TRAINING_TOOLS` | `ON` | Build training executables [CMakeLists.txt:100]() |
| `BUILD_TESTS` | `OFF` | Build Google Test suite [CMakeLists.txt:101]() |
| `USE_SYSTEM_GTEST` | `OFF` | Use system-installed GoogleTest/GoogleMock [CMakeLists.txt:102]() |
| `USE_SYSTEM_ICU` | `OFF` | Use system ICU library for training tools [CMakeLists.txt:103]() |
| `DISABLE_TIFF` | `OFF` | Exclude libtiff dependency [CMakeLists.txt:104]() |
| `DISABLE_ARCHIVE` | `OFF` | Exclude libarchive dependency [CMakeLists.txt:105]() |
| `DISABLE_CURL` | `OFF` | Exclude libcurl dependency [CMakeLists.txt:106]() |
| `INSTALL_CONFIGS` | `ON` | Install configuration files under `share/tessdata` [CMakeLists.txt:107]() |
| `ENABLE_UNITY_BUILD` | `OFF` | Enable Unity/Jumbo batch builds [CMakeLists.txt:110]() |
| `ENABLE_PRECOMPILED_HEADERS` | `ON` | Enable precompiled headers (`target_precompile_headers`) [CMakeLists.txt:111]() |
| `ENABLE_CCACHE` | `ON` | Enable `ccache` compiler launcher integration [CMakeLists.txt:112]() |
| `ENABLE_NINJA_POOL` | `ON` | Manage parallelism via Ninja job pools [CMakeLists.txt:113]() |

**Sources:** [CMakeLists.txt:91-114]()

---

## Compiler Detection and Standards

### C++ Standard Selection

The build system attempts to target C++17 by default, upgrading to C++20 if supported by the compiler features check [CMakeLists.txt:136-140]().

```cmake
set(CMAKE_CXX_STANDARD 17)
if("cxx_std_20" IN_LIST CMAKE_CXX_COMPILE_FEATURES)
  set(CMAKE_CXX_STANDARD 20)
endif()
set(CMAKE_CXX_STANDARD_REQUIRED ON)
```

Non-GNU compilers disable language extensions (`set(CMAKE_CXX_EXTENSIONS OFF)`) [CMakeLists.txt:141-144]().

**Sources:** [CMakeLists.txt:136-144]()

### Symbol Visibility and Build Types

If building shared libraries (`BUILD_SHARED_LIBS`), hidden symbol visibility is enforced (`set(CMAKE_CXX_VISIBILITY_PRESET hidden)`) [CMakeLists.txt:146-148](). If no `CMAKE_BUILD_TYPE` is specified, it defaults to `Release` [CMakeLists.txt:126-132]().

**Sources:** [CMakeLists.txt:126-148]()

---

## SIMD Architecture Detection and Code Entity Mapping

Tesseract selectively compiles performance-critical dot-product and matrix multiplication kernels with specific SIMD instruction set flags.

### SIMD Kernel Compilation Flow

```mermaid
graph TD
    SYS["CMAKE_SYSTEM_PROCESSOR"] --> IS_X86{"x86 / x86_64 / AMD64"}
    SYS --> IS_ARM64{"aarch64 / arm64"}
    SYS --> IS_ARM32{"arm*"}
    
    IS_X86 -->|MSVC| MSVC_SIMD["Set /arch:AVX, /arch:AVX2, etc."]
    IS_X86 -->|GCC/Clang| GCC_SIMD["check_cxx_compiler_flag(-mavx, -mavx2, -msse4.1)"]
    
    IS_ARM64 --> NEON_DEF["Define HAVE_NEON = TRUE<br/>src/arch/dotproductneon.cpp"]
    IS_ARM32 --> ARM_CHECK["check_cxx_compiler_flag(-mfpu=neon)"]
    
    MSVC_SIMD --> TARGETS["Compile libtesseract_avx, libtesseract_avx2, libtesseract_sse, etc."]
    GCC_SIMD --> TARGETS
    
    style SYS fill:#f9f9f9
    style TARGETS fill:#e8e8e8
```

**Sources:** [CMakeLists.txt:175-294]()

### SIMD Targets and Source Mapping

| Instruction Set | Source File Entity | Compiler Flag (GCC/Clang) | Compiler Flag (MSVC) |
|-----------------|--------------------|---------------------------|----------------------|
| **Baseline** | `src/arch/dotproduct.cpp` | `-O3 -ffast-math` | `/fp:fast` |
| **AVX** | `src/arch/dotproductavx.cpp` [CMakeLists.txt:165]() | `-mavx` [CMakeLists.txt:163]() | `/arch:AVX` [CMakeLists.txt:180]() |
| **AVX2** | `src/arch/intsimdmatrixavx2.cpp` [CMakeLists.txt:173]() | `-mavx2` [CMakeLists.txt:171]() | `/arch:AVX2` [CMakeLists.txt:184]() |
| **AVX512F** | `src/arch/dotproductavx512.cpp` [CMakeLists.txt:181]() | `-mavx512f` [CMakeLists.txt:179]() | `/arch:AVX512` [CMakeLists.txt:188]() |
| **FMA** | `src/arch/dotproductfma.cpp` [CMakeLists.txt:189]() | `-mfma` [CMakeLists.txt:187]() | `-D__FMA__` |
| **SSE4.1** | `src/arch/dotproductsse.cpp`, `src/arch/intsimdmatrixsse.cpp` [CMakeLists.txt:197]() | `-msse4.1` [CMakeLists.txt:195]() | `-D__SSE4_1__` |
| **NEON** | `src/arch/dotproductneon.cpp` | platform default / `-mfpu=neon` | built-in (ARM64) |

**Sources:** [CMakeLists.txt:160-294]()

---

## Dependency Resolution

### Dependency Resolution Strategy

```mermaid
graph TD
    SW_CHK{"SW_BUILD enabled?"} -->|Yes| SW_DEP["sw_add_package(leptonica, libarchive)"]
    SW_CHK -->|No| PKG_CONFIG["find_package(PkgConfig)<br/>pkg_check_modules(Leptonica lept)"]
    
    PKG_CONFIG --> LEPTONICA_CHECK{"Leptonica found?"}
    LEPTONICA_CHECK -->|No| ERR["FATAL_ERROR: Leptonica required"]
    LEPTONICA_CHECK -->|Yes| OPT_DEPS["Find optional: TIFF, LibArchive, CURL"]
    
    OPT_DEPS --> TRAINING_CHK{"BUILD_TRAINING_TOOLS?"}
    TRAINING_CHK -->|Yes| ICU_CHK["Find ICU and Pango/Cairo"]
    TRAINING_CHK -->|No| FINISH["Dependencies Resolved"]
    
    style SW_CHK fill:#f9f9f9
    style ERR fill:#ffe0e0
    style FINISH fill:#e8f5e8
```

**Sources:** [CMakeLists.txt:443-531](), [src/training/CMakeLists.txt:11-75]()

### Leptonica and Optional Libraries

- **Leptonica**: Mandatory dependency. Minimum version is `1.80` [CMakeLists.txt:70](). Discovered via CMake config mode or `pkg-config` [CMakeLists.txt:468-486]().
- **TIFF**: Checked via `find_package(TIFF)` or `pkg-config` (`libtiff-4`) [CMakeLists.txt:489-502]().
- **libarchive**: Checked for compressed training data support [CMakeLists.txt:503-516]().
- **libcurl**: Checked for URL retrieval utilities [CMakeLists.txt:517-530]().

**Sources:** [CMakeLists.txt:70](), [CMakeLists.txt:468-530]()

---

## Configuration Header Generation

The CMake build system generates configuration headers to pass compile-time feature flags into source code:

1. **`config_auto.h`**: Generated from configuration checks and templates via `configure_file()` in `[cmake/Configure.cmake:67-132]()`. Defines macros such as `PACKAGE_VERSION`, `GRAPHICS_DISABLED`, `FAST_FLOAT`, `DISABLED_LEGACY_ENGINE`, `HAVE_TIFFIO_H`, `HAVE_NEON`, `HAVE_LIBARCHIVE`, and `HAVE_LIBCURL` [cmake/Configure.cmake:112-122]().
2. **`version.h`**: Generated from `include/tesseract/version.h.in` to expose `TESSERACT_MAJOR_VERSION`, `TESSERACT_MINOR_VERSION`, `TESSERACT_MICRO_VERSION`, and `TESSERACT_VERSION_STR` [CMakeLists.txt:564-565]().

**Sources:** [CMakeLists.txt:547-565](), [cmake/Configure.cmake:67-132]()

---

## Core Library Target (`libtesseract`) and Executables

The primary library target `libtesseract` is assembled from core source files, API handlers, architecture SIMD files, and optional legacy engine files [CMakeLists.txt:663-847]().

```cmake
add_library(libtesseract ${LIBTESSFILES})
```

- **Output Properties**: Sets library version information (`VERSION` and `SOVERSION`) [CMakeLists.txt:935-940]() and custom output names (e.g., `tesseract55.dll` / `libtesseract.so`) [CMakeLists.txt:942-947]().
- **Include Directories**: Uses generator expressions (`$<BUILD_INTERFACE:...>`) to link public and private include paths [CMakeLists.txt:897-912]().
- **Link Dependencies**: Links against Leptonica, OpenMP, libarchive, libcurl, and platform libraries (`ws2_32` on Windows) [CMakeLists.txt:920-965]().

The command-line tool `tesseract` is built as a lightweight wrapper executable linked against `libtesseract` [CMakeLists.txt:988-989]().

**Sources:** [CMakeLists.txt:663-989]()

---

## Training Tools Build Structure

Training utilities are managed in `src/training/CMakeLists.txt` [src/training/CMakeLists.txt:1-462]() and divided into modular helper libraries and executables:

- **`common_training`**: Core training helper routines (`commandlineflags.cpp`, `commontraining.cpp`, `ctc.cpp`, `networkbuilder.cpp`) [src/training/CMakeLists.txt:82-130]().
- **`unicharset_training`**: Unicode handling utilities, requiring ICU [src/training/CMakeLists.txt:65-75](), [src/training/CMakeLists.txt:141-156]().
- **Training Executables**: Standalone binaries such as `combine_tessdata`, `lstmtraining`, `combine_lang_model`, `unicharset_extractor`, and `text2image` [src/training/CMakeLists.txt:166-462]().

**Sources:** [src/training/CMakeLists.txt:1-462]()

---

## Modern Build Optimizations

The build system incorporates `cmake/BuildOptimizations.cmake` to apply compilation enhancements:

- **ccache Integration**: Automatically configures compiler launchers if `ccache` is found [CMakeLists.txt:402-415]().
- **Ninja Job Pools**: Manages parallel compilation versus linking loads when using the Ninja generator [CMakeLists.txt:417-434](), [CMakeLists.txt:892-895]().
- **Unity Builds**: Combines source files into batch compilation units (`UNITY_BUILD_BATCH_SIZE 16`) [CMakeLists.txt:850-854]().
- **Precompiled Headers (PCH)**: Pre-compiles standard library headers (`<vector>`, `<string>`, `<memory>`, etc.) while excluding SIMD files (`SKIP_PRECOMPILE_HEADERS`) whose flags conflict [CMakeLists.txt:857-889]().

**Sources:** [CMakeLists.txt:401-434](), [CMakeLists.txt:849-895](), [cmake/BuildOptimizations.cmake:1-149]()

---

## Installation and Package Configuration

- **Installation Targets**: Installs runtime binaries, libraries (`libtesseract`), export targets (`TesseractTargets`), headers under `include/tesseract`, and config files (`share/tessdata`) [CMakeLists.txt:989]().
- **Package Configuration**: Generates `TesseractConfig.cmake` and `TesseractConfigVersion.cmake` via `[cmake/templates/TesseractConfig.cmake.in]()` to support downstream integration via `find_package(Tesseract REQUIRED)` [CMakeLists.txt:989](), [cmake/templates/TesseractConfig.cmake.in:1-39]().
- **pkg-config**: Generates `tesseract.pc` for pkg-config environments [CMakeLists.txt:989]().

**Sources:** [CMakeLists.txt:989](), [cmake/templates/TesseractConfig.cmake.in:1-39]()

---

## Example Build Commands

### Basic Release Build
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
sudo cmake --install build
```

### Optimized Build with Unity and Precompiled Headers
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release \
  -DENABLE_LTO=ON \
  -DENABLE_UNITY_BUILD=ON \
  -DENABLE_PRECOMPILED_HEADERS=ON
cmake --build build -j$(nproc)
```

### Ninja Build with ccache
```bash
cmake -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DENABLE_CCACHE=ON \
  -DENABLE_NINJA_POOL=ON
ninja -C build
```

**Sources:** [CMakeLists.txt:1-115](), [INSTALL.GIT.md:53-65]()

---
**Sources:** [CMakeLists.txt:1-115](), [cmake/Configure.cmake:1-132](), [src/training/CMakeLists.txt:1-130](), [cmake/templates/TesseractConfig.cmake.in:1-39](), [INSTALL.GIT.md:53-65]()

---

# Page: SIMD Optimization

# SIMD Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog](ChangeLog)
- [Makefile.am](Makefile.am)
- [VERSION](VERSION)
- [cmake/Configure.cmake](cmake/Configure.cmake)
- [cmake/SourceLists.cmake](cmake/SourceLists.cmake)
- [configure.ac](configure.ac)
- [src/arch/dotproduct.h](src/arch/dotproduct.h)
- [src/arch/dotproductavx.cpp](src/arch/dotproductavx.cpp)
- [src/arch/dotproductfma.cpp](src/arch/dotproductfma.cpp)
- [src/arch/dotproductneon.cpp](src/arch/dotproductneon.cpp)
- [src/arch/dotproductsse.cpp](src/arch/dotproductsse.cpp)
- [src/arch/intsimdmatrix.cpp](src/arch/intsimdmatrix.cpp)
- [src/arch/intsimdmatrix.h](src/arch/intsimdmatrix.h)
- [src/arch/intsimdmatrixavx2.cpp](src/arch/intsimdmatrixavx2.cpp)
- [src/arch/intsimdmatrixneon.cpp](src/arch/intsimdmatrixneon.cpp)
- [src/arch/intsimdmatrixsse.cpp](src/arch/intsimdmatrixsse.cpp)
- [src/arch/simddetect.cpp](src/arch/simddetect.cpp)
- [src/arch/simddetect.h](src/arch/simddetect.h)
- [src/lstm/weightmatrix.cpp](src/lstm/weightmatrix.cpp)
- [src/lstm/weightmatrix.h](src/lstm/weightmatrix.h)
- [src/tesseract.cpp](src/tesseract.cpp)
- [src/training/CMakeLists.txt](src/training/CMakeLists.txt)
- [sw.cpp](sw.cpp)
- [unittest/fullyconnected_test.cc](unittest/fullyconnected_test.cc)
- [unittest/intsimdmatrix_test.cc](unittest/intsimdmatrix_test.cc)

</details>



## Purpose and Scope
This page documents the CPU-specific SIMD (Single Instruction, Multiple Data) optimization subsystems in Tesseract OCR. It covers automatic hardware capability detection at build-time and runtime (`SIMDDetect`), dynamic function dispatch for floating-point dot products (`DotProduct`), 8-bit quantized matrix-vector multiplication kernels (`IntSimdMatrix`), build system integration across Autotools, CMake, and `sw`, and testing strategies.

---

## Architecture Detection

The `SIMDDetect` class [src/arch/simddetect.h:32-96]() serves as the central component for hardware capability detection and optimal implementation selection.

```mermaid
graph TB
    subgraph "DetectionSystem"
        SIMDDetect["tesseract::SIMDDetect"] --> cpuid["__get_cpuid() / xgetbv()"]
        SIMDDetect --> auxv["getauxval() / elf_aux_info()"]
        SIMDDetect --> android["android_getCpuFamily()"]
    end
    
    subgraph "SupportedArchitectures"
        x86["x86/x64"] --> sse["SSE4.1"]
        x86 --> avx["AVX"]
        x86 --> avx2["AVX2"]
        x86 --> avx512f["AVX512F"]
        x86 --> fma["FMA"]
        
        arm["ARM"] --> neon["NEON"]
        
        riscv["RISC-V"] --> rvv["RVV"]
    end
    
    subgraph "RuntimeSelection"
        DotProduct["tesseract::DotProductFunction DotProduct"]
        IntSimdMatrix["tesseract::IntSimdMatrix"]
    end
    
    SIMDDetect --> DotProduct
    SIMDDetect --> IntSimdMatrix
```

**Sources:** [src/arch/simddetect.cpp:90-293](), [src/arch/simddetect.h:32-96]()

The `SIMDDetect` constructor performs platform-specific feature detection using system calls and processor identification:

| Platform | Detection Method | Static Flags Set |
|----------|------------------|------------------|
| Intel x86/x64 | `__get_cpuid()` + `xgetbv()` | `avx_available_`, `avx2_available_`, `avx512F_available_`, `sse_available_`, `fma_available_` |
| ARM 64-bit | Compile-time constant | `neon_available_ = true` |
| ARM 32-bit | `getauxval(AT_HWCAP)`, `elf_aux_info()`, `android_getCpuFeatures()` | `neon_available_` |
| RISC-V | `getauxval(AT_HWCAP)`, `elf_aux_info()` | `rvv_available_` |

**Sources:** [src/arch/simddetect.cpp:154-251](), [configure.ac:136-229]()

---

## Build System Integration

The SIMD optimization system integrates with Autotools, CMake, and the `sw` build system to compile architecture-specific implementations conditionally.

```mermaid
graph LR
    subgraph "ConfigureDetection"
        configure["configure.ac / CMakeLists.txt"] --> compile_flags["AX_CHECK_COMPILE_FLAG"]
        compile_flags --> defines["Conditional Defines"]
    end
    
    subgraph "ConditionalCompilation"
        defines --> avx_src["src/arch/dotproductavx.cpp"]
        defines --> avx2_src["src/arch/intsimdmatrixavx2.cpp"]
        defines --> sse_src["src/arch/dotproductsse.cpp"]
        defines --> neon_src["src/arch/dotproductneon.cpp"]
        defines --> rvv_src["src/arch/intsimdmatrixrvv.cpp"]
    end
    
    subgraph "LibraryTargets"
        avx_src --> libtesseract_avx["libtesseract_avx.la"]
        avx2_src --> libtesseract_avx2["libtesseract_avx2.la"]
        sse_src --> libtesseract_sse["libtesseract_sse.la"]
        neon_src --> libtesseract_neon["libtesseract_neon.la"]
    end
```

**Sources:** [configure.ac:136-209](), [Makefile.am:149-209](), [CMakeLists.txt:175-187]()

Each SIMD variant compiles into separate convenience libraries or compilation units with architecture-specific compiler flags:

| Library Target / Module | Compiler Flags | Source Files |
|-------------------------|---------------|--------------|
| `libtesseract_avx.la` | `-mavx` | `src/arch/dotproductavx.cpp` [Makefile.am:163-166]() |
| `libtesseract_avx2.la` | `-mavx2` | `src/arch/intsimdmatrixavx2.cpp` [Makefile.am:171-174]() |
| `libtesseract_avx512.la` | `-mavx512f` | `src/arch/dotproductavx512.cpp` [Makefile.am:179-182]() |
| `libtesseract_fma.la` | `-mfma` | `src/arch/dotproductfma.cpp` [Makefile.am:187-190]() |
| `libtesseract_sse.la` | `-msse4.1` | `src/arch/dotproductsse.cpp`, `src/arch/intsimdmatrixsse.cpp` [Makefile.am:195-198]() |
| `libtesseract_neon.la` | `-mfpu=neon` (ARM32), `-O3` | `src/arch/dotproductneon.cpp`, `src/arch/intsimdmatrixneon.cpp` [Makefile.am:203-206]() |

**Sources:** [Makefile.am:149-209](), [sw.cpp:64-88]()

---

## Dot Product Optimization

The dot product function is a critical operation used extensively in neural network computations (`WeightMatrix::MatrixDotVectorInternal`) and is optimized for each SIMD architecture.

```mermaid
graph TB
    subgraph "FunctionPointerSystem"
        DotProduct["tesseract::DotProduct"]
        
        DotProduct --> DotProductGeneric["DotProductGeneric()"]
        DotProduct --> DotProductSSE["DotProductSSE()"]
        DotProduct --> DotProductAVX["DotProductAVX()"]
        DotProduct --> DotProductFMA["DotProductFMA()"]
        DotProduct --> DotProductAVX512F["DotProductAVX512F()"]
        DotProduct --> DotProductNEON["DotProductNEON()"]
    end
    
    subgraph "SelectionLogic"
        detector["tesseract::SIMDDetect"] --> selection_priority["Priority: AVX512F > AVX2 > AVX > SSE4.1 > NEON > Generic"]
    end
    
    subgraph "UsagePoints"
        WeightMatrix["tesseract::WeightMatrix::MatrixDotVectorInternal()"]
    end
    
    selection_priority --> DotProduct
    DotProduct --> WeightMatrix
```

**Sources:** [src/arch/simddetect.cpp:253-285](), [src/lstm/weightmatrix.cpp:99-111]()

The system maintains a global function pointer `DotProduct` [src/arch/simddetect.cpp:87]() that is initialized to the most optimal implementation available on the target hardware.

---

## Integer Matrix Operations

The `IntSimdMatrix` system provides optimized 8-bit integer matrix-vector multiplication specifically designed for LSTM neural network inference.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        base["tesseract::IntSimdMatrix"] --> function_ptr["matrixDotVectorFunction"]
        base --> params["SIMD Parameters"]
        
        params --> num_outputs["num_outputs_per_register_"]
        params --> max_registers["max_output_registers_"]
        params --> num_inputs["num_inputs_per_register_"]
        params --> input_groups["num_inputs_per_group_"]
    end
    
    subgraph "ImplementationInstances"
        intSimdMatrixSSE["tesseract::IntSimdMatrix::intSimdMatrixSSE"]
        intSimdMatrixAVX2["tesseract::IntSimdMatrix::intSimdMatrixAVX2"]
        intSimdMatrixNEON["tesseract::IntSimdMatrix::intSimdMatrixNEON"]
        intSimdMatrixRVV["tesseract::IntSimdMatrix::intSimdMatrixRVV"]
    end
    
    subgraph "WeightMatrixIntegration"
        ConvertToInt["tesseract::WeightMatrix::ConvertToInt()"] --> shaped_w["shaped_w_ vector"]
        MatrixDotVector["tesseract::IntSimdMatrix::MatrixDotVector()"] --> function_ptr
    end
    
    base --> intSimdMatrixSSE
    base --> intSimdMatrixAVX2
    base --> intSimdMatrixNEON
    base --> intSimdMatrixRVV
```

**Sources:** [src/arch/intsimdmatrix.h:64-123](), [src/lstm/weightmatrix.cpp:183-213]()

The integer matrix system uses a weight reshaping strategy to optimize memory access patterns for SIMD operations. Each implementation defines specific parameters for register utilization:

| Implementation | Outputs/Register | Max Registers | Inputs/Register | Input Groups |
|----------------|------------------|---------------|-----------------|--------------|
| SSE | 4 | 2 | 16 | 4 |
| AVX2 | 8 | 8 | 32 | 4 |
| NEON | 8 | 1 | 8 | 8 |

**Sources:** [src/arch/intsimdmatrixsse.cpp:31-39](), [src/arch/intsimdmatrixavx2.cpp:40-49](), [src/arch/intsimdmatrixneon.cpp:31-39]()

---

## Runtime Configuration

The SIMD system supports runtime configuration through environment variables and configuration parameters for testing and debugging purposes [src/arch/simddetect.cpp:89-113]().

The `DOTPRODUCT` environment variable can override the automatically detected dispatcher at startup:
- `auto`: Default hardware-detected implementation [src/arch/simddetect.cpp:89]()
- `generic`: Forces scalar fallback (`DotProductGeneric`) [src/arch/simddetect.cpp:150]()
- Architecture-specific overrides (`sse`, `avx`, `avx2`, `avx512f`, `neon`, etc.)

**Sources:** [src/arch/simddetect.cpp:89-113]()

---

## Integration with Neural Networks

The SIMD optimizations are leveraged by the LSTM neural network engine via `WeightMatrix` [src/lstm/weightmatrix.cpp:99-111]().

1. **Weight Quantization**: Converting floating-point weights to 8-bit integers via `WeightMatrix::ConvertToInt()` [src/lstm/weightmatrix.cpp:183-213]() with per-row scaling factors.
2. **Memory Layout Optimization**: Reshaping weight matrices into layout structures (`shaped_w_`) tailored for SIMD dot-product routines.
3. **Runtime Dispatch**: Invoking `IntSimdMatrix::MatrixDotVector()` which dispatches to the architecture-specific kernel function pointer [src/arch/intsimdmatrix.h:64-123]().

**Sources:** [src/lstm/weightmatrix.cpp:99-213]()

---

## Testing and Validation

The SIMD subsystem is validated via unit tests in `IntSimdMatrixTest` [unittest/intsimdmatrix_test.cc:28-137]().

```mermaid
graph TB
    subgraph "TestFramework"
        IntSimdMatrixTest["tesseract::IntSimdMatrixTest"]
        ExpectEqualResults["ExpectEqualResults()"]
        
        IntSimdMatrixTest --> InitRandom["InitRandom()"]
        IntSimdMatrixTest --> RandomVector["RandomVector()"]
        IntSimdMatrixTest --> RandomScales["RandomScales()"]
    end
    
    subgraph "ImplementationTests"
        TEST_C["TEST_F(IntSimdMatrixTest, C)"]
        TEST_SSE["TEST_F(IntSimdMatrixTest, SSE)"]
        TEST_AVX2["TEST_F(IntSimdMatrixTest, AVX2)"]
    end
    
    subgraph "ValidationStrategy"
        base_result["Base C++ Result"]
        simd_result["SIMD Implementation Result"]
        comparison["EXPECT_FLOAT_EQ Comparison"]
    end
    
    ExpectEqualResults --> base_result
    ExpectEqualResults --> simd_result
    base_result --> comparison
    simd_result --> comparison
```

**Sources:** [unittest/intsimdmatrix_test.cc:28-137]()

The test suite ensures bit-level and precision-level parity by comparing results from architecture-specific SIMD kernels against the reference scalar C++ implementation across a wide range of matrix dimensions [unittest/intsimdmatrix_test.cc:62-98]().

**Sources:** [unittest/intsimdmatrix_test.cc:28-137]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autotools-macos.yml](.github/workflows/autotools-macos.yml)
- [.github/workflows/autotools-openmp.yml](.github/workflows/autotools-openmp.yml)
- [.github/workflows/autotools.yml](.github/workflows/autotools.yml)
- [.github/workflows/cifuzz.yml](.github/workflows/cifuzz.yml)
- [.github/workflows/cmake-win64.yml](.github/workflows/cmake-win64.yml)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/installer-for-windows.yml](.github/workflows/installer-for-windows.yml)
- [.github/workflows/msys2.yml](.github/workflows/msys2.yml)
- [.github/workflows/sw.yml](.github/workflows/sw.yml)
- [.github/workflows/unittest-disablelegacy.yml](.github/workflows/unittest-disablelegacy.yml)
- [.github/workflows/unittest-macos.yml](.github/workflows/unittest-macos.yml)
- [.github/workflows/unittest.yml](.github/workflows/unittest.yml)
- [.github/workflows/vcpkg.yml](.github/workflows/vcpkg.yml)
- [appveyor.yml](appveyor.yml)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) infrastructure for Tesseract OCR. The pipelines handle automated building, testing, and packaging across multiple platforms and build systems. For information about the build system configurations themselves, see [Image Preprocessing](#4.1). For testing frameworks and methodologies, see [Core Infrastructure](#6).

## Overview

Tesseract's CI/CD infrastructure consists of 14 GitHub Actions workflows and 1 AppVeyor configuration, providing comprehensive automated testing across multiple platforms, build systems, and configurations. The system validates builds using CMake, Autotools, and SW (Software Network) package manager, targeting Linux (Ubuntu, Fedora), macOS (both Intel and Apple Silicon), and Windows platforms.

Title: CI/CD Workflow Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        CW[".github/workflows/cmake.yml"]
        CW64[".github/workflows/cmake-win64.yml"]
        AW[".github/workflows/autotools.yml"]
        SW[".github/workflows/sw.yml"]
        UW[".github/workflows/unittest.yml"]
    end
    
    subgraph "AppVeyor CI"
        AY["appveyor.yml"]
    end
    
    subgraph "Build & Test Scripts"
        AG["autogen.sh"]
        CM["CMakeLists.txt"]
        MA["Makefile.am"]
        BA["test/testing/basicapitest.cpp"]
    end
    
    CW --> CM
    CW64 --> CM
    AW --> AG
    AW --> MA
    SW --> AY
    UW --> BA
    AY --> AY
```
Sources: [.github/workflows/cmake.yml:1-164](), [.github/workflows/cmake-win64.yml:1-140](), [.github/workflows/autotools.yml:1-129](), [.github/workflows/sw.yml:1-89](), [.github/workflows/unittest.yml:1-93](), [appveyor.yml:1-48]()

**Workflow Categories:**

| Category | Workflows | Purpose |
|----------|-----------|---------|
| **Primary Build** | `cmake.yml`, `cmake-win64.yml`, `autotools.yml`, `autotools-macos.yml` | Platform-specific builds with matrix testing |
| **Unit Testing** | `unittest.yml`, `unittest-macos.yml`, `unittest-disablelegacy.yml` | Sanitizer builds and legacy-disabled testing |
| **Alternative Builds** | `sw.yml`, `vcpkg.yml`, `msys2.yml`, `autotools-openmp.yml` | Package manager integration and performance testing |
| **Security/Quality** | `codeql-analysis.yml`, `cifuzz.yml` | Static analysis and fuzz testing |
| **Deployment** | `installer-for-windows.yml` | Windows installer generation |

All workflows clone `egorpugin/tessdata` for test data and execute `basicapitest.cpp` for API validation. Multi-language OCR tests validate Hindi (hin), Vietnamese (vie), Hebrew (heb), Arabic (ara), and French (fra) recognition [.github/workflows/cmake.yml:120-140](), [.github/workflows/autotools.yml:28-110]().

Sources: [.github/workflows/cmake.yml:1-164](), [.github/workflows/cmake-win64.yml:1-140](), [.github/workflows/autotools.yml:1-129](), [.github/workflows/sw.yml:1-89](), [.github/workflows/unittest.yml:1-93](), [.github/workflows/codeql-analysis.yml:1-85](), [.github/workflows/cifuzz.yml:1-33](), [appveyor.yml:1-48]()

## GitHub Actions Workflows

### Primary Build Workflows

The core build infrastructure uses several GitHub Actions workflows that cover different build systems and platform combinations.

#### Platform-Specific Build Workflows

Title: Build Execution Flow and Script Mapping
```mermaid
flowchart TD
    subgraph "Workflow Configuration Space"
        W1[".github/workflows/autotools.yml"]
        W2[".github/workflows/sw.yml"]
    end
    
    subgraph "Build Execution Entities"
        E1["autogen.sh"]
        E2["configure.ac"]
        E3["Makefile.am"]
        E4["sw command-line client"]
    end
    
    subgraph "Test Execution Entities"
        T1["test/testing/basicapitest.cpp"]
        T2["tessdata_unittest repository"]
    end
    
    W1 --> E1
    E1 --> E2
    E2 --> E3
    W2 --> E4
    E3 --> T1
    E4 --> T2
```
Sources: [.github/workflows/autotools.yml:51-87](), [.github/workflows/sw.yml:30-68](), [appveyor.yml:20-35]()

Sources: [.github/workflows/cmake.yml:1-159](), [.github/workflows/cmake-win64.yml:1-140](), [.github/workflows/autotools.yml:1-129](), [.github/workflows/autotools-macos.yml:1-203](), [.github/workflows/sw.yml:1-89]()

#### Build Matrix Configuration

The workflows use extensive build matrices to test multiple compiler and configuration combinations:

| Workflow | OS Variants | Compilers | Build System | Trigger | File Reference |
|----------|-------------|-----------|--------------|---------|----------------|
| `cmake.yml` | ubuntu-22.04/24.04, macos-14/15 | clang++-15, g++-12/14 | CMake + Ninja | Push/PR to cmake/**, CMakeLists.txt | [.github/workflows/cmake.yml:4-15]() |
| `autotools.yml` | ubuntu-22.04/24.04 | clang++-15, g++-11/12/14 | Autotools | Schedule: 0 20 * * * | [.github/workflows/autotools.yml:4-7]() |
| `autotools-macos.yml` | macos-latest | clang++ | Autotools (Homebrew + MacPorts) | Schedule: 0 20 * * * | [.github/workflows/autotools-macos.yml:4-8]() |
| `cmake-win64.yml` | windows-latest | MSVC 2022 | CMake + Ninja | Push/PR to cmake/**, schedule, manual | [.github/workflows/cmake-win64.yml:4-16]() |
| `sw.yml` | windows-2022, macos-latest, ubuntu-22.04+fedora | Platform default | SW (`sw.cpp`) | Schedule: 0 0 */3 * * | [.github/workflows/sw.yml:3-6]() |
| `vcpkg.yml` | windows-latest | MSVC | CMake + vcpkg toolchain | Schedule: 0 23 * * * | [.github/workflows/vcpkg.yml:4-8]() |
| `msys2.yml` | windows-latest (MINGW64) | mingw-w64-x86_64-gcc | Autotools | Schedule: 0 17 * * * | [.github/workflows/msys2.yml:3-6]() |

Sources: [.github/workflows/cmake.yml:19-32](), [.github/workflows/autotools.yml:10-21](), [.github/workflows/cmake-win64.yml:18-26](), [.github/workflows/sw.yml:8-19](), [.github/workflows/vcpkg.yml:10-17](), [.github/workflows/msys2.yml:8-16]()

### Testing and Quality Assurance Workflows

#### Unit Testing Infrastructure

Sources: [.github/workflows/unittest.yml:1-93](), [.github/workflows/unittest-macos.yml:1-77](), [.github/workflows/unittest-disablelegacy.yml:1-77](), [.github/workflows/cifuzz.yml:1-33](), [.github/workflows/codeql-analysis.yml:1-85]()

#### Test Data and Validation

All testing workflows download standardized test data and perform multi-language OCR validation [.github/workflows/cmake.yml:120-140](), [.github/workflows/autotools.yml:28-110]().

**OCR Test Commands:**

```bash
# List available languages
tesseract --list-langs --tessdata-dir ../tessdata

# English (OEM 1 = LSTM only)
tesseract test/testing/phototest.tif - --oem 1 --tessdata-dir ../tessdata

# Hindi
tesseract test/testing/raaj.tif - -l hin --oem 1 --tessdata-dir ../tessdata

# Vietnamese
tesseract test/testing/viet.tif - -l vie --oem 1 --tessdata-dir ../tessdata

# Hebrew (RTL script)
tesseract test/testing/hebrew.png - -l heb --oem 1 --tessdata-dir ../tessdata

# French (using best models)
tesseract test/testing/eurotext.tif - -l fra --oem 1 --tessdata-dir ../tessdata_best

# Arabic (RTL, PSM 6 = assume uniform text block)
tesseract test/testing/arabic.tif - -l ara --oem 1 --psm 6 --tessdata-dir ../tessdata
```

**API Test Compilation:**

Linux:
```bash
$CXX -o basicapitest testing/basicapitest.cpp \
  -I$GITHUB_WORKSPACE/build/inst/include \
  -L$GITHUB_WORKSPACE/build/inst/lib \
  $(pkg-config --cflags --libs tesseract lept libarchive libcurl) \
  -pthread -std=c++17
```

macOS:
```bash
$CXX -o basicapitest testing/basicapitest.cpp \
  -I$GITHUB_WORKSPACE/build/inst/include \
  -L$GITHUB_WORKSPACE/build/inst/lib \
  $(pkg-config --cflags --libs tesseract lept libcurl) \
  -pthread -std=c++17 -framework accelerate
```

Sources: [.github/workflows/cmake.yml:120-155](), [.github/workflows/autotools.yml:27-94](), [.github/workflows/unittest.yml:73-86]()

### Specialized Build Workflows

#### Alternative Build Systems and Package Managers

- **vcpkg.yml**: Windows package manager build using MSVC and vcpkg toolchain [.github/workflows/vcpkg.yml:1-101]().
- **msys2.yml**: Windows MinGW-w64 build via MSYS2 environment [.github/workflows/msys2.yml:1-75]().
- **autotools-openmp.yml**: Dedicated OpenMP performance benchmarking workflow [.github/workflows/autotools-openmp.yml:1-82]().
- **installer-for-windows.yml**: Cross-compilation workflow for creating NSIS Windows installers [.github/workflows/installer-for-windows.yml:1-28]().

Sources: [.github/workflows/vcpkg.yml:29-101](), [.github/workflows/msys2.yml:23-75](), [.github/workflows/autotools-openmp.yml:38-82](), [.github/workflows/installer-for-windows.yml:1-28]()

## AppVeyor Integration

AppVeyor provides Windows-specific CI/CD using the Software Network (SW) package manager, which is a C/C++ dependency manager and build system [appveyor.yml:1-48]().

### AppVeyor Configuration

**Build Environment:**
- `APPVEYOR_BUILD_WORKER_IMAGE: Visual Studio 2022` [appveyor.yml:3]()
- `platform: Win64` [appveyor.yml:4]()
- `configuration: Release` [appveyor.yml:6-7]()

**Caching Strategy:**
```yaml
cache:
  - c:/Users/appveyor/.sw -> appveyor.yml
```
Sources: [appveyor.yml:9-10]()

**Conditional Build Triggers:**
```yaml
only_commits:
  files:
    - appveyor.yml
    - '**.cpp'
    - '**.h'
    - 'unittest/**.c'
    - 'unittest/**.cc'
```
Sources: [appveyor.yml:12-18]()

**Key Commands:**
```yaml
# Build command
sw -platform %platform% -config r build -Dwith-tests=1

# Test command (skips lstm tests)
sw -platform %platform% -config r test -Dwith-tests=1 -Dskip-tests=lstm,lstm_recode

# JUnit results upload
$wc.UploadFile("https://ci.appveyor.com/api/testresults/junit/$($env:APPVEYOR_JOB_ID)", 
               (Resolve-Path .\.sw\test\results.xml))

# Artifact packaging
7z a tesseract.zip %APPVEYOR_BUILD_FOLDER%\.sw\out\**\*.exe 
                   %APPVEYOR_BUILD_FOLDER%\.sw\out\**\*.dll
```

Sources: [appveyor.yml:12-48]()

## Build System Integration

### Autotools Integration

The CI/CD pipelines integrate with GNU Autotools through the `autogen.sh` script, which orchestrates build system preparation.

**Source Files Processed:**
- `acinclude.m4` - Macro definitions included by aclocal
- `configure.ac` - Main autoconf configuration
- `Makefile.am`, `*/Makefile.am` - Automake configuration files
- `config/*.m4` - M4 macro files referenced in acinclude.m4

**Key Commands:**
- **libtoolize Detection**: `if command -v libtoolize >/dev/null 2>&1; then LIBTOOLIZE="$(command -v libtoolize)"; elif command -v glibtoolize >/dev/null 2>&1; then LIBTOOLIZE="$(command -v glibtoolize)"`
- **aclocal**: `aclocal -I config || bail_out`
- **autoconf**: `autoconf || bail_out`
- **pkg-config validation**: `if grep -q PKG_CHECK_MODULES configure; then rm configure; echo "Missing pkg-config..."; bail_out; fi`
- **automake**: `automake --add-missing --copy --warnings=all || bail_out`

Sources: [autogen.sh:40-126]()

### CMake Integration

CMake builds in CI/CD utilize the Ninja build system for improved build performance and cross-platform dependency management [.github/workflows/cmake.yml:83]().

**Configuration Flags (Windows CMake):**
- `-DENABLE_LTO=ON` - Link-time optimization for smaller binaries [.github/workflows/cmake-win64.yml:119]()
- `-DFAST_FLOAT=ON` - Enable fast floating-point operations [.github/workflows/cmake-win64.yml:119]()
- `-DGRAPHICS_DISABLED=ON` - Disable ScrollView graphics for smaller build [.github/workflows/cmake-win64.yml:119]()
- `-DBUILD_TRAINING_TOOLS=OFF` - Skip training tools to reduce build time [.github/workflows/cmake-win64.yml:119]()

Sources: [.github/workflows/cmake.yml:50-155](), [.github/workflows/cmake-win64.yml:27-123]()

## Package Building and Deployment

### Snap Package Integration

The Snap package provides a sandboxed, self-contained distribution of Tesseract for Linux systems via `snap/snapcraft.yaml` [snap/snapcraft.yaml:1-50]().

**Build Dependencies:**
- `pkg-config`, `libpng-dev`, `libjpeg-dev`, `libtiff-dev`, `zlib1g-dev`, `libicu-dev`, `libpango1.0-dev`, `libcairo2-dev` [snap/snapcraft.yaml:31-38]()

Sources: [snap/snapcraft.yaml:1-50]()

## Security and Quality Assurance

### CodeQL Security Analysis

GitHub's CodeQL performs automated security vulnerability scanning and code quality analysis on C++ source files [.github/workflows/codeql-analysis.yml:1-85]().

**Required Permissions:**
```yaml
permissions:
  actions: read          # Read workflow artifacts
  contents: read         # Read repository contents
  security-events: write # Write security analysis results
```
Sources: [.github/workflows/codeql-analysis.yml:43-46]()

### Continuous Fuzzing

OSS-Fuzz integration provides ongoing security testing through CIFuzz, executing fuzzers during pull request validation for 600 seconds per run [.github/workflows/cifuzz.yml:1-33]().

Sources: [.github/workflows/cifuzz.yml:1-33]()

### Sanitizer Testing

Multiple sanitizer configurations ensure memory safety and detect undefined behavior using `-fsanitize=address,undefined` [.github/workflows/unittest.yml:26](), [.github/workflows/unittest-macos.yml:44]().

**Disk Space Management:**
Ubuntu runners perform cleanup before sanitizer builds to avoid disk space issues:
```bash
sudo rm -rf /home/linuxbrew       # Release Homebrew
sudo rm -rf /usr/local/lib/android # Release ~10 GB
sudo rm -rf /usr/share/dotnet      # Release ~20 GB
```
Sources: [.github/workflows/unittest.yml:33-38](), [.github/workflows/unittest.yml:25-93](), [.github/workflows/unittest-macos.yml:14-83]()

## Workflow Orchestration

The CI/CD infrastructure ensures comprehensive testing coverage while optimizing resource usage through intelligent triggering (push, pull request, schedule, and `workflow_dispatch`) and caching strategies across all supported operating systems [.github/workflows/cmake.yml:5-16](), [.github/workflows/unittest.yml:5-16](), [.github/workflows/sw.yml:4-6]().

Sources: [.github/workflows/cmake.yml:5-16](), [.github/workflows/unittest.yml:5-16](), [.github/workflows/sw.yml:4-6]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autogen.sh](autogen.sh)
- [doc/combine_tessdata.1.asc](doc/combine_tessdata.1.asc)
- [doc/generate_manpages.sh](doc/generate_manpages.sh)
- [doc/tesseract.1.asc](doc/tesseract.1.asc)
- [m4/ax_check_compile_flag.m4](m4/ax_check_compile_flag.m4)
- [m4/ax_split_version.m4](m4/ax_split_version.m4)
- [nsis/Makefile.am](nsis/Makefile.am)
- [nsis/build.sh](nsis/build.sh)
- [nsis/find_deps.py](nsis/find_deps.py)
- [nsis/include/EnvVarUpdate.nsh](nsis/include/EnvVarUpdate.nsh)
- [nsis/tesseract.nsi](nsis/tesseract.nsi)
- [nsis/winpath.cpp](nsis/winpath.cpp)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [src/training/combine_tessdata.cpp](src/training/combine_tessdata.cpp)
- [tesseract.pc.cmake](tesseract.pc.cmake)
- [tesseract.pc.in](tesseract.pc.in)
- [unittest/fuzzers/oss-fuzz-build.sh](unittest/fuzzers/oss-fuzz-build.sh)

</details>



This page documents package creation, distribution formats, and installation tooling for Tesseract OCR, including pkg-config generation (`tesseract.pc.in`), Linux Snap packages (`snap/snapcraft.yaml`), and NSIS-based Windows installers (`nsis/tesseract.nsi`, `nsis/build.sh`).

---

## 1. Overview of Distribution Mechanisms

Tesseract supports multiple packaging formats and build configurations to facilitate cross-platform deployment. Downstream consumers can integrate `libtesseract` and the `tesseract` CLI via Unix pkg-config files, containerized/sandboxed Snap packages, or standalone Windows setup executables.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PC["tesseract.pc.in<br/>tesseract.pc.cmake"]
        SNAP["snap/snapcraft.yaml"]
        NSIS["nsis/tesseract.nsi<br/>nsis/build.sh"]
        COMBINE["src/training/combine_tessdata.cpp"]
    end

    subgraph "Natural Language Space"
        PKG["Unix pkg-config Discovery"]
        CONTAINER["Linux Snap Package"]
        WININSTALL["Windows NSIS Installer"]
        DATA["Traineddata Management"]
    end

    PC --> PKG
    SNAP --> CONTAINER
    NSIS --> WININSTALL
    COMBINE --> DATA
```

**Packaging Subsystems and Code Artifacts**

Sources: `tesseract.pc.in:1-17` [tesseract.pc.in:1-16](), `snap/snapcraft.yaml:1-51` [snap/snapcraft.yaml:1-50](), `nsis/tesseract.nsi:1-209` [nsis/tesseract.nsi:1-209](), `src/training/combine_tessdata.cpp:1-170` [src/training/combine_tessdata.cpp:1-170]()

---

## 2. pkg-config Integration

For Unix-like systems, Tesseract generates pkg-config metadata files (`tesseract.pc`) to allow build systems to discover compiler flags and library dependencies.

### Template Configuration
The pkg-config template `tesseract.pc.in` defines installation directories, library names, private dependencies (`Requires.private: lept`), and linking flags (`Libs`, `Cflags`) [tesseract.pc.in:1-16]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        PCIN["tesseract.pc.in"]
        PCCMAKE["tesseract.pc.cmake"]
    end

    subgraph "Build Variables"
        PREFIX["prefix=@prefix@"]
        LIBDIR["libdir=@libdir@"]
        LIBS["Libs: -L${libdir} -ltesseract"]
        REQ["Requires.private: lept"]
    end

    PCIN --> PREFIX
    PCIN --> LIBDIR
    PCIN --> LIBS
    PCIN --> REQ
    PCCMAKE --> PREFIX
```

**pkg-config Variable Substitution Flow**

Sources: `tesseract.pc.in:1-17` [tesseract.pc.in:1-16](), `tesseract.pc.cmake:1-14` [tesseract.pc.cmake:1-13]()

---

## 3. Snap Package Distribution

Tesseract provides an official Snap package for Linux environments configured through `snap/snapcraft.yaml` [snap/snapcraft.yaml:1-50]().

### Snapcraft Architecture
The Snap runs under `strict` confinement using the `core22` base [snap/snapcraft.yaml:14-16](). It packages Leptonica (version 1.83.1) and Tesseract as multi-part autotools builds [snap/snapcraft.yaml:27-50]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        YAML["snap/snapcraft.yaml"]
        APP["tesseract (app definition)"]
        LEPTONICA["leptonica (autotools part)"]
        TESS["tesseract (autotools part)"]
    end

    subgraph "Runtime Environment"
        PREFIX["TESSDATA_PREFIX=$SNAP_USER_COMMON"]
        PLUGS["Plugs: home, removable-media"]
    end

    YAML --> APP
    APP --> PREFIX
    APP --> PLUGS
    YAML --> LEPTONICA
    YAML --> TESS
    LEPTONICA --> TESS
```

**Snap Package Build and Runtime Layout**

Sources: `snap/snapcraft.yaml:1-51` [snap/snapcraft.yaml:1-50]()

---

## 4. NSIS Windows Installers

Windows binary packages are assembled using Nullsoft Scriptable Install System (NSIS) scripts located in the `nsis/` directory.

### Build Scripts and Manifests
- `nsis/build.sh`: Automated build script that installs cross-compilers (`mingw-w64`), configures MSYS2 dependencies, builds Tesseract using Autotools under MinGW-w64, and invokes `makensis` [nsis/build.sh:1-109]().
- `nsis/tesseract.nsi`: NSIS installer script defining multi-user installation settings, file copying rules for `tesseract.exe`, DLL dependencies, and automated download macros for language traineddata files (`Download_Lang_Data`) [nsis/tesseract.nsi:1-209]().
- `nsis/Makefile.am`: Automake integration rules for generating Windows setup executables via `make winsetup` [nsis/Makefile.am:1-22]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        BUILDSH["nsis/build.sh"]
        NSI["nsis/tesseract.nsi"]
        MAKEAM["nsis/Makefile.am"]
    end

    subgraph "NSIS Workflow"
        MINGW["MinGW-w64 Cross-Compile"]
        INCLUDES["MultiUser.nsh / MUI2.nsh"]
        MAKENSIS["makensis winsetup"]
        SETUPEXE["tesseract-ocr-w64-setup.exe"]
    end

    BUILDSH --> MINGW
    MINGW --> MAKEAM
    MAKEAM --> MAKENSIS
    NSI --> INCLUDES
    INCLUDES --> MAKENSIS
    MAKENSIS --> SETUPEXE
```

**NSIS Windows Installer Pipeline**

Sources: `nsis/build.sh:1-110` [nsis/build.sh:1-109](), `nsis/tesseract.nsi:1-209` [nsis/tesseract.nsi:1-209](), `nsis/Makefile.am:1-23` [nsis/Makefile.am:1-22]()

---

## 5. Traineddata and Component Packaging

The `combine_tessdata` utility (`src/training/combine_tessdata.cpp`) manages the combination, extraction, listing, and repacking of individual components within `.traineddata` files [src/training/combine_tessdata.cpp:1-170]().

### Component Management Workflow
`TessdataManager` handles individual component files such as `.unicharset`, `.lstm`, DAWGs, and `.traineddata` packages [src/training/combine_tessdata.cpp:20-72]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        CPP["src/training/combine_tessdata.cpp"]
        MANAGER["tesseract::TessdataManager"]
        RECOGNIZER["tesseract::LSTMRecognizer"]
    end

    subgraph "Operations"
        COMBINE["Combine Data Files"]
        EXTRACT["Extract Component (-e)"]
        UNPACK["Unpack All (-u)"]
        LIST["List Network (-l)"]
    end

    CPP --> MANAGER
    MANAGER --> RECOGNIZER
    MANAGER --> COMBINE
    MANAGER --> EXTRACT
    MANAGER --> UNPACK
    MANAGER --> LIST
```

**combine_tessdata Architecture**

Sources: `src/training/combine_tessdata.cpp:1-170` [src/training/combine_tessdata.cpp:1-170](), `doc/combine_tessdata.1.asc:1-185` [doc/combine_tessdata.1.asc:1-185]()

---

# Page: Core API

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

# Page: TessBaseAPI

# TessBaseAPI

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
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)

</details>



## Purpose and Scope

`TessBaseAPI` is the primary C++ interface for integrating Tesseract OCR into applications. It provides a high-level facade over Tesseract's internal engine (`Tesseract`), managing the complete OCR workflow from image input through preprocessing, page layout analysis, text recognition, and result retrieval. This class handles initialization with language data, variable configuration, region restriction, and multiple output formats.

For information about the internal recognition engine, see [OCR Pipeline](#4). For details on iterating through recognition results, see [Result Iterators](#3.3). For output generation, see [Output Renderers](#3.4). For the C language wrapper, see [C API Wrapper](#3.2).

**Sources:** [include/tesseract/baseapi.h:69-76](), [src/api/baseapi.cpp:1-90]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Public API Layer"
        API["TessBaseAPI<br/>Class: include/tesseract/baseapi.h"]
    end
    
    subgraph "Internal Components Owned"
        TESS["tesseract_<br/>Class: Tesseract<br/>File: src/ccmain/tesseractclass.h"]
        THRESH["thresholder_<br/>Class: ImageThresholder<br/>File: src/ccstruct/thresholder.h"]
        PAGERES["page_res_<br/>Class: PAGE_RES<br/>File: src/ccstruct/pageres.h"]
        BLOCKLIST["block_list_<br/>Class: BLOCK_LIST<br/>File: src/ccstruct/pdblock.h"]
    end
    
    subgraph "State & Configuration"
        STATE["rect_left_, rect_top_<br/>rect_width_, rect_height_<br/>File: src/api/baseapi.cpp"]
        PATHS["language_, datapath_<br/>File: src/api/baseapi.cpp"]
    end
    
    API --> TESS
    API --> THRESH
    API --> PAGERES
    API --> BLOCKLIST
    API --> STATE
    API --> PATHS
    
    TESS -.run via.-> ENGINE["LSTMRecognizer / AdaptiveClassifier"]
    THRESH -.binarizes via.-> BINARY["ImageThresholder::Threshold"]
```

**Diagram: TessBaseAPI Component Ownership (Code Entity Space)**

The `TessBaseAPI` class (`[include/tesseract/baseapi.h:76]()`) acts as a facade, owning the core `Tesseract` instance (`[src/ccmain/tesseractclass.h:76]()`), the `ImageThresholder` for image processing, and structured page results (`PAGE_RES`).

**Sources:** [include/tesseract/baseapi.h:76-709](), [src/ccmain/tesseractclass.h:76-107]()

## Class Member Variables

| Category | Members | Purpose & Code Reference |
|----------|---------|--------------------------|
| **Engine Components** | `tesseract_`, `osd_tesseract_`, `equ_detect_` | Core OCR, orientation/script detection, and equation detection instances [include/tesseract/baseapi.h:661-675]() |
| **Image Processing** | `thresholder_` | Manages image input, scaling, and binarization [include/tesseract/baseapi.h:678]() |
| **Results & Layout** | `page_res_`, `block_list_`, `paragraph_models_` | Stores recognition results, page layout blocks, and paragraph models [include/tesseract/baseapi.h:680-685]() |
| **Processing Region** | `rect_left_`, `rect_top_`, `rect_width_`, `rect_height_` | Defines the active rectangular sub-region for recognition [include/tesseract/baseapi.h:690-695]() |
| **Configuration** | `language_`, `datapath_`, `input_file_`, `output_file_` | Initialization paths and metadata strings [include/tesseract/baseapi.h:698-705]() |

**Sources:** [include/tesseract/baseapi.h:661-709](), [src/api/baseapi.cpp:160-185]()

## Initialization and Lifecycle

```mermaid
graph TD
    API_CTOR["TessBaseAPI::TessBaseAPI()<br/>src/api/baseapi.cpp"] --> INIT_CALL["TessBaseAPI::Init()<br/>include/tesseract/baseapi.h"]
    INIT_CALL --> TESS_INIT["Tesseract::init_tesseract_lang_data()<br/>src/ccmain/tessedit.cpp"]
    TESS_INIT --> MGR_INIT["TessdataManager::Init()<br/>src/ccutil/tessdatamanager.h"]
    MGR_INIT --> LOAD_CONFIG["Tesseract::read_config_file()<br/>src/ccmain/tessedit.cpp"]
    
    LOAD_CONFIG --> RUN_OCR["TessBaseAPI::Recognize()<br/>src/api/baseapi.cpp"]
    RUN_OCR --> END_CALL["TessBaseAPI::End()<br/>src/api/baseapi.cpp"]
    END_CALL --> DTOR["TessBaseAPI::~TessBaseAPI()<br/>src/api/baseapi.cpp"]
```

**Diagram: Initialization and Lifecycle Execution Flow (Code Entity Space)**

### Initialization Methods

The `Init()` method family sets up the engine data path, language selection, and OCR engine mode (`OcrEngineMode`):
- `Init(const char *datapath, const char *language, OcrEngineMode oem, char **configs, int configs_size, const std::vector<std::string> *vars_vec, const std::vector<std::string> *vars_values, bool set_only_non_debug_params)` [include/tesseract/baseapi.h:196-215]()
- Internally invokes `Tesseract::init_tesseract_lang_data()` to parse language combinations (e.g., `eng+hin`), load `traineddata` components via `TessdataManager`, and apply configuration files (`[src/ccmain/tessedit.cpp:76-125]()`).

### Lifecycle Management

- **Constructor**: `TessBaseAPI()` initializes pointers to `nullptr` and sets default flags (`[src/api/baseapi.cpp:164-185]()`).
- **Destructor**: `~TessBaseAPI()` automatically invokes `End()` to release allocated memory and engine structures (`[src/api/baseapi.cpp:385-394]()`).
- **End**: `End()` clears all internal structures, deleting `tesseract_`, `page_res_`, and `block_list_` (`[src/api/baseapi.cpp:396-419]()`).

**Sources:** [include/tesseract/baseapi.h:78-235](), [src/api/baseapi.cpp:160-419](), [src/ccmain/tessedit.cpp:76-125]()

## Image Input Pipeline

Images are injected into `TessBaseAPI` either via raw buffer inputs or Leptonica `Pix` structures:

- `SetImage(const unsigned char *imagedata, int width, int height, int bytes_per_pixel, int bytes_per_line)`: Converts raw buffers into a Leptonica `Pix` object [include/tesseract/baseapi.h:300-315]().
- `SetImage(Pix *pix)`: Takes direct ownership of the provided `Pix` pointer, cleans up alpha channels, and stores the original image in `tesseract_->pix_original_` [include/tesseract/baseapi.h:317-324](), [src/api/baseapi.cpp:500-549]().
- `SetRectangle(int left, int top, int width, int height)`: Restricts subsequent recognition operations to a sub-box within the current image [include/tesseract/baseapi.h:326-332](), [src/api/baseapi.cpp:543-549]().

**Sources:** [include/tesseract/baseapi.h:300-332](), [src/api/baseapi.cpp:500-549]()

## Recognition Process

```mermaid
graph TD
    RECOGNIZE["TessBaseAPI::Recognize()<br/>src/api/baseapi.cpp"] --> FINDLINES["TessBaseAPI::FindLines()<br/>src/api/baseapi.cpp"]
    FINDLINES --> THRESH["ImageThresholder::Threshold()<br/>src/ccstruct/thresholder.h"]
    THRESH --> SEGMENT["Tesseract::SegmentPage()<br/>src/ccmain/tesseractclass.h"]
    SEGMENT --> ENGINE_DISPATCH{"OcrEngineMode"}
    
    ENGINE_DISPATCH -->|OEM_LSTM_ONLY| LSTM["LSTMRecognizer::RecognizeLine()<br/>src/lstm/lstmrecognizer.cpp"]
    ENGINE_DISPATCH -->|OEM_TESSERACT_ONLY| LEGACY["AdaptiveClassifier / Wordrec<br/>src/wordrec/wordrec.h"]
    
    LSTM --> BUILD_RES["Create PAGE_RES & WERD_RES<br/>src/ccstruct/pageres.h"]
    LEGACY --> BUILD_RES
    BUILD_RES --> PARA["DetectParagraphs()<br/>src/textord/paragraphs.cpp"]
```

**Diagram: Recognition Execution Flow (Code Entity Space)**

The recognition entry point `Recognize(ETEXT_DESC *monitor)` (`[src/api/baseapi.cpp:758-841]`) performs binarization via `ImageThresholder`, segmenting layout blocks through `Tesseract::SegmentPage()`, and dispatching text lines to either the LSTM recognizer (`LSTMRecognizer`) or legacy word recognizer (`Wordrec`) depending on `tessedit_ocr_engine_mode`.

**Sources:** [include/tesseract/baseapi.h:447-453](), [src/api/baseapi.cpp:758-841](), [src/ccmain/tesseractclass.h:76-107]()

## Result Access Methods

Once `Recognize()` completes, results can be retrieved in multiple formats:

- **Text Output**: `GetUTF8Text()`, `GetHOCRText(int page)`, `GetAltoText(int page)`, `GetPAGEText(int page)`, and `GetTSVText(int page)` return formatted string outputs (`[include/tesseract/baseapi.h:521-600]`, `[src/api/baseapi.cpp:1543-1728]()`).
- **Result Iterators**: `GetIterator()` and `GetResultIterator()` return `ResultIterator*` or `PageIterator*` instances for navigating hierarchical recognition structures (blocks, paragraphs, lines, words, symbols) (`[include/tesseract/baseapi.h:502-519]`, `[src/api/baseapi.cpp:1511-1541]()`).
- **Component Extractions**: `GetComponentImages(PageIteratorLevel level, bool text_only, ...)` extracts `Boxa` bounding boxes and `Pixa` sub-images for specific page layout elements (`[include/tesseract/baseapi.h:399-419]`, `[src/api/baseapi.cpp:626-712]()`).

**Sources:** [include/tesseract/baseapi.h:399-600](), [src/api/baseapi.cpp:626-712](), [src/api/baseapi.cpp:1511-1728]()

## Configuration and Parameters

Internal parameters are managed via variable setters and getters:
- `SetVariable(const char *name, const char *value)`: Modifies non-init configuration parameters at runtime [include/tesseract/baseapi.h:124-125](), [src/api/baseapi.cpp:207-213]().
- `GetBoolVariable()`, `GetIntVariable()`, `GetDoubleVariable()`, `GetStringVariable()`: Retrieve parameter values [include/tesseract/baseapi.h:131-139](), [src/api/baseapi.cpp:222-261]().
- `SetPageSegMode(PageSegMode mode)`: Controls page segmentation behavior using enumeration values from `PageSegMode` (`[include/tesseract/publictypes.h:157-167]()`, `[src/api/baseapi.cpp:435-448]()`).
- `ReadConfigFile(const char *filename)`: Loads config parameter sets from `tessdata/configs/` or `tessdata/tessconfigs/` (`[src/ccmain/tessedit.cpp:46-64]()`).

**Sources:** [include/tesseract/baseapi.h:124-263](), [src/api/baseapi.cpp:207-261](), [src/ccmain/tessedit.cpp:46-64]()

## Batch Processing Methods

For processing multi-page documents or batch file streams:
- `ProcessPages(const char *filename, const char *retry_config, int timeout_millisec, TessResultRenderer *renderer)`: Automatically handles multi-page TIFF files, file lists, or standard input streams, passing recognized results page-by-page to injected `TessResultRenderer` instances [include/tesseract/baseapi.h:461-488](), [src/api/baseapi.cpp:876-1007]().
- `ProcessPage(Pix *pix, int page_index, const char *filename, const char *retry_config, int timeout_millisec, TessResultRenderer *renderer)`: Processes a single image frame with timeout and retry support [include/tesseract/baseapi.h:490-499](), [src/api/baseapi.cpp:1062-1194]().

**Sources:** [include/tesseract/baseapi.h:461-499](), [src/api/baseapi.cpp:876-1194]()

## Thread Safety Considerations

While individual `TessBaseAPI` instances operate independently and are mostly thread-safe when run in parallel threads, modifying global parameters via `SetVariable()` alters settings across all active instances (`[include/tesseract/baseapi.h:161-165]()`). Developers should instantiate a separate `TessBaseAPI` object per worker thread.

**Sources:** [include/tesseract/baseapi.h:161-195]()

---

# Page: C API Wrapper

# C API Wrapper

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



## Purpose and Scope

The C API Wrapper provides a pure C-language interface to Tesseract's core C++ functionality via `include/tesseract/capi.h` [include/tesseract/capi.h:1-34]() and `src/api/capi.cpp` [src/api/capi.cpp:1-22](). This wrapper enables programs written in C or other languages with C FFI capabilities (Python, Go, Rust, etc.) to use Tesseract without requiring C++ linkage or knowledge of C++ semantics. The wrapper handles all C++/C boundary crossing, type conversion, and memory management.

For information about the underlying C++ API, see [TessBaseAPI](#3.1). For details on output rendering, see [Output Renderers](#3.4). For result access patterns, see [Result Iterators](#3.3).

Sources: [include/tesseract/capi.h:1-17](), [src/api/capi.cpp:1-16]()

## Architecture Overview

```mermaid
graph TB
    subgraph ClientSpace["Client Code Space"]
        C_CLIENT["CFIFRClient"]
    end
    
    subgraph CAPILayer["C API Layer include/tesseract/capi.h src/api/capi.cpp"]
        C_API["TessBaseAPICreate<br/>TessBaseAPIInit3<br/>TessBaseAPIGetUTF8Text"]
        TYPE_CONV["MakeText<br/>MakeTextArray<br/>BOOL_to_bool"]
        MEM_MGR["TessDeleteText<br/>TessDeleteTextArray<br/>TessDeleteIntArray"]
    end
    
    subgraph CPPLayer["C++ Implementation Space"]
        BASEAPI["tesseract::TessBaseAPI"]
        RENDERER["tesseract::TessResultRenderer"]
        ITERATOR["tesseract::PageIterator"]
    end
    
    C_CLIENT --> C_API
    C_API --> TYPE_CONV
    TYPE_CONV --> BASEAPI
    TYPE_CONV --> RENDERER
    TYPE_CONV --> ITERATOR
    MEM_MGR -.->|"frees memory allocated by"| TYPE_CONV
```

**Diagram: C API Wrapper Architecture**

The wrapper acts as a bridge layer that:
- Exposes C++ classes as opaque pointer types
- Converts C++ method calls to C function calls
- Handles string and array memory allocation/deallocation
- Converts between C++ `bool` and C `BOOL` (int)
- Manages the lifetime of C++-allocated objects

Sources: [include/tesseract/capi.h:18-145](), [src/api/capi.cpp:20-142]()

## Type System and Opaque Handles

The C API uses opaque pointer types to represent C++ objects. When compiled with C++, these are direct typedefs to the C++ classes. When compiled with C, they are forward-declared opaque structs.

```mermaid
graph LR
    subgraph CPPTypes["C++ Classes include/tesseract/baseapi.h"]
        CPP_BASEAPI["tesseract::TessBaseAPI"]
        CPP_RENDERER["tesseract::TessResultRenderer"]
        CPP_PAGE_ITER["tesseract::PageIterator"]
        CPP_RESULT_ITER["tesseract::ResultIterator"]
        CPP_CHOICE_ITER["tesseract::ChoiceIterator"]
    end
    
    subgraph COpaqueTypes["C Opaque Types include/tesseract/capi.h"]
        C_BASEAPI["TessBaseAPI*"]
        C_RENDERER["TessResultRenderer*"]
        C_PAGE_ITER["TessPageIterator*"]
        C_RESULT_ITER["TessResultIterator*"]
        C_CHOICE_ITER["TessChoiceIterator*"]
    end
    
    CPP_BASEAPI -.->|"typedef when __cplusplus"| C_BASEAPI
    CPP_RENDERER -.->|"typedef when __cplusplus"| C_RENDERER
    CPP_PAGE_ITER -.->|"typedef when __cplusplus"| C_PAGE_ITER
    CPP_RESULT_ITER -.->|"typedef when __cplusplus"| C_RESULT_ITER
    CPP_CHOICE_ITER -.->|"typedef when __cplusplus"| C_CHOICE_ITER
```

**Diagram: Type Mapping Between C++ and C**

| C++ Type | C Opaque Type | Purpose |
|----------|---------------|---------|
| `tesseract::TessBaseAPI` | `TessBaseAPI*` | Main OCR engine handle |
| `tesseract::TessResultRenderer` | `TessResultRenderer*` | Output format renderer |
| `tesseract::PageIterator` | `TessPageIterator*` | Page structure iterator |
| `tesseract::ResultIterator` | `TessResultIterator*` | Recognition results iterator |
| `tesseract::MutableIterator` | `TessMutableIterator*` | Mutable iterator for modifications |
| `tesseract::ChoiceIterator` | `TessChoiceIterator*` | Alternative recognition choices |
| `tesseract::OcrEngineMode` | `TessOcrEngineMode` | Engine mode enum |
| `tesseract::PageSegMode` | `TessPageSegMode` | Page segmentation mode enum |

Sources: [include/tesseract/capi.h:42-136](), [src/api/capi.cpp:136-142]()

## API Function Categories

### General Functions

Version information and memory management functions for allocated data defined in `src/api/capi.cpp` [src/api/capi.cpp:20-53]().

| Function | Purpose |
|----------|---------|
| `TessVersion()` | Returns Tesseract version string |
| `TessDeleteText()` | Frees text string returned by API |
| `TessDeleteTextArray()` | Frees string array returned by API |
| `TessDeleteIntArray()` | Frees integer array returned by API |

Sources: [include/tesseract/capi.h:148-151](), [src/api/capi.cpp:20-53]()

### Renderer Creation Functions

Factory functions for creating different output format renderers in `src/api/capi.cpp` [src/api/capi.cpp:55-98]().

| Function | Return Type | Output Format |
|----------|-------------|---------------|
| `TessTextRendererCreate()` | `TessResultRenderer*` | Plain text |
| `TessHOcrRendererCreate()` | `TessResultRenderer*` | hOCR HTML |
| `TessAltoRendererCreate()` | `TessResultRenderer*` | ALTO XML |
| `TessPAGERendererCreate()` | `TessResultRenderer*` | PAGE XML |
| `TessTsvRendererCreate()` | `TessResultRenderer*` | TSV (tab-separated) |
| `TessPDFRendererCreate()` | `TessResultRenderer*` | Searchable PDF |
| `TessUnlvRendererCreate()` | `TessResultRenderer*` | UNLV format |
| `TessBoxTextRendererCreate()` | `TessResultRenderer*` | Box file format |
| `TessLSTMBoxRendererCreate()` | `TessResultRenderer*` | LSTM training boxes |
| `TessWordStrBoxRendererCreate()` | `TessResultRenderer*` | Word string boxes |

Sources: [include/tesseract/capi.h:154-168](), [src/api/capi.cpp:55-98]()

### Base API Functions

Core functionality wrapping `TessBaseAPI` methods implemented in `src/api/capi.cpp` [src/api/capi.cpp:136-685]().

#### Lifecycle Management

| Function | Purpose |
|----------|---------|
| `TessBaseAPICreate()` | Creates new API instance |
| `TessBaseAPIDelete()` | Destroys API instance |
| `TessBaseAPIInit1/2/3/4/5()` | Initialize with various parameters |
| `TessBaseAPIEnd()` | Cleanup and free recognition results |

#### Configuration

| Function | Purpose |
|----------|---------|
| `TessBaseAPISetVariable()` | Set engine parameter |
| `TessBaseAPISetDebugVariable()` | Set debug parameter |
| `TessBaseAPIGetIntVariable()` | Get integer parameter |
| `TessBaseAPIGetBoolVariable()` | Get boolean parameter |
| `TessBaseAPIGetDoubleVariable()` | Get double parameter |
| `TessBaseAPIGetStringVariable()` | Get string parameter |
| `TessBaseAPISetPageSegMode()` | Set page segmentation mode |
| `TessBaseAPIGetPageSegMode()` | Get current page seg mode |

#### Image Input

| Function | Purpose |
|----------|---------|
| `TessBaseAPISetImage()` | Set image from raw buffer |
| `TessBaseAPISetImage2()` | Set image from Pix* |
| `TessBaseAPISetSourceResolution()` | Set image DPI |
| `TessBaseAPISetRectangle()` | Set recognition rectangle |
| `TessBaseAPISetInputImage()` | Set input image for PDF output |

#### Recognition

| Function | Purpose |
|----------|---------|
| `TessBaseAPIRecognize()` | Perform OCR recognition |
| `TessBaseAPIRect()` | Recognize specific rectangle |
| `TessBaseAPIProcessPages()` | Process multiple pages |
| `TessBaseAPIGetIterator()` | Get result iterator |

#### Text Output

| Function | Purpose |
|----------|---------|
| `TessBaseAPIGetUTF8Text()` | Get recognized text as UTF-8 |
| `TessBaseAPIGetHOCRText()` | Get hOCR HTML output |
| `TessBaseAPIGetAltoText()` | Get ALTO XML output |
| `TessBaseAPIGetTsvText()` | Get TSV output |
| `TessBaseAPIGetBoxText()` | Get box file output |
| `TessBaseAPIGetLSTMBoxText()` | Get LSTM training boxes |
| `TessBaseAPIGetWordStrBoxText()` | Get word string boxes |
| `TessBaseAPIGetUNLVText()` | Get UNLV format output |

Sources: [include/tesseract/capi.h:187-445](), [src/api/capi.cpp:136-685]()

### Iterator Functions

Functions for navigating and extracting data from recognition results defined in `src/api/capi.cpp` [src/api/capi.cpp:687-711]().

| Function | Purpose |
|----------|---------|
| `TessPageIteratorDelete()` | Free page iterator |
| `TessPageIteratorCopy()` | Copy page iterator |
| `TessPageIteratorBegin()` | Reset to start |
| `TessPageIteratorNext()` | Move to next element |
| `TessPageIteratorIsAtBeginningOf()` | Check position |
| `TessPageIteratorIsAtFinalElement()` | Check if final |
| `TessPageIteratorBoundingBox()` | Get bounding box |
| `TessPageIteratorBlockType()` | Get block type |
| `TessPageIteratorBaseline()` | Get baseline coordinates |
| `TessPageIteratorOrientation()` | Get text orientation |
| `TessResultIteratorGetUTF8Text()` | Get text at level |
| `TessResultIteratorConfidence()` | Get confidence score |
| `TessResultIteratorWordRecognitionLanguage()` | Get language used |
| `TessResultIteratorWordFontAttributes()` | Get font info |
| `TessResultIteratorWordIsFromDictionary()` | Check dictionary match |

Sources: [include/tesseract/capi.h:447-606](), [src/api/capi.cpp:687-711]()

## Memory Management Pattern

The C API follows a strict memory management contract where the caller is responsible for freeing allocated memory.

```mermaid
graph TB
    subgraph ClientSpace["Client Code Space"]
        CALL["CallCAPI"]
        USE["UseData"]
        FREE["CallDeleteFunc"]
    end
    
    subgraph CAPILayer["capi.cpp Implementation"]
        ALLOC["AllocateMemory<br/>new/new[]"]
        CONVERT["ConvertCppToC<br/>MakeText()<br/>MakeTextArray()"]
        DEALLOC["DeallocateMemory<br/>delete[]/delete"]
    end
    
    CALL --> ALLOC
    ALLOC --> CONVERT
    CONVERT --> USE
    USE --> FREE
    FREE --> DEALLOC
```

**Diagram: Memory Management Flow**

### Allocation Pattern

When C++ returns data to C, memory is allocated in `src/api/capi.cpp` [src/api/capi.cpp:24-42]() and ownership transfers to the caller:

**String Allocation:**
```cpp
// In src/api/capi.cpp
static char *MakeText(const std::string& srcText) {
  auto *text = new char[srcText.size() + 1];
  srcText.copy(text, srcText.size());
  text[srcText.size()] = 0;
  return text;
}
```

**String Array Allocation:**
```cpp
// In src/api/capi.cpp
static char **MakeTextArray(const std::vector<std::string>& srcArr) {
  auto **arr = new char *[srcArr.size() + 1];
  for (size_t i = 0; i < srcArr.size(); ++i) {
    arr[i] = MakeText(srcArr[i]);
  }
  arr[srcArr.size()] = nullptr;
  return arr;
}
```

### Deallocation Functions

| Function | Use Case | Example Return Types |
|----------|----------|----------------------|
| `TessDeleteText()` | Single strings | `GetUTF8Text()`, `GetHOCRText()` |
| `TessDeleteTextArray()` | String arrays | `GetLoadedLanguagesAsVector()` |
| `TessDeleteIntArray()` | Integer arrays | `GetComponentImages()` blockids |
| Object-specific delete | Opaque handles | `TessBaseAPIDelete()`, `TessPageIteratorDelete()` |

Sources: [src/api/capi.cpp:24-53](), [include/tesseract/capi.h:148-151]()

## Initialization and Configuration Flow

```mermaid
sequenceDiagram
    participant Client as CClientCode
    participant CAPI as CAPIImplementation<br/>src/api/capi.cpp
    participant BaseAPI as TessBaseAPI<br/>include/tesseract/baseapi.h
    
    Client->>CAPI: TessBaseAPICreate()
    CAPI->>BaseAPI: new TessBaseAPI()
    BaseAPI-->>CAPI: api*
    CAPI-->>Client: TessBaseAPI* handle
    
    Client->>CAPI: TessBaseAPISetVariable(handle, name, value)
    CAPI->>BaseAPI: api->SetVariable(name, value)
    BaseAPI-->>CAPI: bool success
    CAPI-->>Client: BOOL (int)
    
    Client->>CAPI: TessBaseAPIInit3(handle, datapath, lang)
    CAPI->>BaseAPI: api->Init(datapath, lang)
    BaseAPI-->>CAPI: int result
    CAPI-->>Client: int result
    
    Client->>CAPI: TessBaseAPISetImage2(handle, pix)
    CAPI->>BaseAPI: api->SetImage(pix)
    
    Client->>CAPI: TessBaseAPIRecognize(handle, monitor)
    CAPI->>BaseAPI: api->Recognize(monitor)
    BaseAPI-->>CAPI: int result
    CAPI-->>Client: int result
    
    Client->>CAPI: TessBaseAPIGetUTF8Text(handle)
    CAPI->>BaseAPI: api->GetUTF8Text()
    BaseAPI-->>CAPI: std::string text
    CAPI->>CAPI: MakeText(text)
    CAPI-->>Client: char* text
    
    Client->>CAPI: TessDeleteText(text)
    CAPI->>CAPI: delete[] text
    
    Client->>CAPI: TessBaseAPIEnd(handle)
    CAPI->>BaseAPI: api->End()
    
    Client->>CAPI: TessBaseAPIDelete(handle)
    CAPI->>BaseAPI: delete api
```

**Diagram: Typical API Usage Sequence**

Sources: [src/api/capi.cpp:136-259](), [src/api/capi.cpp:309-320](), [src/api/capi.cpp:376-391](), [src/api/capi.cpp:466-480]()

## Initialization Function Variants

The C API provides initialization functions in `src/api/capi.cpp` [src/api/capi.cpp:215-259]() with varying levels of parameter control:

| Function | Parameters | Use Case |
|----------|------------|----------|
| `TessBaseAPIInit3()` | datapath, language | Simplest initialization |
| `TessBaseAPIInit2()` | +oem | Add engine mode selection |
| `TessBaseAPIInit1()` | +configs, configs_size | Add config files |
| `TessBaseAPIInit4()` | +vars_vec, vars_values, set_only_non_debug | Full control with variable arrays |
| `TessBaseAPIInit5()` | data, data_size instead of datapath | In-memory traineddata |

**TessBaseAPIInit4 Parameter Conversion:**

The function converts C arrays to C++ vectors before calling the underlying C++ API:

```cpp
int TessBaseAPIInit4(TessBaseAPI *handle, const char *datapath, 
                     const char *language, TessOcrEngineMode mode, 
                     char **configs, int configs_size, 
                     char **vars_vec, char **vars_values, 
                     size_t vars_vec_size, 
                     BOOL set_only_non_debug_params) {
  std::vector<std::string> varNames;
  std::vector<std::string> varValues;
  if (vars_vec != nullptr && vars_values != nullptr) {
    for (size_t i = 0; i < vars_vec_size; i++) {
      varNames.emplace_back(vars_vec[i]);
      varValues.emplace_back(vars_values[i]);
    }
  }
  
  return handle->Init(datapath, language, mode, configs, configs_size, 
                     &varNames, &varValues, 
                     set_only_non_debug_params != 0);
}
```

Sources: [include/tesseract/capi.h:219-237](), [src/api/capi.cpp:215-259]()

## Type Conversion Patterns

### Boolean Conversion

C++ `bool` ↔ C `BOOL` (int) conversion in `src/api/capi.cpp` [src/api/capi.cpp:112-130](), [src/api/capi.cpp:184-191]():

```cpp
// C++ bool to C BOOL
BOOL TessResultRendererBeginDocument(TessResultRenderer *renderer, 
                                     const char *title) {
  return static_cast<int>(renderer->BeginDocument(title));
}

// C BOOL to C++ bool
BOOL TessBaseAPIGetBoolVariable(const TessBaseAPI *handle, 
                                const char *name, BOOL *value) {
  bool boolValue;
  bool result = handle->GetBoolVariable(name, &boolValue);
  if (result) {
    *value = static_cast<int>(boolValue);
  }
  return static_cast<int>(result);
}
```

### String Conversion

C++ `std::string` → C `char*`:

```cpp
char *TessBaseAPIGetUTF8Text(TessBaseAPI *handle) {
  std::string text = handle->GetUTF8Text();
  return MakeText(text);
}
```

### Vector Conversion

C++ `std::vector<std::string>` → C `char**`:

```cpp
char **TessBaseAPIGetLoadedLanguagesAsVector(const TessBaseAPI *handle) {
  std::vector<std::string> languages;
  handle->GetLoadedLanguagesAsVector(&languages);
  return MakeTextArray(languages);
}
```

Sources: [src/api/capi.cpp:112-130](), [src/api/capi.cpp:184-191](), [src/api/capi.cpp:265-269](), [src/api/capi.cpp:466-480]()

## Iterator API Patterns

The iterator APIs expose the same hierarchical navigation available in C++.

### Iterator Creation and Destruction

```mermaid
graph TB
    GET_ITER["TessBaseAPIGetIterator"]
    COPY_ITER["TessResultIteratorCopy"]
    USE_ITER["TessPageIteratorNext<br/>TessResultIteratorGetUTF8Text"]
    DELETE_ITER["TessResultIteratorDelete"]
    
    GET_ITER --> USE_ITER
    GET_ITER --> COPY_ITER
    COPY_ITER --> USE_ITER
    USE_ITER --> DELETE_ITER
```

**Diagram: Iterator Lifecycle**

### Common Iterator Functions

Navigation functions work at different levels (`RIL_BLOCK`, `RIL_PARA`, `RIL_TEXTLINE`, `RIL_WORD`, `RIL_SYMBOL`):

| Function | Purpose |
|----------|---------|
| `TessPageIteratorBegin()` | Reset to start of page |
| `TessPageIteratorNext(level)` | Move to next element at level |
| `TessPageIteratorIsAtBeginningOf(level)` | Check if at start of level |
| `TessPageIteratorIsAtFinalElement(level, element)` | Check if at end |
| `TessPageIteratorBoundingBox(level, ...)` | Get coordinates at level |

Data extraction (`ResultIterator`-specific):

| Function | Purpose |
|----------|---------|
| `TessResultIteratorGetUTF8Text(level)` | Get text at hierarchy level |
| `TessResultIteratorConfidence(level)` | Get confidence score (0-100) |
| `TessResultIteratorWordFontAttributes()` | Get font properties |
| `TessResultIteratorWordIsFromDictionary()` | Check if in dictionary |

Sources: [include/tesseract/capi.h:447-606](), [src/api/capi.cpp:687-711]()

## Renderer API Integration

The renderer API allows chaining multiple output formats via `src/api/capi.cpp` [src/api/capi.cpp:55-130]():

```mermaid
graph LR
    CREATE_PDF["TessPDFRendererCreate"]
    CREATE_HOCR["TessHOcrRendererCreate"]
    INSERT["TessResultRendererInsert"]
    BEGIN_DOC["TessResultRendererBeginDocument"]
    ADD_IMG["TessResultRendererAddImage"]
    END_DOC["TessResultRendererEndDocument"]
    DELETE["TessDeleteResultRenderer"]
    
    CREATE_PDF --> INSERT
    CREATE_HOCR --> INSERT
    INSERT --> BEGIN_DOC
    BEGIN_DOC --> ADD_IMG
    ADD_IMG --> END_DOC
    END_DOC --> DELETE
```

**Diagram: Renderer Usage Flow**

Example chaining pattern:

```cpp
// Create multiple renderers
TessResultRenderer* pdf = TessPDFRendererCreate("output", datadir, FALSE);
TessResultRenderer* hocr = TessHOcrRendererCreate("output");

// Chain them
TessResultRendererInsert(pdf, hocr);

// Use with API
TessResultRendererBeginDocument(pdf, "My Document");
TessResultRendererAddImage(pdf, api);  // Writes both PDF and hOCR
TessResultRendererEndDocument(pdf);
```

Sources: [include/tesseract/capi.h:154-183](), [src/api/capi.cpp:55-130]()

## Platform and Language Integration

The C API is designed for maximum compatibility:

### Platform Considerations

- **Windows**: Uses `BOOL` (int) instead of `bool` for compatibility with Windows types [include/tesseract/capi.h:36-40]()
- **Cross-platform**: All functions use C ABI, compatible with `extern "C"` [include/tesseract/capi.h:33]()
- **64-bit safe**: Uses `size_t` for sizes, opaque pointers for handles

### Language Bindings

The C API enables bindings for:
- **Python**: Via ctypes or cffi
- **Go**: Via cgo
- **Rust**: Via rust-bindgen
- **Ruby**: Via FFI
- **Java**: Via JNI
- **C#**: Via P/Invoke

The opaque handle pattern means language bindings don't need to understand C++ class layouts.

Sources: [include/tesseract/capi.h:36-40](), [include/tesseract/capi.h:58-136]()

## Error Handling

The C API uses integer return codes and null pointers for error signaling:

| Return Pattern | Meaning |
|----------------|---------|
| `int` (0/-1) | Success (0) or failure (-1) for Init functions |
| `BOOL` (TRUE/FALSE) | Success or failure for boolean operations |
| `char*` (nullptr) | Null pointer indicates failure or no data |
| Handle (nullptr) | Null handle indicates creation failure |

Example:
```cpp
int result = TessBaseAPIInit2(handle, datapath, language, oem);
if (result != 0) {
  // Initialization failed
}

char* text = TessBaseAPIGetUTF8Text(handle);
if (text == nullptr) {
  // Recognition failed or no text
} else {
  // Use text
  TessDeleteText(text);
}
```

Sources: [src/api/capi.cpp:231-234](), [src/api/capi.cpp:466-480]()

## Key Implementation Files

| File | Purpose |
|------|---------|
| [include/tesseract/capi.h:1-625]() | C API declarations and type definitions |
| [src/api/capi.cpp:1-711]() | C API implementation and type conversions |
| [include/tesseract/baseapi.h:1-820]() | Underlying C++ API that is wrapped |
| [src/api/baseapi.cpp:1-2358]() | C++ API implementation |

The C API wrapper adds minimal overhead—it primarily performs type conversions and forwards calls to the C++ implementation. All actual OCR processing happens in the C++ core.

Sources: [include/tesseract/capi.h:1-17](), [src/api/capi.cpp:1-16]()

---

# Page: Result Iterators

# Result Iterators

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
- [src/api/altorenderer.cpp](src/api/altorenderer.cpp)
- [src/api/baseapi.cpp](src/api/baseapi.cpp)
- [src/api/capi.cpp](src/api/capi.cpp)
- [src/api/hocrrenderer.cpp](src/api/hocrrenderer.cpp)
- [src/api/pagerenderer.cpp](src/api/pagerenderer.cpp)
- [src/ccmain/ltrresultiterator.cpp](src/ccmain/ltrresultiterator.cpp)
- [src/ccmain/pageiterator.cpp](src/ccmain/pageiterator.cpp)
- [src/ccmain/resultiterator.cpp](src/ccmain/resultiterator.cpp)
- [src/ccstruct/ccstruct.h](src/ccstruct/ccstruct.h)
- [src/ccstruct/normalis.cpp](src/ccstruct/normalis.cpp)
- [src/ccstruct/normalis.h](src/ccstruct/normalis.h)
- [src/ccutil/bitvector.h](src/ccutil/bitvector.h)
- [src/ccutil/scanutils.h](src/ccutil/scanutils.h)
- [src/lstm/recodebeam.cpp](src/lstm/recodebeam.cpp)
- [src/lstm/recodebeam.h](src/lstm/recodebeam.h)

</details>



## Purpose and Scope

This document describes the result iterator system in Tesseract, which provides programmatic access to OCR recognition results. Result iterators allow applications to traverse recognized text at various granularities (blocks, paragraphs, lines, words, symbols) and retrieve associated data such as bounding boxes, confidence scores, font attributes, and alternative character choices.

For information about the recognition process that produces these results, see [OCR Pipeline](#4). For output formatting using these iterators, see [Output Renderers](#3.4).

Sources: `[include/tesseract/resultiterator.h:1-20]()`, `[src/api/baseapi.cpp:626-712]()`

---

## Iterator Class Hierarchy

```mermaid
classDiagram
    class PageIterator {
        +Begin()
        +Next(level)
        +IsAtBeginningOf(level)
        +IsAtFinalElement(container, element)
        +BoundingBox(level, left, top, right, bottom)
        +Baseline(level, x1, y1, x2, y2)
        +Orientation(orientation, writing_direction, textline_order, deskew_angle)
        +BlockType()
        #PAGE_RES* page_res_
        #PAGE_RES_IT* it_
        #int scale_
        #int rect_left_
        #int rect_top_
    }
    
    class ResultIterator {
        +GetUTF8Text(level)
        +Confidence(level)
        +WordRecognitionLanguage()
        +WordFontAttributes(bold, italic, underlined, monospace, serif, smallcaps, pointsize, font_id)
        +WordIsFromDictionary()
        +WordIsNumeric()
        +SymbolIsSuperscript()
        +SymbolIsSubscript()
        +SymbolIsDropcap()
    }
    
    class LTRResultIterator {
        +SetLineSeparator(separator)
        +SetParagraphSeparator(separator)
        -line_separator_
        -paragraph_separator_
    }
    
    class MutableIterator {
        +MakeWordFromSelected()
        +DeleteCurrentWord()
    }
    
    class ChoiceIterator {
        +Next()
        +GetUTF8Text()
        +Confidence()
    }
    
    PageIterator <|-- ResultIterator
    PageIterator <|-- LTRResultIterator
    PageIterator <|-- MutableIterator
    ResultIterator <|-- ChoiceIterator
```

**Iterator Class Relationships**

The iterator hierarchy provides specialized access patterns for OCR results. `PageIterator` handles layout traversal, `ResultIterator` adds recognition data access, `LTRResultIterator` enforces left-to-right order for bidirectional text, `MutableIterator` allows result modification, and `ChoiceIterator` accesses alternative character hypotheses.

Sources: `[include/tesseract/pageiterator.h:1-50]()`, `[include/tesseract/resultiterator.h:1-150]()`, `[include/tesseract/ltrresultiterator.h:1-100]()`

---

## Core Iterator Types

### PageIterator

`PageIterator` is the base iterator class defined in `include/tesseract/pageiterator.h` that provides navigation through the page layout hierarchy without accessing recognition results. It operates on the internal `PAGE_RES` structure and maintains position state.

**Key responsibilities:**
- Navigate between blocks, paragraphs, lines, words, and symbols via `PageIterator::Next`
- Retrieve bounding boxes and baseline information using `PageIterator::BoundingBox` and `PageIterator::Baseline`
- Determine text orientation and writing direction via `PageIterator::Orientation`
- Check block types (`PT_FLOWING_TEXT`, `PT_TABLE`, etc.) via `PageIterator::BlockType`

Sources: `[src/ccmain/pageiterator.cpp:1-50]`, `[include/tesseract/pageiterator.h:50-150]()`

### ResultIterator

`ResultIterator` extends `PageIterator` to provide access to recognition results. It retrieves UTF-8 text via `ResultIterator::GetUTF8Text`, confidence scores via `ResultIterator::Confidence`, font attributes, and linguistic properties.

**Key methods:**
- `ResultIterator::GetUTF8Text(level)` - Returns recognized text at specified level
- `ResultIterator::Confidence(level)` - Returns confidence score (0-100)
- `ResultIterator::WordFontAttributes()` - Retrieves font properties (bold, italic, etc.)
- `ResultIterator::WordIsFromDictionary()` - Checks dictionary validation
- `ResultIterator::SymbolIsSuperscript()` / `ResultIterator::SymbolIsSubscript()` - Script position

Sources: `[src/ccmain/resultiterator.cpp:1-100]()`, `[include/tesseract/resultiterator.h:50-200]()`

### LTRResultIterator

`LTRResultIterator` ensures strict left-to-right iteration order, essential for handling bidirectional text (e.g., mixed Hebrew and English). It processes BiDi runs in logical reading order.

**Unique features:**
- Configurable line and paragraph separators via `LTRResultIterator::SetLineSeparator` and `LTRResultIterator::SetParagraphSeparator`
- Handles BiDi text reordering automatically
- Maintains consistent iteration order regardless of text direction

Sources: `[src/ccmain/ltrresultiterator.cpp:1-100]`, `[include/tesseract/ltrresultiterator.h:30-80]()`

### MutableIterator

`MutableIterator` provides write access to recognition results, allowing applications to modify the recognized text structure during post-processing.

**Capabilities:**
- Create new words from selected symbols via `MutableIterator::MakeWordFromSelected`
- Delete words from results via `MutableIterator::DeleteCurrentWord`
- Modify word boundaries
- Used internally for result correction and adaptation

Sources: `[include/tesseract/baseapi.h:550-580]()`

### ChoiceIterator

`ChoiceIterator` traverses alternative character recognition hypotheses for a single symbol, providing access to the full ranked list of character choices.

**Usage pattern:**
```cpp
ChoiceIterator ci(*result_iterator);
do {
  const char* choice = ci.GetUTF8Text();
  float conf = ci.Confidence();
  // Process alternative choice
} while (ci.Next());
```

Sources: `[src/ccmain/resultiterator.cpp:500-600]`, `[include/tesseract/resultiterator.h:200-250]()`

---

## Iteration Levels

Result iterators operate at five hierarchical levels defined by the `PageIteratorLevel` enum in `include/tesseract/publictypes.h`:

| Level | Enum Value | Description | Typical Use Case |
|-------|-----------|-------------|------------------|
| Block | `RIL_BLOCK` | Text regions separated by layout | Column or section extraction |
| Paragraph | `RIL_PARA` | Paragraphs within blocks | Document structure analysis |
| Textline | `RIL_TEXTLINE` | Individual lines of text | Line-by-line processing |
| Word | `RIL_WORD` | Space-delimited words | Word-level analysis |
| Symbol | `RIL_SYMBOL` | Individual characters/glyphs | Character-level detail |

```mermaid
graph TB
    PAGE["PAGE_RES<br/>(Complete page)"]
    BLOCK1["BLOCK_RES<br/>RIL_BLOCK"]
    BLOCK2["BLOCK_RES<br/>RIL_BLOCK"]
    PARA1["ROW_RES<br/>RIL_PARA"]
    LINE1["ROW_RES<br/>RIL_TEXTLINE"]
    WORD1["WERD_RES<br/>RIL_WORD"]
    WORD2["WERD_RES<br/>RIL_WORD"]
    SYMBOL1["BLOB_CHOICE_LIST<br/>RIL_SYMBOL"]
    SYMBOL2["BLOB_CHOICE_LIST<br/>RIL_SYMBOL"]
    
    PAGE --> BLOCK1
    PAGE --> BLOCK2
    BLOCK1 --> PARA1
    PARA1 --> LINE1
    LINE1 --> WORD1
    LINE1 --> WORD2
    WORD1 --> SYMBOL1
    WORD1 --> SYMBOL2
```

**PAGE_RES Hierarchy Traversal**

Iterators navigate this hierarchy efficiently, allowing applications to request data at any level. Methods like `PageIterator::IsAtBeginningOf` and `PageIterator::IsAtFinalElement` enable boundary detection.

Sources: `[include/tesseract/publictypes.h:200-250]`, `[src/ccstruct/pageres.h:200-300]()`

---

## Obtaining and Using Iterators

### Creation via TessBaseAPI

Iterators are obtained from `TessBaseAPI::GetIterator()` after recognition completes:

```cpp
// After calling api->Recognize()
ResultIterator* it = api->GetIterator();
if (it != nullptr) {
  // Use iterator
  delete it;  // Caller owns the iterator
}
```

**Important constraints:**
- Iterators are only valid while `TessBaseAPI` exists and unchanged
- Calling `TessBaseAPI::Init`, `TessBaseAPI::SetImage`, `TessBaseAPI::Recognize`, `TessBaseAPI::Clear`, or `TessBaseAPI::End` invalidates existing iterators
- Iterators must be deleted by the caller

Sources: `[src/api/baseapi.cpp:626-750]`, `[include/tesseract/baseapi.h:440-480]()`

### Basic Iteration Pattern

```mermaid
flowchart TD
    START["TessBaseAPI::Recognize()"]
    GET["it = TessBaseAPI::GetIterator()"]
    CHECK{"it != nullptr"}
    BEGIN["PageIterator::Begin()"]
    LOOP{"!PageIterator::Empty(level)"}
    PROCESS["Process element at level<br/>ResultIterator::GetUTF8Text(), ResultIterator::Confidence(), etc."]
    NEXT["PageIterator::Next(level)"]
    DELETE["delete it"]
    END["End"]
    
    START --> GET
    GET --> CHECK
    CHECK -->|No| END
    CHECK -->|Yes| BEGIN
    BEGIN --> LOOP
    LOOP -->|Not empty| PROCESS
    PROCESS --> NEXT
    NEXT --> LOOP
    LOOP -->|Empty| DELETE
    DELETE --> END
```

**Standard Iterator Loop**

This pattern extracts all words with confidence scores:

```cpp
ResultIterator* it = api->GetIterator();
it->Begin();
while (!it->Empty(RIL_WORD)) {
  char* word = it->GetUTF8Text(RIL_WORD);
  float conf = it->Confidence(RIL_WORD);
  // Process word
  delete[] word;
  it->Next(RIL_WORD);
}
delete it;
```

Sources: `[src/api/baseapi.cpp:629-712]`, `[src/ccmain/resultiterator.cpp:100-200]()`

---

## Retrieving Recognition Data

### Text Extraction

The `ResultIterator::GetUTF8Text(level)` method returns recognized text at the specified level:

- **`RIL_SYMBOL`**: Single character (may be multi-byte UTF-8)
- **`RIL_WORD`**: Complete word without surrounding whitespace
- **`RIL_TEXTLINE`**: Full line with spaces between words
- **`RIL_PARA`**: Paragraph with line breaks
- **`RIL_BLOCK`**: Block with paragraph separators

The returned string is heap-allocated and must be freed with `delete[]`.

Sources: `[src/ccmain/resultiterator.cpp:150-250]`, `[src/ccmain/ltrresultiterator.cpp:45-85]()`

### Confidence Scores

`ResultIterator::Confidence(level)` returns recognition confidence as a float between 0 and 100:

- Symbol-level: Confidence of individual character recognition
- Word-level: Average of symbol confidences in the word
- Higher levels: Aggregate confidence of contained elements

Sources: `[src/ccmain/resultiterator.cpp:300-350]()`

### Geometric Information

Multiple methods retrieve spatial data:

**`PageIterator::BoundingBox(level, &left, &top, &right, &bottom)`**
- Returns axis-aligned bounding box coordinates
- Coordinates in input image space (scaled by threshold scale factor)
- Available for all iteration levels

**`PageIterator::Baseline(level, &x1, &y1, &x2, &y2)`**
- Returns baseline endpoints for text lines
- Critical for text alignment and layout analysis
- Primarily used at `RIL_TEXTLINE` level

**`PageIterator::Orientation(&orientation, &writing_direction, &textline_order, &deskew_angle)`**
- Determines text orientation (0°, 90°, 180°, 270°)
- Writing direction (L-R, R-L, Top-Down)
- Textline ordering within blocks

Sources: `[src/ccmain/pageiterator.cpp:200-400]`, `[src/ccmain/resultiterator.cpp:400-500]()`

### Font Attributes

`LTRResultIterator::WordFontAttributes()` retrieves typographic properties at word level:

```cpp
bool bold, italic, underlined, monospace, serif, smallcaps;
int pointsize, font_id;
it->WordFontAttributes(&bold, &italic, &underlined, 
                       &monospace, &serif, &smallcaps,
                       &pointsize, &font_id);
```

Sources: `[src/ccmain/ltrresultiterator.cpp:152-171]()`

### Linguistic Properties

Additional methods provide semantic information:

- `ResultIterator::WordIsFromDictionary()` - Indicates dictionary validation
- `ResultIterator::WordIsNumeric()` - Detects numeric words
- `ResultIterator::SymbolIsSuperscript()` / `ResultIterator::SymbolIsSubscript()` - Script position
- `ResultIterator::SymbolIsDropcap()` - Detects decorative capitals
- `ResultIterator::WordRecognitionLanguage()` - Returns language code for multilingual documents

Sources: `[src/ccmain/resultiterator.cpp:700-793]()`

---

## Alternative Character Choices

`ChoiceIterator` provides access to ranked alternative character hypotheses generated during recognition.

```mermaid
graph LR
    SYMBOL["SymbolPosition"]
    CHOICE1["ChoiceIterator_1st<br/>conf: 95<br/>char: 'a'"]
    CHOICE2["ChoiceIterator_2nd<br/>conf: 85<br/>char: 'o'"]
    CHOICE3["ChoiceIterator_3rd<br/>conf: 70<br/>char: 'e'"]
    
    SYMBOL --> CHOICE1
    SYMBOL --> CHOICE2
    SYMBOL --> CHOICE3
```

**Alternative Character Hypotheses**

Usage pattern:
```cpp
ResultIterator* res_it = api->GetIterator();
while (!res_it->Empty(RIL_SYMBOL)) {
  ChoiceIterator choice_it(*res_it);
  do {
    const char* choice = choice_it.GetUTF8Text();
    float conf = choice_it.Confidence();
    // Evaluate alternative
  } while (choice_it.Next());
  
  res_it->Next(RIL_SYMBOL);
}
```

Sources: `[src/ccmain/resultiterator.cpp:900-1100]`, `[include/tesseract/resultiterator.h:220-250]()`

---

## Internal Architecture

### Relationship to PAGE_RES

Iterators are lightweight wrappers around the internal `PAGE_RES` structure, which contains the complete recognition result hierarchy:

```mermaid
graph TB
    API["TessBaseAPI"]
    PAGE_RES["PAGE_RES<br/>(Recognition results)"]
    ITERATOR["ResultIterator<br/>(View into PAGE_RES)"]
    PAGE_RES_IT["PAGE_RES_IT<br/>(Internal iterator)"]
    BLOCK_LIST["BLOCK_LIST"]
    WERD_RES["WERD_RES<br/>(Word results)"]
    BLOB_CHOICE["BLOB_CHOICE_LIST<br/>(Character choices)"]
    
    API -->|"owns"| PAGE_RES
    API -->|"creates"| ITERATOR
    ITERATOR -->|"contains"| PAGE_RES_IT
    PAGE_RES_IT -->|"navigates"| PAGE_RES
    PAGE_RES -->|"contains"| BLOCK_LIST
    BLOCK_LIST -->|"contains"| WERD_RES
    WERD_RES -->|"contains"| BLOB_CHOICE
```

**Iterator and PAGE_RES Relationships**

Key implementation details:
- `PageIterator` maintains a pointer to `PAGE_RES` `[src/ccmain/pageiterator.cpp:50-100]()`
- Internal `PAGE_RES_IT` performs actual traversal `[src/ccstruct/pageres.cpp:100-200]()`
- Iterators track position with `blob_index_` for symbol-level access
- Scale factor and rectangle bounds enable coordinate transformation

Sources: `[src/ccmain/pageiterator.cpp:30-150]`, `[src/ccstruct/pageres.h:300-500]()`

### Thread Safety

Iterators are **not thread-safe**:
- Multiple iterators on the same `TessBaseAPI` can read simultaneously
- No modifications to `TessBaseAPI` while iterators exist
- Each thread should use separate `TessBaseAPI` instances

Sources: `[include/tesseract/baseapi.h:160-200]()`

---

## Usage in Output Renderers

Output renderers use iterators to generate formatted output like hOCR, ALTO, and PDF.

```mermaid
flowchart LR
    API["TessBaseAPI"]
    ITER["ResultIterator"]
    PDF["TessPDFRenderer"]
    HOCR["TessHOcrRenderer"]
    ALTO["TessAltoRenderer"]
    TSV["TessTsvRenderer"]
    
    API -->|"GetIterator()"| ITER
    ITER --> PDF
    ITER --> HOCR
    ITER --> ALTO
    ITER --> TSV
```

**Renderers Consuming Iterator Data**

Sources: `[src/api/pdfrenderer.cpp:330-500]`, `[src/api/hocrrenderer.cpp:119-250]`, `[src/api/altorenderer.cpp:100-200]()`

---

## Iterator Limitations and Caveats

1. **Lifetime Dependency**: Iterators become invalid after any `TessBaseAPI` operation that modifies internal state
2. **No Concurrent Modification**: Cannot modify results while iterating (except with `MutableIterator`)
3. **Legacy Engine Features**: Font detection and some attributes require legacy engine
4. **BiDi Handling**: Use `LTRResultIterator` for correct logical order in bidirectional text
5. **Empty Results**: Always check `Empty(level)` before accessing data

Sources: `[include/tesseract/baseapi.h:430-445]`, `[src/ccmain/resultiterator.cpp:50-100]()`

---

# Page: Output Renderers

# Output Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/altorenderer.cpp](src/api/altorenderer.cpp)
- [src/api/hocrrenderer.cpp](src/api/hocrrenderer.cpp)
- [src/api/lstmboxrenderer.cpp](src/api/lstmboxrenderer.cpp)
- [src/api/pagerenderer.cpp](src/api/pagerenderer.cpp)
- [src/api/pdf_ttf.h](src/api/pdf_ttf.h)
- [src/api/pdfrenderer.cpp](src/api/pdfrenderer.cpp)
- [src/api/renderer.cpp](src/api/renderer.cpp)
- [src/api/wordstrboxrenderer.cpp](src/api/wordstrboxrenderer.cpp)
- [src/ccmain/ltrresultiterator.cpp](src/ccmain/ltrresultiterator.cpp)
- [src/ccmain/resultiterator.cpp](src/ccmain/resultiterator.cpp)
- [src/lstm/recodebeam.cpp](src/lstm/recodebeam.cpp)
- [src/lstm/recodebeam.h](src/lstm/recodebeam.h)

</details>



## Purpose and Scope

The Output Renderers subsystem provides a flexible framework for converting Tesseract's internal OCR results (`PAGE_RES`, `WERD_RES`, etc.) into various standardized output formats. This system enables users to export recognized text in formats ranging from simple plain text to richly-structured XML/HTML documents containing layout information, confidence scores, and metadata.

This page focuses on the renderer architecture and format-specific implementations. For information about accessing OCR results programmatically, see [Result Iterators](#3.3). For details on the core OCR engine that produces these results, see [OCR Pipeline](#4).

Sources: `[src/api/hocrrenderer.cpp:1-524]()`, `[src/api/altorenderer.cpp:1-275]`, `[src/api/pagerenderer.cpp:1-1048]()`

## Renderer Architecture

The output renderer system follows a template method pattern with a common base class (`TessResultRenderer`) and format-specific implementations. Each renderer processes OCR results through a three-phase document lifecycle (`BeginDocument`, `AddImage`, `EndDocument`).

```mermaid
graph TB
    subgraph "Base Architecture"
        TessResultRenderer["tesseract::TessResultRenderer"]
    end
    
    subgraph "Format Renderers"
        TessHOcrRenderer["tesseract::TessHOcrRenderer"]
        TessAltoRenderer["tesseract::TessAltoRenderer"]
        TessPAGERenderer["tesseract::TessPAGERenderer"]
        TessTsvRenderer["tesseract::TessTsvRenderer"]
        TessPDFRenderer["tesseract::TessPDFRenderer"]
        TessTextRenderer["tesseract::TessTextRenderer"]
        TessUnlvRenderer["tesseract::TessUnlvRenderer"]
        TessBoxTextRenderer["tesseract::TessBoxTextRenderer"]
        TessLSTMBoxRenderer["tesseract::TessLSTMBoxRenderer"]
        TessWordStrBoxRenderer["tesseract::TessWordStrBoxRenderer"]
    end
    
    subgraph "Result Sources"
        TessBaseAPI["tesseract::TessBaseAPI"]
        ResultIterator["tesseract::ResultIterator"]
        PAGE_RES["PAGE_RES"]
    end
    
    TessResultRenderer --> TessHOcrRenderer
    TessResultRenderer --> TessAltoRenderer
    TessResultRenderer --> TessPAGERenderer
    TessResultRenderer --> TessTsvRenderer
    TessResultRenderer --> TessPDFRenderer
    TessResultRenderer --> TessTextRenderer
    TessResultRenderer --> TessUnlvRenderer
    TessResultRenderer --> TessBoxTextRenderer
    TessResultRenderer --> TessLSTMBoxRenderer
    TessResultRenderer --> TessWordStrBoxRenderer
    
    TessHOcrRenderer --> TessBaseAPI
    TessAltoRenderer --> TessBaseAPI
    TessPAGERenderer --> TessBaseAPI
    TessLSTMBoxRenderer --> TessBaseAPI
    TessWordStrBoxRenderer --> TessBaseAPI
    
    TessBaseAPI --> ResultIterator
    ResultIterator --> PAGE_RES
```

Sources: `[src/api/renderer.cpp:33-153]()`, `[src/api/hocrrenderer.cpp:470-522]()`, `[src/api/altorenderer.cpp:71-133]()`

## TessResultRenderer Base Class

The `TessResultRenderer` class defines the common interface and lifecycle for all output formats. Each renderer must implement three handler methods that are called at specific points during document processing.

### Document Lifecycle Methods

| Method | Purpose | Call Order |
|--------|---------|------------|
| `BeginDocumentHandler()` | Initialize output, write document header | Called once at start |
| `AddImageHandler(TessBaseAPI*)` | Process one page/image, append results | Called per image |
| `EndDocumentHandler()` | Finalize output, write document footer | Called once at end |

The base class manages file I/O and coordinates the calling sequence, while subclasses implement format-specific logic in the handler methods.

```mermaid
sequenceDiagram
    participant Client
    participant TessResultRenderer as "tesseract::TessResultRenderer"
    participant Subclass as "tesseract::TessTextRenderer"
    participant TessBaseAPI as "tesseract::TessBaseAPI"
    
    Client->>TessResultRenderer: BeginDocument()
    TessResultRenderer->>Subclass: BeginDocumentHandler()
    Subclass->>Subclass: Write format header
    
    loop For each page
        Client->>TessResultRenderer: AddImage(api)
        TessResultRenderer->>Subclass: AddImageHandler(api)
        Subclass->>TessBaseAPI: GetUTF8Text()
        TessBaseAPI->>TessBaseAPI: Recognize() & Iterate
        TessBaseAPI-->>Subclass: Formatted string
        Subclass->>Subclass: AppendString(text)
    end
    
    Client->>TessResultRenderer: EndDocument()
    TessResultRenderer->>Subclass: EndDocumentHandler()
    Subclass->>Subclass: Write format footer
    TessResultRenderer->>TessResultRenderer: Write to file
```

Sources: `[src/api/renderer.cpp:33-131]()`, `[src/api/hocrrenderer.cpp:480-522]()`

## hOCR Renderer

The `TessHOcrRenderer` produces HTML documents with hOCR (HTML-based OCR) markup, embedding structural and geometric information as HTML classes and `title` attributes.

### Implementation Details

**Class:** `TessHOcrRenderer`  
**Output Extension:** `.hocr`  
**Key Method:** `TessBaseAPI::GetHOCRText(int page_number)`

The hOCR format represents the document hierarchy as nested HTML `<div>` and `<span>` elements:

| Element Class | Level | Contains |
|---------------|-------|----------|
| `ocr_page` | Page | Image metadata, all blocks |
| `ocr_carea` | Block | Text regions (carea = column area) |
| `ocr_par` | Paragraph | Language, direction attributes |
| `ocr_line` / `ocr_header` / `ocr_caption` | Line | Baseline, x_size, x_ascenders, x_descenders |
| `ocrx_word` | Word | Bounding box, confidence (x_wconf), font info |
| `ocrx_cinfo` | Character | Character-level boxes (optional) |

```mermaid
graph LR
    GetHOCRText["TessBaseAPI::GetHOCRText()"]
    GetIterator["GetIterator()"]
    ResultIt["tesseract::ResultIterator"]
    
    subgraph "Iterate Structure"
        IterBlock["!Empty(RIL_BLOCK)"]
        IterPara["IsAtBeginningOf(RIL_PARA)"]
        IterLine["IsAtBeginningOf(RIL_TEXTLINE)"]
        IterWord["Process RIL_WORD"]
        IterSymbol["Process RIL_SYMBOL"]
    end
    
    subgraph "Helper Functions"
        AddBox["AddBoxTohOCR()"]
        AddBaseline["AddBaselineCoordsTohOCR()"]
        HOcrEscape["HOcrEscape()"]
    end
    
    GetHOCRText --> GetIterator
    GetIterator --> ResultIt
    ResultIt --> IterBlock
    IterBlock --> IterPara
    IterPara --> IterLine
    IterLine --> IterWord
    IterWord --> IterSymbol
    
    IterBlock --> AddBox
    IterLine --> AddBaseline
    IterWord --> HOcrEscape
```

### Special Features

1. **Baseline Coordinates:** For upright text, the renderer calculates baseline polynomial coefficients (`y = p1 * x + p0`) relative to the bottom-left of the bounding box `[src/api/hocrrenderer.cpp:51-87]()`.
2. **Font Attributes:** When `hocr_font_info` is enabled, the output includes font name and point size `[src/api/hocrrenderer.cpp:144-145]()`.
3. **Character Boxes:** The `hocr_char_boxes` option adds `ocrx_cinfo` spans with individual character bounding boxes and confidences `[src/api/hocrrenderer.cpp:142-145]()`.

Sources: `[src/api/hocrrenderer.cpp:33-108]()`, `[src/api/hocrrenderer.cpp:119-170]()`

## ALTO Renderer

The `TessAltoRenderer` produces ALTO (Analyzed Layout and Text Object) XML, a format commonly used in digital library contexts.

### Implementation Details

**Class:** `TessAltoRenderer`  
**Output Extension:** `.xml`  
**Key Method:** `TessBaseAPI::GetAltoText(int page_number)`

ALTO represents documents using specific XML elements for different content types (e.g., `<Page>`, `<PrintSpace>`, `<TextBlock>`, `<TextLine>`, `<String>`, `<SP>`, `<Illustration>`).

### Coordinate System

ALTO uses a top-left origin coordinate system with all measurements in pixels. The `AddBoxToAlto()` helper function extracts bounding boxes at various levels and formats them as `HPOS`, `VPOS`, `WIDTH`, and `HEIGHT` attributes `[src/api/altorenderer.cpp:31-58]()`.

### ID Generation

Element IDs follow a consistent pattern and are unique across multi-page documents. The `GetID()` function constructs IDs using prefix, page number, and counter `[src/api/altorenderer.cpp:60-72]()`.

Sources: `[src/api/altorenderer.cpp:31-138]()`, `[src/api/altorenderer.cpp:139-201]()`

## PAGE Renderer

The `TessPAGERenderer` produces PAGE XML (Page Analysis and Ground-truth Elements), supporting polygonal boundaries and detailed text line information.

### Implementation Details

**Class:** `TessPAGERenderer`  
**Output Extension:** `.page.xml`  
**Key Method:** `TessBaseAPI::GetPAGEText(int page_number)`

PAGE XML supports both rectangular bounding boxes and precise polygonal coordinates for regions, text lines, and words.

### Polygon Calculation

When `page_xml_polygon` is enabled, the renderer constructs detailed polygon boundaries by accumulating points from character bounding boxes (`AddPointToWordPolygon`), merging lines (`RecalcPolygonline`), and updating block points (`UpdateBlockPoints`) `[src/api/pagerenderer.cpp:73-95]()`, `[src/api/pagerenderer.cpp:131-194]()`, `[src/api/pagerenderer.cpp:216-251]()`.

Sources: `[src/api/pagerenderer.cpp:42-251]()`

## Box File Renderers

Box file formats are specialized outputs primarily used for training and ground-truth validation.

### LSTM Box Renderer

**Class:** `TessLSTMBoxRenderer`  
**Output Extension:** `.box`  
**Key Method:** `TessBaseAPI::GetLSTMBoxText(int page_number)`

LSTM box files provide character-level coordinates for training LSTM recognition models in the format:
```
<character> <left> <bottom> <right> <top> <page>
```
`[src/api/lstmboxrenderer.cpp:31-87]()`.

### WordStr Box Renderer

**Class:** `TessWordStrBoxRenderer`  
**Output Extension:** `.box`  
**Key Method:** `TessBaseAPI::GetWordStrBoxText(int page_number)`

WordStr format represents text lines with their full content and bounding boxes `[src/api/wordstrboxrenderer.cpp:32-86]()`.

Sources: `[src/api/lstmboxrenderer.cpp:31-104]()`, `[src/api/wordstrboxrenderer.cpp:32-103]()`

## Renderer Chain Pattern

Tesseract supports chaining multiple renderers to generate multiple output formats in a single recognition pass using the `next_` pointer mechanism in `TessResultRenderer` `[src/api/renderer.cpp:60-73]()`.

Sources: `[src/api/renderer.cpp:33-123]()`

---

# Page: OCR Pipeline

# OCR Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/control.cpp](src/ccmain/control.cpp)
- [src/ccmain/docqual.cpp](src/ccmain/docqual.cpp)
- [src/ccmain/fixspace.cpp](src/ccmain/fixspace.cpp)
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/output.cpp](src/ccmain/output.cpp)
- [src/ccmain/reject.cpp](src/ccmain/reject.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the complete OCR processing pipeline in Tesseract, covering the flow from raw image input to structured text output. It outlines the stages of preprocessing, layout analysis, recognition via dual engines, and result assembly. 

As a parent page, this overview introduces each subsystem and links directly to its detailed child page. For details on public integration APIs, see [Core API](#3).

---

## Pipeline Architecture and Overview

The OCR pipeline consists of a sequence of transformations managed by `TessBaseAPI` [src/api/baseapi.cpp:1-50]() and orchestration methods within `Tesseract` [src/ccmain/tesseractclass.h:78-102](). 

Title: "End-to-End OCR Processing Flow"
```mermaid
graph TD
    Input[""ImageInput""] --> Thresholder[""ImageThresholder<br/>src/ccmain/thresholder.cpp""]
    Thresholder --> Segment[""SegmentPage<br/>src/ccmain/tesseractclass.h""]
    Segment --> Recog[""Recognize<br/>src/ccmain/control.cpp""]
    Recog --> EngineSelect{"OcrEngineMode"}
    EngineSelect -->|"OEM_LSTM_ONLY"| LSTM[""LSTMRecognizer<br/>src/lstm/lstmrecognizer.cpp""]
    EngineSelect -->|"OEM_TESSERACT_ONLY"| Legacy[""AdaptiveClassifier<br/>src/classify/""]
    LSTM --> PageRes[""PAGE_RES Hierarchy<br/>src/ccstruct/pageres.h""]
    Legacy --> PageRes
    PageRes --> Post[""Rejection & Dict<br/>src/ccmain/reject.cpp""]
    Post --> Output[""Output Generation<br/>src/ccmain/output.cpp""]
```
Sources: [src/api/baseapi.cpp:463-477](), [src/ccmain/tesseractclass.h:78-102]()

---

## 4.1 Image Preprocessing

Image preprocessing prepares raw input images for analysis by handling scaling, rotation correction, binarization, and specialized script adjustments like Devanagari shirorekha splitting.

For details, see [Image Preprocessing](#4.1).

Sources: [src/ccmain/tesseractclass.h:34-34](), [src/ccmain/tesseractclass.cpp:84-118]()

---

## 4.2 Page Layout Analysis

Page layout analysis breaks down the binarized image into blocks, paragraphs, text lines, and words. It includes column finding, baseline detection, and table recognition.

For details, see [Page Layout Analysis](#4.2).

### 4.2.1 Paragraph Detection
Paragraph and reading-order detection identify logical text groupings and flow directions.
For details, see [Paragraph Detection](#4.2.1).

### 4.2.2 Orientation, Script and Equation Detection
Orientation and Script Detection (OSD) identifies rotation angles and writing scripts, while equation detection isolates mathematical expressions.
For details, see [Orientation, Script and Equation Detection](#4.2.2).

Sources: [src/ccmain/tesseractclass.h:332-339]()

---

## 4.3 Recognition Engines Overview

Tesseract supports a dual-engine architecture capable of running a legacy pattern-matching engine alongside a modern Long Short-Term Memory (LSTM) neural network engine, controlled via `OcrEngineMode` and orchestrated in `control.cpp`.

For details, see [Recognition Engines Overview](#4.3).

Sources: [src/ccmain/control.cpp:35-88](), [src/ccmain/tesseractclass.h:119-123]()

---

## 4.4 LSTM Recognition Engine

The LSTM recognition engine evaluates line images through a neural network layer hierarchy, performing forward propagation and connectionist temporal classification (CTC) decoding.

Title: "LSTM Line Recognition Bridge"
```mermaid
graph TD
    InputLine[""ImageData<br/>src/textord/""] --> LineRec[""Tesseract::LSTMRecognizeWord<br/>src/ccmain/tesseractclass.h""]
    LineRec --> Recognizer[""LSTMRecognizer::RecognizeLine<br/>src/lstm/lstmrecognizer.cpp""]
    Recognizer --> Fwd[""Network::Forward<br/>src/lstm/network.h""]
    Fwd --> Beam[""RecodeBeamSearch::Decode<br/>src/lstm/recodebeam.cpp""]
    Beam --> WordRes[""WERD_RES Output<br/>src/ccstruct/pageres.h""]
```
Sources: [src/lstm/lstmrecognizer.cpp:223-378](), [src/lstm/lstmrecognizer.h:51-56]()

For details, see [LSTM Recognition Engine](#4.4).

---

## 4.5 RecodeBeamSearch Decoder

The beam search decoder constructs a recognition lattice using `RecodeNode` structures, integrating language models and dictionary constraints to extract optimal text paths.

For details, see [RecodeBeamSearch Decoder](#4.5).

Sources: [src/lstm/recodebeam.cpp:82-110](), [src/lstm/recodebeam.h:85-128]()

---

## 4.6 Adaptive Classifier

The legacy classifier performs feature extraction, class pruning, integer matching against shape tables, and adaptive learning during runtime recognition passes.

For details, see [Adaptive Classifier](#4.6).

Sources: [src/ccmain/tessedit.cpp:35-38]()

---

## 4.7 Result Data Structures

Recognition results are encapsulated in the `PAGE_RES` object hierarchy, containing blocks (`BLOCK_RES`), rows (`ROW_RES`), words (`WERD_RES`), blob choices (`BLOB_CHOICE`), and rejection maps.

For details, see [Result Data Structures](#4.7).

Sources: [src/ccstruct/pageres.h:77-106]()

---

## 4.8 Word Recognition and Chopping

The legacy word recognizer uses chopping algorithms, seam finding, and an associator to segment ambiguous character clusters and evaluate candidate segmentations against training boxes.

For details, see [Word Recognition and Chopping](#4.8).

Sources: [src/ccmain/linerec.cpp:75-127]()

---

## 4.9 Dictionary and Language Model

The language model subsystem (`Dict`) utilizes DAWG/Trie word graphs, custom permutters, stoppers, and ambiguity tables to score and correct recognition hypotheses during segmentation search.

Title: "Dictionary Integration and Search Mapping"
```mermaid
graph TD
    Search[""RecodeBeamSearch::Decode<br/>src/lstm/recodebeam.cpp""] --> DictQuery[""Dict::DawgCheck<br/>src/dict/dict.h""]
    DictQuery --> Permuter[""Dict::Permuter<br/>src/dict/""]
    Permuter --> Stopper[""Dict::Stopper<br/>src/dict/""]
    Stopper --> Ambigs[""UNICHARSET Ambiguities<br/>src/ccutil/unicharset.h""]
    Ambigs --> FinalScore[""Scored WERD_RES<br/>src/ccstruct/pageres.h""]
```
Sources: [src/lstm/lstmrecognizer.cpp:25-26](), [src/ccmain/reject.cpp:30-34]()

For details, see [Dictionary and Language Model](#4.9).

---

# Page: Image Preprocessing

# Image Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/thresholder.cpp](src/ccmain/thresholder.cpp)
- [src/ccmain/thresholder.h](src/ccmain/thresholder.h)
- [src/ccstruct/image.cpp](src/ccstruct/image.cpp)
- [src/ccstruct/image.h](src/ccstruct/image.h)
- [src/ccstruct/otsuthr.cpp](src/ccstruct/otsuthr.cpp)
- [src/textord/devanagari_processing.cpp](src/textord/devanagari_processing.cpp)
- [src/textord/linefind.cpp](src/textord/linefind.cpp)

</details>



## Purpose and Scope

Image preprocessing is the initial stage in the Tesseract OCR pipeline, responsible for converting raw input images into a normalized binary or grayscale format suitable for page layout analysis, feature extraction, and text recognition. The primary operations include binarization (converting multi-bit images to black-and-white), image scaling, format normalization, and script-specific preprocessing such as Devanagari shirorekha splitting. This subsystem is implemented primarily through the `ImageThresholder` class and associated utility modules.

For information about subsequent processing stages, see [Page Layout Analysis](#4.2).

Sources: [src/ccmain/thresholder.h:39-45](), [src/ccmain/thresholder.cpp:38-48]()

---

## Overview

The image preprocessing subsystem transforms various input image formats (binary, 8-bit grayscale, 24/32-bit RGB/RGBA) into normalized binary or grayscale representations via `ImageThresholder`. It manages resolution metadata, region-of-interest (ROI) rectangles, and dispatches requests to specific thresholding engines.

```mermaid
graph TD
    INPUT["RawImageInput<br/>━━━━━━━━━━<br/>unsigned char* or Pix<br/>1/8/24/32 bpp"]
    
    THRESHOLDER["ImageThresholder<br/>━━━━━━━━━━<br/>src/ccmain/thresholder.h<br/>src/ccmain/thresholder.cpp"]
    
    SET_IMAGE["SetImage()<br/>━━━━━━━━━━<br/>Copy/clone input<br/>Detect channel depth<br/>Store in pix_"]
    
    SET_RECT["SetRectangle()<br/>━━━━━━━━━━<br/>Define ROI rectangle<br/>rect_left_, rect_top_<br/>rect_width_, rect_height_"]
    
    THRESHOLD_OPS["Threshold Operations"]
    
    OTSU["OtsuThreshold()<br/>━━━━━━━━━━<br/>src/ccstruct/otsuthr.cpp<br/>Legacy per-channel Otsu"]
    
    LEPTONICA["Leptonica Adaptive Methods<br/>━━━━━━━━━━<br/>pixOtsuAdaptiveThreshold<br/>pixSauvolaBinarizeTiled"]
    
    BINARY_OUT["Binary Pix Output<br/>━━━━━━━━━━<br/>1 bpp<br/>0=white, 1=black"]
    
    GREY_OUT["GetPixRectGrey()<br/>━━━━━━━━━━<br/>8-bit greyscale ROI"]
    
    INPUT --> THRESHOLDER
    THRESHOLDER --> SET_IMAGE
    SET_IMAGE --> SET_RECT
    SET_RECT --> THRESHOLD_OPS
    
    THRESHOLD_OPS --> OTSU
    THRESHOLD_OPS --> LEPTONICA
    
    OTSU --> BINARY_OUT
    LEPTONICA --> BINARY_OUT
    
    THRESHOLDER -.-> GREY_OUT
    
    BINARY_OUT --> LAYOUT["Page Layout Analysis<br/>(4.2)"]
    GREY_OUT --> CLASSIFIER["Feature Extraction"]
```

Sources: [src/ccmain/thresholder.h:45-197](), [src/ccmain/thresholder.cpp:38-421]()

---

## ImageThresholder Class

The `ImageThresholder` class [src/ccmain/thresholder.h:45]() serves as the abstract base and concrete implementation for image binarization and rectangle management within Tesseract.

### Class Structure and State

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `pix_` | `Image` (`src/ccstruct/image.h`) | Internal cloned/copied source `Pix` container |
| `image_width_`, `image_height_` | `int` | Dimensions of the loaded source image |
| `pix_channels_` | `int` | Number of 8-bit channels (0=binary, 1=grayscale, 3+=color) |
| `pix_wpl_` | `int` | 32-bit words per line in Leptonica format |
| `rect_left_`, `rect_top_`, `rect_width_`, `rect_height_` | `int` | Bounding box defining the active processing ROI |
| `scale_` | `int` | Scale factor applied relative to the original source |
| `yres_`, `estimated_res_` | `int` | Source and estimated vertical resolutions in pixels per inch (DPI) |

### Key API Methods

| Method | File Path & Role |
|--------|------------------|
| `SetImage()` | [src/ccmain/thresholder.cpp:72-180]() — Accepts raw buffers or `Image` (Leptonica `Pix`) and normalizes depths. |
| `SetRectangle()` | [src/ccmain/thresholder.cpp:133-138]() — Defines an ROI for subsequent thresholding without duplicating data. |
| `ThresholdToPix()` | [src/ccmain/thresholder.cpp:284-308]() — Generates a 1-bit binary `Pix` via legacy Otsu thresholding. |
| `Threshold()` | [src/ccmain/thresholder.cpp:182-278]() — Dispatches to `ThresholdMethod` selectors (Otsu, Leptonica Otsu, Sauvola). |
| `GetPixRectGrey()` | [src/ccmain/thresholder.cpp:361-375]() — Returns an 8-bit grayscale copy of the current ROI. |

Sources: [src/ccmain/thresholder.h:45-156](), [src/ccmain/thresholder.cpp:38-180]()

---

## Image Input and Format Handling

`ImageThresholder` normalizes input data into Leptonica `Pix` structures [src/ccstruct/image.h:33]() regardless of whether the user supplies raw byte buffers or pre-allocated `Pix` objects.

```mermaid
graph LR
    RAW_BIN["Binary Raw (1 bpp)<br/>Byte-packed, MSB first"]
    RAW_GRY["Greyscale Raw (8 bpp)"]
    RAW_RGB["RGB Raw (24 bpp)"]
    RAW_RGBA["RGBA Raw (32 bpp)"]
    PIX_OBJ["Image (Pix*) Input"]
    
    SET_IMAGE["ImageThresholder::SetImage()<br/>src/ccmain/thresholder.cpp"]
    
    NORMALISED["Normalized Internal Pix<br/>1, 8, or 32 bpp<br/>Colormaps stripped"]
    
    RAW_BIN --> SET_IMAGE
    RAW_GRY --> SET_IMAGE
    RAW_RGB --> SET_IMAGE
    RAW_RGBA --> SET_IMAGE
    PIX_OBJ --> SET_IMAGE
    
    SET_IMAGE --> NORMALISED
```

### Normalization Mechanics
* **Binary Raw:** `bytes_per_pixel = 0` implies 1 bpp packed data where the MSB of the first byte represents the leftmost pixel and `1` denotes white [src/ccmain/thresholder.cpp:69-71](). Loops unpack bits into Leptonica bit-array layout [src/ccmain/thresholder.cpp:82-92]().
* **Grayscale & Color Raw:** 8-bit bytes are copied directly [src/ccmain/thresholder.cpp:94-101](); 24-bit RGB and 32-bit RGBA buffers are mapped into 32-bit word line buffers (`COLOR_RED`, `COLOR_GREEN`, `COLOR_BLUE`) to guarantee endianness consistency [src/ccmain/thresholder.cpp:103-122]().
* **Pix Input:** If a `Pix` has a depth between 1 and 8 bits, it is converted via `pixConvertTo8()` to remove colormaps and ensure safe manipulation [src/ccmain/thresholder.cpp:169-173]().

Sources: [src/ccmain/thresholder.cpp:64-180](), [src/ccstruct/image.h:33-83]()

---

## Binarization Methods

Tesseract supports multiple binarization algorithms via the `ThresholdMethod` enum [src/ccmain/thresholder.h:30-35]().

### Enumeration and Algorithm Summary

```cpp
enum class ThresholdMethod {
  Otsu,          // Tesseract's legacy Otsu
  LeptonicaOtsu, // Leptonica's Otsu
  Sauvola,       // Leptonica's Sauvola
  Max,           // Number of Thresholding methods
};
```

| Method | Implementation Function / File | Description |
|--------|--------------------------------|-------------|
| `Otsu` | `OtsuThreshold()` [src/ccstruct/otsuthr.cpp:35]() | Computes global/per-channel histogram statistics and maximizes inter-class variance ($\sigma_B^2$) [src/ccstruct/otsuthr.cpp:110-157](). |
| `LeptonicaOtsu` | `pixOtsuAdaptiveThreshold()` | Tiled adaptive Otsu thresholding from Leptonica, suitable for uneven lighting. |
| `Sauvola` | `pixSauvolaBinarizeTiled()` | Local adaptive thresholding using local mean and standard deviation, ideal for severely degraded documents. |

### Legacy Otsu Details
The legacy Otsu algorithm constructs a 256-bin histogram for each image channel via `HistogramRect()` [src/ccstruct/otsuthr.cpp:93-108]() and evaluates class separability across threshold values $t$ [src/ccstruct/otsuthr.cpp:113-157]() to assign binary foreground/background masks.

Sources: [src/ccmain/thresholder.h:30-35](), [src/ccmain/thresholder.cpp:182-308](), [src/ccstruct/otsuthr.cpp:35-157]()

---

## Devanagari Shirorekha Splitting

For Indic scripts like Devanagari, characters within a word are connected by a continuous top horizontal baseline known as the *shirorekha*. To prevent page layout analysis or word segmentation from treating entire lines or multiline clusters as single massive connected components, Tesseract provides the `ShiroRekhaSplitter` class [src/textord/devanagari_processing.cpp:40]().

### ShiroRekhaSplitter Architecture

```mermaid
graph TD
    INPUT_PIX["orig_pix_<br/>src/textord/devanagari_processing.cpp"]
    
    SPLIT_TOP["ShiroRekhaSplitter::Split()<br/>Top-level splitting method"]
    
    CHECK_STRAT["Check Strategy:<br/>MINIMAL_SPLIT or MAXIMAL_SPLIT"]
    
    PERFORM_CLOSE["ShiroRekhaSplitter::PerformClose()<br/>pixCloseBrick() using xheight"]
    
    GET_CCS["pixConnComp()<br/>Extract connected components"]
    
    LOOP_CC["Iterate over Connected Components"]
    
    SPLIT_WORD["ShiroRekhaSplitter::SplitWordShiroRekha()<br/>Slice vertical projection under shirorekha"]
    
    CLEAR_BOXES["pixClearInRect()<br/>Erase shirorekha connector pixels"]
    
    OUTPUT_PIX["splitted_image_<br/>Ready for layout/OCR"]
    
    INPUT_PIX --> SPLIT_TOP
    SPLIT_TOP --> CHECK_STRAT
    CHECK_STRAT --> PERFORM_CLOSE
    PERFORM_CLOSE --> GET_CCS
    GET_CCS --> LOOP_CC
    LOOP_CC --> SPLIT_WORD
    SPLIT_WORD --> CLEAR_BOXES
    CLEAR_BOXES --> OUTPUT_PIX
```

### Key Functions and Control Flow
* **`ShiroRekhaSplitter::Split()`** [src/textord/devanagari_processing.cpp:80-162](): Determines the splitting strategy (`MINIMAL_SPLIT` or `MAXIMAL_SPLIT`), clones the original image into `splitted_image_`, and analyzes connected components.
* **`ShiroRekhaSplitter::PerformClose()`** [src/textord/devanagari_processing.cpp:166-168](): Applies a morphological close operation (`pixCloseBrick`) scaled against the estimated `xheight` (`xheight_estimate / 8` by `xheight_estimate / 3`) to bridge minor gaps before component extraction.
* **Component-Level Splitting:** Iterates through bounding boxes, computes the local `xheight` via `GetXheightForCC()` [src/textord/devanagari_processing.cpp:172-175](), and excises the horizontal headline connecting characters so individual graphemes can be segmented.

Sources: [src/textord/devanagari_processing.cpp:40-168]()

---

## LSTM-Specific Preprocessing & Auto-Inversion

The LSTM recognition engine requires normalized line images and performs automatic photometric inversion detection when background/foreground assumptions fail.

### Auto-Inversion Logic
Controlled by the `invert_threshold` parameter (default `0.7`) [src/ccmain/tesseractclass.cpp:71-73](), the LSTM recognizer evaluates recognition confidence statistics (`OutputStats()`). If the mean output confidence falls below the threshold, it inverts the image (`pixInvert()`) and reruns forward propagation to check if light text on a dark background was provided.

Sources: [src/ccmain/tesseractclass.cpp:71-73]()

---

## Integration with OCR Pipeline

`ImageThresholder` acts as the bridge between raw user input and internal data structures managed by `TessBaseAPI`.

```mermaid
sequenceDiagram
    participant User
    participant API as TessBaseAPI
    participant Thresh as ImageThresholder
    participant Pipeline as OCR / Layout Analysis
    
    User->>API: SetImage(pix) or SetImage(bytes)
    API->>Thresh: SetImage(pix)
    Note over Thresh: Clones input, strips colormap,<br/>stores pix_ and depth dimensions
    
    User->>API: SetRectangle(l, t, w, h)
    API->>Thresh: SetRectangle(l, t, w, h)
    
    User->>API: Recognize() / AnalyseLayout()
    API->>Thresh: Threshold(&pix_binary)
    Thresh->>API: Return binary Pix ROI
    API->>Pipeline: Pass binary Pix & greyscale ROI
```

Sources: [src/api/baseapi.cpp:160-184](), [src/api/baseapi.cpp:500-563](), [src/ccmain/thresholder.cpp:38-421]()

---

## Summary

The image preprocessing pipeline standardizes image inputs through `ImageThresholder` [src/ccmain/thresholder.h:45]() and supporting utility classes. Key capabilities include:
* Multi-format input conversion for binary, grayscale, and 24/32-bit color raw or `Pix` inputs [src/ccmain/thresholder.cpp:64-180]().
* Multiple binarization strategies ranging from legacy Otsu (`OtsuThreshold` [src/ccstruct/otsuthr.cpp:35]()) to Leptonica adaptive Otsu and Sauvola.
* Specialized Indic script preparation via `ShiroRekhaSplitter` [src/textord/devanagari_processing.cpp:40]() to split Devanagari shirorekhas.
* Resolution management and rectangle cropping to support multi-region analysis without memory duplication.

Sources: [src/ccmain/thresholder.h:45-201](), [src/ccmain/thresholder.cpp:1-421](), [src/textord/devanagari_processing.cpp:40-168]()

---

# Page: Page Layout Analysis

# Page Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/pagesegmain.cpp](src/ccmain/pagesegmain.cpp)
- [src/ccstruct/werd.cpp](src/ccstruct/werd.cpp)
- [src/ccstruct/werd.h](src/ccstruct/werd.h)
- [src/lstm/stridemap.cpp](src/lstm/stridemap.cpp)
- [src/textord/alignedblob.cpp](src/textord/alignedblob.cpp)
- [src/textord/alignedblob.h](src/textord/alignedblob.h)
- [src/textord/blkocc.h](src/textord/blkocc.h)
- [src/textord/ccnontextdetect.cpp](src/textord/ccnontextdetect.cpp)
- [src/textord/cjkpitch.cpp](src/textord/cjkpitch.cpp)
- [src/textord/colfind.cpp](src/textord/colfind.cpp)
- [src/textord/colpartition.cpp](src/textord/colpartition.cpp)
- [src/textord/colpartition.h](src/textord/colpartition.h)
- [src/textord/colpartitiongrid.cpp](src/textord/colpartitiongrid.cpp)
- [src/textord/colpartitiongrid.h](src/textord/colpartitiongrid.h)
- [src/textord/colpartitionset.cpp](src/textord/colpartitionset.cpp)
- [src/textord/colpartitionset.h](src/textord/colpartitionset.h)
- [src/textord/drawtord.cpp](src/textord/drawtord.cpp)
- [src/textord/drawtord.h](src/textord/drawtord.h)
- [src/textord/edgblob.cpp](src/textord/edgblob.cpp)
- [src/textord/edgblob.h](src/textord/edgblob.h)
- [src/textord/fpchop.cpp](src/textord/fpchop.cpp)
- [src/textord/fpchop.h](src/textord/fpchop.h)
- [src/textord/gap_map.cpp](src/textord/gap_map.cpp)
- [src/textord/gap_map.h](src/textord/gap_map.h)
- [src/textord/imagefind.cpp](src/textord/imagefind.cpp)
- [src/textord/imagefind.h](src/textord/imagefind.h)
- [src/textord/makerow.cpp](src/textord/makerow.cpp)
- [src/textord/makerow.h](src/textord/makerow.h)
- [src/textord/oldbasel.cpp](src/textord/oldbasel.cpp)
- [src/textord/oldbasel.h](src/textord/oldbasel.h)
- [src/textord/pithsync.cpp](src/textord/pithsync.cpp)
- [src/textord/pithsync.h](src/textord/pithsync.h)
- [src/textord/pitsync1.cpp](src/textord/pitsync1.cpp)
- [src/textord/pitsync1.h](src/textord/pitsync1.h)
- [src/textord/scanedg.cpp](src/textord/scanedg.cpp)
- [src/textord/scanedg.h](src/textord/scanedg.h)
- [src/textord/strokewidth.cpp](src/textord/strokewidth.cpp)
- [src/textord/tabfind.cpp](src/textord/tabfind.cpp)
- [src/textord/tabfind.h](src/textord/tabfind.h)
- [src/textord/tablefind.cpp](src/textord/tablefind.cpp)
- [src/textord/tablefind.h](src/textord/tablefind.h)
- [src/textord/tablerecog.cpp](src/textord/tablerecog.cpp)
- [src/textord/tablerecog.h](src/textord/tablerecog.h)
- [src/textord/tabvector.cpp](src/textord/tabvector.cpp)
- [src/textord/tabvector.h](src/textord/tabvector.h)
- [src/textord/topitch.cpp](src/textord/topitch.cpp)
- [src/textord/topitch.h](src/textord/topitch.h)
- [src/textord/tordmain.cpp](src/textord/tordmain.cpp)
- [src/textord/tordmain.h](src/textord/tordmain.h)
- [src/textord/tospace.cpp](src/textord/tospace.cpp)
- [src/textord/tovars.cpp](src/textord/tovars.cpp)
- [src/textord/tovars.h](src/textord/tovars.h)
- [src/textord/underlin.cpp](src/textord/underlin.cpp)
- [src/textord/wordseg.cpp](src/textord/wordseg.cpp)
- [src/textord/wordseg.h](src/textord/wordseg.h)
- [src/wordrec/lm_pain_points.h](src/wordrec/lm_pain_points.h)
- [unittest/list_test.cc](unittest/list_test.cc)

</details>



## Purpose and Scope

Page Layout Analysis is the stage in Tesseract's OCR pipeline responsible for detecting and organizing the geometric structure of document images. This system segments the page into a hierarchy of regions—blocks, paragraphs, textlines, words, and character-level components—preparing the image for subsequent recognition. The layout analyzer determines reading order, detects text orientation and script direction, and handles complex page structures including columns, tables, and mixed content.

For information about paragraph detection, see [Paragraph Detection](#4.2.1). For orientation, script, and equation detection, see [Orientation, Script and Equation Detection](#4.2.2). For image preprocessing before layout analysis, see [Image Preprocessing](#4.1).

## Page Segmentation Modes

Tesseract supports multiple page segmentation modes (PSM) that control how the layout analyzer interprets document structure via `tessedit_pageseg_mode`.

| Mode | Enum Value | Description | Use Case |
|------|------------|-------------|----------|
| OSD_ONLY | 0 | Orientation and Script Detection only | Detect page orientation without OCR |
| AUTO_OSD | 1 | Automatic segmentation with OSD | General documents with unknown orientation |
| AUTO_ONLY | 2 | Automatic segmentation without OSD | Documents with known orientation |
| AUTO | 3 | Fully automatic segmentation (default) | Most common use case |
| SINGLE_COLUMN | 4 | Single column of text | Simple documents, articles |
| SINGLE_BLOCK_VERT_TEXT | 5 | Single vertical text block | Vertical CJK text |
| SINGLE_BLOCK | 6 | Single uniform block | Uniform text blocks |
| SINGLE_LINE | 7 | Treat image as single text line | Single line images |
| SINGLE_WORD | 8 | Treat image as single word | Word-level images |
| CIRCLE_WORD | 9 | Single word in a circle | Specialized layouts |
| SINGLE_CHAR | 10 | Single character | Character-level processing |
| SPARSE_TEXT | 11 | Sparse text, find as much as possible | Documents with irregular layout |
| SPARSE_TEXT_OSD | 12 | Sparse text with OSD | Sparse text with unknown orientation |
| RAW_LINE | 13 | Raw line, bypass layout analysis | Pre-segmented line images |

Sources: `[src/ccmain/pagesegmain.cpp:107-127]()`

## Layout Analysis Architecture and Code Mapping

The page layout engine bridges high-level document representations to concrete C++ subsystems such as `Tesseract::SegmentPage`, `ColumnFinder`, `TableFinder`, and `Textord`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PageImage["Raw Document Page"]
        Cols["ColumnsAndTables"]
        Lines["TextLinesAndRows"]
        Words["WordsAndBlobs"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SegFn["Tesseract::SegmentPage()<br/>src/ccmain/pagesegmain.cpp"]
        ColFinder["ColumnFinder<br/>src/textord/colfind.cpp"]
        TableFind["TableFinder<br/>src/textord/tablefind.cpp"]
        Textord["Textord<br/>src/textord/tordmain.cpp"]
        Makerow["MakeRowFromBlobs<br/>src/textord/makerow.cpp"]
        Werd["WERD<br/>src/ccstruct/werd.cpp"]
    end

    PageImage --> SegFn
    SegFn --> ColFinder
    ColFinder --> TableFind
    ColFinder --> Textord
    Textord --> Makerow
    Makerow --> Werd

    Cols -.-> ColFinder
    Lines -.-> Makerow
    Words -.-> Werd
```
Sources: `[src/ccmain/pagesegmain.cpp:101-175]`, `[src/textord/colfind.cpp:78-100]`, `[src/textord/makerow.cpp:130-153]()`

## Column Finding and Table Recognition

The `ColumnFinder` class (`[src/textord/colfind.cpp:78-100]()`) manages blob grids, filters noise, and groups partitions into columns (`[src/textord/colpartition.h:67-105]()`). It interacts with `TableFinder` (`[src/textord/tablefind.cpp:158-164]()`) to identify tabular regions, separating data cells from flowing text and structural rulings.

```mermaid
graph TB
    Setup["ColumnFinder::SetupAndFilterNoise"] --> Grid["Build part_grid_"]
    Grid --> ColPartitionSet["Create ColPartitionSets"]
    ColPartitionSet --> TableSearch["TableFinder::FindTables"]
    TableSearch --> TableRegions["Detect Table Cells & Rulings"]
    TableRegions --> FinalBlocks["Generate Final BLOCK_LIST"]
```
Sources: `[src/textord/colfind.cpp:151-166]`, `[src/textord/tablefind.cpp:158-164]()`

## Block Detection and Line Finding

Once columns and tables are established, Tesseract groups blobs into text lines and text blocks via `Textord` routines (`[src/textord/tordmain.cpp:160-161]()`). `Makerow` (`[src/textord/makerow.cpp:130-153]`) fits baselines and estimates x-heights.

```mermaid
graph LR
    InputBlocks["TO_BLOCK_LIST"] --> RowMaker["MakeRowFromBlobs"]
    RowMaker --> BaselineFit["Fit Spline / Straight Baselines"]
    BaselineFit --> XHeight["Compute X-Height & Line Spacing"]
    XHeight --> OutputRows["ROW_LIST & BLOCK_LIST"]
```
Sources: `[src/textord/makerow.cpp:130-153]`, `[src/textord/tordmain.cpp:160-161]()`

## Word Segmentation and Baseline Detection

Word segmentation relies on spacing statistics calculated per row (`[src/textord/tospace.cpp:45-100]()`). For proportional text, gaps are analyzed against thresholds (`max_nonspace`, `space_threshold`, `min_space`), while CJK scripts use specialized fixed-pitch models (`[src/textord/cjkpitch.cpp:20-30]()`).

Sources: `[src/textord/tospace.cpp:45-100]`, `[src/textord/cjkpitch.cpp:20-30]()`

## Paragraph Detection

Paragraph boundaries and reading-order adjustments are handled downstream from line finding. 

For complete details on paragraph and reading-order models, see [Paragraph Detection](#4.2.1).

Sources: `[src/api/baseapi.cpp:746-835]()`

## Orientation, Script and Equation Detection

Before full column partitioning, OSD and script identification inspect image properties to handle rotated or multi-script pages. Equation regions are isolated to prevent mathematical symbols from breaking standard text flows.

For complete details on OSD structures and equation region detection, see [Orientation, Script and Equation Detection](#4.2.2).

Sources: `[src/ccmain/pagesegmain.cpp:137-144]()`

---

# Page: Paragraph Detection

# Paragraph Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/equationdetect.h](src/ccmain/equationdetect.h)
- [src/ccmain/paragraphs.cpp](src/ccmain/paragraphs.cpp)
- [src/ccmain/paragraphs.h](src/ccmain/paragraphs.h)
- [src/ccmain/paragraphs_internal.h](src/ccmain/paragraphs_internal.h)
- [unittest/paragraphs_test.cc](unittest/paragraphs_test.cc)

</details>



## Purpose and Scope
Paragraph detection in Tesseract OCR is responsible for analyzing sequenced text lines within a page block, determining reading order, classifying lines as paragraph starts or continuations, identifying list items, and fitting paragraph indentation models (such as left-aligned, right-aligned, centered, or indented). This stage bridges geometric page layout analysis and structured text output. The core implementation resides in `src/ccmain/paragraphs.cpp` [src/ccmain/paragraphs.cpp:1-17], supported by data structures defined in `src/ccmain/paragraphs.h` [src/ccmain/paragraphs.h:1-105] and internal evaluation helpers in `src/ccmain/paragraphs_internal.h` [src/ccmain/paragraphs_internal.h:1-307].

---

## Core Data Structures

Paragraph detection relies on lightweight abstractions that decouple text-line geometry and content from full Tesseract OCR block representations. This design facilitates testing independent of the recognition engine [unittest/paragraphs_test.cc:1-24].

### `RowInfo`
The `RowInfo` class captures all necessary information about a single text line required by the paragraph detector [src/ccmain/paragraphs.h:38-76].

```cpp
class RowInfo {
public:
  std::string text;
  bool ltr;
  bool has_leaders;
  bool has_drop_cap;
  int pix_ldistance;
  int pix_rdistance;
  float pix_xheight;
  int average_interword_space;
  int num_words;
  TBOX lword_box;
  TBOX rword_box;
  std::string lword_text;
  std::string rword_text;
  bool lword_indicates_list_item;
  bool lword_likely_starts_idea;
  bool lword_likely_ends_idea;
  // ... right word attributes ...
};
```

### `RowScratchRegisters` and `LineHypothesis`
During the detection process, each row is wrapped in a `RowScratchRegisters` instance [src/ccmain/paragraphs_internal.h:95-177] which tracks a collection of `LineHypothesis` objects [src/ccmain/paragraphs_internal.h:73-87]. A `LineHypothesis` combines a `LineType` enum with a pointer to a `ParagraphModel` [src/ccmain/paragraphs_internal.h:73-87].

* **`LineType` Enum**:
  * `LT_START` (`'S'`): First line of a paragraph [src/ccmain/paragraphs_internal.h:49].
  * `LT_BODY` (`'C'`): Continuation line of a paragraph [src/ccmain/paragraphs_internal.h:50].
  * `LT_UNKNOWN` (`'U'`): No strong structural clues [src/ccmain/paragraphs_internal.h:51].
  * `LT_MULTIPLE` (`'M'`): Matches both start and body criteria [src/ccmain/paragraphs_internal.h:52].

* **Special "Crown" Models**:
  Un-indented opening paragraphs in body text are tracked using special weak paragraph models (`kCrownLeft` and `kCrownRight`) to maintain continuity with subsequent indented paragraphs [src/ccmain/paragraphs_internal.h:66-67].

Sources: [src/ccmain/paragraphs.h:38-76](), [src/ccmain/paragraphs_internal.h:48-87](), [src/ccmain/paragraphs_internal.h:95-177]()

---

## Architectural Mapping: Natural Language Concepts to Code Entities

The following diagram maps high-level typographic and textual concepts (natural language space) to the corresponding Tesseract classes and functions (code entity space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ParagraphStartLine"]
        B["ContinuationLine"]
        C["IndentationAndJustification"]
        D["ListItemBullet"]
    end

    subgraph "CodeEntitySpace"
        E["RowInfo::lword_likely_starts_idea"]
        F["LineType::LT_START"]
        G["RowScratchRegisters"]
        H["ParagraphModel"]
        I["AsciiLikelyListItem"]
        J["LeftWordAttributes"]
    end

    A --> E
    A --> F
    B --> G
    C --> H
    D --> I
    D --> J
```
Sources: [src/ccmain/paragraphs.h:38-76](), [src/ccmain/paragraphs_internal.h:33-87](), [src/ccmain/paragraphs_internal.h:95-177]()

---

## Algorithm Execution and Data Flow

The paragraph detection algorithm operates via public overloads of `DetectParagraphs` [src/ccmain/paragraphs.h:88-100]. The primary entry point accepts a block iterator, extracts row information into `RowInfo` structures, infers line attributes, forms hypotheses, selects the optimal paragraph layout, and commits the resulting `PARA` structures back to the page layout hierarchy.

```mermaid
graph TD
    subgraph "ExecutionFlow"
        S1["MutableIterator block_start"] --> S2["Extract RowInfo vector"]
        S2 --> S3["LeftWordAttributes & RightWordAttributes"]
        S3 --> S4["DetectParagraphs debug_level, row_infos, row_owners, paragraphs, models"]
        S4 --> S5["RowScratchRegisters Initialization"]
        S5 --> S6["Hypothesis Generation & Elimination"]
        S6 --> S7["Commit to ROW and BLOCK structures"]
    end
```
Sources: [src/ccmain/paragraphs.h:88-100](), [src/ccmain/paragraphs.cpp:1-100]()

---

## Key Functions and Methods

### Public API Overloads
* `DetectParagraphs(int debug_level, std::vector<RowInfo> *row_infos, std::vector<PARA *> *row_owners, PARA_LIST *paragraphs, std::vector<ParagraphModel *> *models)`: Core algorithmic engine taking raw row descriptions [src/ccmain/paragraphs.h:88-91].
* `DetectParagraphs(int debug_level, bool after_text_recognition, const MutableIterator *block_start, std::vector<ParagraphModel *> *models)`: Wrapper that extracts line data from a block iterator and persists paragraph assignments [src/ccmain/paragraphs.h:99-100].

### Attribute Helpers
* `LeftWordAttributes(...)`: Evaluates whether the leftmost word indicates a list item, starts an idea (e.g., capitalized or bulleted), or ends an idea [src/ccmain/paragraphs_internal.h:43-46].
* `RightWordAttributes(...)`: Evaluates right-side word attributes for right-to-left or right-aligned text blocks [src/ccmain/paragraphs_internal.h:39-41].
* `AsciiLikelyListItem(const std::string &word)`: Determines if an ASCII token represents a list bullet or numbering sequence [src/ccmain/paragraphs_internal.h:33-35].

Sources: [src/ccmain/paragraphs.h:88-100](), [src/ccmain/paragraphs_internal.h:33-46]()

---

## Testing Infrastructure

Paragraph detection correctness is rigorously verified via dedicated unit tests in `unittest/paragraphs_test.cc` [unittest/paragraphs_test.cc:1-174]. These tests convert monospace ASCII trial text into synthetic `RowInfo` objects using `AsciiToRowInfo` [unittest/paragraphs_test.cc:50-93] and evaluate breakpoint accuracy against ground truth using `EvaluateParagraphDetection` [unittest/paragraphs_test.cc:106-149].

Sources: [unittest/paragraphs_test.cc:1-174]()

---

# Page: Orientation, Script and Equation Detection

# Orientation, Script and Equation Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/equationdetect.cpp](src/ccmain/equationdetect.cpp)
- [src/ccmain/osdetect.cpp](src/ccmain/osdetect.cpp)
- [src/ccmain/recogtraining.cpp](src/ccmain/recogtraining.cpp)

</details>



This page documents the Orientation, Script and Equation Detection (OSD) subsystem within Tesseract's Page Layout Analysis pipeline. This subsystem is responsible for determining page orientation (0, 90, 180, or 270 degrees), identifying the underlying writing script of text blobs, and detecting mathematical equation regions to segregate them from standard text blocks.

---

## 1. Orientation and Script Detection (OSD)

Orientation and Script Detection analyzes connected components after removing non-text regions (such as horizontal/vertical lines and embedded images) to establish the primary page orientation and script type.

### Core Data Structures and Functions

The primary data structure for OSD is `OSResults`, which accumulates scores for the four possible orientations and various scripts (`src/ccmain/osdetect.cpp:51-143`):

- `orientations[4]`: Stores cumulative evaluation scores for 0, 90, 180, and 270 degrees.
- `scripts_na[4][kMaxNumberOfScripts]`: Two-dimensional array storing script scores across each orientation.
- `update_best_orientation()`: Computes the top orientation and calculates orientation confidence (`oconfidence`) from the difference between the top two scores [src/ccmain/osdetect.cpp:51-71]().
- `update_best_script(int orientation)`: Determines the dominant script for a given orientation and calculates script confidence (`sconfidence`) [src/ccmain/osdetect.cpp:78-99]().

The top-level entry point for OSD execution is `orientation_and_script_detection()` [src/ccmain/osdetect.cpp:176-198](). It relies on `remove_nontext_regions()` to strip lines and pictures via `LineFinder::FindAndRemoveLines` and `ImageFind::FindImages` before component analysis [src/ccmain/osdetect.cpp:147-171]().

### OSD Architecture Diagram

```mermaid
graph TD
    InputImage["Input Image Binary Pix"] --> RemoveNonText["remove_nontext_regions()"]
    RemoveNonText --> LineRemoval["LineFinder::FindAndRemoveLines()"]
    RemoveNonText --> ImageRemoval["ImageFind::FindImages()"]
    RemoveNonText --> CompFind["textord->find_components()"]
    CompFind --> OSDProc["orientation_and_script_detection()"]
    OSDProc --> Results["OSResults Structure"]
    Results --> EvalOrient["OSResults::update_best_orientation()"]
    Results --> EvalScript["OSResults::update_best_script()"]
    
    subclass CodeSpace
        RemoveNonText
        LineRemoval
        ImageRemoval
        OSDProc
        Results
        EvalOrient
        EvalScript
    end
```
Sources: `src/ccmain/osdetect.cpp:51-198`, `include/tesseract/osdetect.h`

---

## 2. Equation Region Detection

Equation region detection identifies mathematical expressions on a page, marking them with specialized bounding block types (`PT_EQUATION`) so that standard text recognition rules do not misinterpret math symbols and special characters.

### Core Class: `EquationDetect`

The equation detection engine is managed by the `EquationDetect` class (`src/ccmain/equationdetect.cpp:98-119`). It instantiates an internal, dedicated Tesseract instance (`equ_tesseract_`) initialized with an equation-specific traineddata component (`equ.traineddata`) [src/ccmain/equationdetect.cpp:107]().

Key methods in `EquationDetect`:
- `EquationDetect(const char *equ_datapath, const char *equ_name)`: Constructor that initializes the internal `equ_tesseract_` with `OEM_TESSERACT_ONLY` [src/ccmain/equationdetect.cpp:98-115]().
- `LabelSpecialText(TO_BLOCK *to_block)`: Resets special text markers (`BSTT_NONE`) for blobs inside a block before specialized classification [src/ccmain/equationdetect.cpp:129-146]().
- `IdentifySpecialText(BLOBNBOX *blobnbox, const int height_th)`: Normalizes individual blobs, passes them to both the language classifier and the equation classifier (`equ_tesseract_.AdaptiveClassifier` vs `lang_tesseract_->AdaptiveClassifier`), and assigns special text types based on rating comparisons [src/ccmain/equationdetect.cpp:148-181]().

### Equation Detection Architecture Diagram

```mermaid
graph TD
    BlockInput["TO_BLOCK Input Data"] --> LabelSpec["EquationDetect::LabelSpecialText()"]
    LabelSpec --> IterateBlobs["Iterate BLOBNBOX_LIST"]
    IterateBlobs --> IdentifySpec["EquationDetect::IdentifySpecialText()"]
    IdentifySpec --> NormalizeBlob["TBLOB::PolygonalCopy & Normalize()"]
    NormalizeBlob --> EquClass["equ_tesseract_.AdaptiveClassifier()"]
    NormalizeBlob --> LangClass["lang_tesseract_->AdaptiveClassifier()"]
    EquClass --> CompareRatings["Compare BLOB_CHOICE Ratings"]
    LangClass --> CompareRatings
    CompareRatings --> MarkEquation["Assign PT_EQUATION / Special Text Type"]

    subclass CodeSpace
        LabelSpec
        IdentifySpec
        NormalizeBlob
        EquClass
        LangClass
        CompareRatings
        MarkEquation
    end
```
Sources: `src/ccmain/equationdetect.cpp:98-181`, `include/tesseract/equationdetect.h`

---

# Page: Recognition Engines Overview

# Recognition Engines Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/control.cpp](src/ccmain/control.cpp)
- [src/ccmain/docqual.cpp](src/ccmain/docqual.cpp)
- [src/ccmain/fixspace.cpp](src/ccmain/fixspace.cpp)
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/output.cpp](src/ccmain/output.cpp)
- [src/ccmain/reject.cpp](src/ccmain/reject.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)

</details>



## Purpose and Scope

This page provides an overview of Tesseract's recognition engines, their selection mechanisms via `OcrEngineMode`, and the dual-engine architecture coordinating LSTM neural networks and legacy feature-based classifiers. It details the runtime control loops implemented in `src/ccmain/control.cpp` and `src/ccmain/tesseractclass.cpp`. For detailed implementation of the LSTM engine, see [LSTM Recognition Engine](#4.4); for the legacy classifier, see [Adaptive Classifier](#4.6).

Sources: `[src/ccmain/tesseractclass.h:1-50]`, `[src/ccmain/control.cpp:1-50]`

## Recognition Engine Types

Tesseract supports two fundamentally different recognition engines that can operate independently or in combination:

### LSTM Engine (`LSTMRecognizer`)

The **LSTM Engine** uses Long Short-Term Memory neural networks to recognize text at the line level. It produces a sequence of character probabilities across timesteps which are decoded using beam search.

| Component | Class / Symbol | Purpose |
|-----------|----------------|---------|
| **Recognizer** | `LSTMRecognizer` | Top-level LSTM recognition orchestrator `[src/lstm/lstmrecognizer.h:51-55]()` |
| **Decoder** | `RecodeBeamSearch` | Beam search decoder for output sequences `[src/lstm/recodebeam.h:1-50]()` |
| **Network** | `Network` / `Series` | Neural network layer hierarchy `[src/lstm/lstmrecognizer.h:95-115]()` |
| **Recoder** | `UnicharCompress` | Handles unicharset compression and CJK recoding `[src/lstm/lstmrecognizer.h:195-200]()` |

Sources: `[src/lstm/lstmrecognizer.h:49-114]`, `[src/lstm/lstmrecognizer.cpp:55-72]`

### Legacy Engine (`Wordrec` / `Classify`)

The **Legacy Engine** segments text into individual blobs/characters, extracts geometric features (pico/outline features), and matches them against prototype templates using integer math.

| Component | Class / Symbol | Purpose |
|-----------|----------------|---------|
| **Classifier** | `Classify` | Main feature extraction and adaptive matcher base `[src/ccmain/tesseractclass.h:96-100]()` |
| **Word Recognizer** | `Wordrec` | Chopping, seam finding, and segmentation search `[src/ccmain/tesseractclass.h:98-100]()` |
| **Matcher** | `IntegerMatcher` | Fast integer prototype matching `[src/ccmain/tessedit.cpp:35-38]()` |

Sources: `[src/ccmain/tesseractclass.h:96-102]`, `[src/ccmain/tessedit.cpp:34-38]`

## OcrEngineMode Enumeration

The `OcrEngineMode` enum controls which recognition engines are loaded and executed during runtime initialization inside `Tesseract::init_tesseract_lang_data` `[src/ccmain/tessedit.cpp:76-178]`.

Title: "OcrEngineMode Resolution Logic"
```mermaid
graph TB
    OEM_DEFAULT["OEM_DEFAULT"] --> CheckLSTM{"mgr->IsLSTMAvailable()"}
    CheckLSTM -->|"Yes"| CheckBase{"mgr->IsBaseAvailable()"}
    CheckLSTM -->|"No"| SetLegacy["tessedit_ocr_engine_mode = OEM_TESSERACT_ONLY"]
    CheckBase -->|"Yes"| SetCombined["tessedit_ocr_engine_mode = OEM_TESSERACT_LSTM_COMBINED"]
    CheckBase -->|"No"| SetLSTMOnly["tessedit_ocr_engine_mode = OEM_LSTM_ONLY"]
    
    OEM_LSTM_ONLY["OEM_LSTM_ONLY"] --> LoadLSTM["Load LSTM Network Component"]
    OEM_TESSERACT_ONLY["OEM_TESSERACT_ONLY"] --> LoadLegacy["Load Legacy Matcher / Dict"]
    OEM_TESSERACT_LSTM_COMBINED["OEM_TESSERACT_LSTM_COMBINED"] --> LoadBoth["Load Both Engines"]
```
Sources: `[src/ccmain/tessedit.cpp:98-110]`, `[src/ccmain/tesseractclass.cpp:119-123]`

## Control Loop and Word Processing (`control.cpp`)

The core execution loop for processing pages and words is orchestrated by methods in `src/ccmain/control.cpp` and `src/ccmain/tesseractclass.h`. When a page is ready for recognition, `Tesseract::SetupAllWordsPassN` prepares word data structures `[src/ccmain/control.cpp:148-165]`.

Title: "Recognition Control Flow and Code Entities"
```mermaid
graph TB
    Start["Tesseract::recog_all_words()"] --> Setup["Tesseract::SetupAllWordsPassN()"]
    Setup --> Loop["For each WordData"]
    Loop --> SetupPass["Tesseract::SetupWordPassN()"]
    SetupPass --> CheckEngine{"lstm_recognizer_ == nullptr?"}
    CheckEngine -->|"No (LSTM Active)"| RunLSTM["classify_word_and_language(1, ...)"]
    CheckEngine -->|"Yes (Legacy Active)"| RunLegacy["classify_word_and_language(2, ...)"]
    RunLSTM --> RecogInteractive["Tesseract::recog_interactive()"]
    RunLegacy --> RecogInteractive
    RecogInteractive --> QualityMetrics["Tesseract::word_char_quality()"]
```
Sources: `[src/ccmain/control.cpp:64-103]`, `[src/ccmain/control.cpp:148-177]`

### Word Setup and Pass Management

The function `Tesseract::SetupWordPassN` configures individual `WordData` objects depending on whether it is Pass 1 or Pass 2 `[src/ccmain/control.cpp:168-177]`:

* **Pass 1**: Invokes `word->word->SetupForRecognition(...)` using parameters like `tessedit_ocr_engine_mode` `[src/ccmain/control.cpp:170-173]`.
* **Pass 2**: Resets constraints and adjusts x-height properties if uninitialized `[src/ccmain/control.cpp:174-177]`.

Interactive debugging or single-word evaluation uses `Tesseract::recog_interactive`, which wraps `WordData` and routes execution through `classify_word_and_language` `[src/ccmain/control.cpp:78-88]`.

Sources: `[src/ccmain/control.cpp:78-103]`, `[src/ccmain/control.cpp:168-177]`

## Configuration and Parameter Integration

Language-specific configuration and parameter overrides are loaded during initialization via `Tesseract::read_config_file` `[src/ccmain/tessedit.cpp:46-64]`. The routine checks standard paths under `tessdata/configs/` and `tessdata/tessconfigs/`, applying variables using `ParamUtils::ReadParamsFile` `[src/ccmain/tessedit.cpp:46-64]`.

Sources: `[src/ccmain/tessedit.cpp:43-64]`, `[src/ccmain/tesseractclass.cpp:53-125]`

## Summary

Tesseract's recognition infrastructure balances modular engine selection with robust control loops:
* `OcrEngineMode` dictates whether `LSTMRecognizer`, legacy feature classifiers, or both are instantiated `[src/ccmain/tessedit.cpp:98-110]`.
* `control.cpp` manages multi-pass word setup (`Tesseract::SetupAllWordsPassN`) and interactive recognition (`Tesseract::recog_interactive`) `[src/ccmain/control.cpp:64-103]`.
* Instance data isolation inside `Tesseract` (`[src/ccmain/tesseractclass.h:1-11]`) ensures thread safety when running parallel recognition instances.

Sources: `[src/ccmain/tesseractclass.h:1-15]`, `[src/ccmain/control.cpp:64-103]`, `[src/ccmain/tessedit.cpp:76-111]`

---

# Page: LSTM Recognition Engine

# LSTM Recognition Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/intsimdmatrix.cpp](src/arch/intsimdmatrix.cpp)
- [src/arch/intsimdmatrix.h](src/arch/intsimdmatrix.h)
- [src/arch/intsimdmatrixavx2.cpp](src/arch/intsimdmatrixavx2.cpp)
- [src/arch/intsimdmatrixneon.cpp](src/arch/intsimdmatrixneon.cpp)
- [src/arch/intsimdmatrixsse.cpp](src/arch/intsimdmatrixsse.cpp)
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/par_control.cpp](src/ccmain/par_control.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/ccutil/helpers.h](src/ccutil/helpers.h)
- [src/ccutil/unicharmap.h](src/ccutil/unicharmap.h)
- [src/classify/shapetable.cpp](src/classify/shapetable.cpp)
- [src/classify/shapetable.h](src/classify/shapetable.h)
- [src/lstm/convolve.cpp](src/lstm/convolve.cpp)
- [src/lstm/convolve.h](src/lstm/convolve.h)
- [src/lstm/fullyconnected.cpp](src/lstm/fullyconnected.cpp)
- [src/lstm/fullyconnected.h](src/lstm/fullyconnected.h)
- [src/lstm/functions.cpp](src/lstm/functions.cpp)
- [src/lstm/functions.h](src/lstm/functions.h)
- [src/lstm/generate_lut.py](src/lstm/generate_lut.py)
- [src/lstm/input.cpp](src/lstm/input.cpp)
- [src/lstm/input.h](src/lstm/input.h)
- [src/lstm/lstm.cpp](src/lstm/lstm.cpp)
- [src/lstm/lstm.h](src/lstm/lstm.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)
- [src/lstm/maxpool.cpp](src/lstm/maxpool.cpp)
- [src/lstm/maxpool.h](src/lstm/maxpool.h)
- [src/lstm/network.cpp](src/lstm/network.cpp)
- [src/lstm/network.h](src/lstm/network.h)
- [src/lstm/networkio.cpp](src/lstm/networkio.cpp)
- [src/lstm/networkio.h](src/lstm/networkio.h)
- [src/lstm/parallel.cpp](src/lstm/parallel.cpp)
- [src/lstm/parallel.h](src/lstm/parallel.h)
- [src/lstm/plumbing.cpp](src/lstm/plumbing.cpp)
- [src/lstm/plumbing.h](src/lstm/plumbing.h)
- [src/lstm/reconfig.cpp](src/lstm/reconfig.cpp)
- [src/lstm/reconfig.h](src/lstm/reconfig.h)
- [src/lstm/reversed.cpp](src/lstm/reversed.cpp)
- [src/lstm/reversed.h](src/lstm/reversed.h)
- [src/lstm/series.h](src/lstm/series.h)
- [src/lstm/weightmatrix.cpp](src/lstm/weightmatrix.cpp)
- [src/lstm/weightmatrix.h](src/lstm/weightmatrix.h)
- [unittest/fullyconnected_test.cc](unittest/fullyconnected_test.cc)
- [unittest/intsimdmatrix_test.cc](unittest/intsimdmatrix_test.cc)
- [unittest/lstm_layer_test.cc](unittest/lstm_layer_test.cc)

</details>



## Purpose and Scope

The LSTM Recognition Engine is Tesseract's neural network-based character recognition system. It uses Long Short-Term Memory (LSTM) networks to recognize text from preprocessed line images, producing sequences of character hypotheses with associated confidence scores. This document covers the network layer hierarchy, forward propagation, weight matrix representations, SIMD optimizations, and CTC beam decoding.

For information about the legacy feature-based recognition engine, see [RecodeBeamSearch Decoder](#4.5). For training LSTM models, see [LSTM Training](#5.2). For page layout analysis that precedes recognition, see [Image Preprocessing](#4.1).

---

## Architecture Overview

The LSTM Recognition Engine consists of three primary layers: `LSTMRecognizer` (`[src/lstm/lstmrecognizer.h]()`) orchestrates recognition, the `Network` hierarchy (`[src/lstm/network.h]()`) processes images to produce character probabilities, and `RecodeBeamSearch` (`[src/lstm/recodebeam.h]()`) decodes network outputs into text using beam search with optional dictionary constraints.

**High-Level Architecture and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputImage["Preprocessed Line Image"]
        NeuralNet["LSTM Neural Network"]
        BeamDecoder["CTC Beam Search Decoder"]
        DictModel["Dictionary Word Constraints"]
    end

    subgraph "Code Entity Space"
        ImageData["ImageData / Input<br/>[src/lstm/input.cpp]()"]
        NetworkClass["Network / Series<br/>[src/lstm/network.cpp]()"]
        RecodeSearch["RecodeBeamSearch<br/>[src/lstm/recodebeam.cpp]()"]
        DictClass["Dict<br/>[src/dict/dict.h]()"]
        Recognizer["LSTMRecognizer<br/>[src/lstm/lstmrecognizer.cpp]()"]
    end

    InputImage --> ImageData
    NeuralNet --> NetworkClass
    BeamDecoder --> RecodeSearch
    DictModel --> DictClass
    
    ImageData --> Recognizer
    Recognizer --> NetworkClass
    Recognizer --> RecodeSearch
    Recognizer --> DictClass
```

Sources: [src/lstm/lstmrecognizer.h:51-275](), [src/lstm/recodebeam.h:92-271](), [src/lstm/lstmrecognizer.cpp:245-292]()

---

## Core Components

### LSTMRecognizer Class

The `LSTMRecognizer` class (`[src/lstm/lstmrecognizer.h:51]`) is the top-level interface for LSTM-based recognition. It manages the neural network, handles image preprocessing, and coordinates the decoding process.

**Key Members and Methods**

| Member | Type | Purpose |
|--------|------|---------|
| `network_` | `Network*` | LSTM neural network for character classification (`[src/lstm/network.h]()`) |
| `recoder_` | `UnicharCompress` | Encodes/decodes characters to/from network output space (`[src/lstm/unicharcompress.h]()`) |
| `dict_` | `Dict*` | Optional dictionary for word validation (`[src/dict/dict.h]()`) |
| `search_` | `RecodeBeamSearch*` | Beam search decoder (`[src/lstm/recodebeam.h]()`) |
| `null_char_` | `int` | Index of the null (CTC blank) character (`[src/lstm/lstmrecognizer.h:60]`) |
| `ccutil_` | `CCUtil` | Contains the `UNICHARSET` (`[src/ccutil/ccutil.h]()`) |

| Method | Purpose |
|--------|---------|
| `Load()` | Loads trained model from traineddata file (`[src/lstm/lstmrecognizer.cpp:75-112]()`) |
| `RecognizeLine()` | Recognizes a line image, returns `WERD_RES` list (`[src/lstm/lstmrecognizer.cpp:245-292]()`) |
| `DeSerialize()` | Reads model from file (`[src/lstm/lstmrecognizer.cpp:155-210]()`) |
| `LoadDictionary()` | Loads optional dictionary for beam search (`[src/lstm/lstmrecognizer.cpp]()`) |

Sources: [src/lstm/lstmrecognizer.h:51-275](), [src/lstm/lstmrecognizer.cpp:50-243](), [src/ccmain/tessedit.cpp:166-178]()

---

## Network Layer Hierarchy and Forward Propagation

### Network Layer Structure

Tesseract's neural network is built using a composite design pattern rooted in the abstract `Network` class (`[src/lstm/network.h]()`). Layers are organized hierarchically, most notably via the `Series` class (`[src/lstm/series.h]()`), which manages sequential containers of layers.

**Network Layer Hierarchy Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        BaseLayer["Base Network Layer"]
        SequentialSeries["Series Container Layer"]
        ConvolutionLayer["Convolutional Layer"]
        RecurrentLSTM["LSTM Recurrent Layer"]
        FullyConnected["Fully Connected / Softmax Layer"]
    end

    subgraph "Code Entity Space"
        NetworkBase["Network<br/>[src/lstm/network.h]()"]
        SeriesContainer["Series<br/>[src/lstm/series.h]()"]
        ConvolveLayer["Convolve<br/>[src/lstm/convolve.cpp]()"]
        LSTMLayer["LSTM / SubLSTM<br/>[src/lstm/lstm.cpp]()"]
        FCSoftmax["FullyConnected / Softmax<br/>[src/lstm/fullyconnected.cpp]()"]
    end

    BaseLayer --> NetworkBase
    SequentialSeries --> SeriesContainer
    ConvolutionLayer --> ConvolveLayer
    RecurrentLSTM --> LSTMLayer
    FullyConnected --> FCSoftmax

    SeriesContainer --> ConvolveLayer
    SeriesContainer --> LSTMLayer
    SeriesContainer --> FCSoftmax
```

Sources: [src/lstm/network.cpp:1-87](), [src/lstm/series.h](), [src/lstm/lstm.h]()

### Forward Propagation and NetworkIO

Data flows through the network layers wrapped in `NetworkIO` objects (`[src/lstm/networkio.h]()`), which represent 3D tensors or 2D activation arrays across timesteps (`width`) and feature dimensions (`num_features`).

```mermaid
flowchart TD
    InputData["NetworkIO inputs<br/>[src/lstm/networkio.h]()"] --> Layer1["Series::Forward()<br/>[src/lstm/series.cpp]()"]
    Layer1 --> Convolve["Convolve::Forward()<br/>[src/lstm/convolve.cpp]()"]
    Convolve --> LSTM["LSTM::Forward()<br/>[src/lstm/lstm.cpp]()"]
    LSTM --> FullyConn["FullyConnected::Forward()<br/>[src/lstm/fullyconnected.cpp]()"]
    FullyConn --> Softmax["Softmax::Forward()<br/>[src/lstm/fullyconnected.cpp]()"]
    Softmax --> OutputData["NetworkIO outputs<br/>Probability distribution per timestep"]
```

Sources: [src/lstm/network.cpp:1-100](), [src/lstm/networkio.h](), [src/lstm/series.h]()

---

## Weight Matrices and SIMD Optimizations

### WeightMatrix Implementation

Neural network layers such as fully connected and LSTM gates rely heavily on matrix-vector multiplications managed by `WeightMatrix` (`[src/lstm/weightmatrix.h]()`). Weights can be stored in floating-point precision (`TFloat`, configurable as float or double via `FAST_FLOAT`) or converted to 8-bit signed integers (`int8_t`) for high-performance integer inference modes (`TF_INT_MODE`) (`[src/lstm/weightmatrix.cpp:183-193]()`).

```mermaid
graph LR
    WeightsFloat["GENERIC_2D_ARRAY<TFloat><br/>Floating-point weights"] --> ConvertMethod["WeightMatrix::ConvertToInt()<br/>[src/lstm/weightmatrix.cpp:183]()"]
    ConvertMethod --> WeightsInt["GENERIC_2D_ARRAY<int8_t><br/>8-bit quantized weights"]
    ConvertMethod --> ScalesVec["std::vector<TFloat><br/>Per-row scale factors"]
```

Sources: [src/lstm/weightmatrix.cpp:1-193](), [src/lstm/weightmatrix.h]()

### SIMD Acceleration Kernels

To accelerate matrix-vector multiplications during inference, Tesseract dispatches execution to SIMD-optimized kernels via `IntSimdMatrix` (`[src/arch/intsimdmatrix.h:64]()`). Depending on CPU capabilities detected at runtime by `SIMDDetect` (`[src/arch/simddetect.h]()`), specialized instructions are utilized:

- **SSE 4.1**: `intSimdMatrixSSE` (`[src/arch/intsimdmatrixsse.cpp]`)
- **AVX2 / FMA**: `intSimdMatrixAVX2` (`[src/arch/intsimdmatrixavx2.cpp]`)
- **ARM NEON**: `intSimdMatrixNEON` (`[src/arch/intsimdmatrixneon.cpp]`)
- **RISC-V Vector (RVV)**: `intSimdMatrixRVV`

```mermaid
graph TB
    Invocation["MatrixDotVector call<br/>[src/arch/intsimdmatrix.h:83]()"] --> DetectCPU["SIMDDetect::IsAVX2Available()<br/>[src/arch/simddetect.h]()"]
    
    DetectCPU -->|AVX2 Available| AVX2Kernel["intSimdMatrixAVX2<br/>[src/arch/intsimdmatrixavx2.cpp]()"]
    DetectCPU -->|SSE4.1 Available| SSEKernel["intSimdMatrixSSE<br/>[src/arch/intsimdmatrixsse.cpp]()"]
    DetectCPU -->|NEON Available| NEONKernel["intSimdMatrixNEON<br/>[src/arch/intsimdmatrixneon.cpp]()"]
    DetectCPU -->|Fallback| CppKernel["IntSimdMatrix::MatrixDotVector<br/>[src/arch/intsimdmatrix.cpp]()"]
```

Sources: [src/arch/intsimdmatrix.h:64-123](), [src/arch/intsimdmatrix.cpp](), [unittest/intsimdmatrix_test.cc:104-136]()

---

## CTC Decoding and RecodeBeamSearch

`RecodeBeamSearch` (`[src/lstm/recodebeam.h:92]()`) implements beam search decoding with Connectionist Temporal Classification (CTC) rules and optional dictionary constraints.

### CTC Decoding Rules

CTC allows the network to output repeated characters and null (blank) tokens. Decoding rules:
1. Collapse adjacent identical characters separated by nothing or non-blank.
2. Remove null characters.
3. Adjacent identical characters separated by a null token remain distinct.

Sources: [src/lstm/recodebeam.cpp:1-56](), [src/lstm/recodebeam.cpp:740-814]()

### Beam Organization and DecodeStep

Beams maintain top hypotheses (`kBeamWidths`) across timesteps, categorized by dictionary status and duplication state (`[src/lstm/recodebeam.cpp:31-33]()`, `[src/lstm/recodebeam.h:72-89]()`).

```mermaid
flowchart TD
    Start["RecodeBeamSearch::Decode()<br/>[src/lstm/recodebeam.cpp]()"] --> TimestepLoop["For each timestep t"]
    TimestepLoop --> ComputeTopN["ComputeTopN()<br/>Find top network outputs"]
    ComputeTopN --> DecodeStep["DecodeStep(t)<br/>[src/lstm/recodebeam.cpp:740]()"]
    DecodeStep --> ContinueCtx["ContinueContext()<br/>Extend existing beam paths"]
    ContinueCtx --> DictCheck{"Dictionary Enabled?"}
    DictCheck -->|Yes| DawgLookup["Check DAWG / Trie<br/>[src/dict/dawg.h]()"]
    DictCheck -->|No| NextTime
    DawgLookup --> NextTime["Advance Timestep"]
    NextTime --> MoreCheck{"More Timesteps?"}
    MoreCheck -->|Yes| TimestepLoop
    MoreCheck -->|No| Extract["ExtractBestPathAsWords()<br/>[src/lstm/recodebeam.cpp:567]()"]
```

Sources: [src/lstm/recodebeam.h:92-271](), [src/lstm/recodebeam.cpp:567-814]()

---

## Serialization and Model Loading

Models are stored in serialized `traineddata` bundles and accessed via `TessdataManager` (`[src/ccutil/tessdatamanager.h]()`). `LSTMRecognizer::Load` (`[src/lstm/lstmrecognizer.cpp:75-112]()`) extracts the LSTM component (`TESSDATA_LSTM`), deserializes network topologies via `Network::CreateFromFile` (`[src/lstm/network.cpp:191-211]()`), loads character sets, and sets up decoding components.

Sources: [src/lstm/lstmrecognizer.cpp:75-198](), [src/ccmain/tessedit.cpp:68-116]()

---

## Summary

The LSTM Recognition Engine integrates neural network forward propagation, optimized SIMD weight matrix math (`[src/arch/intsimdmatrix.h]()`), and CTC beam search decoding (`[src/lstm/recodebeam.cpp]()`) to convert preprocessed line images into recognized text.

Sources: [src/lstm/lstmrecognizer.h:51-275](), [src/lstm/lstmrecognizer.cpp:1-500](), [src/lstm/recodebeam.h:1-271](), [src/arch/intsimdmatrix.h:1-123]()

---

# Page: RecodeBeamSearch Decoder

# RecodeBeamSearch Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/altorenderer.cpp](src/api/altorenderer.cpp)
- [src/api/hocrrenderer.cpp](src/api/hocrrenderer.cpp)
- [src/api/pagerenderer.cpp](src/api/pagerenderer.cpp)
- [src/ccmain/ltrresultiterator.cpp](src/ccmain/ltrresultiterator.cpp)
- [src/ccmain/resultiterator.cpp](src/ccmain/resultiterator.cpp)
- [src/ccstruct/fontinfo.cpp](src/ccstruct/fontinfo.cpp)
- [src/ccstruct/fontinfo.h](src/ccstruct/fontinfo.h)
- [src/ccutil/bitvector.cpp](src/ccutil/bitvector.cpp)
- [src/ccutil/tessdatamanager.cpp](src/ccutil/tessdatamanager.cpp)
- [src/ccutil/tessdatamanager.h](src/ccutil/tessdatamanager.h)
- [src/ccutil/unicharcompress.cpp](src/ccutil/unicharcompress.cpp)
- [src/ccutil/unicharcompress.h](src/ccutil/unicharcompress.h)
- [src/dict/dawg.cpp](src/dict/dawg.cpp)
- [src/lstm/recodebeam.cpp](src/lstm/recodebeam.cpp)
- [src/lstm/recodebeam.h](src/lstm/recodebeam.h)
- [unittest/recoder_test.cc](unittest/recoder_test.cc)

</details>



## Purpose and Scope

The `RecodeBeamSearch` decoder performs CTC (Connectionist Temporal Classification) beam search decoding on LSTM neural network outputs to produce character sequences. It converts raw network activations into recognized text by searching through a lattice of possible character sequences while integrating dictionary constraints. This decoder is the final decoding stage in the LSTM recognition pipeline after neural network forward propagation.

For information about the overall LSTM recognition engine, see [LSTM Recognition Engine](#4.4). For details on the neural network architecture that produces the outputs decoded by this system, see [LSTM Training](#5.2). For information on character encoding that this decoder uses, see page [Training Tools and Utilities](#5.4).

Sources: `[src/lstm/recodebeam.h:1-35]()`, `[src/lstm/recodebeam.cpp:1-72]()`

---

## Overview

The `RecodeBeamSearch` class implements a sophisticated beam search algorithm that:

- **Decodes CTC outputs**: Handles the collapsing of repeated characters and null characters according to CTC rules (`[src/lstm/recodebeam.h:37-81]()`)
- **Integrates dictionary knowledge**: Uses Directed Acyclic Word Graphs (DAWGs) to constrain and score paths (`[src/lstm/recodebeam.h:23-31]()`, `[src/dict/dawg.h:1-50]()`)
- **Manages re-encoded characters**: Particularly important for CJK languages where single characters are represented as sequences of smaller codes (`[src/ccutil/unicharcompress.h:131-158]()`)
- **Maintains multiple parallel beams**: Separates search paths by length, continuation type, and dictionary status to prevent premature pruning (`[src/lstm/recodebeam.h:240-296]()`)

The decoder operates on a sequence of network outputs (activation vectors) and builds a lattice of `RecodeNode` structures representing possible character sequences. The final output is a set of `WERD_RES` (word result) structures containing the recognized text with confidence scores.

Sources: `[src/lstm/recodebeam.h:1-439]()`, `[src/lstm/recodebeam.cpp:1-100]()`

---

## Core Data Structures

### RecodeNode Lattice Element

```mermaid
graph TB
    RecodeNode["RecodeNode<br/>━━━━━━━━━━<br/>Lattice Element"]
    
    CodeInfo["Code Information<br/>━━━━━━━━━━<br/>code: int<br/>unichar_id: int<br/>code_hash: uint64_t"]
    
    Scores["Scoring<br/>━━━━━━━━━━<br/>certainty: float<br/>score: float"]
    
    DictInfo["Dictionary State<br/>━━━━━━━━━━<br/>permuter: PermuterType<br/>start_of_dawg: bool<br/>start_of_word: bool<br/>end_of_word: bool<br/>dawgs: DawgPositionVector*"]
    
    Flags["State Flags<br/>━━━━━━━━━━<br/>duplicate: bool"]
    
    Link["Link to Previous<br/>━━━━━━━━━━<br/>prev: const RecodeNode*"]
    
    RecodeNode --> CodeInfo
    RecodeNode --> Scores
    RecodeNode --> DictInfo
    RecodeNode --> Flags
    RecodeNode --> Link
```
*(Diagram: Lattice element `RecodeNode` structure mapping core fields)*

**RecodeNode Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `code` | `int` | Network output index (re-encoded character code) |
| `unichar_id` | `int` | Final decoded unichar ID (valid only at end of sequence) |
| `certainty` | `float` | Log probability of this position only |
| `score` | `float` | Cumulative log probability of path to this position |
| `prev` | `const RecodeNode*` | Previous node in path (for backtracking) |
| `dawgs` | `DawgPositionVector*` | Active dictionary states |
| `permuter` | `PermuterType` | Type of word match (system/freq/user dawg, number, etc) |
| `duplicate` | `bool` | True if this code duplicates the previous code (CTC collapsing) |
| `code_hash` | `uint64_t` | Hash of all codes in prefix for duplicate path removal |

Sources: `[src/lstm/recodebeam.h:92-151]()`, `[src/lstm/recodebeam.cpp:38-55]()`

### Beam Organization

The decoder maintains separate beams to prevent premature pruning of promising paths. Each beam is a max-heap containing `RecodeNode` entries.

```mermaid
graph TB
    BeamArray["RecodeBeam beams_<br/>Array of timesteps"]
    
    BeamStep["RecodeBeam<br/>Single Timestep"]
    
    BeamHeaps["beams_[kNumBeams]<br/>━━━━━━━━━━<br/>RecodeHeap array"]
    
    Beam0["Beam 0<br/>no_dawg, NC_ANYTHING, len=0"]
    Beam1["Beam 1<br/>no_dawg, NC_ANYTHING, len=1"]
    Beam2["Beam 2<br/>no_dawg, NC_ANYTHING, len=2"]
    BeamN["..."]
    BeamDict["dawg, NC_ANYTHING, len=0"]
    
    InitialDawgs["best_initial_dawgs_[NC_COUNT]<br/>━━━━━━━━━━<br/>Best initial dictionary starts"]
    
    BeamArray --> BeamStep
    BeamStep --> BeamHeaps
    BeamStep --> InitialDawgs
    
    BeamHeaps --> Beam0
    BeamHeaps --> Beam1
    BeamHeaps --> Beam2
    BeamHeaps --> BeamN
    BeamHeaps --> BeamDict
```
*(Diagram: Beam hierarchy organization in `RecodeBeamSearch`)*

**Beam Index Calculation**

The beam index is computed from three factors:
- **Dictionary flag**: Whether path uses DAWG constraints (0 or 1)
- **NodeContinuation**: What can follow this node (`NC_ANYTHING`, `NC_ONLY_DUP`, `NC_NO_DUP`)
- **Code length**: Position in multi-code sequence (0 to `kMaxCodeLen`)

```
beam_index = (is_dawg * NC_COUNT + continuation) * kNumLengths + length
```

| Constant | Value | Purpose |
|----------|-------|---------|
| `kNumBeams` | 2 × 3 × (kMaxCodeLen+1) | Total number of parallel beams |
| `NC_COUNT` | 3 | Number of NodeContinuation types |
| `kNumLengths` | kMaxCodeLen + 1 | Number of code length positions |
| `kBeamWidths[0]` | 5 | Beam width for length 0 (single codes) |
| `kBeamWidths[1..9]` | 10, 16, 16,... | Beam widths for longer sequences |

Sources: `[src/lstm/recodebeam.h:245-296]()`, `[src/lstm/recodebeam.cpp:30-34]()`

---

## Decoding Process

### Main Decoding Flow

```mermaid
graph TB
    Start["RecodeBeamSearch::Decode<br/>━━━━━━━━━━<br/>Input: NetworkIO output"]
    
    Init["Initialize<br/>beam_size_ = 0<br/>Clear beams"]
    
    Loop["For each timestep t"]
    
    ComputeTopN["ComputeTopN<br/>━━━━━━━━━━<br/>Identify top-n network outputs<br/>Mark in top_n_flags_"]
    
    DecodeStep["DecodeStep<br/>━━━━━━━━━━<br/>Process timestep t<br/>Expand all beams"]
    
    SaveChoices{"lstm_choice_mode?"}
    
    SaveMostCertain["SaveMostCertainChoices<br/>━━━━━━━━━━<br/>Store timestep alternatives"]
    
    Continue{"More<br/>timesteps?"}
    
    Extract["ExtractBestPathAsWords<br/>━━━━━━━━━━<br/>Backtrack best path<br/>Create WERD_RES"]
    
    End["Return results"]
    
    Start --> Init
    Init --> Loop
    Loop --> ComputeTopN
    ComputeTopN --> DecodeStep
    DecodeStep --> SaveChoices
    SaveChoices -->|Yes| SaveMostCertain
    SaveChoices -->|No| Continue
    SaveMostCertain --> Continue
    Continue -->|Yes| Loop
    Continue -->|No| Extract
    Extract --> End
```
*(Diagram: Main decoding execution flow in `RecodeBeamSearch::Decode`)*

Sources: `[src/lstm/recodebeam.cpp:82-100]()`, `[src/lstm/recodebeam.cpp:743-814]()`

### DecodeStep Processing

For each timestep, the decoder expands paths from the previous timestep by considering possible continuations:

```mermaid
graph TB
    DecodeStep["DecodeStep<br/>timestep t"]
    
    FirstStep{"t == 0?"}
    
    InitBeams["Initialize first step<br/>━━━━━━━━━━<br/>ContinueContext(null)<br/>with NC_ANYTHING"]
    
    PrevBeams["Get previous timestep<br/>beam_[t-1]"]
    
    LoopTopN["For each TopNState<br/>TN_TOP2, TN_TOPN, TN_ALSO_RAN"]
    
    LoopBeams["For each beam index"]
    
    LoopNodes["For each node in<br/>prev beam[index]"]
    
    ContinueContext["ContinueContext<br/>━━━━━━━━━━<br/>Expand node with<br/>current outputs"]
    
    CheckEmpty{"Any nodes<br/>in beams?"}
    
    NextTopN["Try next TopNState"]
    
    PushInitial["Push best_initial_dawgs_<br/>━━━━━━━━━━<br/>onto heaps if good enough"]
    
    Done["Step complete"]
    
    DecodeStep --> FirstStep
    FirstStep -->|Yes| InitBeams
    FirstStep -->|No| PrevBeams
    InitBeams --> Done
    PrevBeams --> LoopTopN
    LoopTopN --> LoopBeams
    LoopBeams --> LoopNodes
    LoopNodes --> ContinueContext
    ContinueContext --> LoopNodes
    LoopNodes --> LoopBeams
    LoopBeams --> CheckEmpty
    CheckEmpty -->|Empty| NextTopN
    CheckEmpty -->|Has nodes| PushInitial
    NextTopN --> LoopTopN
    PushInitial --> Done
```
*(Diagram: Timestep decoding step and context continuation)*

**ContinueContext Expansion**

The `ContinueContext` method handles the core beam expansion logic (`[src/lstm/recodebeam.cpp:887-977]()`):

1. **Handle duplicates**: Allow repeating the previous code (CTC duplicate handling)
2. **Handle nulls**: Allow null characters within multi-code sequences
3. **Add new codes**: For each valid continuation from the recoder:
   - Compute certainty from network output
   - Check dictionary constraints if using DAWGs
   - Create new node and push to appropriate beam

Sources: `[src/lstm/recodebeam.cpp:743-814]()`, `[src/lstm/recodebeam.cpp:887-977]()`

### CTC Decoding Rules

The decoder implements CTC rules through the `NodeContinuation` enum (`[src/lstm/recodebeam.h:72-81]()`):

| NodeContinuation | Meaning | What Can Follow |
|------------------|---------|-----------------|
| `NC_ANYTHING` | Node used only its own score | Any code including duplicates |
| `NC_ONLY_DUP` | Combined scores without prior duplicate | Must be followed by stand-alone duplicate |
| `NC_NO_DUP` | Combined scores after stand-alone | Cannot be followed by duplicate |

This allows combining probabilities across timesteps while ensuring correct CTC decoding:

```
Example: X@0.55 X@0.98 gives two paths:
  - XX (using both individually) -> X after collapsing
  - X (using X+X combined score)
```

Sources: `[src/lstm/recodebeam.h:72-81]()`, `[src/lstm/recodebeam.cpp:909-940]()`

---

## Dictionary Integration

### DAWG Path Tracking

The decoder integrates dictionary constraints through `DawgPositionVector` objects attached to nodes. These track positions in multiple DAWGs (directed acyclic word graphs) simultaneously.

```mermaid
graph TB
    ContinueUnichar["ContinueUnichar<br/>━━━━━━━━━━<br/>Process valid unichar"]
    
    UseDawg{"use_dawgs?"}
    
    ContinueDawg["ContinueDawg<br/>━━━━━━━━━━<br/>Check dictionary continuation"]
    
    HasDawgs{"prev has<br/>dawgs?"}
    
    CopyDawgs["Copy prev->dawgs<br/>Advance with unichar_id"]
    
    ValidCont{"Valid<br/>continuation?"}
    
    CheckWordEnd{"End of<br/>word?"}
    
    SetPermuter["Set permuter type<br/>SYSTEM/FREQ/USER_DAWG_PERM"]
    
    PushNode["Push node to<br/>appropriate beam"]
    
    NoDawg["PushDupOrNoDawgIfBetter<br/>━━━━━━━━━━<br/>Push without dictionary"]
    
    ContinueUnichar --> UseDawg
    UseDawg -->|Yes| ContinueDawg
    UseDawg -->|No| NoDawg
    
    ContinueDawg --> HasDawgs
    HasDawgs -->|Yes| CopyDawgs
    HasDawgs -->|No| PushNode
    
    CopyDawgs --> ValidCont
    ValidCont -->|Yes| CheckWordEnd
    ValidCont -->|No| PushNode
    
    CheckWordEnd --> SetPermuter
    SetPermuter --> PushNode
    
    NoDawg --> PushNode
```
*(Diagram: Dictionary integration and DAWG state progression in `ContinueUnichar`)*

**Dictionary Scoring**

Words found in dictionaries receive adjusted certainty scores:

```
adjusted_cert = base_cert + dict_ratio * (worst_dict_cert - base_cert)
```

Where:
- `dict_ratio`: Weight for dictionary boost (typically 0.0 to 1.0)
- `worst_dict_cert`: Minimum acceptable dictionary word certainty
- Higher `dict_ratio` gives more weight to dictionary words

Sources: `[src/lstm/recodebeam.cpp:965-1009]()`, `[src/lstm/recodebeam.cpp:1011-1099]()`

---

## Path Extraction

### Best Path Backtracking

After processing all timesteps, the decoder extracts the best path by backtracking through the lattice:

```mermaid
graph TB
    Extract["ExtractBestPaths<br/>━━━━━━━━━━<br/>Find best terminal nodes"]
    
    SearchBeams["Search final timestep beams<br/>for highest scoring nodes"]
    
    FindBest["Find best node overall<br/>Find second-best node"]
    
    Backtrack1["ExtractPath(best_node)<br/>━━━━━━━━━━<br/>Follow prev pointers"]
    
    Backtrack2["ExtractPath(second_node)<br/>━━━━━━━━━━<br/>Follow prev pointers"]
    
    Reverse["Reverse paths<br/>━━━━━━━━━━<br/>Paths built backwards"]
    
    Process["ExtractPathAsUnicharIds<br/>━━━━━━━━━━<br/>Process node sequence"]
    
    SkipDups["Skip duplicates<br/>collapse CTC repeats"]
    
    SkipNulls["Skip null codes<br/>Skip intermediate parts"]
    
    OutputIDs["Output unichar_ids<br/>certs, ratings, xcoords"]
    
    Extract --> SearchBeams
    SearchBeams --> FindBest
    FindBest --> Backtrack1
    FindBest --> Backtrack2
    Backtrack1 --> Reverse
    Backtrack2 --> Reverse
    Reverse --> Process
    Process --> SkipDups
    SkipDups --> SkipNulls
    SkipNulls --> OutputIDs
```
*(Diagram: Backtracking and path extraction workflow)*

**ExtractPathAsUnicharIds Processing**

The path extraction handles several special cases:

1. **Duplicate collapsing**: Adjacent nodes with `duplicate=true` are merged
2. **Null handling**: Nodes with `INVALID_UNICHAR_ID` are skipped but contribute to certainty
3. **Space handling**: Special treatment for space characters with `NO_PERM` permuter
4. **Character boundaries**: Optional calculation of character start/end positions

Sources: `[src/lstm/recodebeam.cpp:201-220]()`, `[src/lstm/recodebeam.cpp:567-632]()`, `[src/lstm/recodebeam.cpp:1278-1382]()`

### Word Segmentation

The `ExtractBestPathAsWords` method converts the recognized character sequence into `WERD_RES` structures:

```mermaid
graph TB
    ExtractWords["ExtractBestPathAsWords"]
    
    GetPath["ExtractBestPaths<br/>Get best and second nodes"]
    
    ToUnichar["ExtractPathAsUnicharIds<br/>Convert to unichar_ids"]
    
    CalcBounds["Calculate character_boundaries_<br/>Timestep ranges per character"]
    
    LoopChars["For each unichar_id"]
    
    CheckBreak{"Word break?<br/>Space or<br/>start_of_word flag"}
    
    CreateWerd["InitializeWord<br/>━━━━━━━━━━<br/>Create WERD_RES"]
    
    AddBlob["Add BLOB_CHOICE<br/>for each character"]
    
    SetMatrix["Set ratings matrix<br/>col, col position"]
    
    FakeWord["FakeWordFromRatings<br/>Set permuter"]
    
    NextChar["Continue to next char"]
    
    ExtractWords --> GetPath
    GetPath --> ToUnichar
    ToUnichar --> CalcBounds
    CalcBounds --> LoopChars
    LoopChars --> CheckBreak
    CheckBreak -->|Yes| CreateWerd
    CheckBreak -->|No| NextChar
    CreateWerd --> AddBlob
    AddBlob --> SetMatrix
    SetMatrix --> FakeWord
    FakeWord --> LoopChars
    NextChar --> LoopChars
```
*(Diagram: Word extraction and `WERD_RES` creation pipeline)*

**Word Boundary Detection**

Words are delimited by:
- `UNICHAR_SPACE` characters
- `start_of_word` flag on nodes
- Non-space-delimited characters with `TOP_CHOICE_PERM` (language-specific)

Sources: `[src/lstm/recodebeam.cpp:238-322]()`, `[src/lstm/recodebeam.cpp:636-668]()`

---

## Alternative Choices and Timesteps

### LSTM Choice Modes

The decoder supports optional saving of alternative character choices at different granularities:

```mermaid
graph TB
    ChoiceMode{"lstm_choice_mode"}
    
    Mode0["Mode 0<br/>━━━━━━━━━━<br/>Standard mode<br/>Best path only"]
    
    Mode1["Mode 1<br/>━━━━━━━━━━<br/>Timestep alternatives<br/>Per timestep choices"]
    
    Mode2["Mode 2<br/>━━━━━━━━━━<br/>Symbol alternatives<br/>CTC character choices"]
    
    SaveTimesteps["SaveMostCertainChoices<br/>━━━━━━━━━━<br/>Store top choices per timestep<br/>in timesteps vector"]
    
    SegmentTimesteps["segmentTimestepsByCharacters<br/>━━━━━━━━━━<br/>Group by character boundaries"]
    
    ExtractSymbols["extractSymbolChoices<br/>━━━━━━━━━━<br/>Best CTC segment choices<br/>Stored in ctc_choices"]
    
    DecodeSecondary["DecodeSecondaryBeams<br/>━━━━━━━━━━<br/>Re-decode excluding chosen"]
    
    ChoiceMode -->|0| Mode0
    ChoiceMode -->|1| Mode1
    ChoiceMode -->|2| Mode2
    
    Mode1 --> SaveTimesteps
    SaveTimesteps --> SegmentTimesteps
    
    Mode2 --> ExtractSymbols
    ExtractSymbols --> DecodeSecondary
```
*(Diagram: Alternative choice handling across `lstm_choice_mode` levels)*

**Timestep Choice Structure**

For each timestep, alternatives are stored as `std::vector<std::pair<const char*, float>>`:
- First element: Character string
- Second element: Probability/confidence

These are organized into:
- `timesteps`: All timestep choices
- `segmentedTimesteps`: Grouped by recognized character
- `ctc_choices`: Best choice per CTC character segment

Sources: `[src/lstm/recodebeam.cpp:136-162]()`, `[src/lstm/recodebeam.cpp:409-513]()`

### Secondary Beam Decoding

For `lstm_choice_mode == 2`, the decoder performs a second pass excluding previously chosen codes:

1. **Extract best symbols**: Identify winning codes from primary beam
2. **Build exclusion list**: Store chosen codes in `excludedUnichars[bucket]`
3. **Re-decode**: Run `DecodeSecondaryBeams` with `ComputeSecTopN` filtering excluded codes
4. **Store alternatives**: Save secondary choices in `ctc_choices`

Sources: `[src/lstm/recodebeam.cpp:112-134]()`, `[src/lstm/recodebeam.cpp:705-738]()`

---

## Integration with Recognition Pipeline

### Component Interactions

```mermaid
graph TB
    LSTMRecognizer["LSTMRecognizer<br/>━━━━━━━━━━<br/>Neural network forward pass"]
    
    NetworkIO["NetworkIO<br/>━━━━━━━━━━<br/>Softmax outputs<br/>Width x NumFeatures"]
    
    RecodeBeamSearch["RecodeBeamSearch<br/>━━━━━━━━━━<br/>Beam search decoder"]
    
    UnicharCompress["UnicharCompress<br/>━━━━━━━━━━<br/>Character recoding<br/>Maps codes to unichar_ids"]
    
    Dict["Dict<br/>━━━━━━━━━━<br/>Dictionary/DAWG<br/>Language constraints"]
    
    WERD_RES["WERD_RES<br/>━━━━━━━━━━<br/>Word results<br/>best_choice, ratings"]
    
    Iterators["ResultIterator<br/>LTRResultIterator<br/>━━━━━━━━━━<br/>Access to results"]
    
    Renderers["Renderers<br/>━━━━━━━━━━<br/>hOCR, ALTO, PAGE<br/>Text, TSV, PDF"]
    
    LSTMRecognizer -->|"outputs"| NetworkIO
    NetworkIO -->|"Decode()"| RecodeBeamSearch
    UnicharCompress -->|"recoder_"| RecodeBeamSearch
    Dict -->|"dict_"| RecodeBeamSearch
    RecodeBeamSearch -->|"ExtractBestPathAsWords()"| WERD_RES
    WERD_RES -->|"contains"| Iterators
    Iterators -->|"GetBestLSTMSymbolChoices()"| Renderers
    WERD_RES -->|"CTC_symbol_choices"| Iterators
```
*(Diagram: Component interactions between `LSTMRecognizer`, `RecodeBeamSearch`, and result data structures)*

**Key Integration Points**

| Component | Interface | Purpose |
|-----------|-----------|---------|
| `LSTMRecognizer` | Provides `NetworkIO` outputs | Source of softmax activations |
| `UnicharCompress` | `GetFinalCodes()`, `DecodeUnichar()` | Character encoding/decoding |
| `Dict` | `DawgPositionVector` advancement | Dictionary constraint checking |
| `WERD_RES` | `CTC_symbol_choices`, `segmented_timesteps` | Stores alternative choices |
| Result Iterators | `GetBestLSTMSymbolChoices()` | API for accessing choices |

Sources: `[src/lstm/recodebeam.h:183-209]()`, `[src/ccstruct/pageres.h:217-228]`, `[src/ccmain/ltrresultiterator.cpp:370-406]()`

---

## Configuration Parameters

The decoder behavior is controlled by several parameters passed to `Decode()`:

| Parameter | Type | Purpose | Typical Value |
|-----------|------|---------|---------------|
| `dict_ratio` | `double` | Weight for dictionary words vs raw classifier | 0.0 - 1.0 |
| `cert_offset` | `double` | Offset added to all certainties | 0.0 |
| `worst_dict_cert` | `double` | Minimum certainty for dictionary words | -20.0 |
| `charset` | `const UNICHARSET*` | For checking enabled characters | From language model |
| `lstm_choice_mode` | `int` | Alternative choice storage mode | 0, 1, or 2 |

**Certainty Calculations**

Network output probabilities are converted to certainties using:

```
certainty = log(probability) + cert_offset
```

Dictionary adjustments:
```
dict_certainty = base_cert + dict_ratio * (worst_dict_cert - base_cert)
```

The minimum certainty threshold is defined as:
```
kMinCertainty = -20.0
```

Sources: `[src/lstm/recodebeam.cpp:82-100]()`, `[src/lstm/recodebeam.h:242-243]()`

---

## Debugging and Visualization

### Debug Output Methods

The decoder provides several methods for debugging:

| Method | Purpose |
|--------|---------|
| `DebugBeams()` | Prints contents of all beams after decoding |
| `PrintBeam2()` | Detailed beam topology with scores |
| `DebugPath()` | Prints a path through the lattice |
| `DebugUnicharPath()` | Prints extracted unichar sequence |

**Debug Path Example**

For debugging, paths can be printed showing:
- Node codes and unichar IDs
- Scores and certainties
- Dictionary flags (start_of_dawg, end_of_word)
- Permuter types

Sources: `[src/lstm/recodebeam.cpp:515-562]()`, `[src/lstm/recodebeam.cpp:330-407]()`

---

## Performance Characteristics

### Memory Usage

Each `RecodeBeam` timestep contains:
- `kNumBeams` heap arrays (2 × 3 × 10 = 60 heaps typically)
- Each heap limited to `kBeamWidths[length]` nodes (5-16 nodes)
- Each `RecodeNode` ~80-100 bytes
- `DawgPositionVector` attached to dictionary nodes

**Total per timestep**: ~10-50 KB depending on beam occupancy

### Computational Complexity

For input width W, beam width B, and output classes C:
- **TopN computation**: O(W × C) to find top candidates
- **Beam expansion**: O(W × B × B') where B' is number of valid continuations
- **Path extraction**: O(W) to backtrack
- **Overall**: O(W × C) for large vocabularies where topN dominates

The beam width limits prevent exponential growth, making the algorithm tractable for real-time recognition.

Sources: `[src/lstm/recodebeam.cpp:672-702]()`, `[src/lstm/recodebeam.h:245-262]()`

---

## Special Cases and Edge Conditions

### Handling Empty Results

If no valid paths exist:
- Decoder extracts whatever partial paths are available
- `ExtractBestPathAsWords` handles empty character sequences
- Creates fake words with placeholder boxes

### Space-Delimited vs Non-Space-Delimited Languages

The decoder adapts word segmentation based on language:

```cpp
if (dict_ != nullptr && !dict_->IsSpaceDelimitedLang()) {
  space_delimited_ = false;
}
```

For non-space-delimited languages (e.g., Chinese):
- Word breaks determined by `start_of_word` flags from dictionary
- May break at character boundaries not marked by spaces

### Simple Text Mode

When `simple_text = true`:
- Simplified duplicate handling
- No complex CTC combinations
- Used for numeric or restricted character set recognition

Sources: `[src/lstm/recodebeam.cpp:58-72]()`, `[src/lstm/recodebeam.cpp:274-321]()`

---

# Page: Adaptive Classifier

# Adaptive Classifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/classify/adaptive.cpp](src/classify/adaptive.cpp)
- [src/classify/adaptive.h](src/classify/adaptive.h)
- [src/classify/adaptmatch.cpp](src/classify/adaptmatch.cpp)
- [src/classify/blobclass.cpp](src/classify/blobclass.cpp)
- [src/classify/classify.h](src/classify/classify.h)
- [src/classify/cluster.cpp](src/classify/cluster.cpp)
- [src/classify/cluster.h](src/classify/cluster.h)
- [src/classify/clusttool.cpp](src/classify/clusttool.cpp)
- [src/classify/cutoffs.cpp](src/classify/cutoffs.cpp)
- [src/classify/featdefs.cpp](src/classify/featdefs.cpp)
- [src/classify/featdefs.h](src/classify/featdefs.h)
- [src/classify/float2int.cpp](src/classify/float2int.cpp)
- [src/classify/fpoint.cpp](src/classify/fpoint.cpp)
- [src/classify/fpoint.h](src/classify/fpoint.h)
- [src/classify/intmatcher.cpp](src/classify/intmatcher.cpp)
- [src/classify/intmatcher.h](src/classify/intmatcher.h)
- [src/classify/intproto.cpp](src/classify/intproto.cpp)
- [src/classify/intproto.h](src/classify/intproto.h)
- [src/classify/kdtree.cpp](src/classify/kdtree.cpp)
- [src/classify/kdtree.h](src/classify/kdtree.h)
- [src/classify/mfoutline.cpp](src/classify/mfoutline.cpp)
- [src/classify/mfoutline.h](src/classify/mfoutline.h)
- [src/classify/normfeat.h](src/classify/normfeat.h)
- [src/classify/normmatch.cpp](src/classify/normmatch.cpp)
- [src/classify/ocrfeatures.cpp](src/classify/ocrfeatures.cpp)
- [src/classify/ocrfeatures.h](src/classify/ocrfeatures.h)
- [src/classify/outfeat.cpp](src/classify/outfeat.cpp)
- [src/classify/picofeat.cpp](src/classify/picofeat.cpp)
- [src/classify/picofeat.h](src/classify/picofeat.h)
- [src/classify/protos.cpp](src/classify/protos.cpp)
- [src/classify/protos.h](src/classify/protos.h)
- [src/classify/shapeclassifier.cpp](src/classify/shapeclassifier.cpp)
- [src/classify/shapeclassifier.h](src/classify/shapeclassifier.h)
- [src/classify/tessclassifier.cpp](src/classify/tessclassifier.cpp)
- [src/classify/tessclassifier.h](src/classify/tessclassifier.h)
- [src/dict/matchdefs.h](src/dict/matchdefs.h)
- [src/training/common/mastertrainer.cpp](src/training/common/mastertrainer.cpp)
- [src/training/common/mastertrainer.h](src/training/common/mastertrainer.h)
- [src/training/mergenf.cpp](src/training/mergenf.cpp)
- [src/training/mergenf.h](src/training/mergenf.h)
- [unittest/CMakeLists.txt](unittest/CMakeLists.txt)
- [unittest/adaptive_test.cc](unittest/adaptive_test.cc)

</details>



## Purpose and Scope

The Adaptive Classifier (`tesseract::Classify`) is Tesseract's legacy character recognition engine combining template-based pattern matching with online adaptation. It classifies character blobs by comparing extracted features against pre-trained templates (`INT_TEMPLATES_STRUCT`) and document-specific adaptive templates (`ADAPT_TEMPLATES_STRUCT`). This page documents its core architecture, template structures, feature extraction, class pruning, integer matching, and adaptive learning workflows.

For the LSTM-based recognition engine, see [LSTM Recognition Engine](#4.4). For an overview of both recognition engines, see [Recognition Engines Overview](#4.3).

Sources: [src/classify/classify.h:94-169](), [src/classify/adaptive.h:55-86]()

## Architecture Overview

The adaptive classification pipeline filters candidate classes and matches features against prototypes:

```mermaid
graph TB
    subgraph "Input"
        BLOB["TBLOB<br/>Normalized Blob"]
    end
    
    subgraph "Feature Extraction"
        EXTRACT["GetAdaptiveFeatures<br/>Extract pico-features"]
        INT_FEAT["INT_FEATURE_ARRAY<br/>Quantized features"]
    end
    
    subgraph "Template Storage"
        PRE_TRAIN["INT_TEMPLATES_STRUCT<br/>Static traineddata"]
        ADAPTED["ADAPT_TEMPLATES_STRUCT<br/>Document-specific"]
    end
    
    subgraph "Class Pruning"
        CP_PRUNER["ClassPruner<br/>3D quantized space<br/>X x Y x Theta"]
        CP_RESULTS["std::vector<CP_RESULT_STRUCT><br/>Candidate classes"]
    end
    
    subgraph "Integer Matching"
        IM_MATCH["IntegerMatcher::Match<br/>Proto matching<br/>Config scoring"]
        IM_RESULTS["UnicharRating[]<br/>Config ratings"]
    end
    
    subgraph "Adaptive Learning"
        THRESHOLD["TempConfigReliable<br/>Confidence check"]
        PERM_PROTO["MakePermanent<br/>Promote to permanent"]
    end
    
    subgraph "Output"
        CHOICES["BLOB_CHOICE_LIST<br/>Sorted alternatives"]
    end
    
    BLOB --> EXTRACT
    EXTRACT --> INT_FEAT
    
    PRE_TRAIN --> CP_PRUNER
    ADAPTED --> CP_PRUNER
    INT_FEAT --> CP_PRUNER
    
    CP_PRUNER --> CP_RESULTS
    CP_RESULTS --> IM_MATCH
    INT_FEAT --> IM_MATCH
    PRE_TRAIN --> IM_MATCH
    ADAPTED --> IM_MATCH
    
    IM_MATCH --> IM_RESULTS
    IM_RESULTS --> CHOICES
    
    IM_RESULTS -.learning enabled.-> THRESHOLD
    THRESHOLD -.reliable.-> PERM_PROTO
    PERM_PROTO -.updates.-> ADAPTED
```

Sources: [src/classify/adaptmatch.cpp:202-234](), [src/classify/intmatcher.cpp:127-156]()

## Template Data Structures

### Integer Templates (`INT_TEMPLATES_STRUCT`)

Static templates loaded from `TESSDATA_INTTEMP` define reference shapes for characters:

```mermaid
graph TB
    subgraph "INT_TEMPLATES_STRUCT"
        IT_ROOT["INT_TEMPLATES_STRUCT<br/>NumClasses<br/>NumClassPruners"]
        IT_CLASS["Class[MAX_NUM_CLASSES]<br/>INT_CLASS_STRUCT*"]
        CP["ClassPruners[MAX_NUM_CLASS_PRUNERS]<br/>CLASS_PRUNER_STRUCT*"]
    end
    
    subgraph "INT_CLASS_STRUCT"
        IC_ROOT["INT_CLASS_STRUCT<br/>NumProtos<br/>NumProtoSets<br/>NumConfigs"]
        PS["ProtoSets[MAX_NUM_PROTO_SETS]<br/>PROTO_SET_STRUCT*"]
        CL["ConfigLengths[MAX_NUM_CONFIGS]"]
    end
    
    subgraph "PROTO_SET_STRUCT"
        PP["ProtoPruner<br/>3D table"]
        PR["Protos[PROTOS_PER_PROTO_SET]<br/>INT_PROTO_STRUCT"]
    end
    
    IT_ROOT --> IT_CLASS
    IT_ROOT --> CP
    IT_CLASS --> IC_ROOT
    IC_ROOT --> PS
    IC_ROOT --> CL
    PS --> PP
    PS --> PR
```

`INT_PROTO_STRUCT` stores line equation parameters (`A`, `B`, `C`), an angular orientation (`Angle`), and bit vectors representing configuration membership.

Sources: [src/classify/intproto.h:74-116]()

### Adaptive Templates (`ADAPT_TEMPLATES_STRUCT`)

Document-specific templates extend integer templates with runtime learning structures:

```mermaid
graph TB
    subgraph "ADAPT_TEMPLATES_STRUCT"
        AT_ROOT["ADAPT_TEMPLATES_STRUCT<br/>NumNonEmptyClasses<br/>NumPermClasses"]
        AT_TEMPLATES["Templates<br/>INT_TEMPLATES_STRUCT*"]
        AC_ARRAY["Class[MAX_NUM_CLASSES]<br/>ADAPT_CLASS_STRUCT*"]
    end
    
    subgraph "ADAPT_CLASS_STRUCT"
        AC_ROOT["ADAPT_CLASS_STRUCT<br/>NumPermConfigs<br/>MaxNumTimesSeen"]
        PERM_PROTOS["PermProtos<br/>BIT_VECTOR"]
        PERM_CONFIGS["PermConfigs<br/>BIT_VECTOR"]
        TEMP_PROTOS["TempProtos<br/>LIST"]
    end
    
    AT_ROOT --> AT_TEMPLATES
    AT_ROOT --> AC_ARRAY
    AC_ARRAY --> AC_ROOT
    AC_ROOT --> PERM_PROTOS
    AC_ROOT --> PERM_CONFIGS
    AC_ROOT --> TEMP_PROTOS
```

Temporary configs track observation counts via `TEMP_CONFIG_STRUCT` until they satisfy promotion thresholds for `PERM_CONFIG_STRUCT`.

Sources: [src/classify/adaptive.h:55-86](), [src/classify/adaptive.cpp:74-124]()

## Recognition Pipeline

The recognition loop processes normalized blobs through `Classify::AdaptiveClassifier` and `DoAdaptiveMatch`:

```mermaid
flowchart TD
    START["AdaptiveClassifier<br/>TBLOB* Blob<br/>BLOB_CHOICE_LIST* Choices"] --> INIT["Initialize ADAPT_RESULTS"]
    INIT --> MATCH["DoAdaptiveMatch<br/>Feature extraction & pruning"]
    MATCH --> REMOVE["RemoveBadMatches"]
    REMOVE --> SORT["SortDescendingRating"]
    SORT --> CONVERT["ConvertMatchesToChoices"]
    CONVERT --> END["Return Choices"]
```

Sources: [src/classify/adaptmatch.cpp:202-234]()

## Feature Extraction and Representation

Pico-features (`FEATURE_STRUCT`) are sampled from blob outlines and converted into quantized integer features (`INT_FEATURE_STRUCT`) with position (`X`, `Y`) and orientation (`Theta`) restricted to 0–255 ranges.

Sources: [src/classify/adaptmatch.cpp:778-796](), [src/classify/intproto.h:121-137]()

## Class Pruning

`ClassPruner` implements a fast linear classifier across a 3D quantized feature space (`X`, `Y`, `Theta`), evaluating 2-bit weights per class packed into `CLASS_PRUNER_STRUCT` words.

```mermaid
flowchart TD
    START["PruneClasses<br/>num_features, features"] --> COMPUTE["ClassPruner::ComputeScores<br/>Accumulate 2-bit weights"]
    COMPUTE --> ADJUST["AdjustForExpectedNumFeatures"]
    ADJUST --> NORM["NormalizeForXheight"]
    NORM --> SORT["PruneAndSort candidates"]
    SORT --> END["Return CP_RESULT_STRUCT vector"]
```

Sources: [src/classify/intmatcher.cpp:127-185](), [src/classify/classify.h:119-135]()

## Integer Matching

`IntegerMatcher::Match` performs detailed matching between `INT_FEATURE_ARRAY` and `INT_CLASS_STRUCT` prototypes using pre-filtered proto pruners.

```mermaid
flowchart TD
    START["IntegerMatcher::Match<br/>INT_CLASS, features"] --> CLEAR["Clear ScratchEvidence"]
    CLEAR --> LOOP["For each feature f"]
    LOOP --> UPDATE["UpdateTablesForFeature<br/>Compute feature-proto distance"]
    UPDATE --> NORM["NormalizeSums"]
    NORM --> BEST["FindBestConfigMatch"]
    BEST --> END["Return UnicharRating"]
```

Sources: [src/classify/intmatcher.cpp:544-693](), [src/classify/intproto.h:84-106]()

## Adaptive Learning

`LearnWord` and `LearnPieces` drive online adaptation by invoking `AdaptToChar` when recognition results pass confidence thresholds.

```mermaid
flowchart TD
    START["LearnWord<br/>WERD_RES* word"] --> CHECK{"Learning enabled?"}
    CHECK -->|Yes| THRESHOLD["ComputeAdaptionThresholds"]
    THRESHOLD --> LOOP["For each character piece"]
    LOOP --> LEARN["LearnPieces<br/>segmentation mode"]
    LEARN --> ADAPT["AdaptToChar / MakeNewTemporaryConfig"]
    ADAPT --> END["Return"]
    CHECK -->|No| END
```

Sources: [src/classify/adaptmatch.cpp:262-374](), [src/classify/adaptmatch.cpp:843-936]()

## Template Management

Adapted templates serialize and deserialize via `WriteAdaptedTemplates` and `ReadAdaptedTemplates`, storing dynamic configurations into `.a` files alongside static `traineddata` components (`TESSDATA_INTTEMP`, `TESSDATA_SHAPE_TABLE`, `TESSDATA_NORMPROTO`).

```mermaid
flowchart LR
    INIT["InitAdaptiveClassifier"] --> READ_SYS["ReadIntTemplates<br/>TESSDATA_INTTEMP"]
    READ_SYS --> READ_ADAPT["ReadAdaptedTemplates<br/>imagefile.a"]
    READ_ADAPT --> END["Ready for Matching"]
```

Sources: [src/classify/adaptmatch.cpp:464-594](), [src/classify/adaptive.cpp:231-266]()

## Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `classify_enable_learning` | true | Enable online adaptive learning |
| `classify_enable_adaptive_matcher` | true | Enable the adaptive matcher |
| `matcher_min_examples_for_prototyping` | 3 | Minimum observations for temp-to-perm promotion |
| `classify_class_pruner_threshold` | 229 | Class pruner acceptance threshold |

Sources: [src/classify/adaptmatch.cpp](), [src/classify/classify.cpp]()

---

# Page: Result Data Structures

# Result Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/adaptions.cpp](src/ccmain/adaptions.cpp)
- [src/ccstruct/blobbox.h](src/ccstruct/blobbox.h)
- [src/ccstruct/blobs.cpp](src/ccstruct/blobs.cpp)
- [src/ccstruct/blobs.h](src/ccstruct/blobs.h)
- [src/ccstruct/blread.cpp](src/ccstruct/blread.cpp)
- [src/ccstruct/blread.h](src/ccstruct/blread.h)
- [src/ccstruct/boxword.cpp](src/ccstruct/boxword.cpp)
- [src/ccstruct/boxword.h](src/ccstruct/boxword.h)
- [src/ccstruct/coutln.cpp](src/ccstruct/coutln.cpp)
- [src/ccstruct/coutln.h](src/ccstruct/coutln.h)
- [src/ccstruct/matrix.h](src/ccstruct/matrix.h)
- [src/ccstruct/ocrblock.cpp](src/ccstruct/ocrblock.cpp)
- [src/ccstruct/ocrblock.h](src/ccstruct/ocrblock.h)
- [src/ccstruct/ocrrow.cpp](src/ccstruct/ocrrow.cpp)
- [src/ccstruct/ocrrow.h](src/ccstruct/ocrrow.h)
- [src/ccstruct/pageres.cpp](src/ccstruct/pageres.cpp)
- [src/ccstruct/pageres.h](src/ccstruct/pageres.h)
- [src/ccstruct/pdblock.cpp](src/ccstruct/pdblock.cpp)
- [src/ccstruct/pdblock.h](src/ccstruct/pdblock.h)
- [src/ccstruct/polyblk.cpp](src/ccstruct/polyblk.cpp)
- [src/ccstruct/polyblk.h](src/ccstruct/polyblk.h)
- [src/ccstruct/quspline.cpp](src/ccstruct/quspline.cpp)
- [src/ccstruct/quspline.h](src/ccstruct/quspline.h)
- [src/ccstruct/ratngs.cpp](src/ccstruct/ratngs.cpp)
- [src/ccstruct/ratngs.h](src/ccstruct/ratngs.h)
- [src/ccstruct/rejctmap.cpp](src/ccstruct/rejctmap.cpp)
- [src/ccstruct/rejctmap.h](src/ccstruct/rejctmap.h)
- [src/ccutil/ambigs.cpp](src/ccutil/ambigs.cpp)
- [src/ccutil/ambigs.h](src/ccutil/ambigs.h)
- [src/classify/trainingsample.cpp](src/classify/trainingsample.cpp)
- [src/classify/trainingsample.h](src/classify/trainingsample.h)
- [src/textord/bbgrid.cpp](src/textord/bbgrid.cpp)
- [src/textord/bbgrid.h](src/textord/bbgrid.h)
- [src/training/pango/pango_font_info.cpp](src/training/pango/pango_font_info.cpp)
- [src/wordrec/chop.cpp](src/wordrec/chop.cpp)
- [unittest/blobs_test.cc](unittest/blobs_test.cc)
- [unittest/matrix_deserializesize_test.cc](unittest/matrix_deserializesize_test.cc)
- [unittest/pageres_test.cc](unittest/pageres_test.cc)
- [unittest/ratngs_test.cc](unittest/ratngs_test.cc)

</details>



## Purpose and Scope

This page documents the hierarchical data structures used to store OCR recognition results in Tesseract. These structures represent the complete output of the recognition pipeline, organizing text from page level down to individual character alternatives. 

For information about accessing these results through iterators, see [Result Iterators](#3.3). For rendering these results in various output formats, see [Output Renderers](#3.4).

Sources: [src/ccstruct/pageres.cpp:1-22](), [src/ccstruct/pageres.h:1-18]()

---

## Result Hierarchy Overview

Tesseract organizes recognition results in a four-level hierarchy that mirrors the physical layout of text on a page. Each level contains instances of the level below it, forming a tree structure from the entire page down to individual word recognition results.

### Overall Structure

```mermaid
graph TD
    PAGE_RES[PAGE_RES]
    BLOCK_RES[BLOCK_RES]
    ROW_RES[ROW_RES]
    WERD_RES[WERD_RES]
    BLOB_CHOICE[BLOB_CHOICE]
    
    PAGE_RES -->|"block_res_list"| BLOCK_RES
    BLOCK_RES -->|"row_res_list"| ROW_RES
    ROW_RES -->|"word_res_list"| WERD_RES
    WERD_RES -->|"ratings matrix"| BLOB_CHOICE
```
*Figure 1: PAGE_RES hierarchy showing top-down containment from page to character choices.*

Sources: [src/ccstruct/pageres.h:77-112](), [src/ccstruct/pageres.h:118-136](), [src/ccstruct/pageres.h:142-155](), [src/ccstruct/pageres.h:162-185]()

---

## PAGE_RES: Top-Level Page Results

`PAGE_RES` is the root container for all recognition results from a page. It is created during initialization and owns the entire hierarchy of results.

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `block_res_list` | `BLOCK_RES_LIST` | Linked list of text blocks in the page [src/ccstruct/pageres.h:81]() |
| `char_count` | `int32_t` | Total character count across the page [src/ccstruct/pageres.h:79]() |
| `rej_count` | `int32_t` | Total rejected character count [src/ccstruct/pageres.h:80]() |
| `rejected` | `bool` | Whether entire page was rejected [src/ccstruct/pageres.h:82]() |
| `prev_word_best_choice` | `WERD_CHOICE**` | Pointer to previous word's best choice (for bigram context) [src/ccstruct/pageres.h:85]() |
| `blame_reasons` | `std::vector<int>` | Counts of each rejection reason type [src/ccstruct/pageres.h:87]() |
| `misadaption_log` | `std::vector<std::string>` | Debug log of classifier misadaptions [src/ccstruct/pageres.h:92]() |

### Construction and Lifecycle

```mermaid
graph LR
    A[BlockList] -->|"PAGE_RES constructor"| B[PAGE_RES]
    B -->|"Iterates rows"| C[BLOCK_RES]
    C -->|"Iterates words"| D[ROW_RES]
    D -->|"Instantiates"| E[WERD_RES]
```
*Data flow during PAGE_RES construction from layout analysis blocks.*

Sources: [src/ccstruct/pageres.cpp:78-88](), [src/ccstruct/pageres.h:107-110]()

---

## BLOCK_RES: Text Block Results

`BLOCK_RES` represents a single block of text identified during page segmentation. Each block typically corresponds to a paragraph, column, or other logical text region.

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `block` | `BLOCK*` | Pointer to geometric block from page segmentation [src/ccstruct/pageres.h:120]() |
| `char_count` | `int32_t` | Character count in this block [src/ccstruct/pageres.h:121]() |
| `rej_count` | `int32_t` | Rejected character count in this block [src/ccstruct/pageres.h:122]() |
| `font_class` | `int16_t` | Dominant font class in block [src/ccstruct/pageres.h:123]() |
| `row_res_list` | `ROW_RES_LIST` | Linked list of text rows in block [src/ccstruct/pageres.h:129]() |
| `x_height` | `float` | Estimated x-height for the block [src/ccstruct/pageres.h:125]() |

Sources: [src/ccstruct/pageres.h:118-136](), [src/ccstruct/pageres.cpp:96-112]()

---

## ROW_RES: Text Line Results

`ROW_RES` represents a single line of text. It wraps the geometric `ROW` structure with recognition-specific data.

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `row` | `ROW*` | Pointer to geometric row from page segmentation [src/ccstruct/pageres.h:144]() |
| `char_count` | `int32_t` | Character count in this row [src/ccstruct/pageres.h:145]() |
| `rej_count` | `int32_t` | Rejected character count in this row [src/ccstruct/pageres.h:146]() |
| `whole_word_rej_count` | `int32_t` | Count of entirely rejected words [src/ccstruct/pageres.h:147]() |
| `word_res_list` | `WERD_RES_LIST` | Linked list of word results in reading order [src/ccstruct/pageres.h:148]() |

Sources: [src/ccstruct/pageres.h:142-155](), [src/ccstruct/pageres.cpp:120-174]()

---

## WERD_RES: Word Recognition Results

`WERD_RES` is a complex result structure containing all recognition information for a single word, including alternative interpretations, segmentation options, and metadata.

### Core Recognition Data

```mermaid
graph TD
    WERD_RES[WERD_RES]
    WORD[InputWERD]
    BOX[BoxWord]
    MATRIX[RatingsMatrix]
    
    WERD_RES -->|"word"| WORD
    WERD_RES -->|"bln_boxes"| BOX
    WERD_RES -->|"ratings"| MATRIX
```
*Core components held inside a WERD_RES instance.*

Sources: [src/ccstruct/pageres.h:184-194]()

### Ratings Matrix

The ratings structure uses a `GENERIC_2D_ARRAY` of `BLOB_CHOICE_LIST` pointers (`MATRIX`) to store segmentation search alternatives where multiple blobs form characters or ligatures [src/ccstruct/matrix.h:47-51](), [src/ccstruct/matrix.h:8-10]().

Sources: [src/ccstruct/matrix.h:47-73]()

---

## BLOB_CHOICE: Character Alternatives

`BLOB_CHOICE` represents a single character interpretation with its confidence metrics. Multiple `BLOB_CHOICE` objects are stored in lists to represent alternatives for a character position [src/ccstruct/ratngs.h:56-80]().

### BLOB_CHOICE Structure

| Member | Type | Purpose |
|--------|------|---------|
| `unichar_id_` | `UNICHAR_ID` | Character ID in the unicharset [src/ccstruct/ratngs.h:199]() |
| `rating_` | `float` | Negative log probability (lower is better) [src/ccstruct/ratngs.h:85-87]() |
| `certainty_` | `float` | Certainty metric (higher is better) [src/ccstruct/ratngs.h:88-90]() |
| `fontinfo_id_` | `int16_t` | Font identified for this character [src/ccstruct/ratngs.h:204]() |
| `script_id_` | `int` | Script type (Latin, Arabic, etc.) [src/ccstruct/ratngs.h:119-121]() |
| `classifier_` | `BlobChoiceClassifier` | Which classifier produced this choice [src/ccstruct/ratngs.h:134-136]() |

Sources: [src/ccstruct/ratngs.h:56-144](), [src/ccstruct/ratngs.cpp:89-107]()

---

## WERD_CHOICE: Word-Level Choice

`WERD_CHOICE` represents a complete word interpretation as a sequence of character IDs with associated confidence metrics.

Sources: [src/ccstruct/ratngs.h:35-45]()

---

## Data Flow Summary

### Complete Pipeline

```mermaid
graph TD
    BlockList[BlockList] --> PAGE_RES[PAGE_RES]
    PAGE_RES --> BLOCK_RES[BLOCK_RES]
    BLOCK_RES --> ROW_RES[ROW_RES]
    ROW_RES --> WERD_RES[WERD_RES]
    WERD_RES --> BLOB_CHOICE[BLOB_CHOICE]
```
*End-to-end traversal flow through the PAGE_RES hierarchy.*

Sources: [src/ccstruct/pageres.cpp:78-112](), [src/ccstruct/pageres.h:77-155]()

---

# Page: Word Recognition and Chopping

# Word Recognition and Chopping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/applybox.cpp](src/ccmain/applybox.cpp)
- [src/ccmain/tfacepp.cpp](src/ccmain/tfacepp.cpp)
- [src/ccstruct/boxread.cpp](src/ccstruct/boxread.cpp)
- [src/ccstruct/boxread.h](src/ccstruct/boxread.h)
- [src/ccstruct/seam.cpp](src/ccstruct/seam.cpp)
- [src/ccstruct/seam.h](src/ccstruct/seam.h)
- [src/ccstruct/stepblob.h](src/ccstruct/stepblob.h)
- [src/wordrec/chopper.cpp](src/wordrec/chopper.cpp)
- [src/wordrec/findseam.cpp](src/wordrec/findseam.cpp)
- [src/wordrec/lm_state.h](src/wordrec/lm_state.h)
- [src/wordrec/tface.cpp](src/wordrec/tface.cpp)
- [src/wordrec/wordrec.cpp](src/wordrec/wordrec.cpp)
- [src/wordrec/wordrec.h](src/wordrec/wordrec.h)

</details>



This document details the architecture and implementation of Tesseract's legacy word recognition engine (`Wordrec`), which handles character segmentation via chopping, seam finding, segmentation search, merging/association of broken fragments, and the `applybox` training pipeline.

---

## 1. Overview and Core Class Structure

The legacy word recognizer is encapsulated in the `Wordrec` class, which inherits from `Classify` `[src/wordrec/wordrec.h:41]()`. When the legacy engine is enabled (`DISABLED_LEGACY_ENGINE` is not defined), `Wordrec` coordinates blob chopping, candidate scoring via the adaptive classifier, beam search over the segmentation graph guided by the language model (`LanguageModel`), and bounding-box training alignment (`applybox`).

```mermaid
graph TD
    A["WERD_RES"] --> B["Wordrec::cc_recog"]
    B --> C["Wordrec::chop_word_main"]
    C --> D["Wordrec::attempt_blob_chop"]
    D --> E["Wordrec::choose_best_seam"]
    E --> F["SEAM"]
    F --> G["AdaptiveClassifier"]
    G --> H["Ratings Matrix"]
    H --> I["LanguageModel / Segmentation Search"]
    I --> J["Best Choice & Alternatives"]

    subclass A,B,C,D,E,F,G,H,I,J code
```
*Sources: `[src/wordrec/wordrec.h:41](), [src/wordrec/tface.cpp:122](), [src/wordrec/chopper.cpp:207](), [src/wordrec/findseam.cpp:103](), [src/ccstruct/seam.h:35]()`*

---

## 2. The Chopping Engine

The chopper attempts to split touching characters by finding concavities and constructing valid cuts (`SPLIT` objects) across a blob's outlines.

### Chopping Control and Execution
- **`Wordrec::attempt_blob_chop()`**: Invoked to split a given `TBLOB` `[src/wordrec/chopper.cpp:207]()`. If `repair_unchopped_blobs` is active, outline trees are preserved via `preserve_outline_tree()` before applying shallow copies and seam insertion `[src/wordrec/chopper.cpp:209]()-212`.
- **Outline Preservation**: `preserve_outline_tree()` and `restore_outline_tree()` maintain backup states of outline loops using `runlength` flags to allow backtracking during unsuccessful chops `[src/wordrec/chopper.cpp:113]()-157`.

```cpp
// Example configuration parameters controlling the chopper in Wordrec constructor:
BOOL_MEMBER(chop_enable, 1, "Chop enable", params());
INT_MEMBER(chop_min_outline_points, 6, "Min Number of Points on Outline", params());
INT_MEMBER(chop_seam_pile_size, 150, "Max number of seams in seam_pile", params());
```
*Sources: `[src/wordrec/wordrec.cpp:60]()-66`, `[src/wordrec/chopper.cpp:113]()-157`*

---

## 3. Seam Finding and Evaluation

A `SEAM` represents one or more individual split points across character outlines that divide a single blob into multiple independent sub-blobs.

### Seam Queue Management
- **`Wordrec::choose_best_seam()`**: Evaluates and combines partial split points stored in a `SeamQueue` priority queue `[src/wordrec/findseam.cpp:103]()`.
- **Budgets and Safeguards**: To prevent infinite loops or excessive CPU consumption on degenerate inputs (e.g., complex binary noise), `choose_best_seam()` checks both per-word (`seam_evals_remaining_`) and per-pass (`seam_evals_pass_remaining_`) budgets `[src/wordrec/findseam.cpp:118]()-128`.
- **`SEAM` Class Operations**: Defined in `src/ccstruct/seam.h`, `SEAM` provides methods for checking health (`IsHealthy`), preparing insertions (`PrepareToInsertSeam`), applying cuts (`ApplySeam`), and reverting them (`UndoSeam`) `[src/ccstruct/seam.h:35]()-155`.

```mermaid
graph TD
    A["SPLIT Point"] --> B["Wordrec::choose_best_seam"]
    B --> C["SeamQueue::Push"]
    C --> D{"Budget Exhausted?"}
    D -- Yes --> E["Keep Best Seam Found"]
    D -- No --> F["Pop Best SeamPair"]
    F --> G["SEAM::ApplySeam"]
    G --> H["Classifier / Validation"]

    subclass A,B,C,D,E,F,G,H code
```
*Sources: `[src/wordrec/findseam.cpp:103]()-161`, `[src/ccstruct/seam.h:35]()-155`*

---

## 4. Segmentation Search and the Associator

Once blobs are chopped and classified, Tesseract builds a ratings matrix where columns represent character chunks and rows represent classifications (`BLOB_CHOICE` lists).

### State and Viterbi Search
- **`SegSearchPending`**: Tracks which columns or rows in the ratings matrix require re-classification or re-combination during the search `[src/wordrec/wordrec.h:111]()`.
- **`ViterbiStateEntry`**: Stores path history, linguistic costs, n-gram info (`LanguageModelNgramInfo`), active dawgs (`LanguageModelDawgInfo`), and consistency flags during the beam search `[src/wordrec/lm_state.h:92]()`.
- **Associator**: Controlled by `wordrec_enable_assoc` and `force_word_assoc`, the associator merges adjacent broken character pieces (up to `wordrec_max_join_chunks`) to test compound blob hypotheses `[src/wordrec/wordrec.cpp:52]()-55`, `[src/wordrec/wordrec.cpp:102]()`.

```mermaid
graph TD
    A["Ratings Matrix (Columns & Rows)"] --> B["SegSearchPending"]
    B --> C["ViterbiStateEntry List"]
    C --> D["LanguageModel (Dawgs & Ngrams)"]
    D --> E["Consistency Check (Case / Script)"]
    E --> F["Best Path Selection"]

    subclass A,B,C,D,E,F code
```
*Sources: `[src/wordrec/wordrec.h:111]()-145`, `[src/wordrec/lm_state.h:92]()-111`, `[src/wordrec/wordrec.cpp:52]()-102`*

---

## 5. Applybox and Box Training Path

The `applybox` pipeline aligns ground-truth bounding boxes from `.box` files with image blobs, driving legacy character-level and word-level training without requiring an initially trained classifier (bootstrapping).

### Key Functions and Data Flow
- **`ReadAllBoxes()` / `ReadMemBoxes()`**: Parses box file records from disk or memory into `TBOX` and UTF-8 label vectors `[src/ccstruct/boxread.cpp:78](), [src/ccstruct/boxread.cpp:99]()`.
- **`Tesseract::ApplyBoxes()`**: Coordinates per-page re-segmentation `[src/ccmain/applybox.cpp:110]()`. It resets per-pass seam evaluation budgets (`ResetSeamEvalsBudget()`) to prevent fuzz-test regressions (`OSS-Fuzz issue 4775901406232576`) `[src/ccmain/applybox.cpp:122]()`.
- **Resegmentation**: Depending on whether blob-mode or word/line-mode is active, `ResegmentCharBox()` or `ResegmentWordBox()` splits and groups blobs to match truth annotations `[src/ccmain/applybox.cpp:138]()-143`.

| Function | File Path | Role |
| :--- | :--- | :--- |
| `ReadAllBoxes` | `src/ccstruct/boxread.cpp` | Reads and validates box definitions from a `.box` file. |
| `Tesseract::ApplyBoxes` | `src/ccmain/applybox.cpp` | Main entry point for box-guided re-segmentation and training preparation. |
| `SetupApplyBoxes` | `src/ccmain/applybox.cpp` | Initializes word structures and chops blobs maximally for training passes. |
| `ResegmentCharBox` | `src/ccmain/applybox.cpp` | Aligns character-level boxes with chopped blob segments. |

*Sources: `[src/ccstruct/boxread.cpp:78]()-99`, `[src/ccmain/applybox.cpp:110]()-156`*

---

## Sources
- `[src/wordrec/wordrec.h]()`
- `[src/ccstruct/boxread.cpp]()`
- `[src/ccstruct/boxread.h]()`
- `[src/ccmain/applybox.cpp]()`
- `[src/wordrec/chopper.cpp]()`
- `[src/wordrec/findseam.cpp]()`
- `[src/wordrec/wordrec.cpp]()`
- `[src/wordrec/tface.cpp]()`
- `[src/wordrec/lm_state.h]()`
- `[src/ccstruct/seam.cpp]()`
- `[src/ccstruct/seam.h]()`

---

# Page: Dictionary and Language Model

# Dictionary and Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/params_training_featdef.h](src/ccstruct/params_training_featdef.h)
- [src/ccutil/object_cache.h](src/ccutil/object_cache.h)
- [src/ccutil/scanutils.cpp](src/ccutil/scanutils.cpp)
- [src/classify/intfx.cpp](src/classify/intfx.cpp)
- [src/dict/context.cpp](src/dict/context.cpp)
- [src/dict/dawg.h](src/dict/dawg.h)
- [src/dict/dawg_cache.cpp](src/dict/dawg_cache.cpp)
- [src/dict/dawg_cache.h](src/dict/dawg_cache.h)
- [src/dict/dict.cpp](src/dict/dict.cpp)
- [src/dict/dict.h](src/dict/dict.h)
- [src/dict/permdawg.cpp](src/dict/permdawg.cpp)
- [src/dict/stopper.cpp](src/dict/stopper.cpp)
- [src/dict/stopper.h](src/dict/stopper.h)
- [src/dict/trie.cpp](src/dict/trie.cpp)
- [src/dict/trie.h](src/dict/trie.h)
- [src/wordrec/language_model.cpp](src/wordrec/language_model.cpp)
- [src/wordrec/language_model.h](src/wordrec/language_model.h)
- [src/wordrec/params_model.cpp](src/wordrec/params_model.cpp)
- [src/wordrec/params_model.h](src/wordrec/params_model.h)
- [src/wordrec/pieces.cpp](src/wordrec/pieces.cpp)
- [src/wordrec/segsearch.cpp](src/wordrec/segsearch.cpp)

</details>



This page documents Tesseract's dictionary management, word graph representations (DAWGs and Tries), caching mechanisms, permuters, stoppers, ambiguity handling, and the integration of language statistics within the segmentation search framework.

## Purpose and Scope

The dictionary and language model subsystem restricts and scores the recognition hypotheses generated by Tesseract's classifiers. It validates candidate words against known dictionaries, applies contextual probability models, handles character and word-level ambiguities, and guides the segmentation search (`SegSearch`) via the `Dict` and `LanguageModel` classes [src/dict/dict.h:94](), [src/wordrec/language_model.cpp]().

---

## The Dict Class

The `Dict` class acts as the central hub for dictionary operations, language rules, permuters, and user-defined exceptions. It manages parameters controlling word validation, penalties for non-dictionary words, user word files, and hyphenation.

- **Initialization & Configuration**: Manages parameters such as `load_system_dawg`, `load_freq_dawg`, `user_words_file`, and segmentation penalty multipliers (`segment_penalty_dict_frequent_word`, `segment_penalty_dict_nonword`) [src/dict/dict.cpp:50-89]().
- **Character Classification Helpers**: Provides inline checks for compound markers (`-`, `/`), apostrophes, and punctuation [src/dict/dict.h:115-130]().

```
+---------------------------------------------------------------+
|                           Dict                                |
|  - letter_is_okay_                                            |
|  - probability_in_context_                                    |
|  - DawgVector dawgs_                                          |
|  - DawgCache *dawg_cache_                                     |
+---------------------------------------------------------------+
       |                      |                      |
       v                      v                      v
+--------------+      +---------------+      +------------------+
|    Dawg      |      | DawgCache     |      | Stopper / Ambigs |
| (SquishedDawg|      | (ObjectCache) |      |                  |
|    / Trie)   |      +---------------+      +------------------+
+--------------+
```

Sources:
- `src/dict/dict.h`
- `src/dict/dict.cpp`

---

## DAWG and Trie Word Graphs

Tesseract stores dictionaries and structural patterns using Directed Acyclic Word Graphs (DAWGs) and Tries [src/dict/dawg.h:100](), [src/dict/trie.h:47]().

### Dawg (Abstract Base Class)
`Dawg` provides a unified interface for graph traversal. It defines methods to query whether a word or a prefix exists within the graph (`word_in_dawg`, `prefix_in_dawg`) [src/dict/dawg.h:132-136](). Edges are encoded as 64-bit integers (`EDGE_RECORD`) combining flags (marker, direction, word end) and character references (`UNICHAR_ID`) [src/dict/dawg.h:47-82]().

### Trie (Dynamic Graph)
`Trie` extends `Dawg` to support dynamic insertion and modification of word lists during training or user-word loading [src/dict/trie.h:47](). It maintains a collection of explicit nodes (`TRIE_NODE_RECORD`) with forward and backward edge vectors, supporting operations like `add_word_to_dawg()` and `trie_to_dawg()` (which squashes a Trie into a compact, read-only `SquishedDawg`) [src/dict/trie.h:41-166]().

```
Title: "DAWG and Trie Class Hierarchy"
flowchart TD
    A["Dawg (Abstract Interface)\nsrc/dict/dawg.h"] --> B["SquishedDawg (Compact Read-Only Graph)"]
    A --> C["Trie (Dynamic Graph & Builder)\nsrc/dict/trie.h"]
    C -->|trie_to_dawg()| B
```

Sources:
- `src/dict/dawg.h`
- `src/dict/trie.h`
- `src/dict/trie.cpp`

---

## DAWG Caching

To prevent reloading heavy dictionary files across multiple engine instances or page layouts, Tesseract uses an object caching layer (`ObjectCache`) via `DawgCache` [src/ccutil/object_cache.h:35](). 

- **Reference Counting**: `DawgCache` maps string identifiers (such as file paths) to shared `Dawg` instances [src/ccutil/object_cache.h:31-79]().
- **Memory Management**: Every `Get()` increments an active reference count, while `Free()` and `DeleteUnusedObjects()` clean up unreferenced dictionaries [src/ccutil/object_cache.h:61-109]().

```
Title: "DawgCache Data Flow"
flowchart LR
    A["Caller Request\nDawgCache::Get(filename)"] --> B{"Object in Cache?"}
    B -->|Yes| C["Increment ref count & return pointer"]
    B -->|No| D["Load from disk via loader lambda"]
    D --> E["Store in cache & return"]
```

Sources:
- `src/ccutil/object_cache.h`
- `src/dict/dawg_cache.h`

---

## Permuters

Permuters categorize and weight word hypotheses based on how they match dictionary constraints or heuristic patterns. The permuter type (`PermuterType`) is attached to each `WERD_CHOICE` and dictates the scoring penalty applied during evaluation:

- **`SYSTEM_DAWG_PERM`**: Word matches the main system dictionary.
- **`FREQ_DAWG_PERM`**: Word matches the frequent word dictionary.
- **`USER_DAWG_PERM`**: Word matches user-defined words.
- **`PUNC_DAWG_PERM`**: Sequence matches valid punctuation patterns.
- **`NUMBER_PERM`**: Sequence matches numeric expressions.
- **`PLAIN_TEXT_PERM` / `NGRAM_PERM`**: Fallback or n-gram statistical sequence without strict dictionary membership.

Sources:
- `src/dict/dict.h`
- `src/dict/permdawg.cpp`

---

## Stopper

The Stopper mechanism (`AcceptableChoice`, `AcceptableResult`) halts unnecessary segmentation and classification search paths as soon as a sufficiently high-confidence, valid word choice is discovered [src/dict/stopper.cpp:42-154]().

- **Certainty Thresholds**: Combines a base certainty threshold (`stopper_nondict_certainty_base`) with character-length scaling (`stopper_certainty_per_char`) [src/dict/stopper.cpp:44-88]().
- **Dangerous Ambiguities (`NoDangerousAmbig`)**: Intercepts candidate words and checks whether substitution ambiguities could convert a correct word into an incorrect one [src/dict/stopper.cpp:158-187]().

Sources:
- `src/dict/stopper.cpp`
- `src/dict/stopper.h`

---

## Ambiguities

Ambiguity handling resolves known character confusion sets (both explicit replacement rules and conditional/dangerous ambiguities) defined in `.traineddata` ambiguity tables.

- **Replace Ambigs**: Automatically substitute known erroneous character sequences prior to final dictionary lookup [src/dict/stopper.cpp:183-186]().
- **Dangerous Ambigs**: Generates fake blob choices and re-runs path evaluation to ensure that confusable words do not silently corrupt recognition output [src/dict/stopper.cpp:174-187]().

Sources:
- `src/dict/stopper.cpp`

---

## Segmentation-Search Language Model

The language model integration within word recognition (`LanguageModel`, `Wordrec::SegSearch`) combines classifier ratings, DAWG state propagation, and character n-gram probabilities over the segmentation lattice (`MATRIX`) [src/wordrec/language_model.cpp:53](), [src/wordrec/segsearch.cpp:33]().

- **Viterbi Search & Beam Pruning**: Maintains active Viterbi state entries (`ViterbiStateEntry`) at each lattice node, pruned by limits such as `language_model_viterbi_list_max_size` [src/wordrec/language_model.cpp:65]().
- **Pain Points**: Identifies segmentation uncertainty ("pain points") via `LMPainPoints` to direct further chopping, joining, and re-classification [src/wordrec/segsearch.cpp:35-86]().

```
Title: "Segmentation Search and Language Model Architecture"
flowchart TD
    A["Wordrec::SegSearch\nsrc/wordrec/segsearch.cpp"] --> B["LMPainPoints::GenerateInitial\nsrc/wordrec/segsearch.cpp"]
    B --> C["LanguageModel::InitForWord\nsrc/wordrec/language_model.cpp"]
    C --> D["Viterbi Path Evaluation & DAWG Traversal\nDict::go_deeper_dawg_fxn"]
    D --> E{"Acceptable Choice Found?"}
    E -->|No| F["Process SegSearch Pain Point & Reclassify"]
    F --> D
    E -->|Yes| G["Finalize WERD_RES Best Choice"]
```

Sources:
- `src/wordrec/language_model.cpp`
- `src/wordrec/segsearch.cpp`

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/training/classifier_tester.cpp](src/training/classifier_tester.cpp)
- [src/training/cntraining.cpp](src/training/cntraining.cpp)
- [src/training/common/commontraining.cpp](src/training/common/commontraining.cpp)
- [src/training/common/commontraining.h](src/training/common/commontraining.h)
- [src/training/lstmeval.cpp](src/training/lstmeval.cpp)
- [src/training/mftraining.cpp](src/training/mftraining.cpp)
- [src/training/set_unicharset_properties.cpp](src/training/set_unicharset_properties.cpp)
- [src/training/shapeclustering.cpp](src/training/shapeclustering.cpp)
- [src/wordrec/associate.h](src/wordrec/associate.h)

</details>



## Purpose and Scope

The Training System encompasses all components and tools required to create trained language models for Tesseract OCR. This includes synthetic data generation, training data management, neural network training for LSTM models, legacy classifier training, and packaging of trained components into `.traineddata` files.

This parent page provides a high-level overview of the training pipeline. For detailed technical information, refer to the child pages:
- [Training Data Management](#5.1) —ImageData, DocumentData, DocumentCache, and dataset caching strategies
- [LSTM Training](#5.2) — LSTMTrainer, lstmtraining, combine_lang_model, and network architecture
- [Legacy Training Tools](#5.3) — clustering, mftraining, cntraining, shapeclustering, and MasterTrainer
- [Training Tools and Utilities](#5.4) — text2image, Pango rendering, unicharset_extractor, dawg2wordlist/wordlist2dawg, and combine_tessdata
- [Traineddata File Format](#5.5) — traineddata file structure, TessdataManager, and unicharcompress recoder

## Training Pipeline Architecture

The training system follows a multi-stage pipeline from raw data to deployed models, bridging natural language concepts to concrete code implementations across the training binaries and libraries.

Title: Training Pipeline Code Mapping
```mermaid
flowchart TD
    RawData["RawTrainingData"] --> Text2Image["text2image\n(text2image.cpp)"]
    RawData --> UnicharExtract["unicharset_extractor\n(unicharset_extractor.cpp)"]
    Text2Image --> ImageDataStruct["ImageData / DocumentData\n([src/ccstruct/imagedata.h]())"]
    UnicharExtract --> MasterTr["MasterTrainer\n([src/training/common/commontraining.h]())"]
    ImageDataStruct --> MasterTr
    
    MasterTr --> Branch{TrainingMode}
    
    Branch -->|LSTM Mode| LSTMBuild["lstmtrainer\n(LSTMTrainer)"]
    Branch -->|Legacy Mode| LegacyBuild["mftraining / cntraining / shapeclustering\n([src/training/mftraining.cpp](), [src/training/cntraining.cpp](), [src/training/shapeclustering.cpp]())"]
    
    LSTMBuild --> Combine["combine_tessdata\n(TessdataManager)"]
    LegacyBuild --> Combine
    
    Combine --> TraineddataFile["lang.traineddata"]
```
Sources: [src/training/common/commontraining.h:130-131](), [src/training/shapeclustering.cpp:50-67](), [src/training/mftraining.cpp:90-110](), [src/training/cntraining.cpp:122-133]()

## Training Data Management

Training data management revolves around efficiently loading, caching, and serializing training samples and documents. The core classes include `ImageData`, `DocumentData`, and `DocumentCache`, backed by the platform-independent serialization utility `TFile`.

For complete details on sample sets, caching strategies (`CS_SEQUENTIAL` and `CS_ROUND_ROBIN`), and memory management, see [Training Data Management](#5.1).

Sources: [src/ccstruct/imagedata.h:42-143](), [src/ccstruct/imagedata.cpp:46-532]()

## LSTM Training

LSTM neural network training utilizes connectionist temporal classification (CTC) loss, beam search decoders, and specialized evaluation tools. The training is driven by binaries like `lstmtraining` and evaluated using `lstmeval`.

Title: LSTM Training Code Mapping
```mermaid
flowchart TD
    EvalInput["eval_listfile"] --> LstmMgr["TessdataManager\n([src/training/lstmeval.cpp]())"]
    ModelFile["--model / --traineddata"] --> LstmMgr
    LstmMgr --> LstTester["LSTMTester\n([src/training/lstmeval.cpp]())"]
    LstTester --> EvalResult["RunEvalSync()\n(Accuracy Metrics)"]
    
    Checkpoint["Training Checkpoint"] --> LstmTrain["lstmtrainer\n(LSTMTrainer / CTC)"]
    LstmTrain --> LangModel["combine_lang_model"]
    LangModel --> RecodeBeam["RecodeBeamSearch"]
```
Sources: [src/training/lstmeval.cpp:43-68]()

For detailed documentation on the network builder, `LSTMTrainer`, and evaluation utilities, see [LSTM Training](#5.2).

## Legacy Training Tools

The legacy training pipeline relies on feature extraction, prototype clustering, and shape analysis to generate classifiers for the legacy engine mode. 

Title: Legacy Training Code Mapping
```mermaid
flowchart TD
    TrFiles[".tr Files"] --> LoadTr["LoadTrainingData()\n([src/training/common/commontraining.cpp]())"]
    LoadTr --> MasterTrObj["MasterTrainer\n([src/training/common/commontraining.h]())"]
    
    MasterTrObj --> ShapeClust["shapeclustering\n([src/training/shapeclustering.cpp]())"]
    MasterTrObj --> MfTrain["mftraining\n([src/training/mftraining.cpp]())"]
    MasterTrObj --> CnTrain["cntraining\n([src/training/cntraining.cpp]())"]
    
    ShapeClust --> ShapeTableObj["ShapeTable\n([src/training/common/commontraining.cpp]())"]
    MfTrain --> ClusterObj["CLUSTERER / ClusterSamples()\n([src/training/mftraining.cpp]())"]
    CnTrain --> NormProto["WriteNormProtos()\n([src/training/cntraining.cpp]())"]
    
    ShapeTableObj --> OutFiles["inttemp, normproto, pffmtable, shapetable"]
    ClusterObj --> OutFiles
    NormProto --> OutFiles
```
Sources: [src/training/common/commontraining.cpp:130-131](), [src/training/common/commontraining.h:111-131](), [src/training/shapeclustering.cpp:50-67](), [src/training/mftraining.cpp:90-110](), [src/training/cntraining.cpp:122-138]()

For comprehensive coverage of clustering configurations (`CLUSTERCONFIG`), `MasterTrainer`, and output file generation, see [Legacy Training Tools](#5.3).

## Training Tools and Utilities

The Tesseract training suite includes numerous standalone helper binaries and utilities for dataset preparation, string normalization, and component assembly:
- `text2image`: Synthetic image generation using Pango and Cairo.
- `unicharset_extractor`: Character set discovery and ICU property extraction.
- `set_unicharset_properties`: Unicode property management for unicharsets ([src/training/set_unicharset_properties.cpp:39-40]()).
- `wordlist2dawg` / `dawg2wordlist`: DAWG compilation and extraction.
- `combine_tessdata`: Assembly tool for `.traineddata` files.
- `classifier_tester`: Test harness for evaluating shape classifiers (`TessClassifier`) against training data ([src/training/classifier_tester.cpp:119-122]()).

For further details on these utilities and rendering libraries, see [Training Tools and Utilities](#5.4).

Sources: [src/training/set_unicharset_properties.cpp:39-40](), [src/training/classifier_tester.cpp:119-122]()

## Traineddata File Format

The final artifact of the training pipeline is a single `.traineddata` file, which bundles all language-specific components (unicharset, LSTM model, legacy tables, language models, and ambiguities). Components are managed and accessed via `TessdataManager`.

For deep-dive documentation on file structure, compression, and component organization, see [Traineddata File Format](#5.5).

Sources: [src/training/lstmeval.cpp:43-44]()

---

# Page: Training Data Management

# Training Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/detlinefit.cpp](src/ccstruct/detlinefit.cpp)
- [src/ccstruct/detlinefit.h](src/ccstruct/detlinefit.h)
- [src/ccstruct/imagedata.cpp](src/ccstruct/imagedata.cpp)
- [src/ccstruct/imagedata.h](src/ccstruct/imagedata.h)
- [src/lstm/networkscratch.h](src/lstm/networkscratch.h)
- [src/textord/baselinedetect.cpp](src/textord/baselinedetect.cpp)
- [src/textord/baselinedetect.h](src/textord/baselinedetect.h)
- [src/training/common/intfeaturedist.cpp](src/training/common/intfeaturedist.cpp)
- [src/training/common/intfeaturedist.h](src/training/common/intfeaturedist.h)
- [src/training/common/intfeaturemap.cpp](src/training/common/intfeaturemap.cpp)
- [src/training/common/intfeaturemap.h](src/training/common/intfeaturemap.h)
- [src/training/common/sampleiterator.cpp](src/training/common/sampleiterator.cpp)
- [src/training/common/trainingsampleset.cpp](src/training/common/trainingsampleset.cpp)
- [src/training/common/trainingsampleset.h](src/training/common/trainingsampleset.h)

</details>



## Purpose and Scope

This document describes the training data management infrastructure in Tesseract, which handles loading, caching, and serving training samples during LSTM neural network training and classifier training. The system is designed to efficiently manage large training datasets that may not fit entirely in memory.

The core components documented here include `ImageData` (`[src/ccstruct/imagedata.h:62-166]()`), `DocumentData` (`[src/ccstruct/imagedata.h:169-281]()`), `DocumentCache` (`[src/ccstruct/imagedata.h:288-358]()`), and `TrainingSampleSet` (`[src/training/common/trainingsampleset.h:41-158]()`).

---

## System Architecture

The training data management system consists of core classes working together to provide efficient access to training samples while managing memory constraints.

```mermaid
graph TB
    subgraph "Code Entity Hierarchy"
        CACHE["DocumentCache<br/>src/ccstruct/imagedata.h"]
        DOC["DocumentData<br/>src/ccstruct/imagedata.h"]
        IMG["ImageData<br/>src/ccstruct/imagedata.h"]
        SAMPLESET["TrainingSampleSet<br/>src/training/common/trainingsampleset.h"]
    end
    
    subgraph "Serialization & Storage"
        TFILE["TFile<br/>src/ccutil/serialis.h"]
        LSTMF["LSTMF Files<br/>Serialized ImageData"]
    end
    
    CACHE -->|"owns multiple"| DOC
    DOC -->|"owns pages_"| IMG
    SAMPLESET -->|"manages samples"| IMG
    
    DOC -->|"reads via"| TFILE
    IMG -->|"serializes via"| TFILE
    TFILE -->|"reads/writes"| LSTMF
    
    style CACHE fill:#f0e1ff
    style DOC fill:#fff4e1
    style IMG fill:#e1f5ff
    style SAMPLESET fill:#e1ffe1
```

Sources: `[src/ccstruct/imagedata.h:62-358]()`, `[src/training/common/trainingsampleset.h:41-158]()`

---

## ImageData Class

`ImageData` (`[src/ccstruct/imagedata.h:62-166]`) represents a single training sample consisting of an image and its corresponding ground truth text. It supports both character-level boxes and line-level transcriptions.

### Core Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `imagefilename_` | `std::string` | Source image filename [src/ccstruct/imagedata.h:153]() |
| `page_number_` | `int32_t` | Page number for multi-page TIFFs [src/ccstruct/imagedata.h:154]() |
| `image_data_` | `std::vector<char>` | PNG/PNM encoded image bytes [src/ccstruct/imagedata.h:160]() |
| `language_` | `std::string` | Language code (e.g., "eng") [src/ccstruct/imagedata.h:161]() |
| `transcription_` | `std::string` | Full UTF-8 ground truth text [src/ccstruct/imagedata.h:162]() |
| `boxes_` | `std::vector<TBOX>` | Bounding boxes for characters [src/ccstruct/imagedata.h:163]() |
| `box_texts_` | `std::vector<std::string>` | Text for each box [src/ccstruct/imagedata.h:164]() |
| `vertical_text_` | `bool` | Whether text is vertical [src/ccstruct/imagedata.h:165]() |

Sources: `[src/ccstruct/imagedata.h:152-166]()`

### Image Storage Strategy

Images are stored as compressed PNG or PNM data (`[src/ccstruct/imagedata.h:160]()`) rather than uncompressed pixels to reduce memory usage.

```mermaid
graph LR
    PIX["Pix*<br/>Leptonica image"]
    ENCODE["ImageData::SetPix()<br/>src/ccstruct/imagedata.cpp"]
    VECTOR["image_data_<br/>std::vector&lt;char&gt;"]
    DECODE["ImageData::GetPix()<br/>src/ccstruct/imagedata.cpp"]
    PIX2["Pix*<br/>Decoded image"]
    
    PIX --> ENCODE
    ENCODE --> VECTOR
    VECTOR --> DECODE
    DECODE --> PIX2
    
    style VECTOR fill:#e1f5ff
```

Sources: `[src/ccstruct/imagedata.cpp:185-208]()`

### Building ImageData

The static `ImageData::Build()` method constructs an `ImageData` instance from raw data (`[src/ccstruct/imagedata.cpp:59-88]()`).

Sources: `[src/ccstruct/imagedata.cpp:59-88]()`

---

## DocumentData Class

`DocumentData` (`[src/ccstruct/imagedata.h:169-281]()`) manages a collection of `ImageData` pages representing a single training document (an LSTMF file).

### Background Loading and Lifecycle

`DocumentData` uses background threads and `pages_mutex_` (`[src/ccstruct/imagedata.h:272-277]`) to load pages asynchronously.

```mermaid
sequenceDiagram
    participant Trainer
    participant DocumentData
    participant Thread
    participant TFile
    
    Trainer->>DocumentData: GetPage(index)
    alt Page available
        DocumentData->>Trainer: Return page immediately
    else Page not loaded
        DocumentData->>Thread: LoadPageInBackground(index)
        Thread->>TFile: DeSerialize ImageData objects
        Thread->>DocumentData: Populate pages_
        DocumentData->>Trainer: Return page
    end
```

Sources: `[src/ccstruct/imagedata.cpp:443-484]`, `[src/ccstruct/imagedata.cpp:542-630]()`

---

## DocumentCache and Caching Strategies

`DocumentCache` (`[src/ccstruct/imagedata.h:288-358]()`) manages multiple `DocumentData` objects with a global memory limit and supports caching strategies (`[src/ccstruct/imagedata.h:42-55]()`).

### Caching Strategies Enum

- `CS_SEQUENTIAL`: Reads all of one file before moving on to the next (`[src/ccstruct/imagedata.h:42-49]()`). Best for large datasets.
- `CS_ROUND_ROBIN`: Reads one sample from each file in rotation (`[src/ccstruct/imagedata.h:50-54]()`). Best for smaller datasets.

Sources: `[src/ccstruct/imagedata.h:42-55]()`, `[src/ccstruct/imagedata.cpp:709-789]()`

---

## TrainingSampleSet

`TrainingSampleSet` (`[src/training/common/trainingsampleset.h:41-158]()`) is a collection of `TrainingSample` objects used for training or testing classifiers.

### Key Methods

- `AddSample()`: Adds character samples and manages the local unicharset (`[src/training/common/trainingsampleset.cpp:170-192]()`).
- `Serialize()` / `DeSerialize()`: Persists sample sets and associated font maps (`[src/training/common/trainingsampleset.cpp:100-150]()`).
- `ClusterDistance()`: Computes distance between font/class pairs (`[src/training/common/trainingsampleset.h:121-123]()`).

Sources: `[src/training/common/trainingsampleset.h:41-158]`, `[src/training/common/trainingsampleset.cpp:86-192]()`

---

# Page: LSTM Training

# LSTM Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/training/combine_lang_model.cpp](src/training/combine_lang_model.cpp)
- [src/training/common/commandlineflags.h](src/training/common/commandlineflags.h)
- [src/training/common/ctc.h](src/training/common/ctc.h)
- [src/training/common/errorcounter.cpp](src/training/common/errorcounter.cpp)
- [src/training/common/errorcounter.h](src/training/common/errorcounter.h)
- [src/training/common/networkbuilder.cpp](src/training/common/networkbuilder.cpp)
- [src/training/common/networkbuilder.h](src/training/common/networkbuilder.h)
- [src/training/lstmtraining.cpp](src/training/lstmtraining.cpp)
- [src/training/pango/ligature_table.cpp](src/training/pango/ligature_table.cpp)
- [src/training/unicharset/fileio.h](src/training/unicharset/fileio.h)
- [src/training/unicharset/lstmtester.cpp](src/training/unicharset/lstmtester.cpp)
- [src/training/unicharset/lstmtester.h](src/training/unicharset/lstmtester.h)
- [src/training/unicharset/lstmtrainer.cpp](src/training/unicharset/lstmtrainer.cpp)
- [src/training/unicharset/lstmtrainer.h](src/training/unicharset/lstmtrainer.h)
- [src/training/unicharset/unicharset_training_utils.cpp](src/training/unicharset/unicharset_training_utils.cpp)
- [src/training/unicharset/validator.cpp](src/training/unicharset/validator.cpp)
- [src/training/unicharset_extractor.cpp](src/training/unicharset_extractor.cpp)

</details>



## Purpose and Scope

This document describes the LSTM neural network training system in Tesseract, focusing on the model architecture, training executables (`lstmtraining` [src/training/lstmtraining.cpp:76]()), the top-level trainer class (`LSTMTrainer` [src/training/unicharset/lstmtrainer.h:84]()), network construction (`NetworkBuilder` [src/training/common/networkbuilder.cpp:45]()), CTC alignment/loss, language model integration (`combine_lang_model.cpp` [src/training/combine_lang_model.cpp:42]()), and evaluation tools (`LSTMTester` [src/training/unicharset/lstmtester.cpp:25]()). For training data management (`ImageData`, `DocumentCache`), see [Training Data Management](#5.1).

Sources: [src/training/unicharset/lstmtrainer.h:1-125](), [src/training/lstmtraining.cpp:76-150]()

---

## Training Executables and Command-Line Interface

### `lstmtraining` Program

The primary training executable is `lstmtraining`, defined in [src/training/lstmtraining.cpp:76](). It controls the entire iterative training loop, handling dataset loading, network initialization, weight updates, checkpointing, and evaluation callbacks.

Key command-line flags exposed by `lstmtraining` [src/training/lstmtraining.cpp:33-68]():
- `--net_spec`: Defines the network structure using the network description language.
- `--model_output`: Basename for saving output models and checkpoints [src/training/lstmtraining.cpp:46]().
- `--train_listfile`: File listing `.lstmf` training files [src/training/lstmtraining.cpp:47-48]().
- `--eval_listfile`: File listing evaluation files for performance testing [src/training/lstmtraining.cpp:49]().
- `--continue_from`: Existing trained model or checkpoint to extend [src/training/lstmtraining.cpp:45]().
- `--traineddata`: Combined language model data (`.traineddata`) containing character sets, recoders, and dictionaries [src/training/lstmtraining.cpp:62]().
- `--learning_rate`, `--momentum`, `--adam_beta`: Optimization hyperparameters [src/training/lstmtraining.cpp:39-43]().

```mermaid
graph TB
    CLI["lstmtraining main()<br/>src/training/lstmtraining.cpp:76"] --> ParseArgs["Parse Arguments & Check Permissions"]
    ParseArgs --> InitTrainer["LSTMTrainer Initialization<br/>src/training/unicharset/lstmtrainer.cpp:73"]
    InitTrainer --> LoadData["Load Train/Eval Lists"]
    LoadData --> TrainLoop["Iterative Training Loop"]
    TrainLoop --> TrainLine["TrainOnLine() / PrepareForBackward()"]
    TrainLoop --> Checkpoint["MaintainCheckpoints()"]
    TrainLoop --> Eval["LSTMTester / RunEvalAsync()"]
```

Sources: [src/training/lstmtraining.cpp:33-150]()

### `combine_lang_model` Program

The `combine_lang_model` program [src/training/combine_lang_model.cpp:42]() generates the necessary language components (`.traineddata`) required before training an LSTM model. It processes unicharsets, script directories, and optional word/punctuation/number lists.

It invokes `tesseract::CombineLangModel` [src/training/combine_lang_model.cpp:74]() to bundle the unicharset, `UnicharCompress` recoder, and DAWG files into a unified format.

Sources: [src/training/combine_lang_model.cpp:1-79]()

---

## Top-Level Trainer: `LSTMTrainer`

The `LSTMTrainer` class [src/training/unicharset/lstmtrainer.h:84]() inherits from `LSTMRecognizer` and provides methods for forward/backward propagation, loss calculation, CTC alignment, and model checkpointing.

```mermaid
classDiagram
    class LSTMRecognizer {
        +Load(...) bool
        +Serialize(...) bool
        +RecognizeLine(...) void
    }
    
    class LSTMTrainer {
        -DocumentCache training_data_
        -LSTMTrainer* sub_trainer_
        -double error_rates_[]
        +InitNetwork(...) bool
        +TryLoadingCheckpoint(...) bool
        +TrainOnLine(...) bool
        +PrepareForBackward(...) Trainability
        +GridSearchDictParams(...) Trainability
    }
    
    LSTMRecognizer <|-- LSTMTrainer
```

### Key Functions in `LSTMTrainer`
- `TryLoadingCheckpoint()`: Deserializes training state from a checkpoint file, handling unicharset changes and recoder remapping [src/training/unicharset/lstmtrainer.cpp:96-152]().
- `InitNetwork()`: Parses a network specification string and initializes weight tensors via `NetworkBuilder` [src/training/unicharset/lstmtrainer.cpp:160-173]().
- `PrepareForBackward()`: Prepares target outputs and calculates error signals for a single line image [src/training/unicharset/lstmtester.cpp:97]().

Sources: [src/training/unicharset/lstmtrainer.h:84-178](), [src/training/unicharset/lstmtrainer.cpp:73-176]()

---

## Network Builder (`NetworkBuilder`)

The `NetworkBuilder` class [src/training/common/networkbuilder.cpp:45]() parses the network description language and constructs layered neural network architectures.

Supported layer types parsed by `BuildFromString()` [src/training/common/networkbuilder.cpp:88-119]():
- `[ ... ]`: Sequential series (`ParseSeries`) [src/training/common/networkbuilder.cpp:147]()
- `( ... )`: Parallel network branches (`ParseParallel`) [src/training/common/networkbuilder.cpp:171]()
- `L`: LSTM layer (`ParseLSTM`) [src/training/common/networkbuilder.cpp:110]()
- `F`: Fully connected layer (`ParseFullyConnected`) [src/training/common/networkbuilder.cpp:112]()
- `C`: Convolutional layer (`ParseC`) [src/training/common/networkbuilder.cpp:105]()
- `M`: Max pooling layer (`ParseM`) [src/training/common/networkbuilder.cpp:107]()
- `R`: Reversed / bidirectional wrapper (`ParseR`) [src/training/common/networkbuilder.cpp:101]()

```mermaid
graph LR
    Spec["Network Spec String<br/>e.g., '[1,36,0,1 L128 O1]'"] --> Parser["NetworkBuilder::BuildFromString()<br/>src/training/common/networkbuilder.cpp:88"]
    Parser --> Series["Series / Stack"]
    Series --> Layers["Input -> LSTM -> FullyConnected -> Output"]
    Layers --> InitWeights["InitWeights() & SetupNeedsBackprop()"]
```

Sources: [src/training/common/networkbuilder.cpp:45-120]()

---

## CTC (Connectionist Temporal Classification) and Loss Calculation

LSTM training in Tesseract relies on CTC loss when training character sequences without explicit per-frame alignment.
- **Forward-Backward Algorithm**: Aligns network outputs (timesteps × classes) against ground truth label sequences.
- **Target Generation**: `LSTMTrainer` uses bounding boxes or dynamic programming (DP) search guided by unicharset character widths to construct target label matrices.
- **Decoding**: During validation and evaluation, the network outputs are decoded using `RecodeBeamSearch` [src/lstm/recodebeam.cpp:83]() or beam search combined with language dictionaries.

Sources: [src/training/unicharset/lstmtrainer.cpp:32](), [src/lstm/recodebeam.cpp:83-110]()

---

## Evaluation Tools and Error Measurement

### `LSTMTester` Class

The `LSTMTester` class [src/training/unicharset/lstmtester.cpp:25]() manages evaluation datasets (`DocumentCache`) and runs line-level recognition evaluations asynchronously or synchronously.

- `LoadAllEvalData()`: Loads evaluation `.lstmf` files into memory [src/training/unicharset/lstmtester.cpp:30-47]().
- `RunEvalSync()`: Executes synchronous evaluation, computing Character Error Rate (BCER) and Word Error Rate (BWER) across validation pages [src/training/unicharset/lstmtester.cpp:80-128]().
- `RunEvalAsync()`: Runs evaluation in a background worker thread using `std::thread` [src/training/unicharset/lstmtester.cpp:49-76]().

Sources: [src/training/unicharset/lstmtester.cpp:18-138]()

### `ErrorCounter` and Metrics

The `ErrorCounter` class [src/training/common/errorcounter.h:94]() computes classification and recognition error rates.
- `ComputeErrorRate()`: Iterates over sample sets, invoking classifiers and accumulating error metrics such as `CT_UNICHAR_TOP1_ERR`, `CT_REJECT`, and character/word error counts [src/training/common/errorcounter.cpp:45-105]().

Sources: [src/training/common/errorcounter.h:69-125](), [src/training/common/errorcounter.cpp:45-105]()

---

# Page: Legacy Training Tools

# Legacy Training Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/classify/adaptive.cpp](src/classify/adaptive.cpp)
- [src/classify/adaptive.h](src/classify/adaptive.h)
- [src/classify/adaptmatch.cpp](src/classify/adaptmatch.cpp)
- [src/classify/classify.h](src/classify/classify.h)
- [src/classify/cluster.cpp](src/classify/cluster.cpp)
- [src/classify/cluster.h](src/classify/cluster.h)
- [src/classify/clusttool.cpp](src/classify/clusttool.cpp)
- [src/classify/cutoffs.cpp](src/classify/cutoffs.cpp)
- [src/classify/intproto.cpp](src/classify/intproto.cpp)
- [src/classify/intproto.h](src/classify/intproto.h)
- [src/classify/kdtree.cpp](src/classify/kdtree.cpp)
- [src/classify/kdtree.h](src/classify/kdtree.h)
- [src/classify/mfoutline.cpp](src/classify/mfoutline.cpp)
- [src/classify/mfoutline.h](src/classify/mfoutline.h)
- [src/classify/normmatch.cpp](src/classify/normmatch.cpp)
- [src/training/classifier_tester.cpp](src/training/classifier_tester.cpp)
- [src/training/cntraining.cpp](src/training/cntraining.cpp)
- [src/training/common/commontraining.cpp](src/training/common/commontraining.cpp)
- [src/training/common/commontraining.h](src/training/common/commontraining.h)
- [src/training/common/mastertrainer.cpp](src/training/common/mastertrainer.cpp)
- [src/training/common/mastertrainer.h](src/training/common/mastertrainer.h)
- [src/training/lstmeval.cpp](src/training/lstmeval.cpp)
- [src/training/mftraining.cpp](src/training/mftraining.cpp)
- [src/training/set_unicharset_properties.cpp](src/training/set_unicharset_properties.cpp)
- [src/training/shapeclustering.cpp](src/training/shapeclustering.cpp)
- [src/wordrec/associate.h](src/wordrec/associate.h)
- [unittest/CMakeLists.txt](unittest/CMakeLists.txt)
- [unittest/adaptive_test.cc](unittest/adaptive_test.cc)

</details>



## Purpose and Scope

This page documents the legacy engine training tools used to create recognition templates for Tesseract's pattern-based classifier. These tools process training data to generate pre-trained character prototypes, configurations, and cutoff thresholds that are packaged into `.traineddata` files.

**Note:** The legacy training tools are only available when `DISABLED_LEGACY_ENGINE` is not defined. For LSTM neural network training, see [LSTM Training](#5.2). For training data management and utilities like `text2image` and `unicharset_extractor`, see [Training Tools and Utilities](#5.4). For information about the final `.traineddata` file structure, see [Traineddata File Format](#5.5).

Sources: [`src/training/common/commontraining.cpp:18-63`](), [`src/classify/classify.h:27-53`](), [`unittest/CMakeLists.txt:90-92`]()

## Overview

The legacy training system creates integer-based template matching data through a multi-stage process involving clustering, feature extraction, and threshold computation. The core workflow transforms normalized character samples into compact integer prototypes suitable for fast matching.

```mermaid
flowchart TD
    INPUT["Training Samples<br/>━━━━━━━━━━<br/>.tr files with features<br/>Ground truth labels"]
    
    CLUSTER["Clustering Phase<br/>━━━━━━━━━━<br/>src/classify/cluster.cpp<br/>KDTree index"]
    
    MFTRAINING["mftraining<br/>━━━━━━━━━━<br/>Microfeature Training<br/>Creates INT_TEMPLATES_STRUCT"]
    
    CNTRAINING["cntraining<br/>━━━━━━━━━━<br/>Character Normalization<br/>Computes cutoffs"]
    
    SHAPECLUST["shapeclustering<br/>━━━━━━━━━━<br/>Font clustering<br/>Shape analysis"]
    
    MERGE["mergenf.cpp<br/>━━━━━━━━━━<br/>Merge similar protos<br/>Reduce redundancy"]
    
    PROTOS["INT_TEMPLATES_STRUCT<br/>━━━━━━━━━━<br/>Integer prototypes<br/>Configurations<br/>Proto lengths"]
    
    NORMPROTOS["NORM_PROTOS<br/>━━━━━━━━━━<br/>Normalization templates<br/>Statistical descriptors"]
    
    CUTOFFS["Cutoff Arrays<br/>━━━━━━━━━━<br/>uint16_t[MAX_NUM_CLASSES]<br/>Rejection thresholds"]
    
    SHAPETABLE["ShapeTable<br/>━━━━━━━━━━<br/>Font family mappings<br/>Unichar clusters"]
    
    OUTPUT["Output Files<br/>━━━━━━━━━━<br/>inttemp<br/>normproto<br/>pffmtable<br/>shapetable"]
    
    INPUT --> CLUSTER
    CLUSTER --> MFTRAINING
    CLUSTER --> CNTRAINING
    CLUSTER --> SHAPECLUST
    
    MFTRAINING --> MERGE
    MERGE --> PROTOS
    
    CNTRAINING --> NORMPROTOS
    CNTRAINING --> CUTOFFS
    
    SHAPECLUST --> SHAPETABLE
    
    PROTOS --> OUTPUT
    NORMPROTOS --> OUTPUT
    CUTOFFS --> OUTPUT
    SHAPETABLE --> OUTPUT
```

**Legacy Training Pipeline**

Sources: [`src/classify/cluster.cpp:1-40`](), [`src/training/common/mastertrainer.cpp:132-189`](), [`src/classify/intproto.h:108-115`]()

## Clustering Engine

The clustering engine groups similar feature vectors in N-dimensional space to discover character prototypes. It implements hierarchical agglomerative clustering with statistical significance testing.

### Core Data Structures

```mermaid
classDiagram
    class CLUSTERER {
        +int SampleSize
        +PARAM_DESC* ParamDesc
        +int NumberOfSamples
        +KDTREE* KDTree
        +CLUSTER* Root
        +MakeClusterer()
        +MakeSample()
        +MakePrototype()
    }
    
    class CLUSTER {
        +int SampleCount
        +PROTOTYPE* Prototype
        +bool Significant
        +CLUSTER* Left
        +CLUSTER* Right
        +CLUSTER* Parent
    }
    
    class PROTOTYPE {
        +std::vector~float~ Mean
        +PROTOSTYLE Style
        +int NumSamples
        +union Variance
        +union Magnitude
        +union Weight
        +CLUSTER* Cluster
    }
    
    class KDTREE {
        +int KeySize
        +PARAM_DESC* KeyDesc
        +KDNODE* Root
        +KDStore()
        +KDNearestNeighborSearch()
    }
    
    class KDNODE {
        +float* Key
        +void* Data
        +float BranchPoint
        +KDNODE* Left
        +KDNODE* Right
    }
    
    CLUSTERER --> KDTREE
    CLUSTERER --> CLUSTER
    CLUSTER --> PROTOTYPE
    KDTREE --> KDNODE
    CLUSTER --> CLUSTER : "Left/Right"
```

**Clustering Data Structure Hierarchy**

The `CLUSTERER` maintains a `KDTREE` for efficient nearest-neighbor search and a binary tree of `CLUSTER` nodes representing the hierarchical clustering.

Sources: [`src/classify/cluster.cpp:1-35`](), [`src/classify/clusttool.cpp:134-157`](), [`src/classify/adaptive.h:1-50`]()

### Clustering Algorithm

The clustering process uses a bottom-up approach with statistical validation via Hotelling's $T^2$ test and F-distribution tables [`src/classify/cluster.cpp:41-77`]().

```mermaid
flowchart TD
    START["Start with N samples<br/>Each in own cluster"]
    
    KDTREE["Build KDTree<br/>━━━━━━━━━━<br/>KDStore() inserts samples<br/>O(n log n) construction"]
    
    FIND["Find closest pair<br/>━━━━━━━━━━<br/>KDNearestNeighborSearch()<br/>Euclidean distance"]
    
    TEST["Statistical test<br/>━━━━━━━━━━<br/>Hotelling's T² test<br/>F-distribution table"]
    
    MERGE["Merge clusters<br/>━━━━━━━━━━<br/>MakePrototype()<br/>Compute mean, variance"]
    
    UPDATE["Update KDTree<br/>━━━━━━━━━━<br/>Remove old samples<br/>Insert merged prototype"]
    
    CHECK{More clusters<br/>to merge?}
    
    PRUNE["Prune insignificant<br/>━━━━━━━━━━<br/>DeleteInsignificantClusters()<br/>Mark for removal"]
    
    DONE["Clustering complete<br/>━━━━━━━━━━<br/>Return cluster tree"]
    
    START --> KDTREE
    KDTREE --> FIND
    FIND --> TEST
    TEST -->|Significant| MERGE
    TEST -->|Not significant| CHECK
    MERGE --> UPDATE
    UPDATE --> CHECK
    CHECK -->|Yes| FIND
    CHECK -->|No| PRUNE
    PRUNE --> DONE
```

**Clustering Algorithm Flow**

Sources: [`src/classify/cluster.cpp:35-100`](), [`src/classify/clusttool.cpp:168-220`]()

### Prototype Styles

Clusters can be represented with different statistical models controlled by `PROTOSTYLE`:

| Style | Description | Variance Representation | Use Case |
|-------|-------------|-------------------------|----------|
| `spherical` | Equal variance in all dimensions | Single float value | Compact, rotationally symmetric features |
| `elliptical` | Independent variance per dimension | Float array `[N]` | General case, most common |
| `mixed` | Combination of spherical/elliptical | Varies by proto | Complex character classes |
| `automatic` | System chooses optimal style | Determined at runtime | Training time selection |

Sources: [`src/classify/clusttool.cpp:89-104`](), [`src/training/common/commontraining.cpp:85-88`]()

## mftraining - Microfeature Training

The `mftraining` tool converts clustered training data into integer templates (`INT_TEMPLATES_STRUCT`) for the integer matcher [`src/classify/intproto.h:108-115`].

### Command Line Interface

`mftraining` parses command line arguments and config files using `ParseArguments()` [`src/training/common/commontraining.cpp:123-143`] and sets up feature extraction structures.

### Processing Flow and Code Entity Mapping

The bridge from natural language training specifications to the code entities in `mftraining.cpp` and `intproto.cpp` is illustrated below:

```mermaid
flowchart TD
    TR["TrainingFiles [.tr]<br/>━━━━━━━━━━<br/>MasterTrainer::ReadTrainingSamples()"] --> SETUP["SetupForClustering()<br/>━━━━━━━━━━<br/>MasterTrainer"]
    SETUP --> CLUST["ClusterSamples()<br/>━━━━━━━━━━<br/>cluster.cpp"]
    CLUST --> MERGE["MergeInsignificantProtos()<br/>━━━━━━━━━━<br/>mergenf.cpp"]
    MERGE --> ADDCONF["AddConfigToClass()<br/>━━━━━━━━━━<br/>mftraining.cpp"]
    ADDCONF --> CREATE["CreateIntTemplates()<br/>━━━━━━━━━━<br/>src/classify/protos.cpp"]
    CREATE --> INTTEMP["INT_TEMPLATES_STRUCT<br/>━━━━━━━━━━<br/>inttemp output file"]
```

**Natural Language to Code Entity Space: mftraining Pipeline**

Sources: [`src/training/mftraining.cpp:90-140`](), [`src/classify/intproto.cpp:452-480`](), [`src/training/common/mastertrainer.cpp:136-189`]()

### Integer Template Conversion

**Key Functions:**
- `ConvertProto()` - Converts `PROTO_STRUCT` to `INT_PROTO_STRUCT` [`src/classify/classify.h:145-146`]
- `CreateIntTemplates()` - Builds `INT_TEMPLATES_STRUCT` from float protos [`src/classify/classify.h:146`]

**Quantization Details:**
Floating-point parameters `A`, `B`, `C`, and `Angle` are quantized into 8-bit integers (`int8_t`, `uint8_t`) with clamping bounds [`src/classify/intproto.cpp:452-480`].

Sources: [`src/classify/classify.h:145-146`](), [`src/classify/intproto.cpp:452-480`](), [`src/classify/intproto.h:78-115`]()

## cntraining - Character Normalization Training

The `cntraining` tool generates normalization prototypes (`NORM_PROTOS`) and cutoff thresholds based on character geometry statistics [`src/classify/normmatch.cpp:36-44`].

### Normalization Features

Character normalization features capture size and position invariants (`CharNormY`, `CharNormLength`, `CharNormRx`, `CharNormRy`) [`src/classify/normmatch.cpp:94-106`].

### Processing Algorithm

```mermaid
flowchart TD
    INPUT["Training samples<br/>━━━━━━━━━━<br/>Normalized blobs<br/>Character labels"]
    
    EXTRACT["Extract norm features<br/>━━━━━━━━━━<br/>CharNormY, Length<br/>Rx, Ry from blobs"]
    
    CLUSTER["Cluster per class<br/>━━━━━━━━━━<br/>Same clustering engine<br/>PROTOTYPE creation"]
    
    PROTO["NORM_PROTOS<br/>━━━━━━━━━━<br/>Mean vectors<br/>Elliptical variance"]
    
    CUTOFF["Compute cutoffs<br/>━━━━━━━━━━<br/>Statistical thresholds<br/>Per-class rejection"]
    
    WRITE["Write outputs<br/>━━━━━━━━━━<br/>normproto<br/>pffmtable"]
    
    INPUT --> EXTRACT
    EXTRACT --> CLUSTER
    CLUSTER --> PROTO
    PROTO --> CUTOFF
    CUTOFF --> WRITE
```

**cntraining Processing Flow**

Sources: [`src/classify/normmatch.cpp:36-154`](), [`src/classify/clusttool.cpp:114-157`](), [`src/classify/cutoffs.cpp:1-60`]()

## MasterTrainer Integration

The `MasterTrainer` class orchestrates the loading, caching, and evaluation of training samples across multiple font inputs [`src/training/common/mastertrainer.cpp:52-70`].

### MasterTrainer Code Entity Mapping

```mermaid
flowchart TD
    MT["MasterTrainer<br/>━━━━━━━━━━<br/>src/training/common/mastertrainer.cpp"]
    
    UNICHAR["MasterTrainer::LoadUnicharset()<br/>━━━━━━━━━━<br/>Loads UNICHARSET"]
    SAMPLES["MasterTrainer::ReadTrainingSamples()<br/>━━━━━━━━━━<br/>Parses .tr files into TrainingSample"]
    SHAPES["MasterTrainer::master_shapes_<br/>━━━━━━━━━━<br/>ShapeTable management"]
    SERIAL["MasterTrainer::Serialize()<br/>━━━━━━━━━━<br/>Writes trainer state"]
    
    MT --> UNICHAR
    MT --> SAMPLES
    MT --> SHAPES
    MT --> SERIAL
```

**Natural Language to Code Entity Space: MasterTrainer Architecture**

Sources: [`src/training/common/mastertrainer.cpp:52-108`](), [`src/training/common/mastertrainer.cpp:111-130`](), [`src/training/common/mastertrainer.cpp:136-189`]()

## Supporting Data Structures & Serialization

### BIT_VECTOR Operations

Bit vectors encode configuration and prototype memberships using bit-level routines [`src/classify/adaptive.h:74-83`]:
- `NewBitVector(bits)` - Allocates bit vector
- `FreeBitVector(vector)` - Deallocates vector
- `ConfigIsPermanent()` - Checks configuration flags

Sources: [`src/classify/adaptive.h:70-95`](), [`src/classify/intproto.h:46-68`]()

### File I/O and Serialization

Training tools utilize `TFile` and standard streams for reading feature descriptions (`ReadNFloats`, `ReadParamDesc`, `ReadPrototype`) [`src/classify/clusttool.cpp:45-220`] and writing binary/text model components (`inttemp`, `normproto`, `pffmtable`).

Sources: [`src/classify/clusttool.cpp:45-220`](), [`src/classify/cutoffs.cpp:41-60`](), [`src/training/common/mastertrainer.cpp:75-108`]()

## Build Configuration

Legacy training tools are conditionally built when `DISABLED_LEGACY_ENGINE` is not set, linking against `common_training` and `unicharset_training` libraries [`unittest/CMakeLists.txt:90-96`].

Sources: [`unittest/CMakeLists.txt:35-36`](), [`unittest/CMakeLists.txt:90-96`]()

---

# Page: Training Tools and Utilities

# Training Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ambiguous_words.1.asc](doc/ambiguous_words.1.asc)
- [doc/classifier_tester.1.asc](doc/classifier_tester.1.asc)
- [doc/combine_lang_model.1.asc](doc/combine_lang_model.1.asc)
- [doc/lstmeval.1.asc](doc/lstmeval.1.asc)
- [doc/lstmtraining.1.asc](doc/lstmtraining.1.asc)
- [doc/merge_unicharsets.1.asc](doc/merge_unicharsets.1.asc)
- [doc/set_unicharset_properties.1.asc](doc/set_unicharset_properties.1.asc)
- [doc/text2image.1.asc](doc/text2image.1.asc)
- [src/ccstruct/dppoint.cpp](src/ccstruct/dppoint.cpp)
- [src/lstm/series.cpp](src/lstm/series.cpp)
- [src/textord/textlineprojection.cpp](src/textord/textlineprojection.cpp)
- [src/training/ambiguous_words.cpp](src/training/ambiguous_words.cpp)
- [src/training/common/commandlineflags.cpp](src/training/common/commandlineflags.cpp)
- [src/training/dawg2wordlist.cpp](src/training/dawg2wordlist.cpp)
- [src/training/degradeimage.cpp](src/training/degradeimage.cpp)
- [src/training/degradeimage.h](src/training/degradeimage.h)
- [src/training/pango/boxchar.cpp](src/training/pango/boxchar.cpp)
- [src/training/pango/ligature_table.h](src/training/pango/ligature_table.h)
- [src/training/pango/pango_font_info.h](src/training/pango/pango_font_info.h)
- [src/training/pango/stringrenderer.cpp](src/training/pango/stringrenderer.cpp)
- [src/training/pango/stringrenderer.h](src/training/pango/stringrenderer.h)
- [src/training/text2image.cpp](src/training/text2image.cpp)
- [src/training/unicharset/normstrngs.cpp](src/training/unicharset/normstrngs.cpp)
- [src/training/wordlist2dawg.cpp](src/training/wordlist2dawg.cpp)
- [unittest/commandlineflags_test.cc](unittest/commandlineflags_test.cc)
- [unittest/normstrngs_test.cc](unittest/normstrngs_test.cc)
- [unittest/params_model_test.cc](unittest/params_model_test.cc)
- [unittest/shapetable_test.cc](unittest/shapetable_test.cc)

</details>



## Purpose and Scope

This document details the training utilities and helper binaries that support the creation, normalization, dictionary compilation, and packaging of Tesseract OCR model files (`.traineddata`). These programs handle synthetic page generation via Pango/Cairo rendering, image degradation simulation, Unicode string normalization, character set extraction, DAWG dictionary conversion, and component bundling.

For related training subsystems, see:
- Training data structures and sample management: [Training Data Management](#5.1)
- LSTM neural network training (`lstmtraining`): [LSTM Training](#5.2)
- Legacy engine clustering and training: [Legacy Training Tools](#5.3)
- Traineddata file layout and compaction: [Traineddata File Format](#5.5)

---

## Overview of Training Utilities

The training pipeline relies on a set of command-line tools built alongside the core engine libraries:

| Utility | Purpose | Key Source Files |
|---------|---------|------------------|
| `text2image` | Generate synthetic training images and box files using fonts | [src/training/text2image.cpp](), [src/training/pango/stringrenderer.cpp]() |
| `unicharset_extractor` | Extract unique unichars from ground-truth box files | [src/training/unicharset_extractor.cpp]() |
| `set_unicharset_properties` | Assign Unicode properties, scripts, and attributes | [src/training/set_unicharset_properties.cpp]() |
| `merge_unicharsets` | Combine separate unicharset files into a unified set | [src/training/merge_unicharsets.cpp](), [src/training/mergenets.cpp]() |
| `wordlist2dawg` | Compile a text word list into a binary DAWG (Directed Acyclic Word Graph) | [src/training/wordlist2dawg.cpp]() |
| `dawg2wordlist` | Decompile a binary DAWG back into a flat word list | [src/training/dawg2wordlist.cpp]() |
| `combine_tessdata` | Pack or unpack component files into/from a `.traineddata` archive | [src/training/combine_tessdata.cpp](), [src/ccutil/tessdatamanager.cpp]() |

### Training Utilities Data Flow

```mermaid
graph TB
    subgraph "Data Preparation"
        RAW[Raw Text Files<br/>Ground Truth]
        FONTS[System Fonts<br/>TTF / OTF]
    end
    
    subgraph "Synthetic Generation"
        T2I["text2image.cpp:main()"]
        RENDER["StringRenderer::RenderBoxText()"]
        DEGRADE["DegradeImage() in degradeimage.cpp"]
    end
    
    subgraph "Character Set & Normalization"
        NORM["normstrngs.cpp:NormalizeUTF8String()"]
        EXTRACT["unicharset_extractor.cpp"]
        SETPROPS["set_unicharset_properties.cpp"]
    end
    
    subgraph "Dictionary Tools"
        W2D["wordlist2dawg.cpp:main()"]
        D2W["dawg2wordlist.cpp:main()"]
    end
    
    subgraph "Assembly"
        COMBINE["combine_tessdata.cpp:main()"]
        MANAGER["TessdataManager::CombineDataFiles()"]
        TRAINEDDATA[lang.traineddata]
    end
    
    RAW --> T2I
    FONTS --> T2I
    T2I --> RENDER
    RENDER --> DEGRADE
    DEGRADE --> EXTRACT
    
    RAW --> NORM
    NORM --> EXTRACT
    EXTRACT --> SETPROPS
    SETPROPS --> COMBINE
    
    RAW --> W2D
    W2D --> COMBINE
    COMBINE --> MANAGER
    MANAGER --> TRAINEDDATA
    TRAINEDDATA -.-> D2W
```

Sources: [src/training/text2image.cpp:1-738](), [src/training/dawg2wordlist.cpp:1-100](), [src/training/unicharset/normstrngs.cpp:1-181](), [src/ccutil/tessdatamanager.cpp:1-250]()

---

## Synthetic Data Generation (`text2image`)

The `text2image` utility renders UTF-8 input text into synthetic document images using Pango and Cairo, simultaneously producing character bounding box files (`.box`) or LSTM line-level box files.

### Natural Language Space to Code Entity Space: Synthetic Generation

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_TEXT[Input Ground Truth Text File] -->|Renders via Pango/Cairo| NL_IMG[Synthetic Scanned Page Image]
        NL_TEXT -->|Generates Character Coords| NL_BOX[Character Box Coordinates]
    end
    
    subgraph "Code Entity Space"
        NL_TEXT --> C1["text2image.cpp:main()"]
        C1 --> C2["StringRenderer::InitPangoCairo()"]
        C2 --> C3["pango_cairo_create_layout()"]
        C3 --> C4["StringRenderer::RenderBoxText()"]
        C4 --> C5["DegradeImage() in degradeimage.cpp"]
        C5 --> C6["pixRotate() / pixErodeGray()"]
    end
```

Sources: [src/training/text2image.cpp:1-738](), [src/training/pango/stringrenderer.cpp:1-202](), [src/training/degradeimage.cpp:89-171]()

### Core Rendering Architecture

The text rendering pipeline is structured around `StringRenderer` and supporting modules:

- **`text2image.cpp`**: Processes command-line flags (such as `--text`, `--font`, `--ptsize`, `--resolution`, `--degrade_image`), loads the input text file, and controls the page generation loop [src/training/text2image.cpp:58-169]().
- **`StringRenderer`**: Manages a Cairo image surface (`cairo_image_surface_create`), a Pango layout (`pango_cairo_create_layout`), and iterates over text segments to extract precise bounding boxes for grapheme clusters [src/training/pango/stringrenderer.cpp:95-171]().
- **`DegradeImage()`**: Located in [src/training/degradeimage.cpp](), this function simulates a realistic print/copy/scan cycle by applying grayscale erosion, block convolution, random rotational skew (`pixRotate`), salt-and-pepper sensor noise, and gradient illumination ramps [src/training/degradeimage.cpp:89-171]().

Sources: [src/training/text2image.cpp:1-738](), [src/training/pango/stringrenderer.cpp:95-202](), [src/training/degradeimage.cpp:89-171]()

---

## Character Set Management and String Normalization

Character set utilities and normalization modules ensure that raw text matches Unicode and OCR expectations before being embedded in unicharsets or traineddata files.

### Natural Language Space to Code Entity Space: Normalization and Extraction

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_STR[Unicode String / Ground Truth] -->|Normalizes Ligatures/Quotes| NL_NORM[OCR-Normalized String]
        NL_BOXES[Box Files / Text Files] -->|Scans Uniques| NL_SET[Unified UNICHARSET]
    end
    
    subgraph "Code Entity Space"
        NL_STR --> C1["normstrngs.cpp:NormalizeUTF8String()"]
        C1 --> C2["NormalizeUTF8ToUTF32()"]
        C2 --> C3["icu::Normalizer2::getInstance()"]
        C2 --> C4["OCRNormalize()"]
        NL_BOXES --> C5["unicharset_extractor.cpp:main()"]
        C5 --> C6["UNICHARSET::unichar_insert()"]
        C6 --> C7["set_unicharset_properties.cpp:main()"]
    end
```

Sources: [src/training/unicharset/normstrngs.cpp:107-181](), [src/training/unicharset/normstrngs.cpp:1-106]()

### String Normalization (`normstrngs.cpp`)

The [src/training/unicharset/normstrngs.cpp]() module provides routines to normalize UTF-8 and UTF-32 strings using ICU normalizers combined with OCR-specific substitutions (such as mapping curly quotes and em-dashes to standard ASCII punctuation) [src/training/unicharset/normstrngs.cpp:37-138]().

- `NormalizeUTF8String()`: Applies ICU Unicode normalization (`UnicodeNormMode`), optional OCR punctuation normalization (`OCRNorm`), and grapheme segmentation (`GraphemeNorm`) [src/training/unicharset/normstrngs.cpp:107-180]().
- `NormalizeUTF8ToUTF32()`: Converts UTF-8 input to `char32` vectors, strips zero-width joiners/non-joiners when unsupported, and applies `OCRNormalize()` [src/training/unicharset/normstrngs.cpp:107-138]().
- Tested extensively in [unittest/normstrngs_test.cc]() for basic text, ligatures (`ĳ`, `ﬁ`), quotes, em-dashes, and Indic/Thai validation rules [unittest/normstrngs_test.cc:31-155]().

Sources: [src/training/unicharset/normstrngs.cpp:1-181](), [unittest/normstrngs_test.cc:1-155]()

### Unicharset Extraction and Properties

- **`unicharset_extractor`**: Scans ground-truth box files or text files to build the initial character dictionary.
- **`set_unicharset_properties`**: Queries ICU database properties (`u_charType`, `u_charDirection`, script extensions) to assign category, bidi class, and case mappings to each entry in the unicharset.
- **`merge_unicharsets`**: Combines multiple unicharset files into a single unified character set for multi-language or expanded models.

Sources: [src/training/unicharset_extractor.cpp](), [src/training/set_unicharset_properties.cpp](), [src/training/merge_unicharsets.cpp]()

---

## Dictionary Tools (`wordlist2dawg` and `dawg2wordlist`)

Dictionary tools convert between human-readable flat word lists and Tesseract's highly compressed binary DAWG (Directed Acyclic Word Graph) structures.

### Dictionary Pipeline Implementation

- **`wordlist2dawg.cpp`**: Reads a text word list (one word per line) along with a `UNICHARSET` file, constructs a DAWG (or `Trie`), and writes out a binary DAWG file (e.g., `.word-dawg`, `.freq-dawg`) [src/training/wordlist2dawg.cpp]().
- **`dawg2wordlist.cpp`**: Loads a squished DAWG file via `SquishedDawg::Load()` and invokes `Dawg::iterate_words()` with a callback (`WordOutputter::output_word`) to dump all contained words back to a flat text file [src/training/dawg2wordlist.cpp:28-69]().

```cpp
// Example snippet from dawg2wordlist.cpp showing iteration
static int WriteDawgAsWordlist(const UNICHARSET &unicharset, const tesseract::Dawg *dawg,
                               const char *outfile_name) {
  FILE *out = fopen(outfile_name, "wb");
  WordOutputter outputter(out);
  using namespace std::placeholders;
  dawg->iterate_words(unicharset, std::bind(&WordOutputter::output_word, &outputter, _1));
  return fclose(out);
}
```

Sources: [src/training/dawg2wordlist.cpp:28-70](), [src/training/wordlist2dawg.cpp]()

---

## Traineddata Management (`combine_tessdata`)

The `combine_tessdata` utility packages, unpacks, and modifies `.traineddata` archive files, which aggregate all model components (unicharset, LSTM network weights, recoders, and DAWGs).

### TessdataManager Architecture

- **[src/training/combine_tessdata.cpp]()**: Parses options (`-e` to extract, `-u` to unpack, `-d` to display sizes, `-o` to overwrite) [src/training/combine_tessdata.cpp]().
- **`TessdataManager`**: Implemented in [src/ccutil/tessdatamanager.h]() and [src/ccutil/tessdatamanager.cpp](), it manages the TOC (Table of Contents), component offset tables, magic numbers, and component type enumeration (`TessdataType`) [src/ccutil/tessdatamanager.h]().

```mermaid
graph LR
    subgraph "Components"
        C1[lang.unicharset]
        C2[lang.lstm]
        C3[lang.word-dawg]
        C4[lang.config]
    end
    
    subgraph "combine_tessdata"
        M1["combine_tessdata.cpp:main()"]
        M2["TessdataManager::CombineDataFiles()"]
    end
    
    subgraph "Archive"
        A1[lang.traineddata]
    end
    
    C1 --> M1
    C2 --> M1
    C3 --> M1
    C4 --> M1
    M1 --> M2
    M2 --> A1
```

Sources: [src/training/combine_tessdata.cpp:1-200](), [src/ccutil/tessdatamanager.h:1-150](), [src/ccutil/tessdatamanager.cpp:1-200]()

---

## Library Dependencies and Build Integration

Training binaries depend on shared internal libraries configured in CMake and Autotools:

- **`common_training`**: Houses argument parsing (`commandlineflags.cpp`), CTC utilities, network builders, and shared training helpers [src/training/CMakeLists.txt:89-134]().
- **`unicharset_training`**: Links against ICU (`icu-uc`, `icu-i18n`) for character set extraction and Unicode normalization [src/training/CMakeLists.txt:283-308]().
- **`pango_training`**: Links against Pango, Cairo, PangoFT2, PangoCairo, and FontConfig for `text2image` rendering [src/training/CMakeLists.txt:427-446]().

Sources: [src/training/CMakeLists.txt:11-462](), [configure.ac:519-549]()

---

# Page: Traineddata File Format

# Traineddata File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/combine_tessdata.1.asc](doc/combine_tessdata.1.asc)
- [doc/tesseract.1.asc](doc/tesseract.1.asc)
- [src/ccstruct/fontinfo.cpp](src/ccstruct/fontinfo.cpp)
- [src/ccstruct/fontinfo.h](src/ccstruct/fontinfo.h)
- [src/ccutil/bitvector.cpp](src/ccutil/bitvector.cpp)
- [src/ccutil/tessdatamanager.cpp](src/ccutil/tessdatamanager.cpp)
- [src/ccutil/tessdatamanager.h](src/ccutil/tessdatamanager.h)
- [src/ccutil/unicharcompress.cpp](src/ccutil/unicharcompress.cpp)
- [src/ccutil/unicharcompress.h](src/ccutil/unicharcompress.h)
- [src/dict/dawg.cpp](src/dict/dawg.cpp)
- [src/training/combine_tessdata.cpp](src/training/combine_tessdata.cpp)
- [tesseract.pc.cmake](tesseract.pc.cmake)
- [tesseract.pc.in](tesseract.pc.in)
- [unittest/recoder_test.cc](unittest/recoder_test.cc)

</details>



## Purpose and Scope

This page documents the internal file structure, component organization, and management mechanisms of Tesseract's `.traineddata` package format. It details the `TessdataManager` class responsible for reading, writing, and extracting individual components, as well as the `UnicharCompress` recoder class (`RecodedCharID`) which maps high-level unicode character sets into compact integer sequences for neural network processing.

For related information on language resources see [Traineddata File Format](#5.5), for LSTM training see [LSTM Training](#5.2), and for training tools like `combine_tessdata` see [Training Tools and Utilities](#5.4).

**Sources:** [src/ccutil/tessdatamanager.cpp:1-50](), [src/ccutil/unicharcompress.h:1-35]()

## Traineddata Container Architecture

The `.traineddata` file is a single proprietary archive file format that packages all language-specific data components required by both the legacy engine and the LSTM recognition engine. The file begins with a header containing a 32-bit entry count followed by an offset table (`offset_table`), where each entry points to the byte offset of a specific data stream within the memory buffer or file stream.

```mermaid
graph TB
    subgraph "Traineddata File Space"
        TD[".traineddata File"] --> Header["Num Entries (int32_t)"]
        TD --> OffsetTable["Offset Table (int64_t[])"]
        TD --> DataStreams["Component Data Streams"]
    end

    subgraph "Code Entity Space"
        TM["tesseract::TessdataManager<br/>src/ccutil/tessdatamanager.h"]
        Enum["tesseract::TessdataType<br/>src/ccutil/tessdatamanager.h"]
        Load["TessdataManager::Init()<br/>src/ccutil/tessdatamanager.cpp"]
        Get["TessdataManager::GetComponent()<br/>src/ccutil/tessdatamanager.cpp"]

        TM --> Enum
        Load --> TM
        Get --> TM
    end

    OffsetTable -.->|"Indexed by"| Enum
    DataStreams -.->|"Managed by"| Load

    style TD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Traineddata Container Mapping to TessdataManager**

Each component corresponds to an entry in the `TessdataType` enumeration. If a component is absent from a traineddata file, its offset in the table is set to `-1`.

**Sources:** [src/ccutil/tessdatamanager.cpp:110-166](), [src/ccutil/tessdatamanager.cpp:189-214]()

## TessdataManager Implementation

The `TessdataManager` class (`src/ccutil/tessdatamanager.h`) coordinates loading, overwriting, extracting, and serializing `.traineddata` files. It supports both direct file I/O and memory-mapped buffers, alongside optional `libarchive` integration for compressed container formats.

```mermaid
classDiagram
    class TessdataManager {
        -FileReader reader_
        -FileWriter writer_
        -std::string data_file_name_
        -bool is_loaded_
        -bool swap_
        -std::vector<char> entries_[TESSDATA_NUM_ENTRIES]
        +TessdataManager()
        +TessdataManager(FileReader reader)
        +bool Init(const char *data_file_name)
        +bool LoadMemBuffer(const char *name, const char *data, int size)
        +bool GetComponent(TessdataType type, TFile *fp)
        +void OverwriteEntry(TessdataType type, const char *data, int size)
        +bool SaveFile(const char *filename, FileWriter writer) const
        +void Serialize(std::vector<char> *data) const
        +bool CombineDataFiles(const char *input_path, const char *output_filename)
        +bool ExtractToFile(const char *filename) const
    }

    class TFile {
        +Open(const char *data, int size)
        +DeSerialize(uint32_t *value)
        +Serialize(const uint32_t *value)
    }

    TessdataManager --> TFile : "Uses for serialization"
```

**Diagram: TessdataManager Class Structure**

### Key Operations

- **Initialization (`Init`)**: Reads the file or invokes a custom `FileReader` callback, passing the resulting buffer to `LoadMemBuffer`.
- **Endianness Management**: Inspects the entry count during deserialization; if `num_entries > kMaxNumTessdataEntries`, byte-swapping (`swap_ = true`) is automatically enabled for cross-platform compatibility [src/ccutil/tessdatamanager.cpp:120-125]().
- **Component Access (`GetComponent`)**: Retrieves a specific component stream by indexing `entries_[]` and wrapping it in a `TFile` instance.

**Sources:** [src/ccutil/tessdatamanager.cpp:42-166](), [src/ccutil/tessdatamanager.cpp:189-214]()

## UnicharCompress Recoder

The `UnicharCompress` class (`src/ccutil/unicharcompress.h`) and its helper `RecodedCharID` compress and re-encode the language's unicharset into a smaller, optimized alphabet space suitable for neural network (LSTM) classification. This addresses major challenges such as large CJK character sets, Indic scripts, and multi-path ligature expansions.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UCS["UNICHARSET<br/>Full Unicode Symbols"]
        CJK["CJK / Han / Hangul<br/>Thousands of Glyphs"]
        Indic["Indic Scripts<br/>Complex Graphemes"]
        Ligatures["Ligatures (e.g. 'ff', 'fi')"]
    end

    subgraph "Code Entity Space"
        UC["tesseract::UnicharCompress<br/>src/ccutil/unicharcompress.h"]
        RC["tesseract::RecodedCharID<br/>src/ccutil/unicharcompress.h"]
        Comp["UnicharCompress::ComputeEncoding()<br/>src/ccutil/unicharcompress.cpp"]
        Ser["RecodedCharID::Serialize()<br/>src/ccutil/unicharcompress.h"]

        UC --> RC
        Comp --> UC
        RC --> Ser
    end

    UCS -.->|"Mapped by"| Comp
    CJK -.->|"Decomposed into Jamo/Radicals"| RC
    Indic -.->|"Compact Code Sequence"| RC
    Ligatures -.->|"Inserted Null Characters"| RC

    style UC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: UnicharCompress and RecodedCharID Architecture**

### RecodedCharID Implementation

`RecodedCharID` stores a sequence of integer codes up to a maximum length (`kMaxCodeLen = 9`). Each entry represents a sub-token or component activation for the neural network decoder.

```cpp
class RecodedCharID {
  int8_t self_normalized_;
  uint32_t length_;
  std::array<int32_t, kMaxCodeLen> code_;
};
```

- **Hangul**: Decomposed algorithmically into leading consonants, vowels, and trailing consonants (Jamo), utilizing a fixed 3-part code structure [src/ccutil/unicharcompress.cpp:164-169]().
- **Han**: Mapped using radical-stroke tables (`training/langdata/radical-stroke.txt`) to break down complex Chinese characters into sequence codes [src/ccutil/unicharcompress.cpp:152-163]().
- **Ligatures**: Dissected into component character codes interspersed with null activation markers (`<nul>`) to allow the connectionist temporal classification (CTC) beam search to detect repeated symbols [src/ccutil/unicharcompress.h:144-152]().

**Sources:** [src/ccutil/unicharcompress.h:34-129](), [src/ccutil/unicharcompress.cpp:109-170]()

## Component Organization and Management

A fully constructed `[lang].traineddata` file contains multiple individual component streams managed via `combine_tessdata`. The table below lists the primary component suffixes and their corresponding `TessdataType` identifiers:

| File Suffix | TessdataType Enum | Description |
|-------------|-------------------|-------------|
| `.config` | `TESSDATA_OPTIONS` | Language-specific control parameter overrides |
| `.unicharset` | `TESSDATA_CUBE_UNICHARSET` / `UNICHARSET` | Unicode character definitions and properties |
| `.unicharambigs` | `TESSDATA_AMBIGS` | Known character confusion pairs |
| `.inttemp` | `TESSDATA_INTTEMP` | Legacy classifier shape templates |
| `.pffmtable` | `TESSDATA_PFFMTABLE` | Legacy feature expectation table |
| `.normproto` | `TESSDATA_NORMPROTO` | Legacy character normalization prototypes |
| `.word-dawg`, etc. | `TESSDATA_PREFIX + DawgType` | System dictionary word lists and punctuation DAWGs |
| `.lstm` | `TESSDATA_LSTM` | Neural network recognition weights and architecture |
| `.lstm-recoder` | `TESSDATA_LSTM_RECODER` | `UnicharCompress` serialization stream |

**Sources:** [doc/combine_tessdata.1.asc:85-183](), [src/ccutil/tessdatamanager.h:40-95]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccutil/genericvector.h](src/ccutil/genericvector.h)
- [src/ccutil/serialis.cpp](src/ccutil/serialis.cpp)
- [src/ccutil/serialis.h](src/ccutil/serialis.h)
- [src/ccutil/unicity_table.h](src/ccutil/unicity_table.h)
- [src/classify/classify.cpp](src/classify/classify.cpp)

</details>



This document provides an overview of the foundational infrastructure components located in `ccutil` and `ccstruct` that support the Tesseract OCR engine. The core infrastructure consists of generic data structures, serialization systems, spatial indexing utilities, statistical helpers, character/font registries, and parameter management systems used throughout the codebase.

The infrastructure is organized into six main child subsystems:
- [Collection Data Structures](#6.1) — GenericVector, PointerVector, UnicityTable, legacy ELIST/CLIST lists, oldlist, generic heap, and index maps
- [Serialization System](#6.2) — TFile serialization, endianness handling, scanutils, and FileReader/FileWriter callbacks
- [Spatial Indexing and Geometry](#6.3) — BBGrid, GridSearch, IntGrid, KDTree, points/rect geometry primitives, and outlines
- [Statistical Utilities](#6.4) — STATS histogram analysis, LLSQ linear regression, detlinefit, and mathematical helpers
- [Font and Character Information](#6.5) — FontInfo, FontInfoTable, UNICHARSET, UNICHAR, ambiguities, and character metadata management
- [Parameters and Global State](#6.6) — The CCUtil parameter system (`BOOL_VAR`, `INT_VAR`, `STRING_VAR`), parameter loading from config files, and per-instance global state

## Infrastructure Architecture Overview

The following diagram bridges natural language functional spaces to specific code entities within `ccutil` and `ccstruct`:

### Core Infrastructure Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_DynamicArrays["Dynamic Collections"]
        NS_BinaryIO["Binary Serialization"]
        NS_SpatialSearch["Spatial Indexing"]
        NS_CharReg["Character & Font Registry"]
        NS_Params["Parameter Management"]
    end
    
    subgraph "CodeEntitySpace"
        CE_GenericVector["GenericVector<T><br/>src/ccutil/genericvector.h"]
        CE_UnicityTable["UnicityTable<T><br/>src/ccutil/unicity_table.h"]
        CE_TFile["TFile<br/>src/ccutil/serialis.h"]
        CE_BBGrid["BBGrid<BBC><br/>src/textord/bbgrid.h"]
        CE_UNICHARSET["UNICHARSET<br/>src/ccutil/unicharset.h"]
        CE_CCUtil["CCUtil<br/>src/ccutil/ccutil.h"]
    end
    
    NS_DynamicArrays --> CE_GenericVector
    NS_DynamicArrays --> CE_UnicityTable
    NS_BinaryIO --> CE_TFile
    NS_SpatialSearch --> CE_BBGrid
    NS_CharReg --> CE_UNICHARSET
    NS_Params --> CE_CCUtil
    
    style CE_GenericVector fill:#e1f5ff
    style CE_TFile fill:#ffe1e1
    style CE_BBGrid fill:#e1ffe1
    style CE_UNICHARSET fill:#fff4e1
```

Sources: [src/ccutil/genericvector.h:38-189](), [src/ccutil/serialis.h:61-180](), [src/ccutil/unicity_table.h:36-121]()

---

## 6.1 Collection Data Structures

Tesseract implements custom container classes optimized for memory efficiency, deterministic serialization, and specialized iteration patterns. These include dynamic arrays like `GenericVector<T>` [src/ccutil/genericvector.h:38-189](), pointer-owning containers (`PointerVector<T>`), unique mapping structures like `UnicityTable<T>` [src/ccutil/unicity_table.h:36-121](), legacy intrusive lists (`ELIST`, `CLIST`), and heap/index map structures.

For detailed documentation, see **Collection Data Structures** (page 6.1).

Sources: [src/ccutil/genericvector.h:38-189](), [src/ccutil/unicity_table.h:36-121]()

---

## 6.2 Serialization System

The serialization subsystem provides portable binary reading and writing across platforms. The primary entry point is the `TFile` class [src/ccutil/serialis.h:61-180](), which wraps file streams or memory buffers (`LoadDataFromFile` [src/ccutil/serialis.cpp:32-49](), `SaveDataToFile` [src/ccutil/serialis.cpp:53-61]()), handles automatic endianness correction (`FReadEndian`), and accepts custom `FileReader` and `FileWriter` callback signatures [src/ccutil/serialis.h:40-41]().

For detailed documentation, see **Serialization System** (page 6.2).

Sources: [src/ccutil/serialis.h:31-184](), [src/ccutil/serialis.cpp:32-61]()

---

## 6.3 Spatial Indexing and Geometry

Geometric primitives and spatial grids support layout analysis and text extraction. Key classes include `BBGrid<BBC>`, `IntGrid`, `GridSearch<BBC>`, and `KDTree`, alongside standard bounding box, point, and outline structures. These allow fast neighborhood lookups during page segmentation.

For detailed documentation, see **Spatial Indexing and Geometry** (page 6.3).

Sources: [src/textord/bbgrid.h:52-500]()

---

## 6.4 Statistical Utilities

Statistical and mathematical helpers provide histogram analysis via `STATS`, linear regression via `LLSQ`, line fitting via `detlinefit`, and pseudo-random number generation or numerical clamping utilities [src/ccutil/helpers.h:1-100]().

For detailed documentation, see **Statistical Utilities** (page 6.4).

Sources: [src/ccutil/helpers.h:1-100]()

---

## 6.5 Font and Character Information

Character and font metadata management is centered around `UNICHAR`, `UNICHARSET`, `FontInfo`, and `FontInfoTable`. This subsystem handles character encoding, script properties, properties tables, and ambiguity specifications (`UnicharAmbigs`).

For detailed documentation, see **Font and Character Information** (page 6.5).

Sources: [src/ccutil/unicharset.h:1-200](), [src/ccutil/fontinfo.h:1-100]()

---

## 6.6 Parameters and Global State

The Tesseract parameter system provides type-safe global and instance-level configuration variables (`BOOL_VAR`, `INT_VAR`, `STRING_VAR`, `double_MEMBER`) initialized via `CCUtil` [src/classify/classify.cpp:27-43](). Parameters can be queried, modified programmatically, or loaded dynamically from configuration text files (`tessdata/configs/`).

For detailed documentation, see **Parameters and Global State** (page 6.6).

Sources: [src/classify/classify.cpp:27-133]()

---

# Page: Collection Data Structures

# Collection Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/blamer.cpp](src/ccstruct/blamer.cpp)
- [src/ccstruct/blamer.h](src/ccstruct/blamer.h)
- [src/ccutil/clst.h](src/ccutil/clst.h)
- [src/ccutil/elst.h](src/ccutil/elst.h)
- [src/ccutil/elst2.h](src/ccutil/elst2.h)
- [src/ccutil/genericheap.h](src/ccutil/genericheap.h)
- [src/ccutil/genericvector.h](src/ccutil/genericvector.h)
- [src/ccutil/indexmapbidi.cpp](src/ccutil/indexmapbidi.cpp)
- [src/ccutil/indexmapbidi.h](src/ccutil/indexmapbidi.h)
- [src/ccutil/kdpair.h](src/ccutil/kdpair.h)
- [src/ccutil/serialis.cpp](src/ccutil/serialis.cpp)
- [src/ccutil/serialis.h](src/ccutil/serialis.h)
- [src/ccutil/unicity_table.h](src/ccutil/unicity_table.h)
- [src/classify/classify.cpp](src/classify/classify.cpp)
- [src/classify/intfeaturespace.cpp](src/classify/intfeaturespace.cpp)
- [src/classify/intfeaturespace.h](src/classify/intfeaturespace.h)
- [src/classify/mfdefs.h](src/classify/mfdefs.h)
- [src/classify/mfx.cpp](src/classify/mfx.cpp)
- [src/cutil/oldlist.cpp](src/cutil/oldlist.cpp)
- [src/cutil/oldlist.h](src/cutil/oldlist.h)
- [src/wordrec/plotedges.cpp](src/wordrec/plotedges.cpp)
- [src/wordrec/render.cpp](src/wordrec/render.cpp)
- [unittest/indexmapbidi_test.cc](unittest/indexmapbidi_test.cc)

</details>



This document describes the core collection data structures and container classes used throughout Tesseract. These provide foundational infrastructure for managing collections of objects, ranging from dynamic arrays and heaps to specialized linked lists and bidirectional index maps.

**Scope**: This page covers template-based containers (`GenericVector`, `PointerVector`), linked list implementations (`ConsList`, `IntrusiveList`, `IntrusiveForwardList`, legacy `oldlist`), specialized collections (`UnicityTable`, `FontInfoTable`, generic heaps), and index mapping structures (`IndexMap`, `IndexMapBiDi`). For serialization utilities, see [Serialization System](#6.2). For spatial indexing structures, see [Spatial Indexing and Geometry](#6.3).

## Overview

Tesseract implements several collection data structures optimized for performance and memory efficiency across its C++ components:

| Category | Structures | Purpose |
|----------|-----------|---------|
| **Dynamic Arrays** | `GenericVector<T>`, `PointerVector<T>` | Resizable arrays with serialization support |
| **Linked Lists** | `ConsList<T>`, `IntrusiveForwardList<T>`, `IntrusiveList<T>`, `OLDLIST` | Circular linked lists and legacy single-linked lists |
| **Specialized Collections** | `UnicityTable<T>`, `FontInfoTable`, `GenericHeap<T>` | Collections enforcing uniqueness, font metadata, and priority queues |
| **Index Maps** | `IndexMap`, `IndexMapBiDi` | Bidirectional sparse-to-compact space mappings |

These structures prioritize performance and memory efficiency over generic abstraction, reflecting their origins in pre-C++11 codebases while incorporating modern safety checks and serialization support via `TFile`.

Sources: [src/ccutil/genericvector.h:1-189](), [src/ccutil/clst.h:1-185](), [src/ccutil/elst.h:1-176](), [src/ccutil/elst2.h:1-187](), [src/ccutil/unicity_table.h:1-125]()

## GenericVector<T> and PointerVector<T>

`GenericVector<T>` is Tesseract's primary dynamic array implementation, providing functionality similar to `std::vector<T>` with custom serialization support and legacy API compatibility. `PointerVector<T>` extends `GenericVector<T*>` to automatically manage ownership and delete pointed-to objects.

### Class Structure

Diagram: GenericVector and PointerVector Architecture
```mermaid
classDiagram
    class "GenericVector<T>" {
        -int32_t size_used_
        -int32_t size_reserved_
        -T* data_
        -std::function<void(T)> clear_cb_
        +GenericVector()
        +~GenericVector()
        +reserve(int size) void
        +resize(int size, const T& t) void
        +resize_no_init(int size) void
        +size() unsigned
        +empty() bool
        +at(int index) T&
        +back() T&
        +operator[](int index) T&
        +push_back(T object) int
        +pop_back() T
        +insert(const T& t, int index) void
        +remove(int index) void
        +truncate(int size) void
        +clear() void
        +sort() void
        +Serialize(FILE* fp) bool
        +DeSerialize(TFile* fp) bool
    }
    
    class "PointerVector<T>" {
        +~PointerVector()
        +remove(int index) void
        +truncate(int size) void
        +clear() void
        +Serialize(FILE* fp) bool
        +DeSerialize(TFile* fp) bool
    }
    
    "PointerVector<T>" --|> "GenericVector<T*>"
```
Sources: [src/ccutil/genericvector.h:38-189]()

### Key Features & Serialization

- **Dynamic Resizing**: Automatically grows capacity via `double_the_size()` [src/ccutil/genericvector.h:57-58]() when capacity is exhausted.
- **Memory Management**: Initialized with `kDefaultVectorSize`, supporting `reserve()` [src/ccutil/genericvector.h:56]() and `resize_no_init()` [src/ccutil/genericvector.h:64-67]().
- **Serialization Support**: Integrates directly with `TFile` and `FILE*` streams for basic types (`Serialize`/`DeSerialize`), classes (`SerializeClasses`/`DeSerializeClasses`), and pointer collections [src/ccutil/genericvector.h:144-174]().
- **PointerVector Ownership**: When a `PointerVector<T>` is cleared, truncated, or destroyed, it automatically iterates over stored pointers and invokes `delete` on each valid non-null object.

Sources: [src/ccutil/genericvector.h:35-189](), [src/ccutil/serialis.h:90-173]()

---

## List Structures

Tesseract provides three circular linked list implementations (`ConsList`, `IntrusiveForwardList`, `IntrusiveList`) along with a legacy singly-linked list (`oldlist`). All primary list types are **circular** (the last element links back to the first), which simplifies traversal termination and boundary handling.

### List Architecture Comparison

Diagram: List Subsystems and Code Entities
```mermaid
classDiagram
    class "ConsList<T>" {
        +empty() bool
        +length() int32_t
        +sort()
    }
    class "ConsList::Link" {
        +Link* next
        +T* data
    }
    class "IntrusiveForwardList<T>" {
        +empty() bool
        +sort()
    }
    class "IntrusiveForwardList::Link" {
        +T* next
    }
    class "IntrusiveList<T>" {
        +empty() bool
        +sort()
    }
    class "IntrusiveList::Link" {
        +T* prev
        +T* next
    }

    "ConsList<T>" --> "ConsList::Link" : contains
    "IntrusiveForwardList<T>" --> "IntrusiveForwardList::Link" : inherits
    "IntrusiveList<T>" --> "IntrusiveList::Link" : inherits
```
Sources: [src/ccutil/clst.h:36-57](), [src/ccutil/elst.h:75-110](), [src/ccutil/elst2.h:54-85]()

- **`ConsList<T>` (CONS Cell Lists)**: Singly-linked circular list where nodes (`ConsList::Link`) are separate from data elements (`T*`). This allows a single data object to be referenced by multiple lists simultaneously [src/ccutil/clst.h:36-57]().
- **`IntrusiveForwardList<T>` (`ELIST`)**: Singly-linked intrusive list where link pointers are embedded directly inside data objects by inheriting from `IntrusiveForwardList::Link` [src/ccutil/elst.h:75-110]().
- **`IntrusiveList<T>` (`ELIST2`)**: Doubly-linked intrusive list (`prev` and `next` pointers) supporting bidirectional traversal [src/ccutil/elst2.h:54-85]().
- **`OLDLIST`**: Legacy single-linked cons cells used across older utility and recognition modules (`src/cutil/oldlist.h`).

Sources: [src/ccutil/clst.h:36-57](), [src/ccutil/elst.h:75-110](), [src/ccutil/elst2.h:54-85]()

---

## Specialized Collections

### UnicityTable<T> and FontInfoTable

`UnicityTable<T>` is a collection wrapper around `GenericVector<T>` that enforces element uniqueness. Adding an element via `push_back()` checks existing items using `get_index()`; if found, it returns the existing index without duplicating the entry [src/ccutil/unicity_table.h:72-86]().

`FontInfoTable` extends `UnicityTable<FontInfo>` to manage font metadata, universal font identifiers, property bitmasks, and per-character spacing rules (`FontSpacingInfo`) [src/ccstruct/fontinfo.h:64-125]().

Sources: [src/ccutil/unicity_table.h:36-122](), [src/ccstruct/fontinfo.h:64-125]()

### Generic Heap

Tesseract implements generic priority queue / binary heap structures (`GenericHeap<T>` in `src/ccutil/genericheap.h`) used extensively in search algorithms, segmentations, and graph decoding paths to maintain ordered pools of candidate hypotheses.

Sources: [src/ccutil/genericheap.h:1-50]()

---

## Index Maps (`IndexMap` and `IndexMapBiDi`)

`IndexMap` and `IndexMapBiDi` provide bidirectional one-to-one and many-to-one mappings between a sparse discrete space and a compact discrete space. These are heavily used in character sets, feature spaces, and neural network output spaces to compress sparse indices into dense contiguous arrays.

### Mapping Architecture

Diagram: IndexMap and IndexMapBiDi Code Entity Mapping
```mermaid
classDiagram
    class "IndexMap" {
        #int32_t sparse_size_
        #std::vector<int32_t> compact_map_
        +~IndexMap()
        +SparseToCompact(int sparse_index) int
        +CompactToSparse(int compact_index) int
        +SparseSize() int
        +CompactSize() int
        +Serialize(FILE* fp) bool
        +DeSerialize(bool swap, FILE* fp) bool
    }

    class "IndexMapBiDi" {
        -std::vector<int32_t> sparse_map_
        +InitAndSetupRange(int sparse_size, int start, int end) void
        +Init(int size, bool all_mapped) void
        +SetMap(int sparse_index, bool mapped) void
        +Setup() void
        +Merge(int compact_index1, int compact_index2) bool
        +CompleteMerges() void
        +SparseToCompact(int sparse_index) int
    }

    "IndexMapBiDi" --|> "IndexMap" : inherits
```
Sources: [src/ccutil/indexmapbidi.h:44-167]()

### Key Operations

- **`IndexMap`**: Uses a space-efficient representation with binary search (`std::upper_bound`) for `SparseToCompact()` lookups [src/ccutil/indexmapbidi.cpp:33-43]().
- **`IndexMapBiDi`**: Stores the complete forward mapping array (`sparse_map_`) for $O(1)$ bidirectional lookups, and supports collapsing multiple compact indices via `Merge()` and `CompleteMerges()` [src/ccutil/indexmapbidi.cpp:117-190]().
- **Serialization**: Both classes support binary serialization (`Serialize()` and `DeSerialize()`) for integration into traineddata models [src/ccutil/indexmapbidi.cpp:56-76]().

Sources: [src/ccutil/indexmapbidi.h:44-167](), [src/ccutil/indexmapbidi.cpp:1-190]()

---

# Page: Serialization System

# Serialization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/fontinfo.cpp](src/ccstruct/fontinfo.cpp)
- [src/ccstruct/fontinfo.h](src/ccstruct/fontinfo.h)
- [src/ccutil/bitvector.cpp](src/ccutil/bitvector.cpp)
- [src/ccutil/genericvector.h](src/ccutil/genericvector.h)
- [src/ccutil/serialis.cpp](src/ccutil/serialis.cpp)
- [src/ccutil/serialis.h](src/ccutil/serialis.h)
- [src/ccutil/tessdatamanager.cpp](src/ccutil/tessdatamanager.cpp)
- [src/ccutil/tessdatamanager.h](src/ccutil/tessdatamanager.h)
- [src/ccutil/unicharcompress.cpp](src/ccutil/unicharcompress.cpp)
- [src/ccutil/unicharcompress.h](src/ccutil/unicharcompress.h)
- [src/ccutil/unicity_table.h](src/ccutil/unicity_table.h)
- [src/classify/classify.cpp](src/classify/classify.cpp)
- [src/dict/dawg.cpp](src/dict/dawg.cpp)
- [unittest/recoder_test.cc](unittest/recoder_test.cc)

</details>



## Purpose and Scope

The Serialization System provides a unified framework for reading and writing binary data across Tesseract's codebase. It handles data persistence for trained models (`.traineddata` files), training data (`.lstmf` files), and other structured data. The system abstracts platform-specific file I/O, manages endianness conversion, and provides type-safe serialization for primitive types, containers, and complex class hierarchies.

For information about the training data management layer that uses this serialization system, see [Training Data Management](#5.1). For the traineddata file format and model packaging, see [Training Tools and Utilities](#5.4).

Sources: [src/ccutil/serialis.h:1-234](), [src/ccutil/serialis.cpp:1-287](), [src/ccstruct/imagedata.h:1-362]()

---

## Core Architecture

### TFile Class

The `TFile` class [src/ccutil/serialis.h:61-230]() is the central abstraction for file I/O operations. It loads entire files into memory for efficient random access and provides endianness conversion transparently.

Diagram: TFile Class Architecture
```mermaid
graph TB
    subgraph TFileClass["TFile Class (serialis.h:61-230)"]
        TFileMethods[""TFile Methods""]
        data_[""std::vector&lt;char&gt;* data_<br/>In-memory buffer""]
        offset_[""unsigned offset_<br/>Read/write position""]
        swap_[""bool swap_<br/>Byte-swap flag""]
        data_is_owned_[""bool data_is_owned_""]
        is_writing_[""bool is_writing_""]
    end
    
    subgraph OpenMethods["Open Methods"]
        OpenFile[""Open(const char* filename,<br/>FileReader reader)""]
        OpenMem[""Open(const char* data,<br/>size_t size)""]
        OpenFP[""Open(FILE* fp,<br/>int64_t end_offset)""]
    end
    
    subgraph ReadMethods["Read Methods"]
        FRead[""FRead(void* buffer,<br/>size_t size, size_t count)""]
        FReadEndian[""FReadEndian(void* buffer,<br/>size_t size, size_t count)""]
        DeSerialize[""template&lt;T&gt;<br/>DeSerialize(T* data, size_t count)""]
        DeSerializeVec[""template&lt;T&gt;<br/>DeSerialize(std::vector&lt;T&gt;)""]
        DeSerializeStr[""DeSerialize(std::string&)""]
    end
    
    subgraph WriteMethods["Write Methods"]
        OpenWrite[""OpenWrite(std::vector&lt;char&gt;*)""]
        FWrite[""FWrite(const void* buffer,<br/>size_t size, size_t count)""]
        Serialize[""template&lt;T&gt;<br/>Serialize(const T* data, size_t count)""]
        SerializeVec[""template&lt;T&gt;<br/>Serialize(const std::vector&lt;T&gt;)""]
        SerializeStr[""Serialize(const std::string&)""]
        CloseWrite[""CloseWrite(const char* filename,<br/>FileWriter writer)""]
    end
    
    subgraph Callbacks["Callback Types"]
        FileReader[""FileReader = bool(*)(const char*,<br/>std::vector&lt;char&gt;*)""]
        FileWriter[""FileWriter = bool(*)(const std::vector&lt;char&gt;&,<br/>const char*)""]
    end
    
    OpenFile --> data_
    OpenMem --> data_
    OpenFP --> data_
    FileReader --> OpenFile
    
    data_ --> FRead
    offset_ --> FRead
    FRead --> FReadEndian
    swap_ --> FReadEndian
    FReadEndian --> DeSerialize
    FReadEndian --> DeSerializeVec
    FReadEndian --> DeSerializeStr
    
    OpenWrite --> data_
    is_writing_ --> FWrite
    data_ --> FWrite
    FWrite --> Serialize
    FWrite --> SerializeVec
    FWrite --> SerializeStr
    Serialize --> CloseWrite
    FileWriter --> CloseWrite
```

Sources: [src/ccutil/serialis.h:61-230](), [src/ccutil/serialis.cpp:63-70](), [src/ccutil/serialis.cpp:140-193]()

### Key TFile Methods

| Method Signature | Purpose | File Location |
|------------------|---------|---------------|
| `bool Open(const char* filename, FileReader reader)` | Load file into memory using optional custom reader | [src/ccutil/serialis.cpp:170-183]() |
| `bool Open(const char* data, size_t size)` | Load from existing memory buffer | [src/ccutil/serialis.cpp:185-196]() |
| `bool Open(FILE* fp, int64_t end_offset)` | Load from open file handle | [src/ccutil/serialis.cpp:198-223]() |
| `size_t FReadEndian(void* buffer, size_t size, size_t count)` | Read with endianness conversion | [src/ccutil/serialis.cpp:210-219]() |
| `size_t FRead(void* buffer, size_t size, size_t count)` | Raw read without conversion | [src/ccutil/serialis.cpp:221-239]() |
| `size_t FWrite(const void* buffer, size_t size, size_t count)` | Write data (accumulates in buffer) | [src/ccutil/serialis.cpp:272-284]() |
| `template<typename T> bool DeSerialize(T* data, size_t count)` | Type-safe deserialization | [src/ccutil/serialis.h:91-93]() |
| `template<typename T> bool Serialize(const T* data, size_t count)` | Type-safe serialization | [src/ccutil/serialis.h:179-181]() |
| `void set_swap(bool value)` | Manually control endianness conversion | [src/ccutil/serialis.h:75-78]() |

Sources: [src/ccutil/serialis.h:61-230](), [src/ccutil/serialis.cpp:63-284]()

### FileReader and FileWriter Callbacks

The system supports pluggable I/O through function pointer types defined in [src/ccutil/serialis.h:39-41]():

```cpp
// Function pointer types
using FileWriter = bool (*)(const std::vector<char> &data, const char *filename);
```

**Default Implementations:**

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `LoadDataFromFile` | `bool LoadDataFromFile(const char* filename, std::vector<char>* data)` | Reads entire file into vector with `fread` | [src/ccutil/serialis.cpp:32-49]() |
| `SaveDataToFile` | `bool SaveDataToFile(const std::vector<char>& data, const char* filename)` | Writes vector to file with `fwrite` | [src/ccutil/serialis.cpp:53-61]() |

Custom readers/writers enable:
- Compressed file formats (gzip, bzip2)
- Network streaming (HTTP, FTP)
- Embedded resource loading
- Virtual file systems
- Platform-specific storage (Android assets, iOS bundles)

Sources: [src/ccutil/serialis.h:39-47](), [src/ccutil/serialis.cpp:32-61]()

---

## Serialization Type System

### Type Dispatch Mechanism

The serialization system uses C++ template specialization with `constexpr if` to dispatch different serialization strategies based on type traits [src/ccutil/serialis.h:90-190]().

Diagram: Template Method Dispatch in TFile
```mermaid
graph TD
    SerializeCall[""TFile::Serialize&lt;T&gt;(const T* data, size_t count)<br/>serialis.h:179-181""]
    DeSerializeCall[""TFile::DeSerialize&lt;T&gt;(T* data, size_t count)<br/>serialis.h:91-93""]
    
    SerializeCall --> TypeCheck[""constexpr if<br/>Type Category?""]
    DeSerializeCall --> TypeCheck
    
    TypeCheck -->|"std::is_pointer"| PointerPath[""std::vector&lt;T&gt;::Serialize<br/>Loop: uint8_t non_null + T::Serialize<br/>serialis.h:146-164""]
    TypeCheck -->|"std::is_class"| ClassPath[""std::vector&lt;T&gt;::Serialize<br/>Loop: item.DeSerialize(this)<br/>serialis.h:137-145""]
    TypeCheck -->|"std::is_same&lt;std::string&gt;"| StringPath[""std::vector&lt;T&gt;::Serialize<br/>Loop: Serialize(string)<br/>serialis.h:128-136""]
    TypeCheck -->|"Simple Type"| SimplePath[""FWrite/FReadEndian<br/>Bulk read/write<br/>serialis.h:92, 180""]
    
    PointerPath --> WritePtr[""Write: uint8_t(item!=nullptr)<br/>if(non_null) item-&gt;DeSerialize()""]
    ClassPath --> WriteClass[""Write: item.DeSerialize(fp)""]
    StringPath --> WriteStr[""Serialize(std::string&)<br/>uint32_t size + char data<br/>serialis.cpp:98-118""]
    SimplePath --> WriteSimple[""FWrite(data, sizeof(T), count)<br/>serialis.cpp""]
```

Sources: [src/ccutil/serialis.h:90-190](), [src/ccutil/serialis.cpp:94-133]()

### Primitive Type Serialization

**Integers and Floating Point:**
```
Format: [value] (little-endian on disk, converted based on swap_ flag)
Size: sizeof(T) bytes per element
```

Common types: `int8_t`, `uint8_t`, `int16_t`, `uint16_t`, `int32_t`, `uint32_t`, `float`, `double`

Implementation: [src/ccutil/serialis.h:91-93](), [src/ccutil/serialis.h:179-181]()

Sources: [src/ccutil/serialis.h:90-181](), [src/ccutil/serialis.cpp:210-219]()

### String Serialization

**std::string Format:**
```
[uint32_t size] [char data[size]]
```

- Size includes all characters, no null terminator in serialized form
- Empty strings: size=0, no data bytes
- Implementation: [src/ccutil/serialis.cpp:98-118]()

Sources: [src/ccutil/serialis.cpp:98-118]()

### Vector Serialization

**std::vector<T> Format:**
```
[uint32_t count] [element_0] [element_1] ... [element_n-1]
```

The serialization strategy for elements depends on `T`:

| Element Type | Strategy | Code Location |
|--------------|----------|---------------|
| Simple type (int, float) | Bulk read/write, endian conversion if needed | [src/ccutil/serialis.h:166-170]() |
| `std::string` | Loop calling string serialization | [src/ccutil/serialis.h:128-136]() |
| Class with `Serialize()` | Loop calling `item.Serialize(fp)` | [src/ccutil/serialis.h:137-145]() |
| Pointer | Null flag + conditional object | [src/ccutil/serialis.h:146-164]() |

**Safety Limit:** Vector deserialization rejects sizes > 50,000,000 to protect against corrupted data [src/ccutil/serialis.h:102]()

Sources: [src/ccutil/serialis.h:90-190]()

### Class Serialization

Classes participate in serialization by implementing:

```cpp
class MyClass {
public:
    bool Serialize(TFile* fp) const;    // Write to file
    bool DeSerialize(TFile* fp);        // Read from file
};
```

**Contract:**
- Return `false` on I/O error
- Handle all member variables
- Maintain forward/backward compatibility

Sources: [src/ccutil/serialis.h:108-116](), [src/ccstruct/imagedata.cpp:92-147]()

### Pointer and Null Handling

**Pointer Format:**
```
[uint8_t non_null] [object data if non_null != 0]
```

- `non_null = 0`: nullptr, no object data follows
- `non_null = 1`: valid pointer, object serialized
- Used in `PointerVector<T>` and `std::vector<T*>`

Sources: [src/ccutil/serialis.h:146-164](), [src/ccutil/genericvector.h:36-37]()

---

## Container Serialization

### GenericVector

The `GenericVector<T>` class [src/ccutil/genericvector.h:38-189]() provides serialization for Tesseract's legacy container type.

**Binary Format:**
```
[uint32_t size_used_] [T data[0]] [T data[1]] ... [T data[size_used_-1]]
```

**Methods:**

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `Serialize(FILE* fp)` | Write simple types | [src/ccutil/genericvector.h:156]() |
| `Serialize(TFile* fp)` | Write using TFile | [src/ccutil/genericvector.h:157]() |
| `DeSerialize(bool swap, FILE* fp)` | Read with manual endian flag | [src/ccutil/genericvector.h:163]() |
| `DeSerialize(TFile* fp)` | Read using TFile endian handling | [src/ccutil/genericvector.h:164]() |
| `SerializeClasses(FILE* fp)` | Write classes with `T::Serialize()` | [src/ccutil/genericvector.h:168]() |
| `DeSerializeClasses(TFile* fp)` | Read classes with `T::DeSerialize()` | [src/ccutil/genericvector.h:174]() |

Sources: [src/ccutil/genericvector.h:144-174]()

### UnicityTable

`UnicityTable<T>` [src/ccutil/unicity_table.h:37-122]() wraps `GenericVector` to provide unique storage.

**Serialization:** Delegates to underlying `GenericVector`:
- `write(FILE* f, callback)` [src/ccutil/unicity_table.h:112-114]()
- `read(TFile* f, callback)` [src/ccutil/unicity_table.h:115-117]()

Sources: [src/ccutil/unicity_table.h:37-122]()

---

## FontInfo Serialization

### FontInfo Structure

`FontInfo` [src/ccstruct/fontinfo.h:64-143]() stores font metadata and character spacing information.

**Binary Format:**
```
[uint32_t name_length]
[char name[name_length]]           // Font name string (no null)
[uint32_t properties]              // Bit flags: italic, bold, fixed, serif, fraktur
```

**Serialization Functions:**
- `read_info`: [src/ccstruct/fontinfo.cpp:143-160]() - read name and properties
- `write_info`: [src/ccstruct/fontinfo.cpp:162-166]() - write name and properties  
- `read_spacing_info`: [src/ccstruct/fontinfo.cpp:168-201]() - read spacing data
- `write_spacing_info`: [src/ccstruct/fontinfo.cpp:203-209]() - write spacing data

Sources: [src/ccstruct/fontinfo.h:64-143](), [src/ccstruct/fontinfo.cpp:143-209]()

### FontInfoTable

`FontInfoTable` [src/ccstruct/fontinfo.h:160-190]() is a specialized container that extends `GenericVector<FontInfo>`.

**Methods:**
- `Serialize`: [src/ccstruct/fontinfo.cpp:55-57]() - calls `SerializeClasses()`
- `DeSerialize`: [src/ccstruct/fontinfo.cpp:60-63]() - calls `DeSerializeClasses()`

Sources: [src/ccstruct/fontinfo.h:160-190](), [src/ccstruct/fontinfo.cpp:47-63]()

---

## Endianness Handling

### Swap Detection

The serialization system auto-detects endianness mismatches:

```cpp
// From serialis.cpp:72-84
bool TFile::DeSerializeSize(int32_t *pSize) {
  uint32_t size;
  if (FReadEndian(&size, sizeof(size), 1) != 1) return false;
  
  // If size is impossibly large, try byte-swapping
  if (size > data_->size() / 4) {
    swap_ = !swap_;            // Toggle swap flag
    ReverseN(&size, 4);        // Reverse this value
  }
  *pSize = size;
  return true;
}
```

**Auto-detection strategy:**
1. Read size field (first field in most formats)
2. Check if value is plausible (< 1/4 of file size)
3. If implausible, toggle `swap_` flag and retry

Sources: [src/ccutil/serialis.cpp:72-84]()

### Byte Swapping

`ReverseN` reverses N bytes in place. `FReadEndian` applies byte swapping when `swap_` is true [src/ccutil/serialis.cpp:210-219]().

Sources: [src/ccutil/serialis.cpp:210-219](), [src/ccutil/serialis.h:75-78]()

---

## Error Handling

### Return Value Convention

All serialization methods return `bool`:
- `true` = success
- `false` = I/O error or data corruption

### Common Error Conditions

| Error | Detection Point | Example |
|-------|----------------|---------|
| File not found | `TFile::Open()` | [src/ccutil/serialis.cpp:170-183]() |
| Premature EOF | `FRead() != expected` | [src/ccutil/serialis.cpp]() |
| Invalid size | `size > limit` | [src/ccutil/serialis.h:102]() |
| Corrupted data | `DeSerialize() returns false` | Throughout |

Sources: [src/ccutil/serialis.h:85-143](), [src/ccutil/serialis.cpp:170-183]()

---

## Integration Points

### Model Packaging

Trained models use serialization for `.traineddata` packaging (see [Training Tools and Utilities](#5.4)):
- LSTM weights: Serialized via `LSTMRecognizer`
- Dictionary data: DAWG structures
- Font information: `FontInfoTable::Serialize()`
- Unicharset: Character definitions

Sources: [src/ccstruct/fontinfo.cpp:55-63](), [src/ccutil/tessdatamanager.cpp:189-214]()

---

# Page: Spatial Indexing and Geometry

# Spatial Indexing and Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/blobbox.cpp](src/ccstruct/blobbox.cpp)
- [src/ccstruct/ocrblock.cpp](src/ccstruct/ocrblock.cpp)
- [src/ccstruct/ocrblock.h](src/ccstruct/ocrblock.h)
- [src/ccstruct/pdblock.cpp](src/ccstruct/pdblock.cpp)
- [src/ccstruct/pdblock.h](src/ccstruct/pdblock.h)
- [src/ccstruct/points.h](src/ccstruct/points.h)
- [src/ccstruct/polyblk.cpp](src/ccstruct/polyblk.cpp)
- [src/ccstruct/polyblk.h](src/ccstruct/polyblk.h)
- [src/ccstruct/rect.cpp](src/ccstruct/rect.cpp)
- [src/ccstruct/rect.h](src/ccstruct/rect.h)
- [src/ccstruct/stepblob.cpp](src/ccstruct/stepblob.cpp)
- [src/classify/cluster.cpp](src/classify/cluster.cpp)
- [src/classify/cluster.h](src/classify/cluster.h)
- [src/classify/clusttool.cpp](src/classify/clusttool.cpp)
- [src/classify/cutoffs.cpp](src/classify/cutoffs.cpp)
- [src/classify/kdtree.cpp](src/classify/kdtree.cpp)
- [src/classify/kdtree.h](src/classify/kdtree.h)
- [src/classify/mfoutline.cpp](src/classify/mfoutline.cpp)
- [src/classify/mfoutline.h](src/classify/mfoutline.h)
- [src/classify/normmatch.cpp](src/classify/normmatch.cpp)
- [src/textord/bbgrid.cpp](src/textord/bbgrid.cpp)
- [src/textord/bbgrid.h](src/textord/bbgrid.h)
- [src/textord/blkocc.cpp](src/textord/blkocc.cpp)
- [src/textord/colfind.h](src/textord/colfind.h)
- [src/textord/strokewidth.h](src/textord/strokewidth.h)
- [src/wordrec/outlines.h](src/wordrec/outlines.h)
- [unittest/points_test.cc](unittest/points_test.cc)

</details>



## Purpose and Scope

This document describes Tesseract's spatial indexing infrastructure and geometry primitives. This includes `BBGrid`, `GridSearch`, `IntGrid`, `KDTree`, point/rectangle geometry classes (`ICOORD`, `FCOORD`, `TBOX`), and outline structures (`C_OUTLINE`, `MFOUTLINE`, `POLY_BLOCK`). These components enable efficient spatial queries, neighbor searches, coordinate transformations, and feature extraction during layout analysis and classification.

For details on general collection classes used by these structures, see [Collection Data Structures](#6.1). For mathematical and statistical helpers, see [Statistical Utilities](#6.4).

Sources: [src/textord/bbgrid.h:1-175](), [src/ccstruct/points.h:1-156]()

## Architecture Overview

The geometry and spatial indexing system spans several directories (`ccstruct`, `textord`, `classify`), uniting geometric primitives with spatial hashing grids and k-d trees.

```mermaid
graph TB
    subgraph "Geometry Primitives"
        ICOORD["ICOORD<br/>━━━━━━━━━━<br/>Integer point<br/>src/ccstruct/points.h"]
        FCOORD["FCOORD<br/>━━━━━━━━━━<br/>Float vector/coord<br/>src/ccstruct/points.h"]
        TBOX["TBOX<br/>━━━━━━━━━━<br/>Bounding box<br/>src/ccstruct/rect.h"]
        POLY["POLY_BLOCK<br/>━━━━━━━━━━<br/>Polygonal block/region<br/>src/ccstruct/polyblk.h"]
    end

    subgraph "Spatial Grids"
        GridBase["GridBase<br/>━━━━━━━━━━<br/>Base geometry & scale<br/>src/textord/bbgrid.h"]
        BBGrid["BBGrid<br/>━━━━━━━━━━<br/>Bounding box grid<br/>src/textord/bbgrid.h"]
        IntGrid["IntGrid<br/>━━━━━━━━━━<br/>Integer heatmap grid<br/>src/textord/bbgrid.h"]
        GridSearch["GridSearch<br/>━━━━━━━━━━<br/>Multi-pattern iterators<br/>src/textord/bbgrid.h"]
        
        GridBase --> BBGrid
        GridBase --> IntGrid
        BBGrid -.searched by.-> GridSearch
    end

    subgraph "Search and Clustering Trees"
        KDTREE["KDTREE / KDTreeSearch<br/>━━━━━━━━━━<br/>Nearest-neighbor search<br/>src/classify/kdtree.cpp"]
        Clusterer["CLUSTERER / CLUSTER<br/>━━━━━━━━━━<br/>Feature space clustering<br/>src/classify/cluster.cpp"]
        
        KDTREE -.used by.-> Clusterer
    end

    style GridBase fill:#e1f5ff
    style BBGrid fill:#fff4e1
    style KDTREE fill:#d4f1d4
    style ICOORD fill:#ffe1e1
```

Sources: [src/textord/bbgrid.h:51-158](), [src/ccstruct/points.h:35-184](), [src/classify/kdtree.cpp:126-156]()

---

## Points and Rectangle Geometry Primitives

Tesseract defines lightweight classes for 2D points, vectors, bounding boxes, and polygons.

### ICOORD and FCOORD

`ICOORD` [src/ccstruct/points.h:36]() represents a 2D integer point or vector (using `TDimension`, typically `int16_t` or `int32_t`). It supports vector arithmetic operators (`+`, `-`, scalar multiplication, dot product `%`, and cross product `*`), length calculations, angle extraction, and rotation [src/ccstruct/points.h:73-138]().

`FCOORD` [src/ccstruct/points.h:184]() represents a 2D floating-point coordinate or vector, used for precise rotations, sub-pixel positioning, and normalization transforms.

```mermaid
graph LR
    ICOORD["ICOORD<br/>xcoord, ycoord (int)<br/>Dot/Cross products<br/>Bresenham setup"] -->|casts/converts| FCOORD["FCOORD<br/>xcoord, ycoord (float)<br/>Sub-pixel accuracy<br/>Rotation/Scaling"]
```

Sources: [src/ccstruct/points.h:35-228]()

### TBOX and POLY_BLOCK

- **`TBOX`**: Represents an orthogonal bounding box with integer coordinates (`left`, `bottom`, `right`, `top`). It supports intersection testing, area overlap computation, inclusion checks, and bounding box expansion (`+=`).
- **`POLY_BLOCK`**: Represents arbitrary polygonal regions on the page (e.g., text blocks, images, tables, equations). It maintains a vertex list (`ICOORDELT_LIST`) and computes winding numbers to verify point containment and polygon overlap [src/ccstruct/polyblk.cpp:37-180]().

Sources: [src/ccstruct/polyblk.cpp:37-241](), [src/ccstruct/rect.h:25-100]()

---

## Spatial Grids: BBGrid, IntGrid, and GridSearch

`BBGrid` and `IntGrid` partition a 2D bounding space into uniform grid cells to accelerate spatial joins and neighborhood lookups during text line and block finding.

### GridBase and BBGrid

`BBGrid<BBC, BBC_CLIST, BBC_C_IT>` stores bounding box objects (`BBC`) in a 2D array of intrusive/cons lists (`BBC_CLIST`). Because objects can span multiple cells, `BBGrid` permits multi-cell registration using `InsertBBox(bool h_spread, bool v_spread, BBC *bbox)` [src/textord/bbgrid.h:158-175]().

```mermaid
graph TB
    subgraph "BBGrid Memory layout"
        GB[GridBase parameters: gridsize, bleft, tright] --> GridArr[grid_ array of BBC_CLIST cells]
        GridArr --> Cell00[Cell 0,0]
        GridArr --> Cell01[Cell 0,1]
        Cell00 --> ObjA[BBC pointer]
        Cell00 --> ObjB[BBC pointer]
        Cell01 --> ObjA[BBC pointer - multi-cell span]
    end
```

Sources: [src/textord/bbgrid.h:51-175](), [src/textord/bbgrid.cpp:29-63]()

### GridSearch Iterators

`GridSearch<BBC, BBC_CLIST, BBC_C_IT>` iterates over elements in a `BBGrid` across multiple search patterns:

| Pattern | Start Method | Next Method | Purpose |
| :--- | :--- | :--- | :--- |
| **Full Search** | `StartFullSearch()` | `NextFullSearch()` | Iterate all cells top-to-bottom |
| **Radius Search** | `StartRadSearch(x, y, max_radius)` | `NextRadSearch()` | Spiral outward from a center point |
| **Side Search** | `StartSideSearch(x, ymin, ymax)` | `NextSideSearch(right_to_left)` | Horizontal search for vertical overlap |
| **Vertical Search** | `StartVerticalSearch(xmin, xmax, y)` | `NextVerticalSearch(top_to_bottom)` | Vertical search for horizontal overlap |
| **Rectangle Search** | `StartRectSearch(rect)` | `NextRectSearch()` | All objects overlapping a bounding box |

Sources: [src/textord/bbgrid.h:232-363](), [src/textord/bbgrid.h:588-850]()

### IntGrid

`IntGrid` inherits from `GridBase` and maintains a single `int` per cell instead of object lists. It serves as a dense spatial accumulator or heatmap for density analysis, neighbourhood blurring (`NeighbourhoodSum()`), and binarized thresholding (`ThresholdToPix()`) [src/textord/bbgrid.h:95-142](), [src/textord/bbgrid.cpp:131-204]().

Sources: [src/textord/bbgrid.h:95-142](), [src/textord/bbgrid.cpp:65-204]()

---

## KDTree and Feature Space Search

For high-dimensional feature matching in the legacy classifier, Tesseract implements a K-D tree (`KDTREE`) and a $k$-nearest-neighbor search structure (`KDTreeSearch`) [src/classify/kdtree.cpp:126-178]().

```mermaid
graph TB
    subgraph "KDTree Subsystem"
        MakeKDTree["MakeKDTree(KeySize, KeyDesc)<br/>src/classify/kdtree.cpp"] --> KDTREE[KDTREE root & nodes]
        KDTREE --> KDTreeSearch["KDTreeSearch(tree, query_point, k_closest)<br/>src/classify/kdtree.cpp"]
        KDTreeSearch --> MinK["MinK&lt;Key, Value&gt;<br/>Keeps k smallest distances"]
    end
```

### MinK and KDTreeSearch

`MinK<Key, Value>` maintains a bounded collection of the $k$ smallest-keyed elements during recursive tree traversal [src/classify/kdtree.cpp:52-123](). `KDTreeSearch::Search` traverses subtree nodes while pruning branches whose bounding intervals exceed the current worst distance in `MinK` [src/classify/kdtree.cpp:128-178]().

Sources: [src/classify/kdtree.cpp:52-178](), [src/classify/kdtree.h:1-80]()

---

## Outlines and Blobs Geometry

Character geometry relies on outline hierarchies where closed loops of edge points define character blobs (`TBLOB`, `C_BLOB`).

- **`C_OUTLINE`**: Compact integer-coordinate outline structure used in layout analysis and coarse bounding grids.
- **`MFOUTLINE`**: Floating-point micro-feature outline format (`MFEDGEPT` lists) containing position, slope, direction flags, and extremity markers [src/classify/mfoutline.h:28-49]().
- **`ConvertBlob` / `ConvertOutline`**: Functions converting integer `TBLOB` or `TESSLINE` structures into float-based `MFOUTLINE` representations for the legacy classifier [src/classify/mfoutline.cpp:38-89]().

```mermaid
graph LR
    TBLOB["TBLOB / TESSLINE<br/>Integer outline loops"] -->|ConvertBlob| MFOUTLINE["MFOUTLINE<br/>List of MFEDGEPT"]
    MFOUTLINE --> FindDir["FindDirectionChanges()<br/>MarkDirectionChanges()"]
    FindDir --> Classifier["Legacy Classifier Feature Extraction"]
```

Sources: [src/classify/mfoutline.cpp:38-182](), [src/classify/mfoutline.h:28-119]()

---

## Sources

- [src/classify/cluster.cpp]()
- [src/classify/clusttool.cpp]()
- [src/classify/kdtree.cpp]()
- [src/classify/kdtree.h]()
- [src/classify/mfoutline.cpp]()
- [src/classify/mfoutline.h]()
- [src/classify/normmatch.cpp]()
- [src/ccstruct/blobbox.cpp]()
- [src/ccstruct/points.h]()
- [src/ccstruct/polyblk.cpp]()
- [src/textord/bbgrid.cpp]()
- [src/textord/bbgrid.h]()

---

# Page: Statistical Utilities

# Statistical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/detlinefit.cpp](src/ccstruct/detlinefit.cpp)
- [src/ccstruct/detlinefit.h](src/ccstruct/detlinefit.h)
- [src/ccstruct/imagedata.cpp](src/ccstruct/imagedata.cpp)
- [src/ccstruct/imagedata.h](src/ccstruct/imagedata.h)
- [src/ccstruct/linlsq.cpp](src/ccstruct/linlsq.cpp)
- [src/ccstruct/statistc.cpp](src/ccstruct/statistc.cpp)
- [src/ccstruct/statistc.h](src/ccstruct/statistc.h)
- [src/ccutil/errcode.cpp](src/ccutil/errcode.cpp)
- [src/ccutil/errcode.h](src/ccutil/errcode.h)
- [src/ccutil/host.h](src/ccutil/host.h)
- [src/lstm/networkscratch.h](src/lstm/networkscratch.h)
- [src/textord/baselinedetect.cpp](src/textord/baselinedetect.cpp)
- [src/textord/baselinedetect.h](src/textord/baselinedetect.h)
- [unittest/colpartition_test.cc](unittest/colpartition_test.cc)
- [unittest/linlsq_test.cc](unittest/linlsq_test.cc)
- [unittest/matrix_test.cc](unittest/matrix_test.cc)
- [unittest/nthitem_test.cc](unittest/nthitem_test.cc)
- [unittest/rect_test.cc](unittest/rect_test.cc)
- [unittest/stats_test.cc](unittest/stats_test.cc)

</details>



## Purpose and Scope

The Statistical Utilities subsystem provides mathematical and statistical analysis tools used throughout Tesseract for data analysis, clustering, line fitting, and robust regression operations. This page covers the `STATS` class for histogram-based statistical analysis, the `LLSQ` class for linear least squares regression, the `DetLineFit` class for robust deterministic line fitting, and associated mathematical helpers. For spatial indexing structures that use these utilities, see [Spatial Indexing and Geometry](#6.3) [src/ccstruct/statistc.h:28-30](), [src/ccstruct/detlinefit.cpp:3-15](), [unittest/stats_test.cc:12-34]().

**Sources:** [src/ccstruct/statistc.h:28-30](), [src/ccstruct/detlinefit.cpp:3-15](), [unittest/stats_test.cc:12-34]()

---

## Overview Architecture

The statistical utilities consist of primary components bridging natural language analytical concepts to concrete C++ code entities across `ccstruct`:

Title: "Statistical Utilities Architecture and Code Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HistogramAnalysis["HistogramBasedIntegerStatistics"]
        LinearRegression["LinearLeastSquaresRegression"]
        RobustFitting["DeterministicLeastMedianSquaresFitting"]
    end
    
    subgraph "CodeEntitySpace"
        STATS["tesseract::STATS<br/>src/ccstruct/statistc.h"]
        LLSQ["tesseract::LLSQ<br/>src/ccstruct/linlsq.h"]
        DETLINEFIT["tesseract::DetLineFit<br/>src/ccstruct/detlinefit.h"]
        
        STATSADD["STATS::add()<br/>src/ccstruct/statistc.cpp"]
        STATSMODE["STATS::mode()<br/>src/ccstruct/statistc.cpp"]
        LLSQM["LLSQ::m()<br/>src/ccstruct/linlsq.cpp"]
        DETFIT["DetLineFit::Fit()<br/>src/ccstruct/detlinefit.cpp"]
    end
    
    HistogramAnalysis --> STATS
    LinearRegression --> LLSQ
    RobustFitting --> DETLINEFIT
    
    STATS --> STATSADD
    STATS --> STATSMODE
    LLSQ --> LLSQM
    DETLINEFIT --> DETFIT
```

**Sources:** [src/ccstruct/statistc.h:30-145](), [src/ccstruct/detlinefit.h](), [unittest/linlsq_test.cc:18-65]()

---

## STATS Class

The `STATS` class provides histogram-based statistical analysis for integer values within a known range [src/ccstruct/statistc.h:30-38](). It is optimized for cases where the range is small compared to the number of samples, making it efficient for analyzing discrete measurements like pixel coordinates, line heights, or spacing values.

### Construction and Range Management

The `STATS` class maintains an array of buckets representing histogram bins [src/ccstruct/statistc.h:141-145]():

| Constructor Parameter | Description | Storage |
|----------------------|-------------|---------|
| `min_bucket_value` | Minimum value in histogram range | Maps to bucket index 0 [src/ccstruct/statistc.h:37-38]() |
| `max_bucket_value` | Maximum value in histogram range | Maps to bucket index `max - min` [src/ccstruct/statistc.h:37-38]() |
| Bucket array size | `1 + max_bucket_value - min_bucket_value` | Allocated dynamically [src/ccstruct/statistc.cpp:43-52]() |

Values outside the specified range are silently clipped to the nearest boundary [src/ccstruct/statistc.h:34-36]().

**Sources:** [src/ccstruct/statistc.h:30-48](), [src/ccstruct/statistc.cpp:43-83]()

### Adding Data and Statistical Measures

Data is added to the histogram using the `add()` method [src/ccstruct/statistc.h:50]():
```cpp
void add(int32_t value, int32_t count)
```
The value is clipped to the range `[rangemin_, rangemax_]` and the count is added to the corresponding bucket [src/ccstruct/statistc.cpp:99-105]().

The `STATS` class provides comprehensive statistical measures:
* `mode()`: Returns the value with the highest bucket count [src/ccstruct/statistc.h:53](), [src/ccstruct/statistc.cpp:112-125]().
* `mean()`: Computes the arithmetic mean [src/ccstruct/statistc.h:54](), [src/ccstruct/statistc.cpp:132-141]().
* `sd()`: Computes the standard deviation using sum and squared sum accumulators [src/ccstruct/statistc.h:55](), [src/ccstruct/statistc.cpp:148-164]().
* `ile(double frac)`: Returns the fractile value for fraction `frac` ∈ `[0,1]` [src/ccstruct/statistc.h:56-58](), [src/ccstruct/statistc.cpp:172-197]().
* `median()`: Finds an enhanced median value resolving gaps in the histogram [src/ccstruct/statistc.h:70]().

**Sources:** [src/ccstruct/statistc.h:50-70](), [src/ccstruct/statistc.cpp:99-197]()

### Peak Clustering and Mode Analysis

* `top_n_modes(int max_modes, std::vector<KDPairInc<float, int>>& modes)`: Finds top peaks around local maxima, returning `<mean_of_peak, total_count_of_peak>` pairs sorted by decreasing total count [src/ccstruct/statistc.h:108-115]().
* `cluster(float lower, float upper, float multiple, int32_t max_clusters, STATS* clusters)`: Iteratively clusters samples using distance thresholds [src/ccstruct/statistc.h:102-106]().
* `smooth(int32_t factor)`: Applies a triangular smoothing filter to make modes more pronounced [src/ccstruct/statistc.h:95]().

**Sources:** [src/ccstruct/statistc.h:95-115](), [unittest/stats_test.cc:51-64]()

---

## LLSQ Class - Linear Least Squares

The `LLSQ` class performs linear regression and least squares fitting for 2D point data [unittest/linlsq_test.cc:18-65](). It is used extensively in baseline detection and line fitting throughout the text layout pipeline [src/textord/baselinedetect.cpp:35]().

### Core Functionality and Equation Fitting

The `LLSQ` class computes the best-fit line `y = mx + c` through accumulated points [unittest/linlsq_test.cc:27-33]():
* `add(double x, double y, double weight)`: Accumulates points with an optional weight [unittest/linlsq_test.cc:83-86]().
* `m()`: Returns the slope minimizing squared error [unittest/linlsq_test.cc:29]().
* `c(double m)`: Returns the y-intercept for a given slope [unittest/linlsq_test.cc:30]().
* `rms(double m, double c)`: Computes root mean squared error for the line [unittest/linlsq_test.cc:31]().
* `pearson()`: Computes the Pearson correlation coefficient [unittest/linlsq_test.cc:32]().

**Sources:** [unittest/linlsq_test.cc:27-87]()

### Vector Fitting and Orthogonal RMS

For rotation-invariant fitting (such as baseline detection in skewed lines), `LLSQ` provides vector-based fitting:
* `mean_point()`: Returns the centroid `FCOORD(mean_x, mean_y)` [unittest/linlsq_test.cc:58]().
* `vector_fit()`: Returns the normalized direction vector of best fit [unittest/linlsq_test.cc:59]().
* `rms_orth(FCOORD vector)`: Computes RMS error perpendicular to the given vector [unittest/linlsq_test.cc:54]().

**Sources:** [unittest/linlsq_test.cc:90-115]()

---

## DetLineFit Class - Deterministic Line Fitting

The `DetLineFit` class implements deterministic least median squares / robust line fitting, specifically tailored for finding text baselines in the presence of noise, diacritics, or descenders [src/ccstruct/detlinefit.cpp:3-15]().

### Robust Line Fitting Pipeline

Title: "DetLineFit Code Mapping and Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RobustFitting["RobustBaselineFinding"]
    end
    
    subgraph "CodeEntitySpace"
        DetLineFit["tesseract::DetLineFit<br/>src/ccstruct/detlinefit.h"]
        ADD["DetLineFit::Add()<br/>src/ccstruct/detlinefit.cpp"]
        FIT["DetLineFit::Fit()<br/>src/ccstruct/detlinefit.cpp"]
        CONSTFIT["DetLineFit::ConstrainedFit()<br/>src/ccstruct/detlinefit.cpp"]
        DIST["DetLineFit::ComputeDistances()<br/>src/ccstruct/detlinefit.cpp"]
    end
    
    RobustFitting --> DetLineFit
    DetLineFit --> ADD
    DetLineFit --> FIT
    DetLineFit --> CONSTFIT
    FIT --> DIST
```

Key methods and properties:
* `Add(const ICOORD &pt, int halfwidth)`: Adds a point with an optional half-width to suppress adjacent outliers or diacritics [src/ccstruct/detlinefit.cpp:57-59]().
* `Fit(int skip_first, int skip_last, ICOORD *pt1, ICOORD *pt2)`: Fits a straight line ignoring initial and final points, returning endpoints and upper quartile error [src/ccstruct/detlinefit.cpp:64-125]().
* `ConstrainedFit(const FCOORD &direction, double min_dist, double max_dist, bool debug, ICOORD *line_pt)`: Performs a constrained fit using a supplied direction vector and median cross-product [src/ccstruct/detlinefit.cpp:133-164]().

**Sources:** [src/ccstruct/detlinefit.cpp:41-170](), [src/textord/baselinedetect.cpp:146-170]()

---

## Supporting Data Structures

### KDPair and KDVector

The `KDPair` template class provides sortable key-data pairs used alongside `STATS::top_n_modes()` and order statistics [src/ccstruct/statistc.h:115](), [unittest/nthitem_test.cc:12-118]():
* `KDPairInc<K, V>`: Key-data pair sorted in increasing order [src/ccstruct/statistc.h:115]().
* `IntKDPair`: `KDPairInc<int, int>` type definition [unittest/nthitem_test.cc:32]().
* `KDVector`: `std::vector<IntKDPair>` container used with algorithms like `std::nth_element()` to efficiently compute median and order statistics [unittest/nthitem_test.cc:30-58]().

**Sources:** [src/ccstruct/kdpair.h](), [unittest/nthitem_test.cc:12-118](), [unittest/stats_test.cc:50-64]()

---

## Testing

The statistical utilities are verified through dedicated unit tests:
* `unittest/stats_test.cc`: Tests `STATS` bucket allocation, modes, totals, and `top_n_modes()` [unittest/stats_test.cc:19-64]().
* `unittest/linlsq_test.cc`: Tests `LLSQ` slope, intercept, Pearson correlation, vector fitting, and orthogonal RMS calculations [unittest/linlsq_test.cc:18-117]().
* `unittest/nthitem_test.cc`: Tests `KDVector` sorting and order statistics via `std::nth_element()` [unittest/nthitem_test.cc:21-118]().

**Sources:** [unittest/stats_test.cc:19-66](), [unittest/linlsq_test.cc:18-117](), [unittest/nthitem_test.cc:21-119]()

---

# Page: Font and Character Information

# Font and Character Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/blobbox.h](src/ccstruct/blobbox.h)
- [src/ccstruct/coutln.cpp](src/ccstruct/coutln.cpp)
- [src/ccstruct/coutln.h](src/ccstruct/coutln.h)
- [src/ccstruct/fontinfo.cpp](src/ccstruct/fontinfo.cpp)
- [src/ccstruct/fontinfo.h](src/ccstruct/fontinfo.h)
- [src/ccutil/ambigs.cpp](src/ccutil/ambigs.cpp)
- [src/ccutil/ambigs.h](src/ccutil/ambigs.h)
- [src/ccutil/bitvector.cpp](src/ccutil/bitvector.cpp)
- [src/ccutil/tessdatamanager.cpp](src/ccutil/tessdatamanager.cpp)
- [src/ccutil/tessdatamanager.h](src/ccutil/tessdatamanager.h)
- [src/ccutil/unichar.cpp](src/ccutil/unichar.cpp)
- [src/ccutil/unicharcompress.cpp](src/ccutil/unicharcompress.cpp)
- [src/ccutil/unicharcompress.h](src/ccutil/unicharcompress.h)
- [src/ccutil/unicharset.cpp](src/ccutil/unicharset.cpp)
- [src/ccutil/unicharset.h](src/ccutil/unicharset.h)
- [src/classify/trainingsample.cpp](src/classify/trainingsample.cpp)
- [src/classify/trainingsample.h](src/classify/trainingsample.h)
- [src/dict/dawg.cpp](src/dict/dawg.cpp)
- [unittest/recoder_test.cc](unittest/recoder_test.cc)
- [unittest/unichar_test.cc](unittest/unichar_test.cc)
- [unittest/unicharset_load_test.cc](unittest/unicharset_load_test.cc)
- [unittest/unicharset_test.cc](unittest/unicharset_test.cc)

</details>



This page documents Tesseract's character representation, font metadata management, character set mappings (`UNICHARSET`), character fragments, and ambiguity resolution systems (`UnicharAmbigs`). These core infrastructure components bridge natural language scripts and strings with the internal numerical identifiers and data structures used by the recognition engines and training pipeline.

Sources: [`src/ccutil/unicharset.h`]() [`src/ccstruct/fontinfo.h`]() [`src/ccutil/ambigs.h`]()

---

## Character Representation

### UNICHAR Class

The `UNICHAR` class represents a single classification unit, which may be a Unicode character or a ligature (e.g., `"fi"`, `"ffl"`). Characters are stored internally as UTF-8 byte sequences.

**Key Properties:**
- Maximum length: `UNICHAR_LEN` (30 bytes) [`include/tesseract/unichar.h:31`]()
- Storage: Fixed-size byte array `chars[UNICHAR_LEN]`
- Supports both single characters and multi-character ligatures stored as NFKC expansions

**Core Methods:**
| Method | Purpose |
|--------|---------|
| `UNICHAR(const char* utf8_str, int len)` | Construct from UTF-8 string |
| `const char* utf8() const` | Get null-terminated UTF-8 representation |
| `int utf8_len() const` | Get UTF-8 byte length |
| `operator==`, `operator<` | Comparison for sorting/uniqueness |

```mermaid
classDiagram
    class UNICHAR {
        -char chars[UNICHAR_LEN]
        +UNICHAR()
        +UNICHAR(utf8_str, len)
        +utf8() const char*
        +utf8_len() int
        +operator==(other) bool
        +operator<(other) bool
    }
    
    class UNICHAR_ID {
        <<typedef int>>
    }
    
    class StrongScriptDirection {
        <<enumeration>>
        DIR_NEUTRAL
        DIR_LEFT_TO_RIGHT
        DIR_RIGHT_TO_LEFT
        DIR_MIX
    }
    
    UNICHAR ..> StrongScriptDirection : "determines direction"
    
    note for UNICHAR "Stores 1-4 UTF-8 bytes\nor ligature expansion"
    note for UNICHAR_ID "Index into UNICHARSET"
```
*(Diagram 1: Natural Language Space to Code Entity Space - `UNICHAR` and `UNICHAR_ID` mapping)*

Sources: [`include/tesseract/unichar.h:29-70`]()

### UNICHAR_ID

`UNICHAR_ID` is a simple integer typedef used throughout Tesseract to reference characters by their unique identifier rather than by value. This enables efficient storage and comparison.

- **Type:** `typedef int` [`include/tesseract/unichar.h:34`]()
- **Invalid marker:** `INVALID_UNICHAR_ID` (-1) [`include/tesseract/unichar.h:37`]()
- **Invalid string:** `"__INVALID_UNICHAR__"` [`include/tesseract/unichar.h:39`]()

Sources: [`include/tesseract/unichar.h:33-39`]()

---

## Character Set Management (`UNICHARSET`)

`UNICHARSET` is a fundamental utility class that holds the set of characters used by the engine. Each character is assigned a unique integer `UNICHAR_ID` from `0` to `size - 1` [`src/ccutil/unicharset.h:161-164`].

### Character Properties (`UNICHAR_PROPERTIES`)

For every character in the set, `UNICHARSET` tracks linguistic and typographic properties via `UNICHARSET::UNICHAR_PROPERTIES`:
- **Flags:** `isalpha`, `islower`, `isupper`, `isdigit`, `ispunctuation`, `isngram`, `enabled` [`src/ccutil/unicharset.cpp:92-98`].
- **Geometrics:** `min_bottom`, `max_bottom`, `min_top`, `max_top`, `width`, `advance` [`src/ccutil/unicharset.cpp:111-120`].
- **Linguistic Context:** `script_id`, `other_case`, `mirror`, `direction`, `normed`, and `fragment` [`src/ccutil/unicharset.cpp:100-105`].

### Character Fragments (`CHAR_FRAGMENT`)

When characters need to be split during layout analysis or word chopping, `CHAR_FRAGMENT` represents pieces of characters (e.g., chunk 1 of 2) [`src/ccutil/unicharset.h:50-58`]. Fragments use a special string representation (e.g., `|m|1|2` or `|:|1n2` for natural fragments) [`src/ccutil/unicharset.h:135-142`].

```mermaid
graph TD
    UTF8String["Natural Language String<br/>e.g. 'fi' or Han character"] --> Cleanup["UNICHARSET::CleanupString()<br/>(src/ccutil/unicharset.cpp)"]
    Cleanup --> Insert["UNICHARSET::unichar_insert()"]
    Insert --> IDAlloc["Assign UNICHAR_ID<br/>(0 to size-1)"]
    IDAlloc --> PropStore["Store UNICHAR_PROPERTIES<br/>(alpha, case, direction, ranges)"]
    
    style UTF8String fill:#e1f5ff
    style IDAlloc fill:#fff4e1
    style PropStore fill:#d4f1d4
```
*(Diagram 2: Natural Language Space to Code Entity Space - Ingesting and converting strings into `UNICHARSET` entities)*

Sources: [`src/ccutil/unicharset.h:50-164`](), [`src/ccutil/unicharset.cpp:86-181`]()

---

## Font Metadata Structures

### FontInfo Structure

The `FontInfo` struct holds complete metadata about a single font, including its name, typographic properties, and character-specific spacing information [`src/ccstruct/fontinfo.h:64-86`].

```mermaid
classDiagram
    class FontInfo {
        +char* name
        +uint32_t properties
        +int universal_id
        +vector~FontSpacingInfo*~* spacing_vec
        +Serialize(fp) bool
        +DeSerialize(fp) bool
        +init_spacing(size)
        +add_spacing(index, info)
        +get_spacing(index) FontSpacingInfo*
    }
    
    class FontSpacingInfo {
        +int16_t x_gap_before
        +int16_t x_gap_after
        +vector~UNICHAR_ID~ kerned_unichar_ids
        +vector~int16_t~ kerned_x_gaps
    }
    
    class ScoredFont {
        +int32_t fontinfo_id
        +uint16_t score
    }
    
    FontInfo "1" o-- "0..*" FontSpacingInfo : "spacing_vec"
    
    note for FontInfo "Properties bit flags:\n- is_bold\n- is_italic\n- is_fixed_pitch\n- is_serif\n- is_fraktur"
    note for FontSpacingInfo "Per-character spacing\nand kerning pairs"
```

**Property Bits** (from `properties` field):
| Bit | Property | Description |
|-----|----------|-------------|
| 0 | `is_bold` | Bold weight font |
| 1 | `is_italic` | Italic/oblique style |
| 2 | `is_fixed_pitch` | Monospaced font |
| 3 | `is_serif` | Contains serifs |
| 4 | `is_fraktur` | Blackletter/Fraktur style |

Sources: [`src/ccstruct/fontinfo.h:40-86`]()

### FontSpacingInfo

`FontSpacingInfo` stores horizontal spacing adjustments for a specific character in a specific font, including default gaps and kerning pairs [`src/ccstruct/fontinfo.h:53-58`].

Sources: [`src/ccstruct/fontinfo.h:53-58`]()

### ScoredFont

`ScoredFont` pairs a font identifier with a classification confidence score [`src/ccstruct/fontinfo.h:40-50`].

Sources: [`src/ccstruct/fontinfo.h:40-50`]()

---

## Font Management (`FontInfoTable`)

`FontInfoTable` is a specialized `UnicityTable<FontInfo>` that manages a collection of unique fonts, ensuring no duplicates while providing fast lookup and serialization [`src/ccstruct/fontinfo.h:88-136`].

**Key Methods:**
- `push_back(FontInfo)`: Add font (returns existing ID if duplicate)
- `get_index(FontInfo)`: Find font by value, returns `-1` if not found
- `at(int id)`: Access font by ID
- `Serialize(FILE*)`/`DeSerialize(TFile*)`: Binary I/O

Sources: [`src/ccstruct/fontinfo.h:88-136`](), [`src/ccstruct/fontinfo.cpp:47-127`]()

---

## Ambiguities and Character Corrections (`UnicharAmbigs`)

Character recognition often produces confusions or required substitutions (e.g., `rn` confused with `m`, or `1` with `l`). Tesseract manages these via `UnicharAmbigs` and `AmbigSpec` [`src/ccutil/ambigs.h:115-143`].

### AmbigType Enumeration
- `NOT_AMBIG`: Not ambiguous [`src/ccutil/ambigs.h:44`].
- `REPLACE_AMBIG`: OCR'd n-gram should always be substituted with the correct one [`src/ccutil/ambigs.h:45`].
- `DEFINITE_AMBIG`: Add the correct n-gram to classifier results (1-to-1) [`src/ccutil/ambigs.h:46`].
- `SIMILAR_AMBIG`: Use pairwise classifier for OCR'd/correct pair [`src/ccutil/ambigs.h:47`].
- `CASE_AMBIG`: Case ambiguity [`src/ccutil/ambigs.h:48`].

`UnicharAmbigs` maintains tables indexed by `UNICHAR_ID` (`replace_ambigs_`, `dang_ambigs_`, `one_to_one_definite_ambigs_`) [`src/ccutil/ambigs.cpp:48-56`].

Sources: [`src/ccutil/ambigs.h:43-187`](), [`src/ccutil/ambigs.cpp:48-166`]()

---

## Serialization & Storage

Font metadata, character sets, and ambiguities are serialized into binary formats for storage inside `.traineddata` bundles via `TessdataManager` [`src/ccutil/tessdatamanager.cpp:110-214`]. `FontInfo::Serialize` and `FontInfo::DeSerialize` handle writing name strings, property bitfields, and spacing vectors [`src/ccstruct/fontinfo.cpp:26-45`].

Sources: [`src/ccstruct/fontinfo.cpp:26-45`](), [`src/ccutil/tessdatamanager.cpp:110-214`]()

---

## Data Structure Summary

| Structure | Purpose | Storage Location |
|-----------|---------|------------------|
| `UNICHAR` | Individual character/ligature | Stack/heap, UTF-8 encoded |
| `UNICHAR_ID` | Integer ID for character | Throughout codebase as index |
| `UNICHARSET` | Character set, scripts, properties | `UNICHARSET` object, traineddata |
| `FontInfo` | Complete font metadata | FontInfoTable, traineddata |
| `FontSpacingInfo` | Per-character spacing data | Within `FontInfo.spacing_vec` |
| `UnicharAmbigs` | Ambiguity tables and specs | Dictionary/Recognizer, traineddata |

Sources: All cited header and source files in this section.

---

# Page: Parameters and Global State

# Parameters and Global State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccutil/ccutil.cpp](src/ccutil/ccutil.cpp)
- [src/ccutil/ccutil.h](src/ccutil/ccutil.h)
- [src/ccutil/params.cpp](src/ccutil/params.cpp)
- [src/ccutil/params.h](src/ccutil/params.h)
- [unittest/bitvector_test.cc](unittest/bitvector_test.cc)
- [unittest/networkio_test.cc](unittest/networkio_test.cc)
- [unittest/pagesegmode_test.cc](unittest/pagesegmode_test.cc)
- [unittest/stridemap_test.cc](unittest/stridemap_test.cc)
- [unittest/tatweel_test.cc](unittest/tatweel_test.cc)

</details>



## Purpose and Scope
This document details the Tesseract parameter configuration system and per-instance global state infrastructure housed in `src/ccutil/`. The parameter system allows runtime tuning of Tesseract behaviors using strongly-typed variable wrappers (`BOOL_VAR`, `INT_VAR`, `STRING_VAR`, and double parameters) defined in `src/ccutil/params.h` [src/ccutil/params.h:1-209] and managed by `ParamUtils` [src/ccutil/params.h:54-110]. Additionally, this page documents how `CCUtil` [src/ccutil/ccutil.h:43-77] encapsulates per-instance execution state, language data paths, and unicharsets.

---

## 1. Parameter Type Hierarchy

Tesseract implements a family of parameter classes derived from a common base class, `Param` [src/ccutil/params.h:113-146]. Each parameter stores its name, a help/menu description string, an initialization requirement flag (`init_`), and a debugging flag (`debug_`) automatically inferred if the parameter name contains `"debug"` or `"display"` [src/ccutil/params.h:137-140].

The concrete parameter types include:
- `IntParam`: Wraps a 32-bit signed integer (`int32_t`) with default-value tracking and auto-registration [src/ccutil/params.h:148-188].
- `BoolParam`: Wraps a boolean flag with conversion handling for config files [src/ccutil/params.h:190-209].
- `StringParam` and `DoubleParam`: Wrap standard strings and floating-point values respectively.

```mermaid
graph TD
    subclass1["IntParam"] --> base["Param"]
    subclass2["BoolParam"] --> base
    subclass3["StringParam"] --> base
    subclass4["DoubleParam"] --> base
    
    style base fill:none,stroke:#000,stroke-width:2px
    style subclass1 fill:none,stroke:#000,stroke-width:1px
    style subclass2 fill:none,stroke:#000,stroke-width:1px
    style subclass3 fill:none,stroke:#000,stroke-width:1px
    style subclass4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Class hierarchy mapping natural parameter concepts to C++ entities (`Param` [src/ccutil/params.h:113-146], `IntParam` [src/ccutil/params.h:148-188]).*

Sources: `[src/ccutil/params.h:113-209]()`

---

## 2. Parameter Registration and `ParamsVectors`

Parameters register themselves upon instantiation by appending their `this` pointer into a specific vector inside a `ParamsVectors` structure [src/ccutil/params.h:46-51]. 

```cpp
struct ParamsVectors {
  std::vector<IntParam *> int_params;
  std::vector<BoolParam *> bool_params;
  std::vector<StringParam *> string_params;
  std::vector<DoubleParam *> double_params;
};
```
`[src/ccutil/params.h:46-51]()`

Parameters exist in two scopes:
1. **Global Parameters**: Managed process-wide via the singleton function `GlobalParams()` [src/ccutil/params.cpp:36-39].
2. **Member Parameters**: Bound to a specific instance of `CCUtil` (or its subclasses like `TessBaseAPI`), stored in `CCUtil::params_` [src/ccutil/ccutil.h:69] and initialized using macro helpers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        GV["GlobalParams() [src/ccutil/params.cpp:36-39]"] --> GP["ParamsVectors (Global)"]
        CC["CCUtil [src/ccutil/ccutil.h:43-77]"] --> MP["ParamsVectors params_ [src/ccutil/ccutil.h:69]"]
        GP --> IV["IntParam / BoolParam / etc."]
        MP --> IV2["IntParam / BoolParam / etc."]
    end
```
*Figure 2: Association between global parameters, instance parameters, and `ParamsVectors` containers.*

Sources: `[src/ccutil/params.h:46-51](), [src/ccutil/params.cpp:36-39](), [src/ccutil/ccutil.h:43-77]()`

---

## 3. Parameter Configuration Files and `ParamUtils`

Tesseract loads configuration overrides from files (such as tessdata configs) using `ParamUtils` [src/ccutil/params.h:54-110]. 

### Key Functions
- `ParamUtils::ReadParamsFile`: Opens a parameter file via `TFile` [src/ccutil/params.cpp:43-49] and feeds it into `ReadParamsFromFp`.
- `ParamUtils::ReadParamsFromFp`: Parses line-by-line, stripping comments (`#`) and whitespace [src/ccutil/params.cpp:51-79], then invokes `SetParam`.
- `ParamUtils::SetParam`: Looks up a parameter name across global and member vectors using `FindParam`, checking constraints (`SetParamConstraint`) before updating values [src/ccutil/params.cpp:81-128].

```mermaid
graph TD
    File["Config File (Text)"] -->|Read line| ReadFp["ParamUtils::ReadParamsFromFp [src/ccutil/params.cpp:51-79]"]
    ReadFp -->|Parse Name & Value| SetParam["ParamUtils::SetParam [src/ccutil/params.cpp:81-128]"]
    SetParam -->|Lookup| Find["ParamUtils::FindParam [src/ccutil/params.h:75-89]"]
    Find -->|Match Found| Update["Update Param Value (IntParam, BoolParam, etc.)"]
```
*Figure 3: Data flow for parsing and applying parameter configuration files.*

Sources: `[src/ccutil/params.h:54-110](), [src/ccutil/params.cpp:41-128]()`

---

## 4. Per-Instance Global State via `CCUtil`

The `CCUtil` class [src/ccutil/ccutil.h:43-77] acts as the base engine state container, managing environment paths, unicharsets, and member parameters.

### Path Resolution (`main_setup`)
The `main_setup` function configures the `datadir` path utilized for loading language data files (`.traineddata`) and configurations [src/ccutil/ccutil.cpp:44-98]:
1. Checks the `argv0` argument supplied by the caller.
2. Inspects the `TESSDATA_PREFIX` environment variable and validates its existence via `std::filesystem::exists` [src/ccutil/ccutil.cpp:47-53].
3. On Windows, falls back to inspecting the module directory via `GetModuleFileName` [src/ccutil/ccutil.cpp:61-77].
4. Falls back to compile-time definitions (`TESSDATA_PREFIX`) or `./` [src/ccutil/ccutil.cpp:80-91].

```cpp
class TESS_API CCUtil {
public:
  CCUtil();
  virtual ~CCUtil();

  void main_setup(const std::string &argv0, const std::string &basename);
  ParamsVectors *params() { return &params_; }

  std::string datadir;
  std::string imagebasename;
  std::string lang;
  UNICHARSET unicharset;
  UnicharAmbigs unichar_ambigs;
...
};
```
`[src/ccutil/ccutil.h:43-77]()`

Sources: `[src/ccutil/ccutil.h:43-77](), [src/ccutil/ccutil.cpp:22-98]()`

---

# Page: Testing and Quality

# Testing and Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unittest/apiexample_test.cc](unittest/apiexample_test.cc)
- [unittest/applybox_test.cc](unittest/applybox_test.cc)
- [unittest/baseapi_test.cc](unittest/baseapi_test.cc)
- [unittest/baseapi_thread_test.cc](unittest/baseapi_thread_test.cc)
- [unittest/equationdetect_test.cc](unittest/equationdetect_test.cc)
- [unittest/include_gunit.h](unittest/include_gunit.h)
- [unittest/layout_test.cc](unittest/layout_test.cc)
- [unittest/loadlang_test.cc](unittest/loadlang_test.cc)
- [unittest/lstmtrainer_test.cc](unittest/lstmtrainer_test.cc)
- [unittest/osd_test.cc](unittest/osd_test.cc)
- [unittest/progress_test.cc](unittest/progress_test.cc)
- [unittest/resultiterator_test.cc](unittest/resultiterator_test.cc)
- [unittest/textlineprojection_test.cc](unittest/textlineprojection_test.cc)

</details>



This page provides an overview of Tesseract's testing infrastructure, unit testing framework, and quality assurance processes. Tesseract employs a comprehensive testing architecture built around GoogleTest, cross-platform CI pipelines, and specialized functional test suites to ensure recognition accuracy, thread safety, and API robustness.

As a parent page, this section provides a high-level summary. For deep technical details, implementation specifics, and advanced usage, refer to the child pages:
- [Unit Testing Framework](#7.1)
- [Testing Infrastructure](#7.2)
- [Engine and Training Test Suites](#7.3)

---

## High-Level Overview of the Testing System

The testing subsystem bridges natural language test specifications and OCR expectations directly into C++ unit tests and test fixtures using classes like `tesseract::TessBaseAPI`, `tesseract::ResultIterator`, and GoogleTest macros.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_OCR[""PhototestOCRValidation""[:string]]
        NL_LAYOUT[""PageLayoutAndReadingOrder""[:string]]
        NL_API[""ThreadSafetyAndParallelExecution""[:string]]
    end

    subgraph "CodeEntitySpace"
        API_TEST[""TesseractTest::BasicTesseractTest""<br/>unittest/baseapi_test.cc"]
        LAYOUT_TEST[""LayoutTest::VerifyBlockTextOrder""<br/>unittest/layout_test.cc"]
        THREAD_TEST[""BaseapiThreadTest::TestBasicSanity""<br/>unittest/baseapi_thread_test.cc"]
        GUNIT[""include_gunit.h""<br/>REQUIRE_TRAINEDDATA"]
    end

    NL_OCR --> API_TEST
    NL_LAYOUT --> LAYOUT_TEST
    NL_API --> THREAD_TEST
    API_TEST --> GUNIT
    LAYOUT_TEST --> GUNIT
    THREAD_TEST --> GUNIT
```
Sources: [unittest/baseapi_test.cc:64-100](), [unittest/layout_test.cc:55-113](), [unittest/baseapi_thread_test.cc:63-181](), [unittest/include_gunit.h:82-93]()

---

## 7.1 Unit Testing Framework

The unit testing framework integrates GoogleTest with Tesseract through `unittest/include_gunit.h`, which supplies standard helper utilities, temporary file management via the `file` class, and custom check macros (`CHECK`, `CHECK_EQ`) [unittest/include_gunit.h:25-107](). Test suites rely on helper macros such as `REQUIRE_TRAINEDDATA` to conditionally skip tests if required language models are absent [unittest/include_gunit.h:82-93]().

For detailed documentation on GoogleTest integration, the `include_gunit.h` wrapper, test helper utilities, and the layout of the test suite, see [Unit Testing Framework](#7.1).

Sources: [unittest/include_gunit.h:1-108](), [unittest/baseapi_test.cc:43-73]()

---

## 7.2 Testing Infrastructure

Tesseract's testing infrastructure handles continuous integration execution, test data management (`tessdata`, `tessdata_fast`, `tessdata_best`), sanitizer builds (TSAN, ASAN), and fuzzing targets [unittest/apiexample_test.cc:83-104](). Multi-threaded correctness is validated using specialized scripts and tests like `BaseapiThreadTest` in `unittest/baseapi_thread_test.cc`, which run concurrent engine instances [unittest/baseapi_thread_test.cc:63-181]().

For detailed coverage of CI workflows, test data sets, sanitizer integrations, and OSS-Fuzz targets, see [Testing Infrastructure](#7.2).

```mermaid
graph LR
    subgraph "CIInfrastructure"
        GHA[""GitHubActionsWorkflow""]
        TSAN[""ThreadSanitizerBuilds""]
        FUZZ[""OSSFuzzTargets""]
    end

    subgraph "ExecutionEntities"
        BT_TEST[""BaseapiThreadTest""<br/>unittest/baseapi_thread_test.cc"]
        API_EX[""MatchGroundTruth""<br/>unittest/apiexample_test.cc"]
        LOAD_TEST[""LoadLanguage""<br/>unittest/loadlang_test.cc"]
    end

    GHA --> BT_TEST
    GHA --> API_EX
    GHA --> LOAD_TEST
    TSAN --> BT_TEST
    FUZZ --> API_EX
```
Sources: [unittest/baseapi_thread_test.cc:15-21](), [unittest/apiexample_test.cc:81-104](), [unittest/loadlang_test.cc:48-52]()

For details, see [Testing Infrastructure](#7.2).

---

## 7.3 Engine and Training Test Suites

Tesseract includes dedicated functional test suites validating the LSTM recognition engine, beam search decoders (`RecodeBeamSearch`), weight matrices, textline projections, and paragraph layout algorithms [unittest/textlineprojection_test.cc:33-108](). Additionally, training and alignment tools are verified using regression tests such as `ApplyBoxTest` (`unittest/applybox_test.cc`) and equation detection tests (`unittest/equationdetect_test.cc`) [unittest/applybox_test.cc:27-101](), [unittest/equationdetect_test.cc:114-178]().

For details on LSTM/recodebeam tests, layout and paragraph tests, and training-tool verification, see [Engine and Training Test Suites](#7.3).

Sources: [unittest/textlineprojection_test.cc:33-108](), [unittest/applybox_test.cc:27-101](), [unittest/equationdetect_test.cc:114-178]()

---

# Page: Unit Testing Framework

# Unit Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unittest/apiexample_test.cc](unittest/apiexample_test.cc)
- [unittest/applybox_test.cc](unittest/applybox_test.cc)
- [unittest/baseapi_test.cc](unittest/baseapi_test.cc)
- [unittest/baseapi_thread_test.cc](unittest/baseapi_thread_test.cc)
- [unittest/doubleptr.h](unittest/doubleptr.h)
- [unittest/equationdetect_test.cc](unittest/equationdetect_test.cc)
- [unittest/fileio_test.cc](unittest/fileio_test.cc)
- [unittest/heap_test.cc](unittest/heap_test.cc)
- [unittest/include_gunit.h](unittest/include_gunit.h)
- [unittest/intfeaturemap_test.cc](unittest/intfeaturemap_test.cc)
- [unittest/intproto_test.cc](unittest/intproto_test.cc)
- [unittest/layout_test.cc](unittest/layout_test.cc)
- [unittest/loadlang_test.cc](unittest/loadlang_test.cc)
- [unittest/lstm_nullchar_test.cc](unittest/lstm_nullchar_test.cc)
- [unittest/lstm_recoder_test.cc](unittest/lstm_recoder_test.cc)
- [unittest/lstmtrainer_test.cc](unittest/lstmtrainer_test.cc)
- [unittest/normproto_test.cc](unittest/normproto_test.cc)
- [unittest/osd_test.cc](unittest/osd_test.cc)
- [unittest/plumbing_test.cc](unittest/plumbing_test.cc)
- [unittest/progress_test.cc](unittest/progress_test.cc)
- [unittest/resultiterator_test.cc](unittest/resultiterator_test.cc)
- [unittest/syntaxnet/base.h](unittest/syntaxnet/base.h)
- [unittest/tablefind_test.cc](unittest/tablefind_test.cc)
- [unittest/tablerecog_test.cc](unittest/tablerecog_test.cc)
- [unittest/tabvector_test.cc](unittest/tabvector_test.cc)
- [unittest/textlineprojection_test.cc](unittest/textlineprojection_test.cc)
- [unittest/tfile_test.cc](unittest/tfile_test.cc)
- [unittest/third_party/utf/rune.c](unittest/third_party/utf/rune.c)
- [unittest/third_party/utf/utf.h](unittest/third_party/utf/utf.h)
- [unittest/util/tempdir.h](unittest/util/tempdir.h)
- [unittest/util/utf8/unicodetext.cc](unittest/util/utf8/unicodetext.cc)
- [unittest/util/utf8/unicodetext.h](unittest/util/utf8/unicodetext.h)
- [unittest/util/utf8/unilib.cc](unittest/util/utf8/unilib.cc)
- [unittest/util/utf8/unilib.h](unittest/util/utf8/unilib.h)
- [unittest/util/utf8/unilib_utf8_utils.h](unittest/util/utf8/unilib_utf8_utils.h)

</details>



## Purpose and Scope

This document describes Tesseract's unit testing infrastructure, which uses Google Test (`googletest`) as the underlying testing framework. It covers test organization, test utilities, common patterns, and how unit tests validate specific subsystems like `TessBaseAPI`, `ResultIterator`, layout analysis, and error resilience (e.g., `PlumbingTest`). For information about testing infrastructure such as CI pipelines and test data management, see [Testing Infrastructure](#7.2).

Sources: `[unittest/include_gunit.h:1-108]()`, `[unittest/baseapi_test.cc:1-53]()`

---

## GoogleTest Integration

Tesseract uses [Google Test](https://github.com/google/googletest) as its unit testing framework. The `googletest` library is included as a Git submodule and provides the foundation for all unit tests.

### Submodule Configuration

The `googletest` framework is configured as a submodule in `[.gitmodules:1-3]()`:

```ini
[submodule "googletest"]
	path = unittest/third_party/googletest
	url = https://github.com/google/googletest.git
```

To initialize the submodule when cloning Tesseract:

```bash
git clone --recurse-submodules https://github.com/tesseract-ocr/tesseract.git
# or after cloning:
git submodule update --init --recursive
```

### Test Wrapper Header

All test files include `[unittest/include_gunit.h:13-20]()` rather than googletest headers directly. This wrapper provides:

- Standard googletest includes (`gtest/gtest.h`)
- Tesseract-specific utilities (`fileio.h`, `errcode.h`, `log.h`)
- Platform compatibility macros (`file` class helpers)
- Test directory constants and the `REQUIRE_TRAINEDDATA` macro (`[unittest/include_gunit.h:82-93]()`)

**Key components:**

| Component | Purpose / Role |
|-----------|----------------|
| `FLAGS_test_tmpdir` | Default temporary directory string constant (`./tmp`) (`[unittest/include_gunit.h:24-24]()`) |
| `file` class | Wrapper around `tesseract::File` with methods like `MakeTmpdir()`, `WriteStringToFile()`, `GetContents()`, and `JoinPath()` (`[unittest/include_gunit.h:39-75]()`) |
| `REQUIRE_TRAINEDDATA` | Macro that skips tests if required `.traineddata` files are missing (`[unittest/include_gunit.h:82-93]()`) |
| `CHECK*` macros | Assertion macros mapping to `LOG(FATAL)` when conditions fail (`[unittest/include_gunit.h:96-106]()`) |

```mermaid
graph TB
    subgraph "TestFiles"
        baseapi_test["baseapi_test.cc"]
        plumbing_test["plumbing_test.cc"]
        resultiterator_test["resultiterator_test.cc"]
        apiexample_test["apiexample_test.cc"]
    end
    
    subgraph "TestFramework"
        include_gunit["include_gunit.h"]
        googletest["googletest/submodule"]
        fileio["tesseract::File / file"]
        errcode["errcode.h"]
        log["log.h"]
    end
    
    baseapi_test --> include_gunit
    plumbing_test --> include_gunit
    resultiterator_test --> include_gunit
    apiexample_test --> include_gunit
    
    include_gunit --> googletest
    include_gunit --> fileio
    include_gunit --> errcode
    include_gunit --> log
```

**Diagram: Test Framework Architecture**

Sources: `[unittest/include_gunit.h:1-108]`, `[.gitmodules:1-3]()`, `[unittest/baseapi_test.cc:12-24]()`, `[unittest/plumbing_test.cc:17-24]()`

---

## Test File Organization

### Directory Structure

Unit tests are organized in the `unittest/` directory, testing discrete components such as `BaseAPI` (`[unittest/baseapi_test.cc:43-73]()`), result iteration (`[unittest/resultiterator_test.cc:17-45]()`), equations (`[unittest/equationdetect_test.cc:32-112]()`), and plumbing network validation (`[unittest/plumbing_test.cc:151-168]()`).

### Naming Conventions

Test files follow these conventions:

| Pattern | Example | Purpose |
|---------|---------|---------|
| `[component]_test.cc` | `baseapi_test.cc` | Tests for component functionality |
| `[Component]Test` | `class TesseractTest` | Test fixture class name (`[unittest/baseapi_test.cc:65-73]()`) |
| `TEST_F([Fixture], [TestName])` | `TEST_F(TesseractTest, BasicTesseractTest)` | Individual test case (`[unittest/baseapi_test.cc:82-100]()`) |

Sources: `[unittest/baseapi_test.cc:43-100]()`, `[unittest/plumbing_test.cc:151-168]()`

---

## Test Fixtures and Patterns

### Basic Test Fixture Pattern

Test fixtures inherit from `testing::Test` and provide common setup/teardown logic.

```mermaid
graph LR
    subgraph "FixtureLifecycle"
        SetUp["SetUp()<br/>Initialize test state"]
        TEST_F["TEST_F / TEST_P<br/>Execute test case"]
        TearDown["TearDown()<br/>Cleanup resources"]
    end
    
    SetUp --> TEST_F
    TEST_F --> TearDown
    TearDown -.new instance.-> SetUp
```

**Diagram: Test Fixture Lifecycle**

Sources: `[unittest/apiexample_test.cc:37-57]()`, `[unittest/plumbing_test.cc:151-168]()`

### Common Fixture Patterns

**1. Resource Management Fixture (`PlumbingTest`)**

`PlumbingTest` manages temporary directories for testing corruption handling in LSTM component loading (`[unittest/plumbing_test.cc:151-168]()`):

```cpp
class PlumbingTest : public testing::Test {
protected:
  void SetUp() override {
    dir_ = CreateTempDir("tess_plumbing_test_");
    ASSERT_FALSE(dir_.empty());
  }
  void TearDown() override {
    RemoveTempDir(dir_);
  }
  std::string dir_;
};
```

**2. Parameterized Match Ground Truth Fixture (`MatchGroundTruth`)**

`MatchGroundTruth` utilizes `testing::WithParamInterface` to iterate across different traineddata variants (`[unittest/apiexample_test.cc:81-98]()`):

```cpp
class MatchGroundTruth : public QuickTest, public ::testing::WithParamInterface<const char *> {};

TEST_P(MatchGroundTruth, FastPhototestOCR) {
  REQUIRE_TRAINEDDATA(TESSDATA_DIR "_fast", GetParam());
  OCRTester(TESTING_DIR "/phototest.tif", TESTING_DIR "/phototest.txt", TESSDATA_DIR "_fast", GetParam());
}
```

Sources: `[unittest/plumbing_test.cc:151-168]()`, `[unittest/apiexample_test.cc:81-98]()`

---

## Test Utilities

### File Operations Helper

The `file` class in `[unittest/include_gunit.h:39-75]()` wraps file system primitives:

- `MakeTmpdir()`: Creates `FLAGS_test_tmpdir` (`[unittest/include_gunit.h:41-47]()`)
- `WriteStringToFile()`: Writes content to disk (`[unittest/include_gunit.h:50-53]()`)
- `GetContents()`: Reads file content into a string (`[unittest/include_gunit.h:55-57]()`)
- `JoinPath()`: Concatenates path segments (`[unittest/include_gunit.h:68-74]()`)

### CHECK Macros

When Tesseract unit tests require assertion checks outside standard googletest macros, compatibility `CHECK` macros are defined in `[unittest/include_gunit.h:96-106]()`:

```cpp
#define CHECK(condition) \
  if (!(condition))      \
  LOG(FATAL) << "Check failed: " #condition " "
```

Sources: `[unittest/include_gunit.h:39-106]()`

---

## Building and Running Tests

### Build Requirements

Building tests requires a C++17 compiler, initialized `googletest` and test data submodules, and appropriate `.traineddata` files (e.g., `eng.traineddata`, `osd.traineddata`) placed in `TESSDATA_DIR`.

### Test Execution

Tests can be executed via `make check` (Autotools) or `ctest` / `make test` (CMake).

```mermaid
graph TD
    build_sys["Build System<br/>Autotools / CMake"] --> compile["Compile Target<br/>Link with googletest"]
    compile --> discovery["GoogleTest Discovery<br/>Scan TEST_F / TEST_P macros"]
    discovery --> execution["Execute Unit Tests<br/>baseapi_test / plumbing_test / resultiterator_test"]
    execution --> results["Report Test Summary<br/>Pass / Fail / GTEST_SKIP"]
```

**Diagram: Test Execution Flow**

Sources: `[unittest/baseapi_test.cc:82-100]()`, `[unittest/plumbing_test.cc:172-174]()`, `[unittest/apiexample_test.cc:83-98]()`

---

## Test Examples by Category

### API and Functional Testing

`BaseAPI` functionality is tested extensively in `[unittest/baseapi_test.cc:76-150]()`, verifying correct text recognition, hOCR output generation without `SetInputName()`, and layout behavior:

```cpp
TEST_F(TesseractTest, BasicTesseractTest) {
  tesseract::TessBaseAPI api;
  std::string truth_text;
  std::string ocr_text;
  REQUIRE_TRAINEDDATA(TESSDATA_DIR, "eng");
  if (api.Init(TessdataPath().c_str(), "eng", tesseract::OEM_TESSERACT_ONLY) != -1) {
    Image src_pix = pixRead(TestDataNameToPath("phototest.tif").c_str());
    CHECK(src_pix);
    ocr_text = GetCleanedTextResult(&api, src_pix);
    ...
  }
}
```

### Robustness and Error Resilience Testing

`PlumbingTest` (`[unittest/plumbing_test.cc:151-174]`) verifies that corrupted `.traineddata` LSTM components (such as empty or malformed plumbing layer network stacks) fail gracefully during `TessBaseAPI::Init()` rather than crashing:

```cpp
TEST_F(PlumbingTest, RejectsEmptySeriesStack) {
  ExpectInitFails(MakeLstmComponent(MakePlumbingNetwork(NT_SERIES, 0), kMinUnicharset));
}
```

Sources: `[unittest/baseapi_test.cc:76-100]`, `[unittest/plumbing_test.cc:151-174]()`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cifuzz.yml](.github/workflows/cifuzz.yml)
- [.github/workflows/cmake-win64.yml](.github/workflows/cmake-win64.yml)
- [.github/workflows/installer-for-windows.yml](.github/workflows/installer-for-windows.yml)
- [.github/workflows/sw.yml](.github/workflows/sw.yml)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.GIT.md](INSTALL.GIT.md)
- [cmake/templates/TesseractConfig.cmake.in](cmake/templates/TesseractConfig.cmake.in)
- [unittest/README.md](unittest/README.md)
- [unittest/fuzzers/fuzzer-api.cpp](unittest/fuzzers/fuzzer-api.cpp)
- [unittest/scanutils_test.cc](unittest/scanutils_test.cc)

</details>



This page documents the continuous integration (CI) test execution pipelines, test data (`tessdata_unittest`) management strategies, sanitizer builds, and OSS-Fuzz fuzzing targets used to maintain the quality, safety, and correctness of Tesseract OCR.

---

## 1. CI Test Execution and Pipelines

Tesseract employs automated continuous integration workflows using GitHub Actions to validate code changes across multiple operating systems, compilers, and architectures [.github/workflows/sw.yml:1-21](), [.github/workflows/cmake-win64.yml:1-25](). These pipelines handle environment bootstrapping, dependency management, build configuration, test execution, and artifact collection.

The primary cross-platform workflow (`sw.yml`) runs on schedules and pull requests, executing builds and tests using the SW build system or CMake across Ubuntu, macOS, and Windows [.github/workflows/sw.yml:1-69](). Similarly, `.github/workflows/cmake-win64.yml` manages native Windows builds via MSVC, downloading required dependencies (such as ICU, zlib-ng, libpng, libjpeg-turbo, jbigkit, and libtiff) and executing verification commands [.github/workflows/cmake-win64.yml:49-143]().

```mermaid
graph TB
    subgraph "CI_Workflows"
        SW_YAML[".github/workflows/sw.yml<br/>Execution engine for SW build"]
        WIN_YAML[".github/workflows/cmake-win64.yml<br/>Windows MSVC Build Pipeline"]
    end
    
    subgraph "Execution_Steps"
        CLONE_REPO["actions/checkout@v7<br/>Recursive submodule checkout"]
        FETCH_DATA["git clone tessdata_unittest<br/>Download test data and fonts"]
        BUILD_SYS["Run Build Command<br/>./sw build or cmake --build"]
        EXEC_TEST["Run Test Suite<br/>./sw test or ctest"]
    end
    
    SW_YAML --> CLONE_REPO
    WIN_YAML --> CLONE_REPO
    CLONE_REPO --> FETCH_DATA
    FETCH_DATA --> BUILD_SYS
    BUILD_SYS --> EXEC_TEST
```

Sources: [.github/workflows/sw.yml:1-69](), [.github/workflows/cmake-win64.yml:1-143]()

---

## 2. Test Data (`tessdata_unittest`) Management

Because Tesseract's test suite relies heavily on trained models, fonts, and language data files, it utilizes an external test data repository (`tessdata_unittest`, cloned from `egorpugin/tessdata`) [.github/workflows/sw.yml:45-46](), [unittest/README.md:118]().

### Repository Structure and Layout
The `tessdata_unittest` repository provides language models, specialized configuration files, and font assets [unittest/README.md:9-62]():
- **Language Data (`tessdata/`, `tessdata_best/`, `tessdata_fast/`)**: Core `.traineddata` files for engines (`eng`, `osd`, `ara`, `chi_tra`, etc.) [unittest/README.md:41-61]().
- **LSTM Training Data (`langdata_lstm/`)**: Character sets, punctuation definitions, unicharambigs, and word lists [unittest/README.md:9-40]().
- **Fonts (`fonts/`)**: TrueType font files (`arialbi.ttf`, `times.ttf`, `verdana.ttf`, `ae_Arab.ttf`, `DejaVuSans-ExtraLight.ttf`, `Lohit-Hindi.ttf`, `UnBatang.ttf`) required for text rendering and layout tests [unittest/README.md:70-76]().

### Environment Provisioning in CI
During CI execution, workflows automatically clone `tessdata_unittest` and deploy fonts and language assets into the expected paths [.github/workflows/sw.yml:45-54](), [unittest/README.md:118-120]():

```bash
# Clone test data repository
git clone https://github.com/egorpugin/tessdata tessdata_unittest

# Copy fonts to the test directory
cp tessdata_unittest/fonts/* test/testing/
```

Sources: [.github/workflows/sw.yml:45-54](), [unittest/README.md:1-123]()

---

## 3. Sanitizer Builds and Quality Scanning

To detect memory corruption, leaks, and undefined behaviors, Tesseract's CI configurations support compiler-based sanitizers (such as AddressSanitizer and UndefinedBehaviorSanitizer).

- **AddressSanitizer (ASan)**: Instruments binaries to detect out-of-bounds accesses, use-after-free errors, and memory leaks.
- **UndefinedBehaviorSanitizer (UBSan)**: Detects constructs that violate C++ undefined behavior rules (such as integer overflows, null pointer dereferences, and misaligned memory access).

These sanitizer flags are passed via `CXXFLAGS` during Autotools or CMake configuration steps in designated CI matrix jobs.

Sources: [.github/workflows/autotools.yml:1-129]()

---

## 4. OSS-Fuzz Fuzzing Infrastructure

Tesseract integrates with Google's OSS-Fuzz via continuous fuzzing workflows defined in `.github/workflows/cifuzz.yml` [.github/workflows/cifuzz.yml:1-33](). The primary entry point for the fuzzing target is implemented in `unittest/fuzzers/fuzzer-api.cpp` [unittest/fuzzers/fuzzer-api.cpp:1-100]().

### Fuzzing Target Architecture

The fuzzer initializes `TessBaseAPI`, sets up a mock environment, processes random byte sequences via a bit-reader utility, generates synthetic images (`PIX`), and runs OCR recognition [.github/fuzzers/fuzzer-api.cpp:44-100]().

```mermaid
graph TB
    subgraph "Fuzzing_Execution"
        CIFUZZ[".github/workflows/cifuzz.yml<br/>CIFuzz GitHub Action Runner"]
        INIT["LLVMFuzzerInitialize<br/>Sets TESSDATA_PREFIX and initializes TessBaseAPI"]
        TEST["LLVMFuzzerTestOneInput<br/>Consumes raw byte stream"]
    end
    
    subgraph "Code_Entities"
        BR["BitReader<br/>Reads bits sequentially from input data"]
        PIX_GEN["createPix<br/>Builds 1-bit PIX image from BitReader stream"]
        API["tesseract::TessBaseAPI<br/>Executes SetImage and GetUTF8Text"]
    end
    
    CIFUZZ --> INIT
    INIT --> TEST
    TEST --> BR
    BR --> PIX_GEN
    PIX_GEN --> API
```

### Key Fuzzing Functions and Classes
- `BitReader` [unittest/fuzzers/fuzzer-api.cpp:17-42](): Extracts individual bits sequentially from the fuzzer's input byte buffer (`const uint8_t *data`, `size_t size`) to handle pixel generation robustness.
- `LLVMFuzzerInitialize` [unittest/fuzzers/fuzzer-api.cpp:46-68](): Configures environment variables (`TESSDATA_PREFIX`), instantiates `tesseract::TessBaseAPI`, and initializes the `eng` language model.
- `LLVMFuzzerTestOneInput` [unittest/fuzzers/fuzzer-api.cpp:87-100](): Converts fuzzer input into a `PIX` structure via `createPix`, passes it to `tesseract::TessBaseAPI::SetImage`, and invokes `GetUTF8Text` to exercise recognition pathways safely.

Sources: [.github/workflows/cifuzz.yml:1-33](), [unittest/fuzzers/fuzzer-api.cpp:1-100]()

---

# Page: Engine and Training Test Suites

# Engine and Training Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unittest/dawg_test.cc](unittest/dawg_test.cc)
- [unittest/imagedata_test.cc](unittest/imagedata_test.cc)
- [unittest/lang_model_test.cc](unittest/lang_model_test.cc)
- [unittest/ligature_table_test.cc](unittest/ligature_table_test.cc)
- [unittest/lstm_recode_test.cc](unittest/lstm_recode_test.cc)
- [unittest/lstm_squashed_test.cc](unittest/lstm_squashed_test.cc)
- [unittest/lstm_test.cc](unittest/lstm_test.cc)
- [unittest/lstm_test.h](unittest/lstm_test.h)
- [unittest/mastertrainer_test.cc](unittest/mastertrainer_test.cc)
- [unittest/pango_font_info_test.cc](unittest/pango_font_info_test.cc)
- [unittest/recodebeam_test.cc](unittest/recodebeam_test.cc)
- [unittest/stringrenderer_test.cc](unittest/stringrenderer_test.cc)
- [unittest/unicharcompress_test.cc](unittest/unicharcompress_test.cc)
- [unittest/weightmatrix_deserialize_test.cc](unittest/weightmatrix_deserialize_test.cc)
- [unittest/weightmatrix_intdim_test.cc](unittest/weightmatrix_intdim_test.cc)
- [unittest/weightmatrix_scales_test.cc](unittest/weightmatrix_scales_test.cc)
- [unittest/weightmatrix_test_helper.h](unittest/weightmatrix_test_helper.h)

</details>



This section documents the specialized test suites responsible for verifying Tesseract’s neural network engine (`LSTMTrainer`), beam-search decoding (`RecodeBeamSearch`), weight matrix quantization (`WeightMatrix`), text rendering and font handling (`StringRenderer`, `PangoFontInfo`), and training infrastructure (`MasterTrainer`, `DocumentCache`, `UnicharCompress`). These test suites ensure numerical stability, regression-free training, correct page/paragraph layout rendering, and robust dictionary integration.

---

## 1. LSTM Recognition and Training Tests

The LSTM test suite evaluates network topologies, forward/backward propagation, optimization schemes (such as Adam), quantization, and determinism. It is anchored by the `LSTMTrainerTest` test fixture defined in `[unittest/lstm_test.h:44-162]()` and implemented across network specifications in `[unittest/lstm_test.cc:29-152]`.

### Key Test Cases and Verification Metrics

*   **`BasicTest`**: Verifies that convolutional feature extractors and single-layer/1D LSTM networks can train on subset data (`eng.Arial.exp0.lstmf`) to exceed baseline accuracy metrics (`[unittest/lstm_test.cc:29-47]()`).
*   **`ColorTest`**: Tests color-channel image input parsing and training using 2D feature extractors combined with LSTM layers (`[unittest/lstm_test.cc:50-57]()`).
*   **`BidiTest`**: Evaluates bidirectional 1D LSTMs (`Lbx100`) and asserts that integer-mode conversion (`TestIntMode`) maintains error rates close to floating-point execution (`[unittest/lstm_test.cc:59-68]()`).
*   **`TestAdam`**: Compares gradient descent variants, confirming that the Adam optimizer (`NF_ADAM`) accelerates convergence on complex 2D multi-layer architectures (`[unittest/lstm_test.cc:87-95]()`).
*   **`DeterminismTest`**: Ensures serial execution stability by serializing network states via `SaveTrainingDump` and `ReadTrainingDump`, verifying identical loss values across training forks (`[unittest/lstm_test.cc:109-140]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["English Arial Training Corpus"] --> B["LSTM Network Convergence Target"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["LSTMTrainerTest"] --> D["LSTMTrainer::InitNetwork"]
        D --> E["LSTMTrainer::TrainOnLine"]
        E --> F["LSTMTrainer::TestIntMode"]
        F --> G["LSTMTrainer::SaveTrainingDump"]
    end

    NaturalLanguageSpace ==> CodeEntitySpace
```
Sources: `[unittest/lstm_test.h:44-162]()`, `[unittest/lstm_test.cc:29-152]()`

---

## 2. Beam Search and Recoding Tests

Recoding and beam search tests validate how neural network output probabilities are translated into text via language models and unicharset compression. The `RecodeBeamTest` fixture (`[unittest/recodebeam_test.cc:58-68]()`) loads compressed character encodings and runs beam search decoders against mock probability matrices.

### Implementation Details

*   **`LoadUnicharset`**: Reads unicharsets, calculates radical-stroke properties, and sets up `UnicharCompress` (`[unittest/recodebeam_test.cc:70-92]()`).
*   **`RecodeBeamSearch`**: Executes beam decoding using `RecodeBeamSearch::Decode` with configurable beam widths, language model constraints (`Dict`), and path extraction (`ExtractBestPathAsLabels`, `ExtractBestPathAsUnicharIds`) (`[unittest/recodebeam_test.cc:115-149]()`).
*   **`UnicharcompressTest`**: Verifies that CJK and Indic unicharsets compress successfully under `UnicharCompress::ComputeEncoding`, checking round-trip fidelity between `EncodeUnichar` and `DecodeUnichar` (`[unittest/unicharcompress_test.cc:21-160]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        H["Multilingual Unicharsets CJK/Indic"] --> I["CTC Probability Matrix Sequences"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        J["UnicharcompressTest"] --> K["UnicharCompress::ComputeEncoding"]
        K --> L["RecodeBeamTest"]
        L --> M["RecodeBeamSearch::Decode"]
        M --> N["RecodeBeamSearch::ExtractBestPathAsLabels"]
    end

    NaturalLanguageSpace ==> CodeEntitySpace
```
Sources: `[unittest/recodebeam_test.cc:58-150]`, `[unittest/unicharcompress_test.cc:21-160]()`

---

## 3. WeightMatrix Numerical and SIMD Tests

Weight matrix tests ensure that serialized neural network layers—specifically integer-quantized matrices—do not trigger out-of-bounds reads or segmentation faults when evaluated across generic or SIMD-accelerated kernels (`IntSimdMatrix`).

### Test Suites and Safety Checks

*   **`WeightMatrixScalesTest`**: Asserts that `WeightMatrix::DeSerialize` correctly validates scale vector lengths. It accepts models with scale vectors matching output row counts or rounded SIMD paddings, while explicitly rejecting missing, legacy short, or truncated scale vectors (`[unittest/weightmatrix_scales_test.cc:31-72]()`).
*   **`WeightMatrixIntDimTest`**: Validates that zero-dimension weight matrices (`dim1 == 0` or `dim2 == 0`) are rejected during deserialization, avoiding invalid pointer arithmetic and buffer underflows inside `IntSimdMatrix::Init` (`[unittest/weightmatrix_intdim_test.cc:31-52]()`).

| Test Suite | Target Class / Function | Failure Condition Verified |
| :--- | :--- | :--- |
| `WeightMatrixScalesTest` | `WeightMatrix::DeSerialize` | Rejects models where `scales_.size() < dim1` |
| `WeightMatrixIntDimTest` | `IntSimdMatrix::Init` | Rejects matrices with zero dimensions (`dim1=0` or `dim2=0`) |
| `WeightMatrixScalesTest` | `FAST_FLOAT` paths | Guards precision compatibility paths for legacy models |

Sources: `[unittest/weightmatrix_scales_test.cc:31-72]()`, `[unittest/weightmatrix_intdim_test.cc:31-52]()`

---

## 4. Layout, String Rendering, and Font Tests

The rendering test suites evaluate synthetic text generation, Pango font configuration discovery, ligature insertion/removal, and multi-script layout handling.

### Key Components

*   **`StringRendererTest`**: Validates `StringRenderer::RenderToImage` across multiple scripts (English, Korean, Hindi, Arabic, and mixed directionality) and checks box-character alignments and newline handling (`[unittest/stringrenderer_test.cc:42-183]()`).
*   **`PangoFontInfoTest`**: Exercises `PangoFontInfo` for font description parsing, spacing properties lookup, string renderability queries (`CanRenderString`), and uncovered character pruning (`DropUncoveredChars`) (`[unittest/pango_font_info_test.cc:54-180]()`).
*   **`LigatureTableTest`**: Tests custom ligature management through `LigatureTable::AddLigatures` and `LigatureTable::RemoveLigatures` (`[unittest/ligature_table_test.cc:32-94]()`).

```mermaid
graph TD
    O["PangoFontInfoTest"] -->|Parse Description| P["PangoFontInfo::ParseFontDescriptionName"]
    P --> Q["StringRendererTest"]
    Q -->|Render String| R["StringRenderer::RenderToImage"]
    R --> S["LigatureTableTest"]
    S -->|Transform Ligatures| T["LigatureTable::AddLigatures"]
```
Sources: `[unittest/stringrenderer_test.cc:42-183]()`, `[unittest/pango_font_info_test.cc:54-180]()`, `[unittest/ligature_table_test.cc:32-94]()`

---

## 5. Training-Tool and Dataset Management Tests

Training infrastructure tests validate dataset caching strategies, lexicon compilation, and master trainer sample iteration.

### Key Modules

*   **`ImagedataTest`**: Tests memory-bounded caching in `DocumentData` and multi-document management via `DocumentCache` under `CS_ROUND_ROBIN` and `CS_SEQUENTIAL` fetching strategies (`[unittest/imagedata_test.cc:24-125]()`).
*   **`MasterTrainerTest`**: Exercises sample iteration, feature distance caches, and integration with mock classifiers (`MockClassifier`) for legacy error rate calculations (`[unittest/mastertrainer_test.cc:144-169]()`).
*   **`DawgTest`**: Validates round-trip conversion between wordlists and directed acyclic word graphs using binary tools (`wordlist2dawg`, `dawg2wordlist`) and checks prefix/word matching in `Trie` (`[unittest/dawg_test.cc:34-83]()`).

```mermaid
graph TD
    U["ImagedataTest"] -->|Simulate Load| V["DocumentCache::LoadDocuments"]
    V --> W["DocumentCache::GetPageBySerial"]
    X["DawgTest"] -->|Build Trie| Y["Trie::add_word_to_dawg"]
    Y --> Z["Trie::word_in_dawg"]
```
Sources: `[unittest/imagedata_test.cc:24-125]()`, `[unittest/mastertrainer_test.cc:144-169]()`, `[unittest/dawg_test.cc:34-83]()`

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/paramsd.cpp](src/ccmain/paramsd.cpp)
- [src/ccmain/paramsd.h](src/ccmain/paramsd.h)
- [src/ccmain/pgedit.cpp](src/ccmain/pgedit.cpp)
- [src/viewer/scrollview.cpp](src/viewer/scrollview.cpp)
- [src/viewer/scrollview.h](src/viewer/scrollview.h)
- [src/viewer/svutil.cpp](src/viewer/svutil.cpp)
- [src/viewer/svutil.h](src/viewer/svutil.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the development and debugging tools available in Tesseract. Tesseract provides remote visualization capabilities and structured error handling to assist developers in debugging page layout analysis, recognition engines, and parameter configurations. 

As a parent page, this document summarizes the main tools. For deep technical details, refer to the child pages:
- **ScrollView Visualization**: See [ScrollView Visualization](#8.1) for comprehensive documentation on the remote GUI system, `SVMenuNode`, page editor (`pgedit.cpp`), parameter editor (`paramsd.cpp`), and the Java client.
- **Error Handling and Logging**: See [Error Handling and Logging](#8.2) for details on the `ERRCODE` system, `tprintf`, `TessErrStream`, and debugging utilities.

Sources: [src/viewer/scrollview.h:1-426](), [src/ccutil/errcode.h:1-67](), [src/ccutil/tprintf.h:1-45](), [src/ccutil/tesserrstream.h:1-68]()

## ScrollView Remote Visualization

Tesseract includes **ScrollView**, a remote client-server graphical user interface designed to render text, images, and geometric primitives (bounding boxes, baselines, blobs) without tightly coupling the core OCR engine to a local GUI framework. The C++ client communicates over TCP with a Java-based rendering server.

### Architecture Overview

The C++ client uses `ScrollView` instances to represent windows, `SVNetwork` for socket communication (`[src/viewer/svutil.h:74-109]()`), and `SVEventHandler` (`[src/viewer/scrollview.h:92-101]()`) for handling user inputs such as clicks and menu selections. Advanced interactive tools like the page structure editor (`pgedit.cpp`) and the parameter editor (`paramsd.cpp`) build directly on top of this infrastructure.

```mermaid
graph TB
    subgraph "C++ Code Entity Space"
        SV["ScrollView<br/>src/viewer/scrollview.h"]
        NET["SVNetwork<br/>src/viewer/svutil.h"]
        PE["ParamsEditor<br/>src/ccmain/paramsd.h"]
        PG["pgeditor<br/>src/ccmain/pgedit.cpp"]
    end
    
    subgraph "Java Server Space"
        SRV["ScrollView.jar"]
        WIN["SVWindow"]
    end
    
    PG -->|"Draws blocks/words"| SV
    PE -->|"Builds menu tree"| SV
    SV -->|"TCP Port 8461"| NET
    NET -->|"LUA Commands"| SRV
    SRV --> WIN
    
    style SV fill:#fff,stroke:#000,stroke-width:1px
    style NET fill:#fff,stroke:#000,stroke-width:1px
    style PE fill:#fff,stroke:#000,stroke-width:1px
    style PG fill:#fff,stroke:#000,stroke-width:1px
    style SRV fill:#fff,stroke:#000,stroke-width:1px
    style WIN fill:#fff,stroke:#000,stroke-width:1px
```

For comprehensive documentation on the remote graphics system, event loops, and Java client implementation, see [ScrollView Visualization](#8.1).

Sources: [src/viewer/scrollview.h:1-426](), [src/viewer/svutil.h:74-109](), [src/ccmain/paramsd.h:95-127](), [src/ccmain/pgedit.cpp:183-210]()

## Error Handling and Logging

Tesseract provides robust utilities for logging output and managing runtime errors across the codebase. These mechanisms ensure safe error reporting and flexible verbosity control during OCR execution and training.

### Infrastructure Components

The core logging and error utilities include:
- **`ERRCODE`**: Provides type-safe error definitions with configurable actions (such as logging warnings or aborting execution).
- **`tprintf`**: A thread-safe, `printf`-style formatting function used throughout the engine for diagnostic output.
- **`TessErrStream`**: A C++ stream interface (`std::ostream` wrapper) built on top of `tprintf` for modern stream-based diagnostic logging.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ERR["ERRCODE<br/>src/ccutil/errcode.h"]
        TPR["tprintf<br/>src/ccutil/tprintf.h"]
        STR["TessErrStream<br/>src/ccutil/tesserrstream.h"]
    end
    
    subgraph "Runtime Output"
        LOG["Console / Standard Error"]
        ABORT["Execution Control / Exit"]
    end
    
    ERR -->|"Error action"| ABORT
    TPR -->|"Formatted output"| LOG
    STR -->|"Stream operator"| TPR
    
    style ERR fill:#fff,stroke:#000,stroke-width:1px
    style TPR fill:#fff,stroke:#000,stroke-width:1px
    style STR fill:#fff,stroke:#000,stroke-width:1px
    style LOG fill:#fff,stroke:#000,stroke-width:1px
    style ABORT fill:#fff,stroke:#000,stroke-width:1px
```

For detailed information on error codes, severity levels, stream usage, and debugging tips, see [Error Handling and Logging](#8.2).

Sources: [src/ccutil/errcode.h:1-67](), [src/ccutil/tprintf.h:1-45](), [src/ccutil/tesserrstream.h:1-68]()

---

# Page: ScrollView Visualization

# ScrollView Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [java/Makefile.am](java/Makefile.am)
- [java/Manifest.txt](java/Manifest.txt)
- [java/com/google/scrollview/ScrollView.java](java/com/google/scrollview/ScrollView.java)
- [java/com/google/scrollview/events/SVEvent.java](java/com/google/scrollview/events/SVEvent.java)
- [java/com/google/scrollview/events/SVEventHandler.java](java/com/google/scrollview/events/SVEventHandler.java)
- [java/com/google/scrollview/events/SVEventType.java](java/com/google/scrollview/events/SVEventType.java)
- [java/com/google/scrollview/ui/SVImageHandler.java](java/com/google/scrollview/ui/SVImageHandler.java)
- [java/com/google/scrollview/ui/SVMenuBar.java](java/com/google/scrollview/ui/SVMenuBar.java)
- [java/com/google/scrollview/ui/SVPopupMenu.java](java/com/google/scrollview/ui/SVPopupMenu.java)
- [java/com/google/scrollview/ui/SVWindow.java](java/com/google/scrollview/ui/SVWindow.java)
- [src/ccmain/paramsd.cpp](src/ccmain/paramsd.cpp)
- [src/ccmain/paramsd.h](src/ccmain/paramsd.h)
- [src/ccmain/pgedit.cpp](src/ccmain/pgedit.cpp)
- [src/ccmain/pgedit.h](src/ccmain/pgedit.h)
- [src/viewer/scrollview.cpp](src/viewer/scrollview.cpp)
- [src/viewer/scrollview.h](src/viewer/scrollview.h)
- [src/viewer/svmnode.cpp](src/viewer/svmnode.cpp)
- [src/viewer/svmnode.h](src/viewer/svmnode.h)
- [src/viewer/svutil.cpp](src/viewer/svutil.cpp)
- [src/viewer/svutil.h](src/viewer/svutil.h)
- [src/wordrec/drawfx.cpp](src/wordrec/drawfx.cpp)
- [src/wordrec/drawfx.h](src/wordrec/drawfx.h)

</details>



## Purpose and Scope

ScrollView is a remote graphics and visualization system for debugging and development purposes within Tesseract OCR. It provides a client-server architecture where Tesseract C++ code acts as a client that sends drawing commands and menu specifications to a Java-based graphical server (`java/com/google/scrollview/ScrollView.java`). This enables developers to visualize OCR processing steps, display intermediate results, inspect page layouts via the page editor (`src/ccmain/pgedit.cpp`), modify configuration parameters interactively via the parameters editor (`src/ccmain/paramsd.cpp`), and debug algorithms without embedding heavyweight graphics libraries directly into the core recognition engine.

This page documents the ScrollView client implementation in C++, `SVMenuNode`, the Java ScrollView client under `java/`, the page editor (`pgedit`), and the params editor (`paramsd`).

**Note**: ScrollView is conditionally compiled and disabled when `GRAPHICS_DISABLED` is defined. It is an optional development tool, not required for normal OCR operations.

Sources: [src/viewer/scrollview.h:1-426](), [src/viewer/scrollview.cpp:1-826](), [src/ccmain/pgedit.cpp:1-214](), [src/ccmain/paramsd.cpp:1-205](), [java/com/google/scrollview/ScrollView.java:1-127]()

## Architecture Overview

ScrollView uses a client-server model where the Tesseract C++ client communicates with a Java-based visualization server over TCP sockets (default port `8461`).

```mermaid
graph TB
    subgraph "Tesseract C++ Client"
        API["ScrollView API<br/>━━━━━━━━━━<br/>Drawing Functions<br/>Event Handling<br/>Window Management"]
        PGEDIT["Page Editor<br/>pgedit.cpp<br/>━━━━━━━━━━<br/>Display Blocks/Words<br/>Baseline Analysis"]
        PARAMSD["Params Editor<br/>paramsd.cpp<br/>━━━━━━━━━━<br/>SVMenuNode Tree<br/>ParamContent Bridge"]
        SVNET["SVNetwork<br/>━━━━━━━━━━<br/>Socket Communication<br/>Message Buffering"]
        SVUTIL["SVSync/SVSemaphore<br/>━━━━━━━━━━<br/>Process Management<br/>Thread Synchronization"]
    end
    
    subgraph "Network Layer"
        SOCKET["TCP Socket<br/>━━━━━━━━━━<br/>Port 8461<br/>Bidirectional"]
    end
    
    subgraph "Java Server"
        SVJAR["ScrollView.jar<br/>━━━━━━━━━━<br/>Java / Piccolo2D GUI<br/>SVWindow Instances"]
    end
    
    API -->|"SendMsg()<br/>Draw Commands"| SVNET
    PGEDIT -->|"Drawings & Messages"| API
    PARAMSD -->|"SVMenuNode BuildMenu()"| API
    SVNET -->|"send()"| SOCKET
    SOCKET -->|"Messages"| SVJAR
    SVJAR -->|"User Events & Popup"| SOCKET
    SOCKET -->|"recv()"| SVNET
    SVUTIL -.->|"StartProcess()<br/>Java VM"| SVJAR
```

Sources: [src/viewer/scrollview.h:100-193](), [src/viewer/svutil.h:40-108](), [src/ccmain/pgedit.cpp:183-214](), [src/ccmain/paramsd.cpp:102-127]()

### Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| `ScrollView` | [src/viewer/scrollview.h:100-425]() | Main C++ window API, drawing primitives, event dispatch |
| `SVNetwork` | [src/viewer/svutil.h:74-108]() | TCP socket management, message send/receive, buffering |
| `SVSync` | [src/viewer/svutil.h:40-45]() | Process creation (`fork`/`CreateProcess` for Java server) |
| `SVSemaphore` | [src/viewer/svutil.h:49-68]() | Cross-platform semaphore wrapper for thread signaling |
| `SVMenuNode` | [src/viewer/svmnode.h:40-98]() | Hierarchical menu and popup tree builder |
| `ParamsEditor` | [src/ccmain/paramsd.h:98-127]() | Bridges Tesseract parameters (`BoolParam`, `IntParam`, etc.) to GUI |
| `Java Client` | [java/com/google/scrollview/ScrollView.java:1-127]() | Java entry point, Piccolo2D canvas rendering, I/O loop |

Sources: [src/viewer/scrollview.h:40-110](), [src/viewer/svutil.h:40-108](), [src/ccmain/paramsd.h:48-91](), [java/com/google/scrollview/ScrollView.java:28-133]()

---

## Java ScrollView Client (`java/`)

The Java server portion of ScrollView resides under the `java/` directory and is built into `ScrollView.jar` using Ant or Autotools/Make (`java/Makefile.am`). It relies on the **Piccolo2D** framework for rendering and zoomable canvas operations.

### Java Package Layout and Classes

```mermaid
graph TB
    subgraph "java/com/google/scrollview/"
        MAIN["ScrollView.java<br/>━━━━━━━━━━<br/>Main Server Loop<br/>Socket Listener<br/>Argument Parsing"]
        
        subgraph "ui/"
            SVWINDOW["SVWindow.java<br/>━━━━━━━━━━<br/>JFrame / PCanvas<br/>Zoom & Pan<br/>Draw Primitives"]
            SVMENUBAR["SVMenuBar.java<br/>━━━━━━━━━━<br/>Top Menu Bar"]
            SVPOPUP["SVPopupMenu.java<br/>━━━━━━━━━━<br/>Right-Click Menu"]
            SVITEM["SVMenuItem / SVSubMenuItem<br/>━━━━━━━━━━<br/>Menu Actions"]
        end
        
        subgraph "events/"
            SVEVENT_J["SVEvent.java<br/>━━━━━━━━━━<br/>Event Data"]
            SVEVENTHANDLER_J["SVEventHandler.java<br/>━━━━━━━━━━<br/>Listener Interface"]
        end
    end
    
    MAIN --> SVWINDOW
    SVWINDOW --> SVMENUBAR
    SVWINDOW --> SVPOPUP
    SVMENUBAR --> SVITEM
    SVPOPUP --> SVITEM
```

Sources: [java/Makefile.am:8-36](), [java/com/google/scrollview/ScrollView.java:27-133](), [java/com/google/scrollview/ui/SVWindow.java:46-116]()

### Server I/O and Protocol Processing

The main Java entry point (`java/com/google/scrollview/ScrollView.java`) opens a `ServerSocket` on port `8461` (`SERVER_PORT`), waits for a client connection, and enters an `IOLoop()` [java/com/google/scrollview/ScrollView.java:34-133]():
1. Reads lines from the TCP input stream (`receiveMessage()`) [java/com/google/scrollview/ScrollView.java:82-85].
2. Parses incoming command arguments (`parseArguments()`) separating strings, booleans, floats, and integers [java/com/google/scrollview/ScrollView.java:145-178].
3. Manages incoming polylines (`polylineSize` / `polylineScanned`) for high-performance coordinate transmission [java/com/google/scrollview/ScrollView.java:108-121].
4. Dispatches calls to specific `SVWindow` instances (e.g. creating paths, drawing images, adding menu items).
5. Captures user mouse/keyboard actions on the `PCanvas` and sends `SVEvent` strings back to the C++ client via `addMessage()` [java/com/google/scrollview/ScrollView.java:60-80].

Sources: [java/com/google/scrollview/ScrollView.java:32-133](), [java/com/google/scrollview/ui/SVWindow.java:117-192]()

---

## Client-Server Communication

### Connection Establishment

The first `ScrollView` instance created on the C++ side initiates the connection and launches the Java server process if not already running:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SV as "ScrollView Constructor"
    participant NET as "SVNetwork"
    participant SYNC as "SVSync"
    participant JAVA as "Java Server"
    
    App->>SV: new ScrollView(...)
    SV->>NET: new SVNetwork("localhost", 8461)
    NET->>JAVA: connect() attempt
    
    alt Server Not Running
        NET-->>JAVA: Connection refused
        NET->>SYNC: StartProcess(java, ScrollView.jar)
        SYNC->>JAVA: fork()/CreateProcess()
        JAVA-->>JAVA: Start listening on port 8461
        loop Retry Connection
            NET->>JAVA: connect()
            alt Still Starting
                JAVA-->>NET: Connection refused
                NET-->>NET: sleep(1s)
            else Ready
                JAVA-->>NET: Connected
            end
        end
    else Server Already Running
        JAVA-->>NET: Connected
    end
    
    SV->>SV: Start MessageReceiver thread
    SV->>SV: Start EventHandler thread
```

Sources: [src/viewer/scrollview.cpp:269-317](), [src/viewer/svutil.cpp:65-114](), [src/viewer/svutil.cpp:268-348]()

### Network Layer Implementation

The `SVNetwork` class manages thread-safe sending and non-blocking line reception over the socket (`src/viewer/svutil.cpp`):
- `SVNetwork::Send()` locks `mutex_send_` and appends messages to `msg_buffer_out_` [src/viewer/svutil.cpp:166-169].
- `SVNetwork::Flush()` loops through `send()` system calls until the outgoing buffer is completely drained [src/viewer/svutil.cpp:172-193].
- `SVNetwork::Receive()` uses `select()` with a timeout and `strtok_r()` to tokenize incoming messages by newline (`\n`) [src/viewer/svutil.cpp:197-239].

Sources: [src/viewer/svutil.cpp:162-239](), [src/viewer/svutil.h:74-108]()

---

## Window and Drawing API

### Drawing Primitives and Coordinates

Each `ScrollView` instance represents one window and provides methods to draw lines, rectangles, ellipses, text, and images [src/viewer/scrollview.h:100-193]. 

- **Colors**: Specified via `Color` enums (e.g. `ScrollView::RED`, `ScrollView::BLUE`) or explicit RGBA components [src/viewer/scrollview.h:109-159], [src/viewer/scrollview.cpp:589-606].
- **Polyline Buffering**: `SetCursor()` and `DrawTo()` accumulate points in an `SVPolyLineBuffer` to batch multi-segment paths efficiently [src/viewer/scrollview.cpp:451-477].
- **Y-Axis Reversal**: Supports `y_axis_is_reversed_` flags for coordinate systems originating at the bottom-left [src/viewer/scrollview.cpp:808-814].

Sources: [src/viewer/scrollview.h:109-193](), [src/viewer/scrollview.cpp:451-511](), [src/viewer/scrollview.cpp:808-814]()

---

## Event Handling System

ScrollView implements a multi-threaded event handling architecture with one global `MessageReceiver` thread and per-window `EventHandler` threads.

```mermaid
sequenceDiagram
    participant Java as "Java Server"
    participant Net as "SVNetwork"
    participant MsgRecv as "MessageReceiver Thread"
    participant EventTable as "event_table_[]"
    participant EventHdlr as "EventHandler Thread"
    participant Callback as "SVEventHandler"
    
    Java->>Net: User action / click
    Net->>MsgRecv: Receive() returns parsed message string
    MsgRecv->>MsgRecv: Parse into SVEvent
    MsgRecv->>EventTable: SetEvent(SVET_CLICK & SVET_ANY)
    MsgRecv->>EventHdlr: Signal() semaphore (2x)
    
    EventHdlr->>EventHdlr: Wait() on semaphore
    EventHdlr->>EventTable: Retrieve event by counter
    EventHdlr->>Callback: Notify(SVEvent*)
    Callback-->>EventHdlr: Process event
```

Sources: [src/viewer/scrollview.cpp:87-184](), [src/viewer/scrollview.cpp:320-352]()

Applications implement the `SVEventHandler` interface and override `Notify(const SVEvent* sve)` to receive clicks, key inputs, or menu selections [src/viewer/scrollview.h:90-101].

Sources: [src/viewer/scrollview.h:53-101](), [src/viewer/scrollview.cpp:320-448]()

---

## Menu System and `SVMenuNode`

Hierarchical menus (both top menu bars and right-click popup menus) are constructed using the `SVMenuNode` class (`src/viewer/svmnode.h`, `src/viewer/svmnode.cpp`).

### `SVMenuNode` Structure and Methods

```mermaid
graph TB
    ROOT["SVMenuNode Root<br/>━━━━━━━━━━<br/>AddChild(txt)<br/>AddChild(txt, cmd_event)<br/>AddChild(txt, cmd_event, tv)"]
    SUB["SubMenu Node<br/>━━━━━━━━━━<br/>parent_ = Root<br/>child_ = Leaf"]
    LEAF["Leaf Node<br/>━━━━━━━━━━<br/>cmd_event_ = ID<br/>is_check_box_entry_ = bool<br/>toggle_value_ = bool"]
    
    ROOT --> SUB
    SUB --> LEAF
```

Sources: [src/viewer/svmnode.h:40-98](), [src/viewer/svmnode.cpp:46-143]()

- `AddChild(const char* txt)` creates submenu parent containers [src/viewer/svmnode.h:50].
- `AddChild(const char* txt, int command_event)` creates actionable menu leaves [src/viewer/svmnode.h:53].
- `AddChild(const char* txt, int command_event, int tv)` creates checkbox/flag toggle items [src/viewer/svmnode.h:56].
- `BuildMenu(ScrollView* sv, bool menu_bar)` recursively serializes the tree into `addMenuBarItem` or `addPopupMenuItem` commands sent across the network [src/viewer/svmnode.h:69], [src/viewer/svmnode.cpp:120-143].

Sources: [src/viewer/svmnode.h:40-98](), [src/viewer/svmnode.cpp:46-143]()

---

## Page Editor and Parameter Editor

ScrollView integrates tightly with Tesseract's interactive debugging tools: the **Page Editor** (`pgedit`) and the **Parameters Editor** (`paramsd`).

### Page Editor (`pgedit.cpp`)
The page editor (`src/ccmain/pgedit.cpp`) displays intermediate OCR stages—such as binarized images, recognized blocks, baselines, and baseline-normalized words (`bln_word_window`) [src/ccmain/pgedit.cpp:106-210]. 
- `build_image_window()` initializes the main editor window and attaches command/popup event handlers [src/ccmain/pgedit.cpp:200-214].
- Mouse click events (`show_point()`) inspect bounding boxes of words, blocks, and connected components (`C_BLOB`), printing coordinates and baseline offsets directly to the window message area [src/ccmain/pgedit.cpp:142-170].

### Parameters Editor (`paramsd.cpp`)
The parameters editor (`src/ccmain/paramsd.cpp`) allows developers to view and modify Tesseract configuration variables (`BOOL_VAR`, `INT_VAR`, `DOUBLE_VAR`, `STRING_VAR`) directly from the ScrollView GUI [src/ccmain/paramsd.cpp:19-205]:
- `ParamContent` acts as a polymorphic wrapper (`VT_INTEGER`, `VT_BOOLEAN`, `VT_STRING`, `VT_DOUBLE`) around underlying parameter instances, providing uniform getters, setters, and ID mappings (`vcMap`) [src/ccmain/paramsd.h:48-91].
- `ParamsEditor::BuildListOfAllLeaves()` inspects registered parameters, organizes them into hierarchical prefix categories (split by underscores like `tesseract_foo_bar`), and builds an `SVMenuNode` tree [src/ccmain/paramsd.cpp:183-205].
- When a user selects a parameter popup option, `ParamsEditor::Notify()` catches `SVET_POPUP` events and updates the corresponding runtime parameter value [src/ccmain/paramsd.h:98-106].

Sources: [src/ccmain/pgedit.cpp:1-214](), [src/ccmain/paramsd.cpp:1-205](), [src/ccmain/paramsd.h:48-127]()

Sources: [src/viewer/scrollview.h:1-426](), [src/viewer/scrollview.cpp:1-826](), [src/viewer/svutil.h:1-112](), [src/viewer/svmnode.h:1-104](), [src/ccmain/pgedit.cpp:1-214](), [src/ccmain/paramsd.cpp:1-205](), [src/ccmain/paramsd.h:1-132](), [java/com/google/scrollview/ScrollView.java:1-127]()

---

# Page: Error Handling and Logging

# Error Handling and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccstruct/linlsq.cpp](src/ccstruct/linlsq.cpp)
- [src/ccutil/errcode.cpp](src/ccutil/errcode.cpp)
- [src/ccutil/errcode.h](src/ccutil/errcode.h)
- [src/ccutil/host.h](src/ccutil/host.h)
- [src/ccutil/tesserrstream.h](src/ccutil/tesserrstream.h)
- [src/ccutil/tprintf.cpp](src/ccutil/tprintf.cpp)
- [src/ccutil/tprintf.h](src/ccutil/tprintf.h)

</details>



## Purpose and Scope

This document describes Tesseract's error handling and logging infrastructure used throughout the codebase for reporting errors, debugging, and monitoring execution. For debugging visualization tools, see [ScrollView Visualization](#8.1). For testing infrastructure, see [Testing Infrastructure](#7.2).

Sources: [src/ccutil/errcode.h:1-67](), [src/ccutil/tprintf.h:1-45]()

## ERRCODE Error Handling System

### Architecture

The `ERRCODE` class provides a lightweight, compile-time error handling mechanism [src/ccutil/errcode.h:38-50](). Each error is defined as a `constexpr ERRCODE` instance with a descriptive message string.

```mermaid
classDiagram
    class ERRCODE {
        -const char* message
        +error(caller, action, format, ...) void
        +ERRCODE(string)
    }
    
    class TessErrorLogCode {
        <<enumeration>>
        DBG = -1
        TESSLOG = 0
        TESSEXIT = 1
        ABORT = 2
    }
    
    ERRCODE --> TessErrorLogCode : uses
    
    note for ERRCODE "Constexpr instances defined\nthroughout codebase"
    note for TessErrorLogCode "Controls error behavior"
```

Sources: [src/ccutil/errcode.h:38-50](), [src/ccutil/errcode.h:27-32]()

### Error Severity Levels

The `TessErrorLogCode` enum defines four severity levels that control program behavior when an error occurs [src/ccutil/errcode.h:27-32]():

| Level | Value | Behavior | Use Case |
|-------|-------|----------|----------|
| `DBG` | -1 | Log without alert | Debug information |
| `TESSLOG` | 0 | Alert user, continue | Recoverable errors |
| `TESSEXIT` | 1 | Exit after error | Unrecoverable errors |
| `ABORT` | 2 | Abort immediately | Critical failures |

In debug builds, `ABORT` triggers `__builtin_trap()` to generate a segmentation fault with stack trace [src/ccutil/errcode.cpp:73-83](). In release builds, it calls `abort()` directly [src/ccutil/errcode.cpp:83]().

Sources: [src/ccutil/errcode.h:27-32](), [src/ccutil/errcode.cpp:67-86]()

### Common Error Codes

Tesseract defines error codes throughout the codebase as `constexpr ERRCODE` instances:

**General Errors:**
- `ASSERT_FAILED` - Assertion failures [src/ccutil/errcode.h:52]()
- `BADERRACTION` - Invalid error action [src/ccutil/errcode.cpp:30]()

**Statistical Errors:**
- `EMPTY_LLSQ` - Operation on empty `LLSQ` accumulator [src/ccstruct/linlsq.cpp:26]()

Sources: [src/ccutil/errcode.h:52](), [src/ccutil/errcode.cpp:30](), [src/ccstruct/linlsq.cpp:26]()

### Error Handling Flow

```mermaid
flowchart TD
    Start["ErrorConditionDetected"]
    CheckDebug{"NDEBUGguard?"}
    CallError["ERRCODE::error"]
    FormatMsg["ConstructErrorMessage"]
    PrintStderr["PrintToStderr"]
    CheckAction{"CheckAction"}
    Return["ReturnToCaller"]
    Exit["ExitProgram"]
    DebugAbort{"DebugBuild?"}
    Trap["__builtin_trap"]
    AbortCall["abort"]
    
    Start --> CheckDebug
    CheckDebug -->|"Yes"| CallError
    CheckDebug -->|"No"| CallError
    CallError --> FormatMsg
    FormatMsg --> PrintStderr
    PrintStderr --> CheckAction
    CheckAction -->|"DBG or TESSLOG"| Return
    CheckAction -->|"TESSEXIT"| Exit
    CheckAction -->|"ABORT"| DebugAbort
    DebugAbort -->|"Yes"| Trap
    DebugAbort -->|"No"| AbortCall
```

Sources: [src/ccutil/errcode.cpp:40-87]()

### Usage Pattern

**Defining Error Codes:**

```cpp
// Define at file or namespace scope
constexpr ERRCODE MY_ERROR("Description of what went wrong");

// Use in function
if (error_condition) {
    MY_ERROR.error("FunctionName", ABORT, "Additional context: %d", value);
}
```

Sources: [src/ccutil/errcode.h:38-50](), [src/ccutil/errcode.cpp:40-87]()

### Assertion Macros

Two convenience macros build on `ERRCODE` [src/ccutil/errcode.h:56-63]():

```cpp
// Basic assertion - aborts if condition is false
ASSERT_HOST(pointer != nullptr);

// Assertion with custom message
ASSERT_HOST_MSG(x > 0, "Expected positive value, got %d", x);
```

Both use the `ASSERT_FAILED` error code and `ABORT` severity [src/ccutil/errcode.h:52-63]().

Sources: [src/ccutil/errcode.h:52-63]()

## Logging System

### tprintf Function

The `tprintf()` function provides printf-style logging throughout Tesseract [src/ccutil/tprintf.h:36-41]():

```mermaid
flowchart LR
    Caller["tprintf"]
    VaList["BuildVaList"]
    GetFP["get_debugfp"]
    VFPrintf["vfprintf"]
    
    Caller --> VaList
    VaList --> GetFP
    GetFP --> VFPrintf
```

**Implementation:**

```cpp
inline void tprintf(const char *format, ...) {
  va_list args;
  va_start(args, format);
  vfprintf(get_debugfp(), format, args);
  va_end(args);
}
```

Sources: [src/ccutil/tprintf.h:36-41]()

### Output Redirection

Output destination is controlled by the `debug_file` parameter [src/ccutil/tprintf.cpp:37-71]():

```mermaid
flowchart TD
    GetDebugFP["get_debugfp"]
    CheckFile{"debug_file empty"}
    UseSterr["ReturnStderr"]
    CheckCurrent{"debugfp == stderr"}
    OpenFile["fopen"]
    ClosePrev["fclose"]
    ReturnFP["ReturnDebugFP"]
    
    GetDebugFP --> CheckFile
    CheckFile -->|"Yes"| CheckCurrent
    CheckCurrent -->|"No"| ClosePrev
    ClosePrev --> UseSterr
    CheckCurrent -->|"Yes"| UseSterr
    CheckFile -->|"No"| OpenFile
    OpenFile --> ReturnFP
```

**Output Configuration:**

| `debug_file` Value | Output Destination |
|-------------------|-------------------|
| `""` (empty, default) | `stderr` |
| File path | Specified file (binary write mode) |
| `"/dev/null"` | Discarded (Windows: `"nul"`) |

Sources: [src/ccutil/tprintf.cpp:37-71]()

### Log Level Control

The `log_level` integer parameter filters log messages by importance [src/ccutil/tprintf.cpp:35]():

```cpp
INT_VAR(log_level, INT_MAX, "Logging level");
```

Default value of `INT_MAX` shows all messages [src/ccutil/tprintf.cpp:35]().

Sources: [src/ccutil/tprintf.h:30](), [src/ccutil/tprintf.cpp:35]()

### C++ Stream Interface

`TessErrStream` provides an iostream-compatible interface for C++ code [src/ccutil/tesserrstream.h:26-68]():

```mermaid
classDiagram
    class streambuf {
        <<standard library>>
        +overflow(c) int_type
        +xsputn(s, n) streamsize
    }
    
    class ostream {
        <<standard library>>
    }
    
    class TessStreamBuf {
        -FILE* debugfp
        +overflow(c) int_type
        +xsputn(s, n) streamsize
    }
    
    class TessErrStream {
        -TessStreamBuf buf
        +TessErrStream()
    }
    
    streambuf <|-- TessStreamBuf
    ostream <|-- TessErrStream
    TessErrStream *-- TessStreamBuf
```

**Implementation:**

`TessStreamBuf` overrides `overflow()` and `xsputn()` to write through `get_debugfp()` [src/ccutil/tesserrstream.h:31-48]():

```cpp
virtual int_type overflow(int_type c) override {
    if (c != EOF) {
        if (debugfp == nullptr) {
            debugfp = get_debugfp();
        }
        if (fputc(c, debugfp) == EOF) {
            return EOF;
        }
    }
    return c;
}
```

Sources: [src/ccutil/tesserrstream.h:26-68]()

**Global Instance:**

A global `tesserr` object is available throughout the codebase [src/ccutil/tesserrstream.h:64]():

```cpp
extern TESS_API TessErrStream tesserr;

// Usage:
tesserr << "Processing " << count << " items" << std::endl;
```

Sources: [src/ccutil/tesserrstream.h:64](), [src/ccutil/tprintf.cpp:73]()

## Integration with System Components

### Error Handling in Linear Least Squares

The `LLSQ` class defines specific error codes for statistical operations [src/ccstruct/linlsq.cpp:26]():

```cpp
constexpr ERRCODE EMPTY_LLSQ("Can't delete from an empty LLSQ");

void LLSQ::remove(double x, double y) {
    if (total_weight <= 0.0) {
        EMPTY_LLSQ.error("LLSQ::remove", ABORT);
    }
    // ... implementation
}
```

Sources: [src/ccstruct/linlsq.cpp:26](), [src/ccstruct/linlsq.cpp:82-92]()

## Debug vs Release Behavior

```mermaid
flowchart TB
    Source["SourceCode"]
    
    subgraph DebugBuild
        AllChecks["AllErrorChecksEnabled"]
        TrapAbort["ABORT to __builtin_trap"]
    end
    
    subgraph ReleaseBuild
        CoreChecks["CoreChecksOnly"]
        AbortCall["ABORT to abort"]
    end
    
    Source --> AllChecks
    Source --> CoreChecks
    AllChecks --> TrapAbort
    CoreChecks --> AbortCall
```

**Stack Trace Generation:**

Debug builds use `__builtin_trap()` for `ABORT` to preserve stack traces [src/ccutil/errcode.cpp:73-83]():

```cpp
#if !defined(NDEBUG)
    // Create deliberate abnormal exit for better stack trace
#  if defined(__GNUC__)
    __builtin_trap();
#  else
    *reinterpret_cast<int *>(0) = 0;
#  endif
#endif
    abort();
```

Sources: [src/ccutil/errcode.cpp:73-83]()

## Summary Table

| Component | Purpose | Key Types | Configuration |
|-----------|---------|-----------|---------------|
| `ERRCODE` | Error reporting | `ERRCODE` class, `TessErrorLogCode` enum | Compile-time error definitions |
| `tprintf()` | Printf-style logging | Function | `debug_file`, `log_level` parameters |
| `tesserr` | C++ stream logging | `TessErrStream` class | Uses same `debug_file` as `tprintf()` |
| Assertions | Condition checking | `ASSERT_HOST`, `ASSERT_HOST_MSG` macros | Always enabled |

Sources: [src/ccutil/errcode.h:1-67](), [src/ccutil/errcode.cpp:1-89](), [src/ccutil/tprintf.h:1-45](), [src/ccutil/tprintf.cpp:1-75](), [src/ccutil/tesserrstream.h:1-68]()

---

# Page: Glossary

# Glossary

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
- [src/dict/dawg.h](src/dict/dawg.h)
- [src/dict/trie.cpp](src/dict/trie.cpp)
- [src/dict/trie.h](src/dict/trie.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)
- [src/training/combine_tessdata.cpp](src/training/combine_tessdata.cpp)
- [tesseract.pc.cmake](tesseract.pc.cmake)
- [tesseract.pc.in](tesseract.pc.in)

</details>



## Purpose and Scope
This document provides a comprehensive technical glossary of codebase-specific terms, domain concepts, abbreviations, and architectural jargon used across the Tesseract OCR engine. It maps high-level optical character recognition (OCR) concepts to their concrete C++ classes, data structures, and subsystems within `libtesseract`. Every entry includes precise file references to assist developers in navigating the source tree.

---

## 1. Engine Modes and Segmentation Configuration

### OCR Engine Mode (OEM)
`OEM` specifies which underlying recognition engine(s) Tesseract invokes during processing [doc/tesseract.1.asc:80-87](). Tesseract supports a legacy character-pattern classifier (Tesseract 3 style), a modern neural network line recognizer (LSTM), or a combined dual-engine mode [README.md:27]().
* **Code Entities:** Defined as `OcrEngineMode` in `include/tesseract/publictypes.h` and `include/tesseract/capi.h:65-70`(). Managed by `tessedit_ocr_engine_mode` in `src/ccmain/tessedit.cpp:150-152]()` and `src/ccmain/tesseractclass.cpp:119-123()`.
* **Modes:**
  * `OEM_TESSERACT_ONLY` (0): Legacy engine only [doc/tesseract.1.asc:83]().
  * `OEM_LSTM_ONLY` (1): Neural net LSTM engine only [doc/tesseract.1.asc:84]().
  * `OEM_TESSERACT_LSTM_COMBINED` (2): Combined legacy and LSTM engines [doc/tesseract.1.asc:85]().
  * `OEM_DEFAULT` (3): Default mode based on available data components [doc/tesseract.1.asc:86]().

### Page Segmentation Mode (PSM)
`PSM` dictates how Tesseract divides an input image into lines, words, or blocks before recognition [doc/tesseract.1.asc:60-79]().
* **Code Entities:** Defined as `PageSegMode` in `include/tesseract/publictypes.h` and `include/tesseract/capi.h:71-87()`. Controlled via the `tessedit_pageseg_mode` parameter in `src/ccmain/tesseractclass.cpp:77-83()`.
* **Common Modes:** `PSM_AUTO` (3) for fully automatic page segmentation without OSD [doc/tesseract.1.asc:67](), `PSM_SINGLE_LINE` (7) for single text lines [doc/tesseract.1.asc:71](), and `PSM_SINGLE_CHAR` (10) for isolated characters [doc/tesseract.1.asc:74]().

```mermaid
graph TD
    UserCLI["CommandLineInput"] -->|"--oem N"| OcrEnum["OcrEngineMode in include/tesseract/publictypes.h"]
    UserCLI -->|"--psm N"| PsmEnum["PageSegMode in include/tesseract/publictypes.h"]
    OcrEnum --> InitEngine["Tesseract::init_tesseract_lang_data in src/ccmain/tessedit.cpp:76"]
    PsmEnum --> TessClass["Tesseract::tessedit_pageseg_mode in src/ccmain/tesseractclass.cpp:77"]
    InitEngine --> BaseAPI["TessBaseAPI::Init in src/api/baseapi.cpp"]
    TessClass --> BaseAPI
```
*Sources: [doc/tesseract.1.asc:60-87](), [include/tesseract/publictypes.h](), [include/tesseract/capi.h:65-87](), [src/ccmain/tessedit.cpp:76-152](), [src/ccmain/tesseractclass.cpp:77-83]()*.

---

## 2. Linguistic and Dictionary Subsystems

### Directed Acyclic Word Graph (DAWG)
A `DAWG` is a compressed finite-state automaton used by Tesseract's language model to represent dictionaries, word lists, punctuation patterns, and numeric structures efficiently [src/dict/dawg.h:4-5]().
* **Code Entities:** Represented by the abstract base class `Dawg` in `src/dict/dawg.h:110`(), with concrete implementations like `SquishedDawg` and `Trie`. Methods include `word_in_dawg()` [src/dict/dawg.h:131-132]() and `edge_char_of()` [src/dict/dawg.h:156-157]() for graph traversal.

### Permuter
The `Permuter` classifies the lexical validity and grammatical role of a recognized word string during decoding.
* **Code Entities:** Represented by `PermuterType` associated with `Dawg` instances [src/dict/dawg.h:125-126](), distinguishing dictionary words, number patterns, punctuation, and fragment sequences.

```mermaid
graph TD
    WordChoice["WERD_CHOICE in include/tesseract/ocrclass.h"] -->|Lookup| DawgBase["Dawg::word_in_dawg in src/dict/dawg.h:131"]
    DawgBase --> SquishedDawg["SquishedDawg (Compressed DAWG)"]
    SquishedDawg --> EdgeTraversal["Dawg::edge_char_of in src/dict/dawg.h:156"]
    EdgeTraversal --> PermuterEval["PermuterType Classification in src/dict/dawg.h:125"]
```
*Sources: [src/dict/dawg.h:4-157]()*.

---

## 3. Data Structures and Image Processing Concepts

### Blob (`C_BLOB`, `PBLOB`)
A `Blob` is a connected component of black pixels extracted from an image, representing a character candidate, diacritic mark, or sub-component.
* **Code Entities:** `C_BLOB` is defined with outline structures (`C_OUTLINE`) in `src/dict/dawg.h` and manipulated via iterator classes like `C_BLOB_IT` [src/api/baseapi.cpp:52]().

### Shirorekha / Devanagari Splitting
`Shirorekha` refers to the horizontal top-line connecting characters in scripts like Devanagari and Hindi. Tesseract splits this line during preprocessing to segment individual character glyphs.
* **Code Entities:** Handled by `ShiroRekhaSplitter` declared in `src/textord/devanagari_processing.h` and included in `src/ccmain/tesseractclass.h:34()`.

### Page Result Hierarchy (`PAGE_RES`)
The top-level container holding all structural analysis and recognition results for an entire document page.
* **Code Entities:** `PAGE_RES` manages hierarchical containment structures [src/ccmain/tesseractclass.h:59](): `BLOCK_RES` (blocks), `ROW_RES` (text lines), `WERD_RES` (words), and `BLOB_CHOICE` (character hypotheses and ratings) [src/api/baseapi.cpp:45]().

### RecodeBeamSearch and RecodeNode
The beam search decoder used in the LSTM recognition engine to translate neural network softmax probability outputs into character sequences while integrating dictionary constraints.
* **Code Entities:** Implemented in `recodebeam.h` and managed within `LSTMRecognizer` [src/lstm/lstmrecognizer.h:27]() and `src/lstm/lstmrecognizer.cpp:35()`.

---

## 4. File Formats and Component Management

### Traineddata
The standard binary container format bundling all language-specific models, dictionaries, unicharsets, and neural network weights into a single file [src/ccmain/tessedit.cpp:87-95]().
* **Code Entities:** Managed by `TessdataManager` [src/ccmain/tessedit.cpp:68-69]() using the suffix `.traineddata` (`kTrainedDataSuffix`) [src/api/baseapi.cpp:53]() and serialized via `TFile`. Component types include `TESSDATA_LSTM` and `TESSDATA_LANG_CONFIG` [src/ccmain/tessedit.cpp:114]().

| Component Constant | Description |
| :--- | :--- |
| `TESSDATA_LANG_CONFIG` | Language-specific configuration variables [src/ccmain/tessedit.cpp:114]() |
| `TESSDATA_LSTM` | Neural network weights and architecture definition [src/lstm/lstmrecognizer.cpp:78]() |
| `TESSDATA_LSTM_RECODER` | Character compression and unicharset mapping [src/lstm/lstmrecognizer.cpp:116]() |

*Sources: [src/api/baseapi.cpp:53](), [src/ccmain/tessedit.cpp:68-116](), [src/lstm/lstmrecognizer.cpp:78-116]()*.