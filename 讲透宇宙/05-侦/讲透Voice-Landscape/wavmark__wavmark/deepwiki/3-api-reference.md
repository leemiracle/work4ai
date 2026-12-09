<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 3 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/__init__.py](src/wavmark/__init__.py)
- [src/wavmark/models/my_model.py](src/wavmark/models/my_model.py)

</details>



This document provides comprehensive documentation for the WavMark public API. It covers the high-level convenience functions for common watermarking tasks as well as the low-level model interface for advanced use cases.

For installation and basic usage examples, see [Getting Started](#2). For detailed architectural information about the underlying neural network components, see [Core Architecture](#4).

## API Overview

WavMark provides two levels of API access:

1. **High-level API** - Simple functions for loading models and performing watermark operations
2. **Low-level Model Interface** - Direct access to the neural network model for advanced users

The high-level API handles preprocessing, quality control, and error management automatically, while the low-level interface provides direct access to the neural network operations.

## API Architecture

```mermaid
graph TB
    subgraph "High-Level API"
        LOAD["load_model()"]
        ENCODE["encode_watermark()"]
        DECODE["decode_watermark()"]
    end
    
    subgraph "Low-Level Model Interface"
        MODEL["Model"]
        MODEL_ENCODE["Model.encode()"]
        MODEL_DECODE["Model.decode()"]
        STFT_METHODS["Model.stft()/istft()"]
    end
    
    subgraph "Utility Modules"
        WM_ADD["wm_add_util"]
        WM_DECODE["wm_decode_util"]
        FILE_READER["file_reader"]
        METRICS["metric_util"]
    end
    
    subgraph "External Dependencies"
        HF_HUB["huggingface_hub"]
        TORCH["torch"]
        NUMPY["numpy"]
    end
    
    LOAD --> HF_HUB
    LOAD --> MODEL
    ENCODE --> WM_ADD
    ENCODE --> METRICS
    DECODE --> WM_DECODE
    
    WM_ADD --> MODEL_ENCODE
    WM_DECODE --> MODEL_DECODE
    
    MODEL --> MODEL_ENCODE
    MODEL --> MODEL_DECODE
    MODEL --> STFT_METHODS
    
    MODEL_ENCODE --> TORCH
    MODEL_DECODE --> TORCH
```

Sources: [src/wavmark/__init__.py:1-53](), [src/wavmark/models/my_model.py:8-58]()

## Function Categories

### Model Management

| Function | Purpose | Details Page |
|----------|---------|--------------|
| `load_model()` | Load pre-trained watermarking model | [Main Functions](#3.1) |

### Watermark Operations

| Function | Purpose | Details Page |
|----------|---------|--------------|
| `encode_watermark()` | Embed watermark into audio signal | [Main Functions](#3.1) |
| `decode_watermark()` | Extract watermark from audio signal | [Main Functions](#3.1) |

### Low-Level Model Interface

| Method | Purpose | Details Page |
|--------|---------|--------------|
| `Model.encode()` | Direct neural network encoding | [Model Interface](#3.2) |
| `Model.decode()` | Direct neural network decoding | [Model Interface](#3.2) |
| `Model.stft()` | Short-time Fourier transform | [Model Interface](#3.2) |
| `Model.istft()` | Inverse short-time Fourier transform | [Model Interface](#3.2) |

## API Call Flow

```mermaid
sequenceDiagram
    participant User
    participant "load_model" as LM
    participant "encode_watermark" as EW
    participant "decode_watermark" as DW
    participant "Model" as M
    participant "wm_add_util" as WAU
    participant "wm_decode_util" as WDU
    
    User->>LM: "load_model('default')"
    LM->>M: "Model(16000, num_bit=32, ...)"
    M-->>LM: model instance
    LM-->>User: loaded model
    
    User->>EW: "encode_watermark(model, signal, payload)"
    EW->>WAU: "add_watermark(watermark, signal, ...)"
    WAU->>M: "model.encode(signal, message)"
    M-->>WAU: watermarked signal
    WAU-->>EW: signal + info
    EW-->>User: watermarked audio + metrics
    
    User->>DW: "decode_watermark(model, signal)"
    DW->>WDU: "extract_watermark_v3_batch(...)"
    WDU->>M: "model.decode(signal_batch)"
    M-->>WDU: decoded bits
    WDU-->>DW: payload + info
    DW-->>User: extracted payload + metrics
```

Sources: [src/wavmark/__init__.py:8-53](), [src/wavmark/models/my_model.py:32-50]()

## Data Types and Conventions

### Audio Data
- **Format**: NumPy arrays with float32 values
- **Sample Rate**: 16 kHz (automatically resampled)
- **Channels**: Mono (automatically converted)
- **Range**: Normalized to [-1, 1]

### Watermark Data
- **Payload**: NumPy array of binary values (0 or 1)
- **Pattern**: Fixed 16-bit identification pattern
- **Total Length**: 32 bits (16-bit pattern + 16-bit payload)

### Return Values
All high-level functions return tuples containing:
1. **Primary Result**: The processed audio or extracted payload
2. **Info Dictionary**: Metrics and metadata about the operation

## Parameter Conventions

### Quality Control Parameters
- `min_snr`: Minimum signal-to-noise ratio (default: 20 dB)
- `max_snr`: Maximum signal-to-noise ratio (default: 38 dB)
- `pattern_bit_length`: Length of fixed pattern (default: 16 bits)

### Performance Parameters
- `decode_batch_size`: Batch size for decoding operations (default: 10)
- `show_progress`: Display progress bars for long operations (default: False)

### Device Handling
All functions automatically detect the device (CPU/GPU) from the loaded model and process data accordingly. No manual device management is required.

Sources: [src/wavmark/__init__.py:23-52]()

## Error Handling

The API uses the following error handling patterns:

- **Invalid Audio**: Automatic format conversion and validation
- **Missing Watermarks**: Returns `None` with diagnostic information
- **Model Loading Errors**: Propagates PyTorch loading exceptions
- **Parameter Validation**: Assertions for critical parameters like watermark length

For detailed information about specific functions and their parameters, see [Main Functions](#3.1) and [Model Interface](#3.2).

---

