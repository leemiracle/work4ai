# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_ar.md](docs/README_ar.md)
- [docs/README_es.md](docs/README_es.md)
- [docs/README_ja.md](docs/README_ja.md)
- [docs/README_zh.md](docs/README_zh.md)

</details>



This document provides a high-level introduction to IndexTTS, an emotionally expressive, duration-controlled autoregressive zero-shot text-to-speech system. It covers the system's purpose, architecture evolution from v1.5 to v2.5, and major components.

For detailed information about specific subsystems, see:
- [Features and Capabilities](#1.1) — Detail the key features of IndexTTS2/2.5: emotion control (4 methods), duration control, zero-shot TTS, multi-language support (ZH, EN, JA, ES, AR), pronunciation annotation syntax, and disentanglement of speaker identity from emotion.
- [System Architecture](#1.2) — Explain the overall architecture: text processing → GPT → semantic codec → S2Mel → vocoder pipeline, showing how components interact across v2 and v2.5.
- [IndexTTS v1.5 vs IndexTTS2 vs IndexTTS2.5](#1.3) — Compare the legacy v1.5 system with v2 and v2.5, explaining architectural improvements, emotion control additions, semantic processing enhancements, multilingual expansion, and RTF improvements across versions.

**Sources:** [README.md:1-22](), [docs/README_zh.md:1-21]()

## What is IndexTTS?

IndexTTS is an industrial-level zero-shot text-to-speech system that clones a voice from a single reference audio clip [README.md:8-18](). The system is designed for high controllability and efficiency, allowing users to manipulate emotional nuances and speaking speed without specialized training for each voice.

The current release supports three major generations:
- **IndexTTS v1.5** (Legacy): Improved stability and English performance over the initial release [README.md:45-45]().
- **IndexTTS-2**: Introduced precise synthesis duration control and highly expressive emotional speech synthesis via multiple input modalities [README.md:41-44]().
- **IndexTTS-2.5** (Latest): Expands language support to Chinese, English, Japanese, Spanish, and Arabic, featuring faster inference and improved pronunciation controllability [README.md:18-22]().

**Sources:** [README.md:8-46](), [docs/README_zh.md:36-46]()

## System Architecture Overview

IndexTTS follows a multi-stage pipeline that transforms text and reference audio into high-fidelity speech. It bridges the "Natural Language Space" (text and emotion descriptions) to "Code Entity Space" (GPT latents and Mel codes).

### High-Level Component Flow
The diagram below illustrates the relationship between input modalities and core code entities within the v2/v2.5 pipeline.

```mermaid
graph TB
    subgraph "Input_Space"
        Text["Text Input"]
        SpkAudio["Speaker Prompt (Audio)"]
        EmoInput["Emotion Input (Text/Audio/Vector)"]
    end
    
    subgraph "Text_Processing"
        Normalizer["TextNormalizer (indextts/text/normalizer.py)"]
        Tokenizer["TextTokenizer (indextts/text/tokenizer.py)"]
    end
    
    subgraph "Feature_Extraction"
        W2V["w2v-bert-2.0 (indextts/models/semantic_codec.py)"]
        Codec["SemanticCodec (indextts/models/semantic_codec.py)"]
        StyleExt["CAMPPlus Style Extraction"]
    end
    
    subgraph "Neural_Generation"
        GPT["UnifiedVoice GPT (indextts/models/model_v2_5.py)"]
        S2Mel["S2Mel DiT (indextts/models/s2mel.py)"]
        Vocoder["BigVGAN (indextts/models/bigvgan/model.py)"]
    end
    
    Text --> Normalizer --> Tokenizer --> GPT
    SpkAudio --> W2V --> Codec --> GPT
    SpkAudio --> StyleExt --> S2Mel
    EmoInput --> GPT
    
    GPT --> S2Mel --> Vocoder --> Audio["Generated Waveform"]
```

**Sources:** [README.md:18-22](), [indextts/infer_v2.py:212-225](), [indextts/infer_v2_5.py:201-206]()

## IndexTTS Evolution

### IndexTTS v1.5 (Legacy)
Focuses on basic zero-shot cloning with improved stability in English [README.md:45-45](). It utilizes the `IndexTTS` class in `indextts/infer.py`.

### IndexTTS-2
Introduced the first autoregressive TTS model with precise synthesis duration control [README.md:42-43](). It supports 4 emotion control modalities and utilizes a disentangled architecture where speaker identity is separated from emotional expression [README.md:44-44]().

### IndexTTS-2.5 (Current)
The latest version significantly expands the feature set:
- **Multilingual Support**: Adds Japanese, Spanish, and Arabic [README.md:19-20]().
- **Speed Control**: Speaking speed control via `duration_factor` (0.5x–2.0x) [README.md:40-40]().
- **Performance**: Faster inference speeds compared to IndexTTS-2 while maintaining timbre-emotion disentanglement [README.md:21-22]().
- **Deployment**: Production support via vLLM [README.md:41-41]().

For a side-by-side comparison, see [IndexTTS v1.5 vs IndexTTS2 vs IndexTTS2.5](#1.3).

**Sources:** [README.md:18-47](), [docs/README_zh.md:36-46]()

## Core Components Mapping

The system logic is distributed across several key modules. This mapping connects system concepts to specific code entities.

| Concept | Implementation Entity | File Path |
| :--- | :--- | :--- |
| **Inference Engine (v2.5)** | `IndexTTS2` (v2.5 logic) | [indextts/infer_v2_5.py]() |
| **Inference Engine (v2)** | `IndexTTS2` | [indextts/infer_v2.py]() |
| **Inference Engine (v1.5)** | `IndexTTS` | [indextts/infer.py]() |
| **Acoustic Model (v2.5)** | `UnifiedVoice` | [indextts/models/model_v2_5.py]() |
| **Mel Synthesis** | `S2Mel` | [indextts/models/s2mel.py]() |
| **Vocoder** | `BigVGAN` | [indextts/models/bigvgan/model.py]() |
| **Emotion Processing** | `QwenEmotion` | [indextts/models/qwen_emotion.py]() |
| **Semantic Extraction** | `SemanticCodec` | [indextts/models/semantic_codec.py]() |

**Sources:** [indextts/infer_v2.py:212-214](), [indextts/infer_v2_5.py:201-203](), [README.md:121-145]()

## Entry Points and Interfaces

Users can interact with the system through three distinct interfaces, managed via the `uv` package manager [README.md:79-89]().

1.  **Web UI**: Gradio-based interface supporting all versions. Launched via `uv run webui.py` [README.md:163-166]().
2.  **CLI**: Command-line tool for synthesis and batch processing. Entry points include `indextts/cli.py` and `indextts/cli_v2.py`.
3.  **Python API**: Programmatic access via `IndexTTS2` or `IndexTTS` classes [README.md:210-213]().

```mermaid
graph LR
    subgraph "Interface_Layer"
        Web["webui.py"]
        CLI["cli_v2.py"]
        API["Python API"]
    end
    
    subgraph "Logic_Layer"
        V25["indextts/infer_v2_5.py"]
        V2["indextts/infer_v2.py"]
        V1["indextts/infer.py"]
    end
    
    Web --> V25
    Web --> V2
    CLI --> V25
    API --> V25
    API --> V1
```

**Sources:** [README.md:161-213](), [docs/README_zh.md:157-213]()

## Performance and Optimization

IndexTTS supports several acceleration technologies to reduce latency:
- **BF16/FP16 Inference**: Significantly reduces VRAM usage and speeds up inference with minimal quality loss [README.md:179-180]().
- **DeepSpeed**: Optional integration for throughput acceleration [README.md:108-109]().
- **CUDA Kernels**: Optimized BigVGAN kernels for waveform synthesis [README.md:213-213]().
- **TensorRT**: A high-performance backend (Faster IndexTTS-2) for production serving.

**Sources:** [README.md:105-117](), [docs/README_zh.md:171-185]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_zh.md](docs/README_zh.md)
- [examples/cases.jsonl](examples/cases.jsonl)
- [indextts/utils/presets.py](indextts/utils/presets.py)
- [tools/i18n/locale/en_US.json](tools/i18n/locale/en_US.json)
- [tools/i18n/locale/zh_CN.json](tools/i18n/locale/zh_CN.json)

</details>



This document details the key technical features of IndexTTS2 and IndexTTS-2.5, focusing on its advancements in emotion control, duration adaptation, zero-shot synthesis, and architectural disentanglement. IndexTTS-2.5 represents the latest evolution, expanding language support and introducing explicit speed control.

## Core TTS Capabilities

IndexTTS-2.5 provides state-of-the-art zero-shot text-to-speech synthesis, allowing for high-fidelity speaker cloning and natural prosody reproduction.

### Zero-Shot Speech Synthesis
The system replicates a target voice using a short reference audio clip. This is achieved by extracting speaker embeddings that condition the GPT-based acoustic model.

*   **IndexTTS2.5 Class**: The primary entry point for the latest inference pipeline [indextts/infer_v2_5.py:326-340]().
*   **Speaker Cloning**: Uses a speaker audio prompt (`prompt_audio`) to extract identity features without requiring fine-tuning [indextts/infer_v2_5.py:328]().
*   **Zero-Shot Performance**: Capable of cloning timbre from a single reference while maintaining cross-lingual capabilities [README.md:37-38]().

### Multi-Language Support
IndexTTS-2.5 supports five major languages: Chinese (ZH), English (EN), Japanese (JA), Spanish (ES), and Arabic (AR) [README.md:19-20]().

*   **Text Normalization**: Employs language-specific frontends to handle pinyin, CMU phonemes, and Japanese Kana [README.md:20-22]().
*   **Language Detection**: The inference pipeline automatically detects or accepts language tags to route text to the appropriate normalizer [indextts/infer_v2_5.py:388-390]().
*   **Pronunciation Control**: Advanced syntax allows users to annotate specific pronunciations for technical terms or names [README.md:21-22]().

Sources: [README.md:18-22](), [README.md:37-40](), [indextts/infer_v2_5.py:326-340]()

---

## Emotion Control System

IndexTTS-2/2.5 achieves a breakthrough in emotional expressiveness through a decoupled architecture that separates timbre from emotional tone.

### 4 Methods of Emotion Control
Users can influence the emotional output through four distinct modalities, managed via the `emo_mode` parameter [examples/cases.jsonl:1-14]().

| Mode | Name | Description | Key Parameters |
| :--- | :--- | :--- | :--- |
| 0 | **Auto/Default** | Extracts emotion naturally from the speaker prompt or script. | `prompt_audio` |
| 1 | **Reference Audio** | Uses a specific audio file to provide the emotional "style". | `emo_audio`, `emo_weight` |
| 2 | **8D Vector** | Manual control via an 8-dimensional emotion matrix. | `emo_vec_0` to `emo_vec_7` |
| 3 | **Text Description** | Natural language prompts (e.g., "extremely sad"). | `emo_text` |

### Emotion Control Data Flow
The following diagram illustrates how different emotion inputs are processed and fused into the GPT generation stage.

**Diagram: Emotion Input Processing and Fusion**
```mermaid
graph TD
    subgraph "Natural Language & User Input"
        UserText["Target Script Text"]
        UserEmoText["'Extremely Sad' (emo_text)"]
        UserEmoVec["8D Vector (emo_vec_*)"]
        UserEmoAudio["Style Reference (emo_audio)"]
    end

    subgraph "Code Entity Space: Feature Extraction"
        Qwen["QwenEmotion Model<br/>(LLM-based text-to-emo)"]
        EmoExtractor["MelSpectrogramFeatures<br/>(indextts.utils.feature_extractors)"]
        VecNorm["normalize_emo_vec<br/>(Sum constraint < 1.5)"]
    end

    subgraph "Code Entity Space: Inference Core"
        GPT["UnifiedVoice GPT<br/>(indextts.gpt.model_v2_5.UnifiedVoice)"]
        InferV25["IndexTTS2_5.infer()<br/>(indextts/infer_v2_5.py)"]
    end

    UserEmoText --> Qwen
    UserEmoAudio --> EmoExtractor
    UserEmoVec --> VecNorm
    
    Qwen --> InferV25
    EmoExtractor --> InferV25
    VecNorm --> InferV25
    UserText --> InferV25

    InferV25 --> GPT
    GPT --> Output["Semantic Codes"]
```
Sources: [indextts/infer_v2_5.py:380-450](), [examples/cases.jsonl:10-14](), [tools/i18n/locale/en_US.json:11-22]()

---

## Duration and Speed Control

IndexTTS-2.5 introduces explicit speaking speed control while maintaining the timing accuracy of the autoregressive model [README.md:40]().

### Duration Factor
Users can adjust the `duration_factor` to speed up or slow down speech without affecting pitch or quality.
*   **Range**: 0.5x to 2.0x of the original duration [README.md:40]().
*   **Implementation**: Controlled via the `duration_factor` argument in the `infer` method [indextts/infer_v2_5.py:339]().

### Length Regulation
The system utilizes a `Length Regulator` within the S2Mel component to convert GPT semantic codes into mel-spectrograms with specific temporal characteristics [indextts/infer_v2_5.py:460-480]().

Sources: [README.md:39-40](), [indextts/infer_v2_5.py:339](), [tools/i18n/locale/en_US.json:23-26]()

---

## Disentanglement of Speaker and Emotion

A core architectural feature is the ability to independently control timbre and emotion. This prevents the "leakage" of speaker identity into the emotional style.

**Diagram: Speaker-Emotion Disentanglement Flow**
```mermaid
graph LR
    subgraph "Input Modalities"
        SPK_IN["Speaker Prompt<br/>(prompt_audio)"]
        EMO_IN["Style Source<br/>(emo_audio / emo_vec / emo_text)"]
    end

    subgraph "Feature Disentanglement"
        SpkEnc["CAMPPlus Style Extractor<br/>(indextts.utils.feature_extractors)"]
        EmoEnc["Emotion Feature Extractor<br/>(W2V-BERT / Qwen)"]
    end

    subgraph "Fusion & Synthesis"
        Fusion["Alpha Blending<br/>(emo_weight)"]
        GPT["UnifiedVoice GPT<br/>(model_v2_5.py)"]
        S2Mel["S2Mel Component<br/>(DiT + CFM)"]
    end

    SPK_IN --> SpkEnc
    EMO_IN --> EmoEnc
    
    SpkEnc --> Fusion
    EmoEnc --> Fusion
    
    Fusion --> GPT
    GPT --> S2Mel
    S2Mel --> Waveform["Final Audio"]
```

### Technical Benefits
*   **Timbre Preservation**: The target speaker's voice remains recognizable even under extreme emotional states [README.md:38]().
*   **Cross-Lingual Consistency**: Emotion and timbre can be transferred across different languages (e.g., using a Chinese speaker prompt for English text) [README.md:38]().

Sources: [README.md:37-38](), [indextts/infer_v2_5.py:380-420](), [indextts/utils/presets.py:4-7]()

---

## Performance and Optimization

IndexTTS-2.5 is optimized for industrial-level efficiency and deployment.

### Acceleration Features
*   **BF16/FP16 Inference**: Supports half-precision (BF16 for v2.5, FP16 for v2) to reduce VRAM and increase speed [README.md:171-179]().
*   **vLLM Support**: Production deployment is supported via vLLM recipes [README.md:41]().
*   **Caching System**: The inference pipeline includes a `Caching System` for speaker and emotion features to speed up batch processing [indextts/infer_v2_5.py:326-330]().

### Text Segmentation and Presets
*   **Hierarchical Splitting**: Splits text based on punctuation to ensure natural pauses, with a configurable `max_text_tokens_per_segment` (recommended 80-200) [tools/i18n/locale/en_US.json:33-36]().
*   **Preset Management**: The `indextts/utils/presets.py` utility allows saving and loading complex configurations (voice, emotion, parameters) for consistent results [indextts/utils/presets.py:81-86]().

Sources: [README.md:41](), [README.md:179-182](), [indextts/utils/presets.py:1-7](), [tools/i18n/locale/en_US.json:33-40]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)

</details>



This document describes the overall system architecture of IndexTTS, focusing on the data flow through the text-to-speech pipeline and how major components interact. IndexTTS is an emotionally expressive, duration-controlled autoregressive zero-shot text-to-speech system that has evolved from a mel-code generation pipeline (v1.5) to a semantic-aware architecture (v2 and v2.5).

## Overview

IndexTTS is a multi-stage autoregressive text-to-speech system that transforms text and audio prompts into synthesized speech. The architecture consists of primary processing layers that execute sequentially, with advanced emotion and speaker identity disentanglement in the newer versions.

The system supports three main inference iterations:
- **IndexTTS v1.5** (legacy): Simpler pipeline implemented in `IndexTTS` class [indextts/infer.py:27-133]().
- **IndexTTS2** (v2): Enhanced pipeline with emotion control and semantic processing using `MaskGCT` [indextts/infer_v2.py:38-204]().
- **IndexTTS2.5** (v2.5): Further optimized pipeline featuring `EnhancedCodec`, multilingual G2P, and low-VRAM management [indextts/infer_v2_5.py:75-230]().

## Core Processing Pipeline

The following diagram shows the complete data flow through IndexTTS2/2.5, mapping natural language concepts to concrete code components:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        TextInput["Text Input<br/>(str)"]
        AudioPrompt["Speaker Audio Prompt<br/>(wav file)"]
        EmoPrompt["Emotion Prompt<br/>(optional wav/vector/text)"]
    end
    
    subgraph TextProc["Text Processing Layer"]
        TextNormalizer["TextNormalizer<br/>indextts.utils.front"]
        TextTokenizer["TextTokenizer / get_tokenizer<br/>indextts.utils.tokenizer"]
        JAG2P["JapaneseG2PProcessor<br/>indextts.utils.ja_g2p"]
        NeMoTN["nemo_text_normalize<br/>indextts.utils.nemo_tn"]
        Segmenter["split_segments_by_token()<br/>indextts.utils.front"]
        
        TextNormalizer --> TextTokenizer
        TextTokenizer --> JAG2P
        JAG2P --> NeMoTN
        NeMoTN --> Segmenter
    end
    
    subgraph AudioProc["Audio Feature Extraction"]
        AudioLoad["librosa.load() / torchaudio.load()"]
        MelGen["mel_spectrogram()<br/>indextts.s2mel.modules.audio"]
        SemanticFeat["SeamlessM4TFeatureExtractor"]
        W2VBert["w2v-bert-2.0<br/>facebook/w2v-bert-2.0"]
        
        subgraph Codecs["Semantic Codec Selection"]
            MaskGCT["MaskGCT semantic_codec<br/>(v2)"]
            EnhancedCodec["EnhancedCodec<br/>(v2.5)"]
        end
        
        AudioLoad --> MelGen
        AudioLoad --> SemanticFeat
        SemanticFeat --> W2VBert
        W2VBert --> Codecs
    end
    
    subgraph EmotionSys["Emotion Control"]
        QwenEmo["QwenEmotion<br/>indextts.infer_v2.QwenEmotion"]
        EmoMatrix["Emotion Matrix<br/>feat2.pt (8 categories)"]
        CAMPPlus["CAMPPlus<br/>indextts.s2mel.modules.campplus"]
        AlphaBlend["Alpha Blending<br/>emo_alpha parameter"]
        
        QwenEmo --> AlphaBlend
        EmoMatrix --> AlphaBlend
        CAMPPlus --> AlphaBlend
    end
    
    subgraph GPTLayer["GPT Generation Layer"]
        UnifiedVoice["UnifiedVoice<br/>indextts.gpt.model_v2"]
        CondEncoder["ConformerEncoder +<br/>PerceiverResampler"]
        GPT2Model["GPT2Model<br/>24 layers, 20 heads<br/>1280 dimensions"]
        GPT2Infer["GPT2InferenceModel<br/>KV-cache / DeepSpeed"]
        MelCodeGen["Mel Code Generation<br/>8192 vocab + start/stop"]
        
        UnifiedVoice --> CondEncoder
        CondEncoder --> GPT2Model
        GPT2Model --> GPT2Infer
        GPT2Infer --> MelCodeGen
    end
    
    subgraph S2MelLayer["S2Mel Synthesis"]
        DiT["Diffusion Transformer<br/>13 layers, 8 heads"]
        StyleEnc["Style Encoder<br/>192 dimensions"]
        LenReg["Length Regulator<br/>512 channels"]
        WaveNet["WaveNet Final Layer<br/>8 layers, kernel_size 5"]
        MelSpec["Mel Spectrogram<br/>80 bands, 22kHz"]
        
        DiT --> WaveNet
        StyleEnc --> DiT
        LenReg --> DiT
        WaveNet --> MelSpec
    end
    
    subgraph VocoderLayer["Vocoder Layer"]
        BigVGAN["BigVGAN v2<br/>indextts.s2mel.modules.bigvgan"]
        Waveform["Audio Waveform<br/>24kHz int16"]
        
        BigVGAN --> Waveform
    end
    
    TextInput --> TextNormalizer
    AudioPrompt --> AudioLoad
    EmoPrompt --> QwenEmo
    
    MelGen --> CondEncoder
    AlphaBlend --> CondEncoder
    
    Segmenter --> GPT2Model
    Codecs --> GPT2Model
    
    MelCodeGen --> DiT
    Codecs --> LenReg
    CAMPPlus --> StyleEnc
    
    MelSpec --> BigVGAN
```

**Sources:** [indextts/infer_v2.py:38-204](), [indextts/infer_v2_5.py:75-230](), [indextts/gpt/model_v2.py:1-100]()

## Text Processing Layer

The text processing layer handles multilingual input normalization and tokenization. In v2.5, this is expanded to include specific Japanese G2P and NeMo-based normalization for Spanish and Arabic.

| Component | Class/Function | Location | Purpose |
|-----------|---------------|----------|---------|
| Normalizer | `TextNormalizer` | `indextts.utils.front` | Language detection and primary normalization [indextts/infer_v2.py:23]() |
| Tokenizer | `get_tokenizer` | `indextts.utils.tokenizer` | Multilingual BPE tokenization (ZH, EN, JA, ES, AR) [indextts/infer_v2_5.py:24]() |
| Japanese G2P | `JapaneseG2PProcessor` | `indextts.utils.ja_g2p` | Handles Japanese phoneme conversion [indextts/infer_v2_5.py:25]() |
| NeMo TN | `nemo_text_normalize` | `indextts.utils.nemo_tn` | Multilingual text normalization for ES and AR [indextts/infer_v2_5.py:26]() |
| Annotator | `apply_pronunciation_annotations` | `indextts/infer_v2_5.py` | Processes `<text\|pronunciation>` syntax [indextts/infer_v2_5.py:52-72]() |

**Sources:** [indextts/infer_v2_5.py:23-72](), [indextts/infer_v2.py:115-128]()

## GPT-Based Generation Layer

The GPT layer is the core acoustic model that generates mel-spectrogram codes autoregressively. The architecture is based on `UnifiedVoice`, a GPT-2 variant with custom conditioning mechanisms.

```mermaid
graph TB
    subgraph Inputs["Input Preparation"]
        SpeakerMel["Speaker Mel Spectrogram<br/>(b, 100, frames)"]
        EmoCond["Emotion Conditioning<br/>(b, 100, frames)"]
        TextTokens["Text Token IDs<br/>(b, text_len)"]
        SemanticCodes["Semantic Codes<br/>(b, semantic_len)"]
    end
    
    subgraph Conditioning["Conditioning Encoders"]
        ConfEnc["ConformerEncoder<br/>input_size: 100<br/>output_size: 512<br/>num_blocks: 6"]
        Perceiver["PerceiverResampler<br/>num_latents: 32<br/>dim: 1280"]
        CondLatent["Conditioning Latent<br/>(b, 32, 1280)"]
        
        ConfEnc --> Perceiver
        Perceiver --> CondLatent
    end
    
    subgraph Embeddings["Embedding Layers"]
        TextEmb["text_embedding<br/>nn.Embedding(12000, 1280)"]
        MelEmb["mel_embedding<br/>nn.Embedding(8194, 1280)"]
        
        TextEmb --> Combined["Combined Embeddings"]
        MelEmb --> Combined
    end
    
    subgraph Transformer["GPT-2 Transformer"]
        GPT2["GPT2Model<br/>n_layer: 24<br/>n_head: 20<br/>n_embd: 1280"]
        KVCache["KV Cache<br/>past_key_values"]
        MelHead["mel_head<br/>Linear(1280, 8194)"]
        
        GPT2 --> KVCache
        KVCache --> MelHead
    end
    
    subgraph Optimization["Inference Optimization"]
        DeepSpeed["DeepSpeed Integration<br/>use_deepspeed: bool"]
        Accel["AccelInferenceEngine<br/>use_accel: bool"]
        FP16_BF16["FP16/BF16 Inference<br/>dtype: torch.float16/bfloat16"]
    end
    
    SpeakerMel --> ConfEnc
    EmoCond --> ConfEnc
    TextTokens --> TextEmb
    SemanticCodes --> Combined
    
    CondLatent --> Combined
    Combined --> GPT2
    
    MelHead --> MelCodes
```

### Key GPT Components

**UnifiedVoice Model** [indextts/gpt/model_v2.py]():
- Main model class inheriting from `nn.Module`.
- Contains all embedding layers, conditioning encoders, and the GPT-2 backbone.
- v2.5 introduces `spk_cond_mode="campplus"` for improved identity conditioning [indextts/infer_v2_5.py:138]().

**GPT2InferenceModel** [indextts/gpt/model_v2.py:46-185]():
- Optimized for inference with `KV-cache` support.
- Manages `cached_mel_emb` to avoid recomputing conditioning latents during autoregressive steps [indextts/gpt/model_v2.py:88-90]().

**Sources:** [indextts/infer_v2.py:80-102](), [indextts/infer_v2_5.py:138-155](), [indextts/gpt/model_v2.py:46-185]()

## Semantic Processing Layer

IndexTTS2 and v2.5 use semantic feature extraction to improve speech quality and prosody.

| Component | Model/Class | Purpose |
|-----------|------------|---------|
| Feature Extractor | `SeamlessM4TFeatureExtractor` | Extracts audio features for w2v-bert-2.0 [indextts/infer_v2.py:129]() |
| Semantic Model | `Wav2Vec2BertModel` | Generates semantic representations [indextts/infer_v2.py:130]() |
| v2 Semantic Codec | `MaskGCT` | Quantizes features to discrete codes [indextts/infer_v2.py:137]() |
| v2.5 Semantic Codec | `EnhancedCodec` | Improved quantizer with `VocosBackbone` and `ResidualVQ` [indextts/codec/models.py:29-132]() |
| Style Encoder | `CAMPPlus` | Extracts speaker style features [indextts/infer_v2.py:168]() |

**EnhancedCodec** [indextts/codec/models.py]():
- Features a `VocosBackbone` for both encoding and decoding [indextts/codec/models.py:101-120]().
- Uses `ResidualVQ` with a codebook size of 8192 [indextts/codec/models.py:122-132]().
- Supports downsampling/upsampling with a `downsample_scale` (typically 2) [indextts/codec/models.py:93-99]().

**Sources:** [indextts/infer_v2.py:129-168](), [indextts/codec/models.py:29-228]()

## S2Mel Synthesis Layer

The S2Mel component converts GPT-generated mel codes into continuous mel-spectrograms using a Diffusion Transformer (DiT) architecture.

**Key S2Mel Components**:
- **MyModel**: Wrapper for the S2Mel component [indextts/infer_v2.py:145]().
- **Diffusion Transformer (DiT)**: 13 layers, 8 heads, 512 hidden dimension.
- **Length Regulator**: Aligns semantic code length to target mel-spectrogram length.
- **WaveNet Final Layer**: 8 layers with kernel size 5 for spectrogram refinement.
- **Cache Setup**: `cfm.estimator.setup_caches` is used to pre-allocate memory for inference [indextts/infer_v2.py:155]().

**Sources:** [indextts/infer_v2.py:144-155](), [indextts/infer_v2_5.py:186-197]()

## Vocoder Layer

The vocoder converts mel-spectrograms into audio waveforms.

| Component | Class/Function | Location |
|-----------|---------------|----------|
| Vocoder | `bigvgan` | `indextts.s2mel.modules.bigvgan` |
| CUDA Kernel | `activation1d.anti_alias_activation_cuda` | Custom fused activation CUDA kernel for BigVGAN [indextts/infer_v2.py:119-121]() |
| Sample Rate | 24kHz | Final output audio sampling rate [indextts/infer_v2.py:167]() |

**Sources:** [indextts/infer_v2.py:107-125, 162-167](), [indextts/infer_v2_5.py:157-176]()

## Emotion Control Architecture

IndexTTS2/2.5 features a sophisticated emotion control system that disentangles speaker identity from emotional expression.

### Emotion Control Methods
1. **Audio Reference**: Extracts emotion from `emo_audio_prompt` using CAMPPlus.
2. **8D Vector**: Direct input of 8 emotion dimensions (happy, angry, sad, afraid, disgusted, melancholic, surprised, calm).
3. **Text Description**: Uses `QwenEmotion` to convert natural language descriptions into emotion vectors [indextts/infer_v2.py:92]().
4. **Auto Extraction**: Automatically extracts emotion from the synthesis script using the LLM.

### Conditioning Fusion
- **Alpha Blending**: Parameter `emo_alpha` controls the intensity of the emotion vector.
- **Normalization**: `normalize_emo_vec` ensures emotion vectors are scaled appropriately before being fed to the Conformer encoder.

**Sources:** [indextts/infer_v2.py:92, 249-265](), [indextts/infer_v2_5.py:132-136]()

---

# Page: IndexTTS v1.5 vs IndexTTS2 vs IndexTTS2.5

# IndexTTS v1.5 vs IndexTTS2 vs IndexTTS2.5

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [archive/README_INDEXTTS_2.md](archive/README_INDEXTTS_2.md)
- [docs/README2.5_ZH.md](docs/README2.5_ZH.md)
- [docs/README_ar.md](docs/README_ar.md)
- [docs/README_es.md](docs/README_es.md)
- [docs/README_ja.md](docs/README_ja.md)
- [docs/README_zh.md](docs/README_zh.md)

</details>



This page provides a technical comparison between IndexTTS v1.5 (legacy), IndexTTS2, and the current IndexTTS2.5. It focuses on architectural improvements, emotion control additions, semantic processing enhancements, multilingual expansion, and RTF (Real-Time Factor) improvements across versions.

For general system architecture information, see [1.2](). For details on using emotion control features, see [4.7]() and [5.1](). For semantic processing specifics, see [4.8]().

---

## Architecture Evolution

The evolution from v1.5 to v2.5 represents a transition from a simple GPT-to-Vocoder pipeline to a sophisticated semantic-conditioned flow-matching system.

### High-Level Comparison Diagram

```mermaid
graph TB
    subgraph v15["IndexTTS v1.5 (indextts/infer.py)"]
        v1_input["Audio Prompt<br/>+ Text Input"]
        v1_mel["MelSpectrogramFeatures"]
        v1_gpt["UnifiedVoice GPT<br/>gpt.model"]
        v1_voc["BigVGAN Vocoder<br/>24kHz"]
        
        v1_input --> v1_mel
        v1_mel --> v1_gpt
        v1_gpt --> v1_voc
    end
    
    subgraph v2["IndexTTS2 (indextts/infer_v2.py)"]
        v2_input["Spk/Emo Audio<br/>+ Text"]
        v2_semantic["w2v-bert-2.0<br/>semantic_codec"]
        v2_emo["QwenEmotion<br/>8D Matrix"]
        v2_gpt["UnifiedVoice GPT<br/>gpt.model_v2"]
        v2_s2mel["S2Mel (DiT + CFM)"]
        v2_voc["BigVGAN Vocoder<br/>22.05kHz"]
        
        v2_input --> v2_semantic
        v2_input --> v2_emo
        v2_semantic --> v2_gpt
        v2_emo --> v2_gpt
        v2_gpt --> v2_s2mel
        v2_s2mel --> v2_voc
    end

    subgraph v25["IndexTTS2.5 (indextts/infer_v2_5.py)"]
        v25_input["Multilingual Text<br/>(ZH, EN, JA, ES, AR)"]
        v25_gpt["UnifiedVoice GPT<br/>gpt.model_v2_5"]
        v25_speed["Duration Control<br/>duration_factor"]
        v25_accel["AccelInferenceEngine<br/>CUDA Graph/KVCache"]
        
        v25_input --> v25_gpt
        v25_gpt --> v25_speed
        v25_speed --> v25_accel
    end
    
    v15 -.evolution.-> v2
    v2 -.optimization.-> v25
```

**Sources:** [indextts/infer.py:27-132](), [indextts/infer_v2.py:38-209](), [indextts/infer_v2_5.py:45-220](), [README.md:18-22]()

---

## Version Feature Comparison

| Feature | IndexTTS v1.5 | IndexTTS2 | IndexTTS2.5 |
| :--- | :---: | :---: | :---: |
| **Primary Class** | `IndexTTS` | `IndexTTS2` | `IndexTTS2_5` |
| **Inference Script** | `infer.py` | `infer_v2.py` | `infer_v2_5.py` |
| **Languages** | ZH, EN | ZH, EN | ZH, EN, JA, ES, AR |
| **Emotion Control** | Fixed to Prompt | 4 Modalities (8D) | 4 Modalities + Disentanglement |
| **Duration Control** | None | Token-based (Disabled) | `duration_factor` (0.5x-2.0x) |
| **Sampling Rate** | 24,000 Hz | 22,050 Hz | 22,050 Hz |
| **Optimization** | Simple Cache | DeepSpeed / Compile | AccelEngine / vLLM Support |

**Sources:** [README.md:35-48](), [indextts/infer_v2_5.py:45-100](), [docs/README_zh.md:36-40]()

---

## Technical Improvements in v2.5

### 1. Multilingual Expansion
IndexTTS2.5 expanded support to Japanese, Spanish, and Arabic. This involved integrating new G2P processors and normalization logic:
- **Japanese:** Uses `fugashi` and `JapaneseG2PProcessor`.
- **Spanish/Arabic:** Uses `NeMo`-based multilingual normalization.
- **Pronunciation:** Improved controllability for Chinese Pinyin, English CMU phonemes, and Japanese Kana via annotation syntax.

**Sources:** [README.md:18-22](), [docs/README_zh.md:38-39]()

### 2. Duration Control
Version 2.5 introduces explicit speaking speed control.
- **Implementation:** The `duration_factor` parameter in `IndexTTS2_5.infer()` allows scaling the synthesis duration from 0.5x to 2.0x.
- **Mechanism:** This is achieved through the `duration_factor` being passed to the S2Mel component's length regulator.

**Sources:** [README.md:40-41](), [indextts/infer_v2_5.py:386-390]()

### 3. RTF and Inference Optimization
IndexTTS2.5 focuses on production-level performance:
- **AccelInferenceEngine:** Introduced in `indextts/accel/`, providing CUDA graph capture and replay for GPT blocks to minimize CPU overhead.
- **KVCacheManager:** Optimized paged attention-style memory management for autoregressive generation.
- **vLLM Support:** v2.5 is compatible with production deployment via vLLM recipes.

**Sources:** [README.md:41](), [indextts/infer_v2_5.py:85-110]()

---

## Model Components Comparison

### IndexTTS2 vs v2.5 GPT Architecture
While both versions use the `UnifiedVoice` GPT architecture, v2.5 introduces `model_v2_5.py` with updated weights for multilingual support and improved stability.

```mermaid
graph LR
    subgraph gpt_v2["GPT v2 (model_v2.py)"]
        v2_layers["Transformer Layers"]
        v2_heads["Multi-head Attention"]
    end
    
    subgraph gpt_v25["GPT v2.5 (model_v2_5.py)"]
        v25_layers["Optimized Layers"]
        v25_heads["Flash Attention"]
        v25_lang["Multilingual Embeddings"]
    end
    
    v2_layers -.refinement.-> v25_layers
```

**Sources:** [indextts/infer_v2.py:85-102](), [indextts/infer_v2_5.py:90-115]()

### S2Mel and Vocoder
The S2Mel (Speech-to-Mel) component remains the bridge between GPT codes and the BigVGAN vocoder across v2 and v2.5.
- **S2Mel:** Uses Diffusion Transformer (DiT) with Conditional Flow Matching (CFM).
- **Vocoder:** BigVGAN v2 with alias-free activation functions for high-fidelity 22kHz output.

**Sources:** [indextts/infer_v2.py:130-150](), [indextts/infer_v2_5.py:140-165]()

---

## API and Usage Changes

### Inference Signature (v2.5)
The `IndexTTS2_5.infer()` method adds the `duration_factor` and expanded `lang` options:

```python
# IndexTTS2.5 Signature
def infer(
    self,
    spk_audio_prompt,
    text,
    lang="ZH", # Support for ZH, EN, JA, ES, AR
    duration_factor=1.0, # New speed control
    emo_audio_prompt=None,
    emo_alpha=1.0,
    emo_vector=None,
    use_emo_text=False,
    # ... other v2 parameters
)
```

**Sources:** [indextts/infer_v2_5.py:375-410]()

### Comparison of Real-Time Factor (RTF)
IndexTTS2.5 achieves a lower RTF (faster inference) compared to IndexTTS2 through:
1. **FP16/BF16 Inference:** Native support in v2.5 pipelines.
2. **Kernel Optimization:** Improved CUDA kernels for the BigVGAN vocoder and S2Mel component.
3. **Graph Acceleration:** Use of `use_accel=True` to bypass Python interpreter overhead during GPT generation.

**Sources:** [README.md:21-22](), [docs/README_zh.md:171-182]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_v2.py](tests/test_v2.py)
- [uv.lock](uv.lock)

</details>



This page guides you through the installation, environment setup, and initial execution of IndexTTS. It provides a high-level overview of the requirements and the process to get your first synthesis running.

For deep dives into specific areas, refer to the child pages:
*   **[Installation and Environment Setup](#2.1)**: Detailed steps for `uv`, virtual environments, and platform-specific drivers.
*   **[Model Download and Checkpoints](#2.2)**: How to acquire the weights for GPT, S2Mel, and the Vocoder.
*   **[Configuration Files](#2.3)**: Understanding `config.yaml` parameters and CLI `config.toml`.
*   **[Build System and Dependencies](#2.4)**: Technical details on `pyproject.toml` and CUDA compilation.

## Quick Start Overview

The setup process is centered around the `uv` package manager to ensure reproducible environments and high-speed dependency resolution.

### System Requirements & Platform Support

IndexTTS supports Linux, Windows, and macOS. The build system dynamically selects dependencies based on the host platform.

| Feature | Linux | Windows | macOS |
| :--- | :--- | :--- | :--- |
| **Acceleration** | CUDA 12.8+ | CUDA 12.8+ | MPS / CPU |
| **Text Processing** | `WeTextProcessing` | `wetext` | `wetext` |
| **Optimization** | `deepspeed`, `flash-attn` | `flash-attn` (via triton-windows) | Standard |
| **PyTorch Index** | `pytorch-cuda` | `pytorch-cuda` | Default PyPI |

Sources: [pyproject.toml:65-68](), [pyproject.toml:75-86](), [pyproject.toml:127-142]()

### Setup Workflow

The following diagram maps the setup process to the primary code entities and tools involved.

```mermaid
graph TD
    subgraph "Preparation"
        Git["git clone"]
        UV["Install uv"]
    end

    subgraph "Environment [pyproject.toml]"
        Sync["uv sync --all-extras"]
        Venv[".venv created"]
    end

    subgraph "Models [indextts/utils/model_download.py]"
        Ensure["ensure_models_available()"]
        HF["HuggingFace Hub"]
        MS["ModelScope Hub"]
    end

    subgraph "Execution [Entry Points]"
        WebUI["uv run webui.py"]
        CLI["indextts2 (cli_v2.py)"]
        API["indextts.infer_v2_5.IndexTTS2"]
    end

    Git --> UV
    UV --> Sync
    Sync --> Venv
    Venv --> Ensure
    Ensure -- "Network Detect" --> HF
    Ensure -- "Proxy Needed" --> MS
    HF --> WebUI
    MS --> CLI
    HF --> API
```
Sources: [pyproject.toml:107-108](), [indextts/utils/model_download.py:154-170](), [indextts/utils/network_detection.py:1-10]()

## Installation and Environment Setup

We strictly recommend using the `uv` package manager. It handles complex CUDA-specific dependency resolution automatically via `tool.uv.sources` [pyproject.toml:123-135]().

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/index-tts/index-tts.git && cd index-tts
    ```
2.  **Sync Dependencies**:
    ```bash
    uv sync --all-extras
    ```
    This command reads `pyproject.toml` and creates a `.venv` with all necessary packages, including optional extras like `webui`, `deepspeed`, and `accel` [pyproject.toml:70-91]().

For detailed troubleshooting on Windows or Linux CUDA toolkit requirements, see [Installation and Environment Setup](#2.1).

Sources: [pyproject.toml:26-68](), [pyproject.toml:70-91]()

## Model Download and Checkpoints

IndexTTS requires several pre-trained components. The system includes an automated download utility `ensure_models_available()` that manages auxiliary models like `w2v-bert-2.0`, `campplus`, and `BigVGAN` [indextts/utils/model_download.py:154-169]().

### Automated Model Management
The system detects your network environment and automatically switches between HuggingFace and ModelScope [indextts/utils/model_download.py:20-24]().
*   **Auxiliary Models**: Downloaded to `{model_dir}/hf_cache/` [indextts/utils/model_download.py:170]().
*   **Main Checkpoints**: `gpt.pth`, `s2mel.pth`, and `config.yaml` should be placed in the `checkpoints/` (v2) or `checkpoints_25/` (v2.5) directories.

For manual download links and checkpoint verification, see [Model Download and Checkpoints](#2.2).

Sources: [indextts/utils/model_download.py:27-33](), [indextts/utils/model_download.py:83-86](), [tests/test_v2.py:17-21]()

## Running Your First Synthesis

Once the environment is set up and models are downloaded, you can run the system through three primary interfaces.

### 1. Web Interface (Recommended for Testing)
Launch the Gradio-based UI to experiment with emotion controls:
```bash
uv run webui.py
```
Sources: [pyproject.toml:72-74]()

### 2. Command Line Interface
Use the `indextts2` entry point for the latest version:
```bash
uv run indextts2 --text "Hello, this is IndexTTS." --spk_audio examples/voice_01.wav --out output.wav
```
Sources: [pyproject.toml:108]()

### 3. Python API
Integrate the system programmatically using the `IndexTTS2` class from `infer_v2_5.py` for version 2.5.

```python
from indextts.infer_v2_5 import IndexTTS2

# Initialize the engine (automatically handles auxiliary models)
tts = IndexTTS2(cfg_path="checkpoints_25/config.yaml", model_dir="checkpoints_25")

# Synthesize audio with emotion control
tts.infer(
    spk_audio_prompt='examples/voice_01.wav', 
    text="Hello world!", 
    output_path="output.wav",
    emo_mode=3  # Auto-emotion from text
)
```
Sources: [indextts/infer_v2_5.py:53-60](), [tests/test_v2.py:48-58]()

## Configuration Overview

The system behavior is governed by `config.yaml`. This file defines the architecture of the neural components and the inference pipeline.

| Section | Key Responsibilities |
| :--- | :--- |
| `gpt` | Defines Transformer layers, heads, and conditioning modules [indextts/utils/checkpoint.py:22-35](). |
| `s2mel` | Configures the Diffusion Transformer (DiT) and WaveNet final layers. |
| `semantic_codec` | Manages the codebook and ResidualVQ parameters. |
| `vocoder` | Points to the BigVGAN v2 configuration and weights. |

For a full parameter reference, see [Configuration Files](#2.3).

Sources: [indextts/utils/checkpoint.py:22-35](), [indextts/utils/model_download.py:89-104]()

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [assets/IndexTTS2.mp4](assets/IndexTTS2.mp4)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the complete installation process for IndexTTS, including environment prerequisites, dependency management, platform-specific configurations, and model checkpoint downloads. The installation uses the `uv` package manager for reliable dependency resolution and virtual environment management.

For information about configuration files and model parameters after installation, see **2.3 Configuration Files**. For details about the build system architecture, see **2.4 Build System and Dependencies**. For model checkpoint details, see **2.2 Model Download and Checkpoints**.

---

## Prerequisites

IndexTTS requires specific tools and system configurations before installation can begin.

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| `git` | Latest stable | Repository cloning |
| `git-lfs` | Latest stable | Large file handling for checkpoints |
| Python | 3.10 | Runtime environment (specified in `.python-version`) |
| CUDA Toolkit | 12.8+ | GPU acceleration (Linux/Windows only) |

The Python version requirement is specified in `requires-python = ">=3.10,<3.12"` [pyproject.toml:25-25]() and targeted at `3.11.13` [.python-version:1-1]().

### Platform Requirements

**Linux/Windows**: NVIDIA GPU with CUDA Toolkit 12.8 or newer for GPU acceleration. PyTorch will be installed with CUDA support from the `pytorch-cuda` index defined in [pyproject.toml:137-143]().

**macOS**: CPU or MPS (Metal Performance Shaders) for Apple Silicon. CUDA is not available on macOS, so PyTorch is installed from standard PyPI.

**Git-LFS**: Must be enabled for the current user account. Large model files (checkpoints) are tracked via Git-LFS and will not download correctly without proper configuration.

**Sources**: [pyproject.toml:25-25](), [pyproject.toml:123-144](), [.python-version:1-1]()

---

## Installation Workflow

The following diagram illustrates the installation flow from repository cloning to environment verification.

**Installation Pipeline**
```mermaid
flowchart TB
    Start["Start Installation"]
    
    CheckGit{"git and<br/>git-lfs installed?"}
    InstallGit["Install git and git-lfs<br/>from official sources"]
    EnableLFS["Run: git lfs install"]
    
    CloneRepo["git clone https://github.com/index-tts/index-tts.git<br/>cd index-tts<br/>git lfs pull"]
    
    CheckUV{"uv package<br/>manager installed?"}
    InstallUV["pip install -U uv"]
    
    SyncDeps["uv sync --all-extras"]
    
    CheckPlatform{"Platform?"}
    LinuxWin["Linux/Windows:<br/>PyTorch with CUDA 12.8<br/>from pytorch-cuda index"]
    MacOS["macOS:<br/>PyTorch with CPU/MPS<br/>from standard PyPI"]
    
    CheckOptional{"Install<br/>optional features?"}
    AllExtras["--all-extras<br/>(webui + deepspeed + accel + torch_compile)"]
    SelectExtras["--extra webui<br/>or --extra accel"]
    NoExtras["Base installation only"]
    
    VenvCreated[".venv directory created<br/>Dependencies installed"]
    
    DownloadModels["Download model checkpoints<br/>via huggingface-cli or modelscope"]
    
    Verify["Run: uv run tools/gpu_check.py<br/>to verify GPU acceleration"]
    
    Complete["Installation Complete"]
    
    Start --> CheckGit
    CheckGit -->|No| InstallGit
    CheckGit -->|Yes| EnableLFS
    InstallGit --> EnableLFS
    EnableLFS --> CloneRepo
    
    CloneRepo --> CheckUV
    CheckUV -->|No| InstallUV
    CheckUV -->|Yes| CheckPlatform
    InstallUV --> CheckPlatform
    
    CheckPlatform -->|Linux/Win| LinuxWin
    CheckPlatform -->|Mac| MacOS
    
    LinuxWin --> CheckOptional
    MacOS --> CheckOptional
    
    CheckOptional -->|All| AllExtras
    CheckOptional -->|Selective| SelectExtras
    CheckOptional -->|None| NoExtras
    
    AllExtras --> SyncDeps
    SelectExtras --> SyncDeps
    NoExtras --> SyncDeps
    
    SyncDeps --> VenvCreated
    VenvCreated --> DownloadModels
    DownloadModels --> Verify
    Verify --> Complete
```

**Sources**: [pyproject.toml:1-144](), [uv.lock:1-14]()

---

## Step 1: Repository Setup

Clone the IndexTTS repository and enable Git-LFS for large file handling:

```bash
# Enable Git-LFS for the current user
git lfs install

# Clone repository
git clone https://github.com/index-tts/index-tts.git
cd index-tts

# Download large files (model checkpoints)
git lfs pull
```

The repository contains large binary files tracked by Git-LFS. The `git lfs pull` command downloads these files after cloning.

---

## Step 2: UV Package Manager Installation

IndexTTS **requires** the `uv` package manager. Other tools (`pip`, `conda`) are not supported for environment setup because they may result in incorrect dependency versions or missing GPU acceleration.

### Installing UV

**Quick Method** (via pip):
```bash
pip install -U uv
```

### Why UV is Required

The `uv` package manager provides:
- **Deterministic builds**: `uv.lock` [uv.lock:1-14]() ensures reproducible installations across environments.
- **Platform-aware resolution**: Automatically selects CUDA-enabled PyTorch on Linux/Windows via `tool.uv.sources` [pyproject.toml:123-135]().
- **Isolated environments**: Creates project-specific `.venv` directories based on `.python-version` [ .python-version:1-1]().
- **Build-Time Dependency Management**: Handles complex build requirements for extensions like `flash-attn` and `deepspeed` [pyproject.toml:116-121]().

**Sources**: [pyproject.toml:116-144](), [uv.lock:1-14](), [.python-version:1-1]()

---

## Step 3: Dependency Installation

The `uv sync` command creates a virtual environment in `.venv/` and installs all dependencies with locked versions from `uv.lock`.

### Basic Installation

```bash
uv sync --all-extras
```

This installs:
- Core dependencies from [pyproject.toml:26-68]().
- Optional `webui` extra (Gradio) from [pyproject.toml:72-74]().
- Optional `deepspeed` extra from [pyproject.toml:76-78]().
- Optional `accel` extra (Flash Attention) from [pyproject.toml:81-86]().
- Optional `torch_compile` extra from [pyproject.toml:89-91]().

### Selective Installation

If you don't need all features, install specific extras:

```bash
# Base + WebUI only
uv sync --extra webui

# Base + Acceleration (Flash Attention)
uv sync --extra accel

# Base installation only (no extras)
uv sync
```

**Sources**: [pyproject.toml:70-94](), [pyproject.toml:26-68]()

---

## Platform-Specific Dependency Resolution

The dependency resolution behavior varies by platform, controlled by markers in `pyproject.toml`.

**Platform Dependency Mapping**
```mermaid
flowchart LR
    subgraph "Platform Detection"
        SysPlatform["sys_platform marker"]
    end
    
    subgraph "Linux / Windows"
        LinuxWinPyTorch["torch/torchaudio<br/>index: pytorch-cuda"]
        LinuxWinCUDA["Requires CUDA 12.8+"]
        TritonWin["triton-windows<br/>(if win32)"]
    end
    
    subgraph "macOS"
        MacPyTorch["torch/torchaudio<br/>index: PyPI (Standard)"]
        MacDevice["CPU / MPS"]
    end

    subgraph "Text Normalization Logic"
        LinuxText["WeTextProcessing<br/>(sys_platform == 'linux')"]
        OtherText["wetext>=0.0.9<br/>(sys_platform != 'linux')"]
    end
    
    SysPlatform -->|linux/win32| LinuxWinPyTorch
    SysPlatform -->|darwin| MacPyTorch
    
    LinuxWinPyTorch --> LinuxWinCUDA
    SysPlatform -->|win32| TritonWin
    
    SysPlatform -->|linux| LinuxText
    SysPlatform -->|win32/darwin| OtherText
```

### PyTorch Source Selection

[pyproject.toml:123-135]() defines conditional sources for PyTorch packages:

```toml
[tool.uv.sources]
torch = [
  { index = "pytorch-cuda", marker = "sys_platform == 'linux' or sys_platform == 'win32'" },
]
```

The `pytorch-cuda` index points to `https://download.pytorch.org/whl/cu128` [pyproject.toml:141-141](), providing PyTorch binaries compiled for CUDA 12.8.

### Text Processing Library Selection

Platform-specific text normalization libraries are handled via environment markers [pyproject.toml:66-67]():

- **Linux**: `WeTextProcessing`
- **Windows/macOS**: `wetext>=0.0.9`

**Sources**: [pyproject.toml:66-67](), [pyproject.toml:123-144]()

---

## Optional Extras and Acceleration

IndexTTS provides several optional dependency groups for enhanced performance or functionality.

### WebUI (Gradio Interface)
Installs `gradio==5.45.0` [pyproject.toml:73-73]() for the web-based user interface. This is required for running the interactive demo.

### DeepSpeed (Inference Acceleration)
Installs `deepspeed==0.17.1` [pyproject.toml:77-77](). During installation, `uv` ensures DeepSpeed matches the runtime PyTorch version [pyproject.toml:120-120]().

### Accel (Flash Attention)
Installs `flash-attn==2.8.3.post1` [pyproject.toml:82-82]() and required NVIDIA runtimes [pyproject.toml:83-84](). On Windows, this also pulls in `triton-windows` [pyproject.toml:85-85]().

### Torch Compile
Installs dependencies required for `torch.compile` support in the S2Mel component, specifically `triton-windows` on the Windows platform [pyproject.toml:90-90]().

**Sources**: [pyproject.toml:70-91](), [pyproject.toml:116-121]()

---

## Environment Verification

### GPU Acceleration Check
Use the provided utility script to verify PyTorch GPU detection and CUDA compatibility:

```bash
uv run tools/gpu_check.py
```

### Virtual Environment Structure
After successful installation, the project structure will include:

| Component | Path | Description |
|-----------|------|-------------|
| **Virtual Env** | `.venv/` | Isolated Python environment managed by `uv`. |
| **Lockfile** | `uv.lock` | Deterministic dependency graph [uv.lock:1-14](). |
| **Project Config** | `pyproject.toml` | Main configuration for dependencies and build [pyproject.toml:1-114](). |
| **CLI Entrypoint** | `indextts2` | Primary CLI entry point [pyproject.toml:108-108](). |
| **Legacy Entrypoint**| `indextts` | Entry point for v1.5 legacy system [pyproject.toml:107-107](). |

**Sources**: [pyproject.toml:105-108](), [uv.lock:1-14]()

---

## Core Dependencies Overview

### Deep Learning and Transformers
The system relies on `torch==2.8.*` [pyproject.toml:57-57]() and `transformers==4.52.1` [pyproject.toml:61-61](). `accelerate==1.8.1` [pyproject.toml:31-31]() is used for multi-GPU handling and model optimization.

### Audio and Text Processing
- **Audio**: `librosa==0.10.2.post1` [pyproject.toml:43-43]() and `descript-audiotools==0.7.2` [pyproject.toml:34-34]().
- **Text**: `jieba==0.42.1` [pyproject.toml:40-40]() for Chinese segmentation, `g2p-en==2.1.0` [pyproject.toml:39-39]() for English phonemes, and `fugashi` [pyproject.toml:37-37]() for Japanese.

**Sources**: [pyproject.toml:26-68]()

---

# Page: Model Download and Checkpoints

# Model Download and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [checkpoints/pinyin.vocab](checkpoints/pinyin.vocab)
- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_v2.py](tests/test_v2.py)

</details>



This page describes the automated and manual processes for obtaining pre-trained model weights for IndexTTS, explains the checkpoint file structure, and details the implementation of the network-aware download system.

---

## Overview

IndexTTS requires several categories of model files to function: primary checkpoints (GPT, S2Mel), auxiliary feature extractors (w2v-bert, CAMPPlus), and the vocoder (BigVGAN). The system implements a robust download utility in `indextts/utils/model_download.py` that automatically detects the network environment and switches between HuggingFace Hub and ModelScope mirrors.

**Key features of the download system:**
- **Network Detection**: Automatically detects if a proxy is needed to access HuggingFace [indextts/utils/model_download.py:20-24]().
- **Mirror Fallback**: Attempts ModelScope SDK first, then falls back to `hf-mirror.com` if necessary [indextts/utils/model_download.py:41-65]().
- **Cache Management**: Migrates files from standard HuggingFace cache layouts to a flat local layout in `{model_dir}/hf_cache/` to ensure offline stability [indextts/utils/model_download.py:154-170]().

---

## Download Flow and Mirror Logic

The system uses a lazy-loading strategy to determine the best download source. The function `_get_using_modelscope()` triggers a network check via `need_proxy()` [indextts/utils/model_download.py:20-24]().

### Download Priority Logic

```mermaid
graph TD
    subgraph "Entry Point"
        Start["ensure_models_available()"]
    end

    subgraph "Detection"
        Detect["_get_using_modelscope()"]
        ProxyCheck["need_proxy()"]
    end

    subgraph "Download Strategy"
        MS["ModelScope Strategy"]
        HF["HuggingFace Strategy"]
        
        MS_SDK["modelscope.hub.file_download"]
        HF_Mirror["hf-mirror.com fallback"]
        HF_Hub["huggingface_hub.hf_hub_download"]
    end

    subgraph "Local Storage"
        FlatCache["{model_dir}/hf_cache/"]
    end

    Start --> Detect
    Detect --> ProxyCheck
    
    ProxyCheck -- "True (CN Network)" --> MS
    ProxyCheck -- "False (Global)" --> HF
    
    MS --> MS_SDK
    MS_SDK -- "Failure" --> HF_Mirror
    HF -- "Standard" --> HF_Hub
    
    MS_SDK --> FlatCache
    HF_Mirror --> FlatCache
    HF_Hub --> FlatCache
```

**Diagram: Automated Download and Mirror Selection Flow**
This diagram illustrates the logic within `indextts/utils/model_download.py` for selecting the optimal download source based on connectivity.

**Sources:** [indextts/utils/model_download.py:20-80](), [indextts/utils/network_detection.py:1-20]()

---

## Checkpoint File Inventory

IndexTTS2 and 2.5 checkpoints are organized into primary weights and auxiliary models.

### Primary Checkpoints
These are typically downloaded manually via CLI tools or automatically via `ensure_config_available()` [indextts/utils/model_download.py:89-104]().

| File Name | Role | Source Repo |
|-----------|------|-------------|
| `gpt.pth` | GPT acoustic model weights | `IndexTeam/IndexTTS-2.5` |
| `s2mel.pth` | S2Mel flow-matching weights | `IndexTeam/IndexTTS-2.5` |
| `wav2vec2bert_stats.pt` | Normalization statistics | `IndexTeam/IndexTTS-2.5` |
| `feat1.pt` | Speaker matrix (CAMPPlus) | `IndexTeam/IndexTTS-2.5` |
| `feat2.pt` | Emotion matrix | `IndexTeam/IndexTTS-2.5` |

### Auxiliary Models (Auto-Downloaded)
The `ensure_models_available()` function ensures these are present in `{model_dir}/hf_cache/` before inference starts [indextts/utils/model_download.py:154-169]().

| Code Identifier | Repo ID (HF) | Repo ID (ModelScope) |
|-----------------|--------------|----------------------|
| `w2v_bert` | `facebook/w2v-bert-2.0` | `AI-ModelScope/w2v-bert-2.0` |
| `campplus` | `funasr/campplus` | `iic/speech_campplus_sv_zh-cn_16k-common` |
| `bigvgan` | `nvidia/bigvgan_v2_22khz_80band_256x` | N/A (uses mirror) |
| `semantic_codec`| `amphion/MaskGCT` | N/A (uses mirror) |

**Sources:** [indextts/utils/model_download.py:26-33](), [indextts/utils/model_download.py:170-185]()

---

## Checkpoint Loading Implementation

The loading of `.pth` files is handled by `load_checkpoint` in `indextts/utils/checkpoint.py`. This utility provides flexibility for different state dict formats and automatically attempts to load associated `.yaml` metadata if it exists [indextts/utils/checkpoint.py:22-35]().

```mermaid
graph LR
    subgraph "Code Entities"
        Infer["IndexTTS2 (infer_v2.py)"]
        LoadFunc["load_checkpoint()"]
        TorchLoad["torch.load()"]
    end

    subgraph "Filesystem Assets"
        PTH["model.pth"]
        YAML["model.yaml (optional)"]
    end

    Infer -->|"calls"| LoadFunc
    LoadFunc -->|"invokes"| TorchLoad
    TorchLoad -->|"reads"| PTH
    LoadFunc -->|"looks for"| YAML
    
    LoadFunc -->|"returns"| ConfigDict["Metadata Config"]
    LoadFunc -->|"populates"| ModelObj["torch.nn.Module"]
```

**Diagram: Checkpoint Loading Architecture**
Shows the relationship between the inference classes and the `load_checkpoint` utility.

**Sources:** [indextts/utils/checkpoint.py:22-36](), [indextts/infer_v2.py:32-38]()

---

## Verification and Testing

The codebase includes comprehensive tests to verify download reachability and cache integrity without requiring a GPU.

### Reachability Tests
The test `test_model_download_reachable` in `tests/test_v2.py` iterates through all auxiliary models to verify that the download URLs (HuggingFace or Mirror) are active and returning valid binary data [tests/test_v2.py:73-84]().

### Cache Integrity Tests
`test_legacy_cache_compatibility` ensures that the `ensure_models_available` function correctly identifies existing files and skips redundant downloads, preserving bandwidth and local storage [tests/test_v2.py:98-141]().

### Manual Verification CLI
Users can verify their local installation using the CLI:
```bash
indextts2 check --model_dir checkpoints
```
This triggers the `ensure_models_available` routine and reports missing assets.

**Sources:** [tests/test_v2.py:62-142](), [indextts/utils/model_download.py:154-169]()

---

## Configuration and Metadata

Checkpoints are closely coupled with `config.yaml`. The `ensure_config_available` function specifically checks for this file and downloads it from the version-specific repository (e.g., `IndexTeam/IndexTTS-2.5`) if missing [indextts/utils/model_download.py:89-104]().

| Version | Repository Mapping |
|---------|--------------------|
| "2" | `IndexTeam/IndexTTS-2` |
| "2.5" | `IndexTeam/IndexTTS-2.5` |

**Sources:** [indextts/utils/model_download.py:83-86]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_tests/test_cli_v2_batch.py](cli_tests/test_cli_v2_batch.py)
- [cli_tests/test_cli_v2_check.py](cli_tests/test_cli_v2_check.py)
- [cli_tests/test_cli_v2_config.py](cli_tests/test_cli_v2_config.py)
- [indextts/cli_v2.py](indextts/cli_v2.py)
- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_v2.py](tests/test_v2.py)

</details>



This document describes the structure and parameters of the `config.yaml` configuration file used by IndexTTS, as well as the persistent CLI configuration system (`config.toml`). The `config.yaml` file centralizes all model architecture parameters, dataset settings, and checkpoint locations.

---

## Configuration File Overview

IndexTTS uses a single YAML configuration file located at `checkpoints/config.yaml` to define all model parameters and settings. This file is version-controlled and must be present for both training and inference operations.

**File Location:** `checkpoints/config.yaml` (Reference: [checkpoints/config.yaml:1-121]())

**Key Responsibilities:**
- Define neural network architecture parameters for GPT, S2Mel, and semantic codec models.
- Specify dataset preprocessing parameters (sample rates, mel-spectrogram configuration).
- Map checkpoint file names to their respective model components.
- Configure vocoder settings.
- Store emotion and speaker matrix metadata.

### Configuration Hierarchy

The following diagram maps the high-level configuration sections to the internal logic that consumes them.

```mermaid
graph TB
    subgraph ConfigFile["checkpoints/config.yaml"]
        Dataset["dataset:<br/>BPE, sample rates, mel params"]
        GPT["gpt:<br/>Architecture, conditioning"]
        Semantic["semantic_codec:<br/>MaskGCT parameters"]
        S2Mel["s2mel:<br/>DiT, WaveNet, style encoder"]
        Checkpoints["Checkpoint paths:<br/>gpt.pth, s2mel.pth, etc."]
        Vocoder["vocoder:<br/>BigVGAN configuration"]
        Metadata["Metadata:<br/>version, emo_num"]
    end
    
    Dataset --> TextNormalizer["TextNormalizer / Tokenizer"]
    GPT --> GPT2InferenceModel["GPT2InferenceModel"]
    Semantic --> MaskGCT["MaskGCT Semantic Codec"]
    S2Mel --> DiT["Diffusion Transformer (DiT)"]
    Checkpoints --> ModelLoader["torch.load() / Safetensors"]
    Vocoder --> BigVGAN["BigVGAN Vocoder"]
```

**Diagram: Association between config sections and code entities**

Sources: [checkpoints/config.yaml:1-121]()

---

## Dataset Configuration

The `dataset` section defines preprocessing parameters for audio and text data. These settings must match the parameters used during model training.

### Dataset Parameters

Located at [checkpoints/config.yaml:1-4]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `bpe_model` | `bpe.model` | SentencePiece BPE model file (12000 vocab) |
| `sample_rate` | `24000` | Target audio sample rate in Hz for GPT processing |
| `squeeze` | `false` | Whether to squeeze batch dimensions |

### Mel-Spectrogram Configuration

Located at [checkpoints/config.yaml:5-12](), these parameters define the 100-band mel-spectrograms used by the GPT model:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `sample_rate` | `24000` | Sample rate for mel computation |
| `n_fft` | `1024` | FFT window size |
| `hop_length` | `256` | Number of samples between successive frames |
| `win_length` | `1024` | Window length in samples |
| `n_mels` | `100` | Number of mel filterbank bands |
| `mel_fmin` | `0` | Minimum frequency in Hz |
| `normalize` | `false` | Whether to normalize mel-spectrograms |

**Note:** The GPT model uses 100-band mel-spectrograms, while S2Mel uses 80-band mel-spectrograms (configured separately in the `s2mel` section).

Sources: [checkpoints/config.yaml:1-12]()

---

## GPT Model Configuration

The `gpt` section defines the UnifiedVoice GPT architecture parameters. This autoregressive model generates mel-spectrogram codes from text tokens and conditioning information.

### Core Architecture Parameters

Located at [checkpoints/config.yaml:14-28]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_dim` | `1280` | Hidden dimension size (24 layers, 20 heads) |
| `max_mel_tokens` | `1815` | Maximum mel code sequence length |
| `max_text_tokens` | `600` | Maximum text token sequence length |
| `number_text_tokens`| `12000` | Text vocabulary size (from BPE) |
| `number_mel_codes` | `8194` | Mel codebook size (8192 codes + 2 special tokens) |
| `start_mel_token` | `8192` | Start-of-sequence token ID |
| `stop_mel_token` | `8193` | End-of-sequence token ID |

### Conditioning Configuration

The GPT model uses two `conformer_perceiver` modules for speaker identity and emotion control.

#### Main Conditioning Module (Speaker Identity)
Located at [checkpoints/config.yaml:29-36]():
- **Blocks:** 6 blocks, 8 attention heads.
- **Output Size:** 512.
- **Linear Units:** 2048.

#### Emotion Conditioning Module
Located at [checkpoints/config.yaml:37-43]():
- **Blocks:** 4 blocks, 4 attention heads.
- **Output Size:** 512.
- **Linear Units:** 1024.

Sources: [checkpoints/config.yaml:14-43]()

---

## Semantic Codec Configuration

The `semantic_codec` section configures the MaskGCT semantic codec, which converts w2v-bert-2.0 features into discrete codes for the GPT model.

Located at [checkpoints/config.yaml:45-51]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `codebook_size` | `8192` | Semantic codebook vocabulary size |
| `hidden_size` | `1024` | Hidden dimension for semantic features |
| `codebook_dim` | `8` | Dimension of each codebook entry |
| `vocos_dim` | `384` | Vocos model embedding dimension |
| `vocos_num_layers` | `12` | Number of Vocos transformer layers |

Sources: [checkpoints/config.yaml:45-51]()

---

## S2Mel Configuration

The `s2mel` section defines the component that converts GPT-generated codes into 80-band mel-spectrograms using a Diffusion Transformer (DiT).

### Component Parameters

Located at [checkpoints/config.yaml:53-108]():

- **Preprocess Params:** Uses `sr: 22050` and `n_mels: 80` [checkpoints/config.yaml:54-62]().
- **Style Encoder:** 192-dimensional style embedding [checkpoints/config.yaml:66-67]().
- **Length Regulator:** Converts semantic features (1024 in_channels) to output channels (512) [checkpoints/config.yaml:68-71]().
- **DiT:** 13 layers deep, 8 heads, 512 hidden dimension. Uses `long_skip_connection` and `uvit_skip_connection` [checkpoints/config.yaml:79-101]().
- **WaveNet:** Final layer with 8 layers and kernel size 5 [checkpoints/config.yaml:102-108]().

```mermaid
graph LR
    subgraph S2Mel_Pipeline["S2Mel Processing Flow"]
        Codes["GPT Mel Codes"] --> LR["Length Regulator"]
        LR --> DiT["Diffusion Transformer (DiT)"]
        Style["Style Encoder"] --> DiT
        DiT --> WN["WaveNet Final Layer"]
        WN --> Mel80["80-band Mel Spectrogram"]
    end
```

**Diagram: S2Mel internal component flow based on config sections**

Sources: [checkpoints/config.yaml:53-108]()

---

## Model Checkpoint References

The configuration file maps model checkpoint filenames to their respective components. These files must exist in the same directory as `config.yaml` (typically `checkpoints/`).

Located at [checkpoints/config.yaml:110-116]():

| Configuration Key | Filename | Component |
|-------------------|----------|-----------|
| `gpt_checkpoint` | `gpt.pth` | UnifiedVoice GPT model weights |
| `s2mel_checkpoint` | `s2mel.pth` | S2Mel DiT and WaveNet weights |
| `w2v_stat` | `wav2vec2bert_stats.pt` | w2v-bert-2.0 normalization statistics |
| `emo_matrix` | `feat2.pt` | Emotion embedding matrix (8 categories) |
| `spk_matrix` | `feat1.pt` | Speaker identity embedding matrix |
| `qwen_emo_path` | `qwen0.6bemo4-merge/` | QwenEmotion model directory |

### Emotion Matrix Metadata

The `emo_num` parameter specifies the number of training samples for each emotion category [checkpoints/config.yaml:115]():
`[3, 17, 2, 8, 4, 5, 10, 24]`
These map to the 8 emotion dimensions: `[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]`.

Sources: [checkpoints/config.yaml:110-116]()

---

## Vocoder Configuration

The `vocoder` section specifies the vocoder model for converting mel-spectrograms to audio waveforms.

Located at [checkpoints/config.yaml:117-119]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `type` | `bigvgan` | Vocoder architecture type |
| `name` | `nvidia/bigvgan_v2_22khz_80band_256x` | HuggingFace model identifier |

This configuration references the BigVGAN v2 vocoder optimized for 22kHz, 80-band spectrograms.

Sources: [checkpoints/config.yaml:117-119]()

---

## Persistent CLI Configuration (`config.toml`)

IndexTTS2 introduces a persistent configuration system for the CLI (`indextts2`). This allows users to save preferences such as the default model directory, device, and optimization flags without providing them as command-line arguments every time.

### Platform-Specific Locations

The `config.toml` file is stored in standard user configuration directories based on the operating system:

| Platform | Location |
|----------|----------|
| **Linux** | `~/.config/indextts/config.toml` (or `$XDG_CONFIG_HOME`) |
| **macOS** | `~/Library/Application Support/IndexTTS/config.toml` |
| **Windows**| `%APPDATA%\IndexTTS\config.toml` |

Reference: [cli_tests/test_cli_v2_config.py:85-109]()

### Persisted Keys

The following keys can be managed via `indextts2 config set <key> <value>`:

| Key | Type | Description |
|-----|------|-------------|
| `model_dir` | String | Default path to the model resource directory |
| `default_device`| String | Default compute device (e.g., `cuda`, `cpu`, `mps`) |
| `use_fp16` | Bool | Whether to use FP16 precision by default |
| `use_deepspeed` | Bool | Enable DeepSpeed inference |
| `use_cuda_kernel`| Bool | Enable optimized CUDA kernels |
| `use_accel` | Bool | Enable GPT2 acceleration engine |
| `use_torch_compile`| Bool | Enable `torch.compile` for S2Mel |

Reference: [indextts/cli_v2.py:45-53]()

### Configuration Management Flow

```mermaid
graph LR
    subgraph CLI_Commands["indextts2 config"]
        Init["init<br/>(Creates default paths)"]
        Set["set <key> <value><br/>(Updates config.toml)"]
        Get["get<br/>(Reads config.toml)"]
    end
    
    subgraph Storage["User Environment"]
        TOML["config.toml"]
    end
    
    Init --> TOML
    Set --> TOML
    TOML --> Get
```

**Diagram: CLI Configuration Flow**

Sources: [indextts/cli_v2.py:114-123](), [cli_tests/test_cli_v2_config.py:129-190]()

---

## Usage and Versioning

### Initialization in Code
The configuration is loaded during the instantiation of the inference engine. The `load_checkpoint` utility function also looks for a `.yaml` file with the same name as the `.pth` file to load additional specific metadata [indextts/utils/checkpoint.py:22-35]().

### Version Tracking
Located at [checkpoints/config.yaml:120]():
```yaml
version: 2.0
```
Version 2.0 corresponds to the IndexTTS2 architecture. Version 2.5 checkpoints use a separate directory structure (e.g., `checkpoints_25`) [tests/test_v2.py:20-21]().

### Git Management
The configuration file is tracked in version control, while large model weights are excluded via `.gitignore` [ .gitignore:28-31]():
```
/checkpoints/*
!/checkpoints/*.yaml
```

Sources: [checkpoints/config.yaml:120](), [indextts/utils/checkpoint.py:22-35](), [.gitignore:28-31]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document covers the build system and dependency management for IndexTTS. The system uses the modern `uv` package manager with `pyproject.toml` configuration, handling platform-specific dependencies, CUDA toolkit integration, and specialized build considerations for performance-critical components like DeepSpeed and Flash Attention.

## Build System Overview

IndexTTS uses a modern Python build system based on the `uv` package manager and `pyproject.toml` configuration [pyproject.toml:1-144](). The system handles platform-specific dependency resolution, CUDA toolkit integration, and optional feature installations without requiring custom compilation steps for the main package.

```mermaid
flowchart TB
    subgraph "Build Configuration"
        pyproject["pyproject.toml"]
        uvlock["uv.lock"]
        buildbackend["hatchling build backend"]
    end
    
    subgraph "Platform Detection"
        platform["sys_platform marker"]
        linux["sys_platform == 'linux'"]
        windows["sys_platform == 'win32'"]
        macos["sys_platform == 'darwin'"]
    end
    
    subgraph "Dependency Resolution"
        basedeps["Base Dependencies<br/>(torch, transformers, etc.)"]
        pytorch_index["PyTorch CUDA Index (cu128)"]
        textproc["Text Processing:<br/>wetext (Mac/Win)<br/>WeTextProcessing (Linux)"]
    end
    
    subgraph "Optional Features"
        webui_extra["webui extra:<br/>gradio==5.45.0"]
        deepspeed_extra["deepspeed extra:<br/>deepspeed==0.17.1"]
        accel_extra["accel extra:<br/>flash-attn, triton"]
    end
    
    subgraph "Build Outputs"
        venv[".venv/<br/>Virtual Environment"]
        wheel["Python Wheel"]
        cli["indextts / indextts2 CLI commands"]
    end
    
    pyproject --> uvlock
    pyproject --> platform
    
    platform --> linux
    platform --> windows
    platform --> macos
    
    basedeps --> venv
    linux --> pytorch_index
    windows --> pytorch_index
    pytorch_index --> basedeps
    
    macos --> textproc
    linux --> textproc
    textproc --> venv
    
    webui_extra --> venv
    deepspeed_extra --> venv
    accel_extra --> venv
    
    pyproject --> buildbackend
    buildbackend --> wheel
    pyproject --> cli
```

**Modern Build System Architecture**

The build system uses declarative configuration in `pyproject.toml` [pyproject.toml:1-115]() with `uv` for fast, reliable dependency resolution. Platform-specific logic determines CUDA-enabled PyTorch installation and appropriate text processing libraries.

Sources: [pyproject.toml:1-144](), [uv.lock:1-14]()

## Package Configuration in pyproject.toml

The `pyproject.toml` file defines all package metadata, dependencies, and build configuration using modern Python packaging standards.

```mermaid
graph TB
    subgraph "project section"
        metadata["Package Metadata:<br/>name='indextts'<br/>version='2.0.0'<br/>requires-python='>=3.10'"]
        dependencies["dependencies list:<br/>60+ packages"]
        optional["optional-dependencies:<br/>webui, deepspeed, accel, torch_compile"]
        scripts["scripts:<br/>indextts = indextts.cli:main<br/>indextts2 = indextts.cli_v2:main"]
    end
    
    subgraph "build-system section"
        requires["requires:<br/>hatchling >= 1.27.0"]
        backend["build-backend:<br/>hatchling.build"]
    end
    
    subgraph "tool.uv section"
        extra_build["extra-build-dependencies:<br/>deepspeed, flash-attn"]
        sources["sources:<br/>PyTorch index mapping"]
        index["index:<br/>pytorch-cuda config"]
    end
    
    metadata --> dependencies
    dependencies --> optional
    metadata --> scripts
    
    requires --> backend
    
    extra_build --> sources
    sources --> index
```

**pyproject.toml Structure**

The configuration is organized into three main sections: `[project]` for package definition, `[build-system]` for the build backend, and `[tool.uv]` for uv-specific settings [pyproject.toml:1-144]().

### Core Package Metadata

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"indextts"` | PyPI package identifier [pyproject.toml:2]() |
| `version` | `"2.0.0"` | Current release version [pyproject.toml:3]() |
| `requires-python` | `">=3.10,<3.12"` | Supported Python version range [pyproject.toml:25]() |
| `description` | IndexTTS2 description | Package summary [pyproject.toml:4]() |
| `license` | `"LicenseRef-Bilibili-IndexTTS"` | Custom license reference [pyproject.toml:6]() |

Sources: [pyproject.toml:1-25]()

## Core Dependencies

The base installation requires over 60 packages covering deep learning, audio processing, text normalization, and utilities. All dependencies are version-pinned in `uv.lock` for reproducibility [uv.lock:1-81]().

### Key Dependency Categories

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Deep Learning** | `torch==2.8.*`, `torchaudio==2.8.*`, `transformers==4.52.1` | Core neural network framework [pyproject.toml:57, 58, 61]() |
| **Audio Processing** | `librosa==0.10.2.post1`, `descript-audiotools==0.7.2` | Audio manipulation and analysis [pyproject.toml:43, 34]() |
| **Text Processing** | `sentencepiece>=0.2.1`, `tokenizers==0.21.0`, `g2p-en==2.1.0` | BPE tokenization and phonemization [pyproject.toml:53, 56, 39]() |
| **Chinese NLP** | `jieba==0.42.1`, `cn2an==0.5.22` | Chinese word segmentation and number conversion [pyproject.toml:40, 32]() |
| **Japanese NLP** | `fugashi[unidic-lite]`, `unidic-lite>=1.0.0` | Japanese morphological analysis [pyproject.toml:63, 38]() |
| **Platform-specific** | `wetext>=0.0.9` (Mac/Win), `WeTextProcessing` (Linux) | Text normalization [pyproject.toml:66-67]() |
| **Utilities** | `accelerate==1.8.1`, `omegaconf>=2.3.0`, `safetensors==0.5.2` | Training utilities and configuration [pyproject.toml:31, 49, 52]() |

Sources: [pyproject.toml:26-68](), [uv.lock:1-81]()

## Platform-Specific Dependencies

The build system uses PEP 508 environment markers (`sys_platform`) to conditionally install platform-appropriate packages.

### Text Processing Platform Differences

| Platform | Package | Rationale |
|----------|---------|-----------|
| **Linux** | `WeTextProcessing` | Full-featured Chinese text normalization [pyproject.toml:67]() |
| **Windows** | `wetext>=0.0.9` | Cross-platform compatible variant for non-Linux [pyproject.toml:66]() |
| **macOS** | `wetext>=0.0.9` | Cross-platform compatible variant for non-Linux [pyproject.toml:66]() |

### PyTorch CUDA Logic
For Linux and Windows, the system explicitly requests PyTorch from the `pytorch-cuda` index to ensure GPU support [pyproject.toml:127-135](). macOS defaults to standard PyPI (supporting CPU/MPS) [pyproject.toml:128]().

Sources: [pyproject.toml:66-67, 127-135]()

## Optional Features and Extras

IndexTTS provides optional feature installations through dependency extras [pyproject.toml:70-94]().

| Extra | Packages | Purpose |
|-------|----------|---------|
| `webui` | `gradio==5.45.0` | Interactive web interface [pyproject.toml:72-74]() |
| `deepspeed` | `deepspeed==0.17.1` | GPT inference optimization [pyproject.toml:75-78]() |
| `accel` | `flash-attn`, `nvidia-cuda-runtime-cu12`, `triton-windows` (Win) | GPT2 acceleration engine [pyproject.toml:79-86]() |
| `torch_compile`| `triton-windows` (Win) | `torch.compile` support for S2Mel [pyproject.toml:87-91]() |

Sources: [pyproject.toml:70-94]()

## DeepSpeed and Flash-Attn Build Considerations

DeepSpeed and Flash Attention require matching the PyTorch version and C++ ABI during their own build processes. The IndexTTS build system manages this through `tool.uv.extra-build-dependencies` [pyproject.toml:116-122]().

| Package | Configuration | Purpose |
|---------|---------------|---------|
| **Build Matching** | `match-runtime = true` | Forces the build-time environment to use the same PyTorch version as the runtime environment [pyproject.toml:120, 121]() |
| **CUDA Toolkit** | NVIDIA cu12 packages | Provides necessary runtimes and libraries for CUDA 12 [pyproject.toml:83-84]() |
| **Windows Triton** | `triton-windows` | Required for Flash Attention and `torch.compile` on Windows [pyproject.toml:85, 90]() |

Sources: [pyproject.toml:116-122, 79-91]()

## PyTorch CUDA Index Configuration

IndexTTS uses CUDA-enabled PyTorch builds on Linux and Windows. This is configured through a custom package index pointing to PyTorch's CUDA 12.8 wheel repository [pyproject.toml:137-144]().

### Index Configuration Details

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Index Name | `"pytorch-cuda"` | Identifies the custom index [pyproject.toml:138]() |
| Index URL | `https://download.pytorch.org/whl/cu128` | PyTorch CUDA 12.8 wheel repository [pyproject.toml:141]() |
| `explicit` | `true` | Only used when explicitly requested by `tool.uv.sources` [pyproject.toml:143]() |

### Docker Build Support
The repository includes a GitHub Action for building Docker images, supporting multiple CUDA/PyTorch combinations (e.g., CUDA 11.8/Torch 2.4.1 and CUDA 12.8/Torch 2.8.0) [.github/workflows/docker-publish.yml:9-16]().

Sources: [pyproject.toml:137-144](), [.github/workflows/docker-publish.yml:1-45]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cli_tests/test_cli_v2_batch.py](cli_tests/test_cli_v2_batch.py)
- [cli_tests/test_cli_v2_check.py](cli_tests/test_cli_v2_check.py)
- [cli_tests/test_cli_v2_config.py](cli_tests/test_cli_v2_config.py)
- [indextts/cli.py](indextts/cli.py)
- [indextts/cli_v2.py](indextts/cli_v2.py)
- [tests/test_v1.py](tests/test_v1.py)
- [webui.py](webui.py)

</details>



IndexTTS provides three distinct entry points for text-to-speech synthesis, each tailored to different user personas and workflows. The Command Line Interface (CLI) targets developers and power users for scripting and automation, featuring a robust v2 entry point with persistent configuration. The Web User Interface (WebUI) serves end users with an interactive Gradio-based application. The Python API enables programmatic integration for batch processing and application embedding.

All three interfaces converge on the same core inference engines. The legacy system uses `IndexTTS` from [indextts/infer.py:94-96](), while the current system uses `IndexTTS2` from [indextts/infer_v2.py:102-104]() (v2) or [indextts/infer_v2_5.py:102-104]() (v2.5).

## Interface Architecture Overview

The three user interfaces provide different access patterns to the core TTS engines:

**User Interface Architecture**
```mermaid
graph TB
    subgraph "User_Interfaces"
        CLI_v1["CLI_v1<br/>indextts.cli:main"]
        CLI_v2["CLI_v2<br/>indextts.cli_v2:main"]
        WebUI["Gradio_Web_UI<br/>webui.py"]
        PythonAPI["Python_API<br/>Direct_Import"]
    end
    
    subgraph "Core_Inference_Engines"
        IndexTTS1["IndexTTS_v1.5<br/>indextts.infer:IndexTTS"]
        IndexTTS2["IndexTTS2_v2<br/>indextts.infer_v2:IndexTTS2"]
        IndexTTS25["IndexTTS2_v2.5<br/>indextts.infer_v2_5:IndexTTS2"]
    end
    
    subgraph "Configuration_&_Assets"
        Config["config.yaml"]
        Checkpoints["Model_Checkpoints<br/>gpt.pth, s2mel.pth"]
        CLI_Config["config.toml<br/>Persistent_CLI_State"]
        Examples["cases.jsonl"]
    end
    
    subgraph "Internationalization"
        I18n["I18nAuto_System<br/>tools.i18n.i18n:I18nAuto"]
    end
    
    CLI_v1 --> IndexTTS1
    CLI_v2 --> IndexTTS2
    CLI_v2 --> CLI_Config
    WebUI --> IndexTTS2
    WebUI --> IndexTTS25
    PythonAPI --> IndexTTS1
    PythonAPI --> IndexTTS2
    PythonAPI --> IndexTTS25
    
    IndexTTS1 --> Config
    IndexTTS2 --> Config
    IndexTTS25 --> Config
    IndexTTS2 --> Checkpoints
    
    WebUI --> I18n
    WebUI --> Examples
```

Sources: [webui.py:96-106](), [indextts/cli.py:99-132](), [indextts/cli_v2.py:78-98](), [indextts/cli_v2.py:45-53]()

## Interface Comparison

| Feature | CLI (`indextts2`) | Web UI | Python API |
|---------|-----|--------|------------|
| **Primary Class** | `IndexTTS2` | `IndexTTS2` | `IndexTTS` / `IndexTTS2` |
| **Entry Point** | `indextts2` command | `python webui.py` | `import indextts` |
| **Configuration** | Persistent `config.toml` | GUI settings & presets | Constructor arguments |
| **Batch Processing** | Native `.jsonl` manifests | Manual per-item | Native Python loops |
| **Acceleration** | `--accel`, `--deepspeed` | Toggle switches | `use_accel=True` |
| **Validation** | `check` subcommand | Runtime warnings | Exception handling |

Sources: [indextts/cli_v2.py:101-211](), [webui.py:20-35](), [webui.py:112-128]()

## Command Line Interface (CLI)

IndexTTS features two CLI entry points. The legacy `indextts` [indextts/cli.py:102-128]() handles basic v1.5 inference. The modern `indextts2` [indextts/cli_v2.py:78-98]() provides a comprehensive suite of subcommands including `synth` for single generation, `batch` for large-scale manifests [indextts/cli_v2.py:160-206](), and `config` to manage persistent environment settings like `model_dir` and `default_device` [indextts/cli_v2.py:114-124]().

For details, see [Command Line Interface](#3.1).

**CLI to Code Mapping**
```mermaid
graph LR
    subgraph "Terminal_Input"
        CMD["indextts2 synth 'Text' --voice ref.wav"]
    end

    subgraph "CLI_Logic_indextts/cli_v2.py"
        Parser["_build_parser()"]
        Main["main()"]
        RunSynth["_run_synth()"]
    end

    subgraph "Engine_indextts/infer_v2.py"
        Class["IndexTTS2"]
        Infer["IndexTTS2.infer()"]
    end

    CMD --> Parser
    Parser --> Main
    Main --> RunSynth
    RunSynth --> Class
    Class --> Infer
```

Sources: [indextts/cli_v2.py:78-98](), [indextts/cli_v2.py:101-211](), [cli_tests/test_cli_v2_batch.py:133-165]()

## Web User Interface

The Web UI is an interactive application powered by **Gradio** [webui.py:96](). It supports both IndexTTS v2 and v2.5 [webui.py:28](). The interface exposes the full capabilities of the system, including the four emotion control modes: reference audio, 8D emotion vectors, text descriptions (via Qwen), and automatic extraction [webui.py:136-140](). It also includes a preset management system and glossary support for consistent terminology across generations.

For details, see [Web User Interface](#3.2).

Sources: [webui.py:20-35](), [webui.py:96-106](), [webui.py:136-140](), [webui.py:146-176]()

## Python API Reference

The Python API is the core foundation for all other interfaces. Developers can instantiate `IndexTTS2` for state-of-the-art synthesis or the legacy `IndexTTS` for backward compatibility. The API supports advanced features like streaming via `infer_generator`, low-VRAM modes, and complex emotion alpha-blending [indextts/infer_v2.py:102-128](). It is the recommended path for integrating IndexTTS into existing production pipelines.

For details, see [Python API Reference](#3.3).

Sources: [indextts/infer.py:94-96](), [indextts/infer_v2.py:102-128](), [tests/test_v1.py:23-29]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cli_tests/test_cli_v2_batch.py](cli_tests/test_cli_v2_batch.py)
- [cli_tests/test_cli_v2_check.py](cli_tests/test_cli_v2_check.py)
- [cli_tests/test_cli_v2_config.py](cli_tests/test_cli_v2_config.py)
- [docs/cli_v2_usage.md](docs/cli_v2_usage.md)
- [examples/batch/auto-output.jsonl](examples/batch/auto-output.jsonl)
- [examples/batch/batch-concat.jsonl](examples/batch/batch-concat.jsonl)
- [examples/batch/concat-audio.jsonl](examples/batch/concat-audio.jsonl)
- [examples/batch/demo.jsonl](examples/batch/demo.jsonl)
- [examples/batch/texts/second.txt](examples/batch/texts/second.txt)
- [indextts/cli.py](indextts/cli.py)
- [indextts/cli_v2.py](indextts/cli_v2.py)
- [tests/test_v1.py](tests/test_v1.py)

</details>



The Command Line Interface (CLI) provides scriptable entry points for performing text-to-speech synthesis with IndexTTS. It supports both the legacy v1.5 pipeline and the enhanced v2.5 system through two distinct entry points. These tools handle the transition from user-provided strings and files to the tensor-based operations required by the neural models.

## Entry Points and Installation

IndexTTS registers two console scripts via the project's build configuration [pyproject.toml:79-82]():
*   `indextts`: Maps to `indextts.cli:main` for legacy v1.5 behavior [indextts/cli.py:99-132]().
*   `indextts2`: Maps to `indextts.cli_v2:main` for the v2/v2.5 ecosystem [indextts/cli_v2.py:78-98]().

To install the CLI tools in the local environment:
```bash
uv tool install .
```

## CLI Architecture and Data Flow

The CLI layer orchestrates environment validation, model resource discovery, and the invocation of the inference engines.

**CLI to Core System Mapping**
```mermaid
graph TD
    subgraph "User Interface Layer"
        U1["indextts (CLI v1)"]
        U2["indextts2 (CLI v2)"]
    end

    subgraph "CLI Logic (indextts/cli_v2.py)"
        V2Main["main()"]
        V2Parser["_build_parser()"]
        V2Config["_ConfigManager"]
    end

    subgraph "Inference Engines"
        V1Engine["indextts/infer.py:IndexTTS"]
        V2Engine["indextts/infer_v2.py:IndexTTS2"]
    end

    U1 --> V1Engine
    U2 --> V2Parser
    V2Parser --> V2Main
    V2Main --> V2Config
    V2Main --> V2Engine
```
Sources: [indextts/cli.py:99-132](), [indextts/cli_v2.py:78-103](), [pyproject.toml:79-82]()

## CLI v2 (`indextts2`)

The `indextts2` command is the primary interface for IndexTTS2/2.5. It features a persistent configuration system and advanced batch processing capabilities.

### Sub-commands
*   `init`: Creates platform-specific configuration directories and `config.toml` [indextts/cli_v2.py:82-83]().
*   `config`: Manages persistent settings like `model_dir`, `use_fp16`, and `use_accel` [indextts/cli_v2.py:84-85]().
*   `download`: Downloads model weights from HuggingFace or ModelScope [indextts/cli_v2.py:86-87]().
*   `check`: Validates local resources and hardware availability [indextts/cli_v2.py:88-89]().
*   `synth`: Performs single-sentence synthesis [indextts/cli_v2.py:90-91]().
*   `batch`: Processes JSONL manifests for high-throughput synthesis [indextts/cli_v2.py:92-93]().
*   `concat`: Joins existing audio segments with optional silence [indextts/cli_v2.py:94-95]().

### Persistent Configuration
CLI v2 stores settings in a platform-standard `config.toml` file [indextts/cli_v2.py:45-53]().
*   **Windows**: `%APPDATA%\IndexTTS\config.toml`
*   **macOS**: `~/Library/Application Support/IndexTTS/config.toml`
*   **Linux**: `~/.config/indextts/config.toml`

Sources: [indextts/cli_v2.py:101-211](), [docs/cli_v2_usage.md:87-106]()

## Batch Manifest Format (JSONL)

The `batch` sub-command accepts a `.jsonl` file where each line is a JSON object representing a synthesis task.

### Task Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `text` | `str` | Text to synthesize. |
| `text_file` | `str` | Path to a text file (alternative to `text`). |
| `voice` | `str` | Path to speaker reference audio. |
| `output` | `str` | Output filename. |
| `emotion_audio` | `str` | Path to emotion reference audio (Mode 0). |
| `emotion_text` | `str` | Natural language emotion description (Mode 2). |
| `emotion_vector`| `list/str` | 8D vector for manual emotion control (Mode 1). |
| `emotion_weight`| `float` | Intensity of the emotion (0.0 to 1.0). |

**Example Manifest (`demo.jsonl`):**
```json
{"text": "Hello world", "voice": "ref.wav", "output": "out1.wav"}
{"text": "Sad sentence", "emotion_audio": "sad.wav", "emotion_weight": 0.8, "output": "out2.wav"}
{"text": "Angry text", "emotion_vector": [0, 1.0, 0, 0, 0, 0, 0, 0], "output": "out3.wav"}
```
Sources: [examples/batch/demo.jsonl:1-5](), [indextts/cli_v2.py:160-206]()

## Legacy CLI (`indextts`)

The `indextts` command provides a simplified interface for IndexTTS v1.5 models [indextts/cli.py:102-119]().

### Arguments
| Argument | Flag | Description |
| :--- | :--- | :--- |
| `text` | - | The input text [indextts/cli.py:111](). |
| `voice` | `-v` | Path to reference audio [indextts/cli.py:112](). |
| `output_path`| `-o` | Output WAV file path [indextts/cli.py:113](). |
| `fp16` | - | Use half-precision inference [indextts/cli.py:116](). |
| `device` | `-d` | Target device (`cuda`, `cpu`, `mps`, `xpu`) [indextts/cli.py:118](). |

Sources: [indextts/cli.py:109-119]()

## Execution Flow

**Inference Sequence**
```mermaid
sequenceDiagram
    participant CLI as cli_v2.py
    participant Engine as infer_v2.py:IndexTTS2
    participant GPT as model_v2_5.py:UnifiedVoice
    participant S2Mel as s2mel.py:S2Mel

    CLI->>CLI: _run_synth() / _run_batch()
    CLI->>Engine: infer(text, audio_prompt, ...)
    Engine->>GPT: generate_tokens(text, speaker_emb)
    GPT-->>Engine: semantic_tokens
    Engine->>S2Mel: generate_mel(semantic_tokens, style_emb)
    S2Mel-->>Engine: mel_spectrogram
    Engine->>CLI: audio_waveform
    CLI->>CLI: Save to Disk
```
Sources: [indextts/cli_v2.py:90-93](), [indextts/cli.py:94-96]()

## Exit Codes

The CLI tools use standard exit codes to signal status to calling scripts [indextts/cli_v2.py:16-20]():
*   `0` (EXIT_SUCCESS): Operation completed successfully.
*   `1` (EXIT_INPUT_ERROR): Invalid arguments or malformed manifest.
*   `2` (EXIT_MISSING_RESOURCE): Required model files or directories not found.
*   `3` (EXIT_RUNTIME_UNAVAILABLE): Required hardware (e.g., CUDA) or Python packages missing.
*   `4` (EXIT_INFERENCE_ERROR): Failure during the neural network forward pass.

Sources: [indextts/cli_v2.py:16-20]()

---

# Page: Web User Interface

# Web User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cases.jsonl](examples/cases.jsonl)
- [indextts/utils/presets.py](indextts/utils/presets.py)
- [tools/i18n/locale/ar_SA.json](tools/i18n/locale/ar_SA.json)
- [tools/i18n/locale/en_US.json](tools/i18n/locale/en_US.json)
- [tools/i18n/locale/es_ES.json](tools/i18n/locale/es_ES.json)
- [tools/i18n/locale/ja_JP.json](tools/i18n/locale/ja_JP.json)
- [tools/i18n/locale/zh_CN.json](tools/i18n/locale/zh_CN.json)
- [webui.py](webui.py)

</details>



The web user interface provides a browser-based front-end for IndexTTS2 and IndexTTS2.5 text-to-speech synthesis using the Gradio framework. This interface enables users to generate speech with advanced emotion control, parameter tuning, real-time sentence segmentation preview, and preset management through an intuitive graphical interface.

## Overview

The web UI is implemented as a Gradio application in [webui.py:1-339](). It dynamically wraps either the `IndexTTS2` inference engine for v2 [webui.py:104]() or v2.5 [webui.py:102]() based on the `--version` command-line argument [webui.py:28](). It supports four distinct emotion control methods, parameter adjustment, a glossary system for custom pronunciations, and a robust preset management system.

### Web UI Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer (Gradio)"
        GradioBlocks["gr.Blocks('IndexTTS Demo')"]
        AudioComponents["gr.Audio components<br/>prompt, emo_ref_path, output"]
        TextComponents["gr.TextArea, gr.Textbox<br/>text, emo_text"]
        ControlComponents["gr.Radio, gr.Slider, gr.Checkbox<br/>emo_control_method, vec1-8, parameters"]
        PresetUI["Preset Management UI<br/>presets.py utilities"]
        GlossaryUI["Glossary Management UI<br/>term_input, zh_reading, en_reading"]
    end
    
    subgraph "Event Handlers"
        GenSingle["gen_single()<br/>webui.py:127-181"]
        UpdateGlossary["update_glossary_ui()<br/>webui.py:228-245"]
        PreviewSegments["preview_segments()<br/>webui.py:204-216"]
        PresetOps["Preset Operations<br/>save_preset, load_preset"]
    end
    
    subgraph "Core TTS System"
        IndexTTS2Instance["IndexTTS2 instance<br/>indextts/infer_v2.py / infer_v2_5.py"]
        InferMethod["tts.infer()<br/>indextts/infer_v2.py:276"]
        Normalizer["tts.normalizer<br/>indextts/text/normalizer.py"]
    end
    
    subgraph "Data & Config"
        Cases["example_cases<br/>examples/cases.jsonl"]
        I18n["I18nAuto<br/>tools/i18n/i18n.py"]
        PresetsDisk["outputs/presets/<br/>preset.json + audio"]
    end
    
    GradioBlocks --> AudioComponents
    GradioBlocks --> TextComponents
    GradioBlocks --> ControlComponents
    
    GenSingle --> IndexTTS2Instance
    IndexTTS2Instance --> InferMethod
    PreviewSegments --> IndexTTS2Instance
    UpdateGlossary --> Normalizer
    PresetOps --> PresetsDisk
    I18n --> ControlComponents
    Cases --> GradioBlocks
```

**Sources**: [webui.py:96-104](), [webui.py:127-181](), [webui.py:204-216](), [webui.py:228-245](), [indextts/utils/presets.py:1-7]()

## Emotion Control Methods

The interface exposes four modes of emotion control via the `emo_control_method` radio button [webui.py:136-140]().

| Mode | Label (English) | Logic in `gen_single` | Data Flow |
|:---|:---|:---|:---|
| 0 | Same as voice reference | `emo_ref_path = None` [webui.py:154-155]() | Uses emotion from `spk_audio_prompt`. |
| 1 | Use emotion reference audio | `emo_ref_path` passed to `infer` [webui.py:156-157]() | Extracts emotion from `emo_audio_prompt`. |
| 2 | Use emotion vectors | `vec = [vec1...vec8]` [webui.py:158-160]() | Uses 8D manual sliders for "Happy", "Angry", etc. |
| 3 | Use text description | `use_emo_text=True` [webui.py:174]() | Uses `emo_text` (e.g., "deeply sad") via Qwen model. |

### Emotion Vector Normalization
When using Mode 2, the UI collects values from 8 sliders (`vec1` to `vec8`) corresponding to: Happy, Angry, Sad, Afraid, Disgusted, Melancholic, Surprised, and Calm [tools/i18n/locale/en_US.json:11-18](). The sum of these vectors is restricted to 1.5 in the UI logic [tools/i18n/locale/en_US.json:22](). These are processed using `tts.normalize_emo_vec(vec, apply_bias=True)` [webui.py:160]() before inference.

**Sources**: [webui.py:152-177](), [tools/i18n/locale/en_US.json:6-22]()

## Preset Management System

The UI includes a robust system for saving and loading generation states, implemented in `indextts/utils/presets.py` [indextts/utils/presets.py:1-7]().

### Data Flow for Presets

```mermaid
graph LR
    subgraph "Preset Logic (presets.py)"
        SaveFn["save_preset()<br/>line 81"]
        LoadFn["load_preset()<br/>line 122"]
        DeleteFn["delete_preset()<br/>line 145"]
    end
    
    subgraph "Storage (outputs/presets/)"
        JsonFile["preset.json<br/>(Metadata & Params)"]
        PromptWav["prompt.wav<br/>(Voice Reference)"]
        EmoWav["emo_ref.wav<br/>(Emotion Reference)"]
    end

    SaveFn -->|Write| JsonFile
    SaveFn -->|Copy| PromptWav
    SaveFn -->|Copy| EmoWav
    LoadFn -->|Read| JsonFile
    LoadFn -->|Link| PromptWav
```

- **Persistence**: Presets are stored in `outputs/presets/<name>/` [indextts/utils/presets.py:18]().
- **Components**: A preset captures the voice reference audio, emotion reference audio, emotion mode, 8D vectors, and advanced GPT/S2Mel parameters [indextts/utils/presets.py:110-115]().
- **Sanitization**: Preset names are sanitized to be filesystem-friendly using `safe_preset_name` [indextts/utils/presets.py:33-44]().

**Sources**: [indextts/utils/presets.py:17-156](), [webui.py:98]()

## Advanced Settings and Experimental Features

### Text Segmentation
The UI provides a "Text segmentation settings" accordion [tools/i18n/locale/en_US.json:33]().
- **Max tokens per segment**: Controlled by `max_text_tokens_per_segment` (default 120, adjustable via `--gui_seg_tokens`) [webui.py:34, 131](). 
- **Preview**: Users can click "Preview of the audio generation segments" [tools/i18n/locale/en_US.json:37]() which calls `tts.tokenizer.split_segments_by_token` to display a table of indices, content, and token counts [webui.py:204-216]().

### GPT2 Sampling Parameters
The "GPT2 Sampling Configuration" [tools/i18n/locale/en_US.json:42]() allows fine-tuning the autoregressive generation [webui.py:138-151]():
- `do_sample`: Boolean toggle for stochastic generation.
- `top_p` / `top_k`: Nucleus and top-k filtering.
- `temperature`: Scaling factor for probabilities.
- `repetition_penalty`: Penalty for repeating tokens.
- `max_mel_tokens`: Maximum length of the generated mel sequence [webui.py:148]().

### Experimental Features
Experimental features, such as "Emotion text description" (Mode 3) and "Randomize emotion sampling", are hidden by default and can be enabled via the "Show experimental features" checkbox [webui.py:139, 178-181]().

**Sources**: [webui.py:34-35](), [webui.py:138-151](), [webui.py:204-216](), [tools/i18n/locale/en_US.json:33-53]()

## Custom Glossary Management

The Web UI includes an interface for managing the `term_glossary` within the `TextNormalizer` [webui.py:112-125]().

- **Functionality**: Users can add terms and specify their Chinese and English pronunciations [webui.py:228-235]().
- **Persistence**: Changes are saved to disk, and the UI displays the current glossary as a Markdown table [webui.py:112-125]().

**Sources**: [webui.py:112-125](), [webui.py:228-245](), [tools/i18n/locale/en_US.json:54-68]()

## Example Cases

The UI populates an examples component from `examples/cases.jsonl` [webui.py:147-176](). 
- **Multilingual Support**: For v2.5, the `lang` field is used to auto-select the synthesis language (ZH, EN, JA, ES, AR) [webui.py:174-176]().
- **Structure**: Maps JSON fields like `prompt_audio`, `emo_mode`, and `emo_vec_X` to the Gradio input components [webui.py:158-172]().

**Sources**: [webui.py:147-176](), [examples/cases.jsonl:1-14]()

## Startup and Deployment

The Web UI is launched via `python webui.py` with the following CLI arguments [webui.py:20-35]():

| Argument | Type | Default | Description |
|:---|:---|:---|:---|
| `--version` | str | "2.5" | Model version (2 or 2.5) [webui.py:28](). |
| `--port` | int | 7860 | Port for the Gradio server. |
| `--host` | str | "0.0.0.0" | Host address. |
| `--model_dir`| str | "./checkpoints" | Directory for checkpoints. |
| `--fp16` | flag | False | Enable FP16/BF16 inference. |
| `--deepspeed`| flag | False | Enable DeepSpeed acceleration. |
| `--accel` | flag | False | Use GPT2 acceleration engine (requires `flash_attn`) [webui.py:48-49](). |
| `--torch_compile`| flag | False | Use `torch.compile` for S2Mel (requires `triton`) [webui.py:51-52](). |

The script performs a pre-flight check for required files (e.g., `gpt.pth`, `s2mel.pth`, `tiktoken` for v2.5) and automatically downloads missing models from HuggingFace/ModelScope using `snapshot_download` [webui.py:54-85]().

**Sources**: [webui.py:20-92]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer.py](indextts/infer.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)
- [indextts/utils/front.py](indextts/utils/front.py)

</details>



This page documents the Python API for programmatic usage of IndexTTS2 (v2 and v2.5) and IndexTTS v1.5. This covers direct instantiation of the inference classes and their methods for text-to-speech synthesis.

For command-line usage, see [Command Line Interface](). For interactive web-based usage, see [Web User Interface](). For implementation details of the inference pipelines, see [IndexTTS2 Inference Pipeline]() and [IndexTTS v1.5 Inference Pipeline]().

---

## Overview

IndexTTS provides three primary inference classes for text-to-speech synthesis, corresponding to different model generations:

**System to Code Entity Mapping**
```mermaid
graph TB
    subgraph "indextts/infer.py"
        IndexTTS["IndexTTS (v1.5)<br/>Legacy System"]
    end
    
    subgraph "indextts/infer_v2.py"
        IndexTTS2["IndexTTS2 (v2.0)<br/>Current System"]
    end

    subgraph "indextts/infer_v2_5.py"
        IndexTTS25["IndexTTS2 (v2.5)<br/>Enhanced Multilingual"]
    end
    
    UserCode["User Python Code"]
    
    UserCode -->|"from indextts.infer import IndexTTS"| IndexTTS
    UserCode -->|"from indextts.infer_v2 import IndexTTS2"| IndexTTS2
    UserCode -->|"from indextts.infer_v2_5 import IndexTTS2"| IndexTTS25
    
    IndexTTS -->|"infer()"| AudioV1["Audio Output<br/>24000 Hz"]
    IndexTTS2 -->|"infer()"| AudioV2["Audio Output<br/>22050 Hz"]
    IndexTTS25 -->|"infer()"| AudioV25["Audio Output<br/>22050 Hz"]
    
    IndexTTS25 -.supports.-> EmotionControl["Emotion Control:<br/>• Audio Reference<br/>• Vector Input<br/>• Text Description<br/>• Auto-detection"]
```

**Class Comparison:**

| Feature | IndexTTS (v1.5) | IndexTTS2 (v2.0) | IndexTTS2 (v2.5) |
|---------|----------------|------------------|------------------|
| Import Path | `indextts.infer.IndexTTS` | `indextts.infer_v2.IndexTTS2` | `indextts.infer_v2_5.IndexTTS2` |
| Precision | FP16 | FP16 | BF16 (default) |
| Languages | ZH, EN | ZH, EN | ZH, EN, JA, ES, AR |
| Emotion Control | ✗ | ✓ (4 modes) | ✓ (4 modes) |
| Speaker Mode | Audio Prompt | Audio Prompt | CAMPPlus |
| Output Sample Rate | 24000 Hz | 22050 Hz | 22050 Hz |

**Sources:** [indextts/infer.py:27-133](), [indextts/infer_v2.py:35-209](), [indextts/infer_v2_5.py:75-220]()

---

## IndexTTS2 API (v2 & v2.5)

### Class Initialization

The `IndexTTS2` class handles the loading of GPT, S2Mel, Semantic Codec, and Vocoder components.

**Initialization Flow**
```mermaid
graph LR
    Init["IndexTTS2.__init__"]
    
    Init --> ConfigParams["Configuration"]
    Init --> DeviceParams["Device Management"]
    Init --> OptimParams["Optimization Flags"]
    
    ConfigParams --> cfg_path["cfg_path: str"]
    ConfigParams --> model_dir["model_dir: str"]
    
    DeviceParams --> device["device: str | None"]
    DeviceParams --> precision["use_fp16 (v2) / use_bf16 (v2.5)"]
    
    OptimParams --> use_accel["use_accel: CUDA Graph"]
    OptimParams --> use_torch_compile["use_torch_compile: DiT Opt"]
    OptimParams --> use_qwen_emo["use_qwen_emo: Text-to-Emotion"]
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cfg_path` | `str` | `"checkpoints/config.yaml"` | Path to configuration file. |
| `model_dir` | `str` | `"checkpoints"` | Path to model checkpoint directory. |
| `use_fp16` (v2) | `bool` | `False` | Enable FP16 inference (v2 only). |
| `use_bf16` (v2.5)| `bool` | `False` | Enable BF16 inference (v2.5 only). |
| `device` | `str \| None` | `None` | Device (`"cuda:0"`, `"cpu"`, etc.). Auto-detected if `None`. |
| `use_accel` | `bool` | `False` | Enable `AccelInferenceEngine` for GPT2 with CUDA graph capture. |
| `use_torch_compile` | `bool` | `False` | Enable `torch.compile` optimization for S2Mel component. |
| `use_qwen_emo` | `bool` | `True` (v2) / `False` (v2.5) | Load QwenEmotion model for text-to-emotion conversion. |

**Example (v2.5):**
```python
from indextts.infer_v2_5 import IndexTTS2

tts = IndexTTS2(
    use_bf16=True,
    use_accel=True,
    use_qwen_emo=True
)
```

**Sources:** [indextts/infer_v2.py:36-96](), [indextts/infer_v2_5.py:75-137]()

---

### Inference Method

The `infer()` method is the primary entry point for synthesis. It handles text normalization, emotion vector generation, and pipeline execution.

**Core Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `spk_audio_prompt` | `str` | ✓ | Path to speaker reference audio. |
| `text` | `str` | ✓ | Text to synthesize. |
| `output_path` | `str` | ✓ | Path to save output WAV. Returns `(sr, audio)` if `None`. |
| `lang` (v2.5) | `str` | ✗ | Language code (`"zh"`, `"en"`, `"ja"`, `"es"`, `"ar"`). |
| `max_text_tokens_per_segment` | `int` | ✗ | Max tokens per chunk (default: `120`). |

**Emotion Control Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `emo_audio_prompt` | `str \| None` | `None` | Path to emotion reference audio (Mode 1). |
| `emo_alpha` | `float` | `1.0` | Emotion strength/blending factor (0.0-1.0). |
| `emo_vector` | `list[float] \| None` | `None` | 8D vector: `[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]`. |
| `use_emo_text` | `bool` | `False` | Enable text-to-emotion conversion (Mode 3). |
| `emo_text` | `str \| None` | `None` | Description text for emotion extraction. |

**Sources:** [indextts/infer_v2.py:351-702](), [indextts/infer_v2_5.py:441-830]()

---

### Streaming via `infer_generator`

For real-time applications, `infer_generator` yields audio chunks segment by segment, significantly reducing the Time to First Chunk (TTFC).

```python
# Streaming example
for chunk in tts.infer_generator(
    spk_audio_prompt='ref.wav',
    text="This is a long text that will be split into multiple segments for streaming.",
    interval_silence=200
):
    # chunk is (sample_rate, np.ndarray)
    play_audio(chunk)
```

**Sources:** [indextts/infer_v2.py:704-711](), [indextts/infer_v2_5.py:832-839]()

---

### Emotion Control Modes

IndexTTS2 supports four distinct methods for controlling emotional prosody:

| Mode | Description | Key Parameters |
|------|-------------|----------------|
| **0: Speaker Only** | Uses the speaker reference audio's inherent emotion. | `emo_audio_prompt=None`, `emo_vector=None` |
| **1: Audio Ref** | Clones emotion from a second audio file. | `emo_audio_prompt="path/to/emo.wav"`, `emo_alpha` |
| **2: Vector** | Manual control via an 8D emotion vector. | `emo_vector=[0.8, 0, 0, 0, 0, 0, 0, 0]` (Happy) |
| **3: Text** | Generates emotion from a text description. | `use_emo_text=True`, `emo_text="Excitedly shouting"` |

**Vector Normalization:**
Emotion vectors are internally processed by `normalize_emo_vec()`, which applies biases and ensures the vector norm is within model constraints.

**Sources:** [indextts/infer_v2.py:713-825](), [indextts/infer_v2_5.py:841-953]()

---

### Feature Caching

To optimize repeated synthesis with the same speaker or emotion reference, the system implements a caching mechanism.

**Cached Attributes:**
- `cache_spk_audio_prompt`: Path of the cached speaker.
- `cache_spk_cond`: GPT speaker conditioning.
- `cache_s2mel_style`: S2Mel style vector (CAMPPlus).
- `cache_mel`: Reference mel-spectrogram.
- `cache_emo_cond`: Emotion conditioning embedding.

If the input `spk_audio_prompt` matches the cached path, the system skips feature extraction (SeamlessM4T, CAMPPlus) and uses cached tensors.

**Sources:** [indextts/infer_v2.py:422-494](), [indextts/infer_v2_5.py:534-606]()

---

## IndexTTS (v1.5) API

The legacy `IndexTTS` class uses a GPT + VQ-VAE + BigVGAN pipeline without the S2Mel diffusion component.

### Initialization & Inference

| Method | Description |
|--------|-------------|
| `infer()` | Standard synthesis processing segments sequentially. |
| `infer_fast()` | Parallel synthesis using segment bucketing for high throughput. |

**Sources:** [indextts/infer.py:27-133](), [indextts/infer.py:283-517](), [indextts/infer.py:519-683]()

---

## Advanced Text Processing

### Pronunciation Annotations
All versions support the `<Word|Pronunciation>` syntax.
- **v2:** Uses `TextNormalizer._protect_pronunciation_annotations` to prevent normalizers from expanding digits in pinyin (e.g., `XING2` becoming `XING二`).
- **v2.5:** Converts annotations into `SPECIAL_TOKEN_1` (English) or `SPECIAL_TOKEN_2` (Chinese) via `apply_pronunciation_annotations`.

**Example:**
`"Please say <hello|H EH 1 L OW 0> and <行|XING2>."`

**Sources:** [indextts/utils/front.py:143-171](), [indextts/infer_v2_5.py:52-72]()

### Text Normalization
The `TextNormalizer` class handles:
1. **Glossary:** Custom term mapping via `term_glossary`.
2. **Language Detection:** `use_chinese()` determines the normalization path.
3. **Protection:** `save_tech_terms` and `save_pinyin_tones` protect tokens from regex expansion.

**Sources:** [indextts/utils/front.py:12-258]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)

</details>



This document provides a high-level overview of the major architectural subsystems in IndexTTS. It describes the transition from the legacy v1.5 architecture to the current IndexTTS2 system and how the various neural models, text processors, and inference engines interact.

For detailed implementation of individual components, see the following sub-pages: IndexTTS2 Pipeline ([IndexTTS2 Inference Pipeline](#4.1)), IndexTTS v1.5 Pipeline ([IndexTTS v1.5 Inference Pipeline](#4.2)), Text Processing ([Text Processing and Normalization](#4.3)), GPT Acoustic Model ([GPT-based Acoustic Model](#4.4)), S2Mel Synthesis ([S2Mel Synthesis Component](#4.5)), BigVGAN Vocoder ([BigVGAN Vocoder](#4.6)), Emotion Control ([Emotion Control System](#4.7)), and Semantic Processing ([Semantic Processing](#4.8)).

## System Architecture Overview

IndexTTS has evolved into a multi-stage pipeline. While the legacy `IndexTTS` (v1.5) class focused on direct GPT-to-Mel synthesis, the new `IndexTTS2` orchestrator introduces a semantic bottleneck and a Diffusion Transformer (DiT) based synthesis stage for improved stability and emotional control.

**IndexTTS2 Core System Components**
```mermaid
graph TB
    subgraph "Main Orchestrator"
        IndexTTS2["IndexTTS2<br/>indextts/infer_v2.py<br/>indextts/infer_v2_5.py"]
    end
    
    subgraph "Text & Semantic Processing"
        TextNormalizer["TextNormalizer<br/>indextts/utils/front.py"]
        TextTokenizer["TextTokenizer<br/>indextts/utils/front.py"]
        SemanticCodec["EnhancedCodec<br/>indextts/codec/models.py"]
        W2VBERT["w2v-bert-2.0<br/>Wav2Vec2BertModel"]
    end
    
    subgraph "Acoustic Modeling"
        UnifiedVoiceV2["UnifiedVoice (GPT)<br/>indextts/gpt/model_v2.py"]
        S2Mel["S2Mel (DiT)<br/>indextts/s2mel/modules/commons.py"]
    end
    
    subgraph "Emotion & Style"
        QwenEmotion["QwenEmotion<br/>indextts/infer_v2.py"]
        CAMPPlus["CAMPPlus (Speaker ID)<br/>indextts/s2mel/modules/campplus/DTDNN.py"]
    end
    
    subgraph "Audio Synthesis"
        BigVGANV2["BigVGAN v2<br/>indextts/s2mel/modules/bigvgan/bigvgan.py"]
    end
    
    IndexTTS2 --> TextNormalizer
    IndexTTS2 --> UnifiedVoiceV2
    IndexTTS2 --> S2Mel
    IndexTTS2 --> BigVGANV2
    IndexTTS2 --> QwenEmotion
    
    UnifiedVoiceV2 --> SemanticCodec
    S2Mel --> CAMPPlus
    S2Mel --> BigVGANV2
```

Sources: [indextts/infer_v2.py:35-166](), [indextts/infer_v2_5.py:75-200](), [indextts/gpt/model_v2.py:19-20](), [indextts/codec/models.py:29-30]()

## Component Initialization Flow

The initialization process for `IndexTTS2` requires loading multiple foundation models (W2V-BERT, Qwen, MaskGCT/EnhancedCodec) alongside the custom trained weights. In v2.5, the system also detects `low_vram` status to optimize for GPUs with less than 10GB memory.

**IndexTTS2 Initialization Sequence**
```mermaid
sequenceDiagram
    participant Client
    participant I2 as IndexTTS2 (v2/v2.5)
    participant GPT as UnifiedVoice (GPT)
    participant S2M as S2Mel (DiT)
    participant EMO as QwenEmotion
    participant VOC as BigVGAN
    
    Client->>I2: __init__(cfg, model_dir, ...)
    I2->>I2: check_vram_status()
    I2->>EMO: load_model(qwen_emo_path)
    I2->>GPT: __init__(**cfg.gpt)
    I2->>GPT: post_init_gpt2_config(use_deepspeed, kv_cache)
    I2->>I2: build_semantic_model(w2v_bert)
    I2->>I2: build_semantic_codec(cfg.semantic_codec)
    I2->>S2M: MyModel(cfg.s2mel)
    I2->>S2M: setup_caches(max_batch_size, 8192)
    I2->>VOC: load_bigvgan(model_path)
    I2-->>Client: Ready for Inference
```

Sources: [indextts/infer_v2.py:36-166](), [indextts/infer_v2_5.py:76-200]()

## Core Component Descriptions

### IndexTTS2 Orchestrator
The `IndexTTS2` class ([indextts/infer_v2.py:35](), [indextts/infer_v2_5.py:75]()) manages the full pipeline. It handles the "4-mode" emotion control system, allowing users to specify emotions via reference audio, 8D vectors, text descriptions, or automatic extraction. It also integrates performance optimizations like `torch.compile` and `DeepSpeed`.

For details, see [IndexTTS2 Inference Pipeline](#4.1).

### Text Processing and Normalization
The pipeline uses `TextNormalizer` and `TextTokenizer` ([indextts/utils/front.py]()) to convert raw text into tokens. Version 2.5 introduces enhanced multilingual support via `nemo_text_normalize` ([indextts/infer_v2_5.py:26]()) and specialized pronunciation annotation handling ([indextts/infer_v2_5.py:52-72]()).

For details, see [Text Processing and Normalization](#4.3).

### GPT-based Acoustic Model
The `UnifiedVoice` model ([indextts/gpt/model_v2.py:19-20]()) acts as the autoregressive backbone. In v2/v2.5, it predicts semantic tokens from the `EnhancedCodec` or `MaskGCT` codebook. It utilizes a Transformer architecture with `ConformerEncoder` and `PerceiverResampler` for speaker conditioning ([indextts/gpt/model_v2.py:16-17]()).

For details, see [GPT-based Acoustic Model](#4.4).

### S2Mel Synthesis Component
`S2Mel` ([indextts/s2mel/modules/commons.py:24]()) is a non-autoregressive Diffusion Transformer (DiT) that converts semantic tokens into mel-spectrograms. It uses a `Conditional Flow Matching (CFM)` estimator ([indextts/infer_v2.py:155]()) to ensure high-fidelity prosody.

For details, see [S2Mel Synthesis Component](#4.5).

### BigVGAN Vocoder
The system uses `BigVGAN` ([indextts/s2mel/modules/bigvgan/bigvgan.py]()) for waveform synthesis. The implementation includes optional CUDA-accelerated kernels for alias-free activations ([indextts/infer_v2.py:119-121]()), enabling real-time synthesis.

For details, see [BigVGAN Vocoder](#4.6).

### Emotion Control System
The `QwenEmotion` class ([indextts/infer_v2.py:92]()) leverages a text-to-emotion model to map natural language descriptions into an 8-dimensional emotion vector that conditions the synthesis process.

For details, see [Emotion Control System](#4.7).

### Semantic Processing
IndexTTS2 relies on `w2v-bert-2.0` ([indextts/infer_v2.py:130]()) and semantic codecs like `EnhancedCodec` ([indextts/codec/models.py:29]()) to create a speaker-independent representation, enabling zero-shot cloning and disentangled emotion control.

For details, see [Semantic Processing](#4.8).

## Optimization and Inference Engines

The codebase provides multiple paths for performance optimization:
- **DeepSpeed**: Used in `UnifiedVoice.post_init_gpt2_config` ([indextts/infer_v2.py:114]()) to accelerate Transformer inference.
- **CUDA Kernels**: Fused kernels for BigVGAN activations ([indextts/infer_v2.py:116-125]()).
- **KV-Caching**: Managed within `GPT2InferenceModel` ([indextts/gpt/model_v2.py:46-55]()) to avoid redundant computations during autoregressive generation.
- **Low-VRAM Mode**: Automatic text chunking for GPUs with <10GB VRAM ([indextts/infer_v2_5.py:124-131]()).

Sources: [indextts/infer_v2.py:107-125](), [indextts/infer_v2_5.py:124-131](), [indextts/gpt/model_v2.py:46-55](), [indextts/utils/typical_sampling.py:4-30]()

---

# Page: IndexTTS2 Inference Pipeline

# IndexTTS2 Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)

</details>



This document describes the IndexTTS2 inference pipeline, covering both v2 and v2.5 implementations. It explains the complete speech synthesis flow from input text and audio prompts to generated audio waveforms, including speaker/emotion feature extraction, semantic processing, GPT-based generation, S2Mel synthesis, and neural vocoding.

For information about the legacy IndexTTS v1.5 pipeline, see [#4.2](). For details on individual components like the GPT model or S2Mel, see [#4.4]() and [#4.5]() respectively. For emotion control mechanisms, see [#4.7]().

---

## Pipeline Overview

The IndexTTS2 inference pipeline is implemented in the `IndexTTS2` class [indextts/infer_v2.py:35-782]() and [indextts/infer_v2_5.py:75-961](). It follows a multi-stage architecture that processes text and audio inputs through several neural network components.

### Natural Language to Code Entity Mapping

This diagram bridges high-level system concepts to the specific Python classes and methods in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputText["'Input Text'"]
        SpkPrompt["'Speaker Audio'"]
        EmoCtrl["'Emotion Control'"]
        Synthesis["'Audio Synthesis'"]
    end

    subgraph "Code Entity Space"
        TextProc["TextNormalizer.normalize()<br/>TextTokenizer.tokenize()"]
        FeatExtract["SeamlessM4TFeatureExtractor<br/>Wav2Vec2BertModel"]
        EmoLogic["QwenEmotion.inference()<br/>normalize_emo_vec()"]
        GPTGen["UnifiedVoice.inference_speech()"]
        MelSynth["MyModel (S2Mel)<br/>bigvgan (Vocoder)"]
    end

    InputText -.-> TextProc
    SpkPrompt -.-> FeatExtract
    EmoCtrl -.-> EmoLogic
    Synthesis -.-> GPTGen
    Synthesis -.-> MelSynth
```

**Sources:** [indextts/infer_v2.py:35-782](), [indextts/infer_v2_5.py:75-961]()

### Detailed Data Flow

```mermaid
graph TB
    subgraph "Input Stage"
        TextIn["Text Input<br/>(ZH/EN/JA/ES/AR)"]
        SpkAudio["Speaker Audio Prompt<br/>(spk_audio_prompt)"]
        EmoAudio["Emotion Audio Prompt<br/>(emo_audio_prompt)"]
        EmoVec["Emotion Vector<br/>(8 dimensions)"]
        EmoText["Emotion Text<br/>(use_emo_text)"]
    end
    
    subgraph "Text Processing"
        TextNorm["TextNormalizer<br/>normalize()"]
        TextToken["TextTokenizer<br/>tokenize()"]
        Pronounce["apply_pronunciation_annotations()<br/>(v2.5 only)"]
        Segment["split_segments()<br/>max_text_tokens_per_segment"]
    end
    
    subgraph "Speaker Feature Extraction"
        SpkCache{{"Cache Check<br/>cache_spk_audio_prompt"}}
        SpkResample["Resample to 16kHz"]
        SpkExtract["SeamlessM4TFeatureExtractor"]
        SpkW2V["w2v-bert-2.0<br/>[B, T, 1024]"]
        SpkCodec["semantic_codec.quantize()<br/>MaskGCT / EnhancedCodec"]
        SpkStyle["CAMPPlus<br/>[B, 192]"]
    end
    
    subgraph "Emotion Feature Extraction"
        EmoCache{{"Cache Check"}}
        EmoFusion["merge_emovec()<br/>alpha blending<br/>+ emotion matrix"]
    end
    
    subgraph "GPT Generation"
        GPTInfer["gpt.inference_speech()<br/>UnifiedVoice<br/>codes: [B, T_mel]"]
        RemoveSilence["remove_long_silence()<br/>max_consecutive=30"]
    end
    
    subgraph "S2Mel Synthesis"
        S2MelVQ["semantic_codec.quantizer.vq2emb()"]
        S2MelLR["s2mel.models['length_regulator']<br/>1.72x expansion"]
        S2MelCFM["s2mel.models['cfm'].inference()<br/>DiT + WaveNet"]
    end
    
    subgraph "Vocoding"
        BigVGANVocoder["bigvgan(mel)<br/>BigVGAN v2"]
        Clamp["torch.clamp<br/>int16 range"]
    end
    
    TextIn --> TextNorm
    TextNorm --> Pronounce
    Pronounce --> TextToken
    TextToken --> Segment
    
    SpkAudio --> SpkCache
    SpkCache -->|"cache miss"| SpkResample
    SpkResample --> SpkExtract
    SpkExtract --> SpkW2V
    SpkW2V --> SpkCodec
    SpkExtract --> SpkStyle
    
    EmoAudio --> EmoCache
    EmoVec --> EmoFusion
    EmoText --> QwenEmo["QwenEmotion.inference()"]
    
    Segment --> GPTInfer
    EmoFusion --> GPTInfer
    
    GPTInfer --> RemoveSilence
    RemoveSilence --> S2MelVQ
    S2MelVQ --> S2MelLR
    S2MelLR --> S2MelCFM
    
    S2MelCFM --> BigVGANVocoder
    BigVGANVocoder --> Clamp
```

**Sources:** [indextts/infer_v2.py:422-703](), [indextts/infer_v2_5.py:532-860]()

---

## Initialization and Model Loading

The `IndexTTS2` constructor initializes the pipeline and detects hardware capabilities.

### Device and Precision Selection
The pipeline supports multiple backends with automatic fallback [indextts/infer_v2.py:62-82]():
1. **CUDA**: Default for NVIDIA GPUs. Uses FP16 (v2) or BF16 (v2.5) [indextts/infer_v2_5.py:98-102]().
2. **XPU**: Intel GPU support.
3. **MPS**: Apple Silicon (FP32 used to avoid overhead) [indextts/infer_v2.py:74-77]().
4. **CPU**: Fallback mode, FP32 only.

### Model Components

| Component | Class / Function | Role |
|-----------|------------------|------|
| **GPT** | `UnifiedVoice` | Autoregressive token generation [indextts/gpt/model_v2.py:323]() |
| **Semantic Codec** | `build_semantic_codec` / `EnhancedCodec` | Discrete feature quantization [indextts/codec/maskgct_codec.py:10](), [indextts/codec/models.py:29]() |
| **Semantic Model** | `Wav2Vec2BertModel` | High-level audio feature extraction [indextts/infer_v2.py:130]() |
| **S2Mel** | `MyModel` | Diffusion-based mel synthesis [indextts/s2mel/modules/commons.py:35]() |
| **Vocoder** | `bigvgan` | Mel-to-waveform conversion [indextts/s2mel/modules/bigvgan/__init__.py:8]() |

**Sources:** [indextts/infer_v2.py:36-189](), [indextts/infer_v2_5.py:76-224]()

---

## Inference Stages

### 1. Speaker & Emotion Feature Extraction
The pipeline extracts disentangled representations for speaker identity and emotion.

- **Speaker Identity**: Uses `w2v-bert-2.0` layer 17 hidden states [indextts/infer_v2.py:446](). Global style is captured by `CAMPPlus` [indextts/infer_v2.py:463]().
- **Emotion Control**: Supports 8D vectors, audio prompts, or text descriptions via `QwenEmotion` [indextts/infer_v2.py:734]().
- **Normalization**: `normalize_emo_vec` ensures emotion weights do not exceed stability thresholds (sum ≤ 0.8) [indextts/infer_v2.py:334-348]().

### 2. Semantic Processing
IndexTTS2 uses semantic codecs to bridge audio and text.
- **v2**: Uses `MaskGCT` style semantic codec [indextts/infer_v2.py:137]().
- **v2.5**: Uses `EnhancedCodec` with a Vocos backbone [indextts/infer_v2_5.py:168]().

### 3. GPT Generation
The GPT model generates mel codes autoregressively.
- **Optimization**: Supports `kv_cache`, `DeepSpeed` inference, and `torch.compile` [indextts/infer_v2.py:107-114, 158-160]().
- **Post-processing**: `remove_long_silence` truncates excessive silent tokens (token ID 52) to maintain natural rhythm [indextts/infer_v2.py:222-277]().

### 4. S2Mel Synthesis
Converts GPT codes to mel-spectrograms using Conditional Flow Matching (CFM).
- **Expansion**: Codes are expanded by a factor of `1.72` to match mel frame rates [indextts/infer_v2.py:637]().
- **Diffusion**: The `cfm` estimator uses a Diffusion Transformer (DiT) architecture with 25 steps by default [indextts/infer_v2.py:648]().

**Sources:** [indextts/infer_v2.py:422-650](), [indextts/infer_v2_5.py:532-808]()

---

## Memory and Performance Features

### Low-VRAM Mode
In v2.5, the pipeline automatically detects GPUs with less than 10GB VRAM [indextts/infer_v2_5.py:124-131](). When enabled, it forces long text to be split into smaller chunks to prevent `OutOfMemory` errors.

### Caching System
To optimize repeated synthesis, the system caches several intermediate tensors [indextts/infer_v2.py:198-205]():
- `cache_spk_cond`: Speaker semantic embeddings.
- `cache_s2mel_style`: CAMPPlus style vectors.
- `cache_s2mel_prompt`: S2Mel length-regulated prompts.
- `cache_mel`: Reference mel-spectrograms.

### CUDA Kernels
For BigVGAN, the pipeline can load custom fused CUDA kernels (`activation1d`) to accelerate the alias-free activation functions [indextts/infer_v2.py:116-125]().

**Sources:** [indextts/infer_v2.py:104-125](), [indextts/infer_v2_5.py:123-131]()

---

# Page: IndexTTS v1.5 Inference Pipeline

# IndexTTS v1.5 Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/infer.py](indextts/infer.py)
- [indextts/utils/front.py](indextts/utils/front.py)

</details>



## Purpose and Scope

This page documents the IndexTTS v1.5 inference pipeline, the legacy system implemented in [indextts/infer.py](). This is a straightforward autoregressive text-to-speech pipeline that performs zero-shot voice cloning without emotion control or semantic processing.

For the current IndexTTS2 system with emotion control and semantic processing, see [IndexTTS2 Inference Pipeline](). For text processing details shared by both systems, see [Text Processing and Normalization](). For the underlying GPT model architecture, see [GPT-based Acoustic Model]().

---

## Architecture Overview

The IndexTTS v1.5 pipeline follows a sequential processing flow from audio prompt and text input to synthesized audio output.

### Complete Pipeline Flow

```mermaid
graph TB
    Input["Audio Prompt + Text Input"]
    
    subgraph "IndexTTS Class Initialization"
        LoadConfig["Load config.yaml<br/>OmegaConf"]
        DeviceDetect["Device Detection<br/>CUDA/XPU/MPS/CPU"]
        LoadGPT["Load UnifiedVoice GPT<br/>gpt.pth checkpoint"]
        LoadVocoder["Load BigVGAN<br/>bigvgan checkpoint"]
        LoadText["Load TextNormalizer<br/>+ TextTokenizer (BPE)"]
    end
    
    subgraph "Audio Prompt Processing"
        AudioLoad["torchaudio.load<br/>Resample to 24kHz"]
        MelExtract["MelSpectrogramFeatures<br/>Extract mel-spectrogram"]
        CacheMel["Cache cond_mel<br/>self.cache_cond_mel"]
    end
    
    subgraph "Text Processing"
        Tokenize["TextTokenizer.tokenize<br/>BPE tokenization"]
        Segment["split_segments<br/>max_text_tokens_per_segment"]
        ConvertIDs["convert_tokens_to_ids<br/>torch.Tensor"]
    end
    
    subgraph "Per-Segment Inference Loop"
        GPTInference["gpt.inference_speech<br/>Generate mel codes<br/>do_sample, top_p, top_k"]
        RemoveSilence["remove_long_silence<br/>Shrink silent_token=52"]
        GPTForward["gpt forward pass<br/>return_latent=True<br/>Generate latent"]
        BigVGAN["bigvgan vocoder<br/>latent → waveform"]
    end
    
    Concat["torch.cat wavs<br/>Concatenate segments"]
    Output["torchaudio.save<br/>24kHz int16 audio"]
    
    Input --> AudioLoad
    Input --> Tokenize
    
    AudioLoad --> MelExtract
    MelExtract --> CacheMel
    
    Tokenize --> Segment
    Segment --> ConvertIDs
    
    CacheMel --> GPTInference
    ConvertIDs --> GPTInference
    
    GPTInference --> RemoveSilence
    RemoveSilence --> GPTForward
    CacheMel --> GPTForward
    GPTForward --> BigVGAN
    CacheMel --> BigVGAN
    
    BigVGAN --> Concat
    Concat --> Output
    
    LoadConfig --> LoadGPT
    LoadGPT --> LoadVocoder
    LoadVocoder --> LoadText
```

**Sources:** [indextts/infer.py:1-133](), [indextts/infer.py:302-502](), [indextts/infer.py:519-683]()

---

## Class Initialization

The `IndexTTS` class constructor initializes all models and processing components.

### Device and Precision Configuration

```mermaid
graph TD
    Init["IndexTTS.__init__"]
    
    CheckCUDA{"torch.cuda<br/>.is_available()"}
    CheckXPU{"torch.xpu<br/>.is_available()"}
    CheckMPS{"torch.mps<br/>.is_available()"}
    
    SetCUDA["device = 'cuda:0'<br/>use_fp16 = True<br/>use_cuda_kernel = True"]
    SetXPU["device = 'xpu'<br/>use_fp16 = True<br/>use_cuda_kernel = False"]
    SetMPS["device = 'mps'<br/>use_fp16 = False<br/>use_cuda_kernel = False"]
    SetCPU["device = 'cpu'<br/>use_fp16 = False<br/>use_cuda_kernel = False"]
    
    LoadModels["Load Models:<br/>• UnifiedVoice GPT<br/>• BigVGAN vocoder<br/>• TextNormalizer<br/>• TextTokenizer"]
    
    ConfigGPT["gpt.post_init_gpt2_config<br/>use_deepspeed, kv_cache, half"]
    
    Init --> CheckCUDA
    CheckCUDA -->|Yes| SetCUDA
    CheckCUDA -->|No| CheckXPU
    CheckXPU -->|Yes| SetXPU
    CheckXPU -->|No| CheckMPS
    CheckMPS -->|Yes| SetMPS
    CheckMPS -->|No| SetCPU
    
    SetCUDA --> LoadModels
    SetXPU --> LoadModels
    SetMPS --> LoadModels
    SetCPU --> LoadModels
    
    LoadModels --> ConfigGPT
```

**Key Initialization Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cfg_path` | str | "checkpoints/config.yaml" | Path to configuration file [indextts/infer.py:29]() |
| `model_dir` | str | "checkpoints" | Directory containing model checkpoints [indextts/infer.py:29]() |
| `use_fp16` | bool | True | Enable half-precision inference (auto-disabled on CPU/MPS) [indextts/infer.py:42-58]() |
| `device` | str | None | Target device; auto-detected if None [indextts/infer.py:40-60]() |
| `use_cuda_kernel` | bool | None | Enable BigVGAN CUDA kernels (CUDA only) [indextts/infer.py:43]() |

**Sources:** [indextts/infer.py:28-60](), [indextts/infer.py:62-65]()

### Model Loading Sequence

The initialization loads three primary components in order:

1. **UnifiedVoice GPT Model** [indextts/infer.py:80-100]()
   - Loads from `gpt_checkpoint` specified in config via `load_checkpoint` [indextts/infer.py:81-82]()
   - Configures GPT2 inference mode with optional DeepSpeed and KV-cache [indextts/infer.py:98-100]()
   - Applies `.half()` for FP16 mode [indextts/infer.py:85]()

2. **BigVGAN Vocoder** [indextts/infer.py:102-120]()
   - Loads from `bigvgan_checkpoint` [indextts/infer.py:113-115]()
   - Preloads CUDA kernels if `use_cuda_kernel` is enabled [indextts/infer.py:105-108]()
   - Removes weight normalization for inference via `remove_weight_norm()` [indextts/infer.py:118]()
   - Set to evaluation mode [indextts/infer.py:119]()

3. **Text Processing Components** [indextts/infer.py:121-126]()
   - `TextNormalizer`: Language detection and normalization [indextts/infer.py:122-123]()
   - `TextTokenizer`: BPE tokenization using `bpe_model` [indextts/infer.py:125]()

**Sources:** [indextts/infer.py:80-126]()

---

## Audio Prompt Processing

The audio prompt undergoes preprocessing to extract mel-spectrogram conditioning features.

### Audio Prompt Cache System

```mermaid
graph LR
    CheckCache{"cache_audio_prompt<br/>== audio_prompt?"}
    
    LoadAudio["torchaudio.load<br/>Load audio file"]
    Mono["torch.mean(dim=0)<br/>Convert to mono"]
    Resample["torchaudio.transforms<br/>.Resample(sr, 24000)"]
    Truncate["Truncate to 50s max<br/>max_audio_samples"]
    ExtractMel["MelSpectrogramFeatures<br/>Extract mel-spectrogram"]
    Cache["Update cache:<br/>• cache_audio_prompt<br/>• cache_cond_mel"]
    
    UseCached["Use cached:<br/>self.cache_cond_mel"]
    
    GPTInput["Pass to GPT as<br/>auto_conditioning"]
    
    CheckCache -->|Different| LoadAudio
    CheckCache -->|Same| UseCached
    
    LoadAudio --> Mono
    Mono --> Resample
    Resample --> Truncate
    Truncate --> ExtractMel
    ExtractMel --> Cache
    
    Cache --> GPTInput
    UseCached --> GPTInput
```

**Processing Steps:**

1. **Cache Check** [indextts/infer.py:302-327](), [indextts/infer.py:528-544]()
   - If `cache_audio_prompt` matches current prompt, reuse cached mel.
   - Avoids redundant processing for repeated prompts.

2. **Audio Loading** [indextts/infer.py:303-316](), [indextts/infer.py:529-533]()
   - Load audio file with `torchaudio.load()`.
   - Convert to mono by averaging channels.
   - Resample to 24000 Hz.

3. **Length Truncation** [indextts/infer.py:309-315]()
   - Maximum duration: 50 seconds (defined by `max_audio_samples`).
   - Prevents excessive memory usage.

4. **Mel-Spectrogram Extraction** [indextts/infer.py:317](), [indextts/infer.py:534]()
   - Uses `MelSpectrogramFeatures` class.
   - Produces conditioning tensor for GPT.
   - Shape: `[1, n_mels, time_frames]`.

**Sources:** [indextts/infer.py:128-129](), [indextts/infer.py:302-327](), [indextts/infer.py:528-544]()

---

## Text Processing Pipeline

Text processing follows the shared pipeline described in [Text Processing and Normalization]().

### Text-to-Tokens Flow

```mermaid
graph TB
    RawText["Input Text"]
    
    Tokenize["TextTokenizer.tokenize<br/>Returns List of token strings"]
    
    Segment["TextTokenizer.split_segments<br/>max_text_tokens_per_segment"]
    
    SegmentLoop["For each segment:"]
    
    ConvertIDs["convert_tokens_to_ids<br/>token strings → token IDs"]
    
    ToTensor["torch.tensor(dtype=int32)<br/>.unsqueeze(0)"]
    
    PadTokens["pad_tokens_cat<br/>(for fast inference only)<br/>Pad to max length"]
    
    GPTInput["GPT Input:<br/>text_tokens [B, seq_len]"]
    
    RawText --> Tokenize
    Tokenize --> Segment
    Segment --> SegmentLoop
    SegmentLoop --> ConvertIDs
    ConvertIDs --> ToTensor
    ToTensor --> PadTokens
    PadTokens --> GPTInput
```

**Key Methods:**

| Method | Input | Output | Description |
|--------|-------|--------|-------------|
| `tokenizer.tokenize()` | str | List[str] | BPE tokenization, returns token symbols [indextts/infer.py:333]() |
| `tokenizer.split_segments()` | List[str], int | List[List[str]] | Split into segments by max token count [indextts/infer.py:334]() |
| `tokenizer.convert_tokens_to_ids()` | List[str] | List[int] | Convert token symbols to integer IDs [indextts/infer.py:338]() |

**Segmentation Strategy:**

The text is split into segments to manage memory usage and maintain quality. The `max_text_tokens_per_segment` parameter controls segment size:

- **Default:** 120 tokens (standard `infer()`) [indextts/infer.py:523]()
- **Fast inference:** 100 tokens (default for `infer_fast()`) [indextts/infer.py:287]()
- **Recommendation:** 80-200 tokens for optimal quality/memory balance.

**Sources:** [indextts/infer.py:333-383](), [indextts/infer.py:548-584]()

---

## GPT Mel Code Generation

The GPT model generates discrete mel-spectrogram codes through autoregressive sampling.

### Mel Code Generation Process

```mermaid
graph TB
    Inputs["Inputs:<br/>• auto_conditioning (mel)<br/>• text_tokens<br/>• cond_mel_lengths"]
    
    GPTMethod["gpt.inference_speech<br/>UnifiedVoice.inference_speech"]
    
    Params["Generation Parameters:<br/>• do_sample=True<br/>• top_p=0.8<br/>• top_k=30<br/>• temperature=1.0<br/>• num_beams=3<br/>• repetition_penalty=10.0<br/>• max_generate_length=600"]
    
    Autoregressive["Autoregressive Generation:<br/>Token-by-token sampling<br/>Until stop_mel_token or max_length"]
    
    Codes["codes: [1, seq_len]<br/>Discrete mel codes<br/>Vocab size: 8192"]
    
    CheckStop{"Last token ==<br/>stop_mel_token?"}
    
    Warning["RuntimeWarning:<br/>Exceeded max_mel_tokens"]
    
    Continue["Continue to<br/>latent generation"]
    
    Inputs --> GPTMethod
    Params --> GPTMethod
    GPTMethod --> Autoregressive
    Autoregressive --> Codes
    
    Codes --> CheckStop
    CheckStop -->|No| Warning
    CheckStop -->|Yes| Continue
    Warning --> Continue
```

**Generation Parameters:**

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `do_sample` | True | bool | Enable sampling vs greedy decoding [indextts/infer.py:343]() |
| `top_p` | 0.8 | 0.0-1.0 | Nucleus sampling threshold [indextts/infer.py:344]() |
| `top_k` | 30 | int | Top-K sampling limit [indextts/infer.py:345]() |
| `temperature` | 1.0 | float | Sampling temperature [indextts/infer.py:346]() |
| `num_beams` | 3 | int | Beam search width [indextts/infer.py:347]() |
| `repetition_penalty` | 10.0 | float | Penalty for repeated tokens [indextts/infer.py:348]() |
| `max_mel_tokens` | 600 | int | Maximum output length [indextts/infer.py:350]() |

**Mel Code Vocabulary:**

- **Codebook size:** 8192 entries.
- **Special tokens:**
  - `stop_mel_token`: Marks end of generation (loaded from config) [indextts/infer.py:65]().
  - Silent token: 52 (used in silence removal) [indextts/infer.py:134]().

**Sources:** [indextts/infer.py:342-414](), [indextts/infer.py:555-607]()

---

## Long Silence Removal

After mel code generation, the pipeline removes excessive consecutive silent tokens to prevent artifacts.

### Silence Removal Algorithm

```mermaid
graph TD
    Input["codes: [B, T]<br/>Batch of mel codes"]
    
    ForEach["For each sequence in batch:"]
    
    FindStop["Find stop_mel_token position<br/>or use full length"]
    
    CountSilent["Count silent_token (52)<br/>occurrences"]
    
    CheckCount{"count ><br/>max_consecutive (30)?"}
    
    KeepShort["Keep sequence as-is<br/>(short silence)"]
    
    Process["Shrink silence:<br/>Keep max 10 consecutive<br/>silent tokens"]
    
    BuildNew["Build new code list:<br/>ncode_idx indices"]
    
    PadSeq["pad_sequence<br/>to max length<br/>with stop_mel_token"]
    
    Output["codes: [B, T']<br/>code_lens: [B]<br/>Cleaned sequences"]
    
    Input --> ForEach
    ForEach --> FindStop
    FindStop --> CountSilent
    CountSilent --> CheckCount
    
    CheckCount -->|No| KeepShort
    CheckCount -->|Yes| Process
    
    Process --> BuildNew
    BuildNew --> PadSeq
    KeepShort --> PadSeq
    
    PadSeq --> Output
```

**Algorithm Details:**

The `remove_long_silence()` method [indextts/infer.py:134-189]() performs the following:

1. **Find sequence endpoints:**
   - Locate `stop_mel_token` position or use full length [indextts/infer.py:146-150]().
   - Process only up to stop token.

2. **Count silent tokens:**
   - `silent_token = 52` (specific mel-spectrogram code for silence) [indextts/infer.py:134]().
   - If count > `max_consecutive = 30`, trigger shrinking [indextts/infer.py:153]().

3. **Shrink consecutive silence:**
   - Keep at most 10 consecutive silent tokens [indextts/infer.py:163-165]().
   - Preserve all non-silent tokens.
   - Build index list of tokens to keep.

4. **Reconstruct sequences:**
   - Pad to maximum batch length using `stop_mel_token` via `pad_sequence` [indextts/infer.py:186]().
   - Return cleaned codes and actual lengths.

**Sources:** [indextts/infer.py:134-189](), [indextts/infer.py:437-442](), [indextts/infer.py:626-630]()

---

## Latent Generation

The GPT model's forward pass converts mel codes into continuous latent representations.

### GPT Forward Pass for Latents

```mermaid
graph LR
    Inputs["Inputs:<br/>• auto_conditioning<br/>• text_tokens<br/>• codes (cleaned)<br/>• code_lens<br/>• cond_mel_lengths"]
    
    GPTForward["gpt.__call__<br/>Forward pass with<br/>return_latent=True"]
    
    Conditioning["Conditioning Processing:<br/>• Encode auto_conditioning<br/>• Encode text tokens<br/>• Fuse conditioning"]
    
    CodeEmbed["Embed mel codes:<br/>mel_embedding layer"]
    
    GPT2["GPT2 Transformer:<br/>24 layers<br/>20 attention heads<br/>1280 dimensions"]
    
    ExtractLatent["Extract latent:<br/>Before final projection<br/>Shape: [1, T, 1024]"]
    
    Latent["latent: [1, T, 1024]<br/>Continuous representation"]
    
    Inputs --> GPTForward
    GPTForward --> Conditioning
    Conditioning --> CodeEmbed
    CodeEmbed --> GPT2
    GPT2 --> ExtractLatent
    ExtractLatent --> Latent
```

**Processing Steps:**

1. **Conditioning Encoding** [indextts/infer.py:447-454]()
   - Encode audio prompt mel-spectrogram (`auto_conditioning`).
   - Encode text tokens.
   - Fuse into conditioning representation.

2. **Code Embedding**
   - Mel codes (discrete) → embedded vectors.
   - Compression factor applied: `mel_length_compression` [indextts/infer.py:448]().

3. **GPT2 Transformer Processing**
   - 24-layer transformer.
   - Attends to conditioning and code sequence.
   - Generates contextualized representations.

4. **Latent Extraction**
   - Extract pre-projection hidden states.
   - Shape: `[1, time_steps, 1024]`.
   - This latent feeds into BigVGAN vocoder.

**Key Parameters:**

- `return_latent=True`: Returns latent instead of logits [indextts/infer.py:447]().
- `clip_inputs=False`: Skip input length clipping [indextts/infer.py:447]().

**Sources:** [indextts/infer.py:447-454](), [indextts/infer.py:636-643]()

---

## Vocoding with BigVGAN

The final stage converts latent representations into audio waveforms using the BigVGAN vocoder.

### BigVGAN Vocoding Process

```mermaid
graph TB
    Inputs["Inputs:<br/>• latent [1, T, 1024]<br/>• auto_conditioning.transpose(1,2)"]
    
    BigVGANCall["bigvgan.__call__<br/>BigVGAN Generator"]
    
    UpSample["Upsample latent:<br/>T → T * 256 samples<br/>using transposed convolutions"]
    
    ResBlocks["Residual Blocks:<br/>• Multi-receptive field<br/>• Snake activation<br/>• Anti-aliasing"]
    
    CUDAKernel{"use_cuda_kernel?"}
    
    FusedAct["CUDA fused activation:<br/>Faster anti-alias + snake"]
    
    TorchAct["PyTorch activation:<br/>Standard operations"]
    
    FinalConv["Final convolution:<br/>→ waveform [1, samples]"]
    
    Clamp["torch.clamp:<br/>32767 * wav<br/>to int16 range"]
    
    Output["Audio waveform:<br/>24kHz, int16"]
    
    Inputs --> BigVGANCall
    BigVGANCall --> UpSample
    UpSample --> ResBlocks
    ResBlocks --> CUDAKernel
    
    CUDAKernel -->|Yes| FusedAct
    CUDAKernel -->|No| TorchAct
    
    FusedAct --> FinalConv
    TorchAct --> FinalConv
    
    FinalConv --> Clamp
    Clamp --> Output
```

**BigVGAN Architecture Details:**

- **Input:** Latent representation `[1, time, 1024]` [indextts/infer.py:478]().
- **Output:** Waveform `[1, samples]` at 24kHz.
- **Mel bands:** 80-band mel-spectrogram aligned.
- **Upsampling factor:** 256x (latent time → audio samples).

**Optional CUDA Kernel Optimization:**

If `use_cuda_kernel=True` [indextts/infer.py:102-111]():
- Preloads custom CUDA kernels via `indextts.BigVGAN.alias_free_activation.cuda.load`.
- Fuses anti-aliasing and snake activation operations.
- Significantly faster on CUDA devices.
- Falls back to PyTorch operations if loading fails.

**Output Clamping:** [indextts/infer.py:488]()

```python
wav = torch.clamp(32767 * wav, -32767.0, 32767.0)
```

Scales and clamps to int16 range for audio file output.

**Sources:** [indextts/infer.py:102-120](), [indextts/infer.py:476-479](), [indextts/infer.py:646-650]()

---

## Fast Inference Mode

The `infer_fast()` method implements batched inference for significantly faster processing of long texts.

### Fast Inference Architecture

```mermaid
graph TB
    Input["Input Text + Audio Prompt"]
    
    Segment["Split into segments:<br/>max_text_tokens_per_segment<br/>Default: 100 tokens"]
    
    Bucket["Bucket segments by length:<br/>bucket_segments()<br/>bucket_max_size=4"]
    
    subgraph "Batch Processing Loop"
        PadBatch["Pad segments to batch:<br/>pad_tokens_cat()"]
        
        GPTBatch["Batch GPT inference:<br/>Multiple segments at once<br/>Generate mel codes"]
        
        GPTLatent["GPT latent generation:<br/>Sequential per segment<br/>return_latent=True"]
    end
    
    ChunkLatents["Chunk latents:<br/>chunk_size=2<br/>For vocoder processing"]
    
    VocoderLoop["Vocoder loop:<br/>torch.cat(chunk)<br/>bigvgan(latent)"]
    
    Concat["Concatenate all wavs:<br/>torch.cat(wavs, dim=1)"]
    
    Output["24kHz Audio Output"]
    
    Input --> Segment
    Segment --> Bucket
    Bucket --> PadBatch
    PadBatch --> GPTBatch
    GPTBatch --> GPTLatent
    GPTLatent --> ChunkLatents
    ChunkLatents --> VocoderLoop
    VocoderLoop --> Concat
    Concat --> Output
```

**Key Optimizations:**

### 1. Segment Bucketing [indextts/infer.py:191-247]()

The `bucket_segments()` method groups segments by length:

- **Purpose:** Minimize padding overhead in batched operations.
- **Algorithm:**
  - Sort segments by token count [indextts/infer.py:206]().
  - Group similar-length segments together.
  - Create buckets with `bucket_max_size` segments each [indextts/infer.py:218]().
  - Factor: 1.5x length difference threshold [indextts/infer.py:221]().

### 2. Batched GPT Inference [indextts/infer.py:388-416]()

Process multiple segments simultaneously:

```python
# Pad to same length
batch_text_tokens = self.pad_tokens_cat(item_tokens)

# Single batched GPT call
temp_codes = self.gpt.inference_speech(
    auto_conditioning, 
    batch_text_tokens,
    cond_mel_lengths=cond_mel_lengths,
    # ... generation parameters
)
```

**Benefits:**
- 2-10x speed improvement for long texts.
- GPU parallelism across segments.
- Reduced memory transfers.

### 3. Chunked Vocoding [indextts/infer.py:458-481]()

Process latents in chunks:

```python
chunk_size = 2
chunk_latents = [all_latents[i: i + chunk_size] 
                 for i in range(0, len(all_latents), chunk_size)]

for items in chunk_latents:
    latent = torch.cat(items, dim=1)
    wav, _ = self.bigvgan(latent, auto_conditioning.transpose(1, 2))
```

**Trade-offs:**

| Parameter | Lower Value | Higher Value |
|-----------|-------------|--------------|
| `max_text_tokens_per_segment` | More batches, faster, higher VRAM | Fewer batches, slower, closer to standard quality |
| `bucket_max_size` | Fewer segments per batch, slower | More segments per batch, faster, higher VRAM |

**Sources:** [indextts/infer.py:191-247](), [indextts/infer.py:283-516]()

---

## Inference Method Comparison

The IndexTTS class provides two inference methods with different performance characteristics.

### Standard vs Fast Inference

| Aspect | `infer()` | `infer_fast()` |
|--------|-----------|----------------|
| **Processing** | Sequential, one segment at a time | Batched, multiple segments together |
| **Default max tokens/segment** | 120 [indextts/infer.py:523]() | 100 [indextts/infer.py:287]() |
| **GPU utilization** | Lower, sequential | Higher, parallel |
| **Speed** | Baseline (1x) | 2-10x faster |
| **VRAM usage** | Lower | Higher |
| **Quality** | Best | Slightly lower (due to aggressive batching) |
| **Bucketing** | None | Yes, by segment length |
| **Best for** | High quality, limited VRAM | Speed, batch processing |

### Method Signatures

**Standard Inference:**
```python
def infer(self, audio_prompt, text, output_path, 
          verbose=False, max_text_tokens_per_segment=120,
          **generation_kwargs)
```

**Fast Inference:**
```python
def infer_fast(self, audio_prompt, text, output_path,
               verbose=False, max_text_tokens_per_segment=100,
               segments_bucket_max_size=4, **generation_kwargs)
```

**Sources:** [indextts/infer.py:283-516](), [indextts/infer.py:519-683]()

---

## Performance Metrics and Timing

Both inference methods track detailed timing information for profiling.

### Timing Breakdown

```mermaid
graph LR
    Start["start_time"]
    
    AudioProc["Audio Processing:<br/>• Load audio<br/>• Extract mel<br/>• Or use cache"]
    
    TextProc["Text Processing:<br/>• Tokenization<br/>• Segmentation"]
    
    GPTGen["GPT Generation:<br/>gpt_gen_time"]
    
    GPTForward["GPT Forward:<br/>gpt_forward_time"]
    
    Vocoder["BigVGAN:<br/>bigvgan_time"]
    
    SaveAudio["Save Audio:<br/>torchaudio.save"]
    
    End["end_time"]
    
    Start --> AudioProc
    AudioProc --> TextProc
    TextProc --> GPTGen
    GPTGen --> GPTForward
    GPTForward --> Vocoder
    Vocoder --> SaveAudio
    SaveAudio --> End
```

**Reported Metrics:**

After inference, the pipeline prints:

```python
print(f">> Reference audio length: {ref_seconds:.2f} seconds")
print(f">> gpt_gen_time: {gpt_gen_time:.2f} seconds")
print(f">> gpt_forward_time: {gpt_forward_time:.2f} seconds")
print(f">> bigvgan_time: {bigvgan_time:.2f} seconds")
print(f">> Total inference time: {total_time:.2f} seconds")
print(f">> Generated audio length: {wav_length:.2f} seconds")
print(f">> RTF: {total_time / wav_length:.4f}")
```

**Real-Time Factor (RTF):**
- RTF < 1.0: Faster than real-time.
- RTF = 1.0: Real-time generation.
- RTF > 1.0: Slower than real-time.

**Sources:** [indextts/infer.py:355-357](), [indextts/infer.py:492-502](), [indextts/infer.py:568-570](), [indextts/infer.py:659-665]()

---

## Cache System

The IndexTTS v1.5 pipeline implements a simple but effective cache for audio prompt mel-spectrograms.

### Cache Implementation

```mermaid
graph TD
    InferCall["infer() or infer_fast() called"]
    
    CheckCache{"self.cache_audio_prompt<br/>== audio_prompt?"}
    
    ProcessAudio["Process Audio:<br/>• Load & resample<br/>• Extract mel-spectrogram<br/>• Update cache"]
    
    UseCache["Use Cached:<br/>self.cache_cond_mel"]
    
    Proceed["Proceed with inference"]
    
    InferCall --> CheckCache
    CheckCache -->|Different or None| ProcessAudio
    CheckCache -->|Same| UseCache
    ProcessAudio --> Proceed
    UseCache --> Proceed
```

**Cache Variables:**

- `self.cache_audio_prompt`: Path to cached audio file [indextts/infer.py:128]().
- `self.cache_cond_mel`: Cached mel-spectrogram tensor [indextts/infer.py:129]().

**Benefits:**

1. **Repeated synthesis:** When synthesizing multiple texts with the same voice, mel extraction happens only once.
2. **Web UI usage:** Users frequently synthesize multiple texts with the same reference audio.
3. **Speed improvement:** Skips audio loading, resampling, and mel extraction.

**Cache Invalidation:**

Cache is invalidated when:
- Audio prompt path changes.
- Class instance is recreated.

**Sources:** [indextts/infer.py:128-129](), [indextts/infer.py:302-327](), [indextts/infer.py:528-544]()

---

## Differences from IndexTTS2

The IndexTTS v1.5 pipeline is significantly simpler than the IndexTTS2 system.

### Key Architectural Differences

| Feature | IndexTTS v1.5 | IndexTTS2 |
|---------|---------------|-----------|
| **Emotion Control** | None | 4 methods (audio, vector, text, auto) |
| **Emotion System** | N/A | QwenEmotion + emotion/speaker matrices |
| **Semantic Processing** | None | w2v-bert-2.0 + MaskGCT codec |
| **Intermediate Synthesis** | Direct latent → vocoder | S2Mel DiT architecture |
| **Cache System** | Single mel-spectrogram | 5-component cache (speaker, emotion, s2mel) |
| **Style Encoding** | None | CAMPPlus style extraction |
| **Conditioning** | Single mel prompt | Multi-modal conditioning fusion |

### Pipeline Comparison

**IndexTTS v1.5 Flow:**
```
Audio Prompt → Mel → GPT → Codes → Latent → BigVGAN → Audio
Text → Tokens → GPT
```

**IndexTTS2 Flow:**
```
Audio Prompt → Mel → Semantic Features → GPT → Codes → S2Mel → BigVGAN → Audio
                  ↓
              Style Encoding → Speaker Matrix
                  ↓
              Emotion Processing → Emotion Matrix
                  ↓
              Multi-modal Fusion → Conditioning
Text → Tokens → GPT
     ↓
Emotion Text → QwenEmotion → Emotion Vector
```

### Model Components Comparison

**IndexTTS v1.5 Components:**
1. UnifiedVoice GPT (24 layers, 1280 dim) [indextts/infer.py:80]()
2. BigVGAN vocoder [indextts/infer.py:112]()
3. TextNormalizer + TextTokenizer [indextts/infer.py:122-125]()

**IndexTTS2 Additional Components:**
1. SeamlessM4TFeatureExtractor
2. w2v-bert-2.0 semantic model
3. MaskGCT semantic codec
4. QwenEmotion (0.6B parameters)
5. CAMPPlus style encoder
6. S2Mel DiT synthesis module
7. Emotion/speaker matrices

**Sources:** [indextts/infer.py:1-691]()

---

# Page: Text Processing and Normalization

# Text Processing and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/gpt/model_v2_5.py](indextts/gpt/model_v2_5.py)
- [indextts/infer.py](indextts/infer.py)
- [indextts/utils/front.py](indextts/utils/front.py)
- [indextts/utils/ja_g2p.py](indextts/utils/ja_g2p.py)
- [indextts/utils/nemo_tn.py](indextts/utils/nemo_tn.py)
- [indextts/utils/tokenizer.py](indextts/utils/tokenizer.py)

</details>



## Purpose and Scope

This document describes the text processing pipeline that prepares input text for synthesis in IndexTTS. The pipeline handles multilingual text normalization, language detection, tokenization using BPE (Byte Pair Encoding) or tiktoken, and intelligent text segmentation. This preprocessing stage is shared across IndexTTS v1.5, IndexTTS2, and IndexTTS2.5 systems.

For information about how processed text flows into the acoustic models, see [4.4 GPT-based Acoustic Model](). For details on multilingual support features, see [5.3 Multilingual Support](). For segmentation strategies and parameter tuning, see [5.2 Text Segmentation Strategies]().

---

## Architecture Overview

The text processing pipeline consists of three sequential stages implemented in `indextts/utils/front.py` and `indextts/utils/tokenizer.py`.

```mermaid
graph TB
    RawText["Raw Input Text<br/>(Mixed Multilingual)"]
    
    subgraph TextNormalizer["TextNormalizer Class"]
        LangDetect["use_chinese()<br/>Language Detection"]
        G2PProt["_protect_pronunciation_annotations()<br/>Pinyin/G2P Protection"]
        CNPath["Chinese Normalization Path<br/>(WeTextProcessing/tn.chinese)"]
        ENPath["English Normalization Path<br/>(WeTextProcessing/tn.english)"]
        NeMoPath["NeMo-based Multilingual Path<br/>(AR, ES, EN, ZH)"]
    end
    
    subgraph TextTokenizer["TextTokenizer / WhisperTokenizer"]
        PreProcess["tokenize_by_CJK_char<br/>Pre-tokenizer"]
        BPE["SentencePiece / tiktoken<br/>(12000 or 50000+ vocab)"]
        PostProcess["de_tokenized_by_CJK_char<br/>Post-processor"]
    end
    
    subgraph Segmentation["Text Segmentation"]
        SplitLogic["split_segments_by_token()<br/>4-tier hierarchy"]
        Merge["Merge adjacent small segments"]
    end
    
    TokenIDs["Token ID Sequences<br/>Ready for GPT"]
    
    RawText --> LangDetect
    LangDetect --> G2PProt
    G2PProt -->|"Chinese detected"| CNPath
    G2PProt -->|"English detected"| ENPath
    G2PProt -->|"Multilingual"| NeMoPath
    CNPath --> PreProcess
    ENPath --> PreProcess
    NeMoPath --> PreProcess
    PreProcess --> BPE
    BPE --> PostProcess
    PostProcess --> SplitLogic
    SplitLogic --> Merge
    Merge --> TokenIDs
```

**Sources:** [indextts/utils/front.py:12-437](), [indextts/utils/nemo_tn.py:85-153](), [indextts/utils/tokenizer.py:222-263]()

---

## TextNormalizer Class

The `TextNormalizer` class handles language-specific text normalization with protection mechanisms for special patterns and technical terminology.

### Language Detection

The `use_chinese()` method determines the normalization path using a multi-criteria approach:

| Criterion | Logic | Return Value |
|-----------|-------|--------------|
| Chinese characters present | Match `[\u4e00-\u9fff]` | `True` |
| No alphabetic characters | No `[a-zA-Z]` match | `True` |
| Email address | Match email pattern | `True` |
| Pinyin tones present | Match `PINYIN_TONE_PATTERN` | `True` |
| Otherwise | Has alphabetic characters | `False` |

**Sources:** [indextts/utils/front.py:106-114]()

### Protection Mechanisms

IndexTTS implements several "protection" layers to prevent the underlying normalizers from corrupting specific patterns.

#### 1. Pronunciation Annotation Protection
The system supports a specific syntax `<word|pronunciation>` (e.g., `<行|XING2>`). The method `_protect_pronunciation_annotations()` replaces these with unique alpha-placeholders (e.g., `PRONPLACEHOLDERaPRONPLACEHOLDER`) before normalization to prevent the normalizer from expanding digits or symbols inside the annotation.
**Sources:** [indextts/utils/front.py:141-171]()

#### 2. Technical Term and Pinyin Protection
- **Technical Terms:** `TECH_TERM_PATTERN` matches strings like `GPT-5-nano` to prevent hyphens being treated as minus signs. [indextts/utils/front.py:94-100]()
- **Pinyin Tones:** `PINYIN_TONE_PATTERN` matches syllables with tone numbers (1-5) to ensure pinyin is preserved as-is. [indextts/utils/front.py:82-87]()

#### 3. Name Entity Protection
The `NAME_PATTERN` matches Chinese names with middle dots or hyphens (e.g., `克里斯托弗·诺兰`). These are protected during normalization to ensure they aren't incorrectly split or modified.
**Sources:** [indextts/utils/front.py:88-92](), [indextts/utils/front.py:188]()

### NeMo-based Multilingual Normalization

For languages beyond Chinese and English (Arabic, Spanish, etc.), IndexTTS utilizes `nemo_text_processing`. This is managed by the `TextNormalizer` in `indextts/utils/nemo_tn.py`, which provides lazy-loading and caching of NeMo grammars.
**Sources:** [indextts/utils/nemo_tn.py:49-82](), [indextts/utils/nemo_tn.py:121-153]()

---

## Japanese G2P

Japanese text requires specific handling due to the complexity of Kanji readings. The `JapaneseG2PProcessor` uses `fugashi` (MeCab) to tokenize and optionally convert Kanji to Hiragana based on a `g2p_ratio`.

- **Tokenization:** Returns `(surface, reading_katakana)` pairs. [indextts/utils/ja_g2p.py:32-58]()
- **Conversion:** `kata2hira` converts the Katakana reading to Hiragana. [indextts/utils/ja_g2p.py:61-66]()
- **Augmentation:** Randomly replaces Kanji with readings to improve model robustness. [indextts/utils/ja_g2p.py:73-102]()

---

## Tokenization and Vocabulary

IndexTTS supports two primary tokenization methods depending on the model version.

### TextTokenizer (SentencePiece)
Used in v1.5 and v2. It wraps SentencePiece BPE with CJK-aware pre/post-processing to handle mixed-language text without tokenization artifacts.
- **Pre-tokenizer:** `tokenize_by_CJK_char` adds spaces around CJK characters. [indextts/utils/front.py:245-252]()
- **Vocabulary:** Typically 12,000 tokens, including 1,729 valid pinyin+tone combinations. [indextts/utils/front.py:254-293]()

### WhisperTokenizer (tiktoken)
Used in newer versions (v2.5). It extends the `tiktoken` BPE used by models like Whisper.
- **Special Tokens:** Includes tokens for languages (`<|zh|>`, `<|en|>`), audio events (`<|Laughter|>`), and TTS-specific vocal tokens (`<|TTS/B|>`). [indextts/utils/tokenizer.py:181-218]()
- **Context-Aware Decoding:** Implements `tokenize()` to group byte-level tokens into meaningful characters to avoid garbage characters during partial decoding. [indextts/utils/tokenizer.py:232-263]()

---

## Text Segmentation

Text segmentation splits long sequences into manageable chunks to optimize VRAM and maintain real-time speed.

### Segmentation Hierarchy
The `split_segments_by_token()` method implements a recursive four-tier hierarchy:
1.  **Sentence Boundaries:** `.`, `!`, `?`, `…`.
2.  **Clause Boundaries:** `,`.
3.  **Phrase Boundaries:** `-`.
4.  **Hard Break:** At `max_text_tokens_per_segment` (default 120-200).

**Sources:** [indextts/utils/front.py:344-422]()

---

## Code Entity Reference

```mermaid
classDiagram
    class TextNormalizer {
        +zh_normalizer
        +en_normalizer
        +normalize(text)
        +_protect_pronunciation_annotations(text)
        +use_chinese(text)
    }

    class TextTokenizer {
        +sp: SentencePieceProcessor
        +encode(text)
        +decode(ids)
    }

    class JapaneseG2PProcessor {
        +tagger: fugashi.Tagger
        +tokenize(text)
        +process_ja_text(text)
    }

    class WhisperTokenizer {
        +encode(text)
        +tokenize(text)
    }

    IndexTTS --> TextNormalizer : initializes
    IndexTTS --> TextTokenizer : initializes
    TextNormalizer ..> JapaneseG2PProcessor : used for JA
```

**Sources:** [indextts/infer.py:122-125](), [indextts/utils/front.py:12-116](), [indextts/utils/ja_g2p.py:5-14](), [indextts/utils/tokenizer.py:222-231]()

---

# Page: GPT-based Acoustic Model

# GPT-based Acoustic Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/conformer_encoder.py](indextts/gpt/conformer_encoder.py)
- [indextts/gpt/model.py](indextts/gpt/model.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/gpt/model_v2_5.py](indextts/gpt/model_v2_5.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)
- [indextts/utils/common.py](indextts/utils/common.py)
- [indextts/utils/feature_extractors.py](indextts/utils/feature_extractors.py)
- [indextts/utils/nemo_tn.py](indextts/utils/nemo_tn.py)
- [indextts/utils/typical_sampling.py](indextts/utils/typical_sampling.py)

</details>



This document covers the `UnifiedVoice` GPT-based acoustic model that serves as the core neural architecture for text-to-speech synthesis in IndexTTS. The model combines text and speech conditioning inputs through a transformer-based architecture to generate mel-spectrogram tokens across versions v1.5, v2, and v2.5.

For information about the vocoder that converts mel tokens to audio waveforms, see page 4.6. For details about text preprocessing and tokenization, see page 4.3.

## Architecture Overview

The GPT-based acoustic model centers around the `UnifiedVoice` class, which implements a transformer-based sequence-to-sequence architecture for converting text and audio conditioning into mel-spectrogram representations.

### Core Model Structure

```mermaid
graph TD
    subgraph "UnifiedVoice Model [indextts/gpt/model.py]"
        TextEmbedding["text_embedding<br/>nn.Embedding"]
        MelEmbedding["mel_embedding<br/>nn.Embedding"]
        CondEncoder["conditioning_encoder<br/>ConditioningEncoder"]
        
        subgraph "GPT2 Transformer"
            GPT2Model["gpt<br/>GPT2Model"]
            MelPosEmb["mel_pos_embedding<br/>LearnedPositionEmbeddings"]
            TextPosEmb["text_pos_embedding<br/>LearnedPositionEmbeddings"]
        end
        
        FinalNorm["final_norm<br/>nn.LayerNorm"]
        TextHead["text_head<br/>nn.Linear"]
        MelHead["mel_head<br/>nn.Linear"]
        
        TextEmbedding --> GPT2Model
        MelEmbedding --> GPT2Model
        CondEncoder --> GPT2Model
        MelPosEmb --> GPT2Model
        TextPosEmb --> GPT2Model
        
        GPT2Model --> FinalNorm
        FinalNorm --> TextHead
        FinalNorm --> MelHead
    end
    
    subgraph "Inference Model"
        GPT2InferenceModel["GPT2InferenceModel<br/>Optimized Generation"]
    end
    
    UnifiedVoice --> GPT2InferenceModel
```

**Sources:** [indextts/gpt/model.py:305-431]()

### Model Versions (v2 and v2.5)

The architecture evolved to support enhanced conditioning and multilingual capabilities:

*   **model.py**: Base implementation of `UnifiedVoice` and `GPT2InferenceModel`. [indextts/gpt/model.py:45-305]()
*   **model_v2.py**: Updated for IndexTTS2, integrating `LANGUAGE_DICT` for multilingual support and refined speaker conditioning. [indextts/gpt/model_v2.py:20-46]()
*   **model_v2_5.py**: The latest iteration for IndexTTS2.5, optimizing the `GPT2InferenceModel` for high-performance generation with specific attention to multilingual tokenization. [indextts/gpt/model_v2_5.py:20-45]()

### Model Dimensions and Configuration

The `UnifiedVoice` model is configured through `config.yaml` with production parameters optimized for high-quality synthesis:

| Parameter | Description | Production Value |
|-----------|-------------|------------------|
| `layers` | Transformer layers | 24 |
| `model_dim` | Hidden dimension | 1280 |
| `heads` | Attention heads | 20 |
| `max_text_tokens` | Max text sequence length | 600 |
| `max_mel_tokens` | Max mel sequence length | 1815 |
| `number_text_tokens` | Text vocabulary size (BPE) | 12000 |
| `number_mel_codes` | Mel codebook size | 8194 |
| `start_mel_token` | Start token for mel generation | 8192 |
| `stop_mel_token` | Stop token for mel generation | 8193 |
| `mel_length_compression` | Compression factor for mel tokens | 1024 |
| `condition_type` | Conditioning architecture | "conformer_perceiver" |

**Sources:** [indextts/gpt/model.py:306-331](), [indextts/infer_v2_5.py:119-122]()

## Conditioning Mechanisms

The model supports multiple conditioning approaches for incorporating speaker and style information from audio prompts.

### Conditioning Types

```mermaid
graph LR
    subgraph "Conditioning Input Processing"
        AudioPrompt["Audio Conditioning<br/>(b, 100, frames)"]
        
        subgraph "Conditioning Encoders"
            DefaultCond["ConditioningEncoder<br/>condition_type='default'"]
            PerceiverCond["ConditioningEncoder +<br/>PerceiverResampler<br/>condition_type='perceiver'"]
            ConformerCond["ConformerEncoder<br/>condition_type='conformer_encoder'"]
            ConformerPerceiver["ConformerEncoder +<br/>PerceiverResampler<br/>condition_type='conformer_perceiver'"]
        end
        
        AudioPrompt --> DefaultCond
        AudioPrompt --> PerceiverCond
        AudioPrompt --> ConformerCond
        AudioPrompt --> ConformerPerceiver
        
        DefaultCond --> CondLatents["Conditioning Latents<br/>(b, 1, model_dim)"]
        PerceiverCond --> CondLatents32["Conditioning Latents<br/>(b, 32, model_dim)"]
        ConformerCond --> CondLatents
        ConformerPerceiver --> CondLatents32
    end
```

**Sources:** [indextts/gpt/model.py:349-366](), [indextts/gpt/model.py:495-524]()

### Conditioning Encoder Implementation

The production system uses the `conformer_perceiver` conditioning type, which combines two components:

**ConformerEncoder** [indextts/gpt/conformer_encoder.py]():
- **Input:** Mel features `(batch, frames, spec_dim)` after transpose.
- **Architecture:** 6-block Conformer with `Conv2dSubsampling` input layer.
- **Processing:** `MultiHeadedAttention` [indextts/gpt/conformer/attention.py:26-35]() and `PositionwiseFeedForward` [indextts/gpt/conformer_encoder.py:20-37]().
- **Output:** `(batch, frames, 512)` sequence + attention mask.

**PerceiverResampler** [indextts/gpt/perceiver.py]():
- **Input:** Conformer output `(batch, frames, 512)` with attention mask.
- **Processing:** Cross-attention from 32 learned latent queries to input sequence via `Attend` class [indextts/gpt/perceiver.py:36-53]().
- **Configuration:** Perceiver multiplier = 2, uses attention masking for variable lengths.
- **Output:** Fixed-size `(batch, 32, 1280)` conditioning latents.

**Sources:** [indextts/gpt/model.py:215-241](), [indextts/gpt/model.py:352-363](), [indextts/gpt/conformer_encoder.py:170-188](), [indextts/gpt/perceiver.py:224-245]()

## Text and Mel Token Processing

### Embedding and Positional Encoding

```mermaid
graph TB
    subgraph "Text Processing"
        TextTokens["Text Tokens<br/>(b, text_len)"]
        TextTokens --> TextEmbedding["text_embedding<br/>nn.Embedding(12001, model_dim)"]
        TextTokens --> TextPosEmb["text_pos_embedding<br/>LearnedPositionEmbeddings"]
        TextEmbedding --> TextEmbOut["Text Embeddings + Positions"]
        TextPosEmb --> TextEmbOut
    end
    
    subgraph "Mel Processing"
        MelTokens["Mel Codes<br/>(b, mel_len)"]
        MelTokens --> MelEmbedding["mel_embedding<br/>nn.Embedding(8194, model_dim)"]
        MelTokens --> MelPosEmb["mel_pos_embedding<br/>LearnedPositionEmbeddings"]
        MelEmbedding --> MelEmbOut["Mel Embeddings + Positions"]
        MelPosEmb --> MelEmbOut
    end
    
    subgraph "Sequence Building"
        CondLatents["Conditioning<br/>(b, cond_len, model_dim)"]
        TextEmbOut --> ConcatSeq["Concatenated Sequence"]
        MelEmbOut --> ConcatSeq
        CondLatents --> ConcatSeq
        ConcatSeq --> GPTInput["GPT Input<br/>(b, total_len, model_dim)"]
    end
```

**Sources:** [indextts/gpt/model.py:367-384](), [indextts/gpt/model.py:243-256]()

### Token Vocabulary Structure

The model uses specific token ranges for different modalities:

- **Text tokens:** `0` to `number_text_tokens-1` (typically ~12000).
- **Special text tokens:** `start_text_token=0`, `stop_text_token=1`.
- **Mel codes:** `0` to `8191` (codebook entries).
- **Special mel tokens:** `start_mel_token=8192`, `stop_mel_token=8193`.

**Sources:** [indextts/gpt/model.py:334-338]()

## Inference Optimization

### GPT2InferenceModel Architecture

The `GPT2InferenceModel` class [indextts/gpt/model.py:45-54]() wraps the trained `UnifiedVoice` model for optimized autoregressive generation. It is instantiated via `post_init_gpt2_config()` [indextts/gpt/model.py:393-431]().

**GPT2InferenceModel Initialization**

```mermaid
graph TD
    subgraph "Inference Optimization Flow"
        UnifiedVoice["UnifiedVoice<br/>Training Model"] --> PostInit["post_init_gpt2_config()"]
        
        PostInit --> CreateInference["Create GPT2InferenceModel"]
        
        subgraph "GPT2InferenceModel Components [indextts/gpt/model.py]"
            Transformer["self.transformer<br/>GPT2Model"]
            TextPosEmb["self.text_pos_embedding<br/>LearnedPositionEmbeddings"]
            Embeddings["self.embeddings<br/>mel_embedding"]
            FinalNorm["self.final_norm<br/>LayerNorm"]
            LMHead["self.lm_head<br/>nn.Sequential(norm, linear)"]
            CachedMelEmb["self.cached_mel_emb<br/>Stores conditioning + text"]
            KVCache["self.kv_cache<br/>bool flag"]
        end
        
        CreateInference --> Transformer
        CreateInference --> TextPosEmb
        CreateInference --> Embeddings
        CreateInference --> FinalNorm
        CreateInference --> LMHead
        CreateInference --> CachedMelEmb
        CreateInference --> KVCache
        
        CreateInference --> OptionalDeepSpeed{"use_deepspeed<br/>& half?"}
    end
    
    subgraph "Generation Process"
        PrepareInputs["prepare_gpt_inputs()<br/>Build embeddings + masks"]
        StoreEmb["store_mel_emb()<br/>Cache [cond|text] embeddings"]
        Generate["inference_model.generate()<br/>HuggingFace generation API"]
        
        PrepareInputs --> StoreEmb
        StoreEmb --> Generate
    end
```

**Sources:** [indextts/gpt/model.py:45-213](), [indextts/gpt/model.py:393-432]()

### Performance Enhancements

IndexTTS implements several strategies to optimize the GPT model for production:

1.  **KV-Cache:** Enabled via `self.kv_cache` to store past activations and speed up autoregressive decoding [indextts/gpt/model.py:54]().
2.  **DeepSpeed Integration:** The pipeline supports DeepSpeed inference for significant speedups on supported hardware [indextts/infer_v2_5.py:148-156]().
3.  **Typical Sampling:** Uses `TypicalLogitsWarper` [indextts/utils/typical_sampling.py:4-30]() which calculates entropy and filters tokens based on their deviation from the expected entropy of the distribution.
4.  **Parallelization:** Supports model parallelization across multiple GPUs via `parallelize()` [indextts/gpt/model.py:61-70]().
5.  **Acceleration Engine:** Supports `use_accel` (AccellInferenceEngine) for GPT2 optimization [indextts/infer_v2_5.py:120-121]().

**Typical Sampling Logic:**
- Calculates entropy of logits [indextts/utils/typical_sampling.py:12]().
- Shifts and sorts scores based on absolute difference from entropy [indextts/utils/typical_sampling.py:15-16]().
- Removes tokens with cumulative mass above the threshold [indextts/utils/typical_sampling.py:21-23]().

**Sources:** [indextts/gpt/model.py:660-713](), [indextts/utils/typical_sampling.py:1-31](), [indextts/infer_v2_5.py:148-156]()

### Input Preparation for Generation

The `prepare_gpt_inputs` method [indextts/gpt/model.py:596-659]() handles batched inference:

1.  **Embedding computation:** Applies text embedding + learned positional embeddings.
2.  **Conditioning concatenation:** Combines `[conditioning latents][text embeddings]`.
3.  **Caching:** The combined prefix is stored in `self.cached_mel_emb` via `store_mel_emb()` [indextts/gpt/model.py:87-89]().
4.  **Input IDs:** During generation, `prepare_inputs_for_generation` [indextts/gpt/model.py:90-118]() ensures only the last token is processed when `past_key_values` are present.

**Sources:** [indextts/gpt/model.py:596-659](), [indextts/gpt/model.py:143-160]()

---

# Page: S2Mel Synthesis Component

# S2Mel Synthesis Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/s2mel/modules/commons.py](indextts/s2mel/modules/commons.py)
- [indextts/s2mel/modules/diffusion_transformer.py](indextts/s2mel/modules/diffusion_transformer.py)
- [indextts/s2mel/modules/flow_matching.py](indextts/s2mel/modules/flow_matching.py)
- [indextts/s2mel/modules/openvoice/api.py](indextts/s2mel/modules/openvoice/api.py)
- [indextts/s2mel/modules/openvoice/openvoice_app.py](indextts/s2mel/modules/openvoice/openvoice_app.py)
- [indextts/s2mel/modules/openvoice/utils.py](indextts/s2mel/modules/openvoice/utils.py)
- [tests/padding_test.py](tests/padding_test.py)

</details>



## Purpose and Scope

The S2Mel Synthesis Component is responsible for converting semantic codes from the GPT acoustic model into mel-spectrograms. It serves as the intermediate synthesis stage between GPT-based code generation and the BigVGAN vocoder. This component uses a Diffusion Transformer (DiT) architecture with style conditioning to produce high-quality mel-spectrograms that preserve speaker characteristics and prosody.

For information about the GPT acoustic model that generates input codes, see [GPT-based Acoustic Model](). For the vocoder that converts mel-spectrograms to audio waveforms, see [BigVGAN Vocoder]().

---

## Architecture Overview

The S2Mel component implements a multi-stage synthesis pipeline consisting of four primary modules: a style encoder for speaker characteristics extraction, a length regulator for temporal alignment, a Diffusion Transformer core for mel-spectrogram generation, and a WaveNet final layer for refinement.

```mermaid
graph TB
    subgraph "Input Sources"
        GPTCodes["GPT Codes<br/>(B, T)<br/>8192 vocab"]
        GPTLatent["GPT Latent<br/>speech_conditioning_latent"]
        StyleAudio["Style Audio<br/>CAMPPlus Features<br/>192-dim"]
        RefMel["Reference Mel<br/>(B, 80, T_ref)"]
    end
    
    subgraph "S2Mel Component - MyModel"
        GPTLayer["gpt_layer<br/>Linear Projection"]
        
        subgraph "Style Processing"
            CAMPPlus["CAMPPlus Model<br/>feat_dim: 80<br/>embedding_size: 192"]
            StyleEnc["Style Encoder<br/>dim: 192"]
        end
        
        subgraph "Semantic Processing"
            SemanticCodec["semantic_codec<br/>quantizer.vq2emb"]
            LatentAdd["Latent Addition<br/>S_infer + latent"]
        end
        
        subgraph "Length Regulator"
            LR["length_regulator<br/>channels: 512<br/>is_discrete: false<br/>sampling_ratios: [1,1,1,1]"]
            PromptCond["Prompt Condition<br/>from Reference"]
            InferCond["Inference Condition<br/>from Codes"]
        end
        
        subgraph "Diffusion Transformer"
            CFM["CFM Model<br/>DiT Architecture"]
            DiTCore["DiT Core<br/>hidden_dim: 512<br/>num_heads: 8<br/>depth: 13<br/>block_size: 8192"]
            CacheSetup["Cache Setup<br/>max_batch_size: 1<br/>max_seq_length: 8192"]
        end
        
        subgraph "Final Processing"
            WaveNet["WaveNet Final Layer<br/>num_layers: 8<br/>kernel_size: 5<br/>dilation_rate: 1"]
        end
    end
    
    subgraph "Output"
        MelSpec["Mel-Spectrogram<br/>(B, 80, T_out)<br/>22kHz, 80-band"]
    end
    
    GPTCodes --> SemanticCodec
    GPTLatent --> GPTLayer
    GPTLayer --> LatentAdd
    SemanticCodec --> LatentAdd
    
    LatentAdd --> LR
    LR --> InferCond
    RefMel --> LR
    LR --> PromptCond
    
    PromptCond --> CFM
    InferCond --> CFM
    StyleAudio --> CAMPPlus
    CAMPPlus --> StyleEnc
    StyleEnc --> CFM
    RefMel --> CFM
    
    CFM --> DiTCore
    DiTCore --> WaveNet
    WaveNet --> MelSpec
    
    CacheSetup -.configures.-> DiTCore
```

**Diagram: S2Mel Component Architecture and Data Flow**

Sources: [indextts/infer_v2.py:130-156](), [indextts/s2mel/modules/diffusion_transformer.py:103-122]()

---

## Component Initialization

The S2Mel component is instantiated as `MyModel` and loaded from a checkpoint during `IndexTTS2` initialization. The model requires GPT latent inputs and is configured to use diffusion-based synthesis via the `CFM` (Conditional Flow Matching) module.

### Model Loading

```mermaid
graph LR
    ConfigYAML["config.yaml<br/>s2mel section"]
    Checkpoint["s2mel.pth<br/>Model Checkpoint"]
    
    Init["MyModel Initialization<br/>use_gpt_latent=True"]
    LoadCheckpoint["load_checkpoint2<br/>load_only_params=True"]
    
    DeviceTransfer["Transfer to Device<br/>CUDA/CPU/MPS"]
    CacheSetup["Cache Setup<br/>max_batch_size=1<br/>max_seq_length=8192"]
    
    EvalMode["Eval Mode<br/>no gradient computation"]
    TorchCompile["Optional torch.compile<br/>enable_torch_compile"]
    
    ConfigYAML --> Init
    Init --> LoadCheckpoint
    Checkpoint --> LoadCheckpoint
    LoadCheckpoint --> DeviceTransfer
    DeviceTransfer --> CacheSetup
    CacheSetup --> EvalMode
    EvalMode --> TorchCompile
```

**Diagram: S2Mel Model Loading and Initialization Process**

| Initialization Step | Code Reference | Purpose |
|-------------------|----------------|---------|
| Model Creation | `MyModel(self.cfg.s2mel, use_gpt_latent=True)` [indextts/infer_v2.py:145]() | Instantiate S2Mel with configuration |
| Checkpoint Loading | `load_checkpoint2(s2mel, None, s2mel_path, ...)` [indextts/infer_v2.py:146]() | Restore trained weights |
| Cache Configuration | `s2mel.models['cfm'].estimator.setup_caches(...)` [indextts/infer_v2.py:155]() | Pre-allocate memory for DiT transformer layers |
| Optimization | `s2mel.enable_torch_compile()` [indextts/s2mel/modules/flow_matching.py:173]() | Apply `torch.compile` to the `DiT` estimator |

Sources: [indextts/infer_v2.py:144-160](), [indextts/s2mel/modules/flow_matching.py:173-178]()

---

## Style Encoder

The style encoder extracts global speaker characteristics from reference audio using CAMPPlus embeddings. It produces a 192-dimensional style vector that conditions the mel-spectrogram generation process.

### Style Extraction Process

During inference, the style encoder processes Fbank features extracted from 16kHz audio:

```mermaid
graph LR
    Audio16k["Audio 16kHz<br/>Reference Audio"]
    Fbank["Fbank Features<br/>80 mel bins<br/>kaldi.fbank"]
    
    MeanNorm["Mean Normalization<br/>feat - mean(feat)"]
    CAMPPlus["CAMPPlus Model<br/>feat_dim: 80<br/>embedding_size: 192"]
    
    StyleVec["Style Vector<br/>(1, 192)<br/>Global Speaker Features"]
    
    Audio16k --> Fbank
    Fbank --> MeanNorm
    MeanNorm --> CAMPPlus
    CAMPPlus --> StyleVec
```

**Diagram: Style Encoder Feature Extraction Pipeline**

The style vector encodes speaker-specific characteristics that remain consistent across different emotions and content. In `IndexTTS2`, this is managed by the `CAMPPlus` model [indextts/infer_v2.py:26]().

Sources: [indextts/infer_v2.py:26](), [indextts/s2mel/modules/diffusion_transformer.py:63-74]()

---

## Length Regulator

The length regulator performs temporal alignment between semantic codes and mel-spectrogram frames. It operates in continuous mode and uses a fixed expansion ratio to determine output lengths.

### Length Expansion

The length regulator applies a fixed expansion ratio of **1.72** to convert semantic code lengths to mel-spectrogram frame lengths. This logic is implemented within the inference pipeline to ensure temporal alignment between the generated GPT codes and the target mel-spectrogram resolution.

### Processing Flow

```mermaid
graph TB
    SemanticCodes["Semantic Codes<br/>S_infer (B, C, T)<br/>1024-dim features"]
    CodeLens["Code Lengths<br/>code_lens (B,)"]
    
    Expansion["Length Expansion<br/>target_lengths = code_lens * 1.72"]
    
    Regulator["length_regulator<br/>n_quantizers: 3<br/>f0: None"]
    
    PromptCond["Prompt Condition<br/>from Reference Mel<br/>(B, C, T_ref)"]
    InferCond["Inference Condition<br/>from Generated Codes<br/>(B, C, T_infer)"]
    
    Concat["Concatenation<br/>cat_condition<br/>[prompt, infer]"]
    
    SemanticCodes --> Regulator
    CodeLens --> Expansion
    Expansion --> Regulator
    Regulator --> InferCond
    
    PromptCond --> Concat
    InferCond --> Concat
```

**Diagram: Length Regulator Processing Pipeline**

The length regulator is utilized during the synthesis process to expand the generated semantic sequence before passing it to the Diffusion Transformer.

Sources: [indextts/s2mel/modules/commons.py:174-190]()

---

## Diffusion Transformer (DiT)

The core of S2Mel is a Diffusion Transformer that generates mel-spectrograms through iterative denoising. The architecture uses transformer layers with attention heads and operates on hidden states.

### DiT Architecture

The `DiT` class [indextts/s2mel/modules/diffusion_transformer.py:103-122]() wraps a `Transformer` model. It handles:
- **Timestep Embedding**: `TimestepEmbedder` [indextts/s2mel/modules/diffusion_transformer.py:19-61]() converts scalar timesteps into vector representations using sinusoidal embeddings and an MLP.
- **Conditioning**: Integrates style embeddings via `StyleEmbedder` [indextts/s2mel/modules/diffusion_transformer.py:63-82]() and content projections.
- **Skip Connections**: Supports U-ViT style skip connections if configured [indextts/s2mel/modules/diffusion_transformer.py:111]().

### Conditional Flow Matching (CFM)

The `BASECFM` class [indextts/s2mel/modules/flow_matching.py:11-160]() implements the ODE solver for synthesis.
- **Euler Solver**: `solve_euler` [indextts/s2mel/modules/flow_matching.py:57-115]() performs iterative refinement using a fixed Euler solver.
- **Classifier-Free Guidance (CFG)**: If `inference_cfg_rate > 0`, it stacks original and null inputs for batched processing to apply CFG [indextts/s2mel/modules/flow_matching.py:87-104]().

### Attention Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        CatCond["Concatenated Condition<br/>[prompt + inference]<br/>(B, C, T_total)"]
        RefMel["Reference Mel<br/>(B, 80, T_ref)"]
        Style["Style Vector<br/>(B, 192)"]
        TargetLens["Target Lengths<br/>(B,)"]
    end
    
    subgraph "DiT Core"
        Layer1["Transformer Layers<br/>MultiHeadAttention"]
        SkipConn["Long Skip Connections<br/>UViT Architecture"]
    end
    
    subgraph "Conditioning"
        StyleProj["Style Projection"]
        TimeEmbed["Time Step Embedding<br/>TimestepEmbedder"]
        ContentEmbed["Content Embedding<br/>from cat_condition"]
    end
    
    subgraph "Output Processing"
        WaveNetFinal["WaveNet Final Layer<br/>WN Module"]
        MelOut["Generated Mel<br/>(B, 80, T_out)"]
    end
    
    CatCond --> ContentEmbed
    Style --> StyleProj
    
    ContentEmbed --> Layer1
    StyleProj --> Layer1
    TimeEmbed --> Layer1
    
    Layer1 --> WaveNetFinal
    RefMel -.guidance.-> Layer1
    
    WaveNetFinal --> MelOut
```

**Diagram: Diffusion Transformer Architecture with Multi-Layer Attention**

Sources: [indextts/s2mel/modules/diffusion_transformer.py:103-162](), [indextts/s2mel/modules/flow_matching.py:31-55]()

---

## WaveNet Final Layer

The WaveNet final layer refines the DiT output with convolutions to produce the final mel-spectrogram.

### WaveNet Implementation

The `WN` module [indextts/s2mel/modules/wavenet.py]() (referenced in `DiT` [indextts/s2mel/modules/diffusion_transformer.py:150]()) consists of:
- **Residual Blocks**: Multiple layers of gated activations.
- **Dilated Convolutions**: Captures temporal dependencies.
- **Style Conditioning**: If enabled, the global style vector is added to the hidden states [indextts/s2mel/modules/diffusion_transformer.py:160]().

Sources: [indextts/s2mel/modules/diffusion_transformer.py:146-161]()

---

## Inference Process

The S2Mel inference process transforms GPT-generated codes into mel-spectrograms through a series of coordinated operations involving semantic encoding, length regulation, and diffusion-based synthesis.

```mermaid
sequenceDiagram
    participant GPT as "GPT Model"
    participant Codec as "semantic_codec"
    participant GPTLayer as "gpt_layer"
    participant LR as "length_regulator"
    participant DiT as "CFM (DiT)"
    participant Output as "Mel-Spectrogram"
    
    Note over GPT: Generate codes and latent
    GPT->>Codec: codes (B, T)
    GPT->>GPTLayer: speech_conditioning_latent
    
    Note over Codec: Quantize to embeddings
    Codec->>Codec: vq2emb(codes.unsqueeze(1))
    
    Note over GPTLayer: Project latent
    GPTLayer->>GPTLayer: linear projection
    
    Note over Codec,GPTLayer: Combine semantic + latent
    Codec->>Codec: S_infer = S + latent
    
    Note over LR: Calculate target lengths
    Note over LR: target_lengths = code_lens * 1.72
    
    Codec->>LR: S_infer, target_lengths
    LR->>LR: length regulation
    LR->>DiT: inference condition
    
    Note over DiT: Reference processing
    Note over DiT: prompt_condition (pre-computed)
    
    Note over DiT: Concatenate conditions
    Note over DiT: [prompt + inference]
    
    Note over DiT: Diffusion inference
    Note over DiT: CFM.inference()
    
    DiT->>DiT: solve_euler()
    
    DiT->>Output: generated mel
```

**Diagram: S2Mel Inference Sequence with Component Interactions**

The `CFM.inference` method [indextts/s2mel/modules/flow_matching.py:31-55]() manages the noise sampling and ODE solving via `solve_euler` [indextts/s2mel/modules/flow_matching.py:57-115]().

Sources: [indextts/s2mel/modules/flow_matching.py:31-115](), [indextts/infer_v2.py:155]()

---

## Performance Optimization

### Torch.compile Optimization

When enabled via `use_torch_compile=True`, the S2Mel model applies PyTorch's compilation framework. The `enable_torch_compile` method [indextts/s2mel/modules/flow_matching.py:173-178]() targets the `DiT` estimator for significant performance gains.

### Cache Setup

The DiT estimator pre-allocates memory caches to avoid dynamic allocation during inference:

```python
self.s2mel.models['cfm'].estimator.setup_caches(
    max_batch_size=1, 
    max_seq_length=8192
)
```

This configuration [indextts/infer_v2.py:155]() supports sequences up to 8192 tokens.

Sources: [indextts/infer_v2.py:155](), [indextts/s2mel/modules/flow_matching.py:173-178]()

---

## Key Implementation Files

| File Path | Components | Description |
|-----------|-----------|-------------|
| `indextts/s2mel/modules/commons.py` | `MyModel`, `load_checkpoint2` | Main S2Mel container and loading utilities |
| `indextts/s2mel/modules/diffusion_transformer.py` | `DiT`, `TimestepEmbedder`, `FinalLayer` | Core transformer architecture for diffusion |
| `indextts/s2mel/modules/flow_matching.py` | `CFM`, `BASECFM` | Flow matching logic and ODE solvers |
| `indextts/s2mel/modules/wavenet.py` | `WN` | WaveNet refinement module |
| `indextts/infer_v2.py` | `IndexTTS2` | Integration of S2Mel into the full TTS pipeline |

Sources: [indextts/s2mel/modules/commons.py:24-153](), [indextts/s2mel/modules/diffusion_transformer.py:1-162](), [indextts/s2mel/modules/flow_matching.py:11-178]()

---

# Page: BigVGAN Vocoder

# BigVGAN Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [indextts/BigVGAN/ECAPA_TDNN.py](indextts/BigVGAN/ECAPA_TDNN.py)
- [indextts/BigVGAN/activations.py](indextts/BigVGAN/activations.py)
- [indextts/BigVGAN/alias_free_activation/__init__.py](indextts/BigVGAN/alias_free_activation/__init__.py)
- [indextts/BigVGAN/alias_free_activation/cuda/.gitignore](indextts/BigVGAN/alias_free_activation/cuda/.gitignore)
- [indextts/BigVGAN/alias_free_activation/cuda/activation1d.py](indextts/BigVGAN/alias_free_activation/cuda/activation1d.py)
- [indextts/BigVGAN/alias_free_activation/cuda/anti_alias_activation_cuda.cu](indextts/BigVGAN/alias_free_activation/cuda/anti_alias_activation_cuda.cu)
- [indextts/BigVGAN/alias_free_activation/cuda/load.py](indextts/BigVGAN/alias_free_activation/cuda/load.py)
- [indextts/BigVGAN/bigvgan.py](indextts/BigVGAN/bigvgan.py)
- [indextts/BigVGAN/models.py](indextts/BigVGAN/models.py)

</details>



## Purpose and Scope

The BigVGAN vocoder is the final stage in the IndexTTS synthesis pipeline, responsible for converting mel-spectrogram representations into raw audio waveforms. This page covers the BigVGAN v2 architecture, model loading procedures, CUDA kernel optimizations, and conversion from mel-spectrograms to audio waveforms in both IndexTTS v1.5 and IndexTTS2 systems.

For information about the mel-spectrogram generation stage that precedes vocoding, see [S2Mel Synthesis Component](#4.5). For overall inference pipeline details, see [IndexTTS2 Inference Pipeline](#4.1) and [IndexTTS v1.5 Inference Pipeline](#4.2).

---

## Architecture Overview

### BigVGAN v2 Specifications

BigVGAN v2 is a neural vocoder architecture optimized for high-quality audio synthesis using anti-aliased multi-periodicity composition modules (AMP). The IndexTTS system uses the pre-trained `nvidia/bigvgan_v2_22khz_80band_256x` model with the following specifications:

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Sample Rate** | 22,050 Hz | Output audio sampling rate (22.05 kHz) |
| **Mel Bands** | 80 | Number of mel-spectrogram frequency bands |
| **Architecture Scale** | 256x | Model capacity multiplier |
| **Input Format** | 80-band mel-spectrogram | From S2Mel (v2) or GPT latent (v1.5) |
| **Output Format** | Int16 waveform | 16-bit PCM audio |

### Pipeline Position

```mermaid
graph LR
    subgraph "IndexTTS v1.5"
        GPT1["UnifiedVoice GPT<br/>(indextts/models.py)"]
        Latent1["GPT Latent<br/>Mel Representation"]
        BigVGAN1["BigVGAN Vocoder<br/>indextts.BigVGAN.models.BigVGAN"]
        Audio1["Audio Waveform<br/>24kHz Int16"]
        
        GPT1 --> Latent1
        Latent1 --> BigVGAN1
        BigVGAN1 --> Audio1
    end
    
    subgraph "IndexTTS2"
        GPT2["UnifiedVoice GPT<br/>(indextts/models_v2.py)"]
        S2Mel["S2Mel Component<br/>(indextts/s2mel/s2mel.py)"]
        MelSpec["Mel-Spectrogram<br/>80-band, 22kHz"]
        BigVGAN2["BigVGAN Vocoder<br/>indextts.BigVGAN.bigvgan.BigVGAN"]
        Audio2["Audio Waveform<br/>22kHz Int16"]
        
        GPT2 --> S2Mel
        S2Mel --> MelSpec
        MelSpec --> BigVGAN2
        BigVGAN2 --> Audio2
    end
```

**Diagram: BigVGAN's Position in IndexTTS Pipelines**

Sources: [indextts/BigVGAN/models.py:130-132](), [indextts/BigVGAN/bigvgan.py:246-248]()

---

## Model Loading and Initialization

### IndexTTS v1.5 Implementation

In the legacy v1.5 system, BigVGAN is loaded from a local checkpoint file using the `BigVGAN` class defined in `indextts.BigVGAN.models`.

```mermaid
graph TB
    Init["IndexTTS.__init__<br/>indextts/infer.py"]
    CUDACheck{"use_cuda_kernel<br/>flag check"}
    LoadKernel["load.load()<br/>indextts.BigVGAN.alias_free_activation.cuda.load"]
    CreateModel["BigVGAN Class<br/>indextts.BigVGAN.models.BigVGAN"]
    LoadCheckpoint["torch.load<br/>bigvgan_checkpoint"]
    LoadState["load_state_dict<br/>generator weights"]
    RemoveNorm["remove_weight_norm<br/>optimize for inference"]
    ToDevice["to(device)<br/>cuda/cpu/mps"]
    SetEval["eval()<br/>inference mode"]
    Ready["BigVGAN Ready"]
    
    Init --> CUDACheck
    CUDACheck -->|"True"| LoadKernel
    CUDACheck -->|"False"| CreateModel
    LoadKernel --> CreateModel
    CreateModel --> LoadCheckpoint
    LoadCheckpoint --> LoadState
    LoadState --> ToDevice
    ToDevice --> RemoveNorm
    RemoveNorm --> SetEval
    SetEval --> Ready
```

**Diagram: BigVGAN Initialization Flow in IndexTTS v1.5**

The initialization process involves:
1. **CUDA Kernel Loading**: If enabled, `load.load()` compiles/loads the `anti_alias_activation_cuda` extension [indextts/BigVGAN/alias_free_activation/cuda/load.py:48-100]().
2. **Model Construction**: Create `BigVGAN` instance [indextts/BigVGAN/models.py:130-143]().
3. **Weight Normalization Removal**: Call `remove_weight_norm()` to collapse parameters for faster inference [indextts/BigVGAN/models.py:223-230]().

Sources: [indextts/BigVGAN/models.py:130-230](), [indextts/BigVGAN/alias_free_activation/cuda/load.py:48-100]()

### IndexTTS2 Implementation

In IndexTTS2, BigVGAN is loaded using the `PyTorchModelHubMixin` for easy integration with HuggingFace Hub.

```mermaid
graph TB
    Init["IndexTTS2.__init__<br/>indextts/infer_v2.py"]
    CUDACheck{"use_cuda_kernel<br/>flag check"}
    LoadKernel["load.load()<br/>indextts.BigVGAN.alias_free_activation.cuda.load"]
    ConfigRead["Read vocoder.name<br/>config.yaml"]
    FromPretrained["BigVGAN.from_pretrained<br/>indextts.BigVGAN.bigvgan.BigVGAN"]
    ToDevice["to(device)<br/>cuda/cpu/mps"]
    RemoveNorm["remove_weight_norm<br/>optimize for inference"]
    SetEval["eval()<br/>inference mode"]
    Ready["BigVGAN Ready"]
    
    Init --> CUDACheck
    CUDACheck -->|"True"| LoadKernel
    CUDACheck -->|"False"| ConfigRead
    LoadKernel --> ConfigRead
    ConfigRead --> FromPretrained
    FromPretrained --> ToDevice
    ToDevice --> RemoveNorm
    RemoveNorm --> SetEval
    SetEval --> Ready
```

**Diagram: BigVGAN Initialization Flow in IndexTTS2**

Key implementation details:
- **Mixin Usage**: The `BigVGAN` class inherits from `PyTorchModelHubMixin` [indextts/BigVGAN/bigvgan.py:246-248]().
- **Dynamic Activation Selection**: Based on `use_cuda_kernel`, it selects between `CudaActivation1d` (CUDA fused) or `TorchActivation1d` (native PyTorch) [indextts/BigVGAN/bigvgan.py:96-102]().

Sources: [indextts/BigVGAN/bigvgan.py:246-248](), [indextts/BigVGAN/bigvgan.py:96-102]()

---

## CUDA Kernel Optimization

### Fused Anti-Alias Activation

BigVGAN v2 utilizes a custom fused CUDA kernel for its anti-aliased activation layers (Snake/SnakeBeta). This kernel merges upsampling, activation, and downsampling into a single GPU operation to minimize memory bandwidth bottlenecks.

| Component | Implementation | Hard-coded Hyperparams |
|-----------|----------------|-------------------------|
| **Forward Kernel** | `anti_alias_activation_forward` | Filter Size: 12, Buffer: 32 [indextts/BigVGAN/alias_free_activation/cuda/anti_alias_activation_cuda.cu:35-37]() |
| **Activation** | `sinf` based Snake [indextts/BigVGAN/alias_free_activation/cuda/anti_alias_activation_cuda.cu:140-141]() | N/A |
| **Padding** | Replication Padding | 5 (Upsample), 5/6 (Downsample) [indextts/BigVGAN/alias_free_activation/cuda/anti_alias_activation_cuda.cu:39-41]() |

### Kernel Compilation Support

The `load.py` script includes a patch `chinese_path_compile_support` to handle compilation failures when the source path contains non-ASCII (e.g., Chinese) characters, which often breaks the `ninja` build system by using a temporary directory [indextts/BigVGAN/alias_free_activation/cuda/load.py:23-44]().

Sources: [indextts/BigVGAN/alias_free_activation/cuda/anti_alias_activation_cuda.cu:33-167](), [indextts/BigVGAN/alias_free_activation/cuda/load.py:23-44]()

---

## Core Components

### AMPBlock (Anti-Aliased Multi-Periodicity)

The core building block of BigVGAN. It applies Snake or SnakeBeta activation functions with trainable parameters that control periodicity.

- **AMPBlock1**: Includes additional `Conv1d` layers with fixed dilation=1 following each dilated convolution [indextts/BigVGAN/bigvgan.py:32-43]().
- **AMPBlock2**: A streamlined version without the extra fixed-dilation layers [indextts/BigVGAN/bigvgan.py:150-161]().

### Periodic Activations

IndexTTS implements two periodic activation functions in `indextts/BigVGAN/activations.py`:
- **Snake**: `x + 1/a * sin^2(xa)`, where `alpha` controls frequency [indextts/BigVGAN/activations.py:9-60]().
- **SnakeBeta**: Adds a `beta` parameter to control the magnitude of periodic components [indextts/BigVGAN/activations.py:63-121]().

Sources: [indextts/BigVGAN/bigvgan.py:32-161](), [indextts/BigVGAN/activations.py:9-121]()

---

## Inference Process

### Mel-to-Waveform Conversion

The BigVGAN `forward` pass takes a mel-spectrogram and generates the waveform through a series of transposed convolutions and AMP blocks.

```mermaid
graph TB
    Input["Mel-Spectrogram [B, 80, T]"]
    ConvPre["conv_pre [7x1 Conv]"]
    Upsample1["ConvTranspose1d [Stride u, Kernel k]"]
    AMP1["AMPBlock1 (Residual)"]
    UpsampleN["... Additional Upsampling Stages ..."]
    AMPN["... Additional AMP Stages ..."]
    ConvPost["conv_post [7x1 Conv]"]
    Activation["Activation (Tanh)"]
    Output["Waveform [B, 1, T*upsample_ratio]"]

    Input --> ConvPre
    ConvPre --> Upsample1
    Upsample1 --> AMP1
    AMP1 --> UpsampleN
    UpsampleN --> AMPN
    AMPN --> ConvPost
    ConvPost --> Activation
    Activation --> Output
```

**Diagram: BigVGAN Forward Pass Data Flow**

Sources: [indextts/BigVGAN/bigvgan.py:327-370](), [indextts/BigVGAN/models.py:130-221]()

### Output Normalization and Scaling

The raw output from BigVGAN is in the range `[-1.0, 1.0]`. To produce standard 16-bit PCM audio, the following post-processing is applied:

1. **Squeeze**: Remove the channel dimension.
2. **Scale**: Multiply by `32767` to map to `Int16` range.
3. **Clamp**: Ensure values stay within `[-32767.0, 32767.0]` to prevent clipping artifacts.

Sources: [indextts/BigVGAN/bigvgan.py:350-370](), [indextts/BigVGAN/activations.py:47-58]()

---

## Configuration Parameters

### config.yaml Vocoder Section

```yaml
vocoder:
    type: "bigvgan"
    name: "nvidia/bigvgan_v2_22khz_80band_256x"
```

| Parameter | Value | Usage |
|-----------|-------|-------|
| `type` | `"bigvgan"` | Vocoder architecture identifier |
| `name` | `"nvidia/bigvgan_v2_22khz_80band_256x"` | HuggingFace model identifier |

### Upsampling Configuration

The vocoder must match the `hop_length` of the mel-spectrogram generator. For a 22.05kHz system with a hop length of 256, the upsampling rates are typically configured as `[8, 8, 2, 2]` (product = 256).

Sources: [indextts/BigVGAN/bigvgan.py:261-270](), [indextts/BigVGAN/models.py:156-161]()

---

# Page: Emotion Control System

# Emotion Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This document describes the emotion control system in IndexTTS2 and IndexTTS2.5, which enables independent control over emotional expression while maintaining speaker identity. The system provides four distinct methods for specifying emotions, ranging from audio references to text descriptions. For information about the overall inference pipeline, see [IndexTTS2 Inference Pipeline](#4.1). For semantic feature extraction used in conjunction with emotion control, see [Semantic Processing](#4.8).

The emotion control system is one of the key architectural improvements in IndexTTS2 over IndexTTS v1.5, achieving disentanglement between speaker identity and emotional expression.

---

## System Architecture Overview

The emotion control system operates as a conditioning mechanism that influences the GPT-based acoustic model during speech synthesis. It consists of four major subsystems working in concert to transform user-provided emotion specifications into neural network conditioning vectors.

```mermaid
graph TB
    subgraph "User Input Layer"
        UI0["Mode 0:<br/>Speaker Voice<br/>(default)"]
        UI1["Mode 1:<br/>Reference Audio<br/>(emo_audio_prompt)"]
        UI2["Mode 2:<br/>8D Vector<br/>(emo_vector)"]
        UI3["Mode 3:<br/>Text Description<br/>(emo_text)"]
    end
    
    subgraph "Emotion Processing Pipeline"
        QwenEmo["QwenEmotion<br/>class (infer_v2.py:713-824)<br/>Qwen 0.6B fine-tuned"]
        AudioProc["Audio Feature Extraction<br/>SeamlessM4TFeatureExtractor<br/>get_emb() (infer_v2.py:211-220)"]
        VecProc["Vector Processing<br/>normalize_emo_vec()<br/>(infer_v2.py:334-348)"]
        MatrixLookup["Matrix Lookup<br/>find_most_similar_cosine()<br/>(infer_v2.py:705-711)"]
    end
    
    subgraph "Emotion Resources"
        EmoMatrix["Emotion Matrix<br/>self.emo_matrix<br/>feat2.pt<br/>8 categories split"]
        SpkMatrix["Speaker Matrix<br/>self.spk_matrix<br/>feat1.pt<br/>8 categories split"]
        CAMPPlus["CAMPPlus Model<br/>self.campplus_model<br/>Style Extraction<br/>192-dim output"]
    end
    
    subgraph "Alpha Blending"
        MergeEmovec["merge_emovec()<br/>UnifiedVoice.merge_emovec()<br/>(infer_v2.py:546-552)"]
        AlphaParam["emo_alpha parameter<br/>0.0 to 1.0<br/>default: 1.0"]
        FinalEmovec["Final emovec<br/>Conditioning Vector"]
    end
    
    subgraph "Output to GPT"
        GPTInference["GPT.inference_speech()<br/>(infer_v2.py:558-575)<br/>emo_vec parameter"]
    end
    
    UI0 --> AudioProc
    UI1 --> AudioProc
    UI2 --> VecProc
    UI3 --> QwenEmo
    
    QwenEmo --> VecProc
    VecProc --> MatrixLookup
    
    MatrixLookup --> EmoMatrix
    MatrixLookup --> SpkMatrix
    
    AudioProc --> CAMPPlus
    CAMPPlus --> SpkMatrix
    
    EmoMatrix --> MergeEmovec
    SpkMatrix --> MergeEmovec
    AudioProc --> MergeEmovec
    
    AlphaParam --> MergeEmovec
    MergeEmovec --> FinalEmovec
    FinalEmovec --> GPTInference
```

**Architecture Flow**: The system accepts one of four emotion input modes. Modes 0 and 1 use audio feature extraction via `SeamlessM4TFeatureExtractor` and the `get_emb()` method [indextts/infer_v2.py:211-220](). Mode 2 uses direct vector input with normalization via `normalize_emo_vec()` [indextts/infer_v2.py:334-348](). Mode 3 uses `QwenEmotion` to convert text to vectors [indextts/infer_v2.py:772-824](). All paths converge on emotion/speaker matrix lookups, followed by alpha blending in `merge_emovec()`, producing a final conditioning vector for GPT inference [indextts/infer_v2.py:546-556]().

**Sources**: [indextts/infer_v2.py:38-703](), [indextts/infer_v2.py:713-824]()

---

## Four Emotion Control Methods

The system provides four distinct methods for controlling emotional expression, each with different use cases and trade-offs. These modes are mutually exclusive and are selected at inference time.

| Mode | Name | Parameter | Description | Use Case |
|------|------|-----------|-------------|----------|
| 0 | Speaker Voice | (default) | Uses speaker reference audio for both timbre and emotion | Simple voice cloning without separate emotion control |
| 1 | Reference Audio | `emo_audio_prompt` | Uses separate audio file for emotion, speaker audio for timbre | Precise emotion control from acted speech |
| 2 | 8D Vector | `emo_vector` | Directly specifies 8 emotion intensities | Programmatic/fine-grained control |
| 3 | Text Description | `use_emo_text=True`, `emo_text` | Converts text description to emotion vector using QwenEmotion | Natural language emotion specification |

**Mode Selection Logic**: The system processes emotion modes in the following priority order:

1. If `use_emo_text=True` or `emo_vector is not None`, set `emo_audio_prompt=None` [indextts/infer_v2.py:390-393]().
2. If `use_emo_text=True`, call `QwenEmotion.inference()` to generate `emo_vector` [indextts/infer_v2.py:395-402]().
3. If `emo_audio_prompt is None`, default to `spk_audio_prompt` and set `emo_alpha=1.0` [indextts/infer_v2.py:414-419]().

**Sources**: [indextts/infer_v2.py:351-419](), [webui.py:136-140](), [examples/cases.jsonl:1-11]()

---

## Emotion Vector Format

The emotion control system uses an 8-dimensional vector representation where each dimension corresponds to a specific emotion category. All dimensions are floating-point values typically ranging from 0.0 to 1.0.

### Eight Emotion Dimensions

The canonical order of the 8 emotion dimensions is:

```python
# Order used throughout the system
[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]
```

This order is enforced in multiple locations, including `QwenEmotion.desired_vector_order` [indextts/infer_v2.py:737]() and the `cn_key_to_en` mapping [indextts/infer_v2.py:723-736]().

### Chinese-to-English Mapping

The `QwenEmotion` model works with Chinese emotion labels internally, which are then mapped to English:

| Chinese | English | Dimension Index |
|---------|---------|----------------|
| 高兴 | happy | 0 |
| 愤怒 | angry | 1 |
| 悲伤 | sad | 2 |
| 恐惧 | afraid | 3 |
| 反感 | disgusted | 4 |
| 低落 | melancholic | 5 |
| 惊讶 | surprised | 6 |
| 自然 | calm | 7 |

**Special Case**: The system includes a workaround for QwenEmotion's inability to distinguish between "悲伤" (sad) and "低落" (melancholic). When specific melancholic keywords are detected in the input text, the system swaps these emotion vectors [indextts/infer_v2.py:815-822]().

### Vector Normalization

The `normalize_emo_vec()` method applies two normalization steps [indextts/infer_v2.py:334-348]():

1. **Emotion Bias Application**:
   ```python
   # Biases: [happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]
   emo_bias = [0.9375, 0.875, 1.0, 1.0, 0.9375, 0.9375, 0.6875, 0.5625]
   ```
   These biases de-emphasize emotions that can cause unstable results (especially `surprised` and `calm`) [indextts/infer_v2.py:337-340]().

2. **Sum Clamping**:
   - If the sum of all emotion values exceeds 0.8, scale all values proportionally to achieve a sum of exactly 0.8 [indextts/infer_v2.py:342-346]().
   - This prevents over-emotional expressions that reduce speech quality.

**Sources**: [indextts/infer_v2.py:334-348](), [indextts/infer_v2.py:723-737]()

---

## QwenEmotion: Text-to-Emotion Model

The `QwenEmotion` class provides natural language emotion control by converting text descriptions into 8-dimensional emotion vectors. It uses a fine-tuned Qwen 0.6B causal language model [indextts/infer_v2.py:91-92]().

```mermaid
graph TB
    subgraph "QwenEmotion Class"
        Init["__init__()<br/>(infer_v2.py:714-749)"]
        Inference["inference()<br/>(infer_v2.py:772-824)"]
        Convert["convert()<br/>(infer_v2.py:754-770)"]
        ClampScore["clamp_score()<br/>(infer_v2.py:751-752)"]
    end
    
    subgraph "Model Components"
        Tokenizer["AutoTokenizer<br/>from_pretrained()"]
        Model["AutoModelForCausalLM<br/>float16, device_map=auto"]
    end
    
    subgraph "Processing Pipeline"
        SystemPrompt["System Prompt:<br/>'文本情感分类'"]
        UserText["User Text Input"]
        ChatTemplate["apply_chat_template()<br/>enable_thinking=False"]
        Generate["model.generate()<br/>max_new_tokens=32768"]
        JSONParse["JSON Parsing<br/>or regex fallback"]
    end
    
    subgraph "Workarounds"
        MelancholicSwap["Melancholic Detection<br/>Swap 悲伤/低落 vectors<br/>(infer_v2.py:815-822)"]
        DefaultCalm["Default to calm<br/>if all emotions = 0<br/>(infer_v2.py:766-768)"]
    end
    
    subgraph "Output"
        EmoDict["Emotion Dictionary<br/>OrderedDict:<br/>{happy, angry, sad,<br/>afraid, disgusted,<br/>melancholic,<br/>surprised, calm}"]
    end
    
    Init --> Tokenizer
    Init --> Model
    Init --> SystemPrompt
    
    UserText --> Inference
    SystemPrompt --> ChatTemplate
    Inference --> ChatTemplate
    ChatTemplate --> Generate
    Generate --> JSONParse
    
    JSONParse --> MelancholicSwap
    MelancholicSwap --> Convert
    Convert --> ClampScore
    ClampScore --> DefaultCalm
    DefaultCalm --> EmoDict
```

**QwenEmotion Initialization**: The model is loaded from a directory specified in config (`cfg.qwen_emo_path`) with float16 precision and automatic device mapping [indextts/infer_v2.py:714-721]().

### Inference Process

1. **Prompt Construction**:
   - System prompt: "文本情感分类" (Text emotion classification) [indextts/infer_v2.py:773]().
   - Applied via chat template with thinking disabled [indextts/infer_v2.py:776-782]().

2. **Generation**:
   - Generates up to 32,768 new tokens using the model's default sampling parameters [indextts/infer_v2.py:786-792]().

3. **Response Parsing**:
   - First attempts JSON deserialization [indextts/infer_v2.py:794-796]().
   - Falls back to regex pattern matching `([^\s":.,]+?)"?\s*:\s*([\d.]+)` if JSON parsing fails [indextts/infer_v2.py:801-813]().

4. **Emotion Vector Correction**:
   - Detects melancholic keywords like "低落", "melancholy", "depression" [indextts/infer_v2.py:815-816]().
   - Swaps "悲伤" (sad) and "低落" (melancholic) values if detected [indextts/infer_v2.py:817-822]().

5. **Conversion and Clamping**:
   - Maps Chinese keys to English and clamps all values to range [0.0, 1.2] via `clamp_score()` [indextts/infer_v2.py:751-770]().
   - If all emotions are 0.0, sets `calm` to 1.0 [indextts/infer_v2.py:766-768]().

**Sources**: [indextts/infer_v2.py:713-824]()

---

## Emotion and Speaker Matrices

The system uses pre-computed embedding matrices (`feat1.pt` and `feat2.pt`) to represent speaker and emotion characteristics across the 8 dimensions [indextts/infer_v2.py:176-184]().

### Matrix Loading and Structure

```mermaid
graph LR
    subgraph "Checkpoint Files"
        Feat2["feat2.pt<br/>Emotion Matrix<br/>cfg.emo_matrix"]
        Feat1["feat1.pt<br/>Speaker Matrix<br/>cfg.spk_matrix"]
        EmoNum["cfg.emo_num<br/>Split sizes<br/>(8 categories)"]
    end
    
    subgraph "Loading Process"
        LoadEmo["torch.load()<br/>(infer_v2.py:176)"]
        LoadSpk["torch.load()<br/>(infer_v2.py:180)"]
        ToDevice[".to(self.device)"]
        Split["torch.split()<br/>(infer_v2.py:183-184)"]
    end
    
    subgraph "Matrix Storage"
        EmoMatrixList["self.emo_matrix<br/>List[Tensor]<br/>8 category tensors"]
        SpkMatrixList["self.spk_matrix<br/>List[Tensor]<br/>8 category tensors"]
    end
    
    Feat2 --> LoadEmo
    Feat1 --> LoadSpk
    LoadEmo --> ToDevice
    LoadSpk --> ToDevice
    EmoNum --> Split
    ToDevice --> Split
    Split --> EmoMatrixList
    Split --> SpkMatrixList
```

**Matrix Initialization**:
1. Load `feat2.pt` (emotion) and `feat1.pt` (speaker) [indextts/infer_v2.py:176-180]().
2. Split each matrix into 8 category-specific tensors using `cfg.emo_num` split sizes [indextts/infer_v2.py:183-184]().

### Matrix Lookup Process

When using emotion vectors (Mode 2), the system performs lookups to find the most appropriate embeddings for the target speaker [indextts/infer_v2.py:466-477]().

```mermaid
graph TB
    subgraph "Input"
        EmoVector["emo_vector<br/>[8 float values]"]
        UseRandom["use_random<br/>boolean flag"]
    end
    
    subgraph "Index Selection"
        RandomIdx["Random Selection<br/>random.randint(0, x-1)<br/>(infer_v2.py:469)"]
        CosineIdx["Cosine Similarity<br/>find_most_similar_cosine()<br/>(infer_v2.py:471)"]
    end
    
    subgraph "Matrix Access"
        SpkMatrix["self.spk_matrix<br/>List[Tensor] (8 cats)"]
        EmoMatrix["self.emo_matrix<br/>List[Tensor] (8 cats)"]
        StyleVec["style<br/>CAMPPlus output<br/>192-dim"]
    end
    
    subgraph "Weighted Combination"
        IndexedEmo["8 indexed emotion<br/>embeddings"]
        WeightVec["weight_vector<br/>tensor(emo_vector)"]
        Multiply["element-wise multiply<br/>(infer_v2.py:475)"]
        Sum["torch.sum(dim=0)<br/>(infer_v2.py:476)"]
    end
    
    subgraph "Final Blending"
        EmoVecMat["emovec_mat<br/>weighted emotion sum"]
        SpeakerEmovec["emovec<br/>from merge_emovec()"]
        FinalBlend["emovec_mat + <br/>(1 - sum(weights)) * emovec<br/>(infer_v2.py:555)"]
    end
    
    EmoVector --> WeightVec
    UseRandom -->|True| RandomIdx
    UseRandom -->|False| CosineIdx
    
    StyleVec --> CosineIdx
    SpkMatrix --> CosineIdx
    
    RandomIdx --> SpkMatrix
    CosineIdx --> SpkMatrix
    SpkMatrix --> IndexedEmo
    
    EmoMatrix --> IndexedEmo
    WeightVec --> Multiply
    IndexedEmo --> Multiply
    
    Multiply --> Sum
    Sum --> EmoVecMat
    SpeakerEmovec --> FinalBlend
    EmoVecMat --> FinalBlend
```

**Lookup Algorithm**:
1. For each category, if `use_random=False`, find the matrix entry most similar to the speaker's `style` vector using `find_most_similar_cosine()` [indextts/infer_v2.py:471]().
2. Compute a weighted sum of the indexed emotion embeddings based on the `emo_vector` intensities [indextts/infer_v2.py:475-476]().
3. Combine this sum with the speaker's base emotion vector [indextts/infer_v2.py:555]().

**Sources**: [indextts/infer_v2.py:176-184](), [indextts/infer_v2.py:466-477](), [indextts/infer_v2.py:705-711]()

---

## Alpha Blending Mechanism

Alpha blending combines speaker and emotion conditioning vectors. The blending weight (`emo_alpha`) determines the relative influence of the emotion reference versus the speaker reference.

### Blending Implementation

The `merge_emovec()` call in `IndexTTS2` delegates to the GPT model to perform the linear interpolation [indextts/infer_v2.py:546-552]().

- **Formula**: `output = alpha * emo_cond_emb + (1 - alpha) * spk_cond_emb`

### Alpha Parameter Behavior

| `emo_alpha` | Effect |
|-------------|--------|
| 0.0 | 100% speaker emotion, 0% external emotion |
| 0.65 | Default weight for Mode 1/2/3 [indextts/infer_v2.py:365]() |
| 1.0 | 100% emotion reference influence |

**Secondary Blending with Vectors**:
When `emo_vector` is provided, a residual blending step ensures the speaker's identity is maintained even with high emotion weights: `emovec = emovec_mat + (1 - torch.sum(weight_vector)) * emovec` [indextts/infer_v2.py:554-556]().

**Sources**: [indextts/infer_v2.py:546-556]()

---

## CAMPPlus Style Extraction

The `CAMPPlus` model extracts 192-dimensional speaker style features from audio, used for matching speaker characteristics in the embedding matrices [indextts/infer_v2.py:152-160]().

**Extraction Process** [indextts/infer_v2.py:443-448]():
1. Convert audio to 80-dim fbank features using `torchaudio.compliance.kaldi.fbank()`.
2. Apply mean normalization to the features.
3. Pass through `self.campplus_model` to get the style embedding.

**Sources**: [indextts/infer_v2.py:152-160](), [indextts/infer_v2.py:443-448]()

---

## Audio Feature Extraction for Emotion

For Modes 0 and 1, the system extracts semantic features from audio using a w2v-bert-2.0 model [indextts/infer_v2.py:128-131]().

**Semantic Embedding Generation** [indextts/infer_v2.py:211-220]():
1. Load audio and truncate to 15 seconds via `_load_and_cut_audio()` [indextts/infer_v2.py:320-332]().
2. Pass through `SeamlessM4TFeatureExtractor`.
3. Extract hidden states from layer 17 of the `semantic_model`.
4. Normalize using `semantic_mean` and `semantic_std`.

**Caching**: Both speaker and emotion conditioning vectors are cached based on their respective audio paths to accelerate repeated synthesis [indextts/infer_v2.py:422-464](), [indextts/infer_v2.py:479-494]().

**Sources**: [indextts/infer_v2.py:211-220](), [indextts/infer_v2.py:320-332](), [indextts/infer_v2.py:422-494]()

---

## Usage Examples

### Mode 1: Reference Audio Emotion
```python
# From cases.jsonl example
# {"prompt_audio":"voice_07.wav","emo_audio":"emo_sad.wav","emo_weight":0.65,"emo_mode":1,"text":"..."}
tts.infer(
    spk_audio_prompt='voice_07.wav',
    emo_audio_prompt='emo_sad.wav',
    emo_alpha=0.65,
    text='酒楼丧尽天良，开始借机竞拍房间，哎，一群蠢货。'
)
```

### Mode 2: Emotion Vector Control
```python
# Dimension 3 corresponds to 'afraid'
# {"prompt_audio":"voice_09.wav","emo_weight": 0.8,"emo_mode":2,"emo_vec_3":0.8,"text":"..."}
tts.infer(
    spk_audio_prompt='voice_09.wav',
    emo_vector=[0, 0, 0, 0.8, 0, 0, 0, 0],
    text='对不起嘛！我的记性真的不太好...'
)
```

### Mode 3: Text Description Emotion
```python
# {"prompt_audio":"voice_11.wav","emo_mode":3,"emo_text":"极度悲伤","text":"..."}
tts.infer(
    spk_audio_prompt='voice_11.wav',
    use_emo_text=True,
    emo_text='极度悲伤',
    text='这些年的时光终究是错付了... '
)
```

**Sources**: [examples/cases.jsonl:7-11](), [indextts/infer_v2.py:351-380]()

---

# Page: Semantic Processing

# Semantic Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/__init__.py](indextts/codec/__init__.py)
- [indextts/codec/amphion_codec/quantize/__init__.py](indextts/codec/amphion_codec/quantize/__init__.py)
- [indextts/codec/amphion_codec/quantize/factorized_vector_quantize.py](indextts/codec/amphion_codec/quantize/factorized_vector_quantize.py)
- [indextts/codec/amphion_codec/quantize/lookup_free_quantize.py](indextts/codec/amphion_codec/quantize/lookup_free_quantize.py)
- [indextts/codec/amphion_codec/quantize/residual_vq.py](indextts/codec/amphion_codec/quantize/residual_vq.py)
- [indextts/codec/amphion_codec/quantize/vector_quantize.py](indextts/codec/amphion_codec/quantize/vector_quantize.py)
- [indextts/codec/maskgct_codec.py](indextts/codec/maskgct_codec.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/utils/maskgct_utils.py](indextts/utils/maskgct_utils.py)

</details>



This page documents the semantic feature extraction subsystem in IndexTTS2, which transforms audio inputs into rich semantic embeddings used for voice conditioning. This layer bridges raw audio waveforms to the GPT-based acoustic model by extracting speaker identity and emotion features through a multi-stage pipeline involving `w2v-bert-2.0`, `MaskGCT` codec (specifically the `RepCodec` implementation), and `CAMPPlus` style extraction.

For text-based semantic processing, see **4.3 Text Processing and Normalization**. For emotion control systems that use these semantic features, see **4.7 Emotion Control System**.

---

## Overview

Semantic processing in IndexTTS2 serves as the critical feature extraction layer that converts reference audio into dense semantic representations. The system processes two types of audio inputs:

1.  **Speaker Audio**: Defines the target speaker's voice identity.
2.  **Emotion Audio**: Captures the emotional characteristics to be transferred.

Both audio streams undergo identical processing through the semantic pipeline, but their outputs are used differently by downstream components. Speaker features condition the GPT model for voice identity, while emotion features control prosodic and expressive characteristics.

**Sources:** [indextts/infer_v2.py:128-142](), [indextts/infer_v2.py:422-451]()

---

## Architecture Overview

The following diagram illustrates the flow from "Natural Language/Audio Space" to the "Code Entity Space" by mapping the processing steps to specific classes and functions in the codebase.

### Diagram: Semantic Feature Extraction Flow
```mermaid
graph TB
    subgraph "Audio Input Layer"
        RawAudio["Raw Audio"]
        LoadCut["_load_and_cut_audio()"]
    end
    
    subgraph "Feature Extraction (facebook/w2v-bert-2.0)"
        Extractor["SeamlessM4TFeatureExtractor"]
        InputFeatures["input_features"]
        AttentionMask["attention_mask"]
    end
    
    subgraph "Semantic Model (indextts/utils/maskgct_utils.py)"
        W2VBert["Wav2Vec2BertModel"]
        GetEmb["Inference_Pipeline.get_emb()"]
        HiddenStates["hidden_states[17]"]
        Normalize["(feat - semantic_mean) / semantic_std"]
        SemanticEmb["Semantic Embeddings (B, T, 1024)"]
    end
    
    subgraph "Codec (indextts/codec/maskgct_codec.py)"
        Codec["RepCodec"]
        Quantize["RepCodec.quantize()"]
        Codes["S_ref (Discrete Tokens)"]
    end
    
    subgraph "Style (indextts/s2mel/modules/campplus/DTDNN.py)"
        Fbank["torchaudio.compliance.kaldi.fbank"]
        CAMPPlus["CAMPPlus Model"]
        StyleEmb["Style Embedding (B, 192)"]
    end
    
    RawAudio --> LoadCut
    LoadCut --> Extractor
    Extractor --> InputFeatures
    Extractor --> AttentionMask
    
    InputFeatures --> GetEmb
    AttentionMask --> GetEmb
    GetEmb --> W2VBert
    W2VBert --> HiddenStates
    HiddenStates --> Normalize
    Normalize --> SemanticEmb
    
    SemanticEmb --> Quantize
    Quantize --> Codes
    
    LoadCut --> Fbank
    Fbank --> CAMPPlus
    CAMPPlus --> StyleEmb
    
    SemanticEmb -.-> GPT["UnifiedVoice (GPT)"]
    Codes -.-> S2Mel["MyModel (S2Mel)"]
    StyleEmb -.-> S2Mel
```
**Sources:** [indextts/infer_v2.py:128-142](), [indextts/infer_v2.py:433-448](), [indextts/utils/maskgct_utils.py:146-155](), [indextts/codec/maskgct_codec.py:4-7]()

---

## Component Details

### SeamlessM4TFeatureExtractor

The `SeamlessM4TFeatureExtractor` is a pre-trained feature extractor from Hugging Face's Transformers library that prepares audio for the `w2v-bert-2.0` model.

| Property | Value |
|----------|-------|
| Model Source | `facebook/w2v-bert-2.0` |
| Input Sample Rate | 16000 Hz |
| Output | `input_features` tensor (audio features) |
| Output | `attention_mask` tensor (valid frame indicators) |

The extractor handles audio resampling to 16kHz and feature extraction suitable for wav2vec-style models. It is initialized in the `IndexTTS2.__init__` method using the local `w2v_bert` directory [indextts/infer_v2.py:128-129]().

**Sources:** [indextts/infer_v2.py:128-129](), [indextts/infer_v2.py:433-437]()

### w2v-bert-2.0 Semantic Model

The semantic model architecture uses the `Wav2Vec2BertModel` to extract semantic features from audio. IndexTTS2 specifically targets internal representations that capture linguistic and prosodic content.

| Property | Value |
|----------|-------|
| Architecture | `w2v-bert-2.0` |
| Hidden States Used | Layer 17 |
| Output Dimension | 1024 |
| Normalization | Per-feature mean/std (from `wav2vec2bert_stats.pt`) |

The model extracts features by selecting the 17th layer hidden states and applying normalization using pre-computed mean and standard deviation tensors [indextts/utils/maskgct_utils.py:153-155]().

**Sources:** [indextts/infer_v2.py:130-135](), [indextts/utils/maskgct_utils.py:146-155]()

### MaskGCT Semantic Codec (RepCodec)

The semantic codec quantizes continuous semantic embeddings into discrete tokens. It is built upon the `RepCodec` model [indextts/codec/maskgct_codec.py:5]().

| Component | Class | Description |
|-----------|-------|-------------|
| Quantizer | `ResidualVQ` | Multi-stage residual vector quantization [indextts/codec/amphion_codec/quantize/residual_vq.py:22]() |
| Codebook Size | 8192 | Total entries in the quantization codebook |
| Quantizer Type | "vq" | Standard vector quantization using `EuclideanCodebook` |

The `ResidualVQ` module allows for hierarchical quantization by passing residuals through successive `VectorQuantize` layers [indextts/codec/amphion_codec/quantize/residual_vq.py:108-121]().

**Sources:** [indextts/codec/maskgct_codec.py:4-7](), [indextts/codec/amphion_codec/quantize/residual_vq.py:22-67](), [indextts/codec/amphion_codec/quantize/vector_quantize.py:76-108]()

### CAMPPlus Style Extraction

`CAMPPlus` extracts global speaker style embeddings from audio. This component provides speaker-specific style information to the `S2Mel` synthesis component.

| Property | Value |
|----------|-------|
| Model Class | `CAMPPlus` |
| Feature Dimension | 80 (mel bins) |
| Embedding Size | 192 |
| Input Feature Type | Kaldi fbank |

During inference, audio is converted to fbank features using `torchaudio.compliance.kaldi.fbank` [indextts/infer_v2.py:443-446](), normalized, and passed through the `campplus_model` to generate a 192-dimensional vector [indextts/infer_v2.py:448]().

**Sources:** [indextts/infer_v2.py:152-160](), [indextts/infer_v2.py:443-448](), [indextts/s2mel/modules/campplus/DTDNN.py:165]()

---

## Integration and Data Flow

The following diagram bridges the semantic components to the generation models (`UnifiedVoice` GPT and `MyModel` S2Mel).

### Diagram: Model Integration Bridge
```mermaid
graph LR
    subgraph "Semantic Output"
        SemEmb["Semantic Embedding<br/>(1024 dim)"]
        Codes["Discrete Codes<br/>(S_ref)"]
        Style["Style Embedding<br/>(192 dim)"]
    end

    subgraph "GPT Space (indextts/gpt/model_v2.py)"
        GPT["UnifiedVoice.inference_speech()"]
        Merge["UnifiedVoice.merge_emovec()"]
    end

    subgraph "S2Mel Space (indextts/s2mel/modules/commons.py)"
        S2Mel["MyModel"]
        LR["length_regulator"]
        CFM["cfm.inference()"]
    end

    SemEmb --> Merge
    Merge --> GPT
    Codes --> LR
    LR --> CFM
    Style --> CFM
```
**Sources:** [indextts/infer_v2.py:546-575](), [indextts/infer_v2.py:633-649]()

### Speaker Conditioning Pipeline

The speaker conditioning extracts features that define the target speaker's voice identity. This process is cached in `IndexTTS2` to avoid redundant computation.

1.  **Audio Loading**: `_load_and_cut_audio()` loads the prompt and truncates it to a maximum of 15 seconds [indextts/infer_v2.py:429]().
2.  **Semantic Extraction**: The 16kHz resampled audio is passed through `get_emb()` to produce `spk_cond_emb` [indextts/infer_v2.py:438]().
3.  **Quantization**: `semantic_codec.quantize()` converts the embeddings into discrete `S_ref` codes [indextts/infer_v2.py:440]().
4.  **Style Extraction**: `campplus_model` extracts the 192-dimensional style vector [indextts/infer_v2.py:448]().
5.  **Caching**: Results are stored in `self.cache_spk_cond`, `self.cache_s2mel_style`, and `self.cache_s2mel_prompt` [indextts/infer_v2.py:458-461]().

**Sources:** [indextts/infer_v2.py:422-464](), [indextts/infer_v2.py:320-332]()

### Emotion Conditioning Pipeline

The emotion conditioning pipeline extracts expressive features from reference audio or blends them from an emotion vector.

*   **Audio-based**: Similar to speaker conditioning, it extracts `emo_cond_emb` from an `emo_audio_prompt` [indextts/infer_v2.py:484-488]().
*   **Vector-based**: If an `emo_vector` (8D) is provided, it performs a weighted sum of pre-computed emotion matrices (`self.emo_matrix`) [indextts/infer_v2.py:466-477]().
*   **Blending**: The `gpt.merge_emovec()` function blends speaker and emotion embeddings based on an `emo_alpha` weight [indextts/infer_v2.py:546-552]().

**Sources:** [indextts/infer_v2.py:466-494](), [indextts/infer_v2.py:546-556]()

---

## Feature Consumption

### GPT Model
The `UnifiedVoice` GPT model consumes the semantic features in two phases:
1.  **Autoregressive Generation**: Uses `spk_cond_emb` and `emo_cond_emb` to predict mel codes [indextts/infer_v2.py:558-575]().
2.  **Latent Projection**: The GPT forward pass projects the generated codes and semantic features into a latent space for S2Mel [indextts/infer_v2.py:614-625]().

### S2Mel Model
The `S2Mel` component uses the semantic features for final spectrogram synthesis:
1.  **Quantizer**: `semantic_codec.quantizer.vq2emb()` converts GPT-generated codes back to embeddings [indextts/infer_v2.py:634]().
2.  **Length Regulation**: The `length_regulator` aligns semantic features with the target mel-spectrogram time scale [indextts/infer_v2.py:641-645]().
3.  **CFM Inference**: The Conditional Flow Matching (CFM) module uses the style embedding and the regulated semantic features to generate the mel-spectrogram [indextts/infer_v2.py:647-649]().

**Sources:** [indextts/infer_v2.py:558-649](), [indextts/codec/amphion_codec/quantize/residual_vq.py:144-152]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/index2.5_video_cover.png](assets/index2.5_video_cover.png)
- [assets/indextts_icon.png](assets/indextts_icon.png)
- [backends/trt/README.md](backends/trt/README.md)
- [indextts/accel/__init__.py](indextts/accel/__init__.py)
- [indextts/accel/accel_engine.py](indextts/accel/accel_engine.py)
- [indextts/accel/attention.py](indextts/accel/attention.py)
- [indextts/accel/gpt2_accel.py](indextts/accel/gpt2_accel.py)
- [indextts/accel/kv_manager.py](indextts/accel/kv_manager.py)

</details>



This document covers advanced features and optimization techniques in IndexTTS2. These features enable fine-grained control over emotion, text processing strategies, multilingual support, and high-performance inference backends.

For basic usage, see [Getting Started](#2). For core architecture details, see [Core Components](#4).

## Overview

IndexTTS2 provides several advanced capabilities that extend beyond basic text-to-speech synthesis:

- **Emotion Control**: Four methods for controlling emotional expression in generated speech, ranging from reference audio to natural language descriptions.
- **Text Segmentation**: Intelligent text splitting strategies to manage long inputs while preserving prosody.
- **Multilingual Support**: Robust language detection and normalization for Chinese, English, Japanese, Spanish, and Arabic.
- **Performance Optimization**: Techniques including FP16/BF16 inference, KV-caching, and memory management.
- **CUDA Acceleration**: The `AccelInferenceEngine` providing CUDA graph capture and paged attention for high-throughput synthesis.
- **TensorRT Backend**: A dedicated "Faster IndexTTS-2" backend for production-grade acceleration and Triton serving.

## Emotion Control Methods

IndexTTS2 provides four distinct methods for controlling emotional expression. These are managed via the `emo_mode` parameter during the inference flow.

### Emotion Control Architecture

```mermaid
graph TB
    subgraph "Input_Processing"
        "User_Input" --> "Mode_Selection"{"emo_mode?"}
        "Mode_Selection" -- "0" --> "Same_as_Speaker"["spk_audio_prompt"]
        "Mode_Selection" -- "1" --> "Ref_Audio"["emo_audio_prompt"]
        "Mode_Selection" -- "2" --> "Vector_Input"["8D_Emotion_Vector"]
        "Mode_Selection" -- "3" --> "Text_Input"["Natural_Language_Description"]
    end

    subgraph "Core_Logic_Entities"
        "Text_Input" --> "QwenEmotion"["QwenEmotion Model<br/>indextts/infer_v2.py:713"]
        "QwenEmotion" --> "Vector_Input"
        "Vector_Input" --> "Matrix_Lookup"["emo_matrix + spk_matrix<br/>indextts/infer_v2.py:176-181"]
        "Ref_Audio" --> "Feature_Extract"["SeamlessM4TFeatureExtractor"]
        "Same_as_Speaker" --> "Feature_Extract"
    end

    subgraph "Output_Generation"
        "Matrix_Lookup" --> "Merge"["merge_emovec()<br/>indextts/infer_v2.py:546"]
        "Feature_Extract" --> "Merge"
        "Merge" --> "GPT_Inference"["GPT2InferenceModel<br/>indextts/gpt/model_v2.py:45"]
    end
```
Sources: [indextts/infer_v2.py:351-420](), [indextts/gpt/model_v2.py:45-55](), [indextts/infer_v2.py:713-736]()

For details on the specific algorithms and the Qwen-based text-to-emotion mapping, see [Emotion Control Methods](#5.1).

## Text Segmentation Strategies

To handle long texts, IndexTTS2 employs a hierarchical segmentation strategy to ensure segments fit within the GPT model's context window while minimizing prosodic breaks.

| Tier | Split Character | Priority | Purpose |
| :--- | :--- | :--- | :--- |
| 1 | `。！？；：. ! ? ; :` | Highest | Sentence boundaries |
| 2 | `，、 ,` | Medium | Clause boundaries |
| 3 | `— -` | Low | Phrase boundaries |
| 4 | Length-based | Final Resort | Forced split at `max_text_tokens_per_segment` |

The `max_text_tokens_per_segment` parameter (typically 80-200) controls the granularity of these splits. For details on the `split_segments_by_token` algorithm and quality tradeoffs, see [Text Segmentation Strategies](#5.2).

Sources: [indextts/infer_v2.py:498-500](), [indextts/infer_v2.py:580-584]()

## Multilingual Support

IndexTTS2 supports seamless switching between multiple languages. The system uses a `TextNormalizer` to detect and route text through language-specific pipelines.

- **Chinese/English**: Handled via `jieba`, `WeTextProcessing`, and `g2p-en`.
- **Japanese**: Utilizes `fugashi` and `JapaneseG2PProcessor`.
- **Spanish/Arabic**: Integrated via NeMo TN (Text Normalization) components.
- **Internationalization**: The UI and error messaging are localized using `I18nAuto` and JSON locale files.

For details on the language detection logic and pronunciation annotation syntax for each language, see [Multilingual Support](#5.3).

Sources: [indextts/infer_v2.py:169-174](), [indextts/infer_v2.py:502-505]()

## Performance Optimization

The codebase includes several optimizations to reduce latency and VRAM usage:
- **Precision**: Support for FP16 and BF16 inference to leverage modern GPU hardware.
- **Caching**: Speaker, emotion, and s2mel embeddings are cached to avoid redundant feature extraction [indextts/gpt/model_v2.py:87-89]().
- **KV-Cache**: The GPT components implement a standard KV-cache to accelerate autoregressive generation [indextts/gpt/model_v2.py:90-118]().
- **Low-VRAM Mode**: Specific memory management strategies for consumer-grade hardware.

For details on DeepSpeed integration and `torch.compile` usage, see [Performance Optimization](#5.4).

Sources: [indextts/gpt/model_v2.py:46-55](), [indextts/gpt/model_v2.py:87-118]()

## CUDA Acceleration Engine

For high-performance production environments, IndexTTS2 includes the `AccelInferenceEngine`. This engine moves beyond standard PyTorch execution by utilizing custom attention kernels and GPU graph features.

### AccelInferenceEngine Components

```mermaid
graph LR
    subgraph "AccelInferenceEngine_Class [indextts/accel/accel_engine.py:34]"
        "KV_Manager"["KVCacheManager<br/>indextts/accel/kv_manager.py:71"]
        "Sampler"["Sampler Module<br/>indextts/accel/accel_engine.py:16"]
        "CUDA_Graphs"["CUDA Graph Capture/Replay<br/>indextts/accel/accel_engine.py:78"]
    end

    subgraph "Memory_Architecture"
        "KV_Manager" --> "Blocks"["KVCacheBlock<br/>indextts/accel/kv_manager.py:10"]
        "Blocks" --> "Paged_Attention"["Slot Mapping & Block Tables<br/>indextts/accel/kv_manager.py:111"]
    end

    subgraph "Entity_Integration"
        "AccelInferenceEngine" --> "GPT2Accel"["GPT2AccelModel<br/>indextts/accel/gpt2_accel.py:124"]
        "GPT2Accel" --> "Attention_Impl"["Attention Module<br/>indextts/accel/attention.py:107"]
    end
```
Sources: [indextts/accel/accel_engine.py:34-76](), [indextts/accel/kv_manager.py:10-15](), [indextts/accel/kv_manager.py:71-104](), [indextts/accel/attention.py:107-154]()

**Key Features**:
- **Paged Attention**: The `KVCacheManager` organizes memory into `KVCacheBlock` units, allowing for efficient non-contiguous memory allocation [indextts/accel/kv_manager.py:71-104]().
- **CUDA Graphs**: Reduces CPU overhead by capturing the execution graph for the fixed-size decode steps [indextts/accel/accel_engine.py:44-61]().
- **Flash Attention**: Integration with `flash_attn` for high-speed attention calculations [indextts/accel/attention.py:6-7]().

For details on paged attention implementation and CUDA graph replay, see [CUDA Acceleration Engine](#5.5).

Sources: [indextts/accel/accel_engine.py:16-31](), [indextts/accel/accel_engine.py:44-61](), [indextts/accel/kv_manager.py:71-104]()

## TensorRT Backend

The `backends/trt/` directory contains "Faster IndexTTS-2", a fully accelerated inference and serving solution built with NVIDIA TensorRT and TensorRT-LLM.

- **RTF Benchmarks**: Achieves significant speedups (e.g., 0.1365 RTF on RTX 4090 vs 0.3263 for standard PyTorch) [backends/trt/README.md:69-75]().
- **Triton Serving**: Supports both streaming (low TTFA) and non-streaming production serving via `triton_server.py` [backends/trt/README.md:20-22]().
- **Optimized Pipeline**: Includes ONNX export scripts, engine building, and a dedicated `FasterIndexTTS2` Python API [backends/trt/README.md:126-133]().

For details on the TRT engine building process and Triton deployment, see [TensorRT Backend](#5.6).

Sources: [backends/trt/README.md:1-23](), [backends/trt/README.md:63-88]()

---

# Page: Emotion Control Methods

# Emotion Control Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_tests/test_cli_v2_batch.py](cli_tests/test_cli_v2_batch.py)
- [cli_tests/test_cli_v2_check.py](cli_tests/test_cli_v2_check.py)
- [cli_tests/test_cli_v2_config.py](cli_tests/test_cli_v2_config.py)
- [examples/cases.jsonl](examples/cases.jsonl)
- [indextts/cli_v2.py](indextts/cli_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/utils/presets.py](indextts/utils/presets.py)
- [tools/i18n/locale/en_US.json](tools/i18n/locale/en_US.json)
- [tools/i18n/locale/zh_CN.json](tools/i18n/locale/zh_CN.json)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for IndexTTS2's emotion control system, which enables independent control of emotional expression separate from speaker identity. IndexTTS2 supports four distinct emotion control methods, ranging from automatic extraction to manual specification, allowing fine-grained control over the emotional tone of synthesized speech.

For information about the broader emotion control system architecture and how emotion features integrate with other components, see [Emotion Control System](#4.7). For usage examples and practical recommendations, see [Examples and Use Cases](#6).

## Overview of Emotion Control Methods

IndexTTS2 implements four emotion control methods, each suited to different use cases and levels of user control. In the code, these are handled via parameters in the `IndexTTS2.infer` method [indextts/infer_v2.py:351-388]().

| Method | Mode Index | Input Type | Description | Use Case |
|--------|-----------|------------|-------------|----------|
| Same as Speaker | 0 | Audio only | Emotion extracted from speaker reference | Quick voice cloning with natural emotion |
| Reference Audio | 1 | Two audio files | Separate timbre and emotion references | Precise emotion control from samples |
| 8D Vector | 2 | Numeric vector | Manual emotion specification | Programmatic control, mixing emotions |
| Text Description | 3 | Text string | Natural language emotion description | User-friendly emotion guidance |

**Sources:** [indextts/infer_v2.py:351-703](), [examples/cases.jsonl:1-14](), [tools/i18n/locale/en_US.json:6-8]()

## Emotion Control Method Architecture

```mermaid
flowchart TB
    subgraph "Input Layer"
        SpkAudio["spk_audio_prompt<br/>(Speaker Reference)"]
        EmoAudio["emo_audio_prompt<br/>(Emotion Reference)"]
        EmoVec["emo_vector<br/>[8D array]"]
        EmoText["emo_text<br/>(Text Description)"]
        UseEmoText["use_emo_text<br/>(Boolean Flag)"]
    end
    
    subgraph "Method Selection Logic"
        ModeCheck{"IndexTTS2.infer()<br/>Logic Flow"}
    end
    
    subgraph "Method 0: Same as Speaker"
        M0_Process["emo_audio_prompt = spk_audio_prompt<br/>emo_alpha = 1.0"]
        M0_Extract["SeamlessM4TFeatureExtractor"]
        M0_Semantic["Wav2Vec2BertModel"]
    end
    
    subgraph "Method 1: Reference Audio"
        M1_Process["Use separate emo_audio_prompt"]
        M1_Extract["SeamlessM4TFeatureExtractor"]
        M1_Semantic["Wav2Vec2BertModel"]
        M1_Alpha["Alpha Blending<br/>emo_alpha: 0.0-1.0"]
    end
    
    subgraph "Method 2: 8D Vector"
        M2_Normalize["normalize_emo_vec()<br/>Apply bias & clamp"]
        M2_Matrix["Emotion Matrix Lookup<br/>feat2.pt"]
        M2_SpkMatrix["Speaker Matrix<br/>feat1.pt"]
        M2_Blend["Weighted Sum<br/>emovec_mat"]
        M2_Random{"use_random?"}
    end
    
    subgraph "Method 3: Text Description"
        M3_Qwen["QwenEmotion.inference()"]
        M3_Convert["QwenEmotion.convert()"]
        M3_ToVector["Generate 8D Vector"]
        M3_Scale["Scale by emo_alpha"]
    end
    
    subgraph "Conditioning Layer"
        MergeEmovec["UnifiedVoice.merge_emovec()<br/>Alpha blending"]
        SpkCond["spk_cond_emb"]
        EmoCond["emo_cond_emb"]
        FinalEmovec["Final emovec<br/>512-dim"]
    end
    
    subgraph "GPT Processing"
        GPTInfer["UnifiedVoice.inference_speech()"]
    end
    
    SpkAudio --> ModeCheck
    EmoAudio --> ModeCheck
    EmoVec --> ModeCheck
    EmoText --> ModeCheck
    UseEmoText --> ModeCheck
    
    ModeCheck -->|"Mode 0"| M0_Process
    M0_Process --> M0_Extract
    M0_Extract --> M0_Semantic
    
    ModeCheck -->|"Mode 1"| M1_Process
    M1_Process --> M1_Extract
    M1_Extract --> M1_Semantic
    M1_Semantic --> M1_Alpha
    
    ModeCheck -->|"Mode 2"| M2_Normalize
    M2_Normalize --> M2_Matrix
    M2_Matrix --> M2_SpkMatrix
    M2_SpkMatrix --> M2_Random
    M2_Random --> M2_Blend
    
    ModeCheck -->|"Mode 3"| M3_Qwen
    UseEmoText --> M3_Qwen
    M3_Qwen --> M3_Convert
    M3_Convert --> M3_ToVector
    M3_ToVector --> M3_Scale
    M3_Scale --> M2_Normalize
    
    M0_Semantic --> EmoCond
    M1_Alpha --> EmoCond
    M2_Blend --> FinalEmovec
    
    SpkAudio --> SpkCond
    SpkCond --> MergeEmovec
    EmoCond --> MergeEmovec
    MergeEmovec --> FinalEmovec
    
    FinalEmovec --> GPTInfer
```

**Emotion Control Method Selection and Processing Flow**

This diagram illustrates the branching logic for each emotion control method and how they converge into the final emotion conditioning vector (`emovec`) used by the GPT model.

**Sources:** [indextts/infer_v2.py:351-703](), [indextts/gpt/model_v2.py:531-542]()

## Method 0: Same as Speaker Voice

### Description

The default emotion control method extracts emotion directly from the speaker reference audio. This mode provides natural, coherent emotion that matches the speaker's timbre without requiring additional inputs.

### Implementation Details

When no explicit emotion control is specified, the system automatically routes emotion extraction through the speaker audio path [indextts/infer_v2.py:414-420]():

```python
# Logic in infer_v2.py lines 414-420
if emo_audio_prompt is None:
    emo_audio_prompt = spk_audio_prompt
    emo_alpha = 1.0
```

The speaker reference audio is processed through:

1. **Feature Extraction**: [indextts/infer_v2.py:433-437]()
   - `SeamlessM4TFeatureExtractor` converts audio to features.
   - Generates `input_features` and `attention_mask`.

2. **Semantic Embedding**: [indextts/infer_v2.py:438-445]()
   - `Wav2Vec2BertModel` processes features.
   - Applies normalization with pre-computed mean/std statistics [indextts/infer_v2.py:133-135]().

3. **Caching**: [indextts/infer_v2.py:422-465]()
   - Speaker conditioning is cached in `cache_spk_cond`.
   - Emotion conditioning is cached in `cache_emo_cond`.
   - Cache is invalidated only when reference audio changes.

### Usage Example

```python
from indextts.infer_v2 import IndexTTS2
tts = IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints")

# Method 0: Emotion automatically extracted from speaker audio
tts.infer(
    spk_audio_prompt='examples/voice_01.wav',
    text="Welcome to IndexTTS!",
    output_path="output.wav"
)
```

**Sources:** [indextts/infer_v2.py:414-420](), [indextts/infer_v2.py:422-465](), [examples/cases.jsonl:1-4]()

## Method 1: Emotion Reference Audio

### Description

This method separates timbre control from emotion control by using two distinct audio references. The speaker audio provides the voice identity while a separate emotion reference audio provides the emotional expression.

### Alpha Blending Mechanism

The `emo_alpha` parameter (range 0.0-1.0, default 1.0) controls the blend between speaker and emotion references. The blending formula is implemented in the GPT model's `merge_emovec` method [indextts/gpt/model_v2.py:531-542]():

```python
# From model_v2.py
emovec = (1 - alpha) * spk_cond_emb + alpha * emo_cond_emb
```

### Cache Management

Both speaker and emotion conditioning are cached independently to allow reusing expensive feature extraction [indextts/infer_v2.py:198-206]().

| Cache Variable | Content | Invalidation Trigger |
|----------------|---------|---------------------|
| `cache_spk_audio_prompt` | Path to speaker audio | Audio path changes |
| `cache_spk_cond` | Speaker semantic embedding | Speaker audio changes |
| `cache_emo_audio_prompt` | Path to emotion audio | Audio path changes |
| `cache_emo_cond` | Emotion semantic embedding | Emotion audio changes |

**Sources:** [indextts/infer_v2.py:479-494](), [indextts/gpt/model_v2.py:531-542]()

### Usage Examples

```python
# Method 1: Separate emotion reference with specific alpha
tts.infer(
    spk_audio_prompt='examples/voice_07.wav',
    text="你看看你，对我还有没有一点父子之间的信任了。",
    emo_audio_prompt="examples/emo_hate.wav",
    emo_alpha=0.65,
    output_path="hateful_voice.wav"
)
```

**Sources:** [examples/cases.jsonl:10-11](), [indextts/infer_v2.py:479-494]()

## Method 2: 8-Dimensional Emotion Vector

### Description

This method provides programmatic control over emotion by directly specifying an 8-dimensional vector representing emotion intensities. Each dimension corresponds to a discrete emotion category.

### Emotion Dimensions

The 8D emotion vector follows this strict ordering [indextts/infer_v2.py:723-737]():

| Index | Emotion (EN) | Emotion (CN) | Range | WebUI Label |
|-------|--------------|--------------|-------|-------------|
| 0 | happy | 高兴 | 0.0-1.0 | 喜 |
| 1 | angry | 愤怒 | 0.0-1.0 | 怒 |
| 2 | sad | 悲伤 | 0.0-1.0 | 哀 |
| 3 | afraid | 恐惧 | 0.0-1.0 | 惧 |
| 4 | disgusted | 反感 | 0.0-1.0 | 厌恶 |
| 5 | melancholic | 低落 | 0.0-1.0 | 低落 |
| 6 | surprised | 惊讶 | 0.0-1.0 | 惊喜 |
| 7 | calm | 自然 | 0.0-1.0 | 平静 |

**Sources:** [indextts/infer_v2.py:723-737](), [tools/i18n/locale/en_US.json:11-18](), [tools/i18n/locale/zh_CN.json:11-18]()

### Validation and Constraints

The system applies strict validation to the 8D vector:

1. **Normalization**: `normalize_emo_vec()` applies bias factors and clamps the sum [indextts/infer_v2.py:334-348]().
2. **Sum Limit**: The sum of emotion vectors cannot exceed 0.8 (internally clamped) or 1.5 (WebUI validation) [indextts/infer_v2.py:342-346](), [tools/i18n/locale/en_US.json:22]().
3. **Bias Factors**: Specific emotions are weighted to prevent artifacts [indextts/infer_v2.py:337-340]():
   - Happy: 0.9375
   - Angry: 0.875
   - Surprised: 0.6875
   - Calm: 0.5625

### Matrix-Based Emotion Embedding

The emotion matrix system maps intensities to learned embeddings using two files: `feat1.pt` (speaker matrix) and `feat2.pt` (emotion matrix) [indextts/infer_v2.py:176-184]().

```mermaid
flowchart TB
    subgraph "Matrix Lookup"
        LoadMatrix["torch.load(feat2.pt)"]
        LoadSpkMatrix["torch.load(feat1.pt)"]
    end
    
    subgraph "Index Selection"
        RandomCheck{"use_random?"}
        RandomIndex["random.randint()"]
        CosineIndex["find_most_similar_cosine()"]
    end
    
    subgraph "Weighted Combination"
        WeightedSum["weight_vector * emo_matrix"]
        SumVectors["torch.sum(emovec_mat, 0)"]
    end
    
    LoadMatrix --> RandomCheck
    LoadSpkMatrix --> RandomCheck
    RandomCheck -->|"True"| RandomIndex
    RandomCheck -->|"False"| CosineIndex
    
    RandomIndex --> WeightedSum
    CosineIndex --> WeightedSum
    WeightedSum --> SumVectors
```

**Sources:** [indextts/infer_v2.py:176-184](), [indextts/infer_v2.py:466-477](), [indextts/infer_v2.py:705-711]()

## Method 3: Text-Based Emotion Description

### Description

This method uses natural language descriptions to guide emotion generation. A fine-tuned Qwen model (`QwenEmotion`) converts text descriptions into 8D emotion vectors [indextts/infer_v2.py:713-722]().

### QwenEmotion Implementation

The `QwenEmotion` class handles text-to-vector conversion [indextts/infer_v2.py:713-824]():

1. **Prompting**: Uses a system prompt "文本情感分类" [indextts/infer_v2.py:773]().
2. **Inference**: Generates a JSON-like response containing emotion intensities [indextts/infer_v2.py:787-813]().
3. **Keyword Workaround**: Since the model may confuse "sad" and "melancholic", the code checks for specific keywords like "melancholy" or "depression" to swap the vector indices [indextts/infer_v2.py:738-747]().

### Automatic Extraction from Script

If `use_emo_text` is True but `emo_text` is None, the system uses the main synthesis text as the emotion prompt [indextts/infer_v2.py:395-402]().

**Sources:** [indextts/infer_v2.py:713-824](), [indextts/infer_v2.py:390-413]()

## CLI Flags and Batch Synthesis

The CLI (`indextts2`) supports these methods via flags [indextts/cli_v2.py:198-206]():

- `--voice`: Speaker reference audio.
- `--emotion-audio`: Emotion reference audio (Method 1).
- `--emotion-text`: Emotion description text (Method 3).
- `--emotion-vector`: Comma-separated 8D vector (Method 2).
- `--emotion-weight`: Maps to `emo_alpha`.

### Batch Manifest (JSONL)

The batch file format supports per-task emotion control [examples/cases.jsonl:1-14]():

```json
{"prompt_audio": "voice_11.wav", "emo_mode": 3, "lang": "ZH", "text": "这些年的时光终究是错付了...", "emo_text": "极度悲伤"}
```

**Sources:** [indextts/cli_v2.py:198-206](), [examples/cases.jsonl:1-14]()

## Performance and Optimization

1. **Qwen Loading**: The `use_qwen_emo` flag in `IndexTTS2.__init__` controls whether the LLM is loaded to save VRAM [indextts/infer_v2.py:91-95]().
2. **Alpha Blending**: Alpha blending occurs in the GPT model, allowing for zero-shot emotion transfer with minimal computational cost [indextts/gpt/model_v2.py:531-542]().
3. **Preset Management**: The system allows saving voice and emotion configurations as presets [indextts/utils/presets.py:81-120]().

**Sources:** [indextts/infer_v2.py:91-95](), [indextts/utils/presets.py:81-120]()

---

# Page: Text Segmentation Strategies

# Text Segmentation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/infer.py](indextts/infer.py)
- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/front.py](indextts/utils/front.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_v2.py](tests/test_v2.py)
- [webui.py](webui.py)

</details>



This page explains how IndexTTS segments long text inputs into manageable chunks for generation. Text segmentation is necessary because the GPT model has a maximum token limit per generation pass, and proper segmentation maintains speech coherence while managing memory usage.

For information about text normalization and tokenization that precedes segmentation, see **4.3 Text Processing and Normalization**. For general performance optimization strategies including the impact of segmentation on VRAM usage, see **5.4 Performance Optimization**.

---

## Overview

The IndexTTS system processes text through a multi-stage pipeline before synthesis. After tokenization, long texts must be split into segments that fit within the GPT model's text position embedding constraints. The segmentation strategy aims to:

1.  **Respect natural sentence boundaries** to maintain prosodic coherence.
2.  **Balance segment length** to optimize VRAM usage and generation speed.
3.  **Avoid fragmentation** that would create unnaturally short or choppy segments.
4.  **Support streaming inference** by allowing early segment generation.

The primary segmentation algorithm is implemented in `TextTokenizer.split_segments_by_token()` and uses a hierarchical splitting strategy with intelligent merging.

**Sources:** [indextts/utils/front.py:344-436](), [webui.py:34-35]()

---

## Hierarchical Splitting Algorithm

### Four-Tier Splitting Strategy

The segmentation algorithm employs a recursive four-tier hierarchy to determine split points. It specifically checks for punctuation, commas, and hyphens in that order.

**Diagram: Hierarchical Splitting Flow**
```mermaid
graph TB
    Input["Tokenized Text<br/>(List[str])"]
    
    Tier1["Tier 1:<br/>Punctuation Split"]
    Tier2["Tier 2:<br/>Comma Split"]
    Tier3["Tier 3:<br/>Hyphen Split"]
    Tier4["Tier 4:<br/>Length Split"]
    
    Check1{"Contains<br/>punctuation?"}
    Check2{"Contains<br/>comma?"}
    Check3{"Contains<br/>hyphen?"}
    Check4{"Exceeds<br/>max_length?"}
    
    Merge["Merge Adjacent<br/>Small Segments"]
    Output["Final Segments"]
    
    Input --> Tier1
    Tier1 --> Check1
    Check1 -->|"Yes"| Split1["Split at:<br/>. ! ? ... ▁. ▁?"]
    Check1 -->|"No"| Tier2
    
    Split1 --> Tier2
    Tier2 --> Check2
    Check2 -->|"Yes"| Split2["Recursive Split<br/>at: , ▁,"]
    Check2 -->|"No"| Tier3
    
    Split2 --> Tier3
    Tier3 --> Check3
    Check3 -->|"Yes"| Split3["Recursive Split<br/>at: -"]
    Check3 -->|"No"| Tier4
    
    Split3 --> Tier4
    Tier4 --> Check4
    Check4 -->|"Yes"| Split4["Force Split<br/>by Length<br/>(with warning)"]
    Check4 -->|"No"| Merge
    
    Split4 --> Merge
    Merge --> Output
```
**Sources:** [indextts/utils/front.py:344-422]()

### Annotation-Aware Splitting

IndexTTS supports a pronunciation annotation syntax `<word|pronunciation>`. To prevent the normalizer or segmenter from breaking these markers, `TextNormalizer` uses `_protect_pronunciation_annotations` to replace them with `PRONPLACEHOLDER` tags during processing [indextts/utils/front.py:143-164](). The segmenter respects these boundaries to ensure a pronunciation marker is never split across two audio segments.

### Punctuation Marks (Tier 1)

The primary split tokens are defined in `TextTokenizer.punctuation_marks_tokens` [indextts/utils/front.py:424-432]():

```python
punctuation_marks_tokens = [
    ".",      # Period
    "!",      # Exclamation
    "?",      # Question mark
    "▁.",     # Period with space prefix
    "▁?",     # Question mark with space prefix
    "▁...",   # Ellipsis with space prefix
]
```

The algorithm splits at these tokens when the current segment length is within `max_text_tokens_per_segment`. Special handling ensures that quotation marks following punctuation (e.g., `.'`) are kept together [indextts/utils/front.py:424-432]().

### Recursive Comma and Hyphen Splitting (Tiers 2 & 3)

If a segment lacks tier-1 punctuation but exceeds the length limit, the algorithm recursively attempts to split by commas [indextts/utils/front.py:364-368]() and then by hyphens [indextts/utils/front.py:369-373]().

### Force Split by Length (Tier 4)

When all natural boundaries fail and the segment exceeds the maximum length, the segment is split by brute force based on token count [indextts/utils/front.py:386-399]().

---

## Segment Merging Logic

After hierarchical splitting, the algorithm merges adjacent small segments to prevent excessive fragmentation. It checks if the sum of the previous segment and current segment lengths is less than the maximum allowed tokens, or if they are both very short (less than half the limit) [indextts/utils/front.py:406-422]().

---

## Configuration Parameters

### max_text_tokens_per_segment

This is the primary control parameter for segmentation behavior.

| Parameter | Type | Range | Default (Web UI) | GPT Model Limit |
| :--- | :--- | :--- | :--- | :--- |
| `max_text_tokens_per_segment` | int | 20 - 512 | 120 | 602 (v2.5) |

**Recommended Range:** 80-200 tokens.
*   **Larger values:** Improve speech flow and context but increase VRAM usage.
*   **Smaller values:** Reduce VRAM usage and allow faster first-byte-out in streaming, but may cause choppy prosody.

**Sources:** [webui.py:34](), [tests/test_v2.py:195]()

### Interface Controls

*   **Web UI:** Managed via the `gui_seg_tokens` argument which defaults to 120 [webui.py:34]().
*   **Python API:** Handled within the inference classes (`IndexTTS2`) which use the `TextTokenizer` to manage segment boundaries [indextts/infer_v2_5.py:102]().

---

## Preview Functionality

The Web UI provides a preview of how the text will be segmented before the user starts the full synthesis.

**Diagram: Web UI Preview Logic**
```mermaid
graph LR
    "webui.py" -- "calls" --> "split_segments"["TextTokenizer.split_segments()"]
    "split_segments" -- "calls" --> "split_segments_by_token"["TextTokenizer.split_segments_by_token()"]
    "split_segments_by_token" -- "returns" --> List["List[List[str]]"]
    List -- "displayed in" --> Table["gr.Dataframe"]
```

### Implementation Details
The `webui.py` script uses a `gr.Dataframe` to display segments [webui.py:146-176](). This allows users to see exactly where the "cuts" will happen, preventing awkward mid-sentence breaks in critical dialogue.

---

## Quality Considerations and Tradeoffs

### Impact of Segment Length

**Diagram: Quality vs. Performance Tradeoffs**
```mermaid
graph TB
    subgraph "Short Segments (< 80 tokens)"
        Short1["Pros:<br/>• Low VRAM usage<br/>• Fast generation"]
        Short2["Cons:<br/>• Choppy prosody<br/>• Unnatural pauses"]
    end
    
    subgraph "Optimal Range (80-200 tokens)"
        Opt1["Pros:<br/>• Natural speech flow<br/>• Good context retention"]
        Opt2["Cons:<br/>• Moderate VRAM"]
    end
    
    subgraph "Long Segments (> 200 tokens)"
        Long1["Pros:<br/>• Maximum coherence"]
        Long2["Cons:<br/>• High VRAM usage<br/>• Risk of OOM errors"]
    end
```
**Sources:** [indextts/utils/front.py:394-399](), [tests/test_v2.py:201-203]()

### Integration with Inference Pipeline

Segmentation occurs after text normalization and tokenization but before the GPT model generates semantic codes. Each resulting segment is treated as a separate generation task.

1.  **Normalization:** `TextNormalizer.normalize()` [indextts/utils/front.py:173]().
2.  **Tokenization:** `TextTokenizer.encode()` [indextts/utils/front.py:313]().
3.  **Segmentation:** `TextTokenizer.split_segments()` [indextts/utils/front.py:433]().
4.  **GPT Generation:** The `gpt` model processes each segment.
5.  **Synthesis:** Segments are synthesized and concatenated into the final audio.

**Sources:** [indextts/utils/front.py:313-436](), [indextts/infer.py:122-125]()

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_ar.md](docs/README_ar.md)
- [docs/README_es.md](docs/README_es.md)
- [docs/README_ja.md](docs/README_ja.md)
- [indextts/gpt/model_v2_5.py](indextts/gpt/model_v2_5.py)
- [indextts/utils/ja_g2p.py](indextts/utils/ja_g2p.py)
- [indextts/utils/nemo_tn.py](indextts/utils/nemo_tn.py)
- [tools/i18n/locale/ar_SA.json](tools/i18n/locale/ar_SA.json)
- [tools/i18n/locale/es_ES.json](tools/i18n/locale/es_ES.json)
- [tools/i18n/locale/ja_JP.json](tools/i18n/locale/ja_JP.json)

</details>



IndexTTS provides comprehensive multilingual text processing capabilities with first-class support for Chinese, English, Japanese, Spanish, and Arabic. The system employs platform-specific text normalization libraries, language-aware tokenization, a robust pinyin handling system, and specialized G2P (Grapheme-to-Phoneme) processors for Japanese. Additionally, the web interface supports internationalization through locale-specific translation files.

## Overview of Multilingual Architecture

The multilingual support system consists of four main components:

| Component | Purpose | Key Entities |
|-----------|---------|-----------|
| **Text Normalization** | Language detection and text preprocessing (ZH, EN, AR, ES) | `indextts.utils.front.TextNormalizer`, `indextts.utils.nemo_tn.TextNormalizer` |
| **Japanese G2P** | Japanese tokenization and Hiragana conversion | `indextts.utils.ja_g2p.JapaneseG2PProcessor` |
| **Tokenization** | SentencePiece BPE with CJK preprocessing | `indextts.utils.front.TextTokenizer` |
| **Internationalization** | UI translations for Web interface | `tools.i18n.i18n.I18nAuto` |

**Sources:** [indextts/utils/front.py:12-183](), [indextts/utils/nemo_tn.py:85-152](), [indextts/utils/ja_g2p.py:5-30](), [tools/i18n/i18n.py:18-32]()

## Language Detection and Routing

The `TextNormalizer.use_chinese()` method automatically detects the primary language of input text to route it through the appropriate processing pipeline.

### Language Detection Flow

```mermaid
flowchart TD
    TextInput["Text Input"] --> HasChinese{"Contains Chinese<br/>Characters?<br/>[\u4e00-\u9fff]"}
    HasChinese -->|Yes| UseChinese["Route to Chinese Pipeline"]
    HasChinese -->|No| HasAlpha{"Contains<br/>Alphabetic Characters?"}
    HasAlpha -->|No| UseChinese
    HasAlpha -->|Yes| IsEmail{"Email Format?<br/>match_email()"}
    IsEmail -->|Yes| UseChinese
    IsEmail -->|No| HasPinyin{"Contains Pinyin<br/>with Tones?<br/>PINYIN_TONE_PATTERN"}
    HasPinyin -->|Yes| UseChinese
    HasPinyin -->|No| UseEnglish["Route to English Pipeline"]
```

The detection algorithm in `use_chinese()` prioritizes Chinese processing when:
- Chinese characters (U+4E00-U+9FFF) are present [indextts/utils/front.py:106-106]().
- Text contains no alphabetic characters (e.g., pure numbers) [indextts/utils/front.py:107-109]().
- Text matches email format patterns [indextts/utils/front.py:76-79]().
- Pinyin with tone markers (1-5) is detected using `PINYIN_TONE_PATTERN` [indextts/utils/front.py:81-86]().

**Sources:** [indextts/utils/front.py:76-113]()

## Multilingual Normalization (NeMo TN)

For IndexTTS-2.5, the system introduces `indextts.utils.nemo_tn.TextNormalizer` to handle a broader range of languages including Arabic and Spanish. This module maps ISO 639-1/3 language codes to NeMo-compatible grammars [indextts/utils/nemo_tn.py:49-68]().

### NeMo TN Language Mapping
| Service Code | ISO 639-3 | NeMo Target | Supported |
|--------------|-----------|-------------|-----------|
| `ar` | `arb`, `arz`, `ary`, `ars` | `ar` | Yes [indextts/utils/nemo_tn.py:50-62]() |
| `zh` | `zho`, `cmn` | `zh` | Yes [indextts/utils/nemo_tn.py:51-64]() |
| `es` | `spa` | `es` | Yes [indextts/utils/nemo_tn.py:52-65]() |
| `en` | `eng` | `en` | Yes [indextts/utils/nemo_tn.py:53-66]() |
| `ja` | `jpn` | N/A | No (Uses `ja_g2p` instead) [indextts/utils/nemo_tn.py:54-67]() |

The `normalize_text` function provides a lazy-loaded, singleton-based entry point for these languages, ensuring grammar rules are only built once [indextts/utils/nemo_tn.py:158-168]().

**Sources:** [indextts/utils/nemo_tn.py:49-168]()

## Japanese Processing (G2P)

Japanese text requires specialized handling due to the mix of Kanji, Hiragana, and Katakana. The `JapaneseG2PProcessor` handles this via `fugashi` or `MeCab` backends [indextts/utils/ja_g2p.py:16-30]().

### Japanese Processing Logic
1.  **Tokenization:** Splits text into surface forms and Katakana readings [indextts/utils/ja_g2p.py:32-58]().
2.  **Conversion:** Converts Katakana to Hiragana using `kata2hira` [indextts/utils/ja_g2p.py:61-66]().
3.  **G2P Augmentation:** During training/inference, Kanji tokens are randomly replaced with Hiragana based on `g2p_ratio` to improve phonetic robustness [indextts/utils/ja_g2p.py:73-88]().

```mermaid
graph LR
    subgraph "JapaneseG2PProcessor.process_ja_text()"
        Input["足が長く見える"] --> Tokenize["tokenize()"]
        Tokenize --> T1["足 (アシ)"]
        Tokenize --> T2["が (ガ)"]
        Tokenize --> T3["長く (ナガク)"]
        T1 --> HasKanji{"Has Kanji?"}
        HasKanji -->|Yes| Replace{"Random Replace<br/>(g2p_ratio)"}
        Replace -->|Hit| Hira["あし"]
        Replace -->|Miss| Surface["足"]
    end
```

**Sources:** [indextts/utils/ja_g2p.py:5-103]()

## Specialized Handling and Protection

### Feature Preservation Patterns
The system uses regex patterns to "save" specific structures from being corrupted by normalizers.

| Pattern | Name | Regex | Example |
|---------|------|-------|---------|
| `TECH_TERM_PATTERN` | Technical Terms | `[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+` | `GPT-5-nano` [indextts/utils/front.py:93-99]() |
| `PINYIN_TONE_PATTERN` | Pinyin Tones | `(?<![a-z])(...)([1-5])` | `xuan4` [indextts/utils/front.py:81-86]() |
| `NAME_PATTERN` | Chinese Names | `[\u4e00-\u9fff]+(?:[-·—][\u4e00-\u9fff]+){1,2}` | `克里斯托弗·诺兰` [indextts/utils/front.py:87-91]() |

### Pinyin Handling
The `correct_pinyin()` method handles j/q/x + u/ü combinations (e.g., `ju4` → `JV4`) to match the system's internal vocabulary which uses `v` for these sounds.

**Sources:** [indextts/utils/front.py:140-183]()

## Internationalization (I18n)

The system uses a custom `I18nAuto` class to handle UI translations for the Gradio-based Web UI, loading JSON files from `tools/i18n/locale/`.

### Supported Locales
- **Arabic (ar_SA):** [tools/i18n/locale/ar_SA.json:1-112]()
- **Spanish (es_ES):** [tools/i18n/locale/es_ES.json:1-112]()
- **Japanese (ja_JP):** [tools/i18n/locale/ja_JP.json:1-112]()
- **English (en_US):** [tools/i18n/locale/en_US.json:1-112]()
- **Chinese (zh_CN):** Source language [tools/i18n/locale/zh_CN.json:1-47]()

### I18n Data Flow
```mermaid
graph TD
    UI["Web UI i18n('文本')"] --> I18nAuto["I18nAuto.__call__('文本')"]
    I18nAuto --> LocaleMap{"Check language_map"}
    LocaleMap -->|ar_SA| ResultAr["النص"]
    LocaleMap -->|es_ES| ResultEs["Texto"]
    LocaleMap -->|ja_JP| ResultJa["テキスト"]
    LocaleMap -->|en_US| ResultEn["Text"]
```

**Sources:** [tools/i18n/i18n.py:18-32](), [tools/i18n/locale/ar_SA.json:29](), [tools/i18n/locale/es_ES.json:29](), [tools/i18n/locale/ja_JP.json:29](), [tools/i18n/locale/en_US.json:29]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [indextts/accel/__init__.py](indextts/accel/__init__.py)
- [indextts/accel/accel_engine.py](indextts/accel/accel_engine.py)
- [indextts/accel/attention.py](indextts/accel/attention.py)
- [indextts/accel/gpt2_accel.py](indextts/accel/gpt2_accel.py)
- [indextts/accel/kv_manager.py](indextts/accel/kv_manager.py)
- [indextts/gpt/model.py](indextts/gpt/model.py)
- [indextts/utils/typical_sampling.py](indextts/utils/typical_sampling.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers performance optimization strategies and techniques available in IndexTTS, including hardware acceleration via DeepSpeed and CUDA kernels, advanced KV-cache management, `torch.compile` integration, and efficient memory handling. These optimizations are designed to improve both speed and throughput during text-to-speech generation.

## Overview of Optimization Techniques

IndexTTS implements a multi-layered optimization strategy targeting different stages of the TTS pipeline:

| Optimization | Target Component | Benefit |
|:---|:---|:---|
| **FP16 Inference** | GPT, S2Mel, Vocoder | Reduces VRAM usage and increases throughput on Tensor Cores. |
| **KV-Cache** | GPT (Autoregressive) | Avoids redundant computation of previous tokens during generation. |
| **DeepSpeed** | GPT Inference | Injects optimized kernels for transformer blocks. |
| **Accel Engine** | GPT (V2/V2.5) | Paged Attention and CUDA Graph capture for decode stages. |
| **torch.compile** | S2Mel (DiT) | Graph-level optimizations and kernel fusion via TorchInductor. |
| **Caching System** | Speaker/Emotion Features | Skips redundant feature extraction for repeated prompts. |

Sources: [indextts/infer.py:28-132](), [indextts/infer_v2.py:39-165]()

## Hardware Acceleration

### Device Selection and Precision

The system automatically detects hardware capabilities to enable the most efficient backend. On CUDA devices, FP16 is typically enabled by default to leverage hardware acceleration. This is managed during the instantiation of the inference classes.

```mermaid
graph TD
    Init["IndexTTS2.__init__"] --> Detect["Device Detection"]
    Detect -->|CUDA| CUDA_Set["device='cuda:0'<br/>use_fp16=True<br/>dtype=torch.float16"]
    Detect -->|MPS| MPS_Set["device='mps'<br/>use_fp16=False<br/>(FP16 overhead on MPS)"]
    Detect -->|CPU| CPU_Set["device='cpu'<br/>use_fp16=False"]
    
    CUDA_Set --> Kernels["Load BigVGAN CUDA Kernels"]
    Kernels --> DS["DeepSpeed init_inference"]
    DS --> Accel["AccelInferenceEngine (Optional)"]
```

**Hardware Initialization Logic**

Sources: [indextts/infer_v2.py:54-81](), [indextts/infer.py:40-64]()

### DeepSpeed and CUDA Kernels

For the GPT model, DeepSpeed can be used to wrap the `GPT2InferenceModel` [indextts/gpt/model.py:45-54](). The integration allows for high-performance transformer kernel injection.

The BigVGAN vocoder utilizes custom fused CUDA kernels for activation functions (e.g., `alias_free_activation`). These are preloaded during initialization to ensure zero-latency execution during the first forward pass [indextts/infer_v2.py:104-113]().

## GPT Acceleration Engine

IndexTTS introduces the `AccelInferenceEngine`, which provides high-performance inference for the autoregressive GPT model by replacing standard attention with optimized Flash Attention and custom memory management.

### KVCacheManager and Paged Attention

Instead of contiguous memory allocation, the `KVCacheManager` [indextts/accel/kv_manager.py:71-105]() manages memory in discrete blocks. The `kv_cache` is stored as a 6D tensor of shape `[2, layers, blocks, block_size, heads, head_dim]` [indextts/accel/kv_manager.py:95-104]().

- **Prefix Caching**: Identical prompt prefixes share physical cache blocks determined by `compute_block_hash` [indextts/accel/kv_manager.py:107-115]().
- **Dynamic Allocation**: Blocks are allocated/deallocated as needed via a `free_block_ids` queue [indextts/accel/kv_manager.py:90]().
- **Flash Attention**: Integrates `flash_attn_varlen_func` for prefill and `flash_attn_with_kvcache` for decode phases [indextts/accel/attention.py:129-153]().

### CUDA Graph Integration

The `AccelInferenceEngine` utilizes CUDA Graphs to eliminate CPU launch overhead during the "decode" (single token generation) phase [indextts/accel/accel_engine.py:44-61]().

```mermaid
sequenceDiagram
    participant App as AccelInferenceEngine
    participant KV as KVCacheManager
    participant GPU as CUDA Graph
    
    App->>KV: allocate(sequence)
    App->>App: _prepare_prefill()
    App->>GPU: Execute Prefill (FlashAttention)
    loop Generation
        App->>App: _prepare_decode()
        alt Graph Captured
            App->>GPU: Replay Graph
        else First Run
            App->>GPU: Capture Stream
        end
        App->>KV: append_to_seq()
    end
```

**GPT Acceleration Data Flow**

Sources: [indextts/accel/accel_engine.py:34-81](), [indextts/accel/kv_manager.py:130-166](), [indextts/accel/attention.py:122-154]()

## S2Mel and torch.compile

The S2Mel component, which uses a Diffusion Transformer (DiT) architecture, can be optimized using `torch.compile` to fuse kernels and reduce overhead.

### Graph Optimization

When `use_torch_compile=True` is passed to `IndexTTS2` [indextts/infer_v2.py:41](), the system enables compilation for the S2Mel model. This triggers the TorchInductor backend to:
1. Fuse element-wise operations in the DiT blocks.
2. Optimize the WaveNet-based final layers.
3. Reduce Python interpreter overhead during iterative sampling.

The `Sampler` in the acceleration engine also uses `@torch.compile` to optimize logit scaling and token selection [indextts/accel/accel_engine.py:20-31]().

Sources: [indextts/infer_v2.py:141-150](), [indextts/accel/accel_engine.py:20-31]()

## Caching System

To minimize redundant computation, IndexTTS caches heavy feature extraction results across synthesis calls.

### Speaker and Emotion Caching

In the `IndexTTS2` pipeline, features extracted from reference audio or text are stored in instance variables:
- `self.cache_audio_prompt`: Stores the path/ID of the last used speaker reference.
- `self.cache_cond_mel`: Stores the processed mel-spectrogram for the speaker prompt [indextts/infer.py:128-129]().
- **Emotion Vectors**: When using `emo_mode=2` (text-to-emotion), results are cached to avoid re-running the emotion LLM.

### Semantic Feature Caching

Semantic features from `w2v-bert-2.0` and the `semantic_codec` [indextts/infer_v2.py:115-128]() are expensive to compute. During batch processing or repeated generation with the same prompt, these tensors are reused directly to save significant processing time.

Sources: [indextts/infer_v2.py:115-128](), [indextts/infer.py:127-130]()

## Memory Management

### VRAM Recovery

IndexTTS actively manages GPU memory to prevent fragmentation and Out-Of-Memory (OOM) errors:
1. **Deparallelization**: The `deparallelize()` method [indextts/gpt/model.py:72-80]() moves models to CPU and calls `torch.cuda.empty_cache()` when the engine is shut down.
2. **KV-Cache Deallocation**: The `KVCacheManager.deallocate()` [indextts/accel/kv_manager.py:167-175]() function explicitly releases blocks back to the free pool.
3. **In-place Operations**: The sampling logic uses in-place operations like `probs.div_(q)` to reduce temporary memory allocations [indextts/accel/accel_engine.py:29]().

### Tensor Lifecycle

| Action | Impact | Implementation |
|:---|:---|:---|
| **Pin Memory** | Faster CPU-to-GPU transfer | `torch.tensor(..., pin_memory=True)` [indextts/accel/accel_engine.py:114]() |
| **Half Precision** | 50% reduction in model VRAM | `gpt.eval().half()` [indextts/infer_v2.py:90]() |
| **Triton Kernels** | Efficient KV storage | `store_kvcache_kernel` [indextts/accel/attention.py:57-87]() |

Sources: [indextts/accel/accel_engine.py:114-139](), [indextts/gpt/model.py:72-80](), [indextts/accel/kv_manager.py:167-175](), [indextts/accel/attention.py:57-87]()

---

# Page: CUDA Acceleration Engine

# CUDA Acceleration Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/accel/__init__.py](indextts/accel/__init__.py)
- [indextts/accel/accel_engine.py](indextts/accel/accel_engine.py)
- [indextts/accel/attention.py](indextts/accel/attention.py)
- [indextts/accel/gpt2_accel.py](indextts/accel/gpt2_accel.py)
- [indextts/accel/kv_manager.py](indextts/accel/kv_manager.py)

</details>



This document describes the `AccelInferenceEngine`, a high-performance inference system that accelerates GPT-based speech generation through CUDA graph optimization, paged attention, and batch processing. The engine provides significant speedups over standard PyTorch inference by minimizing kernel launch overhead and optimizing memory access patterns.

For general performance optimization strategies, see [Performance Optimization](#5.4). For GPT model architecture details, see [GPT-based Acoustic Model](#4.4).

## System Architecture

The `AccelInferenceEngine` integrates multiple optimization components to accelerate autoregressive generation:

**System Overview**

```mermaid
flowchart TB
    subgraph "AccelInferenceEngine"
        Engine["AccelInferenceEngine<br/>(accel_engine.py:34)"]
        Model["GPT Transformer Model"]
        LMHead["Language Model Head"]
        
        Engine --> KVMgr["KVCacheManager<br/>(kv_manager.py:71)"]
        Engine --> Sampler["Sampler<br/>(accel_engine.py:16)"]
        Engine --> GraphCache["CUDA Graph Cache<br/>(self.graphs)"]
    end
    
    subgraph "KVCacheManager Components"
        KVMgr --> BlockAlloc["Block Allocator"]
        KVMgr --> PagedAttn["Paged Attention"]
        KVMgr --> KVCache["KV Cache Tensors<br/>(2, layers, blocks, size, heads, dim)"]
    end
    
    subgraph "Inference Phases"
        Prefill["Prefill Phase<br/>_prepare_prefill()"]
        Decode["Decode Phase<br/>_prepare_decode()"]
        GraphDecode["Graph-accelerated Decode<br/>_run_decode_with_graph()"]
    end
    
    Engine --> Prefill
    Prefill --> Decode
    Decode --> GraphDecode
    
    GraphCache --> GraphDecode
    KVMgr --> Prefill
    KVMgr --> Decode
    Model --> Prefill
    Model --> GraphDecode
    Sampler --> TokenGen["Token Generation"]
```

Sources: [indextts/accel/accel_engine.py:34-82](), [indextts/accel/kv_manager.py:71-104]()

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `AccelInferenceEngine` | Main inference orchestrator | [indextts/accel/accel_engine.py:34]() |
| `KVCacheManager` | Paged attention memory management | [indextts/accel/kv_manager.py:71]() |
| `Sampler` | Compiled token sampling with `torch.compile` | [indextts/accel/accel_engine.py:16-31]() |
| `ForwardContext` | Attention kernel configuration | [indextts/accel/attention.py:11-20]() |
| `Attention` | FlashAttention wrapper for paged KV cache | [indextts/accel/attention.py:107-154]() |

Sources: [indextts/accel/accel_engine.py:34-82](), [indextts/accel/attention.py:11-154]()

### Initialization

The engine is initialized with model references and KV cache configuration:

```mermaid
flowchart LR
    Init["AccelInferenceEngine.__init__()"] --> Params["model, lm_head<br/>num_layers, num_heads, head_dim<br/>block_size, num_blocks"]
    
    Params --> CreateKVMgr["KVCacheManager<br/>(num_layers, num_heads, head_dim,<br/>block_size, num_blocks, dtype=fp16)"]
    
    CreateKVMgr --> WireCache["wire_kv_cache_to_model(model)"]
    
    WireCache --> CreateSampler["Sampler()<br/>(torch.compile)"]
    
    CreateSampler --> GraphInit["CUDA Graph Setup<br/>graphs={}, graph_vars=None,<br/>graph_captured=False"]
```

Sources: [indextts/accel/accel_engine.py:35-81]()

The `block_size` (typically 256) determines granularity of memory allocation, while `num_blocks` (typically 128) sets the total KV cache capacity [indextts/accel/accel_engine.py:42-43](). The KV cache is forced to FP16 for FlashAttention compatibility [indextts/accel/accel_engine.py:73](). The `wire_kv_cache_to_model` function iterates through model modules to attach physical cache tensors to `k_cache` and `v_cache` attributes [indextts/accel/kv_manager.py:203-210]().

## KVCacheManager: Paged Attention System

The `KVCacheManager` implements paged attention, a memory-efficient technique that allocates KV cache in fixed-size blocks instead of contiguous buffers.

**Paged Attention Architecture**

```mermaid
flowchart TB
    subgraph "Memory Pool"
        BlockPool["Physical Blocks<br/>[2, layers, blocks, size, heads, dim]"]
        FreeList["Free Block List (deque)"]
    end
    
    subgraph "Sequence Tracking"
        Seq1["Seq(token_ids=[101, 523, ...])<br/>block_table=[0, 5, 12]"]
        Seq2["Seq(token_ids=[201, 789, ...])<br/>block_table=[3, 8]"]
    end
    
    Seq1 --> BlockTable1["Block Table: [0, 5, 12]"]
    Seq2 --> BlockTable2["Block Table: [3, 8]"]
    
    BlockTable1 --> Block0["Block 0: tokens 0-255"]
    BlockTable1 --> Block5["Block 5: tokens 256-511"]
    BlockTable1 --> Block12["Block 12: tokens 512+"]
    
    BlockTable2 --> Block3["Block 3: tokens 0-255"]
    BlockTable2 --> Block8["Block 8: tokens 256-511"]
    
    Block0 --> BlockPool
    Block5 --> BlockPool
    Block12 --> BlockPool
    Block3 --> BlockPool
    Block8 --> BlockPool
    
    FreeList --> UnusedBlocks["Unused Blocks: 1,2,4,6,7,9,10,11..."]
```

Sources: [indextts/accel/kv_manager.py:10-104]()

### Block Allocation Strategy

The `Seq` class tracks token IDs and their associated physical block IDs in `block_table` [indextts/accel/kv_manager.py:31-40]().

**Sequence Block Management**

```mermaid
flowchart LR
    NewSeq["New Sequence<br/>allocate(seq)"] --> CalcBlocks["Calculate Required Blocks<br/>(seq_len + block_size - 1) // block_size"]
    
    CalcBlocks --> AllocLoop["Allocate Blocks<br/>from Free List"]
    
    AllocLoop --> BlockTable["seq.block_table = [b0, b1, ..., bn]"]
    
    AppendToken["append_token(token_id)"] --> CheckCapacity{"Current block<br/>full?"}
    
    CheckCapacity -->|No| IncrementOffset["last_block_num_tokens++"]
    CheckCapacity -->|Yes| AllocNewBlock["Allocate new block<br/>append to block_table"]
    
    AllocNewBlock --> IncrementOffset
    
    RemoveSeq["remove_seq(seq)"] --> FreeBlocks["Return blocks to<br/>free list"]
```

Sources: [indextts/accel/kv_manager.py:130-176]()

### Slot Mapping

The slot mapping translates sequence token positions to physical memory locations during inference:

| Concept | Formula | Purpose |
|---------|---------|---------|
| Block Index | `token_idx // block_size` | Which block contains this token [indextts/accel/accel_engine.py:108]() |
| Block Offset | `token_idx % block_size` | Position within the block [indextts/accel/accel_engine.py:109]() |
| Slot Index | `block_id * block_size + block_offset` | Physical memory location [indextts/accel/accel_engine.py:111]() |

Sources: [indextts/accel/accel_engine.py:107-112]()

## CUDA Graph Optimization

CUDA graphs capture the entire execution graph of a model forward pass, eliminating kernel launch overhead and enabling aggressive kernel fusion optimizations.

**CUDA Graph Capture Workflow**

```mermaid
sequenceDiagram
    participant Engine as "AccelInferenceEngine"
    participant Capture as "_capture_cuda_graphs()"
    participant Model as "GPT Model"
    participant Graph as "CUDA Graph"
    
    Engine->>Capture: First generation call
    Capture->>Capture: Allocate static buffers<br/>(input_ids, positions, slot_mapping, etc.)
    
    loop For each batch size [1, 2, 4, 8]
        Capture->>Capture: Set up ForwardContext<br/>(slot_mapping, context_lens, block_tables)
        Capture->>Model: Warmup forward pass
        Capture->>Graph: torch.cuda.graph(graph, pool)
        Graph->>Model: Record forward pass
        Graph-->>Capture: Captured graph
        Capture->>Capture: Store in self.graphs[bs]
    end
    
    Capture-->>Engine: Graph capture complete
```

Sources: [indextts/accel/accel_engine.py:221-310]()

### Static Buffer Allocation

CUDA graphs require static memory buffers that persist across invocations. These are stored in `self.graph_vars` [indextts/accel/accel_engine.py:301-309]().

| Buffer Name | Shape | Purpose |
|-----------|-------|---------|
| `input_ids` | `[max_bs]` | Input token IDs for current step [indextts/accel/accel_engine.py:241]() |
| `positions` | `[max_bs]` | Sequence positions for embeddings [indextts/accel/accel_engine.py:243]() |
| `slot_mapping` | `[max_bs]` | Physical KV cache slot indices [indextts/accel/accel_engine.py:245]() |
| `context_lens` | `[max_bs]` | Current length of each sequence [indextts/accel/accel_engine.py:247]() |
| `block_tables` | `[max_bs, max_num_blocks]` | Pointers to KV blocks [indextts/accel/accel_engine.py:252]() |

Sources: [indextts/accel/accel_engine.py:241-260]()

### Graph Replay

During the decode phase, the engine selects the smallest captured graph that can accommodate the current batch size [indextts/accel/accel_engine.py:340-344]().

**Decode Phase with Graph Acceleration**

```mermaid
flowchart TD
    DecodePhase["_run_decode_with_graph()"] --> CheckGraph{"CUDA graphs<br/>available?"}
    
    CheckGraph -->|No| StandardFwd["Standard model.forward()"]
    CheckGraph -->|Yes| SelectGraph["Select graph for batch size<br/>next(x for x in [1,2,4,8] if x >= bs)"]
    
    SelectGraph --> FoundGraph{"Graph<br/>found?"}
    
    FoundGraph -->|No| StandardFwd
    FoundGraph -->|Yes| CopyInputs["Copy inputs to graph buffers<br/>graph_vars['input_ids'][:bs] = input_ids"]
    
    CopyInputs --> CopyContext["Copy context data<br/>slot_mapping, context_lens, block_tables"]
    
    CopyContext --> Replay["graph.replay()"]
    
    Replay --> ExtractOutput["Extract outputs<br/>graph_vars['outputs'][:bs]"]
    
    StandardFwd --> Return["Return hidden states"]
    ExtractOutput --> Return
```

Sources: [indextts/accel/accel_engine.py:312-376]()

## Inference Pipeline

The engine implements a two-phase inference strategy: **Prefill** (processing the prompt) and **Decode** (generating tokens one by one).

### Prefill Phase

The prefill phase processes the entire prompt in a single forward pass using `flash_attn_varlen_func` [indextts/accel/attention.py:132-143]().

**Prefill Preparation**

```mermaid
flowchart LR
    PrepPrefill["_prepare_prefill(requests)"] --> IterSeqs["Iterate sequences"]
    
    IterSeqs --> CollectTokens["Collect uncached tokens<br/>req[req.num_cached_tokens:]"]
    
    CollectTokens --> BuildCuSeqlens["Build cumulative sequence lengths<br/>cu_seqlens_q, cu_seqlens_k"]
    
    BuildCuSeqlens --> ComputeSlots["Compute slot_mapping<br/>slot = block_id * block_size + offset"]
    
    ComputeSlots --> SetContext["set_forward_context(is_prefill=True,<br/>slot_mapping, block_tables)"]
    
    SetContext --> ReturnData["Return input_ids, positions"]
```

Sources: [indextts/accel/accel_engine.py:83-152]()

### Decode Phase

The decode phase generates one token at a time. It uses a custom `Sampler` module optimized with `torch.compile` to handle temperatures and greedy vs. probabilistic sampling [indextts/accel/accel_engine.py:16-31]().

**TTS-Specific Embedding Flow**
In TTS mode, positions are adjusted to account for the prompt length [indextts/accel/accel_engine.py:167-169](). This is critical for the transformer to maintain correct relative positions for combined mel and text embeddings.

```mermaid
flowchart TB
    PrepDecode["_prepare_decode()"] --> TTSCheck{"_tts_mode?"}
    TTSCheck -->|Yes| AdjustPos["pos = pos - (prompt_len - 1)"]
    TTSCheck -->|No| StdPos["pos = len(req) - 1"]
    
    AdjustPos --> SetCtx["set_forward_context(is_prefill=False)"]
    StdPos --> SetCtx
    
    SetCtx --> RunGraph["_run_decode_with_graph()"]
    RunGraph --> Logits["lm_head(hidden_states)"]
    Logits --> Sample["Sampler.forward()"]
```

Sources: [indextts/accel/accel_engine.py:154-212]()

## Attention Kernel Integration

The engine uses a custom `Attention` module that interacts with the `ForwardContext` to manage KV cache storage and retrieval via Triton and FlashAttention [indextts/accel/attention.py:107-154]().

**Attention Data Flow**

```mermaid
flowchart LR
    subgraph "Attention.forward()"
        Input["q, k, v"] --> GetCtx["get_forward_context()"]
        GetCtx --> StoreKV["store_kvcache()<br/>(Triton Kernel)"]
        
        StoreKV --> ModeCheck{"is_prefill?"}
        
        ModeCheck -->|Yes| Varlen["flash_attn_varlen_func()"]
        ModeCheck -->|No| KVCache["flash_attn_with_kvcache()"]
        
        Varlen --> Output["o"]
        KVCache --> Output
    end
```

Sources: [indextts/accel/attention.py:57-154]()

The `store_kvcache_kernel` is a JIT-compiled Triton kernel that writes the computed key/value tensors into the physical `k_cache` and `v_cache` at locations specified by the `slot_mapping` [indextts/accel/attention.py:57-88]().

### GPT2 Acceleration Wrappers

To enable these optimizations on standard GPT2 architectures, the codebase provides `GPT2AccelModel` and `GPT2AccelAttention` which replace standard self-attention with the optimized `Attention` class [indextts/accel/gpt2_accel.py:9-133](). These wrappers handle the necessary tensor flattening and FP16 conversions required by the underlying FlashAttention kernels [indextts/accel/gpt2_accel.py:73-88]().

Sources: [indextts/accel/gpt2_accel.py:9-182]()

---

# Page: TensorRT Backend

# TensorRT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/index2.5_video_cover.png](assets/index2.5_video_cover.png)
- [assets/indextts_icon.png](assets/indextts_icon.png)
- [backends/__init__.py](backends/__init__.py)
- [backends/trt/.gitignore](backends/trt/.gitignore)
- [backends/trt/README.md](backends/trt/README.md)
- [backends/trt/__init__.py](backends/trt/__init__.py)
- [backends/trt/infer.py](backends/trt/infer.py)
- [backends/trt/pipeline/pipeline.py](backends/trt/pipeline/pipeline.py)
- [backends/trt/pipeline/streaming.py](backends/trt/pipeline/streaming.py)
- [backends/trt/run.sh](backends/trt/run.sh)
- [backends/trt/serving/triton_client.py](backends/trt/serving/triton_client.py)
- [backends/trt/serving/triton_server.py](backends/trt/serving/triton_server.py)
- [backends/trt/trtllm/build_gpt_engine.py](backends/trt/trtllm/build_gpt_engine.py)

</details>



The TensorRT backend provides a high-performance, GPU-accelerated implementation of IndexTTS-2 (known as **Faster IndexTTS-2**). It leverages NVIDIA TensorRT and TensorRT-LLM to optimize the entire inference pipeline, offering significant improvements in Real-Time Factor (RTF) and support for production-grade serving via Triton Inference Server [backends/trt/README.md:1-22]().

## Architecture Overview

The TensorRT backend replaces the standard PyTorch components with optimized engine counterparts. The architecture is divided into two main execution environments: **TensorRT-LLM** for the autoregressive GPT model and **Generic TensorRT** for the remaining components [backends/trt/pipeline/pipeline.py:140-155]().

### Pipeline Components
The `FasterIndexTTS2` pipeline orchestrates ten distinct engines to complete the text-to-speech synthesis:

| Engine / Component | Role | Code Entity |
| :--- | :--- | :--- |
| **GPT Engine** | Autoregressive mel-code generation | `GPTTRTEngine` |
| **Speech Semantic Encoder** | W2V-BERT feature extraction | `GenericTRTEngine` |
| **Semantic Codec** | Mel-code to semantic feature conversion | `GenericTRTEngine` |
| **Speaker Perceiver** | Speaker identity conditioning | `GenericTRTEngine` |
| **Emotion Perceiver** | Emotion identity conditioning | `GenericTRTEngine` |
| **Latent Projector** | Feature space alignment | `GenericTRTEngine` |
| **Length Regulator** | Duration control and expansion | `GenericTRTEngine` |
| **CAMPPlus** | Speaker style embedding extraction | `GenericTRTEngine` |
| **DiT (Diffusion Transformer)** | Mel-spectrogram estimation | `GenericTRTEngine` |
| **BigVGAN** | Mel-spectrogram to waveform vocoding | `GenericTRTEngine` |

**Sources:** [backends/trt/pipeline/pipeline.py:94-155](), [backends/trt/README.md:57-58]()

### Data Flow Diagram: Natural Language to Code Entities
This diagram illustrates how a synthesis request flows through the `FasterIndexTTS2` class and its underlying engine abstractions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Input Text & Speaker Audio"]
    end

    subgraph "Code Entity Space (pipeline.py)"
        Pipeline["FasterIndexTTS2.generate()"]
        Tokenizer["TextTokenizer"]
        GPT["GPTTRTEngine (rank0.engine)"]
        DiT["GenericTRTEngine (dit.engine)"]
        Vocoder["GenericTRTEngine (bigvgan.engine)"]
    end

    InputText --> Pipeline
    Pipeline --> Tokenizer
    Tokenizer --> GPT
    GPT --> DiT
    DiT --> Vocoder
    Vocoder --> OutputAudio["Synthesized WAV"]
```
**Sources:** [backends/trt/pipeline/pipeline.py:94-173](), [backends/trt/infer.py:105-121]()

## Prerequisites and Setup

The TensorRT backend requires a specific environment due to `tensorrt-llm` dependency pins [backends/trt/README.md:45-46]().

*   **GPU:** NVIDIA A100, RTX A6000, or RTX 4090 (24GB+ VRAM recommended) [backends/trt/README.md:28-28]().
*   **System Dependencies:** **OpenMPI 4.x** is mandatory. On Ubuntu/Debian, install `libopenmpi3` and `openmpi-bin`. Intel MPI is not supported [backends/trt/README.md:31-35]().
*   **Python Environment:** A separate virtual environment is used to avoid conflicts with the main IndexTTS root environment [backends/trt/README.md:45-46]().

### Isolated Installation
```bash
# Create and sync the separate venv
uv sync --directory backends/trt

# Verify environment readiness
bash backends/trt/run.sh check
```
**Sources:** [backends/trt/README.md:113-125](), [backends/trt/run.sh:40-63]()

## Build and Export Pipeline

Before inference, the standard PyTorch checkpoints must be exported to ONNX and then compiled into TensorRT engines. This is a one-time process managed by `run.sh build` [backends/trt/run.sh:152-156]().

1.  **ONNX Export:** `export_models.sh` converts the perceivers, DiT, and BigVGAN to ONNX format.
2.  **GPT Conversion:** `convert_checkpoint.sh` transforms the GPT `.pth` weights into a format compatible with TensorRT-LLM.
3.  **Engine Building:** `build_engines.sh` compiles the ONNX files and GPT checkpoints into `.engine` files for a specific `PRECISION` (default `fp16`) and `MAX_BATCH_SIZE` [backends/trt/run.sh:28-29]().

**Sources:** [backends/trt/run.sh:9-11](), [backends/trt/README.md:127-128]()

## Inference and Serving

### Python API (FasterIndexTTS2)
The `FasterIndexTTS2` class provides a high-level API for inference. It supports both standard generation and streaming [backends/trt/pipeline/pipeline.py:94-136]().

```python
from backends.trt.pipeline import FasterIndexTTS2

pipeline = FasterIndexTTS2(
    config_path="checkpoints/config.yaml",
    model_dir="checkpoints",
    gpt_engine_dir="backends/trt/tllm_engines_fp16",
    # ... engine paths ...
)

# Preload speaker once for multiple inferences
spk = pipeline.preload_speaker("examples/voice_01.wav")

# Synchronous inference
audio = pipeline.generate(text="Hello world", speaker=spk)
```
**Sources:** [backends/trt/infer.py:105-128](), [backends/trt/pipeline/pipeline.py:94-155]()

### Triton Serving
The backend includes a **PyTriton**-based server (`triton_server.py`) that supports dynamic batching and streaming via decoupled responses [backends/trt/serving/triton_server.py:1-8]().

*   **Non-streaming:** Registers the `indextts2` model for standard request-response cycles [backends/trt/serving/triton_server.py:4-4]().
*   **Streaming:** Registers the `indextts2_stream` model, yielding chunked audio with low Time-to-First-Audio (TTFA) [backends/trt/serving/triton_server.py:5-5]().
*   **Speaker Cache:** A thread-safe LRU cache stores pre-computed speaker conditions to avoid redundant processing of the same reference audio [backends/trt/serving/triton_server.py:44-51]().

**Sources:** [backends/trt/serving/triton_server.py:96-120](), [backends/trt/serving/triton_client.py:65-94]()

### Streaming Implementation
Streaming is handled by the `StreamingDecoder` class, which manages chunked generation from the GPT engine and cross-fades overlapping audio segments to prevent clicking artifacts [backends/trt/pipeline/streaming.py:43-69]().

```mermaid
graph LR
    subgraph "Streaming Pipeline (streaming.py)"
        GPTChunk["GPTTRTEngine.generate_chunks()"]
        AudioFn["codes_to_audio_fn"]
        Crossfade["_crossfade()"]
        Output["yield AudioChunk"]
    end

    GPTChunk --> AudioFn
    AudioFn --> Crossfade
    Crossfade --> Output
```
**Sources:** [backends/trt/pipeline/streaming.py:70-125](), [backends/trt/pipeline/pipeline.py:24-26]()

## Performance Benchmarks (RTF)

Measured on NVIDIA RTX 4090 (fp16 precision). RTF (Real-Time Factor) represents wall time divided by generated audio duration (lower is better) [backends/trt/README.md:63-67]().

| Text Length | IndexTTS 2.0 (PyTorch) | Faster IndexTTS-2 (TensorRT) |
| :--- | :--- | :--- |
| 7 chars | 0.3817 | **0.1515** |
| 16 chars | 0.3301 | **0.1397** |
| 80 chars | 0.3212 | **0.1333** |
| **Overall** | **0.3263** | **0.1365** |

The TensorRT backend achieves approximately **2.39x acceleration** compared to the standard PyTorch implementation on the same weights [backends/trt/README.md:71-77]().

**Sources:** [backends/trt/README.md:63-80]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli_v2_usage.md](docs/cli_v2_usage.md)
- [examples/batch/auto-output.jsonl](examples/batch/auto-output.jsonl)
- [examples/batch/batch-concat.jsonl](examples/batch/batch-concat.jsonl)
- [examples/batch/concat-audio.jsonl](examples/batch/concat-audio.jsonl)
- [examples/batch/demo.jsonl](examples/batch/demo.jsonl)
- [examples/batch/texts/second.txt](examples/batch/texts/second.txt)
- [examples/cases.jsonl](examples/cases.jsonl)
- [indextts/utils/presets.py](indextts/utils/presets.py)
- [tests/cases.jsonl](tests/cases.jsonl)
- [tests/regression_test.py](tests/regression_test.py)
- [tools/i18n/locale/en_US.json](tools/i18n/locale/en_US.json)
- [tools/i18n/locale/zh_CN.json](tools/i18n/locale/zh_CN.json)

</details>



This page provides practical examples demonstrating how to use IndexTTS2 effectively. It covers the structure of example manifests, batch processing configurations, common usage patterns, and troubleshooting guidance.

For detailed API documentation, see **3.3 Python API Reference**. For advanced emotion control techniques, see **5.1 Emotion Control Methods**.

---

## Example Cases Overview

IndexTTS2 includes a curated collection of example cases in `examples/cases.jsonl`. These examples demonstrate the four emotion control modes and serve as templates for creating custom synthesis scenarios.

### Cases File Structure

The `cases.jsonl` file contains one JSON object per line. These are used by the Web UI to load presets and by developers for regression testing.

**Key Fields in `cases.jsonl`:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `prompt_audio` | string | Yes | Path to speaker reference audio (relative to `examples/`) |
| `text` | string | Yes | Text to synthesize |
| `emo_mode` | integer | Yes | Emotion control mode (0-3) |
| `lang` | string | Optional | Language code (ZH, EN, JA, ES, AR) |
| `emo_audio` | string | Conditional | Path to emotion reference audio (required for mode 1) |
| `emo_weight` | float | Optional | Emotion influence weight (0.0-1.0) |
| `emo_text` | string | Conditional | Emotion description text (for mode 3) |
| `emo_vec_1` to `emo_vec_8` | float | Conditional | Individual 8D emotion vector values (for mode 2) |

Sources: [examples/cases.jsonl:1-14](), [tools/i18n/locale/en_US.json:111]()

---

## Emotion Control Mode Examples

### Mode 0: Emotion from Speaker Audio
The simplest mode where emotion is derived directly from the speaker reference audio.

**System Flow (Mode 0)**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Translate for me...'"]
        VoiceFile["'voice_01.wav'"]
    end

    subgraph "Code Entity Space"
        CLIV2["indextts/cli_v2.py:main()"]
        InferV2["indextts/infer_v2.py:IndexTTS2.infer()"]
        GPT["indextts/gpt/model_v2.py:UnifiedVoice"]
        
        UserText --> CLIV2
        VoiceFile --> CLIV2
        CLIV2 -->|"spk_audio_prompt"| InferV2
        InferV2 -->|"emo_mode=0"| GPT
    end
    
    Output["hello.wav"]
    GPT --> Output
```

**CLI Example:**
```bash
indextts2 synth --text "Hello world" --voice examples/voice_01.wav --output out.wav
```
Sources: [docs/cli_v2_usage.md:239-240](), [examples/cases.jsonl:3]()

### Mode 1: Emotion from Reference Audio
Provides an additional audio file to control the emotional expression while maintaining the speaker's voice characteristics.

**JSONL Entry:**
```json
{"prompt_audio": "voice_07.wav", "emo_mode": 1, "lang": "ZH", "text": "你看看你，对我还有没有一点父子之间的信任了。", "emo_audio": "emo_hate.wav", "emo_weight": 0.65}
```
Sources: [examples/cases.jsonl:10]()

### Mode 2: Emotion from Vector Control
Provides fine-grained control through an 8-dimensional emotion vector. The sum of vectors should not exceed **1.5**.

**8D Emotion Vector Mapping:**
1. Happy (`emo_vec_1`) | 2. Angry (`emo_vec_2`) | 3. Sad (`emo_vec_3`) | 4. Afraid (`emo_vec_4`) | 5. Disgusted (`emo_vec_5`) | 6. Melancholic (`emo_vec_6`) | 7. Surprised (`emo_vec_7`) | 8. Calm (`emo_vec_8`)

**CLI Example:**
```bash
indextts2 synth --text "Vector test" --voice voice.wav --emotion-vector 0,0,0.8,0,0,0,0,0 --output out.wav
```
Sources: [tools/i18n/locale/en_US.json:11-22](), [docs/cli_v2_usage.md:302-306]()

---

## Batch Processing Manifests

IndexTTS2 supports batch processing via JSON Lines (`.jsonl`) manifests. This is handled by the `batch` and `concat` subcommands.

### Batch Synthesis (`indextts2 batch`)
Used to generate multiple independent audio files or a single concatenated file from a list of prompts.

**Manifest Example (`examples/batch/demo.jsonl`):**
```json
{"text": "First segment.", "output": "out/001.wav"}
{"text_file": "texts/second.txt", "emotion_audio": "../emo_sad.wav", "output": "out/002.wav"}
{"text": "Third segment.", "emotion_vector": [0, 0, 0.6, 0, 0, 0, 0, 0], "output": "out/003.wav"}
```
Sources: [examples/batch/demo.jsonl:1-5](), [docs/cli_v2_usage.md:14]()

### Audio Concatenation (`indextts2 concat`)
Used to join existing WAV files with specific silence intervals.

**Manifest Example (`examples/batch/concat-audio.jsonl`):**
```json
{"audio": "../emo_hate.wav", "silence_after_ms": 300}
{"audio": "../emo_sad.wav", "silence_after_ms": 500}
```
Sources: [examples/batch/concat-audio.jsonl:1-3]()

---

## Preset Management

The Web UI uses a preset system to save and reload complex configurations. Presets are stored in `outputs/presets/<name>/` and include a `preset.json` file along with local copies of reference audio.

**Preset Logic Flow**
```mermaid
graph TD
    subgraph "UI Interaction"
        SaveBtn["Save Preset Button"]
        LoadBtn["Load Preset Button"]
    end

    subgraph "Code Entity Space"
        Utils["indextts/utils/presets.py"]
        SaveFunc["save_preset()"]
        LoadFunc["load_preset()"]
        Storage["outputs/presets/NAME/preset.json"]
    end

    SaveBtn --> SaveFunc
    SaveFunc --> Storage
    LoadBtn --> LoadFunc
    Storage --> LoadFunc
    LoadFunc -->|"Dict Config"| Utils
```

Sources: [indextts/utils/presets.py:4-18](), [tools/i18n/locale/en_US.json:69-82]()

---

## Parameter Recommendations

| Parameter | Recommended Range | Purpose |
|-----------|-------------------|---------|
| `max_text_tokens_per_segment` | 80 - 200 | Balancing VRAM usage and speech coherence. |
| `duration_factor` | 0.5 - 2.0 | Controls speech speed (1.0 is normal). |
| `emo_weight` | 0.6 - 0.8 | Optimal balance between speaker identity and emotion. |
| `emotion_vector_sum` | <= 1.5 | Stability limit for the acoustic model. |

Sources: [tools/i18n/locale/en_US.json:22-36](), [examples/cases.jsonl:5-13]()

---

## Troubleshooting Tips

1.  **Missing Model Files**: Run `indextts2 check` to verify that all required files (e.g., `gpt.pth`, `s2mel.pth`, `bpe.model`) are in the model directory.
    *   Sources: [docs/cli_v2_usage.md:120-136](), [docs/cli_v2_usage.md:204]()
2.  **Output Overwrite**: The CLI defaults to safety. Use `--force` to overwrite existing files.
    *   Sources: [docs/cli_v2_usage.md:270-274]()
3.  **Invalid Emotion Vector**: If audio sounds distorted, check if the sum of your emotion vector exceeds 1.5.
    *   Sources: [tools/i18n/locale/en_US.json:22]()
4.  **Path Issues**: When using batch JSONL, paths for `prompt_audio` or `emo_audio` are relative to the directory containing the JSONL file unless they are absolute.
    *   Sources: [indextts/utils/presets.py:137-140]()

---

# Page: Development and Reference

# Development and Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [indextts/cli.py](indextts/cli.py)
- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_v1.py](tests/test_v1.py)
- [tests/test_v2.py](tests/test_v2.py)

</details>



This page provides high-level technical information for developers contributing to or extending IndexTTS. It covers the repository layout, testing infrastructure, model download logic, and the configuration schema used to initialize the system components.

For detailed guides on specific development topics, refer to the following child pages:
- **[Project Structure](#7.1)**: A breakdown of the repository layout, including source code, assets, and build artifacts.
- **[Testing Infrastructure](#7.2)**: Documentation for the test suite, including unit tests, CLI tests, and regression tests.
- **[Example Cases Format](#7.3)**: Documentation for the `cases.jsonl` format used for batch inference and emotion mode testing.
- **[Configuration Schema Reference](#7.4)**: A complete reference for the `config.yaml` parameters governing GPT, S2Mel, and Vocoder modules.

## Technical Overview

IndexTTS is a modular system built on PyTorch, utilizing a `uv`-managed environment for dependency isolation. The codebase supports multiple generations of inference engines (v1.5, v2, and v2.5) sharing a common utility backbone.

### System Entry Points and Infrastructure

The project defines its execution logic and dependencies in `pyproject.toml`. It handles platform-specific requirements and provides multiple CLI entrypoints for different versions of the system.

| Component | Code Entity / Reference | Purpose |
|:---|:---|:---|
| **CLI Entrypoint (v1)** | `indextts.cli:main` | Legacy command-line interface [indextts/cli.py:99-132]() |
| **Model Downloader** | `indextts.utils.model_download` | Environment-aware model fetching [indextts/utils/model_download.py:1-7]() |
| **Checkpoint Loader** | `indextts.utils.checkpoint:load_checkpoint` | Safe loading of model weights and metadata [indextts/utils/checkpoint.py:22-35]() |
| **Network Detection** | `indextts.utils.network_detection:need_proxy` | Detects CN network for mirror fallbacks [indextts/utils/model_download.py:23]() |

Sources: [indextts/cli.py:99-132](), [indextts/utils/model_download.py:1-86](), [indextts/utils/checkpoint.py:22-36]()

## Project Structure

The repository separates core logic (`indextts/`) from runtime artifacts and validation tools. 

### Repository Layout Diagram

```mermaid
graph TD
    Root["/ (Repository Root)"]
    Src["/indextts/ (Source Code)"]
    Ckpt["/checkpoints/ (Models & Config)"]
    Tests["/tests/ (Validation)"]
    Examples["/examples/ (Data Format)"]
    Workflows["/.github/workflows/ (CI/CD)"]

    Root --> Src
    Root --> Ckpt
    Root --> Tests
    Root --> Examples
    Root --> Workflows

    Src --> Utils["/utils/ (Shared Logic)"]
    Ckpt --> Config["config.yaml"]
    
    Tests --> V1Test["test_v1.py"]
    Tests --> V2Test["test_v2.py"]
    Tests --> Conf["conftest.py"]

    style Ckpt stroke-dasharray: 5 5
```

The system uses a dynamic download mechanism. If `config.yaml` is missing, `ensure_config_available` fetches it from the official repository [indextts/utils/model_download.py:89-104](). Large weights are ignored by git but managed via `ensure_models_available` [indextts/utils/model_download.py:154-169]().

Sources: [indextts/utils/model_download.py:89-169](), [indextts/cli.py:8-13](), [tests/conftest.py:1-16]()

## Development and Testing

The testing infrastructure supports both lightweight CI checks and full GPU-based regression tests. It uses `pytest` with markers to separate environment-dependent tests.

### Code-to-System Mapping (Testing & Downloads)

This diagram associates the testing logic with the network and model management entities in the codebase.

```mermaid
flowchart LR
    subgraph "Testing Suite"
        T2["tests/test_v2.py"]
        T1["tests/test_v1.py"]
        CT["tests/conftest.py"]
    end

    subgraph "Download Logic"
        MD["indextts.utils.model_download"]
        ED["indextts.utils.examples_downloader"]
        ND["indextts.utils.network_detection"]
    end

    subgraph "External Resources"
        HF["HuggingFace Hub"]
        MS["ModelScope / HF-Mirror"]
    end

    T2 -- "verifies" --> MD
    T1 -- "requires" --> ED
    CT -- "overrides" --> ND
    MD -- "switches via" --> ND
    ND -- "queries" --> HF
    ND -- "falls back to" --> MS
```

Tests in `tests/test_v2.py` validate that auxiliary models (e.g., `w2v-bert-2.0`, `campplus`) are reachable and that the cache compatibility logic prevents redundant downloads [tests/test_v2.py:65-141]().

Sources: [tests/test_v2.py:1-178](), [tests/test_v1.py:1-30](), [indextts/utils/examples_downloader.py:1-40]()

## Configuration Reference

The system behavior is governed by a hierarchical configuration schema, typically found in `checkpoints/config.yaml`.

### Configuration Hierarchy

| Section | Key Parameters | Purpose |
|:---|:---|:---|
| `gpt` | `layers`, `heads`, `model_dim` | Defines the AR Transformer architecture. |
| `semantic_codec` | `codebook_size`, `vocab_size` | Maps audio to discrete semantic tokens. |
| `s2mel` | `dit_type`, `depth`, `wavenet` | Configures the Diffusion Transformer and WaveNet decoder. |
| `vocoder` | `model_id` | Specifies the BigVGAN or Vocos model repo [indextts/utils/model_download.py:33](). |

The `load_checkpoint` utility ensures that when a model is loaded, any associated `.yaml` metadata is also parsed to maintain consistency between weights and hyperparameters [indextts/utils/checkpoint.py:30-35]().

For a complete breakdown of every field, see **[Configuration Schema Reference](#7.4)**.

Sources: [indextts/utils/checkpoint.py:22-35](), [indextts/cli.py:50-66]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [indextts/BigVGAN/alias_free_activation/__init__.py](indextts/BigVGAN/alias_free_activation/__init__.py)
- [indextts/BigVGAN/alias_free_activation/cuda/load.py](indextts/BigVGAN/alias_free_activation/cuda/load.py)
- [indextts/gpt/model.py](indextts/gpt/model.py)
- [indextts/utils/typical_sampling.py](indextts/utils/typical_sampling.py)

</details>



This document describes the physical organization of the IndexTTS repository, including directory layout, source code structure, configuration files, build artifacts, and CI/CD workflows.

## Overview

The IndexTTS repository follows a standard Python package structure with a single main package (`indextts`), specialized acceleration backends in `backends/`, and configuration assets in `checkpoints/` [pyproject.toml:1-118](). The repository separates version-controlled source code from downloaded model weights and generated artifacts using a strict `.gitignore` policy [.gitignore:1-32]().

## Repository Root Structure

The repository is organized into distinct top-level directories, each serving a specific purpose in the build, deployment, or runtime lifecycle.

### Root Directory Diagram
The following diagram maps the physical file structure to the logical components of the IndexTTS system.

```mermaid
graph TB
    Root["/ (Repository Root)"]
    
    subgraph "Source & Package"
        IndexttsDir["/indextts/<br/>Python Package Source"]
        BackendsDir["/backends/trt/<br/>TensorRT Acceleration"]
        PyProjectToml["pyproject.toml<br/>Package Definition"]
        UVLock["uv.lock<br/>Locked Dependencies"]
    end
    
    subgraph "Model Assets"
        CheckpointsDir["/checkpoints/<br/>Model Configs & Weights"]
        ConfigYAML["/checkpoints/config.yaml<br/>Architecture Definition"]
    end
    
    subgraph "Runtime & Artifacts"
        CacheDir["/cache/<br/>Runtime Feature Cache"]
        OutputsDir["/outputs/<br/>Generated Audio"]
        BuildDir["/build/<br/>Build Artifacts"]
        DistDir["/dist/<br/>Distribution Packages"]
    end
    
    subgraph "CI/CD & Examples"
        Workflows[".github/workflows/<br/>Docker & CI"]
        Examples["/examples/<br/>Reference Scripts"]
        Tests["/tests/<br/>Test Suite"]
    end
    
    Root --> IndexttsDir
    Root --> BackendsDir
    Root --> CheckpointsDir
    Root --> CacheDir
    Root --> OutputsDir
    Root --> BuildDir
    Root --> DistDir
    Root --> PyProjectToml
    Root --> Workflows
    Root --> Examples
    Root --> Tests
    
    CheckpointsDir --> ConfigYAML
```
**Sources:** [pyproject.toml:1-118](), [.gitignore:1-32](), [.github/workflows/docker-publish.yml:1-45]()

### Directory Purposes

| Directory | Purpose | Git Tracked | Description |
|-----------|---------|-------------|-------------|
| `/indextts/` | Source code | ✓ | Main Python package containing all implementation code. |
| `/backends/trt/` | TRT Backend | ✓ | TensorRT-LLM acceleration engine and ONNX export logic. |
| `/checkpoints/` | Model assets | Partial | Configuration YAML files tracked; `.pth` weights excluded [.gitignore:29-30](). |
| `/cache/` | Runtime cache | ✗ | Temporary storage for feature extraction and caching [.gitignore:28](). |
| `/outputs/` | Generated audio | ✗ | Destination for TTS-generated audio files [.gitignore:31](). |
| `/examples/` | Examples | Partial | Reference scripts tracked; `.wav` files excluded [.gitignore:33-34](). |
| `/tests/` | Test suite | Partial | Unit and regression tests; sample audio excluded [.gitignore:35](). |
| `.github/` | CI/CD | ✓ | Workflows for Docker builds and publishing [.github/workflows/docker-publish.yml:1-5](). |

**Sources:** [.gitignore:1-35](), [pyproject.toml:83-87]()

## Source Code Package Structure

The `indextts` package contains all inference logic, model implementations, and utilities. The package is structured around the core inference pipelines with supporting modules for neural models.

### Code Entity Mapping
This diagram bridges high-level system components to specific code entities and file paths.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["indextts.cli:main<br/>(indextts command)"]
        CLIv2["indextts.cli_v2:main<br/>(indextts2 command)"]
    end

    subgraph "Inference Engines"
        InferV2["indextts.infer_v2:IndexTTS2"]
        GPT2Inf["indextts.gpt.model:GPT2InferenceModel"]
    end

    subgraph "Neural Subsystems"
        GPT["indextts.gpt.model:GPT2Model"]
        Vocoder["indextts.BigVGAN:BigVGAN"]
        CUDA_Act["indextts.BigVGAN.alias_free_activation.cuda:load"]
    end

    subgraph "Sampling & Logic"
        Typical["indextts.utils.typical_sampling:TypicalLogitsWarper"]
        ConfEnc["indextts.gpt.conformer_encoder:ConformerEncoder"]
    end

    CLI --> InferV2
    CLIv2 --> InferV2
    InferV2 --> GPT2Inf
    GPT2Inf --> GPT
    GPT2Inf --> Typical
    GPT --> ConfEnc
    InferV2 --> Vocoder
    Vocoder --> CUDA_Act
```
**Sources:** [indextts/gpt/model.py:45-54](), [indextts/utils/typical_sampling.py:4-6](), [indextts/BigVGAN/alias_free_activation/cuda/load.py:48-100]()

## Configuration and Model Assets

The `checkpoints/` directory contains configuration schemas and model weights. Configuration files are version-controlled to document expected model architectures, while large binary weights must be downloaded separately.

### Configuration Strategy
- **Tracked:** `checkpoints/*.yaml` files defining architecture hyperparameters [checkpoints/config.yaml:1-121]().
- **Ignored:** All `.pth`, `.pt`, and weight files inside `checkpoints/` subdirectories [.gitignore:29-30]().
- **Runtime:** The `GPT2InferenceModel` loads these weights into the `transformer` and `lm_head` modules [indextts/gpt/model.py:46-54]().

**Sources:** [.gitignore:29-30](), [indextts/gpt/model.py:45-54]()

## Build System and CI/CD

IndexTTS uses `uv` as the package manager and `hatchling` as the build backend. The CI/CD system is designed for containerized deployment across different hardware configurations.

### Docker Workflow
The GitHub Actions workflow automates the creation of environment-specific images.

```mermaid
graph TD
    Trigger["workflow_dispatch"]
    
    subgraph "Matrix Build"
        M1["CUDA 11.8<br/>PyTorch 2.4.1"]
        M2["CUDA 12.8<br/>PyTorch 2.8.0"]
    end

    subgraph "Action Steps"
        Checkout["Checkout Code"]
        Meta["Extract Docker Meta"]
        Build["Buildx Build & Push"]
    end

    Trigger --> M1 & M2
    M1 & M2 --> Checkout
    Checkout --> Meta
    Meta --> Build
```
**Sources:** [.github/workflows/docker-publish.yml:6-42]()

### CUDA Optimization Handling
The project includes custom CUDA kernels for the vocoder. The build system handles these via a specialized loader that manages compilation paths, particularly for environments with non-ASCII characters in the source path [indextts/BigVGAN/alias_free_activation/cuda/load.py:23-44]().

- **Build Isolation:** Disabled for `deepspeed` to ensure local CUDA compatibility [pyproject.toml:89-95]().
- **CUDA Architecture:** The `TORCH_CUDA_ARCH_LIST` is managed to avoid redundant recompilation of fused kernels [indextts/BigVGAN/alias_free_activation/cuda/load.py:11-14]().

## Version Control Strategy

The `.gitignore` and `MANIFEST.in` files define a strategy that tracks source code and configuration but excludes large binary files and generated artifacts.

| Category | Tracking Policy | Rationale |
|----------|-----------------|-----------|
| **C++/CUDA** | Included (`.cu`, `.cpp`, `.h`) | Required for runtime kernel compilation [MANIFEST.in:1-4](). |
| **Model Weights** | Excluded (`/checkpoints/*`) | Weights are large binaries managed via download scripts [.gitignore:29](). |
| **Python Bytecode** | Excluded (`*.py[cod]`, `__pycache__`) | Generated runtime artifacts [.gitignore:4, 14](). |
| **Audio Outputs** | Excluded (`/outputs/`, `/examples/*.wav`) | Prevents bloating repo with synthesis results [.gitignore:31, 34](). |

**Sources:** [.gitignore:1-39](), [MANIFEST.in:1-4]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cli_tests/__init__.py](cli_tests/__init__.py)
- [cli_tests/test_cli_v2_batch.py](cli_tests/test_cli_v2_batch.py)
- [cli_tests/test_cli_v2_check.py](cli_tests/test_cli_v2_check.py)
- [cli_tests/test_cli_v2_concat.py](cli_tests/test_cli_v2_concat.py)
- [cli_tests/test_cli_v2_config.py](cli_tests/test_cli_v2_config.py)
- [cli_tests/test_cli_v2_download.py](cli_tests/test_cli_v2_download.py)
- [indextts/cli.py](indextts/cli.py)
- [indextts/cli_v2.py](indextts/cli_v2.py)
- [indextts/utils/checkpoint.py](indextts/utils/checkpoint.py)
- [indextts/utils/examples_downloader.py](indextts/utils/examples_downloader.py)
- [indextts/utils/model_download.py](indextts/utils/model_download.py)
- [tests/cases.jsonl](tests/cases.jsonl)
- [tests/conftest.py](tests/conftest.py)
- [tests/regression_test.py](tests/regression_test.py)
- [tests/test_v1.py](tests/test_v1.py)
- [tests/test_v2.py](tests/test_v2.py)

</details>



The IndexTTS testing infrastructure is designed to ensure stability across version iterations (v1.5, v2, v2.5), validate CLI behavior, and maintain cross-platform compatibility. The suite includes unit tests for core inference logic, specialized CLI integration tests, and regression tests using fixed manifests.

## Test Suite Architecture

The infrastructure is divided into three primary layers:
1.  **Unit Tests (`tests/`)**: Validate core Python APIs and model components.
2.  **CLI Integration Tests (`cli_tests/`)**: Verify the `indextts2` entry point, persistent configuration, and batch processing logic.
3.  **Regression Tests**: Use `tests/cases.jsonl` to ensure output consistency across model updates.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Test Fixtures** | `tts_model`, `tts_model_25`, `prompt_wav` | [tests/test_v2.py:26-59]() |
| **Network Mocking** | `monkeypatch`, `_mock_optional_dependency_imports` | [tests/test_v2.py:87-95](), [cli_tests/test_cli_v2_batch.py:13-22]() |
| **Model Probes** | `_MODEL_PROBES` | [tests/test_v2.py:65-70]() |
| **Batch Validation** | `BatchCommandDryRunTests` | [cli_tests/test_cli_v2_batch.py:114-132]() |
| **Resource Checking** | `CheckCommandTests` | [cli_tests/test_cli_v2_check.py:131-140]() |

### Data Flow: Inference Testing Pipeline

This diagram illustrates how tests interact with the inference engine and mock dependencies.

```mermaid
graph TD
    subgraph "Test Execution Space"
        A["pytest / unittest"] --> B["conftest.py"]
        B --> C["Test Fixtures"]
        C --> D["IndexTTS2 Instance"]
    end

    subgraph "Inference & Resources"
        D --> E["indextts.infer_v2.IndexTTS2"]
        E --> F["checkpoints/"]
        E --> G["hf_cache/"]
    end

    subgraph "Network Mocking Layer"
        H["monkeypatch.setattr"] -.-> I["model_download.py"]
        J["_mock_optional_dependency_imports"] -.-> K["cli_v2.py"]
    end

    C -- "spk_audio_prompt" --> D
    F -- "Weights & Config" --> E
    G -- "Auxiliary Models" --> E
```
**Sources:** [tests/test_v2.py:26-59](), [tests/conftest.py:5-16](), [cli_tests/test_cli_v2_batch.py:13-22]()

## Unit and Functional Tests

### Version-Specific Testing
The suite maintains separate tests for legacy and modern pipelines:
*   **v1 Tests**: `tests/test_v1.py` validates the original UnifiedVoice GPT architecture.
*   **v2/v2.5 Tests**: `tests/test_v2.py` covers the newer semantic-codec based pipeline. It includes specific fixtures for v2.5 using `use_bf16=True` [tests/test_v2.py:53-58]().

### Hardware-Aware Testing
Tests are categorized by hardware requirements using pytest markers:
*   **GPU Tests**: Require CUDA and valid checkpoints.
*   **Non-GPU Tests**: Focus on text segmentation, configuration logic, and reachability.
*   **CI Execution**: Typically run with `-m "not gpu"` to bypass heavy model loading in limited environments [tests/test_v2.py:7-9]().

### Reachability and Download Logic
To ensure the fallback system (HuggingFace vs. ModelScope) works, `test_model_download_reachable` probes small files (e.g., `config.json`) from the auxiliary repos [tests/test_v2.py:63-85]().
*   **Network Detection**: Uses `need_proxy()` to determine if `hf-mirror.com` or `modelscope.cn` should be used [indextts/utils/model_download.py:20-24]().
*   **Cache Compatibility**: `test_legacy_cache_compatibility` ensures that files already present in the flat `hf_cache` layout are not re-downloaded [tests/test_v2.py:98-142]().

**Sources:** [tests/test_v2.py:1-178](), [indextts/utils/model_download.py:20-80]()

## CLI Integration Tests (`cli_tests/`)

These tests verify the `indextts2` CLI tool defined in `indextts/cli_v2.py`.

### Persistent Configuration
`ConfigCommandTests` validates the platform-specific storage of `config.toml`:
*   **Windows**: `APPDATA/IndexTTS/config.toml`
*   **Linux**: `XDG_CONFIG_HOME/indextts/config.toml`
*   **macOS**: `Library/Application Support/IndexTTS/config.toml`
[cli_tests/test_cli_v2_config.py:85-109]()

### Batch and Dry-Run Logic
`BatchCommandTests` ensures the batch manifest parser correctly identifies errors before loading heavy models:
*   **Dry-Run**: Uses `tts_factory` mocking to verify manifest syntax and file existence without initializing the neural network [cli_tests/test_cli_v2_batch.py:133-164]().
*   **Exit Codes**: Validates standard exit codes: `EXIT_INPUT_ERROR (1)`, `EXIT_MISSING_RESOURCE (2)`, and `EXIT_INFERENCE_ERROR (4)` [indextts/cli_v2.py:16-20]().

**Sources:** [indextts/cli_v2.py:78-98](), [cli_tests/test_cli_v2_config.py:129-190](), [cli_tests/test_cli_v2_batch.py:133-212]()

## Regression Testing

Regression testing ensures that architectural changes do not degrade synthesis quality or break handling of special characters.

### Manifest Format (`cases.jsonl`)
The file `tests/cases.jsonl` contains standard test cases covering:
1.  **Chinese/English Mixing**: "IndexTTS 正式发布1.0版本了" [tests/cases.jsonl:1]().
2.  **Pronunciation Annotation**: "晕XUAN4是一种GAN3觉" [tests/cases.jsonl:3]().
3.  **Long Text Handling**: Multi-sentence English and Chinese paragraphs [tests/cases.jsonl:6-9]().

### Execution Flow
The `tests/regression_test.py` script performs end-to-end synthesis using `IndexTTS2.infer` and saves results to an `outputs/` directory for manual or automated auditing [tests/regression_test.py:1-44]().

**Sources:** [tests/cases.jsonl:1-10](), [tests/regression_test.py:1-44]()

## Mocking and Monkeypatching

To allow tests to run in environments without specialized hardware or specific dependencies, the suite uses extensive monkeypatching.

### Optional Dependency Mocking
The `_mock_optional_dependency_imports` function intercepts `importlib.import_module` to simulate the presence of `flash_attn` or `triton`, allowing CLI validation of acceleration flags even on CPU-only machines [cli_tests/test_cli_v2_batch.py:13-22]().

### Text Segmentation Stubs
For testing the complex 4-tier text segmentation algorithm without loading a 2GB GPT model, `_splitter_stub` creates a minimal `IndexTTS2` instance with a dummy tokenizer that counts characters as tokens [tests/test_v2.py:181-199]().

```mermaid
graph LR
    subgraph "Stubbing Logic"
        A["IndexTTS2.__new__"] --> B["Object without __init__"]
        B --> C["Dummy Tokenizer"]
        B --> D["Dummy GPT Embedding"]
    end
    
    C --> E["split_text_by_tokens()"]
    D --> E
    E --> F["Test Assertion"]
```

**Sources:** [tests/test_v2.py:181-199](), [cli_tests/test_cli_v2_batch.py:13-22]()

---

# Page: Example Cases Format

# Example Cases Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cases.jsonl](examples/cases.jsonl)
- [indextts/utils/presets.py](indextts/utils/presets.py)
- [tests/cases.jsonl](tests/cases.jsonl)
- [tests/regression_test.py](tests/regression_test.py)
- [tools/i18n/locale/en_US.json](tools/i18n/locale/en_US.json)
- [tools/i18n/locale/zh_CN.json](tools/i18n/locale/zh_CN.json)

</details>



## Purpose and Scope

This page documents the structure and format of example cases stored in `examples/cases.jsonl`. These examples demonstrate the four emotion control modes available in IndexTTS2 and serve as reference implementations for the Web UI demo gallery and automated testing. For detailed information about the emotion control system's implementation, see [Emotion Control System](#4.7). For practical guidance on using these emotion modes in your own applications, see [Emotion Control Methods](#5.1).

## File Structure and Location

The example cases file is located at [examples/cases.jsonl:1-15]() and uses JSON Lines format (newline-delimited JSON). Each line contains a complete, independent JSON object representing one synthesis example. This format enables efficient streaming and partial loading of examples. A similar structure is used for internal testing in [tests/cases.jsonl:1-10](), though it may use different field names like `infer_mode` instead of `emo_mode` [tests/cases.jsonl:1-9]().

**Format Characteristics:**
- One JSON object per line.
- No commas between objects (newline-delimited).
- Each object is self-contained and executable.
- UTF-8 encoding for multilingual text support (ZH, EN, JA, ES, AR).

Sources: [examples/cases.jsonl:1-15](), [tests/cases.jsonl:1-10]()

## Emotion Mode Architecture

The following diagram shows how the four emotion modes map to different input configurations and processing paths within the inference pipeline.

Title: Emotion Mode Data Flow
```mermaid
graph TB
    CasesFile["cases.jsonl<br/>Example Definitions"]
    
    subgraph "Emotion Mode Selection"
        Mode0["Mode 0: Default<br/>No Emotion Control"]
        Mode1["Mode 1: Reference Audio<br/>emo_audio + emo_weight"]
        Mode2["Mode 2: 8D Vector<br/>emo_vec_* + emo_weight"]
        Mode3["Mode 3: Text Description<br/>emo_text via Qwen"]
    end
    
    subgraph "Required Fields by Mode"
        Fields0["prompt_audio<br/>text<br/>emo_mode: 0"]
        Fields1["prompt_audio<br/>text<br/>emo_mode: 1<br/>emo_audio<br/>emo_weight"]
        Fields2["prompt_audio<br/>text<br/>emo_mode: 2<br/>emo_vec_* (1-8 dims)<br/>emo_weight"]
        Fields3["prompt_audio<br/>text<br/>emo_mode: 3<br/>emo_text"]
    end
    
    subgraph "Inference Processing"
        DefaultPath["Speaker-only<br/>Conditioning"]
        AudioEmotionPath["CAMPPlus<br/>Emotion Extraction"]
        VectorEmotionPath["Emotion Matrix<br/>Lookup"]
        TextEmotionPath["QwenEmotion<br/>Text-to-Emotion"]
    end
    
    CasesFile --> Mode0
    CasesFile --> Mode1
    CasesFile --> Mode2
    CasesFile --> Mode3
    
    Mode0 --> Fields0
    Mode1 --> Fields1
    Mode2 --> Fields2
    Mode3 --> Fields3
    
    Fields0 --> DefaultPath
    Fields1 --> AudioEmotionPath
    Fields2 --> VectorEmotionPath
    Fields3 --> TextEmotionPath
    
    DefaultPath --> Output["IndexTTS2.infer"]
    AudioEmotionPath --> Output
    VectorEmotionPath --> Output
    TextEmotionPath --> Output
```

Sources: [examples/cases.jsonl:1-15](), [tools/i18n/locale/en_US.json:6-8]()

## Field Reference Table

| Field Name | Type | Required For Modes | Description | Example Value |
|------------|------|-------------------|-------------|---------------|
| `prompt_audio` | string | 0, 1, 2, 3 | Path to speaker reference audio file | `"voice_01.wav"` |
| `text` | string | 0, 1, 2, 3 | Text to synthesize | `"Translate for me"` |
| `lang` | string | Optional | Language code (ZH, EN, JA, ES, AR) | `"ZH"`, `"EN"`, `"JA"` |
| `emo_mode` | integer | 0, 1, 2, 3 | Emotion control mode (0-3) | `0`, `1`, `2`, or `3` |
| `emo_audio` | string | 1 only | Path to emotion reference audio | `"emo_sad.wav"` |
| `emo_weight` | float | 1, 2 only | Emotion influence strength (0.0-1.0) | `0.65`, `0.8` |
| `emo_vec_0` | float | 2 only | Happy dimension intensity | `0.8` |
| `emo_vec_1` | float | 2 only | Angry dimension intensity | `0.5` |
| `emo_vec_2` | float | 2 only | Sad dimension intensity | `0.3` |
| `emo_vec_3` | float | 2 only | Afraid dimension intensity | `0.8` |
| `emo_vec_4` | float | 2 only | Disgusted dimension intensity | `0.2` |
| `emo_vec_5` | float | 2 only | Melancholic dimension intensity | `0.6` |
| `emo_vec_6` | float | 2 only | Surprised dimension intensity | `1.0` |
| `emo_vec_7` | float | 2 only | Calm dimension intensity | `1.0` |
| `emo_text` | string | 3 only | Emotion description in natural language | `"极度悲伤"` |
| `duration_factor` | float | Optional | Speed control (0.5 to 2.0) | `1.0` |

Sources: [examples/cases.jsonl:1-14](), [tools/i18n/locale/en_US.json:11-18](), [tools/i18n/locale/en_US.json:23]()

## Emotion Mode 0: Default (No Emotion Control)

Mode 0 represents the baseline synthesis with only speaker identity from the prompt audio. This mode is equivalent to IndexTTS v1.5 behavior.

**Required Fields:**
- `prompt_audio`: Speaker reference audio file.
- `text`: Text to synthesize.
- `emo_mode`: Set to `0`.

**Examples from cases.jsonl:**

```json
{"prompt_audio": "voice_03.wav", "emo_mode": 0, "lang": "ZH", "text": "这个呀，就是我们精心制作准备的纪念品..."}
```

```json
{"prompt_audio": "voice_01.wav", "emo_mode": 0, "lang": "EN", "text": "Translate for me, what is a surprise!"}
```

Sources: [examples/cases.jsonl:1-4]()

## Emotion Mode 1: Emotion from Reference Audio

Mode 1 extracts emotion characteristics from a separate audio file and blends them with speaker identity using a weight parameter.

**Required Fields:**
- `prompt_audio`: Speaker reference audio file.
- `text`: Text to synthesize.
- `emo_mode`: Set to `1`.
- `emo_audio`: Emotion reference audio file.
- `emo_weight`: Blend strength (0.0 = no emotion, 1.0 = full emotion).

**Examples from cases.jsonl:**

```json
{"prompt_audio": "voice_07.wav", "emo_mode": 1, "lang": "ZH", "text": "你看看你，对我还有没有一点父子之间的信任了。", "emo_audio": "emo_hate.wav", "emo_weight": 0.65}
```

Sources: [examples/cases.jsonl:10-11]()

## Emotion Mode 2: Emotion from 8D Vector

Mode 2 uses explicit 8-dimensional emotion vectors corresponding to the emotion matrix learned during training.

**Required Fields:**
- `prompt_audio`: Speaker reference audio file.
- `text`: Text to synthesize.
- `emo_mode`: Set to `2`.
- `emo_weight`: Overall emotion intensity (0.0-1.0).
- One or more `emo_vec_*` fields (0-7).

**8D Emotion Dimensions (Localized):**

| Index | Field | English (en_US) | Chinese (zh_CN) |
|-------|-------|-----------------|-----------------|
| 0 | `emo_vec_0` | Happy | 喜 |
| 1 | `emo_vec_1` | Angry | 怒 |
| 2 | `emo_vec_2` | Sad | 哀 |
| 3 | `emo_vec_3` | Afraid | 惧 |
| 4 | `emo_vec_4` | Disgusted | 厌恶 |
| 5 | `emo_vec_5` | Melancholic | 低落 |
| 6 | `emo_vec_6` | Surprised | 惊喜 |
| 7 | `emo_vec_7` | Calm | 平静 |

**Examples from cases.jsonl:**

```json
{"prompt_audio": "voice_09.wav", "emo_mode": 2, "lang": "ZH", "text": "对不起嘛！我的记性真的不太好...", "emo_weight": 0.8, "emo_vec_3": 0.8}
```

Sources: [examples/cases.jsonl:12](), [tools/i18n/locale/en_US.json:11-18](), [tools/i18n/locale/zh_CN.json:11-18]()

## Emotion Mode 3: Emotion from Text Description

Mode 3 uses the QwenEmotion model to automatically predict emotion from natural language descriptions.

**Required Fields:**
- `prompt_audio`: Speaker reference audio file.
- `text`: Text to synthesize.
- `emo_mode`: Set to `3`.
- `emo_text`: Emotion description in natural language.

**Examples from cases.jsonl:**

```json
{"prompt_audio": "voice_11.wav", "emo_mode": 3, "lang": "ZH", "text": "这些年的时光终究是错付了...", "emo_text": "极度悲伤"}
```

Sources: [examples/cases.jsonl:13-14]()

## Code Integration Points

The following diagram shows how `cases.jsonl` entries map to code entities in the IndexTTS2 inference pipeline.

Title: JSON to Code Entity Mapping
```mermaid
graph TB
    JSONLine["JSON Line from<br/>cases.jsonl"]
    
    subgraph "Field Parsing"
        PromptAudio["prompt_audio<br/>→ str path"]
        Text["text<br/>→ str content"]
        EmoMode["emo_mode<br/>→ int 0-3"]
        EmoAudio["emo_audio<br/>→ Optional[str]"]
        EmoWeight["emo_weight<br/>→ Optional[float]"]
        EmoVec["emo_vec_*<br/>→ Optional[float]"]
        EmoText["emo_text<br/>→ Optional[str]"]
    end
    
    subgraph "IndexTTS2.infer Parameters"
        InferText["text: str"]
        InferPromptAudio["spk_audio_prompt: str"]
        InferEmoAudioPrompt["emo_audio_prompt: Optional[str]"]
        InferEmoWeight["emo_weight: Optional[float]"]
        InferEmoVec0["emo_vec_0: Optional[float]"]
        InferEmoText["emo_text: Optional[str]"]
    end
    
    subgraph "Processing Components"
        CAMPPlusSpeaker["CAMPPlus Extraction<br/>(Style Encoder)"]
        QwenEmotion["QwenEmotion.predict<br/>(Text-to-Emotion)"]
        PresetManager["presets.py<br/>(save_preset/load_preset)"]
    end
    
    JSONLine --> PromptAudio
    JSONLine --> Text
    JSONLine --> EmoMode
    JSONLine --> EmoAudio
    JSONLine --> EmoWeight
    JSONLine --> EmoVec
    JSONLine --> EmoText
    
    PromptAudio --> InferPromptAudio
    Text --> InferText
    EmoAudio --> InferEmoAudioPrompt
    EmoWeight --> InferEmoWeight
    EmoVec --> InferEmoVec0
    EmoText --> InferEmoText
    
    InferPromptAudio --> CAMPPlusSpeaker
    InferEmoText --> QwenEmotion
    
    JSONLine --> PresetManager
```

**Key Code Entity Mappings:**

- `cases.jsonl` → Loaded by the Web UI and batch processing logic.
- `prompt_audio` → Mapped to `spk_audio_prompt` in `IndexTTS2.infer` [tests/regression_test.py:9]().
- `emo_audio` → Mapped to `emo_audio_prompt` in the inference call.
- `emo_vec_*` → Mapped to individual dimension parameters.
- `Preset Management` → `indextts/utils/presets.py` handles saving and loading these parameters into a structured `preset.json` [indextts/utils/presets.py:81-120]().

Sources: [tests/regression_test.py:9](), [indextts/utils/presets.py:81-120](), [examples/cases.jsonl:1-14]()

## Creating Custom Examples

### File Path Conventions

Audio file paths in `cases.jsonl` are relative to the working directory when the application runs. 

1. **Voice Reference**: Place in `examples/` or a configured voices directory.
2. **Emotion Reference**: Place in `examples/` or a configured emotions directory.

### Validation Rules

When creating custom examples, ensure:

1. **JSON Validity**: One object per line, no trailing commas.
2. **Vector Constraint**: The sum of emotion vectors should not exceed **1.5** [tools/i18n/locale/en_US.json:22]().
3. **Duration Factor**: Must be a positive number [tools/i18n/locale/en_US.json:4]().
4. **UTF-8**: Essential for multi-language synthesis (ZH, JA, AR, etc.).

Sources: [tools/i18n/locale/en_US.json:4-22](), [examples/cases.jsonl:1-14]()

---

# Page: Configuration Schema Reference

# Configuration Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)

</details>



## Purpose and Scope

This page provides a complete technical reference for the `config.yaml` configuration file used by IndexTTS. It documents every parameter, its data type, valid values, and purpose across the dataset, GPT, semantic codec, S2Mel (including DiT and WaveNet), and vocoder sections. This serves as a primary reference for developers modifying model architectures or tuning inference parameters.

**Sources:** [checkpoints/config.yaml:1-121]()

---

## Configuration File Structure

The configuration file is organized into major sections, each controlling a different component of the IndexTTS system. The structure is loaded using `OmegaConf` within the `IndexTTS2` constructor [indextts/infer_v2.py:84]().

```mermaid
graph TB
    ConfigFile["config.yaml"]
    
    Dataset["dataset:<br/>Audio/Mel Parameters"]
    GPT["gpt:<br/>UnifiedVoice Model"]
    Semantic["semantic_codec:<br/>MaskGCT/EnhancedCodec"]
    S2Mel["s2mel:<br/>Mel Synthesis"]
    Vocoder["vocoder:<br/>BigVGAN Settings"]
    Checkpoints["Model Checkpoint Paths"]
    Matrices["Emotion/Speaker Matrices"]
    Version["version:<br/>Schema Version"]
    
    ConfigFile --> Dataset
    ConfigFile --> GPT
    ConfigFile --> Semantic
    ConfigFile --> S2Mel
    ConfigFile --> Vocoder
    ConfigFile --> Checkpoints
    ConfigFile --> Matrices
    ConfigFile --> Version
    
    GPT --> CondModule["condition_module:<br/>Conformer-Perceiver"]
    GPT --> EmoModule["emo_condition_module:<br/>Emotion Conditioning"]
    
    S2Mel --> Preprocess["preprocess_params:<br/>Spectrogram Settings"]
    S2Mel --> StyleEnc["style_encoder:<br/>Style Extraction"]
    S2Mel --> LenReg["length_regulator:<br/>Duration Control"]
    S2Mel --> DiT["DiT:<br/>Diffusion Transformer"]
    S2Mel --> WaveNet["wavenet:<br/>Final Layer"]
```

**Sources:** [checkpoints/config.yaml:1-121](), [indextts/infer_v2.py:84-155]()

---

## Dataset Configuration

The `dataset` section defines audio processing parameters shared across the system, particularly for mel-spectrogram generation used by the GPT component.

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `bpe_model` | string | `"bpe.model"` | Path to SentencePiece BPE tokenizer model (12000 vocab) |
| `sample_rate` | int | `24000` | Target audio sample rate in Hz for the main pipeline |
| `squeeze` | bool | `false` | Whether to squeeze singleton dimensions in data loading |

### Mel-Spectrogram Parameters

Nested under `dataset.mel`:

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `sample_rate` | int | `24000` | Audio sample rate for mel computation |
| `n_fft` | int | `1024` | FFT window size |
| `hop_length` | int | `256` | Number of samples between successive frames |
| `win_length` | int | `1024` | Window length for STFT |
| `n_mels` | int | `100` | Number of mel filterbank channels |
| `mel_fmin` | int | `0` | Minimum frequency for mel filters (Hz) |
| `normalize` | bool | `false` | Whether to normalize mel-spectrograms |

**Sources:** [checkpoints/config.yaml:1-12]()

---

## GPT Model Configuration

The `gpt` section configures the `UnifiedVoice` model [indextts/gpt/model_v2.py:20](), which generates semantic mel codes from text and conditioning inputs. In v2.5, this model also supports `spk_cond_mode="campplus"` [indextts/infer_v2_5.py:138]().

### Architecture Parameters

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `model_dim` | int | `1280` | Hidden dimension size for transformer layers |
| `heads` | int | `20` | Number of attention heads |
| `layers` | int | `24` | Number of transformer layers |
| `max_mel_tokens` | int | `1815` | Maximum mel code sequence length |
| `max_text_tokens` | int | `600` | Maximum text token sequence length |

### Token and Vocabulary Configuration

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `number_text_tokens` | int | `12000` | Text vocabulary size (from BPE) |
| `number_mel_codes` | int | `8194` | Mel codebook size (8192 codes + 2 special) |
| `start_mel_token` | int | `8192` | Special token marking mel sequence start |
| `stop_mel_token` | int | `8193` | Special token marking mel sequence end |
| `start_text_token` | int | `0` | Special token marking text sequence start |
| `stop_text_token` | int | `1` | Special token marking text sequence end |

### Conditioning Modules

The GPT model uses two conditioning encoders based on a `conformer_perceiver` architecture [checkpoints/config.yaml:29-43]().

**Main Conditioning (`condition_module`):** Handles speaker and style reference.
- `num_blocks`: 6
- `attention_heads`: 8
- `linear_units`: 2048

**Emotion Conditioning (`emo_condition_module`):** Handles 8D emotion vector input.
- `num_blocks`: 4
- `attention_heads`: 4
- `linear_units`: 1024

**Sources:** [checkpoints/config.yaml:14-43](), [indextts/gpt/model_v2.py:46-120]()

---

## Semantic Codec Configuration

The `semantic_codec` section configures the `EnhancedCodec` [indextts/codec/models.py:29]() or `MaskGCT` codec [indextts/codec/maskgct_codec.py:20]().

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `codebook_size` | int | `8192` | Size of semantic token codebook |
| `hidden_size` | int | `1024` | Hidden dimension for codec model |
| `codebook_dim` | int | `8` | Dimension of each codebook vector |
| `vocos_dim` | int | `384` | Vocos decoder dimension |
| `vocos_num_layers` | int | `12` | Number of Vocos decoder layers |
| `num_quantizers`| int | `1` | Number of Residual VQ quantizers |
| `downsample_scale`| int | `2` | Stride for temporal downsampling |

**Sources:** [checkpoints/config.yaml:45-51](), [indextts/codec/models.py:29-91]()

---

## S2Mel Configuration

The `s2mel` section configures the synthesis component that converts GPT codes to mel-spectrograms. It is initialized via `MyModel` [indextts/infer_v2.py:145]().

### Preprocessing Parameters

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `sr` | int | `22050` | Internal sample rate for S2Mel synthesis |
| `n_mels` | int | `80` | Number of mel bands for the output spectrogram |

### Length Regulator

The `length_regulator` [checkpoints/config.yaml:68-78]() determines the output frame count.
- `channels`: 512
- `is_discrete`: `false` (enables continuous duration prediction)
- `in_channels`: 1024

### DiT (Diffusion Transformer)

The `DiT` class is the core estimator for the `CFM` (Conditional Flow Matching) process [indextts/infer_v2.py:155]().

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `hidden_dim` | int | `512` | Transformer hidden dimension |
| `depth` | int | `13` | Number of transformer layers |
| `num_heads` | int | `8` | Number of attention heads |
| `final_layer_type` | string | `"wavenet"` | Specifies the output refinement layer |
| `uvit_skip_connection` | bool | `true` | Enables U-ViT style skip connections |

### WaveNet Final Layer

Configured under `s2mel.wavenet`, this refinements the DiT output.
- `num_layers`: 8
- `kernel_size`: 5
- `hidden_dim`: 512

**Sources:** [checkpoints/config.yaml:53-109](), [indextts/infer_v2.py:145-155]()

---

## Vocoder Configuration

Configures the BigVGAN vocoder used in `IndexTTS2` [indextts/infer_v2.py:25]().

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `type` | string | `"bigvgan"` | Vocoder architecture |
| `name` | string | `"nvidia/bigvgan_v2_22khz_80band_256x"` | Model identifier for loading |

**Sources:** [checkpoints/config.yaml:117-119](), [indextts/infer_v2.py:25]()

---

## Code Entity Association

The following diagrams bridge the configuration parameters to the specific code classes and files that consume them.

### GPT Architecture Mapping

```mermaid
graph LR
    subgraph "config.yaml [gpt]"
        GPT_Dim["model_dim: 1280"]
        GPT_Layers["layers: 24"]
        GPT_Heads["heads: 20"]
        GPT_Cond["condition_type: conformer_perceiver"]
    end

    subgraph "indextts/gpt/model_v2.py"
        UV["class UnifiedVoice"]
        UV_Init["__init__(model_dim, layers, heads, ...)"]
        G2I["class GPT2InferenceModel"]
    end

    subgraph "indextts/gpt/conformer_encoder.py"
        CE["class ConformerEncoder"]
    end

    GPT_Dim --> UV_Init
    GPT_Layers --> UV_Init
    GPT_Heads --> UV_Init
    GPT_Cond --> CE
    UV_Init --> G2I
```

**Sources:** [checkpoints/config.yaml:14-29](), [indextts/gpt/model_v2.py:20-85](), [indextts/gpt/conformer_encoder.py:16]()

### Semantic Codec Mapping

```mermaid
graph LR
    subgraph "config.yaml [semantic_codec]"
        SC_Size["codebook_size: 8192"]
        SC_Hidden["hidden_size: 1024"]
        SC_Down["downsample_scale: 2"]
    end

    subgraph "indextts/codec/models.py"
        EC["class EnhancedCodec"]
        RVQ["class ResidualVQ"]
    end

    subgraph "indextts/codec/kmeans/vocos.py"
        VB["class VocosBackbone"]
    end

    SC_Size --> RVQ
    SC_Hidden --> EC
    SC_Hidden --> VB
    SC_Down --> EC
```

**Sources:** [checkpoints/config.yaml:45-51](), [indextts/codec/models.py:29-132](), [indextts/codec/kmeans/vocos.py:17]()

---

## Summary of Checkpoint and Matrix Parameters

| Parameter | File Path in Code | Purpose |
|-----------|-------------------|---------|
| `gpt_checkpoint` | `self.gpt_path` | Weights for the UnifiedVoice model [indextts/infer_v2.py:98]() |
| `s2mel_checkpoint` | `s2mel_path` | Weights for the S2Mel diffusion model [indextts/infer_v2.py:144]() |
| `w2v_stat` | `self.cfg.w2v_stat` | Normalization for w2v-bert features [indextts/infer_v2.py:133]() |
| `emo_matrix` | `self.cfg.emo_matrix` | 8D emotion reference matrix [indextts/infer_v2.py:348]() |
| `spk_matrix` | `self.cfg.spk_matrix` | Speaker identity reference matrix [indextts/infer_v2.py:349]() |
| `qwen_emo_path` | `QwenEmotion(path)` | Path to the Qwen-based text-to-emotion model [indextts/infer_v2.py:92]() |

**Sources:** [checkpoints/config.yaml:110-116](), [indextts/infer_v2.py:92-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/index2.5_video_cover.png](assets/index2.5_video_cover.png)
- [assets/indextts_icon.png](assets/indextts_icon.png)
- [backends/trt/README.md](backends/trt/README.md)
- [docs/README_zh.md](docs/README_zh.md)
- [indextts/accel/__init__.py](indextts/accel/__init__.py)
- [indextts/accel/accel_engine.py](indextts/accel/accel_engine.py)
- [indextts/accel/attention.py](indextts/accel/attention.py)
- [indextts/accel/gpt2_accel.py](indextts/accel/gpt2_accel.py)
- [indextts/accel/kv_manager.py](indextts/accel/kv_manager.py)
- [indextts/codec/models.py](indextts/codec/models.py)
- [indextts/gpt/model.py](indextts/gpt/model.py)
- [indextts/gpt/model_v2.py](indextts/gpt/model_v2.py)
- [indextts/infer_v2.py](indextts/infer_v2.py)
- [indextts/infer_v2_5.py](indextts/infer_v2_5.py)
- [indextts/utils/typical_sampling.py](indextts/utils/typical_sampling.py)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the IndexTTS codebase. It serves as a reference for onboarding engineers to understand how high-level speech synthesis concepts map to specific implementation details across versions 1.5, 2.0, and 2.5.

---

## A

### AccelInferenceEngine
The core component of the CUDA acceleration suite. It manages the lifecycle of GPT inference by coordinating KV cache allocation, CUDA graph capture, and optimized sampling. It specifically optimizes the "decode" phase (token-by-token generation) which is typically the bottleneck in autoregressive TTS.
*   **Implementation:** [indextts/accel/accel_engine.py:34-81]()
*   **Key Method:** `_prepare_decode` handles the transition from prefill to optimized decoding [indextts/accel/accel_engine.py:154-203]().
*   **Sources:** [indextts/accel/accel_engine.py:34-203]()

### Alpha Blending (Emotion)
A technique used to mix the emotion vector derived from a reference audio with a target emotion vector or a neutral state. This allows for fine-grained control over the intensity of the expressed emotion.
*   **Implementation:** Managed within the `infer` method of `IndexTTS2` via the `emo_weight` parameter [indextts/infer_v2.py:284-300]().
*   **Sources:** [indextts/infer_v2.py:284-300]()

---

## B

### BigVGAN
A high-fidelity neural vocoder used to convert mel-spectrograms into audible waveforms. IndexTTS uses an optimized version (v2) that supports custom CUDA kernels for fused activation functions to improve inference speed.
*   **Implementation:** [indextts/s2mel/modules/bigvgan/bigvgan.py:162-165]() (v2).
*   **Optimization:** Uses `alias_free_activation` with CUDA kernels [indextts/infer_v2.py:116-126]().
*   **Sources:** [indextts/s2mel/modules/bigvgan/bigvgan.py:162-165](), [indextts/infer_v2.py:116-126]()

### BPE (Byte Pair Encoding)
The subword tokenization method used to convert normalized text into a sequence of integer IDs that the GPT model can process.
*   **Implementation:** Handled by `TextTokenizer` [indextts/utils/front.py:236-240]() or the version-specific `get_tokenizer` [indextts/utils/tokenizer.py:61-75]().
*   **Sources:** [indextts/utils/front.py:236-240](), [indextts/utils/tokenizer.py:61-75]()

---

## C

### CAMPPlus
A state-of-the-art speaker embedding extractor used to capture the unique "timbre" or identity of a speaker from a short reference audio clip (the `spk_audio_prompt`).
*   **Implementation:** [indextts/s2mel/modules/campplus/DTDNN.py:27-27]().
*   **Usage:** Loaded in `IndexTTS2` to extract speaker embeddings [indextts/infer_v2.py:152-160]().
*   **Sources:** [indextts/s2mel/modules/campplus/DTDNN.py:27-27](), [indextts/infer_v2.py:152-160]()

### CFM (Conditional Flow Matching)
The generative mechanism within the S2Mel module. It uses a Diffusion Transformer (DiT) architecture to refine noise into structured mel-spectrograms, conditioned on GPT latent representations and speaker embeddings.
*   **Implementation:** Configured as the `cfm` model within the `MyModel` wrapper [indextts/infer_v2.py:154-155]().
*   **Sources:** [indextts/infer_v2.py:144-155]()

---

## E

### Emotion Matrix / Vector
An 8-dimensional representation of emotional state. The dimensions typically include categories like Happy, Angry, Sad, Afraid, Disgusted, Melancholic, Surprised, and Calm.
*   **Data Structure:** Represented as `emo_vec` in inference calls [indextts/infer_v2.py:270-280]().
*   **Sources:** [indextts/infer_v2.py:270-280]()

### EnhancedCodec
The residual vector quantization (RVQ) based codec used in IndexTTS 2.5 for semantic feature processing. It maps high-dimensional semantic features to discrete codes.
*   **Implementation:** [indextts/codec/models.py:29-132]().
*   **Key Components:** `ResidualVQ` for quantization and `VocosBackbone` for encoding/decoding [indextts/codec/models.py:101-132]().
*   **Sources:** [indextts/codec/models.py:29-132]()

---

## G

### GPT (UnifiedVoice)
The autoregressive "brain" of the system. It predicts the next semantic or acoustic token based on text input and speaker conditioning.
*   **Architecture:** In IndexTTS2, the GPT model generates latent representations that are passed to the S2Mel module rather than raw mel codes [indextts/infer_v2.py:97-105]().
*   **Implementation:** [indextts/gpt/model_v2.py:46-200]().
*   **Sources:** [indextts/gpt/model_v2.py:46-200](), [indextts/infer_v2.py:97-105]()

---

## K

### KV Cache Manager
A memory management system that stores Key and Value tensors for previously generated tokens in the GPT model. This prevents redundant computations during autoregressive generation.
*   **Implementation:** [indextts/accel/kv_manager.py:13-13]().
*   **Features:** Supports paged attention and block-based allocation [indextts/accel/accel_engine.py:67-75]().
*   **Sources:** [indextts/accel/kv_manager.py:13-13](), [indextts/accel/accel_engine.py:67-75]()

---

## P

### Pronunciation Annotation
A specific syntax `<text|phoneme>` used to manually override the G2P (Grapheme-to-Phoneme) conversion for specific words.
*   **Implementation:** Handled by `apply_pronunciation_annotations` using `SPECIAL_TOKEN_1` (EN) and `SPECIAL_TOKEN_2` (ZH) [indextts/infer_v2_5.py:52-72]().
*   **Sources:** [indextts/infer_v2_5.py:38-72]()

---

## Q

### QwenEmotion
A specialized LLM (based on Qwen) fine-tuned to convert natural language descriptions (e.g., "extremely sad") into the 8-dimensional emotion vector used by the model.
*   **Implementation:** Initialized in `IndexTTS2` [indextts/infer_v2.py:91-95]().
*   **Sources:** [indextts/infer_v2.py:91-95]()

---

## S

### S2Mel
The "Semantic-to-Mel" component. It is a Diffusion-based model that takes the semantic/latent output from the GPT and converts it into a high-resolution mel-spectrogram.
*   **Class:** `MyModel` [indextts/s2mel/modules/commons.py:25-25]().
*   **Sources:** [indextts/s2mel/modules/commons.py:25-25]()

### Semantic Codec (MaskGCT / w2v-bert)
A pipeline used to extract high-level semantic features from audio.
*   **Components:** Includes `Wav2Vec2BertModel` (w2v-bert-2.0) and a `semantic_codec` (MaskGCT in v2, EnhancedCodec in v2.5) [indextts/infer_v2.py:128-142]().
*   **Sources:** [indextts/infer_v2.py:128-142](), [indextts/infer_v2_5.py:20-20]()

---

## T

### TextNormalizer
The first stage of the text pipeline. It handles language detection, converts numbers to words, and protects special entities.
*   **Implementation:** [indextts/utils/front.py:12-183]().
*   **Sources:** [indextts/utils/front.py:12-183]()

---

## Architectural Diagrams

### From Text to Audio: Data Flow and Code Entities
This diagram bridges the gap between the conceptual stages of synthesis and the specific classes/functions responsible for them in the IndexTTS-2.5 pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Input Text String (with <text|pron> annotations)"]
        RefAudio["Reference Audio (.wav)"]
        EmoDesc["Emotion Text Description"]
    end

    subgraph "Code Entity Space (indextts/)"
        APA["apply_pronunciation_annotations (infer_v2_5.py)"]
        TN["TextNormalizer (utils/front.py)"]
        TT["get_tokenizer (utils/tokenizer.py)"]
        CP["CAMPPlus (s2mel/modules/campplus/)"]
        QE["QwenEmotion (infer_v2.py)"]
        GPT["UnifiedVoice (gpt/model_v2.py)"]
        S2M["S2Mel/MyModel (s2mel/modules/commons.py)"]
        VOG["BigVGAN (s2mel/modules/bigvgan/)"]
    end

    InputText --> APA
    APA -- "Annotated Text" --> TN
    TN -- "Normalized Text" --> TT
    TT -- "BPE Tokens" --> GPT
    
    RefAudio -- "Timbre Extraction" --> CP
    CP -- "192D Embedding" --> GPT
    CP -- "Conditioning" --> S2M
    
    EmoDesc -- "LLM Mapping" --> QE
    QE -- "8D Emo Vector" --> GPT
    
    GPT -- "Latent Repr" --> S2M
    S2M -- "Mel-Spectrogram" --> VOG
    VOG -- "Waveform" --> Output["Final Audio Output"]
```
**Sources:** [indextts/infer_v2_5.py:52-166](), [indextts/utils/front.py:12-183](), [indextts/s2mel/modules/campplus/DTDNN.py:27-27]().

### GPT Inference Acceleration Stack
This diagram shows the relationship between the high-level GPT model and the low-level acceleration components provided by the `accel` module.

```mermaid
graph LR
    subgraph "AccelInferenceEngine (accel/accel_engine.py)"
        AE["AccelInferenceEngine Class"]
        KVM["KVCacheManager (accel/kv_manager.py)"]
        SAMP["Sampler (accel/accel_engine.py)"]
    end

    subgraph "Model Integration"
        GPT["UnifiedVoice (gpt/model_v2.py)"]
        GAA["GPT2AccelAttention (accel/attention.py)"]
    end

    AE -- "Manages" --> KVM
    AE -- "Wraps" --> GPT
    GPT -- "Uses" --> GAA
    GAA -- "Fetch/Store" --> KVM
    AE -- "Optimized Sampling" --> SAMP
    SAMP -- "Next Token" --> AE
```
**Sources:** [indextts/accel/accel_engine.py:34-81](), [indextts/accel/kv_manager.py:13-13](), [indextts/gpt/model_v2.py:97-105]().