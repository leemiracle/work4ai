# Page: AudioSeal Overview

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

# Page: Core Architecture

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

# Page: Watermark Generator and Detector Models

# Watermark Generator and Detector Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/audioseal/models.py](src/audioseal/models.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This document provides a detailed technical overview of the core AudioSeal model components: the watermark generator (`AudioSealWM`) and watermark detector (`AudioSealDetector`) classes. These classes implement the neural network architectures responsible for embedding and detecting watermarks in audio signals. For information about how these models are loaded and configured, see [Model Loading System](#2.2). For details about the underlying SEANet architecture, see [Internal Architecture Details](#4.3).

## Model Architecture Overview

AudioSeal's core functionality is implemented through two primary neural network models that work in tandem to provide audio watermarking capabilities.

**AudioSeal Model Architecture**
```mermaid
graph TD
    subgraph "AudioSealWM - Watermark Generator"
        WM_INPUT["Audio Input<br/>(batch x frames)"] --> WM_ENC["encoder<br/>(SEANet Encoder)"]
        WM_ENC --> WM_HIDDEN["Hidden Representation<br/>(batch x hidden x frames)"]
        WM_MSG["Secret Message<br/>(batch x nbits)"] --> WM_PROC["msg_processor<br/>(MsgProcessor)"]
        WM_PROC --> WM_HIDDEN
        WM_HIDDEN --> WM_DEC["decoder<br/>(SEANet Decoder)"]
        WM_DEC --> WM_OUTPUT["Watermark Signal<br/>(batch x frames)"]
    end
    
    subgraph "AudioSealDetector - Watermark Detector"
        DET_INPUT["Watermarked Audio<br/>(batch x frames)"] --> DET_ENC["detector<br/>(SEANetEncoderKeepDimension)"]
        DET_ENC --> DET_CONV["Conv1d Layer<br/>(hidden → 2+nbits)"]
        DET_CONV --> DET_RESULT["Detection Result<br/>(batch x (2+nbits) x frames)"]
        DET_RESULT --> DET_PROB["Detection Probability<br/>(softmax on first 2 channels)"]
        DET_RESULT --> DET_MSG["Decoded Message<br/>(sigmoid on remaining channels)"]
    end
    
    WM_OUTPUT --> DET_INPUT
```

Sources: [src/audioseal/models.py:60-230]()

## AudioSealWM - Watermark Generator

The `AudioSealWM` class generates watermark signals that can be added to audio content. It uses an encoder-decoder architecture with optional message embedding.

**AudioSealWM Component Structure**
```mermaid
graph LR
    subgraph "AudioSealWM Class Components"
        INIT["__init__()<br/>encoder, decoder, msg_processor"] --> PROPS["Properties<br/>message getter/setter"]
        INIT --> GET_WM["get_watermark()<br/>Generate watermark signal"]
        INIT --> FORWARD["forward()<br/>Apply watermark with alpha"]
        
        GET_WM --> RESAMPLE1["julius.resample_frac()<br/>Input to 16kHz"]
        RESAMPLE1 --> ENC_PROC["encoder(x)<br/>Audio → Hidden"]
        ENC_PROC --> MSG_PROC["msg_processor(hidden, message)<br/>Embed secret bits"]
        MSG_PROC --> DEC_PROC["decoder(hidden)<br/>Hidden → Watermark"]
        DEC_PROC --> RESAMPLE2["julius.resample_frac()<br/>Output to target SR"]
    end
```

### Key Methods

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `get_watermark()` | Generate watermark signal only | Audio tensor, sample rate, optional message | Watermark tensor |
| `forward()` | Apply watermark to audio with scaling | Audio tensor, sample rate, message, alpha | Watermarked audio |
| `message` (property) | Get/set default message | - | Tensor or None |

### Sample Rate Handling

The `AudioSealWM` model operates internally at 16kHz and automatically handles sample rate conversion:

```python
# From get_watermark() method
if sample_rate != 16000:
    x = julius.resample_frac(x, old_sr=sample_rate, new_sr=16000)
# ... processing ...
if sample_rate != 16000:
    watermark = julius.resample_frac(watermark, old_sr=16000, new_sr=sample_rate)
```

Sources: [src/audioseal/models.py:60-146](), [src/audioseal/models.py:86-131]()

## AudioSealDetector - Watermark Detector

The `AudioSealDetector` class detects watermarks in audio and decodes embedded messages. It uses a single-pass architecture that outputs both detection confidence and message bits.

**AudioSealDetector Processing Flow**
```mermaid
flowchart TD
    INPUT["Audio Input<br/>(batch x frames)"] --> RATE_CHECK{"Sample Rate<br/>== 16kHz?"}
    RATE_CHECK -->|No| RESAMPLE["julius.resample_frac()<br/>Convert to 16kHz"]
    RATE_CHECK -->|Yes| DETECTOR
    RESAMPLE --> DETECTOR["detector<br/>(Sequential: SEANet + Conv1d)"]
    
    DETECTOR --> SPLIT["Split Output<br/>(2+nbits channels)"]
    SPLIT --> DETECTION["result[:, :2, :]<br/>Detection Logits"]
    SPLIT --> MESSAGE["result[:, 2:, :]<br/>Message Logits"]
    
    DETECTION --> SOFTMAX["torch.softmax()<br/>Detection Probability"]
    MESSAGE --> DECODE["decode_message()<br/>Sigmoid + Mean"]
    
    SOFTMAX --> THRESHOLD["detect_watermark()<br/>Threshold at 0.5"]
    DECODE --> MSG_THRESH["Message<br/>Threshold at 0.5"]
```

### Detection Architecture

The detector uses a two-stage architecture:
1. **Feature Extraction**: `SEANetEncoderKeepDimension` processes the audio
2. **Classification**: `Conv1d(encoder.output_dim, 2 + nbits, 1)` outputs detection and message logits

### Key Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `detect_watermark()` | High-level detection with thresholding | `x`, `sample_rate`, `message_threshold` | `(detect_prob, message)` |
| `forward()` | Raw model output | `x`, `sample_rate` | `(result, message)` |
| `decode_message()` | Convert logits to message probabilities | `result` | Message tensor |

Sources: [src/audioseal/models.py:148-230](), [src/audioseal/models.py:167-192]()

## MsgProcessor - Message Embedding

The `MsgProcessor` class handles embedding secret binary messages into the hidden representation during watermark generation.

**Message Processing Mechanism**
```mermaid
graph TD
    MSG["Secret Message<br/>(batch x nbits)"] --> INDICES["Create Indices<br/>2*[0,1,2...nbits-1] + msg"]
    HIDDEN["Hidden State<br/>(batch x hidden x frames)"] --> ADD["Element-wise Addition"]
    
    INDICES --> EMBED["msg_processor<br/>(Embedding: 2*nbits → hidden)"]
    EMBED --> SUM["Sum over message bits<br/>(batch x hidden)"]
    SUM --> EXPAND["Expand to frames<br/>(batch x hidden x frames)"]
    EXPAND --> ADD
    
    ADD --> OUTPUT["Modified Hidden<br/>(batch x hidden x frames)"]
```

### Implementation Details

The `MsgProcessor` uses an embedding layer to map each message bit to a hidden dimension vector:

- **Embedding Size**: `(2 * nbits, hidden_size)` - separate embeddings for 0 and 1 values of each bit
- **Index Calculation**: `indices = 2 * torch.arange(nbits) + message` creates indices `[0,1,2,3,...]` for 0-bits and `[1,3,5,7,...]` for 1-bits
- **Summation**: All bit embeddings are summed to create a single hidden vector per sample

Sources: [src/audioseal/models.py:25-58](), [src/audioseal/models.py:40-57]()

## Usage Patterns and Integration

The models are typically used together in a watermarking workflow as demonstrated in the test suite:

```python
# Generator usage
model = AudioSeal.load_generator("audioseal_wm_16bits")
secret_message = torch.randint(0, 2, (1, 16), dtype=torch.int32)
watermark = model(audio, sample_rate=sr, message=secret_message, alpha=0.8)
watermarked_audio = audio + watermark

# Detector usage  
detector = AudioSeal.load_detector("audioseal_detector_16bits")
result, message = detector.detect_watermark(watermarked_audio, sample_rate=sr)
```

**Model Compatibility and Bit Configuration**
```mermaid
graph LR
    subgraph "16-bit Configuration"
        GEN16["AudioSealWM<br/>with MsgProcessor(nbits=16)"] --> DET16["AudioSealDetector<br/>with nbits=16"]
    end
    
    subgraph "0-bit Configuration"
        GEN0["AudioSealWM<br/>without MsgProcessor"] --> DET0["AudioSealDetector<br/>with nbits=0"]
    end
    
    GEN16 -.->|"Compatible"| DET16
    GEN0 -.->|"Compatible"| DET0
    GEN16 -.->|"Incompatible"| DET0
    GEN0 -.->|"Incompatible"| DET16
```

### Performance Characteristics

- **Sample Rate**: All models operate at 16kHz internally with automatic resampling
- **Batch Processing**: Both models support batched inputs with shape `(batch, frames)`
- **Message Length**: Configurable at model build time (commonly 16 bits)
- **Detection Output**: Probability values between 0.0 and 1.0, with 0.5 as typical threshold

Sources: [tests/test_models.py:31-57](), [src/audioseal/models.py:102-108](), [src/audioseal/models.py:221-224]()

---

# Page: Model Loading System

# Model Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/audioseal/cards/audioseal_detector_16bits.yaml](src/audioseal/cards/audioseal_detector_16bits.yaml)
- [src/audioseal/cards/audioseal_wm_16bits.yaml](src/audioseal/cards/audioseal_wm_16bits.yaml)
- [src/audioseal/loader.py](src/audioseal/loader.py)

</details>



The Model Loading System is responsible for loading AudioSeal watermark generator and detector models from various sources including local model cards, HuggingFace Hub, local checkpoint files, and remote URLs. This system provides a unified interface for model instantiation while handling configuration parsing, checkpoint loading, and model state management.

