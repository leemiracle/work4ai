# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to Dia, a 1.6B parameter text-to-speech model created by Nari Labs. The document covers the system's purpose, capabilities, architecture, and key components. For detailed usage instructions, see [Using Dia](#3), and for installation details, see [Installation & Deployment](#4).

## Purpose and Scope

Dia is designed to directly generate highly realistic dialogue from text transcripts. It specializes in creating natural-sounding conversational speech with support for multiple speakers, non-verbal communications, and voice cloning capabilities. The model is primarily focused on English language generation and is intended for research and educational purposes.

Sources: [README.md:16-20]()

## System Capabilities

Dia offers the following key capabilities:

- **Multi-speaker dialogue generation** using speaker tags (`[S1]`, `[S2]`)
- **Non-verbal communication** generation including laughter, coughing, throat clearing, etc.
- **Voice cloning** through audio prompt conditioning, enabling control over tone and emotion
- **Natural-sounding speech** with realistic cadence and intonation

The system provides multiple interfaces to access these capabilities, including a Python API, command-line interface, and web-based Gradio UI.

Sources: [README.md:16-20](), [README.md:60-67]()

## High-Level Architecture

### System Components Overview

```mermaid
graph TD
    subgraph "User Interfaces"
        gradioUI["Gradio UI\n(app.py)"]
        cli["CLI\n(cli.py)"]
        pythonAPI["Python API\n(dia.model.Dia)"]
    end
    
    subgraph "Core Model"
        diaModel["Dia Model (1.6B parameters)"]
        transformer["Transformer Architecture\n(EncoderLayer, DecoderLayer)"]
        audioProc["Audio Processing\n(DAC)"]
        
        diaModel --- transformer
        diaModel --- audioProc
    end
    
    subgraph "Input/Output"
        textInput["Text Input\n[S1]/[S2] Tags"]
        audioPrompt["Audio Prompt\n(for voice cloning)"]
        audioOutput["Audio Output\n(.mp3)"]
    end
    
    gradioUI --> diaModel
    cli --> diaModel
    pythonAPI --> diaModel
    
    textInput --> diaModel
    audioPrompt -.-> diaModel
    diaModel --> audioOutput
```

Sources: [README.md:28-84]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        text["Text Input"] --> textProc["Text Processing\n(Speaker Tags)"]
        audioIn["Optional Audio Prompt"] --> audioPrep["Audio Preparation"]
    end
    
    subgraph "Model Inference"
        encoder["Encoder"]
        decoder["Decoder"]
        
        textProc --> encoder
        encoder --> decoder
        audioPrep -.-> decoder
    end
    
    subgraph "Output Generation"
        decoder --> audioGen["Audio Token Generation"]
        audioGen --> dacDec["DAC Audio Decoding"]
        dacDec --> output["Audio Output (.mp3)"]
    end
```

Sources: [README.md:70-84]()

## Key Components and Their Roles

### Core Model Components

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| **Dia Model** | Main model class that handles text-to-speech generation | `dia.model.Dia` |
| **Transformer Architecture** | Encoder-decoder transformer-based neural network (1.6B parameters) | Encoder/Decoder layers |
| **Descript Audio Codec (DAC)** | Audio encoding and decoding system | Referenced in audio processing |

The core of Dia is a 1.6B parameter transformer model that processes text input and generates corresponding speech output. It follows an encoder-decoder architecture, where:

1. The **encoder** processes the input text (with speaker tags)
2. The **decoder** generates audio tokens based on the encoded text and optional audio prompt
3. The **DAC (Descript Audio Codec)** converts the generated audio tokens into a waveform

Sources: [README.md:16](), [README.md:70-84]()

### User Interfaces

Dia provides multiple interfaces for users to interact with the system:

```mermaid
graph LR
    user["User"] --> gradio["Gradio Web UI\n(app.py)"]
    user --> cli["Command Line Interface\n(cli.py)"]
    user --> pythonLib["Python Library\n(dia.model.Dia)"]
    
    gradio --> model["Dia Model"]
    cli --> model
    pythonLib --> model
    
    subgraph "Example Use Cases"
        simple["Simple Generation"]
        voice["Voice Cloning"]
    end
    
    pythonLib --> simple
    pythonLib --> voice
```

Sources: [README.md:37-55](), [README.md:70-84]()

## Features in Detail

### Speaker Awareness

Dia recognizes and processes speaker tags in the input text, allowing it to generate dialogue with distinct voices for different speakers. The model uses `[S1]` and `[S2]` tags to differentiate between speakers in a conversation.

Example input format:
```
[S1] Hello, how are you today? [S2] I'm doing well, thank you for asking! How about you? [S1] I'm great, thanks.
```

Sources: [README.md:62]()

### Non-verbal Communication

The model can generate various non-verbal sounds commonly found in natural conversation, including:

- Laughter: `(laughs)`, `(chuckle)`
- Vocal sounds: `(clears throat)`, `(sighs)`, `(gasps)`, `(coughs)`
- Physical actions: `(claps)`, `(inhales)`, `(exhales)`
- Musical elements: `(singing)`, `(sings)`, `(humming)`, `(whistles)`

These non-verbal elements add realism and expressiveness to the generated dialogue.

Sources: [README.md:63-66]()

### Voice Cloning

Dia supports voice cloning by conditioning the output on an audio prompt. This allows users to generate speech that mimics the speaking style, tone, and characteristics of the provided audio sample.

```mermaid
sequenceDiagram
    actor User
    participant Interface
    participant Dia as "dia.model.Dia"
    participant DAC as "Descript Audio Codec"
    
    User->>Interface: Provide text input
    User->>Interface: Provide audio prompt
    Interface->>Dia: generate(text, audio_prompt)
    Dia->>Dia: Process text input
    Dia->>Dia: Extract audio features from prompt
    Dia->>Dia: Generate audio tokens conditioned on prompt
    Dia->>DAC: Decode audio tokens to waveform
    DAC->>Interface: Return audio waveform
    Interface->>User: Present generated audio
```

Sources: [README.md:67-68](), [README.md:66-67]()

## Performance and Hardware Requirements

Dia has been optimized for GPU execution with PyTorch 2.0+ and CUDA 12.6. The model offers different performance characteristics based on precision settings:

| Precision | Realtime Factor (with compile) | Realtime Factor (without compile) | VRAM Usage |
|-----------|--------------------------------|-----------------------------------|------------|
| `bfloat16` | 2.1x | 1.5x | ~10GB |
| `float16` | 2.2x | 1.3x | ~10GB |
| `float32` | 1x | 0.9x | ~13GB |

The model performance was benchmarked on an NVIDIA RTX 4090. Future improvements planned include quantization for greater memory efficiency and optimized inference speed.

Sources: [README.md:88-101]()

## Usage Considerations

Dia is intended for research and educational purposes. The system should be used responsibly, avoiding:
- Identity misuse (generating speech resembling real individuals without permission)
- Creating deceptive content
- Any illegal or malicious applications

For detailed usage instructions, see [Python API](#3.1), [Command Line Interface](#3.3), and [Gradio Web Interface](#3.4).

Sources: [README.md:105-117]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dia/audio.py](dia/audio.py)
- [dia/config.py](dia/config.py)
- [dia/layers.py](dia/layers.py)
- [dia/model.py](dia/model.py)

</details>



This page documents the technical architecture of the Dia text-to-speech model. It covers the transformer-based encoder-decoder design, attention mechanisms, audio processing components, and the inference pipeline. For information on how to use the Dia system, see [Using Dia](#3), and for installation instructions, see [Installation & Deployment](#4).

## 1. Overview

Dia is a transformer-based text-to-speech model specifically designed for dialogue generation. It employs an encoder-decoder architecture that transforms text input into audio tokens, which are then converted to speech waveforms. The model supports voice cloning by conditioning its generation on optional audio prompts.

```mermaid
graph TD
    subgraph "Dia Model Architecture"
        Input["Text Input"] --> Encoder["Encoder"]
        Encoder --> CrossAttn["Cross-Attention"]
        CrossAttn --> Decoder["Decoder"]
        OptionalAudio["Optional Audio Prompt"] -.-> Decoder
        Decoder --> AudioTokens["Audio Tokens"]
        AudioTokens --> DAC["Descript Audio Codec"]
        DAC --> AudioOutput["Speech Waveform"]
    end
```

Sources: [dia/model.py:79-103](). [dia/layers.py:609-617]()

## 2. Core Components

The `DiaModel` class serves as the central orchestrator, consisting of two primary modules:

```mermaid
classDiagram
    class DiaModel {
        +encoder: Encoder
        +decoder: Decoder
        +forward()
    }
    
    class Encoder {
        +embedding: nn.Embedding
        +layers: EncoderLayer[]
        +norm: RMSNorm
        +forward()
    }
    
    class Decoder {
        +embeddings: nn.Embedding[]
        +layers: DecoderLayer[]
        +norm: RMSNorm
        +logits_dense: DenseGeneral
        +forward()
        +decode_step()
        +precompute_cross_attn_cache()
    }
    
    DiaModel --> Encoder
    DiaModel --> Decoder
    
    class EncoderLayer {
        +pre_sa_norm: RMSNorm
        +self_attention: Attention
        +post_sa_norm: RMSNorm
        +mlp: MlpBlock
        +forward()
    }
    
    class DecoderLayer {
        +pre_sa_norm: RMSNorm
        +self_attention: Attention
        +pre_ca_norm: RMSNorm
        +cross_attention: Attention
        +pre_mlp_norm: RMSNorm
        +mlp: MlpBlock
        +forward()
    }
    
    Encoder --> EncoderLayer
    Decoder --> DecoderLayer
```

Sources: [dia/layers.py:275-366](), [dia/layers.py:367-607](), [dia/layers.py:609-617]()

## 3. Configuration System

The model architecture is controlled by a hierarchical configuration system implemented in `DiaConfig`:

```mermaid
graph TD
    DiaConfig["DiaConfig"] --> ModelConfig["ModelConfig"]
    DiaConfig --> DataConfig["DataConfig"]
    DiaConfig --> TrainingConfig["TrainingConfig"]
    
    ModelConfig --> EncoderConfig["EncoderConfig"]
    ModelConfig --> DecoderConfig["DecoderConfig"]
    
    EncoderConfig --> EncParams["n_layer, n_embd,\nn_head, head_dim"]
    DecoderConfig --> DecParams["n_layer, n_embd,\ngqa_query_heads, kv_heads"]
    DataConfig --> DataParams["text_length, audio_length,\nchannels, delay_pattern"]
```

Sources: [dia/config.py:134-150](), [dia/config.py:22-58](), [dia/config.py:61-76](), [dia/config.py:79-101](), [dia/config.py:103-127]()

## 4. Encoder Architecture

The encoder transforms input text tokens into a contextual representation:

```mermaid
graph TD
    TextInput["Text Input Tokens"] --> TextEmbed["Token Embeddings"]
    TextEmbed --> EncoderStack["Encoder Layers Stack"]
    EncoderStack --> EncoderOutput["Encoder Output\n(Context Representation)"]
    
    subgraph "Encoder Layer Structure"
        Input["Layer Input"] --> PreNorm["Pre-Attention Norm"]
        PreNorm --> SelfAttn["Self-Attention"]
        SelfAttn --> Residual1["Residual Connection"]
        Residual1 --> PostNorm["Post-Attention Norm"]
        PostNorm --> MLP["MLP Block"]
        MLP --> Residual2["Residual Connection"]
        Residual2 --> Output["Layer Output"]
    end
```

The encoder consists of:

1. **Embedding Layer**: Converts text tokens to embeddings
2. **Encoder Layers**: A stack of `n_layer` transformer blocks
   - Each block has self-attention followed by MLP
   - RMSNorm is used for normalization
3. **Final Layer Norm**: Normalizes the encoder output

Sources: [dia/layers.py:332-366](), [dia/layers.py:275-330]()

## 5. Decoder Architecture

The decoder is more complex than the encoder, generating audio tokens auto-regressively:

```mermaid
graph TD
    DecoderInput["Previous Audio Tokens"] --> MultiChannelEmbed["Multi-Channel Embeddings"]
    MultiChannelEmbed --> DecoderStack["Decoder Layers Stack"]
    EncoderOutput["Encoder Output"] --> DecoderStack
    DecoderStack --> FinalNorm["Final Layer Norm"]
    FinalNorm --> LogitsDense["Logits Dense Projection"]
    LogitsDense --> TokenPrediction["Token Prediction\n(per channel)"]
    
    subgraph "Decoder Layer Structure"
        Input["Layer Input"] --> PreSANorm["Pre-Self-Attention Norm"]
        PreSANorm --> SelfAttn["Causal Self-Attention\n(GQA)"]
        SelfAttn --> SAResidual["Residual Connection"]
        
        SAResidual --> PreCANorm["Pre-Cross-Attention Norm"]
        PreCANorm --> CrossAttn["Cross-Attention\n(with Encoder Output)"]
        CrossAttn --> CAResidual["Residual Connection"]
        
        CAResidual --> PreMLPNorm["Pre-MLP Norm"]
        PreMLPNorm --> MLP["MLP Block"]
        MLP --> MLPResidual["Residual Connection"]
        MLPResidual --> Output["Layer Output"]
    end
```

Key features of the decoder:

1. **Multi-Channel Embeddings**: Handles multiple audio channels (9 by default)
2. **Group-Query Attention (GQA)**: Used in self-attention for efficiency
   - `gqa_query_heads` query heads share `kv_heads` key-value pairs
3. **Cross-Attention**: Connects to encoder output
4. **KV Caching**: Optimizes autoregressive generation
5. **Per-Channel Output**: Generates tokens for each audio channel

Sources: [dia/layers.py:470-607](), [dia/layers.py:367-469]()

## 6. Attention Mechanisms

Dia uses a specialized attention implementation:

```mermaid
graph TD
    subgraph "Attention Module"
        Input["Input Tensor"] --> QProj["Query Projection"]
        Input --> KProj["Key Projection"]
        Input --> VProj["Value Projection"]
        
        QProj --> RotaryEmbQ["Rotary Position\nEmbedding (RoPE)"]
        KProj --> RotaryEmbK["Rotary Position\nEmbedding (RoPE)"]
        
        RotaryEmbQ --> ScaledDotProduct["Scaled Dot-Product\nAttention"]
        RotaryEmbK --> ScaledDotProduct
        VProj --> ScaledDotProduct
        
        ScaledDotProduct --> OutputProj["Output Projection"]
        OutputProj --> Output["Attention Output"]
    end
```

The attention implementation includes:

1. **DenseGeneral Projections**: Custom projection layer used for Q/K/V transformations
2. **Rotary Position Embedding (RoPE)**: Position encoding method that preserves relative position information
3. **Grouped-Query Attention**: In decoder self-attention, multiple query heads share key-value pairs
4. **KV Caching**: During inference, key-value pairs are cached to avoid redundant computations

Sources: [dia/layers.py:140-273](), [dia/layers.py:97-138]()

## 7. Audio Processing

Dia includes specialized audio processing for handling multi-channel audio generation:

```mermaid
flowchart LR
    subgraph "Audio Delay Pattern System"
        TokenGeneration["Token Generation\n(Channel by Channel)"] --> ApplyDelay["Apply Delay Pattern"]
        ApplyDelay --> AudioSequence["Delayed Audio Sequence"]
        AudioSequence --> RevertDelay["Revert Delay Pattern"]
        RevertDelay --> AudioTokens["Final Audio Tokens"]
        AudioTokens --> DACDecoding["DAC Decoding"]
        DACDecoding --> Waveform["Audio Waveform"]
    end
```

Key audio processing components:

1. **Delay Pattern**: Each audio channel is offset by a specific delay value
   - Default pattern: `[0, 8, 9, 10, 11, 12, 13, 14, 15]`
2. **Apply/Revert Functions**: Handle the delayed audio token processing
3. **Descript Audio Codec (DAC)**: Converts between discrete tokens and audio waveforms

Sources: [dia/audio.py:6-42](), [dia/audio.py:44-85](), [dia/audio.py:88-163](), [dia/audio.py:166-186]()

## 8. Inference Pipeline

The generation process follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Model as Dia Model
    participant Encoder
    participant Decoder
    participant DAC as Descript Audio Codec
    
    User->>Model: Text input + optional audio prompt
    Model->>Model: Prepare inputs
    Model->>Encoder: Encode text
    Encoder->>Model: Return encoder output
    
    Model->>Decoder: Precompute cross-attention cache
    Model->>Model: Initialize decoder state
    
    loop Until EOS token or max_tokens
        Model->>Decoder: Get next token prediction
        Decoder->>Model: Return token logits
        Model->>Model: Sample next token with CFG
        
        alt If EOS detected
            Model->>Model: Begin EOS sequence
        end
        
        Model->>Model: Update generated tokens
    end
    
    Model->>Model: Process final tokens
    Model->>DAC: Decode audio tokens
    DAC->>Model: Return audio waveform
    Model->>User: Return generated audio
```

The inference process includes:

1. **Text Input Preparation**: Encodes and tokenizes text, applying special token handling
2. **Audio Prompt Processing**: Optionally processes an audio prompt for voice cloning
3. **Classifier-Free Guidance (CFG)**: Uses both conditional and unconditional paths to guide generation
   - Controls the fidelity to the text/voice prompt with `cfg_scale` parameter
4. **Token Sampling**: Temperature-based sampling with top-p (nucleus) filtering
5. **EOS Detection**: Detects end-of-sequence and applies appropriate padding

