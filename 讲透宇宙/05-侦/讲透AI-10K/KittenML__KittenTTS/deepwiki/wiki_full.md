# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)

</details>



This document provides a high-level introduction to KittenTTS, an ultra-lightweight text-to-speech system featuring models ranging from 15M to 80M parameters. It covers the system's core features, architecture, and design philosophy. For detailed installation instructions, see [Installation](). For comprehensive API documentation, see [API Reference]().

## What is KittenTTS

KittenTTS is an open-source, lightweight text-to-speech library built on ONNX. It is designed to deliver high-quality voice synthesis on CPU without requiring a GPU, making it suitable for edge deployment and resource-constrained environments [README.md:16-18]().

The core system is encapsulated in the `KittenTTS` class, which manages model acquisition from the Hugging Face Hub, local caching, and the synthesis pipeline [README.md:79-82](). The library supports multiple model variants, including a "nano" version with 15M parameters that occupies as little as 25 MB on disk when quantized to int8 [README.md:50-51]().

**Sources:** [README.md:1-18](), [README.md:46-51](), [example.py:6-8]()

## Key Features and Specifications

| Feature | Specification | Implementation |
|---------|---------------|----------------|
| **Model Scale** | 15M, 40M, 80M parameters | Scalable architecture for speed vs. quality [README.md:46-51]() |
| **Footprint** | 25MB (int8) to 80MB | Optimized for edge deployment [README.md:37]() |
| **Compute** | CPU-optimized ONNX | No GPU required for real-time inference [README.md:38]() |
| **Audio Output** | 24 kHz mono | Standard high-quality sample rate [README.md:42]() |
| **Voices** | 8 built-in voices | Includes Bella, Jasper, Luna, Bruno, Rosie, Hugo, Kiki, Leo [README.md:39]() |
| **Control** | Adjustable speed | `speed` parameter for playback rate control [README.md:40]() |
| **Preprocessing** | Built-in pipeline | Handles numbers, currencies, and units [README.md:41]() |

**Sources:** [README.md:35-51](), [example.py:17-18]()

## System Architecture Overview

The architecture bridges high-level Python APIs with low-level ONNX inference and phoneme processing.

**KittenTTS System Architecture**

```mermaid
graph TB
    subgraph "Public_API_Surface"
        KittenTTS_Class["KittenTTS Class"]
        Generate_Method["generate()"]
        Generate_File_Method["generate_to_file()"]
    end
    
    subgraph "Model_Management"
        Get_Model_Logic["get_model()"]
        HF_Hub["Hugging Face Hub"]
        Local_Cache["Local Cache (~/.cache/huggingface)"]
    end
    
    subgraph "Inference_Engine"
        ONNX_Backend["KittenTTS_1_Onnx"]
        Inference_Session["onnxruntime.InferenceSession"]
        Voice_Manager["Voice Embedding Lookup"]
    end
    
    subgraph "Text_Processing_Pipeline"
        Text_Preprocessor["TextPreprocessor (Normalization)"]
        Phonemizer["EspeakBackend (Phonemization)"]
        Text_Cleaner["TextCleaner (Tokenization)"]
        Chunker["chunk_text()"]
    end
    
    KittenTTS_Class --> Get_Model_Logic
    Get_Model_Logic --> HF_Hub
    HF_Hub --> Local_Cache
    Local_Cache --> ONNX_Backend
    
    Generate_Method --> Text_Preprocessor
    Text_Preprocessor --> Chunker
    Chunker --> Phonemizer
    Phonemizer --> Text_Cleaner
    Text_Cleaner --> ONNX_Backend
    
    ONNX_Backend --> Voice_Manager
    Voice_Manager --> Inference_Session
    Inference_Session --> Audio_Output["24kHz Audio Buffer"]
```

This modular design ensures that text normalization and phonemization occur before the numerical tokens reach the ONNX runtime, allowing the 15M-80M parameter models to focus strictly on acoustic synthesis.

**Sources:** [README.md:79-100](), [README.md:113-135]()

## Code Entity Mapping

The following diagram maps user-facing concepts to specific code entities within the package.

**KittenTTS Code Entity Mapping**

```mermaid
graph LR
    subgraph "User_Interface"
        User_Text["Input Text"]
        User_Voice["Voice Name (e.g., 'Jasper')"]
        User_Model["Model ID (HuggingFace)"]
    end
    
    subgraph "Code_Implementation"
        Main_Entry["kittentts/__init__.py"]
        Model_Class["KittenTTS (class)"]
        Inference_Class["KittenTTS_1_Onnx (class)"]
        
        subgraph "Internal_Functions"
            Load_Func["get_model()"]
            Download_Func["download_from_huggingface()"]
            Synth_Func["generate()"]
            Clean_Func["TextCleaner"]
        end
    end
    
    subgraph "Model_Assets"
        Weights["model.onnx"]
        Config["config.json"]
        Embeddings["voices.npz"]
    end
    
    User_Model --> Model_Class
    User_Text --> Synth_Func
    User_Voice --> Inference_Class
    
    Model_Class --> Load_Func
    Load_Func --> Download_Func
    Download_Func --> Weights
    Download_Func --> Config
    Download_Func --> Embeddings
    
    Synth_Func --> Clean_Func
    Clean_Func --> Inference_Class
    Inference_Class --> Weights
```

The `KittenTTS` class acts as a facade, delegating model acquisition to `get_model()` and synthesis to the `KittenTTS_1_Onnx` engine.

**Sources:** [README.md:79-82](), [README.md:104-111](), [example.py:1-22]()

## Design Principles

KittenTTS follows several key design principles to maintain its "ultra-lightweight" status:

### Efficiency through ONNX
By using `onnxruntime`, the system avoids heavy deep learning framework dependencies like PyTorch or TensorFlow at runtime, enabling high-performance inference on standard CPUs [README.md:16](), [README.md:38]().

### Parameter-Efficient Synthesis
The 15M parameter "nano" model is optimized to provide a balance between intelligibility and size, while the 80M "mini" model offers higher quality for applications where disk space is less constrained [README.md:46-51](), [example.py:6-8]().

### Integrated Preprocessing
Unlike systems that require external text normalization, KittenTTS includes a built-in `TextPreprocessor` to handle complex tokens like currencies and dates, ensuring consistent output across different input types [README.md:41](), [README.md:122]().

### Zero-Configuration Usage
The library handles model downloading and caching automatically via the `huggingface_hub`, allowing users to initialize the system with just a repository ID [README.md:104-111]().

**Sources:** [README.md:16-51](), [example.py:6-9]()

## Development Status

KittenTTS is currently in **Developer Preview** [README.md:18](). The roadmap includes:
* Optimized inference engine releases [README.md:152]().
* Mobile SDKs for edge deployment [README.md:153]().
* Multilingual support and higher quality models [README.md:154-155]().
* Integration of KittenASR (Automatic Speech Recognition) [README.md:156]().

For detailed architecture information, see [Architecture](). For usage examples and voice options, see [Getting Started](). For development and contribution information, see [Development]().

**Sources:** [README.md:14-18](), [README.md:150-157]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of how to install and begin using KittenTTS, covering the essential steps from installation through basic audio generation. KittenTTS is an ultra-lightweight text-to-speech library built on ONNX, offering models ranging from 15M to 80M parameters that run efficiently on CPU. [README.md:1-18]()

For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples, see [Basic Usage](#2.2). For complete voice documentation, see [Voice Options](#2.3).

## Quick Start Overview

KittenTTS follows a simple three-step workflow: install the package, instantiate the `KittenTTS` class, and generate audio. The system automatically handles model downloading from Hugging Face Hub via `download_from_huggingface()` and local caching for subsequent use. [README.md:63-86](), [example.py:1-27]()

### User Workflow: Installation to Audio
```mermaid
flowchart TD
    A["pip install .whl"] --> B["KittenTTS('model_name')"]
    B --> C["model.generate(text, voice)"]
    C --> D["24kHz numpy.ndarray"]
    
    subgraph "Internal Model Acquisition"
    B -.-> E["download_from_huggingface()"]
    E --> F["Local cache_dir"]
    F -.-> B
    end
```
Sources: [README.md:70-86](), [example.py:5-9]()

## Installation Overview

KittenTTS requires Python 3.8 or later and can be installed via a pre-built wheel or from source. The installation includes a suite of dependencies for text normalization, phonemization, and neural inference. [README.md:65-74](), [requirements.txt:1-9]()

| Method | Command |
|-------------------|---------|
| **Release Wheel** | `pip install https://github.com/KittenML/KittenTTS/releases/download/0.8.1/kittentts-0.8.1-py3-none-any.whl` |
| **Requirements** | `pip install -r requirements.txt` |

The library depends on `onnxruntime` for execution, `misaki` and `espeakng_loader` for phonemization, and `huggingface_hub` for model management. [requirements.txt:1-9]()

Sources: [README.md:70-74](), [requirements.txt:1-9]()

## Basic Usage Pattern

The core interaction pattern involves instantiating the `KittenTTS` class with a model identifier (e.g., `KittenML/kitten-tts-mini-0.8`), then calling `generate()` or `generate_to_file()`. [README.md:78-100](), [example.py:6-22]()

```python
from kittentts import KittenTTS
model = KittenTTS("KittenML/kitten-tts-nano-0.8")
audio = model.generate("Hello world", voice="Bella", speed=1.0)
```

### API Interaction Sequence
```mermaid
sequenceDiagram
    participant User
    participant Main as "KittenTTS Class"
    participant DL as "download_from_huggingface"
    participant Engine as "KittenTTS_1_Onnx"
    
    User->>Main: "__init__(model_name)"
    Main->>DL: "fetch config.json & .onnx"
    DL-->>Main: "Model assets"
    Main->>Engine: "load_onnx_session()"
    
    User->>Main: "generate(text, voice, speed)"
    Main->>Engine: "generate_single_chunk(tokens, voice_index)"
    Engine-->>Main: "audio samples"
    Main-->>User: "numpy array (24000 Hz)"
```
Sources: [README.md:78-86](), [example.py:1-27]()

## Voice Selection

KittenTTS includes 8 built-in voices. Users can query available options via the `available_voices` property. [README.md:39](), [README.md:97-99]()

| Voice Name | Internal Identifier Example |
|------------|-----------------------------|
| **Bella** | `expr-voice-2-f` |
| **Jasper** | `expr-voice-2-m` |
| **Luna** | `expr-voice-3-f` |
| **Bruno** | `expr-voice-3-m` |
| **Rosie** | `expr-voice-4-f` |
| **Hugo** | `expr-voice-4-m` |
| **Kiki** | `expr-voice-5-f` |
| **Leo** | `expr-voice-5-m` |

Voices are selected by passing the name string to the `voice` parameter in generation methods. [README.md:113-122](), [example.py:18-22]()

Sources: [README.md:39](), [README.md:97-99](), [example.py:17-18]()

## System Requirements

KittenTTS is optimized for CPU-only environments across Linux, macOS, and Windows. [README.md:141-148]()

| Category | Requirement |
|----------|-------------|
| **OS** | Linux, macOS, Windows |
| **Python** | 3.8+ |
| **Hardware** | CPU (No GPU required) |
| **Storage** | 25MB - 80MB (depending on model) |

The library uses `onnxruntime` to ensure cross-platform compatibility and efficient execution on standard hardware. [README.md:16-17](), [requirements.txt:5]()

Sources: [README.md:141-148](), [README.md:46-51]()

## Audio Output

The standard output for `generate()` is a `numpy.ndarray` of audio samples at a **24,000 Hz** sample rate. [README.md:42](), [README.md:115](). For direct file persistence, `generate_to_file()` uses the `soundfile` library to write the array to disk. [README.md:124-135]()

```python
import soundfile as sf
# Standard 24kHz write
sf.write("output.wav", audio, 24000)
```

Sources: [README.md:84-86](), [example.py:25-26]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the installation process for KittenTTS, including system requirements, installation methods, and dependency management. For basic usage after installation, see [Basic Usage](). For detailed information about dependencies and their roles, see [Dependencies]().

## System Requirements

KittenTTS is designed to run on any system with minimal requirements:

| Requirement | Specification |
|-------------|---------------|
| Python Version | 3.8 or higher |
| Architecture | Any (x86_64, ARM, etc.) |
| Operating System | Cross-platform (Windows, macOS, Linux) |
| GPU | Not required (CPU-optimized) |
| Memory | ~100MB for model and dependencies |
| Disk Space | ~50MB total installation size |

The lightweight design ensures compatibility across diverse deployment environments without GPU acceleration requirements.

**Sources:** [pyproject.toml:10](), [setup.py:22-26](), [setup.py:30]()

## Installation Methods

### Standard Pip Installation

KittenTTS can be installed directly from the source or via a wheel using `pip`. The package utilizes `setuptools` as the build backend.

```bash
# Install from source directory
pip install .

# Or install from a specific release wheel
pip install kittentts-0.8.1-py3-none-any.whl
```

### Installation Flow Diagram

The following diagram illustrates the dependency resolution and installation flow handled by the `setuptools` build system defined in `pyproject.toml`.

**Figure 1: Dependency Resolution and Installation Flow**
```mermaid
flowchart TD
    A["pip install kittentts"] --> B["Build System: setuptools.build_meta"]
    B --> C["Check python_requires >= 3.8"]
    C --> D["Install project.dependencies"]
    
    subgraph "Core Dependency Tree"
        D --> E1["num2words"]
        D --> E2["spacy"]
        D --> E3["espeakng_loader"]
        D --> E4["misaki[en] >= 0.9.4"]
        D --> E5["onnxruntime"]
        D --> E6["soundfile"]
        D --> E7["numpy"]
        D --> E8["huggingface_hub"]
    end
    
    E1 & E2 & E3 & E4 & E5 & E6 & E7 & E8 --> F["Finalize Metadata"]
    F --> G["Package 'kittentts' ready"]
```

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:20-29](), [setup.py:31-40](), [requirements.txt:1-8]()

## Dependency Overview

KittenTTS installs eight core dependencies that enable different aspects of the text-to-speech pipeline:

| Dependency | Version Requirement | Purpose |
|------------|-------------------|---------|
| `num2words` | Latest | Number-to-text conversion |
| `spacy` | Latest | Natural language processing |
| `espeakng_loader` | Latest | eSpeak-NG phonemizer backend |
| `misaki[en]` | ≥0.9.4 | English language tokenization |
| `onnxruntime` | Latest | Neural model inference engine |
| `soundfile` | Latest | Audio file I/O operations |
| `numpy` | Latest | Numerical array operations |
| `huggingface_hub` | Latest | Model downloading and caching |

The dependency list is identical between the modern `pyproject.toml` configuration and legacy `setup.py` for maximum compatibility.

**Sources:** [pyproject.toml:20-29](), [setup.py:31-40](), [requirements.txt:1-8]()

## Post-Installation Package Structure

After successful installation, the `kittentts` package becomes available. The build system ensures that essential configuration files (`*.json`) and ONNX assets are included in the distribution.

