<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 3 Model Components · fetched 2026-12-09 -->

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/models/ace_step_transformer.py](acestep/models/ace_step_transformer.py)
- [acestep/models/config.json](acestep/models/config.json)
- [acestep/models/lyrics_utils/lyric_encoder.py](acestep/models/lyrics_utils/lyric_encoder.py)
- [acestep/music_dcae/music_dcae_pipeline.py](acestep/music_dcae/music_dcae_pipeline.py)
- [acestep/music_dcae/music_vocoder.py](acestep/music_dcae/music_vocoder.py)

</details>



This page provides an overview of the three core neural network components that power ACE-Step's music generation capabilities. For detailed documentation of individual components, see [ACEStepTransformer2DModel](#3.1), [Music DCAE](#3.2), and [Text and Lyric Processing](#3.3). For information about how these components are orchestrated during generation, see [Pipeline Architecture and Components](#2.1).

## Component Architecture

ACE-Step's architecture separates music generation into three specialized neural network components that operate in different representation spaces:

```mermaid
graph TB
    subgraph "Input Space"
        TEXT["Text Prompt<br/>(String)"]
        LYRICS["Lyrics<br/>(Multilingual String)"]
        SPEAKER["Speaker ID<br/>(Integer)"]
        AUDIO_IN["Audio Input<br/>(48kHz Stereo)"]
    end
    
    subgraph "Encoding Components"
        UMT5["UMT5EncoderModel<br/>acestep/pipeline_ace_step.py:221-230"]
        TOKENIZER["VoiceBpeTokenizer<br/>acestep/pipeline_ace_step.py:219"]
        DCAE_ENC["DCAE Encoder<br/>MusicDCAE.encode()"]
    end
    
    subgraph "Core Generation"
        TRANSFORMER["ACEStepTransformer2DModel<br/>24-28 Layers<br/>acestep/models/ace_step_transformer.py:206-208"]
    end
    
    subgraph "Decoding Components"
        DCAE_DEC["DCAE Decoder<br/>MusicDCAE.decode()"]
        VOCODER["ADaMoSHiFiGANV1<br/>music_dcae/music_vocoder.py:492-493"]
    end
    
    subgraph "Latent Space"
        LATENTS["Latent Tensors<br/>N x 8 x 16 x T<br/>44100Hz / 512 / 8"]
    end
    
    subgraph "Output Space"
        MEL["Mel Spectrograms<br/>128 Bands"]
        AUDIO_OUT["Audio Output<br/>(48kHz Stereo)"]
    end
    
    TEXT --> UMT5
    LYRICS --> TOKENIZER
    SPEAKER --> TRANSFORMER
    AUDIO_IN --> DCAE_ENC
    
    UMT5 --> TRANSFORMER
    TOKENIZER --> TRANSFORMER
    DCAE_ENC --> LATENTS
    
    LATENTS --> TRANSFORMER
    TRANSFORMER --> LATENTS
    
    LATENTS --> DCAE_DEC
    DCAE_DEC --> MEL
    MEL --> VOCODER
    VOCODER --> AUDIO_OUT
```

**Sources:** [acestep/pipeline_ace_step.py:95-237](), [acestep/models/ace_step_transformer.py:206-327](), [acestep/music_dcae/music_dcae_pipeline.py:30-61]()

## Component Initialization

The three core components are loaded during pipeline initialization in `ACEStepPipeline.__init__()` and configured via the `load_checkpoint()` method:

```mermaid
sequenceDiagram
    participant INIT as ACEStepPipeline.__init__
    participant LOAD as load_checkpoint
    participant HF as Hugging Face Hub
    participant DCAE as MusicDCAE
    participant TRANS as ACEStepTransformer2DModel
    participant TEXT as UMT5EncoderModel
    
    INIT->>LOAD: checkpoint_dir
    LOAD->>HF: snapshot_download(REPO_ID)
    HF-->>LOAD: checkpoint paths
    
    LOAD->>TRANS: from_pretrained(ace_step_transformer/)
    TRANS-->>LOAD: transformer instance
    
    LOAD->>DCAE: __init__(dcae_checkpoint_path, vocoder_checkpoint_path)
    DCAE-->>LOAD: dcae instance
    
    LOAD->>TEXT: from_pretrained(umt5-base/)
    TEXT-->>LOAD: text_encoder instance
    
    LOAD->>INIT: self.ace_step_transformer, self.music_dcae, self.text_encoder_model
```

