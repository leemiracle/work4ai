<!-- source: DeepWiki mcp.deepwiki.com · repo DrewThomasson/ebook2audiobook · page 4 Voice Customization · fetched 2026-11-12 -->

# Voice Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/argos_translator.py
- lib/classes/background_detector.py
- lib/classes/redirect_console.py
- lib/classes/subprocess_pipe.py
- lib/classes/tts_engines/common/headers.py
- lib/classes/voice_extractor.py
- lib/classes/vram_detector.py
- lib/conf_lang.py
- lib/conf_models.py

</details>



## Purpose and Scope

This document provides an overview of the three methods available for customizing voice output in ebook2audiobook: **voice cloning from audio samples**, **fine-tuned models**, and **built-in speaker selection**. It explains how these methods integrate with the TTS engine system and provides guidance on selecting the appropriate customization approach for different use cases.

For detailed implementation of the voice extraction pipeline, see [Voice Cloning and Extraction](#4.1). For information about using and uploading custom models, see [Fine-Tuned Models and Custom Models](#4.2). For a catalog of pre-configured voices, see [Built-in Voice Library](#4.3).

For TTS engine architecture and configuration, see [Text-to-Speech Engines](#2.4).

---

## Voice Customization Methods Overview

The system supports three distinct methods for customizing the voice characteristics of generated audiobooks:

| Method | Description | Engines Supporting | Setup Complexity | Quality |
|--------|-------------|-------------------|------------------|---------|
| **Voice Cloning** | Upload audio sample; system extracts voice characteristics | XTTSv2, BARK, YOURTTS | Medium (audio processing required) | High (with clean samples) |
| **Fine-Tuned Models** | Use pre-trained or custom TTS models optimized for specific voices/styles | All engines | Low to High (depends on source) | Highest (purpose-trained) |
| **Built-in Speakers** | Select from pre-configured voice personas included with each engine | XTTSv2 (52 voices), BARK (140 speakers), YOURTTS (4 voices) | None (ready to use) | Good to High |

### Voice Cloning from Audio Samples

Voice cloning allows users to upload an audio file containing a voice sample (10-30 seconds recommended). The `VoiceExtractor` class processes this sample through a pipeline that includes:

- Format validation and conversion to WAV
- Background noise detection using Voice Activity Detection (VAD)
- Optional vocal separation using Demucs (if background detected)
- Silence removal and audio trimming
- Normalization and spectral enhancement

The processed voice file is then used by compatible TTS engines to synthesize speech matching the original speaker's characteristics.

**Sources:** [lib/classes/voice_extractor.py:14-321]()

### Fine-Tuned Models

Fine-tuned models are TTS models that have been trained or fine-tuned on specific voices, languages, or speaking styles. The system supports:

- **Internal models**: Default models provided by each engine
- **Preset models**: Pre-configured models loaded via `PresetLoader`
- **Custom models**: User-uploaded model files packaged as ZIP archives

Each engine defines required files and model structure in `default_engine_settings`. For example, XTTSv2 requires `['config.json', 'model.pth', 'vocab.json', 'ref.wav']`.

**Sources:** [lib/conf_models.py:55-179]()

### Built-in Speaker Selection

Each TTS engine includes a library of pre-configured speaker voices that require no additional setup. These are defined in the `voices` dictionary within `default_engine_settings`:

- **XTTSv2**: 52 named voices (e.g., "Claribel Dervla", "Andrew Chipper")
- **BARK**: 140 language-specific speakers (e.g., "en_speaker_0" through "en_speaker_9" for English)
- **YOURTTS**: 4 voices ("Machinella-5", "ElectroMale-2", etc.)
- **VITS, FAIRSEQ, TACOTRON2**: No built-in voices (rely on voice cloning or fine-tuned models)

**Sources:** [lib/conf_models.py:73-94](), [lib/conf_models.py:104-149](), [lib/conf_models.py:177]()

---

## Voice Customization Architecture

### Integration with TTS Pipeline

```mermaid
graph TB
    UserInput["User Input<br/>(GUI/CLI)"]
    
    subgraph "Voice Configuration"
        VoiceMethod{"Voice Method<br/>Selection"}
        VoiceFile["Voice File Upload<br/>session['voice']"]
        ModelSelect["Fine-Tuned Model<br/>session['fine_tuned']"]
        SpeakerSelect["Built-in Speaker<br/>session['speaker']"]
    end
    
    subgraph "Voice Processing"
        VoiceExtractor["VoiceExtractor<br/>extract_voice()"]
        
        subgraph "Extraction Pipeline"
            ValidateFormat["_validate_format()<br/>Check audio format"]
            Convert2Wav["_convert2wav()<br/>FFmpeg conversion"]
            DetectBG["BackgroundDetector<br/>_detect_background()"]
            DemucsVoice["_demucs_voice()<br/>Vocal separation"]
            TrimClean["_trim_and_clean()<br/>Silence removal"]
            Normalize["normalize_audio()<br/>FFmpeg filters"]
        end
        
        ProcessedVoice["Processed Voice<br/>voice_dir/{name}.wav"]
    end
    
    subgraph "Model Management"
        PresetLoader["PresetLoader<br/>load_engine_presets()"]
        ModelCache["Model Cache<br/>tts_dir/models"]
        CustomModel["Custom Model ZIP<br/>Extraction & validation"]
    end
    
    subgraph "TTS Engines"
        TTSManager["TTSManager<br/>convert_sentence2audio()"]
        EngineImpl["Engine Implementation<br/>(XTTSv2/BARK/etc.)"]
    end
    
    UserInput --> VoiceMethod
    
    VoiceMethod -->|"Voice Cloning"| VoiceFile
    VoiceMethod -->|"Fine-Tuned"| ModelSelect
    VoiceMethod -->|"Built-in"| SpeakerSelect
    
    VoiceFile --> VoiceExtractor
    VoiceExtractor --> ValidateFormat
    ValidateFormat --> Convert2Wav
    Convert2Wav --> DetectBG
    DetectBG -->|"Background detected"| DemucsVoice
    DetectBG -->|"No background"| TrimClean
    DemucsVoice --> TrimClean
    TrimClean --> Normalize
    Normalize --> ProcessedVoice
    
    ModelSelect --> PresetLoader
    ModelSelect --> CustomModel
    PresetLoader --> ModelCache
    CustomModel --> ModelCache
    
    ProcessedVoice --> TTSManager
    SpeakerSelect --> TTSManager
    ModelCache --> TTSManager
    TTSManager --> EngineImpl
```

**Sources:** [lib/classes/voice_extractor.py:14-31](), [lib/classes/voice_extractor.py:282-321](), [lib/classes/tts_engines/common/preset_loader.py]() (referenced)

### Voice Method Code Mapping

```mermaid
graph LR
    subgraph "Voice Cloning Components"
        VE["VoiceExtractor<br/>voice_extractor.py"]
        BD["BackgroundDetector<br/>background_detector.py"]
        SP["SubprocessPipe<br/>subprocess_pipe.py"]
        
        VE_methods["Methods:<br/>extract_voice()<br/>_convert2wav()<br/>_demucs_voice()<br/>normalize_audio()"]
        
        VE --> VE_methods
        VE --> BD
        VE --> SP
    end
    
    subgraph "Model Management Components"
        PL["PresetLoader<br/>preset_loader.py"]
        CM["default_engine_settings<br/>conf_models.py:55-179"]
        
        PL_cache["Thread-safe cache<br/>@lru_cache"]
        
        PL --> PL_cache
        CM --> PL
    end
    
    subgraph "Built-in Voice Components"
        Voices["voices dict<br/>conf_models.py"]
        
        XTTS_voices["XTTSv2: 52 voices<br/>lines 73-94"]
        BARK_voices["BARK: 140 speakers<br/>lines 104-149"]
        YOURTTS_voices["YOURTTS: 4 voices<br/>line 177"]
        
        Voices --> XTTS_voices
        Voices --> BARK_voices
        Voices --> YOURTTS_voices
    end
    
    subgraph "Session State"
        Session["session dict<br/>(DictProxy)"]
        
        Keys["Keys:<br/>session['voice']<br/>session['fine_tuned']<br/>session['speaker']<br/>session['voice_dir']"]
        
        Session --> Keys
    end
    
    VE --> Session
    PL --> Session
    Voices --> Session
```

**Sources:** [lib/classes/voice_extractor.py:14-31](), [lib/classes/background_detector.py:11-66](), [lib/classes/subprocess_pipe.py:5-126](), [lib/conf_models.py:55-179]()

---

## Voice Selection Decision Flow

The system determines which voice customization method to use based on user input and engine capabilities:

```mermaid
flowchart TD
    Start["Start TTS<br/>Conversion"]
    
    CheckVoice{"session['voice']<br/>exists?"}
    CheckModel{"session['fine_tuned']<br/>!= 'internal'?"}
    CheckSpeaker{"session['speaker']<br/>provided?"}
    
    VoiceClone["Use Voice Cloning<br/>Load processed voice from<br/>session['voice_dir']"]
    LoadModel["Load Fine-Tuned Model<br/>from models_dir or<br/>custom_model_dir"]
    UseSpeaker["Use Built-in Speaker<br/>Load from engine's<br/>voices dict"]
    DefaultVoice["Use Engine Default<br/>Internal model +<br/>default speaker"]
    
    ExtractCheck{"Voice file<br/>processed?"}
    ExtractVoice["VoiceExtractor.<br/>extract_voice()"]
    
    ValidateModel{"Model files<br/>valid?"}
    LoadFromCache["Load from<br/>PresetLoader cache"]
    
    EngineSupport{"Engine supports<br/>voice cloning?"}
    Error["Error: Engine does not<br/>support voice cloning"]
    
    SynthesizeSpeech["TTSManager.<br/>convert_sentence2audio()<br/>with voice/model/speaker"]
    
    Start --> CheckVoice
    CheckVoice -->|Yes| ExtractCheck
    CheckVoice -->|No| CheckModel
    
    ExtractCheck -->|No| ExtractVoice
    ExtractCheck -->|Yes| EngineSupport
    ExtractVoice --> EngineSupport
    
    EngineSupport -->|Yes| VoiceClone
    EngineSupport -->|No| Error
    
    CheckModel -->|Yes| ValidateModel
    CheckModel -->|No| CheckSpeaker
    
    ValidateModel -->|Yes| LoadFromCache
    ValidateModel -->|No| LoadModel
    LoadFromCache --> LoadModel
    
    CheckSpeaker -->|Yes| UseSpeaker
    CheckSpeaker -->|No| DefaultVoice
    
    VoiceClone --> SynthesizeSpeech
    LoadModel --> SynthesizeSpeech
    UseSpeaker --> SynthesizeSpeech
    DefaultVoice --> SynthesizeSpeech
```

**Sources:** [lib/classes/voice_extractor.py:282-321](), [lib/classes/tts_engines/common/preset_loader.py]() (referenced), [lib/conf_models.py:55-179]()

---

## Engine-Specific Voice Capabilities

### Voice Method Support by Engine

| Engine | Voice Cloning | Fine-Tuned Models | Built-in Speakers | Sample Rate | Notes |
|--------|---------------|-------------------|-------------------|-------------|-------|
| **XTTSv2** | ✓ | ✓ | ✓ (52 voices) | 24000 Hz | Best voice cloning quality; requires 10-30s clean audio |
| **BARK** | ✓ | ✓ | ✓ (140 speakers) | 24000 Hz | Language-specific speakers; supports non-verbal sounds |
| **VITS** | ✓ (via VC) | ✓ | ✗ | 22050 Hz | Requires voice conversion post-processing |
| **FAIRSEQ** | ✓ (via VC) | ✓ | ✗ | 16000 Hz | 1100+ languages; uses voice conversion for cloning |
| **TACOTRON2** | ✓ (via VC) | ✓ | ✗ | 22050 Hz | Single-speaker models; voice conversion recommended |
| **YOURTTS** | ✓ | ✓ | ✓ (4 voices) | 16000 Hz | Limited language support (en, fr, pt) |

**Legend:** ✓ = Supported, ✗ = Not supported, VC = Voice Conversion required

**Sources:** [lib/conf_models.py:56-96](), [lib/conf_models.py:97-151](), [lib/conf_models.py:152-158](), [lib/conf_models.py:159-165](), [lib/conf_models.py:166-172](), [lib/conf_models.py:173-179]()

### Voice Conversion Requirements

Some engines require a two-step process for voice cloning:

1. **TTS Generation**: Generate speech using the engine's default voice
2. **Voice Conversion**: Apply voice characteristics from the sample using a voice conversion model

```mermaid
graph LR
    subgraph "Engines with Direct Voice Cloning"
        XTTS["XTTSv2"]
        BARK["BARK"]
        YOURTTS["YOURTTS"]
        
        DirectFlow["Voice Sample → TTS Engine → Output Audio"]
    end
    
    subgraph "Engines Requiring Voice Conversion"
        VITS["VITS"]
        FAIRSEQ["FAIRSEQ"]
        TACO["TACOTRON2"]
        
        VCFlow["Voice Sample → TTS Engine → Voice Converter → Output Audio"]
        
        VCModels["Voice Conversion Models<br/>TTS_VOICE_CONVERSION"]
        
        freevc24["freevc24<br/>24kHz, multilingual"]
        knnvc["knnvc<br/>16kHz, multi-dataset"]
        openvoice_v1["openvoice_v1<br/>22.05kHz"]
        openvoice_v2["openvoice_v2<br/>22.05kHz"]
        
        VCModels --> freevc24
        VCModels --> knnvc
        VCModels --> openvoice_v1
        VCModels --> openvoice_v2
        
        VCFlow --> VCModels
    end
```

**Sources:** [lib/conf_models.py:16-21](), [lib/conf_models.py:48]()

---

## Voice Requirements and Recommendations

### Voice Sample Requirements for Cloning

The `VoiceExtractor` class accepts the following audio formats:

**Supported Formats:** Defined in `voice_formats` configuration (typically includes WAV, MP3, FLAC, OGG, M4A, AAC, WMA, OPUS)

**Optimal Characteristics:**
- **Duration**: 10-30 seconds (minimum 12 seconds for most engines, 20 seconds for BARK)
- **Quality**: Clean recording with minimal background noise
- **Content**: Natural speech, preferably varied intonation
- **Format**: Any common audio format (automatically converted to WAV)
- **Channels**: Mono or stereo (automatically converted to mono)

**Sources:** [lib/classes/voice_extractor.py:32-38](), [lib/classes/voice_extractor.py:167-227](), [lib/conf.py]() (voice_formats reference)

### Sample Rate Compatibility

Each engine operates at a specific sample rate. The `VoiceExtractor` automatically resamples audio to match:

```python
# Sample rate determined from engine preset
models = load_engine_presets(session['tts_engine'])
self.samplerate = models[session['fine_tuned']]['samplerate']
```

During normalization, audio is resampled to the engine's required rate using FFmpeg.

**Sources:** [lib/classes/voice_extractor.py:29-30](), [lib/classes/voice_extractor.py:228-280]()

### VRAM and Processing Requirements

Voice customization affects memory requirements:

| Method | VRAM Impact | Processing Time | Notes |
|--------|-------------|-----------------|-------|
| **Voice Cloning** | Low (one-time extraction) | 30-90 seconds per voice | Uses Demucs if background detected (+2GB VRAM) |
| **Fine-Tuned Models** | Varies by model | Instant (loading only) | Larger models require more VRAM |
| **Built-in Speakers** | None | Instant | No additional memory overhead |

The `VRAMDetector` class monitors available memory to prevent out-of-memory errors during voice processing.

**Sources:** [lib/classes/voice_extractor.py:89-119](), [lib/classes/vram_detector.py:6-206]()

---

## Session State Management

Voice customization settings are stored in the session state:

```python
# Voice-related session keys
session['voice']              # Path to uploaded voice file
session['voice_dir']          # Directory for processed voices
session['fine_tuned']         # Selected fine-tuned model name
session['speaker']            # Selected built-in speaker name
session['custom_model']       # Path to custom model ZIP
session['custom_model_dir']   # Extracted custom model directory
session['tts_engine']         # Selected TTS engine
```

The session state is managed by `SessionContext` (see [Session Management](#2.3)) and persists across the conversion process, allowing voice settings to be accessed by all TTS operations.

**Sources:** [lib/classes/voice_extractor.py:15-31](), session state referenced throughout

---

## Next Steps

- For detailed voice extraction pipeline implementation, see [Voice Cloning and Extraction](#4.1)
- For custom model structure and upload process, see [Fine-Tuned Models and Custom Models](#4.2)
- For complete lists of available voices per engine, see [Built-in Voice Library](#4.3)
- For TTS engine configuration and parameters, see [Text-to-Speech Engines](#2.4)

---

