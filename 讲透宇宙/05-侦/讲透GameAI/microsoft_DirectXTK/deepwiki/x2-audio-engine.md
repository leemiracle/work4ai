<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Audio Engine · fetched 2026-11-12 -->

# Audio Engine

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



The `AudioEngine` class is the core component of DirectXTK's audio system, providing a high-level wrapper around Microsoft's XAudio2 API. It manages XAudio2 engine lifecycle, voice pooling, and audio effects like 3D positioning and reverb.

The `AudioEngine` uses a pImpl pattern with an internal `AudioEngine::Impl` class that handles all XAudio2 interactions and resource management.

## Class Architecture

The `AudioEngine` class uses a pImpl pattern to hide XAudio2 implementation details and manage complex voice pooling logic.

```mermaid
classDiagram
    class AudioEngine {
        +Update() bool
        +Reset() bool
        +Suspend() void
        +Resume() void
        +SetMasterVolume() void
        +SetReverb() void
        +AllocateVoice() void
        +DestroyVoice() void
        +GetInterface() IXAudio2*
        +GetMasterVoice() IXAudio2MasteringVoice*
        +Get3DHandle() X3DAUDIO_HANDLE&
        -unique_ptr~Impl~ pImpl
    }
    
    class AudioEngineImpl {
        +Initialize() HRESULT
        +Update() bool
        +Reset() HRESULT
        +AllocateVoice() void
        +DestroyVoice() void
        +RegisterNotify() void
        +UnregisterNotify() void
        -ComPtr~IXAudio2~ xaudio2
        -IXAudio2MasteringVoice* mMasterVoice
        -IXAudio2SubmixVoice* mReverbVoice
        -X3DAUDIO_HANDLE mX3DAudio
        -voicepool_t mVoicePool
        -oneshotlist_t mOneShots
        -notifylist_t mNotifyObjects
    }
    
    class EngineCallback {
        +OnProcessingPassStart() void
        +OnProcessingPassEnd() void
        +OnCriticalError() void
        -ScopedHandle mCriticalError
    }
    
    class VoiceCallback {
        +OnBufferEnd() void
        +OnVoiceError() void
        -ScopedHandle mBufferEnd
    }
    
    AudioEngine --> AudioEngineImpl : "pImpl"
    AudioEngineImpl --> EngineCallback : "mEngineCallback"
    AudioEngineImpl --> VoiceCallback : "mVoiceCallback"
    AudioEngineImpl --> IXAudio2 : "xaudio2"
    AudioEngineImpl --|> IVoiceNotify : implements
    EngineCallback --|> IXAudio2EngineCallback : implements
    VoiceCallback --|> IXAudio2VoiceCallback : implements
```

Sources: [Inc/Audio.h:226-346](), [Audio/AudioEngine.cpp:269-367](), [Audio/AudioEngine.cpp:28-60](), [Audio/AudioEngine.cpp:62-101]()

## Initialization

The Audio Engine must be created before any other audio components, as they all depend on it. It can be configured with various flags to enable specific features.

### Creating an AudioEngine

```cpp
// Basic initialization
std::unique_ptr<AudioEngine> audioEngine = std::make_unique<AudioEngine>();

// With flags for additional features
std::unique_ptr<AudioEngine> audioEngine = std::make_unique<AudioEngine>(
    AudioEngine_EnvironmentalReverb | AudioEngine_ReverbUseFilters
);
```

### Configuration Flags

The `AUDIO_ENGINE_FLAGS` enum defines various configuration options for the Audio Engine:

| Flag | Description |
|------|-------------|
| `AudioEngine_Default` | Default behavior with no special options |
| `AudioEngine_EnvironmentalReverb` | Enables environmental reverb for 3D positional audio |
| `AudioEngine_ReverbUseFilters` | Enables filter usage with reverb for better quality |
| `AudioEngine_UseMasteringLimiter` | Applies a mastering volume limiter to the output |
| `AudioEngine_DisableLFERedirect` | Disables automatic redirection of mono sounds to LFE |
| `AudioEngine_DisableDopplerEffect` | Disables Doppler shift for 3D audio |
| `AudioEngine_ZeroCenter3D` | Uses the center channel exclusively for 3D audio center |
| `AudioEngine_Debug` | Enables debug info and validation |
| `AudioEngine_ThrowOnNoAudioHW` | Throws an exception if no audio hardware is found |
| `AudioEngine_DisableVoiceReuse` | Disables voice pooling (less efficient) |

