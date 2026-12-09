<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audioseal · page 2 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/audioseal/__init__.py](src/audioseal/__init__.py)
- [src/audioseal/models.py](src/audioseal/models.py)

</details>



## Purpose and Scope

This document describes the core architectural components of the AudioSeal system and how they interact to provide audio watermarking capabilities. It covers the main classes, their relationships, and the overall system design patterns that enable watermark generation and detection.

For detailed information about specific model implementations, see [Watermark Generator and Detector Models](#2.1). For information about how models are loaded from various sources, see [Model Loading System](#2.2). For details on model construction and configuration, see [Model Builder and Configuration](#2.3).

## System Overview

AudioSeal implements a neural network-based audio watermarking system built on PyTorch. The architecture follows a modular design with three primary components: watermark generation, watermark detection, and message processing. The system is designed around the SEANet encoder-decoder architecture and supports both watermarking with secret messages and detection of those watermarks.

### High-Level Architecture

```mermaid
graph TB
    subgraph "AudioSeal API Layer"
        AudioSeal["AudioSeal"]
        API_Init["__init__.py"]
    end
    
    subgraph "Core Models"
        AudioSealWM["AudioSealWM<br/>(Watermark Generator)"]
        AudioSealDetector["AudioSealDetector<br/>(Watermark Detector)"]
        MsgProcessor["MsgProcessor<br/>(Message Embedding)"]
    end
    
    subgraph "SEANet Architecture"
        Encoder["SEANetEncoder"]
        Decoder["SEANetDecoder"]
        DetectorEncoder["SEANetEncoderKeepDimension"]
    end
    
    subgraph "Supporting Systems"
        Builder["builder module"]
        Loader["loader module"]
    end
    
    API_Init --> AudioSeal
    API_Init --> AudioSealWM
    API_Init --> AudioSealDetector
    API_Init --> MsgProcessor
    API_Init --> Builder
    
    AudioSeal --> AudioSealWM
    AudioSeal --> AudioSealDetector
    
    AudioSealWM --> Encoder
    AudioSealWM --> Decoder
    AudioSealWM --> MsgProcessor
    
    AudioSealDetector --> DetectorEncoder
    
    Builder --> AudioSealWM
    Builder --> AudioSealDetector
    Loader --> AudioSealWM
    Loader --> AudioSealDetector
```

**Sources:** [src/audioseal/__init__.py:19-21](), [src/audioseal/models.py:60-76](), [src/audioseal/models.py:148-165]()

## Core Components

The AudioSeal system is built around three main model classes that handle different aspects of the watermarking pipeline.

### Component Relationships

```mermaid
classDiagram
    class AudioSealWM {
        +encoder: torch.nn.Module
        +decoder: torch.nn.Module
        +msg_processor: MsgProcessor
        +message: torch.Tensor
        +get_watermark(x, sample_rate, message)
        +forward(x, sample_rate, message, alpha)
    }
    
    class AudioSealDetector {
        +detector: torch.nn.Sequential
        +nbits: int
        +detect_watermark(x, sample_rate, message_threshold)
        +decode_message(result)
        +forward(x, sample_rate)
    }
    
    class MsgProcessor {
        +nbits: int
        +hidden_size: int
        +msg_processor: torch.nn.Embedding
        +forward(hidden, msg)
    }
    
    class SEANetEncoderKeepDimension {
        +output_dim: int
    }
    
    AudioSealWM --> MsgProcessor : uses
    AudioSealDetector --> SEANetEncoderKeepDimension : contains
    AudioSealWM --> "encoder" : torch.nn.Module
    AudioSealWM --> "decoder" : torch.nn.Module
```

**Sources:** [src/audioseal/models.py:25-38](), [src/audioseal/models.py:65-76](), [src/audioseal/models.py:160-165]()

### AudioSealWM (Watermark Generator)

The `AudioSealWM` class is responsible for generating watermarks and embedding them into audio signals. It consists of three main components:

| Component | Type | Purpose |
|-----------|------|---------|
| `encoder` | `torch.nn.Module` | Transforms audio into hidden representation |
| `decoder` | `torch.nn.Module` | Generates watermark signal from hidden representation |
| `msg_processor` | `MsgProcessor` | Embeds secret messages into the hidden representation |

The watermark generation process follows this pipeline:
1. Audio input → `encoder` → hidden representation
2. Hidden representation + secret message → `msg_processor` → modified hidden representation  
3. Modified hidden representation → `decoder` → watermark signal
4. Original audio + watermark signal → watermarked audio

**Sources:** [src/audioseal/models.py:60-76](), [src/audioseal/models.py:86-131]()

### AudioSealDetector (Watermark Detector)

The `AudioSealDetector` class detects watermarks in audio and decodes embedded messages. It uses a sequential architecture combining a SEANet encoder with a classification layer:

- **Detector backbone**: `SEANetEncoderKeepDimension` processes audio frames
- **Classification layer**: `torch.nn.Conv1d` with `2 + nbits` output channels
  - First 2 channels: watermark presence probability (positive/negative)
  - Remaining channels: secret message bit probabilities

The detector outputs frame-by-frame predictions which are aggregated to determine overall watermark presence and decode the secret message.

**Sources:** [src/audioseal/models.py:148-165](), [src/audioseal/models.py:167-192]()

### MsgProcessor (Message Embedding)

The `MsgProcessor` handles embedding secret messages into the watermark. It uses an embedding layer to map binary messages to the hidden representation space:

- **Input**: Binary message of `nbits` bits
- **Processing**: Maps each bit to a learned embedding vector
- **Output**: Additive modification to the hidden representation

The processor creates indices for the embedding layer based on bit positions and values, allowing the model to learn different representations for each bit position and value combination.

**Sources:** [src/audioseal/models.py:25-58]()

## Component Interactions

The core components interact through a well-defined pipeline that supports both watermarking and detection workflows.

### Watermarking Flow

```mermaid
sequenceDiagram
    participant User
    participant AudioSealWM
    participant Encoder
    participant MsgProcessor
    participant Decoder
    
    User->>AudioSealWM: get_watermark(audio, sample_rate, message)
    AudioSealWM->>AudioSealWM: Resample to 16kHz if needed
    AudioSealWM->>Encoder: forward(audio)
    Encoder-->>AudioSealWM: hidden_representation
    
    alt Message Processing Enabled
        AudioSealWM->>MsgProcessor: forward(hidden, message)
        MsgProcessor-->>AudioSealWM: modified_hidden
    end
    
    AudioSealWM->>Decoder: forward(hidden)
    Decoder-->>AudioSealWM: watermark_signal
    AudioSealWM->>AudioSealWM: Resample watermark if needed
    AudioSealWM-->>User: watermark_signal
```

**Sources:** [src/audioseal/models.py:86-131](), [src/audioseal/models.py:40-57]()

### Detection Flow

```mermaid
sequenceDiagram
    participant User
    participant AudioSealDetector
    participant SEANetEncoder
    participant ClassificationLayer
    
    User->>AudioSealDetector: detect_watermark(audio, sample_rate)
    AudioSealDetector->>AudioSealDetector: Resample to 16kHz if needed
    AudioSealDetector->>SEANetEncoder: forward(audio)
    SEANetEncoder-->>AudioSealDetector: encoded_features
    AudioSealDetector->>ClassificationLayer: forward(encoded_features)
    ClassificationLayer-->>AudioSealDetector: detection_logits
    AudioSealDetector->>AudioSealDetector: Apply softmax to detection channels
    AudioSealDetector->>AudioSealDetector: decode_message(message_logits)
    AudioSealDetector-->>User: (detection_probability, decoded_message)
```

**Sources:** [src/audioseal/models.py:167-192](), [src/audioseal/models.py:208-229]()

## Data Flow Architecture

The system processes audio through standardized tensor operations with consistent sample rate handling and batch processing support.

### Audio Processing Pipeline

```mermaid
flowchart TD
    Input["Audio Input<br/>(batch x frames)"]
    SampleRateCheck{"sample_rate == 16000?"}
    Resample1["julius.resample_frac<br/>(to 16kHz)"]
    
    subgraph "Watermarking Path"
        WMEncoder["encoder(audio)"]
        MsgEmbed["msg_processor(hidden, message)"]
        WMDecoder["decoder(hidden)"]
        WMResample["julius.resample_frac<br/>(to target rate)"]
        WMOutput["Watermark Signal"]
    end
    
    subgraph "Detection Path"
        DetEncoder["detector.encoder(audio)"]
        DetClassify["detector.classifier(features)"]
        DetSoftmax["softmax(detection_logits)"]
        DetDecode["decode_message(message_logits)"]
        DetOutput["Detection Result"]
    end
    
    Input --> SampleRateCheck
    SampleRateCheck -->|No| Resample1
    SampleRateCheck -->|Yes| WMEncoder
    Resample1 --> WMEncoder
    
    WMEncoder --> MsgEmbed
    MsgEmbed --> WMDecoder
    WMDecoder --> WMResample
    WMResample --> WMOutput
    
    Input --> DetEncoder
    DetEncoder --> DetClassify
    DetClassify --> DetSoftmax
    DetClassify --> DetDecode
    DetSoftmax --> DetOutput
    DetDecode --> DetOutput
```

**Sources:** [src/audioseal/models.py:102-131](), [src/audioseal/models.py:218-229]()

### Key Design Patterns

The AudioSeal architecture implements several important design patterns:

1. **Unified Sample Rate**: All models operate internally at 16kHz, with automatic resampling using `julius.resample_frac`
2. **Modular Components**: Each major function (encoding, message processing, decoding, detection) is isolated in separate modules
3. **Optional Message Processing**: The `MsgProcessor` can be `None` for watermarking without secret messages
4. **Frame-level Processing**: The detector operates on individual audio frames and aggregates results
5. **Probability-based Outputs**: Both watermark presence and message bits are represented as probabilities

**Sources:** [src/audioseal/models.py:107-108](), [src/audioseal/models.py:223-224](), [src/audioseal/models.py:111-122](), [src/audioseal/models.py:186-192]()

---

