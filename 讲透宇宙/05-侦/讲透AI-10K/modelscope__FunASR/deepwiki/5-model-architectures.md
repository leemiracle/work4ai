<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 5 Model Architectures · fetched 2026-11-19 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/industrial_data_pretraining/sense_voice/demo.py](examples/industrial_data_pretraining/sense_voice/demo.py)
- [funasr/datasets/sense_voice_datasets/datasets.py](funasr/datasets/sense_voice_datasets/datasets.py)
- [funasr/models/bicif_paraformer/model.py](funasr/models/bicif_paraformer/model.py)
- [funasr/models/contextual_paraformer/model.py](funasr/models/contextual_paraformer/model.py)
- [funasr/models/ct_transformer/model.py](funasr/models/ct_transformer/model.py)
- [funasr/models/ct_transformer/utils.py](funasr/models/ct_transformer/utils.py)
- [funasr/models/fsmn_vad_streaming/model.py](funasr/models/fsmn_vad_streaming/model.py)
- [funasr/models/monotonic_aligner/model.py](funasr/models/monotonic_aligner/model.py)
- [funasr/models/paraformer/model.py](funasr/models/paraformer/model.py)
- [funasr/models/paraformer_streaming/model.py](funasr/models/paraformer_streaming/model.py)
- [funasr/models/seaco_paraformer/model.py](funasr/models/seaco_paraformer/model.py)
- [funasr/models/sense_voice/model.py](funasr/models/sense_voice/model.py)
- [funasr/models/sense_voice/utils/ctc_alignment.py](funasr/models/sense_voice/utils/ctc_alignment.py)
- [funasr/models/transducer/model.py](funasr/models/transducer/model.py)
- [funasr/models/transformer/model.py](funasr/models/transformer/model.py)
- [funasr/models/whisper_lid/model.py](funasr/models/whisper_lid/model.py)
- [funasr/tokenizer/sentencepiece_tokenizer.py](funasr/tokenizer/sentencepiece_tokenizer.py)
- [funasr/utils/postprocess_utils.py](funasr/utils/postprocess_utils.py)

</details>



## Purpose and Scope

This document provides an overview of the model architectures implemented in FunASR, covering their common structural patterns, registration system, and component-level organization. This page focuses on the architectural commonalities across models and the overall taxonomy.

