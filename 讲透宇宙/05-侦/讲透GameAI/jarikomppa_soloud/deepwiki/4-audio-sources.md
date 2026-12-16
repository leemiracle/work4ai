<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 4 Audio Sources · fetched 2026-11-12 -->

# Audio Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_error.h
- include/soloud_file.h
- include/soloud_file_hack_off.h
- include/soloud_file_hack_on.h
- include/soloud_internal.h
- include/soloud_speech.h
- include/soloud_wav.h
- include/soloud_wavstream.h
- src/audiosource/speech/soloud_speech.cpp
- src/audiosource/wav/soloud_wav.cpp
- src/audiosource/wav/soloud_wavstream.cpp
- src/core/soloud.cpp
- src/core/soloud_audiosource.cpp
- src/core/soloud_bus.cpp
- src/core/soloud_core_3d.cpp
- src/core/soloud_core_basicops.cpp
- src/core/soloud_core_getters.cpp
- src/core/soloud_core_setters.cpp
- src/core/soloud_core_voicegroup.cpp
- src/core/soloud_core_voiceops.cpp
- src/core/soloud_file.cpp

</details>



Audio Sources are the fundamental building blocks that provide audio content to the SoLoud engine. They represent different types of audio generators, from file-based sounds to real-time synthesis, and handle the creation of playable instances that feed into the audio mixing pipeline.

