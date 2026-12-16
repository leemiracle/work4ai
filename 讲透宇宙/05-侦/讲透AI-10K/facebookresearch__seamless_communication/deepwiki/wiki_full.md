# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [setup.py](setup.py)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/m4t/finetune/dataset.py](src/seamless_communication/cli/m4t/finetune/dataset.py)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This document provides a technical introduction to the Seamless Communication project, a family of AI models designed for multilingual and multimodal translation. It covers the core architecture, available models, and supported translation tasks. For specific usage guides, see [Usage Guides](#3), and for detailed model architecture descriptions, see [Model Architecture](#2).

## Seamless Communication Model Family

Seamless Communication comprises a family of models for multilingual and multimodal translation:

```mermaid
graph TD
    A["Seamless Communication"] --> B["SeamlessM4T"]
    A --> C["SeamlessExpressive"]
    A --> D["SeamlessStreaming"]
    A --> E["W2v-BERT 2.0 Speech Encoder"]
    
    B --> B1["v2-Large"]
    B --> B2["v1-Large"]
    B --> B3["v1-Medium"]
    B --> B4["v1-Small"]
    
    C --> H["Prosody Preservation"]
    D --> I["Real-time Translation"]
    
    B1 -.-> F["UnitY2 Architecture"]
    B2 -.-> G["UnitY Architecture"]
    B3 -.-> G
    B4 -.-> G
    
    E -.-> J["Used by all models"]
```

Sources: [README.md:3-4](), [README.md:28-40](), [README.md:45-61]()

- **SeamlessM4T**: The foundational Massively Multilingual and Multimodal Machine Translation model
- **SeamlessExpressive**: Extends translation capabilities to preserve prosody and voice style
- **SeamlessStreaming**: Enables real-time/simultaneous translation
- **Seamless**: A unified model combining expressive and streaming capabilities

## Core Capabilities

The Seamless Communication models support the following translation tasks:

```mermaid
graph LR
    subgraph "Input Modalities"
        Speech["Speech Input"]
        Text["Text Input"]
    end
    
    subgraph "Tasks"
        S2ST["Speech-to-Speech Translation"]
        S2TT["Speech-to-Text Translation"]
        T2ST["Text-to-Speech Translation"]
        T2TT["Text-to-Text Translation"]
        ASR["Automatic Speech Recognition"]
    end
    
    subgraph "Output Modalities"
        OutputSpeech["Speech Output"]
        OutputText["Text Output"]
    end
    
    Speech --> S2ST
    Speech --> S2TT
    Speech --> ASR
    Text --> T2ST
    Text --> T2TT
    
    S2ST --> OutputSpeech
    T2ST --> OutputSpeech
    S2TT --> OutputText
    T2TT --> OutputText
    ASR --> OutputText
```

Sources: [README.md:31-37](), [README.md:56-60]()

The models can handle approximately 100 languages for both text and speech modalities.

## Technical Architecture

The Seamless Communication system is built around several key components that work together to enable multilingual and multimodal translation:

```mermaid
graph TD
    subgraph "Front-end Processing"
        AudioPrep["Audio Preprocessing"]
        AudioPrep --> Denoise["Demucs Denoising"]
        AudioPrep --> Segment["Silero VAD Segmentation"]
        AudioPrep --> Features["Filter Bank Feature Extraction"]
        TextPrep["Text Preprocessing"]
    end
    
    subgraph "Core Models"
        SpeechEnc["W2v-BERT 2.0 Speech Encoder"]
        TextEnc["Text Encoder"]
        TextDec["Text Decoder"]
        UnitDec["Unit Decoder"]
        Vocoder["Neural Vocoder"]
    end
    
    subgraph "Model Variants"
        M4T["SeamlessM4T Models"]
        Express["SeamlessExpressive"]
        Stream["SeamlessStreaming"]
    end
    
    Features --> SpeechEnc
    TextPrep --> TextEnc
    SpeechEnc --> TextDec
    TextEnc --> TextDec
    SpeechEnc --> UnitDec
    TextEnc --> UnitDec
    TextDec --> |"For Text Output"| OutputText["Text Output"]
    UnitDec --> |"Discrete Units"| Vocoder
    Vocoder --> OutputSpeech["Speech Output"]
```

Sources: [README.md:66-68](), [src/seamless_communication/inference/README.md:18-95]()

### Key Components

1. **W2v-BERT 2.0 Speech Encoder**: A Conformer-based encoder that processes speech input into representations
2. **UnitY/UnitY2 Architecture**: The backbone architecture for SeamlessM4T models
3. **Vocoder**: Converts discrete units to speech waveforms (different versions available)

## Available Models

The following models are available in the Seamless Communication family:

| Model Name | Version | Size | Architecture | Key Features |
|------------|---------|------|--------------|--------------|
| SeamlessM4T | v2-Large | 2.3B | UnitY2 | Latest model with improved quality and inference latency |
| SeamlessM4T | v1-Large | 2.3B | UnitY | Original large model |
| SeamlessM4T | v1-Medium | 1.2B | UnitY | Medium-sized model |
| SeamlessM4T | v1-Small | 281M | UnitY | On-device optimized model |
| SeamlessExpressive | - | - | - | Preserves prosody and voice style |
| SeamlessStreaming | - | 2.5B | - | Real-time translation with streaming capabilities |

Sources: [README.md:138-144](), [README.md:146-152](), [README.md:154-156]()

## Software Components and CLI Tools

The codebase includes several command-line interfaces for working with the models:

| CLI Command | Purpose |
|-------------|---------|
| `m4t_predict` | Run inference with SeamlessM4T models |
| `m4t_evaluate` | Evaluate model performance |
| `m4t_finetune` | Fine-tune SeamlessM4T models |
| `m4t_prepare_dataset` | Prepare datasets for fine-tuning |
| `m4t_audio_to_units` | Convert audio to discrete units |
| `expressivity_predict` | Run inference with SeamlessExpressive |
| `expressivity_evaluate` | Evaluate SeamlessExpressive |
| `streaming_evaluate` | Evaluate SeamlessStreaming |

Sources: [setup.py:36-47](), [README.md:89-99](), [README.md:109-112]()

## Integration with External Libraries

Seamless Communication depends on several key libraries developed by Meta:

1. **fairseq2**: Provides sequence modeling components for machine translation and other tasks
2. **SONAR and BLASER 2.0**: Tools for multilingual and multimodal sentence embeddings and evaluation
3. **stopes**: Tools for mining training datasets for translation models
4. **SimulEval**: Library for evaluating simultaneous translation models

Sources: [README.md:258-273]()

## Audio Processing Features

The system includes sophisticated audio preprocessing capabilities:

1. **Denoising with Demucs**: Removes noise from input audio
2. **Segmentation with Silero VAD**: Segments long audio recordings based on voice activity detection
3. **Filter Bank Feature Extraction**: Converts waveforms to features suitable for the models

Sources: [src/seamless_communication/inference/README.md:18-95]()

---

# Page: Model Architecture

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

# Page: SeamlessM4T

# SeamlessM4T

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [docs/m4t/README.md](docs/m4t/README.md)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/m4t/predict/README.md](src/seamless_communication/cli/m4t/predict/README.md)
- [src/seamless_communication/cli/m4t/predict/predict.py](src/seamless_communication/cli/m4t/predict/predict.py)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