**Sources:** [acestep/pipeline_ace_step.py:182-237]()

### Checkpoint Structure

The model checkpoints are organized in the following directory structure downloaded from Hugging Face Hub (`ACE-Step/ACE-Step-v1-3.5B`):

| Directory | Component | Size | Format |
|-----------|-----------|------|--------|
| `ace_step_transformer/` | ACEStepTransformer2DModel | ~3.5B params | Diffusers format |
| `music_dcae_f8c8/` | DCAE Encoder/Decoder | ~100M params | Diffusers AutoencoderDC |
| `music_vocoder/` | ADaMoSHiFiGANV1 | ~50M params | Diffusers format |
| `umt5-base/` | UMT5EncoderModel | ~250M params | Transformers format |

**Sources:** [acestep/pipeline_ace_step.py:89-90](), [acestep/pipeline_ace_step.py:157-180](), [acestep/models/config.json:1-23]()

## Data Flow Through Components

### Forward Pass (Inference)

The following sequence diagram illustrates how data flows through the three components during a single diffusion step:

```mermaid
sequenceDiagram
    participant USER as User Input
    participant PIPE as ACEStepPipeline
    participant TEXT_ENC as text_encoder_model
    participant LYRIC_TOK as lyric_tokenizer
    participant TRANS as ace_step_transformer
    participant DCAE as music_dcae
    participant VOC as vocoder
    
    USER->>PIPE: prompt, lyrics, duration
    
    PIPE->>TEXT_ENC: get_text_embeddings(prompt)
    TEXT_ENC-->>PIPE: encoder_text_hidden_states (N x T x 768)
    
    PIPE->>LYRIC_TOK: tokenize_lyrics(lyrics)
    LYRIC_TOK-->>PIPE: lyric_token_ids (N x T)
    
    loop Diffusion Steps (60 iterations)
        PIPE->>TRANS: forward(latents, timestep, text_embeds, lyric_tokens)
        TRANS-->>PIPE: noise_prediction (N x 8 x 16 x T)
        PIPE->>PIPE: scheduler.step(noise_pred)
    end
    
    PIPE->>DCAE: decode(latents)
    DCAE->>DCAE: dcae.decoder(latents)
    DCAE->>VOC: vocoder.decode(mel)
    VOC-->>DCAE: waveform (N x 2 x Samples)
    DCAE-->>PIPE: sr=44100, pred_wavs
    
    PIPE-->>USER: audio files
```

**Sources:** [acestep/pipeline_ace_step.py:811-927](), [acestep/models/ace_step_transformer.py:528-568](), [acestep/music_dcae/music_dcae_pipeline.py:114-144]()

### Encoding Phase

The encoding phase converts raw inputs into latent representations:

| Component | Input | Output | Shape Transformation |
|-----------|-------|--------|---------------------|
| `UMT5EncoderModel` | Text string | Text embeddings | `str` → `(N, T_text, 768)` |
| `VoiceBpeTokenizer` | Lyrics string | Token IDs | `str` → `(N, T_lyric)` |
| `ConformerEncoder` | Lyric tokens | Lyric embeddings | `(N, T_lyric)` → `(N, T_lyric, 1024)` |
| `MusicDCAE.encode()` | Audio waveform | Latent tensor | `(N, 2, 48000*T)` → `(N, 8, 16, T*44100/512/8)` |

**Sources:** [acestep/pipeline_ace_step.py:331-346](), [acestep/pipeline_ace_step.py:438-469](), [acestep/music_dcae/music_dcae_pipeline.py:76-112](), [acestep/models/ace_step_transformer.py:363-374]()

## Component Specifications

### ACEStepTransformer2DModel

The transformer operates in latent space and performs noise prediction for the diffusion process.

**Architecture:**
- **Layers:** 24-28 `LinearTransformerBlock` layers [acestep/models/config.json:5]()
- **Attention heads:** 20-24 [acestep/models/config.json:8]()
- **Hidden dimension:** 1536-2560 [acestep/models/config.json:6]()
- **Attention head dimension:** 128 [acestep/models/config.json:7]()
- **Position encoding:** `Qwen2RotaryEmbedding` (RoPE) [acestep/models/ace_step_transformer.py:47-91]()
- **Patch size:** 16×1 (height × width) [acestep/models/config.json:18]()
- **Total parameters:** ~3.5 billion

