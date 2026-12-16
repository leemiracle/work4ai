<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/chatterbox · page 4 T3 Model Architecture · fetched 2026-11-19 -->

# T3 Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chatterbox/models/t3/modules/t3_config.py](src/chatterbox/models/t3/modules/t3_config.py)
- [src/chatterbox/models/t3/t3.py](src/chatterbox/models/t3/t3.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the T3 (Token-to-Token) model, which is the core component responsible for converting text tokens into speech tokens in the Chatterbox TTS system. T3 takes normalized text tokens and conditioning information (speaker embeddings, reference speech tokens) as input and generates a sequence of discrete speech tokens that represent the target utterance.

For detailed information about specific aspects of T3:
- Component-level architecture and forward pass logic: see [T3 Model Overview and Components](#4.1)
- Configuration parameters and hyperparameters: see [T3 Configuration and Hyperparameters](#4.2)
- Inference algorithms and generation strategies: see [T3 Inference and Generation](#4.3)
- Text tokenization and preprocessing: see [Text Processing and Tokenization](#6)
- The downstream S3Gen model that converts speech tokens to audio: see [S3Gen Model Architecture](#5)

**Sources:** [src/chatterbox/models/t3/t3.py:1-49]() , [src/chatterbox/models/t3/modules/t3_config.py:1-42]()

---

## Overview

The T3 model is an autoregressive language model that operates in two discrete token spaces: text tokens and speech tokens. Unlike end-to-end TTS models that directly produce audio, T3 generates an intermediate speech token representation that is subsequently converted to audio waveforms by the S3Gen model.

### Key Characteristics

| Property | Value |
|----------|-------|
| Model Type | Autoregressive Transformer |
| Backbone Architecture | LLaMA or GPT-2 |
| Primary Task | Text Token Sequence → Speech Token Sequence |
| Model Size | 350M - 520M parameters (depending on backbone) |
| Context Window | Text: 2048 tokens, Speech: 4096 tokens |
| Speech Token Rate | 25 Hz (25 tokens per second) |

The T3 model uses pre-trained transformer architectures (LLaMA or GPT-2) as backbones and extends them with:
1. Custom embedding layers for text and speech tokens.
2. A conditioning encoder (`T3CondEnc`) that processes speaker embeddings and reference speech.
3. Separate logit projection heads for text and speech tokens.
4. Position embeddings (learned or relative, depending on backbone).

**Sources:** [src/chatterbox/models/t3/t3.py:40-88]() , [src/chatterbox/models/t3/modules/t3_config.py:4-41]()

---

## T3 Architecture Components

The following diagram illustrates the main components of the T3 model and how they interact during the forward pass:

```mermaid
graph TB
    subgraph Input["Input Data"]
        TextTok["text_tokens<br/>(B, len_text)"]
        SpeechTok["speech_tokens<br/>(B, len_speech)"]
        CondData["T3Cond<br/>speaker_emb<br/>speech_tokens<br/>emotion_adv"]
    end
    
    subgraph Embeddings["Embedding Layers"]
        TextEmb["text_emb<br/>nn.Embedding<br/>(704/2454, dim)"]
        SpeechEmb["speech_emb<br/>nn.Embedding<br/>(8194, dim)"]
        TextPosEmb["text_pos_emb<br/>LearnedPositionEmbeddings"]
        SpeechPosEmb["speech_pos_emb<br/>LearnedPositionEmbeddings"]
    end
    
    subgraph Conditioning["Conditioning Module"]
        CondEnc["T3CondEnc<br/>Processes speaker/reference"]
    end
    
    subgraph Backbone["Transformer Backbone"]
        Tfmr["tfmr<br/>LlamaModel or GPT2Model<br/>(dim=hidden_size)"]
    end
    
    subgraph Projection["Logit Projection Heads"]
        TextHead["text_head<br/>Linear(dim, 704/2454)"]
        SpeechHead["speech_head<br/>Linear(dim, 8194)"]
    end
    
    subgraph Output["Output"]
        TextLogits["text_logits<br/>(B, len_text, vocab_text)"]
        SpeechLogits["speech_logits<br/>(B, len_speech, vocab_speech)"]
    end
    
    TextTok --> TextEmb
    SpeechTok --> SpeechEmb
    CondData --> CondEnc
    
    TextEmb --> TextPosEmb
    SpeechTok --> SpeechEmb
    
    TextPosEmb --> Concat["Concatenate<br/>cond + text + speech"]
    SpeechEmb --> SpeechPosEmb
    SpeechPosEmb --> Concat
    CondEnc --> Concat
    
    Concat --> Tfmr
    
    Tfmr --> Split["Split hidden states<br/>by segment"]
    
    Split --> TextHead
    Split --> SpeechHead
    
    TextHead --> TextLogits
    SpeechHead --> SpeechLogits
```

**Sources:** [src/chatterbox/models/t3/t3.py:50-88]() , [src/chatterbox/models/t3/t3.py:103-131]() , [src/chatterbox/models/t3/t3.py:133-188]()

---

## Token Vocabulary and Special Tokens

T3 operates with two distinct vocabularies for text and speech tokens. The vocabulary sizes differ between English-only and multilingual configurations.

### Vocabulary Sizes

| Model Configuration | Text Vocabulary | Speech Vocabulary |
|---------------------|-----------------|-------------------|
| English-only | 704 | 8194 |
| Multilingual | 2454 | 8194 |

### Special Tokens

The model uses special tokens to mark sequence boundaries:

| Token Type | Token ID | Purpose |
|------------|----------|---------|
| `start_text_token` | 255 | Marks the beginning of text sequence |
| `stop_text_token` | 0 | Marks the end of text sequence |
| `start_speech_token` | 6561 | Marks the beginning of speech sequence |
| `stop_speech_token` | 6562 | Marks the end of speech sequence (EOS) |

The text sequence is always enclosed with BOT (Beginning-of-Text) and EOT (End-of-Text) tokens. During inference, the model autoregressively generates speech tokens starting from `start_speech_token` and stops when it produces `stop_speech_token`.

**Sources:** [src/chatterbox/models/t3/modules/t3_config.py:5-14]() , [src/chatterbox/models/t3/t3.py:34-37]()

---

## Forward Pass Data Flow

The following diagram illustrates how data flows through the T3 model during a forward pass:

```mermaid
flowchart LR
    subgraph Inputs
        Text["text_tokens<br/>(B, T_text)"]
        Speech["speech_tokens<br/>(B, T_speech)"]
        Cond["T3Cond<br/>conditioning data"]
    end
    
    subgraph PrepareEmbeds["prepare_input_embeds()"]
        PrepCond["prepare_conditioning()<br/>→ cond_emb (B, L_cond, dim)"]
        EmbedText["text_emb()<br/>→ text_emb (B, T_text, dim)"]
        EmbedSpeech["speech_emb()<br/>→ speech_emb (B, T_speech, dim)"]
        AddPos["Add position embeddings<br/>(if learned)"]
        ConcatAll["Concatenate along sequence:<br/>[cond | text | speech]"]
    end
    
    subgraph Transformer["Transformer Backbone"]
        TfmrFwd["tfmr.forward()<br/>inputs_embeds → hidden_states<br/>(B, L_cond+T_text+T_speech, dim)"]
    end
    
    subgraph PostProcess["Post-Processing"]
        SpliceText["Splice text segment<br/>from hidden_states"]
        SpliceSpeech["Splice speech segment<br/>from hidden_states"]
        ProjText["text_head()<br/>→ text_logits"]
        ProjSpeech["speech_head()<br/>→ speech_logits"]
    end
    
    subgraph Outputs
        OutText["text_logits<br/>(B, T_text, V_text)"]
        OutSpeech["speech_logits<br/>(B, T_speech, V_speech)"]
    end
    
    Text --> PrepCond
    Speech --> PrepCond
    Cond --> PrepCond
    
    PrepCond --> EmbedText
    EmbedText --> EmbedSpeech
    EmbedSpeech --> AddPos
    AddPos --> ConcatAll
    
    ConcatAll --> TfmrFwd
    
    TfmrFwd --> SpliceText
    TfmrFwd --> SpliceSpeech
    
    SpliceText --> ProjText
    SpliceSpeech --> ProjSpeech
    
    ProjText --> OutText
    ProjSpeech --> OutSpeech
```

The key insight is that T3 processes conditioning, text, and speech tokens as a single concatenated sequence through the transformer. The model then splits the output hidden states back into text and speech segments based on sequence lengths before projecting to vocabulary logits.

**Sources:** [src/chatterbox/models/t3/t3.py:103-131]() , [src/chatterbox/models/t3/t3.py:133-188]()

---

## Transformer Backbone Selection

The T3 model supports two transformer architectures as backbones, selected via the `llama_config_name` parameter:

```mermaid
graph LR
    subgraph T3Model["T3 Model"]
        ConfigName["llama_config_name<br/>e.g. 'Llama_520M'"]
    end
    
    subgraph Selection["Backbone Selection"]
        CheckType{"model_type?"}
    end
    
    subgraph Llama["LLaMA Path"]
        LlamaCfg["LlamaConfig"]
        LlamaModel["LlamaModel<br/>Rotary Position Embeddings"]
    end
    
    subgraph GPT2["GPT-2 Path"]
        GPT2Cfg["GPT2Config"]
        GPT2Model["GPT2Model<br/>Absolute Position Embeddings"]
    end
    
    ConfigName --> CheckType
    CheckType -->|"gpt2"| GPT2Cfg
    CheckType -->|"llama"| LlamaCfg
    
    GPT2Cfg --> GPT2Model
    LlamaCfg --> LlamaModel
    
    GPT2Model --> BackboneOut["self.tfmr"]
    LlamaModel --> BackboneOut
```

### Backbone Differences

| Aspect | LLaMA | GPT-2 |
|--------|-------|-------|
| Position Encoding | RoPE (Rotary) | Absolute |
| Custom Position Embeddings | Added on top of RoPE | Replaces default |
| Speech Head Bias | `bias=False` | `bias=True` |
| CFG Zero Conditioning | Applied manually | Not applied |

The choice of backbone affects how position embeddings are handled. LLaMA uses relative position embeddings (RoPE) built into the attention mechanism, so custom learned position embeddings are added on top. GPT-2 uses absolute position embeddings that are replaced entirely by the custom `LearnedPositionEmbeddings`.

**Sources:** [src/chatterbox/models/t3/t3.py:56-86]()

---

## Model Configurations: English vs Multilingual

The T3 model supports two primary configurations optimized for different use cases:

### Configuration Comparison

| Parameter | English-only | Multilingual |
|-----------|--------------|--------------|
| Text Vocabulary Size | 704 | 2454 |
| Speech Vocabulary Size | 8194 | 8194 |
| Max Text Tokens | 2048 | 2048 |
| Max Speech Tokens | 4096 | 4096 |
| Tokenizer | `EnTokenizer` | `MTLTokenizer` |
| Alignment Analysis | Disabled | `AlignmentStreamAnalyzer` |

### Configuration Detection

The configuration automatically detects whether it is multilingual based on vocabulary size:

```python
@property
def is_multilingual(self):
    return self.text_tokens_dict_size == 2454
```

During inference, multilingual models enable the `AlignmentStreamAnalyzer` to perform cross-attention analysis between generated speech tokens and input text tokens. This helps prevent common multilingual generation issues like token repetition and misalignment.

### Creating Configurations

Two factory methods create the appropriate configuration:

- `T3Config.english_only()` - Creates configuration with 704 text tokens.
- `T3Config.multilingual()` - Creates configuration with 2454 text tokens.

**Sources:** [src/chatterbox/models/t3/modules/t3_config.py:29-41]() , [src/chatterbox/models/t3/t3.py:279-288]()

---

## Conditioning Encoder

The `T3CondEnc` module processes all conditioning information before it is fed to the transformer backbone. Conditioning provides speaker identity and reference speech context.

### Conditioning Data Structure

The `T3Cond` dataclass contains:

| Field | Type | Purpose |
|-------|------|---------|
| `speaker_emb` | Tensor (B, 256) | Speaker embedding from VoiceEncoder |
| `cond_prompt_speech_tokens` | Tensor (B, L) | Reference speech tokens (16kHz, 25Hz) |
| `emotion_adv` | Tensor (B, 8) | Emotion adversarial features (optional) |

### Conditioning Flow

```mermaid
flowchart TB
    subgraph CondInput["T3Cond Input"]
        SpeakerEmb["speaker_emb<br/>(B, 256)"]
        RefTokens["cond_prompt_speech_tokens<br/>(B, prompt_len)"]
        Emotion["emotion_adv<br/>(B, 8)"]
    end
    
    subgraph PrepCond["prepare_conditioning()"]
        EmbedRef["Embed reference tokens<br/>speech_emb()"]
        AddPosRef["Add position embeddings<br/>(if Llama)"]
        PassToEnc["Pass to T3CondEnc"]
    end
    
    subgraph CondEnc["T3CondEnc"]
        Process["Process speaker_emb<br/>Combine with ref tokens<br/>Apply resampler (optional)"]
    end
    
    subgraph Output["Output"]
        CondEmb["cond_emb<br/>(B, len_cond, dim)"]
    end
    
    SpeakerEmb --> PassToEnc
    RefTokens --> EmbedRef
    Emotion --> PassToEnc
    
    EmbedRef --> AddPosRef
    AddPosRef --> PassToEnc
    
    PassToEnc --> Process
    Process --> CondEmb
```

The conditioning encoder outputs a fixed-length embedding sequence that is prepended to the text and speech token embeddings before being fed to the transformer.

**Sources:** [src/chatterbox/models/t3/t3.py:93-101]() , [src/chatterbox/models/t3/modules/t3_config.py:20-23]()

---

## Inference Overview

The T3 model provides two inference methods for different use cases:

### Inference Method Comparison

| Method | Use Case | CFG Support | Alignment Analysis | Speed Optimization |
|--------|----------|-------------|--------------------|--------------------|
| `inference()` | Standard generation, multilingual | Yes (0.5) | Yes (multilingual only) | KV caching |
| `inference_turbo()` | Low-latency, English-only | No | No | Minimal overhead |

### Standard Inference (`inference()`)

The standard inference method implements:
- Classifier-Free Guidance (CFG) with configurable weight.
- `AlignmentStreamAnalyzer` for multilingual models to prevent misalignment.
- Custom sampling with temperature, top-p, min-p, and repetition penalty.
- KV cache for efficient autoregressive generation.

This method is used by `ChatterboxTTS` and `ChatterboxMultilingualTTS`.

### Turbo Inference (`inference_turbo()`)

The turbo inference method provides:
- Simplified generation without CFG overhead.
- Direct transformer forward passes without HuggingFace backend wrapper.
- Optimized for single-speaker, English-only scenarios.

This method is used by `ChatterboxTurboTTS`.

For detailed documentation of inference algorithms and generation strategies, see [T3 Inference and Generation](#4.3).

**Sources:** [src/chatterbox/models/t3/t3.py:226-412]() , [src/chatterbox/models/t3/t3.py:414-490]()

---

## Key Classes and File Structure

The T3 implementation is organized across multiple files:

| Class/Module | File Path | Purpose |
|--------------|-----------|---------|
| `T3` | [src/chatterbox/models/t3/t3.py:40-491]() | Main model implementation |
| `T3Config` | [src/chatterbox/models/t3/modules/t3_config.py:4-42]() | Configuration dataclass |
| `T3CondEnc` | [src/chatterbox/models/t3/t3.py:23]() | Conditioning encoder module |
| `T3Cond` | [src/chatterbox/models/t3/t3.py:23]() | Conditioning data structure |
| `LearnedPositionEmbeddings` | [src/chatterbox/models/t3/t3.py:21]() | Custom position embeddings |
| `T3HuggingfaceBackend` | [src/chatterbox/models/t3/t3.py:26]() | HF-compatible inference wrapper |
| `AlignmentStreamAnalyzer` | [src/chatterbox/models/t3/t3.py:27]() | Multilingual alignment analysis |

### Core Method Summary

| Method | Purpose |
|--------|---------|
| `forward()` | Training forward pass, computes logits for all positions. |
| `loss()` | Computes cross-entropy loss for training. |
| `inference()` | Standard autoregressive generation with CFG. |
| `inference_turbo()` | Optimized generation for low latency. |
| `prepare_conditioning()` | Processes T3Cond into conditioning embeddings. |
| `prepare_input_embeds()` | Creates concatenated input embeddings. |

**Sources:** [src/chatterbox/models/t3/t3.py:1-491]() , [src/chatterbox/models/t3/modules/t3_config.py:1-42]()

---