These flags are passed to the constructor and control the initialization behavior in `AudioEngine::Impl::Initialize()`.

Sources: [Inc/Audio.h:154-168](), [Audio/AudioEngine.cpp:371-426]()

## XAudio2 Integration

The `AudioEngine::Impl` class manages the XAudio2 engine lifecycle and resources. It creates and manages the core XAudio2 objects needed for audio playback.

```mermaid
flowchart TD
    AudioEngineImpl["AudioEngine::Impl"] --> XAudio2Create["XAudio2Create()"]
    XAudio2Create --> xaudio2["ComPtr<IXAudio2> xaudio2"]
    
    xaudio2 --> CreateMasteringVoice["CreateMasteringVoice()"]
    CreateMasteringVoice --> mMasterVoice["IXAudio2MasteringVoice* mMasterVoice"]
    
    xaudio2 --> CreateSubmixVoice["CreateSubmixVoice()"]
    CreateSubmixVoice --> mReverbVoice["IXAudio2SubmixVoice* mReverbVoice"]
    
    xaudio2 --> RegisterForCallbacks["RegisterForCallbacks()"]
    RegisterForCallbacks --> mEngineCallback["EngineCallback mEngineCallback"]
    
    mMasterVoice --> X3DAudioInitialize["X3DAudioInitialize()"]
    X3DAudioInitialize --> mX3DAudio["X3DAUDIO_HANDLE mX3DAudio"]
```

The initialization sequence in `AudioEngine::Impl::Initialize()` follows this pattern:
1. Create XAudio2 engine via `XAudio2Create()`
2. Register engine callback for critical error handling
3. Create mastering voice for final audio output
4. Optionally create submix voice for reverb effects
5. Initialize X3DAudio for 3D positioning

Sources: [Audio/AudioEngine.cpp:417-626]()

## Voice Pooling System

The `AudioEngine::Impl` manages XAudio2 source voices through a sophisticated pooling system to minimize voice allocation overhead. Voice creation in XAudio2 is expensive, so reusing voices dramatically improves performance.

### Voice Pool Data Structures

The implementation uses several containers to manage voice state:

```mermaid
classDiagram
    class AudioEngineImpl {
        -voicepool_t mVoicePool
        -oneshotlist_t mOneShots
        -notifylist_t mNotifyObjects
        -size_t mVoiceInstances
        -size_t maxVoiceOneshots
        -size_t maxVoiceInstances
    }
    
    class voicepool_t {
        unordered_multimap~unsigned int, IXAudio2SourceVoice*~
        "Key: makeVoiceKey(wfx)"
        "Value: Available voice"
    }
    
    class oneshotlist_t {
        list~pair~unsigned int, IXAudio2SourceVoice*~~
        "Key: voiceKey for reuse"
        "Value: Playing voice"
    }
    
    class notifylist_t {
        set~IVoiceNotify*~
        "Registered notification objects"
    }
    
    AudioEngineImpl --> voicepool_t : "Available voices"
    AudioEngineImpl --> oneshotlist_t : "Playing one-shots"
    AudioEngineImpl --> notifylist_t : "SoundEffect objects"
```

### Voice Allocation Flow

The `AllocateVoice()` method implements a complex allocation strategy:

```mermaid
flowchart TD
    AllocateVoice["AllocateVoice()"] --> IsOneShot{"oneshot?"}
    
    IsOneShot -->|yes| VoiceReuseEnabled{"Voice reuse enabled?"}
    VoiceReuseEnabled -->|yes| MakeVoiceKey["makeVoiceKey(wfx)"]
    MakeVoiceKey --> SearchPool["Search mVoicePool"]
    
    SearchPool --> FoundVoice{"Found matching voice?"}
    FoundVoice -->|yes| ReuseVoice["Reuse voice from pool"]
    FoundVoice -->|no| CheckLimits["Check maxVoiceOneshots"]
    
    VoiceReuseEnabled -->|no| CheckLimits
    IsOneShot -->|no| CheckInstanceLimits["Check maxVoiceInstances"]
    
    CheckLimits --> CreateNew["CreateSourceVoice()"]
    CheckInstanceLimits --> CreateNew
    CreateNew --> AddToOneShots["Add to mOneShots"]
    CreateNew --> IncrementInstances["Increment mVoiceInstances"]
    
    ReuseVoice --> SetSourceSampleRate["SetSourceSampleRate()"]
    AddToOneShots --> Return["Return voice"]
    IncrementInstances --> Return
    SetSourceSampleRate --> Return
```

