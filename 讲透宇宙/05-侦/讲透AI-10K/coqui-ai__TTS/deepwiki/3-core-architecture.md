<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/configs/align_tts_config.py](TTS/tts/configs/align_tts_config.py)
- [TTS/tts/configs/fast_pitch_config.py](TTS/tts/configs/fast_pitch_config.py)
- [TTS/tts/configs/fast_speech_config.py](TTS/tts/configs/fast_speech_config.py)
- [TTS/tts/configs/glow_tts_config.py](TTS/tts/configs/glow_tts_config.py)
- [TTS/tts/configs/shared_configs.py](TTS/tts/configs/shared_configs.py)
- [TTS/tts/configs/speedy_speech_config.py](TTS/tts/configs/speedy_speech_config.py)
- [TTS/tts/configs/tacotron2_config.py](TTS/tts/configs/tacotron2_config.py)
- [TTS/tts/configs/tacotron_config.py](TTS/tts/configs/tacotron_config.py)
- [TTS/tts/layers/__init__.py](TTS/tts/layers/__init__.py)
- [TTS/tts/models/forward_tts.py](TTS/tts/models/forward_tts.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/tts/utils/visual.py](TTS/tts/utils/visual.py)
- [TTS/utils/io.py](TTS/utils/io.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)
- [tests/data_tests/test_samplers.py](tests/data_tests/test_samplers.py)

</details>



