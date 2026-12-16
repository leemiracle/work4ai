<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THULAC-Python · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thulac/__init__.py](thulac/__init__.py)

</details>



This document describes the system architecture of THULAC-Python (THU Lexical Analyzer for Chinese), a comprehensive toolkit for Chinese lexical analysis. It outlines the high-level design, core components, and their interactions within the system. For installation and usage information, see [Installation and Quick Start](#1.1), and for a detailed API reference, see [API Reference](#1.2).

## 1. Architectural Overview

THULAC-Python is designed as a pipeline-based system for processing Chinese text. Its architecture follows a clear sequence of text preprocessing, segmentation/tagging, and postprocessing steps, with configurable components that can be enabled or disabled through parameters.

```mermaid
graph TD
    subgraph "THULAC Core System"
        THULAC["thulac class"] --> Preprocess["Preprocesser"]
        THULAC --> |"if seg_only=True"| CWS["CBTaggingDecoder (CWS)"]
        THULAC --> |"if seg_only=False"| POS["CBTaggingDecoder (POS)"]
        THULAC --> Postprocess["Postprocessers"]
        
        Postprocess --> NSDict["NSDict"]
        Postprocess --> IdiomDict["IdiomDict"]
        Postprocess --> |"if user_dict provided"| UserDict["UserDict"]
        Postprocess --> TimeWord["TimeWord"]
        Postprocess --> Punctuation["Punctuation"]
        
        THULAC --> |"if filt=True"| Filter["Filter"]
    end
    
    CWS --> |"Segmented Text"| Postprocess
    POS --> |"Tagged Text"| Postprocess
    
    subgraph "C++ Extension (Optional)"
        THULAC --> |"if using fast methods"| SO["SoExtention"]
        SO --> |"libthulac.so"| CppLib["C++ Library"]
    end
```

**Title: High-level Architecture of THULAC-Python**

Sources: [thulac/__init__.py:22-67](), [README.md:17-23]()

## 2. Core Components and Responsibilities

THULAC-Python consists of several core components, each responsible for specific tasks in the text processing pipeline:

| Component | Class | Responsibility |
|-----------|-------|----------------|
| Main Entry Point | `thulac` | Initializes the system, processes user parameters, and provides the API |
| Preprocessor | `Preprocesser` | Cleans text and optionally converts traditional to simplified Chinese |
| Segmentation Decoder | `CBTaggingDecoder` | Performs character-based word segmentation |
| Tagging Decoder | `CBTaggingDecoder` | Performs word segmentation and part-of-speech tagging |
| NS Dictionary | `Postprocesser` | Handles named entity recognition for locations |
| Idiom Dictionary | `Postprocesser` | Recognizes Chinese idioms |
| User Dictionary | `Postprocesser` | Applies custom dictionary entries |
| Time Word Processor | `TimeWord` | Handles time expressions |
| Punctuation Processor | `Punctuation` | Processes punctuation marks |
| Filter | `Filter` | Removes meaningless words (when enabled) |
| C++ Extension | `SoExtention` | Provides faster processing through C++ |

The system uses a character-based tagging approach, with the `CBTaggingDecoder` as the core engine for both word segmentation and part-of-speech tagging.

Sources: [thulac/__init__.py:1-10](), [thulac/__init__.py:22-67]()

## 3. Component Relationships

The following diagram illustrates the relationships between the main components of the THULAC-Python system:

```mermaid
classDiagram
    class thulac {
        __preprocesserpreprocesser: Preprocesser
        __cws_tagging_decoder: CBTaggingDecoder
        __tagging_decoder: CBTaggingDecoder
        __nsDict: Postprocesser
        __idiomDict: Postprocesser
        __userDict: Postprocesser
        __timeword: TimeWord
        __punctuation: Punctuation
        __myfilter: Filter
        __so: SoExtention
        +cut(text, text_format)
        +fast_cut(text, text_format)
        +cut_f(input_file, output_file)
        +fast_cut_f(input_file, output_file)
    }
    
    class Preprocesser {
        +clean(sentence)
        +T2S(sentence)
    }
    
    class CBTaggingDecoder {
        +init(modelFile, datFile, labelFile)
        +segmentTag(raw, poc_cands)
        +get_seg_result()
    }
    
    class Postprocesser {
        +adjustSeg(segmented)
        +adjustTag(tagged)
    }
    
    class TimeWord {
        +adjustSeg(segmented)
        +adjustTag(tagged)
    }
    
    class Punctuation {
        +adjustSeg(segmented)
        +adjustTag(tagged)
    }
    
    class Filter {
        +adjustSeg(segmented)
        +adjustTag(tagged)
    }
    
    class SoExtention {
        +seg(text)
    }
    
    thulac --> Preprocesser: uses
    thulac --> CBTaggingDecoder: uses for segmentation/tagging
    thulac --> Postprocesser: uses for dictionaries
    thulac --> TimeWord: uses for time expressions
    thulac --> Punctuation: uses for punctuation
    thulac --> Filter: uses if filt=True
    thulac --> SoExtention: uses for fast methods
```

**Title: Component Relationships in THULAC-Python**

Sources: [thulac/__init__.py:22-67](), [thulac/__init__.py:106-159]()

## 4. Data Flow Through the System

The following diagram illustrates how text data flows through the THULAC-Python system:

```mermaid
flowchart TD
    Input["Input Text"] --> Decode["Decode to UTF-8"]
    Decode --> LengthCheck{"Length > maxLength?"}
    LengthCheck -->|"Yes"| CutRaw["Split into chunks"]
    LengthCheck -->|"No"| CleanPreprocess["Preprocesser.clean()"]
    CutRaw --> CleanPreprocess
    
    CleanPreprocess --> T2SCheck{"useT2S?"}
    T2SCheck -->|"Yes"| T2S["Preprocesser.T2S()"]
    T2SCheck -->|"No"| SegCheck{"seg_only?"}
    T2S --> SegCheck
    
    SegCheck -->|"Yes"| CWSTag["CWS TaggingDecoder.segmentTag()"]
    SegCheck -->|"No"| POSTag["POS TaggingDecoder.segmentTag()"]
    
    CWSTag --> UserDictCWS{"userDict?"}
    UserDictCWS -->|"Yes"| AdjustSegUD["userDict.adjustSeg()"]
    UserDictCWS -->|"No"| FilterCWS{"use_filter?"}
    AdjustSegUD --> FilterCWS
    
    FilterCWS -->|"Yes"| AdjustSegFilter["myfilter.adjustSeg()"]
    FilterCWS -->|"No"| AdjustSegNS["nsDict.adjustSeg()"]
    AdjustSegFilter --> AdjustSegNS
    
    AdjustSegNS --> AdjustSegIdiom["idiomDict.adjustSeg()"]
    AdjustSegIdiom --> AdjustSegTime["timeword.adjustSeg()"]
    AdjustSegTime --> AdjustSegPunct["punctuation.adjustSeg()"]
    
    POSTag --> UserDictPOS{"userDict?"}
    UserDictPOS -->|"Yes"| AdjustTagUD["userDict.adjustTag()"]
    UserDictPOS -->|"No"| FilterPOS{"use_filter?"}
    AdjustTagUD --> FilterPOS
    
    FilterPOS -->|"Yes"| AdjustTagFilter["myfilter.adjustTag()"]
    FilterPOS -->|"No"| AdjustTagNS["nsDict.adjustTag()"]
    AdjustTagFilter --> AdjustTagNS
    
    AdjustTagNS --> AdjustTagIdiom["idiomDict.adjustTag()"]
    AdjustTagIdiom --> AdjustTagTime["timeword.adjustTag()"]
    AdjustTagTime --> AdjustTagPunct["punctuation.adjustTag()"]
    
    AdjustSegPunct --> FormatOutput["Format Output"]
    AdjustTagPunct --> FormatOutput
    
    FormatOutput --> Output["Return Result"]
```

**Title: Data Flow in THULAC-Python Text Processing Pipeline**

Sources: [thulac/__init__.py:112-158]()

## 5. Processing Modes

THULAC-Python provides two main processing modes controlled by the `seg_only` parameter:

1. **Segmentation Only** (`seg_only=True`): Only performs word segmentation
2. **Segmentation with POS Tagging** (`seg_only=False`): Performs both word segmentation and part-of-speech tagging

Additionally, it provides two performance options:

1. **Standard Processing** (`cut`, `cut_f`): Pure Python implementation
2. **Fast Processing** (`fast_cut`, `fast_cut_f`): Uses C++ extension for faster processing

```mermaid
graph TB
    subgraph "Processing Modes"
        A["Input Text"]
        
        A --> B["Standard Processing (cut)"]
        A --> C["Fast Processing (fast_cut)"]
        
        B --> D["Segmentation Only (seg_only=True)"]
        B --> E["Segmentation + POS Tagging (seg_only=False)"]
        
        C --> F["Fast Segmentation Only"]
        C --> G["Fast Segmentation + POS Tagging"]
        
        D --> H["Output (words only)"]
        E --> I["Output (words with POS tags)"]
        F --> H
        G --> I
    end
```

**Title: Processing Modes in THULAC-Python**

Sources: [thulac/__init__.py:106-110](), [thulac/__init__.py:186-206]()

## 6. Model Loading and Initialization

THULAC-Python uses pre-trained models stored in data files. The initialization process loads these models based on the configuration parameters:

```mermaid
flowchart TD
    Init["thulac.__init__()"] --> SetPrefix["__setPrefix()"]
    SetPrefix --> LoadPreproc["Load Preprocesser"]
    LoadPreproc --> LoadPostproc["Load Postprocessers"]
    
    LoadPostproc --> NSDict["Load NS Dictionary"]
    LoadPostproc --> IdiomDict["Load Idiom Dictionary"]
    LoadPostproc --> UserDict{"user_dict?"}
    
    UserDict -->|"Yes"| LoadUserDict["Load User Dictionary"]
    UserDict -->|"No"| LoadTimeword["Load TimeWord"]
    LoadUserDict --> LoadTimeword
    
    LoadTimeword --> LoadPunct["Load Punctuation"]
    LoadPunct --> FilterCheck{"filt?"}
    
    FilterCheck -->|"Yes"| LoadFilter["Load Filter"]
    FilterCheck -->|"No"| SegCheck{"seg_only?"}
    LoadFilter --> SegCheck
    
    SegCheck -->|"Yes"| LoadCWS["Load CWS Model"]
    SegCheck -->|"No"| LoadPOS["Load POS Model"]
```

**Title: Model Loading and Initialization Process**

Sources: [thulac/__init__.py:24-67]()

## 7. C++ Extension Integration

For performance-critical applications, THULAC-Python provides integration with a C++ extension through the `SoExtention` class. This allows for much faster processing (up to 5 times faster than the pure Python implementation).

The C++ extension is used by the `fast_cut` and `fast_cut_f` methods. When these methods are called, the system:

1. Initializes the C++ extension if not already done
2. Calls the C++ segmentation function
3. Processes the results to match the expected format

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Thulac as "thulac class"
    participant So as "SoExtention"
    participant Cpp as "libthulac.so"
    
    User->>Thulac: fast_cut(text)
    Thulac->>Thulac: __cutWithOutMethod(text, __fast_cutline)
    Thulac->>Thulac: __fast_cutline(text)
    
    alt SoExtention not initialized
        Thulac->>Thulac: __SoInit()
        Thulac->>So: Create SoExtention instance
        So->>Cpp: Load C++ library
    end
    
    Thulac->>So: seg(text)
    So->>Cpp: Call C++ segmentation
    Cpp-->>So: Return segmented text
    So-->>Thulac: Return segmented text
    
    Thulac->>Thulac: Format result
    Thulac-->>User: Return formatted result
```

**Title: C++ Extension Integration Flow**

Sources: [thulac/__init__.py:109-110](), [thulac/__init__.py:162-174](), [thulac/__init__.py:197-206]()

## 8. Performance Considerations

THULAC-Python is designed with performance in mind, providing several options for optimizing processing speed:

1. **Fast Methods**: Using `fast_cut` and `fast_cut_f` with the C++ extension can significantly increase processing speed (up to 5x faster)
2. **Segmentation Only**: Using `seg_only=True` disables POS tagging, making processing faster when only word segmentation is needed
3. **Filtering**: Enabling `filt=True` adds overhead but can improve output quality
4. **Multiprocessing**: The `multiprocessing_cut_f` method utilizes multiple CPU cores for parallel processing of large files

For extremely large documents, THULAC-Python automatically splits the text into manageable chunks using the `__cutRaw` method before processing.

Sources: [thulac/__init__.py:208-227](), [thulac/__init__.py:229-245]()

## 9. Conclusion

The THULAC-Python system architecture is designed for flexibility, allowing users to configure the processing pipeline according to their needs. The modular design makes it easy to understand and maintain the codebase, while the C++ extension provides performance optimization for demanding applications.

Key architectural aspects include:

1. A clear pipeline structure from preprocessing to postprocessing
2. Modular components that can be enabled or disabled through parameters
3. Support for both pure Python and C++-accelerated processing
4. Customization through user dictionaries and filtering options

For more detailed information about specific components, see [Core Components](#2.1), and for details on the data flow, see [Data Flow](#2.2).

Sources: [thulac/__init__.py:22-67](), [README.md:17-23]()

---