**Figure 2: Package Entity Mapping**
```mermaid
graph TB
    subgraph "kittentts Namespace"
        ROOT["__init__.py"]
        GM["get_model.py"]
        OM["onnx_model.py"]
    end

    subgraph "Code Entities"
        K_CLASS["class KittenTTS"]
        G_FUNC["function get_model()"]
        DFH_FUNC["function download_from_huggingface()"]
        ONNX_CLASS["class KittenTTS_1_Onnx"]
    end

    subgraph "Resource Assets"
        CFG["config.json"]
        ONNX_FILE["*.onnx"]
    end

    ROOT -- "exports" --> K_CLASS
    ROOT -- "exports" --> G_FUNC
    GM -- "defines" --> G_FUNC
    GM -- "defines" --> DFH_FUNC
    OM -- "defines" --> ONNX_CLASS
    
    CFG -- "validated by" --> G_FUNC
    ONNX_FILE -- "loaded by" --> ONNX_CLASS
```

**Sources:** [pyproject.toml:36-41](), [setup.py:15](), [setup.py:31-40]()

## Installation Verification

Verify successful installation by importing the main class and checking available functionality:

```python
# Test basic import
from kittentts import KittenTTS

# Test model loading capability  
from kittentts import get_model

# Verify core dependencies are accessible
import onnxruntime
import huggingface_hub
print("KittenTTS installation successful")
```

The import statements should execute without errors, confirming that all dependencies are properly installed and configured.

## Troubleshooting Common Issues

### Python Version Compatibility

If installation fails with version errors, verify Python version compatibility. KittenTTS explicitly requires Python 3.8 or higher.

```bash
python --version
# Should show Python 3.8.x or higher
```

### Dependency Conflicts

For environments with existing conflicting packages, consider using a virtual environment:

```bash
python -m venv kittentts-env
source kittentts-env/bin/activate  # On Windows: kittentts-env\Scripts\activate
pip install .
```

### eSpeak-NG System Dependencies

The `espeakng_loader` dependency handles the loading of eSpeak-NG libraries. On some Linux distributions, you may still need the system library if the loader cannot find a suitable binary:

```bash
# Example for Debian/Ubuntu
sudo apt-get install espeak-ng
```

**Sources:** [pyproject.toml:10](), [setup.py:30](), [pyproject.toml:23]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)

</details>



This page provides technical details and examples for the fundamental usage patterns of KittenTTS. It covers model initialization, speech synthesis using `generate()` and `generate_to_file()`, voice selection, and parameter configuration.

## Core Text-to-Speech Workflow

The KittenTTS workflow is centered around the `KittenTTS` class, which serves as a high-level wrapper for model management and the underlying ONNX inference engine. The process moves from text preprocessing to neural inference and finally to audio post-processing.

```mermaid
flowchart TD
    subgraph "Initialization Space"
    A["User Code"] -- "model_name='KittenML/kitten-tts-mini-0.8'" --> B["KittenTTS.__init__()"]
    B -- "calls" --> C["get_model()"]
    C -- "downloads if needed" --> D["download_from_huggingface()"]
    D -- "instantiates" --> E["KittenTTS_1_Onnx"]
    end

    subgraph "Execution Space"
    F["User Text Input"] -- "text, voice, speed" --> G["KittenTTS.generate()"]
    G -- "proxies to" --> H["KittenTTS_1_Onnx.generate()"]
    H -- "returns" --> I["numpy.ndarray (24kHz)"]
    
    J["KittenTTS.generate_to_file()"] -- "calls" --> G
    G -- "returns array" --> J
    J -- "writes via" --> K["soundfile.write()"]
    K --> L[".wav File"]
    end
```

**Basic Text Synthesis Flow - Mapping User API to Internal Entities**

Sources: [README.md:79-86](), [example.py:1-27](), [README.md:104-111]()

### Simple Text Generation

The primary method for generating audio in memory is `generate()`. It returns a 1D NumPy array containing audio samples at a fixed sample rate of 24 kHz.

```python
from kittentts import KittenTTS
import soundfile as sf

# Initialize with the 80M parameter model
model = KittenTTS("KittenML/kitten-tts-mini-0.8")

# Generate audio as a NumPy array
audio = model.generate("This high-quality TTS model runs without a GPU.", voice="Jasper")

# Save using external library
sf.write("output.wav", audio, 24000)
```

The `generate()` method supports the following parameters:
* `text`: The raw string to be synthesized.
* `voice`: The name of the voice to use (e.g., "Jasper", "Bella").
* `speed`: A float multiplier for speech rate (default 1.0).
* `clean_text`: A boolean (default `False`) to enable advanced text preprocessing (expanding numbers, currency, etc.).

Sources: [README.md:79-86](), [README.md:113-122](), [example.py:6-26]()

### Model Initialization and Selection

KittenTTS offers several model variants optimized for different performance tiers. When initializing the `KittenTTS` class, the `model_name` refers to the Hugging Face repository ID.

| Model Variant | Parameters | Repository ID |
|:---|:---|:---|
| **Mini** | 80M | `KittenML/kitten-tts-mini-0.8` |
| **Micro** | 40M | `KittenML/kitten-tts-micro-0.8` |
| **Nano** | 15M | `KittenML/kitten-tts-nano-0.8` |
| **Nano (int8)** | 15M | `KittenML/kitten-tts-nano-0.8-int8` |

Sources: [README.md:46-51](), [example.py:6-8]()

## Voice Selection and Configuration

KittenTTS includes 8 built-in voices. These are managed via internal voice embeddings that the `KittenTTS` class maps from user-friendly names to model-specific identifiers.

```mermaid
graph LR
    subgraph "Code Entity: KittenTTS"
    A["available_voices property"] --> B["['Bella', 'Jasper', 'Luna', 'Bruno', 'Rosie', 'Hugo', 'Kiki', 'Leo']"]
    end

    subgraph "Logic: generate(voice=...)"
    C["User Input: 'Bruno'"] --> D["Internal Lookup"]
    D --> E["Voice Embedding Vector"]
    E --> F["ONNX Inference Session"]
    end
```

**Voice Mapping System - Associating Names with Model Inputs**

### Discovering Available Voices

To programmatically check which voices are supported by the currently loaded model, use the `available_voices` property:

```python
model = KittenTTS("KittenML/kitten-tts-mini-0.8")
print(model.available_voices)
# Output: ['Bella', 'Jasper', 'Luna', 'Bruno', 'Rosie', 'Hugo', 'Kiki', 'Leo']
```

Sources: [README.md:97-100](), [README.md:137-139](), [example.py:17-18]()

## Audio Output and File Handling

For convenience, KittenTTS provides a method to bypass manual NumPy handling and write directly to the filesystem.

### Direct File Output

The `generate_to_file()` method handles the synthesis and the file I/O using the `soundfile` library internally.

```python
model.generate_to_file(
    text="Hello, this is Bruno speaking.",
    output_path="bruno_output.wav",
    voice="Bruno",
    speed=0.9,
    clean_text=True
)
```

| Parameter | Type | Default | Description |
|:---|:---|:---|:---|
| `output_path` | `str` | N/A | Destination path for the WAV file. |
| `sample_rate` | `int` | `24000` | Target sample rate for the output file. |
| `clean_text` | `bool` | `True` | Defaults to `True` for file output to ensure normalized speech. |

Sources: [README.md:94-95](), [README.md:124-135]()

## Speed and Text Preprocessing

The synthesis behavior can be tuned using the `speed` and `clean_text` flags.

### Speed Control
The `speed` parameter acts as a temporal scaling factor.
* `speed=1.0`: Standard playback.
* `speed < 1.0`: Slower, more deliberate speech (e.g., 0.8).
* `speed > 1.0`: Faster speech (e.g., 1.2).

### Text Cleaning
The `clean_text` parameter triggers the `TextPreprocessor` pipeline. When set to `True`, the engine expands abbreviations and normalizes non-alphabetic characters (e.g., converting "$10" to "ten dollars") before phonemization.

Sources: [README.md:40-41](), [README.md:91-95](), [README.md:121-122]()

---

# Page: Voice Options

# Voice Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kittentts/onnx_model.py](kittentts/onnx_model.py)

</details>



This page documents the available voice options in KittenTTS and explains the mapping between human-friendly names and internal identifiers. It covers voice selection, naming conventions, and the technical implementation of style embeddings.

KittenTTS provides 8 built-in voices that can be selected by their human-friendly names (e.g., "Jasper", "Bella") or their internal identifiers (e.g., `expr-voice-5-m`).

**Sources**: [README.md:39](), [kittentts/onnx_model.py:103]()

## Available Voices

The following table lists the available voices, their characteristics, and the internal identifiers used by the engine.

| Name | Internal ID | Gender | Expression Style |
| :--- | :--- | :--- | :--- |
| **Bella** | `expr-voice-2-f` | Female | Style 2 |
| **Jasper** | `expr-voice-2-m` | Male | Style 2 |
| **Luna** | `expr-voice-3-f` | Female | Style 3 |
| **Bruno** | `expr-voice-3-m` | Male | Style 3 |
| **Rosie** | **`expr-voice-4-f`** | Female | Style 4 |
| **Hugo** | `expr-voice-4-m` | Male | Style 4 |
| **Kiki** | `expr-voice-5-f` | Female | Style 5 |
| **Leo** | `expr-voice-5-m` | Male | Style 5 |

**Default Voice**: The system uses `expr-voice-5-m` (Leo) as the default internal voice when no parameter is specified in `generate` [kittentts/onnx_model.py:142]() or `generate_to_file` [kittentts/onnx_model.py:170]().

**Sources**: [README.md:99](), [kittentts/onnx_model.py:99-103]()

## Voice Mapping Architecture

The system bridges human-readable names to internal identifiers using `voice_aliases`. This mapping allows users to use natural names while the engine processes specific embedding keys.

### Natural Language to Code Entity Space

The following diagram illustrates how a user-provided voice name travels through the system to become a style vector for the ONNX model.

```mermaid
graph TD
    User(["User Name: 'Jasper'"]) -- "passed to generate()" --> API["KittenTTS.generate()"]
    API -- "calls" --> Prep["KittenTTS_1_Onnx._prepare_inputs()"]
    
    subgraph "Internal Mapping Logic"
        Alias{"voice in self.voice_aliases?"}
        Lookup["voice = self.voice_aliases['Jasper']"]
        Result["Internal ID: 'expr-voice-2-m'"]
    end

    Prep --> Alias
    Alias -- "Yes" --> Lookup
    Lookup --> Result
    Result --> Valid{"voice in self.available_voices?"}
    
    subgraph "Data Retrieval"
        NPZ[("self.voices (from voices.npz)")]
        Slice["ref_s = self.voices['expr-voice-2-m'][ref_id:ref_id+1]"]
    end

    Valid -- "Yes" --> Slice
    NPZ -. "loaded at init" .-> Slice
    Slice --> StyleVector["'style' input for ONNX"]
```

**Sources**: [kittentts/onnx_model.py:89](), [kittentts/onnx_model.py:108-114](), [kittentts/onnx_model.py:133-134]()

## Technical Implementation

### Voice Loading and Initialization
During the initialization of `KittenTTS_1_Onnx`, the system loads voice embeddings from a compressed NumPy file (`voices.npz`) [kittentts/onnx_model.py:89](). It maintains a list of `available_voices` which contains the internal keys present in that file [kittentts/onnx_model.py:99-102]().

### Style Vector Selection
Unlike simple one-hot encodings, KittenTTS selects a "style" vector based on the length of the input text to provide variance. The index is calculated as:
`ref_id = min(len(text), self.voices[voice].shape[0] - 1)` [kittentts/onnx_model.py:133]().
This `ref_id` is used to slice a specific row from the voice's embedding matrix [kittentts/onnx_model.py:134]().

### Speed Priors
The system supports `speed_priors`, which are voice-specific multipliers applied automatically to the global `speed` parameter [kittentts/onnx_model.py:116-117](). This allows fine-tuning for voices that might naturally sound too fast or slow at a default 1.0 setting.

### Voice Selection Flow
The logic for resolving a voice name to an embedding is encapsulated in the `_prepare_inputs` method:

```mermaid
flowchart TD
    Start["Input: voice='Bella', speed=1.0"] --> AliasCheck{"In voice_aliases?"}
    AliasCheck -- "Yes" --> Resolve["voice = 'expr-voice-2-f'"]
    Resolve --> AvailCheck{"In available_voices?"}
    AvailCheck -- "No" --> Error["Raise ValueError"]
    AvailCheck -- "Yes" --> SpeedPrior{"In speed_priors?"}
    SpeedPrior -- "Yes" --> ApplySpeed["speed = speed * self.speed_priors[voice]"]
    ApplySpeed --> GetEmbed["Slice embedding from self.voices"]
    GetEmbed --> Final["Return ONNX inputs"]
```

**Sources**: [kittentts/onnx_model.py:108-140]()

## Usage Examples

### Selecting by Name
```python
# Uses the 'Luna' alias for 'expr-voice-3-f'
audio = model.generate("Hello there.", voice="Luna")
```
[README.md:92]()

### Listing Available Voices
The `available_voices` property on the main `KittenTTS` class returns the human-friendly names.
```python
print(model.available_voices)
# Output: ['Bella', 'Jasper', 'Luna', 'Bruno', 'Rosie', 'Hugo', 'Kiki', 'Leo']
```
[README.md:98-99](), [README.md:137-139]()

### Validation Error
If an invalid voice is provided, the system raises a `ValueError` during the input preparation phase.
```python
# This will raise: ValueError: Voice 'Batman' not available.
model.generate("I am vengeance.", voice="Batman")
```
[kittentts/onnx_model.py:113-114]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kittentts/__index__.py](kittentts/__index__.py)
- [kittentts/__init__.py](kittentts/__init__.py)

</details>



This document provides a comprehensive overview of the KittenTTS system architecture, including the layered design, component interactions, and data flow through the text-to-speech pipeline. It covers the high-level architectural patterns and how the major subsystems integrate to deliver lightweight neural TTS synthesis.