The `makeVoiceKey()` function creates a hash key from wave format properties to enable voice reuse for compatible formats.

Sources: [Audio/AudioEngine.cpp:861-1070](), [Audio/AudioEngine.cpp:141-250]()

## Audio Effects

The Audio Engine supports several audio effects that enhance sound playback:

### 3D Positional Audio

The engine integrates with X3DAudio to provide 3D positional audio, including:

- Position and velocity-based audio
- Distance attenuation
- Doppler effect
- Directional cones

3D audio is configured during engine initialization and applied to individual sound instances.

### Environmental Reverb

When enabled with `AudioEngine_EnvironmentalReverb`, the engine creates a submix voice with reverb effects using the `XAudio2CreateReverb()` function. The `gReverbPresets` array provides predefined I3DL2 reverb parameters:

| Preset | Description |
|--------|-------------|
| `Reverb_Default` | `XAUDIO2FX_I3DL2_PRESET_DEFAULT` |
| `Reverb_Generic` | `XAUDIO2FX_I3DL2_PRESET_GENERIC` |
| `Reverb_Forest` | `XAUDIO2FX_I3DL2_PRESET_FOREST` |
| `Reverb_ConcertHall` | `XAUDIO2FX_I3DL2_PRESET_CONCERTHALL` |
| `Reverb_Cave` | `XAUDIO2FX_I3DL2_PRESET_CAVE` |
| `Reverb_Bathroom` | `XAUDIO2FX_I3DL2_PRESET_BATHROOM` |

The reverb system works by:
1. Creating `mReverbVoice` submix voice during initialization
2. Using `ReverbConvertI3DL2ToNative()` to convert presets to XAudio2 format
3. Applying reverb via `SetReverb()` method which calls `SetEffectParameters()`

Sources: [Audio/AudioEngine.cpp:104-137](), [Audio/AudioEngine.cpp:535-582](), [Audio/AudioEngine.cpp:780-802]()

### Mastering Limiter

When enabled with `AudioEngine_UseMasteringLimiter`, the engine applies a volume limiter to the mastering voice to prevent clipping and provide more consistent volume levels.

Sources: [Audio/AudioEngine.cpp:535-582](), [Audio/AudioEngine.cpp:780-822](), [Inc/Audio.h:181-214]()

## Error Handling

The Audio Engine includes robust error handling to manage audio device failures and other critical errors:

### Critical Errors

When a critical error occurs in the XAudio2 engine:

1. The engine callback triggers `OnCriticalError`
2. The engine enters "silent mode" 
3. All active voices are stopped and destroyed
4. Notification is sent to all registered objects

### Silent Mode

In silent mode, the engine continues to function but doesn't produce sound. This prevents application crashes when audio devices are disconnected or fail.

You can check if the engine is in silent mode using `IsAudioDevicePresent()` and `IsCriticalError()`.

### Reset

The `Reset()` method attempts to recover from critical errors by:

1. Recreating the XAudio2 engine
2. Reinitializing the mastering voice and effects
3. Notifying registered objects that they can resume audio operations

Sources: [Audio/AudioEngine.cpp:628-660](), [Audio/AudioEngine.cpp:383-626]()

## Engine Lifecycle Management

### Update Loop Implementation

The `AudioEngine::Impl::Update()` method uses Windows event handling to efficiently process voice state changes:

```mermaid
flowchart TD
    Update["Update()"] --> CheckXAudio2{"xaudio2 valid?"}
    CheckXAudio2 -->|no| ReturnFalse["return false"]
    
    CheckXAudio2 -->|yes| WaitForEvents["WaitForMultipleObjectsEx()"]
    WaitForEvents --> CheckEvent{"Event type?"}
    
    CheckEvent -->|"WAIT_OBJECT_0"| CriticalError["OnCriticalError"]
    CriticalError --> SetSilentMode["SetSilentMode()"]
    SetSilentMode --> ReturnFalse
    
    CheckEvent -->|"WAIT_OBJECT_0 + 1"| BufferEnd["OnBufferEnd"]
    BufferEnd --> ScanOneShots["Scan mOneShots list"]
    ScanOneShots --> CheckBuffersQueued["GetState() - BuffersQueued?"]
    CheckBuffersQueued -->|"0"| MoveToPool["Move voice to mVoicePool"]
    CheckBuffersQueued -->|">0"| ContinueLoop["Continue loop"]
    
    CheckEvent -->|"WAIT_TIMEOUT"| NotifyUpdates["Notify mNotifyUpdates"]
    MoveToPool --> NotifyUpdates
    ContinueLoop --> NotifyUpdates
    NotifyUpdates --> ReturnTrue["return true"]
```

