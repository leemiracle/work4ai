<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 4 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/tjk_char.txt](easyocr/character/tjk_char.txt)
- [easyocr/config.py](easyocr/config.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/dict/tjk.txt](easyocr/dict/tjk.txt)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)

</details>



This document provides a technical overview of the core architecture of EasyOCR. It describes the main components, their interactions, and the data flow in the system. For specific information about text detection algorithms, see [Text Detection](#5), and for details on text recognition, see [Text Recognition](#6).

## Overview

EasyOCR is built around a modular architecture that separates text detection from text recognition, allowing flexibility in model choice while maintaining a consistent interface. The system implements a two-stage OCR pipeline where text is first detected in an image and then recognized.

```mermaid
graph TD
    subgraph "User Interface"
        Reader["Reader Class"]
    end
    
    subgraph "Processing Pipeline"
        Detection["Text Detection Module"]
        Recognition["Text Recognition Module"]
        PostProc["Post-Processing"]
    end
    
    subgraph "Models"
        DetModels["Detection Models (CRAFT/DBNet)"]
        RecModels["Recognition Models (Gen1/Gen2)"]
    end
    
    subgraph "Resources"
        Config["Configuration System"]
        CharSets["Character Sets"]
        Dicts["Dictionaries"]
    end
    
    Reader --> Detection
    Reader --> Recognition
    Reader --> PostProc
    
    Detection --> DetModels
    Recognition --> RecModels
    
    Config --> Reader
    CharSets --> Recognition
    Dicts --> PostProc
    
    Detection --> Recognition
    Recognition --> PostProc
```

Sources: [easyocr/easyocr.py:30-579]()

## Reader Class

The `Reader` class serves as the main entry point for EasyOCR. It encapsulates the complete OCR workflow, from model loading to text detection and recognition.

### Initialization and Model Management

When a `Reader` is instantiated, it:
1. Sets up paths for models and user networks
2. Determines the device (CPU/GPU/MPS) based on availability
3. Downloads and validates detection models if needed
4. Downloads and validates recognition models based on specified languages
5. Initializes the text detector and recognizer

```mermaid
sequenceDiagram
    participant Client
    participant Reader as "Reader Class"
    participant Config as "Configuration"
    participant Detector as "Text Detector"
    participant Recognizer as "Text Recognizer"
    
    Client->>Reader: Initialize(lang_list)
    Reader->>Config: Get model information
    Reader->>Reader: Set up model paths
    
    alt Detection model not available locally
        Reader->>Reader: Download detection model
    end
    
    alt Recognition model not available locally
        Reader->>Reader: Download recognition model
    end
    
    Reader->>Detector: Initialize detector
    Reader->>Recognizer: Initialize recognizer
    Reader-->>Client: Return initialized Reader
```

Sources: [easyocr/easyocr.py:30-234]()

### Key Methods

The `Reader` class exposes three primary methods for OCR operations:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `detect` | Detects text regions in an image | Image, thresholds, canvas size, etc. | Lists of horizontal and free-form text boxes |
| `recognize` | Recognizes text from detected regions | Image, text boxes, decoding method, etc. | List of text results with coordinates and confidence |
| `readtext` | Combined detection and recognition | Image, all detection and recognition parameters | List of text results |

Sources: [easyocr/easyocr.py:311-473]()

## OCR Pipeline

The OCR process in EasyOCR consists of several distinct steps that transform an input image into recognized text.

```mermaid
flowchart TD
    Input["Input Image"]
    Preprocess["Preprocess Image"]
    Detect["Detect Text Regions"]
    Group["Group Text Boxes"]
    Extract["Extract Text Regions"]
    Recognize["Recognize Text"]
    PostProcess["Apply Post-Processing"]
    Output["Final Output"]
    
    Input --> Preprocess
    Preprocess --> Detect
    Detect --> Group
    Group --> Extract
    Extract --> Recognize
    Recognize --> PostProcess
    PostProcess --> Output
    
    subgraph "Detection Phase"
        Detect
        Group
    end
    
    subgraph "Recognition Phase"
        Extract
        Recognize
    end
```

Sources: [easyocr/easyocr.py:440-473](), [easyocr/utils.py:450-554]()

### Text Detection

The detection phase identifies areas in the image that contain text:

1. The image is preprocessed (resized, normalized)
2. A detection model (CRAFT or DBNet) generates text regions
3. Text boxes are grouped and sorted based on their positions
4. Horizontal and free-form text regions are separated

The `detect` method returns two lists: horizontal text boxes and free-form text boxes.

Sources: [easyocr/easyocr.py:311-351](), [easyocr/detection.py:24-103]()

### Text Recognition

The recognition phase converts the detected text regions into actual text:

1. Each text region is extracted from the image
2. Text regions are preprocessed for recognition (resized to model height)
3. The recognition model predicts characters for each region
4. Decoding methods (greedy, beam search, word beam search) convert predictions to text

The recognition model's output is a list of text strings with their coordinates and confidence scores.

Sources: [easyocr/easyocr.py:353-438](), [easyocr/utils.py:580-624]()

### Post-Processing

EasyOCR supports several post-processing options:

1. **Paragraph Formation**: Groups text lines into paragraphs based on their spatial relationships
2. **Dictionary Lookup**: Corrects recognized text using a language-specific dictionary
3. **Output Formatting**: Formats results in different ways (standard list, dictionary, JSON)

Sources: [easyocr/utils.py:643-708](), [easyocr/easyocr.py:423-438]()

## Model Architecture

EasyOCR uses a dual-model architecture with separate models for detection and recognition.

```mermaid
graph TD
    subgraph "Detection Models"
        CRAFT["CRAFT Model"]
        DBNet["DBNet Model"]
    end
    
    subgraph "Recognition Models"
        Gen1["Generation 1 Models"]
        Gen2["Generation 2 Models"]
        Custom["Custom Models"]
    end
    
    subgraph "Recognition Networks"
        CNN["CNN Feature Extractor"]
        RNN["Bidirectional RNN"]
        CTC["CTC Layer"]
    end
    
    subgraph "Decoder Methods"
        Greedy["Greedy Decoder"]
        Beam["Beam Search Decoder"]
        WordBeam["Word Beam Search"]
    end
    
    Reader["Reader Class"] --> CRAFT
    Reader --> DBNet
    Reader --> Gen1
    Reader --> Gen2
    Reader --> Custom
    
    Gen1 --> CNN
    Gen2 --> CNN
    CNN --> RNN
    RNN --> CTC
    
    CTC --> Greedy
    CTC --> Beam
    CTC --> WordBeam
```

Sources: [easyocr/easyocr.py:84-233](), [easyocr/config.py:10-168]()

### Detection Models

EasyOCR supports two detection models:

1. **CRAFT** (Character Region Awareness For Text): Detects individual character regions and groups them
2. **DBNet** (Differentiable Binarization): Uses a segmentation approach with an adaptive threshold

The detection model is responsible for generating text region coordinates in the image.

Sources: [easyocr/detection.py:1-103](), [easyocr/easyocr.py:235-268]()

### Recognition Models

Recognition models are categorized into two generations:

1. **Generation 1 Models**: Original models with 512 hidden units
2. **Generation 2 Models**: Improved models with 256 hidden units and better accuracy

The recognition architecture consists of:
- A CNN feature extractor
- A bidirectional RNN (usually LSTM)
- A CTC (Connectionist Temporal Classification) layer for sequence prediction

Sources: [easyocr/easyocr.py:97-167](), [easyocr/easyocr.py:217-233]()

## Configuration System

The configuration system manages model paths, URLs, checksums, and language settings.

```mermaid
graph TD
    subgraph "Configuration System"
        ModelPaths["Model Path Management"]
        LangConfig["Language Configuration"]
        ModelConfig["Model Configuration"]
    end
    
    subgraph "Model Information"
        DetectionInfo["Detection Model Info
        - URLs
        - Filenames
        - MD5 Checksums"]
        
        RecognitionInfo["Recognition Model Info
        - URLs
        - Filenames
        - MD5 Checksums
        - Character Sets"]
    end
    
    subgraph "Language Resources"
        LangLists["Language Lists
        - Latin
        - Arabic
        - Cyrillic, etc."]
        
        CharMaps["Character Mappings"]
    end
    
    ModelPaths --> MODULE_PATH["Environment Variables:
    - EASYOCR_MODULE_PATH
    - MODULE_PATH
    - ~/.EasyOCR/"]
    
    ModelConfig --> DetectionInfo
    ModelConfig --> RecognitionInfo
    
    LangConfig --> LangLists
    LangConfig --> CharMaps
    
    Reader["Reader Class"] --> ModelPaths
    Reader --> ModelConfig
    Reader --> LangConfig
```

Sources: [easyocr/config.py:1-168](), [easyocr/easyocr.py:57-65]()

### Model Storage

Models are stored in a directory defined by the following precedence:

1. User-specified `model_storage_directory`
2. Environment variable `EASYOCR_MODULE_PATH`
3. Environment variable `MODULE_PATH`
4. Default path `~/.EasyOCR/`

The configuration system handles model downloading, path management, and verification using MD5 checksums.

Sources: [easyocr/easyocr.py:57-65](), [easyocr/easyocr.py:235-265]()

### Language Configuration

Language support in EasyOCR is configured through:

1. **Language Lists**: Defines supported languages grouped by script
2. **Character Sets**: Character sets for each language
3. **Recognition Models**: Language-specific recognition models

The system automatically selects appropriate models based on the requested languages during initialization.

Sources: [easyocr/config.py:30-44](), [easyocr/easyocr.py:98-167]()

## Conclusion

EasyOCR's architecture is designed for flexibility and extensibility. The separation of detection and recognition modules allows independent improvement of each component, while the consistent interface through the `Reader` class provides a simple user experience.

The modular design enables:
- Support for multiple languages
- Different detection and recognition models
- Various decoding strategies
- Customizable post-processing

This architecture makes EasyOCR adaptable to a wide range of OCR tasks while maintaining ease of use.

---

