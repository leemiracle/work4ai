<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla/TTS · page 3 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/bin/__init__.py](TTS/bin/__init__.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/server/README.md](TTS/server/README.md)
- [TTS/server/conf.json](TTS/server/conf.json)
- [TTS/server/server.py](TTS/server/server.py)
- [TTS/server/static/TTS_circle.png](TTS/server/static/TTS_circle.png)
- [TTS/server/templates/details.html](TTS/server/templates/details.html)
- [TTS/server/templates/index.html](TTS/server/templates/index.html)
- [TTS/tts/utils/generic_utils.py](TTS/tts/utils/generic_utils.py)
- [TTS/utils/io.py](TTS/utils/io.py)

</details>



This page provides an overview of the various model architectures implemented in Mozilla TTS. It covers the core model types used in the Text-to-Speech pipeline, their relationships, and key characteristics. For detailed information about training specific models, see [Training](#5); for usage in deployment scenarios, see [Deployment](#6).

## Purpose and Components

Mozilla TTS implements a two-stage approach to speech synthesis:

1. **Text-to-Spectrogram (TTS) Models**: Convert text input to mel spectrograms
2. **Vocoder Models**: Transform mel spectrograms into audible waveforms
3. **Speaker Encoder Models**: Generate speaker embeddings for multi-speaker synthesis

Together, these models form a complete pipeline for generating natural-sounding speech from text input.

## Model Architecture Overview

### TTS Pipeline Architecture

```mermaid
graph TD
    TextInput["Text Input"] --> TTS["TTS Models"]
    TTS --> |"Mel Spectrogram"| Vocoder["Vocoder Models"]
    Vocoder --> |"Waveform"| Audio["Audio Output"]
    
    SpeakerEncoder["Speaker Encoder"] -.->|"Speaker Embedding"| TTS
    
    subgraph "TTS Models"
        Tacotron["Tacotron"]
        Tacotron2["Tacotron2"]
        GlowTTS["Glow-TTS"]
        SpeedySpeech["SpeedySpeech"]
    end
    
    subgraph "Vocoder Models"
        MelGAN["MelGAN"]
        MBMG["MultiBand-MelGAN"]
        PWGAN["ParallelWaveGAN"]
        WaveRNN["WaveRNN"]
        WaveGrad["WaveGrad"]
    end
```

Sources: [README.md:54-92](), [TTS/bin/synthesize.py:176-214]()

### Model Implementation and Initialization

```mermaid
graph LR
    ConfigJson["config.json"] --> |"load_config()"| ModelConfig["Model Config"]
    ModelConfig --> |"setup_model()"| ModelInit["Model Initialization"]
    
    ModelInit --> TTSModel["TTS Model"]
    ModelInit --> VocoderModel["Vocoder Model"]
    
    TTSModel --> |"tts()"| Synthesizer["Synthesizer"]
    VocoderModel --> |"vocoder_infer()"| Synthesizer
    
    Synthesizer --> CLI["Command Line Interface"]
    Synthesizer --> Server["Web Server API"]
    
    SpeakerEmbedding["Speaker Embedding"] -.-> TTSModel
```

Sources: [TTS/tts/utils/generic_utils.py:47-135](), [TTS/bin/synthesize.py:176-214](), [TTS/server/server.py:77-108]()

## Text-to-Spectrogram (TTS) Models

Mozilla TTS implements several text-to-spectrogram models that convert text into mel spectrograms:

### Model Comparison

| Model | Type | Inference Speed | Training Difficulty | Key Features |
|-------|------|----------------|---------------------|--------------|
| Tacotron | Autoregressive | Slow | Moderate | Original sequence-to-sequence with attention |
| Tacotron2 | Autoregressive | Slow | Moderate | Improved attention and audio quality |
| Glow-TTS | Non-autoregressive | Fast | High | Parallel generation with flow-based architecture |
| SpeedySpeech | Non-autoregressive | Fast | Moderate | Lightweight model optimized for speed |

Sources: [README.md:69-74](), [TTS/tts/utils/generic_utils.py:47-135]()

### Tacotron and Tacotron2

Tacotron and Tacotron2 are sequence-to-sequence models with attention mechanisms that generate mel spectrograms frame by frame.

```mermaid
graph TD
    Text["Text Input"] --> Encoder["Encoder"]
    Encoder --> Attention["Attention Mechanism"]
    
    Attention --> Decoder["Decoder"]
    Decoder --> PostNet["PostNet"]
    PostNet --> MelSpec["Mel Spectrogram"]
    
    StopNet["StopNet"] --> |"End Detection"| Decoder
    
    SpeakerEmbed["Speaker Embedding"] -.-> Encoder
    GST["Global Style Tokens"] -.-> Attention
```

Key configurations:
- `r`: Reduction factor (frames predicted per decoder step)
- `attention_type`: Options include 'graves', 'original', 'dynamic_convolution' 
- `forward_attn`: Enable forward attention for better alignment
- `double_decoder_consistency`: Improves attention tracking consistency
- `separate_stopnet`: Separate network for end-of-sequence detection

Sources: [TTS/tts/utils/generic_utils.py:51-103](), [README.md:76-80]()

### Glow-TTS

Glow-TTS is a flow-based non-autoregressive model that enables faster inference through parallel generation.

```mermaid
graph TD
    Text["Text Input"] --> TextEncoder["Text Encoder"]
    TextEncoder --> DurationPredictor["Duration Predictor"]
    DurationPredictor --> LengthRegulator["Length Regulator"]
    LengthRegulator --> FlowDecoder["Flow Decoder"]
    FlowDecoder --> MelSpec["Mel Spectrogram"]
    
    SpeakerEmbed["Speaker Embedding"] -.-> TextEncoder
```

Key configurations:
- `hidden_channels_enc`: Encoder hidden channels
- `hidden_channels_dec`: Decoder hidden channels
- `hidden_channels_dp`: Duration predictor hidden channels
- `encoder_type`: Type of encoder architecture
- `num_flow_blocks_dec`: Number of flow blocks in decoder

Sources: [TTS/tts/utils/generic_utils.py:104-124](), [README.md:73]()

### SpeedySpeech

SpeedySpeech is a non-autoregressive model designed for fast, efficient inference.

```mermaid
graph TD
    Text["Text Input"] --> Encoder["Encoder"]
    Encoder --> DurationPredictor["Duration Predictor"]
    DurationPredictor --> LengthRegulator["Length Regulator"]
    LengthRegulator --> Decoder["Decoder"]
    Decoder --> MelSpec["Mel Spectrogram"]
```

Key configurations:
- `hidden_channels`: Number of hidden channels
- `positional_encoding`: Positional encoding method
- `encoder_type` and `encoder_params`: Encoder architecture
- `decoder_type` and `decoder_params`: Decoder architecture

Sources: [TTS/tts/utils/generic_utils.py:125-134](), [README.md:74]()

## Vocoder Models

Vocoder models convert mel spectrograms into audio waveforms. Mozilla TTS supports both autoregressive and non-autoregressive vocoder architectures.

### Vocoder Comparison

| Model | Type | Inference Speed | Audio Quality | Key Features |
|-------|------|----------------|---------------|--------------|
| MelGAN | GAN-based, non-autoregressive | Fast | Good | Fully convolutional |
| MultiBandMelGAN | GAN-based, non-autoregressive | Very Fast | Good | Multi-band processing |
| ParallelWaveGAN | GAN-based, non-autoregressive | Fast | Very Good | Multi-resolution STFT loss |
| WaveRNN | Autoregressive | Moderate | Excellent | High-quality synthesis |
| WaveGrad | Diffusion-based | Adjustable | Excellent | Quality/speed trade-off |

Sources: [README.md:86-92]()

### GAN-based Vocoders

MelGAN, MultiBandMelGAN, and ParallelWaveGAN use generative adversarial networks for non-autoregressive waveform generation.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> Upsampling["Upsampling Network"]
    Upsampling --> ResBlocks["Residual Blocks"]
    ResBlocks --> WaveformGen["Waveform Generator"]
    WaveformGen --> Audio["Audio Waveform"]
    
    Audio --> Discriminator["Discriminator"]
    Discriminator --> |"Adversarial Loss"| WaveformGen
```

Sources: [README.md:87-89]()

### WaveRNN

WaveRNN is an autoregressive neural vocoder that generates high-quality audio waveforms.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> UpsampleNet["Upsample Network"]
    UpsampleNet --> CondStack["Conditioning Stack"]
    
    CondStack --> RNN["RNN Layer"]
    RNN --> SplitOutputs["Split Outputs"]
    
    SplitOutputs --> CoarseLogits["Coarse Logits"]
    SplitOutputs --> FineLogits["Fine Logits"]
    
    CoarseLogits --> Sampling["Sampling"]
    FineLogits --> Sampling
    
    Sampling --> Audio["Audio Waveform"]
```

Sources: [README.md:91]()

### WaveGrad

WaveGrad is a diffusion-based model that generates waveforms through an iterative denoising process.

```mermaid
graph TD
    MelSpec["Mel Spectrogram"] --> Conditioning["Conditioning Network"]
    Noise["Random Noise"] --> DiffusionProcess["Diffusion Process"]
    Conditioning --> DiffusionProcess
    DiffusionProcess --> |"Iterative Denoising"| Audio["Audio Waveform"]
```

Sources: [README.md:92]()

## Speaker Encoder Models

Speaker encoder models generate fixed-dimension embeddings that represent speaker characteristics, enabling multi-speaker synthesis and voice cloning capabilities.

```mermaid
graph TD
    RefAudio["Reference Audio"] --> MFCC["MFCC Features"]
    MFCC --> Encoder["Speaker Encoder"]
    Encoder --> Embedding["Speaker Embedding"]
    
    Embedding --> |"Conditions"| TTSModel["TTS Model"]
```

Mozilla TTS implements two main speaker encoder approaches:
- **GE2E (Generalized End-to-End)**: Uses generalized end-to-end loss for speaker verification
- **Angular Loss**: Uses angular prototypical loss for improved speaker discrimination

Speaker embeddings can be integrated with all TTS models to enable multi-speaker synthesis.

Sources: [README.md:82-84]()

## Model Configuration and Initialization

Models are configured through JSON configuration files that define architecture parameters, training settings, and audio processing options. The initialization process loads these configurations and constructs the appropriate model architecture.

Key steps in model initialization:
1. Load configuration file with `load_config()`
2. Initialize model with `setup_model()`
3. Load model weights from checkpoints
4. Create a Synthesizer that combines TTS and vocoder models

Sources: [TTS/utils/io.py:33-48](), [TTS/tts/utils/generic_utils.py:47-135](), [TTS/bin/synthesize.py:146-177]()

## Model Usage and Interfaces

Mozilla TTS provides multiple interfaces for using the trained models:

### Command Line Interface

The CLI provides easy access to TTS functionality for generating speech with pre-trained or custom models:

```bash
tts --text "Text for TTS" \
    --model_name "<type>/<language>/<dataset>/<model_name>" \
    --vocoder_name "<type>/<language>/<dataset>/<model_name>" \
    --out_path output/speech.wav
```

Sources: [TTS/bin/synthesize.py:16-214](), [README.md:156-189]()

### Web Server API

The server component provides a web interface for TTS services:

```bash
python TTS/server/server.py \
    --model_name "tts_models/en/ljspeech/tacotron2-DCA" \
    --vocoder_name "vocoder_models/en/ljspeech/multiband-melgan"
```

This exposes an API endpoint at `/api/tts` for text-to-speech conversion.

Sources: [TTS/server/server.py:1-116](), [TTS/server/README.md:1-66]()

### Python API

For programmatic access, the Synthesizer class provides a Python API:

```python
from TTS.utils.synthesizer import Synthesizer

synthesizer = Synthesizer(
    tts_checkpoint="path/to/model.pth.tar",
    tts_config="path/to/config.json",
    vocoder_checkpoint="path/to/vocoder.pth.tar",
    vocoder_config="path/to/vocoder_config.json"
)

wav = synthesizer.tts("Text to be synthesized")
```

Sources: [TTS/bin/synthesize.py:176-214](), [TTS/server/server.py:77-108]()

## Pre-trained Models

Mozilla TTS provides numerous pre-trained models for different languages and datasets. These are stored in a model registry defined in the `.models.json` file and can be accessed by name. Available models can be listed with:

```bash
tts --list_models
```

Sources: [TTS/bin/synthesize.py:146-164](), [TTS/.models.json:1-77]()

---