The update mechanism uses two event handles:
- `mEngineCallback.mCriticalError` for XAudio2 critical errors
- `mVoiceCallback.mBufferEnd` for voice buffer completion

### Error Recovery

The `SetSilentMode()` method handles critical errors by:
1. Notifying all registered objects via `OnCriticalError()`
2. Destroying all voices in `mOneShots` and `mVoicePool`
3. Resetting voice counters and releasing XAudio2 resources

Sources: [Audio/AudioEngine.cpp:710-778](), [Audio/AudioEngine.cpp:628-660]()

## Notification System

The `AudioEngine::Impl` maintains two notification sets for communicating with audio objects through the `IVoiceNotify` interface:

```mermaid
classDiagram
    class IVoiceNotify {
        <<interface>>
        +OnBufferEnd() void
        +OnCriticalError() void
        +OnReset() void
        +OnUpdate() void
        +OnDestroyEngine() void
        +OnTrim() void
        +GatherStatistics() void
        +OnDestroyParent() void
    }
    
    class AudioEngineImpl {
        -notifylist_t mNotifyObjects
        -notifylist_t mNotifyUpdates
        +RegisterNotify() void
        +UnregisterNotify() void
    }
    
    class SoundEffectImpl {
        +RegisterNotify() void
    }
    
    class SoundEffectInstanceImpl {
        +RegisterNotify() void
    }
    
    AudioEngineImpl --> IVoiceNotify : "notifies"
    SoundEffectImpl --|> IVoiceNotify : implements
    SoundEffectInstanceImpl --|> IVoiceNotify : implements
    SoundEffectImpl --> AudioEngineImpl : "registers with"
    SoundEffectInstanceImpl --> AudioEngineImpl : "registers with"
```

### Registration and Notification Flow

The `RegisterNotify()` method manages two separate notification lists:
- `mNotifyObjects`: All registered objects for lifecycle events
- `mNotifyUpdates`: Objects requiring per-frame update notifications

Key notification events triggered by the engine:
- `OnBufferEnd`: Called when a voice buffer finishes playing (used by `SoundEffect` for one-shot counting)
- `OnCriticalError`: Broadcast during `SetSilentMode()` 
- `OnReset`: Called when `Reset()` completes successfully
- `OnUpdate`: Called during `Update()` for registered objects
- `OnDestroyEngine`: Called during `Shutdown()`

Sources: [Inc/Audio.h:113-151](), [Audio/AudioEngine.cpp:1103-1196]()

## Advanced Features

### Statistics Gathering

The Audio Engine can gather statistics about current audio usage:

```cpp
AudioStatistics stats = audioEngine->GetStatistics();
// Access information like:
// - stats.playingOneShots
// - stats.allocatedVoices
// - stats.audioBytes
```

### Voice Limits

You can control the maximum number of voices the engine will allocate:

```cpp
// Set maximum of 64 one-shot voices and 16 instance voices
audioEngine->SetMaxVoicePool(64, 16);
```

### Device Enumeration

The Audio Engine provides a static method to enumerate available audio devices:

```cpp
std::vector<AudioEngine::RendererDetail> devices = AudioEngine::GetRendererDetails();
for (const auto& device : devices)
{
    // device.deviceId - Unique identifier for the device
    // device.description - Human-readable device name
}
```

Sources: [Audio/AudioEngine.cpp:825-841](), [Inc/Audio.h:268-328]()

## Performance Considerations

For optimal audio performance:

1. **Voice Reuse**: Enable voice reuse (on by default) to minimize voice allocation overhead
2. **Timely Updates**: Call `Update()` regularly to keep the voice pool clean
3. **Voice Pool Management**: Call `TrimVoicePool()` during loading screens to release unused resources
4. **Buffer Management**: Keep audio buffers reasonably sized, especially for streaming

Sources: [Audio/AudioEngine.cpp:842-860](), [Inc/Audio.h:290-298]()

---

