# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/framework.png](assets/framework.png)
- [assets/radar_compare_qwen_audio.png](assets/radar_compare_qwen_audio.png)

</details>



Qwen2-Audio is a large-scale audio-language model (ALM) designed to process and understand various audio signals, including speech, music, and environmental sounds. This document provides a technical overview of the Qwen2-Audio system, including its architecture, capabilities, and model variants.

The Qwen2-Audio system enables two distinct audio interaction modes: voice chat (voice-only inputs) and audio analysis (audio with text instructions). The system supports a variety of audio understanding tasks, including automatic speech recognition (ASR), speech-to-text translation (S2TT), speech emotion recognition (SER), vocal sound classification (VSC), and general audio intelligence and reasoning.

For detailed installation instructions, see [Installation & Setup](#2); for usage examples, see [Usage Guide](#3); and for evaluation methodology and results, see [Model Evaluation](#5).

## Model Variants

Qwen2-Audio is available in two primary variants:

1. **Qwen2-Audio-7B** - The base model trained through a three-stage process
2. **Qwen2-Audio-7B-Instruct** - An instruction-tuned model optimized for following user directions

Both models have 7 billion parameters and are built on the foundation of the Qwen2 language model architecture with specialized audio processing capabilities.

```mermaid
flowchart LR
    subgraph "Qwen2-Audio Model Variants"
        Base["Qwen2-Audio-7B
        (Base Model)"]
        Instruct["Qwen2-Audio-7B-Instruct
        (Instruction-tuned Model)"]
    end
    
    subgraph "Training Pipeline"
        Stage1["Stage 1:
        Pre-training"]
        Stage2["Stage 2:
        Fine-tuning"]
        Stage3["Stage 3:
        Instruction Tuning"]
    end
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Base
    Stage3 --> Instruct
```

Sources: [README.md:16-29](). [README_CN.md:17-31]().

## Architecture Overview

Qwen2-Audio follows a three-stage training process to develop comprehensive audio understanding capabilities:

1. **Pre-training**: The model is pre-trained on large-scale audio and text data to develop foundational understanding
2. **Fine-tuning**: Further refinement on specific audio tasks and datasets
3. **Instruction Tuning**: Final stage optimization for following human instructions

The model architecture combines a text encoder-decoder framework with audio processing capabilities, allowing it to handle multi-turn conversations that include both audio and text inputs.

```mermaid
flowchart TD
    subgraph "Input Processing"
        Audio["Audio Input"] --> FeatureExtractor["Audio Feature Extractor"]
        Text["Text Input"] --> TextTokenizer["Text Tokenizer"]
        FeatureExtractor --> AudioFeatures["Audio Features"]
        TextTokenizer --> TokenizedText["Tokenized Text"]
    end
    
    subgraph "Model Components"
        AudioFeatures --> AudioEncoder["Audio Encoder"]
        TokenizedText --> InputEmbeddings["Input Embeddings"]
        AudioEncoder --> JointRepresentation["Joint Audio-Text Representation"]
        InputEmbeddings --> JointRepresentation
        JointRepresentation --> Decoder["Decoder"]
    end
    
    subgraph "Output Processing"
        Decoder --> OutputTokens["Output Tokens"]
        OutputTokens --> TextGenerator["Text Generator"]
        TextGenerator --> Response["Text Response"]
    end
```

Sources: [README.md:24-30](). [README_CN.md:25-31]().

## Interaction Modes

Qwen2-Audio supports two primary interaction modes, each designed for different use cases:

### Voice Chat Mode

In this mode, users can interact with the model purely through voice inputs without typing text. The model directly processes speech audio and generates appropriate text responses.

### Audio Analysis Mode

This mode enables users to analyze audio by providing both an audio file and text instructions. The model can identify sounds, transcribe speech, translate spoken content, recognize emotions, and perform various other audio analysis tasks based on the provided instructions.

```mermaid
flowchart LR
    subgraph "Interaction Modes"
        direction TB
        subgraph "Voice Chat"
            VoiceInput["Voice Input"] --> VoiceProcessor["Processor"]
            VoiceProcessor --> Model1["Qwen2AudioForConditionalGeneration"]
            Model1 --> Response1["Text Response"]
        end
        
        subgraph "Audio Analysis"
            AudioInput["Audio Input"] --> AudioProcessor["Processor"]
            TextInstruction["Text Instruction"] --> AudioProcessor
            AudioProcessor --> Model2["Qwen2AudioForConditionalGeneration"]
            Model2 --> Analysis["Analysis Response"]
        end
    end
```

Sources: [README.md:17-21](). [README_CN.md:18-22](). [README.md:82-168](). [README_CN.md:83-168]().

## System Components

The Qwen2-Audio system consists of the following key components:

1. **Processor**: Handles both text tokenization and audio feature extraction
2. **Model**: The core `Qwen2AudioForConditionalGeneration` model that processes inputs and generates outputs
3. **Chat Template**: Formats conversations in the appropriate structure for the model
4. **Generation Pipeline**: Manages the generation of responses based on inputs

```mermaid
flowchart TD
    subgraph "Input Processing"
        AudioInput["Audio Input"] --> AudioProcessing["Audio Processing"]
        TextInput["Text Input"] --> TextProcessing["Text Processing"]
        AudioProcessing --> Processor["AutoProcessor"]
        TextProcessing --> Processor
    end
    
    subgraph "Conversation Handling"
        Processor --> FormatConversation["apply_chat_template()"]
        FormatConversation --> ModelInputs["Model Inputs"]
    end
    
    subgraph "Model and Generation"
        ModelInputs --> Model["Qwen2AudioForConditionalGeneration"]
        Model --> Generate["generate()"]
        Generate --> Decode["batch_decode()"]
    end
    
    Decode --> Response["Text Response"]
```

Sources: [README.md:84-119](). [README_CN.md:85-121](). [README.md:124-168](). [README_CN.md:124-168]().

## Processing Pipeline

The processing pipeline for Qwen2-Audio follows these steps:

1. **Input Preparation**: Convert audio files to appropriate format and sample rate
2. **Conversation Formatting**: Structure conversations using the chat template
3. **Feature Extraction**: Process audio and text inputs into model-compatible features
4. **Model Processing**: Pass inputs through the model for processing
5. **Response Generation**: Generate text responses based on the model's output
6. **Decoding**: Convert model outputs to human-readable text

This pipeline is implemented through the integration of the `AutoProcessor` and `Qwen2AudioForConditionalGeneration` components.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Processor as "AutoProcessor"
    participant Template as "Chat Template"
    participant Model as "Qwen2AudioForConditionalGeneration"
    
    User->>Processor: Provide audio and/or text inputs
    Processor->>Template: Format conversation
    Template->>Processor: Apply chat template
    Processor->>Processor: Extract audio features
    Processor->>Processor: Tokenize text
    Processor->>Model: Send processed inputs
    Model->>Model: Process inputs
    Model->>Model: generate()
    Model->>Processor: Return generated tokens
    Processor->>Processor: batch_decode()
    Processor->>User: Return text response
```

Sources: [README.md:84-119](). [README_CN.md:85-121](). [README.md:124-168](). [README_CN.md:124-168]().

## Data Format and Conversation Structure

Qwen2-Audio uses a structured conversation format that supports multi-turn interactions with both audio and text elements. The format follows this pattern:

| Element | Description |
|---------|-------------|
| `role` | Either "user", "assistant", or "system" |
| `content` | Text or a list of mixed audio and text elements |
| `type` | For mixed content, specifies "audio" or "text" |
| `audio_url` | URL to an audio file (for audio type) |
| `text` | Text content (for text type) |

The conversation is formatted using the `apply_chat_template` method from the processor, which prepares it for model processing.

Sources: [README.md:93-102](). [README_CN.md:94-102](). [README.md:133-148](). [README_CN.md:134-148]().

## Capabilities and Performance

Qwen2-Audio has been evaluated on a wide range of benchmarks across different audio understanding tasks:

1. **Automatic Speech Recognition (ASR)**: Transcribing speech to text across multiple languages
2. **Speech-to-Text Translation (S2TT)**: Translating speech from one language to text in another
3. **Speech Emotion Recognition (SER)**: Detecting emotions in spoken content
4. **Vocal Sound Classification (VSC)**: Identifying non-speech vocal sounds
5. **Audio Intelligence and Reasoning**: Understanding and reasoning about various audio inputs

The model shows strong performance across these tasks, often outperforming specialized models, with particularly strong results in audio chat capabilities as measured by GPT-4 evaluation.

```mermaid
flowchart LR
    subgraph "Audio Tasks"
        ASR["Automatic Speech
        Recognition (ASR)"]
        Translation["Speech-to-Text
        Translation (S2TT)"]
        Emotion["Speech Emotion
        Recognition (SER)"]
        Classification["Vocal Sound
        Classification (VSC)"]
        Intelligence["Audio Intelligence &
        Reasoning (AIR-Bench)"]
    end
    
    subgraph "Datasets"
        LibriSpeech["LibriSpeech"]
        CommonVoice["Common Voice"]
        Fleurs["Fleurs"]
        Aishell2["Aishell2"]
        CoVoST2["CoVoST2"]
        MELD["MELD"]
        VocalSound["VocalSound"]
        AIRBench["AIR-Bench"]
    end
    
    ASR --> LibriSpeech
    ASR --> CommonVoice
    ASR --> Fleurs
    ASR --> Aishell2
    Translation --> CoVoST2
    Emotion --> MELD
    Classification --> VocalSound
    Intelligence --> AIRBench
```

Sources: [README.md:39-64](). [README_CN.md:41-66]().

## Integration Options

Qwen2-Audio can be integrated into applications through multiple interfaces:

1. **Hugging Face Transformers**: Primary integration method for most users
2. **ModelScope**: Recommended for users in mainland China
3. **Web Demo**: Interactive interface for testing and demonstration
4. **Custom Applications**: Integration into custom applications using the API

For detailed integration steps, see [Installation & Setup](#2) and [Usage Guide](#3).

Sources: [README.md:69-74](). [README_CN.md:71-76](). [README.md:244-255](). [README_CN.md:244-255]().

## System Requirements

To use Qwen2-Audio, the following requirements must be met:

1. The latest version of Hugging Face Transformers (recommended to install from source with `pip install git+https://github.com/huggingface/transformers`)
2. Sufficient GPU memory to load the 7B parameter model
3. Required dependencies for audio processing (such as librosa)

For detailed requirements and setup instructions, see [Installation & Setup](#2).

Sources: [README.md:69-74](). [README_CN.md:71-76]().

## Summary

Qwen2-Audio represents a significant advancement in audio-language models, offering versatile capabilities for processing and understanding audio inputs through both voice chat and audio analysis modes. With its two model variants and comprehensive evaluation across multiple benchmarks, it provides robust tools for various audio understanding tasks.

The system's architecture, based on a three-stage training process and a unified model capable of handling both audio and text, enables effective multi-modal interaction across diverse applications and use cases.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/framework.png](assets/framework.png)
- [assets/radar_compare_qwen_audio.png](assets/radar_compare_qwen_audio.png)

</details>



## Purpose and Scope

This document describes the architecture and training process of the Qwen2-Audio model series. It covers the model's structure, components, three-stage training pipeline, and how different inputs are processed. For information about the model's capabilities and supported tasks, see [Model Capabilities](#1.2).

## Model Overview

Qwen2-Audio is a large-scale audio-language model designed to process various audio signals and generate text responses. It integrates audio perception with language generation capabilities in a unified architecture. The model is available in two variants:

- **Qwen2-Audio-7B**: Base model with 7 billion parameters
- **Qwen2-Audio-7B-Instruct**: Instruction-tuned version optimized for interactive use

```mermaid
flowchart LR
    subgraph Architecture["Qwen2-Audio Architecture Overview"]
        direction TB
        AudioInput["Audio Input"] --> AudioEncoder["Audio Encoder"]
        TextInput["Text Input (Optional)"] --> TextEncoder["Text Encoder"]
        
        AudioEncoder --> Decoder
        TextEncoder --> Decoder
        
        Decoder["Decoder"] --> TextOutput["Text Output"]
    end
```

Sources: [README.md:24-30](), [README_CN.md:25-31]()

## Architecture Components

The Qwen2-Audio architecture consists of several key components that work together to process audio and text inputs and generate coherent responses.

```mermaid
flowchart TD
    subgraph Components["Qwen2-Audio Components"]
        direction TB
        AudioFE["Audio Feature Extractor"] --> AudioTokenizer["Audio Tokenizer"]
        AudioTokenizer --> UniModalEnc["Unimodal Encoder"]
        
        TextTokenizer["Text Tokenizer"] --> UniModalEnc
        
        UniModalEnc --> CrossModal["Cross-Modal Fusion"]
        CrossModal --> LLM["Large Language Model (LLM)"]
        LLM --> TextDecoder["Text Decoder"]
        TextDecoder --> Response["Text Response"]
    end
```

The architecture integrates:

1. **Audio Feature Extractor**: Extracts features from raw audio signals
2. **Audio Tokenizer**: Converts audio features into discrete tokens
3. **Text Tokenizer**: Processes text input using the Qwen2 tokenizer
4. **Unimodal Encoder**: Processes each modality separately
5. **Cross-Modal Fusion**: Integrates audio and text representations
6. **Large Language Model**: Core language generation component
7. **Text Decoder**: Generates the final text output

Sources: [README.md:24-30](), [README_CN.md:25-31]()

## Three-Stage Training Process

Qwen2-Audio follows a three-stage training process to achieve its audio understanding and generation capabilities.

```mermaid
flowchart LR
    subgraph TrainingProcess["Three-Stage Training Process"]
        direction LR
        Stage1["Stage 1: Pre-training"] --> Stage2["Stage 2: Fine-tuning"]
        Stage2 --> Stage3["Stage 3: Instruction Tuning"]
    end
    
    subgraph DataStage1["Stage 1 Data"]
        direction TB
        AudioText["Audio-Text Paired Data"]
        SpeechText["Speech-Text Paired Data"]
    end
    
    subgraph DataStage2["Stage 2 Data"]
        direction TB
        ASR["ASR Data"]
        S2TT["Speech-to-Text Translation"]
        AudioCap["Audio Captioning"]
    end
    
    subgraph DataStage3["Stage 3 Data"]
        direction TB
        Instruct["Audio-Based Instructions"]
        Chat["Audio Chat Data"]
    end
    
    DataStage1 --> Stage1
    DataStage2 --> Stage2
    DataStage3 --> Stage3
    
    Stage3 --> BaseModel["Qwen2-Audio-7B"]
    Stage3 --> InstructModel["Qwen2-Audio-7B-Instruct"]
```

### Stage 1: Pre-training

The model is pre-trained on large-scale audio-text and speech-text paired data to learn basic representations of audio and language. This stage enables the model to understand the fundamental relationship between audio signals and their textual descriptions.

### Stage 2: Fine-tuning

The pre-trained model is then fine-tuned on more specialized tasks:
- Automatic Speech Recognition (ASR)
- Speech-to-Text Translation (S2TT)
- Audio captioning and understanding

This stage helps the model develop more refined audio understanding capabilities across different domains and tasks.

### Stage 3: Instruction Tuning

The final stage involves instruction tuning where the model learns to follow specific user instructions for audio processing tasks. This stage is crucial for:
- Enhancing user interaction capabilities
- Learning to respond appropriately to complex audio-based instructions
- Developing conversational abilities with audio inputs

The Qwen2-Audio-7B-Instruct model receives additional optimization during this stage to better handle interactive scenarios.

Sources: [README.md:24-30](), [README_CN.md:25-31]()

## Processing Pipeline

The Qwen2-Audio processing pipeline handles both audio and text inputs, transforming them into a format suitable for the model and generating text responses.

```mermaid
flowchart LR
    subgraph Pipeline["Qwen2-Audio Processing Pipeline"]
        direction LR
        
        subgraph Inputs["Input Processing"]
            Audio["Audio Input"] --> ProcessAudio["Audio Feature Extraction"]
            Text["Text Input"] --> ProcessText["Text Tokenization"]
        end
        
        subgraph Processor["AutoProcessor"]
            ProcessAudio --> FeatureExtractor["Qwen2AudioFeatureExtractor"]
            ProcessText --> Tokenizer["Qwen2Tokenizer"]
            Template["apply_chat_template()"]
        end
        
        subgraph Model["Qwen2AudioForConditionalGeneration"]
            ForwardPass["forward()"]
            Generate["generate()"]
        end
        
        Inputs --> Processor
        Processor --> Model
        Model --> Decoder["batch_decode()"]
        Decoder --> Output["Text Response"]
    end
```

The pipeline operates in these key steps:

1. **Input Processing**:
   - Audio inputs are processed by the feature extractor to extract audio features
   - Text inputs are tokenized using the Qwen2 tokenizer
   - For conversations, the chat template is applied to format the dialog

2. **Model Processing**:
   - The processed inputs are passed to the `Qwen2AudioForConditionalGeneration` model
   - The model performs the forward pass to compute representations
   - The `generate()` method is used to produce output token sequences

3. **Output Processing**:
   - Generated tokens are decoded back to text using the processor's `batch_decode()` method
   - The final text response is returned to the user

Sources: [README.md:77-243](), [README_CN.md:77-242]()

## Interaction Modes

Qwen2-Audio supports two primary interaction modes: Voice Chat and Audio Analysis.

```mermaid
flowchart TD
    subgraph InteractionModes["Qwen2-Audio Interaction Modes"]
        direction TB
        
        subgraph VoiceChat["Voice Chat Mode"]
            VCAudio["Audio Only"] --> VCProcess["Process Audio"]
            VCProcess --> VCDecode["Generate Text Response"]
        end
        
        subgraph AudioAnalysis["Audio Analysis Mode"]
            AAudio["Audio Input"] --> AAProcess["Process Audio"]
            AText["Text Question"] --> ATProcess["Process Text"]
            AAProcess --> Fusion["Multimodal Fusion"]
            ATProcess --> Fusion
            Fusion --> AADecode["Generate Analysis Response"]
        end
    end
```

### Voice Chat Mode

In Voice Chat mode:
- Users provide only audio input without text
- The model directly transcribes and responds to the spoken content
- The entire conversation can be conducted through speech
- Suitable for natural dialogue interactions

Example implementation in code:
```python
conversation = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "..."},
    ]},
    {"role": "assistant", "content": "Response..."},
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "..."},
    ]},
]
```

### Audio Analysis Mode

In Audio Analysis mode:
- Users provide both audio and text inputs
- The text typically contains a question or instruction about the audio
- The model analyzes the audio according to the text instruction
- Suitable for detailed audio analysis, transcription, or translation tasks

Example implementation in code:
```python
conversation = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "..."},
        {"type": "text", "text": "What's that sound?"},
    ]},
    {"role": "assistant", "content": "Response..."},
]
```

Sources: [README.md:83-168](), [README_CN.md:84-168]()

## Model Implementation

The Qwen2-Audio model is implemented through several key classes in the transformers library:

```mermaid
flowchart TD
    subgraph ModelImplementation["Qwen2-Audio Implementation Classes"]
        direction TB
        
        Processor["AutoProcessor"] --> FeatureExtractor["Qwen2AudioFeatureExtractor"]
        Processor --> Tokenizer["Qwen2Tokenizer"]
        
        Model["Qwen2AudioForConditionalGeneration"] --> AudioEncoder["Audio Encoder Layers"]
        Model --> TextEncoder["Text Encoder Layers"]
        Model --> Decoder["Decoder Layers"]
        
        FeatureExtractor --> ProcessAudio["extract_features()"]
        Tokenizer --> ProcessText["tokenize()"]
        
        ProcessAudio --> Model
        ProcessText --> Model
        
        Model --> Generate["generate()"]
        Generate --> Output["Text Output"]
    end
```

### Key Classes and Methods

1. **AutoProcessor**: Handles preprocessing of both audio and text inputs
   - Combines `Qwen2AudioFeatureExtractor` for audio processing and `Qwen2Tokenizer` for text
   - Provides methods like `apply_chat_template()` for formatting conversations

2. **Qwen2AudioForConditionalGeneration**: Main model class that handles the forward pass and generation
   - Integrates the audio encoder, text encoder, and decoder components
   - Provides the `generate()` method for text generation based on inputs

3. **Processing Methods**:
   - `extract_features()`: Converts raw audio to model-ready features
   - `tokenize()`: Converts text to token IDs
   - `batch_decode()`: Converts generated token IDs back to text

### Batch Processing Support

The model supports batch processing for efficient inference on multiple conversations:
- Multiple conversations can be processed simultaneously
- Audio inputs from different conversations are batched together
- The model performs parallel inference, improving throughput

Sources: [README.md:172-224](), [README_CN.md:169-223]()

## Performance and Evaluation

Qwen2-Audio models are evaluated on a comprehensive set of benchmarks covering different aspects of audio understanding:

| Task Category | Tasks | Datasets |
|---------------|-------|----------|
| Speech Recognition | ASR | Librispeech, Common Voice, Fleurs, Aishell2 |
| Translation | S2TT | CoVoST2 |
| Understanding | SER, VSC | MELD, VocalSound |
| Conversation | Audio Chat | AIR-Bench |

The architecture's effectiveness is demonstrated by strong performance across these diverse tasks, showing its capability to handle different types of audio inputs and processing requirements.

Sources: [README.md:39-66](), [README_CN.md:41-68]()

## Summary

The Qwen2-Audio architecture integrates audio understanding with language generation capabilities in a unified model. Its three-stage training process and specialized components enable it to handle both voice chat and audio analysis scenarios effectively. The model's implementation in the transformers library provides a convenient interface for developers to leverage its capabilities across various audio understanding and generation tasks.

---

# Page: Model Capabilities

# Model Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a detailed technical overview of the capabilities of the Qwen2-Audio models, focusing on their audio processing and interaction capabilities. For information about the model architecture and training process, see [Model Architecture](#1.1).

## Overview

Qwen2-Audio is a large-scale audio-language model that can process and understand various types of audio inputs. The model is available in two variants:

1. **Qwen2-Audio-7B** - Base model with 7B parameters
2. **Qwen2-Audio-7B-Instruct** - Instruction-tuned model with 7B parameters

Both models support two primary interaction modes:

```mermaid
flowchart LR
    subgraph "Interaction Modes"
        VC["Voice Chat Mode"]
        AA["Audio Analysis Mode"]
    end
    
    subgraph "Input Types"
        Audio["Audio Only Input"]
        AudioText["Audio + Text Input"]
    end
    
    VC --> Audio
    AA --> AudioText
    
    subgraph "Model Variants"
        Base["Qwen2-Audio-7B"]
        Instruct["Qwen2-Audio-7B-Instruct"]
    end
    
    Audio --> Instruct
    AudioText --> Instruct
    Audio --> Base
    AudioText --> Base
```

Sources: [README.md:17-21](), [README_CN.md:18-21]()

## Interaction Modes

### Voice Chat Mode

In Voice Chat mode, users can interact with the model using only voice input, without requiring any text input. The model transcribes the speech, understands the query, and generates a text response.

Key characteristics:
- Accepts audio-only input
- No text input required
- Supports conversational context with multiple turns
- Processes human speech in multiple languages

```mermaid
sequenceDiagram
    participant User
    participant Processor as "AutoProcessor"
    participant Model as "Qwen2AudioForConditionalGeneration"
    
    User->>Processor: Audio input (speech)
    Processor->>Processor: Extract audio features
    Processor->>Processor: Apply chat template
    Processor->>Model: Processed inputs
    Model->>Model: Process and generate response
    Model->>User: Text response
```

Example usage pattern:
1. The user provides an audio clip containing speech
2. The model processes the audio and understands the query
3. The model generates a textual response
4. The conversation can continue with additional audio inputs

Sources: [README.md:83-120](), [README_CN.md:84-121]()

### Audio Analysis Mode

In Audio Analysis mode, users can provide both audio samples and text instructions to analyze audio. This enables more specific queries about the audio content.

Key characteristics:
- Accepts both audio and text input
- Supports detailed analysis queries about the audio
- Can handle different types of audio (speech, environmental sounds, music)
- Maintains conversational context across turns

```mermaid
sequenceDiagram
    participant User
    participant Processor as "AutoProcessor"
    participant Model as "Qwen2AudioForConditionalGeneration"
    
    User->>Processor: Audio input + Text query
    Processor->>Processor: Extract audio features
    Processor->>Processor: Tokenize text
    Processor->>Processor: Apply chat template
    Processor->>Model: Processed inputs
    Model->>Model: Analyze audio and generate response
    Model->>User: Analysis response
```

Example usage pattern:
1. The user provides an audio clip and a text question about it
2. The model processes both the audio and the text query
3. The model analyzes the audio in the context of the question
4. The model generates a textual response answering the query

Sources: [README.md:123-168](), [README_CN.md:124-168]()

## Supported Audio Tasks

Qwen2-Audio models have been evaluated on a wide range of audio understanding tasks, demonstrating strong capabilities across different domains:

```mermaid
flowchart TD
    Model["Qwen2-Audio Models"] --> Tasks["Audio Tasks"]
    
    Tasks --> ASR["ASR\n(Automatic Speech Recognition)"]
    Tasks --> S2TT["S2TT\n(Speech-to-Text Translation)"]
    Tasks --> SER["SER\n(Speech Emotion Recognition)"]
    Tasks --> VSC["VSC\n(Vocal Sound Classification)"]
    Tasks --> AIRBench["AIR-Bench\n(Audio Intelligence & Reasoning)"]
    
    ASR --> ASRDatasets["LibriSpeech, Common Voice,\nFleurs, Aishell2"]
    S2TT --> S2TTDatasets["CoVoST2"]
    SER --> SERDatasets["MELD"]
    VSC --> VSCDatasets["VocalSound"]
    AIRBench --> BenchDatasets["Speech, Sound, Music,\nMixed-Audio"]
```

Sources: [README.md:39-42](), [README_CN.md:40-44]()

### Automatic Speech Recognition (ASR)

Qwen2-Audio excels at transcribing speech to text across multiple languages:

- **Languages supported**: English, Chinese (Mandarin and Cantonese), French, and more
- **Performance**: State-of-the-art Word Error Rate (WER) on benchmark datasets
- **Datasets**: Evaluated on LibriSpeech, Common Voice, Fleurs, and Aishell2

Sources: [README.md:54-55](), [README_CN.md:56-57]()

### Speech-to-Text Translation (S2TT)

The models can translate speech in one language to text in another:

- **Language pairs supported**: English-German, German-English, English-Chinese, Chinese-English, Spanish-English, French-English, Italian-English
- **Performance**: Strong BLEU scores across language pairs
- **Datasets**: Evaluated on CoVoST2

Sources: [README.md:55-56](), [README_CN.md:57-58]()

### Speech Emotion Recognition (SER)

Qwen2-Audio can recognize emotions in speech:

- **Emotions detected**: Various emotional states in human speech
- **Performance**: High accuracy in emotion classification
- **Datasets**: Evaluated on MELD dataset

Sources: [README.md:56](), [README_CN.md:58]()

### Vocal Sound Classification (VSC)

The models can classify non-verbal vocal sounds:

- **Sound types**: Various non-linguistic vocal sounds (e.g., coughing, laughing, throat clearing)
- **Performance**: Very high accuracy (93.9%)
- **Datasets**: Evaluated on VocalSound dataset

Sources: [README.md:56](), [README_CN.md:58]()

### Audio Intelligence and Reasoning (AIR-Bench)

Qwen2-Audio demonstrates strong audio understanding and reasoning capabilities:

- **Categories**: Speech, Environmental Sounds, Music, Mixed Audio
- **Capabilities**: Context understanding, detailed audio analysis, reasoning about audio content
- **Evaluation**: Rated by GPT-4 on response quality
- **Datasets**: Fisher, SpokenWOZ, IEMOCAP, Common Voice, Clotho, MusicCaps, AudioCaps

Sources: [README.md:57](), [README_CN.md:59]()

## Technical Capabilities

### Multilingual Support

Qwen2-Audio offers strong multilingual capabilities:

| Language | ASR | Speech Translation | Analysis |
|----------|-----|-------------------|----------|
| English | ✓ | ✓ | ✓ |
| Chinese (Mandarin) | ✓ | ✓ | ✓ |
| Chinese (Cantonese) | ✓ | - | - |
| German | - | ✓ | - |
| French | ✓ | ✓ | - |
| Spanish | - | ✓ | - |
| Italian | - | ✓ | - |

Sources: [README.md:54-56](), [README_CN.md:56-58]()

### Audio Processing

```mermaid
flowchart LR
    subgraph "Audio Input Processing"
        AudioInput["Audio Input\n(librosa)"] -->|"Sample rate conversion"| AudioFeatures["Audio Features"]
        AudioFeatures -->|"Feature extraction"| EncodedAudio["Encoded Audio"]
    end
    
    subgraph "Text Input Processing"
        TextInput["Text Input\n(optional)"] -->|"Tokenization"| EncodedText["Encoded Text"]
    end
    
    subgraph "Model Processing"
        EncodedAudio --> |"Forward pass"| Qwen2Audio["Qwen2AudioForConditionalGeneration"]
        EncodedText --> |"Forward pass"| Qwen2Audio
        Qwen2Audio -->|"Generate method"| Response["Text Response"]
    end
```

Key processing capabilities:
- Audio sampling rate: 16 kHz (standard for speech processing)
- Optimal audio length: Performs best with audio under 30 seconds
- Supports multiple audio formats via librosa (WAV, MP3, FLAC, etc.)
- Input normalization and preprocessing handled by `AutoProcessor`

Sources: [README.md:80](), [README_CN.md:80]()

### Processing Pipeline

The full processing pipeline for Qwen2-Audio involves several components:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        Audio["Audio File/URL"] -->|"librosa.load()"| AudioArray["Audio Array"]
        Text["Text Query\n(optional)"] --> TextPrep["Text String"]
    end
    
    subgraph "Processor Components"
        AudioArray -->|"Feature extraction"| FeatExtractor["processor.feature_extractor"]
        TextPrep -->|"Tokenization"| Tokenizer["processor.tokenizer"]
        Conversation["Conversation History"] -->|"apply_chat_template()"| Template["Chat Template"]
    end
    
    subgraph "Model Inference"
        FeatExtractor --> Inputs["Model Inputs"]
        Tokenizer --> Inputs
        Template --> Inputs
        
        Inputs -->|"model.generate()"| Outputs["Generated IDs"]
        Outputs -->|"processor.batch_decode()"| Response["Text Response"]
    end
```

Sources: [README.md:100-119](), [README_CN.md:101-120](), [README.md:150-167](), [README_CN.md:150-167]()

### Batch Processing

Qwen2-Audio supports batch processing of multiple conversations, which is useful for efficiently handling multiple queries:

- Process multiple conversations in a single forward pass
- Collate inputs from different conversations
- Generate responses for all queries in parallel
- Maintain separate conversation contexts

Sources: [README.md:171-223](), [README_CN.md:170-223]()

## Performance Characteristics

The Qwen2-Audio models demonstrate strong performance across various benchmarks:

| Task | Dataset | Performance |
|------|---------|-------------|
| ASR | LibriSpeech test-clean | WER: 1.7% |
| ASR | LibriSpeech test-other | WER: 4.0% |
| ASR | Common Voice (English) | WER: 8.7% |
| ASR | Common Voice (Chinese) | WER: 6.5% |
| S2TT | CoVoST2 (en-de) | BLEU: 29.6 |
| S2TT | CoVoST2 (en-zh) | BLEU: 45.6 |
| SER | MELD | Accuracy: 53.5% |
| VSC | VocalSound | Accuracy: 93.9% |
| AIR-Bench | Chat-Benchmark-Speech | Score: 7.24/10 |
| AIR-Bench | Chat-Benchmark-Sound | Score: 6.83/10 |
| AIR-Bench | Chat-Benchmark-Music | Score: 6.73/10 |
| AIR-Bench | Chat-Benchmark-Mixed | Score: 6.42/10 |

The model performs exceptionally well on audio understanding and reasoning tasks compared to other similar models in the field.

Sources: [README.md:54-64](), [README_CN.md:56-66]()

## Model Versions and Differences

Two variants of Qwen2-Audio are available, each with different capabilities:

### Qwen2-Audio-7B (Base Model)

The base model is designed for:
- Fundamental audio understanding
- Raw audio processing capabilities
- Building custom applications
- Fine-tuning for specific audio tasks

Usage example:
```python
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:"
# Process audio and generate response
```

Sources: [README.md:225-242](), [README_CN.md:224-242]()

### Qwen2-Audio-7B-Instruct (Instruction-tuned Model)

The instruction-tuned model is optimized for:
- Direct interaction with users
- Following complex instructions
- Multi-turn conversations
- Audio analysis based on natural language queries

Usage example follows the ChatML format with conversation history support.

Sources: [README.md:82-119](), [README_CN.md:83-120]()

## Limitations

While Qwen2-Audio is powerful, it has some limitations to be aware of:

- Best performance with audio under 30 seconds
- May have reduced accuracy for very noisy audio
- Language limitations outside the languages it was specifically trained on
- Requires specific format for conversation templates (ChatML)

Sources: [README.md:80](), [README_CN.md:80]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [demo/requirements_web_demo.txt](demo/requirements_web_demo.txt)

</details>



This document provides detailed instructions for installing and setting up Qwen2-Audio models for audio processing and interaction. For information on how to use these models after installation, please refer to the [Usage Guide](#3).

## 1. System Requirements

Qwen2-Audio is a collection of transformer-based audio language models with 7B parameters. To run these models effectively, your system should meet the following requirements:

### 1.1 Hardware Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM | 16GB | 32GB+ |
| GPU VRAM | 8GB | 16GB+ |
| Disk Space | 15GB | 20GB+ for models and dependencies |

### 1.2 Software Prerequisites

| Requirement | Version/Details |
|-------------|----------------|
| Python | 3.8 or higher |
| PyTorch | 1.13.0 or higher |
| CUDA | 11.6+ (for GPU acceleration) |
| Transformers | Latest version from source |

Sources: [README.md:68-73](), [README_CN.md:69-76]()

## 2. Installation Methods

Qwen2-Audio can be installed through different methods depending on your location and requirements:

```mermaid
flowchart TD
    Start["Installation Options"] --> HF["Hugging Face Transformers"]
    Start --> MS["ModelScope\n(Recommended for users in China)"]
    Start --> WebUI["Web UI Demo"]
    
    HF --> HF_Latest["Install Transformers from Source\npip install git+https://github.com/huggingface/transformers"]
    MS --> MS_Package["Install ModelScope\npip install modelscope"]
    WebUI --> Demo_Reqs["Install Web Demo Requirements\npip install -r requirements_web_demo.txt"]
    
    HF_Latest --> Deps["Install Dependencies\npip install torch librosa"]
    MS_Package --> Deps
    
    Deps --> ModelInstall["Download Model Weights"]
    
    ModelInstall --> Q2A["Base Model:\nQwen/Qwen2-Audio-7B"]
    ModelInstall --> Q2AI["Instruction Model:\nQwen/Qwen2-Audio-7B-Instruct"]
```

Sources: [README.md:68-73](), [README.md:244-246](), [README_CN.md:69-76](), [README_CN.md:243-245]()

### 2.1 Installing via Hugging Face Transformers

The Qwen2-Audio architecture is integrated into the latest Hugging Face Transformers library. To avoid compatibility issues, install Transformers directly from the source:

```bash
pip install git+https://github.com/huggingface/transformers
```

Without the latest version, you may encounter this error:
```
KeyError: 'qwen2-audio'
```

After installing Transformers, install the necessary dependencies:

```bash
pip install torch librosa
```

Sources: [README.md:68-73](), [README_CN.md:69-76]()

### 2.2 Installing via ModelScope (Recommended for Users in China)

For users in mainland China, ModelScope provides more reliable access to model weights with `snapshot_download`:

```bash
pip install modelscope
```

Sources: [README.md:244-246](), [README_CN.md:243-245]()

### 2.3 Setting Up the Web Demo

To set up the web-based demo interface:

1. Install required dependencies:
```bash
pip install -r requirements_web_demo.txt
```

2. Run the web demo script:
```bash
python demo/web_demo_audio.py
```

3. Open the generated link in your browser

Sources: [README.md:247-255](), [README_CN.md:246-256](), [demo/requirements_web_demo.txt]()

## 3. Model Component Architecture

The following diagram shows the key components needed to set up and use Qwen2-Audio models:

```mermaid
flowchart TD
    subgraph "Code Components"
        Processor["AutoProcessor\nHandles preprocessing"]
        Model["Qwen2AudioForConditionalGeneration\nCore model architecture"]
        Generate["model.generate()\nText generation method"]
        Decode["processor.batch_decode()\nToken to text conversion"]
    end
    
    subgraph "Data Processing Pipeline"
        Audio["Audio Input"] --> ProcessAudio["Process audio with feature_extractor"]
        Text["Text Input"] --> ProcessText["Process text with tokenizer"]
        ProcessAudio --> Inputs["Processed inputs"]
        ProcessText --> Inputs
        Inputs --> ForwardPass["Model forward pass"]
        ForwardPass --> TokenOutput["Token outputs"]
        TokenOutput --> TextOutput["Final text response"]
    end
    
    Processor -.-> ProcessAudio
    Processor -.-> ProcessText
    Model -.-> ForwardPass
    Generate -.-> TokenOutput
    Decode -.-> TextOutput
```

Sources: [README.md:79-168](), [README_CN.md:77-168]()

## 4. Loading the Models

There are two primary model variants available:

### 4.1 Loading the Instruction-Tuned Model

```python
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-Audio-7B-Instruct", 
    device_map="auto"
)
```

### 4.2 Loading the Base Model

```python
from transformers import AutoProcessor, Qwen2AudioForConditionalGeneration

model = Qwen2AudioForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-Audio-7B",
    trust_remote_code=True
)
processor = AutoProcessor.from_pretrained(
    "Qwen/Qwen2-Audio-7B",
    trust_remote_code=True
)
```

Note the use of `trust_remote_code=True` parameter when loading the base model.

Sources: [README.md:90-92](), [README.md:130-132](), [README.md:231-234](), [README_CN.md:89-92](), [README_CN.md:130-132](), [README_CN.md:231-234]()

## 5. Installation Verification

To verify your installation is working correctly, run this simple test:

```python
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

try:
    processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
    model = Qwen2AudioForConditionalGeneration.from_pretrained(
        "Qwen/Qwen2-Audio-7B-Instruct", 
        device_map="auto"
    )
    print("Installation successful! Model and processor loaded correctly.")
except Exception as e:
    print(f"Installation issue detected: {str(e)}")
```

## 6. Model Types and Deployment Options

```mermaid
flowchart LR
    subgraph "Qwen2-Audio Models"
        Base["Qwen2-Audio-7B\nBase model"]
        Instruct["Qwen2-Audio-7B-Instruct\nInstruction-tuned model"]
    end
    
    subgraph "Deployment Options"
        Local["Local Deployment\nCPU or GPU"]
        Distributed["Distributed Inference\nMulti-GPU setup"]
        WebInterface["Web Interface\nGradio-based demo"]
    end
    
    subgraph "Interaction Modes"
        VoiceChat["Voice Chat Mode\nVoice-only input"]
        AudioAnalysis["Audio Analysis Mode\nAudio + text instructions"]
    end
    
    Base --> Local
    Base --> Distributed
    Instruct --> Local
    Instruct --> Distributed
    Instruct --> WebInterface
    
    Local --> VoiceChat
    Local --> AudioAnalysis
    WebInterface --> VoiceChat
    WebInterface --> AudioAnalysis
```

Sources: [README.md:11-23](), [README.md:80-243](), [README_CN.md:11-23](), [README_CN.md:78-242]()

## 7. Important Notes

- Qwen2-Audio models perform best with audio clips under 30 seconds
- For users in mainland China, using ModelScope is strongly recommended for reliable downloading of model weights
- The web demo requires additional dependencies specified in `requirements_web_demo.txt`

Sources: [README.md:78-80](), [README.md:244-246](), [README_CN.md:77-80](), [README_CN.md:243-246](), [demo/requirements_web_demo.txt]()

## 8. Troubleshooting

### 8.1 Common Issues

| Issue | Solution |
|-------|----------|
| `KeyError: 'qwen2-audio'` | Install Transformers from source with `pip install git+https://github.com/huggingface/transformers` |
| CUDA Out of Memory | Reduce batch size or use `device_map="auto"` for automatic memory management |
| Slow download speeds | For users in China, use ModelScope with `snapshot_download` |
| Missing dependencies for web demo | Install required packages with `pip install -r requirements_web_demo.txt` |

### 8.2 Getting Help

If you encounter issues not covered in this guide, you can:
- Check the GitHub repository issues section
- Join Qwen's Discord community (link in README)
- Contact the team via email at qianwen_opensource@alibabacloud.com

Sources: [README.md:68-73](), [README.md:244-246](), [README.md:295-296](), [README_CN.md:69-76](), [README_CN.md:243-245](), [README_CN.md:294-297]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides detailed instructions for using Qwen2-Audio models to process and analyze audio inputs. It covers the different interaction modes, usage patterns, and practical examples for implementing audio processing capabilities in your applications.

For installation instructions, please refer to [Installation & Setup](#2). For details about model architecture and capabilities, see [Overview](#1) and [Model Architecture](#1.1).

## 1. Key Concepts

Qwen2-Audio supports two primary interaction modes:

1. **Voice Chat Mode**: Users can interact with the model using voice input only, without any text input.
2. **Audio Analysis Mode**: Users can provide both audio and text instructions to analyze audio content.

The system works with two model variants:

- **Qwen2-Audio-7B**: Base model
- **Qwen2-Audio-7B-Instruct**: Instruction-tuned model optimized for chat and analysis tasks

```mermaid
flowchart TD
    subgraph "Interaction Modes"
        VC["Voice Chat Mode"]
        AA["Audio Analysis Mode"]
    end

    subgraph "Processing Pipeline"
        Load["Load Model\n(AutoProcessor & Model)"]
        Format["Format Conversation\n(apply_chat_template)"]
        Process["Process Audio & Text\n(processor)"]
        Generate["Generate Response\n(model.generate)"]
        Decode["Decode Output\n(processor.batch_decode)"]
    end

    User(["User"]) --> VC
    User --> AA
    
    VC --> Load
    AA --> Load
    Load --> Format
    Format --> Process
    Process --> Generate
    Generate --> Decode
    Decode --> Response["Response to User"]
    Response --> User
```

Sources: [README.md:76-224](), [README_CN.md:77-224]()

## 2. Basic Setup

Before using Qwen2-Audio, ensure you have installed the necessary dependencies:

```python
# Install latest transformers from source
pip install git+https://github.com/huggingface/transformers
# Install required audio processing libraries
pip install librosa
```

To set up the model and processor:

```python
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

# For the instruction-tuned model
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# For the base model
# processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B")
# model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B", device_map="auto")
```

Sources: [README.md:70-73](), [README.md:90-91](), [README_CN.md:70-74]()

## 3. Voice Chat Mode

In Voice Chat mode, users can provide voice input without accompanying text. The model processes the audio and generates appropriate text responses.

### Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Processor as "AutoProcessor"
    participant Model as "Qwen2AudioForConditionalGeneration"
    
    User->>Processor: Provide audio input
    Note over Processor: Load and process audio files
    Processor->>Processor: Apply chat template
    Processor->>Model: Send processed inputs
    Model->>Model: Generate response
    Model->>Processor: Return generated IDs
    Processor->>User: Decode and return text response
```

Sources: [README.md:83-120](), [README_CN.md:84-121]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define a conversation with audio inputs
conversation = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/your/audio1.wav"},
    ]},
    {"role": "assistant", "content": "Previous response if available, otherwise omit this turn"},
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/your/audio2.wav"},
    ]},
]

# Apply the chat template
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)

# Prepare audio inputs
audios = []
for message in conversation:
    if isinstance(message["content"], list):
        for ele in message["content"]:
            if ele["type"] == "audio":
                # Load audio data
                audio_data = librosa.load(
                    ele['audio_url'],  # Replace with your actual audio loading code
                    sr=processor.feature_extractor.sampling_rate
                )[0]
                audios.append(audio_data)

# Process inputs
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate response
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode response
response = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
print(response)
```

Sources: [README.md:93-120](), [README_CN.md:94-121]()

## 4. Audio Analysis Mode

In Audio Analysis mode, users can provide both audio and text to analyze the audio content. This mode is useful for asking specific questions about audio clips.

### Usage Flow

```mermaid
flowchart TD
    subgraph "Input Preparation"
        Audio["Audio Input"]
        Text["Text Question/Instruction"]
        ConvFormat["Format as Conversation"]
    end
    
    subgraph "Processing Pipeline"
        ProcessorObj["processor object\n(AutoProcessor instance)"]
        ModelObj["model object\n(Qwen2AudioForConditionalGeneration)"]
        
        Chat["apply_chat_template()"]
        LoadAudio["librosa.load()"]
        Process["processor()\ntext and audios"]
        Generate["model.generate()"]
        Decode["processor.batch_decode()"]
    end
    
    Audio --> LoadAudio
    Text --> ConvFormat
    ConvFormat --> Chat
    LoadAudio --> Process
    Chat --> Process
    
    Process --> Generate
    Generate --> Decode
    Decode --> Response["Text Response"]
```

Sources: [README.md:123-168](), [README_CN.md:124-168]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define a conversation with both audio and text inputs
conversation = [
    {'role': 'system', 'content': 'You are a helpful assistant.'}, 
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/your/audio.mp3"},
        {"type": "text", "text": "What's that sound?"},
    ]},
    {"role": "assistant", "content": "Previous response if available, otherwise omit this turn"},
    {"role": "user", "content": [
        {"type": "text", "text": "Follow-up question about the audio?"},
    ]},
]

# Apply the chat template
text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)

# Prepare audio inputs
audios = []
for message in conversation:
    if isinstance(message["content"], list):
        for ele in message["content"]:
            if ele["type"] == "audio":
                # Load audio data
                audio_data = librosa.load(
                    ele['audio_url'],  # Replace with your actual audio loading code
                    sr=processor.feature_extractor.sampling_rate
                )[0]
                audios.append(audio_data)

# Process inputs
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate response
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode response
response = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
print(response)
```

Sources: [README.md:133-168](), [README_CN.md:134-168]()

## 5. Batch Processing

Qwen2-Audio supports processing multiple conversations simultaneously, which can improve throughput for applications that need to handle multiple audio inputs.

### Usage Flow

```mermaid
flowchart TD
    subgraph "Input Preparation"
        Conv1["Conversation 1"]
        Conv2["Conversation 2"]
        ConvN["Conversation N..."]
    end
    
    subgraph "Batch Processing"
        ApplyChatTemplate["processor.apply_chat_template()\nFor each conversation"]
        CollectAudios["Collect all audio samples"]
        ProcessBatch["processor()\nWith text list and audio list"]
        GenerateBatch["model.generate()"]
        DecodeBatch["processor.batch_decode()"]
    end
    
    Conv1 --> ApplyChatTemplate
    Conv2 --> ApplyChatTemplate
    ConvN --> ApplyChatTemplate
    
    Conv1 --> CollectAudios
    Conv2 --> CollectAudios
    ConvN --> CollectAudios
    
    ApplyChatTemplate --> ProcessBatch
    CollectAudios --> ProcessBatch
    ProcessBatch --> GenerateBatch
    GenerateBatch --> DecodeBatch
    DecodeBatch --> Responses["Multiple Responses"]
```

Sources: [README.md:171-224](), [README_CN.md:172-224]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define multiple conversations
conversation1 = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/audio1.mp3"},
        {"type": "text", "text": "What's that sound?"},
    ]}
]

conversation2 = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/audio2.flac"},
        {"type": "text", "text": "What does the person say?"},
    ]},
]

conversations = [conversation1, conversation2]

# Apply chat template to each conversation
text = [processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False) 
        for conversation in conversations]

# Collect all audio samples from all conversations
audios = []
for conversation in conversations:
    for message in conversation:
        if isinstance(message["content"], list):
            for ele in message["content"]:
                if ele["type"] == "audio":
                    audio_data = librosa.load(
                        ele['audio_url'],  # Replace with your actual audio loading code
                        sr=processor.feature_extractor.sampling_rate
                    )[0]
                    audios.append(audio_data)

# Process batch inputs
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate batch responses
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode batch responses
responses = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
for i, response in enumerate(responses):
    print(f"Response {i+1}: {response}")
```

Sources: [README.md:181-223](), [README_CN.md:182-223]()

## 6. Working with the Base Model

The base model (Qwen2-Audio-7B) can be used for general audio processing tasks without the instruction-following capabilities of the instruction-tuned model. It uses a different prompt format than the chat model.

### Usage Flow

```mermaid
flowchart LR
    Audio["Audio Input"] --> LoadAudio["librosa.load()"]
    
    subgraph "Base Model Pipeline"
        BasePrompt["Special Token Format\n<|audio_bos|><|AUDIO|><|audio_eos|>"]
        Process["processor()"]
        BaseModel["Qwen2-Audio-7B Model"]
        Generate["model.generate()"]
        Decode["processor.batch_decode()"]
    end
    
    LoadAudio --> Process
    BasePrompt --> Process
    Process --> Generate
    Generate --> Decode
    Decode --> Response["Text Output"]
```

Sources: [README.md:225-243](), [README_CN.md:224-242]()

### Example

```python
from io import BytesIO
from urllib.request import urlopen
import librosa
from transformers import AutoProcessor, Qwen2AudioForConditionalGeneration

# Load base model
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B", device_map="auto")
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B")

# Define prompt with special tokens for the base model
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:"

# Load audio
audio, sr = librosa.load("path/to/your/audio.mp3", sr=processor.feature_extractor.sampling_rate)

# Process inputs
inputs = processor(text=prompt, audios=audio, return_tensors="pt")
inputs.input_ids = inputs.input_ids.to("cuda")  # Move to GPU if available

# Generate response
generated_ids = model.generate(**inputs, max_length=256)
generated_ids = generated_ids[:, inputs.input_ids.size(1):]  # Remove prompt from output

# Decode response
response = processor.batch_decode(generated_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
print(response)
```

Sources: [README.md:232-242](), [README_CN.md:231-241]()

## 7. Best Practices

1. **Audio Length**: Qwen2-Audio models perform best with audio clips under 30 seconds.

2. **Audio Format**: The model can handle various audio formats (WAV, MP3, FLAC, etc.) but ensure the audio is properly loaded with the correct sampling rate.

3. **Conversation Context**: When using the instruction-tuned model, you can include previous turns in the conversation for better context awareness.

4. **Memory Efficiency**: For long conversations or batch processing, consider using device_map="auto" to automatically manage GPU memory.

5. **Input Processing**: Always use the processor from the same model version to ensure compatibility.

6. **Generation Parameters**: You can customize the generation process by adding parameters to model.generate() such as:
   ```python
   generate_ids = model.generate(
       **inputs, 
       max_length=512,  # Longer responses if needed
       temperature=0.7,  # Control randomness (lower is more deterministic)
       do_sample=True,  # Enable sampling for more diverse outputs
       top_p=0.9         # Nucleus sampling parameter
   )
   ```

Sources: [README.md:80](), [README_CN.md:80]()

## 8. Conversation Data Format

Qwen2-Audio uses a structured format for conversations that follows the ChatML standard:

```python
# Basic structure
conversation = [
    {"role": "system", "content": "System message (optional)"},
    {"role": "user", "content": [...]},  # User turn
    {"role": "assistant", "content": "..."},  # Assistant turn
    # More turns can follow...
]

# User content can be:
# 1. Audio only
{"role": "user", "content": [
    {"type": "audio", "audio_url": "path/to/audio.wav"}
]}

# 2. Audio with text
{"role": "user", "content": [
    {"type": "audio", "audio_url": "path/to/audio.wav"},
    {"type": "text", "text": "What's in this audio?"}
]}

# 3. Text only
{"role": "user", "content": [
    {"type": "text", "text": "Follow-up question?"}
]}
```

Sources: [README.md:93-101](), [README.md:134-147](), [README_CN.md:94-102](), [README_CN.md:135-148]()

The conversation format is processed using the `processor.apply_chat_template()` method, which converts it to the format expected by the model.

---

# Page: Voice Chat Mode

# Voice Chat Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This page documents the Voice Chat Mode functionality in Qwen2-Audio, which allows users to engage in voice-only interactions with the model without providing text input. For information about analyzing audio with text instructions, see [Audio Analysis Mode](#3.2).

Voice Chat Mode enables natural conversational interactions where a user provides speech audio input and receives text responses from the model. This mode is particularly useful for speech-only interfaces, voice assistants, and applications where typing is impractical.

## Overview

Voice Chat Mode is one of the two primary interaction paradigms supported by Qwen2-Audio models. In this mode, the conversation consists of turns where the user provides only audio input (voice recordings), and the model responds with text.

```mermaid
flowchart LR
    subgraph "Voice Chat Mode"
        A["User Audio\nInput"] --> B["Qwen2-Audio\nModel"]
        B --> C["Text\nResponse"]
        C --> D["Next User\nAudio Input"]
        D --> B
    end
```

Sources: [README.md:17-20](), [README_CN.md:18-21]()

## How Voice Chat Mode Works

Voice Chat Mode processes voice input directly without requiring text instructions. The system handles the conversation history to maintain context across multiple turns.

```mermaid
flowchart TD
    subgraph "Voice Chat Processing Pipeline"
        A["Audio Input"] --> B["Audio Feature\nExtraction"]
        B --> C["Qwen2AudioForConditionalGeneration"]
        
        subgraph "Internal Processing"
            C --> D["Model Encoding"]
            D --> E["Model Generation"]
        end
        
        E --> F["Text Decoding"]
        F --> G["Text Response"]
    end
```

Sources: [README.md:84-120](), [README_CN.md:83-121]()

### Conversation Structure

In Voice Chat Mode, conversations follow a specific structure using the ChatML format:

```mermaid
sequenceDiagram
    participant User
    participant Qwen2Audio as "Qwen2-Audio Model"
    
    User->>Qwen2Audio: Audio Input 1
    Note over User,Qwen2Audio: {"role": "user", "content": [{"type": "audio", ...}]}
    Qwen2Audio->>User: Text Response 1
    Note over Qwen2Audio,User: {"role": "assistant", "content": "Text response..."}
    User->>Qwen2Audio: Audio Input 2
    Note over User,Qwen2Audio: {"role": "user", "content": [{"type": "audio", ...}]}
    Qwen2Audio->>User: Text Response 2
    Note over Qwen2Audio,User: {"role": "assistant", "content": "Text response..."}
```

Sources: [README.md:93-101](), [README_CN.md:94-102]()

## Implementation

### Required Components

To use Voice Chat Mode, you need these key components:

| Component | Purpose |
|-----------|---------|
| `Qwen2AudioForConditionalGeneration` | Main model class for handling audio input and generating text responses |
| `AutoProcessor` | Processes audio input and text for the model |
| `apply_chat_template` | Formats conversations in the required structure |
| `librosa` | Library for loading and processing audio files |

Sources: [README.md:88-91](), [README_CN.md:89-92]()

### Audio Processing Pipeline

The following diagram illustrates how audio is processed in Voice Chat Mode:

```mermaid
flowchart LR
    subgraph "Audio Processing"
        A["Raw Audio"] --> B["librosa.load()"]
        B --> C["processor.\nfeature_extractor"]
        C --> D["Processor"]
        
        E["Conversation\nHistory"] --> F["apply_chat_template()"]
        F --> D
        
        D --> G["Model Input"]
        G --> H["model.generate()"]
        H --> I["processor.\nbatch_decode()"]
        I --> J["Text Response"]
    end
```

Sources: [README.md:102-119](), [README_CN.md:103-120]()

## Usage Example

The following example demonstrates how to use Voice Chat Mode with Qwen2-Audio:

1. Create a conversation structure with audio-only user inputs
2. Process the conversation with `apply_chat_template`
3. Extract and process audio files
4. Generate a response using the model
5. Decode the response

The conversation structure for Voice Chat Mode looks like this:

```
conversation = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "..."},
    ]},
    {"role": "assistant", "content": "Previous response..."},
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "..."},
    ]},
]
```

Sources: [README.md:93-101](), [README_CN.md:94-102]()

## Best Practices

### Audio Format and Length

For optimal performance with Qwen2-Audio models in Voice Chat Mode:

- Audio duration: Models perform best with audio clips under 30 seconds
- Sampling rate: Use the model's native sampling rate (obtained from `processor.feature_extractor.sampling_rate`)
- Audio clarity: Use clear audio without significant background noise

Sources: [README.md:80](), [README_CN.md:80]()

### Managing Conversation History

For multi-turn conversations:

1. Maintain the full conversation history including both user audio inputs and assistant responses
2. Apply the chat template to the entire conversation history before each generation
3. Include all audio files referenced in the conversation

```mermaid
flowchart TD
    A["Initialize\nConversation"] --> B["Add User\nAudio Input"]
    B --> C["Process with\napply_chat_template()"]
    C --> D["Extract Audio Files"]
    D --> E["Generate Response"]
    E --> F["Add Response\nto Conversation"]
    F -->|"Next turn"| B
```

Sources: [README.md:93-101](), [README_CN.md:94-102]()

## Technical Implementation

The core technical components for Voice Chat Mode implementation:

1. **AutoProcessor**: Handles both tokenization of text and feature extraction from audio
2. **Qwen2AudioForConditionalGeneration**: The model class that processes inputs and generates responses
3. **apply_chat_template**: Formats the conversation according to the model's expected input format

The implementation handles multi-modal inputs by:
1. Applying the chat template to structure the conversation
2. Processing all audio files referenced in the conversation
3. Creating a combined input for the model
4. Generating a response based on the conversation context

Sources: [README.md:84-120](), [README_CN.md:83-121]()

## Example Code Flow

Below is the core processing flow for Voice Chat Mode:

```mermaid
flowchart TD
    A["Load Model and Processor"] --> B["Define Conversation with Audio"]
    B --> C["Apply Chat Template"]
    C --> D["Extract and Process Audio Files"]
    D --> E["Create Model Inputs"]
    E --> F["Generate Response"]
    F --> G["Decode Response"]
    
    subgraph "Key Code Functions"
        C1["processor.apply_chat_template()"]
        D1["librosa.load()"]
        E1["processor()"]
        F1["model.generate()"] 
        G1["processor.batch_decode()"]
    end
    
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
```

Sources: [README.md:84-120](), [README_CN.md:83-121]()

## Limitations

- The model currently performs best with audio clips under 30 seconds
- Multiple consecutive audio inputs should be structured as separate conversation turns
- Voice chat works with the instruction-tuned model (`Qwen2-Audio-7B-Instruct`) but not with the base model (`Qwen2-Audio-7B`)

Sources: [README.md:80](), [README_CN.md:80]()

---

# Page: Audio Analysis Mode

# Audio Analysis Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Overview

Audio Analysis Mode is one of the two primary interaction modes supported by Qwen2-Audio, enabling users to analyze audio content by providing both audio files and text instructions. Unlike [Voice Chat Mode](#3.1), which only accepts voice input without text, Audio Analysis Mode combines audio with textual queries or instructions to perform detailed analysis of audio content.

This page explains how to use the Audio Analysis Mode with Qwen2-Audio models, detailing the data structures, processing pipeline, and providing examples of common use cases.

Sources: [README.md:17-21](), [README.md:123-168]()

## How Audio Analysis Mode Works

Audio Analysis Mode allows users to:
- Submit audio files along with specific text instructions
- Ask questions about audio content
- Request detailed analysis of sounds, speech, music, or other audio elements
- Engage in multi-turn conversations about audio samples

```mermaid
flowchart LR
    subgraph "Input"
        audio["Audio File"]
        text["Text Instructions"]
    end
    
    subgraph "Processing"
        proc["Processor"]
        model["Qwen2-Audio Model"]
    end
    
    subgraph "Output"
        resp["Text Response"]
    end
    
    audio --> proc
    text --> proc
    proc --> model
    model --> resp
```

Sources: [README.md:123-168]()

## Data Structure for Audio Analysis

When using Audio Analysis Mode, the conversation format follows the standard ChatML structure but includes both audio and text content within the same user message. The model processes both modalities together to generate a contextual response.

```mermaid
classDiagram
    class "Conversation" {
        Array~Message~
    }
    
    class "Message" {
        role: String
        content: String|Array~Content~
    }
    
    class "Content" {
        type: "text"|"audio"
        text: String
        audio_url: String
    }
    
    "Conversation" --> "Message" : contains
    "Message" --> "Content" : may contain
```

Sources: [README.md:133-147]()

## Usage Example

Here's how to use Audio Analysis Mode with the Qwen2-Audio-7B-Instruct model:

1. Initialize the model and processor
2. Create a conversation with both audio and text
3. Process the conversation and extract audio data
4. Generate and decode the response

The following is a simplified version of the processing pipeline:

```mermaid
flowchart TD
    A["Load Model & Processor"] --> B["Create Conversation with\nAudio and Text Elements"]
    B --> C["Apply Chat Template\nto Conversation"]
    B --> D["Extract Audio Data\nfrom Conversation"]
    C --> E["Create Model Inputs"]
    D --> E
    E --> F["Generate Response"]
    F --> G["Decode Response"]
```

Sources: [README.md:125-168]()

## Implementation Details

### Conversation Structure

In Audio Analysis Mode, you structure your conversation with messages that contain both audio and text elements:

```
conversation = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "path/to/audio.mp3"},
        {"type": "text", "text": "What's in this audio?"},
    ]},
    {"role": "assistant", "content": "Previous response..."},
    {"role": "user", "content": [
        {"type": "text", "text": "Another question about the audio?"},
    ]},
]
```

The model processes this structure to understand the relationship between the audio content and the text instructions.

Sources: [README.md:133-147]()

### Processing Pipeline

The full processing pipeline for Audio Analysis Mode consists of these key steps:

1. Initialize the model and processor components
2. Format the conversation using the chat template
3. Extract audio files from the conversation structure
4. Convert audio files to compatible format
5. Process both text and audio into model inputs
6. Generate a response using the model
7. Decode the response for presentation to the user

```mermaid
flowchart LR
    subgraph "Input Preparation"
        A["Format Conversation\nwith apply_chat_template()"]
        B["Extract Audio from\nConversation Structure"]
        C["Load Audio Files\nusing librosa"]
    end
    
    subgraph "Model Processing"
        D["processor()\nCombines Text and Audio"]
        E["model.generate()\nGenerates Response"]
        F["processor.batch_decode()\nDecodes Output Tokens"]
    end
    
    A --> D
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [README.md:149-167]()

## Sample Implementation

Here's a code outline showing the key components needed to implement Audio Analysis Mode:

1. Import necessary libraries:
   - transformers (for Qwen2AudioForConditionalGeneration and AutoProcessor)
   - librosa (for audio processing)

2. Load the model and processor:
   ```
   processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
   model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")
   ```

3. Create a conversation structure with audio and text elements

4. Apply the chat template and extract audio data

5. Process inputs and generate a response

Sources: [README.md:125-168]()

## Common Use Cases

Audio Analysis Mode is particularly effective for the following scenarios:

| Use Case | Description | Example Query |
|----------|-------------|---------------|
| Sound identification | Identify specific sounds in audio | "What sound is this?" |
| Speech transcription | Transcribe spoken content | "What does the person say in this recording?" |
| Sound event analysis | Analyze sequence of sounds | "What events can you hear in this audio clip?" |
| Audio scene understanding | Describe environment based on audio | "Where was this recording taken?" |
| Speech emotion analysis | Analyze emotions in speech | "How does the speaker sound emotionally?" |
| Music analysis | Analyze musical elements | "What instruments are playing in this clip?" |
| Audio quality assessment | Evaluate audio quality | "Is there any noise or distortion in this recording?" |

Sources: [README.md:133-147]()

## Multi-Turn Conversations

Audio Analysis Mode supports multi-turn conversations that can reference previously discussed audio:

```mermaid
sequenceDiagram
    participant User
    participant Qwen2Audio as "Qwen2-Audio Model"
    
    User->>Qwen2Audio: Audio + "What's that sound?"
    Qwen2Audio->>User: "It is the sound of glass shattering."
    User->>Qwen2Audio: "What can you do when you hear that?"
    Qwen2Audio->>User: "Stay alert and cautious, check if anyone is hurt..."
    User->>Qwen2Audio: New Audio + "What does the person say?"
    Qwen2Audio->>User: Transcription of spoken content
```

This enables detailed, contextual analysis of audio content across multiple interaction turns.

Sources: [README.md:133-147]()

## Batch Processing

For processing multiple conversations in Audio Analysis Mode, refer to the [Batch Processing](#3.3) page, which explains how to handle multiple conversations efficiently.

Sources: [README.md:171-224]()

## Performance Considerations

The Qwen2-Audio models perform best with audio clips under 30 seconds in duration. For longer audio files, consider segmenting them into smaller chunks.

Both Qwen2-Audio-7B and Qwen2-Audio-7B-Instruct support Audio Analysis Mode, with the Instruct version being specifically fine-tuned for following instructions in analyzing audio content.

Sources: [README.md:80]()

## Comparison with Voice Chat Mode

| Feature | Audio Analysis Mode | Voice Chat Mode |
|---------|---------------------|-----------------|
| Input | Audio + Text instructions | Audio only |
| Purpose | Detailed analysis of audio content | Conversational voice interaction |
| Typical use cases | Sound identification, audio scene understanding | Voice-based chat, voice commands |
| Example query | Audio file + "What instruments are in this music?" | Voice recording of a question |
| Reference | This page | [Voice Chat Mode](#3.1) |

Sources: [README.md:17-21](), [README.md:83-120](), [README.md:123-168]()

## Technical Implementation Details

### Processor and Model Components

The Audio Analysis Mode uses two main components:

1. **AutoProcessor**: Handles preprocessing of both text and audio inputs
   - Tokenizes text using the chat template format
   - Extracts audio features with appropriate sampling rate
   - Combines modalities into a format the model can process

2. **Qwen2AudioForConditionalGeneration**: The model that processes the combined inputs
   - Accepts processed audio features and tokenized text
   - Performs cross-modal reasoning to analyze audio based on instructions
   - Generates appropriate textual responses

```mermaid
flowchart TD
    subgraph "AutoProcessor"
        A["Text Processing\napply_chat_template()"]
        B["Audio Processing\nfeature_extractor"]
        C["Input Formatting"]
    end
    
    subgraph "Qwen2AudioForConditionalGeneration"
        D["Audio Encoder"]
        E["Cross-Modal Reasoning"]
        F["Text Generation"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [README.md:125-132](), [README.md:149-167]()

## Conclusion

Audio Analysis Mode is a powerful feature of Qwen2-Audio that enables detailed, instruction-guided analysis of audio content. By combining audio input with text instructions, it allows for specific, targeted analysis of sounds, speech, music, and other audio elements. This mode supports multi-turn conversations and can be used for a wide range of audio analysis tasks.

For more information on other aspects of Qwen2-Audio, please refer to other sections of this documentation, such as [Voice Chat Mode](#3.1), [Batch Processing](#3.3), or [Working with Base Model](#3.4).

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This page documents the batch processing capabilities of Qwen2-Audio, which allow for the efficient simultaneous processing of multiple conversations. Batch processing significantly improves throughput when handling multiple audio inputs, making it particularly useful for server deployments, bulk audio analysis, or processing audio datasets.

For information about processing individual conversations, see [Voice Chat Mode](3.1) or [Audio Analysis Mode](3.2).

## Batch Processing Architecture

The batch processing mechanism in Qwen2-Audio allows multiple conversations to be processed in parallel through a unified pipeline. The following diagram illustrates the complete workflow:

```mermaid
flowchart TD
    subgraph Inputs["Input Preparation"]
        MulConv["Multiple conversations"]
    end
    
    subgraph Processing["Batch Processing Pipeline"]
        FormatText["1. Apply chat template to each conversation"]
        ExtractAudio["2. Extract audio from all conversations"]
        CombinedProc["3. Process text and audio together"]
        Generate["4. Generate responses in batch"]
    end
    
    subgraph Outputs["Output Processing"]
        DecodeResp["5. Batch decode responses"]
        FinalResp["Multiple text responses"]
    end
    
    MulConv --> FormatText
    MulConv --> ExtractAudio
    FormatText --> CombinedProc
    ExtractAudio --> CombinedProc
    CombinedProc --> Generate
    Generate --> DecodeResp
    DecodeResp --> FinalResp
```

Sources: [README.md:169-224](), [README_CN.md:169-223]()

## Conversation Structure for Batch Processing

In batch processing, conversations follow the same structure as in single-conversation processing, but are organized into a list of conversation objects:

```mermaid
classDiagram
    class BatchConversations {
        "List of conversations"
    }
    
    class Conversation {
        "List of messages"
    }
    
    class Message {
        "role: user|assistant|system"
        "content: string|ContentList"
    }
    
    class ContentElement {
        "type: text|audio"
        "text: string (for text type)"
        "audio_url: string (for audio type)"
    }
    
    BatchConversations "1" --> "*" Conversation: contains
    Conversation "1" --> "*" Message: contains
    Message "1" --> "*" ContentElement: may contain
```

This structure supports both simple and complex conversation patterns in batch mode:

- Multi-turn conversations with chat history
- Single-turn conversations with just one query
- Conversations with multiple audio and text elements
- Mixed batches containing different conversation types

Sources: [README.md:181-198](), [README_CN.md:180-197]()

## Implementation Steps

The implementation of batch processing in Qwen2-Audio involves five key steps:

### 1. Preparing Multiple Conversations

First, multiple conversation objects are created and combined into a list:

```python
conversations = [conversation1, conversation2, ...]
```

Different conversation structures can be combined in the same batch, as shown in the example where `conversation1` contains multiple turns with audio and text, while `conversation2` is a simpler single-turn conversation.

### 2. Applying Chat Template

The chat template is applied to each conversation separately to format them properly:

```python
text = [processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False) 
        for conversation in conversations]
```

This creates a list of formatted text strings, one for each conversation in the batch.

Sources: [README.md:202](), [README_CN.md:201]()

### 3. Extracting Audio from All Conversations

Audio inputs from all conversations are extracted and collected into a single list:

```python
audios = []
for conversation in conversations:
    for message in conversation:
        if isinstance(message["content"], list):
            for ele in message["content"]:
                if ele["type"] == "audio":
                    audios.append(
                        librosa.load(
                            BytesIO(urlopen(ele['audio_url']).read()), 
                            sr=processor.feature_extractor.sampling_rate)[0]
                    )
```

The ordering of audio extraction is important to ensure proper alignment with the conversations.

Sources: [README.md:204-214](), [README_CN.md:203-213]()

### 4. Combined Processing and Inference

The processor handles both text and audio inputs in a single call, generating batched inputs for the model:

```python
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")

generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]
```

The model processes all inputs simultaneously, improving efficiency compared to sequential processing.

Sources: [README.md:216-220](), [README_CN.md:215-219]()

### 5. Batch Decoding

Finally, the generated outputs are decoded into text responses:

```python
response = processor.batch_decode(generate_ids, skip_special_tokens=True, 
                                clean_up_tokenization_spaces=False)
```

This returns a list of responses, one for each input conversation in the original order.

Sources: [README.md:222](), [README_CN.md:221]()

## Data Flow in Batch Processing

The following diagram illustrates the data flow through the `AutoProcessor` and `Qwen2AudioForConditionalGeneration` classes during batch processing:

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        Conv["conversations list"]
        Aud["audio files"]
    end
    
    subgraph ProcessorComponent["AutoProcessor"]
        ApplyTemplate["apply_chat_template()"]
        Process["__call__()"]
        BatchDecode["batch_decode()"]
    end
    
    subgraph ModelComponent["Qwen2AudioForConditionalGeneration"]
        Generate["generate()"]
    end
    
    subgraph ProcessedData["Processed Data"]
        FormattedText["formatted text list"]
        ProcessedInputs["model inputs\n- input_ids\n- attention_mask\n- audio_features"]
        GeneratedIDs["generated token IDs"]
        Responses["text responses list"]
    end
    
    Conv --> ApplyTemplate
    ApplyTemplate --> FormattedText
    FormattedText --> Process
    Aud --> Process
    Process --> ProcessedInputs
    ProcessedInputs --> Generate
    Generate --> GeneratedIDs
    GeneratedIDs --> BatchDecode
    BatchDecode --> Responses
```

Sources: [README.md:169-224](), [README_CN.md:169-223]()

## Example: Processing Different Conversation Types

The batch processing capability can handle different conversation structures in a single batch. Here's a comparison of two different conversation structures that can be processed together:

| Conversation 1 (Multi-turn) | Conversation 2 (Single-turn) |
|------------------------------|-------------------------------|
| User: [Audio] + "What's that sound?" | User: [Audio] + "What does the person say?" |
| Assistant: "It is the sound of glass shattering." | |
| User: [Audio] + "What can you hear?" | |

When processed in batch mode, the system will generate a separate response for each conversation, maintaining context appropriately for the multi-turn conversation while processing the single-turn conversation independently.

Sources: [README.md:181-198](), [README_CN.md:180-197]()

## Performance Considerations

When implementing batch processing, consider the following factors:

- **Memory Usage**: Each additional conversation increases memory requirements, particularly for long conversations or multiple audio inputs
- **GPU Requirements**: A GPU with sufficient memory is recommended for batch processing multiple conversations
- **Optimization**: Batch size should be optimized based on available hardware and the characteristics of the inputs
- **Audio Length**: Longer audio inputs consume proportionally more memory

For production deployments, consider monitoring memory usage and throughput to find the optimal batch size for your specific hardware and usage patterns.

## Use Cases for Batch Processing

Batch processing is particularly effective in scenarios such as:

- **API Services**: Processing multiple client requests efficiently
- **Content Moderation**: Analyzing multiple audio uploads simultaneously
- **Research Applications**: Evaluating model performance across diverse inputs
- **Data Processing Pipelines**: Analyzing large audio datasets

Sources: [README.md:169-224](), [README_CN.md:169-223]()

## Complete Example

The following is a complete example of batch processing two different types of conversations:

```python
# Initialize processor and model
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct", device_map="auto")

# Define two different conversation structures
conversation1 = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-Audio/audio/glass-breaking-151256.mp3"},
        {"type": "text", "text": "What's that sound?"},
    ]},
    {"role": "assistant", "content": "It is the sound of glass shattering."},
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-Audio/audio/f2641_0_throatclearing.wav"},
        {"type": "text", "text": "What can you hear?"},
    ]}
]

conversation2 = [
    {"role": "user", "content": [
        {"type": "audio", "audio_url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-Audio/audio/1272-128104-0000.flac"},
        {"type": "text", "text": "What does the person say?"},
    ]},
]

# Combine into a batch
conversations = [conversation1, conversation2]

# Apply chat template to each conversation
text = [processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False) for conversation in conversations]

# Extract audio from all conversations
audios = []
for conversation in conversations:
    for message in conversation:
        if isinstance(message["content"], list):
            for ele in message["content"]:
                if ele["type"] == "audio":
                    audios.append(
                        librosa.load(
                            BytesIO(urlopen(ele['audio_url']).read()), 
                            sr=processor.feature_extractor.sampling_rate)[0]
                    )

# Process inputs in batch
inputs = processor(text=text, audios=audios, return_tensors="pt", padding=True)
inputs.input_ids = inputs.input_ids.to("cuda")

# Generate responses for all conversations at once
generate_ids = model.generate(**inputs, max_length=256)
generate_ids = generate_ids[:, inputs.input_ids.size(1):]

# Decode responses
responses = processor.batch_decode(generate_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False)
```

Sources: [README.md:172-223](), [README_CN.md:172-222]()

---

# Page: Working with Base Model

# Working with Base Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides a comprehensive guide on how to use the Qwen2-Audio-7B base model for audio processing tasks. While the instruction-tuned model (Qwen2-Audio-7B-Instruct) is designed for conversational interactions, the base model provides more flexibility for specific audio processing tasks. For information about using the instruction-tuned model, see [Voice Chat Mode](#3.1) and [Audio Analysis Mode](#3.2).

## 1. Introduction to the Base Model

The Qwen2-Audio-7B base model is the foundation model in the Qwen2-Audio series. It has been trained through a three-stage process to understand and process audio signals but has not been specifically tuned for instruction following or conversational capabilities.

```mermaid
flowchart TD
    subgraph "Qwen2-Audio Models"
        Base["Qwen2-Audio-7B\n(Base Model)"]
        Instruct["Qwen2-Audio-7B-Instruct\n(Instruction-tuned Model)"]
    end
    
    subgraph "Training Process"
        Pre["Stage 1: Pre-training"]
        Fine["Stage 2: Fine-tuning"]
        Instruction["Stage 3: Instruction Tuning"]
    end
    
    Pre --> Fine
    Fine --> Base
    Base --> Instruction
    Instruction --> Instruct
    
    subgraph "Primary Use Cases"
        AudioProcessing["Audio Processing\n- ASR\n- Translation\n- Classification"]
        CustomTasks["Custom Tasks\n- Specialized prompting\n- Fine-tuning"]
    end
    
    Base --> AudioProcessing
    Base --> CustomTasks
```

Sources: [README.md:24-30](), [README_CN.md:25-31]()

## 2. Base Model vs. Instruction-Tuned Model

The key differences between the base model and the instruction-tuned model are:

| Feature | Qwen2-Audio-7B (Base) | Qwen2-Audio-7B-Instruct |
|---------|------------------------|--------------------------|
| Primary purpose | Core audio understanding | Conversational interaction |
| Input format | Special tokens with audio | Structured conversation with audio |
| Prompt style | Format-specific prompts | Natural language instructions |
| Chat template | Not used | Required for conversation history |
| Optimal for | Single-task audio processing, fine-tuning | Multi-turn conversations, zero-shot tasks |

Sources: [README.md:225-243](), [README_CN.md:224-242]()

## 3. Loading the Base Model

To load the Qwen2-Audio-7B base model, you need to use the `Qwen2AudioForConditionalGeneration` class and the appropriate processor:

```python
from transformers import AutoProcessor, Qwen2AudioForConditionalGeneration

model = Qwen2AudioForConditionalGeneration.from_pretrained("Qwen/Qwen2-Audio-7B", trust_remote_code=True)
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B", trust_remote_code=True)
```

Note that the base model requires the `trust_remote_code=True` parameter when loading.

Sources: [README.md:232-233](), [README_CN.md:231-232]()

## 4. Input Formatting for Base Model

The base model uses special tokens to understand the structure of the input:

```mermaid
flowchart LR
    subgraph "Base Model Prompt Structure"
        A["Audio Marker\n<|audio_bos|>"]
        B["Audio Placeholder\n<|AUDIO|>"]
        C["Audio End Marker\n<|audio_eos|>"]
        D["Task Specification\ne.g., 'Generate the caption in English:'"]
    end
    A --> B --> C --> D
```

A typical prompt for the base model follows this pattern:
```
<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:
```

The special tokens:
- `<|audio_bos|>` - Audio beginning marker
- `<|AUDIO|>` - Placeholder where actual audio features will be inserted
- `<|audio_eos|>` - Audio ending marker

After these special tokens, you can specify the task you want the model to perform.

Sources: [README.md:235](), [README_CN.md:235]()

## 5. Processing Audio Input

To process audio with the base model, you need to:
1. Load the audio file
2. Create the prompt with special tokens
3. Process both the text prompt and audio using the processor

Example:

```python
import librosa
from io import BytesIO
from urllib.request import urlopen

# Create the prompt with special tokens
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:"

# Load audio
url = "https://example.com/audio-file.mp3"
audio, sr = librosa.load(BytesIO(urlopen(url).read()), 
                         sr=processor.feature_extractor.sampling_rate)

# Process inputs
inputs = processor(text=prompt, audios=audio, return_tensors="pt")
```

You can also move the inputs to a specific device if needed:
```python
inputs = {k: v.to("cuda") for k, v in inputs.items()}
# Or simply:
inputs.input_ids = inputs.input_ids.to("cuda")
```

Sources: [README.md:235-238](), [README_CN.md:235-238]()

## 6. Generating Responses

To generate responses with the base model, use the `generate` method:

```python
# Generate text response
generated_ids = model.generate(**inputs, max_length=256)

# Extract only the generated part (excluding input tokens)
generated_ids = generated_ids[:, inputs.input_ids.size(1):]

# Decode the generated tokens to text
response = processor.batch_decode(generated_ids, 
                                  skip_special_tokens=True, 
                                  clean_up_tokenization_spaces=False)[0]
```

The generation process follows this sequence:

```mermaid
flowchart TD
    subgraph "Generation Process"
        Input["Processed Input\n(Audio Features + Prompt)"]
        Encoder["Audio-Text Encoder\nProcesses Combined Input"]
        Generation["Text Generation"]
        Decoder["Decoder\nConverts IDs to Text"]
        Response["Final Text Response"]
    end
    
    Input --> Encoder
    Encoder --> Generation
    Generation --> Decoder
    Decoder --> Response
```

Sources: [README.md:240-242](), [README_CN.md:239-241]()

## 7. Example Use Cases

The base model is particularly well-suited for the following audio processing tasks:

### 7.1 Audio Captioning

```python
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:"
# Load and process audio...
# Generate response...
```

### 7.2 Audio Classification

```python
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Classify this sound into one of these categories: music, speech, noise, animal sounds:"
# Load and process audio...
# Generate response...
```

### 7.3 Speech Transcription (ASR)

```python
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Transcribe the speech:"
# Load and process audio...
# Generate response...
```

### 7.4 Speech Translation

```python
prompt = "<|audio_bos|><|AUDIO|><|audio_eos|>Translate the speech to Chinese:"
# Load and process audio...
# Generate response...
```

The base model has been evaluated on various benchmarks and shows strong performance on:
- Automatic Speech Recognition (ASR)
- Speech-to-Text Translation (S2TT)
- Speech Emotion Recognition (SER)
- Vocal Sound Classification (VSC)

Sources: [README.md:41-66](), [README_CN.md:42-67]()

## 8. Advanced Usage

### 8.1 Batch Processing

You can process multiple audio files in a batch by:

```python
# Create a list of prompts
prompts = [
    "<|audio_bos|><|AUDIO|><|audio_eos|>Generate the caption in English:",
    "<|audio_bos|><|AUDIO|><|audio_eos|>Transcribe the speech:"
]

# Create a list of audio files
audio_files = [audio1, audio2]

# Process inputs in batch
inputs = processor(text=prompts, audios=audio_files, return_tensors="pt", padding=True)

# Generate and process responses as shown earlier
```

### 8.2 Fine-tuning

The base model is suitable for fine-tuning on specific tasks or domains. When fine-tuning:

1. Prepare a dataset with audio-text pairs
2. Format prompts with special tokens
3. Use the HuggingFace Trainer API for fine-tuning

### 8.3 Model Performance Optimization

For optimal performance with the base model:
- Use audio clips under 30 seconds in length
- Set appropriate generation parameters (max_length, temperature, etc.)
- Use batch processing for multiple inputs when possible

Sources: [README.md:80](), [README_CN.md:80]()

## 9. Comparison with Other Systems

The Qwen2-Audio base model fits into the broader ecosystem of audio processing systems:

```mermaid
flowchart TD
    subgraph "Audio Processing Models"
        Whisper["Whisper\n(ASR Focused)"]
        SpeechT5["SpeechT5\n(Speech Processing)"]
        SALMONN["SALMONN\n(Audio-Text)"]
        Qwen2Audio["Qwen2-Audio-7B\n(Unified Audio-Language)"]
    end
    
    subgraph "Capabilities"
        ASR["Automatic Speech Recognition"]
        ST["Speech Translation"]
        ER["Emotion Recognition"]
        SC["Sound Classification"]
        AC["Audio Captioning"]
        VC["Voice Chat"]
    end
    
    Whisper --> ASR
    SpeechT5 --> ASR
    SpeechT5 --> ST
    SALMONN --> ASR
    SALMONN --> ST
    SALMONN --> AC
    
    Qwen2Audio --> ASR
    Qwen2Audio --> ST
    Qwen2Audio --> ER
    Qwen2Audio --> SC
    Qwen2Audio --> AC
```

The Qwen2-Audio-7B base model shows competitive or superior performance compared to specialized models across various benchmarks, making it a versatile choice for many audio processing tasks.

Sources: [README.md:54-66](), [README_CN.md:54-66]()

## 10. Troubleshooting

Common issues when working with the base model:

| Issue | Possible Solution |
|-------|------------------|
| `KeyError: 'qwen2-audio'` | Update transformers: `pip install git+https://github.com/huggingface/transformers` |
| Poor performance with long audio | Trim audio to less than 30 seconds |
| Missing special tokens | Ensure correct prompt format with `<|audio_bos|><|AUDIO|><|audio_eos|>` |
| CUDA out of memory | Reduce batch size or audio length |

Sources: [README.md:70-73](), [README_CN.md:72-76]()

By understanding the base model's capabilities and input requirements, you can leverage its audio processing power for a wide range of applications beyond what's possible with the instruction-tuned model.

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/demo.sh](demo/demo.sh)
- [demo/requirements_web_demo.txt](demo/requirements_web_demo.txt)
- [demo/web_demo_audio.py](demo/web_demo_audio.py)

