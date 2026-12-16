# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [releasenotes.md](releasenotes.md)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing EasyOCR and configuring it for your environment. For information on using EasyOCR after installation, see [Basic Usage](#3).

## Overview

EasyOCR is a Python package that provides a ready-to-use OCR solution with support for 80+ languages and all popular writing scripts including Latin, Chinese, Arabic, Devanagari, and Cyrillic. This guide covers installation methods, platform-specific considerations, and initial configuration.

## Installation Process Diagram

```mermaid
flowchart TD
    A["Installation Process"] --> B1["pip install (stable)"]
    A --> B2["git install (development)"]
    A --> B3["Docker container"]
    
    B1 --> C["Package Dependencies"]
    B2 --> C
    B3 --> D["Ready to Use"]
    
    C --> C1["Configure PyTorch/CUDA<br>for GPU acceleration"]
    C --> C2["CPU-only setup"]
    
    C1 --> D
    C2 --> D
    
    D --> E["Initialize Reader<br>with languages"]
    E --> F["Model Management<br>(auto-download or manual)"]
    F --> G["Begin OCR operations"]
    
    classDef process fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,C,E,F,G process
```

Sources: [README.md:34-52](), [setup.py:15-34](), [requirements.txt:1-13]()

## Installation Methods

### Standard Installation (Stable Release)

Install the latest stable release using pip:

```bash
pip install easyocr
```

This command installs EasyOCR and all its dependencies as defined in [requirements.txt]().

Sources: [README.md:38-42]()

### Development Version

For the latest features and updates, install directly from the GitHub repository:

```bash
pip install git+https://github.com/JaidedAI/EasyOCR.git
```

Sources: [README.md:44-48]()

### Docker Installation

EasyOCR provides a Dockerfile for containerized deployment:

```bash
# Clone the repository
git clone https://github.com/JaidedAI/EasyOCR.git

# Build and run the Docker container
cd EasyOCR
docker build -t easyocr .
docker run -it easyocr
```

Sources: [README.md:52]()

## Dependencies

EasyOCR requires the following dependencies, which are automatically installed during setup:

| Dependency | Purpose |
|------------|---------|
| torch, torchvision | Deep learning framework |
| opencv-python-headless | Image processing |
| scipy, numpy | Scientific computing |
| Pillow, scikit-image | Image handling |
| python-bidi | Bidirectional text support |
| PyYAML | Configuration file parsing |
| Shapely, pyclipper | Geometry processing for text detection |
| ninja | Used for building DBNet components |

Sources: [requirements.txt:1-13](), [setup.py:7-8]()

## Platform-Specific Considerations

### Windows

On Windows, it's recommended to install PyTorch and torchvision separately before installing EasyOCR:

