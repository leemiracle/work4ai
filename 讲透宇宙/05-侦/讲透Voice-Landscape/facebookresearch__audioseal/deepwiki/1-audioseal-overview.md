<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audioseal · page 1 AudioSeal Overview · fetched 2026-12-09 -->

# AudioSeal Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/audioseal/__init__.py](src/audioseal/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the AudioSeal system, covering its purpose as an audio watermarking solution, core architecture, and key components. AudioSeal is a PyTorch-based system for proactive detection of watermarks in AI-generated audio, designed for both research and production applications.

For detailed implementation information about specific components, see [Core Architecture](#2). For practical usage instructions and examples, see [Getting Started Guide](#3). For advanced training and customization topics, see [Advanced Topics](#4).

## What is AudioSeal?

AudioSeal is a **proactive localized watermarking system** for speech audio that jointly trains two neural network components: a **generator** that embeds imperceptible watermarks into audio and a **detector** that identifies watermark fragments in audio files. Unlike traditional watermarking approaches, AudioSeal provides localized watermarking at the sample level (1/16,000 of a second), enabling precise detection of watermarked segments even in edited or concatenated audio.

The system supports embedding optional 16-bit secret messages within watermarks, allowing for model version identification or other metadata encoding (up to 65,536 possible choices). Detection is designed to be extremely fast—up to two orders of magnitude faster than existing models—making it suitable for large-scale and real-time applications.

Sources: [README.md:1-38](), [src/audioseal/__init__.py:7-14]()

## Core System Architecture

AudioSeal follows a modular architecture centered around a unified API that orchestrates watermark generation and detection operations:

```mermaid
graph TB
    subgraph "AudioSeal API Layer"
        AudioSeal["AudioSeal<br/>(loader.py)"]
    end
    
    subgraph "Core Processing Components"
        AudioSealWM["AudioSealWM<br/>Watermark Generator"]
        AudioSealDetector["AudioSealDetector<br/>Watermark Detector"] 
        MsgProcessor["MsgProcessor<br/>16-bit Message Handler"]
    end
    
    subgraph "Model Management"
        loader["Model Loader<br/>(loader.py)"]
        builder["Model Builder<br/>(builder.py)"]
        cards["Model Cards<br/>(*.yaml configs)"]
    end
    
    subgraph "External Resources"
        HuggingFace["HuggingFace Hub<br/>facebook/audioseal"]
        AudioCraft["AudioCraft<br/>SEANet Architecture"]
        PyTorch["PyTorch Framework<br/>≥1.13.0"]
    end
    
    AudioSeal --> AudioSealWM
    AudioSeal --> AudioSealDetector
    AudioSealWM --> MsgProcessor
    
    loader --> AudioSealWM
    loader --> AudioSealDetector
    builder --> AudioSealWM
    builder --> AudioSealDetector
    cards --> loader
    
    HuggingFace --> loader
    AudioCraft --> builder
    PyTorch --> AudioSealWM
    PyTorch --> AudioSealDetector
```

The architecture separates concerns between the user-facing API, core processing logic, and model management infrastructure. The `AudioSeal` class serves as the primary entry point, providing factory methods like `load_generator()` and `load_detector()` to instantiate the appropriate components.

Sources: [README.md:62-71](), [src/audioseal/__init__.py:19-21]()

## Key Components and Code Entities

The following diagram maps the main system components to their corresponding code entities and key methods:

```mermaid
graph TD
    subgraph "Primary API Classes"
        AudioSeal_class["AudioSeal"]
        AudioSealWM_class["AudioSealWM"]
        AudioSealDetector_class["AudioSealDetector"]
        MsgProcessor_class["MsgProcessor"]
    end
    
    subgraph "Key Methods"
        load_generator["load_generator()<br/>Factory Method"]
        load_detector["load_detector()<br/>Factory Method"]
        get_watermark["get_watermark()<br/>Embedding Method"]
        detect_watermark["detect_watermark()<br/>High-level Detection"]
        forward_detector["__call__()<br/>Low-level Detection"]
    end
    
    subgraph "Configuration Files"
        wm_card["audioseal_wm_16bits.yaml<br/>Generator Config"]
        detector_card["audioseal_detector_16bits.yaml<br/>Detector Config"]
    end
    
    subgraph "Model Architecture"
        seanet["SEANet Encoder/Decoder"]
        pytorch_components["torch.nn.Module<br/>Base Components"]
    end
    
    AudioSeal_class --> load_generator
    AudioSeal_class --> load_detector
    load_generator --> AudioSealWM_class
    load_detector --> AudioSealDetector_class
    
    AudioSealWM_class --> get_watermark
    AudioSealWM_class --> MsgProcessor_class
    AudioSealDetector_class --> detect_watermark
    AudioSealDetector_class --> forward_detector
    
    wm_card --> load_generator
    detector_card --> load_detector
    
    seanet --> AudioSealWM_class
    seanet --> AudioSealDetector_class
    pytorch_components --> seanet
```

The system's main interaction points are:
- **`AudioSeal.load_generator("audioseal_wm_16bits")`**: Creates an `AudioSealWM` instance for watermarking
- **`AudioSeal.load_detector("audioseal_detector_16bits")`**: Creates an `AudioSealDetector` instance for detection
- **`model.get_watermark(wav, sr)`**: Generates watermark signals to add to audio
- **`detector.detect_watermark(audio, sr)`**: High-level detection returning probability and message
- **`detector(audio, sr)`**: Low-level detection returning frame-by-frame results

Sources: [README.md:77-119](), [src/audioseal/__init__.py:19-21]()

## Key Features and Capabilities

AudioSeal provides several distinctive capabilities that differentiate it from traditional audio watermarking approaches:

| Feature | Description | Technical Implementation |
|---------|-------------|-------------------------|
| **Localized Detection** | Sample-level watermark detection (1/16,000 second precision) | Frame-by-frame analysis using SEANet architecture |
| **High-Speed Detection** | Up to 2 orders of magnitude faster than existing models | Single-pass detection with optimized neural architecture |
| **Robustness** | Resistant to compression, re-encoding, noise, and other audio edits | Trained with adversarial robustness techniques |
| **Message Embedding** | Optional 16-bit secret message support | Integrated `MsgProcessor` for probabilistic message decoding |
| **Quality Preservation** | Minimal impact on original audio quality | Perceptually-optimized watermark generation |
| **Batch Processing** | Support for batch operations on multiple audio files | Tensor-based processing with flexible batch dimensions |

The system operates on 16kHz audio and expects input tensors of shape `(batch, channels, samples)`. Both watermarking and detection can process batches efficiently, making it suitable for large-scale applications.

Sources: [README.md:33-37](), [README.md:87-118]()

## Usage Overview

AudioSeal follows a straightforward two-step process: watermark embedding followed by detection. The basic workflow involves:

1. **Model Loading**: Use factory methods to load pre-trained models from HuggingFace Hub or local checkpoints
2. **Watermark Generation**: Apply the generator to create watermark signals that can be added to audio
3. **Detection**: Use the detector to identify watermarked content and decode embedded messages

The system supports both high-level convenience methods (`detect_watermark()`) for simple use cases and low-level methods (`__call__()`) for applications requiring frame-by-frame analysis. Optional message embedding allows for metadata storage within watermarks.

Sources: [README.md:73-119]()

## External Dependencies and Integration

AudioSeal integrates with several key external systems and frameworks:

```mermaid
graph LR
    subgraph "Core Dependencies"
        python["Python ≥3.8"]
        pytorch["PyTorch ≥1.13.0"]
        omegaconf["OmegaConf<br/>Configuration"]
        julius["Julius<br/>Audio Processing"]
        numpy["NumPy<br/>Numerical Computing"]
    end
    
    subgraph "Model Infrastructure"
        audiocraft["AudioCraft<br/>SEANet Architecture"]
        huggingface["HuggingFace Hub<br/>Model Distribution"]
    end
    
    subgraph "AudioSeal Core"
        audioseal_api["AudioSeal API"]
    end
    
    python --> audioseal_api
    pytorch --> audioseal_api
    omegaconf --> audioseal_api
    julius --> audioseal_api
    numpy --> audioseal_api
    
    audiocraft --> audioseal_api
    huggingface --> audioseal_api
```

The system is distributed via PyPI (`pip install audioseal`) and can also be installed from source. Model weights are automatically downloaded from the HuggingFace Hub when using the standard model cards, with intelligent caching to avoid repeated downloads.

Sources: [README.md:40-61](), [README.md:64-71]()

---

