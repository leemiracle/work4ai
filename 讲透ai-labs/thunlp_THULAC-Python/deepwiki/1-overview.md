<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THULAC-Python · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thulac/__init__.py](thulac/__init__.py)

</details>



THULAC-Python is a lexical analysis toolkit for Chinese text, developed by the Natural Language Processing and Social Humanities Computing Laboratory at Tsinghua University. It provides efficient Chinese word segmentation and part-of-speech tagging functionalities, allowing developers to process Chinese text for various natural language processing tasks.

This document provides a comprehensive overview of THULAC-Python, explaining its architecture, components, and usage. For specific installation and quick start information, see [Installation and Quick Start](#1.1), and for complete API details, see [API Reference](#1.2).

## Purpose and Capabilities

THULAC-Python offers the following key capabilities:

- **Word Segmentation**: Separates Chinese text into individual words (as Chinese writing doesn't use spaces between words)
- **Part-of-Speech (POS) Tagging**: Assigns grammatical tags to each word (e.g., noun, verb, adjective)
- **Traditional to Simplified Chinese Conversion**: Optional preprocessing to handle both character sets
- **Custom Dictionary Support**: Allows users to define domain-specific terminology
- **Filtering**: Removes words without significant meaning

The system achieves high accuracy with F1 scores of 97.3% for word segmentation and 92.9% for POS tagging on the Chinese Treebank (CTB5) benchmark. Processing speed is approximately 300KB/s (~150,000 characters/second) when performing both segmentation and tagging, and up to 1.3MB/s for segmentation only.

Sources: [README.md:18-23]()

## System Architecture

The THULAC-Python system follows a pipeline architecture that processes text through several sequential stages.

```mermaid
graph TD
    subgraph "THULAC Core System"
        THULACClass["thulac Class"] --> Preprocesser
        THULACClass --> |"seg_only=True"| CWS["Character-Based Segmentation"]
        THULACClass --> |"seg_only=False"| POS["Segmentation + POS Tagging"]
        THULACClass --> Postprocesser
        THULACClass --> |"filt=True"| Filter
    end
    
    Preprocesser --> |"Clean Text"| T2S{"T2S?"}
    T2S -->|"Yes"| Convert["Convert Traditional to Simplified"]
    T2S -->|"No"| Skip["Skip Conversion"]
    
    CWS --> |"Segmented Text"| Postprocesser
    POS --> |"Tagged Text"| Postprocesser
    
    Postprocesser --> |"Apply Dictionaries"| UserDict["User Dictionary"]
    Postprocesser --> |"Adjust Output"| SpecialCases["Special Case Handlers"]
    
    SpecialCases --> TimeWord
    SpecialCases --> Punctuation
    
    subgraph "Implementation Components"
        CWS --> CBTagging["CBTaggingDecoder"]
        POS --> CBTagging
        CBTagging --> CBModel
        CBTagging --> CBNGramFeature
    end
    
    subgraph "Fast Processing Option"
        THULACClass --> |"fast methods"| SoExtention
        SoExtention --> |"libthulac.so"| CppLibrary["C++ Library"]
    end
```

The architecture consists of these key components:

1. **thulac Class**: The main class that orchestrates the entire process ([thulac/__init__.py:23-246]())
2. **Preprocesser**: Handles text normalization and character set conversion
3. **CBTaggingDecoder**: Core engine for segmentation and tagging, using character-based models
4. **Postprocesser**: Applies dictionaries and refines segmentation results
5. **Special Case Handlers**: Processes specific types of text (time expressions, punctuation)
6. **Filter**: Optionally removes words without significant meaning
7. **SoExtention**: Interface to C++ acceleration library for improved performance

Sources: [thulac/__init__.py:22-67](), [README.md:40-46]()

## Text Processing Pipeline

The text processing pipeline shows how input text is transformed at each stage:

```mermaid
flowchart TD
    subgraph "Core Processing Pipeline"
        Input["Raw Input Text"] --> Cleaning["Text Cleaning (Preprocesser)"]
        Cleaning --> ConditionalT2S{"T2S Enabled?"}
        ConditionalT2S -->|"Yes"| T2SConversion["Traditional to Simplified Conversion"]
        ConditionalT2S -->|"No"| SkipT2S["Skip Conversion"]
        
        T2SConversion --> ProcessingMode{"seg_only?"}
        SkipT2S --> ProcessingMode
        
        ProcessingMode -->|"Yes"| Segmentation["Word Segmentation (CBTaggingDecoder)"]
        ProcessingMode -->|"No"| SegAndTag["Segmentation + POS Tagging (CBTaggingDecoder)"]
        
        Segmentation --> DictionaryProcessing["Dictionary Processing (Postprocesser)"]
        SegAndTag --> DictionaryProcessing
        
        DictionaryProcessing --> ConditionalFilter{"Filter Enabled?"}
        ConditionalFilter -->|"Yes"| FilterProcess["Apply Filter"]
        ConditionalFilter -->|"No"| SkipFilter["Skip Filtering"]
        
        FilterProcess --> SpecialCaseHandling["Special Case Handling"]
        SkipFilter --> SpecialCaseHandling
        
        SpecialCaseHandling --> TimeWordProcess["Time Word Processing"]
        TimeWordProcess --> PunctuationProcess["Punctuation Processing"]
        
        PunctuationProcess --> Output["Processed Output"]
    end
```

This pipeline represents the flow of text through the `__cutline` method in the `thulac` class ([thulac/__init__.py:112-158]()).

Sources: [thulac/__init__.py:112-158]()

## Key Components

### thulac Class

The `thulac` class is the primary interface for users. It initializes the necessary models and provides methods for text processing:

```mermaid
classDiagram
    class thulac {
        __init__(user_dict, model_path, T2S, seg_only, filt, max_length, deli, rm_space)
        cut(text, text_format)
        fast_cut(text, text_format)
        cut_f(input_file, output_file)
        fast_cut_f(input_file, output_file)
        run()
    }
```

Key configuration parameters:
- `user_dict`: Path to user dictionary file
- `model_path`: Path to model files
- `T2S`: Enable traditional to simplified Chinese conversion
- `seg_only`: Perform only word segmentation without POS tagging
- `filt`: Enable filtering of words without significant meaning
- `deli`: Delimiter between word and POS tag
- `rm_space`: Remove spaces from input text before processing

Sources: [thulac/__init__.py:23-67](), [README.md:60-70]()

### Preprocesser

The `Preprocesser` component handles text normalization and character conversion:

- Cleans input text to standardize it for processing
- Optionally converts traditional Chinese characters to simplified Chinese
- Removes unwanted characters and handles spaces according to settings

Sources: [thulac/__init__.py:41-42]()

### CBTaggingDecoder

The `CBTaggingDecoder` is the core component that performs word segmentation and/or POS tagging:

- Uses character-based tagging models for accurate Chinese text analysis
- Applies N-gram features and statistical models for decision making
- Can be configured for segmentation-only or combined segmentation and tagging

Sources: [thulac/__init__.py:3-4](), [thulac/__init__.py:56-66]()

### Postprocessers

Several postprocessing components refine the segmentation and tagging results:

- `Postprocesser` for applying dictionaries
- `TimeWord` for handling time expressions
- `Punctuation` for processing punctuation marks
- User dictionary integration for domain-specific terminology

Sources: [thulac/__init__.py:43-48](), [thulac/__init__.py:133-154]()

### SoExtention

The `SoExtention` provides accelerated processing using C++ libraries:

- Offers `fast_cut` and `fast_cut_f` methods for higher performance
- Requires the libthulac.so C++ library to be available
- Follows the same interface as the standard Python methods

Sources: [thulac/__init__.py:109-110](), [thulac/__init__.py:162-175](), [README.md:92-98]()

## Usage Interfaces

THULAC-Python provides multiple interfaces for different use cases:

```mermaid
graph TD
    subgraph "THULAC-Python Interfaces"
        A["Python API"] --> |"String Processing"| A1["thulac.cut()"]
        A --> |"Fast Processing"| A2["thulac.fast_cut()"]
        A --> |"File Processing"| A3["thulac.cut_f()"]
        A --> |"Fast File Processing"| A4["thulac.fast_cut_f()"]
        A --> |"Interactive Mode"| A5["thulac.run()"]
        
        B["Command Line Interface"] --> |"File Processing"| B1["python -m thulac input.txt output.txt"]
        
        C["Multiprocessing API"] --> C1["thulac.multiprocessing_cut_f()"]
    end
```

The system also supports various output formats:

- Text output with space-separated words (optionally with POS tags)
- List of word-tag pairs for programmatic processing
- File output for batch processing

Sources: [thulac/__init__.py:106-110](), [thulac/__init__.py:186-206](), [README.md:40-98]()

## Performance Characteristics

THULAC-Python offers different performance profiles depending on the processing mode:

| Processing Mode | Speed | Description |
|-----------------|-------|-------------|
| Segmentation + POS Tagging | ~300KB/s | Full linguistic analysis with word boundaries and part-of-speech |
| Segmentation Only | ~1.3MB/s | Faster processing that only identifies word boundaries |
| Fast Mode (C++ accelerated) | Significantly faster | Requires libthulac.so C++ extension |
| Multiprocessing Mode | Scales with CPU cores | Parallel processing for large files |

Performance comparisons with other Chinese segmentation tools show that THULAC-Python offers a good balance of accuracy and speed:

| Tool | Precision (MSR) | Recall (MSR) | Speed on 51MB text |
|------|----------------|--------------|-------------------|
| THULAC | 0.877 | 0.899 | 1221.05KB/s |
| LTP-3.2.0 | 0.867 | 0.896 | 149.80KB/s |
| ICTCLAS(2015) | 0.869 | 0.914 | 490.59KB/s |
| jieba | 0.814 | 0.809 | 2314.89KB/s |

Sources: [README.md:105-139]()

## Available Models

THULAC-Python includes several pre-trained models:

1. **Model_1**: Simple segmentation model trained on People's Daily corpus
2. **Model_2**: Combined segmentation and POS tagging model trained on People's Daily corpus
3. **Model_3**: Advanced model trained on multiple sources (available upon request)

The models are loaded from the `models/` directory or from a custom path specified during initialization.

Sources: [README.md:152-157](), [thulac/__init__.py:75-77]()

## POS Tag Set

THULAC-Python uses a comprehensive set of part-of-speech tags for Chinese linguistic analysis:

| Category | Tags |
|----------|------|
| Nouns | n (common noun), np (person name), ns (location name), ni (organization name), nz (other proper noun) |
| Numbers and Measures | m (number), q (measure word), mq (number-measure compound), t (time word), f (direction word), s (location word) |
| Verbs and Modifiers | v (verb), a (adjective), d (adverb), h (prefix), k (suffix) |
| Function Words | i (idiom), j (abbreviation), r (pronoun), c (conjunction), p (preposition), u (auxiliary), y (modal particle) |
| Other | e (interjection), o (onomatopoeia), g (morpheme), w (punctuation), x (other) |

Sources: [README.md:144-149]()

---

