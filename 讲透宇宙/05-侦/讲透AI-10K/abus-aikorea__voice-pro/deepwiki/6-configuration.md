<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 6 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/config-user.json5](app/config-user.json5)

</details>



## Purpose and Scope

This document provides an overview of Voice-Pro's configuration system, explaining how user settings, model parameters, and performance options control application behavior. Configuration in Voice-Pro is primarily managed through JSON5 files that allow users to customize every aspect of the multimedia processing pipeline, from model selection and compute types to audio quality and language preferences.

For detailed information about specific configuration files, see:
- User configuration parameters and customization: [User Configuration File](#6.1)
- Model-specific configuration and fine-tuning: [Model-Specific Configuration](#6.2)

For information about performance optimization strategies, see [GPU Performance Optimization](#7.3).

---

## Configuration Architecture

Voice-Pro uses a centralized configuration system based on JSON5 files located in the `app/` directory. The primary configuration file is `config-user.json5`, which persists user preferences across sessions and controls all aspects of the processing pipeline.

### Configuration File Location

```
voice-pro/
├── app/
│   ├── config-user.json5          # Main user configuration file
│   ├── config/
│   │   └── [model-specific configs]
│   └── modules/
│       └── [processing modules that read config]
```

The configuration system follows a hierarchical structure where settings cascade from global defaults to user-specific overrides. Configuration changes made through the Gradio WebUI are automatically saved to `config-user.json5` and persist across application restarts.

**Sources:** [README.md:1-571](), [app/config-user.json5:1-71]()

---

## Configuration Categories

Voice-Pro's configuration system is organized into seven primary categories, each controlling a specific aspect of the multimedia processing pipeline.

### Configuration Category Overview

```mermaid
graph TB
    subgraph ConfigFile["config-user.json5"]
        ASR["ASR Engine Configuration<br/>asr_engine<br/>whisper_model<br/>whisper_compute_type"]
        UI["UI Settings<br/>gradio_language<br/>last_folder"]
        Audio["Audio Processing<br/>denoise_level<br/>demucs_model<br/>audio_format"]
        Translation["Translation Settings<br/>translate_source_language<br/>translate_target_language"]
        TTS["TTS Engine Settings<br/>edge_tts_*<br/>f5_*<br/>cosy_voice_*<br/>kokoro_*"]
        Video["Video Processing<br/>video_quality<br/>burn_subtitles<br/>compression_*"]
        RVC["Voice Conversion<br/>rvc_voice<br/>rvc_f0_up_key<br/>rvc_index_rate"]
    end
    
    subgraph Modules["Processing Modules"]
        WhisperModule["whisper_main.py"]
        DemucsModule["demucs_separator.py"]
        TransModule["translator.py"]
        TTSModule["tts_engines.py"]
        VideoModule["video_processor.py"]
    end
    
    ASR --> WhisperModule
    Audio --> DemucsModule
    Translation --> TransModule
    TTS --> TTSModule
    Video --> VideoModule
    RVC --> TTSModule
```

**Sources:** [app/config-user.json5:1-71]()

### Main Configuration Parameters

| Category | Key Parameters | Purpose | Default Values |
|----------|---------------|---------|----------------|
| **ASR Engine** | `asr_engine`, `whisper_model`, `whisper_compute_type` | Controls speech recognition model selection and compute precision | `whisperX`, `tiny`, `float32` |
| **UI Settings** | `gradio_language`, `last_folder` | Configures user interface language and file browser state | `Korean`, `.` |
| **Audio Processing** | `denoise_level`, `demucs_model`, `audio_format` | Controls noise reduction, voice separation, and output format | `0`, `htdemucs`, `mp3` |
| **Translation** | `translate_source_language`, `translate_target_language` | Sets source and target languages for translation | `Korean`, `English` |
| **TTS Engines** | `edge_tts_*`, `f5_*`, `cosy_voice_*`, `kokoro_*` | Configures text-to-speech engine parameters | Various per engine |
| **Video Processing** | `video_quality`, `burn_subtitles`, `compression_crf` | Controls video output quality and subtitle embedding | `best`, `false`, `23` |
| **Voice Conversion** | `rvc_voice`, `rvc_f0_up_key`, `rvc_protect` | Configures RVC voice conversion parameters | `TaeyeonV4`, `0`, `0.23` |

**Sources:** [app/config-user.json5:2-71]()

---

## Configuration File Format

Voice-Pro uses **JSON5** format for configuration files, which extends standard JSON with more flexible syntax including comments, trailing commas, and unquoted keys.

### JSON5 Features in config-user.json5

```mermaid
flowchart LR
    subgraph JSON5Features["JSON5 Format Features"]
        Comments["// Line comments<br/>/* Block comments */"]
        TrailingCommas["Trailing commas allowed"]
        UnquotedKeys["Unquoted object keys"]
        SingleQuotes["Single or double quotes"]
    end
    
    subgraph ConfigStructure["Configuration Structure"]
        RootObject["Root Object"]
        Categories["Category Groups"]
        Parameters["Parameter Key-Value Pairs"]
    end
    
    subgraph ValueTypes["Value Types"]
        Strings["Strings: 'English'"]
        Numbers["Numbers: 0, 1.5"]
        Booleans["Booleans: true, false"]
        Enums["Enums: 'tiny', 'base', 'small'"]
    end
    
    JSON5Features --> ConfigStructure
    ConfigStructure --> RootObject
    RootObject --> Categories
    Categories --> Parameters
    Parameters --> ValueTypes
```

### Example Configuration Snippet

The following shows actual configuration syntax from `config-user.json5`:

```
{
    asr_engine: "whisperX",                    // Unquoted key, string value
    whisper_model: "tiny",                      // Enum value for model size
    denoise_level: 0,                           // Integer value
    whisper_compute_type: "float32",            // Compute precision
    word_timestamps: false,                     // Boolean value
    xtts_rate: 1,                              // Float value for speed
    edge_tts_pitch: 0,                         // Integer for pitch control
}
```

**Sources:** [app/config-user.json5:1-71]()

---

## Configuration Impact on Processing Pipeline

Configuration parameters directly control how media flows through Voice-Pro's processing pipeline. The following diagram maps configuration settings to their corresponding pipeline stages.

### Configuration-to-Pipeline Mapping

```mermaid
graph TB
    subgraph InputStage["Input Stage"]
        VideoInput["Video/Audio Input"]
        YTDownload["YouTube Download<br/>config: video_quality"]
    end
    
    subgraph PreprocessStage["Audio Preprocessing"]
        DenoiseConfig["denoise_level: 0/1/2"]
        DemucsConfig["demucs_model: htdemucs"]
        AudioFormatConfig["audio_format: mp3/wav/flac"]
    end
    
    subgraph STTStage["Speech Recognition"]
        ASREngineConfig["asr_engine: whisperX"]
        ModelSizeConfig["whisper_model: tiny/base/small/medium/large"]
        ComputeConfig["whisper_compute_type: float32/float16/int8"]
        LanguageConfig["whisper_language: korean"]
        TimestampConfig["word_timestamps: true/false"]
    end
    
    subgraph TranslationStage["Translation"]
        SourceLangConfig["translate_source_language"]
        TargetLangConfig["translate_target_language"]
    end
    
    subgraph TTSStage["Text-to-Speech"]
        TTSEngineSelect["Edge-TTS / F5-TTS / CosyVoice / kokoro"]
        EdgeConfig["edge_tts_pitch/rate/volume"]
        F5Config["f5_single_language/f5_multi_language"]
        CosyConfig["cosy_voice_language"]
        KokoroConfig["kokoro_language"]
    end
    
    subgraph OutputStage["Output Generation"]
        BurnSubsConfig["burn_subtitles: true/false"]
        CompressionConfig["compression_crf/preset"]
        FormatConfig["Final format selection"]
    end
    
    VideoInput --> YTDownload
    YTDownload --> DenoiseConfig
    DenoiseConfig --> DemucsConfig
    DemucsConfig --> AudioFormatConfig
    
    AudioFormatConfig --> ASREngineConfig
    ASREngineConfig --> ModelSizeConfig
    ModelSizeConfig --> ComputeConfig
    ComputeConfig --> LanguageConfig
    LanguageConfig --> TimestampConfig
    
    TimestampConfig --> SourceLangConfig
    SourceLangConfig --> TargetLangConfig
    
    TargetLangConfig --> TTSEngineSelect
    TTSEngineSelect --> EdgeConfig
    TTSEngineSelect --> F5Config
    TTSEngineSelect --> CosyConfig
    TTSEngineSelect --> KokoroConfig
    
    EdgeConfig --> BurnSubsConfig
    F5Config --> BurnSubsConfig
    CosyConfig --> BurnSubsConfig
    KokoroConfig --> BurnSubsConfig
    
    BurnSubsConfig --> CompressionConfig
    CompressionConfig --> FormatConfig
```

**Sources:** [app/config-user.json5:1-71](), [README.md:416-473]()

---

## Performance Tuning Through Configuration

Voice-Pro's configuration system allows users to balance quality and performance based on available hardware resources. The following table maps hardware capabilities to recommended configuration values.

### Performance Tier Configuration Matrix

| Hardware Tier | VRAM | Recommended Configuration | Expected Performance |
|---------------|------|---------------------------|---------------------|
| **Low** | 4GB | `whisper_model: "tiny"` or `"base"`<br/>`whisper_compute_type: "int8"`<br/>`denoise_level: 0` or `1`<br/>TTS: `edge_tts` only | Faster processing, reduced quality |
| **Medium** | 6-8GB | `whisper_model: "small"` or `"medium"`<br/>`whisper_compute_type: "float16"`<br/>`denoise_level: 2` possible<br/>TTS: `edge_tts`, `f5_tts`, `kokoro` | Balanced quality/speed |
| **High** | 8GB+ | `whisper_model: "medium"` or `"large"`<br/>`whisper_compute_type: "float32"`<br/>`denoise_level: 2` optimal<br/>TTS: All engines including `cosy_voice` | Maximum quality, slower processing |

### Key Configuration Tradeoffs

```mermaid
graph LR
    subgraph QualityAxis["Quality Improvement"]
        LargerModel["whisper_model:<br/>tiny → base → small → medium → large"]
        HigherPrecision["whisper_compute_type:<br/>int8 → float16 → float32"]
        MoreDenoise["denoise_level:<br/>0 → 1 → 2"]
        VoiceCloning["TTS:<br/>edge_tts → f5_tts/cosy_voice"]
    end
    
    subgraph SpeedAxis["Speed Improvement"]
        SmallerModel["whisper_model:<br/>large → medium → small → base → tiny"]
        LowerPrecision["whisper_compute_type:<br/>float32 → float16 → int8"]
        LessDenoise["denoise_level:<br/>2 → 1 → 0"]
        StandardTTS["TTS:<br/>f5_tts/cosy_voice → edge_tts"]
    end
    
    subgraph VRAMUsage["VRAM Consumption"]
        HighVRAM["8GB+ VRAM Required"]
        MedVRAM["6-8GB VRAM Required"]
        LowVRAM["4GB VRAM Sufficient"]
    end
    
    LargerModel --> HighVRAM
    HigherPrecision --> HighVRAM
    MoreDenoise --> HighVRAM
    VoiceCloning --> HighVRAM
    
    SmallerModel --> LowVRAM
    LowerPrecision --> LowVRAM
    LessDenoise --> LowVRAM
    StandardTTS --> LowVRAM
    
    HighVRAM -.->|"Increase for quality"| QualityAxis
    LowVRAM -.->|"Decrease for speed"| SpeedAxis
```

**Sources:** [README.md:462-470](), [app/config-user.json5:2-34]()

### Critical Configuration Parameters for Performance

1. **`denoise_level` (0-2)**: Level 2 requires 8GB+ VRAM as it uses Demucs for full voice separation [app/config-user.json5:33]()
2. **`whisper_compute_type`**: Float types offer better quality but require more VRAM; int8 enables quantization for lower memory usage [app/config-user.json5:34]()
3. **`whisper_model`**: Model size directly affects both quality and processing time; larger models are more accurate but slower [app/config-user.json5:4-7]()
4. **`asr_engine`**: Different Whisper implementations offer varying speed/accuracy tradeoffs (openai-whisper, faster-whisper, whisper-timestamped, whisperX) [app/config-user.json5:2]()

**Sources:** [README.md:462-471](), [app/config-user.json5:2-34]()

---

## Configuration Persistence and State Management

Voice-Pro automatically persists configuration changes made through the WebUI, ensuring user preferences are maintained across sessions.

### Configuration Lifecycle

```mermaid
stateDiagram-v2
    [*] --> LoadDefault: Application Start
    LoadDefault --> ReadConfigFile: Load config-user.json5
    ReadConfigFile --> ApplySettings: Parse JSON5
    ApplySettings --> UIReady: Initialize Gradio UI
    
    UIReady --> UserModifies: User changes settings
    UserModifies --> ValidateInput: Input validation
    ValidateInput --> UpdateMemory: Update in-memory config
    UpdateMemory --> SaveToFile: Write to config-user.json5
    SaveToFile --> UIReady: Settings persisted
    
    UIReady --> Shutdown: Application closes
    Shutdown --> [*]: Config saved
    
    note right of ReadConfigFile
        File: app/config-user.json5
        Format: JSON5
    end note
    
    note right of SaveToFile
        Atomic write operation
        Preserves JSON5 formatting
    end note
```

**Sources:** [app/config-user.json5:1-71]()

### Configuration File Access Patterns

| Operation | File Path | Code Entity | Purpose |
|-----------|-----------|-------------|---------|
| Initial Load | `app/config-user.json5` | Application startup | Read default configuration |
| User Modification | `app/config-user.json5` | Gradio event handlers | Update specific parameters |
| Persistence | `app/config-user.json5` | Configuration manager | Save changes to disk |
| Model Loading | `app/config/` | Model initialization | Read model-specific configs |

**Sources:** [app/config-user.json5:1-71]()

---

## Configuration Categories in Detail

### ASR (Automatic Speech Recognition) Configuration

The ASR configuration controls which speech recognition engine and model is used for transcription.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `asr_engine` | string | `"whisper"`, `"faster-whisper"`, `"whisper-timestamped"`, `"whisperX"` | Selects the Whisper implementation |
| `whisper_model` | string | `"tiny"`, `"base"`, `"small"`, `"medium"`, `"large"` | Model size for openai-whisper |
| `faster_whisper_model` | string | Same as above | Model size for faster-whisper |
| `whisper_timestamped_model` | string | Same as above | Model size for whisper-timestamped |
| `whisperX_model` | string | Same as above | Model size for WhisperX |
| `whisper_language` | string | Language code (e.g., `"korean"`, `"english"`) | Target language for transcription |
| `whisper_compute_type` | string | `"float32"`, `"float16"`, `"int8"` | Precision for model inference |
| `word_timestamps` | boolean | `true`, `false` | Enable word-level timestamps |

**Sources:** [app/config-user.json5:2-11](), [app/config-user.json5:34-35]()

### Audio Processing Configuration

Controls noise reduction, voice separation, and audio format settings.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `denoise_level` | integer | `0`, `1`, `2` | Noise reduction intensity (2 requires 8GB+ VRAM) |
| `demucs_model` | string | `"htdemucs"` | Demucs model for voice separation |
| `audio_format` | string | `"mp3"`, `"wav"`, `"flac"` | Output audio format |
| `demixing_model` | string | Model name | MDX-NET model for voice isolation |
| `demixing_audio_format` | string | `"mp3"`, `"wav"` | Demixing output format |

**Sources:** [app/config-user.json5:10-14](), [app/config-user.json5:29-30](), [app/config-user.json5:33]()

### TTS Engine Configuration

Each TTS engine has its own set of configuration parameters.

#### Edge-TTS Configuration
```
edge_tts_pitch: 0,      // Pitch adjustment (-100 to +100)
edge_tts_rate: 0,       // Speed adjustment (-100 to +100)
edge_tts_volume: 0,     // Volume adjustment (-100 to +100)
```

#### F5-TTS Configuration
```
f5_single_language: "English",     // Language for single voice mode
f5_multi_language1: "English",     // First language for multi-voice
f5_multi_language2: "English",     // Second language for multi-voice
```

#### CosyVoice Configuration
```
cosy_voice_language: "English",    // Target language for synthesis
```

#### kokoro Configuration
```
kokoro_language: "American English",  // Voice variant selection
```

**Sources:** [app/config-user.json5:47-54]()

### Translation Configuration

Controls source and target languages for the translation pipeline.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `translate_source_language` | string | Language name | Source language for translation |
| `translate_target_language` | string | Language name | Target language for translation |

**Sources:** [app/config-user.json5:31-32]()

### Video Processing Configuration

Controls video quality, subtitle embedding, and compression settings.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `video_quality` | string | `"best"`, `"high"`, `"medium"`, `"low"` | Download/output video quality |
| `burn_subtitles` | boolean | `true`, `false` | Embed subtitles into video |
| `compression_enable` | boolean | `true`, `false` | Enable video compression |
| `compression_crf` | integer | `0-51` | Constant Rate Factor (lower = higher quality) |
| `compression_preset` | string | `"ultrafast"` to `"veryslow"` | FFmpeg compression preset |

**Sources:** [app/config-user.json5:12](), [app/config-user.json5:65](), [app/config-user.json5:68-70]()

### RVC Voice Conversion Configuration

Controls Real-time Voice Conversion (RVC) parameters for voice transformation.

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `rvc_voice` | string | Voice name | Selected RVC voice model |
| `rvc_f0_up_key` | integer | -12 to +12 | Pitch shift in semitones |
| `rvc_filter_radius` | integer | 0-7 | Median filter radius |
| `rvc_index_rate` | float | 0.0-1.0 | Index feature ratio |
| `rvc_rms_mix_rate` | float | 0.0-1.0 | RMS mix rate |
| `rvc_protect` | float | 0.0-0.5 | Protect voiceless consonants |
| `rvc_hop_length` | integer | 64-512 | Hop length for feature extraction |
| `rvc_clean_strength` | float | 0.0-1.0 | Audio cleaning strength |

**Sources:** [app/config-user.json5:55-62]()

---

## Configuration Best Practices

### Optimal Settings for Common Use Cases

```mermaid
flowchart TD
    UseCase{{"Use Case Selection"}}
    
    UseCase -->|"Quick Transcription"| QuickConfig["Quick Configuration<br/>whisper_model: tiny<br/>compute_type: int8<br/>denoise_level: 0<br/>asr_engine: faster-whisper"]
    
    UseCase -->|"High Quality Dubbing"| QualityConfig["Quality Configuration<br/>whisper_model: large<br/>compute_type: float32<br/>denoise_level: 2<br/>TTS: f5_tts or cosy_voice"]
    
    UseCase -->|"Real-time Translation"| RealtimeConfig["Realtime Configuration<br/>whisper_model: base or small<br/>compute_type: float16<br/>denoise_level: 1<br/>asr_engine: faster-whisper"]
    
    UseCase -->|"Podcast Production"| PodcastConfig["Podcast Configuration<br/>whisper_model: medium<br/>compute_type: float32<br/>denoise_level: 2<br/>TTS: f5_tts with voice cloning"]
    
    QuickConfig --> VRAMCheck4GB["Requires 4GB+ VRAM"]
    QualityConfig --> VRAMCheck8GB["Requires 8GB+ VRAM"]
    RealtimeConfig --> VRAMCheck6GB["Requires 6GB+ VRAM"]
    PodcastConfig --> VRAMCheck8GB
```

### Configuration Validation Rules

1. **`denoise_level: 2`** requires minimum 8GB VRAM; automatically fallback to level 1 if insufficient memory
2. **`whisper_compute_type: float32`** requires more VRAM than `float16` or `int8`; use int8 for 4GB systems
3. **`cosy_voice`** TTS engine requires 9GB initial model download and 8GB+ VRAM for inference
4. **`word_timestamps: true`** increases processing time but enables word-level highlighting in subtitles
5. **`compression_crf`** values: 18-23 recommended for good quality; 23 is default balance

**Sources:** [README.md:462-471](), [app/config-user.json5:1-71]()

---

## Configuration File Examples

### Minimum Resource Configuration (4GB VRAM)
```json5
{
    asr_engine: "faster-whisper",
    whisper_model: "tiny",
    whisper_compute_type: "int8",
    denoise_level: 0,
    audio_format: "mp3",
    edge_tts_pitch: 0,
    edge_tts_rate: 0,
    edge_tts_volume: 0,
}
```

### Balanced Configuration (6-8GB VRAM)
```json5
{
    asr_engine: "whisperX",
    whisper_model: "small",
    whisper_compute_type: "float16",
    denoise_level: 1,
    audio_format: "flac",
    f5_single_language: "English",
    word_timestamps: true,
}
```

### Maximum Quality Configuration (8GB+ VRAM)
```json5
{
    asr_engine: "whisperX",
    whisper_model: "large",
    whisper_compute_type: "float32",
    denoise_level: 2,
    demucs_model: "htdemucs",
    audio_format: "flac",
    cosy_voice_language: "English",
    word_timestamps: true,
    burn_subtitles: true,
}
```

**Sources:** [app/config-user.json5:1-71](), [README.md:416-423]()

---

## Related Documentation

For more detailed information about specific aspects of configuration:

- **User Configuration File**: See [User Configuration File](#6.1) for complete parameter reference and customization guide
- **Model-Specific Configuration**: See [Model-Specific Configuration](#6.2) for F5-TTS voice configuration and other model-specific settings
- **Performance Optimization**: See [GPU Performance Optimization](#7.3) for hardware-specific tuning strategies
- **TTS Engines**: See [Text-to-Speech Engines](#5.2) for detailed information about each TTS engine's capabilities
- **Speech Recognition Models**: See [Speech Recognition Models](#5.1) for Whisper variant comparison and selection guidance

**Sources:** [README.md:1-571](), [app/config-user.json5:1-71]()

---

