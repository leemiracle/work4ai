<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



This document provides a comprehensive technical overview of the EasyOCR system, an end-to-end multi-lingual optical character recognition (OCR) solution. EasyOCR offers a ready-to-use OCR tool supporting 80+ languages and all popular writing scripts including Latin, Chinese, Arabic, Devanagari, and Cyrillic.

For detailed installation instructions, see [Installation and Setup](#2). For basic usage examples, see [Basic Usage](#3).

## Purpose and Scope

EasyOCR is designed to be an easy-to-use yet powerful OCR solution that can recognize text in images across multiple languages. The system provides:

- A simple API for text recognition with minimal code
- Support for 80+ languages and all major writing scripts
- Multiple text detection algorithms (CRAFT and DBNet)
- Multiple generations of recognition models
- Both programmatic and command-line interfaces
- GPU and CPU support with performance optimization options

This overview introduces the EasyOCR system's architecture, main components, and basic usage patterns. It serves as a foundation for understanding the more detailed documentation available in other sections.

Sources: [README.md:1-15](), [setup.py:1-26]()

## System Architecture

EasyOCR follows a modular architecture with clearly defined components for text detection, recognition, and processing. The system is centered around the `Reader` class, which serves as the primary interface for both API usage and the command-line interface.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        API["Python API"]
        CLI["Command Line Interface (easyocr.cli)"]
    end

    subgraph "Core System"
        Reader["Reader Class"]
        Detection["Text Detection Module"]
        Recognition["Text Recognition Module"]
        Processing["OCR Processing Pipeline"]
    end

    subgraph "Models"
        DetModels["Detection Models (CRAFT/DBNet)"]
        RecModels["Recognition Models (Gen1/Gen2/Custom)"]
    end

    subgraph "Resources"
        CharSets["Character Sets"]
        Dicts["Dictionaries"]
    end

    API --> Reader
    CLI --> Reader
    Reader --> Detection
    Reader --> Recognition
    Detection --> DetModels
    Recognition --> RecModels
    Recognition --> CharSets
    Recognition --> Dicts
    Detection --> Processing
    Recognition --> Processing
```

Sources: [README.md:55-64](), [easyocr/__init__.py:1-3](), [easyocr/cli.py:240-252]()

## Core Components

### Reader Class

The `Reader` class is the primary entry point to the EasyOCR system. It initializes the detection and recognition models based on the requested languages and configuration options. The main methods include:

- `readtext()`: Performs the complete OCR process
- `detect()`: Performs only text detection
- `recognize()`: Performs only text recognition
- `readtextlang()`: Reads text and detects language

```mermaid
classDiagram
    class Reader {
        +__init__(lang_list, gpu, model_storage_directory, ...)
        +readtext(image, decoder, beamWidth, ...)
        +detect(image, ...)
        +recognize(image_list, ...)
        +readtextlang(image, ...)
        +setLanguageList(lang_list)
    }
```

Sources: [README.md:55-64](), [easyocr/__init__.py:1-3]()

### Text Detection Models

EasyOCR supports two text detection methods:

1. **CRAFT** (Character Region Awareness for Text Detection): The default detection model, based on the paper by Youngmin Baek et al. from Clova AI Research (CLOVAAI).

2. **DBNet** (Differentiable Binarization Network): An alternative detection model that can be selected by specifying `detect_network = 'dbnet18'` or `'dbnet50'` when creating the `Reader` instance.

Sources: [README.md:133-134](), [releasenotes.md:15-17]()

### Text Recognition Models

The text recognition system is based on a CRNN (Convolutional Recurrent Neural Network) architecture with three main components:

1. **Feature extraction**: Using ResNet or VGG
2. **Sequence labeling**: Using LSTM (Long Short-Term Memory)
3. **Decoding**: Using CTC (Connectionist Temporal Classification)

EasyOCR offers multiple generations of recognition models:

1. **Generation 1**: The original models supporting a wide range of languages
2. **Generation 2**: Newer models with smaller size, faster inference, and additional character support
3. **Custom Models**: User-trained models for specific use cases

Sources: [README.md:135-136](), [releasenotes.md:40-43](), [README.md:109-111]()

### Language Resources

For each supported language, EasyOCR uses:

1. **Character Sets**: Defined in language-specific files in the `easyocr/character` directory
2. **Dictionaries**: Word lists used for post-processing in the `easyocr/dict` directory

These resources are essential for the recognition model to properly interpret the detected text regions.

Sources: [README.md:159-164]()

## OCR Processing Pipeline

The complete OCR process follows this sequence:

```mermaid
flowchart LR
    subgraph "Input"
        Image["Input Image"]
    end

    subgraph "Text Detection"
        Preprocess["Preprocess Image"]
        Detect["Detect Text Regions"]
        Group["Group Text Boxes"]
    end

    subgraph "Text Recognition"
        Extract["Extract Text Regions"]
        Recognize["Recognize Text"]
        Decode["Decode Probabilities"]
    end

    subgraph "Post-Processing"
        PostProc["Apply Post-Processing"]
        Format["Format Results"]
    end

    subgraph "Output"
        Result["Final Output"]
    end

    Image --> Preprocess
    Preprocess --> Detect
    Detect --> Group
    Group --> Extract
    Extract --> Recognize
    Recognize --> Decode
    Decode --> PostProc
    PostProc --> Format
    Format --> Result
```

### 1. Text Detection

- Applies preprocessing to normalize the image
- Uses CRAFT or DBNet to generate a probability map
- Converts the probability map to bounding boxes
- Groups adjacent text boxes based on configurable thresholds

### 2. Text Recognition

- Extracts text regions from the original image based on the detected boxes
- Feeds them through the recognition model to generate character probabilities
- Decodes probabilities using one of three methods:
  - Greedy decoding (fastest)
  - Beam search (more accurate)
  - Word beam search (language-aware)

### 3. Post-Processing

- Optional dictionary-based correction
- Optional paragraph formation
- Result formatting based on the `detail` parameter:
  - Detailed output: [bbox, text, confidence_score]
  - Simple output: text only
  - Dictionary/JSON output formats also available

Sources: [README.md:60-90](), [easyocr/cli.py:253-278]()

## Usage and Integration

EasyOCR can be used through either its Python API or command-line interface.

### Python API

```python
import easyocr
reader = easyocr.Reader(['en', 'ch_sim'])  # Initialize once with desired languages
result = reader.readtext('image.jpg')      # Process an image
```

The `readtext` method accepts various parameters to customize the OCR process, including detection thresholds, decoder options, and output formatting preferences.

### Command Line Interface

```bash
easyocr -l en ch_sim -f image.jpg
```

The CLI provides access to all the same parameters as the Python API through command-line arguments.

Sources: [README.md:55-101](), [easyocr/cli.py:240-279](), [README.md:103-107]()

## Future Development

According to the implementation roadmap, future development of EasyOCR includes:

1. Handwritten text support
2. Code restructuring to support swappable detection and recognition algorithms
3. Integration of new state-of-the-art models

The goal is to maintain EasyOCR as an accessible front-end to advanced OCR technologies, allowing users to benefit from the latest research without requiring deep technical knowledge.

Sources: [README.md:115-125]()

---

