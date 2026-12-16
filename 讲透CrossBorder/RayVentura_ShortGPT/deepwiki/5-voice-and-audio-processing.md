<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 5 Voice and Audio Processing · fetched 2026-11-17 -->

# Voice and Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/api_utils/image_api.py](shortGPT/api_utils/image_api.py)
- [shortGPT/audio/__init__.py](shortGPT/audio/__init__.py)
- [shortGPT/audio/audio_utils.py](shortGPT/audio/audio_utils.py)
- [shortGPT/config/languages.py](shortGPT/config/languages.py)
- [shortGPT/engine/content_translation_engine.py](shortGPT/engine/content_translation_engine.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of ShortGPT's voice and audio processing capabilities. It covers the text-to-speech (TTS) voice generation system, audio manipulation utilities, and language support functionality used throughout the content creation pipelines. For information about how these components integrate with the content generation process, see [Content Engine System](#2).

## Overview

ShortGPT's voice and audio processing system enables automated voiceover generation and audio manipulation for content creation. The system provides a consistent interface for different TTS providers, supports multiple languages, and includes utilities for audio manipulation such as speed adjustment, transcription, and speech block detection.

```mermaid
flowchart TD
    subgraph "Voice and Audio System"
        direction TB
        VM["VoiceModule
        (Abstract Interface)"]
        ELTTS["ElevenLabsVoiceModule"]
        ETSS["EdgeTTSVoiceModule"]
        AU["Audio Utilities"]
        LS["Language Support"]
    end
    
    VM --> ELTTS
    VM --> ETSS
    
    subgraph "External Services"
        ELAPI["ElevenLabs API"]
        ETAPI["Edge TTS API"]
    end
    
    ELTTS --> ELAPI
    ETSS --> ETAPI
    
    subgraph "Content Engines"
        CE["Content Engines"]
    end
    
    CE -- "Uses" --> VM
    CE -- "Uses" --> AU
    CE -- "Configures" --> LS
    
    subgraph "Audio Utilities"
        AD["Audio Duration"]
        WH["Whisper Transcription"]
        AS["Audio Speed Adjustment"]
        SB["Speech Block Detection"]
    end
    
    AU --> AD
    AU --> WH
    AU --> AS
    AU --> SB
```

Sources: [shortGPT/audio/__init__.py](), [shortGPT/audio/audio_utils.py]()

## Voice Module System

The Voice Module system provides a unified interface for different text-to-speech (TTS) providers. This abstraction allows the content engines to generate voiceovers without being tightly coupled to specific TTS services.

```mermaid
classDiagram
    class VoiceModule {
        <<Abstract>>
        +generate_voice(text, outputFile)
        +get_remaining_characters()
        +set_voice_settings(settings)
    }
    
    class ElevenLabsVoiceModule {
        -apiKey: string
        -voiceID: string
        -stability: float
        -similarity: float
        +generate_voice(text, outputFile)
        +get_remaining_characters()
        +set_voice_settings(settings)
    }
    
    class EdgeTTSVoiceModule {
        -voiceName: string
        -language: Language
        -gender: string
        +generate_voice(text, outputFile)
        +get_remaining_characters()
        +set_voice_settings(settings)
    }
    
    VoiceModule <|-- ElevenLabsVoiceModule
    VoiceModule <|-- EdgeTTSVoiceModule
```

The VoiceModule interface defines these key operations:

1. `generate_voice(text, outputFile)`: Converts text to spoken audio and saves it to the specified output file
2. `get_remaining_characters()`: Returns the number of characters that can still be processed (relevant for services with usage limits)
3. `set_voice_settings(settings)`: Configures voice parameters like voice ID, stability, and similarity

Voice modules are used by content engines, which pass text content to be converted to speech:

```mermaid
sequenceDiagram
    participant CE as ContentEngine
    participant VM as VoiceModule
    participant TTS as TTS Service
    
    CE->>VM: generate_voice(text, outputFile)
    VM->>TTS: API request with text
    TTS-->>VM: Audio data
    VM->>VM: Save to outputFile
    VM-->>CE: Return outputFile path
    
    CE->>VM: get_remaining_characters()
    VM->>TTS: Check quota/usage
    TTS-->>VM: Characters remaining
    VM-->>CE: Return character count
```

Sources: [shortGPT/engine/content_translation_engine.py:12-13](), [shortGPT/engine/content_translation_engine.py:25-33]()

## Audio Utility Functions

ShortGPT includes several utility functions for audio processing:

### Audio Transcription

The system uses Whisper for audio transcription, which enables:
- Converting speech to text for content analysis
- Generating captions for videos
- Identifying speech segments for translation

```python
# Function to transcribe audio files
def audioToText(filename, model_size="base"):
    from whisper_timestamped import load_model, transcribe_timestamped
    global WHISPER_MODEL
    if (WHISPER_MODEL == None):
        WHISPER_MODEL = load_model(model_size)
    gen = transcribe_timestamped(WHISPER_MODEL, filename, verbose=False, fp16=False)
    return gen
```

Sources: [shortGPT/audio/audio_utils.py:72-78]()

### Audio Speed Adjustment

The system can adjust audio playback speed to match desired durations:

```python
# Function to speed up audio to match expected duration
def speedUpAudio(tempAudioPath, outputFile, expected_duration=None):
    tempAudioPath, duration = get_asset_duration(tempAudioPath, False)
    if not expected_duration:
        if (duration > 57):
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tempAudioPath, '-af', f'atempo={(duration/57):.5f}', outputFile])
        else:
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tempAudioPath, outputFile])
    else:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tempAudioPath, '-af', f'atempo={(duration/expected_duration):.5f}', outputFile])
    if (os.path.exists(outputFile)):
        return outputFile
```

This function is particularly important in the content translation process, where translated audio segments need to match the timing of the original content.

Sources: [shortGPT/audio/audio_utils.py:45-56]()

### Audio Download and Processing

For content that uses external audio sources, the system provides utilities to download and process them:

```python
# Function to download audio from YouTube
def downloadYoutubeAudio(url, outputFile):
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "no_color": True,
        "no_call_home": True,
        "no_check_certificate": True,
        "format": "bestaudio/best", 
        "outtmpl": outputFile
    }
    # ... implementation details ...
```

Sources: [shortGPT/audio/audio_utils.py:15-43]()

### Background Audio Separation

For videos with mixed audio, the system can separate speech from background music:

```python
def run_background_audio_split(sound_file_path):
    # Uses spleeter to separate vocals from background music
    # ... implementation details ...
```

Sources: [shortGPT/audio/audio_utils.py:90-106]()

## Language Support

ShortGPT provides extensive multi-language support for voice generation and content translation. The system defines:

1. A comprehensive `Language` enum with 79 supported languages
2. Mappings between languages and their ISO code acronyms
3. Voice name mappings for different TTS services

### Language Enumeration

The `Language` enum in `languages.py` defines all supported languages:

```python
class Language(Enum):
    ENGLISH = "English"
    SPANISH = "Spanish"
    FRENCH = "French"
    # ... and many more languages
```

Sources: [shortGPT/config/languages.py:4-79]()

### Language Mappings

The system provides bidirectional mappings between language names and ISO code acronyms:

```python
LANGUAGE_ACRONYM_MAPPING = {
    Language.ENGLISH: "en",
    Language.SPANISH: "es",
    # ... more mappings
}

ACRONYM_LANGUAGE_MAPPING = {v: k for k, v in LANGUAGE_ACRONYM_MAPPING.items()}
```

These mappings are used to:
- Convert between full language names and acronyms
- Identify languages from transcription results
- Configure TTS services with the correct language codes

Sources: [shortGPT/config/languages.py:90-167]()

### Voice Configurations

For each language, the system defines appropriate voice configurations for different TTS providers:

```python
EDGE_TTS_VOICENAME_MAPPING = {
    Language.ENGLISH: {'male': 'en-AU-WilliamNeural', 'female': 'en-AU-NatashaNeural'},
    Language.SPANISH: {'male': 'es-AR-TomasNeural', 'female': 'es-AR-ElenaNeural'},
    # ... more voice mappings
}

ELEVEN_SUPPORTED_LANGUAGES = [
    Language.ENGLISH,
    Language.SPANISH,
    # ... other supported languages
]
```

These mappings ensure that when a language is selected, the system can automatically choose an appropriate voice for that language.

Sources: [shortGPT/config/languages.py:81-88](), [shortGPT/config/languages.py:169-245]()

## Integration with Content Engines

Voice and audio processing is a critical part of the content creation workflow. The primary integration point is through the `ContentTranslationEngine`, which uses voice modules to generate translated audio for videos.

```mermaid
sequenceDiagram
    participant CE as ContentTranslationEngine
    participant VM as VoiceModule
    participant AU as AudioUtils
    participant EE as EditingEngine
    
    Note over CE,VM: Translation Pipeline
    
    CE->>AU: audioToText(video_audio)
    AU-->>CE: Return transcription
    
    CE->>CE: Extract speech blocks
    
    loop For each speech block
        CE->>CE: Translate text
        CE->>VM: generate_voice(translated_text, output_path)
        VM-->>CE: Return voice file path
        CE->>AU: speedUpAudio(voice_file, expected_duration)
        AU-->>CE: Return adjusted audio
    end
    
    CE->>EE: Add audio to editing steps
    CE->>EE: renderVideo(output_path)
```

The `ContentTranslationEngine` performs these key steps:

1. **Transcribe Audio**: Convert the original audio to text using Whisper
2. **Translate Content**: Translate the text to the target language
3. **Generate Translated Audio**: Use the voice module to create audio for each translated segment
4. **Speed Adjustment**: Adjust each audio segment to match the timing of the original content
5. **Editing and Rendering**: Combine all audio segments with the original video

Sources: [shortGPT/engine/content_translation_engine.py:23-131]()

## Performance Considerations

When working with voice and audio processing, several factors can affect performance:

| Consideration | Description | Impact |
|---------------|-------------|--------|
| Audio Quality | Higher quality voice generation requires more processing time | Affects production speed |
| Character Limits | TTS services often have character limits | May require API key rotation or paid plans for large projects |
| Language Support | Different TTS services support different languages | May need to use different voice modules for certain languages |
| Processing Time | Transcription and voice generation can be time-intensive | May become bottlenecks in the content creation pipeline |
| Timing Accuracy | Translated segments need to match original timing | Requires audio speed adjustment and careful synchronization |

The system handles these considerations by:
- Checking remaining character quotas before starting translation
- Adjusting audio speed to match timing constraints
- Providing multiple voice module options for different use cases

Sources: [shortGPT/engine/content_translation_engine.py:52-56](), [shortGPT/audio/audio_utils.py:45-56]()

## Conclusion

ShortGPT's voice and audio processing system provides a robust foundation for automated content creation. By abstracting TTS services behind a common interface, supporting multiple languages, and providing utilities for audio manipulation, the system enables complex workflows like video translation and voiceover generation.

The modular design allows for easy extension with new voice providers or audio processing capabilities while maintaining compatibility with the existing content engines.

---

