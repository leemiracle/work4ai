<!-- source: DeepWiki mcp.deepwiki.com · repo myshell-ai/OpenVoice · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo_part1.ipynb](demo_part1.ipynb)
- [demo_part2.ipynb](demo_part2.ipynb)
- [openvoice/api.py](openvoice/api.py)

</details>



This page describes the overall architecture of OpenVoice, explaining how its components interact to enable voice cloning capabilities. For details about installation and dependencies, see [Installation and Setup](#2), or for usage examples, see [Usage Guide](#4).

## High-Level Architecture Overview

OpenVoice employs a three-stage architecture to transform text into speech that mimics a reference voice. This modular design allows for flexibility in voice style control and cross-lingual voice cloning.

```mermaid
graph TD
    subgraph "System Overview"
        A["Input Text"] --> B["BaseSpeakerTTS"]
        B --> C["Base Speaker Audio"]
        D["Reference Voice Audio"] --> E["SE_Extractor"]
        E --> F["Target Speaker Embedding"]
        G["Base Speaker Embedding"] --> H["ToneColorConverter"]
        C --> H
        F --> H
        H --> I["Final Voice-Cloned Audio"]
    end
```

Sources: [openvoice/api.py:42-99](), [openvoice/api.py:101-202](), [demo_part1.ipynb:39-51]()

The architecture consists of three main components:
1. **BaseSpeakerTTS**: Converts text to speech using a base speaker's voice
2. **SE Extractor**: Extracts speaker embeddings from reference audio
3. **ToneColorConverter**: Transforms the base audio to match the reference speaker's voice characteristics

## Key Components

### BaseSpeakerTTS

The `BaseSpeakerTTS` class is responsible for converting text into speech using a pre-trained base speaker model.

```mermaid
classDiagram
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
    }
    
    class BaseSpeakerTTS {
        +language_marks: dict
        +tts(text, output_path, speaker, language, speed)
        +get_text(text, hps, is_symbol)
        +audio_numpy_concat(segment_data_list, sr, speed)
        +split_sentences_into_pieces(text, language_str)
    }
    
    OpenVoiceBaseClass <|-- BaseSpeakerTTS
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:42-99]()

Key methods:
- `tts()`: Main method that converts text to speech
- `split_sentences_into_pieces()`: Splits text into manageable chunks
- `get_text()`: Prepares text for the neural model

### ToneColorConverter

The `ToneColorConverter` class handles the voice conversion process by transferring the voice characteristics from a reference speaker to the base audio.

```mermaid
classDiagram
    class OpenVoiceBaseClass {
        +__init__(config_path, device)
        +load_ckpt(ckpt_path)
    }
    
    class ToneColorConverter {
        +extract_se(ref_wav_list, se_save_path)
        +convert(audio_src_path, src_se, tgt_se, output_path, tau, message)
        +add_watermark(audio, message)
        +detect_watermark(audio, n_repeat)
    }
    
    OpenVoiceBaseClass <|-- ToneColorConverter
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:101-202]()

Key methods:
- `extract_se()`: Extracts speaker embedding from reference audio
- `convert()`: Transforms source audio to match target voice characteristics
- `add_watermark()`: Adds a watermark to the output audio (for ethical use)

### SE Extractor

The SE (Speaker Embedding) Extractor is a utility that extracts voice characteristics from reference audio.

```mermaid
graph TD
    A["Reference Audio"] --> B["ToneColorConverter.extract_se()"]
    B --> C["Speaker Embedding"]
    
    D["SE_Extractor.get_se()"] --> E["Audio Preprocessing"]
    E --> F["Voice Activity Detection (VAD)"]
    F --> G["Speaker Embedding Extraction"]
    G --> H["Normalized Speaker Embedding"]
```

Sources: [demo_part1.ipynb:96-97](), [demo_part2.ipynb:110-114](), [openvoice/api.py:114-139]()

## End-to-End Voice Cloning Workflow

The following sequence diagram illustrates the complete workflow for voice cloning with OpenVoice:

```mermaid
sequenceDiagram
    participant User
    participant SEExtractor as "SE_Extractor"
    participant BaseSpeakerTTS
    participant ToneColorConverter

    User->>SEExtractor: get_se(reference_audio)
    SEExtractor->>SEExtractor: Process audio
    SEExtractor-->>User: Return target_se
    
    User->>BaseSpeakerTTS: tts(text, output_path, speaker, language, speed)
    BaseSpeakerTTS->>BaseSpeakerTTS: Split text into sentences
    BaseSpeakerTTS->>BaseSpeakerTTS: Convert text to phoneme sequence
    BaseSpeakerTTS->>BaseSpeakerTTS: Generate audio with SynthesizerTrn model
    BaseSpeakerTTS-->>User: Return base_audio
    
    User->>ToneColorConverter: convert(base_audio, source_se, target_se, output_path)
    ToneColorConverter->>ToneColorConverter: Transform audio spectrogram
    ToneColorConverter->>ToneColorConverter: Add watermark
    ToneColorConverter-->>User: Return voice_cloned_audio
```

Sources: [demo_part1.ipynb:96-129](), [demo_part2.ipynb:110-167]()

### Typical Usage Pattern

1. **Extract speaker embedding** from reference audio:
   ```python
   target_se, audio_name = se_extractor.get_se(reference_speaker, tone_color_converter, vad=True)
   ```