Sources: [dia/model.py:348-447](), [dia/model.py:180-204](), [dia/model.py:205-244](), [dia/model.py:27-60]()

## 9. State Management

Dia uses specialized state classes to manage the generation process:

```mermaid
classDiagram
    class EncoderInferenceState {
        +positions: Tensor
        +attn_mask: Tensor
    }
    
    class DecoderInferenceState {
        +enc_out: Tensor
        +enc_positions: Tensor
        +dec_positions: Tensor
        +dec_cross_attn_mask: Tensor
        +self_attn_cache: List[KVCache]
        +cross_attn_cache: List[KVCache]
        +prepare_step()
    }
    
    class KVCache {
        +k: Tensor
        +v: Tensor
        +update()
        +prefill()
    }
    
    class DecoderOutput {
        +generated_tokens: Tensor
        +prefill_step: int
        +prefill()
        +update_one()
        +get_tokens_at()
    }
    
    DecoderInferenceState --> EncoderInferenceState
    DecoderInferenceState --> KVCache
```

These state management classes handle:

1. **Position Tracking**: Manages token positions for positional embeddings
2. **Attention Masks**: Proper masking for self-attention and cross-attention
3. **KV Caching**: Efficient storage and retrieval of key-value pairs during generation
4. **Token Tracking**: Maintains the sequence of generated tokens

Sources: [dia/model.py:246-267](), [dia/state.py]() (referenced in code but file not provided)

## 10. Model Initialization and Loading

Dia provides two main ways to instantiate the model:

1. **From Pretrained**: Loads the model from Hugging Face Hub
   ```python
   model = Dia.from_pretrained("nari-labs/Dia-1.6B")
   ```

2. **From Local**: Loads the model from local configuration and checkpoint files
   ```python
   model = Dia.from_local("path/to/config.json", "path/to/checkpoint.pth")
   ```

The model also supports different compute precision options:
- FLOAT32: Full precision (default)
- FLOAT16: Half precision
- BFLOAT16: Brain floating point

Sources: [dia/model.py:104-170](), [dia/model.py:63-76]()

## Summary

The Dia model architecture is a specialized transformer-based system designed for high-quality dialogue speech synthesis. Its key innovations include:

1. An encoder-decoder architecture tailored for text-to-speech
2. Multi-channel audio token generation
3. Efficient attention mechanisms (GQA and KV caching)
4. Audio delay pattern processing for better audio quality
5. Voice cloning through audio prompt conditioning
6. Classifier-Free Guidance for controllable generation

This architecture enables Dia to produce natural-sounding dialogue with the ability to clone voices from short audio prompts.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dia/__init__.py](dia/__init__.py)
- [dia/model.py](dia/model.py)

</details>



