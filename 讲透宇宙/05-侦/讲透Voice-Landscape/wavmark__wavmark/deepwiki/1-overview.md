<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/wavmark/__init__.py](src/wavmark/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to WavMark, an AI-based audio watermarking system implemented in Python. It covers the system's core purpose, key features, architectural components, and main API functions. For installation instructions, see [Installation](#2.1). For detailed API documentation, see [API Reference](#3). For in-depth architecture details, see [Core Architecture](#4).

## What is WavMark

WavMark is a neural network-based audio watermarking system that embeds invisible watermarks into audio signals using deep learning techniques. The system can encode 16-bit custom payloads into audio while maintaining high perceptual quality and robustness against common audio processing attacks.

The system uses an invertible neural network architecture that processes audio in the frequency domain via Short-Time Fourier Transform (STFT). Each watermark consists of 32 bits total: a 16-bit fixed pattern for detection and a 16-bit user-defined payload.

**Sources:** [README.md:1-58](), [src/wavmark/__init__.py:23-34]()

## Key Features and Capabilities

| Feature | Specification | Description |
|---------|--------------|-------------|
| **Robustness** | 29x traditional methods | Resistant to 10 attack types including Gaussian noise, MP3 compression, low-pass filtering, speed variation |
| **Imperceptibility** | >38dB SNR, 4.3 PESQ | Watermarks are inaudible to humans |
| **Capacity** | 16 bits per second | Custom payload embedded with 16-bit fixed pattern |
| **Detection Accuracy** | 1/(2^16) false positive rate | Pattern-based detection with 0.000015 probability of false detection |
| **Platform** | PyTorch-based | Full Python implementation for easy extension |

**Sources:** [README.md:4-6](), [README.md:53-58]()

## System Architecture Overview

The following diagram shows the high-level architecture mapping system components to their corresponding code entities:

```mermaid
graph TB
    subgraph "Public API Layer"
        load_model["load_model()"]
        encode_watermark["encode_watermark()"]  
        decode_watermark["decode_watermark()"]
    end
    
    subgraph "Core Model Layer"
        my_model_Model["my_model.Model"]
        hf_hub_download["hf_hub_download()"]
        checkpoint["Model Checkpoint"]
    end
    
    subgraph "Processing Utilities"
        wm_add_util["wm_add_util"]
        wm_decode_util["wm_decode_util"] 
        file_reader["file_reader"]
        metric_util["metric_util"]
    end
    
    subgraph "Neural Network Core"
        STFT_ISTFT["STFT/ISTFT Pipeline"]
        Hinet["Hinet Invertible Network"]
        fix_pattern["fix_pattern[0:16]"]
    end
    
    load_model --> hf_hub_download
    load_model --> my_model_Model
    hf_hub_download --> checkpoint
    checkpoint --> my_model_Model
    
    encode_watermark --> wm_add_util
    encode_watermark --> fix_pattern
    encode_watermark --> metric_util
    wm_add_util --> my_model_Model
    
    decode_watermark --> wm_decode_util
    decode_watermark --> fix_pattern
    wm_decode_util --> my_model_Model
    
    my_model_Model --> STFT_ISTFT
    my_model_Model --> Hinet
```

**Sources:** [src/wavmark/__init__.py:1-53](), [README.md:52-58]()

## Main API Functions

WavMark provides three primary functions that constitute the complete workflow:

```mermaid
flowchart LR
    subgraph "Audio Input"
        audio_file["Audio File (16kHz mono)"]
        payload_bits["16-bit Payload"]
    end
    
    subgraph "WavMark API"
        load_model_func["load_model(path='default')"]
        encode_func["encode_watermark(model, signal, payload)"]
        decode_func["decode_watermark(model, signal)"]
    end
    
    subgraph "Internal Processing"
        fix_pattern_concat["fix_pattern + payload = 32-bit watermark"]
        add_watermark["wm_add_util.add_watermark()"]
        extract_watermark["wm_decode_util.extract_watermark_v3_batch()"]
    end
    
    subgraph "Output"
        watermarked_audio["Watermarked Audio + SNR Info"]
        extracted_payload["Extracted 16-bit Payload"]
    end
    
    load_model_func --> encode_func
    load_model_func --> decode_func
    
    audio_file --> encode_func
    payload_bits --> encode_func
    encode_func --> fix_pattern_concat
    fix_pattern_concat --> add_watermark
    add_watermark --> watermarked_audio
    
    watermarked_audio --> decode_func
    decode_func --> extract_watermark
    extract_watermark --> extracted_payload
```

**Sources:** [src/wavmark/__init__.py:8-52](), [README.md:14-48]()

## Core Components Overview

WavMark consists of several key modules organized in a layered architecture:

### Model Layer
- `my_model.Model`: Main neural network class implementing STFT/ISTFT pipeline with invertible network
- `hf_hub_download()`: Automatic model downloading from Hugging Face Hub
- Default model: `step59000_snr39.99_pesq4.35_BERP_none0.30_mean1.81_std1.81.model.pkl`

### Utility Layer  
- `wm_add_util`: Watermark embedding logic with SNR control (20-38dB range)
- `wm_decode_util`: Watermark extraction using sliding window detection and batch processing
- `file_reader`: Audio file I/O with format conversion to 16kHz mono
- `metric_util`: Quality assessment including SNR calculation

### Configuration
- Fixed pattern: `wm_add_util.fix_pattern[0:16]` for watermark detection
- Model parameters: 16kHz sample rate, 32-bit capacity, 1000-point FFT, 400-sample hop length

**Sources:** [src/wavmark/__init__.py:1-2](), [src/wavmark/__init__.py:10-19](), [src/wavmark/__init__.py:26-46]()

## Usage Pattern

The typical WavMark workflow follows this sequence:

1. **Model Loading**: `load_model()` downloads and initializes the pre-trained neural network
2. **Payload Preparation**: User creates 16-bit numpy array for custom data
3. **Watermark Encoding**: `encode_watermark()` combines payload with fixed pattern and embeds into audio
4. **Quality Verification**: System reports SNR and other metrics
5. **Watermark Decoding**: `decode_watermark()` extracts and validates watermark from audio
6. **Accuracy Assessment**: Bit Error Rate (BER) calculation for quality control

The system supports both high-level API usage for simple applications and low-level PyTorch model access for advanced customization scenarios.

**Sources:** [README.md:14-48](), [README.md:62-92]()

---

