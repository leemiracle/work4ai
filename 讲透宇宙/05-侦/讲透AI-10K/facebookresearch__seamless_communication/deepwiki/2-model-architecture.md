<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/seamless_communication · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cards/nano.yaml](src/seamless_communication/cards/nano.yaml)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)
- [src/seamless_communication/inference/transcriber.py](src/seamless_communication/inference/transcriber.py)
- [src/seamless_communication/models/conformer_shaw/__init__.py](src/seamless_communication/models/conformer_shaw/__init__.py)
- [src/seamless_communication/models/conformer_shaw/builder.py](src/seamless_communication/models/conformer_shaw/builder.py)
- [src/seamless_communication/models/conformer_shaw/loader.py](src/seamless_communication/models/conformer_shaw/loader.py)
- [src/seamless_communication/models/unity/builder.py](src/seamless_communication/models/unity/builder.py)

</details>



This page outlines the architectural principles behind the Seamless Communication models. It covers the core model design, components, and how they interact to enable multilingual and multimodal translation capabilities. For information about specific model implementations, see [SeamlessM4T](#2.1), [SeamlessExpressive](#2.2), [SeamlessStreaming](#2.3), and [W2v-BERT 2.0](#2.4).

## Core Architecture Overview

The Seamless Communication models are built on a unified architecture designed to handle multiple modalities (speech and text) across approximately 100 languages. This architecture enables various translation tasks including speech-to-speech, speech-to-text, text-to-speech, and text-to-text translation.

```mermaid
graph TD
    subgraph "Input Processing"
        SP["Speech Input"] --> FE["Speech Encoder Frontend"]
        TX["Text Input"] --> TF["Text Encoder Frontend"]
    end
    
    subgraph "Encoding Layer"
        FE --> SE["W2v-BERT 2.0/Conformer-Shaw Speech Encoder"]
        TF --> TE["Text Encoder"]
    end
    
    subgraph "Decoding Layer"
        SE --> TD["Text Decoder"]
        TE --> TD
        SE --> UD["Unit Decoder"]
        TE --> UD
    end
    
    subgraph "Output Generation"
        TD --> TXT["Text Output"]
        UD --> VD["Vocoder"]
        VD --> SPO["Speech Output"]
    end

    classDef processing fill:#f9f9f9,stroke:#333
    classDef encoding fill:#f9f9f9,stroke:#333
    classDef decoding fill:#f9f9f9,stroke:#333
    classDef output fill:#f9f9f9,stroke:#333
    
    class SP,TX processing
    class FE,TF,SE,TE encoding
    class TD,UD decoding
    class TXT,VD,SPO output
```

Sources: [src/seamless_communication/models/unity/builder.py:358-482](). [README.md:28-43]()

## UnitY Model Framework

The foundation of the Seamless Communication models is the UnitY architecture, which has evolved into UnitY2 for more recent models. The UnitY framework unifies speech and text translation in a single model, allowing for direct translation between modalities.

```mermaid
graph TD
    A["UnitYModel"] --> B["speech_encoder_frontend"]
    A --> C["speech_encoder"]
    A --> D["text_encoder_frontend (optional)"]
    A --> E["text_encoder (optional)"]
    A --> F["text_decoder_frontend"]
    A --> G["text_decoder"]
    A --> H["final_proj"]
    A --> I["t2u_model (optional)"]
    A --> J["vocab_info"]
    A --> K["prosody_encoder_model (optional)"]
    
    subgraph "Task Execution"
        S2T["Speech-to-Text"]
        S2S["Speech-to-Speech"]
        T2T["Text-to-Text"]
        T2S["Text-to-Speech"]
    end
    
    B & C --> S2T & S2S
    D & E --> T2T & T2S
    G & H --> S2T & T2T
    I --> S2S & T2S
    K --> S2S
```

Sources: [src/seamless_communication/models/unity/builder.py:426-478](). [README.md:37-43]()

## Architectural Components

### W2v-BERT 2.0 Speech Encoder

The W2v-BERT 2.0 speech encoder, also referred to as the Conformer-Shaw encoder, is a critical component that processes audio input. It features Conformer blocks with Shaw relative positional attention mechanisms.

```mermaid
graph TD
    subgraph "Conformer-Shaw Encoder"
        IN["Audio Input"] --> FE["Feature Extraction"]
        FE --> PE["Positional Encoding"]
        PE --> EL["Encoder Layers"]
        
        subgraph "Encoder Layer Structure"
            FFN1["Feed Forward Network 1"]
            MHSA["Multi-Head Self-Attention with Shaw Relative Position"]
            CONV["Conformer Convolution"]
            FFN2["Feed Forward Network 2"]
            
            FFN1 --> MHSA
            MHSA --> CONV
            CONV --> FFN2
        end
        
        EL --> OUT["Encoded Representation"]
    end
```

Sources: [src/seamless_communication/models/conformer_shaw/builder.py:93-156](). [README.md:67-68]()

### Adaptor Blocks

Adaptor blocks bridge between the speech encoder and subsequent components, allowing seamless integration of speech and text modalities.

```mermaid
graph LR
    subgraph "UnitY Encoder Adaptor"
        WE["W2v2 Encoder"] --> AL["Adaptor Layers"]
        AL --> |"Conformer or Transformer"| OUT["Output"]
    end
```

Sources: [src/seamless_communication/models/unity/builder.py:480-566]()

### Text Processing Components

Text encoding and decoding are handled by components derived from NLLB (No Language Left Behind) architecture, optimized for multilingual processing.

```mermaid
graph TD
    subgraph "Text Processing"
        TE["Text Encoder"] --> |"Cross-Attention"| TD["Text Decoder"]
        TD --> FP["Final Projection"]
        FP --> OUT["Text Output"]
    end
```

Sources: [src/seamless_communication/models/unity/builder.py:432-456]()

### T2U (Text-to-Unit) Model

For speech generation tasks, the T2U component converts text or encoded representations to discrete speech units, which are then converted to audio by a vocoder.

```mermaid
graph LR
    IN["Encoded Input"] --> T2U["T2U Model"]
    T2U --> UNITS["Discrete Units"]
    UNITS --> VOC["Vocoder"]
    VOC --> AUDIO["Audio Output"]
```

Sources: [src/seamless_communication/models/unity/builder.py:457-461]()

## Architecture Variants

The Seamless Communication framework includes several architecture variants optimized for different use cases:

| Architecture | Description | Key Features |
|--------------|-------------|--------------|
| UnitY (v1) | Original architecture | Used in SeamlessM4T v1 Large/Medium |
| UnitY2 | Improved architecture | Used in SeamlessM4T v2, better quality and lower latency |
| Expressivity | Enhanced prosody preservation | Used in SeamlessExpressive, includes prosody encoder |
| Streaming | Real-time translation | Used in SeamlessStreaming, features monotonic decoding |
| Lightweight | On-device deployment | Seamless Micro/Nano variants |

Sources: [src/seamless_communication/models/unity/builder.py:109-356](). [README.md:38-43](), [src/seamless_communication/cards/nano.yaml:7-37]()

## Configuration System

The models are configured through a robust configuration system that allows for customization of various aspects:

```mermaid
graph TD
    UC["UnitYConfig"] --> MD["model_dim: Dimensionality"]
    UC --> WEC["w2v2_encoder_config: Speech Encoder Configuration"]
    UC --> MTC["mt_model_config: MT Text Encoder-Decoder Configuration"]
    UC --> T2UC["t2u_config: Text-to-Unit Configuration"]
    UC --> PEC["prosody_encoder_config: Prosody Configuration"]
    UC --> USE["use_text_encoder: Enable aligned MT encoder"]
    UC --> USD["use_text_decoder: Enable text decoder"]
    UC --> UCA["use_conformer_adaptor: Use Conformer-based adaptor"]
    UC --> UG["use_gelu: GELU activation in FFNs"]
    UC --> NAL["num_adaptor_layers: Number of adaptor layers"]
    UC --> AKS["adaptor_kernel_size: Adaptor conv kernel size"]
    UC --> AS["adaptor_stride: Adaptor conv stride"]
    UC --> ALN["adaptor_layer_norm: Apply Layer Norm"]
    UC --> ADP["adaptor_dropout_p: Dropout probability"]
```

Sources: [src/seamless_communication/models/unity/builder.py:54-102]()

## Transcription Pipeline

For speech input processing, the models employ a sophisticated transcription pipeline:

```mermaid
flowchart TD
    AI["Audio Input"] --> DEN{"Denoise?"}
    DEN -- "Yes" --> DM["Demucs Denoising"]
    DEN -- "No" --> DA["Direct Audio"]
    DM & DA --> SEG["Audio Segmentation via Silero VAD"]
    SEG --> FB["Filterbank Feature Extraction"]
    FB --> ENC["Speech Encoder"]
    ENC --> DEC["Text Decoder"]
    DEC --> TP["Text Processing"]
    TP --> OUT["Output Text/Tokens"]
```

Sources: [src/seamless_communication/inference/transcriber.py:97-428](). [src/seamless_communication/inference/README.md:18-95]()

## Model Instantiation and Building Process

Creating a model follows a builder pattern that constructs and connects the various components:

```mermaid
graph TD
    subgraph "Model Creation Process"
        CONFIG["UnitYConfig"] --> BUILDER["UnitYBuilder"]
        BUILDER --> |"build_model()"| MODEL["UnitYModel"]
        
        subgraph "Builder Components"
            W2V["w2v2_encoder_builder"]
            MT["mt_model_builder"]
            T2U["t2u_builder"]
            PE["prosody_encoder_builder"]
        end
        
        BUILDER --> W2V & MT & T2U & PE
    end
```

Sources: [src/seamless_communication/models/unity/builder.py:595-653]()

## Conclusion

The Seamless Communication model architecture represents a unified approach to multilingual and multimodal translation. By combining a powerful speech encoder (W2v-BERT 2.0), text processing components, and specialized modules for various tasks, these models achieve high-quality translation across modalities while maintaining efficiency.

The architecture's modularity allows for specialized variants like SeamlessExpressive for prosody preservation and SeamlessStreaming for real-time translation, while lightweight versions enable on-device deployment.

Sources: [README.md:4-6](), [README.md:28-60]()

---