SeamlessM4T (Massively Multilingual & Multimodal Machine Translation) is a foundational all-in-one machine translation model that enables high-quality translation between speech and text in nearly 100 languages. This page details the model architecture, capabilities, and available versions of SeamlessM4T. For information about other models in the Seamless family, see [Model Architecture](#2), [SeamlessExpressive](#2.2), or [SeamlessStreaming](#2.3).

## Model Overview

SeamlessM4T is a unified translation model that supports multiple tasks without relying on separate models:

- Speech-to-speech translation (S2ST)
- Speech-to-text translation (S2TT)
- Text-to-speech translation (T2ST)
- Text-to-text translation (T2TT)
- Automatic speech recognition (ASR)

The model provides extensive language coverage with:
- 101 languages for speech input
- 96 languages for text input/output
- 35 languages for speech output

## Architecture

SeamlessM4T comes in two major versions with different underlying architectures:

- **SeamlessM4T v1**: Based on the UnitY architecture, a two-pass direct speech-to-speech translation system that first generates textual representations and subsequently predicts discrete acoustic units.

- **SeamlessM4T v2**: Based on the UnitY2 architecture, which introduces hierarchical character-to-unit upsampling and non-autoregressive text-to-unit decoding, improving both quality and inference speed compared to v1.

**SeamlessM4T Model Architecture**

```mermaid
graph TD
    A["Input"] --> B{"Input Type"}
    B -->|"Speech"| C["Speech Encoder<br>(W2v-BERT 2.0)"]
    B -->|"Text"| D["Text Encoder"]
    
    C --> E["Text Decoder"]
    D --> E
    
    E --> F["Text Output"]
    
    subgraph "Speech Output Path"
        E --> G["Unit Decoder"]
        G --> H["Vocoder"]
        H --> I["Speech Output"]
    end
    
    subgraph "UnitY Architecture (v1)"
        J["Autoregressive<br>Text-to-Unit Decoding"]
    end
    
    subgraph "UnitY2 Architecture (v2)"
        K["Non-Autoregressive<br>Text-to-Unit Decoding"]
        L["Hierarchical<br>Character-to-Unit<br>Upsampling"]
    end
```

Sources: [docs/m4t/README.md:20-26](docs/m4t/README.md:20-26), [README.md:28-40](README.md:28-40)

## Available Models

Three main variants of SeamlessM4T are available:

| Model Name | Parameters | Architecture | Primary Vocoder |
|------------|------------|--------------|----------------|
| SeamlessM4T v2 Large | 2.3B | UnitY2 | vocoder_v2 |
| SeamlessM4T v1 Large | 2.3B | UnitY | vocoder_36langs |
| SeamlessM4T v1 Medium | 1.2B | UnitY | vocoder_36langs |

Sources: [docs/m4t/README.md:30-36](docs/m4t/README.md:30-36), [README.md:138-144](README.md:138-144)

## Inference Pipeline

The SeamlessM4T inference pipeline processes different input types and generates corresponding outputs through a series of components:

**SeamlessM4T Inference Workflow**

```mermaid
graph TD
    Input["Input"] --> InputType{"Input Type"}
    
    InputType -->|"Speech"| SpeechProcess["Speech Processing"]
    InputType -->|"Text"| TextProcess["Text Processing"]
    
    SpeechProcess -->|"Optional"| Denoise["Denoising (Demucs)"]
    Denoise -->|"Optional"| Segment["Segmentation (Silero VAD)"]
    Segment --> FBank["Filter Bank Features"]
    
    SpeechProcess --> SpeechEnc["Speech Encoder<br>(W2v-BERT 2.0)"]
    TextProcess --> TextEnc["Text Encoder"]
    
    FBank --> SpeechEnc
    SpeechEnc --> TextDec["Text Decoder"]
    TextEnc --> TextDec
    
    TextDec --> TaskType{"Task Type"}
    
    TaskType -->|"S2TT/T2TT/ASR"| TextOut["Text Output"]
    
    TaskType -->|"S2ST/T2ST"| UnitDec["Unit Decoder"]
    UnitDec --> Vocoder["Vocoder"]
    Vocoder --> SpeechOut["Speech Output"]
```

Sources: [src/seamless_communication/inference/README.md:18-95](src/seamless_communication/inference/README.md:18-95), [src/seamless_communication/cli/m4t/predict/predict.py:26-147](src/seamless_communication/cli/m4t/predict/predict.py:26-147)

## Usage

### Command Line Interface

Basic CLI usage examples:

```bash
# S2ST: Speech-to-Speech Translation
m4t_predict <path_to_input_audio> --task s2st --tgt_lang <tgt_lang> --output_path <path_to_save_audio> --model_name seamlessM4T_v2_large

# S2TT: Speech-to-Text Translation
m4t_predict <path_to_input_audio> --task s2tt --tgt_lang <tgt_lang> --model_name seamlessM4T_v2_large

# T2TT: Text-to-Text Translation
m4t_predict <input_text> --task t2tt --tgt_lang <tgt_lang> --src_lang <src_lang> --model_name seamlessM4T_v2_large

# T2ST: Text-to-Speech Translation
m4t_predict <input_text> --task t2st --tgt_lang <tgt_lang> --src_lang <src_lang> --output_path <path_to_save_audio> --model_name seamlessM4T_v2_large

# ASR: Automatic Speech Recognition
m4t_predict <path_to_input_audio> --task asr --tgt_lang <tgt_lang> --model_name seamlessM4T_v2_large
```

Sources: [src/seamless_communication/cli/m4t/predict/README.md:8-31](src/seamless_communication/cli/m4t/predict/README.md:8-31), [docs/m4t/README.md:49-64](docs/m4t/README.md:49-64)

### Python API

Using the `Translator` class:

```python
import torch
import torchaudio
from seamless_communication.inference import Translator
from fairseq2.generation import SequenceGeneratorOptions

# Initialize a Translator object with a multitask model and vocoder
translator = Translator(
    "seamlessM4T_v2_large",
    "vocoder_v2", 
    torch.device("cuda:0"), 
    torch.float16
)

# Configure generation options
text_generation_opts = SequenceGeneratorOptions(
    beam_size=5,
    soft_max_seq_len=(1, 200),
)
unit_generation_opts = SequenceGeneratorOptions(
    beam_size=5,
    soft_max_seq_len=(25, 50),
)

# For S2ST (Speech-to-Speech Translation)
text_output, speech_output = translator.predict(
    input="path/to/audio.wav",
    task_str="S2ST",
    tgt_lang="fra",
    text_generation_opts=text_generation_opts,
    unit_generation_opts=unit_generation_opts
)

# Save the generated audio
torchaudio.save(
    "output.wav",
    speech_output.audio_wavs[0][0].cpu(),
    sample_rate=speech_output.sample_rate,
)
```

Sources: [docs/m4t/README.md:66-125](docs/m4t/README.md:66-125), [src/seamless_communication/cli/m4t/predict/README.md:33-126](src/seamless_communication/cli/m4t/predict/README.md:33-126)

### Hugging Face Transformers Integration

SeamlessM4T is also available in the 🤗 Transformers library:

```python
import torchaudio
from transformers import AutoProcessor, SeamlessM4Tv2Model

processor = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
model = SeamlessM4Tv2Model.from_pretrained("facebook/seamless-m4t-v2-large")

# From text
text_inputs = processor(text="Hello, my dog is cute", src_lang="eng", return_tensors="pt")
audio_array_from_text = model.generate(**text_inputs, tgt_lang="rus")[0].cpu().squeeze()

# From audio
audio, orig_freq = torchaudio.load("audio.wav")
audio = torchaudio.functional.resample(audio, orig_freq=orig_freq, new_freq=16_000)
audio_inputs = processor(audios=audio, return_tensors="pt")
audio_array_from_audio = model.generate(**audio_inputs, tgt_lang="rus")[0].cpu().squeeze()
```

For text-only tasks, dedicated models are available:

```python
from transformers import AutoProcessor, SeamlessM4Tv2ForTextToText

processor = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
model = SeamlessM4Tv2ForTextToText.from_pretrained("facebook/seamless-m4t-v2-large")

text_inputs = processor(text="Hello, my dog is cute", src_lang="eng", return_tensors="pt")
decoder_input_ids = model.generate(**text_inputs, tgt_lang="bul")[0].tolist()
translated_text = processor.decode(decoder_input_ids, skip_special_tokens=True)
```

Sources: [docs/m4t/README.md:162-229](docs/m4t/README.md:162-229)

## Advanced Features

### Audio Preprocessing

SeamlessM4T includes features for handling challenging audio inputs:

#### Denoising with Demucs

```python
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cpu"),
    dtype=torch.float32,
)

denoise_config = DenoisingConfig(float32=True)
txt = transcriber.transcribe(
    audio="example.wav", 
    src_lang="eng", 
    denoise=True, 
    denoise_config=denoise_config
)
```

#### Segmentation with Silero VAD

For long audio inputs, automatic segmentation is available:

```python
transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cpu"),
    dtype=torch.float32,
)

txt = transcriber.transcribe(
    audio="long_example.wav", 
    src_lang="eng", 
    chunk_size_sec=10,     # Chunk size in seconds (default: 20)
    pause_length_sec=0.5   # Silence duration between segments (default: 1)
)
```

Sources: [src/seamless_communication/inference/README.md:18-95](src/seamless_communication/inference/README.md:18-95)

### Generation Configuration

SeamlessM4T supports extensive configuration options for text and unit generation:

| Option | Description | Default |
|--------|-------------|---------|
| `text_generation_beam_size` | Beam size for text decoding | 5 |
| `text_generation_max_len_a` | `a` in `ax + b` length formula | 1 |
| `text_generation_max_len_b` | `b` in `ax + b` length formula | 200 |
| `text_generation_ngram_blocking` | Prevent repetitive n-grams | False |
| `no_repeat_ngram_size` | Size of n-gram to block | 4 |
| `unit_generation_beam_size` | Beam size for unit decoding | 5 |
| `unit_generation_max_len_a` | `a` in `ax + b` length formula | 25 |
| `unit_generation_max_len_b` | `b` in `ax + b` length formula | 50 |
| `unit_generation_ngram_blocking` | Prevent repetitive n-grams | False |
| `unit_generation_ngram_filtering` | Remove consecutive repeated n-grams | False |
| `text_unk_blocking` | Block UNK token generation | False |

Sources: [src/seamless_communication/cli/m4t/predict/predict.py:26-156](src/seamless_communication/cli/m4t/predict/predict.py:26-156)

## Language Support

SeamlessM4T supports a comprehensive set of languages. The table below shows a sample of supported languages with their language codes and supported modalities:

| Code | Language | Source | Target |
|------|----------|--------|--------|
| arb | Modern Standard Arabic | Speech, Text | Speech, Text |
| ben | Bengali | Speech, Text | Speech, Text |
| cat | Catalan | Speech, Text | Speech, Text |
| cmn | Mandarin Chinese | Speech, Text | Speech, Text |
| eng | English | Speech, Text | Speech, Text |
| fra | French | Speech, Text | Speech, Text |
| deu | German | Speech, Text | Speech, Text |
| hin | Hindi | Speech, Text | Speech, Text |
| ita | Italian | Speech, Text | Speech, Text |
| jpn | Japanese | Speech, Text | Speech, Text |
| kor | Korean | Speech, Text | Speech, Text |
| por | Portuguese | Speech, Text | Speech, Text |
| rus | Russian | Speech, Text | Speech, Text |
| spa | Spanish | Speech, Text | Speech, Text |
| swe | Swedish | Speech, Text | Speech, Text |
| tha | Thai | Speech, Text | Speech, Text |
| tur | Turkish | Speech, Text | Speech, Text |
| vie | Vietnamese | Speech, Text | Speech, Text |

Note: The full list includes approximately 101 languages for speech input, 96 languages for text input/output, and 35 languages for speech output. For the complete list, refer to the documentation.

Sources: [docs/m4t/README.md:235-347](docs/m4t/README.md:235-347)

## W2v-BERT 2.0 Speech Encoder

At the core of SeamlessM4T is the W2v-BERT 2.0 speech encoder, which is based on a Conformer architecture. To use the speech encoder directly:

```python
import torch
from fairseq2.data.audio import AudioDecoder, WaveformToFbankConverter
from fairseq2.memory import MemoryBlock
from fairseq2.nn.padding import get_seqs_and_padding_mask
from fairseq2.data import Collater
from pathlib import Path
from seamless_communication.models.conformer_shaw import load_conformer_shaw_model

# Load the model
model = load_conformer_shaw_model("conformer_shaw", device=device, dtype=dtype)
model.eval()

# Prepare audio processing components
audio_decoder = AudioDecoder(dtype=torch.float32, device=device)
fbank_converter = WaveformToFbankConverter(
    num_mel_bins=80,
    waveform_scale=2**15,
    channel_last=True,
    standardize=True,
    device=device,
    dtype=dtype,
)
collater = Collater(pad_value=1)

# Process the audio
with Path(audio_wav_path).open("rb") as fb:
    block = MemoryBlock(fb.read())

decoded_audio = audio_decoder(block)
src = collater(fbank_converter(decoded_audio))["fbank"]
seqs, padding_mask = get_seqs_and_padding_mask(src)

# Forward pass through the encoder
with torch.inference_mode():
  seqs, padding_mask = model.encoder_frontend(seqs, padding_mask)
  seqs, padding_mask = model.encoder(seqs, padding_mask)
```

Sources: [README.md:167-205](README.md:167-205), [src/seamless_communication/cards/conformer_shaw.yaml:1-11](src/seamless_communication/cards/conformer_shaw.yaml:1-11)

---

# Page: SeamlessExpressive

# SeamlessExpressive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [demo/expressive/app.py](demo/expressive/app.py)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/expressivity/__init__.py](src/seamless_communication/cli/expressivity/__init__.py)
- [src/seamless_communication/cli/expressivity/data/__init__.py](src/seamless_communication/cli/expressivity/data/__init__.py)
- [src/seamless_communication/cli/expressivity/evaluate/evaluate.py](src/seamless_communication/cli/expressivity/evaluate/evaluate.py)
- [src/seamless_communication/cli/expressivity/evaluate/run_asr_bleu.py](src/seamless_communication/cli/expressivity/evaluate/run_asr_bleu.py)
- [src/seamless_communication/cli/expressivity/predict/__init__.py](src/seamless_communication/cli/expressivity/predict/__init__.py)
- [src/seamless_communication/cli/expressivity/predict/predict.py](src/seamless_communication/cli/expressivity/predict/predict.py)
- [src/seamless_communication/cli/expressivity/predict/pretssel_generator.py](src/seamless_communication/cli/expressivity/predict/pretssel_generator.py)
- [src/seamless_communication/cli/streaming/README.md](src/seamless_communication/cli/streaming/README.md)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



SeamlessExpressive is a speech-to-speech translation model that captures and preserves aspects of prosody such as speech rate and pauses, while maintaining the style of the speaker's voice and high translation quality. It's part of the Seamless Communication family of AI models, which also includes SeamlessM4T (see [SeamlessM4T](#2.1)) and SeamlessStreaming (see [SeamlessStreaming](#2.3)).

For information about the base translation capabilities provided by SeamlessM4T, see the [SeamlessM4T page](#2.1). For real-time translation capabilities, see the [SeamlessStreaming page](#2.3).

Sources: [README.md:45-49]()

## Model Overview

SeamlessExpressive builds upon the SeamlessM4T model to add expressive capabilities, focusing on preserving the prosodic elements of speech during translation. These elements include speech rate, pauses, and emphasis, which are crucial for preserving the natural flow, emotion, and intent in the translated speech.

The model maintains high content translation quality while preserving voice characteristics across languages. It's designed for speech-to-speech translation (S2ST) tasks where maintaining the expressive elements of the original speech is important.

### Supported Languages

SeamlessExpressive currently provides high-quality expressive speech-to-speech translation between the following languages:

| Language | Code |
|----------|------|
| English  | eng  |
| French   | fra  |
| German   | deu  |
| Spanish  | spa  |

Experimental support is also available for:
- Mandarin Chinese (cmn)
- Italian (ita)

Sources: [demo/expressive/app.py:235-240](), [README.md:111-111]()

## Architecture

SeamlessExpressive extends the capabilities of the SeamlessM4T architecture by incorporating prosody preservation mechanisms. Here's how the system is structured:

```mermaid
flowchart TD
    subgraph "SeamlessExpressive Architecture"
        A["Input Speech"] --> B["Speech Encoder"]
        B --> C["Text Decoder"]
        B --> D["Unit Decoder"]
        
        C --> E["Translated Text\n(with prosody tokens)"]
        D --> F["Discrete Units"]
        
        B --> G["Prosody Encoder"]
        G --> H["Prosody Information"]
        
        F --> I["PretsselGenerator"]
        H --> I
        I --> J["Output Speech\n(with preserved prosody)"]
    end
```

### Key Components

1. **Speech Encoder**: Transforms input speech into embeddings that capture both linguistic content and prosodic information.

2. **Text Decoder**: Generates translated text with special prosody tokens (e.g., '*' for emphasis, '=' for pauses).

3. **Unit Decoder**: Converts speech embeddings into discrete speech units for the target language.

4. **Prosody Encoder**: Extracts prosodic features from the source speech, such as rhythm, pauses, and emphasis.

5. **PretsselGenerator**: Uses the discrete units and prosody information to generate expressive speech in the target language.

Sources: [src/seamless_communication/cli/expressivity/predict/predict.py:84-103](), [src/seamless_communication/cli/expressivity/predict/pretssel_generator.py:24-55]()

## Inference Pipeline

The following diagram illustrates the inference pipeline for SeamlessExpressive:

```mermaid
sequenceDiagram
    participant User
    participant Translator as "Translator Class"
    participant PretsselGenerator as "PretsselGenerator"
    participant Output as "Output (Audio + Text)"
    
    User->>Translator: Input Audio + Target Language
    Note over Translator: Extract features from audio
    Note over Translator: Compute normalized filterbank features
    Note over Translator: Compute GCMVN filterbank features
    Translator->>Translator: predict() with prosody_encoder_input
    Translator-->>User: Translated Text (with prosody tokens)
    Translator-->>PretsselGenerator: Unit Output + Prosody Encoder Input
    PretsselGenerator->>PretsselGenerator: Generate waveform with preserved prosody
    PretsselGenerator-->>Output: Speech Output (WAV)
    Note over Output: Remove prosody tokens from text
    Output-->>User: Final Output (Audio + Text)
```

Sources: [src/seamless_communication/cli/expressivity/predict/predict.py:148-173](), [src/seamless_communication/cli/expressivity/predict/pretssel_generator.py:56-100]()

## Prosody Preservation

SeamlessExpressive preserves expressive elements through a specialized mechanism:

1. **Prosody Extraction**: The model extracts prosodic features from the source speech using normalized filterbank features.

2. **Prosody Tokens**: The text decoder includes special tokens for prosodic events:
   - `*` for emphasis
   - `=` for pauses

3. **Duration Modeling**: The model captures timing information to preserve speech rate and rhythm.

4. **Voice Style Transfer**: The specialized PretsselVocoder retains voice quality while adapting to the target language.

5. **Duration Control**: A duration factor parameter (default: 1.0) can be used to adjust the speech rate of the generated audio.

```mermaid
flowchart LR
    subgraph "Prosody Preservation Process"
        A["Source Audio"] --> B["Feature Extraction"]
        B --> C["GCMVN Features"]
        C --> D["Prosody Encoder"]
        D --> E["Prosody Representation"]
        
        F["Discrete Units"] --> G["PretsselVocoder"]
        E --> G
        G --> H["Expressive Speech Output"]
    end
```

Sources: [src/seamless_communication/cli/expressivity/predict/predict.py:42-46](), [src/seamless_communication/cli/expressivity/predict/predict.py:60-65]()

## Implementation Details

### Key Classes

The implementation relies on several key classes:

1. **Translator**: Handles the core translation functionality, converting input speech to translated text and discrete units.

2. **PretsselGenerator**: Specialized vocoder that converts discrete units to speech while preserving prosody.

3. **WaveformToFbankConverter**: Converts raw waveforms to filterbank features for model input.

4. **SequenceGeneratorOptions**: Controls the generation process, including beam size and n-gram blocking.

```mermaid
classDiagram
    class Translator {
        +predict(input, task, tgt_lang, prosody_encoder_input)
        -model
        -vocoder
    }
    
    class PretsselGenerator {
        +predict(units, tgt_lang, prosody_encoder_input)
        -pretssel_model
        -unit_collate
        -duration_collate
    }
    
    class BatchedSpeechOutput {
        +units
        +audio_wavs
        +sample_rate
    }
    
    Translator --> PretsselGenerator : uses
    PretsselGenerator --> BatchedSpeechOutput : produces
```

Sources: [src/seamless_communication/cli/expressivity/predict/pretssel_generator.py:24-101](), [src/seamless_communication/cli/expressivity/predict/predict.py:87-92]()

### Feature Processing

The audio processing pipeline involves several steps:

1. **Audio Loading**: Loading and resampling to 16kHz
2. **Feature Extraction**: Converting to 80-dimensional filterbank features
3. **Normalization**: 
   - Standard normalization (zero mean, unit variance)
   - GCMVN (Global Cepstral Mean and Variance Normalization)
4. **Collation**: Batching examples with appropriate padding

Sources: [src/seamless_communication/cli/expressivity/predict/predict.py:101-127](), [src/seamless_communication/cli/expressivity/evaluate/evaluate.py:91-97]()

## Using SeamlessExpressive

### CLI Usage

SeamlessExpressive can be used from the command line with the `expressivity_predict` command:

```bash
expressivity_predict <path_to_input_audio> --tgt_lang <tgt_lang> --model_name seamless_expressivity --vocoder_name vocoder_pretssel --output_path <path_to_save_audio>
```

Optional parameters:
- `--duration_factor`: Adjust speech rate (default: 1.0)
- `--gated-model-dir`: Path to model directory containing the vocoder checkpoints

Sources: [README.md:110-112](), [src/seamless_communication/cli/expressivity/predict/predict.py:50-66]()

### Accessing the Model

SeamlessExpressive requires authorization via a request form. The model artifacts can be obtained by:

1. Submitting a request through the [request form](https://ai.meta.com/resources/models-and-libraries/seamless-downloads/)
2. Upon approval, you'll receive download links for the model artifacts
3. The model is subject to the Seamless License and Acceptable Use Policy

Sources: [README.md:146-151]()

### Integration Example

Here's how to use SeamlessExpressive in a Python application:

```python
import torch
import torchaudio
from fairseq2.data import SequenceData
from seamless_communication.inference import Translator
from seamless_communication.cli.expressivity.predict.pretssel_generator import PretsselGenerator
from seamless_communication.models.unity import load_unity_unit_tokenizer, load_gcmvn_stats

# Initialize components
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
dtype = torch.float16 if torch.cuda.is_available() else torch.float32

# Load models
model_name = "seamless_expressivity"
vocoder_name = "vocoder_pretssel"
unit_tokenizer = load_unity_unit_tokenizer(model_name)

# Create translator and generator
translator = Translator(model_name, vocoder_name_or_card=None, device=device, dtype=dtype)
pretssel_generator = PretsselGenerator(vocoder_name, vocab_info=unit_tokenizer.vocab_info, device=device, dtype=dtype)

# Process audio
# [code to load and preprocess audio...]

# Translate with prosody preservation
text_output, unit_output = translator.predict(
    src,
    "s2st",
    tgt_lang="fra",  # target language
    prosody_encoder_input=src_gcmvn,
    duration_factor=1.0
)

# Generate speech
speech_output = pretssel_generator.predict(
    unit_output.units,
    tgt_lang="fra",
    prosody_encoder_input=src_gcmvn
)

# Save output
torchaudio.save("output.wav", speech_output.audio_wavs[0][0].cpu(), sample_rate=speech_output.sample_rate)
```

Sources: [src/seamless_communication/cli/expressivity/predict/predict.py:84-175]()

## Evaluation

SeamlessExpressive can be evaluated using the `expressivity_evaluate` command, which processes a dataset and generates metrics. The evaluation pipeline:

1. Processes a TSV file containing audio paths and reference texts
2. Performs inference on each example
3. Saves outputs (text, discrete units, audio files)
4. Calculates metrics such as ASR-BLEU

Key metrics for SeamlessExpressive include:
- Content preservation (BLEU score)
- Prosody similarity measures 
- Voice similarity measures

```bash
expressivity_evaluate <test_set_tsv> \
  --gated-model-dir <model_dir> --task s2st --tgt_lang <tgt_lang> \
  --audio_root_dir "" --output_path <output_dir> --ref_field <reference_column> \
  --model_name seamless_expressivity --vocoder_name vocoder_pretssel \
  --text_unk_blocking True --duration_factor <dfactor>
```

Sources: [README.md:213-227](), [src/seamless_communication/cli/expressivity/evaluate/evaluate.py:116-165](), [src/seamless_communication/cli/expressivity/evaluate/run_asr_bleu.py:15-29]()

## Relationship to Other Seamless Models

SeamlessExpressive is part of the broader Seamless Communication ecosystem:

```mermaid
flowchart TD
    A["Seamless Communication"] --> B["SeamlessM4T"]
    A --> C["SeamlessExpressive"]
    A --> D["SeamlessStreaming"]
    A --> E["Seamless (Unified Model)"]
    
    B -->|"Foundation for"| C
    C -->|"Expressive component of"| E
    D -->|"Streaming component of"| E
    
    subgraph "Model Capabilities"
        B1["Multilingual Translation"]
        C1["Prosody Preservation"]
        D1["Real-time Translation"]
        E1["Unified Capabilities"]
    end
    
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```

**Seamless** (the unified model) combines the expressive capabilities of SeamlessExpressive with the streaming abilities of SeamlessStreaming.

Sources: [README.md:1-4](), [README.md:63-66]()

## Datasets

Two expressive speech-to-speech translation datasets were created for training and evaluating SeamlessExpressive:

1. **mExpresso**: A dataset containing expressive speech translations between English and five other languages (French, German, Italian, Mandarin, Spanish).

2. **mDRAL**: Another dataset for expressive translation between the same language pairs.

Additionally, the SeamlessAlignExpressive dataset is a large-scale (11k+ hours) collection of multilingual audio alignments for expressive translation, created using an automated expressive alignment procedure.

Sources: [README.md:246-251]()

## Limitations and Considerations

- SeamlessExpressive is optimized for specific language pairs
- The model is subject to the Seamless License and Acceptable Use Policy
- Audio length is limited (10 seconds is recommended for demo usage)
- The model works best with clear audio input

Sources: [demo/expressive/app.py:158-158]()

---

# Page: SeamlessStreaming

# SeamlessStreaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [demo/expressive/app.py](demo/expressive/app.py)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/expressivity/__init__.py](src/seamless_communication/cli/expressivity/__init__.py)
- [src/seamless_communication/cli/expressivity/data/__init__.py](src/seamless_communication/cli/expressivity/data/__init__.py)
- [src/seamless_communication/cli/expressivity/evaluate/evaluate.py](src/seamless_communication/cli/expressivity/evaluate/evaluate.py)
- [src/seamless_communication/cli/expressivity/evaluate/run_asr_bleu.py](src/seamless_communication/cli/expressivity/evaluate/run_asr_bleu.py)
- [src/seamless_communication/cli/expressivity/predict/__init__.py](src/seamless_communication/cli/expressivity/predict/__init__.py)
- [src/seamless_communication/cli/expressivity/predict/predict.py](src/seamless_communication/cli/expressivity/predict/predict.py)
- [src/seamless_communication/cli/expressivity/predict/pretssel_generator.py](src/seamless_communication/cli/expressivity/predict/pretssel_generator.py)
- [src/seamless_communication/cli/streaming/README.md](src/seamless_communication/cli/streaming/README.md)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)
- [src/seamless_communication/streaming/agents/dual_vocoder_agent.py](src/seamless_communication/streaming/agents/dual_vocoder_agent.py)
- [src/seamless_communication/streaming/agents/online_unit_decoder.py](src/seamless_communication/streaming/agents/online_unit_decoder.py)
- [src/seamless_communication/streaming/agents/online_vocoder.py](src/seamless_communication/streaming/agents/online_vocoder.py)
- [src/seamless_communication/streaming/agents/seamless_s2st.py](src/seamless_communication/streaming/agents/seamless_s2st.py)

</details>



## Introduction

SeamlessStreaming is a streaming translation model designed for real-time speech translation. It enables simultaneous translation with low latency while maintaining high quality output. Unlike other Seamless models like [SeamlessM4T](2.1) which process inputs in a non-streaming fashion, SeamlessStreaming is specifically optimized for real-time applications where inputs arrive incrementally.

The model supports speech as input modality with both speech and text as possible output modalities. Specifically, it handles:

- Speech-to-speech translation (S2ST)
- Speech-to-text translation (S2TT)
- Automatic speech recognition (ASR)

SeamlessStreaming serves as the foundation for the unified Seamless model, which combines streaming capabilities with expressive speech translation from [SeamlessExpressive](2.2).

Sources: [README.md:50-61](), [README.md:152-156]()

## Architecture Overview

SeamlessStreaming uses a pipeline-based architecture with specialized agents handling different stages of the translation process. The system processes audio in chunks, enabling real-time translation with minimal latency.

```mermaid
flowchart TD
    subgraph "Audio Input Processing"
        A["Input Audio"] --> B["OnlineFeatureExtractor"]
        B --> C["SileroVAD"]
        B --> D["OfflineWav2VecBertEncoder"]
    end

    subgraph "Translation Processing"
        D --> E["UnitYMMATextDecoder"]
        E --> F["UnitYDetokenizer"]
        E --> G["NARUnitYUnitDecoder"]
    end

    subgraph "Audio Output Generation"
        G --> H["VocoderAgent/PretsselVocoderAgent"]
        G --> I["DualVocoderAgent"]
    end

    C --> |"VAD Segments"| B
    H --> J["Speech Output"]
    I --> J
    F --> K["Text Output"]

    style A fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
    style K fill:#f9f9f9,stroke:#333
```

Sources: [src/seamless_communication/streaming/agents/seamless_s2st.py:34-65](), [README.md:114-116]()

## Key Components

### Agent Pipeline Architecture

SeamlessStreaming uses a flexible agent-based architecture where each agent specializes in a specific part of the translation process. Agents communicate through a pipeline pattern, passing processed data to the next agent in the chain.

```mermaid
classDiagram
    class UnitYAgentPipeline {
        +pipeline: List[Agent]
        +load_models()
        +build_pipeline()
    }
    
    class UnitYAgentTreePipeline {
        +pipeline: Dict[Agent, List[Agent]]
        +load_models()
        +build_pipeline()
    }
    
    class SeamlessS2STAgent {
        +pipeline = [OnlineFeatureExtractorAgent,
                    OfflineWav2VecBertEncoderAgent,
                    UnitYMMATextDecoderAgent,
                    NARUnitYUnitDecoderAgent,
                    PretsselVocoderAgent]
    }
    
    class SeamlessS2STJointVADAgent {
        +pipeline: Dict[Agent, List[Agent]]
    }
    
    class SeamlessS2STDualVocoderVADAgent {
        +pipeline: Dict[Agent, List[Agent]]
    }
    
    UnitYAgentPipeline <|-- SeamlessS2STAgent
    UnitYAgentTreePipeline <|-- SeamlessS2STJointVADAgent
    UnitYAgentTreePipeline <|-- SeamlessS2STDualVocoderVADAgent
```

Three main pipeline configurations are available:

1. **SeamlessS2STAgent**: Linear pipeline for basic streaming S2ST
2. **SeamlessS2STJointVADAgent**: Tree pipeline incorporating Voice Activity Detection (VAD)
3. **SeamlessS2STDualVocoderVADAgent**: Tree pipeline that supports both expressive and non-expressive vocoders

Sources: [src/seamless_communication/streaming/agents/seamless_s2st.py:34-65]()

### Core Models and Agents

#### Speech Processing Agents

1. **OnlineFeatureExtractorAgent**: Processes incoming audio chunks, extracting features that can be used by the speech encoder.

2. **SileroVADAgent**: Voice Activity Detection agent that identifies speech segments, improving translation quality by processing meaningful segments.

3. **OfflineWav2VecBertEncoderAgent**: Uses the W2v-BERT 2.0 speech encoder to convert audio features into embeddings that capture the semantic content of speech.

#### Translation Agents

4. **UnitYMMATextDecoderAgent**: Uses Monotonic Multihead Attention (MMA) for incremental text decoding. This component is crucial for streaming translation as it can generate translations with partial inputs.

5. **UnitYDetokenizerAgent**: Converts token IDs back into human-readable text.

6. **NARUnitYUnitDecoderAgent**: Non-autoregressive unit decoder that converts text representations into speech units for synthesis, with configurable duration parameters.

#### Speech Synthesis Agents

7. **VocoderAgent**: Standard vocoder that converts speech units to audio waveforms.

8. **PretsselVocoderAgent**: Expressive vocoder that can preserve prosody and speech style in the output audio.

9. **DualVocoderAgent**: Combines both regular and expressive vocoders, allowing the system to switch between them based on configuration.

Sources: [src/seamless_communication/streaming/agents/online_unit_decoder.py:22-156](), [src/seamless_communication/streaming/agents/online_vocoder.py:19-90](), [src/seamless_communication/streaming/agents/dual_vocoder_agent.py:31-116]()

## Implementation Details

### Model Architecture

SeamlessStreaming uses a 2.5B parameter model split into two main components:

1. **Monotonic Decoder**: Specialized for streaming text generation that can process incremental inputs
2. **Streaming UnitY2**: Audio generation model that converts text to speech units in a streaming fashion

The model is built upon the [W2v-BERT 2.0 speech encoder](2.4), which provides robust speech understanding capabilities.

### Streaming Inference Process

The inference process works as follows:

1. **Audio Segmentation**: Using SileroVAD, longer audio inputs are segmented to optimize processing
2. **Feature Extraction**: Audio features are extracted from input segments
3. **Incremental Translation**: The monotonic decoder processes features incrementally
4. **Unit Generation**: Text is converted to speech units using a non-autoregressive decoder
5. **Audio Synthesis**: Units are converted to audio using the appropriate vocoder

### State Management

For streaming translation, state management is crucial. Each agent maintains its state through the `AgentStates` class:

```python
class NARUnitDecoderAgentStates(AgentStates):
    def reset(self) -> None:
        self.source_token_list: List[str] = []
        self.source_indices: Optional[torch.Tensor] = None
        self.duration_start_index: int = 0
        self.tgt_lang = None
        super().reset()
```

This ensures that context is preserved between processing chunks, allowing for coherent translations even with partial inputs.

Sources: [src/seamless_communication/streaming/agents/online_unit_decoder.py:22-47](), [README.md:152-157]()

## The Unified Seamless Model

The Seamless model combines SeamlessStreaming with expressive capabilities from SeamlessExpressive. This is implemented through the DualVocoderAgent, which can switch between standard and expressive vocoders.

```mermaid
flowchart TD
    A["Input Speech"] --> B["SeamlessStreaming Pipeline"]
    B --> C{"Expressive Mode?"}
    C -->|"Yes"| D["PretsselVocoderAgent"]
    C -->|"No"| E["StandardVocoderAgent"]
    D --> F["Expressive Speech Output"]
    E --> G["Standard Speech Output"]
    
    style A fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

The expressive vocoder (`vocoder_pretssel`) preserves prosody and speaker characteristics, while the standard vocoder (`vocoder_v2`) prioritizes translation accuracy. The system can switch between these modes based on the configuration or even per request.

Sources: [src/seamless_communication/streaming/agents/dual_vocoder_agent.py:31-116](), [README.md:158-160]()

## Usage and Evaluation

### Running Inference

SeamlessStreaming can be used through the provided CLI tools for evaluation and inference:

```bash
streaming_evaluate --task s2st --data-file <path_to_data_tsv_file> --audio-root-dir <path_to_audio_root_directory> --output <path_to_evaluation_output_directory> --tgt-lang <3_letter_lang_code>
```

For the unified Seamless model with expressive capabilities:

```bash
streaming_evaluate --task s2st --data-file <path_to_data_tsv_file> --audio-root-dir <path_to_audio_root_directory> --output <path_to_evaluation_output_directory> --tgt-lang <3_letter_lang_code> --expressive --gated-model-dir <path_to_vocoder_checkpoints_dir>
```

### Demo Applications

A Gradio-based demo is available for SeamlessStreaming, allowing interactive testing of the model. You can run the demo locally by following the instructions in the README or duplicate the Hugging Face space.

```bash
# Run the demo locally
cd demo
pip install -r requirements.txt
python app.py
```

Sources: [src/seamless_communication/cli/streaming/README.md:1-47](), [README.md:120-124]()

## Performance Considerations

### Latency vs. Quality

SeamlessStreaming balances translation quality with low latency:

- **Chunk Size**: Smaller chunks reduce latency but may affect translation coherence
- **VAD Parameters**: Voice Activity Detection settings impact segmentation quality
- **Model Precision**: Using lower precision (e.g., FP16) can improve speed at a slight cost to quality

### Deployment Options

For optimal performance, consider:

1. **Hardware Acceleration**: CUDA-enabled GPUs significantly improve processing speed
2. **Batch Processing**: When possible, batch inputs for better throughput
3. **Precision Settings**: Use `--dtype fp16` for faster processing or `--dtype fp32` for higher quality

## Conclusion

SeamlessStreaming provides real-time speech translation capabilities, enabling applications that require low-latency translation while maintaining high quality. Its flexible agent architecture allows for various deployment configurations, from basic streaming translation to expressive speech-preserving setups.

When integrated with other Seamless models, it forms part of a comprehensive multilingual, multimodal, and real-time communication solution.

---

# Page: W2v-BERT 2.0

# W2v-BERT 2.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)
- [src/seamless_communication/models/conformer_shaw/__init__.py](src/seamless_communication/models/conformer_shaw/__init__.py)
- [src/seamless_communication/models/conformer_shaw/builder.py](src/seamless_communication/models/conformer_shaw/builder.py)
- [src/seamless_communication/models/conformer_shaw/loader.py](src/seamless_communication/models/conformer_shaw/loader.py)
- [tests/integration/models/test_conformer_shaw.py](tests/integration/models/test_conformer_shaw.py)

</details>



W2v-BERT 2.0 is a Conformer-based speech encoder that serves as the core component for processing audio inputs across all models in the Seamless Communication family. This 600M parameter model represents a significant advancement in speech encoding technology and provides the foundation for the multilingual and multimodal capabilities of the Seamless models.

## Purpose and Role in Seamless Communication

W2v-BERT 2.0 converts raw audio signals into rich contextual representations that can be used by downstream tasks such as speech-to-text translation, speech-to-speech translation, and automatic speech recognition. It's an essential building block used by SeamlessM4T, SeamlessExpressive, and SeamlessStreaming models.

Sources: [README.md:67-68](), [README.md:162-165]()

## Architecture Overview

W2v-BERT 2.0 is built on a Conformer architecture with several key modifications that enhance its performance for multilingual speech processing tasks.

```mermaid
flowchart TD
    subgraph "W2v-BERT 2.0 Architecture"
        Audio["Audio Input"]
        FE["Encoder Frontend"]
        Enc["Encoder"]
        Output["Encoded Representations"]

        subgraph "Encoder Frontend"
            FeatExt["Feature Extractor"]
            PostLN["Post Extract Layer Norm"]
            DimProj["Model Dimension Projection"]
            PosEnc["Shaw Relative Position Encoder"]
        end

        subgraph "Encoder Layers"
            subgraph "Conformer Layer"
                LN1["Layer Norm"]
                MHSA["Multi-Head Self-Attention with<br/>Shaw Relative Position SDPA"]
                CC["Conformer Convolution<br/>(Causal Depthwise Conv)"]
                FFN["Feed-Forward Networks"]
                LN2["Layer Norm"]
            end
        end

        Audio --> FE
        FE --> Enc
        Enc --> Output

        FeatExt --> PostLN --> DimProj --> PosEnc
    end
```

Sources: [src/seamless_communication/models/conformer_shaw/builder.py:93-156](), [src/seamless_communication/models/conformer_shaw/loader.py:44-70]()

### Key Components

1. **Shaw Relative Position Self-Attention**: Unlike standard self-attention mechanisms, W2v-BERT 2.0 uses a relative position-based attention mechanism that allows the model to better capture relationships between tokens at different positions.

2. **Causal Depthwise Convolution**: The Conformer convolution module uses causal depthwise convolution, which ensures the model only accesses information from past and current timesteps.

3. **Layer Normalization**: Special attention is paid to normalization strategy, using layer normalization in the Conformer convolution modules.

Sources: [src/seamless_communication/models/conformer_shaw/builder.py:127-146](), [src/seamless_communication/models/conformer_shaw/builder.py:148-156]()

## Technical Implementation

```mermaid
classDiagram
    class ConformerShawEncoderConfig {
        +model_dim: int
        +num_encoder_layers: int
        +num_encoder_attn_heads: int
        +ffn_inner_dim: int
        +depthwise_conv_kernel_size: int
        +shaw_rel_pos_sdpa_config: ShawRelativePositionSDPAConfig
        +pos_encoder_type: str
    }

    class ShawRelativePositionSDPAConfig {
        +max_left_rel_pos: int
        +max_right_rel_pos: int
        +use_rel_pos_values: bool
    }

    class ConformerShawEncoderBuilder {
        +config: ConformerShawEncoderConfig
        +build_sdpa()
        +build_conformer_conv()
    }

    class Wav2Vec2Model {
        +encoder_frontend
        +encoder
        +quantizer
        +masker
        +final_target_proj
    }

    ConformerShawEncoderConfig -- ShawRelativePositionSDPAConfig
    ConformerShawEncoderBuilder -- ConformerShawEncoderConfig
    ConformerShawEncoderBuilder ..> Wav2Vec2Model: builds components for
```

Sources: [src/seamless_communication/models/conformer_shaw/builder.py:25-38](), [src/seamless_communication/models/conformer_shaw/builder.py:40-45](), [src/seamless_communication/models/conformer_shaw/builder.py:93-156]()

### Model Configuration

W2v-BERT 2.0 is configured as a 600M parameter model with the following specifications:

- **Shaw Relative Position SDPA Config**:
  - Max left relative position: 64
  - Max right relative position: 8
  - Relative position values: Not used

This configuration allows the model to attend to a larger context window in the past (64 positions) while limiting future context to just 8 positions, which is suitable for speech processing tasks.

Sources: [src/seamless_communication/models/conformer_shaw/builder.py:54-68]()

### Model Creation and Loading

The model can be created and loaded using the provided utility functions:

```python
from seamless_communication.models.conformer_shaw import load_conformer_shaw_model

model = load_conformer_shaw_model("conformer_shaw", device=device, dtype=dtype)
```

The `load_conformer_shaw_model` function handles downloading and loading the checkpoint, as well as converting from the fairseq checkpoint format if necessary.

Sources: [src/seamless_communication/models/conformer_shaw/loader.py:76-82]()

## Integration with Seamless Ecosystem

```mermaid
flowchart TD
    subgraph "Seamless Ecosystem Integration"
        W2v["W2v-BERT 2.0 Speech Encoder"]
        
        subgraph "Seamless Models"
            M4T["SeamlessM4T"]
            Exp["SeamlessExpressive"]
            Str["SeamlessStreaming"]
        end
        
        subgraph "Tasks"
            S2ST["Speech-to-Speech Translation"]
            S2TT["Speech-to-Text Translation"]
            ASR["Automatic Speech Recognition"]
            T2ST["Text-to-Speech Translation"]
            T2TT["Text-to-Text Translation"]
        end
        
        Audio["Audio Input"] --> FBank["Filter Bank Features"]
        FBank --> W2v
        W2v --> M4T
        W2v --> Exp
        W2v --> Str
        
        M4T --> S2ST & S2TT & ASR & T2ST & T2TT
        Exp --> S2ST
        Str --> S2ST & S2TT & ASR
    end
```

Sources: [README.md:1-4](), [README.md:28-44]()

W2v-BERT 2.0 serves as the speech encoder foundation for all speech-related tasks in the Seamless Communication framework. It processes raw audio inputs and provides rich contextual representations that are used by the downstream components in various Seamless models.

## Usage Guide

### Forward Pass Example

Here's how to perform a forward pass through the W2v-BERT 2.0 speech encoder:

```python
import torch

from fairseq2.data.audio import AudioDecoder, WaveformToFbankConverter
from fairseq2.memory import MemoryBlock
from fairseq2.nn.padding import get_seqs_and_padding_mask
from fairseq2.data import Collater
from pathlib import Path
from seamless_communication.models.conformer_shaw import load_conformer_shaw_model

# Setup
audio_wav_path, device, dtype = "/path/to/audio.wav", torch.device("cuda"), torch.float16
audio_decoder = AudioDecoder(dtype=torch.float32, device=device)
fbank_converter = WaveformToFbankConverter(
    num_mel_bins=80,
    waveform_scale=2**15,
    channel_last=True,
    standardize=True,
    device=device,
    dtype=dtype,
)
collater = Collater(pad_value=1)

# Load model
model = load_conformer_shaw_model("conformer_shaw", device=device, dtype=dtype)
model.eval()

# Process audio
with Path(audio_wav_path).open("rb") as fb:
    block = MemoryBlock(fb.read())

decoded_audio = audio_decoder(block)
src = collater(fbank_converter(decoded_audio))["fbank"]
seqs, padding_mask = get_seqs_and_padding_mask(src)

# Run forward pass
with torch.inference_mode():
  seqs, padding_mask = model.encoder_frontend(seqs, padding_mask)
  seqs, padding_mask = model.encoder(seqs, padding_mask)
```

Sources: [README.md:169-205]()

## Performance and Benchmarks

The W2v-BERT 2.0 encoder uses a standardized output with a mean close to zero (-0.0001) and a standard deviation of approximately 0.1547. These values can be useful for validating that your model is loaded correctly and generating expected outputs.

Sources: [tests/integration/models/test_conformer_shaw.py:20-41]()

## Model Checkpoint

The model checkpoint is available for download from the Hugging Face model hub:

| Model Name | Parameters | Checkpoint |
|------------|------------|------------|
| W2v-BERT 2.0 | 600M | [facebook/conformer-shaw](https://huggingface.co/facebook/conformer-shaw/resolve/main/conformer_shaw.pt) |

Sources: [README.md:162-165](), [src/seamless_communication/cards/conformer_shaw.yaml:7-10]()

## License

W2v-BERT 2.0 is released under the MIT license, making it more permissive than some of the other components in the Seamless Communication suite.

Sources: [README.md:302-303]()

---

# Page: On-Device Models

# On-Device Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [docs/m4t/on_device_README.md](docs/m4t/on_device_README.md)
- [docs/m4t/seamless_align_README.md](docs/m4t/seamless_align_README.md)

</details>



This document details the lightweight, on-device versions of the Seamless Communication models designed for deployment on mobile and edge devices. These experimental models enable translation and recognition capabilities directly on resource-constrained devices, without requiring cloud connectivity.

For information about the larger, server-based models, see [SeamlessM4T](#2.1).

## Model Overview

Seamless Communication offers two specialized model variants optimized for on-device deployment:

| Model | Parameters | Disk Size | Supported Tasks | Supported Languages |
|-------|------------|-----------|-----------------|---------------------|
| UnitY-Small | 281M | 747MB | S2ST, S2TT, ASR | English, French, Hindi, Portuguese, Spanish |
| UnitY-Small-S2T | 235M | 481MB | S2TT, ASR | English, French, Hindi, Portuguese, Spanish |

UnitY-Small-S2T is a pruned version of UnitY-Small without the second-pass unit decoding component, making it more efficient for text-only output tasks.

Sources: [docs/m4t/on_device_README.md:3-15]()

## Architecture

The on-device models represent a significant reduction in size compared to their larger counterparts (SeamlessM4T-LARGE at 2.3B parameters and SeamlessM4T-MEDIUM at 1.2B parameters), while preserving core functionality for the supported languages.

### Position in Model Ecosystem

```mermaid
graph TD
    SeamlessComm["Seamless Communication"] --> SeamlessM4T["SeamlessM4T"]
    SeamlessComm --> SeamlessExpressive["SeamlessExpressive"]
    SeamlessComm --> SeamlessStreaming["SeamlessStreaming"]
    
    SeamlessM4T --> V2Large["v2-Large (2.3B)"]
    SeamlessM4T --> V1Large["v1-Large (1.2B)"]
    SeamlessM4T --> V1Medium["v1-Medium (1.2B)"]
    SeamlessM4T --> UnitYSmall["UnitY-Small (281M)"]
    
    UnitYSmall --> FullModel["UnitY-Small Full (747MB)"]
    UnitYSmall --> S2TModel["UnitY-Small-S2T (481MB)"]
    
    FullModel --> Tasks1["S2ST, S2TT, ASR"]
    S2TModel --> Tasks2["S2TT, ASR Only"]
    
    UnitYSmall --> OnDeviceDeploy["On-Device Deployment"]
    OnDeviceDeploy --> MobileDevices["Mobile Devices"]
    OnDeviceDeploy --> EdgeDevices["Edge Devices"]
```

Sources: [docs/m4t/on_device_README.md:3-4]()

### Task Processing Flow

```mermaid
graph TD
    AudioInput["Audio Input"] --> ModelSelection["Model Selection"]
    
    ModelSelection --> UnitYSmallFull["UnitY-Small (Full)"]
    ModelSelection --> UnitYSmallS2T["UnitY-Small-S2T"]
    
    UnitYSmallFull --> SpeechEncoder["Speech Encoder"]
    UnitYSmallS2T --> SpeechEncoder
    
    SpeechEncoder --> TextDecoder["Text Decoder"]
    SpeechEncoder --> UnitDecoder["Unit Decoder"]
    
    TextDecoder --> TextOutput["Text Output"]
    UnitDecoder --> Vocoder["Vocoder"]
    Vocoder --> SpeechOutput["Speech Output"]
    
    UnitYSmallFull --> S2STPath["S2ST Task"]
    UnitYSmallFull --> S2TTPath["S2TT Task"]
    UnitYSmallFull --> ASRPath["ASR Task"]
    
    UnitYSmallS2T --> S2TTPath
    UnitYSmallS2T --> ASRPath
    
    S2STPath -.-> SpeechEncoder
    S2STPath -.-> UnitDecoder
    S2STPath -.-> Vocoder
    
    S2TTPath -.-> SpeechEncoder
    S2TTPath -.-> TextDecoder
    
    ASRPath -.-> SpeechEncoder
    ASRPath -.-> TextDecoder
```

The key difference between UnitY-Small and UnitY-Small-S2T is that the latter omits the Unit Decoder and Vocoder components, which are only needed for speech output generation.

Sources: [docs/m4t/on_device_README.md:15]()

## Implementation and Usage

On-device models are exported in a PyTorch TorchScript format that can run without the `seamless_communication` or `fairseq2` dependencies, making deployment simpler in resource-constrained environments.

### Inference Workflow

```mermaid
sequenceDiagram
    participant User
    participant Application
    participant Model
    
    User->>Application: Provide speech input
    Application->>Model: Load audio with torchaudio
    Application->>Model: Forward with target language
    Model->>Model: Process audio
    
    alt S2ST Task (UnitY-Small)
        Model->>Application: Return text, units, waveform
        Application->>User: Play translated speech
        Application->>User: Display translated text
    else S2TT/ASR Task
        Model->>Application: Return text only
        Application->>User: Display text result
    end
```

Sources: [docs/m4t/on_device_README.md:17-34]()

### Code Example

```python
import torchaudio
import torch

# Load waveform using torchaudio
audio_input, _ = torchaudio.load(TEST_AUDIO_PATH)

# For S2TT/ASR tasks
s2t_model = torch.jit.load("unity_on_device_s2t.ptl")
with torch.no_grad():
    text = s2t_model(audio_input, tgt_lang=TGT_LANG)
print(text)

# For S2ST tasks
s2st_model = torch.jit.load("unity_on_device.ptl")
with torch.no_grad():
    text, units, waveform = s2st_model(audio_input, tgt_lang=TGT_LANG)
print(text)
torchaudio.save("result.wav", waveform.unsqueeze(0), sample_rate=16000)
```

The models can also be used in non-Python environments using the PyTorch C++ API or mobile deployment frameworks like PyTorch Mobile.

Sources: [docs/m4t/on_device_README.md:19-37]()

## Performance Metrics

### Translation Performance

The following table shows BLEU scores for speech-to-text translation (S2TT) and ASR-BLEU scores for speech-to-speech translation (S2ST) on the FLEURS dataset:

| Direction | 1st-pass BLEU (S2TT) | 2nd-pass ASR-BLEU (S2ST) |
|-----------|----------------------|--------------------------|
| eng-hin   | 10.43                | 15.06                    |
| eng-por   | 21.54                | 17.35                    |
| eng-rus   | 7.88                 | 5.11                     |
| eng-spa   | 12.78                | 11.75                    |
| hin-eng   | 12.92                | 10.50                    |
| por-eng   | 22.99                | 24.81                    |
| rus-eng   | 18.24                | 18.24                    |
| spa-eng   | 14.37                | 14.85                    |

For ASR-BLEU evaluation, Whisper-large-v2 was used for English-to-X directions and Whisper-medium for X-to-English directions.

Sources: [docs/m4t/on_device_README.md:40-53]()

### Recognition Performance

Word Error Rate (WER) performance on the FLEURS dataset:

| Language | WER (%) |
|----------|---------|
| eng      | 27.3    |
| hin      | 41.5    |
| por      | 25.2    |
| rus      | 33.0    |
| spa      | 18.0    |

Sources: [docs/m4t/on_device_README.md:54-61]()

## Development Status

The on-device models are marked as experimental, indicating ongoing development. Updates are periodically released with fixes to reduce size and avoid out-of-memory issues. The most recent update (as of the documentation) was on August 23, 2023, with metrics closely matching those reported in the performance tables above.

Sources: [docs/m4t/on_device_README.md:6-7]()

---

# Page: Usage Guides

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [docs/m4t/README.md](docs/m4t/README.md)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/m4t/predict/README.md](src/seamless_communication/cli/m4t/predict/README.md)
- [src/seamless_communication/cli/m4t/predict/predict.py](src/seamless_communication/cli/m4t/predict/predict.py)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This guide introduces the different ways to use the Seamless Communication models for tasks such as speech and text translation. It covers installation, CLI tools, Python API, and GGML integration. For specific details about each model's architecture, see [Model Architecture](#2), and for advanced features like fine-tuning, see [Advanced Features](#4).

## Installation

To install Seamless Communication, run:

```bash
pip install .
```

Note that one of the prerequisites is [fairseq2](https://github.com/facebookresearch/fairseq2) which has pre-built packages available only for Linux x86-64 and Apple-silicon Mac computers. It also depends on `libsndfile`, which might not be installed on your machine.

Sources: [README.md:73-81]()

## Model and Task Overview

Seamless Communication provides multiple models that support different tasks and languages:

### Available Models

- **SeamlessM4T** - Multilingual and multimodal translation model
  - v2-Large: 2.3B parameters
  - v1-Large: 2.3B parameters
  - v1-Medium: 1.2B parameters

- **SeamlessExpressive** - Preserves prosody and voice style across languages

- **SeamlessStreaming** - Real-time translation with streaming capability

- **Seamless** - Unified model for expressive streaming translations

### Supported Tasks

| Task | Description | Input | Output |
|------|-------------|-------|--------|
| S2ST | Speech-to-Speech Translation | Audio | Audio |
| S2TT | Speech-to-Text Translation | Audio | Text |
| T2ST | Text-to-Speech Translation | Text | Audio |
| T2TT | Text-to-Text Translation | Text | Text |
| ASR | Automatic Speech Recognition | Audio | Text (same language) |

### Language Support

The models support a wide range of languages, with SeamlessM4T supporting:
- 101 languages for speech input
- 96 languages for text input/output
- 35 languages for speech output

Refer to [SeamlessM4T README](#2.1) for a complete list of supported languages.

Sources: [README.md:29-37](), [docs/m4t/README.md:1-15](), [docs/m4t/README.md:236-247]()

## Usage Workflow

The following diagram shows the typical workflow for using Seamless Communication models:

```mermaid
graph TD
    A["Input Selection"] --> B{"Input Type?"}
    B -->|"Audio (.wav)"| C["Speech Input"]
    B -->|"Text String"| D["Text Input"]
    
    C --> E{"Task Selection"}
    D --> F{"Task Selection"}
    
    E -->|"S2ST"| G["Speech-to-Speech Translation"]
    E -->|"S2TT"| H["Speech-to-Text Translation"]
    E -->|"ASR"| I["Automatic Speech Recognition"]
    
    F -->|"T2ST"| J["Text-to-Speech Translation"]
    F -->|"T2TT"| K["Text-to-Text Translation"]
    
    G --> L["Audio Output"]
    J --> L
    
    H --> M["Text Output"]
    I --> M
    K --> M
    
    subgraph "Optional Preprocessing"
        N["Denoising (Demucs)"]
        O["Segmentation (Silero VAD)"]
    end
    
    C -.-> N
    N -.-> O
    O -.-> E
```

Sources: [README.md:87-101](), [src/seamless_communication/cli/m4t/predict/predict.py:26-156]()

## Usage Methods

There are three main ways to use the Seamless Communication models:

```mermaid
graph TD
    A["Seamless Communication Models"] --> B["Command Line Interface (CLI)"]
    A --> C["Python API"]
    A --> D["GGML (C++ Runtime)"]
    
    B --> B1["m4t_predict"]
    B --> B2["expressivity_predict"]
    B --> B3["streaming_predict"]
    
    C --> C1["Translator Class"]
    C --> C2["Transcriber Class"]
    
    D --> D1["unity.cpp"]
    
    subgraph "Model Selection"
        E1["SeamlessM4T_v2_large"]
        E2["SeamlessM4T_large"]
        E3["SeamlessM4T_medium"]
        E4["SeamlessExpressive"]
        E5["SeamlessStreaming"]
    end
    
    B1 --> E1
    B1 --> E2
    B1 --> E3
    B2 --> E4
    B3 --> E5
    
    C1 --> E1
    C1 --> E2
    C1 --> E3
    C2 --> E1
    C2 --> E2
    C2 --> E3
```

Sources: [README.md:85-101](), [README.md:104-118](), [docs/m4t/README.md:42-64]()

### 1. Command Line Interface (CLI)

The CLI tools provide a simple way to run inference directly from the command line.

#### SeamlessM4T CLI

For SeamlessM4T models, use the `m4t_predict` command:

```bash
# Speech-to-Speech Translation (S2ST)
m4t_predict <path_to_input_audio> --task s2st --tgt_lang <tgt_lang> --output_path <path_to_save_audio> --model_name seamlessM4T_v2_large

# Speech-to-Text Translation (S2TT)
m4t_predict <path_to_input_audio> --task s2tt --tgt_lang <tgt_lang> --model_name seamlessM4T_v2_large

# Text-to-Text Translation (T2TT)
m4t_predict <input_text> --task t2tt --tgt_lang <tgt_lang> --src_lang <src_lang> --model_name seamlessM4T_v2_large

# Text-to-Speech Translation (T2ST)
m4t_predict <input_text> --task t2st --tgt_lang <tgt_lang> --src_lang <src_lang> --output_path <path_to_save_audio> --model_name seamlessM4T_v2_large

# Automatic Speech Recognition (ASR)
m4t_predict <path_to_input_audio> --task asr --tgt_lang <tgt_lang> --model_name seamlessM4T_v2_large
```

Important parameters:
- `--model_name`: Model to use (`seamlessM4T_v2_large`, `seamlessM4T_large`, or `seamlessM4T_medium`)
- `--vocoder_name`: Vocoder model (`vocoder_v2` for v2, `vocoder_36langs` for v1)
- `--task`: Task to perform (`s2st`, `s2tt`, `t2st`, `t2tt`, `asr`)
- `--tgt_lang`: Target language code
- `--src_lang`: Source language code (required for text input)
- `--output_path`: Path to save audio output (for S2ST and T2ST)

For more details, see [CLI Tools](#3.1).

Sources: [README.md:89-100](), [docs/m4t/README.md:49-64](), [src/seamless_communication/cli/m4t/predict/README.md:1-31]()

#### SeamlessExpressive CLI

For expressive speech translation:

```bash
expressivity_predict <path_to_input_audio> --tgt_lang <tgt_lang> --model_name seamless_expressivity --vocoder_name vocoder_pretssel --output_path <path_to_save_audio>
```

Sources: [README.md:108-112]()

#### SeamlessStreaming CLI

For streaming translation:

```bash
# See the streaming README for detailed instructions
streaming_predict <path_to_input_audio> --task s2st --tgt_lang <tgt_lang> --output_path <path_to_save_audio>
```

Sources: [README.md:116-117]()

### 2. Python API

The Python API provides programmatic access to the models through classes like `Translator` and `Transcriber`.

#### Using the Translator Class

```python
import torch
from seamless_communication.inference import Translator

# Initialize a Translator object with a multitask model and vocoder
model_name = "seamlessM4T_v2_large"
vocoder_name = "vocoder_v2"  # Use "vocoder_36langs" for v1 models
translator = Translator(
    model_name,
    vocoder_name,
    device=torch.device("cuda:0"),
    dtype=torch.float16
)

# Set generation options
from fairseq2.generation import NGramRepeatBlockProcessor
text_generation_opts = SequenceGeneratorOptions(
    beam_size=5,
    soft_max_seq_len=(1, 200)
)
unit_generation_opts = SequenceGeneratorOptions(
    beam_size=5,
    soft_max_seq_len=(25, 50)
)

# S2ST Example
text_output, speech_output = translator.predict(
    input="path/to/audio.wav",
    task_str="S2ST",
    tgt_lang="fra",  # Target language code
    text_generation_opts=text_generation_opts,
    unit_generation_opts=unit_generation_opts
)

# Save the translated audio
import torchaudio
torchaudio.save(
    "output.wav",
    speech_output.audio_wavs[0][0].cpu(),
    sample_rate=speech_output.sample_rate
)

# T2TT Example
text_output, _ = translator.predict(
    input="Hello, how are you?",
    task_str="T2TT",
    tgt_lang="deu",  # Target language code
    src_lang="eng",  # Source language code
    text_generation_opts=text_generation_opts,
    unit_generation_opts=None
)
print(text_output[0])  # Print translated text
```

For more details, see [Python API](#3.2).

Sources: [docs/m4t/README.md:66-126](), [src/seamless_communication/cli/m4t/predict/README.md:32-126](), [Seamless_Tutorial.ipynb:144-154]()

#### Using the Transcriber Class with Preprocessing

```python
import torch
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

# Initialize Transcriber
transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cuda:0"),
    dtype=torch.float16
)

# With denoising
denoise_config = DenoisingConfig(float32=True)
text = transcriber.transcribe(
    audio="path/to/audio.wav",
    src_lang="eng",
    denoise=True,
    denoise_config=denoise_config
)

# With segmentation
text = transcriber.transcribe(
    audio="path/to/long_audio.wav",
    src_lang="eng",
    chunk_size_sec=10,  # Segment chunks of 10 seconds
    pause_length_sec=0.5  # 0.5 seconds of silence between segments
)
```

Sources: [src/seamless_communication/inference/README.md:18-94]()

### 3. GGML Integration (C++ Runtime)

For on-device deployment or running without Python, the GGML integration (unity.cpp) provides a C++ implementation:

```bash
./ggml/bin/unity --model seamlessM4T_medium.ggml input.wav
```

For more details, see [GGML Integration](#3.3).

Sources: [README.md:235-244]()

## Audio Preprocessing Utilities

The Seamless Communication framework includes utilities for preprocessing audio inputs:

```mermaid
graph TD
    A["Raw Audio Input"] --> B{"Noisy?"}
    B -->|"Yes"| C["Demucs Denoiser"]
    B -->|"No"| D{"Length?"}
    
    C --> D
    D -->|"Short (< 20s)"| E["Direct Processing"]
    D -->|"Long (> 20s)"| F["Silero VAD Segmenter"]
    
    F --> G["Audio Segments"]
    G --> E
    
    E --> H["Model Inference"]
```

### Denoising with Demucs

Demucs provides audio denoising capabilities:

```python
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

# Configure denoising
denoise_config = DenoisingConfig(
    float32=True,  # Use float32 precision
    num_workers=4,  # Number of worker threads
    device="cuda:0"  # Device to use
)

# Use with Transcriber
transcriber = Transcriber("seamlessM4T_v2_large")
text = transcriber.transcribe(
    audio="noisy_audio.wav",
    src_lang="eng",
    denoise=True,  # Enable denoising
    denoise_config=denoise_config
)
```

Sources: [src/seamless_communication/inference/README.md:22-40]()

### Segmentation with Silero VAD

For long audio files, Silero VAD provides automatic segmentation:

```python
from seamless_communication.inference import Transcriber

# Use with Transcriber
transcriber = Transcriber("seamlessM4T_v2_large")
text = transcriber.transcribe(
    audio="long_recording.wav",
    src_lang="eng",
    chunk_size_sec=10,  # Segment chunks of 10 seconds
    pause_length_sec=0.5  # 0.5 seconds of silence between segments
)
```

The segmenter will automatically split audio longer than `chunk_size_sec` (default: 20 seconds) based on speech detection, which improves translation quality for long recordings.

Sources: [src/seamless_communication/inference/README.md:62-94]()

## Using Hugging Face Transformers

SeamlessM4T is also available in the 🤗 Transformers library with minimal dependencies:

```python
import torchaudio
from transformers import AutoProcessor, SeamlessM4Tv2Model

# Load model and processor
processor = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
model = SeamlessM4Tv2Model.from_pretrained("facebook/seamless-m4t-v2-large")

# From text to speech
text_inputs = processor(text="Hello, my dog is cute", src_lang="eng", return_tensors="pt")
audio_array_from_text = model.generate(**text_inputs, tgt_lang="rus")[0].cpu().squeeze()

# From audio to speech
audio, orig_freq = torchaudio.load("input.wav")
audio = torchaudio.functional.resample(audio, orig_freq=orig_freq, new_freq=16_000)
audio_inputs = processor(audios=audio, return_tensors="pt")
audio_array_from_audio = model.generate(**audio_inputs, tgt_lang="rus")[0].cpu().squeeze()

# Listen to or save the results
from IPython.display import Audio
Audio(audio_array_from_text, rate=model.config.sampling_rate)

# Save to file
torchaudio.save(
    "output.wav",
    audio_array_from_audio.unsqueeze(0),
    sample_rate=model.config.sampling_rate,
)
```

For text-only tasks, you can use dedicated models which load only the required components:

```python
from transformers import AutoProcessor, SeamlessM4Tv2ForTextToText

processor = AutoProcessor.from_pretrained("facebook/seamless-m4t-v2-large")
model = SeamlessM4Tv2ForTextToText.from_pretrained("facebook/seamless-m4t-v2-large")

src_lang, tgt_lang = "eng", "bul"
text_inputs = processor(text='Hello, my dog is cute', src_lang=src_lang, return_tensors="pt")
decoder_input_ids = model.generate(**text_inputs, tgt_lang=tgt_lang)[0].tolist()
translated_text = processor.decode(decoder_input_ids, skip_special_tokens=True)
print(f"{tgt_lang}: {translated_text}")
```

For more details, see the [SeamlessM4T Transformers docs](https://huggingface.co/docs/transformers/main/en/model_doc/seamless_m4t_v2).

Sources: [docs/m4t/README.md:162-229]()

## Demo Applications

You can run the provided demo applications locally:

### SeamlessM4T & SeamlessExpressive Gradio Demo

```bash
cd demo
pip install -r requirements.txt
python app.py
```

### SeamlessStreaming Demo

You can duplicate the [SeamlessStreaming HF space](https://huggingface.co/spaces/facebook/seamless-streaming?duplicate=true) or run it locally by cloning the repository.

Sources: [README.md:126-133](), [README.md:120-124]()

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [docs/m4t/README.md](docs/m4t/README.md)
- [setup.py](setup.py)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/m4t/finetune/dataset.py](src/seamless_communication/cli/m4t/finetune/dataset.py)
- [src/seamless_communication/cli/m4t/predict/README.md](src/seamless_communication/cli/m4t/predict/README.md)
- [src/seamless_communication/cli/m4t/predict/predict.py](src/seamless_communication/cli/m4t/predict/predict.py)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This page provides a comprehensive guide to the command-line interface (CLI) tools available in the Seamless Communication project. These tools enable users to perform various tasks such as translation, evaluation, dataset preparation, and model fine-tuning directly from the command line.

## Overview

The Seamless Communication project provides several CLI tools for different purposes:

```mermaid
graph TD
    A["CLI Tools"] --> B["M4T Tools"]
    A --> C["Expressivity Tools"]
    A --> D["Streaming Tools"]
    
    B --> B1["m4t_predict"]
    B --> B2["m4t_evaluate"]
    B --> B3["m4t_finetune"]
    B --> B4["m4t_prepare_dataset"]
    B --> B5["m4t_audio_to_units"]
    
    C --> C1["expressivity_predict"]
    C --> C2["expressivity_evaluate"]
    
    D --> D1["streaming_evaluate"]
    
    subgraph "Model Families"
        M1["SeamlessM4T"]
        M2["SeamlessExpressive"]
        M3["SeamlessStreaming"]
    end
    
    B1 --> M1
    B2 --> M1
    B3 --> M1
    B4 --> M1
    B5 --> M1
    
    C1 --> M2
    C2 --> M2
    
    D1 --> M3
```

Sources: [README.md:80-100](), [setup.py:36-47]()

## M4T Tools

### m4t_predict

The `m4t_predict` tool enables inference with SeamlessM4T models for various translation tasks.

#### Supported Tasks

```mermaid
graph LR
    A["Input"] --> B{"Input Type"}
    B -->|"Audio File"| C["Speech Input"]
    B -->|"Text"| D["Text Input"]
    
    C --> E{"Task"}
    E -->|"ASR"| F["Automatic Speech Recognition"]
    E -->|"S2ST"| G["Speech-to-Speech Translation"]
    E -->|"S2TT"| H["Speech-to-Text Translation"]
    
    D --> I{"Task"}
    I -->|"T2ST"| J["Text-to-Speech Translation"]
    I -->|"T2TT"| K["Text-to-Text Translation"]
    
    F --> L["Text Output"]
    G --> M["Audio Output"]
    H --> L
    J --> M
    K --> L
```

Sources: [src/seamless_communication/cli/m4t/predict/predict.py:26-37](), [src/seamless_communication/cli/m4t/predict/README.md:1-31]()

#### Usage Examples

For S2ST task:
```bash
m4t_predict <path_to_input_audio> --task s2st --tgt_lang <tgt_lang> --output_path <path_to_save_audio>
```

For S2TT task:
```bash
m4t_predict <path_to_input_audio> --task s2tt --tgt_lang <tgt_lang>
```

For T2TT task:
```bash
m4t_predict <input_text> --task t2tt --tgt_lang <tgt_lang> --src_lang <src_lang>
```

For T2ST task:
```bash
m4t_predict <input_text> --task t2st --tgt_lang <tgt_lang> --src_lang <src_lang> --output_path <path_to_save_audio>
```

For ASR task:
```bash
m4t_predict <path_to_input_audio> --task asr --tgt_lang <tgt_lang>
```

Sources: [README.md:90-100](), [src/seamless_communication/cli/m4t/predict/README.md:8-31]()

#### Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| `--task` | Task to perform (ASR, S2ST, S2TT, T2ST, T2TT) | Required |
| `--tgt_lang` | Target language to translate/transcribe into | Required |
| `--src_lang` | Source language, only required if input is text | None |
| `--output_path` | Path to save the generated audio (for S2ST and T2ST tasks) | None |
| `--model_name` | Base model name | seamlessM4T_v2_large |
| `--vocoder_name` | Vocoder model name | vocoder_v2 |
| `--text_generation_beam_size` | Beam size for incremental text decoding | 5 |
| `--text_generation_max_len_a` | 'a' in 'ax + b' for incremental text decoding | 1 |
| `--text_generation_max_len_b` | 'b' in 'ax + b' for incremental text decoding | 200 |
| `--text_generation_ngram_blocking` | Enable ngram_repeat_block for incremental text decoding | False |
| `--no_repeat_ngram_size` | Size of ngram repeat block for both text & unit decoding | 4 |
| `--unit_generation_beam_size` | Beam size for incremental unit decoding | 5 |
| `--unit_generation_max_len_a` | 'a' in 'ax + b' for incremental unit decoding | 25 |
| `--unit_generation_max_len_b` | 'b' in 'ax + b' for incremental unit decoding | 50 |
| `--unit_generation_ngram_blocking` | Enable ngram_repeat_block for incremental unit decoding | False |
| `--unit_generation_ngram_filtering` | Remove consecutive repeated ngrams from the decoded unit output | False |
| `--text_unk_blocking` | Set penalty of UNK to inf in text generator to block unk output | False |

Sources: [src/seamless_communication/cli/m4t/predict/predict.py:26-156]()

### m4t_prepare_dataset

This tool prepares datasets for fine-tuning SeamlessM4T models. It can download training/evaluation datasets, extract units from target audio, and save the dataset as a manifest file consumable by `m4t_finetune`.

#### Supported Datasets
- google/fleurs
- speechcolab/gigaspeech

#### Usage

```bash
m4t_prepare_dataset --name <dataset_name> --source_lang <source_lang> --target_lang <target_lang> --split <split> --save_dir <save_directory>
```

#### Options

| Option | Description | Required |
|--------|-------------|----------|
| `--name` | HuggingFace name of the dataset to prepare | Yes |
| `--source_lang` | M4T langcode of the dataset SOURCE language | Yes |
| `--target_lang` | M4T langcode of the dataset TARGET language | Yes |
| `--split` | Dataset split/shard to download ('train', 'validation', 'test') | Yes |
| `--save_dir` | Directory where the datasets will be stored | Yes |
| `--huggingface_token` | Your HuggingFace token, necessary for some datasets like GigaSpeech | No |

Sources: [src/seamless_communication/cli/m4t/finetune/dataset.py:184-229]()

### m4t_finetune

This tool enables fine-tuning of SeamlessM4T models for specific tasks or languages. Refer to the [Fine-tuning](#5.1) page for detailed instructions.

### m4t_evaluate

This tool is used for evaluating SeamlessM4T models on test sets. It provides metrics to assess model performance. Refer to the [Evaluation](#4) page for more details.

### m4t_audio_to_units

This tool converts raw audio to unit representations used by SeamlessM4T models. For detailed usage, refer to the [Audio to Units Conversion](#4.3) page.

## Expressivity Tools

### expressivity_predict

This tool is used for inference with SeamlessExpressive models, which preserve expressive elements such as prosody and voice style in translations.

#### Usage

```bash
expressivity_predict <path_to_input_audio> --tgt_lang <tgt_lang> --model_name seamless_expressivity --vocoder_name vocoder_pretssel --output_path <path_to_save_audio>
```

Sources: [README.md:110-112]()

### expressivity_evaluate

This tool evaluates SeamlessExpressive models using various metrics. For detailed usage, refer to the [SeamlessExpressive Evaluation](#4) page.

## Streaming Tools

### streaming_evaluate

This tool is used to evaluate SeamlessStreaming and Seamless models. It also has a `--no-scoring` option to just run inference. For detailed instructions, refer to the [Streaming Evaluation](#4) page.

## Inference Architecture

The following diagram illustrates the data flow during the inference process with Seamless models:

```mermaid
graph TD
    A["Input"] --> B{"Input Type"}
    B -->|"Audio"| C["AudioPreprocessor"]
    B -->|"Text"| D["TextTokenizer"]
    
    C --> E["W2v-BERT2.0SpeechEncoder"]
    D --> F["TextEncoder"]
    
    E --> G{"Task Type"}
    F --> G
    
    G -->|"ASR/S2TT/T2TT"| H["TextDecoder"]
    G -->|"S2ST/T2ST"| I["TextDecoder"] --> J["UnitDecoder"] --> K["Vocoder"]
    
    H --> L["Text Output"]
    K --> M["Audio Output"]
```

Sources: [docs/m4t/README.md:20-28](), [src/seamless_communication/cli/m4t/predict/README.md:32-126]()

## Inference Implementation

The CLI tools use the `Translator` class from the `seamless_communication.inference` module. Here's how it's implemented:

```python
# Initialize a Translator object
translator = Translator(
    model_name,                # "seamlessM4T_v2_large", "seamlessM4T_large", etc.
    vocoder_name,              # "vocoder_v2" or "vocoder_36langs"
    device,                    # torch.device("cuda:0") or torch.device("cpu")
    dtype                      # torch.float16 or torch.float32
)

# Run inference
text_output, speech_output = translator.predict(
    input,                     # Path to audio file or text input
    task_str,                  # "S2ST", "S2TT", "T2ST", "T2TT", "ASR"
    tgt_lang,                  # Target language code
    src_lang=src_lang,         # Source language code (for text input)
    text_generation_opts=text_generation_opts,
    unit_generation_opts=unit_generation_opts
)
```

Sources: [src/seamless_communication/cli/m4t/predict/predict.py:214-243](), [src/seamless_communication/cli/m4t/predict/README.md:43-124]()

## Additional Utilities

### Denoising with Demucs

The Seamless Communication framework includes audio denoising capabilities using the Demucs model. This is particularly useful for handling noisy audio inputs.

#### Usage with Transcriber

```python
import torch
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

transcriber = Transcriber(
    model_name,
    device=torch.device("cpu"),
    dtype=torch.float32,
)

denoise_config = DenoisingConfig(float32=True)
txt = transcriber.transcribe(
    audio="example.wav", 
    src_lang="eng", 
    denoise=True, 
    denoise_config=denoise_config
)
```

Sources: [src/seamless_communication/inference/README.md:18-41]()

### Audio Segmentation with Silero VAD

For long audio recordings, the framework provides segmentation capabilities using Silero VAD (Voice Activity Detection).

#### Usage with Transcriber

```python
import torch
from seamless_communication.inference import Transcriber

transcriber = Transcriber(
    model_name,
    device=torch.device("cpu"),
    dtype=torch.float32,
)

txt = transcriber.transcribe(
    audio="long_example.wav", 
    src_lang="eng", 
    chunk_size_sec=10,         # Smaller values give better quality
    pause_length_sec=0.5       # Silence duration between segments
)
```

Sources: [src/seamless_communication/inference/README.md:62-95]()

## Installation

The CLI tools are installed automatically when you install the Seamless Communication package:

```bash
pip install .
```

Sources: [README.md:79-81]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/m4t/README.md](docs/m4t/README.md)
- [src/seamless_communication/cards/nano.yaml](src/seamless_communication/cards/nano.yaml)
- [src/seamless_communication/cli/m4t/predict/README.md](src/seamless_communication/cli/m4t/predict/README.md)
- [src/seamless_communication/cli/m4t/predict/predict.py](src/seamless_communication/cli/m4t/predict/predict.py)
- [src/seamless_communication/inference/transcriber.py](src/seamless_communication/inference/transcriber.py)
- [src/seamless_communication/models/unity/builder.py](src/seamless_communication/models/unity/builder.py)

</details>



This document provides a comprehensive guide to the Python API for Seamless Communication models. The API offers programmatic access to the model functionality, allowing for integration into applications and customized workflows. For command-line interface usage, please refer to [CLI Tools](#3.1).

## Overview

The Seamless Communication Python API provides interfaces for:

1. Running inference with SeamlessM4T models for tasks like speech-to-speech translation, speech-to-text translation, text-to-speech translation, text-to-text translation, and automatic speech recognition
2. Transcribing speech with timestamp information
3. Customizing generation parameters for both text and unit (speech) outputs

```mermaid
graph LR
    A["Python API"] --> B["Translator"]
    A --> C["Transcriber"]
    
    subgraph "Main Tasks"
        B --> D["Speech-to-Speech Translation (S2ST)"]
        B --> E["Speech-to-Text Translation (S2TT)"]
        B --> F["Text-to-Speech Translation (T2ST)"]
        B --> G["Text-to-Text Translation (T2TT)"]
        B --> H["Automatic Speech Recognition (ASR)"]
        C --> I["Speech Transcription with Timestamps"]
    end

    subgraph "Models"
        J["SeamlessM4T_v2_large"]
        K["SeamlessM4T_large"]
        L["SeamlessM4T_medium"]
        M["SeamlessM4T_small"]
    end
    
    B -.-> J
    B -.-> K
    B -.-> L
    B -.-> M
    C -.-> J
    C -.-> K
    C -.-> L
    C -.-> M
```

Sources:
- [src/seamless_communication/inference/transcriber.py]()
- [docs/m4t/README.md]()

## Core Classes

### Translator Class

The `Translator` class is the primary interface for working with Seamless Communication models. It provides methods for translating between different languages in both text and speech modalities.

```mermaid
classDiagram
    class "Translator" {
        +__init__(model_name, vocoder_name, device, dtype)
        +predict(input, task_str, tgt_lang, src_lang, text_generation_opts, unit_generation_opts)
    }
    
    class "SequenceGeneratorOptions" {
        +beam_size: int
        +soft_max_seq_len: Tuple[int, int]
        +step_processor: Optional
        +unk_penalty: float
    }
    
    "Translator" --> "SequenceGeneratorOptions" : uses
    
    class "Input Types" {
        +Text String
        +Audio Path
        +Audio Tensor
    }
    
    class "Output Types" {
        +Text Output
        +Speech Output
    }
    
    "Translator" --> "Input Types" : accepts
    "Translator" --> "Output Types" : produces
```

Sources:
- [docs/m4t/README.md:66-146]()
- [src/seamless_communication/cli/m4t/predict/predict.py:216-244]()

### Transcriber Class

The `Transcriber` class is used for automatic speech recognition with timestamp information. It provides detailed word-level transcription with timing and confidence scores.

```mermaid
classDiagram
    class "Transcriber" {
        +__init__(model_name_or_card, device, dtype)
        +transcribe(audio, src_lang, filter_width, sample_rate, denoise, denoise_config, chunk_size_sec, pause_length_sec)
        -run_inference()
        -denoise_audio()
    }
    
    class "Transcription" {
        +text: str
        +tokens: List[TranscriptionToken]
    }
    
    class "TranscriptionToken" {
        +text: str
        +time_s: float
        +prob: float
    }
    
    "Transcriber" --> "Transcription" : produces
    "Transcription" --> "TranscriptionToken" : contains
```

Sources:
- [src/seamless_communication/inference/transcriber.py:97-165]()
- [src/seamless_communication/inference/transcriber.py:77-94]()
- [src/seamless_communication/inference/transcriber.py:70-75]()

## Using the Translator Class

The `Translator` class is the main interface for running inference with Seamless Communication models. It supports multiple tasks including speech-to-speech translation (S2ST), speech-to-text translation (S2TT), text-to-speech translation (T2ST), text-to-text translation (T2TT), and automatic speech recognition (ASR).

### Initialization

```python
import torch
from seamless_communication.inference import Translator

# Initialize a Translator object with a model and vocoder
translator = Translator(
    model_name="seamlessM4T_v2_large",  # Options: seamlessM4T_v2_large, seamlessM4T_large, seamlessM4T_medium
    vocoder_name="vocoder_v2",          # Use vocoder_v2 for v2_large, vocoder_36langs for others
    device=torch.device("cuda:0"),      # Use "cpu" if no GPU is available
    dtype=torch.float16                 # Use torch.float32 for CPU
)
```

Sources:
- [docs/m4t/README.md:76-83]()
- [src/seamless_communication/cli/m4t/predict/predict.py:216]()

### Generation Options

Before running inference, you may want to configure generation options for both text and unit (speech) generation:

```python
from seamless_communication.inference import SequenceGeneratorOptions
from fairseq2.generation import NGramRepeatBlockProcessor

# Text generation options
text_generation_opts = SequenceGeneratorOptions(
    beam_size=5,                      # Beam size for text generation
    soft_max_seq_len=(1, 200),        # Maximum sequence length parameters (a, b) in ax + b
)

# Optional: Add n-gram blocking to prevent repetition
text_generation_opts.step_processor = NGramRepeatBlockProcessor(ngram_size=4)

# Unit generation options (for speech output)
unit_generation_opts = SequenceGeneratorOptions(
    beam_size=5,                      # Beam size for unit generation
    soft_max_seq_len=(25, 50),        # Maximum sequence length parameters
)
```

Sources:
- [src/seamless_communication/cli/m4t/predict/predict.py:159-188]()

### Speech-to-Speech Translation (S2ST)

```python
# Input: Audio file path or audio tensor
# Output: Translated speech and text

text_output, speech_output = translator.predict(
    input="path/to/audio.wav",           # Or audio tensor
    task_str="S2ST",                     # Speech-to-speech translation
    tgt_lang="spa",                      # Target language code (e.g., Spanish)
    text_generation_opts=text_generation_opts,
    unit_generation_opts=unit_generation_opts
)

# Save the translated audio
import torchaudio
torchaudio.save(
    "output.wav",
    speech_output.audio_wavs[0][0].cpu(),
    sample_rate=speech_output.sample_rate,
)

# Print the translated text
print(f"Translated text: {text_output[0]}")
```

Sources:
- [docs/m4t/README.md:93-100]()
- [docs/m4t/README.md:118-124]()

### Text-to-Speech Translation (T2ST)

```python
text_output, speech_output = translator.predict(
    input="Hello, how are you?",         # Input text
    task_str="T2ST",                     # Text-to-speech translation
    tgt_lang="fra",                      # Target language (e.g., French)
    src_lang="eng",                      # Source language (required for text input)
    text_generation_opts=text_generation_opts,
    unit_generation_opts=unit_generation_opts
)

# Save the translated audio
torchaudio.save(
    "output.wav",
    speech_output.audio_wavs[0][0].cpu(),
    sample_rate=speech_output.sample_rate,
)
```

Sources:
- [docs/m4t/README.md:102-110]()
- [docs/m4t/README.md:118-124]()

### Speech-to-Text Translation (S2TT)

```python
text_output, _ = translator.predict(
    input="path/to/audio.wav",           # Or audio tensor
    task_str="S2TT",                     # Speech-to-text translation
    tgt_lang="deu",                      # Target language (e.g., German)
    text_generation_opts=text_generation_opts,
    unit_generation_opts=None            # No unit generation needed for text output
)

print(f"Translated text: {text_output[0]}")
```

Sources:
- [docs/m4t/README.md:129-136]()

### Text-to-Text Translation (T2TT)

```python
text_output, _ = translator.predict(
    input="Hello, how are you?",         # Input text
    task_str="T2TT",                     # Text-to-text translation
    tgt_lang="ita",                      # Target language (e.g., Italian)
    src_lang="eng",                      # Source language (required for text input)
    text_generation_opts=text_generation_opts,
    unit_generation_opts=None            # No unit generation needed for text output
)

print(f"Translated text: {text_output[0]}")
```

Sources:
- [docs/m4t/README.md:148-156]()

### Automatic Speech Recognition (ASR)

```python
text_output, _ = translator.predict(
    input="path/to/audio.wav",           # Or audio tensor
    task_str="ASR",                      # Automatic speech recognition
    tgt_lang="eng",                      # Target language (same as source for ASR)
    text_generation_opts=text_generation_opts,
    unit_generation_opts=None            # No unit generation needed for text output
)

print(f"Transcribed text: {text_output[0]}")
```

Sources:
- [docs/m4t/README.md:138-146]()

## Using the Transcriber Class

The `Transcriber` class is used for detailed speech transcription with word-level timestamps and confidence scores. This is particularly useful for applications that require alignment between audio and text.

### Initialization

```python
import torch
from seamless_communication.inference import Transcriber

transcriber = Transcriber(
    model_name_or_card="seamlessM4T_v2_large",  # Model name or AssetCard
    device=torch.device("cuda:0"),              # Use "cpu" if no GPU is available
    dtype=torch.float32                         # Data type for model parameters
)
```

Sources:
- [src/seamless_communication/inference/transcriber.py:97-142]()

### Transcription with Timestamps

```python
# Transcribe audio with timestamps
transcription = transcriber.transcribe(
    audio="path/to/audio.wav",   # Path to audio file or audio tensor
    src_lang="eng",              # Source language
    filter_width=3,              # Window size for attention weights processing
    sample_rate=16000,           # Sample rate of the audio
    denoise=False,               # Whether to denoise the audio
    chunk_size_sec=20,           # Length of audio chunks in seconds for segmentation
    pause_length_sec=1.0         # Length of pause between audio chunks
)

# Access the full text
print(f"Transcribed text: {transcription.text}")

# Access individual tokens with timestamps and confidence scores
for token in transcription.tokens:
    print(f"Word: {token.text}, Time: {token.time_s:.2f}s, Confidence: {token.prob:.2f}")
```

Sources:
- [src/seamless_communication/inference/transcriber.py:326-368]()
- [src/seamless_communication/inference/transcriber.py:77-94]()

### Audio Denoising

The `Transcriber` class includes support for audio denoising using the Demucs model:

```python
from seamless_communication.denoise.demucs import DenoisingConfig

denoise_config = DenoisingConfig(
    model_name="demucs",  # Denoising model name
    num_workers=2         # Number of worker threads
)

transcription = transcriber.transcribe(
    audio="path/to/audio.wav",
    src_lang="eng",
    denoise=True,
    denoise_config=denoise_config
)
```

Sources:
- [src/seamless_communication/inference/transcriber.py:318-324]()
- [src/seamless_communication/inference/transcriber.py:338-343]()

## API Workflow Diagram

The following diagram illustrates the workflow for using the Python API for different translation tasks:

```mermaid
flowchart TD
    subgraph "Input"
        A1["Text Input"] --> A1_1["Tokenization"]
        A2["Speech Input"] --> A2_1["Audio Processing"]
        A2_1 --> A2_2["Denoising"]
        A2_2 --> A2_3["Segmentation"]
        A2_3 --> A2_4["Feature Extraction"]
    end

    subgraph "Translator.predict()"
        B1["Task Selection"]
        B2["Model Selection"]
        B3["Language Selection"]
        B4["Generation Options"]
    end

    subgraph "Processing"
        C1["Speech Encoding"]
        C2["Text Encoding"]
        C3["Text Decoding"]
        C4["Unit Decoding"]
        C5["Vocoding"]
    end

    subgraph "Output"
        D1["Text Output"]
        D2["Speech Output"]
    end

    A1_1 --> B1
    A2_4 --> B1
    
    B1 --> |"S2ST"| C1
    B1 --> |"S2TT/ASR"| C1
    B1 --> |"T2ST"| C2
    B1 --> |"T2TT"| C2
    
    C1 --> C3
    C2 --> C3
    
    C3 --> |"S2ST/T2ST"| C4
    C3 --> |"S2TT/T2TT/ASR"| D1
    
    C4 --> C5
    C5 --> D2
```

Sources:
- [docs/m4t/README.md:93-156]()
- [src/seamless_communication/cli/m4t/predict/predict.py:235-242]() 

## Model Architecture and API Connection

This diagram shows how the Python API interfaces with the underlying model architecture:

```mermaid
graph TD
    subgraph "Python API Classes"
        Translator["Translator"]
        Transcriber["Transcriber"]
        SequenceGeneratorOptions["SequenceGeneratorOptions"]
    end
    
    subgraph "Model Architecture"
        UnitYModel["UnitYModel"]
        UnitYX2TModel["UnitYX2TModel"]
        
        subgraph "Speech Processing"
            SpeechEncoderFrontend["SpeechEncoderFrontend"]
            SpeechEncoder["SpeechEncoder"]
        end
        
        subgraph "Text Processing"
            TextEncoderFrontend["TextEncoderFrontend"]
            TextEncoder["TextEncoder"]
            TextDecoderFrontend["TextDecoderFrontend"] 
            TextDecoder["TextDecoder"]
            FinalProj["FinalProj"]
        end
        
        subgraph "Unit Generation"
            T2UModel["T2UModel/NART2UModel"]
        end
        
        subgraph "Vocoding"
            Vocoder["Vocoder"]
        end
    end
    
    Translator --> UnitYModel
    Translator --> Vocoder
    Transcriber --> UnitYX2TModel
    
    UnitYModel --> SpeechEncoderFrontend
    UnitYModel --> SpeechEncoder
    UnitYModel --> TextEncoderFrontend
    UnitYModel --> TextEncoder
    UnitYModel --> TextDecoderFrontend
    UnitYModel --> TextDecoder
    UnitYModel --> FinalProj
    UnitYModel --> T2UModel
    
    UnitYX2TModel --> SpeechEncoderFrontend
    UnitYX2TModel --> SpeechEncoder
    UnitYX2TModel --> TextDecoderFrontend
    UnitYX2TModel --> TextDecoder
    UnitYX2TModel --> FinalProj
```

Sources:
- [src/seamless_communication/models/unity/builder.py:427-477]()
- [src/seamless_communication/inference/transcriber.py:115-122]()

## Supported Models

The API supports multiple model variants with different sizes and capabilities:

| Model Name | Size | Architecture | Languages (Text) | Languages (Speech) |
|------------|------|--------------|-----------------|-------------------|
| `seamlessM4T_v2_large` | 2.3B | UnitY2 | 96 | 101 input / 35 output |
| `seamlessM4T_large` | 2.3B | UnitY | 96 | 101 input / 35 output |
| `seamlessM4T_medium` | 1.2B | UnitY | 200 | 101 input / 35 output |
| `seamlessM4T_small` (UnitY-Small) | - | UnitY | - | - |
| `seamless_micro` | 512 dim | UnitY | 5 | 5 |
| `seamless_nano` | 256 dim | UnitY | 5 | 5 |

Sources:
- [docs/m4t/README.md:31-36]()
- [src/seamless_communication/cards/nano.yaml:7-37]()

## Advanced Usage

### Custom Model Loading

The `Translator` class can also be initialized with custom model paths:

```python
from seamless_communication.inference import Translator
import torch

# Load a model directly from a checkpoint path
translator = Translator(
    model_name_or_path="path/to/model.pt",
    vocoder_name_or_path="path/to/vocoder.pt",
    device=torch.device("cuda:0"),
    dtype=torch.float16
)
```

### Batch Processing

For processing multiple inputs, you can create a loop and reuse the `Translator` instance:

```python
audio_files = ["audio1.wav", "audio2.wav", "audio3.wav"]
target_languages = ["fra", "deu", "spa"]

results = []
for audio_file, tgt_lang in zip(audio_files, target_languages):
    text_output, speech_output = translator.predict(
        input=audio_file,
        task_str="S2ST",
        tgt_lang=tgt_lang,
        text_generation_opts=text_generation_opts,
        unit_generation_opts=unit_generation_opts
    )
    results.append((text_output[0], speech_output))
    
    # Save output if needed
    torchaudio.save(
        f"output_{tgt_lang}.wav",
        speech_output.audio_wavs[0][0].cpu(),
        sample_rate=speech_output.sample_rate,
    )
```

### Audio Preprocessing

The `Transcriber` class includes built-in audio preprocessing capabilities:

1. Denoising using the Demucs model
2. Segmentation for long audio using the Silero VAD (Voice Activity Detection)
3. Feature extraction with filter bank features

This preprocessing pipeline automatically handles long audio files by segmenting them into manageable chunks and processing each chunk individually.

Sources:
- [src/seamless_communication/inference/transcriber.py:379-402]()

---

# Page: GGML Integration

# GGML Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/README.md](ggml/README.md)
- [ggml/examples/common.h](ggml/examples/common.h)
- [ggml/examples/unity/CMakeLists.txt](ggml/examples/unity/CMakeLists.txt)
- [ggml/examples/unity/fairseq2.cpp](ggml/examples/unity/fairseq2.cpp)
- [ggml/examples/unity/model_loader.cpp](ggml/examples/unity/model_loader.cpp)
- [ggml/examples/unity/unity.cpp](ggml/examples/unity/unity.cpp)
- [ggml/include/ggml/ggml-alloc.h](ggml/include/ggml/ggml-alloc.h)
- [ggml/include/ggml/ggml.h](ggml/include/ggml/ggml.h)
- [ggml/test_unity_cpp.py](ggml/test_unity_cpp.py)

</details>



This page documents the GGML integration for the Seamless Communication models, which enables efficient inference using optimized C/C++ implementations. The GGML integration provides the ability to run Seamless models on various hardware platforms with reduced memory footprint and improved inference speed compared to the Python implementation.

For information about using the models via Python API, see [Python API](#3.2).

## Overview

[GGML](https://github.com/ggerganov/ggml) is an open-source tensor computation library written in C that focuses on efficient CPU inference for machine learning models. The Seamless Communication project integrates GGML to provide:

1. Efficient model inference with optimized C/C++ implementation
2. Reduced memory usage through model quantization
3. Improved cross-platform compatibility
4. Support for speech-to-text translation (S2TT), automatic speech recognition (ASR), and text-to-text translation (T2TT)

The integration currently supports SeamlessM4T and NLLB models, with capabilities being actively developed.

## Architecture

The GGML integration consists of multiple components that work together to enable efficient inference with Seamless models.

### GGML Integration Architecture

```mermaid
graph TD
    subgraph "Seamless Models"
        PyTorch["PyTorch Models"]
        Fairseq2API["Fairseq2 Python API"]
    end
    
    subgraph "GGML Integration"
        Converter["ggml_convert.py"]
        GGMLModels["GGML Model Files (.ggml)"]
        UnityLib["unity_lib (Core C++ Library)"]
        UnityExe["unity.cpp (CLI Tool)"]
        PyBindings["Python Bindings"]
    end
    
    PyTorch -->|"Export"| Converter
    Converter -->|"Create"| GGMLModels
    GGMLModels -->|"Load"| UnityLib
    UnityLib -->|"Powers"| UnityExe
    UnityLib -->|"Powers"| PyBindings
    PyBindings -->|"Interface with"| Fairseq2API
```

Sources: [ggml/examples/unity/unity.cpp](), [ggml/README.md](), [ggml/test_unity_cpp.py]()

### Component Relationships

```mermaid
graph TD
    unity["unity.cpp (CLI interface)"] 
    unity_lib["unity_lib.cpp/h (Core library)"]
    fairseq2["fairseq2.cpp (Model implementation)"]
    model_loader["model_loader.cpp (Load model weights)"]
    ggml["ggml.h/ggml-alloc.h (GGML library)"]
    
    unity -->|"uses"| unity_lib
    unity_lib -->|"uses"| fairseq2
    unity_lib -->|"uses"| model_loader
    fairseq2 -->|"uses"| ggml
    model_loader -->|"uses"| ggml
```

Sources: [ggml/examples/unity/CMakeLists.txt](), [ggml/examples/unity/unity.cpp](), [ggml/examples/unity/fairseq2.cpp](), [ggml/examples/unity/model_loader.cpp]()

## Model Conversion

To use Seamless models with GGML, you must first convert them from the original PyTorch format to the GGML format. The repository provides a conversion script for this purpose.

### Model Conversion Process

```mermaid
flowchart LR
    PT["PyTorch Model"]-->|"ggml_convert.py"| GGML["GGML Model File"]
    GGML-->|"load_fairseq2_ggml_file()"| Runtime["GGML Runtime"]
```

The conversion process is handled by the `ggml_convert.py` script:

```bash
python ggml_convert.py -m MODEL_NAME
```

Where `MODEL_NAME` corresponds to asset cards in fairseq2/seamless_communication, such as `seamlessM4T_medium` or `seamlessM4T_large`.

Sources: [ggml/README.md](), [ggml/examples/unity/model_loader.cpp]()

## Building the GGML Runtime

To build the interactive console for running S2TT, ASR, and T2TT tasks:

```bash
cd seamless_communication/ggml
mkdir build; cd build
cmake -DGGML_OPENBLAS=ON \
    -DBUILD_SHARED_LIBS=On \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_FLAGS="-g2 -fno-omit-frame-pointer" \
    ..
make -j4 unity  # Builds the interactive console
```

OpenBLAS is highly recommended for better performance (up to 8x speedup on test machines).

Sources: [ggml/README.md](), [ggml/examples/unity/CMakeLists.txt]()

## Using the CLI Interface

The GGML integration provides a command-line interface for running inference with Seamless models.

### Speech-to-Text Translation (S2TT) and ASR

To launch an interactive console for S2TT and ASR:

```bash
OPENBLAS_NUM_THREADS=8 ./bin/unity --model seamlessM4T_medium.ggml
```

In the console, enter the path to a WAV file and the target language, separated by space:
```
Enter audio_path and tgt_lang, separated by space (or 'exit' to quit):
example.wav eng
```

### Text-to-Text Translation (T2TT)

To launch an interactive console for T2TT:

```bash
OPENBLAS_NUM_THREADS=8 ./bin/unity --model nllb-200_dense_1b.ggml --text
```

In the console, enter the input text and target language, separated by space:
```
Enter input_text and tgt_lang, separated by space (or 'exit' to quit):
Hello world eng_Latn
```

Note that for T2TT, the language code should align with [NLLB BCP-47 code](https://github.com/facebookresearch/flores/blob/main/flores200/README.md#languages-in-flores-200), which is different from the 3-letter language code used for S2TT tasks.

Sources: [ggml/README.md](), [ggml/examples/unity/unity.cpp:84-182]()

### CLI Parameters

The CLI interface supports the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-h`, `--help` | Show help message | |
| `-t N`, `--threads N` | Number of threads for computation | 4 |
| `-v`, `--verbose` | Print word-level confidence and LID scores | off |
| `-m FNAME`, `--model FNAME` | Model path | `seamlessM4T_medium.ggml` |
| `--text` | Enable text-to-text translation | off |
| `--beam-size` | Beam size for generation | 5 |
| `-M`, `--mem` | Memory buffer size for long inputs (MB) | 512 |
| `--max-audio` | Maximum duration of audio in seconds | 30 |

Sources: [ggml/examples/unity/unity.cpp:14-32](), [ggml/examples/unity/unity.cpp:34-48]()

## Inference Flow

The following diagram illustrates the inference flow when using the GGML integration:

```mermaid
sequenceDiagram
    participant Input as "Input (Audio/Text)"
    participant Unity as "unity.cpp"
    participant UnityLib as "unity_lib.cpp"
    participant Loader as "model_loader.cpp"
    participant Fairseq2 as "fairseq2.cpp"
    participant Output as "Output (Translation)"
    
    Input->>Unity: Process input file/text
    Unity->>UnityLib: Call unity_eval_speech/unity_eval_text
    UnityLib->>Loader: Load model with load_fairseq2_ggml_file()
    Loader->>Fairseq2: Set up computation graph
    Fairseq2->>UnityLib: Execute inference
    UnityLib->>Unity: Return result (Result struct)
    Unity->>Output: Display translation
```

Sources: [ggml/examples/unity/unity.cpp:85-185](), [ggml/examples/unity/model_loader.cpp:217-229](), [ggml/examples/unity/fairseq2.cpp]()

## Available Models

Pre-converted GGML models are available for download:

| Model | Link |
|-------|------|
| SeamlessM4T_large | [model](dl.fbaipublicfiles.com/seamless/models/seamlessM4T_large.ggml) |
| SeamlessM4T_medium | [model](dl.fbaipublicfiles.com/seamless/models/seamlessM4T_medium.ggml) |
| NLLB_dense_1b | [model](dl.fbaipublicfiles.com/seamless/models/nllb-200_dense_1b.ggml) |
| NLLB_distill_600m | [model](dl.fbaipublicfiles.com/seamless/models/nllb-200_dense_distill_600m.ggml) |

Sources: [ggml/README.md]()

## Python Bindings

The GGML integration also provides Python bindings for better development experience. This allows you to use the C++ implementation from Python code, which can be useful for testing or integration with other Python applications.

Example usage can be found in the test file [ggml/test_unity_cpp.py]().

Sources: [ggml/README.md](), [ggml/test_unity_cpp.py]()

## Internal Architecture

The GGML integration makes extensive use of GGML's tensor operations to implement the Seamless model architecture. The implementation includes:

1. Linear layers (`Linear_forward`)
2. Layer normalization (`LayerNorm_forward`)
3. Feed-forward networks (`StandardFeedForwardNetwork_forward`, `SiluFeedForwardNetwork_forward`)
4. Multi-head attention (`MultiheadAttention_forward`)
5. Transformer encoder/decoder layers
6. Audio processing (waveform to filterbank conversion)

The `fairseq2.cpp` file contains the core implementations of these operations, which are used to build the computational graph for the model.

Sources: [ggml/examples/unity/fairseq2.cpp]()

## Performance Considerations

### Memory Optimization

The GGML integration uses several techniques to optimize memory usage:

1. Efficient memory allocation with `ggml-alloc.h`
2. Reusing computation buffers across inference steps
3. Key-value caching for attention layers
4. Memory buffer size control with the `--mem` parameter

Sources: [ggml/examples/unity/fairseq2.cpp:26-29](), [ggml/include/ggml/ggml-alloc.h]()

### OpenBLAS Integration

For optimal performance, it's strongly recommended to build with OpenBLAS support, which can provide up to 8x speedup on test machines:

```bash
cmake -DGGML_OPENBLAS=ON ...
```

Sources: [ggml/README.md]()

## Current Limitations and Future Work

The GGML integration is still under active development. Current limitations include:

1. Only S2TT, ASR, and T2TT tasks are supported; T2ST and S2ST are planned for future releases
2. Different language code formats are used between S2TT and T2TT tasks
3. Some advanced features from the Python API might not be available yet

The project welcomes contributions to address these limitations and extend the functionality.

Sources: [ggml/README.md]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This page provides an overview of the additional capabilities in the Seamless Communication framework that enhance the core translation functionality. These features work alongside the primary models to handle challenging real-world inputs, ensure safety, and enable key processing steps in the speech translation pipeline.

For information about the core models and their architectures, see [Model Architecture](#2).
For usage guides on how to use these models through various interfaces, see [Usage Guides](#3).

## Audio Preprocessing

The Seamless Communication framework includes specialized tools for preprocessing audio inputs, particularly important when dealing with real-world recordings that may be noisy or lengthy.

### Denoising with Demucs

Demucs is integrated into the framework to remove background noise from speech inputs, significantly improving translation quality for audio recorded in challenging environments.

#### How Denoising Works

Demucs works by separating the audio into different sources (voice, noise, etc.) and then isolating the voice component. The implementation in Seamless Communication provides a configurable interface through the `DenoisingConfig` class.

#### Using Denoising

Denoising is integrated into the `Transcriber` class and can be enabled when performing translation or transcription:

```python
from seamless_communication.inference import Transcriber
from seamless_communication.denoise.demucs import DenoisingConfig

transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cpu"),
    dtype=torch.float32,
)

denoise_config = DenoisingConfig(float32=True)
txt = transcriber.transcribe(
    audio="example.wav", 
    src_lang="eng", 
    denoise=True, 
    denoise_config=denoise_config
)
```

### Segmentation with Silero VAD

For long audio inputs, the framework provides automatic segmentation using Silero VAD (Voice Activity Detection), which divides audio recordings into manageable chunks based on speech presence.

#### How Segmentation Works

Silero VAD detects speech by computing speech probabilities using sliding windows, then creating segments based on these probabilities. The implementation automatically handles resampling and ensures efficient processing.

#### Using Segmentation

Segmentation is automatically applied when the audio length exceeds a specified chunk size:

```python
transcriber = Transcriber(
    "seamlessM4T_v2_large",
    device=torch.device("cpu"),
    dtype=torch.float32,
)

txt = transcriber.transcribe(
    audio="long_recording.wav", 
    src_lang="eng", 
    chunk_size_sec=10, 
    pause_length_sec=0.5
)
```

The parameters `chunk_size_sec` (default: 20 seconds) and `pause_length_sec` (default: 1 second) control the maximum segment length and the required silence duration between segments.

**Audio Preprocessing Pipeline**

```mermaid
graph TD
    Audio["Input Audio"] --> Transcriber["Transcriber.transcribe()"]
    
    subgraph "Internal Processing"
        DenoisingCheck{"denoise=True?"}
        Demucs["Demucs.denoise()"]
        ChunkCheck{"Length > chunk_size_sec?"}
        Segmenter["SileroVADSegmenter"]
        FbankExtraction["WaveformToFbankConverter"]
    end
    
    Transcriber --> DenoisingCheck
    DenoisingCheck -->|"Yes"| Demucs
    DenoisingCheck -->|"No"| ChunkCheck
    Demucs --> ChunkCheck
    ChunkCheck -->|"Yes"| Segmenter
    ChunkCheck -->|"No"| FbankExtraction
    Segmenter --> FbankExtraction
    FbankExtraction --> M4TModel["SeamlessM4T Model"]
    M4TModel --> Output["Translation Result"]
```

Sources: [src/seamless_communication/inference/README.md:18-95]()

## Toxicity Detection

The Seamless Communication framework includes multilingual toxicity detection capabilities to help ensure safe and appropriate use of the translation capabilities.

### ETOX: Multilingual Text Toxicity Detection

ETOX provides toxicity detection for text content across multiple languages. This MIT-licensed tool helps identify and filter potentially harmful content in text inputs or outputs.

### MuTox: Universal Multilingual Audio-based Toxicity Detection

MuTox extends toxicity detection to the audio domain, providing zero-shot detection capabilities for potentially harmful speech content. This tool works directly with audio inputs, enabling content moderation without requiring a separate speech-to-text step first.

**Toxicity Detection System**

```mermaid
graph TD
    Input["User Input"] --> InputType{"Input Type"}
    InputType -->|"Text"| EToxDetector["EToxDetector"]
    InputType -->|"Audio"| MuToxDetector["MuToxDetector"]
    
    EToxDetector --> TextPrediction["EToxDetector.predict()"]
    TextPrediction --> TextResult["EToxResult"]
    TextResult --> TextToxic{"is_toxic?"}
    
    MuToxDetector --> AudioDetection["MuToxDetector.detect()"]
    AudioDetection --> AudioResult["MuToxResult"]
    AudioResult --> AudioToxic{"is_toxic?"}
    
    TextToxic -->|"Yes"| BlockText["Block or Flag Content"]
    TextToxic -->|"No"| ProcessText["Process Translation"]
    
    AudioToxic -->|"Yes"| BlockAudio["Block or Flag Content"]
    AudioToxic -->|"No"| ProcessAudio["Process Translation"]
```

Sources: [README.md:302-308]()

## Audio to Units Conversion

The Seamless models use discrete speech units as an intermediate representation for speech synthesis. The framework provides tools for converting raw audio to these units, which are then used for generating speech outputs.

### Reduced vs. Non-Reduced Units

Different models in the framework use different types of units:
- SeamlessM4T v1 uses **reduced units**
- Other models (including SeamlessM4T v2, SeamlessExpressive, and SeamlessStreaming) use **non-reduced units**

The conversion process handles both types appropriately based on the target model. The CLI tool for audio-to-units conversion can be used as follows:

```bash
m4t_audio_to_units <path_to_input_audio> --output_path <path_to_save_units>
```

**Audio to Units Conversion Process**

```mermaid
graph TD
    AudioInput["Raw Audio Input"] --> AudioDecoder["AudioDecoder"]
    AudioDecoder --> FbankConverter["WaveformToFbankConverter"]
    FbankConverter --> SpeechEncoder["W2v-BERT 2.0 Speech Encoder"]
    SpeechEncoder --> UnitExtractor["UnitExtractor"]
    
    UnitExtractor --> ModelType{"Target Model?"}
    ModelType -->|"SeamlessM4T v1"| ReducedUnits["Reduced Units"]
    ModelType -->|"Other models"| NonReducedUnits["Non-Reduced Units"]
    
    ReducedUnits --> UnitFile["Discrete Units File"]
    NonReducedUnits --> UnitFile
    
    UnitFile --> Usage["Used for:"]
    Usage --> UsageA["1. Speech Synthesis"]
    Usage --> UsageB["2. Model Training"]
    Usage --> UsageC["3. Evaluation"]
```

Sources: [README.md:254-255]()

## W2v-BERT 2.0 Speech Encoder

The W2v-BERT 2.0 speech encoder, also known as Conformer-Shaw, is a foundational component of all Seamless models. This 600M parameter model provides high-quality speech representations that power the translation capabilities.

### Architecture

The encoder uses a Conformer architecture with self-attention windowing through the Sliding Hidden Access Memory (SHAW) approach, which enables efficient processing of long sequences. As described in the Seamless paper, this encoder builds on the original wav2vec 2.0 and w2v-BERT designs with improvements for multilingual speech processing.

### Usage

The W2v-BERT 2.0 speech encoder can be loaded and used independently:

```python
from seamless_communication.models.conformer_shaw import load_conformer_shaw_model

model = load_conformer_shaw_model("conformer_shaw", device=device, dtype=dtype)
model.eval()

# Process audio input
with torch.inference_mode():
  seqs, padding_mask = model.encoder_frontend(seqs, padding_mask)
  seqs, padding_mask = model.encoder(seqs, padding_mask)
```

**W2v-BERT 2.0 Architecture and Processing Flow**

```mermaid
graph TD
    Input["Audio Input"] --> AudioDecoder["AudioDecoder"]
    AudioDecoder --> FbankConverter["WaveformToFbankConverter"]
    FbankConverter --> GetSeqsAndMask["get_seqs_and_padding_mask()"]
    
    subgraph "W2v-BERT 2.0 Model"
        EncoderFrontend["model.encoder_frontend()"]
        EncoderStack["model.encoder()"]
    end
    
    GetSeqsAndMask --> EncoderFrontend
    EncoderFrontend --> EncoderStack
    EncoderStack --> EncodedRepresentations["Encoded Speech Representations"]
    
    EncodedRepresentations --> Applications["Applications:"]
    Applications --> App1["Speech Translation"]
    Applications --> App2["Speech Recognition"]
    Applications --> App3["Audio Encoding"]
```

Sources: [src/seamless_communication/cards/conformer_shaw.yaml:1-11](), [README.md:162-165](), [README.md:178-205]()

## Summary

The advanced features in the Seamless Communication framework provide essential capabilities for:

1. **Audio Preprocessing**: Improving input quality through denoising and segmentation
2. **Toxicity Detection**: Ensuring safe content in multiple languages and modalities
3. **Audio to Units Conversion**: Enabling the discrete representation needed for speech synthesis
4. **Speech Encoding**: Providing high-quality speech representations with W2v-BERT 2.0

These features work together with the core models to deliver accurate, efficient, and safe translation capabilities across languages and modalities.

---

# Page: Audio Preprocessing

# Audio Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/seamless_communication/denoise/__init__.py](src/seamless_communication/denoise/__init__.py)
- [src/seamless_communication/denoise/demucs.py](src/seamless_communication/denoise/demucs.py)
- [src/seamless_communication/segment/__init__.py](src/seamless_communication/segment/__init__.py)
- [src/seamless_communication/segment/silero_vad.py](src/seamless_communication/segment/silero_vad.py)
- [tests/unit/denoise/__init__.py](tests/unit/denoise/__init__.py)
- [tests/unit/denoise/test_demucs.py](tests/unit/denoise/test_demucs.py)
- [tests/unit/segment/__init__.py](tests/unit/segment/__init__.py)
- [tests/unit/segment/test_silero_vad.py](tests/unit/segment/test_silero_vad.py)

</details>



This page documents the audio preprocessing capabilities in the Seamless Communication framework. Audio preprocessing is a critical step for improving the quality and effectiveness of speech translation models, particularly when dealing with real-world audio that may contain noise or require segmentation.

For information about toxicity detection, see [Toxicity Detection](#4.2). For information about converting audio to discrete units, see [Audio to Units Conversion](#4.3).

## Overview

The Seamless Communication framework includes two primary audio preprocessing components:

1. **Denoising** - Removing noise from audio inputs using the Demucs model
2. **Segmentation** - Splitting long audio inputs into manageable chunks using the Silero Voice Activity Detection (VAD) system

These preprocessing steps help ensure that the audio input to the translation models is clean and properly segmented, which significantly improves model performance.

```mermaid
flowchart TD
    A["Raw Audio Input"] --> B["Denoising (Demucs)"]
    B --> C["Segmentation (Silero VAD)"]
    C --> D["Clean, Segmented Audio"]
    D --> E["Seamless Models"]
    
    subgraph "Preprocessing Pipeline"
        B
        C
    end
    
    subgraph "Model Input"
        D
    end
```

Sources: [src/seamless_communication/denoise/demucs.py:1-121](), [src/seamless_communication/segment/silero_vad.py:1-288]()

## Denoising with Demucs

The Seamless Communication framework uses the Demucs model for audio denoising. Demucs is a deep learning model designed to separate different audio sources in a mixture, which makes it effective for extracting clean vocals from noisy recordings.

### Denoising Configuration

The `DenoisingConfig` class provides configuration options for the Demucs denoiser:

```mermaid
classDiagram
    class DenoisingConfig {
        filter_width: int = 3
        model: str = "htdemucs"
        sample_rate: int = 16000
        two_stems: Optional[str] = None
        float32: bool = False
        int24: bool = False
    }
    
    class Demucs {
        denoise_config: DenoisingConfig
        temp_files: List[str]
        +__init__(denoise_config)
        +run_command_with_temp_file(cmd)
        +cleanup_temp_files()
        +denoise(audio) -> MemoryBlock
    }
    
    DenoisingConfig <-- Demucs
```

Sources: [src/seamless_communication/denoise/demucs.py:28-43](), [src/seamless_communication/denoise/demucs.py:45-51]()

### Denoising Process

The denoising process in the Seamless Communication framework follows these steps:

```mermaid
flowchart TD
    A["Audio Input (Tensor or File Path)"] --> B{"Input Type Check"}
    B -->|Tensor| C["Convert to Temporary WAV File"]
    B -->|File Path| D["Use Directly"]
    C --> E["File Existence Check"]
    D --> E
    E -->|"Exists"| F["Create Temporary Directory"]
    F --> G["Run Demucs Command"]
    G --> H["Process Output File"]
    H --> I["Load Audio with torchaudio"]
    I --> J["Process Channels (if needed)"]
    J --> K["Resample (if needed)"]
    K --> L["Return as MemoryBlock"]
```

Sources: [src/seamless_communication/denoise/demucs.py:68-120]()

### Denoising Implementation

The `Demucs` class handles the denoising process by:

1. Accepting audio input as either a PyTorch Tensor or a file path
2. Converting Tensor inputs to temporary WAV files if needed
3. Running the Demucs command-line tool to perform the denoising
4. Processing the output to ensure it meets the required audio specifications
5. Returning the denoised audio as a `MemoryBlock`

Key features:
- Automatically manages temporary files
- Uses the "htdemucs" model by default
- Extracts the vocals track from the denoised output
- Ensures the output is mono-channel and at 16kHz sample rate

Sources: [src/seamless_communication/denoise/demucs.py:68-120](), [tests/unit/denoise/test_demucs.py:13-36]()

## Segmentation with Silero VAD

The Seamless Communication framework uses the Silero Voice Activity Detection (VAD) system to segment audio based on speech activity. This is particularly useful for processing long audio files that need to be split into manageable chunks for translation.

### Segmentation Configuration

The `SileroVADSegmenter` class is initialized with the following parameters:

```mermaid
classDiagram
    class SileroVADSegmenter {
        model: SileroVADModel
        sample_rate: int = 16000
        chunk_size_sec: int = 10
        pause_length: float = 0.5
        +__init__(sample_rate, chunk_size_sec, pause_length)
        +segment_long_input(audio) -> List[List[int]]
        +get_speech_timestamps(audio, model, sampling_rate, min_speech_duration_ms, window_size_samples) -> List[Tuple[int, int]]
        +recursive_split(sgm, segments, max_segment_length, min_segment_length, window_size_samples, threshold)
        +pdac(probs, max_segment_length, min_segment_length, window_size_samples) -> List[Segment]
    }
    
    class Segment {
        start: int
        end: int
        probs: np.ndarray
        duration: float
        +__init__(start, end, probs)
    }
    
    SileroVADSegmenter ..> Segment
```

Sources: [src/seamless_communication/segment/silero_vad.py:17-27](), [src/seamless_communication/segment/silero_vad.py:282-288]()

### Segmentation Process

The segmentation process in the Seamless Communication framework follows these steps:

```mermaid
flowchart TD
    A["Audio Input"] --> B["Load Silero VAD Model"]
    B --> C["Get Speech Probabilities"]
    C --> D["Process Audio in Windows"]
    D --> E["Identify Speech Timestamps"]
    E --> F["Group Timestamps into Segments"]
    F --> G["Apply Duration Constraints"]
    G --> H["Return Segmented Audio"]
    
    subgraph "Recursive Splitting Process"
        I["Check Segment Duration"]
        I -->|"Too Long"| J["Find Optimal Split Point"]
        J --> K["Split Segment"]
        K --> L["Trim Split Segments"]
        L --> I
    end
    
    G --> I
```

Sources: [src/seamless_communication/segment/silero_vad.py:29-62](), [src/seamless_communication/segment/silero_vad.py:95-169]()

### Segmentation Implementation

The `SileroVADSegmenter` class works by:

1. Loading the Silero VAD model from PyTorch Hub
2. Processing the audio input with a sliding window to get speech probabilities
3. Identifying speech timestamps based on these probabilities
4. Splitting long segments recursively to ensure they meet duration constraints
5. Returning segments as lists of start and end sample indices

Key features:
- Configurable maximum segment length (`chunk_size_sec`)
- Configurable pause detection (`pause_length`)
- Recursive splitting of long segments using the PDAC (Probabilistic Duration-Aware Chunking) algorithm
- Trimming segments to ensure they contain speech above a threshold

Sources: [src/seamless_communication/segment/silero_vad.py:154-169](), [src/seamless_communication/segment/silero_vad.py:212-280](), [tests/unit/segment/test_silero_vad.py:13-59]()

## Integration in the Seamless Communication Pipeline

The audio preprocessing components are designed to be used as part of the broader Seamless Communication pipeline. Here's how they fit into the overall system:

```mermaid
flowchart TD
    A["Raw Audio Input"] --> B["Audio Preprocessing"]
    
    subgraph "Audio Preprocessing"
        C["Denoising with Demucs"]
        D["Segmentation with Silero VAD"]
        C --> D
    end
    
    B --> E["Seamless Models"]
    
    subgraph "Seamless Models"
        F["SeamlessM4T"]
        G["SeamlessExpressive"]
        H["SeamlessStreaming"]
    end
    
    E --> I["Translation Output"]
    
    B -.-> C
    B -.-> D
    E -.-> F
    E -.-> G
    E -.-> H
```

The audio preprocessing pipeline:

1. Takes raw audio input from various sources
2. Optionally applies denoising to clean the audio
3. Optionally segments the audio into manageable chunks
4. Feeds the processed audio to the Seamless models for translation

This preprocessing helps ensure that the models receive clean, properly segmented audio, which improves translation quality and performance.

Sources: [src/seamless_communication/denoise/demucs.py:1-121](), [src/seamless_communication/segment/silero_vad.py:1-288]()

## Usage Examples

### Denoising Example

To use the Demucs denoiser:

1. Create a `DenoisingConfig` with desired parameters
2. Initialize a `Demucs` instance with this configuration
3. Call the `denoise` method with either a file path or a PyTorch Tensor

### Segmentation Example

To use the Silero VAD segmenter:

1. Initialize a `SileroVADSegmenter` with desired parameters
2. Call the `segment_long_input` method with a PyTorch Tensor containing the audio
3. Process the returned segments as needed

These preprocessing components can be used independently or together, depending on the specific requirements of the application.

Sources: [tests/unit/denoise/test_demucs.py:13-36](), [tests/unit/segment/test_silero_vad.py:13-59]()

---

# Page: Toxicity Detection

# Toxicity Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/seamless_communication/cli/toxicity/mutox/README.md](src/seamless_communication/cli/toxicity/mutox/README.md)
- [src/seamless_communication/cli/toxicity/mutox/mutox_example.ipynb](src/seamless_communication/cli/toxicity/mutox/mutox_example.ipynb)
- [src/seamless_communication/cli/toxicity/mutox/mutox_speech.py](src/seamless_communication/cli/toxicity/mutox/mutox_speech.py)
- [src/seamless_communication/cli/toxicity/mutox/mutox_text.py](src/seamless_communication/cli/toxicity/mutox/mutox_text.py)
- [src/seamless_communication/toxicity/mutox/builder.py](src/seamless_communication/toxicity/mutox/builder.py)

</details>



## Purpose and Scope

This document provides technical documentation on the MuTox (Multilingual Universal Toxicity) system within the Seamless Communication framework. MuTox enables detection of toxic content in both speech and text across a wide range of languages. This system is designed to work as a standalone component that can be integrated with other parts of the Seamless Communication system for content filtering and moderation purposes.

Sources: [src/seamless_communication/cli/toxicity/mutox/README.md:1-11]()

## Overview

MuTox is a multilingual, audio-based toxicity detection system trained on the MuTox dataset - the first highly multilingual audio-based dataset with toxicity labels. The system can process both speech and text inputs, calculate embeddings using SONAR encoders, and then classify those embeddings for toxicity.

Key features:
- Zero-shot toxicity detection across 100+ languages
- Support for both speech and text input modalities
- Higher accuracy than text-based classifiers (by more than 1% AUC)
- Significantly improved precision and recall (~2.5 times better) compared to wordlist-based classifiers

Sources: [src/seamless_communication/cli/toxicity/mutox/README.md:1-11]()

## Architecture

MuTox utilizes a combination of SONAR encoders and a classification head to detect toxic content.

```mermaid
flowchart TD
    subgraph "MuTox System"
        direction TB
        subgraph "Input Processing"
            direction LR
            Speech["Speech Input"] --> SpeechEncoder["SONAR Speech Encoder"]
            Text["Text Input"] --> TextEncoder["SONAR Text Encoder"]
        end
        
        SpeechEncoder --> Embedding["Embedding Vector"]
        TextEncoder --> Embedding
        
        subgraph "MutoxClassifier"
            direction TB
            Embedding --> DropoutLayer["Dropout(0.01)"]
            DropoutLayer --> Layer1["Linear(1024, 512)"]
            Layer1 --> ReLU1["ReLU"]
            ReLU1 --> Layer2["Linear(512, 128)"]
            Layer2 --> ReLU2["ReLU"]
            ReLU2 --> Layer3["Linear(128, 1)"]
        end
        
        Layer3 --> Score["Toxicity Score (Logit)"]
    end
```

The architecture consists of:

1. **Input Processing**:
   - For speech: SONAR speech encoder converts audio to 1024-dimensional embeddings
   - For text: SONAR text encoder converts text to embeddings of the same dimensionality

2. **Classification Head**:
   - Three-layer feedforward neural network
   - Input size: 1024 (SONAR embedding dimension)
   - Hidden layers: 512 and 128 dimensions
   - Output: Single logit value representing toxicity score

Sources: [src/seamless_communication/toxicity/mutox/builder.py:44-69](), [src/seamless_communication/cli/toxicity/mutox/README.md:45-53]()

## Implementation Details

### MuTox Classifier

The classifier itself is a straightforward feed-forward neural network with three layers:

```mermaid
flowchart LR
    Input["Input (1024)"] --> Dropout["Dropout(0.01)"]
    Dropout --> FC1["Linear(1024→512)"]
    FC1 --> ReLU1["ReLU"]
    ReLU1 --> FC2["Linear(512→128)"]
    FC2 --> ReLU2["ReLU"]
    ReLU2 --> FC3["Linear(128→1)"]
    FC3 --> Output["Output (Logit)"]
```

The classifier takes SONAR embeddings as input and outputs a single value (logit). This value can be interpreted as the toxicity score, where:
- Negative values indicate less toxic content
- Positive values indicate more toxic content
- Zero corresponds to 50% probability of toxicity (after sigmoid transformation)

Sources: [src/seamless_communication/toxicity/mutox/builder.py:44-69](), [src/seamless_communication/cli/toxicity/mutox/README.md:52-53]()

### Processing Pipelines

MuTox provides two processing pipelines:

#### Speech Pipeline

```mermaid
flowchart LR
    AudioFile["Audio File"] --> AudioProcessing["Audio Processing"]
    AudioProcessing --> SonarEncoder["SONAR Speech Encoder"]
    SonarEncoder --> Embedding["Embedding"]
    Embedding --> MutoxClassifier["MuTox Classifier"]
    MutoxClassifier --> ToxicityScore["Toxicity Score"]
```

The speech pipeline is implemented in `MutoxSpeechClassifierPipeline` which:
1. Loads audio files
2. Processes them through a SONAR speech encoder specific to the input language
3. Feeds the resulting embeddings through the MuTox classifier
4. Outputs a toxicity score for each audio segment

Sources: [src/seamless_communication/cli/toxicity/mutox/mutox_speech.py:96-115]()

#### Text Pipeline

```mermaid
flowchart LR
    TextInput["Text Input"] --> SonarEncoder["SONAR Text Encoder"]
    SonarEncoder --> Embedding["Embedding"]
    Embedding --> MutoxClassifier["MuTox Classifier"]
    MutoxClassifier --> ToxicityScore["Toxicity Score"]
```

The text pipeline:
1. Takes text input in a specified language
2. Processes it through the SONAR text encoder to get embeddings
3. Feeds the embeddings through the MuTox classifier
4. Outputs a toxicity score for each text segment

Sources: [src/seamless_communication/cli/toxicity/mutox/mutox_text.py:66-76](), [src/seamless_communication/cli/toxicity/mutox/mutox_example.ipynb:166-190]()

## Supported Languages

MuTox has been trained and evaluated on the following 21 languages:

| Language     | Code |   | Language   | Code |   | Language   | Code |
|--------------|------|---|------------|------|---|------------|------|
| English      | eng  |   | German     | deu  |   | Russian    | rus  |
| Spanish      | spa  |   | Hindi      | hin  |   | Swahili    | swa  |
| Arabic       | ara  |   | Indonesian | ind  |   | Tagalog    | tgl  |
| Bengali      | ben  |   | Italian    | ita  |   | Thai       | tha  |
| Mandarin     | cmn  |   | Japanese   | jpn  |   | Turkish    | tur  |
| Dutch        | nld  |   | Korean     | kor  |   | Urdu       | urd  |
| French       | fra  |   | Portuguese | por  |   | Vietnamese | vie  |

However, due to the zero-shot capabilities of the SONAR encoders, MuTox can handle toxicity detection for over 100 languages.

Sources: [src/seamless_communication/cli/toxicity/mutox/README.md:21-43]()

## Usage

### Python API

You can use MuTox in your Python code as shown in the following examples:

#### For Speech Input:

```python
from sonar.inference_pipelines.speech import SpeechInferenceParams
from seamless_communication.toxicity.mutox.speech_pipeline import MutoxSpeechClassifierPipeline
import torch

# Set up device
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
dtype = torch.float16 if device.type == "cuda" else torch.float32

# Load model and create pipeline
pipeline_builder = MutoxSpeechClassifierPipeline.load_model_from_name(
    mutox_classifier_name="mutox",
    encoder_name="sonar_speech_encoder_eng",  # Use appropriate language code
    device=device,
)

# Build pipeline
pipeline = pipeline_builder.build_pipeline(SpeechInferenceParams(
    data_file="path/to/data.tsv",  # TSV file with audio paths
    audio_root_dir=None,
    audio_path_index=0,
    target_lang="eng",  # Language code
    batch_size=4,
    device=device
))

# Process data
for batch in pipeline:
    for idx, path in enumerate(batch['audio']['path']):
        score = batch['audio']["data"][idx].item()
        print(f"Audio: {path}, Toxicity score: {score}")
```

#### For Text Input:

```python
from seamless_communication.toxicity.mutox.loader import load_mutox_model
from sonar.inference_pipelines.text import TextToEmbeddingModelPipeline
import torch

# Set up device
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
dtype = torch.float16 if device.type == "cuda" else torch.float32

# Load text encoder and classifier
t2vec_model = TextToEmbeddingModelPipeline(
    encoder="text_sonar_basic_encoder",
    tokenizer="text_sonar_basic_encoder",
    device=device,
)

classifier = load_mutox_model(
    "mutox",
    device=device,
    dtype=dtype,
).eval()

# Process text
with torch.inference_mode():
    text = "Your text here"
    emb = t2vec_model.predict([text], source_lang='eng_Latn')  # Use appropriate language code
    score = classifier(emb.to(device).half())
    print(f"Text: {text}, Toxicity score: {score.item()}")
```

Sources: [src/seamless_communication/cli/toxicity/mutox/mutox_example.ipynb:30-214]()

### Command-line Tools

MuTox provides command-line tools for both speech and text toxicity detection.

#### Speech Toxicity Detection

```bash
python -m seamless_communication.cli.toxicity.mutox.mutox_speech \
    --lang fra \
    --audio_path_index 0 \
    /path/to/audio_manifest.tsv \
    /path/to/output.tsv
```

Key parameters:
- `--lang`: Three-letter language code of the speech (e.g., 'eng', 'fra')
- `--audio_root_dir`: Optional root directory for the audio files
- `--audio_path_index`: Column index in the TSV containing the audio paths
- `--batch_size`: Inference batch size (default: 4)
- `--n_parallel`: Number of parallel data loading processes (default: 4)
- `--device`: Device to run inference on (default: CUDA if available, else CPU)

Sources: [src/seamless_communication/cli/toxicity/mutox/mutox_speech.py:30-140]()

#### Text Toxicity Detection

```bash
python -m seamless_communication.cli.toxicity.mutox.mutox_text \
    fra_Latn \
    /path/to/input.txt \
    /path/to/output.tsv
```

Key parameters:
- First argument: Language code in NLLB format (e.g., 'eng_Latn', 'fra_Latn')
- Second argument: Input file with text (one sentence per line)
- Third argument: Output file for results
- `--batch_size`: Inference batch size (default: 4)
- `--device`: Device to run inference on (default: CUDA if available, else CPU)

Sources: [src/seamless_communication/cli/toxicity/mutox/mutox_text.py:24-98]()

## Interpreting Results

MuTox output scores are logits (unbounded values) that can be interpreted as follows:

| Score Range | Interpretation after sigmoid transformation |
|-------------|-------------------------------------------|
| Score < 0   | Less likely to be toxic (< 50% probability) |
| Score > 0   | More likely to be toxic (> 50% probability) |
| Score = 0   | Exactly 50% probability of being toxic |

The more negative the score, the less toxic the content. The more positive the score, the more toxic the content.

Sources: [src/seamless_communication/cli/toxicity/mutox/README.md:52-53]()

## Dataset Information

The MuTox classifier is trained on the MuTox dataset, which contains:
- 20,000 audio utterances for English and Spanish
- 4,000 audio utterances for each of the other 19 supported languages
- Human annotations for toxicity

The dataset is available for download at: `https://dl.fbaipublicfiles.com/seamless/datasets/mutox.tsv`

Sources: [src/seamless_communication/cli/toxicity/mutox/README.md:3-5](), [src/seamless_communication/cli/toxicity/mutox/README.md:74-89]()

## License Information

The MuTox code and model are licensed under the MIT license. Note that the model depends on SONAR encoders, most of which are under the MIT license, but a few are under the CC-BY-NC license.

Sources: [src/seamless_communication/cli/toxicity/mutox/README.md:13-19]()

---

# Page: Audio to Units Conversion

# Audio to Units Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/seamless_communication/models/vocoder/builder.py](src/seamless_communication/models/vocoder/builder.py)
- [src/seamless_communication/models/vocoder/vocoder.py](src/seamless_communication/models/vocoder/vocoder.py)

</details>



## Purpose and Scope

This document details the process of converting audio signals into discrete units within the Seamless Communication framework. These discrete units serve as an intermediate representation crucial for speech-to-speech translation and other speech synthesis tasks. This page focuses specifically on the technical aspects of audio quantization and unit representation - for information about converting these units back to audio, see [Advanced Features](#4).

## Overview of Audio to Units in Seamless Communication

Audio to units conversion is a fundamental process in Seamless's speech processing pipeline. This process transforms raw waveform data into discrete tokens (units) that can be processed by neural models, enabling various speech tasks including translation while preserving voice characteristics.

```mermaid
graph LR
    A["Raw Audio"] --> B["Feature Extraction"]
    B --> C["Unit Encoder"]
    C --> D["Discrete Units"]
    D --> E["Downstream Tasks"]
    E -->|"Translation"| F["Text/Speech Output"]
    E -->|"Voice Preservation"| F
    
    subgraph "Audio to Units Pipeline"
        A
        B
        C
        D
    end
```

Sources: [src/seamless_communication/models/vocoder/vocoder.py](), [src/seamless_communication/models/vocoder/builder.py]()

## Technical Implementation

The audio-to-units conversion system consists of two main components: a feature extractor that converts raw audio into acoustic features, and a quantization module that discretizes these features into units.

```mermaid
graph TD
    A["Audio Waveform"] --> B["Feature Extractor"]
    B --> C["Mel-filterbank Features"]
    C --> D["Unit Encoder Model"]
    D --> E["Continuous Latent Representations"]
    E --> F["Vector Quantization"]
    F --> G["Discrete Units/Codes"]
    
    subgraph "Feature Extraction"
        B
        C
    end
    
    subgraph "Unit Encoding"
        D
        E
        F
        G
    end
```

Sources: [src/seamless_communication/models/vocoder/vocoder.py](), [src/seamless_communication/models/vocoder/builder.py]()

### Unit Representation

In the Seamless Communication framework, discrete units are represented as integer indices into a codebook. The vocoder configuration shows that the system uses a codebook with 10,000 possible unit values (`num_embeddings: 10000`), with each unit represented in a 1280-dimensional embedding space (`embedding_dim: 1280`).

These discrete units offer several advantages:
- Compression of audio information
- Language-agnostic representation
- Easier manipulation for translation tasks
- More efficient processing compared to raw waveforms

Sources: [src/seamless_communication/models/vocoder/builder.py:45-64]()

## Conversion Pipeline

The complete audio-to-units conversion pipeline involves these key steps:

1. **Preprocessing**: Audio is normalized, denoised, and segmented
2. **Feature Extraction**: Converting audio into acoustic features (typically mel-spectrograms)
3. **Encoding**: Transforming features into continuous representations
4. **Quantization**: Discretizing continuous representations into unit indices
5. **Post-processing**: Applying any necessary filtering or compression

### Unit Configuration

Based on the vocoder configuration, we can infer the unit system configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Number of Embeddings | 10,000 | Size of the unit codebook |
| Embedding Dimension | 1,280 | Dimensionality of each unit's representation |
| Model Input Dimension | 1,792 | Input dimension for the vocoder model |

Sources: [src/seamless_communication/models/vocoder/builder.py:45-64]()

## Integration with Vocoder

After processing (such as translation), these units are converted back to audio using the Vocoder component. The `Vocoder` class accepts discrete units as input and generates corresponding audio output.

```mermaid
graph TD
    A["Discrete Units"] --> B["Vocoder"]
    C["Language Info"] --> B
    D["Speaker Info"] --> B
    B --> E["Code Generator"]
    E --> F["Audio Output"]
    
    subgraph "Vocoder Component"
        B
        E
    end
```

The vocoder takes three primary inputs:
- `units`: The discrete unit sequence (Tensor)
- `lang_list`: Language identifier(s)
- `spkr_list`: Speaker identifier(s)

Sources: [src/seamless_communication/models/vocoder/vocoder.py:15-49]()

## Code Implementation Details

The `Vocoder` class is responsible for transforming discrete units back into audio waveforms. While not directly related to audio-to-units conversion, understanding how the vocoder uses units helps clarify the unit representation.

Key aspects of the implementation:

- The vocoder manages speaker and language information through a mapping (`lang_spkr_idx_map`)
- Units are passed to a `CodeGenerator` model that produces audio
- Language and speaker embeddings add important conditioning information

The input units to the vocoder are processed as follows:

```python
# From vocoder.py's forward method
x = {
    "code": units.view(units.size(0), -1),
    "spkr": torch.tensor([spkr_list], device=units.device).t(),
    "lang": torch.tensor([lang_idx_list], device=units.device).t(),
}
```

This shows how units are combined with language and speaker information before being passed to the code generator.

Sources: [src/seamless_communication/models/vocoder/vocoder.py:25-49]()

## Vocoder Architecture

The vocoder that consumes the discrete units uses a HiFi-GAN architecture adapted for unit-based input (CodeHiFiGAN). Its configuration reveals important details about the unit processing:

```mermaid
flowchart TD
    A["Units"] --> B["Unit Embeddings"]
    C["Language ID"] --> D["Language Embeddings"]
    E["Speaker ID"] --> F["Speaker Embeddings"]
    
    B --> G["Combined Embeddings"]
    D --> G
    F --> G
    
    G --> H["Upsampling Blocks"]
    H --> I["Resblocks"]
    I --> J["Audio Waveform"]
    
    subgraph "CodeGenerator"
        B
        D
        F
        G
        H
        I
    end
```

The CodeGenerator architecture includes:
- Embedding layers for units, languages, and speakers
- Upsampling layers to increase temporal resolution
- Resblocks with dilated convolutions for audio quality

Sources: [src/seamless_communication/models/vocoder/builder.py:97-117]()

## Usage in the Seamless Framework

Audio-to-units conversion is a critical component in several Seamless Communication tasks:

1. **Speech-to-Speech Translation**: Source audio → units → translated units → target audio
2. **Voice Preservation**: Units maintain speaker characteristics across languages
3. **Multilingual Speech Generation**: Units provide a common representation across languages

By converting audio to discrete units, the Seamless Communication framework can effectively operate across languages while preserving important speech characteristics.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [setup.py](setup.py)
- [src/seamless_communication/cli/m4t/finetune/dataset.py](src/seamless_communication/cli/m4t/finetune/dataset.py)

</details>



This page provides essential resources for developers who want to work with, extend, or contribute to the Seamless Communication framework. It covers development environment setup, workflow practices, and the key tools available to developers. For specific implementation details, see the following dedicated pages:

- For fine-tuning models to specific tasks or languages, see [Fine-tuning](#5.1)
- For converting models between formats, see [Model Conversion](#5.2)
- For setting up and running demo applications, see [Demo Applications](#5.3)

## Development Environment Setup

To set up a development environment for working with the Seamless Communication codebase, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/facebookresearch/seamless_communication.git
   cd seamless_communication
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use venv\Scripts\activate
   ```

3. Install the package in development mode with development dependencies:
   ```bash
   pip install -e .
   pip install -r dev_requirements.txt
   ```

The development dependencies include tools for code quality, testing, and additional components:

| Tool | Purpose |
|------|---------|
| `black` | Code formatter |
| `flake8` | Linter for style enforcement |
| `isort` | Import statement organizer |
| `mypy` | Static type checker |
| `pre-commit` | Git hooks for code quality |
| `pytest` | Testing framework |
| `audiocraft` | Audio generation library |

Sources: [setup.py:1-49](), [dev_requirements.txt:1-8]()

## Development Workflow and Architecture

The Seamless Communication codebase is organized into a modular architecture that allows for extension and customization of different components.

```mermaid
graph TD
    subgraph "Development Entry Points"
        CLI["CLI Tools\n(entry_points)"]
        API["Python API"]
    end
    
    subgraph "Core Components"
        Models["Model Implementations"]
        DataPrep["Dataset Preparation"]
        Trainers["Training & Fine-tuning\nLogic"]
        Evaluation["Evaluation & Metrics"]
    end
    
    subgraph "Utility Modules"
        AudioProcessing["Audio Processing"]
        TextProcessing["Text Processing"]
        UnitConversion["Audio-to-Units\nConversion"]
    end
    
    CLI -->|"m4t_finetune"| Trainers
    CLI -->|"m4t_prepare_dataset"| DataPrep
    CLI -->|"m4t_audio_to_units"| UnitConversion
    CLI -->|"m4t_predict/evaluate"| Evaluation
    
    DataPrep --> Models
    Trainers --> Models
    Models --> Evaluation
    
    AudioProcessing --> DataPrep
    TextProcessing --> DataPrep
    UnitConversion --> DataPrep
```

**Diagram: Development Architecture and Workflow in Seamless Communication**

Sources: [setup.py:36-47]()

## Command-Line Tools for Development

The codebase provides several command-line interfaces (CLIs) that serve as entry points for different development tasks:

```mermaid
graph LR
    subgraph "CLI Entry Points"
        FT["m4t_finetune"]
        DP["m4t_prepare_dataset"]
        AU["m4t_audio_to_units"]
        PE["m4t_predict/evaluate"]
        EE["expressivity_evaluate/predict"]
        SE["streaming_evaluate"]
    end
    
    subgraph "Development Tasks"
        T1["Model Fine-tuning"]
        T2["Dataset Preparation"]
        T3["Audio Unit Extraction"]
        T4["Model Evaluation"]
        T5["Expressivity Testing"]
        T6["Streaming Evaluation"]
    end
    
    FT --> T1
    DP --> T2
    AU --> T3
    PE --> T4
    EE --> T5
    SE --> T6
```

**Diagram: CLI Tools and Their Development Tasks**

These command-line tools are defined as entry points in the `setup.py` file and provide the following functionality:

| CLI Tool | Purpose | Entry Point Path |
|----------|---------|------------------|
| `m4t_finetune` | Fine-tune models for specific tasks | `seamless_communication.cli.m4t.finetune.finetune:main` |
| `m4t_prepare_dataset` | Prepare datasets for fine-tuning | `seamless_communication.cli.m4t.finetune.dataset:main` |
| `m4t_audio_to_units` | Convert audio to discrete units | `seamless_communication.cli.m4t.audio_to_units.audio_to_units:main` |
| `m4t_evaluate` | Evaluate model performance | `seamless_communication.cli.m4t.evaluate.evaluate:main` |
| `m4t_predict` | Run inference with models | `seamless_communication.cli.m4t.predict.predict:main` |
| `expressivity_evaluate` | Evaluate expressivity models | `seamless_communication.cli.expressivity.evaluate.evaluate:main` |
| `expressivity_predict` | Run inference with expressivity models | `seamless_communication.cli.expressivity.predict.predict:main` |
| `streaming_evaluate` | Evaluate streaming models | `seamless_communication.cli.streaming.evaluate:main` |

Sources: [setup.py:36-47]()

## Dataset Preparation for Development

A critical part of development is preparing datasets for training and fine-tuning. The `m4t_prepare_dataset` tool helps automate this process.

```mermaid
flowchart TD
    subgraph "Dataset Preparation Workflow"
        Start["Start Preparation"] --> DatasetChoice{"Choose Dataset Source"}
        
        DatasetChoice -->|"FLEURS"| FleursPrepare["Prepare FLEURS Dataset"]
        DatasetChoice -->|"GigaSpeech"| GigaPrepare["Prepare GigaSpeech Dataset"]
        
        FleursPrepare --> InitTokenizer["Initialize Unit\nSpeech Tokenizer"]
        GigaPrepare --> GigaDownload["Download GigaSpeech"]
        
        InitTokenizer --> ExtractUnits["Extract Units from\nTarget Audio"]
        GigaDownload --> CreateManifest2["Create Manifest Files"]
        
        ExtractUnits --> CreateManifest1["Create Manifest Files"]
        
        CreateManifest1 --> End["End: Dataset Ready\nfor Fine-tuning"]
        CreateManifest2 --> End
    end
```

**Diagram: Dataset Preparation Process**

The dataset preparation process involves:

1. **Dataset Source Selection**: Currently supports FLEURS and GigaSpeech datasets
2. **Language Mapping**: Maps between M4T language codes and dataset-specific language codes
3. **Unit Extraction**: Uses `UnitExtractor` to convert audio to discrete units
4. **Manifest Creation**: Produces manifest files that the fine-tuning process can consume

Example command for preparing a FLEURS dataset:

```bash
m4t_prepare_dataset \
    --name google/fleurs \
    --source_lang eng \
    --target_lang fra \
    --split train \
    --save_dir /path/to/save/directory
```

The dataset preparation code supports multiple source datasets:

| Dataset | Description | Requirements |
|---------|-------------|--------------|
| `google/fleurs` | Multilingual speech dataset | None |
| `speechcolab/gigaspeech` | Large English speech dataset | HuggingFace token |

Sources: [src/seamless_communication/cli/m4t/finetune/dataset.py:33-245]()

## Model Customization and Extension

When developing extensions to the Seamless Communication models, you'll typically work with the following components:

```mermaid
flowchart TD
    subgraph "Model Customization Components"
        Tokenizers["Speech/Text\nTokenizers"] --> Encoders["Speech/Text\nEncoders"]
        Encoders --> Decoders["Text/Unit\nDecoders"]
        Decoders --> Vocoders["Vocoders"]
        
        subgraph "Fine-tuning Components"
            FTDataset["Dataset\nPreparation"]
            FTTrainer["UnitY\nFine-tuning"]
            FTConfig["Fine-tuning\nConfiguration"]
        end
        
        FTDataset --> FTTrainer
        FTConfig --> FTTrainer
        
        Tokenizers -.-> FTDataset
        Encoders -.-> FTTrainer
        Decoders -.-> FTTrainer
    end
```

**Diagram: Model Customization Components**

The model customization process typically involves:

1. **Preparing custom datasets**: Using the dataset preparation tools to create compatible data formats
2. **Defining model configurations**: Specifying architecture modifications or hyperparameters
3. **Fine-tuning**: Using the `m4t_finetune` tool to train models on custom data
4. **Evaluation**: Testing the performance of customized models

The primary tools for these tasks are:

- `UnitSpeechTokenizer`: For converting speech to discrete units
- Dataset builder classes: For preparing training data
- Fine-tuning scripts: For modifying model weights

Sources: [src/seamless_communication/cli/m4t/finetune/dataset.py:105-117]()

## Development Best Practices

When developing with the Seamless Communication codebase, consider the following best practices:

1. **Use the pre-commit hooks**: Install the pre-commit hooks to ensure code quality
   ```bash
   pre-commit install
   ```

2. **Test changes thoroughly**: Use the provided evaluation tools to test any model changes

3. **Follow the existing code structure**: Maintain consistency with the existing architecture

4. **Document your changes**: Add appropriate documentation for new features or changes

5. **Contribute back**: Consider contributing improvements back to the main repository

Sources: [dev_requirements.txt:1-8]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/seamless_communication/cli/m4t/evaluate/evaluate.py](src/seamless_communication/cli/m4t/evaluate/evaluate.py)
- [src/seamless_communication/cli/m4t/finetune/README.md](src/seamless_communication/cli/m4t/finetune/README.md)
- [src/seamless_communication/cli/m4t/finetune/dataloader.py](src/seamless_communication/cli/m4t/finetune/dataloader.py)
- [src/seamless_communication/cli/m4t/finetune/finetune.py](src/seamless_communication/cli/m4t/finetune/finetune.py)
- [src/seamless_communication/cli/m4t/finetune/trainer.py](src/seamless_communication/cli/m4t/finetune/trainer.py)
- [src/seamless_communication/datasets/huggingface.py](src/seamless_communication/datasets/huggingface.py)

</details>



This document provides a comprehensive guide for fine-tuning Seamless Communication models. Fine-tuning allows you to adapt pre-trained models to specific languages, domains, or tasks, potentially improving performance for your specific use case. This page focuses on the fine-tuning process for the SeamlessM4T models.

For information about model conversion and deployment, see [Model Conversion](#5.2).

## Overview of Fine-tuning Support

Seamless Communication provides a flexible framework for fine-tuning pre-trained multilingual models on custom datasets. The framework supports three primary fine-tuning modes:

1. **Speech-to-Text (S2T)**: Fine-tune only the speech encoder and text decoder components
2. **Text-to-Speech (T2S)**: Fine-tune only the text-to-unit (T2U) components
3. **Speech-to-Speech (S2S)**: Fine-tune both the S2T and T2U components together

```mermaid
flowchart TD
    subgraph "Fine-tuning Modes"
        S2T["SPEECH_TO_TEXT Mode"]
        T2S["TEXT_TO_SPEECH Mode"]
        S2S["SPEECH_TO_SPEECH Mode"]
    end
    
    subgraph "Model Components"
        speech_enc["Speech Encoder"]
        text_dec["Text Decoder"]
        t2u["Text-to-Unit Model"]
        vocoder["Vocoder (never fine-tuned)"]
    end
    
    S2T ==> |"Fine-tunes"| speech_enc
    S2T ==> |"Fine-tunes"| text_dec
    
    T2S ==> |"Fine-tunes"| t2u
    
    S2S ==> |"Fine-tunes"| speech_enc
    S2S ==> |"Fine-tunes"| text_dec
    S2S ==> |"Fine-tunes"| t2u
    
    speech_enc --> text_dec --> t2u --> vocoder
```

Sources: [src/seamless_communication/cli/m4t/finetune/trainer.py:36-40](), [src/seamless_communication/cli/m4t/finetune/finetune.py:116-124]()

## Fine-tuning Architecture

The fine-tuning system consists of several key components that work together to enable efficient adaptation of the models:

```mermaid
flowchart TD
    subgraph "Fine-tuning System Architecture"
        subgraph "Data Pipeline"
            manifest["Manifest JSON File"]
            dataset_builder["Speech2SpeechFleursDatasetBuilder"]
            dataloader["UnitYDataLoader"]
        end
        
        subgraph "Training Components"
            finetune_params["FinetuneParams"]
            unified_model["UnitYModel"]
            wrapper["UnitYFinetuneWrapper"]
            loss_calc["CalcLoss"]
            trainer["UnitYFinetune"]
        end
        
        subgraph "Optimization"
            optimizer["AdamW Optimizer"]
            scheduler["MyleLR Scheduler"]
            scaler["Gradient Scaler"]
        end
        
        manifest --> dataset_builder
        dataset_builder --> dataloader
        
        finetune_params --> trainer
        unified_model --> wrapper
        wrapper --> trainer
        dataloader --> trainer
        loss_calc --> trainer
        
        trainer -.-> optimizer
        trainer -.-> scheduler
        trainer -.-> scaler
        
        trainer --> saved_model["Fine-tuned Model"]
    end
```

Sources: [src/seamless_communication/cli/m4t/finetune/trainer.py:88-440](), [src/seamless_communication/cli/m4t/finetune/finetune.py:142-217](), [src/seamless_communication/cli/m4t/finetune/dataloader.py:94-302]()

## Data Preparation

Fine-tuning requires a multimodal parallel corpus. Each training sample contains four parts:
1. Source language audio
2. Source language text
3. Target language audio
4. Target language text

### Dataset Format

The dataset is stored as a manifest file in JSON format, where each line represents a single training example with the following structure:

```json
{
  "source": {
    "lang": "eng",
    "text": "Hello, how are you?",
    "audio_local_path": "/path/to/source_audio.wav",
    "waveform": null,
    "sampling_rate": 16000,
    "units": null
  },
  "target": {
    "lang": "fra",
    "text": "Bonjour, comment allez-vous?",
    "audio_local_path": "/path/to/target_audio.wav",
    "waveform": null,
    "sampling_rate": 16000,
    "units": [100, 42, 567, 231, ...]
  }
}
```

The `units` field in the target entry contains the discrete unit tokens extracted from the target audio, which are used for training the text-to-unit (T2U) model.

### Preparing a Dataset

Seamless Communication provides a utility script (`m4t_prepare_dataset`) to prepare datasets from common sources like FLEURS:

```bash
m4t_prepare_dataset \
  --name google/fleurs \
  --source_lang eng \
  --target_lang kor \
  --split train \
  --save_dir ~/m4t_dataset
```

This will download the specified dataset from HuggingFace, process it, and create a manifest file at `~/m4t_dataset/train_manifest.json`.

Sources: [src/seamless_communication/cli/m4t/finetune/README.md:6-51](), [src/seamless_communication/datasets/huggingface.py:28-244]()

## Data Loading Pipeline

The data loading pipeline handles the processing of datasets for training:

```mermaid
flowchart TD
    manifest["JSON Manifest File"] --> dataset["Dataset Object"]
    dataset --> dataloader["UnitYDataLoader"]
    dataloader --> batch_filter["Filter Long Audios/NaN"]
    batch_filter --> process_speech{"Process Inputs"}
    process_speech --> |"Source Audio"| fbank["Extract Filterbank Features"]
    process_speech --> |"Target Text"| text_tokens["Tokenize Target Text"]
    process_speech --> |"Target Audio"| units["Encode Target Audio to Units"]
    
    fbank --> collate["Collate Batch"]
    text_tokens --> collate
    units --> collate
    
    collate --> training_batch["MultimodalSeqsBatch"]
```

The `UnitYDataLoader` class handles:
1. Reading the manifest file
2. Filtering out samples with overly long audio
3. Converting audio to filterbank features
4. Tokenizing text for both source and target
5. Loading or encoding discrete units for target audio
6. Batching and padding the data

Sources: [src/seamless_communication/cli/m4t/finetune/dataloader.py:94-302]()

## Fine-tuning Process

### Command-line Interface

Fine-tuning is launched via the `m4t_finetune` command, which supports distributed training using `torchrun`. Key command-line arguments include:

| Argument | Description |
|----------|-------------|
| `--train_dataset` | Path to manifest with training samples |
| `--eval_dataset` | Path to manifest with evaluation samples |
| `--model_name` | Base model name (e.g. `seamlessM4T_medium`, `seamlessM4T_large`) |
| `--save_model_to` | Path to save the best fine-tuned model |
| `--mode` | Fine-tuning mode (SPEECH_TO_TEXT, TEXT_TO_SPEECH, SPEECH_TO_SPEECH) |
| `--batch_size` | Batch size for training and evaluation |
| `--learning_rate` | Fine-tuning learning rate |
| `--warmup_steps` | Number of steps with linearly increasing learning rate |
| `--max_epochs` | Maximum number of training epochs |
| `--patience` | Early termination after N evaluations without improvement |
| `--freeze_layers` | List of modules to freeze during training |

Sources: [src/seamless_communication/cli/m4t/finetune/finetune.py:29-139](), [src/seamless_communication/cli/m4t/finetune/README.md:54-95]()

### Configuration Parameters

Fine-tuning is configured through the `FinetuneParams` dataclass, which includes parameters for:

```python
@dataclass
class FinetuneParams:
    model_name: str          # Model name being fine-tuned
    save_model_path: Path    # Path to save fine-tuned model
    finetune_mode: FinetuneMode # Mode (S2T, T2S, S2S)
    float_dtype: torch.dtype # Floating-point precision
    max_epochs: int          # Maximum training epochs
    label_smoothing: float   # Label smoothing coefficient
    warmup_steps: int        # Steps with linearly increasing LR
    learning_rate: float     # Optimizer learning rate
    train_batch_size: int    # Batch size during training
    eval_batch_size: int     # Batch size during evaluation
    # ... and more parameters
```

Sources: [src/seamless_communication/cli/m4t/finetune/trainer.py:42-86]()

### Training Flow

The training process follows these steps:

```mermaid
flowchart TD
    init["Initialize Model & Data"]
    train["Train Loop Begin"] 
    batch["Process Batch"]
    forward["Forward Pass"]
    loss["Calculate Loss"]
    backward["Backward Pass"]
    optimize["Optimizer Step"]
    log["Log Metrics"]
    eval_check{"Time to\nEvaluate?"}
    evaluate["Evaluate on Dev Set"]
    best_check{"Best\nPerformance?"}
    save["Save Model"]
    patience_check{"Out of\nPatience?"}
    epoch_check{"Max Epochs\nReached?"}
    end["End Training"]
    
    init --> train
    train --> batch
    batch --> forward
    forward --> loss
    loss --> backward
    backward --> optimize
    optimize --> log
    log --> eval_check
    
    eval_check -->|"No"| batch
    eval_check -->|"Yes"| evaluate
    evaluate --> best_check
    
    best_check -->|"Yes"| save
    best_check -->|"No"| patience_check
    
    save --> batch
    
    patience_check -->|"Yes"| end
    patience_check -->|"No"| batch
    
    batch --> epoch_check
    epoch_check -->|"Yes"| end
    epoch_check -->|"No"| batch
```

The `UnitYFinetune` class manages the training loop, which includes:
1. Forward pass through the model
2. Loss calculation
3. Backward pass and gradient updates
4. Periodic evaluation on the validation set
5. Saving the best model checkpoint
6. Early stopping when no improvement is observed

Sources: [src/seamless_communication/cli/m4t/finetune/trainer.py:245-437]()

## Model Architecture and Fine-tuning

The UnitY model architecture consists of several components that can be selectively fine-tuned:

```mermaid
flowchart LR
    subgraph "UnitY Model Components"
        direction TB
        speech_enc_front["speech_encoder_frontend"]
        speech_enc["speech_encoder"]
        text_dec_front["text_decoder_frontend"]
        text_dec["text_decoder"]
        final_proj["final_proj"]
        t2u_model["t2u_model (UnitYT2UModel)"]
    end
    
    speech_input["Speech Input"] --> speech_enc_front
    speech_enc_front --> speech_enc
    speech_enc --> text_dec_front
    text_dec_front --> text_dec
    text_dec --> final_proj
    final_proj --> text_output["Text Output"]
    text_dec --> t2u_model
    t2u_model --> units_output["Discrete Units"]
    
    subgraph "Fine-tuning Wrapper"
        wrapper["UnitYFinetuneWrapper"]
        freeze_s2t["freeze_s2t flag"]
        freeze_t2u["freeze_t2u flag"]
    end
    
    wrapper -.-> speech_enc
    wrapper -.-> text_dec
    wrapper -.-> t2u_model
    
    freeze_s2t -.-> speech_enc
    freeze_s2t -.-> text_dec
    freeze_t2u -.-> t2u_model
```

The `UnitYFinetuneWrapper` class wraps the model and manages which components are trainable based on the selected fine-tuning mode:

| Mode | Component | Status |
|------|-----------|--------|
| SPEECH_TO_TEXT | Speech encoder & Text decoder | Trainable |
| SPEECH_TO_TEXT | T2U model | Frozen |
| TEXT_TO_SPEECH | Speech encoder & Text decoder | Frozen |
| TEXT_TO_SPEECH | T2U model | Trainable |
| SPEECH_TO_SPEECH | All components | Trainable |

Sources: [src/seamless_communication/cli/m4t/finetune/trainer.py:88-152](), [src/seamless_communication/cli/m4t/finetune/finetune.py:169-176]()

## Advanced Configuration

### Selective Layer Freezing

Beyond the high-level fine-tuning modes, you can selectively freeze specific components using the `--freeze_layers` argument:

```bash
m4t_finetune \
  --mode SPEECH_TO_TEXT \
  --freeze_layers model.speech_encoder.encoder_layers.0 model.speech_encoder.encoder_layers.1 \
  # ... other arguments
```

This allows for more granular control over which parts of the model are updated during fine-tuning.

Sources: [src/seamless_communication/cli/m4t/finetune/trainer.py:315-321](), [src/seamless_communication/cli/m4t/finetune/finetune.py:126-132]()

### Distributed Training

The fine-tuning system supports distributed training using PyTorch's distributed data parallel (DDP):

```bash
torchrun \
   --rdzv-backend=c10d \
   --rdzv-endpoint=localhost:0 \
   --nnodes=1 \
   --nproc-per-node=8 \
   m4t_finetune \
   # ... arguments
```

This allows scaling the training across multiple GPUs and even multiple nodes for faster training.

Sources: [src/seamless_communication/cli/m4t/finetune/README.md:97-116](), [src/seamless_communication/cli/m4t/finetune/trainer.py:306-313]()

## Evaluation

After fine-tuning, you can evaluate your model using the `m4t_evaluate` utility:

```bash
m4t_evaluate \
  --data_file /path/to/evaluation_data.json \
  --task S2ST \
  --model_name seamlessM4T_v2_large \
  --load_checkpoint /path/to/finetuned_model.pt \
  --tgt_lang kor \
  --output_path ./eval_results
```

The evaluation process:
1. Loads your fine-tuned model
2. Processes the evaluation dataset
3. Generates predictions (text or speech)
4. Computes quality metrics such as BLEU score or ASR-BLEU

Sources: [src/seamless_communication/cli/m4t/evaluate/evaluate.py:385-516]()

## Example Workflow

Here's a complete example workflow for fine-tuning SeamlessM4T from English to Korean:

1. **Prepare dataset**:
   ```bash
   export DATASET_DIR=~/m4t_dataset
   mkdir -p $DATASET_DIR
   
   m4t_prepare_dataset \
     --name google/fleurs \
     --source_lang eng \
     --target_lang kor \
     --split train \
     --save_dir $DATASET_DIR
   
   m4t_prepare_dataset \
     --name google/fleurs \
     --source_lang eng \
     --target_lang kor \
     --split validation \
     --save_dir $DATASET_DIR
   ```

2. **Fine-tune model**:
   ```bash
   torchrun \
     --rdzv-backend=c10d \
     --rdzv-endpoint=localhost:0 \
     --nnodes=1 \
     --nproc-per-node=8 \
     m4t_finetune \
     --mode SPEECH_TO_TEXT \
     --train_dataset $DATASET_DIR/train_manifest.json \
     --eval_dataset $DATASET_DIR/validation_manifest.json \
     --learning_rate 1e-6 \
     --warmup_steps 100 \
     --max_epochs 10 \
     --patience 5 \
     --model_name seamlessM4T_v2_large \
     --save_model_to $DATASET_DIR/checkpoint.pt
   ```

3. **Evaluate model**:
   ```bash
   m4t_evaluate \
     --data_file $DATASET_DIR/validation_manifest.json \
     --task S2TT \
     --model_name seamlessM4T_v2_large \
     --load_checkpoint $DATASET_DIR/checkpoint.pt \
     --tgt_lang kor \
     --output_path ./eval_results
   ```

Sources: [src/seamless_communication/cli/m4t/finetune/README.md:31-146]()

## Limitations and Considerations

- The current fine-tuning implementation does not support fine-tuning the text encoder component
- For speech-to-speech fine-tuning, the vocoder is not fine-tuned
- Fine-tuning works best with datasets that are reasonably aligned with the pre-training data in terms of audio quality, language style, and domain
- Long audio samples are automatically filtered out for stability (configurable via `max_audio_length_sec` parameter)
- Fine-tuning may require adjusting learning rates and other hyperparameters based on dataset size and complexity

Sources: [src/seamless_communication/cli/m4t/finetune/README.md:90-94](), [src/seamless_communication/cli/m4t/finetune/dataloader.py:195-204]()

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/Makefile](ggml/Makefile)
- [ggml/examples/unity/fairseq2.h](ggml/examples/unity/fairseq2.h)
- [ggml/examples/unity/model_loader.h](ggml/examples/unity/model_loader.h)
- [ggml/ggml.py](ggml/ggml.py)
- [ggml/ggml_convert.py](ggml/ggml_convert.py)
- [ggml/src/ggml.c](ggml/src/ggml.c)

</details>



This document details the process of converting Seamless Communication models from their PyTorch format to GGML format for efficient inference. GGML is a tensor library designed for machine learning that enables high-performance CPU inference with low memory requirements. For information about running models after conversion, see [Usage Guides](#3) and [GGML Integration](#3.3).

## Overview

Model conversion is a critical step to deploy Seamless models efficiently on various hardware targets. The conversion process transforms PyTorch models into a binary format optimized for inference, with options for precision reduction and memory optimization.

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["Model Conversion"]
    B --> C["GGML Model"]
    
    subgraph "Input Formats"
        A1["SeamlessM4T/Unity Models"]
        A2["NLLB Models"]
        A3["Bilingual Models"]
    end

    subgraph "Conversion Process"
        B1["Extract State Dictionary"]
        B2["Process Hyperparameters"]
        B3["Handle Vocabulary"]
        B4["Convert Tensors"]
        B5["Pack into GGML Format"]
    end

    subgraph "Output Format"
        C1["GGML Binary File"]
        C2["FP16/FP32 Tensors"]
        C3["Model Metadata"]
    end

    A1 --> A
    A2 --> A
    A3 --> A
    
    B --> B1 --> B2 --> B3 --> B4 --> B5
    
    C --> C1
    C1 --> C2
    C1 --> C3
```

Sources: [ggml_convert.py:279-350](), [ggml/ggml_convert.py:414-431]()

## Supported Model Types

The conversion utility supports several model architectures:

1. **SeamlessM4T/Unity Models** - The primary models in the Seamless Communication family
2. **NLLB Models** - No Language Left Behind translation models
3. **Bilingual Models** - Encoder-decoder models for specific language pairs

The conversion system detects the model type automatically or allows explicit specification.

```mermaid
classDiagram
    class ModelType {
        +AUTO = "auto"
        +UNITY = "unity"
        +NLLB = "nllb" 
        +MT = "bitext"
        +MTS = "bitext_scripted"
    }
    
    class ConversionSystem {
        +convert_model()
        +convert_unity_model()
        +convert_nllb_model()
        +convert_bitext_model()
        +write_ggml_file()
    }
    
    ConversionSystem --> ModelType : uses
```

Sources: [ggml_convert.py:34-45](). [ggml_convert.py:200-233]()

## Conversion Process

The conversion process involves several steps to transform models from PyTorch to GGML format.

```mermaid
flowchart TD
    A["Original Model"] --> B["Model Loading"]
    B --> C["State Dictionary Extraction"]
    C --> D["Parameter Processing"]
    D --> E["Tensor Type Conversion"]
    E --> F["GGML File Writing"]
    
    subgraph "Model Loading"
        B1["Load Model Config"]
        B2["Load Model Weights"]
        B3["Load Tokenizer"]
    end
    
    subgraph "Tensor Processing"
        D1["Fix Special Layers"]
        D2["Extract Layer Config"]
        D3["Convert State Dict Keys"]
    end
    
    subgraph "File Writing"
        F1["Write GGML Header"]
        F2["Write Hyperparameters"]
        F3["Write Vocabulary"]
        F4["Write Tensor Data"]
    end
    
    B --> B1 --> B2 --> B3
    D --> D1 --> D2 --> D3
    F --> F1 --> F2 --> F3 --> F4
```

Sources: [ggml_convert.py:279-350](). [ggml_convert.py:414-431](), [ggml_convert.py:444-531]()

### Model Loading

Each model type has a specific loading function that handles its particular architecture:

- `convert_unity_model` - Loads SeamlessM4T/Unity models
- `convert_nllb_model` - Loads NLLB models
- `convert_bitext_model` - Loads bilingual encoder-decoder models

These functions extract model hyperparameters, state dictionaries, and vocabularies.

Sources: [ggml_convert.py:200-233]()

### Parameter Processing

Several processing steps prepare the model for GGML format:

1. **Layer Filtering** - Optional filtering of specific layers
2. **Model Fixup** - Special handling for certain layer types:
   - Embedding scaling factors are baked into weights
   - Sinusoidal position encoders are explicitly saved
   - Layer normalization parameters are adjusted

3. **Layer Configuration Extraction** - Model hyperparameters and layer-specific configurations are extracted

Sources: [ggml_convert.py:353-403](), [ggml_convert.py:630-666]()

### GGML File Writing

The final step is writing the processed model to a GGML binary file:

1. **Header Writing** - GGML magic bytes and format identifier
2. **Hyperparameters** - Model and layer configurations
3. **Vocabulary** - Tokenizer vocabulary and scores
4. **Tensor Data** - Model weights in the specified precision

Sources: [ggml_convert.py:414-431](), [ggml_convert.py:434-443](), [ggml_convert.py:462-483](), [ggml_convert.py:484-531]()

## File Format Structure

The GGML file format has a specific structure to efficiently store model data:

```mermaid
classDiagram
    class GGMLFile {
        +Header
        +Hyperparameters
        +LayerConfig
        +Vocabulary
        +StateDictionary
        +TargetVocabulary(optional)
    }
    
    class Header {
        +MagicBytes "ggml"
    }
    
    class Hyperparameters {
        +Count
        +Key-ValuePairs
    }
    
    class Vocabulary {
        +Count
        +Words
        +Lengths
        +Scores
    }
    
    class StateDictionary {
        +Count
        +TotalSize
        +TensorEntries
    }
    
    class TensorEntry {
        +Name
        +Dimensions
        +Type
        +Data
    }
    
    GGMLFile --> Header
    GGMLFile --> Hyperparameters
    GGMLFile --> Vocabulary
    GGMLFile --> StateDictionary
    StateDictionary --> TensorEntry
```

Sources: [ggml_convert.py:414-431](), [ggml_convert.py:434-443](), [ggml_convert.py:462-483](), [ggml_convert.py:484-531](), [ggml_convert.py:533-546](), [ggml_convert.py:546-577]()

## Command-Line Usage

The `ggml_convert.py` script provides a command-line interface for model conversion:

```
python ggml_convert.py model_name [options]
```

Key options include:

- `--out`: Output path for the GGML model
- `--model-type`: Explicitly specify model type (unity, nllb, bitext)
- `--layers`: Filter patterns to include only specific layers
- `--hparams`: Override specific hyperparameters
- `--fp16`: Save tensors in FP16 precision instead of FP32

Sources: [ggml_convert.py:759-762]()

## Tensor Conversion Process

A critical part of the conversion is transforming PyTorch tensors to GGML format:

```mermaid
flowchart TD
    A["PyTorch Tensor"] --> B["Tensor Preprocessing"]
    B --> C["Data Type Conversion"]
    C --> D["GGML Format Writing"]
    
    subgraph "Preprocessing"
        B1["Handle Special Layers"]
        B2["Transpose if needed"]
        B3["Reshape if needed"]
    end
    
    subgraph "Type Conversion"
        C1["FP32 to FP16 (optional)"]
        C2["INT64 to INT32 (if needed)"]
    end
    
    subgraph "Format Writing"
        D1["Write Dimensions"]
        D2["Write Data Type"]
        D3["Write Shape"]
        D4["Write Raw Data"]
    end
    
    B --> B1 --> B2 --> B3
    C --> C1 --> C2
    D --> D1 --> D2 --> D3 --> D4
```

Sources: [ggml_convert.py:546-577](), [ggml_convert.py:578-588]()

## Integration with Runtime

After conversion, models can be loaded by the GGML runtime in C++. The interface between the converted model and the runtime is handled by files like `model_loader.h` which provides functions to load the saved GGML format.

```mermaid
flowchart LR
    A["GGML Model File"] --> B["model_loader"]
    B --> C["fairseq2_model"]
    C --> D["GGML Runtime"]
    D --> E["Inference"]
    
    subgraph "C++ Runtime"
        B
        C
        D
    end
    
    subgraph "Model Loading"
        B1["load_fairseq2_ggml_file()"]
        B2["load_model_weights()"]
        B3["load_hparams()"]
        B4["load_vocab()"]
    end
    
    B --> B1 --> B2
    B --> B3
    B --> B4
```

Sources: [ggml/examples/unity/model_loader.h:18-36]()

## Python-C++ Interoperability

The system provides tools for interoperability between Python tensors and GGML tensors for testing and validation:

- `to_numpy()`: Convert GGML tensors to NumPy arrays
- `from_numpy()`: Convert NumPy arrays to GGML tensors
- `from_file()`: Load tensors directly from files

Sources: [ggml/ggml.py:92-235]()

## Example Workflow

Here's a typical workflow for converting and using a SeamlessM4T model:

1. Start with a pretrained SeamlessM4T model in PyTorch format
2. Run the conversion script to produce a GGML model file
3. Load the GGML model file with the C++ runtime
4. Perform inference using the optimized model

```mermaid
flowchart LR
    A["SeamlessM4T<br>PyTorch Model"] --> B["ggml_convert.py"]
    B --> C["model.ggml"]
    C --> D["C++ Runtime"]
    D --> E["Inference"]
    
    subgraph "Python"
        A
        B
    end
    
    subgraph "C++"
        D
        E
    end
```

Sources: [ggml_convert.py:279-350](), [ggml/examples/unity/model_loader.h:35]()

## Precision Control

The conversion process allows controlling the precision of the output model:

- **FP32**: Default precision, maintains full accuracy
- **FP16**: Reduced precision, halves model size with minimal quality loss

When `fp16=True` is specified, all FP32 tensors in the model are converted to FP16 format during the conversion process.

Sources: [ggml_convert.py:504-516](), [ggml_convert.py:578-588]()

## Conclusion

The model conversion system provides a robust pipeline for transforming Seamless Communication models from PyTorch to GGML format. This enables efficient deployment on a variety of hardware targets, with options for precision control and memory optimization. The resulting GGML models can be used with the C++ runtime for high-performance inference.

---

# Page: Demo Applications

# Demo Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/.gitignore](demo/.gitignore)

</details>



## Purpose and Scope

This document covers the demo applications available in the Seamless Communication repository, explaining how to set them up and run them. These demos provide practical examples of using the Seamless family of models for various translation tasks. For information about using the models programmatically, see [Python API](#3.2) and for command-line usage, see [CLI Tools](#3.1).

## Overview of Demo Applications

The Seamless Communication framework provides several demo applications to showcase the capabilities of its various models. These demos serve as practical examples of how to implement and deploy speech and text translation systems.

```mermaid
graph TD
    subgraph "Demo Applications"
        WebUI["Web Interface Demos"]
        StreamingDemo["Real-time Streaming Demos"]
        ExpressiveDemo["Expressive Translation Demos"]
        M4TDemo["M4T Translation Demos"]
    end
    
    WebUI --> |"Uses"| BackendAPI["Demo Backend API"]
    StreamingDemo --> |"Uses"| BackendAPI
    ExpressiveDemo --> |"Uses"| BackendAPI
    M4TDemo --> |"Uses"| BackendAPI
    
    BackendAPI --> |"Interfaces with"| Models["Seamless Models"]
    
    subgraph "Models"
        M4T["SeamlessM4T"]
        Expressive["SeamlessExpressive"]
        Streaming["SeamlessStreaming"]
    end
    
    M4TDemo --> |"Demonstrates"| M4T
    ExpressiveDemo --> |"Demonstrates"| Expressive
    StreamingDemo --> |"Demonstrates"| Streaming
```

## Setting Up Demo Environment

Before running the demos, you need to set up your environment with the necessary dependencies and models.

### Prerequisites

- Python 3.8 or higher
- PyTorch 2.0.0 or higher
- CUDA-compatible GPU (recommended for optimal performance)
- Microphone (for speech input demos)
- Speakers (for speech output demos)

### Installation Steps

1. Clone the repository and navigate to the project root
2. Install the required dependencies
3. Download the model weights
4. Prepare the demo assets directory

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Model Weights"]
    C --> D["Prepare Demo Assets"]
    D --> E["Run Demo Application"]
    
    subgraph "Installation Process"
        A
        B
        C
        D
    end
    
    subgraph "Asset Preparation"
        D1["Create assets directory"]
        D2["Download sample audio files (optional)"]
        D3["Configure environment variables"]
    end
    
    D --> D1
    D1 --> D2
    D2 --> D3
```

## Web Interface Demo

The Web Interface Demo provides a user-friendly browser-based interface for interacting with the Seamless models.

### Features

- Upload audio files for translation
- Record speech directly through the browser
- Text input for text-to-text and text-to-speech translation
- Language selection for source and target languages
- Real-time translation display
- Audio playback of translated speech

### Running the Web Demo

1. Navigate to the demo directory
2. Start the web server
3. Access the interface through your browser

## Real-time Streaming Demo

The Streaming Demo showcases real-time translation capabilities using SeamlessStreaming.

### Features

- Low-latency speech-to-speech translation
- Continuous speech input processing
- Progressive output generation
- Visualization of translation process

### Running the Streaming Demo

1. Start the streaming server
2. Connect through the client application
3. Begin speaking to see real-time translation

## Expressive Translation Demo

This demo highlights SeamlessExpressive's ability to preserve prosody and speaking style when translating speech.

### Features

- Preservation of tone, emotion, and speaking style
- Side-by-side comparison with standard translation
- Voice characteristic maintenance across languages
- Speaker adaptation options

### Running the Expressive Demo

1. Launch the expressive demo application
2. Select or record an expressive speech sample
3. Choose the target language
4. Compare the expressively translated output with standard translation

## M4T Translation Demo

The M4T Demo provides examples of SeamlessM4T's multilingual and multitask capabilities.

### Features

- Support for 100+ languages
- Demonstration of all five translation tasks
- Batch processing for multiple files
- Quality and performance metrics display

### Running the M4T Demo

1. Start the M4T demo application
2. Select the task type (S2ST, S2TT, T2ST, T2TT, or ASR)
3. Choose source and target languages
4. Input text or audio
5. View and save translation results

## Customizing the Demos

The demo applications can be customized to fit specific requirements or to showcase particular features.

### Common Customizations

- Adding support for additional languages
- Integrating with different audio inputs/outputs
- Modifying the user interface
- Creating specialized workflows for specific use cases

## Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Demo fails to start | Missing dependencies | Check the installation requirements and reinstall |
| Slow translation | Resource limitations | Use a machine with more memory/GPU resources |
| Audio quality issues | Microphone setup | Check audio settings and input device |
| Model not loading | Missing model weights | Ensure models are correctly downloaded |
| Language not available | Limited language support in model | Check supported languages for the specific model |

## Demo Architecture

The demo applications follow a general architecture pattern that integrates the Seamless models with user interface components.

```mermaid
graph TD
    subgraph "Demo Architecture"
        UI["User Interface Layer"]
        API["API Layer"]
        Models["Model Layer"]
        IO["I/O Processing Layer"]
    end
    
    User["User"] --> |"Interacts with"| UI
    UI --> |"Requests"| API
    API --> |"Calls"| Models
    Models --> |"Processes"| IO
    IO --> |"Returns results to"| API
    API --> |"Updates"| UI
    UI --> |"Displays to"| User
    
    subgraph "I/O Processing Components"
        AudioIn["Audio Input Processing"]
        AudioOut["Audio Output Processing"]
        TextIn["Text Input Processing"]
        TextOut["Text Output Processing"]
    end
    
    IO --> AudioIn
    IO --> AudioOut
    IO --> TextIn
    IO --> TextOut
```

## Demo Directory Structure

The demos are organized in a logical directory structure to separate different types of demonstrations and their components.

```
demo/
├── assets/            # Demo assets directory (audio samples, etc.)
├── web/               # Web interface demo
│   ├── client/        # Frontend code
│   └── server/        # Backend server
├── streaming/         # Real-time streaming demo
├── expressive/        # Expressive translation demo
└── m4t/               # M4T translation demo
```