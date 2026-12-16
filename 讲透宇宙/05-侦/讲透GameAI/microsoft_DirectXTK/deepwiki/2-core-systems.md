<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · page 2 Core Systems · fetched 2026-11-12 -->

# Core Systems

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
- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/DDSTextureLoader.cpp
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/LoaderHelpers.h
- Src/Mouse.cpp
- Src/PlatformHelpers.h
- Src/ScreenGrab.cpp
- Src/WICTextureLoader.cpp
- Src/pch.h

</details>



This document provides an overview of DirectXTK's three fundamental subsystems that form the foundation for most graphics and interactive applications: **Input System**, **Texture Loading System**, and **Audio System**. These systems operate independently but are designed to work together seamlessly within DirectX 11 applications.

For detailed information about graphics rendering and effects, see [Graphics and Rendering](#3). For utility libraries and mathematical functions, see [Tools and Utilities](#4).

## Architecture Overview

DirectXTK's core systems are designed as modular, self-contained components that can be used independently or in combination. Each system provides both low-level access to platform APIs and high-level convenience classes for common scenarios.

### Core Systems Architecture

```mermaid
graph TB
    subgraph "DirectXTK Core Systems"
        subgraph "Input System"
            GP["GamePad Class<br/>GamePad.cpp"]
            KB["Keyboard Class<br/>Keyboard.cpp"] 
            MS["Mouse Class<br/>Mouse.cpp"]
        end
        
        subgraph "Texture Loading System"
            WIC["WICTextureLoader<br/>WICTextureLoader.cpp"]
            DDS["DDSTextureLoader<br/>DDSTextureLoader.cpp"]
            SG["ScreenGrab<br/>ScreenGrab.cpp"]
        end
        
        subgraph "Audio System"
            AE["AudioEngine<br/>AudioEngine.cpp"]
            SE["SoundEffect<br/>SoundEffect.cpp"]
            WB["WaveBank<br/>WaveBank.cpp"]
            SC["SoundCommon<br/>SoundCommon.cpp"]
        end
    end
    
    subgraph "Platform APIs"
        GI["GameInput API"]
        WGI["Windows.Gaming.Input"]
        XI["XInput"]
        WIC_API["WIC (Windows Imaging)"]
        D3D["Direct3D 11"]
        XA["XAudio2"]
    end
    
    GP --> GI
    GP --> WGI
    GP --> XI
    KB --> GI
    MS --> GI
    
    WIC --> WIC_API
    DDS --> D3D
    SG --> WIC_API
    SG --> D3D
    
    AE --> XA
    SE --> XA
    WB --> XA
```

Sources: [Src/GamePad.cpp:1-50](), [Src/Mouse.cpp:1-50](), [Src/Keyboard.cpp:1-50](), [Src/WICTextureLoader.cpp:1-50](), [Src/DDSTextureLoader.cpp:1-50](), [Src/ScreenGrab.cpp:1-50](), [Audio/AudioEngine.cpp:1-50]()

## Input System

The Input System provides unified access to game controllers, keyboards, and mice across different Windows platforms. It abstracts platform-specific input APIs behind consistent interfaces while supporting advanced features like dead zones, button state tracking, and multiple input devices.

### Input System Implementation Details

```mermaid
graph TB
    subgraph "Input Classes"
        GamePad_Class["GamePad<br/>Singleton Pattern"]
        Keyboard_Class["Keyboard<br/>Singleton Pattern"] 
        Mouse_Class["Mouse<br/>Singleton Pattern"]
    end
    
    subgraph "Platform Implementations"
        GameInput_Impl["GameInput Implementation<br/>USING_GAMEINPUT"]
        WGI_Impl["Windows.Gaming.Input<br/>USING_WINDOWS_GAMING_INPUT"]
        XInput_Impl["XInput Implementation<br/>USING_XINPUT"]
        CoreWindow_Impl["CoreWindow Implementation<br/>USING_COREWINDOW"]
    end
    
    subgraph "State Management"
        GS["GamePad::State"]
        KS["Keyboard::State"]
        MS["Mouse::State"]
        BST["ButtonStateTracker"]
    end
    
    GamePad_Class --> GameInput_Impl
    GamePad_Class --> WGI_Impl  
    GamePad_Class --> XInput_Impl
    
    Keyboard_Class --> GameInput_Impl
    Keyboard_Class --> CoreWindow_Impl
    
    Mouse_Class --> GameInput_Impl
    Mouse_Class --> CoreWindow_Impl
    
    GamePad_Class --> GS
    Keyboard_Class --> KS
    Mouse_Class --> MS
    
    GS --> BST
```

### Key Features

- **Multi-platform Support**: Automatically selects the best available input API based on the target platform
- **Singleton Access**: Each input class uses the singleton pattern via `Get()` methods
- **State Tracking**: `ButtonStateTracker` class provides pressed/released/held state detection
- **Dead Zone Handling**: Configurable dead zone modes for analog controls

**Primary Classes:**
- `GamePad` - Xbox controller and compatible gamepad support with up to 8 simultaneous controllers
- `Keyboard` - Full keyboard input with virtual key code mapping  
- `Mouse` - Mouse input with absolute and relative positioning modes

Sources: [Inc/GamePad.h:84-355](), [Inc/Keyboard.h:64-234](), [Inc/Mouse.h:64-181](), [Src/GamePad.cpp:95-420](), [Src/Keyboard.cpp:65-178](), [Src/Mouse.cpp:58-371]()

## Texture Loading System

The Texture Loading System handles loading and saving of texture data from various image formats. It provides both simple one-function loading and advanced loading with custom parameters, while maintaining compatibility with different texture formats and platform-specific optimizations.

### Core Loading Functions

| Function | File | Purpose |
|----------|------|---------|
| `CreateWICTextureFromFile` | WICTextureLoader.cpp | Load common image formats (PNG, JPEG, etc.) |
| `CreateWICTextureFromMemory` | WICTextureLoader.cpp | Load from memory buffer |
| `CreateDDSTextureFromFile` | DDSTextureLoader.cpp | Load DDS format textures |
| `CreateDDSTextureFromMemory` | DDSTextureLoader.cpp | Load DDS from memory |
| `SaveWICTextureToFile` | ScreenGrab.cpp | Save textures to image files |
| `SaveDDSTextureToFile` | ScreenGrab.cpp | Save textures to DDS format |

### Format Support and Conversion Pipeline

```mermaid
graph LR
    subgraph "Input Formats"
        WIC_Formats["WIC Formats<br/>PNG, JPEG, BMP, TIFF"]
        DDS_Format["DDS Format<br/>Compressed & Uncompressed"]
        Memory_Buffer["Memory Buffers<br/>Raw Image Data"]
    end
    
    subgraph "Conversion Pipeline"
        WIC_Factory["IWICImagingFactory<br/>GetWIC()"]
        Format_Converter["WICFormatConverter<br/>g_WICConvert table"]
        DDS_Parser["DDS Header Parser<br/>DXGI format mapping"]
    end
    
    subgraph "D3D11 Resources"
        Texture2D["ID3D11Texture2D"]
        Texture1D["ID3D11Texture1D"] 
        Texture3D["ID3D11Texture3D"]
        SRV["ID3D11ShaderResourceView"]
    end
    
    WIC_Formats --> WIC_Factory
    Memory_Buffer --> WIC_Factory
    WIC_Factory --> Format_Converter
    
    DDS_Format --> DDS_Parser
    
    Format_Converter --> Texture2D
    DDS_Parser --> Texture2D
    DDS_Parser --> Texture1D
    DDS_Parser --> Texture3D
    
    Texture2D --> SRV
    Texture1D --> SRV
    Texture3D --> SRV
```

### Advanced Features

- **Automatic Format Conversion**: Converts between pixel formats using optimized conversion tables
- **Mipmap Generation**: Automatic mipmap generation for supported formats
- **sRGB Detection**: Automatic sRGB colorspace detection from image metadata
- **Platform Optimization**: Xbox-specific optimizations and format support

Sources: [Src/WICTextureLoader.cpp:182-915](), [Src/DDSTextureLoader.cpp:134-372](), [Src/ScreenGrab.cpp:172-682](), [Src/LoaderHelpers.h:24-510]()

## Audio System

The Audio System provides comprehensive audio playback capabilities built on XAudio2. It supports both simple fire-and-forget sound effects and complex audio scenarios with 3D positioning, streaming, and environmental effects.

### Audio System Class Hierarchy

```mermaid
graph TB
    subgraph "Core Audio Classes"
        AudioEngine_Class["AudioEngine<br/>XAudio2 Management"]
        SoundEffect_Class["SoundEffect<br/>In-Memory Audio"]
        WaveBank_Class["WaveBank<br/>Streaming Audio"]
    end
    
    subgraph "Instance Classes"
        SEI["SoundEffectInstance<br/>Playback Control"]
        DSEI["DynamicSoundEffectInstance<br/>Procedural Audio"]
        SSI["SoundStreamInstance<br/>Streaming Playback"]
    end
    
    subgraph "Support Classes"
        IVoiceNotify_Interface["IVoiceNotify<br/>Voice Callbacks"]
        SoundCommon_Utils["SoundCommon<br/>Format Validation"]
        WaveBankReader_Class["WaveBankReader<br/>XWB File Parser"]
    end
    
    subgraph "XAudio2 Objects"
        XAudio2_Engine["IXAudio2"]
        MasteringVoice["IXAudio2MasteringVoice"]
        SourceVoice["IXAudio2SourceVoice"]
        SubmixVoice["IXAudio2SubmixVoice"]
    end
    
    AudioEngine_Class --> XAudio2_Engine
    AudioEngine_Class --> MasteringVoice
    AudioEngine_Class --> SubmixVoice
    
    SoundEffect_Class --> SEI
    WaveBank_Class --> SSI
    AudioEngine_Class --> DSEI
    
    SEI --> SourceVoice
    DSEI --> SourceVoice
    SSI --> SourceVoice
    
    SEI --> IVoiceNotify_Interface
    DSEI --> IVoiceNotify_Interface
    SSI --> IVoiceNotify_Interface
    
    SoundEffect_Class --> SoundCommon_Utils
    WaveBank_Class --> WaveBankReader_Class
```

### Key Components

**AudioEngine** ([Audio/AudioEngine.cpp:269-367]())
- Manages XAudio2 initialization and device enumeration
- Provides voice pooling and memory management
- Supports environmental reverb and 3D audio processing
- Handles device changes and audio format conversion

**SoundEffect** ([Audio/SoundEffect.cpp:34-49]())
- Loads WAV files into memory for low-latency playback
- Supports looping, format conversion, and multiple simultaneous instances
- Integrates with voice pooling for efficient resource usage

**WaveBank** ([Audio/WaveBank.cpp:27-39]())
- Manages collections of audio files in XWB format
- Supports both in-memory and streaming playback modes
- Provides indexed access to individual sounds within the bank

### Audio Format Support

| Format | File Extension | Usage |
|--------|---------------|--------|
| PCM | .wav | Uncompressed audio, lowest latency |
| ADPCM | .wav | Compressed audio, good compression ratio |
| XMA2 | .wav | Xbox-specific compression (Xbox platforms only) |
| xWMA | .wav | Windows Media Audio compression |

Sources: [Audio/AudioEngine.cpp:269-708](), [Audio/SoundEffect.cpp:34-120](), [Audio/WaveBank.cpp:27-80](), [Audio/SoundCommon.cpp:42-280](), [Audio/WaveBankReader.cpp:29-101](), [Inc/Audio.h:89-412]()

## Integration Patterns

### Common Usage Patterns

1. **Singleton Access**: All core systems use singleton patterns accessible via static `Get()` methods
2. **RAII Resource Management**: Automatic cleanup of DirectX resources using smart pointers
3. **Event-Driven Updates**: Input systems provide polling-based state access with optional event callbacks
4. **Factory Pattern**: Texture loading functions act as factories for D3D11 resources

### Error Handling

All core systems use consistent error handling patterns:
- `HRESULT` return values for Win32 API compatibility
- C++ exceptions for critical initialization failures  
- Debug tracing via `DebugTrace()` for development builds
- Graceful degradation when hardware features are unavailable

Sources: [Src/PlatformHelpers.h:59-82](), [Inc/GamePad.h:347-348](), [Inc/Audio.h:226-242]()

---

