<!-- source: DeepWiki mcp.deepwiki.com · repo KittenML/KittenTTS · page 1 Overview · fetched 2026-11-19 -->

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

