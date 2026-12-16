# Page: Overview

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

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document provides instructions for installing THULAC-Python and demonstrates its basic usage patterns. THULAC (THU Lexical Analyzer for Chinese) is a Chinese text processing system developed by Tsinghua University's Natural Language Processing Lab that provides word segmentation and part-of-speech tagging capabilities. For a general overview of THULAC, see [Overview](#1).

## Installation Options

THULAC-Python can be installed through two main methods: via pip (recommended) or directly from GitHub.

```mermaid
flowchart TD
    A["THULAC-Python Installation"] --> B["Method 1: Pip Installation"]
    A --> C["Method 2: GitHub Installation"]
    
    B --> B1["Models included automatically"]
    B --> B2["Single command installation"]
    
    C --> C1["Requires separate model download"]
    C --> C2["Manual placement in Python path"]
    
    subgraph "Method 1 (Recommended)"
        B1
        B2
    end
    
    subgraph "Method 2"
        C1
        C2
    end
```

### Method 1: Pip Installation (Recommended)

Using pip is the simplest installation method as it automatically includes the necessary model files:

```
sudo pip install thulac
```

### Method 2: GitHub Installation

1. Clone or download the repository from https://github.com/thunlp/THULAC-Python
2. Place the `thulac` directory in your Python path
3. Download model files from the [THULAC website](http://thulac.thunlp.org/message_v1_1)
4. Place the model files in the `thulac` directory

Sources: [README.md:23-37]()

## Quick Start Guide

### Basic Usage

THULAC-Python provides a simple interface that allows you to analyze Chinese text with minimal code:

```mermaid
flowchart LR
    A["Initialize thulac object"] --> B["Configure parameters"]
    B --> C["Process text"]
    C --> D["Access segmentation results"]
    
    subgraph "Key Methods"
        C1["cut() - Process a single sentence"]
        C2["cut_f() - Process an entire file"]
        C3["run() - Interactive mode"]
    end
    
    C --> C1
    C --> C2
    C --> C3
```

#### Segmentation with POS Tagging (Default Mode)

```python
import thulac

thu1 = thulac.thulac()  # Initialize with default settings
result = thu1.cut("我爱北京天安门", text=True)  # Process a sentence
print(result)  # Output: 我_r 爱_v 北京_ns 天安门_ns
```

Sources: [README.md:44-51]()

#### Segmentation Only Mode

```python
import thulac

thu1 = thulac.thulac(seg_only=True)  # Initialize for segmentation only
thu1.cut_f("input.txt", "output.txt")  # Process a file
```

Sources: [README.md:53-57]()

### Initialization Parameters

The `thulac.thulac()` constructor accepts several parameters to customize processing:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `user_dict` | `None` | Path to user dictionary file with each word on a new line (UTF-8 encoded) |
| `model_path` | `"models/"` | Directory containing model files |
| `T2S` | `False` | Convert Traditional Chinese to Simplified Chinese |
| `seg_only` | `False` | Perform segmentation only (no POS tagging) |
| `filt` | `False` | Filter out meaningless words (like "可以") |
| `deli` | `"_"` | Delimiter between word and POS tag |
| `rm_space` | `False` | Remove spaces from original text before processing |

Sources: [README.md:61-71]()

### Processing Methods

THULAC provides multiple ways to process text:

1. **Processing a Single Sentence**:
   ```python
   result = thu1.cut("我爱北京天安门", text=False)
   ```
   - When `text=False` (default): Returns a list of `[word, tag]` pairs
   - When `text=True`: Returns a space-separated string format

2. **Processing a File**:
   ```python
   thu1.cut_f("input.txt", "output.txt")
   ```
   - Reads from `input.txt` and writes results to `output.txt`

3. **Interactive Mode**:
   ```python
   thu1.run()
   ```
   - Starts an interactive console session where you input text and see results

Sources: [README.md:73-81]()

### Command Line Interface

If you've installed THULAC via pip, you can use it from the command line:

```
python -m thulac input.txt output.txt
```

For segmentation-only mode:
```
python -m thulac input.txt output.txt seg_only
```

Sources: [README.md:83-90]()

## Performance Optimization with Fast Interface

THULAC provides a performance-optimized interface that uses a C++ extension for faster processing:

```mermaid
flowchart TD
    A["THULAC Processing"] --> B["Standard Processing"]
    A --> C["Fast Processing (C++ Extension)"]
    
    B --> B1["cut() - Standard sentence processing"]
    B --> B2["cut_f() - Standard file processing"]
    
    C --> C1["fast_cut() - Accelerated sentence processing"]
    C --> C2["fast_cut_f() - Accelerated file processing"]
    
    subgraph "Speed Comparison"
        D["Standard: ~300KB/s (with POS tagging)"]
        E["Fast: Much higher throughput"]
    end
```

### Setup for Fast Interface

1. Download the C++ extension from: https://github.com/thunlp/THULAC.so
2. Compile the extension to produce `libthulac.so`
3. Place `libthulac.so` in the same directory as the `models` folder

### Using Fast Interface

Replace standard methods with their fast counterparts:
- Use `fast_cut()` instead of `cut()`
- Use `fast_cut_f()` instead of `cut_f()`

The parameters and return values remain the same as the standard methods.

Sources: [README.md:92-98]()

## Models Information

THULAC comes with two models by default:

1. **Model_1**: A basic segmentation-only model trained on People's Daily corpus
2. **Model_2**: A joint segmentation and POS tagging model trained on People's Daily corpus

An advanced model (Model_3) is available by request for research purposes, offering improved accuracy through multi-source training.

Sources: [README.md:152-157]()

## System Requirements and Compatibility

- Compatible with both Python 2.x and Python 3.x
- Currently only processes UTF-8 encoded Chinese text
- Available for Windows, Linux, and macOS

Sources: [README.md:25](), [setup.py:13-23](), [tox.ini:1-6]()

## Output Format

When using POS tagging, the output format is:
```
word1_tag1 word2_tag2 word3_tag3 ...
```

The delimiter between words and tags can be customized using the `deli` parameter.

A complete list of POS tags and their meanings is available in the THULAC documentation. Some common tags include:
- n: noun
- v: verb
- a: adjective
- np: person name
- ns: location name
- t: time word

Sources: [README.md:142-150]()

## Additional Information

For more details on the API, see [API Reference](#1.2).
For information on system architecture and components, see [System Architecture](#2).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thulac/__init__.py](thulac/__init__.py)
- [thulac/__main__.py](thulac/__main__.py)

</details>



This document provides detailed information about the THULAC-Python API, which enables Chinese word segmentation and part-of-speech (POS) tagging functionalities. The API is designed for both simple usage and advanced customization through various parameters.

For installation instructions, please refer to [Installation and Quick Start](#1.1).

## THULAC Class Constructor

The main class in THULAC-Python is `thulac.thulac`, which serves as the primary interface for all functionality:

```python
thu = thulac.thulac(user_dict=None, model_path=None, T2S=False, 
                   seg_only=False, filt=False, deli='_', rm_space=False)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `user_dict` | str | None | Path to a user dictionary file. Words in this dictionary will be tagged with 'uw'. |
| `model_path` | str | None | Directory containing model files. Defaults to 'models/' in the package directory. |
| `T2S` | bool | False | Whether to convert Traditional Chinese to Simplified Chinese before processing. |
| `seg_only` | bool | False | If True, performs word segmentation only. If False, also includes POS tagging. |
| `filt` | bool | False | Whether to filter out meaningless words (e.g., "可以"). |
| `deli` | str | '_' | Delimiter between words and their POS tags in the output. |
| `rm_space` | bool | False | Whether to remove spaces from the input text before processing. |

Sources: [thulac/__init__.py:24-37](), [README.md:60-70]()

## Text Processing Methods

### cut

Segments Chinese text and optionally performs POS tagging.

```python
result = thu.cut(text, text=False)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | - | The Chinese text to process. |
| `text` (return format) | bool | False | Controls the return format (string or list). |

#### Returns

- If `text=True`: A space-separated string of words (with POS tags if enabled).
- If `text=False`: A list where each element is `[word, tag]` in segmentation-only mode or `[word, _, tag]` in POS tagging mode.

#### Example

```python
import thulac

# Initialize with default settings
thu = thulac.thulac()

# Get result as a string
result = thu.cut("我爱北京天安门", text=True)
print(result)  # Output: "我_r 爱_v 北京_ns 天安门_ns"
```

Sources: [thulac/__init__.py:106-107](), [thulac/__init__.py:112-158]()

### fast_cut

A faster version of `cut` that uses a C++ extension.

```python
result = thu.fast_cut(text, text=False)
```

This method has the same parameters and return values as `cut`, but performs faster by utilizing the C++ extension. To use this method, you need to have the `libthulac.so` file in the models directory.

Sources: [thulac/__init__.py:109-110](), [thulac/__init__.py:168-174](), [README.md:92-98]()

## File Processing Methods

### cut_f

Processes a text file and writes the result to another file.

```python
thu.cut_f(input_file, output_file)
```

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_file` | str | Path to the input file containing the text to be processed. |
| `output_file` | str | Path to the output file where the result will be written. |

Sources: [thulac/__init__.py:186-195](), [README.md:79-81]()

### fast_cut_f

A faster version of `cut_f` that uses a C++ extension.

```python
thu.fast_cut_f(input_file, output_file)
```

This method has the same parameters as `cut_f` but uses the C++ extension for better performance.

Sources: [thulac/__init__.py:197-206](), [README.md:92-98]()

### multiprocessing_cut_f

Processes a text file using multiple CPU cores for improved performance.

```python
thu.multiprocessing_cut_f(input_file, output_file, core=0)
```

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_file` | str | - | Path to the input file. |
| `output_file` | str | - | Path to the output file. |
| `core` | int | 0 | Number of CPU cores to use. If 0, all available cores will be used. |

Sources: [thulac/__init__.py:229-245]()

## Interactive Mode

### run

Starts an interactive session for text processing via the command line.

```python
thu.run()
```

This method reads input text from the console, processes it, and prints the results until an empty line is entered.

Sources: [thulac/__init__.py:177-184](), [README.md:82]()

## Command Line Interface

THULAC can also be used directly from the command line:

```
python -m thulac input.txt output.txt [seg_only]
```

The optional `seg_only` parameter enables word segmentation without POS tagging.

Sources: [thulac/__main__.py:1-9](), [README.md:83-91]()

## API Structure

### THULAC Class Diagram

```mermaid
classDiagram
    class thulac {
        +__init__(user_dict, model_path, T2S, seg_only, filt, deli, rm_space)
        +cut(text, text) : str or list
        +fast_cut(text, text) : str or list
        +cut_f(input_file, output_file) : None
        +fast_cut_f(input_file, output_file) : None
        +multiprocessing_cut_f(input_file, output_file, core) : None
        +run() : None
    }
```

Sources: [thulac/__init__.py:23-28]()

### Text Processing Pipeline

```mermaid
flowchart TD
    A["Input Text"] --> B["thulac.__cutline()"]
    B --> C{"rmSpace?"}
    C -->|"Yes"| D["Remove Spaces"]
    C -->|"No"| E["Keep Spaces"]
    D --> F["Preprocesser.clean()"]
    E --> F
    F --> G{"T2S?"}
    G -->|"Yes"| H["Preprocesser.T2S()"]
    G -->|"No"| I["Skip T2S"]
    H --> J{"seg_only?"}
    I --> J
    J -->|"Yes"| K["CBTaggingDecoder.segmentTag() - CWS Model"]
    J -->|"No"| L["CBTaggingDecoder.segmentTag() - POS Model"]
    K --> M["Apply Postprocessers"]
    L --> M
    M --> N["Apply UserDict"]
    N --> O{"filt?"}
    O -->|"Yes"| P["Apply Filter"]
    O -->|"No"| Q["Skip Filter"]
    P --> R["TimeWord/Punctuation Processing"]
    Q --> R
    R --> S["Format Output"]
```

Sources: [thulac/__init__.py:112-158]()

### Component Interactions

```mermaid
flowchart TD
    A["thulac.thulac Class"] --> B["Preprocesser"]
    A --> C["CBTaggingDecoder"]
    A --> D["Postprocesser"]
    A --> E["Filter"]
    A --> F["TimeWord"]
    A --> G["Punctuation"]
    A --> H["SoExtention"]
    
    subgraph "Text Processing Components"
        B --> B1["clean() - Clean text"]
        B --> B2["T2S() - Traditional to Simplified"]
        
        C --> C1["segmentTag() - Core tagging algorithm"]
        C --> C2["get_seg_result() - Extract segmentation"]
        
        D --> D1["adjustSeg() - Apply user dictionary to segments"]
        D --> D2["adjustTag() - Apply user dictionary to tags"]
    end
    
    subgraph "Enhancement Components"
        E --> E1["adjustSeg() - Filter segments"]
        E --> E2["adjustTag() - Filter tags"]
        
        F --> F1["adjustSeg() - Process time expressions"]
        F --> F2["adjustTag() - Add time tags"]
        
        G --> G1["adjustSeg() - Process punctuation"]
        G --> G2["adjustTag() - Add punctuation tags"]
    end
    
    subgraph "Fast Processing"
        H --> H1["seg() - C++ accelerated processing"]
    end
    
    C --> I["CBModel - Statistical model"]
    C --> J["CBNGramFeature - N-gram features"]
    C --> K["Dat - Double Array Trie"]
```

Sources: [thulac/__init__.py:1-11](), [thulac/__init__.py:38-67]()

## POS Tag Reference

THULAC uses the following part-of-speech tags:

| Category | Tags |
|----------|------|
| Nouns | n (common noun), np (person name), ns (place name), ni (organization name), nz (other proper noun) |
| Numbers and Measures | m (numeral), q (measure word), mq (numeral-measure compound) |
| Time and Location | t (time word), f (direction word), s (location word) |
| Verbs and Descriptors | v (verb), a (adjective), d (adverb) |
| Structural | h (prefix), k (suffix), i (idiom), j (abbreviation), r (pronoun) |
| Function | c (conjunction), p (preposition), u (auxiliary), y (modal particle) |
| Other | e (interjection), o (onomatopoeia), g (morpheme), w (punctuation), x (other) |
| Custom | uw (user-defined word) |

Sources: [README.md:144-149]()

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/__init__.py](thulac/__init__.py)
- [thulac/character/CBModel.py](thulac/character/CBModel.py)
- [thulac/character/CBNGramFeature.py](thulac/character/CBNGramFeature.py)
- [thulac/character/CBTaggingDecoder.py](thulac/character/CBTaggingDecoder.py)

</details>



This document provides a detailed overview of the core components that make up the THULAC-Python system. It focuses on the main architectural elements, their responsibilities, and how they interact to perform Chinese word segmentation and part-of-speech tagging.

For information about the overall system architecture, see [System Architecture](#2). For details on how data flows through these components, see [Data Flow](#2.2).

## 1. Component Overview

THULAC-Python consists of several key components that work together to process Chinese text:

```mermaid
classDiagram
    class "thulac" {
        +Preprocesser preprocesser
        +CBTaggingDecoder cws_tagging_decoder
        +CBTaggingDecoder tagging_decoder
        +Postprocesser nsDict
        +Postprocesser idiomDict
        +Postprocesser userDict
        +TimeWord timeword
        +Punctuation punctuation
        +Filter myfilter
        +SoExtention so
        +cut()
        +fast_cut()
    }
    
    class "Character-Based Components" {
        CBModel
        CBNGramFeature
        CBTaggingDecoder
    }
    
    class "Management Components" {
        Preprocesser
        Postprocesser
        Filter
    }
    
    class "Special Case Handlers" {
        TimeWord
        Punctuation
    }
    
    class "Data Structures" {
        Dat
        Node
        AlphaBeta
    }
    
    class "C++ Extension" {
        SoExtention
    }
    
    "thulac" --> "Character-Based Components" : uses
    "thulac" --> "Management Components" : uses
    "thulac" --> "Special Case Handlers" : uses
    "thulac" --> "C++ Extension" : optional
    "Character-Based Components" --> "Data Structures" : uses
    "Management Components" --> "Data Structures" : uses
    "Special Case Handlers" --> "Data Structures" : uses
```

Sources: [thulac/__init__.py:22-68]()

## 2. Main THULAC Class

The main `thulac` class serves as the entry point for the entire system and coordinates all other components. It handles initialization, configuration, and provides the public API for text segmentation and tagging.

### 2.1 Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `user_dict` | string | Path to user dictionary file |
| `model_path` | string | Path to model directory |
| `T2S` | boolean | Whether to convert Traditional to Simplified Chinese |
| `seg_only` | boolean | Whether to perform word segmentation only |
| `filt` | boolean | Whether to filter certain patterns |
| `max_length` | integer | Maximum input length (default 50000) |
| `deli` | string | Delimiter between words and tags |
| `rm_space` | boolean | Whether to remove spaces from input text |

Sources: [thulac/__init__.py:24-36]()

### 2.2 Main Methods

| Method | Description |
|--------|-------------|
| `cut(text, text=False)` | Segment and tag text |
| `fast_cut(text, text=False)` | Faster segmentation using C++ extension |
| `cut_f(input_file, output_file)` | Process a file |
| `fast_cut_f(input_file, output_file)` | Process a file using C++ extension |
| `multiprocessing_cut_f(input_file, output_file, core=0)` | Process a file using multiple processes |
| `run()` | Run interactive mode |

Sources: [thulac/__init__.py:106-246]()

## 3. Character-Based Processing Components

These components form the core of the NLP functionality, implementing the statistical models for Chinese word segmentation and part-of-speech tagging.

```mermaid
classDiagram
    class "CBTaggingDecoder" {
        +init(modelFile, datFile, labelFile)
        +segmentTag(raw, graph)
        +get_seg_result()
        +setLabelTrans()
        +dp()
        +putValues()
    }
    
    class "CBModel" {
        +l_size
        +f_size
        +ll_weights
        +fl_weights
    }
    
    class "CBNGramFeature" {
        +putValues(sequence, len, values)
        +addValues(valueOffset, base, dele, tmp)
        +findBases(datSize, ch1, ch2)
    }
    
    class "AlphaBeta" {
        +dbDecode()
    }
    
    class "Dat" {
        +getDat()
        +getDatSize()
    }
    
    class "Node" {
        +type
        +predecessors
        +successors
    }
    
    CBTaggingDecoder --> CBModel : uses
    CBTaggingDecoder --> CBNGramFeature : uses
    CBTaggingDecoder --> AlphaBeta : uses
    CBTaggingDecoder --> Node : uses
    CBNGramFeature --> Dat : uses
    CBNGramFeature --> CBModel : uses
```

Sources: [thulac/character/CBTaggingDecoder.py:11-195](), [thulac/character/CBModel.py:5-64](), [thulac/character/CBNGramFeature.py:5-104]()

### 3.1 CBTaggingDecoder

The `CBTaggingDecoder` is the core component responsible for sequence labeling in Chinese word segmentation and part-of-speech tagging. It implements a character-based tagging approach using a dynamic programming algorithm.

Key methods:
- `init`: Initializes the decoder with model files
- `segmentTag`: Performs segmentation and tagging on raw text
- `get_seg_result`: Retrieves segmentation results
- `setLabelTrans`: Sets up label transition constraints
- `dp`: Executes the dynamic programming algorithm

Sources: [thulac/character/CBTaggingDecoder.py:11-195]()

### 3.2 CBModel

The `CBModel` class loads and manages the statistical model weights for tagging.

Key attributes:
- `l_size`: Size of the label set
- `f_size`: Size of the feature set
- `ll_weights`: Label-to-label weights
- `fl_weights`: Feature-to-label weights

Sources: [thulac/character/CBModel.py:5-64]()

### 3.3 CBNGramFeature

The `CBNGramFeature` class extracts n-gram features from text using a Double Array Trie for efficient lookup.

Key methods:
- `putValues`: Extracts features from a sequence
- `addValues`: Adds feature values to the result
- `findBases`: Finds base nodes in the trie for character pairs

Sources: [thulac/character/CBNGramFeature.py:5-104]()

## 4. Management Components

These components handle the preprocessing and postprocessing of text, as well as integration with user dictionaries and special case handling.

```mermaid
flowchart TB
    subgraph "Text Processing Pipeline"
        A["Raw Text"] --> B["Preprocesser"]
        B --> C["CBTaggingDecoder"]
        C --> D["Postprocesser"]
        D --> E["Special Case Handlers"]
        E --> F["Filter"]
        F --> G["Final Result"]
    end
    
    subgraph "Preprocesser"
        B1["clean(sentence)"]
        B2["T2S(sentence)"]
    end
    
    subgraph "Postprocesser"
        D1["adjustSeg(sentence)"]
        D2["adjustTag(sentence)"]
    end
    
    subgraph "Special Case Handlers"
        E1["TimeWord"]
        E2["Punctuation"]
    end
    
    B --> B1
    B1 --> B2
    D --> D1
    D1 --> D2
    E --> E1
    E1 --> E2
```

Sources: [thulac/__init__.py:41-54](), [thulac/__init__.py:112-154]()

### 4.1 Preprocesser

The `Preprocesser` component handles the cleaning and normalization of input text.

Key functions:
- `clean`: Removes unwanted characters and normalizes text
- `T2S`: Converts Traditional Chinese to Simplified Chinese if enabled

Sources: [thulac/__init__.py:42](), [thulac/__init__.py:123-126]()

### 4.2 Postprocesser

The `Postprocesser` component refines segmentation and tagging results, particularly for:
- Named entities (nsDict)
- Idioms (idiomDict)
- User-defined terms (userDict)

Key methods:
- `adjustSeg`: Adjusts segmentation results
- `adjustTag`: Adjusts tagging results

Sources: [thulac/__init__.py:43-44](), [thulac/__init__.py:52](), [thulac/__init__.py:134-147]()

### 4.3 Special Case Handlers

#### 4.3.1 TimeWord

The `TimeWord` component handles the recognition and processing of time expressions in Chinese text.

Sources: [thulac/__init__.py:46](), [thulac/__init__.py:138](), [thulac/__init__.py:152]()

#### 4.3.2 Punctuation

The `Punctuation` component manages the processing of punctuation marks in Chinese text.

Sources: [thulac/__init__.py:47](), [thulac/__init__.py:140](), [thulac/__init__.py:153]()

### 4.4 Filter

The `Filter` component removes or modifies certain patterns in the output when enabled.

Sources: [thulac/__init__.py:54](), [thulac/__init__.py:136](), [thulac/__init__.py:149]()

## 5. C++ Extension Integration

THULAC-Python provides optional C++ extensions for faster processing through the `SoExtention` class.

```mermaid
flowchart LR
    A["thulac"] -->|"fast_cut()"| B["SoExtention"]
    B -->|"seg()"| C["libthulac.so"]
    A -->|"cut()"| D["Pure Python Processing"]
```

Sources: [thulac/__init__.py:10](), [thulac/__init__.py:162-170](), [thulac/__init__.py:168-175](), [thulac/__init__.py:197-206]()

### 5.1 Performance Comparison

| Method | Description | Relative Speed |
|--------|-------------|----------------|
| `cut()` | Pure Python implementation | Standard |
| `fast_cut()` | Uses C++ extension | Faster |
| `multiprocessing_cut_f()` | Uses Python multiprocessing | Parallel speedup |

Sources: [thulac/__init__.py:106-110](), [thulac/__init__.py:197-206](), [thulac/__init__.py:229-246]()

## 6. Component Interaction Flow

The following diagram shows how the components interact during text processing:

```mermaid
sequenceDiagram
    participant User
    participant thulac as "thulac class"
    participant Preprocesser
    participant CBTaggingDecoder
    participant CBNGramFeature
    participant Postprocesser
    participant Special as "Special Case Handlers"
    participant Filter
    
    User->>thulac: cut(text)
    thulac->>Preprocesser: clean(text)
    
    alt T2S enabled
        Preprocesser->>Preprocesser: T2S(text)
    end
    
    alt seg_only=True
        thulac->>CBTaggingDecoder: segmentTag(text, poc_cands)
        CBTaggingDecoder->>CBNGramFeature: putValues(text, len, values)
        CBTaggingDecoder->>CBTaggingDecoder: dp()
    else seg_only=False
        thulac->>CBTaggingDecoder: segmentTag(text, poc_cands)
        CBTaggingDecoder->>CBNGramFeature: putValues(text, len, values)
        CBTaggingDecoder->>CBTaggingDecoder: dp()
    end
    
    alt userDict exists
        thulac->>Postprocesser: adjustSeg/adjustTag(result)
    end
    
    alt use_filter=True
        thulac->>Filter: adjustSeg/adjustTag(result)
    end
    
    thulac->>Postprocesser: nsDict.adjustSeg/adjustTag(result)
    thulac->>Postprocesser: idiomDict.adjustSeg/adjustTag(result)
    thulac->>Special: timeword.adjustSeg/adjustTag(result)
    thulac->>Special: punctuation.adjustSeg/adjustTag(result)
    
    thulac->>User: Return result
```

Sources: [thulac/__init__.py:112-154]()

This component architecture enables THULAC-Python to efficiently process Chinese text for both word segmentation and part-of-speech tagging while allowing for customization through user dictionaries and various processing options.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/__init__.py](thulac/__init__.py)
- [thulac/character/CBTaggingDecoder.py](thulac/character/CBTaggingDecoder.py)
- [thulac/manage/Postprocesser.py](thulac/manage/Postprocesser.py)
- [thulac/manage/Preprocesser.py](thulac/manage/Preprocesser.py)

</details>



## Purpose and Scope

This document details the flow of data through the THULAC-Python system, from raw text input to segmented and/or tagged output. It explains how text is transformed at each stage of processing, the key components involved in this transformation, and how configuration parameters affect the processing pipeline. For information about the core components themselves, see [Core Components](#2.1).

## Overview of Data Flow

THULAC-Python follows a linear pipeline architecture for processing Chinese text. The system's data flow can be divided into several distinct stages, with optional paths based on configuration parameters.

```mermaid
flowchart TD
    subgraph "Data Flow Overview"
        input["Raw Text Input"] --> preprocessing["Preprocessing"]
        preprocessing --> segmentation["Segmentation/Tagging"]
        segmentation --> postprocessing["Postprocessing"]
        postprocessing --> output["Final Output"]
    end
```

Sources: [thulac/__init__.py:112-158]()

## Detailed Data Flow Pipeline

The following diagram shows the complete data flow through THULAC-Python, including all decision points and processing steps:

```mermaid
flowchart TD
    input["Raw Text Input"] --> split["Text Splitting"]
    
    split --> clean["Text Cleaning\n(Preprocesser.clean)"]
    
    clean --> t2s_check{"T2S\nEnabled?"}
    t2s_check -->|"Yes"| convert["Convert Traditional\nto Simplified"]
    t2s_check -->|"No"| skip_convert["Skip Conversion"]
    
    convert --> seg_check{"seg_only?"}
    skip_convert --> seg_check
    
    seg_check -->|"Yes"| cws["Character-Based\nSegmentation"]
    seg_check -->|"No"| pos["Segmentation +\nPOS Tagging"]
    
    cws --> ud_check{"User\nDictionary?"}
    pos --> ud_check
    
    ud_check -->|"Yes"| ud["Apply User\nDictionary"]
    ud_check -->|"No"| skip_ud["Skip User\nDictionary"]
    
    ud --> filt_check{"filt?"}
    skip_ud --> filt_check
    
    filt_check -->|"Yes"| filter["Apply Filter"]
    filt_check -->|"No"| skip_filter["Skip Filter"]
    
    filter --> spec_dicts["Apply Special\nDictionaries"]
    skip_filter --> spec_dicts
    
    spec_dicts --> tw["Time Word\nProcessing"]
    tw --> punc["Punctuation\nProcessing"]
    
    punc --> format["Format Output"]
    format --> output["Return Result"]
```

Sources: [thulac/__init__.py:112-158](), [thulac/manage/Preprocesser.py:80-209](), [thulac/character/CBTaggingDecoder.py:159-185]()

## Input Processing and Text Splitting

The data flow begins with raw text input, which can be provided in several ways:
- Single string through the `cut()` or `fast_cut()` methods
- File path through the `cut_f()` or `fast_cut_f()` methods
- Interactive input through the `run()` method

For text exceeding the maximum length (default 50,000 characters), THULAC splits it into manageable chunks using the `__cutRaw()` method, which attempts to split at sentence boundaries (periods, question marks, exclamation points, semicolons).

```mermaid
flowchart TD
    input["Raw Text Input"] --> length_check{"Length >\nMax Length?"}
    length_check -->|"Yes"| split["Split at Sentence\nBoundaries"]
    length_check -->|"No"| keep["Keep as Single\nChunk"]
    split --> process["Process Each\nChunk"]
    keep --> process
```

Sources: [thulac/__init__.py:208-227]()

## Preprocessing

The preprocessing stage prepares the text for segmentation and tagging through two main operations:

1. **Text Cleaning**: Removes or normalizes spaces (based on `rm_space` parameter), handles punctuation, and identifies potential word boundaries using the `Preprocesser.clean()` method.
2. **Traditional to Simplified Conversion**: If the `T2S` parameter is enabled, converts traditional Chinese characters to simplified Chinese using a mapping table loaded from `t2s.dat`.

The key output of preprocessing is:
- A cleaned text string
- A "graph" array that provides information about potential word boundaries for the segmentation stage

```mermaid
flowchart TD
    subgraph "Preprocesser.clean"
        input["Raw Text"] --> space_check{"rm_space?"}
        space_check -->|"Yes"| remove["Remove Spaces"]
        space_check -->|"No"| handle["Handle Spaces"]
        
        remove --> process["Process Characters"]
        handle --> process
        
        process --> punc["Handle Punctuation"]
        punc --> titles["Process Titles"]
        titles --> graph["Generate Character\nType Graph"]
        
        graph --> output["Clean Text + Graph"]
    end
```

Sources: [thulac/manage/Preprocesser.py:80-209]()

## Segmentation and Tagging

This stage performs the core text analysis using character-based models and is controlled by the `seg_only` parameter:

- If `seg_only=True`: Only segmentation is performed using `cws_model.bin` and `cws_dat.bin`
- If `seg_only=False`: Both segmentation and POS tagging are performed using `model_c_model.bin` and `model_c_dat.bin`

The process involves:

1. **Feature Extraction**: Extracts N-gram features from the text using `CBNGramFeature.putValues()`
2. **Viterbi Decoding**: Uses dynamic programming to find the optimal segmentation/tagging using `AlphaBeta.dbDecode()`

```mermaid
sequenceDiagram
    participant Text as "Clean Text + Graph"
    participant CBTagging as "CBTaggingDecoder"
    participant Features as "CBNGramFeature"
    participant Model as "CBModel"
    participant Decoder as "AlphaBeta"
    
    Text ->> CBTagging: segmentTag(text, graph)
    CBTagging ->> Features: putValues(sequence, len, values)
    Features -->> CBTagging: Feature Vector
    CBTagging ->> Decoder: dbDecode()
    Decoder ->> Model: Access Weights
    Decoder -->> CBTagging: Optimal Path
    CBTagging -->> Text: Segmented/Tagged Result
```

Sources: [thulac/character/CBTaggingDecoder.py:159-185](), [thulac/__init__.py:130-146]()

## Postprocessing

Postprocessing refines the segmentation and tagging results through several operations:

1. **User Dictionary Application**: If a user dictionary is provided, adjusts segmentation and tags using `Postprocesser.adjustSeg()` or `Postprocesser.adjustTag()`
2. **Filtering**: If `filt=True`, filters certain words using predefined lists in `xu.dat` and `time.dat`
3. **Special Case Handling**: Applies specialized dictionaries and rules for:
   - Named entities (using `ns.dat`)
   - Idioms (using `idiom.dat`)
   - Time expressions (using `TimeWord`)
   - Punctuation (using `Punctuation` with `singlepun.dat`)

```mermaid
flowchart TD
    subgraph "Postprocessing Flow"
        input["Segmented/Tagged Text"] --> user_dict{"User Dictionary\nProvided?"}
        
        user_dict -->|"Yes"| apply_dict["Apply User Dictionary"]
        user_dict -->|"No"| skip_dict["Skip User Dictionary"]
        
        apply_dict --> filter_check{"filt=True?"}
        skip_dict --> filter_check
        
        filter_check -->|"Yes"| apply_filter["Apply Filter"]
        filter_check -->|"No"| skip_filter["Skip Filter"]
        
        apply_filter --> special_cases["Apply Special Cases"]
        skip_filter --> special_cases
        
        special_cases --> ns["Named Entity Dictionary"]
        ns --> idiom["Idiom Dictionary"]
        idiom --> timeword["Time Word Processing"]
        timeword --> punctuation["Punctuation Processing"]
        
        punctuation --> output["Final Processed Text"]
    end
```

Sources: [thulac/__init__.py:133-153](), [thulac/manage/Postprocesser.py:31-84]()

## Output Formatting

The final stage formats the processed text according to the requested output type:

1. **String Output** (`text=True`): Returns a space-separated string of segmented words, optionally with POS tags
2. **Array Output** (`text=False`): Returns a list of tuples, where each tuple is (word, _, tag) or (word, '') depending on whether POS tagging was performed

```mermaid
flowchart TD
    subgraph "Output Formatting"
        input["Processed Text"] --> format_check{"text parameter?"}
        
        format_check -->|"True"| string["Format as String\nwith Spaces"]
        format_check -->|"False"| array["Format as Array\nof Tuples"]
        
        string --> seg_check{"seg_only?"}
        array --> seg_check2{"seg_only?"}
        
        seg_check -->|"Yes"| word_space["word1 word2 word3"]
        seg_check -->|"No"| word_tag_space["word1_n word2_v word3_a"]
        
        seg_check2 -->|"Yes"| word_array["[[word1, ''], [word2, ''], ...]"]
        seg_check2 -->|"No"| word_tag_array["[[word1, 'n'], [word2, 'v'], ...]"]
        
        word_space --> output1["String Output"]
        word_tag_space --> output1
        
        word_array --> output2["Array Output"]
        word_tag_array --> output2
    end
```

Sources: [thulac/__init__.py:79-102]()

## Code-to-Component Mapping

The following diagram maps the data flow components to their corresponding code entities:

```mermaid
flowchart LR
    subgraph "Data Flow Components"
        direction TB
        preprocessing["Preprocessing"] --> segmentation["Segmentation/Tagging"]
        segmentation --> postprocessing["Postprocessing"]
    end
    
    subgraph "Code Entities"
        direction TB
        pre_class["Preprocesser\n(thulac/manage/Preprocesser.py)"] --> decoder["CBTaggingDecoder\n(thulac/character/CBTaggingDecoder.py)"]
        decoder --> post_class["Postprocesser\n(thulac/manage/Postprocesser.py)"]
        post_class --> filter["Filter\n(thulac/manage/Filter.py)"]
        post_class --> timeword["TimeWord\n(thulac/manage/TimeWord.py)"]
        post_class --> punctuation["Punctuation\n(thulac/manage/Punctuation.py)"]
    end
    
    preprocessing -.-> pre_class
    segmentation -.-> decoder
    postprocessing -.-> post_class
    postprocessing -.-> filter
    postprocessing -.-> timeword
    postprocessing -.-> punctuation
```

Sources: [thulac/__init__.py:1-11]()

## Method Flow for Text Processing

The following diagram shows how the various methods in the `thulac` class collaborate to process text:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Thulac as "thulac class"
    participant Cut as "cut() / fast_cut()"
    participant CutLine as "__cutline() / __fast_cutline()"
    participant Pre as "Preprocesser"
    participant Decoder as "CBTaggingDecoder"
    participant Post as "Postprocessers"
    
    User ->> Thulac: text input
    Thulac ->> Cut: process text
    Cut ->> CutLine: process line by line
    
    CutLine ->> Pre: clean(text)
    Pre -->> CutLine: cleaned text + graph
    
    alt T2S enabled
        CutLine ->> Pre: T2S(text)
        Pre -->> CutLine: simplified text
    end
    
    alt seg_only = True
        CutLine ->> Decoder: segmentTag(text, graph)
        Decoder -->> CutLine: segmentation result
    else seg_only = False
        CutLine ->> Decoder: segmentTag(text, graph)
        Decoder -->> CutLine: segmentation + tagging result
    end
    
    alt User Dictionary provided
        CutLine ->> Post: adjustSeg/adjustTag(result)
        Post -->> CutLine: adjusted result
    end
    
    alt filt = True
        CutLine ->> Post: Filter.adjustSeg/adjustTag(result)
        Post -->> CutLine: filtered result
    end
    
    CutLine ->> Post: Apply special case handlers
    Post -->> CutLine: final result
    
    CutLine -->> Cut: processed line
    Cut -->> Thulac: formatted results
    Thulac -->> User: final output
```

Sources: [thulac/__init__.py:79-158]()

## Parameter Effects on Data Flow

The following table summarizes how the initialization parameters affect the data flow:

| Parameter   | Type    | Default | Effect on Data Flow                                                                      |
|-------------|---------|---------|------------------------------------------------------------------------------------------|
| `user_dict` | String  | None    | Enables postprocessing with user dictionary if provided                                  |
| `model_path`| String  | None    | Changes the path where model files are loaded from                                       |
| `T2S`       | Boolean | False   | Enables traditional to simplified Chinese conversion during preprocessing                |
| `seg_only`  | Boolean | False   | Determines whether only segmentation (True) or segmentation+tagging (False) is performed |
| `filt`      | Boolean | False   | Enables filtering of certain words during postprocessing                                 |
| `deli`      | String  | '_'     | Sets the delimiter character between words and tags in output                            |
| `rm_space`  | Boolean | False   | Controls whether spaces are removed during preprocessing                                 |

Sources: [thulac/__init__.py:24-36]()

## Performance Optimization Paths

THULAC-Python offers multiple data flow paths with different performance characteristics:

```mermaid
flowchart TD
    input["Input Text"] --> method_select{"Method Selection"}
    
    method_select -->|"cut()"| python["Pure Python\nProcessing"]
    method_select -->|"fast_cut()"| cpp["C++ Accelerated\nProcessing"]
    method_select -->|"multiprocessing_cut_f()"| parallel["Parallel\nProcessing"]
    
    python --> regular["Regular Data Flow"]
    cpp --> so["SoExtension Data Flow"]
    parallel --> multi["Multiprocessing\nData Flow"]
    
    regular --> output["Output Text"]
    so --> output
    multi --> output
```

Sources: [thulac/__init__.py:106-110](), [thulac/__init__.py:168-174](), [thulac/__init__.py:229-245]()

---

# Page: Text Processing Pipeline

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

# Page: Preprocessing

# Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/__init__.py](thulac/__init__.py)
- [thulac/manage/Preprocesser.py](thulac/manage/Preprocesser.py)

</details>



Preprocessing is a critical first step in the THULAC-Python text processing pipeline. It transforms raw Chinese text into a clean, normalized format and generates special character graphs that guide the subsequent segmentation and tagging processes. 

For information about how these preprocessed results are used in subsequent steps, see [Segmentation and Tagging](#3.2).

## Overview

The preprocessing phase handles several key tasks:

1. **Text Cleaning**: Removes or normalizes unwanted characters
2. **Space Handling**: Manages whitespace based on configuration
3. **Traditional to Simplified Conversion**: Optional conversion from Traditional to Simplified Chinese characters
4. **Character Graph Generation**: Creates a numeric graph that guides the segmentation process

```mermaid
flowchart TD
    subgraph "Preprocessing Pipeline"
        A["Raw Chinese Text"] --> B["Text Cleaning"]
        B --> C{"Remove Spaces?"}
        C -->|"Yes"| D["Remove All Whitespace"]
        C -->|"No"| E["Preserve Whitespace"]
        D --> F{"T2S Enabled?"}
        E --> F
        F -->|"Yes"| G["Convert Traditional to Simplified"]
        F -->|"No"| H["Keep Original Text"]
        G --> I["Character Graph Generation"]
        H --> I
        I --> J["Clean Text + Character Graph"]
    end
    
    J --> K["To Segmentation/Tagging"]
```

Sources: [thulac/__init__.py:113-126](), [thulac/manage/Preprocesser.py:80-209]()

## The Preprocesser Class

The preprocessing functionality is implemented in the `Preprocesser` class located in `thulac/manage/Preprocesser.py`. This class maintains various character sets and provides methods for text transformation.

### Character Sets

The `Preprocesser` class defines several character sets that are used to identify and handle different types of characters:

| Set Name | Purpose | Example Characters |
|----------|---------|-------------------|
| `otherSet` | General punctuation and special characters | Commas, periods, quotes, etc. |
| `singlePunSet` | Single punctuation marks | Commas, periods, question marks, etc. |
| `httpSet` | Characters common in URLs | /, ., :, #, _, etc. |
| `modalParticleSet` | Modal particles in Chinese | 了, 的, 吧, etc. |

Sources: [thulac/manage/Preprocesser.py:8-32]()

### Class Initialization

The `Preprocesser` class is initialized with an optional parameter to control whitespace handling:

```mermaid
classDiagram
    class "Preprocesser" {
        +otherSet: List
        +singlePunSet: List
        +httpSet: List
        +modalParticleSet: List
        +t2s: Dict
        +s2t: Dict
        +rmSpace: Bool
        +__init__(rm_space=False)
        +clean(sentence): Tuple[str, List]
        +T2S(sentence): str
        +setT2SMap(filename)
        +isPossibleTitle(titleRaw): Bool
    }
```

Sources: [thulac/manage/Preprocesser.py:8-32]()

## Text Cleaning and Graph Generation

The core preprocessing happens in the `clean()` method, which performs text cleaning and simultaneously generates a character graph.

### The Character Graph

The character graph is a numeric representation where each character in the cleaned text is associated with a value that encodes information about word boundaries:

| Graph Value | Meaning |
|-------------|---------|
| 1 | Start of a word |
| 2 | Inside a word |
| 4 | End of a word |
| 8 | Single character word |
| 9 | Independent character (e.g., punctuation) |
| 15 | Default value for regular characters |

The graph is later used by the segmentation algorithm to identify word boundaries.

```mermaid
flowchart LR
    subgraph "Character Graph Example"
        A["'我'(I): 9"] --- B["'爱'(love): 1"] --- C["'北'(bei): 2"] --- D["'京'(jing): 4"] --- E["'。'(period): 9"]
    end
```

Sources: [thulac/manage/Preprocesser.py:80-209]()

### Cleaning Process

The `clean()` method processes text character by character, applying rules based on character type:

1. Handles whitespace according to the `rmSpace` setting
2. Processes punctuation and special characters
3. Identifies and handles title-like sequences (text between specific brackets)
4. Builds the character graph based on context and character type

```mermaid
flowchart TD
    A["Input Character"] --> B{"Space Character?"}
    
    B -->|"Yes"| C{"rmSpace = True?"}
    C -->|"Yes"| D["Skip Character"]
    C -->|"No"| E["Add to Clean Text with Graph Value 9"]
    
    B -->|"No"| F{"Special Character?"}
    F -->|"Yes"| G["Process Based on Character Type"]
    F -->|"No"| H["Add to Clean Text with Graph Value 15"]
    
    G --> I["Single Punctuation?"]
    I -->|"Yes"| J["Set Graph Value 8"]
    I -->|"No"| K["Set Graph Value Based on Context"]
    
    L["Title Detection"] --> M{"Is Between Title Brackets?"}
    M -->|"Yes"| N["Mark as Potential Title"]
    M -->|"No"| O["Process Normally"]
    
    N --> P{"Valid Title?"}
    P -->|"Yes"| Q["Mark Graph Values for Title"]
    P -->|"No"| R["Keep Original Graph Values"]
```

Sources: [thulac/manage/Preprocesser.py:80-209]()

## Traditional to Simplified Chinese Conversion

The `Preprocesser` class provides functionality to convert between Traditional and Simplified Chinese characters:

1. The mapping is loaded from a data file using the `setT2SMap()` method
2. The `T2S()` method performs the actual conversion
3. A helper method `getT2S()` handles conversion of individual characters

This conversion is optional and controlled by the `T2S` parameter in the main `thulac` class.

```mermaid
flowchart TD
    A["Load T2S Mapping"] --> B["Read Binary Data File"]
    B --> C["Store Mappings in t2s and s2t Dictionaries"]
    
    D["Convert Text"] --> E["Process Character by Character"]
    E --> F["Look up Each Character in t2s Dictionary"]
    F --> G["Replace with Mapped Character if Found"]
    G --> H["Return Converted Text"]
```

Sources: [thulac/manage/Preprocesser.py:69-79](), [thulac/manage/Preprocesser.py:220-236]()

## Integration with THULAC Pipeline

The `Preprocesser` is instantiated when a `thulac` object is created and is used in the text processing pipeline:

```mermaid
flowchart LR
    subgraph "THULAC Pipeline"
        A["thulac.cut()"] --> B["__cutline()"]
        B --> C["preprocesser.clean()"]
        C --> D{"useT2S?"}
        D -->|"Yes"| E["preprocesser.T2S()"]
        D -->|"No"| F["Skip T2S"]
        E --> G["Segmentation & Tagging"]
        F --> G
    end
```

The main integration points are:

1. During initialization of the `thulac` class, a `Preprocesser` object is created:
   ```python
   self.__preprocesserpreprocesser = Preprocesser(rm_space=rm_space)
   self.__preprocesserpreprocesser.setT2SMap((self.__prefix+"t2s.dat"))
   ```

2. During text processing, the preprocesser is used to clean and potentially convert the text:
   ```python
   if(self.__useT2S):
       traw, __poc_cands = self.__preprocesserpreprocesser.clean(oiraw)
       raw = self.__preprocesserpreprocesser.T2S(traw)
   else:
       raw, __poc_cands = self.__preprocesserpreprocesser.clean(oiraw)
   ```

Sources: [thulac/__init__.py:41-42](), [thulac/__init__.py:122-127]()

## Handling Special Cases

The preprocessor has special handling for certain text patterns:

### Title Detection

The preprocessor detects text between specific brackets (「」) that appear to be titles and marks them specially in the character graph:

1. Titles are identified by characters between the brackets 「」(Unicode 12298 and 12299)
2. Valid titles are limited to 10 characters or less and contain no special characters
3. For valid titles, the graph is marked with proper word boundary values

### URL-like Sequences

Characters commonly found in URLs are handled with special rules to prevent improper segmentation.

Sources: [thulac/manage/Preprocesser.py:157-200](), [thulac/manage/Preprocesser.py:211-218]()

## Conclusion

Preprocessing in THULAC-Python is a fundamental step that prepares text for accurate segmentation and tagging. By cleaning the text and generating character graphs, it provides crucial information for subsequent processing steps to achieve accurate Chinese language processing.

The preprocessing module handles various character types, whitespace, and the optional conversion between Traditional and Simplified Chinese, creating a robust foundation for the entire text analysis pipeline.

---

# Page: Segmentation and Tagging

# Segmentation and Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/character/CBModel.py](thulac/character/CBModel.py)
- [thulac/character/CBNGramFeature.py](thulac/character/CBNGramFeature.py)
- [thulac/character/CBTaggingDecoder.py](thulac/character/CBTaggingDecoder.py)

</details>



This page explains the core algorithms and models used for Chinese word segmentation and part-of-speech tagging in THULAC-Python. These processes form the central analytical functions of the system, taking preprocessed text as input and producing segmented words and their corresponding POS tags as output.

For information about how text is preprocessed before segmentation, see [Preprocessing](#3.1). For details on postprocessing of segmentation and tagging results, see [Postprocessing](#3.3).

## Overview of Segmentation and Tagging

THULAC implements Chinese word segmentation and POS tagging using a character-based approach with statistical models. The system can operate in two modes:

1. Segmentation-only mode (`seg_only=True`)
2. Combined segmentation and tagging mode (`seg_only=False`)

Both modes use the same underlying algorithms but differ in the output and the model parameters used.

The core of the segmentation and tagging process is a character-based tagging model implemented in the `CBTaggingDecoder` class, which uses a Viterbi-like dynamic programming algorithm to find the optimal sequence of tags.

Sources: [thulac/character/CBTaggingDecoder.py:11-105]()

## Character-Based Tagging Model

THULAC uses a character-based approach rather than a word-based approach. This means the system assigns tags to individual characters, and then infers word boundaries based on these character tags.

```mermaid
flowchart LR
    subgraph "Segmentation and Tagging Process"
        Raw["Raw Text"] --> Chars["Character Sequence"]
        Chars --> Features["Feature Extraction"]
        Features --> Tagging["Character Tagging"]
        Tagging --> Boundaries["Word Boundary Inference"]
        Boundaries --> Output["Segmented Words with Tags"]
    end
```

Sources: [thulac/character/CBTaggingDecoder.py:159-185]()

### Character Tag Scheme

THULAC uses a 4-way character position tagging scheme:

| Tag value | Meaning | Description |
|-----------|---------|-------------|
| 0 | Beginning | Character is at the beginning of a word |
| 1 | Middle | Character is in the middle of a word |
| 2 | End | Character is at the end of a word |
| 3 | Single | Character forms a word by itself |

When POS tagging is enabled, these position tags are combined with POS tags to form composite labels like "0_n" (beginning of a noun) or "2_v" (end of a verb).

```mermaid
graph TD
    subgraph "Character Position Tag Examples"
        Text["Text: '北京大学'"]
        Char1["'北': 0 (Beginning)"]
        Char2["'京': 1 (Middle)"]
        Char3["'大': 1 (Middle)"]
        Char4["'学': 2 (End)"]
        
        Text --> Char1
        Text --> Char2
        Text --> Char3
        Text --> Char4
    end
```

Sources: [thulac/character/CBTaggingDecoder.py:107-145]()

## Components of the Tagging Decoder

The main components of the character-based tagging decoder are:

1. **CBModel**: Stores the model parameters
2. **CBNGramFeature**: Extracts n-gram features from the text
3. **Viterbi Decoding**: Implements the dynamic programming algorithm
4. **Label Transition Model**: Defines valid transitions between tags

### CBModel

The `CBModel` class loads and manages the parameters of the statistical model used for segmentation and tagging.

```mermaid
classDiagram
    class "CBModel" {
        +l_size: int
        +f_size: int
        +ll_weights: array
        +fl_weights: array
        +__init__(filename)
        +reset_ave_weights()
        +update_ll_weights()
        +update_fl_weights()
        +average(step)
    }
```

The model contains two sets of weights:
- `ll_weights`: Label-to-label transition weights (size: l_size × l_size)
- `fl_weights`: Feature-to-label emission weights (size: f_size × l_size)

Sources: [thulac/character/CBModel.py:5-60]()

### CBNGramFeature

The `CBNGramFeature` class extracts n-gram features from the input text sequence using a Double Array Trie (DAT) data structure for efficient lookup.

```mermaid
classDiagram
    class "CBNGramFeature" {
        +SENTENCE_BOUNDARY: char
        +SEPERATOR: char
        +maxLength: int
        +uniBases: array
        +biBases: array
        +datSize: int[]
        +dat: int[]
        +values: dict
        +__init__(myDat, model)
        +addValues(valueOffset, base, dele, tmp)
        +findBases(datSize, ch1, ch2)
        +putValues(sequence, mylen, values)
    }
```

The class extracts unigram and bigram features around each character position and calculates corresponding feature weights.

Sources: [thulac/character/CBNGramFeature.py:5-104]()

## Segmentation and Tagging Process

The segmentation and tagging process in THULAC follows these steps:

```mermaid
flowchart TB
    subgraph "CBTaggingDecoder.segmentTag"
        In["Input Text and Graph"] --> SetAllowed["Set Allowed Labels"]
        SetAllowed --> PutValues["Extract Features (putValues)"]
        PutValues --> DP["Run Dynamic Programming (dp)"]
        DP --> Extract["Extract Results"]
        Extract --> Out["Output Tagged Segments"]
    end
```

Sources: [thulac/character/CBTaggingDecoder.py:159-185]()

### Feature Extraction

The feature extraction process collects n-gram features centered around each character:

```mermaid
flowchart LR
    subgraph "Feature Extraction"
        Char["Current Character"]
        
        UniPrev["Unigram (Previous)"]
        UniCurr["Unigram (Current)"]
        UniNext["Unigram (Next)"]
        
        BiPrev["Bigram (Previous-Current)"]
        BiNext["Bigram (Current-Next)"]
        BiPrev2["Bigram (Prev2-Previous)"]
        BiNext2["Bigram (Next-Next2)"]
        
        Char --> UniPrev
        Char --> UniCurr
        Char --> UniNext
        Char --> BiPrev
        Char --> BiNext
        Char --> BiPrev2
        Char --> BiNext2
    end
```

For each character position, the system extracts unigram and bigram features from a context window around the character, then computes the corresponding feature values.

Sources: [thulac/character/CBNGramFeature.py:66-104]()

### Label Transition Model

The label transition model defines which label transitions are valid based on the character position tags and POS tags:

```mermaid
stateDiagram-v2
    [*] --> B: "Beginning (0)"
    B --> M: "Middle (1)"
    B --> E: "End (2)"
    M --> M: "Middle (1)"
    M --> E: "End (2)"
    E --> [*]
    E --> B: "Beginning (0)"
    E --> S: "Single (3)"
    S --> [*]
    S --> B: "Beginning (0)"
    S --> S: "Single (3)"
    [*] --> S: "Single (3)"
```

The transition model is more complex when POS tagging is enabled, as it must also account for valid transitions between POS tags.

Sources: [thulac/character/CBTaggingDecoder.py:107-145]()

### Viterbi Decoding

THULAC uses a Viterbi-like dynamic programming algorithm to find the optimal sequence of tags:

```mermaid
flowchart TB
    subgraph "Dynamic Programming Decoding"
        Init["Initialize First Position"]
        Loop["For each position i"]
        CalcScore["Calculate scores for each possible label"]
        UpdateBest["Update best path"]
        Backtrack["Backtrack to get optimal sequence"]
        
        Init --> Loop
        Loop --> CalcScore
        CalcScore --> UpdateBest
        UpdateBest --> |Next position| Loop
        Loop --> |All positions processed| Backtrack
    end
```

The decoding algorithm maximizes the sum of emission and transition scores to find the most likely sequence of labels.

Sources: [thulac/character/CBTaggingDecoder.py:95-105]()

## Implementation Details

### CBTaggingDecoder Class

The `CBTaggingDecoder` class is the central component for segmentation and tagging:

```mermaid
classDiagram
    class "CBTaggingDecoder" {
        +separator: char
        +maxLength: int
        +len: int
        +sequence: string
        +allowedLabelLists: array
        +nodes: Node[]
        +labelTrans: array
        +labelTransPre: array
        +labelTransPost: array
        +model: CBModel
        +nGramFeature: CBNGramFeature
        +dat: Dat
        +__init__()
        +init(modelFile, datFile, labelFile)
        +dp()
        +setLabelTrans()
        +putValues()
        +segmentTag(raw, graph)
        +get_seg_result()
    }
```

The decoder initialization loads the model, DAT, and label files. The `segmentTag` method performs the actual segmentation and tagging.

Sources: [thulac/character/CBTaggingDecoder.py:11-196]()

### Segmentation and Tagging Workflow

The complete workflow for segmentation and tagging is as follows:

```mermaid
sequenceDiagram
    participant Text as "Input Text"
    participant Decoder as "CBTaggingDecoder"
    participant Feature as "CBNGramFeature"
    participant Model as "CBModel"
    participant DAT as "Double Array Trie"
    
    Text->>Decoder: segmentTag(raw, graph)
    Decoder->>Decoder: Set allowed labels
    Decoder->>Decoder: Set sequence and length
    Decoder->>Decoder: putValues()
    Decoder->>Feature: putValues(sequence, len, values)
    Feature->>DAT: Look up features
    Feature->>Model: Get feature weights
    Feature-->>Decoder: Return feature values
    Decoder->>Decoder: dp()
    Decoder->>Decoder: Generate output
    Decoder-->>Text: Return segmented and tagged text
```

Sources: [thulac/character/CBTaggingDecoder.py:159-185](), [thulac/character/CBNGramFeature.py:66-104]()

## Connection to Other Components

Segmentation and tagging fit into the overall THULAC pipeline as follows:

```mermaid
flowchart LR
    subgraph "THULAC Text Processing Pipeline"
        Pre["Preprocessing"] --> Seg["Segmentation & Tagging"]
        Seg --> Post["Postprocessing"]
        Post --> Filter["Filtering (Optional)"]
    end
```

The segmentation and tagging component receives preprocessed text as input and passes its output to the postprocessing component for further refinement.

Sources: [thulac/character/CBTaggingDecoder.py:159-185]()

## Performance Considerations

The segmentation and tagging process is the most computationally intensive part of the THULAC pipeline. Several optimizations are used to improve performance:

1. **Double Array Trie**: Efficient data structure for feature lookup
2. **Limited Context Window**: Features are extracted from a limited context window
3. **Constrained Label Transitions**: Only valid label transitions are considered
4. **C++ Extension Option**: For performance-critical applications, a C++ extension is available (see [C++ Integration](#5.1))

Sources: [thulac/character/CBTaggingDecoder.py:159-185](), [thulac/character/CBNGramFeature.py:66-104]()

---

# Page: Postprocessing

# Postprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/__init__.py](thulac/__init__.py)
- [thulac/manage/Filter.py](thulac/manage/Filter.py)
- [thulac/manage/Postprocesser.py](thulac/manage/Postprocesser.py)

</details>



## Introduction

The Postprocessing module in THULAC-Python is responsible for refining the initial segmentation and tagging results produced by the core segmentation and tagging algorithms. It applies dictionary-based corrections and rule-based adjustments to improve the accuracy of word boundaries and part-of-speech tags. This page documents the Postprocessing component's structure, functionality, and integration within the THULAC processing pipeline.

For information about the initial segmentation and tagging processes that occur before postprocessing, see [Segmentation and Tagging](#3.2).

Sources: [thulac/__init__.py:42-48](), [thulac/manage/Postprocesser.py:6-29]()

## Overview of Postprocessing in THULAC

Postprocessing in THULAC involves several steps that are applied sequentially to refine the segmentation and tagging results:

1. Dictionary-based word boundary adjustments
2. User dictionary application (if provided)
3. Filtering (optional)
4. Named entity recognition
5. Idiom identification
6. Time word handling
7. Punctuation processing

These steps ensure that the final output properly handles special cases, recognizes domain-specific terminology, and correctly identifies complex linguistic structures.

### Position in Processing Pipeline

```mermaid
flowchart TD
    A["Input Text"] --> B["Preprocessing"]
    B --> C["Core Segmentation/Tagging"]
    C --> D["Postprocessing"]
    D --> |"User Dictionary"| E["User Dictionary Adjustment"]
    D --> |"Filter (Optional)"| F["Filtering"]
    D --> |"Named Entities"| G["Named Entity Recognition"]
    D --> |"Idioms"| H["Idiom Identification"]
    D --> |"Time Words"| I["Time Word Processing"]
    D --> |"Punctuation"| J["Punctuation Processing"]
    J --> K["Final Output"]
```

Sources: [thulac/__init__.py:112-154]()

## Postprocesser Class

The `Postprocesser` class is the central component for dictionary-based postprocessing. It loads dictionaries and provides methods to adjust segmentation and tagging results based on dictionary lookups.

### Initialization

The `Postprocesser` is initialized with three parameters:
- `filename`: Path to the dictionary file
- `tag`: Tag to assign to words found in the dictionary
- `isTxt`: Flag indicating whether the dictionary is in text format

When initialized, the `Postprocesser` creates a Double Array Trie (DAT) data structure from the dictionary for efficient string matching.

```mermaid
classDiagram
    class Postprocesser {
        +tag: String
        +p_dat: Dat
        +__init__(filename, tag, isTxt)
        +adjustSeg(sentence)
        +adjustTag(sentence)
    }
    
    class Dat {
        +getInfo(key)
        +match(key)
    }
    
    Postprocesser --> Dat: uses
```

Sources: [thulac/manage/Postprocesser.py:6-29]()

## Dictionary Types in THULAC

THULAC uses several predefined dictionaries for postprocessing, each serving a specific purpose:

| Dictionary | Purpose | Tag | Class |
|------------|---------|-----|-------|
| ns.dat | Named entity (space) recognition | ns | Postprocesser |
| idiom.dat | Idiom identification | i | Postprocesser |
| User dictionary | Custom terminology | uw | Postprocesser |
| singlepun.dat | Punctuation handling | w | Punctuation |
| time.dat | Time expressions | t | TimeWord |
| xu.dat | Filter words | - | Filter |

These dictionaries are loaded during the initialization of the `thulac` class:

```mermaid
sequenceDiagram
    participant T as "thulac Class"
    participant P as "Postprocesser"
    participant D as "Dat"
    
    T->>P: __init__(ns.dat, "ns", False)
    P->>D: create Dat from file
    
    T->>P: __init__(idiom.dat, "i", False)
    P->>D: create Dat from file
    
    T->>P: __init__(user_dict, "uw", True)
    P->>D: create Dat from text
    
    Note over T,D: Similar initialization for other dictionaries
```

Sources: [thulac/__init__.py:42-48](), [thulac/__init__.py:51-54]()

## Segmentation Adjustment Algorithm

The `adjustSeg` method in the `Postprocesser` class handles the modification of word segmentation results:

```mermaid
flowchart TD
    A["Start"] --> B["Iterate through words"]
    B --> C{"Word in dictionary?"}
    C -->|"Yes"| D["Keep word, continue"]
    C -->|"No"| E["Try combining with next words"]
    E --> F{"Combined word in dictionary?"}
    F -->|"Yes"| G["Replace original words with combined word"]
    F -->|"No"| H["Try next combination"]
    H --> F
    G --> B
    D --> B
    B --> I["End"]
```

The algorithm follows these steps:
1. Iterate through each word in the segmented sentence
2. Check if the current word exists in the dictionary
3. If not, try combining it with subsequent words to find dictionary matches
4. When a match is found, replace the original sequence with the combined word
5. Continue until all words have been processed

Sources: [thulac/manage/Postprocesser.py:31-55]()

## Tagging Adjustment Algorithm

Similarly, the `adjustTag` method modifies both segmentation and part-of-speech tags:

```mermaid
flowchart TD
    A["Start"] --> B["Iterate through word-tag pairs"]
    B --> C{"Word in dictionary?"}
    C -->|"Yes"| D["Keep word-tag, continue"]
    C -->|"No"| E["Try combining with next words"]
    E --> F{"Combined word in dictionary?"}
    F -->|"Yes"| G["Replace original entries with combined word"]
    G --> H["Assign dictionary tag"]
    F -->|"No"| I["Try next combination"]
    I --> F
    H --> B
    D --> B
    B --> J["End"]
```

The key difference from `adjustSeg` is that `adjustTag` also assigns the dictionary-specified tag to the matched words.

Sources: [thulac/manage/Postprocesser.py:58-84]()

## Integration in the THULAC Pipeline

Postprocessing is integrated into the main text processing flow in the `__cutline` method of the `thulac` class:

### For Segmentation-Only Mode:

```mermaid
sequenceDiagram
    participant T as "thulac.__cutline"
    participant S as "cws_tagging_decoder"
    participant U as "userDict"
    participant F as "myfilter"
    participant N as "nsDict"
    participant I as "idiomDict"
    participant TW as "timeword"
    participant P as "punctuation"
    
    T->>S: segmentTag(raw, __poc_cands)
    S->>T: return segged
    
    opt if userDict is not None
        T->>U: adjustSeg(segged)
    end
    
    opt if use_filter is True
        T->>F: adjustSeg(segged)
    end
    
    T->>N: adjustSeg(segged)
    T->>I: adjustSeg(segged)
    T->>TW: adjustSeg(segged)
    T->>P: adjustSeg(segged)
    
    Note over T: Return adjusted segments
```

### For Full Segmentation and Tagging Mode:

```mermaid
sequenceDiagram
    participant T as "thulac.__cutline"
    participant S as "tagging_decoder"
    participant U as "userDict"
    participant F as "myfilter"
    participant N as "nsDict"
    participant I as "idiomDict"
    participant TW as "timeword"
    participant P as "punctuation"
    
    T->>S: segmentTag(raw, __poc_cands)
    S->>T: return tagged
    
    opt if userDict is not None
        T->>U: adjustTag(tagged)
    end
    
    opt if use_filter is True
        T->>F: adjustTag(tagged)
    end
    
    T->>N: adjustTag(tagged)
    T->>I: adjustTag(tagged)
    T->>TW: adjustTag(tagged)
    T->>P: adjustTag(tagged)
    
    Note over T: Return adjusted word-tag pairs
```

Sources: [thulac/__init__.py:130-154]()

## User Dictionary Customization

THULAC allows users to provide their own dictionaries to improve segmentation and tagging for domain-specific terminology. The user dictionary is loaded during initialization and applied during postprocessing.

The user dictionary should be a text file where each line contains a word. When a word from the user dictionary is recognized, it is assigned the tag "uw" (user word).

To enable a user dictionary:

```python
# Initialize THULAC with a user dictionary
lac = thulac(user_dict="path/to/user_dict.txt")
```

Sources: [thulac/__init__.py:24-28](), [thulac/__init__.py:51-52]()

## Filtering Mechanism

THULAC provides an optional filtering mechanism to remove certain types of words from the output. This is enabled through the `filt` parameter during initialization.

The filter uses two dictionaries:
- `xu.dat`: Contains words to be excluded
- `time.dat`: Used to identify time expressions

The filtering logic is implemented in the `Filter` class, which provides methods similar to the `Postprocesser` class for adjusting segmentation and tagging results.

```mermaid
flowchart TD
    A["Start"] --> B["Iterate through words"]
    B --> C{"Word in xu_dat?"}
    C -->|"Yes"| D["Remove word"]
    C -->|"No"| E{"Contains Arabic numerals?"}
    E -->|"Yes"| D
    E -->|"No"| F{"Contains Chinese numerals?"}
    F -->|"Yes"| D
    F -->|"No"| G{"Word in time_dat?"}
    G -->|"Yes"| D
    G -->|"No"| H["Keep word"]
    D --> B
    H --> B
    B --> I["End"]
```

Sources: [thulac/__init__.py:53-54](), [thulac/manage/Filter.py:1-75]()

## Special Case Handlers

THULAC includes special handlers for specific types of text:

### TimeWord

The `TimeWord` class handles time expressions, ensuring they're properly segmented and tagged.

### Punctuation

The `Punctuation` class ensures proper handling of punctuation marks, which are assigned the tag "w".

These special case handlers are applied after the main dictionary-based adjustments in the processing pipeline.

Sources: [thulac/__init__.py:46-47]()

## Performance Considerations

The postprocessing phase uses the Double Array Trie (DAT) data structure for dictionary lookups, which provides efficient string matching capabilities. However, when dealing with large texts or dictionaries, the postprocessing phase can still be a significant part of the overall processing time.

To improve performance for large-scale text processing, THULAC provides the `fast_cut` method, which uses a C++ extension for faster processing. This method includes an optimized implementation of the postprocessing algorithms.

Sources: [thulac/__init__.py:109-110](), [thulac/__init__.py:168-174]()

## Conclusion

The Postprocessing module in THULAC-Python plays a crucial role in refining the initial segmentation and tagging results. Through dictionary-based adjustments, user customization, and special case handling, it ensures more accurate and contextually appropriate text analysis results.

For information about how these postprocessing results are further handled, see [Special Case Handling](#3.4).

---

# Page: Special Case Handling

# Special Case Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/manage/Filter.py](thulac/manage/Filter.py)
- [thulac/manage/Punctuation.py](thulac/manage/Punctuation.py)
- [thulac/manage/TimeWord.py](thulac/manage/TimeWord.py)

</details>



This document covers the specialized components within THULAC-Python that handle specific text patterns requiring customized processing rules. Special case handling improves segmentation and POS tagging accuracy by correctly identifying and processing punctuation, time expressions, URLs, and other non-standard patterns. For information about the general postprocessing pipeline, see [Postprocessing](#3.3).

## Overview

THULAC-Python implements three specialized components that handle text patterns requiring rules beyond the standard segmentation and tagging algorithms:

```mermaid
graph TD
    subgraph "Special Case Handling Components"
        P["Punctuation"] --> |"Identifies and processes"| P1["Multi-character punctuation marks"]
        T["TimeWord"] --> |"Identifies and processes"| T1["Time expressions"]
        T --> |"Identifies and processes"| T2["URLs and @mentions"]
        F["Filter"] --> |"Removes"| F1["Stopwords and specific patterns"]
    end

    subgraph "Integration in Processing Pipeline"
        Seg["Segmentation"] --> Post["Postprocessing"]
        Post --> P
        Post --> T
        Post --> F
        P --> Output["Final Output"]
        T --> Output
        F --> Output
    end
```

Sources: [thulac/manage/Punctuation.py](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/Punctuation.py), [thulac/manage/TimeWord.py](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/TimeWord.py), [thulac/manage/Filter.py](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/Filter.py)

## Punctuation Handling

The `Punctuation` class handles Chinese punctuation marks, which can be single characters or multi-character sequences. The class uses a Double Array Trie (DAT) loaded from a model file to efficiently identify and tag punctuation marks.

```mermaid
flowchart TD
    S["Input Segmented Text"] --> A{"Processing Mode"}
    A -->|"Segmentation-only"| B["adjustSeg()"]
    A -->|"Segmentation+Tagging"| C["adjustTag()"]
    
    B --> D["For each token"]
    C --> E["For each token+tag"]
    
    D --> F{"Is Punctuation?"}
    E --> G{"Is Punctuation?"}
    
    F -->|"No"| H["Try combining with subsequent tokens"]
    G -->|"No"| I["Try combining with subsequent tokens"]
    
    H --> J{"Combination matches\npunctuation pattern?"}
    I --> K{"Combination matches\npunctuation pattern?"}
    
    J -->|"Yes"| L["Combine tokens"]
    K -->|"Yes"| M["Combine tokens and set POS tag to 'w'"]
    
    L --> N["Continue to next token"]
    M --> O["Continue to next token"]
    
    J -->|"No"| N
    K -->|"No"| O
    
    F -->|"Yes"| N
    G -->|"Yes"| O
    
    N --> P["Return adjusted segments"]
    O --> Q["Return adjusted tagged segments"]
```

The `Punctuation` class implements two primary methods:

1. `adjustSeg()`: Combines multiple segments into a single punctuation mark when necessary
2. `adjustTag()`: Performs the same combination but also assigns the POS tag 'w' to punctuation tokens

The core algorithm:
1. Iterates through each token in the input
2. Checks if the token is already a punctuation mark using the DAT
3. If not, tries to combine it with subsequent tokens to form a complete punctuation mark
4. If a match is found in the DAT, combines the tokens and removes redundant ones

Sources: [thulac/manage/Punctuation.py:4-67](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/Punctuation.py#L4-L67)

## Time Expression Handling

The `TimeWord` class handles time expressions, URLs, and other special patterns. Unlike the `Punctuation` class, it doesn't rely on external model files but uses predefined character sets and pattern matching rules.

### Character Sets and Patterns

The `TimeWord` class maintains several sets of Unicode code points:

| Set | Description | Examples |
|-----|-------------|----------|
| `__arabicNumSet` | Arabic numerals | 0-9 (both half-width and full-width) |
| `__timeWordSet` | Chinese time units | 年 (year), 月 (month), 日 (day), 时 (hour), etc. |
| `__otherSet` | Latin letters, punctuation, etc. | a-z, A-Z, standard punctuation |

### Processing Logic

```mermaid
flowchart TD
    S["Input Segmented Text"] --> A{"Processing Mode"}
    A -->|"Segmentation-only"| B["adjustSeg()"]
    A -->|"Segmentation+Tagging"| C["adjustTag()"]
    
    B --> D["Process Time Words"]
    C --> E["Process Time Words"]
    
    D --> F["Process Double Characters"]
    E --> G["Process Time Words"]
    
    G --> H["Process HTTP URLs"]
    H --> I["Process @mentions"]
    
    F --> J["Return adjusted segments"]
    I --> K["Return adjusted tagged segments"]
    
    subgraph "Time Word Processing"
        TW1["Find time unit characters"] --> TW2["If found, check previous token"]
        TW2 --> TW3{"Previous token\nis numeric?"}
        TW3 -->|"Yes"| TW4["Combine tokens"]
        TW3 -->|"No"| TW5["Continue"]
        TW4 --> TW6["If tagging, set POS to 't'"]
    end
    
    subgraph "HTTP URL Processing"
        HTTP1["Identify tokens starting with 'http'"] --> HTTP2["If tagging, set POS to 'x'"]
    end
    
    subgraph "@mention Processing"
        M1["Identify tokens following '@'"] --> M2["If tagging, set POS to 'np'"]
    end
```

The class implements three key methods:

1. `adjustSeg()`: Handles segmentation adjustments without POS tagging
   - Combines numeric tokens with subsequent time unit tokens
   - Combines repeated characters (e.g., repeated punctuation)

2. `adjustTag()`: Handles segmentation adjustments with POS tagging
   - Combines numeric tokens with time units and assigns 't' tag
   - Identifies HTTP URLs and assigns 'x' tag
   - Identifies tokens following '@' and assigns 'np' tag (for names)

3. `adjustDouble()`: Similar to `adjustTag()` but for a different data structure format

Sources: [thulac/manage/TimeWord.py:2-160](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/TimeWord.py#L2-L160)

## Filtering

The `Filter` class removes certain words and patterns from the segmentation and tagging results. It uses two Double Array Tries (DATs) loaded from external files:

1. `xu_dat`: Contains function words (虚词, "xu" words), likely stopwords
2. `time_dat`: Contains time-related words for additional filtering

```mermaid
flowchart TD
    S["Input Segmented Text"] --> A{"Processing Mode"}
    A -->|"Segmentation-only"| B["adjustSeg()"]
    A -->|"Segmentation+Tagging"| C["adjustTag()"]
    
    B --> D["For each token"]
    C --> E["For each token+tag"]
    
    D --> F{"Is xu word?"}
    E --> G{"Is in allowed POS set?"}
    
    F -->|"Yes"| H["Remove token"]
    G -->|"No"| I["Remove token"]
    
    G -->|"Yes"| J{"Is xu word?"}
    J -->|"Yes"| K["Remove token"]
    
    F -->|"No"| L{"Is numeric or time word?"}
    J -->|"No"| M{"Is time word and has\nnumeric pattern?"}
    
    L -->|"Yes"| H
    M -->|"Yes"| K
    
    L -->|"No"| N["Keep token"]
    M -->|"No"| O["Keep token"]
    
    H --> P["Continue to next token"]
    I --> P
    K --> P
    N --> P
    O --> P
    
    P --> Q["Return filtered text"]
```

The filter operates on two principles:

1. **POS-based filtering**: Only keeps tokens with POS tags in a predefined set (`n`, `np`, `ns`, `ni`, `nz`, `v`, `a`, `id`, `t`, `uw`)
2. **Pattern-based filtering**: Removes:
   - Function words ("xu" words) found in the `xu_dat`
   - Certain numeric expressions and time words

Sources: [thulac/manage/Filter.py:4-76](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/Filter.py#L4-L76)

## Integration in the Processing Pipeline

Special case handling components are integrated into THULAC's text processing pipeline as post-processing steps that refine the initial segmentation and tagging results.

```mermaid
flowchart TD
    Input["Input Text"] --> Pre["Preprocesser\n(cleaning, T2S)"]
    Pre --> Seg["Segmentation/Tagging\n(CBTaggingDecoder)"]
    Seg --> UserDict{"User Dictionary\nSpecified?"}
    
    UserDict -->|"Yes"| Dict["Apply User Dictionary"]
    UserDict -->|"No"| Filter{"filt=True?"}
    Dict --> Filter
    
    Filter -->|"Yes"| F["Filter\n(Remove stopwords)"]
    Filter -->|"No"| Special["Special Case Handling"]
    F --> Special
    
    Special --> Punct["Punctuation Processing"]
    Punct --> Time["Time Expression Processing"]
    Time --> Output["Output Result"]
    
    subgraph "Special Case Handling Components"
        Punct
        Time
        F
    end
```

The processing sequence ensures that:

1. Initial segmentation and tagging are performed first
2. User dictionaries are applied (if specified)
3. Filtering is applied (if `filt=True`)
4. Special case handling processes punctuation and time expressions
5. The final result is returned

This order is important because special case handling depends on the initial segmentation results, and some special cases may span multiple tokens that need to be identified and combined.

Sources: [thulac/manage/Punctuation.py](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/Punctuation.py), [thulac/manage/TimeWord.py](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/TimeWord.py), [thulac/manage/Filter.py](https://github.com/thunlp/THULAC-Python/blob/master/thulac/manage/Filter.py)

## Examples of Special Case Handling

Below are examples of how the special case handlers process different text patterns:

### Punctuation Handling

| Input | After Punctuation Handling | Note |
|-------|----------------------------|------|
| `"。"` | `"。"` (tag: 'w') | Single punctuation mark |
| `". . ."` | `"..."` (tag: 'w') | Multi-character punctuation |
| `"[ [ ["` | `"[[["` (tag: 'w') | Consecutive brackets |

### Time Expression Handling

| Input | After TimeWord Handling | Note |
|-------|--------------------------|------|
| `"2023"` `"年"` | `"2023年"` (tag: 't') | Combines number with time unit |
| `"http"` `"://"` `"example.com"` | `"http://example.com"` (tag: 'x') | Identifies URL |
| `"@"` `"username"` | `"@username"` (tag: 'np') | Identifies @mention |
| `"!"` `"!"` | `"!!"` | Combines identical characters |

### Filtering

| Input | After Filtering | Note |
|-------|-----------------|------|
| `"的"` (function word) | removed | Common function word |
| `"123"` | removed (if time word filtering enabled) | Numeric expression |
| `"你好"` (tag: 'n') | kept | Content word with allowed POS |

These examples illustrate how the special case handlers improve the quality of the segmentation and tagging output by correctly identifying and processing patterns that require special handling rules.

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/base/Dat.py](thulac/base/Dat.py)
- [thulac/base/Node.py](thulac/base/Node.py)
- [thulac/base/WordWithTag.py](thulac/base/WordWithTag.py)

</details>



This document provides a comprehensive overview of the key data structures used in THULAC-Python. Understanding these data structures is essential for developers who want to extend or modify the system. For information about performance optimization techniques, see [Performance Optimization](#5).

## 1. Data Structure Overview

THULAC-Python employs several specialized data structures to efficiently process and analyze Chinese text. The most significant data structure is the Double Array Trie (DAT), which serves as the backbone for dictionary lookups and feature representation. Other supporting data structures include Node and WordWithTag, which facilitate the text processing pipeline.

```mermaid
flowchart TD
    subgraph "Key Data Structures"
        DAT["Double Array Trie (Dat)"]
        DATMaker["DAT Maker"]
        Node["Node"]
        WordWithTag["WordWithTag"]
    end

    subgraph "Functionality"
        Dict["Dictionary Lookup"]
        Feature["Feature Extraction"]
        Tagging["Segmentation & Tagging"]
        Output["Output Representation"]
    end

    DAT --> Dict
    DAT --> Feature
    DATMaker --> DAT
    Node --> Tagging
    WordWithTag --> Output
```

Sources: [thulac/base/Dat.py](thulac/base/Dat.py), [thulac/base/Node.py](thulac/base/Node.py), [thulac/base/WordWithTag.py](thulac/base/WordWithTag.py)

## 2. Double Array Trie (DAT)

The Double Array Trie is the central data structure in THULAC-Python, implemented in the `Dat` class. This structure enables efficient string matching operations with large dictionaries, which is crucial for Chinese text processing.

### 2.1 Structure and Implementation

The DAT consists of a single array (represented as a tuple in Python) where each element contains two integers. The structure is designed to efficiently encode a trie (prefix tree) using just two arrays (base and check), combined into a single array with alternating elements.

```mermaid
classDiagram
    class Dat {
        +datSize: int
        +dat: tuple
        +__init__(filename, datSize, oldDat)
        +printDat(filename)
        +getIndex(base, character)
        +search(sentence, bs, es)
        +match(word)
        +update(word, value)
        +getInfo(prefix)
        +getDatSize()
        +getDat()
    }
    
    class DATMaker {
        +head: int
        +tail: int
        +datSize: int
        +dat: list
        +__init__()
        +use(ind)
        +extends()
        +shrink()
        +alloc(offsets)
        +genChildren(lexicon, start, prefix, children)
        +assign(check, offsets, isWord)
        +makeDat(lexicon, noPrefix)
    }
    
    Dat <|-- DATMaker
```

The `Dat` class offers methods for matching, searching, and traversing the trie structure. Key operations include:

- **Initialization**: Loads the trie from a file or existing data [thulac/base/Dat.py:9-26]()
- **Match**: Finds exact matches for a word [thulac/base/Dat.py:64-75]()
- **Search**: Finds all matches in a sentence [thulac/base/Dat.py:42-62]()
- **Update**: Modifies values in the trie [thulac/base/Dat.py:77-80]()

The `DATMaker` class extends `Dat` and provides functionality to construct a new Double Array Trie from a lexicon.

Sources: [thulac/base/Dat.py:7-98](thulac/base/Dat.py)

### 2.2 Memory Layout and Access Pattern

The Double Array Trie uses a compact memory representation with an interesting access pattern:

```mermaid
flowchart LR
    subgraph "DAT Memory Layout"
        direction TB
        base0["base[0]"] --- check0["check[0]"]
        base1["base[1]"] --- check1["check[1]"]
        base2["base[2]"] --- check2["check[2]"]
        baseN["base[n]"] --- checkN["check[n]"]
    end
    
    subgraph "Character Transition"
        direction TB
        S["Current State (s)"]
        C["Character (c)"]
        T["Target State (t)"]
    end
    
    S -- "index = base[s] + c" --> T
    T -- "validate: check[index] == s?" --> Valid["Valid Transition"]
```

In the DAT implementation, the base and check arrays are interleaved:
- Even indices (0, 2, 4, ...) store base values
- Odd indices (1, 3, 5, ...) store check values

This allows for efficient character transitions where:
1. For a state `s` and character `c`, compute `t = base[s] + c`
2. Validate the transition by checking `check[t] == s`

Sources: [thulac/base/Dat.py:36-40](thulac/base/Dat.py)

### 2.3 DAT Construction Process

The `DATMaker` class implements an algorithm to efficiently construct a Double Array Trie from a lexicon. The process involves:

1. Sorting the lexicon
2. Iteratively finding appropriate base values for each state
3. Assigning base and check values to maintain the trie structure

```mermaid
flowchart TD
    Start["Start"] --> Sort["Sort Lexicon"]
    Sort --> Init["Initialize DAT with Root"]
    Init --> Loop["For each word in lexicon"]
    Loop --> Find["Find common prefix length"]
    Find --> Extend["Extend trie for new characters"]
    Extend --> Allocate["Allocate space for transitions"]
    Allocate --> Assign["Assign base/check values"]
    Assign --> Check["More words?"]
    Check -- "Yes" --> Loop
    Check -- "No" --> Shrink["Shrink unused space"]
    Shrink --> End["End"]
```

The construction process carefully manages memory allocation to create a compact representation while minimizing collisions between state transitions.

Sources: [thulac/base/Dat.py:113-240](thulac/base/Dat.py)

## 3. Supporting Data Structures

### 3.1 Node Structure

The `Node` class represents a basic node in a graph structure, used during the segmentation and tagging process. Each node has a type and maintains lists of predecessors and successors.

```mermaid
classDiagram
    class Node {
        +type: int
        +predecessors: list
        +successors: list
    }
```

Though minimal, this structure is crucial for building the processing graph that represents possible segmentation paths during text analysis.

Sources: [thulac/base/Node.py:1-4](thulac/base/Node.py)

### 3.2 WordWithTag Structure

The `WordWithTag` class represents the output format for segmented and tagged words. It stores a word, its corresponding part-of-speech tag, and a separator character used to join them in the output.

```mermaid
classDiagram
    class WordWithTag {
        +word: string
        +tag: string 
        +separator: char
        +__init__(separator)
    }
```

This structure facilitates the formatting of the final output from the THULAC processing pipeline.

Sources: [thulac/base/WordWithTag.py:1-9](thulac/base/WordWithTag.py)

## 4. Data Structure Relationships and Flow

The data structures in THULAC-Python interact in a well-defined processing pipeline. Here's how they relate to each other:

```mermaid
flowchart LR
    Input["Input Text"] --> Preprocess["Preprocessor"]
    Preprocess --> Graph["Node Graph Construction"]
    
    subgraph "Core Processing"
        Graph --> Viterbi["Viterbi Algorithm"]
        Dictionary["Dictionary (DAT)"] --> Viterbi
        Model["Model (DAT)"] --> Viterbi
    end
    
    Viterbi --> Postprocess["Postprocessor"]
    Postprocess --> Output["WordWithTag Output"]
```

1. Input text is preprocessed to handle special characters and convert traditional to simplified Chinese if needed.
2. A graph of `Node` objects is constructed to represent potential segmentation paths.
3. The Viterbi algorithm uses the Double Array Trie (DAT) for dictionary lookups and model feature extraction.
4. The segmentation and tagging results are postprocessed for special cases.
5. Final output is formatted using `WordWithTag` objects.

## 5. DAT Usage Patterns in THULAC

The Double Array Trie is used in several key components of THULAC-Python:

```mermaid
flowchart TD
    DAT["Double Array Trie (DAT)"] --> Dict["User Dictionary"]
    DAT --> Model["Language Model"]
    DAT --> Time["Time Word Recognition"]
    DAT --> Punct["Punctuation Processing"]
    
    subgraph "Processing Pipeline"
        direction LR
        Dict --> Segment["Segmentation"]
        Model --> Segment
        Segment --> Tag["POS Tagging"]
        Tag --> Post["Postprocessing"]
        Post --> Time
        Post --> Punct
    end
```

1. **User Dictionary**: Custom dictionaries are loaded into a DAT for efficient lookup during segmentation.
2. **Language Model**: The statistical model for character-based tagging uses a DAT to store weights and features.
3. **Time Word Recognition**: A specialized DAT identifies and normalizes time expressions.
4. **Punctuation Processing**: Another DAT handles punctuation marks appropriately.

The use of the same efficient data structure across different components enables THULAC-Python to maintain high performance throughout the text processing pipeline.

Sources: [thulac/base/Dat.py](thulac/base/Dat.py)

## 6. Performance Characteristics

The Double Array Trie data structure provides several performance advantages:

1. **Lookup Efficiency**: O(m) time complexity for matching a string of length m
2. **Space Efficiency**: Compact representation compared to naive trie implementations
3. **Batch Processing**: Efficient for processing multiple lookups on the same structure

The trade-off is that DAT construction is more complex and modifications after construction are limited, making it best suited for static dictionaries and models.

```mermaid
flowchart LR
    subgraph "Operation Complexity"
        Match["Match: O(m)"]
        Search["Search: O(n·m)"]
        Update["Update: O(m)"]
        Construction["Construction: O(n·log(n))"]
    end
    
    subgraph "Variables"
        M["m = word length"]
        N["n = dictionary size"]
    end
```

Understanding these performance characteristics is crucial when extending or customizing THULAC-Python for specific applications.

Sources: [thulac/base/Dat.py:42-75](thulac/base/Dat.py)

---

# Page: Double Array Trie

# Double Array Trie

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/base/Dat.py](thulac/base/Dat.py)
- [thulac/manage/Postprocesser.py](thulac/manage/Postprocesser.py)

</details>



## Purpose and Scope

This document explains the Double Array Trie (DAT) data structure as implemented in THULAC-Python. The DAT serves as a core data structure for efficient string matching and dictionary lookup operations throughout the system. This page focuses on the implementation details, algorithms, and usage patterns of DAT within the codebase.

For information about how DAT is used in text processing operations, see [Text Processing Pipeline](#3).

Sources: [thulac/base/Dat.py:1-255]()

## What is a Double Array Trie?

A Double Array Trie is a memory-efficient data structure optimized for fast string operations, particularly prefix matching and dictionary lookups. It represents a trie (prefix tree) using two arrays - typically referred to as "base" and "check" arrays - which enable O(n) lookup time for strings of length n while using less memory than naive trie implementations.

In THULAC-Python, the Double Array Trie is used for:
- Storing dictionaries for segmentation and POS tagging
- Efficient string matching and prefix search
- Supporting post-processing operations like user dictionary matching

```mermaid
graph TD
    subgraph "Double Array Trie Structure"
        A["Root Node"] --> B["Character Node"]
        A --> C["Character Node"]
        B --> D["Character Node"]
        B --> E["Character Node"]
        C --> F["Character Node"]
        
        subgraph "Double Array Implementation"
            BA["base Array"]
            CA["check Array"]
        end
    end
    
    subgraph "Lookup Process"
        SS["Input String"] --> TR["Trie Traversal"]
        TR --> RS["Result"]
    end
    
    BA -.implements.-> A
    CA -.validates.-> A
```

**Diagram: Double Array Trie Concept**

Sources: [thulac/base/Dat.py:7-97]()

## Implementation in THULAC-Python

The THULAC-Python implementation of Double Array Trie consists of two main classes:
- `Dat`: The base class for using an existing trie
- `DATMaker`: A subclass of `Dat` for building a new trie

Rather than using separate arrays for base and check values, THULAC's implementation uses a single array where:
- Even indices (0, 2, 4, ...) store base values
- Odd indices (1, 3, 5, ...) store check values

This approach simplifies memory management while maintaining the core DAT functionality.

```mermaid
classDiagram
    class Dat {
        +datSize: int
        +dat: tuple
        +__init__(filename, datSize, oldDat)
        +getIndex(base, character)
        +search(sentence, bs, es)
        +match(word)
        +update(word, value)
        +getInfo(prefix)
        +getDatSize()
        +getDat()
    }
    
    class DATMaker {
        +head: int
        +tail: int
        +datSize: int
        +dat: list
        +use(ind)
        +extends()
        +shrink()
        +alloc(offsets)
        +genChildren(lexicon, start, prefix, children)
        +assign(check, offsets, isWord)
        +makeDat(lexicon, noPrefix)
    }
    
    Dat <|-- DATMaker
```

**Diagram: DAT Class Structure**

Sources: [thulac/base/Dat.py:7-97](), [thulac/base/Dat.py:113-240]()

## Initialization and Loading

The `Dat` class can be initialized in two ways:
1. From a binary file containing an existing trie
2. From an existing DAT structure in memory

When loading from a file, the binary data is read and unpacked into a tuple representing the double array.

```
Initialization Process:
1. Open binary file
2. Calculate datSize based on file size
3. Read binary data
4. Unpack data into array
5. Store as tuple for immutability
```

Sources: [thulac/base/Dat.py:7-26]()

## Core Operations

### String Matching

The `match` method is used to find exact matches of a word in the trie:

```mermaid
flowchart TD
    A["Start: match(word)"] --> B{"For each character in word"}
    B --> C["Calculate next index using base value\nand character code"]
    C --> D{"Valid transition?"}
    D -->|"No"| E["Return -1 (No match)"]
    D -->|"Yes"| F["Update base"]
    F --> B
    B -->|"All characters processed"| G["Check terminal state"]
    G --> H{"Terminal state exists?"}
    H -->|"Yes"| I["Return base"]
    H -->|"No"| J["Return -1"]
```

**Diagram: Match Operation**

Sources: [thulac/base/Dat.py:64-75]()

### Prefix Information

The `getInfo` method determines how much of a prefix is present in the trie:

1. If the entire prefix exists, returns a negative value representing the state
2. If only part of the prefix exists, returns how many characters matched

This method is crucial for dictionary-based operations and determining the longest matching prefixes.

Sources: [thulac/base/Dat.py:82-91]()

### Searching in Sentences

The `search` method finds all substrings in a sentence that exist in the trie:

1. Tries each position in the sentence as a starting point
2. Follows transitions in the trie until no valid transition exists
3. Records beginning and ending positions of matches
4. Returns whether any matches were found

Sources: [thulac/base/Dat.py:42-62]()

## Building a DAT with DATMaker

The `DATMaker` class extends `Dat` to provide functionality for constructing a new Double Array Trie from a lexicon. The construction algorithm follows these steps:

```mermaid
flowchart TD
    A["Start: makeDat(lexicon)"] --> B["Sort lexicon"]
    B --> C["Initialize root node"]
    C --> D{"For each word in lexicon"}
    D --> E["Find existing prefix length"]
    E --> F{"For remaining characters"}
    F --> G["Generate children transitions"]
    G --> H["Allocate space in array"]
    H --> I["Assign base and check values"]
    I --> F
    F -->|"Word complete"| J["Store word value in terminal state"]
    J --> D
    D -->|"All words processed"| K["Shrink array to minimum size"]
```

**Diagram: DAT Construction**

Key steps in the construction process:
1. **Sorting the lexicon**: Words are sorted to optimize the construction process
2. **Space allocation**: The `alloc` method finds space in the array for new transitions
3. **Array extension**: When necessary, the array size is doubled using the `extends` method
4. **Optimization**: After construction, the `shrink` method reduces the array to its minimum size

Sources: [thulac/base/Dat.py:211-240](), [thulac/base/Dat.py:154-180]()

## Memory Management

The `DATMaker` includes several methods for memory management:

1. **`use`**: Marks a cell as used in the double array
2. **`extends`**: Doubles the size of the array when more space is needed
3. **`shrink`**: Reduces the array to its minimum required size after construction
4. **`alloc`**: Finds available space in the array for new transitions

This efficient memory management is crucial for handling large dictionaries while minimizing memory usage.

Sources: [thulac/base/Dat.py:122-152]()

## Usage in THULAC-Python

The Double Array Trie is used extensively throughout THULAC-Python, particularly in:

### Postprocessing

The `Postprocesser` class uses DAT to adjust segmentation and tagging results:

```mermaid
flowchart TD
    subgraph "Postprocesser"
        P["Postprocesser"] --> AS["adjustSeg()"]
        P --> AT["adjustTag()"]
    end
    
    subgraph "DAT Operations"
        M["match()"]
        I["getInfo()"]
    end
    
    AS --> I
    AS --> M
    AT --> I
    AT --> M
    
    subgraph "Input/Output"
        SS["Segmented Sentence"] --> AS
        TS["Tagged Sentence"] --> AT
        AS --> MS["Modified Segmentation"]
        AT --> MT["Modified Tags"]
    end
```

**Diagram: DAT in Postprocessing**

The postprocessing operations use:
- `getInfo`: To check if words or parts of words exist in the dictionary
- `match`: To find exact matches for adjusting segmentation boundaries or tags

Sources: [thulac/manage/Postprocesser.py:31-84]()

## Data Structure Details

### Internal Representation

The double array structure uses integers for both base and check values:
- **Base values**: Store the starting index for transitions from a state
- **Check values**: Validate transitions by storing the source state

In the THULAC implementation:
- `dat[2*i]`: Base value for state i
- `dat[2*i+1]`: Check value for state i

This representation allows efficient state transitions using the formula:
```
next_state = base[current_state] + char_code
if check[next_state] != current_state: transition is invalid
```

Sources: [thulac/base/Dat.py:36-40]()

### Construction Algorithm Complexity

The DAT construction algorithm in `DATMaker.makeDat` has:
- **Time complexity**: O(n), where n is the total length of all words in the lexicon
- **Space complexity**: Proportional to the number of unique transitions in the trie

The algorithm prioritizes minimizing the size of the double array while maintaining fast lookup performance.

Sources: [thulac/base/Dat.py:211-240]()

## Performance Considerations

The Double Array Trie provides several performance advantages:
1. **O(n) lookup time** for strings of length n
2. **Compact memory representation** compared to naive trie implementations
3. **Efficient prefix matching** for dictionary-based operations

These characteristics make DAT particularly well-suited for the language processing tasks in THULAC-Python.

## Summary

The Double Array Trie is a critical data structure in THULAC-Python that enables efficient dictionary operations for Chinese word segmentation and POS tagging. The implementation provides a balance between memory efficiency and lookup performance, with specialized methods for construction, searching, and matching operations.

The DAT structure is used by various components in the system, particularly in the postprocessing phase where dictionary-based adjustments are applied to segmentation and tagging results.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/__init__.py](thulac/__init__.py)
- [thulac/manage/SoExtention.py](thulac/manage/SoExtention.py)

</details>



This document describes the performance optimization techniques implemented in THULAC-Python for efficient Chinese text segmentation and part-of-speech tagging. For information about the core algorithms used in text processing, see [Text Processing Pipeline](#3).

## Overview

THULAC-Python provides multiple processing approaches with different performance characteristics to balance speed, memory usage, and accuracy. The system addresses the computational challenges of Chinese text analysis through several optimization strategies:

- Dual implementation (Python-based and C++-accelerated)
- Multiprocessing support for parallel text processing
- Text chunking for efficient handling of large documents
- Memory pre-allocation for reduced overhead
- Optimized data structures for fast lookup operations

## Processing Methods: Standard vs Fast

THULAC offers two primary processing methods:

1. **Standard Processing** (`cut`, `cut_f`): Pure Python implementation with full functionality
2. **Fast Processing** (`fast_cut`, `fast_cut_f`): C++-accelerated implementation for higher throughput

### Comparison of Processing Pipelines

```mermaid
graph TB
    subgraph "StandardProcessing"
        A1["Chinese Text"] --> B1["thulac.cut()"]
        B1 --> C1["thulac.__cutline()"]
        C1 --> D1["Preprocesser.clean()"]
        D1 --> E1["CBTaggingDecoder.segmentTag()"]
        E1 --> F1["Postprocessing (adjustSeg/adjustTag)"]
        F1 --> G1["Segmented/Tagged Text"]
    end
    
    subgraph "FastProcessing"
        A2["Chinese Text"] --> B2["thulac.fast_cut()"]
        B2 --> C2["thulac.__fast_cutline()"]
        C2 --> D2["SoExtention.seg()"]
        D2 --> E2["libthulac.so C++ Processing"]
        E2 --> F2["Segmented/Tagged Text"]
    end
```

Sources: [thulac/__init__.py:105-110](), [thulac/__init__.py:112-158](), [thulac/__init__.py:168-174]()

The standard methods provide better portability and are easier to debug, while the fast methods offer significantly higher processing speed. When C++ integration is available, the fast methods can achieve 5-10x faster processing compared to the standard implementation.

## Performance Metrics

The following table provides a general performance comparison between different processing approaches:

| Method | Processing Speed | Memory Usage | Portability | Use Case |
|--------|------------------|--------------|-------------|----------|
| `cut` | Baseline | Low | High | Development, debugging |
| `fast_cut` | 5-10x faster | Medium | Lower (requires C++ lib) | Production, high throughput |
| `multiprocessing_cut_f` | 2-4x faster* | High | Medium | Batch processing |

*Speed improvement depends on number of available CPU cores and input text characteristics

## C++ Integration

THULAC-Python achieves significant performance improvements by integrating with a C++ extension library (`libthulac.so`). This integration is managed through the `SoExtention` class, which provides a clean interface between Python and C++.

### C++ Bridge Architecture

```mermaid
graph TD
    subgraph "UserFacingAPI"
        A["thulac.fast_cut()"] --> B["thulac.__fast_cutline()"]
    end
    
    subgraph "PythonCppBridge"
        B --> C["SoExtention.__init__()"]
        C --> D["cdll.LoadLibrary('libthulac.so')"]
        B --> E["SoExtention.seg()"]
    end
    
    subgraph "CppImplementation"
        E --> F["c_char_p conversion"]
        F --> G["libthulac.so.seg()"]
        G --> H["libthulac.so.getResult()"]
        H --> I["cast to c_char_p"]
        I --> J["decode UTF-8"]
        J --> K["libthulac.so.freeResult()"]
    end
    
    K --> L["Return to Python"]
```

Sources: [thulac/__init__.py:162-174](), [thulac/manage/SoExtention.py:8-31]()

Key aspects of the C++ integration:

1. **Lazy Initialization**: The C++ extension is loaded only when first needed via `__SoInit()`
2. **Memory Pre-allocation**: A configurable memory buffer (default: 16MB) is allocated during initialization
3. **Python/C++ Type Conversion**: Input and output strings are properly converted between Python and C++
4. **Memory Management**: Results from C++ are properly freed after use to prevent memory leaks

## Text Chunking

To efficiently handle large texts, THULAC implements a chunking mechanism that splits input text into manageable segments:

```mermaid
graph TD
    A["Long Chinese Text"] --> B["thulac.__cutRaw()"]
    B --> C["Split at sentence boundaries"]
    C --> D{"Chunk > maxLength?"}
    D -->|"Yes"| E["Further split chunk"]
    D -->|"No"| F["Process chunk"]
    E --> F
    F --> G["Merge results"]
    G --> H["Final segmented text"]
```

Sources: [thulac/__init__.py:208-227]()

The text chunking process:

1. Splits text primarily at sentence boundaries (。？！；;!?)
2. Checks if each chunk exceeds the maximum length (`max_length`, default: 50000 characters)
3. Further splits chunks that exceed the maximum length
4. Processes each chunk separately
5. Merges results to produce the final output

This approach prevents memory issues when processing very large documents while maintaining segmentation accuracy at sentence boundaries.

## Multiprocessing

For batch processing of large files, THULAC provides a multiprocessing implementation that distributes work across multiple CPU cores:

```mermaid
graph TD
    subgraph "UserFacingAPI"
        A["thulac.multiprocessing_cut_f()"]
    end
    
    subgraph "ParallelProcessing"
        A --> B["multiprocessing.Pool()"]
        B --> C["Pool.map(func_cutline, data)"]
        C --> D1["Process 1: _cutline()"]
        C --> D2["Process 2: _cutline()"]
        C --> D3["Process N: _cutline()"]
    end
    
    subgraph "TextProcessing"
        D1 --> E1["thulac.cutline()"]
        D2 --> E2["thulac.cutline()"]
        D3 --> E3["thulac.cutline()"]
        
        E1 --> F1["Process line 1"]
        E2 --> F2["Process line 2"]
        E3 --> F3["Process line N"]
    end
    
    F1 --> G["Collect results"]
    F2 --> G
    F3 --> G
    G --> H["Write to output file"]
```

Sources: [thulac/__init__.py:229-245](), [thulac/__init__.py:250-255]()

The multiprocessing implementation:

1. Creates a process pool using Python's `multiprocessing` module
2. Splits the input file into lines
3. Distributes lines to worker processes
4. Processes each line in parallel
5. Collects and writes results to the output file

By default, the system uses all available CPU cores, but this can be controlled with the `core` parameter to specify a fixed number of worker processes.

## Performance Tuning Parameters

THULAC provides several parameters that can be adjusted to optimize performance:

| Parameter | Default | Description | Effect on Performance |
|-----------|---------|-------------|----------------------|
| `max_length` | 50000 | Maximum text chunk length | Controls memory usage for large texts |
| `deli` | '_' | Delimiter for segmented words | Minimal impact on performance |
| `rm_space` | False | Remove spaces from input | May improve speed slightly |
| `pre_alloc_size` | 16MB | Memory pre-allocation for C++ extension | Affects speed/memory trade-off |
| `core` | 0 (all cores) | Number of cores for multiprocessing | Controls parallel processing capacity |

Sources: [thulac/__init__.py:24-35](), [thulac/manage/SoExtention.py:11]()

## Performance Optimization Best Practices

For optimal performance when using THULAC-Python:

1. **Use fast methods** (`fast_cut`, `fast_cut_f`) when processing speed is critical and C++ integration is available
2. **Use multiprocessing** for batch processing large files
3. **Adjust `max_length`** based on available memory (increase for faster processing if memory permits)
4. **Pre-process inputs** to remove unnecessary content before segmentation
5. **Use `seg_only=True`** when POS tagging is not needed (significantly faster)
6. **Avoid repeated initialization** of the `thulac` object for multiple texts

## Implementation Notes

The performance optimization strategy in THULAC-Python follows a layered approach:

1. **Core algorithm optimization**: Efficient implementation of segmentation and tagging algorithms
2. **Data structure optimization**: Double Array Trie for fast dictionary lookups
3. **Language-level optimization**: C++ implementation for computationally intensive tasks
4. **System-level optimization**: Multiprocessing for parallel execution

This multi-level approach allows THULAC to maintain high accuracy while providing flexibility in performance characteristics based on user requirements and system capabilities.

Sources: [thulac/__init__.py:22-49](), [thulac/__init__.py:104-174](), [thulac/manage/SoExtention.py:1-31]()

---

# Page: C++ Integration

# C++ Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/base/compatibility.py](thulac/base/compatibility.py)
- [thulac/manage/SoExtention.py](thulac/manage/SoExtention.py)

</details>



## Purpose and Scope

This document details how THULAC-Python integrates with C++ code to provide performance-optimized methods for Chinese text segmentation and part-of-speech tagging. The C++ extension is an optional component that accelerates processing while maintaining the same functionality as the pure Python implementation. For information about general performance optimization techniques in THULAC, see [Performance Optimization](#5).

Sources: [thulac/manage/SoExtention.py:10-31]()

## Architecture Overview

THULAC-Python provides performance-optimized methods through a C++ extension. This extension is implemented as a shared library (`libthulac.so`) and is accessed through the `SoExtention` class, which acts as a bridge between Python and C++.

```mermaid
graph TD
    subgraph "Python Layer"
        User(["User Code"]) --> THULAC["thulac.thulac Class"]
        THULAC --> |"fast_cut()/fast_cut_f()"| SoExtention["SoExtention Class"]
    end
    
    subgraph "C++ Layer"
        SoExtention --> |"LoadLibrary/init"| LibThulac["libthulac.so"]
        LibThulac --> |"seg()"| CppImpl["C++ Implementation"]
        CppImpl --> |"getResult()"| LibThulac
        LibThulac --> |"Return Results"| SoExtention
    end
    
    SoExtention --> |"Return Processed Text"| THULAC
    THULAC --> |"Return Results"| User
```

Sources: [thulac/manage/SoExtention.py:10-31]()

## SoExtention Class

The `SoExtention` class in `thulac/manage/SoExtention.py` serves as the interface between Python and the C++ library. It handles loading the shared library, initializing the C++ components, and managing data transfer between Python and C++.

```mermaid
classDiagram
    class SoExtention {
        -_lib: cdll.LoadLibrary
        +__init__(model_path, user_dict_path, t2s, just_seg, pre_alloc_size)
        +clear()
        +seg(data)
    }
    
    SoExtention --> "libthulac.so": loads
```

### Key Methods

1. **Initialization**: The constructor loads the C++ library and initializes it with model paths and configuration parameters.
2. **seg()**: Performs text segmentation using the C++ implementation.
3. **clear()**: Cleans up resources when done.

Sources: [thulac/manage/SoExtention.py:10-31]()

## Loading and Initializing the C++ Library

The `SoExtention` class automatically locates and loads the `libthulac.so` shared library during initialization:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant THULAC as "thulac Class"
    participant SoExt as "SoExtention"
    participant CLib as "C++ Library"
    
    User->>THULAC: Create THULAC instance
    THULAC->>SoExt: Create SoExtention
    SoExt->>SoExt: Determine library path
    SoExt->>CLib: Load libthulac.so
    SoExt->>CLib: init(model_path, user_dict, size, t2s, just_seg)
    CLib-->>SoExt: Initialization complete
    SoExt-->>THULAC: SoExtention ready
    THULAC-->>User: THULAC instance ready
```

The initialization process:

1. Determines the path to the shared library based on the location of the Python module
2. Loads the shared library using `cdll.LoadLibrary`
3. Calls the C++ library's `init` function with the following parameters:
   - `model_path`: Path to the model files
   - `user_dict_path`: Path to the user dictionary
   - `pre_alloc_size`: Pre-allocated memory size (default: 16MB)
   - `t2s`: Flag for traditional to simplified Chinese conversion
   - `just_seg`: Flag for segmentation-only mode (without POS tagging)

Sources: [thulac/manage/SoExtention.py:11-14]()

## Text Segmentation with C++ Extension

When the `fast_cut` or `fast_cut_f` methods are called on the THULAC instance, the text processing is delegated to the C++ implementation through the `seg` method of `SoExtention`:

```mermaid
sequenceDiagram
    participant P as "Python Code"
    participant SE as "SoExtention"
    participant CL as "C++ Library"
    
    P->>SE: seg(data)
    SE->>CL: seg(c_char_p(data))
    Note over SE,CL: Python string converted to C string
    CL-->>SE: Return status code (r > 0)
    SE->>CL: getResult()
    CL-->>SE: Pointer to result data
    SE->>SE: Cast pointer to string
    SE->>CL: freeResult()
    Note over SE,CL: Clean up C memory
    SE-->>P: Return processed text
```

The process involves:
1. Converting Python string to C-compatible type
2. Calling the C++ segmentation function
3. Retrieving the result from C++ memory
4. Converting the result back to Python string
5. Freeing the C++ allocated memory

Sources: [thulac/manage/SoExtention.py:19-31]()

## Python 2/3 Compatibility

The `SoExtention` class uses utility functions from `thulac/base/compatibility.py` to ensure compatibility between Python 2 and Python 3, particularly for string handling and C type conversions:

| Compatibility Issue | Solution |
|---------------------|----------|
| String encoding differences | Use `fixC_char_p` function to properly encode strings for C functions |
| Return value decoding | Different handling for Python 2 (bytes) and Python 3 (need UTF-8 decoding) |
| Memory management | Call `freeResult()` to release C++ memory in both Python versions |

The `fixC_char_p` function handles the differences in string handling between Python 2 and 3:
- In Python 2: Returns the string as-is
- In Python 3: Encodes the string to UTF-8 bytes

Sources: [thulac/base/compatibility.py:1-37](), [thulac/manage/SoExtention.py:8](), [thulac/manage/SoExtention.py:24-31]()

## Data Flow

The following diagram illustrates the data flow when using the C++ extension for text processing:

```mermaid
flowchart TD
    A["Input Text (Python String)"] --> B["SoExtention.seg()"]
    
    B --> C["Convert to C String (fixC_char_p)"]
    C --> D["C++ Library seg() function"]
    
    D --> E["C++ Processing"]
    E --> F["Results in C Memory"]
    
    F --> G["Get Pointer with getResult()"]
    G --> H["Cast to C String"]
    
    H --> I{"Python Version?"}
    I -->|"Python 2"| J["Return as bytes"]
    I -->|"Python 3"| K["Decode from UTF-8"]
    
    J --> L["Free C Memory"]
    K --> L
    
    L --> M["Return Python String"]
```

Sources: [thulac/manage/SoExtention.py:19-31](), [thulac/base/compatibility.py:33-37]()

## Usage

To utilize the C++ extension for faster processing in THULAC-Python, use the `fast_cut` and `fast_cut_f` methods instead of the standard `cut` and `cut_f` methods:

| Method | Description |
|--------|-------------|
| `fast_cut(text, text_format=0)` | Process a string using the C++ extension |
| `fast_cut_f(input_file, output_file)` | Process a file using the C++ extension |

The C++ extension is automatically used when these methods are called, providing significant performance improvements especially for large text processing tasks.

Sources: [thulac/manage/SoExtention.py:10-31]()

## Implementation Details

### C++ Library Loading

The `SoExtention` class uses Python's `ctypes` module to load and interact with the C++ shared library:

```mermaid
graph TD
    subgraph "Python Side"
        A["SoExtention.__init__()"] --> B["Determine Library Path"]
        B --> C["cdll.LoadLibrary()"]
        C --> D["self._lib"]
    end
    
    subgraph "C++ Side"
        E["libthulac.so Functions"]
        F["init()"]
        G["seg()"]
        H["getResult()"]
        I["freeResult()"]
        J["deinit()"]
        
        E --> F
        E --> G
        E --> H
        E --> I
        E --> J
    end
    
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
```

The class makes calls to these C++ functions through the loaded library:
- `init`: Initialize the C++ components with model paths and configuration
- `seg`: Perform segmentation on input text
- `getResult`: Retrieve the segmentation results
- `freeResult`: Free memory allocated for results
- `deinit`: Clean up resources when done

Sources: [thulac/manage/SoExtention.py:10-31]()

### Memory Management

Proper memory management is crucial when working with C++ extensions. The `SoExtention` class ensures that memory is properly allocated and freed:

1. Memory pre-allocation is controlled via the `pre_alloc_size` parameter (default: 16MB)
2. After retrieving results from C++ memory with `getResult()`, the memory is explicitly freed with `freeResult()`
3. When the extension is no longer needed, the `clear()` method calls `deinit()` to release all resources

This careful memory management prevents memory leaks when using the C++ extension for long-running applications or processing large volumes of text.

Sources: [thulac/manage/SoExtention.py:11-31]()

## Conclusion

The C++ integration in THULAC-Python demonstrates an effective approach to achieving performance optimization while maintaining the ease of use of a Python library. By selectively offloading computationally intensive tasks to C++, THULAC-Python provides users with the option to choose between pure Python processing (for maximum portability) and C++-accelerated processing (for maximum performance).

To learn more about the overall performance optimization strategies in THULAC-Python, refer to the [Performance Optimization](#5) page.

Sources: [thulac/manage/SoExtention.py:10-31]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/testAllCutMethod.py](tests/testAllCutMethod.py)
- [tests/testInitVariables.py](tests/testInitVariables.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This developer guide provides essential information for developers who want to understand, extend, test, or contribute to the THULAC-Python codebase. It covers development environment setup, testing procedures, and provides guidance on maintaining Python 2/3 compatibility. For details about the overall system architecture, refer to [System Architecture](#2) and for information about performance optimization techniques, see [Performance Optimization](#5).

## Development Environment Setup

### Prerequisites

Before starting development with THULAC-Python, ensure you have the following:

1. Python environment (both Python 2.7 and Python 3.4+ for complete testing)
2. git (for version control)
3. pip (for package management)
4. C++ compiler (optional, for building the C++ extension)

### Setting Up the Development Environment

```
# Clone the repository
git clone https://github.com/thunlp/THULAC-Python
cd THULAC-Python

# Install development dependencies
pip install nose tox

# Install the package in development mode
pip install -e .
```

### Project Structure

```mermaid
graph TD
    subgraph "Project Structure"
        Root["THULAC-Python Repository"]
        Src["thulac/"]
        Tests["tests/"]
        Models["models/"]
        Dict["dict/"]
        Tox["tox.ini"]
        Setup["setup.py"]
    end
    
    Root --> Src
    Root --> Tests
    Root --> Models
    Root --> Dict
    Root --> Tox
    Root --> Setup
    
    subgraph "Source Code"
        Src --> CorePy["thulac.py"]
        Src --> Character["character.py"]
        Src --> Base["base.py"]
        Src --> SoExtension["_thulac.so (C++ extension)"]
        Src --> CB["cb_tagging.py"]
        Src --> Manage["manage.py"]
    end
    
    subgraph "Test Suite"
        Tests --> TestInit["testInitVariables.py"]
        Tests --> TestCut["testAllCutMethod.py"]
        Tests --> TestFiles["textForTest/"]
    end
```

Sources: [tox.ini](), [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

## Building and Testing

THULAC-Python uses `tox` for automated testing across multiple Python versions. The project maintains compatibility with both Python 2.7 and 3.4+.

### Running Tests

To run tests on all supported Python versions:

```
tox
```

To run tests on a specific Python version:

```
tox -e py27  # For Python 2.7
tox -e py34  # For Python 3.4
```

To run tests directly using nose:

```
nosetests
```

### Test Structure

The test suite is organized as follows:

```mermaid
graph LR
    subgraph "Test Organization"
        TestSuite["Test Suite"]
        InitTests["Initialization Tests<br/>(testInitVariables.py)"]
        CutTests["Text Cutting Tests<br/>(testAllCutMethod.py)"]
    end
    
    TestSuite --> InitTests
    TestSuite --> CutTests
    
    subgraph "Initialization Tests"
        InitTests --> TestSegOnly["testSegOnly()"]
        InitTests --> TestTagAndDeli["testTagAndDeli()"]
        InitTests --> TestUserDict["testUserDict()"]
        InitTests --> TestT2S["testT2S()"]
        InitTests --> TestFilt["testFilt()"]
        InitTests --> TestRmSpace["testrmSpace()"]
    end
    
    subgraph "Cutting Method Tests"
        CutTests --> TestCutFile["testCutFile()"]
        CutTests --> TestFastCut["testFastCut()"]
        CutTests --> TestFastCutFile["testFastCutFile()"]
    end
```

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

### Test Categories

The test suite covers:

1. **Initialization Tests**: Verify that configuration parameters work as expected
2. **Cutting Method Tests**: Ensure the various text processing methods function correctly

| Test Group | File | Description |
|------------|------|-------------|
| Initialization Tests | [tests/testInitVariables.py]() | Tests for initialization options including `seg_only`, `T2S`, `filt`, `deli`, `user_dict`, and `rm_space` |
| Cutting Method Tests | [tests/testAllCutMethod.py]() | Tests for text cutting methods including `cut_f`, `fast_cut`, and `fast_cut_f` |

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

### Writing New Tests

When adding new features or fixing bugs, add corresponding tests by following these guidelines:

1. Place new tests in the `tests/` directory
2. Name test files with the prefix `test`
3. Name test functions with the prefix `test`
4. Use assertions to verify expected behavior
5. For file I/O tests, use the `textForTest/` directory

Example test function pattern:

```python
def testFeature():
    # Setup
    thu = thulac.thulac(parameters)
    
    # Execute
    result = thu.method(input)
    
    # Assert
    assert result == expected_output
```

Sources: [tests/testAllCutMethod.py:17-21](), [tests/testInitVariables.py:6-10]()

## Extending THULAC-Python

### Extension Points

The modular architecture of THULAC-Python provides several extension points for adding new functionality:

```mermaid
graph TD
    subgraph "Extension Points"
        ThuClass["thulac.thulac Class"]
        Pre["Preprocesser"]
        Post["Postprocesser"]
        Filter["Filter"]
        Special["Special Case Handlers"]
        Dict["Dictionary Integration"]
    end
    
    ThuClass --> Pre
    ThuClass --> Post
    ThuClass --> Filter
    ThuClass --> Special
    ThuClass --> Dict
    
    subgraph "Implementation Details"
        Pre --> CleanMethod["clean() Method"]
        Pre --> T2SMethod["T2S() Method"]
        
        Post --> AdjustSeg["adjustSeg() Method"]
        Post --> AdjustTag["adjustTag() Method"]
        
        Special --> TimeWord["TimeWord Class"]
        Special --> Punctuation["Punctuation Class"]
        
        Dict --> DatStructure["Double Array Trie"]
    end
```

### Common Extension Scenarios

1. **Adding a new preprocessing step**: Extend the `Preprocesser` class
2. **Custom postprocessing**: Extend the `Postprocesser` class
3. **New special case handler**: Create a specialized handler similar to `TimeWord` or `Punctuation`
4. **Custom dictionaries**: Use the user dictionary feature or extend the dictionary loading mechanism

### Development Guidelines

1. **Maintain backward compatibility**: Ensure changes don't break existing functionality
2. **Follow Python 2/3 compatibility practices**: See section below
3. **Add tests for new features**: All extensions should include corresponding tests
4. **Document code changes**: Add docstrings and update external documentation as needed

## Python 2/3 Compatibility

THULAC-Python maintains compatibility with both Python 2.7 and Python 3.4+. The `tox.ini` file configures testing environments for both versions.

```mermaid
graph TD
    subgraph "Compatibility Strategy"
        Code["THULAC-Python Code"]
        Py2["Python 2.7 Environment"]
        Py3["Python 3.4+ Environment"]
        Tox["tox.ini Configuration"]
    end
    
    Code --> Py2
    Code --> Py3
    Tox --> Py2
    Tox --> Py3
    
    subgraph "Key Compatibility Issues"
        Text["Text Handling"]
        IOOps["File I/O Operations"]
        Imports["Import Statements"]
        Print["Print Statements"]
    end
```

Sources: [tox.ini:1-3]()

### Compatibility Guidelines

When developing for THULAC-Python, follow these guidelines to maintain Python 2/3 compatibility:

1. **Text Processing**:
   - Be explicit about string types (text vs. bytes)
   - Use Unicode strings where possible

2. **Import Statements**:
   - For Python 2/3 compatibility modules, import at the top of the file
   - Example: `from __future__ import print_function, unicode_literals, division`

3. **File I/O**:
   - Be explicit about binary mode vs. text mode
   - Use context managers (`with` statements) for file operations

4. **Iterator Methods**:
   - Use methods compatible with both versions (e.g., `.items()` instead of `.iteritems()`)

### Testing Compatibility

Always run tests on both Python versions using tox:

```
tox
```

The `tox.ini` file defines the test environments:

```ini
[tox]
envlist = py27， py34  

[testenv]
commands = nosetests
deps = nose
```

Sources: [tox.ini:1-7]()

## Debugging and Troubleshooting

### Common Issues

1. **Model Loading Errors**:
   - Verify model files are in the correct location
   - Check file permissions

2. **Segmentation Results Differ**:
   - Different Python versions may produce slightly different results
   - Check if user dictionaries are loaded correctly

3. **Performance Issues**:
   - Ensure C++ extensions are properly compiled if using fast methods
   - Check input text size and memory constraints

### Debugging Tools

1. **Verbose Output**: Add print statements to track data flow through the pipeline
2. **Unit Tests**: Isolate components for testing
3. **Python Debuggers**: Use `pdb` or IDE-integrated debuggers

```mermaid
graph TD
    subgraph "Debugging Flow"
        Issue["Identify Issue"]
        Isolate["Isolate Component"]
        Test["Write Test Case"]
        Debug["Debug Component"]
        Fix["Implement Fix"]
        Verify["Verify Fix with Tests"]
    end
    
    Issue --> Isolate
    Isolate --> Test
    Test --> Debug
    Debug --> Fix
    Fix --> Verify
    Verify -->|If issue persists| Isolate
```

## Contributing to THULAC-Python

When contributing to THULAC-Python:

1. **Fork the repository** on GitHub
2. **Create a feature branch** for your changes
3. **Add tests** for new functionality
4. **Ensure all tests pass** on both Python 2.7 and 3.4+
5. **Submit a pull request** with a clear description of the changes

For significant changes, consider opening an issue for discussion before implementing.

Sources: [tox.ini](), [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/testAllCutMethod.py](tests/testAllCutMethod.py)
- [tests/testInitVariables.py](tests/testInitVariables.py)
- [tests/textForTest/input.txt](tests/textForTest/input.txt)
- [tests/textForTest/output.txt](tests/textForTest/output.txt)
- [tests/userDict.txt](tests/userDict.txt)
- [tox.ini](tox.ini)

</details>



This document outlines the testing framework for THULAC-Python, detailing how to run existing tests and how to create new ones. The testing infrastructure ensures that all components of the Chinese lexical analyzer function correctly across different Python versions and configurations. For information about maintaining Python 2/3 compatibility in tests, see [Python 2/3 Compatibility](#6.2).

## Overview of Testing Framework

THULAC-Python uses a combination of test tools to validate functionality across Python versions and verify that all components work as expected. The testing framework focuses on verifying the core segmentation and tagging capabilities with various configuration options.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        A["Tox"] --> B["nose Test Runner"]
        B --> C["Test Modules"]
        C --> D["testAllCutMethod.py"]
        C --> E["testInitVariables.py"]
    end
    
    subgraph "Test Types"
        F["Functional Tests"]
        G["Configuration Tests"]
    end
    
    D --> F
    E --> G
    
    subgraph "Test Data"
        H["input.txt"]
        I["output.txt"]
        J["userDict.txt"]
    end
    
    F --> H
    F --> I
    G --> J
```

Sources: [tox.ini](), [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

## Test Tools and Configuration

THULAC-Python uses two primary testing tools:

1. **Tox**: A tool for testing against multiple Python versions
2. **nose**: A test discovery and execution framework

The `tox.ini` file configures the test environments:

```
[tox]
envlist = py27， py34  

[testenv]
commands = nosetests
deps = nose
```

Sources: [tox.ini]()

This configuration sets up test environments for Python 2.7 and Python 3.4, installing the nose package and running all tests in each environment.

## Test Organization

Tests are organized into focused test modules that target specific functionality:

| Test Module | Purpose |
|-------------|---------|
| `testAllCutMethod.py` | Tests various text cutting methods |
| `testInitVariables.py` | Tests different initialization parameters |

The test data files are stored in `tests/textForTest/` directory and include:

- `input.txt`: Sample Chinese text for testing segmentation
- `output.txt`: Expected output after processing
- `userDict.txt`: Custom user dictionary for testing dictionary functionality

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py](), [tests/textForTest/input.txt](), [tests/textForTest/output.txt](), [tests/userDict.txt]()

## Test Categories

```mermaid
flowchart LR
    subgraph "THULAC Testing"
        direction TB
        A["Cut Method Tests"] --> A1["cut_f()"]
        A --> A2["fast_cut()"]
        A --> A3["fast_cut_f()"]
        
        B["Configuration Tests"] --> B1["seg_only"]
        B --> B2["deli"]
        B --> B3["user_dict"]
        B --> B4["T2S"]
        B --> B5["filt"]
        B --> B6["rm_space"]
    end
```

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

### Cut Method Tests

These tests verify that all text segmentation methods work correctly:

1. **File Segmentation (`testCutFile`)**: Tests `cut_f` method which reads from and writes to files
2. **Fast Segmentation (`testFastCut`)**: Tests the C++-accelerated `fast_cut` method
3. **Fast File Segmentation (`testFastCutFile`)**: Tests the C++-accelerated version of file processing

For example, the `testFastCut` function tests that the fast cutting method correctly segments Chinese text:

```python
def testFastCut():
    test_text = "我爱北京天安门"
    gold = thu.fast_cut(test_text, text = True)
    assert gold == "我 爱 北京 天安门"
```

Sources: [tests/testAllCutMethod.py:18-21]()

### Configuration Tests

These tests verify that all configuration parameters function correctly:

1. **Segmentation-Only Mode (`testSegOnly`)**: Tests that the segmenter works correctly without POS tagging
2. **Custom Delimiter (`testTagAndDeli`)**: Tests using a custom delimiter between tokens
3. **User Dictionary (`testUserDict`)**: Tests integrating custom dictionaries
4. **Traditional to Simplified Conversion (`testT2S`)**: Tests converting traditional Chinese characters
5. **Filtering (`testFilt`)**: Tests filtering stop words
6. **Space Handling (`testrmSpace`)**: Tests handling of spaces in the input text

For example, the `testT2S` function verifies traditional to simplified Chinese conversion:

```python
def testT2S():
    test_text = "我愛北京天安門"
    thu = thulac.thulac(seg_only = True, T2S = True)
    gold = thu.cut(test_text, text = True)
    assert gold == "我 爱 北京 天安门"
```

Sources: [tests/testInitVariables.py:25-30]()

## Running Tests

THULAC-Python tests can be run using either Tox (for testing across multiple Python versions) or directly with nose.

### Running Tests with Tox

To test across all supported Python versions:

```bash
# Install tox if you haven't already
pip install tox

# Run tests across all supported Python versions
tox
```

### Running Tests with nose

To run tests directly:

```bash
# Install nose if you haven't already
pip install nose

# Run all tests
nosetests

# Run a specific test file
nosetests tests/testAllCutMethod.py

# Run a specific test function
nosetests tests/testAllCutMethod.py:testFastCut
```

Sources: [tox.ini:4-6]()

## Test Data Flow

```mermaid
flowchart TD
    A["Test Input"]
    B["THULAC Instance"]
    C["Segmentation/Tagging"]
    D["Expected Output"]
    E["Assert Equality"]
    
    A -->|"Input Text/File"| B
    B -->|"Process with Parameters"| C
    C -->|"Actual Result"| E
    D -->|"Gold Standard"| E
    E -->|"Pass/Fail"| F["Test Result"]
    
    subgraph "Test Setup"
        G["Create THULAC Instance"]
        H["Configure Parameters"]
        G --> H
        H --> B
    end
```

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

## Adding New Tests

When adding new tests to THULAC-Python, follow these guidelines:

1. **Test Organization**: Create test functions in existing test files or add new files for distinct functionality
2. **Naming Convention**: Name test functions with a `test` prefix followed by the feature being tested
3. **Assertions**: Use meaningful assertions that verify expected outputs
4. **Test Data**: For complex tests, place test data in the `tests/textForTest/` directory

A typical test function follows this pattern:

```python
def testFeatureName():
    # Setup
    test_text = "测试文本"
    thu = thulac.thulac(param1 = value1, param2 = value2)
    
    # Execute
    result = thu.cut(test_text, text = True)
    
    # Verify
    assert result == "expected output"
```

Sources: [tests/testInitVariables.py:6-10](), [tests/testAllCutMethod.py:18-21]()

## Test Coverage Metrics

The `.gitignore` file indicates that the project uses coverage reports to track test coverage. Files like `coverage.xml` and `nosetests.xml` are generated during testing but excluded from version control.

To generate and view test coverage:

```bash
# Install nose with coverage
pip install nose coverage

# Run tests with coverage
nosetests --with-coverage --cover-package=thulac

# Generate XML report
nosetests --with-coverage --cover-package=thulac --cover-xml
```

Sources: [.gitignore:40-48]()

## Relationship to Core Components

```mermaid
flowchart LR
    subgraph "THULAC Tests"
        A["Cut Method Tests"]
        B["Configuration Tests"]
    end
    
    subgraph "THULAC Components"
        C["thulac.thulac Class"]
        D["CBTaggingDecoder"]
        E["Preprocesser"]
        F["Postprocesser"]
    end
    
    A -->|"Tests Cut Methods"| C
    B -->|"Tests Parameters"| C
    
    C -->|"Uses"| D
    C -->|"Uses"| E
    C -->|"Uses"| F
```

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

The testing framework focuses on verifying the public interfaces and functionality of THULAC-Python through the main `thulac.thulac` class. This approach ensures that the tests validate the behavior that users will experience while using the library.

---

# Page: Python 2/3 Compatibility

# Python 2/3 Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/base/compatibility.py](thulac/base/compatibility.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document describes how THULAC-Python maintains compatibility between Python 2 and Python 3 environments. It details the compatibility strategy, specific string handling techniques, input/output handling differences, and C extension integration approaches used to ensure the codebase works consistently across different Python versions. For information about integrating with C++ extensions, see [C++ Integration](#5.1).

## Compatibility Strategy Overview

THULAC-Python employs a single codebase approach for Python 2/3 compatibility, rather than maintaining separate versions or using tools like 2to3. The compatibility is achieved through abstraction layers that detect the Python version at runtime and provide appropriate function implementations.

```mermaid
graph TD
    A["THULAC System"] --> B["Version Detection"]
    B --> C{"isPython2?"}
    C -->|"Yes"| D["Python 2 Functions"]
    C -->|"No"| E["Python 3 Functions"]
    D --> F["Compatible API"]
    E --> F
    F --> G["THULAC Processing Pipeline"]
```

The core compatibility detection is implemented through a simple version check:

```mermaid
graph LR
    A["sys.version_info[0] == 2"] -->|"True"| B["Use Python 2 Implementation"]
    A -->|"False"| C["Use Python 3 Implementation"]
```

Sources: [thulac/base/compatibility.py:6]()

## Compatibility Function Generators

The compatibility module defines several function generators that return version-appropriate implementations. These generators are typically called once during initialization, and the returned functions are used throughout the codebase.

| Generator Function | Purpose | Python 2 Behavior | Python 3 Behavior |
|-------------------|---------|-------------------|-------------------|
| `decodeGenerator()` | String decoding | Returns `s.decode('utf-8')` | Returns string unchanged |
| `encodeGenerator()` | String encoding | Returns `s.encode('utf-8')` | Returns string unchanged |
| `cInputGenerator()` | User input | Uses `raw_input().strip()` | Uses `input().strip()` |
| `chrGenerator()` | Character conversion | Uses `unichr(s)` | Uses `chr(s)` |
| `fixC_char_p()` | C string parameter handling | Returns string unchanged | Encodes string to UTF-8 |

Sources: [thulac/base/compatibility.py:7-37]()

## String Handling Compatibility

One of the most significant differences between Python 2 and 3 is how strings are handled. Python 2 distinguishes between `str` (byte strings) and `unicode` objects, while Python 3 uses `str` for Unicode strings and `bytes` for byte strings.

```mermaid
graph TD
    subgraph "Python 2 String Model"
        P2S["str (byte strings)"]
        P2U["unicode (Unicode strings)"]
        P2S -->|"decode()"| P2U
        P2U -->|"encode()"| P2S
    end
    
    subgraph "Python 3 String Model"
        P3S["str (Unicode strings)"]
        P3B["bytes (byte strings)"]
        P3S -->|"encode()"| P3B
        P3B -->|"decode()"| P3S
    end
    
    T["THULAC Compatibility Layer"] --> D["decodeGenerator()"]
    T --> E["encodeGenerator()"]
    
    D -->|"returns"| DC["Compatible decode function"]
    E -->|"returns"| EC["Compatible encode function"]
```

The `decodeGenerator()` and `encodeGenerator()` functions ensure consistent string handling:

- In Python 2, UTF-8 encoding/decoding is applied
- In Python 3, strings are already UTF-8 compatible, so these operations become no-ops

Sources: [thulac/base/compatibility.py:7-17]()

## Input/Output Compatibility

Python 2 and 3 handle user input differently. Python 2 uses `raw_input()` which returns a `str` object, while Python 3 uses `input()` which returns a `str` object (but with different semantics).

The `cInputGenerator()` function abstracts away these differences:

```mermaid
graph LR
    subgraph "Input Function Abstraction"
        A["cInputGenerator()"] -->|"Python 2"| B["raw_input().strip()"]
        A -->|"Python 3"| C["input().strip()"]
    end
    
    B --> D["THULAC Input Processing"]
    C --> D
```

Sources: [thulac/base/compatibility.py:19-24]()

## Character Conversion Compatibility

For character code point conversion, Python 2 uses `unichr()` while Python 3 uses `chr()`. The `chrGenerator()` function provides an abstraction over these differences:

```mermaid
graph LR
    subgraph "Character Conversion Abstraction"
        A["chrGenerator()"] -->|"Python 2"| B["unichr(code_point)"]
        A -->|"Python 3"| C["chr(code_point)"]
    end
    
    B --> D["Unicode Character"]
    C --> D
```

Sources: [thulac/base/compatibility.py:26-31]()

## C Extension Integration Compatibility

THULAC-Python includes C extensions for performance optimization. Python 2 and 3 handle string parameters to C functions differently, especially through the `ctypes` module.

The `fixC_char_p()` function handles these differences:

```mermaid
graph TD
    subgraph "C Extension String Parameter Handling"
        P["Python Code with String"] --> F["fixC_char_p()"]
        F -->|"Python 2"| A["Pass String Directly"]
        F -->|"Python 3"| B["Encode to UTF-8 Bytes"]
        A --> C["C Function Parameter"]
        B --> C
    end
```

This ensures that strings are properly encoded when passed to C functions through `ctypes`, regardless of the Python version:

- In Python 2, strings can be passed directly to `c_char_p`
- In Python 3, strings must be encoded to UTF-8 bytes before passing to `c_char_p`

Sources: [thulac/base/compatibility.py:33-37]()

## Cross-Version Testing

THULAC-Python verifies compatibility through automated testing on both Python 2.7 and Python 3.4 environments using tox, a standardized testing tool that helps test Python packages against multiple Python versions.

```mermaid
graph TD
    A["tox.ini Configuration"] --> B["Test Environment Definitions"]
    B --> C["Python 2.7 Environment"]
    B --> D["Python 3.4 Environment"]
    C --> E["Nose Test Runner"]
    D --> E
    E --> F["Test Suite Execution"]
    F --> G["Compatibility Verification"]
```

The project's test configuration specifies environments for both Python versions:

| Environment | Python Version | Test Command | Dependencies |
|-------------|---------------|-------------|--------------|
| py27 | Python 2.7 | nosetests | nose |
| py34 | Python 3.4 | nosetests | nose |

This ensures that all code is regularly tested against both major Python versions to maintain compatibility.

Sources: [tox.ini:1-7]()

## Design Patterns for Compatibility

The compatibility module adopts a factory pattern, where generator functions create appropriate version-specific implementations. This approach centralizes compatibility code and makes the rest of the codebase cleaner.

```mermaid
graph TD
    A["THULAC Module"] --> B["Initialization"]
    B --> C["Call Compatibility Generators"]
    C --> D["Store Version-Specific Functions"]
    E["Runtime Code"] --> F["Use Stored Compatible Functions"]
    F --> G["Version-Agnostic Behavior"]
```

This pattern allows the main codebase to use a consistent API without conditional statements checking Python versions throughout the code. The compatibility handling is encapsulated in the compatibility module.

Sources: [thulac/base/compatibility.py:1-37]()