For detailed information about specific model families, see:
- Paraformer variants (base, streaming, contextual, BiCif, SeACo): [Paraformer Family](#5.1)
- Multi-lingual ASR with emotion and event detection: [SenseVoice](#5.2)
- LLM-integrated speech recognition: [LLM-ASR Integration](#5.3)
- Voice activity detection and punctuation restoration: [VAD and Punctuation Models](#5.4)
- Speech emotion representation learning: [Emotion2Vec](#5.5)
- Additional architectures (Conformer, Transducer, Whisper): [Additional Model Architectures](#5.6)

For training and fine-tuning these models, see [Training and Fine-tuning](#8).

---

## Model Registration System

All models in FunASR use a decorator-based registration system that enables dynamic model instantiation via the `AutoModel` interface. This system maps short string keys to their corresponding model classes, thus facilitating modularity and ease of integration.

```mermaid
graph TB
    subgraph "Registration"
        A["@tables.register('model_classes', 'Paraformer')"]
        B["class Paraformer(torch.nn.Module)"]
        C["tables.model_classes"]
    end
    
    subgraph "Instantiation"
        D["AutoModel(model='paraformer-zh')"]
        E["name_maps_ms / name_maps_hf"]
        F["model_instance = Paraformer(**config)"]
    end
    
    A --> B
    B --> C
    
    D --> E
    E --> C
    C --> F
```

**Sources:** [funasr/models/paraformer/model.py:29-30](), [funasr/models/sense_voice/model.py:18](), [funasr/models/fsmn_vad_streaming/model.py:15](), [funasr/models/llm_asr/model.py:27-28]()

---

### Registered Model Classes

| Model Class          | Registration Name      | Primary Purpose                                              |
|----------------------|-----------------------|--------------------------------------------------------------|
| `Paraformer`         | `"Paraformer"`         | Non-autoregressive parallel ASR [funasr/models/paraformer/model.py:29]() |
| `ParaformerStreaming`| `"ParaformerStreaming"`| Real-time streaming ASR [funasr/models/paraformer_streaming/model.py:42]() |
| `SeacoParaformer`    | `"SeacoParaformer"`    | Semantic-aware hotword customization [funasr/models/seaco_paraformer/model.py:49]() |
| `ContextualParaformer`| `"ContextualParaformer"`| Paraformer with hotword/context biasing [funasr/models/contextual_paraformer/model.py:45]() |
| `BiCifParaformer`    | `"BiCifParaformer"`    | Paraformer with bidirectional CIF timestamping [funasr/models/bicif_paraformer/model.py:42]() |
| `SenseVoice`         | `"SenseVoice"`         | Multimodal ASR, LID, emotion and event recognition [funasr/models/sense_voice/model.py:21]() |
| `LLMASR`             | `"LLMASR"`             | Large Language Model based ASR [funasr/models/llm_asr/model.py:27]() |
| `CTTransformer`      | `"CTTransformer"`      | Punctuation restoration [funasr/models/ct_transformer/model.py:39]() |
| `FsmnVADStreaming`   | `"FsmnVADStreaming"`   | Voice activity detection (streaming) [funasr/models/fsmn_vad_streaming/model.py:280]() |

---

## Common Model Structure

FunASR ASR models generally follow a modular architecture pattern. Core components are assembled during initialization with flexible configuration injection. The forward pass implements the end-to-end computation including loss calculation.

```mermaid
graph TB
    subgraph "Model Lifecycle Methods"
        FM["__init__(...)"]
        FO["forward(...)"]
        EN["encode(...)"]
    end
    
    subgraph "Component Initialization"
        SPA["self.specaug = tables.specaug_classes.get(...)"]
        NRM["self.normalize = tables.normalize_classes.get(...)"]
        ENC["self.encoder = tables.encoder_classes.get(...)"]
        DEC["self.decoder = tables.decoder_classes.get(...)"]
        CTC["self.ctc = CTC(...)"]
    end
    
    FM --> SPA
    FM --> NRM
    FM --> ENC
    FM --> DEC
    FM --> CTC
    
    FO --> EN
```

**Sources:** [funasr/models/paraformer/model.py:91-187](), [funasr/models/llm_asr/model.py:104-187](), [funasr/models/sense_voice/model.py:109-146]()

---

### Core Methods

#### `__init__` - Component Initialization
Models instantiate key sub-components using the registry system `tables`. For instance, the `Paraformer` initializes encoders, decoders, CTC modules, normalization, and data augmentation modules dynamically based on provided configuration. This enables reusability and composability.

Example: `LLMASR` loads audio encoders that adapt speech features into embedding space suitable for Large Language Models, with user-selectable hubs such as ModelScope or HuggingFace.

**Sources:** [funasr/models/llm_asr/model.py:114-160](), [funasr/models/paraformer/model.py:125-150]()

#### `forward` - Training Forward Pass
The `forward` method integrates the full computation graph for training, typically combining:

- Acoustic encoding
- Attention decoder outputs
- CTC-based losses
- Optional predictor/CIF losses
- Auxiliary losses such as label smoothing

Losses and metrics are computed and returned for training and validation steps.

**Sources:** [funasr/models/paraformer/model.py:168-237](), [funasr/models/llm_asr/model.py:188-230](), [funasr/models/paraformer_streaming/model.py:83-163]()

#### `encode` - Feature Extraction and Encoding
The `encode` method preprocesses input features—applying feature normalization, data augmentation (SpecAugment), then passes through the encoder network. It often ensures deterministic precision by disabling automatic mixed precision (`autocast(False)`).

**Sources:** [funasr/models/paraformer/model.py:239-266](), [funasr/models/paraformer_streaming/model.py:188-200]()

---

## Model Categories and Components

The FunASR model suite is organized into several families tailored for different ASR and speech processing tasks. Each family encapsulates unique advances and architectural decisions.

---

### 5.1 Paraformer Family

The Paraformer family centers around non-autoregressive Transformer models designed for efficient parallel decoding. Key features include:

- Character-level timestamp prediction via CIF (Continuous Integrate-and-Fire) predictors
- Streaming and offline inference modes
- Customization with hotword/context biasing
- Integrated use of encoders, decoders, and CTC auxiliary branches

Variants extend this base with enhancements like bidirectional CIF (BiCifParaformer), semantic-aware biasing (SeacoParaformer), and contextual hotword integration (ContextualParaformer).

For in-depth details on this family, configurations, and usage, see the child page: [Paraformer Family](#5.1).

**Sources:** [funasr/models/paraformer/model.py:30-51](), [funasr/models/seaco_paraformer/model.py:49-58](), [funasr/models/bicif_paraformer/model.py:42-59](), [funasr/models/contextual_paraformer/model.py:45-177]()

---

### 5.2 SenseVoice

SenseVoice is a versatile multi-modal model that supports not only ASR but also:

- Language Identification (LID)
- Emotion Recognition (SER)
- Audio Event Detection (AED)

Its architecture includes specialized components like `MultiHeadedAttentionSANM` and `PositionwiseFeedForward` blocks for robust feature extraction and classification.

SenseVoice incorporates multi-modal inputs and supports advanced speech understanding beyond transcription, providing rich audio intelligence.

For a comprehensive explanation of SenseVoice's architecture and capabilities, refer to: [SenseVoice](#5.2).

**Sources:** [funasr/models/sense_voice/model.py:25-107](), [funasr/models/sense_voice/model.py:99-170]()

---

### 5.3 LLM-ASR Integration

The LLMASR models bridge speech recognition and large language models by using audio adaptors that map acoustic encoder outputs into the language model embedding space (e.g., Qwen or Vicuna models). This integration enables:

- Enhanced contextual understanding
- Language model-driven transcription
- Easy swapping of underlying LLM for different use cases

Variants like FunASRNano, Qwen3-ASR, and GLM-ASR demonstrate flexible LLM-ASR integration strategies.

More detailed design and usage can be found in: [LLM-ASR Integration](#5.3).

**Sources:** [funasr/models/llm_asr/model.py:27-33](), [funasr/models/llm_asr/model.py:162-166]()

---

### 5.4 VAD and Punctuation Models

Voice Activity Detection and punctuation restoration are key auxiliary models in the ASR pipeline:

- **FsmnVADStreaming**: Implements a streaming FSMN (Feedforward Sequential Memory Network) based Voice Activity Detector with clearly defined VAD states (`kVadInStateInSpeechSegment`, etc.). It handles speech segmentation for real-time scenarios with configurable thresholds.

- **CTTransformer**: A Transformer-based model for adding punctuation marks (commas, periods, question marks) to raw ASR output text. It supports both Chinese and English punctuation and enhances downstream readability.

These models are often used as pre- or post-processing modules in FunASR.

For further details, see: [VAD and Punctuation Models](#5.4).

**Sources:** [funasr/models/fsmn_vad_streaming/model.py:44-63, 71-172](), [funasr/models/ct_transformer/model.py:39-191]()

---

### 5.5 Emotion2Vec

Emotion2Vec is a model designed for speech emotion representation and self-supervised pre-training of emotional features from speech. It supports embedding extraction for downstream emotion recognition tasks, facilitating emotion-aware speech applications.

For full documentation, refer to: [Emotion2Vec](#5.5).

**Note:** Detailed sources not included here (refer to Emotion2Vec child page for specifics).

---

### 5.6 Additional Model Architectures

The FunASR toolkit also supports a variety of other model architectures including:

- **Conformer & Branchformer**: Advanced Transformer variants with convolutional modules for improved local feature modeling.
- **Transducer models**: Streaming-capable RNN-T architectures suitable for real-time ASR.
- **Whisper integration**: Leveraging OpenAI Whisper model weights and interfaces.
- **Keyword Spotting (KWS) models**
- **Speaker verification models**: Including CAM++ and ERes2Net architectures specialized for speaker identity verification.

These complementary architectures expand FunASR's coverage of speech processing use cases.

For more information, see: [Additional Model Architectures](#5.6).

**Sources:** General reference to multiple model classes per the project structure, e.g. [funasr/models/transformer/model.py:23-204]().

---

## Architectural Patterns and Model Relationships

### Streaming Models and State Caching

Models such as `ParaformerStreaming` and `FsmnVADStreaming` employ chunk-wise processing and internal caches to enable low-latency streaming inference:

```mermaid
graph TD
    PStreaming["ParaformerStreaming"]
    FSMNVAD["FsmnVADStreaming"]
    CACHE["Cache / State"]
    ENCODER["Encoder Chunk Processing"]
    INFERENCE["Streaming Inference Output"]

    PStreaming -->|uses| CACHE
    FSMNVAD -->|uses| CACHE
    CACHE --> ENCODER
    ENCODER --> INFERENCE
```

These models split input audio into manageable chunks, maintain context via caches, and emit partial transcription or VAD decisions in real-time.

**Sources:** [funasr/models/paraformer_streaming/model.py:43-99](), [funasr/models/fsmn_vad_streaming/model.py:23-30]()

---

### Hotword and Context Biasing

Paraformer variants like `SeacoParaformer` and `ContextualParaformer` incorporate bias encoders (e.g., LSTMs or mean pooling of hotword embeddings) to adapt predictions towards user-specified "hotwords" or contextual keywords.

```mermaid
graph LR
    HOTWORDS["User Hotwords"]
    BIAS_ENCODER["Bias Encoder (LSTM/Embedding)"]
    PARAFORMER["Base Paraformer Model"]
    OUTPUT["ASR Output with Contextual Bias"]

    HOTWORDS --> BIAS_ENCODER
    BIAS_ENCODER --> PARAFORMER
    PARAFORMER --> OUTPUT
```

This pattern enhances recognition accuracy for domain-specific or rare terms.

**Sources:** [funasr/models/seaco_paraformer/model.py:73-89](), [funasr/models/contextual_paraformer/model.py:56-83]()

---

# Summary

FunASR offers a rich, modular collection of ASR model architectures spanning efficient non-autoregressive models (Paraformer family), multi-modal and emotion-aware models (SenseVoice), cutting-edge LLM-integrated solutions, and essential pre/post-processing models such as VAD and punctuation restoration.

All models share a consistent registration and instantiation mechanism, facilitating rapid experimentation and deployment.

For detailed technical specifications, model configurations, and usage instructions, refer to the linked child pages dedicated to each architecture family.

---

# References

- Paraformer base: [funasr/models/paraformer/model.py:29-266]()
- Paraformer streaming: [funasr/models/paraformer_streaming/model.py:42-263]()
- SeacoParaformer: [funasr/models/seaco_paraformer/model.py:49-125]()
- ContextualParaformer: [funasr/models/contextual_paraformer/model.py:45-350]()
- BiCifParaformer: [funasr/models/bicif_paraformer/model.py:42-160]()
- SenseVoice: [funasr/models/sense_voice/model.py:18-180]()
- LLMASR: [funasr/models/llm_asr/model.py:27-230]()
- FSMN-VAD Streaming: [funasr/models/fsmn_vad_streaming/model.py:44-172, 280-430]()
- CT-Transformer Punctuation: [funasr/models/ct_transformer/model.py:39-191]()
- Transformer base: [funasr/models/transformer/model.py:23-197]()

---

# Anchor Links to Child Pages

- [Paraformer Family](#5.1)
- [SenseVoice](#5.2)
- [LLM-ASR Integration](#5.3)
- [VAD and Punctuation Models](#5.4)
- [Emotion2Vec](#5.5)
- [Additional Model Architectures](#5.6)

---