**Key Components:**
- `PatchEmbed`: Converts latents to patches via early convolutions [acestep/models/ace_step_transformer.py:153-197]()
- `LinearTransformerBlock`: Self-attention + cross-attention + feed-forward [acestep/models/attention.py:1]()
- `T2IFinalLayer`: Unpatchifies output back to latent space [acestep/models/ace_step_transformer.py:93-151]()
- `ConformerEncoder`: Lyric encoding with multi-head attention [acestep/models/lyrics_utils/lyric_encoder.py:902-1018]()
- **SSL projection heads**: 2 projectors for MERT and mHuBERT [acestep/models/config.json:16]()

**Sources:** [acestep/models/ace_step_transformer.py:206-327](), [acestep/models/config.json:1-23]()

### MusicDCAE

The Deep Compression AutoEncoder handles bidirectional conversion between audio and latent representations.

**Architecture:**
- **Encoder:** `AutoencoderDC` from diffusers [acestep/music_dcae/music_dcae_pipeline.py:40]()
- **Decoder:** `AutoencoderDC` decoder [acestep/music_dcae/music_dcae_pipeline.py:121]()
- **Vocoder:** `ADaMoSHiFiGANV1` (ConvNeXt backbone + HiFiGAN generator) [acestep/music_dcae/music_vocoder.py:492-493]()
- **Compression ratio:** 8× temporal (512 audio samples → 1 latent frame) [acestep/music_dcae/music_dcae_pipeline.py:58]()
- **Latent channels:** 8 [acestep/models/config.json:4]()
- **Scale factor:** 0.1786 [acestep/music_dcae/music_dcae_pipeline.py:59]()
- **Shift factor:** -1.9091 [acestep/music_dcae/music_dcae_pipeline.py:60]()

**Audio Specifications:**
- **Input sample rate:** 48kHz (configurable via `source_sample_rate`) [acestep/music_dcae/music_dcae_pipeline.py:44]()
- **Internal sample rate:** 44.1kHz [acestep/music_dcae/music_dcae_pipeline.py:46]()
- **Mel bands:** 128
- **FFT parameters:** n_fft=2048, hop_length=512, win_length=2048

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:30-145](), [acestep/music_dcae/music_vocoder.py:492-572]()

### Text and Lyric Processing

Text and lyric encoding uses separate specialized models:

**UMT5 Text Encoder:**
- **Model:** `UMT5EncoderModel` (T5-style encoder-only) [acestep/pipeline_ace_step.py:221]()
- **Output dimension:** 768 [acestep/models/config.json:14]()
- **Max sequence length:** 256 tokens (configurable)
- **Purpose:** Encodes genre, style, BPM, and other textual prompts

**Lyric Tokenizer:**
- **Class:** `VoiceBpeTokenizer` [acestep/pipeline_ace_step.py:219]()
- **Supported languages:** 17 languages including Chinese, Japanese, Korean, English
- **Vocabulary size:** 6,693 tokens [acestep/models/config.json:21]()

**Lyric Encoder:**
- **Architecture:** `ConformerEncoder` (self-attention + convolution modules) [acestep/models/lyrics_utils/lyric_encoder.py:902]()
- **Hidden size:** 1024 [acestep/models/config.json:22]()
- **Features:** Relative positional encoding, feed-forward networks, convolution modules [acestep/models/lyrics_utils/lyric_encoder.py:7-179]()

**Sources:** [acestep/pipeline_ace_step.py:221-236](), [acestep/models/ace_step_transformer.py:288-293](), [acestep/models/lyrics_utils/lyric_encoder.py:902-1018](), [acestep/models/config.json:21-22]()

## Latent Space Representation

The latent space serves as the common representation where the diffusion process occurs:

```mermaid
graph LR
    subgraph "Audio Space"
        A1["48kHz Stereo<br/>N x 2 x 48000*T"]
        A2["44.1kHz Stereo<br/>N x 2 x 44100*T"]
    end
    
    subgraph "Mel Space"
        M["Mel Spectrogram<br/>N x 2 x 128 x (44100*T/512)"]
    end
    
    subgraph "Latent Space"
        L["Latent Tensor<br/>N x 8 x 16 x (44100*T/512/8)"]
    end
    
    A1 -->|"Resample"| A2
    A2 -->|"mel_transform"| M
    M -->|"dcae.encoder"| L
    
    L -->|"dcae.decoder"| M
    M -->|"vocoder.decode"| A2
    A2 -->|"Resample"| A1
```