For information about model architecture and construction details, see [Model Builder and Configuration](#2.3). For details about the actual model classes that are instantiated, see [Watermark Generator and Detector Models](#2.1).

## Loading Flow Overview

The model loading process follows a structured flow that resolves model sources, parses configurations, loads checkpoints, and instantiates the final model objects.

```mermaid
flowchart TD
    LoadRequest["AudioSeal.load_generator() / load_detector()"] --> ParseModel["AudioSeal.parse_model()"]
    
    ParseModel --> ResolveSource{Model Source Type}
    ResolveSource --> LocalCard["load_local_model_config()"]
    ResolveSource --> DirectPath["Direct checkpoint path"]
    
    LocalCard --> LoadCheckpoint["load_model_checkpoint()"]
    DirectPath --> LoadCheckpoint
    
    LoadCheckpoint --> CheckpointSource{Checkpoint Source}
    CheckpointSource --> LocalFile["_safe_load_checkpoint()"]
    CheckpointSource --> HuggingFace["_load_hf_model_checkpoint()"]
    CheckpointSource --> HTTPS["torch.hub.load_state_dict_from_url()"]
    
    LocalFile --> ParseConfig["AudioSeal.parse_config()"]
    HuggingFace --> ParseConfig
    HTTPS --> ParseConfig
    
    ParseConfig --> CreateModel["create_generator() / create_detector()"]
    CreateModel --> UpdateState["_update_state_dict()"]
    UpdateState --> FinalModel["AudioSealWM / AudioSealDetector"]
```

**Sources:** [src/audioseal/loader.py:212-321]()

## Model Sources and Resolution

The system supports multiple model sources that are resolved in order of precedence. The `AudioSeal.parse_model()` method handles this resolution process.

### Local Model Cards

Model cards are YAML configuration files stored in the `cards/` directory that define model parameters and checkpoint locations.

```mermaid
graph LR
    ModelCard["audioseal_wm_16bits.yaml"] --> Config["Model Configuration"]
    ModelCard --> Checkpoint["Checkpoint URL"]
    
    Config --> SEANet["seanet: {...}"]
    Config --> Decoder["decoder: {...}"]
    Config --> NBits["nbits: 16"]
    
    Checkpoint --> HFRepo["https://huggingface.co/facebook/audioseal/resolve/main/generator_base.pth"]
```

The `load_local_model_config()` function resolves model card names to configuration files:

| Model Card Name | File Path | Purpose |
|-----------------|-----------|---------|
| `audioseal_wm_16bits` | `cards/audioseal_wm_16bits.yaml` | 16-bit watermark generator |
| `audioseal_detector_16bits` | `cards/audioseal_detector_16bits.yaml` | 16-bit watermark detector |

**Sources:** [src/audioseal/loader.py:204-210](), [src/audioseal/cards/audioseal_wm_16bits.yaml:1-40](), [src/audioseal/cards/audioseal_detector_16bits.yaml:1-34]()

### Checkpoint Sources

The `load_model_checkpoint()` function handles multiple checkpoint sources with fallback logic:

```mermaid
flowchart TD
    CheckpointPath["model_path parameter"] --> IsLocalFile{Path.is_file()}
    IsLocalFile -->|Yes| SafeLoad["_safe_load_checkpoint()"]
    IsLocalFile -->|No| CacheDir["_get_cache_dir()"]
    
    CacheDir --> TryHF["_load_hf_model_checkpoint()"]
    TryHF -->|Success| Return["Return checkpoint"]
    TryHF -->|Fail| TryHTTPS{URL scheme == 'https'}
    
    TryHTTPS -->|Yes| TorchHub["torch.hub.load_state_dict_from_url()"]
    TryHTTPS -->|No| Error["ModelLoadError"]
    
    SafeLoad --> Return
    TorchHub --> Return
```

**Sources:** [src/audioseal/loader.py:175-202]()

## Configuration Parsing and Merging

The `AudioSeal.parse_config()` method processes configuration dictionaries and applies several transformation patches to ensure compatibility.

### Configuration Patches

The system applies three key patches during configuration parsing:

```mermaid
graph TD
    RawConfig["Raw Configuration Dict"] --> Patch1["Patch 1: OmegaConf.resolve()"]
    Patch1 --> Patch2["Patch 2: Extract encoder/decoder/detector from seanet"]
    Patch2 --> Patch3["Patch 3: Add nbits if specified"]
    Patch3 --> FilterFields["Filter fields by dataclass schema"]
    FilterFields --> FinalConfig["Typed Configuration Object"]
```

The configuration transformation logic handles nested structures where model-specific components may be embedded within the `seanet` configuration block:

**Sources:** [src/audioseal/loader.py:252-291]()

## HuggingFace Hub Integration

The `_load_hf_model_checkpoint()` function provides seamless integration with HuggingFace Hub repositories.

### Supported Repositories

| Repository | Purpose |
|------------|---------|
| `facebook/audioseal` | Official AudioSeal models |
| `meta-adtp/audioseal` | Alternative model repository |

### Authentication Flow

```mermaid
flowchart TD
    HFDownload["hf_hub.hf_hub_download()"] --> TryPublic["Attempt public access"]
    TryPublic -->|Success| LoadCheckpoint["_safe_load_checkpoint()"]
    TryPublic -->|Fail| TryToken["Retry with token=True"]
    TryToken -->|Success| LoadCheckpoint
    TryToken -->|Fail| AuthError["Authentication Error"]
```

The system automatically handles gated repositories by attempting token-based authentication when public access fails.

**Sources:** [src/audioseal/loader.py:127-173]()

## Checkpoint Loading and State Management

### Safe Checkpoint Loading

The `_safe_load_checkpoint()` function handles PyTorch version compatibility issues:

```mermaid
graph TD
    LoadAttempt["torch.load()"] --> TryWeightsOnly["weights_only=False"]
    TryWeightsOnly -->|Success| Return["Return checkpoint"]
    TryWeightsOnly -->|UnpicklingError| AddSafeGlobals["torch.serialization.add_safe_globals()"]
    AddSafeGlobals --> RetryLoad["Retry torch.load()"]
    RetryLoad --> Return
```

### State Dictionary Updates

The `_update_state_dict()` function handles parameter name mapping between different PyTorch versions:

| Old Parameter Pattern | New Parameter Pattern |
|----------------------|----------------------|
| `parametrizations.weight.original0` | `weight_g` |
| `parametrizations.weight.original1` | `weight_v` |

**Sources:** [src/audioseal/loader.py:94-125]()

## Caching System

The system implements intelligent caching using environment variable precedence:

```mermaid
graph TD
    GetCacheDir["_get_cache_dir()"] --> CheckEnvs["Check environment variables"]
    CheckEnvs --> AUDIOSEAL["AUDIOSEAL_CACHE_DIR"]
    CheckEnvs --> AUDIOCRAFT["AUDIOCRAFT_CACHE_DIR"] 
    CheckEnvs --> XDG["XDG_CACHE_HOME"]
    CheckEnvs --> DefaultCache["~/.cache"]
    
    AUDIOSEAL --> CreateSubdir["cache_dir / 'audioseal'"]
    AUDIOCRAFT --> CreateSubdir
    XDG --> CreateSubdir
    DefaultCache --> CreateSubdir
    
    CreateSubdir --> MkdirParents["mkdir(exist_ok=True, parents=True)"]
```

**Sources:** [src/audioseal/loader.py:78-91]()

## Error Handling

The system defines custom exception types and provides comprehensive error handling:

### ModelLoadError

The `ModelLoadError` exception is raised when model loading operations fail, providing context-specific error messages for different failure scenarios:

- Missing HuggingFace Hub dependency
- Invalid file paths or URIs
- Authentication failures
- Checkpoint format incompatibilities

**Sources:** [src/audioseal/loader.py:32-34](), [src/audioseal/loader.py:166-170](), [src/audioseal/loader.py:201]()

---

# Page: Model Builder and Configuration

# Model Builder and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/audioseal/builder.py](src/audioseal/builder.py)
- [src/audioseal/cards/audioseal_detector_16bits.yaml](src/audioseal/cards/audioseal_detector_16bits.yaml)
- [src/audioseal/cards/audioseal_wm_16bits.yaml](src/audioseal/cards/audioseal_wm_16bits.yaml)

</details>



This document covers the model construction system in AudioSeal, specifically how models are built from configurations using the builder pattern and factory functions. The builder system provides a standardized way to create `AudioSealWM` and `AudioSealDetector` instances from structured configuration data.

For information about the actual model classes and their methods, see [Watermark Generator and Detector Models](#2.1). For details on how models are loaded from external sources, see [Model Loading System](#2.2).

## Configuration System Overview

The AudioSeal configuration system uses a hierarchical approach with typed dataclasses to define model parameters. The system separates concerns by having dedicated configuration classes for different components while maintaining type safety and validation.

```mermaid
graph TD
    AudioSealWMConfig["AudioSealWMConfig"] --> SEANetConfig["SEANetConfig"]
    AudioSealWMConfig --> DecoderConfig["DecoderConfig"]
    AudioSealDetectorConfig["AudioSealDetectorConfig"] --> SEANetConfig
    AudioSealDetectorConfig --> DetectorConfig["DetectorConfig"]
    
    SEANetConfig --> create_generator["create_generator()"]
    DecoderConfig --> create_generator
    SEANetConfig --> create_detector["create_detector()"]
    DetectorConfig --> create_detector
    
    create_generator --> AudioSealWM["AudioSealWM"]
    create_detector --> AudioSealDetector["AudioSealDetector"]
    
    YAML_WM["audioseal_wm_16bits.yaml"] -.-> AudioSealWMConfig
    YAML_DET["audioseal_detector_16bits.yaml"] -.-> AudioSealDetectorConfig
```

Sources: [src/audioseal/builder.py:22-73]()

## Configuration Dataclasses

The configuration system defines several dataclasses that encapsulate different aspects of model architecture:

### SEANetConfig

The `SEANetConfig` dataclass contains common hyperparameters shared between SEANet encoders and decoders:

| Parameter | Type | Description |
|-----------|------|-------------|
| `channels` | `int` | Number of input/output channels |
| `dimension` | `int` | Hidden dimension size |
| `n_filters` | `int` | Number of filters in convolutional layers |
| `ratios` | `List[int]` | Downsampling/upsampling ratios |
| `activation` | `str` | Activation function name |
| `norm` | `str` | Normalization type |
| `causal` | `bool` | Whether to use causal convolutions |

```mermaid
classDiagram
    class SEANetConfig {
        +int channels
        +int dimension
        +int n_filters
        +int n_residual_layers
        +List[int] ratios
        +str activation
        +Dict activation_params
        +str norm
        +Dict norm_params
        +int kernel_size
        +int last_kernel_size
        +int residual_kernel_size
        +int dilation_base
        +bool causal
        +str pad_mode
        +bool true_skip
        +int compress
        +int lstm
        +int disable_norm_outer_blocks
    }
```

Sources: [src/audioseal/builder.py:22-47]()

### Component-Specific Configurations

The system includes specialized configuration classes for different model components:

- **`DecoderConfig`**: Contains decoder-specific parameters like `final_activation` and `trim_right_ratio`
- **`DetectorConfig`**: Defines detector output dimensions with `output_dim` parameter
- **`AudioSealWMConfig`**: Combines `SEANetConfig` and `DecoderConfig` with message bit configuration
- **`AudioSealDetectorConfig`**: Combines `SEANetConfig` and `DetectorConfig` with message bit configuration

Sources: [src/audioseal/builder.py:49-73]()

## Model Factory Functions

The builder module provides two main factory functions that construct model instances from configurations:

### create_generator Function

The `create_generator()` function builds an `AudioSealWM` instance from an `AudioSealWMConfig`:

```mermaid
flowchart TD
    config["AudioSealWMConfig"] --> as_dict1["as_dict(config.seanet)"]
    config --> as_dict2["as_dict(config.decoder)"]
    
    as_dict1 --> encoder["SEANetEncoder"]
    as_dict1 --> decoder_config["decoder_config = {...seanet, ...decoder}"]
    as_dict2 --> decoder_config
    
    decoder_config --> decoder["SEANetDecoder"]
    config --> msgprocessor["MsgProcessor(nbits, hidden_size)"]
    
    encoder --> audioseal_wm["AudioSealWM(encoder, decoder, msg_processor)"]
    decoder --> audioseal_wm
    msgprocessor --> audioseal_wm
```

The function performs the following steps:
1. Creates a SEANet encoder using the SEANet configuration
2. Merges SEANet and decoder configurations for the decoder
3. Creates a SEANet decoder with the merged configuration
4. Creates a `MsgProcessor` with the specified number of bits
5. Combines all components into an `AudioSealWM` instance

Sources: [src/audioseal/builder.py:86-106]()

### create_detector Function

The `create_detector()` function builds an `AudioSealDetector` instance from an `AudioSealDetectorConfig`:

```mermaid
flowchart TD
    config["AudioSealDetectorConfig"] --> as_dict_seanet["as_dict(config.seanet)"]
    config --> as_dict_detector["as_dict(config.detector)"]
    
    as_dict_seanet --> detector_config["detector_config = {...seanet, ...detector}"]
    as_dict_detector --> detector_config
    
    detector_config --> audioseal_detector["AudioSealDetector(nbits, **detector_config)"]
    config --> audioseal_detector
```

This function merges the SEANet and detector configurations and creates an `AudioSealDetector` instance directly.

Sources: [src/audioseal/builder.py:109-118]()

## Configuration Files and Model Cards

The system uses YAML configuration files (model cards) to define pre-trained model configurations:

### Watermark Generator Configuration

The `audioseal_wm_16bits.yaml` file defines the configuration for the 16-bit watermark generator:

| Section | Purpose |
|---------|---------|
| `name` | Model identifier |
| `model_type` | Architecture type (`seanet`) |
| `checkpoint` | HuggingFace model URL |
| `nbits` | Number of message bits (16) |
| `seanet` | SEANet architecture parameters |
| `decoder` | Decoder-specific parameters |

Example SEANet configuration from the YAML:

```yaml
seanet:
  activation: ELU
  channels: 1
  dimension: 128
  ratios: [8, 5, 4, 2]
  n_filters: 32
  causal: false
  norm: weight_norm
```

Sources: [src/audioseal/cards/audioseal_wm_16bits.yaml:7-39]()

### Detector Configuration

The `audioseal_detector_16bits.yaml` file defines the detector configuration with similar structure but includes detector-specific parameters:

```yaml
detector:
  output_dim: 32
```

Sources: [src/audioseal/cards/audioseal_detector_16bits.yaml:32-33]()

## Build Process Flow

The complete model building process involves configuration parsing, validation, and component assembly:

```mermaid
sequenceDiagram
    participant Client
    participant Builder
    participant Config
    participant AudioCraft
    participant Models
    
    Client->>Builder: create_generator(config)
    Builder->>Config: as_dict(config.seanet)
    Config-->>Builder: seanet_dict
    
    Builder->>AudioCraft: SEANetEncoder(**seanet_dict)
    AudioCraft-->>Builder: encoder
    
    Builder->>Config: as_dict(config.decoder)
    Config-->>Builder: decoder_dict
    
    Builder->>AudioCraft: SEANetDecoder(**merged_config)
    AudioCraft-->>Builder: decoder
    
    Builder->>Models: MsgProcessor(nbits, dimension)
    Models-->>Builder: msg_processor
    
    Builder->>Models: AudioSealWM(encoder, decoder, msg_processor)
    Models-->>Client: watermark_model
```

The `as_dict()` helper function handles conversion between different configuration formats (dataclasses, dictionaries, and OmegaConf objects) to ensure compatibility with the AudioCraft library.

Sources: [src/audioseal/builder.py:75-83](), [src/audioseal/builder.py:86-118]()

---

# Page: Getting Started Guide

# Getting Started Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Getting_started.ipynb](examples/Getting_started.ipynb)
- [examples/colab.ipynb](examples/colab.ipynb)

</details>



This guide provides a practical introduction to using AudioSeal for audio watermarking and detection. It covers installation, basic usage patterns, and essential concepts needed to embed and detect watermarks in audio files.

For information about the underlying architecture and model components, see [Core Architecture](#2). For advanced topics like training custom models, see [Advanced Topics](#4).

## Prerequisites and Installation

AudioSeal requires Python 3.8 or higher and PyTorch 1.13.0 or higher. The system is designed to work with 16kHz audio signals and uses pre-trained models hosted on HuggingFace Hub.

### Installation Methods

**From PyPI (Recommended):**
```bash
pip install audioseal
```

**From Source:**
```bash
git clone https://github.com/facebookresearch/audioseal
cd audioseal
pip install -e .
```

### Required Dependencies

The core dependencies include PyTorch, Omegaconf, Julius (audio processing), and NumPy. These are automatically installed with the package.

Sources: [README.md:40-60]()

## Core Concepts and Workflow

AudioSeal implements a two-component system for proactive audio watermarking. The workflow involves separate models for watermark generation and detection.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        AUDIO["`Audio Input
        16kHz waveform`"]
        BATCH["`Batch Formatting
        (batch, channels, samples)`"]
    end
    
    subgraph "AudioSeal API"
        API["`AudioSeal
        Main entry point`"]
        LOAD_GEN["`load_generator()
        Factory method`"]
        LOAD_DET["`load_detector()
        Factory method`"]
    end
    
    subgraph "Generator Pipeline"
        GEN_MODEL["`AudioSealWM
        Watermark generator`"]
        GET_WM["`get_watermark()
        Embed watermark`"]
        WM_SIGNAL["`Watermark Signal
        Same shape as input`"]
    end
    
    subgraph "Detector Pipeline" 
        DET_MODEL["`AudioSealDetector
        Watermark detector`"]
        DETECT_WM["`detect_watermark()
        High-level detection`"]
        FORWARD["`forward()
        Low-level detection`"]
    end
    
    subgraph "Output"
        WM_AUDIO["`Watermarked Audio
        Original + watermark`"]
        RESULT["`Detection Result
        Probability + message`"]
    end
    
    AUDIO --> BATCH
    BATCH --> API
    API --> LOAD_GEN
    API --> LOAD_DET
    
    LOAD_GEN --> GEN_MODEL
    GEN_MODEL --> GET_WM
    GET_WM --> WM_SIGNAL
    BATCH --> GET_WM
    WM_SIGNAL --> WM_AUDIO
    
    LOAD_DET --> DET_MODEL
    DET_MODEL --> DETECT_WM
    DET_MODEL --> FORWARD
    WM_AUDIO --> DETECT_WM
    DETECT_WM --> RESULT
```

Sources: [README.md:73-119](), [examples/colab.ipynb:242-266]()

### Model Loading and Configuration

```mermaid
graph LR
    subgraph "Model Cards"
        WM_CARD["`audioseal_wm_16bits.yaml
        Generator config`"]
        DET_CARD["`audioseal_detector_16bits.yaml
        Detector config`"]
    end
    
    subgraph "HuggingFace Hub"
        HF_REPO["`facebook/audioseal
        Pre-trained weights`"]
    end
    
    subgraph "Loaded Models"
        WM_INSTANCE["`AudioSealWM
        Generator instance`"]
        DET_INSTANCE["`AudioSealDetector
        Detector instance`"]
    end
    
    WM_CARD --> WM_INSTANCE
    DET_CARD --> DET_INSTANCE
    HF_REPO --> WM_INSTANCE
    HF_REPO --> DET_INSTANCE
```

Sources: [README.md:62-71]()

## Quick Start Example

The following example demonstrates the complete watermarking and detection workflow using AudioSeal's high-level API.

### Basic Watermarking

```python
from audioseal import AudioSeal

# Load the watermark generator
model = AudioSeal.load_generator("audioseal_wm_16bits")

# Prepare audio tensor (batch, channels, samples) at 16kHz
wav, sr = ..., 16000  # Your audio data here

# Generate watermark signal
watermark = model.get_watermark(wav, sr)

# Create watermarked audio
watermarked_audio = wav + watermark
```

### Basic Detection

```python
# Load the watermark detector  
detector = AudioSeal.load_detector("audioseal_detector_16bits")

# Detect watermarks (high-level API)
result, message = detector.detect_watermark(watermarked_audio, sr)

print(f"Watermark probability: {result}")  # Float between 0-1
print(f"Decoded message: {message}")       # 16-bit binary tensor
```

Sources: [README.md:77-119](), [examples/colab.ipynb:246-266]()

## Working with Audio Data

AudioSeal expects specific audio data formats and handles common preprocessing requirements.

### Audio Format Requirements

| Parameter | Requirement | Notes |
|-----------|-------------|-------|
| Sample Rate | 16,000 Hz | Models are trained for 16kHz audio |
| Tensor Shape | `(batch, channels, samples)` | Batch dimension required |
| Data Type | `torch.float32` | Normalized waveform values |
| Channels | 1 (mono) | Multi-channel support varies by model |

### Tensor Preparation

```python
import torch

# Single audio file - add batch dimension
audio = audio.unsqueeze(0).unsqueeze(0)  # Shape: (1, 1, samples)

# Multiple audio files
batch_audio = torch.stack([audio1, audio2, audio3])  # Shape: (3, 1, samples)
```

### Common Data Issues

**Batch Dimension Error:** The error `ValueError: not enough values to unpack (expected 3, got 2)` indicates missing batch dimension. Always ensure your audio tensor has shape `(batch, channels, samples)`.

**Sample Rate Mismatch:** Audio must be resampled to 16kHz before processing. Use `torchaudio.transforms.Resample` or similar tools.

Sources: [README.md:87-89](), [README.md:132-133](), [examples/colab.ipynb:254-255]()

## Understanding Model Outputs

AudioSeal provides both high-level and low-level interfaces for detection, each returning different output formats.

### High-Level Detection API

The `detect_watermark()` method returns a tuple `(probability, message)`:

```python
result, message = detector.detect_watermark(audio, sample_rate=16000, message_threshold=0.5)
```

| Output | Type | Description |
|--------|------|-------------|
| `result` | `float` | Overall watermark probability (0.0 to 1.0) |
| `message` | `torch.Tensor` | Decoded 16-bit message as binary values |

### Low-Level Detection API

The `forward()` method provides frame-by-frame analysis:

```python
pred_prob, message_prob = detector(audio, sample_rate=16000)
```

| Output | Shape | Description |
|--------|-------|-------------|
| `pred_prob` | `(batch, 2, frames)` | Per-frame probabilities: `[:, 0, :]` negative, `[:, 1, :]` positive |
| `message_prob` | `(batch, 16)` | Probability for each message bit to be 1 |

### Message Handling

AudioSeal supports optional 16-bit secret messages embedded in watermarks:

```python
# Generate with secret message
secret_message = torch.randint(0, 2, (batch_size, 16), dtype=torch.int32)
watermark = model.get_watermark(audio, sample_rate=16000, message=secret_message)

# Detection with message threshold
result, decoded_message = detector.detect_watermark(
    watermarked_audio, 
    sample_rate=16000, 
    message_threshold=0.5
)
```

The `message_threshold` parameter (default 0.5) converts probabilistic message bits to binary format.

Sources: [README.md:102-118](), [examples/colab.ipynb:305-309](), [examples/colab.ipynb:348-353]()

## Advanced Usage Patterns

### Watermark Strength Control

The generator supports adjustable watermark strength through the `alpha` parameter:

```python
# Direct model call with strength control
watermarked_audio = model(audio, sample_rate=16000, alpha=1.0)
```

Higher `alpha` values increase watermark strength but may affect audio quality.

### Batch Processing

Both models support efficient batch processing:

```python
# Process multiple audio files simultaneously
batch_audio = torch.stack([audio1, audio2, audio3])  # Shape: (3, 1, samples)
batch_watermarks = model.get_watermark(batch_audio, sample_rate=16000)
```

### Frame-Level Analysis

For detailed temporal analysis, use the low-level detector API:

```python
pred_prob, message_prob = detector(watermarked_audio, sample_rate=16000)

# Check watermark presence per frame
watermarked_frames = pred_prob[:, 1, :] > 0.5
print(f"Watermarked frame ratio: {watermarked_frames.float().mean()}")
```

Sources: [examples/colab.ipynb:260-265](), [examples/colab.ipynb:348-374]()

## Next Steps

After completing this guide, explore these areas for deeper AudioSeal usage:

- **Basic Usage Examples** ([#3.1](#3.1)): Detailed code examples and common usage patterns
- **API Reference** ([#3.2](#3.2)): Complete documentation of all public methods and classes  
- **Robustness Testing** ([#4.2](#4.2)): Evaluate watermark robustness against audio attacks
- **Training New Models** ([#4.1](#4.1)): Create custom watermarking models for specific use cases

For troubleshooting common issues, refer to the troubleshooting section in the main README.

Sources: [README.md:121-141]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Getting_started.ipynb](examples/Getting_started.ipynb)
- [examples/colab.ipynb](examples/colab.ipynb)
- [examples/notebook.py](examples/notebook.py)

</details>



This page provides step-by-step examples demonstrating the core AudioSeal functionality: watermarking audio files and detecting embedded watermarks. The examples cover the essential API usage patterns for both generating and detecting watermarks, including working with custom audio recordings.

For detailed API documentation of all classes and methods, see [API Reference](#3.2). For advanced training and customization scenarios, see [Advanced Topics](#4).

## Basic Workflow Overview

AudioSeal follows a simple two-stage process: watermark generation and watermark detection. The system uses separate models for each stage, allowing flexible deployment scenarios.

```mermaid
flowchart TD
    A["Original Audio"] --> B["AudioSeal.load_generator()"]
    B --> C["generator.get_watermark()"]
    C --> D["Watermarked Audio"]
    D --> E["AudioSeal.load_detector()"]
    E --> F["detector.detect_watermark()"]
    F --> G["Detection Result + Message"]
    
    H["Custom Audio Recording"] --> I["Audio Preprocessing"]
    I --> B
    
    D --> J["Audio Attacks/Transforms"]
    J --> E
```

**AudioSeal Basic Usage Flow**

The core components involved are:
- `AudioSeal` class providing factory methods for loading models
- Generator models for embedding watermarks
- Detector models for identifying and extracting watermarks
- Support for both automatic and custom secret messages

Sources: [examples/Getting_started.ipynb:1-50](), [examples/colab.ipynb:240-270]()

## Watermarking Audio

### Loading the Generator Model

The first step is loading a pre-trained watermark generator from the model hub:

```python
from audioseal import AudioSeal

# Load the 16-bit watermark generator
model = AudioSeal.load_generator("audioseal_wm_16bits")
```

The generator model handles the core watermarking functionality through two main methods:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `get_watermark()` | Generate watermark signal only | `audios`, `sample_rate`, `message` |
| `forward()` / `__call__()` | Generate watermarked audio directly | `audios`, `sample_rate`, `message`, `alpha` |

Sources: [examples/Getting_started.ipynb:88-95](), [examples/colab.ipynb:252-253]()

### Basic Watermarking Process

```mermaid
graph TD
    A["Input Audio Tensor"] --> B["model.get_watermark()"]
    B --> C["Watermark Signal"]
    A --> D["Addition Operation"]
    C --> D
    D --> E["Watermarked Audio"]
    
    F["Alternative Path"] --> G["model(audios, sample_rate, alpha)"]
    G --> E
```

**Watermark Generation Process**

The typical watermarking workflow involves:

1. **Prepare audio tensor**: Audio must be in format `[batch, channels, samples]`
2. **Generate watermark**: Call `get_watermark()` to create the watermark signal
3. **Combine signals**: Add the watermark to the original audio
4. **Alternative approach**: Use `model()` directly for one-step watermarking

Example implementation:
```python
# Method 1: Generate watermark separately
watermark = model.get_watermark(audios, sample_rate=sr)
watermarked_audio = audios + watermark

# Method 2: Direct watermarking with alpha parameter
watermarked_audio = model(audios, sample_rate=sr, alpha=1.0)
```

Sources: [examples/Getting_started.ipynb:96-105](), [examples/colab.ipynb:257-261]()

### Secret Message Embedding

AudioSeal supports embedding custom 16-bit secret messages in the watermark:

```python
# Generate random 16-bit message
secret_message = torch.randint(0, 2, (1, 16), dtype=torch.int32)

# Embed custom message
watermarked_audio = model(audios, sample_rate=sr, message=secret_message, alpha=1)
```

The `alpha` parameter controls watermark strength - higher values increase detectability but may affect audio quality.

Sources: [examples/colab.ipynb:264-265](), [examples/Getting_started.ipynb:106-110]()

## Detecting Watermarks

### Loading the Detector Model

Watermark detection uses a separate detector model:

```python
# Load the corresponding detector
detector = AudioSeal.load_detector("audioseal_detector_16bits")
```

The detector provides two usage patterns:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `detect_watermark()` | `(float, Tensor)` | Simple detection with probability and decoded message |
| `forward()` / `__call__()` | `(Tensor, Tensor)` | Frame-level detection probabilities and message bits |

Sources: [examples/Getting_started.ipynb:130-135](), [examples/colab.ipynb:319-320]()

### Basic Detection Process

```mermaid
graph TD
    A["Watermarked Audio"] --> B["detector.detect_watermark()"]
    B --> C["Detection Probability"]
    B --> D["Decoded Message"]
    
    E["Advanced Usage"] --> F["detector(audio, sample_rate)"]
    F --> G["Frame-level Probabilities"]
    F --> H["Message Bit Probabilities"]
    
    I["message_threshold"] --> B
    J["Threshold 0.5"] --> I
```

**Watermark Detection Process**

Basic detection example:
```python
# Simple detection
result, message = detector.detect_watermark(watermarked_audio, sample_rate=sr, message_threshold=0.5)

print(f"Watermark probability: {result}")
print(f"Decoded message: {message}")
```

The `message_threshold` parameter (typically 0.5) determines how probability values are converted to binary message bits.

Sources: [examples/Getting_started.ipynb:136-145](), [examples/colab.ipynb:321-327]()

### Advanced Detection Usage

For more detailed analysis, use the detector's forward method:

```python
# Get frame-level probabilities and message probabilities
pred_prob, message_prob = detector(watermarked_audio, sample_rate=sr)

# pred_prob shape: [batch, 2, frames] - negative/positive probabilities per frame
# message_prob shape: [batch, n_bits] - probability for each message bit
```

This approach provides:
- Frame-by-frame watermark detection probabilities
- Continuous probability values for each message bit
- More flexibility for custom threshold logic

Sources: [examples/colab.ipynb:349-374]()

## Working with Custom Audio

### Audio Recording and Preprocessing

The system supports custom audio recordings through proper preprocessing:

```python
import torchaudio

# Load custom audio file
wav, sample_rate = torchaudio.load("custom_audio.wav")

# Ensure proper tensor format for AudioSeal
# Required format: [batch, channels, samples]
if wav.dim() == 1:
    wav = wav.unsqueeze(0).unsqueeze(0)  # Add batch and channel dimensions
elif wav.dim() == 2:
    wav = wav.unsqueeze(0)  # Add batch dimension
```

The preprocessing ensures compatibility with AudioSeal's expected tensor dimensions and sample rate requirements.

Sources: [examples/Getting_started.ipynb:40-50](), [examples/colab.ipynb:228-233]()

### Sample Rate Considerations

AudioSeal models are trained for specific sample rates. The examples show usage with various sample rates:

```python
# The sample_rate parameter is crucial for proper processing
watermark = model.get_watermark(audio, sample_rate=sample_rate)
result, message = detector.detect_watermark(audio, sample_rate=sample_rate)
```

Both generator and detector must use consistent sample rate parameters for optimal performance.

Sources: [examples/Getting_started.ipynb:96-145]()

## Testing Robustness Against Attacks

### Audio Effects and Transformations

AudioSeal includes robustness testing against common audio attacks:

```mermaid
graph TD
    A["Watermarked Audio"] --> B["Audio Attack"]
    B --> C["Pink Noise"]
    B --> D["Lowpass Filter"]
    B --> E["Compression"]
    B --> F["Other Attacks"]
    
    C --> G["detector.detect_watermark()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Robustness Score"]
```

**Audio Attack Testing Pipeline**

Example robustness testing:
```python
from attacks import AudioEffects as af

# Test pink noise robustness
pink_noised_audio = af.pink_noise(watermarked_audio, noise_std=0.1)
result, message = detector.detect_watermark(pink_noised_audio, sample_rate=sr)

# Test lowpass filter robustness  
lowpass_filtered = af.lowpass_filter(watermarked_audio, cutoff_freq=5000, sample_rate=sr)
result, message = detector.detect_watermark(lowpass_filtered, sample_rate=sr)
```

The attack testing evaluates watermark persistence under various audio transformations, providing insights into real-world robustness.

Sources: [examples/colab.ipynb:386-423]()

### Complete Example Workflow

The following diagram illustrates the complete usage pattern from audio input through watermarking, attacks, and detection:

```mermaid
sequenceDiagram
    participant U as User
    participant AS as AudioSeal
    participant G as Generator
    participant D as Detector
    participant AF as AudioEffects
    
    U->>AS: AudioSeal.load_generator("audioseal_wm_16bits")
    AS->>G: Return generator model
    U->>G: get_watermark(audio, sample_rate)
    G->>U: Return watermark signal
    U->>U: watermarked_audio = audio + watermark
    
    U->>AF: Apply audio attacks (optional)
    AF->>U: Return attacked audio
    
    U->>AS: AudioSeal.load_detector("audioseal_detector_16bits")  
    AS->>D: Return detector model
    U->>D: detect_watermark(audio, sample_rate)
    D->>U: Return (probability, message)
```

**Complete AudioSeal Usage Sequence**

This sequence demonstrates the typical development workflow: model loading, watermark generation, optional robustness testing, and detection verification.

Sources: [examples/Getting_started.ipynb:80-180](), [examples/colab.ipynb:240-425]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/audioseal/__init__.py](src/audioseal/__init__.py)
- [src/audioseal/loader.py](src/audioseal/loader.py)
- [src/audioseal/models.py](src/audioseal/models.py)

</details>



This document provides comprehensive documentation for the AudioSeal public API. It covers all classes, methods, and functions that developers should use when integrating AudioSeal into their applications for audio watermarking and detection.

For basic usage examples and getting started tutorials, see [Basic Usage Examples](#3.1). For advanced usage scenarios and training custom models, see [Advanced Topics](#4).

## AudioSeal Loader Class

The `AudioSeal` class serves as the main entry point for loading pre-trained watermarking and detection models. It provides static methods for model instantiation and configuration parsing.

### AudioSeal Class Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `load_generator()` | Load watermark generator from model card or path | `AudioSealWM` |
| `load_detector()` | Load watermark detector from model card or path | `AudioSealDetector` |
| `parse_model()` | Parse checkpoint and config from model source | `Tuple[Dict[str, Any], AudioSealT]` |
| `parse_config()` | Parse configuration dictionary into structured config | `AudioSealT` |

#### load_generator()

```python
@staticmethod
def load_generator(
    model_card_or_path: str,
    nbits: Optional[int] = None,
) -> AudioSealWM
```

Loads a watermark generator model from a model card name or checkpoint path. The `model_card_or_path` parameter accepts:
- Local model card names (e.g., `"audioseal_wm_16bits"`)
- HuggingFace repository paths (e.g., `"facebook/audioseal/audioseal_wm_16bits.pth"`)
- Local file paths to checkpoint files
- HTTPS URLs to model checkpoints

Sources: [src/audioseal/loader.py:293-306]()

#### load_detector()

```python
@staticmethod
def load_detector(
    model_card_or_path: str,
    nbits: Optional[int] = None,
) -> AudioSealDetector
```

Loads a watermark detector model with the same path resolution logic as `load_generator()`.

Sources: [src/audioseal/loader.py:308-320]()

## Watermark Generator API

### AudioSealWM Class

The `AudioSealWM` class generates watermarks for audio signals using an encoder-decoder architecture with optional message embedding.

#### Constructor

```python
def __init__(
    self,
    encoder: torch.nn.Module,
    decoder: torch.nn.Module,
    msg_processor: Optional[torch.nn.Module] = None,
)
```

Sources: [src/audioseal/models.py:65-76]()

#### Core Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `get_watermark()` | Extract watermark signal only | `x`, `sample_rate`, `message` |  
| `forward()` | Apply watermark to audio (audio + watermark) | `x`, `sample_rate`, `message`, `alpha` |

#### get_watermark()

```python
def get_watermark(
    self,
    x: torch.Tensor,
    sample_rate: Optional[int] = None,
    message: Optional[torch.Tensor] = None,
) -> torch.Tensor
```

Generates the watermark signal for given audio input. The watermark is returned as a separate tensor without being added to the original audio.

**Parameters:**
- `x`: Audio signal tensor of shape `(batch, frames)`
- `sample_rate`: Input audio sample rate (defaults to 16kHz with deprecation warning)
- `message`: Binary message tensor of shape `(batch, nbits)`. If `None`, generates random message

**Returns:** Watermark signal tensor of same shape as input audio

Sources: [src/audioseal/models.py:86-131]()

#### forward()

```python
def forward(
    self,
    x: torch.Tensor,
    sample_rate: Optional[int] = None,
    message: Optional[torch.Tensor] = None,
    alpha: float = 1.0,
) -> torch.Tensor
```

Applies watermarking by adding the watermark signal to the original audio with scaling factor `alpha`.

**Returns:** Watermarked audio as `x + alpha * watermark`

Sources: [src/audioseal/models.py:133-145]()

#### Message Property

The `message` property allows setting a persistent message for the generator:

```python
@property
def message(self) -> Optional[torch.Tensor]

@message.setter  
def message(self, message: torch.Tensor) -> None
```

Sources: [src/audioseal/models.py:78-84]()

## Watermark Detector API

### AudioSealDetector Class

The `AudioSealDetector` class detects watermarks in audio signals and decodes embedded messages using a SEANet encoder architecture.

#### Constructor

```python
def __init__(self, *args, nbits: int = 0, **kwargs)
```

Creates detector with `nbits` message bits. The detector output has `2 + nbits` channels: 2 for watermark presence probability and `nbits` for message decoding.

Sources: [src/audioseal/models.py:160-165]()

#### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `detect_watermark()` | High-level detection with probability and message | `Tuple[float, torch.Tensor]` |
| `forward()` | Low-level detection returning raw logits | `Tuple[torch.Tensor, torch.Tensor]` |
| `decode_message()` | Decode message from detection result | `torch.Tensor` |

#### detect_watermark()

```python
def detect_watermark(
    self,
    x: torch.Tensor,
    sample_rate: Optional[int] = None,
    message_threshold: float = 0.5,
) -> Tuple[float, torch.Tensor]
```

Convenience method for watermark detection that returns interpretable results.

**Parameters:**
- `x`: Audio signal tensor of shape `(batch, frames)`
- `sample_rate`: Input audio sample rate (defaults to 16kHz)
- `message_threshold`: Threshold for converting message probabilities to binary

**Returns:**
- `float`: Detection probability (0.0 to 1.0)
- `torch.Tensor`: Decoded binary message of shape `(batch, nbits)`

Sources: [src/audioseal/models.py:167-192]()

#### forward()

```python
def forward(
    self,
    x: torch.Tensor,
    sample_rate: Optional[int] = None,
) -> Tuple[torch.Tensor, torch.Tensor]
```

Low-level detection method returning raw model outputs.

**Returns:**
- `torch.Tensor`: Watermark detection logits of shape `(batch, 2, frames)`
- `torch.Tensor`: Decoded message probabilities of shape `(batch, nbits)`

Sources: [src/audioseal/models.py:208-229]()

## Message Processor API

### MsgProcessor Class

The `MsgProcessor` class handles embedding secret messages into the encoder hidden representations.

#### Constructor

```python
def __init__(self, nbits: int, hidden_size: int)
```

**Parameters:**
- `nbits`: Number of message bits (must be > 0)
- `hidden_size`: Dimension of encoder output

Sources: [src/audioseal/models.py:33-38]()

#### forward()

```python
def forward(self, hidden: torch.Tensor, msg: torch.Tensor) -> torch.Tensor
```

Embeds message into hidden representation using learned embeddings.

**Parameters:**
- `hidden`: Encoder output of shape `(batch, hidden_size, frames)`
- `msg`: Binary message of shape `(batch, nbits)`

**Returns:** Modified hidden representation with embedded message

Sources: [src/audioseal/models.py:40-57]()

## API Class Relationships

**AudioSeal Class Architecture**
```mermaid
classDiagram
    class AudioSeal {
        <<static>>
        +load_generator(model_card_or_path, nbits) AudioSealWM
        +load_detector(model_card_or_path, nbits) AudioSealDetector
        +parse_model(model_card_or_path, model_type, nbits) Tuple
        +parse_config(config, config_type, nbits) AudioSealT
    }
    
    class AudioSealWM {
        -encoder: Module
        -decoder: Module  
        -msg_processor: MsgProcessor
        -_message: Tensor
        +get_watermark(x, sample_rate, message) Tensor
        +forward(x, sample_rate, message, alpha) Tensor
        +message: Tensor
    }
    
    class AudioSealDetector {
        -detector: Sequential
        -nbits: int
        +detect_watermark(x, sample_rate, message_threshold) Tuple
        +forward(x, sample_rate) Tuple  
        +decode_message(result) Tensor
    }
    
    class MsgProcessor {
        -nbits: int
        -hidden_size: int
        -msg_processor: Embedding
        +forward(hidden, msg) Tensor
    }
    
    AudioSeal --> AudioSealWM : loads
    AudioSeal --> AudioSealDetector : loads
    AudioSealWM --> MsgProcessor : uses
```

Sources: [src/audioseal/loader.py:212-321](), [src/audioseal/models.py:25-230]()

## Model Loading Flow

**Model Loading and Initialization Process**
```mermaid
flowchart TD
    A["AudioSeal.load_generator()"] --> B["parse_model()"]
    A2["AudioSeal.load_detector()"] --> B2["parse_model()"]
    
    B --> C["load_local_model_config()"]
    B2 --> C2["load_local_model_config()"]
    
    C --> D["load_model_checkpoint()"]
    C2 --> D2["load_model_checkpoint()"]
    
    D --> E{Source Type}
    D2 --> E2{Source Type}
    
    E -->|"Local File"| F["_safe_load_checkpoint()"]
    E -->|"HuggingFace"| G["_load_hf_model_checkpoint()"]
    E -->|"HTTPS URL"| H["torch.hub.load_state_dict_from_url()"]
    
    E2 -->|"Local File"| F2["_safe_load_checkpoint()"]
    E2 -->|"HuggingFace"| G2["_load_hf_model_checkpoint()"]
    E2 -->|"HTTPS URL"| H2["torch.hub.load_state_dict_from_url()"]
    
    F --> I["create_generator()"]
    G --> I
    H --> I
    
    F2 --> I2["create_detector()"]
    G2 --> I2
    H2 --> I2
    
    I --> J["AudioSealWM"]
    I2 --> J2["AudioSealDetector"]
    
    J --> K["_update_state_dict()"]
    J2 --> K2["_update_state_dict()"]
```

Sources: [src/audioseal/loader.py:175-202](), [src/audioseal/loader.py:293-320]()

## Audio Processing Pipeline

**Watermarking and Detection Data Flow**
```mermaid
flowchart LR
    subgraph "Watermarking Flow"
        A1["Audio Input"] --> B1["julius.resample_frac()"]
        B1 --> C1["encoder(x)"] 
        C1 --> D1["msg_processor(hidden, msg)"]
        D1 --> E1["decoder(hidden)"]
        E1 --> F1["julius.resample_frac()"]
        F1 --> G1["Watermark Output"]
    end
    
    subgraph "Detection Flow"  
        A2["Watermarked Audio"] --> B2["julius.resample_frac()"]
        B2 --> C2["detector(x)"]
        C2 --> D2["torch.softmax()"]
        D2 --> E2["decode_message()"]
        E2 --> F2["Detection + Message"]
    end
    
    G1 --> A2
```

Sources: [src/audioseal/models.py:86-131](), [src/audioseal/models.py:167-229]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/TRAINING.md](docs/TRAINING.md)
- [examples/attack_benchmarking_example.ipynb](examples/attack_benchmarking_example.ipynb)

</details>



This document covers advanced usage scenarios for AudioSeal, including training custom models, evaluating robustness against attacks, performance optimization, and extending the system architecture. These topics are intended for researchers and developers who need to customize AudioSeal beyond basic watermarking and detection operations.

For basic usage examples and API reference, see [Getting Started Guide](#3). For development environment setup and contributing guidelines, see [Development and Contributing](#5).

## Training Pipeline Architecture

AudioSeal models are trained using the AudioCraft framework with Dora for experiment management. The training pipeline supports both generator and detector models using a joint training approach.

### Training System Components

```mermaid
graph TD
    subgraph "AudioCraft Integration"
        DORA["dora run solver=watermark/robustness"]
        CONFIG["dset=audio/voxpopuli"]
        SOLVER["WatermarkSolver"]
    end
    
    subgraph "Data Pipeline"
        VOXPOPULI["VoxPopuli Dataset"]
        MANIFEST["data.jsonl.gz"]
        AUDIOCRAFT_DATA["audiocraft.data.audio_dataset"]
    end
    
    subgraph "Model Training"
        GENERATOR["AudioSealWM Generator"]
        DETECTOR["AudioSealDetector"]
        SEANET["SEANet Architecture"]
        JOINT_LOSS["Joint Training Loss"]
    end
    
    subgraph "Output Processing"
        CHECKPOINT["checkpoint_XXX.th"]
        CONVERT_SCRIPT["src/scripts/checkpoints.py"]
        GENERATOR_PTH["generator_[suffix].pth"]
        DETECTOR_PTH["detector_[suffix].pth"]
    end
    
    DORA --> CONFIG
    CONFIG --> SOLVER
    
    VOXPOPULI --> MANIFEST
    MANIFEST --> AUDIOCRAFT_DATA
    AUDIOCRAFT_DATA --> SOLVER
    
    SOLVER --> GENERATOR
    SOLVER --> DETECTOR
    GENERATOR --> SEANET
    DETECTOR --> SEANET
    SEANET --> JOINT_LOSS
    
    JOINT_LOSS --> CHECKPOINT
    CHECKPOINT --> CONVERT_SCRIPT
    CONVERT_SCRIPT --> GENERATOR_PTH
    CONVERT_SCRIPT --> DETECTOR_PTH
```

The training system requires AudioCraft >=1.4.0a1 and uses the `watermark/robustness` solver configuration. Dataset preparation follows AudioCraft's manifest format, with VoxPopuli being the primary dataset used in the paper.

**Sources:** [docs/TRAINING.md:1-130]()

### Custom Training Configuration

Training configurations are managed through YAML files that define dataset sources, model parameters, and training hyperparameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `max_sample_rate` | Audio preprocessing | `16000` |
| `max_channels` | Channel configuration | `1` |
| `nbits` | Message bit length | `16` |
| `seanet.detector.output_dim` | Detector output dimension | `32` |

The training command structure follows the pattern:
```bash
AUDIOCRAFT_CONFIG=my_config.yaml dora run solver=watermark/robustness dset=audio/voxpopuli
```

**Sources:** [docs/TRAINING.md:38-86]()

## Attack Simulation Framework

AudioSeal includes comprehensive attack simulation capabilities for evaluating watermark robustness. The attack framework is implemented in the `attacks.py` module and demonstrated in benchmarking notebooks.

### Attack Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Audio Input Processing"
        LOAD_AUDIO["load_audio_file()"]
        GENERATE_WM["generate_watermark_audio()"]
        SECRET_MSG["secret_message tensor"]
    end
    
    subgraph "Attack Simulation"
        SHUSH_ATTACK["af.shush(watermarked_audio, fraction)"]
        ATTACK_PARAMS["fraction: {0.001, 0.01, 0.1, 0.3}"]
        ATTACKED_AUDIO["shush_attack_audio_n/s/m/l"]
    end
    
    subgraph "Detection Evaluation"
        DETECT_WM["detect_watermark_audio()"]
        DETECTOR_RESULT["detector.detect_watermark()"]
        CONFIDENCE_SCORES["watermark_confidence scores"]
    end
    
    subgraph "Benchmarking Analysis"
        SCORE_AGGREGATION["DataFrame with confidence scores"]
        STATISTICAL_ANALYSIS["mean, std, percentiles"]
        ROBUSTNESS_METRICS["performance metrics"]
    end
    
    LOAD_AUDIO --> GENERATE_WM
    SECRET_MSG --> GENERATE_WM
    GENERATE_WM --> SHUSH_ATTACK
    ATTACK_PARAMS --> SHUSH_ATTACK
    SHUSH_ATTACK --> ATTACKED_AUDIO
    
    ATTACKED_AUDIO --> DETECT_WM
    DETECT_WM --> DETECTOR_RESULT
    DETECTOR_RESULT --> CONFIDENCE_SCORES
    
    CONFIDENCE_SCORES --> SCORE_AGGREGATION
    SCORE_AGGREGATION --> STATISTICAL_ANALYSIS
    STATISTICAL_ANALYSIS --> ROBUSTNESS_METRICS
```

The attack simulation framework processes datasets like RAVDESS, applies various attack types with different intensity levels, and measures detection confidence to evaluate robustness.

**Sources:** [examples/attack_benchmarking_example.ipynb:1-2]()

### Attack Types and Parameters

The SHUSH attack implementation demonstrates the framework's capabilities:

- **Nano (n)**: `fraction=0.001` - Minimal audio masking
- **Small (s)**: `fraction=0.01` - Light audio manipulation  
- **Medium (m)**: `fraction=0.1` - Moderate audio degradation
- **Large (l)**: `fraction=0.3` - Severe audio masking

Benchmarking results show high robustness even under severe attacks, with mean confidence scores remaining above 0.69 for the most aggressive attacks.

**Sources:** [examples/attack_benchmarking_example.ipynb:1-2]()

## Model Architecture Customization

Advanced users can customize the SEANet architecture and message processing components for specific requirements.

### Architecture Extension Points

| Component | Customization | Implementation Location |
|-----------|---------------|-------------------------|
| Message Processing | Bit length, encoding | `MsgProcessor` class |
| SEANet Encoder | Architecture depth, channels | Model builder configurations |
| Detection Threshold | Confidence calibration | `message_threshold` parameter |
| Sample Rate Handling | Preprocessing pipeline | `julius` resampling components |

### Custom Model Loading

The model loading system supports custom checkpoints through the builder pattern:

```python
# Loading custom trained models
model = AudioSeal.load_generator("[OUTPUT_DIR]/generator_[suffix].pth", nbits=16)
detector = AudioSeal.load_detector("[OUTPUT_DIR]/detector_[suffix].pth", nbits=16)
```

Custom models must follow the checkpoint format produced by the conversion script at `src/scripts/checkpoints.py`.

**Sources:** [docs/TRAINING.md:96-113]()

## Performance Optimization

AudioSeal supports various optimization strategies for production deployment and research applications.

### Deployment Optimization Strategies

- **GPU Acceleration**: Models support CUDA acceleration for batch processing
- **Model Caching**: Intelligent caching system for repeated model loading
- **Batch Processing**: Support for processing multiple audio files simultaneously
- **Memory Management**: Efficient tensor handling for large audio datasets

### Multi-Channel Audio Handling

The system handles stereo audio through preprocessing, but training requires mono audio. Error handling for channel mismatches is implemented in the watermarking pipeline:

```
Error while watermarking audio: Given groups=1, weight of size [32, 1, 7], 
expected input[1, 2, 52324] to have 1 channels, but got 2 channels instead
```

**Sources:** [examples/attack_benchmarking_example.ipynb:1-2]()

## Integration Patterns

AudioSeal supports multiple integration patterns for different use cases.

### Research Integration

- **Jupyter Notebook**: Interactive experimentation and visualization
- **Dataset Integration**: Support for standard audio datasets (RAVDESS, VoxPopuli)
- **Benchmark Frameworks**: Automated robustness evaluation pipelines

### Production Integration  

- **HuggingFace Hub**: Model distribution and versioning
- **PyTorch Integration**: Native PyTorch tensor operations
- **Batch Processing**: Scalable audio processing workflows

### Custom Extension Points

Developers can extend AudioSeal through:

- Custom attack implementations in the attack framework
- New dataset formats through AudioCraft data loaders  
- Alternative architectures through the model builder system
- Custom evaluation metrics in benchmarking pipelines

**Sources:** [docs/TRAINING.md:1-130](), [examples/attack_benchmarking_example.ipynb:1-2]()

---

# Page: Training New Models

# Training New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRAINING.md](docs/TRAINING.md)
- [examples/BuildingCustomRecipe_ExampleNotebook.ipynb](examples/BuildingCustomRecipe_ExampleNotebook.ipynb)
- [src/scripts/checkpoints.py](src/scripts/checkpoints.py)

</details>



This document provides a complete guide for training custom AudioSeal watermarking models using the AudioCraft framework and Dora experimentation system. It covers the entire pipeline from dataset preparation through training to final model deployment.

For basic usage of pre-trained models, see [Basic Usage Examples](#3.1). For information about testing model robustness, see [Robustness and Attack Testing](#4.2).

## Prerequisites

Training AudioSeal models requires specific dependencies and system configuration to work properly with the AudioCraft training pipeline.

### AudioCraft Installation

AudioSeal training depends on AudioCraft version 1.4.0a1 or later. The recommended approach is to install AudioCraft from source to enable experimentation with different datasets and training recipes:

```bash
git clone https://github.com/facebookresearch/audiocraft.git
cd audiocraft
pip install -e .
```

### FFmpeg Dependency

FFmpeg (version <5.0.0) is mandatory for the training pipeline, as the AAC augmentation step depends on it:

```bash
sudo apt-get install ffmpeg
# Or using conda
conda install "ffmpeg<5" -c conda-forge
```

**Training Pipeline Dependencies**

```mermaid
graph TD
    PyTorch["PyTorch >=2.1.0"] --> AudioCraft["AudioCraft >=1.4.0a1"]
    TorchAudio["torchaudio >=2.1.0"] --> AudioCraft
    FFmpeg["ffmpeg <5.0.0"] --> AACProcess["AAC Augmentation"]
    AudioCraft --> Dora["Dora Experiment System"]
    AudioCraft --> DataPrep["Dataset Preparation"]
    AACProcess --> TrainingLoop["Training Loop"]
    Dora --> TrainingLoop
    DataPrep --> TrainingLoop
    TrainingLoop --> Checkpoints["Joint Checkpoints"]
```

Sources: [docs/TRAINING.md:3-19](docs/TRAINING.md:3-19)

## Dataset Preparation

AudioSeal training requires datasets to be processed in the AudioCraft format with proper manifest files and datasource configurations.

### VoxPopuli Dataset Setup

The paper uses the VoxPopuli dataset, which requires specific preparation steps:

```bash
# Download and segment raw audio
git clone https://github.com/facebookresearch/voxpopuli.git
cd voxpopuli
python -m voxpopuli.download_audios --root [ROOT] --subset 400k
python -m voxpopuli.get_unlabelled_data --root [ROOT] --subset 400k

# Create AudioCraft manifest
cd [PATH to audiocraft]
python -m audiocraft.data.audio_dataset [ROOT] egs/voxpopuli/data.jsonl.gz
```

### Datasource Configuration

Create a datasource definition file at `[audiocraft root]/configs/dset/audio/voxpopuli.yaml`:

| Configuration Key | Value | Purpose |
|-------------------|-------|---------|
| `max_sample_rate` | 16000 | Standardize sample rate for training |
| `max_channels` | 1 | Mono audio processing |
| `train` | egs/voxpopuli | Training data path |
| `valid` | egs/voxpopuli | Validation data path |
| `evaluate` | egs/voxpopuli | Evaluation data path |
| `generate` | egs/voxpopuli | Generation data path |

Sources: [docs/TRAINING.md:21-51](docs/TRAINING.md:21-51)

## Training Pipeline

The training system uses Dora for experiment management and parameter tuning, with AudioCraft providing the underlying training infrastructure.

### Basic Training Command

Test the training pipeline locally using the watermark robustness solver:

```bash
dora run solver=watermark/robustness dset=audio/example
```

For production training with custom datasets:

```bash
dora run solver=watermark/robustness dset=audio/voxpopuli
```

### Custom Configuration

Create a custom configuration file for SLURM clusters and custom output directories:

```yaml
# File: my_config.yaml
default:
  dora_dir: [DORA PATH]
  partitions:
    global: your_slurm_partitions
    team: your_slurm_partitions
  reference_dir: /tmp
```

Execute training with custom configuration:

```bash
AUDIOCRAFT_CONFIG=my_config.yaml dora run solver=watermark/robustness dset=audio/voxpopuli
```

**Dora Training Architecture**

```mermaid
graph TD
    DoraConfig["my_config.yaml"] --> DoraRun["dora run"]
    Solver["solver=watermark/robustness"] --> DoraRun
    Dataset["dset=audio/voxpopuli"] --> DoraRun
    DoraRun --> ExperimentID["[HASH-ID]"]
    ExperimentID --> CheckpointDir["[DORA_PATH]/xps/[HASH-ID]/"]
    CheckpointDir --> JointCheckpoint["checkpoint_XXX.th"]
    JointCheckpoint --> Generator["generator weights"]
    JointCheckpoint --> Detector["detector weights"]
    JointCheckpoint --> MsgProcessor["msg_processor weights"]
```

Sources: [docs/TRAINING.md:54-86](docs/TRAINING.md:54-86)

## Checkpoint Processing

Trained checkpoints contain jointly-trained generator and detector models that require post-processing for use with the AudioSeal API.

### Checkpoint Evaluation

Evaluate checkpoints with different bit configurations to select optimal models:

```bash
AUDIOCRAFT_CONFIG=my_config.yaml dora run solver=watermark/robustness execute_only=evaluate dset=audio/voxpopuli continue_from=[PATH_TO_THE_CHECKPOINT_FILE] +dummy_watermarker.nbits=16 seanet.detector.output_dim=32
```

### Checkpoint Conversion

The conversion script `src/scripts/checkpoints.py` extracts separate generator and detector models from joint training checkpoints.

```bash
python [AudioSeal path]/src/scripts/checkpoints.py --checkpoint=[PATH TO CHECKPOINT] --outdir=[OUTPUT_DIR] --suffix=[name of the new model]
```

**Checkpoint Conversion Process**

```mermaid
graph TD
    JointCheckpoint["checkpoint_XXX.th"] --> ConvertScript["checkpoints.py"]
    ConvertScript --> LoadCheckpoint["torch.load(checkpoint)"]
    LoadCheckpoint --> ExtractConfig["Extract infer_cfg"]
    LoadCheckpoint --> SplitLayers["Split model layers"]
    
    ExtractConfig --> GeneratorConfig["generator xp.cfg"]
    ExtractConfig --> DetectorConfig["detector xp.cfg"]
    
    SplitLayers --> DetectorLayers["layer.startswith('detector')"]
    SplitLayers --> GeneratorLayers["layer.startswith('generator')"]
    SplitLayers --> MsgProcessorLayer["msg_processor layer"]
    
    DetectorLayers --> DetectorModel["detector_ckpt['model']"]
    GeneratorLayers --> GeneratorModel["generator_ckpt['model']"]
    MsgProcessorLayer --> GeneratorModel
    
    GeneratorConfig --> GeneratorModel
    DetectorConfig --> DetectorModel
    
    GeneratorModel --> GeneratorFile["generator_[suffix].pth"]
    DetectorModel --> DetectorFile["detector_[suffix].pth"]
```

### Using Converted Models

The converted checkpoints can be used directly with the AudioSeal API:

```python
# Load generator
model = AudioSeal.load_generator("[OUTPUT_DIR]/generator_[suffix].pth", nbits=16)
watermark = model.get_watermark(wav, sr)

# Load detector  
detector = AudioSeal.load_detector("[OUTPUT_DIR]/detector_[suffix].pth", nbits=16)
result, message = detector(watermarked_audio, sr)
```

Sources: [docs/TRAINING.md:88-113](docs/TRAINING.md:88-113), [src/scripts/checkpoints.py:13-46](src/scripts/checkpoints.py:13-46)

## Reproducing HuggingFace Models

The repository provides the exact configuration grid used to train the official AudioSeal models available on HuggingFace Hub.

### Official Model Training Grid

The training configuration is available in AudioCraft's watermarking grid system:

```bash
AUDIOCRAFT_CONFIG=my_config.yaml AUDIOCRAFT_DSET=audio/voxpopuli dora grid watermarking.1315_kbits_seeds
```

This grid reproduces the checkpoints used in the ICML paper and available on HuggingFace as the official AudioSeal models.

**Model Training Components**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `seanet` | SEANet architecture parameters | Encoder/decoder structure |
| `channels` | Audio channel configuration | Mono processing |
| `dtype` | Data type precision | Training precision |
| `sample_rate` | Audio sample rate | 16kHz standardization |
| `dummy_watermarker.nbits` | Message bit length | 16-bit secret messages |
| `seanet.detector.output_dim` | Detector output dimension | 32 dimensions |

Sources: [docs/TRAINING.md:115-121](docs/TRAINING.md:115-121), [src/scripts/checkpoints.py:18-24](src/scripts/checkpoints.py:18-24)

## Troubleshooting

### FFmpeg Format Issues

If you encounter "Unsupported formats" errors on Linux, the ffmpeg installation may be conflicting with other backends:

```bash
LD_LIBRARY_PATH=$CONDA_PREFIX/lib:$LD_LIBRARY_PATH AUDIOCRAFT_DORA_DIR=my_config.yaml [dora run/grid command]
```

This explicitly instructs Dora to use the ffmpeg libraries installed in your conda environment.

### Common Training Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| "Unsupported formats" | FFmpeg backend conflicts | Set `LD_LIBRARY_PATH` explicitly |
| Training loop failure | Missing ffmpeg <5.0.0 | Install correct ffmpeg version |
| SLURM job failures | Incorrect partition config | Verify partition names in config |
| Checkpoint loading errors | Mismatched model parameters | Check nbits and output_dim settings |

Sources: [docs/TRAINING.md:123-129](docs/TRAINING.md:123-129)

---

# Page: Robustness and Attack Testing

# Robustness and Attack Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/attack_benchmarking_example.ipynb](examples/attack_benchmarking_example.ipynb)
- [examples/attacks.py](examples/attacks.py)

</details>



This document covers how to evaluate the robustness of AudioSeal watermarks against various audio attacks and manipulations. It explains the attack testing framework, available attack implementations, and benchmarking methodologies for measuring watermark detection performance under adversarial conditions.

For basic watermarking and detection usage, see [Getting Started Guide](#3). For information about training custom models that may be more robust to specific attacks, see [Training New Models](#4.1).

## Attack Testing Framework Overview

AudioSeal provides a comprehensive framework for testing watermark robustness through the `AudioEffects` class, which implements various audio manipulations that could potentially remove or degrade embedded watermarks. The testing framework follows a pipeline where original audio is watermarked, attacked, and then evaluated for watermark detection confidence.

```mermaid
graph TD
    A["Original Audio"] --> B["generate_watermark_audio()"]
    B --> C["Watermarked Audio"]
    C --> D["AudioEffects.attack_method()"]
    D --> E["Attacked Audio"]
    E --> F["detect_watermark_audio()"]
    F --> G["Detection Confidence Score"]
    
    H["Attack Parameters"] --> D
    I["Sample Rate"] --> B
    I --> F
    J["Secret Message"] --> B
    
    subgraph "Attack Types"
        K["Speed Changes"]
        L["Noise Addition"]
        M["Frequency Filtering"]
        N["Resampling"]
        O["Echo/Reverb"]
        P["Volume Changes"]
        Q["Audio Masking"]
    end
    
    H --> K
    H --> L
    H --> M
    H --> N
    H --> O
    H --> P
    H --> Q
```

Sources: [examples/attacks.py:1-297](), [examples/attack_benchmarking_example.ipynb:1-end]()

## Available Audio Attacks

The `AudioEffects` class provides a comprehensive set of static methods for testing watermark robustness. Each attack method accepts a tensor, optional parameters, and returns the modified audio with optional mask handling.

| Attack Method | Purpose | Key Parameters | Expected Impact |
|---------------|---------|----------------|-----------------|
| `speed()` | Tempo changes | `speed_range=(0.5,1.5)` | Temporal distortion |
| `updownresample()` | Resampling artifacts | `intermediate_freq=32000` | Frequency aliasing |
| `echo()` | Reverb/echo effects | `volume_range`, `duration_range` | Temporal smearing |
| `random_noise()` | Gaussian noise | `noise_std=0.001` | SNR degradation |
| `pink_noise()` | Colored noise | `noise_std=0.01` | Spectral masking |
| `lowpass_filter()` | High-frequency removal | `cutoff_freq=5000` | Bandwidth reduction |
| `highpass_filter()` | Low-frequency removal | `cutoff_freq=500` | Bandwidth reduction |
| `bandpass_filter()` | Frequency band isolation | `cutoff_freq_low`, `cutoff_freq_high` | Spectral limitation |
| `smooth()` | Moving average | `window_size_range=(2,10)` | Temporal smoothing |
| `boost_audio()` | Volume increase | `amount=20` | Dynamic range change |
| `duck_audio()` | Volume decrease | `amount=20` | Dynamic range change |
| `shush()` | Audio masking | `fraction=0.001` | Temporal occlusion |
| `identity()` | No modification | None | Baseline control |

Sources: [examples/attacks.py:42-297]()

## Attack Implementation Architecture

The attack system uses a consistent interface pattern where each method can handle both tensor-only and tensor-with-mask operations, enabling compatibility with different AudioSeal configurations.

```mermaid
graph LR
    A["audio_effect_return()"] --> B["Return Logic"]
    
    subgraph "AudioEffects Class"
        C["speed()"]
        D["updownresample()"]
        E["echo()"]
        F["random_noise()"]
        G["pink_noise()"]
        H["lowpass_filter()"]
        I["highpass_filter()"]
        J["bandpass_filter()"]
        K["smooth()"]
        L["boost_audio()"]
        M["duck_audio()"]
        N["shush()"]
        O["identity()"]
    end
    
    C --> A
    D --> A
    E --> A
    F --> A
    G --> A
    H --> A
    I --> A
    J --> A
    K --> A
    L --> A
    M --> A
    N --> A
    O --> A
    
    subgraph "External Dependencies"
        P["julius.resample_frac()"]
        Q["julius.fft_conv1d()"]
        R["julius.lowpass_filter()"]
        S["julius.highpass_filter()"]
        T["julius.bandpass_filter()"]
        U["torch.randn_like()"]
        V["generate_pink_noise()"]
    end
    
    C --> P
    E --> Q
    H --> R
    I --> S
    J --> T
    F --> U
    G --> V
```

Sources: [examples/attacks.py:32-40](), [examples/attacks.py:42-297]()

## Benchmarking Workflow

The attack benchmarking process follows a systematic evaluation pipeline that processes datasets, applies attacks with various parameters, and measures detection performance.

```mermaid
flowchart TD
    A["Dataset Loading"] --> B["RAVDESS Audio Files"]
    B --> C["load_audio_file()"]
    C --> D["Audio Tensor + Sample Rate"]
    
    D --> E["generate_watermark_audio()"]
    E --> F["AudioSeal.load_generator()"]
    F --> G["Watermarked Audio"]
    
    G --> H["Attack Application"]
    H --> I["AudioEffects.shush()"]
    I --> J["Multiple Fraction Values"]
    J --> K["0.001, 0.01, 0.1, 0.3"]
    
    K --> L["detect_watermark_audio()"]
    L --> M["AudioSeal.load_detector()"]
    M --> N["Detection Confidence"]
    
    N --> O["Results Collection"]
    O --> P["DataFrame Storage"]
    P --> Q["Statistical Analysis"]
    
    subgraph "Attack Parameters"
        R["fraction=0.001 (n)"]
        S["fraction=0.01 (s)"]
        T["fraction=0.1 (m)"]
        U["fraction=0.3 (l)"]
    end
    
    J --> R
    J --> S
    J --> T
    J --> U
```

Sources: [examples/attack_benchmarking_example.ipynb:1-end]()

## Key Implementation Functions

The benchmarking framework relies on three core helper functions that integrate AudioSeal models with attack testing:

### Audio Loading and Processing

```python
def load_audio_file(file_path: str) -> Optional[Tuple[torch.Tensor, int]]
```

Loads audio files using `torchaudio.load()` with error handling for various audio formats and channel configurations.

### Watermark Generation

```python
def generate_watermark_audio(tensor: torch.Tensor, sample_rate: int) -> Optional[torch.Tensor]
```

Applies watermarking using the loaded `AudioSeal` generator model with a predefined secret message and alpha parameter.

### Detection Evaluation

```python
def detect_watermark_audio(tensor: torch.Tensor, sample_rate: int, message_threshold: float = 0.50) -> Optional[float]
```

Measures watermark detection confidence using the `AudioSeal` detector, returning float confidence scores for statistical analysis.

Sources: [examples/attack_benchmarking_example.ipynb:100-150]()

## Evaluation Metrics and Analysis

The benchmarking system produces quantitative robustness metrics by measuring detection confidence across attack parameter ranges. Results are typically analyzed using statistical descriptives including mean confidence, standard deviation, and confidence distribution percentiles.

### SHUSH Attack Results Example

For the `shush()` attack with varying fraction parameters on the RAVDESS dataset, typical results show:

| Attack Level | Fraction | Mean Confidence | Std Dev | Min Confidence |
|--------------|----------|-----------------|---------|----------------|
| n (minimal) | 0.001 | 0.9989 | 0.0001 | 0.9961 |
| s (small) | 0.01 | 0.9903 | 0.0003 | 0.9870 |
| m (medium) | 0.1 | 0.9004 | 0.0008 | 0.8761 |
| l (large) | 0.3 | 0.6997 | 0.0005 | 0.6954 |

This demonstrates AudioSeal's robustness even under aggressive temporal masking attacks, maintaining above-threshold detection confidence across all tested parameter ranges.

Sources: [examples/attack_benchmarking_example.ipynb:280-end]()

## Advanced Attack Customization

### Pink Noise Generation

The framework includes a custom pink noise generator using the Voss-McCartney algorithm for realistic background noise simulation:

```python
def generate_pink_noise(length: int) -> torch.Tensor
```

This produces 1/f spectral characteristics that better simulate real-world audio interference compared to white noise.

### Parameterized Attack Ranges

Most attack methods support randomized parameter ranges to test robustness across parameter distributions rather than fixed values. For example, `speed()` uses `speed_range=(0.5, 1.5)` to randomly sample tempo changes, and `echo()` varies both `volume_range` and `duration_range` parameters.

### Mask-Aware Processing

All attack methods support optional mask parameters through the `audio_effect_return()` helper function, enabling compatibility with masked audio processing workflows where certain audio regions should be preserved or differently processed.

Sources: [examples/attacks.py:18-29](), [examples/attacks.py:32-40](), [examples/attacks.py:89-139]()

---

# Page: Internal Architecture Details

# Internal Architecture Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/audioseal/libs/audiocraft/modules/conv.py](src/audioseal/libs/audiocraft/modules/conv.py)
- [src/audioseal/libs/audiocraft/modules/lstm.py](src/audioseal/libs/audiocraft/modules/lstm.py)
- [src/audioseal/libs/audiocraft/modules/seanet.py](src/audioseal/libs/audiocraft/modules/seanet.py)

</details>



This document provides deep technical details about the SEANet (Sound Enhancement Audio Net) architecture that forms the core of AudioSeal's watermarking system. It covers the internal components, data flow, and implementation details of the neural network architecture used for both watermark generation and detection.

For information about the high-level AudioSeal API and model classes, see [Watermark Generator and Detector Models](#2.1). For details about model loading and configuration, see [Model Loading System](#2.2) and [Model Builder and Configuration](#2.3).

## SEANet Architecture Overview

The SEANet architecture consists of encoder-decoder pairs that transform audio signals through a learned latent representation. The system uses convolutional neural networks with residual connections, optional LSTM layers, and sophisticated padding schemes to handle audio data efficiently.

```mermaid
graph TD
    Input["Audio Input<br/>(B, C, T)"] --> Encoder["SEANetEncoder<br/>seanet.py:125"]
    Encoder --> Latent["Latent Representation<br/>(B, D, T')"]
    Latent --> Decoder["SEANetDecoder<br/>seanet.py:301"]
    Decoder --> Output["Audio Output<br/>(B, C, T)"]
    
    subgraph "Encoder Components"
        InitConv["Initial Conv<br/>StreamableConv1d"]
        ResBlocks["Residual Blocks<br/>SEANetResnetBlock"]
        DownConv["Downsampling Convs<br/>ratios=[8,5,4,2]"]
        OptLSTM["Optional LSTM<br/>StreamableLSTM"]
        FinalConv["Final Conv<br/>to dimension"]
    end
    
    subgraph "Decoder Components"
        InitDecConv["Initial Conv<br/>from dimension"]
        OptDecLSTM["Optional LSTM<br/>StreamableLSTM"]
        UpConv["Upsampling Convs<br/>ratios=[8,5,4,2]"]
        DecResBlocks["Residual Blocks<br/>SEANetResnetBlock"]
        FinalDecConv["Final Conv<br/>to channels"]
    end
    
    Encoder --> InitConv
    InitConv --> ResBlocks
    ResBlocks --> DownConv
    DownConv --> OptLSTM
    OptLSTM --> FinalConv
    
    InitDecConv --> OptDecLSTM
    OptDecLSTM --> UpConv
    UpConv --> DecResBlocks
    DecResBlocks --> FinalDecConv
    FinalDecConv --> Decoder
```

**Sources:** [src/audioseal/libs/audiocraft/modules/seanet.py:96-426]()

## Core SEANet Components

### SEANetEncoder

The `SEANetEncoder` class transforms input audio into a compressed latent representation through a series of convolutional layers with progressively increasing receptive fields.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Initial Conv | Maps input channels to base filters | `kernel_size=7`, `n_filters=32` |
| Residual Blocks | Feature extraction with skip connections | `n_residual_layers=3` per stage |
| Downsampling | Temporal compression | `ratios=[8,5,4,2]` (reversed) |
| Optional LSTM | Sequential modeling | `lstm=0` (disabled by default) |
| Final Conv | Maps to target dimension | `dimension=128` |

The encoder applies downsampling ratios in reverse order, with a total hop length of `np.prod(ratios) = 320` samples. Each downsampling stage doubles the number of channels while reducing the temporal dimension.

**Sources:** [src/audioseal/libs/audiocraft/modules/seanet.py:96-237]()

### SEANetDecoder

The `SEANetDecoder` performs the inverse operation, reconstructing audio from the latent representation through upsampling and residual processing.

```mermaid
graph LR
    LatentIn["Latent Input<br/>(B, dimension, T')"] --> InitConv["Initial Conv<br/>dimension → mult*n_filters"]
    InitConv --> LSTM["Optional LSTM<br/>StreamableLSTM"]
    
    subgraph "Upsampling Stages"
        Stage1["Stage 1<br/>ratio=8"]
        Stage2["Stage 2<br/>ratio=5"] 
        Stage3["Stage 3<br/>ratio=4"]
        Stage4["Stage 4<br/>ratio=2"]
    end
    
    LSTM --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    
    subgraph "Per-Stage Processing"
        UpConv["StreamableConvTranspose1d<br/>stride=ratio"]
        ResBlocks["n_residual_layers<br/>SEANetResnetBlock"]
    end
    
    Stage4 --> FinalConv["Final Conv<br/>n_filters → channels"]
    FinalConv --> AudioOut["Audio Output<br/>(B, channels, T)"]
```

Each upsampling stage halves the channel count while doubling the temporal resolution. The decoder applies residual blocks after each upsampling operation to refine the reconstructed features.

**Sources:** [src/audioseal/libs/audiocraft/modules/seanet.py:270-426]()

### SEANetEncoderKeepDimension

This variant of `SEANetEncoder` maintains the same output temporal dimension as the input through an additional transposed convolution layer.

```python
# Key difference: adds reverse convolution
self.reverse_convolution = nn.ConvTranspose1d(
    in_channels=self.dimension,
    out_channels=self.output_dim,
    kernel_size=math.prod(self.ratios),  # 320
    stride=math.prod(self.ratios),       # 320
    padding=0,
)
```

The forward pass applies the standard SEANet encoding followed by the reverse convolution to restore the original temporal resolution.

**Sources:** [src/audioseal/libs/audiocraft/modules/seanet.py:239-268]()

### SEANetResnetBlock

The residual blocks provide the core feature transformation within each stage of the encoder and decoder.

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `kernel_sizes` | Conv kernel sizes | `[3, 1]` |
| `dilations` | Dilation factors | `[1, 1]` |
| `compress` | Channel reduction factor | `2` |
| `true_skip` | Use identity vs conv skip | `True` |

The block applies two convolutions with ELU activation, reducing channels by the `compress` factor in the hidden layer. The skip connection can be either identity (when `true_skip=True`) or a 1x1 convolution.

**Sources:** [src/audioseal/libs/audiocraft/modules/seanet.py:22-94]()

## Convolution Infrastructure

### StreamableConv1d and StreamableConvTranspose1d

These classes provide the core convolution operations with sophisticated padding handling for both causal and non-causal processing.

```mermaid
graph TD
    Input["Input Tensor<br/>(B, C, T)"] --> PadCalc["Calculate Padding<br/>kernel_size - stride"]
    PadCalc --> CausalCheck{"causal=True?"}
    
    CausalCheck -->|Yes| LeftPad["Left Padding<br/>pad1d(padding_total, extra)"]
    CausalCheck -->|No| AsymPad["Asymmetric Padding<br/>pad1d(left, right+extra)"]
    
    LeftPad --> NormConv["NormConv1d<br/>conv.py:119"]
    AsymPad --> NormConv
    
    subgraph "Normalization Options"
        None["none"]
        WeightNorm["weight_norm"]
        SpectralNorm["spectral_norm"] 
        TimeGroupNorm["time_group_norm"]
    end
    
    NormConv --> Output["Output Tensor"]
```

The padding calculation ensures that the output length is predictable and that information is preserved across encode-decode cycles. Extra padding is added to handle cases where the input length is not perfectly divisible by the stride.

**Sources:** [src/audioseal/libs/audiocraft/modules/conv.py:216-338]()

### Padding and Normalization

The convolution infrastructure supports multiple normalization schemes and padding modes:

- **Normalization**: `none`, `weight_norm`, `spectral_norm`, `time_group_norm`
- **Padding modes**: `reflect`, `constant`, `replicate`
- **Causal support**: Left-only padding for causal convolutions

The `pad1d` function handles reflect padding on small inputs by adding extra zero padding when necessary.

**Sources:** [src/audioseal/libs/audiocraft/modules/conv.py:25-117]()

## LSTM Integration

### StreamableLSTM

The `StreamableLSTM` class provides recurrent processing that integrates seamlessly with the convolutional architecture.

```python
def forward(self, x):
    x = x.permute(2, 0, 1)  # (B, C, T) -> (T, B, C)
    y, _ = self.lstm(x)     # Apply LSTM
    if self.skip:
        y = y + x           # Residual connection
    y = y.permute(1, 2, 0)  # (T, B, C) -> (B, C, T)
    return y
```

The LSTM expects time-first layout `(T, B, C)` but the rest of the architecture uses channel-first `(B, C, T)`, so permutations are applied before and after processing. The optional skip connection adds the input to the LSTM output for residual learning.

**Sources:** [src/audioseal/libs/audiocraft/modules/lstm.py:12-29]()

## Detailed Architecture Data Flow

```mermaid
flowchart TD
    AudioIn["Audio Input<br/>(batch, 1, samples)"] --> InitConv["StreamableConv1d<br/>1 → 32 channels<br/>kernel=7"]
    
    subgraph "Encoder Stages"
        direction TB
        E1["Stage 1: ratio=8<br/>3 ResBlocks + Downsample<br/>32 → 64 channels"]
        E2["Stage 2: ratio=5<br/>3 ResBlocks + Downsample<br/>64 → 128 channels"]
        E3["Stage 3: ratio=4<br/>3 ResBlocks + Downsample<br/>128 → 256 channels"] 
        E4["Stage 4: ratio=2<br/>3 ResBlocks + Downsample<br/>256 → 512 channels"]
        E1 --> E2 --> E3 --> E4
    end
    
    InitConv --> E1
    E4 --> LSTMEnc["Optional LSTM<br/>512 channels<br/>num_layers=lstm"]
    LSTMEnc --> FinalEnc["Final Conv<br/>512 → dimension<br/>kernel=7"]
    
    FinalEnc --> Latent["Latent Space<br/>(batch, dimension, T/320)"]
    
    Latent --> InitDec["Initial Conv<br/>dimension → 512<br/>kernel=7"]
    InitDec --> LSTMDec["Optional LSTM<br/>512 channels"]
    
    subgraph "Decoder Stages"
        direction TB
        D1["Stage 1: ratio=8<br/>Upsample + 3 ResBlocks<br/>512 → 256 channels"]
        D2["Stage 2: ratio=5<br/>Upsample + 3 ResBlocks<br/>256 → 128 channels"]
        D3["Stage 3: ratio=4<br/>Upsample + 3 ResBlocks<br/>128 → 64 channels"]
        D4["Stage 4: ratio=2<br/>Upsample + 3 ResBlocks<br/>64 → 32 channels"]
        D1 --> D2 --> D3 --> D4
    end
    
    LSTMDec --> D1
    D4 --> FinalDec["Final Conv<br/>32 → 1 channel<br/>kernel=7"]
    FinalDec --> AudioOut["Audio Output<br/>(batch, 1, samples)"]
    
    subgraph "ResBlock Detail"
        ResIn["Input"] --> Act1["ELU"] 
        Act1 --> Conv1["Conv: dim → dim//2<br/>kernel=3, dilation=1"]
        Conv1 --> Act2["ELU"]
        Act2 --> Conv2["Conv: dim//2 → dim<br/>kernel=1, dilation=1"]
        Conv2 --> Add["Add"]
        ResIn --> Skip["Skip Connection<br/>(Identity or Conv1x1)"]
        Skip --> Add
        Add --> ResOut["Output"]
    end
```

The complete architecture transforms audio through 4 downsampling stages (total compression ratio of 320), processes the compressed representation optionally through LSTM layers, then reconstructs through 4 corresponding upsampling stages. Each stage contains multiple residual blocks that provide local feature refinement while maintaining gradient flow through skip connections.

**Sources:** [src/audioseal/libs/audiocraft/modules/seanet.py:125-426](), [src/audioseal/libs/audiocraft/modules/conv.py:216-338](), [src/audioseal/libs/audiocraft/modules/lstm.py:12-29]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [src/audioseal/py.typed](src/audioseal/py.typed)

</details>



This document provides a comprehensive guide for developers who want to contribute to the AudioSeal project. It covers development environment setup, code quality standards, testing procedures, and the contribution workflow. This page serves as the entry point for development-related information.

For specific setup instructions, see [Development Environment Setup](#5.1). For detailed testing procedures, see [Testing Framework](#5.2). For automated workflows and quality assurance, see [CI/CD and Quality Assurance](#5.3).

## Development Workflow Overview

AudioSeal follows a standard GitHub-based contribution workflow with automated quality assurance and comprehensive testing. The project emphasizes code quality through multiple automated tools and maintains compatibility across multiple Python versions.

### Development Tools and Configuration

The project uses a modern Python development stack configured through `pyproject.toml`. The core development dependencies include code formatting, linting, type checking, and testing tools.

```mermaid
graph TD
    DEV["Developer Environment"] --> TOOLS["Development Tools"]
    
    TOOLS --> BLACK["black<br/>Code Formatter"]
    TOOLS --> ISORT["isort<br/>Import Sorter"] 
    TOOLS --> FLAKE8["flake8<br/>Style Linter"]
    TOOLS --> MYPY["mypy<br/>Type Checker"]
    TOOLS --> PYTEST["pytest<br/>Test Runner"]
    TOOLS --> PRECOMMIT["pre-commit<br/>Git Hooks"]
    
    BLACK --> PYPROJECT["pyproject.toml<br/>[tool.black]"]
    ISORT --> PYPROJECT_ISORT["pyproject.toml<br/>[tool.isort]"]
    FLAKE8 --> PYPROJECT_FLAKE8["pyproject.toml<br/>[tool.flake8]"]
    MYPY --> PYPROJECT_MYPY["pyproject.toml<br/>[tool.mypy]"]
    PYTEST --> PYPROJECT_PYTEST["pyproject.toml<br/>[tool.pytest.ini_options]"]
    
    PYPROJECT --> CONFIG["Unified Configuration"]
    PYPROJECT_ISORT --> CONFIG
    PYPROJECT_FLAKE8 --> CONFIG
    PYPROJECT_MYPY --> CONFIG
    PYPROJECT_PYTEST --> CONFIG
    
    CONFIG --> QUALITY["Code Quality Assurance"]
```

**Development Tool Configuration Flow**

Sources: [pyproject.toml:32-41](), [pyproject.toml:46-84]()

### Core Dependencies and Requirements

The project maintains minimal core dependencies while providing comprehensive development tooling. The core runtime dependencies are kept lightweight to ensure broad compatibility.

| Dependency Category | Components | Purpose |
|-------------------|------------|---------|
| **Core Runtime** | `torch>=1.13.0`, `numpy`, `omegaconf`, `julius` | Essential functionality |
| **Development** | `black`, `isort`, `flake8`, `mypy`, `pre-commit`, `pytest` | Code quality and testing |
| **Optional Dev** | `func_argparse`, `torchaudio`, `soundfile` | Extended functionality |

The project supports Python 3.8+ and maintains compatibility with PyTorch 1.13.0 and later versions. Type checking is enabled through the `py.typed` marker file.

Sources: [pyproject.toml:9](), [pyproject.toml:20-25](), [pyproject.toml:32-41](), [src/audioseal/py.typed:1]()

## Contribution Process

The contribution workflow follows GitHub best practices with specific requirements for code quality and testing. Contributors must complete a Contributor License Agreement (CLA) before their pull requests can be accepted.

```mermaid
flowchart TD
    FORK["Fork Repository"] --> BRANCH["Create Feature Branch"]
    BRANCH --> DEVELOP["Implement Changes"]
    
    DEVELOP --> PRECOMMIT["pre-commit Hooks"]
    PRECOMMIT --> BLACK_CHECK["black --check"]
    PRECOMMIT --> ISORT_CHECK["isort --check"]
    PRECOMMIT --> MYPY_CHECK["mypy src/"]
    
    BLACK_CHECK --> TESTS["Run Tests"]
    ISORT_CHECK --> TESTS
    MYPY_CHECK --> TESTS
    
    TESTS --> PYTEST_RUN["pytest tests/"]
    PYTEST_RUN --> PR["Create Pull Request"]
    
    PR --> PR_TEMPLATE["Fill PR Template<br/>(.github/pull_request_template.md)"]
    PR_TEMPLATE --> CLA["Complete CLA"]
    CLA --> REVIEW["Code Review"]
    
    REVIEW --> CI["GitHub Actions CI"]
    CI --> MERGE["Merge to main"]
```

**Contribution Workflow with Quality Gates**

### Pull Request Requirements

Every pull request must include specific information following the established template:

- **Why**: Justification for the feature or change
- **How**: Technical implementation details
- **Test plan**: Comprehensive testing approach with reproducible commands

Contributors must ensure their code passes all automated checks including linting, type checking, and the complete test suite.

Sources: [CONTRIBUTING.md:40-50](), [.github/pull_request_template.md:1-13]()

## Code Quality Standards

AudioSeal enforces strict code quality standards through automated tools configured in `pyproject.toml`. The configuration balances strict quality requirements with practical development needs.

### Linting and Formatting Configuration

```mermaid
graph LR
    SOURCE["Source Code"] --> TOOLS["Quality Tools"]
    
    subgraph TOOLS["Quality Assurance Tools"]
        BLACK_TOOL["black<br/>Line Length: Default<br/>Profile: black"]
        ISORT_TOOL["isort<br/>Profile: black<br/>Import Sorting"]
        FLAKE8_TOOL["flake8<br/>Ignore: E, Y<br/>Per-file ignores"]
        MYPY_TOOL["mypy<br/>Python 3.8<br/>Lenient Config"]
    end
    
    SOURCE --> BLACK_TOOL
    SOURCE --> ISORT_TOOL
    SOURCE --> FLAKE8_TOOL
    SOURCE --> MYPY_TOOL
    
    BLACK_TOOL --> FORMATTED["Formatted Code"]
    ISORT_TOOL --> SORTED["Sorted Imports"]
    FLAKE8_TOOL --> LINTED["Style Compliant"]
    MYPY_TOOL --> TYPED["Type Checked"]
```

**Code Quality Tool Pipeline**

The project uses coordinated configurations to ensure consistency:

- **Black**: Automatic code formatting with default settings
- **isort**: Import sorting with black profile for consistency  
- **flake8**: Style linting with specific ignores for black compatibility
- **mypy**: Type checking with lenient settings for practical development

Sources: [pyproject.toml:46-68]()

### Type Checking Configuration

The project includes comprehensive type checking configuration while maintaining developer productivity. The `mypy` configuration is designed to catch important type issues without being overly restrictive:

```python
# Key mypy settings from pyproject.toml
disable_error_code = "type-abstract,typeddict-unknown-key"
disallow_untyped_calls = false
ignore_missing_imports = true
python_version = 3.8
exclude = ["src/audiocraft", "examples"]
```

The presence of `py.typed` indicates the package supports type checking for users of the library.

Sources: [pyproject.toml:55-67](), [src/audioseal/py.typed:1]()

## Testing Configuration

The project uses `pytest` with comprehensive configuration for reliable testing across different environments. The testing setup includes specific filters for common warnings and exclusions for example code.

### Test Execution Environment

| Configuration | Value | Purpose |
|--------------|--------|---------|
| **Minimum pytest** | 7.1 | Modern pytest features |
| **Test paths** | `tests/` | Centralized test location |
| **Exclusions** | `examples/*` | Skip example notebooks |
| **Warning filters** | Multiple deprecation ignores | Clean test output |

The test configuration handles common deprecation warnings from dependencies while maintaining strict testing standards for the core codebase.

Sources: [pyproject.toml:69-84]()

## Legal and Community Standards

AudioSeal operates under the MIT License and follows Meta's open source community standards. All contributors must:

1. **Complete the CLA**: Required for all Meta open source projects
2. **Follow the Code of Conduct**: Inclusive and respectful community participation  
3. **Adhere to licensing**: All contributions licensed under MIT

The project maintains active issue tracking on GitHub and encourages clear, reproducible bug reports with sufficient detail for investigation.

Sources: [CONTRIBUTING.md:51-56](), [LICENSE:1-22](), [CODE_OF_CONDUCT.md:1-80]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [src/audioseal/py.typed](src/audioseal/py.typed)

</details>



This document provides comprehensive guidance for setting up a development environment for the AudioSeal audio watermarking system. It covers dependency installation, development tooling configuration, and code quality enforcement mechanisms required for contributing to the project.

For information about running tests after environment setup, see [Testing Framework](#5.2). For details about automated workflows and continuous integration, see [CI/CD and Quality Assurance](#5.3).

## System Requirements

AudioSeal requires Python 3.8 or higher and PyTorch 1.13.0 or later. The development environment includes additional tools for code quality, testing, and pre-commit validation.

### Python Version Compatibility

| Component | Minimum Version | Configuration Source |
|-----------|----------------|---------------------|
| Python | 3.8 | [pyproject.toml:9]() |
| PyTorch | 1.13.0 | [pyproject.toml:24]() |
| MyPy Target | 3.8 | [pyproject.toml:61]() |

Sources: [pyproject.toml:9](), [pyproject.toml:24](), [pyproject.toml:61]()

## Core Dependencies Architecture

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        numpy["numpy<br/>Numerical Computing"]
        omegaconf["omegaconf<br/>Configuration Management"]
        julius["julius<br/>Audio Processing"]
        torch["torch>=1.13.0<br/>Deep Learning Framework"]
    end
    
    subgraph "Development Dependencies"
        pytest["pytest<br/>Testing Framework"]
        mypy["mypy<br/>Type Checking"]
        black["black<br/>Code Formatting"]
        isort["isort<br/>Import Sorting"]
        flake8["flake8<br/>Linting"]
        precommit["pre-commit<br/>Git Hook Management"]
    end
    
    subgraph "Optional Dependencies"
        fire["fire<br/>CLI Generation"]
        torchaudio["torchaudio<br/>Audio I/O"]
        soundfile["soundfile<br/>Audio File Handling"]
        huggingface_hub["huggingface_hub<br/>Model Repository"]
    end
    
    subgraph "Build System"
        flit["flit_core<br/>Package Builder"]
        setuptools["setuptools<br/>Package Tools"]
        wheel["wheel<br/>Distribution Format"]
    end
    
    torch --> numpy
    julius --> torch
    pytest --> torch
    mypy --> torch
    
    style numpy fill:#f9f9f9
    style torch fill:#f9f9f9
    style pytest fill:#f0f8ff
    style black fill:#f0f8ff
```

**Development Dependency Resolution Flow**

This diagram shows the relationship between core runtime dependencies and development tools. The `torch` dependency serves as the foundation for both the core AudioSeal functionality and the testing infrastructure.

Sources: [pyproject.toml:20-25](), [requirements-dev.txt:1-12](), [pyproject.toml:32-41]()

## Development Tools Configuration

```mermaid
flowchart TD
    subgraph "pyproject.toml Configuration"
        flake8_config["[tool.flake8]<br/>extend_ignore = E, Y<br/>per-file-ignores"]
        isort_config["[tool.isort]<br/>profile = black"]
        mypy_config["[tool.mypy]<br/>python_version = 3.8<br/>ignore_missing_imports = true"]
        pytest_config["[tool.pytest.ini_options]<br/>testpaths = tests<br/>filterwarnings"]
    end
    
    subgraph "Pre-commit Hooks"
        trailing_ws["trailing-whitespace<br/>check-ast<br/>check-merge-conflict"]
        black_hook["black<br/>Code Formatting"]
        isort_hook["isort<br/>Import Sorting"]
        prettier["prettier<br/>Markdown/YAML Formatting"]
        mypy_hook["mypy<br/>Type Checking"]
    end
    
    subgraph "Quality Gates"
        code_quality["Code Quality Enforcement"]
        type_safety["Type Safety Validation"]
        format_consistency["Format Consistency"]
    end
    
    flake8_config --> code_quality
    black_hook --> format_consistency
    isort_hook --> format_consistency
    mypy_config --> type_safety
    mypy_hook --> type_safety
    
    trailing_ws --> code_quality
    prettier --> format_consistency
```

**Tool Integration and Configuration Pipeline**

This diagram illustrates how development tools are configured through `pyproject.toml` and `.pre-commit-config.yaml` to enforce code quality standards before commits are accepted.

Sources: [pyproject.toml:46-84](), [.pre-commit-config.yaml:1-36]()

## Environment Setup Process

### 1. Clone and Navigate to Repository

```bash
git clone https://github.com/facebookresearch/audioseal
cd audioseal
```

### 2. Install Development Dependencies

#### Option A: Using pip with development extras
```bash
pip install -e ".[dev]"
```

#### Option B: Using separate development requirements
```bash
pip install -r requirements-dev.txt
pip install -e .
```

The development extras configuration includes all necessary tools for contributing to the project.

Sources: [pyproject.toml:32-41](), [requirements-dev.txt:1-12]()

### 3. Pre-commit Hook Installation

```bash
pre-commit install
```

This installs Git hooks that automatically run code quality checks before each commit. The hooks are configured in [.pre-commit-config.yaml:1-36]() and include:

| Hook | Purpose | Configuration |
|------|---------|---------------|
| `trailing-whitespace` | Remove trailing spaces | [.pre-commit-config.yaml:8]() |
| `check-ast` | Validate Python syntax | [.pre-commit-config.yaml:9]() |
| `black` | Code formatting | [.pre-commit-config.yaml:18]() |
| `isort` | Import sorting | [.pre-commit-config.yaml:23]() |
| `mypy` | Type checking | [.pre-commit-config.yaml:34]() |
| `prettier` | Markdown/YAML formatting | [.pre-commit-config.yaml:29]() |

Sources: [.pre-commit-config.yaml:5-36]()

## Code Quality Tool Configuration

### Black Configuration
Black uses default settings with integration through isort. The `isort` profile is set to `"black"` in [pyproject.toml:53]() to ensure compatibility.

### Flake8 Configuration
Flake8 ignores certain error codes to work harmoniously with Black:
- `extend_ignore = ["E", "Y"]` in [pyproject.toml:47]()
- Special handling for `__init__.py` files in [pyproject.toml:49]()

### MyPy Configuration
Type checking is configured with relaxed settings for development convenience:
- `ignore_missing_imports = true` in [pyproject.toml:60]() 
- Excludes `src/audiocraft` and `examples` directories in [pyproject.toml:67]()
- Targets Python 3.8 compatibility in [pyproject.toml:61]()

### Pytest Configuration
Test configuration includes warning filters and path specifications:
- Test discovery in `testpaths = ["tests"]` in [pyproject.toml:71]()
- Extensive warning filters for third-party library warnings in [pyproject.toml:72-80]()

Sources: [pyproject.toml:46-84]()

## Type Safety Infrastructure

The project includes a `py.typed` marker file at [src/audioseal/py.typed:1]() indicating that the package supports type checking. This enables external tools and IDEs to provide type hints and validation when using AudioSeal as a dependency.

The type system configuration supports:
- Package-level type information distribution
- MyPy integration for development
- IDE support for type hints and autocompletion

Sources: [src/audioseal/py.typed:1](), [pyproject.toml:44]()

## Development Workflow Integration

Once the environment is configured, the typical development workflow involves:

1. **Code Changes**: Make modifications to AudioSeal source code
2. **Automatic Formatting**: Pre-commit hooks automatically format code using Black and isort
3. **Type Checking**: MyPy validates type annotations and catches potential errors
4. **Linting**: Flake8 performs additional code quality checks
5. **Testing**: Run pytest to validate functionality (see [Testing Framework](#5.2))

The pre-commit configuration ensures that all code quality checks pass before commits are accepted, maintaining consistent code quality across the project.

Sources: [.pre-commit-config.yaml:1-36](), [pyproject.toml:46-84]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint_and_test.yaml](.github/workflows/lint_and_test.yaml)
- [tests/test_models.py](tests/test_models.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure and framework used in AudioSeal for validating model functionality, ensuring code quality, and maintaining compatibility across different environments. The testing framework covers unit tests for core model operations, integration tests for the complete watermarking pipeline, and automated quality assurance through continuous integration.

For information about setting up the development environment, see [Development Environment Setup](#5.1). For details about the CI/CD pipeline and quality assurance tools, see [CI/CD and Quality Assurance](#5.3).

## Test Architecture Overview

The AudioSeal testing framework follows a layered approach that validates both individual components and end-to-end workflows. The framework integrates with GitHub Actions for automated testing across multiple Python versions and PyTorch configurations.

```mermaid
graph TB
    subgraph "Test Execution Environment"
        LOCAL["Local Development"]
        CI["GitHub Actions CI"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>test_models.py"]
        LINT["Code Quality<br/>flake8, isort, mypy"]
        COMPAT["Compatibility Tests<br/>PyTorch 1.13.0"]
    end
    
    subgraph "Test Fixtures"
        AUDIO_FIX["example_audio fixture<br/>LJ Speech sample"]
        MODELS["Model Loading<br/>HuggingFace integration"]
    end
    
    subgraph "Core Test Functions"
        DETECTOR["test_detector<br/>End-to-end pipeline"]
        HF_LOAD["test_loading_from_hf<br/>Generator loading"]
        DET_LOAD["test_loading_detectors<br/>Detector loading"]
    end
    
    LOCAL --> UNIT
    CI --> UNIT
    CI --> LINT
    CI --> COMPAT
    
    UNIT --> AUDIO_FIX
    UNIT --> MODELS
    
    AUDIO_FIX --> DETECTOR
    MODELS --> HF_LOAD
    MODELS --> DET_LOAD
    
    DETECTOR --> "AudioSealWM.get_watermark"
    DETECTOR --> "AudioSealDetector.detect_watermark"
    HF_LOAD --> "AudioSeal.load_generator"
    DET_LOAD --> "AudioSeal.load_detector"
```

**Sources:** [tests/test_models.py:1-72](), [.github/workflows/lint_and_test.yaml:1-89]()

## Test Structure and Organization

### Test File Organization

The primary test suite is located in `tests/test_models.py`, which contains comprehensive tests for the core AudioSeal functionality. The test file follows pytest conventions and includes:

| Component | Purpose | Lines |
|-----------|---------|-------|
| Imports and Setup | Import dependencies and AudioSeal modules | [tests/test_models.py:1-16]() |
| Test Fixtures | Provide reusable test data and setup | [tests/test_models.py:18-29]() |
| Core Tests | Validate model functionality | [tests/test_models.py:31-72]() |

### Test Dependencies

The test suite relies on several key dependencies:
- `pytest` for test framework and fixtures
- `torch` and `torchaudio` for tensor operations and audio processing
- `urllib` for downloading test audio samples
- AudioSeal modules: `AudioSeal`, `AudioSealDetector`, `AudioSealWM`

**Sources:** [tests/test_models.py:8-15]()

## Test Fixtures and Data Management

### Audio Sample Fixture

The testing framework includes a reusable fixture for obtaining standardized test audio:

```mermaid
flowchart TD
    subgraph "example_audio Fixture"
        URL["LJ Speech Dataset<br/>keithito.com/LJ-Speech-Dataset/LJ037-0171.wav"]
        DOWNLOAD["Download to tmp_path/test.wav"]
        LOAD["torchaudio.load()"]
        BATCH["Add batch dimension<br/>wav.unsqueeze(0)"]
    end
    
    URL --> DOWNLOAD
    DOWNLOAD --> LOAD
    LOAD --> BATCH
    BATCH --> "Return (audio_tensor, sample_rate)"
    
    subgraph "Test Functions"
        TEST_DET["test_detector"]
    end
    
    "Return (audio_tensor, sample_rate)" --> TEST_DET
```

The `example_audio` fixture downloads a consistent audio sample from the LJ Speech dataset and prepares it for testing by adding the required batch dimension. This ensures reproducible test conditions across different environments.

**Sources:** [tests/test_models.py:18-29]()

## Core Test Functions

### End-to-End Pipeline Testing

The `test_detector` function validates the complete watermarking and detection pipeline:

```mermaid
flowchart LR
    subgraph "test_detector Function"
        AUDIO_IN["Audio Input<br/>example_audio fixture"]
        LOAD_GEN["AudioSeal.load_generator<br/>audioseal_wm_16bits"]
        SECRET["Generate Random Message<br/>torch.randint(0, 2, (1, 16))"]
        WATERMARK["model(audio, message, alpha=0.8)"]
        COMBINE["watermarked_audio = audio + watermark"]
        LOAD_DET["AudioSeal.load_detector<br/>audioseal_detector_16bits"]
        DETECT["detector.detect_watermark()"]
        ASSERT_POS["Assert result > 0.5<br/>Watermark detected"]
        DETECT_CLEAN["Detect on original audio"]
        ASSERT_NEG["Assert result < 0.5<br/>No false positives"]
    end
    
    AUDIO_IN --> LOAD_GEN
    LOAD_GEN --> SECRET
    SECRET --> WATERMARK
    WATERMARK --> COMBINE
    COMBINE --> LOAD_DET
    LOAD_DET --> DETECT
    DETECT --> ASSERT_POS
    ASSERT_POS --> DETECT_CLEAN
    DETECT_CLEAN --> ASSERT_NEG
```

This test verifies:
1. Model loading from predefined configurations
2. Watermark generation with secret messages
3. Watermark detection accuracy
4. False positive prevention on clean audio

**Sources:** [tests/test_models.py:31-57]()

### Model Loading Tests

The framework includes specific tests for different model loading scenarios:

| Test Function | Purpose | Model Type |
|---------------|---------|------------|
| `test_loading_from_hf` | Validates HuggingFace Hub integration | Generator (`AudioSealWM`) |
| `test_loading_detectors` | Parametrized detector loading test | Detector (`AudioSealDetector`) |

The `test_loading_detectors` function uses pytest parametrization to test multiple detector configurations:

```python
@pytest.mark.parametrize("detector_name", ["facebook/audioseal/detector_base.pth"])
def test_loading_detectors(detector_name):
    detector = AudioSeal.load_detector(detector_name, nbits=16)
    assert isinstance(detector, AudioSealDetector)
```

**Sources:** [tests/test_models.py:59-72]()

## Continuous Integration Pipeline

### GitHub Actions Workflow

The testing framework integrates with GitHub Actions through a comprehensive workflow that ensures code quality and compatibility:

```mermaid
graph TB
    subgraph "GitHub Actions Pipeline"
        TRIGGER["Push/PR to main branch"]
        
        subgraph "Linter Job"
            LINT_SETUP["Python 3.8 setup"]
            DEPS_LINT["Install requirements.txt<br/>requirements-dev.txt"]
            FLAKE8["flake8 syntax & style checks"]
            ISORT["isort import ordering"]
            MYPY["mypy type checking"]
        end
        
        subgraph "Unit Test Job"
            MATRIX["Python 3.8-3.11 matrix"]
            DEPS_TEST["Install dependencies<br/>libsndfile1"]
            PYTEST["pytest -s -v tests/test_models.py"]
        end
        
        subgraph "Legacy Compatibility"
            OLD_TORCH["PyTorch 1.13.0<br/>Python 3.8"]
            MINIMAL_DEPS["Minimal dependency install"]
            LEGACY_TEST["pytest tests/test_models.py"]
        end
    end
    
    TRIGGER --> LINT_SETUP
    TRIGGER --> MATRIX
    TRIGGER --> OLD_TORCH
    
    LINT_SETUP --> DEPS_LINT
    DEPS_LINT --> FLAKE8
    FLAKE8 --> ISORT
    ISORT --> MYPY
    
    MATRIX --> DEPS_TEST
    DEPS_TEST --> PYTEST
    
    OLD_TORCH --> MINIMAL_DEPS
    MINIMAL_DEPS --> LEGACY_TEST
```

### Job Configuration Details

| Job | Python Versions | Timeout | Key Dependencies |
|-----|----------------|---------|------------------|
| `linter` | 3.8 | Default | flake8, isort, mypy |
| `unit_test` | 3.8, 3.9, 3.10, 3.11 | 20 minutes | libsndfile1, pytest |
| `unit_test_old_torch` | 3.8 | 20 minutes | PyTorch 1.13.0, minimal deps |

The workflow includes specific quality gates:
- **Syntax validation**: `flake8` with E9, F63, F7, F82 error codes
- **Import organization**: `isort --check --diff`
- **Type checking**: `mypy` with automatic type installation
- **Cross-version compatibility**: Testing across Python 3.8-3.11
- **Legacy support**: Explicit PyTorch 1.13.0 compatibility testing

**Sources:** [.github/workflows/lint_and_test.yaml:12-89]()

## Running Tests Locally

### Prerequisites

To run tests locally, ensure the following dependencies are installed:
- `libsndfile1` system library for audio processing
- Python packages from `requirements.txt` and `requirements-dev.txt`
- AudioSeal package installed in development mode (`pip install -e .`)

### Test Execution Commands

| Command | Purpose |
|---------|---------|
| `pytest -s -v tests/test_models.py` | Run all model tests with verbose output |
| `pytest tests/test_models.py::test_detector` | Run specific test function |
| `pytest tests/test_models.py -k loading` | Run tests matching pattern |

### Quality Assurance Tools

The following tools can be run locally to match CI requirements:
- `flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics`
- `isort --check --diff .`
- `mypy --install-types --non-interactive ./ --cache-dir=.mypy_cache/`

**Sources:** [.github/workflows/lint_and_test.yaml:32-41](), [.github/workflows/lint_and_test.yaml:64-65]()

---

# Page: CI/CD and Quality Assurance

# CI/CD and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint_and_test.yaml](.github/workflows/lint_and_test.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



## Purpose and Scope

This document covers the automated workflows, code quality tools, and continuous integration setup that ensure AudioSeal maintains high code quality and reliability. It describes the GitHub Actions CI/CD pipeline, pre-commit hooks, testing strategies, and quality gates that developers must understand when contributing to the project.

For information about the testing framework and how to run tests locally, see [Testing Framework](#5.2). For development environment setup including tool installation, see [Development Environment Setup](#5.1).

## CI/CD Pipeline Overview

AudioSeal uses GitHub Actions for continuous integration and deployment, configured in [`.github/workflows/lint_and_test.yaml`](.github/workflows/lint_and_test.yaml:1-89)(). The pipeline consists of three main jobs that run automatically on every push to `main` and all pull requests.

### GitHub Actions Workflow Structure

```mermaid
graph TD
    trigger["Trigger Events"] --> main_push["push: main"]
    trigger --> pr_push["pull_request: main"]
    
    main_push --> workflow["lint_and_test.yaml"]
    pr_push --> workflow
    
    workflow --> linter["linter job"]
    workflow --> unit_test["unit_test job"]
    workflow --> unit_test_old["unit_test_old_torch job"]
    
    linter --> python38["Python 3.8"]
    unit_test --> python38_test["Python 3.8"]
    unit_test --> python39["Python 3.9"]
    unit_test --> python310["Python 3.10"]
    unit_test --> python311["Python 3.11"]
    unit_test_old --> python38_torch113["Python 3.8 + PyTorch 1.13.0"]
    
    python38 --> flake8["flake8 linting"]
    python38 --> isort_check["isort --check"]
    python38 --> mypy_check["mypy type checking"]
    
    python38_test --> pytest_unit["pytest tests/test_models.py"]
    python39 --> pytest_unit
    python310 --> pytest_unit
    python311 --> pytest_unit
    python38_torch113 --> pytest_unit_old["pytest tests/test_models.py"]
```

**Sources:** [`.github/workflows/lint_and_test.yaml:1-89`](.github/workflows/lint_and_test.yaml:1-89)()

### Job Configurations

| Job | Purpose | Python Versions | Timeout | Key Steps |
|-----|---------|-----------------|---------|-----------|
| `linter` | Code quality checks | 3.8 | Default | flake8, isort, mypy |
| `unit_test` | Core functionality testing | 3.8, 3.9, 3.10, 3.11 | 20 minutes | pytest on test_models.py |
| `unit_test_old_torch` | Backward compatibility | 3.8 | 20 minutes | pytest with PyTorch 1.13.0 |

**Sources:** [`.github/workflows/lint_and_test.yaml:13-88`](.github/workflows/lint_and_test.yaml:13-88)()

## Automated Testing Strategy

### Multi-Version Python Testing

The CI pipeline tests against multiple Python versions to ensure broad compatibility:

```mermaid
graph LR
    test_matrix["Testing Matrix"] --> py38["Python 3.8"]
    test_matrix --> py39["Python 3.9"]
    test_matrix --> py310["Python 3.10"]
    test_matrix --> py311["Python 3.11"]
    
    py38 --> modern_deps["Modern Dependencies"]
    py39 --> modern_deps
    py310 --> modern_deps
    py311 --> modern_deps
    
    py38 --> legacy_torch["PyTorch 1.13.0 Legacy"]
    
    modern_deps --> requirements_dev["requirements-dev.txt"]
    modern_deps --> pip_install_e["pip install -e ."]
    legacy_torch --> manual_deps["Manual Dependency Install"]
    
    requirements_dev --> pytest_run["pytest -s -v tests/test_models.py"]
    pip_install_e --> pytest_run
    manual_deps --> pytest_legacy["pytest -s -v tests/test_models.py"]
```

**Sources:** [`.github/workflows/lint_and_test.yaml:43-88`](.github/workflows/lint_and_test.yaml:43-88)()

### Test Execution Details

The primary test suite runs `tests/test_models.py` with verbose output:
- [`.github/workflows/lint_and_test.yaml:65`](.github/workflows/lint_and_test.yaml:65)(): `pytest -s -v tests/test_models.py`
- System dependencies: `libsndfile1` installed via `apt-get`
- Development dependencies loaded from `requirements-dev.txt`
- Package installed in editable mode with `pip install -e .`

**Sources:** [`.github/workflows/lint_and_test.yaml:58-65`](.github/workflows/lint_and_test.yaml:58-65)()

## Code Quality Tools

### Linting Configuration

The linter job enforces code quality through multiple tools:

```mermaid
graph TD
    linter_job["linter job"] --> flake8_syntax["flake8 Syntax Check"]
    linter_job --> flake8_style["flake8 Style Check"]
    linter_job --> isort_imports["isort Import Sorting"]
    linter_job --> mypy_types["mypy Type Checking"]
    
    flake8_syntax --> error_codes["E9,F63,F7,F82"]
    flake8_syntax --> fail_build["Fails Build on Error"]
    
    flake8_style --> max_complexity["--max-complexity=10"]
    flake8_style --> max_line_length["--max-line-length=127"]
    flake8_style --> exit_zero["--exit-zero (warnings)"]
    
    isort_imports --> check_diff["--check --diff"]
    
    mypy_types --> install_types["--install-types"]
    mypy_types --> non_interactive["--non-interactive"]
    mypy_types --> cache_dir[".mypy_cache/"]
```

**Sources:** [`.github/workflows/lint_and_test.yaml:32-41`](.github/workflows/lint_and_test.yaml:32-41)()

### Quality Standards

- **Syntax Errors**: Critical errors (`E9,F63,F7,F82`) cause build failure
- **Style Violations**: Maximum line length of 127 characters, complexity limit of 10
- **Import Organization**: `isort` ensures consistent import ordering
- **Type Safety**: `mypy` performs static type analysis with automatic type installation

**Sources:** [`.github/workflows/lint_and_test.yaml:34-37`](.github/workflows/lint_and_test.yaml:34-37)()

## Pre-commit Hooks

### Local Development Quality Gates

The [`.pre-commit-config.yaml`](.pre-commit-config.yaml:1-36)() file configures automated checks that run before each commit:

```mermaid
graph TD
    commit_attempt["git commit"] --> pre_commit_hooks["Pre-commit Hooks"]
    
    pre_commit_hooks --> basic_checks["Basic File Checks"]
    pre_commit_hooks --> code_formatting["Code Formatting"]
    pre_commit_hooks --> type_checking["Type Checking"]
    
    basic_checks --> trailing_whitespace["trailing-whitespace"]
    basic_checks --> check_ast["check-ast"]
    basic_checks --> check_merge["check-merge-conflict"]
    basic_checks --> large_files["check-added-large-files (2MB)"]
    basic_checks --> eof_fixer["end-of-file-fixer"]
    
    code_formatting --> black_format["black (24.4.2)"]
    code_formatting --> isort_sort["isort (5.12.0)"]
    code_formatting --> prettier_format["prettier (v2.7.1)"]
    
    type_checking --> mypy_local["mypy (v1.8.0)"]
    
    mypy_local --> ignore_missing["--ignore-missing-imports"]
```

**Sources:** [`.pre-commit-config.yaml:1-36`](.pre-commit-config.yaml:1-36)()

### Hook Categories and Versions

| Category | Tools | Purpose |
|----------|-------|---------|
| File Quality | `trailing-whitespace`, `check-ast`, `check-merge-conflict`, `check-added-large-files`, `end-of-file-fixer` | Basic file hygiene |
| Code Formatting | `black` (24.4.2), `isort` (5.12.0), `prettier` (v2.7.1) | Consistent code and file formatting |
| Type Safety | `mypy` (v1.8.0) | Static type analysis |

**Sources:** [`.pre-commit-config.yaml:5-35`](.pre-commit-config.yaml:5-35)()

## Quality Gates and Workflow

### CI/CD Quality Gates

The following quality gates must pass for code to be merged:

1. **Syntax Validation**: flake8 syntax checks must pass without errors
2. **Import Organization**: isort validation ensures proper import structure  
3. **Type Safety**: mypy type checking must complete successfully
4. **Multi-Version Testing**: pytest must pass on Python 3.8-3.11
5. **Backward Compatibility**: pytest must pass with PyTorch 1.13.0

### Dependency Management Strategy

The CI pipeline uses a hybrid approach for dependency management:

```mermaid
graph TD
    modern_testing["Modern Testing Jobs"] --> requirements_txt["requirements.txt"]
    modern_testing --> requirements_dev["requirements-dev.txt"]
    requirements_txt --> pip_cache["pip cache"]
    requirements_dev --> pip_cache
    
    legacy_testing["Legacy PyTorch Job"] --> manual_install["Manual Package Install"]
    manual_install --> torch_113["torch==1.13.0"]
    manual_install --> torchaudio_013["torchaudio==0.13.0"]
    manual_install --> core_deps["func_argparse, soundfile, pytest, etc."]
    
    pip_cache --> editable_install["pip install -e ."]
    core_deps --> no_deps_install["pip install --no-deps -e ."]
    
    editable_install --> sync_validation["Sync Validation Comment"]
    sync_validation --> pytest_execution["pytest -s -v tests/test_models.py"]
    no_deps_install --> pytest_execution
```

**Sources:** [`.github/workflows/lint_and_test.yaml:61-62`](.github/workflows/lint_and_test.yaml:61-62)(), [`.github/workflows/lint_and_test.yaml:85-86`](.github/workflows/lint_and_test.yaml:85-86)()

### Synchronization Validation

The CI pipeline includes a validation step to ensure `pyproject.toml` and `requirements*.txt` files remain synchronized, as noted in the comment at [`.github/workflows/lint_and_test.yaml:61-62`](.github/workflows/lint_and_test.yaml:61-62)().

**Sources:** [`.github/workflows/lint_and_test.yaml:58-88`](.github/workflows/lint_and_test.yaml:58-88)(), [`.pre-commit-config.yaml:1-36`](.pre-commit-config.yaml:1-36)()

---

# Page: Project Evolution

# Project Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This document chronicles the development history of AudioSeal from its initial release through its current state, documenting major architectural changes, feature additions, and ecosystem integrations. It provides insight into how the project has evolved to address real-world deployment challenges and community needs.

For information about the current development workflow and contributing guidelines, see [Development and Contributing](#5). For details about the current architecture, see [Core Architecture](#2).

## Development Timeline

AudioSeal has evolved through several distinct phases since its initial release in February 2024, with each version addressing specific technical challenges and expanding the system's capabilities.

### Version Timeline Diagram

```mermaid
timeline
    title "AudioSeal Development Evolution"
    
    section Initial Release
        2024-02-01 : v0.1.0 Initial Release
                   : Core watermarking functionality
                   : SEANet architecture
                   : Basic model loading
    
    section Stability & Packaging
        2024-02-04 : v0.1.1 Packaging Fixes
                   : PyPI compatibility
                   : Windows support
                   : audiocraft conflict resolution
        
        2024-02-29 : v0.1.2 Type Safety & Resampling
                   : py.typed marker added
                   : Audio resampling support
                   : Code reorganization
    
    section Integration Era
        2024-04-30 : v0.1.3 HuggingFace Integration
                   : HF Hub model loading
                   : CUDA/CPU compatibility
                   : Programmatic model cards
        
        2024-06-24 : v0.1.4 Training Infrastructure
                   : Updated training scripts
                   : Custom model loading fixes
    
    section Modern Compatibility
        2025-04-29 : v0.1.5-0.1.7 Framework Updates
                   : PyTorch 2.6+ support
                   : HF Spaces integration
                   : Enhanced model loading
```

**Sources:** [CHANGELOG.md:1-39]()

### Major Evolutionary Phases

The project evolution can be categorized into four distinct phases, each addressing different aspects of the system's maturity and deployment requirements.

#### Phase 1: Foundation (v0.1.0)
The initial release established the core AudioSeal functionality with basic watermarking and detection capabilities built on the SEANet architecture.

#### Phase 2: Production Readiness (v0.1.1 - v0.1.2)
This phase focused on making AudioSeal production-ready through improved packaging, cross-platform compatibility, and developer experience enhancements.

#### Phase 3: Ecosystem Integration (v0.1.3 - v0.1.4)
Major integration with external systems, particularly HuggingFace Hub, and enhancement of training infrastructure marked this phase.

#### Phase 4: Modern Framework Support (v0.1.5 - v0.1.7)
The latest phase ensures compatibility with modern PyTorch versions and expands integration capabilities.

**Sources:** [CHANGELOG.md:7-38]()

## Technical Architecture Evolution

The AudioSeal architecture has evolved significantly to support new deployment scenarios and integration patterns while maintaining backward compatibility.

### Architecture Evolution Diagram

```mermaid
graph TD
    subgraph "v0.1.0 Initial Architecture"
        A1["AudioSealWM generator"]
        B1["AudioSealDetector detector"]
        C1["Local model loading"]
        D1["Basic SEANet modules"]
    end
    
    subgraph "v0.1.2 Enhanced Architecture"
        A2["AudioSealWM + resampling"]
        B2["AudioSealDetector + type hints"]
        C2["Modular loader system"]
        D2["Reorganized SEANet modules"]
        E2["py.typed type support"]
    end
    
    subgraph "v0.1.3 Integrated Architecture"
        A3["AudioSealWM + HF integration"]
        B3["AudioSealDetector + device flexibility"]
        C3["HuggingFace Hub loader"]
        D3["Programmatic model cards"]
        E3["CUDA/CPU compatibility layer"]
    end
    
    subgraph "v0.1.7 Modern Architecture"
        A4["AudioSealWM + PyTorch 2.6+ compat"]
        B4["AudioSealDetector + HF Spaces"]
        C4["Multi-source model loading"]
        D4["Enhanced training integration"]
        E4["Flexible deployment targets"]
    end
    
    A1 --> A2
    B1 --> B2
    C1 --> C2
    D1 --> D2
    
    A2 --> A3
    B2 --> B3
    C2 --> C3
    E2 --> E3
    
    A3 --> A4
    B3 --> B4
    C3 --> C4
    D3 --> D4
```

**Sources:** [CHANGELOG.md:7-38]()

## Key Technical Improvements

### Model Loading System Evolution

The model loading system has undergone significant architectural changes to support multiple sources and deployment scenarios.

```mermaid
flowchart TB
    subgraph "v0.1.0 Loading"
        L1["Basic local file loading"]
        L1 --> M1["Simple model instantiation"]
    end
    
    subgraph "v0.1.2 Enhanced Loading"
        L2["Resampling-aware loading"]
        L2 --> M2["Device-agnostic models"]
        L2 --> R2["Audio rate conversion"]
    end
    
    subgraph "v0.1.3 Hub Integration"
        L3["HuggingFace Hub support"]
        L3 --> M3["Remote model downloading"]
        L3 --> C3["Programmatic model cards"]
        L3 --> D3["CUDA/CPU device handling"]
    end
    
    subgraph "v0.1.7 Multi-Source"
        L4["HF Spaces integration"]
        L4 --> M4["PyTorch 2.6+ compatibility"]
        L4 --> F4["Flexible source handling"]
        L4 --> E4["Enhanced error handling"]
    end
    
    M1 --> L2
    M2 --> L3
    M3 --> L4
```

### Type Safety and Developer Experience

The introduction of type safety and improved developer tooling represents a major evolution in code quality and maintainability.

| Version | Type Safety Feature | Impact |
|---------|-------------------|---------|
| v0.1.0 | No type annotations | Basic functionality |
| v0.1.2 | `py.typed` marker added | mypy compatibility |
| v0.1.3 | Enhanced type coverage | Better IDE support |
| v0.1.7 | Full type compatibility | Modern Python standards |

**Sources:** [CHANGELOG.md:25](), [CHANGELOG.md:19-21]()

## Integration Ecosystem Growth

### External System Integration Timeline

```mermaid
graph LR
    subgraph "v0.1.0 Standalone"
        S1["AudioSeal Core"]
        S1 --> P1["PyTorch"]
        S1 --> A1["AudioCraft"]
    end
    
    subgraph "v0.1.2 Enhanced Core"
        S2["AudioSeal + Resampling"]
        S2 --> P2["PyTorch + Julius"]
        S2 --> A2["Reorganized AudioCraft"]
        S2 --> T2["Type System"]
    end
    
    subgraph "v0.1.3 Hub Era"
        S3["AudioSeal + HF"]
        S3 --> P3["PyTorch CUDA/CPU"]
        S3 --> H3["HuggingFace Hub"]
        S3 --> O3["OmegaConf configs"]
    end
    
    subgraph "v0.1.7 Modern Stack"
        S4["AudioSeal + Spaces"]
        S4 --> P4["PyTorch 2.6+"]
        S4 --> H4["HF Hub + Spaces"]
        S4 --> M4["Multi-platform support"]
    end
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
```

**Sources:** [CHANGELOG.md:21](), [CHANGELOG.md:10]()

## Development Practices Evolution

### Quality Assurance Improvements

The project has progressively adopted more sophisticated development practices and quality assurance measures.

```mermaid
graph TD
    subgraph "Testing Evolution"
        T1["Basic functionality tests"] --> T2["Cross-platform testing"]
        T2 --> T3["HuggingFace integration tests"]
        T3 --> T4["PyTorch version compatibility"]
    end
    
    subgraph "Code Quality"
        Q1["Basic code organization"] --> Q2["Type safety with py.typed"]
        Q2 --> Q3["Modular architecture"]
        Q3 --> Q4["Enhanced error handling"]
    end
    
    subgraph "Documentation"
        D1["Basic examples"] --> D2["Fixed notebook typos"]
        D2 --> D3["Updated training guides"]
        D3 --> D4["Comprehensive API docs"]
    end
    
    T4 --> Q4
    Q4 --> D4
```

**Sources:** [CHANGELOG.md:33](), [CHANGELOG.md:14]()

## Breaking Changes and Migrations

### Major Architectural Decisions

Several versions introduced changes that required user adaptation or represented significant architectural shifts.

| Version | Breaking Change | Migration Path | Rationale |
|---------|----------------|---------------|-----------|
| v0.1.1 | AudioCraft conflict resolution | Update imports | PyPI compatibility |
| v0.1.2 | Moved `attacks.py` to non-core | Update import paths | Code organization |
| v0.1.2 | Removed duplicate `SEANetEncoderKeepDimension` | Use unified module | Reduce duplication |
| v0.1.4 | Updated training scripts | Follow new training guide | Improved training workflow |

**Sources:** [CHANGELOG.md:32](), [CHANGELOG.md:27](), [CHANGELOG.md:28](), [CHANGELOG.md:14]()

## Current State and Future Trajectory

### Modern Capabilities Matrix

The current AudioSeal (v0.1.7) represents a mature system with comprehensive capabilities across multiple dimensions.

```mermaid
graph TB
    subgraph "Current Capabilities v0.1.7"
        F1["PyTorch 2.6+ Support"]
        F2["HuggingFace Hub Integration"]
        F3["HuggingFace Spaces Support"]
        F4["Multi-platform Deployment"]
        F5["Type-safe API"]
        F6["Flexible Model Loading"]
        F7["Advanced Training Integration"]
    end
    
    subgraph "Deployment Targets"
        D1["Research Environments"]
        D2["Production Systems"]
        D3["Cloud Platforms"]
        D4["Edge Devices"]
    end
    
    subgraph "Integration Points"
        I1["HuggingFace Ecosystem"]
        I2["PyTorch Lightning"]
        I3["AudioCraft Training"]
        I4["Custom Training Pipelines"]
    end
    
    F1 --> D2
    F2 --> I1
    F3 --> D3
    F4 --> D4
    F5 --> D1
    F6 --> I2
    F7 --> I3
    F7 --> I4
```

### Evolution Patterns

The AudioSeal project demonstrates consistent evolution patterns that indicate future development directions:

1. **Compatibility-First Approach**: Each release prioritizes backward compatibility while adding new features
2. **Ecosystem Integration**: Progressive integration with major ML/AI platforms and tools  
3. **Production Readiness**: Continuous improvements in deployment, error handling, and cross-platform support
4. **Developer Experience**: Ongoing enhancements to type safety, documentation, and tooling

**Sources:** [CHANGELOG.md:7-38]()

The project's evolution from a research prototype to a production-ready system demonstrates a mature approach to open-source development, balancing innovation with stability and community needs.