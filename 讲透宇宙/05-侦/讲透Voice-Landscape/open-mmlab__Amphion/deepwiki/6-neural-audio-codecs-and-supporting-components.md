<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 6 Neural Audio Codecs and Supporting Components · fetched 2026-12-09 -->

# Neural Audio Codecs and Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/codec/dualcodec/README.md](models/codec/dualcodec/README.md)
- [models/codec/dualcodec/dualcodec/model_codec/dac_layers.py](models/codec/dualcodec/dualcodec/model_codec/dac_layers.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_model.py](models/codec/dualcodec/dualcodec/model_codec/dac_model.py)
- [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py](models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py)
- [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py](models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py)
- [models/codec/dualcodec/pyproject.toml](models/codec/dualcodec/pyproject.toml)
- [models/codec/dualcodec/setup.py](models/codec/dualcodec/setup.py)
- [models/svc/vevosing/README.md](models/svc/vevosing/README.md)
- [preprocessors/Emilia/README.md](preprocessors/Emilia/README.md)

</details>



## Purpose and Scope

This page documents the neural audio codecs, vocoders, and tokenization components that support Amphion's audio generation models. These components serve three primary functions:

1. **Neural Audio Codecs**: Convert continuous audio into discrete tokens for efficient sequence modeling (e.g., DualCodec, FACodec)
2. **Vocoders**: Synthesize high-quality waveforms from intermediate representations like mel-spectrograms
3. **Tokenizers**: Extract semantic and acoustic features at various granularities for controllable generation