This document explains the core components and architecture of the Coqui TTS system, detailing how different parts interact to convert text into speech. For information about specific model architectures, see [Model Architectures](#4), and for the training system, see [Training System](#5).

## High-Level Overview

Coqui TTS is built around a modular architecture that separates text processing, model management, speech synthesis, and audio generation. This modular design allows for flexibility in replacing or extending components.

```mermaid
flowchart TD
    subgraph Components["Core Architecture Components"]
        API["TTS API Layer"]
        MM["Model Manager"]
        Synth["Synthesizer"]
        Models["TTS Models"]
        Vocoders["Vocoder Models"]
        TP["Text Processing"]
        AP["Audio Processing"]
    end

    User["User Interface\n(CLI/Python/Server)"] --> API
    API --> MM
    API --> Synth
    MM --> Models
    MM --> Vocoders
    Synth --> Models
    Synth --> Vocoders
    Synth --> TP
    Models --> AP
    Vocoders --> AP
```

Sources:
- [TTS/api.py:15-86](TTS/api.py:15-86)
- [TTS/utils/synthesizer.py:25-66](TTS/utils/synthesizer.py:25-66)
- [TTS/utils/manage.py:30-61](TTS/utils/manage.py:30-61)

## Core Components

### TTS API Layer

The API layer provides a unified interface for accessing TTS functionality through various entry points:

1. **Command Line Interface (CLI)** - The `tts` command for terminal use
2. **Python API** - The `TTS.api.TTS` class for programmatic use
3. **Web Server** - The `tts-server` for browser-based interaction

The API layer serves as the entry point for all user interactions, handling initialization of the model management and synthesis components.

```mermaid
classDiagram
    class TTS {
        +models
        +speakers
        +languages
        +is_multi_speaker
        +is_multi_lingual
        +list_models()
        +tts(text, speaker_name, language_name, etc)
        +tts_to_file(text, file_path, etc)
        +voice_conversion(source_wav, target_wav)
    }

    class ModelManager {
        +list_models()
        +model_info_by_idx(model_query)
        +model_info_by_full_name(model_query_name)
        +download_model(model_name)
    }

    class Synthesizer {
        +tts_model
        +vocoder_model
        +speaker_manager
        +language_manager
        +tts(text, speaker_name, etc)
        +voice_conversion(source_wav, target_wav)
        +save_wav(wav, path)
    }

    TTS --> ModelManager : uses
    TTS --> Synthesizer : uses
```

Sources:
- [TTS/api.py:15-344](TTS/api.py:15-344)
- [TTS/bin/synthesize.py:145-490](TTS/bin/synthesize.py:145-490)

### Model Manager

The ModelManager handles all aspects of model discovery, downloading, and loading:

1. **Model Discovery**: Lists available pre-trained models from a catalog
2. **Model Download**: Fetches models from remote repositories
3. **Model Loading**: Loads model configurations and weights
4. **Path Management**: Updates file paths in configuration files

```mermaid
flowchart TD
    subgraph ModelManager["ModelManager"]
        List["List Models"]
        Download["Download Model"]
        LoadConfig["Load Config"]
        UpdatePaths["Update Paths"]
    end

    UserRequest["User Model Request"] --> CheckLocal{"Model in\nLocal Cache?"}
    CheckLocal -->|Yes| LoadModel["Load Model"]
    CheckLocal -->|No| Download
    Download --> Extract["Extract Files"]
    Extract --> UpdatePaths
    UpdatePaths --> LoadModel
    LoadModel --> ReturnModel["Return Model"]
```

Sources:
- [TTS/utils/manage.py:30-528](TTS/utils/manage.py:30-528)
- [TTS/utils/io.py:10-70](TTS/utils/io.py:10-70)

### Synthesizer

The Synthesizer orchestrates the text-to-speech process:

1. **Text Processing**: Splits text into sentences and normalizes
2. **Speaker/Language Handling**: Manages speaker and language inputs
3. **TTS Model Execution**: Runs the TTS model to generate spectrograms
4. **Vocoder Execution**: Converts spectrograms to audio waveforms
5. **Audio Post-processing**: Applies optional processing like silence trimming

```mermaid
flowchart LR
    Text["Text Input"] --> Split["Split into Sentences"]
    Split --> Process["Text Processing"]
    Process --> TTSModel["TTS Model"]

    Speaker["Speaker Input"] -->|if multi-speaker| Embedding["Speaker Embedding"]
    Embedding --> TTSModel

    Language["Language Input"] -->|if multi-lingual| LangID["Language ID"]
    LangID --> TTSModel

    TTSModel --> MelSpec["Mel Spectrogram"]
    MelSpec --> Vocoder["Vocoder Model"]
    Vocoder --> PostProcess["Audio Post-Processing"]
    PostProcess --> Audio["Audio Output"]
```

Sources:
- [TTS/utils/synthesizer.py:25-505](TTS/utils/synthesizer.py:25-505)
- [TTS/tts/utils/synthesis.py:1-343](TTS/tts/utils/synthesis.py:1-343)

## Model Hierarchy

The TTS models share a common base class (`BaseTTS`) that defines the core interface. The system supports various model architectures that can be grouped into these main families:

```mermaid
classDiagram
    BaseTTS <|-- BaseTacotron
    BaseTTS <|-- GlowTTS
    BaseTTS <|-- AlignTTS
    BaseTTS <|-- VITS
    BaseTTS <|-- ForwardTTS
    BaseTTS <|-- XTTS
    BaseTacotron <|-- Tacotron
    BaseTacotron <|-- Tacotron2
    ForwardTTS <|-- FastPitch
    ForwardTTS <|-- SpeedySpeech
    ForwardTTS <|-- FastSpeech
    
    class BaseTTS {
        +forward()
        +inference()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    class BaseTacotron {
        +encoder
        +decoder
        +postnet
    }
    
    class GlowTTS {
        +encoder
        +decoder
        +duration_predictor
    }
    
    class VITS {
        +text_encoder
        +posterior_encoder
        +flow
        +duration_predictor
        +waveform_decoder
    }
    
    class ForwardTTS {
        +encoder
        +decoder
        +duration_predictor
        +aligner
    }
    
    class XTTS {
        +gpt
        +hifigan_decoder
    }
```

Sources:
- Various model configuration files such as:
  - [TTS/tts/configs/shared_configs.py:156-329](TTS/tts/configs/shared_configs.py:156-329)
  - [TTS/tts/configs/tacotron_config.py:8-229](TTS/tts/configs/tacotron_config.py:8-229)
  - [TTS/tts/configs/glow_tts_config.py:8-123](TTS/tts/configs/glow_tts_config.py:8-123)
  - [TTS/tts/models/forward_tts.py:172-534](TTS/tts/models/forward_tts.py:172-534)

## Inference Pipeline

The inference pipeline shows how text is converted to speech through the different components:

```mermaid
flowchart TB
    %% Text processing path
    Text["Text Input"] --> TextPrep["Text Preprocessing"]
    TextPrep --> Tokenizer["Tokenizer"] 
    Tokenizer --> TokenIDs["Token IDs"]
    
    %% Speaker processing (if applicable)
    SpeakerWav["Speaker Wav\n(optional)"] -->|if voice cloning| SpeakerEncoder["Speaker Encoder"]
    SpeakerEncoder --> SpeakerEmbedding["Speaker Embedding"]
    
    %% Main TTS process
    TokenIDs --> ModelInference["TTS Model Inference"]
    SpeakerEmbedding -->|if specified| ModelInference
    LanguageID["Language ID\n(optional)"] -->|if multilingual| ModelInference
    
    ModelInference --> ModelOutput["Model Output\n(Mel Spectrogram)"]
    
    %% Vocoder path
    ModelOutput --> UseVocoder{"Vocoder\nAvailable?"}
    UseVocoder -->|Yes| Vocoder["Vocoder"]
    UseVocoder -->|No| Griffin["Griffin-Lim\nAlgorithm"]
    
    Vocoder --> AudioWave["Audio Waveform"]
    Griffin --> AudioWave
    
    %% Post-processing
    AudioWave --> TrimSilence["Trim Silence\n(optional)"]
    TrimSilence --> AudioOutput["Audio Output"]
```

Sources:
- [TTS/utils/synthesizer.py:257-442](TTS/utils/synthesizer.py:257-442)
- [TTS/tts/utils/synthesis.py:116-252](TTS/tts/utils/synthesis.py:116-252)

## Configuration System

TTS models are configured through a hierarchical configuration system based on the Coqpit library:

```mermaid
classDiagram
    BaseConfig <|-- BaseTTSConfig
    BaseTTSConfig <|-- TacotronConfig
    BaseTTSConfig <|-- GlowTTSConfig
    BaseTTSConfig <|-- AlignTTSConfig
    BaseTTSConfig <|-- FastPitchConfig
    BaseTTSConfig <|-- SpeedySpeechConfig
    TacotronConfig <|-- Tacotron2Config
    
    class BaseConfig {
        +save_json()
        +load_json()
        +from_dict()
        +to_dict()
    }
    
    class BaseTTSConfig {
        +audio: BaseAudioConfig
        +use_phonemes: bool
        +phonemizer: str
        +text_cleaner: str
        +characters: CharactersConfig
        +batch_group_size: int
        +datasets: List[BaseDatasetConfig]
    }
    
    class CharactersConfig {
        +vocab_dict: Dict
        +characters: str
        +punctuations: str
        +phonemes: str
    }
```

Sources:
- [TTS/tts/configs/shared_configs.py:9-329](TTS/tts/configs/shared_configs.py:9-329)
- [TTS/tts/configs/tacotron_config.py:8-229](TTS/tts/configs/tacotron_config.py:8-229)
- [TTS/tts/configs/tacotron2_config.py:7-22](TTS/tts/configs/tacotron2_config.py:7-22)

## Usage Flow

The typical usage flow through the Coqui TTS system:

```mermaid
sequenceDiagram
    participant User as User
    participant API as TTS API
    participant MM as ModelManager
    participant Synth as Synthesizer
    participant Model as TTS Model
    participant Voc as Vocoder

    User->>API: tts(text, speaker, language)
    API->>MM: Check/Download Models
    MM-->>API: Return Model References
    API->>Synth: tts(text, speaker, language)
    Synth->>Synth: Split Text into Sentences
    
    loop For each Sentence
        Synth->>Model: synthesize(text)
        Model-->>Synth: Return Mel Spectrogram
        
        alt Vocoder Available
            Synth->>Voc: inference(mel_spectrogram)
            Voc-->>Synth: Return Waveform
        else No Vocoder
            Synth->>Synth: Use Griffin-Lim Algorithm
        end
    end
    
    Synth->>Synth: Concatenate & Post-process Audio
    Synth-->>API: Return Audio Waveform
    API-->>User: Return Audio or Save to File
```

Sources:
- [TTS/api.py:237-343](TTS/api.py:237-343)
- [docs/source/inference.md:112-176](docs/source/inference.md:112-176)

## Model Management Implementation

The ModelManager handles the lifecycle of models, from discovery to loading:

| Function | Description |
|----------|-------------|
| `list_models()` | Lists all available pre-trained models |
| `download_model(model_name)` | Downloads a model from remote repositories |
| `model_info_by_name(model_name)` | Gets information about a specific model |
| `model_info_by_idx(model_idx)` | Gets information using a model index |
| `_update_paths(output_path, config_path)` | Updates paths in the model configuration |
| `_download_github_model(model_item, output_path)` | Downloads models from GitHub releases |
| `_download_hf_model(model_item, output_path)` | Downloads models from Hugging Face |

Sources:
- [TTS/utils/manage.py:69-100](TTS/utils/manage.py:69-100)
- [TTS/utils/manage.py:227-443](TTS/utils/manage.py:227-443)

## Synthesizer Implementation

The Synthesizer coordinates the TTS process:

| Method | Description |
|--------|-------------|
| `tts(text, speaker_name, language_name, etc)` | Generates speech for the given text |
| `voice_conversion(source_wav, target_wav)` | Converts voice from source to target |
| `split_into_sentences(text)` | Splits text into sentences for processing |
| `save_wav(wav, path, pipe_out)` | Saves generated audio to a file |
| `_load_tts(tts_checkpoint, tts_config_path, use_cuda)` | Loads a TTS model |
| `_load_vocoder(model_file, model_config, use_cuda)` | Loads a vocoder model |

Sources:
- [TTS/utils/synthesizer.py:257-505](TTS/utils/synthesizer.py:257-505)
- [TTS/tts/utils/synthesis.py:67-112](TTS/tts/utils/synthesis.py:67-112)

## Conclusion

The Coqui TTS core architecture provides a modular and extensible framework for text-to-speech synthesis. It separates concerns between model management, synthesis orchestration, and model implementation, allowing for flexibility in how models are developed, trained, and deployed.

The system's design supports a wide range of TTS models from traditional encoder-attention-decoder models like Tacotron to modern end-to-end approaches like VITS and XTTS. The common interfaces and abstractions make it easy to extend with new model architectures while maintaining compatibility with the existing ecosystem.

---

