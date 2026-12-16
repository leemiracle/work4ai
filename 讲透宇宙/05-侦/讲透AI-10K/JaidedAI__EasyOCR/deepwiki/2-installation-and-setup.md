<!-- source: DeepWiki mcp.deepwiki.com · repo JaidedAI/EasyOCR · page 2 Installation and Setup · fetched 2026-11-19 -->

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