For information about the core engine that manages these sources, see [Core Engine](#3). For details on audio processing and effects applied to source output, see [Audio Processing](#5).

## System Architecture

The Audio Sources system follows a factory pattern where `AudioSource` classes create `AudioSourceInstance` objects that generate actual audio data during playback.

**Audio Source Class Hierarchy:**

```mermaid
classDiagram
    class AudioSource {
        +createInstance() AudioSourceInstance*
        +mBaseSamplerate : float
        +mChannels : unsigned int
        +mFlags : unsigned int
        +mVolume : float
        +setLooping(bool)
        +setVolume(float)
        +stop()
    }
    
    class AudioSourceInstance {
        +getAudio(float*, unsigned int, unsigned int) : unsigned int
        +hasEnded() : bool
        +seek(time, float*, unsigned int) : result
        +rewind() : result
        +mChannels : unsigned int
        +mSamplerate : float
        +mStreamTime : time
        +mFlags : unsigned int
    }
    
    class Wav {
        +load(const char*) : result
        +loadMem(unsigned char*, unsigned int) : result
        +mData : float*
        +mSampleCount : unsigned int
    }
    
    class WavStream {
        +load(const char*) : result
        +mFilename : char*
        +mMemFile : File*
        +mStreamFile : File*
    }
    
    class Speech {
        +setText(const char*)
        +mText : char*
        +mBaseFrequency : float
        +mBaseSpeed : float
    }
    
    class WavInstance {
        +mParent : Wav*
        +mOffset : unsigned int
    }
    
    class WavStreamInstance {
        +mParent : WavStream*
        +mFile : File*
        +mCodec : union
    }
    
    class SpeechInstance {
        +mParent : Speech*
        +mSynth : darray
    }
    
    AudioSource <|-- Wav
    AudioSource <|-- WavStream  
    AudioSource <|-- Speech
    AudioSourceInstance <|-- WavInstance
    AudioSourceInstance <|-- WavStreamInstance
    AudioSourceInstance <|-- SpeechInstance
    Wav --> WavInstance : creates
    WavStream --> WavStreamInstance : creates
    Speech --> SpeechInstance : creates
```

**Audio Source Instance Lifecycle:**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Soloud as "Soloud"
    participant Source as "AudioSource"
    participant Instance as "AudioSourceInstance"
    participant Mixer as "Audio Mixer"
    
    App->>Soloud: play(audioSource)
    Soloud->>Source: createInstance()
    Source->>Instance: new Instance()
    Instance-->>Source: instance
    Source-->>Soloud: instance
    Soloud->>Soloud: findFreeVoice_internal()
    Soloud->>Instance: init(source, playIndex)
    
    loop Audio Processing
        Mixer->>Instance: getAudio(buffer, samples, bufferSize)
        Instance->>Instance: generate/decode audio
        Instance-->>Mixer: samples written
        Mixer->>Instance: hasEnded()
        Instance-->>Mixer: boolean
    end
    
    Soloud->>Instance: delete instance
```

Sources: [include/soloud_audiosource.h:25-353](), [src/core/soloud_audiosource.cpp:27-352](), [src/core/soloud_core_basicops.cpp:32-110]()

## Base Classes

### AudioSource

The `AudioSource` class serves as the abstract base class for all audio content providers. It defines the interface for creating instances and managing source-level properties.

| Property | Type | Purpose |
|----------|------|---------|
| `mBaseSamplerate` | `float` | Native sample rate of the audio content |
| `mChannels` | `unsigned int` | Number of audio channels (1=mono, 2=stereo, etc.) |
| `mFlags` | `unsigned int` | Behavioral flags (looping, 3D processing, etc.) |
| `mVolume` | `float` | Default volume for created instances |
| `mFilter` | `Filter*[8]` | Per-source audio filters |

Key flags include:
- `SHOULD_LOOP` - Instances loop by default
- `SINGLE_INSTANCE` - Only one instance can play at a time  
- `PROCESS_3D` - Enable 3D spatial processing
- `INAUDIBLE_KILL` - Stop when inaudible
- `DISABLE_AUTOSTOP` - Don't auto-stop when finished

Sources: [include/soloud_audiosource.h:206-353](), [src/core/soloud_audiosource.cpp:184-352]()

### AudioSourceInstance  

The `AudioSourceInstance` class represents a runtime playing instance of an audio source. Each call to `Soloud::play()` creates a new instance.

**Core Interface:**
- `getAudio()` - Generates audio samples for mixing
- `hasEnded()` - Reports when playback is complete
- `seek()` - Seeks to a specific time position
- `rewind()` - Resets to the beginning

**State Management:**
- `mStreamTime` - Total time the instance has played
- `mStreamPosition` - Current position in the audio stream
- `mSamplerate` - Current playback sample rate (affected by speed changes)
- `mChannelVolume[]` - Per-channel volume levels for panning

Sources: [include/soloud_audiosource.h:102-201](), [src/core/soloud_audiosource.cpp:68-181]()

## File-Based Audio Sources

### Wav - Preloaded Audio Files

The `Wav` class loads entire audio files into memory for low-latency playback. It supports multiple formats through integrated decoders.

**Supported Formats:**
- WAV (via dr_wav)
- OGG Vorbis (via stb_vorbis) 
- MP3 (via dr_mp3)
- FLAC (via dr_flac)

**Loading Methods:**
```cpp
// From file path
wav.load("sound.wav");

// From memory buffer  
wav.loadMem(data, length, copy, takeOwnership);

// From raw audio data
wav.loadRawWave(floatData, samples, samplerate, channels);
```

The `WavInstance` class provides playback by copying samples from the preloaded buffer with offset tracking.

Sources: [include/soloud_wav.h:25-60](), [src/audiosource/wav/soloud_wav.cpp:36-397]()

### WavStream - Streaming Audio Files

The `WavStream` class streams audio files from disk without loading them entirely into memory, suitable for music and long audio files.

**Format Detection:**
The system automatically detects formats by examining file headers:
- `MAKEDWORD('R','I','F','F')` for WAV
- `MAKEDWORD('O','g','g','S')` for OGG  
- `MAKEDWORD('f','L','a','C')` for FLAC
- MP3 detected by attempting decode

**Streaming Architecture:**
```mermaid
graph TD
    File["File*"] --> WavStreamInstance["WavStreamInstance"]
    WavStreamInstance --> Codec["Codec Union"]
    Codec --> OGG["stb_vorbis*"]
    Codec --> FLAC["drflac*"] 
    Codec --> MP3["drmp3*"]
    Codec --> WAV["drwav*"]
    
    OGG --> Buffer["Audio Buffer"]
    FLAC --> Buffer
    MP3 --> Buffer
    WAV --> Buffer
    Buffer --> Mixer["Audio Mixer"]
```

Each `WavStreamInstance` maintains its own file handle and decoder state, allowing multiple simultaneous streams of the same file.

Sources: [include/soloud_wavstream.h:25-107](), [src/audiosource/wav/soloud_wavstream.cpp:36-680]()

## Synthesized Audio Sources

### Speech - Text-to-Speech Synthesis

The `Speech` class provides real-time text-to-speech synthesis using the Klatt synthesizer algorithm.

**Configuration Parameters:**
- `mBaseFrequency` - Fundamental frequency (pitch)
- `mBaseSpeed` - Speaking rate 
- `mBaseDeclination` - Pitch declination over time
- `mBaseWaveform` - Vocal tract waveform type

**Text Processing:**
The synthesizer processes text through phoneme conversion and generates audio using formant synthesis. The `SpeechInstance` maintains synthesis state and generates samples on-demand.

Sources: [include/soloud_speech.h:25-68](), [src/audiosource/speech/soloud_speech.cpp:29-161]()

## 3D Audio Integration

Audio sources can be enhanced with 3D spatial processing through the `AudioSourceInstance3dData` class, which maintains spatial state separate from the main audio thread.

**3D Properties:**
- Position and velocity vectors
- Distance attenuation parameters  
- Doppler effect configuration
- Custom colliders and attenuators

**Processing Pipeline:**
```mermaid
graph LR
    Source["AudioSource"] --> Instance["AudioSourceInstance"]
    Instance --> Data3D["AudioSourceInstance3dData"]
    Data3D --> Position["3D Position"]
    Data3D --> Attenuation["Distance Attenuation"]
    Data3D --> Doppler["Doppler Effect"]
    
    Position --> Speaker["Speaker Mapping"]
    Attenuation --> Volume["Volume Calculation"]
    Doppler --> Pitch["Pitch Adjustment"]
    
    Speaker --> Output["Audio Output"]
    Volume --> Output
    Pitch --> Output
```

The 3D processing occurs outside the audio mutex to avoid blocking the audio thread, with results applied during mixing.

Sources: [include/soloud_audiosource.h:51-99](), [src/core/soloud_audiosource.cpp:30-66](), [src/core/soloud_core_3d.cpp:177-509]()

## Instance Management

The SoLoud engine manages audio source instances through a voice allocation system. Each instance occupies a voice slot and is tracked by handle.

**Voice Allocation:**
1. `Soloud::findFreeVoice_internal()` locates available slots
2. Oldest unprotected voices are stopped when needed
3. Handles encode voice index and play index for validation

**Cleanup and Lifecycle:**
- Instances auto-stop when `hasEnded()` returns true
- Manual stopping via `Soloud::stop(handle)`
- Source destruction stops all instances via `AudioSource::stop()`

Sources: [src/core/soloud_core_basicops.cpp:32-187](), [src/core/soloud_core_getters.cpp:309-354]()

---