**Latent Properties:**
- **Temporal compression:** 1 latent frame = 512 audio samples = 11.6ms @ 44.1kHz [acestep/music_dcae/music_dcae_pipeline.py:58]()
- **Channel count:** 8 independent channels [acestep/models/config.json:4]()
- **Height:** Fixed at 16 (after 16×1 patching becomes 1) [acestep/models/config.json:19]()
- **Width:** Variable based on duration (e.g., 30s audio → ~700 frames)
- **Normalization:** `(latents - shift_factor) * scale_factor` [acestep/music_dcae/music_dcae_pipeline.py:111]()

**Sources:** [acestep/music_dcae/music_dcae_pipeline.py:59-112](), [acestep/models/config.json:4-20]()

## Memory and Performance Characteristics

The three components have different memory and computational requirements:

| Component | VRAM Usage | Compute Intensity | Bottleneck |
|-----------|-----------|-------------------|------------|
| `text_encoder_model` | ~500 MB | Low (single forward pass) | I/O |
| `ace_step_transformer` | ~7-14 GB | Very High (60× forward passes) | Attention computation |
| `music_dcae` (encoder) | ~500 MB | Medium (single forward pass) | Convolution |
| `music_dcae` (decoder) | ~500 MB | Medium (single forward pass) | Convolution |
| `vocoder` | ~200 MB | Medium (single forward pass) | Convolution |

**Optimization Strategies:**
- **CPU Offloading:** Components can be moved to CPU when not in use via pipeline configuration [acestep/pipeline_ace_step.py:137-140]()
- **Torch Compile:** All three components support `torch.compile()` for speedup [acestep/pipeline_ace_step.py:201-214]()
- **Overlapped Decoding:** DCAE/vocoder can process long audio in overlapping windows [acestep/music_dcae/music_dcae_pipeline.py:146-353]()

**Sources:** [acestep/pipeline_ace_step.py:137-140](), [acestep/pipeline_ace_step.py:201-214](), [acestep/music_dcae/music_dcae_pipeline.py:146-353]()

## Model Loading and Device Management

Components are loaded with device and dtype management:

```mermaid
graph TB
    INIT["ACEStepPipeline.__init__<br/>device_id, dtype, cpu_offload"]
    
    LOAD["load_checkpoint()"]
    
    subgraph "Device Placement"
        CPU_OFF{"cpu_offload?"}
        DEVICE_TRANS["transformer.to(device/cpu)"]
        DEVICE_DCAE["music_dcae.to(device/cpu)"]
        DEVICE_TEXT["text_encoder.to(device/cpu)"]
    end
    
    subgraph "Compilation"
        COMPILE{"torch_compile?"}
        COMP_TRANS["torch.compile(transformer)"]
        COMP_DCAE["torch.compile(music_dcae)"]
        COMP_TEXT["torch.compile(text_encoder)"]
    end
    
    INIT --> LOAD
    LOAD --> CPU_OFF
    
    CPU_OFF -->|"True"| DEVICE_TRANS
    CPU_OFF -->|"False"| DEVICE_TRANS
    CPU_OFF -->|"True"| DEVICE_DCAE
    CPU_OFF -->|"False"| DEVICE_DCAE
    CPU_OFF -->|"True"| DEVICE_TEXT
    CPU_OFF -->|"False"| DEVICE_TEXT
    
    DEVICE_TRANS --> COMPILE
    DEVICE_DCAE --> COMPILE
    DEVICE_TEXT --> COMPILE
    
    COMPILE -->|"True"| COMP_TRANS
    COMPILE -->|"True"| COMP_DCAE
    COMPILE -->|"True"| COMP_TEXT
    
    COMP_TRANS --> READY["Components Ready"]
    COMP_DCAE --> READY
    COMP_TEXT --> READY
```

**Dtype Selection:**
- Default: `bfloat16` (best balance of precision and memory) [acestep/pipeline_ace_step.py:100-105]()
- Override: `ACE_PIPELINE_DTYPE` environment variable [acestep/pipeline_ace_step.py:102]()

**Sources:** [acestep/pipeline_ace_step.py:95-140](), [acestep/pipeline_ace_step.py:182-237]()

---

