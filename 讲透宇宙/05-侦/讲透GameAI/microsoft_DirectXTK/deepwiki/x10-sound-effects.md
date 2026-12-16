<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Sound Effects · fetched 2026-11-12 -->

# Sound Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Audio/AudioEngine.cpp
- Audio/DynamicSoundEffectInstance.cpp
- Audio/SoundCommon.cpp
- Audio/SoundCommon.h
- Audio/SoundEffect.cpp
- Audio/SoundEffectInstance.cpp
- Audio/SoundStreamInstance.cpp
- Audio/WaveBank.cpp
- Audio/WaveBankReader.cpp
- Inc/Audio.h

</details>



This document covers the DirectXTK audio system's sound effect classes, which provide in-memory audio playback with full control over volume, pitch, pan, and 3D positioning. Sound effects are designed for short audio clips that need responsive playback and real-time parameter changes.

For information about streaming audio from large files, see [Sound Effects](#2.3.3). For wave bank management and file loading, see [Wave Banks and File Loading](#2.3.2). For core audio engine functionality, see [Audio Engine](#2.3.1).

## Overview

The sound effects system consists of three main components: `SoundEffect` for loading and managing audio data, `SoundEffectInstance` for playback control, and `DynamicSoundEffectInstance` for procedural audio generation. All sound effects integrate with the AudioEngine's voice pooling system and support 3D spatial audio.

## Core Sound Effect Classes

```mermaid
graph TB
    subgraph "Audio Data Management"
        SE["SoundEffect"]
        WB["WaveBank"]
    end
    
    subgraph "Playback Instances"
        SEI["SoundEffectInstance"]
        SSI["SoundStreamInstance"] 
        DSEI["DynamicSoundEffectInstance"]
    end
    
    subgraph "Implementation Base"
        SEIB["SoundEffectInstanceBase"]
        IVNB["IVoiceNotify"]
    end
    
    subgraph "XAudio2 Integration"
        AE["AudioEngine"]
        XV["IXAudio2SourceVoice"]
    end
    
    SE --> SEI
    WB --> SEI
    WB --> SSI
    
    SEI --> SEIB
    SSI --> SEIB
    DSEI --> SEIB
    
    SEIB --> IVNB
    SEIB --> AE
    SEIB --> XV
    
    SE --> AE
    WB --> AE
```

Sources: [Inc/Audio.h:443-521](), [Audio/SoundEffect.cpp:33-178](), [Audio/SoundEffectInstance.cpp:21-124](), [Audio/SoundCommon.h:104-417]()

### SoundEffect Class

The `SoundEffect` class manages in-memory audio data and supports creating multiple playback instances. It loads audio from WAV files or memory buffers and handles various audio formats.

| Method | Purpose |
|--------|---------|
| `SoundEffect(AudioEngine*, const wchar_t*)` | Load from WAV file |
| `SoundEffect(AudioEngine*, uint8_t[], WAVEFORMATEX*, ...)` | Load from memory buffer |
| `Play()` | One-shot playback with default parameters |
| `Play(float volume, float pitch, float pan)` | One-shot playback with controls |
| `CreateInstance(SOUND_EFFECT_INSTANCE_FLAGS)` | Create controllable instance |

Sources: [Inc/Audio.h:443-521](), [Audio/SoundEffect.cpp:377-488]()

### SoundEffectInstance Class

`SoundEffectInstance` provides full playback control for individual sound instances, including looping, 3D positioning, and real-time parameter changes.

| Method | Purpose |
|--------|---------|
| `Play(bool loop)` | Start playback with optional looping |
| `Stop(bool immediate)` | Stop playback immediately or after current buffer |
| `Pause()` / `Resume()` | Pause and resume playback |
| `SetVolume(float)` | Control volume (-XAUDIO2_MAX_VOLUME_LEVEL to +XAUDIO2_MAX_VOLUME_LEVEL) |
| `SetPitch(float)` | Control pitch (-1.0 to +1.0, semitones * 12) |
| `SetPan(float)` | Control stereo panning (-1.0 to +1.0) |
| `Apply3D(AudioListener&, AudioEmitter&)` | Apply 3D spatial audio |

Sources: [Inc/Audio.h:740-784](), [Audio/SoundEffectInstance.cpp:127-220]()

## Sound Effect Instance Implementation

```mermaid
graph LR
    subgraph "Public Interface"
        SEI["SoundEffectInstance"]
        DSEI["DynamicSoundEffectInstance"] 
    end
    
    subgraph "Implementation Layer"
        SEII["SoundEffectInstance::Impl"]
        DSEII["DynamicSoundEffectInstance::Impl"]
    end
    
    subgraph "Common Base"
        SEIB["SoundEffectInstanceBase"]
    end
    
    subgraph "Audio Source"
        SE["SoundEffect"]
        WB["WaveBank"]
        PROC["Procedural Audio"]
    end
    
    SEI --> SEII
    DSEI --> DSEII
    
    SEII --> SEIB
    DSEII --> SEIB
    
    SEII --> SE
    SEII --> WB
    DSEII --> PROC
    
    SEIB --> |"voice"| XV["IXAudio2SourceVoice"]
    SEIB --> |"engine"| AE["AudioEngine"]
```

Sources: [Audio/SoundEffectInstance.cpp:22-124](), [Audio/DynamicSoundEffectInstance.cpp:22-143](), [Audio/SoundCommon.h:104-417]()

The implementation uses a common base class `SoundEffectInstanceBase` that handles XAudio2 voice management, 3D audio calculations, and parameter changes. Each instance type provides its own `Impl` class that inherits from `IVoiceNotify` for engine notifications.

## 3D Spatial Audio System

DirectXTK provides comprehensive 3D spatial audio through the `AudioListener` and `AudioEmitter` structures, which integrate with Microsoft's X3DAudio API.

```mermaid
graph TB
    subgraph "3D Audio Structures"
        AL["AudioListener"]
        AE["AudioEmitter"]
    end
    
    subgraph "X3DAudio Integration"
        X3D["X3DAUDIO_HANDLE"]
        DSP["X3DAUDIO_DSP_SETTINGS"]
        CALC["X3DAudioCalculate()"]
    end
    
    subgraph "Voice Configuration"
        MV["Master Voice"]
        RV["Reverb Voice"]
        SV["Source Voice"]
    end
    
    AL --> CALC
    AE --> CALC
    X3D --> CALC
    
    CALC --> DSP
    DSP --> SV
    DSP --> MV
    DSP --> RV
    
    SV --> |"SetOutputMatrix()"| OM["Output Matrix"]
    SV --> |"SetFrequencyRatio()"| DR["Doppler Ratio"]
```

Sources: [Inc/Audio.h:525-736](), [Audio/SoundCommon.cpp:1205-1400]()

### AudioListener Structure

The `AudioListener` represents the 3D audio listener position and orientation:

| Property | Description |
|----------|-------------|
| `Position` | 3D world position |
| `Velocity` | Movement velocity for Doppler effect |
| `OrientFront` | Forward orientation vector |
| `OrientTop` | Up orientation vector |
| `ListenerCone` | Optional directional hearing cone |

Key methods:
- `SetPosition(XMVECTOR)` / `SetPosition(XMFLOAT3&)`
- `SetVelocity(XMVECTOR)` / `SetVelocity(XMFLOAT3&)` 
- `SetOrientation(XMVECTOR forward, XMVECTOR up)`
- `Update(XMVECTOR newPos, XMVECTOR upDir, float dt)` - Auto-calculate velocity and orientation

Sources: [Inc/Audio.h:525-615]()

### AudioEmitter Structure  

The `AudioEmitter` represents a 3D sound source:

| Property | Description |
|----------|-------------|
| `Position` | 3D world position |
| `Velocity` | Movement velocity for Doppler effect |
| `OrientFront` | Forward orientation vector |
| `OrientTop` | Up orientation vector |
| `EmitterCone` | Directional sound cone |
| `ChannelRadius` | Multi-channel positioning radius |
| `CurveDistanceScaler` | Distance attenuation scaling |
| `DopplerScaler` | Doppler effect scaling |

Methods include the same positioning functions as `AudioListener`, plus:
- `EnableDefaultMultiChannel(unsigned int channels, float radius)`
- `EnableDefaultCurves()` / `EnableLinearCurves()` / `EnableInverseSquareCurves()`

Sources: [Inc/Audio.h:619-736]()

## DynamicSoundEffectInstance

For procedural or streaming audio generation, `DynamicSoundEffectInstance` allows submitting audio buffers dynamically during playback.

```mermaid
graph LR
    subgraph "Application"
        APP["User Code"]
        CB["Buffer Callback"]
    end
    
    subgraph "DynamicSoundEffectInstance"
        DSEI["DynamicSoundEffectInstance"]
        BE["Buffer Event"]
        BN["BufferNeeded Callback"]
    end
    
    subgraph "XAudio2"
        XV["IXAudio2SourceVoice"]
        BUF["Audio Buffers"]
    end
    
    APP --> |"SubmitBuffer()"| DSEI
    APP --> |"Register"| CB
    
    XV --> |"OnBufferEnd"| BE
    BE --> |"SetEvent"| BN
    BN --> |"Invoke"| CB
    CB --> |"Generate Data"| APP
    
    DSEI --> |"SubmitSourceBuffer()"| XV
    XV --> BUF
```

Sources: [Audio/DynamicSoundEffectInstance.cpp:22-232]()

### Usage Pattern

1. Create instance with sample rate, channels, and bit depth
2. Register a callback function for buffer generation
3. Call `Play()` to start playback
4. Submit initial buffers with `SubmitBuffer()`
5. Callback is invoked when more buffers are needed
6. Generate and submit new audio data in callback

| Method | Purpose |
|--------|---------|
| `DynamicSoundEffectInstance(AudioEngine*, callback, sampleRate, channels, bits)` | Constructor with audio format |
| `SubmitBuffer(const uint8_t*, size_t)` | Submit audio data buffer |
| `SubmitBuffer(const uint8_t*, uint32_t offset, size_t)` | Submit with offset |
| `GetPendingBufferCount()` | Check queued buffer count |

Sources: [Inc/Audio.h:789-814](), [Audio/DynamicSoundEffectInstance.cpp:245-381]()

## Voice Management and Performance

Sound effects integrate with the AudioEngine's voice pooling system for efficient resource management:

### Voice Allocation

```mermaid
flowchart TD
    SE["SoundEffect::Play()"] --> |"One-shot"| VP["Voice Pool"]
    SEI["SoundEffectInstance::Play()"] --> |"Instance"| VP
    
    VP --> |"Reuse Available"| RV["Reused Voice"]
    VP --> |"Create New"| NV["New Voice"]
    
    RV --> |"Reset Parameters"| PLAY["Start Playback"]
    NV --> |"Configure"| PLAY
    
    PLAY --> |"OnBufferEnd"| END["Playback Complete"]
    END --> |"One-shot"| RETURN["Return to Pool"]
    END --> |"Instance"| KEEP["Keep Allocated"]
```

Sources: [Audio/AudioEngine.cpp:862-1070](), [Audio/SoundCommon.h:134-417]()

### Memory Management

- **One-shot sounds**: Voices automatically return to pool after playback
- **Instance sounds**: Voices remain allocated until instance is destroyed
- **Voice limits**: Configurable via `AudioEngine::SetMaxVoicePool()`
- **Memory efficiency**: Wave data shared between multiple instances

### Format Support

| Format | Support Level |
|--------|---------------|
| PCM (8/16/24/32-bit) | Full support |
| IEEE Float (32-bit) | Full support |
| ADPCM | Full support |
| xWMA | Platform dependent |
| XMA2 | Xbox platforms only |

Sources: [Audio/SoundCommon.cpp:42-497]()

## Thread Safety and Performance Considerations

- Voice callbacks execute on XAudio2 worker thread
- `AudioEngine::Update()` must be called regularly for proper cleanup
- Large numbers of simultaneous one-shots may hit voice pool limits
- 3D audio calculations should be performed sparingly for performance
- Dynamic sound effects require careful buffer management to avoid underruns

Sources: [Inc/Audio.h:124-151](), [Audio/AudioEngine.cpp:710-778]()

---