2. **Generate base audio** from text:
   ```python
   base_speaker_tts.tts(text, src_path, speaker='default', language='English', speed=1.0)
   ```

3. **Convert tone color** to match the reference voice:
   ```python
   tone_color_converter.convert(audio_src_path=src_path, src_se=source_se, tgt_se=target_se, output_path=save_path)
   ```

Sources: [demo_part1.ipynb:115-129](), [demo_part2.ipynb:146-167]()

## Cross-Lingual Voice Cloning

OpenVoice supports cross-lingual voice cloning, allowing it to generate speech in a language different from the reference audio.

```mermaid
graph LR
    subgraph "Cross-Lingual Voice Cloning"
        A["Reference Voice<br>Any Language"] --> B["SE_Extractor"]
        B --> C["Speaker Embedding"]
    
        D["Text Input"] --> E{"Language Detection"}
        E -->|"English"| F["EN Base Speaker"]
        E -->|"Chinese"| G["ZH Base Speaker"]
        E -->|"Spanish"| H["ES Base Speaker"]
        E -->|"French"| I["FR Base Speaker"]
        E -->|"Japanese"| J["JP Base Speaker"]
        E -->|"Korean"| K["KR Base Speaker"]
    
        F --> L["Base Audio"]
        G --> L
        H --> L
        I --> L
        J --> L
        K --> L
    
        L --> M["ToneColorConverter"]
        C --> M
    
        M --> N["Voice Cloned Output<br>in Target Language"]
    end
```

Sources: [demo_part1.ipynb:180-200](), [demo_part2.ipynb:132-167]()

In OpenVoice V2, six languages are natively supported:
- English
- Spanish
- French
- Chinese
- Japanese
- Korean

## Neural Models Architecture

The underlying neural architecture consists of several components that work together to enable voice cloning.

```mermaid
graph TD
    subgraph "Neural Models Architecture"
        A["Input Text"] --> B["TextEncoder"]
        B --> C["Phoneme Embeddings"]
        
        C --> D["PosteriorEncoder"]
        D --> E["Duration Predictor"]
        E --> F["Duration-Adjusted Embeddings"]
        
        F --> G["Generator"]
        G --> H["Mel-Spectrogram"]
        
        I["Reference Audio"] --> J["ReferenceEncoder"]
        J --> K["Speaker Embedding"]
        
        K --> G
        H --> L["VocoderModel"]
        L --> M["Waveform"]
    end
```

Sources: [openvoice/api.py:23-28](), [README.md:70]()

The neural architecture is based on the VITS and VITS2 models, with modifications to enable voice cloning capabilities. The system implements:

1. **TextEncoder**: Converts text to phoneme embeddings
2. **PosteriorEncoder**: Encodes audio features
3. **Duration Predictor**: Predicts phoneme durations for natural speech
4. **Generator**: Generates mel-spectrograms from embeddings
5. **ReferenceEncoder**: Extracts speaker embeddings from reference audio
6. **Vocoder**: Converts mel-spectrograms to waveforms

## Voice Style Control

OpenVoice provides granular control over voice styles, such as emotion and accent.

| Style | Description |
|-------|-------------|
| default | Neutral speaking style |
| friendly | Warm, approachable tone |
| cheerful | Upbeat, positive tone |
| excited | High-energy, enthusiastic tone |
| sad | Melancholic, somber tone |
| angry | Irritated, forceful tone |
| terrified | Fearful, anxious tone |
| shouting | Loud, projected voice |
| whispering | Quiet, hushed tone |

Sources: [demo_part1.ipynb:137-138](), [demo_part1.ipynb:146-162]()

## Implementation Details

The OpenVoice system is implemented as follows:

```mermaid
graph TD
    subgraph "Implementation Architecture"
        A["OpenVoiceBaseClass"] --> B["BaseSpeakerTTS"]
        A --> C["ToneColorConverter"]
        
        D["SynthesizerTrn"] --> B
        D --> C
        
        E["SE_Extractor Utilities"] --> F["get_se()"]
        F --> C
        
        G["Text Processing"] --> H["text_to_sequence()"]
        H --> B
        
        I["Audio Processing"] --> J["spectrogram_torch()"]
        J --> B
        J --> C
        
        K["Watermarking"] --> L["wavmark"]
        L --> C
    end
```

Sources: [openvoice/api.py:14-40](), [openvoice/api.py:42-99](), [openvoice/api.py:101-202]()

### Core Libraries and Dependencies

OpenVoice relies on several external libraries:

| Library | Purpose |
|---------|---------|
| librosa | Audio processing and feature extraction |
| torch | Deep learning framework |
| soundfile | Audio file I/O |
| wavmark | Audio watermarking for ethical use |
| pydub | Audio manipulation |
| faster-whisper | Speech recognition (for some utilities) |

Sources: [openvoice/api.py:1-11](), [README.md:70]()

## Conclusion

The OpenVoice architecture employs a modular design with three main components: BaseSpeakerTTS, SE Extractor, and ToneColorConverter. This design enables flexible voice cloning across different languages and styles, making it a versatile system for text-to-speech applications.

For detailed usage instructions, see [Usage Guide](#4), and for API reference, see [API Reference](#5).

---