This page details the key classes and functions that form the core implementation of the Dia text-to-speech system. It covers the primary model components, state management, and generation process. For details about the transformer architecture specifically, see [Transformer Architecture](#2.2). For information about audio processing, see [Audio Processing](#2.3).

## Model Overview

Dia is structured as a modular system with distinct components handling different aspects of the text-to-speech generation process. At a high level, the system consists of encoder-decoder architecture, state management, audio processing, and configuration components.

```mermaid
classDiagram
    class Dia {
        +config: DiaConfig
        +model: DiaModel
        +dac_model
        +generate()
        +from_pretrained()
        +from_local()
    }
    
    class DiaModel {
        +encoder
        +decoder
    }
    
    class DiaConfig {
        +model: ModelConfig
        +data: DataConfig
        +training: TrainingConfig
    }

    class EncoderInferenceState {
        +kv_cache
    }

    class DecoderInferenceState {
        +kv_cache
        +cross_attn_cache
    }

    class DecoderOutput {
        +generated_tokens
    }

    Dia --> DiaModel : contains
    Dia --> DiaConfig : configured by
    DiaModel --> "Encoder" : contains
    DiaModel --> "Decoder" : contains
    Dia ..> EncoderInferenceState : creates/uses
    Dia ..> DecoderInferenceState : creates/uses
    Dia ..> DecoderOutput : creates/uses
```

Sources: [dia/model.py:10-13](), [dia/model.py:79-102](), [dia/model.py:258-266]()

## Main Classes

### Dia

The `Dia` class is the primary entry point for the system, providing a high-level interface for text-to-speech generation. It handles model initialization, loading weights, and the generation process.

Key responsibilities:
- Loading models from local files or Hugging Face Hub
- Managing compute resources (device selection and compute precision)
- Preparing text and audio inputs for generation
- Coordinating the generation process
- Audio encoding and decoding

```mermaid
flowchart TD
    subgraph "Main Dia Class"
        init["__init__()"]
        from_local["from_local()"]
        from_pretrained["from_pretrained()"]
        generate["generate()"]
        
        init --> load_dac["_load_dac_model()"]
        from_local --> init
        from_pretrained --> from_local
        generate --> prepare["_prepare_generation()"]
        prepare --> dec_step["_decoder_step()"]
        dec_step --> gen_output["_generate_output()"]
    end
    
    subgraph "Input Processing"
        prepare_text["_prepare_text_input()"]
        prepare_audio["_prepare_audio_prompt()"]
        load_audio["load_audio()"]
        
        prepare --> prepare_text
        prepare --> prepare_audio
        prepare_audio --> load_audio
    end
    
    subgraph "Output Processing"
        save_audio["save_audio()"]
        gen_output --> save_audio
    end
```

Sources: [dia/model.py:79-448](), [dia/__init__.py:1-6]()

### DiaModel

The `DiaModel` class implements the neural network architecture used by Dia. It contains both an encoder and decoder component following the transformer pattern.

Sources: [dia/model.py:12](), [dia/model.py:101]()

### State Management

The Dia system uses state management classes to track and manage the state of the generation process.

```mermaid
classDiagram
    class EncoderInferenceState {
        +positions
        +kv_cache
        +static new(config, input)
    }
    
    class DecoderInferenceState {
        +positions
        +kv_cache
        +cross_attn_cache
        +prepare_step()
        +static new(config, enc_state, encoder_out, cross_attn_cache)
    }
    
    class DecoderOutput {
        +generated_tokens
        +prefill_step
        +prefill(tokens, step)
        +update_one(token, step)
        +get_tokens_at(step)
        +static new(config, device)
    }
    
    DecoderInferenceState --> EncoderInferenceState : references
    DecoderOutput ..> DecoderInferenceState : used with
```

The state management system handles:
- Tracking positions in the sequence
- Maintaining key-value cache for attention mechanisms
- Storing generated tokens
- Managing cross-attention between encoder and decoder

Sources: [dia/model.py:13](). [dia/model.py:258-266]()

## Generation Process

The generation process in Dia follows a step-by-step approach to transform text input into audio output. The diagram below illustrates this process:

```mermaid
sequenceDiagram
    participant User
    participant Dia
    participant DiaModel
    participant EncoderState
    participant DecoderState
    participant DecoderOutput
    participant DAC

    User->>Dia: generate(text, audio_prompt)
    Dia->>Dia: _prepare_text_input(text)
    Dia->>Dia: _prepare_audio_prompt(audio_prompt)
    
    Dia->>EncoderState: new(config, input)
    Dia->>DiaModel: encoder(input, enc_state)
    DiaModel-->>Dia: encoder_out
    
    Dia->>DiaModel: precompute_cross_attn_cache()
    Dia->>DecoderState: new(config, enc_state, encoder_out, cross_attn_cache)
    Dia->>DecoderOutput: new(config, device)
    Dia->>DecoderOutput: prefill(tokens, step)
    
    loop For each generation step
        Dia->>DecoderState: prepare_step(step)
        Dia->>DecoderOutput: get_tokens_at(step)
        Dia->>Dia: _decoder_step(tokens, state, generation_params)
        Dia->>DecoderOutput: update_one(pred_token, step)
        Note over Dia: Check for EOS token or max length
    end
    
    Dia->>Dia: _generate_output(generated_codes)
    Dia->>DAC: decode(codebook)
    DAC-->>Dia: audio_waveform
    Dia-->>User: audio output
```

Sources: [dia/model.py:246-447]()

### Generation Parameters

The generation process can be controlled through several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `text` | Input text to convert to speech | (Required) |
| `max_tokens` | Maximum number of tokens to generate | Configured in DiaConfig |
| `cfg_scale` | Classifier-free guidance scale | 3.0 |
| `temperature` | Sampling temperature (higher = more random) | 1.3 |
| `top_p` | Top-p sampling threshold | 0.95 |
| `cfg_filter_top_k` | Top-k filtering for classifier-free guidance | 35 |
| `audio_prompt` | Optional audio for voice cloning | None |

Sources: [dia/model.py:349-366]()

## Text Input Processing

Dia processes text input through the following steps:

1. Encode text as UTF-8 bytes
2. Replace speaker tags (`[S1]`, `[S2]`) with special byte values
3. Pad or truncate to the configured length
4. Create tensor and move to the appropriate device

```mermaid
flowchart LR
    text["Raw Text Input"] --> bytes["UTF-8 Bytes"]
    bytes --> replace["Replace Speaker Tags"]
    replace --> pad["Pad/Truncate"]
    pad --> tensor["Create Tensor"]
    tensor --> device["Move to Device"]
```

Sources: [dia/model.py:180-203]()

## Audio Prompt Processing

For voice cloning, Dia can accept an audio prompt that conditions the generation:

1. Create a beginning-of-sequence token
2. Append the encoded audio prompt (if provided)
3. Apply audio delay pattern
4. Process through the DAC encoder

Sources: [dia/model.py:205-244](), [dia/model.py:334-341]()

## Token Sampling

The token sampling process is a critical component that affects the quality and diversity of generated speech:

```mermaid
flowchart TD
    logits["Logits from Decoder"] --> temp["Apply Temperature"]
    temp --> topk["Optional Top-K Filtering"]
    topk --> topp["Top-P (Nucleus) Sampling"]
    topp --> softmax["Softmax to Get Probabilities"]
    softmax --> sample["Sample Token"]
```

The sampling process includes:
1. Temperature scaling to control randomness
2. Optional top-k filtering to restrict to the most likely tokens
3. Top-p (nucleus) sampling to sample from the most probable tokens
4. Multinomial sampling from the final probability distribution

Sources: [dia/model.py:27-60]()

## Configuration System

The configuration system provides a structured way to define and manage model parameters:

```mermaid
classDiagram
    class DiaConfig {
        +model: ModelConfig
        +data: DataConfig
        +training: TrainingConfig
        +static load(path)
    }
    
    class ModelConfig {
        +encoder: EncoderConfig
        +decoder: DecoderConfig
    }
    
    class DataConfig {
        +text_length
        +audio_length
        +text_pad_value
        +audio_pad_value
        +audio_eos_value
        +audio_bos_value
        +delay_pattern
        +channels
    }
    
    class TrainingConfig {
        +learning_rate
        +weight_decay
        +warmup_steps
    }
    
    DiaConfig --> ModelConfig
    DiaConfig --> DataConfig
    DiaConfig --> TrainingConfig
```

Sources: [dia/model.py:10](), [dia/model.py:126]()

## ComputeDtype Enumeration

Dia supports different compute precision modes through the `ComputeDtype` enum:

| Enum Value | PyTorch Dtype | Use Case |
|------------|---------------|----------|
| FLOAT32 | torch.float32 | Highest precision, slower |
| FLOAT16 | torch.float16 | Reduced precision, faster |
| BFLOAT16 | torch.bfloat16 | Brain floating point format |

Sources: [dia/model.py:63-76]()

## Utility Functions

Several utility functions support the core functionality:

- `_get_default_device()`: Selects the best available compute device (CUDA, MPS, or CPU)
- `_sample_next_token()`: Implements the token sampling logic with temperature and top-p sampling
- `apply_audio_delay()` and `revert_audio_delay()`: Handle audio delay patterns

Sources: [dia/model.py:19-26](), [dia/model.py:27-60](), [dia/model.py:10]()

## Integration with Descript Audio Codec (DAC)

Dia integrates with the Descript Audio Codec (DAC) for efficient audio encoding and decoding:

1. The DAC model is loaded automatically when initializing Dia
2. Audio prompts are encoded using the DAC encoder
3. Generated audio tokens are decoded using the DAC decoder

Sources: [dia/model.py:172-178](), [dia/model.py:304-332]()

---

# Page: Transformer Architecture

# Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dia/layers.py](dia/layers.py)
- [dia/state.py](dia/state.py)

</details>



This page documents the transformer neural network architecture used in the Dia text-to-speech system. It covers the encoder-decoder architecture, attention mechanisms, and key components that enable efficient and high-quality speech synthesis from text input.

For information about audio processing and codec integration, see [Audio Processing](#2.3).

## Overview

Dia implements a transformer-based encoder-decoder architecture specialized for text-to-speech generation. The model follows the principles of the standard transformer architecture with several text-to-speech-specific optimizations:

- An encoder processes text tokens to create contextual representations
- A decoder autoregressively generates audio tokens
- Specialized attention mechanisms including Grouped Query Attention (GQA)
- Rotary position embeddings (RoPE) for sequence position understanding

### High-Level Architecture

```mermaid
graph TD
    subgraph "Encoder"
        TextTokens["Text Tokens"] --> TextEmbeddings["Text Embeddings"]
        TextEmbeddings --> EncoderLayers["Encoder Layers Stack"]
        EncoderLayers --> EncoderOutput["Encoder Output\n(Contextual Representations)"]
    end
    
    subgraph "Decoder"
        AudioTokens["Audio Tokens"] --> AudioEmbeddings["Audio Embeddings"]
        EncoderOutput --> DecoderCrossAttn["Decoder Cross-Attention"]
        AudioEmbeddings --> DecoderSelfAttn["Decoder Self-Attention"]
        DecoderSelfAttn --> DecoderCrossAttn
        DecoderCrossAttn --> DecoderMLP["Decoder MLP"]
        DecoderMLP --> DecoderOutput["Decoder Output (Next Token Prediction)"]
    end
    
    EncoderOutput --> DecoderCrossAttn
    DecoderOutput --> NextToken["Next Audio Token"]
    
    style TextTokens fill:#f9f9f9
    style EncoderOutput fill:#f9f9f9
    style NextToken fill:#f9f9f9
```

Sources: [dia/layers.py:609-616](), [dia/layers.py:332-364](), [dia/layers.py:471-606]()

## Encoder Architecture

The encoder transforms the input text into contextual representations that are then passed to the decoder. It consists of a stack of identical layers, each with two main components: a self-attention mechanism and a feed-forward network.

### Encoder Components

```mermaid
graph TD
    subgraph "Encoder"
        TokenIDs["Text Token IDs"] --> Embedding["Embedding Layer \n(layers.py:342-345)"]
        Embedding --> EncoderLayers["Encoder Layers Stack"]
        
        subgraph "Single Encoder Layer"
            Input["Layer Input"] --> PreSANorm["Pre Self-Attention Norm \n(RMSNorm)"]
            PreSANorm --> SelfAttention["Self Attention"]
            SelfAttention --> SAResiConn["Residual Connection"]
            Input -->|"+"| SAResiConn
            SAResiConn --> PostSANorm["Post Self-Attention Norm \n(RMSNorm)"]
            PostSANorm --> MLP["MLP Block \n(SwiGLU activation)"]
            MLP --> MLPResiConn["Residual Connection"]
            SAResiConn -->|"+"| MLPResiConn
        end
        
        EncoderLayers --> FinalNorm["Final Layer Norm \n(RMSNorm)"]
        FinalNorm --> OutputReps["Contextualized Representations"]
    end
    
    style TokenIDs fill:#f9f9f9
    style OutputReps fill:#f9f9f9
```

Sources: [dia/layers.py:275-329](), [dia/layers.py:332-364]()

The `EncoderLayer` class ([dia/layers.py:275-329]()) implements a single transformer encoder layer with:

1. RMSNorm normalization before self-attention
2. Multi-head self-attention
3. Residual connection around self-attention
4. RMSNorm normalization before MLP
5. MLP block with SwiGLU activation
6. Residual connection around MLP

The complete encoder (`Encoder` class at [dia/layers.py:332-364]()) stacks multiple encoder layers, with a final normalization layer at the end.

## Decoder Architecture

The decoder generates audio tokens autoregressively based on the encoder's output representations and previously generated tokens. It extends the standard transformer decoder with optimizations for efficient speech generation.

### Decoder Components

```mermaid
graph TD
    subgraph "Decoder"
        TokenIDs["Audio Token IDs"] --> Embeddings["Channel Embeddings \n(layers.py:483-488)"]
        Embeddings --> DecoderLayers["Decoder Layers Stack"]
        
        subgraph "Single Decoder Layer"
            Input["Layer Input"] --> PreSANorm["Pre Self-Attention Norm \n(RMSNorm)"]
            PreSANorm --> SelfAttention["Self Attention \n(with Causal Masking)"]
            SelfAttention --> SAResiConn["Residual Connection"]
            Input -->|"+"| SAResiConn
            
            SAResiConn --> PreCANorm["Pre Cross-Attention Norm \n(RMSNorm)"]
            PreCANorm --> CrossAttention["Cross Attention \n(to Encoder Output)"]
            CrossAttention --> CAResiConn["Residual Connection"]
            SAResiConn -->|"+"| CAResiConn
            
            CAResiConn --> PreMLPNorm["Pre MLP Norm \n(RMSNorm)"]
            PreMLPNorm --> MLP["MLP Block \n(SwiGLU activation)"]
            MLP --> MLPResiConn["Residual Connection"]
            CAResiConn -->|"+"| MLPResiConn
        end
        
        DecoderLayers --> FinalNorm["Final Layer Norm \n(RMSNorm)"]
        FinalNorm --> LogitsDense["Logits Dense \n(layers.py:499-504)"]
        LogitsDense --> OutputLogits["Output Logits"]
    end
    
    EncoderOutput["Encoder Output"] --> CrossAttention
    
    style TokenIDs fill:#f9f9f9
    style EncoderOutput fill:#f9f9f9
    style OutputLogits fill:#f9f9f9
```

Sources: [dia/layers.py:367-469](), [dia/layers.py:471-606]()

The `DecoderLayer` class ([dia/layers.py:367-469]()) implements a single transformer decoder layer with:

1. RMSNorm normalization before self-attention
2. Masked multi-head self-attention (with optional GQA)
3. Residual connection around self-attention
4. RMSNorm normalization before cross-attention
5. Cross-attention to encoder outputs
6. Residual connection around cross-attention
7. RMSNorm normalization before MLP
8. MLP block with SwiGLU activation
9. Residual connection around MLP

The complete decoder (`Decoder` class at [dia/layers.py:471-606]()) stacks multiple decoder layers, with a final normalization layer and a projection to audio token logits.

## Attention Mechanisms

Dia implements several attention variants that are essential to the transformer architecture. The core attention implementation is in the `Attention` class ([dia/layers.py:140-272]()).

### Self-Attention Flow

```mermaid
flowchart LR
    Input["Input Tensor"] --> QProj["Query Projection \n(DenseGeneral)"]
    Input --> KProj["Key Projection \n(DenseGeneral)"]
    Input --> VProj["Value Projection \n(DenseGeneral)"]
    
    QProj --> RotaryQ["Apply Rotary Embeddings"]
    KProj --> RotaryK["Apply Rotary Embeddings"]
    
    RotaryQ --> Attention["Scaled Dot-Product Attention \n(F.scaled_dot_product_attention)"]
    RotaryK --> Attention
    VProj --> Attention
    
    Mask["Attention Mask"] --> Attention
    
    Attention --> OProj["Output Projection \n(DenseGeneral)"]
    OProj --> Output["Output Tensor"]
```

Sources: [dia/layers.py:140-272]()

### Key Attention Features

1. **Standard Multi-Head Attention** in the encoder
2. **Grouped Query Attention (GQA)** in the decoder self-attention to reduce compute and memory requirements
3. **Cross-Attention** in the decoder to attend to encoder outputs
4. **Rotary Position Embeddings (RoPE)** for positional information
5. **KV Caching** for efficient autoregressive generation

## Key Components

### MLP Block

The MLP block uses a SwiGLU activation function, which combines the benefits of gating and non-linearity:

```mermaid
flowchart LR
    Input["Input"] --> WiProj["Wi_fused Projection \n(layers.py:70-75)"]
    WiProj --> Split["Split into Gate & Up Projections"]
    Split --> Gate["Gate"]
    Split --> Up["Up"]
    Gate --> SiLU["SiLU Activation"]
    SiLU --> Multiply["Element-wise Multiply"]
    Up --> Multiply
    Multiply --> WoProj["Wo Projection \n(layers.py:77-82)"]
    WoProj --> Output["Output"]
```

Sources: [dia/layers.py:63-94]()

### DenseGeneral Layer

The `DenseGeneral` class is a custom linear projection that generalizes matrix multiplication operations. It's used throughout the model for weight projections:

```mermaid
flowchart LR
    Input["Input with shape [..., *in_shapes]"] --> 
    Tensordot["Tensordot Operation \n(layers.py:55-59)"] --> 
    Output["Output with shape [..., *out_features]"]
    Weight["Weight Parameter \n(in_shapes + out_features)"] --> Tensordot
```

Sources: [dia/layers.py:15-60]()

### Rotary Embeddings

Rotary Position Embeddings (RoPE) encode the absolute position of tokens in the sequence using rotation matrices:

```mermaid
flowchart LR
    Input["Input Embeddings"] --> Split["Split along last dimension"]
    Position["Token Position"] --> ComputeSinusoid["Compute Sinusoidal Values"]
    ComputeSinusoid --> Sin["Sin Values"]
    ComputeSinusoid --> Cos["Cos Values"]
    Split --> FirstHalf["First Half"]
    Split --> SecondHalf["Second Half"]
    FirstHalf --> ApplyRotation1["Rotation via: first*cos - second*sin"]
    SecondHalf --> ApplyRotation2["Rotation via: second*cos + first*sin"]
    Sin --> ApplyRotation1
    Sin --> ApplyRotation2
    Cos --> ApplyRotation1
    Cos --> ApplyRotation2
    ApplyRotation1 --> Concat["Concatenate"]
    ApplyRotation2 --> Concat
    Concat --> Output["Rotary Embedded Output"]
```

Sources: [dia/layers.py:97-137]()

## State Management for Inference

During inference, Dia uses specialized state classes to track the model's state across generation steps.

| State Class | Description | Key Components |
|-------------|-------------|---------------|
| `EncoderInferenceState` | Manages encoder state | Positions, padding mask, attention mask |
| `DecoderInferenceState` | Manages decoder state | Encoder output, positions, attention masks, KV caches |
| `KVCache` | Caches key-value tensors | K and V tensors, position tracking |

Sources: [dia/state.py:42-67](), [dia/state.py:70-108](), [dia/state.py:110-166]()

## Text-to-Speech Generation Process

```mermaid
sequenceDiagram
    participant Text as "Text Input"
    participant Encoder as "Encoder"
    participant Decoder as "Decoder"
    participant Audio as "Audio Output"
    
    Text->>Encoder: Text tokens
    Encoder->>Decoder: Contextual representations
    
    Note over Decoder: Initialize KV caches and state
    
    loop Until end of generation
        Decoder->>Decoder: Self-attention with KV caching
        Decoder->>Decoder: Cross-attention to encoder output
        Decoder->>Decoder: Predict next audio token
        Note over Decoder: Update KV caches
    end
    
    Decoder->>Audio: Audio tokens
```

Sources: [dia/layers.py:527-561](), [dia/state.py:70-108]()

## Integration with the Dia Model

The `DiaModel` class ([dia/layers.py:609-616]()) combines the encoder and decoder components into a complete text-to-speech system:

```mermaid
classDiagram
    class DiaModel {
        +Encoder encoder
        +Decoder decoder
    }
    
    class Encoder {
        +nn.Embedding embedding
        +nn.ModuleList layers
        +RMSNorm norm
        +forward(x_ids, state)
    }
    
    class Decoder {
        +nn.ModuleList embeddings
        +nn.ModuleList layers
        +RMSNorm norm
        +DenseGeneral logits_dense
        +decode_step(tgt_ids, state)
        +forward(tgt_ids, state)
        +precompute_cross_attn_cache(enc_out, enc_positions)
    }
    
    DiaModel *-- Encoder
    DiaModel *-- Decoder
```

Sources: [dia/layers.py:609-616](), [dia/layers.py:332-364](), [dia/layers.py:471-606]()

The transformer architecture in Dia is optimized for text-to-speech generation with careful attention to computational efficiency and output quality. It combines standard transformer components with specialized modifications for audio token generation.

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dia/audio.py](dia/audio.py)
- [dia/model.py](dia/model.py)

</details>



This page details the audio processing capabilities within the Dia text-to-speech system. It covers how Dia handles audio data throughout the generation pipeline, from encoding audio prompts for voice cloning to decoding the final output audio. For information about the transformer architecture that generates the audio tokens, see [Transformer Architecture](#2.2).

## Audio Processing Pipeline

The Dia model uses a sophisticated audio processing pipeline that consists of several key stages:

```mermaid
flowchart LR
    subgraph "Input"
        text["Text Input"]
        audioPrompt["Optional Audio Prompt\n(for voice cloning)"]
    end

    subgraph "Processing"
        textProcessing["Text Processing"]
        modelInference["Model Inference"]
        audioTokenGeneration["Audio Token Generation"]
    end

    subgraph "Audio Processing"
        direction TB
        dacEncoding["DAC Encoding"]
        delayApplication["Delay Pattern Application"]
        delayReversal["Delay Pattern Reversal"]
        dacDecoding["DAC Decoding"]
    end

    subgraph "Output"
        finalAudio["Final Audio Output"]
    end

    text --> textProcessing
    audioPrompt --> dacEncoding
    dacEncoding --> delayApplication
    textProcessing --> modelInference
    delayApplication --> modelInference
    modelInference --> audioTokenGeneration
    audioTokenGeneration --> delayReversal
    delayReversal --> dacDecoding
    dacDecoding --> finalAudio

    classDef default fill:white,stroke:black;
```

Sources: [dia/model.py:204-244](), [dia/model.py:304-332](), [dia/audio.py:166-185]()

## Descript Audio Codec (DAC)

Dia uses the Descript Audio Codec (DAC) for encoding and decoding audio data. DAC is a neural audio codec that can efficiently compress audio into discrete tokens and reconstruct high-quality audio from those tokens.

```mermaid
flowchart LR
    subgraph "DAC Model Usage in Dia"
        direction TB
        audioWaveform["Audio Waveform"]
        audioTokens["Audio Tokens"]
        dacEncode["dac.encode()"]
        dacDecode["dac.decode()"]
        diamodel["Dia Model"]
    end

    audioWaveform -->|"Input for voice cloning"| dacEncode
    dacEncode --> audioTokens
    audioTokens -->|"Conditioning input"| diamodel
    diamodel -->|"Generated tokens"| dacDecode
    dacDecode --> audioWaveform

    classDef default fill:white,stroke:black;
```

The DAC model is loaded during Dia initialization and provides two primary functions:

1. **Encoding**: Converting audio waveforms to discrete tokens (used for processing audio prompts)
2. **Decoding**: Converting generated audio tokens back to waveforms (used for producing final output)

Sources: [dia/model.py:172-178](), [dia/model.py:334-341](), [dia/audio.py:166-185]()

## Audio Delay Pattern Processing

A key component of Dia's audio processing is the delay pattern system, which manages token dependencies across multiple audio channels in a structured way.

### Purpose of Delay Patterns

The delay pattern system serves to:

1. Handle multi-channel audio dependencies during generation
2. Create an ordered prediction sequence for audio tokens
3. Ensure proper alignment between channels during generation and reconstruction

### How Delay Patterns Work

```mermaid
flowchart TD
    subgraph "Delay Pattern Processing"
        direction TB
        rawTokens["Raw Audio Tokens [B,T,C]"]
        delayedTokens["Delayed Tokens"]
        processedTokens["Generated/Processed Tokens"]
        revertedTokens["Reverted Tokens"]
        
        buildDelayIndices["build_delay_indices()"]
        applyDelay["apply_audio_delay()"]
        buildRevertIndices["build_revert_indices()"]
        revertDelay["revert_audio_delay()"]
    end

    rawTokens --> buildDelayIndices
    buildDelayIndices -->|"index mapping"| applyDelay
    rawTokens --> applyDelay
    applyDelay --> delayedTokens
    delayedTokens -->|"Used for generation"| processedTokens
    
    processedTokens --> buildRevertIndices
    buildRevertIndices -->|"revert mapping"| revertDelay
    processedTokens --> revertDelay
    revertDelay --> revertedTokens
    
    classDef default fill:white,stroke:black;
```

The delay pattern is defined in the model's configuration as a list of integers specifying the delay for each audio channel. The system:

1. **Applies delays** before audio token generation by shifting tokens forward in time according to the delay pattern
2. **Reverts delays** after generation to reconstruct the proper temporal alignment

Sources: [dia/audio.py:6-41](), [dia/audio.py:44-85](), [dia/audio.py:88-123](), [dia/audio.py:125-163]()

## Audio Token Generation Process

The audio token generation process involves several steps:

1. **Preparing Audio Prompts**: For voice cloning scenarios, audio prompts are converted to tokens
2. **Token Generation**: The model generates audio tokens in an autoregressive manner
3. **Applying/Reverting Delay Patterns**: Tokens are processed through delay pattern application and reversal
4. **Decoding**: The final tokens are decoded into audio waveforms

### Audio Prompt Preparation

When voice cloning is requested, the audio prompt is:

1. Loaded from a file or provided as tensor
2. Encoded using the DAC model
3. Prepared with special tokens (BOS, padding)
4. Processed with the delay pattern

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dia as "Dia System"
    participant DAC as "Descript Audio Codec (DAC)"
    participant Audio as "Audio Processing"
    
    User->>Dia: Provide audio_prompt
    alt audio_prompt is string (file path)
        Dia->>Dia: load_audio(audio_prompt)
        Dia->>DAC: preprocess audio
        Dia->>DAC: encode audio
    end
    Dia->>Audio: _prepare_audio_prompt()
    Audio->>Audio: Add BOS token
    Audio->>Audio: build_delay_indices()
    Audio->>Audio: apply_audio_delay()
    Audio-->>Dia: Return prepared tokens
```

Sources: [dia/model.py:204-244](), [dia/model.py:334-341]()

### Audio Output Generation

After tokens are generated, they need to be processed to create the final audio:

1. **Reverting Delay Pattern**: The delay pattern is reversed to reconstruct proper temporal alignment
2. **Filtering Invalid Tokens**: Tokens outside the valid range are replaced
3. **Decoding with DAC**: The tokens are converted back to audio waveforms

```mermaid
flowchart TD
    subgraph "Audio Output Generation"
        direction TB
        generatedCodes["Generated Audio Codes"]
        revertPrecomp["build_revert_indices()"]
        revertDelay["revert_audio_delay()"]
        filterInvalid["Filter Invalid Tokens"]
        decodeAudio["decode() with DAC"]
        finalAudio["Final Audio Output"]
    end
    
    generatedCodes --> revertPrecomp
    revertPrecomp -->|"revert indices"| revertDelay
    generatedCodes --> revertDelay
    revertDelay --> filterInvalid
    filterInvalid --> decodeAudio
    decodeAudio --> finalAudio
    
    classDef default fill:white,stroke:black;
```

Sources: [dia/model.py:304-332](), [dia/audio.py:166-185]()

## Implementation Details

### Audio File Handling

Dia provides utility methods for loading and saving audio:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `load_audio()` | Loads and encodes audio files | Resamples to 44.1kHz, preprocesses with DAC, encodes to tokens |
| `save_audio()` | Saves generated audio | Writes audio data to file using soundfile |

Sources: [dia/model.py:334-346]()

### Constants and Configuration

Several audio-related constants and configuration values are used:

| Constant/Config | Purpose |
|-----------------|---------|
| `DEFAULT_SAMPLE_RATE` | Sample rate used for audio (44.1kHz) |
| `audio_bos_value` | Beginning-of-sequence token value for audio |
| `audio_eos_value` | End-of-sequence token value for audio |
| `audio_pad_value` | Padding token value for audio |
| `delay_pattern` | List of integers specifying delay for each audio channel |

Sources: [dia/model.py:16](), [dia/model.py:206-209]()

### Audio Delay Processing Functions

The core audio delay processing functions are:

1. `build_delay_indices()`: Precomputes indices for delay application
2. `apply_audio_delay()`: Applies delay pattern to audio tokens
3. `build_revert_indices()`: Precomputes indices for delay reversal
4. `revert_audio_delay()`: Reverts delay pattern from audio tokens
5. `decode()`: Decodes audio tokens to waveform using DAC

Sources: [dia/audio.py:6-41](), [dia/audio.py:44-85](), [dia/audio.py:88-123](), [dia/audio.py:125-163](), [dia/audio.py:166-185]()

## Integration with Model Generation

The audio processing components are tightly integrated with the model's generation process. During generation:

1. The model prepares text and optional audio prompts
2. The transformer model generates audio tokens
3. Audio processing functions handle delay patterns and DAC encoding/decoding
4. The final audio is produced and returned

This integration allows Dia to effectively clone voices when an audio prompt is provided, making the model's output mimic the characteristics of the input voice.

Sources: [dia/model.py:348-447]()

---

# Page: Using Dia

# Using Dia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/simple.py](example/simple.py)

</details>



This document provides a comprehensive overview of how to use the Dia text-to-speech system for generating dialogue from text. It covers the various interfaces available, input formatting guidelines, and basic usage patterns. For more detailed information about specific interfaces, please refer to the following pages:

- [Python API](#3.1)
- [Voice Cloning](#3.2)
- [Command Line Interface](#3.3)
- [Gradio Web Interface](#3.4)

## Available Interfaces

Dia offers multiple ways to interact with the system, each designed for different use cases and user preferences.

```mermaid
graph TD
    User["User"]
    
    subgraph "Interface Options"
        PythonAPI["Python API\ndia.model.Dia"]
        CLI["Command Line Interface\ncli.py"]
        GradioUI["Gradio Web Interface\napp.py"]
    end
    
    subgraph "Core Functionality"
        ModelLoading["Model Loading\nDia.from_pretrained()"]
        TextGeneration["Text Generation\nDia.generate()"]
        AudioSaving["Audio Saving\nDia.save_audio()"]
    end
    
    User --> PythonAPI
    User --> CLI
    User --> GradioUI
    
    PythonAPI --> ModelLoading
    CLI --> ModelLoading
    GradioUI --> ModelLoading
    
    ModelLoading --> TextGeneration
    TextGeneration --> AudioSaving
    
    AudioSaving --> Output["Generated MP3 Audio"]
```

Sources: [README.md:69-86](), [example/simple.py:1-10]()

## Input Format

### Speaker Tags

Dia recognizes speaker tags in the input text to differentiate between speakers in a dialogue:

- `[S1]` - Indicates the first speaker
- `[S2]` - Indicates the second speaker

Example: `[S1] Hello there! [S2] Hi, how are you today?`

### Non-verbal Communications

The model can generate various non-verbal sounds when they are included in parentheses within the text:

```
[S1] That's really funny! (laughs)
[S2] Just a moment. (clears throat) Let me explain.
```

The following non-verbal cues are supported:

| Category | Supported Cues |
|----------|----------------|
| Vocal reactions | laughs, chuckle, sighs, gasps, groans, screams |
| Respiratory | coughs, sneezes, inhales, exhales, sniffs |
| Sound effects | claps, beep, applause, burps |
| Musical | singing, sings, humming, whistles |
| Other | clears throat, mumbles |

Sources: [README.md:60-66]()

## Basic Usage

### Using the Python API

The most direct way to use Dia is through its Python API:

1. **Install the package**:
   ```bash
   pip install git+https://github.com/nari-labs/dia.git
   ```

2. **Load and use the model**:
   ```python
   from dia.model import Dia
   
   # Load the model
   model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")
   
   # Prepare text input with speaker tags
   text = "[S1] Dia is an open weights text to dialogue model. [S2] You get full control over scripts and voices."
   
   # Generate audio
   output = model.generate(text, use_torch_compile=True, verbose=True)
   
   # Save the output to an MP3 file
   model.save_audio("output.mp3", output)
   ```

Sources: [README.md:72-84](), [example/simple.py:1-10]()

### Using the Gradio Interface

For a user-friendly graphical interface:

1. **Clone and set up the repository**:
   ```bash
   git clone https://github.com/nari-labs/dia.git
   cd dia
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

2. **Run the Gradio application**:
   ```bash
   python app.py
   ```

3. The web interface will open in your browser, allowing you to input text and generate audio interactively.

Sources: [README.md:37-55]()

## Generation Process

The following diagram illustrates the data flow from input text to output audio:

```mermaid
flowchart LR
    subgraph "Input"
        text["Text Input\nWith [S1]/[S2] Tags"]
        audioPrompt["Optional Audio Prompt\nFor Voice Cloning"]
    end
    
    subgraph "Dia.generate() Process"
        textProcessing["Text Processing\nTokenization"]
        modelEncoding["Encoder Processing\nEncoderInferenceState"]
        modelDecoding["Decoder Processing\nDecoderInferenceState"]
        audioProcessing["DAC Audio Decoding"]
    end
    
    subgraph "Output"
        audioOutput["Audio Waveform"]
        saveFunc["Dia.save_audio()\nWrites MP3 File"]
    end
    
    text --> textProcessing
    audioPrompt --> modelDecoding
    
    textProcessing --> modelEncoding
    modelEncoding --> modelDecoding
    modelDecoding --> audioProcessing
    audioProcessing --> audioOutput
    audioOutput --> saveFunc
```

Sources: [README.md:16-20](), [example/simple.py:1-10]()

## Voice Cloning

Dia supports voice cloning by conditioning the output on an audio prompt. This allows the model to mimic the voice characteristics of the provided audio sample.

For detailed voice cloning instructions, see the [Voice Cloning](#3.2) page.

Basic voice cloning workflow:
1. Obtain an audio sample of the voice you want to clone
2. Provide both the audio sample and its transcript to the model
3. Add your script (the text you want converted to speech)
4. The model will generate audio in a voice similar to the provided sample

Sources: [README.md:66-68]()

## Performance Considerations

Dia's performance varies depending on hardware and precision settings:

| Precision | Real-time factor with compile | Real-time factor without compile | VRAM Usage |
|:---------:|:-----------------------------:|:--------------------------------:|:----------:|
| `bfloat16` | 2.1x | 1.5x | ~10GB |
| `float16` | 2.2x | 1.3x | ~10GB |
| `float32` | 1.0x | 0.9x | ~13GB |

*Note*: A real-time factor of 2.0x means the model generates audio twice as fast as the duration of the audio itself.

Currently, Dia has been tested primarily on GPUs (requires PyTorch 2.0+ and CUDA 12.6). The initial run will take longer as the Descript Audio Codec needs to be downloaded.

Sources: [README.md:88-101]()

## Usage Workflow

The following sequence diagram illustrates the typical workflow when using Dia:

```mermaid
sequenceDiagram
    actor User
    participant Interface as "Interface (Python/CLI/Gradio)"
    participant DiaModel as "dia.model.Dia"
    participant DAC as "Descript Audio Codec"
    
    User->>Interface: Provide text with speaker tags
    opt Voice Cloning
        User->>Interface: Provide audio prompt
    end
    
    Interface->>DiaModel: Dia.from_pretrained()
    Note over DiaModel: Loads model weights and DAC
    
    Interface->>DiaModel: Dia.generate(text)
    
    DiaModel->>DiaModel: Process text and tokenize
    
    loop Until generation complete
        DiaModel->>DiaModel: Run encoder/decoder inference
    end
    
    DiaModel->>DAC: Decode audio tokens
    DAC->>DiaModel: Return waveform
    
    DiaModel->>Interface: Return audio data
    Interface->>User: Present audio output
    
    opt Save to file
        Interface->>DiaModel: Dia.save_audio()
        DiaModel->>User: Save MP3 file
    end
```

Sources: [README.md:69-86](), [example/simple.py:1-10]()

## Common Parameters

When using the `generate()` method, you can customize generation with these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `audio_prompt` | Audio file for voice cloning | None |
| `audio_prompt_text` | Transcript of audio prompt | None |
| `use_torch_compile` | Whether to use torch.compile for faster inference | False |
| `temperature` | Controls randomness of generation | 1.0 |
| `top_p` | Controls diversity of generation | 0.9 |
| `seed` | Random seed for reproducibility | None |
| `verbose` | Whether to print progress information | False |

Note that the model does not maintain a persistent voice by default. To achieve consistent voices across multiple generations, either provide an audio prompt or set a fixed seed value.

Sources: [README.md:57-59](), [example/simple.py:8]()

## Limitations and Ethical Considerations

Dia is intended for research and educational use only. The following uses are strictly prohibited:

- Identity misuse (producing audio resembling real individuals without permission)
- Creating deceptive content (fake news, misinformation)
- Any illegal or malicious activities

The model currently supports only English generation.

Sources: [README.md:110-117]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dia/model.py](dia/model.py)
- [example/simple.py](example/simple.py)

</details>



This page documents how to use Dia as a Python library in your own applications. The Python API provides programmatic access to Dia's text-to-speech capabilities, allowing you to integrate dialogue generation into your own applications or workflows. For other ways to use Dia, see the [Command Line Interface](#3.3) or the [Gradio Web Interface](#3.4).

## Overview

Dia's Python API centers around the `Dia` class, which handles model loading, text processing, and audio generation. The API provides a simple interface for generating realistic dialogue audio from text transcripts, with optional voice cloning capabilities.

```mermaid
graph TD
    subgraph "Dia Python API Structure"
        DiaClass["Dia class"]
        fromPretrained["from_pretrained()"]
        fromLocal["from_local()"]
        generate["generate()"]
        loadAudio["load_audio()"]
        saveAudio["save_audio()"]
        
        DiaClass --> fromPretrained
        DiaClass --> fromLocal
        DiaClass --> generate
        DiaClass --> loadAudio
        DiaClass --> saveAudio
    end
    
    subgraph "External Components"
        HF["Hugging Face Hub"]
        DAC["Descript Audio Codec"]
        LocalFS["Local Filesystem"]
    end
    
    fromPretrained --> HF
    fromLocal --> LocalFS
    generate --> DAC
    loadAudio --> LocalFS
    saveAudio --> LocalFS
```

Sources: [dia/model.py:79-448]()

## Installation

To use the Dia Python API, you need to install the package. The simplest way is to install directly from GitHub:

```bash
pip install git+https://github.com/nari-labs/dia.git
```

Alternatively, you can clone the repository and install it in development mode:

```bash
git clone https://github.com/nari-labs/dia.git
cd dia
pip install -e .
```

Sources: [README.md:32-35]()

## Loading a Model

The Dia API provides two ways to load a model: from Hugging Face Hub or from local files.

### Loading from Hugging Face Hub

This is the recommended way to get started, as it automatically downloads the required model files:

```python
from dia.model import Dia

# Load the model with float16 precision
model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")
```

### Loading from Local Files

If you have downloaded the model files locally:

```python
from dia.model import Dia

# Load from local files
model = Dia.from_local(
    config_path="path/to/config.json",
    checkpoint_path="path/to/dia-v0_1.pth",
    compute_dtype="float16"
)
```

### Configuration Options

The model loading methods accept several parameters to customize the model configuration:

| Parameter | Type | Description |
|-----------|------|-------------|
| `compute_dtype` | str | Compute precision: "float32", "float16", or "bfloat16" |
| `device` | torch.device | Device to place the model on (defaults to best available) |

Sources: [dia/model.py:104-170](), [example/simple.py:1-4]()

## Generating Audio

The core functionality of Dia is generating audio from text. This is done using the `generate()` method:

```python
text = "[S1] Dia is an open weights text to dialogue model. [S2] You get full control over scripts and voices. [S1] Wow. Amazing. (laughs) [S2] Try it now on Git hub or Hugging Face."

output = model.generate(text, use_torch_compile=True, verbose=True)
model.save_audio("dialogue.mp3", output)
```

### Text Formatting

The text input should be formatted with speaker tags and optional non-verbal cues:

- Use `[S1]` and `[S2]` to denote different speakers
- Use parentheses to indicate non-verbal cues like `(laughs)`, `(coughs)`, etc.

### Generation Parameters

The `generate()` method accepts several parameters to control the generation process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | (required) | The text transcript to generate audio from |
| `max_tokens` | int | None | Maximum number of tokens to generate (defaults to config setting) |
| `cfg_scale` | float | 3.0 | Classifier-free guidance scale (higher = more adherence to text) |
| `temperature` | float | 1.3 | Temperature for sampling (higher = more randomness) |
| `top_p` | float | 0.95 | Nucleus sampling parameter (lower = more deterministic) |
| `use_torch_compile` | bool | False | Whether to use torch.compile for faster inference |
| `cfg_filter_top_k` | int | 35 | Top-k filtering for classifier-free guidance |
| `audio_prompt` | str\|Tensor | None | Audio file path or tensor for voice cloning |
| `verbose` | bool | False | Whether to print verbose output during generation |

```mermaid
sequenceDiagram
    participant Client as "Your Application"
    participant Dia as "Dia Model"
    participant Encoder as "Text Encoder"
    participant Decoder as "Audio Decoder"
    participant DAC as "Descript Audio Codec"
    
    Client->>Dia: from_pretrained("nari-labs/Dia-1.6B")
    Dia->>Dia: _load_dac_model()
    
    Client->>Dia: generate(text, ...)
    
    Dia->>Dia: _prepare_text_input(text)
    Dia->>Dia: _prepare_audio_prompt(audio_prompt)
    
    Dia->>Encoder: Model.encoder(input)
    Encoder->>Dia: encoder_out
    
    Dia->>Decoder: precompute_cross_attn_cache()
    
    loop Until EOS or max_tokens
        Dia->>Decoder: decode_step()
        Decoder->>Dia: logits
        Dia->>Dia: _sample_next_token()
        Dia->>Dia: Update output tokens
    end
    
    Dia->>Dia: _generate_output(tokens)
    Dia->>DAC: decode(codebook)
    DAC->>Dia: audio
    
    Dia->>Client: Return audio as numpy array
    
    Client->>Dia: save_audio("output.mp3", audio)
```

Sources: [dia/model.py:348-447](), [example/simple.py:6-10]()

## Voice Cloning

The Dia model supports voice cloning by conditioning the output on an audio prompt. To use voice cloning, provide an audio file path or preprocessed audio tensor to the `generate()` method:

```python
# Clone voice from an audio file
output = model.generate(
    text="[S1] This is spoken in the style of the provided audio.",
    audio_prompt="path/to/reference_audio.mp3",
    use_torch_compile=True
)
```

For more advanced voice cloning examples, refer to the [Voice Cloning](#3.2) documentation.

Sources: [dia/model.py:205-244]()

## Audio Handling

### Loading Audio Files

To load audio files for voice cloning:

```python
# Load and preprocess an audio file
audio_tensor = model.load_audio("path/to/reference_audio.mp3")

# Use the preprocessed audio for generation
output = model.generate(text, audio_prompt=audio_tensor)
```

The `load_audio()` method handles resampling the audio to 44.1kHz and encoding it with the Descript Audio Codec (DAC).

### Saving Generated Audio

To save the generated audio to a file:

```python
model.save_audio("output.mp3", output)
```

Sources: [dia/model.py:334-346]()

## Performance Considerations

### Hardware Requirements

Dia has been primarily tested on NVIDIA GPUs with CUDA 12.6 and PyTorch 2.0+. The model requires approximately 10GB of VRAM when using `float16` or `bfloat16` precision, and about 13GB when using `float32`.

### Inference Speed

The real-time factor varies depending on the hardware and precision settings:

| Precision | RTF with torch.compile | RTF without torch.compile | VRAM Usage |
|-----------|------------------------|---------------------------|------------|
| bfloat16  | 2.1x                   | 1.5x                      | ~10GB      |
| float16   | 2.2x                   | 1.3x                      | ~10GB      |
| float32   | 1.0x                   | 0.9x                      | ~13GB      |

To maximize performance:

1. Use `float16` or `bfloat16` precision when loading the model
2. Set `use_torch_compile=True` when calling `generate()`
3. Run on a capable GPU

Sources: [README.md:88-103]()

## Complete Example

Here's a complete example showing how to use the Dia Python API:

```python
from dia.model import Dia

# Load the model
model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")

# Create dialogue text with speaker tags and non-verbal cues
text = """
[S1] Have you tried the new Dia text-to-speech model?
[S2] Not yet, what makes it special?
[S1] It can generate natural dialogue with multiple speakers, and even handle non-verbal sounds like (laughs) and (coughs).
[S2] That sounds impressive! Can it also clone voices?
[S1] Yes! You can provide an audio sample and it will mimic that speaking style.
"""

# Generate audio
output = model.generate(
    text=text,
    temperature=1.2,
    top_p=0.95,
    use_torch_compile=True,
    verbose=True
)

# Save to file
model.save_audio("dialogue_example.mp3", output)
```

Sources: [example/simple.py:1-10]()

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dia/model.py](dia/model.py)
- [example/voice_clone.py](example/voice_clone.py)

</details>



This page documents Dia's voice cloning capabilities, which allow you to generate speech that mimics the vocal characteristics of a reference audio sample. With voice cloning, you can produce natural-sounding speech in different voices while maintaining full control over the script content.

For information about using Dia without voice cloning, see [Python API](#3.1).

## Overview of Voice Cloning

Voice cloning in Dia works by conditioning the text-to-speech generation process on an audio prompt. The system analyzes the vocal characteristics from the provided audio sample and applies those characteristics when generating new speech for your text input.

Key features:
- Clone voices from audio samples as short as a few seconds
- Generate dialogue with multiple speakers, preserving unique voice characteristics
- Control both the script content and voice style independently

Sources: [example/voice_clone.py:1-24](), [dia/model.py:348-447]()

## How Voice Cloning Works

Dia's voice cloning functionality uses a conditioning mechanism where the audio prompt is processed and used to initialize the generation process.

### Voice Cloning Process

```mermaid
flowchart TD
    subgraph "Input"
        audioPrompt["Audio Prompt (.mp3)"]
        transcript["Transcript of Audio Prompt"]
        newText["New Text to Generate"]
    end
    
    subgraph "Processing"
        loadAudio["load_audio()"]
        dacEncode["DAC Encoder"]
        prepareAudio["_prepare_audio_prompt()"]
        prepareGen["_prepare_generation()"]
        generate["generate()"]
    end
    
    subgraph "Output Generation"
        decoderInference["Decoder Inference"]
        audioGen["Audio Token Generation"]
        dacDecode["DAC Decoder"]
    end
    
    audioPrompt --> loadAudio
    loadAudio --> dacEncode
    dacEncode --> prepareAudio
    
    transcript --> prepareGen
    newText --> prepareGen
    prepareAudio --> prepareGen
    
    prepareGen --> decoderInference
    decoderInference --> audioGen
    audioGen --> dacDecode
    
    dacDecode --> finalAudio["Final Audio Output (.mp3)"]
```

The process involves:

1. **Audio Prompt Processing**: The input audio is loaded and encoded using the Descript Audio Codec (DAC)
2. **Prefill Preparation**: The encoded audio tokens are used to "prefill" the decoder's state
3. **Conditioned Generation**: The model generates new audio tokens conditioned on both the text input and the voice characteristics captured in the prefill tokens

Sources: [dia/model.py:334-341](), [dia/model.py:205-244](), [dia/model.py:246-274]()

### Code Entity Relationships

```mermaid
classDiagram
    class Dia {
        generate(text, audio_prompt, ...)
        load_audio(audio_path)
        _prepare_audio_prompt(audio_prompt)
        _prepare_generation(text, audio_prompt, verbose)
        _decoder_step(...)
        _generate_output(generated_codes)
    }
    
    class EncoderInferenceState {
        new(config, enc_input_cond)
    }
    
    class DecoderInferenceState {
        new(config, enc_state, encoder_out, dec_cross_attn_cache, compute_dtype)
        prepare_step(dec_step)
    }
    
    class DecoderOutput {
        new(config, device)
        prefill(prefill, prefill_step)
        get_tokens_at(dec_step)
        update_one(pred_C, dec_step, is_bos)
    }
    
    class DACModel {
        preprocess(audio, sample_rate)
        encode(audio_data)
        decode(codebook)
    }
    
    Dia --> EncoderInferenceState : creates
    Dia --> DecoderInferenceState : creates
    Dia --> DecoderOutput : creates
    Dia --> DACModel : uses
    
    DecoderOutput --> DecoderInferenceState : provides tokens to
```

Sources: [dia/model.py:79-103](), [dia/model.py:246-274](), [dia/model.py:334-341]()

## Using Voice Cloning

### Prerequisites

To use voice cloning effectively, you need:

1. An audio file containing the voice you want to clone
2. A text transcript that closely matches the audio content
3. The text you want to generate with the cloned voice

### Basic Usage

Here's a step-by-step guide to clone a voice:

1. **Load the Dia model**:
   ```python
   from dia.model import Dia
   
   model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")
   ```

2. **Prepare your audio and transcripts**:
   ```python
   # Transcript of your reference audio
   clone_from_text = "[S1] This is the voice I want to clone. [S2] And this is another speaker."
   
   # Path to audio file containing the voices
   clone_from_audio = "reference_audio.mp3"
   
   # New text to generate with the cloned voices
   text_to_generate = "[S1] Here is new text with the first voice. [S2] And new text with the second voice."
   ```

3. **Generate speech with the cloned voice**:
   ```python
   output = model.generate(
       clone_from_text + text_to_generate, 
       audio_prompt=clone_from_audio,
       temperature=1.3,
       top_p=0.95,
       cfg_scale=3.0
   )
   
   # Save the output
   model.save_audio("cloned_output.mp3", output)
   ```

Sources: [example/voice_clone.py:1-24](), [dia/model.py:348-447]()

### Key Parameters

The `generate()` method accepts several parameters that affect voice cloning:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str | - | The input text to generate speech for (should include the transcript + new text) |
| `audio_prompt` | str \| torch.Tensor | None | Path to an audio file or preprocessed audio tensor to clone the voice from |
| `cfg_scale` | float | 3.0 | Classifier-free guidance scale; controls how closely to follow the prompt |
| `temperature` | float | 1.3 | Controls randomness in generation; higher values = more variation |
| `top_p` | float | 0.95 | Controls diversity via nucleus sampling |
| `cfg_filter_top_k` | int | 35 | Number of highest probability tokens to keep for guidance |
| `use_torch_compile` | bool | False | Whether to use torch.compile for faster generation |
| `verbose` | bool | False | Whether to print generation progress |

Sources: [dia/model.py:348-375]()

## Advanced Voice Cloning Workflow

```mermaid
sequenceDiagram
    participant User
    participant Model as "Dia Model"
    participant DAC as "DAC (Audio Codec)"
    participant Decoder as "Decoder"
    
    User->>Model: Provide reference audio
    User->>Model: Provide transcript
    User->>Model: Provide new text
    
    Model->>DAC: Load and process reference audio
    DAC->>Model: Return encoded audio tokens
    
    Model->>Model: _prepare_text_input()
    Model->>Model: _prepare_audio_prompt()
    Model->>Model: _prepare_generation()
    
    Model->>Decoder: Initialize with audio prompt tokens
    
    loop For each generation step
        Decoder->>Decoder: _decoder_step()
        Decoder->>Decoder: Sample next token
    end
    
    Model->>DAC: Decode generated tokens
    DAC->>Model: Return audio waveform
    
    Model->>User: Return generated audio
```

Sources: [dia/model.py:246-274](), [dia/model.py:348-447]()

## Speaker Handling in Voice Cloning

Dia recognizes speaker tags (`[S1]`, `[S2]`) in the input text, allowing you to clone different voices for different speakers:

```mermaid
flowchart LR
    subgraph "Input Processing"
        direction TB
        input["Input:\n[S1] Text for speaker 1\n[S2] Text for speaker 2"]
        process["Text Processing"]
        input --> process
        process --> tokens["Tokenized with Speaker Identifiers\n\x01 Text for speaker 1\n\x02 Text for speaker 2"]
    end
    
    subgraph "Audio Prompt"
        direction TB
        promptAudio["Audio with multiple speakers"]
        promptProcessing["Audio Processing"]
        promptAudio --> promptProcessing
        promptProcessing --> speakerTokens["Speaker Voice Encodings"]
    end
    
    tokens --> generation["Generation Process"]
    speakerTokens --> generation
    
    generation --> output["Generated Audio\nwith Cloned Voices\nfor Each Speaker"]
```

The system maintains the distinct voice characteristics for each speaker tag, allowing you to generate dialogues with multiple speakers while preserving their unique vocal qualities.

Sources: [dia/model.py:180-203](), [example/voice_clone.py:7-17]()

## Tips for Effective Voice Cloning

For best results with voice cloning:

1. **Match transcript to audio**: Ensure your transcript accurately matches the audio content
2. **Audio quality matters**: Use clear, high-quality audio samples without background noise
3. **Sufficient context**: Provide enough sample audio (a few sentences) for better voice capture
4. **Speaker consistency**: Maintain consistent speaker tags between the reference and new text
5. **Parameter tuning**: Adjust `cfg_scale` and `temperature` to balance fidelity to the original voice versus quality
6. **Audio format**: The system expects 44.1kHz audio (will automatically resample if needed)

Sources: [dia/model.py:334-341](), [example/voice_clone.py:6-14]()

## Example Walkthrough

Let's examine a complete example of voice cloning:

```python
from dia.model import Dia

# 1. Load the model
model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")

# 2. Define the transcript of the reference audio
clone_from_text = "[S1] Dia is an open weights text to dialogue model. [S2] You get full control over scripts and voices. [S1] Wow. Amazing. (laughs) [S2] Try it now on Git hub or Hugging Face."

# 3. Specify the path to the reference audio file
clone_from_audio = "reference.mp3"

# 4. Define new text to generate with the cloned voices
text_to_generate = "[S1] Hello, how are you? [S2] I'm good, thank you. [S1] What's your name? [S2] My name is Dia."

# 5. Generate the output with cloned voices
output = model.generate(
    clone_from_text + text_to_generate, 
    audio_prompt=clone_from_audio,
    temperature=1.3,
    cfg_scale=3.0,
    verbose=True
)

# 6. Save the output audio
model.save_audio("cloned_output.mp3", output)
```

This example:
1. Loads the pretrained Dia model
2. Sets up text that matches the reference audio
3. Defines new text to generate
4. Combines them and performs generation with the reference audio
5. Saves the resulting audio with cloned voices

Sources: [example/voice_clone.py:1-24]()

## Implementation Details

Behind the scenes, the voice cloning process involves several key steps:

1. **Audio loading**: The reference audio is loaded and preprocessed using the `load_audio()` method [dia/model.py:334-341]()
2. **Audio tokenization**: The DAC encoder converts the audio into discrete tokens
3. **Prefill setup**: These tokens are used to initialize the decoder state via `_prepare_audio_prompt()` [dia/model.py:205-244]()
4. **Context preparation**: Both the reference transcript and new text are prepared via `_prepare_text_input()` [dia/model.py:180-203]()
5. **Conditioned generation**: The decoder generates new audio tokens while maintaining voice characteristics
6. **Audio decoding**: The generated tokens are converted back to audio via the DAC decoder

The system uses classifier-free guidance (controlled by `cfg_scale`) to balance following the text instructions versus maintaining voice characteristics from the prompt.

Sources: [dia/model.py:246-274](), [dia/model.py:348-447]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.py](cli.py)

</details>



This document describes the command-line interface (CLI) for the Dia text-to-speech system, which allows users to generate speech audio from text input through a terminal. For information about using Dia through its Python API, see [Python API](#3.1), or for the web interface, see [Gradio Web Interface](#3.4).

## Overview

The Dia CLI provides a straightforward way to access the full capabilities of the Dia model from the command line. It supports both basic text-to-speech generation and more advanced features like voice cloning through audio prompts.

```mermaid
graph TD
    subgraph "Command Line Interface"
        cli["cli.py main()"]
        parser["ArgumentParser"]
        generator["Audio Generation"]
        
        cli -->|"1. Define" | parser
        parser -->|"2. Parse args"| cli
        cli -->|"3. Load model"| generator
        generator -->|"4. Generate audio"| output["Output File (.wav)"]
    end
    
    subgraph "Dia Core"
        model["Dia Model"]
    end
    
    generator -->|"Uses"| model
```

Sources: [cli.py:25-141]()

## Basic Usage

The CLI requires at minimum a text input and an output file path:

```
python cli.py "Hello, this is a test." --output output.wav
```

This will generate speech audio using the default Dia model and parameters, saving the result to the specified output file.

Sources: [cli.py:25-29]()

## Command Structure

The CLI organizes its arguments into logical groups for clarity and ease of use:

```mermaid
flowchart TD
    subgraph "Main Arguments"
        text["text: Input text for generation"]
        output["--output: Path to save audio"]
    end
    
    subgraph "Model Loading Options"
        repo["--repo-id: Hugging Face repo ID"]
        local["--local-paths: Use local files"]
        config["--config: Local config path"]
        checkpoint["--checkpoint: Local checkpoint path"]
    end
    
    subgraph "Voice Cloning"
        prompt["--audio-prompt: Path to audio file"]
    end
    
    subgraph "Generation Parameters"
        maxTokens["--max-tokens: Max audio tokens"]
        cfgScale["--cfg-scale: Guidance scale"]
        temp["--temperature: Sampling temperature"]
        topP["--top-p: Nucleus sampling probability"]
    end
    
    subgraph "Infrastructure"
        seed["--seed: Random seed"]
        device["--device: Computing device"]
    end
    
    CLI["cli.py"] --> Main Arguments
    CLI --> Model Loading Options
    CLI --> Voice Cloning
    CLI --> Generation Parameters
    CLI --> Infrastructure
```

Sources: [cli.py:26-75]()

## Command Reference

### Required Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `text` | Input text for speech generation | `"[S1] Hello, how are you? [S2] I'm doing well!"` |
| `--output` | Path to save the generated audio file | `--output output_file.wav` |

Sources: [cli.py:28-31]()

### Model Loading Options

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--repo-id` | Hugging Face repository ID | `nari-labs/Dia-1.6B` | `--repo-id nari-labs/Dia-1.6B` |
| `--local-paths` | Load from local files (flag) | `False` | `--local-paths` |
| `--config` | Path to local config.json file | None (required with `--local-paths`) | `--config path/to/config.json` |
| `--checkpoint` | Path to local model checkpoint file | None (required with `--local-paths`) | `--checkpoint path/to/model.pth` |

Sources: [cli.py:33-48]()

### Voice Cloning

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--audio-prompt` | Path to an audio file for voice cloning | None | `--audio-prompt sample.wav` |

Sources: [cli.py:50-51]()

### Generation Parameters

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--max-tokens` | Maximum number of audio tokens to generate | From config | `--max-tokens 500` |
| `--cfg-scale` | Classifier-Free Guidance scale (higher values adhere more to input text) | 3.0 | `--cfg-scale 5.0` |
| `--temperature` | Sampling temperature (higher values increase randomness) | 1.3 | `--temperature 0.9` |
| `--top-p` | Nucleus sampling probability (limits token selection to most likely) | 0.95 | `--top-p 0.8` |

Sources: [cli.py:53-66]()

### Infrastructure

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--seed` | Random seed for reproducible generation | None | `--seed 42` |
| `--device` | Computing device to run inference on | `cuda` if available, otherwise `cpu` | `--device cpu` |

Sources: [cli.py:68-75]()

## Generation Process

The CLI follows a sequential process to convert text input into audio output:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli.py"
    participant Parser as "ArgumentParser"
    participant Model as "Dia Model"
    participant FS as "File System"
    
    User->>CLI: Run with arguments
    CLI->>Parser: Create and configure parser
    Parser->>CLI: Return parsed arguments
    
    alt Using seed
        CLI->>CLI: set_seed(args.seed)
    end
    
    alt Using local paths
        CLI->>Model: Dia.from_local(config, checkpoint)
    else Using Hugging Face
        CLI->>Model: Dia.from_pretrained(repo_id)
    end
    
    CLI->>Model: generate(text, audio_prompt, parameters)
    Model->>CLI: Return output_audio
    
    CLI->>FS: Save audio to output path
    CLI->>User: Confirmation message
```

Sources: [cli.py:90-140]()

## Usage Examples

### Basic Text-to-Speech

Generate speech with default parameters:

```
python cli.py "Hello, this is the Dia text-to-speech system." --output hello.wav
```

### Multi-Speaker Dialogue

Generate a conversation between two speakers:

```
python cli.py "[S1] How are you doing today? [S2] I'm doing great, thanks for asking!" --output conversation.wav
```

### Voice Cloning

Clone a voice from an audio prompt:

```
python cli.py "I would like to speak in this voice." --audio-prompt voice_sample.wav --output cloned_voice.wav
```

### Local Model

Use a locally downloaded model instead of downloading from Hugging Face:

```
python cli.py "Testing local model." --local-paths --config path/to/config.json --checkpoint path/to/model.pth --output local_test.wav
```

### Advanced Generation Options

Fine-tune the generation process:

```
python cli.py "This is a carefully generated sample." --output fine_tuned.wav --cfg-scale 4.5 --temperature 0.8 --top-p 0.9 --seed 42
```

Sources: [cli.py:25-141]()

## Implementation Details

The CLI implementation in `cli.py` follows this control flow:

```mermaid
flowchart TD
    A["main()"] --> B["Parse arguments"]
    B --> C{"Local paths?"}
    C -->|Yes| D["Validate config & checkpoint paths"]
    C -->|No| E["Prepare to load from Hub"]
    
    D --> F{"Seed provided?"}
    E --> F
    
    F -->|Yes| G["set_seed(args.seed)"]
    F -->|No| H["Continue with random seed"]
    
    G --> I["Determine device (cuda/cpu)"]
    H --> I
    
    I --> J{"Local paths?"}
    J -->|Yes| K["model = Dia.from_local()"]
    J -->|No| L["model = Dia.from_pretrained()"]
    
    K --> M["Generate audio"]
    L --> M
    
    M --> N["Save output to file"]
```

Sources: [cli.py:25-141]()

## Error Handling

The CLI provides error handling for common issues:

1. Missing required arguments when using local paths
2. File not found errors for local config and checkpoint files
3. Model loading errors (both from local paths and Hugging Face)
4. Audio generation and saving errors

Each error includes a descriptive message to help diagnose and resolve the issue.

Sources: [cli.py:79-88](), [cli.py:102-114](), [cli.py:138-140]()

## Integration with Dia Core

The CLI acts as a thin wrapper around the Dia model, providing a convenient interface for its core functionality:

```mermaid
graph LR
    subgraph "CLI Components"
        main["main()"]
        parser["ArgumentParser"]
        seed["set_seed()"]
    end
    
    subgraph "Dia API"
        model["Dia Class"]
        fromPretrained["from_pretrained()"]
        fromLocal["from_local()"]
        generate["generate()"]
    end
    
    main -->|"Uses"| parser
    main -->|"May call"| seed
    main -->|"Invokes"| fromPretrained
    main -->|"Invokes"| fromLocal
    main -->|"Invokes"| generate
    
    fromPretrained -->|"Creates"| model
    fromLocal -->|"Creates"| model
    model -->|"Provides"| generate
```

Sources: [cli.py:9](), [cli.py:101-114](), [cli.py:122-129]()

## Performance Considerations

The CLI automatically selects CUDA if available for faster processing, but can also run on CPU. For best performance:

1. Use GPU acceleration when available
2. Consider reducing `--max-tokens` when generating long audio on limited hardware
3. Use local model files to avoid downloading the model on each run

Sources: [cli.py:69-75](), [cli.py:95-97]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the Gradio web interface for the Dia text-to-speech model, which provides an interactive way to generate speech from text inputs. For information about other ways to use Dia, see the [Python API](#3.1), [Command Line Interface](#3.3), or [Voice Cloning](#3.2).

## 1. Overview

The Dia Gradio interface allows users to:

- Generate realistic speech from text with multiple speakers
- Clone voices using audio prompts
- Adjust generation parameters for fine-tuning output
- Access the Dia model without writing code

The interface is designed to be intuitive while exposing the model's key capabilities like speaker distinction, voice cloning, and non-verbal audio generation.

Sources: [app.py:225-227](), [README.md:37-45]()

## 2. Installation and Launch

### Prerequisites

- Python 3.8+
- PyTorch 2.0+ (CUDA 12.6 recommended for GPU acceleration)
- 10GB+ VRAM for GPU acceleration

### Quick Start

You can launch the Gradio interface using one of these methods:

```bash
# Method 1: Clone the repository and run directly
git clone https://github.com/nari-labs/dia.git
cd dia && uv run app.py

# Method 2: Without uv
git clone https://github.com/nari-labs/dia.git
cd dia
python -m venv .venv
source .venv/bin/activate
pip install -e .
python app.py
```

### Command Line Options

The interface supports several command-line options:

| Option | Description |
|--------|-------------|
| `--device` | Force a specific device (e.g., 'cuda', 'mps', 'cpu') |
| `--share` | Create a public URL for sharing the interface |

Example:
```bash
python app.py --device cuda --share
```

Sources: [app.py:16-20](), [app.py:365-370](), [README.md:37-55]()

## 3. Interface Components

### Interface Layout

```mermaid
graph TD
    subgraph "GradioBlocks"
        Input["Input Section"]
        Output["Output Section"]
        Params["Generation Parameters"]
        Examples["Example Presets"]
    end
    
    subgraph "Input Section"
        TextInput["text_input\nTextbox Component"]
        AudioPrompt["audio_prompt_input\nAudio Component"]
    end
    
    subgraph "Parameters"
        MaxTokens["max_new_tokens\nSlider (860-3072)"]
        CFGScale["cfg_scale\nSlider (1.0-5.0)"]
        Temperature["temperature\nSlider (1.0-1.5)"]
        TopP["top_p\nSlider (0.8-1.0)"]
        CFGFilter["cfg_filter_top_k\nSlider (15-50)"]
        SpeedFactor["speed_factor_slider\nSlider (0.8-1.0)"]
    end
    
    subgraph "Output Section"
        AudioOutput["audio_output\nAudio Component"]
    end
    
    RunButton["run_button\nGenerate Audio Button"]
    
    Input --> TextInput
    Input --> AudioPrompt
    Input --> Params
    
    Params --> MaxTokens
    Params --> CFGScale
    Params --> Temperature
    Params --> TopP
    Params --> CFGFilter
    Params --> SpeedFactor
    
    RunButton --> run_inference
    TextInput --> run_inference
    AudioPrompt --> run_inference
    MaxTokens --> run_inference
    CFGScale --> run_inference
    Temperature --> run_inference
    TopP --> run_inference
    CFGFilter --> run_inference
    SpeedFactor --> run_inference
    
    run_inference --> AudioOutput
    
    Examples --> TextInput
    Examples --> AudioPrompt
    Examples --> MaxTokens
    Examples --> CFGScale
    Examples --> Temperature
    Examples --> TopP
    Examples --> CFGFilter
    Examples --> SpeedFactor
```

Sources: [app.py:225-363]()

### Text Input

The text input component allows you to enter the dialogue text for generation. The text can include:

- Speaker tags (`[S1]` and `[S2]`) to distinguish between speakers
- Non-verbal cues in parentheses like `(laughs)`, `(coughs)`, `(sighs)`, etc.

Example format:
```
[S1] Hello, how are you today?
[S2] I'm doing well, thanks for asking! (laughs)
[S1] That's great to hear. (clears throat) What are your plans?
```

Sources: [app.py:230-235](), [README.md:62-66]()

### Audio Prompt (Voice Cloning)

The audio prompt component lets you upload or record an audio sample to clone a voice. The model will attempt to use the voice characteristics from this sample when generating new speech.

Sources: [app.py:236-241](), [README.md:66-68]()

### Generation Parameters

The interface exposes several parameters that affect the generation process:

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| Max New Tokens | 860-3072 | Model default | Controls the maximum audio length |
| CFG Scale | 1.0-5.0 | 3.0 | Controls adherence to the text prompt |
| Temperature | 1.0-1.5 | 1.3 | Controls randomness in generation |
| Top P | 0.8-1.0 | 0.95 | Filters vocabulary to most likely tokens |
| CFG Filter Top K | 15-50 | 30 | Top K filter for CFG guidance |
| Speed Factor | 0.8-1.0 | 0.94 | Adjusts playback speed of generated audio |

Sources: [app.py:242-290]()

## 4. Using the Interface

### Generation Process

```mermaid
sequenceDiagram
    actor User
    participant Gradio as "Gradio Interface"
    participant RunInference as "run_inference function"
    participant DiaModel as "Dia Model"
    participant AudioProc as "Audio Processing"

    User->>Gradio: Enter text with speaker tags
    opt Voice Cloning
        User->>Gradio: Upload/record audio prompt
    end
    User->>Gradio: Adjust generation parameters
    User->>Gradio: Click "Generate Audio"
    
    Gradio->>RunInference: Call with inputs
    RunInference->>RunInference: Validate input text
    
    opt Process Audio Prompt
        RunInference->>RunInference: Process audio prompt
        RunInference->>RunInference: Save to temporary file
    end
    
    RunInference->>DiaModel: model.generate(text_input, params)
    DiaModel->>DiaModel: Process text and tokens
    DiaModel->>DiaModel: Generate audio tokens
    DiaModel->>RunInference: Return audio samples
    
    RunInference->>AudioProc: Apply speed adjustment
    AudioProc->>RunInference: Return processed audio
    
    RunInference->>Gradio: Return audio output
    Gradio->>User: Display and play generated audio
```

Sources: [app.py:47-205](), [app.py:302-316]()

### Step-by-Step Guide

1. **Enter Text**: Input your dialogue in the text box, using speaker tags and non-verbal cues as needed
2. **Optional Voice Cloning**: Upload or record an audio sample to clone a voice
3. **Adjust Parameters**: Expand the "Generation Parameters" accordion to fine-tune the generation
4. **Generate Audio**: Click the "Generate Audio" button to start the generation process
5. **Listen to Results**: Once generation completes, the audio will appear in the output section for playback

Sources: [app.py:225-290](), [app.py:302-316]()

### Example Usage

The interface includes pre-configured examples that demonstrate different capabilities:

1. **Dialog Example**: Shows a dynamic dialog between two speakers with emotional content
2. **Voice Cloning Example**: Demonstrates voice cloning with an audio prompt

To use an example, simply click on it, and it will populate all the input fields with the example values. Then click "Generate Audio" to run the generation.

Sources: [app.py:318-362]()

## 5. Technical Implementation

### Architecture Overview

```mermaid
graph TD
    subgraph "User Interface Layer"
        GradioUI["Gradio UI Components"]
        RunButton["Generate Button\n(run_button)"]
    end
    
    subgraph "Application Logic"
        RunInference["run_inference Function"]
        TempFiles["Temporary File Management"]
        AudioProcessing["Audio Processing\n(Speed Adjustment)"]
    end
    
    subgraph "Model Layer"
        DiaModel["Dia TTS Model\n(1.6B parameters)"]
        ModelGenerate["model.generate() Method"]
        AudioOutput["Audio Output Processing"]
    end
    
    GradioUI --> RunButton
    RunButton -- "Triggers" --> RunInference
    
    RunInference -- "Validates" --> GradioUI
    RunInference -- "Creates" --> TempFiles
    RunInference -- "Calls" --> ModelGenerate
    
    ModelGenerate -- "Uses" --> DiaModel
    DiaModel -- "Produces" --> AudioOutput
    AudioOutput -- "Returns to" --> RunInference
    
    RunInference -- "Applies" --> AudioProcessing
    AudioProcessing -- "Formats for" --> GradioUI
    
    TempFiles -- "Cleanup" --> RunInference
```

Sources: [app.py:47-205](), [app.py:225-316]()

### Key Components

1. **Gradio Interface (app.py)**: The main UI layer built using Gradio
   - Text input, audio prompt, and parameter controls
   - Audio output display and playback

2. **Inference Function**: The `run_inference` function that:
   - Validates and processes input
   - Handles audio prompt processing
   - Calls the model's generate method
   - Applies post-processing (speed adjustment)
   - Manages temporary files and error handling

3. **Dia Model**: The underlying TTS model that:
   - Processes text input (with speaker tags)
   - Handles audio prompts for voice cloning
   - Generates audio tokens
   - Converts tokens to audio waveforms

Sources: [app.py:1-45](), [app.py:47-205]()

### Data Flow

The application follows this data flow:

1. User inputs text and optional audio prompt
2. User configures generation parameters
3. `run_inference` function processes inputs:
   - Validates text input
   - Processes and saves audio prompt (if present)
   - Calls the model's generate method
4. Model generates audio tokens
5. Audio tokens are converted to waveform
6. Speed adjustment is applied (if speed_factor ≠ 1.0)
7. Audio is converted to appropriate format for Gradio
8. Temporary files are cleaned up
9. Audio is returned to the Gradio interface for playback

Sources: [app.py:47-205]()

## 6. Hardware Requirements and Performance

The Gradio interface runs on the same hardware as the underlying Dia model:

| Precision | Realtime Factor w/ Compile | Realtime Factor w/o Compile | VRAM Usage |
|:---------:|:--------------------------:|:----------------------------:|:----------:|
| bfloat16  | 2.1x                      | 1.5x                         | ~10GB      |
| float16   | 2.2x                      | 1.3x                         | ~10GB      |
| float32   | 1.0x                      | 0.9x                         | ~13GB      |

Note: The interface loads the model with `float16` precision by default for optimal performance balance.

Sources: [app.py:40-41](), [README.md:88-102]()

## 7. Troubleshooting

### Common Issues

- **Audio Prompt Issues**: If the audio prompt is not being recognized, ensure it is in a supported format and contains clear speech
- **Empty or Silent Output**: Check that your text input is properly formatted with speaker tags
- **Out of Memory Errors**: Try reducing the maximum tokens parameter or switch to a device with more VRAM
- **Slow Generation**: Enable GPU acceleration when possible; CPU performance will be significantly slower

### Error Handling

The interface provides error messages through the Gradio UI when issues occur. Common errors include:

- Empty text input
- Invalid audio prompt format
- Model loading failures
- Generation failures due to resource constraints

Sources: [app.py:173-188]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive instructions for installing and deploying the Dia text-to-speech system in various environments. It covers all necessary requirements, installation methods, and deployment options to help you get Dia up and running efficiently.

For information about using Dia after installation, please refer to the [Using Dia](#3) page. For details on project configuration, see the [Project Configuration](#5) page.

## System Requirements

Before installing Dia, ensure your system meets the following requirements:

### Hardware Requirements

Dia is currently optimized for GPU environments, with CPU support in development.

| Hardware | Requirement | Notes |
|----------|-------------|-------|
| GPU | CUDA-compatible | Tested with CUDA 12.6 |
| VRAM | 10-13GB | Depends on precision (see below) |
| Storage | 5GB+ | For model weights and dependencies |

**Performance Benchmarks (RTX 4090)**

| Precision | Realtime Factor w/ Compile | Realtime Factor w/o Compile | VRAM Usage |
|-----------|----------------------------|------------------------------|------------|
| `bfloat16` | 2.1x | 1.5x | ~10GB |
| `float16` | 2.2x | 1.3x | ~10GB |
| `float32` | 1.0x | 0.9x | ~13GB |

### Software Requirements

Dia requires Python 3.10 or newer and depends on several packages:

- PyTorch 2.6.0+ (with CUDA support for GPU usage)
- Hugging Face Hub 0.30.2+
- Descript Audio Codec 1.0.0+
- Gradio 5.25.2+ (for the web interface)
- Additional dependencies as specified in pyproject.toml

Sources: [README.md:88-101](), [pyproject.toml:11-21]()

## Installation Methods

### Pip Installation (Quick Start)

The fastest way to install Dia is directly from GitHub using pip:

```bash
pip install git+https://github.com/nari-labs/dia.git
```

This will install the Dia package and all its dependencies.

### Local Installation from Source

For development or customization, you can install Dia from source:

```bash
# Clone the repository
git clone https://github.com/nari-labs/dia.git

# Enter the directory
cd dia

# Option 1: Using uv (recommended)
uv run app.py

# Option 2: Using traditional venv
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
python app.py
```

The `-e` flag installs the package in development mode, allowing you to modify the code and see changes immediately.

Sources: [README.md:28-55]()

### Installation Process Diagram

```mermaid
flowchart TD
    Start["Start Installation"]
    CheckReq["Check System Requirements"]
    CheckPython["Python ≥ 3.10?"]
    CheckGPU["CUDA-compatible GPU?"]
    
    InstallChoice{"Choose Installation Method"}
    PipInstall["pip install git+https://github.com/nari-labs/dia.git"]
    LocalInstall["Local Installation from Source"]
    
    CloneRepo["git clone https://github.com/nari-labs/dia.git"]
    ChooseEnv{"Choose Environment"}
    
    UVEnv["Using UV"]
    VenvEnv["Using venv"]
    
    RunUV["uv run app.py"]
    CreateVenv["python -m venv .venv"]
    ActivateVenv["source .venv/bin/activate"]
    InstallDev["pip install -e ."]
    RunApp["python app.py"]
    
    VerifyInstall["Verify Installation (Run Sample)"]
    Finish["Installation Complete"]
    
    Start --> CheckReq
    CheckReq --> CheckPython
    CheckPython -->|Yes| CheckGPU
    CheckPython -->|No| UpdatePython["Update Python"]
    UpdatePython --> CheckGPU
    
    CheckGPU --> InstallChoice
    
    InstallChoice -->|Quick| PipInstall
    InstallChoice -->|Development| LocalInstall
    
    LocalInstall --> CloneRepo
    CloneRepo --> ChooseEnv
    
    ChooseEnv -->|UV| UVEnv
    ChooseEnv -->|Standard| VenvEnv
    
    UVEnv --> RunUV
    VenvEnv --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDev
    InstallDev --> RunApp
    
    PipInstall --> VerifyInstall
    RunUV --> VerifyInstall
    RunApp --> VerifyInstall
    
    VerifyInstall --> Finish
```

Sources: [README.md:28-55](), [pyproject.toml:1-22]()

## Deployment Options

### Local Deployment

After installation, you can run Dia locally through:

1. **Gradio Web Interface**: Run `python app.py` to start the web UI, accessible at http://localhost:7860 by default
2. **Python API**: Import and use Dia in your Python code
3. **Command Line Interface**: Use the CLI tools (coming soon)

### Docker Deployment

Docker support is mentioned in the TODO section of the README, indicating it's planned but not fully implemented yet. According to the roadmap, Docker support for ARM architecture and macOS is under development.

The following diagram illustrates the planned Docker deployment architecture:

```mermaid
graph TD
    subgraph "Docker Deployment"
        DockerImage["Dia Docker Image"]
        
        subgraph "Container Configuration"
            GPUContainer["GPU Container"]
            CPUContainer["CPU Container"]
            ARMContainer["ARM Container (Planned)"]
        end
        
        subgraph "Hardware Targets"
            NVIDIA["NVIDIA GPUs"]
            CPU["CPU Only"]
            AppleSilicon["Apple Silicon (Planned)"]
        end
        
        DockerImage --> GPUContainer
        DockerImage --> CPUContainer
        DockerImage --> ARMContainer
        
        GPUContainer --> NVIDIA
        CPUContainer --> CPU
        ARMContainer --> AppleSilicon
    end
    
    GPUContainer -->|"Mount"| ModelVolume["Model Weights Volume"]
    CPUContainer -->|"Mount"| ModelVolume
    ARMContainer -->|"Mount"| ModelVolume
    
    subgraph "Interfaces"
        WebUI["Web UI (port 7860)"]
        APIEndpoint["API Endpoint (TBD)"]
    end
    
    GPUContainer --> WebUI
    GPUContainer --> APIEndpoint
    CPUContainer --> WebUI
    CPUContainer --> APIEndpoint
```

Sources: [README.md:121-123]()

### Hugging Face Spaces Deployment

Dia can be deployed to Hugging Face Spaces, which provides a managed environment with CPU or GPU resources.

The project already has an official Hugging Face Space available at: https://huggingface.co/spaces/nari-labs/Dia-1.6B

To deploy your own instance to Hugging Face Spaces:

1. Fork the Dia repository on GitHub
2. Create a new Space on Hugging Face
3. Connect your GitHub fork to the Space
4. Configure the Space to use the appropriate hardware (GPU recommended)

This method requires no local installation and leverages Hugging Face's infrastructure.

Sources: [README.md:12-13](), [README.md:24]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Installation Methods"
        pip["pip install"]
        source["Source Installation"]
        docker["Docker (Planned)"]
    end
    
    subgraph "Deployment Targets"
        local["Local Deployment"]
        hf["Hugging Face Spaces"]
        custom["Custom Server"]
    end
    
    subgraph "Runtime Components"
        model["Dia Model Class"]
        gradio["Gradio UI (app.py)"]
        pythonAPI["Python API"]
        cli["CLI (Planned)"]
    end
    
    pip --> local
    source --> local
    source --> hf
    docker --> local
    docker --> custom
    
    local --> model
    hf --> model
    custom --> model
    
    model --> gradio
    model --> pythonAPI
    model --> cli
    
    subgraph "External Dependencies"
        pytorch["PyTorch (≥2.6.0)"]
        cuda["CUDA (12.6)"]
        dac["Descript Audio Codec"]
    end
    
    model --> pytorch
    pytorch --> cuda
    model --> dac
```

Sources: [README.md:28-55](), [pyproject.toml:11-21]()

## Configuration Options

When deploying Dia, several configuration options are available to customize the installation and runtime behavior:

### Model Options

| Option | Description | Default |
|--------|-------------|---------|
| `compute_dtype` | Precision for model computation | `"float16"` |
| `use_torch_compile` | Whether to use PyTorch compilation | `True` |
| `device` | Device to run the model on | `"cuda"` if available |
| `model_source` | Model source location | `"nari-labs/Dia-1.6B"` |

### Environment Variables

While not explicitly documented in the provided files, typical environment variables that might affect deployment include:

- `CUDA_VISIBLE_DEVICES`: Control which GPUs are visible to the application
- `HF_TOKEN`: For accessing gated Hugging Face model repositories
- `GRADIO_SERVER_PORT`: Customize the Gradio server port

### Example Configuration for Local Deployment

```python
from dia.model import Dia

# Configure and load the model
model = Dia.from_pretrained(
    "nari-labs/Dia-1.6B", 
    compute_dtype="float16",
    device="cuda"  # or "cpu" for CPU-only deployment
)

# Generate sample output to verify installation
text = "[S1] Hello, this is a test of the Dia deployment."
output = model.generate(text, use_torch_compile=True)
model.save_audio("test_output.mp3", output)
```

Sources: [README.md:70-84]()

## Troubleshooting

### Common Installation Issues

1. **CUDA Compatibility**: Ensure your CUDA version (12.6 recommended) is compatible with the installed PyTorch version
2. **Memory Issues**: If encountering CUDA out of memory errors, try reducing the batch size or using a lower precision (`float16` instead of `float32`)
3. **Initial Delay**: The first run will take longer as the Descript Audio Codec needs to be downloaded

### Performance Optimization

For optimal performance:

1. Use `float16` or `bfloat16` precision when possible
2. Enable PyTorch compilation with `use_torch_compile=True`
3. Use a GPU with sufficient VRAM (10GB+ recommended)

Future optimizations mentioned in the roadmap include:
- Optimized inference speed
- Quantization for memory efficiency
- Docker support for ARM architecture and MacOS

Sources: [README.md:88-101](), [README.md:121-123]()

## Platform-Specific Notes

### Linux

Currently the primary supported platform with full GPU acceleration.

### Windows

Support is available but with potential limitations. Triton is installed using the `triton-windows` package for Windows compatibility.

### macOS

Limited support currently available. Docker support for ARM architecture (Apple Silicon) is planned.

Sources: [pyproject.toml:20-21](), [README.md:121-123]()

## Resource Management

### VRAM Usage

VRAM usage varies based on the precision setting:
- `float16`/`bfloat16`: ~10GB VRAM
- `float32`: ~13GB VRAM

### Inference Speed

Performance varies by hardware and precision. On an RTX 4090:
- With PyTorch compilation: 1.0x to 2.2x realtime
- Without compilation: 0.9x to 1.5x realtime

Sources: [README.md:88-101]()

---

# Page: Local Installation

# Local Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides step-by-step instructions for installing the Dia text-to-speech system locally on your machine. For Docker-based deployment options, see [Docker Deployment](#4.2).

## System Requirements

Before installing Dia, ensure your system meets these requirements:

### Hardware Requirements

- **GPU (Recommended)**: NVIDIA GPU with CUDA 12.6 support
  - Minimum 10GB VRAM for float16/bfloat16 precision
  - Minimum 13GB VRAM for float32 precision
- **CPU**: Support is planned but not fully implemented yet

### Software Requirements

- **Python**: Version 3.10 or higher
- **CUDA**: Version 12.6 (for GPU acceleration)
- Other dependencies will be automatically installed during the installation process

Sources: [README.md:88-101](), [pyproject.toml:6]()

## Installation Methods

Dia can be installed using two primary methods:

```mermaid
flowchart LR
    Start["Installation Methods"] --> Method1["Method 1:\nDirect Pip Installation"]
    Start --> Method2["Method 2:\nLocal Repository Setup"]
    
    Method1 --> PipCommand["pip install git+https://github.com/nari-labs/dia.git"]
    
    Method2 --> Clone["git clone https://github.com/nari-labs/dia.git"]
    Clone --> EnvSetup["Environment Setup Options"]
    
    EnvSetup --> UV["UV\n(Recommended)"]
    EnvSetup --> Venv["Python venv"]
    
    UV --> RunGradio1["Run Gradio UI"]
    Venv --> RunGradio2["Run Gradio UI"]
```

Sources: [README.md:32-55]()

### Method 1: Direct Pip Installation

The simplest way to install Dia is directly from GitHub using pip:

```bash
pip install git+https://github.com/nari-labs/dia.git
```

This command installs Dia as a Python package along with all required dependencies. After installation, you can import and use the Dia model in your Python code.

Sources: [README.md:32-35]()

### Method 2: Local Repository Setup

For development purposes or if you want to run the Gradio UI, clone the repository and set up a local environment:

1. Clone the repository:
```bash
git clone https://github.com/nari-labs/dia.git
cd dia
```

2. Choose one of the environment setup methods below.

Sources: [README.md:42-44]()

## Environment Setup

After cloning the repository, you can set up your environment using one of the following methods:

### Using UV (Recommended)

UV is a fast Python package installer and resolver. To set up and run Dia with UV:

```bash
cd dia
uv run app.py
```

This automatically installs all dependencies and launches the Gradio web interface.

Sources: [README.md:43-44]()

### Using Traditional Python Virtual Environment

If you prefer using standard Python tools:

1. Create a virtual environment:
```bash
cd dia
python -m venv .venv
```

2. Activate the virtual environment:
   - On Linux/macOS:
     ```bash
     source .venv/bin/activate
     ```
   - On Windows:
     ```bash
     .venv\Scripts\activate
     ```

3. Install Dia in development mode:
```bash
pip install -e .
```

4. Run the Gradio UI:
```bash
python app.py
```

Sources: [README.md:48-55]()

## Installation Architecture

The following diagram illustrates the components and dependencies installed during the Dia setup process:

```mermaid
graph TD
    subgraph "Installation Process"
        Install["dia Installation"]
        PyPackage["Python Package\n(nari-tts)"]
        CoreDeps["Core Dependencies"]
        PlatformDeps["Platform-Specific\nDependencies"]
    end
    
    subgraph "Core Components"
        ModelLoader["Model Loader\n(dia.model.Dia)"]
        AudioProcessor["Audio Processing\n(dia.audio)"]
        TransformerLayers["Transformer Layers\n(dia.layers)"]
        ConfigHandler["Configuration\n(dia.config)"]
    end
    
    subgraph "External Dependencies"
        DAC["descript-audio-codec"]
        PyTorch["torch / torchaudio"]
        HFHub["huggingface-hub"]
        GradioUI["gradio"]
        Triton["triton (GPU acceleration)"]
    end
    
    Install --> PyPackage
    PyPackage --> CoreDeps
    PyPackage --> PlatformDeps
    
    CoreDeps --> ModelLoader
    CoreDeps --> AudioProcessor
    CoreDeps --> TransformerLayers
    CoreDeps --> ConfigHandler
    
    ModelLoader --> PyTorch
    ModelLoader --> HFHub
    AudioProcessor --> DAC
    AudioProcessor --> PyTorch
    TransformerLayers --> PyTorch
    TransformerLayers --> Triton
    ConfigHandler --> PyTorch
```

Sources: [pyproject.toml:11-21]()

## Dependency Overview

The installation process will set up the following key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| descript-audio-codec | ≥1.0.0 | Audio encoding/decoding |
| gradio | ≥5.25.2 | Web interface |
| huggingface-hub | ≥0.30.2 | Model downloading and management |
| numpy | ≥2.2.4 | Numerical operations |
| torch | ≥2.6.0 | Deep learning framework |
| torchaudio | ≥2.6.0 | Audio processing |
| triton | ≥3.2.0 | GPU acceleration (Linux) |
| triton-windows | ≥3.2.0 | GPU acceleration (Windows) |

Sources: [pyproject.toml:11-21]()

## Verifying Installation

After installing Dia, you can verify that the installation was successful by running this simple test:

```python
from dia.model import Dia

# Load the model from Hugging Face
model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")

# Test with a simple prompt
text = "[S1] This is a test of the Dia installation."

# Generate audio
output = model.generate(text, verbose=True)

# Save the generated audio
model.save_audio("test_output.mp3", output)
```

If the code executes successfully and generates an audio file, your installation is working correctly.

Sources: [README.md:73-84]()

## Installation Workflow

The following diagram shows the complete installation workflow for Dia:

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckReqs["Check System\nRequirements"]
    
    CheckReqs --> GPU{"GPU\nAvailable?"}
    
    GPU -->|Yes| CUDA{"CUDA 12.6\nInstalled?"}
    GPU -->|No| CPUWarn["Note: Limited\nCPU Support"]
    
    CUDA -->|No| InstallCUDA["Install CUDA 12.6"]
    CUDA -->|Yes| ChooseMethod{"Choose\nInstallation Method"}
    CPUWarn --> ChooseMethod
    InstallCUDA --> ChooseMethod
    
    ChooseMethod -->|Direct Pip| PipInstall["pip install git+https://github.com/nari-labs/dia.git"]
    ChooseMethod -->|Local Setup| Clone["git clone https://github.com/nari-labs/dia.git"]
    
    Clone --> ChooseEnv{"Choose\nEnvironment"}
    
    ChooseEnv -->|UV| UVRun["uv run app.py"]
    ChooseEnv -->|venv| SetupVenv["Setup Python venv"]
    
    SetupVenv --> InstallDeps["pip install -e ."]
    InstallDeps --> RunApp["python app.py"]
    
    PipInstall --> Verify["Verify Installation"]
    UVRun --> Verify
    RunApp --> Verify
    
    Verify --> End["Installation Complete"]
```

Sources: [README.md:32-55](), [README.md:88-101]()

## Troubleshooting Common Issues

### CUDA/GPU Issues

1. **CUDA version mismatch**: Ensure you have CUDA 12.6 installed and compatible with your GPU drivers.
   
2. **Out of memory errors**: Try using a lower precision mode:
   ```python
   model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")  # or "bfloat16"
   ```

### Dependency Issues

1. **PyTorch installation problems**: For GPU support, ensure you're installing PyTorch with CUDA:
   ```bash
   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu126
   ```

2. **Missing dependencies**: If you encounter missing dependency errors, try:
   ```bash
   pip install -e . --force-reinstall
   ```

### Model Loading Issues

If you encounter issues loading the model, try:

1. Check your internet connection to ensure you can access the Hugging Face Hub.
2. If the model download fails, you can download it manually and load it from a local path:
   ```python
   model = Dia.from_local("/path/to/model/directory", compute_dtype="float16")
   ```

Sources: [README.md:88-101]()

## Performance Considerations

After installation, consider the following performance benchmarks for different precision settings:

| Precision | Realtime Factor (w/ compile) | Realtime Factor (w/o compile) | Approx. VRAM Usage |
|:---------:|:----------------------------:|:-----------------------------:|:------------------:|
| bfloat16  | x2.1                         | x1.5                          | ~10GB              |
| float16   | x2.2                         | x1.3                          | ~10GB              |
| float32   | x1                           | x0.9                          | ~13GB              |

To optimize performance, consider using `float16` or `bfloat16` precision with torch compile enabled:

```python
model = Dia.from_pretrained("nari-labs/Dia-1.6B", compute_dtype="float16")
output = model.generate(text, use_torch_compile=True)
```

Sources: [README.md:88-101]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/Dockerfile.cpu](docker/Dockerfile.cpu)
- [docker/Dockerfile.gpu](docker/Dockerfile.gpu)

</details>



This page provides comprehensive documentation for deploying the Dia text-to-speech system using Docker containers. Docker enables consistent deployment across different environments with minimal configuration. For instructions on local installation without Docker, see [Local Installation](#4.1).

## Overview

Dia offers Docker deployment options for both GPU and CPU environments:

- **GPU Deployment**: Provides optimal performance for inference with CUDA support
- **CPU Deployment**: Offers broader compatibility for environments without GPU access

```mermaid
flowchart TB
    subgraph "Deployment Options"
        GPU["GPU Container\n(docker/Dockerfile.gpu)"]
        CPU["CPU Container\n(docker/Dockerfile.cpu)"]
    end
    
    subgraph "Host System"
        DockerEngine["Docker Engine"]
        NvidiaRuntime["NVIDIA Container Runtime\n(GPU only)"]
    end
    
    subgraph "Container Components"
        PyTorch["PyTorch\n(GPU/CPU version)"]
        DiaModel["Dia Model\nLoaded from HuggingFace"]
        GradioUI["Gradio Web Interface\n(app.py)"]
        SystemDeps["System Dependencies\n(ffmpeg, libsndfile)"]
    end
    
    User -->|"Access via\nhttp://localhost:7860"| GradioUI
    DockerEngine --> GPU
    DockerEngine --> CPU
    NvidiaRuntime -.->|"Required for"| GPU
    
    GPU --> PyTorch
    CPU --> PyTorch
    PyTorch --> DiaModel
    DiaModel --> GradioUI
    SystemDeps -.-> GradioUI
```

Sources: [docker/Dockerfile.gpu](), [docker/Dockerfile.cpu](), [README.md:121-122]()

## Requirements

### For GPU Deployment

- Docker installed on the host system
- NVIDIA GPU with compatible drivers
- NVIDIA Container Toolkit installed
- At least 10GB of VRAM (recommended)

### For CPU Deployment

- Docker installed on the host system
- At least 8GB of RAM (recommended)

## Deployment Instructions

### Building the Docker Images

Both Dockerfiles must be built from the root directory of the Dia repository.

#### GPU Deployment

```bash
# Clone the repository if you haven't already
git clone https://github.com/nari-labs/dia.git
cd dia

# Build the GPU Docker image
docker build . -f docker/Dockerfile.gpu -t dia-gpu
```

Sources: [docker/Dockerfile.gpu:3-4]()

#### CPU Deployment

```bash
# In the dia repository root
docker build . -f docker/Dockerfile.cpu -t dia-cpu
```

Sources: [docker/Dockerfile.cpu:3-4]()

### Running the Docker Containers

#### GPU Deployment

```bash
docker run --rm --gpus all -p 7860:7860 dia-gpu
```

The `--gpus all` flag is essential for providing the container access to the host's GPU resources.

Sources: [docker/Dockerfile.gpu:4]()

#### CPU Deployment

```bash
docker run --rm -p 7860:7860 dia-cpu
```

Sources: [docker/Dockerfile.cpu:4]()

### Accessing the Web Interface

After starting the container, the Gradio web interface will be available at:

```
http://localhost:7860
```

## Container Architecture

The following diagram shows the key components of the Docker container architecture:

```mermaid
flowchart TD
    subgraph "Docker Container"
        subgraph "Runtime Environment"
            PyEnv["Python 3.10 Environment"]
            VirtualEnv["Virtual Environment\n(/app/venv)"]
            AppUser["Non-root User\n(appuser:1001)"]
            EnvVars["Environment Variables\n(PYTHONPATH, GRADIO_SERVER_NAME)"]
        end
        
        subgraph "Application Components"
            DiaCode["Dia Source Code\n(/app)"]
            GradioApp["Gradio Application\n(app.py)"]
            ModelLoader["Model Loader\n(from_pretrained)"]
            OutputDir["Outputs Directory\n(/app/outputs)"]
        end
        
        subgraph "System Dependencies"
            FFmpeg["FFmpeg"]
            LibSndFile["libsndfile1"]
            PyTorchEnv["PyTorch Environment\n(CPU/GPU)"]
        end
    end
    
    subgraph "External Resources"
        HFModel["HuggingFace Model\n(nari-labs/Dia-1.6B)"]
        DAC["Descript Audio Codec"]
    end
    
    PyEnv --> VirtualEnv
    VirtualEnv --> DiaCode
    DiaCode --> GradioApp
    GradioApp --> ModelLoader
    ModelLoader -->|"Downloads on first run"| HFModel
    ModelLoader -->|"Downloads on first run"| DAC
    GradioApp --> OutputDir
    AppUser -->|"Runs as"| GradioApp
    EnvVars -->|"Configures"| GradioApp
    FFmpeg --> GradioApp
    LibSndFile --> GradioApp
    PyTorchEnv --> ModelLoader
```

Sources: [docker/Dockerfile.gpu:9-49](), [docker/Dockerfile.cpu:6-48]()

## Environment Variables

Both Docker containers support configuration through environment variables:

| Variable | Description | Default | Container |
|----------|-------------|---------|-----------|
| `GRADIO_SERVER_NAME` | Bind address for Gradio server | `0.0.0.0` | Both |
| `PYTHONUNBUFFERED` | Disable Python output buffering | `1` | Both |
| `PYTHONPATH` | Python module search path | `/app` | Both |
| `USE_GPU` | Enable GPU usage | `true` | GPU only |
| `LD_LIBRARY_PATH` | Path to CUDA libraries | `/usr/local/cuda/lib64:/usr/local/cuda-12.1/lib64:${LD_LIBRARY_PATH}` | GPU only |

You can override these when starting the container:

```bash
docker run --rm --gpus all -p 7860:7860 -e VARIABLE_NAME=value dia-gpu
```

Sources: [docker/Dockerfile.gpu:39-45](), [docker/Dockerfile.cpu:40-41]()

## Data Persistence

To persist generated audio outputs between container runs, you can mount a volume to the `/app/outputs` directory:

```bash
# For GPU container
docker run --rm --gpus all -p 7860:7860 -v /path/on/host:/app/outputs dia-gpu

# For CPU container
docker run --rm -p 7860:7860 -v /path/on/host:/app/outputs dia-cpu
```

## Docker Build Process

The following diagram illustrates the Docker build process for both container types:

```mermaid
flowchart LR
    subgraph "Build Process"
        direction TB
        BaseImage["Base Image\n(PyTorch or Python)"]
        InstallDeps["Install System\nDependencies"]
        CreateUser["Create Non-root\nUser (appuser)"]
        CopyCode["Copy Dia\nSource Code"]
        SetupVenv["Setup Python\nVirtual Environment"]
        InstallPyDeps["Install Python\nDependencies"]
        SetEnv["Set Environment\nVariables"]
        FinalImage["Final Docker Image"]
        
        BaseImage --> InstallDeps
        InstallDeps --> CreateUser
        CreateUser --> CopyCode
        CopyCode --> SetupVenv
        SetupVenv --> InstallPyDeps
        InstallPyDeps --> SetEnv
        SetEnv --> FinalImage
    end
    
    subgraph "Deployment Process"
        RunContainer["Run Docker\nContainer"]
        DownloadModel["Download Model\n(First Run Only)"]
        StartGradio["Start Gradio\nWeb Interface"]
        UserAccess["User Access via\nWeb Browser"]
        
        FinalImage --> RunContainer
        RunContainer --> DownloadModel
        DownloadModel --> StartGradio
        StartGradio --> UserAccess
    end
```

Sources: [docker/Dockerfile.gpu:7-49](), [docker/Dockerfile.cpu:6-48]()

## Performance Considerations

### GPU Deployment

- Uses CUDA 12.1 with cuDNN 8 for optimal performance
- Benchmarks show realtime factors of 1.3x-2.2x on RTX 4090 (as noted in the README)
- First run may be slower due to model and DAC download

### CPU Deployment

- Performance will be significantly lower than GPU deployment
- Suitable for testing and lightweight usage
- May struggle with real-time generation

Sources: [README.md:89-101]()

## Limitations and Known Issues

- Current Docker support is limited to x86/x64 architecture
- ARM architecture (including Apple Silicon) support is planned but not yet available
- macOS Docker support is listed as a future enhancement

Sources: [README.md:121]()

## Troubleshooting

### GPU Container Issues

1. **CUDA errors**: Ensure your NVIDIA drivers match the CUDA version (12.1) in the container
2. **Container fails to access GPU**: Verify NVIDIA Container Toolkit is properly installed
3. **Out of memory errors**: The model requires approximately 10GB VRAM; reduce batch size or use CPU container instead

### CPU Container Issues

1. **Slow performance**: Expected behavior as the model is optimized for GPU inference
2. **Memory issues**: Ensure your host has sufficient RAM (8GB minimum recommended)

### Common Issues

1. **Port conflicts**: If port 7860 is already in use, map to a different port:
   ```bash
   docker run --rm -p 8000:7860 dia-cpu
   ```
   Then access via http://localhost:8000

2. **Permission issues with mounted volumes**: Ensure the host directory has appropriate permissions:
   ```bash
   chmod 777 /path/on/host
   ```

## Future Enhancements

As mentioned in the project README, planned Docker-related enhancements include:

- Docker support for ARM architecture (including Apple Silicon)
- Docker support for macOS
- Optimizations for improved inference speed
- Quantization options for memory efficiency

Sources: [README.md:121-123]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Introduction

This document provides details about the Dia project's configuration and setup requirements, including dependencies, build configurations, and development environment. It serves as a technical reference for contributors and implementers working with the Dia text-to-speech system.

For deployment instructions, see [Installation & Deployment](#4).

## Configuration Files Overview

The core configuration of the Dia project is defined through several critical files:

```mermaid
flowchart TD
    config["Project Configuration"] --> pyproject["pyproject.toml"]
    config --> uvlock["uv.lock"]
    config --> pythonver[".python-version"]
    config --> gitignore[".gitignore"]
    
    pyproject --> buildinfo["Build Information"]
    pyproject --> metadata["Package Metadata"]
    pyproject --> dependencies["Project Dependencies"]
    pyproject --> linting["Code Quality Tools"]
    pyproject --> pkgmanager["Package Manager Config"]
    
    uvlock --> lockedver["Locked Dependency Versions"]
    
    pythonver --> pyver["Python 3.10"]
    
    gitignore --> ignored["Ignored Files & Patterns"]
```

| File | Purpose |
|------|---------|
| `pyproject.toml` | Primary configuration file defining metadata, dependencies, and build settings |
| `uv.lock` | Dependency lock file ensuring reproducible builds |
| `.python-version` | Specifies the required Python version |
| `.gitignore` | Defines excluded files and directories |

Sources: [pyproject.toml](), [uv.lock](), [.python-version](), [.gitignore]()

## Package Metadata

The Dia system is packaged as `nari-tts` with the following metadata:

| Key | Value |
|-----|-------|
| Name | nari-tts |
| Version | 0.1.0 |
| Description | Dia - A text-to-speech model for dialogue generation |
| Python Requirement | >=3.10 |
| License | See LICENSE file |
| Authors | Nari Labs (contact@narilabs.ai) |

Project URLs:
- Homepage: https://github.com/nari-labs/dia
- Bug Tracker: https://github.com/nari-labs/dia/issues

Sources: [pyproject.toml:1-30]()

## Dependency Management

### Core Dependencies

Dia relies on several key dependencies for its functionality:

```mermaid
flowchart TD
    subgraph "Primary Dependencies"
        dia["Dia TTS System"] --> dac["descript-audio-codec\n>=1.0.0"]
        dia --> gradio["gradio\n>=5.25.2"]
        dia --> hf["huggingface-hub\n>=0.30.2"]
        dia --> numpy["numpy\n>=2.2.4"]
        dia --> pydantic["pydantic\n>=2.11.3"]
        dia --> sf["soundfile\n>=0.13.1"]
        dia --> torch["torch\n>=2.6.0"]
        dia --> torchaudio["torchaudio\n>=2.6.0"]
    end
    
    subgraph "Platform-Specific"
        dia --> platform["Platform Detection"]
        platform --> linux["Linux"]
        platform --> windows["Windows"]
        
        linux --> triton["triton\n>=3.2.0"]
        windows --> triton_win["triton-windows\n>=3.2.0.post18"]
    end
    
    dac --> audio["Audio Processing\n(audio.py)"]
    torch --> model["Transformer Architecture\n(layers.py)"]
    gradio --> ui["Web Interface\n(app.py)"]
    hf --> modelloader["Model Loading\n(from_pretrained)"]
```

Dependencies can be categorized as follows:

| Category | Dependencies |
|----------|-------------|
| Core ML | torch, torchaudio, triton/triton-windows |
| Audio Processing | descript-audio-codec, soundfile |
| User Interface | gradio |
| Utilities | numpy, pydantic, huggingface-hub |

Sources: [pyproject.toml:11-22]()

### PyTorch CUDA Configuration

The project is configured to use PyTorch with CUDA 12.6 support on compatible platforms:

```mermaid
flowchart TD
    pyproject["pyproject.toml"] --> uvsources["UV Package Sources"]
    
    uvsources --> torch_config["torch Configuration"]
    uvsources --> torchaudio_config["torchaudio Configuration"]
    
    torch_config --> pytorch_index["PyTorch CUDA 12.6 Index"]
    torchaudio_config --> pytorch_index
    
    pytorch_index --> cuda["CUDA 12.6 Support\nfor Linux/Windows"]
```

The configuration explicitly specifies a custom PyTorch package index for CUDA support:

```
[tool.uv.sources]
torch = [
  { index = "pytorch-cu126", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]
torchaudio = [
  { index = "pytorch-cu126", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]

[[tool.uv.index]]
name = "pytorch-cu126"
url = "https://download.pytorch.org/whl/cu126"
explicit = true
```

This ensures that the appropriate CUDA-enabled versions of PyTorch are installed on supported platforms.

Sources: [pyproject.toml:48-59]()

### Dependency Lock File

The `uv.lock` file locks all dependencies to specific versions, ensuring build reproducibility. It contains detailed information about each package:

- Exact version numbers
- Source registries
- File hashes and URLs
- Platform-specific requirements

This comprehensive lock file helps maintain consistent environments across development, testing, and production.

Sources: [uv.lock]()

## Build System Configuration

Dia uses Hatchling as its build backend:

```mermaid
flowchart TD
    pyproject["pyproject.toml"] --> buildsys["Build System Configuration"]
    
    buildsys --> hatchling["requires = ['hatchling']"]
    buildsys --> backend["build-backend = 'hatchling.build'"]
    
    pyproject --> buildtarget["Build Target Configuration"]
    buildtarget --> diagpkg["packages = ['dia']"]
```

Key build configuration settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Build Backend | hatchling | Defines the tool used for building the package |
| Wheel Packages | dia | Specifies which packages to include in the built wheel |

Sources: [pyproject.toml:24-33]()

## Code Quality Tools

The project uses Ruff for linting and code quality enforcement:

```mermaid
flowchart TD
    ruff["Ruff Configuration"] --> ignores["Ignored Rules\nC901, E501, E741, W605"]
    ruff --> select["Selected Categories\nC, E, F, I, W"]
    ruff --> line_len["Line Length\n119 characters"]
    
    ruff --> file_specific["File-Specific Rules"]
    file_specific --> init_py["__init__.py Exceptions\nE402, F401, F403, F811"]
    
    ruff --> isort["Import Sorting\nlines-after-imports = 2"]
```

The Ruff configuration includes:

| Setting | Value | Description |
|---------|-------|-------------|
| Line Length | 119 | Maximum allowed line length |
| Selected Rules | C, E, F, I, W | Enabled rule categories (complexity, errors, F-strings, imports, warnings) |
| Ignored Rules | C901, E501, E741, W605 | Specific rules that are disabled |
| Per-file Rules | Special rules for `__init__.py` files | Allows common import patterns in module initialization files |

Sources: [pyproject.toml:35-47]()

## Version Control Configuration

The `.gitignore` file defines patterns for files that should be excluded from version control:

```mermaid
flowchart TD
    gitignore[".gitignore"] --> categories["Excluded File Categories"]
    
    categories --> py_gen["Python Generated Files\n__pycache__/, *.py[oc], build/, etc."]
    categories --> env["Virtual Environments\n.venv"]
    categories --> app_files["Application Files\n.gradio, *.pth, *.mp3"]
    categories --> cache["Cache Directories\n.ruff_cache, .ipynb_checkpoints"]
    categories --> conf["Configuration\nconfig.json"]
```

Key exclusion categories:

| Category | Patterns | Rationale |
|----------|----------|-----------|
| Python-generated files | `__pycache__/`, `*.py[oc]`, `build/`, `dist/`, `wheels/`, `*.egg-info` | Temporary and build artifacts |
| Virtual environments | `.venv` | Environment-specific dependencies |
| Application files | `.gradio`, `**/*.pth`, `**/*.mp3` (with exception for example prompt) | Runtime-generated and large binary files |
| Cache files | `.ruff_cache`, `.ipynb_checkpoints` | Tool-specific caches |
| Configuration | `config.json` | Local configuration that shouldn't be shared |

Sources: [.gitignore]()

## Development Environment Setup

To set up a development environment for Dia:

1. Ensure Python 3.10 or newer is installed (as specified in `.python-version`)
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Unix/macOS
   # OR
   .venv\Scripts\activate     # On Windows
   ```
3. Install dependencies using UV (recommended) or pip:
   ```bash
   uv pip install -e .
   # OR
   pip install -e .
   ```

This creates an isolated environment with all dependencies installed in editable mode for development.

Sources: [pyproject.toml:6](), [.python-version]()

## Platform Compatibility

Dia is designed to work across multiple platforms with platform-specific configurations:

```mermaid
flowchart TD
    platform["Platform Detection"] --> systems["Supported Systems"]
    
    systems --> linux["Linux"]
    systems --> windows["Windows"]
    systems --> macos["macOS"]
    
    linux --> linux_deps["Linux Dependencies\ntriton >= 3.2.0"]
    windows --> win_deps["Windows Dependencies\ntriton-windows >= 3.2.0.post18"]
    
    linux --> linux_torch["CUDA-enabled PyTorch\n(cu126)"]
    windows --> win_torch["CUDA-enabled PyTorch\n(cu126)"]
```

Platform-specific package handling:
- On Linux and Windows: Uses CUDA-enabled PyTorch from the PyTorch CUDA 12.6 index
- Platform-specific Triton packages for optimized ML operations

Sources: [pyproject.toml:20-21](), [pyproject.toml:48-59]()

---

# Page: License & Legal

# License & Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page outlines the licensing terms governing the Dia text-to-speech system and important legal considerations for users. It covers the terms of use, ethical guidelines, restrictions, and disclaimers associated with using the Dia system.

## License Overview

Dia is released under the Apache License 2.0, a permissive free software license that allows users to use, modify, and distribute the software with certain conditions.

```mermaid
flowchart TD
    subgraph "Dia Repository"
        code["Dia Codebase"]
        model["Dia 1.6B Model"]
        interfaces["User Interfaces"]
    end
    
    subgraph "Apache License 2.0"
        permissions["Permissions:
        - Use
        - Modify
        - Distribute
        - Sublicense"]
        
        conditions["Conditions:
        - Include license
        - State changes
        - Preserve notices"]
        
        limitations["Limitations:
        - No warranty
        - No liability
        - No trademark use"]
    end
    
    code --> permissions
    model --> permissions
    interfaces --> permissions
```

Sources: [README.md:107-107](), [LICENSE:1-201]()

### License Terms

The Apache License 2.0 grants users the following rights:

| Permission | Description |
|------------|-------------|
| Use | You can freely use the software for any purpose |
| Modify | You can modify the software to suit your needs |
| Distribute | You can distribute original or modified versions |
| Sublicense | You can grant licenses to others under the same terms |

However, these permissions come with certain conditions:

1. You must include a copy of the license when redistributing
2. You must indicate any significant changes you've made to the software
3. You must retain all copyright, patent, trademark, and attribution notices
4. You may add your own copyright statement to your modifications

Sources: [LICENSE:66-129]()

## Ethical Guidelines and Restrictions

Dia is a high-fidelity speech generation model with powerful capabilities. To prevent misuse, certain applications are expressly forbidden.

```mermaid
flowchart LR
    subgraph "Dia Usage"
        allowed["Permitted Uses"]
        forbidden["Forbidden Uses"]
    end
    
    allowed --> research["Research & Education"]
    allowed --> creative["Creative Projects"]
    allowed --> assistive["Assistive Technologies"]
    
    forbidden --> identity["Identity Misuse:
    Using without permission to
    impersonate individuals"]
    
    forbidden --> deception["Deceptive Content:
    Creating misleading content
    or fake news"]
    
    forbidden --> harmful["Illegal/Harmful Uses:
    Any activity that causes
    harm or violates laws"]
```

Sources: [README.md:109-117]()

### Prohibited Uses

The following uses of Dia are **strictly forbidden**:

1. **Identity Misuse**: Do not produce audio resembling real individuals without their explicit permission. This includes creating synthetic speech that mimics celebrities, public figures, or private individuals.

2. **Deceptive Content**: Do not use Dia to generate misleading content, such as fake news, fraudulent recordings, or any form of deceptive media intended to mislead others.

3. **Illegal or Malicious Use**: Do not use the model for any activities that violate laws or are intended to cause harm, including but not limited to:
   - Fraud or impersonation
   - Harassment or intimidation
   - Creation of inflammatory or discriminatory content
   - Any use that violates privacy or security laws

Sources: [README.md:111-115]()

## User Responsibilities

By using the Dia system, you acknowledge and agree to:

1. Uphold all relevant legal standards in your jurisdiction
2. Take ethical responsibility for content created with the system
3. Ensure proper attribution when required
4. Comply with the terms of the Apache License 2.0

```mermaid
sequenceDiagram
    actor "User"
    participant "Dia System"
    participant "Legal Framework"
    participant "Ethical Standards"
    
    User->>Dia System: Use software (create speech)
    Dia System->>User: Generate output
    
    User->>Legal Framework: Must comply with laws
    User->>Ethical Standards: Must follow ethical guidelines
    
    Note over User,Ethical Standards: User bears responsibility for content
```

Sources: [README.md:116-117]()

## Disclaimer of Liability

The Dia model and associated code are provided "AS IS" without warranties of any kind. The developers and contributors are not responsible for any misuse of the technology or for any damages that may result from using the software.

This disclaimer applies to:
- Direct, indirect, incidental, or consequential damages
- Loss of data, profits, or goodwill
- Any issues arising from proper or improper use of the software

The full disclaimer terms can be found in sections 7 and 8 of the Apache License 2.0.

Sources: [LICENSE:143-163](), [README.md:116-117]()

## Model Weights and Distribution

The Dia model weights are hosted on Hugging Face under the same Apache 2.0 license. When using, modifying, or redistributing these weights, the same license terms and ethical guidelines apply.

```mermaid
flowchart TD
    dia["Dia System"] --> code["Source Code
    (GitHub)"]
    
    dia --> weights["Model Weights
    (Hugging Face)"]
    
    code --> license["Apache License 2.0"]
    weights --> license
    
    subgraph "User Requirements"
        license --> comply["Comply with License Terms"]
        license --> ethical["Follow Ethical Guidelines"]
        license --> attribution["Provide Attribution"]
    end
```

Sources: [README.md:20-20]()

## Third-Party Components

The Dia system uses several third-party components, including the Descript Audio Codec. When using Dia, you must comply with the licenses of these components as well. The developers acknowledge the influence of several projects in the Acknowledgements section:

- Google TPU Research Cloud program
- SoundStorm
- Parakeet
- Descript Audio Codec
- Hugging Face

Sources: [README.md:131-136]()

## Reporting Misuse

If you observe misuse of the Dia technology that violates the ethical guidelines or license terms, you can report it through the project's Discord server or GitHub repository.

Sources: [README.md:25-25](), [README.md:128-128]()

## Summary of Legal Responsibilities

When using Dia, remember:

1. The system is licensed under Apache License 2.0
2. Certain uses are expressly forbidden
3. You are responsible for how you use the technology
4. The software comes with no warranty or liability
5. You must comply with the licenses of all components

By understanding and following these guidelines, you can use Dia responsibly for research, creative, and educational purposes.

Sources: [README.md:105-117](), [LICENSE:1-201]()