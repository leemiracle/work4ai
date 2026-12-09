<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 4 Voice Conversion (VC) · fetched 2026-12-09 -->

# Voice Conversion (VC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [models/tts/debatts/try_inference_small_samples.py](models/tts/debatts/try_inference_small_samples.py)
- [models/tts/debatts/utils/g2p_new/cleaners.py](models/tts/debatts/utils/g2p_new/cleaners.py)
- [models/vc/.gitignore](models/vc/.gitignore)
- [models/vc/flow_matching_transformer/llama_nar.py](models/vc/flow_matching_transformer/llama_nar.py)
- [models/vc/vevo/README.md](models/vc/vevo/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



Voice Conversion (VC) is the task of converting a source speaker's voice to sound like a target speaker while preserving linguistic content. Amphion provides multiple VC models capable of zero-shot timbre transformation, style control, and noise-robust conversion.

This page covers voice conversion models and their architectures. For Singing Voice Conversion (SVC), which handles musical voice transformation, see [Singing Voice Conversion](#5). For text-driven speech generation, see [Text-to-Speech](#3). For accent transformation specifically, see the Vevo-Style variant described in section 4.1.

**Sources:** [README.md:69-76](), [models/vc/vevo/README.md:1-23]()

## Supported Voice Conversion Models

Amphion supports three distinct VC approaches, each addressing different conversion scenarios:

| Model | Type | Key Features | Pre-trained Data |
|-------|------|--------------|------------------|
| **Vevo-Timbre** | Style-preserved VC | Zero-shot timbre conversion with style preservation | Emilia 101k hours |
| **Vevo-Voice** | Style-converted VC | Full voice conversion including style transfer | Emilia 101k hours |
| **Vevo-Style** | Accent/Style conversion | Zero-shot accent and emotion conversion | Emilia 101k hours |
| **FACodec** | Attribute factorization | Subspace decomposition for prosody/timbre/content | NaturalSpeech3 training |
| **Noro** | Noise-robust VC | Dual-branch encoding for noisy reference speech | Custom training |

**Sources:** [README.md:69-76](), [models/vc/vevo/README.md:15-22]()

## Vevo Architecture Overview

The Vevo framework uses a hierarchical two-stage generation process with self-supervised tokenization. The architecture separates voice into multiple disentangled representations for controllable generation.

```mermaid
graph TB
    subgraph Input["Input Audio Processing"]
        SrcAudio["Source Audio<br/>(16kHz)"]
        RefAudio["Reference Audio<br/>(Timbre/Style)"]
    end
    
    subgraph Tokenizers["Neural Tokenization Layer"]
        CT["Content Tokenizer<br/>models/codec/vevo/fvq32<br/>Vocab=32, 12.5Hz"]
        CST["Content-Style Tokenizer<br/>models/codec/vevo/fvq8192<br/>Vocab=8192, 12.5Hz"]
        W2VBERT["W2V-BERT-2.0<br/>Layer 17 features<br/>Mean/Std normalization"]
    end
    
    subgraph Stage1["Stage 1: Text2Semantic (T2S)"]
        ARModel["Auto-regressive Transformer<br/>models/tts/text2semantic/t2s_model.py<br/>T2SLlama class<br/>780M parameters"]
        PhoneInput["Phone Sequence<br/>(from text/ASR)"]
        SemTokens["Content/Content-Style Tokens<br/>Semantic representation"]
    end
    
    subgraph Stage2["Stage 2: Semantic2Acoustic (S2A)"]
        FMModel["Flow-matching Transformer<br/>models/vc/flow_matching_transformer/<br/>DiffLlama class<br/>350M parameters"]
        MelSpec["Mel-Spectrogram<br/>100-dim, 22kHz"]
    end
    
    subgraph Vocoder["Vocoder Layer"]
        VocosModel["Vocos Vocoder<br/>egs/vocoder/vocos/<br/>Unified speech+singing"]
        OutputAudio["Generated Audio<br/>24kHz waveform"]
    end
    
    SrcAudio --> W2VBERT
    RefAudio --> W2VBERT
    
    W2VBERT -->|Extract Layer 17| CT
    W2VBERT -->|Extract Layer 17| CST
    
    CT -->|32 discrete codes| ARModel
    CST -->|8192 discrete codes| ARModel
    PhoneInput --> ARModel
    
    ARModel -->|Predict tokens| SemTokens
    
    SemTokens --> FMModel
    CST -.->|Reference style| FMModel
    
    FMModel -->|Flow-matching<br/>Non-autoregressive| MelSpec
    
    MelSpec --> VocosModel
    VocosModel --> OutputAudio
    
    RefAudio -.->|Timbre/Style<br/>conditioning| FMModel
```

**Diagram: Vevo Two-Stage Generation Architecture**

The architecture consists of four main components:

1. **Neural Tokenization**: W2V-BERT features are quantized into discrete tokens at two granularities
2. **Auto-regressive Stage (T2S)**: Predicts semantic tokens from phoneme sequences
3. **Flow-matching Stage (S2A)**: Generates mel-spectrograms from semantic tokens
4. **Vocoder**: Converts mel-spectrograms to audio waveforms

**Sources:** [models/vc/vevo/README.md:7-22](), [models/svc/vevosing/README.md:7-26](), Diagram 2 and Diagram 5 from high-level diagrams

## Tokenizer Design

The Vevo framework employs two specialized tokenizers that extract disentangled speech representations from W2V-BERT features.

### Content Tokenizer

The Content Tokenizer extracts high-level semantic content information:

- **Vocabulary Size**: 32
- **Frame Rate**: 12.5 Hz (80ms per frame)
- **Bit Rate**: 50 bps (bits per second)
- **Architecture**: Single-codebook VQ-VAE with RepCodec
- **Purpose**: Captures linguistic content with minimal style information

**Configuration**: [egs/codec/vevo/fvq32.json]()  
**Training Script**: [egs/codec/vevo/fvq32.sh]()

### Content-Style Tokenizer

The Content-Style Tokenizer captures fine-grained content with style details:

- **Vocabulary Size**: 8192
- **Frame Rate**: 12.5 Hz (80ms per frame)  
- **Bit Rate**: 162.5 bps
- **Architecture**: Single-codebook VQ-VAE with RepCodec
- **Purpose**: Preserves content, prosody, and style information

**Configuration**: [egs/codec/vevo/fvq8192.json:122-132]()  
**Training Script**: [egs/codec/vevo/fvq8192.sh]()

Both tokenizers use W2V-BERT layer 17 features as input, normalized by mean and standard deviation computed on the training data.

```mermaid
graph LR
    subgraph Feature["W2V-BERT Feature Extraction"]
        Audio["Input Audio<br/>16kHz"]
        W2V["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0"]
        Layer17["Layer 17 Features<br/>(B, T, 1024)"]
        Norm["Mean/Std<br/>Normalization"]
    end
    
    subgraph CT_Path["Content Tokenizer Path"]
        CT_Encoder["RepCodec Encoder<br/>Vocos-based CNN"]
        CT_VQ["Vector Quantizer<br/>Codebook=32"]
        CT_Decoder["RepCodec Decoder<br/>Vocos-based"]
        CT_Tokens["Content Tokens<br/>Shape: (B, T)"]
    end
    
    subgraph CST_Path["Content-Style Tokenizer Path"]
        CST_Encoder["RepCodec Encoder<br/>Vocos-based CNN"]
        CST_VQ["Vector Quantizer<br/>Codebook=8192"]
        CST_Decoder["RepCodec Decoder<br/>Vocos-based"]
        CST_Tokens["Content-Style Tokens<br/>Shape: (B, T)"]
    end
    
    Audio --> W2V
    W2V --> Layer17
    Layer17 --> Norm
    
    Norm --> CT_Encoder
    CT_Encoder --> CT_VQ
    CT_VQ --> CT_Decoder
    CT_VQ --> CT_Tokens
    
    Norm --> CST_Encoder
    CST_Encoder --> CST_VQ
    CST_VQ --> CST_Decoder
    CST_VQ --> CST_Tokens
```

**Diagram: Tokenizer Architecture**

**Sources:** [models/vc/vevo/README.md:108-133](), [models/svc/vevosing/README.md:22-23](), [models/base/emilia_dataset.py:36-37]()

## Auto-regressive Transformer (T2S)

The T2S stage uses an auto-regressive transformer to predict content-style tokens from input phonemes and reference content tokens.

### Architecture Specifications

| Parameter | Value |
|-----------|-------|
| Model Class | `T2SLlama` |
| Hidden Size | 2048 |
| Intermediate Size | 8192 |
| Number of Layers | Variable (configurable) |
| Attention Heads | 16 |
| Parameter Count | ~780M |
| Input Vocabulary | 1024 (phonemes) |
| Output Vocabulary | 8192 (content-style tokens) |

### Special Token IDs

The model uses special tokens to demarcate different sequence regions:

```python
# From models/tts/text2semantic/t2s_model.py
pad_token_id = 9216
bos_target_id = 9217
eos_target_id = 9218
bos_phone_id = 9219
eos_phone_id = 9220
bos_prompt0_id = 9221  # For style reference
eos_prompt0_id = 9222
```

### Inference Process

The T2S model performs conditional generation:

1. **Input Construction**: Concatenate phoneme sequence with special tokens
2. **Prompt Conditioning**: Use reference audio's content-style tokens as prompt
3. **Auto-regressive Sampling**: Generate target tokens using top-k/top-p sampling
4. **Temperature Control**: Adjust randomness via temperature parameter

**Configuration**: [egs/vc/AutoregressiveTransformer/ar_conversion.json:139-163]()  
**Implementation**: [models/tts/text2semantic/t2s_model.py]()  
**Training Script**: [egs/vc/AutoregressiveTransformer/ar_conversion.sh]()

**Sources:** [models/vc/vevo/README.md:136-176](), [models/tts/debatts/try_inference_small_samples.py:54-72]()

## Flow-matching Transformer (S2A)

The S2A stage uses a non-autoregressive flow-matching transformer to generate mel-spectrograms from content-style tokens.

### Architecture Components

The flow-matching model is implemented as `DiffLlama` in [models/vc/flow_matching_transformer/llama_nar.py:127-397]():

| Component | Description |
|-----------|-------------|
| **Base Architecture** | Modified LlamaModel with adaptive normalization |
| **Hidden Size** | 1024 |
| **Number of Layers** | 16 |
| **Attention Heads** | 16 |
| **Parameter Count** | ~350M |
| **Input** | Content-style tokens (8192 vocab) |
| **Output** | Mel-spectrogram (100-dim) |

### Key Architectural Features

```mermaid
graph TB
    subgraph Input["Input Processing"]
        CSTokens["Content-Style Tokens<br/>from T2S stage"]
        DiffStep["Diffusion Step t<br/>Sinusoidal embedding"]
        Mel["Noisy Mel-Spectrogram<br/>x_t at step t"]
    end
    
    subgraph Conditioning["Conditioning Modules"]
        CondMLP["Condition MLP<br/>models/vc/flow_matching_transformer/<br/>llama_nar.py:166-169"]
        StepMLP["Diffusion Step MLP<br/>llama_nar.py:159-163"]
        MelMLP["Mel Input MLP<br/>llama_nar.py:171-175"]
    end
    
    subgraph Backbone["LlamaNAR Backbone"]
        Layer1["LlamaNARDecoderLayer 1<br/>Adaptive RMSNorm<br/>llama_nar.py:53-124"]
        Layer2["LlamaNARDecoderLayer 2<br/>..."]
        LayerN["LlamaNARDecoderLayer N<br/>Non-causal attention"]
        FinalNorm["LlamaAdaptiveRMSNorm<br/>llama_nar.py:32-50"]
    end
    
    subgraph Output["Output Processing"]
        OutMLP["Mel Output MLP<br/>llama_nar.py:177-181"]
        PredMel["Predicted Clean Mel<br/>x_0 or velocity v"]
    end
    
    CSTokens --> CondMLP
    DiffStep --> StepMLP
    Mel --> MelMLP
    
    CondMLP --> Layer1
    StepMLP -.->|Adaptive norm| Layer1
    MelMLP --> Layer1
    
    Layer1 --> Layer2
    Layer2 --> LayerN
    
    StepMLP -.->|Adaptive norm| FinalNorm
    LayerN --> FinalNorm
    
    FinalNorm --> OutMLP
    OutMLP --> PredMel
```

**Diagram: Flow-matching Transformer Architecture**

### Adaptive Layer Normalization

The model uses `LlamaAdaptiveRMSNorm` [models/vc/flow_matching_transformer/llama_nar.py:32-50]() which conditions normalization on the diffusion step:

- **Standard RMSNorm**: Normalizes variance
- **Adaptive Weight**: Linear layer maps diffusion step embedding to normalization weight
- **Zero Initialization**: Weight initialized to zeros, bias to ones

### Non-causal Attention

Unlike the AR stage, the flow-matching transformer uses non-causal (bidirectional) attention [models/vc/flow_matching_transformer/llama_nar.py:199-234](), allowing each position to attend to all other positions. This enables parallel generation of the entire mel-spectrogram.

**Configuration**: [egs/vc/FlowMatchingTransformer/fm_contentstyle.json:180-197]()  
**Implementation**: [models/vc/flow_matching_transformer/llama_nar.py]()  
**Training Script**: [egs/vc/FlowMatchingTransformer/fm_contentstyle.sh]()

**Sources:** [models/vc/flow_matching_transformer/llama_nar.py](), [models/vc/vevo/README.md:178-204]()

## Vevo Model Variants

The Vevo framework supports multiple task-specific variants by combining tokenizers and transformers differently.

### Vevo-Timbre (Style-preserved VC)

**Task**: Convert source speaker's timbre to target while preserving speaking style (prosody, emotion, accent).

**Pipeline**:
1. Extract content-style tokens from source audio (S2A only)
2. Use reference audio for timbre conditioning
3. Flow-matching transformer generates mel-spectrogram

**Use Case**: Voice anonymization, speaker adaptation with style consistency

**Inference Script**: [models/vc/vevo/infer_vevotimbre.py]()

### Vevo-Voice (Style-converted VC)

**Task**: Full voice conversion including both timbre and style transfer.

**Pipeline**:
1. Text-to-semantic: AR transformer predicts content-style tokens from phonemes
2. Semantic-to-acoustic: FM transformer generates mel-spectrogram
3. Use both content and content-style tokenizers

**Use Case**: Complete voice imitation, voice cloning

**Inference Script**: [models/vc/vevo/infer_vevovoice.py]()

### Vevo-Style (Accent/Emotion Conversion)

**Task**: Convert speaking style (accent, emotion) while preserving timbre.

**Pipeline**:
1. Use flow-matching transformer only
2. Style reference audio conditions generation
3. Source speaker's timbre is preserved

**Use Case**: Accent conversion, emotion transfer, speaking style adaptation

**Inference Script**: [models/vc/vevo/infer_vevostyle.py]()

### Vevo-TTS (Text-to-Speech)

**Task**: Zero-shot TTS with controllable timbre and style.

**Pipeline**:
1. Text → Phonemes → Content-style tokens (AR)
2. Content-style tokens → Mel-spectrogram (FM)
3. Reference audio conditions both timbre and style

**Use Case**: Text-to-speech with voice cloning

**Inference Script**: [models/vc/vevo/infer_vevotts.py]()

```mermaid
graph TB
    subgraph Variants["Vevo Model Variants"]
        direction LR
        
        subgraph Timbre["Vevo-Timbre<br/>(FM only)"]
            T1["Source Audio → CST → FM → Mel"]
            T2["Reference: Timbre only"]
        end
        
        subgraph Voice["Vevo-Voice<br/>(AR + FM)"]
            V1["Text → Phones → AR → CST codes"]
            V2["CST codes → FM → Mel"]
            V3["Reference: Full voice"]
        end
        
        subgraph Style["Vevo-Style<br/>(FM only)"]
            S1["Source Audio → CST → FM → Mel"]
            S2["Reference: Style only"]
        end
        
        subgraph TTS["Vevo-TTS<br/>(AR + FM)"]
            TT1["Text → Phones → AR → CST codes"]
            TT2["CST codes → FM → Mel"]
            TT3["Reference: Timbre + Style"]
        end
    end
    
    subgraph Shared["Shared Components"]
        CT_Shared["Content Tokenizer<br/>vocab=32"]
        CST_Shared["Content-Style Tokenizer<br/>vocab=8192"]
        AR_Shared["AR Transformer<br/>780M"]
        FM_Shared["FM Transformer<br/>350M"]
        Vocos_Shared["Vocos Vocoder"]
    end
    
    Timbre -.-> FM_Shared
    Timbre -.-> CST_Shared
    Timbre -.-> Vocos_Shared
    
    Voice -.-> AR_Shared
    Voice -.-> FM_Shared
    Voice -.-> CT_Shared
    Voice -.-> CST_Shared
    Voice -.-> Vocos_Shared
    
    Style -.-> FM_Shared
    Style -.-> CST_Shared
    Style -.-> Vocos_Shared
    
    TTS -.-> AR_Shared
    TTS -.-> FM_Shared
    TTS -.-> CT_Shared
    TTS -.-> CST_Shared
    TTS -.-> Vocos_Shared
```

**Diagram: Vevo Variant Component Usage**

**Sources:** [models/vc/vevo/README.md:15-21](), [README.md:66-76]()

## FACodec: Attribute Factorization Codec

FACodec decomposes speech into independent subspaces representing content, prosody, and timbre through self-supervised learning.

### Architecture Overview

FACodec uses a subspace decomposition approach:

1. **Encoder**: Projects speech into a high-dimensional latent space
2. **Subspace Factorization**: Decomposes latent into content, prosody, timbre subspaces
3. **Vector Quantization**: Quantizes each subspace separately
4. **Decoder**: Reconstructs speech from quantized codes

### Key Features

- **Zero-shot VC**: Direct manipulation of timbre subspace enables zero-shot conversion
- **Attribute Control**: Independent control over content, prosody, and timbre
- **Compression**: Efficient neural audio codec with factorized representation

**Pre-trained Model**: [HuggingFace amphion/naturalspeech3_facodec](https://huggingface.co/amphion/naturalspeech3_facodec)  
**Paper**: [arXiv:2403.03100](https://arxiv.org/abs/2403.03100)

**Sources:** [README.md:74-75](), [README.md:79]()

## Noro: Noise-Robust Voice Conversion

Noro addresses the challenge of voice conversion when reference audio contains background noise or acoustic artifacts.

### Key Innovations

1. **Dual-branch Reference Encoding**: Separate encoders for clean and noisy references
2. **Noise-agnostic Contrastive Loss**: Encourages similar embeddings for clean/noisy versions of same speaker
3. **Robust Speaker Representation**: Maintains speaker identity despite noise

### Training Strategy

- **Data Augmentation**: Synthetic noise addition during training
- **Contrastive Learning**: Pull together embeddings of same speaker with different noise levels
- **Speaker Loss**: Noise-agnostic speaker similarity metric

**Documentation**: [egs/vc/Noro/README.md]()  
**Paper**: [arXiv:2411.19770](https://arxiv.org/abs/2411.19770)

**Sources:** [README.md:75-76]()

## Inference Pipeline

### Basic Inference Workflow

```mermaid
graph TB
    subgraph Setup["1. Environment Setup"]
        Clone["Clone repository<br/>git clone Amphion"]
        InstallDeps["Install dependencies<br/>pip install requirements"]
        InstallEspeak["Install espeak-ng<br/>phonemizer dependency"]
    end
    
    subgraph Prepare["2. Prepare Inputs"]
        SrcAudio["Source Audio<br/>.wav file"]
        RefAudio["Reference Audio<br/>.wav file"]
        Text["Target Text<br/>(for Vevo-Voice/TTS)"]
    end
    
    subgraph Inference["3. Run Inference"]
        LoadModels["Load Models<br/>Auto-download from HF"]
        ExtractFeats["Extract Features<br/>W2V-BERT processing"]
        Generate["Generate<br/>T2S → S2A → Vocoder"]
        SaveOutput["Save Output<br/>output.wav"]
    end
    
    subgraph Output["4. Generated Audio"]
        OutputWav["Converted Audio<br/>24kHz waveform"]
    end
    
    Clone --> InstallDeps
    InstallDeps --> InstallEspeak
    
    InstallEspeak --> SrcAudio
    SrcAudio --> LoadModels
    RefAudio --> LoadModels
    Text --> LoadModels
    
    LoadModels --> ExtractFeats
    ExtractFeats --> Generate
    Generate --> SaveOutput
    SaveOutput --> OutputWav
```

**Diagram: Inference Pipeline**

### Code Examples

#### Vevo-Timbre Inference

```bash
python -m models.vc.vevo.infer_vevotimbre
```

Default output location: `models/vc/vevo/wav/output*.wav`

#### Vevo-Voice Inference

```bash
python -m models.vc.vevo.infer_vevovoice
```

#### Vevo-Style Inference (Accent Conversion)

```bash
python -m models.vc.vevo.infer_vevostyle
```

### Model Download

Pre-trained models are automatically downloaded from HuggingFace on first run:

- **HuggingFace Repository**: [amphion/Vevo](https://huggingface.co/amphion/Vevo)
- **Model Components**: Tokenizers, AR Transformer, FM Transformer, Vocoder
- **Cache Location**: Default HuggingFace cache directory

**Sources:** [models/vc/vevo/README.md:24-81]()

## Training Pipeline

### Data Preparation

#### Emilia Dataset Setup

The Vevo models are trained on the Emilia dataset. Data loading requires configuration:

1. **Download Dataset**: Follow [Emilia instructions](https://huggingface.co/datasets/amphion/Emilia-Dataset)
2. **Configure Paths**: Edit [models/base/emilia_dataset.py:36-37]():

```python
MNT_PATH = "[Please fill out your emilia data root path]"
CACHE_PATH = "[Please fill out your emilia cache path]"
```

### Training Stages

```mermaid
graph TB
    subgraph Stage1["Stage 1: Train Tokenizers"]
        Train_CT["Train Content Tokenizer<br/>egs/codec/vevo/fvq32.sh<br/>Vocab=32"]
        Train_CST["Train Content-Style Tokenizer<br/>egs/codec/vevo/fvq8192.sh<br/>Vocab=8192"]
    end
    
    subgraph Stage2["Stage 2: Train AR Transformer"]
        Config_AR["Configure tokenizer paths<br/>ar_conversion.json"]
        Train_AR["Train AR Model<br/>egs/vc/AutoregressiveTransformer/<br/>ar_conversion.sh<br/>780M params"]
    end
    
    subgraph Stage3["Stage 3: Train FM Transformer"]
        Config_FM["Configure CST path<br/>fm_contentstyle.json"]
        Train_FM["Train FM Model<br/>egs/vc/FlowMatchingTransformer/<br/>fm_contentstyle.sh<br/>350M params"]
    end
    
    subgraph Stage4["Stage 4: Train Vocoder"]
        Train_Vocoder["Train Vocos Vocoder<br/>egs/vocoder/vocos/<br/>emilia.sh"]
    end
    
    subgraph Data["Data: Emilia 101k hours"]
        EmiliaData["6 languages: En, Zh, De, Fr, Ja, Ko<br/>215.6k hours total"]
    end
    
    EmiliaData --> Train_CT
    EmiliaData --> Train_CST
    
    Train_CT --> Config_AR
    Train_CST --> Config_AR
    Config_AR --> Train_AR
    
    Train_CST --> Config_FM
    Config_AR --> Train_FM
    Config_FM --> Train_FM
    
    EmiliaData --> Train_Vocoder
    
    Train_AR --> Inference["Inference Ready"]
    Train_FM --> Inference
    Train_Vocoder --> Inference
```

**Diagram: Training Pipeline Stages**

### Configuration Files

#### Tokenizer Training

**Content Tokenizer** [egs/codec/vevo/fvq32.json]():
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 32,
            "hidden_size": 1024,
            "codebook_dim": 8,
            ...
        }
    }
}
```

**Content-Style Tokenizer** [egs/codec/vevo/fvq8192.json:122-132]():
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "hidden_size": 1024,
            ...
        }
    }
}
```

#### AR Transformer Configuration

[egs/vc/AutoregressiveTransformer/ar_conversion.json:139-163]():
```json
{
    "model": {
        "input_repcodec": {
            "codebook_size": 32,
            "pretrained_path": "[path]/model.safetensors"
        },
        "output_repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/model.safetensors"
        }
    }
}
```

#### FM Transformer Configuration

[egs/vc/FlowMatchingTransformer/fm_contentstyle.json:180-197]():
```json
{
    "model": {
        "repcodec": {
            "codebook_size": 8192,
            "pretrained_path": "[path]/model.safetensors"
        }
    }
}
```

### Training Commands

```bash
# 1. Train Content Tokenizer (Vocab=32)
sh egs/codec/vevo/fvq32.sh

# 2. Train Content-Style Tokenizer (Vocab=8192)
sh egs/codec/vevo/fvq8192.sh

# 3. Train AR Transformer for VC
sh egs/vc/AutoregressiveTransformer/ar_conversion.sh

# 4. Train AR Transformer for TTS
sh egs/vc/AutoregressiveTransformer/ar_synthesis.sh

# 5. Train FM Transformer
sh egs/vc/FlowMatchingTransformer/fm_contentstyle.sh
```

All commands should be run from the Amphion root directory.

**Sources:** [models/vc/vevo/README.md:82-207](), [models/svc/vevosing/README.md:99-256]()

## Vocoder Training

The Vevo framework uses a unified Vocos-based vocoder capable of handling both speech and singing voice.

### Vocoder Specifications

- **Architecture**: Vocos (Voicing-aware Codec)
- **Input**: 100-dimensional mel-spectrogram
- **Output**: 24kHz waveform
- **Parameter Count**: ~250M
- **Training Data**: Emilia 101k hours + optional singing data

### Training Configuration

[egs/vocoder/vocos/emilia_singnet.json]():
```json
{
    "singnet_path": "[path to singing data]/sing400.json"
}
```

### Training Command

```bash
sh egs/vocoder/vocos/emilia_singnet.sh
```

For speech-only vocoder:
```bash
sh egs/vocoder/vocos/emilia.sh
```

**Pre-trained Models**:
- Speech-only: [amphion/Vevo/acoustic_modeling/Vocoder](https://huggingface.co/amphion/Vevo/tree/main/acoustic_modeling/Vocoder)
- Speech+Singing: [amphion/Vevo1.5/acoustic_modeling/Vocoder](https://huggingface.co/amphion/Vevo1.5/tree/main/acoustic_modeling/Vocoder)

**Sources:** [models/vc/vevo/README.md:206-207](), [models/svc/vevosing/README.md:240-256]()

## Training Data Requirements

The Vevo models require substantial training data:

| Component | Training Data | Duration | Languages |
|-----------|---------------|----------|-----------|
| Tokenizers | Emilia | 101k hours | 6 languages (En, Zh, De, Fr, Ja, Ko) |
| AR Transformer | Emilia | 101k hours | 6 languages |
| FM Transformer | Emilia | 101k hours | 6 languages |
| Vocoder | Emilia | 101k hours | 6 languages |
| Vocoder (unified) | Emilia + SingNet | 101k + 7k hours | 6 languages + singing |

The Emilia dataset structure is documented in [Emilia Dataset and Preprocessing Pipeline](#2.1).

**Sources:** [preprocessors/Emilia/README.md:20-37](), [models/svc/vevosing/README.md:28-45]()

## Model Checkpoints and Distribution

All pre-trained Vevo models are distributed via HuggingFace:

```mermaid
graph TB
    subgraph HF["HuggingFace Model Hub"]
        VevoMain["amphion/Vevo<br/>Speech-only models"]
        Vevo15["amphion/Vevo1.5<br/>Speech+Singing models"]
    end
    
    subgraph Components["Model Components"]
        CT_HF["Content Tokenizer<br/>tokenizer/content_fvq32/"]
        CST_HF["Content-Style Tokenizer<br/>tokenizer/contentstyle_fvq8192/"]
        AR_HF["AR Transformer<br/>contentstyle_modeling/ar_*/"]
        FM_HF["FM Transformer<br/>acoustic_modeling/fm_*/"]
        Vocoder_HF["Vocos Vocoder<br/>acoustic_modeling/Vocoder/"]
    end
    
    subgraph Local["Local Inference"]
        AutoDownload["Automatic Download<br/>on first inference"]
        Cache["HF Cache Directory<br/>~/.cache/huggingface/"]
    end
    
    VevoMain --> CT_HF
    VevoMain --> CST_HF
    VevoMain --> AR_HF
    VevoMain --> FM_HF
    VevoMain --> Vocoder_HF
    
    Vevo15 --> CT_HF
    Vevo15 --> CST_HF
    Vevo15 --> AR_HF
    Vevo15 --> FM_HF
    Vevo15 --> Vocoder_HF
    
    CT_HF -.->|Download| AutoDownload
    CST_HF -.->|Download| AutoDownload
    AR_HF -.->|Download| AutoDownload
    FM_HF -.->|Download| AutoDownload
    Vocoder_HF -.->|Download| AutoDownload
    
    AutoDownload --> Cache
```

**Diagram: Model Distribution Architecture**

**Sources:** [models/vc/vevo/README.md:81](), [README.md:43-44]()

---

