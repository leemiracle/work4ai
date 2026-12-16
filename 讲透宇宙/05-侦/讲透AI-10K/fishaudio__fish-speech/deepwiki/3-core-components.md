<!-- source: DeepWiki mcp.deepwiki.com · repo fishaudio/fish-speech · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fish_speech/models/dac/modded_dac.py](fish_speech/models/dac/modded_dac.py)
- [fish_speech/models/text2semantic/inference.py](fish_speech/models/text2semantic/inference.py)
- [fish_speech/models/text2semantic/llama.py](fish_speech/models/text2semantic/llama.py)
- [inference.ipynb](inference.ipynb)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides an overview of the major model subsystems that comprise the Fish Speech architecture: the DualAR text-to-semantic transformer, the Drama 3 FishOmni backbone, the DAC audio codec, and the text tokenization layers. Each subsystem is introduced at a high level, illustrating how text tokens, semantic codes, and audio waveforms flow through the pipeline. 

For deep technical details, implementation specifics, and configuration parameters, refer to the child pages:
- For DualAR transformer arguments, fast layers, attention mechanisms, and checkpoint remapping, see [Text-to-Semantic Models (DualAR)](#3.1).
- For the Drama 3 FishOmni architecture, mixture-of-experts (MoE), FP8 expert optimizations, and device sharding, see [Drama 3 FishOmni Backbone](#3.2).
- For audio encoding, residual vector quantization (RVQ), and Snake activations, see [Audio Codec (DAC)](#3.3).
- For tokenizers, chat templates, and content sequence structures, see [Text Processing and Tokenization](#3.4).

Sources: [fish_speech/models/text2semantic/llama.py:24-194](), [fish_speech/models/dac/modded_dac.py:18-64]()

## Subsystem Architecture Overview

Fish Speech routes multimodal inputs through specialized neural layers, converting natural text and reference audio into discrete token spaces and finally back into continuous audio streams.

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputText["Input Text & Prompts"]
        RefAudio["Reference Audio"]
    end

    subgraph "Code Entity Space - Text & Tokenization"
        FT["FishTokenizer<br/>(fish_speech/tokenizer.py)"]
        CS["ContentSequence<br/>(fish_speech/content_sequence.py)"]
        CV["Conversation<br/>(fish_speech/conversation.py)"]
    end

    subgraph "Code Entity Space - Text-to-Semantic"
        DualAR["DualARTransformer<br/>(fish_speech/models/text2semantic/llama.py)"]
        Omni["FishOmniModel<br/>(fish_speech/models/text2semantic/fish_omni/model.py)"]
    end

    subgraph "Code Entity Space - Audio Codec"
        DAC["Model / RVQ<br/>(fish_speech/models/dac/modded_dac.py)"]
    end

    InputText --> FT
    RefAudio --> DAC
    FT --> CS
    CS --> CV
    CV --> DualAR
    CV --> Omni
    DualAR --> DAC
    Omni --> DAC
```
**Figure 1**: Bridging natural language and audio spaces to concrete code entities across tokenization, semantic generation, and audio codec subsystems.

Sources: [fish_speech/tokenizer.py:14-58](), [fish_speech/content_sequence.py:24-85](), [fish_speech/models/text2semantic/llama.py:249-270](), [fish_speech/models/dac/modded_dac.py:97-122]()

---

## 3.1 Text-to-Semantic Models (DualAR)

The DualAR architecture employs a two-stage autoregressive strategy: a slow autoregressive layer sequence generates primary semantic token streams, followed by fast layers predicting residual codebook indices in parallel or sequential sub-steps. Configuration classes like `BaseModelArgs`, `NaiveModelArgs`, and `DualARModelArgs` handle hyperparameter initialization and automatic migration of legacy formats such as `fish_qwen3_omni` [fish_speech/models/text2semantic/llama.py:24-188]().

For detailed coverage of `BaseTransformer`, `NaiveTransformer`, `DualARTransformer`, rotary positional embeddings (RoPE), scaled dot-product attention (SDPA), RMS normalization, KV caching, and weight remapping, see [Text-to-Semantic Models (DualAR)](#3.1).

Sources: [fish_speech/models/text2semantic/llama.py:24-194]()

---

## 3.2 Drama 3 FishOmni Backbone

The Drama 3 FishOmni subsystem introduces a unified backbone capable of handling massive scale (such as 35B-A3B models) using advanced Mixture-of-Experts (MoE) towers and FP8 quantization parameters [fish_speech/models/text2semantic/fish_omni/model.py:44-50](). It incorporates specialized chunking logic and multi-GPU device sharding to maintain low-latency streaming inference.

For detailed analysis of `fish_speech/models/text2semantic/fish_omni/` modules (including `model.py`, `backbone.py`, `tower.py`, `moe.py`, `fp8_moe.py`, `layers.py`, and `generate.py`), see [Drama 3 FishOmni Backbone](#3.2).

Sources: [fish_speech/models/text2semantic/fish_omni/model.py:1-60]()

---

## 3.3 Audio Codec (DAC)

The audio codec layer utilizes a modified Descript Audio Codec (DAC) implementation supporting causal convolutions, Snake activation functions (`Snake1d`), and residual vector quantization (`RVQ`) [fish_speech/models/dac/modded_dac.py:10-25](). It maps continuous audio signals into multi-codebook discrete tokens (`VQResult`) and reconstructs high-fidelity output waveforms [fish_speech/models/dac/modded_dac.py:18-26]().

For detailed documentation on encoder/decoder structures, CLI inference scripts, and configuration YAMLs (`modded_dac_vq.yaml`), see [Audio Codec (DAC)](#3.3).

Sources: [fish_speech/models/dac/modded_dac.py:1-112]()

---

## 3.4 Text Processing and Tokenization

The text and tokenization layer manages formatting, string parsing, and structured multimodal representations. `FishTokenizer` wraps tokenization routines while `ContentSequence` manages interleaved text, VQ, and audio parts (`TextPart`, `VQPart`, `AudioPart`) [fish_speech/content_sequence.py:24-85](). Additionally, chat templates in `conversation.py` handle speaker tags and inline natural-language prosody tags [fish_speech/conversation.py:8-42]().

For complete implementation guides on `FishTokenizer`, chat message templates, and inline tag handling, see [Text Processing and Tokenization](#3.4).

Sources: [fish_speech/tokenizer.py:14-58](), [fish_speech/content_sequence.py:24-85](), [fish_speech/conversation.py:8-42]()

---

