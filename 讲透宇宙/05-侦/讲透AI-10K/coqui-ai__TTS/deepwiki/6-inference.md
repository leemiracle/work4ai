<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 6 Inference · fetched 2026-11-19 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)

</details>



The Inference system within Coqui TTS enables converting text into speech using trained models. This page explains the architecture, components, and usage of the inference system for generating audio from text inputs. For information about training models, see [Training System](#5).

## Overview of the Inference Architecture

The inference pipeline in Coqui TTS connects multiple components to transform text into speech. The system supports both API-based and command-line usage, with different model architectures including end-to-end models (like VITS and XTTS) and two-stage models (TTS model + separate vocoder).

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface (tts)"]
        API["Python API (TTS)"]
        Server["TTS Server (tts-server)"]
    end
    
    subgraph "Core Components"
        Synth["Synthesizer"]
        MM["ModelManager"]
    end
    
    subgraph "TTS Models"
        TTSModel["TTS Model (Tacotron2/VITS/XTTS/etc.)"]
        Vocoder["Vocoder (optional)"]
        VCModel["Voice Conversion Model (optional)"]
    end
    
    subgraph "Processing"
        TextProc["Text Processing"]
        AudioProc["Audio Processing"]
    end
    
    CLI --> Synth
    API --> Synth
    Server --> Synth
    
    API --> MM
    Synth --> MM
    
    MM --> TTSModel
    MM --> Vocoder
    MM --> VCModel
    
    Synth --> TextProc
    Synth --> TTSModel
    Synth --> Vocoder
    Synth --> VCModel
    Synth --> AudioProc
```

Sources: [TTS/utils/synthesizer.py](). [TTS/utils/manage.py](), [TTS/api.py](), [TTS/bin/synthesize.py]()

## Key Components of the Inference System

### Synthesizer

The Synthesizer class is the core component that orchestrates the inference process. It coordinates loading models, processing text, generating spectrograms, and converting them to audio.

```mermaid
classDiagram
    class Synthesizer {
        +tts_model
        +vocoder_model
        +vc_model
        +output_sample_rate
        +_load_tts(checkpoint, config_path, use_cuda)
        +_load_vocoder(model_file, config, use_cuda)
        +_load_vc(checkpoint, config_path, use_cuda)
        +split_into_sentences(text)
        +tts(text, speaker_name, language_name, ...)
        +save_wav(wav, path, pipe_out)
        +voice_conversion(source_wav, target_wav)
    }
```

Sources: [TTS/utils/synthesizer.py:25-505]()

### ModelManager

The ModelManager class handles downloading, managing, and loading pre-trained models. It maintains a catalog of available models in a JSON file and can download models on demand.

```mermaid
classDiagram
    class ModelManager {
        +models_dict
        +output_prefix
        +read_models_file(file_path)
        +list_models()
        +list_tts_models()
        +list_vocoder_models()
        +list_vc_models()
        +download_model(model_name)
        +model_info_by_name(model_query_name)
        +model_info_by_idx(model_query)
    }
```

Sources: [TTS/utils/manage.py:30-626]()

### TTS API

The TTS class provides a high-level interface for using the TTS models. It abstracts away the details of model loading and inference.

```mermaid
classDiagram
    class TTS {
        +synthesizer
        +manager
        +model_name
        +models
        +is_multi_speaker
        +is_multi_lingual
        +speakers
        +languages
        +load_tts_model_by_name(model_name, gpu)
        +load_vc_model_by_name(model_name, gpu)
        +tts(text, speaker, language, ...)
        +tts_to_file(text, speaker, language, ..., file_path)
        +voice_conversion(source_wav, target_wav)
        +tts_with_vc(text, language, speaker_wav, ...)
    }
```

Sources: [TTS/api.py:15-459]()

## Inference Process

The inference process consists of several steps that transform text into audio. The exact steps depend on the model architecture being used.

```mermaid
sequenceDiagram
    participant User
    participant API as TTS API
    participant Synth as Synthesizer
    participant TTS as TTS Model
    participant Voc as Vocoder
    
    User->>API: tts(text, speaker, language)
    API->>Synth: tts(text, speaker_name, language_name)
    
    Note over Synth: Split text into sentences
    Synth->>Synth: split_into_sentences(text)
    
    loop For each sentence
        alt Using synthesize method
            Synth->>TTS: synthesize(text, config, ...)
        else Using synthesis helper
            Synth->>TTS: synthesis(model, text, CONFIG, ...)
        end
        TTS-->>Synth: outputs (model_outputs)
        
        alt Vocoder Available
            Note over Synth: Process spectrogram for vocoder
            Synth->>Synth: denormalize(mel_postnet_spec)
            Synth->>Synth: normalize(mel_postnet_spec)
            Synth->>Voc: inference(vocoder_input)
            Voc-->>Synth: waveform
        else Griffin-Lim
            Note over Synth: Use Griffin-Lim algorithm
            Synth->>Synth: inv_spectrogram(model_outputs)
        end
        
        alt Trim Silence Enabled
            Synth->>Synth: trim_silence(waveform)
        end
    end
    
    Synth-->>API: wav
    API-->>User: wav
```

Sources: [TTS/utils/synthesizer.py:257-505](), [TTS/tts/utils/synthesis.py:116-252]()

## Data Flow in Inference

This diagram shows how data flows through the inference system, from text input to audio output:

```mermaid
graph TD
    Text["Text Input"] --> TextProcessing["Text Processing"]
    TextProcessing --> TokenIDs["Token IDs"]
    
    subgraph "Speaker Input (optional)"
        SpeakerID["Speaker ID"] --> SpeakerInfo["Speaker Information"]
        SpeakerWav["Speaker WAV"] --> SpeakerEncoder["Speaker Encoder"]
        SpeakerEncoder --> SpeakerEmbedding["Speaker Embedding"]
        SpeakerEmbedding --> SpeakerInfo
    end
    
    subgraph "Language Input (optional)"
        LanguageID["Language ID"] --> LanguageInfo["Language Information"]
    end
    
    TokenIDs --> TTSModel["TTS Model"]
    SpeakerInfo --> TTSModel
    LanguageInfo --> TTSModel
    
    TTSModel --> ModelOutputs["Model Outputs"]
    ModelOutputs --> MelSpectrogram["Mel Spectrogram"]
    
    MelSpectrogram --> VocoderPrep["Vocoder Preparation"]
    VocoderPrep --> NormalizedSpec["Normalized Spectrogram"]
    NormalizedSpec --> Vocoder["Vocoder"]
    Vocoder --> Waveform["Audio Waveform"]
    
    Waveform --> PostProcessing["Post-processing"]
    PostProcessing --> FinalAudio["Final Audio"]
```

Sources: [TTS/utils/synthesizer.py:257-442](), [TTS/tts/utils/synthesis.py:116-252]()

## Using the Inference System

### Python API

The Python API provides a flexible way to use the inference system programmatically:

```python
import torch
from TTS.api import TTS

# Get device
device = "cuda" if torch.cuda.is_available() else "cpu"

# List available models
print(TTS().list_models())

# Initialize TTS with a specific model
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC").to(device)

# Simple inference
wav = tts.tts("Hello, world!")

# Save to file
tts.tts_to_file("Hello, world!", file_path="output.wav")

# Multi-speaker model with speaker selection
tts = TTS("tts_models/en/vctk/vits").to(device)
tts.tts_to_file("Hello world!", speaker="p225", file_path="output.wav")

# Voice cloning with XTTS
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
tts.tts_to_file("Hello world!", speaker_wav="reference.wav", language="en", file_path="output.wav")
```

Sources: [TTS/api.py:234-343](), [README.md:182-236]()

### Command Line Interface

The CLI provides a convenient way to use the inference system from the command line:

```bash
# List available models
tts --list_models

# Get model info
tts --model_info_by_name "tts_models/en/ljspeech/tacotron2-DDC"

# Simple inference
tts --text "Hello, world!" --out_path output.wav

# Use a specific model
tts --text "Hello, world!" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav

# Use a specific model and vocoder
tts --text "Hello, world!" \
    --model_name "tts_models/en/ljspeech/glow-tts" \
    --vocoder_name "vocoder_models/en/ljspeech/univnet" \
    --out_path output.wav

# Multi-speaker model
tts --model_name "tts_models/en/vctk/vits" --list_speaker_idxs  # list speakers
tts --text "Hello, world!" --model_name "tts_models/en/vctk/vits" --speaker_idx "p225" --out_path output.wav

# Voice cloning with speaker reference
tts --text "Hello, world!" \
    --model_name "tts_models/multilingual/multi-dataset/xtts_v2" \
    --speaker_wav "reference.wav" \
    --language "en" \
    --out_path output.wav
```

Sources: [TTS/bin/synthesize.py:144-492](), [README.md:266-387]()

### Server

The TTS server provides a web interface for inference:

```bash
# Start server with default model
tts-server

# Start server with a specific model
tts-server --model_name "tts_models/en/ljspeech/tacotron2-DDC"

# Start server with a specific model and vocoder
tts-server --model_name "tts_models/en/ljspeech/glow-tts" --vocoder_name "vocoder_models/en/ljspeech/univnet"
```

Sources: [README.md:82-110]()

## Advanced Features

### Voice Conversion

Voice conversion allows you to transform the voice in a source audio file to sound like the voice in a target audio file:

```mermaid
graph TD
    subgraph "Input Files"
        SourceWav["Source WAV"] --> SourceProc["Load Source Audio"]
        TargetWav["Target WAV"] --> TargetProc["Load Target Audio"]
    end
    
    SourceProc --> VCModel["Voice Conversion Model"]
    TargetProc --> VCModel
    
    VCModel --> ConvertedAudio["Converted Audio"]
    ConvertedAudio --> SaveWav["Save Output WAV"]
```

Example usage:

```python
# Python API
tts = TTS("voice_conversion_models/multilingual/vctk/freevc24").to(device)
tts.voice_conversion_to_file(source_wav="source.wav", target_wav="target.wav", file_path="output.wav")

# Command Line
tts --model_name "voice_conversion_models/multilingual/vctk/freevc24" \
    --source_wav source.wav \
    --target_wav target.wav \
    --out_path output.wav
```

Sources: [TTS/api.py:345-379](), [TTS/utils/synthesizer.py:253-255]()

### TTS with Voice Conversion

You can combine TTS with voice conversion to clone voices even with models that don't natively support voice cloning:

```mermaid
graph TD
    subgraph "Input"
        Text["Text Input"] --> TTSModel["TTS Model"]
        TargetWav["Target Speaker WAV"] --> VCModel["Voice Conversion Model"]
    end
    
    TTSModel --> TempWav["Temporary WAV"]
    TempWav --> VCModel
    
    VCModel --> ConvertedWav["Converted WAV (Cloned Voice)"]
```

Example usage:

```python
# Python API
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
tts.tts_with_vc_to_file("Hello, world!", speaker_wav="target.wav", file_path="output.wav")

# Command Line (with Fairseq models)
tts --model_name "tts_models/deu/fairseq/vits" \
    --text "Wie sage ich auf Italienisch, dass ich dich liebe?" \
    --speaker_wav target.wav \
    --out_path output.wav
```

Sources: [TTS/api.py:381-459](), [README.md:241-264]()

## Model Loading and Management

The ModelManager class handles the downloading, caching, and loading of models:

```mermaid
graph TD
    ModelName["Model Name"] --> MM["ModelManager"]
    
    subgraph "Model Loading Process"
        MM --> CheckCache["Check Local Cache"]
        CheckCache -->|Not Found| Download["Download Model Files"]
        CheckCache -->|Found| LoadModel["Load Model Files"]
        
        Download --> SaveCache["Save to Cache Directory"]
        SaveCache --> UpdatePaths["Update Paths in Config"]
        UpdatePaths --> LoadModel
        
        LoadModel --> LoadTTS["Load TTS Model"]
        LoadModel --> LoadVocoder["Load Vocoder (if needed)"]
    end
    
    LoadTTS --> InitSynthesizer["Initialize Synthesizer"]
    LoadVocoder --> InitSynthesizer
    
    InitSynthesizer --> Ready["Ready for Inference"]
```

The model cache directory is typically located at `~/.coqui/tts` and contains the model files organized by model type, language, dataset, and model name.

Sources: [TTS/utils/manage.py:30-626](), [TTS/utils/synthesizer.py:42-110](), [TTS/api.py:147-189]()

## Multi-Speaker and Multi-Lingual Models

For multi-speaker models, you can specify the speaker in several ways:

1. Using a speaker ID:
   ```python
   tts.tts_to_file("Hello world!", speaker="p225", file_path="output.wav")
   ```

2. Using a reference audio for voice cloning:
   ```python
   tts.tts_to_file("Hello world!", speaker_wav="reference.wav", file_path="output.wav")
   ```

For multi-lingual models, you specify the language:
```python
tts.tts_to_file("Hello world!", language="en", file_path="output.wav")
```

Some models like XTTS support both speaker reference and language selection:
```python
tts.tts_to_file("Hello world!", speaker_wav="reference.wav", language="en", file_path="output.wav")
```

Sources: [TTS/utils/synthesizer.py:293-365](), [TTS/api.py:237-288]()

## Conclusion

The Inference system in Coqui TTS provides a flexible and powerful way to generate speech from text using various models and interfaces. The system can handle single-speaker, multi-speaker, and multi-lingual models, as well as voice conversion and voice cloning. Whether using the Python API, command-line interface, or web server, the system makes it easy to produce high-quality synthesized speech.

---

