<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · extra page Audio Samples · fetched 2026-11-19 -->

# Audio Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV](datasets/echomimicv3_demos/audios/demo_ch_man_01.WAV)
- [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV](datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV)
- [datasets/echomimicv3_demos/audios/here put audio clips](datasets/echomimicv3_demos/audios/here put audio clips)

</details>



This document covers the audio samples provided in the EchoMimicV3 demonstration dataset, their format specifications, and their role in the human animation generation process. For information about other demo dataset components like reference images and masks, see [Reference Images](#4.2.2) and [Prompts and Masks](#4.2.3).

## Overview

The demo audio samples serve as input for testing and demonstrating EchoMimicV3's audio-driven human animation capabilities. These samples are processed by the `Wav2Vec2Model` audio encoder to extract speech features that drive lip synchronization and facial expressions in the generated animations.

## Dataset Structure

The audio samples are located in the demo dataset directory and follow a specific naming convention for different speaker characteristics.

### Demo Audio Dataset Structure

```mermaid
graph TB
    subgraph "datasets/echomimicv3_demos/audios/"
        A["demo_ch_woman_04.WAV"]
        B["here put audio clips"]
        C["Additional WAV files"]
    end
    
    subgraph "Audio Processing Pipeline"
        D["Wav2Vec2Model"]
        E["WanFunInpaintAudioPipeline"] 
        F["Audio CFG: 2-3"]
    end
    
    subgraph "Output"
        G["Lip Sync Features"]
        H["Facial Animation Data"]
    end
    
    A --> D
    C --> D
    D --> E
    F --> E
    E --> G
    E --> H
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV](), [datasets/echomimicv3_demos/audios/here put audio clips]()

## Audio File Format

The demonstration audio samples use the WAV format with specific technical specifications optimized for speech processing.

### Technical Specifications

| Property | Value | Purpose |
|----------|--------|---------|
| Format | RIFF WAV | Standard uncompressed audio format |
| Sample Rate | 16 kHz (typical) | Optimized for speech recognition |
| Bit Depth | 16-bit | Sufficient quality for speech analysis |
| Channels | Mono | Single channel for speech processing |
| Duration | Variable | Matches intended animation length |

### Audio Processing Flow

```mermaid
graph LR
    subgraph "Input Audio"
        A1["WAV File"]
        A2["RIFF Header"]
        A3["PCM Data"]
    end
    
    subgraph "Wav2Vec2Model Processing"
        B1["Audio Preprocessing"]
        B2["Feature Extraction"] 
        B3["Contextual Embeddings"]
    end
    
    subgraph "WanTransformer3D Integration"
        C1["Audio-Mask Model"]
        C2["Temporal Alignment"]
        C3["Lip Sync Generation"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1-4]()

## Integration with Generation Pipeline

The audio samples integrate with EchoMimicV3's multi-modal processing through several key components that handle audio encoding and synchronization.

### Audio Pipeline Integration

```mermaid
graph TD
    subgraph "Demo Audio Input"
        D1["demo_ch_woman_04.WAV"]
        D2["Audio Sample Rate: 16kHz"]
        D3["Mono Channel PCM"]
    end
    
    subgraph "Audio Encoder Stack"
        E1["wav2vec2-base"]
        E2["WanT5EncoderModel"] 
        E3["Audio Feature Extraction"]
    end
    
    subgraph "Multi-Modal Fusion"
        F1["WanFunInpaintAudioPipeline"]
        F2["Audio CFG: 2-3"]
        F3["WanTransformer3D"]
    end
    
    subgraph "Synchronization Output"
        G1["Lip Movement Vectors"]
        G2["Facial Expression Maps"]
        G3["Temporal Alignment Data"]
    end
    
    D1 --> E1
    D2 --> E3
    D3 --> E3
    E1 --> F1
    E2 --> F1
    E3 --> F1
    F2 --> F3
    F1 --> F3
    F3 --> G1
    F3 --> G2
    F3 --> G3
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1]()

## Configuration Parameters

Audio processing behavior is controlled by several key parameters that affect the quality and characteristics of the generated lip synchronization.

### Audio CFG Settings

| Parameter | Range | Effect | Usage |
|-----------|--------|--------|--------|
| Audio CFG | 2-3 | Lip sync quality control | Higher values = stricter audio-visual alignment |
| Sampling Steps | 5 | Talking head optimization | Reduced steps for head-only animations |
| Long Video CFG | Custom | Extended sequence handling | For audio longer than 138 frames |

### Processing Configuration

```mermaid
graph LR
    subgraph "Audio Input Configuration"
        A1["Sample Rate Check"]
        A2["Duration Validation"] 
        A3["Format Verification"]
    end
    
    subgraph "Processing Parameters"
        B1["Audio CFG: 2-3"]
        B2["TeaCache: 0-0.1"]
        B3["Sampling Steps"]
    end
    
    subgraph "Output Quality Control"
        C1["Lip Sync Precision"]
        C2["Temporal Consistency"]
        C3["Audio-Visual Alignment"]
    end
    
    A1 --> B1
    A2 --> B3
    A3 --> B2
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV]()

## Usage in Inference

The demo audio samples serve as reference inputs for testing various aspects of the animation generation pipeline, from basic lip sync to complex emotional expression mapping.

### Typical Inference Workflow

```mermaid
sequenceDiagram
    participant U as "User/infer.py"
    participant D as "Demo Dataset"
    participant W as "Wav2Vec2Model" 
    participant P as "WanFunInpaintAudioPipeline"
    participant T as "WanTransformer3D"
    
    U->>D: Load demo_ch_woman_04.WAV
    D->>W: Audio data stream
    W->>W: Extract speech features
    W->>P: Audio embeddings
    P->>T: Multi-modal input
    T->>T: Generate lip sync
    T->>U: Animation output
```

**Sources:** [datasets/echomimicv3_demos/audios/demo_ch_woman_04.WAV:1](), [datasets/echomimicv3_demos/audios/here put audio clips:1-2]()

The demo audio samples provide a standardized foundation for testing EchoMimicV3's audio-driven animation capabilities, ensuring consistent results across different deployment scenarios and hardware configurations.

---

