<!-- source: DeepWiki mcp.deepwiki.com · repo wavmark/wavmark · page 4 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wavmark/models/hinet.py](src/wavmark/models/hinet.py)
- [src/wavmark/models/my_model.py](src/wavmark/models/my_model.py)

</details>



This document provides a comprehensive overview of WavMark's neural network architecture and core design principles. It covers the overall system design, data flow patterns, and the key architectural decisions that enable robust audio watermarking through invertible neural networks operating in the frequency domain.

For specific implementation details of individual components, see [Neural Network Model](#4.1), [Invertible Networks](#4.2), and [Network Components](#4.3). For the complete watermarking process workflow, see [Watermarking Process](#5).

## System Overview

WavMark's core architecture is built around a sophisticated neural network pipeline that processes audio in the frequency domain using invertible transformations. The system design enables bidirectional operations where the same network architecture can both embed watermarks into audio and extract them with high fidelity.

## Primary Components

### Model Class Architecture

The central component is the `Model` class in [src/wavmark/models/my_model.py:8-58](), which orchestrates the entire watermarking pipeline:

```mermaid
graph TB
    subgraph "Model Class"
        Model["Model(nn.Module)"]
        stft["stft()"]
        istft["istft()"] 
        encode["encode()"]
        decode["decode()"]
        enc_dec["enc_dec()"]
    end
    
    subgraph "Core Components"
        hinet["Hinet"]
        watermark_fc["watermark_fc(Linear)"]
        watermark_fc_back["watermark_fc_back(Linear)"]
    end
    
    subgraph "Processing Flow"
        signal_in["Audio Signal"] 
        signal_fft["Signal FFT"]
        message_in["Watermark Bits"]
        message_fft["Message FFT"] 
        signal_wmd_fft["Watermarked FFT"]
        signal_out["Watermarked Audio"]
    end
    
    Model --> hinet
    Model --> watermark_fc
    Model --> watermark_fc_back
    
    signal_in --> stft
    stft --> signal_fft
    message_in --> watermark_fc
    watermark_fc --> message_fft
    signal_fft --> enc_dec
    message_fft --> enc_dec
    enc_dec --> signal_wmd_fft
    signal_wmd_fft --> istft
    istft --> signal_out
```

**Sources:** [src/wavmark/models/my_model.py:8-58]()

### Invertible Network Architecture

The `Hinet` class implements the core invertible neural network that enables bidirectional watermark operations:

```mermaid
graph LR
    subgraph "Hinet Architecture"
        input_x1["x1 (cover signal)"]
        input_x2["x2 (secret message)"]
        
        subgraph "INV_blocks"
            inv1["INV_block[0]"]
            inv2["INV_block[1]"]
            dots["..."]
            inv16["INV_block[15]"]
        end
        
        output_x1["x1 (watermarked)"]
        output_x2["x2 (processed)"]
    end
    
    input_x1 --> inv1
    input_x2 --> inv1
    inv1 --> inv2
    inv2 --> dots
    dots --> inv16
    inv16 --> output_x1
    inv16 --> output_x2
    
    subgraph "Reverse Mode"
        rev_note["rev=True: Process blocks in reverse order"]
    end
```

**Sources:** [src/wavmark/models/hinet.py:5-21]()

## Data Flow Architecture

The complete data transformation pipeline follows this pattern:

| Stage | Input | Transformation | Output | Purpose |
|-------|--------|---------------|---------|---------|
| 1. Message Expansion | `num_bit` watermark | `watermark_fc` | `num_point` signal | Convert bits to signal space |
| 2. Time→Frequency | Audio signals | `stft()` | Complex spectrograms | Enable frequency domain processing |
| 3. Neural Processing | Signal + Message FFTs | `Hinet.forward()` | Transformed FFTs | Embed/extract watermark |
| 4. Frequency→Time | Watermarked FFT | `istft()` | Audio signal | Return to time domain |
| 5. Message Recovery | Expanded signal | `watermark_fc_back` | `num_bit` watermark | Extract embedded bits |

```mermaid
flowchart TD
    subgraph "Encoding Pipeline"
        signal["signal"] --> stft1["stft()"]
        message["message"] --> watermark_fc1["watermark_fc"]
        
        stft1 --> signal_fft["signal_fft"]
        watermark_fc1 --> message_expanded["message_expanded"]
        message_expanded --> stft2["stft()"]
        stft2 --> message_fft["message_fft"]
        
        signal_fft --> enc_dec1["enc_dec(rev=False)"]
        message_fft --> enc_dec1
        enc_dec1 --> signal_wmd_fft["signal_wmd_fft"]
        signal_wmd_fft --> istft1["istft()"]
        istft1 --> signal_wmd["watermarked_signal"]
    end
    
    subgraph "Decoding Pipeline"
        signal_input["watermarked_signal"] --> stft3["stft()"]
        stft3 --> signal_fft2["signal_fft"]
        signal_fft2 --> enc_dec2["enc_dec(rev=True)"]
        signal_fft2 --> enc_dec2
        enc_dec2 --> message_restored_fft["message_restored_fft"]
        message_restored_fft --> istft2["istft()"]
        istft2 --> message_restored_expanded["message_restored_expanded"]
        message_restored_expanded --> watermark_fc_back1["watermark_fc_back"]
        watermark_fc_back1 --> message_restored["decoded_message"]
    end
```

**Sources:** [src/wavmark/models/my_model.py:32-50]()

## Key Design Principles

### Frequency Domain Processing

The architecture operates primarily in the frequency domain using Short-Time Fourier Transform (STFT) for several critical reasons:

- **Perceptual Masking**: Frequency domain enables leveraging human auditory masking properties
- **Robustness**: Spectral representations are more resilient to common audio distortions
- **Invertibility**: STFT/ISTFT operations preserve perfect reconstruction when properly windowed

The STFT parameters are configurable through the model initialization:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `n_fft` | 1000 | FFT window size |
| `hop_length` | 400 | Frame advance in samples |
| Window | Hann | Reduces spectral leakage |

**Sources:** [src/wavmark/models/my_model.py:17-30]()

### Invertible Neural Networks

The core watermarking operations are implemented using invertible neural networks (`Hinet`) that satisfy these properties:

- **Bijective Mapping**: Each forward operation has a unique inverse
- **Information Preservation**: No information is lost during transformation
- **Shared Parameters**: Same network weights used for both encoding and decoding

The invertible design is crucial because it enables:
1. Efficient parameter usage (single model for both operations)
2. Theoretical guarantees about information preservation
3. Consistent quality between encoding and decoding operations

**Sources:** [src/wavmark/models/hinet.py:11-20]()

### Modular Architecture

The system follows a clean separation of concerns:

```mermaid
graph TB
    subgraph "Architecture Layers"
        api_layer["API Layer"]
        model_layer["Model Layer"] 
        network_layer["Network Layer"]
        component_layer["Component Layer"]
    end
    
    subgraph "Responsibilities"
        api_resp["User Interface<br/>Model Loading<br/>High-level Operations"]
        model_resp["Signal Processing<br/>STFT/ISTFT<br/>Coordinate Pipeline"]
        network_resp["Invertible Transformations<br/>Feature Learning<br/>Watermark Embedding"]
        component_resp["Basic Building Blocks<br/>Layer Implementations<br/>Utility Functions"]
    end
    
    api_layer --> api_resp
    model_layer --> model_resp
    network_layer --> network_resp
    component_layer --> component_resp
    
    api_layer --> model_layer
    model_layer --> network_layer
    network_layer --> component_layer
```

**Sources:** [src/wavmark/models/my_model.py:8-16](), [src/wavmark/models/hinet.py:5-9]()

This modular design enables independent development, testing, and optimization of each component while maintaining clear interfaces between layers.

---