</details>



The Qwen2-Audio Web Demo provides an interactive graphical interface for testing and experimenting with the Qwen2-Audio models. It allows users to engage with the model through voice chat and audio analysis capabilities without writing code. This document explains how to set up, run, and use the web demo interface.

For information about model usage in code, see [Usage Guide](#3). For installation instructions, see [Installation & Setup](#2).

## 1. Overview

The web demo is built using Gradio and modelscope_studio to create an intuitive chat interface that supports both text and audio inputs. By default, it uses the instruction-tuned model (Qwen2-Audio-7B-Instruct) and provides features for uploading audio files, recording via microphone, and engaging in interactive conversations.

```mermaid
flowchart TD
    User["User"] --> Interface["Web Interface\n(Gradio UI)"]
    Interface --> InputHandling["Input Handling\n(Text + Audio)"]
    InputHandling --> ModelProcessing["Model Processing\nQwen2AudioForConditionalGeneration"]
    ModelProcessing --> ResponseGeneration["Response Generation"]
    ResponseGeneration --> Interface
```

Sources: [demo/web_demo_audio.py:103-145]()

## 2. System Requirements

The web demo has minimal dependencies but requires Python and the following packages:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| gradio | 4.31.3 | Web interface framework |
| modelscope-studio | latest | Enhanced UI components |
| transformers | latest | Model loading and inference |
| torch | latest | Tensor operations and model execution |
| librosa | latest | Audio processing |

Sources: [demo/requirements_web_demo.txt:1-2](), [demo/web_demo_audio.py:1-4]()

## 3. Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/QwenLM/Qwen2-Audio.git
   cd Qwen2-Audio
   ```

2. Install the required dependencies:
   ```bash
   pip install -r demo/requirements_web_demo.txt
   pip install transformers torch librosa
   ```

Sources: [demo/requirements_web_demo.txt:1-2]()

## 4. Running the Web Demo

### 4.1 Simple Launch

To start the web demo with default settings:

```bash
python demo/web_demo_audio.py
```

This will:
- Load the Qwen2-Audio-7B-Instruct model
- Launch the interface on http://127.0.0.1:8000
- Use GPU acceleration if available

Sources: [demo/web_demo_audio.py:146-164]()

### 4.2 Launch Options

The web demo provides several command-line options for customization:

| Option | Description | Default |
|--------|-------------|---------|
| `-c`, `--checkpoint-path` | Model checkpoint path | Qwen/Qwen2-Audio-7B-Instruct |
| `--cpu-only` | Run without GPU acceleration | False |
| `--inbrowser` | Open in browser automatically | False |
| `--server-port` | Port for the web server | 8000 |
| `--server-name` | Server address | 127.0.0.1 |

Example with custom settings:
```bash
python demo/web_demo_audio.py --checkpoint-path "path/to/custom/model" --server-port 8080 --inbrowser
```

Sources: [demo/web_demo_audio.py:10-23](), [demo/web_demo_audio.py:140-145]()

### 4.3 Distributed Launch

For advanced users, the repository provides a script to launch the demo in distributed mode:

```bash
bash demo/demo.sh
```

This script sets up distributed processing across multiple GPUs or nodes, which can be useful for handling larger models or higher traffic.

```mermaid
flowchart LR
    Start["demo.sh"] --> SetEnv["Set Environment\nVariables"]
    SetEnv --> LaunchDist["torch.distributed.launch"]
    LaunchDist --> WebDemo["web_demo_audio.py"]
    WebDemo --> GradioInterface["Gradio Interface\n(Port 9001)"]
```

Sources: [demo/demo.sh:1-14]()

## 5. Web Interface Components

The web interface is composed of several key components that facilitate interaction with the Qwen2-Audio model:

```mermaid
flowchart TD
    WebUI["Web UI"] --> Header["Header\n(Logo and Links)"]
    WebUI --> Chatbot["Chatbot Display\n(mgr.Chatbot)"]
    WebUI --> InputArea["Input Area\n(mgr.MultimodalInput)"]
    WebUI --> Controls["Control Buttons"]
    
    InputArea --> TextInput["Text Input"]
    InputArea --> AudioUpload["Audio Upload\n(upload_button_props)"]
    InputArea --> Microphone["Microphone Input\n(sources=['microphone'])"]
    
    Controls --> ClearButton["Clear History Button\n(empty_bin)"]
    Controls --> RegenerateButton["Regenerate Button\n(regen_btn)"]
```

Sources: [demo/web_demo_audio.py:104-138]()

## 6. User Interaction Flow

The following diagram illustrates the flow of interactions in the web demo:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant Processor as AutoProcessor
    participant Model as Qwen2AudioForConditionalGeneration
    
    User->>WebUI: Enter text or upload audio
    WebUI->>WebUI: add_text() or add_file()
    WebUI->>Processor: apply_chat_template()
    Note over Processor: Formats conversation history
    WebUI->>Processor: Process audio with librosa
    Processor->>Model: Generate response
    Model->>Processor: Return generated_ids
    Processor->>WebUI: batch_decode() response
    WebUI->>User: Display response in chatbot
```

Sources: [demo/web_demo_audio.py:26-40](), [demo/web_demo_audio.py:70-100]()

## 7. Key Features

### 7.1 Multimodal Input

The web demo supports multiple input modes:

1. **Text-only input**: Type questions or instructions in the text box
2. **Audio upload**: Upload audio files for analysis or transcription
3. **Microphone recording**: Record voice directly through the browser

The `MultimodalInput` component consolidates these input methods into a single interface element.

Sources: [demo/web_demo_audio.py:120-126](), [demo/web_demo_audio.py:26-40]()

### 7.2 Conversation Management

The demo maintains conversation history through the following mechanisms:

1. **Task History**: Stores structured conversation data for the model
2. **Chatbot Display**: Presents conversation in a user-friendly format
3. **Clear History**: Resets the conversation state
4. **Regenerate**: Allows regenerating the last response

Sources: [demo/web_demo_audio.py:55-67](), [demo/web_demo_audio.py:127-138]()

## 8. Technical Implementation

### 8.1 Model Loading and Processing

The web demo loads the Qwen2-Audio model and processor using the Hugging Face Transformers library:

```mermaid
flowchart LR
    Start["Main"] --> LoadModel["Load Model\nQwen2AudioForConditionalGeneration"]
    Start --> LoadProcessor["Load Processor\nAutoProcessor"]
    LoadModel --> ConfigureGen["Configure Generation\nmax_new_tokens=2048"]
    LoadModel --> LaunchDemo["Launch Demo\n_launch_demo()"]
```

The model is loaded with automatic device mapping (GPU if available) and configured with appropriate generation parameters.

Sources: [demo/web_demo_audio.py:148-164]()

### 8.2 Input Processing Pipeline

When a user submits input, the following processes occur:

1. Text and audio inputs are captured and structured
2. The conversation history is updated
3. The processor formats the conversation using the chat template
4. Audio files are loaded and processed with librosa
5. The model generates a response
6. The response is decoded and displayed

Sources: [demo/web_demo_audio.py:70-100]()

## 9. Troubleshooting

If you encounter issues with the web demo, try the following:

1. **Model loading errors**: Ensure you have sufficient GPU memory or use `--cpu-only` option
2. **Audio processing issues**: Verify that librosa is properly installed
3. **Port conflicts**: Change the server port with `--server-port`
4. **Interface not loading**: Check network settings and try `--server-name 0.0.0.0` for external access

## 10. Examples

The web demo supports various use cases:

1. **Voice-only chat**: Speak into the microphone and receive text responses
2. **Audio analysis**: Upload audio files and ask questions about them
3. **Mixed mode**: Combine audio uploads with text questions

Sources: [demo/web_demo_audio.py:26-47]()

## 11. Summary

The Qwen2-Audio Web Demo provides an accessible way to interact with the Qwen2-Audio models without writing code. It supports multimodal inputs including text, uploaded audio files, and microphone recordings. The interface is built with Gradio and modelscope_studio, offering a user-friendly experience for testing and demonstrating the model's capabilities.

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the evaluation framework for Qwen2-Audio models. It outlines the evaluation tasks, datasets, metrics, and processes used to assess model performance across various audio understanding and generation capabilities. For detailed information about specific evaluation tasks, please refer to the following subpages:

- [ASR Evaluation](#5.1) - Automatic Speech Recognition evaluation details
- [Emotion Recognition Evaluation](#5.2) - Speech Emotion Recognition evaluation details
- [Audio Chat Evaluation](#5.3) - Audio chat capabilities evaluation using AIR-Bench

Sources: [README.md:39-66](), [README_CN.md:41-68](), [eval_audio/EVALUATION.md:1-21]()

## Evaluation Tasks Overview

Qwen2-Audio models are evaluated on a diverse set of standard benchmarks covering different aspects of audio understanding and generation:

| Task | Description | Datasets | Metric |
|------|-------------|----------|--------|
| ASR | Automatic Speech Recognition | LibriSpeech, Common Voice, Fleurs, Aishell2 | WER (Word Error Rate) |
| S2TT | Speech-to-Text Translation | CoVoST2 | BLEU Score |
| SER | Speech Emotion Recognition | MELD | Accuracy (ACC) |
| VSC | Vocal Sound Classification | VocalSound | Accuracy (ACC) |
| AIR-Bench | Audio Intelligence & Reasoning Benchmark | Fisher, SpokenWOZ, IEMOCAP, Common Voice, Clotho, MusicCaps, AudioCaps | GPT-4 Evaluation |

The combination of these tasks provides a comprehensive assessment of the models' capabilities across different audio modalities, languages, and application scenarios.

Sources: [README.md:39-44](), [README_CN.md:41-46]()

## Evaluation Framework Architecture

The evaluation system follows a structured approach to assess model performance across different tasks:

```mermaid
flowchart TD
    subgraph "Datasets"
        ASRds["ASR Datasets
        (LibriSpeech, Common Voice, 
        Fleurs, Aishell2)"]
        S2TTds["S2TT Datasets
        (CoVoST2)"]
        SERds["SER Datasets
        (MELD)"]
        VSCds["VSC Datasets
        (VocalSound)"]
        Chatds["AIR-Bench Datasets
        (Fisher, SpokenWOZ, etc.)"]
    end
    
    subgraph "Evaluation Scripts"
        ASRscript["evaluate_asr.py"]
        STscript["evaluate_st.py"]
        Emotionscript["evaluate_emotion.py"]
        AQAscript["evaluate_aqa.py"]
        Chatscript["evaluate_chat.py"]
    end
    
    subgraph "Models"
        Base["Qwen2-Audio-7B"]
        Instruct["Qwen2-Audio-7B-Instruct"]
    end
    
    subgraph "Metrics"
        WER["Word Error Rate (WER)"]
        BLEU["BLEU Score"]
        ACC["Accuracy (ACC)"]
        GPT4["GPT-4 Evaluation"]
    end
    
    ASRds --> ASRscript
    S2TTds --> STscript
    SERds --> Emotionscript
    VSCds --> AQAscript
    Chatds --> Chatscript
    
    Base -->|Evaluate| ASRscript
    Base -->|Evaluate| STscript
    Base -->|Evaluate| Emotionscript
    Base -->|Evaluate| AQAscript
    
    Instruct -->|Evaluate| ASRscript
    Instruct -->|Evaluate| STscript
    Instruct -->|Evaluate| Emotionscript
    Instruct -->|Evaluate| AQAscript
    Instruct -->|Evaluate| Chatscript
    
    ASRscript --> WER
    STscript --> BLEU
    Emotionscript --> ACC
    AQAscript --> ACC
    Chatscript --> GPT4
    
    WER --> Results["Evaluation Results"]
    BLEU --> Results
    ACC --> Results
    GPT4 --> Results
```

The framework uses distributed evaluation scripts that load datasets, process them through the models, and compute appropriate metrics for each task. Results are collected and compared with other state-of-the-art models.

Sources: [eval_audio/EVALUATION.md:19-172](), [README.md:45-66](), [README_CN.md:47-68]()

## Evaluation Process Flow

The following diagram illustrates the typical flow of the evaluation process:

```mermaid
sequenceDiagram
    participant User
    participant DistLauncher as "torch.distributed.launch"
    participant EvalScript as "Evaluation Script"
    participant Model as "Qwen2-Audio Model"
    participant DataLoader
    participant MetricCalculator
    
    User->>DistLauncher: Launch with nproc_per_node
    DistLauncher->>EvalScript: Run with distributed setup
    EvalScript->>DataLoader: Load dataset samples
    EvalScript->>Model: Load model checkpoint
    
    loop For each batch
        DataLoader->>EvalScript: Provide batch
        EvalScript->>Model: Forward pass
        Model->>EvalScript: Model outputs
        EvalScript->>MetricCalculator: Compute metrics
    end
    
    MetricCalculator->>EvalScript: Aggregate metrics
    EvalScript->>User: Return evaluation results
```

This process is designed to efficiently evaluate models on large datasets using distributed processing, which significantly reduces evaluation time.

Sources: [eval_audio/EVALUATION.md:46-58](), [eval_audio/EVALUATION.md:76-85](), [eval_audio/EVALUATION.md:108-116](), [eval_audio/EVALUATION.md:138-146](), [eval_audio/EVALUATION.md:164-172]()

## Evaluation Tasks and Datasets

### Automatic Speech Recognition (ASR)

ASR evaluation measures the model's ability to transcribe spoken language into text accurately. The evaluation is performed on multiple datasets covering different languages, accents, and recording conditions:

- **LibriSpeech**: English audiobook recordings (dev-clean, dev-other, test-clean, test-other splits)
- **Common Voice 15**: Multilingual dataset (en, zh, yue, fr)
- **Fleurs**: Multilingual dataset (zh)
- **Aishell2**: Mandarin Chinese dataset (Mic, iOS, Android)

Performance is measured using Word Error Rate (WER), where lower values indicate better performance.

Sources: [README.md:54-62](), [README_CN.md:56-64](), [eval_audio/EVALUATION.md:19-58]()

### Speech-to-Text Translation (S2TT)

S2TT evaluation assesses the model's ability to translate spoken content from one language to another. The evaluation uses:

- **CoVoST2**: A multilingual speech-to-text translation dataset covering various language pairs (en-de, de-en, en-zh, zh-en, es-en, fr-en, it-en)

Performance is measured using BLEU scores, where higher values indicate better translation quality.

Sources: [README.md:55-63](), [README_CN.md:57-65](), [eval_audio/EVALUATION.md:59-85]()

### Speech Emotion Recognition (SER)

SER evaluation tests the model's ability to recognize emotions from speech:

- **MELD**: Multimodal EmotionLines Dataset containing emotion labels for dialogues

Performance is measured using accuracy (ACC), with higher values indicating better emotion recognition capabilities.

Sources: [README.md:63](), [README_CN.md:65](), [eval_audio/EVALUATION.md:87-116]()

### Vocal Sound Classification (VSC)

VSC evaluation focuses on the model's ability to classify non-verbal vocal sounds:

- **VocalSound**: A dataset containing various non-verbal human vocal sounds

Performance is measured using accuracy (ACC), with higher values indicating better classification performance.

Sources: [README.md:63](), [README_CN.md:65](), [eval_audio/EVALUATION.md:119-146]()

### Audio Intelligence & Reasoning (AIR-Bench)

AIR-Bench evaluates the model's comprehensive audio understanding and reasoning capabilities across various scenarios:

- **Chat-Benchmark-Speech**: Evaluates speech understanding using Fisher, SpokenWOZ, IEMOCAP, and Common Voice datasets
- **Chat-Benchmark-Sound**: Evaluates environmental sound understanding using Clotho dataset
- **Chat-Benchmark-Music**: Evaluates music understanding using MusicCaps dataset
- **Chat-Benchmark-Mixed-Audio**: Evaluates mixed audio understanding using Common Voice, AudioCaps, and MusicCaps

Performance is measured through GPT-4 evaluation, which assesses the quality, relevance, and accuracy of the model's responses.

Sources: [README.md:64](), [README_CN.md:66](), [eval_audio/EVALUATION.md:148-172]()

## Evaluation Results

Qwen2-Audio models have demonstrated strong performance across all evaluation tasks. The radar chart below shows the comparative performance of Qwen2-Audio against other audio-language models:

```mermaid
%%{init: {"flowchart": {"curve": "linear", "defaultRenderer": "classic"}} }%%
graph TD
    subgraph "Radar Chart Representation"
        Performance["<strong>Performance Comparison</strong>
        - ASR (Qwen2-Audio: Strong)
        - S2TT (Qwen2-Audio: Strong)
        - SER (Qwen2-Audio: Competitive)
        - VSC (Qwen2-Audio: Best)
        - AIR-Bench (Qwen2-Audio: Best)"]
    end
```

Key results include:
- **ASR**: WER of 1.7 (dev-clean), 3.6 (dev-other), 1.7 (test-clean), 4.0 (test-other) on LibriSpeech
- **S2TT**: BLEU scores of 29.6 (en-de), 33.6 (de-en), 45.6 (en-zh), 24.0 (zh-en) on CoVoST2
- **SER**: 53.5% accuracy on MELD
- **VSC**: 93.95% accuracy on VocalSound
- **AIR-Bench**: GPT-4 evaluation scores of 7.24 (Speech), 6.83 (Sound), 6.73 (Music), 6.42 (Mixed-Audio)

Full evaluation results are available in the README, showing Qwen2-Audio's performance compared to other models like SpeechT5, SALMONN, Whisper, and Gemini-1.5-pro.

Sources: [README.md:45-66](), [README_CN.md:47-68]()

## Running Evaluations

To reproduce the evaluation results, you'll need to:

1. Install the required dependencies:
```bash
pip install evaluate sacrebleu==1.5.1 edit_distance editdistance jiwer scikit-image textdistance sed_eval more_itertools zhconv
```

2. Download and prepare the evaluation datasets

3. Run the appropriate evaluation script for each task using distributed processing:

```bash
python -m torch.distributed.launch --use_env \
    --nproc_per_node 8 --nnodes 1 \
    evaluate_asr.py \
    --checkpoint [model_checkpoint] \
    --dataset [dataset_name] \
    --batch-size 20 \
    --num-workers 2
```

The repository provides specific instructions for setting up and running evaluations for each task in the [eval_audio/EVALUATION.md]() file.

Sources: [eval_audio/EVALUATION.md:1-172]()

## Evaluation Framework Components

The evaluation framework consists of several key components:

```mermaid
classDiagram
    class EvaluationScript {
        +parse_args()
        +setup_distributed()
        +load_model(checkpoint)
        +load_dataset(dataset_name)
        +run_evaluation()
        +compute_metrics()
        +report_results()
    }
    
    class DatasetLoader {
        +load_dataset(dataset_name)
        +tokenize_references()
        +preprocess_audio()
    }
    
    class ModelWrapper {
        +load_model(checkpoint)
        +forward_pass(inputs)
        +tokenize_outputs()
        +batch_inference()
    }
    
    class MetricsCalculator {
        +compute_wer()
        +compute_bleu()
        +compute_accuracy()
        +compute_gpt4_score()
    }
    
    EvaluationScript --> DatasetLoader: uses
    EvaluationScript --> ModelWrapper: uses
    EvaluationScript --> MetricsCalculator: uses
    
    DatasetLoader --> ModelWrapper: provides data to
    ModelWrapper --> MetricsCalculator: provides outputs to
```

These components work together to facilitate a standardized and efficient evaluation process across different tasks and datasets.

Sources: [eval_audio/EVALUATION.md:46-58](), [eval_audio/EVALUATION.md:76-85](), [eval_audio/EVALUATION.md:108-116](), [eval_audio/EVALUATION.md:138-146](), [eval_audio/EVALUATION.md:164-172]()

## Conclusion

The Qwen2-Audio evaluation system provides a comprehensive framework for assessing model performance across a wide range of audio understanding and generation tasks. The results demonstrate that Qwen2-Audio models achieve state-of-the-art performance on many benchmarks, particularly in ASR, S2TT, VSC, and AIR-Bench tasks.

The evaluation framework is designed to be extensible and reproducible, allowing for consistent assessment of model improvements and comparisons with other approaches. By covering diverse tasks and datasets, the evaluation system ensures that Qwen2-Audio models are robust and versatile across different applications and use cases.

Sources: [README.md:39-66](), [README_CN.md:41-68](), [eval_audio/EVALUATION.md:1-172]()

---

# Page: ASR Evaluation

# ASR Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md)
- [eval_audio/evaluate_asr.py](eval_audio/evaluate_asr.py)

</details>



This document details the methodology, implementation, and results of Automatic Speech Recognition (ASR) evaluation for the Qwen2-Audio models. ASR is a fundamental capability of audio language models, measuring how accurately the model can transcribe spoken language into text. For information about other evaluation aspects like Speech Emotion Recognition, see [Emotion Recognition Evaluation](#5.2).

## Overview

ASR evaluation in Qwen2-Audio measures the model's ability to accurately transcribe speech across multiple languages and acoustic conditions. The evaluation process involves running the model on standardized speech datasets and calculating Word Error Rate (WER), the primary metric for ASR quality.

```mermaid
flowchart TD
    subgraph "ASR Evaluation Process"
        A["Audio Dataset Loading"] --> B["Model Inference"]
        B --> C["Text Normalization"]
        C --> D["WER Calculation"]
        D --> E["Results Analysis"]
    end
```

Sources: [eval_audio/evaluate_asr.py](), [eval_audio/EVALUATION.md]()

## Evaluation Datasets

Qwen2-Audio's ASR capabilities are evaluated on four major benchmark datasets covering multiple languages and domains:

| Dataset | Languages | Split | Description |
|---------|-----------|-------|-------------|
| LibriSpeech | English | dev-clean, dev-other, test-clean, test-other | Audiobook recordings with varying acoustic conditions |
| Common Voice 15 | English, Chinese, Cantonese, French | dev, test | Crowdsourced speech in multiple languages and accents |
| Fleurs | Chinese | dev, test | Google's Few-shot Learning Evaluation of Universal Representations |
| Aishell2 | Chinese | test | Mobile recordings in different acoustic environments (Mic, iOS, Android) |

The evaluation datasets represent diverse speaking conditions, language variations, and acoustic environments to comprehensively test the model's ASR capabilities.

Sources: [eval_audio/EVALUATION.md:21-30](), [README.md:41-44]()

## Evaluation Methodology

### Text Processing Pipeline

A critical aspect of ASR evaluation is proper text normalization to ensure fair comparison between the model's output and ground truth. The evaluation system implements language-specific normalization:

```mermaid
flowchart TD
    subgraph "Text Normalization Pipeline"
        A["Raw Text"] --> B["Special Token Removal"]
        B --> C{"Language Selection"}
        C -->|"English"| D["English Normalizer\n(Case, Punctuation)"]
        C -->|"Chinese"| E["Chinese Normalizer\n(Character Conversion)"]
        C -->|"Cantonese"| F["Convert to Simplified\n+ Chinese Normalizer"]
        C -->|"Other"| G["Basic Normalizer"]
        D & E & F & G --> H["Tokenization"]
        H --> I["WER Calculation"]
    end
```

Sources: [eval_audio/evaluate_asr.py:117-162]()

### Evaluation Process

The ASR evaluation follows this implementation flow:

1. **Dataset Loading**: Audio samples and reference transcriptions are loaded from JSONL files
2. **Model Inference**: The audio is processed through the Qwen2-Audio model
3. **Text Normalization**: Both reference and predicted texts are normalized
4. **WER Calculation**: Word Error Rate is computed for each sample and aggregated
5. **Results Reporting**: Results are categorized by source/split and reported

Sources: [eval_audio/evaluate_asr.py:165-270]()

## Implementation Details

### Code Structure

The ASR evaluation implementation consists of several key components:

```mermaid
flowchart TD
    subgraph "ASR Evaluation Components"
        A["AudioDataset\nData loading class"] --> B["InferenceSampler\nDistributed evaluation"]
        C["Normalizers\nLanguage-specific text\nnormalization"] --> D["compute_wer\nMetric calculation"]
        E["collate_fn\nBatch preparation"] --> F["Main evaluation loop"]
        A & B & C & D & E --> F
    end
```

Sources: [eval_audio/evaluate_asr.py]()

### Text Normalization

The evaluation system applies different text normalization strategies based on the language:

- **English**: Uses `EnglishTextNormalizer` to handle case normalization, punctuation, and common English-specific patterns
- **Chinese**: Uses `TextNorm` with specific Chinese text normalization rules
- **Cantonese**: First converts to Simplified Chinese using `zhconv` then applies Chinese normalization
- **Other languages**: Uses `BasicTextNormalizer` for general cleanup

The normalized text is then tokenized for WER calculation using the `EvaluationTokenizer`, which supports character-level tokenization for Chinese and word-level for other languages.

Sources: [eval_audio/evaluate_asr.py:117-162]()

### Distributed Evaluation

The evaluation script supports distributed processing to handle large datasets efficiently:

```mermaid
flowchart LR
    subgraph "Distributed Evaluation Architecture"
        A["Input Dataset"] --> B["Data Sharding\nInferenceSampler"]
        B --> C["Multiple GPU Workers\nProcess Shards"]
        C --> D["Gather Results\nAll-gather"]
        D --> E["Centralized\nMetric Calculation"]
    end
```

The `InferenceSampler` class divides the dataset among available GPUs, and results are aggregated using PyTorch's distributed communication primitives.

Sources: [eval_audio/evaluate_asr.py:91-115](), [eval_audio/evaluate_asr.py:217-236]()

## Running Evaluation

To run ASR evaluation on a specific dataset:

```bash
python -m torch.distributed.launch --use_env \
    --nproc_per_node ${NPROC_PER_NODE:-8} --nnodes 1 \
    evaluate_asr.py \
    --checkpoint [model_checkpoint] \
    --dataset [dataset_name] \
    --batch-size 20 \
    --num-workers 2
```

Where `dataset_name` is one of: `librispeech`, `aishell2`, `cv15_en`, `cv15_zh`, `cv15_yue`, `cv15_fr`, or `fluers_zh`.

Sources: [eval_audio/EVALUATION.md:48-58]()

## Results and Comparison

### Performance Metrics

Qwen2-Audio demonstrates state-of-the-art or competitive performance on ASR tasks across multiple languages. The primary metric, Word Error Rate (WER), measures the percentage of incorrectly transcribed words (lower is better).

| Dataset | Split | Qwen2-Audio WER | Comparison Models |
|---------|-------|----------------|-------------------|
| LibriSpeech | dev-clean | 1.3 / 1.7* | SpeechT5 (2.1), Qwen-Audio (1.8) |
| LibriSpeech | dev-other | 3.4 / 3.6* | SpeechT5 (5.5), Qwen-Audio (4.0) |
| LibriSpeech | test-clean | 1.6 / 1.7* | SpeechT5 (2.4), Qwen-Audio (2.0) |
| LibriSpeech | test-other | 3.6 / 4.0* | SpeechT5 (5.8), Qwen-Audio (4.2) |
| Common Voice 15 | en | 8.6 / 8.7* | Whisper-large-v3 (9.3) |
| Common Voice 15 | zh | 6.9 / 6.5* | Whisper-large-v3 (12.8) |
| Common Voice 15 | yue | 5.9 / 5.9* | Whisper-large-v3 (10.9) |
| Common Voice 15 | fr | 9.6 / 9.6* | Whisper-large-v3 (10.8) |
| Fleurs | zh | 7.5 / 7.0* | Whisper-large-v3 (7.7) |
| Aishell2 | Mic | 3.0 / 3.2* | MMSpeech-base (4.5), Qwen-Audio (3.3) |
| Aishell2 | iOS | 3.0 / 3.1* | MMSpeech-base (3.9), Qwen-Audio (3.1) |
| Aishell2 | Android | 2.9 / 2.9* | MMSpeech-base (4.0), Qwen-Audio (3.3) |

*Note: Values with asterisk (*) represent results after converting to Hugging Face format.

Sources: [README.md:54-64]()

### Key Observations

1. **Multilingual Capability**: Qwen2-Audio demonstrates strong ASR performance across English, Chinese, Cantonese, and French, showing its versatility as a multilingual model.

2. **Acoustic Robustness**: Performance on challenging conditions (LibriSpeech "other" splits, different recording devices in Aishell2) shows the model's robustness to various acoustic environments.

3. **Improvement over Previous Generation**: Qwen2-Audio shows significant improvement over the previous Qwen-Audio model, particularly on more challenging LibriSpeech subsets.

4. **Framework Conversion Impact**: The performance slightly changes after conversion to the Hugging Face format, though the differences are generally minor.

Sources: [README.md:51-64]()

## Conclusion

Qwen2-Audio demonstrates exceptional ASR capabilities across languages and acoustic conditions. The evaluation methodology described in this document provides a comprehensive and fair assessment of the model's speech recognition performance, confirming its position as a state-of-the-art audio language model.

The ASR evaluation is just one component of Qwen2-Audio's full evaluation suite, which also includes Speech-to-Text Translation, Speech Emotion Recognition, Vocal Sound Classification, and various chat benchmarks.

---

# Page: Emotion Recognition Evaluation

# Emotion Recognition Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md)
- [eval_audio/evaluate_emotion.py](eval_audio/evaluate_emotion.py)

</details>



This document details the Speech Emotion Recognition (SER) evaluation methodology and results for the Qwen2-Audio models. Speech emotion recognition is the task of identifying human emotions from speech audio, which is one of the key capabilities of Qwen2-Audio. This evaluation measures how well the model can recognize emotional states from speech samples.

## Overview of Emotion Recognition Evaluation

Speech Emotion Recognition evaluation tests the model's ability to identify emotional states expressed in audio speech samples. The evaluation measures how accurately the model can classify emotions such as happiness, sadness, anger, neutral, etc., from spoken utterances.

```mermaid
flowchart TD
    subgraph "Emotion Recognition Evaluation Process"
        dataset["MELD Dataset"]
        featureExtraction["Audio Feature Extraction"]
        modelProcessing["Model Processing"]
        prediction["Emotion Prediction"]
        evaluation["Evaluation Metrics \n(Accuracy)"]
        
        dataset --> featureExtraction
        featureExtraction --> modelProcessing
        modelProcessing --> prediction
        prediction --> evaluation
    end
```

Sources: [eval_audio/evaluate_emotion.py:1-196](), [README.md:41-66]()

## Evaluation Dataset

The Qwen2-Audio emotion recognition capability is evaluated on the MELD (Multimodal EmotionLines Dataset) benchmark.

### MELD Dataset

MELD is a multimodal emotion recognition dataset collected from the TV series "Friends", containing audio-visual conversational data with emotion annotations. For the Qwen2-Audio evaluation, only the audio portions are used.

Key characteristics of the MELD dataset:
- Contains real-world emotional expressions in conversational contexts
- Includes multiple speakers and diverse emotional expressions
- Provides annotations for 7 emotion categories: anger, disgust, fear, joy, neutral, sadness, and surprise
- Used widely in academic research for benchmarking emotion recognition systems

```mermaid
flowchart LR
    subgraph "Dataset Structure"
        MELDdataset["MELD Dataset"]
        audioFiles["Audio Files"]
        annotations["Emotion Annotations"]
        metaData["Metadata \n(Speaker, Scene info)"]
        MELDdataset --> audioFiles
        MELDdataset --> annotations
        MELDdataset --> metaData
    end
    
    subgraph "Evaluation Pipeline Components"
        audioProcessor["AudioProcessor"]
        emotionModel["Qwen2AudioForConditionalGeneration"]
        metricCalculator["Accuracy Score Calculator"]
        
        audioFiles -.-> audioProcessor
        annotations -.-> metricCalculator
        audioProcessor --> emotionModel
        emotionModel --> metricCalculator
    end
```

Sources: [eval_audio/evaluate_emotion.py:18-21](), [eval_audio/EVALUATION.md:88-103]()

## Technical Implementation

The emotion recognition evaluation is implemented in the `evaluate_emotion.py` script, which processes the MELD dataset and evaluates the model's performance.

### Data Processing Pipeline

```mermaid
flowchart TD
    inputData["MELD Dataset JSON Lines"]
    dataLoading["AudioDataset Loading"]
    collation["Batch Collation"]
    modelInput["Model Input Processing"]
    generation["Response Generation"]
    decoding["Response Decoding"]
    scoring["Accuracy Calculation"]
    
    inputData --> dataLoading
    dataLoading --> collation
    collation --> modelInput
    modelInput --> generation
    generation --> decoding
    decoding --> scoring
    
    subgraph "Data Flow Components"
        dataLoading --> |"Audio path,\nPrompt text,\nGround truth"| collation
        collation --> |"Processed audio features,\nTokenized text"| modelInput
        modelInput --> |"input_ids,\nattention_mask"| generation
        generation --> |"output_ids"| decoding
        decoding --> |"Text predictions"| scoring
    end
```

Sources: [eval_audio/evaluate_emotion.py:23-44](), [eval_audio/evaluate_emotion.py:46-63]()

### Evaluation Process

The evaluation process consists of the following steps:

1. **Dataset Loading**: The MELD evaluation dataset is loaded from a JSONL file containing audio paths, prompts, and ground truth emotion labels.

2. **Audio Processing**: Audio files are read and processed using the model's processor to extract features and convert them to model-compatible format.

3. **Model Inference**: Processed audio and text are passed through the Qwen2-Audio model to generate responses.

4. **Response Parsing**: Model outputs are decoded to extract the predicted emotion.

5. **Accuracy Calculation**: Predictions are compared with ground truth labels to calculate the accuracy score.

The evaluation script supports distributed evaluation to speed up the process across multiple GPUs.

Key components in the implementation:

- `AudioDataset`: Handles loading and preprocessing of audio data
- `collate_fn`: Batches data samples together for efficient processing
- `InferenceSampler`: Manages data distribution across multiple processes in distributed mode
- Accuracy scoring using scikit-learn's `accuracy_score`

Sources: [eval_audio/evaluate_emotion.py:92-195]()

### Running the Evaluation

The emotion recognition evaluation can be run using the following command:

```bash
python -m torch.distributed.launch --use-env \
    --nproc_per_node ${NPROC_PER_NODE:-8} --nnodes 1 \
    evaluate_emotion.py \
    --checkpoint [model_checkpoint] \
    --dataset meld \
    --batch-size 8 \
    --num-workers 2
```

Where:
- `--checkpoint`: Path to the Qwen2-Audio model checkpoint (default: "Qwen/Qwen2-Audio-7B")
- `--dataset`: Dataset to evaluate (for SER, this is set to "meld")
- `--batch-size`: Batch size for processing (default: 8)
- `--num-workers`: Number of worker processes for data loading (default: 2)

Sources: [eval_audio/EVALUATION.md:107-116]()

## Evaluation Results

The table below shows the performance of Qwen2-Audio models on the MELD dataset for emotion recognition, compared with other state-of-the-art models:

| Model | Accuracy (ACC) |
|-------|---------------|
| WavLM-large | 0.542 |
| Qwen-Audio | **0.557** |
| Qwen2-Audio (original) | 0.553 |
| Qwen2-Audio (HF conversion) | 0.535 |

The results indicate that:

1. Qwen-Audio and Qwen2-Audio both outperform the WavLM-large baseline model
2. The original Qwen-Audio model achieves slightly higher accuracy than Qwen2-Audio
3. There is a small performance drop after converting to the Hugging Face format

It's worth noting that the performance differences between these models are relatively small, indicating that all versions provide comparable emotion recognition capabilities.

Sources: [README.md:56-65](), [README_CN.md:58-67]()

## Implementation Details

### Prompt Format

For emotion recognition, the model uses a special prompt format that includes audio tokens:

```
<|audio_bos|><|AUDIO|><|audio_eos|>[emotion recognition prompt]
```

Where:
- `<|audio_bos|>`, `<|AUDIO|>`, and `<|audio_eos|>` are special tokens for audio input
- The emotion recognition prompt guides the model to identify the emotion

The model then generates a response indicating the detected emotion in the audio.

### Error Analysis

When evaluating emotion recognition, common challenges include:

1. Ambiguous emotional expressions in natural speech
2. Cultural and contextual variations in emotional expression
3. Low-intensity emotions that are difficult to distinguish
4. Mixed emotions that don't clearly fit into a single category

The accuracy metric provides a straightforward measure of the model's overall performance but doesn't capture these nuances.

Sources: [eval_audio/evaluate_emotion.py:36-38]()

## Conclusion

The emotion recognition evaluation results demonstrate that Qwen2-Audio models possess strong capabilities in identifying emotions from speech. With accuracy scores above 0.53, both Qwen-Audio and Qwen2-Audio outperform the specialized WavLM-large model, showing the effectiveness of the training approach and model architecture for speech understanding tasks.

For more information on other evaluation aspects of Qwen2-Audio, refer to:
- [ASR Evaluation](#5.1) for speech recognition performance
- [Audio Chat Evaluation](#5.3) for interactive audio chat capabilities

---

# Page: Audio Chat Evaluation

# Audio Chat Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md)
- [eval_audio/evaluate_chat.py](eval_audio/evaluate_chat.py)

</details>



## Purpose and Scope

This document details the methodology, process, and results of evaluating Qwen2-Audio's conversational capabilities when processing audio inputs. The evaluation focuses specifically on the model's ability to understand and respond appropriately to audio-based conversations using the AIR-Bench framework. For information about other evaluation aspects like ASR or Emotion Recognition, please refer to [ASR Evaluation](#5.1) and [Emotion Recognition Evaluation](#5.2).

Sources: [README.md:39-44](), [README_CN.md:41-47]()

## AIR-Bench Evaluation Framework

AIR-Bench (Audio Intelligence & Reasoning Benchmark) is a comprehensive evaluation framework specifically designed to assess the conversational capabilities of audio language models. Unlike standard metrics like WER (Word Error Rate) or BLEU scores, AIR-Bench evaluates the quality of responses generated by models in conversational contexts involving audio.

```mermaid
flowchart TD
    subgraph "AIR-Bench Framework"
        DS["Datasets"]
        Eval["Evaluation Process"]
        Metrics["Metrics: GPT-4 Scoring"]
    end
    
    subgraph "Benchmark Categories"
        Speech["Chat-Benchmark-Speech<br>(Fisher, SpokenWOZ, IEMOCAP, Common Voice)"]
        Sound["Chat-Benchmark-Sound<br>(Clotho)"]
        Music["Chat-Benchmark-Music<br>(MusicCaps)"]
        Mixed["Chat-Benchmark-Mixed-Audio<br>(Common Voice, AudioCaps, MusicCaps)"]
    end
    
    DS --> Speech
    DS --> Sound
    DS --> Music
    DS --> Mixed
    
    Speech --> Eval
    Sound --> Eval
    Music --> Eval
    Mixed --> Eval
    
    Eval --> Metrics
```

Sources: [README.md:41-42](), [README_CN.md:43-44](), [eval_audio/EVALUATION.md:148-172]()

### Dataset Composition

AIR-Bench consists of four distinct benchmark categories to evaluate different aspects of audio understanding:

1. **Chat-Benchmark-Speech**: Evaluates the model's ability to understand and respond to human speech content
   - Sources: Fisher, SpokenWOZ, IEMOCAP, Common Voice
   
2. **Chat-Benchmark-Sound**: Tests understanding of environmental sounds and non-speech audio
   - Source: Clotho dataset
   
3. **Chat-Benchmark-Music**: Assesses music understanding and interpretation
   - Source: MusicCaps dataset
   
4. **Chat-Benchmark-Mixed-Audio**: Evaluates performance on mixed audio types
   - Sources: Common Voice, AudioCaps, MusicCaps

Together, these benchmarks provide a holistic assessment of an audio model's conversational capabilities across different audio domains.

Sources: [README.md:41-42](), [README_CN.md:43-44]()

## Evaluation Methodology

The AIR-Bench evaluation uses GPT-4 as an evaluator to judge the quality of model responses. This approach allows for a more nuanced assessment of responses than traditional metrics, considering factors like helpfulness, accuracy, and natural conversation flow.

```mermaid
sequenceDiagram
    participant User
    participant "AudioChatDataset" as Dataset
    participant "DataLoader" as Loader
    participant "Qwen2-Audio Model" as Model
    participant "GPT-4 Evaluator" as GPT4
    
    User->>Dataset: Load AIR-Bench dataset
    Dataset->>Loader: Prepare audio-text pairs
    Loader->>Model: Process audio inputs
    Model->>Model: Generate responses
    Model-->>User: Save responses to JSON
    User->>GPT4: Submit model responses
    GPT4-->>User: Score on 0-10 scale
```

Sources: [eval_audio/evaluate_chat.py:1-183](), [README.md:57](), [README_CN.md:59]()

### Evaluation Process Implementation

The evaluation process is implemented in the `evaluate_chat.py` script, which:

1. Loads the pre-trained Qwen2-Audio model (typically the Instruct variant)
2. Processes the AIR-Bench dataset
3. For each audio sample:
   - Constructs a conversation prompt
   - Processes audio with the model
   - Generates a response
   - Saves the response for evaluation
4. The responses are then evaluated by GPT-4 on a scale of 0-10

Sources: [eval_audio/evaluate_chat.py:101-182](), [eval_audio/EVALUATION.md:164-172]()

## Technical Implementation

The implementation of the audio chat evaluation system involves several components working together:

```mermaid
flowchart TD
    subgraph "Evaluation System Components"
        EvalScript["evaluate_chat.py"]
        Dataset["AudioChatDataset Class"]
        Sampler["InferenceSampler Class"]
        Processor["AutoProcessor"]
        Model["Qwen2AudioForConditionalGeneration"]
    end
    
    subgraph "Data Flow"
        AudioInput["Audio Files"] --> Dataset
        Dataset --> Sampler
        Sampler --> DL["DataLoader"]
        DL --> Processor
        Processor --> Model
        Model --> Results["JSON Results"]
    end
    
    EvalScript --> Dataset
    EvalScript --> Sampler
    EvalScript --> DL
    EvalScript --> Model
    Model --> Results
```

Sources: [eval_audio/evaluate_chat.py:20-182]()

### Key Components

1. **AudioChatDataset**: Responsible for loading and parsing the AIR-Bench dataset
   - Processes JSON data containing audio paths and queries
   - Each item contains an audio path, a data index, and a query

2. **Collation Function**: Prepares inputs for the model
   - Applies chat templates to format conversations
   - Processes audio files into tensor format
   - Batches inputs for efficient processing

3. **InferenceSampler**: Manages distributed evaluation
   - Splits the dataset across multiple GPUs for parallel processing
   - Ensures each sample is processed exactly once

4. **Evaluation Loop**: Processes all samples and collects results
   - Generates responses for each audio-query pair
   - Collects results from all distributed processes
   - Saves outputs to JSON for further evaluation

Sources: [eval_audio/evaluate_chat.py:20-99](), [eval_audio/evaluate_chat.py:140-182]()

## Running the Evaluation

To evaluate Qwen2-Audio on the AIR-Bench dataset, follow these steps:

1. **Set up the environment**:
   ```bash
   pip install evaluate sacrebleu==1.5.1 edit_distance editdistance jiwer scikit-image textdistance sed_eval more_itertools zhconv
   ```

2. **Prepare the dataset**:
   ```bash
   mkdir -p data/airbench && cd data/airbench
   wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen2-Audio/evaluation/airbench_level_3_eval.jsonl
   cd ../..
   ```

3. **Run the evaluation script**:
   ```bash
   python -m torch.distributed.launch --use-env \
       --nproc_per_node 8 --nnodes 1 \
       evaluate_chat.py \
       --checkpoint Qwen/Qwen2-Audio-7B-Instruct \
       --dataset airbench_level3 \
       --batch-size 8 \
       --num-workers 2
   ```

The script will save the model responses in a JSON file, which can then be submitted for GPT-4 evaluation.

Sources: [eval_audio/EVALUATION.md:148-172](), [eval_audio/evaluate_chat.py:101-182]()

## Performance Results

Qwen2-Audio demonstrates strong performance on AIR-Bench, outperforming many existing audio language models. Results are reported on a scale of 0-10, with higher scores indicating better performance.

| Model | Speech | Sound | Music | Mixed-Audio |
|-------|--------|-------|-------|-------------|
| SALMONN | 6.16 | 6.28 | 5.95 | 6.08 |
| BLSP | 6.17 | 5.55 | 5.08 | 5.33 |
| Pandagpt | 3.58 | 5.46 | 5.06 | 4.25 |
| Macaw-LLM | 0.97 | 1.01 | 0.91 | 1.01 |
| SpeechGPT | 1.57 | 0.95 | 0.95 | 4.13 |
| Next-gpt | 3.86 | 4.76 | 4.18 | 4.13 |
| Qwen-Audio | 6.47 | 6.95 | 5.52 | 6.08 |
| Gemini-1.5-pro | 6.97 | 5.49 | 5.06 | 5.27 |
| **Qwen2-Audio** | **7.24** | 6.83 | **6.73** | **6.42** |

Key observations:
- Qwen2-Audio achieves the highest scores in Speech, Music, and Mixed-Audio categories
- It shows balanced performance across all categories, indicating robust general audio understanding
- The most significant improvements over Qwen-Audio are in the Speech and Music categories

Sources: [README.md:57-64](), [README_CN.md:59-66]()

## Integration with Overall Evaluation Framework

The Audio Chat Evaluation is part of a comprehensive evaluation strategy that includes multiple tasks:

```mermaid
flowchart TD
    subgraph "Qwen2-Audio Evaluation Framework"
        ASR["ASR Evaluation<br>(Word Error Rate)"]
        ST["S2TT Evaluation<br>(BLEU Score)"]
        SER["Emotion Recognition<br>(Accuracy)"]
        VSC["Vocal Sound Classification<br>(Accuracy)"]
        AIR["AIR-Bench<br>(GPT-4 Score)"]
    end
    
    subgraph "AIR-Bench Components"
        Speech["Speech Benchmark"]
        Sound["Sound Benchmark"]
        Music["Music Benchmark"]
        Mixed["Mixed-Audio Benchmark"]
    end
    
    AIR --> Speech
    AIR --> Sound
    AIR --> Music
    AIR --> Mixed
    
    Results["Comprehensive Evaluation Results"]
    
    ASR --> Results
    ST --> Results
    SER --> Results
    VSC --> Results
    AIR --> Results
```

Sources: [README.md:45-48](), [README_CN.md:47-50]()

## Conclusion

The AIR-Bench evaluation demonstrates Qwen2-Audio's strong performance in audio chat scenarios across various types of audio inputs. The model's ability to understand and respond appropriately to speech, sounds, music, and mixed audio makes it suitable for a wide range of conversational applications involving audio.

The evaluation methodology using GPT-4 provides a holistic assessment that captures aspects of response quality that traditional metrics might miss, such as coherence, helpfulness, and contextual understanding.

Sources: [README.md:57-64](), [README_CN.md:59-66]()

---

# Page: Technical Implementation Details

# Technical Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the Qwen2-Audio implementation, focusing on the internal architecture, processing pipeline, and key components that enable the system's audio processing capabilities. It describes how audio and text inputs are processed, how the model is structured, and the technical considerations for inference.

For information about model capabilities and use cases, see [Model Capabilities](#1.2). For installation instructions, see [Installation & Setup](#2).

## Core Architecture

Qwen2-Audio is implemented as a unified audio-language model that integrates audio understanding capabilities with text generation. The system follows a consistent processing pipeline that enables two interaction modes: voice chat and audio analysis.

```mermaid
flowchart TD
    subgraph Inputs["Input Processing"]
        Audio["Audio Input"] --> FeatureExtractor["Audio Feature Extractor"]
        Text["Text Input\n(Optional)"] --> TextTokenizer["Text Tokenizer"]
        
        FeatureExtractor --> AudioEmbeddings["Audio Embeddings"]
        TextTokenizer --> TextEmbeddings["Text Embeddings"]
        
        AudioEmbeddings --> CombinedInput["Combined Input Embeddings"]
        TextEmbeddings --> CombinedInput
    end
    
    subgraph Model["Model Architecture"]
        CombinedInput --> Transformer["Transformer Model\nQwen2AudioForConditionalGeneration"]
        Transformer --> GeneratedTokens["Generated Tokens"]
    end
    
    subgraph Output["Output Processing"]
        GeneratedTokens --> TokenDecoder["Token Decoder"]
        TokenDecoder --> TextResponse["Text Response"]
    end
```

Sources: [README.md:80-168](). [README_CN.md:78-168]()

### Key Components

The Qwen2-Audio system is built on several key components that work together to process audio and text inputs:

| Component | Class Name | Role |
|-----------|------------|------|
| Audio Processor | `AutoProcessor` | Handles audio feature extraction and tokenization |
| Feature Extractor | Part of `AutoProcessor` | Extracts acoustic features from raw audio |
| Text Tokenizer | Part of `AutoProcessor` | Tokenizes text input and manages special tokens |
| Model | `Qwen2AudioForConditionalGeneration` | Core transformer model that generates responses |

Sources: [README.md:80-168](). [README_CN.md:78-168]()

## Processing Pipeline

The processing pipeline is a critical element of the Qwen2-Audio system that handles the preparation of inputs for the model.

```mermaid
flowchart LR
    subgraph InputPreparation["Input Preparation"]
        AudioFile["Audio File/URL"] --> LibrosaLoad["librosa.load()"]
        LibrosaLoad --> RawAudio["Raw Audio\n(Waveform)"]
        
        TextInput["Text Input"] --> ChatTemplate["apply_chat_template()"]
        ChatTemplate --> FormattedText["Formatted Text"]
    end
    
    subgraph ProcessorStage["Processor Stage"]
        RawAudio --> AudioFE["Feature Extraction\n(16kHz sampling rate)"]
        FormattedText --> TextTok["Text Tokenization"]
        
        AudioFE --> AudioFeatures["Audio Features"]
        TextTok --> TextTokens["Text Tokens"]
        
        AudioFeatures --> ProcessorCall["processor()\nMethod"]
        TextTokens --> ProcessorCall
        
        ProcessorCall --> ModelInputs["Model Inputs\n- input_ids\n- attention_mask\n- audio_features"]
    end
    
    subgraph ModelStage["Model Stage"]
        ModelInputs --> ModelForward["model.generate()"]
        ModelForward --> GeneratedIDs["Generated Token IDs"]
        GeneratedIDs --> Decode["processor.batch_decode()"]
        Decode --> Response["Text Response"]
    end
```

Sources: [README.md:85-120](). [README.md:125-168](). [README_CN.md:85-120](). [README_CN.md:125-168]()

### Text Processing

Text processing in Qwen2-Audio follows the ChatML format using the `apply_chat_template` method. This method converts a conversation structure into a text format that can be understood by the model:

1. Each message in the conversation is formatted according to its role (system, user, assistant)
2. For user messages containing audio, special tokens and placeholders are inserted
3. The entire conversation is formatted into a continuous text stream
4. For generation, the `add_generation_prompt=True` parameter adds the assistant's response prefix

Sources: [README.md:102-103](). [README_CN.md:103-104]()

### Audio Processing

Audio processing involves several steps:

1. Loading audio files using librosa (with resampling to 16kHz)
2. Feature extraction using the processor's feature extractor
3. Handling of multiple audio inputs in a conversation

The feature extractor is designed to work with Qwen2-Audio's specific requirements, ensuring that audio inputs are properly formatted for the model.

Sources: [README.md:104-111](). [README_CN.md:104-111]()

## Interaction Modes Implementation

The Qwen2-Audio system supports two primary interaction modes: voice chat and audio analysis. Each mode has different technical implementations.

```mermaid
flowchart TD
    subgraph ConversationModes["Conversation Modes"]
        VC["Voice Chat Mode"] --> AudioOnly["Audio-Only\nUser Input"]
        AA["Audio Analysis Mode"] --> AudioText["Audio + Text\nUser Input"]
    end
    
    subgraph InternalRepresentation["Internal Representation"]
        AudioOnly --> AudioContent["content: [{'type': 'audio',...}]"]
        AudioText --> MixedContent["content: [{'type': 'audio',...}, {'type': 'text',...}]"]
    end
    
    subgraph Processing["Processing Path"]
        AudioContent --> ExtractAudio1["Extract Audio Features"]
        MixedContent --> ExtractBoth["Extract Audio Features\nand Process Text"]
        
        ExtractAudio1 --> VCPipeline["Voice Chat Pipeline"]
        ExtractBoth --> AAPipeline["Audio Analysis Pipeline"]
        
        VCPipeline --> SharedModel["Shared Model Architecture\nQwen2AudioForConditionalGeneration"]
        AAPipeline --> SharedModel
    end
    
    SharedModel --> Response["Text Response"]
```

Sources: [README.md:85-120](). [README.md:125-168](). [README_CN.md:85-120](). [README_CN.md:125-168]()

### Voice Chat Mode

In voice chat mode, users can engage with the model using only audio inputs. Technically:

1. The user input is structured with `"content": [{"type": "audio", ...}]`
2. No text input is provided alongside the audio
3. The system processes the audio to understand the spoken content
4. The model generates a text response based on the audio input

This mode is particularly useful for voice-only interactions where the user's speech is the primary input.

Sources: [README.md:85-120](). [README_CN.md:86-121]()

### Audio Analysis Mode

In audio analysis mode, users provide both audio and text inputs:

1. The user input is structured with `"content": [{"type": "audio", ...}, {"type": "text", ...}]`
2. The text input typically contains a question or instruction about the audio
3. The system processes both the audio and the text to analyze the audio content
4. The model generates a text response addressing the question or instruction

This mode is designed for scenarios where the user wants the model to analyze specific aspects of the audio input.

Sources: [README.md:125-168](). [README_CN.md:125-168]()

## Batch Processing

Qwen2-Audio supports batch processing for efficient handling of multiple conversations simultaneously. The technical implementation involves:

```mermaid
flowchart TD
    subgraph BatchInputs["Batch Inputs"]
        Conv1["Conversation 1"]
        Conv2["Conversation 2"]
        Conv3["Conversation n"]
    end
    
    subgraph PreprocessingStage["Preprocessing Stage"]
        BatchInputs --> FormatBatch["Format Each Conversation"]
        FormatBatch --> ExtractAudios["Extract Audio from All Conversations"]
        
        FormatBatch --> FormattedTexts["List of Formatted Texts"]
        ExtractAudios --> AudiosList["List of Audio Inputs"]
    end
    
    subgraph ProcessorStage["Processor Stage"]
        FormattedTexts --> BatchProcessor["processor()\nwith padding=True"]
        AudiosList --> BatchProcessor
        
        BatchProcessor --> BatchTensor["Batched Tensor Inputs"]
    end
    
    subgraph ModelStage["Model Stage"]
        BatchTensor --> BatchGenerate["model.generate()\nwith max_length"]
        BatchGenerate --> BatchOutputs["Batch of Generated IDs"]
        BatchOutputs --> BatchDecode["processor.batch_decode()"]
        BatchDecode --> Responses["Multiple Responses"]
    end
```

Sources: [README.md:172-224](). [README_CN.md:170-223]()

The batch processing implementation:

1. Processes multiple conversations as a batch
2. Applies chat template formatting to each conversation
3. Extracts audio inputs from all conversations
4. Uses padding to ensure consistent tensor dimensions
5. Processes all inputs in a single forward pass
6. Decodes all outputs in parallel

This approach significantly improves throughput when processing multiple requests.

Sources: [README.md:172-224](). [README_CN.md:170-223]()

## Text Normalization

Qwen2-Audio includes specialized text normalization capabilities, particularly important for handling multilingual content including Chinese language support. The normalization process ensures consistent text representation across different languages and input formats.

Key aspects of text normalization include:

1. Handling of special characters and punctuation
2. Normalization of different text representations (e.g., traditional vs. simplified Chinese)
3. Support for mixed language inputs
4. Consistent handling of numerical and date formats

This normalization is particularly important for speech recognition tasks where accurate text representation is crucial for performance.

Sources: [README.md:54-66](). [README_CN.md:54-66]()

## Distributed Processing

The Qwen2-Audio system supports distributed processing capabilities for both inference and evaluation. This is particularly important for handling large models or processing multiple requests efficiently.

```mermaid
flowchart TD
    subgraph DistributedSystem["Distributed System Architecture"]
        Req["Incoming Requests"] --> LoadBalancer["Load Balancer"]
        
        LoadBalancer --> Node1["Processing Node 1\nwith device_map"]
        LoadBalancer --> Node2["Processing Node 2\nwith device_map"]
        LoadBalancer --> NodeN["Processing Node n\nwith device_map"]
        
        Node1 --> Results["Results Collection"]
        Node2 --> Results
        NodeN --> Results
    end
    
    subgraph DeviceMapping["Device Mapping"]
        Model["Qwen2AudioForConditionalGeneration"] --> LayerAlloc["Layer Allocation\nvia device_map='auto'"]
        LayerAlloc --> GPU1["GPU 1"]
        LayerAlloc --> GPU2["GPU 2"]
        LayerAlloc --> GPUN["GPU n"]
    end
```

Sources: [README.md:91-92](). [README_CN.md:91-92]()

The distributed processing implementation leverages:

1. Automatic device mapping through the `device_map="auto"` parameter
2. Support for multi-GPU inference
3. Optimized memory usage across available devices
4. Batch processing capabilities for improved throughput

For evaluation, the system includes scripts that can distribute evaluation workloads across multiple processing nodes, improving the efficiency of large-scale evaluations.

Sources: [README.md:67-68](). [README_CN.md:67-69]()

## Base Model Implementation

In addition to the instruction-tuned model, Qwen2-Audio also provides a base model implementation that uses a different prompt format:

```mermaid
flowchart LR
    subgraph BaseModelUsage["Base Model Implementation"]
        SpecialTokens["Special Tokens\n<|audio_bos|>\n<|AUDIO|>\n<|audio_eos|>"] --> Prompt["Base Model Prompt"]
        Prompt --> BaseModel["Qwen2-Audio-7B Base Model"]
        Audio["Audio Input"] --> BaseModel
        BaseModel --> Response["Generated Response"]
    end
```

Sources: [README.md:225-243](). [README_CN.md:224-242]()

The base model implementation:

1. Uses special tokens to indicate audio content: `<|audio_bos|><|AUDIO|><|audio_eos|>`
2. Follows a more direct prompt format compared to the ChatML format used by the instruction-tuned model
3. Provides more flexibility for custom prompting strategies
4. Can be used as a foundation for fine-tuning on specific tasks

This implementation is particularly useful for developers who want more control over the model's behavior or who are working on specialized applications.

Sources: [README.md:225-243](). [README_CN.md:224-242]()

## Implementation Considerations and Limitations

When implementing applications with Qwen2-Audio, there are several technical considerations to keep in mind:

1. **Audio Length**: Models perform best with audio clips under 30 seconds
2. **Installation Requirements**: Requires the latest version of Hugging Face Transformers (`pip install git+https://github.com/huggingface/transformers`)
3. **Memory Requirements**: 7B parameter models require significant GPU memory
4. **Audio Format**: Works with common audio formats through librosa
5. **Sampling Rate**: Audio is processed at 16kHz

Sources: [README.md:69-73](). [README_CN.md:70-76]()

## Evaluation Implementation

The Qwen2-Audio models are evaluated using a comprehensive evaluation framework that assesses performance across various audio tasks. The evaluation implementation:

```mermaid
flowchart TD
    subgraph EvaluationFramework["Evaluation Framework"]
        ASRScript["evaluate_asr.py"] --> ASRMetrics["ASR Metrics\n(WER)"]
        STScript["evaluate_st.py"] --> STMetrics["Translation Metrics\n(BLEU)"]
        EmotionScript["evaluate_emotion.py"] --> EmotionMetrics["Emotion Recognition\n(ACC)"]
        AQAScript["evaluate_aqa.py"] --> VSCMetrics["Vocal Sound Classification\n(ACC)"]
        ChatScript["evaluate_chat.py"] --> ChatMetrics["Chat Benchmark\n(GPT-4 Eval)"]
    end
    
    subgraph EvalDatasets["Evaluation Datasets"]
        ASRDsets["LibriSpeech\nCommon Voice\nFleurs\nAishell2"] --> ASRScript
        S2TTDsets["CoVoST2"] --> STScript
        SERDsets["MELD"] --> EmotionScript
        VSCDsets["VocalSound"] --> AQAScript
        ChatDsets["AIR-Bench\nSamples"] --> ChatScript
    end
    
    subgraph Results["Results Collection"]
        ASRMetrics --> OverallResults["Consolidated\nResults"]
        STMetrics --> OverallResults
        EmotionMetrics --> OverallResults
        VSCMetrics --> OverallResults
        ChatMetrics --> OverallResults
    end
```

Sources: [README.md:40-66](). [README_CN.md:41-68]()

The evaluation implementation includes scripts for all the tasks in the repository's `eval_audio` directory, allowing for complete reproduction of the reported results.

Sources: [README.md:67-68](). [README_CN.md:69]()

---

# Page: Text Normalization

# Text Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_audio/cn_tn.py](eval_audio/cn_tn.py)
- [eval_audio/evaluate_asr.py](eval_audio/evaluate_asr.py)

</details>



Text normalization is a critical preprocessing step in the Qwen2-Audio system, particularly for evaluation tasks such as Automatic Speech Recognition (ASR). This process converts varied text representations into standardized forms, enabling accurate comparison between model outputs and ground truth references.

## 1. Purpose and Role

Text normalization serves several key functions in the Qwen2-Audio system:

1. Standardizes text representations for consistent evaluation
2. Handles language-specific text characteristics (especially Chinese)
3. Normalizes numbers, dates, currency amounts, and other non-standard words
4. Converts between traditional and simplified Chinese when needed
5. Removes punctuation and spaces according to language conventions

Text normalization is primarily used during model evaluation rather than in the core inference pipeline, ensuring fair comparison across different speech recognition outputs.

Sources: [eval_audio/evaluate_asr.py:15-29](), [eval_audio/cn_tn.py:1066-1089]()

## 2. Normalization Architecture

The text normalization system is designed to handle multiple languages with specific processors for each language's unique requirements.

```mermaid
flowchart TD
    subgraph "Text Normalization Pipeline"
        RawText["Raw Text"] --> LangDetect["Language Detection"]
        LangDetect --> LanguageRouter{"Language Router"}
        LanguageRouter -->|"English"| EnglishNorm["EnglishTextNormalizer"]
        LanguageRouter -->|"Chinese"| ChineseNorm["TextNorm (Chinese)"]
        LanguageRouter -->|"Other"| BasicNorm["BasicTextNormalizer"]
        
        EnglishNorm --> NormalizedText["Normalized Text"]
        ChineseNorm --> NormalizedText
        BasicNorm --> NormalizedText
    end
    
    subgraph "Evaluation Process"
        RefText["Reference Text"] --> Normalizer1["Text Normalizer"]
        HypText["Hypothesis Text"] --> Normalizer2["Text Normalizer"]
        Normalizer1 --> NormRef["Normalized Reference"]
        Normalizer2 --> NormHyp["Normalized Hypothesis"]
        NormRef --> WERCalc["WER Calculator"]
        NormHyp --> WERCalc
        WERCalc --> EvalResults["Evaluation Results"]
    end
```

The system employs three primary normalizers:
- `EnglishTextNormalizer`: Specialized for English language texts
- `TextNorm`: A comprehensive normalizer for Chinese text
- `BasicTextNormalizer`: A fallback normalizer for other languages

Sources: [eval_audio/evaluate_asr.py:15-29](), [eval_audio/evaluate_asr.py:125-162]()

## 3. Chinese Text Normalization

The most comprehensive normalization implementation is for Chinese text, which handles numerous language-specific features.

### 3.1 Core Capabilities

The `TextNorm` class provides the following normalization features:

```mermaid
flowchart TD
    Text["Input Text"] --> QB["Quanjiao to Banjiao"]
    QB --> Case["Case Conversion"]
    Case --> Fillers["Filler Removal"]
    Fillers --> Erhua["Erhua Removal"]
    Erhua --> NSW["Non-Standard Word Conversion"]
    NSW --> Puncs["Punctuation Handling"]
    Puncs --> Spaces["Space Normalization"]
    Spaces --> Simplified["Traditional/Simplified Conversion"]
    Simplified --> Output["Normalized Output"]
```

Sources: [eval_audio/cn_tn.py:1066-1123]()

### 3.2 Non-Standard Word Handling

The Chinese text normalizer excels in converting non-standard words (NSWs) to their standardized text forms:

| Type | Example Input | Normalized Output |
|------|---------------|-------------------|
| Digits | 123 | 一二三 |
| Cardinal numbers | 1,234 | 一千二百三十四 |
| Telephone numbers | 13912345678 | 一三九一二三四五六七八 |
| Dates | 2023年5月1日 | 二零二三年五月一日 |
| Money | 123.45元 | 一百二十三点四五元 |
| Fractions | 3/4 | 四分之三 |
| Percentages | 50% | 百分之五十 |

Sources: [eval_audio/cn_tn.py:756-934](), [eval_audio/cn_tn.py:936-1025]()

### 3.3 Character Normalization

For Chinese texts, the normalizer also handles various character-level transformations:

1. Full-width to half-width character conversion (全角 to 半角)
2. Traditional to simplified Chinese conversion (繁体 to 简体)
3. Removal of filler words like "呃" and "啊"
4. Removal of 儿化音 (erhua) suffixes
5. Handling special numerical expressions

Sources: [eval_audio/cn_tn.py:70-168](), [eval_audio/cn_tn.py:1032-1063]()

## 4. Integration with Evaluation Pipeline

The text normalizers integrate with the ASR evaluation workflow to ensure fair comparison between reference and hypothesis texts.

```mermaid
flowchart LR
    subgraph "ASR Evaluation"
        Audio["Audio Input"] --> Model["Qwen2AudioForConditionalGeneration"]
        Model --> Decode["Processor.batch_decode()"]
        Decode --> HypText["Hypothesis Text"]
        
        RefGT["Ground Truth Text"] --> RefNorm["Text Normalizer"]
        HypText --> HypNorm["Text Normalizer"]
        
        RefNorm --> TokenizeRef["Tokenize Reference"]
        HypNorm --> TokenizeHyp["Tokenize Hypothesis"]
        
        TokenizeRef --> EditDist["Edit Distance Calculation"]
        TokenizeHyp --> EditDist
        
        EditDist --> WER["Word Error Rate"]
    end
```

Key integration points:
1. Both reference (ground truth) and hypothesis (model output) texts undergo the same normalization
2. Language-specific normalizers are applied based on the dataset language
3. After normalization, texts are tokenized according to language requirements
4. For Chinese and Cantonese, character-level tokenization is applied
5. Edit distance is computed between normalized tokens to calculate WER

Sources: [eval_audio/evaluate_asr.py:117-162](), [eval_audio/evaluate_asr.py:251-266]()

## 5. Normalization Options

The `TextNorm` class accepts several configuration options to customize the normalization process:

| Option | Description | Default |
|--------|-------------|---------|
| `to_banjiao` | Convert full-width to half-width characters | `False` |
| `to_upper` | Convert text to uppercase | `False` |
| `to_lower` | Convert text to lowercase | `False` |
| `remove_fillers` | Remove filler words like "呃", "啊" | `False` |
| `remove_erhua` | Remove erhua ("儿") suffixes | `False` |
| `check_chars` | Skip sentences with illegal characters | `False` |
| `remove_space` | Remove whitespace as appropriate | `False` |
| `cc_mode` | Convert between traditional and simplified Chinese | `''` (none) |

Usage examples for ASR evaluation:

```python
# Chinese normalizer configuration
chinese_normalizer = TextNorm(
    to_banjiao = False,
    to_upper = False,
    to_lower = False,
    remove_fillers = False,
    remove_erhua = False,
    check_chars = False,
    remove_space = False,
    cc_mode = '',
)
```

Sources: [eval_audio/cn_tn.py:1066-1123](), [eval_audio/evaluate_asr.py:19-28]()

## 6. Implementation Insights

### 6.1 Chinese Number Systems

The Chinese normalizer includes a sophisticated number conversion system that handles:

- Different numbering types: low, mid, and high
- Traditional and simplified number representations
- Special number units like 兆, 亿, 万
- Numerical modifiers and decimals

This enables conversion between Arabic numerals and Chinese text representations in various formats.

Sources: [eval_audio/cn_tn.py:392-493](), [eval_audio/cn_tn.py:526-654]()

### 6.2 Language-Specific Processing

The system applies different normalization procedures depending on the language:

- **Chinese**: Full Chinese normalization with number conversion, character standardization
- **Cantonese**: Conversion to simplified Chinese first, then Chinese normalization
- **English**: English-specific text normalization
- **Other**: Basic normalization (punctuation, spacing, case normalization)

Sources: [eval_audio/evaluate_asr.py:137-149]()

## 7. Usage in Evaluation

The text normalization is critically important for accurate ASR evaluation, as it ensures that variations in text representation don't artificially inflate error rates.

For example, in Chinese ASR evaluation:
1. Numbers represented as digits vs. Chinese characters would count as errors without normalization
2. Traditional vs. simplified character differences would count as errors
3. Punctuation and spacing variations would cause false errors

By applying consistent normalization to both reference and hypothesis texts, the system can focus on actual recognition errors rather than representation differences.

Sources: [eval_audio/evaluate_asr.py:251-266]()

---

# Page: Distributed Processing

# Distributed Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/demo.sh](demo/demo.sh)
- [eval_audio/evaluate_asr.py](eval_audio/evaluate_asr.py)
- [eval_audio/evaluate_chat.py](eval_audio/evaluate_chat.py)
- [eval_audio/evaluate_emotion.py](eval_audio/evaluate_emotion.py)

</details>



This page documents how the Qwen2-Audio system implements distributed processing for efficient inference and evaluation across multiple GPUs and nodes. Distributed processing enables the system to handle larger workloads by parallelizing computation across available hardware resources.

## 1. Overview of Distributed Processing

Qwen2-Audio supports distributed operations in two primary contexts:
1. Running the web demo across multiple GPUs
2. Evaluating model performance on benchmark datasets in a distributed fashion

The distributed processing implementation leverages PyTorch's built-in distributed communication package and follows a data-parallel approach, where each GPU processes a portion of the input data independently.

```mermaid
flowchart TD
    subgraph "Distributed Architecture"
        User(["User Request"])
        subgraph "Node 1"
            GPU1["GPU 0"]
            GPU2["GPU 1"]
        end
        subgraph "Node 2"
            GPU3["GPU 0"]
            GPU4["GPU 1"]
        end
        Master["Master Process\n(Rank 0)"]
        Results["Aggregated Results"]
        
        User --> Master
        Master --> GPU1
        Master --> GPU2
        Master --> GPU3
        Master --> GPU4
        GPU1 --> Results
        GPU2 --> Results
        GPU3 --> Results
        GPU4 --> Results
    end
```

Sources: [demo/demo.sh:1-14](), [eval_audio/evaluate_asr.py:175-179]()

## 2. Distributed Environment Setup

### 2.1 Environment Variables

Distributed processing in Qwen2-Audio relies on several environment variables:

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `WORLD_SIZE` | Total number of processes | `4` (for 4 GPUs) |
| `RANK` | Global rank of the current process | `0` for the main process |
| `LOCAL_RANK` | Local rank within the current node | `0` for the first GPU on a node |
| `MASTER_ADDR` | Address of the master node | `localhost` or an IP address |
| `MASTER_PORT` | Port for coordination | `9001` |

### 2.2 Process Group Initialization

Before any distributed operations, a process group must be initialized:

```mermaid
sequenceDiagram
    participant Process1 as "Process 0 (Master)"
    participant Process2 as "Process 1"
    participant Process3 as "Process 2"
    participant Process4 as "Process 3"
    
    Note over Process1,Process4: Environment variables set
    Process1->>Process1: init_process_group(backend='nccl')
    Process2->>Process2: init_process_group(backend='nccl')
    Process3->>Process3: init_process_group(backend='nccl')
    Process4->>Process4: init_process_group(backend='nccl')
    Note over Process1,Process4: Process group established
    Process1->>Process1: torch.cuda.set_device(LOCAL_RANK)
    Process2->>Process2: torch.cuda.set_device(LOCAL_RANK)
    Process3->>Process3: torch.cuda.set_device(LOCAL_RANK)
    Process4->>Process4: torch.cuda.set_device(LOCAL_RANK)
    Note over Process1,Process4: Each process assigned to a specific GPU
```

Sources: [eval_audio/evaluate_asr.py:175-181](), [eval_audio/evaluate_chat.py:111-117](), [eval_audio/evaluate_emotion.py:102-108]()

## 3. Data Distribution Mechanism

### 3.1 InferenceSampler

The `InferenceSampler` class handles partitioning of the dataset across available GPUs/nodes:

```mermaid
classDiagram
    class InferenceSampler {
        _size: int
        _rank: int
        _world_size: int
        _local_indices: range
        __init__(size)
        _get_local_indices(total_size, world_size, rank)
        __iter__()
        __len__()
    }
```

The `_get_local_indices` method implements the core logic for data sharding:

```mermaid
flowchart TD
    Start["Start"] --> CalcShardSize["Calculate base shard size\nshard_size = total_size // world_size"]
    CalcShardSize --> CalcRemainder["Calculate remainder\nleft = total_size % world_size"]
    CalcRemainder --> DistributeRemainder["Distribute remainder to first 'left' ranks\nshard_sizes = [shard_size + int(r < left) for r in range(world_size)]"]
    DistributeRemainder --> CalcBegin["Calculate begin index\nbegin = sum(shard_sizes[:rank])"]
    CalcBegin --> CalcEnd["Calculate end index\nend = sum(shard_sizes[:rank + 1])"]
    CalcEnd --> ReturnRange["Return range(begin, end)"]
```

Sources: [eval_audio/evaluate_asr.py:91-115](), [eval_audio/evaluate_chat.py:74-98](), [eval_audio/evaluate_emotion.py:66-89]()

## 4. Running the Web Demo in Distributed Mode

The `demo.sh` script provides a convenient way to run the web demo in distributed mode:

```mermaid
flowchart LR
    Start["demo.sh"] --> SetEnv["Set environment variables\nCUDA_VISIBLE_DEVICES\nSERVER_PORT\nMASTER_ADDR\nMASTER_PORT"]
    SetEnv --> LaunchScript["Launch with torch.distributed.launch\n--nproc_per_node\n--nnodes\n--node_rank\n--master_addr\n--master_port"]
    LaunchScript --> WebDemo["web_demo_audio.py"]
    WebDemo --> ServerStart["Start Gradio server\nwith specified port"]
```

Sources: [demo/demo.sh:1-14]()

## 5. Distributed Evaluation

### 5.1 Evaluation Workflow

The evaluation scripts implement a distributed workflow for efficiently processing large benchmark datasets:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> InitDist["Initialize distributed environment"]
    InitDist --> LoadModel["Load model on each GPU"]
    LoadModel --> CreateDataloader["Create dataloader with InferenceSampler"]
    CreateDataloader --> ProcessBatches["Process batches on each GPU"]
    ProcessBatches --> Barrier1["Synchronization barrier"]
    Barrier1 --> GatherResults["Gather results from all processes"]
    GatherResults --> MergeResults["Merge results on rank 0"]
    MergeResults --> ComputeMetrics["Compute evaluation metrics"]
    ComputeMetrics --> Barrier2["Final synchronization barrier"]
    Barrier2 --> End["End Evaluation"]
```

Sources: [eval_audio/evaluate_asr.py:217-269](), [eval_audio/evaluate_chat.py:152-182](), [eval_audio/evaluate_emotion.py:145-195]()

### 5.2 Result Aggregation

After processing their respective data shards, all processes need to aggregate their results:

```mermaid
sequenceDiagram
    participant Process0 as "Process 0 (Rank 0)"
    participant Process1 as "Process 1 (Rank 1)"
    participant Process2 as "Process 2 (Rank 2)"
    participant ProcessN as "Process N (Rank N-1)"
    
    Note over Process0,ProcessN: Each process has local results
    Process0->>Process0: Wait at barrier
    Process1->>Process1: Wait at barrier
    Process2->>Process2: Wait at barrier
    ProcessN->>ProcessN: Wait at barrier
    Note over Process0,ProcessN: Synchronization at barrier
    
    Process0->>Process0: Create merged_results containers
    Process0->>Process1: all_gather_object(merged_results, local_results)
    Process0->>Process2: all_gather_object(merged_results, local_results)
    Process0->>ProcessN: all_gather_object(merged_results, local_results)
    
    Note over Process0,ProcessN: Each process has all results
    
    Process0->>Process0: if rank == 0: process merged results
    Note over Process0: Only rank 0 processes the final results
    
    Process0->>Process0: Wait at barrier
    Process1->>Process1: Wait at barrier
    Process2->>Process2: Wait at barrier
    ProcessN->>ProcessN: Wait at barrier
    Note over Process0,ProcessN: Final synchronization
```

Sources: [eval_audio/evaluate_asr.py:219-236](), [eval_audio/evaluate_chat.py:154-166](), [eval_audio/evaluate_emotion.py:147-162]()

## 6. Implementation Details

### 6.1 Data Processing with PyTorch DataLoader

The distributed evaluation uses PyTorch's DataLoader with the custom InferenceSampler:

```mermaid
classDiagram
    class DataLoader {
        dataset
        sampler
        batch_size
        num_workers
        pin_memory
        drop_last
        collate_fn
    }
    
    class InferenceSampler {
        _size
        _rank
        _world_size
        _local_indices
    }
    
    class Dataset {
        __len__()
        __getitem__()
    }
    
    DataLoader --> InferenceSampler: uses
    DataLoader --> Dataset: loads data from
```

Sources: [eval_audio/evaluate_asr.py:193-201](), [eval_audio/evaluate_chat.py:129-137](), [eval_audio/evaluate_emotion.py:121-129]()

### 6.2 Synchronization Using Barriers

The distributed implementation uses barriers to ensure all processes are synchronized at critical points:

```mermaid
flowchart LR
    Process1["Process 1"] --> Barrier["torch.distributed.barrier()"]
    Process2["Process 2"] --> Barrier
    Process3["Process 3"] --> Barrier
    Process4["Process 4"] --> Barrier
    Barrier --> NextPhase["Next processing phase"]
```

Barriers are used at key points in the workflow:
1. After local processing is complete
2. After result aggregation
3. Before terminating the process

Sources: [eval_audio/evaluate_asr.py:217](), [eval_audio/evaluate_chat.py:152](), [eval_audio/evaluate_emotion.py:145]()

## 7. Practical Usage

### 7.1 Running a Distributed Evaluation

To run a distributed evaluation on multiple GPUs:

1. Set the appropriate environment variables:
   ```bash
   export CUDA_VISIBLE_DEVICES=0,1,2,3
   export WORLD_SIZE=4
   ```

2. Execute the evaluation script:
   ```bash
   python -m torch.distributed.launch --nproc_per_node=4 \
       eval_audio/evaluate_asr.py \
       --checkpoint Qwen/Qwen2-Audio-7B \
       --dataset librispeech
   ```

3. Results from all processes will be automatically aggregated and saved by the rank 0 process.

Sources: [eval_audio/evaluate_asr.py:101-114](), [demo/demo.sh:1-14]()

### 7.2 Launching the Web Demo in Distributed Mode

To run the web demo using multiple GPUs:

```bash
bash demo/demo.sh
```

This script configures the distributed environment and launches the web demo with the specified parameters.

Sources: [demo/demo.sh:1-14]()

## 8. Conclusion

The distributed processing capabilities in Qwen2-Audio enable efficient utilization of multiple GPUs for both inference and evaluation. By leveraging PyTorch's distributed communication tools, the system achieves effective data parallelism, allowing it to process larger datasets more quickly.

The implementation follows common best practices for distributed processing, including proper initialization, efficient data partitioning, synchronization at critical points, and result aggregation.