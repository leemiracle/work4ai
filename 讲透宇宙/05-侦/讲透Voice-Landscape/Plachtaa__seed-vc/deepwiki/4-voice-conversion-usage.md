<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 4 Voice Conversion Usage · fetched 2026-12-09 -->

# Voice Conversion Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [inference.py](inference.py)

</details>



This document provides a comprehensive guide on how to use the voice conversion capabilities of Seed-VC. It covers regular voice conversion, singing voice conversion, and real-time voice conversion using both command-line interfaces and graphical user interfaces. For installation instructions, see [Installation and Setup](#1.1). For details on model architectures, see [Voice Conversion Models](#2).

## Voice Conversion Pipeline Overview

Voice conversion in Seed-VC follows a general pipeline that extracts content from source audio, style/timbre from reference audio, and synthesizes new audio that preserves the content of the source while adopting the voice characteristics of the reference. The system is designed for zero-shot operation, meaning it can convert voices without specific training on those voices.

```mermaid
flowchart LR
    subgraph "Input"
        Source["Source Audio"]
        Target["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        Source --> ContentEncoder["Content Encoder<br/>(Whisper/XLSR/ASTRAL)"]
        Target --> ContentEncoder
        Target --> StyleEncoder["Style Extraction<br/>(CAMPPlus)"]
        Source --> F0Extract["F0 Extraction<br/>(RMVPE)"]
        Target --> F0Extract
    end
    
    subgraph "Voice Conversion"
        ContentEncoder --> LengthReg["Length Regulator"]
        F0Extract --> |"Optional"| LengthReg
        LengthReg --> DiffModel["Diffusion Model<br/>(DiT/CFM)"]
        StyleEncoder --> DiffModel
    end
    
    subgraph "Audio Synthesis"
        DiffModel --> Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
        Vocoder --> Output["Output Audio"]
    end
```

Sources: [README.md:38-45](), [inference.py:242-256]()

The Seed-VC system offers four different models designed for different voice conversion purposes:

| Version | Model Name | Purpose | Best For | Content Encoder | Vocoder |
|---------|------------|---------|----------|-----------------|---------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Voice Conversion (VC) | Real-time conversion | XLSR-large | HIFT |
| v1.0 | seed-uvit-whisper-small-wavenet | Voice Conversion (VC) | Offline conversion | Whisper-small | BigVGAN |
| v1.0 | seed-uvit-whisper-base | Singing Voice Conversion (SVC) | Singing voices | Whisper-small | BigVGAN |
| v2.0 | hubert-bsqvae-small | Voice & Accent Conversion (VC) | Suppressing source speaker traits | ASTRAL-Quantization | BigVGAN |

Sources: [README.md:38-45]()

## Command Line Interface

Seed-VC provides command-line interfaces for both V1 and V2 models to perform voice conversion.

### Regular Voice Conversion (V1)

For V1 models, use the `inference.py` script. This is suitable for both regular voice conversion and singing voice conversion depending on your parameter settings.

```mermaid
flowchart TD
    Start["Start"] --> LoadModels["load_models()"]
    LoadModels --> ProcessAudio["Process Source & Reference Audio"]
    ProcessAudio --> ExtractSemantics["Extract Semantic Content<br/>(semantic_fn)"]
    ProcessAudio --> ExtractStyle["Extract Style<br/>(campplus_model)"]
    
    ExtractSemantics --> CheckF0["F0 Condition?"]
    CheckF0 -->|"Yes"| ExtractF0["Extract F0<br/>(f0_fn)"]
    ExtractF0 --> AdjustF0["Adjust F0<br/>(Optional)"]
    CheckF0 -->|"No"| LengthRegulator["Length Regulation"]
    AdjustF0 --> LengthRegulator
    
    LengthRegulator --> DiffusionModel["Apply Diffusion Model<br/>(model.cfm.inference)"]
    ExtractStyle --> DiffusionModel
    DiffusionModel --> Vocoder["Apply Vocoder<br/>(vocoder_fn)"]
    Vocoder --> SaveOutput["Save Output Audio"]
    SaveOutput --> End["End"]
```

Sources: [inference.py:257-407]()

Basic command for voice conversion:

```bash
python inference.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

Key parameters:
- `--diffusion-steps`: Number of diffusion steps (default: 25, higher for better quality)
- `--length-adjust`: Length adjustment factor (default: 1.0)
- `--inference-cfg-rate`: Controls output content faithfulness (default: 0.7)
- `--f0-condition`: Whether to use F0 condition (set to True for singing voice conversion)
- `--auto-f0-adjust`: Auto-adjust source pitch to target pitch level
- `--semi-tone-shift`: Pitch shift in semitones for singing voice conversion

Sources: [README.md:51-77]()

### V2 Model Voice Conversion

For V2 models which offer improved voice and accent conversion, use the `inference_v2.py` script:

```bash
python inference_v2.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

V2-specific parameters:
- `--intelligibility-cfg-rate`: Controls how clear the output linguistic content is (0.0-1.0)
- `--similarity-cfg-rate`: Controls how similar the output voice is to the reference (0.0-1.0)
- `--convert-style`: Whether to use AR model for accent & emotion conversion
- `--anonymization-only`: Ignore reference audio and anonymize source speech
- `--top-p`, `--temperature`, `--repetition-penalty`: Control AR model generation behavior

Sources: [README.md:79-95]()

## Web User Interfaces

Seed-VC provides several web user interfaces for different voice conversion needs.

```mermaid
flowchart TD
    subgraph "Web User Interfaces"
        AppVC["app_vc.py<br/>(Regular Voice Conversion)"] --> SeedVCWrapper["SeedVCWrapper"]
        AppSVC["app_svc.py<br/>(Singing Voice Conversion)"] --> SeedVCWrapper
        AppVCV2["app_vc_v2.py<br/>(V2 Voice & Style Conversion)"] --> V2Wrapper["VC Wrapper (V2)"]
        AppIntegrated["app.py<br/>(Integrated UI)"] --> SeedVCWrapper
        AppIntegrated --> V2Wrapper
    end
    
    subgraph "Conversion Functions"
        SeedVCWrapper --> ConvertVoiceV1["convert_voice()<br/>V1 Processing Pipeline"]
        V2Wrapper --> ConvertVoiceV2["convert_voice_with_streaming()<br/>V2 Processing Pipeline"]
    end
    
    subgraph "Shared Components"
        ConvertVoiceV1 --> ModelV1["V1 Models<br/>(DiT-based)"]
        ConvertVoiceV2 --> ModelV2["V2 Models<br/>(CFM/AR-based)"]
    end
```

Sources: [app.py:47-98]()

### Regular Voice Conversion Web UI

To launch the web UI for regular voice conversion:

```bash
python app_vc.py
```

This will start a Gradio interface on `http://localhost:7860/` where you can:
1. Upload source audio (the content you want to convert)
2. Upload reference audio (the voice you want to imitate)
3. Adjust parameters like diffusion steps and length adjustment
4. Run the conversion and receive both streaming and complete output

Sources: [README.md:98-106]()

### Singing Voice Conversion Web UI

For singing voice conversion, use:

```bash
python app_svc.py
```

This interface is specifically optimized for singing voice conversion with appropriate default parameters.

Sources: [README.md:107-112]()

### V2 Model Web UI

For V2 model interface which provides improved voice and accent conversion:

```bash
python app_vc_v2.py
```

This interface includes additional parameters specific to V2 models such as intelligibility and similarity CFG rates.

Sources: [README.md:114-121]()

### Integrated Web UI

To access all conversion models in a single interface:

```bash
python app.py --enable-v1 --enable-v2
```

This creates a tabbed interface with access to both V1 and V2 models. If you have limited memory, you can disable one set by removing either `--enable-v1` or `--enable-v2`.

Sources: [app.py:210-250](), [README.md:122-127]()

## Real-time Voice Conversion

Seed-VC supports real-time voice conversion with low latency, suitable for online meetings, gaming, and live streaming.

```mermaid
flowchart TD
    subgraph "Real-time GUI Components"
        GUI["real-time-gui.py"] --> AudioCapture["Audio Capture<br/>(Input Device)"]
        GUI --> VAD["Voice Activity Detection"]
        GUI --> Chunks["Audio Chunking"]
        GUI --> BufferMgmt["Buffer Management"]
        GUI --> Crossfade["Crossfade Mechanism"]
        GUI --> AudioOutput["Audio Output<br/>(Output Device)"]
    end
    
    subgraph "Processing Pipeline"
        AudioCapture --> VAD
        VAD --> |"Speech Detected"| Chunks
        Chunks --> |"Fixed Length Blocks"| VCEngine["Voice Conversion Engine<br/>(seed-uvit-tat-xlsr-tiny)"]
        VCEngine --> BufferMgmt
        BufferMgmt --> Crossfade
        Crossfade --> AudioOutput
    end
    
    AudioCapture -.-> |"Reference Audio<br/>(One-time)"| VCEngine
```

Sources: [README.md:129-156]()

To launch the real-time voice conversion GUI:

```bash
python real-time-gui.py
```

Key parameters for real-time conversion:
- `Diffusion Steps`: Usually set to 4-10 for fastest inference
- `Inference CFG Rate`: Controls output quality (set to 0.0 for 1.5x speed-up)
- `Block Time`: Time length of each audio chunk (must be greater than inference time)
- `Crossfade Length`: Time length of crossfade between audio chunks
- `Extra context`: Additional context for stability (increases inference time)

The overall latency is approximately: Block Time × 2 + Extra context (right) + Device delay (~100ms).

For best performance, we recommend using the `seed-uvit-tat-xlsr-tiny` model which is optimized for real-time applications.

Sources: [README.md:129-156]()

## Parameter Reference

### Common Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| `diffusion-steps` | Number of diffusion steps | 10-50 | Higher values improve quality but increase processing time |
| `length-adjust` | Length adjustment factor | 0.5-2.0 | <1.0 speeds up speech, >1.0 slows down speech |
| `inference-cfg-rate` | Controls content faithfulness | 0.0-1.0 | Higher values preserve more source content |

### Singing Voice Conversion Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| `f0-condition` | Enable F0 conditioning | True for singing | Must be True for singing voice conversion |
| `auto-f0-adjust` | Auto adjust pitch level | True/False | Matches source pitch to target pitch level |
| `semi-tone-shift` | Pitch shift amount | -24 to 24 | Shifts pitch by semitones (e.g., -12 for one octave down) |

### V2 Model Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| `intelligibility-cfg-rate` | Controls pronunciation clarity | 0.0-1.0 | Higher values improve intelligibility |
| `similarity-cfg-rate` | Controls voice similarity | 0.0-1.0 | Higher values increase similarity to reference |
| `convert-style` | Enable style conversion | True/False | When True, converts accent & emotion |
| `anonymization-only` | Anonymize without reference | True/False | When True, converts to "average voice" |
| `top-p` | Controls AR model diversity | 0.5-1.0 | Higher values increase output diversity |
| `temperature` | Controls AR model randomness | 0.7-1.2 | Higher values increase randomness |
| `repetition-penalty` | Penalizes repetition | 1.0-1.5 | Higher values reduce repetition |

Sources: [README.md:51-77](), [README.md:79-95](), [README.md:147-155]()

## Usage Examples

### Basic Voice Conversion

```bash
python inference.py \
  --source examples/source/source_s1.wav \
  --target examples/reference/s1p1.wav \
  --output ./output \
  --diffusion-steps 25 \
  --length-adjust 1.0 \
  --inference-cfg-rate 0.7 \
  --f0-condition False
```

### Singing Voice Conversion

```bash
python inference.py \
  --source examples/source/song_vocal.wav \
  --target examples/reference/voice_sample.wav \
  --output ./output \
  --diffusion-steps 50 \
  --length-adjust 1.0 \
  --inference-cfg-rate 0.7 \
  --f0-condition True \
  --auto-f0-adjust False \
  --semi-tone-shift 0
```

### V2 Voice and Accent Conversion

```bash
python inference_v2.py \
  --source examples/source/source_s1.wav \
  --target examples/reference/s1p1.wav \
  --output ./output \
  --diffusion-steps 30 \
  --length-adjust 1.0 \
  --intelligibility-cfg-rate 0.7 \
  --similarity-cfg-rate 0.7 \
  --convert-style true
```

Sources: [README.md:51-77](), [README.md:79-95]()

---

Voice conversion in Seed-VC is a flexible process that can be adapted to various use cases, from changing a speaking voice to match a reference speaker to converting singing voices while preserving musical qualities. The choice between V1 and V2 models, as well as the specific parameter settings, should be guided by your specific requirements for voice similarity, content preservation, and processing speed.

---