For information about how these components are used in specific generation tasks, see:
- TTS models: [#3]()
- Voice conversion: [#4]()
- Singing voice conversion: [#5]()
- Training infrastructure: [#7]()

---

## System Architecture Overview

The following diagram shows how neural audio codecs and supporting components fit into the Amphion ecosystem:

```mermaid
graph TB
    subgraph External["External Pretrained Models"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0"]
        WhisperModel["Whisper<br/>whisper-large-v2"]
    end
    
    subgraph Codecs["Neural Audio Codecs"]
        DualCodec["DualCodec<br/>models/codec/dualcodec/"]
        FACodec["FACodec<br/>models/codec/ns3_codec/"]
    end
    
    subgraph Tokenizers["Tokenizers"]
        ContentTok["Content Tokenizer<br/>Vocab=32, W2V-BERT layer 17"]
        ContentStyleTok["Content-Style Tokenizer<br/>Vocab=8192, W2V-BERT layer 17"]
        ProsodyTok["Prosody Tokenizer<br/>Vocab=512, 6.25Hz"]
        SemanticCodec["Semantic Codec<br/>Vocab=16384, RepCodec"]
    end
    
    subgraph Vocoders["Vocoders"]
        BigVGAN["BigVGAN<br/>models/vocoder/gan/bigvgan/"]
        HiFiGAN["HiFi-GAN<br/>models/vocoder/gan/hifigan/"]
        Vocos["Vocos<br/>models/vocoder/vocos/"]
        WaveGlow["WaveGlow<br/>models/vocoder/flow/waveglow/"]
    end
    
    subgraph GenerationModels["Generation Models"]
        TTS["TTS Models<br/>MaskGCT, VALL-E, Vevo-TTS"]
        VC["VC Models<br/>Vevo family"]
        SVC["SVC Models<br/>Vevo1.5, DiffComoSVC"]
    end
    
    W2VBERT -->|"Extract layer 17 features"| ContentTok
    W2VBERT -->|"Extract layer 17 features"| ContentStyleTok
    W2VBERT -->|"Normalize mean/std"| DualCodec
    WhisperModel -->|"Content features"| GenerationModels
    
    DualCodec -->|"Semantic + Acoustic codes"| GenerationModels
    FACodec -->|"Content + Prosody + Timbre"| GenerationModels
    
    ContentTok -->|"High-level content codes"| GenerationModels
    ContentStyleTok -->|"Fine-grained codes"| GenerationModels
    ProsodyTok -->|"Melody contour codes"| GenerationModels
    SemanticCodec -->|"Semantic codes"| GenerationModels
    
    GenerationModels -->|"Mel-spectrogram"| BigVGAN
    GenerationModels -->|"Mel-spectrogram"| HiFiGAN
    GenerationModels -->|"Mel-spectrogram"| Vocos
    GenerationModels -->|"Mel-spectrogram"| WaveGlow
    
    BigVGAN -->|"Waveform"| Output["Audio Output"]
    HiFiGAN -->|"Waveform"| Output
    Vocos -->|"Waveform"| Output
    WaveGlow -->|"Waveform"| Output
```

**Sources:** [README.md:77-102](), [models/codec/dualcodec/README.md:1-256](), [models/svc/vevosing/README.md:1-289]()

---

## DualCodec: Dual-Path Neural Audio Codec

### Overview

DualCodec is a low-frame-rate (12.5Hz or 25Hz), semantically-enhanced neural audio codec designed for efficient speech generation. It uses a dual-path architecture that separates semantic and acoustic information into distinct encoding branches.

**Key Characteristics:**
- **Frame Rates**: 12.5Hz (56.25 bps semantic + acoustic) or 25Hz (175 bps semantic + acoustic)
- **Semantic Codebook**: 16,384 entries (vocabulary size)
- **Acoustic Codebook**: 4,096 entries (12hz_v1) or 1,024 entries (25hz_v1)
- **RVQ Quantizers**: 1-8 for 12hz_v1, 1-12 for 25hz_v1
- **Training Data**: 100k hours of Emilia dataset

**Sources:** [models/codec/dualcodec/README.md:13-41]()

---

### Architecture Components

The following diagram maps DualCodec's architecture to specific code classes:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        AudioData["Audio Waveform<br/>24kHz, mono"]
        W2VBert["W2V-BERT Encoder<br/>Extract layer 17 features<br/>Normalize with mean/var stats"]
    end
    
    subgraph DualCodecModel["DualCodec Class<br/>models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py"]
        ConvNeXtEnc["ConvNeXtEncoder<br/>convnext_encoder: nn.Sequential<br/>WNConv1d + ConvNeXtBlock"]
        SemanticVQ["Semantic VQ<br/>semantic_vq: ResidualVectorQuantize<br/>n_codebooks=1, size=16384"]
        ConvNeXtDec["ConvNeXtDecoder<br/>convnext_decoder: nn.Sequential<br/>ConvNeXtBlock + WNConv1d"]
        DACBase["DAC Base Model<br/>dac: DAC<br/>Encoder + RVQ + Decoder"]
    end
    
    subgraph DACComponents["DAC Base Components<br/>models/codec/dualcodec/dualcodec/model_codec/dac_model.py"]
        Encoder["Encoder<br/>encoder: Encoder<br/>WNConv1d + EncoderBlock"]
        AcousticVQ["Acoustic RVQ<br/>quantizer: ResidualVectorQuantize<br/>n_codebooks=8-12, size=1024-4096"]
        Decoder["Decoder<br/>decoder: Decoder<br/>DecoderBlock + WNConv1d"]
    end
    
    subgraph Output["Output"]
        SemanticCodes["Semantic Codes<br/>Shape: [B, 1, T]<br/>Vocab: 16384"]
        AcousticCodes["Acoustic Codes<br/>Shape: [B, n_q-1, T]<br/>Vocab: 1024-4096"]
        Reconstructed["Reconstructed Audio<br/>24kHz waveform"]
    end
    
    AudioData --> W2VBert
    AudioData --> Encoder
    
    W2VBert --> ConvNeXtEnc
    ConvNeXtEnc --> SemanticVQ
    SemanticVQ --> SemanticCodes
    SemanticVQ --> ConvNeXtDec
    
    Encoder --> AcousticVQ
    ConvNeXtDec -->|"Subtract from<br/>encoder output"| AcousticVQ
    AcousticVQ --> AcousticCodes
    
    ConvNeXtDec --> Decoder
    AcousticVQ --> Decoder
    Decoder --> Reconstructed
```

**Key Implementation Details:**

1. **Semantic Path** [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:71-104]():
   - Processes W2V-BERT layer 17 features through ConvNeXt blocks
   - Single-codebook VQ with large vocabulary (16,384)
   - Captures high-level semantic content

2. **Acoustic Path** [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:55-68]():
   - Uses DAC base model with residual vector quantization
   - Encodes residual after subtracting semantic representation
   - Multiple codebooks for fine-grained acoustic details

3. **Quantization** [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-298]():
   - `ResidualVectorQuantize` class implements RVQ
   - Supports quantizer dropout during training
   - L2-normalized codes for training stability

**Sources:** [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:30-215](), [models/codec/dualcodec/dualcodec/model_codec/dac_model.py:172-413](), [models/codec/dualcodec/dualcodec/model_codec/dac_quantize.py:134-298]()

---

### Available Pre-trained Models

| Model ID | Frame Rate | RVQ Quantizers | Semantic Codebook | Acoustic Codebook | Training Data |
|----------|------------|----------------|-------------------|-------------------|---------------|
| 12hz_v1  | 12.5Hz     | 1-8 (max 8)    | 16,384           | 4,096            | 100k hours Emilia |
| 25hz_v1  | 25Hz       | 1-12 (max 12)  | 16,384           | 1,024            | 100k hours Emilia |

**Sources:** [models/codec/dualcodec/README.md:36-41]()

---

### Encoding and Decoding Pipeline

```mermaid
graph LR
    subgraph Encoding["Encoding Process<br/>DualCodec.encode()"]
        E1["Audio Input<br/>24kHz waveform"]
        E2["W2V-BERT<br/>Feature Extraction"]
        E3["Semantic Branch<br/>ConvNeXt + VQ"]
        E4["Acoustic Branch<br/>DAC Encoder + RVQ"]
        E5["Output Codes<br/>semantic_codes, acoustic_codes"]
    end
    
    subgraph Decoding["Decoding Process<br/>DualCodec.decode_from_codes()"]
        D1["Input Codes<br/>semantic_codes, acoustic_codes"]
        D2["Semantic Dequantization<br/>semantic_vq.from_codes()"]
        D3["Acoustic Dequantization<br/>dac.quantizer.from_codes()"]
        D4["Combine Latents<br/>Add semantic + acoustic"]
        D5["DAC Decoder<br/>Generate waveform"]
        D6["Output Audio<br/>24kHz waveform"]
    end
    
    E1 --> E2
    E1 --> E4
    E2 --> E3
    E3 --> E5
    E4 --> E5
    
    D1 --> D2
    D1 --> D3
    D2 --> D4
    D3 --> D4
    D4 --> D5
    D5 --> D6
```

**Inference Example:**

```python
# Encoding
semantic_codes, acoustic_codes = dualcodec_inference.encode(
    audio,           # [B, 1, T] at 24kHz
    n_quantizers=8   # Use 8 RVQ levels (1 semantic + 7 acoustic)
)
# semantic_codes: [B, 1, T_code] where T_code = T / hop_length
# acoustic_codes: [B, 7, T_code]

# Decoding
reconstructed_audio = dualcodec_inference.decode(
    semantic_codes,
    acoustic_codes
)
# reconstructed_audio: [B, 1, T] at 24kHz
```

**Sources:** [models/codec/dualcodec/README.md:44-110](), [models/codec/dualcodec/dualcodec/model_codec/dualcodec_model.py:120-160]()

---

### Integration with Generation Models

DualCodec serves as the tokenization backend for several generation models:

| Model | Usage | Quantizers | Notes |
|-------|-------|------------|-------|
| **VALL-E** | Codec language model | 8 (12hz_v1) | Semantic codes for AR, acoustic for NAR |
| **DualCodec-VALLE** | Fast TTS | 8 (12hz_v1) | Super-fast generation at 12.5Hz |
| **MultipleContentsSVC** | SVC with multiple features | Configurable | Semantic codes as content features |

**Sources:** [README.md:62-67](), [models/codec/dualcodec/README.md:125-160]()

---

## FACodec: Factorized Attribute Codec

FACodec (from NaturalSpeech3) decomposes speech into subspaces representing different attributes:

- **Content**: Linguistic information (what is said)
- **Prosody**: Intonation, rhythm, stress patterns
- **Timbre**: Speaker identity and voice characteristics

This factorization enables fine-grained control over voice conversion tasks by independently manipulating each attribute.

**Key Features:**
- Attribute disentanglement through subspace decomposition
- Zero-shot voice conversion capability
- Pretrained models available on HuggingFace

**Sources:** [README.md:74-79]()

---

## Tokenizers for Controllable Generation

Amphion provides multiple tokenization schemes for different levels of representation granularity. These are primarily used by the Vevo family of models.

### Tokenizer Comparison

| Tokenizer | Vocabulary | Frame Rate | Purpose | W2V-BERT Layer |
|-----------|------------|------------|---------|----------------|
| **Content** | 32 | N/A | High-level linguistic content | 17 |
| **Content-Style** | 8,192 or 16,384 | 12.5Hz | Fine-grained content + style | 17 |
| **Prosody** | 512 | 6.25Hz | Melody contour / prosody | N/A |
| **Semantic** (DualCodec) | 16,384 | 12.5Hz or 25Hz | Semantic content from SSL | 17 |

**Sources:** [models/svc/vevosing/README.md:17-27]()

---

### Content and Content-Style Tokenizers

```mermaid
graph TB
    subgraph W2VBERTExtraction["W2V-BERT Feature Extraction"]
        Audio["Audio Waveform<br/>24kHz"]
        W2VBERT["W2V-BERT-2.0<br/>facebook/w2v-bert-2.0"]
        Layer17["Layer 17 Features<br/>1024-dim vectors"]
    end
    
    subgraph ContentTokenizer["Content Tokenizer<br/>Vocab=32"]
        CT_Encoder["Encoder<br/>Conv + Downsampling"]
        CT_VQ["Vector Quantization<br/>Single codebook, 32 entries"]
        CT_Decoder["Decoder<br/>Reconstruction"]
        CT_Output["Content Codes<br/>High-level linguistic units"]
    end
    
    subgraph ContentStyleTokenizer["Content-Style Tokenizer<br/>Vocab=8192 or 16384"]
        CST_Encoder["Encoder<br/>Conv + Downsampling"]
        CST_VQ["Vector Quantization<br/>Single codebook, 8192/16384 entries"]
        CST_Decoder["Decoder<br/>Reconstruction"]
        CST_Output["Content-Style Codes<br/>Fine-grained details"]
    end
    
    Audio --> W2VBERT
    W2VBERT --> Layer17
    
    Layer17 --> CT_Encoder
    CT_Encoder --> CT_VQ
    CT_VQ --> CT_Output
    CT_VQ --> CT_Decoder
    
    Layer17 --> CST_Encoder
    CST_Encoder --> CST_VQ
    CST_VQ --> CST_Output
    CST_VQ --> CST_Decoder
```

**Implementation Notes:**

1. **Content Tokenizer** (vocab=32):
   - Extracts high-level linguistic content
   - Small vocabulary for coarse-grained representation
   - Used as input to auto-regressive transformer in Vevo models

2. **Content-Style Tokenizer** (vocab=8,192 or 16,384):
   - Captures both content and style information
   - Larger vocabulary for fine-grained details
   - Used as target for AR transformer and condition for FM transformer
   - Vevo uses 8,192; Vevo1.5 uses 16,384

**Sources:** [models/svc/vevosing/README.md:22-24]()

---

### Prosody Tokenizer

The prosody tokenizer captures melody contour and prosodic patterns, particularly important for singing voice:

- **Vocabulary Size**: 512
- **Frame Rate**: 6.25Hz (56.25 bps)
- **Architecture**: Single-codebook VQ-VAE
- **Usage**: Optional conditioning for AR transformer in Vevo1.5

**Training Configuration:**
```json
// egs/codec/coco/prosody_fvq512_6.25hz.json
{
    "singnet_path": "[path]/sing400.json",
    // VQ-VAE with single codebook
    // Frame rate: 6.25Hz
}
```

**Sources:** [models/svc/vevosing/README.md:22](), [models/svc/vevosing/README.md:149-166]()

---

### Usage in Vevo Models

The following table shows how different Vevo models utilize these tokenizers:

| Model | Content Tokenizer | Content-Style Tokenizer | Prosody Tokenizer |
|-------|-------------------|-------------------------|-------------------|
| **Vevo-TTS** | ✓ Input to AR | ✓ Target for AR, Condition for FM | ✗ |
| **Vevo-Timbre** | ✗ | ✓ Condition for FM | ✗ |
| **Vevo-Voice** | ✓ Input to AR | ✓ Target for AR, Condition for FM | ✗ |
| **Vevo-Style** | ✗ | ✓ Condition for FM | ✗ |
| **Vevo1.5** | ✓ Input to AR | ✓ Target for AR, Condition for FM | ✓ Optional condition for AR |

**Sources:** [models/svc/vevosing/README.md:1-289]()

---

## Vocoders

Vocoders convert intermediate representations (typically mel-spectrograms) into high-quality audio waveforms. Amphion supports multiple vocoder architectures optimized for different trade-offs between quality, speed, and model size.

### Supported Vocoders by Architecture Type

```mermaid
graph TB
    subgraph GANBased["GAN-Based Vocoders"]
        BigVGAN["BigVGAN<br/>models/vocoder/gan/bigvgan/<br/>High fidelity, larger model"]
        HiFiGAN["HiFi-GAN<br/>models/vocoder/gan/hifigan/<br/>Multi-period discriminator"]
        NSFHiFiGAN["NSF-HiFiGAN<br/>models/vocoder/gan/nsfhifigan/<br/>Source-filter theory"]
        MelGAN["MelGAN<br/>models/vocoder/gan/melgan/<br/>Lightweight, fast"]
        APNet["APNet<br/>models/vocoder/gan/apnet/<br/>Parallel wavenet variant"]
    end
    
    subgraph FlowBased["Flow-Based Vocoders"]
        WaveGlow["WaveGlow<br/>models/vocoder/flow/waveglow/<br/>Invertible transformations"]
    end
    
    subgraph DiffusionBased["Diffusion-Based Vocoders"]
        Diffwave["Diffwave<br/>models/vocoder/diffusion/diffwave/<br/>DDPM-based synthesis"]
    end
    
    subgraph AutoRegressive["Auto-Regressive Vocoders"]
        WaveNet["WaveNet<br/>models/vocoder/autoregressive/wavenet/<br/>Dilated causal convolutions"]
        WaveRNN["WaveRNN<br/>models/vocoder/autoregressive/wavernn/<br/>Recurrent architecture"]
    end
    
    subgraph TaskSpecific["Task-Specific Vocoders"]
        Vocos["Vocos<br/>models/vocoder/vocos/<br/>Unified for Vevo speech+singing"]
    end
    
    subgraph Input["Input Representation"]
        MelSpec["Mel-Spectrogram<br/>Typically 80 or 100 bins<br/>12.5-25ms hop length"]
    end
    
    subgraph Output["Output"]
        Waveform["Audio Waveform<br/>16kHz, 22.05kHz, or 24kHz"]
    end
    
    MelSpec --> BigVGAN
    MelSpec --> HiFiGAN
    MelSpec --> NSFHiFiGAN
    MelSpec --> MelGAN
    MelSpec --> APNet
    MelSpec --> WaveGlow
    MelSpec --> Diffwave
    MelSpec --> WaveNet
    MelSpec --> WaveRNN
    MelSpec --> Vocos
    
    BigVGAN --> Waveform
    HiFiGAN --> Waveform
    NSFHiFiGAN --> Waveform
    MelGAN --> Waveform
    APNet --> Waveform
    WaveGlow --> Waveform
    Diffwave --> Waveform
    WaveNet --> Waveform
    WaveRNN --> Waveform
    Vocos --> Waveform
```

**Sources:** [README.md:94-101]()

---

### Vocoder Selection Guidelines

| Vocoder | Quality | Speed | Model Size | Best For |
|---------|---------|-------|------------|----------|
| **BigVGAN** | Highest | Medium | Large (112M+) | High-fidelity TTS/SVC |
| **HiFi-GAN** | High | Fast | Medium (14M) | General-purpose TTS |
| **NSF-HiFiGAN** | High | Fast | Medium | Singing voice (harmonics) |
| **Vocos** | High | Fast | Large (250M) | Vevo unified speech+singing |
| **MelGAN** | Medium | Very Fast | Small (4M) | Real-time applications |
| **WaveGlow** | High | Slow | Large (87M) | Research, flow-based |
| **Diffwave** | High | Very Slow | Medium | Research, diffusion-based |
| **WaveNet** | Highest | Very Slow | Large | Research, AR baseline |
| **WaveRNN** | High | Medium | Small | Efficient AR synthesis |
| **APNet** | High | Fast | Medium | Parallel waveform generation |

**Sources:** [README.md:94-101]()

---

### GAN-Based Vocoders

#### BigVGAN

BigVGAN achieves state-of-the-art quality through:
- **Periodic activation functions**: Snake activation and anti-aliased filters
- **Multi-scale architecture**: Multiple generator scales for different frequency bands
- **Large receptive field**: Captures long-range dependencies

**Typical Configuration:**
- **Generator**: 112M+ parameters
- **Sample Rate**: 24kHz
- **Hop Length**: 256 samples
- **Mel Bins**: 100

**Sources:** [README.md:97]()

---

#### HiFi-GAN

HiFi-GAN balances quality and efficiency:
- **Multi-period discriminator (MPD)**: Analyzes audio at different periods
- **Multi-scale discriminator (MSD)**: Processes audio at different resolutions
- **Residual blocks**: Skip connections for stable training

**Variants:**
- **V1**: Original architecture with MPD + MSD
- **V2**: Improved training stability
- **V3**: Lightweight variant for faster inference

**Sources:** [README.md:97]()

---

#### Vocos

Vocos is the primary vocoder for Vevo models, designed for unified speech and singing voice:

**Key Features:**
- Trained on both speech (Emilia-101k) and singing (SingNet-3k)
- 250M parameters
- Optimized for Vevo tokenizer outputs

**Pre-trained Models:**
- Speech-only: [Emilia-101k]()
- Speech+Singing: [Emilia-101k + SingNet-3k]()

**Sources:** [models/svc/vevosing/README.md:26]()

---

### Flow-Based and Diffusion-Based Vocoders

#### WaveGlow

WaveGlow uses invertible transformations:
- **Flow architecture**: Glow-based normalizing flow
- **Invertible**: Exact likelihood computation
- **Parallel generation**: All samples generated simultaneously

**Sources:** [README.md:98]()

---

#### Diffwave

Diffwave applies diffusion models to vocoding:
- **DDPM backbone**: Denoising diffusion probabilistic model
- **Iterative refinement**: Gradual denoising process
- **High quality**: State-of-the-art results but slow inference

**Sources:** [README.md:99]()

---

### Multi-Scale Constant-Q Transform Discriminator

Amphion provides an enhanced discriminator for GAN-based vocoders:

**Features** [README.md:101]():
- Constant-Q transform for better frequency resolution
- Multi-scale analysis
- Can enhance any GAN vocoder during training
- No impact on inference speed or memory

**Implementation:** `egs/vocoder/gan/tfr_enhanced_hifigan`

**Sources:** [README.md:101]()

---

## Integration Patterns

### Codec → Generation Model → Vocoder Pipeline

The typical flow for neural codec-based generation:

```mermaid
sequenceDiagram
    participant Input as Input Audio/Text
    participant Codec as Neural Codec<br/>DualCodec/FACodec
    participant GenModel as Generation Model<br/>VALL-E/MaskGCT/Vevo
    participant Vocoder as Vocoder<br/>BigVGAN/Vocos
    participant Output as Output Audio
    
    Note over Input,Codec: Encoding Phase (Training)
    Input->>Codec: Audio waveform
    Codec->>Codec: Extract semantic codes
    Codec->>Codec: Extract acoustic codes
    Codec->>GenModel: Discrete tokens
    
    Note over GenModel: Training Phase
    GenModel->>GenModel: Learn token sequences
    
    Note over Input,GenModel: Generation Phase (Inference)
    Input->>GenModel: Text/Phone/Reference
    GenModel->>GenModel: Generate tokens
    GenModel->>Codec: Discrete codes
    Codec->>Codec: Dequantize to latents
    Codec->>GenModel: Continuous latents
    GenModel->>GenModel: Decode to mel-spec
    GenModel->>Vocoder: Mel-spectrogram
    Vocoder->>Output: High-quality waveform
```

**Sources:** [README.md:56-92]()

---

### Direct Waveform Generation (VITS)

Some models bypass vocoders entirely:

```mermaid
graph LR
    Text["Text Input<br/>Phoneme sequence"]
    VAE["Variational Autoencoder<br/>Posterior encoder"]
    Flow["Normalizing Flow<br/>Transform prior"]
    Generator["Waveform Generator<br/>HiFi-GAN-based decoder"]
    Audio["Audio Output<br/>Direct waveform"]
    
    Text --> VAE
    VAE --> Flow
    Flow --> Generator
    Generator --> Audio
```

**Models Using Direct Synthesis:**
- **VITS**: End-to-end VAE + Flow + GAN
- **VITSInfer**: Optimized inference variant

**Sources:** [README.md:61]()

---

## Training and Finetuning

### DualCodec Training Recipe

**Training from scratch** [models/codec/dualcodec/README.md:168-196]():

```bash
accelerate launch train.py --config-name=dualcodec_train \
    model=dualcodec_12hz_16384_4096_8vq \
    trainer.batch_size=10 \
    data.segment_speech.segment_length=24000
```

**Finetuning on custom data** [models/codec/dualcodec/README.md:199-225]():

```bash
accelerate launch train.py --config-name=dualcodec_ft_12hzv1 \
    trainer.batch_size=10 \
    data.segment_speech.segment_length=24000
```

**Key Training Parameters:**
- **Batch size**: Typically 10+ for stable training
- **Segment length**: 24,000 samples (1 second at 24kHz)
- **Discriminator**: Required for acoustic quality

**Sources:** [models/codec/dualcodec/README.md:168-225]()

---

### Tokenizer Training (Vevo Family)

Training the tokenizers for Vevo models follows a sequential process:

**1. Prosody Tokenizer** [models/svc/vevosing/README.md:149-166]():
```bash
# Configure: egs/codec/coco/prosody_fvq512_6.25hz.json
# Set singnet_path to your singing data JSON
sh egs/codec/coco/prosody_fvq512_6.25hz.sh
```

**2. Content-Style Tokenizer** [models/svc/vevosing/README.md:168-184]():
```bash
# Configure: egs/codec/coco/contentstyle_fvq16384_12.5hz.json
# Set singnet_path to your singing data JSON
sh egs/codec/coco/contentstyle_fvq16384_12.5hz.sh
```

**3. Auto-regressive Transformer** [models/svc/vevosing/README.md:186-214]():
```bash
# Configure: egs/svc/AutoregressiveTransformer/ar_synthesis.json
# Set pretrained tokenizer paths
sh egs/svc/AutoregressiveTransformer/ar_synthesis.sh
```

**4. Flow-matching Transformer** [models/svc/vevosing/README.md:216-238]():
```bash
# Configure: egs/svc/FlowMatchingTransformer/fm_contentstyle.json
# Set pretrained content-style tokenizer path
sh egs/svc/FlowMatchingTransformer/fm_contentstyle.sh
```

**5. Vocoder** [models/svc/vevosing/README.md:240-256]():
```bash
# Configure: egs/vocoder/vocos/emilia_singnet.json
# Set singnet_path to your singing data JSON
sh egs/vocoder/vocos/emilia_singnet.sh
```

**Sources:** [models/svc/vevosing/README.md:99-257]()

---

## Usage Examples

### DualCodec Inference

**Programmatic usage with automatic downloads:**

```python
import dualcodec
import torchaudio

# Load model
model_id = "12hz_v1"  # or "25hz_v1"
dualcodec_model = dualcodec.get_model(model_id)
dualcodec_inference = dualcodec.Inference(
    dualcodec_model=dualcodec_model,
    device="cuda"
)

# Load and resample audio
audio, sr = torchaudio.load("input.wav")
audio = torchaudio.functional.resample(audio, sr, 24000)
audio = audio.reshape(1, 1, -1).to("cuda")

# Encode to discrete codes
semantic_codes, acoustic_codes = dualcodec_inference.encode(
    audio,
    n_quantizers=8  # 1 semantic + 7 acoustic
)
# semantic_codes: [1, 1, T_code]
# acoustic_codes: [1, 7, T_code]

# Decode back to audio
output_audio = dualcodec_inference.decode(
    semantic_codes,
    acoustic_codes
)

# Save output
torchaudio.save("output.wav", output_audio.cpu().squeeze(0), 24000)
```

**Sources:** [models/codec/dualcodec/README.md:44-70]()

---

### Using Vocoders Standalone

Vocoders can be used independently to convert mel-spectrograms to audio:

```python
# Example with BigVGAN vocoder
from models.vocoder.gan.bigvgan import BigVGAN
import torch

# Load pretrained vocoder
vocoder = BigVGAN.from_pretrained("checkpoint_path")
vocoder = vocoder.to("cuda").eval()

# Generate waveform from mel-spectrogram
mel_spec = torch.randn(1, 100, 200).to("cuda")  # [B, n_mels, T]
with torch.no_grad():
    audio = vocoder(mel_spec)  # [B, 1, T_samples]
```

**Sources:** [README.md:94-101]()

---

## Performance Comparison

### Bitrate and Quality Trade-offs

| Codec | Frame Rate | Bitrate | Quality (MOS) | Use Case |
|-------|------------|---------|---------------|----------|
| DualCodec 12hz_v1 | 12.5Hz | ~56 bps (semantic only) | High | Ultra-fast TTS |
| DualCodec 12hz_v1 | 12.5Hz | ~200 bps (8 quantizers) | Very High | High-quality TTS/VC |
| DualCodec 25hz_v1 | 25Hz | ~175 bps (semantic only) | High | Balanced TTS |
| DualCodec 25hz_v1 | 25Hz | ~525 bps (12 quantizers) | Very High | High-quality SVC |
| FACodec | N/A | ~1500 bps | Very High | Attribute-controlled VC |

**Sources:** [models/codec/dualcodec/README.md:36-41]()

---

### Vocoder Inference Speed

Approximate relative speeds (normalized to HiFi-GAN):

| Vocoder | Relative Speed | Real-Time Factor | GPU Memory |
|---------|---------------|------------------|------------|
| MelGAN | 2.0x | >100x | Low |
| HiFi-GAN | 1.0x (baseline) | ~50x | Medium |
| BigVGAN | 0.8x | ~40x | High |
| Vocos | 0.9x | ~45x | High |
| WaveGlow | 0.1x | ~5x | Very High |
| Diffwave | 0.01x | <1x | Medium |
| WaveRNN | 0.3x | ~15x | Low |

*Real-Time Factor: How many times faster than real-time audio duration (higher is better)*

**Sources:** [README.md:94-101]()

---

## Summary

Neural audio codecs and supporting components form the foundation of Amphion's generation pipeline:

1. **Codecs** (DualCodec, FACodec) convert continuous audio to discrete tokens for efficient sequence modeling
2. **Tokenizers** provide multiple granularities of representation (content, content-style, prosody) for controllable generation
3. **Vocoders** synthesize high-quality waveforms from intermediate representations

The modular design allows researchers to:
- Mix and match components (e.g., different vocoders with the same generation model)
- Experiment with different tokenization schemes
- Train custom codecs on domain-specific data
- Optimize for different quality/speed trade-offs

**For next steps:**
- To learn how these components are used in TTS models, see [#3]()
- To understand voice conversion workflows, see [#4]()
- To explore training infrastructure, see [#7]()

**Sources:** [README.md:77-102](), [models/codec/dualcodec/README.md:1-256](), [models/svc/vevosing/README.md:1-289]()

---

