<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Boss/GPT-SoVITS · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cn/Changelog_CN.md](docs/cn/Changelog_CN.md)
- [docs/cn/README.md](docs/cn/README.md)
- [docs/en/Changelog_EN.md](docs/en/Changelog_EN.md)
- [docs/ja/Changelog_JA.md](docs/ja/Changelog_JA.md)
- [docs/ja/README.md](docs/ja/README.md)
- [docs/ko/Changelog_KO.md](docs/ko/Changelog_KO.md)
- [docs/ko/README.md](docs/ko/README.md)
- [docs/tr/Changelog_TR.md](docs/tr/Changelog_TR.md)
- [docs/tr/README.md](docs/tr/README.md)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides a high-level overview of the GPT-SoVITS system architecture, core capabilities, and major components. GPT-SoVITS is a few-shot voice conversion and text-to-speech (TTS) system that can clone voices with as little as 5 seconds of reference audio (zero-shot) or 1 minute of training data (few-shot).

For detailed information about specific subsystems:
- Installation procedures: see [Installation and Setup](#1.1)
- Model architecture details: see [Core Model Architectures](#2.1)
- Training workflows: see [Training Pipeline](#2.3)
- Text processing specifics: see [Text Processing Pipeline](#2.2)

**Sources:** [README.md:1-52](), [docs/cn/README.md:1-46]()

## System Architecture

GPT-SoVITS implements a two-stage neural codec TTS system. The architecture separates semantic token generation from acoustic synthesis, enabling fine-grained control and high-quality voice cloning.

```mermaid
graph TB
    subgraph "User Layer"
        WebUI["webui.py<br/>Main Interface<br/>Port 9874"]
        InferUI["inference_webui.py<br/>TTS Only<br/>Port 9872"]
        API["api.py / api_v2.py<br/>REST Endpoints<br/>Port 9880"]
        CLI["CLI Scripts<br/>Batch Processing"]
    end
    
    subgraph "Application Layer"
        TTS["TTS.py<br/>get_tts_wav()<br/>Orchestrator"]
        Config["config.py<br/>Hardware Detection<br/>Device Management"]
    end
    
    subgraph "Model Layer"
        GPT["Text2SemanticLightningModule<br/>text_semantic_predict.py<br/>Text → Semantic Tokens"]
        SoVITS["SynthesizerTrn/V3/V4<br/>module/models*.py<br/>Semantic → Audio"]
        Vocoder["BigVGAN / HiFiGAN<br/>v3/v4 only<br/>Mel → Waveform"]
    end
    
    subgraph "Processing Layer"
        TextProc["text/ modules<br/>g2p, normalization<br/>BERT features"]
        AudioProc["CNHubert<br/>feature_extractor/<br/>SSL features"]
    end
    
    subgraph "Data Layer"
        Pretrained["GPT_SoVITS/pretrained_models/<br/>Base Weights"]
        Custom["GPT_weights_v*/<br/>SoVITS_weights_v*/<br/>User Models"]
    end
    
    WebUI --> TTS
    InferUI --> TTS
    API --> TTS
    CLI --> TTS
    
    TTS --> GPT
    TTS --> SoVITS
    TTS --> TextProc
    TTS --> AudioProc
    
    GPT --> SoVITS
    SoVITS --> Vocoder
    
    Config --> TTS
    Pretrained --> GPT
    Pretrained --> SoVITS
    Custom --> GPT
    Custom --> SoVITS
    
    TextProc --> GPT
    AudioProc --> SoVITS
```

The system follows a layered architecture where user interfaces invoke the `TTS.py` orchestrator, which coordinates model inference using pretrained or custom-trained weights.

**Sources:** [README.md:30-40](), [webui.py:1-50](), [GPT_SoVITS/TTS.py:1-100](), [config.py:1-50]()

## Core Components

### Two-Stage Generation Pipeline

GPT-SoVITS implements a codec-based TTS approach with two primary models:

| Component | Input | Output | Purpose |
|-----------|-------|--------|---------|
| **GPT Model** (`Text2SemanticLightningModule`) | Phonemes + BERT features + Reference semantic | Predicted semantic tokens | Converts text to discrete semantic representations |
| **SoVITS Model** (`SynthesizerTrn` variants) | Semantic tokens + Reference spectrogram | Audio waveform (or mel) | Synthesizes audio from semantic tokens |
| **Vocoder** (v3/v4 only) | Mel-spectrogram | Waveform | Neural vocoder for mel-to-audio conversion |

The GPT stage performs autoregressive semantic token prediction, while the SoVITS stage performs acoustic modeling. This separation enables better control and modularity.

**Sources:** [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-50](), [GPT_SoVITS/module/models.py:1-100](), [GPT_SoVITS/module/models_v3.py:1-100]()

### Model Version Comparison

```mermaid
graph LR
    subgraph "v1_v2"
        V1V2["v1/v2 Models<br/>32kHz Direct Decode<br/>s2D*.pth + s2G*.pth<br/>FP16: 3-4GB VRAM"]
    end
    
    subgraph "v2Pro_Series"
        V2Pro["v2Pro/v2ProPlus<br/>32kHz + Speaker Verification<br/>s2Dv2Pro*.pth + sv/*.ckpt<br/>FP16: 4-5GB VRAM"]
    end
    
    subgraph "v3"
        V3["v3 Models<br/>24kHz + CFM + BigVGAN<br/>s2Gv3.pth + vocoder<br/>Training: 14GB → 8GB LoRA"]
    end
    
    subgraph "v4"
        V4["v4 Models<br/>48kHz + HiFiGAN<br/>s2v4.pth + vocoder.pth<br/>Training: 14GB → 8GB LoRA"]
    end
    
    V1V2 -->|"Enhanced<br/>Similarity"| V2Pro
    V1V2 -->|"Better<br/>Quality"| V3
    V3 -->|"Fixed<br/>Artifacts"| V4
```

**Model Version Characteristics:**

| Version | Sample Rate | Architecture | VRAM (Training) | Key Features |
|---------|-------------|--------------|-----------------|--------------|
| v1/v2 | 32kHz | Direct VQ decode | 6-8GB | Fast, stable, average quality datasets |
| v2Pro/Plus | 32kHz | VQ + Speaker Verification | 8-10GB | Enhanced timbre similarity, v2 speed |
| v3 | 24kHz | CFM + BigVGAN | 14GB (8GB LoRA) | Higher similarity, fewer repetitions |
| v4 | 48kHz | CFM + HiFiGAN | 14GB (8GB LoRA) | No metallic artifacts, native 48kHz |

**Key Architectural Differences:**

- **v1/v2**: Use `SynthesizerTrn` class with direct VQ decoding to waveform
- **v2Pro/Plus**: Add speaker verification embeddings (`eres2netv2w24s4ep4.ckpt`) for enhanced similarity
- **v3**: Introduce `SynthesizerTrnV3` with CFM (Conditional Flow Matching) and BigVGAN vocoder
- **v4**: Use `SynthesizerTrnV4` with improved HiFiGAN vocoder for 48kHz native output

**Sources:** [README.md:293-367](), [docs/cn/README.md:281-356](), [GPT_SoVITS/module/models.py:1-50](), [GPT_SoVITS/module/models_v3.py:1-50]()

## User Interfaces

GPT-SoVITS provides multiple entry points for different use cases:

```mermaid
graph TB
    subgraph "Interactive Interfaces"
        MainUI["webui.py<br/>Gradio App<br/>Training + Inference + Tools"]
        InferUI["inference_webui.py<br/>Fast Inference UI<br/>TTS Generation Only"]
    end
    
    subgraph "Programmatic Interfaces"
        APIV1["api.py<br/>Legacy API<br/>Basic Endpoints"]
        APIV2["api_v2.py<br/>FastAPI<br/>Streaming Support"]
    end
    
    subgraph "Batch Processing"
        BatchInfer["batch_inference.py<br/>Multi-text Processing"]
        Scripts["CLI Scripts<br/>tools/ directory"]
    end
    
    MainUI -->|"Launches"| InferUI
    MainUI -->|"process_text()"| APIV2
    InferUI -->|"Uses"| APIV2
    APIV1 -.->|"Deprecated"| APIV2
```

**Interface Comparison:**

| Interface | File | Port | Purpose | Key Features |
|-----------|------|------|---------|--------------|
| Main WebUI | `webui.py` | 9874 | Complete workflow | UVR5, ASR, training, inference |
| Inference WebUI | `inference_webui.py` | 9872 | TTS only | Model loading, parameter tuning |
| Fast Inference | `inference_webui_fast.py` | 9872 | Optimized TTS | Parallel processing support |
| REST API v1 | `api.py` | 9880 | Basic HTTP | Simple text-to-speech |
| REST API v2 | `api_v2.py` | 9880 | FastAPI | Streaming, async, JSON schema |
| Batch CLI | `batch_inference.py` | - | Bulk processing | Multiple texts, automated |

**Sources:** [webui.py:1-100](), [GPT_SoVITS/inference_webui.py:1-50](), [api.py:1-50](), [api_v2.py:1-100]()

## Data Processing Pipeline

### Training Data Preparation

GPT-SoVITS requires three types of features extracted from training audio:

```mermaid
graph LR
    RawData["Raw Audio + Text<br/>inp_wav_dir/<br/>inp_text.list"]
    
    subgraph "Stage 1: Feature Extraction"
        S1A["1-get-text.py<br/>extract_bert_feature<br/>→ 2-name2text.txt<br/>→ 3-bert/*.pt"]
        S1B["2-get-hubert-wav32k.py<br/>process_one_audio<br/>→ 4-cnhubert/*.pt<br/>→ 5-wav32k/*.wav"]
        S1C["3-get-semantic.py<br/>extract_semantic<br/>→ 6-name2semantic.tsv"]
    end
    
    subgraph "Stage 2: Model Training"
        S2GPT["s1_train.py<br/>Text2SemanticLightningModule<br/>→ GPT_weights_v*/*.ckpt"]
        S2SoVITS["s2_train.py<br/>s2_train_v3_lora.py<br/>→ SoVITS_weights_v*/*.pth"]
    end
    
    RawData --> S1A
    RawData --> S1B
    S1B --> S1C
    
    S1A --> S2GPT
    S1C --> S2GPT
    
    S1A --> S2SoVITS
    S1B --> S2SoVITS
    
    S2GPT --> Trained["Custom Models<br/>Ready for Inference"]
    S2SoVITS --> Trained
```

**Feature Files Structure:**

| File/Directory | Content | Dimensions | Source |
|----------------|---------|------------|--------|
| `2-name2text.txt` | Phoneme sequences, word2ph | Text | BERT model |
| `3-bert/*.pt` | Contextual embeddings | [seq_len, 1024] | chinese-roberta-wwm-ext |
| `4-cnhubert/*.pt` | SSL features | [frames, 768] | CNHubert model |
| `5-wav32k/*.wav` | Resampled audio | 32kHz | Audio resampling |
| `5.1-sv/*.pt` | Speaker embeddings | [20480] | eres2netv2 (v2Pro only) |
| `6-name2semantic.tsv` | Semantic token IDs | Discrete codes | Pretrained SoVITS-G |

**Sources:** [GPT_SoVITS/prepare_datasets/1-get-text.py:1-50](), [GPT_SoVITS/prepare_datasets/2-get-hubert-wav32k.py:1-50](), [GPT_SoVITS/prepare_datasets/3-get-semantic.py:1-50]()

### Inference Workflow

```mermaid
graph TB
    Input["User Input<br/>text + ref_wav + ref_text"]
    
    subgraph "Reference Processing"
        LoadRef["load_audio<br/>→ 16kHz"]
        ExtractSSL["get_spepc<br/>CNHubert<br/>→ SSL features"]
        VQEncode["vq_model.extract_latent<br/>→ prompt_semantic"]
        STFTRef["STFT<br/>→ refer_spec"]
    end
    
    subgraph "Text Processing"
        Segment["LangSegment<br/>split_by_language"]
        Normalize["TextNormalizer<br/>number_to_text"]
        G2P["g2p functions<br/>→ phonemes"]
        BERTEmb["get_bert_feature<br/>→ bert_features"]
    end
    
    subgraph "Semantic Generation"
        GPTInfer["t2s_model.inference<br/>Autoregressive<br/>→ pred_semantic"]
    end
    
    subgraph "Audio Synthesis"
        VersionSwitch{Model<br/>Version?}
        V1V2Decode["vq_model.decode<br/>Direct to waveform<br/>32kHz"]
        V2ProDecode["vq_model.decode<br/>+ SV embedding<br/>32kHz"]
        V3Synth["SynthesizerTrnV3<br/>CFM + BigVGAN<br/>24kHz"]
        V4Synth["SynthesizerTrnV4<br/>CFM + HiFiGAN<br/>48kHz"]
    end
    
    Output["Audio Output<br/>WAV/OGG/AAC<br/>Streaming or Complete"]
    
    Input --> LoadRef
    Input --> Segment
    
    LoadRef --> ExtractSSL
    LoadRef --> STFTRef
    ExtractSSL --> VQEncode
    
    Segment --> Normalize
    Normalize --> G2P
    G2P --> BERTEmb
    
    VQEncode --> GPTInfer
    BERTEmb --> GPTInfer
    STFTRef --> V1V2Decode
    STFTRef --> V2ProDecode
    STFTRef --> V3Synth
    STFTRef --> V4Synth
    
    GPTInfer --> VersionSwitch
    
    VersionSwitch -->|v1/v2| V1V2Decode
    VersionSwitch -->|v2Pro/Plus| V2ProDecode
    VersionSwitch -->|v3| V3Synth
    VersionSwitch -->|v4| V4Synth
    
    V1V2Decode --> Output
    V2ProDecode --> Output
    V3Synth --> Output
    V4Synth --> Output
```

**Key Functions in Inference Flow:**

- **`TTS.get_tts_wav()`**: Main orchestrator function in [GPT_SoVITS/TTS.py:200-500]()
- **`load_audio()`**: Audio loading and resampling in [GPT_SoVITS/TTS.py:50-100]()
- **`get_spepc()`**: CNHubert SSL feature extraction in [GPT_SoVITS/TTS.py:100-150]()
- **`t2s_model.inference()`**: GPT semantic token generation in [GPT_SoVITS/AR/models/t2s_lightning_module.py:150-300]()
- **`vq_model.decode()`**: VQ-VAE decoding for v1/v2 in [GPT_SoVITS/module/models.py:300-400]()

**Sources:** [GPT_SoVITS/TTS.py:1-700](), [GPT_SoVITS/AR/models/t2s_lightning_module.py:1-400]()

## Hardware and Deployment

### Configuration Management

The `config.py` module handles hardware detection and device assignment:

```mermaid
graph TB
    ConfigInit["config.py<br/>Module Load"]
    
    subgraph "Device Detection"
        CheckCUDA["torch.cuda.is_available<br/>CUDA Detection"]
        CheckMPS["torch.backends.mps.is_available<br/>Mac Silicon Detection"]
        CheckFP16["Check GPU Compute Capability<br/>16-series GPU Detection"]
    end
    
    subgraph "Device Assignment"
        SetDevice["Set device variable<br/>cuda/cpu/mps"]
        SetPrecision["Set is_half<br/>FP16 or FP32"]
        SetNThreads["Set n_cpu<br/>CPU thread count"]
    end
    
    subgraph "Path Configuration"
        PretrainedPaths["pretrained_<model>_path<br/>Pretrained model locations"]
        ExpPaths["exp_root, logs_root<br/>Training output paths"]
    end
    
    ConfigInit --> CheckCUDA
    ConfigInit --> CheckMPS
    CheckCUDA --> CheckFP16
    
    CheckCUDA --> SetDevice
    CheckMPS --> SetDevice
    CheckFP16 --> SetPrecision
    
    SetDevice --> SetNThreads
    SetPrecision --> PretrainedPaths
    SetNThreads --> ExpPaths
```

**Device Selection Logic:**

| Condition | Device | Precision | Notes |
|-----------|--------|-----------|-------|
| CUDA available + supported GPU | `cuda` | `fp16` | RTX 30/40 series, A100, etc. |
| CUDA available + 16-series GPU | `cuda` | `fp32` | GTX 1650/1660 lack tensor cores |
| MPS available (Mac) | `cpu` | `fp32` | CPU faster than MPS for inference |
| CPU only | `cpu` | `fp32` | Slower but functional |

**Sources:** [config.py:1-100](), [GPT_SoVITS/TTS.py:1-50]()

### Model File Organization

```mermaid
graph TB
    subgraph "Pretrained Models"
        PreBase["GPT_SoVITS/pretrained_models/"]
        
        V1Weights["gsv-v1-pretrained/<br/>s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt<br/>s2G488k.pth"]
        V2Weights["gsv-v2final-pretrained/<br/>s1bert25hz-5kh-longer-epoch=12e-step=369668.ckpt<br/>s2G2333k.pth"]
        V3Weights["s1v3.ckpt<br/>s2Gv3.pth<br/>models--nvidia--bigvgan_v2_24khz_100band_256x/"]
        V4Weights["gsv-v4-pretrained/<br/>s2v4.pth<br/>vocoder.pth"]
        V2ProWeights["v2Pro/<br/>s2Dv2Pro.pth, s2Gv2Pro.pth<br/>s2Dv2ProPlus.pth, s2Gv2ProPlus.pth<br/>sv/pretrained_eres2netv2w24s4ep4.ckpt"]
        
        PreBase --> V1Weights
        PreBase --> V2Weights
        PreBase --> V3Weights
        PreBase --> V4Weights
        PreBase --> V2ProWeights
    end
    
    subgraph "User-Trained Models"
        GPTDir["GPT_weights_v1/<br/>GPT_weights_v2/<br/>GPT_weights_v3/<br/>GPT_weights_v4/<br/>exp_name-e{epoch}.ckpt"]
        
        SoVITSDir["SoVITS_weights_v1/<br/>SoVITS_weights_v2/<br/>SoVITS_weights_v3/<br/>SoVITS_weights_v4/<br/>exp_name_e{epoch}_s{step}.pth"]
    end
```

**Model Loading Priority:**
1. User-specified custom model paths (via UI or API)
2. Latest checkpoint in version-specific weight directories
3. Pretrained base models in `GPT_SoVITS/pretrained_models/`

**Version Detection:** Model version is automatically detected from checkpoint metadata or file characteristics via [GPT_SoVITS/inference_webui.py:100-200]() using checksums and header inspection.

**Sources:** [config.py:20-80](), [GPT_SoVITS/inference_webui.py:50-150](), [tools/i18n/utils.py:1-50]()

## Supporting Systems

### Audio Processing Tools

GPT-SoVITS integrates several audio preprocessing tools accessible via the main WebUI:

| Tool | File | Function | Purpose |
|------|------|----------|---------|
| UVR5 | `tools/uvr5/webui.py` | Vocal separation | Remove BGM, reverb, echo |
| Audio Slicer | `tools/slice_audio.py` | Silence-based segmentation | Split long audio into training chunks |
| Denoiser | `tools/cmd-denoise.py` | Noise reduction | 16kHz denoising for noisy datasets |
| ASR Tools | `tools/asr/` | Speech recognition | Auto-generate transcriptions |

**Sources:** [tools/uvr5/webui.py:1-50](), [tools/slice_audio.py:1-100]()

### Text Processing Modules

Multi-language text processing is handled by dedicated modules:

```mermaid
graph LR
    Input["Raw Text"]
    
    subgraph "GPT_SoVITS/text/"
        LangSegment["LangSegment<br/>split-lang library<br/>Language detection"]
        Cleaner["TextCleaner<br/>chinese.py, japanese.py<br/>Text normalization"]
        G2P["G2P Modules<br/>g2p_en, pyopenjtalk<br/>g2pk2, ToJyutping"]
        BERTProc["BERT Processing<br/>chinese_bert.py<br/>Feature extraction"]
    end
    
    Input --> LangSegment
    LangSegment --> Cleaner
    Cleaner --> G2P
    G2P --> BERTProc
    BERTProc --> Output["Phonemes + Features"]
```

**Supported Languages:**

| Language | G2P Module | BERT Model | Text Normalizer |
|----------|-----------|------------|-----------------|
| Chinese (zh) | `pypinyin`, `g2pW` | `chinese-roberta-wwm-ext` | `GPT_SoVITS/text/chinese.py` |
| English (en) | `g2p_en` | None | Basic rules |
| Japanese (ja) | `pyopenjtalk` | None | `GPT_SoVITS/text/japanese.py` |
| Korean (ko) | `g2pk2` | None | Basic rules |
| Cantonese (yue) | `ToJyutping` | Same as Chinese | Chinese normalizer |

**Sources:** [GPT_SoVITS/text/cleaner.py:1-100](), [GPT_SoVITS/text/chinese.py:1-50]()

## Key Design Patterns

### Separation of Concerns

GPT-SoVITS maintains clear boundaries between subsystems:

1. **Model Architecture** (`GPT_SoVITS/module/`, `GPT_SoVITS/AR/`): Neural network definitions
2. **Training Logic** (`GPT_SoVITS/s1_train.py`, `s2_train*.py`): PyTorch Lightning trainers
3. **Inference Orchestration** (`GPT_SoVITS/TTS.py`): End-to-end generation pipeline
4. **User Interfaces** (`webui.py`, `api_v2.py`): Request handling and response formatting
5. **Data Processing** (`GPT_SoVITS/prepare_datasets/`, `tools/`): Feature extraction utilities

### Configuration-Driven Behavior

Model behavior is controlled through configuration files and environment detection:

- **Training Configs**: `GPT_SoVITS/configs/s1longer.yaml`, `s2*.json`
- **Runtime Config**: `config.py` auto-detects hardware and sets defaults
- **Version Switching**: WebUI allows dynamic version selection without code changes

### Extensibility Points

The system is designed for extension:

- **New Languages**: Add G2P module in `GPT_SoVITS/text/` and update language mappings
- **New Vocoders**: Implement vocoder interface in `GPT_SoVITS/module/`
- **Custom Frontends**: Override text processing in `TTS.py` pipeline
- **API Extensions**: Add FastAPI routes in `api_v2.py`

**Sources:** [GPT_SoVITS/TTS.py:1-50](), [GPT_SoVITS/configs/s1longer.yaml:1-30](), [GPT_SoVITS/configs/s2.json:1-20]()

---

This overview provides the foundation for understanding GPT-SoVITS. For deeper dives into specific subsystems, refer to the linked pages in the table of contents.

---

