<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/core.py](ChatTTS/core.py)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)

</details>



ChatTTS is a generative speech model specifically designed for dialogue scenarios such as LLM assistants. It focuses on natural and expressive speech synthesis with precise control over prosodic features including laughter, pauses, and interjections. This page provides a high-level overview of the system architecture, components, and functionality.

For detailed information about specific model components, see [Model Components](#3). For details on the different ways to use ChatTTS, see [User Interfaces](#4).

Sources: [README.md:5-39]()

## System Architecture

The following diagram illustrates the main components of the ChatTTS system and their relationships:

```mermaid
graph TD
    User["User"] --> |"text"| ChatInfer["Chat.infer()"]
    
    subgraph "Core Components"
        ChatInfer --> Normalizer["normalizer()"]
        ChatInfer --> RefineText["_refine_text()"]
        ChatInfer --> InferCode["_infer_code()"]
        ChatInfer --> DVAEComponent["dvae / decoder"]
        ChatInfer --> VocosComponent["vocos.decode()"]
        ChatInfer --> Speaker["speaker"]
        
        Normalizer --> |"normalized_text"| RefineText
        RefineText --> |"refined_text"| InferCode
        Speaker --> |"spk_emb"| InferCode
        InferCode --> |"result.ids / result.hiddens"| DVAEComponent
        DVAEComponent --> |"mel_specs"| VocosComponent
    end
    
    ChatInfer --> |"wavs"| AudioOut["Audio Output"]
```

The `Chat` class serves as the central controller of the system. When `infer()` is called, text is first processed by the `Normalizer`, then optionally refined by the GPT model via `_refine_text()`. The `_infer_code()` method generates audio codes with input from the `Speaker` component. These codes are decoded by either the `dvae` or `decoder` component into mel spectrograms, which are finally converted into waveforms by the `Vocos` component.

Sources: [ChatTTS/core.py:31-66](), [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-537]()

## TTS Inference Pipeline

The text-to-speech process in ChatTTS follows a comprehensive pipeline:

```mermaid
flowchart LR
    Input["text input"] --> Normalize["normalizer()"]
    Normalize --> Refine["_refine_text()"]
    Refine --> CodeGen["_infer_code()"]
    CodeGen --> Decode["_decode_to_wavs()"]
    
    subgraph "Text Normalization"
        NormalizeOp["do_text_normalization"]
        HomophoneReplace["do_homophone_replacement"]
    end
    
    subgraph "Text Refinement (optional)"
        RefineParams["RefineTextParams"]
        TokenizeText["tokenizer.encode()"]
        GPTGenText["gpt.generate()"]
    end
    
    subgraph "Audio Code Generation"
        InferParams["InferCodeParams"]
        SpeakerEmbed["speaker.decorate_code_prompts()"]
        GPTGenerate["gpt.generate()"]
    end
    
    subgraph "Audio Decoding"
        ProcessResult["result.hiddens / result.ids"]
        GenerateSpecs["dvae() / decoder()"]
        VocosWaveform["_vocos_decode()"]
    end
    
    NormalizeOp --- HomophoneReplace
    RefineParams --- TokenizeText --- GPTGenText
    InferParams --- SpeakerEmbed --- GPTGenerate
    ProcessResult --- GenerateSpecs --- VocosWaveform
```

1. **Text Normalization**: The `Normalizer` cleans and standardizes input text, handling language-specific features and homophone replacement.
   
2. **Text Refinement** (optional): The GPT model refines the text, adding prosody markers for improved speech quality. This step can be skipped with `skip_refine_text=True`.
   
3. **Audio Code Generation**: Using the (optionally) refined text and speaker embeddings, the system generates discrete audio tokens.
   
4. **Audio Decoding**: The audio tokens are converted to mel spectrograms and then to waveforms.

Sources: [ChatTTS/core.py:384-502]()

## Key Components

The following table outlines the primary classes that make up the ChatTTS system:

| Component | Purpose | Source |
|-----------|---------|--------|
| `Chat` | Main class that orchestrates the entire TTS pipeline | [ChatTTS/core.py:31-750]() |
| `Normalizer` | Handles text normalization and homophone replacement | [ChatTTS/core.py:38-41]() |
| `GPT` | Handles text refinement and audio code generation | [ChatTTS/core.py:344-356]() |
| `DVAE` | Converts between audio codes and mel spectrograms | [ChatTTS/core.py:320-331]() |
| `Vocos` | Neural vocoder that transforms spectrograms into waveforms | [ChatTTS/core.py:296-315]() |
| `Speaker` | Manages voice characteristics and embeddings | [ChatTTS/core.py:359-362]() |
| `Tokenizer` | Processes text into tokens for the model | [ChatTTS/core.py:376-378]() |

Sources: [ChatTTS/core.py:31-380]()

## Core Methods

The central methods of the `Chat` class that drive the TTS process:

| Method | Purpose |
|--------|---------|
| `load()` | Loads all required models and components |
| `infer()` | Main method to generate speech from text |
| `_infer()` | Internal implementation of the inference pipeline |
| `_refine_text()` | Refines text with appropriate prosody markers |
| `_infer_code()` | Generates audio codes from text |
| `_decode_to_wavs()` | Converts audio codes to waveforms |
| `sample_random_speaker()` | Generates a random speaker embedding |
| `sample_audio_speaker()` | Extracts speaker characteristics from audio |

Sources: [ChatTTS/core.py:136-162](), [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-502](), [ChatTTS/core.py:539-660](), [ChatTTS/core.py:662-749](), [ChatTTS/core.py:175-179]()

## Usage Patterns

ChatTTS can be used through multiple interfaces:

### Python API

```python
import ChatTTS
import torch
import torchaudio

# Initialize and load models
chat = ChatTTS.Chat()
chat.load(compile=False)  # Set to True for better performance

# Basic inference
texts = ["Hello, this is a test."]
wavs = chat.infer(texts)

# Save output
torchaudio.save("output.wav", torch.from_numpy(wavs[0]), 24000)
```

### Advanced Features

#### Speaker Control

```python
# Sample a random speaker
rand_spk = chat.sample_random_speaker()

# Apply speaker embedding to generation
params_infer_code = ChatTTS.Chat.InferCodeParams(
    spk_emb = rand_spk,
    temperature = 0.3
)
```

#### Prosody Control

```python
# Sentence-level control
params_refine_text = ChatTTS.Chat.RefineTextParams(
    prompt='[oral_2][laugh_0][break_6]',
)

# Word-level control
text = 'What is [uv_break]your favorite food?[laugh][lbreak]'
wavs = chat.infer(text, skip_refine_text=True)
```

Sources: [README.md:169-235]()

## Supported Languages

ChatTTS currently supports:
- English
- Chinese

Additional languages are planned for future releases.

Sources: [README.md:29-31]()

## Key Parameters

The inference process can be customized through two parameter classes:

### RefineTextParams

Controls the text refinement stage:

```python
params_refine_text = ChatTTS.Chat.RefineTextParams(
    prompt="",            # Special tokens for text refinement
    top_P=0.7,            # Top-P sampling value
    top_K=20,             # Top-K sampling value
    temperature=0.7,      # Controls randomness
    repetition_penalty=1.0, # Prevents repetitions
    max_new_token=384     # Maximum tokens to generate
)
```

### InferCodeParams

Controls the audio code generation stage:

```python
params_infer_code = ChatTTS.Chat.InferCodeParams(
    prompt="[speed_5]",   # Special tokens for audio generation
    spk_emb=None,         # Speaker embedding string
    temperature=0.3,      # Controls randomness
    repetition_penalty=1.05, # Prevents repetitions
    max_new_token=2048,   # Maximum tokens to generate
    stream_batch=24,      # Batch size for streaming
    stream_speed=12000    # Speed for streaming
)
```

Sources: [ChatTTS/core.py:181-206]()

This overview provides a technical understanding of the ChatTTS system architecture, components, and usage patterns. For more detailed information on specific components and features, please refer to the relevant wiki pages.

---