1. Visit the PyTorch website (https://pytorch.org/)
2. Select your CUDA version (or None for CPU-only)
3. Run the provided installation command
4. Then install EasyOCR

```bash
# Example (adjust based on your requirements):
pip install torch torchvision
pip install easyocr
```

Sources: [README.md:50-50]()

### macOS/Apple Silicon

Since version 1.7.0, EasyOCR officially supports Apple Silicon (M1/M2 chips):

```bash
# Installation should detect Apple Silicon automatically
pip install easyocr
```

Sources: [releasenotes.md:5-7]()

## Package Architecture and Model Management

```mermaid
graph TD
    User["User Application"] --> Reader["easyocr.Reader Class"]
    
    Reader --> Config["Configuration"]
    Config --> ModelDir["model_storage_directory<br>(~/.EasyOCR/model/)"]
    Config --> GPUMode["gpu (True/False)"]
    Config --> LangList["lang_list (e.g. ['en', 'fr'])"]
    Config --> RecogNet["recog_network (e.g. 'standard')"]
    Config --> Quantize["quantize (CPU optimization)"]
    
    Reader --> DetModel["Detection Models"]
    Reader --> RecModel["Recognition Models"]
    
    DetModel --> CRAFT["CRAFT (craft_mlt_25k.pth)"]
    DetModel --> DBNet["DBNet (dbnet18.pt/dbnet50.pt)"]
    
    RecModel --> Gen1["Generation 1 Models"]
    RecModel --> Gen2["Generation 2 Models"]
    
    ModelDir --> AutoDownload["Automatic Download"]
    ModelDir --> ManualDownload["Manual Download"]
    
    classDef core fill:#f5f5f5,stroke:#333,stroke-width:2px
    class Reader,Config,DetModel,RecModel core
```

Sources: [README.md:80-93](), [cli.py:22-33](), [easyocr/__init__.py:1-3]()

## Configuration Options

When initializing the EasyOCR Reader, you can configure these key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lang_list` | List of languages to recognize | Required |
| `gpu` | Use GPU acceleration if available | `True` |
| `model_storage_directory` | Directory for model files | `~/.EasyOCR/model/` |
| `user_network_directory` | Directory for custom network files | `None` |
| `recog_network` | Recognition network to use (e.g., 'standard', 'latin_g1') | 'standard' |
| `download_enabled` | Enable automatic model downloading | `True` |
| `detector` | Initialize text detector module | `True` |
| `recognizer` | Initialize text recognizer module | `True` |
| `verbose` | Print detail/warning information | `True` |
| `quantize` | Use dynamic quantization for CPU inference | `True` |

For example:

```python
import easyocr
reader = easyocr.Reader(
    ['en'],  # Language list
    gpu=False,  # Use CPU
    model_storage_directory='/custom/path/to/models',  # Custom model directory
    quantize=True  # Enable quantization for CPU efficiency
)
```

Sources: [cli.py:5-238](), [README.md:95-99]()

## Model Download and Management

By default, EasyOCR automatically downloads required model files when you create a Reader instance. The models are stored in `~/.EasyOCR/model/` by default.

You can also:
- Download models manually from the [model hub](https://www.jaided.ai/easyocr/modelhub)
- Place them in the model directory
- Specify a custom model directory with `model_storage_directory` parameter

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Reader as "easyocr.Reader"
    participant ModelDir as "Model Directory"
    participant GitHub as "GitHub Release"
    
    User->>Reader: Reader(['en', 'fr'])
    Reader->>ModelDir: Check for required models
    
    alt Models not found locally
        Reader->>GitHub: Download required models
        GitHub->>ModelDir: Store downloaded models
    end
    
    Reader->>ModelDir: Load detection model
    Reader->>ModelDir: Load recognition models
    
    Reader->>User: Return initialized Reader
    
    User->>Reader: readtext(image)
    Reader->>User: Return OCR results
    
    Note over Reader,ModelDir: Models by default stored in ~/.EasyOCR/model/
```

Sources: [README.md:92-93](), [cli.py:22-25]()

## Verifying Installation

To verify that EasyOCR is installed correctly, run this basic test:

```python
import easyocr
reader = easyocr.Reader(['en'])  # This initializes the model
result = reader.readtext('test_image.jpg')
print(result)
```

If successful, this will:
1. Initialize the Reader
2. Download the English model (if not already present)
3. Perform OCR on the specified image
4. Return the recognized text

Sources: [README.md:56-60]()

## Command Line Interface

EasyOCR provides a command-line interface for quick usage:

```bash
easyocr -l en -f image.jpg --detail=1 --gpu=True
```

Use `--help` to see all available options:

```bash
easyocr --help
```

Sources: [cli.py:5-238](), [README.md:103-107]()

## Troubleshooting Common Issues

### CUDA Issues

If you experience GPU-related errors:
- Ensure PyTorch is installed with the correct CUDA version for your GPU
- Try running in CPU mode: `reader = easyocr.Reader(['en'], gpu=False)`

### Model Download Failures

If automatic model downloading fails:
- Check your internet connection
- Download models manually from the model hub
- Place them in the model directory (`~/.EasyOCR/model/` by default)

### Memory Issues

For performance optimization:
- Use quantization for reduced memory footprint on CPU (`quantize=True`)
- Process smaller batches if memory is limited
- On Windows, install PyTorch with the correct CUDA version for your GPU

Sources: [README.md:50-50](), [cli.py:69-74]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide on how to use EasyOCR's core functionality through both its Python API and command-line interface. It covers basic initialization, text recognition, understanding output formats, and common parameters. For advanced customization options, see [Advanced Usage](#8).

## Python API

EasyOCR is designed to be simple to use while providing powerful OCR capabilities. The typical workflow consists of initializing a `Reader` instance with your desired languages and then using the `readtext` method to process images.

### Initializing the Reader

The first step is to import the library and create a `Reader` instance:

```python
import easyocr
reader = easyocr.Reader(['en'])  # English only
```

You can specify multiple languages:

```python
reader = easyocr.Reader(['en', 'fr'])  # English and French
```

The first time you create a `Reader` with a new language, EasyOCR will download the necessary model files automatically.

```mermaid
sequenceDiagram
    participant "User Code" as U
    participant "Reader Class" as R
    participant "Config System" as C
    participant "Model Storage" as M
    
    U->>R: Initialize(languages=['en'])
    R->>C: Get model paths and configurations
    C->>R: Return model info
    
    alt Models not available locally
        R->>M: Download required models
    end
    
    R->>R: Load detection model
    R->>R: Load recognition models
    R->>U: Return initialized Reader
```

**Important initialization parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lang_list` | list | *required* | List of language codes (ISO 639) |
| `gpu` | bool | `True` | Enable GPU support if available |
| `model_storage_directory` | str | `None` | Custom path for model storage |
| `detect_network` | str | `'craft'` | Detection network (`'craft'` or `'dbnet18'`) |
| `recog_network` | str | `'standard'` | Recognition network type |
| `download_enabled` | bool | `True` | Enable automatic model downloading |
| `quantize` | bool | `True` | Enable model quantization for CPU optimization |

Sources: [easyocr/easyocr.py:32-91](), [README.md:54-101]()

### Reading Text from Images

Once the `Reader` is initialized, you can use the `readtext` method to perform OCR on images:

```python
# Path to an image file
result = reader.readtext('image.jpg')

# URL to an image
result = reader.readtext('https://example.com/image.jpg')

# OpenCV/NumPy image
import cv2
image = cv2.imread('image.jpg')
result = reader.readtext(image)
```

```mermaid
flowchart TD
    A["Input Image"] --> B["Reader.readtext()"]
    
    subgraph "EasyOCR Processing Pipeline"
        B --> C["Image Preprocessing"]
        C --> D["Text Detection\n(CRAFT/DBNet)"]
        D --> E["Extract Text Regions"]
        E --> F["Text Recognition\n(CNN+RNN+CTC)"]
        F --> G["Post-processing"]
    end
    
    G --> H["Output Results"]
```

Sources: [easyocr/easyocr.py:440-474](), [README.md:54-101]()

### Understanding the Output

By default, `readtext` returns a list where each element contains:
1. Bounding box coordinates (4 points)
2. Detected text
3. Confidence score

```python
# Default output format (detail=1)
[
    ([[73, 44], [488, 44], [488, 87], [73, 87]], 'Hello World', 0.89),
    ([[71, 102], [492, 102], [492, 145], [71, 145]], 'EasyOCR Demo', 0.75)
]
```

For a simpler output with just the text:

```python
result = reader.readtext('image.jpg', detail=0)
# Output: ['Hello World', 'EasyOCR Demo']
```

You can also get the output in dictionary or JSON format:

```python
result = reader.readtext('image.jpg', output_format='dict')
# Output: [{'boxes': [[73, 44], [488, 44], [488, 87], [73, 87]], 'text': 'Hello World', 'confident': 0.89}, ...]
```

```mermaid
classDiagram
    class "Standard Output Format" {
        List~Tuple~
        +boxes: List~List~int~~
        +text: String
        +confidence: Float
    }
    
    class "Simple Output Format" {
        List~String~
        +text values only
    }
    
    class "Dictionary Output Format" {
        List~Dict~
        +boxes: List~List~int~~
        +text: String
        +confident: Float
    }
    
    class "JSON Output Format" {
        List~String~
        +JSON-serialized dictionaries
    }
    
    "Standard Output Format" <|-- "Simple Output Format" : detail=0
    "Standard Output Format" <|-- "Dictionary Output Format" : output_format='dict'
    "Standard Output Format" <|-- "JSON Output Format" : output_format='json'
```

Sources: [easyocr/easyocr.py:425-438](), [README.md:62-90]()

### Common Parameters

The `readtext` method accepts numerous parameters to customize the OCR process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `decoder` | str | `'greedy'` | Decoding method (`'greedy'`, `'beamsearch'`, `'wordbeamsearch'`) |
| `beamWidth` | int | `5` | Beam width for beam search decoder |
| `batch_size` | int | `1` | Batch size for processing multiple text regions |
| `allowlist` | str | `None` | Characters to include in recognition |
| `blocklist` | str | `None` | Characters to exclude from recognition |
| `detail` | int | `1` | Level of detail in the output (0 or 1) |
| `paragraph` | bool | `False` | Combine results into paragraphs |
| `min_size` | int | `20` | Minimum text box size in pixels |
| `rotation_info` | list | `None` | Angles to try for rotated text (e.g., `[90, 180, 270]`) |
| `text_threshold` | float | `0.7` | Text confidence threshold |
| `link_threshold` | float | `0.4` | Link confidence threshold |
| `canvas_size` | int | `2560` | Maximum image size |
| `mag_ratio` | float | `1.0` | Image magnification ratio |
| `output_format` | str | `'standard'` | Output format (`'standard'`, `'dict'`, `'json'`, `'free_merge'`) |

Sources: [easyocr/easyocr.py:440-474](), [README.md:82-101]()

## Command Line Interface

EasyOCR can also be used from the command line:

```bash
easyocr -l en -f image.jpg --detail=1 --gpu=True
```

The command line interface supports the same parameters as the Python API:

```bash
easyocr -l en fr -f image.jpg --detail=1 --gpu=True --paragraph=True --min_size=10
```

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["EasyOCR CLI"]
    B --> C["Parse Arguments"]
    C --> D["Initialize Reader"]
    D --> E["Process Image"]
    E --> F["Print Results"]
```

Sources: [easyocr/cli.py:5-284](), [README.md:103-107]()

## Separate Detection and Recognition

You can also perform the detection and recognition steps separately:

```python
# Detection only
horizontal_list, free_list = reader.detect(image)

# Recognition only
result = reader.recognize(image, horizontal_list, free_list)
```

This separation is useful when you want to:
1. Apply custom filtering to detected boxes before recognition
2. Process detection results in parallel
3. Implement custom post-processing between detection and recognition

```mermaid
flowchart TD
    A["Input Image"] --> B["reader.detect()"]
    B --> C["horizontal_list, free_list"]
    C --> D["Custom Processing\n(Optional)"]
    D --> E["reader.recognize()"]
    E --> F["OCR Results"]
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:353-438]()

## Processing Multiple Images

For batch processing multiple images with the same size, you can use `readtext_batched`:

```python
images = [image1, image2, image3]  # All images must have the same dimensions
results = reader.readtext_batched(images)
```

This method is more efficient than calling `readtext` on each image individually, especially when using GPU.

Sources: [easyocr/easyocr.py:538-579]()

## Performance Tips

1. **GPU Acceleration**: Use GPU for faster processing if available. EasyOCR automatically detects CUDA and MPS (Apple Silicon).

2. **Model Quantization**: For CPU usage, enable quantization (on by default) to improve speed.

3. **Batch Processing**: Use the `batch_size` parameter to process multiple text regions at once.

4. **Image Sizing**: Large images are automatically resized. Use `canvas_size` to control the maximum dimension.

5. **Memory Management**: The Reader initialization loads models into memory. Create the Reader once and reuse it for multiple images.

```mermaid
graph TD
    subgraph "Performance Optimization"
        A["Enable GPU\n(gpu=True)"] --> E["Improved Speed"]
        B["Use Quantization\n(quantize=True)"] --> E
        C["Batch Processing\n(batch_size>1)"] --> E
        D["Optimize Image Size\n(canvas_size)"] --> E
    end
```

Sources: [easyocr/easyocr.py:68-82](), [README.md:95-99]()

## Complete Example

Here's a complete example that demonstrates the typical usage of EasyOCR:

```python
import easyocr
import cv2
from matplotlib import pyplot as plt

# Initialize the reader with English
reader = easyocr.Reader(['en'], gpu=True)

# Read image
image = cv2.imread('image.jpg')
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# Perform OCR
results = reader.readtext(image)

# Visualize results
for (bbox, text, prob) in results:
    # Get the top-left and bottom-right coordinates
    (top_left, top_right, bottom_right, bottom_left) = bbox
    top_left = tuple(map(int, top_left))
    bottom_right = tuple(map(int, bottom_right))
    
    # Draw the bounding box
    cv2.rectangle(image, top_left, bottom_right, (0, 255, 0), 2)
    
    # Add the text
    cv2.putText(image, text, (top_left[0], top_left[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

# Display the image
plt.figure(figsize=(10, 10))
plt.imshow(image)
plt.title('EasyOCR Result')
plt.axis('off')
plt.show()

# Print detected text
print("Detected Text:")
for (bbox, text, prob) in results:
    print(f"{text} ({prob:.2f})")
```

Sources: [README.md:54-101](), [easyocr/easyocr.py:440-474]()

---

# Page: Core Architecture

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

# Page: Reader Class

# Reader Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The `Reader` class is the primary interface for users of the EasyOCR library. It serves as the entry point for performing optical character recognition (OCR) on images, handling the entire OCR pipeline from image loading, text detection, to text recognition and post-processing. This document details the `Reader` class structure, initialization parameters, methods, and workflow.

For information about the complete OCR pipeline workflow, see [OCR Pipeline](#4.2).

Sources: [easyocr/__init__.py:1-4](), [easyocr/easyocr.py:30-37]()

## Class Overview

The `Reader` class encapsulates both the text detection and recognition models, providing an easy-to-use interface for OCR operations. It supports 80+ languages and multiple writing scripts while hiding the underlying complexity of the OCR process.

```mermaid
classDiagram
    class Reader {
        +device: string
        +model_lang: string
        +model_storage_directory: string
        +user_network_directory: string
        +detector: object
        +recognizer: object
        +converter: object
        +character: list
        +lang_char: string
        +__init__(lang_list, gpu, model_storage_directory, ...)
        +detect(img, min_size, text_threshold, ...)
        +recognize(img_cv_grey, horizontal_list, free_list, ...)
        +readtext(image, decoder, beamWidth, ...)
        +readtext_batched(image, n_width, n_height, ...)
        +getDetectorPath(detect_network)
        +initDetector(detector_path)
        +setDetector(detect_network)
        +setModelLanguage(language, lang_list, list_lang, list_lang_string)
        +getChar(fileName)
        +setLanguageList(lang_list, model)
    }
```

Sources: [easyocr/easyocr.py:30-580]()

## Initialization

The `Reader` class constructor takes several parameters to configure the OCR engine:

```python
reader = easyocr.Reader(
    lang_list=['en', 'fr'],  # List of language codes
    gpu=True,                # Use GPU if available
    model_storage_directory=None,  # Custom model directory
    user_network_directory=None,   # Custom network directory
    detect_network="craft",  # Detection model
    recog_network='standard',  # Recognition model
    download_enabled=True,   # Download models if needed
    detector=True,           # Initialize detector
    recognizer=True,         # Initialize recognizer
    verbose=True,            # Print details
    quantize=True            # Use quantization
)
```

### Initialization Process

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant ModelStorage as "Model Storage"
    participant Detector as "Text Detector"
    participant Recognizer as "Text Recognizer"
    
    User->>Reader: Initialize(lang_list, ...)
    
    Reader->>Reader: Configure device (CPU/GPU/MPS)
    Reader->>Reader: Setup model & network directories
    
    alt Download detector model if needed
        Reader->>ModelStorage: Check if detector model exists
        ModelStorage-->>Reader: Model status
        opt Model missing or corrupt
            Reader->>ModelStorage: Download detector model
        end
    end
    
    Reader->>Reader: Choose recognition model based on languages
    
    alt Download recognition model if needed
        Reader->>ModelStorage: Check if recognition model exists
        ModelStorage-->>Reader: Model status
        opt Model missing or corrupt
            Reader->>ModelStorage: Download recognition model
        end
    end
    
    Reader->>Reader: Load character sets for selected languages
    Reader->>Reader: Load dictionaries for selected languages
    
    opt Initialize detector
        Reader->>Detector: Initialize detector with model path
    end
    
    opt Initialize recognizer
        Reader->>Recognizer: Initialize recognizer with network params
    end
    
    Reader-->>User: Reader instance ready
```

Sources: [easyocr/easyocr.py:32-234]()

### Key Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lang_list` | list | required | List of language codes for OCR. For example, `['en']` for English or `['en', 'ch_sim']` for English and Simplified Chinese. |
| `gpu` | bool or str | `True` | Enable GPU support. Set to `True` to use GPU if available, `False` to use CPU, or a specific device string. |
| `model_storage_directory` | str | `None` | Directory for model storage. If not specified, uses environment variable or default path `~/.EasyOCR/model`. |
| `user_network_directory` | str | `None` | Directory for custom network files. |
| `detect_network` | str | `"craft"` | Detection network to use. Options: `"craft"`, `"dbnet18"`. |
| `recog_network` | str | `"standard"` | Recognition network to use. Can be `"standard"`, a specific model name, or a custom model path. |
| `download_enabled` | bool | `True` | Enable automatic downloading of models. |
| `detector` | bool | `True` | Initialize text detector module. |
| `recognizer` | bool | `True` | Initialize text recognizer module. |
| `verbose` | bool | `True` | Print detailed information and warnings. |
| `quantize` | bool | `True` | Use dynamic quantization for faster CPU inference. |

Sources: [easyocr/easyocr.py:32-53](), [easyocr/cli.py:5-239]()

## System Architecture

The `Reader` class integrates detection and recognition components to form a complete OCR system:

```mermaid
flowchart TB
    subgraph "Reader Class"
        Init["Initialization"]
        Detect["detect() Method"]
        Recognize["recognize() Method"]
        ReadText["readtext() Method"]
        ReadTextBatch["readtext_batched() Method"]
        
        Init --> Detect
        Init --> Recognize
        Detect --> ReadText
        Recognize --> ReadText
        Detect --> ReadTextBatch
        Recognize --> ReadTextBatch
    end
    
    subgraph "Detection Components"
        CRAFT["CRAFT Detector"]
        DBNet["DBNet Detector"]
        BoxGroup["Group Text Boxes"]
    end
    
    subgraph "Recognition Components"
        RecogModel["Recognition Model"]
        Decoder["Text Decoder\n(Greedy/Beam/WordBeam)"]
        PostProcess["Post-Processing"]
    end
    
    subgraph "Resources"
        ModelStorage["Model Storage"]
        CharSets["Character Sets"]
        Dictionaries["Language Dictionaries"]
    end
    
    Detect --> CRAFT
    Detect --> DBNet
    CRAFT --> BoxGroup
    DBNet --> BoxGroup
    
    Recognize --> RecogModel
    RecogModel --> Decoder
    Decoder --> PostProcess
    
    Init --> ModelStorage
    Init --> CharSets
    Init --> Dictionaries
    Recognize --> CharSets
    Recognize --> Dictionaries
```

Sources: [easyocr/easyocr.py:30-580](), [easyocr/recognition.py](), [easyocr/detection.py:1-111]()

## Key Methods

### 1. detect()

The `detect()` method identifies regions of text in an image and returns their coordinates.

```python
horizontal_list, free_list = reader.detect(
    img,                 # Input image
    min_size=20,         # Min text box size
    text_threshold=0.7,  # Text confidence threshold
    low_text=0.4,        # Text low-bound score
    link_threshold=0.4,  # Link confidence threshold
    canvas_size=2560,    # Max image size
    mag_ratio=1.,        # Image magnification ratio
    slope_ths=0.1,       # Maximum slope for merging
    ycenter_ths=0.5,     # Y-center threshold
    height_ths=0.5,      # Height threshold
    width_ths=0.5,       # Width threshold
    add_margin=0.1,      # Margin around boxes
    reformat=True        # Reformat input
)
```

The method returns two lists:
- `horizontal_list`: List of rectangular text boxes defined by [x_min, x_max, y_min, y_max]
- `free_list`: List of quadrilateral text boxes for rotated or perspective text

Sources: [easyocr/easyocr.py:311-351]()

### 2. recognize()

The `recognize()` method extracts text from the regions identified by `detect()`.

```python
result = reader.recognize(
    img_cv_grey,         # Grayscale input image
    horizontal_list,     # Horizontal text boxes
    free_list,           # Free-form text boxes
    decoder='greedy',    # Decoding method
    beamWidth=5,         # Beam width for beam search
    batch_size=1,        # Batch size
    workers=0,           # Number of workers
    allowlist=None,      # Allowed characters
    blocklist=None,      # Blocked characters
    detail=1,            # Detail level of output
    rotation_info=None,  # Rotation angles to try
    paragraph=False,     # Combine result into paragraph
    contrast_ths=0.1,    # Contrast threshold
    adjust_contrast=0.5, # Target contrast level
    filter_ths=0.003,    # Filter threshold
    y_ths=0.5,           # Y threshold for paragraph
    x_ths=1.0,           # X threshold for paragraph
    reformat=True,       # Reformat input
    output_format='standard' # Output format
)
```

Sources: [easyocr/easyocr.py:353-438]()

### 3. readtext()

The `readtext()` method combines detection and recognition in a single call.

```python
result = reader.readtext(
    image,               # Input image (file path, URL, bytes, numpy array)
    decoder='greedy',    # Decoding method
    beamWidth=5,         # Beam width for beam search
    batch_size=1,        # Batch size
    workers=0,           # Number of workers
    allowlist=None,      # Allowed characters
    blocklist=None,      # Blocked characters
    detail=1,            # Detail level of output
    rotation_info=None,  # Rotation angles to try
    paragraph=False,     # Combine result into paragraph
    min_size=20,         # Min text box size
    contrast_ths=0.1,    # Contrast threshold
    adjust_contrast=0.5, # Target contrast level
    filter_ths=0.003,    # Filter threshold
    text_threshold=0.7,  # Text confidence threshold
    # ... additional parameters from detect()
)
```

The output format depends on the `detail` and `output_format` parameters:
- With `detail=0`: Returns a list of extracted text strings
- With `detail=1` and `output_format='standard'`: Returns a list of tuples `(bbox, text, confidence)`
- With `output_format='dict'`: Returns a list of dictionaries `{'boxes': bbox, 'text': text, 'confident': confidence}`
- With `output_format='json'`: Returns a list of JSON strings

Sources: [easyocr/easyocr.py:440-474]()

### 4. readtext_batched()

Similar to `readtext()` but processes multiple images in a batch.

```python
results = reader.readtext_batched(
    image,         # List of images (all must be the same size)
    n_width=None,  # New width for resizing
    n_height=None, # New height for resizing
    # ... same parameters as readtext()
)
```

Sources: [easyocr/easyocr.py:538-579]()

## Support Methods

The `Reader` class includes several helper methods:

### 1. getDetectorPath()

Retrieves the path to the detection model file, downloading it if necessary.

```python
detector_path = reader.getDetectorPath(detect_network)
```

Sources: [easyocr/easyocr.py:235-268]()

### 2. initDetector()

Initializes the detector model from a given path.

```python
detector = reader.initDetector(detector_path)
```

Sources: [easyocr/easyocr.py:270-275]()

### 3. setDetector()

Changes the detector model.

```python
reader.setDetector(detect_network)
```

Sources: [easyocr/easyocr.py:277-279]()

### 4. setModelLanguage()

Sets the model language and validates language compatibility.

```python
reader.setModelLanguage(language, lang_list, list_lang, list_lang_string)
```

Sources: [easyocr/easyocr.py:281-286]()

### 5. getChar()

Gets the character set for a language from a file.

```python
char = reader.getChar(fileName)
```

Sources: [easyocr/easyocr.py:288-293]()

### 6. setLanguageList()

Sets the list of languages for recognition.

```python
reader.setLanguageList(lang_list, model)
```

Sources: [easyocr/easyocr.py:295-309]()

## OCR Process Flow

The full OCR process combines detection, recognition, and post-processing:

```mermaid
flowchart TD
    Input["Input Image"] --> Preprocess["Preprocess Image"]
    Preprocess --> Detect["Text Detection\n(detect method)"]
    
    Detect --> CRAFT["CRAFT Detector"]
    Detect --> DBNet["DBNet Detector"]
    
    CRAFT --> BoxGroup["Group Text Boxes\ngroup_text_box()"]
    DBNet --> BoxGroup
    
    BoxGroup --> HList["Horizontal List"]
    BoxGroup --> FList["Free-form List"]
    
    HList --> ImgList["Extract Image Regions\nget_image_list()"]
    FList --> ImgList
    
    ImgList --> RecogModel["Recognition Model\n(recognize method)"]
    RecogModel --> Decoder["Text Decoder\n(greedy/beam/wordbeam)"]
    
    Decoder --> PP1["Optional Post-Processing"]
    PP1 --> Dict["Dictionary Correction"]
    PP1 --> Para["Paragraph Formation\nget_paragraph()"]
    
    Dict --> Format["Format Results"]
    Para --> Format
    
    Format --> Output["Final Output"]
```

Sources: [easyocr/easyocr.py:440-474](), [easyocr/utils.py:450-708]()

## Language Handling

The `Reader` class supports over 80 languages and can handle multiple languages simultaneously:

```mermaid
flowchart TD
    subgraph "Language Configuration"
        LangList["Language List\ne.g., ['en', 'ch_sim']"]
        ModelSelect["Model Selection"]
        CharSets["Character Sets"]
        Dictionaries["Dictionaries"]
    end
    
    subgraph "Language Families"
        Latin["Latin Scripts\nen, fr, es, etc."]
        CJK["CJK Scripts\nch_sim, ch_tra, ja, ko"]
        Arabic["Arabic Scripts\nar, fa, ur"]
        Cyrillic["Cyrillic Scripts\nru, bg, uk"]
        Indic["Indic Scripts\nhi, ta, bn"]
    end
    
    subgraph "Recognition Models"
        Gen1["Generation 1 Models"]
        Gen2["Generation 2 Models"]
        Custom["Custom Models"]
    end
    
    LangList --> ModelSelect
    ModelSelect --> Gen1
    ModelSelect --> Gen2
    ModelSelect --> Custom
    
    LangList --> Latin
    LangList --> CJK
    LangList --> Arabic
    LangList --> Cyrillic
    LangList --> Indic
    
    Latin --> CharSets
    CJK --> CharSets
    Arabic --> CharSets
    Cyrillic --> CharSets
    Indic --> CharSets
    
    Latin --> Dictionaries
    CJK --> Dictionaries
    Arabic --> Dictionaries
    Cyrillic --> Dictionaries
    Indic --> Dictionaries
    
    CharSets --> Reader["Reader Instance"]
    Dictionaries --> Reader
```

Sources: [easyocr/easyocr.py:106-168](), [easyocr/easyocr.py:295-309]()

## Usage Examples

### Basic Usage

```python
import easyocr

# Initialize the reader with English and French language support
reader = easyocr.Reader(['en', 'fr'])

# Perform OCR on an image
result = reader.readtext('image.jpg')

# Print the results
for (bbox, text, prob) in result:
    print(f'Bounding box: {bbox}')
    print(f'Text: {text}')
    print(f'Confidence: {prob}')
    print('---')
```

### Advanced Usage

```python
# Initialize with specific configuration
reader = easyocr.Reader(
    ['en', 'ch_sim'],         # Languages
    gpu=True,                 # Use GPU if available
    model_storage_directory='./models',  # Custom model directory
    detect_network='dbnet18', # Use DBNet for detection
    quantize=True             # Use quantization for CPU
)

# Read text with paragraph formation
result = reader.readtext(
    'image.jpg',
    decoder='beamsearch',     # Use beam search decoder
    beamWidth=10,             # Beam width
    paragraph=True,           # Combine into paragraphs
    min_size=10,              # Minimum text box size
    contrast_ths=0.2,         # Contrast threshold
    adjust_contrast=0.5,      # Target contrast level
    output_format='dict'      # Return as dictionary
)
```

### Batch Processing

```python
import cv2
import numpy as np

# Load multiple images
images = [
    cv2.imread('image1.jpg'),
    cv2.imread('image2.jpg'),
    cv2.imread('image3.jpg')
]

# Resize to same dimensions
images = [cv2.resize(img, (800, 600)) for img in images]

# Process in batch
results = reader.readtext_batched(
    images,
    n_width=800,           # Target width
    n_height=600,          # Target height
    batch_size=3,          # Process all at once
    workers=2,             # Use 2 workers
    output_format='json'   # Return as JSON
)
```

## Performance Considerations

- **GPU vs. CPU**: Detection and recognition run significantly faster on GPU.
- **Quantization**: For CPU mode, quantization is enabled by default for faster inference.
- **Batch Size**: Use larger batch sizes with GPU for better throughput.
- **Image Size**: Larger images require more memory and processing time.
- **Languages**: Using multiple languages or complex scripts increases processing time.
- **Detection Model**: `craft` is more accurate, while `dbnet18` is typically faster.

For more information on performance optimization, see [Performance Optimization](#8.3).

Sources: [easyocr/easyocr.py:68-82](), [easyocr/easyocr.py:378-407]()

## Summary

The `Reader` class is the main interface for EasyOCR, providing a comprehensive solution for OCR across multiple languages and scripts. It handles the entire pipeline from image loading to text detection, recognition, and post-processing, offering a simple API for developers while maintaining flexibility through numerous configuration options.

The class design allows for easy extension with custom models and supports various deployment scenarios from basic usage to advanced configurations with specific detection and recognition models.

---

# Page: OCR Pipeline

# OCR Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)

</details>



## Purpose and Scope

This page documents the complete Optical Character Recognition (OCR) pipeline in EasyOCR, from image input to text output. It explains each step of the process, how data flows between components, and how the system extracts text from images. For information about the main interface to this pipeline, see [Reader Class](#4.1). For details on the specific detection algorithms, see [Text Detection](#5).

## Pipeline Overview

The EasyOCR pipeline consists of several sequential stages that transform an input image into recognized text. Here's a high-level overview of this process:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess Image"]
    B --> C["Text Detection"]
    C --> D["Group Text Boxes"]
    D --> E["Extract Text Regions"]
    E --> F["Text Recognition"]
    F --> G["Post-Processing"]
    G --> H["Format Results"]
    H --> I["Final Output"]
    
    subgraph "Detection Stage"
    C --> C1["Generate Probability Map"]
    C1 --> C2["Extract Bounding Boxes"]
    C2 --> D
    end
    
    subgraph "Recognition Stage"
    F --> F1["Extract Features (CNN)"]
    F1 --> F2["Sequence Modeling (RNN)"]
    F2 --> F3["Generate Character Probabilities"]
    F3 --> F4["Decode Text (CTC)"]
    end
    
    subgraph "Post-Processing Stage"
    G --> G1["Apply Language Model"]
    G --> G2["Dictionary Correction"]
    G --> G3["Paragraph Formation"]
    G1 --> H
    G2 --> H
    G3 --> H
    end
```

Sources: [easyocr/easyocr.py:440-474](), [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:353-438]()

## Pipeline Entry Point

The main entry point to the OCR pipeline is the `readtext` method in the `Reader` class. This method orchestrates the entire recognition process:

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Detector as "Detection Component"
    participant Recognizer as "Recognition Component"
    participant Postprocess as "Post-Processing"
    
    User->>Reader: readtext(image, parameters)
    Note over Reader: Reformat input image
    Reader->>Detector: detect(img)
    Detector->>Reader: horizontal_list, free_list
    Reader->>Recognizer: recognize(img_cv_grey, horizontal_list, free_list)
    Note over Recognizer: Process each text region
    Recognizer->>Postprocess: Apply optional post-processing
    Postprocess->>Reader: processed text results
    Reader->>User: Return text results
```

Sources: [easyocr/easyocr.py:440-474]()

## Image Preprocessing

The pipeline begins with image preprocessing, which standardizes the input image for later processing steps:

### Input Handling

EasyOCR accepts various input formats:
- File paths (local or URLs)
- Byte streams
- NumPy arrays
- PIL Image objects

The `reformat_input` function handles these formats and converts them to:
1. A color image (`img`) for visualization purposes
2. A grayscale image (`img_cv_grey`) for OCR processing

Sources: [easyocr/utils.py:732-767](), [easyocr/easyocr.py:454]()

## Text Detection

The detection phase identifies regions of text within the input image:

```mermaid
flowchart TD
    A["Input Image"] --> B["Text Detection Model"]
    B --> C["Detection Result"]
    
    subgraph "Detection Models"
    B1["CRAFT Detector"]
    B2["DBNet Detector"]
    end
    
    B --> |"Either"| B1
    B --> |"Or"| B2
    B1 --> C
    B2 --> C
    
    C --> D["Text/Link Score Maps"]
    D --> E["Apply Thresholds"]
    E --> F["Connected Components"]
    F --> G["Filter Components"]
    G --> H["Generate Bounding Boxes"]
    
    H --> I["Horizontal Text Boxes"]
    H --> J["Free-form Text Boxes"]
```

### Detection Process

1. The input image is resized while preserving aspect ratio
2. The detection model (CRAFT or DBNet) generates probability maps for text regions and link regions
3. Thresholds are applied to these maps to identify text components
4. Connected components analysis is performed to group pixels into text regions
5. Bounding boxes are generated for these regions
6. The boxes are divided into horizontal text and free-form (rotated) text

Sources: [easyocr/easyocr.py:311-351](), [easyocr/detection.py:92-110](), [easyocr/craft_utils.py:233-243]()

## Text Box Grouping

After text detection, bounding boxes are grouped into meaningful units:

```mermaid
flowchart TD
    A["Raw Text Boxes"] --> B["Group Similar Height Boxes"]
    B --> C["Group by Vertical Position"]
    C --> D["Merge Adjacent Boxes"]
    D --> E["Add Margins"]
    
    F["Horizontal Text Boxes"] --> G["Ready for Recognition"]
    E --> F
    E --> H["Free-form Text Boxes"]
    H --> G
    
    subgraph "Grouping Parameters"
    P1["slope_ths"]
    P2["ycenter_ths"] 
    P3["height_ths"]
    P4["width_ths"]
    P5["add_margin"]
    end
    
    P1 --> B
    P2 --> C
    P3 --> D
    P4 --> D
    P5 --> E
```

### Grouping Logic

The `group_text_box` function processes detected boxes using several criteria:
1. Text slope analysis: Separate horizontal and non-horizontal text
2. Height similarity: Group boxes with similar heights
3. Vertical proximity: Group boxes at similar vertical positions
4. Horizontal proximity: Merge adjacent boxes that likely form a text line
5. Add margins to ensure complete text capture

Sources: [easyocr/utils.py:450-555](), [easyocr/easyocr.py:339-343]()

## Text Region Extraction

Once text boxes are grouped, each region is extracted and prepared for recognition:

```mermaid
flowchart TD
    A["Grouped Text Boxes"] --> B["Extract Image Region"]
    B --> C["Calculate Aspect Ratio"]
    C --> D["Resize to Model Height"]
    D --> E["Normalize Images"]
    E --> F["Prepare Batch for Recognition"]
    
    subgraph "Region Types"
    G["Horizontal Regions"]
    H["Free-form Regions"] 
    end
    
    G --> B
    H --> B1["Apply Four-Point Transform"]
    B1 --> B
```

### Image Extraction Process

For horizontal text boxes:
1. Direct cropping using coordinates
2. Resize to a fixed height while maintaining aspect ratio
3. Normalize image contrast

For free-form (rotated) text boxes:
1. Apply perspective transformation to "straighten" the text
2. Resize and normalize

Sources: [easyocr/utils.py:580-623](), [easyocr/utils.py:428-448]()

## Text Recognition

The recognition phase processes each extracted text region:

```mermaid
flowchart TD
    A["Extracted Text Regions"] --> B["Feature Extraction (CNN)"]
    B --> C["Sequence Modeling (RNN)"]
    C --> D["Character Probability Matrix"]
    D --> E["Decode Text"]
    
    subgraph "Decoding Methods"
    E1["Greedy Decoding"]
    E2["Beam Search"]
    E3["Word Beam Search"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    
    E1 --> F["Raw Text"]
    E2 --> F
    E3 --> F
    
    F --> G["Language Filtering"]
    G --> H["Recognized Text"]
```

### Recognition Process

1. Each text region is processed through a CNN to extract visual features
2. These features are fed into a bidirectional RNN (LSTM/GRU) to model sequences
3. The output is a probability matrix of each character at each position
4. A decoder converts these probabilities into text:
   - Greedy: Select most probable character at each position
   - Beam Search: Explore multiple probable character sequences
   - Word Beam Search: Use language dictionaries to improve results
5. Language filtering removes characters not in the selected language set

Sources: [easyocr/easyocr.py:384-395](), [easyocr/utils.py:327-344](), [easyocr/utils.py:345-350](), [easyocr/utils.py:352-384]()

## Post-Processing

After recognition, optional post-processing steps can be applied:

```mermaid
flowchart TD
    A["Raw Recognized Text"] --> B["Apply Dictionary"]
    B --> C["Group into Paragraphs"]
    C --> D["Apply Language Direction"]
    D --> E["Format Output"]
    
    subgraph "Paragraph Formation"
    C1["Group by Proximity"]
    C2["Order Text Left-to-Right"]
    C3["Order Text Right-to-Left"]
    end
    
    C --> C1
    C1 --> C2
    C1 --> C3
    
    subgraph "Output Formats"
    E1["Text Only"]
    E2["Text with Bounding Boxes"]
    E3["Text with Confidence"]
    E4["JSON Format"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
```

### Post-Processing Features

1. Dictionary Correction: Match recognized text against language dictionaries
2. Paragraph Formation: Group text boxes into logical paragraphs based on:
   - Proximity of text boxes (x_ths, y_ths parameters)
   - Reading direction (left-to-right or right-to-left)
3. Language Direction: Handle right-to-left languages like Arabic
4. Result Formatting: Format output in various ways based on user preferences

Sources: [easyocr/utils.py:643-708](), [easyocr/easyocr.py:422-437]()

## Complete Pipeline Implementation

The entire OCR pipeline is orchestrated by the `readtext` method:

```mermaid
flowchart LR
    A["readtext Method"] --> B["reformat_input"]
    B --> C["detect"]
    C --> D["get_textbox"]
    D --> E["group_text_box"]
    E --> F["recognize"]
    F --> G["get_image_list"]
    G --> H["get_text"]
    H --> I["Post-processing"]
    I --> J["Result formatting"]
    J --> K["Return results"]
```

### Key Integration Points

1. `readtext` method [easyocr/easyocr.py:440-474]() - The main entry point for OCR processing
2. `detect` method [easyocr/easyocr.py:311-351]() - Handles text detection using the chosen model
3. `recognize` method [easyocr/easyocr.py:353-438]() - Processes detected text regions to extract text
4. `group_text_box` function [easyocr/utils.py:450-555]() - Groups text boxes into logical units
5. `get_image_list` function [easyocr/utils.py:580-623]() - Extracts and prepares text regions for recognition
6. `get_text` function - Performs the actual text recognition (called from the `recognize` method)

Sources: [easyocr/easyocr.py:440-474](), [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:353-438]()

## Pipeline Parameters

The OCR pipeline can be customized with numerous parameters that affect each stage:

| Parameter Category | Parameters | Description |
|-------------------|------------|-------------|
| **Detection** | `text_threshold`, `low_text`, `link_threshold` | Control text confidence thresholds in detection |
| | `canvas_size`, `mag_ratio` | Control detection image size and magnification |
| | `slope_ths`, `ycenter_ths`, `height_ths`, `width_ths` | Control text box grouping behavior |
| | `add_margin` | Add margins to text boxes for better recognition |
| **Recognition** | `batch_size`, `workers` | Control processing parallelization |
| | `decoder`, `beamWidth` | Select decoding algorithm and parameters |
| | `allowlist`, `blocklist` | Filter for specific characters |
| | `contrast_ths`, `adjust_contrast` | Control image contrast adjustments |
| **Post-processing** | `paragraph` | Enable paragraph formation |
| | `x_ths`, `y_ths` | Set thresholds for paragraph formation |
| | `detail` | Control level of detail in output |
| | `output_format` | Set format of returned results |

Sources: [easyocr/easyocr.py:440-474]()

## Pipeline Data Flow Example

Here's an example of how data flows through the pipeline when recognizing text in an image:

```mermaid
sequenceDiagram
    participant Image as "Input Image"
    participant Preprocess as "Preprocessor"
    participant Detector as "Text Detector"
    participant Grouper as "Text Box Grouper"
    participant Extractor as "Region Extractor"
    participant Recognizer as "Text Recognizer"
    participant Postproc as "Post-processor"
    participant Output as "Output"
    
    Image->>Preprocess: Raw image (file/URL/array)
    Preprocess->>Detector: Standardized image arrays
    Detector->>Grouper: Raw text bounding boxes
    Grouper->>Extractor: Grouped text boxes
    Extractor->>Recognizer: Normalized text regions
    Recognizer->>Postproc: Raw recognized text
    Postproc->>Output: Formatted text results
    
    Note over Image,Preprocess: Convert to standardized format
    Note over Preprocess,Detector: Generate text/link probability maps
    Note over Detector,Grouper: Group by position and similarity
    Note over Grouper,Extractor: Extract and normalize regions
    Note over Extractor,Recognizer: Apply CNN+RNN+CTC
    Note over Recognizer,Postproc: Apply dictionaries, form paragraphs
    Note over Postproc,Output: Format as requested (text/JSON/etc)
```

Sources: [easyocr/easyocr.py:440-474](), [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:353-438]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/tjk_char.txt](easyocr/character/tjk_char.txt)
- [easyocr/config.py](easyocr/config.py)
- [easyocr/dict/tjk.txt](easyocr/dict/tjk.txt)

</details>



The Configuration System in EasyOCR provides the centralized mechanism for specifying paths, model parameters, character sets, and language support options. It acts as the foundation that enables EasyOCR to support multiple languages, detection models, and recognition models while keeping the implementation flexible and modular.

## Purpose and Scope

The Configuration System serves several critical functions:

1. Defines the location of model files (both default and custom)
2. Maps languages to their appropriate recognition models
3. Specifies character sets for each supported language
4. Groups languages by script families for resource sharing
5. Provides metadata for downloading models when needed
6. Defines parameters for different detection and recognition models

This page focuses on the configuration structure and organization. For information about using the Reader class that leverages this configuration, see [Reader Class](#4.1). For details on the complete OCR pipeline, see [OCR Pipeline](#4.2).

## Configuration Organization

The Configuration System is primarily defined in the config.py file, which contains path definitions, model configurations, and language groupings.

```mermaid
graph TD
    subgraph "EasyOCR Configuration System"
        ConfigFile["config.py"]
        EnvVars["Environment Variables"]
        PathConfig["Path Configuration"]
        DetectorConfig["Detector Models Configuration"]
        RecognizerConfig["Recognizer Models Configuration"]
        LangGroups["Language Groupings"]
        CharSets["Character Sets"]
    end

    ConfigFile --> PathConfig
    ConfigFile --> DetectorConfig
    ConfigFile --> RecognizerConfig
    ConfigFile --> LangGroups
    ConfigFile --> CharSets
    EnvVars --> PathConfig
    LangGroups --> RecognizerConfig
    CharSets --> RecognizerConfig
```

Sources: [easyocr/config.py:1-211]()

### Path Configuration

EasyOCR uses two primary path variables:

1. `BASE_PATH`: The package installation directory
2. `MODULE_PATH`: The location where model files are stored

The `MODULE_PATH` is determined using the following priority:
1. Environment variable `EASYOCR_MODULE_PATH`
2. Environment variable `MODULE_PATH`
3. Default path: `~/.EasyOCR/`

```mermaid
flowchart TD
    Start["Determine MODULE_PATH"]
    CheckEasyOCR["Check EASYOCR_MODULE_PATH"]
    CheckModule["Check MODULE_PATH"]
    UseDefault["Use ~/.EasyOCR/"]
    
    Start --> CheckEasyOCR
    CheckEasyOCR -- "Exists" --> End["Use as MODULE_PATH"]
    CheckEasyOCR -- "Not Set" --> CheckModule
    CheckModule -- "Exists" --> End
    CheckModule -- "Not Set" --> UseDefault
    UseDefault --> End
```

Sources: [easyocr/config.py:5-8]()

## Model Configuration

The configuration system defines two types of models:

1. Detection models - Responsible for locating text in images
2. Recognition models - Responsible for reading the detected text

### Detection Models

Detection models are specified in the `detection_models` dictionary with metadata for each supported model:

| Model ID | Filename | Description |
|----------|----------|-------------|
| craft | craft_mlt_25k.pth | CRAFT text detector |
| dbnet18 | pretrained_ic15_res18.pt | DBNet with ResNet-18 backbone |
| dbnet50 | pretrained_ic15_res50.pt | DBNet with ResNet-50 backbone |

Each model entry includes:
- `filename`: The model file name
- `url`: Download URL for retrieving the model
- `md5sum`: Checksum for verification

Sources: [easyocr/config.py:11-27]()

### Recognition Models

Recognition models are organized in a two-level structure:
1. Generation level (`gen1` or `gen2`)
2. Language-specific models within each generation

```mermaid
graph TD
    subgraph "Recognition Models Configuration"
        RecModels["recognition_models"]
        
        Gen1["gen1"]
        Gen2["gen2"]
        
        RecModels --> Gen1
        RecModels --> Gen2
        
        Gen1 --> LatinG1["latin_g1"]
        Gen1 --> ZhTraG1["zh_tra_g1"]
        Gen1 --> ZhSimG1["zh_sim_g1"]
        Gen1 --> JapaneseG1["japanese_g1"]
        Gen1 --> KoreanG1["korean_g1"]
        Gen1 --> ThaiG1["thai_g1"]
        Gen1 --> DevanagariG1["devanagari_g1"]
        Gen1 --> CyrillicG1["cyrillic_g1"]
        Gen1 --> ArabicG1["arabic_g1"]
        Gen1 --> TamilG1["tamil_g1"]
        Gen1 --> BengaliG1["bengali_g1"]
        
        Gen2 --> EnglishG2["english_g2"]
        Gen2 --> LatinG2["latin_g2"]
        Gen2 --> ZhSimG2["zh_sim_g2"]
        Gen2 --> JapaneseG2["japanese_g2"]
        Gen2 --> KoreanG2["korean_g2"]
        Gen2 --> TeluguG2["telugu_g2"]
        Gen2 --> KannadaG2["kannada_g2"]
        Gen2 --> CyrillicG2["cyrillic_g2"]
    end
```

Each recognition model includes:
- `filename`: The model file name
- `model_script`: The script/language the model supports
- `url`: Download URL for retrieving the model
- `md5sum`: Checksum for verification
- `characters`: Full character set recognized by the model
- `symbols`: Subset of common symbols supported by the model

Sources: [easyocr/config.py:53-209]()

## Language Support Organization

Languages are grouped by script families to efficiently share resources and models:

```mermaid
graph LR
    subgraph "Language Groupings"
        All["all_lang_list"]
        
        Latin["latin_lang_list"]
        Arabic["arabic_lang_list"]
        Bengali["bengali_lang_list"]
        Cyrillic["cyrillic_lang_list"]
        Devanagari["devanagari_lang_list"]
        Other["other_lang_list"]
        
        All --> Latin
        All --> Arabic
        All --> Bengali
        All --> Cyrillic
        All --> Devanagari
        All --> Other
    end
```

The language lists include:

1. `latin_lang_list`: Languages using Latin script (e.g., English, French, Spanish) - 41 languages
2. `arabic_lang_list`: Languages using Arabic script (e.g., Arabic, Persian) - 4 languages
3. `bengali_lang_list`: Languages using Bengali script - 3 languages
4. `cyrillic_lang_list`: Languages using Cyrillic script (e.g., Russian, Ukrainian) - 17 languages
5. `devanagari_lang_list`: Languages using Devanagari script (e.g., Hindi) - 13 languages
6. `other_lang_list`: Other languages with unique scripts (e.g., Thai, Chinese, Japanese) - 8 languages

These groupings determine which character sets and models are used for different languages.

Sources: [easyocr/config.py:30-43]()

## Character Sets and Separators

Character sets define the symbols that each model can recognize. The configuration includes:

1. Full character sets for each language model
2. Symbol subsets (common characters) for each model
3. Separator characters for specific languages

```mermaid
graph TD
    subgraph "Character Configuration"
        CharSets["Character Sets"]
        Symbols["Symbol Subsets"]
        Separators["Separator Characters"]
        
        RecModel["Recognition Model"]
        
        CharSets --> RecModel
        Symbols --> RecModel
        Separators --> RecModel
    end
```

Separator characters are special characters used to handle joining/separation in specific languages:

| Language | Separator Characters |
|----------|---------------------|
| Thai | \xa2, \xa3 |
| English | \xa4, \xa5 |

These characters are collected in the `separator_char` list and used by the recognition models.

Sources: [easyocr/config.py:44-51](), [easyocr/character/tjk_char.txt:1-89]()

## Configuration Usage Flow

The Configuration System provides the foundation for the Reader class to determine which models to load, where to find them, and what parameters to use.

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Config as "Configuration System"
    participant Storage as "Module Path Storage"
    participant Download as "Model Downloader"
    
    User->>Reader: Initialize(languages=["en", "fr"])
    Reader->>Config: Get configuration for languages
    Config->>Reader: Return relevant model configurations
    Reader->>Storage: Check if models exist locally
    alt Models missing
        Storage->>Reader: Model not found
        Reader->>Download: Request model download
        Download->>Storage: Save downloaded model
    end
    Reader->>Storage: Load models using configuration paths
    Reader->>User: Ready for OCR
```

When the Reader class is initialized:

1. It receives a list of languages from the user
2. It consults the configuration system to determine which models are needed
3. It checks if the required model files exist in the MODULE_PATH
4. If needed, it downloads the models using URLs from the configuration
5. It loads the appropriate detection and recognition models based on configuration

Sources: [easyocr/config.py:1-211]()

## Model Generation Differences

EasyOCR supports multiple generations of models with different characteristics:

| Generation | Features | Supported Languages | Character Support |
|------------|----------|---------------------|-------------------|
| Generation 1 | Original models | Wide language coverage | Basic character sets |
| Generation 2 | Improved accuracy and speed | Growing language support | Enhanced character sets, better symbol support |

The configuration system handles the differences between model generations transparently, allowing users to benefit from improvements without changing their code.

```mermaid
graph TD
    subgraph "Model Generation Management"
        Reader["Reader Class"]
        Config["Configuration System"]
        ModelSelection["Model Selection Logic"]
        
        Reader -->|"Requests models"| Config
        Config -->|"Provides model specifications"| ModelSelection
        ModelSelection -->|"Selects Gen1 or Gen2 model"| Reader
    end
```

Sources: [easyocr/config.py:53-209]()

## Customizing Configuration

While the Configuration System provides default settings, users can override aspects of the configuration when initializing the Reader:

```python
reader = Reader(
    lang_list=['en', 'fr'],
    model_storage_directory='/custom/path/to/models',
    user_network_directory='/custom/path/to/user/models',
    download_enabled=False
)
```

This flexibility allows users to:
1. Specify custom model storage locations
2. Use custom-trained models
3. Control when models are downloaded
4. Override default behavior

The Reader class interfaces with the Configuration System to handle these customizations while maintaining compatibility with the core system.

Sources: [easyocr/config.py:1-211]()

## Summary

The Configuration System is the foundation that enables EasyOCR's flexibility and extensibility. By centralizing paths, model specifications, language groupings, and character sets, it provides a consistent interface for the rest of the system to access resources. This design allows EasyOCR to support a wide range of languages and models while maintaining a simple user interface.

The modular approach to configuration also facilitates future expansion, as new languages, detection methods, and recognition models can be added by extending the configuration structures without changing the core code.

---

# Page: Text Detection

# Text Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/DBNet/DBNet.py](easyocr/DBNet/DBNet.py)
- [easyocr/DBNet/README.md](easyocr/DBNet/README.md)
- [easyocr/DBNet/assets/ops/dcn/functions/deform_conv.py](easyocr/DBNet/assets/ops/dcn/functions/deform_conv.py)
- [easyocr/DBNet/assets/ops/dcn/functions/deform_pool.py](easyocr/DBNet/assets/ops/dcn/functions/deform_pool.py)
- [easyocr/DBNet/assets/ops/dcn/setup.py](easyocr/DBNet/assets/ops/dcn/setup.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/detection_db.py](easyocr/detection_db.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/scripts/compile_dbnet_dcn.py](easyocr/scripts/compile_dbnet_dcn.py)
- [easyocr/utils.py](easyocr/utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the text detection capabilities in EasyOCR. Text detection is the critical first step in the OCR pipeline, responsible for identifying and localizing text regions within input images before passing them to the recognition module. For information about the text recognition process, see [Text Recognition](#6).

## Supported Detection Methods

EasyOCR implements two different text detection algorithms:

1. **CRAFT** (Character Region Awareness For Text detection) - The default method
2. **DBNet** (Differentiable Binarization Network) - An alternative method with different characteristics

```mermaid
flowchart LR
    A["Input Image"] --> B["Text Detection"]
    B --> C["Text Recognition"]
    B --> |"CRAFT"| D["Character Region Scores + Affinity Scores"]
    B --> |"DBNet"| E["Probability Heatmap Segmentation"]
    D --> F["Text Bounding Boxes"]
    E --> F
    F --> C
    C --> G["Text Output"]
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/detection.py:1-110](), [easyocr/detection_db.py:1-220]()

## Detection Process Flow

The text detection process follows a common flow regardless of the detection method used:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Reader as "Reader Class"
    participant Detector as "Detector (CRAFT/DBNet)"
    participant Utils as "Utility Functions"

    User->>Reader: readtext(image)
    Reader->>Reader: reformat_input(image)
    Reader->>Reader: detect(img)
    
    alt CRAFT Detection
        Reader->>Detector: get_textbox(CRAFT parameters)
        Detector->>Detector: test_net()
        Detector->>Detector: getDetBoxes()
    else DBNet Detection
        Reader->>Detector: get_textbox(DBNet parameters)
        Detector->>Detector: test_net()
        Detector->>Detector: hmap2bbox()
    end
    
    Detector-->>Reader: text_box_list
    Reader->>Utils: group_text_box(text_box_list)
    Utils-->>Reader: horizontal_list, free_list
    Reader->>Reader: recognize()
    Reader-->>User: Return results
```

Sources: [easyocr/easyocr.py:440-474](), [easyocr/utils.py:450-555]()

## CRAFT Detection

CRAFT is the default detection method in EasyOCR. It generates two types of feature maps:

1. **Region Score Map**: Indicates the presence of individual characters
2. **Affinity Score Map**: Indicates connections between characters

These maps are then processed to identify text regions with high confidence.

```mermaid
flowchart TD
    A["Input Image"] --> B["Resize (resize_aspect_ratio)"]
    B --> C["Normalize (normalizeMeanVariance)"]
    C --> D["CRAFT CNN Model"]
    D --> E1["Region Score Map"]
    D --> E2["Affinity Score Map"]
    E1 --> F["getDetBoxes"]
    E2 --> F
    F --> G["adjustResultCoordinates"]
    G --> H["Text Bounding Boxes"]
```

Sources: [easyocr/detection.py:24-72](), [easyocr/craft_utils.py:20-251]()

### Key Components

- **Model Class**: `CRAFT` network architecture 
- **Detection Function**: `get_textbox` coordinates the detection process
- **Box Processing**: `getDetBoxes` converts score maps to text boxes, and `adjustResultCoordinates` scales them to the original image dimensions

## DBNet Detection

DBNet approaches text detection as a segmentation problem, producing a probability map that classifies each pixel as either text or non-text.

```mermaid
flowchart TD
    A["Input Image"] --> B["resize_image (multiple of 32)"]
    B --> C["normalize_image"]
    C --> D["DBNet Model (ResNet18/50 + DCN)"]
    D --> E["Probability Heatmap"]
    E --> F["binarize (thresholding)"]
    F --> G["hmap2bbox (contour extraction)"]
    G --> H1["boxes_batch"]
    G --> H2["scores_batch"]
    H1 --> I["Text Bounding Boxes"]
    H2 --> I
```

Sources: [easyocr/detection_db.py:15-220](), [easyocr/DBNet/DBNet.py:20-729]()

### Key Components

- **DBNet Class**: Main class that handles the detection process
- **Backbone Options**: 
  - `resnet18`: Faster processing (default for DBNet)
  - `resnet50`: Higher accuracy but slower
- **DCN Operations**: Deformable Convolution Network operators that require compilation for the target platform (CPU or CUDA)

### Special Requirements

DBNet requires compiled DCN operators to function:

- CPU version requires a GCC compiler > 4.9
- CUDA version requires GCC > 4.9 and CUDA Developer Toolkit > 9.0

The operators can be compiled just-in-time (JIT) when first used or ahead-of-time (AoT) using the provided setup script.

Sources: [easyocr/DBNet/README.md:1-172](), [easyocr/scripts/compile_dbnet_dcn.py:1-84]()

## Configuring the Detection Method

When initializing the `Reader` class, you can specify the detection method:

```python
# Using default CRAFT detector
reader = easyocr.Reader(['en'])

# Using DBNet detector
reader = easyocr.Reader(['en'], detect_network='dbnet18')
```

The detection method is set through the `detect_network` parameter in the `Reader` constructor:

```python
def __init__(self, lang_list, gpu=True, model_storage_directory=None,
             user_network_directory=None, detect_network="craft", 
             recog_network='standard', download_enabled=True, 
             detector=True, recognizer=True, verbose=True, 
             quantize=True, cudnn_benchmark=False):
```

Sources: [easyocr/easyocr.py:32-75](), [easyocr/easyocr.py:235-268]()

## Detection Parameters

Both detection methods share common parameters, and some are method-specific:

| Parameter | Description | Default | Applicable To |
|-----------|-------------|---------|---------------|
| `text_threshold` | Threshold for text confidence | 0.7 | Both |
| `link_threshold` | Threshold for link confidence | 0.4 | CRAFT |
| `low_text` | Lower bound for text confidence | 0.4 | Both |
| `canvas_size` | Resizing dimension for detection | 2560 | Both |
| `mag_ratio` | Image magnification ratio | 1.0 | Both |
| `slope_ths` | Slope threshold for merging boxes | 0.1 | Post-processing |
| `ycenter_ths` | Y-center threshold for merging | 0.5 | Post-processing |
| `height_ths` | Height threshold for merging | 0.5 | Post-processing |
| `width_ths` | Width threshold for merging | 0.5 | Post-processing |
| `add_margin` | Margin added to text boxes | 0.1 | Post-processing |
| `threshold` | General threshold | 0.2 | DBNet |
| `bbox_min_score` | Minimum score for a bounding box | 0.2 | Both |
| `bbox_min_size` | Minimum size for a bounding box | 3 | Both |
| `max_candidates` | Maximum number of candidates | 0 | DBNet |

These parameters can be tuned when calling the `readtext()` method to optimize detection performance for specific images.

Sources: [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:440-474]()

## Text Box Grouping

After initial detection, the `group_text_box()` function processes the detected regions to organize them into:

1. **Horizontal List**: Text in horizontal orientation
2. **Free List**: Text in arbitrary orientations

```mermaid
flowchart TD
    A["Detected Text Boxes"] --> B["Categorize by Slope"]
    B --> C1["Horizontal Text"]
    B --> C2["Free-form Text"]
    C1 --> D["Group by Y-center"]
    D --> E["Merge by Width & Height"]
    E --> F["Add Margins"]
    C2 --> G["Process as Polygons"]
    F --> H["Horizontal List"]
    G --> I["Free List"]
```

The grouping process considers several geometric properties:
- Slope between top and bottom edges (`slope_ths`)
- Vertical center positions (`ycenter_ths`)
- Height ratio between boxes (`height_ths`)
- Width-to-height relationship (`width_ths`)

Sources: [easyocr/utils.py:450-555]()

## Integration with OCR Pipeline

The text detection module integrates with the overall OCR pipeline:

```mermaid
flowchart LR
    A["Input Image"] --> B["detect()"]
    B --> C["horizontal_list, free_list"]
    C --> D["get_image_list()"]
    D --> E["Image crops"]
    E --> F["recognize()"]
    F --> G["Post-process"]
    G --> H["Final Results"]
    
    subgraph "Text Detection"
        B
        C
    end
    
    subgraph "Region Extraction"
        D
        E
    end
    
    subgraph "Text Recognition"
        F
    end
```

The `detect()` method returns two lists of bounding boxes:
- `horizontal_list`: Text regions in horizontal orientation
- `free_list`: Text regions in arbitrary orientations

These lists are used by `get_image_list()` to extract the text regions from the original image, which are then passed to the recognition module.

Sources: [easyocr/easyocr.py:353-377](), [easyocr/utils.py:580-623]()

## Performance Considerations

### Model Selection

| Detector | Memory Usage | Speed | Best For |
|----------|--------------|-------|----------|
| CRAFT | Lower | Moderate | General purpose, limited resources |
| DBNet (ResNet18) | Moderate | Moderate | Better handling of complex layouts |
| DBNet (ResNet50) | High | Slower | Highest accuracy with ample resources |

### Optimization Techniques

- **Quantization**: When `quantize=True` (default), models are quantized to int8 precision on CPU
- **GPU Acceleration**: When `gpu=True` (default) and a GPU is available, computation is offloaded to the GPU
- **Canvas Size**: Reducing `canvas_size` improves speed at the cost of potential accuracy for small text
- **Parameters**: Adjusting `text_threshold` and related parameters can balance between accuracy and speed

Sources: [easyocr/easyocr.py:76-90](), [easyocr/detection.py:74-90](), [easyocr/detection_db.py:105-146]()

## Example Detection Process

When a user calls `reader.readtext()`, the following steps occur for text detection:

1. The input image is reformatted and normalized
2. The `detect()` method is called with the configured parameters
3. The appropriate detection model (CRAFT or DBNet) processes the image
4. Text regions are identified and organized into horizontal and free-form lists
5. These regions are passed to the recognition module for text extraction

Sources: [easyocr/easyocr.py:440-474]()

## Conclusion

The Text Detection module in EasyOCR offers two powerful algorithms for identifying text regions in images. CRAFT provides robust general-purpose detection, while DBNet offers an alternative approach that may perform better for certain types of images. By understanding and configuring the available parameters, users can optimize the detection process for their specific needs.

For information about the subsequent text recognition stage, see [Text Recognition](#6).

---

# Page: CRAFT Detection

# CRAFT Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)
- [trainer/craft/.gitignore](trainer/craft/.gitignore)
- [trainer/craft/README.md](trainer/craft/README.md)
- [trainer/craft/config/syn_train.yaml](trainer/craft/config/syn_train.yaml)
- [trainer/craft/data_root_dir/folder.txt](trainer/craft/data_root_dir/folder.txt)
- [trainer/craft/exp/folder.txt](trainer/craft/exp/folder.txt)
- [trainer/craft/trainSynth.py](trainer/craft/trainSynth.py)

</details>



This document provides technical details on the CRAFT (Character Region Awareness For Text detection) detection algorithm implementation in EasyOCR. CRAFT is one of the primary text detection methods available in EasyOCR alongside DBNet (for information about DBNet detection, see [DBNet Detection](#5.2)).

## Overview

CRAFT is a state-of-the-art text detection algorithm that uses character region scores and character affinity scores to identify text regions in images. It excels at detecting text of various sizes, orientations, and languages by focusing on character-level regions rather than word-level features.

```mermaid
flowchart TD
    subgraph "CRAFT Detection Pipeline"
        IMG["Input Image"] --> RESIZE["Resize Image with Aspect Ratio"]
        RESIZE --> NORM["Normalize Image"]
        NORM --> VGG["VGG16 Backbone"]
        VGG --> FEATURE["Feature Maps"]
        FEATURE --> REGION["Region Score Map"]
        FEATURE --> AFFINITY["Affinity Score Map"]
        REGION --> THRESH["Thresholding"]
        AFFINITY --> THRESH
        THRESH --> COMP["Connected Components"]
        COMP --> BOX["Bounding Box Generation"]
        BOX --> POLY["Optional Polygon Refinement"]
        POLY --> OUTPUT["Output Coordinates"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [easyocr/detection.py:24-72](), [easyocr/craft_utils.py:20-85]()

## Integration with EasyOCR

CRAFT is integrated into EasyOCR as one of the available detection engines. When a user initializes the EasyOCR Reader, they can specify which detection method to use.

```mermaid
flowchart LR
    subgraph "EasyOCR Detection Integration"
        USER["User"] -->|"Reader(detect_network='craft')"| READER["Reader Class"]
        READER -->|"getDetectorPath()"| PATH["Detector Path"]
        PATH -->|"Downloads model if needed"| MODEL_FILE["craft_mlt_25k.pth"]
        MODEL_FILE -->|"initDetector()"| DETECTOR["CRAFT Detector"]
        DETECTOR -->|"get_textbox()"| TEXTBOXES["Text Boxes"]
        READER -->|"detect()"| RESULT["Detection Result"]
        TEXTBOXES --> RESULT
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [easyocr/easyocr.py:235-246](), [easyocr/easyocr.py:311-351]()

## Core Components

### CRAFT Model

The CRAFT model is a fully convolutional neural network based on a VGG16 backbone. It outputs two probability maps:

1. **Region score map**: Indicates the probability of each pixel being part of a text character
2. **Affinity score map**: Represents the affinity between adjacent characters

```mermaid
flowchart TD
    subgraph "CRAFT Model Architecture"
        INPUT["Input Image"] --> VGG16["VGG16 Backbone"]
        VGG16 --> FEATURES["Feature Maps"]
        FEATURES --> UPCONV["Upsampling Convolutions"]
        UPCONV --> OUTPUT["Output Heads"]
        OUTPUT --> REGION["Region Score Map"]
        OUTPUT --> AFFINITY["Affinity Score Map"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [easyocr/detection.py:74-90]()

### Detection Process

The detection process in CRAFT involves several steps:

1. **Image preprocessing**: Resize and normalize the input image
2. **Forward pass**: Run the image through the CRAFT model to get region and link score maps
3. **Post-processing**: Apply thresholds to the score maps and extract connected components
4. **Bounding box generation**: Create bounding boxes or polygons around detected text regions
5. **Coordinate adjustment**: Adjust coordinates to match the original image dimensions

```mermaid
sequenceDiagram
    participant IMG as Input Image
    participant CRAFT as CRAFT Model
    participant POST as Post Processing
    participant OUT as Output

    IMG->>CRAFT: resize_aspect_ratio()
    IMG->>CRAFT: normalizeMeanVariance()
    CRAFT->>CRAFT: Forward Pass
    CRAFT->>POST: score_text, score_link
    POST->>POST: getDetBoxes()
    POST->>POST: adjustResultCoordinates()
    POST->>OUT: Bounding Boxes/Polygons
```

Sources: [easyocr/detection.py:24-72](), [easyocr/craft_utils.py:233-251]()

## Key Parameters

The CRAFT detector in EasyOCR can be customized with several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `text_threshold` | 0.7 | Threshold for text confidence score |
| `link_threshold` | 0.4 | Threshold for link confidence score |
| `low_text` | 0.4 | Threshold for text lower bound |
| `canvas_size` | 2560 | Size of the processing canvas |
| `mag_ratio` | 1.0 | Magnification ratio for resizing |
| `poly` | False | Whether to output polygons instead of rectangles |

Sources: [easyocr/easyocr.py:311-335]()

## Implementation Details

### Model Loading

The CRAFT detector is loaded using the `get_detector` function which initializes the model with pre-trained weights. The model can be quantized for CPU usage to improve performance.

```python
def get_detector(trained_model, device='cpu', quantize=True, cudnn_benchmark=False):
    # Initialize CRAFT network
    net = CRAFT()
    
    # Load weights based on device
    if device == 'cpu':
        net.load_state_dict(copyStateDict(torch.load(trained_model, map_location=device)))
        if quantize:
            # Quantize model for CPU performance
            torch.quantization.quantize_dynamic(net, dtype=torch.qint8, inplace=True)
    else:
        net.load_state_dict(copyStateDict(torch.load(trained_model, map_location=device)))
        net = torch.nn.DataParallel(net).to(device)
        cudnn.benchmark = cudnn_benchmark
    
    # Set to evaluation mode
    net.eval()
    return net
```

Sources: [easyocr/detection.py:74-90]()

### Text Box Extraction

The `get_textbox` function extracts text boxes from an image using the CRAFT detector:

```python
def get_textbox(detector, image, canvas_size, mag_ratio, text_threshold, link_threshold, 
                low_text, poly, device, optimal_num_chars=None, **kwargs):
    # Run test_net to get bounding boxes and polygons
    bboxes_list, polys_list = test_net(canvas_size, mag_ratio, detector,
                                     image, text_threshold,
                                     link_threshold, low_text, poly,
                                     device, estimate_num_chars)
    
    # Process results
    result = []
    for polys in polys_list:
        single_img_result = []
        for box in polys:
            poly = np.array(box).astype(np.int32).reshape((-1))
            single_img_result.append(poly)
        result.append(single_img_result)
    
    return result
```

Sources: [easyocr/detection.py:92-110]()

## Post-Processing

CRAFT generates region and affinity score maps which are then processed to extract text regions:

1. **Thresholding**: Apply thresholds to both maps
2. **Connected Components**: Extract connected components from the combined maps
3. **Filtering**: Remove small regions and those with low confidence
4. **Box Generation**: Create bounding boxes or polygons around each region
5. **Refinement**: Optionally refine polygons to better fit text contours

```mermaid
flowchart TD
    subgraph "CRAFT Post-Processing"
        REGION["Region Score Map"] --> THRESH1["Thresholding (text_threshold)"]
        AFFINITY["Affinity Score Map"] --> THRESH2["Thresholding (link_threshold)"]
        THRESH1 --> COMBINE["Combine Maps"]
        THRESH2 --> COMBINE
        COMBINE --> CC["Connected Components"]
        CC --> FILTER["Filter Components"]
        FILTER --> BOXES["Generate Boxes"]
        BOXES -->|"poly=True"| POLYREF["Polygon Refinement"]
        BOXES -->|"poly=False"| OUTPUT["Output Coordinates"]
        POLYREF --> OUTPUT
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [easyocr/craft_utils.py:20-85](), [easyocr/craft_utils.py:233-251]()

### Box Extraction Algorithm

The core algorithm for extracting text boxes is implemented in `getDetBoxes_core`:

1. Apply thresholds to the text and link score maps
2. Combine the thresholded maps
3. Find connected components in the combined map
4. For each component:
   - Filter by size
   - Check if maximum score is above text threshold
   - Create a segmentation map
   - Dilate the segmentation map
   - Find the minimum area rectangle around the component
   - Format and store the box coordinates

Sources: [easyocr/craft_utils.py:20-85]()

### Polygon Refinement

When `poly=True`, CRAFT refines bounding boxes into more precise polygons using the `getPoly_core` function:

1. Warp each box to a rectangular region
2. Find contours of the text region
3. Identify top and bottom boundaries
4. Create pivot points along the text contour
5. Refine polygon points based on character height
6. Transform back to original image coordinates

Sources: [easyocr/craft_utils.py:87-231]()

## Training CRAFT Models

EasyOCR includes tools for training custom CRAFT models. The training process typically involves:

1. Pre-training on SynthText dataset
2. Fine-tuning on real data (e.g., ICDAR 2015)

```mermaid
flowchart LR
    subgraph "CRAFT Training Process"
        SYNTH["SynthText Dataset"] --> PRETRAIN["Pre-training"]
        PRETRAIN --> CHECKPOINT["Model Checkpoint"]
        CHECKPOINT --> FINETUNE["Fine-tuning"]
        REAL["Real Dataset (ICDAR)"] --> FINETUNE
        FINETUNE --> FINAL["Final Model"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [trainer/craft/README.md:80-90](), [trainer/craft/trainSynth.py:117-332]()

### Training Configuration

Training CRAFT models can be customized with various parameters through YAML configuration files. Key training parameters include:

| Parameter | Description |
|-----------|-------------|
| `backbone` | Network backbone (usually VGG) |
| `batch_size` | Training batch size |
| `lr` | Learning rate |
| `loss` | Loss function version (2 or 3) |
| `amp` | Whether to use Automatic Mixed Precision |
| `gauss_sigma` | Gaussian sigma for ground truth generation |

Sources: [trainer/craft/config/syn_train.yaml:9-54]()

## Conclusion

CRAFT is a powerful text detection algorithm that forms an essential part of the EasyOCR pipeline. It uses character region awareness to accurately detect text of various sizes, orientations, and languages. The implementation in EasyOCR allows for easy customization through parameters and supports both CPU and GPU execution with optimizations like quantization for better performance.

For more information about how CRAFT fits into the overall OCR process, see [OCR Pipeline](#4.2).

---

# Page: DBNet Detection

# DBNet Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/DBNet/DBNet.py](easyocr/DBNet/DBNet.py)
- [easyocr/DBNet/README.md](easyocr/DBNet/README.md)
- [easyocr/DBNet/assets/ops/dcn/functions/deform_conv.py](easyocr/DBNet/assets/ops/dcn/functions/deform_conv.py)
- [easyocr/DBNet/assets/ops/dcn/functions/deform_pool.py](easyocr/DBNet/assets/ops/dcn/functions/deform_pool.py)
- [easyocr/DBNet/assets/ops/dcn/setup.py](easyocr/DBNet/assets/ops/dcn/setup.py)
- [easyocr/DBNet/assets/ops/dcn/src/deform_conv_cpu.cpp](easyocr/DBNet/assets/ops/dcn/src/deform_conv_cpu.cpp)
- [easyocr/DBNet/assets/ops/dcn/src/deform_conv_cpu_kernel.cpp](easyocr/DBNet/assets/ops/dcn/src/deform_conv_cpu_kernel.cpp)
- [easyocr/DBNet/assets/ops/dcn/src/deform_conv_cpu_kernel.h](easyocr/DBNet/assets/ops/dcn/src/deform_conv_cpu_kernel.h)
- [easyocr/DBNet/assets/ops/dcn/src/deform_pool_cpu.cpp](easyocr/DBNet/assets/ops/dcn/src/deform_pool_cpu.cpp)
- [easyocr/DBNet/assets/ops/dcn/src/deform_pool_cpu_kernel.cpp](easyocr/DBNet/assets/ops/dcn/src/deform_pool_cpu_kernel.cpp)
- [easyocr/DBNet/assets/ops/dcn/src/deform_pool_cpu_kernel.h](easyocr/DBNet/assets/ops/dcn/src/deform_pool_cpu_kernel.h)
- [easyocr/detection_db.py](easyocr/detection_db.py)
- [easyocr/scripts/compile_dbnet_dcn.py](easyocr/scripts/compile_dbnet_dcn.py)

</details>



## Overview

This document details the DBNet text detection module in EasyOCR. DBNet serves as an alternative to the default CRAFT detector (for information on CRAFT, see [CRAFT Detection](#5.1)). The module functions as an image segmentation model that performs pixel-level classification to determine whether each pixel belongs to a text region, generating bounding boxes around detected text.

DBNet in EasyOCR is adapted from [DBNet++](https://github.com/MhLiao/DB) with modifications to support both CPU and GPU execution, along with inference-only optimization.

Sources: [easyocr/DBNet/README.md:1-23](), [easyocr/DBNet/DBNet.py:1-7]()

## Architecture

DBNet implements a text detection approach that generates a probability heatmap, then processes it to extract text regions as either rectangular or polygonal bounding boxes.

```mermaid
flowchart TD
    subgraph "DBNet Detection Process"
        InputImage["Input Image"] --> Preprocess["Preprocess Image\n(Resize, Normalize)"]
        Preprocess --> Model["DBNet Model\n(ResNet18/50 + Deformable Convolution)"]
        Model --> Heatmap["Probability Heatmap"]
        Heatmap --> Segmentation["Segmentation\n(Thresholding)"]
        Segmentation --> Contours["Find Contours"]
        Contours --> Polygons["Polygonal Bounding Boxes"]
        Contours --> Rectangles["Rectangular Bounding Boxes"]
    end
```

Sources: [easyocr/DBNet/DBNet.py:682-700](), [easyocr/DBNet/README.md:4-9]()

### Class Structure

The DBNet module is organized around the `DBNet` class which handles initialization, model loading, and inference:

```mermaid
classDiagram
    class DBNet {
        -model: Model
        -device: str
        -configs: dict
        -backbone: str
        -weight_dir: str
        -BGR_MEAN: np.array
        -min_detection_size: int
        -max_detection_size: int
        +__init__(backbone, weight_dir, weight_name, initialize_model, etc.)
        +set_relative_import_path(configs, dynamic_import_relative_path)
        +load_weight(weight_path)
        +construct_model(config)
        +initialize_model(model_config, weight_path)
        +get_cv2_image(image)
        +resize_image(img, detection_size)
        +image_array2tensor(image)
        +normalize_image(image)
        +load_image(image_path, detection_size)
        +load_images(images, detection_size)
        +hmap2bbox(image_tensor, original_shapes, hmap, text_threshold, etc.)
        +binarize(tensor, threshold)
        +polygons_from_bitmap(hmap, segmentation, dest_width, etc.)
        +boxes_from_bitmap(hmap, segmentation, dest_width, etc.)
        +unclip(box, unclip_ratio)
        +get_mini_boxes(contour)
        +box_score_fast(hmap, box_)
        +image2hmap(image_tensor)
        +inference(image, text_threshold, bbox_min_score, etc.)
    }
```

Sources: [easyocr/DBNet/DBNet.py:20-766]()

## Implementation Details

### Initialization and Model Loading

The `DBNet` class handles model initialization including:
1. Reading configuration from YAML files
2. Supporting different backbones (ResNet18 or ResNet50)
3. Loading pretrained weights
4. Setting up dynamic imports for integration with EasyOCR

```mermaid
sequenceDiagram
    participant User
    participant Reader as "EasyOCR Reader"
    participant DetectionDB as "detection_db.py"
    participant DBNetClass as "DBNet class"
    participant Model as "Model with DCN"
    
    User->>Reader: Initialize(detector='dbnet')
    Reader->>DetectionDB: get_detector(...)
    DetectionDB->>DBNetClass: DBNet(initialize_model=False)
    DetectionDB->>DBNetClass: initialize_model(backbone_config, weights)
    DBNetClass->>DBNetClass: construct_model(model_config)
    DBNetClass->>Model: Configurable.construct_class_from_config
    DBNetClass->>DBNetClass: load_weight(weight_path)
    DBNetClass->>Model: model.load_state_dict(torch.load(...))
    DBNetClass-->>DetectionDB: Return initialized detector
    DetectionDB-->>Reader: Return detector object
```

Sources: [easyocr/detection_db.py:105-148](), [easyocr/DBNet/DBNet.py:20-100](), [easyocr/DBNet/DBNet.py:138-196]()

### Detection Process Flow

The DBNet detection process consists of the following key steps:

1. **Image Preprocessing**:
   - Resize input image to have dimensions as multiples of 32
   - Normalize image by subtracting BGR mean and dividing by 255
   - Convert to tensor format

2. **Model Inference**:
   - Forward pass through the DBNet model to generate probability heatmap
   - The heatmap represents the likelihood of each pixel being part of a text region

3. **Text Region Extraction**:
   - Apply threshold to the heatmap to create a binary segmentation map
   - Find contours in the segmentation map
   - Filter contours based on score and size
   - Extract polygonal or rectangular bounding boxes

4. **Post-processing**:
   - Rescale bounding boxes to original image dimensions
   - Apply unclipping to enlarge bounding boxes slightly

```mermaid
flowchart TD
    subgraph "DBNet.inference()"
        Input["Input Image(s)"] --> LoadImages["load_images()\n- Resize\n- Normalize\n- Convert to tensor"]
        LoadImages --> ForwardPass["image2hmap()\n- Run model inference"]
        ForwardPass --> HMaptoBBox["hmap2bbox()\n- Convert heatmap to bounding boxes"]
        
        subgraph "hmap2bbox() Process"
            Binarize["binarize()\n- Apply threshold"] --> FromBitmap["polygons/boxes_from_bitmap()\n- Find contours\n- Score contours\n- Filter by score/size"]
        end
        
        HMaptoBBox --> OutputBoxes["Return bounding boxes"]
    end
```

Sources: [easyocr/DBNet/DBNet.py:702-766](), [easyocr/DBNet/DBNet.py:348-427](), [easyocr/detection_db.py:149-220]()

### Heatmap to Bounding Box Conversion

A critical part of the DBNet detection process is converting the probability heatmap to bounding boxes:

1. **Segmentation Creation**:
   - Apply threshold to heatmap (default: 0.2) to get binary segmentation
   
2. **Contour Finding**:
   - Using OpenCV's `findContours` to identify potential text regions
   
3. **Filtering**:
   - Calculate score for each contour based on average probability
   - Filter out contours with low scores or small sizes
   
4. **Polygon Generation**:
   - Approximate contours into simpler polygons
   - Apply unclipping to expand the polygons slightly
   - Convert to bounding boxes (rectangular or polygonal)

5. **Rescaling**:
   - Map coordinates back to original image dimensions

Sources: [easyocr/DBNet/DBNet.py:429-537](), [easyocr/DBNet/DBNet.py:538-621]()

## Configuration and Usage

### Integration with EasyOCR

DBNet is integrated into EasyOCR through wrapper functions in `detection_db.py`:

1. **Detector Initialization**:
   - `get_detector()` function creates and initializes a DBNet detector
   - Configures model backbone, weights, and device

2. **Text Detection**:
   - `get_textbox()` function handles the detection process
   - Processes image through DBNet and returns text boxes
   - Formats output to match EasyOCR's expectations

```mermaid
flowchart LR
    subgraph "EasyOCR API"
        Reader["Reader Class"]
    end
    
    subgraph "Detection Modules"
        CRAFT["CRAFT Detector"]
        DBNet["DBNet Detector"]
    end
    
    subgraph "DBNet Integration"
        GetDetector["get_detector()\n(detection_db.py)"]
        GetTextbox["get_textbox()\n(detection_db.py)"]
        TestNet["test_net()\n(detection_db.py)"]
    end
    
    Reader -->|"detect_network='dbnet18'"| GetDetector
    GetDetector --> DBNet
    Reader -->|"readtext()"| GetTextbox
    GetTextbox --> TestNet
    TestNet --> DBNet
    DBNet -->|"Returns boxes"| Reader
```

Sources: [easyocr/detection_db.py:14-104](), [easyocr/detection_db.py:149-220]()

### Configuration Parameters

DBNet supports various configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backbone` | Network backbone (ResNet18 or ResNet50) | ResNet18 |
| `text_threshold` | Minimum probability to consider a pixel as text | 0.2 |
| `bbox_min_score` | Minimum score for a valid text box | 0.2 |
| `bbox_min_size` | Minimum size for a valid text box | 3 |
| `max_candidates` | Maximum number of candidate boxes (0 = no limit) | 0 |
| `canvas_size` | Target detection size | None |
| `poly` | Return polygonal (True) or rectangular (False) boxes | False |

Sources: [easyocr/detection_db.py:105-146](), [easyocr/DBNet/DBNet.py:348-385]()

## DCN Operators

DBNet uses Deformable Convolution Network (DCN) operators, which require compilation. These operators enhance the model's ability to detect text with irregular shapes.

### DCN Components

DCN operators include:
- `deform_conv`: Deformable convolution operation
- `deform_pool`: Deformable RoI pooling operation

Both operations have CPU and CUDA (GPU) implementations.

### Compilation Process

The DCN operators need to be compiled for the target platform. EasyOCR provides two compilation approaches:

1. **Just-in-Time (JiT) Compilation**:
   - Automatically compiles when loaded for the first time
   - Default approach in EasyOCR

2. **Ahead-of-Time (AoT) Compilation**:
   - Manual compilation using provided setup script
   - Better for environments with limited compilation capabilities

```mermaid
flowchart TD
    subgraph "DCN Compilation Options"
        direction LR
        JiT["Just-in-Time (JiT)\n- Automatic compilation\n- First-time delay"]
        AoT["Ahead-of-Time (AoT)\n- Manual compilation\n- Faster loading"]
    end
    
    subgraph "Compilation Process"
        Setup["setup.py\n(in DCN directory)"] --> Compile["Compile DCN operators"]
        Compile --> CPU["CPU Operators\n- deform_conv_cpu\n- deform_pool_cpu"]
        Compile --> CUDA["CUDA Operators\n- deform_conv_cuda\n- deform_pool_cuda"]
    end
    
    DCNRequired["DBNet requires DCN operators"] --> JiT
    DCNRequired --> AoT
    JiT --> Compile
    AoT --> Setup
```

Sources: [easyocr/scripts/compile_dbnet_dcn.py:1-84](), [easyocr/DBNet/README.md:25-168](), [easyocr/DBNet/assets/ops/dcn/setup.py:1-34]()

### Prerequisites and Compatibility

To use DCN operators:

- **CPU version**:
  - GCC compiler > 4.9

- **CUDA version (for GPU acceleration)**:
  - GCC compiler > 4.9
  - CUDA Developer Toolkit > 9.0

If compilation fails, EasyOCR can still function using the default CRAFT text detector.

Sources: [easyocr/DBNet/README.md:30-37](), [easyocr/scripts/compile_dbnet_dcn.py:14-34]()

## Performance and Usage Considerations

### When to Use DBNet

DBNet may provide better detection in certain scenarios:

1. **Text with Irregular Shapes**: The deformable convolution helps with detecting text of varied shapes
2. **Dense Text Areas**: DBNet's segmentation approach can help separate closely positioned text

### Model Options

DBNet in EasyOCR offers two backbone options:

| Model | Backbone | File | Characteristics |
|-------|----------|------|-----------------|
| dbnet18 | ResNet18 | dbnet18.pt | Faster, smaller model |
| dbnet50 | ResNet50 | dbnet50.pt | More accurate, but larger and slower |

### Usage in EasyOCR

To use DBNet in EasyOCR, specify it during Reader initialization:

```python
import easyocr
reader = easyocr.Reader(['en'], detect_network='dbnet18')  # or 'dbnet50'
```

Sources: [easyocr/detection_db.py:105-146](), [easyocr/DBNet/README.md:15-22]()

---

# Page: Text Recognition

# Text Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/model/modules.py](easyocr/model/modules.py)
- [easyocr/model/vgg_model.py](easyocr/model/vgg_model.py)
- [easyocr/recognition.py](easyocr/recognition.py)
- [easyocr/utils.py](easyocr/utils.py)
- [trainer/craft/model/vgg16_bn.py](trainer/craft/model/vgg16_bn.py)

</details>



This document describes the text recognition system within EasyOCR, which is responsible for converting detected text regions into readable text. Text recognition is the second major stage in the OCR process, following [Text Detection](#5).

## Overview of EasyOCR's Text Recognition System

EasyOCR's text recognition component analyzes image regions containing text (identified by the detection stage) and converts them into machine-readable characters. The system employs a combination of deep learning models based on CNN-RNN-CTC architecture with various decoding strategies.

```mermaid
flowchart TD
    subgraph "Text Recognition System"
        A["Image Regions"] --> B["Feature Extraction\n(CNN)"]
        B --> C["Sequence Modeling\n(Bidirectional LSTM)"]
        C --> D["Character Prediction"]
        D --> E["CTC Decoding"]
        E --> F["Post-Processing"]
        F --> G["Recognized Text"]

        B1["VGG Feature Extractor"] --> B
        E1["Greedy Decoding"] --> E
        E2["Beam Search"] --> E
        E3["Word Beam Search"] --> E
        F1["Dictionary Correction"] --> F
        F2["Confidence Scoring"] --> F
    end
```

Sources: [easyocr/recognition.py:186-233](), [easyocr/easyocr.py:353-438]()

## Recognition Process

The text recognition process in EasyOCR follows these steps:

1. **Input Preparation**: Image regions identified by the text detection module are extracted, resized, and normalized
2. **Feature Extraction**: Preprocessed images are passed through a CNN to extract visual features
3. **Sequence Modeling**: Features are processed by bidirectional LSTMs to capture contextual information
4. **Character Prediction**: A linear layer predicts character probabilities for each position
5. **Decoding**: CTC (Connectionist Temporal Classification) decoding converts predictions into text
6. **Post-Processing**: Optional dictionary-based correction and confidence scoring

### Image Processing and Batching

Before recognition, image regions are processed using the following steps:

1. Regions are resized while maintaining aspect ratio
2. Optional contrast adjustment for low-confidence results
3. Images are normalized and batched for efficient processing

```mermaid
sequenceDiagram
    participant I as "Image Regions"
    participant P as "Preprocessor"
    participant R as "Recognizer"
    participant D as "Decoder"
    participant O as "Output"
    
    I->>P: Text region images
    P->>P: Resize & normalize
    P->>R: Processed batch
    R->>R: Extract features
    R->>R: LSTM sequence modeling
    R->>D: Character probabilities
    D->>D: Apply decoding strategy
    D->>O: Recognized text with confidence
    
    Note over P,R: First recognition pass
    
    R->>P: Low confidence results
    P->>P: Apply contrast adjustment
    P->>R: Reprocess with adjusted contrast
    R->>D: New character probabilities
    D->>O: Select best result
```

Sources: [easyocr/recognition.py:63-97](), [easyocr/recognition.py:186-233]()

## Recognition Models

EasyOCR's text recognition uses two generations of models with different architectures. The model choice depends on the language being recognized.

### Model Architecture

Both generation models follow a CNN-RNN-CTC architecture but with different configurations:

```mermaid
flowchart TD
    subgraph "Recognition Model Architecture"
        direction LR
        Input["Input Image"] --> FeatureExtractor["Feature Extractor (CNN)"]
        FeatureExtractor --> AdaptivePool["Adaptive Avg Pool"]
        AdaptivePool --> SeqModel["Sequence Modeling (Bi-LSTM)"]
        SeqModel --> Prediction["Prediction Layer"]
        Prediction --> Output["Character Probabilities"]
        
        subgraph "Generation 1"
            direction LR
            G1_Input["Input"] --> G1_CNN["Model.FeatureExtraction"]
            G1_CNN --> G1_LSTM["Model.SequenceModeling"]
            G1_LSTM --> G1_Linear["Model.Prediction"]
            G1_Linear --> G1_Output["Output"]
        end
        
        subgraph "Generation 2"
            direction LR
            G2_Input["Input"] --> G2_VGG["VGG_FeatureExtractor"]
            G2_VGG --> G2_LSTM["BidirectionalLSTM x2"]
            G2_LSTM --> G2_Linear["Linear Layer"]
            G2_Linear --> G2_Output["Output"]
        end
    end
```

Sources: [easyocr/model/vgg_model.py:1-36](), [easyocr/model/modules.py:82-101](), [easyocr/model/modules.py:102-124]()

### Generation 1 vs Generation 2 Models

| Aspect | Generation 1 | Generation 2 |
|--------|--------------|--------------|
| Architecture | CNN-RNN-CTC | VGG-based CNN with LSTM |
| Input Channel | 1 (grayscale) | 1 (grayscale) |
| Output Channel | 512 | 256 |
| Hidden Size | 512 | 256 |
| Languages | Thai, Chinese Traditional, Tamil, Bengali, Arabic, Devanagari | English, Chinese Simplified, Japanese, Korean, Telugu, Kannada, Cyrillic |
| Model Path | `model_storage_directory/[lang]_g1.pth` | `model_storage_directory/[lang]_g2.pth` |

Sources: [easyocr/easyocr.py:97-167](), [easyocr/recognition.py:153-184]()

### Feature Extractors

EasyOCR uses different types of feature extractors depending on the model:

1. **VGG Feature Extractor**: A convolutional network based on VGG architecture
2. **ResNet Feature Extractor**: Used in some custom models (though not as common)

The VGG feature extractor consists of convolutional blocks with max pooling layers to extract hierarchical features from the input image.

Sources: [easyocr/model/modules.py:102-124](), [easyocr/model/modules.py:126-264]()

## Decoding Methods

EasyOCR supports three decoding strategies to convert model predictions into text:

### 1. Greedy Decoding

The simplest approach that selects the most probable character at each position. This method is:
- Fast and efficient
- Default for Chinese models
- Used in cases where computational resources are limited

```python
# Simplified representation of greedy decoding logic
_, preds_index = preds_prob.max(2)  # Select highest probability characters
preds_str = converter.decode_greedy(preds_index.data)
```

Sources: [easyocr/recognition.py:124-129](), [easyocr/utils.py:327-343]()

### 2. Beam Search Decoding

A more sophisticated approach that explores multiple possible character sequences:
- Keeps track of multiple candidate sequences (beams)
- Balances between speed and accuracy
- Better handles ambiguous characters
- Can be controlled with the `beamWidth` parameter

Sources: [easyocr/recognition.py:130-132](), [easyocr/utils.py:181-270]()

### 3. Word Beam Search Decoding

An extension of beam search that incorporates dictionary knowledge:
- Utilizes language dictionaries to improve recognition
- Especially useful for known languages with available dictionaries
- Performs word-level matching
- Best results but more computationally intensive

Sources: [easyocr/recognition.py:133-134](), [easyocr/utils.py:345-384]()

```mermaid
flowchart LR
    subgraph "Decoding Process"
        I["Model Output\n(Character Probabilities)"] --> D{"Decoding Strategy"}
        D -->|"Greedy"| G["Select highest probability\ncharacters"]
        D -->|"Beam Search"| B["Explore multiple\npossible sequences"]
        D -->|"Word Beam Search"| W["Use dictionary to\nconstrain beam search"]
        
        G --> R["Recognized Text"]
        B --> R
        W --> R
    end
```

Sources: [easyocr/recognition.py:99-151](), [easyocr/utils.py:181-384]()

## Language Support and Model Selection

EasyOCR automatically selects the appropriate recognition model based on the specified languages. The selection process is handled in the `Reader` class initialization:

```mermaid
flowchart TD
    LangList["Requested Languages"] --> ModelSelector["Model Selector"]
    
    ModelSelector -->|"en"| EnglishModel["english_g2 (Generation 2)"]
    ModelSelector -->|"th"| ThaiModel["thai_g1 (Generation 1)"]
    ModelSelector -->|"ch_tra"| ChTraModel["zh_tra_g1 (Generation 1)"]
    ModelSelector -->|"ch_sim"| ChSimModel["zh_sim_g2 (Generation 2)"]
    ModelSelector -->|"ja"| JapaneseModel["japanese_g2 (Generation 2)"]
    ModelSelector -->|"ko"| KoreanModel["korean_g2 (Generation 2)"]
    ModelSelector -->|"Arabic languages"| ArabicModel["arabic_g1 (Generation 1)"]
    ModelSelector -->|"Cyrillic languages"| CyrillicModel["cyrillic_g2 (Generation 2)"]
    ModelSelector -->|"Other Latin"| LatinModel["latin_g2 (Generation 2)"]
    
    EnglishModel --> CharSets["Character Sets"]
    ThaiModel --> CharSets
    ChTraModel --> CharSets
    ChSimModel --> CharSets
    JapaneseModel --> CharSets
    KoreanModel --> CharSets
    ArabicModel --> CharSets
    CyrillicModel --> CharSets
    LatinModel --> CharSets
    
    CharSets --> RecogModel["Recognition Model"]
    Dictionaries --> RecogModel
    
    subgraph "Language Resources"
        CharSets
        Dictionaries["Language Dictionaries"]
    end
```

Sources: [easyocr/easyocr.py:110-167](), [easyocr/easyocr.py:281-309]()

### Character Sets and Dictionaries

For each supported language, EasyOCR loads:

1. Character sets defining the recognizable characters for that language
2. Optional dictionaries for post-processing and correction

The character sets are used to:
- Define the model's output classes (characters it can recognize)
- Filter irrelevant characters for specific languages
- Support multi-language recognition

Dictionaries are used for:
- Word beam search decoding
- Post-recognition correction
- Improving accuracy for known languages

Sources: [easyocr/easyocr.py:288-309](), [easyocr/utils.py:273-310]()

## Integration with OCR Pipeline

The recognition system is integrated with the overall OCR pipeline through the `Reader` class, which coordinates the detection and recognition processes:

```mermaid
flowchart TD
    subgraph "OCR Pipeline"
        Image["Input Image"] --> Detection["Text Detection\n(CRAFT/DBNet)"]
        Detection --> TextRegions["Text Regions"]
        TextRegions --> Recognition["Text Recognition\n(CNN-RNN-CTC)"]
        Recognition --> RawText["Raw Text"]
        RawText --> PostProcess["Post-Processing"]
        PostProcess --> FinalOutput["Final Output"]
    end
    
    subgraph "recognize() Method Flow"
        Input["Image & Regions"] --> PrepareImages["Prepare Image List"]
        PrepareImages --> RecogPass1["First Recognition Pass"]
        RecogPass1 --> CheckConfidence{"Confidence\n> Threshold?"}
        CheckConfidence -->|"Yes"| CombineResults["Combine Results"]
        CheckConfidence -->|"No"| AdjustContrast["Adjust Contrast"]
        AdjustContrast --> RecogPass2["Second Recognition Pass"]
        RecogPass2 --> SelectBest["Select Best Result"]
        SelectBest --> CombineResults
        CombineResults --> Output["Return Results"]
    end
```

Sources: [easyocr/easyocr.py:353-438](), [easyocr/recognition.py:186-233]()

### Recognition Interface

The `Reader` class provides two main methods for recognition:

1. `recognize()`: Processes already detected text regions
   - Takes preprocessed image and text box coordinates
   - Returns recognized text with confidence scores

2. `readtext()`: Performs full OCR (detection + recognition)
   - Takes an input image
   - Returns detected and recognized text

Sources: [easyocr/easyocr.py:353-438](), [easyocr/easyocr.py:440-473]()

## Performance Considerations

### Two-Pass Recognition

EasyOCR uses a two-pass recognition approach for better accuracy:

1. First pass: Standard recognition on all regions
2. Second pass: For low-confidence results, adjust contrast and re-recognize
3. Final result: Choose the highest confidence prediction

This approach helps with difficult text regions that may have poor contrast or lighting issues.

Sources: [easyocr/recognition.py:205-232]()

### Batch Processing

The recognition system supports batch processing to improve throughput:

- Multiple text regions can be processed in parallel
- Configurable batch size via the `batch_size` parameter
- Parallelization with multiple workers (`workers` parameter)
- GPU acceleration when available

Sources: [easyocr/easyocr.py:377-407](), [easyocr/recognition.py:201-206]()

### Quantization

For CPU-based deployments, the recognition model supports quantization:

- Reduces model size and memory footprint
- Speeds up inference on CPU
- Controlled by the `quantize` parameter in the `Reader` initialization
- Converts model weights to 8-bit integers (INT8)

Sources: [easyocr/recognition.py:175-179](), [easyocr/easyocr.py:32-90]()

---

# Page: Recognition Architecture

# Recognition Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/model/modules.py](easyocr/model/modules.py)
- [easyocr/model/vgg_model.py](easyocr/model/vgg_model.py)
- [easyocr/recognition.py](easyocr/recognition.py)
- [trainer/craft/metrics/eval_det_iou.py](trainer/craft/metrics/eval_det_iou.py)
- [trainer/craft/model/vgg16_bn.py](trainer/craft/model/vgg16_bn.py)
- [trainer/craft/utils/inference_boxes.py](trainer/craft/utils/inference_boxes.py)
- [trainer/modules/transformation.py](trainer/modules/transformation.py)
- [trainer/test.py](trainer/test.py)

</details>



This document provides a detailed explanation of the text recognition component within EasyOCR. The recognition module is responsible for converting detected text regions into machine-readable text. This page focuses specifically on the neural network architecture, processing flow, and technical implementation of the recognition module. For information about text detection, see [Text Detection](#5), and for information about the overall OCR pipeline, see [OCR Pipeline](#4.2).

## Recognition System Overview

The recognition system in EasyOCR follows a multi-stage approach to convert image regions into text. The system uses a CNN-RNN-CTC architecture that has been proven effective for handling sequence recognition tasks without requiring character-level segmentation.

```mermaid
flowchart TD
    A["Detected Text Region"] --> B["Recognition Preprocessing"]
    B --> C["Feature Extraction\n(CNN)"]
    C --> D["Sequence Modeling\n(BiLSTM)"]
    D --> E["Character Prediction\n(Linear Layer)"]
    E --> F["Decoding\n(Greedy/Beam Search)"]
    F --> G["Recognized Text"]

    subgraph "Recognition Model"
        C
        D
        E
    end
```

Sources: [easyocr/recognition.py](), [easyocr/model/vgg_model.py]()

## Model Architecture

The recognition model follows a three-stage architecture consisting of feature extraction, sequence modeling, and prediction components. EasyOCR supports two generations of recognition models, which share the same high-level architecture but differ in specific implementations.

```mermaid
flowchart LR
    subgraph "Recognition Model"
        direction TB
        A["Input Image\n(H×W×1)"] --> B["Feature Extraction Module"]
        
        subgraph "Feature Extractor"
            B1["VGG_FeatureExtractor\nor\nResNet_FeatureExtractor"]
        end
        
        B --> B1
        
        B1 --> C["Feature Map\n(C×H'×W')"]
        
        C --> D["AdaptiveAvgPool\n(Column-wise Pooling)"]
        
        D --> E["Sequence\n(W'×C)"]
        
        subgraph "Sequence Modeling"
            E1["BidirectionalLSTM Layer 1"]
            E2["BidirectionalLSTM Layer 2"]
            E1 --> E2
        end
        
        E --> E1
        
        E2 --> F["Contextual Feature\n(W'×Hidden Size)"]
        
        F --> G["Linear\n(Hidden Size → Num Classes)"]
        
        G --> H["Output\n(W'×Num Classes)"]
    end
    
    H --> I["Decoder\n(Greedy/Beam Search)"]
    I --> J["Final Text"]
```

Sources: [easyocr/model/modules.py:82-100](), [easyocr/model/modules.py:102-124](), [easyocr/model/vgg_model.py:1-35]()

### Feature Extraction

The feature extraction module is responsible for extracting visual features from the input image patch. EasyOCR uses either a VGG-based or ResNet-based architecture:

1. **VGG Feature Extractor**:
   - A CNN architecture with multiple convolution and max-pooling layers
   - Reduces height while maintaining width to preserve horizontal information for text recognition
   - Outputs a feature map of shape (batch_size, channels, reduced_height, width)

2. **ResNet Feature Extractor**:
   - A deeper architecture using residual connections
   - Better for recognizing more complex scripts and text patterns

After feature extraction, a column-wise pooling operation (AdaptiveAvgPool) is applied to reduce the feature map to a sequence, where each column represents a potential character position.

Sources: [easyocr/model/modules.py:102-124](), [easyocr/model/modules.py:126-264]()

### Sequence Modeling

The sequence modeling module consists of two stacked Bidirectional LSTM layers:

```mermaid
flowchart LR
    A["Visual Features\n(W'×Feature Size)"] --> B["Bidirectional LSTM\n(Input Size → Hidden Size)"]
    B --> C["Bidirectional LSTM\n(Hidden Size → Hidden Size)"]
    C --> D["Contextual Features\n(W'×Hidden Size)"]
```

The bidirectional nature allows the model to incorporate both left and right context for each position in the sequence, which is crucial for accurate character recognition.

Sources: [easyocr/model/modules.py:82-100](), [easyocr/model/vgg_model.py:14-16]()

### Text Prediction

The prediction layer is a simple linear transformation that converts the contextual features into character probabilities:

```mermaid
flowchart LR
    A["Contextual Features\n(W'×Hidden Size)"] --> B["Linear Layer\n(Hidden Size → Num Classes)"]
    B --> C["Character Probabilities\n(W'×Num Classes)"]
```

The number of classes corresponds to the size of the character set plus special tokens (blank token for CTC).

Sources: [easyocr/model/vgg_model.py:20-22]()

## Recognition Processing Flow

The recognition process follows a sequence of steps to convert image patches into text:

### 1. Image Preprocessing

Images are preprocessed before being fed into the recognition model:
- Resized to a standard height while preserving aspect ratio
- Normalized to a range of [-0.5, 0.5]
- If low confidence, an additional contrast adjustment is applied and recognition is attempted again

Sources: [easyocr/recognition.py:16-28](), [easyocr/recognition.py:30-47](), [easyocr/recognition.py:62-96]()

### 2. Model Prediction

The preprocessed image is passed through the recognition model to obtain character probabilities:

```mermaid
sequenceDiagram
    participant Image as Image Patch
    participant Recognizer as Recognition Model
    participant Converter as CTCLabelConverter
    
    Image->>Recognizer: pass through model
    Recognizer->>Recognizer: Feature Extraction
    Recognizer->>Recognizer: Sequence Modeling
    Recognizer->>Recognizer: Prediction Layer
    Recognizer-->>Image: character probabilities (W'×Num Classes)
    
    Note over Image,Converter: Filtering ignored characters
    
    Image->>Converter: Decode probabilities
    Converter-->>Image: text + confidence
```

Sources: [easyocr/recognition.py:99-151]()

### 3. Decoding Methods

EasyOCR supports multiple decoding strategies:

1. **Greedy Decoding**:
   - Selects the most probable character at each position
   - Collapses repeated characters and removes blank tokens according to CTC rules
   - Fastest but may not produce optimal results

2. **Beam Search Decoding**:
   - Maintains multiple hypotheses (beams) during decoding
   - Better results but slower than greedy decoding

3. **Word Beam Search**:
   - Uses additional language constraints from a dictionary
   - Most accurate but computationally intensive

Sources: [easyocr/recognition.py:124-134]()

### 4. Confidence Calculation

A confidence score is calculated for each recognized text:
- Based on the product of maximum probabilities for each character
- A custom mean function is used to provide a more balanced confidence metric
- Text with low confidence undergoes a second recognition attempt with contrast adjustment

Sources: [easyocr/recognition.py:13-14](), [easyocr/recognition.py:136-149](), [easyocr/recognition.py:210-231]()

## Recognition Model Types

EasyOCR provides two generations of recognition models:

| Feature | Generation 1 | Generation 2 |
|---------|-------------|-------------|
| Feature Extractor | VGG-based | VGG-based with improvements |
| Sequence Modeling | Bidirectional LSTM | Bidirectional LSTM |
| Character Support | Language-specific | Extended character set |
| Performance | Good | Better accuracy, especially for complex scripts |
| File Import | `model.model` | `model.vgg_model` |

The choice between generation 1 and generation 2 models is made during recognizer initialization:

```python
if recog_network == 'generation1':
    model_pkg = importlib.import_module("easyocr.model.model")
elif recog_network == 'generation2':
    model_pkg = importlib.import_module("easyocr.model.vgg_model")
else:
    model_pkg = importlib.import_module(recog_network)
```

Sources: [easyocr/recognition.py:153-166]()

## Technical Implementation

### Key Components

1. **CTCLabelConverter**:
   - Handles conversion between text and model-compatible indices
   - Implements different decoding strategies (greedy, beam search)

2. **Model**:
   - The neural network architecture for recognition
   - Combines feature extraction, sequence modeling, and prediction

3. **AlignCollate**:
   - Handles batch preparation and image preprocessing
   - Maintains consistent input dimensions for the model

### Function Flow

The recognition process is implemented through several key functions:

```mermaid
flowchart TD
    A["get_recognizer()"] --> B["Model Initialization"]
    B --> C["recognizer_predict()"]
    C --> D["get_text()"]
    D --> E["Result with Text and Confidence"]
    
    subgraph "Model Initialization"
        B1["Load Character Set"]
        B2["Create Converter"]
        B3["Import Model Package"]
        B4["Initialize Model"]
        B5["Load Weights"]
        B1 --> B2 --> B3 --> B4 --> B5
    end
    
    subgraph "recognizer_predict()"
        C1["Process Image Batches"]
        C2["Run Model Inference"]
        C3["Filter Ignore Characters"]
        C4["Decode Text"]
        C5["Calculate Confidence"]
        C1 --> C2 --> C3 --> C4 --> C5
    end
    
    subgraph "get_text()"
        D1["First Recognition Attempt"]
        D2["Find Low Confidence Results"]
        D3["Second Recognition with Contrast Adjustment"]
        D4["Select Best Results"]
        D1 --> D2 --> D3 --> D4
    end
```

Sources: [easyocr/recognition.py:153-184](), [easyocr/recognition.py:99-151](), [easyocr/recognition.py:186-233]()

## Performance Considerations

1. **Quantization**:
   - On CPU devices, models can be quantized to improve inference speed
   - Implemented using PyTorch's quantization API

2. **GPU Acceleration**:
   - Models are automatically run on GPU if available
   - Implemented with torch.nn.DataParallel for multi-GPU support

3. **Batch Processing**:
   - Images are processed in batches to improve throughput
   - Batch size can be adjusted based on available memory

Sources: [easyocr/recognition.py:175-179](), [easyocr/recognition.py:180-182]()

## Integration with Overall System

The recognition module is integrated into the larger EasyOCR system through the Reader class, which handles:
- Loading and initializing appropriate recognition models based on language selection
- Passing detected text regions from detection to recognition
- Combining detection and recognition results into a coherent output

For more information on how the recognition module integrates with the detection module and the overall OCR pipeline, see [OCR Pipeline](#4.2).

Sources: [easyocr/recognition.py:186-233]()

---

# Page: Decoding Methods

# Decoding Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/model/modules.py](easyocr/model/modules.py)
- [easyocr/model/vgg_model.py](easyocr/model/vgg_model.py)
- [easyocr/recognition.py](easyocr/recognition.py)
- [easyocr/utils.py](easyocr/utils.py)
- [trainer/craft/model/vgg16_bn.py](trainer/craft/model/vgg16_bn.py)

</details>



## Purpose and Scope

This document details the decoding methods used in EasyOCR to convert the raw output of the recognition model into readable text. Decoding is a critical step in the OCR pipeline that transforms character probability distributions into the final text output. EasyOCR supports multiple decoding algorithms with different trade-offs between speed, accuracy, and resource usage.

For information about the overall recognition architecture, see [Recognition Architecture](#6.1).

## Overview of Text Recognition and Decoding

In EasyOCR, text recognition follows a two-step process: first, a CNN-based feature extractor analyzes the text image, then an RNN (typically a LSTM) processes the features to produce character probabilities. The decoding step converts these probabilities into the final text.

```mermaid
flowchart LR
    subgraph "OCR Pipeline"
        direction LR
        A["Input Image"] --> B["Preprocessed Image"]
        B --> C["Text Detection"]
        C --> D["Text Regions"]
        D --> E["Feature Extraction\n(CNN)"]
        E --> F["Sequence Modeling\n(LSTM)"]
        F --> G["Character Probabilities"]
        G --> H["Decoding"]
        H --> I["Final Text Output"]
    end

    classDef current fill:#f9f9f9,stroke:#333,stroke-width:2px
    class H current
```

Sources: [easyocr/recognition.py:99-149](), [easyocr/easyocr.py:353-395]()

## Connectionist Temporal Classification (CTC)

EasyOCR uses CTC (Connectionist Temporal Classification) for handling the alignment between the model output and the final text. CTC allows the model to output character probabilities at each time step without requiring precise character segmentation.

### Key CTC Concepts

- **Blank Symbols**: CTC introduces a special "blank" character to handle character separation and alignment
- **Path Collapsing**: Multiple consecutive identical characters are collapsed unless separated by a blank
- **Probability Distribution**: At each time step, the model outputs a probability distribution over all characters plus blank

```mermaid
flowchart TD
    subgraph "CTC Decoding Process"
        A["Network Output\n(Character Probabilities)"] --> B["Possible Paths"]
        B --> C["Path Collapsing\n(Remove Duplicates)"]
        C --> D["Blank Removal"]
        D --> E["Final Text"]
    end

    subgraph "Example"
        F["'h'-'h'-'-'-'e'-'l'-'l'-'-'"] --> G["h-h--e-l-l--"]
        G --> H["hhell"]
    end
```

Sources: [easyocr/utils.py:127-135](), [easyocr/utils.py:273-310]()

## Decoding Methods in EasyOCR

EasyOCR provides three decoding methods, each with different characteristics:

| Method | Speed | Accuracy | Memory Usage | Dictionary Integration |
|--------|-------|----------|--------------|------------------------|
| Greedy | Fastest | Lowest | Minimal | No |
| Beam Search | Moderate | Better | Moderate | No |
| Word Beam Search | Slowest | Highest | Significant | Yes |

### Greedy Decoding

Greedy decoding is the simplest approach. At each time step, it selects the character with the highest probability and then applies CTC rules to obtain the final text.

```mermaid
flowchart LR
    subgraph "Greedy Decoding Process"
        direction LR
        A["Character\nProbabilities"] --> B["Select Max\nProbability\nAt Each Step"]
        B --> C["Apply CTC Rules\n(Remove Duplicates\nand Blanks)"]
        C --> D["Final Text"]
    end
```

**Implementation details:**
- Implemented in `CTCLabelConverter.decode_greedy` method
- Uses numpy operations for fast processing
- Default decoder for most use cases
- Automatically used for Chinese traditional and simplified regardless of user settings

Sources: [easyocr/utils.py:327-343](), [easyocr/recognition.py:124-128](), [easyocr/easyocr.py:370]()

### Beam Search Decoding

Beam search maintains multiple candidate solutions (beams) at each step, increasing the chance of finding the optimal solution.

```mermaid
flowchart TD
    subgraph "Beam Search Decoding"
        A["Character\nProbabilities"] --> B["Initialize Beam\nState with\nTop K Paths"]
        B --> C["For Each Time Step"]
        C --> D["Expand Each Path\nwith Probable\nCharacters"]
        D --> E["Keep Top K\nExpanded Paths"]
        E --> F["Next Time Step"]
        F -->|"Until End"| G["Select Best Path"]
        G --> H["Apply CTC Rules"]
        H --> I["Final Text"]
    end
```

**Implementation details:**
- Implemented in `ctcBeamSearch` function and used via `CTCLabelConverter.decode_beamsearch`
- Takes a beam width parameter (default 5) determining how many candidates to track
- Uses custom data structures (`BeamEntry` and `BeamState`) to track beam states
- More computationally intensive than greedy decoding

Sources: [easyocr/utils.py:60-86](), [easyocr/utils.py:181-270](), [easyocr/recognition.py:130-131]()

### Word Beam Search Decoding

Word beam search extends beam search by incorporating dictionary knowledge, preferring solutions that contain valid words.

```mermaid
flowchart TD
    subgraph "Word Beam Search Decoding"
        A["Character\nProbabilities"] --> B["Segment Text\ninto Words"]
        B --> C["For Each Word Segment"]
        C --> D["Run Beam Search\nwith Dictionary\nConstraint"]
        D --> E["Combine Word\nSegments"]
        E --> F["Final Text"]
    end

    subgraph "Dictionary Integration"
        G["Beam Candidates"] --> H["Check Against\nDictionary"]
        H --> I["Prioritize Valid\nWords"]
        I --> J["Return Best\nMatching Words"]
    end
```

**Implementation details:**
- Implemented in `CTCLabelConverter.decode_wordbeamsearch`
- Uses language-specific dictionaries from the EasyOCR resources
- Handles text with or without separators differently
- Can perform word segmentation to separate text into word blocks
- Most accurate but slowest decoding method

Sources: [easyocr/utils.py:352-384](), [easyocr/utils.py:28-57](), [easyocr/recognition.py:132-134]()

## Decoding Workflow in EasyOCR

The following diagram illustrates how decoding is integrated into the overall text recognition process:

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Recognizer as "Recognition Module"
    participant Converter as "CTCLabelConverter"
    participant Decoder as "Decoding Method"
    
    User->>Reader: recognize() or readtext()
    Reader->>Recognizer: get_text()
    Recognizer->>Recognizer: Process image through model
    Recognizer->>Converter: Call decoding method
    
    alt Greedy Decoding
        Converter->>Decoder: decode_greedy()
        Decoder->>Converter: Return decoded text
    else Beam Search
        Converter->>Decoder: decode_beamsearch()
        Decoder->>Converter: Return decoded text
    else Word Beam Search
        Converter->>Decoder: decode_wordbeamsearch()
        Decoder->>Converter: Return decoded text
    end
    
    Converter->>Recognizer: Return text results
    Recognizer->>Reader: Return text with coordinates
    Reader->>User: Return results
```

Sources: [easyocr/easyocr.py:353-438](), [easyocr/recognition.py:99-149](), [easyocr/recognition.py:186-233]()

## Implementation Details

### CTCLabelConverter

The `CTCLabelConverter` class serves as the central component for decoding operations in EasyOCR.

```mermaid
classDiagram
    class CTCLabelConverter {
        +dict: Dictionary mapping characters to indices
        +character: List of characters including [blank]
        +separator_list: Language separator characters
        +ignore_idx: Indices to ignore during decoding
        +dict_list: Language dictionaries
        +encode(): Convert text to indices
        +decode_greedy(): Greedy decoding method
        +decode_beamsearch(): Beam search decoding method
        +decode_wordbeamsearch(): Word beam search decoding method
    }
```

Key responsibilities:
1. Character mapping and indexing
2. Handling language-specific separator lists
3. Loading and managing dictionaries
4. Implementing all decoding methods

Sources: [easyocr/utils.py:273-384]()

### Character Handling and Processing

EasyOCR handles special characters and language-specific features during decoding:

1. **Blank character**: Represented by index 0 in the character list
2. **Separator characters**: Special characters used to identify language boundaries in multilingual text
3. **Ignore indices**: Character indices that should be ignored during decoding (often separator characters)
4. **Dictionary integration**: Language-specific dictionaries for word verification

When handling repeated characters and blanks, EasyOCR uses specialized functions like `simplify_label` and `fast_simplify_label` to efficiently apply CTC rules.

Sources: [easyocr/utils.py:120-172](), [easyocr/utils.py:283-290]()

## Using Decoding Methods in EasyOCR

### How to Specify a Decoder

You can choose a decoding method when calling `readtext()` or `recognize()`:

```python
# Using greedy decoder (default)
result = reader.readtext('image.jpg')

# Using beam search with width of 5
result = reader.readtext('image.jpg', decoder='beamsearch', beamWidth=5)

# Using word beam search
result = reader.readtext('image.jpg', decoder='wordbeamsearch')
```

### Language-Specific Considerations

- Chinese (traditional and simplified) automatically uses greedy decoding regardless of user settings
- Languages with non-Latin scripts generally benefit more from beam search and word beam search
- Dictionary-based methods work best for languages where EasyOCR has comprehensive dictionaries

Sources: [easyocr/easyocr.py:370](), [easyocr/easyocr.py:440-473]()

## Performance Considerations

### Decoding Speed vs. Accuracy

The choice of decoder significantly impacts both speed and accuracy:

| Decoder | Relative Speed | Use Case |
|---------|---------------|----------|
| Greedy | 1x (Fastest) | Real-time applications, clear text, resource-constrained environments |
| Beam Search | 2-5x slower | Standard use cases, balanced performance |
| Word Beam Search | 5-10x slower | Challenging text, when accuracy is critical, offline processing |

### Memory Usage

Memory usage increases with more complex decoders:
- Greedy decoding has minimal memory overhead
- Beam search memory usage scales with beam width
- Word beam search requires additional memory for dictionary storage

Sources: [easyocr/utils.py:181-270](), [easyocr/utils.py:352-384]()

## Recommendations for Decoder Selection

| Text Characteristics | Recommended Decoder |
|---------------------|---------------------|
| Clean, high-contrast text | Greedy |
| Standard document text | Beam Search (width 3-5) |
| Low-quality or noisy images | Beam Search (width 5-10) |
| Technical content, rare words | Word Beam Search |
| Handwritten text | Beam Search or Word Beam Search |
| Non-standard fonts | Beam Search (width 5+) |

## Advanced Usage: Customizing Decoder Behavior

### Allowlist and Blocklist

For all decoders, you can specify an allowlist (only recognize these characters) or blocklist (exclude these characters):

```python
# Only recognize digits and uppercase letters
result = reader.readtext('image.jpg', allowlist='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')

# Exclude special characters
result = reader.readtext('image.jpg', blocklist='!@#$%^&*()_+-=[]{}\\|;:\'",.<>/?')
```

### Beam Width Tuning

For beam search and word beam search, adjusting the beam width affects the trade-off between speed and accuracy:

```python
# More accurate but slower
result = reader.readtext('image.jpg', decoder='beamsearch', beamWidth=10)

# Faster but potentially less accurate
result = reader.readtext('image.jpg', decoder='beamsearch', beamWidth=3)
```

Sources: [easyocr/easyocr.py:353-369](), [easyocr/recognition.py:124-134]()

## Internal Implementation of Beam Search

The beam search algorithm in EasyOCR is implemented with special data structures to efficiently track candidate paths:

```mermaid
flowchart TD
    subgraph "Beam Search Implementation"
        A["BeamState"] -->|"contains"| B["BeamEntry"]
        B --> C["prTotal: Total probability"]
        B --> D["prNonBlank: Non-blank probability"]
        B --> E["prBlank: Blank probability"]
        B --> F["prText: Language model score"]
        B --> G["labeling: Current character sequence"]
        A --> H["entries: Dictionary of BeamEntry objects"]
        A --> I["sort(): Sort beams by probability"]
        A --> J["norm(): Normalize language model scores"]
        A --> K["wordsearch(): Find best dictionary match"]
    end
```

The algorithm:
1. Initializes a beam state with a single empty beam
2. For each time step:
   - Expands all current beams with probable characters
   - Computes probabilities for new beams
   - Keeps top N beams according to beam width
3. Selects the most probable beam after processing all time steps
4. If using dictionary, performs dictionary lookup

Sources: [easyocr/utils.py:60-86](), [easyocr/utils.py:181-270]()

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/ar_char.txt](easyocr/character/ar_char.txt)
- [easyocr/character/be_char.txt](easyocr/character/be_char.txt)
- [easyocr/character/bg_char.txt](easyocr/character/bg_char.txt)
- [easyocr/character/fa_char.txt](easyocr/character/fa_char.txt)
- [easyocr/character/tjk_char.txt](easyocr/character/tjk_char.txt)
- [easyocr/character/uk_char.txt](easyocr/character/uk_char.txt)
- [easyocr/character/ur_char.txt](easyocr/character/ur_char.txt)
- [easyocr/config.py](easyocr/config.py)
- [easyocr/dict/ar.txt](easyocr/dict/ar.txt)
- [easyocr/dict/be.txt](easyocr/dict/be.txt)
- [easyocr/dict/bg.txt](easyocr/dict/bg.txt)
- [easyocr/dict/fa.txt](easyocr/dict/fa.txt)
- [easyocr/dict/mn.txt](easyocr/dict/mn.txt)
- [easyocr/dict/ru.txt](easyocr/dict/ru.txt)
- [easyocr/dict/tjk.txt](easyocr/dict/tjk.txt)
- [easyocr/dict/ug.txt](easyocr/dict/ug.txt)
- [easyocr/dict/uk.txt](easyocr/dict/uk.txt)
- [easyocr/dict/ur.txt](easyocr/dict/ur.txt)

</details>



This document provides a comprehensive overview of how EasyOCR handles multiple languages and scripts, including supported languages, resource organization, and recognition models for different writing systems. For information on training custom language models, refer to [Custom Models](#8.1).

## Supported Languages Overview

EasyOCR supports a wide range of languages across several script families. The supported languages are defined in the configuration file and organized by script family.

### Script Families and Languages

| Script Family | Languages |
|---------------|-----------|
| Latin | English, French, German, Spanish, Italian, Portuguese, and 30+ others |
| CJK | Chinese (Simplified/Traditional), Japanese, Korean |
| Arabic | Arabic, Persian, Urdu, Uyghur |
| Cyrillic | Russian, Belarusian, Bulgarian, Ukrainian, Mongolian, and others |
| Devanagari | Hindi, Marathi, Nepali, and others |
| Bengali | Bengali, Assamese, Manipuri |
| Others | Thai, Tamil, Telugu, Kannada |

Sources: [easyocr/config.py:30-43]()

## Language Resource Architecture

EasyOCR's language support architecture consists of three primary components:

1. **Character Sets**: Define the valid characters for each language
2. **Dictionaries**: Word lists for post-processing and correction
3. **Recognition Models**: Trained models for specific scripts or languages

### Language Resource Organization Diagram

```mermaid
graph TD
    subgraph "Language Support"
        Script["Script Families"] --> Latin["Latin"]
        Script --> CJK["CJK"]
        Script --> Arabic["Arabic"]
        Script --> Cyrillic["Cyrillic"]
        Script --> Indic["Indic Scripts"]
        Script --> Others["Other Scripts"]
        
        Latin --> en["English"]
        Latin --> fr["French"]
        Latin --> de["German"]
        Latin --> es["Spanish"]
        
        CJK --> zh_sim["Chinese Simplified"]
        CJK --> zh_tra["Chinese Traditional"]
        CJK --> ja["Japanese"]
        CJK --> ko["Korean"]
        
        Arabic --> ar["Arabic"]
        Arabic --> fa["Persian"]
        Arabic --> ur["Urdu"]
        
        Cyrillic --> ru["Russian"]
        Cyrillic --> be["Belarusian"]
        Cyrillic --> bg["Bulgarian"]
        Cyrillic --> uk["Ukrainian"]
        Cyrillic --> mn["Mongolian"]
        
        Indic --> hi["Hindi"]
        Indic --> ta["Tamil"]
        Indic --> bn["Bengali"]
        Indic --> te["Telugu"]
        Indic --> kn["Kannada"]
    end
    
    subgraph "Resources Per Language"
        Resources --> CharSet["Character Set"]
        Resources --> Dict["Dictionary"]
        Resources --> Model["Recognition Model"]
    end
    
    en --> en_res["English Resources"]
    ar --> ar_res["Arabic Resources"]
    zh_sim --> zh_res["Chinese Resources"]
    mn --> mn_res["Mongolian Resources"]
    
    en_res --> Resources
    ar_res --> Resources
    zh_res --> Resources
    mn_res --> Resources
```

Sources: [easyocr/config.py:30-43](), [easyocr/character/ar_char.txt](), [easyocr/character/fa_char.txt](), [easyocr/character/ur_char.txt](), [easyocr/dict/ar.txt](), [easyocr/dict/fa.txt](), [easyocr/dict/mn.txt](), [easyocr/dict/be.txt](), [easyocr/dict/uk.txt]()

### Character Sets

Character sets define the valid characters that can be recognized for each language. They are stored in two ways:

1. **Direct definition in config.py**: Most character sets are defined directly in the configuration file
2. **Separate character files**: Some languages (like Arabic, Persian, and Urdu) have separate character files

For example, the Arabic character set includes:
```
ا أ إ آ ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ى ي ء ئ ؤ ة
```

Each recognition model is configured with its specific character set in [easyocr/config.py:53-209]().

Sources: [easyocr/character/ar_char.txt](), [easyocr/character/fa_char.txt](), [easyocr/character/ur_char.txt]()

### Dictionaries

Dictionaries are language-specific word lists used for post-processing and accuracy improvement. These are stored as text files in the `easyocr/dict/` directory, with one word per line. For example:

- Arabic ([easyocr/dict/ar.txt]()):
  ```
  في
  من
  على
  إلى
  أن
  ...
  ```

- Mongolian ([easyocr/dict/mn.txt]()):
  ```
  нь
  гэж
  ч
  юм
  тэр
  ...
  ```

Dictionaries help improve recognition accuracy by suggesting corrections for words that are similar to known words in the language.

Sources: [easyocr/dict/ar.txt](), [easyocr/dict/fa.txt](), [easyocr/dict/mn.txt](), [easyocr/dict/be.txt](), [easyocr/dict/uk.txt]()

## Recognition Models

EasyOCR uses two generations of recognition models:

1. **Generation 1 (gen1)**: The original models covering all supported scripts
2. **Generation 2 (gen2)**: Improved models for better accuracy, available for select languages

### Model Organization Diagram

```mermaid
graph TD
    subgraph "Recognition Models"
        Models["Models"] --> Gen1["Generation 1 (gen1)"]
        Models --> Gen2["Generation 2 (gen2)"]
        
        Gen1 --> Latin1["latin_g1"]
        Gen1 --> Arabic1["arabic_g1"]
        Gen1 --> Cyrillic1["cyrillic_g1"]
        Gen1 --> CJK1["zh_sim_g1, zh_tra_g1, japanese_g1, korean_g1"]
        Gen1 --> Indic1["devanagari_g1, bengali_g1, tamil_g1"]
        Gen1 --> Thai1["thai_g1"]
        
        Gen2 --> Latin2["latin_g2"]
        Gen2 --> English2["english_g2"]
        Gen2 --> CJK2["zh_sim_g2, japanese_g2, korean_g2"]
        Gen2 --> Cyrillic2["cyrillic_g2"]
        Gen2 --> Indic2["telugu_g2, kannada_g2"]
    end
```

Each model is defined in the configuration file with:
- Filename
- Download URL
- MD5 checksum (for verification)
- Character set
- Symbol set

Sources: [easyocr/config.py:53-209]()

### Model Mapping to Languages

The mapping between languages and recognition models is handled automatically based on script families. When you specify a language code (e.g., 'en' for English), EasyOCR determines:

1. Which script family the language belongs to
2. Which model generation to use (preferring gen2 if available)
3. Which specific model file to load

For instance:
- English ('en') → latin_g2 or english_g2 model
- Arabic ('ar') → arabic_g1 model
- Russian ('ru') → cyrillic_g2 model if available, otherwise cyrillic_g1

Sources: [easyocr/config.py:30-43](), [easyocr/config.py:53-209]()

## Language Loading Process

When initializing an EasyOCR Reader with specific languages, the system follows this process:

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Config as "Configuration System"
    participant ModuleDir as "Module Directory"
    participant Models as "Model Repository"
    
    User->>Reader: Initialize(languages)
    Reader->>Config: Get model paths
    Config->>Reader: Return model configurations
    
    Reader->>ModuleDir: Check if models exist
    
    Note over Reader,ModuleDir: Optional download if models missing
    Reader->>Models: Download required models
    Models->>ModuleDir: Store downloaded models
    
    Reader->>ModuleDir: Load detection model
    Reader->>ModuleDir: Load recognition models for languages
    
    User->>Reader: readtext(image)
    Reader->>Reader: Process image through pipeline
    Reader->>User: Return recognized text
```

The configuration system uses environment variables to determine where to store and load models:
```python
MODULE_PATH = os.environ.get("EASYOCR_MODULE_PATH") or \
              os.environ.get("MODULE_PATH") or \
              os.path.expanduser("~/.EasyOCR/")
```

Sources: [easyocr/config.py:5-8]()

## Using Multiple Languages

EasyOCR allows you to use multiple languages simultaneously by providing a list of language codes when initializing the Reader:

```python
import easyocr
reader = easyocr.Reader(['en', 'ar', 'ja'])  # English, Arabic, Japanese
```

When multiple languages are specified:
1. All necessary recognition models are loaded (some languages may share models)
2. The system attempts to recognize text in any of the specified languages
3. Results include all recognized text, regardless of which language it belongs to

For optimal performance:
- Specify only the languages you expect to encounter
- List the most likely language first when possible
- Be aware that using many languages may increase processing time

Sources: [easyocr/config.py:30-43]()

## Language Configuration Structure

The language configuration in EasyOCR is centralized in the `config.py` file:

```mermaid
graph TD
    Config["easyocr/config.py"] --> LangLists["Language Lists"]
    Config --> RecModels["Recognition Models"]
    Config --> DetModels["Detection Models"]
    
    LangLists --> LatinList["latin_lang_list"]
    LangLists --> ArabicList["arabic_lang_list"]
    LangLists --> CyrillicList["cyrillic_lang_list"]
    LangLists --> BengaliList["bengali_lang_list"]
    LangLists --> DevanagariList["devanagari_lang_list"]
    LangLists --> OtherList["other_lang_list"]
    LangLists --> AllList["all_lang_list"]
    
    RecModels --> Gen1["gen1 Models"]
    RecModels --> Gen2["gen2 Models"]
    
    Gen1 --> LatinG1["latin_g1"]
    Gen1 --> ArabicG1["arabic_g1"]
    Gen1 --> CyrillicG1["cyrillic_g1"]
    
    Gen2 --> EnglishG2["english_g2"]
    Gen2 --> LatinG2["latin_g2"]
    Gen2 --> CyrillicG2["cyrillic_g2"]
```

The configuration defines:
1. Lists of language codes by script family
2. Character sets for each language/script
3. Model specifications including filenames and download URLs
4. Symbol sets for each model

Sources: [easyocr/config.py:30-43](), [easyocr/config.py:53-209]()

## Language Support Limitations

EasyOCR's language support has several limitations to be aware of:

1. **Variable Recognition Accuracy**: Recognition accuracy varies significantly between languages and scripts. Generally, Latin script languages have better support than others.

2. **Mixed-script Recognition Challenges**: Text mixing multiple scripts in the same line can be difficult to recognize accurately.

3. **Character Set Limitations**: Some languages may not have complete character set coverage, especially for rare characters or special symbols.

4. **Uneven Model Quality**: Not all languages have Generation 2 models, which typically provide better accuracy than Generation 1 models.

5. **Dictionary Limitations**: Dictionary-based post-processing may incorrectly "correct" valid but uncommon terms like technical vocabulary or proper nouns.

6. **Language-specific Features**: Some language-specific features (like right-to-left text flow in Arabic scripts) may require additional handling.

Sources: [easyocr/config.py:30-43](), [easyocr/config.py:144-209]()

## Adding Support for New Languages

Adding support for a new language involves several steps:

1. **Character Set Definition**: Create a character set file or add the characters to `config.py`
2. **Dictionary Creation**: Compile a dictionary of common words in the target language
3. **Model Training**: Train a recognition model for the language or adapt an existing model
4. **Configuration Update**: Add the language to the appropriate language list in `config.py`

For languages that use scripts already supported by EasyOCR, it may be possible to use existing models with a new dictionary and minimal configuration changes.

For more information on training custom models, see [Custom Models](#8.1) and [Training](#8.2).

Sources: [easyocr/config.py:30-43]()

---

# Page: Character Sets

# Character Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/ab_char.txt](easyocr/character/ab_char.txt)
- [easyocr/character/hi_char.txt](easyocr/character/hi_char.txt)
- [easyocr/character/kn.txt](easyocr/character/kn.txt)
- [easyocr/character/kn_char.txt](easyocr/character/kn_char.txt)
- [easyocr/character/mn_char.txt](easyocr/character/mn_char.txt)
- [easyocr/character/te.txt](easyocr/character/te.txt)
- [easyocr/character/te_char.txt](easyocr/character/te_char.txt)
- [easyocr/dict/hi.txt](easyocr/dict/hi.txt)
- [easyocr/dict/kn.txt](easyocr/dict/kn.txt)

</details>



Character sets in EasyOCR define the set of possible characters that can be recognized for each supported language. They serve as the output space for text recognition models and are a critical component of the multilingual OCR system. For information about dictionaries used for post-processing, see [Dictionaries](#7.2).

## Purpose and Role

Character sets fulfill several essential functions in the EasyOCR pipeline:

1. Define the recognition scope for each language
2. Map neural network outputs to actual characters
3. Support multiple writing systems (Latin, Cyrillic, CJK, Indic, Arabic, etc.)
4. Enable recognition of specialized characters for different languages

## Character Set Structure and Organization

EasyOCR stores character sets as plain text files in the `easyocr/character/` directory with a naming format of `{language_code}_char.txt`. Each file contains one character per line, including specific characters for that language.

```mermaid
graph TD
    subgraph "Character Set Organization"
        Root["easyocr/character/"] --> Latin["Latin Script Files<br>(en_char.txt, fr_char.txt, etc.)"]
        Root --> Cyrillic["Cyrillic Script Files<br>(ru_char.txt, mn_char.txt, etc.)"]
        Root --> CJK["CJK Script Files<br>(ch_sim_char.txt, ja_char.txt, etc.)"]
        Root --> Indic["Indic Script Files<br>(hi_char.txt, kn_char.txt, te_char.txt, etc.)"]
        Root --> Arabic["Arabic Script Files<br>(ar_char.txt, fa_char.txt, etc.)"]
        
        Latin --> EnFile["English Character Set<br>A-Z, a-z, 0-9, symbols"]
        Cyrillic --> MnFile["Mongolian Character Set<br>Cyrillic letters"]
        Indic --> HiFile["Hindi Character Set<br>Devanagari characters"]
        Indic --> KnFile["Kannada Character Set<br>Kannada characters"]
        Indic --> TeFile["Telugu Character Set<br>Telugu characters"]
    end
```

Sources: `easyocr/character/mn_char.txt`, `easyocr/character/hi_char.txt`, `easyocr/character/ab_char.txt`, `easyocr/character/kn_char.txt`, `easyocr/character/te_char.txt`

## Character Set Examples

Different script families have distinct characteristics:

### Cyrillic Script (Mongolian)
The Mongolian character set uses Cyrillic script and includes 70 characters:
- 35 uppercase letters (А-Я)
- 35 lowercase letters (а-я)

```
А
Б
В
...
я
```

### Indic Scripts
Indic scripts like Hindi (Devanagari) have complex character sets with:
- Base characters
- Vowel marks (diacritics)
- Conjunct forms
- Special symbols

```
अ
आ
इ
...
```

### Other Scripts
EasyOCR supports many other scripts with their unique characteristics:
- Abkhaz (modified Cyrillic)
- Kannada (Brahmic script)
- Telugu (Brahmic script)

Sources: `easyocr/character/mn_char.txt`, `easyocr/character/hi_char.txt`, `easyocr/character/ab_char.txt`, `easyocr/character/kn_char.txt`, `easyocr/character/te_char.txt`

## Integration with Recognition System

Character sets are tightly integrated with the text recognition process in EasyOCR:

```mermaid
flowchart TD
    subgraph "Recognition Process"
        Input["Text Region Image"] --> FeatureExtract["Feature Extraction<br>(CNN)"]
        FeatureExtract --> Sequence["Sequence Modeling<br>(BiLSTM)"]
        Sequence --> Predict["Prediction Layer"]
        
        CharSetFile["Character Set File<br>(language_code_char.txt)"] --> Reader["Reader.load_char_list()"]
        Reader --> CharMap["Character Mapping"]
        CharMap --> Predict
        
        Predict --> CharProbs["Character Probabilities"]
        CharProbs --> Decoder["CTC Decoder"]
        
        DictFile["Dictionary File<br>(optional)"] --> PostProc["Post-Processing"]
        Decoder --> PostProc
        PostProc --> Output["Final Text"]
    end
```

Sources: `easyocr/character/mn_char.txt`, `easyocr/character/hi_char.txt`

## Language Support Structure

Character sets are organized hierarchically by script family and language:

```mermaid
graph TD
    subgraph "Language Resource Organization"
        Scripts["Script Families"] --> Latin["Latin"]
        Scripts --> Cyrillic["Cyrillic"]
        Scripts --> CJK["CJK (Chinese, Japanese, Korean)"]
        Scripts --> Indic["Indic"]
        Scripts --> Arabic["Arabic"]
        
        Latin --> en["English (en_char.txt)"]
        Latin --> fr["French (fr_char.txt)"]
        Latin --> es["Spanish (es_char.txt)"]
        
        Cyrillic --> ru["Russian (ru_char.txt)"]
        Cyrillic --> mn["Mongolian (mn_char.txt)"]
        Cyrillic --> ab["Abkhaz (ab_char.txt)"]
        
        Indic --> hi["Hindi (hi_char.txt)"]
        Indic --> kn["Kannada (kn_char.txt)"]
        Indic --> te["Telugu (te_char.txt)"]
        
        CJK --> zh["Chinese (ch_sim_char.txt/ch_tra_char.txt)"]
        CJK --> ja["Japanese (ja_char.txt)"]
        CJK --> ko["Korean (ko_char.txt)"]
        
        Arabic --> ar["Arabic (ar_char.txt)"]
        Arabic --> fa["Persian (fa_char.txt)"]
    end
```

Sources: `easyocr/character/mn_char.txt`, `easyocr/character/hi_char.txt`, `easyocr/character/ab_char.txt`, `easyocr/character/kn_char.txt`, `easyocr/character/te_char.txt`

## Loading and Usage

When EasyOCR's `Reader` class is initialized with specific languages, it loads the corresponding character sets:

```mermaid
sequenceDiagram
    participant User
    participant Reader as Reader Class
    participant CharDir as character/ Directory
    participant Model as Recognition Model
    
    User->>Reader: Initialize(languages=['en', 'hi'])
    Reader->>CharDir: Load English character set (en_char.txt)
    Reader->>CharDir: Load Hindi character set (hi_char.txt)
    CharDir->>Reader: Return character lists
    Reader->>Reader: Process character lists
    Reader->>Model: Configure with character sets
    
    User->>Reader: readtext(image)
    Reader->>Model: Process image regions
    Model->>Model: Generate character probabilities
    Model->>Model: Map to character sets
    Model->>Reader: Return recognized text
    Reader->>User: Return final results
```

Sources: `easyocr/character/mn_char.txt`, `easyocr/character/hi_char.txt`

## Customization

Users can create custom character sets for specialized applications:

1. Create a new text file in the `easyocr/character/` directory using the naming convention `{language_code}_char.txt`
2. Add one character per line in the file
3. Include all characters needed for the specific language or application
4. Ensure the file ends with an empty line

Custom character sets are particularly useful for:
- Domain-specific character recognition
- Languages not officially supported
- Specialized symbols or notations

## Technical Considerations

- Each character set must include all possible characters for recognition
- The order of characters in the file is important and must match the model's expectations
- For new languages, both a character set and a trained model are needed
- Character sets work in conjunction with dictionaries but serve different purposes

Sources: `easyocr/character/mn_char.txt`, `easyocr/character/hi_char.txt`, `easyocr/character/ab_char.txt`, `easyocr/character/kn_char.txt`, `easyocr/character/te_char.txt`

---

# Page: Dictionaries

# Dictionaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/ar_char.txt](easyocr/character/ar_char.txt)
- [easyocr/character/be_char.txt](easyocr/character/be_char.txt)
- [easyocr/character/bg_char.txt](easyocr/character/bg_char.txt)
- [easyocr/character/fa_char.txt](easyocr/character/fa_char.txt)
- [easyocr/character/ta_char.txt](easyocr/character/ta_char.txt)
- [easyocr/character/uk_char.txt](easyocr/character/uk_char.txt)
- [easyocr/character/ur_char.txt](easyocr/character/ur_char.txt)
- [easyocr/dict/ar.txt](easyocr/dict/ar.txt)
- [easyocr/dict/be.txt](easyocr/dict/be.txt)
- [easyocr/dict/bg.txt](easyocr/dict/bg.txt)
- [easyocr/dict/fa.txt](easyocr/dict/fa.txt)
- [easyocr/dict/mn.txt](easyocr/dict/mn.txt)
- [easyocr/dict/ru.txt](easyocr/dict/ru.txt)
- [easyocr/dict/ta.txt](easyocr/dict/ta.txt)
- [easyocr/dict/ug.txt](easyocr/dict/ug.txt)
- [easyocr/dict/uk.txt](easyocr/dict/uk.txt)
- [easyocr/dict/ur.txt](easyocr/dict/ur.txt)

</details>



## Purpose and Scope

This document describes the dictionary system in EasyOCR, which provides language-specific word collections used for post-processing OCR results. Dictionaries are a crucial component of the language resources that improve recognition accuracy by validating and correcting recognized text against known words in the target language.

The dictionary system primarily serves to:
- Improve OCR accuracy by validating recognized words
- Suggest corrections for misrecognized text
- Help disambiguate between visually similar characters
- Increase confidence in recognition results when words match dictionary entries

For information about the character sets that work alongside dictionaries, see [Character Sets](#7.1).

## Dictionary Organization

EasyOCR dictionaries are organized by language and script family, stored as plain text files in the `easyocr/dict/` directory. Each dictionary follows a consistent format:

```
1|word1
2|word2
3|word3
...
```

Words are numbered sequentially and typically arranged by frequency of usage in the language, with the most common words appearing first. This frequency-based ordering optimizes correction suggestions by prioritizing commonly used words.

```mermaid
graph TD
    subgraph "Dictionary System Organization"
        dictDir["easyocr/dict/ Directory"]
        langDict["Language-specific Dictionaries"]
        dictDir --> langDict
        langDict --> mn["mn.txt (Mongolian)"]
        langDict --> ar["ar.txt (Arabic)"]
        langDict --> fa["fa.txt (Persian)"]
        langDict --> ta["ta.txt (Tamil)"]
        langDict --> be["be.txt (Belarusian)"]
        langDict --> uk["uk.txt (Ukrainian)"]
        langDict --> other["Other Languages"]
    end
```

Sources: easyocr/dict/mn.txt, easyocr/dict/ar.txt, easyocr/dict/fa.txt

## Integration in OCR Pipeline

The dictionary component operates during the post-processing phase of the OCR process, after the initial text recognition has been performed:

```mermaid
sequenceDiagram
    participant Image as "Input Image"
    participant Detection as "Text Detection"
    participant Recognition as "Text Recognition"
    participant Dictionary as "Dictionary Component"
    participant Output as "Final Output"
    
    Image->>Detection: Image data
    Detection->>Recognition: Text regions
    Recognition->>Dictionary: Initial text strings
    
    activate Dictionary
    note over Dictionary: Optional post-processing step
    Dictionary->>Dictionary: Check against word list
    Dictionary->>Dictionary: Suggest corrections
    Dictionary->>Output: Corrected text
    deactivate Dictionary
```

The dictionary-based correction is optional and can be controlled through parameters when initializing the Reader or calling the readtext() method.

Sources: OCR Processing Pipeline diagram

## Available Dictionaries

EasyOCR provides dictionaries for many languages across different script families. The dictionaries vary in size and comprehensiveness:

| Language | File | Approximate Entries | Script Family |
|----------|------|---------------------|---------------|
| Mongolian | mn.txt | 3,500+ words | Cyrillic |
| Arabic | ar.txt | 2,300+ words | Arabic |
| Tamil | ta.txt | 2,500+ words | Indic |
| Farsi/Persian | fa.txt | 300+ words | Arabic |
| Belarusian | be.txt | 12,000+ words | Cyrillic |
| Ukrainian | uk.txt | 42,000+ words | Cyrillic |
| Bulgarian | bg.txt | 1,000+ words | Cyrillic |
| Urdu | ur.txt | 1,000+ words | Arabic |

The dictionaries are organized by script family to align with the character recognition models.

```mermaid
graph TD
    subgraph "Language Resources"
        dict["Dictionaries"]
        charset["Character Sets"]
    end
    
    subgraph "Script Families"
        latin["Latin Script"]
        cyrillic["Cyrillic Script"]
        arabic["Arabic Script"]
        indic["Indic Script"]
        cjk["CJK Script"]
    end
    
    dict --> latin
    dict --> cyrillic
    dict --> arabic
    dict --> indic
    dict --> cjk
    
    cyrillic --> ru["Russian"]
    cyrillic --> mn["Mongolian (mn.txt)"]
    cyrillic --> be["Belarusian (be.txt)"]
    cyrillic --> uk["Ukrainian (uk.txt)"]
    
    arabic --> ar["Arabic (ar.txt)"]
    arabic --> fa["Persian (fa.txt)"]
    arabic --> ur["Urdu (ur.txt)"]
    
    indic --> ta["Tamil (ta.txt)"]
    
    charset -.-> dict
```

Sources: easyocr/dict/mn.txt, easyocr/dict/ar.txt, easyocr/dict/ta.txt, easyocr/dict/fa.txt, easyocr/dict/be.txt, easyocr/dict/uk.txt, easyocr/dict/ur.txt, easyocr/dict/bg.txt

## Dictionary Content Analysis

Dictionary files contain words that are essential for the target language. Let's examine some examples:

### Mongolian Dictionary (mn.txt)
The Mongolian dictionary begins with high-frequency words:
```
1|нь
2|гэж
3|ч
4|юм
5|тэр
6|энэ
7|л
8|би
```

### Arabic Dictionary (ar.txt)
The Arabic dictionary similarly starts with common prepositions and conjunctions:
```
1|في
2|من
3|على
4|إلى
5|أن
6|تصنيف
7|عن
8|التي
```

This frequency-based organization ensures that the most common words are considered first during correction, which generally improves accuracy.

Sources: easyocr/dict/mn.txt, easyocr/dict/ar.txt

## Using Dictionaries in the OCR Process

When using EasyOCR, the dictionary component works as follows:

1. The Reader loads the appropriate dictionaries for the specified languages
2. During recognition, text is first detected and recognized based on visual features
3. In post-processing, recognized words can be validated against the dictionary
4. Words not found in the dictionary may be corrected based on similarity to known words
5. Corrections are prioritized by word frequency and edit distance

```mermaid
flowchart TD
    subgraph "OCR Processing"
        img["Image Input"]
        preproc["Preprocess Image"]
        detection["Text Detection"]
        recog["Text Recognition"]
        postproc["Post-Processing"]
        output["Final Output"]
        
        img --> preproc
        preproc --> detection
        detection --> recog
        recog --> postproc
        postproc --> output
    end
    
    subgraph "Dictionary Processing"
        load["Load Dictionary"]
        validate["Validate Words"]
        suggest["Suggest Corrections"]
        apply["Apply Corrections"]
        
        load --> validate
        validate --> suggest
        suggest --> apply
    end
    
    language["Language Selection"] --> load
    recog --> validate
    apply --> postproc
```

Sources: OCR Processing Pipeline diagram

## Custom Dictionaries

Users can create and use custom dictionaries to improve recognition for specific domains, languages, or use cases. This is particularly valuable for specialized terminology or languages with limited support.

### Creating a Custom Dictionary

To create a custom dictionary:

1. Create a plain text file with one word per line
2. Order words by frequency (most common first) for optimal results
3. Use the same format as existing dictionaries (number followed by pipe symbol followed by word)
4. Save the file with an appropriate name, typically using the language code

### Using a Custom Dictionary

To use a custom dictionary with EasyOCR:

```python
# Using a custom dictionary
reader = easyocr.Reader(['en'], dictionary='custom_en')

# Using a custom dictionary at a specific path
reader = easyocr.Reader(['en'], dictionary='/path/to/custom_en.txt')
```

### Best Practices for Custom Dictionaries

- Include domain-specific terminology relevant to your use case
- Add common variations and potential misspellings of important terms
- Maintain frequency ordering with most common words first
- Test and refine based on actual OCR results in your application
- Balance dictionary size with performance considerations

Sources: System architecture diagrams, dictionary file examples

## Technical Implementation

The dictionary correction mechanism operates as part of the post-processing stage in the EasyOCR pipeline. The implementation likely uses the following approach:

1. **Dictionary Loading**: When a Reader is initialized with specific languages, the corresponding dictionary files are loaded into memory
2. **Word Matching**: Recognized text is compared against dictionary entries
3. **Correction Algorithms**: Edit distance calculations (like Levenshtein distance) are used to find similar words
4. **Prioritization**: Corrections are ranked based on word frequency and similarity scores
5. **Application**: The most probable corrections are applied to the text

```mermaid
flowchart TD
    subgraph "Dictionary Implementation"
        initReader["Initialize Reader"]
        loadDict["Load Dictionary Files"]
        buildDS["Build Search Data Structure"]
        processImg["Process Image"]
        initialRec["Initial Recognition"]
        dictLookup["Dictionary Lookup"]
        calcDist["Calculate Edit Distances"]
        rankCorr["Rank Corrections"]
        applyCorr["Apply Corrections"]
        finalOutput["Final Output"]
        
        initReader --> loadDict
        loadDict --> buildDS
        buildDS --> processImg
        processImg --> initialRec
        initialRec --> dictLookup
        dictLookup --> calcDist
        calcDist --> rankCorr
        rankCorr --> applyCorr
        applyCorr --> finalOutput
    end
```

Sources: Dictionary file examples, system architecture diagrams

## Conclusion

The dictionary system in EasyOCR provides an important mechanism for improving OCR accuracy through post-processing. By validating recognized text against language-specific word lists, the system can correct common recognition errors and increase confidence in results. The frequency-based organization of dictionaries optimizes this process by prioritizing common words.

For users working with specialized content or languages, custom dictionaries offer a powerful way to enhance recognition accuracy for domain-specific applications.

Sources: All dictionary files, OCR Processing Pipeline diagram

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyocr/character/bn_char.txt](easyocr/character/bn_char.txt)
- [easyocr/character/braille_char.txt](easyocr/character/braille_char.txt)
- [easyocr/character/kas_char.txt](easyocr/character/kas_char.txt)
- [easyocr/character/mr_char.txt](easyocr/character/mr_char.txt)
- [easyocr/character/ne_char.txt](easyocr/character/ne_char.txt)
- [easyocr/character/os_char.txt](easyocr/character/os_char.txt)
- [easyocr/character/ps_char.txt](easyocr/character/ps_char.txt)
- [easyocr/character/si_char.txt](easyocr/character/si_char.txt)
- [easyocr/character/tjk_char.txt](easyocr/character/tjk_char.txt)
- [easyocr/config.py](easyocr/config.py)
- [easyocr/dict/bn.txt](easyocr/dict/bn.txt)
- [easyocr/dict/braille.txt](easyocr/dict/braille.txt)
- [easyocr/dict/kas.txt](easyocr/dict/kas.txt)
- [easyocr/dict/mr.txt](easyocr/dict/mr.txt)
- [easyocr/dict/ne.txt](easyocr/dict/ne.txt)
- [easyocr/dict/os.txt](easyocr/dict/os.txt)
- [easyocr/dict/ps.txt](easyocr/dict/ps.txt)
- [easyocr/dict/si.txt](easyocr/dict/si.txt)
- [easyocr/dict/tjk.txt](easyocr/dict/tjk.txt)

</details>



This document provides a comprehensive overview of all languages supported by EasyOCR, their organization into script families, available recognition models, and associated character sets. For information about language-specific dictionaries and post-processing, see [Dictionaries](#7.2).

## Language Support Overview

EasyOCR supports 86 languages across 6 script families, with each language using either Generation 1 (Gen1) or Generation 2 (Gen2) recognition models. Languages are organized in the codebase by script family, with each family sharing common character sets and recognition models.

```mermaid
graph TD
    subgraph "Language Support System"
        LangConfig["Language Config System"]
        Recognition["Recognition Models"]
        CharSets["Character Sets"]
        Dictionary["Dictionaries"]
        
        LangConfig --> |"defines"| ScriptFamilies
        ScriptFamilies --> |"contains"| Languages
        Languages --> |"uses"| Recognition
        Languages --> |"uses"| CharSets
        Languages --> |"uses"| Dictionary
    end
    
    subgraph "Script Families"
        Latin["Latin Script<br>(41 languages)"]
        Arabic["Arabic Script<br>(4 languages)"]
        Bengali["Bengali Script<br>(3 languages)"]
        Cyrillic["Cyrillic Script<br>(17 languages)"]
        Devanagari["Devanagari Script<br>(13 languages)"]
        Other["Other Scripts<br>(8 languages)"]
    end
    
    subgraph "Model Generations"
        Gen1["Generation 1 Models"]
        Gen2["Generation 2 Models"]
    end
    
    ScriptFamilies --> Latin
    ScriptFamilies --> Arabic
    ScriptFamilies --> Bengali
    ScriptFamilies --> Cyrillic
    ScriptFamilies --> Devanagari
    ScriptFamilies --> Other
    
    Recognition --> Gen1
    Recognition --> Gen2
```

Sources: [easyocr/config.py:30-43]()

## Supported Languages by Script Family

EasyOCR organizes languages into script families, with each family sharing common character sets and recognition models. The following table shows all supported languages grouped by script family.

### Latin Script Family (41 languages)

| Code | Language | Gen1 | Gen2 |
|------|----------|------|------|
| af | Afrikaans | ✓ | ✓ |
| az | Azerbaijani | ✓ | ✓ |
| bs | Bosnian | ✓ | ✓ |
| cs | Czech | ✓ | ✓ |
| cy | Welsh | ✓ | ✓ |
| da | Danish | ✓ | ✓ |
| de | German | ✓ | ✓ |
| en | English | ✓ | ✓ |
| es | Spanish | ✓ | ✓ |
| et | Estonian | ✓ | ✓ |
| fr | French | ✓ | ✓ |
| ga | Irish | ✓ | ✓ |
| hr | Croatian | ✓ | ✓ |
| hu | Hungarian | ✓ | ✓ |
| id | Indonesian | ✓ | ✓ |
| is | Icelandic | ✓ | ✓ |
| it | Italian | ✓ | ✓ |
| ku | Kurdish | ✓ | ✓ |
| la | Latin | ✓ | ✓ |
| lt | Lithuanian | ✓ | ✓ |
| lv | Latvian | ✓ | ✓ |
| mi | Maori | ✓ | ✓ |
| ms | Malay | ✓ | ✓ |
| mt | Maltese | ✓ | ✓ |
| nl | Dutch | ✓ | ✓ |
| no | Norwegian | ✓ | ✓ |
| oc | Occitan | ✓ | ✓ |
| pi | Pali | ✓ | ✓ |
| pl | Polish | ✓ | ✓ |
| pt | Portuguese | ✓ | ✓ |
| ro | Romanian | ✓ | ✓ |
| rs_latin | Serbian (Latin) | ✓ | ✓ |
| sk | Slovak | ✓ | ✓ |
| sl | Slovenian | ✓ | ✓ |
| sq | Albanian | ✓ | ✓ |
| sv | Swedish | ✓ | ✓ |
| sw | Swahili | ✓ | ✓ |
| tl | Tagalog | ✓ | ✓ |
| tr | Turkish | ✓ | ✓ |
| uz | Uzbek | ✓ | ✓ |
| vi | Vietnamese | ✓ | ✓ |

Sources: [easyocr/config.py:30-33](), [easyocr/config.py:54-62](), [easyocr/config.py:153-159]()

### Arabic Script Family (4 languages)

| Code | Language | Gen1 | Gen2 |
|------|----------|------|------|
| ar | Arabic | ✓ | - |
| fa | Persian | ✓ | - |
| ug | Uyghur | ✓ | - |
| ur | Urdu | ✓ | - |

Sources: [easyocr/config.py:34](), [easyocr/config.py:119-125]()

### Bengali Script Family (3 languages)

| Code | Language | Gen1 | Gen2 |
|------|----------|------|------|
| bn | Bengali | ✓ | - |
| as | Assamese | ✓ | - |
| mni | Manipuri | ✓ | - |

Sources: [easyocr/config.py:35](), [easyocr/config.py:135-141]()

### Cyrillic Script Family (17 languages)

| Code | Language | Gen1 | Gen2 |
|------|----------|------|------|
| ru | Russian | ✓ | ✓ |
| rs_cyrillic | Serbian (Cyrillic) | ✓ | ✓ |
| be | Belarusian | ✓ | ✓ |
| bg | Bulgarian | ✓ | ✓ |
| uk | Ukrainian | ✓ | ✓ |
| mn | Mongolian | ✓ | ✓ |
| abq | Abaza | ✓ | ✓ |
| ady | Adyghe | ✓ | ✓ |
| kbd | Kabardian | ✓ | ✓ |
| ava | Avar | ✓ | ✓ |
| dar | Dargwa | ✓ | ✓ |
| inh | Ingush | ✓ | ✓ |
| che | Chechen | ✓ | ✓ |
| lbe | Lak | ✓ | ✓ |
| lez | Lezgian | ✓ | ✓ |
| tab | Tabassaran | ✓ | ✓ |
| tjk | Tajik | ✓ | ✓ |

Sources: [easyocr/config.py:36-37](), [easyocr/config.py:111-117](), [easyocr/config.py:201-207]()

### Devanagari Script Family (13 languages)

| Code | Language | Gen1 | Gen2 |
|------|----------|------|------|
| hi | Hindi | ✓ | - |
| mr | Marathi | ✓ | - |
| ne | Nepali | ✓ | - |
| bh | Bihari | ✓ | - |
| mai | Maithili | ✓ | - |
| ang | Angika | ✓ | - |
| bho | Bhojpuri | ✓ | - |
| mah | Mahasu | ✓ | - |
| sck | Sadri | ✓ | - |
| new | Newari | ✓ | - |
| gom | Goan Konkani | ✓ | - |
| sa | Sanskrit | ✓ | - |
| bgc | Haryanvi | ✓ | - |

Sources: [easyocr/config.py:38-39](), [easyocr/config.py:103-109](), [easyocr/character/ne_char.txt]()

### Other Scripts (8 languages)

| Code | Language | Gen1 | Gen2 |
|------|----------|------|------|
| th | Thai | ✓ | - |
| ch_sim | Chinese (Simplified) | ✓ | ✓ |
| ch_tra | Chinese (Traditional) | ✓ | - |
| ja | Japanese | ✓ | ✓ |
| ko | Korean | ✓ | ✓ |
| ta | Tamil | ✓ | - |
| te | Telugu | - | ✓ |
| kn | Kannada | - | ✓ |

Sources: [easyocr/config.py:40](), [easyocr/config.py:63-77](), [easyocr/config.py:79-93](), [easyocr/config.py:95-101](), [easyocr/config.py:127-133](), [easyocr/config.py:161-175](), [easyocr/config.py:185-199]()

## Recognition Models

EasyOCR uses two generations of recognition models to support different languages:

### Generation 1 (Gen1) Models

Gen1 models support all script families and serve as the base recognition models for most languages. They are available for all supported languages except Telugu and Kannada.

| Model | Script Family | URL | File Name |
|-------|--------------|-----|-----------|
| latin_g1 | Latin | `latin.zip` | `latin.pth` |
| zh_tra_g1 | Chinese (Traditional) | `chinese.zip` | `chinese.pth` |
| zh_sim_g1 | Chinese (Simplified) | `chinese_sim.zip` | `chinese_sim.pth` |
| japanese_g1 | Japanese | `japanese.zip` | `japanese.pth` |
| korean_g1 | Korean | `korean.zip` | `korean.pth` |
| thai_g1 | Thai | `thai.zip` | `thai.pth` |
| devanagari_g1 | Devanagari | `devanagari.zip` | `devanagari.pth` |
| cyrillic_g1 | Cyrillic | `cyrillic.zip` | `cyrillic.pth` |
| arabic_g1 | Arabic | `arabic.zip` | `arabic.pth` |
| tamil_g1 | Tamil | `tamil.zip` | `tamil.pth` |
| bengali_g1 | Bengali | `bengali.zip` | `bengali.pth` |

Sources: [easyocr/config.py:54-142]()

### Generation 2 (Gen2) Models

Gen2 models provide improved accuracy for specific languages. They are available for English, Latin scripts, Chinese (Simplified), Japanese, Korean, Telugu, Kannada, and Cyrillic scripts.

| Model | Language/Script | URL | File Name |
|-------|-----------------|-----|-----------|
| english_g2 | English | `english_g2.zip` | `english_g2.pth` |
| latin_g2 | Latin Scripts | `latin_g2.zip` | `latin_g2.pth` |
| zh_sim_g2 | Chinese (Simplified) | `zh_sim_g2.zip` | `zh_sim_g2.pth` |
| japanese_g2 | Japanese | `japanese_g2.zip` | `japanese_g2.pth` |
| korean_g2 | Korean | `korean_g2.zip` | `korean_g2.pth` |
| telugu_g2 | Telugu | `telugu.zip` | `telugu.pth` |
| kannada_g2 | Kannada | `kannada.zip` | `kannada.pth` |
| cyrillic_g2 | Cyrillic Scripts | `cyrillic_g2.zip` | `cyrillic_g2.pth` |

Sources: [easyocr/config.py:144-208]()

```mermaid
flowchart TD
    subgraph "Model Selection Process"
        language["Language Selection"]
        modelGen["Model Generation Selection"]
        download["Model Download (if needed)"]
        load["Load Recognition Model"]
        detect["Text Detection"]
        recognize["Text Recognition"]
        
        language --> script["Script Family Identification"]
        script --> |"identifies script model"| modelPaths["Model Path Resolution"]
        modelPaths --> modelGen
        modelGen --> |"Gen2 preferred if available"| modelFile["Model File Selection"]
        modelFile --> |"check if exists"| download
        download --> load
        load --> recognize
    end
    
    subgraph "Model Generations"
        gen1["Generation 1 Models"]
        gen2["Generation 2 Models"]
        
        gen1 --> |"all script families"| allScripts["All Script Families"]
        gen2 --> |"select languages"| improvedLangs["Selected Languages with Enhanced Accuracy"]
    end
    
    modelGen --> gen1
    modelGen --> gen2
```

Sources: [easyocr/config.py:53-210]()

## Character Sets

Each language or script family has a defined character set used for recognition. These character sets include all characters, symbols, and special characters that the model can recognize.

### Latin Script Character Set

All Latin script languages share a common character set that includes:
- Basic Latin alphabet (uppercase and lowercase)
- Numbers
- Punctuation and special characters
- Extended Latin characters with diacritics
- Common symbols

```
0123456789!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzÀÁÂÃÄÅÆÇÈÉÊËÍÎÑÒÓÔÕÖØÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿąęĮįıŁłŒœŠšųŽž
```

Sources: [easyocr/config.py:59-61]()

### Extended Latin Script Character Set (Gen2)

The Generation 2 Latin model supports an extended character set:

```
!"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz{|}~ªÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿĀāĂăĄąĆćČčĎďĐđĒēĖėĘęĚěĞğĨĩĪīĮįİıĶķĹĺĻļĽľŁłŃńŅņŇňŒœŔŕŘřŚśŞşŠšŤťŨũŪūŮůŲųŸŹźŻżŽžƏƠơƯưȘșȚțə̇...
```

Sources: [easyocr/config.py:158-159]()

### Devanagari Script Character Set

```
0123456789!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.ँंःअअंअःआइईउऊऋएऐऑओऔकखगघङचछजझञटठडढणतथदधनऩपफबभमयरऱलळवशषसह़ािीुूृॅेैॉोौ्ॐ॒क़ख़ग़ज़ड़ढ़फ़ॠ।०१२३४५६७८९॰
```

Sources: [easyocr/config.py:108-109](), [easyocr/character/ne_char.txt]()

### Marathi Character Set

```
अआइईउऊऋएऐऑओऔअंअःकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ१२३४५६७८९०ेािोीूु्ंॉृैऱँॅःौ़
```

Sources: [easyocr/character/mr_char.txt]()

### Cyrillic Script Character Set

```
0123456789!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZЁЂЄІЇЈЉЊЋЎЏАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяёђєіїјљњћўџҐґҮүө
```

Sources: [easyocr/config.py:116-117]()

### Enhanced Cyrillic Character Set (Gen2)

```
0123456789!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ €₽ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzАБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюяЂђЃѓЄєІіЇїЈјЉљЊњЋћЌќЎўЏџҐґҒғҚқҮүҲҳҶҷӀӏӢӣӨөӮӯ
```

Sources: [easyocr/config.py:206-207]()

### Arabic Script Character Set

```
0123456789!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ٠١٢٣٤٥٦٧٨٩«»؟،؛ءآأؤإئااًبةتثجحخدذرزسشصضطظعغفقكلمنهوىيًٌٍَُِّْٰٓٔٱٹپچڈڑژکڭگںھۀہۂۃۆۇۈۋیېےۓە
```

The Arabic script also includes special symbols:
```
«»؟،؛٠١٢٣٤٥٦٧٨٩
```

Sources: [easyocr/config.py:124-125](), [easyocr/dict/kas.txt]()

### Bengali Script Character Set

```
0123456789!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ।ঁংঃঅআইঈউঊঋঌএঐওঔকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ়ািীুূৃেৈোৌ্ৎড়ঢ়য়০১২৩৪৫৬৭৮৯
```

Sources: [easyocr/config.py:141](), [easyocr/dict/bn.txt]()

### East Asian Script Character Sets

East Asian languages (Chinese, Japanese, Korean) have extensive character sets that include thousands of characters:

- **Chinese (Simplified)**: Over 6,000 characters including simplified Chinese characters
- **Chinese (Traditional)**: Traditional Chinese characters with over 8,000 characters
- **Japanese**: Includes Hiragana, Katakana, and Kanji characters
- **Korean**: Includes Hangul characters

Sources: [easyocr/config.py:67-76](), [easyocr/config.py:79-93](), [easyocr/config.py:174-183]()

## Language Resources and Model Loading

When EasyOCR is initialized with specific languages, it dynamically loads the appropriate language resources and models.

```mermaid
flowchart TD
    subgraph "Language Resource Loading"
        init["Reader Initialization<br>with language list"]
        config["Load Configuration"]
        scriptId["Identify Script Families"]
        modelSelect["Select Appropriate Models"]
        download["Download Models if Needed"]
        loadRes["Load Language Resources"]
        loadModel["Load Recognition Models"]
        
        init --> config
        config --> scriptId
        scriptId --> modelSelect
        modelSelect --> |"check if local"| download
        download --> loadRes
        loadRes --> loadModel
    end
    
    subgraph "Language Resources"
        charSets["Character Sets"]
        dictionaries["Dictionaries"]
        symbols["Symbols"]
        modelsGen1["Generation 1 Models"]
        modelsGen2["Generation 2 Models"]
    end
    
    loadRes --> charSets
    loadRes --> dictionaries
    loadRes --> symbols
    loadModel --> modelsGen1
    loadModel --> |"if available"| modelsGen2
```

Sources: [easyocr/config.py:5-8](), [easyocr/config.py:44-52]()

## Multi-Language Recognition

EasyOCR supports recognition in multiple languages simultaneously. When multiple languages are specified, the system loads all necessary models and tries to recognize text using each language model. The final result is determined based on confidence scores.

For optimal performance:
- Limit the number of languages for better speed
- Prioritize languages when recognition quality is important
- Models from the same script family share resources
- Gen2 models generally have better accuracy than Gen1 models

Languages can be specified as a list when initializing the Reader:

```python
reader = easyocr.Reader(['en', 'fr', 'de'])  # English, French, German
```

When detecting text in multiple languages, EasyOCR applies each language model and selects the result with the highest confidence score.

Sources: [easyocr/config.py:42-43]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



This document covers advanced features and customization options available in EasyOCR, intended for users who need fine-grained control over the detection and recognition processes, custom models, or performance optimization.

For basic usage information, see [Basic Usage](#3). For information about training custom models, see [Custom Models](#8.1) and [Training](#8.2). For detailed performance optimization techniques, see [Performance Optimization](#8.3).

## Advanced Reader Configuration

When initializing the EasyOCR Reader, you can customize numerous aspects of its behavior through parameters. This section details the advanced initialization options that control model selection, hardware utilization, and module configuration.

### Reader Initialization Parameters

```mermaid
graph TD
    subgraph "Reader Initialization"
        Reader["Reader Class"] --> InitParams["Init Parameters"]
        
        InitParams --> ModelPaths["model_storage_directory<br/>user_network_directory"]
        InitParams --> DetChoice["detect_network<br/>(craft, dbnet18)"]
        InitParams --> RecogChoice["recog_network<br/>(standard, generation1, generation2, custom)"]
        InitParams --> DeviceChoice["gpu<br/>(True, False, cuda, mps)"]
        InitParams --> OptimChoice["quantize<br/>download_enabled<br/>cudnn_benchmark"]
    end

    subgraph "Detection Module"
        Reader --> |"Initializes"| Detector["Detector"]
        DetChoice --> |"Selects"| DetImpl["Detection Implementation"]
        DetImpl --> |"CRAFT"| CRAFTDetect["CRAFT Detector"]
        DetImpl --> |"DBNet"| DBNetDetect["DBNet Detector"]
    end
    
    subgraph "Recognition Module"
        Reader --> |"Initializes"| Recognizer["Recognizer"]
        RecogChoice --> |"Selects"| RecogImpl["Recognition Implementation"]
        RecogImpl --> |"Standard"| StandardRecog["Auto-selected Model"]
        RecogImpl --> |"Generation1"| Gen1Recog["Generation 1 Models"]
        RecogImpl --> |"Generation2"| Gen2Recog["Generation 2 Models"]
        RecogImpl --> |"Custom"| CustomRecog["User-defined Models"]
    end
```

Sources: [easyocr/easyocr.py:30-36]()

The EasyOCR Reader class accepts the following advanced initialization parameters:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `lang_list` | List of language codes | Required | `['en', 'ja']` |
| `gpu` | Enable GPU support | `True` | `True`, `False`, `'cuda'`, `'mps'` |
| `model_storage_directory` | Path to model storage | Default path | `/path/to/models` |
| `user_network_directory` | Path to custom networks | Default path | `/path/to/networks` |
| `detect_network` | Detection network to use | `'craft'` | `'craft'`, `'dbnet18'` |
| `recog_network` | Recognition network to use | `'standard'` | `'standard'`, `'generation1'`, `'generation2'`, custom name |
| `download_enabled` | Allow downloading models | `True` | `True`, `False` |
| `detector` | Initialize detector module | `True` | `True`, `False` |
| `recognizer` | Initialize recognizer module | `True` | `True`, `False` |
| `verbose` | Show detailed output | `True` | `True`, `False` |
| `quantize` | Use quantized models for CPU | `True` | `True`, `False` |
| `cudnn_benchmark` | Enable cudnn benchmark | `False` | `True`, `False` |

Sources: [easyocr/easyocr.py:32-36]()

### Model Directories and Custom Networks

By default, EasyOCR stores models in `~/.EasyOCR/model`. You can customize this location by setting the `model_storage_directory` parameter. Similarly, custom network definitions are stored in `~/.EasyOCR/user_network` by default, which can be changed with the `user_network_directory` parameter.

```python
reader = easyocr.Reader(
    ['en'], 
    model_storage_directory='/custom/path/to/models',
    user_network_directory='/custom/path/to/networks'
)
```

When using custom model directories, ensure that the models follow the expected naming conventions and are compatible with EasyOCR's architecture.

Sources: [easyocr/easyocr.py:57-66]()

### Detection Network Selection

EasyOCR offers two text detection algorithms:

1. **CRAFT** (Character Region Awareness For Text detection) - Default
2. **DBNet** (Differentiable Binarization Network) - Faster alternative

You can select the detection network when initializing the Reader:

```python
# Use DBNet for detection
reader = easyocr.Reader(['en'], detect_network='dbnet18')
```

You can also change the detection network after initialization:

```python
# Initialize with default CRAFT
reader = easyocr.Reader(['en'])

# Switch to DBNet later
reader.setDetector('dbnet18')
```

Sources: [easyocr/easyocr.py:235-280](), [easyocr/detection.py:74-92]()

### Recognition Network Selection

EasyOCR provides several options for text recognition models:

1. **Standard** (default): Automatically selects the appropriate model based on languages.
2. **Generation 1**: First-generation models, larger size but with good accuracy.
3. **Generation 2**: Newer, smaller, and faster models with similar accuracy.
4. **Custom models**: User-created recognition models.

You can specify which recognition model to use during initialization:

```python
# Use Generation 2 English model
reader = easyocr.Reader(['en'], recog_network='english_g2')

# Use Generation 1 Latin model for multiple languages
reader = easyocr.Reader(['en', 'fr', 'de', 'es'], recog_network='latin_g1')

# Use a custom model
reader = easyocr.Reader(['en'], recog_network='my_custom_model')
```

Sources: [easyocr/easyocr.py:94-207]()

### Hardware Acceleration

EasyOCR defaults to using GPU if available, but you can control hardware usage through the `gpu` parameter:

```python
# Force CPU usage
reader = easyocr.Reader(['en'], gpu=False)

# Explicitly specify CUDA
reader = easyocr.Reader(['en'], gpu='cuda')

# Use Apple Silicon (Metal Performance Shaders)
reader = easyocr.Reader(['en'], gpu='mps')
```

For CPU mode, enabling quantization (default) can significantly improve performance.

Sources: [easyocr/easyocr.py:68-82]()

## Advanced Text Detection

The text detection phase identifies regions in an image that contain text. EasyOCR provides fine-grained control over this process through numerous parameters.

### Detection Pipeline and Parameters

```mermaid
flowchart TD
    subgraph "Detection Pipeline"
        ReadText["readtext()"] --> Detect["detect()"]
        Detect --> |"Calls"| GetTextBox["get_textbox()"]
        GetTextBox --> TestNet["test_net()<br/>Generates probability maps"]
        TestNet --> Boxes["Text Bounding Boxes"]
        
        Detect --> |"Calls"| GroupTextBox["group_text_box()<br/>Groups boxes by orientation & position"]
        
        GroupTextBox --> Horizontal["Horizontal Text Boxes"]
        GroupTextBox --> Free["Free (Angled) Text Boxes"]
    end
    
    subgraph "Detection Parameters"
        DetParams["Detection Parameters"] --> TextThreshold["text_threshold<br/>(text confidence)"]
        DetParams --> LinkThreshold["link_threshold<br/>(text linkage)"]
        DetParams --> LowText["low_text<br/>(text score lower bound)"]
        DetParams --> CanvasSize["canvas_size<br/>(maximum image size)"]
        DetParams --> MagRatio["mag_ratio<br/>(image magnification)"]
        DetParams --> MinSize["min_size<br/>(minimum text box size)"]
        DetParams --> SlopeThreshold["slope_ths<br/>(horizontal text threshold)"]
        DetParams --> HeightThreshold["height_ths<br/>(text height variation)"]
        DetParams --> WidthThreshold["width_ths<br/>(text width variation)"]
        DetParams --> AddMargin["add_margin<br/>(box expansion ratio)"]
    end
    
    Detect --> DetParams
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/detection.py:92-110](), [easyocr/utils.py:450-555]()

### Detection Parameters Explained

Detection parameters control how text regions are identified and grouped:

| Parameter | Description | Default | Range | Effect |
|-----------|-------------|---------|-------|--------|
| `text_threshold` | Text confidence threshold | 0.7 | 0.0 - 1.0 | Higher = fewer false positives, may miss low-contrast text |
| `link_threshold` | Text linkage confidence threshold | 0.4 | 0.0 - 1.0 | Higher = separate letters, lower = merge characters |
| `low_text` | Minimum text score to consider | 0.4 | 0.0 - 1.0 | Lower = catch more text, higher = stricter filtering |
| `canvas_size` | Maximum processed image size | 2560 | 1000+ | Larger = better for small text, slower processing |
| `mag_ratio` | Image magnification ratio | 1.0 | 1.0 - 3.0 | Higher = better for small text, slower processing |
| `min_size` | Minimum text box size in pixels | 20 | 10+ | Lower = detect smaller text, more false positives |
| `slope_ths` | Maximum slope for horizontal text | 0.1 | 0.0 - 1.0 | Higher = more tolerant to slanted text in horizontal groups |
| `ycenter_ths` | Y-center alignment threshold | 0.5 | 0.0 - 1.0 | Lower = stricter line alignment |
| `height_ths` | Height variation threshold | 0.5 | 0.0 - 1.0 | Lower = stricter text size uniformity in a line |
| `width_ths` | Width tolerance for merging | 0.5 | 0.0 - 3.0 | Higher = more aggressive merging of adjacent boxes |
| `add_margin` | Margin around text boxes | 0.1 | 0.0 - 0.5 | Higher = larger boxes, useful for complex scripts |

You can adjust these parameters through the `readtext()` method:

```python
results = reader.readtext(
    'image.jpg',
    text_threshold=0.8,    # Higher confidence threshold
    low_text=0.3,          # More tolerant to low contrast
    min_size=10,           # Detect smaller text
    slope_ths=0.2,         # More tolerant to slanted text
    add_margin=0.15,       # Add larger margins
)
```

Sources: [easyocr/easyocr.py:440-474]()

### Comparing CRAFT and DBNet Detectors

| Feature | CRAFT | DBNet18 |
|---------|-------|---------|
| Architecture | Character-level detection | Segmentation-based detection |
| Advantages | More accurate for small/dense text | Faster processing speed |
| Best for | Complex layouts, mixed languages | Speed-critical applications |
| GPU Requirement | Optional | Recommended for best performance |
| Model Size | ~45MB | ~7MB |

Sources: [easyocr/easyocr.py:235-280](), [easyocr/detection.py]()

## Advanced Text Recognition

After detecting text regions, EasyOCR extracts and recognizes the text content. This phase offers several advanced customization options.

### Recognition Pipeline and Parameters

```mermaid
flowchart TD
    subgraph "Recognition Pipeline"
        ReadText["readtext()"] --> Recognize["recognize()"]
        Recognize --> GetImageList["get_image_list()<br/>Extract text regions"]
        Recognize --> GetText["get_text()<br/>Recognize text content"]
        
        GetText --> Decoder["Decoder Algorithms"]
        Decoder --> Greedy["greedy<br/>(fastest)"]
        Decoder --> BeamSearch["beamsearch<br/>(more accurate)"]
        Decoder --> WordBeamSearch["wordbeamsearch<br/>(with dictionary)"]
        
        Recognize --> ConditionalProcessing["Conditional Processing"]
        ConditionalProcessing --> Contrast["contrast_ths + adjust_contrast<br/>(handle low contrast)"]
        ConditionalProcessing --> Rotation["rotation_info<br/>(handle rotated text)"]
        
        Recognize --> PostProcessing["Post Processing"]
        PostProcessing --> CharacterFiltering["allowlist/blocklist<br/>(filter characters)"]
        PostProcessing --> ParagraphFormation["paragraph=True<br/>(group text lines)"]
        PostProcessing --> OutputFormat["output_format<br/>(control result format)"]
    end
```

Sources: [easyocr/easyocr.py:353-438](), [easyocr/utils.py:580-623](), [easyocr/utils.py:643-709]()

### Decoder Algorithms

EasyOCR offers three decoding algorithms for converting model predictions into text:

| Decoder | Description | Performance | Use Case |
|---------|-------------|-------------|----------|
| `greedy` | Takes highest probability character at each position | Fastest | Clear text, standard fonts |
| `beamsearch` | Evaluates multiple character sequences | Balanced | Slightly unclear text |
| `wordbeamsearch` | Incorporates dictionary lookup | Most accurate but slowest | Unclear text where context helps |

```python
# Use beam search with width of 10
results = reader.readtext('image.jpg', decoder='beamsearch', beamWidth=10)

# Use word beam search for difficult texts
results = reader.readtext('challenging.jpg', decoder='wordbeamsearch')
```

Note: Chinese, Traditional Chinese and Arabic script languages can only use the 'greedy' decoder algorithm.

Sources: [easyocr/easyocr.py:353-438](), [easyocr/utils.py:60-270]()

### Character Filtering

You can restrict recognition to specific characters using `allowlist` or exclude characters using `blocklist`:

```python
# Only recognize digits
results = reader.readtext('numbers.jpg', allowlist='0123456789')

# Exclude certain problematic characters
results = reader.readtext('text.jpg', blocklist='@#$%&*')
```

Sources: [easyocr/easyocr.py:363-368]()

### Handling Text Rotation

For text that might be oriented in different directions, you can use the `rotation_info` parameter:

```python
# Try all possible orientations (0°, 90°, 180°, 270°)
results = reader.readtext('rotated.jpg', rotation_info=[90, 180, 270])
```

EasyOCR will rotate each text box according to the specified angles and select the orientation with the highest confidence.

Sources: [easyocr/easyocr.py:400-412]()

### Low Contrast Text Enhancement

For low contrast text, EasyOCR can automatically adjust contrast:

```python
results = reader.readtext(
    'low_contrast.jpg',
    contrast_ths=0.05,      # More aggressive detection of low contrast
    adjust_contrast=0.7     # Higher contrast adjustment
)
```

Sources: [easyocr/easyocr.py:369-438]()

### Paragraph Formation

To group detected text into paragraphs based on spatial proximity:

```python
results = reader.readtext(
    'document.jpg',
    paragraph=True,
    y_ths=0.3,    # Vertical threshold for paragraph grouping
    x_ths=0.8     # Horizontal threshold for paragraph grouping
)
```

Sources: [easyocr/easyocr.py:422-423](), [easyocr/utils.py:643-709]()

### Output Format Options

EasyOCR supports multiple output formats:

| Format | Description | Example |
|--------|-------------|---------|
| `standard` (default) | List of tuples with coordinates, text, and confidence | `[([[x1,y1],[x2,y2],[x3,y3],[x4,y4]], 'text', 0.95)]` |
| `dict` | List of dictionaries | `[{'boxes': [...], 'text': 'text', 'confident': 0.95}]` |
| `json` | JSON-serialized output | `["{\"boxes\":[[...]], \"text\":\"text\", \"confident\":0.95}"]` |
| `free_merge` | Merged results with free-form (angled) text boxes | Custom format for merging horizontal and free text |

```python
# Get dictionary output
results = reader.readtext('image.jpg', output_format='dict')

# Get JSON output
results = reader.readtext('image.jpg', output_format='json')
```

Sources: [easyocr/easyocr.py:427-438]()

## Batch Processing

For processing multiple images efficiently, EasyOCR provides the `readtext_batched()` method:

```python
# Process a list of images with the same size
results = reader.readtext_batched([image1, image2, image3])

# Process images with resizing to a common size
results = reader.readtext_batched([image1, image2, image3], n_width=1000, n_height=800)
```

This method is especially efficient when using GPU acceleration, as it can process multiple images in parallel.

Sources: [easyocr/easyocr.py:538-578]()

## Performance Optimization Tips

Here are key strategies for optimizing EasyOCR performance:

```mermaid
flowchart TD
    subgraph "Performance Optimization"
        Optimization["Optimization Strategies"] --> Hardware["Hardware Acceleration"]
        Optimization --> Models["Model Selection"]
        Optimization --> Processing["Processing Strategies"]
        Optimization --> Parameters["Parameter Tuning"]
        
        Hardware --> GPU["Use GPU<br/>(CUDA or MPS)"]
        Hardware --> Quantization["Enable quantization<br/>for CPU"]
        
        Models --> Detector["Use DBNet detector<br/>for speed"]
        Models --> Recognition["Use Generation 2<br/>recognition models"]
        
        Processing --> BatchProcess["Batch processing<br/>for multiple images"]
        Processing --> ImageSize["Resize large images<br/>(canvas_size parameter)"]
        
        Parameters --> MinimalDetection["Higher thresholds<br/>to detect less text"]
        Parameters --> SimpleDecoder["Use greedy decoder<br/>instead of beam search"]
    end
```

Sources: [easyocr/easyocr.py:68-82](), [easyocr/easyocr.py:538-578]()

### Hardware Acceleration

- **GPU Usage**: Enable GPU for significantly faster processing. EasyOCR supports both CUDA (NVIDIA) and MPS (Apple Silicon).
- **CPU Quantization**: For CPU-only environments, keep quantization enabled (default) for better performance.

### Model Selection

- **Detection Model**: DBNet is generally faster than CRAFT, especially on GPU.
- **Recognition Model**: Generation 2 models are smaller and faster than Generation 1 models with similar accuracy.

### Processing Strategies

- **Batch Processing**: Use `readtext_batched()` for multiple images instead of processing them individually.
- **Image Resizing**: Large images can be downscaled using the `canvas_size` parameter.
- **Selective Processing**: Only initialize components you need with `detector=True/False` and `recognizer=True/False` parameters.

### Parameter Tuning

- **Detection Thresholds**: Higher thresholds (`text_threshold`, `link_threshold`) result in fewer detected regions to process.
- **Decoder Selection**: The `greedy` decoder is fastest, while `beamsearch` and `wordbeamsearch` are progressively slower but more accurate.
- **Minimal Text Size**: Set appropriate `min_size` to filter out small text regions you don't need to process.

## Command Line Interface

EasyOCR provides a command-line interface for advanced usage:

```bash
easyocr -l en -f image.jpg --text_threshold 0.8 --decoder beamsearch --beamWidth 10 --output_format json
```

All the advanced parameters available in the Python API are also accessible via the command line.

Sources: [easyocr/cli.py:5-282]()

## Summary

This page covered the advanced features and customization options available in EasyOCR. By leveraging these options, you can fine-tune the OCR process to achieve optimal results for your specific use case, whether you need higher accuracy, faster processing, or specialized text detection and recognition capabilities.

For more detailed information about creating and using custom models, see [Custom Models](#8.1), and for comprehensive performance optimization techniques, see [Performance Optimization](#8.3).

---

# Page: Custom Models

# Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_model.md](custom_model.md)
- [trainer/README.md](trainer/README.md)
- [trainer/all_data/folder.txt](trainer/all_data/folder.txt)
- [trainer/config_files/en_filtered_config.yaml](trainer/config_files/en_filtered_config.yaml)

</details>



## Purpose and Scope

This document describes how to create and use custom text recognition models with EasyOCR. While EasyOCR provides pre-trained models for many languages, custom models allow you to optimize recognition for specific fonts, styles, or specialized text content not well-covered by the default models. This guide covers the entire workflow from dataset preparation to model implementation.

For information about training processes and advanced techniques, see [Training](#8.2). For performance optimization of custom models, see [Performance Optimization](#8.3).

## Overview of Custom Models in EasyOCR

Custom recognition models in EasyOCR allow you to replace the default text recognition component while still leveraging the rest of the EasyOCR pipeline, including text detection and post-processing.

```mermaid
flowchart TB
    subgraph "EasyOCR System"
        Reader["Reader Class"]
        Detection["Text Detection"]
        Recognition["Text Recognition"]
        PostProc["Post-Processing"]
        
        Reader -->|"uses"| Detection
        Reader -->|"uses"| Recognition
        Reader -->|"uses"| PostProc
        
        subgraph "Recognition Models"
            Gen1["Generation 1 Models"]
            Gen2["Generation 2 Models"]
            Custom["Custom Models"]
        end
        
        Recognition -.->|"default"| Gen1
        Recognition -.->|"default"| Gen2
        Recognition -.->|"custom"| Custom
    end
    
    Dataset["Training Dataset"] -->|"train"| Custom
    ModelFiles["Custom Model Files<br>(.pth, .yaml, .py)"] -->|"define"| Custom
```

Sources: [custom_model.md:1-25]()

## Required Files for Custom Models

To implement a custom recognition model, you need three key files:

1. **Model Weights (.pth)** - The trained PyTorch model containing the weights
2. **Configuration (.yaml)** - Model parameters and configuration settings
3. **Network Architecture (.py)** - Python code defining the model architecture

These three files must share the same base name (e.g., `custom_example.pth`, `custom_example.yaml`, `custom_example.py`).

```mermaid
graph LR
    subgraph "Custom Model Components"
        PyFile["Model Architecture<br>yourmodel.py"]
        YAMLFile["Configuration<br>yourmodel.yaml"]
        PTHFile["Model Weights<br>yourmodel.pth"]
    end
    
    PyFile -->|"defines"| Network["Network Structure"]
    YAMLFile -->|"configures"| Params["Model Parameters"]
    PTHFile -->|"contains"| Weights["Trained Weights"]
    
    Network -->|"initialized with"| CustomModel["Custom Recognition Model"]
    Params -->|"applied to"| CustomModel
    Weights -->|"loaded into"| CustomModel
    
    CustomModel -->|"used by"| Reader["EasyOCR Reader"]
```

Sources: [custom_model.md:10-11](), [custom_model.md:19-20]()

## Creating Custom Recognition Models

### Dataset Preparation

You can either use your own dataset or generate synthetic data. EasyOCR recommends using [TextRecognitionDataGenerator](https://github.com/Belval/TextRecognitionDataGenerator) for synthetic data generation.

The dataset should contain:
- Images of text in various fonts, sizes, and styles
- Associated ground truth labels (text content of each image)

### Model Training

EasyOCR provides two options for training custom models:

1. **Deep Text Recognition Benchmark** - Use the [clovaai/deep-text-recognition-benchmark](https://github.com/clovaai/deep-text-recognition-benchmark) repository
2. **EasyOCR Trainer** - Use the modified training scripts in the EasyOCR repository 

The reference model architecture is 'None-VGG-BiLSTM-CTC', which consists of:
- No transformation module ('None')
- VGG-based feature extraction
- Bidirectional LSTM for sequence modeling
- Connectionist Temporal Classification (CTC) for prediction

```mermaid
flowchart LR
    subgraph "Custom Model Training Process"
        Data["Dataset Preparation"]
        Train["Model Training"]
        Files["File Generation"]
        
        Data -->|"input to"| Train
        Train -->|"produces"| Files
        
        Files -->|"creates"| PTH[".pth file<br>(model weights)"]
        Files -->|"creates"| YAML[".yaml file<br>(configuration)"]
        Files -->|"creates"| PY[".py file<br>(network architecture)"]
    end
    
    subgraph "Training Options"
        DTRB["deep-text-recognition-benchmark"]
        Trainer["EasyOCR Trainer"]
    end
    
    DTRB -->|"can use"| Train
    Trainer -->|"can use"| Train
```

Sources: [custom_model.md:3-15](), [trainer/README.md:1-4]()

### Configuration File Structure

The configuration file (.yaml) specifies model parameters and settings. A typical configuration includes:

| Section | Description | Example Parameters |
|---------|-------------|-------------------|
| Character Sets | Define characters for recognition | numbers, symbols, language characters |
| Training Settings | Parameters for training process | batch_size, learning rate, optimizer |
| Data Processing | Image processing configuration | image height/width, data filtering |
| Model Architecture | Define network components | Transformation, FeatureExtraction, SequenceModeling, Prediction |

Below is an example of key configuration parameters:

```
# Character sets
number: '0123456789'
symbol: "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~ €"
lang_char: 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'

# Model Architecture
Transformation: 'None'
FeatureExtraction: 'VGG'
SequenceModeling: 'BiLSTM'
Prediction: 'CTC'
```

Sources: [trainer/config_files/en_filtered_config.yaml:1-45]()

## Using Custom Models

### File Placement

To use your custom model with EasyOCR, place the files in the following directories:

1. Network architecture (.py) → `~/.EasyOCR/user_network/`
2. Configuration (.yaml) → `~/.EasyOCR/user_network/`
3. Model weights (.pth) → `~/.EasyOCR/model/`

```mermaid
graph TB
    subgraph "File Organization"
        CustomFiles["Custom Model Files"]
        PyFile["yourmodel.py"]
        YAMLFile["yourmodel.yaml"]
        PTHFile["yourmodel.pth"]
        
        CustomFiles -->|"contains"| PyFile
        CustomFiles -->|"contains"| YAMLFile
        CustomFiles -->|"contains"| PTHFile
    end
    
    subgraph "Directory Structure"
        UserNetwork["~/.EasyOCR/user_network/"]
        ModelDir["~/.EasyOCR/model/"]
    end
    
    PyFile -->|"place in"| UserNetwork
    YAMLFile -->|"place in"| UserNetwork
    PTHFile -->|"place in"| ModelDir
```

Sources: [custom_model.md:19-24]()

### API Usage

To use your custom model with EasyOCR, specify the model name (without file extension) in the `recog_network` parameter when initializing the Reader:

```python
import easyocr
reader = easyocr.Reader(['en'], recog_network='yourmodel')
```

When this code runs, EasyOCR will:
1. Load the default text detection model
2. Look for your custom recognition model files instead of the default recognition model
3. Use your custom model for the text recognition stage of the OCR pipeline

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Reader as "EasyOCR Reader"
    participant Detector as "Text Detector"
    participant Custom as "Custom Recognition Model"
    
    App->>Reader: Initialize(languages, recog_network='yourmodel')
    Reader->>Reader: Check for model files
    Reader->>Detector: Load detector
    Reader->>Custom: Load custom recognition model
    
    App->>Reader: readtext(image)
    Reader->>Detector: Detect text regions
    Reader->>Custom: Recognize text in regions
    Custom->>Reader: Return recognized text
    Reader->>App: Return results
```

Sources: [custom_model.md:19-24]()

## Example Implementation

EasyOCR provides an example custom model implementation called `custom_example` that demonstrates the required structure and configuration. You can download it from the EasyOCR model hub and use it as a template for your own custom models.

The implementation process includes:

1. Exploring the example structure to understand the requirements
2. Creating your own model files following the same pattern
3. Testing your implementation with sample images
4. Iteratively improving the model as needed

Sources: [custom_model.md:21-24]()

## Model Architecture Details

The default recognition model architecture in EasyOCR follows the 'None-VGG-BiLSTM-CTC' pattern:

```mermaid
flowchart LR
    subgraph "Recognition Model Architecture"
        Input["Input Image Region"]
        
        subgraph "Feature Extraction (VGG)"
            Conv["Convolutional Layers"]
            Pool["Pooling Layers"]
        end
        
        subgraph "Sequence Modeling (BiLSTM)"
            LSTM["Bidirectional LSTM"]
        end
        
        subgraph "Prediction (CTC)"
            CTC["CTC Layer"]
            Decode["Decoder"]
        end
        
        Output["Recognized Text"]
        
        Input --> Conv
        Conv --> Pool
        Pool --> LSTM
        LSTM --> CTC
        CTC --> Decode
        Decode --> Output
    end
```

The custom model should maintain this general structure to be compatible with EasyOCR, but you can customize specific aspects such as:

- Number of layers and parameters in the feature extraction
- Hidden layer size in the LSTM
- Decoding method (greedy, beam search)
- Input/output dimensions

Sources: [custom_model.md:9](), [trainer/config_files/en_filtered_config.yaml:34-44]()

## Best Practices and Limitations

When creating custom recognition models:

1. **Keep the model fully convolutional** to handle variable text lengths
2. **Maintain the general architecture pattern** for compatibility
3. **Ensure the three files share the same base name** (without extension)
4. **Properly define character sets** in the configuration file
5. **Use appropriate training data** that matches your target use case

Note that while custom models can significantly improve recognition for specific use cases, they may require extensive training data and computational resources to achieve good results.

For questions about data generation or model training specifics, refer to the respective repositories mentioned in the training section.

Sources: [custom_model.md:9-13]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_model.md](custom_model.md)
- [trainer/README.md](trainer/README.md)
- [trainer/all_data/folder.txt](trainer/all_data/folder.txt)
- [trainer/config_files/en_filtered_config.yaml](trainer/config_files/en_filtered_config.yaml)
- [trainer/craft/.gitignore](trainer/craft/.gitignore)
- [trainer/craft/README.md](trainer/craft/README.md)
- [trainer/craft/config/syn_train.yaml](trainer/craft/config/syn_train.yaml)
- [trainer/craft/data_root_dir/folder.txt](trainer/craft/data_root_dir/folder.txt)
- [trainer/craft/exp/folder.txt](trainer/craft/exp/folder.txt)
- [trainer/craft/trainSynth.py](trainer/craft/trainSynth.py)

</details>



This document provides guidance on training custom models for EasyOCR. The focus is on both text detection models (CRAFT) and text recognition models. For information about using pre-trained or custom models, see [Custom Models](#8.1) and for performance optimization, see [Performance Optimization](#8.3).

## Overview of Training in EasyOCR

EasyOCR supports training both detection and recognition models to adapt to specific use cases or languages.

```mermaid
flowchart TD
    subgraph "EasyOCR Training"
        A["Data Preparation"] --> B["Model Configuration"]
        B --> C["Training Process"]
        C --> D["Evaluation"]
        D --> E["Model Integration"]
    end
    
    subgraph "Detection Training"
        D1["SynthText Dataset"] --> D2["CRAFT Model Training"]
        D2 --> D3["Detection Model Evaluation"]
    end
    
    subgraph "Recognition Training"
        R1["Text Recognition Dataset"] --> R2["CNN+BiLSTM+CTC Training"]
        R2 --> R3["Recognition Model Evaluation"]
    end
    
    A --> D1
    A --> R1
    D3 --> E
    R3 --> E
```

Sources: 
- `trainer/craft/README.md`
- `custom_model.md`

## Training Text Detection Models (CRAFT)

EasyOCR provides a modified version of the CRAFT (Character Region Awareness for Text Detection) training code that can achieve performance levels similar to the original paper.

### Detection Model Training Requirements

- CUDA-capable GPU (training on CPU is not recommended due to performance limitations)
- Python dependencies (specified in requirements.txt inside the trainer/craft directory)
- SynthText dataset for initial training
- Real datasets like ICDAR2015 for fine-tuning

### Dataset Preparation for Detection

The training data should be organized in the following structure:

```
└── data_root_dir 
    ├── ch4_training_images
    │   ├── img_1.jpg
    │   └── img_2.jpg
    ├── ch4_training_localization_transcription_gt
    │   ├── gt_img_1.txt
    │   └── gt_img_2.txt
    ├── ch4_test_images
    │   ├── img_1.jpg
    │   └── img_2.jpg
    └── ch4_test_localization_transcription_gt
        ├── gt_img_1.txt
        └── gt_img_2.txt
```

The ground truth files should follow this format:
```
377,117,463,117,465,130,378,130,Genaxis Theatre
493,115,519,115,519,131,493,131,[06]
374,155,409,155,409,170,374,170,###
```

where each line contains the four corner coordinates followed by the text content.

Sources:
- `trainer/craft/README.md:52-73`

### CRAFT Model Training Process

The training process is divided into two steps:

```mermaid
flowchart TD
    subgraph "CRAFT Training Pipeline"
        A["SynthText Dataset"] --> B["Step 1: Pre-training"]
        B --> C["Pre-trained Model"]
        C --> D["Step 2: Fine-tuning"]
        E["Custom/ICDAR Dataset"] --> D
        D --> F["Final CRAFT Model"]
    end
    
    subgraph "Training Configuration"
        G["syn_train.yaml"] --> B
        H["custom_data_train.yaml"] --> D
    end
    
    subgraph "Code Components"
        I["trainSynth.py"] --> B
        J["train.py / train_distributed.py"] --> D
    end
```

1. **Step 1**: Pre-training with SynthText dataset
   ```
   CUDA_VISIBLE_DEVICES=0 python3 trainSynth.py --yaml=syn_train
   ```
   This creates a base model capable of detecting text regions.

2. **Step 2**: Fine-tuning with real datasets like ICDAR2015
   ```
   # Single GPU
   CUDA_VISIBLE_DEVICES=0 python3 train.py --yaml=custom_data_train
   
   # Multi-GPU
   CUDA_VISIBLE_DEVICES=0,1 python3 train_distributed.py --yaml=custom_data_train
   ```

The training script automatically evaluates the model at specified intervals and saves checkpoints.

Sources:
- `trainer/craft/README.md:80-90`
- `trainer/craft/trainSynth.py:24-332`

### Detection Model Configuration

The training configuration is defined in YAML files. Key parameters include:

- `batch_size`: Number of images per batch
- `lr`: Learning rate
- `lr_decay`: Step size for learning rate decay
- `eval_interval`: How often to evaluate and save the model
- `amp`: Whether to use automatic mixed precision

Example from `syn_train.yaml`:
```yaml
train:
  backbone: vgg
  batch_size: 5
  st_iter: 0
  end_iter: 50000
  lr: 0.0001
  lr_decay: 15000
  gamma: 0.2
```

Sources:
- `trainer/craft/config/syn_train.yaml:9-25`

## Training Text Recognition Models

For text recognition, EasyOCR provides a modified version of the [deep-text-recognition-benchmark](https://github.com/clovaai/deep-text-recognition-benchmark) training code.

### Recognition Model Training Requirements

- CUDA-capable GPU
- Prepared dataset or synthetic data
- Python dependencies

### Dataset Preparation for Recognition

You can either:
1. Use your own labeled data
2. Generate synthetic data using [TextRecognitionDataGenerator](https://github.com/Belval/TextRecognitionDataGenerator)

The data should be organized in a format compatible with the deep-text-recognition-benchmark repository:
- Training images in a folder structure
- Ground truth text labels

```mermaid
flowchart TD
    subgraph "Recognition Data Preparation"
        A["Custom Text Images"] --> C["Organized Dataset"]
        B["Synthetic Generation"] --> C
        C --> D["Training Process"]
    end
    
    subgraph "Data Organization"
        E["Train Set"] --> C
        F["Validation Set"] --> C
    end
    
    subgraph "Configuration"
        G["YAML Config File"] --> D
        G --> H["Character Set Definition"]
        G --> I["Model Architecture Settings"]
    end
```

Sources:
- `custom_model.md:3-13`

### Recognition Model Training Process

1. Configure your training parameters in a YAML file (e.g., `en_filtered_config.yaml`)
2. Use the Jupyter notebook `trainer.ipynb` with the configuration

The standard recognition model architecture in EasyOCR is 'None-VGG-BiLSTM-CTC', which refers to:
- No transformation network
- VGG feature extraction
- Bidirectional LSTM sequence modeling
- CTC (Connectionist Temporal Classification) for prediction

```mermaid
flowchart LR
    subgraph "Recognition Model Architecture"
        A["Input Image"] --> B["VGG Feature Extraction"]
        B --> C["BiLSTM Sequence Modeling"]
        C --> D["CTC Prediction"]
        D --> E["Text Output"]
    end
    
    subgraph "Training Components"
        F["Dataset Loader"] --> A
        G["Optimizer"] --> H["Training Loop"]
        I["Loss Function"] --> H
        H --> J["Model Checkpoint"]
    end
    
    subgraph "Code Components"
        K["trainer.ipynb"] --> H
        L["en_filtered_config.yaml"] --> G
        L --> F
    end
```

Sources:
- `trainer/README.md`
- `trainer/config_files/en_filtered_config.yaml`
- `custom_model.md:8-11`

### Recognition Model Configuration

Example configuration parameters from `en_filtered_config.yaml`:

```yaml
experiment_name: 'en_filtered'
num_iter: 300000
valInterval: 20000
batch_size: 32
Transformation: 'None'
FeatureExtraction: 'VGG'
SequenceModeling: 'BiLSTM'
Prediction: 'CTC'
```

Key parameters include:
- `experiment_name`: Name of the training run
- `num_iter`: Number of training iterations
- `batch_size`: Images per batch
- Model components: `Transformation`, `FeatureExtraction`, `SequenceModeling`, `Prediction`
- Character sets: `lang_char`, `number`, `symbol`

Sources:
- `trainer/config_files/en_filtered_config.yaml:1-45`

## Using Custom Trained Models

### Required Files for Custom Recognition Models

To use a custom recognition model with EasyOCR, you need three files with matching names:

1. Model weights file: `yourmodel.pth`
2. Model configuration: `yourmodel.yaml`
3. Model architecture definition: `yourmodel.py`

```mermaid
flowchart TD
    subgraph "Custom Model Integration"
        A["yourmodel.pth"] --> D["EasyOCR Integration"]
        B["yourmodel.yaml"] --> D
        C["yourmodel.py"] --> D
        D --> E["EasyOCR Reader"]
    end
    
    subgraph "File Locations"
        A --> F["~/.EasyOCR/model/"]
        B --> G["~/.EasyOCR/user_network/"]
        C --> G
    end
    
    subgraph "Usage"
        H["reader = easyocr.Reader(['en'], recog_network='yourmodel')"] --> E
    end
```

Place these files in the correct directories:
- `yourmodel.pth` → `~/.EasyOCR/model/`
- `yourmodel.yaml` and `yourmodel.py` → `~/.EasyOCR/user_network/`

Then use your model by specifying the `recog_network` parameter:

```python
reader = easyocr.Reader(['en'], recog_network='yourmodel')
```

Sources:
- `custom_model.md:17-24`

## Performance Considerations

- Training CRAFT with weak-supervision for 25k iterations with 8 RTX 3090 Ti takes approximately 14 hours
- The F1-score achieved by the trained CRAFT model with proper configuration can reach around 0.85
- For recognition models, training time varies based on dataset size, but typically requires 100k-300k iterations for good results

Training metrics for CRAFT models reported in documentation:

| Training Dataset | Evaluation Dataset | Precision | Recall | F1-score |
|------------------|-------------------|-----------|--------|----------|
| SynthText | ICDAR2013 | 0.801 | 0.748 | 0.773 |
| SynthText + ICDAR2015 | ICDAR2015 | 0.909 | 0.794 | 0.848 |

Sources:
- `trainer/craft/README.md:96-105`

For more detailed information on performance optimization techniques, see [Performance Optimization](#8.3).

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [easyocr/craft_utils.py](easyocr/craft_utils.py)
- [easyocr/detection.py](easyocr/detection.py)
- [easyocr/easyocr.py](easyocr/easyocr.py)
- [easyocr/utils.py](easyocr/utils.py)
- [releasenotes.md](releasenotes.md)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers techniques and configurations for optimizing the performance of EasyOCR. Performance optimization is critical when deploying OCR at scale or on resource-constrained environments. For information about training custom models, see [Custom Models](#8.1) and [Training](#8.2).

## Overview of Performance Factors

EasyOCR's performance is affected by several factors, including hardware capabilities, model selection, processing configurations, and input image characteristics. Understanding these factors can help you achieve optimal speed and accuracy for your specific use case.

```mermaid
flowchart TD
    subgraph "Performance Optimization Areas"
        Hardware["Hardware Acceleration"]
        Models["Model Selection"]
        Config["Processing Configurations"]
        Input["Input Optimization"]
    end

    Hardware --> GPU["GPU Utilization"]
    Hardware --> MPS["Apple Silicon MPS"]
    Hardware --> Quantize["Model Quantization"]
    
    Models --> DetModel["Detection Model Choice"]
    Models --> RecModel["Recognition Model Generation"]
    
    Config --> Batch["Batch Processing"]
    Config --> Workers["Parallel Workers"]
    Config --> Decoder["Decoder Algorithm"]
    Config --> CuDNN["CUDA Optimizations"]
    
    Input --> Resolution["Image Resolution"]
    Input --> Region["Region of Interest"]
    Input --> Format["Image Format"]
    Input --> Quality["Image Quality"]
```

Sources: [easyocr/easyocr.py:32-82](), [easyocr/easyocr.py:440-474](), [easyocr/cli.py:83-100]()

## Hardware Acceleration

EasyOCR supports multiple types of hardware acceleration to improve processing speed.

### GPU Acceleration

Using a GPU can significantly speed up both text detection and recognition. The `Reader` class automatically detects and uses available hardware:

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant CUDA as "CUDA Runtime"
    participant MPS as "MPS Runtime"
    participant CPU as "CPU Fallback"
    
    User->>Reader: Initialize(gpu=True)
    Reader->>CUDA: Check CUDA availability
    alt CUDA available
        CUDA->>Reader: Return CUDA device
        Reader->>User: Using CUDA GPU
    else CUDA not available
        Reader->>MPS: Check MPS availability
        alt MPS available
            MPS->>Reader: Return MPS device
            Reader->>User: Using Apple Silicon MPS
        else MPS not available
            CPU->>Reader: Return CPU device
            Reader->>User: Warning: Using CPU (slower)
        end
    end
```

Sources: [easyocr/easyocr.py:68-82]()

To enable GPU acceleration, set `gpu=True` when initializing the `Reader`:

```python
reader = easyocr.Reader(['en'], gpu=True)
```

If you have multiple GPUs, you can specify a particular device:

```python
reader = easyocr.Reader(['en'], gpu='cuda:0')  # Use the first GPU
```

### Model Quantization

Dynamic quantization can significantly improve CPU inference speed with minimal impact on accuracy. Quantization is enabled by default for CPU mode but can be disabled if needed:

```python
reader = easyocr.Reader(['en'], gpu=False, quantize=False)  # Disable quantization
```

Quantization works by converting the model's weights from 32-bit floating point to 8-bit integers, reducing memory usage and increasing computation speed, especially on CPU.

Sources: [easyocr/easyocr.py:89](), [easyocr/detection.py:79-83]()

## Model Selection for Performance

### Detection Models

EasyOCR supports different text detection networks, each with different performance characteristics:

| Detection Model | Speed | Accuracy | GPU Required | Notes |
|-----------------|-------|----------|--------------|-------|
| CRAFT (default) | Moderate | High | No | Works on both CPU and GPU |
| DBNet18 | Fast | Good | Optional | Faster on GPU, supports CPU since v1.6.2 |

To specify a detection model:

```python
reader = easyocr.Reader(['en'], detect_network='craft')  # Default
reader = easyocr.Reader(['en'], detect_network='dbnet18')  # Potentially faster
```

Sources: [easyocr/easyocr.py:88](), [easyocr/easyocr.py:235-279](), [releasenotes.md:9-10]()

### Recognition Models

EasyOCR has two generations of recognition models:

| Generation | Size | Speed | Notes |
|------------|------|-------|-------|
| Generation 1 | Larger | Slower | Original models |
| Generation 2 | Multiple times smaller | Multiple times faster | Added in v1.3, now default |

For languages that have Generation 2 models, these will be automatically selected. For explicit model selection:

```python
reader = easyocr.Reader(['en'], recog_network='latin_g1')  # Use Generation 1 Latin model
reader = easyocr.Reader(['en'], recog_network='english_g2')  # Use Generation 2 English model
```

Sources: [easyocr/easyocr.py:97-167](), [releasenotes.md:39-44]()

## Processing Configuration

### Batch Processing

For processing multiple images, using batch processing can improve throughput, especially on GPU:

```mermaid
flowchart TD
    subgraph "Single Image Processing"
        A1["Image 1"] --> Detect1["Detect"]
        Detect1 --> Recognize1["Recognize"]
        Recognize1 --> Result1["Result 1"]
    end
    
    subgraph "Batch Processing"
        B1["Image 1"] --> BatchDetect["Detect\n(batch mode)"]
        B2["Image 2"] --> BatchDetect
        B3["Image 3"] --> BatchDetect
        BatchDetect --> BatchRecognize["Recognize\n(batch mode)"]
        BatchRecognize --> BR1["Result 1"]
        BatchRecognize --> BR2["Result 2"]
        BatchRecognize --> BR3["Result 3"]
    end
```

To use batch processing:

```python
results = reader.readtext_batched([image1, image2, image3], batch_size=4)
```

The `batch_size` parameter controls how many text regions are processed simultaneously during recognition. On GPU, larger batch sizes generally improve performance, but require more memory.

Sources: [easyocr/easyocr.py:538-579](), [releasenotes.md:28]()

### Parallel Workers

For CPU processing, you can utilize multiple CPU cores:

```python
results = reader.readtext(image, workers=4)  # Use 4 CPU cores
```

The `workers` parameter specifies how many CPU cores to use for parallel processing. Setting it to 0 (default) disables multiprocessing.

Sources: [easyocr/easyocr.py:355](), [easyocr/easyocr.py:440-474]()

### Decoder Algorithms

EasyOCR offers three decoding methods with different speed-accuracy tradeoffs:

| Decoder | Speed | Accuracy | Use Case |
|---------|-------|----------|----------|
| greedy (default) | Fastest | Good | General use, clean text |
| beamsearch | Moderate | Better | When accuracy is important |
| wordbeamsearch | Slowest | Best | Complex text requiring dictionary |

To specify a decoder:

```python
results = reader.readtext(image, decoder='beamsearch', beamWidth=5)
```

The `beamWidth` parameter controls how many alternatives the beam search considers - higher values give better accuracy but slower performance.

Sources: [easyocr/easyocr.py:353-354](), [easyocr/cli.py:83-93](), [easyocr/utils.py:181-270]()

### CUDA Optimization

For GPU users, enabling cuDNN benchmark can improve performance for repeated operations:

```python
reader = easyocr.Reader(['en'], gpu=True, cudnn_benchmark=True)
```

This is particularly helpful when processing many images of the same size.

Sources: [easyocr/easyocr.py:36](), [easyocr/detection.py:87]()

## Input Optimization

### Image Resolution

Processing time is directly related to image size. For better performance:

1. Resize large images before processing
2. Use the `canvas_size` parameter to control maximum image dimensions

```python
results = reader.readtext(image, canvas_size=1280)  # Default is 2560
```

Reducing `canvas_size` will speed up processing but might reduce accuracy for small text.

Sources: [easyocr/easyocr.py:447](), [easyocr/cli.py:176-179]()

### Optimizing Detection Parameters

You can tune detection parameters to improve speed:

```python
results = reader.readtext(
    image,
    text_threshold=0.7,  # Higher values detect less text but more confidently
    low_text=0.4,        # Higher values speed up detection
    link_threshold=0.4,  # Higher values result in fewer text regions
    min_size=20          # Ignore text boxes smaller than this
)
```

Sources: [easyocr/easyocr.py:443-448](), [easyocr/detection.py:24-102]()

## Performance Monitoring

To understand where time is spent in your OCR pipeline, you can time different components:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Reader as "EasyOCR Reader"
    participant Detection as "Text Detection"
    participant Recognition as "Text Recognition"
    
    App->>Reader: readtext(image)
    
    Reader->>Detection: detect(image)
    Note over Detection: Time this component for<br>detection performance
    Detection->>Reader: horizontal_list, free_list
    
    Reader->>Recognition: recognize(img_cv_grey, horizontal_list, free_list)
    Note over Recognition: Time this component for<br>recognition performance
    Recognition->>Reader: results
    
    Reader->>App: Return results
```

You can separately benchmark detection and recognition by using the individual `detect()` and `recognize()` methods:

```python
import time

# Time detection
start = time.time()
horizontal_list, free_list = reader.detect(image)
detection_time = time.time() - start

# Time recognition
start = time.time()
results = reader.recognize(img_cv_grey, horizontal_list, free_list)
recognition_time = time.time() - start
```

Sources: [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:353-438]()

## Performance Optimization Decision Tree

Use this decision tree to determine which optimization techniques to apply based on your specific constraints:

```mermaid
flowchart TD
    Start["Performance Optimization"] --> Hardware{"Available Hardware?"}
    
    Hardware -- "GPU Available" --> UseGPU["Enable GPU mode\ngpu=True"]
    Hardware -- "Apple Silicon" --> UseMPS["MPS is automatically\nused if available"]
    Hardware -- "CPU Only" --> UseCPU["Enable Quantization\nquantize=True"]
    
    UseGPU --> GPUMem{"GPU Memory?"}
    GPUMem -- "Limited" --> SmallBatch["Use smaller batch_size\nand canvas_size"]
    GPUMem -- "Sufficient" --> LargeBatch["Increase batch_size\nEnable cudnn_benchmark"]
    
    UseCPU --> CPUCores{"Multiple Cores?"}
    CPUCores -- "Yes" --> UseWorkers["Enable workers\nworkers = num_cores"]
    CPUCores -- "No" --> OptimizeInput["Focus on input optimization\nSmaller canvas_size"]
    
    SmallBatch --> SpeedAccuracy{"Priority?"}
    LargeBatch --> SpeedAccuracy
    UseWorkers --> SpeedAccuracy
    OptimizeInput --> SpeedAccuracy
    
    SpeedAccuracy -- "Speed" --> Speed["- Use Generation 2 models\n- Use DBNet detector\n- Use greedy decoder\n- Increase thresholds"]
    SpeedAccuracy -- "Accuracy" --> Accuracy["- Use CRAFT detector\n- Use beamsearch decoder\n- Adjust thresholds carefully"]
    
    Speed --> ImageVolume{"Image Volume?"}
    Accuracy --> ImageVolume
    
    ImageVolume -- "Many similar images" --> BatchedAPI["Use readtext_batched API\nwith uniform sizing"]
    ImageVolume -- "Few/diverse images" --> StandardAPI["Use standard readtext API"]
```

Sources: [easyocr/easyocr.py:68-82](), [easyocr/easyocr.py:88-89](), [easyocr/easyocr.py:440-474](), [easyocr/easyocr.py:538-579]()

## Common Performance Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Slow initialization | First-time model loading | Models are downloaded and loaded only once per session |
| High memory usage | Large images, batch processing | Reduce batch_size or canvas_size |
| Out of memory on GPU | Too many text regions | Process large documents in sections |
| Slow CPU processing | Single-threaded operation | Enable workers, use quantization |
| Accuracy drops with optimization | Thresholds too high | Find balance between speed and accuracy |

Sources: [easyocr/easyocr.py:176-190](), [easyocr/easyocr.py:311-351](), [easyocr/easyocr.py:538-579]()

## Version-specific Performance Improvements

EasyOCR has been continuously optimized across versions:

| Version | Performance Improvement |
|---------|-------------------------|
| 1.7.0 | Added Apple Silicon support via Metal Performance Shaders (MPS) |
| 1.6.2 | Added CPU support for DBNet detector |
| 1.6.0 | Added DBNet detector option for faster detection |
| 1.4.2 | Updated dependencies for better compatibility |
| 1.4.0 | Added batched image inference for GPU |
| 1.3.0 | Introduced Generation 2 models (smaller, faster) |
| 1.2.5 | Added dynamic quantization for faster CPU inference |
| 1.2.4 | Faster CPU inference with dynamic input shape |

For the latest performance improvements, refer to the [release notes](https://github.com/JaidedAI/EasyOCR/blob/master/releasenotes.md).

Sources: [releasenotes.md:1-82](), [setup.py:19]()

## Conclusion

Performance optimization in EasyOCR involves balancing hardware utilization, model selection, and processing configurations to achieve the best speed-accuracy tradeoff for your specific use case. By applying the techniques described in this document, you can significantly improve OCR processing speed while maintaining acceptable accuracy.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [easyocr/__init__.py](easyocr/__init__.py)
- [easyocr/cli.py](easyocr/cli.py)
- [releasenotes.md](releasenotes.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to the EasyOCR project. It provides information about setting up a development environment, understanding the codebase structure, following contribution guidelines, and implementing new features. For information about using EasyOCR as a library, see [Basic Usage](#3). For advanced usage including custom models, see [Advanced Usage](#8).

## Setting Up Development Environment

### Prerequisites

Before you begin contributing to EasyOCR, ensure you have the following installed:

- Python 3.6+
- Git
- PyTorch (with appropriate CUDA version if using GPU)

### Development Setup

1. Fork the EasyOCR repository on GitHub
2. Clone your fork locally:

```bash
git clone https://github.com/YOUR_USERNAME/EasyOCR.git
cd EasyOCR
```

3. Set up a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. Install dependencies and the package in development mode:

```bash
pip install -r requirements.txt
pip install -e .
```

This installs EasyOCR in development mode, allowing you to make changes to the code and see them reflected immediately without reinstalling.

Sources: [README.md:34-52](), [setup.py:1-35]()

## Codebase Structure

### High-Level Architecture

The following diagram illustrates the main components of EasyOCR and their relationships:

```mermaid
graph TD
    User["User Application"] --> |Uses| Reader["easyocr.Reader Class"]
    CLI["Command Line Interface (cli.py)"] --> |Uses| Reader
    
    Reader --> |Instantiates| DetModel["Detection Model"]
    Reader --> |Instantiates| RecModel["Recognition Model"]
    
    DetModel --> |Options| CRAFT["CRAFT Model"]
    DetModel --> |Options| DBNet["DBNet Model"]
    
    RecModel --> |Options| Gen1["Generation 1 Models"]
    RecModel --> |Options| Gen2["Generation 2 Models"]
    RecModel --> |Options| Custom["Custom Models"]
    
    DetModel --> Processor["OCR Processing Pipeline"]
    RecModel --> Processor
    
    LangResources["Language Resources"] --> RecModel
    Config["Configuration System"] --> |Provides paths & parameters| Reader
    
    subgraph "Resources"
        LangResources --> CharSets["Character Sets (easyocr/character/*.txt)"]
        LangResources --> Dictionaries["Dictionaries (easyocr/dict/*.txt)"]
    end
```

Sources: [README.md:114-126](), [easyocr/__init__.py:1-4]()

### Key Components

1. **Reader Class**: The main interface for the library, responsible for initializing detection and recognition models.
2. **Detection Models**: Responsible for locating text areas in an image (CRAFT or DBNet).
3. **Recognition Models**: Convert detected text areas into actual text strings.
4. **Language Resources**: Character sets and dictionaries for different languages.
5. **CLI**: Command-line interface for using EasyOCR without writing Python code.

Sources: [README.md:54-101](), [easyocr/cli.py:1-284]()

### OCR Processing Pipeline

The following diagram shows the flow of data through the OCR processing pipeline:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess Image"]
    B --> C["Text Detection"]
    C --> D["Group Text Boxes"]
    D --> E["Extract Text Regions"]
    E --> F["Text Recognition"]
    F --> G["Post-Processing"]
    G --> H["Format Results"]
    H --> I["Final Output"]
    
    C -->|"CRAFT or DBNet"| C1["Probability Map"]
    C1 --> C2["Bounding Boxes"]
    C2 --> D
    
    F -->|"CNN + RNN + CTC"| F1["Character Probabilities"]
    F1 -->|"Decode"| F2["Text Strings"]
    F2 --> G
    
    G -->|"Optional"| G1["Apply Dictionary"]
    G -->|"Optional"| G2["Group into Paragraph"]
    G1 --> H
    G2 --> H
```

Sources: [README.md:134-140]()

## Contribution Guidelines

EasyOCR welcomes contributions from the community. Here are the guidelines for contributing:

### Types of Contributions

1. **Bug Fixes**: Identify and fix bugs in the codebase.
2. **Feature Enhancements**: Add new features or improve existing ones.
3. **Documentation**: Improve documentation, tutorials, and examples.
4. **New Languages**: Add support for new languages.
5. **New Models**: Implement new detection or recognition models.

### Contribution Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant Fork as "Developer's Fork"
    participant Origin as "JaidedAI/EasyOCR"
    
    Developer->>Origin: Fork repository
    Developer->>Fork: Clone fork locally
    Developer->>Fork: Create feature branch
    Developer->>Fork: Make changes
    Developer->>Fork: Run tests
    Developer->>Fork: Commit changes
    Developer->>Fork: Push branch
    Developer->>Origin: Create pull request
    Origin->>Origin: Code review
    Origin->>Origin: Approve changes
    Origin->>Origin: Merge pull request
```

Sources: [README.md:143-153]()

### Pull Request Guidelines

1. Create a descriptive pull request that explains the changes made.
2. Reference any related issues in your pull request description.
3. Ensure your code passes all tests.
4. Follow the existing code style.
5. Update documentation as needed.

Sources: [README.md:143-153]()

## Adding New Languages

Adding support for a new language requires the following steps:

```mermaid
graph TD
    A["Create character set file"] --> B["Create dictionary file"]
    B --> C["Submit pull request"]
    C --> D["Project maintainers review"]
    D --> E["Maintainers create recognition model"]
    E --> F["Language added to supported list"]
    
    A -.- A1["easyocr/character/yourlanguagecode_char.txt"]
    B -.- B1["easyocr/dict/yourlanguagecode.txt"]
```

### Character Set File Requirements

1. Create a file named `yourlanguagecode_char.txt` in the `easyocr/character` directory.
2. Include all characters used in the language.
3. Format should follow the pattern of existing character set files.

### Dictionary File Requirements

1. Create a file named `yourlanguagecode.txt` in the `easyocr/dict` directory.
2. Include a list of common words in the language (ideally 30,000+ words).
3. Each word should be on a new line.

### Special Considerations

If your language has unique elements like right-to-left writing or characters that change form based on position, provide detailed information in your pull request.

Sources: [README.md:155-167]()

## Adding New Detection Models

EasyOCR supports multiple text detection models. Currently, CRAFT and DBNet are implemented. To add a new detection model:

```mermaid
graph TD
    A["Create model class"] --> B["Implement detection interface"]
    B --> C["Update Reader class"]
    C --> D["Add model initialization"]
    D --> E["Submit pull request"]
    
    A -.- A1["Model should output bounding boxes"]
    B -.- B1["Must be compatible with recognition pipeline"]
    C -.- C1["Add as detection option"]
```

### Implementation Requirements

1. Detection models should conform to the existing interface.
2. The model should output bounding boxes in the expected format.
3. Update the Reader class to support the new detection model.

Sources: [README.md:115-125]()

## Adding New Recognition Models

EasyOCR supports different recognition models for different languages. To add a custom recognition model:

```mermaid
graph TD
    A["Train custom model"] --> B["Save model weights"]
    B --> C["Create model definition"]
    C --> D["Update Reader class"]
    D --> E["Submit pull request"]
    
    A -.- A1["Follow training guide in custom_model.md"]
    C -.- C1["Define network architecture"]
```

### Model Training

Follow the guidelines in [custom_model.md](https://github.com/JaidedAI/EasyOCR/blob/master/custom_model.md) for training custom recognition models.

### Implementation Requirements

1. Recognition models should conform to the existing interface.
2. The model should output character probabilities that can be decoded by the existing decoders.
3. Update the Reader class to support the new recognition model.

Sources: [README.md:109-113]()

## Development Tips

### Using Debug Mode

When developing new features or fixing bugs, you can enable verbose logging:

```python
reader = easyocr.Reader(['en'], verbose=True)
```

### Model Loading and Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant Reader as "Reader Class"
    participant Config as "Configuration System"
    participant ModuleDir as "Model Directory"
    participant Models as "Model Repository"
    
    User->>Reader: Initialize(languages)
    Reader->>Config: Get model paths
    Config->>Reader: Return model configurations
    
    Reader->>ModuleDir: Check if models exist
    
    alt Models not available locally
        Reader->>Models: Download required models
        Models->>ModuleDir: Store downloaded models
    end
    
    Reader->>ModuleDir: Load detection model
    Reader->>ModuleDir: Load recognition models for languages
    
    User->>Reader: readtext(image)
    Reader->>Reader: Process image through pipeline
    Reader->>User: Return recognized text
```

This diagram illustrates how models are loaded and configured when using EasyOCR. Understanding this flow is important when implementing new features or models.

Sources: [README.md:57-59](), [README.md:91-99]()

### Testing Changes

After making changes, ensure they work as expected:

1. Test with a simple image:
```python
import easyocr
reader = easyocr.Reader(['en'])
result = reader.readtext('test_image.jpg')
print(result)
```

2. Test with the command-line interface:
```bash
easyocr -l en -f test_image.jpg
```

Sources: [easyocr/cli.py:240-279]()

## Release Process

EasyOCR follows a semantic versioning scheme. When contributing changes that should be part of a release:

1. Update version number in:
   - `easyocr/__init__.py`
   - `setup.py`

2. Add release notes to `releasenotes.md` describing the changes.

3. Follow the contribution workflow to submit your changes.

Sources: [easyocr/__init__.py:3](), [setup.py:19](), [releasenotes.md:1-85]()

## Troubleshooting Common Development Issues

### Dependency Issues

If you encounter dependency issues, make sure you have installed all required dependencies:

```bash
pip install -r requirements.txt
```

### Model Loading Issues

If your code has trouble loading models:

1. Check that the model files exist in the expected location.
2. Verify that the model names match what the code is looking for.
3. Ensure your internet connection is working if the code is trying to download models.

### GPU Issues

When developing with GPU support:

1. Ensure PyTorch is installed with the correct CUDA version.
2. Check that your GPU drivers are up to date.
3. Use `torch.cuda.is_available()` to verify that PyTorch can access your GPU.

Sources: [README.md:50]()

## Additional Resources

- [Custom Model Training Guide](https://github.com/JaidedAI/EasyOCR/blob/master/custom_model.md)
- [Detection Model Training Guide](https://github.com/JaidedAI/EasyOCR/blob/master/trainer/craft/README.md)
- [Official Website Documentation](https://www.jaided.ai/easyocr/documentation)
- [Model Hub](https://www.jaided.ai/easyocr/modelhub)

Sources: [README.md:109-113](), [README.md:101]()