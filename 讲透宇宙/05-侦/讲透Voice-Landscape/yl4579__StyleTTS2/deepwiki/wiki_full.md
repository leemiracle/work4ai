# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to StyleTTS 2, a cutting-edge text-to-speech (TTS) synthesis system that achieves human-level speech quality through style diffusion models and adversarial training with large speech language models (SLMs). This overview covers the system's architecture, key components, and capabilities, serving as an entry point to understand the entire system.

For detailed information about installation procedures, see [Installation and Setup](#2). For in-depth technical details about the architecture, see [System Architecture](#3).

Sources: [README.md:1-11]()

## Introduction to StyleTTS 2

StyleTTS 2 is a text-to-speech synthesis system designed to generate natural-sounding speech from text input. It represents an advancement over previous TTS systems by introducing two key innovations:

1. **Style Diffusion Models**: Models speech styles as latent random variables through diffusion models, generating appropriate speech styles for input text without requiring reference speech.

2. **Adversarial Training with SLMs**: Uses large pre-trained speech language models as discriminators with differentiable duration modeling for end-to-end training, significantly improving speech naturalness.

The system has achieved remarkable results, surpassing human recordings on the single-speaker LJSpeech dataset and matching human performance on the multi-speaker VCTK dataset as judged by native English speakers. When trained on the LibriTTS dataset, StyleTTS 2 outperforms previous publicly available models for zero-shot speaker adaptation.

Sources: [README.md:3-9]()

## High-Level System Architecture

The following diagram illustrates the high-level architecture of StyleTTS 2, showing the main components and their interactions:

```mermaid
flowchart TD
    subgraph "StyleTTS 2 Architecture"
        Text["Text Input"] --> Phonemizer["Phonemizer"]
        Phonemizer --> TextEncoder["Text Encoder"]
        Phonemizer --> PLBERT["PL-BERT"]
        
        TextEncoder --> DurationPredictor["Duration Predictor"]
        PLBERT --> BERTEncoder["BERT Encoder"]
        
        BERTEncoder --> StyleDiffusion["Style Diffusion Model"]
        
        DurationPredictor --> Decoder["Speech Decoder"]
        StyleDiffusion --> Decoder
        
        F0Extractor["F0 Extractor (JDC)"] --> F0Predictor["F0 Predictor"]
        F0Predictor --> Decoder
        
        Decoder --> WaveformOutput["Generated Speech"]
        
        SLMDiscriminator["SLM Discriminator (WavLM)"] -.-> Decoder
    end

    style StyleDiffusion stroke-width:2px
    style SLMDiscriminator stroke-width:2px
```

The system processes input text through several key stages:
1. **Text Processing**: Converts text to phonemes and extracts linguistic features
2. **Style Generation**: Generates appropriate speaking style embeddings via diffusion
3. **Duration and Pitch Modeling**: Predicts the timing and pitch contours
4. **Speech Synthesis**: Generates the final waveform using the decoder

During training, the SLM discriminator provides feedback to improve the naturalness of the generated speech through adversarial training.

Sources: [README.md:3-9](), [README.md:65-70]()

## Core Components

### Text Processing and Encoding

The text processing pipeline begins with converting input text to phonemes, which are then encoded by two components:

1. **Text Encoder**: Processes phoneme sequences to extract linguistic features that inform duration prediction and speech synthesis.

2. **PL-BERT**: A pre-trained language model that provides deep contextual representations of the input text, enabling style-appropriate speech generation.

The system uses pre-trained models for text alignment (ASR) and phonemization to handle the linguistic aspects of speech synthesis accurately.

### Style Diffusion Model

The Style Diffusion Model is a centerpiece innovation in StyleTTS 2:

```mermaid
classDiagram
    class AudioDiffusionConditional {
        +embedding_features
        +embedding_max_length
        +embedding_mask_proba
        +forward()
        +sample()
    }
    
    class DiffusionSampler {
        +denoise_fn
        +sampler
        +sigma_schedule
        +num_steps
        +forward()
    }
    
    class StyleTransformer1d {
        +num_layers
        +channels
        +num_heads
        +forward()
    }
    
    class ADPM2Sampler {
        +diffusion_types
        +rho
        +step()
        +forward()
    }
    
    AudioDiffusionConditional --> DiffusionSampler: uses
    AudioDiffusionConditional --> StyleTransformer1d: uses
    DiffusionSampler --> ADPM2Sampler: contains
```

The diffusion model generates style embeddings conditioned on the text representation from PL-BERT. This approach provides several advantages:
- It produces diverse and natural-sounding speech without requiring reference audio
- It allows for controlled variation in speech style while maintaining text appropriateness
- It enables efficient latent diffusion while benefiting from the randomness offered by diffusion models

### Speech Decoder and F0 Predictor

The Speech Decoder transforms the linguistic features, style embeddings, and predicted F0 (fundamental frequency) values into the final speech waveform. The F0 Predictor works with a pre-trained pitch extractor (JDC) to generate appropriate pitch contours for the synthesized speech.

### SLM Discriminator

The SLM Discriminator leverages large pre-trained speech language models like WavLM to evaluate the naturalness of generated speech during training. Through adversarial training, the generator (decoder) learns to produce speech that can fool the discriminator, resulting in significantly improved speech quality.

Sources: [README.md:65-70]()

## System Workflow

### Training Pipeline

StyleTTS 2 employs a two-stage training process:

```mermaid
flowchart TD
    subgraph "First Stage Training"
        F1["train_first.py"] --> F2["Core TTS Components Training"]
        F2 --> F3["Initial Model Checkpoint"]
    end
    
    subgraph "Second Stage Training"
        S1["train_second.py"] --> S2["SLM Adversarial Training"]
        S2 --> S3["Style Diffusion Training"]
        S3 --> S4["Final Model"]
    end
    
    subgraph "Fine-tuning Option"
        FT1["train_finetune.py"] --> FT2["Adapt to New Speakers"]
        FT2 --> FT3["Fine-tuned Model"]
    end
    
    F3 --> S1
    S4 --> FT1
```

The first stage establishes the basic speech generation capabilities, while the second stage refines the quality through adversarial training with SLMs. The system also supports fine-tuning for adaptation to new speakers with minimal data.

### Inference Workflow

During inference, StyleTTS 2 follows this process:

1. The input text is converted to phonemes
2. The text encoder and PL-BERT process the phonemes to obtain linguistic and contextual representations
3. The style diffusion model generates appropriate style embeddings
4. The duration predictor and F0 predictor determine timing and pitch contours
5. The speech decoder generates the final waveform

The system supports both single-speaker and multi-speaker synthesis, with the ability to control various aspects of the generated speech.

Sources: [README.md:45-57](), [README.md:96-107]()

## Data Requirements and Preparation

StyleTTS 2 requires properly formatted data for training:

| Component | Format | Example |
|-----------|--------|---------|
| Training data list | `filename.wav\|transcription\|speaker` | `LJ001-0001.wav\|Printing, in the only sense with which we are at present concerned...\|LJ` |
| OOD data for SLM | `text\|anything` | `In a world of my imagination, the sun rises in the west.\|placeholder` |

For multi-speaker models, speaker labels are essential as they're used to sample reference audio for the style diffusion model training.

Sources: [README.md:43-44](), [README.md:56-56](), [README.md:59-62]()

## Pre-trained Components

StyleTTS 2 leverages several pre-trained models:

| Component | Purpose | Location | Language Support |
|-----------|---------|----------|------------------|
| ASR | Text alignment | `Utils/ASR` | English, Japanese, Chinese |
| JDC | Pitch extraction | `Utils/JDC` | Language-independent |
| PL-BERT | Language representation | `Utils/PLBERT` | English (default), Multilingual option available |

These pre-trained components enable StyleTTS 2 to achieve high-quality speech synthesis without requiring extensive training data or computational resources for every aspect of the system.

Sources: [README.md:65-70]()

## Key Capabilities

### Human-Level Speech Quality

StyleTTS 2 achieves human-level speech quality on both single-speaker (LJSpeech) and multi-speaker (VCTK) datasets, as judged by native English speakers.

### Multi-Speaker Support

The system supports both single-speaker and multi-speaker configurations, with the architecture automatically adapting based on the configuration.

### Zero-Shot Speaker Adaptation

When trained on the LibriTTS dataset, StyleTTS 2 demonstrates superior performance in zero-shot speaker adaptation, allowing it to mimic new voices with minimal reference audio.

### Fine-Tuning Capability

The system includes a fine-tuning mechanism that allows adapting a pre-trained model to new speakers with as little as 1 hour of speech data, significantly reducing the resources required for customization.

Sources: [README.md:3-9](), [README.md:77-91]()

## License and Usage Considerations

StyleTTS 2's code is released under the MIT License. However, when using the pre-trained models, users agree to inform listeners that speech samples are synthesized unless they have permission to use the synthesized voice. This ensures ethical use of voice cloning technology.

Sources: [README.md:121-125](), [LICENSE:1-21]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing and setting up StyleTTS 2, a text-to-speech synthesis system capable of human-level speech generation. It covers environment preparation, dependency installation, data setup, and pre-trained model configuration. For information about how to use the system once installed, see [Inference](#5), and for training your own models, see [Training Pipeline](#4).

## System Requirements

StyleTTS 2 has the following minimum requirements:

- Python >= 3.7
- CUDA-compatible GPU for training (CPU-only for inference is possible but slow)
- Git for cloning the repository
- Disk space: at least 10GB for code, pre-trained models, and a basic dataset

For optimal training performance, the following is recommended:

- Modern NVIDIA GPU (A100, V100, or 30-series with at least 16GB VRAM)
- At least 16GB system RAM
- SSD storage for datasets

Sources: [README.md:22-23]()

## Basic Installation

Follow these steps to set up StyleTTS 2:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Install Additional Tools"]
    C --> D["Download Pre-trained Models"]
    D --> E["Set Up Datasets"]
```
*Diagram: StyleTTS 2 Installation Process*

### 1. Clone the Repository

```bash
git clone https://github.com/yl4579/StyleTTS2.git
cd StyleTTS2
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

On Windows systems, you'll need to add:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -U
```

### 3. Install Additional Tools (for Demo)

For running the demo, install phonemizer and espeak:

```bash
pip install phonemizer
sudo apt-get install espeak-ng  # Linux
```

On Windows, you'll need to install espeak-ng separately and ensure it's in your PATH.

Sources: [README.md:24-41](), [requirements.txt:1-17]()

## Pre-trained Components

StyleTTS 2 relies on several pre-trained components that should be automatically available after cloning the repository:

```mermaid
flowchart TD
    subgraph "Pre-trained Components"
        ASR["Text Aligner (ASR)
        Utils/ASR/"]
        JDC["Pitch Extractor (JDC)
        Utils/JDC/"]
        PLBERT["PL-BERT
        Utils/PLBERT/"]
    end
    
    subgraph "Main StyleTTS2 System"
        TextProcessor["Text Processor"] --> TextEncoder["Text Encoder"]
        PitchExtractor["Pitch Extractor"] --> F0Predictor["F0 Predictor"]
        BERTProcessor["BERT Processor"] --> StyleDiffusion["Style Diffusion"]
    end
    
    ASR --> TextProcessor
    JDC --> PitchExtractor
    PLBERT --> BERTProcessor
```
*Diagram: Pre-trained Components and Their Integration*

These components include:

1. **Text Aligner (ASR)**: Pre-trained on English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpus, located in `Utils/ASR/`.
   
2. **Pitch Extractor (JDC)**: Pre-trained on English (LibriTTS) corpus but works for other languages as well, located in `Utils/JDC/`.
   
3. **PL-BERT**: Pre-trained language model for English, located in `Utils/PLBERT/`. For other languages, you may need alternative models.

Sources: [README.md:66-70]()

## Dataset Setup

StyleTTS 2 can be trained on various datasets. The most commonly used are:

### LJSpeech Dataset (Single-Speaker)

1. Download [LJSpeech dataset](https://keithito.com/LJ-Speech-Dataset/)
2. Extract to the `data` folder
3. Upsample audio to 24 kHz (the pre-trained text aligner and pitch extractor expect 24 kHz audio)

### LibriTTS Dataset (Multi-Speaker)

1. Download the LibriTTS dataset
2. Combine `train-clean-360` with `train-clean-100` and rename the folder to `train-clean-460`
3. Ensure audio is at 24 kHz sampling rate

### Data Format Requirements

For both training and inference, data lists should follow this format:
```
filename.wav|transcription|speaker
```

For example:
```
LJ001-0001.wav|Printing, in the only sense with which we are at present concerned, differs from most if not from all the arts and crafts represented in the Exhibition|ljspeech
```

Sources: [README.md:42-43](), [README.md:56]()

## Pre-trained Models

StyleTTS 2 provides pre-trained models that can be used directly for inference:

```mermaid
flowchart LR
    subgraph "Pre-trained Models"
        LJSpeech["LJSpeech Model
        (Single-Speaker)"]
        LibriTTS["LibriTTS Model
        (Multi-Speaker)"]
    end
    
    subgraph "Use Cases"
        SingleSpeaker["Single Speaker
        Synthesis"]
        MultiSpeaker["Multi-Speaker
        Synthesis"]
        Finetuning["Finetuning for
        New Speakers"]
    end
    
    LJSpeech --> SingleSpeaker
    LibriTTS --> MultiSpeaker
    LibriTTS --> Finetuning
```
*Diagram: Pre-trained Models and Their Applications*

### LJSpeech Model

- Download from [Hugging Face](https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main)
- Single female speaker, 24 kHz audio
- Place the model files in the repository root directory

### LibriTTS Model

- Download from [Hugging Face](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main)
- Multi-speaker model, 24 kHz audio
- For inference, also download [reference_audio.zip](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/resolve/main/reference_audio.zip) and extract to the `demo` folder

Sources: [README.md:96-104]()

## Configuration Setup

StyleTTS 2 uses YAML configuration files to define training and inference parameters:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        MainConfig["config.yml
        (Main Configuration)"]
        FinetuneConfig["config_ft.yml
        (Finetuning Configuration)"]
    end
    
    subgraph "Training Scripts"
        TrainFirst["train_first.py
        (First Stage)"]
        TrainSecond["train_second.py
        (Second Stage)"]
        TrainFinetune["train_finetune.py
        (Finetuning)"]
    end
    
    MainConfig --> TrainFirst
    MainConfig --> TrainSecond
    FinetuneConfig --> TrainFinetune
```
*Diagram: Configuration Files and Their Relationships to Training Scripts*

### Important Configuration Parameters

| Parameter | Description | Default | Note |
|-----------|-------------|---------|------|
| `OOD_data` | Path to out-of-distribution texts for SLM adversarial training | - | Format: `text\|anything` |
| `min_length` | Minimum length of OOD texts | - | For ensuring minimum synthesized speech length |
| `max_len` | Maximum audio length for training (in frames) | - | Reduce if encountering memory issues |
| `multispeaker` | Whether to train a multi-speaker model | `false` | Affects denoiser architecture |
| `batch_percentage` | Controls batch size during SLM adversarial training | - | Lower this if facing OOM issues |
| `joint_epoch` | When to start SLM adversarial training | - | Set higher than `epochs` to skip SLM training |
| `log_dir` | Directory to save checkpoints and logs | - | - |

Sources: [README.md:58-64](), [README.md:93-94]()

## Troubleshooting Common Issues

### Installation Issues

- **Issue**: GPU-related errors
  **Solution**: Ensure CUDA is properly installed and compatible with your PyTorch version

- **Issue**: Missing espeak-ng on Windows
  **Solution**: Download separately and add to PATH, or use Linux in WSL

### Non-English Language Support

- **Issue**: Using non-English languages
  **Solution**: Consider using the [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) that supports 14 languages, or train your own PL-BERT model

- **Issue**: Language not supported by built-in phonemizer
  **Solution**: Train your own text aligner as mentioned in [yl4579/AuxiliaryASR](https://github.com/yl4579/AuxiliaryASR)

Sources: [README.md:72-75]()

## Next Steps

After completing the installation and setup, you can:

1. Explore the [Inference notebooks](#5) to generate speech with pre-trained models
2. Start [Training](#4) your own StyleTTS 2 models
3. Try [Fine-tuning](#4.3) existing models for new speakers

Sources: [README.md:96-104]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/diffusion/modules.py](Modules/diffusion/modules.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the overall system architecture of StyleTTS 2, a text-to-speech (TTS) model that achieves human-level speech synthesis using style diffusion and adversarial training with large speech language models (SLMs). This page explains the core components, their interactions, and the architectural design that enables the system to generate natural-sounding speech.

For information about installation and setup, see [Installation and Setup](#2). For details on the training pipeline, see [Training Pipeline](#4).

## Overview

StyleTTS 2 implements a novel TTS architecture that combines diffusion models for style generation with adversarial training techniques. The system can operate in both single-speaker and multi-speaker modes, with ability to adapt to new voices through fine-tuning.

```mermaid
flowchart TD
    subgraph "StyleTTS 2 Core Architecture"
        TextInput["Text Input"] --> Phonemizer["Phonemizer"]
        Phonemizer --> TextEncoder["TextEncoder"]
        Phonemizer --> PLBERT["PL-BERT"]
        
        TextEncoder --> DurationPredictor["DurationPredictor"]
        PLBERT --> BERTEncoder["BERTEncoder"]
        
        BERTEncoder --> StyleDiffusion["StyleDiffusion Model"]
        
        DurationPredictor --> Decoder["Decoder"]
        StyleDiffusion --> Decoder
        
        F0Predictor["F0Predictor"] --> Decoder
        
        Decoder --> AudioOutput["Generated Speech"]
    end
    
    style StyleDiffusion stroke-width:2px
```

Sources: [README.md:1-126]()

## Core Components

StyleTTS 2 consists of several interconnected components that work together to transform text into speech:

### Text Processing Pipeline

1. **Phonemizer**: Converts input text to phonemes, which are the basic units of pronunciation
2. **Text Encoder**: Processes phonemes to extract linguistic features
3. **PL-BERT**: A pre-trained BERT model specifically adapted for phoneme-level understanding (PL stands for Phoneme-Level)
4. **BERT Encoder**: Extracts contextual representations from the PL-BERT output

### Style Generation Pipeline

1. **Style Diffusion Model**: Generates style embeddings appropriate for the input text
2. **Duration Predictor**: Predicts the duration of each phoneme
3. **F0 Predictor**: Predicts the fundamental frequency (pitch) contour

### Speech Generation Pipeline

1. **Decoder**: Transforms linguistic features, style embeddings, duration, and pitch information into speech
2. **SLM Discriminator**: Used during training to provide adversarial feedback

```mermaid
classDiagram
    class TextEncoder {
        +encode(phonemes)
        +linguistic_features
    }
    
    class PLBERT {
        +pre_trained_model
        +contextual_embeddings
    }
    
    class StyleDiffusion {
        +diffusion_model
        +sampler
        +generate_style(text_features)
    }
    
    class DurationPredictor {
        +predict(text_features)
        +durations
    }
    
    class F0Predictor {
        +predict(text_features, style)
        +pitch_contour
    }
    
    class Decoder {
        +generate_speech(text_features, style, duration, f0)
        +waveform
    }
    
    PLBERT --> StyleDiffusion: text features
    TextEncoder --> DurationPredictor: text encoding
    TextEncoder --> F0Predictor: text encoding
    StyleDiffusion --> Decoder: style embedding
    DurationPredictor --> Decoder: phoneme durations
    F0Predictor --> Decoder: pitch contour
```

Sources: [README.md:46-70]()

## Diffusion Model Architecture

The style diffusion model is a key innovation in StyleTTS 2. It models speech styles as latent random variables through diffusion, which allows the system to generate appropriate styles for text without requiring reference speech.

```mermaid
flowchart TD
    subgraph "Style Diffusion System"
        Input["Text Features"] --> DiffusionModel["AudioDiffusionConditional"]
        
        DiffusionModel --> DiffusionSampler["DiffusionSampler"]
        DiffusionModel --> StyleTransformer["StyleTransformer1d"]
        
        DiffusionSampler --> Sampler["ADPM2Sampler/KarrasSampler"]
        
        StyleTransformer --> StyleBlock["StyleTransformerBlock"]
        StyleBlock --> StyleAttention["StyleAttention"]
        StyleBlock --> FeedForward["FeedForward"]
        
        DiffusionSampler --> Output["Style Embedding"]
    end
```

Sources: [Modules/diffusion/modules.py:40-185](), [Modules/diffusion/modules.py:188-236]()

### StyleTransformer1d

The `StyleTransformer1d` class is the backbone of the style diffusion system. It processes text features and generates appropriate style embeddings through a series of transformer blocks.

Key methods and properties:
- `forward()`: The main entry point that processes input
- `get_mapping()`: Combines time features and context features
- `run()`: The core processing function

```mermaid
classDiagram
    class StyleTransformer1d {
        +blocks
        +to_out
        +fixed_embedding
        +forward(x, time, embedding, features)
        +get_mapping(time, features)
        +run(x, time, embedding, features)
    }
    
    class StyleTransformerBlock {
        +attention
        +cross_attention
        +feed_forward
        +forward(x, s, context)
    }
    
    class StyleAttention {
        +norm
        +norm_context
        +to_q
        +to_kv
        +attention
        +forward(x, s, context)
    }
    
    StyleTransformer1d --> StyleTransformerBlock: contains
    StyleTransformerBlock --> StyleAttention: uses
    StyleTransformerBlock --> FeedForward: uses
```

Sources: [Modules/diffusion/modules.py:40-185](), [Modules/diffusion/modules.py:188-236](), [Modules/diffusion/modules.py:236-281]()

### Diffusion Sampling

The diffusion sampling process is handled by specialized components:

1. **DiffusionSampler**: Manages the overall sampling process
2. **ADPM2Sampler/KarrasSampler**: Implements specific sampling algorithms for the diffusion process

```mermaid
flowchart LR
    subgraph "Diffusion Sampling Process"
        Start["Noise"] --> DenoisingStep["Iterative Denoising"]
        DenoisingStep --> Sampler["Sampler"]
        Sampler --> StyleEmbedding["Style Embedding"]
    end
```

Sources: [Modules/diffusion/modules.py:435-482]()

## Integration with Pre-trained Models

StyleTTS 2 leverages several pre-trained models:

1. **ASR Text Aligner**: Pre-trained on English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpora
2. **JDC Pitch Extractor**: Pre-trained on English (LibriTTS) corpus
3. **PL-BERT**: Pre-trained on English (Wikipedia) or available as a multilingual model

These pre-trained models are integrated into the main architecture to provide foundational capabilities for the TTS system.

```mermaid
flowchart TD
    subgraph "Pre-trained Components"
        ASRAligner["ASR Text Aligner"]
        JDCPitchExtractor["JDC Pitch Extractor"]
        PLBERTModel["PL-BERT Model"]
    end
    
    subgraph "StyleTTS 2 Pipeline"
        TextProcessing["Text Processing"]
        PitchProcessing["Pitch Processing"]
        ContextualUnderstanding["Contextual Understanding"]
    end
    
    ASRAligner --> TextProcessing: alignment
    JDCPitchExtractor --> PitchProcessing: pitch extraction
    PLBERTModel --> ContextualUnderstanding: contextual embeddings
```

Sources: [README.md:66-70]()

## Data Flow

The data flow through the StyleTTS 2 system follows a sequential processing path, transforming text input into audio output:

```mermaid
sequenceDiagram
    participant Text as "Text Input"
    participant Phonemizer as "Phonemizer"
    participant TE as "Text Encoder"
    participant BERT as "PL-BERT"
    participant SD as "Style Diffusion"
    participant DP as "Duration Predictor"
    participant F0 as "F0 Predictor"
    participant Decoder as "Decoder"
    participant Audio as "Audio Output"
    
    Text->>Phonemizer: Raw text
    Phonemizer->>TE: Phoneme sequence
    Phonemizer->>BERT: Phoneme sequence
    TE->>DP: Linguistic features
    BERT->>SD: Contextual embeddings
    SD->>Decoder: Style embeddings
    DP->>Decoder: Duration predictions
    F0->>Decoder: Pitch contour
    Decoder->>Audio: Generate waveform
```

Sources: [README.md:1-126]()

## System Configuration

The system architecture is designed to be configurable through YAML configuration files. Key configuration parameters include:

- `multispeaker`: Determines if the model should operate in multi-speaker mode
- `max_len`: Maximum length of audio for training
- `batch_percentage`: Controls batch size during SLM adversarial training
- `embedding_max_length`: Maximum length for embeddings in the transformer models

These configuration options allow the system to be adapted for different use cases and hardware constraints.

Sources: [README.md:58-64]()

## Multi-speaker vs. Single-speaker Architecture

The architecture varies slightly between multi-speaker and single-speaker configurations:

| Feature | Single-speaker | Multi-speaker |
|---------|---------------|---------------|
| Style Control | Generated from text only | Can be influenced by reference audio |
| Speaker Embeddings | Not used | Used to condition the model |
| Denoiser Architecture | Simpler | More complex to handle speaker characteristics |
| Training Data | Requires only one voice | Requires multiple voices |

The `multispeaker` configuration flag determines which architecture is used during training and inference.

Sources: [README.md:58-64]()

## Conclusion

The StyleTTS 2 architecture represents a novel approach to text-to-speech synthesis through the integration of style diffusion models and adversarial training with speech language models. The system's modular design allows for flexibility in deployment and fine-tuning, while the diffusion-based style generation enables more natural and expressive speech synthesis.

For details on how to train the system, see [Training Pipeline](#4). For inference instructions, see [Inference](#5).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/diffusion/modules.py](Modules/diffusion/modules.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document outlines the core components of StyleTTS 2, a text-to-speech system that achieves human-level speech synthesis through style diffusion and adversarial training with speech language models (SLMs). It provides an overview of the essential architectural elements that work together during both training and inference phases.

For details on the diffusion system specifically, see [Diffusion System](#3.2). For information about the training pipeline, see [Training Pipeline](#4).

## Core Architecture Overview

StyleTTS 2's architecture consists of several specialized components that work together to convert text input into natural-sounding speech output.

```mermaid
flowchart TD
    subgraph "Text Processing"
        TextInput["Text Input"] --> PhoneticEncoder["Phonetic Encoder"]
    end
    
    subgraph "Encoders"
        PhoneticEncoder --> TextEncoder["TextEncoder"]
        TextInput --> PLBERT["PLBERT"]
        PLBERT --> BERTEncoder["BERTEncoder"]
    end
    
    subgraph "Style Generation"
        BERTEncoder --> StyleDiffusion["StyleDiffusion Model"]
    end
    
    subgraph "Speech Parameters"
        TextEncoder --> DurationPredictor["DurationPredictor"]
        StyleDiffusion --> F0Predictor["F0Predictor"]
    end
    
    subgraph "Audio Generation"
        DurationPredictor --> Decoder["Speech Decoder"]
        F0Predictor --> Decoder
        StyleDiffusion --> Decoder
    end
    
    subgraph "Training Components"
        SLMDiscriminator["SLMDiscriminator"] -.-> Decoder
    end
    
    Decoder --> Audio["Generated Speech"]
```

Sources: README.md

## Component Descriptions

### 1. Text Processing Components

These components handle the conversion of raw text into representations usable by the model:

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| **Phonetic Encoder** | Converts text into phonetic representations | External phonemizer (espeak-ng) |
| **Text Encoder** | Processes phonetic input into learned representations | StyleTTS2 custom encoder |
| **PL-BERT** | Pre-trained language model that provides contextual understanding | Fine-tuned BERT model |

The PL-BERT component is pre-trained and located in the Utils/PLBERT directory. It provides semantic understanding of the input text, which helps generate appropriate speech styles.

Sources: README.md:65-70

### 2. Style Diffusion System

The Style Diffusion Model is a central innovation in StyleTTS 2. It generates appropriate style embeddings for the given text input through a diffusion process.

```mermaid
classDiagram
    class StyleDiffusion {
        Generates style embeddings
        Uses diffusion process
        forward()
        sample()
    }
    
    class Model1d {
        Base diffusion class
        unet
        diffusion
    }
    
    class AudioDiffusionConditional {
        Extends Model1d
        embedding_features
        embedding_mask_proba
    }
    
    class StyleTransformer1d {
        num_layers
        channels
        num_heads
        Processes style information
        forward()
    }
    
    class DiffusionSampler {
        denoise_fn
        sampler
        sigma_schedule
        num_steps
    }
    
    StyleDiffusion --> AudioDiffusionConditional: uses
    AudioDiffusionConditional --|> Model1d
    AudioDiffusionConditional --> StyleTransformer1d: utilizes
    AudioDiffusionConditional --> DiffusionSampler: contains
```

The Style Diffusion component operates through a conditional diffusion process, leveraging the `StyleTransformer1d` class which is implemented in [Modules/diffusion/modules.py:40-185](). This transformer architecture helps generate style embeddings that are appropriate for the input text.

Sources: Modules/diffusion/modules.py:40-185

### 3. Speech Parameter Predictors

These components predict the timing and pitch characteristics of the synthesized speech:

| Component | Function | Input Source |
|-----------|----------|--------------|
| **Duration Predictor** | Predicts phoneme durations | Text Encoder outputs |
| **F0 Predictor** | Predicts the fundamental frequency (pitch contour) | Style embeddings |

The F0 Predictor works with a pre-trained pitch extractor model (JDC) located in the Utils/JDC directory. This pitch extractor was trained on English corpus but works well for other languages too because F0 is language-independent.

Sources: README.md:69

### 4. Audio Generation

The Speech Decoder is responsible for generating the final audio waveform:

```mermaid
flowchart TD
    StyleEmb["Style Embeddings"] --> Decoder["Speech Decoder"]
    Duration["Duration Information"] --> Decoder
    F0["Pitch Contour (F0)"] --> Decoder
    Decoder --> Waveform["Audio Waveform"]
```

The Speech Decoder combines information from multiple sources:
- Style embeddings from the Style Diffusion Model
- Duration information from the Duration Predictor
- Pitch contour from the F0 Predictor

Sources: README.md

### 5. Training Components

For the second stage of training, StyleTTS 2 employs adversarial training with Speech Language Models (SLMs):

```mermaid
flowchart LR
    subgraph "Adversarial Training"
        Generator["Generator (Decoder)"] --> Audio["Generated Audio"]
        Audio --> Discriminator["SLM Discriminator (WavLM)"]
        Discriminator --> Feedback["Feedback Signal"]
        Feedback --> Generator
    end
```

The SLM Discriminator evaluates whether the generated speech sounds natural. This adversarial training approach helps improve the quality of the generated speech by providing feedback to the generator components.

Sources: README.md:50-52

## Component Dependencies

The following diagram shows the inter-dependencies between core components and external pre-trained models:

```mermaid
flowchart TD
    subgraph "External Pre-trained Models"
        ASR["Utils/ASR (Text Aligner)"]
        JDC["Utils/JDC (Pitch Extractor)"]
        PLBERT["Utils/PLBERT (Language Model)"]
    end
    
    subgraph "Core StyleTTS2 Components"
        TextEncoder["TextEncoder"]
        StyleDiffusion["StyleDiffusion"]
        F0Pred["F0Predictor"]
        DurPredictor["DurationPredictor"]
        Decoder["SpeechDecoder"]
        SLMDisc["SLMDiscriminator"]
    end
    
    ASR --> TextEncoder: "Provides alignment"
    PLBERT --> StyleDiffusion: "Contextual understanding"
    JDC --> F0Pred: "Pitch extraction"
    
    TextEncoder --> DurPredictor: "Text features"
    DurPredictor --> Decoder: "Timing info"
    StyleDiffusion --> Decoder: "Style embeddings"
    F0Pred --> Decoder: "Pitch contour"
    
    Decoder --> SLMDisc: "For adversarial training"
    SLMDisc --> Decoder: "Feedback signal"
```

Sources: README.md:66-70

## Component Configuration

StyleTTS 2 components can be configured through the `config.yml` file. Key configuration parameters include:

| Configuration Parameter | Description | Impact |
|-------------------------|-------------|--------|
| `multispeaker` | Boolean indicating if model supports multiple speakers | Changes denoiser architecture |
| `max_len` | Maximum length of audio for training (in frames) | Affects memory usage |
| `batch_percentage` | Percentage of batch for SLM adversarial training | Manages memory during training |
| `OOD_data` | Path for out-of-distribution texts | Used in SLM adversarial training |

Additional configuration settings control specific parameters for each component, such as the number of layers, dimensions, and learning rates.

Sources: README.md:58-64

## Technical Implementation

The core components of StyleTTS 2 are implemented as Python modules using PyTorch. Key dependencies include:

```
torch
torchaudio
transformers
einops
einops-exts
```

Sources: requirements.txt:3-14

The Style Transformer, which is a critical element of the Style Diffusion system, is implemented as the `StyleTransformer1d` class and makes extensive use of attention mechanisms to generate appropriate style embeddings.

---

# Page: Diffusion System

# Diffusion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/diffusion/diffusion.py](Modules/diffusion/diffusion.py)
- [Modules/diffusion/modules.py](Modules/diffusion/modules.py)
- [Modules/diffusion/sampler.py](Modules/diffusion/sampler.py)
- [Modules/diffusion/utils.py](Modules/diffusion/utils.py)

</details>



## Purpose and Scope

This document details the diffusion system used in StyleTTS 2 for style embedding generation. The diffusion system is a crucial component that produces style embeddings appropriate for input text while maintaining natural variation in speech output. This page focuses on the internal architecture of the diffusion model, sampling mechanisms, and integration with other StyleTTS 2 components. For information about the overall StyleTTS 2 architecture, see [Core Components](#3.1), and for details on training the diffusion model, see [Second Stage Training](#4.2).

## Overview

The diffusion system in StyleTTS 2 employs a probabilistic approach to model style embeddings, enabling more expressive and controlled speech synthesis compared to deterministic approaches. The system consists of a conditional diffusion model for generating style representations and a comprehensive sampling framework for inference.

```mermaid
flowchart TD
    subgraph "Diffusion System Architecture"
        input["Text Representation"] --> StyleDiffusion
        cond["Speaker/Style Conditioning"] --> StyleDiffusion
        noise["Noise"] --> StyleDiffusion
        
        subgraph "StyleDiffusion"
            Model1d["AudioDiffusionConditional"] --> StyleTransformer["StyleTransformer1d"]
            Model1d --> Diffusion["XDiffusion"]
            Diffusion --> Sampler["DiffusionSampler"]
            Sampler --> SamplerAlgo["ADPM2Sampler/KarrasSampler"]
        end
        
        StyleDiffusion --> StyleEmbedding["Style Embedding"]
    end
    
    StyleEmbedding --> Decoder["Speech Decoder (external)"]
```

Sources: [Modules/diffusion/diffusion.py:58-93](), [Modules/diffusion/modules.py:40-119]()

## Core Components

The diffusion system consists of several key components that work together to generate natural-sounding style embeddings:

### AudioDiffusionConditional

The central class that orchestrates the conditional diffusion model for audio. It extends the base `Model1d` class to provide style embedding generation functionality.

```mermaid
classDiagram
    class Model1d {
        +unet
        +diffusion
        +forward(x, **kwargs)
        +sample(*args, **kwargs)
    }
    
    class AudioDiffusionConditional {
        +embedding_features: int
        +embedding_max_length: int
        +embedding_mask_proba: float
        +forward(*args, **kwargs)
        +sample(*args, **kwargs)
    }
    
    Model1d <|-- AudioDiffusionConditional
```

Key attributes:
- `embedding_features`: Dimensionality of style embeddings
- `embedding_max_length`: Maximum sequence length for embeddings
- `embedding_mask_proba`: Probability of masking embeddings during training (for classifier-free guidance)

Sources: [Modules/diffusion/diffusion.py:66-92]()

### StyleTransformer1d

Processes input style embeddings using transformer architecture with style-aware attention. This component is critical for generating style embeddings that match the desired text content.

```mermaid
classDiagram
    class StyleTransformer1d {
        +num_layers: int
        +channels: int
        +num_heads: int
        +head_features: int
        +multiplier: int
        +blocks: ModuleList
        +to_out: Sequential
        +fixed_embedding: FixedEmbedding
        +forward(x, time, embedding_mask_proba, embedding, features, embedding_scale)
        +run(x, time, embedding, features)
        +get_mapping(time, features)
    }
    
    class StyleTransformerBlock {
        +attention: StyleAttention
        +cross_attention: StyleAttention
        +feed_forward: FeedForward
        +forward(x, s, context)
    }
    
    class StyleAttention {
        +norm: AdaLayerNorm
        +norm_context: AdaLayerNorm
        +to_q: Linear
        +to_kv: Linear
        +attention: AttentionBase
        +forward(x, s, context)
    }
    
    StyleTransformer1d --> StyleTransformerBlock: contains
    StyleTransformerBlock --> StyleAttention: uses
```

Key aspects:
- Style-aware attention mechanisms via `AdaLayerNorm`
- Support for classifier-free guidance using `embedding_scale`
- Integration of time conditioning and features for style guidance

Sources: [Modules/diffusion/modules.py:40-185](), [Modules/diffusion/modules.py:188-234](), [Modules/diffusion/modules.py:236-281]()

### XDiffusion

Wrapper class that provides a unified interface to different diffusion model types. StyleTTS 2 primarily uses the V-objective diffusion.

```mermaid
classDiagram
    class XDiffusion {
        +net: nn.Module
        +diffusion: Diffusion
        +forward(*args, **kwargs)
        +sample(noise, num_steps, sigma_schedule, sampler, clamp, **kwargs)
    }
    
    class Diffusion {
        <<abstract>>
        +denoise_fn(x_noisy, sigmas, sigma, **kwargs)
        +forward(x, noise, **kwargs)
    }
    
    class VDiffusion {
        +net: nn.Module
        +sigma_distribution: Distribution
        +get_alpha_beta(sigmas)
        +denoise_fn(x_noisy, sigmas, sigma, **kwargs)
        +forward(x, noise, **kwargs)
    }
    
    class KDiffusion {
        +net: nn.Module
        +sigma_distribution: Distribution
        +sigma_data: float
        +dynamic_threshold: float
        +get_scale_weights(sigmas)
        +denoise_fn(x_noisy, sigmas, sigma, **kwargs)
        +forward(x, noise, **kwargs)
    }
    
    Diffusion <|-- VDiffusion
    Diffusion <|-- KDiffusion
    XDiffusion --> Diffusion: contains
```

Key diffusion types:
- `VDiffusion`: Uses a v-prediction objective (predicts velocity vector)
- `KDiffusion`: Implements Karras et al.'s "Elucidated Diffusion"
- `VKDiffusion`: Hybrid approach combining aspects of both

Sources: [Modules/diffusion/sampler.py:119-296](), [Modules/diffusion/sampler.py:658-692]()

### DiffusionSampler

Manages the sampling process during inference, connecting the diffusion model with various sampling algorithms.

```mermaid
classDiagram
    class DiffusionSampler {
        +denoise_fn: Callable
        +sampler: Sampler
        +sigma_schedule: Schedule
        +num_steps: int
        +clamp: bool
        +forward(noise, num_steps, **kwargs)
    }
    
    class Sampler {
        <<abstract>>
        +diffusion_types: List[Type[Diffusion]]
        +forward(noise, fn, sigmas, num_steps)
    }
    
    class VSampler {
        +get_alpha_beta(sigma)
        +forward(noise, fn, sigmas, num_steps)
    }
    
    class ADPM2Sampler {
        +rho: float
        +get_sigmas(sigma, sigma_next)
        +step(x, fn, sigma, sigma_next)
        +forward(noise, fn, sigmas, num_steps)
    }
    
    class KarrasSampler {
        +s_tmin: float
        +s_tmax: float
        +s_churn: float
        +s_noise: float
        +step(x, fn, sigma, sigma_next, gamma)
        +forward(noise, fn, sigmas, num_steps)
    }
    
    Sampler <|-- VSampler
    Sampler <|-- ADPM2Sampler
    Sampler <|-- KarrasSampler
    DiffusionSampler --> Sampler: uses
```

The samplers implement different algorithms for converting noise to a sample:
- `VSampler`: Simple sampling approach for V-objective diffusion
- `ADPM2Sampler`: Second-order deterministic sampler (default in StyleTTS 2)
- `KarrasSampler`: Implementation of Karras et al.'s sampling algorithm

Sources: [Modules/diffusion/sampler.py:550-586](), [Modules/diffusion/sampler.py:343-544]()

## Diffusion Process

The diffusion process in StyleTTS 2 has two main phases: forward diffusion (training) and reverse diffusion (sampling).

### Forward Diffusion (Training)

During training, the diffusion model learns to predict noise or velocity vectors from noisy embeddings.

```mermaid
flowchart LR
    subgraph "Forward Diffusion (Training)"
        cleanEmb["Clean Embedding x₀"] -->|"Add noise σ·ε"| noisyEmb["Noisy Embedding xₜ"]
        noisyEmb --> model["Diffusion Model"]
        sigmaValue["Noise Level σ"] --> model
        model --> predNoise["Predicted Noise/Velocity"]
        targetValue["Target Value"] --> loss["MSE Loss"]
        predNoise --> loss
    end
```

The process works as follows:
1. Start with a clean style embedding x₀
2. Sample a noise level σ from a distribution (typically uniform)
3. Add noise to the embedding: xₜ = x₀ + σ·ε (where ε is random noise)
4. Pass the noisy embedding to the model to predict the noise or velocity
5. Compute loss between prediction and target
6. Backpropagate to update model parameters

Sources: [Modules/diffusion/sampler.py:119-162]()

### Reverse Diffusion (Sampling)

During inference, the sampling process gradually converts random noise into a style embedding.

```mermaid
flowchart LR
    subgraph "Reverse Diffusion (Sampling)"
        noise["Random Noise xₙ"] --> sampler["DiffusionSampler"]
        schedule["σ Schedule"] --> sampler
        model["Denoising Function"] --> sampler
        sampler --> embedding["Style Embedding x₀"]
        
        style["Speaker/Style ID"] --> model
        text["Text Features"] --> model
    end
```

The sampling process:
1. Initialize with random noise
2. Define a noise schedule that gradually decreases from σₙ to 0
3. Iteratively denoise the sample using the chosen sampling algorithm
4. Use text features and style ID to condition the denoising process
5. Output the final denoised style embedding

Sources: [Modules/diffusion/sampler.py:550-586](), [Modules/diffusion/diffusion.py:85-92]()

## Noise Schedules and Distributions

The diffusion system uses different noise schedules and distributions to control the training and sampling processes.

### Noise Distributions

```mermaid
classDiagram
    class Distribution {
        <<abstract>>
        +__call__(num_samples, device)
    }
    
    class UniformDistribution {
        +__call__(num_samples, device)
    }
    
    class LogNormalDistribution {
        +mean: float
        +std: float
        +__call__(num_samples, device)
    }
    
    class VKDistribution {
        +min_value: float
        +max_value: float
        +sigma_data: float
        +__call__(num_samples, device)
    }
    
    Distribution <|-- UniformDistribution
    Distribution <|-- LogNormalDistribution
    Distribution <|-- VKDistribution
```

StyleTTS 2 primarily uses `UniformDistribution` during training to sample noise levels.

Sources: [Modules/diffusion/sampler.py:19-59]()

### Noise Schedules

```mermaid
classDiagram
    class Schedule {
        <<abstract>>
        +forward(num_steps, device)
    }
    
    class LinearSchedule {
        +forward(num_steps, device)
    }
    
    class KarrasSchedule {
        +sigma_min: float
        +sigma_max: float
        +rho: float
        +forward(num_steps, device)
    }
    
    Schedule <|-- LinearSchedule
    Schedule <|-- KarrasSchedule
```

During sampling, these schedules control how noise levels decrease:
- `LinearSchedule`: Simple linear decay from 1 to 0 (default)
- `KarrasSchedule`: Non-linear schedule from Karras et al. for improved quality

Sources: [Modules/diffusion/sampler.py:306-337]()

## Integration with StyleTTS 2

The diffusion system is a core component of StyleTTS 2, integrated into the broader architecture as shown below:

```mermaid
flowchart TD
    subgraph "StyleTTS 2 Pipeline"
        Text["Text Input"] --> Phonemes["Phoneme Sequence"]
        Phonemes --> TextEnc["Text Encoder"]
        Phonemes --> BERT["PL-BERT"]
        
        BERT --> BERTEnc["BERT Encoder"]
        BERTEnc --> StyleDiff["Style Diffusion System"]
        
        TextEnc --> DurPred["Duration Predictor"]
        DurPred --> SpkrAdapt["Speaker Adaptation"]
        
        SpkrAdapt --> Decoder["Speech Decoder"]
        F0Pred["F0 Predictor"] --> Decoder
        
        subgraph "Style Diffusion System"
            direction TB
            noise1["Noise"] --> ADC["AudioDiffusionConditional"]
            bertFeat["BERT Features"] --> ADC
            spkrID["Speaker ID"] --> ADC
            ADC --> StyleEmb["Style Embedding"]
        end
        
        StyleEmb --> Decoder
        Decoder --> Speech["Generated Speech"]
    end
```

Key interactions:
1. The diffusion system takes BERT-encoded text features as input
2. It generates style embeddings conditioned on both text and speaker ID
3. The style embeddings provide prosodic and stylistic information to the decoder
4. Combined with duration and F0 predictions, the decoder produces the final speech

Sources: [Modules/diffusion/diffusion.py:66-92]()

## Sampling Algorithm Details

StyleTTS 2 implements multiple sampling algorithms, each with different properties:

### ADPM2Sampler (Default)

This second-order deterministic sampler is the default choice for StyleTTS 2 due to its balance of quality and efficiency.

The ADPM2 algorithm works as follows:
1. Sample initial noise
2. For each step in the noise schedule:
   - Compute midpoint sigma between current and next noise level
   - Denoise to midpoint
   - Use both initial and midpoint denoising to make a more accurate step
   - Add appropriate amount of new noise

```python
# Key parameters
rho = 1.0  # Controls the midpoint calculation
```

Sources: [Modules/diffusion/sampler.py:481-544]()

### KarrasSampler

Implements the sampling method from Karras et al.'s "Elucidated Diffusion" paper for high-quality results.

The algorithm features:
- Stochastic sampling with controlled noise addition
- Second-order correction for improved accuracy
- Parameters to control the amount of additional noise

```python
# Key parameters
s_churn = 0.0  # Amount of additional noise
s_noise = 1.0  # Scale of added noise
s_tmin = 0.0   # Minimum sigma for noise addition
s_tmax = float("inf")  # Maximum sigma for noise addition
```

Sources: [Modules/diffusion/sampler.py:394-447]()

### VSampler

A simpler sampling algorithm for V-objective diffusion models, using trigonometric transformations.

```python
# No additional parameters
```

Sources: [Modules/diffusion/sampler.py:364-391]()

## Configuration Options

When using the diffusion system, several key parameters can be configured:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `embedding_features` | Dimensionality of style embeddings | Model-dependent |
| `embedding_max_length` | Maximum sequence length for embeddings | 512 |
| `embedding_mask_proba` | Probability of masking during training | 0.1 |
| `embedding_scale` | Controls classifier-free guidance strength | 5.0 |
| `num_steps` | Number of sampling steps | Model-dependent |
| `sampler` | Sampling algorithm | ADPM2Sampler |
| `sigma_schedule` | Schedule for noise levels during sampling | LinearSchedule |
| `clamp` | Whether to clamp values to [-1, 1] | True |

Sources: [Modules/diffusion/diffusion.py:66-92](), [Modules/diffusion/sampler.py:550-586]()

## Summary

The diffusion system in StyleTTS 2 is a sophisticated component that enables expressive and natural-sounding speech synthesis. By employing probabilistic diffusion models, StyleTTS 2 can generate appropriate style embeddings that capture the nuanced prosody and expression needed for high-quality speech.

The modularity of the system allows for:
1. Different diffusion types (V, K, or VK objectives)
2. Various sampling algorithms with different quality/speed tradeoffs
3. Flexible conditioning on both text content and speaker identity
4. Classifier-free guidance for controlling the strength of conditioning

This powerful approach is a key factor in StyleTTS 2's ability to produce human-level speech synthesis quality.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configs/config.yml](Configs/config.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed explanation of the StyleTTS 2 training pipeline. The training process consists of two main stages followed by optional fine-tuning for speaker adaptation. This page covers the training workflow, configuration, and common issues encountered during training.

For information about system architecture, see [System Architecture](#3), and for inference procedures, see [Inference](#5).

## Training Overview

StyleTTS 2 employs a two-stage training approach followed by an optional fine-tuning step:

```mermaid
flowchart LR
    subgraph "First Stage"
        F1["Core Component Training"]
        F2["Monotonic Alignment"]
    end
    
    subgraph "Second Stage"
        S1["Style Diffusion Training"]
        S2["SLM Adversarial Training"]
    end
    
    subgraph "Optional"
        O1["Speaker Adaptation"]
    end
    
    F1 --> F2
    F2 --> S1
    S1 --> S2
    S2 --> O1
```

The pipeline integrates multiple loss components to train different aspects of the model, with certain training phases activated at specific epochs to ensure stable convergence.

Sources: [README.md:45-57](), [Configs/config.yml:6-7]()

## Data Preparation

Before training, data must be structured in a specific format to be compatible with the StyleTTS 2 training scripts.

### Data Format

```
filename.wav|transcription|speaker
```

Each line in the training and validation data files must follow this format, with fields separated by the pipe character (|).

### Data Configuration

The data configuration in the YAML file specifies paths to training and validation data, along with other important parameters:

```yaml
data_params:
  train_data: "Data/train_list.txt"
  val_data: "Data/val_list.txt"
  root_path: "/path/to/wavs"
  OOD_data: "Data/OOD_texts.txt"
  min_length: 50
```

The `OOD_data` parameter is particularly important for the second stage training, as it provides out-of-distribution texts for SLM adversarial training.

Sources: [README.md:56-57](), [Configs/config.yml:19-24]()

## First Stage Training

The first stage focuses on training the core components of the model, including the text encoder, duration predictor, and speech decoder.

```mermaid
flowchart TD
    A["Text Input"] --> B["Text Encoding"]
    B --> C["Duration Prediction"]
    C --> D["Speech Decoder"]
    D --> E["Mel-Spectrogram"]
    
    F["Ground Truth Mel"] --> G["Mel Loss"]
    E --> G
    
    H["TMA Loss"] --> I["Training Objectives"]
    G --> I
    J["Sequence-to-Sequence Loss"] --> I
```

### Command

```bash
accelerate launch train_first.py --config_path ./Configs/config.yml
```

### Key Components

- **Text Encoder**: Processes phonemes into embeddings
- **Duration Predictor**: Predicts the duration of each phoneme
- **Speech Decoder**: Generates mel-spectrograms from encoded text and durations

### Training Phases

1. **Initial Training**: The model learns basic mappings between text and speech
2. **TMA (Text-Mel Aligner)**: Activated at epoch specified by `TMA_epoch` (default: 50), this phase introduces monotonic alignment between text and speech

### Key Loss Components

- `lambda_mel`: Mel-spectrogram reconstruction loss weight (default: 5.0)
- `lambda_mono`: Monotonic alignment loss weight (default: 1.0)
- `lambda_s2s`: Sequence-to-sequence loss weight (default: 1.0)

Sources: [README.md:45-47](), [Configs/config.yml:89-91]()

## Second Stage Training

The second stage enhances the model through style diffusion and adversarial training with Speech Language Models (SLMs).

```mermaid
flowchart TD
    A["First Stage Model"] --> B["Style Diffusion Training"]
    B --> C["SLM Adversarial Training"]
    
    D["Style Encoder"] --> B
    E["WavLM Discriminator"] --> C
    
    F["PLBERT"] --> G["Text Understanding"]
    G --> B
    
    subgraph "Key Loss Components"
        L1["F0 Loss"]
        L2["Norm Loss"]
        L3["Duration Loss"]
        L4["Style Loss"]
        L5["Diffusion Loss"]
        L6["SLM Loss"]
    end
```

### Command

```bash
python train_second.py --config_path ./Configs/config.yml
```

### Training Phases

1. **Style Diffusion**: Activated at epoch specified by `diff_epoch` (default: 20), this phase trains the style diffusion model
2. **Joint Training**: Activated at epoch specified by `joint_epoch` (default: 50), this phase introduces SLM adversarial training

### Key Components

- **Style Diffusion Model**: Generates appropriate style embeddings for input text
- **SLM Discriminator**: Based on WavLM, provides feedback on speech naturalness
- **Differentiable Duration Modeling**: Enables end-to-end training

### Key Loss Components

- `lambda_F0`: F0 reconstruction loss weight (default: 1.0)
- `lambda_norm`: Norm reconstruction loss weight (default: 1.0)
- `lambda_dur`: Duration loss weight (default: 1.0)
- `lambda_ce`: Duration predictor CE loss weight (default: 20.0)
- `lambda_sty`: Style reconstruction loss weight (default: 1.0)
- `lambda_diff`: Score matching loss weight (default: 1.0)
- `lambda_gen`: Generator loss weight (default: 1.0)
- `lambda_slm`: SLM feature matching loss weight (default: 1.0)

Sources: [README.md:48-54](), [Configs/config.yml:93-102](), [Configs/config.yml:85-88]()

## Fine-tuning

Fine-tuning adapts a pre-trained StyleTTS 2 model to new speakers with limited data.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Speaker Adaptation"]
    C["Target Speaker Data"] --> B
    B --> D["Fine-tuned Model"]
    
    subgraph "Fine-tuning Process"
        FT1["Update Style Encoder"]
        FT2["Adapt Speech Decoder"]
        FT3["Optional SLM Training"]
    end
    
    B --> FT1
    B --> FT2
    B --> FT3
```

### Command

```bash
python train_finetune.py --config_path ./Configs/config_ft.yml
```

For single GPU with accelerate:

```bash
accelerate launch --mixed_precision=fp16 --num_processes=1 train_finetune_accelerate.py --config_path ./Configs/config_ft.yml
```

### Fine-tuning Configuration

Fine-tuning uses a separate configuration file (`config_ft.yml`) with different learning rates and fewer epochs. Typically, fine-tuning requires around 1 hour of speech data (approximately 1,000 samples) and takes significantly less time than training from scratch.

Sources: [README.md:77-88]()

## Configuration System

The configuration system uses YAML files to specify all training parameters. The main configuration sections include:

### Model Parameters

```yaml
model_params:
  multispeaker: false
  dim_in: 64 
  hidden_dim: 512
  max_conv_dim: 512
  n_layer: 3
  n_mels: 80
  n_token: 178
  max_dur: 50
  style_dim: 128
  dropout: 0.2
```

### SLM Adversarial Training Parameters

```yaml
slmadv_params:
  min_len: 400
  max_len: 500
  batch_percentage: 0.5
  iter: 10
  thresh: 5
  scale: 0.01
  sig: 1.5
```

The `batch_percentage` parameter is particularly important to prevent out-of-memory issues during SLM adversarial training.

Sources: [Configs/config.yml:33-46](), [Configs/config.yml:108-116]()

## Training Data Flow

The following diagram illustrates the data flow during the training process:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        D1["Text/Audio Data"] --> D2["Phonemization"]
        D2 --> D3["Feature Extraction"]
        D3 --> D4["Training Batches"]
    end
    
    subgraph "First Stage"
        F1["Text Encoder"] --> F2["Duration Predictor"]
        F2 --> F3["Speech Decoder"]
        F3 --> F4["Mel Output"]
        
        F5["Ground Truth Mel"] --> F6["Mel Loss"]
        F4 --> F6
        F6 --> F7["Model Update"]
    end
    
    subgraph "Second Stage"
        S1["PLBERT Encoder"] --> S2["Style Diffusion"]
        S2 --> S3["Speech Decoder"]
        S3 --> S4["Audio Output"]
        
        S5["WavLM Discriminator"] --> S6["Adversarial Loss"]
        S4 --> S6
        S6 --> S7["Model Update"]
    end
    
    D4 --> F1
    D4 --> F5
    F7 --> S1
    D4 --> S5
```

This pipeline integrates multiple components trained with different objectives at different stages, ensuring that all aspects of speech synthesis are properly learned.

Sources: [README.md:45-54](), [Configs/config.yml:85-102]()

## Checkpoint Management

StyleTTS 2 saves checkpoints at regular intervals during training:

- First stage checkpoints: `epoch_1st_XXXXX.pth`
- Second stage checkpoints: `epoch_2nd_XXXXX.pth`

The saving frequency is controlled by the `save_freq` parameter in the configuration file.

For fine-tuning, the model loads the pre-trained weights and continues training from there.

Sources: [README.md:54](), [Configs/config.yml:3]()

## Common Training Issues

### Loss Becomes NaN

- **First Stage**: Avoid mixed precision and ensure batch size is greater than 16
- **Second Stage**: Experiment with different batch sizes (16 is recommended)

### Out of Memory

- Reduce `batch_size` or `max_len` in the configuration file
- For SLM adversarial training, adjust `batch_percentage` to use a smaller portion of the batch

### Non-English Datasets

- Use a pre-trained PL-BERT model for the target language
- The pre-trained [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) supports 14 languages

### SLM Adversarial Training Memory Issues

- If you encounter memory issues after `joint_epoch`, you can skip SLM adversarial training by setting `joint_epoch` larger than `epochs_2nd`

Sources: [README.md:72-74](), [README.md:93-94]()

## Required Pre-trained Models

StyleTTS 2 requires several pre-trained models:

| Module | Purpose | Path |
|--------|---------|------|
| ASR | Text aligner | Utils/ASR/epoch_00080.pth |
| JDC | Pitch extractor | Utils/JDC/bst.t7 |
| PL-BERT | Language representation | Utils/PLBERT/ |

These pre-trained models provide important foundation capabilities for the training process. The ASR model was pre-trained on English, Japanese, and Chinese corpus, while the JDC pitch extractor was pre-trained on English data but works for other languages as well.

Sources: [README.md:66-70](), [Configs/config.yml:14-17]()

## Integration with Inference Pipeline

Once training is complete, the model can be used for inference. The inference pipeline uses the trained components to generate speech from text input:

```mermaid
flowchart LR
    A["Text Input"] --> B["Text Processing"]
    B --> C["Style Generation"]
    C --> D["Duration Prediction"]
    D --> E["Speech Decoder"]
    E --> F["Audio Output"]
    
    G["Reference Audio"] -.-> C
```

The inference pipeline can be used in both single-speaker and multi-speaker modes, depending on the model training configuration.

Sources: [README.md:95-104]()

---

# Page: First Stage Training

# First Stage Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configs/config.yml](Configs/config.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document details the first stage of the two-stage training process for StyleTTS 2. First stage training establishes the foundational components of the text-to-speech system, focusing on core text encoding, duration modeling, and basic speech synthesis capabilities without the advanced style diffusion and SLM adversarial components. For information about the second stage of training, see [Second Stage Training](#4.2).

## Purpose and Scope

The first stage training serves several critical purposes:

1. Establish basic text-to-speech mapping capabilities
2. Train the text encoder and decoder components
3. Develop accurate duration prediction capabilities
4. Set up the foundation for style modeling

This initial training phase uses simpler loss functions focused on acoustic reconstruction rather than style and naturalness, which are addressed in the second stage.

Sources: [README.md:45-46]()

## Training Architecture Overview

First stage training follows this high-level process flow:

```mermaid
flowchart TD
    subgraph "First Stage Training Pipeline"
        direction TB
        A["Configuration Loading"] --> B["Data Preparation"]
        B --> C["Model Initialization"]
        C --> D["Training Loop"]
        
        D --> |"Every Epoch"| E["Validation"]
        E --> |"Continue until\nepochs_1st reached"| D
        
        D --> |"Every save_freq epochs"| F["Checkpoint Save"]
        
        subgraph "Training Loop Details"
            direction TB
            D1["Forward Pass"] --> D2["Loss Calculation"]
            D2 --> D3["Backward Pass"]
            D3 --> D4["Optimizer Step"]
        end
    end
    
    subgraph "Key Training Phases"
        direction TB
        P1["Phase 1 (Pre-TMA)\nBasic reconstruction"] 
        P2["Phase 2 (Post-TMA)\nAlignment-based training"]
    end
    
    P1 -->|"Epoch TMA_epoch"| P2
    P2 -.->|"Feeds into"| G["Second Stage Training"]
```

Sources: [README.md:46-54](), [Configs/config.yml:6-7](), [Configs/config.yml:90-91]()

## Components Trained in First Stage

The first stage training focuses on the following components of the StyleTTS 2 architecture:

```mermaid
classDiagram
    class TextEncoder {
        +forward()
        +infer()
    }
    
    class DurationPredictor {
        +forward()
        +compute_loss()
    }
    
    class Decoder {
        +forward()
        +infer()
    }
    
    class PLBertModel {
        +forward()
        +get_bert_embedding()
    }
    
    class MainModel {
        +TextEncoder
        +PLBertModel
        +DurationPredictor
        +Decoder
        +train_stage1()
        +train_stage2()
    }
    
    MainModel *-- TextEncoder
    MainModel *-- DurationPredictor
    MainModel *-- Decoder
    MainModel *-- PLBertModel
    
    note for TextEncoder "Pre-training focus:\nBasic phone encoding"
    note for DurationPredictor "Pre-training focus:\nCoarse duration modeling"
    note for Decoder "Pre-training focus:\nMel reconstruction"
    note for PLBertModel "Uses pre-trained weights,\nminimal fine-tuning"
```

During the first stage, the StyleDiffusion model and SLM discriminator are not yet trained - these are introduced in the second stage training.

Sources: [README.md:50-54](), [Configs/config.yml:33-76]()

## Training Progression Timeline

The first stage training progresses through distinct phases:

```mermaid
gantt
    title "First Stage Training Timeline"
    dateFormat X
    axisFormat %d
    
    section Training Phases
    Basic Mel Reconstruction           :a1, 0, 50
    TMA (Text-Mel Alignment) Active    :a2, 50, 150
    
    section Loss Components
    Mel Loss (λ_mel)                   :0, 200
    Monotonic Alignment Loss (λ_mono)  :50, 200
    Seq-to-Seq Loss (λ_s2s)            :50, 200
    
    section Outputs
    Intermediate Checkpoints           :milestone, m1, 2, 0
    Intermediate Checkpoints           :milestone, m2, 4, 0
    Final First Stage Model            :milestone, m3, 200, 0
```

Sources: [Configs/config.yml:6](), [Configs/config.yml:84-91](), [README.md:54]()

## Configuration Parameters

Key configuration parameters for first stage training include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `epochs_1st` | 200 | Number of epochs for first stage training |
| `TMA_epoch` | 50 | Starting epoch for Text-Mel Alignment |
| `save_freq` | 2 | Frequency of checkpoint saving (in epochs) |
| `batch_size` | 16 | Batch size for training |
| `max_len` | 400 | Maximum number of frames in a sample |
| `log_interval` | 10 | Interval for logging progress |

### Loss Function Parameters

First stage training uses these loss weights:

| Loss Parameter | Default | Description |
|----------------|---------|-------------|
| `lambda_mel` | 5.0 | Weight for mel reconstruction loss |
| `lambda_mono` | 1.0 | Weight for monotonic alignment loss (TMA) |
| `lambda_s2s` | 1.0 | Weight for sequence-to-sequence loss (TMA) |

Sources: [Configs/config.yml:6-10](), [Configs/config.yml:84-91]()

## Data Processing Pipeline

First stage training uses the following data processing pipeline:

```mermaid
flowchart LR
    A["Text Data"] --> B["Phoneme\nConverter"]
    C["Audio Files"] --> D["Mel\nSpectrogram"]
    
    B --> E["Text Encoder"]
    D --> F["ASR Aligner"]
    
    E --> G["Duration\nPredictor"]
    F --> G
    
    G --> H["Decoder"]
    H --> I["Generated Mel\nSpectrogram"]
    
    I --> J["Compare with\nGround Truth"]
    D --> J
    
    subgraph "Pre-trained Components"
        K["ASR Model"]
        L["PL-BERT"]
    end
    
    K --> F
    L --> E
```

Sources: [README.md:66-70](), [Configs/config.yml:14-17]()

## TMA (Text-Mel Alignment)

A critical component of first stage training is Text-Mel Alignment (TMA), which kicks in at epoch 50 by default. TMA improves the model's ability to accurately align phonemes with the corresponding sections of the spectrogram.

```mermaid
flowchart LR
    A["Phoneme\nSequence"] --> B["Text\nEncoder"]
    C["Mel\nSpectrogram"] --> D["ASR\nEncoder"]
    
    B --> E["Phone\nEmbeddings"]
    D --> F["Audio\nEmbeddings"]
    
    E --> G["Monotonic Alignment\nSearch"]
    F --> G
    
    G --> H["Alignment\nMatrix"]
    
    H --> I["Duration\nPredictor\nTraining"]
    
    subgraph "TMA Process"
        G
        H
    end
```

Sources: [Configs/config.yml:90-91](), [README.md:66-68]()

## Running First Stage Training

To run the first stage training, use the following command:

```
accelerate launch train_first.py --config_path ./Configs/config.yml
```

The training process will:
1. Load the configuration from the specified config file
2. Initialize the model components and pre-trained modules (ASR, PL-BERT, JDC)
3. Set up data loaders for the training and validation sets
4. Execute the training loop for the specified number of epochs
5. Save checkpoints at the specified intervals in `log_dir`

### Output Artifacts

The first stage training produces the following artifacts:

1. Model checkpoints saved as `epoch_1st_XXXXX.pth` at intervals specified by `save_freq`
2. Tensorboard logs for monitoring training progress
3. A final first stage model that serves as input to second stage training

Sources: [README.md:46-54](), [Configs/config.yml:1-3]()

## Common Issues and Troubleshooting

When running first stage training, be aware of these common issues:

1. **Loss becomes NaN**: Avoid using mixed precision training during the first stage, especially with small batch sizes. A batch size of at least 16 is recommended.

2. **Out of memory errors**: If you encounter OOM errors, reduce the `batch_size` or `max_len` parameters in the config file.

3. **Non-English dataset training**: For non-English datasets, you may need to use a different pre-trained PL-BERT model appropriate for your language.

Sources: [README.md:72-75]()

## Next Steps

After completing first stage training, proceed to [Second Stage Training](#4.2) to continue the StyleTTS 2 training process, which introduces the style diffusion model and SLM adversarial training components.

---

# Page: Second Stage Training

# Second Stage Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configs/config.yml](Configs/config.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page documents the second stage training process in StyleTTS 2, which leverages style diffusion models and adversarial training with Speech Language Models (SLMs) to achieve human-level text-to-speech synthesis. For information about the initial training phase, see [First Stage Training](#4.1).

## Purpose and Scope

The second stage training refines the quality of speech synthesis by:

1. Training the style diffusion model to generate suitable style embeddings for any input text
2. Implementing adversarial training with pre-trained SLMs as discriminators
3. Incorporating differentiable duration modeling for end-to-end training
4. Optimizing the model for natural-sounding speech through specialized loss functions

This phase builds upon the foundation established in the first stage, focusing on enhancing speech naturalness and expressiveness rather than basic functionality.

Sources: [README.md:45-52]()

## Architecture Overview

Second stage training involves multiple model components that work together in an adversarial framework.

```mermaid
flowchart TD
    subgraph "StyleTTS2_SecondStage"
        Text["Text Input"] --> PhoneEmbed["Phoneme Embedding"]
        PhoneEmbed --> TextEnc["Text Encoder"]
        
        RefSpeech["Reference Speech"] --> StyleEnc["Style Encoder"]
        
        TextEnc --> DurPred["Duration Predictor"]
        
        TextEnc --> PLBERT["PL-BERT Encoder"]
        PLBERT --> StyleDiff["Style Diffusion Model"]
        
        StyleDiff --> StyleEmbed["Style Embedding"]
        StyleEnc -.-> StyleEmbed
        
        TextEnc --> ExpFeat["Expanded Features"]
        DurPred --> ExpFeat
        
        StyleEmbed --> F0Pred["F0 Predictor"]
        ExpFeat --> F0Pred

        F0Pred --> Decoder["Speech Decoder"]
        StyleEmbed --> Decoder
        ExpFeat --> Decoder
        
        Decoder --> SynSpeech["Synthesized Speech"]
        
        SynSpeech --> WavLM["WavLM (SLM)"]
        WavLM --> SLMDisc["SLM Discriminator"]
        SLMDisc -- "Adversarial Feedback" --> StyleDiff
        SLMDisc -- "Adversarial Feedback" --> DurPred
        SLMDisc -- "Adversarial Feedback" --> F0Pred
        SLMDisc -- "Adversarial Feedback" --> Decoder
        
        OODText["OOD Text Input"] -.-> PhoneEmbed
    end
```

Second stage training focuses primarily on the style diffusion model and the integration of the SLM discriminator. The style diffusion model learns to generate appropriate style embeddings for any input text, while the SLM discriminator provides feedback to improve the naturalness of the generated speech.

Sources: [README.md:45-52](), [Configs/config.yml:60-76]()

## Training Process and Code Structure

The second stage training is executed using the `train_second.py` script:

```mermaid
classDiagram
    class train_second {
        +main()
        +setup_model()
        +build_model()
        +build_optimizer()
        +train_loop()
    }
    
    class ModelManager {
        +model components
        +optimizers
        +init_model()
        +forward()
        +backward()
    }
    
    class StyleDiffusion {
        +transformer
        +forward()
        +diffusion_loss()
    }
    
    class SLMDiscriminator {
        +wavlm
        +discriminator_head
        +forward()
        +feature_loss()
    }
    
    train_second --> ModelManager: creates
    ModelManager --> StyleDiffusion: includes
    ModelManager --> SLMDiscriminator: includes
```

To run second stage training, use:

```bash
python train_second.py --config_path ./Configs/config.yml
```

Note that the DDP (Distributed Data Parallel) version is not working as mentioned in the repository, so the current implementation uses DP (Data Parallel) instead.

Sources: [README.md:50-53]()

## Key Components in Second Stage Training

### Style Diffusion Model

The style diffusion model is a key innovation in StyleTTS 2, responsible for generating appropriate style embeddings for any input text.

```mermaid
flowchart TD
    subgraph "StyleDiffusionModel"
        Input["Text Features"] --> Embedding["Embedding Layer"]
        Embedding --> MaskProba["Apply Embedding Mask"]
        MaskProba --> Transformer["StyleTransformer1d"]
        Transformer --> Diffusion["Diffusion Process"]
        Diffusion --> StyleEmbed["Style Embedding"]
        
        subgraph "StyleTransformer1d"
            Layers["3 Transformer Layers"]
            Attention["8 Attention Heads"]
            HeadFeatures["64 Head Features"]
        end
        
        subgraph "DiffusionParameters"
            SigmaData["sigma_data: 0.2"]
            Mean["mean: -3.0"]
            Std["std: 1.0"]
        end
    end
```

The style diffusion model uses a transformer-based architecture to generate style embeddings, with parameters controlled by the configuration file. It applies diffusion techniques to produce diverse and natural-sounding style variations.

Sources: [Configs/config.yml:67-82]()

### SLM Adversarial Training

The SLM adversarial training is another key innovation, using large pre-trained Speech Language Models (such as WavLM) as discriminators.

```mermaid
flowchart TD
    subgraph "SLMAdversarialTraining"
        SynthSpeech["Synthesized Speech"] --> WavLM["WavLM Base Plus"]
        WavLM --> DiscHead["Discriminator Head"]
        DiscHead --> FeatMatch["Feature Matching"]
        FeatMatch --> AdvLoss["Adversarial Loss"]
        
        subgraph "WavLMConfig"
            SR["Sampling Rate: 16kHz"]
            Hidden["Hidden Size: 768"]
            Layers["13 Layers"]
        end
        
        subgraph "DiscriminatorHead"
            InitChannel["Initial Channel: 64"]
        end
        
        subgraph "TrainingParameters"
            MinLen["min_len: 400"]
            MaxLen["max_len: 500"]
            BatchPerc["batch_percentage: 0.5"]
            Iter["iter: 10"]
            Thresh["thresh: 5"]
            Scale["scale: 0.01"]
            Sigma["sig: 1.5"]
        end
    end
```

The SLM discriminator provides feedback to the generator components, helping to improve the naturalness of the synthesized speech. The discriminator is updated every 10 iterations of generator updates to maintain training stability.

Sources: [Configs/config.yml:59-66](), [Configs/config.yml:108-116]()

## Loss Functions

The second stage training introduces several specialized loss functions:

| Loss Function | Parameter | Description |
|---------------|-----------|-------------|
| F0 reconstruction loss | `lambda_F0: 1.` | Ensures accurate pitch reproduction |
| Norm reconstruction loss | `lambda_norm: 1.` | Maintains consistent audio quality |
| Duration loss | `lambda_dur: 1.` | Enforces appropriate phoneme durations |
| Duration CE loss | `lambda_ce: 20.` | Guides duration predictor probability output |
| Style reconstruction loss | `lambda_sty: 1.` | Ensures style consistency |
| Score matching loss | `lambda_diff: 1.` | Guides the diffusion model training |
| Generator loss | `lambda_gen: 1.` | Standard GAN generator loss |
| SLM feature matching loss | `lambda_slm: 1.` | Aligns features with SLM expectations |

These loss functions work together to guide the model toward producing natural-sounding speech with appropriate prosody and style.

Sources: [Configs/config.yml:84-102]()

## Training Timeline and Phases

Second stage training proceeds through several phases:

```mermaid
gantt
    title "Second Stage Training Timeline"
    dateFormat X
    axisFormat %d
    
    section Training Phases
    Regular Training           :a1, 0, 20
    Style Diffusion Training   :a2, 20, 30
    Joint SLM Training         :a3, 50, 50
    
    section Loss Functions
    Basic Losses               :b1, 0, 100
    Diffusion Loss             :b2, 20, 80
    SLM Adversarial Loss       :b3, 50, 50
```

1. **Regular Training (epochs 0-20)**: Basic second stage training without style diffusion
2. **Style Diffusion Training (epochs 20+)**: Introduces style diffusion model training at epoch 20 (controlled by `diff_epoch: 20`)
3. **Joint SLM Training (epochs 50+)**: Introduces joint training with SLM discriminator at epoch 50 (controlled by `joint_epoch: 50`)

Sources: [Configs/config.yml:100-101]()

## Configuration Options

Key configuration parameters for second stage training include:

### Style Diffusion Configuration
- `embedding_mask_proba: 0.1`: Probability of masking embeddings during training
- Transformer parameters: 3 layers, 8 heads, 64 features per head
- Distribution parameters: `sigma_data`, `mean`, and `std`

### SLM Adversarial Training Configuration
- `min_len: 400`: Minimum length of samples for SLM training
- `max_len: 500`: Maximum length of samples for SLM training
- `batch_percentage: 0.5`: Portion of batch used for SLM training (to prevent OOM)
- `iter: 10`: Update discriminator every 10 iterations of generator update
- `thresh: 5`: Gradient norm threshold for scaling
- `scale: 0.01`: Gradient scaling factor
- `sig: 1.5`: Sigma for differentiable duration modeling

Sources: [Configs/config.yml:67-82](), [Configs/config.yml:108-116](), [README.md:58-64]()

## Common Issues and Solutions

### Out of Memory Issues
- **Symptom**: Training crashes with out-of-memory error
- **Solution**: Reduce `batch_percentage` in `slmadv_params` or reduce `max_len`
- **Example**: Set `batch_percentage: 0.25` instead of `0.5`

### NaN Loss Values
- **Symptom**: Loss becomes NaN during training
- **Solution**: Experiment with different batch sizes (recommended: 16)
- **Example**: Adjust `batch_size` in configuration

### DDP Issues
- **Symptom**: DDP version of `train_second.py` doesn't work
- **Workaround**: Use the DP version instead (default in the repository)

Sources: [README.md:71-74](), [README.md:50-52]()

## Relationship to Other Training Stages

Second stage training builds upon the first stage training and can be followed by fine-tuning for specific speakers:

```mermaid
flowchart LR
    First["First Stage Training
    (train_first.py)"] --> Second["Second Stage Training
    (train_second.py)"] --> FT["Fine-tuning
    (train_finetune.py)"]
    
    First -- "Builds" --> Core["Core Components"]
    Second -- "Enhances" --> Quality["Speech Quality"]
    Second -- "Trains" --> StyleDiff["Style Diffusion"]
    Second -- "Implements" --> SLMAdv["SLM Adversarial Training"]
    FT -- "Adapts to" --> NewSpkr["New Speakers"]
```

The second stage training is crucial for achieving the human-level speech synthesis quality that StyleTTS 2 is designed for, particularly through the style diffusion and SLM adversarial training components.

Sources: [README.md:45-53](), [README.md:77-83]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [train_finetune.py](train_finetune.py)

</details>



## Introduction and Purpose

This page documents the fine-tuning process for StyleTTS 2, which allows you to adapt pre-trained models to new speakers with limited data. Fine-tuning is significantly faster and less resource-intensive than training from scratch, making it practical to create custom voice models with as little as one hour of speech data.

For information about training from scratch, see the [First Stage Training](#4.1) and [Second Stage Training](#4.2) pages.

## Overview of Fine-tuning Process

StyleTTS 2 fine-tuning builds upon a pre-trained multi-speaker model (typically trained on LibriTTS) and adapts it to target speakers. The process preserves the model's text-to-speech capabilities while customizing the style and voice characteristics to match the target speaker.

```mermaid
flowchart TD
    subgraph "Fine-tuning Process"
        A["Pre-trained Multi-speaker Model"] --> B["Load Model Checkpoint"]
        B --> C["Configure Fine-tuning Parameters"]
        C --> D["Extract Features from Target Speaker Data"]
        D --> E["Fine-tune Key Components"]
        E --> F["Style Diffusion Training"]
        F --> G["Optional: SLM Adversarial Training"]
        G --> H["Save Fine-tuned Model"]
    end
    
    subgraph "Target Speaker Data"
        I["Prepare Audio Files"] --> J["Create Data List"]
        J --> K["filename.wav|transcription|speaker"]
        K --> D
    end
    
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [README.md:77-88](README.md:77-88), [train_finetune.py:47-82](train_finetune.py:47-82)

## Fine-tuning Architecture

The fine-tuning process adapts several components of the StyleTTS 2 model to learn the voice characteristics of the target speaker. Different components are fine-tuned with different learning rates to optimize the adaptation process.

```mermaid
classDiagram
    class TextProcessor {
        +text_aligner
        +text_encoder
    }
    
    class StyleController {
        +BERT
        +bert_encoder
        +style_encoder*
        +predictor_encoder*
    }
    
    class SpeechGenerator {
        +predictor
        +decoder*
        +diffusion*
    }
    
    class Discriminators {
        +mpd (Multi-Period Discriminator)
        +msd (Multi-Scale Discriminator)
        +wd (WavLM Discriminator)
    }
    
    TextProcessor --|> StyleController: text features
    StyleController --|> SpeechGenerator: style information
    SpeechGenerator -- Discriminators: adversarial training
    
    note for StyleController "* Components with modified learning rates\nfor efficient fine-tuning"
    note for SpeechGenerator "* Components with modified learning rates\nfor efficient fine-tuning"
```

Sources: [train_finetune.py:183-207](train_finetune.py:183-207)

## Required Components and Setup

Before fine-tuning, you need to ensure you have the following components ready:

1. **Pre-trained Model**: A multi-speaker StyleTTS 2 model, typically trained on LibriTTS
2. **Target Speaker Data**: Audio files with corresponding transcriptions
3. **Configuration File**: A fine-tuning configuration file (config_ft.yml)

### Data Preparation

The data list format for fine-tuning follows the same structure as for training:

| Data Element | Format |
|--------------|--------|
| Audio file   | filename.wav |
| Transcription| Plain text transcription |
| Speaker ID   | Speaker identifier |
| Full line    | filename.wav\|transcription\|speaker |

Sources: [README.md:56-56](README.md:56-56), [train_finetune.py:73-80](train_finetune.py:73-80)

## Running the Fine-tuning Process

### Basic Fine-tuning Command

```bash
python train_finetune.py --config_path ./Configs/config_ft.yml
```

### Single GPU with Accelerate (Memory Efficient)

```bash
accelerate launch --mixed_precision=fp16 --num_processes=1 train_finetune_accelerate.py --config_path ./Configs/config_ft.yml
```

Sources: [README.md:77-88](README.md:77-88)

## Fine-tuning Configuration

Key configuration parameters in the fine-tuning process:

| Parameter | Description |
|-----------|-------------|
| `epochs` | Total number of fine-tuning epochs |
| `diff_epoch` | When to start training the diffusion model |
| `joint_epoch` | When to start SLM adversarial training |
| `batch_size` | Batch size for training |
| `max_len` | Maximum length of audio for training |
| `ft_lr` | Learning rate for acoustic modules (decoder, style_encoder) |
| `bert_lr` | Learning rate for BERT components |

Sources: [train_finetune.py:67-87](train_finetune.py:67-87), [train_finetune.py:183-207](train_finetune.py:183-207)

## Fine-tuning Technical Details

The fine-tuning process involves three main phases, applied progressively:

```mermaid
sequenceDiagram
    participant DataLoader as "Data Loader"
    participant TextProcessing as "Text Processing"
    participant StyleModules as "Style Modules"
    participant DiffusionModel as "Style Diffusion"
    participant Decoder as "Speech Decoder"
    participant SLM as "SLM Discriminator"
    
    Note over DataLoader,SLM: Phase 1: Basic Training (All Epochs)
    
    DataLoader->>TextProcessing: Feed text and mel spectrograms
    TextProcessing->>StyleModules: Generate text encodings
    StyleModules->>Decoder: Predict F0 and duration
    Decoder->>Decoder: Generate speech

    Note over DiffusionModel,SLM: Phase 2: Diffusion Training (After diff_epoch)
    
    DataLoader->>StyleModules: Extract reference styles
    StyleModules->>DiffusionModel: Train diffusion model
    DiffusionModel->>Decoder: Generate style-conditioned speech
    
    Note over SLM: Phase 3: SLM Adversarial Training (After joint_epoch)
    
    DataLoader->>TextProcessing: Supply in/out-of-distribution text
    TextProcessing->>StyleModules: Process text
    StyleModules->>DiffusionModel: Generate styles
    DiffusionModel->>Decoder: Generate speech
    Decoder->>SLM: Adversarial feedback
    SLM->>StyleModules: Update parameters
```

Sources: [train_finetune.py:243-704](train_finetune.py:243-704)

### Component-specific Learning Rates

StyleTTS 2 employs different learning rates for different components during fine-tuning to optimize the adaptation process:

| Component | Learning Rate | Beta Parameters | Weight Decay |
|-----------|---------------|----------------|--------------|
| BERT | `bert_lr` | (0.9, 0.99) | 0.01 |
| Decoder | `ft_lr` | (0.0, 0.99) | 1e-4 |
| Style Encoder | `ft_lr` | (0.0, 0.99) | 1e-4 |
| Other Components | `lr` | Default | Default |

Sources: [train_finetune.py:192-207](train_finetune.py:192-207)

## Diffusion Model Fine-tuning

After the specified `diff_epoch`, the diffusion model begins training. This process is crucial for generating appropriate style embeddings for the target speaker.

```mermaid
graph TD
    subgraph "Diffusion Model Fine-tuning"
        A["Extract Ground Truth Style"] --> B["Compute EDM Loss"]
        A --> C["Sample from Diffusion Model"]
        C --> D["Compute Style Reconstruction Loss"]
        B --> E["Update Diffusion Model"]
        D --> E
    end
    
    subgraph "Style Extraction"
        F["Acoustic Style (style_encoder)"] --> G["Combined Style Vector"]
        H["Prosodic Style (predictor_encoder)"] --> G
        G --> A
    end
    
    subgraph "Conditioning"
        I["Text Embedding (BERT)"] --> C
        J["Reference Features"] --> C
    end
```

Sources: [train_finetune.py:315-340](train_finetune.py:315-340)

## SLM Adversarial Training

After the specified `joint_epoch`, StyleTTS 2 begins Speech Language Model (SLM) adversarial training to further improve the naturalness of the generated speech.

### SLM Adversarial Training Process

1. Generate speech using both in-distribution and out-of-distribution text
2. Discriminator (WavLM) evaluates speech naturalness
3. Generator components are updated to improve speech quality
4. Gradient scaling is applied to specific components to balance the training

Sources: [train_finetune.py:475-541](train_finetune.py:475-541)

## Common Issues and Troubleshooting

### Out of Memory After Joint Epoch

The SLM adversarial training requires significant GPU memory. If you encounter memory issues:

- Set `joint_epoch` to a value larger than `epochs` to skip SLM training
- Reduce the `batch_size` parameter
- Use the memory-efficient single GPU approach with accelerate

### Training Instability

If you encounter NaN losses or unstable training:

- Adjust the batch size (16 is recommended)
- Reduce the learning rates for sensitive components
- Start with a smaller `max_len` parameter

Sources: [README.md:90-93](README.md:90-93)

## Performance Expectations

When fine-tuning with approximately 1 hour of speech data (around 1,000 samples), you can expect:

- Training time: About 4 hours on four NVIDIA A100 GPUs
- Quality: Slightly lower than models trained from scratch but still high quality
- For comparison: Full training from scratch with 24 hours of speech takes about 2.5 days

Sources: [README.md:82-82](README.md:82-82)

## Saving the Fine-tuned Model

The fine-tuned model is saved at each saving epoch (defined by `save_freq`) as "epoch_2nd_XXXXX.pth" in the specified log directory.

If the diffusion model uses estimated sigma data, the final estimated value is saved in the configuration file for future use.

Sources: [train_finetune.py:684-703](train_finetune.py:684-703)

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo/Inference_LJSpeech.ipynb](Demo/Inference_LJSpeech.ipynb)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document explains how to use StyleTTS 2 for speech synthesis after you've trained or downloaded a pre-trained model. It covers the inference pipeline, usage examples, and techniques for controlling speech output characteristics. For information about training the model, see [Training Pipeline](#4) or for fine-tuning an existing model, see [Fine-tuning](#4.3).

## Prerequisites

Before running inference with StyleTTS 2, you need:

1. A trained StyleTTS 2 model or a pre-trained checkpoint
2. Required dependencies installed (as listed in requirements.txt)
3. Recommended: GPU support for faster inference

StyleTTS 2 provides pre-trained models for both single-speaker (LJSpeech) and multi-speaker (LibriTTS) synthesis:

- LJSpeech model: https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main
- LibriTTS model: https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main

Sources: [README.md:96-103]()

## Inference Pipeline Overview

The StyleTTS 2 inference process transforms text input into high-quality speech audio through a series of steps:

### Inference Flow Diagram

```mermaid
flowchart LR
    subgraph "Input"
        text["Text Input"]
    end

    subgraph "Text Processing"
        phonemizer["Phonemizer (global_phonemizer)"]
        tokens["Text Tokens"]
    end

    subgraph "Encoders"
        text_encoder["Text Encoder"]
        bert["PL-BERT"]
        bert_encoder["BERT Encoder"]
    end

    subgraph "Style Generation"
        diffusion["Style Diffusion Model"]
        sampler["Diffusion Sampler (ADPM2Sampler)"]
    end

    subgraph "Duration & Prosody"
        predictor["Duration Predictor"]
        F0Ntrain["F0 Predictor"]
    end

    subgraph "Waveform Generation"
        decoder["Speech Decoder"]
        audio["Audio Output"]
    end

    text --> phonemizer
    phonemizer --> tokens
    tokens --> text_encoder
    tokens --> bert
    bert --> bert_encoder
    bert --> diffusion
    diffusion --> sampler
    text_encoder --> predictor
    bert_encoder --> predictor
    sampler --> predictor
    predictor --> F0Ntrain
    text_encoder --> decoder
    F0Ntrain --> decoder
    sampler --> decoder
    decoder --> audio
```

Sources: [Demo/Inference_LJSpeech.ipynb:257-316]()

### Key Components in the Inference Pipeline:

1. **Text Processing**: Converts raw text into phoneme tokens
2. **Style Generation**: Uses diffusion model to generate style embeddings
3. **Duration & Prosody Prediction**: Estimates timing and pitch characteristics
4. **Waveform Generation**: Produces the final audio output

## Basic Inference

### Loading the Model

To use StyleTTS 2 for inference, first load the necessary models and components:

```mermaid
classDiagram
    class StyleTTS2Inference {
        +text_encoder
        +bert
        +bert_encoder
        +style_encoder
        +diffusion
        +predictor
        +decoder
        +load_model()
        +inference()
    }
    
    class TextProcessing {
        +phonemizer
        +textcleaner
        +process_text()
    }
    
    class DiffusionComponents {
        +diffusion_model
        +sampler(ADPM2Sampler)
        +schedule(KarrasSchedule)
        +generate_style()
    }
    
    StyleTTS2Inference --> TextProcessing
    StyleTTS2Inference --> DiffusionComponents
```

Key model components that need to be loaded:
- Text aligner (ASR model)
- Pitch extractor (F0 model)
- PL-BERT model
- Main StyleTTS 2 model components

Sources: [Demo/Inference_LJSpeech.ipynb:151-166](), [Demo/Inference_LJSpeech.ipynb:175-214]()

### Basic Synthesis Example

The `inference()` function handles the complete text-to-speech process:

1. Preprocess text input (convert to phonemes)
2. Encode text with text encoder and BERT
3. Generate style embedding via diffusion
4. Predict duration and prosody
5. Generate speech waveform

The function takes several parameters:
- `text`: The input text to synthesize
- `noise`: Random noise seed for the diffusion model
- `diffusion_steps`: Number of diffusion steps (higher = more diverse output)
- `embedding_scale`: Controls expressiveness (higher = more expressive)

Sources: [Demo/Inference_LJSpeech.ipynb:268-316]()

## Advanced Inference Techniques

### Controlling Speech Expressiveness

StyleTTS 2 allows control over the expressiveness of the generated speech by adjusting the `embedding_scale` parameter. This acts as a classifier-free guidance scale that controls how strongly the style is conditioned on the input text.

- Lower values (e.g., 1.0): More neutral speech
- Higher values (e.g., 2.0): More pronounced emotional expression

This feature is particularly useful for synthesizing text with different emotional tones like happiness, sadness, anger, or surprise.

Sources: [Demo/Inference_LJSpeech.ipynb:383-433]()

### Long-form Text Synthesis

For longer texts, StyleTTS 2 implements a technique to maintain consistent style across sentences:

```mermaid
flowchart TD
    start["Start with Text Passage"]
    split["Split into Sentences"]
    style_init["Initialize Style: s_prev = None"]
    
    subgraph "For Each Sentence"
        process["Process Current Sentence"]
        generate["Generate Style Embedding"]
        combine["Combine with Previous Style:
        s_pred = α * s_prev + (1-α) * s_curr"]
        synthesize["Synthesize Audio"]
        update["Update s_prev = s_pred"]
    end
    
    concat["Concatenate Audio Segments"]
    output["Final Long-form Audio"]
    
    start --> split
    split --> style_init
    style_init --> process
    process --> generate
    generate --> combine
    combine --> synthesize
    synthesize --> update
    update --> process
    update --> concat
    concat --> output
```

The algorithm:
1. Split long text into sentences
2. Generate style embedding for first sentence
3. For subsequent sentences, use convex combination of previous and current style
4. The parameter `alpha` (typically 0.7) controls how much of the previous style is retained

This approach creates more consistent prosody across the entire passage, making long-form synthesis sound more natural and cohesive.

Sources: [Demo/Inference_LJSpeech.ipynb:450-530]()

## Single-Speaker vs. Multi-Speaker Inference

StyleTTS 2 supports both single-speaker and multi-speaker synthesis:

### Single-Speaker Inference
- Uses the LJSpeech model
- Simpler synthesis process
- No speaker embedding required

### Multi-Speaker Inference
- Uses the LibriTTS model
- Requires reference audio for speaker identity
- Can clone voices from a short sample

For multi-speaker synthesis, reference audio samples are processed to extract speaker style embeddings, which are then used to condition the generation process.

Sources: [README.md:96-103]()

## Common Issues and Solutions

### High-pitched Background Noise
- **Issue**: Some users experience high-pitched noise in generated audio
- **Cause**: Numerical floating point differences in older GPUs
- **Solution**: Use more modern GPUs or run inference on CPU

### Performance Considerations
- **RTF (Real-Time Factor)**: StyleTTS 2 achieves fast synthesis with RTF < 0.1 (using 5 diffusion steps)
- **Quality vs. Speed**: Higher diffusion steps increase quality and diversity but slow down generation
- **Memory Usage**: Multi-speaker models require more memory than single-speaker models

Sources: [README.md:112-113]()

## Example Usage

To synthesize speech with StyleTTS 2:

1. Load the model components
2. Prepare the input text
3. Run the inference function
4. Process the output waveform

The notebook examples ([Demo/Inference_LJSpeech.ipynb]() and similar) provide complete demonstrations of the inference process.

Sources: [README.md:96-96](), [Demo/Inference_LJSpeech.ipynb:323-343]()

## Ethical Considerations

When using StyleTTS 2 for voice synthesis, especially with the pre-trained multi-speaker models, users agree to:

1. Inform listeners that speech samples are synthesized by the model
2. Only use voices whose speakers grant permission to have their voice cloned
3. Publicly announce that voices are synthesized if you don't have permission to use them

This ensures ethical use of the technology and prevents misuse for voice cloning without consent.

Sources: [README.md:109-109](), [README.md:121-125]()

---

# Page: Single-speaker Synthesis

# Single-speaker Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo/Inference_LJSpeech.ipynb](Demo/Inference_LJSpeech.ipynb)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a technical guide for performing single-speaker text-to-speech synthesis using StyleTTS 2. It covers the inference workflow, key components involved, and parameter tuning for optimal speech generation with a pre-trained single-speaker model. For multi-speaker synthesis, please refer to [Multi-speaker Synthesis](#5.2).

## Overview of Single-speaker Synthesis

Single-speaker synthesis in StyleTTS 2 enables generating speech in a consistent voice style using a model trained on a single speaker's voice data (typically LJSpeech dataset). The inference process converts text to speech through several stages: text encoding, style generation via diffusion, duration prediction, and final audio synthesis.

The primary advantage of StyleTTS 2's approach is its ability to generate highly natural speech with appropriate expressiveness derived from text content through its style diffusion model, without requiring reference audio.

Sources: [README.md:1-21](), [Demo/Inference_LJSpeech.ipynb:1-14]()

## System Architecture for Single-speaker Inference

### Single-speaker Inference Pipeline

```mermaid
flowchart LR
    text["Input Text"]
    phon["Phonemized Text"]
    tokens["Token Sequence"]
    t_en["Text Encodings"]
    bert["BERT Embeddings"]
    d_en["BERT Encodings"]
    s_pred["Style Embeddings"]
    dur["Duration Prediction"]
    f0n["F0 and Noise"]
    wav["Output Waveform"]

    text --> |"phonemizer.backend.EspeakBackend"| phon
    phon --> |"textcleaner()"| tokens
    tokens --> |"model.text_encoder()"| t_en
    tokens --> |"model.bert()"| bert
    bert --> |"model.bert_encoder()"| d_en
    bert --> |"sampler()"| s_pred
    d_en --> |"model.predictor.text_encoder()"| dur
    dur --> |"model.predictor.F0Ntrain()"| f0n
    t_en --> |"model.decoder()"| wav
    s_pred --> |"Reference + Style"| wav
    f0n --> wav
```

Sources: [Demo/Inference_LJSpeech.ipynb:257-316]()

### Style Diffusion Process

```mermaid
flowchart TD
    subgraph "Style Generation"
        noise["Random Noise [1,1,256]"]
        bert["BERT Embeddings"]
        diffusion["StyleDiffusion Model"]
        sampler["DiffusionSampler"]
        ref["Reference Style\n(First 128 dims)"]
        style["Speech Style\n(Last 128 dims)"]
    end

    subgraph "Prosody Generation"
        duration["Duration Predictor"]
        f0["F0 Predictor"]
        alignment["Alignment Matrix"]
        prosody["Prosody Features"]
    end

    subgraph "Waveform Synthesis"
        decoder["Speech Decoder"]
        wave["Output Waveform"]
    end

    noise --> sampler
    bert --> sampler
    sampler --> |"s_pred"| style
    sampler --> |"s_pred"| ref
    
    style --> duration
    style --> f0
    duration --> alignment
    f0 --> prosody
    alignment --> prosody
    
    prosody --> decoder
    ref --> decoder
    decoder --> wave
```

Sources: [Demo/Inference_LJSpeech.ipynb:224-240](), [Demo/Inference_LJSpeech.ipynb:257-316]()

## Setup and Model Loading

To perform single-speaker synthesis, you need to load the pre-trained components:

1. Text Aligner (ASR model) - Converts text to phonetic sequences
2. Pitch Extractor (F0 model) - Extracts pitch information 
3. PL-BERT - Provides language representation
4. StyleTTS 2 components - Main model components for synthesis

### Required Dependencies

```
- torch and torchaudio
- phonemizer (with espeak-ng backend)
- nltk
- librosa
- yaml
- munch
```

Sources: [requirements.txt:1-17](), [README.md:22-42]()

### Loading Pre-trained Models

The following components need to be loaded for inference:

1. Configuration file
2. Text aligner (ASR model)
3. Pitch extractor (F0 model)
4. PL-BERT model
5. StyleTTS 2 model components

The model loading process involves initializing each component and loading the pre-trained weights:

```python
# Load configuration
config = yaml.safe_load(open("Models/LJSpeech/config.yml"))

# Load pre-trained components
text_aligner = load_ASR_models(ASR_path, ASR_config)
pitch_extractor = load_F0_models(F0_path)
plbert = load_plbert(BERT_path)

# Build main model
model = build_model(recursive_munch(config['model_params']), 
                    text_aligner, pitch_extractor, plbert)

# Load weights
params = torch.load("Models/LJSpeech/epoch_2nd_00100.pth", map_location='cpu')['net']
for key in model:
    if key in params:
        model[key].load_state_dict(params[key])
```

The diffusion sampler must also be initialized:

```python
sampler = DiffusionSampler(
    model.diffusion.diffusion,
    sampler=ADPM2Sampler(),
    sigma_schedule=KarrasSchedule(sigma_min=0.0001, sigma_max=3.0, rho=9.0),
    clamp=False
)
```

Sources: [Demo/Inference_LJSpeech.ipynb:135-240]()

## Basic Inference Process

The inference process for single-speaker synthesis follows these key steps:

1. Text preprocessing
2. Text and BERT encoding
3. Style generation via diffusion
4. Duration prediction
5. F0 and noise prediction
6. Waveform generation

### Text Preprocessing

Input text is first phonemized using the espeak backend:

```python
# Phonemize text
ps = global_phonemizer.phonemize([text])
ps = word_tokenize(ps[0])
ps = ' '.join(ps)

# Convert to token sequence
tokens = textcleaner(ps)
tokens.insert(0, 0)  # Add start token
tokens = torch.LongTensor(tokens).to(device).unsqueeze(0)
```

### Inference Pipeline

The full inference function encapsulates the entire synthesis process:

```python
def inference(text, noise, diffusion_steps=5, embedding_scale=1):
    # Text processing...
    
    with torch.no_grad():
        # Generate text encodings
        t_en = model.text_encoder(tokens, input_lengths, text_mask)
        
        # Generate BERT embeddings
        bert_dur = model.bert(tokens, attention_mask=(~text_mask).int())
        d_en = model.bert_encoder(bert_dur).transpose(-1, -2)
        
        # Generate style via diffusion
        s_pred = sampler(noise, 
                  embedding=bert_dur[0].unsqueeze(0), 
                  num_steps=diffusion_steps,
                  embedding_scale=embedding_scale).squeeze(0)
        
        # Split reference and style components
        s = s_pred[:, 128:]  # Style
        ref = s_pred[:, :128]  # Reference
        
        # Predict duration
        d = model.predictor.text_encoder(d_en, s, input_lengths, text_mask)
        x, _ = model.predictor.lstm(d)
        duration = model.predictor.duration_proj(x)
        duration = torch.sigmoid(duration).sum(axis=-1)
        pred_dur = torch.round(duration.squeeze()).clamp(min=1)
        
        # Create alignment matrix
        pred_aln_trg = torch.zeros(input_lengths, int(pred_dur.sum().data))
        c_frame = 0
        for i in range(pred_aln_trg.size(0)):
            pred_aln_trg[i, c_frame:c_frame + int(pred_dur[i].data)] = 1
            c_frame += int(pred_dur[i].data)
        
        # Generate prosody features
        en = (d.transpose(-1, -2) @ pred_aln_trg.unsqueeze(0).to(device))
        F0_pred, N_pred = model.predictor.F0Ntrain(en, s)
        
        # Generate waveform
        out = model.decoder((t_en @ pred_aln_trg.unsqueeze(0).to(device)), 
                          F0_pred, N_pred, ref.squeeze().unsqueeze(0))
        
    return out.squeeze().cpu().numpy()
```

Sources: [Demo/Inference_LJSpeech.ipynb:257-316]()

## Controlling Speech Characteristics

StyleTTS 2 allows controlling speech expressiveness through two main parameters:

1. **Diffusion Steps**: Controls diversity of the generated speech
2. **Embedding Scale**: Controls expressiveness of the speech

### Diffusion Steps

The `diffusion_steps` parameter controls how many steps the sampler takes. Higher values result in more diverse speech but slower synthesis:

| Diffusion Steps | Effect | RTF (Real-Time Factor) |
|-----------------|--------|------------------------|
| 5               | Basic synthesis, less diverse | ~0.1-0.2 |
| 10              | More diverse, natural synthesis | ~0.2-0.4 |
| 20+             | Highest diversity, slower synthesis | >0.4 |

### Embedding Scale

The `embedding_scale` parameter (classifier-free guidance scale) controls how strongly the style is conditioned on the input text:

| Embedding Scale | Effect |
|-----------------|--------|
| 1.0             | Normal expressiveness |
| 1.5-2.0         | More pronounced emotion and expressiveness |
| >2.0            | Exaggerated emotion (may sound unnatural) |

Example emotional synthesis:

```python
# Generate speech with different emotions
texts = {
    'Happy': "We are happy to invite you to join us on a journey...",
    'Sad': "I am sorry to say that we have suffered a severe setback...",
    'Angry': "The field of astronomy is a joke! Its theories are...",
    'Surprised': "I can't believe it! You mean to tell me that..."
}

for emotion, text in texts.items():
    noise = torch.randn(1,1,256).to(device)
    wav = inference(text, noise, diffusion_steps=10, embedding_scale=2)
    # Higher embedding_scale (2.0) for more pronounced emotion
```

Sources: [Demo/Inference_LJSpeech.ipynb:318-433]()

## Long-form Synthesis

For generating consistent long-form speech, StyleTTS 2 implements a convex combination approach to maintain style consistency across sentence boundaries.

### Long-form Generation Algorithm

```mermaid
flowchart TD
    text["Long Text Input"]
    split["Split into Sentences"]
    s_prev["Previous Style Vector"]
    s_new["New Style Vector"]
    s_combined["Combined Style Vector"]
    synth["Synthesize Audio"]
    concat["Concatenate Audio Segments"]
    output["Final Long-form Audio"]
    
    text --> split
    split --> |"For each sentence"| s_new
    s_prev --> |"alpha * s_prev"| s_combined
    s_new --> |"(1-alpha) * s_new"| s_combined
    s_combined --> synth
    synth --> concat
    synth --> |"Update"| s_prev
    concat --> output
```

### Implementation

The long-form inference function extends the basic inference function with style consistency:

```python
def LFinference(text, s_prev, noise, alpha=0.7, diffusion_steps=5, embedding_scale=1):
    # Text processing...
    
    with torch.no_grad():
        # Text and BERT encoding...
        
        # Generate style via diffusion
        s_pred = sampler(noise, 
              embedding=bert_dur[0].unsqueeze(0), num_steps=diffusion_steps,
              embedding_scale=embedding_scale).squeeze(0)
        
        if s_prev is not None:
            # Convex combination of previous and current style
            s_pred = alpha * s_prev + (1 - alpha) * s_pred
        
        # Continue with duration prediction, prosody generation, and waveform synthesis...
        
    return out.squeeze().cpu().numpy(), s_pred
```

For synthesis:

```python
sentences = passage.split('.')  # Split long text into sentences
wavs = []
s_prev = None
for text in sentences:
    if text.strip() == "": continue
    text += '.'  # Add period back
    noise = torch.randn(1,1,256).to(device)
    wav, s_prev = LFinference(text, s_prev, noise, alpha=0.7, 
                              diffusion_steps=10, embedding_scale=1.5)
    wavs.append(wav)
# Concatenate all sentence audios
final_audio = np.concatenate(wavs)
```

Key parameters:
- `alpha`: Weight for style consistency (higher values = more consistent style)
- `embedding_scale`: Controls expressiveness
- `diffusion_steps`: Controls diversity

Sources: [Demo/Inference_LJSpeech.ipynb:440-530]()

## Recommended Parameters and Best Practices

### Optimal Configuration

For single-speaker synthesis, these parameter values are recommended:

| Parameter | Short Utterances | Long-form |
|-----------|-----------------|-----------|
| Diffusion Steps | 5-10 | 5-10 |
| Embedding Scale | 1.0 | 1.0-1.5 |
| Alpha (for long-form) | N/A | 0.6-0.8 |

### Tips for Optimal Results

1. **Text Preprocessing**: Ensure proper punctuation in input text for better prosody
2. **Memory Usage**: Reduce `diffusion_steps` if encountering memory issues
3. **Speed-Quality Balance**: Use lower diffusion steps (5) for faster generation, higher steps (10+) for better quality
4. **Long-form Consistency**: Adjust `alpha` parameter based on desired consistency level

Sources: [Demo/Inference_LJSpeech.ipynb:318-433](), [README.md:72-76]()

## Common Issues

1. **High-pitched background noise**: This can occur due to numerical float differences in older GPUs. Use newer GPUs or CPU inference to mitigate this issue.

2. **Memory problems**: Lower diffusion steps or batch size if encountering out-of-memory errors.

3. **Non-English synthesis**: The default phonemizer is for English. For other languages, you may need a different phonemizer or pre-trained PL-BERT model.

Sources: [README.md:112-114]()

---

# Page: Multi-speaker Synthesis

# Multi-speaker Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains how to use StyleTTS 2 for multi-speaker speech synthesis. It covers the necessary components, configuration, and steps for generating speech with different voices using pre-trained multi-speaker models or fine-tuned models. For single-speaker synthesis, see [Single-speaker Synthesis](#5.1), and for adapting the system to new speakers, see [Fine-tuning](#4.3).

## Multi-speaker Architecture Overview

StyleTTS 2 supports multi-speaker synthesis through its style diffusion model architecture. The multi-speaker system extends the base architecture by incorporating speaker embeddings that allow the model to capture and reproduce speaker-specific characteristics.

### Multi-speaker System Architecture

```mermaid
flowchart TD
    subgraph "Multi-speaker Inference Pipeline"
        T["Text Input"] --> P["Phoneme Conversion"]
        P --> TE["Text Encoder"]
        TE --> DP["Duration Predictor"]
        
        R["Reference Audio"] --> SE["Speaker Encoder"]
        SE --> SD["Style Diffusion Model"]
        
        TE --> SD
        SD --> StyleEmb["Style Embedding"]
        
        DP --> LR["Length Regulator"]
        StyleEmb --> LR
        
        R --> F0E["F0 Extractor"]
        F0E --> F0P["F0 Predictor"]
        F0P --> D["Decoder"]
        
        LR --> D
        D --> W["Generated Waveform"]
    end
```

Sources: [README.md:96-103]()

The key difference between multi-speaker and single-speaker synthesis is the addition of a reference audio input path. The reference audio provides the model with a target voice to emulate during synthesis.

### Key Components for Multi-speaker Synthesis

```mermaid
classDiagram
    class SynthesisPipeline {
        +load_model()
        +get_style_vector()
        +inference()
    }
    
    class TextProcessor {
        +preprocess_text()
        +convert_to_phonemes()
    }
    
    class StyleDiffusion {
        +sample_from_diffusion()
        +generate_style_embedding()
    }
    
    class SpeakerEncoder {
        +extract_speaker_embedding()
    }
    
    class Decoder {
        +generate_waveform()
    }
    
    SynthesisPipeline --> TextProcessor: uses
    SynthesisPipeline --> StyleDiffusion: uses
    SynthesisPipeline --> SpeakerEncoder: uses
    SynthesisPipeline --> Decoder: uses
    
    note for SpeakerEncoder "Only used in\nmulti-speaker mode"
    note for StyleDiffusion "Architecture differs\nfor multi-speaker mode"
```

Sources: [README.md:62-64]()

## Setting Up Pre-trained Multi-speaker Models

StyleTTS 2 provides pre-trained multi-speaker models trained on the LibriTTS dataset. These models allow for zero-shot voice cloning, where the system can reproduce the voice of a speaker not seen during training by using a short reference audio clip.

### Required Downloads

1. Pre-trained model:
   - LibriTTS model: Available at [Hugging Face](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main)

2. Reference audio:
   - Download `reference_audio.zip` from the same repository
   - Unzip under the `demo` directory

Sources: [README.md:96-97](), [README.md:102-104]()

## Multi-speaker Inference Process

Multi-speaker synthesis requires a reference audio sample to capture the target voice characteristics. The synthesis process then generates speech with the content of the input text but in the style of the reference speaker.

### Basic Inference Steps

1. Load the pre-trained multi-speaker model
2. Provide input text to be synthesized
3. Select a reference audio file for the target voice
4. Generate style embeddings through the diffusion process 
5. Synthesize speech with the generated style

```mermaid
sequenceDiagram
    participant User
    participant Model as "StyleTTS2 Model"
    participant Text as "Text Processor"
    participant Style as "Style Diffusion"
    participant Speaker as "Speaker Encoder"
    participant Decoder as "Speech Decoder"
    
    User->>Model: Load pre-trained<br>multi-speaker model
    User->>Model: Provide input text
    User->>Model: Provide reference audio
    
    Model->>Text: Process text to phonemes
    Text->>Model: Return phoneme sequence
    
    Model->>Speaker: Extract speaker embedding<br>from reference audio
    Speaker->>Model: Return speaker embedding
    
    Model->>Style: Generate style embedding<br>via diffusion
    Style->>Model: Return style embedding
    
    Model->>Decoder: Generate speech waveform
    Decoder->>User: Return synthesized speech
```

Sources: [README.md:96]()

## Voice Cloning with Reference Audio

The multi-speaker system supports voice cloning through reference audio. This allows you to synthesize speech in the voice of any speaker by providing a short audio sample.

### Reference Audio Requirements

- Clean audio without background noise
- Single speaker sample
- Sufficient length (typically 3-10 seconds)
- Consistent with intended speaking style

The quality and characteristics of the reference audio significantly impact the cloning results. For optimal results, the reference audio should have similar acoustic properties to the training data.

Sources: [README.md:96-97]()

## Configuration for Multi-speaker Synthesis

When training or fine-tuning a multi-speaker model, ensure that the `multispeaker` parameter in the configuration file is set to `true`. This is critical as it affects the architecture of the denoiser component.

```yaml
# Important configuration for multi-speaker models
multispeaker: true
```

For data preparation, the training list format needs to include speaker information:
```
filename.wav|transcription|speaker
```

Sources: [README.md:56-57](), [README.md:62-64]()

## Common Issues and Troubleshooting

### Voice Similarity Issues

If the synthesized voice doesn't match the reference audio well:
- Try different reference audio samples
- Ensure the reference audio is clean and representative
- Check that the reference audio is properly processed by the model

### High-pitched Background Noise

This issue can occur due to numerical float differences in older GPUs:
- Use more modern GPUs for inference
- Alternatively, perform inference on CPU

Sources: [README.md:112-113]()

### License Considerations

When using pre-trained models for voice cloning:
- Inform listeners that speech samples are synthesized unless you have permission to use the voice
- Only clone voices whose speakers have granted permission
- Publicly announce that voices are synthesized if you don't have permission

Sources: [README.md:109-110](), [README.md:121-125]()

## Practical Example

For a complete demonstration of multi-speaker synthesis, refer to the Jupyter notebook:
- [Inference_LibriTTS.ipynb](https://github.com/yl4579/StyleTTS2/blob/main/Demo/Inference_LibriTTS.ipynb) 
- Google Colab demo: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Demo_LibriTTS.ipynb)

These resources provide step-by-step examples of multi-speaker synthesis using the pre-trained LibriTTS model.

Sources: [README.md:96](), [README.md:102-104]()

---

# Page: Long-form Synthesis

# Long-form Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo/Inference_LJSpeech.ipynb](Demo/Inference_LJSpeech.ipynb)

</details>



## Purpose and Scope

This document details the long-form synthesis capabilities of StyleTTS 2, specifically focusing on generating coherent and consistent speech for longer passages of text. While standard text-to-speech approaches work well for short utterances, they often struggle with maintaining consistent style, prosody, and character across longer content. The long-form synthesis feature addresses this challenge by implementing a specialized algorithm that preserves stylistic consistency between connected sentences.

For basic single-sentence synthesis, see [Single-speaker Synthesis](#5.1).

## Overview of Long-form Synthesis

Long-form speech synthesis in StyleTTS 2 uses a style persistence approach that maintains consistency across sentence boundaries while still allowing for natural prosodic variation. This creates more natural-sounding extended passages without the jarring style shifts that can occur when sentences are processed independently.

```mermaid
flowchart TD
    subgraph "Long-form Synthesis Process"
        A["Text Passage"] --> B["Split into Sentences"]
        B --> C["Process First Sentence"]
        C --> D["Generate Initial Style Vector"]
        D --> E["Synthesize First Segment"]
        E --> F["Process Next Sentence"]
        F --> G["Generate New Style Vector"]
        G --> H["Apply Style Persistence"]
        H --> I["Synthesize Next Segment"]
        I --> J{"More Sentences?"}
        J -->|"Yes"| F
        J -->|"No"| K["Concatenate Audio Segments"]
        K --> L["Final Long-form Audio"]
    end
```

Sources: [Demo/Inference_LJSpeech.ipynb:441-443](), [Demo/Inference_LJSpeech.ipynb:520-529]()

## Style Persistence Algorithm

The core of StyleTTS 2's long-form synthesis is the style persistence algorithm, which uses a convex combination of consecutive style vectors to ensure smooth style transitions between sentences.

```mermaid
flowchart LR
    subgraph "Style Persistence Algorithm"
        direction LR
        A["Previous Style Vector (s_prev)"] --> C
        B["Current Generated Style (s_new)"] --> C
        C["s = α × s_prev + (1-α) × s_new"] --> D["Style Vector for Current Sentence"]
        E["Alpha Parameter\n(0.0-1.0)"] --> C
    end
```

The alpha parameter controls the degree of style persistence:
- α = 0: No persistence (each sentence has independent style)
- α = 1: Complete persistence (all sentences use initial style)
- α = 0.7: Recommended value that maintains consistency while allowing natural variation

Sources: [Demo/Inference_LJSpeech.ipynb:461-511](), [Demo/Inference_LJSpeech.ipynb:484-486]()

## Implementation Details

The long-form synthesis in StyleTTS 2 is implemented through a modified inference function that maintains style continuity:

### LFinference Function

The `LFinference` function extends the regular inference process with style persistence:

```mermaid
classDiagram
    class LFinference {
        +text: String
        +s_prev: Tensor
        +noise: Tensor
        +alpha: Float
        +diffusion_steps: Int
        +embedding_scale: Float
        +Returns: audio_output, new_style_vector
    }
    note for LFinference "Key parameter alpha controls\nstyle persistence between sentences"
```

Key steps in the LFinference function:
1. Process text input (phonemization, tokenization)
2. Generate text encodings and BERT embeddings
3. Generate style vector using diffusion process
4. Apply style persistence if previous style exists
5. Generate duration predictions and alignments
6. Predict F0 (pitch) and energy
7. Generate and return audio output and updated style vector

Sources: [Demo/Inference_LJSpeech.ipynb:461-511]()

## Long-form Synthesis Workflow

The complete workflow for generating long-form speech involves:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessor as "Text Preprocessor"
    participant StyleTTS2 as "StyleTTS 2 System"
    participant Synth as "LFinference"
    participant Audio as "Audio Output"
    
    User->>Preprocessor: Input long text passage
    Preprocessor->>Preprocessor: Split into sentences
    Preprocessor->>StyleTTS2: Initialize s_prev = None
    loop For each sentence
        StyleTTS2->>Synth: Process with current s_prev
        Synth->>Synth: Generate new style with diffusion
        Synth->>Synth: Apply style persistence
        Synth->>StyleTTS2: Return audio and updated s_prev
        StyleTTS2->>Audio: Store audio segment
    end
    Audio->>User: Concatenated audio segments
```

Sources: [Demo/Inference_LJSpeech.ipynb:520-529]()

## Implementation Code Structure

The core implementation of long-form synthesis consists of:

1. The `LFinference` function that processes individual sentences while maintaining style persistence
2. A sentence-splitting routine that breaks the input text into manageable segments
3. A sequential processing loop that maintains style consistency across segments

The key difference between regular inference and long-form inference is the style persistence mechanism:

```python
# Style persistence mechanism in LFinference
if s_prev is not None:
    # convex combination of previous and current style
    s_pred = alpha * s_prev + (1 - alpha) * s_pred
```

Sources: [Demo/Inference_LJSpeech.ipynb:484-486]()

## Using Long-form Synthesis

To generate long-form speech with StyleTTS 2:

1. Split your text passage into sentences
2. Initialize style vector to None
3. Process each sentence sequentially, passing the previously generated style vector
4. Concatenate the resulting audio segments

Example code structure:
```python
sentences = passage.split('.') # Split by period
wavs = []
s_prev = None  # Initial style is None
for text in sentences:
    if text.strip() == "": continue
    text += '.'  # Re-add period
    noise = torch.randn(1,1,256).to(device)
    wav, s_prev = LFinference(text, s_prev, noise, alpha=0.7)
    wavs.append(wav)
# Combined audio is the concatenation of all segments
combined_audio = np.concatenate(wavs)
```

Sources: [Demo/Inference_LJSpeech.ipynb:520-529]()

## Parameters and Tuning

The key parameters for long-form synthesis are:

| Parameter | Description | Typical Values | Effect |
|---|---|---|---|
| `alpha` | Style persistence weight | 0.7 | Higher values maintain more consistent style across sentences |
| `diffusion_steps` | Number of diffusion steps | 5-10 | Higher values give more variation but slower generation |
| `embedding_scale` | Classifier-free guidance scale | 1.0-2.0 | Higher values create more expressive, text-aligned style |

Sources: [Demo/Inference_LJSpeech.ipynb:527]()

## Technical Considerations

When implementing long-form synthesis, consider the following:

1. **Sentence Segmentation**: The simple period-based splitting works for basic cases, but complex texts may require more sophisticated NLP-based sentence segmentation.

2. **Style Persistence Balance**: The alpha parameter (0.7 by default) balances consistency with variation. Adjust based on your specific needs:
   - Lower values (0.3-0.5): More variation between sentences, useful for dialogues with emotion changes
   - Higher values (0.8-0.9): Very consistent style, better for monotone narration

3. **Memory Usage**: Long passages processed all at once can consume significant memory. Consider processing in batches of paragraphs for very long content.

4. **Paragraph Boundaries**: For natural-sounding pauses between paragraphs, consider resetting the style vector (s_prev = None) at paragraph boundaries.

5. **Sentence-level Controls**: For more granular control, you can vary the alpha and embedding_scale parameters for different sentences based on content needs.

Sources: [Demo/Inference_LJSpeech.ipynb:461-511](), [Demo/Inference_LJSpeech.ipynb:520-529]()

## Example Long-form Generation

The demonstration notebook includes an example of long-form synthesis with a passage about fruit marketing, showing how the algorithm maintains consistent style across multiple sentences while still allowing for natural prosodic variation.

The passage is split into individual sentences, processed sequentially with style persistence (alpha=0.7), and the resulting audio segments are concatenated to form a coherent long-form speech output.

Sources: [Demo/Inference_LJSpeech.ipynb:451-452](), [Demo/Inference_LJSpeech.ipynb:520-529]()

## Conclusion

StyleTTS 2's long-form synthesis capabilities enable the generation of extended speech content with consistent style and natural prosody. By implementing a style persistence mechanism that creates a weighted blend of consecutive sentence styles, the system produces high-quality long-form speech without the jarring style shifts that often plague concatenative approaches.

The key innovation is the algorithm's ability to maintain consistency while still allowing for appropriate prosodic variation, resulting in more natural and engaging long-form speech synthesis.

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/OOD_texts.txt](Data/OOD_texts.txt)
- [Data/train_list.txt](Data/train_list.txt)
- [Data/val_list.txt](Data/val_list.txt)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document explains how to prepare data for training and fine-tuning StyleTTS 2 models. Proper data preparation is essential for achieving high-quality speech synthesis. For information about training procedures, see [Training Pipeline](#4).

## Overview

Data preparation for StyleTTS 2 involves organizing audio files, creating properly formatted data lists, and configuring parameters to ensure successful model training. The system supports both single-speaker and multi-speaker datasets with specific format requirements.

## Dataset Requirements

### Supported Datasets

StyleTTS 2 has been tested with the following datasets:

- **LJSpeech**: A single-speaker dataset consisting of 13,100 short audio clips with a total duration of approximately 24 hours
- **LibriTTS**: A multi-speaker dataset derived from LibriSpeech, containing 585 hours of speech data from 2,456 speakers
- **VCTK**: A multi-speaker dataset with 109 speakers

Custom datasets can also be used as long as they follow the required format.

### Audio Format Requirements

All audio data must meet these specifications:

- **Sample rate**: 24 kHz (required for pre-trained text aligner and pitch extractor)
- **Format**: WAV files
- **Duration**: Variable, but consider `max_len` setting in configuration to avoid memory issues

### Dataset Preparation Steps

1. Download and extract the dataset to your data folder
2. Upsample audio files to 24 kHz if they're not already in this format
3. For LibriTTS, combine train-clean-360 with train-clean-100 and rename the folder to train-clean-460

## Data List Format

StyleTTS 2 requires specific data list files for training and validation.

### Format Specification

Each line in the data list file must follow this format:

```
filename.wav|transcription|speaker
```

Where:
- `filename.wav`: Path to the audio file
- `transcription`: Text transcription of the audio
- `speaker`: Speaker identifier (critical for multi-speaker models)

For example:

```
LJSpeech/wavs/LJ001-0001.wav|Printing, in the only sense with which we are at present concerned, differs from most if not from all the arts and crafts represented in the Exhibition|LJ
```

For multi-speaker models, the speaker identifier is essential as it allows the model to sample reference audio for style diffusion model training.

Sources: [README.md:56-56]()

### Creating Data Lists

You need to create two main data lists:
- **Training list**: Contains the majority of your dataset
- **Validation list**: Contains a small subset for validation during training

See `Data/val_list.txt` for an example of a properly formatted data list.

## Out-of-Distribution (OOD) Data

OOD data is used for SLM (Speech Language Model) adversarial training in the second stage of training.

### Format

OOD data follows this specific format:
```
filepath|phonetic_transcription|speaker_id
```

Example from OOD_texts.txt:
```
LibriTTS/train-clean-360/3072/155948/3072_155948_000007_000011.wav|ʌv kˈoːɹs bˈɑːksɪŋ ʃˌʊd biː ɛŋkˈɜːɹɪdʒd ɪnðɪ ˈɑːɹmi ænd nˈeɪvi.|1037
```

Sources: [Data/OOD_texts.txt:1-106]()

### Configuration

The path to the OOD data file and related settings are specified in `config.yml`:

```yaml
OOD_data: ./Data/OOD_texts.txt  # Path to OOD texts
min_length: 50                  # Minimum length for OOD texts
```

Sources: [README.md:60-62]()

## Configuration Parameters

The following parameters in `config.yml` affect data processing:

| Parameter | Description |
|-----------|-------------|
| `OOD_data` | Path to out-of-distribution texts for SLM adversarial training |
| `min_length` | Minimum length of OOD texts for training |
| `max_len` | Maximum length of audio in frames (1 frame ≈ 0.0125 seconds at 24 kHz) |
| `multispeaker` | Set to true for multi-speaker models |
| `batch_percentage` | Controls batch size to avoid out-of-memory issues during SLM adversarial training |

Sources: [README.md:60-64]()

## Data Preparation Workflow

### Data Preparation Process

```mermaid
graph TD
    A["Download Dataset"] --> B["Extract Dataset"]
    B --> C["Upsample Audio to 24kHz"]
    C --> D["Organize Dataset Files"]
    D --> E["Create Data Lists"]
    E --> F["Format: filename.wav|transcription|speaker"]
    
    G["Prepare OOD Texts"] --> H["Format: filepath|phonetic_transcription|speaker_id"]
    H --> I["Configure in config.yml"]
    
    F --> J["Validate Data Format"]
    I --> J
    J --> K["Ready for Training"]
```

Sources: [README.md:42-43](), [README.md:56-56]()

### Data Processing Components

```mermaid
graph TD
    subgraph "Data Sources"
        A1["Audio Files (.wav)"]
        A2["Transcriptions"]
        A3["Speaker Information"]
        A4["OOD Texts"]
    end
    
    subgraph "Pre-trained Components"
        B1["Text Aligner (ASR)"]
        B2["Pitch Extractor (JDC)"]
        B3["PL-BERT Model"]
    end
    
    subgraph "Processing"
        C1["Text Alignment"]
        C2["Pitch Extraction"]
        C3["BERT Encoding"]
    end
    
    subgraph "Training Data"
        D1["Training List"]
        D2["Validation List"]
        D3["OOD Configuration"]
    end
    
    A1 --> C1
    A1 --> C2
    A2 --> C3
    A3 --> D1
    A4 --> D3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    
    C1 --> D1
    C2 --> D1
    C3 --> D1
    
    C1 --> D2
    C2 --> D2
    C3 --> D2
    
    D1 --> E["Training Process"]
    D2 --> E
    D3 --> E
```

Sources: [README.md:67-70]()

## Pre-trained Components

StyleTTS 2 uses several pre-trained models that process the prepared data:

### Text Aligner (ASR)

- Located in `Utils/ASR` folder
- Pre-trained on English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpus
- Generally works for most languages without fine-tuning
- Used to align text with audio during training

### Pitch Extractor (JDC)

- Located in `Utils/JDC` folder
- Pre-trained on English (LibriTTS) corpus
- Works for other languages as pitch (F0) is language-independent
- Used to extract pitch information from audio

### Language Model (PL-BERT)

- Located in `Utils/PLBERT` folder
- Pre-trained on English (Wikipedia) corpus
- May require training for other languages
- A multilingual PL-BERT is available that supports 14 languages

Sources: [README.md:67-70]()

## Code Entities for Data Preparation

```mermaid
graph TD
    subgraph "Data Preparation Files"
        DF1["Data/val_list.txt"] 
        DF2["Data/OOD_texts.txt"]
        DF3["Configs/config.yml"]
    end
    
    subgraph "Pre-trained Model Files"
        PM1["Utils/ASR/*"]
        PM2["Utils/JDC/*"]
        PM3["Utils/PLBERT/*"]
    end
    
    subgraph "Training Scripts"
        TS1["train_first.py"]
        TS2["train_second.py"]
        TS3["train_finetune.py"]
    end
    
    DF1 -->|"Validation data"| TS1
    DF1 -->|"Validation data"| TS2
    DF1 -->|"Validation data"| TS3
    
    DF2 -->|"OOD texts"| TS2
    
    DF3 -->|"Configuration"| TS1
    DF3 -->|"Configuration"| TS2
    DF3 -->|"Configuration"| TS3
    
    PM1 -->|"Text alignment"| TS1
    PM1 -->|"Text alignment"| TS2
    PM1 -->|"Text alignment"| TS3
    
    PM2 -->|"Pitch extraction"| TS1
    PM2 -->|"Pitch extraction"| TS2
    PM2 -->|"Pitch extraction"| TS3
    
    PM3 -->|"Text encoding"| TS1
    PM3 -->|"Text encoding"| TS2
    PM3 -->|"Text encoding"| TS3
```

Sources: [README.md:46-52](), [README.md:67-70]()

## Data Configuration Parameters Mapping

```mermaid
graph LR
    subgraph "Configuration Parameters"
        CP1["Dataset Path"]
        CP2["OOD Text Data"]
        CP3["Audio Length"]
        CP4["Speaker Model Type"]
        CP5["Batch Parameters"]
    end
    
    subgraph "config.yml Fields"
        CF1["data_path"]
        CF2["OOD_data"]
        CF3["min_length"]
        CF4["max_len"]
        CF5["multispeaker"]
        CF6["batch_percentage"]
        CF7["batch_size"]
    end
    
    CP1 --> CF1
    CP2 --> CF2
    CP2 --> CF3
    CP3 --> CF4
    CP4 --> CF5
    CP5 --> CF6
    CP5 --> CF7
```

Sources: [README.md:60-64]()

## Non-English Dataset Considerations

When preparing non-English datasets, consider:

1. The text aligner (ASR) generally works for most languages without fine-tuning
2. The pitch extractor should work for any language as pitch is language-independent
3. For the language model:
   - Use the pre-trained multilingual PL-BERT that supports 14 languages, or
   - Train a language-specific PL-BERT model for other languages

Sources: [README.md:75]()

## Common Issues and Solutions

### Memory Issues

- If encountering out-of-memory errors, reduce `batch_size` or `max_len` in config.yml
- For SLM adversarial training, reduce `batch_percentage` to handle memory constraints

### Batch Size Considerations

- For the first stage training, avoid using mixed precision with small batch sizes as it can cause NaN loss values
- Recommended batch size is 16 for most scenarios

### Non-English Datasets

- Use the multilingual PL-BERT that supports 14 languages
- For other languages, train a language-specific PL-BERT model

Sources: [README.md:73-75]()

## Fine-tuning Data Preparation

When fine-tuning StyleTTS 2 on new speakers, you need:

1. Prepare audio data from the target speaker (about 1 hour of speech data is recommended)
2. Create a data list in the same format: `filename.wav|transcription|speaker`
3. Use the `config_ft.yml` file instead of the standard configuration
4. Make sure the pre-trained model checkpoint is available

Sources: [README.md:78-87]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configs/config.yml](Configs/config.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document explains the configuration system in StyleTTS 2, detailing how to configure the model for different training scenarios and inference. It covers the structure of configuration files, important parameters, and recommendations for common use cases.

For information about the model architecture itself, see [System Architecture](#3).

## Configuration File Overview

StyleTTS 2 uses YAML configuration files to define all aspects of model training and inference. The main configuration files are:

1. `config.yml` - For training from scratch
2. `config_ft.yml` - For fine-tuning pre-trained models

These files define parameters for data processing, model architecture, training procedures, loss functions, and optimization settings.

```mermaid
graph TD
    subgraph "Configuration System"
        config["config.yml<br>Main Configuration"]
        config_ft["config_ft.yml<br>Fine-tuning Configuration"]
        
        subgraph "Main Configuration Sections"
            train_params["Training Parameters<br>(epochs, batch_size, etc)"]
            path_params["Paths<br>(logs, models, data)"]
            data_params["Data Parameters<br>(train/val data, OOD data)"]
            preprocess["Preprocessing Parameters<br>(sampling rate, mel specs)"]
            model["Model Parameters<br>(dimensions, architecture)"]
            loss["Loss Parameters<br>(loss weights, schedules)"]
            optim["Optimizer Parameters<br>(learning rates)"]
            slmadv["SLM Adversarial Parameters<br>(batch handling, gradient control)"]
        end
        
        config --> train_params & path_params & data_params & preprocess & model & loss & optim & slmadv
        config_ft --> train_params & path_params & data_params & preprocess & model & loss & optim & slmadv
    end
```

Sources: [Configs/config.yml](), [README.md:58-64]()

## Configuration File Structure

The configuration file is organized into logical sections, each controlling different aspects of the model:

```mermaid
classDiagram
    class StyleTTS2Config {
        +Top Level Parameters
        +data_params
        +preprocess_params
        +model_params
        +loss_params
        +optimizer_params
        +slmadv_params
    }
    
    class TopLevelParams {
        +log_dir: str
        +first_stage_path: str
        +save_freq: int
        +log_interval: int
        +device: str
        +epochs_1st: int
        +epochs_2nd: int
        +batch_size: int
        +max_len: int
    }
    
    class DataParams {
        +train_data: str
        +val_data: str
        +root_path: str
        +OOD_data: str
        +min_length: int
    }
    
    class PreprocessParams {
        +sr: int
        +spect_params: dict
    }
    
    class ModelParams {
        +multispeaker: bool
        +dim_in: int
        +hidden_dim: int
        +max_conv_dim: int
        +style_dim: int
        +decoder: dict
        +slm: dict
        +diffusion: dict
    }
    
    class LossParams {
        +lambda_mel: float
        +lambda_gen: float
        +lambda_slm: float
        +lambda_mono: float
        +lambda_s2s: float
        +TMA_epoch: int
        +lambda_F0: float
        +lambda_norm: float
        +lambda_dur: float
        +lambda_ce: float
        +lambda_sty: float
        +lambda_diff: float
        +diff_epoch: int
        +joint_epoch: int
    }
    
    class OptimizerParams {
        +lr: float
        +bert_lr: float
        +ft_lr: float
    }
    
    class SLMAdvParams {
        +min_len: int
        +max_len: int
        +batch_percentage: float
        +iter: int
        +thresh: int
        +scale: float
        +sig: float
    }
    
    StyleTTS2Config --> TopLevelParams
    StyleTTS2Config --> DataParams
    StyleTTS2Config --> PreprocessParams
    StyleTTS2Config --> ModelParams
    StyleTTS2Config --> LossParams
    StyleTTS2Config --> OptimizerParams
    StyleTTS2Config --> SLMAdvParams
```

Sources: [Configs/config.yml:1-116]()

## Key Configuration Parameters

### Top-Level Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `log_dir` | Directory to save model checkpoints and logs | "Models/LJSpeech" |
| `first_stage_path` | Path to save first stage model | "first_stage.pth" |
| `save_freq` | Save model every N epochs | 2 |
| `log_interval` | Log training metrics every N iterations | 10 |
| `device` | Device to use for training | "cuda" |
| `epochs_1st` | Number of epochs for first stage training | 200 |
| `epochs_2nd` | Number of epochs for second stage training | 100 |
| `batch_size` | Batch size for training | 16 |
| `max_len` | Maximum number of frames for training | 400 |
| `pretrained_model` | Path to pretrained model | "" |

Sources: [Configs/config.yml:1-12]()

### Data Parameters

The `data_params` section configures data paths and preprocessing settings:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `train_data` | Path to training data list file | "Data/train_list.txt" |
| `val_data` | Path to validation data list file | "Data/val_list.txt" |
| `root_path` | Root directory for audio files | "/local/LJSpeech-1.1/wavs" |
| `OOD_data` | Path to out-of-distribution texts for SLM training | "Data/OOD_texts.txt" |
| `min_length` | Minimum text length for OOD samples | 50 |

**Note:** Data list files should follow the format: `filename.wav|transcription|speaker`

Sources: [Configs/config.yml:19-24](), [README.md:56-56](), [README.md:60-60]()

### Preprocessing Parameters

The `preprocess_params` section defines audio processing settings:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sr` | Sampling rate for audio processing | 24000 |
| `spect_params.n_fft` | FFT size for spectrogram | 2048 |
| `spect_params.win_length` | Window length for spectrogram | 1200 |
| `spect_params.hop_length` | Hop length for spectrogram | 300 |

Sources: [Configs/config.yml:26-31]()

### Model Parameters

The `model_params` section defines the model architecture:

```mermaid
graph TD
    subgraph "model_params Configuration"
        direction LR
        main["Main Model Parameters"]
        
        subgraph "Decoder Options"
            decoder["decoder"]
            decoder_type["type: 'istftnet' or 'hifigan'"]
            decoder_params["Architecture Parameters"]
        end
        
        subgraph "SLM Configuration"
            slm["slm"]
            slm_model["model: 'microsoft/wavlm-base-plus'"]
            slm_params["SLM Parameters"]
        end
        
        subgraph "Style Diffusion Configuration"
            diffusion["diffusion"]
            diff_transformer["transformer"]
            diff_dist["dist"]
        end
        
        main --> multispeaker["multispeaker: true/false"]
        main --> dimensions["dim_in, hidden_dim, max_conv_dim"]
        main --> tokens["n_token, max_dur, style_dim"]
        
        main --> decoder
        decoder --> decoder_type
        decoder --> decoder_params
        
        main --> slm
        slm --> slm_model
        slm --> slm_params
        
        main --> diffusion
        diffusion --> diff_transformer
        diffusion --> diff_dist
    end
```

Key model parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `multispeaker` | Enable multi-speaker mode | false |
| `dim_in` | Input dimension | 64 |
| `hidden_dim` | Hidden dimension | 512 |
| `max_conv_dim` | Maximum convolution dimension | 512 |
| `n_token` | Number of phoneme tokens | 178 |
| `max_dur` | Maximum duration of a phoneme | 50 |
| `style_dim` | Style vector dimension | 128 |

Sources: [Configs/config.yml:33-83](), [README.md:62-62]()

#### Decoder Configuration

The decoder can be configured as either `istftnet` or `hifigan`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `decoder.type` | Decoder type | "istftnet" |
| `decoder.resblock_kernel_sizes` | Kernel sizes for residual blocks | [3,7,11] |
| `decoder.upsample_rates` | Upsampling rates | [10, 6] |
| `decoder.upsample_initial_channel` | Initial channels for upsampling | 512 |

Sources: [Configs/config.yml:49-57]()

#### SLM Configuration

Configure the Speech Language Model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `slm.model` | Pretrained SLM model | "microsoft/wavlm-base-plus" |
| `slm.sr` | SLM sampling rate | 16000 |
| `slm.hidden` | SLM hidden dimension | 768 |
| `slm.nlayers` | Number of SLM layers | 13 |

Sources: [Configs/config.yml:60-65]()

#### Style Diffusion Configuration

Configure the style diffusion model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `diffusion.embedding_mask_proba` | Embedding mask probability | 0.1 |
| `diffusion.transformer.num_layers` | Number of transformer layers | 3 |
| `diffusion.transformer.num_heads` | Number of attention heads | 8 |
| `diffusion.dist.sigma_data` | Sigma data value | 0.2 |
| `diffusion.dist.estimate_sigma_data` | Estimate sigma data from batch | true |

Sources: [Configs/config.yml:68-82]()

### Loss Parameters

The `loss_params` section controls loss weights and training stages:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lambda_mel` | Weight for mel reconstruction loss | 5.0 |
| `lambda_gen` | Weight for generator loss | 1.0 |
| `lambda_slm` | Weight for SLM feature matching loss | 1.0 |
| `lambda_mono` | Weight for monotonic alignment loss | 1.0 |
| `TMA_epoch` | TMA starting epoch (1st stage) | 50 |
| `lambda_F0` | Weight for F0 reconstruction loss | 1.0 |
| `lambda_sty` | Weight for style reconstruction loss | 1.0 |
| `diff_epoch` | Style diffusion starting epoch (2nd stage) | 20 |
| `joint_epoch` | Joint training starting epoch (2nd stage) | 50 |

Sources: [Configs/config.yml:84-102]()

### Optimizer Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `lr` | General learning rate | 0.0001 |
| `bert_lr` | Learning rate for PLBERT | 0.00001 |
| `ft_lr` | Learning rate for acoustic modules | 0.00001 |

Sources: [Configs/config.yml:103-106]()

### SLM Adversarial Training Parameters

The `slmadv_params` section controls the SLM adversarial training:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_len` | Minimum length of samples | 400 |
| `max_len` | Maximum length of samples | 500 |
| `batch_percentage` | Batch size percentage to prevent OOM | 0.5 |
| `iter` | Update discriminator every N generator updates | 10 |
| `thresh` | Gradient norm threshold for scaling | 5 |
| `scale` | Gradient scaling factor | 0.01 |
| `sig` | Sigma for differentiable duration modeling | 1.5 |

Sources: [Configs/config.yml:108-116](), [README.md:64-64]()

## Configuration in the Training Pipeline

The configuration file is used in the training pipeline in the following way:

```mermaid
flowchart TD
    config["config.yml"]
    
    subgraph "First Stage Training"
        train_first["train_first.py"]
        first_stage["Model Checkpoint:
        epoch_1st_XXXXX.pth"]
    end
    
    subgraph "Second Stage Training"
        train_second["train_second.py"]
        second_stage["Model Checkpoint:
        epoch_2nd_XXXXX.pth"]
    end
    
    subgraph "Fine-tuning"
        config_ft["config_ft.yml"]
        train_finetune["train_finetune.py"]
        finetune_model["Fine-tuned Model"]
    end
    
    config --> train_first
    train_first --> first_stage
    
    config --> train_second
    first_stage --> train_second
    train_second --> second_stage
    
    config_ft --> train_finetune
    second_stage --> train_finetune
    train_finetune --> finetune_model
```

Sources: [README.md:46-54](), [README.md:77-87]()

## Configuration for Different Use Cases

### Single-Speaker Configuration

For training a single-speaker model (e.g., LJSpeech):

```yaml
log_dir: "Models/LJSpeech"
data_params:
  root_path: "/path/to/LJSpeech-1.1/wavs"
model_params:
  multispeaker: false
```

Sources: [Configs/config.yml:1-1](), [Configs/config.yml:22-22](), [Configs/config.yml:34-34]()

### Multi-Speaker Configuration

For training a multi-speaker model (e.g., LibriTTS):

```yaml
log_dir: "Models/LibriTTS"
data_params:
  root_path: "/path/to/LibriTTS/train-clean-460"
model_params:
  multispeaker: true
```

Sources: [README.md:62-62]()

### Fine-tuning Configuration

Key considerations for fine-tuning configuration:

```yaml
pretrained_model: "path/to/pretrained_model.pth"
second_stage_load_pretrained: true
load_only_params: false  # set to true if you don't want to load epoch numbers and optimizer parameters
epochs_1st: 0  # skip first stage training
epochs_2nd: 50  # fine-tuning epochs
```

The fine-tuning configuration file `config_ft.yml` typically uses fewer epochs and smaller learning rates.

Sources: [README.md:81-82](), [Configs/config.yml:7-12]()

## Common Configuration Issues and Solutions

### Memory-Related Issues

| Issue | Solution |
|-------|----------|
| Out of memory during training | Reduce `batch_size` or `max_len` |
| Out of memory after `joint_epoch` | Increase `joint_epoch` beyond `epochs_2nd` to skip SLM adversarial training |
| Out of memory during SLM adversarial training | Reduce `batch_percentage` in `slmadv_params` |

Sources: [README.md:64-64](), [README.md:73-74](), [README.md:93-93]()

### Training Issues

| Issue | Solution |
|-------|----------|
| Loss becomes NaN in first stage | Avoid using mixed precision; ensure batch size is > 16 |
| Loss becomes NaN in second stage | Try different batch sizes (recommended: 16) |
| Non-English dataset | Use a pre-trained [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) |

Sources: [README.md:73-75]()

### Inference Issues

| Issue | Solution |
|-------|----------|
| High-pitched background noise | Use more modern GPUs or CPU for inference |

Sources: [README.md:112-112]()

## Relationship to Other System Components

The configuration system directly influences all components of the StyleTTS 2 architecture:

```mermaid
graph TD
    config["Configuration System<br>config.yml"]
    
    subgraph "StyleTTS 2 Components"
        text["Text Processing"]
        encoder["Text Encoder"]
        plbert["PL-BERT"]
        diffusion["Style Diffusion"]
        duration["Duration Predictor"]
        f0["F0 Predictor"]
        decoder["Speech Decoder"]
        slm["SLM Discriminator"]
    end
    
    config --> text
    config --> encoder
    config --> plbert
    config --> diffusion
    config --> duration
    config --> f0
    config --> decoder
    config --> slm
    
    subgraph "Configuration Sections"
        model_params["model_params"]
        loss_params["loss_params"]
        optim_params["optimizer_params"]
        slmadv_params["slmadv_params"]
    end
    
    config --> model_params
    config --> loss_params
    config --> optim_params
    config --> slmadv_params
```

Sources: [Configs/config.yml:33-83](), [Configs/config.yml:84-102](), [Configs/config.yml:103-106](), [Configs/config.yml:108-116]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed information about the pre-trained models available for StyleTTS 2, including utility components and complete TTS models. It covers how to obtain, load, and use these models for speech synthesis, as well as information about fine-tuning them for new speakers.

For information about training your own models from scratch, see [Training Pipeline](#4).

## Overview of Pre-trained Models

StyleTTS 2 provides several pre-trained models that can be used directly for high-quality speech synthesis. These include both utility components that support the TTS pipeline and complete end-to-end models.

```mermaid
flowchart TD
    subgraph "Complete Pre-trained Models"
        LJSpeech["LJSpeech Model\n(Single Speaker)"]
        LibriTTS["LibriTTS Model\n(Multi Speaker)"]
    end
    
    subgraph "Utility Pre-trained Components"
        ASR["Text Aligner (ASR)\nfor phoneme alignment"]
        JDC["Pitch Extractor (JDC)\nfor F0 estimation"]
        PLBERT["PL-BERT\nfor linguistic encoding"]
    end
    
    subgraph "Usage Scenarios"
        Inference["Direct Inference"]
        Finetune["Fine-tuning for new speakers"]
    end
    
    LJSpeech --> Inference
    LibriTTS --> Inference
    LibriTTS --> Finetune
    
    ASR --> LJSpeech
    ASR --> LibriTTS
    JDC --> LJSpeech
    JDC --> LibriTTS
    PLBERT --> LJSpeech
    PLBERT --> LibriTTS
```

Sources: [README.md:66-70](), [README.md:96-102]()

## Utility Pre-trained Components

StyleTTS 2 incorporates three crucial pre-trained utility models that handle specific aspects of the TTS pipeline:

```mermaid
classDiagram
    class TextAligner {
        ASR-based model
        Maps text to phoneme timings
        Pre-trained on English, Japanese, Chinese
        Located in Utils/ASR/
    }
    
    class PitchExtractor {
        JDC-based model
        Extracts F0 contours
        Pre-trained on English
        Located in Utils/JDC/
    }
    
    class PLBERTModel {
        Linguistic encoder
        Pre-trained on English Wikipedia
        Located in Utils/PLBERT/
        Alternative: multilingual-pl-bert
    }
    
    TextAligner -- PitchExtractor: used together in
    PitchExtractor -- PLBERTModel: StyleTTS2 pipeline
```

Sources: [README.md:66-70]()

### Text Aligner (ASR)

The text aligner is a pre-trained ASR model that performs phoneme-level alignment. It maps input text to time-aligned phoneme sequences.

- **Location**: `Utils/ASR/`
- **Pre-trained on**: English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpus
- **Cross-lingual capability**: Works well for most languages without fine-tuning
- **Alternative**: Train your own text aligner using [yl4579/AuxiliaryASR](https://github.com/yl4579/AuxiliaryASR)

Sources: [README.md:68]()

### Pitch Extractor (JDC)

The pitch extractor is a pre-trained model that extracts fundamental frequency (F0) contours from speech.

- **Location**: `Utils/JDC/`
- **Pre-trained on**: English (LibriTTS) corpus
- **Cross-lingual capability**: Works well for other languages as F0 is language-independent
- **Limitations**: May not work optimally for singing voices
- **Alternative**: Train your own pitch extractor using [yl4579/PitchExtractor](https://github.com/yl4579/PitchExtractor)

Sources: [README.md:69]()

### PL-BERT Model

The PL-BERT model is a linguistic feature encoder that provides rich contextual embeddings for the input text.

- **Location**: `Utils/PLBERT/`
- **Pre-trained on**: English (Wikipedia) corpus
- **Cross-lingual capability**: Limited to English
- **Alternatives**:
  - Train your own PL-BERT for different languages using [yl4579/PL-BERT](https://github.com/yl4579/PL-BERT)
  - Use [multilingual PL-BERT](https://huggingface.co/papercup-ai/multilingual-pl-bert) which supports 14 languages

Sources: [README.md:70]()

## Complete Pre-trained StyleTTS 2 Models

StyleTTS 2 provides two complete pre-trained models that can be used for immediate inference.

### LJSpeech Model (Single-speaker)

- **Type**: Single-speaker model
- **Dataset**: LJSpeech (24 kHz)
- **Download URL**: [https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main](https://huggingface.co/yl4579/StyleTTS2-LJSpeech/tree/main)
- **Demo notebook**: `Demo/Inference_LJSpeech.ipynb`
- **Colab demo**: Available online

Sources: [README.md:96-100]()

### LibriTTS Model (Multi-speaker)

- **Type**: Multi-speaker model
- **Dataset**: LibriTTS
- **Download URL**: [https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main](https://huggingface.co/yl4579/StyleTTS2-LibriTTS/tree/main)
- **Additional files needed**: `reference_audio.zip` (must be downloaded and extracted to the `demo` folder)
- **Demo notebook**: `Demo/Inference_LibriTTS.ipynb`
- **Colab demo**: Available online

Sources: [README.md:96-97](), [README.md:101-104]()

## Using Pre-trained Models for Inference

The following diagram illustrates the workflow for using the pre-trained models for inference:

```mermaid
flowchart TD
    Text["Input Text"] --> Phonemize["Phonemize Text\n(phonemizer package)"]
    
    subgraph "Load Pre-trained Components"
        LoadTextEncoder["TextEncoder module"]
        LoadPLBERT["PL-BERT module\nfrom Utils/PLBERT/"]
        LoadStyleDiffusion["Style Diffusion module"]
        LoadF0Predictor["F0Predictor module"]
        LoadDecoder["Decoder module"]
    end
    
    subgraph "Inference Process"
        Phonemize --> TextEncoder["TextEncoder\nprocesses phonemes"]
        TextEncoder --> DurationPred["Duration prediction"]
        
        Phonemize --> PLBERT["PL-BERT encoding"]
        PLBERT --> StyleDiffusion["Style Diffusion\ngenerates style embeddings"]
        
        DurationPred --> F0Predictor["F0 prediction"]
        StyleDiffusion --> Decoder["Decoder generates\nwaveform"]
        F0Predictor --> Decoder
    end
    
    subgraph "Reference Audio (for multi-speaker)"
        RefAudio["Reference Audio"]
        RefAudio -.-> StyleDiffusion
    end
    
    LoadTextEncoder --> TextEncoder
    LoadPLBERT --> PLBERT
    LoadStyleDiffusion --> StyleDiffusion
    LoadF0Predictor --> F0Predictor
    LoadDecoder --> Decoder
    
    Decoder --> Output["Generated Speech"]
```

Sources: [README.md:96-97]()

### Usage Examples

Two Jupyter notebooks are provided to demonstrate inference with the pre-trained models:

1. **Single-speaker model (LJSpeech)**:
   - Notebook: `Demo/Inference_LJSpeech.ipynb`
   - Colab: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Demo_LJSpeech.ipynb)

2. **Multi-speaker model (LibriTTS)**:
   - Notebook: `Demo/Inference_LibriTTS.ipynb`
   - Additional requirement: Download and extract `reference_audio.zip` to the `demo` folder
   - Colab: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Demo_LibriTTS.ipynb)

Sources: [README.md:96-104]()

### Common Issues

When using pre-trained models, you might encounter the following issues:

| Issue | Cause | Solution |
|-------|-------|----------|
| High-pitched background noise | Numerical float differences in older GPUs | Use more modern GPUs or perform inference on CPU |
| Non-English text processing errors | Limited language support in default PL-BERT | Use multilingual PL-BERT or train a custom PL-BERT |
| Memory issues | Large model size | Reduce batch size or sequence length |

Sources: [README.md:111-113]()

## Fine-tuning Pre-trained Models

StyleTTS 2 supports fine-tuning pre-trained models for new speakers or datasets. This is particularly useful when you want to adapt the multi-speaker LibriTTS model to a new voice with limited data.

```mermaid
flowchart TD
    subgraph "Pre-trained Model"
        LibriTTS["LibriTTS Multi-speaker Model"]
    end
    
    subgraph "Fine-tuning Setup"
        Config["config_ft.yml configuration"]
        Data["New Speaker Data\nfilename.wav|transcription|speaker"]
    end
    
    subgraph "Fine-tuning Process"
        TrainFT["train_finetune.py script"]
        FirstStage["Initial Parameter Adaptation"]
        SecondStage["SLM Adversarial Training\n(optional, needs more GPU RAM)"]
    end
    
    LibriTTS --> TrainFT
    Config --> TrainFT
    Data --> TrainFT
    
    TrainFT --> FirstStage
    FirstStage --> SecondStage
    SecondStage --> FineTuned["Fine-tuned Model\nfor New Speaker"]
```

Sources: [README.md:77-94]()

### Fine-tuning Process

To fine-tune a pre-trained model:

1. Download the LibriTTS checkpoint and unzip it.
2. Prepare your training data in the format: `filename.wav|transcription|speaker`.
3. Configure the fine-tuning parameters in `config_ft.yml`.
4. Run the fine-tuning script:

   ```bash
   python train_finetune.py --config_path ./Configs/config_ft.yml
   ```
   
   For single GPU setups with limited VRAM:
   
   ```bash
   accelerate launch --mixed_precision=fp16 --num_processes=1 train_finetune_accelerate.py --config_path ./Configs/config_ft.yml
   ```

5. An online Colab demo is available: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yl4579/StyleTTS2/blob/main/Colab/StyleTTS2_Finetune_Demo.ipynb)

Sources: [README.md:77-88]()

### Fine-tuning Recommendations

- **Data requirements**: Around 1 hour of speech data (approximately 1000 samples) is sufficient for good results.
- **Training time**: Approximately 4 hours on four NVIDIA A100 GPUs for 50 epochs.
- **Quality comparison**: Fine-tuned models may have slightly lower quality than models trained from scratch, but require significantly less training time.
- **Memory issues**: If you encounter out-of-memory errors after reaching `joint_epoch`, you can skip SLM adversarial training by setting `joint_epoch` to a value larger than `epochs`.

Sources: [README.md:82-83](), [README.md:91-93]()

## License Considerations

When using the pre-trained models, you must adhere to the following license terms:

1. **Inform listeners**: You must inform listeners that speech samples are synthesized by pre-trained models, unless you have permission to use the voice you synthesize.

2. **Permission requirement**: Only use voices whose speakers grant permission to have their voice cloned, either directly or by license before making synthesized voices public.

3. **Public disclosure**: If you don't have permission to use the voices, you must publicly announce that the voices are synthesized.

These license considerations only apply when using the pre-trained models with voices that are not in the training set (i.e., when your reference speakers are not from any open access dataset).

Sources: [README.md:109](), [README.md:121-125]()