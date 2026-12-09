<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 4 Text-to-Speech Integration · fetched 2026-12-09 -->

# Text-to-Speech Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/ffprobewrapper.py](aeneas/ffprobewrapper.py)
- [aeneas/language.py](aeneas/language.py)
- [aeneas/sd.py](aeneas/sd.py)
- [aeneas/synthesizer.py](aeneas/synthesizer.py)
- [aeneas/ttswrappers/basettswrapper.py](aeneas/ttswrappers/basettswrapper.py)
- [aeneas/ttswrappers/espeakngttswrapper.py](aeneas/ttswrappers/espeakngttswrapper.py)
- [aeneas/ttswrappers/espeakttswrapper.py](aeneas/ttswrappers/espeakttswrapper.py)
- [aeneas/ttswrappers/festivalttswrapper.py](aeneas/ttswrappers/festivalttswrapper.py)

</details>



This page documents the Text-to-Speech (TTS) integration within the aeneas system. The TTS system is responsible for synthesizing text fragments into audio, which is a critical part of the alignment process. For information on the specific TTS engines like eSpeak and Festival, see [eSpeak and Festival](#4.1). For cloud-based TTS services, see [Cloud TTS Services](#4.2).

## 1. Overview

The aeneas library uses Text-to-Speech engines to convert text fragments into audio files, which are then aligned with the original audio using Dynamic Time Warping. The TTS system is designed with a modular architecture that allows for multiple TTS engines to be used interchangeably, supporting different languages and platforms.

```mermaid
flowchart TB
    Fragments["Text Fragments"]
    TTS["TTS System"]
    Audio["Synthesized Audio"]
    MFCC["MFCC Extraction"]
    DTW["DTW Alignment"]
    SyncMap["Synchronization Map"]
    
    Fragments --> TTS
    TTS --> Audio
    Audio --> MFCC
    MFCC --> DTW
    DTW --> SyncMap
```

Sources: [aeneas/synthesizer.py:174-216](). [aeneas/ttswrappers/basettswrapper.py:380-409]()

## 2. TTS System Architecture

The TTS system is built around a core abstraction layer that allows plugging in different TTS engines. The `Synthesizer` class acts as a factory that creates the appropriate TTS wrapper based on configuration settings.

```mermaid
classDiagram
    class Synthesizer {
        +tts_engine: BaseTTSWrapper
        +synthesize(text_file, audio_file_path)
        +clear_cache()
        +output_audio_format()
    }
    
    class BaseTTSWrapper {
        <<abstract>>
        +synthesize_multiple(text_file, output_file_path)
        +clear_cache()
        +_language_to_voice_code(language)
        #_synthesize_multiple_python()
        #_synthesize_multiple_c_extension()
        #_synthesize_multiple_subprocess()
    }
    
    class TTSCache {
        +cache: dict
        +add(fragment_info, file_info)
        +get(fragment_info)
        +clear()
    }
    
    class ESPEAKTTSWrapper {
        +HAS_C_EXTENSION_CALL: True
        +HAS_SUBPROCESS_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class FESTIVALTTSWrapper {
        +HAS_C_EXTENSION_CALL: True
        +HAS_SUBPROCESS_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class AWSTTSWrapper {
        +HAS_PYTHON_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class MacOSTTSWrapper {
        +HAS_SUBPROCESS_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class CustomTTSWrapper {
        +HAS_SUBPROCESS_CALL: True
    }
    
    Synthesizer --> BaseTTSWrapper
    BaseTTSWrapper <|-- ESPEAKTTSWrapper
    BaseTTSWrapper <|-- FESTIVALTTSWrapper
    BaseTTSWrapper <|-- AWSTTSWrapper
    BaseTTSWrapper <|-- MacOSTTSWrapper
    BaseTTSWrapper <|-- CustomTTSWrapper
    BaseTTSWrapper --> TTSCache
```

Sources: [aeneas/synthesizer.py:49-96](). [aeneas/ttswrappers/basettswrapper.py:140-156]().

## 3. The Synthesizer Class

The `Synthesizer` class functions as the main entry point for the TTS system. It's responsible for selecting and initializing the appropriate TTS engine based on the runtime configuration.

```mermaid
flowchart LR
    Config["Runtime Configuration"]
    Synth["Synthesizer"]
    ESP["ESPEAKTTSWrapper"]
    ESPNG["ESPEAKNGTTSWrapper"]
    FES["FESTIVALTTSWrapper"]
    MAC["MacOSTTSWrapper"]
    AWS["AWSTTSWrapper"]
    NUA["NuanceTTSWrapper"]
    CUS["CustomTTSWrapper"]
    
    Config -->|"tts=espeak"| Synth
    Config -->|"tts=espeak-ng"| Synth
    Config -->|"tts=festival"| Synth
    Config -->|"tts=macos"| Synth
    Config -->|"tts=aws"| Synth
    Config -->|"tts=nuance"| Synth
    Config -->|"tts=custom"| Synth
    
    Synth -->|"Default"| ESP
    Synth --> ESPNG
    Synth --> FES
    Synth --> MAC
    Synth --> AWS
    Synth --> NUA
    Synth --> CUS
```

Sources: [aeneas/synthesizer.py:98-150]()

The `Synthesizer.synthesize()` method is the main interface for synthesizing text into audio:

```python
def synthesize(self, text_file, audio_file_path, quit_after=None, backwards=False):
    """
    Synthesize the text contained in the given fragment list into a wav file.
    Return a tuple (anchors, total_time, num_chars).
    """
```

Parameters:
- `text_file`: A `TextFile` object containing the text fragments to synthesize
- `audio_file_path`: The path where the synthesized audio will be saved
- `quit_after`: Optional time limit to stop synthesis (for partial synthesis)
- `backwards`: If `True`, synthesizes from the end of the text (for tail detection)

Return value: A tuple containing time anchors, total duration, and character count.

Sources: [aeneas/synthesizer.py:174-222]()

## 4. BaseTTSWrapper

The `BaseTTSWrapper` is the abstract base class for all TTS engine wrappers. It defines a consistent interface and provides common functionality for all TTS engines.

### 4.1 Key Methods

- `synthesize_multiple()`: Main method to synthesize multiple text fragments
- `clear_cache()`: Clears the TTS cache
- `_language_to_voice_code()`: Maps language codes to voice codes

Each concrete TTS wrapper must implement at least one of these synthesis methods:
- `_synthesize_multiple_python()`: For direct Python integration
- `_synthesize_multiple_c_extension()`: For C/C++ extension calls
- `_synthesize_multiple_subprocess()`: For subprocess command-line calls

### 4.2 Call Hierarchy

The call flow for synthesizing text illustrates how the system attempts different methods based on availability:

```mermaid
flowchart TD
    subgraph "BaseTTSWrapper.synthesize_multiple"
        CheckPython{"Has Python\nCall?"}
        Python["Call _synthesize_multiple_python()"]
        CheckSuccess{"Successful?"}
        ChkCExt{"Has C Extension\nCall?"}
        CExt["Call _synthesize_multiple_c_extension()"]
        SubProc["Call _synthesize_multiple_subprocess()"]
        Return["Return result"]
    end
    
    CheckPython -->|"Yes"| Python
    Python --> CheckSuccess
    CheckSuccess -->|"Yes"| Return
    CheckSuccess -->|"No"| ChkCExt
    CheckPython -->|"No"| ChkCExt
    ChkCExt -->|"Yes"| CExt
    ChkCExt -->|"No"| SubProc
    CExt --> Return
    SubProc --> Return
```

Sources: [aeneas/ttswrappers/basettswrapper.py:363-443]()

## 5. TTSCache

The `TTSCache` provides a caching mechanism for synthesized audio fragments to avoid redundant synthesis of the same text. It stores synthesized audio files keyed by language and text content.

```mermaid
classDiagram
    class TTSCache {
        +cache: dict
        +__init__(rconf, logger)
        +keys()
        +is_cached(fragment_info)
        +add(fragment_info, file_info)
        +get(fragment_info)
        +clear()
    }
    
    class BaseTTSWrapper {
        -cache: TTSCache
        -use_cache: bool
        +_loop_use_cache()
        +_loop_no_cache()
    }
    
    BaseTTSWrapper --> TTSCache
```

Sources: [aeneas/ttswrappers/basettswrapper.py:46-137]()

The TTSCache uses a dictionary where:
- **Keys**: Tuples of `(fragment_language, fragment_text)`
- **Values**: Tuples of `(file_handler, file_path)` for cached audio files

## 6. Supported TTS Engines

Aeneas supports multiple TTS engines through specialized wrapper classes:

| TTS Engine | Wrapper Class | Access Methods | Default Path |
|------------|---------------|----------------|--------------|
| eSpeak | ESPEAKTTSWrapper | C Extension, Subprocess | "espeak" |
| eSpeak-ng | ESPEAKNGTTSWrapper | Subprocess | "espeak-ng" |
| Festival | FESTIVALTTSWrapper | C Extension, Subprocess | "text2wave" |
| AWS Polly | AWSTTSWrapper | Python API | N/A |
| Nuance | NuanceTTSWrapper | Python API | N/A |
| macOS | MacOSTTSWrapper | Subprocess | "say" |
| Custom | CustomTTSWrapper | Subprocess | Configured |

Sources: [aeneas/synthesizer.py:67-86](), [aeneas/ttswrappers/espeakttswrapper.py:45-790](), [aeneas/ttswrappers/festivalttswrapper.py:45-152]()

### 6.1 Default TTS Engine

eSpeak is the default TTS engine, and it can be selected explicitly in the configuration with `"tts=espeak"`. Being the default, it will be used if no other TTS engine is specified.

Sources: [aeneas/synthesizer.py:146-149]()

## 7. Language Support

The TTS system provides extensive language support through ISO 639-3 language codes, which are mapped to TTS-specific voice codes.

```mermaid
flowchart LR
    subgraph "Language Code Handling"
        ISO["ISO 639-3\nLanguage Code"]
        Voice["TTS-specific\nVoice Code"]
        
        ISO -->|"_language_to_voice_code()"| Voice
    end
```

Sources: [aeneas/ttswrappers/basettswrapper.py:299-322](), [aeneas/language.py:31-408]()

Each TTS wrapper defines a `LANGUAGE_TO_VOICE_CODE` dictionary that maps standard language codes to engine-specific voice codes. For example:

```python
LANGUAGE_TO_VOICE_CODE = {
    ENG: "en",         # English
    FRA: "fr",         # French
    SPA: "es",         # Spanish
    # ... many more mappings
}
```

This allows the system to be language-agnostic while properly utilizing the specific voice capabilities of each TTS engine.

Sources: [aeneas/ttswrappers/espeakttswrapper.py:639-777](), [aeneas/ttswrappers/festivalttswrapper.py:109-120]()

## 8. Performance Optimization

The TTS system includes several optimizations to improve performance:

### 8.1 TTS Caching

When enabled with `"tts_cache=True"` in the runtime configuration, the system caches synthesized audio fragments to avoid redundant synthesis of identical text fragments.

Sources: [aeneas/ttswrappers/basettswrapper.py:769-835]()

### 8.2 C/C++ Extensions

For performance-critical TTS engines like eSpeak and Festival, C/C++ extensions are provided to speed up text synthesis:

```mermaid
flowchart LR
    subgraph "Performance Optimization"
        Python["Python Implementation"]
        C["C/C++ Extensions"]
        
        Python -->|"Falls back to"| C
    end
```

- eSpeak uses the `cew` extension
- Festival uses the `cfw` extension

Sources: [aeneas/ttswrappers/espeakttswrapper.py:786-788](), [aeneas/ttswrappers/festivalttswrapper.py:157-159]()

## 9. Extending With Custom TTS

Aeneas allows users to integrate custom TTS engines by specifying:

```
"tts=custom|tts_path=/path/to/custom_tts_wrapper.py"
```

The custom wrapper should:
1. Define a `CustomTTSWrapper` class 
2. Extend `BaseTTSWrapper`
3. Implement at least one of the synthesis methods (`_synthesize_multiple_*`)

Sources: [aeneas/synthesizer.py:104-123]()

## 10. TTS Within the Alignment Process

The TTS system plays a pivotal role in the forced alignment process:

```mermaid
flowchart TD
    RealAudio["Original Audio File"]
    Text["Text File"]
    TTS["TTS System"]
    SynAudio["Synthesized Audio"]
    RealMFCC["Original MFCC"]
    SynMFCC["Synthesized MFCC"]
    DTW["DTW Aligner"]
    SyncMap["Synchronization Map"]
    
    RealAudio -->|"Extract Features"| RealMFCC
    Text --> TTS
    TTS --> SynAudio
    SynAudio -->|"Extract Features"| SynMFCC
    RealMFCC --> DTW
    SynMFCC --> DTW
    DTW --> SyncMap
```

Sources: [aeneas/sd.py:240-251]()

The synthesized audio isn't meant to sound natural or be heard by users. Instead, it serves as an intermediate representation of the text, allowing the alignment algorithm to match the text content to the original audio precisely.

## 11. Runtime Configuration Options

The following runtime configuration options affect TTS behavior:

| Configuration Key | Description | Default |
|-------------------|-------------|---------|
| `tts` | The TTS engine to use | `"espeak"` |
| `tts_path` | Path to the TTS executable | Engine-specific |
| `tts_voice_code` | Override for the voice code | `None` (use language mapping) |
| `tts_cache` | Whether to cache synthesized audio | `True` |
| `allow_unlisted_languages` | Allow languages not explicitly supported | `False` |

Sources: [aeneas/ttswrappers/basettswrapper.py:291-293](), [aeneas/synthesizer.py:103]()

---

