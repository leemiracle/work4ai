<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THULAC-Python · page 3 Text Processing Pipeline · fetched 2026-11-19 -->

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thulac/__init__.py](thulac/__init__.py)

</details>



This document provides a detailed overview of the text processing pipeline in THULAC-Python, explaining how raw Chinese text is transformed through various processing stages to produce segmented and optionally part-of-speech (POS) tagged output. For information about the system architecture as a whole, see [System Architecture](#2), and for details on specific components, refer to [Core Components](#2.1).

## Pipeline Overview

The THULAC-Python text processing pipeline consists of three main stages:

1. **Preprocessing**: Cleaning input text, handling spaces, and optionally converting traditional Chinese characters to simplified
2. **Segmentation and Tagging**: Dividing text into words and optionally assigning POS tags
3. **Postprocessing**: Applying dictionaries, handling special cases (time words, punctuation), and optional filtering

```mermaid
flowchart TD
    A["Raw Chinese Text"] --> B["Preprocessing"]
    B --> C["Segmentation/Tagging"]
    C --> D["Postprocessing"]
    D --> E["Final Output"]
    
    subgraph "Preprocessing"
        F["Space Handling"] --> G["Text Cleaning"]
        G --> H["T2S Conversion (Optional)"]
    end
    
    subgraph "Segmentation/Tagging"
        I["Character-Based Segmentation"] --> J["POS Tagging (Optional)"]
    end
    
    subgraph "Postprocessing"
        K["Dictionary-Based Adjustment"] --> L["Special Case Handling"]
        L --> M["Filtering (Optional)"]
    end
```

Sources: [thulac/__init__.py:106-158](), [README.md:43-57]()

## Pipeline Entry Point

The entry point for the text processing pipeline is the `cut` method of the `thulac` class. This method handles the overall flow of text through the pipeline, while delegation to specialized components occurs for specific tasks.

```mermaid
classDiagram
    class "thulac" {
        +cut(text, text_format)
        +__cutline(raw_text)
        -__preprocesserpreprocesser: Preprocesser
        -__tagging_decoder: CBTaggingDecoder
        -__cws_tagging_decoder: CBTaggingDecoder
        -__nsDict: Postprocesser
        -__idiomDict: Postprocesser
        -__userDict: Postprocesser
        -__timeword: TimeWord
        -__punctuation: Punctuation
        -__myfilter: Filter
    }
    
    "thulac" --> "Preprocesser": uses
    "thulac" --> "CBTaggingDecoder": uses
    "thulac" --> "Postprocesser": uses
    "thulac" --> "TimeWord": uses
    "thulac" --> "Punctuation": uses
    "thulac" --> "Filter": uses
```

Sources: [thulac/__init__.py:22-108]()

## Preprocessing Stage

The preprocessing stage prepares raw text for segmentation and tagging. It handles three main tasks:

1. **Space Handling**: Optionally removing spaces from input text (controlled by `rm_space` parameter)
2. **Text Cleaning**: Normalizing text and preparing it for processing
3. **Traditional to Simplified Conversion**: Optionally converting traditional Chinese characters to simplified ones (controlled by `T2S` parameter)

The preprocessing is primarily implemented in the `Preprocesser` class, which is instantiated as `__preprocesserpreprocesser` in the `thulac` class.

```mermaid
sequenceDiagram
    participant "thulac.__cutline" as cutline
    participant "Preprocesser" as preprocesser
    
    cutline->>preprocesser: clean(raw_text)
    preprocesser-->>cutline: cleaned_text, poc_cands
    
    alt T2S enabled
        cutline->>preprocesser: T2S(cleaned_text)
        preprocesser-->>cutline: simplified_text
    end
```

The preprocessing occurs in the `__cutline` method of the `thulac` class:

```python
if(self.__useT2S):
    traw, __poc_cands = self.__preprocesserpreprocesser.clean(oiraw)
    raw = self.__preprocesserpreprocesser.T2S(traw)
else:
    raw, __poc_cands = self.__preprocesserpreprocesser.clean(oiraw)
```

Sources: [thulac/__init__.py:112-127]()

## Segmentation and Tagging Stage

This stage represents the core processing of the pipeline, where text is divided into words (segmentation) and optionally assigned part-of-speech tags.

### Mode Selection

The pipeline operates in one of two modes:
- **Segmentation Only** (`seg_only=True`): Text is only divided into words without POS tagging
- **Segmentation and Tagging** (`seg_only=False`): Text is segmented and each word is assigned a POS tag

### Implementation

The implementation uses character-based tagging decoders:
- `__cws_tagging_decoder`: Used for segmentation-only mode
- `__tagging_decoder`: Used for segmentation and tagging mode

Both decoders are instances of the `CBTaggingDecoder` class but are initialized with different models and parameters.

```mermaid
flowchart TD
    A["Raw Cleaned Text"] --> B{"seg_only?"}
    
    B -->|"Yes"| C["__cws_tagging_decoder.segmentTag()"]
    B -->|"No"| D["__tagging_decoder.segmentTag()"]
    
    C --> E["Word Segmentation"]
    D --> F["Segmentation + POS Tagging"]
    
    E --> G["Postprocessing"]
    F --> G
```

The model initialization occurs in the `thulac` constructor:

```python
if(self.__seg_only):
    self.__cws_tagging_decoder = CBTaggingDecoder()
    self.__cws_tagging_decoder.init((self.__prefix+"cws_model.bin"), (self.__prefix+"cws_dat.bin"),(self.__prefix+"cws_label.txt"))
    # ...
else:
    self.__tagging_decoder = CBTaggingDecoder()
    self.__tagging_decoder.init((self.__prefix+"model_c_model.bin"),(self.__prefix+"model_c_dat.bin"),(self.__prefix+"model_c_label.txt"))
    # ...
```

Sources: [thulac/__init__.py:55-66](), [thulac/__init__.py:130-146]()

## Postprocessing Stage

The postprocessing stage refines the segmentation and tagging results using dictionaries, special case handlers, and optional filtering. This stage ensures that the final output conforms to expected formats and handles linguistic phenomena that the statistical model might not capture adequately.

### Dictionary-Based Adjustments

Dictionary-based adjustments are handled by the `Postprocesser` class. There are several dictionaries used:

1. **User Dictionary** (`__userDict`): Custom user-provided dictionary (optional)
2. **Named Entity Dictionary** (`__nsDict`): Dictionary for names of people, places, and organizations
3. **Idiom Dictionary** (`__idiomDict`): Dictionary for Chinese idioms

### Special Case Handlers

Two special case handlers are implemented:

1. **Time Word Handler** (`__timeword`): Handles time expressions
2. **Punctuation Handler** (`__punctuation`): Handles punctuation marks

### Optional Filtering

If enabled (`filt=True`), the `Filter` class (`__myfilter`) is used to remove words considered meaningless or redundant.

```mermaid
flowchart TD
    A["Segmentation/Tagging Result"] --> B{"seg_only?"}
    
    B -->|"Yes"| C["Adjust Segmentation"]
    B -->|"No"| D["Adjust Tags"]
    
    subgraph "Segmentation Adjustment"
        C --> E["User Dictionary (if provided)"]
        E --> F["Filter (if enabled)"]
        F --> G["Named Entity Dictionary"]
        G --> H["Idiom Dictionary"]
        H --> I["Time Word Handler"]
        I --> J["Punctuation Handler"]
    end
    
    subgraph "Tag Adjustment"
        D --> K["User Dictionary (if provided)"]
        K --> L["Filter (if enabled)"]
        L --> M["Named Entity Dictionary"]
        M --> N["Idiom Dictionary"]
        N --> O["Time Word Handler"]
        O --> P["Punctuation Handler"]
    end
```

The postprocessing code in `__cutline` follows this sequence of adjustments:

```python
if(self.__seg_only):
    # ...
    if(self.__userDict is not None):
        self.__userDict.adjustSeg(segged)
    if(self.__use_filter):
        self.__myfilter.adjustSeg(segged)
    self.__nsDict.adjustSeg(segged)
    self.__idiomDict.adjustSeg(segged)
    self.__timeword.adjustSeg(segged)
    self.__punctuation.adjustSeg(segged)
    # ...
else:
    # ...
    if(self.__userDict is not None):
        self.__userDict.adjustTag(tagged)
    if(self.__use_filter):
        self.__myfilter.adjustTag(tagged)
    self.__nsDict.adjustTag(tagged)
    self.__idiomDict.adjustTag(tagged)
    self.__timeword.adjustTag(tagged)
    self.__punctuation.adjustTag(tagged)
    # ...
```

Sources: [thulac/__init__.py:133-154]()

## Pipeline Configuration

The THULAC-Python pipeline can be configured with various parameters to customize its behavior. These parameters are passed to the `thulac` constructor.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `user_dict` | None | Path to a user dictionary file |
| `model_path` | None | Path to model directory (default: `thulac/models/`) |
| `T2S` | False | Whether to convert traditional Chinese to simplified |
| `seg_only` | False | Whether to perform segmentation only (no POS tagging) |
| `filt` | False | Whether to filter out meaningless words |
| `deli` | '_' | Delimiter between word and POS tag in output |
| `rm_space` | False | Whether to remove spaces from input text |
| `max_length` | 50000 | Maximum length of text to process at once |

Sources: [thulac/__init__.py:24-36](), [README.md:60-70]()

## Text Processing Data Flow

The following diagram illustrates the detailed data flow through the text processing pipeline, showing how text is transformed at each stage:

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["Split into Lines"]
    B --> C["Process Each Line"]
    
    subgraph "Line Processing"
        C --> D["Check Length"]
        D -->|"< max_length"| E["Process Directly"]
        D -->|"> max_length"| F["Split into Chunks"]
        F --> G["Process Each Chunk"]
        
        E --> H["Preprocessing"]
        G --> H
        
        H --> I{"T2S?"}
        I -->|"Yes"| J["Convert to Simplified"]
        I -->|"No"| K["Skip Conversion"]
        
        J --> L{"seg_only?"}
        K --> L
        
        L -->|"Yes"| M["Segmentation Only"]
        L -->|"No"| N["Segmentation + Tagging"]
        
        M --> O["Postprocessing"]
        N --> O
        
        O --> P["Format Result"]
    end
    
    C --> Q["Combine Results"]
    Q --> R["Final Output"]
```

Sources: [thulac/__init__.py:79-158](), [thulac/__init__.py:208-227]()

## Performance Optimizations

The THULAC-Python pipeline includes several optimizations to improve performance:

### Fast Mode

A faster processing mode is available through the `fast_cut` method, which uses a C++ extension (`libthulac.so`) for improved performance. This is implemented in `SoExtention` class.

```mermaid
flowchart LR
    A["Python Code"] --> B["fast_cut()"]
    B --> C["__fast_cutline()"]
    C --> D["SoExtention.seg()"]
    D --> E["libthulac.so C++ Library"]
    E --> F["Fast Processing Result"]
```

Sources: [thulac/__init__.py:109-174](), [README.md:92-98]()

### Multiprocessing

For processing large files, the `multiprocessing_cut_f` method provides parallel processing capabilities, distributing the workload across multiple CPU cores.

Sources: [thulac/__init__.py:229-246]()

## Integration with Other Components

The text processing pipeline integrates with several core components of the THULAC-Python system:

1. **Character-Based Model**: Provides statistical models for segmentation and tagging
2. **Double Array Trie**: Used for efficient dictionary lookup in postprocessing
3. **N-gram Features**: Used to extract features for the statistical model

```mermaid
classDiagram
    class "CBTaggingDecoder" {
        +segmentTag(raw, graph)
        +get_seg_result()
    }
    
    class "CBModel" {
        +tagOptimum()
        +allowedLabelLookup()
    }
    
    class "CBNGramFeature" {
        +putValues()
        +featureLookup()
    }
    
    class "Dat" {
        +match_any()
        +get_value()
    }
    
    "CBTaggingDecoder" --> "CBModel": uses
    "CBTaggingDecoder" --> "CBNGramFeature": uses
    "CBModel" --> "Dat": uses
    "Postprocesser" --> "Dat": uses
```

Sources: [thulac/__init__.py:1-13](), [README.md:152-156]()

---