For details on specific subsystems, see the following child pages:
- [Package Structure](#3.1) — Organization of the `kittentts` Python package and public API exports.
- [Model Management](#3.2) — Model acquisition from Hugging Face Hub, local caching, and configuration validation.
- [TTS Engine](#3.3) — Core ONNX-based inference engine and audio post-processing.
- [Text Processing Pipeline](#3.4) — Text normalization, phonemization, and tokenization stages.

## System Overview

KittenTTS implements a layered architecture with clear separation of concerns across four primary layers: user interface, model management, text processing, and neural inference. The library is designed to be ultra-lightweight, with the smallest model variant (`kitten-tts-nano`) featuring only 15M parameters [README.md:50-51]().

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        KittenTTS_class["KittenTTS"]
        get_model_func["get_model()"]
    end
    
    subgraph "Model Management Layer"
        download_func["download_from_huggingface()"]
        hf_hub["huggingface_hub"]
        cache_system["Local Cache"]
    end
    
    subgraph "Text Processing Layer"
        phonemizer_backend["phonemizer.backend.EspeakBackend"]
        text_cleaner["TextCleaner"]
        tokenizer["basic_english_tokenize()"]
    end
    
    subgraph "Neural Inference Layer"
        onnx_model["KittenTTS_1_Onnx"]
        onnx_runtime["ort.InferenceSession"]
        voice_embeddings["voices.npz"]
    end
    
    KittenTTS_class --> download_func
    get_model_func --> KittenTTS_class
    download_func --> hf_hub
    download_func --> cache_system
    download_func --> onnx_model
    
    onnx_model --> phonemizer_backend
    onnx_model --> text_cleaner
    onnx_model --> tokenizer
    onnx_model --> onnx_runtime
    onnx_model --> voice_embeddings
```

The architecture follows a dependency injection pattern where the `KittenTTS` class orchestrates model acquisition through `download_from_huggingface()`, which instantiates the core `KittenTTS_1_Onnx` engine with all necessary dependencies [kittentts/__init__.py:1-7]().

Sources: [kittentts/get_model.py:7-25](), [kittentts/onnx_model.py:40-61](), [kittentts/__init__.py:1-7]()

## Component Interaction Flow

### Initialization and Generation Sequence

The following diagram illustrates the lifecycle of a TTS request, from model instantiation to audio generation.

```mermaid
sequenceDiagram
    participant User
    participant KittenTTS_class as "KittenTTS"
    participant download_func as "download_from_huggingface()"
    participant hf_hub as "hf_hub_download()"
    participant KittenTTS_1_Onnx as "KittenTTS_1_Onnx"
    participant ort_session as "ort.InferenceSession"
    
    User->>KittenTTS_class: "__init__(model_name)"
    KittenTTS_class->>download_func: "download_from_huggingface(repo_id)"
    
    download_func->>hf_hub: "config.json"
    hf_hub-->>download_func: "config data"
    download_func->>hf_hub: "model.onnx"
    hf_hub-->>download_func: "model file"
    download_func->>hf_hub: "voices.npz"
    hf_hub-->>download_func: "voice embeddings"
    
    download_func->>KittenTTS_1_Onnx: "instantiate(model_path, voices_path)"
    KittenTTS_1_Onnx->>ort_session: "ort.InferenceSession(model_path)"
    KittenTTS_1_Onnx-->>download_func: "ready model instance"
    download_func-->>KittenTTS_class: "model"
    
    User->>KittenTTS_class: "generate(text, voice, speed)"
    KittenTTS_class->>KittenTTS_1_Onnx: "generate(text, voice, speed)"
    KittenTTS_1_Onnx->>KittenTTS_1_Onnx: "_prepare_inputs()"
    KittenTTS_1_Onnx->>ort_session: "session.run(None, onnx_inputs)"
    ort_session-->>KittenTTS_1_Onnx: "raw audio output"
    KittenTTS_1_Onnx-->>KittenTTS_class: "processed audio array"
    KittenTTS_class-->>User: "numpy audio array"
```

This sequence demonstrates the one-time initialization cost for model download and loading, followed by efficient generation calls that leverage the cached ONNX session. For details, see [TTS Engine](#3.3).

Sources: [kittentts/get_model.py:57-98](), [kittentts/onnx_model.py:89-107]()

## Data Flow Architecture

### Text-to-Speech Processing Pipeline

The pipeline converts text through multiple representation stages: phonemes, tokens, IDs, and finally to audio through neural inference with voice conditioning and speed control.

```mermaid
flowchart TD
    input_text["Input Text<br/>str"] --> prepare_inputs["_prepare_inputs()"]
    voice_param["voice: str"] --> prepare_inputs
    speed_param["speed: float"] --> prepare_inputs
    
    prepare_inputs --> phonemizer_backend["phonemizer.backend.EspeakBackend"]
    phonemizer_backend --> phonemes_list["phonemes_list"]
    
    phonemes_list --> basic_tokenize["basic_english_tokenize()"]
    basic_tokenize --> phonemes_str["phonemes: str"]
    
    phonemes_str --> text_cleaner["TextCleaner.__call__()"]
    text_cleaner --> tokens_list["tokens: list[int]"]
    
    tokens_list --> input_ids["input_ids: np.int64"]
    voice_param --> voices_npz["voices.npz[voice]"]
    voices_npz --> ref_s["style: np.array"]
    speed_param --> speed_array["speed: np.float32"]
    
    input_ids --> onnx_inputs["onnx_inputs: dict"]
    ref_s --> onnx_inputs
    speed_array --> onnx_inputs
    
    onnx_inputs --> ort_session["ort.InferenceSession.run()"]
    ort_session --> raw_output["outputs[0]"]
    raw_output --> audio_trim["audio[5000:-10000]"]
    audio_trim --> final_audio["final_audio: np.ndarray"]
```

For details on the normalization and phonemization steps, see [Text Processing Pipeline](#3.4).

Sources: [kittentts/onnx_model.py:63-87](), [kittentts/onnx_model.py:100-107]()

## Model and Data Management

The system uses Hugging Face Hub's built-in caching mechanism to avoid redundant downloads while maintaining local copies of model artifacts for fast initialization.

| Artifact | Purpose | Runtime Object |
| :--- | :--- | :--- |
| `config.json` | Model metadata and symbol mapping | `TextCleaner` instance |
| `model.onnx` | Neural network weights and graph | `ort.InferenceSession` |
| `voices.npz` | Multi-speaker voice embeddings | `numpy` dictionary |

For details on the model loading lifecycle, see [Model Management](#3.2).

Sources: [kittentts/get_model.py:67-98](), [kittentts/onnx_model.py:41-55]()

## Performance Characteristics

The architecture is optimized for edge deployment and CPU-bound environments [README.md:37-38]():

- **Initialization overhead**: One-time model download and ONNX session creation.
- **Generation latency**: Direct ONNX inference with minimal preprocessing.
- **Memory efficiency**: Models range from 25 MB (int8) to 80 MB [README.md:46-51]().
- **CPU optimization**: ONNX Runtime provides cross-platform CPU inference optimization without requiring a GPU [README.md:141-145]().

Sources: [README.md:16-17](), [README.md:37-43](), [kittentts/onnx_model.py:102]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [kittentts/__index__.py](kittentts/__index__.py)
- [kittentts/__init__.py](kittentts/__init__.py)

</details>



The KittenTTS package is organized as a lightweight, flat Python package designed for ease of use and efficient distribution. It employs a clear separation between its public API, model management logic, and the underlying inference engine.

## Package Organization Overview

KittenTTS follows a streamlined structure where core logic is contained within the `kittentts/` directory. The package uses `__init__.py` to define its public surface and `MANIFEST.in` to manage non-code assets required for inference.

```mermaid
graph TB
    subgraph "kittentts/ [Package Root]"
        INIT["__init__.py"]
        INDEX["__index__.py"]
        GM["get_model.py"] 
        OM["onnx_model.py"]
    end
    
    subgraph "Distribution Files"
        MAN["MANIFEST.in"]
        REQ["requirements.txt"]
        READ["README.md"]
        LIC["LICENSE"]
    end
    
    subgraph "Code Entities"
        I["get_model()"]
        J["KittenTTS"]
    end
    
    INIT -- "exports" --> I
    INIT -- "exports" --> J
    GM -- "defines" --> I
    GM -- "defines" --> J
    OM -- "supports" --> J
    MAN -- "includes" --> INIT
    MAN -- "includes" --> GM
    MAN -- "includes" --> OM
    
    style INIT stroke-width:3px
    style GM stroke-width:2px
    style OM stroke-width:2px
```

**Package Structure and Entity Mapping**

Sources: [kittentts/__init__.py:1-8](), [MANIFEST.in:1-10](), [kittentts/get_model.py:1-5]()

## Module Responsibilities

The functionality is divided into three primary layers, ensuring that high-level user interactions are decoupled from low-level ONNX runtime management.

| Module | Key Code Entities | Responsibility |
|--------|-------------------|----------------|
| `__init__.py` | `__all__`, `__version__` | Defines the public API surface and package metadata. |
| `get_model.py` | `get_model()`, `KittenTTS` | Orchestrates model acquisition (local/remote) and provides the primary user interface. |
| `onnx_model.py` | `KittenTTS_1_Onnx` | Implements the core inference logic, text cleaning, and ONNX session management. |
| `__index__.py` | `get_model` | Provides a secondary entry point for model retrieval. |

```mermaid
graph LR
    subgraph "Public API (Natural Language Space)"
        API["User Interface"]
    end

    subgraph "Code Entity Space"
        direction TB
        INIT_FILE["kittentts/__init__.py"]
        KITTEN_CLASS["class KittenTTS"]
        GET_MOD_FUNC["def get_model()"]
        ONNX_CLASS["class KittenTTS_1_Onnx"]
    end
    
    API --> INIT_FILE
    INIT_FILE --> KITTEN_CLASS
    INIT_FILE --> GET_MOD_FUNC
    KITTEN_CLASS --> ONNX_CLASS
    GET_MOD_FUNC --> KITTEN_CLASS
    
    style INIT_FILE stroke-width:3px
```

**Mapping API Concepts to Code Entities**

Sources: [kittentts/__init__.py:1-8](), [kittentts/__index__.py:1-1](), [kittentts/get_model.py:1-5]()

## Public API Surface

KittenTTS strictly controls its public namespace using the `__all__` attribute in `kittentts/__init__.py`. This ensures that internal utility functions or secondary classes (like `KittenTTS_1_Onnx`) are not accidentally exposed to the user as part of the top-level package.

### Metadata and Exports
The package defines the following metadata directly in the initialization file:
*   **Version**: `0.1.0` [kittentts/__init__.py:3]()
*   **Author**: `KittenML` [kittentts/__init__.py:4]()
*   **Description**: `Ultra-lightweight text-to-speech model with just 15 million parameters` [kittentts/__init__.py:5]()

### Export Mechanism
The exports are managed via explicit imports from the internal `get_model` module:
1.  `get_model`: The primary function for initializing the TTS system [kittentts/__init__.py:1]().
2.  `KittenTTS`: The main class for interacting with the loaded model [kittentts/__init__.py:1]().

```mermaid
flowchart TD
    subgraph "Internal Modules"
        GM_MOD["kittentts.get_model"]
    end

    subgraph "Exposed API (kittentts namespace)"
        direction LR
        EXP1["get_model"]
        EXP2["KittenTTS"]
    end

    GM_MOD -- "import" --> EXP1
    GM_MOD -- "import" --> EXP2
    
    subgraph "Access Control"
        ALL["__all__ = ['get_model', 'KittenTTS']"]
    end

    EXP1 --> ALL
    EXP2 --> ALL
```

**API Export Logic**

Sources: [kittentts/__init__.py:1-8]()

## Distribution and Asset Management

The `MANIFEST.in` file is critical for ensuring that the Python package includes all necessary non-Python artifacts required for the model to function, such as ONNX weights and configuration JSONs.

### Inclusion Rules
*   **Source Code**: All `.py` files are included [MANIFEST.in:4]().
*   **Model Data**: Specific patterns for `.json`, `.txt`, and `.onnx` files ensure the model weights and vocabularies are bundled [MANIFEST.in:5-7]().
*   **Documentation**: `README.md` and `LICENSE` are included at the root [MANIFEST.in:1-2]().
*   **Exclusions**: Compiled Python files (`.pyc`, `.pyo`) and `__pycache__` directories are globally excluded to keep the package clean [MANIFEST.in:8-9]().

Sources: [MANIFEST.in:1-10]()

## Import Paths

KittenTTS supports two primary ways to access the model retrieval logic. While `__init__.py` is the standard entry point, `__index__.py` provides a dedicated path for the `get_model` function.

1.  **Standard Import**: `from kittentts import get_model, KittenTTS` [kittentts/__init__.py:1-7]()
2.  **Index Import**: `from kittentts.__index__ import get_model` [kittentts/__index__.py:1]()

Sources: [kittentts/__init__.py:1-7](), [kittentts/__index__.py:1-1]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/get_model.py](kittentts/get_model.py)

</details>



## Purpose and Scope

The Model Management system handles the acquisition, caching, and initialization of KittenTTS models from Hugging Face Hub. This system provides transparent model downloading, local caching for efficiency, and validation of model compatibility. The primary components are the `KittenTTS` class [kittentts/get_model.py:7-55]() for user-facing model management and the `download_from_huggingface` function [kittentts/get_model.py:58-98]() for backend model acquisition.

The system is designed to support the evolution of the architecture by supporting multiple model types (currently `ONNX1` and `ONNX2`) and handling metadata like voice aliases and speed priors.

## Model Download and Acquisition

The model management system uses Hugging Face Hub as the primary model repository. The `download_from_huggingface` function coordinates the download of essential files for each model: configuration metadata, the ONNX model weights, and voice embeddings.

### Download Process Flow

This diagram illustrates the flow from the high-level `KittenTTS` constructor to the low-level `hf_hub_download` calls and model instantiation.

```mermaid
flowchart TD
    A["KittenTTS.__init__()"] --> B["download_from_huggingface()"]
    B --> C["hf_hub_download('config.json')"]
    C --> D["Load and validate config"]
    D --> E{"config.get('type') in ['ONNX1', 'ONNX2']"}
    E -->|Valid| F["hf_hub_download(config['model_file'])"]
    E -->|Invalid| G["raise ValueError('Unsupported model type')"]
    F --> H["hf_hub_download(config['voices'])"]
    H --> I["KittenTTS_1_Onnx(model_path, voices_path, ...)"]
    I --> J["Return initialized model"]
```

The download process follows a strict sequence to ensure model integrity. The configuration file is downloaded first to determine the correct filenames for the model weights and voice embeddings. This approach allows for flexible model configurations while maintaining backward compatibility.

**Sources: [kittentts/get_model.py:58-98]()**

### Repository ID Handling

The system supports flexible model naming conventions through the `KittenTTS` class constructor. Users can specify either a full repository ID (`"KittenML/kitten-tts-nano-0.8"`) or a shortened model name (`"kitten-tts-nano-0.8"`), with the system automatically prefixing the KittenML organization for convenience.

| Input Format | Resolved Repository ID |
|--------------|----------------------|
| `"kitten-tts-nano-0.8"` | `"KittenML/kitten-tts-nano-0.8"` |
| `"KittenML/kitten-tts-nano-0.8"` | `"KittenML/kitten-tts-nano-0.8"` |
| `"other-org/model-name"` | `"other-org/model-name"` |

**Sources: [kittentts/get_model.py:10-24]()**

## Model Caching Strategy

The system leverages Hugging Face Hub's built-in caching mechanism through the `cache_dir` parameter. When models are downloaded, they are stored locally to avoid repeated downloads on subsequent uses. The caching behavior is controlled at both the `KittenTTS` class level and the `download_from_huggingface` function level.

### Cache Management Flow

```mermaid
flowchart LR
    A["User calls KittenTTS(model_name, cache_dir)"] --> B["Pass cache_dir to download_from_huggingface"]
    B --> C["hf_hub_download with cache_dir"]
    C --> D{"Model files in cache?"}
    D -->|Yes| E["Load from local cache"]
    D -->|No| F["Download from Hugging Face Hub"]
    F --> G["Store in cache_dir"]
    E --> H["KittenTTS_1_Onnx initialization"]
    G --> H
```

**Sources: [kittentts/get_model.py:10-16](), [kittentts/get_model.py:58-73]()**

## Configuration Management

Model configurations are stored in `config.json` files within each Hugging Face repository. The configuration system ensures compatibility by validating the model type and specifying the exact filenames for model components, as well as optional metadata for the inference engine.

### Configuration Structure and Validation

The configuration validation process enforces supported model types (currently `ONNX1` and `ONNX2`), ensuring compatibility with the `KittenTTS_1_Onnx` inference engine.

| Field | Purpose | Requirement |
|-------|---------|-------------|
| `type` | Model architecture version | Must be `ONNX1` or `ONNX2` |
| `model_file` | Filename of the ONNX weights | Required |
| `voices` | Filename of the voice embeddings | Required |
| `speed_priors` | Mapping of voice-specific speed adjustments | Optional |
| `voice_aliases` | Alternative names for voice IDs | Optional |

```mermaid
graph LR
    A["config.json"] --> B["config.get('type')"]
    A --> C["config['model_file']"]
    A --> D["config['voices']"]
    A --> J["config.get('speed_priors')"]
    A --> K["config.get('voice_aliases')"]
    B --> E{"type in ['ONNX1', 'ONNX2']?"}
    E -->|Yes| F["Proceed with download"]
    E -->|No| G["raise ValueError"]
    C --> H["Download ONNX weights"]
    D --> I["Download voices file"]
```

**Sources: [kittentts/get_model.py:75-96]()**

## Model Initialization and Class Integration

The `KittenTTS` class serves as the primary interface for model management, abstracting the complexity of model downloading and initialization from end users. The class delegates model acquisition to `download_from_huggingface` and forwards generation requests to the underlying `KittenTTS_1_Onnx` instance.

### Class Hierarchy and Delegation

This diagram maps the high-level system components to the specific code entities responsible for model lifecycle management.

```mermaid
classDiagram
    class KittenTTS {
        -KittenTTS_1_Onnx model
        +__init__(model_name, cache_dir)
        +generate(text, voice, speed, clean_text)
        +generate_to_file(text, output_path, voice, speed, sample_rate)
        +available_voices
    }
    
    class download_from_huggingface {
        <<Function>>
        +download_from_huggingface(repo_id, cache_dir)
    }
    
    class KittenTTS_1_Onnx {
        +generate(text, voice, speed, clean_text)
        +generate_to_file(text, output_path, voice, speed, sample_rate)
        +all_voice_names
    }
    
    class hf_hub_download {
        <<External>>
    }
    
    KittenTTS --> download_from_huggingface : calls during __init__
    download_from_huggingface --> hf_hub_download : uses for file download
    download_from_huggingface --> KittenTTS_1_Onnx : instantiates and returns
    KittenTTS --> KittenTTS_1_Onnx : delegates generation calls
```

The delegation pattern ensures that the `KittenTTS` class maintains a clean interface while leveraging the specialized functionality of the ONNX inference engine. All generation methods and properties (like `available_voices`) are forwarded directly to the underlying model instance.

**Sources: [kittentts/get_model.py:7-55](), [kittentts/get_model.py:96-98]()**

## Legacy Compatibility

The system includes a legacy `get_model` function that provides backward compatibility for existing code. This function simply wraps the `KittenTTS` class constructor, allowing for a smooth transition from older API patterns to the modern class-based interface.

**Sources: [kittentts/get_model.py:101-103]()**

---

# Page: TTS Engine

# TTS Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/onnx_model.py](kittentts/onnx_model.py)

</details>



This document covers the core text-to-speech inference engine that transforms processed text inputs into audio output using an ONNX neural model. The TTS engine is implemented in the `KittenTTS_1_Onnx` class and represents the computational heart of the KittenTTS system.

For information about text preprocessing and phonemization that feeds into this engine, see [Text Processing Pipeline](#3.4). For details about model downloading and management that provides the engine's resources, see [Model Management](#3.2).

## Engine Architecture

The TTS engine is built around the `KittenTTS_1_Onnx` class, which orchestrates ONNX model inference with supporting text processing and audio generation components.

### Core Engine Components

```mermaid
graph TB
    subgraph "KittenTTS_1_Onnx Class"
        A["session: ort.InferenceSession"]
        B["phonemizer: EspeakBackend"]
        C["text_cleaner: TextCleaner"]
        D["voices: np.ndarray"]
        E["available_voices: list"]
        P["preprocessor: TextPreprocessor"]
    end
    
    subgraph "External Dependencies"
        F["model.onnx"]
        G["voices.npz"]
        H["onnxruntime"]
        I["phonemizer.backend.EspeakBackend"]
    end
    
    subgraph "Input Processing Methods"
        J["_prepare_inputs()"]
        K["basic_english_tokenize()"]
        CH["chunk_text()"]
    end
    
    subgraph "Output Methods"
        L["generate()"]
        M["generate_to_file()"]
        SC["generate_single_chunk()"]
    end
    
    F --> A
    G --> D
    H --> A
    I --> B
    
    B --> J
    C --> J
    D --> J
    K --> J
    P --> L
    
    L --> CH
    CH --> SC
    SC --> J
    J --> SC
    A --> SC
    L --> M
    
    E --> J
```

**ONNX Inference Session Management**

The engine initializes an ONNX Runtime session from the model file and maintains it for repeated inference calls:

| Component | Type | Purpose |
|-----------|------|---------|
| `session` | `ort.InferenceSession` | ONNX model execution environment [kittentts/onnx_model.py:90]() |
| `model_path` | `str` | Path to the ONNX model file [kittentts/onnx_model.py:88]() |
| `voices` | `np.ndarray` | Pre-loaded voice embedding vectors from NPZ [kittentts/onnx_model.py:89]() |
| `available_voices` | `list` | Internal voice identifiers (e.g., `expr-voice-5-m`) [kittentts/onnx_model.py:99-102]() |
| `all_voice_names` | `list` | Human-friendly voice names (e.g., `Bella`, `Jasper`) [kittentts/onnx_model.py:103]() |

Sources: [kittentts/onnx_model.py:80-107]()

## Input Processing Pipeline

The engine transforms text and voice parameters into the inputs required by the ONNX model through the `_prepare_inputs` method.

### Text-to-Tokens Transformation

```mermaid
flowchart TD
    A["text: str"] --> B["phonemizer.phonemize()"]
    B --> C["basic_english_tokenize()"]
    C --> D["' '.join()"]
    D --> E["text_cleaner()"]
    E --> F["tokens.insert(0, 0)"]
    F --> G["tokens.append(10)"]
    G --> H["tokens.append(0)"]
    H --> I["np.array(dtype=int64)"]
    
    V["voice: str"] --> VA["voice_aliases check"]
    VA --> SP["speed_priors adjustment"]
    SP --> SL["style lookup"]
    
    I --> L["input_ids"]
    SL --> M["style"] 
    
    L --> O["onnx_inputs dict"]
    M --> O
```

**Token ID Generation Process**

The `TextCleaner` class maps phonetic symbols to integer token IDs using a comprehensive symbol dictionary:

| Symbol Category | Examples | Purpose |
|----------------|----------|---------|
| `_pad` | `$` | Padding token [kittentts/onnx_model.py:57]() |
| `_punctuation` | `;:,.!?¡¿—…` | Punctuation marks [kittentts/onnx_model.py:58]() |
| `_letters` | `A-Z a-z` | Standard Latin letters [kittentts/onnx_model.py:59]() |
| `_letters_ipa` | `ɑɐɒæɓ...` | IPA phonetic symbols [kittentts/onnx_model.py:60]() |

The `word_index_dictionary` maps each symbol to a unique integer ID. The input sequence is wrapped with a start token (`0`) and end tokens (`10`, `0`).

Sources: [kittentts/onnx_model.py:55-78](), [kittentts/onnx_model.py:120-132]()

### Voice Embedding and Style Selection

Voice embeddings are loaded from the `voices.npz` file. The engine uses a "style" vector derived from these embeddings based on the input text length to provide natural variation.

| Feature | Implementation |
|---------|----------------|
| **Voice Aliases** | Maps friendly names to internal IDs via `voice_aliases` [kittentts/onnx_model.py:110-111]() |
| **Speed Priors** | Applies voice-specific speed multipliers from `speed_priors` [kittentts/onnx_model.py:116-117]() |
| **Style Selection** | Selects a slice of the voice embedding based on text length: `ref_id = min(len(text), self.voices[voice].shape[0] - 1)` [kittentts/onnx_model.py:133-134]() |

Sources: [kittentts/onnx_model.py:108-140]()

## Inference and Post-Processing

The core inference process executes the neural model and processes the output audio.

### Chunking and Generation

For long texts, the engine uses `chunk_text` to split the input into manageable segments (default max 400 characters) to maintain synthesis quality.

```mermaid
graph TB
    subgraph "generate() logic"
        A["Input Text"] --> B["TextPreprocessor"]
        B --> C["chunk_text()"]
        C --> D["Loop Chunks"]
        D --> E["generate_single_chunk()"]
        E --> F["np.concatenate()"]
    end
```

Sources: [kittentts/onnx_model.py:24-52](), [kittentts/onnx_model.py:142-148]()

### Audio Post-Processing (Trimming)

The ONNX model generates audio that includes trailing artifacts. The `generate_single_chunk` method performs a specific trim to ensure clean output:

```python
# Trim audio artifacts from the end of the generated sequence
audio = outputs[0][..., :-5000]
```

This removes the last 5000 samples from the model's output tensor to prevent "clicks" or noise at the end of synthesized segments.

Sources: [kittentts/onnx_model.py:163-168]()

## Engine Interface Methods

The `KittenTTS_1_Onnx` class provides the following primary methods:

| Method | Purpose |
|--------|---------|
| `generate()` | Main entry point. Handles text cleaning, chunking, and full synthesis [kittentts/onnx_model.py:142]() |
| `generate_single_chunk()` | Low-level method that runs inference on a single string and trims the output [kittentts/onnx_model.py:150]() |
| `generate_to_file()` | High-level wrapper that synthesizes text and saves it as a WAV file using `soundfile` [kittentts/onnx_model.py:170]() |
| `_prepare_inputs()` | Internal utility to phonemize text and prepare ONNX tensors [kittentts/onnx_model.py:108]() |

### File Output Configuration

The `generate_to_file` method defaults to a sample rate of **24,000 Hz**, which matches the native output of the KittenTTS models.

Sources: [kittentts/onnx_model.py:170-184]()

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/onnx_model.py](kittentts/onnx_model.py)
- [kittentts/preprocess.py](kittentts/preprocess.py)

</details>



This document describes the text processing pipeline that transforms raw text input into tokenized sequences suitable for the ONNX neural TTS model. The pipeline consists of normalization (TextPreprocessor), chunking, phonemization, tokenization, and symbol mapping.

## Pipeline Overview

The text processing pipeline is orchestrated primarily within the `KittenTTS_1_Onnx` class. It transforms natural language into a numerical representation that the neural model can interpret as speech instructions.

### Natural Language to Code Entity Space

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        IN["Raw Input Text"]
    end

    subgraph "Code Entity Space"
        PRE["TextPreprocessor"]
        CHUNK["chunk_text()"]
        PHON["phonemizer.backend.EspeakBackend"]
        CLEAN["TextCleaner"]
        PREP["_prepare_inputs()"]
    end

    IN -->|"generate(clean_text=True)"| PRE
    PRE -->|"Normalized Text"| CHUNK
    CHUNK -->|"Text Chunks"| PHON
    PHON -->|"IPA Phonemes"| CLEAN
    CLEAN -->|"Token IDs"| PREP
    PREP -->|"ONNX Input Dict"| MODEL["Inference Session"]
```

Sources: [kittentts/onnx_model.py:80-106](), [kittentts/onnx_model.py:142-148]()

## Text Normalization (TextPreprocessor)

Before phonemization, text undergoes normalization to expand non-spoken symbols into words. This is handled by the `TextPreprocessor` class.

### Normalization Capabilities
The `TextPreprocessor` uses a series of regular expressions and helper functions to transform:
*   **Numbers**: `123` becomes "one hundred twenty-three" [kittentts/preprocess.py:63-98]().
*   **Currencies**: `$5.00` becomes "five dollars" [kittentts/preprocess.py:166-166]().
*   **Dates/Times**: `3:30pm` becomes "three thirty p m" [kittentts/preprocess.py:169-169]().
*   **Units**: `5kg` becomes "five kilograms" [kittentts/preprocess.py:179-180]().
*   **Abbreviations**: Handles common expansions for titles and measurements.

Sources: [kittentts/preprocess.py:1-200](), [kittentts/onnx_model.py:106-106]()

## Text Chunking

To handle long inputs and maintain prosodic quality, text is split into smaller segments using the `chunk_text` function.

| Feature | Implementation Detail |
| :--- | :--- |
| **Split Logic** | Splits primarily on punctuation `[.!?]+` [kittentts/onnx_model.py:28-28](). |
| **Max Length** | Default `max_len=400` characters [kittentts/onnx_model.py:24-24](). |
| **Word Wrapping** | If a sentence exceeds `max_len`, it is split by words to fit [kittentts/onnx_model.py:42-50](). |
| **Punctuation** | Uses `ensure_punctuation` to append a comma if a chunk lacks terminal punctuation [kittentts/onnx_model.py:14-21](). |

Sources: [kittentts/onnx_model.py:24-52]()

## Phonemization and Tokenization

The core of the pipeline converts normalized text into International Phonetic Alphabet (IPA) symbols and then into discrete integer tokens.

### Phonemization Stage
The system uses `phonemizer.backend.EspeakBackend` initialized with:
*   **Language**: `en-us` [kittentts/onnx_model.py:93-93]().
*   **Stress**: `with_stress=True` to capture emphasis [kittentts/onnx_model.py:93-93]().
*   **Punctuation**: `preserve_punctuation=True` to maintain rhythm [kittentts/onnx_model.py:93-93]().

### Tokenization Implementation
After phonemization, `basic_english_tokenize` splits the IPA string using the regex `r"\w+|[^\w\s]"` to isolate phonemes and punctuation marks [kittentts/onnx_model.py:8-12]().

Sources: [kittentts/onnx_model.py:92-95](), [kittentts/onnx_model.py:120-125]()

## Symbol Mapping (TextCleaner)

The `TextCleaner` class maps characters to numerical IDs based on a fixed vocabulary.

### Vocabulary Structure
The vocabulary is built from four components:
1.  **Padding**: `$` (ID 0) [kittentts/onnx_model.py:57-57]().
2.  **Punctuation**: `;:,.!?¡¿—…"«»"" ` [kittentts/onnx_model.py:58-58]().
3.  **Letters**: Standard A-Z and a-z [kittentts/onnx_model.py:59-59]().
4.  **IPA Symbols**: A comprehensive list of 100+ phonetic characters [kittentts/onnx_model.py:60-60]().

The `__call__` method converts characters to their index in the `word_index_dictionary`. Any character not found in the dictionary is silently dropped [kittentts/onnx_model.py:70-77]().

Sources: [kittentts/onnx_model.py:55-78]()

## Input Preparation for ONNX

The final stage, `_prepare_inputs`, assembles the processed tokens into the tensor format required by the model.

```mermaid
sequenceDiagram
    participant P as "_prepare_inputs()"
    participant C as "TextCleaner"
    participant V as "Voice Embeddings"

    P->>C: Pass phoneme string
    C-->>P: Return token ID list
    Note over P: Insert start token (0)<br/>Append end tokens (10, 0)
    P->>V: Lookup voice by name/alias
    V-->>P: Return style vector (ref_s)
    Note over P: Create np.int64 input_ids<br/>Create np.float32 speed array
    P-->>MODEL: Return dictionary for session.run()
```

### Final Tensor Construction
*   **input_ids**: A `numpy.int64` array containing the tokens wrapped with a start token `0` and end tokens `10, 0` [kittentts/onnx_model.py:128-132]().
*   **style**: A slice of the voice embedding matrix (`self.voices`) based on the length of the input text [kittentts/onnx_model.py:133-134]().
*   **speed**: A `numpy.float32` array containing the playback rate, adjusted by voice-specific speed priors if applicable [kittentts/onnx_model.py:116-117](), [kittentts/onnx_model.py:139-139]().

Sources: [kittentts/onnx_model.py:108-140]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/get_model.py](kittentts/get_model.py)
- [kittentts/onnx_model.py](kittentts/onnx_model.py)

</details>



This page provides comprehensive documentation for all public classes, methods, and functions in the KittenTTS API. It covers the main user-facing interfaces for text-to-speech synthesis, model management, and configuration options.

For architectural details about how these components work internally, see [Architecture](#3). For usage examples and tutorials, see [Getting Started](#2).

## API Overview

The KittenTTS public API consists of three main entry points that provide different levels of abstraction for text-to-speech functionality:

```mermaid
graph TB
    subgraph "Public_API_Surface"
        A["KittenTTS_class"]
        B["get_model_function"]  
        C["download_from_huggingface_function"]
    end
    
    subgraph "Core_Implementation"
        D["KittenTTS_1_Onnx_class"]
        E["onnxruntime_InferenceSession"]
        F["Voice_Embeddings_npz"]
    end
    
    subgraph "External_Services"
        G["Hugging_Face_Hub"]
        H["Local_Cache_Dir"]
    end
    
    A --> D
    B --> A
    C --> D
    D --> E
    D --> F
    C --> G
    C --> H
    A --> C
```

**Sources:** [kittentts/get_model.py:7-55](), [kittentts/get_model.py:58-98](), [kittentts/onnx_model.py:80-106]()

## Quick Reference

| Component | Purpose | Primary Methods | Location |
|-----------|---------|----------------|----------|
| `KittenTTS` | Main user interface for TTS synthesis | `generate()`, `generate_to_file()`, `available_voices` | [kittentts/get_model.py:7-55]() |
| `get_model()` | Legacy function for model instantiation | Returns `KittenTTS` instance | [kittentts/get_model.py:101-103]() |
| `download_from_huggingface()` | Model acquisition from HF Hub | Downloads and instantiates `KittenTTS_1_Onnx` | [kittentts/get_model.py:58-98]() |
| `KittenTTS_1_Onnx` | Low-level ONNX inference engine | `generate_single_chunk()`, `_prepare_inputs()` | [kittentts/onnx_model.py:80-185]() |

**Sources:** [kittentts/get_model.py:7-103](), [kittentts/onnx_model.py:80-185]()

## API Call Flow

This diagram shows how user API calls translate to internal operations and code entities:

```mermaid
sequenceDiagram
    participant User
    participant KittenTTS as "KittenTTS_Class"
    participant DFH as "download_from_huggingface()"
    participant HF as "hf_hub_download()"
    participant ONNX as "KittenTTS_1_Onnx_Class"
    participant GEN as "model.generate()"
    
    User->>KittenTTS: "KittenTTS(model_name, cache_dir)"
    KittenTTS->>DFH: "download_from_huggingface(repo_id, cache_dir)"
    DFH->>HF: "fetch config.json"
    DFH->>HF: "fetch model_file and voices"
    HF-->>DFH: "local file paths"
    DFH->>ONNX: "KittenTTS_1_Onnx(model_path, voices_path, ...)"
    ONNX-->>DFH: "instance"
    DFH-->>KittenTTS: "self.model = instance"
    
    User->>KittenTTS: "generate(text, voice, speed)"
    KittenTTS->>GEN: "self.model.generate(text, voice, speed)"
    GEN-->>KittenTTS: "numpy.ndarray"
    KittenTTS-->>User: "audio data"
```

**Sources:** [kittentts/get_model.py:10-24](), [kittentts/get_model.py:26-38](), [kittentts/get_model.py:58-98](), [kittentts/onnx_model.py:142-148]()

## Constructor Parameters and Return Types

### KittenTTS Class Initialization

The `KittenTTS` constructor handles model resolution and caching:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | `str` | `"KittenML/kitten-tts-nano-0.8"` | HF repository ID or short name |
| `cache_dir` | `str` or `None` | `None` | Custom cache directory path |

**Name Resolution Logic:**
- If `model_name` contains `/`: Used as full repository ID [kittentts/get_model.py:21-22]().
- If no `/` present: Prefixed with `"KittenML/"` namespace [kittentts/get_model.py:18-20]().

**Sources:** [kittentts/get_model.py:10-24]()

### Audio Generation Methods

The high-level API provides two ways to retrieve synthesized audio:

| Method | Return Type | Sample Rate | Description |
|--------|-------------|-------------|-------------|
| `generate()` | `numpy.ndarray` | 24 kHz | Returns raw audio data [kittentts/get_model.py:26-38](). |
| `generate_to_file()` | `None` | Configurable | Saves audio to disk via `soundfile` [kittentts/get_model.py:40-50](). |

**Sources:** [kittentts/get_model.py:26-50](), [kittentts/onnx_model.py:142-185]()

## Voice and Speed Parameters

### Voice Selection

The `voice` parameter accepts predefined voice identifiers or aliases defined in the model configuration. The `KittenTTS.available_voices` property provides a list of human-readable names [kittentts/get_model.py:52-55]().

```mermaid
graph LR
    subgraph "Input_Voice_Identifier"
        A["Voice_Name_e.g._'Bella'"]
    end
    
    subgraph "Internal_Mapping"
        B["voice_aliases_lookup"]
        C["expr-voice-X-f/m"]
    end
    
    subgraph "Data_Retrieval"
        D["voices.npz_Embeddings"]
    end
    
    A --> B
    B --> C
    C --> D
```

**Sources:** [kittentts/get_model.py:52-55](), [kittentts/onnx_model.py:103-114](), [kittentts/onnx_model.py:133-134]()

### Speed Control

The `speed` parameter is a `float` (default `1.0`) that adjusts the synthesis rate. It is combined with `speed_priors` from the model configuration during input preparation [kittentts/onnx_model.py:116-117]().

**Sources:** [kittentts/get_model.py:26](), [kittentts/onnx_model.py:108-140]()

## Error Handling

The API validates model configurations and input parameters:

| Error Type | Trigger Condition | Source Location |
|------------|-------------------|----------------|
| `ValueError` | Unsupported model type (not `ONNX1` or `ONNX2`) | [kittentts/get_model.py:79-80]() |
| `ValueError` | Requested voice not found in `available_voices` | [kittentts/onnx_model.py:113-114]() |
| `KeyError` | Tokenization character not in `word_index_dictionary` | [kittentts/onnx_model.py:75-76]() |

**Sources:** [kittentts/get_model.py:79-80](), [kittentts/onnx_model.py:113-114]()

## Detailed Component Documentation

For comprehensive documentation of individual API components, see the following child pages:

- **[KittenTTS Class](#4.1)** — Complete documentation of the main `KittenTTS` class including constructor parameters, `generate()`, and the `available_voices` property.
- **[Model Loading Functions](#4.2)** — Documentation for `get_model()` and `download_from_huggingface()`, including the `config.json` schema and asset retrieval lifecycle.
- **[ONNX Implementation](#4.3)** — Lower-level documentation of the `KittenTTS_1_Onnx` class, `TextCleaner`, and text processing utilities like `chunk_text`.

**Sources:** [kittentts/get_model.py:1-103](), [kittentts/onnx_model.py:1-185]()

---

# Page: KittenTTS Class

# KittenTTS Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kittentts/get_model.py](kittentts/get_model.py)

</details>



## Purpose and Scope

This document provides comprehensive API documentation for the `KittenTTS` class, which serves as the primary high-level interface for text-to-speech synthesis in KittenTTS. The `KittenTTS` class handles model downloading, caching, and provides simplified methods for generating speech from text. It is designed to be ultra-lightweight, supporting models from 15M to 80M parameters [README.md:14-16]().

For information about the underlying ONNX implementation, see [ONNX Implementation](). For model loading utilities, see [Model Loading Functions]().

## Class Overview

The `KittenTTS` class is defined in [kittentts/get_model.py:7-55]() and acts as a wrapper around the lower-level `KittenTTS_1_Onnx` implementation. It automatically handles model acquisition from Hugging Face Hub and provides a clean interface for speech synthesis.

### Constructor

```python
KittenTTS(model_name="KittenML/kitten-tts-nano-0.8", cache_dir=None)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | `str` | `"KittenML/kitten-tts-nano-0.8"` | Hugging Face repository ID or model name |
| `cache_dir` | `str` or `None` | `None` | Directory to cache downloaded files |

The constructor automatically downloads the specified model using the `download_from_huggingface()` function and initializes the underlying ONNX model instance [kittentts/get_model.py:24]().

**Model Name Handling**: The constructor accepts both full repository IDs (e.g., `"KittenML/kitten-tts-nano-0.8"`) and short names (e.g., `"kitten-tts-nano-0.8"`). Short names are automatically prefixed with `"KittenML/"` as seen in [kittentts/get_model.py:18-22]().

**Sources**: [kittentts/get_model.py:7-24](), [README.md:104-111]()

## Methods

### generate()

```python
generate(text, voice="expr-voice-5-m", speed=1.0, clean_text=False)
```

Generates audio from input text using the specified voice and speed parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | Required | Input text to synthesize |
| `voice` | `str` | `"expr-voice-5-m"` | Voice identifier (e.g., "Jasper", "Luna") |
| `speed` | `float` | `1.0` | Speech speed multiplier |
| `clean_text` | `bool` | `False` | Preprocess text (expand numbers, currencies, etc.) |

**Returns**: `numpy.ndarray` - Audio data as a numpy array at 24kHz sample rate [README.md:115]().

This method delegates directly to the underlying `KittenTTS_1_Onnx.generate()` method as shown in [kittentts/get_model.py:38]().

**Sources**: [kittentts/get_model.py:26-38](), [README.md:113-122]()

### generate_to_file()

```python
generate_to_file(text, output_path, voice="expr-voice-5-m", speed=1.0, sample_rate=24000)
```

Generates audio from text and saves it directly to a file.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | Required | Input text to synthesize |
| `output_path` | `str` | Required | Path to save the audio file |
| `voice` | `str` | `"expr-voice-5-m"` | Voice identifier |
| `speed` | `float` | `1.0` | Speech speed multiplier |
| `sample_rate` | `int` | `24000` | Audio sample rate in Hz |

This method combines generation and file output in a single operation, delegating to the underlying model's `generate_to_file()` method [kittentts/get_model.py:50]().

**Sources**: [kittentts/get_model.py:40-50](), [README.md:124-135]()

## Properties

### available_voices

```python
@property
available_voices
```

**Returns**: `list` - List of available voice names (e.g., `['Bella', 'Jasper', 'Luna', 'Bruno', 'Rosie', 'Hugo', 'Kiki', 'Leo']`) [README.md:139]().

This property provides access to all voice options supported by the current model. It delegates to the underlying ONNX model's `all_voice_names` property [kittentts/get_model.py:55]().

**Sources**: [kittentts/get_model.py:52-55](), [README.md:97-100](), [README.md:137-139]()

## Class Architecture and Data Flow

### KittenTTS Class Internal Architecture

The following diagram illustrates the relationship between the high-level `KittenTTS` class and the internal model management and inference components.

```mermaid
graph TB
    subgraph "Public API [kittentts/get_model.py]"
        A["KittenTTS.__init__()"]
        B["KittenTTS.generate()"]
        C["KittenTTS.generate_to_file()"]
        D["KittenTTS.available_voices"]
    end
    
    subgraph "Model Acquisition [kittentts/get_model.py]"
        E["download_from_huggingface()"]
        F["hf_hub_download()"]
        G["config.json"]
        H["model_file (.onnx)"]
        I["voices_file (.npz)"]
    end
    
    subgraph "Inference Engine [kittentts/onnx_model.py]"
        J["KittenTTS_1_Onnx"]
        K["KittenTTS_1_Onnx.generate()"]
        L["KittenTTS_1_Onnx.generate_to_file()"]
        M["KittenTTS_1_Onnx.all_voice_names"]
    end
    
    A --> E
    E --> F
    F --> G
    F --> H
    F --> I
    E --> J
    
    B --> K
    C --> L
    D --> M
    
    G -- "speed_priors/aliases" --> J
    H -- "model_path" --> J
    I -- "voices_path" --> J
```

**Sources**: [kittentts/get_model.py:7-98](), [kittentts/onnx_model.py:4-96]()

### Method Call Flow

This sequence diagram shows the data flow from a user call through the internal acquisition and inference layers.

```mermaid
sequenceDiagram
    participant User
    participant KittenTTS_Class as "KittenTTS [get_model.py]"
    participant download_func as "download_from_huggingface()"
    participant HF_Hub as "huggingface_hub"
    participant ONNX_Model as "KittenTTS_1_Onnx [onnx_model.py]"
    
    User->>KittenTTS_Class: "KittenTTS('kitten-tts-mini-0.8')"
    KittenTTS_Class->>download_func: "repo_id='KittenML/kitten-tts-mini-0.8'"
    download_func->>HF_Hub: "hf_hub_download('config.json')"
    HF_Hub-->>download_func: "local_config_path"
    download_func->>HF_Hub: "hf_hub_download(model_file)"
    HF_Hub-->>download_func: "local_model_path"
    download_func->>ONNX_Model: "__init__(model_path, voices_path, ...)"
    ONNX_Model-->>download_func: "model_instance"
    download_func-->>KittenTTS_Class: "model_instance"
    KittenTTS_Class-->>User: "ready object"
    
    User->>KittenTTS_Class: "generate('Hello', voice='Jasper')"
    KittenTTS_Class->>ONNX_Model: "generate('Hello', voice='Jasper', speed=1.0)"
    ONNX_Model-->>KittenTTS_Class: "numpy_audio_array"
    KittenTTS_Class-->>User: "audio_data"
```

**Sources**: [kittentts/get_model.py:10-24](), [kittentts/get_model.py:26-38](), [kittentts/get_model.py:58-98]()

## Usage Patterns

### Basic Instantiation and Generation
```python
from kittentts import KittenTTS

# Standard usage with default nano model
tts = KittenTTS()
audio = tts.generate("This high-quality TTS model runs without a GPU.", voice="Jasper")

# Using a specific model variant
tts_mini = KittenTTS("kitten-tts-mini-0.8")
audio_luna = tts_mini.generate("Hello world", voice="Luna", speed=1.2)
```

### Voice Selection
```python
# List available voices
print(tts.available_voices) 
# ['Bella', 'Jasper', 'Luna', 'Bruno', 'Rosie', 'Hugo', 'Kiki', 'Leo']

# Generate with specific voice
audio = tts.generate("Hello", voice="Bruno")
```

### File Output
```python
# Direct file generation with sample rate control
tts.generate_to_file(
    "Saving directly to disk.", 
    "output.wav", 
    voice="Rosie", 
    sample_rate=24000
)
```

**Sources**: [README.md:78-100](), [kittentts/get_model.py:26-50]()

---

# Page: Model Loading Functions

# Model Loading Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/get_model.py](kittentts/get_model.py)

</details>



This document covers the model loading and acquisition functions in KittenTTS, specifically `get_model()` and `download_from_huggingface()`. These functions handle downloading TTS models from Hugging Face Hub, managing local caching, and instantiating the ONNX-based inference engine.

For information about the main `KittenTTS` class interface, see [KittenTTS Class](). For details about the underlying ONNX implementation, see [ONNX Implementation]().

## Overview

The model loading system in KittenTTS provides two primary entry points for acquiring pre-trained models from Hugging Face Hub. The system automatically downloads model artifacts, validates configurations, and instantiates the appropriate inference engine.

## Model Loading Flow

The following diagram illustrates the complete model loading workflow and how system functions map to the asset retrieval lifecycle.

**Model Retrieval Lifecycle**
```mermaid
flowchart TD
    A["get_model()"] --> B["KittenTTS.__init__()"]
    B --> C["download_from_huggingface()"]
    C --> D["hf_hub_download('config.json')"]
    D --> E["json.load() config"]
    E --> F{"Validate 'type'"}
    F -- "ONNX1 or ONNX2" --> G["hf_hub_download(config['model_file'])"]
    F -- "Invalid" --> ERR["raise ValueError"]
    G --> H["hf_hub_download(config['voices'])"]
    H --> I["KittenTTS_1_Onnx()"]
    I --> J["Ready Model Instance"]
    
    subgraph "Natural Language Space"
    K["'User requests model'"]
    end
    K --> A
```
Sources: [kittentts/get_model.py:101-103](), [kittentts/get_model.py:10-24](), [kittentts/get_model.py:58-98]()

## Core Functions

### get_model()

```python
def get_model(repo_id="KittenML/kitten-tts-nano-0.1", cache_dir=None):
```

Legacy function that provides backward compatibility for model acquisition. This function internally creates a `KittenTTS` instance [kittentts/get_model.py:101-103]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_id` | str | "KittenML/kitten-tts-nano-0.1" | Hugging Face repository identifier |
| `cache_dir` | str | None | Local directory for caching downloaded files |

**Returns:** `KittenTTS` instance ready for audio generation [kittentts/get_model.py:103-103]().

Sources: [kittentts/get_model.py:101-103]()

### download_from_huggingface()

```python
def download_from_huggingface(repo_id="KittenML/kitten-tts-nano-0.1", cache_dir=None):
```

Core function that handles the complete model download and instantiation process from Hugging Face Hub [kittentts/get_model.py:58-98]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `repo_id` | str | "KittenML/kitten-tts-nano-0.1" | Hugging Face repository identifier |
| `cache_dir` | str | None | Local directory for caching downloaded files |

**Returns:** `KittenTTS_1_Onnx` instance ready for inference [kittentts/get_model.py:96-98]().

The function performs these operations:
1. Downloads and parses `config.json` via `hf_hub_download` [kittentts/get_model.py:69-77]().
2. Validates model type is either "ONNX1" or "ONNX2" [kittentts/get_model.py:79-80]().
3. Downloads the ONNX model file specified by the `model_file` key in the config [kittentts/get_model.py:83-87]().
4. Downloads the voice embeddings file specified by the `voices` key in the config [kittentts/get_model.py:89-93]().
5. Instantiates `KittenTTS_1_Onnx` with the downloaded artifacts and optional `speed_priors` or `voice_aliases` [kittentts/get_model.py:96-96]().

Sources: [kittentts/get_model.py:58-98]()

## File Download Workflow

The following diagram shows the specific files downloaded and their relationships within the `download_from_huggingface` logic:

**Asset Retrieval Sequence**
```mermaid
sequenceDiagram
    participant F as "download_from_huggingface()"
    participant HF as "huggingface_hub.hf_hub_download"
    participant FS as "Local File System / Cache"
    participant Config as "config.json"
    participant Model as "KittenTTS_1_Onnx"
    
    F->>HF: Download "config.json"
    HF->>FS: Cache config.json
    FS->>F: config_path
    F->>Config: json.load(config_path)
    Config->>F: {"type": "ONNX2", "model_file": "model.onnx", "voices": "voices.npz", ...}
    
    F->>F: Check if type in ["ONNX1", "ONNX2"]
    
    F->>HF: Download config["model_file"]
    HF->>FS: Cache model.onnx
    FS->>F: model_path
    
    F->>HF: Download config["voices"]
    HF->>FS: Cache voices.npz
    FS->>F: voices_path
    
    F->>Model: KittenTTS_1_Onnx(model_path, voices_path, speed_priors, voice_aliases)
    Model->>F: Initialized model instance
```

Sources: [kittentts/get_model.py:68-98]()

## Configuration Management

The system relies on a `config.json` file in the Hugging Face repository to determine which files to download and how to configure the engine.

### config.json Schema

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | str | Yes | Supported types: "ONNX1", "ONNX2" [kittentts/get_model.py:79-79](). |
| `model_file` | str | Yes | Filename of the ONNX model in the repository [kittentts/get_model.py:85-85](). |
| `voices` | str | Yes | Filename of the voice embeddings file (usually `.npz`) [kittentts/get_model.py:91-91](). |
| `speed_priors`| dict | No | Optional dictionary mapping voice names to speed adjustments [kittentts/get_model.py:96-96](). |
| `voice_aliases`| dict | No | Optional dictionary mapping alias names to internal voice IDs [kittentts/get_model.py:96-96](). |

Sources: [kittentts/get_model.py:76-96]()

## KittenTTS Class Integration

The `KittenTTS` class constructor integrates with the model loading system by resolving repository IDs and invoking the download logic.

**Constructor Logic Flow**
```mermaid
graph LR
    subgraph "KittenTTS.__init__"
    A["Input model_name"] --> B{"Contains '/'?"}
    B -- "No" --> C["repo_id = 'KittenML/' + model_name"]
    B -- "Yes" --> D["repo_id = model_name"]
    C --> E["download_from_huggingface(repo_id, cache_dir)"]
    D --> E
    E --> F["self.model = KittenTTS_1_Onnx instance"]
    end
```

The constructor supports flexible model naming:
- If `model_name` contains "/", it's used as a full Hugging Face repository ID [kittentts/get_model.py:21-22]().
- Otherwise, the "KittenML/" prefix is automatically prepended [kittentts/get_model.py:18-20]().

Sources: [kittentts/get_model.py:10-24]()

## Caching Behavior

Both `KittenTTS` and `download_from_huggingface` accept an optional `cache_dir` parameter [kittentts/get_model.py:10-15](), [kittentts/get_model.py:58-63](). This is passed directly to `huggingface_hub.hf_hub_download` [kittentts/get_model.py:72-72](). If `None`, the default Hugging Face cache location (typically `~/.cache/huggingface/hub`) is used.

Sources: [kittentts/get_model.py:68-73](), [kittentts/get_model.py:83-87](), [kittentts/get_model.py:89-93]()

## Error Handling

The model loading system includes validation to ensure compatibility:

- **Model Type Validation**: If the `type` field in `config.json` is not "ONNX1" or "ONNX2", a `ValueError` is raised [kittentts/get_model.py:79-80]().
- **File Retrieval**: `hf_hub_download` will raise errors if the repository or specific files (`config.json`, `model_file`, `voices`) cannot be found or accessed [kittentts/get_model.py:69-93]().

Sources: [kittentts/get_model.py:79-80]()

---

# Page: ONNX Implementation

# ONNX Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kittentts/onnx_model.py](kittentts/onnx_model.py)

</details>



This page documents the lower-level ONNX implementation provided by the `KittenTTS_1_Onnx` class, which serves as the core text-to-speech engine in KittenTTS. This documentation is intended for developers who need to understand the internal workings of the TTS engine or wish to use the ONNX implementation directly.

For high-level usage of KittenTTS, see [Basic Usage](2.2). For information about the overall TTS engine architecture, see [TTS Engine](3.3). For documentation of the public-facing API, see [KittenTTS Class](4.1).

## Overview

The `KittenTTS_1_Onnx` class [kittentts/onnx_model.py:80-183]() provides direct access to the ONNX-based text-to-speech model. It handles the complete pipeline from text input to audio output, including text normalization via `TextPreprocessor` [kittentts/onnx_model.py:106](), chunking for long sequences [kittentts/onnx_model.py:24-52](), phonemization, tokenization, and ONNX model inference.

**Core Architecture and Data Flow**

```mermaid
graph TB
    subgraph "KittenTTS_1_Onnx Class"
        A["__init__()"]
        B["_prepare_inputs()"]
        C["generate()"]
        D["generate_single_chunk()"]
        E["generate_to_file()"]
    end
    
    subgraph "Text Processing Utilities"
        F["TextCleaner"]
        G["basic_english_tokenize()"]
        H["chunk_text()"]
        I["ensure_punctuation()"]
    end
    
    subgraph "External Components"
        J["ort.InferenceSession"]
        K["phonemizer.EspeakBackend"]
        L["TextPreprocessor"]
    end
    
    A --> F
    A --> K
    A --> L
    A --> J
    C --> L
    C --> H
    H --> I
    C --> D
    D --> B
    B --> G
    B --> F
    B --> K
    E --> C
```

Sources: [kittentts/onnx_model.py:8-183]()

## Global Utilities

### Text Normalization and Chunking
To handle long inputs and maintain prosody, the engine employs several utility functions before inference:

*   **`ensure_punctuation(text)`**: Checks if a string ends with standard punctuation (`.!?,;:`); if not, it appends a comma to ensure the model processes the end of the sequence correctly [kittentts/onnx_model.py:14-21]().
*   **`chunk_text(text, max_len=400)`**: Splits input text into smaller segments. It first splits by sentence-ending punctuation [kittentts/onnx_model.py:28](). If a sentence exceeds `max_len`, it is further split by words [kittentts/onnx_model.py:40-50](). Each resulting chunk is passed through `ensure_punctuation` [kittentts/onnx_model.py:37]().
*   **`basic_english_tokenize(text)`**: Uses the regex `\w+|[^\w\s]` to split text into alphanumeric tokens and individual punctuation marks [kittentts/onnx_model.py:8-12]().

Sources: [kittentts/onnx_model.py:8-52]()

### TextCleaner Class
The `TextCleaner` class [kittentts/onnx_model.py:55-77]() converts phonetic symbols and text characters into numerical token IDs.

| Component | Purpose | Definition |
|-----------|---------|------------|
| `_pad` | Sequence padding | `$` [kittentts/onnx_model.py:57]() |
| `_punctuation` | Standard marks | `;:,.!?¡¿—…"«»"" ` [kittentts/onnx_model.py:58]() |
| `_letters` | Latin alphabet | A-Z, a-z [kittentts/onnx_model.py:59]() |
| `_letters_ipa` | Phonetic symbols | IPA extensions and stress markers [kittentts/onnx_model.py:60]() |

The `__call__` method iterates through input characters and retrieves their index from `word_index_dictionary` [kittentts/onnx_model.py:70-77]().

Sources: [kittentts/onnx_model.py:55-77]()

## Class Structure and Initialization

The `KittenTTS_1_Onnx` class initializes the inference environment using `onnxruntime` [kittentts/onnx_model.py:90]() and loads voice embeddings from a `.npz` file [kittentts/onnx_model.py:89]().

**Entity Mapping: Natural Language to Code**

```mermaid
graph LR
    subgraph "System Concepts"
        SC1["Phonemizer"]
        SC2["Inference Engine"]
        SC3["Voice Database"]
        SC4["Text Normalizer"]
    end
    
    subgraph "Code Entities"
        CE1["phonemizer.backend.EspeakBackend"]
        CE2["onnxruntime.InferenceSession"]
        CE3["self.voices (numpy.load)"]
        CE4["TextPreprocessor"]
    end
    
    SC1 --- CE1
    SC2 --- CE2
    SC3 --- CE3
    SC4 --- CE4
```

Sources: [kittentts/onnx_model.py:81-106]()

## Inference Pipeline

### Input Preparation (`_prepare_inputs`)
The `_prepare_inputs` method [kittentts/onnx_model.py:108-140]() transforms text and voice parameters into tensors:
1.  **Voice Mapping**: Resolves `voice_aliases` [kittentts/onnx_model.py:110-111]().
2.  **Speed Adjustment**: Multiplies the requested `speed` by any `speed_priors` defined for the specific voice [kittentts/onnx_model.py:116-117]().
3.  **Phonemization**: Converts text to IPA using `self.phonemizer.phonemize` [kittentts/onnx_model.py:120]().
4.  **Tokenization**: Processes phonemes through `basic_english_tokenize` and `text_cleaner` [kittentts/onnx_model.py:123-125]().
5.  **Framing**: Inserts a start token `0` and end tokens `10, 0` [kittentts/onnx_model.py:128-130]().
6.  **Style Vector**: Selects a style embedding from `self.voices` based on text length [kittentts/onnx_model.py:133-134]().

Sources: [kittentts/onnx_model.py:108-140]()

### Generation Logic
The generation process is split into chunked management and single-chunk inference.

**Inference Execution Flow**

```mermaid
sequenceDiagram
    participant G as generate()
    participant C as chunk_text()
    participant S as generate_single_chunk()
    participant P as _prepare_inputs()
    participant R as ort.InferenceSession.run()

    G->>G: self.preprocessor(text)
    G->>C: chunk_text(text)
    loop For each chunk
        G->>S: generate_single_chunk(chunk)
        S->>P: _prepare_inputs(chunk)
        P-->>S: input_ids, style, speed
        S->>R: run(None, onnx_inputs)
        R-->>S: raw_audio
        S->>S: audio[..., :-5000] (Trim)
        S-->>G: trimmed_chunk
    end
    G->>G: np.concatenate(out_chunks)
```

**Key Methods:**
*   **`generate_single_chunk`**: Executes the actual ONNX session [kittentts/onnx_model.py:163](). It trims the last 5000 samples from the output to remove trailing silence/artifacts [kittentts/onnx_model.py:166]().
*   **`generate`**: Handles the full text by preprocessing, chunking, and concatenating the results of `generate_single_chunk` [kittentts/onnx_model.py:142-148]().
*   **`generate_to_file`**: Wraps `generate` and uses `soundfile.write` to export the resulting NumPy array as an audio file [kittentts/onnx_model.py:170-184]().

Sources: [kittentts/onnx_model.py:142-184]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides essential information for developers working on or contributing to the KittenTTS project. It covers the development environment setup, project structure, dependency management, and packaging configuration required to build and maintain KittenTTS.

For detailed dependency information, see [Dependencies](#5.1). For build and packaging specifics, see [Build and Packaging](#5.2). For license and contribution guidelines, see [License and Contributing](#5.3).

## Development Environment Overview

KittenTTS is designed as a Python package with support for Python 3.8 and above. The project uses both modern (`pyproject.toml`) and legacy (`setup.py`) packaging approaches to ensure broad compatibility across different Python environments and build tools.

### Development Setup Diagram

```mermaid
graph TB
    subgraph DevEnv["Development Environment"]
        Python38["Python >=3.8"]
        VirtualEnv[".venv / venv"]
        GitRepo["Git Repository"]
    end
    
    subgraph PackageConfig["Package Configuration"]
        PyProjectToml["pyproject.toml"]
        SetupPy["setup.py"] 
        GitIgnore[".gitignore"]
    end
    
    subgraph BuildSystem["Build System"]
        Setuptools["setuptools>=45"]
        Wheel["wheel"]
        BuildBackend["setuptools.build_meta"]
    end
    
    subgraph Dependencies["Runtime Dependencies"]
        NumWords["num2words"]
        Spacy["spacy"]
        EspeakLoader["espeakng_loader"]
        Misaki["misaki[en]>=0.9.4"]
        OnnxRuntime["onnxruntime"]
        SoundFile["soundfile"]
        Numpy["numpy"]
        HfHub["huggingface_hub"]
    end
    
    Python38 --> VirtualEnv
    GitRepo --> PackageConfig
    PyProjectToml --> BuildSystem
    SetupPy --> BuildSystem
    PyProjectToml --> Dependencies
    SetupPy --> Dependencies
    
    BuildSystem --> VirtualEnv
    Dependencies --> VirtualEnv
```

Sources: [pyproject.toml:1-29](), [setup.py:1-40](), [.gitignore:181-183]()

## Package Configuration Architecture

KittenTTS uses a dual packaging approach. While `pyproject.toml` is the modern standard for defining build systems and project metadata, `setup.py` is maintained for legacy support and specific setuptools integrations.

### Package Configuration Flow

```mermaid
flowchart TD
    subgraph ModernConfig["Modern Configuration"]
        PyProject["pyproject.toml"]
        ProjectSection["[project]"]
        BuildSection["[build-system]"]
        ToolSection["[tool.setuptools]"]
    end
    
    subgraph LegacyConfig["Legacy Configuration"]
        SetupScript["setup.py"]
        SetupFunction["setup()"]
        FindPackages["find_packages()"]
    end
    
    subgraph SharedMetadata["Package Metadata"]
        Name["name = 'kittentts'"]
        Version["version = '0.8.1'"]
        Description["description = 'Ultra-lightweight...'"]
        Author["author = 'KittenML'"]
        License["license = 'Apache 2.0'"]
    end
    
    PyProject --> ProjectSection
    PyProject --> BuildSection
    PyProject --> ToolSection
    
    SetupScript --> SetupFunction
    SetupFunction --> FindPackages
    
    ProjectSection --> SharedMetadata
    SetupFunction --> SharedMetadata
```

Sources: [pyproject.toml:5-14](), [setup.py:6-15]()

## Build System Configuration

The project uses `setuptools` as the build backend. Configuration ensures that essential non-code assets, such as ONNX models and configuration JSONs, are included in the final distribution.

### Build System Components

| Component | Configuration File | Value | Purpose |
|-----------|-------------------|-------|---------|
| Build Backend | `pyproject.toml` | `setuptools.build_meta` | Modern build interface [pyproject.toml:3]() |
| Build Requirements | `pyproject.toml` | `setuptools>=45`, `wheel` | Minimum build dependencies [pyproject.toml:2]() |
| Package Discovery | `pyproject.toml` | `include = ["kittentts*"]` | Automatic package detection [pyproject.toml:38]() |
| Package Data | `pyproject.toml` | `["*.json", "*.txt", "*.onnx"]` | Include non-Python files [pyproject.toml:41]() |
| Python Versions | Both files | `>=3.8` | Supported Python versions [pyproject.toml:10](), [setup.py:30]() |

### Package Data Inclusion

KittenTTS includes specific file types in the package distribution to ensure the engine has access to its models and configurations:

```mermaid
graph LR
    subgraph Assets["Static Assets"]
        JsonFiles["*.json"]
        TextFiles["*.txt"] 
        OnnxFiles["*.onnx"]
    end
    
    subgraph SetuptoolsConfig["setuptools.package-data"]
        KittenttsPattern["kittentts = [...]"]
    end
    
    JsonFiles --> SetuptoolsConfig
    TextFiles --> SetuptoolsConfig  
    OnnxFiles --> SetuptoolsConfig
```

Sources: [pyproject.toml:40-42]()

## Dependency Management

KittenTTS dependencies are categorized into text processing, neural inference, and model management. These are listed in both `pyproject.toml` and `setup.py` to ensure consistency.

### Dependency Categories

```mermaid
graph TB
    subgraph TextProcessing["Text Processing"]
        NumWords["num2words"]
        Spacy["spacy"]
        Misaki["misaki[en]"]
        EspeakLoader["espeakng_loader"]
    end
    
    subgraph Inference["Neural Inference"]
        OnnxRuntime["onnxruntime"]
        Numpy["numpy"]
    end
    
    subgraph Utils["Infrastructure"]
        HfHub["huggingface_hub"]
        SoundFile["soundfile"]
    end
    
    TextProcessing --> Dependencies["Runtime Requirements"]
    Inference --> Dependencies
    Utils --> Dependencies
```

Sources: [pyproject.toml:20-29](), [setup.py:31-40]()

## Project Metadata and URLs

The project configuration includes comprehensive metadata for package discovery and repository links.

### Project URLs Configuration

| URL Type | Configuration | Target |
|----------|---------------|--------|
| Homepage | `pyproject.toml` | `https://github.com/kittenml/kittentts` [pyproject.toml:32]() |
| Repository | `pyproject.toml` | `https://github.com/kittenml/kittentts` [pyproject.toml:33]() |
| Issues | `pyproject.toml` | `https://github.com/kittenml/kittentts/issues` [pyproject.toml:34]() |
| Bug Reports | `setup.py` | `https://github.com/kittenml/kittentts/issues` [setup.py:43]() |
| Source | `setup.py` | `https://github.com/kittenml/kittentts` [setup.py:44]() |

### Classification and Keywords

The package is classified under specific PyPI categories to improve discoverability:

*   **Topic**: Multimedia :: Sound/Audio :: Speech
*   **Topic**: Scientific/Engineering :: Artificial Intelligence
*   **Development Status**: 3 - Alpha
*   **Intended Audience**: Developers
*   **Keywords**: `text-to-speech`, `tts`, `speech-synthesis`, `neural-networks`, `onnx`

Sources: [pyproject.toml:15-19](), [setup.py:16-29,41]()

## Version and Compatibility Management

KittenTTS maintains version `0.8.1` across configuration files and supports a range of Python versions for broad compatibility.

### Python Version Support Matrix

| Python Version | Status | Configuration Files |
|----------------|--------|-------------------|
| 3.8 | Supported | `pyproject.toml`, `setup.py` |
| 3.9 | Supported | `setup.py` |
| 3.10 | Supported | `setup.py` |
| 3.11 | Supported | `setup.py` |
| 3.12 | Supported | `setup.py` |

The minimum Python version requirement is consistently specified as `>=3.8`.

Sources: [pyproject.toml:7,10](), [setup.py:8,22-26,30]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive breakdown of all external dependencies required by KittenTTS and their specific roles in the text-to-speech pipeline. Each dependency is categorized by functional area and mapped to the corresponding system components.

For information about building and packaging these dependencies, see [5.2 Build and Packaging](). For API documentation of how these dependencies are used, see [4. API Reference]().

## Dependency Configuration

KittenTTS uses modern Python packaging standards with dual configuration files for maximum compatibility.

| Configuration File | Purpose | Python Version Support |
|-------------------|---------|----------------------|
| `pyproject.toml` | Modern packaging standard and build metadata | Python 3.8+ |
| `setup.py` | Legacy setuptools configuration for older environments | Python 3.8+ |
| `requirements.txt` | Direct pip installation list | All versions |

Both `pyproject.toml` and `setup.py` maintain identical dependency lists to ensure consistent environments across installation methods.

**Sources:** [pyproject.toml:20-29](), [setup.py:31-40](), [requirements.txt:1-8]()

## Dependency Categories

### Text Processing Dependencies

The text processing pipeline involves converting human-readable text into phonemes. This requires linguistic analysis, number expansion, and phoneme generation.

```mermaid
graph TB
    subgraph "Text Processing Pipeline"
        A["Raw Text Input"]
        B["num2words"]
        C["spacy + misaki[en]"]
        D["espeakng_loader"]
        E["Phonemized Tokens"]
    end
    
    subgraph "KittenTTS Components"
        F["TextCleaner"]
        G["basic_english_tokenize"]
        H["KittenTTS_1_Onnx"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    B -.-> F
    C -.-> F
    D -.-> G
```

**Text Processing Dependencies Mapping**

This diagram shows how text processing dependencies integrate into the KittenTTS pipeline, from raw text input through the `TextCleaner` and `basic_english_tokenize` functions to the final `KittenTTS_1_Onnx` inference engine.

**Sources:** [pyproject.toml:21-24](), [requirements.txt:1-4](), [setup.py:32-35]()

### Model Inference and Audio Dependencies

These dependencies handle the heavy lifting of neural network execution, data structures for audio tensors, and file persistence.

```mermaid
graph TB
    subgraph "Inference Engine"
        A["onnxruntime"]
        B["numpy"]
    end
    
    subgraph "Audio Processing"
        C["soundfile"]
        D["numpy"]
    end
    
    subgraph "Model Management"
        E["huggingface_hub"]
    end
    
    subgraph "Core Components"
        F["KittenTTS_1_Onnx"]
        G["download_from_huggingface"]
        H["get_model"]
    end
    
    A --> F
    B --> F
    B --> C
    C --> F
    E --> G
    G --> H
    H --> F
```

**Core System Dependencies Integration**

This diagram maps infrastructure dependencies to their corresponding KittenTTS components, showing how `onnxruntime` powers the `KittenTTS_1_Onnx` engine while `huggingface_hub` enables the `download_from_huggingface` and `get_model` functions.

**Sources:** [pyproject.toml:25-28](), [requirements.txt:5-8](), [setup.py:36-39]()

## Detailed Dependency Analysis

### Text Processing Stack

| Dependency | Version Constraint | Primary Function | Integration Point |
|-----------|-------------------|------------------|------------------|
| `num2words` | None | Number-to-word expansion (e.g., "42" to "forty-two") | Text normalization preprocessing |
| `spacy` | None | NLP pipeline framework | Token analysis and text processing |
| `misaki[en]` | `>=0.9.4` | G2P (Grapheme-to-Phoneme) and English language models | Language-specific text processing |
| `espeakng_loader` | None | eSpeak-NG phoneme engine loader | Phonemization backend for `misaki` |

The text processing stack transforms natural language input into phonemic representations that the neural model can process. The `misaki[en]` package provides the English language model for `spacy`, enabling sophisticated natural language understanding.

**Sources:** [pyproject.toml:21-24](), [requirements.txt:1-4](), [setup.py:32-35]()

### Core Infrastructure Dependencies

| Dependency | Version Constraint | Primary Function | Integration Point |
|-----------|-------------------|------------------|------------------|
| `onnxruntime` | None | ONNX model inference engine | Neural network execution in `KittenTTS_1_Onnx` |
| `numpy` | None | Numerical computing arrays | Audio data manipulation and model I/O tensors |
| `soundfile` | None | Audio file I/O operations | Audio format handling and `.wav` export |
| `huggingface_hub` | None | Model repository access | `download_from_huggingface` and local caching |

The infrastructure dependencies provide the foundational capabilities for model execution, audio processing, and model management.

**Sources:** [pyproject.toml:25-28](), [requirements.txt:5-8](), [setup.py:36-39]()

## Dependency Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant KittenTTS
    participant HF as "huggingface_hub"
    participant ONNX as "onnxruntime"
    participant Spacy as "spacy + misaki"
    participant Espeak as "espeakng_loader"
    participant NumPy as "numpy"
    participant SF as "soundfile"
    
    User->>KittenTTS: Initialize model (model_name)
    KittenTTS->>HF: download_from_huggingface()
    HF-->>KittenTTS: Model artifacts (.onnx, config.json)
    KittenTTS->>ONNX: Create InferenceSession
    
    User->>KittenTTS: generate(text)
    KittenTTS->>Spacy: Process text via TextPreprocessor
    Spacy-->>KittenTTS: Normalized text
    KittenTTS->>Espeak: Phonemize text via EspeakBackend
    Espeak-->>KittenTTS: Phoneme sequence
    KittenTTS->>NumPy: Convert tokens to ndarray
    KittenTTS->>ONNX: Run inference (generate_single_chunk)
    ONNX-->>KittenTTS: Raw audio array (float32)
    KittenTTS->>SF: Process audio output (generate_to_file)
    SF-->>User: Final audio (.wav)
```

**Runtime Dependency Interaction**

This sequence diagram illustrates how external dependencies are orchestrated during typical KittenTTS operations, from model initialization through speech generation.

**Sources:** [pyproject.toml:20-29](), [requirements.txt:1-8](), [setup.py:31-40]()

## Version Management

### Python Version Requirements

KittenTTS requires Python 3.8 or higher. This is explicitly defined in both the modern `pyproject.toml` and the legacy `setup.py` to ensure consistent environment validation.

**Sources:** [pyproject.toml:10](), [setup.py:30]()

### Dependency Versioning Strategy

Most dependencies use unpinned versions for maximum flexibility, with one notable exception:

- **`misaki[en]`**: Minimum version `0.9.4` is required to ensure compatibility with specific English language model features and G2P accuracy.

This approach allows users to benefit from security updates and performance improvements in dependency packages while maintaining stability for critical components.

**Sources:** [pyproject.toml:24](), [requirements.txt:4](), [setup.py:35]()

## Build System Dependencies

The build system itself requires additional dependencies for packaging and distribution:

| Build Dependency | Minimum Version | Purpose |
|-----------------|----------------|---------|
| `setuptools` | `>=45` | Package building and distribution (defined as build-backend) |
| `wheel` | None | Support for modern wheel binary distribution format |

These dependencies are managed through the `[build-system]` section in `pyproject.toml` and are only required during the package build phase.

**Sources:** [pyproject.toml:1-3]()

---

# Page: Build and Packaging

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [output.wav](output.wav)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the build system and packaging configuration for KittenTTS. It explains how the project is structured for distribution, including both modern (`pyproject.toml`) and legacy (`setup.py`) packaging approaches, file inclusion rules, and the build process. For information about project dependencies and their specific roles in the TTS pipeline, see [5.1 Dependencies]().

## Packaging Configuration

KittenTTS uses a dual packaging approach to ensure compatibility across different Python environments and toolchains. The project maintains both modern PEP 621 configuration and legacy setuptools configuration.

### Modern Configuration (pyproject.toml)

The primary packaging configuration is defined in `pyproject.toml` [pyproject.toml:1-42]() using modern Python packaging standards:

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| `[build-system]` | Build backend specification | Uses `setuptools.build_meta` with `setuptools>=45` [pyproject.toml:1-3]() |
| `[project]` | Core project metadata | Version `0.8.1`, Python `>=3.8` requirement [pyproject.toml:7-10]() |
| `[project.urls]` | Repository links | GitHub repository, issues, homepage [pyproject.toml:31-34]() |
| `[tool.setuptools.packages.find]` | Package discovery | Includes `kittentts*` packages [pyproject.toml:36-38]() |
| `[tool.setuptools.package-data]` | Data file inclusion | Includes `*.json`, `*.txt`, `*.onnx` files [pyproject.toml:40-42]() |

The project metadata specifies the package as `kittentts` version `0.8.1` with Apache 2.0 licensing [pyproject.toml:6-11](). The classifiers indicate this is a multimedia/AI package focused on speech synthesis [pyproject.toml:16-19]().

### Legacy Configuration (setup.py)

A parallel `setup.py` configuration exists for compatibility with older build tools and environments [setup.py:1-46](). Key attributes of this configuration include:

- Uses `find_packages()` for automatic package discovery [setup.py:15]().
- Specifies explicit Python version support (3.8-3.12) [setup.py:22-26]().
- Includes a "Development Status :: 3 - Alpha" classifier [setup.py:17]().

The `setup()` function reads `README.md` for the `long_description` [setup.py:3-4]() and maintains the same dependency list as the modern configuration [setup.py:31-40]().

**Sources:** [pyproject.toml:1-42](), [setup.py:1-46]()

## File Inclusion and Artifacts

The build system ensures that model weights, configuration files, and documentation are bundled with the source and binary distributions.

### MANIFEST.in Rules
The `MANIFEST.in` file explicitly defines which files are included in the source distribution beyond standard Python modules [MANIFEST.in:1-10]():

- **Documentation/Legal**: `README.md`, `LICENSE` [MANIFEST.in:1-2]().
- **Dependencies**: `requirements.txt` [MANIFEST.in:3]().
- **Recursive Assets**: All `.py`, `.json`, `.txt`, and `.onnx` files within the `kittentts` directory [MANIFEST.in:4-7]().
- **Exclusions**: Prevents inclusion of `__pycache__` and compiled `.pyc`/`.pyo` files [MANIFEST.in:8-9]().

### Sample Artifacts
The repository includes an `output.wav` file [output.wav:1](), which serves as a sample artifact of the TTS engine's output. While not part of the installed package data, it provides a reference for the audio quality and format (RIFF/WAVE) generated by the system.

**Sources:** [MANIFEST.in:1-10](), [output.wav:1]()

## Build System Flow

The build system supports multiple entry points and packaging formats to accommodate different installation methods.

### Packaging Build System Architecture

```mermaid
flowchart TD
    subgraph "Configuration_Files"
        A["pyproject.toml"]
        B["setup.py"]
        C["MANIFEST.in"]
    end
    
    subgraph "Build_Backend"
        D["setuptools.build_meta"]
        E["find_packages()"]
    end
    
    subgraph "Build_Process"
        F["Metadata_Extraction"]
        G["Dependency_Resolution"]
        H["Asset_Bundling"]
    end
    
    A -- "build-system" --> D
    B -- "setup()" --> E
    C -- "recursive-include" --> H
    
    D --> F
    D --> G
    D --> H
    
    F --> I["Source_Dist (.tar.gz)"]
    G --> J["Wheel_Dist (.whl)"]
    H --> I
    H --> J
```

### Build Process Components

```mermaid
graph LR
    subgraph "Input_Entities"
        K["kittentts/*.py"]
        L["kittentts/*.onnx"]
        M["kittentts/*.json"]
    end
    
    subgraph "Packaging_Tools"
        N["pip_install"]
        O["python_-m_build"]
    end
    
    subgraph "Output_Space"
        P["Site-Packages"]
        Q["PyPI_Distribution"]
    end
    
    K --> O
    L --> O
    M --> O
    
    O --> Q
    N --> P
    Q --> N
```

The build system operates through several coordinated components:

1. **Configuration parsing**: Both `pyproject.toml` and `setup.py` define the same project metadata (name, version, authors).
2. **Package discovery**: Automatically finds the `kittentts` package and subpackages using `find_packages()` [setup.py:15]() or `setuptools.packages.find` [pyproject.toml:36-38]().
3. **File collection**: `MANIFEST.in` rules and `package-data` configuration [pyproject.toml:40-42]() determine which non-Python files (ONNX models, JSON configs) are included.
4. **Metadata generation**: `README.md` content is extracted to provide the package description [setup.py:3-4](), [pyproject.toml:9]().

**Sources:** [pyproject.toml:1-42](), [setup.py:1-46](), [MANIFEST.in:1-10]()

## Distribution Configuration

The project is configured for distribution through standard Python package repositories with comprehensive metadata and dependency specification.

### Package Metadata Comparison

| Metadata Field | pyproject.toml Value | setup.py Value |
|----------------|---------------------|----------------|
| Package name | `kittentts` [pyproject.toml:6]() | `kittentts` [setup.py:7]() |
| Version | `0.8.1` [pyproject.toml:7]() | `0.8.1` [setup.py:8]() |
| Description | Ultra-lightweight text-to-speech... | Same [setup.py:11]() |
| Python requirement | `>=3.8` [pyproject.toml:10]() | `>=3.8` [setup.py:30]() |
| License | Apache 2.0 [pyproject.toml:11]() | MIT (Classifier discrepancy) [setup.py:19]() |

### Dependency Management Integration

Both configuration files maintain identical dependency lists [pyproject.toml:20-29](), [setup.py:31-40]() ensuring consistent installation. The core dependencies required for the build to function include:

- **Audio/Math**: `numpy`, `soundfile` [pyproject.toml:26-27]().
- **Inference**: `onnxruntime` [pyproject.toml:25]().
- **NLP/Text**: `spacy`, `num2words`, `misaki[en]>=0.9.4`, `espeakng_loader` [pyproject.toml:21-24]().
- **Model Hosting**: `huggingface_hub` [pyproject.toml:28]().

This dual configuration approach ensures the package can be built and installed across different Python environments while maintaining consistency in dependencies and metadata.

**Sources:** [pyproject.toml:5-34](), [setup.py:6-45](), [MANIFEST.in:1-10]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides information about the KittenTTS project license, contribution guidelines, and technical conventions for developers who want to contribute to or extend the project.

## License Information

KittenTTS is released under the **Apache License 2.0** [LICENSE:1-2](). This license provides broad permissions for use, modification, and distribution of the software while protecting the contributors.

### Apache 2.0 License

The project uses the Apache License 2.0, which grants users the following key permissions and imposes specific obligations:

| Permission | Description |
|------------|-------------|
| **Commercial Use** | Use the software for commercial purposes [LICENSE:29]() |
| **Modification** | Modify the source code [LICENSE:29]() |
| **Distribution** | Distribute original or modified versions [LICENSE:29]() |
| **Patent Use** | Use any patent claims contributed by the authors [LICENSE:31]() |
| **Private Use** | Use the software privately [LICENSE:29]() |

**Key Obligations:**
- **License Inclusion**: You must give recipients a copy of the license [LICENSE:34]().
- **Notice of Changes**: Modified files must carry prominent notices stating that you changed the files [LICENSE:35]().
- **Retention of Notices**: You must retain all copyright, patent, trademark, and attribution notices from the source form [LICENSE:35]().

**Project License Implementation**
```mermaid
graph TD
    subgraph "Legal Framework"
        A["LICENSE File"]
        B["Apache 2.0 Terms"]
        C["Definitions (Section 1)"]
    end
    
    subgraph "Grant of Rights"
        D["Copyright License (Section 2)"]
        E["Patent License (Section 3)"]
    end
    
    subgraph "Compliance Requirements"
        F["Redistribution (Section 4)"]
        G["Notice Retention"]
        H["Change Tracking"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    F --> G
    F --> H
```

Sources: [LICENSE:1-41]()

## Contributing Guidelines

### Licensing for Contributions

All contributions submitted to KittenTTS are governed by the Apache License 2.0 terms. As per [LICENSE:37-38](), any contribution intentionally submitted for inclusion in the work by you to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions, unless explicitly stated otherwise.

### Source Control Conventions (`.gitignore`)

The project maintains a strict `.gitignore` policy to ensure the repository remains clean of build artifacts, environment-specific files, and temporary data.

| Category | Patterns Ignored |
|----------|------------------|
| **Python Artifacts** | `__pycache__/`, `*.py[codz]`, `*$py.class` [.gitignore:30-32]() |
| **Packaging** | `build/`, `dist/`, `*.egg-info/`, `MANIFEST` [.gitignore:39-55]() |
| **Environments** | `.env`, `.venv`, `venv/`, `env/` [.gitignore:179-183]() |
| **Testing** | `.coverage`, `.pytest_cache/`, `htmlcov/` [.gitignore:68-79]() |
| **Type Checking** | `.mypy_cache/`, `.pytype/`, `.ruff_cache/` [.gitignore:199-233]() |

### Applying the License to New Files

When contributing new source files, it is recommended to include a standard Apache 2.0 boilerplate at the top of the file to clarify the licensing terms for that specific component.

**Contribution and File Lifecycle**
```mermaid
graph LR
    subgraph "Development Space"
        A["Local Source Code"]
        B[".gitignore Filters"]
        C["Cleaned Source"]
    end

    subgraph "Submission Space"
        D["Pull Request"]
        E["Apache 2.0 Clause (Section 5)"]
        F["Upstream Main"]
    end

    A -- "git add" --> B
    B -- "Filtered Files" --> C
    C -- "Submit" --> D
    D -- "License Agreement" --> E
    E -- "Merge" --> F
    
    style B stroke-dasharray: 5 5
```

Sources: [.gitignore:1-244](), [LICENSE:37-38]()

## Development Standards

### Code Organization

Contributors should adhere to the established package structure:
- **Core Logic**: Main logic resides in `kittentts/`.
- **Inference Engine**: ONNX-related logic belongs in `KittenTTS_1_Onnx`.
- **Resource Management**: Model downloading and caching logic should remain in `get_model.py`.

### Technical Constraints

Given the ultra-lightweight design goals of KittenTTS:
1. **Dependency Minimization**: Avoid adding heavy dependencies. Refer to the existing stack (NumPy, ONNX Runtime, SoundFile).
2. **Resource Efficiency**: Ensure that new features do not significantly increase the 15M parameter footprint or the memory usage of the `KittenTTS` class.
3. **Cross-Platform Compatibility**: Ensure code remains compatible with the broad ignore list in `.gitignore`, avoiding platform-specific pathing or binaries that would violate the "work everywhere" philosophy.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        K["class KittenTTS"]
        O["class KittenTTS_1_Onnx"]
        G["function get_model"]
        D["function download_from_huggingface"]
    end

    subgraph "System Responsibilities"
        P["Public API"]
        I["Inference Logic"]
        M["Model Acquisition"]
    end

    K --- P
    O --- I
    G --- M
    D --- M
```

Sources: [.gitignore:1-244](), [LICENSE:1-41]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kittentts/get_model.py](kittentts/get_model.py)
- [kittentts/onnx_model.py](kittentts/onnx_model.py)
- [kittentts/preprocess.py](kittentts/preprocess.py)
- [pyproject.toml](pyproject.toml)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the KittenTTS codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level TTS concepts and their specific implementations in the code.

## Core System Terms

### ONNX (Open Neural Network Exchange)
The format used for model distribution and inference. KittenTTS avoids heavy deep-learning frameworks (like PyTorch or TensorFlow) in production, instead utilizing `onnxruntime` for high-performance CPU execution.
*   **Implementation**: Models are loaded into an `ort.InferenceSession` within the `KittenTTS_1_Onnx` class [kittentts/onnx_model.py:90-90]().
*   **Model Types**: The system supports two versioning schemas, `ONNX1` and `ONNX2`, defined in the model's `config.json` [kittentts/get_model.py:79-80]().

### Voice Embedding (Style Vector)
A numerical representation of a specific speaker's vocal characteristics. Instead of having separate models for each voice, KittenTTS uses a single multi-speaker model and passes a "style" vector as an input.
*   **Data Source**: Extracted from a `.npz` file (usually `voices.npz`) [kittentts/onnx_model.py:89-89]().
*   **Logic**: The vector is retrieved by index based on the length of the input text to provide slight variations, or "styles" [kittentts/onnx_model.py:133-134]().

### Phonemization
The process of converting raw text (graphemes) into phonetic representations (phonemes) that describe how words are pronounced.
*   **Backend**: Uses `phonemizer.backend.EspeakBackend` with `en-us` language settings [kittentts/onnx_model.py:92-94]().
*   **Integration**: Managed via the `misaki` and `espeakng_loader` libraries [pyproject.toml:23-24]().

### Text Normalization (Cleaning)
The transformation of non-standard words (numbers, currencies, abbreviations) into spoken English words.
*   **Class**: `TextPreprocessor` [kittentts/preprocess.py:228-228]().
*   **Functions**: Includes `number_to_words` [kittentts/preprocess.py:63-63](), `float_to_words` [kittentts/preprocess.py:101-101](), and regex-based expansion for currencies and units [kittentts/preprocess.py:147-197]().

---

## Technical Concepts & Code Entities

### Natural Language to Code Entity Mapping
The following diagram illustrates how high-level TTS requirements map to specific classes and files within the KittenTTS repository.

**Diagram: Requirement to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Convert $100 to words'"]
        B["'Turn text into sounds'"]
        C["'Change the speaker'"]
        D["'Run on CPU'"]
    end

    subgraph "Code Entity Space"
        A --> E["TextPreprocessor [preprocess.py]"]
        B --> F["EspeakBackend [onnx_model.py]"]
        C --> G["voices.npz [Asset]"]
        D --> H["InferenceSession [onnxruntime]"]
        
        E --> I["KittenTTS.generate()"]
        F --> I
        G --> I
        H --> J["KittenTTS_1_Onnx.session"]
    end
```
**Sources**: [kittentts/preprocess.py:228-228](), [kittentts/onnx_model.py:80-106](), [kittentts/get_model.py:7-24]().

### Data Flow Glossary

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Chunking** | Splitting long text into smaller segments (max 400 chars) to prevent memory issues and improve prosody. | `chunk_text` [kittentts/onnx_model.py:24-52]() |
| **Speed Priors** | Pre-defined multipliers for specific voices to normalize their natural speaking rate. | `self.speed_priors` [kittentts/onnx_model.py:116-117]() |
| **Audio Trimming** | Removing the trailing 5000 samples from the model output to eliminate artifacts/silence. | `audio = outputs[0][..., :-5000]` [kittentts/onnx_model.py:166-166]() |
| **Tokenization** | Converting phoneme characters into integer IDs for the neural network. | `TextCleaner` [kittentts/onnx_model.py:55-78]() |

**Diagram: Inference Data Flow**
```mermaid
graph LR
    Input["Raw Text"] --> Clean["TextPreprocessor"]
    Clean --> Chunk["chunk_text()"]
    Chunk --> Phoneme["EspeakBackend"]
    Phoneme --> Tokens["TextCleaner"]
    
    subgraph "Inference Engine"
        Tokens --> ONNX["KittenTTS_1_Onnx.session.run"]
        Style["voices.npz"] --> ONNX
        Speed["speed_priors"] --> ONNX
    end
    
    ONNX --> Trim["Trim 5000 samples"]
    Trim --> Output["NumPy Audio Array"]
```
**Sources**: [kittentts/onnx_model.py:142-148](), [kittentts/onnx_model.py:108-140](), [kittentts/onnx_model.py:163-168]().

---

## Domain Jargon

*   **15M / 40M / 80M**: Refers to the number of trainable parameters in the model. Smaller models (15M) are faster and have smaller disk footprints (approx. 25MB), while larger models (80M) offer higher prosody quality [README.md:46-51]().
*   **int8 Quantization**: A technique where model weights are converted from 32-bit floating point to 8-bit integers. This reduces model size by ~70% and speeds up CPU inference [README.md:37-37](), [README.md:51-51]().
*   **Sample Rate**: The frequency of audio samples. KittenTTS standardizes on **24,000 Hz (24 kHz)** for all outputs [README.md:42-42](), [kittentts/get_model.py:40-40]().
*   **Hugging Face Repo ID**: The unique identifier used to download models from the cloud (e.g., `KittenML/kitten-tts-nano-0.8`) [kittentts/get_model.py:10-22]().

**Sources**: [README.md:14-17](), [README.md:37-43](), [kittentts/get_model.py:10-24](), [kittentts/onnx_model.py:171-181]().