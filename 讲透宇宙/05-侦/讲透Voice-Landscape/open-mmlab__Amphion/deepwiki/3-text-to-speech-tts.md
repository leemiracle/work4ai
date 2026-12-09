<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 3 Text-to-Speech (TTS) · fetched 2026-12-09 -->

# Text-to-Speech (TTS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/tts/README.md](egs/tts/README.md)
- [models/codec/dualcodec/Dockerfile](models/codec/dualcodec/Dockerfile)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This document provides an overview of the Text-to-Speech (TTS) capabilities in Amphion. TTS systems convert written text into natural-sounding speech audio. Amphion supports multiple TTS model architectures, ranging from classical non-autoregressive models to modern zero-shot approaches using neural codecs and diffusion models.

For detailed documentation on specific models:
- MaskGCT: See [MaskGCT](#3.1)
- VALL-E and VALL-E V2: See [VALL-E and VALL-E V2](#3.2)
- VITS: See [VITS](#3.3)
- FastSpeech2, Jets, NaturalSpeech2, Vevo-TTS: See [Other TTS Models](#3.4)

For information on voice conversion (VC) or singing voice conversion (SVC), see [Voice Conversion (VC)](#4) and [Singing Voice Conversion (SVC)](#5).

Sources: [README.md:1-212](), [egs/tts/README.md:1-14]()

## Supported Models

Amphion implements eight distinct TTS architectures, each with different strengths and use cases. The following table summarizes the key characteristics:

| Model | Type | Key Features | Code Reference |
|-------|------|--------------|----------------|
| **MaskGCT** | Non-autoregressive (mask-based) | No alignment needed, two-stage (T2S + S2A), SOTA zero-shot | [models/tts/maskgct/]()|
| **VALL-E / VALL-E V2** | Autoregressive + Non-autoregressive | Codec LM, zero-shot, two-stage (AR + NAR) | [egs/tts/VALLE/]() |
| **VITS** | End-to-end VAE+GAN | Direct waveform generation, no vocoder needed | [egs/tts/VITS/]() |
| **Vevo-TTS** | Autoregressive + Flow-matching | Zero-shot, controllable timbre and style, dual transformers | [models/vc/vevo/]() |
| **FastSpeech2** | Non-autoregressive (duration-based) | Feed-forward Transformer, duration prediction | [egs/tts/FastSpeech2/]() |
| **Jets** | End-to-end (joint training) | FastSpeech2 + HiFi-GAN with alignment module | [egs/tts/Jets/]() |
| **NaturalSpeech2** | Latent diffusion | Natural-sounding, under development | [egs/tts/NaturalSpeech2/]() |
| **DualCodec-VALLE** | Codec LM (low frame rate) | 12.5Hz tokens, super fast generation | [models/codec/dualcodec/]() |

Sources: [README.md:59-67](), [egs/tts/README.md:6-11]()

## Architecture Patterns

### Model Architecture Organization

```mermaid
graph TB
    subgraph NonAR["Non-Autoregressive Models"]
        FS2["FastSpeech2<br/>egs/tts/FastSpeech2/<br/>Duration prediction"]
        MaskGCT["MaskGCT<br/>models/tts/maskgct/<br/>Mask-and-predict"]
    end
    
    subgraph AR["Autoregressive Models"]
        VALLE["VALL-E<br/>egs/tts/VALLE/<br/>AR stage: Semantic tokens"]
        VevoTTS["Vevo-TTS<br/>models/vc/vevo/<br/>T2SLlama: 780M params"]
    end
    
    subgraph NAR["Non-AR Refinement"]
        VALLE_NAR["VALL-E NAR stage<br/>Acoustic tokens"]
        VevoFM["Vevo Flow-matching<br/>DiffLlama: 350M params"]
    end
    
    subgraph EndToEnd["End-to-End Models"]
        VITS["VITS<br/>egs/tts/VITS/<br/>VAE + Flow + GAN"]
        Jets["Jets<br/>egs/tts/Jets/<br/>FS2 + HiFi-GAN"]
    end
    
    subgraph Diffusion["Diffusion Models"]
        NS2["NaturalSpeech2<br/>egs/tts/NaturalSpeech2/<br/>Latent diffusion"]
    end
    
    VALLE -->|"Semantic codes"| VALLE_NAR
    VevoTTS -->|"Content-style tokens"| VevoFM
    
    FS2 -->|"Mel-spectrogram"| Vocoder["Vocoder Layer<br/>BigVGAN/HiFi-GAN/Vocos"]
    MaskGCT -->|"Acoustic tokens → Mel"| Vocoder
    VALLE_NAR -->|"Audio codes → Mel"| Vocoder
    VevoFM -->|"Mel-spectrogram"| Vocoder
    NS2 -->|"Mel-spectrogram"| Vocoder
    
    VITS -->|"Direct waveform"| Output["Audio Output"]
    Jets -->|"Direct waveform"| Output
    Vocoder -->|"Waveform"| Output
```

**Architecture Patterns in TTS Models**

This diagram illustrates how Amphion's TTS models are organized by architectural approach. Non-autoregressive models (FastSpeech2, MaskGCT) generate representations in parallel, while autoregressive models (VALL-E, Vevo-TTS) generate sequentially. Two-stage models combine AR for coarse prediction with non-AR refinement. End-to-end models (VITS, Jets) generate waveforms directly without separate vocoding.

Sources: [README.md:59-67]()

### Two-Stage Generation Pipeline

Several modern TTS models employ a two-stage generation approach:

1. **Text-to-Semantic (T2S)**: Converts text/phonemes to semantic or content representations
2. **Semantic-to-Acoustic (S2A)**: Converts semantic representations to acoustic features (mel-spectrograms)

```mermaid
graph LR
    Input["Text Input<br/>'Hello world'"]
    
    subgraph Stage1["Stage 1: Text-to-Semantic (T2S)"]
        Phone["Phoneme Sequence<br/>phonemizer"]
        T2S["T2S Model<br/>AR Transformer"]
        Semantic["Semantic Tokens<br/>Content/Content-Style"]
    end
    
    subgraph Stage2["Stage 2: Semantic-to-Acoustic (S2A)"]
        S2A["S2A Model<br/>Flow-matching/NAR"]
        Acoustic["Acoustic Features<br/>Mel-spectrogram"]
    end
    
    Vocoder["Vocoder<br/>models/vocoder/"]
    Output["Audio Waveform"]
    
    Input --> Phone
    Phone --> T2S
    T2S --> Semantic
    Semantic --> S2A
    S2A --> Acoustic
    Acoustic --> Vocoder
    Vocoder --> Output
    
    RefAudio["Reference Audio<br/>(Zero-shot)"]
    RefAudio -.->|"Speaker/Style embedding"| S2A
```

**Two-Stage TTS Generation Pipeline**

Models like MaskGCT, VALL-E, and Vevo-TTS use this two-stage approach for better controllability and quality. The T2S stage handles linguistic content while the S2A stage handles acoustic details and speaker characteristics.

Sources: [README.md:65-67]()

## Components and Dependencies

### Neural Audio Codecs and Tokenizers

TTS models in Amphion rely on various tokenization strategies to convert continuous audio into discrete representations:

```mermaid
graph TB
    subgraph AudioInput["Audio Input"]
        Waveform["Speech Waveform<br/>24kHz sampling rate"]
    end
    
    subgraph Extractors["Feature Extractors"]
        W2V["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0<br/>Self-supervised features"]
        Whisper["Whisper<br/>whisper-large-v2<br/>ASR features"]
    end
    
    subgraph Tokenizers["Neural Tokenizers"]
        DualCodec["DualCodec<br/>models/codec/dualcodec/<br/>Semantic: 16384 vocab<br/>Acoustic: 8-12 RVQ<br/>12.5Hz or 25Hz"]
        ContentTok["Content Tokenizer<br/>models/vc/vevo/<br/>Vocab: 32<br/>High-level content"]
        ContentStyleTok["Content-Style Tokenizer<br/>models/vc/vevo/<br/>Vocab: 8192<br/>Content + style"]
    end
    
    subgraph TTSModels["TTS Models"]
        VALLE["VALL-E<br/>Uses DualCodec tokens"]
        MaskGCT["MaskGCT<br/>Uses acoustic tokens"]
        VevoTTS["Vevo-TTS<br/>Uses Content + Content-Style"]
    end
    
    Waveform --> W2V
    Waveform --> Whisper
    
    W2V --> DualCodec
    W2V --> ContentTok
    W2V --> ContentStyleTok
    
    Whisper --> ContentTok
    
    DualCodec -->|"Discrete codes"| VALLE
    DualCodec -->|"Acoustic tokens"| MaskGCT
    ContentTok -->|"32-vocab tokens"| VevoTTS
    ContentStyleTok -->|"8192-vocab tokens"| VevoTTS
```

**Neural Audio Codec Dependencies for TTS**

This diagram shows how different TTS models depend on specific neural audio codecs. DualCodec provides dual-path encoding for VALL-E, while Vevo models use specialized tokenizers with different vocabulary sizes for different levels of information.

Sources: [README.md:78-80](), [models/codec/dualcodec/README.md:1-1]()

### Vocoder Integration

All non-end-to-end TTS models require a vocoder to convert mel-spectrograms to waveforms:

| Vocoder | Type | Use Cases | Implementation |
|---------|------|-----------|----------------|
| **BigVGAN** | GAN-based | High fidelity, general purpose | [egs/vocoder/gan/bigvgan/]() |
| **HiFi-GAN** | GAN-based | Fast, widely used | [egs/vocoder/gan/hifigan/]() |
| **Vocos** | GAN-based | Vevo family default | [egs/vocoder/vocos/]() |
| **WaveGlow** | Flow-based | Invertible, deterministic | [egs/vocoder/flow/waveglow/]() |
| **NSF-HiFiGAN** | GAN-based | Source-filter theory | [egs/vocoder/gan/nsf_hifigan/]() |

Sources: [README.md:96-102]()

## Workflow Overview

### Data Preparation

TTS training relies on the Emilia dataset and preprocessing pipeline:

```mermaid
graph LR
    Raw["Raw Audio<br/>Video platforms"]
    
    subgraph EmiliaPipe["Emilia-Pipe<br/>preprocessors/Emilia/"]
        S0["Standardization<br/>24kHz, mono"]
        S1["Source Separation<br/>Remove BGM"]
        S2["Diarization<br/>Single speaker"]
        S3["VAD<br/>3-30s segments"]
        S4["ASR<br/>WhisperX"]
        S5["Filtering<br/>DNSMOS"]
    end
    
    Emilia["Emilia Dataset<br/>215.6k hours<br/>6 languages"]
    
    Features["Feature Extraction<br/>processors/acoustic_extractor.py<br/>processors/audio_features_extractor.py"]
    
    Processed["Processed Features<br/>processed_dir/<dataset>/<br/>mel/, f0/, energy/"]
    
    Raw --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> Emilia
    Emilia --> Features
    Features --> Processed
```

**TTS Data Preparation Pipeline**

Sources: [preprocessors/Emilia/README.md:52-61](), [README.md:118-119]()

### Training Workflow

```mermaid
graph TB
    Config["Configuration<br/>exp_config.json<br/>Model hyperparameters"]
    
    Dataset["TTSDataset<br/>models/base/base_dataset.py<br/>Dynamic batching<br/>Lazy loading"]
    
    Trainer["TTSTrainer<br/>models/tts/base/tts_trainer.py<br/>OR VALLETrainer<br/>models/tts/valle/valle_trainer.py"]
    
    Components["Training Components"]
    
    subgraph TrainingLoop["Training Loop"]
        Optimizer["Optimizers<br/>ScaledAdam, AdamW<br/>optimizers/"]
        Scheduler["Schedulers<br/>Eden, Noam<br/>schedulers/"]
        Accelerator["HF Accelerate<br/>Multi-GPU support"]
    end
    
    Checkpoint["Model Checkpoints<br/>log_dir/exp_name/checkpoint/<br/>epoch-*.pt"]
    
    TensorBoard["TensorBoard Logs<br/>Training metrics<br/>Loss curves"]
    
    Config --> Trainer
    Dataset --> Trainer
    Trainer --> Components
    Components --> Optimizer
    Components --> Scheduler
    Components --> Accelerator
    
    Trainer --> Checkpoint
    Trainer --> TensorBoard
```

**TTS Training Workflow Architecture**

The training workflow uses hierarchical configuration files, specialized trainer classes for different model types (TTSTrainer for standard models, VALLETrainer for codec-based models), and HuggingFace Accelerate for distributed training across multiple GPUs.

Sources: [README.md:127-171]()

### Inference Pipeline

```mermaid
graph TB
    Input["Input"]
    
    subgraph InputTypes["Input Types"]
        Text["Text<br/>'Hello world'"]
        RefAudio["Reference Audio<br/>Speaker/Style"]
    end
    
    subgraph InferenceScript["Inference Scripts"]
        TTSInfer["bins/tts/inference.py<br/>Standard TTS"]
        VALLEInfer["egs/tts/VALLE/inference.py<br/>VALL-E specific"]
        MaskGCTInfer["models/tts/maskgct/infer_maskgct.py<br/>MaskGCT specific"]
        VevoInfer["models/vc/vevo/infer_vevo_tts.py<br/>Vevo-TTS specific"]
    end
    
    subgraph Processing["Audio Processing"]
        Phonemizer["phonemizer<br/>Text → Phonemes"]
        FeatureExt["Feature Extraction<br/>F0, Energy, Mel"]
        Segmentation["Segmentation<br/>Handle long inputs"]
    end
    
    subgraph Generation["Generation"]
        ModelLoad["Load Model<br/>From checkpoint"]
        T2S["T2S Stage<br/>(if applicable)"]
        S2A["S2A Stage<br/>(if applicable)"]
        Vocoder["Vocoder<br/>Mel → Waveform"]
    end
    
    Output["Generated Audio<br/>output_dir/*.wav"]
    
    Input --> Text
    Input --> RefAudio
    
    Text --> Phonemizer
    RefAudio --> FeatureExt
    
    Phonemizer --> ModelLoad
    FeatureExt --> ModelLoad
    
    ModelLoad --> T2S
    T2S --> S2A
    S2A --> Vocoder
    
    Vocoder --> Output
```

**TTS Inference Pipeline**

Different TTS models have specialized inference scripts but follow a common pattern: text preprocessing, model loading, generation (potentially multi-stage), and vocoding. Zero-shot models additionally process reference audio to extract speaker/style embeddings.

Sources: [README.md:160-171]()

## Training Entry Points

The following scripts serve as entry points for training different TTS models:

| Script | Purpose | Model Type |
|--------|---------|------------|
| [bins/tts/preprocess.py]() | Feature extraction and preprocessing | All models |
| [bins/tts/train.py]() | Standard TTS training | FastSpeech2, Jets, NS2 |
| [egs/tts/VALLE/run.sh]() | VALL-E training pipeline | VALL-E |
| [models/tts/maskgct/train_maskgct.sh]() | MaskGCT training | MaskGCT |
| [models/vc/vevo/README.md]() | Vevo-TTS training recipe | Vevo-TTS |

Sources: [README.md:162-164]()

## Evaluation

TTS model quality is evaluated using multiple metrics across different aspects:

**F0 Modeling**: F0 Pearson Coefficients (fpc), F0 Root Mean Square Error (f0rmse), Voiced/Unvoiced F1 Score (v_uv_f1)

**Energy Modeling**: Energy Root Mean Square Error (energy_rmse), Energy Pearson Coefficients (energy_pc)

**Intelligibility**: Word Error Rate (WER), Character Error Rate (CER) calculated using Whisper

**Spectrogram Distortion**: Mel Cepstral Distortion (MCD), Perceptual Evaluation of Speech Quality (PESQ), Fréchet Audio Distance (FAD), Short Time Objective Intelligibility (STOI)

**Speaker Similarity**: Cosine similarity calculated using RawNet3, WavLM, or Resemblyzer embeddings

Evaluation is performed using [egs/metrics/README.md]() and [bins/calc_metrics.py](). For detailed documentation, see [Evaluation and Metrics](#9).

Sources: [README.md:103-114]()

## Model Comparison

The following table provides guidance on model selection:

| Use Case | Recommended Model | Reason |
|----------|-------------------|--------|
| Zero-shot TTS (SOTA) | MaskGCT | No alignment needed, best zero-shot performance |
| Zero-shot with style control | Vevo-TTS | Controllable timbre and style, dual-stage |
| Fast inference | DualCodec-VALLE | 12.5Hz tokens, super fast generation |
| End-to-end (no vocoder) | VITS | Direct waveform, single-stage |
| Classical approach | FastSpeech2 | Well-established, reliable |
| Research/Development | NaturalSpeech2 | Latest diffusion-based approach |

Sources: [README.md:59-67]()

## Code Organization

TTS-related code is organized as follows:

```
Amphion/
├── models/
│   ├── tts/
│   │   ├── base/
│   │   │   ├── base_tts_dataset.py       # Base dataset class
│   │   │   ├── tts_trainer.py            # Base trainer class
│   │   │   └── tts_inferece.py           # Base inference
│   │   ├── maskgct/                      # MaskGCT implementation
│   │   ├── valle/                        # VALL-E implementation
│   │   │   └── valle_trainer.py          # VALL-E specific trainer
│   │   └── ...
│   ├── vc/vevo/                          # Vevo (includes TTS)
│   └── codec/dualcodec/                  # DualCodec tokenizer
├── egs/
│   └── tts/
│       ├── FastSpeech2/
│       ├── VITS/
│       ├── VALLE/
│       ├── NaturalSpeech2/
│       ├── Jets/
│       └── README.md                     # TTS recipe overview
├── bins/
│   └── tts/
│       ├── preprocess.py                 # Preprocessing script
│       ├── train.py                      # Training script
│       └── inference.py                  # Inference script
└── preprocessors/
    └── Emilia/                           # Emilia dataset preprocessing
```

Sources: [egs/tts/README.md:1-14]()

---

