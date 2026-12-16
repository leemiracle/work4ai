# Page: DirectXTK Overview

# DirectXTK Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nuget/directxtk_desktop_2019.nuspec
- .nuget/directxtk_desktop_win10.nuspec
- .nuget/directxtk_uwp.nuspec
- CHANGELOG.md
- README.md

</details>



## Purpose and Scope

DirectX Tool Kit (DirectXTK) is a collection of helper classes for writing Direct3D 11.x code in C++. The library provides high-level abstractions for common graphics, audio, and input tasks, eliminating the need for boilerplate DirectX code and allowing developers to focus on application-specific functionality. DirectXTK is designed to work without requiring content from the legacy DirectX SDK and supports multiple Windows platforms.

For information about installation and setup, see [Installation and Setup](#1.1).

Sources: [README.md:11](), [.nuget/directxtk_uwp.nuspec:9](), [README.md:15]()

## Architecture Overview

## DirectXTK System Architecture

DirectXTK is organized into core functional systems with supporting build and distribution infrastructure. The systems are designed for independent use while providing seamless integration when used together.

```mermaid
graph TB
    subgraph "Distribution & Build"
        BS["CMake Build System"]
        NG["NuGet Packages<br/>directxtk_desktop_2019<br/>directxtk_desktop_win10<br/>directxtk_uwp"]
        CI["CI/CD Workflows"]
    end
    
    subgraph "Core DirectXTK Library"
        subgraph "Graphics & Rendering"
            TL["Texture Loading<br/>DDSTextureLoader<br/>WICTextureLoader<br/>XboxDDSTextureLoader"]
            EF["Effects System<br/>BasicEffect, PBREffect<br/>EffectFactory, DGSLEffectFactory"]
            RN["2D/3D Rendering<br/>SpriteBatch, SpriteFont<br/>GeometricPrimitive, Model"]
            ML["Model Loading<br/>CMO, SDKMESH, VBO"]
            PP["Post-Processing<br/>BasicPostProcess<br/>ToneMapPostProcess"]
        end
        
        subgraph "Input & Audio"
            IN["Input System<br/>GamePad, Keyboard, Mouse"]
            AU["Audio System<br/>AudioEngine, SoundEffect<br/>WaveBank, XWBTool"]
        end
        
        subgraph "Utilities"
            SM["SimpleMath<br/>Vector, Matrix, Quaternion"]
            CS["CommonStates<br/>Blend, Depth, Raster"]
            DH["DirectXHelpers<br/>BufferHelpers<br/>GraphicsMemory"]
        end
    end
    
    subgraph "Platform Targets"
        WIN["Windows Desktop<br/>Win32, x64, ARM64"]
        UWP["Universal Windows Platform<br/>Win32, x64, ARM64"]
        XBX["Xbox (Microsoft GDK)<br/>x64, ARM64"]
    end
    
    BS --> NG
    NG --> WIN
    NG --> UWP  
    NG --> XBX
    
    TL --> RN
    EF --> RN
    ML --> RN
    SM --> RN
    SM --> EF
```

Sources: [README.md:19-43](), [.nuget/directxtk_desktop_2019.nuspec:12-32](), [.nuget/directxtk_uwp.nuspec:12-32](), [.nuget/directxtk_desktop_win10.nuspec:12-32]()

## Graphics System

The graphics system is the largest component of DirectXTK, providing abstractions for texture loading, sprite rendering, 3D primitives, effects, models, and post-processing.

```mermaid
classDiagram
    class SpriteBatch {
        +Begin()
        +Draw()
        +End()
    }
    
    class SpriteFont {
        +DrawString()
        +MeasureString()
    }
    
    class GeometricPrimitive {
        +CreateBox()
        +CreateSphere()
        +CreateTetrahedron()
        +Draw()
    }
    
    class PrimitiveBatch {
        +Begin()
        +DrawLine()
        +DrawTriangle()
        +End()
    }
    
    class Model {
        +Draw()
        +CreateFromCMO()
        +CreateFromSDKMESH()
        +CreateFromVBO()
    }
    
    class IEffect {
        <<interface>>
        +Apply()
        +GetVertexShaderBytecode()
    }
    
    class EffectFactory {
        +CreateEffect()
    }
    
    SpriteBatch -- SpriteFont: used by
    GeometricPrimitive -- IEffect: uses
    Model -- IEffect: uses
    Model -- EffectFactory: uses
    PrimitiveBatch -- IEffect: can use
```

### Texture Loading

DirectXTK provides two main texture loaders:
- **DDSTextureLoader**: For DirectX's native DDS format with support for compressed textures
- **WICTextureLoader**: Windows Imaging Component-based loader for common formats like PNG, JPEG, etc.

Sources: [README.md:26-27](), [README.md:42]()

### Sprite and Primitive Rendering

For 2D rendering, DirectXTK offers:
- **SpriteBatch**: Efficiently renders multiple 2D sprites in a single batch
- **SpriteFont**: Renders text using bitmap fonts created with MakeSpriteFont tool

For 3D geometry, it provides:
- **GeometricPrimitive**: Creates and renders basic 3D shapes (cubes, spheres, etc.)
- **PrimitiveBatch**: Low-level primitive rendering for custom geometry

Sources: [README.md:29-30](), [README.md:38-40]()

### Effects System

The effects system provides a high-level abstraction over HLSL shaders with built-in effects for common rendering scenarios and factories for effect management.

#### Built-in Effect Classes

```mermaid
classDiagram
    class IEffect {
        <<interface>>
        +Apply()
        +GetVertexShaderBytecode()
    }
    
    class BasicEffect {
        +SetWorld() SetView() SetProjection()
        +SetDiffuseColor() SetEmissiveColor()
        +EnableDefaultLighting()
        +SetTexture() SetTextureEnabled()
    }
    
    class AlphaTestEffect {
        +SetWorld() SetView() SetProjection()
        +SetDiffuseColor() SetAlphaFunction()
        +SetTexture()
    }
    
    class DualTextureEffect {
        +SetWorld() SetView() SetProjection()
        +SetTexture() SetTexture2()
        +SetDiffuseColor()
    }
    
    class EnvironmentMapEffect {
        +SetWorld() SetView() SetProjection()
        +SetEnvironmentMap() SetTexture()
        +SetEnvironmentMapAmount()
    }
    
    class SkinnedEffect {
        +SetWorld() SetView() SetProjection()
        +SetBoneTransforms()
        +EnableDefaultLighting()
    }
    
    class NormalMapEffect {
        +SetWorld() SetView() SetProjection()
        +SetTexture() SetNormalTexture()
        +EnableDefaultLighting()
    }
    
    class PBREffect {
        +SetWorld() SetView() SetProjection()
        +SetAlbedoTexture() SetNormalTexture()
        +SetRoughnessMetallicTexture()
        +SetConstantAlbedo() SetConstantMetallic()
    }
    
    class DGSLEffect {
        +SetWorld() SetView() SetProjection()
        +SetTexture() SetTexture2()
        +SetUVTransform() SetMaterial()
    }
    
    IEffect <|-- BasicEffect
    IEffect <|-- AlphaTestEffect
    IEffect <|-- DualTextureEffect
    IEffect <|-- EnvironmentMapEffect
    IEffect <|-- SkinnedEffect
    IEffect <|-- NormalMapEffect
    IEffect <|-- PBREffect
    IEffect <|-- DGSLEffect
```

#### Effect Factory System

```mermaid
graph TD
    EffectFactory["EffectFactory<br/>Standard Effects"]
    DGSLEffectFactory["DGSLEffectFactory<br/>Visual Studio Shaders"]
    PBREffectFactory["PBREffectFactory<br/>Physically Based Rendering"]
    
    Model["Model Class"] --> EffectFactory
    Model --> DGSLEffectFactory
    Model --> PBREffectFactory
    
    EffectFactory --> BasicEffect["BasicEffect"]
    EffectFactory --> SkinnedEffect["SkinnedEffect"]
    EffectFactory --> NormalMapEffect["NormalMapEffect"]
    EffectFactory --> EnvironmentMapEffect["EnvironmentMapEffect"]
    
    DGSLEffectFactory --> DGSLEffect["DGSLEffect"]
    DGSLEffectFactory --> SkinnedDGSLEffect["SkinnedDGSLEffect"]
    
    PBREffectFactory --> PBREffect["PBREffect"]
    PBREffectFactory --> SkinnedPBREffect["SkinnedPBREffect"]
```

The effect factories automatically select appropriate effects based on model material properties and support features like automatic texture loading and shared resource pooling.

Sources: [README.md:28](), [CHANGELOG.md:156-162](), [CHANGELOG.md:293-294](), [CHANGELOG.md:346-348]()

### Model Loading and Rendering

The **Model** class provides functionality for loading and rendering 3D models from different formats:
- CMO (Compiled Mesh Object)
- SDKMESH (legacy DirectX SDK format)
- VBO (Vertex Buffer Object)

The **ModelMeshPart** class represents a subset of a model with specific material properties, and **ModelBone** supports transformation hierarchies for animation.

Sources: [README.md:33](), [README.md:93-104](), [README.md:168-172]()

### Post-Processing

The post-processing system enables screen-space effects to be applied after the scene is rendered:
- **BasicPostProcess**: Simple effects like monochrome and sepia
- **DualPostProcess**: Effects requiring two source textures
- **ToneMapPostProcess**: HDR tone mapping

Sources: [README.md:37](), [DirectXTK_Desktop_2019.vcxproj:73](), [DirectXTK_Desktop_2019.vcxproj:81]()

## Input System

DirectXTK provides unified input handling across different devices and platforms:

```mermaid
graph TD
    subgraph "Input System"
        GP["GamePad<br>- Xbox controller<br>- Other game controllers"]
        KB["Keyboard<br>- Key state tracking<br>- Text input"]
        MS["Mouse<br>- Button tracking<br>- Position tracking<br>- Relative movement"]
    end
    
    GP --> BST["ButtonStateTracker<br>(helper class)"]
    KB --> KST["KeyboardStateTracker<br>(helper class)"]
    MS --> MST["MouseStateTracker<br>(helper class)"]
```

The input classes provide platform-specific implementations:
- Windows.Gaming.Input
- XInput
- GameInput
- Raw input devices

Sources: [README.md:29](), [README.md:32-34](), [README.md:91-92](), [README.md:114-116]()

## Audio System

DirectX Tool Kit for Audio provides a high-level audio API using XAudio2 with support for 3D audio, streaming, and voice management.

### Audio System Architecture

```mermaid
graph TD
    subgraph "Audio Engine Core"
        AudioEngine["AudioEngine<br/>XAudio2 Management<br/>Voice Pooling"]
        AudioEmitter["AudioEmitter<br/>3D Position<br/>Velocity, Orientation"]
        AudioListener["AudioListener<br/>3D Position<br/>Velocity, Orientation"]
    end
    
    subgraph "Sound Resources"
        SoundEffect["SoundEffect<br/>In-memory Audio<br/>WAV Format"]
        WaveBank["WaveBank<br/>Streaming Audio<br/>XWB Format"]
        DynamicSoundEffectInstance["DynamicSoundEffectInstance<br/>Real-time Audio<br/>Buffer Submission"]
    end
    
    subgraph "Playback Instances"
        SoundEffectInstance["SoundEffectInstance<br/>Play, Stop, Pause<br/>Volume, Pitch, Pan"]
        SoundStreamInstance["SoundStreamInstance<br/>Async I/O Playback<br/>Streaming WaveBank"]
    end
    
    subgraph "3D Audio Support"
        X3DAudio["X3DAudio<br/>Doppler Effect<br/>LFE Redirect"]
    end
    
    subgraph "Tools"
        XWBTool["XWBTool<br/>Wave Bank Creation<br/>Advanced Format Support"]
    end
    
    AudioEngine --> SoundEffect
    AudioEngine --> WaveBank
    AudioEngine --> DynamicSoundEffectInstance
    
    SoundEffect --> SoundEffectInstance
    WaveBank --> SoundEffectInstance
    WaveBank --> SoundStreamInstance
    
    SoundEffectInstance --> AudioEmitter
    SoundEffectInstance --> AudioListener
    SoundEffectInstance --> X3DAudio
    
    XWBTool --> WaveBank
```

### Audio Engine Configuration

The `AudioEngine` supports multiple initialization flags for different audio scenarios:

| Flag | Purpose |
|------|---------|
| `AudioEngine_Default` | Standard configuration |
| `AudioEngine_EnvironmentalReverb` | Enable environmental audio effects |
| `AudioEngine_ReverbUseFilters` | Use filters for reverb processing |
| `AudioEngine_DisableLFERedirect` | Disable low-frequency effects redirect |
| `AudioEngine_DisableDopplerEffect` | Disable 3D Doppler effect |
| `AudioEngine_ZeroCenter3D` | Use zero-center 3D audio coordinate system |

The audio system automatically handles XAudio2 version differences across platforms:
- **XAudio 2.9**: Windows 10/11 (default for `directxtk_desktop_win10`)
- **XAudio 2.8**: Windows 8.1 compatibility (used by `directxtk_desktop_2019`)

Sources: [README.md:23](), [README.md:57-59](), [CHANGELOG.md:13-17](), [CHANGELOG.md:240](), [.nuget/directxtk_desktop_2019.nuspec:35](), [.nuget/directxtk_desktop_win10.nuspec:35]()

## Utility Libraries

DirectXTK includes several utility libraries that simplify common DirectX tasks:

### SimpleMath

A C++ wrapper for DirectXMath that provides an object-oriented and more intuitive math library:
- Vector2, Vector3, Vector4 classes
- Matrix class
- Quaternion class
- Color class
- Plane, Ray, Viewport helpers

Sources: [README.md:38](), [README.md:435-438]()

### CommonStates

Factory for creating frequently used Direct3D state objects:
- BlendState (AlphaBlend, Additive, etc.)
- DepthStencilState (Default, ReadOnly, etc.)
- RasterizerState (CullClockwise, Wireframe, etc.)
- SamplerState (LinearClamp, PointWrap, etc.)

Sources: [README.md:16](), [DirectXTK_Desktop_2019.vcxproj:27](), [DirectXTK_Desktop_2019.vcxproj:75]()

### DirectXHelpers and BufferHelpers

Helper functions for common DirectX operations:
- Creating buffers from CPU data
- Managing dynamic memory
- Loading textures
- Taking screenshots

Sources: [README.md:14-17](), [README.md:25-26](), [README.md:37]()

### GraphicsMemory

Helper for managing dynamic graphics memory allocation with proper reuse and batching of resources.

Sources: [README.md:31](), [DirectXTK_Desktop_2019.vcxproj:34](), [DirectXTK_Desktop_2019.vcxproj:90]()

## Platform Support

## Platform Support and Distribution

DirectXTK supports multiple Windows platforms with targeted configurations and automated distribution through NuGet packages.

### Platform Architecture Support

```mermaid
graph TD
    subgraph "NuGet Distribution"
        Desktop2019["directxtk_desktop_2019<br/>Windows 8.1+ Desktop<br/>XAudio 2.8"]
        DesktopWin10["directxtk_desktop_win10<br/>Windows 10/11 Desktop<br/>XAudio 2.9"]
        UWP["directxtk_uwp<br/>Universal Windows Platform<br/>Windows.Gaming.Input"]
    end
    
    subgraph "Architecture Support"
        x86["x86 (Win32)"]
        x64["x64"]
        ARM64["ARM64/AArch64"]
    end
    
    subgraph "Development Tools"
        VS2019["Visual Studio 2019 (16.11+)"]
        VS2022["Visual Studio 2022"]
        Clang["clang for Windows v12+"]
        MinGW["MinGW 12.2+"]
        CMake["CMake 3.20+"]
    end
    
    Desktop2019 --> x86
    Desktop2019 --> x64
    
    DesktopWin10 --> x86
    DesktopWin10 --> x64
    DesktopWin10 --> ARM64
    
    UWP --> x86
    UWP --> x64
    UWP --> ARM64
    
    VS2019 --> Desktop2019
    VS2022 --> DesktopWin10
    VS2022 --> UWP
    CMake --> Desktop2019
    CMake --> DesktopWin10
```

### Platform-Specific Features

| Platform | Input APIs | Audio API | Special Features |
|----------|-----------|-----------|------------------|
| **Desktop 2019** | XInput | XAudio 2.8 | Windows 8.1+ compatibility |
| **Desktop Win10** | Windows.Gaming.Input, GameInput | XAudio 2.9 | Windows 10/11 optimized |
| **UWP** | Windows.Gaming.Input | XAudio 2.9 | Universal app deployment |
| **Xbox GDK** | GameInput | XAudio 2.9 | Xbox development, `GraphicsMemory` required |

### Build System Requirements

- **Windows SDK**: May 2020 Update SDK (19041) or later required
- **ARM64**: VS 2022 compiler strongly recommended over VS 2019
- **Windows 11 SDK**: Required for clang/LLVM on ARM64/AArch64
- **Feature Level**: DirectX 11.0 hardware feature level minimum

Sources: [README.md:11-14](), [README.md:103-107](), [.nuget/directxtk_desktop_2019.nuspec:6-10](), [.nuget/directxtk_desktop_win10.nuspec:6-10](), [.nuget/directxtk_uwp.nuspec:6-10](), [README.md:81-87]()

## Conclusion

DirectX Tool Kit provides a comprehensive set of components that significantly reduce the boilerplate code needed for DirectX 11 development. By offering higher-level abstractions while still maintaining close access to the underlying DirectX API, it enables developers to focus on the unique aspects of their applications rather than common rendering, input, and audio tasks.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nuget/directxtk_desktop_2019.nuspec
- .nuget/directxtk_desktop_2019.targets
- .nuget/directxtk_desktop_win10.nuspec
- .nuget/directxtk_desktop_win10.targets
- .nuget/directxtk_uwp.nuspec
- .nuget/directxtk_uwp.targets
- .nuget/icon.jpg
- CHANGELOG.md
- README.md

</details>



This document covers installing DirectXTK through NuGet packages and configuring your project to use the library. It focuses on the pre-built distribution packages and automatic MSBuild integration. For information about building DirectXTK from source, see [Build System](#1.2). For platform-specific project configurations, see [Platform Support](#1.3).

## Overview

DirectXTK is distributed through three primary NuGet packages that provide pre-compiled libraries, headers, and automatic MSBuild integration. Each package targets specific development scenarios and Windows versions.

## Available NuGet Packages

DirectXTK provides three main NuGet packages, each optimized for different development targets:

| Package ID | Target Platform | Visual Studio | Windows Version | Audio API |
|------------|----------------|---------------|-----------------|-----------|
| `directxtk_desktop_2019` | Win32 Desktop | 2019/2022 | Windows 8.1+ | XAudio 2.8 |
| `directxtk_desktop_win10` | Win32 Desktop | 2022 | Windows 10/11 | XAudio 2.9 |
| `directxtk_uwp` | Universal Windows | 2022 | Windows 10/11 | XAudio 2.8 |

### Package Architecture Distribution

```mermaid
graph TB
    subgraph "NuGet Packages"
        P1[directxtk_desktop_2019]
        P2[directxtk_desktop_win10] 
        P3[directxtk_uwp]
    end
    
    subgraph "Platform Architectures"
        A1["x86 (Win32)"]
        A2["x64"]
        A3["ARM64"]
    end
    
    subgraph "Build Configurations"
        C1["Debug"]
        C2["Release"]
    end
    
    P1 --> A1
    P1 --> A2
    P2 --> A1
    P2 --> A2
    P2 --> A3
    P3 --> A1
    P3 --> A2
    P3 --> A3
    
    A1 --> C1
    A1 --> C2
    A2 --> C1
    A2 --> C2
    A3 --> C1
    A3 --> C2
```

Sources: [.nuget/directxtk_desktop_2019.nuspec:1-70](), [.nuget/directxtk_desktop_win10.nuspec:1-76](), [.nuget/directxtk_uwp.nuspec:1-74]()

## Installation Methods

### Visual Studio Package Manager UI

1. Right-click your project in Solution Explorer
2. Select "Manage NuGet Packages"
3. Search for the appropriate DirectXTK package
4. Click "Install"

### Package Manager Console

```
Install-Package directxtk_desktop_2019
Install-Package directxtk_desktop_win10
Install-Package directxtk_uwp
```

### PackageReference (Recommended)

Add to your `.csproj` or `.vcxproj` file:

```xml
<PackageReference Include="directxtk_desktop_2019" Version="2025.3.20.1" />
```

## MSBuild Integration Architecture

The NuGet packages provide automatic MSBuild integration through `.targets` files that configure include paths, library dependencies, and preprocessor definitions.

```mermaid
graph LR
    subgraph "Project Build Process"
        P["Your Project"]
        T["NuGet .targets File"]
        M["MSBuild"]
    end
    
    subgraph "Package Contents"
        I["include/ Headers"]
        L["native/lib/ Libraries"]
        D["docs/ Documentation"]
    end
    
    subgraph "Build Configuration"
        IC["Include Directories"]
        LD["Library Directories"] 
        PD["Preprocessor Definitions"]
        AL["Additional Libraries"]
    end
    
    P --> T
    T --> M
    T --> IC
    T --> LD
    T --> PD
    T --> AL
    
    I --> IC
    L --> LD
    L --> AL
```

Sources: [.nuget/directxtk_desktop_2019.targets:1-36](), [.nuget/directxtk_desktop_win10.targets:1-36](), [.nuget/directxtk_uwp.targets:1-36]()

### Automatic Configuration Details

Each `.targets` file automatically configures:

#### Include Directories
The packages add the DirectXTK headers to your include path:
- Path: `$(MSBuildThisFileDirectory)..\..\include`
- Contains all public headers from [Inc/]() directory

#### Library Dependencies
- **Library Path**: `$(MSBuildThisFileDirectory)..\..\native\lib\$(PlatformTarget)\$(NuGetConfiguration)`
- **Library File**: `DirectXTK.lib`
- **Debug Symbols**: `.pdb` files included for debug builds

#### Preprocessor Definitions
| Package | Definitions |
|---------|-------------|
| `directxtk_desktop_2019` | `HAS_DIRECTXTK`, `_WIN32_WINNT=0x0603` |
| `directxtk_desktop_win10` | `HAS_DIRECTXTK`, `_WIN32_WINNT=0x0A00` |
| `directxtk_uwp` | `HAS_DIRECTXTK` |

Sources: [.nuget/directxtk_desktop_2019.targets:30-30](), [.nuget/directxtk_desktop_win10.targets:30-30](), [.nuget/directxtk_uwp.targets:30-30]()

## Platform-Specific Setup

### Desktop Applications (Win32)

For traditional Windows desktop applications, choose between:

**directxtk_desktop_2019**: 
- Supports Windows 8.1+ 
- Uses XAudio 2.8 for broader compatibility
- Compatible with VS 2019 and VS 2022

**directxtk_desktop_win10**:
- Requires Windows 10+ 
- Uses XAudio 2.9 for enhanced features
- VS 2022 only

### Universal Windows Platform (UWP)

**directxtk_uwp**:
- Windows 10/11 UWP applications
- Uses `Windows.Gaming.Input` for GamePad support
- Supports x86, x64, and ARM64 architectures

### Xbox Development

Xbox development requires special considerations:
- Xbox One XDK: Use legacy versions (February 2023 or earlier)
- Xbox GDK: Supported through CMake build system
- NuGet packages do not include Xbox-specific libraries

Sources: [README.md:113-113]()

## Library Content Structure

After installation, the NuGet package provides the following structure:

```mermaid
graph TD
    subgraph "Package Root"
        I["include/"]
        N["native/lib/"]
        D["docs/"]
        B["build/native/"]
    end
    
    subgraph "Headers (include/)"
        H1["Audio.h"]
        H2["Effects.h"] 
        H3["GamePad.h"]
        H4["SimpleMath.h"]
        H5["SpriteBatch.h"]
        H6["...other headers"]
    end
    
    subgraph "Libraries (native/lib/)"
        L1["x86/Debug/DirectXTK.lib"]
        L2["x86/Release/DirectXTK.lib"]
        L3["x64/Debug/DirectXTK.lib"]
        L4["x64/Release/DirectXTK.lib"]
        L5["ARM64/Debug/DirectXTK.lib"]
        L6["ARM64/Release/DirectXTK.lib"]
    end
    
    I --> H1
    I --> H2
    I --> H3
    I --> H4
    I --> H5
    I --> H6
    
    N --> L1
    N --> L2
    N --> L3
    N --> L4
    N --> L5
    N --> L6
```

Sources: [.nuget/directxtk_desktop_win10.nuspec:48-73](), [.nuget/directxtk_uwp.nuspec:46-72]()

## Prerequisites and Requirements

### Visual Studio Requirements
- **VS 2019**: Version 16.11 or later with Windows 10 SDK (19041+)
- **VS 2022**: Any version with Windows 10 SDK (19041+)
- **ARM64 Development**: VS 2022 strongly recommended over VS 2019

### Windows SDK Requirements
- **Minimum**: Windows 10 May 2020 Update SDK (19041)
- **ARM64/AArch64**: Windows 11 SDK (22000) or later for clang/LLVM
- **Latest SDK**: Recommended for best compatibility

### Runtime Requirements
| Package | Minimum Windows Version | DirectX | Audio |
|---------|------------------------|---------|-------|
| `directxtk_desktop_2019` | Windows 8.1 | DirectX 11.1 | XAudio 2.8 |
| `directxtk_desktop_win10` | Windows 10 | DirectX 11.1 | XAudio 2.9 |
| `directxtk_uwp` | Windows 10 | DirectX 11.1 | XAudio 2.8 |

Sources: [README.md:13-15](), [README.md:104-108]()

## Verification

After installation, verify the setup by including DirectXTK headers:

```cpp
#include <DirectXTK/SimpleMath.h>
#include <DirectXTK/SpriteBatch.h>
#include <DirectXTK/GamePad.h>

using namespace DirectX;
using namespace DirectX::SimpleMath;
```

The `HAS_DIRECTXTK` preprocessor definition will be automatically available for conditional compilation.

### Common Issues

1. **Missing ARM64 Libraries**: Ensure ARM64 development tools are installed in Visual Studio
2. **XAudio2Redist Conflicts**: The March 2025 release no longer requires XAudio2Redist for desktop packages
3. **Windows Version Compatibility**: Verify your target Windows version matches the package requirements

Sources: [README.md:81-87](), [CHANGELOG.md:18-20]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bvt.yml
- .github/workflows/codeql.yml
- .github/workflows/main.yml
- .github/workflows/msbuild.yml
- .github/workflows/msvc.yml
- .github/workflows/test.yml
- .github/workflows/uwp.yml
- .github/workflows/vcpkg.yml
- .github/workflows/win10.yml
- CMakeLists.txt
- CMakePresets.json
- build/CompilerAndLinker.cmake
- build/vcpkg.json

</details>



## Purpose and Scope

This document describes the build system used by DirectXTK (DirectX 11 Tool Kit), covering both CMake and Visual Studio project configurations. The build system enables compilation across multiple platforms, compilers, and configurations. This document explains how to customize the build process, available options, and supported platforms.

For information about installing and setting up DirectXTK in your project, see [Installation and Setup](#1.1).

## Overview

DirectXTK provides a flexible build system that supports a variety of build environments, platforms, and configurations. It primarily uses two approaches:

1. **CMake** - Cross-platform build system with presets for different configurations
2. **Visual Studio Solutions** - Native Visual Studio solutions for Windows development

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMakeFiles["CMakeLists.txt<br/>CompilerAndLinker.cmake"]
        Presets["CMakePresets.json"]
        Solutions["DirectXTK_Desktop_*.sln<br/>DirectXTK_Windows10_*.sln"]
        CI["GitHub Actions Workflows"]
    end

    subgraph "Build Targets"
        DirectXTK["DirectXTK Library<br/>(static/shared)"]
        XWBTool["xwbtool executable"]
        TestTargets["Test executables"]
    end

    subgraph "Output Artifacts"
        StaticLib["DirectXTK.lib"]
        DynamicLib["DirectXTK.dll + DirectXTK.lib"]
        ToolBinary["xwbtool.exe"]
        Headers["Include headers"]
        Shaders["Compiled shader .inc files"]
    end

    CMakeFiles --> DirectXTK
    CMakeFiles --> XWBTool
    CMakeFiles --> TestTargets
    Presets --> CMakeFiles
    Solutions --> DirectXTK
    Solutions --> XWBTool
    
    DirectXTK --> StaticLib
    DirectXTK --> DynamicLib
    XWBTool --> ToolBinary
    DirectXTK --> Headers
    DirectXTK --> Shaders
```

The build system supports multiple target platforms through conditional compilation and build options:

- **Windows Desktop** (8.1, 10, 11) - x86, x64, ARM64, ARM64EC
- **Universal Windows Platform (UWP)** - x86, x64, ARM64  
- **Xbox Development** - GDK (Gaming Development Kit) and legacy XDK (Durango)

Sources: [CMakeLists.txt:12-16](), [CMakeLists.txt:404-418](), [.github/workflows/msbuild.yml:36-60](), [CMakePresets.json:1-12]()

## CMake Build System

DirectXTK uses CMake 3.20 or later to configure and generate build files for a variety of build environments.

### CMake Configuration Options

The build system exposes the following `option()` directives for customization:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TOOLS` | `ON` | Build XWBTool command-line utility |
| `BUILD_SHARED_LIBS` | `OFF` | Build DirectXTK as shared library (DLL) |
| `BUILD_XAUDIO_WIN10` | `OFF` | Build for XAudio 2.9 (Windows 10/11) |
| `BUILD_XAUDIO_WIN8` | `ON` | Build for XAudio 2.8 (Windows 8.1) |
| `BUILD_XAUDIO_REDIST` | `OFF` | Build for XAudio2Redist package |
| `BUILD_GAMEINPUT` | `OFF` | Build for GameInput API (Microsoft GDK) |
| `BUILD_WGI` | `OFF` | Build for Windows.Gaming.Input API |
| `BUILD_XINPUT` | `OFF` | Build for XInput API |
| `ENABLE_SPECTRE_MITIGATION` | `OFF` | Enable `/Qspectre` compiler mitigation |
| `DISABLE_MSVC_ITERATOR_DEBUGGING` | `OFF` | Disable iterator debugging in Debug builds |
| `ENABLE_CODE_ANALYSIS` | `OFF` | Enable Static Code Analysis (`/analyze`) |
| `ENABLE_CODE_COVERAGE` | `OFF` | Build with code coverage instrumentation |
| `USE_PREBUILT_SHADERS` | `OFF` | Use externally compiled HLSL shaders |
| `NO_WCHAR_T` | `OFF` | Use legacy `wchar_t` as `unsigned short` |
| `BUILD_FUZZING` | `OFF` | Build for fuzz testing with ASan |

### Platform-Specific Option Behavior

```mermaid
flowchart LR
    subgraph "Platform Detection"
        XboxDurango["XBOX_CONSOLE_TARGET<br/>== durango"]
        WindowsStore["WINDOWS_STORE<br/>== TRUE"]
        RegularWin["Regular Windows<br/>Desktop"]
    end

    subgraph "Automatic Option Override"
        XboxSettings["BUILD_GAMEINPUT=OFF<br/>BUILD_WGI=OFF<br/>BUILD_XINPUT=OFF<br/>BUILD_XBOXONE_SHADERS=ON<br/>BUILD_TOOLS=OFF"]
        UWPSettings["BUILD_GAMEINPUT=OFF<br/>BUILD_WGI=ON<br/>BUILD_TOOLS=OFF"]
        DefaultSettings["User-specified options<br/>or defaults"]
    end

    XboxDurango --> XboxSettings
    WindowsStore --> UWPSettings
    RegularWin --> DefaultSettings
```

Sources: [CMakeLists.txt:22-47](), [CMakeLists.txt:57-69]()

### CMake Presets

DirectXTK defines a comprehensive set of build presets in the `CMakePresets.json` file. These presets combine various configurations like architecture, compiler, and platform targets to provide ready-to-use build configurations.

```mermaid
flowchart LR
    subgraph "CMake Preset Structure"
        base["Base Preset"]
        arch["Architecture Preset<br>(x64, x86, ARM64, ARM64EC)"]
        config["Build Type Preset<br>(Debug, Release)"]
        compiler["Compiler Preset<br>(MSVC, Clang, MinGW, Intel)"]
        platform["Platform Preset<br>(Win8, Win10, UWP, GDK, XBox)"]
    end

    subgraph "Example Complete Presets"
        x64Debug["x64-Debug<br>(Windows 8.1, x64, Debug, MSVC)"]
        x64Release["x64-Release<br>(Windows 8.1, x64, Release, MSVC)"]
        x64DebugWin10["x64-Debug-Win10<br>(Windows 10, x64, Debug, MSVC)"]
        arm64Debug["arm64-Debug<br>(Windows 10, ARM64, Debug, MSVC)"]
        uwpDebug["x64-Debug-UWP<br>(UWP, x64, Debug, MSVC)"]
        mingwDebug["x64-Debug-MinGW<br>(Windows, x64, Debug, MinGW)"]
    end

    base --> x64Debug
    arch --> x64Debug
    config --> x64Debug
    compiler --> x64Debug

    base --> x64Release
    arch --> x64Release
    config --> x64Release
    compiler --> x64Release

    base --> x64DebugWin10
    arch --> x64DebugWin10
    config --> x64DebugWin10
    compiler --> x64DebugWin10
    platform --> x64DebugWin10

    base --> arm64Debug
    arch --> arm64Debug
    config --> arm64Debug
    compiler --> arm64Debug
    platform --> arm64Debug

    base --> uwpDebug
    arch --> uwpDebug
    config --> uwpDebug
    compiler --> uwpDebug
    platform --> uwpDebug

    base --> mingwDebug
    arch --> mingwDebug
    config --> mingwDebug
    compiler --> mingwDebug
```

Sources: [CMakePresets.json:1-100](), [CMakePresets.json:247-342]()

#### Using CMake Presets

To build DirectXTK using CMake presets:

```
cmake --preset=x64-Debug
cmake --build out\build\x64-Debug
```

To build a shared library (DLL):

```
cmake --preset=x64-Debug -DBUILD_SHARED_LIBS=ON
cmake --build out\build\x64-Debug
```

To build with Spectre mitigations:

```
cmake --preset=x64-Debug -DENABLE_SPECTRE_MITIGATION=ON
cmake --build out\build\x64-Debug
```

Sources: [CMakeLists.txt:484-492](), [.github/workflows/main.yml:74-92]()

### VCPKG Integration

DirectXTK can integrate with vcpkg for dependency management, especially for optional dependencies like XAudio2Redist, GameInput, and DirectXMath.

The vcpkg dependencies are defined in `build/vcpkg.json`:

```json
{
  "dependencies": [
    {
      "name": "directx-headers",
      "platform": "windows & mingw"
    },
    "directxmath",
    {
      "name": "gameinput",
      "platform": "windows & x64"
    },
    {
      "name": "xaudio2redist",
      "platform": "windows & !arm32"
    }
  ]
}
```

To build with vcpkg integration, use the VCPKG presets:

```
cmake --preset=x64-Debug-VCPKG
cmake --build out\build\x64-Debug-VCPKG
```

Sources: [build/vcpkg.json:1-18](), [CMakePresets.json:166-196](), [.github/workflows/vcpkg.yml:1-199]()

## Visual Studio Projects

DirectXTK provides several Visual Studio project files for different Windows platforms and Visual Studio versions.

### Available Visual Studio Solutions

The build system provides Visual Studio solution files for different platforms and VS versions:

| Solution File | Visual Studio Version | Platform Target |
|---------------|----------------------|-----------------|
| `DirectXTK_Desktop_2019.sln` | VS 2019 | Windows 8.1 Desktop |
| `DirectXTK_Desktop_2019_Win10.sln` | VS 2019 | Windows 10/11 Desktop |
| `DirectXTK_Desktop_2022.sln` | VS 2022 | Windows 8.1 Desktop |
| `DirectXTK_Desktop_2022_Win10.sln` | VS 2022 | Windows 10/11 Desktop |
| `DirectXTK_Windows10_2022.sln` | VS 2022 | UWP (Universal Windows Platform) |

### Solution Architecture Support

```mermaid
flowchart TD
    subgraph "Desktop Solutions"
        Desktop2019["DirectXTK_Desktop_2019.sln"]
        Desktop2022["DirectXTK_Desktop_2022.sln"]
        DesktopWin10_2019["DirectXTK_Desktop_2019_Win10.sln"]
        DesktopWin10_2022["DirectXTK_Desktop_2022_Win10.sln"]
    end

    subgraph "UWP Solutions"
        UWP2022["DirectXTK_Windows10_2022.sln"]
    end

    subgraph "Platform Configurations"
        x86["Win32 (x86)"]
        x64["x64"]
        ARM64["ARM64"]
    end

    subgraph "Build Configurations"
        Debug["Debug"]
        Release["Release"]
    end

    Desktop2019 --> x86 & x64
    Desktop2022 --> x86 & x64
    DesktopWin10_2019 --> x86 & x64 & ARM64
    DesktopWin10_2022 --> x86 & x64 & ARM64
    UWP2022 --> x86 & x64 & ARM64

    x86 --> Debug & Release
    x64 --> Debug & Release
    ARM64 --> Debug & Release
```

Sources: [.github/workflows/msbuild.yml:50-54](), [.github/workflows/msbuild.yml:57-59]()

### Platform and Architecture Support

Each Visual Studio project supports multiple platforms/architectures:

```mermaid
flowchart TD
    subgraph "Windows Desktop Projects"
        Win8x86["Win32 (x86)<br>Windows 8.1"]
        Win8x64["x64<br>Windows 8.1"]
        Win10x86["Win32 (x86)<br>Windows 10/11"]
        Win10x64["x64<br>Windows 10/11"]
        Win10arm64["ARM64<br>Windows 10/11"]
        Win10arm64ec["ARM64EC<br>Windows 10/11"]
    end

    subgraph "UWP Projects"
        UWPx86["Win32 (x86)<br>UWP"]
        UWPx64["x64<br>UWP"]
        UWParm64["ARM64<br>UWP"]
    end

    subgraph "GDK Projects"
        GDKx64["Gaming.Desktop.x64<br>Microsoft GDK"]
    end

    subgraph "Configuration Types"
        Debug["Debug"]
        Release["Release"]
        Profile["Profile (GDK only)"]
    end

    Win8x86 --> Debug & Release
    Win8x64 --> Debug & Release
    Win10x86 --> Debug & Release
    Win10x64 --> Debug & Release
    Win10arm64 --> Debug & Release
    Win10arm64ec --> Debug & Release
    
    UWPx86 --> Debug & Release
    UWPx64 --> Debug & Release
    UWParm64 --> Debug & Release
    
    GDKx64 --> Debug & Release & Profile
```

Sources: [DirectXTK_Desktop_2019.vcxproj:4-20](), [DirectXTK_Desktop_2019_Win10.vcxproj:4-28](), [DirectXTK_Windows10_2022.vcxproj:4-28](), [DirectXTK_GDK_2022.vcxproj:4-16]()

### Build Customization

Visual Studio projects allow for customization through project properties. Common customizations include:

- **Spectre Mitigation**: Add `/Qspectre` compiler switch
- **Build as DLL**: Change ConfigurationType to `DynamicLibrary`
- **C++ Language Standard**: Set via C++ Language Standard property 
- **Optimization Settings**: Controlled through project properties

Sources: [DirectXTK_Desktop_2019.vcxproj:252-334](), [.github/workflows/msbuild.yml:56-62]()

## Platform and Audio Backend Options

DirectXTK supports different audio backends depending on the target platform:

```mermaid
flowchart LR
    subgraph "Audio Backends"
        XAudio29["XAudio 2.9<br>(Windows 10/11)"]
        XAudio28["XAudio 2.8<br>(Windows 8.1)"]
        XAudio2Redist["XAudio2Redist<br>(Windows 7+)"]
    end

    subgraph "Build Options"
        Win10Option["BUILD_XAUDIO_WIN10=ON<br>BUILD_XAUDIO_WIN8=OFF"]
        Win8Option["BUILD_XAUDIO_WIN10=OFF<br>BUILD_XAUDIO_WIN8=ON"]
        RedistOption["BUILD_XAUDIO_REDIST=ON<br>BUILD_XAUDIO_WIN10=OFF<br>BUILD_XAUDIO_WIN8=OFF"]
    end

    Win10Option --> XAudio29
    Win8Option --> XAudio28
    RedistOption --> XAudio2Redist

    subgraph "Platform Detection"
        WinVer["_WIN32_WINNT=0x0A00<br>(Windows 10)"]
        Win8Ver["_WIN32_WINNT=0x0603<br>(Windows 8.1)"]
    end

    XAudio29 --> WinVer
    XAudio28 --> Win8Ver
    XAudio2Redist --> USING_XAUDIO2_REDIST["USING_XAUDIO2_REDIST<br>Preprocessor Definition"]
```

Sources: [CMakeLists.txt:26-28](), [CMakeLists.txt:315-322](), [CMakeLists.txt:516-531]()

## Input System Options

DirectXTK supports multiple input APIs, configurable via build options:

| Option | Description |
|--------|-------------|
| `BUILD_GAMEINPUT=ON` | Use GameInput API (Microsoft GDK) |
| `BUILD_WGI=ON` | Use Windows.Gaming.Input API |
| `BUILD_XINPUT=ON` | Use XInput API |

By default, the build system will automatically select an appropriate input system based on the target platform:

- UWP builds use Windows.Gaming.Input
- GDK builds use GameInput
- Desktop builds for older Windows versions can use XInput

Sources: [CMakeLists.txt:30-32](), [CMakeLists.txt:326-345]()

## Continuous Integration

DirectXTK uses GitHub Actions for continuous integration with several workflows:

### GitHub Actions CI/CD Workflows

The build system includes comprehensive continuous integration through GitHub Actions:

| Workflow File | Trigger | Description |
|---------------|---------|-------------|
| `main.yml` | Push/PR | CMake builds for Windows 8.1 (x64/x86, MSVC/Clang) |
| `win10.yml` | Push/PR | CMake builds for Windows 10/11 (x64/x86/ARM64) |
| `uwp.yml` | Push/PR | CMake builds for UWP (x64/x86/ARM64, MSVC/Clang) |
| `vcpkg.yml` | Push/PR | CMake builds with VCPKG dependency management |
| `msbuild.yml` | Push/PR | MSBuild using Visual Studio solution files |
| `test.yml` | Push/PR | CTest execution with directxtktest repository |
| `bvt.yml` | Push/PR | Basic verification tests (BVTs) |
| `codeql.yml` | Push/PR/Schedule | CodeQL security analysis |
| `msvc.yml` | Push/PR/Schedule | Microsoft C++ Code Analysis |

### CI Build Matrix Coverage

```mermaid
flowchart LR
    subgraph "Compiler Support"
        MSVC["MSVC 14.29, 14"]
        Clang["Clang/LLVM"]
        MinGW["MinGW-w64"]
    end

    subgraph "Architecture Support"  
        x64["x64"]
        x86["x86 (Win32)"]
        ARM64["ARM64"]
        ARM64EC["ARM64EC"]
    end

    subgraph "Platform Support"
        Win8["Windows 8.1"]
        Win10["Windows 10/11"]
        UWP["UWP"]
        GDK["Microsoft GDK"]
    end

    subgraph "Build Variations"
        Static["Static Library"]
        Shared["Shared Library (DLL)"]
        Spectre["Spectre Mitigation"]
        XAudio2Redist["XAudio2Redist"]
        GameInput["GameInput"]
    end

    MSVC --> x64 & x86 & ARM64 & ARM64EC
    Clang --> x64 & x86 & ARM64
    MinGW --> x64 & x86

    x64 --> Win8 & Win10 & UWP & GDK
    x86 --> Win8 & Win10 & UWP
    ARM64 --> Win10 & UWP
    ARM64EC --> Win10

    Win8 --> Static & Shared & Spectre
    Win10 --> Static & Shared & Spectre & GameInput
    UWP --> Static & Shared
    GDK --> Static
```

Sources: [.github/workflows/main.yml:6-7](), [.github/workflows/win10.yml:6-7](), [.github/workflows/vcpkg.yml:6-7](), [.github/workflows/test.yml:6-7](), [.github/workflows/codeql.yml:6-7](), [.github/workflows/msvc.yml:6-7]()

## Shader Compilation Pipeline

DirectXTK includes HLSL shaders that must be compiled during the build process. The system uses `CompileShaders.cmd` in the `Src/Shaders` directory to generate `.inc` header files.

### Shader Compilation Flow

```mermaid
flowchart TD
    subgraph "Shader Sources"
        HLSL["HLSL Files<br/>(*.fx, *.hlsl)"]
        CompileScript["CompileShaders.cmd"]
        ShaderList["SHADER_SOURCES in CMakeLists.txt"]
    end

    subgraph "Compilation Tools"
        FXC["FXC.EXE<br/>(Legacy Shader Compiler)"]
        XboxCompiler["Xbox One Shader Compiler"]
    end

    subgraph "Generated Outputs"
        IncFiles["*.inc Header Files<br/>(e.g., SpriteEffect_SpriteVertexShader.inc)"]
        CompiledDir["${COMPILED_SHADERS} Directory"]
        CompileLog["compileshaders.log"]
    end

    HLSL --> CompileScript
    ShaderList --> CompileScript
    CompileScript --> FXC
    CompileScript --> XboxCompiler
    FXC --> IncFiles
    XboxCompiler --> IncFiles
    IncFiles --> CompiledDir
    CompileScript --> CompileLog
```

### CMake Shader Build Configuration

The CMake build system handles shader compilation through a custom command:

```cmake
# Shader compilation setup (lines 220-257)
if(NOT COMPILED_SHADERS)
    if(USE_PREBUILT_SHADERS)
        message(FATAL_ERROR "ERROR: Using prebuilt shaders requires the COMPILED_SHADERS variable is set.")
    endif()
    set(COMPILED_SHADERS ${CMAKE_CURRENT_BINARY_DIR}/Shaders/Compiled)
    file(MAKE_DIRECTORY ${COMPILED_SHADERS})
endif()

# Custom command for shader compilation
add_custom_command(
    OUTPUT "${COMPILED_SHADERS}/SpriteEffect_SpriteVertexShader.inc"
    MAIN_DEPENDENCY "${PROJECT_SOURCE_DIR}/Src/Shaders/CompileShaders.cmd"
    DEPENDS ${SHADER_SOURCES}
    COMMENT "Generating HLSL shaders..."
    COMMAND ${CMAKE_COMMAND} -E env CompileShadersOutput="${COMPILED_SHADERS}" 
            $<$<BOOL:${DIRECTX_FXC_TOOL}>:LegacyShaderCompiler=${DIRECTX_FXC_TOOL}> 
            CompileShaders.cmd ARGS ${ShaderOpts} > "${COMPILED_SHADERS}/compileshaders.log"
    WORKING_DIRECTORY "${PROJECT_SOURCE_DIR}/Src/Shaders"
    USES_TERMINAL)
```

### Shader Source Files

The build system compiles these shader files defined in `SHADER_SOURCES`:

- `Src/Shaders/AlphaTestEffect.fx`
- `Src/Shaders/BasicEffect.fx`
- `Src/Shaders/DGSLEffect.fx` (and related HLSL files)
- `Src/Shaders/EnvironmentMapEffect.fx`
- `Src/Shaders/NormalMapEffect.fx`
- `Src/Shaders/PBREffect.fx`
- `Src/Shaders/PostProcess.fx`
- `Src/Shaders/SkinnedEffect.fx`
- `Src/Shaders/SpriteEffect.fx`
- `Src/Shaders/ToneMap.fx`
- Common include files (`.fxh`, `.hlsli`)

### Platform-Specific Shader Options

The system selects appropriate shader models based on the target platform:

```mermaid
flowchart LR
    subgraph "Platform Detection"
        XboxShaders["BUILD_XBOXONE_SHADERS<br/>== ON"]
        RegularShaders["Standard Build"]
    end

    subgraph "Shader Model Selection"
        SM50["Shader Model 5.0<br/>(Xbox One)"]
        SM40["Shader Model 4.0/9.1<br/>(Standard)"]
    end

    subgraph "Compiler Options"
        XboxOpts["ShaderOpts = xbox"]
        StandardOpts["ShaderOpts = (empty)"]
    end

    XboxShaders --> SM50 --> XboxOpts
    RegularShaders --> SM40 --> StandardOpts
```

Sources: [CMakeLists.txt:220-257](), [CMakeLists.txt:129-144](), [CMakeLists.txt:185-192](), [CMakeLists.txt:233-238](), [.github/workflows/msvc.yml:60-65]()

## Advanced Build Options

### Building as a DLL

By default, DirectXTK is built as a static library. To build as a DLL:

```cmake
cmake --preset=x64-Debug -DBUILD_SHARED_LIBS=ON
```

When building as a DLL, the build system:
- Sets appropriate export macros (`DIRECTX_TOOLKIT_EXPORT`/`DIRECTX_TOOLKIT_IMPORT`)
- Adds a version resource file
- Configures appropriate linker settings

Sources: [CMakeLists.txt:259-280](), [.github/workflows/main.yml:98-104]()

### Spectre Mitigation

To enable Spectre vulnerability mitigations:

```cmake
cmake --preset=x64-Debug -DENABLE_SPECTRE_MITIGATION=ON
```

This adds the `/Qspectre` compiler switch for MSVC when targeting x64 platforms.

Sources: [CMakeLists.txt:484-492](), [.github/workflows/main.yml:86-92]()

### Code Analysis

To enable static code analysis:

```cmake
cmake --preset=x64-Analyze
```

This enables the Microsoft C++ Code Analysis tools with additional warning checks.

Sources: [CMakeLists.txt:478-483](), [CMakePresets.json:221-337]()

### Fuzz Testing

DirectXTK supports building for fuzz testing:

```cmake
cmake --preset=x64-Fuzzing
```

This builds the library with Address Sanitizer (ASan) enabled for catching memory errors during fuzzing.

Sources: [CMakeLists.txt:503-513](), [build/OneFuzzConfig.json:1-49](), [build/onefuzz-setup.ps1:1-93]()

## Summary

The DirectXTK build system provides a flexible and comprehensive approach to building the library for different platforms, architectures, and configurations. The CMake-based system offers the most flexibility, while Visual Studio project files provide native integration with Visual Studio IDEs.

For most users, using the predefined CMake presets or Visual Studio projects will be sufficient. Advanced users can customize the build with additional options to enable specific features or optimizations.

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DirectXTK_Desktop_2019.vcxproj
- DirectXTK_Desktop_2019_Win10.vcxproj
- DirectXTK_Desktop_2022.vcxproj
- DirectXTK_Desktop_2022_Win10.vcxproj
- DirectXTK_GDK_2019.vcxproj
- DirectXTK_GDK_2019.vcxproj.filters
- DirectXTK_GDK_2022.vcxproj
- DirectXTK_GDK_2022.vcxproj.filters
- DirectXTK_Windows10_2022.vcxproj

</details>



This document covers the platform-specific configurations and target environments supported by DirectXTK. It details the various project files, build configurations, and platform-specific settings that enable DirectXTK to run across multiple Windows platforms and architectures.

For information about the build system that orchestrates these platform configurations, see [Build System](#1.2). For installation and package management details, see [Installation and Setup](#1.1).

## Supported Platforms

DirectXTK provides comprehensive support for multiple Windows platforms through dedicated Visual Studio project configurations. The library targets three primary platform categories with specific architecture and toolchain support.

```mermaid
graph TB
    subgraph "DirectXTK Platform Support"
        DTK["DirectXTK Library"]
        
        subgraph "Desktop Windows"
            D2019["Desktop 2019<br/>Win32/x64"]
            D2019W10["Desktop 2019 Win10<br/>Win32/x64/ARM64"]
            D2022["Desktop 2022<br/>Win32/x64"]  
            D2022W10["Desktop 2022 Win10<br/>Win32/x64/ARM64"]
        end
        
        subgraph "Universal Windows Platform"
            UWP2022["Windows10 2022<br/>Win32/x64/ARM64"]
        end
        
        subgraph "Xbox Gaming"
            GDK2019["GDK 2019<br/>Gaming.Desktop.x64"]
            GDK2022["GDK 2022<br/>Gaming.Desktop.x64"]
        end
    end
    
    DTK --> D2019
    DTK --> D2019W10  
    DTK --> D2022
    DTK --> D2022W10
    DTK --> UWP2022
    DTK --> GDK2019
    DTK --> GDK2022
```

**Platform Configuration Overview**

| Platform | Project Files | Architectures | Toolset | Target OS |
|----------|---------------|---------------|---------|-----------|
| Desktop 2019 | `DirectXTK_Desktop_2019.vcxproj` | Win32, x64 | v142 | Windows 8.1+ |
| Desktop 2019 Win10 | `DirectXTK_Desktop_2019_Win10.vcxproj` | Win32, x64, ARM64 | v142 | Windows 10+ |
| Desktop 2022 | `DirectXTK_Desktop_2022.vcxproj` | Win32, x64 | v143 | Windows 8.1+ |
| Desktop 2022 Win10 | `DirectXTK_Desktop_2022_Win10.vcxproj` | Win32, x64, ARM64 | v143 | Windows 10+ |
| UWP | `DirectXTK_Windows10_2022.vcxproj` | Win32, x64, ARM64 | v143 | Windows 10+ |
| Xbox GDK | `DirectXTK_GDK_2019.vcxproj`, `DirectXTK_GDK_2022.vcxproj` | Gaming.Desktop.x64 | v142/v143 | Xbox/PC |

Sources: [DirectXTK_Desktop_2019.vcxproj:1-367](), [DirectXTK_Desktop_2019_Win10.vcxproj:1-450](), [DirectXTK_Desktop_2022.vcxproj:1-367](), [DirectXTK_Desktop_2022_Win10.vcxproj:1-450](), [DirectXTK_Windows10_2022.vcxproj:1-464](), [DirectXTK_GDK_2019.vcxproj:1-325](), [DirectXTK_GDK_2022.vcxproj:1-325]()

## Desktop Platform Configurations

### Windows API Target Versions

Desktop configurations use different Windows API versions depending on the target compatibility:

```mermaid
graph LR
    subgraph "Windows API Targeting"
        W81["Windows 8.1<br/>_WIN32_WINNT=0x0603"]
        W10["Windows 10<br/>_WIN32_WINNT=0x0A00"]
        
        D2019["Desktop_2019"]
        D2022["Desktop_2022"]
        D2019W10["Desktop_2019_Win10"] 
        D2022W10["Desktop_2022_Win10"]
        
        D2019 --> W81
        D2022 --> W81
        D2019W10 --> W10
        D2022W10 --> W10
    end
```

### Platform Toolsets and Architecture Support

Desktop projects utilize different Visual Studio toolsets and support varying processor architectures:

**Visual Studio 2019 Projects:**
- Toolset: `v142`
- Desktop 2019: Win32, x64 only
- Desktop 2019 Win10: Win32, x64, ARM64

**Visual Studio 2022 Projects:**
- Toolset: `v143` 
- Desktop 2022: Win32, x64 only
- Desktop 2022 Win10: Win32, x64, ARM64

**Architecture-Specific Settings:**
- Win32: `EnableEnhancedInstructionSet=StreamingSIMDExtensions2`
- x64/ARM64: No special instruction set requirements
- All: `FloatingPointModel=Fast`

Sources: [DirectXTK_Desktop_2019.vcxproj:194-213](), [DirectXTK_Desktop_2019_Win10.vcxproj:204-235](), [DirectXTK_Desktop_2022.vcxproj:194-214](), [DirectXTK_Desktop_2022_Win10.vcxproj:204-235]()

## Universal Windows Platform (UWP)

The UWP configuration provides Windows Store app compatibility with specific runtime constraints:

```mermaid
graph TB
    subgraph "UWP Configuration"
        UWP["DirectXTK_Windows10_2022"]
        
        subgraph "UWP Settings"
            AC["AppContainerApplication=true"]
            AT["ApplicationType=Windows Store"]
            WRT["CompileAsWinRT=false"]
            MIN["WindowsTargetPlatformMinVersion=10.0.18362.0"]
        end
        
        subgraph "Build Output"
            OUT["Bin/Windows10_2022/"]
        end
        
        UWP --> AC
        UWP --> AT
        UWP --> WRT
        UWP --> MIN
        UWP --> OUT
    end
```

**Key UWP-Specific Properties:**
- `ApplicationType`: Windows Store
- `AppContainerApplication`: true
- `CompileAsWinRT`: false (uses native C++)
- `WindowsTargetPlatformMinVersion`: 10.0.18362.0
- `GenerateWindowsMetadata`: false

Sources: [DirectXTK_Windows10_2022.vcxproj:202-206](), [DirectXTK_Windows10_2022.vcxproj:322-344]()

## Xbox Game Development Kit (GDK)

GDK configurations support Xbox game development with specialized gaming platform features:

```mermaid
graph TB
    subgraph "Xbox GDK Platform"
        GDK["Gaming.Desktop.x64"]
        
        subgraph "Build Configurations"
            DBG["Debug"]
            PRF["Profile"] 
            REL["Release"]
        end
        
        subgraph "GDK-Specific Settings"
            SDK["Console_SdkLibPath"]
            INC["Console_SdkIncludeRoot"]
            WRL["__WRL_NO_DEFAULT_LIB__"]
            SM["ShaderModel=6.0"]
        end
        
        subgraph "Validation"
            CHECK["EnsureGDK Target"]
            PLAT["Platform.props Validation"]
        end
        
        GDK --> DBG
        GDK --> PRF
        GDK --> REL
        GDK --> SDK
        GDK --> INC
        GDK --> WRL
        GDK --> SM
        GDK --> CHECK
        CHECK --> PLAT
    end
```

**GDK-Specific Configuration:**
- Platform: `Gaming.Desktop.x64` only
- SDK Integration: `Console_SdkLibPath` and `Console_SdkIncludeRoot`
- Preprocessor: `__WRL_NO_DEFAULT_LIB__` defined
- Shader Model: 6.0 for FXCompile tasks
- Platform Validation: `EnsureGDK` target ensures GDK installation

**Profile Configuration:**
GDK includes a special `Profile` configuration alongside Debug and Release for performance profiling scenarios.

Sources: [DirectXTK_GDK_2019.vcxproj:4-15](), [DirectXTK_GDK_2019.vcxproj:62-85](), [DirectXTK_GDK_2019.vcxproj:297-302](), [DirectXTK_GDK_2022.vcxproj:110-114]()

## Build Output Structure

Each platform configuration generates libraries in organized directory structures:

```mermaid
graph TB
    subgraph "Build Output Directory Structure"
        BIN["Bin/"]
        
        subgraph "Desktop Outputs"
            D2019_OUT["Desktop_2019/$(Platform)/$(Configuration)/"]
            D2019W10_OUT["Desktop_2019_Win10/$(Platform)/$(Configuration)/"]
            D2022_OUT["Desktop_2022/$(Platform)/$(Configuration)/"]
            D2022W10_OUT["Desktop_2022_Win10/$(Platform)/$(Configuration)/"]
        end
        
        subgraph "UWP Output"
            UWP_OUT["Windows10_2022/$(Platform)/$(Configuration)/"]
        end
        
        subgraph "GDK Outputs"
            GDK2019_OUT["GDK_2019/$(Platform)/$(Configuration)/"]
            GDK2022_OUT["GDK_2022/$(Platform)/$(Configuration)/"]
        end
        
        BIN --> D2019_OUT
        BIN --> D2019W10_OUT
        BIN --> D2022_OUT
        BIN --> D2022W10_OUT
        BIN --> UWP_OUT
        BIN --> GDK2019_OUT
        BIN --> GDK2022_OUT
    end
```

**Output Library Names:**
All configurations produce static libraries named `DirectXTK.lib` in their respective output directories.

Sources: [DirectXTK_Desktop_2019.vcxproj:232-249](), [DirectXTK_Desktop_2019_Win10.vcxproj:260-287](), [DirectXTK_Windows10_2022.vcxproj:266-299](), [DirectXTK_GDK_2019.vcxproj:66-84]()

## Shader Compilation Integration

All platform configurations include automated shader compilation through MSBuild targets:

```mermaid
graph LR
    subgraph "Shader Build Pipeline"
        SRC["HLSL Source Files"]
        FXC["Windows SDK FXC"]
        INC["Generated .inc Headers"]
        CLEAN["Clean Target"]
        
        SRC --> FXC
        FXC --> INC
        CLEAN -.-> INC
        
        subgraph "MSBuild Targets"
            ENSURE["ATGEnsureShaders"]
            DELETE["ATGDeleteShaders"]
        end
        
        ENSURE --> FXC
        DELETE --> CLEAN
    end
```

**Shader Build Targets:**
- `ATGEnsureShaders`: Compiles shaders before build if missing
- `ATGDeleteShaders`: Removes compiled shaders during clean
- Platform-specific exclusions for Xbox shaders in desktop builds

Sources: [DirectXTK_Desktop_2019_Win10.vcxproj:428-441](), [DirectXTK_Desktop_2019_Win10.vcxproj:442-449](), [DirectXTK_GDK_2019.vcxproj:303-316](), [DirectXTK_GDK_2019.vcxproj:317-324]()

---

# Page: Core Systems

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

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/Mouse.cpp
- Src/pch.h

</details>



The DirectXTK Input System provides a consistent interface for handling user input from gamepads, keyboards, and mice across different Windows platforms and devices. This subsystem abstracts away the platform-specific input handling complexities, giving developers a uniform API regardless of whether the application targets Windows desktop, UWP, or Xbox platforms.

## Overview

The Input System consists of three primary classes designed as singletons: GamePad, Keyboard, and Mouse. Each class handles its respective input device and provides methods to query the current state, track button/key presses, and detect when input devices are connected or disconnected.

```mermaid
classDiagram
    class GamePad {
        +GetState(player, deadZoneMode)
        +GetCapabilities(player)
        +SetVibration(player, leftMotor, rightMotor, leftTrigger, rightTrigger)
        +Suspend()
        +Resume()
        +ButtonStateTracker
        +State
        +Capabilities
    }
    
    class Keyboard {
        +GetState()
        +Reset()
        +IsConnected()
        +KeyboardStateTracker
        +State
        +Keys
    }
    
    class Mouse {
        +GetState()
        +ResetScrollWheelValue()
        +SetMode(mode)
        +EndOfInputFrame()
        +IsConnected()
        +IsVisible()
        +SetVisible(visible)
        +ButtonStateTracker
        +State
        +Mode
    }
    
    class ButtonStateTracker {
        <<contained>>
        UP
        HELD
        RELEASED
        PRESSED
        +Update(state)
        +Reset()
    }
    
    GamePad -- ButtonStateTracker
    Keyboard -- ButtonStateTracker : Different tracker\nimplementation
    Mouse -- ButtonStateTracker
```

Sources: [Inc/GamePad.h:41-356](), [Inc/Keyboard.h:64-545](), [Inc/Mouse.h:64-186]()

### Platform Support

The Input System supports multiple Windows platforms through platform-specific implementations:

```mermaid
flowchart TD
    InputSystem["Input System"]
    
    InputSystem --> GamePad
    InputSystem --> Keyboard
    InputSystem --> Mouse
    
    GamePad --> |"#ifdef USING_GAMEINPUT"| GameInput["GameInput API\n(GDK)"]
    GamePad --> |"#ifdef USING_WINDOWS_GAMING_INPUT"| WGI["Windows.Gaming.Input\n(Windows 10)"]
    GamePad --> |"#ifdef _XBOX_ONE"| XboxInput["Xbox Input\n(Xbox One XDK)"]
    GamePad --> |"#ifdef USING_XINPUT"| XInput["XInput\n(Win32 Desktop)"]
    
    Keyboard --> |"#ifdef USING_GAMEINPUT"| GameInputKB["GameInput API\n(GDK)"]
    Keyboard --> |"#ifdef USING_COREWINDOW"| CoreWindowKB["CoreWindow\n(UWP)"]
    Keyboard --> |"Win32"| Win32KB["Win32 Messages\n(Desktop)"]
    
    Mouse --> |"#ifdef USING_GAMEINPUT"| GameInputMouse["GameInput API\n(GDK)"]
    Mouse --> |"#ifdef USING_COREWINDOW"| CoreWindowMouse["CoreWindow\n(UWP)"]
    Mouse --> |"Win32"| Win32Mouse["Win32 Messages\n(Desktop)"]
```

Sources: [Inc/GamePad.h:13-27](), [Inc/Keyboard.h:13-25](), [Inc/Mouse.h:13-25]()

## GamePad Class

The GamePad class provides a consistent interface for working with Xbox and other game controllers, abstracting the differences between various Windows platforms and input APIs.

### Features

- Support for up to 8 controllers (4 for XInput)
- Deadzone handling for thumbsticks
- Vibration control
- Controller connectivity detection
- State tracking for button transitions

### State Structure

The GamePad state is represented by the following structure:

```mermaid
classDiagram
    class State {
        +connected: bool
        +packet: uint64_t
        +buttons: Buttons
        +dpad: DPad
        +thumbSticks: ThumbSticks
        +triggers: Triggers
        +IsConnected()
        +Is*Pressed() methods
    }
    
    class Buttons {
        +a: bool
        +b: bool
        +x: bool
        +y: bool
        +leftStick: bool
        +rightStick: bool
        +leftShoulder: bool
        +rightShoulder: bool
        +back/view: bool
        +start/menu: bool
    }
    
    class DPad {
        +up: bool
        +down: bool
        +right: bool
        +left: bool
    }
    
    class ThumbSticks {
        +leftX: float
        +leftY: float
        +rightX: float
        +rightY: float
    }
    
    class Triggers {
        +left: float
        +right: float
    }
    
    State *-- Buttons
    State *-- DPad
    State *-- ThumbSticks
    State *-- Triggers
```

Sources: [Inc/GamePad.h:116-205]()

### Usage Example

```cpp
// Create the GamePad singleton
auto& gamepad = DirectX::GamePad::Get();

// Get the state of the first controller with deadzone handling
GamePad::State state = gamepad.GetState(0, GamePad::DEAD_ZONE_CIRCULAR);

if (state.IsConnected())
{
    // Check button presses
    if (state.IsAPressed())
    {
        // Handle A button press
    }
    
    // Access thumbstick values (range: -1.0f to 1.0f)
    float leftX = state.thumbSticks.leftX;
    float leftY = state.thumbSticks.leftY;
    
    // Apply vibration effect
    gamepad.SetVibration(0, 0.5f, 0.5f);
}
```

Sources: [Inc/GamePad.h:313-325]()

## Keyboard Class

The Keyboard class provides access to keyboard state information, with uniform behavior across desktop and UWP applications.

### Features

- Complete keyboard state querying
- Key state tracking (pressed, released, held)
- Virtual key code constants
- Platform-specific message processing

### State Structure

The Keyboard state uses a bit-packed representation for all possible keys:

```mermaid
classDiagram
    class State {
        +[Key States as bit fields]
        +IsKeyDown(Keys key)
        +IsKeyUp(Keys key)
    }
    
    class Keys {
        <<enumeration>>
        +None = 0
        +Back = 0x8
        +Tab = 0x9
        +Enter = 0xd
        +...
        +A through Z
        +Function keys
        +Number keys
        +Special keys
    }
    
    class KeyboardStateTracker {
        +released: State
        +pressed: State
        +lastState: State
        +Update(state)
        +Reset()
        +IsKeyPressed(key)
        +IsKeyReleased(key)
    }
    
    State -- Keys
    KeyboardStateTracker -- State
```

Sources: [Inc/Keyboard.h:77-257](), [Inc/Keyboard.h:259-478](), [Inc/Keyboard.h:480-506]()

### Usage Example

```cpp
// Create the Keyboard singleton
auto& keyboard = DirectX::Keyboard::Get();

// Get the current keyboard state
Keyboard::State state = keyboard.GetState();

// Check if a key is currently pressed
if (state.IsKeyDown(Keyboard::Keys::Space))
{
    // Handle space bar press
}

// For tracking key presses and releases
Keyboard::KeyboardStateTracker tracker;
tracker.Update(state);

if (tracker.IsKeyPressed(Keyboard::Keys::Enter))
{
    // Handle Enter key just pressed
}
```

Sources: [Inc/Keyboard.h:499-500](), [Src/Keyboard.cpp:636-642]()

## Mouse Class

The Mouse class provides access to mouse state information, supporting both absolute and relative positioning modes.

### Features

- Absolute and relative positioning modes
- Button state tracking
- Scroll wheel value tracking
- Cursor visibility control
- Platform-specific message processing

### Mouse Modes

```mermaid
stateDiagram-v2
    [*] --> Absolute
    Absolute --> Relative: SetMode(MODE_RELATIVE)
    Relative --> Absolute: SetMode(MODE_ABSOLUTE)
    
    state Absolute {
        [*] --> PositionReported
        PositionReported: Returns window coordinates
        PositionReported --> PositionReported: Mouse moves
    }
    
    state Relative {
        [*] --> DeltaReported
        DeltaReported: Returns movement delta
        DeltaReported --> DeltaReported: Mouse moves
        DeltaReported --> ZeroDelta: EndOfInputFrame()
        ZeroDelta --> DeltaReported: Mouse moves
    }
```

Sources: [Inc/Mouse.h:77-81](), [Inc/Mouse.h:138-142](), [Src/Mouse.cpp:211-243]()

### State Structure

```mermaid
classDiagram
    class State {
        +leftButton: bool
        +middleButton: bool
        +rightButton: bool
        +xButton1: bool
        +xButton2: bool
        +x: int
        +y: int
        +scrollWheelValue: int
        +positionMode: Mode
    }
    
    class Mode {
        <<enumeration>>
        +MODE_ABSOLUTE = 0
        +MODE_RELATIVE = 1
    }
    
    class ButtonStateTracker {
        +leftButton: ButtonState
        +middleButton: ButtonState
        +rightButton: ButtonState
        +xButton1: ButtonState
        +xButton2: ButtonState
        +Update(state)
        +Reset()
    }
    
    class ButtonState {
        <<enumeration>>
        +UP = 0
        +HELD = 1
        +RELEASED = 2
        +PRESSED = 3
    }
    
    State -- Mode
    ButtonStateTracker -- ButtonState
```

Sources: [Inc/Mouse.h:83-94](), [Inc/Mouse.h:96-130]()

### Usage Example

```cpp
// Create the Mouse singleton
auto& mouse = DirectX::Mouse::Get();

// For Windows desktop, set the window handle
mouse.SetWindow(hwnd);

// Get the current mouse state
Mouse::State state = mouse.GetState();

// Check button press
if (state.leftButton)
{
    // Handle left button press
    // state.x and state.y contain cursor position
}

// Switch to relative mode for camera control or similar
mouse.SetMode(Mouse::MODE_RELATIVE);
// After using relative mode, get deltas from x and y
// and call EndOfInputFrame() at end of frame
mouse.EndOfInputFrame();
```

Sources: [Inc/Mouse.h:133-149](), [Src/Mouse.cpp:169-200]()

## State Tracking

All three input classes offer ButtonStateTracker classes for tracking button state transitions:

```mermaid
stateDiagram-v2
    [*] --> UP
    UP --> PRESSED: Button pressed
    PRESSED --> HELD: Next frame with button still down
    HELD --> RELEASED: Button released
    RELEASED --> UP: Next frame
```

This pattern allows applications to detect when a button was just pressed or released in the current frame, which is useful for toggle actions or one-time triggers.

Sources: [Inc/GamePad.h:242-310](), [Inc/Keyboard.h:480-506](), [Inc/Mouse.h:96-130]()

## Platform Integration

### Win32 Desktop Integration

For Win32 desktop applications, the Keyboard and Mouse classes need to be integrated with the application's message pump:

```cpp
// In Windows procedure:
LRESULT CALLBACK WndProc(HWND hWnd, UINT message, WPARAM wParam, LPARAM lParam)
{
    switch (message)
    {
    case WM_ACTIVATE:
    case WM_ACTIVATEAPP:
        Keyboard::ProcessMessage(message, wParam, lParam);
        Mouse::ProcessMessage(message, wParam, lParam);
        break;

    // Keyboard messages
    case WM_KEYDOWN:
    case WM_SYSKEYDOWN:
    case WM_KEYUP:
    case WM_SYSKEYUP:
        Keyboard::ProcessMessage(message, wParam, lParam);
        break;

    // Mouse messages
    case WM_INPUT:
    case WM_MOUSEMOVE:
    case WM_LBUTTONDOWN:
    case WM_LBUTTONUP:
    case WM_RBUTTONDOWN:
    case WM_RBUTTONUP:
    case WM_MBUTTONDOWN:
    case WM_MBUTTONUP:
    case WM_MOUSEWHEEL:
    case WM_XBUTTONDOWN:
    case WM_XBUTTONUP:
    case WM_MOUSEHOVER:
        Mouse::ProcessMessage(message, wParam, lParam);
        break;
    }
    
    return DefWindowProc(hWnd, message, wParam, lParam);
}
```

Sources: [Src/Keyboard.cpp:465-483](), [Src/Mouse.cpp:1058-1088]()

### UWP/CoreWindow Integration

For Universal Windows Platform (UWP) applications, the Keyboard and Mouse classes need to be set up with the CoreWindow:

```cpp
// In your App class:
void App::SetWindow(CoreWindow^ window)
{
    // Setup the DirectXTK input devices
    auto keyboard = DirectX::Keyboard::Get();
    auto mouse = DirectX::Mouse::Get();
    
    keyboard->SetWindow(window);
    mouse->SetWindow(window);
}

// For DPI awareness in mouse coordinates
void App::OnDpiChanged(DisplayInformation^ sender, Object^ args)
{
    DirectX::Mouse::SetDpi(sender->LogicalDpi);
}
```

Sources: [Src/Mouse.cpp:525-536](), [Src/Keyboard.cpp:228-235]()

## Implementation Details

The Input System uses a PIMPL (Pointer to Implementation) pattern with platform-specific implementations selected at compile time through preprocessor definitions:

```mermaid
flowchart TD
    subgraph "Public API Classes"
        GamePadClass["GamePad"]
        KeyboardClass["Keyboard"]
        MouseClass["Mouse"]
    end
    
    subgraph "Implementation Classes"
        GamePadImpl["GamePad::Impl"]
        KeyboardImpl["Keyboard::Impl"]
        MouseImpl["Mouse::Impl"]
    end
    
    subgraph "Platform-Specific Implementations"
        GIGamePad["GameInput Implementation"]
        WGIGamePad["Windows.Gaming.Input Implementation"]
        XInputGamePad["XInput Implementation"]
        XboxGamePad["Xbox Implementation"]
        
        GIKeyboard["GameInput Implementation"]
        CoreWindowKeyboard["CoreWindow Implementation"]
        Win32Keyboard["Win32 Implementation"]
        
        GIMouse["GameInput Implementation"]
        CoreWindowMouse["CoreWindow Implementation"]
        Win32Mouse["Win32 Implementation"]
    end
    
    GamePadClass --> GamePadImpl
    KeyboardClass --> KeyboardImpl
    MouseClass --> MouseImpl
    
    GamePadImpl --> GIGamePad
    GamePadImpl --> WGIGamePad
    GamePadImpl --> XInputGamePad
    GamePadImpl --> XboxGamePad
    
    KeyboardImpl --> GIKeyboard
    KeyboardImpl --> CoreWindowKeyboard
    KeyboardImpl --> Win32Keyboard
    
    MouseImpl --> GIMouse
    MouseImpl --> CoreWindowMouse
    MouseImpl --> Win32Mouse
```

Each implementation provides the same functionality but with platform-specific code paths to interact with the underlying input APIs.

Sources: [Src/GamePad.cpp:95-419](), [Src/GamePad.cpp:434-858](), [Src/GamePad.cpp:866-2175](), [Src/Keyboard.cpp:65-210](), [Src/Keyboard.cpp:222-446](), [Src/Keyboard.cpp:458-599](), [Src/Mouse.cpp:58-368](), [Src/Mouse.cpp:523-1028](), [Src/Mouse.cpp:1054-2461]()

## Best Practices

1. **Use the Singleton Pattern**:
   ```cpp
   auto& gamepad = DirectX::GamePad::Get();
   auto& keyboard = DirectX::Keyboard::Get();
   auto& mouse = DirectX::Mouse::Get();
   ```

2. **State Tracking for UI Elements**:
   Use ButtonStateTracker classes to detect one-time button presses for UI navigation and menu selection.

3. **End Mouse Input Frames**:
   When using relative mouse mode, always call `mouse.EndOfInputFrame()` at the end of your frame to ensure proper delta calculation.

4. **Handle Device Disconnection**:
   Always check if input devices are connected before using their state:
   ```cpp
   GamePad::State state = gamepad.GetState(0);
   if (state.IsConnected())
   {
       // Process input
   }
   ```

5. **Support Multiple GamePad Players**:
   When working with multiple controllers, iterate through available players or use the most recently active controller:
   ```cpp
   // Get most recent controller
   GamePad::State state = gamepad.GetState(GamePad::c_MostRecent);
   
   // Or check all controllers
   for (int i = 0; i < GamePad::MAX_PLAYER_COUNT; ++i)
   {
       GamePad::State state = gamepad.GetState(i);
       if (state.IsConnected())
       {
           // Process input for player i
       }
   }
   ```

Sources: [Inc/GamePad.h:348-349](), [Inc/Keyboard.h:538-539](), [Inc/Mouse.h:179-180](), [Inc/GamePad.h:103-107]()

---

# Page: GamePad Input

# GamePad Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/Mouse.cpp
- Src/pch.h

</details>



The GamePad Input system provides a unified interface for accessing Xbox-compatible controller input across multiple Windows platforms and APIs. This system abstracts the underlying platform differences (XInput, GameInput, Windows.Gaming.Input, Xbox XDK) and presents a consistent API for reading controller state, capabilities, and managing vibration.

For keyboard input handling, see [Keyboard Input](#2.1.2). For mouse input handling, see [Mouse Input](#2.1.3).

## Architecture Overview

The GamePad system uses conditional compilation to select the appropriate underlying input API based on the target platform and available APIs. The implementation automatically chooses the best available API at compile time.

### Platform API Selection

```mermaid
flowchart TD
    Start["Platform Detection"] --> GameFamily{"WINAPI_FAMILY == WINAPI_FAMILY_GAMES"}
    Start --> GamingDesktop{"_GAMING_DESKTOP && _GRDK_EDITION >= 220600"}
    Start --> Win10{"_WIN32_WINNT >= 0x0A00 && !_GAMING_DESKTOP"}
    Start --> XboxOne{"_XBOX_ONE"}
    
    GameFamily -->|Yes| GameInput["GameInput API<br/>Modern Xbox/PC"]
    GamingDesktop -->|Yes| GameInput
    Win10 -->|Yes| WGI["Windows.Gaming.Input<br/>Windows 10+"]
    XboxOne -->|Yes| XboxXDK["Windows::Xbox::Input<br/>Xbox One XDK"]
    
    GameFamily -->|No| CheckOthers["Check Other Conditions"]
    GamingDesktop -->|No| CheckOthers
    Win10 -->|No| XInput["XInput API<br/>Legacy Win32"]
    XboxOne -->|No| XInput
    CheckOthers --> XInput
```

**Sources:** [Inc/GamePad.h:13-27](), [Src/GamePad.cpp:84-133]()

### Core Class Structure

```mermaid
classDiagram
    class GamePad {
        +GetState(player, deadZoneMode) State
        +GetCapabilities(player) Capabilities
        +SetVibration(player, motors) bool
        +Suspend() void
        +Resume() void
        +RegisterEvents() void
        +GetDevice(player) IGameInputDevice*
        -pImpl unique_ptr~Impl~
    }
    
    class State {
        +connected bool
        +packet uint64_t
        +buttons Buttons
        +dpad DPad
        +thumbSticks ThumbSticks
        +triggers Triggers
        +IsAPressed() bool
        +IsConnected() bool
    }
    
    class Buttons {
        +a bool
        +b bool
        +x bool
        +y bool
        +leftShoulder bool
        +rightShoulder bool
        +leftStick bool
        +rightStick bool
        +back/view bool
        +start/menu bool
    }
    
    class ButtonStateTracker {
        +Update(state) void
        +Reset() void
        +GetLastState() State
        -lastState State
    }
    
    class Capabilities {
        +connected bool
        +gamepadType Type
        +id platform_specific
        +vid uint16_t
        +pid uint16_t
    }
    
    GamePad --> State
    GamePad --> Capabilities
    State --> Buttons
    State --> DPad
    State --> ThumbSticks
    State --> Triggers
```

**Sources:** [Inc/GamePad.h:84-355](), [Src/GamePad.cpp:95-418]()

## Core API

### Singleton Access

The GamePad class follows the singleton pattern and is accessed through the static `Get()` method:

```cpp
GamePad& gamePad = GamePad::Get();
```

### Player Management

The system supports multiple controllers with platform-dependent limits:

| Platform | Max Controllers | Constant |
|----------|----------------|----------|
| XInput | 4 | `MAX_PLAYER_COUNT = 4` |
| GameInput, WGI, Xbox XDK | 8 | `MAX_PLAYER_COUNT = 8` |

Special player index values:
- `c_MostRecent = -1`: Access the most recently active controller
- `c_MergedInput = -2`: GameInput only, merges input from all controllers

**Sources:** [Inc/GamePad.h:97-107](), [Src/GamePad.cpp:178-191]()

### State Retrieval

```cpp
auto state = gamePad.GetState(player, deadZoneMode);
if (state.connected) {
    // Process controller input
    if (state.buttons.a) { /* A button pressed */ }
    float leftX = state.thumbSticks.leftX;  // -1.0 to 1.0
    float rightTrigger = state.triggers.right;  // 0.0 to 1.0
}
```

### Dead Zone Processing

The system provides three dead zone modes for analog stick input:

| Mode | Description |
|------|-------------|
| `DEAD_ZONE_INDEPENDENT_AXES` | Process X and Y axes independently |
| `DEAD_ZONE_CIRCULAR` | Use circular dead zone calculation |
| `DEAD_ZONE_NONE` | No dead zone processing |

The default Xbox One controller dead zone is `0.24f` as defined in `c_XboxOneThumbDeadZone`.

**Sources:** [Inc/GamePad.h:109-114](), [Src/GamePad.cpp:22-80]()

## Platform-Specific Implementations

### GameInput Implementation

Used on modern Xbox and PC platforms with GameInput service:

```mermaid
flowchart LR
    subgraph "GameInput Layer"
        GI["IGameInput Interface"]
        Device["IGameInputDevice"]
        Reading["IGameInputReading"]
        Callback["OnGameInputDevice"]
    end
    
    subgraph "GamePad::Impl"
        Token["mDeviceToken"]
        Devices["mInputDevices[MAX_PLAYER_COUNT]"]
        Recent["mMostRecentGamepad"]
    end
    
    GI --> Device
    Device --> Reading
    Reading --> State["GameInputGamepadState"]
    Callback --> Devices
    Token --> Callback
    Devices --> Recent
```

Key features:
- Automatic device enumeration and hotplug support
- Supports trigger vibration (impulse triggers)
- Uses `GameInputGamepadState` for raw input data
- Connection status tracked via device callbacks

**Sources:** [Src/GamePad.cpp:85-432]()

### Windows.Gaming.Input Implementation

Used on Windows 10+ UWP and desktop applications:

```mermaid
flowchart LR
    subgraph "WinRT Layer"
        Statics["IGamepadStatics"]
        WGIPad["IGamepad"]
        Events["GamepadAdded/Removed Events"]
        Controller["IGameController"]
    end
    
    subgraph "GamePad::Impl"
        Pads["mGamePad[MAX_PLAYER_COUNT]"]
        Tokens["mAddedToken/mRemovedToken"]
        Changed["mChanged Event"]
    end
    
    Statics --> WGIPad
    WGIPad --> Controller
    Events --> Tokens
    Tokens --> Changed
    Changed --> Pads
```

Key features:
- Event-driven device management
- User association support for multi-user scenarios
- Hardware vendor/product ID detection (Windows 10 Creators Update+)
- Integration with Windows user accounts

**Sources:** [Src/GamePad.cpp:434-858]()

### XInput Implementation

Traditional Win32 implementation using XInput API:

```mermaid
flowchart LR
    subgraph "XInput API"
        GetState["XInputGetState"]
        SetState["XInputSetState"]
        GetCaps["XInputGetCapabilities"]
    end
    
    subgraph "GamePad::Impl"
        Connected["mConnected[MAX_PLAYER_COUNT]"]
        LastPacket["mLastPacket[MAX_PLAYER_COUNT]"]
    end
    
    GetState --> Connected
    GetState --> LastPacket
    SetState --> Vibration["Vibration Control"]
    GetCaps --> Capabilities["Device Capabilities"]
```

Key features:
- Polling-based input (no automatic device detection)
- 4 controller maximum
- Basic vibration support (no trigger impulse)
- Packet-based change detection

**Sources:** [Src/GamePad.cpp:1291-1510]()

## Connection Management and Events

### Device Connection Tracking

Each implementation handles device connection differently:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected: Device plugged in
    Connected --> Disconnected: Device unplugged
    Connected --> Connected: Input received
    
    state Connected {
        [*] --> Reading
        Reading --> Processing: Valid packet
        Processing --> Reading: Next frame
        Processing --> MostRecent: Set as recent
    }
```

### Event Registration

For applications that need immediate notification of controller changes:

```cpp
// GameInput
HANDLE ctrlChanged = CreateEvent(nullptr, FALSE, FALSE, nullptr);
gamePad.RegisterEvents(ctrlChanged);

// Windows.Gaming.Input
HANDLE ctrlChanged = CreateEvent(nullptr, FALSE, FALSE, nullptr);
HANDLE userChanged = CreateEvent(nullptr, FALSE, FALSE, nullptr);
gamePad.RegisterEvents(ctrlChanged, userChanged);
```

**Sources:** [Src/GamePad.cpp:422-425](), [Src/GamePad.cpp:853-857]()

## Vibration and Haptic Feedback

The system supports controller vibration with platform-dependent capabilities:

| Platform | Left Motor | Right Motor | Left Trigger | Right Trigger |
|----------|------------|-------------|--------------|---------------|
| GameInput | ✓ | ✓ | ✓ | ✓ |
| WGI | ✓ | ✓ | ✓ | ✓ |
| XInput | ✓ | ✓ | ✗ | ✗ |
| Xbox XDK | ✓ | ✓ | ✓ | ✓ |

```cpp
// Set vibration (values 0.0 to 1.0)
bool success = gamePad.SetVibration(player, 
    0.5f,  // left motor
    0.3f,  // right motor  
    0.1f,  // left trigger (if supported)
    0.1f   // right trigger (if supported)
);
```

**Sources:** [Src/GamePad.cpp:271-295](), [Src/GamePad.cpp:662-686]()

## State Tracking and Input Handling

### Button State Tracking

The `ButtonStateTracker` class provides frame-to-frame button state change detection:

```cpp
GamePad::ButtonStateTracker tracker;

// Each frame:
auto state = gamePad.GetState(0);
tracker.Update(state);

// Check for button press events
if (tracker.a == GamePad::ButtonStateTracker::PRESSED) {
    // A button was just pressed this frame
}
```

The tracker supports four button states:
- `UP`: Button is not pressed
- `HELD`: Button is currently pressed and was pressed last frame
- `RELEASED`: Button was just released this frame
- `PRESSED`: Button was just pressed this frame

**Sources:** [Inc/GamePad.h:241-310](), [Src/GamePad.cpp:1567-1652]()

### Suspend and Resume Operations

For application lifecycle management:

```cpp
// On application suspend
gamePad.Suspend();  // Stops all vibration

// On application resume  
gamePad.Resume();   // Re-validates device connections
```

**Sources:** [Src/GamePad.cpp:297-322](), [Src/GamePad.cpp:688-700]()

---

# Page: Keyboard Input

# Keyboard Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/Mouse.cpp
- Src/pch.h

</details>



The Keyboard Input system in DirectXTK provides a simple, cross-platform way to handle keyboard input in DirectX 11 applications. This page documents the Keyboard class, its state representation, and platform-specific implementations. For other input methods, see GamePad Input and Mouse Input.

## Overview

The Keyboard input system is built around the `Keyboard` singleton class which provides access to the current state of all keyboard keys. The system supports three platform implementations:

1. **Win32 Desktop**: Uses window messages (WM_KEYDOWN, WM_KEYUP, etc.)
2. **Windows Store/UWP**: Uses Core Window events
3. **GameInput (Xbox/Gaming)**: Uses the GameInput API

```mermaid
classDiagram
    class Keyboard {
        +GetState() State
        +Reset() void
        +IsConnected() bool
        +ProcessMessage(UINT, WPARAM, LPARAM) void
        +SetWindow() void
        +Get() Keyboard&
    }

    class State {
        +bitfields for all keys
        +IsKeyDown(Keys) bool
        +IsKeyUp(Keys) bool
    }

    class KeyboardStateTracker {
        +State released
        +State pressed
        +State lastState
        +Update(State) void
        +Reset() void
        +IsKeyPressed(Keys) bool
        +IsKeyReleased(Keys) bool
    }

    class Impl {
        #State mState
        #Keyboard* mOwner
        +GetState(State&) void
        +Reset() void
        +IsConnected() bool
    }

    Keyboard *-- Impl : contains
    Keyboard --> State : returns
    KeyboardStateTracker --> State : tracks
```

Sources: [Inc/Keyboard.h:64-545](), [Src/Keyboard.cpp:486-599]()

## Keyboard Key Representation

The Keyboard system provides an enum `Keys` that defines all supported keyboard keys, and a `State` struct that efficiently represents the state of all keys using bit fields.

```mermaid
graph TD
    A["Application Code"] -->|"References"| B["Keyboard::Keys Enum"]
    A -->|"Gets"| C["Keyboard::State"]
    C -->|"Contains"| D["Bit fields for 256 keys"]
    C -->|"Provides"| E["IsKeyDown(Keys)"]
    C -->|"Provides"| F["IsKeyUp(Keys)"]
    
    G["KeyboardStateTracker"] -->|"Compares"| C
    G -->|"Provides"| H["IsKeyPressed(Keys)"]
    G -->|"Provides"| I["IsKeyReleased(Keys)"]
```

Sources: [Inc/Keyboard.h:77-257](), [Inc/Keyboard.h:259-478]()

## Platform-Specific Implementations

The Keyboard class has different implementations depending on the target platform, selected at compile time:

```mermaid
graph TD
    A["Keyboard Class"] --> B{"Platform?"}
    B -->|"Win32 Desktop"| C["Win32 Implementation"]
    B -->|"UWP/CoreWindow"| D["CoreWindow Implementation"]
    B -->|"Xbox/GameInput"| E["GameInput Implementation"]
    
    C -->|"Uses"| F["Window Messages<br>WM_KEYDOWN<br>WM_KEYUP<br>etc."]
    D -->|"Uses"| G["Windows.UI.Core<br>AcceleratorKeyEventArgs"]
    E -->|"Uses"| H["GameInput API<br>IGameInputDevice"]
```

Sources: [Src/Keyboard.cpp:52-602]()

## Using the Keyboard Class

### Basic State Querying

To check if keys are currently pressed:

```cpp
auto& kb = DirectX::Keyboard::Get();
DirectX::Keyboard::State state = kb.GetState();

if (state.IsKeyDown(DirectX::Keyboard::Keys::Space))
{
    // Space bar is currently pressed
}

if (state.A)
{
    // 'A' key is currently pressed (direct field access)
}
```

Sources: [Inc/Keyboard.h:453-473]()

### State Tracking

The `KeyboardStateTracker` helps detect when keys are first pressed or released:

```cpp
// Create a tracker (typically as a member variable)
DirectX::Keyboard::KeyboardStateTracker tracker;

// In your update loop:
DirectX::Keyboard::State state = DirectX::Keyboard::Get().GetState();
tracker.Update(state);

// Check for keys that were just pressed this frame
if (tracker.IsKeyPressed(DirectX::Keyboard::Keys::Enter))
{
    // Enter key was just pressed
}

// Check for keys that were just released this frame
if (tracker.IsKeyReleased(DirectX::Keyboard::Keys::Escape))
{
    // Escape key was just released
}
```

Sources: [Inc/Keyboard.h:480-506](), [Src/Keyboard.cpp:669-692]()

## Platform Integration

### Win32 Desktop Applications

For Win32 applications, you need to call the `ProcessMessage` method from your window procedure:

```cpp
LRESULT CALLBACK WndProc(HWND hWnd, UINT message, WPARAM wParam, LPARAM lParam)
{
    switch (message)
    {
    case WM_ACTIVATE:
    case WM_ACTIVATEAPP:
        Keyboard::ProcessMessage(message, wParam, lParam);
        break;

    case WM_KEYDOWN:
    case WM_SYSKEYDOWN:
    case WM_KEYUP:
    case WM_SYSKEYUP:
        Keyboard::ProcessMessage(message, wParam, lParam);
        break;
    }
    
    // ...rest of window procedure...
}
```

Sources: [Src/Keyboard.cpp:537-599](), [Inc/Keyboard.h:534]()

### UWP/Windows Store Applications

For UWP applications, set the CoreWindow in your app initialization:

```cpp
void App::SetWindow(CoreWindow^ window)
{
    Keyboard::Get().SetWindow(window);
}
```

Sources: [Inc/Keyboard.h:517-532](), [Src/Keyboard.cpp:293-324]()

### GameInput Implementation (Xbox)

For platforms using GameInput, the system automatically registers with the GameInput service to receive keyboard events.

Sources: [Src/Keyboard.cpp:81-104]()

## Input Flow Sequence

Here's how the keyboard input flows through the system:

```mermaid
sequenceDiagram
    participant App as Application
    participant Kbd as Keyboard
    participant Impl as Platform Implementation
    participant Tracker as KeyboardStateTracker
    
    alt Win32
        App->>Kbd: ProcessMessage(WM_KEYDOWN, wParam, lParam)
        Kbd->>Impl: Update internal state
    else UWP/CoreWindow
        Note over App,Impl: CoreWindow events update state automatically
    else GameInput
        Note over App,Impl: GameInput API updates state when polled
    end
    
    App->>Kbd: GetState()
    Kbd->>Impl: Get current state
    Impl-->>Kbd: Return state
    Kbd-->>App: Return state
    
    App->>Tracker: Update(state)
    Tracker->>Tracker: Compare with lastState
    Tracker->>Tracker: Update pressed/released flags
    
    App->>Tracker: IsKeyPressed(Keys::Space)
    Tracker-->>App: true/false based on transition
```

Sources: [Src/Keyboard.cpp:636-641](), [Src/Keyboard.cpp:669-687]()

## Implementation Details

### State Storage

The `State` struct stores the state of 256 possible key codes in a compact bit-packed format. Each key is represented by a single bit indicating whether it's pressed (1) or released (0).

Sources: [Inc/Keyboard.h:259-478](), [Src/Keyboard.cpp:19]()

### Modifier Keys

The system correctly distinguishes between left and right modifier keys (Shift, Ctrl, Alt), handling them as separate keys:

```cpp
// Check for left and right shift keys individually
if (state.LeftShift && !state.RightShift)
{
    // Only left shift is pressed
}
```

Sources: [Inc/Keyboard.h:201-206]()

### Reset on Focus Change

The keyboard state is automatically reset when the application loses or gains focus to prevent "stuck" keys:

```cpp
case WM_ACTIVATE:
case WM_ACTIVATEAPP:
    pImpl->Reset();
    return;
```

Sources: [Src/Keyboard.cpp:544-551]()

## Feature Detection

The `IsConnected()` method can be used to detect if a keyboard is available:

```cpp
if (DirectX::Keyboard::Get().IsConnected())
{
    // Keyboard is connected
}
```

Sources: [Inc/Keyboard.h:515](), [Src/Keyboard.cpp:522-525](), [Src/Keyboard.cpp:273-290](), [Src/Keyboard.cpp:170-173]()

---

# Page: Mouse Input

# Mouse Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/Mouse.cpp
- Src/pch.h

</details>



This page documents the Mouse class in DirectXTK, which provides a straightforward interface for handling mouse input across different Windows platforms. The Mouse class manages mouse state including button presses, cursor position, and scroll wheel movement, while handling platform-specific details behind a consistent API.

For keyboard input, see [Keyboard Input](#3.2), and for gamepad input, see [GamePad Input](#3.1).

## Overview

The Mouse class provides an abstraction layer over platform-specific mouse input systems, allowing you to:
- Track mouse button states (left, right, middle, and extended buttons)
- Monitor cursor position in both absolute and relative modes
- Track scroll wheel movement
- Control cursor visibility
- Detect when the mouse is connected or disconnected

```mermaid
graph TD
    A["Application"] --> B["Mouse"]
    B --> C["Mouse::Impl"]
    C --> D1["Win32 Desktop Implementation<br>WM_ message handling"]
    C --> D2["UWP Implementation<br>CoreWindow events"]
    C --> D3["GameInput Implementation<br>Xbox/GDK platforms"]
    
    B --> E["Mouse::State"]
    E --> E1["leftButton, rightButton, etc."]
    E --> E2["x, y coordinates"]
    E --> E3["scrollWheelValue"]
    
    B --> F["Mode enum"]
    F --> F1["MODE_ABSOLUTE"]
    F --> F2["MODE_RELATIVE"]
    
    C --> G["Mouse::ButtonStateTracker"]
    G --> H["UP, HELD, RELEASED, PRESSED"]
```

Sources: [Inc/Mouse.h:64-186](), [Src/Mouse.cpp:58-371](), [Src/Mouse.cpp:544-1032](), [Src/Mouse.cpp:1090-1357]()

## Mouse Modes

The Mouse class supports two operating modes:

| Mode | Description | Best For |
|------|-------------|----------|
| `MODE_ABSOLUTE` | Reports cursor position relative to window origin (0,0) | UI, point-and-click interactions |
| `MODE_RELATIVE` | Reports movement deltas rather than absolute position | First-person cameras, look controls |

The mode can be changed at runtime using the `SetMode()` method:

```cpp
// Switch to relative mode (for camera control)
mouse->SetMode(DirectX::Mouse::MODE_RELATIVE);

// Later, switch back to absolute mode (for UI)
mouse->SetMode(DirectX::Mouse::MODE_ABSOLUTE);
```

When in relative mode, the cursor is hidden and constrained to the window, which is typical behavior for games that use mouse look controls.

Sources: [Inc/Mouse.h:77-81](), [Src/Mouse.cpp:211-243]()

## Mouse State

The `Mouse::State` structure contains the current state of the mouse, which can be retrieved with the `GetState()` method.

```mermaid
classDiagram
    class "Mouse::State" {
        bool leftButton
        bool middleButton
        bool rightButton
        bool xButton1
        bool xButton2
        int x
        int y
        int scrollWheelValue
        Mode positionMode
    }
```

Example usage:

```cpp
// Get the current state
Mouse::State state = mouse->GetState();

// Check button states
if (state.leftButton) {
    // Left button is pressed
}

// Get cursor position
int cursorX = state.x;
int cursorY = state.y;

// Check scroll wheel
int scrollDelta = state.scrollWheelValue;
```

The scroll wheel value accumulates until reset with `ResetScrollWheelValue()`.

Sources: [Inc/Mouse.h:83-94](), [Src/Mouse.cpp:144-199]()

## Button State Tracking

The `ButtonStateTracker` class provides transition detection for mouse buttons, allowing you to easily detect when buttons are pressed or released.

```mermaid
classDiagram
    class "Mouse::ButtonStateTracker" {
        enum ButtonState
        ButtonState leftButton
        ButtonState middleButton
        ButtonState rightButton
        ButtonState xButton1
        ButtonState xButton2
        void Update(const State&)
        void Reset()
        State GetLastState()
    }
    
    class "ButtonState" {
        <<enumeration>>
        UP
        HELD
        RELEASED
        PRESSED
    }
    
    "Mouse::ButtonStateTracker" --> "ButtonState"
```

Button states can be:
- `UP`: Button is not pressed
- `HELD`: Button is being held down
- `RELEASED`: Button was just released this frame
- `PRESSED`: Button was just pressed this frame

Example usage:

```cpp
// Create tracker
Mouse::ButtonStateTracker tracker;

// In game loop:
Mouse::State state = mouse->GetState();
tracker.Update(state);

// Check for button press events
if (tracker.leftButton == Mouse::ButtonStateTracker::PRESSED) {
    // Left button was just pressed
}

// Check for button release events
if (tracker.rightButton == Mouse::ButtonStateTracker::RELEASED) {
    // Right button was just released
}
```

Sources: [Inc/Mouse.h:96-130](), [Src/Mouse.cpp:668-692]()

## Platform Integration

### Win32 Desktop Applications

For Win32 desktop applications, you need to:
1. Create a Mouse instance
2. Set the window handle
3. Forward window messages to the Mouse processor

Setup:

```cpp
// Create the mouse instance
m_mouse = std::make_unique<Mouse>();
m_mouse->SetWindow(hWnd);
```

In your window procedure:

```cpp
LRESULT CALLBACK WndProc(HWND hWnd, UINT message, WPARAM wParam, LPARAM lParam)
{
    switch (message)
    {
    case WM_ACTIVATE:
    case WM_ACTIVATEAPP:
    case WM_INPUT:
    case WM_MOUSEMOVE:
    case WM_LBUTTONDOWN:
    case WM_LBUTTONUP:
    case WM_RBUTTONDOWN:
    case WM_RBUTTONUP:
    case WM_MBUTTONDOWN:
    case WM_MBUTTONUP:
    case WM_MOUSEWHEEL:
    case WM_XBUTTONDOWN:
    case WM_XBUTTONUP:
    case WM_MOUSEHOVER:
        Mouse::ProcessMessage(message, wParam, lParam);
        break;
    
    // ... other message handling
    }
}
```

Sources: [Src/Mouse.cpp:1054-1088](), [Src/Mouse.cpp:374-498]()

### UWP/Windows Store Applications

For UWP apps:
1. Create a Mouse instance
2. Set the CoreWindow in your app initialization

```cpp
// In your app's SetWindow method
void App::SetWindow(CoreWindow^ window)
{
    m_mouse->SetWindow(window);
}

// For DPI changes (important for correct scaling)
void App::OnDpiChanged(DisplayInformation^ sender, Object^ args)
{
    m_mouse->SetDpi(sender->LogicalDpi);
}
```

Sources: [Src/Mouse.cpp:518-537](), [Src/Mouse.cpp:760-781]()

### Xbox/GDK Applications

For Xbox or GDK platforms, the Mouse class uses the GameInput API:

```cpp
// Create mouse instance (GameInput is initialized automatically)
m_mouse = std::make_unique<Mouse>();

// Set resolution scale if needed (Xbox specific)
#ifdef _GAMING_XBOX
Mouse::SetResolution(scale);
#endif

// For Win32 + GameInput platforms, still forward these messages:
// WM_ACTIVATE, WM_ACTIVATEAPP, WM_MOUSEMOVE, WM_LBUTTONDOWN,
// WM_LBUTTONUP, WM_RBUTTONDOWN, WM_RBUTTONUP, WM_MBUTTONDOWN,
// WM_MBUTTONUP, WM_MOUSEWHEEL, WM_XBUTTONDOWN, WM_XBUTTONUP
Mouse::ProcessMessage(message, wParam, lParam);
```

The GameInput implementation automatically handles device connection/disconnection and provides relative movement tracking without requiring Win32 message processing for movement.

Sources: [Src/Mouse.cpp:20-95](), [Src/Mouse.cpp:374-498](), [Src/Mouse.cpp:500-515]()

## Managing Relative Mode

When using relative mode (commonly used for first-person camera control), it's important to:

1. Switch to relative mode when appropriate
2. Call `EndOfInputFrame()` at the end of each frame to properly reset relative movement
3. Switch back to absolute mode when showing UI or menus

```cpp
// Start of game/camera control section
mouse->SetMode(Mouse::MODE_RELATIVE);

// Game loop
while (running)
{
    // Get the mouse state
    Mouse::State mouseState = mouse->GetState();
    
    // Use relative movement
    if (mouseState.positionMode == Mouse::MODE_RELATIVE)
    {
        cameraYaw += mouseState.x * rotationSpeed;
        cameraPitch += mouseState.y * rotationSpeed;
    }
    
    // Render frame...
    
    // Important: reset the relative position accumulation
    mouse->EndOfInputFrame();
}

// When showing a menu/UI
mouse->SetMode(Mouse::MODE_ABSOLUTE);
```

The `EndOfInputFrame()` method is crucial for proper handling of relative movement, as it resets the accumulated movement for the next frame.

Sources: [Inc/Mouse.h:142](), [Src/Mouse.cpp:199-254]()

## Cursor Visibility

The Mouse class provides methods to control cursor visibility:

```cpp
// Check if cursor is visible
bool isVisible = mouse->IsVisible();

// Show or hide cursor (in absolute mode)
mouse->SetVisible(true);  // Show cursor
mouse->SetVisible(false); // Hide cursor
```

Note that in relative mode, the cursor is automatically hidden, and the `SetVisible()` method has no effect.

Sources: [Inc/Mouse.h:148-149](), [Src/Mouse.cpp:1214-1269]()

## Singleton Access

The Mouse class provides a singleton accessor method:

```cpp
// Access the global Mouse instance
Mouse& mouse = Mouse::Get();
```

This is useful for global access to mouse input from anywhere in your code.

Sources: [Inc/Mouse.h:179](), [Src/Mouse.cpp:1358-1366]()

## Implementation Details

The Mouse class uses the PIMPL (Pointer to Implementation) idiom to hide platform-specific details. The `Impl` class handles:

```mermaid
graph TD
    A["Mouse"] --> B["Mouse::Impl"]
    B --> C1["State Tracking"]
    B --> C2["Platform Detection"]
    B --> C3["Mode Management"]
    
    B --> D["Platform-specific Implementations"]
    D --> D1["Win32: Uses WM_ messages"]
    D --> D2["UWP: Uses CoreWindow events"]
    D --> D3["GDK: Uses GameInput API"]
    
    C3 --> E1["Absolute Mode"]
    C3 --> E2["Relative Mode"]
    E2 --> F1["Captures cursor in window"]
    E2 --> F2["Hides cursor"]
    E2 --> F3["Tracks movement deltas"]
```

Different implementations are selected based on platform-specific preprocessor definitions:
- `USING_GAMEINPUT`: For Game Development Kit platforms
- `USING_COREWINDOW`: For UWP/Windows Store apps
- Default Win32 implementation for desktop applications

Sources: [Src/Mouse.cpp:57-368](), [Src/Mouse.cpp:544-1032](), [Src/Mouse.cpp:1090-1357]()

---

# Page: Texture Loading System

# Texture Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/DDSTextureLoader.h
- Inc/DirectXHelpers.h
- Inc/ScreenGrab.h
- Inc/WICTextureLoader.h
- Inc/XboxDDSTextureLoader.h
- Src/DDSTextureLoader.cpp
- Src/GraphicsMemory.cpp
- Src/LoaderHelpers.h
- Src/PlatformHelpers.h
- Src/ScreenGrab.cpp
- Src/WICTextureLoader.cpp
- Src/XboxDDSTextureLoader.cpp

</details>



The Texture Loading System provides comprehensive functionality for loading and saving texture data in DirectXTK. This system supports multiple image formats through two primary pathways: WIC (Windows Imaging Component) for standard image formats, and DDS (DirectDraw Surface) for optimized texture files. The system handles format conversion, mipmap generation, platform-specific optimizations, and provides both simple and advanced loading interfaces.

For information about texture usage in rendering, see [Effects System](#3.2). For texture creation and manipulation utilities, see [Common States and Helper Functions](#4.3).

## System Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        WICAPI["WIC Texture Loader API<br/>CreateWICTextureFromFile<br/>CreateWICTextureFromMemory"]
        DDSAPI["DDS Texture Loader API<br/>CreateDDSTextureFromFile<br/>CreateDDSTextureFromMemory"]
        XBOXAPI["Xbox DDS Loader API<br/>CreateDDSTextureFromMemory<br/>FreeDDSTextureMemory"]
        GRABAPI["Screen Grab API<br/>SaveDDSTextureToFile<br/>SaveWICTextureToFile"]
    end

    subgraph "Core Implementation"
        WICCORE["WICTextureLoader.cpp<br/>CreateTextureFromWIC<br/>WICToDXGI translation"]
        DDSCORE["DDSTextureLoader.cpp<br/>CreateTextureFromDDS<br/>FillInitData"]
        XBOXCORE["XboxDDSTextureLoader.cpp<br/>CreateD3DResources<br/>Placement APIs"]
        GRABCORE["ScreenGrab.cpp<br/>CaptureTexture<br/>Format conversion"]
    end

    subgraph "Helper Systems"
        HELPERS["LoaderHelpers.h<br/>BitsPerPixel<br/>GetSurfaceInfo<br/>Format utilities"]
        PLATFORM["PlatformHelpers.h<br/>File I/O<br/>Debug utilities"]
    end

    subgraph "External Dependencies"
        WIC["Windows Imaging Component<br/>IWICImagingFactory<br/>Format conversion"]
        D3D11["Direct3D 11<br/>ID3D11Device<br/>ID3D11Texture2D"]
        XBOX["Xbox APIs<br/>CreatePlacementTexture2D<br/>XMemAlloc"]
    end

    WICAPI --> WICCORE
    DDSAPI --> DDSCORE
    XBOXAPI --> XBOXCORE
    GRABAPI --> GRABCORE

    WICCORE --> HELPERS
    DDSCORE --> HELPERS
    XBOXCORE --> HELPERS
    GRABCORE --> HELPERS

    WICCORE --> WIC
    DDSCORE --> D3D11
    XBOXCORE --> XBOX
    GRABCORE --> WIC

    HELPERS --> PLATFORM
```

Sources: [Src/WICTextureLoader.cpp:1-50](), [Src/DDSTextureLoader.cpp:1-50](), [Src/XboxDDSTextureLoader.cpp:1-50](), [Src/ScreenGrab.cpp:1-50](), [Src/LoaderHelpers.h:1-50]()

## Texture Loading Workflow

```mermaid
flowchart TD
    START["Input: File Path or Memory Buffer"]
    
    subgraph "Format Detection"
        DETECT["File Extension or Magic Number Check"]
        WICDEC["WIC Formats<br/>.png .jpg .bmp .tiff etc"]
        DDSDEC["DDS Format<br/>DDS magic number"]
        XBOXDEC["Xbox DDS<br/>XBOX fourCC"]
    end

    subgraph "WIC Processing"
        WICFACTORY["GetWIC()<br/>IWICImagingFactory"]
        WICDECODE["IWICBitmapDecoder<br/>GetFrame(0)"]
        WICFORMAT["WICToDXGI()<br/>Format translation"]
        WICRESIZE["IWICBitmapScaler<br/>Optional resize"]
        WICCONVERT["IWICFormatConverter<br/>Pixel format conversion"]
    end

    subgraph "DDS Processing"
        DDSHEADER["LoadTextureDataFromMemory<br/>Parse DDS_HEADER"]
        DDSFORMAT["GetDXGIFormat()<br/>Format validation"]
        DDSINIT["FillInitData()<br/>Setup subresources"]
    end

    subgraph "Xbox DDS Processing"
        XBOXHEADER["Parse DDS_HEADER_XBOX<br/>Extended header"]
        XBOXMEM["XMemAlloc<br/>Graphics memory allocation"]
        XBOXPLACE["CreatePlacementTexture2D<br/>Direct memory placement"]
    end

    subgraph "D3D11 Resource Creation"
        CREATETEX["CreateTexture2D<br/>ID3D11Texture2D"]
        CREATESRV["CreateShaderResourceView<br/>ID3D11ShaderResourceView"]
        AUTOMIP["GenerateMips()<br/>Optional mipmap generation"]
    end

    START --> DETECT
    DETECT --> WICDEC
    DETECT --> DDSDEC
    DETECT --> XBOXDEC

    WICDEC --> WICFACTORY
    WICFACTORY --> WICDECODE
    WICDECODE --> WICFORMAT
    WICFORMAT --> WICRESIZE
    WICRESIZE --> WICCONVERT
    WICCONVERT --> CREATETEX

    DDSDEC --> DDSHEADER
    DDSHEADER --> DDSFORMAT
    DDSFORMAT --> DDSINIT
    DDSINIT --> CREATETEX

    XBOXDEC --> XBOXHEADER
    XBOXHEADER --> XBOXMEM
    XBOXMEM --> XBOXPLACE

    CREATETEX --> CREATESRV
    CREATESRV --> AUTOMIP
```

Sources: [Src/WICTextureLoader.cpp:269-728](), [Src/DDSTextureLoader.cpp:375-500](), [Src/XboxDDSTextureLoader.cpp:183-390]()

## WIC Texture Loader

The WIC Texture Loader handles standard image formats through the Windows Imaging Component. It provides the most comprehensive format support for common image types.

### Core Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `CreateWICTextureFromFile` | Load texture from file | Device, filename, optional max size |
| `CreateWICTextureFromMemory` | Load texture from memory buffer | Device, data buffer, size |
| `CreateWICTextureFromFileEx` | Extended file loading | Additional usage/bind flags, load flags |
| `CreateWICTextureFromMemoryEx` | Extended memory loading | Full control over texture creation |

### Format Translation System

```mermaid
graph LR
    subgraph "WIC Pixel Formats"
        WIC32RGBA["GUID_WICPixelFormat32bppRGBA"]
        WIC32BGRA["GUID_WICPixelFormat32bppBGRA"]
        WIC64RGBA["GUID_WICPixelFormat64bppRGBA"]
        WIC8GRAY["GUID_WICPixelFormat8bppGray"]
    end

    subgraph "DXGI Formats"
        DXGI_R8G8B8A8["DXGI_FORMAT_R8G8B8A8_UNORM"]
        DXGI_B8G8R8A8["DXGI_FORMAT_B8G8R8A8_UNORM"]
        DXGI_R16G16B16A16["DXGI_FORMAT_R16G16B16A16_UNORM"]
        DXGI_R8["DXGI_FORMAT_R8_UNORM"]
    end

    subgraph "Translation Tables"
        WICTRANSLATE["g_WICFormats[]<br/>Direct mappings"]
        WICCONVERT["g_WICConvert[]<br/>Conversion mappings"]
    end

    WIC32RGBA --> WICTRANSLATE
    WIC32BGRA --> WICTRANSLATE
    WIC64RGBA --> WICTRANSLATE
    WIC8GRAY --> WICTRANSLATE

    WICTRANSLATE --> DXGI_R8G8B8A8
    WICTRANSLATE --> DXGI_B8G8R8A8
    WICTRANSLATE --> DXGI_R16G16B16A16
    WICTRANSLATE --> DXGI_R8

    WICCONVERT --> WICTRANSLATE
```

The `WICToDXGI` function maps WIC pixel formats to DXGI formats using lookup tables defined at [Src/WICTextureLoader.cpp:53-76]() and [Src/WICTextureLoader.cpp:91-147]().

### Load Flags

The `WIC_LOADER_FLAGS` enumeration provides fine-grained control over loading behavior:

- `WIC_LOADER_FORCE_SRGB`: Convert linear formats to sRGB
- `WIC_LOADER_IGNORE_SRGB`: Ignore embedded sRGB information  
- `WIC_LOADER_FIT_POW2`: Resize to power-of-2 dimensions
- `WIC_LOADER_MAKE_SQUARE`: Force square aspect ratio
- `WIC_LOADER_FORCE_RGBA32`: Convert all formats to 32-bit RGBA

Sources: [Inc/WICTextureLoader.h:62-71](), [Src/WICTextureLoader.cpp:222-237](), [Src/WICTextureLoader.cpp:427-432]()

## DDS Texture Loader

The DDS Texture Loader specializes in loading DirectDraw Surface files, which are the preferred format for optimized texture data in DirectX applications.

### DDS Format Support

```mermaid
graph TB
    subgraph "DDS Header Types"
        LEGACY["Legacy DDS Header<br/>DDS_HEADER only"]
        DX10["DX10 Extended Header<br/>DDS_HEADER + DDS_HEADER_DXT10"]
    end

    subgraph "Resource Dimensions"
        TEX1D["D3D11_RESOURCE_DIMENSION_TEXTURE1D<br/>1D Textures"]
        TEX2D["D3D11_RESOURCE_DIMENSION_TEXTURE2D<br/>2D Textures, Arrays, Cubemaps"]
        TEX3D["D3D11_RESOURCE_DIMENSION_TEXTURE3D<br/>Volume Textures"]
    end

    subgraph "Format Categories"
        COMPRESSED["Block Compressed<br/>BC1, BC2, BC3, BC4, BC5, BC6H, BC7"]
        UNCOMPRESSED["Uncompressed<br/>R8G8B8A8, R16G16B16A16, R32G32B32A32"]
        VIDEO["Video Formats<br/>NV12, YUY2, P010"]
    end

    LEGACY --> TEX2D
    DX10 --> TEX1D
    DX10 --> TEX2D
    DX10 --> TEX3D

    TEX1D --> UNCOMPRESSED
    TEX2D --> COMPRESSED
    TEX2D --> UNCOMPRESSED
    TEX2D --> VIDEO
    TEX3D --> UNCOMPRESSED
```

### Key Processing Functions

The `CreateTextureFromDDS` function coordinates the entire DDS loading process:

1. **Header Validation**: Verify DDS magic number and header integrity
2. **Format Resolution**: Map legacy fourCC codes or DX10 formats to DXGI
3. **Resource Creation**: Call `CreateD3DResources` with appropriate parameters
4. **Mipmap Handling**: Support auto-generation or pre-authored mipmap chains

The `FillInitData` function at [Src/DDSTextureLoader.cpp:37-131]() calculates subresource layouts and validates texture dimensions against hardware limits.

Sources: [Src/DDSTextureLoader.cpp:375-620](), [Src/DDSTextureLoader.cpp:134-372](), [Inc/DDSTextureLoader.h:63-69]()

## Xbox DDS Texture Loader

The Xbox DDS Texture Loader provides platform-specific optimizations for Xbox One development, utilizing placement APIs for optimal memory management.

### Xbox-Specific Features

| Component | Function | Purpose |
|-----------|----------|---------|
| `DDS_HEADER_XBOX` | Extended header | Xbox-specific metadata including tile mode |
| `CreatePlacementTexture2D` | Direct placement | Bypass standard allocation, use pre-allocated memory |
| `XMemAlloc` | Graphics memory allocation | Xbox-optimized memory allocation with specific attributes |
| `FreeDDSTextureMemory` | Memory cleanup | Release graphics memory allocated for textures |

### Memory Management

```mermaid
graph TD
    subgraph "Xbox Memory Allocation"
        XMEMATTRIB["c_XMemAllocAttributes<br/>XALLOC_MEMTYPE_GRAPHICS_WRITECOMBINE_GPU_READONLY"]
        XMEMALLOC["XMemAlloc()<br/>Allocate graphics memory"]
        GRFXMEM["Graphics Memory Buffer<br/>GPU-optimized allocation"]
    end

    subgraph "Placement Resource Creation"
        PARSEHEADER["Parse DDS_HEADER_XBOX<br/>Extract tileMode and format"]
        PLACEMENT["CreatePlacementTexture2D<br/>Direct memory placement"]
        RESOURCE["ID3D11Texture2D<br/>Zero-copy texture resource"]
    end

    XMEMATTRIB --> XMEMALLOC
    XMEMALLOC --> GRFXMEM
    PARSEHEADER --> PLACEMENT
    GRFXMEM --> PLACEMENT
    PLACEMENT --> RESOURCE
```

The Xbox loader requires DDS files with the `XBOX` fourCC identifier and uses memory attributes defined at [Src/XboxDDSTextureLoader.cpp:36-41]() for optimal GPU performance.

Sources: [Src/XboxDDSTextureLoader.cpp:183-390](), [Src/XboxDDSTextureLoader.cpp:44-149](), [Inc/XboxDDSTextureLoader.h:67-89]()

## Helper Utilities

The `LoaderHelpers` namespace provides essential utility functions used across all texture loading components.

### Format Utilities

```mermaid
graph LR
    subgraph "Format Analysis"
        BPP["BitsPerPixel()<br/>Calculate format bit depth"]
        COMPRESSED["IsCompressed()<br/>Detect block compression"]
        SURFACE["GetSurfaceInfo()<br/>Calculate texture metrics"]
    end

    subgraph "Format Conversion"
        SRGB["MakeSRGB()<br/>Convert to sRGB variant"]
        LINEAR["MakeLinear()<br/>Remove sRGB encoding"]
        TYPELESS["EnsureNotTypeless()<br/>Resolve typeless formats"]
    end

    subgraph "Data Loading"
        MEMORY["LoadTextureDataFromMemory()<br/>Parse DDS from buffer"]
        FILE["LoadTextureDataFromFile()<br/>Load DDS from disk"]
    end

    BPP --> SURFACE
    COMPRESSED --> SURFACE
    SRGB --> TYPELESS
    LINEAR --> TYPELESS
    MEMORY --> BPP
    FILE --> BPP
```

### Critical Helper Functions

- **`BitsPerPixel`**: Returns the bit depth for any DXGI format, essential for memory calculations
- **`GetSurfaceInfo`**: Calculates row pitch, slice pitch, and row count for texture surfaces
- **`MakeSRGB/MakeLinear`**: Handle sRGB color space conversions
- **`LoadTextureDataFromFile/Memory`**: Parse DDS headers and extract texture data

Sources: [Src/LoaderHelpers.h:27-191](), [Src/LoaderHelpers.h:194-253](), [Src/LoaderHelpers.h:318-493]()

## Screen Capture and Saving

The Screen Grab functionality provides the reverse operation of texture loading, capturing existing textures and saving them to files.

### Capture Process

```mermaid
flowchart TD
    SOURCE["ID3D11Resource<br/>Source texture"]
    CAPTURE["CaptureTexture()<br/>Create staging texture"]
    
    subgraph "Format Processing"
        MSAA["MSAA Resolution<br/>ResolveSubresource()"]
        STAGING["Staging Texture<br/>CPU_ACCESS_READ"]
        MAP["Map() Texture<br/>Access pixel data"]
    end

    subgraph "Output Formats"
        DDS["SaveDDSTextureToFile()<br/>Native DDS format"]
        WIC["SaveWICTextureToFile()<br/>PNG, JPEG, BMP, TIFF"]
    end

    subgraph "Format Conversion"
        METADATA["Metadata Embedding<br/>sRGB, software tags"]
        PIXELCONV["Pixel Format Conversion<br/>Remove alpha, change bit depth"]
    end

    SOURCE --> CAPTURE
    CAPTURE --> MSAA
    MSAA --> STAGING
    STAGING --> MAP
    MAP --> DDS
    MAP --> WIC
    WIC --> METADATA
    WIC --> PIXELCONV
```

The `CaptureTexture` function at [Src/ScreenGrab.cpp:40-167]() handles MSAA resolution and creates appropriate staging textures for CPU access.

Sources: [Src/ScreenGrab.cpp:173-333](), [Src/ScreenGrab.cpp:349-682](), [Inc/ScreenGrab.h:59-73]()

---

# Page: Audio System

# Audio System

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
- Audio/WAVFileReader.cpp
- Audio/WAVFileReader.h
- Audio/WaveBank.cpp
- Audio/WaveBankReader.cpp
- Audio/WaveBankReader.h
- Inc/Audio.h

</details>



The DirectXTK Audio System provides high-level audio playback capabilities for DirectX applications, built on top of XAudio2. It simplifies common audio tasks such as playing sound effects, streaming audio, managing 3D positional audio, and creating reusable wave banks. This page documents the architecture and usage of the audio system components.

For information about the Input System, see [Input System](#3). For information about Graphics and rendering capabilities, see [Graphics System](#2).

## Overview

The DirectXTK Audio System abstracts the complexity of XAudio2 while providing access to its powerful features. The system handles voice management, 3D audio positioning, environmental effects, and efficient audio resource management.

```mermaid
graph TD
    subgraph "Audio Engine Core"
        AudioEngine["AudioEngine"]
        AudioEngine --> MasterVoice["Master Voice"]
        AudioEngine --> ReverbVoice["Reverb Voice"]
        AudioEngine --> VoicePool["Voice Pool"]
    end
    
    subgraph "Audio Resources"
        SoundEffect["SoundEffect"]
        WaveBank["WaveBank"]
        SoundEffect --> WaveData["Wave Data"]
        WaveBank --> BankData["Bank Data"]
    end
    
    subgraph "Audio Instances"
        SoundEffectInstance["SoundEffectInstance"]
        SoundStreamInstance["SoundStreamInstance"]
        DynamicSoundEffectInstance["DynamicSoundEffectInstance"]
    end
    
    AudioEngine --> SoundEffect
    AudioEngine --> WaveBank
    SoundEffect --> SoundEffectInstance
    WaveBank --> SoundEffectInstance
    WaveBank --> SoundStreamInstance
    AudioEngine --> DynamicSoundEffectInstance
    
    subgraph "Utilities"
        XWBTool["XWBTool"]
        WAVFiles["WAV Files"]
        XWBTool --> WaveBank
        WAVFiles --> XWBTool
    end
```

*Audio System Components and Relationships*

Sources: [Inc/Audio.h:1-346](), [Audio/AudioEngine.cpp:1-707]()

## Core Components

### AudioEngine

The `AudioEngine` class is the foundation of the audio system. It wraps the XAudio2 interface and provides high-level functionality for audio playback and management.

Key responsibilities:
- Initializing and managing the XAudio2 engine
- Creating and managing voice pools
- Supporting 3D positional audio with X3DAudio
- Managing environmental reverb effects
- Handling critical audio errors and device changes

```mermaid
classDiagram
    class AudioEngine {
        +AudioEngine(flags, wfx, deviceId, category)
        +Update() bool
        +Reset(wfx, deviceId) bool
        +Suspend() void
        +Resume() void
        +SetMasterVolume(volume) void
        +SetReverb(reverb) void
        +TrimVoicePool() void
        +AllocateVoice(wfx, flags, oneshot, voice*) void
        +RegisterNotify(notify, usesUpdate) void
        -Impl* pImpl
    }
    
    class IVoiceNotify {
        <<interface>>
        +OnBufferEnd() void
        +OnCriticalError() void
        +OnReset() void
        +OnUpdate() void
        +OnDestroyEngine() void
        +OnTrim() void
        +GatherStatistics(stats) void
        +OnDestroyParent() void
    }
    
    AudioEngine --> IVoiceNotify
    
    class AUDIO_ENGINE_FLAGS {
        <<enumeration>>
        AudioEngine_Default
        AudioEngine_EnvironmentalReverb
        AudioEngine_ReverbUseFilters
        AudioEngine_UseMasteringLimiter
        AudioEngine_DisableLFERedirect
        AudioEngine_DisableDopplerEffect
        AudioEngine_Debug
    }
    
    class AUDIO_ENGINE_REVERB {
        <<enumeration>>
        Reverb_Off
        Reverb_Default
        Reverb_Generic
        Reverb_Forest
        ...
    }
    
    AudioEngine --> AUDIO_ENGINE_FLAGS
    AudioEngine --> AUDIO_ENGINE_REVERB
```

*AudioEngine Class and Related Components*

Sources: [Inc/Audio.h:226-346](), [Audio/AudioEngine.cpp:260-397]()

### Audio Resources

#### SoundEffect

The `SoundEffect` class represents a single sound that can be played directly or used to create instances for more controlled playback.

Key features:
- Loading audio data from WAV files or memory
- Playing one-shot sounds
- Creating SoundEffectInstance objects
- Managing audio format and looping information

#### WaveBank

The `WaveBank` class manages collections of sounds stored in a single file. Wave banks provide an efficient way to package and access multiple sound effects.

Key features:
- Loading wave banks from XWB files (created with XWBTool)
- Supporting both in-memory and streaming wave banks
- Providing access to individual sounds by index or name
- Creating sound effect instances or stream instances

```mermaid
classDiagram
    class SoundEffect {
        +SoundEffect(engine, waveFileName)
        +SoundEffect(engine, wavData, wfx, startAudio, audioBytes)
        +Play() void
        +Play(volume, pitch, pan) void
        +CreateInstance() SoundEffectInstance*
        +GetFormat() WAVEFORMATEX*
        -Impl* pImpl
    }
    
    class WaveBank {
        +WaveBank(engine, wbFileName)
        +Play(index) void
        +Play(name) void
        +CreateInstance(index, flags) SoundEffectInstance*
        +CreateStreamInstance(index, flags) SoundStreamInstance*
        +IsPrepared() bool
        +IsStreamingBank() bool
        -Impl* pImpl
    }
    
    AudioEngine --> SoundEffect : creates
    AudioEngine --> WaveBank : creates
```

*Sound Resources Classes*

Sources: [Inc/Audio.h:443-521](), [Inc/Audio.h:350-439](), [Audio/SoundEffect.cpp:34-177](), [Audio/WaveBank.cpp:27-137]()

### Audio Instances

#### SoundEffectInstance

The `SoundEffectInstance` class represents an instance of a sound effect that can be individually controlled.

Key features:
- Independent control of playback (play, stop, pause, resume)
- Control over volume, pitch, and pan
- Support for 3D positional audio
- Looping control

#### SoundStreamInstance

The `SoundStreamInstance` class provides streaming audio playback from a wave bank.

Key features:
- Streaming audio from disk instead of loading it all into memory
- Buffer management for continuous playback
- Support for large audio files that wouldn't fit in memory

#### DynamicSoundEffectInstance

The `DynamicSoundEffectInstance` class allows for generating audio data dynamically at runtime.

Key features:
- Creating and submitting audio buffers dynamically
- Callback-based buffer filling mechanism
- Useful for procedurally generated audio or voice communication

```mermaid
classDiagram
    class SoundEffectInstance {
        +Play() void
        +Play(loop) void
        +Stop() void
        +Pause() void
        +Resume() void
        +SetVolume(volume) void
        +SetPitch(pitch) void
        +SetPan(pan) void
        +Apply3D(listener, emitter) void
        +GetState() SoundState
        -Impl* pImpl
    }
    
    class SoundStreamInstance {
        +Play() void
        +Play(loop) void
        +Stop() void
        +Pause() void
        +Resume() void
        +SetVolume(volume) void
        +SetPitch(pitch) void
        +SetPan(pan) void
        +Apply3D(listener, emitter) void
        +GetState() SoundState
        -Impl* pImpl
    }
    
    class DynamicSoundEffectInstance {
        +DynamicSoundEffectInstance(engine, bufferNeeded, sampleRate, channels, sampleBits)
        +Play() void
        +Stop() void
        +SubmitBuffer(audioData, bytes) void
        +GetPendingBufferCount() int
        -Impl* pImpl
    }
    
    SoundEffect --> SoundEffectInstance : creates
    WaveBank --> SoundEffectInstance : creates
    WaveBank --> SoundStreamInstance : creates
    AudioEngine --> DynamicSoundEffectInstance : creates
```

*Audio Instance Classes*

Sources: [Audio/SoundEffectInstance.cpp:22-124](), [Audio/SoundStreamInstance.cpp:88-307](), [Audio/DynamicSoundEffectInstance.cpp:22-143]()

## Audio Playback Flow

The following diagram illustrates the typical flow for playing audio in DirectXTK:

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as AudioEngine
    participant Sound as SoundEffect/WaveBank
    participant Instance as SoundEffectInstance
    participant XA2 as XAudio2 (Internal)
    
    App->>Engine: Create AudioEngine
    Engine->>XA2: Initialize XAudio2
    App->>Sound: Load sound resource
    App->>Instance: Create sound instance
    App->>Instance: Play()
    Instance->>Engine: AllocateVoice()
    Engine->>XA2: CreateSourceVoice()
    Instance->>XA2: SubmitSourceBuffer()
    Instance->>XA2: Start()
    
    loop Every frame
        App->>Engine: Update()
        Engine->>XA2: Process audio
    end
    
    App->>Instance: Stop()
    Instance->>XA2: Stop()
```

*Audio Playback Flow*

Sources: [Audio/AudioEngine.cpp:710-778](), [Audio/SoundEffect.cpp:156-215](), [Audio/SoundEffectInstance.cpp:127-159]()

## 3D Audio Support

DirectXTK Audio provides robust support for 3D positional audio using X3DAudio.

```mermaid
graph TD
    subgraph "3D Audio Components"
        X3DAudio["X3DAudio API"]
        AudioListener["AudioListener"]
        AudioEmitter["AudioEmitter"]
        DSPSettings["DSP Settings"]
    end
    
    AudioEngine --> X3DAudio
    SoundEffectInstance --> AudioListener
    SoundEffectInstance --> AudioEmitter
    X3DAudio --> DSPSettings
    DSPSettings --> SoundEffectInstance
```

*3D Audio Components*

Key 3D audio features:
- AudioListener class for representing the listener's position and orientation
- AudioEmitter class for representing sound source positions
- Support for distance attenuation and Doppler effect
- Directional sound cones
- Environmental reverb

Sources: [Inc/Audio.h:525-615](), [Inc/Audio.h:619-706](), [Audio/SoundCommon.h:289-292]()

## Wave Bank Tool (XWBTool)

XWBTool is a command-line utility included with DirectXTK that creates wave bank (XWB) files from individual WAV files. These wave banks can be loaded efficiently by the WaveBank class.

```mermaid
graph TD
    WAVFiles["WAV Files (.wav)"] -->|Input| XWBTool
    XWBTool -->|Output| WaveBankFile["Wave Bank File (.xwb)"]
    WaveBankFile -->|Loaded by| WaveBank["WaveBank Class"]
    
    subgraph "XWBTool Features"
        StreamingBank["Streaming Banks"]
        CompactFormat["Compact Format"]
        FriendlyNames["Entry Names"]
    end
    
    XWBTool --> StreamingBank
    XWBTool --> CompactFormat
    XWBTool --> FriendlyNames
```

*XWBTool Workflow*

Key features of XWBTool:
- Creating in-memory or streaming wave banks
- Supporting compact wave bank format
- Including friendly names for accessing sounds by name
- Supporting various audio formats (PCM, ADPCM)
- Advanced format drive support for 4K alignment

Sources: [XWBTool/xwbtool.cpp:1-87](), [XWBTool/xwbtool.cpp:883-911]()

## Wave Bank Format

Wave banks use a binary format compatible with XACT 3's Wave Bank (.XWB) format. The format includes:

```mermaid
graph TD
    Header["Header"]
    BankData["Bank Data"]
    EntryMetadata["Entry Metadata"]
    SeekTables["Seek Tables (Optional)"]
    EntryNames["Entry Names (Optional)"]
    WaveData["Wave Data"]
    
    Header --> BankData
    Header --> EntryMetadata
    Header --> SeekTables
    Header --> EntryNames
    Header --> WaveData
    
    EntryMetadata --> Entry1["Entry 1"]
    EntryMetadata --> Entry2["Entry 2"]
    EntryMetadata --> EntryN["Entry N"]
```

*Wave Bank Format Structure*

The wave bank format consists of:
1. A file header with signatures and version information
2. Bank data segment with format information
3. Entry metadata for each sound
4. Optional seek tables for xWMA or XMA2 formats
5. Optional friendly names for accessing sounds by name
6. Actual wave data for all sounds

Sources: [Audio/WaveBankReader.cpp:45-321](), [XWBTool/xwbtool.cpp:119-273]()

## Usage Examples

### Basic Setup and Playback

```cpp
// Create the AudioEngine
AudioEngine audioEngine;

// Load a sound effect
SoundEffect soundEffect(&audioEngine, L"explosion.wav");

// Play it as a one-shot
soundEffect.Play();

// Or create an instance for more control
auto instance = soundEffect.CreateInstance();
instance->Play(true); // Play with looping

// In game loop
while (running)
{
    // Update audio engine each frame
    audioEngine.Update();
    
    // ...other game code...
}
```

### Using a Wave Bank

```cpp
// Create the AudioEngine
AudioEngine audioEngine;

// Load a wave bank
WaveBank waveBank(&audioEngine, L"sounds.xwb");

// Play a sound by index
waveBank.Play(0);

// Or play a sound by name (if bank has friendly names)
waveBank.Play("explosion");

// Create an instance from the wave bank
auto instance = waveBank.CreateInstance("music");
instance->Play(true); // Play with looping
```

### 3D Positional Audio

```cpp
// Setup listener based on camera
AudioListener listener;
listener.SetPosition(cameraPos);
listener.SetOrientation(cameraForward, cameraUp);

// Setup emitter for a sound source
AudioEmitter emitter;
emitter.SetPosition(enemyPos);

// Apply 3D positioning to a sound instance
instance->Apply3D(listener, emitter);
```

Sources: [Inc/Audio.h:226-346](), [Inc/Audio.h:443-521](), [Inc/Audio.h:350-439](), [Inc/Audio.h:525-615](), [Inc/Audio.h:619-706]()

## Audio Engine Configuration

The `AudioEngine` can be configured with various flags to enable or disable features:

| Flag | Description |
|------|-------------|
| `AudioEngine_Default` | Default settings |
| `AudioEngine_EnvironmentalReverb` | Enable environmental reverb effects |
| `AudioEngine_ReverbUseFilters` | Use filters with reverb for more realistic effects |
| `AudioEngine_UseMasteringLimiter` | Enable the mastering limiter for volume management |
| `AudioEngine_DisableLFERedirect` | Disable automatic redirection to LFE (subwoofer) channel |
| `AudioEngine_DisableDopplerEffect` | Disable Doppler effect for 3D audio |
| `AudioEngine_Debug` | Enable debug features and logging |

Environmental reverb presets include:

| Preset | Description |
|--------|-------------|
| `Reverb_Default` | Default reverb settings |
| `Reverb_Generic` | Generic room reverb |
| `Reverb_Forest` | Outdoor forest environment |
| `Reverb_ConcertHall` | Large concert hall |
| `Reverb_Cave` | Cave or tunnel environment |
| `Reverb_SewerPipe` | Small enclosed pipe |
| `Reverb_Underwater` | Underwater environment |

Sources: [Inc/Audio.h:154-168](), [Inc/Audio.h:181-215](), [Audio/AudioEngine.cpp:104-137]()

## Implementation Details

The audio system uses a pImpl (pointer to implementation) pattern to hide implementation details and provide a clean API. Most classes have a lightweight header interface with a separate implementation class that handles the complex interactions with XAudio2.

The system also uses a notification interface (`IVoiceNotify`) to handle callbacks and events between components:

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
        +GatherStatistics(stats) void
        +OnDestroyParent() void
    }
    
    SoundEffect --|> IVoiceNotify
    SoundEffectInstance --|> IVoiceNotify
    SoundStreamInstance --|> IVoiceNotify
    DynamicSoundEffectInstance --|> IVoiceNotify
    WaveBank --|> IVoiceNotify
```

*Voice Notification Interface*

Voice management is handled through a voice pool system that reuses voice resources when possible to improve performance and reduce audio latency. The `AudioEngine` manages this pool and allocates voices as needed for sound playback.

Sources: [Inc/Audio.h:113-151](), [Audio/SoundCommon.h:104-417](), [Audio/AudioEngine.cpp:820-904]()

---

# Page: Audio Engine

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

# Page: Wave Banks and File Loading

# Wave Banks and File Loading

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
- Audio/WAVFileReader.cpp
- Audio/WAVFileReader.h
- Audio/WaveBank.cpp
- Audio/WaveBankReader.cpp
- Audio/WaveBankReader.h
- Inc/Audio.h

</details>



This page covers DirectXTK's wave bank system and audio file loading capabilities. Wave banks provide efficient storage and playback of multiple audio assets, supporting both in-memory and streaming scenarios. For information about audio engine management and voice allocation, see [Audio Engine](#2.3.1). For details about sound effect playback and 3D audio, see [Sound Effects](#2.3.3).

## Overview

DirectXTK's audio system supports two primary methods for loading audio content:

1. **Wave Banks (.xwb files)** - Collections of audio assets created by Microsoft's XACT toolchain, optimized for efficient streaming and memory usage
2. **Individual WAV files** - Standard RIFF/WAVE files loaded directly into `SoundEffect` objects

Wave banks offer significant advantages for games with many audio assets, including reduced file I/O overhead, optimized memory layouts, and support for compressed audio formats.

## Wave Bank Architecture

The wave bank system uses a layered architecture with clear separation between the public interface and low-level file handling:

### Wave Bank Class Hierarchy

```mermaid
graph TB
    WaveBank["WaveBank<br/>(Public Interface)"]
    WaveBankImpl["WaveBank::Impl<br/>(Internal Implementation)"]
    WaveBankReader["WaveBankReader<br/>(File Format Handler)"]
    WAVFileReader["WAVFileReader<br/>(Individual WAV Support)"]
    
    WaveBank --> WaveBankImpl
    WaveBankImpl --> WaveBankReader
    WaveBankReader --> |"Fallback for individual files"| WAVFileReader
    
    AudioEngine["AudioEngine"] --> WaveBank
    SoundEffectInstance["SoundEffectInstance"] --> WaveBank
    SoundStreamInstance["SoundStreamInstance"] --> WaveBank
```

**Sources:** [Inc/Audio.h:349-439](), [Audio/WaveBank.cpp:26-137](), [Audio/WaveBankReader.h:24-82]()

### Core Classes and Responsibilities

| Class | Responsibility | Key Methods |
|-------|---------------|-------------|
| `WaveBank` | Public interface for wave bank operations | `Play()`, `CreateInstance()`, `Find()` |
| `WaveBank::Impl` | Internal implementation, manages voice allocation and statistics | `Initialize()`, `Play()`, voice management |
| `WaveBankReader` | Low-level .xwb file parsing and data access | `Open()`, `GetFormat()`, `GetWaveData()` |
| `WAVFileReader` | Individual WAV file parsing (namespace functions) | `LoadWAVAudioFromFile()`, `LoadWAVAudioInMemory()` |

**Sources:** [Audio/WaveBank.cpp:27-73](), [Audio/WaveBankReader.cpp:439-512](), [Audio/WAVFileReader.cpp:20-104]()

## WaveBank Class Interface

The `WaveBank` class provides the primary interface for working with collections of audio assets:

### Loading and Initialization

```mermaid
sequenceDiagram
    participant Client
    participant WaveBank
    participant WaveBankImpl as WaveBank::Impl
    participant WaveBankReader
    participant FileSystem as File System
    
    Client->>WaveBank: new WaveBank(engine, "sounds.xwb")
    WaveBank->>WaveBankImpl: Initialize(engine, filename)
    WaveBankImpl->>WaveBankReader: Open(filename)
    WaveBankReader->>FileSystem: Read header and metadata
    FileSystem-->>WaveBankReader: File data
    WaveBankReader-->>WaveBankImpl: HRESULT
    WaveBankImpl->>WaveBankReader: IsStreamingBank()
    WaveBankReader-->>WaveBankImpl: bool (streaming mode)
    WaveBankImpl-->>WaveBank: Success/failure
    WaveBank-->>Client: WaveBank instance
```

**Sources:** [Audio/WaveBank.cpp:264-278](), [Audio/WaveBankReader.cpp:516-626]()

### Playback Methods

The `WaveBank` class supports multiple playback approaches:

| Method | Use Case | Memory Impact |
|--------|----------|---------------|
| `Play(index)` | One-shot sound effects | Minimal (voice reuse) |
| `CreateInstance(index)` | Repeated playback with control | Voice allocation |
| `CreateStreamInstance(index)` | Large audio files, music | Streaming buffers |

**Sources:** [Inc/Audio.h:365-387](), [Audio/WaveBank.cpp:287-377]()

## WaveBankReader Implementation

The `WaveBankReader` class handles the complex task of parsing Microsoft's .xwb file format, which supports multiple audio codecs and optimization strategies.

### File Format Support

```mermaid
graph TB
    XWBFile["XWB File Format"]
    
    subgraph "Header Structure"
        Header["HEADER<br/>(File signature, version)"]
        BankData["BANKDATA<br/>(Bank metadata, format info)"]
        Segments["Segment Table<br/>(Data location offsets)"]
    end
    
    subgraph "Data Segments"
        EntryMeta["Entry Metadata<br/>(Per-sample info)"]
        EntryNames["Entry Names<br/>(Optional name lookup)"]
        SeekTables["Seek Tables<br/>(For compressed formats)"]
        WaveData["Wave Data<br/>(Actual audio content)"]
    end
    
    XWBFile --> Header
    Header --> BankData
    BankData --> Segments
    Segments --> EntryMeta
    Segments --> EntryNames
    Segments --> SeekTables
    Segments --> WaveData
```

**Sources:** [Audio/WaveBankReader.cpp:69-101](), [Audio/WaveBankReader.cpp:257-291]()

### Format Detection and Parsing

The `MINIWAVEFORMAT` structure provides compact audio format representation within wave banks:

| Format Tag | Codec | Compression | Platform Support |
|------------|-------|-------------|------------------|
| `TAG_PCM` | Uncompressed PCM | None | All platforms |
| `TAG_ADPCM` | MS-ADPCM | 4:1 | All platforms |
| `TAG_XMA` | XMA2 | Variable | Xbox only |
| `TAG_WMA` | Windows Media Audio | Variable | Windows/Xbox |

**Sources:** [Audio/WaveBankReader.cpp:107-255](), [Audio/WaveBankReader.cpp:358-398]()

### Streaming vs In-Memory Banks

```mermaid
graph LR
    subgraph "In-Memory Banks"
        MemLoad["Load entire bank at startup"]
        MemData["All audio data in RAM"]
        MemPlay["Instant playback"]
    end
    
    subgraph "Streaming Banks"
        StreamMeta["Load metadata only"]
        StreamBuffer["Fixed-size streaming buffers"]
        StreamRead["Async file reads during playback"]
    end
    
    WaveBank["WaveBank"] --> |"TYPE_BUFFER"| MemLoad
    WaveBank --> |"TYPE_STREAMING"| StreamMeta
    
    MemLoad --> MemData --> MemPlay
    StreamMeta --> StreamBuffer --> StreamRead
```

**Sources:** [Audio/WaveBankReader.cpp:261-263](), [Audio/SoundStreamInstance.cpp:58-79]()

## WAV File Loading

For applications that need to load individual WAV files, DirectXTK provides comprehensive RIFF/WAVE parsing functionality:

### WAV File Format Support

```mermaid
graph TB
    WAVFile["RIFF/WAVE File"]
    
    subgraph "Chunk Structure"
        RIFFChunk["RIFF Chunk<br/>(File container)"]
        FMTChunk["fmt Chunk<br/>(Audio format)"]
        DATAChunk["data Chunk<br/>(Audio samples)"]
        OtherChunks["Optional Chunks<br/>(Loop info, seek tables)"]
    end
    
    subgraph "Supported Formats"
        PCM["PCM<br/>(8/16/24/32-bit)"]
        Float["IEEE Float<br/>(32-bit)"]
        ADPCM["MS-ADPCM<br/>(4-bit compressed)"]
        WMA["xWMA<br/>(Windows Media)"]
        XMA2["XMA2<br/>(Xbox compressed)"]
    end
    
    WAVFile --> RIFFChunk
    RIFFChunk --> FMTChunk
    RIFFChunk --> DATAChunk
    RIFFChunk --> OtherChunks
    
    FMTChunk --> PCM
    FMTChunk --> Float
    FMTChunk --> ADPCM
    FMTChunk --> WMA
    FMTChunk --> XMA2
```

**Sources:** [Audio/WAVFileReader.cpp:22-34](), [Audio/WAVFileReader.cpp:75-104]()

### WAV Loading Workflow

The WAV loading process validates format compatibility and extracts all necessary audio metadata:

```mermaid
sequenceDiagram
    participant Client
    participant WAVFileReader as WAVFileReader Functions
    participant FileSystem as File System
    participant FormatValidator as Format Validator
    
    Client->>WAVFileReader: LoadWAVAudioFromFile(filename)
    WAVFileReader->>FileSystem: Read entire file
    FileSystem-->>WAVFileReader: Raw file data
    WAVFileReader->>FormatValidator: WaveFindFormatAndData()
    FormatValidator->>FormatValidator: Validate RIFF header
    FormatValidator->>FormatValidator: Parse fmt chunk
    FormatValidator->>FormatValidator: Locate data chunk
    FormatValidator-->>WAVFileReader: Format info + data pointer
    WAVFileReader->>WAVFileReader: WaveFindLoopInfo()
    WAVFileReader-->>Client: WAVData structure
```

**Sources:** [Audio/WAVFileReader.cpp:158-356](), [Audio/WAVFileReader.cpp:360-483]()

## Audio Format Details

DirectXTK's audio system supports a comprehensive range of audio formats, each optimized for different use cases:

### Format Validation and Compatibility

The `IsValid()` function in `SoundCommon.cpp` performs extensive validation of audio format structures:

| Validation Check | Purpose | Error Detection |
|------------------|---------|-----------------|
| Channel count limits | Prevent XAudio2 overruns | 1-64 channels maximum |
| Sample rate bounds | Ensure hardware compatibility | 1kHz-200kHz range |
| Block alignment | Verify format consistency | Calculated vs. actual values |
| Format-specific rules | Codec requirements | ADPCM coefficients, XMA2 streams |

**Sources:** [Audio/SoundCommon.cpp:42-497](), [Audio/SoundCommon.cpp:518-671]()

### Platform-Specific Format Support

```mermaid
graph TB
    subgraph "Universal Formats"
        PCM["PCM<br/>(All bit depths)"]
        Float["IEEE Float<br/>(32-bit)"]
        ADPCM["MS-ADPCM<br/>(4-bit)"]
    end
    
    subgraph "Windows-Specific"
        WMA2["WMA2<br/>(Windows Media Audio)"]
        WMA3["WMA3<br/>(Windows Media Audio)"]
    end
    
    subgraph "Xbox-Specific"
        XMA2["XMA2<br/>(Xbox Media Audio)"]
    end
    
    AllPlatforms["All Platforms"] --> PCM
    AllPlatforms --> Float
    AllPlatforms --> ADPCM
    
    WindowsOnly["Windows/UWP"] --> WMA2
    WindowsOnly --> WMA3
    
    XboxOnly["Xbox Consoles"] --> XMA2
```

**Sources:** [Audio/SoundCommon.h:16-26](), [Audio/WaveBankReader.cpp:235-317]()

## Memory Management and Performance

Wave banks implement sophisticated memory management strategies to balance performance and resource usage:

### Voice Pool Management

Wave banks integrate with the audio engine's voice pooling system to minimize allocation overhead:

- **One-shot sounds** use pooled voices that are automatically recycled
- **Streaming instances** allocate dedicated voices with managed lifetimes
- **Instance sounds** maintain persistent voice allocations for repeated use

**Sources:** [Audio/WaveBank.cpp:156-256](), [Audio/AudioEngine.cpp:862-1070]()

### Asynchronous Loading

Streaming wave banks use overlapped I/O for non-blocking audio data access:

```mermaid
sequenceDiagram
    participant Game as Game Thread
    participant Stream as SoundStreamInstance
    participant Reader as WaveBankReader
    participant FileIO as File I/O
    
    Game->>Stream: Play()
    Stream->>Reader: Request initial buffers
    Reader->>FileIO: CreateFile2() with FILE_FLAG_OVERLAPPED
    Reader->>FileIO: ReadFile() with OVERLAPPED
    FileIO-->>Reader: ERROR_IO_PENDING
    Reader->>Stream: Return immediately
    Stream-->>Game: Continue execution
    
    Note over FileIO: Async read completes
    FileIO->>Reader: Signal completion event
    Reader->>Stream: OnUpdate() - buffer ready
    Stream->>Stream: Submit buffer to voice
```

**Sources:** [Audio/WaveBankReader.cpp:523-558](), [Audio/SoundStreamInstance.cpp:234-274]()

This architecture ensures that audio loading never blocks the main game thread, maintaining smooth performance even with large audio assets.

---

# Page: Sound Effects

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

# Page: Graphics and Rendering

# Graphics and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Inc/SpriteFont.h
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffectFactory.cpp
- Src/DualPostProcess.cpp
- Src/EffectFactory.cpp
- Src/GeometricPrimitive.cpp
- Src/Geometry.cpp
- Src/Model.cpp
- Src/PBREffectFactory.cpp
- Src/PrimitiveBatch.cpp
- Src/SharedResourcePool.h
- Src/SpriteBatch.cpp
- Src/SpriteFont.cpp
- Src/ToneMapPostProcess.cpp

</details>



DirectXTK's graphics and rendering system provides a comprehensive set of components for DirectX 11 rendering, designed to simplify common graphics tasks while maintaining performance. This system encompasses 2D sprite rendering, 3D primitive creation and rendering, shader effects, model loading, and post-processing capabilities.

## Graphics and Rendering Architecture

DirectXTK's graphics system follows a modular design that maps to standard DirectX 11 rendering concepts while providing higher-level abstractions. The following diagram shows the main components and their relationships:

```mermaid
graph TD
    subgraph "Rendering Primitives"
        SpriteBatch["SpriteBatch"]
        SpriteFont["SpriteFont"] 
        PrimitiveBatch["PrimitiveBatch"]
        GeometricPrimitive["GeometricPrimitive"]
    end
    
    subgraph "Effects System"
        IEffect["IEffect"]
        BasicEffect["BasicEffect"]
        SkinnedEffect["SkinnedEffect"]
        PBREffect["PBREffect"]
        EffectFactory["EffectFactory"]
        DGSLEffectFactory["DGSLEffectFactory"]
        PBREffectFactory["PBREffectFactory"]
    end
    
    subgraph "Model System"
        Model["Model"]
        ModelMesh["ModelMesh"]
        ModelMeshPart["ModelMeshPart"]
        ModelBone["ModelBone"]
    end
    
    subgraph "Post-Processing"
        IPostProcess["IPostProcess"]
        BasicPostProcess["BasicPostProcess"]
        DualPostProcess["DualPostProcess"]
        ToneMapPostProcess["ToneMapPostProcess"]
    end
    
    IEffect --> BasicEffect
    IEffect --> SkinnedEffect  
    IEffect --> PBREffect
    EffectFactory --> BasicEffect
    DGSLEffectFactory --> DGSLEffect["DGSLEffect"]
    PBREffectFactory --> PBREffect
    
    Model --> ModelMesh
    ModelMesh --> ModelMeshPart
    ModelMeshPart --> IEffect
    
    SpriteBatch --> SpriteFont
    
    IPostProcess --> BasicPostProcess
    IPostProcess --> DualPostProcess
    IPostProcess --> ToneMapPostProcess
```

Sources:
- [Inc/SpriteBatch.h]()
- [Inc/SpriteFont.h]()
- [Inc/GeometricPrimitive.h]()
- [Inc/PrimitiveBatch.h]()
- [Inc/Effects.h:57-240]()
- [Inc/Model.h]()
- [Inc/PostProcess.h]()
- [Src/EffectFactory.cpp:59-117]()

## Core Rendering Components

DirectXTK provides several key rendering components that form the foundation of the graphics system. For detailed information on these components, see the respective subsections.

### Sprite and Primitive Rendering

DirectXTK provides several components for rendering 2D sprites and 3D geometry primitives. The `SpriteBatch` class efficiently renders collections of 2D sprites, while `GeometricPrimitive` and `PrimitiveBatch` handle 3D geometry rendering.

**2D Rendering Components:**
- `SpriteBatch` - Batched 2D sprite rendering with sorting and state management
- `SpriteFont` - Text rendering using texture-based fonts

**3D Primitive Components:**
- `GeometricPrimitive` - Factory methods for standard 3D shapes (cubes, spheres, etc.)
- `PrimitiveBatch` - Custom geometry rendering with flexible vertex formats

For comprehensive details on 2D sprite rendering and 3D primitive generation, see **[Section 3.1: Sprite and Primitive Rendering]()**

Sources:
- [Src/SpriteBatch.cpp:60-388]()
- [Src/SpriteFont.cpp:24-67]()
- [Src/GeometricPrimitive.cpp:23-85]()
- [Src/PrimitiveBatch.cpp:21-70]()

### Effects System

The Effects System provides a flexible framework for shader management through interfaces and concrete implementations. The system centers around the `IEffect` interface with specialized interfaces for matrices (`IEffectMatrices`), lighting (`IEffectLights`), fog (`IEffectFog`), and skinning (`IEffectSkinning`).

**Built-in Effects:**
- `BasicEffect` - General-purpose effect with texturing, lighting, and fog
- `AlphaTestEffect` - Per-pixel alpha testing
- `SkinnedEffect` - Skeletal animation support
- `PBREffect` - Physically-based rendering
- `NormalMapEffect` - Normal mapping
- `EnvironmentMapEffect` - Environment mapping for reflections

**Effect Factories:**
- `EffectFactory` - Creates standard effects based on material properties
- `DGSLEffectFactory` - Creates DGSL (DirectX Graphics Shader Language) effects
- `PBREffectFactory` - Creates physically-based rendering effects

For detailed information on effect implementations, factory usage, and shader compilation, see **[Section 3.2: Effects System]()**

Sources:
- [Inc/Effects.h:57-172]()
- [Src/EffectFactory.cpp:59-373]()
- [Src/DGSLEffectFactory.cpp:28-78]()
- [Src/PBREffectFactory.cpp:88-119]()

### Model Loading and Rendering

DirectXTK provides a component-based system for loading and rendering 3D models through a hierarchical structure of `Model`, `ModelMesh`, `ModelMeshPart`, and `ModelBone` classes.

**Model Hierarchy:**
- `Model` - Top-level container with collections of meshes and bones
- `ModelMesh` - Represents geometry with consistent material properties
- `ModelMeshPart` - Individual drawable parts with effects, vertex, and index buffers
- `ModelBone` - Skeletal animation bone structure

**Supported Formats:**
- CMO format (Visual Studio Content Pipeline)
- SDKMESH format (DirectX SDK)  
- VBO format (OpenGL compatibility)

**Rendering Methods:**
- `Model::Draw()` - Static model rendering
- `Model::DrawSkinned()` - Animated model rendering with bone transforms

For complete details on model loading, formats, animation, and rendering techniques, see **[Section 3.3: Model Loading and Rendering]()**

Sources:
- [Inc/Model.h:27-76]()
- [Src/Model.cpp:23-114]()
- [Src/Model.cpp:163-314]()

### Post-Processing Effects

DirectXTK includes a comprehensive post-processing system built around the `IPostProcess` interface with several concrete implementations for common screen-space effects.

**Post-Processing Classes:**
- `BasicPostProcess` - Copy, blur, bloom, downscaling, and color effects
- `DualPostProcess` - Dual-texture operations like merging and bloom combine
- `ToneMapPostProcess` - HDR tone mapping with multiple curve options

**Effect Types:**
- Color transformations (monochrome, sepia)
- Gaussian blur and bloom effects
- HDR tone mapping (Reinhard, ACES, saturate)
- Image scaling and merging operations

For detailed information on post-processing techniques, tone mapping, and HDR rendering, see **[Section 3.4: Post-Processing Effects]()**

Sources:
- [Inc/PostProcess.h:47-65]()
- [Src/BasicPostProcess.cpp:25-152]()
- [Src/ToneMapPostProcess.cpp:23-109]()
- [Src/DualPostProcess.cpp:24-129]()

## Screen Capture

The `ScreenGrab` component provides functionality for capturing rendered content to texture or file formats:

- Capture any Direct3D 11 texture, render target, or back buffer
- Save to DDS or WIC-supported formats (PNG, JPEG, etc.)
- Control color space handling (sRGB)
- Apply custom metadata to output images

Sources:
- [Inc/ScreenGrab.h]()

## Integration Patterns

The DirectXTK Graphics System components are designed to work together but can also be used independently. Here are common integration patterns:

### Simple 2D Rendering

```
1. Load textures with WICTextureLoader
2. Create a SpriteBatch instance
3. In the render loop:
   - Begin() the SpriteBatch
   - Draw() sprites and text
   - End() the SpriteBatch
```

### 3D Model Rendering

```
1. Load a model using Model::CreateFrom* methods
2. Create an EffectFactory to handle materials
3. In the render loop:
   - Update world/view/projection matrices
   - Call model.Draw() or model.DrawSkinned()
```

### Custom Geometry

```
1. Create a GeometricPrimitive for standard shapes or PrimitiveBatch for custom geometry
2. Create an appropriate effect (BasicEffect, etc.)
3. In the render loop:
   - Set effect parameters
   - Call Draw() on the primitive
```

## Performance Considerations

DirectXTK is designed to provide good performance while simplifying DirectX 11 development. Key performance features include:

- **Batching**: SpriteBatch and PrimitiveBatch reduce API overhead by batching similar draw calls
- **Resource Pooling**: Many components use internal resource pooling to minimize creations and deletions
- **Sorting Options**: SpriteBatch offers multiple sorting modes to balance performance and rendering requirements
- **Immediate Mode**: Available for cases where per-sprite control is needed over batched performance
- **Custom Shaders**: Support for replacing built-in shaders with custom implementations

Sources:
- [Src/SpriteBatch.cpp:229-316]()
- [Src/GeometricPrimitive.cpp:122-156]()
- [Src/PrimitiveBatch.cpp]()

---

# Page: Sprite and Primitive Rendering

# Sprite and Primitive Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/CommonStates.h
- Inc/GeometricPrimitive.h
- Inc/Model.h
- Inc/PrimitiveBatch.h
- Inc/SpriteBatch.h
- Inc/SpriteFont.h
- Inc/VertexTypes.h
- Src/GeometricPrimitive.cpp
- Src/Geometry.cpp
- Src/Model.cpp
- Src/PrimitiveBatch.cpp
- Src/SharedResourcePool.h
- Src/SpriteBatch.cpp
- Src/SpriteFont.cpp

</details>



This document covers DirectXTK's graphics rendering capabilities for 2D sprites, text, 3D geometric primitives, and custom geometry. The system provides high-level abstractions over Direct3D 11 for common rendering scenarios including sprite batching, text rendering, primitive generation, and custom geometry submission.

For information about 3D model loading and skeletal animation, see [Model Loading and Rendering](#3.3). For shader effects and materials, see [Effects System](#3.2). For texture loading, see [Texture Loading System](#2.2).

## System Architecture

The sprite and primitive rendering system consists of several interconnected components that share resources and follow common patterns:

```mermaid
graph TB
    subgraph "2D Rendering"
        SB["SpriteBatch"]
        SF["SpriteFont"]
        SF --> SB
    end
    
    subgraph "3D Primitive Rendering"
        GP["GeometricPrimitive"]
        PB["PrimitiveBatch&lt;TVertex&gt;"]
        GEO["Geometry Functions"]
        GEO --> GP
    end
    
    subgraph "Supporting Systems"
        VT["VertexTypes"]
        CS["CommonStates"]
        SRP["SharedResourcePool"]
        BE["BasicEffect"]
    end
    
    subgraph "DirectX 11 Resources"
        VB["Vertex Buffers"]
        IB["Index Buffers"]
        CB["Constant Buffers"]
        TEX["Textures/SRVs"]
        SHADERS["Vertex/Pixel Shaders"]
    end
    
    SB --> SRP
    GP --> SRP
    PB --> SRP
    
    SB --> VT
    GP --> VT
    PB --> VT
    
    SB --> CS
    GP --> CS
    
    GP --> BE
    
    SB --> VB
    SB --> IB
    SB --> CB
    SB --> TEX
    SB --> SHADERS
    
    GP --> VB
    GP --> IB
    GP --> BE
    
    PB --> VB
    PB --> IB
```

**Sources:** [Src/SpriteBatch.cpp:1-50](), [Src/GeometricPrimitive.cpp:1-50](), [Src/PrimitiveBatch.cpp:1-50](), [Inc/VertexTypes.h:1-50](), [Inc/CommonStates.h:1-50](), [Src/SharedResourcePool.h:1-50]()

## 2D Sprite Rendering

### SpriteBatch

The `SpriteBatch` class provides efficient 2D sprite rendering through batching and sorting optimizations. It maintains internal sprite queues and uses shared device resources to minimize state changes.

#### Core Components

```mermaid
graph LR
    subgraph "Public Interface"
        SB_Public["SpriteBatch"]
    end
    
    subgraph "Implementation"
        SB_Impl["SpriteBatch::Impl"]
        SpriteInfo["SpriteInfo"]
        DeviceResources["DeviceResources"]
        ContextResources["ContextResources"]
    end
    
    subgraph "Shared Pools"
        DevicePool["deviceResourcesPool"]
        ContextPool["contextResourcesPool"]
    end
    
    SB_Public --> SB_Impl
    SB_Impl --> SpriteInfo
    SB_Impl --> DeviceResources
    SB_Impl --> ContextResources
    DeviceResources --> DevicePool
    ContextResources --> ContextPool
```

**Sources:** [Src/SpriteBatch.cpp:60-221](), [Inc/SpriteBatch.h:66-146]()

#### Rendering Pipeline

The sprite rendering follows a Begin/Draw/End pattern with configurable sorting and batching:

| Sort Mode | Description | Use Case |
|-----------|-------------|----------|
| `SpriteSortMode_Deferred` | Queue sprites, sort/batch at End() | Default, best performance |
| `SpriteSortMode_Immediate` | Draw sprites immediately | Debug, simple cases |
| `SpriteSortMode_Texture` | Sort by texture to minimize state changes | Multiple textures |
| `SpriteSortMode_BackToFront` | Sort by depth (back to front) | Alpha blending |
| `SpriteSortMode_FrontToBack` | Sort by depth (front to back) | Early Z rejection |

**Sources:** [Inc/SpriteBatch.h:49-56](), [Src/SpriteBatch.cpp:394-455]()

#### Resource Management

SpriteBatch uses a dual-pool system for sharing resources across instances:

- **Device Resources**: Shaders, input layouts, index buffers shared per-device
- **Context Resources**: Vertex buffers, constant buffers shared per-context

**Sources:** [Src/SpriteBatch.cpp:172-221](), [Src/SpriteBatch.cpp:224-226]()

### SpriteFont

The `SpriteFont` class renders text using pre-generated bitmap fonts stored in texture atlases. It integrates with `SpriteBatch` for efficient text rendering.

#### Font Data Structure

```mermaid
graph TB
    SF["SpriteFont"]
    SF_Impl["SpriteFont::Impl"]
    Glyph["Glyph"]
    Texture["ID3D11ShaderResourceView"]
    
    SF --> SF_Impl
    SF_Impl --> Glyph
    SF_Impl --> Texture
    
    subgraph "Glyph Data"
        Glyph --> Character["Character: uint32_t"]
        Glyph --> Subrect["Subrect: RECT"]
        Glyph --> XOffset["XOffset: float"]
        Glyph --> YOffset["YOffset: float"] 
        Glyph --> XAdvance["XAdvance: float"]
    end
```

**Sources:** [Inc/SpriteFont.h:160-167](), [Src/SpriteFont.cpp:24-67]()

## 3D Primitive Rendering

### GeometricPrimitive

The `GeometricPrimitive` class generates and renders common 3D shapes using procedural geometry generation. It supports both built-in rendering with `BasicEffect` and custom effect rendering.

#### Primitive Types

The system provides factory methods for standard geometric shapes:

| Method | Shape | Parameters |
|--------|-------|------------|
| `CreateCube()` | Axis-aligned cube | size |
| `CreateBox()` | Rectangular box | size (XMFLOAT3), rhcoords, invertn |
| `CreateSphere()` | UV sphere | diameter, tessellation, rhcoords, invertn |
| `CreateGeoSphere()` | Geodesic sphere | diameter, tessellation, rhcoords |
| `CreateCylinder()` | Cylinder | height, diameter, tessellation, rhcoords |
| `CreateCone()` | Cone | diameter, height, tessellation, rhcoords |
| `CreateTorus()` | Torus | diameter, thickness, tessellation, rhcoords |
| `CreateTeapot()` | Utah teapot | size, tessellation, rhcoords |

**Sources:** [Inc/GeometricPrimitive.h:63-113](), [Src/GeometricPrimitive.cpp:414-849]()

#### Resource Sharing

```mermaid
graph TB
    GP1["GeometricPrimitive Instance 1"]
    GP2["GeometricPrimitive Instance 2"]
    GP3["GeometricPrimitive Instance 3"]
    
    SharedRes["SharedResources"]
    Pool["sharedResourcesPool"]
    
    GP1 --> SharedRes
    GP2 --> SharedRes
    GP3 --> SharedRes
    SharedRes --> Pool
    
    subgraph "Shared Per-Context"
        SharedRes --> BasicEffect["BasicEffect"]
        SharedRes --> InputLayouts["Input Layouts"]
        SharedRes --> CommonStates["CommonStates"]
    end
```

**Sources:** [Src/GeometricPrimitive.cpp:64-89](), [Src/GeometricPrimitive.cpp:92-121]()

### PrimitiveBatch

The `PrimitiveBatch<TVertex>` template class enables immediate-mode style rendering for custom geometry. It batches vertex data submissions and handles buffer management automatically.

#### Template Specialization

```mermaid
graph TB
    PBBase["PrimitiveBatchBase"]
    PBTemplate["PrimitiveBatch&lt;TVertex&gt;"]
    PBImpl["PrimitiveBatch::Impl"]
    
    PBTemplate --> PBBase
    PBBase --> PBImpl
    
    subgraph "Common Vertex Types"
        VPC["VertexPositionColor"]
        VPT["VertexPositionTexture"]
        VPNT["VertexPositionNormalTexture"]
    end
    
    PBTemplate -.-> VPC
    PBTemplate -.-> VPT
    PBTemplate -.-> VPNT
```

**Sources:** [Inc/PrimitiveBatch.h:86-177](), [Inc/VertexTypes.h:79-106]()

#### Batching System

The primitive batch uses double-buffering and ring buffer techniques to minimize GPU stalls:

- **Buffer Wrapping**: When buffer space is exhausted, wrap to beginning with discard mapping
- **Topology Batching**: Adjacent primitives with same topology can be merged
- **Index Management**: Automatic index adjustment for vertex buffer base offset

**Sources:** [Src/PrimitiveBatch.cpp:273-375](), [Src/PrimitiveBatch.cpp:235-268]()

## Rendering State Management

### CommonStates Integration

All rendering classes integrate with the `CommonStates` system for consistent render state management:

```mermaid
graph LR
    subgraph "Blend States"
        Opaque["Opaque"]
        AlphaBlend["AlphaBlend"] 
        Additive["Additive"]
        NonPremult["NonPremultiplied"]
    end
    
    subgraph "Depth States"
        DepthNone["DepthNone"]
        DepthDefault["DepthDefault"]
        DepthRead["DepthRead"]
    end
    
    subgraph "Raster States"
        CullNone["CullNone"]
        CullCW["CullClockwise"]
        CullCCW["CullCounterClockwise"]
        Wireframe["Wireframe"]
    end
    
    subgraph "Sampler States"
        PointWrap["PointWrap"]
        LinearClamp["LinearClamp"]
        Anisotropic["AnisotropicWrap"]
    end
```

**Sources:** [Inc/CommonStates.h:56-81](), [Src/GeometricPrimitive.cpp:125-156]()

### Vertex Format Support

The system uses strongly-typed vertex formats defined in `VertexTypes.h`:

| Vertex Type | Components | Use Case |
|-------------|------------|----------|
| `VertexPosition` | Position | Simple geometry |
| `VertexPositionColor` | Position, Color | Colored primitives |
| `VertexPositionTexture` | Position, UV | Textured sprites |
| `VertexPositionNormalTexture` | Position, Normal, UV | Lit 3D geometry |
| `VertexPositionColorTexture` | Position, Color, UV | Sprites with tinting |

**Sources:** [Inc/VertexTypes.h:51-310]()

## Complete Rendering Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SB as "SpriteBatch"
    participant GP as "GeometricPrimitive" 
    participant D3D as "Direct3D 11"
    
    App->>SB: Begin(sortMode, states)
    App->>SB: Draw(texture, position, color)
    App->>SB: Draw(texture2, position2, color2)
    App->>SB: End()
    
    SB->>D3D: Set render states
    SB->>D3D: Set shaders & buffers
    SB->>D3D: DrawIndexed(sprites)
    
    App->>GP: Draw(world, view, projection)
    GP->>D3D: Set BasicEffect parameters
    GP->>D3D: Set vertex/index buffers
    GP->>D3D: DrawIndexed(primitive)
```

**Sources:** [Src/SpriteBatch.cpp:392-455](), [Src/GeometricPrimitive.cpp:189-226]()

---

# Page: SpriteBatch and SpriteFont

# SpriteBatch and SpriteFont

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/SpriteFont.h
- Src/GeometricPrimitive.cpp
- Src/Geometry.cpp
- Src/Model.cpp
- Src/PrimitiveBatch.cpp
- Src/SharedResourcePool.h
- Src/SpriteBatch.cpp
- Src/SpriteFont.cpp

</details>



This document covers DirectXTK's 2D sprite rendering system and text rendering capabilities. The `SpriteBatch` class provides efficient 2D sprite rendering with batching optimizations, while `SpriteFont` builds on top of SpriteBatch to provide text rendering functionality. 

For 3D primitive rendering, see [Geometric Primitives](#3.1.2). For custom geometry rendering, see [Geometric Primitives](#3.1.2). For model loading and rendering, see [Model Loading and Rendering](#3.3).

## System Architecture

The SpriteBatch and SpriteFont system forms the core of DirectXTK's 2D rendering capabilities, with SpriteFont building upon SpriteBatch's sprite rendering foundation.

### High-Level Component Relationships

```mermaid
graph TB
    App["Application"] --> SpriteFont["SpriteFont"]
    App --> SpriteBatch["SpriteBatch"]
    SpriteFont --> SpriteBatch
    
    SpriteBatch --> SpriteBatchImpl["SpriteBatch::Impl"]
    SpriteFont --> SpriteFontImpl["SpriteFont::Impl"]
    
    SpriteBatchImpl --> DeviceResources["DeviceResources<br/>(Shaders, States)"]
    SpriteBatchImpl --> ContextResources["ContextResources<br/>(Vertex Buffer, Constants)"]
    SpriteBatchImpl --> SpriteQueue["SpriteInfo[]<br/>(Queued Sprites)"]
    
    SpriteFontImpl --> GlyphData["Glyph Collection<br/>(Character Data)"]
    SpriteFontImpl --> FontTexture["ID3D11ShaderResourceView<br/>(Font Texture Atlas)"]
    
    DeviceResources --> SharedResourcePool["SharedResourcePool<br/>(Device-level Sharing)"]
    ContextResources --> SharedResourcePoolContext["SharedResourcePool<br/>(Context-level Sharing)"]
```

Sources: [Src/SpriteBatch.cpp:171-221](), [Src/SpriteFont.cpp:24-67](), [Src/SharedResourcePool.h:26-62]()

### Core Rendering Pipeline

```mermaid
flowchart TD
    BeginCall["SpriteBatch::Begin()"] --> SetupState["PrepareForRendering()<br/>- Set blend/depth states<br/>- Bind shaders<br/>- Set vertex/index buffers"]
    
    SetupState --> DrawLoop["Application Draw Calls"]
    DrawLoop --> QueueSprite["SpriteBatch::Draw()<br/>- Create SpriteInfo<br/>- Queue or render immediately"]
    
    QueueSprite --> SortMode{"Sort Mode?"}
    SortMode -->|Immediate| RenderImmediate["RenderBatch()<br/>immediate rendering"]
    SortMode -->|Deferred| QueueMore["Add to mSpriteQueue"]
    
    QueueMore --> DrawLoop
    RenderImmediate --> DrawLoop
    
    DrawLoop --> EndCall["SpriteBatch::End()"]
    EndCall --> SortSprites["SortSprites()<br/>- By texture/depth/none"]
    SortSprites --> FlushBatch["FlushBatch()<br/>- Group by texture<br/>- Generate vertices<br/>- DrawIndexed()"]
    
    FlushBatch --> Complete["Rendering Complete"]
```

Sources: [Src/SpriteBatch.cpp:392-454](), [Src/SpriteBatch.cpp:624-669](), [Src/SpriteBatch.cpp:730-813]()

## SpriteBatch System

The `SpriteBatch` class provides efficient 2D sprite rendering through batching and sorting optimizations to minimize DirectX draw calls.

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `SpriteBatch` | Public API class | [Inc/SpriteBatch.h]() |
| `SpriteBatch::Impl` | Implementation details | [Src/SpriteBatch.cpp:61-221]() |
| `SpriteInfo` | Individual sprite data | [Src/SpriteBatch.cpp:89-105]() |
| `DeviceResources` | Per-device shared resources | [Src/SpriteBatch.cpp:172-188]() |
| `ContextResources` | Per-context shared resources | [Src/SpriteBatch.cpp:192-212]() |

### Sprite Sorting and Batching

```mermaid
graph LR
    subgraph "Sort Modes"
        Immediate["SpriteSortMode_Immediate<br/>Render each sprite instantly"]
        Deferred["SpriteSortMode_Deferred<br/>No sorting, preserve order"]
        Texture["SpriteSortMode_Texture<br/>Sort by texture pointer"]
        BackToFront["SpriteSortMode_BackToFront<br/>Sort by depth (far to near)"]
        FrontToBack["SpriteSortMode_FrontToBack<br/>Sort by depth (near to far)"]
    end
    
    subgraph "Batching Process"
        Queue["mSpriteQueue[]<br/>Array of SpriteInfo"] --> Sort["SortSprites()"]
        Sort --> Group["Group by Texture<br/>in FlushBatch()"]
        Group --> Render["RenderBatch()<br/>per texture group"]
    end
    
    Immediate --> DirectRender["Direct RenderBatch()"]
    Deferred --> Queue
    Texture --> Queue
    BackToFront --> Queue
    FrontToBack --> Queue
```

Sources: [Src/SpriteBatch.cpp:672-712](), [Src/SpriteBatch.cpp:624-669]()

### Resource Management and Sharing

The SpriteBatch system uses `SharedResourcePool` to efficiently share resources across multiple SpriteBatch instances:

```mermaid
graph TD
    subgraph "Device-Level Resources"
        VertexShader["Vertex Shader<br/>SpriteEffect_SpriteVertexShader"]
        PixelShader["Pixel Shader<br/>SpriteEffect_SpritePixelShader"] 
        InputLayout["Input Layout<br/>VertexPositionColorTexture"]
        IndexBuffer["Index Buffer<br/>Triangle list indices"]
        CommonStates["CommonStates<br/>Blend/Depth/Raster states"]
    end
    
    subgraph "Context-Level Resources"
        VertexBuffer["Dynamic Vertex Buffer<br/>VertexPositionColorTexture vertices"]
        ConstantBuffer["Constant Buffer<br/>Transform matrix"]
        DeviceContext["ID3D11DeviceContext<br/>Rendering context"]
    end
    
    subgraph "Per-SpriteBatch Instance"
        SpriteQueue["mSpriteQueue<br/>Pending sprites"]
        SortedSprites["mSortedSprites<br/>Sorted pointers"]
        TextureRefs["mSpriteTextureReferences<br/>Texture refcounts"]
    end
    
    DevicePool["deviceResourcesPool<br/>SharedResourcePool"] --> Device-Level
    ContextPool["contextResourcesPool<br/>SharedResourcePool"] --> Context-Level
```

Sources: [Src/SpriteBatch.cpp:219-226](), [Src/SpriteBatch.cpp:234-293](), [Src/SpriteBatch.cpp:320-373]()

### Vertex Generation and Rendering

Each sprite is converted to 4 vertices forming 2 triangles:

| Vertex Attribute | Source | Purpose |
|------------------|--------|---------|
| Position | Destination rect + transform | Screen position |
| Color | Color parameter | Tint/alpha modulation |
| Texture Coordinate | Source rect in texture | UV mapping |

The `RenderSprite()` function handles complex transformations including rotation, scaling, and sprite effects (flipping).

Sources: [Src/SpriteBatch.cpp:816-928]()

## SpriteFont System

The `SpriteFont` class provides text rendering capabilities by converting text into sprite draw calls using a pre-built font texture atlas.

### Font Data Structure

```mermaid
graph LR
    subgraph "Font Construction"
        MakeSpriteFont["MakeSpriteFont Tool<br/>(External)"] --> SpriteFontFile[".spritefont Binary File"]
        CustomGlyphs["Custom Glyph Array"] --> SpriteFont
        SpriteFontFile --> SpriteFont["SpriteFont Constructor"]
    end
    
    subgraph "SpriteFont::Impl Data"
        GlyphVector["std::vector<Glyph><br/>Sorted by character code"]
        GlyphIndex["std::vector<uint32_t><br/>Character codes for fast lookup"]
        FontTexture["ID3D11ShaderResourceView<br/>Font texture atlas"]
        LineSpacing["float lineSpacing"]
        DefaultGlyph["Glyph* defaultGlyph<br/>Fallback character"]
    end
    
    SpriteFont --> GlyphVector
    SpriteFont --> GlyphIndex
    SpriteFont --> FontTexture
    SpriteFont --> LineSpacing
    SpriteFont --> DefaultGlyph
```

Sources: [Src/SpriteFont.cpp:57-67](), [Src/SpriteFont.cpp:96-161](), [Inc/SpriteFont.h:160-167]()

### Glyph Lookup and Text Layout

The text rendering process involves efficient glyph lookup followed by layout calculations:

```mermaid
flowchart TD
    TextInput["Text String<br/>(UTF-8 or UTF-16)"] --> ConvertUTF8{"UTF-8 Input?"}
    ConvertUTF8 -->|Yes| UTF8Convert["ConvertUTF8()<br/>MultiByteToWideChar()"]
    ConvertUTF8 -->|No| ProcessText["Process Wide Characters"]
    UTF8Convert --> ProcessText
    
    ProcessText --> ForEachGlyph["ForEachGlyph() Template"]
    ForEachGlyph --> CharLoop["For Each Character"]
    
    CharLoop --> SpecialChar{"Special Character?"}
    SpecialChar -->|"\\r"| SkipCR["Skip Carriage Return"]
    SpecialChar -->|"\\n"| NewLine["New Line<br/>x=0, y+=lineSpacing"]
    SpecialChar -->|Regular| FindGlyph["FindGlyph()<br/>Binary search in glyphs"]
    
    FindGlyph --> GlyphFound{"Glyph Found?"}
    GlyphFound -->|Yes| UseGlyph["Use Found Glyph"]
    GlyphFound -->|No| UseDefault["Use defaultGlyph"]
    
    UseGlyph --> LayoutGlyph["Apply glyph metrics:<br/>XOffset, YOffset, XAdvance"]
    UseDefault --> LayoutGlyph
    LayoutGlyph --> ActionCallback["Call action callback<br/>(Draw or Measure)"]
    
    ActionCallback --> CharLoop
    SkipCR --> CharLoop
    NewLine --> CharLoop
```

Sources: [Src/SpriteFont.cpp:251-297](), [Src/SpriteFont.cpp:192-236](), [Src/SpriteFont.cpp:342-369]()

### Text Rendering Integration

SpriteFont converts text layout into SpriteBatch draw calls:

```mermaid
sequenceDiagram
    participant App as Application
    participant SF as SpriteFont
    participant SB as SpriteBatch
    participant Impl as SpriteFont::Impl
    
    App->>SB: Begin()
    App->>SF: DrawString(spriteBatch, text, ...)
    SF->>Impl: ForEachGlyph(text, drawAction)
    
    loop For each glyph
        Impl->>Impl: FindGlyph(character)
        Impl->>Impl: Calculate position + effects
        Impl->>SB: Draw(texture, position, glyph.Subrect, ...)
        SB->>SB: Queue sprite for rendering
    end
    
    App->>SB: End()
    SB->>SB: FlushBatch() - render all sprites
```

Sources: [Src/SpriteFont.cpp:424-478](), [Src/SpriteFont.cpp:458-477]()

## Integration Patterns and Usage

### Basic Usage Pattern

The typical usage follows a Begin/Draw/End pattern:

```cpp
// Initialization (once)
spriteBatch = std::make_unique<SpriteBatch>(deviceContext);
spriteFont = std::make_unique<SpriteFont>(device, L"arial.spritefont");

// Per frame
spriteBatch->Begin();
spriteBatch->Draw(texture, position, Colors::White);
spriteFont->DrawString(spriteBatch.get(), L"Hello World", textPos, Colors::Yellow);
spriteBatch->End();
```

### Performance Considerations

| Optimization | Implementation | Benefit |
|--------------|----------------|---------|
| Texture Batching | Groups sprites by texture in `FlushBatch()` | Minimize texture binding |
| Vertex Buffer Reuse | Ring buffer in `ContextResources` | Reduce allocation overhead |
| Shared Resources | `SharedResourcePool` for shaders/states | Memory efficiency across instances |
| Sprite Sorting | Configurable sort modes | Optimize for transparency or performance |
| Immediate Mode | Direct rendering bypass | Reduce latency for single sprites |

Sources: [Src/SpriteBatch.cpp:632-656](), [Src/SpriteBatch.cpp:730-813](), [Src/SharedResourcePool.h:37-62]()

### Memory Management

Both SpriteBatch and SpriteFont use RAII patterns and shared resource pools:

- Device resources are shared across all instances using the same device
- Context resources are shared across instances using the same device context  
- Font textures and glyph data are managed per-SpriteFont instance
- Vertex buffers use ring-buffer allocation for dynamic data

Sources: [Src/SpriteBatch.cpp:376-389](), [Src/SpriteFont.cpp:372-398](), [Src/SharedResourcePool.h:77-110]()

---

# Page: Geometric Primitives

# Geometric Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/CommonStates.h
- Inc/GeometricPrimitive.h
- Inc/Model.h
- Inc/PrimitiveBatch.h
- Inc/SpriteBatch.h
- Inc/SpriteFont.h
- Inc/VertexTypes.h
- Src/GeometricPrimitive.cpp
- Src/Geometry.cpp
- Src/Model.cpp
- Src/PrimitiveBatch.cpp
- Src/SharedResourcePool.h
- Src/SpriteBatch.cpp
- Src/SpriteFont.cpp

</details>



The Geometric Primitives system in DirectXTK provides two complementary approaches for 3D geometry rendering: **GeometricPrimitive** for pre-defined shapes and **PrimitiveBatch** for custom dynamic geometry. This system enables efficient creation and rendering of both standard 3D objects (cubes, spheres, cylinders) and custom vertex-based geometry with minimal setup.

**GeometricPrimitive** offers factory methods for common 3D shapes with optimized vertex buffers, while **PrimitiveBatch** provides a dynamic batching system for rendering custom geometry with any vertex type. Together, these components support debugging visualization, prototyping, and creating both simple and complex 3D scenes.

## Core Architecture

The Geometric Primitives system consists of two main components: **GeometricPrimitive** for pre-defined shapes with static geometry, and **PrimitiveBatch** for dynamic custom geometry batching.

#### System Overview

```mermaid
graph TD
    subgraph "Geometric Primitives System"
        GP["GeometricPrimitive<br/>Static pre-defined shapes"]
        PB["PrimitiveBatch&lt;TVertex&gt;<br/>Dynamic custom geometry"]
        
        subgraph "GeometricPrimitive Components"
            GPImpl["GeometricPrimitive::Impl"]
            SR["SharedResources"]
            VB1["Static VertexBuffer"]
            IB1["Static IndexBuffer"]
        end
        
        subgraph "PrimitiveBatch Components"
            PBImpl["PrimitiveBatchBase::Impl"]
            VB2["Dynamic VertexBuffer"]
            IB2["Dynamic IndexBuffer"]
        end
        
        GP --> GPImpl
        GPImpl --> SR
        GPImpl --> VB1
        GPImpl --> IB1
        
        PB --> PBImpl
        PBImpl --> VB2
        PBImpl --> IB2
    end
```

#### GeometricPrimitive Class Structure

```mermaid
classDiagram
    class GeometricPrimitive {
        +Draw(world, view, projection, color, texture, wireframe)
        +Draw(effect, inputLayout, alpha, wireframe)
        +DrawInstanced(effect, inputLayout, instanceCount, alpha, wireframe)
        +CreateInputLayout(effect, inputLayout)
        +static CreateCube(deviceContext, size, rhcoords)
        +static CreateSphere(deviceContext, diameter, tessellation, rhcoords)
        +static CreateCustom(deviceContext, vertices, indices)
    }
    
    class "GeometricPrimitive::Impl" {
        -mVertexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mIndexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mIndexCount: UINT
        -mResources: shared_ptr&lt;SharedResources&gt;
        +Initialize(deviceContext, vertices, indices)
        +Draw(world, view, projection, color, texture, wireframe)
    }
    
    class "SharedResources" {
        -mDeviceContext: ComPtr&lt;ID3D11DeviceContext&gt;
        -effect: unique_ptr&lt;BasicEffect&gt;
        -inputLayoutTextured: ComPtr&lt;ID3D11InputLayout&gt;
        -inputLayoutUntextured: ComPtr&lt;ID3D11InputLayout&gt;
        -stateObjects: unique_ptr&lt;CommonStates&gt;
        +PrepareForRendering(alpha, wireframe)
    }
    
    GeometricPrimitive *-- "GeometricPrimitive::Impl"
    "GeometricPrimitive::Impl" *-- "SharedResources"
```

#### PrimitiveBatch Class Structure

```mermaid
classDiagram
    class "PrimitiveBatch&lt;TVertex&gt;" {
        +Draw(topology, vertices, vertexCount)
        +DrawIndexed(topology, indices, indexCount, vertices, vertexCount)
        +DrawLine(v1, v2)
        +DrawTriangle(v1, v2, v3)
        +DrawQuad(v1, v2, v3, v4)
        +Begin()
        +End()
    }
    
    class "PrimitiveBatchBase" {
        +Begin()
        +End()
        #Draw(topology, isIndexed, indices, indexCount, vertexCount, pMappedVertices)
    }
    
    class "PrimitiveBatchBase::Impl" {
        -mDeviceContext: ComPtr&lt;ID3D11DeviceContext&gt;
        -mIndexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mVertexBuffer: ComPtr&lt;ID3D11Buffer&gt;
        -mMaxIndices: size_t
        -mMaxVertices: size_t
        -mVertexSize: size_t
        +Draw(topology, isIndexed, indices, indexCount, vertexCount, pMappedVertices)
        +FlushBatch()
    }
    
    "PrimitiveBatch&lt;TVertex&gt;" --|> "PrimitiveBatchBase"
    "PrimitiveBatchBase" *-- "PrimitiveBatchBase::Impl"
```

Sources: [Inc/GeometricPrimitive.h:47-218](), [Src/GeometricPrimitive.cpp:24-85](), [Inc/PrimitiveBatch.h:49-177](), [Src/PrimitiveBatch.cpp:22-184]()

## Available Primitive Types

The system provides factory methods to create a variety of geometric shapes:

```mermaid
graph TD
    subgraph "GeometricPrimitive Factory Methods"
        Cube["CreateCube()\nA unit cube with equal dimensions"]
        Box["CreateBox()\nA box with custom width/height/depth"]
        Sphere["CreateSphere()\nSphere using latitude/longitude divisions"]
        GeoSphere["CreateGeoSphere()\nGeodetic sphere from subdivided icosahedron"]
        Cylinder["CreateCylinder()\nCylinder with caps"]
        Cone["CreateCone()\nCone with a cap"]
        Torus["CreateTorus()\nTorus (donut shape)"]
        Tetrahedron["CreateTetrahedron()\n4-sided platonic solid"]
        Octahedron["CreateOctahedron()\n8-sided platonic solid"]
        Dodecahedron["CreateDodecahedron()\n12-sided platonic solid"]
        Icosahedron["CreateIcosahedron()\n20-sided platonic solid"]
        Teapot["CreateTeapot()\nUtah teapot"]
        Custom["CreateCustom()\nCustom vertex and index data"]
    end
```

Sources: [Inc/GeometricPrimitive.h:62-113](), [Src/GeometricPrimitive.cpp:417-847]()

## Creation and Rendering Process

The following diagram illustrates how geometric primitives are created and rendered:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GP as "GeometricPrimitive"
    participant Impl as "GeometricPrimitive::Impl"
    participant Compute as "Geometry Computation"
    participant D3D as "ID3D11DeviceContext"
    
    App->>GP: CreateSphere(deviceContext, diameter, tessellation)
    GP->>Compute: ComputeSphere(vertices, indices, parameters)
    Compute-->>GP: Return vertex and index collections
    GP->>Impl: Initialize(deviceContext, vertices, indices)
    Impl->>D3D: CreateBuffer(vertices) -> mVertexBuffer
    Impl->>D3D: CreateBuffer(indices) -> mIndexBuffer
    
    Note over App,D3D: Later, during rendering
    
    App->>GP: Draw(world, view, projection, color, texture)
    GP->>Impl: Draw(world, view, projection, color, texture)
    Impl->>D3D: SetBlendState, SetDepthStencilState, SetRasterizerState
    Impl->>D3D: IASetVertexBuffers(mVertexBuffer)
    Impl->>D3D: IASetIndexBuffer(mIndexBuffer)
    Impl->>D3D: IASetPrimitiveTopology(TRIANGLELIST)
    Impl->>D3D: DrawIndexed(mIndexCount)
```

Sources: [Src/GeometricPrimitive.cpp:160-186](), [Src/GeometricPrimitive.cpp:189-226]()

## Vertex Structures

The two systems use different approaches to vertex data:

#### GeometricPrimitive Vertex Type

`GeometricPrimitive` uses a fixed `VertexPositionNormalTexture` structure:

| Component | Type | Description |
|-----------|------|-------------|
| Position  | XMFLOAT3 | 3D position of the vertex |
| Normal    | XMFLOAT3 | Surface normal vector |
| TextureCoordinate | XMFLOAT2 | UV texture coordinates |

#### PrimitiveBatch Vertex Types

`PrimitiveBatch<TVertex>` is templated and supports any vertex type, including:

| Vertex Type | Components | Use Case |
|-------------|------------|----------|
| `VertexPositionColor` | Position + Color | Colored lines/shapes |
| `VertexPositionTexture` | Position + Texture coordinates | Textured geometry |
| `VertexPositionNormalTexture` | Position + Normal + Texture | Lit textured geometry |
| Custom vertex types | User-defined | Specialized rendering needs |

Sources: [Inc/GeometricPrimitive.h:56](), [Inc/VertexTypes.h:279-310](), [Inc/PrimitiveBatch.h:86-97]()

## Parameters and Customization

Most primitive factory methods accept the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| deviceContext | ID3D11DeviceContext* | DirectX device context for resource creation |
| size/diameter/height | float | Dimensions of the primitive |
| tessellation | size_t | Level of detail for curved surfaces (more divisions) |
| rhcoords | bool | True for right-handed coordinates, false for left-handed |
| invertn | bool | Invert normals (for drawing interior of shapes) |

Sources: [Inc/GeometricPrimitive.h:62-113]()

## Drawing Methods

### GeometricPrimitive Drawing

The `GeometricPrimitive` class provides several drawing methods for static geometry:

1. **Basic drawing with built-in effect:**
   ```cpp
   void Draw(
       FXMMATRIX world,
       CXMMATRIX view, 
       CXMMATRIX projection,
       FXMVECTOR color = Colors::White,
       ID3D11ShaderResourceView* texture = nullptr,
       bool wireframe = false,
       std::function<void()> setCustomState = nullptr
   );
   ```

2. **Drawing with a custom effect:**
   ```cpp
   void Draw(
       IEffect* effect,
       ID3D11InputLayout* inputLayout,
       bool alpha = false, 
       bool wireframe = false,
       std::function<void()> setCustomState = nullptr
   );
   ```

3. **Instanced drawing:**
   ```cpp
   void DrawInstanced(
       IEffect* effect,
       ID3D11InputLayout* inputLayout,
       uint32_t instanceCount,
       bool alpha = false, 
       bool wireframe = false,
       uint32_t startInstanceLocation = 0,
       std::function<void()> setCustomState = nullptr
   );
   ```

### PrimitiveBatch Drawing

The `PrimitiveBatch` class provides methods for dynamic custom geometry:

1. **Batch drawing methods:**
   ```cpp
   void Draw(
       D3D11_PRIMITIVE_TOPOLOGY topology,
       TVertex const* vertices, 
       size_t vertexCount
   );
   
   void DrawIndexed(
       D3D11_PRIMITIVE_TOPOLOGY topology,
       uint16_t const* indices, 
       size_t indexCount,
       TVertex const* vertices, 
       size_t vertexCount
   );
   ```

2. **Convenience methods:**
   ```cpp
   void DrawLine(TVertex const& v1, TVertex const& v2);
   void DrawTriangle(TVertex const& v1, TVertex const& v2, TVertex const& v3);
   void DrawQuad(TVertex const& v1, TVertex const& v2, TVertex const& v3, TVertex const& v4);
   ```

3. **Batch control:**
   ```cpp
   void Begin();  // Start a batch
   void End();    // Flush and end the batch
   ```

Sources: [Inc/GeometricPrimitive.h:176-197](), [Src/GeometricPrimitive.cpp:189-318](), [Inc/PrimitiveBatch.h:105-176](), [Src/PrimitiveBatch.cpp:187-230]()

## Resource Management

Both systems use different resource management strategies optimized for their use cases:

#### GeometricPrimitive Resource Management

```mermaid
graph TD
    subgraph "GeometricPrimitive Resources"
        GP["GeometricPrimitive"]
        SR["SharedResources"]
        SRP["SharedResourcePool"]
        
        GP -->|owns| VB1["Static VertexBuffer"]
        GP -->|owns| IB1["Static IndexBuffer"]
        GP -->|references| SR
        
        SR -->|owns| "BasicEffect"
        SR -->|owns| "CommonStates"
        SR -->|owns| "InputLayout"
        
        SRP -->|manages| SR
        SRP -.->|one per device context| "DeviceContext"
    end
```

#### PrimitiveBatch Resource Management

```mermaid
graph TD
    subgraph "PrimitiveBatch Resources"
        PB["PrimitiveBatch"]
        PBImpl["PrimitiveBatchBase::Impl"]
        
        PB --> PBImpl
        PBImpl -->|owns| VB2["Dynamic VertexBuffer"]
        PBImpl -->|owns| IB2["Dynamic IndexBuffer"]
        PBImpl -->|uses| DC["ID3D11DeviceContext"]
        
        VB2 -.->|D3D11_USAGE_DYNAMIC| "CPU Write Access"
        IB2 -.->|D3D11_USAGE_DYNAMIC| "CPU Write Access"
    end
```

**Key Differences:**
- **GeometricPrimitive**: Static buffers with shared effects and state objects via `SharedResourcePool`
- **PrimitiveBatch**: Dynamic buffers per instance with direct device context usage
- **GeometricPrimitive**: Optimized for repeated rendering of the same geometry
- **PrimitiveBatch**: Optimized for dynamic geometry that changes every frame

Sources: [Src/GeometricPrimitive.cpp:85-121](), [Src/SharedResourcePool.h:22-110](), [Src/PrimitiveBatch.cpp:115-184]()

## Integration with DirectXTK

Geometric Primitives integrate with other DirectXTK components:

```mermaid
graph TD
    subgraph "DirectXTK System Integration"
        GP["GeometricPrimitive"]
        
        IEffect["IEffect Interface"]
        BasicEffect["BasicEffect"]
        VertexTypes["VertexPositionNormalTexture"]
        CommonStates["CommonStates"]
        BufferHelpers["BufferHelpers"]
        
        GP -->|implements drawing with| IEffect
        GP -->|uses by default| BasicEffect
        GP -->|uses| VertexTypes
        GP -->|uses| CommonStates
        GP -->|uses| BufferHelpers
    end
```

- Uses `IEffect` for shader abstraction
- Uses `BasicEffect` as the default effect for rendering
- Uses `VertexPositionNormalTexture` for storing geometry data
- Uses `CommonStates` for standard DirectX state objects
- Uses `BufferHelpers` for creating vertex and index buffers

Sources: [Src/GeometricPrimitive.cpp:11-18](), [Inc/GeometricPrimitive.h:12-19]()

## Usage Examples

### GeometricPrimitive Examples

#### Basic Usage
```cpp
// Create a sphere
auto sphere = GeometricPrimitive::CreateSphere(deviceContext);

// In your render loop
sphere->Draw(worldMatrix, viewMatrix, projectionMatrix, Colors::White);
```

#### Custom Effect
```cpp
// Create a cube
auto cube = GeometricPrimitive::CreateCube(deviceContext);

// Create and setup a custom effect
auto effect = std::make_shared<BasicEffect>(device);
effect->EnableDefaultLighting();
effect->SetTextureEnabled(true);
effect->SetTexture(textureSRV);

// Create input layout for the effect
ComPtr<ID3D11InputLayout> inputLayout;
cube->CreateInputLayout(effect.get(), inputLayout.GetAddressOf());

// Draw with custom effect
cube->Draw(effect.get(), inputLayout.Get(), false, false);
```

#### Instanced Rendering
```cpp
// Create a primitive
auto cylinder = GeometricPrimitive::CreateCylinder(deviceContext);

// Draw multiple instances
cylinder->DrawInstanced(
    effect.get(),
    inputLayout.Get(),
    100,  // 100 instances
    false,  // not using alpha blending
    false   // not wireframe
);
```

### PrimitiveBatch Examples

#### Basic Dynamic Geometry
```cpp
// Create a batch for colored vertices
PrimitiveBatch<VertexPositionColor> batch(deviceContext);

// Prepare vertex data
VertexPositionColor vertices[] = {
    { XMFLOAT3(-1, -1, 0), XMFLOAT4(1, 0, 0, 1) },  // Red
    { XMFLOAT3( 1, -1, 0), XMFLOAT4(0, 1, 0, 1) },  // Green
    { XMFLOAT3( 0,  1, 0), XMFLOAT4(0, 0, 1, 1) }   // Blue
};

// In your render loop
batch.Begin();
batch.Draw(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST, vertices, 3);
batch.End();
```

#### Convenience Methods
```cpp
PrimitiveBatch<VertexPositionColor> batch(deviceContext);

VertexPositionColor v1(XMFLOAT3(-1, 0, 0), XMFLOAT4(1, 0, 0, 1));
VertexPositionColor v2(XMFLOAT3( 1, 0, 0), XMFLOAT4(0, 1, 0, 1));

batch.Begin();
batch.DrawLine(v1, v2);  // Draw a line
batch.End();
```

#### Indexed Drawing
```cpp
PrimitiveBatch<VertexPositionColor> batch(deviceContext);

VertexPositionColor vertices[4] = { /* quad vertices */ };
uint16_t indices[] = { 0, 1, 2, 0, 2, 3 };

batch.Begin();
batch.DrawIndexed(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST, 
                  indices, 6, vertices, 4);
batch.End();
```

## Performance Considerations

### GeometricPrimitive Performance
- Use appropriate tessellation values - higher values give smoother curves but more geometry
- Use instanced rendering when drawing multiple copies of the same primitive
- Resources are efficiently pooled per device context to avoid redundant allocations
- Static geometry is optimized for repeated rendering with minimal CPU overhead

### PrimitiveBatch Performance
- Batch multiple primitives between `Begin()` and `End()` calls to reduce draw calls
- Default batch size is 2048 vertices - adjust constructor parameters for larger batches
- Use appropriate primitive topologies (`TRIANGLELIST`, `LINELIST`) for efficient batching
- Dynamic buffer mapping has CPU overhead - avoid for static geometry

### Choosing Between Systems
- **Use GeometricPrimitive** for: Static shapes, repeated rendering, standard 3D objects
- **Use PrimitiveBatch** for: Dynamic geometry, custom vertex formats, debug visualization, procedural content

Sources: [Src/GeometricPrimitive.cpp:92-121](), [Inc/PrimitiveBatch.h:89-97](), [Src/PrimitiveBatch.cpp:115-184]()

## Related Components

- For sprite (2D) rendering, see [SpriteBatch and SpriteFont](#2.2.1)
- For custom dynamic geometry, see [PrimitiveBatch](#5.3)
- For loading model files, see [Model Loading and Rendering](#2.4)
- For effects used in rendering, see [Effects System](#2.3)

Sources: [Inc/GeometricPrimitive.h:47-218](), [Src/GeometricPrimitive.cpp:24-85]()

---

# Page: Effects System

# Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/AlphaTestEffect.cpp
- Src/BasicEffect.cpp
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffect.cpp
- Src/DGSLEffectFactory.cpp
- Src/DebugEffect.cpp
- Src/DualPostProcess.cpp
- Src/DualTextureEffect.cpp
- Src/EffectFactory.cpp
- Src/EnvironmentMapEffect.cpp
- Src/NormalMapEffect.cpp
- Src/PBREffect.cpp
- Src/PBREffectFactory.cpp
- Src/SkinnedEffect.cpp
- Src/ToneMapPostProcess.cpp

</details>



The Effects System in DirectXTK provides a collection of shader effect implementations that encapsulate common rendering capabilities for DirectX 11 applications. This system offers a high-level abstraction layer for working with DirectX shaders, making it easier to implement common rendering techniques without having to write and manage shader code directly. For information about loading and rendering 3D models with these effects, see [Model Loading and Rendering](#2.4).

## Architecture Overview

The Effects System is built around a set of interfaces and abstract classes that define common shader functionality, with concrete implementations for specific rendering techniques.

### Core Effects Interface Hierarchy

```mermaid
classDiagram
    class IEffect {
        <<interface>>
        +Apply(ID3D11DeviceContext*)
        +GetVertexShaderBytecode(void**, size_t*)
    }
    
    class IEffectMatrices {
        <<interface>>
        +SetWorld(FXMMATRIX)
        +SetView(FXMMATRIX)
        +SetProjection(FXMMATRIX)
        +SetMatrices(FXMMATRIX, CXMMATRIX, CXMMATRIX)
    }
    
    class IEffectLights {
        <<interface>>
        +SetLightingEnabled(bool)
        +SetPerPixelLighting(bool)
        +SetAmbientLightColor(FXMVECTOR)
        +SetLightEnabled(int, bool)
        +SetLightDirection(int, FXMVECTOR)
        +EnableDefaultLighting()
        MaxDirectionalLights = 3
    }
    
    class IEffectFog {
        <<interface>>
        +SetFogEnabled(bool)
        +SetFogStart(float)
        +SetFogEnd(float)
        +SetFogColor(FXMVECTOR)
    }
    
    class IEffectSkinning {
        <<interface>>
        +SetWeightsPerVertex(int)
        +SetBoneTransforms(XMMATRIX*, size_t)
        +ResetBoneTransforms()
        MaxBones = 72
    }
    
    class BasicEffect {
        +SetDiffuseColor(FXMVECTOR)
        +SetEmissiveColor(FXMVECTOR)
        +SetSpecularColor(FXMVECTOR)
        +SetVertexColorEnabled(bool)
        +SetTextureEnabled(bool)
        +SetTexture(ID3D11ShaderResourceView*)
    }
    
    class AlphaTestEffect {
        +SetAlphaFunction(D3D11_COMPARISON_FUNC)
        +SetReferenceAlpha(int)
        +SetTexture(ID3D11ShaderResourceView*)
    }
    
    class DualTextureEffect {
        +SetTexture(ID3D11ShaderResourceView*)
        +SetTexture2(ID3D11ShaderResourceView*)
    }
    
    class EnvironmentMapEffect {
        +SetEnvironmentMap(ID3D11ShaderResourceView*)
        +SetMode(Mapping)
        +SetEnvironmentMapAmount(float)
        +SetFresnelFactor(float)
    }
    
    class SkinnedEffect {
        +SetTexture(ID3D11ShaderResourceView*)
    }
    
    class DGSLEffect {
        +SetAmbientColor(FXMVECTOR)
        +SetUVTransform(FXMMATRIX)
        +SetViewport(float, float)
        +SetTime(float)
        +SetTexture(int, ID3D11ShaderResourceView*)
        MaxTextures = 8
        MaxDirectionalLights = 4
    }
    
    class NormalMapEffect {
        +SetNormalTexture(ID3D11ShaderResourceView*)
        +SetSpecularTexture(ID3D11ShaderResourceView*)
        +SetInstancingEnabled(bool)
    }
    
    class PBREffect {
        +SetConstantAlbedo(FXMVECTOR)
        +SetConstantMetallic(float)
        +SetConstantRoughness(float)
        +SetAlbedoTexture(ID3D11ShaderResourceView*)
        +SetNormalTexture(ID3D11ShaderResourceView*)
        +SetRMATexture(ID3D11ShaderResourceView*)
        +SetIBLTextures(ID3D11ShaderResourceView*, int, ID3D11ShaderResourceView*)
        +SetVelocityGeneration(bool)
    }
    
    IEffect <|-- BasicEffect
    IEffect <|-- AlphaTestEffect
    IEffect <|-- DualTextureEffect
    IEffect <|-- EnvironmentMapEffect
    IEffect <|-- SkinnedEffect
    IEffect <|-- DGSLEffect
    IEffect <|-- NormalMapEffect
    IEffect <|-- PBREffect
    
    IEffectMatrices <|.. BasicEffect
    IEffectLights <|.. BasicEffect
    IEffectFog <|.. BasicEffect
    
    IEffectMatrices <|.. AlphaTestEffect
    IEffectFog <|.. AlphaTestEffect
    
    IEffectMatrices <|.. DualTextureEffect
    IEffectFog <|.. DualTextureEffect
    
    IEffectMatrices <|.. EnvironmentMapEffect
    IEffectLights <|.. EnvironmentMapEffect
    IEffectFog <|.. EnvironmentMapEffect
    
    IEffectMatrices <|.. SkinnedEffect
    IEffectLights <|.. SkinnedEffect
    IEffectFog <|.. SkinnedEffect
    IEffectSkinning <|.. SkinnedEffect
    
    IEffectMatrices <|.. DGSLEffect
    IEffectLights <|.. DGSLEffect
    
    IEffectMatrices <|.. NormalMapEffect
    IEffectLights <|.. NormalMapEffect
    IEffectFog <|.. NormalMapEffect
    
    IEffectMatrices <|.. PBREffect
    IEffectLights <|.. PBREffect
```

Sources: [Inc/Effects.h:57-75](), [Inc/Effects.h:79-96](), [Inc/Effects.h:100-125](), [Inc/Effects.h:129-146](), [Inc/Effects.h:150-168](), [Inc/Effects.h:172-806]()

## Core Interfaces

The Effects System is built on a set of interfaces that define common functionality:

### IEffect

The base interface for all effects, which defines the core methods:

```cpp
void Apply(ID3D11DeviceContext* deviceContext);
void GetVertexShaderBytecode(void const** pShaderByteCode, size_t* pByteCodeLength);
```

The `Apply` method sets all shader parameters and applies the effect to the device context. The `GetVertexShaderBytecode` method is used for input layout creation.

Sources: [Inc/Effects.h:57-75]()

### IEffectMatrices

Interface for effects with world, view, and projection matrices:

```cpp
void SetWorld(FXMMATRIX value);
void SetView(FXMMATRIX value);
void SetProjection(FXMMATRIX value);
void SetMatrices(FXMMATRIX world, CXMMATRIX view, CXMMATRIX projection);
```

Sources: [Inc/Effects.h:79-96]()

### IEffectLights

Interface for effects that support directional lighting with up to 3 lights:

```cpp
void SetLightingEnabled(bool value);
void SetPerPixelLighting(bool value);
void SetAmbientLightColor(FXMVECTOR value);
void SetLightEnabled(int whichLight, bool value);
void SetLightDirection(int whichLight, FXMVECTOR value);
void SetLightDiffuseColor(int whichLight, FXMVECTOR value);
void SetLightSpecularColor(int whichLight, FXMVECTOR value);
void EnableDefaultLighting();
```

Sources: [Inc/Effects.h:100-125]()

### IEffectFog

Interface for effects that support fog:

```cpp
void SetFogEnabled(bool value);
void SetFogStart(float value);
void SetFogEnd(float value);
void SetFogColor(FXMVECTOR value);
```

Sources: [Inc/Effects.h:129-146]()

### IEffectSkinning

Interface for effects that support skinned animation with up to 72 bones:

```cpp
void SetWeightsPerVertex(int value);
void SetBoneTransforms(XMMATRIX const* value, size_t count);
void ResetBoneTransforms();
```

Sources: [Inc/Effects.h:150-168]()

## Built-in Effects

DirectXTK provides several built-in effect implementations that cater to different rendering requirements:

| Effect | Description | Key Features | Interfaces Implemented |
|--------|-------------|--------------|------------------------|
| `BasicEffect` | General-purpose effect with lighting and texturing | Vertex/pixel lighting, fog, specular, biased normals | `IEffectMatrices`, `IEffectLights`, `IEffectFog` |
| `AlphaTestEffect` | Per-pixel alpha testing with customizable comparison functions | Alpha comparison modes (Less, Greater, Equal, etc.) | `IEffectMatrices`, `IEffectFog` |
| `DualTextureEffect` | Two-layer multitexturing for lightmaps and detail textures | Dual texture blending, vertex colors | `IEffectMatrices`, `IEffectFog` |
| `EnvironmentMapEffect` | Cubic, spherical, and dual-parabola environment mapping | Fresnel effects, environment map amount control | `IEffectMatrices`, `IEffectLights`, `IEffectFog` |
| `SkinnedEffect` | Skeletal animation with up to 72 bones | Bone transforms, weights per vertex (1, 2, or 4) | `IEffectMatrices`, `IEffectLights`, `IEffectFog`, `IEffectSkinning` |
| `DGSLEffect` | Visual Studio Shader Designer integration | Custom pixel shaders, up to 8 textures, UV transforms | `IEffectMatrices`, `IEffectLights` |
| `NormalMapEffect` | Normal mapping with optional specular maps | Normal + specular textures, instancing support | `IEffectMatrices`, `IEffectLights`, `IEffectFog` |
| `PBREffect` | Physically-Based Rendering with Image-Based Lighting | Metallic/roughness workflow, IBL, velocity buffers | `IEffectMatrices`, `IEffectLights` |
| `DebugEffect` | Visualization of normals, tangents, and lighting | Hemisphere ambient, RGB normal/tangent display | `IEffectMatrices` |

Sources: [Inc/Effects.h:172-240](), [Inc/Effects.h:245-297](), [Inc/Effects.h:302-351](), [Inc/Effects.h:356-433](), [Inc/Effects.h:438-509](), [Inc/Effects.h:513-592](), [Inc/Effects.h:617-696](), [Inc/Effects.h:722-806](), [Src/DebugEffect.cpp:42-61]()

## Post-Processing Effects

DirectXTK includes a comprehensive post-processing system built around the `IPostProcess` interface, providing screen-space effects for tone mapping, blur, bloom, and image manipulation.

### Post-Processing Interface Hierarchy

```mermaid
classDiagram
    class IPostProcess {
        <<interface>>
        +Process(ID3D11DeviceContext*, function)
    }
    
    class BasicPostProcess {
        +SetEffect(Effect)
        +SetSourceTexture(ID3D11ShaderResourceView*)
        +SetGaussianParameter(float, float, float)
        +SetBloomExtractParameter(float)
        +SetBloomBlurParameters(bool, float, float)
        Effect_Copy
        Effect_Monochrome
        Effect_Sepia
        Effect_DownScale_2x2
        Effect_DownScale_4x4
        Effect_GaussianBlur_5x5
        Effect_BloomExtract
        Effect_BloomBlur
    }
    
    class ToneMapPostProcess {
        +SetHDRSourceTexture(ID3D11ShaderResourceView*)
        +SetExposure(float)
        +SetST2084Parameter(float)
        +SetColorRotation(CXMMATRIX)
        +SetOperator(Operator)
        Operator_None
        Operator_Saturate
        Operator_Reinhard
        Operator_ACESFilmic
    }
    
    class DualPostProcess {
        +SetSourceTexture(ID3D11ShaderResourceView*)
        +SetSourceTexture2(ID3D11ShaderResourceView*)
        +SetMergeParameters(float, float)
        +SetBloomCombineParameters(float, float, float, float)
        +SetEffect(Effect)
        Effect_Merge
        Effect_BloomCombine
    }
    
    IPostProcess <|-- BasicPostProcess
    IPostProcess <|-- ToneMapPostProcess
    IPostProcess <|-- DualPostProcess
```

### Post-Processing Effect Types

| Effect Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `BasicPostProcess` | General image processing and bloom effects | `SetEffect()`, `SetGaussianParameter()`, `SetBloomExtractParameter()` |
| `ToneMapPostProcess` | HDR to SDR conversion with multiple operators | `SetOperator()`, `SetExposure()`, `SetST2084Parameter()` |
| `DualPostProcess` | Combines two textures using merge or bloom combine | `SetSourceTexture2()`, `SetMergeParameters()`, `SetBloomCombineParameters()` |

Sources: [Inc/PostProcess.h:49-65](), [Inc/PostProcess.h:70-196](), [Inc/PostProcess.h:199-273](), [Inc/PostProcess.h:276-332]()

## Effect Creation and Resource Management

```mermaid
flowchart TD
    subgraph "Factory Classes"
        EffectFactory["EffectFactory"]
        DGSLEffectFactory["DGSLEffectFactory"]
        PBREffectFactory["PBREffectFactory"]
    end
    
    subgraph "Shared Resource Pools"
        TextureCache["TextureCache<br/>map&lt;wstring, ComPtr&lt;ID3D11ShaderResourceView&gt;&gt;"]
        EffectCache["EffectCache<br/>map&lt;wstring, shared_ptr&lt;IEffect&gt;&gt;"]
        ShaderCache["ShaderCache<br/>map&lt;wstring, ComPtr&lt;ID3D11PixelShader&gt;&gt;"]
        DeviceResources["DeviceResources<br/>SharedResourcePool per device"]
    end
    
    subgraph "Effect Implementations"
        BasicEffect["BasicEffect"]
        NormalMapEffect["NormalMapEffect"]
        DualTextureEffect["DualTextureEffect"]
        SkinnedEffect["SkinnedEffect"]
        DGSLEffect["DGSLEffect"]
        PBREffect["PBREffect"]
        DebugEffect["DebugEffect"]
    end
    
    EffectFactory -->|"CreateEffect(EffectInfo)"| BasicEffect
    EffectFactory -->|"CreateEffect(EffectInfo)"| NormalMapEffect
    EffectFactory -->|"CreateEffect(EffectInfo)"| DualTextureEffect
    EffectFactory -->|"CreateEffect(EffectInfo)"| SkinnedEffect
    
    DGSLEffectFactory -->|"CreateDGSLEffect(DGSLEffectInfo)"| DGSLEffect
    PBREffectFactory -->|"CreateEffect(EffectInfo)"| PBREffect
    
    EffectFactory -->|"CreateTexture(name, deviceContext)"| TextureCache
    DGSLEffectFactory -->|"CreateTexture(name, deviceContext)"| TextureCache
    DGSLEffectFactory -->|"CreatePixelShader(name)"| ShaderCache
    PBREffectFactory -->|"CreateTexture(name, deviceContext)"| TextureCache
    
    EffectFactory -.->|"Impl::instancePool"| DeviceResources
    DGSLEffectFactory -.->|"Impl::instancePool"| DeviceResources
    PBREffectFactory -.->|"Impl::instancePool"| DeviceResources
    
    EffectFactory -.->|"mEffectCache, mEffectCacheSkinning"| EffectCache
    DGSLEffectFactory -.->|"mEffectCache, mEffectCacheSkinning"| EffectCache
    PBREffectFactory -.->|"mEffectCache, mEffectCacheSkinning"| EffectCache
```

Sources: [Src/EffectFactory.cpp:58-113](), [Src/EffectFactory.cpp:483-549](), [Src/DGSLEffectFactory.cpp:29-74](), [Src/DGSLEffectFactory.cpp:543-622](), [Src/PBREffectFactory.cpp:88-133]()

### Effect Factories

The Effects System includes factories that handle the creation and resource management of effects:

1. **EffectFactory**: Creates BasicEffect, NormalMapEffect, DualTextureEffect, and SkinnedEffect instances
2. **DGSLEffectFactory**: Creates DGSLEffect instances for Visual Studio Shader Designer materials
3. **PBREffectFactory**: Creates PBREffect instances for physically-based rendering

These factories provide methods to create effects based on material information and to load textures from disk. They also implement resource sharing to avoid duplicate loading of the same textures or recreating identical effects.

#### EffectFactory

The `EffectFactory` class provides methods to create effects and manage resources:

```cpp
std::shared_ptr<IEffect> CreateEffect(const EffectInfo& info, ID3D11DeviceContext* deviceContext);
void CreateTexture(const wchar_t* name, ID3D11DeviceContext* deviceContext, ID3D11ShaderResourceView** textureView);
void ReleaseCache();
void SetSharing(bool enabled);
void EnableNormalMapEffect(bool enabled);
void EnableForceSRGB(bool forceSRGB);
void SetDirectory(const wchar_t* path);
```

Sources: [Src/EffectFactory.cpp:483-550]()

The `EffectInfo` structure contains material properties and texture names used to configure the effect. The factory method `CreateEffect()` uses this information to select the appropriate effect type and configure its properties:

```cpp
// Effect selection logic in EffectFactory::Impl::CreateEffect
if (info.enableSkinning) {
    if (info.enableNormalMaps && mUseNormalMapEffect) {
        // SkinnedNormalMapEffect
        auto effect = std::make_shared<SkinnedNormalMapEffect>(mDevice.Get());
        // Set textures: diffuse, specular, normal
    } else {
        // SkinnedEffect  
        auto effect = std::make_shared<SkinnedEffect>(mDevice.Get());
    }
} else if (info.enableDualTexture) {
    // DualTextureEffect
    auto effect = std::make_shared<DualTextureEffect>(mDevice.Get());
} else if (info.enableNormalMaps && mUseNormalMapEffect) {
    // NormalMapEffect
    auto effect = std::make_shared<NormalMapEffect>(mDevice.Get());
} else {
    // BasicEffect
    auto effect = std::make_shared<BasicEffect>(mDevice.Get());
}
```

The factory implements resource sharing and caching through multiple cache maps and a shared instance pool:

```cpp
// EffectFactory::Impl internal structure
struct Impl {
    wchar_t mPath[MAX_PATH];
    ComPtr<ID3D11Device> mDevice;
    
    // Separate caches for different effect types
    EffectCache mEffectCache;                // BasicEffect
    EffectCache mEffectCacheSkinning;        // SkinnedEffect  
    EffectCache mEffectCacheDualTexture;     // DualTextureEffect
    EffectCache mEffectNormalMap;            // NormalMapEffect
    EffectCache mEffectNormalMapSkinned;     // SkinnedNormalMapEffect
    TextureCache mTextureCache;              // Shared textures
    
    bool mSharing;                           // Enable/disable caching
    bool mUseNormalMapEffect;                // Feature level 10.0+ required
    bool mForceSRGB;                         // SRGB texture loading
    
    static SharedResourcePool<ID3D11Device*, Impl> instancePool;
};
```

Sources: [Src/EffectFactory.cpp:121-373](), [Src/EffectFactory.cpp:58-113]()

#### DGSLEffectFactory

The `DGSLEffectFactory` extends `EffectFactory` with support for DGSL (DirectX Graphics Shader Language) effects from Visual Studio's Shader Designer. It provides additional functionality for loading custom pixel shaders and supports up to 8 textures per material:

```cpp
std::shared_ptr<IEffect> CreateDGSLEffect(const DGSLEffectInfo& info, ID3D11DeviceContext* deviceContext);
void CreatePixelShader(const wchar_t* shader, ID3D11PixelShader** pixelShader);
```

The `DGSLEffectInfo` structure extends `EffectInfo` with additional texture slots:

```cpp
struct DGSLEffectInfo : public EffectInfo {
    const wchar_t* pixelShader;
    const wchar_t* textures[4];  // Additional texture slots beyond base textures
    static constexpr int BaseTextureOffset = 4;  // Offset for additional textures
};
```

The factory automatically detects shader types by filename patterns (lambert, phong, unlit) and configures lighting accordingly.

#### PBREffectFactory  

The `PBREffectFactory` creates `PBREffect` instances for physically-based rendering workflows:

```cpp
std::shared_ptr<IEffect> CreateEffect(const EffectInfo& info, ID3D11DeviceContext* deviceContext);
void CreateTexture(const wchar_t* name, ID3D11DeviceContext* deviceContext, ID3D11ShaderResourceView** textureView);
void SetSharing(bool enabled);
void EnableForceSRGB(bool forceSRGB);
void SetDirectory(const wchar_t* path);
```

The PBR factory interprets texture assignments differently:
- `diffuseTexture` → Albedo texture
- `specularTexture` → Roughness/Metallic/AO (RMA) texture  
- `normalTexture` → Normal map
- `emissiveTexture` → Emissive texture

For non-textured materials, it converts specular power to roughness using the formula: `roughness = pow(2.0f / (specularPower + 2.0f), 0.25f)`.

Sources: [Src/DGSLEffectFactory.cpp:29-74](), [Src/DGSLEffectFactory.cpp:177-374](), [Src/PBREffectFactory.cpp:88-254](), [Src/PBREffectFactory.cpp:23-85]()

## Using Effects with DirectXTK Components

Effects in DirectXTK integrate with various rendering components:

```mermaid
flowchart TD
    subgraph "Graphics Components"
        Model["Model"]
        ModelMesh["ModelMesh"]
        ModelMeshPart["ModelMeshPart"]
        GeometricPrimitive["GeometricPrimitive"]
        PrimitiveBatch["PrimitiveBatch"]
    end
    
    subgraph "Effects System"
        IEffect["IEffect"]
        BasicEffect["BasicEffect"]
        NormalMapEffect["NormalMapEffect"]
        SkinnedEffect["SkinnedEffect"]
        DGSLEffect["DGSLEffect"]
        PBREffect["PBREffect"]
    end
    
    subgraph "Effect Factories"
        EffectFactory["EffectFactory"]
        DGSLEffectFactory["DGSLEffectFactory"]
        PBREffectFactory["PBREffectFactory"]
    end
    
    Model -->|"contains"| ModelMesh
    ModelMesh -->|"contains"| ModelMeshPart
    ModelMeshPart -->|"uses"| IEffect
    
    GeometricPrimitive -->|"Draw(IEffect)"| IEffect
    PrimitiveBatch -->|"Draw with"| IEffect
    
    EffectFactory -->|"creates"| BasicEffect
    EffectFactory -->|"creates"| NormalMapEffect
    EffectFactory -->|"creates"| SkinnedEffect
    DGSLEffectFactory -->|"creates"| DGSLEffect
    PBREffectFactory -->|"creates"| PBREffect
    
    IEffect <|-- BasicEffect
    IEffect <|-- NormalMapEffect
    IEffect <|-- SkinnedEffect
    IEffect <|-- DGSLEffect
    IEffect <|-- PBREffect
```

Sources: [Inc/Model.h:123-172](), [Inc/GeometricPrimitive.h:175-202](), [Inc/PrimitiveBatch.h:86-129]()

### Model Rendering

DirectXTK models use effects for rendering:

1. Each `ModelMeshPart` can have an associated effect
2. When drawing a model, the effects are applied to the corresponding mesh parts
3. Effects can be customized or replaced using the `ModifyEffect` method

```cpp
// Create a model with effects
std::unique_ptr<Model> model = Model::CreateFromCMO(device, L"model.cmo", fxFactory);

// Draw the model
model->Draw(deviceContext, commonStates, world, view, projection);

// Access and modify an effect
auto& meshPart = model->meshes[0]->meshParts[0];
auto basicEffect = std::dynamic_pointer_cast<BasicEffect>(meshPart->effect);
if (basicEffect)
{
    basicEffect->SetDiffuseColor(Colors::Red);
}
```

Sources: [Inc/Model.h:148-172](), [Inc/Model.h:264-287]()

### Geometric Primitives

Geometric primitives can also be rendered with custom effects:

```cpp
// Create a geometric primitive
auto sphere = GeometricPrimitive::CreateSphere(deviceContext);

// Create an effect
auto effect = std::make_shared<BasicEffect>(device);
effect->SetLightingEnabled(true);
effect->EnableDefaultLighting();

// Create an input layout for the effect
ComPtr<ID3D11InputLayout> inputLayout;
sphere->CreateInputLayout(effect.get(), inputLayout.GetAddressOf());

// Draw the primitive with the custom effect
sphere->Draw(effect.get(), inputLayout.get());
```

Sources: [Inc/GeometricPrimitive.h:175-202]()

### PrimitiveBatch

The `PrimitiveBatch` class can be used with effects to draw custom geometry:

```cpp
// Create a primitive batch
PrimitiveBatch<VertexPositionNormalTexture> batch(deviceContext);

// Create and configure an effect
auto effect = std::make_shared<BasicEffect>(device);
effect->SetLightingEnabled(true);
effect->EnableDefaultLighting();

// Create an input layout
void const* shaderByteCode;
size_t byteCodeLength;
effect->GetVertexShaderBytecode(&shaderByteCode, &byteCodeLength);

ComPtr<ID3D11InputLayout> inputLayout;
device->CreateInputLayout(VertexPositionNormalTexture::InputElements,
                          VertexPositionNormalTexture::InputElementCount,
                          shaderByteCode, byteCodeLength,
                          inputLayout.GetAddressOf());

// Draw with the effect
effect->Apply(deviceContext);
deviceContext->IASetInputLayout(inputLayout.Get());

batch.Begin();
// Draw vertices
batch.End();
```

Sources: [Inc/PrimitiveBatch.h:86-129]()

## Effect Implementation Details

The Effects System uses several advanced techniques to efficiently implement shader effects:

### Shader Permutations and Resource Management

Each effect supports multiple shader permutations to handle different feature combinations. The `GetCurrentShaderPermutation()` method determines which shader variant to use based on current settings.

#### Shader Permutation Examples

**BasicEffect** supports 56 shader permutations across 32 vertex shaders and 10 pixel shaders:

```cpp
// BasicEffect permutation calculation
int BasicEffect::Impl::GetCurrentShaderPermutation() const noexcept {
    int permutation = 0;
    
    if (!fog.enabled) permutation += 1;           // Fog optimization
    if (vertexColorEnabled) permutation += 2;     // Vertex colors
    if (textureEnabled) permutation += 4;         // Texture mapping
    if (preferPerPixelLighting) permutation += 8; // Pixel vs vertex lighting
    if (biasedVertexNormals) permutation += 16;   // Compressed normals
    
    // Additional permutations for lighting combinations...
    return permutation;
}
```

**DGSLEffect** uses a different permutation strategy with vertex and pixel shader selection:

```cpp
// DGSLEffect vertex shader permutation
int DGSLEffect::Impl::GetCurrentVSPermutation() const noexcept {
    int permutation = (vertexColorEnabled) ? 1 : 0;
    
    if (weightsPerVertex > 0) {
        permutation += 2;  // Skinning enabled
        if (weightsPerVertex == 2) permutation += 2;
        else if (weightsPerVertex == 4) permutation += 4;
    }
    
    return permutation;
}

// DGSLEffect pixel shader permutation  
int DGSLEffect::Impl::GetCurrentPSPermutation() const noexcept {
    int permutation = 0;
    
    if (constants.light.ActiveLights > 0) {
        permutation = (specularEnabled) ? 2 : 1;  // Lighting type
    }
    
    if (textureEnabled) permutation += 3;        // Texture variants
    if (alphaDiscardEnabled) permutation += 6;   // Alpha discard
    
    return permutation;
}
```

#### DeviceResources and Shader Caching

Effects use a `SharedResourcePool` pattern to share compiled shaders across effect instances:

```cpp
// Example from BasicEffect
class DeviceResources : protected EffectDeviceResources {
    ComPtr<ID3D11VertexShader> mVertexShaders[BasicEffectTraits::VertexShaderCount];
    ComPtr<ID3D11PixelShader> mPixelShaders[BasicEffectTraits::PixelShaderCount];
    
    ID3D11VertexShader* GetVertexShader(int permutation) {
        return DemandCreateVertexShader(mVertexShaders[permutation], 
                                      VertexShaderBytecode[permutation]);
    }
};

static SharedResourcePool<ID3D11Device*, DeviceResources> deviceResourcesPool;
```

Sources: [Src/BasicEffect.cpp:305-348](), [Src/DGSLEffect.cpp:560-599](), [Src/NormalMapEffect.cpp:334-377](), [Src/PBREffect.cpp:307-332](), [Src/BasicEffect.cpp:471-517]()

### Constant Buffers and Shader Constants

Effects use constant buffers to efficiently pass data to shaders. Each effect defines its own constant buffer layout that must match the corresponding HLSL shader:

#### Effect Constant Buffer Layouts

**BasicEffect** uses a single constant buffer with standard lighting and fog parameters:

```cpp
struct BasicEffectConstants {
    XMVECTOR diffuseColor;
    XMVECTOR emissiveColor;
    XMVECTOR specularColorAndPower;
    
    XMVECTOR lightDirection[IEffectLights::MaxDirectionalLights];     // 3 lights
    XMVECTOR lightDiffuseColor[IEffectLights::MaxDirectionalLights];
    XMVECTOR lightSpecularColor[IEffectLights::MaxDirectionalLights];
    
    XMVECTOR eyePosition;
    XMVECTOR fogColor;
    XMVECTOR fogVector;
    
    XMMATRIX world;
    XMVECTOR worldInverseTranspose[3];
    XMMATRIX worldViewProj;
};
```

**DGSLEffect** uses multiple constant buffers for flexibility with custom shaders:

```cpp
// Slot 0: Material constants
struct MaterialConstants {
    XMVECTOR Ambient;
    XMVECTOR Diffuse;
    XMVECTOR Specular;
    XMVECTOR Emissive;
    float SpecularPower;
};

// Slot 1: Light constants  
struct LightConstants {
    XMVECTOR Ambient;
    XMVECTOR LightColor[DGSLEffect::MaxDirectionalLights];        // 4 lights
    XMVECTOR LightDirection[DGSLEffect::MaxDirectionalLights];
    XMVECTOR LightSpecularIntensity[DGSLEffect::MaxDirectionalLights];
    UINT ActiveLights;
};

// Slot 2: Object/transform constants
struct ObjectConstants {
    XMMATRIX LocalToWorld4x4;
    XMMATRIX LocalToProjected4x4;
    XMMATRIX WorldToLocal4x4;
    XMMATRIX WorldToView4x4;
    XMMATRIX UvTransform4x4;
    XMVECTOR EyePosition;
};
```

**PBREffect** includes PBR-specific parameters and velocity generation:

```cpp
struct PBREffectConstants {
    XMVECTOR eyePosition;
    XMMATRIX world;
    XMVECTOR worldInverseTranspose[3];
    XMMATRIX worldViewProj;
    XMMATRIX prevWorldViewProj;      // For velocity buffer generation
    
    XMVECTOR lightDirection[IEffectLights::MaxDirectionalLights];
    XMVECTOR lightDiffuseColor[IEffectLights::MaxDirectionalLights];
    
    // PBR-specific parameters
    XMVECTOR Albedo;
    float Metallic;
    float Roughness;
    int numRadianceMipLevels;        // For IBL
    
    float targetWidth;               // Render target size for velocity
    float targetHeight;
};
```

Sources: [Src/BasicEffect.cpp:17-38](), [Src/DGSLEffect.cpp:41-95](), [Src/PBREffect.cpp:26-47](), [Src/NormalMapEffect.cpp:26-45]()

### Resource Sharing

The Effect factories implement resource sharing to avoid duplicate loading of textures and shaders:

```cpp
// Check if the texture is already in the cache
auto it = mTextureCache.find(name);
if (mSharing && it != mTextureCache.end())
{
    ID3D11ShaderResourceView* srv = it->second.Get();
    srv->AddRef();
    *textureView = srv;
}
else
{
    // Load the texture
    // ...
    
    // Add to cache
    if (mSharing && *name && it == mTextureCache.end())
    {
        TextureCache::value_type v(name, *textureView);
        mTextureCache.insert(v);
    }
}
```

Sources: [Src/EffectFactory.cpp:376-465](), [Src/DGSLEffectFactory.cpp:378-466]()

## Summary

The DirectXTK Effects System provides a high-level abstraction for working with DirectX shaders through a set of interfaces and concrete effect implementations. The system includes effect factories for creating and managing effects, resource caching for efficient memory use, and integration with other DirectXTK components like models and geometric primitives.

This architecture makes it easier for developers to implement common rendering techniques without having to write and manage shader code directly, while still providing flexibility through the wide range of effect types and customization options.

---

# Page: Built-in Effects

# Built-in Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/AlphaTestEffect.cpp
- Src/BasicEffect.cpp
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffect.cpp
- Src/DGSLEffectFactory.cpp
- Src/DebugEffect.cpp
- Src/DualPostProcess.cpp
- Src/DualTextureEffect.cpp
- Src/EffectFactory.cpp
- Src/EnvironmentMapEffect.cpp
- Src/NormalMapEffect.cpp
- Src/PBREffect.cpp
- Src/PBREffectFactory.cpp
- Src/SkinnedEffect.cpp
- Src/ToneMapPostProcess.cpp

</details>



This document covers DirectXTK's built-in rendering effects system, which provides a collection of pre-implemented shaders for common rendering scenarios. These effects handle vertex and pixel shader management, constant buffer updates, and state management for various rendering techniques including basic lighting, texturing, skinning, environment mapping, and physically-based rendering.

For information about effect factories that create and manage these effects, see [Effect Factories](#3.2.2). For advanced effects and PBR workflows, see [Advanced Effects and PBR](#3.2.3). For post-processing effects, see [Post-Processing Effects](#3.4).

## Effect Interface Architecture

DirectXTK's effects system is built around a hierarchy of interfaces that define common capabilities. The `IEffect` base interface provides the core functionality, while additional interfaces add specific features like lighting, fog, and skeletal animation.

### Core Effect Interfaces

```mermaid
classDiagram
    class IEffect {
        +Apply(deviceContext)
        +GetVertexShaderBytecode()
    }
    
    class IEffectMatrices {
        +SetWorld(matrix)
        +SetView(matrix) 
        +SetProjection(matrix)
        +SetMatrices(world, view, projection)
    }
    
    class IEffectLights {
        +SetLightingEnabled(bool)
        +SetPerPixelLighting(bool)
        +SetAmbientLightColor(color)
        +SetLightEnabled(whichLight, bool)
        +SetLightDirection(whichLight, direction)
        +SetLightDiffuseColor(whichLight, color)
        +SetLightSpecularColor(whichLight, color)
        +EnableDefaultLighting()
        MaxDirectionalLights: 3
    }
    
    class IEffectFog {
        +SetFogEnabled(bool)
        +SetFogStart(float)
        +SetFogEnd(float)
        +SetFogColor(color)
    }
    
    class IEffectSkinning {
        +SetWeightsPerVertex(int)
        +SetBoneTransforms(transforms, count)
        +ResetBoneTransforms()
        MaxBones: 72
    }
    
    IEffect <|-- IEffectMatrices
    IEffect <|-- IEffectLights
    IEffect <|-- IEffectFog
    IEffect <|-- IEffectSkinning
```

Sources: [Inc/Effects.h:57-168]()

### Effect Implementation Hierarchy

```mermaid
classDiagram
    class BasicEffect {
        +SetDiffuseColor(color)
        +SetEmissiveColor(color)
        +SetSpecularColor(color)
        +SetSpecularPower(float)
        +SetAlpha(float)
        +SetVertexColorEnabled(bool)
        +SetTextureEnabled(bool)
        +SetTexture(srv)
        +SetBiasedVertexNormals(bool)
    }
    
    class AlphaTestEffect {
        +SetDiffuseColor(color)
        +SetAlpha(float)
        +SetVertexColorEnabled(bool)
        +SetTexture(srv)
        +SetAlphaFunction(func)
        +SetReferenceAlpha(int)
    }
    
    class DualTextureEffect {
        +SetDiffuseColor(color)
        +SetAlpha(float)
        +SetVertexColorEnabled(bool)
        +SetTexture(srv)
        +SetTexture2(srv)
    }
    
    class EnvironmentMapEffect {
        +SetDiffuseColor(color)
        +SetEmissiveColor(color)
        +SetAlpha(float)
        +SetTexture(srv)
        +SetEnvironmentMap(srv)
        +SetMode(mapping)
        +SetEnvironmentMapAmount(float)
        +SetEnvironmentMapSpecular(color)
        +SetFresnelFactor(float)
        +SetBiasedVertexNormals(bool)
    }
    
    class SkinnedEffect {
        +SetDiffuseColor(color)
        +SetEmissiveColor(color)
        +SetSpecularColor(color)
        +SetSpecularPower(float)
        +SetAlpha(float)
        +SetTexture(srv)
        +SetBiasedVertexNormals(bool)
    }
    
    IEffect <|.. BasicEffect
    IEffectMatrices <|.. BasicEffect
    IEffectLights <|.. BasicEffect
    IEffectFog <|.. BasicEffect
    
    IEffect <|.. AlphaTestEffect
    IEffectMatrices <|.. AlphaTestEffect
    IEffectFog <|.. AlphaTestEffect
    
    IEffect <|.. DualTextureEffect
    IEffectMatrices <|.. DualTextureEffect
    IEffectFog <|.. DualTextureEffect
    
    IEffect <|.. EnvironmentMapEffect
    IEffectMatrices <|.. EnvironmentMapEffect
    IEffectLights <|.. EnvironmentMapEffect
    IEffectFog <|.. EnvironmentMapEffect
    
    IEffect <|.. SkinnedEffect
    IEffectMatrices <|.. SkinnedEffect
    IEffectLights <|.. SkinnedEffect
    IEffectFog <|.. SkinnedEffect
    IEffectSkinning <|.. SkinnedEffect
```

Sources: [Inc/Effects.h:172-509]()

## Core Rendering Effects

### BasicEffect

`BasicEffect` is the most versatile effect, supporting texture mapping, vertex coloring, directional lighting, and fog. It serves as the foundation for most standard rendering scenarios and implements all major effect interfaces except skinning.

**Key Features:**
- Up to 3 directional lights with diffuse and specular components
- Optional texture mapping with biased vertex normal support
- Vertex coloring support
- Fog rendering (linear distance-based)
- Per-pixel or per-vertex lighting modes
- Material properties (diffuse, emissive, specular color and power)

**Shader Permutations:** 56 different combinations based on lighting mode, texture usage, vertex colors, fog, and normal compression.

Sources: [Inc/Effects.h:172-240](), [Src/BasicEffect.cpp:51-74]()

### AlphaTestEffect

`AlphaTestEffect` provides per-pixel alpha testing functionality for handling transparency with binary visibility decisions. It's optimized for scenarios where pixels should be either fully opaque or fully transparent.

**Key Features:**
- Configurable alpha comparison functions (less, greater, equal, etc.)
- Reference alpha value for comparison threshold
- Vertex color and fog support
- Optimized for alpha-tested transparency

**Alpha Test Functions:** Supports all D3D11 comparison functions including `D3D11_COMPARISON_GREATER`, `D3D11_COMPARISON_EQUAL`, etc.

Sources: [Inc/Effects.h:245-297](), [Src/AlphaTestEffect.cpp:52-61]()

### DualTextureEffect

`DualTextureEffect` enables two-layer multitexturing, commonly used for lightmaps, detail textures, or texture blending scenarios. It does not support lighting calculations, focusing on texture combination operations.

**Key Features:**
- Two texture inputs with configurable blending
- Vertex color support for additional color variation
- Fog support
- Optimized for lightmap and detail texture scenarios

Sources: [Inc/Effects.h:302-351](), [Src/DualTextureEffect.cpp:40-61]()

## Advanced Built-in Effects

### EnvironmentMapEffect

`EnvironmentMapEffect` implements reflection mapping using environment maps. It supports multiple environment map formats and provides sophisticated reflection calculations with Fresnel effects.

**Environment Map Types:**
- `Mapping_Cube` - Cubic environment maps
- `Mapping_Sphere` - Spherical environment maps  
- `Mapping_DualParabola` - Dual-parabola maps (requires Feature Level 10.0)

**Key Features:**
- Configurable environment map contribution amount
- Fresnel factor for realistic reflection falloff
- Specular reflection calculations
- Integration with directional lighting
- Biased vertex normal support

Sources: [Inc/Effects.h:356-433](), [Src/EnvironmentMapEffect.cpp:58-82]()

### SkinnedEffect

`SkinnedEffect` extends `BasicEffect` with skeletal animation support for animated characters and objects. It handles bone matrix transformations and supports multiple bone influences per vertex.

**Key Features:**
- Up to 72 bone matrices
- Configurable weights per vertex (1, 2, or 4)
- Full lighting and material support from BasicEffect
- Biased vertex normal support for compressed normals
- Automatic bone matrix management

**Bone Limitations:** Maximum of 72 bones (`MaxBones = 72`) with up to 4 bone influences per vertex.

Sources: [Inc/Effects.h:438-509](), [Src/SkinnedEffect.cpp:53-74]()

### NormalMapEffect and PBREffect

These effects represent the most advanced rendering capabilities in DirectXTK:

**NormalMapEffect** extends BasicEffect with normal mapping and optional specular mapping support, requiring Feature Level 10.0 or later.

**PBREffect** implements physically-based rendering with image-based lighting, supporting:
- Metallic/roughness workflow
- IBL (Image-Based Lighting) with radiance and irradiance maps
- Emissive textures
- Velocity buffer generation for motion blur

Sources: [Inc/Effects.h:617-718](), [Inc/Effects.h:722-806]()

## Effect Application Pipeline

```mermaid
flowchart TD
    A["Application Code"] --> B["Effect.SetXXX() Methods"]
    B --> C["Effect Implementation"]
    C --> D["Dirty Flags Update"]
    D --> E["Effect.Apply(deviceContext)"]
    
    E --> F["Update Constant Buffers"]
    E --> G["Set Vertex/Pixel Shaders"]
    E --> H["Bind Textures"]
    E --> I["Set Render States"]
    
    F --> J["GPU Constant Buffers"]
    G --> K["GPU Shader Pipeline"]
    H --> L["GPU Texture Units"]
    I --> M["GPU Render State"]
    
    J --> N["Draw Call Execution"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Rendered Output"]
```

Sources: [Src/BasicEffect.cpp:520-580](), [Src/EffectCommon.h]()

## Shader Permutation System

DirectXTK effects use a sophisticated shader permutation system to provide optimal performance by only including required features in each shader variant.

```mermaid
graph TD
    A["Effect Configuration"] --> B["GetCurrentShaderPermutation()"]
    B --> C["Vertex Shader Index"]
    B --> D["Pixel Shader Index"]
    
    C --> E["VertexShaderBytecode Array"]
    D --> F["PixelShaderBytecode Array"]
    
    E --> G["Cached Vertex Shader"]
    F --> H["Cached Pixel Shader"]
    
    G --> I["deviceContext.VSSetShader()"]
    H --> J["deviceContext.PSSetShader()"]
    
    subgraph "Permutation Factors"
        K["Lighting Mode"]
        L["Texture Usage"]
        M["Vertex Colors"]
        N["Fog Enable"]
        O["Feature Flags"]
    end
    
    K --> B
    L --> B
    M --> B
    N --> B
    O --> B
```

**Example Permutation Factors:**
- **BasicEffect**: 56 permutations covering lighting modes, textures, vertex colors, fog, and normal compression
- **SkinnedEffect**: 36 permutations for bone counts, lighting, and fog combinations
- **EnvironmentMapEffect**: 56 permutations for mapping types, lighting, and feature combinations

Sources: [Src/BasicEffect.cpp:324-390](), [Src/SkinnedEffect.cpp:290-320](), [Src/EnvironmentMapEffect.cpp:400-450]()

---

# Page: Effect Factories

# Effect Factories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffectFactory.cpp
- Src/DualPostProcess.cpp
- Src/EffectFactory.cpp
- Src/PBREffectFactory.cpp
- Src/ToneMapPostProcess.cpp

</details>



Effect Factories in DirectXTK serve as resource managers and creators for shader effects used in rendering. They provide a systematic way to create, configure, and reuse DirectX shader effects while efficiently managing underlying resources like textures and shaders. This page explains the architecture and usage of the Effect Factory system used throughout DirectXTK.

For information about the built-in effects themselves, see [Built-in Effects](#2.3.1). For advanced effects like PBR and DGSL, see [PBR and Advanced Effects](#2.3.3).

## Architecture

The Effect Factory system consists of base and specialized factory classes that create different types of shader effects. The system is designed to efficiently cache and reuse resources for improved performance.

```mermaid
classDiagram
    class IEffectFactory {
        <<interface>>
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
    }
    
    class EffectFactory {
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +SetSharing(enabled)
        +EnableNormalMapEffect(enabled)
        +SetDirectory(path)
    }
    
    class DGSLEffectFactory {
        +CreateEffect(info, deviceContext)
        +CreateDGSLEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +CreatePixelShader(shader, pixelShader)
    }
    
    class PBREffectFactory {
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
    }
    
    IEffectFactory <|.. EffectFactory
    EffectFactory <|-- DGSLEffectFactory
    IEffectFactory <|.. PBREffectFactory
    
    class IEffect {
        <<interface>>
        +Apply(deviceContext)
        +GetVertexShaderBytecode()
    }
    
    EffectFactory --> "creates" BasicEffect
    EffectFactory --> "creates" SkinnedEffect
    EffectFactory --> "creates" DualTextureEffect 
    EffectFactory --> "creates" NormalMapEffect
    DGSLEffectFactory --> "creates" DGSLEffect
    PBREffectFactory --> "creates" PBREffect
```

Sources: [Inc/Effects.h:1-168](), [Src/EffectFactory.cpp:59-117](), [Src/DGSLEffectFactory.cpp:27-74](), [Src/PBREffectFactory.cpp:90-136]()

## Base Effect Factory

The `EffectFactory` class provides the foundation for creating standard effects in DirectXTK. It manages texture loading, caching, and effect creation.

### Implementation Structure

The implementation uses the PIMPL (Pointer to Implementation) pattern with a shared resource pool to manage per-device resources.

```mermaid
classDiagram
    class EffectFactory {
        -pImpl: shared_ptr~Impl~
        +CreateEffect(info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +ReleaseCache()
        +SetSharing(enabled)
        +EnableNormalMapEffect(enabled)
        +EnableForceSRGB(forceSRGB)
        +SetDirectory(path)
        +GetDevice()
    }
    
    class Impl {
        -mPath: wchar_t[MAX_PATH]
        -mDevice: ComPtr~ID3D11Device~
        -mEffectCache: map~wstring, shared_ptr~IEffect~~
        -mEffectCacheSkinning: map~wstring, shared_ptr~IEffect~~
        -mEffectCacheDualTexture: map~wstring, shared_ptr~IEffect~~
        -mEffectNormalMap: map~wstring, shared_ptr~IEffect~~
        -mTextureCache: map~wstring, ComPtr~ID3D11ShaderResourceView~~
        -mSharing: bool
        -mUseNormalMapEffect: bool
        -mForceSRGB: bool
        +CreateEffect(factory, info, deviceContext)
        +CreateTexture(name, deviceContext, textureView)
        +ReleaseCache()
    }
    
    EffectFactory *-- Impl : "contains"
    
    class SharedResourcePool {
        +DemandCreate(device)
    }
    
    SharedResourcePool --> Impl : "manages"
```

Sources: [Src/EffectFactory.cpp:60-116]()

### Key Methods and Features

1. **Effect Creation**:
   - Creates appropriate effects based on material properties
   - Supports various effect types (BasicEffect, SkinnedEffect, DualTextureEffect, NormalMapEffect)
   - Automatically configures the effect with provided material properties

2. **Texture Loading**:
   - Loads textures from files using either DDS or WIC loaders
   - Supports relative and absolute paths
   - Handles texture format conversion (optionally forcing sRGB)

3. **Resource Management**:
   - Optional caching of effects and textures for reuse
   - Shared resource pool for per-device resources
   - Cache control via the `ReleaseCache` and `SetSharing` methods

Sources: [Src/EffectFactory.cpp:120-373](), [Src/EffectFactory.cpp:375-465](), [Src/EffectFactory.cpp:467-545]()

### Usage Example

```cpp
// Create an effect factory
auto device = GetD3DDevice();
EffectFactory factory(device);

// Configure the factory
factory.SetDirectory(L"Media/Textures/");
factory.SetSharing(true);  // Enable resource sharing/caching

// Create an effect
EffectFactory::EffectInfo info;
info.name = L"stone";
info.diffuseTexture = L"stone_diffuse.dds";
info.normalTexture = L"stone_normal.dds";
info.specularTexture = L"stone_specular.dds";

auto effect = factory.CreateEffect(info, deviceContext);
```

Sources: [Src/EffectFactory.cpp:484-505]()

## Specialized Effect Factories

DirectXTK provides specialized effect factories for advanced rendering techniques.

### DGSL Effect Factory

The `DGSLEffectFactory` creates shader effects based on the DirectX Graphics Shader Language (DGSL), which allows for more complex visual effects.

Key features:
- Creates standard and skinned DGSL effects
- Supports custom pixel shaders
- Handles multiple textures (up to 8)
- Specialized DGSL effect information structure

Sources: [Src/DGSLEffectFactory.cpp:29-74](), [Src/DGSLEffectFactory.cpp:144-374]()

### PBR Effect Factory

The `PBREffectFactory` creates Physically-Based Rendering (PBR) effects that provide realistic lighting models.

Key features:
- Creates standard and skinned PBR effects
- Interprets traditional material properties for PBR parameters
- Handles specialized texture sets (albedo, normal, roughness/metalness/ambient occlusion)

Sources: [Src/PBREffectFactory.cpp:90-137](), [Src/PBREffectFactory.cpp:145-202]()

## Effect Factory Integration with Model Loading

Effect factories are particularly important when loading 3D models. The Model class uses effect factories to create appropriate effects for each mesh part.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ModelLoader as "Model Loader"
    participant Factory as "EffectFactory"
    participant Effect as "Effect"
    participant Textures as "Texture Cache"
    
    App->>Factory: "Create and configure factory"
    App->>ModelLoader: "CreateFromCMO/SDKMESH(device, data, factory)"
    ModelLoader->>ModelLoader: "Parse model data"
    loop for each material
        ModelLoader->>Factory: "CreateEffect(materialInfo)"
        Factory->>Factory: "Determine effect type"
        Factory->>Textures: "Load textures if needed"
        Factory->>Effect: "Create and configure effect"
        Factory->>Factory: "Cache effect if sharing enabled"
        Effect-->>ModelLoader: "Return configured effect"
    end
    ModelLoader-->>App: "Return model with effects"
```

Sources: [Inc/Model.h:315-351]()

## Resource Management

Effect factories implement sophisticated resource management to optimize performance.

### Caching System

The effect factories maintain several caches:
- Effect caches (by material name)
- Texture cache (by texture filename)
- Pixel shader cache (DGSL only)

These caches reduce redundant loading and creation of resources, improving application performance and reducing memory usage.

Sources: [Src/EffectFactory.cpp:98-106](), [Src/DGSLEffectFactory.cpp:61-68](), [Src/PBREffectFactory.cpp:126-131]()

### Shared Resource Pool

The factories use a shared resource pool pattern to ensure only one implementation exists per D3D device, even if multiple factory instances are created:

```mermaid
classDiagram
    class SharedResourcePool {
        +DemandCreate(key)
    }
    
    class FactoryImpl {
        -device: ID3D11Device*
        -caches: various
    }
    
    class EffectFactory {
        -pImpl: shared_ptr~Impl~
    }
    
    SharedResourcePool --> FactoryImpl : "creates/manages"
    EffectFactory --> SharedResourcePool : "uses"
    EffectFactory --> FactoryImpl : "references"
```

This approach ensures efficient resource usage by sharing implementation data between multiple factory instances that reference the same D3D device.

Sources: [Src/EffectFactory.cpp:116-117](), [Src/DGSLEffectFactory.cpp:78](), [Src/PBREffectFactory.cpp:141-142]()

## Common Configuration Options

All effect factories provide common configuration methods:

| Method | Purpose |
|--------|---------|
| `SetSharing(bool)` | Enables/disables resource caching |
| `SetDirectory(path)` | Sets the root directory for texture loading |
| `ReleaseCache()` | Releases all cached resources |
| `EnableForceSRGB(bool)` | Forces textures to be treated as sRGB format |

Additionally, the base `EffectFactory` provides:
- `EnableNormalMapEffect(bool)` - Toggles use of normal mapping effects

Sources: [Src/EffectFactory.cpp:512-545](), [Src/DGSLEffectFactory.cpp:584-621](), [Src/PBREffectFactory.cpp:611-630]()

## Best Practices

1. **Resource Sharing**:
   - Enable sharing when creating multiple models with the same materials
   - Disable sharing if unique instances are needed for each material

2. **Directory Management**:
   - Set the texture directory to simplify texture references in material data
   - Use relative paths in material definitions for better portability

3. **Cache Management**:
   - Call `ReleaseCache()` when changing levels or freeing large resources
   - Consider creating separate factories for different resource sets

4. **Error Handling**:
   - Factories throw exceptions for missing textures and other resource errors
   - Use try/catch blocks to handle potential resource loading failures

Sources: [Src/EffectFactory.cpp:375-465](), [Src/DGSLEffectFactory.cpp:378-465]()

## Integration with Rendering Pipeline

Effect factories are typically used during asset loading rather than in the rendering loop. The created effects are then used during rendering:

```mermaid
flowchart TD
    A["Asset Loading Phase"] --> B["Create Effect Factory"]
    B --> C["Load Model(s)"]
    C --> D["Model uses Factory to create Effects"]
    D --> E["Store Model with Effects"]
    
    F["Rendering Phase"] --> G["For each Model/Mesh"]
    G --> H["Set transformation matrices"]
    H --> I["Call Effect.Apply()"]
    I --> J["Draw mesh geometry"]
```

Sources: [Inc/Model.h:264-287]()

By centralizing effect and texture creation in the Effect Factory system, DirectXTK simplifies resource management and ensures consistent rendering behavior across your application.

---

# Page: Advanced Effects and PBR

# Advanced Effects and PBR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/AlphaTestEffect.cpp
- Src/BasicEffect.cpp
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffect.cpp
- Src/DGSLEffectFactory.cpp
- Src/DebugEffect.cpp
- Src/DualPostProcess.cpp
- Src/DualTextureEffect.cpp
- Src/EffectFactory.cpp
- Src/EnvironmentMapEffect.cpp
- Src/NormalMapEffect.cpp
- Src/PBREffect.cpp
- Src/PBREffectFactory.cpp
- Src/SkinnedEffect.cpp
- Src/ToneMapPostProcess.cpp

</details>



This document covers DirectXTK's advanced rendering effects and Physically Based Rendering (PBR) capabilities. These effects extend beyond the basic lighting and texturing covered in [Built-in Effects](#3.2.1) to provide sophisticated material rendering, surface detail enhancement, and post-processing capabilities.

For information about basic effects like `BasicEffect` and `SkinnedEffect`, see [Built-in Effects](#3.2.1). For details about effect creation and management, see [Effect Factories](#3.2.2).

## PBR Effects System

The PBR (Physically Based Rendering) effects system provides industry-standard material rendering based on metallic-roughness workflows commonly used in modern game engines and 3D content creation tools.

```mermaid
graph TB
    subgraph "PBR Effect Classes"
        PBR["PBREffect"]
        SPBR["SkinnedPBREffect"]
    end
    
    subgraph "PBR Textures"
        ALB["Albedo Texture"]
        NRM["Normal Texture"] 
        RMA["RMA Texture<br/>(Roughness/Metallic/AO)"]
        EMI["Emissive Texture"]
    end
    
    subgraph "IBL Textures"
        RAD["Radiance Texture<br/>(Environment Map)"]
        IRR["Irradiance Texture<br/>(Diffuse IBL)"]
    end
    
    subgraph "Material Properties"
        ALB_CONST["Constant Albedo"]
        MET_CONST["Constant Metallic"]
        ROU_CONST["Constant Roughness"]
    end
    
    PBR --> ALB
    PBR --> NRM
    PBR --> RMA
    PBR --> EMI
    PBR --> RAD
    PBR --> IRR
    PBR --> ALB_CONST
    PBR --> MET_CONST
    PBR --> ROU_CONST
    
    SPBR --> PBR
```

### Core PBR Implementation

The `PBREffect` class implements physically based shading using the metallic-roughness workflow. It supports both textured and constant material properties, Image-Based Lighting (IBL), and optional features like instancing and velocity generation for motion blur.

```mermaid
graph LR
    subgraph "PBREffect Features"
        A["SetSurfaceTextures()"]
        B["SetIBLTextures()"] 
        C["SetConstantAlbedo()"]
        D["SetConstantMetallic()"]
        E["SetConstantRoughness()"]
        F["SetVelocityGeneration()"]
        G["SetInstancingEnabled()"]
    end
    
    subgraph "Shader Permutations"
        H["VSConstant"]
        I["VSConstantInst"] 
        J["VSSkinned"]
        K["PSTextured"]
        L["PSTexturedEmissive"]
        M["PSTexturedVelocity"]
    end
    
    A --> K
    B --> K
    C --> H
    F --> M
    G --> I
```

The PBR constant buffer layout supports directional lighting, IBL parameters, and material properties:

- **Albedo**: Base color of the material
- **Metallic**: Controls whether the material behaves like a metal (1.0) or dielectric (0.0)
- **Roughness**: Surface roughness affecting specular reflections
- **Radiance Mip Levels**: Number of mip levels in the environment map for varying roughness

Sources: [Src/PBREffect.cpp:26-48](), [Inc/Effects.h:722-806]()

### PBR Factory Integration

The `PBREffectFactory` creates PBR effects from material descriptions, automatically mapping standard material properties to PBR parameters and loading appropriate textures.

```mermaid
graph TB
    subgraph "PBREffectFactory Process"
        INFO["EffectInfo"]
        FACTORY["PBREffectFactory"]
        EFFECT["PBREffect"]
    end
    
    subgraph "Texture Loading"
        DIFF["info.diffuseTexture → Albedo"]
        NORM["info.normalTexture → Normal"]
        SPEC["info.specularTexture → RMA"]
        EMIS["info.emissiveTexture → Emissive"]
    end
    
    subgraph "Property Mapping"
        ROUGH["specularPower → roughness"]
        COLOR["diffuseColor → albedo"]
        ALPHA["alpha → transparency"]
    end
    
    INFO --> FACTORY
    FACTORY --> DIFF
    FACTORY --> NORM
    FACTORY --> SPEC
    FACTORY --> EMIS
    FACTORY --> ROUGH
    FACTORY --> COLOR
    FACTORY --> ALPHA
    FACTORY --> EFFECT
```

Sources: [Src/PBREffectFactory.cpp:23-86](), [Src/PBREffectFactory.cpp:88-205]()

## Normal Mapping Effects

Normal mapping effects add surface detail through per-pixel normal perturbation, creating the illusion of complex surface geometry without additional vertices.

### NormalMapEffect Implementation

The `NormalMapEffect` extends basic lighting with normal map support and optional specular maps. It supports vertex colors, biased normals, instancing, and skeletal animation through `SkinnedNormalMapEffect`.

```mermaid
graph TB
    subgraph "Normal Map Effect Features"
        A["SetTexture()"]
        B["SetNormalTexture()"]
        C["SetSpecularTexture()"]
        D["SetBiasedVertexNormals()"]
        E["SetInstancingEnabled()"]
    end
    
    subgraph "Shader Variations"
        F["VSNormalPixelLightingTx"]
        G["VSNormalPixelLightingTxInst"]
        H["VSSkinnedPixelLightingTx"]
        I["PSNormalPixelLightingTx"]
        J["PSNormalPixelLightingTxNoFog"]
        K["PSNormalPixelLightingTxNoSpec"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> F
    E --> G
```

The effect binds three textures simultaneously: diffuse (albedo), normal map, and optional specular map. The pixel shader samples the normal map to perturb surface normals for lighting calculations.

Sources: [Src/NormalMapEffect.cpp:414-425](), [Inc/Effects.h:617-718]()

### Normal Map Shader Permutations

The normal mapping system uses 40 shader permutations to handle different feature combinations efficiently:

- **Vertex Color**: Optional per-vertex color blending
- **Biased Normals**: Support for compressed normal formats
- **Fog**: Optional fog calculation
- **Specular**: Optional specular mapping
- **Instancing**: Hardware instancing support
- **Skinning**: Skeletal animation support

Sources: [Src/NormalMapEffect.cpp:334-377](), [Src/NormalMapEffect.cpp:172-287]()

## Environment Mapping Effects

Environment mapping effects simulate reflective surfaces by sampling environment textures based on reflection vectors.

### EnvironmentMapEffect Features

The `EnvironmentMapEffect` supports multiple environment mapping techniques with Fresnel reflection control and integration with standard lighting models.

```mermaid
graph TB
    subgraph "Environment Map Types"
        CUBE["Mapping_Cube"]
        SPHERE["Mapping_Sphere"] 
        DUAL["Mapping_DualParabola"]
    end
    
    subgraph "Environment Features"
        A["SetEnvironmentMap()"]
        B["SetEnvironmentMapAmount()"]
        C["SetEnvironmentMapSpecular()"]
        D["SetFresnelFactor()"]
        E["SetMode()"]
    end
    
    subgraph "Lighting Integration"
        F["Per-Pixel Lighting"]
        G["Vertex Lighting"]
        H["One Light Optimization"]
    end
    
    A --> CUBE
    A --> SPHERE
    A --> DUAL
    E --> CUBE
    E --> SPHERE
    E --> DUAL
    B --> F
    C --> F
    D --> F
```

The effect combines environment mapping with traditional lighting, allowing fine control over reflection intensity and Fresnel effects. Different mapping modes optimize for various environment texture formats.

Sources: [Src/EnvironmentMapEffect.cpp:358-420](), [Inc/Effects.h:356-433]()

### Environment Map Shader Architecture

Environment mapping uses 56 shader permutations to handle the combination of mapping modes, lighting configurations, and feature flags:

```mermaid
graph LR
    subgraph "Mapping Modes"
        A["Cube Maps"]
        B["Sphere Maps"]
        C["Dual-Parabola Maps"]
    end
    
    subgraph "Lighting Modes" 
        D["Per-Pixel"]
        E["Per-Vertex"]
        F["One Light"]
    end
    
    subgraph "Feature Flags"
        G["Fresnel"]
        H["Specular"]
        I["Fog"]
        J["Biased Normals"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> G
    D --> H
    E --> G
    F --> G
```

Sources: [Src/EnvironmentMapEffect.cpp:440-470](), [Src/EnvironmentMapEffect.cpp:183-345]()

## DGSL Effects System

The DGSL (DirectX Graphics Shader Language) effects system provides integration with Visual Studio's Shader Designer, allowing artists to create custom shaders visually.

### DGSLEffect Implementation

The `DGSLEffect` class serves as a bridge between DirectXTK's effect system and custom pixel shaders created in Visual Studio's Shader Designer.

```mermaid
graph TB
    subgraph "DGSL Effect Features"
        A["Custom Pixel Shader"]
        B["SetTexture(slot)"]
        C["SetUVTransform()"]
        D["SetTime()"]
        E["SetViewport()"]
        F["SetAlphaDiscardEnable()"]
    end
    
    subgraph "DGSL Constant Buffers"
        G["MaterialConstants"]
        H["LightConstants"] 
        I["ObjectConstants"]
        J["MiscConstants"]
        K["BoneConstants"]
    end
    
    subgraph "Texture Support"
        L["MaxTextures = 8"]
        M["BaseTextureOffset = 4"]
    end
    
    A --> G
    B --> L
    C --> I
    D --> J
    E --> J
    F --> A
```

The DGSL system supports up to 8 simultaneous textures and provides comprehensive constant buffer data to custom shaders, including material properties, lighting, transformations, and time-based animation parameters.

Sources: [Src/DGSLEffect.cpp:37-111](), [Inc/Effects.h:512-613]()

### DGSL Factory and Shader Loading

The `DGSLEffectFactory` automatically loads and manages custom pixel shaders, with fallback support for older hardware that doesn't support DGSL features.

```mermaid
graph TB
    subgraph "DGSL Shader Types"
        A["lambert"]
        B["phong"] 
        C["unlit"]
        D["custom.cso"]
    end
    
    subgraph "Fallback Handling"
        E["Feature Level 10.0+"]
        F["Feature Level 9.x"]
        G["Built-in Fallback"]
    end
    
    subgraph "Shader Loading"
        H["CreatePixelShader()"]
        I["Shader Cache"]
        J["File System"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    F --> G
    E --> H
    H --> I
    I --> J
```

Sources: [Src/DGSLEffectFactory.cpp:176-375](), [Src/DGSLEffectFactory.cpp:470-525]()

## Post-Processing Effects

DirectXTK includes a comprehensive post-processing pipeline for screen-space effects like tone mapping, bloom, and color grading.

### Post-Processing Architecture

The post-processing system uses a common interface `IPostProcess` with specialized implementations for different effect categories.

```mermaid
graph TB
    subgraph "Post-Process Types"
        A["BasicPostProcess"]
        B["ToneMapPostProcess"]
        C["DualPostProcess"]
    end
    
    subgraph "Basic Effects"
        D["Copy"]
        E["Monochrome"]
        F["Sepia"]
        G["DownScale_2x2"]
        H["DownScale_4x4"]
        I["GaussianBlur_5x5"]
        J["BloomExtract"]
        K["BloomBlur"]
    end
    
    subgraph "Tone Mapping"
        L["Linear"]
        M["Reinhard"]
        N["ACES Filmic"]
        O["HDR10"]
    end
    
    subgraph "Dual Process"
        P["Merge"]
        Q["BloomCombine"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> L
    B --> M
    B --> N
    B --> O
    
    C --> P
    C --> Q
```

### Tone Mapping Implementation

The `ToneMapPostProcess` provides HDR to SDR conversion with multiple tone mapping operators and color space transformations.

```mermaid
graph LR
    subgraph "Tone Map Operators"
        A["Copy"]
        B["Saturate"]
        C["Reinhard"]
        D["ACES Filmic"]
    end
    
    subgraph "Output Formats"
        E["Linear"]
        F["sRGB Gamma"]
        G["ST.2084 HDR10"]
    end
    
    subgraph "Color Transformations"
        H["Rec.709 → Rec.2020"]
        I["DCI-P3 → Rec.2020"] 
        J["Rec.709 → DCI-P3"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> G
    E --> H
    F --> I
    G --> J
```

Sources: [Src/ToneMapPostProcess.cpp:36-70](), [Inc/PostProcess.h:133-230]()

## Advanced Effect Integration

All advanced effects integrate with DirectXTK's unified effect system through common interfaces and shared infrastructure.

### Effect Factory Hierarchy

The effect factory system provides a unified interface for creating effects while allowing specialized factories for advanced features.

```mermaid
graph TB
    subgraph "Factory Hierarchy"
        A["IEffectFactory"]
        B["EffectFactory"]
        C["DGSLEffectFactory"]
        D["PBREffectFactory"]
    end
    
    subgraph "Common Services"
        E["CreateTexture()"]
        F["SetDirectory()"]
        G["SetSharing()"]
        H["ReleaseCache()"]
    end
    
    subgraph "Specialized Creation"
        I["CreateEffect()"]
        J["CreateDGSLEffect()"]
        K["CreatePixelShader()"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    B --> I
    C --> J
    C --> K
    D --> I
```

### Shared Resource Management

Advanced effects share common infrastructure for device resources, shader caching, and texture management through the `SharedResourcePool` system.

Sources: [Src/EffectFactory.cpp:61-117](), [Src/DGSLEffectFactory.cpp:29-78](), [Src/PBREffectFactory.cpp:88-140]()

Advanced effects in DirectXTK provide the foundation for modern rendering techniques while maintaining compatibility with the toolkit's simple, easy-to-use design philosophy. These effects can be combined and layered to achieve sophisticated visual results suitable for contemporary game development and visualization applications.

---

# Page: Shader Compilation

# Shader Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Src/Shaders/CompileShaders.cmd
- Src/Shaders/DebugEffect.fx
- Src/Shaders/NormalMapEffect.fx
- Src/Shaders/PBREffect.fx
- Src/Shaders/PostProcess.fx
- Src/Shaders/Structures.fxh
- Src/Shaders/ToneMap.fx
- Src/Shaders/Utilities.fxh

</details>



This document covers DirectXTK's HLSL shader compilation system, which converts shader source files into compiled binary headers that are embedded directly into the DirectXTK library. The compilation system handles multiple platforms (Windows Desktop, UWP, Xbox) and generates optimized shader variants for different rendering scenarios.

For information about the effects that use these compiled shaders, see [Built-in Effects](#3.2.1) and [Advanced Effects and PBR](#3.2.3). For details about the build system integration, see [Build System](#1.2).

## Compilation Pipeline

The shader compilation process is centralized through the `CompileShaders.cmd` batch script, which orchestrates the compilation of all HLSL shader files into C++ header files containing binary shader data.

```mermaid
flowchart TD
    A["CompileShaders.cmd"] --> B["Platform Detection"]
    B --> C["FXC Compiler Selection"]
    C --> D{"Platform Target"}
    
    D -->|PC| E["Windows SDK FXC"]
    D -->|Xbox| F["Xbox XDK FXC"]
    
    E --> G["Compile PC Shaders"]
    F --> H["Compile Xbox Shaders"]
    
    G --> I["Generate .inc Headers"]
    H --> J["Generate Xbox .inc Headers"]
    
    I --> K["Embed in DirectXTK Library"]
    J --> K
    
    K --> L["Effect Classes Load Shaders"]
```

**Platform Detection and Compiler Selection**

The compilation script automatically detects the target platform and selects the appropriate HLSL compiler:

| Platform | Compiler Path | Shader Model |
|----------|---------------|--------------|
| Windows Desktop | Windows SDK FXC.exe | SM 4.0, SM 4.0 Level 9.1 |
| Xbox (GDK) | Xbox XDK FXC.exe | SM 5.0 |

Sources: [Src/Shaders/CompileShaders.cmd:8-50]()

## Shader Organization and Types

DirectXTK organizes shaders into distinct effect categories, each containing multiple vertex and pixel shader variants:

```mermaid
graph TB
    subgraph "Core Effects"
        A1["BasicEffect.fx<br/>Basic lighting and texturing"]
        A2["AlphaTestEffect.fx<br/>Alpha testing variants"]
        A3["DualTextureEffect.fx<br/>Dual texture blending"]
        A4["SkinnedEffect.fx<br/>Bone animation support"]
        A5["EnvironmentMapEffect.fx<br/>Environment mapping"]
    end
    
    subgraph "Advanced Effects"
        B1["NormalMapEffect.fx<br/>Normal mapping"]
        B2["PBREffect.fx<br/>Physically based rendering"]
        B3["DebugEffect.fx<br/>Debug visualization"]
    end
    
    subgraph "Post-Processing"
        C1["PostProcess.fx<br/>Screen space effects"]
        C2["ToneMap.fx<br/>HDR tone mapping"]
    end
    
    subgraph "Sprite Rendering"
        D1["SpriteEffect.fx<br/>2D sprite rendering"]
    end
    
    subgraph "DGSL Support"
        E1["DGSLEffect.fx<br/>Visual Studio shader support"]
        E2["DGSLUnlit.hlsl<br/>Unlit DGSL variant"]
        E3["DGSLLambert.hlsl<br/>Lambert DGSL variant"]
        E4["DGSLPhong.hlsl<br/>Phong DGSL variant"]
    end
    
    subgraph "Common Infrastructure"
        F1["Structures.fxh<br/>Input/output structures"]
        F2["Utilities.fxh<br/>Helper functions"]
        F3["Common.fxh<br/>Shared calculations"]
        F4["Lighting.fxh<br/>Lighting models"]
        F5["Skinning.fxh<br/>Bone skinning"]
    end
```

Sources: [Src/Shaders/CompileShaders.cmd:57-289](), [Src/Shaders/Structures.fxh:1-244](), [Src/Shaders/Utilities.fxh:1-124]()

## Compilation Variants and Targets

The compilation system generates multiple shader variants to support different rendering scenarios and hardware capabilities:

### Shader Model Targeting

| Function | Shader Model | Target Hardware |
|----------|--------------|-----------------|
| `CompileShader` | SM 4.0 Level 9.1 | DirectX 9.1+ hardware |
| `CompileShaderSM4` | SM 4.0 | DirectX 10+ hardware |
| `CompileShaderHLSL` | SM 4.0 Level 9.1 | DGSL shaders |

### Common Shader Variants

Each effect typically includes variants for different feature combinations:

```mermaid
graph LR
    A["Base Effect"] --> B["+ Vertex Color (Vc)"]
    A --> C["+ Texture (Tx)"]
    A --> D["+ No Fog (NoFog)"]
    A --> E["+ Biased Normal (Bn)"]
    A --> F["+ Instancing (Inst)"]
    A --> G["+ Skinning (Bones)"]
    
    B --> H["Combined Variants"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

**Example Compilation Calls:**
- `VSBasicTxVcNoFog` - Basic vertex shader with texture, vertex color, no fog
- `PSNormalPixelLightingTxNoFogSpec` - Normal mapping pixel shader with texture, no fog, no specular map
- `VSSkinnedPixelLightingFourBones` - Skinned vertex shader supporting 4 bones per vertex

Sources: [Src/Shaders/CompileShaders.cmd:67-101](), [Src/Shaders/CompileShaders.cmd:156-180]()

## Platform-Specific Compilation

### Windows PC Compilation

For Windows platforms, the script searches for FXC.exe in the Windows SDK installation:

```mermaid
flowchart TD
    A["Windows Compilation"] --> B["Check WindowsSdkVerBinPath"]
    B --> C["Check WindowsSdkBinPath"]
    C --> D["Check WindowsSdkDir"]
    D --> E["Fallback to PATH"]
    
    E --> F["Compile with SM 4.0 Level 9.1"]
    F --> G["Generate Desktop .inc Files"]
```

**Compiler Options:**
- `/nologo` - Suppress copyright message
- `/WX` - Treat warnings as errors  
- `/Ges` - Enable strict mode
- `/Zi` - Debug information
- `/Zpc` - Pack matrices in column-major order
- `/Qstrip_reflect` - Remove reflection data
- `/Qstrip_debug` - Remove debug data

Sources: [Src/Shaders/CompileShaders.cmd:33-50](), [Src/Shaders/CompileShaders.cmd:10]()

### Xbox Compilation

Xbox compilation uses the Xbox XDK FXC compiler with platform-specific optimizations:

```mermaid
flowchart TD
    A["Xbox Compilation"] --> B["Locate Xbox XDK FXC"]
    B --> C["Apply Xbox-specific Defines"]
    C --> D["Compile with SM 5.0"]
    D --> E["Generate XboxOne .inc Files"]
    
    C --> F["__XBOX_DISABLE_SHADER_NAME_EMPLACEMENT"]
    C --> G["__XBOX_DISABLE_PRECOMPILE (optional)"]
```

**Xbox-Specific Features:**
- Shader model 5.0 support
- Xbox memory optimizations
- Optional precompilation disabling
- Platform-specific output directory structure

Sources: [Src/Shaders/CompileShaders.cmd:17-31](), [Src/Shaders/CompileShaders.cmd:324-337]()

## Output Generation and Integration

### Header File Generation

The compilation process generates C++ header files containing shader bytecode:

| Output Pattern | Description | Example |
|----------------|-------------|---------|
| `EffectName_ShaderName.inc` | PC shader headers | `BasicEffect_VSBasic.inc` |
| `XboxOneEffectName_ShaderName.inc` | Xbox shader headers | `XboxOneBasicEffect_VSBasic.inc` |

### Build System Integration

The generated header files are integrated into the DirectXTK build through the CMake system:

```mermaid
flowchart LR
    A["CompileShaders.cmd"] --> B["Generate .inc Files"]
    B --> C["CMake Build"]
    C --> D["Compile into DirectXTK.lib"]
    D --> E["Effect Classes Access Shaders"]
    
    E --> F["BasicEffect::CreateVertexShader()"]
    E --> G["PBREffect::CreatePixelShader()"]
    E --> H["NormalMapEffect::Apply()"]
```

**Variable Naming Convention:**
Each compiled shader is embedded as a byte array with the naming pattern: `EffectName_ShaderName`

Sources: [Src/Shaders/CompileShaders.cmd:304-322](), [Src/Shaders/CompileShaders.cmd:52-56]()

## Advanced Shader Features

### PBR and Normal Mapping

Modern rendering effects require Shader Model 4.0 features:

```mermaid
graph TB
    A["SM 4.0 Required Effects"] --> B["PBREffect"]
    A --> C["NormalMapEffect"]
    A --> D["DebugEffect"]
    A --> E["Advanced PostProcess"]
    
    B --> F["Image-Based Lighting"]
    B --> G["Metallic-Roughness Workflow"]
    C --> H["Tangent Space Normal Maps"]
    C --> I["Specular Intensity Maps"]
    D --> J["RGB Normal Visualization"]
    D --> K["Hemisphere Ambient"]
```

### Texture and Resource Binding

HLSL shaders define specific texture slots and constant buffer layouts:

| Resource Type | Register | Usage Example |
|---------------|----------|---------------|
| Texture2D | t0-t5 | Diffuse, Normal, Specular maps |
| TextureCube | t4-t5 | Environment maps (PBR) |
| Samplers | s0-s1 | Surface and IBL sampling |
| Constant Buffers | b0-b1 | Effect parameters and skinning |

Sources: [Src/Shaders/PBREffect.fx:7-18](), [Src/Shaders/NormalMapEffect.fx:7-11](), [Src/Shaders/ToneMap.fx:6-15]()

---

# Page: Model Loading and Rendering

# Model Loading and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/CommonStates.h
- Inc/GeometricPrimitive.h
- Inc/Model.h
- Inc/PrimitiveBatch.h
- Inc/SpriteBatch.h
- Inc/VertexTypes.h
- Src/ModelLoadCMO.cpp
- Src/ModelLoadSDKMESH.cpp
- Src/ModelLoadVBO.cpp

</details>



This document covers DirectXTK's comprehensive 3D model loading and rendering system, including support for multiple file formats, skeletal animation, and primitive generation. The system provides high-level abstractions for loading complex 3D models while maintaining efficient rendering performance.

For 2D sprite rendering, see [Sprite and Primitive Rendering](#3.1). For shader effects and materials, see [Effects System](#3.2). For post-processing operations, see [Post-Processing Effects](#3.4).

## System Architecture

The model loading and rendering system is built around a hierarchical structure that separates data loading from rendering logic, enabling efficient memory management and flexible rendering pipelines.

```mermaid
graph TB
    subgraph "File Formats"
        SDKMESH["SDKMESH Files<br/>.sdkmesh"]
        CMO["CMO Files<br/>.cmo"]
        VBO["VBO Files<br/>.vbo"]
    end
    
    subgraph "Loaders"
        SDKLoader["Model::CreateFromSDKMESH()"]
        CMOLoader["Model::CreateFromCMO()"]
        VBOLoader["Model::CreateFromVBO()"]
    end
    
    subgraph "Model Structure"
        Model["Model<br/>Container"]
        ModelMesh["ModelMesh<br/>Geometry Groups"]
        ModelMeshPart["ModelMeshPart<br/>Submeshes"]
        ModelBone["ModelBone<br/>Skeleton Data"]
    end
    
    subgraph "Rendering Resources"
        VB["Vertex Buffers<br/>ID3D11Buffer"]
        IB["Index Buffers<br/>ID3D11Buffer"]
        IL["Input Layouts<br/>ID3D11InputLayout"]
        Effects["IEffect<br/>Shaders & Materials"]
    end
    
    subgraph "Primitive Generation"
        GeoPrim["GeometricPrimitive<br/>Basic Shapes"]
        PrimBatch["PrimitiveBatch<br/>Custom Geometry"]
    end
    
    SDKMESH --> SDKLoader
    CMO --> CMOLoader
    VBO --> VBOLoader
    
    SDKLoader --> Model
    CMOLoader --> Model
    VBOLoader --> Model
    
    Model --> ModelMesh
    Model --> ModelBone
    ModelMesh --> ModelMeshPart
    
    ModelMeshPart --> VB
    ModelMeshPart --> IB
    ModelMeshPart --> IL
    ModelMeshPart --> Effects
    
    GeoPrim --> Model
    PrimBatch --> VB
```

Sources: [Inc/Model.h:244-412](), [Inc/GeometricPrimitive.h:47-218](), [Inc/PrimitiveBatch.h:47-178]()

## Supported File Formats

DirectXTK supports three primary 3D file formats, each optimized for different use cases and toolchains.

| Format | Extension | Primary Use Case | Animation Support | Material Support |
|--------|-----------|------------------|-------------------|------------------|
| SDKMESH | .sdkmesh | DirectX SDK legacy content | Yes | Standard materials |
| CMO | .cmo | Visual Studio projects | Yes | DGSL shaders |
| VBO | .vbo | Simple mesh data | No | Basic effects only |

### SDKMESH Format

SDKMESH files support complex models with multiple materials, bone animation, and various vertex formats. The loader handles both version 1 and version 2 formats with PBR material support.

```mermaid
graph LR
    subgraph "SDKMESH Loading Pipeline"
        File["SDKMESH File"]
        Header["SDKMESH_HEADER<br/>Validation"]
        VBHeaders["Vertex Buffer<br/>Headers"]
        IBHeaders["Index Buffer<br/>Headers"]
        Materials["Material Data<br/>v1 or v2"]
        Frames["Frame/Bone Data<br/>Optional"]
        
        File --> Header
        Header --> VBHeaders
        Header --> IBHeaders
        Header --> Materials
        Header --> Frames
        
        VBHeaders --> VBCreate["Create ID3D11Buffer"]
        IBHeaders --> IBCreate["Create ID3D11Buffer"] 
        Materials --> EffectCreate["Create Effects"]
        Frames --> BoneCreate["Create ModelBone"]
    end
```

Sources: [Src/ModelLoadSDKMESH.cpp:372-816](), [Src/ModelLoadSDKMESH.cpp:189-363]()

### CMO Format

CMO files are optimized for Visual Studio Shader Designer (DGSL) workflows and support advanced material properties and UV transformations.

```mermaid
graph LR
    subgraph "CMO Loading Pipeline"
        CMOFile["CMO File"]
        MeshCount["Mesh Count"]
        MatData["Material Data<br/>+ DGSL Shaders"]
        SubMesh["Submesh Data"]
        VBData["Vertex Buffers"]
        SkinData["Skinning Data<br/>Optional"]
        BoneData["Bone Data<br/>Optional"]
        
        CMOFile --> MeshCount
        MeshCount --> MatData
        MatData --> SubMesh
        SubMesh --> VBData
        VBData --> SkinData
        SkinData --> BoneData
        
        MatData --> DGSLEffect["DGSLEffect Creation"]
        VBData --> VBCombine["Combine Multi-stream"]
        BoneData --> BoneGraph["Build Bone Graph"]
    end
```

Sources: [Src/ModelLoadCMO.cpp:110-803](), [Src/ModelLoadCMO.cpp:717-768]()

### VBO Format

VBO files provide a simple format for basic mesh data without advanced features, suitable for procedural or simple static geometry.

Sources: [Src/ModelLoadVBO.cpp:49-178]()

## Model Data Structure

The model system uses a three-tier hierarchy that separates logical groupings from rendering resources.

```mermaid
graph TB
    subgraph "Model Hierarchy"
        Model["Model<br/>- meshes: ModelMesh::Collection<br/>- bones: ModelBone::Collection<br/>- boneMatrices: TransformArray<br/>- invBindPoseMatrices: TransformArray<br/>- name: wstring"]
        
        ModelMesh["ModelMesh<br/>- meshParts: ModelMeshPart::Collection<br/>- boundingSphere: BoundingSphere<br/>- boundingBox: BoundingBox<br/>- boneIndex: uint32_t<br/>- boneInfluences: vector&lt;uint32_t&gt;<br/>- name: wstring<br/>- ccw: bool<br/>- pmalpha: bool"]
        
        ModelMeshPart["ModelMeshPart<br/>- indexCount: uint32_t<br/>- startIndex: uint32_t<br/>- vertexOffset: int32_t<br/>- vertexStride: uint32_t<br/>- primitiveType: D3D_PRIMITIVE_TOPOLOGY<br/>- indexFormat: DXGI_FORMAT<br/>- inputLayout: ComPtr&lt;ID3D11InputLayout&gt;<br/>- indexBuffer: ComPtr&lt;ID3D11Buffer&gt;<br/>- vertexBuffer: ComPtr&lt;ID3D11Buffer&gt;<br/>- effect: shared_ptr&lt;IEffect&gt;<br/>- vbDecl: shared_ptr&lt;InputLayoutCollection&gt;<br/>- isAlpha: bool"]
        
        ModelBone["ModelBone<br/>- parentIndex: uint32_t<br/>- childIndex: uint32_t<br/>- siblingIndex: uint32_t<br/>- name: wstring<br/>+ c_Invalid: uint32_t(-1)"]
    end
    
    Model --> ModelMesh
    ModelMesh --> ModelMeshPart
    Model --> ModelBone
```

Sources: [Inc/Model.h:244-262](), [Inc/Model.h:178-200](), [Inc/Model.h:124-173](), [Inc/Model.h:83-119]()

## Rendering Pipeline

The rendering system provides multiple draw methods optimized for different scenarios, from simple static models to complex animated characters.

```mermaid
graph TB
    subgraph "Rendering Methods"
        StaticDraw["Model::Draw()<br/>Static rendering"]
        BoneDraw["Model::Draw()<br/>With bone transforms"]
        SkinnedDraw["Model::DrawSkinned()<br/>Vertex skinning"]
        CustomDraw["ModelMeshPart::Draw()<br/>Custom effects"]
    end
    
    subgraph "State Management"
        PrepState["ModelMesh::PrepareForRendering()<br/>- Blend states<br/>- Rasterizer states<br/>- Depth states"]
        CommonStates["CommonStates<br/>Predefined states"]
    end
    
    subgraph "Effect Application"
        EffectSet["Set Effect Parameters<br/>- World/View/Projection<br/>- Bone matrices<br/>- Material properties"]
        DrawCall["ID3D11DeviceContext<br/>DrawIndexed()"]
    end
    
    StaticDraw --> PrepState
    BoneDraw --> PrepState
    SkinnedDraw --> PrepState
    CustomDraw --> PrepState
    
    PrepState --> CommonStates
    PrepState --> EffectSet
    EffectSet --> DrawCall
```

Sources: [Inc/Model.h:264-287](), [Inc/Model.h:203-236](), [Inc/Model.h:154-172]()

## Animation and Bone System

The bone system supports hierarchical skeletal animation with proper parent-child relationships and transform inheritance.

```mermaid
graph TB
    subgraph "Bone Structure"
        RootBone["Root Bone<br/>parentIndex = c_Invalid"]
        ChildBone1["Child Bone 1<br/>parentIndex = 0"]
        ChildBone2["Child Bone 2<br/>parentIndex = 0"]
        GrandChild["Grand Child<br/>parentIndex = 1"]
        
        RootBone --> ChildBone1
        RootBone --> ChildBone2
        ChildBone1 --> GrandChild
    end
    
    subgraph "Transform Processing"
        LocalTransforms["Local Bone Matrices<br/>boneMatrices"]
        AbsTransforms["Absolute Transforms<br/>CopyAbsoluteBoneTransforms()"]
        InvBindPose["Inverse Bind Pose<br/>invBindPoseMatrices"]
        FinalTransforms["Final Skinning Matrices<br/>Absolute * InvBindPose"]
    end
    
    subgraph "Mesh Binding"
        BoneInfluences["Mesh Bone Influences<br/>boneInfluences[]"]
        VertexWeights["Vertex Weights<br/>BLENDWEIGHT semantic"]
        VertexIndices["Bone Indices<br/>BLENDINDICES semantic"]
    end
    
    LocalTransforms --> AbsTransforms
    AbsTransforms --> FinalTransforms
    InvBindPose --> FinalTransforms
    
    FinalTransforms --> BoneInfluences
    BoneInfluences --> VertexWeights
    BoneInfluences --> VertexIndices
```

Sources: [Inc/Model.h:83-119](), [Inc/Model.h:289-307](), [Src/ModelLoadSDKMESH.cpp:761-813]()

## Vertex Types and Input Layouts

The system supports multiple vertex formats optimized for different rendering scenarios and effect types.

| Vertex Type | Use Case | Semantics |
|-------------|----------|-----------|
| `VertexPositionNormalTexture` | Basic lit models | POSITION, NORMAL, TEXCOORD |
| `VertexPositionNormalTangentColorTexture` | DGSL/advanced materials | POSITION, NORMAL, TANGENT, COLOR, TEXCOORD |
| `VertexPositionNormalTangentColorTextureSkinning` | Animated models | Above + BLENDINDICES, BLENDWEIGHT |
| `VertexPositionColor` | Debug/wireframe | POSITION, COLOR |
| `VertexPositionTexture` | Simple textured quads | POSITION, TEXCOORD |

Sources: [Inc/VertexTypes.h:280-310](), [Inc/VertexTypes.h:356-436](), [Inc/VertexTypes.h:441-525]()

## Geometric Primitive Generation

DirectXTK provides built-in generation of common 3D shapes through the `GeometricPrimitive` class.

```mermaid
graph LR
    subgraph "Primitive Factories"
        CreateCube["CreateCube()"]
        CreateSphere["CreateSphere()"]
        CreateCylinder["CreateCylinder()"]
        CreateTorus["CreateTorus()"]
        CreateTeapot["CreateTeapot()"]
        CreateCustom["CreateCustom()"]
    end
    
    subgraph "Generated Data"
        VertexData["VertexPositionNormalTexture<br/>Vertices"]
        IndexData["uint16_t Indices"]
        VB["Vertex Buffer<br/>ID3D11Buffer"]
        IB["Index Buffer<br/>ID3D11Buffer"]
    end
    
    subgraph "Rendering"
        BasicEffect["Built-in BasicEffect"]
        CustomEffect["Custom IEffect"]
        DrawCall["GeometricPrimitive::Draw()"]
    end
    
    CreateCube --> VertexData
    CreateSphere --> VertexData
    CreateCylinder --> VertexData
    CreateTorus --> VertexData
    CreateTeapot --> VertexData
    CreateCustom --> VertexData
    
    VertexData --> VB
    IndexData --> IB
    
    VB --> DrawCall
    IB --> DrawCall
    BasicEffect --> DrawCall
    CustomEffect --> DrawCall
```

Sources: [Inc/GeometricPrimitive.h:63-114](), [Inc/GeometricPrimitive.h:176-202]()

## Usage Patterns

### Basic Model Loading and Rendering

```cpp
// Load model from file
auto model = Model::CreateFromSDKMESH(device, L"model.sdkmesh", effectFactory);

// Render in game loop
model->Draw(deviceContext, states, world, view, projection);
```

### Animated Model Rendering

```cpp
// Update bone transforms
model->CopyAbsoluteBoneTransformsTo(numBones, boneTransforms);

// Apply animation transforms to bones
// ... update boneTransforms with animation data ...

// Render with skinning
model->DrawSkinned(deviceContext, states, numBones, boneTransforms, 
                   world, view, projection);
```

### Custom Effect Usage

```cpp
// Modify individual mesh part effects
for (auto& mesh : model->meshes) {
    for (auto& part : mesh->meshParts) {
        part->ModifyEffect(device, myCustomEffect);
    }
}
model->Modified(); // Notify changes
```

Sources: [Inc/Model.h:315-351](), [Inc/Model.h:224-230](), [Inc/Model.h:171-172]()

---

# Page: Post-Processing Effects

# Post-Processing Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffectFactory.cpp
- Src/DualPostProcess.cpp
- Src/EffectFactory.cpp
- Src/PBREffectFactory.cpp
- Src/ToneMapPostProcess.cpp

</details>



This document describes the post-processing effects system in DirectXTK, which provides screen-space visual effects that can be applied to rendered images before they are displayed. The system includes support for basic effects (like grayscale and blur), dual-texture operations, and tone mapping for HDR content.

For information about the graphics rendering pipeline, see [Graphics System](#2). For details about the Effects System which handles shader management, see [Effects System](#2.3).

## System Overview

DirectXTK provides a post-processing framework to apply various screen-space effects to already rendered images. The system consists of three main components that inherit from the `IPostProcess` interface:

- `BasicPostProcess`: Single-texture effects like grayscale, blur, downscaling
- `DualPostProcess`: Effects that combine two textures
- `ToneMapPostProcess`: HDR to LDR tone mapping operations

All post-process effects operate by rendering a full-screen quad and applying a pixel shader to transform the input texture(s).

```mermaid
classDiagram
    class "IPostProcess" {
        <<interface>>
        +Process(deviceContext, setCustomState)
    }
    
    class "BasicPostProcess" {
        +SetEffect(Effect fx)
        +SetSourceTexture(SRV texture)
        +SetGaussianParameter(float multiplier)
        +SetBloomExtractParameter(float threshold)
        +SetBloomBlurParameters(bool horizontal, float size, float brightness)
    }
    
    class "DualPostProcess" {
        +SetEffect(Effect fx)
        +SetSourceTexture(SRV texture)
        +SetSourceTexture2(SRV texture)
        +SetMergeParameters(float weight1, float weight2)
        +SetBloomCombineParameters(float bloom, float base, float bloomSaturation, float baseSaturation)
    }
    
    class "ToneMapPostProcess" {
        +SetOperator(Operator op)
        +SetTransferFunction(TransferFunction func)
        +SetHDRSourceTexture(SRV texture)
        +SetColorRotation(ColorPrimaryRotation value)
        +SetExposure(float value)
        +SetST2084Parameter(float paperWhiteNits)
    }
    
    IPostProcess <|-- BasicPostProcess
    IPostProcess <|-- DualPostProcess
    IPostProcess <|-- ToneMapPostProcess
```

Sources: [Inc/PostProcess.h:48-65](), [Inc/PostProcess.h:70-121](), [Inc/PostProcess.h:126-169](), [Inc/PostProcess.h:174-247]()

## Post-Process Implementation Architecture

The implementation of post-process effects follows a common pattern using the PIMPL (Pointer to Implementation) idiom:

```mermaid
classDiagram
    class "Post-Process Class" {
        -pImpl: std::unique_ptr<Impl>
        +Process(deviceContext, setCustomState)
        +Effect-specific methods()
    }
    
    class "Impl" {
        -DeviceResources resources
        -ConstantBuffer constants
        -currentEffect
        -parameters
        +Process(deviceContext, setCustomState)
        +SetDirtyFlag()
    }
    
    class "DeviceResources" {
        -ID3D11Device* device
        -ID3D11VertexShader* vertexShader
        -ID3D11PixelShader* pixelShaders[]
        -std::mutex mutex
        +GetVertexShader()
        +GetPixelShader(index)
        +CommonStates stateObjects
    }
    
    class "SharedResourcePool" {
        +DemandCreate(device)
    }
    
    "Post-Process Class" --> "Impl" : owns
    "Impl" --> "DeviceResources" : shared_ptr
    "SharedResourcePool" --> "DeviceResources" : manages
```

Sources: [Src/BasicPostProcess.cpp:156-199](), [Src/DualPostProcess.cpp:133-169](), [Src/ToneMapPostProcess.cpp:250-286]()

## Basic Post-Processing Effects

The `BasicPostProcess` class provides single-texture effects that take one texture as input and produce a modified version.

### Supported Effects

| Effect | Description | Parameters |
|--------|-------------|------------|
| Copy | Simple copy of source texture | None |
| Monochrome | Converts image to grayscale | None |
| Sepia | Applies sepia tone filter | None |
| DownScale_2x2 | Reduces resolution by 2x2 | None |
| DownScale_4x4 | Reduces resolution by 4x4 | None |
| GaussianBlur_5x5 | 5x5 Gaussian blur | Multiplier (controls intensity) |
| BloomExtract | Extracts bright areas for bloom | Threshold (brightness cutoff) |
| BloomBlur | Blurs extracted bloom texture | Horizontal (direction), Size (blur radius), Brightness |

### Usage Pattern

```cpp
// Create the post-process effect
auto basicEffect = std::make_unique<BasicPostProcess>(device);

// Set the effect type and source texture
basicEffect->SetEffect(BasicPostProcess::GaussianBlur_5x5);
basicEffect->SetSourceTexture(myRenderedTextureSRV);
basicEffect->SetGaussianParameter(1.0f);

// Apply the effect, rendering to currently bound render target
basicEffect->Process(context);
```

Sources: [Src/BasicPostProcess.cpp:156-602](), [Inc/PostProcess.h:73-84]()

## Dual-Texture Post-Processing Effects

The `DualPostProcess` class provides effects that combine two textures, typically used for bloom compositing or other multi-pass effects.

### Supported Effects

| Effect | Description | Parameters |
|--------|-------------|------------|
| Merge | Combines two textures with specified weights | Weight1, Weight2 |
| BloomCombine | Combines base image with bloom texture | BloomIntensity, BaseIntensity, BloomSaturation, BaseSaturation |

### Usage Pattern

```cpp
// Create the post-process effect
auto dualEffect = std::make_unique<DualPostProcess>(device);

// Set the effect type and source textures
dualEffect->SetEffect(DualPostProcess::BloomCombine);
dualEffect->SetSourceTexture(baseTextureSRV);
dualEffect->SetSourceTexture2(bloomTextureSRV);
dualEffect->SetBloomCombineParameters(1.25f, 1.0f, 1.0f, 1.0f);

// Apply the effect, rendering to currently bound render target
dualEffect->Process(context);
```

Sources: [Src/DualPostProcess.cpp:133-344](), [Inc/PostProcess.h:129-134]()

## Tone Mapping Post-Processing Effects

The `ToneMapPostProcess` class provides operators and transfer functions for converting HDR (High Dynamic Range) content to LDR (Low Dynamic Range) for display. This is crucial for displaying HDR content on standard displays.

### Tone Mapping Operators

| Operator | Description |
|----------|-------------|
| None | Pass-through with no tone mapping |
| Saturate | Simple clamp to [0,1] range |
| Reinhard | Reinhard tone mapping operator (x/(1+x)) |
| ACESFilmic | Academy Color Encoding System filmic curve |

### Transfer Functions

| Function | Description |
|----------|-------------|
| Linear | Pass-through linear transfer function |
| SRGB | sRGB transfer function (Rec.709 and approximate sRGB display curve) |
| ST2084 | HDR10 transfer function (Rec.2020 color primaries and ST.2084 display curve) |

### Color Primary Rotations

| Rotation | Description |
|----------|-------------|
| HDTV_to_UHDTV | Rec.709 to Rec.2020 |
| DCI_P3_D65_to_UHDTV | DCI-P3-D65 to Rec.2020 |
| HDTV_to_DCI_P3_D65 | Rec.709 to DCI-P3-D65 |

Sources: [Src/ToneMapPostProcess.cpp:250-486](), [Inc/PostProcess.h:178-202]()

## Post-Processing Workflow

A typical workflow for applying post-processing effects involves multiple passes for complex effects like bloom:

```mermaid
flowchart TD
    A["Rendered Scene Texture"] --> B["BloomExtract\n(BasicPostProcess)"]
    B --> C["BloomBlur Horizontal\n(BasicPostProcess)"]
    C --> D["BloomBlur Vertical\n(BasicPostProcess)"]
    A --> E["Final Composition\n(DualPostProcess)"]
    D --> E
    E --> F["Tone Mapping (Optional)\n(ToneMapPostProcess)"]
    F --> G["Display"]
```

Sources: [Src/BasicPostProcess.cpp:226-324](), [Src/DualPostProcess.cpp:200-280](), [Src/ToneMapPostProcess.cpp:317-382]()

## Implementation Details

### Shader Management

Each post-processing class manages its own set of pixel shaders through a `DeviceResources` class that is shared across instances for the same device. The vertex shader is always a simple full-screen quad shader that generates geometry on-the-fly.

The shaders are lazily instantiated using the `DemandCreate` pattern:

```mermaid
flowchart TD
    A["Process() called"] --> B["Get vertex shader"]
    B --> C{{"Is shader\nalready created?"}}
    C -->|"Yes"| D["Use existing shader"]
    C -->|"No"| E["Create shader\nvia D3D11Device"]
    E --> F["Cache shader\nfor future use"]
    F --> D
    A --> G["Get pixel shader\nfor current effect"]
    G --> H{{"Is shader\nalready created?"}}
    H -->|"Yes"| I["Use existing shader"]
    H -->|"No"| J["Create shader\nvia D3D11Device"]
    J --> K["Cache shader\nfor future use"]
    K --> I
```

Sources: [Src/BasicPostProcess.cpp:96-152](), [Src/DualPostProcess.cpp:73-129](), [Src/ToneMapPostProcess.cpp:187-247]()

### Constant Buffer Management

Parameters for post-processing effects are passed to shaders through constant buffers that are updated when parameter values change:

1. When an effect parameter is changed, a dirty flag is set
2. Before processing, if the dirty flag is set, the constant buffer is updated
3. The constant buffer is bound to the pixel shader before rendering

```mermaid
sequenceDiagram
    participant App as Application
    participant PP as PostProcess
    participant Impl as Impl Class
    participant DC as D3D11DeviceContext
    
    App->>PP: SetParameter()
    PP->>Impl: SetParameter()
    Impl->>Impl: SetDirtyFlag()
    App->>PP: Process()
    PP->>Impl: Process()
    Impl->>Impl: Check dirty flags
    alt Parameters dirty
        Impl->>Impl: Update parameter values
    end
    alt ConstantBuffer dirty
        Impl->>DC: Update constant buffer
    end
    Impl->>DC: Set vertex/pixel shaders
    Impl->>DC: Set constant buffer
    Impl->>DC: Draw quad
```

Sources: [Src/BasicPostProcess.cpp:254-312](), [Src/DualPostProcess.cpp:224-268](), [Src/ToneMapPostProcess.cpp:341-370]()

### Rendering Process

All post-processing effects use the same rendering approach:

1. Set the input texture(s) as shader resource views
2. Set common states (blend, depth stencil, rasterizer)
3. Set vertex and pixel shaders
4. Update and bind constant buffers if necessary
5. Draw a full-screen triangle (that generates a quad in the pixel shader)

This method allows for efficient screen-space effects without the need to define explicit geometry.

Sources: [Src/BasicPostProcess.cpp:231-324](), [Src/DualPostProcess.cpp:200-280](), [Src/ToneMapPostProcess.cpp:317-382]()

## Performance Considerations

Post-processing effects are generally GPU-bound operations. When implementing multiple effects, consider:

1. Combining effects where possible to reduce render target switches
2. Downscaling the source texture for effects that don't require full resolution (especially blur effects)
3. Using simpler tone mapping operators (like Reinhard) for better performance when full ACES filmic curves aren't needed

For HDR content, the ST2084 transfer function has higher computational cost but is necessary for proper HDR10 output.

Sources: [Src/ToneMapPostProcess.cpp:383-485](), [Src/BasicPostProcess.cpp:382-481]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DirectXTK_Desktop_2022_Win10.sln
- Inc/SimpleMath.h
- Inc/SimpleMath.inl
- Src/Bezier.h
- Src/SimpleMath.cpp
- XWBTool/CmdLineHelpers.h
- XWBTool/settings.manifest
- XWBTool/xwbtool.cpp
- XWBTool/xwbtool_Desktop_2019.vcxproj
- XWBTool/xwbtool_Desktop_2019.vcxproj.filters
- XWBTool/xwbtool_Desktop_2022.vcxproj
- XWBTool/xwbtool_Desktop_2022.vcxproj.filters

</details>



This section covers the essential utility libraries and tools that support DirectXTK development. These include mathematical utilities, command-line tools for asset processing, and helper functions that simplify common DirectX operations.

For information about the core rendering and graphics systems that use these utilities, see [Graphics and Rendering](#3). For details about the audio system that uses the XWB tool, see [Audio System](#2.3).

## Overview

DirectXTK provides several categories of utility components that serve as foundational building blocks for game development:

### Utility Architecture

```mermaid
graph TB
    subgraph "Mathematical Utilities"
        SM[SimpleMath Library]
        BZ[Bezier Utilities]
        SM --> V2[Vector2]
        SM --> V3[Vector3] 
        SM --> V4[Vector4]
        SM --> MX[Matrix]
        SM --> QT[Quaternion]
        SM --> RC[Rectangle]
        BZ --> CP[CubicInterpolate]
        BZ --> CT[CubicTangent]
    end
    
    subgraph "Asset Processing Tools"
        XWT[XWBTool]
        XWT --> WB[Wave Bank Creation]
        XWT --> AF[Audio Format Support]
    end
    
    subgraph "Helper Libraries"
        CH[CmdLineHelpers]
        CS[CommonStates]
        DH[DirectXHelpers]
    end
    
    subgraph "DirectXTK Core Systems"
        RS[Rendering System]
        AS[Audio System]
        EF[Effects System]
    end
    
    SM --> RS
    SM --> EF
    XWT --> AS
    CS --> RS
    CH --> XWT
```

Sources: [Inc/SimpleMath.h:62-1157](), [XWBTool/xwbtool.cpp:1-2485](), [Src/Bezier.h:18-193]()

### Component Dependencies

```mermaid
graph LR
    subgraph "External Dependencies"
        DXM[DirectXMath]
        DXPV[DirectXPackedVector]
        DXC[DirectXCollision]
    end
    
    subgraph "SimpleMath Components"
        SM_V2["Vector2 : XMFLOAT2"]
        SM_V3["Vector3 : XMFLOAT3"] 
        SM_V4["Vector4 : XMFLOAT4"]
        SM_M["Matrix : XMFLOAT4X4"]
        SM_Q["Quaternion : XMFLOAT4"]
        SM_R["Rectangle"]
        SM_VP["Viewport"]
    end
    
    subgraph "Tool Components"
        XWB_Main["xwbtool.cpp main()"]
        XWB_WAV["WAVFileReader"]
        XWB_CMD["CmdLineHelpers"]
    end
    
    DXM --> SM_V2
    DXM --> SM_V3
    DXM --> SM_V4
    DXM --> SM_M
    DXM --> SM_Q
    DXPV --> SM_V4
    DXC --> SM_V3
    
    XWB_WAV --> XWB_Main
    XWB_CMD --> XWB_Main
```

Sources: [Inc/SimpleMath.h:27-29](), [XWBTool/xwbtool.cpp:59-63]()

## SimpleMath Library

The `SimpleMath` library provides a simplified C++ wrapper around DirectXMath, offering easy-to-use mathematical types and operations commonly needed in graphics programming.

### Core Mathematical Types

| Type | Base Class | Purpose |
|------|------------|---------|
| `Vector2` | `XMFLOAT2` | 2D vector operations |
| `Vector3` | `XMFLOAT3` | 3D vector operations |
| `Vector4` | `XMFLOAT4` | 4D vector operations |
| `Matrix` | `XMFLOAT4X4` | 4x4 matrix transformations |
| `Quaternion` | `XMFLOAT4` | Rotation representation |
| `Rectangle` | Custom | 2D rectangle operations |

### Vector Operations

The `Vector2`, `Vector3`, and `Vector4` classes provide comprehensive mathematical operations:

```mermaid
graph TB
    subgraph "Vector2 Operations"
        V2[Vector2]
        V2 --> V2_Basic[Basic Ops: +, -, *, /]
        V2 --> V2_Math[Math: Length, Dot, Cross]
        V2 --> V2_Util[Utilities: Normalize, Clamp]
        V2 --> V2_Static[Static: Distance, Lerp, Transform]
    end
    
    subgraph "Vector3 Operations"  
        V3[Vector3]
        V3 --> V3_Basic[Basic Ops: +, -, *, /]
        V3 --> V3_Math[Math: Length, Dot, Cross]
        V3 --> V3_Util[Utilities: Normalize, Clamp]
        V3 --> V3_Static[Static: Distance, Lerp, Transform]
    end
    
    subgraph "Vector4 Operations"
        V4[Vector4]
        V4 --> V4_Basic[Basic Ops: +, -, *, /]
        V4 --> V4_Math[Math: Length, Dot, Cross]
        V4 --> V4_Util[Utilities: Normalize, Clamp]
        V4 --> V4_Static[Static: Distance, Lerp, Transform]
    end
```

Sources: [Inc/SimpleMath.h:139-249](), [Inc/SimpleMath.h:253-370](), [Inc/SimpleMath.h:374-485]()

### Matrix and Quaternion Operations

The `Matrix` class provides comprehensive 4x4 matrix operations for transformations:

Key methods include:
- Transform creation: `CreateTranslation()`, `CreateRotation()`, `CreateScale()`
- View matrices: `CreateLookAt()`, `CreateWorld()`
- Projection matrices: `CreatePerspective()`, `CreateOrthographic()`
- Matrix operations: `Transpose()`, `Invert()`, `Decompose()`

The `Quaternion` class handles rotations with methods like:
- `CreateFromAxisAngle()`, `CreateFromYawPitchRoll()`
- `Slerp()`, `Lerp()` for interpolation
- `ToEuler()` for angle extraction

Sources: [Inc/SimpleMath.h:489-705](), [Inc/SimpleMath.h:707-853]()

### Predefined Constants

SimpleMath provides commonly used constant vectors:

```mermaid
graph LR
    subgraph "Vector2 Constants"
        V2_Zero["Vector2::Zero (0,0)"]
        V2_One["Vector2::One (1,1)"]
        V2_UnitX["Vector2::UnitX (1,0)"]
        V2_UnitY["Vector2::UnitY (0,1)"]
    end
    
    subgraph "Vector3 Constants"
        V3_Zero["Vector3::Zero (0,0,0)"]
        V3_One["Vector3::One (1,1,1)"]
        V3_Up["Vector3::Up (0,1,0)"]
        V3_Forward["Vector3::Forward (0,0,-1)"]
        V3_Right["Vector3::Right (1,0,0)"]
    end
```

Sources: [Src/SimpleMath.cpp:24-39]()

## XWBTool - Wave Bank Creation Tool

`XWBTool` is a command-line utility for creating XACT-compatible wave banks from WAV files. It generates binary `.xwb` files that can be used with DirectXTK's audio system.

### Tool Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        WAV[WAV Files]
        FL[File Lists]
        CMD[Command Line Args]
    end
    
    subgraph "XWBTool Core"
        Main["main() function"]
        Parser["Command Line Parser"]
        WAVReader["WAVFileReader"]
        Converter["Format Converter"]
    end
    
    subgraph "Output Generation"
        XWB[XWB Wave Bank]
        HDR[C++ Header]
        LOG[Console Output]
    end
    
    WAV --> WAVReader
    FL --> Parser
    CMD --> Parser
    Parser --> Main
    WAVReader --> Converter
    Converter --> XWB
    Main --> HDR
    Main --> LOG
```

Sources: [XWBTool/xwbtool.cpp:883-2485]()

### Supported Audio Formats

The tool supports multiple audio formats with validation:

| Format | Description | Requirements |
|--------|-------------|--------------|
| PCM | Uncompressed audio | 8-bit or 16-bit, up to 7 channels |
| ADPCM | Compressed audio | 1-2 channels, standard coefficients |
| xWMA | Windows Media Audio | Requires seek tables |
| XMA2 | Xbox compressed | Xbox-specific format |

### Command Line Options

Key XWBTool command line options:

- `-o <filename>`: Output wave bank filename
- `-s`: Create streaming wave bank
- `-c`: Force compact wave bank creation
- `-f`: Include friendly names
- `-af`: Use advanced format (4K alignment)
- `-r`: Recursive file search

Sources: [XWBTool/xwbtool.cpp:791-810](), [XWBTool/xwbtool.cpp:847-877]()

### Wave Bank Format Structure

```mermaid
graph TB
    subgraph "XWB File Structure"
        HDR[HEADER]
        BNK[BANKDATA]
        META[Entry Metadata]
        SEEK[Seek Tables]
        NAMES[Entry Names]
        DATA[Wave Data]
    end
    
    HDR --> BNK
    BNK --> META
    META --> SEEK
    SEEK --> NAMES
    NAMES --> DATA
    
    subgraph "Data Structures"
        HDR_S["HEADER::SIGNATURE = 'WBND'"]
        HDR_V["HEADER::VERSION = 44"]
        BNK_F["BANKDATA::FLAGS"]
        BNK_C["BANKDATA::dwEntryCount"]
    end
```

Sources: [XWBTool/xwbtool.cpp:152-271]()

## Additional Utilities

### Bezier Curve Support

The `Bezier.h` header provides cubic Bézier curve interpolation utilities:

- `CubicInterpolate()`: Performs cubic Bézier interpolation
- `CubicTangent()`: Computes tangent vectors
- `CreatePatchVertices()`: Generates tessellated patch geometry
- `CreatePatchIndices()`: Creates index buffers for patches

Sources: [Src/Bezier.h:20-193]()

### Command Line Helpers

The `CmdLineHelpers.h` provides utilities for command-line tools:

- `SConversion`: File conversion structure
- `SearchForFiles()`: Recursive file enumeration
- `ProcessFileList()`: File list processing
- `PrintLogo()`: Version information display

Sources: [XWBTool/CmdLineHelpers.h:31-375]()

### Integration with Core Systems

These utilities integrate extensively throughout DirectXTK:

```mermaid
graph LR
    subgraph "Utility Layer"
        SM[SimpleMath]
        BEZ[Bezier]
        XWB[XWBTool]
    end
    
    subgraph "Core Systems"
        EFF[Effects System]
        GEO[Geometric Primitives]
        MDL[Model System]
        AUD[Audio System]
    end
    
    SM --> EFF
    SM --> GEO
    SM --> MDL
    BEZ --> GEO
    XWB --> AUD
```

Sources: [Inc/SimpleMath.h:62-1157](), [Src/Bezier.h:18-193](), [XWBTool/xwbtool.cpp:1-2485]()

---

# Page: SimpleMath

# SimpleMath

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/SimpleMath.h
- Inc/SimpleMath.inl
- Src/Bezier.h
- Src/SimpleMath.cpp

</details>



SimpleMath is a simplified C++ math wrapper built on top of DirectXMath, providing an easier-to-use interface for common 3D graphics mathematics operations. It offers intuitive C++ operator overloading, static utility functions, and seamless integration with DirectX 11 rendering pipelines.

For information about other DirectXTK utility systems, see [Common States and Helper Functions](#4.3).

## Core Math Types

SimpleMath provides fundamental mathematical types commonly used in 3D graphics programming. All types are designed as lightweight wrappers around DirectXMath's SIMD-optimized structures.

```mermaid
classDiagram
    class Vector2 {
        +float x, y
        +Length() float
        +Normalize() void
        +Dot(Vector2) float
        +Cross(Vector2) Vector2
        +Distance(Vector2, Vector2)$ float
        +Lerp(Vector2, Vector2, float)$ Vector2
    }
    
    class Vector3 {
        +float x, y, z
        +Length() float
        +Normalize() void
        +Dot(Vector3) float
        +Cross(Vector3) Vector3
        +Distance(Vector3, Vector3)$ float
        +Lerp(Vector3, Vector3, float)$ Vector3
    }
    
    class Vector4 {
        +float x, y, z, w
        +Length() float
        +Normalize() void
        +Dot(Vector4) float
        +Cross(Vector4, Vector4) Vector4
        +Distance(Vector4, Vector4)$ float
        +Lerp(Vector4, Vector4, float)$ Vector4
    }
    
    class Matrix {
        +float _11, _12, ..., _44
        +Translation() Vector3
        +Determinant() float
        +Invert() Matrix
        +Transpose() Matrix
        +CreateTranslation(Vector3)$ Matrix
        +CreateRotationX(float)$ Matrix
        +CreateLookAt(Vector3, Vector3, Vector3)$ Matrix
    }
    
    class Quaternion {
        +float x, y, z, w
        +Length() float
        +Normalize() void
        +Conjugate() void
        +ToEuler() Vector3
        +CreateFromAxisAngle(Vector3, float)$ Quaternion
        +Slerp(Quaternion, Quaternion, float)$ Quaternion
    }
    
    Vector2 --|> XMFLOAT2 : inherits
    Vector3 --|> XMFLOAT3 : inherits
    Vector4 --|> XMFLOAT4 : inherits
    Matrix --|> XMFLOAT4X4 : inherits
    Quaternion --|> XMFLOAT4 : inherits
```

**Sources:** [Inc/SimpleMath.h:139-815]()

## Vector Operations

### Vector2 Class

The `Vector2` class provides 2D vector mathematics with support for position, direction, and texture coordinate operations.

| Operation Category | Methods | Description |
|-------------------|---------|-------------|
| **Construction** | `Vector2(float x, float y)` | Initialize with components |
| **Arithmetic** | `+`, `-`, `*`, `/`, `+=`, `-=` | Component-wise operations |
| **Geometric** | `Length()`, `LengthSquared()`, `Dot()`, `Cross()` | Vector mathematics |
| **Interpolation** | `Lerp()`, `SmoothStep()`, `Barycentric()` | Blending operations |
| **Transformation** | `Transform()`, `TransformNormal()` | Matrix/quaternion transforms |

```mermaid
graph LR
    Vector2["Vector2"] --> Methods["Core Methods"]
    Methods --> Arithmetic["+ - * / operators"]
    Methods --> Geometric["Length(), Dot(), Cross()"]
    Methods --> Interpolation["Lerp(), SmoothStep()"]
    Methods --> Transform["Transform(), TransformNormal()"]
    
    Vector2 --> Constants["Static Constants"]
    Constants --> Zero["Vector2::Zero"]
    Constants --> One["Vector2::One"] 
    Constants --> UnitX["Vector2::UnitX"]
    Constants --> UnitY["Vector2::UnitY"]
```

**Sources:** [Inc/SimpleMath.h:139-250](), [Inc/SimpleMath.inl:149-520]()

### Vector3 Class

The `Vector3` class is the primary 3D vector type, offering comprehensive 3D mathematics operations including cross products and 3D transformations.

Key features include:
- **Predefined constants**: `Up`, `Down`, `Forward`, `Backward`, `Left`, `Right`
- **Advanced interpolation**: `CatmullRom()`, `Hermite()` spline interpolation
- **Reflection operations**: `Reflect()`, `Refract()` for lighting calculations

**Sources:** [Inc/SimpleMath.h:253-371](), [Inc/SimpleMath.inl:527-898]()

### Vector4 Class

The `Vector4` class supports homogeneous coordinates and RGBA color operations. It provides 4D cross products and full matrix transformation support.

**Sources:** [Inc/SimpleMath.h:374-486](), [Inc/SimpleMath.inl:905-1489]()

## Matrix and Transformations

The `Matrix` class represents 4x4 transformation matrices using right-handed coordinate system conventions. It provides comprehensive support for 3D transformations and camera mathematics.

```mermaid
flowchart TD
    Matrix["Matrix Class"] --> Transform["Transformation Types"]
    Transform --> Translation["Translation"]
    Transform --> Rotation["Rotation"] 
    Transform --> Scale["Scale"]
    Transform --> Projection["Projection"]
    
    Translation --> CreateTrans["CreateTranslation()"]
    Rotation --> CreateRotX["CreateRotationX/Y/Z()"]
    Rotation --> CreateFromQuat["CreateFromQuaternion()"]
    Rotation --> CreateYPR["CreateFromYawPitchRoll()"]
    Scale --> CreateScale["CreateScale()"]
    
    Projection --> CreatePersp["CreatePerspectiveFieldOfView()"]
    Projection --> CreateOrtho["CreateOrthographic()"]
    
    Matrix --> CameraOps["Camera Operations"]
    CameraOps --> CreateLookAt["CreateLookAt()"]
    CameraOps --> CreateWorld["CreateWorld()"]
    
    Matrix --> Utility["Utility Operations"]
    Utility --> Decompose["Decompose()"]
    Utility --> Invert["Invert()"]
    Utility --> Transpose["Transpose()"]
```

### Key Matrix Methods

| Category | Method | Purpose |
|----------|--------|---------|
| **Creation** | `CreateTranslation()`, `CreateScale()`, `CreateRotationX/Y/Z()` | Basic transformations |
| **Camera** | `CreateLookAt()`, `CreateWorld()`, `CreatePerspectiveFieldOfView()` | View and projection matrices |
| **Analysis** | `Decompose()`, `Determinant()`, `ToEuler()` | Extract transformation components |
| **Properties** | `Up()`, `Right()`, `Forward()`, `Translation()` | Access directional vectors |

**Sources:** [Inc/SimpleMath.h:489-655](), [Inc/SimpleMath.inl:1496-2604]()

## Quaternions and Rotations

The `Quaternion` class provides robust 3D rotation representation with support for spherical linear interpolation and conversion between rotation formats.

```mermaid
graph TB
    Quaternion["Quaternion Class"] --> Creation["Creation Methods"]
    Creation --> FromAxis["CreateFromAxisAngle()"]
    Creation --> FromYPR["CreateFromYawPitchRoll()"]
    Creation --> FromMatrix["CreateFromRotationMatrix()"]
    Creation --> FromTo["FromToRotation()"]
    Creation --> LookRot["LookRotation()"]
    
    Quaternion --> Operations["Core Operations"]
    Operations --> Normalize["Normalize()"]
    Operations --> Conjugate["Conjugate()"]
    Operations --> ToEuler["ToEuler()"]
    
    Quaternion --> Interpolation["Interpolation"]
    Interpolation --> Lerp["Lerp()"]
    Interpolation --> Slerp["Slerp()"]
    Interpolation --> RotateTowards["RotateTowards()"]
    
    Quaternion --> Utility["Utility Functions"]
    Utility --> Angle["Angle()"]
    Utility --> Concatenate["Concatenate()"]
```

### Advanced Quaternion Operations

The quaternion implementation includes sophisticated rotation utilities:

- **`RotateTowards()`**: Incrementally rotate towards a target orientation
- **`FromToRotation()`**: Create rotation between two direction vectors  
- **`LookRotation()`**: Create orientation from forward and up vectors

**Sources:** [Inc/SimpleMath.h:712-806](), [Src/SimpleMath.cpp:66-144]()

## Utility Types

### Rectangle and Viewport

SimpleMath provides additional utility types for common graphics operations:

```mermaid
classDiagram
    class Rectangle {
        +long x, y, width, height
        +Contains(Vector2) bool
        +Intersects(Rectangle) bool
        +Intersect(Rectangle, Rectangle)$ Rectangle
        +Union(Rectangle, Rectangle)$ Rectangle
    }
    
    class Viewport {
        +float x, y, width, height
        +float minDepth, maxDepth
        +Project(Vector3, Matrix, Matrix, Matrix) Vector3
        +Unproject(Vector3, Matrix, Matrix, Matrix) Vector3
    }
    
    class Color {
        +float R(), G(), B(), A()
        +BGRA() XMCOLOR
        +RGBA() XMUBYTEN4
        +Premultiply() Color
    }
    
    class Plane {
        +Vector3 Normal()
        +float D()
        +DotCoordinate(Vector3) float
        +Transform(Plane, Matrix)$ Plane
    }
```

**Sources:** [Inc/SimpleMath.h:74-135](), [Inc/SimpleMath.h:658-708](), [Inc/SimpleMath.h:809-1014]()

## Bezier Curves

The Bezier module provides template-based cubic Bezier interpolation for smooth curve generation, particularly useful for animation and surface tessellation.

```mermaid
flowchart LR
    Bezier["Bezier Module"] --> Cubic["Cubic Interpolation"]
    Cubic --> CubicInterp["CubicInterpolate<T>()"]
    Cubic --> CubicTang["CubicTangent<T>()"]
    
    Bezier --> Patch["Patch Generation"]
    Patch --> CreateVerts["CreatePatchVertices()"]
    Patch --> CreateIndices["CreatePatchIndices()"]
    
    Bezier --> Specialization["XMVECTOR Specialization"]
    Specialization --> OptimizedSIMD["SIMD-optimized operations"]
```

### Bezier Functions

| Function | Purpose |
|----------|---------|
| `CubicInterpolate<T>()` | Interpolate between four control points |
| `CubicTangent<T>()` | Compute tangent vector at specified time |
| `CreatePatchVertices()` | Generate tessellated patch geometry |
| `CreatePatchIndices()` | Generate triangle indices for patch |

**Sources:** [Src/Bezier.h:18-193]()

## Integration with DirectXMath

SimpleMath seamlessly integrates with the underlying DirectXMath library while providing a more accessible interface:

```mermaid
graph TB
    SimpleMath["SimpleMath Types"] --> Conversion["Implicit Conversion"]
    Conversion --> ToXM["operator XMVECTOR()"]
    Conversion --> ToXMMatrix["operator XMMATRIX()"]
    
    SimpleMath --> Construction["Construction from DirectXMath"]
    Construction --> FromXMV["Vector3(FXMVECTOR)"]
    Construction --> FromXMM["Matrix(CXMMATRIX)"]
    
    DirectXMath["DirectXMath SIMD"] --> Operations["SIMD Operations"]
    Operations --> Load["XMLoadFloat3()"]
    Operations --> Store["XMStoreFloat3()"]
    Operations --> Compute["XMVector3Length()"]
    
    SimpleMath --> DirectXMath
```

All SimpleMath types provide implicit conversion operators to their corresponding DirectXMath SIMD types, enabling efficient computation while maintaining ease of use.

**Sources:** [Inc/SimpleMath.h:155](), [Inc/SimpleMath.h:269](), [Inc/SimpleMath.h:390](), [Inc/SimpleMath.h:535](), [Inc/SimpleMath.h:729]()

---

# Page: XWBTool

# XWBTool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DirectXTK_Desktop_2022_Win10.sln
- XWBTool/CmdLineHelpers.h
- XWBTool/settings.manifest
- XWBTool/xwbtool.cpp
- XWBTool/xwbtool_Desktop_2019.vcxproj
- XWBTool/xwbtool_Desktop_2019.vcxproj.filters
- XWBTool/xwbtool_Desktop_2022.vcxproj
- XWBTool/xwbtool_Desktop_2022.vcxproj.filters

</details>



## Overview

XWBTool is a command-line utility included with DirectXTK that builds wave banks from one or more WAV audio files. It generates binary wave banks compliant with XACT 3's Wave Bank (.XWB) format using the `HEADER`, `BANKDATA`, and `ENTRY` structures defined in the tool. The generated files can be efficiently loaded and used by DirectXTK's audio system.

For information about using the created wave banks at runtime, see page 2.3 (Audio System).

Sources: [XWBTool/xwbtool.cpp:4-9](), [XWBTool/xwbtool.cpp:152-271]()

## Purpose and Architecture

XWBTool creates optimized binary audio collections (wave banks) that can be efficiently loaded and used by games and applications. It supports both in-memory and streaming wave banks, allowing developers to choose the appropriate strategy based on their resource requirements. The tool preserves the original audio data without format conversion or compression.

**XWBTool Processing Architecture**

```mermaid
flowchart TD
    subgraph "Input Processing"
        wavfiles["WAV Files"]
        flist["File List (-flist)"]
        cmdopts["Command Line Options"]
    end

    subgraph "Core Processing"
        wavreader["DirectX::WAVFileReader"]
        converter["ConvertToMiniFormat()"]
        wavefiledata["WaveFile struct"]
        bankbuilder["Wave Bank Assembly"]
    end

    subgraph "Output Generation"
        xwbfile["HEADER + BANKDATA + ENTRY[] + WaveData"]
        headerfile["C++ Header (.h)"]
    end

    wavfiles --> wavreader
    flist --> cmdopts
    wavreader --> converter
    converter --> wavefiledata
    wavefiledata --> bankbuilder
    cmdopts --> bankbuilder
    bankbuilder --> xwbfile
    bankbuilder --> headerfile
```

Sources: [XWBTool/xwbtool.cpp:1487-1938](), [XWBTool/xwbtool.cpp:812-829](), [XWBTool/xwbtool.cpp:357-782]()

## Supported Audio Formats

XWBTool supports WAV files containing various audio formats. The table below summarizes the supported formats:

| Format | `MINIWAVEFORMAT` Tag | Description | Limitations |
|--------|---------------------|-------------|-------------|
| PCM | `TAG_PCM` | Standard uncompressed audio | 8-bit or 16-bit only (`BITDEPTH_8`/`BITDEPTH_16`) |
| MS ADPCM | `TAG_ADPCM` | Microsoft ADPCM compressed audio | 1 or 2 channels only, requires standard coefficients |
| WMA/xWMA | `TAG_WMA` | Windows Media Audio | Requires seek tables ('dpds' chunk), 16-bit only |
| XMA2 | `TAG_XMA` | Xbox XMA2 format | Requires seek tables ('seek' chunk), Xbox platforms only |

Wave banks do not support `WAVE_FORMAT_IEEE_FLOAT` PCM data. The `ConvertToMiniFormat()` function validates all format requirements.

Sources: [XWBTool/xwbtool.cpp:357-782](), [XWBTool/xwbtool.cpp:179-182](), [XWBTool/xwbtool.cpp:184-185]()

## Wave Bank File Structure

XWBTool generates wave banks in the XACT 3 XWB format. This format uses a structured binary layout with segments for different data types.

**Wave Bank File Structure (XACT 3 XWB Format)**

```mermaid
classDiagram
    class HEADER {
        +uint32_t dwSignature "MAKEFOURCC('W','B','N','D')"
        +uint32_t dwVersion "44"  
        +uint32_t dwHeaderVersion "44"
        +REGION Segments[SEGIDX_COUNT]
    }
    
    class BANKDATA {
        +uint32_t dwFlags "TYPE_BUFFER|TYPE_STREAMING"
        +uint32_t dwEntryCount
        +char szBankName[BANKNAME_LENGTH]
        +uint32_t dwEntryMetaDataElementSize
        +uint32_t dwEntryNameElementSize  
        +uint32_t dwAlignment
        +MINIWAVEFORMAT CompactFormat
        +FILETIME BuildTime
    }
    
    class ENTRY {
        +uint32_t dwFlagsAndDuration
        +MINIWAVEFORMAT Format
        +REGION PlayRegion
        +SAMPLEREGION LoopRegion
    }
    
    class MINIWAVEFORMAT {
        +uint32_t wFormatTag : 2 "TAG_PCM|TAG_XMA|TAG_ADPCM|TAG_WMA"
        +uint32_t nChannels : 3
        +uint32_t nSamplesPerSec : 18
        +uint32_t wBlockAlign : 8
        +uint32_t wBitsPerSample : 1
    }

    class REGION {
        +uint32_t dwOffset
        +uint32_t dwLength
    }

    class SAMPLEREGION {
        +uint32_t dwStartSample
        +uint32_t dwTotalSamples
    }
    
    HEADER *-- BANKDATA : "Segments[SEGIDX_BANKDATA]"
    HEADER *-- "ENTRY[]" : "Segments[SEGIDX_ENTRYMETADATA]"
    HEADER *-- "SeekTables" : "Segments[SEGIDX_SEEKTABLES]"
    HEADER *-- "EntryNames" : "Segments[SEGIDX_ENTRYNAMES]"
    HEADER *-- "WaveData" : "Segments[SEGIDX_ENTRYWAVEDATA]"
    ENTRY *-- MINIWAVEFORMAT
    ENTRY *-- REGION
    ENTRY *-- SAMPLEREGION
    HEADER *-- REGION
```

Sources: [XWBTool/xwbtool.cpp:152-171](), [XWBTool/xwbtool.cpp:238-261](), [XWBTool/xwbtool.cpp:201-230](), [XWBTool/xwbtool.cpp:177-199](), [XWBTool/xwbtool.cpp:140-150]()

## Command Line Options

XWBTool provides a rich set of command-line options to control wave bank creation:

| Option | Long Form | Description |
|--------|-----------|-------------|
| `-r` | | Recursive wildcard filename search |
| `-flist <filename>` | `--file-list <filename>` | Use text file with list of input files (one per line) |
| `-s` | `--streaming` | Creates a streaming wave bank (otherwise in-memory) |
| `-af` | `--advanced-format` | For streaming, use 4K instead of 2K alignment (required for advanced format drives without 512e) |
| `-o <filename>` | | Output filename for the wave bank |
| `-h <h-filename>` | | Output C/C++ header file |
| `-l` | `--to-lowercase` | Force output filename to lowercase |
| `-y` | `--overwrite` | Overwrite existing output file |
| `-c` | `--compact` | Force creation of compact wavebank |
| `-nc` | `--no-compact` | Force creation of non-compact wavebank |
| `-f` | `--friendly-names` | Include entry friendly names |
| `-nologo` | | Suppress copyright message |
| | `--help` | Display help information |
| | `--version` | Display version information |

Sources: [XWBTool/xwbtool.cpp:847-876](), [XWBTool/xwbtool.cpp:864-876](), [XWBTool/xwbtool.cpp:887-909]()

## In-Memory vs. Streaming Wave Banks

XWBTool can create two types of wave banks using the `BANKDATA.dwFlags` field:

1. **In-Memory Wave Banks** (`TYPE_BUFFER`): The entire wave bank is loaded into memory at once. This provides fastest access but consumes more memory.

2. **Streaming Wave Banks** (`TYPE_STREAMING`): Audio data is streamed from disk as needed. This reduces memory usage but requires more I/O operations.

**Wave Bank Types Configuration**

```mermaid
flowchart TD
    subgraph "XWBTool Command Line"
        default["Default (no -s)"]
        streaming["-s, --streaming"]
        advformat["-af, --advanced-format"]
    end

    subgraph "BANKDATA.dwFlags Configuration"
        typebuffer["TYPE_BUFFER (0x00000000)"]
        typestreaming["TYPE_STREAMING (0x00000001)"]
    end

    subgraph "Alignment Settings"
        align2k["DVD_SECTOR_SIZE (2048 bytes)"]
        align4k["ALIGNMENT_ADVANCED_FORMAT (4096 bytes)"]
    end

    default --> typebuffer
    streaming --> typestreaming
    streaming --> align2k
    advformat --> align4k
```

When creating streaming wave banks for advanced format drives (4K native sectors without 512-byte emulation), use the `-af` option to ensure proper `ALIGNMENT_ADVANCED_FORMAT` alignment.

Sources: [XWBTool/xwbtool.cpp:128-134](), [XWBTool/xwbtool.cpp:242-244](), [XWBTool/xwbtool.cpp:1631-1633]()

## Compact Mode

XWBTool supports a compact mode for wave banks which optimizes storage for banks that contain homogeneous audio formats:

| Mode | Description |
|------|-------------|
| Compact | All audio entries share the same format, reducing metadata size |
| Non-compact | Each audio entry can have its own format, with separate metadata |

Use `-c` to force compact mode or `-nc` to force non-compact mode. If neither is specified, XWBTool automatically determines whether compact mode is possible based on the input files by comparing `MINIWAVEFORMAT` values.

Compact mode sets the `FLAGS_COMPACT` flag in `BANKDATA.dwFlags` and is beneficial when all audio files share the same format, as it stores a single `CompactFormat` instead of individual formats per entry.

Sources: [XWBTool/xwbtool.cpp:1720-1726](), [XWBTool/xwbtool.cpp:247](), [XWBTool/xwbtool.cpp:258]()

## Integration with DirectXTK Audio System

The wave banks created by XWBTool are designed for use with DirectXTK's audio system. The generated .xwb files contain binary audio data in the XACT 3 wave bank format that can be efficiently loaded and played back.

**Wave Bank Integration**

```mermaid
flowchart TD
    subgraph "Build Time"
        xwbtool["XWBTool.exe"]
        wavfiles["*.wav files"]  
        xwbfile["Generated .xwb file"]
    end
    
    subgraph "Runtime"
        audioengine["DirectXTK AudioEngine"]
        wavebank["Wave Bank Loading"]
        soundeffects["SoundEffect instances"]
    end
    
    wavfiles --> xwbtool
    xwbtool --> xwbfile
    xwbfile --> wavebank
    wavebank --> audioengine
    audioengine --> soundeffects
```

The XACT 3 compatible format ensures that the generated wave banks can be efficiently streamed or loaded into memory depending on the options specified during creation.

Sources: [XWBTool/xwbtool.cpp:4-9](), [XWBTool/xwbtool.cpp:124]()

## Example Usage

Here are some common usage examples for XWBTool:

1. Create a basic in-memory wave bank from multiple WAV files:
   ```
   XWBTool -o GameSounds.xwb sound1.wav sound2.wav sound3.wav
   ```

2. Create a streaming wave bank with auto-generated header file:
   ```
   XWBTool -s -o MusicBank.xwb -h MusicBank.h music1.wav music2.wav
   ```

3. Recursively scan a directory for WAV files:
   ```
   XWBTool -r -o AllSounds.xwb sounds\*.wav
   ```

4. Use a file list to specify input files:
   ```
   XWBTool -flist audiofiles.txt -o GameAudio.xwb
   ```

5. Create a compact wave bank with friendly names:
   ```
   XWBTool -c -f -o SFX.xwb sound1.wav sound2.wav
   ```

Sources: [XWBTool/xwbtool.cpp:883-909]()

## Implementation Details

XWBTool is implemented as a C++ command-line application. It utilizes the `WAVFileReader` component from DirectXTK to load and parse WAV files. The tool processes the WAV files, validates their formats, and constructs the wave bank structure according to the XACT 3 specification.

**Processing Pipeline Diagram**

```mermaid
flowchart LR
    subgraph "Input Processing"
        cmdline["Parse Command Line"]
        loadwav["Load WAV Files"]
        validate["Validate Formats"]
    end
    
    subgraph "Wave Bank Creation"
        metadata["Build Metadata"]
        compact["Determine Compact Mode"]
        buildHeader["Build Header"]
        buildEntries["Build Entries"]
        writeData["Write Wave Data"]
    end
    
    subgraph "Output Generation"
        writeBank["Write Wave Bank"]
        genHeader["Generate C/C++ Header"]
    end
    
    cmdline --> loadwav
    loadwav --> validate
    validate --> metadata
    metadata --> compact
    compact --> buildHeader
    buildHeader --> buildEntries
    buildEntries --> writeData
    writeData --> writeBank
    writeBank --> genHeader
```

The tool performs extensive validation to ensure that the input WAV files meet the format requirements for wave banks. It checks aspects such as channel count, bits per sample, block alignment, and compatibility with the selected wave bank type.

Sources: [XWBTool/xwbtool.cpp:1-950](), [Audio/WAVFileReader.cpp:534-590]()

## Compatibility Considerations

XWBTool generates wave banks compatible with the DirectXTK audio system. While it's inspired by the XACT 3 wave bank format from the legacy DirectX SDK, it's specifically designed for use with DirectXTK applications.

Some important compatibility considerations:

1. Wave banks created by XWBTool can be used across platforms supported by DirectXTK.
2. XMA2 format is only supported on Xbox platforms.
3. For Windows, PCM and ADPCM are the most widely compatible formats.
4. Wave banks do not support IEEE float PCM data.
5. There are restrictions on channel counts and bit depths for various formats.

Sources: [XWBTool/xwbtool.cpp:357-782]()

## Summary

XWBTool is an essential utility for DirectXTK audio development, allowing the creation of optimized wave banks from WAV files. These wave banks can be efficiently loaded and played by the DirectXTK audio engine. The tool supports both in-memory and streaming wave banks, various audio formats, and offers extensive customization through command-line options.

---

# Page: Common States and Helper Functions

# Common States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/DDSTextureLoader.h
- Inc/DirectXHelpers.h
- Inc/ScreenGrab.h
- Inc/SpriteFont.h
- Inc/WICTextureLoader.h
- Inc/XboxDDSTextureLoader.h
- Src/GeometricPrimitive.cpp
- Src/Geometry.cpp
- Src/GraphicsMemory.cpp
- Src/Model.cpp
- Src/PrimitiveBatch.cpp
- Src/SharedResourcePool.h
- Src/SpriteBatch.cpp
- Src/SpriteFont.cpp
- Src/XboxDDSTextureLoader.cpp

</details>



The `CommonStates` class in DirectXTK provides a collection of pre-configured DirectX 11 state objects that are commonly used in 3D graphics applications. It implements a lazy-creation pattern to efficiently manage state objects like blend states, depth-stencil states, rasterizer states, and sampler states. This simplifies the process of setting up the rendering pipeline and reduces boilerplate code.

## Overview

```mermaid
classDiagram
    class CommonStates {
        +Opaque() ID3D11BlendState*
        +AlphaBlend() ID3D11BlendState*
        +Additive() ID3D11BlendState*
        +NonPremultiplied() ID3D11BlendState*
        +DepthNone() ID3D11DepthStencilState*
        +DepthDefault() ID3D11DepthStencilState*
        +DepthRead() ID3D11DepthStencilState*
        +DepthReverseZ() ID3D11DepthStencilState*
        +DepthReadReverseZ() ID3D11DepthStencilState*
        +CullNone() ID3D11RasterizerState*
        +CullClockwise() ID3D11RasterizerState*
        +CullCounterClockwise() ID3D11RasterizerState*
        +Wireframe() ID3D11RasterizerState*
        +PointWrap() ID3D11SamplerState*
        +PointClamp() ID3D11SamplerState*
        +LinearWrap() ID3D11SamplerState*
        +LinearClamp() ID3D11SamplerState*
        +AnisotropicWrap() ID3D11SamplerState*
        +AnisotropicClamp() ID3D11SamplerState*
    }
    
    class Impl {
        -ID3D11Device mDevice
        -ID3D11BlendState* opaque
        -ID3D11BlendState* alphaBlend
        -ID3D11BlendState* additive
        -ID3D11BlendState* nonPremultiplied
        -ID3D11DepthStencilState* depthNone
        -ID3D11DepthStencilState* depthDefault
        -ID3D11DepthStencilState* depthRead
        -ID3D11DepthStencilState* depthReverseZ
        -ID3D11DepthStencilState* depthReadReverseZ
        -ID3D11RasterizerState* cullNone
        -ID3D11RasterizerState* cullClockwise
        -ID3D11RasterizerState* cullCounterClockwise
        -ID3D11RasterizerState* wireframe
        -ID3D11SamplerState* pointWrap
        -ID3D11SamplerState* pointClamp
        -ID3D11SamplerState* linearWrap
        -ID3D11SamplerState* linearClamp
        -ID3D11SamplerState* anisotropicWrap
        -ID3D11SamplerState* anisotropicClamp
        +CreateBlendState()
        +CreateDepthStencilState()
        +CreateRasterizerState()
        +CreateSamplerState()
    }
    
    CommonStates o-- Impl : Contains
```

Sources: [Inc/CommonStates.h:43-88](), [Src/CommonStates.cpp:22-67]()

`CommonStates` is designed with a public API that provides access to commonly used state objects, while internally using an implementation class (`Impl`) that handles the actual creation and management of these objects. The class utilizes a reference-counted implementation pattern and a shared resource pool to ensure only one set of states is created per device.

## Architecture

```mermaid
flowchart TD
    App["Application Code"] --> |"Creates"| CS["CommonStates"]
    CS --> |"Provides"| BS["Blend States"]
    CS --> |"Provides"| DSS["Depth-Stencil States"]
    CS --> |"Provides"| RS["Rasterizer States"]
    CS --> |"Provides"| SS["Sampler States"]
    
    CS --> |"Uses"| Impl["Internal Impl"]
    Impl --> |"Creates on demand"| D3D["D3D11 State Objects"]
    
    subgraph "DirectXTK Components"
        SP["SpriteBatch"]
        GP["GeometricPrimitive"]
        PP["PostProcess"]
        M["Model"]
    end
    
    SP --> |"Uses"| CS
    GP --> |"Uses"| CS
    PP --> |"Uses"| CS
    M --> |"Uses"| CS
```

Sources: [Src/CommonStates.cpp:26-67](), [Src/Model.h:202-207](), [Src/BasicPostProcess.cpp:243-246](), [Src/ToneMapPostProcess.cpp:328-331]()

The `CommonStates` class is used by various DirectXTK components to obtain standardized state objects. The implementation uses lazy initialization via the `DemandCreate` helper to create state objects only when they are first requested, and then caches them for future use.

## State Object Categories

### Blend States

Blend states control how pixel color values from a rendering operation are combined with existing color values in a render target.

| Method | Description | Source Blend | Destination Blend |
|--------|-------------|--------------|-------------------|
| `Opaque()` | No blending - new pixels completely replace existing pixels | `D3D11_BLEND_ONE` | `D3D11_BLEND_ZERO` |
| `AlphaBlend()` | Alpha blending - combines pixels based on the source alpha value | `D3D11_BLEND_ONE` | `D3D11_BLEND_INV_SRC_ALPHA` |
| `Additive()` | Additive blending - adds source pixels to destination | `D3D11_BLEND_SRC_ALPHA` | `D3D11_BLEND_ONE` |
| `NonPremultiplied()` | Alpha blending without premultiplication | `D3D11_BLEND_SRC_ALPHA` | `D3D11_BLEND_INV_SRC_ALPHA` |

Sources: [Src/CommonStates.cpp:77-99](), [Src/CommonStates.cpp:204-238]()

### Depth-Stencil States

Depth-stencil states control depth testing and writing to the depth buffer.

| Method | Description | Depth Enabled | Depth Write | Depth Function |
|--------|-------------|---------------|-------------|----------------|
| `DepthNone()` | No depth testing or writing | `false` | `false` | N/A |
| `DepthDefault()` | Standard depth testing and writing | `true` | `true` | `LESS_EQUAL` |
| `DepthRead()` | Read-only depth testing | `true` | `false` | `LESS_EQUAL` |
| `DepthReverseZ()` | Reverse Z depth testing | `true` | `true` | `GREATER_EQUAL` |
| `DepthReadReverseZ()` | Read-only reverse Z depth testing | `true` | `false` | `GREATER_EQUAL` |

Sources: [Src/CommonStates.cpp:102-132](), [Src/CommonStates.cpp:245-287]()

### Rasterizer States

Rasterizer states control how triangles are rendered, including culling mode and fill mode.

| Method | Description | Cull Mode | Fill Mode |
|--------|-------------|-----------|-----------|
| `CullNone()` | No culling - render both front and back faces | `D3D11_CULL_NONE` | `D3D11_FILL_SOLID` |
| `CullClockwise()` | Cull clockwise triangles (front faces in a right-handed system) | `D3D11_CULL_FRONT` | `D3D11_FILL_SOLID` |
| `CullCounterClockwise()` | Cull counter-clockwise triangles (back faces in a right-handed system) | `D3D11_CULL_BACK` | `D3D11_FILL_SOLID` |
| `Wireframe()` | Wireframe rendering with no culling | `D3D11_CULL_NONE` | `D3D11_FILL_WIREFRAME` |

Sources: [Src/CommonStates.cpp:135-154](), [Src/CommonStates.cpp:294-327]()

### Sampler States

Sampler states control how textures are sampled, including filtering and address modes.

| Method | Description | Filter | Address Mode |
|--------|-------------|--------|-------------|
| `PointWrap()` | Point filtering with wrap addressing | `D3D11_FILTER_MIN_MAG_MIP_POINT` | `D3D11_TEXTURE_ADDRESS_WRAP` |
| `PointClamp()` | Point filtering with clamp addressing | `D3D11_FILTER_MIN_MAG_MIP_POINT` | `D3D11_TEXTURE_ADDRESS_CLAMP` |
| `LinearWrap()` | Linear filtering with wrap addressing | `D3D11_FILTER_MIN_MAG_MIP_LINEAR` | `D3D11_TEXTURE_ADDRESS_WRAP` |
| `LinearClamp()` | Linear filtering with clamp addressing | `D3D11_FILTER_MIN_MAG_MIP_LINEAR` | `D3D11_TEXTURE_ADDRESS_CLAMP` |
| `AnisotropicWrap()` | Anisotropic filtering with wrap addressing | `D3D11_FILTER_ANISOTROPIC` | `D3D11_TEXTURE_ADDRESS_WRAP` |
| `AnisotropicClamp()` | Anisotropic filtering with clamp addressing | `D3D11_FILTER_ANISOTROPIC` | `D3D11_TEXTURE_ADDRESS_CLAMP` |

Sources: [Src/CommonStates.cpp:157-182](), [Src/CommonStates.cpp:334-385]()

## Implementation Details

### Lazy Creation and Resource Sharing

The `CommonStates` class uses several important patterns to efficiently manage state objects:

1. **PIMPL Pattern (Private Implementation)**: The implementation details are hidden in the `CommonStates::Impl` class, which keeps the public API clean.

2. **Lazy Initialization**: State objects are only created when first requested using the `DemandCreate` helper function, which checks if the object exists and creates it if needed.

3. **Shared Resource Pool**: A static resource pool ensures that only one set of state objects is created per D3D device, even if multiple `CommonStates` instances exist.

```mermaid
sequenceDiagram
    participant App as Application
    participant CS as CommonStates
    participant Impl as CommonStates::Impl
    participant Device as ID3D11Device
    
    App->>CS: Create(device)
    CS->>Impl: instancePool.DemandCreate(device)
    Note over Impl: Only one Impl per device
    
    App->>CS: AlphaBlend()
    CS->>Impl: DemandCreate(alphaBlend)
    
    opt If Not Yet Created
        Impl->>Impl: CreateBlendState(ONE, INV_SRC_ALPHA)
        Impl->>Device: CreateBlendState()
        Device-->>Impl: Return ID3D11BlendState
    end
    
    Impl-->>CS: Return cached ID3D11BlendState
    CS-->>App: Return ID3D11BlendState
```

Sources: [Src/CommonStates.cpp:68-72](), [Src/CommonStates.cpp:77-99](), [Src/CommonStates.cpp:189-192]()

### Helper Methods for State Creation

The `CommonStates::Impl` class provides helper methods to create the different types of state objects:

- `CreateBlendState`: Creates a blend state with specified source and destination blend modes
- `CreateDepthStencilState`: Creates a depth-stencil state with specified depth test/write settings
- `CreateRasterizerState`: Creates a rasterizer state with specified culling and fill modes
- `CreateSamplerState`: Creates a sampler state with specified filtering and addressing modes

Each of these helper methods encapsulates the creation of a specific type of D3D11 state object, handling the setup of the appropriate description structure and calling the appropriate D3D11 device method.

Sources: [Src/CommonStates.cpp:77-182]()

## Usage Examples

### Setting Up Render States for SpriteBatch

```cpp
// Create common states
auto states = std::make_unique<CommonStates>(device);

// In rendering code
spriteBatch->Begin(SpriteSortMode_Deferred, 
                   states->AlphaBlend(),
                   states->LinearClamp());
// Draw sprites
spriteBatch->End();
```

Sources: [Src/SpriteBatch.h:80-88]()

### Preparing a Mesh for Rendering

```cpp
void ModelMesh::PrepareForRendering(
    _In_ ID3D11DeviceContext* deviceContext,
    const CommonStates& states,
    bool alpha,
    bool wireframe) const
{
    // Set appropriate state objects based on parameters
    ID3D11BlendState* blendState = alpha ? states.AlphaBlend() : states.Opaque();
    ID3D11DepthStencilState* depthState = states.DepthDefault();
    ID3D11RasterizerState* rasterizerState = wireframe ? states.Wireframe() : 
        (ccw ? states.CullCounterClockwise() : states.CullClockwise());
    
    // Apply states to the device context
    deviceContext->OMSetBlendState(blendState, nullptr, 0xffffffff);
    deviceContext->OMSetDepthStencilState(depthState, 0);
    deviceContext->RSSetState(rasterizerState);
}
```

Sources: [Inc/Model.h:202-207]()

### Setting States for Post-Processing

```cpp
void BasicPostProcess::Impl::Process(
    _In_ ID3D11DeviceContext* deviceContext,
    const std::function<void __cdecl()>& setCustomState)
{
    // Set texture and sampler state
    ID3D11ShaderResourceView* textures[1] = { texture.Get() };
    deviceContext->PSSetShaderResources(0, 1, textures);
    
    auto sampler = mDeviceResources->stateObjects.LinearClamp();
    deviceContext->PSSetSamplers(0, 1, &sampler);
    
    // Set render states
    deviceContext->OMSetBlendState(mDeviceResources->stateObjects.Opaque(), nullptr, 0xffffffff);
    deviceContext->OMSetDepthStencilState(mDeviceResources->stateObjects.DepthNone(), 0);
    deviceContext->RSSetState(mDeviceResources->stateObjects.CullNone());
    
    // Set shaders and draw
    // ...
}
```

Sources: [Src/BasicPostProcess.cpp:231-324](), [Src/ToneMapPostProcess.cpp:316-334]()

## Best Practices

1. **Singleton Usage**: Since `CommonStates` uses a shared resource pool, you only need one instance per D3D device. Many DirectXTK components store a reference to a shared `CommonStates` instance.

2. **Efficient State Changes**: Group your drawing operations to minimize state changes. Change states only when necessary.

3. **Custom States**: `CommonStates` provides the most commonly used state configurations, but you can always create your own custom state objects for specific needs.

4. **Thread Safety**: The implementation includes mutex protection for thread-safe creation of state objects.

5. **State Object Lifetime**: The `CommonStates` class maintains the lifetime of the state objects it creates, so you don't need to release them.

Sources: [Src/CommonStates.cpp:66](), [Src/ToneMapPostProcess.cpp:131-152]()

---

# Page: Development and Quality Assurance

# Development and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/OneFuzzConfig.json
- build/onefuzz-setup.ps1

</details>



This document covers the development workflows, testing infrastructure, and quality assurance processes used in DirectXTK development. It details the automated testing systems, continuous integration pipelines, and security testing methodologies that ensure code quality and reliability across all supported platforms.

For information about building and configuring DirectXTK, see [Build System](#1.2). For specific testing procedures and quality measures, see [Testing and Quality Assurance](#5.1).

## Development Workflow Overview

DirectXTK employs a comprehensive development workflow that integrates multiple quality assurance systems to maintain high code standards across all supported platforms and configurations.

```mermaid
flowchart TD
    DEV["Developer Changes"] --> PR["Pull Request"]
    PR --> CI["CI/CD Pipeline"]
    
    CI --> BUILD["Multi-Platform Build"]
    CI --> STATIC["Static Analysis"]
    CI --> FUZZ["Fuzzing Tests"]
    CI --> UNIT["Unit Tests"]
    
    BUILD --> WIN["Windows Desktop"]
    BUILD --> UWP["UWP Platform"]
    BUILD --> XBOX["Xbox GDK"]
    
    STATIC --> CODEQL["CodeQL Analysis"]
    STATIC --> MSVC["MSVC Analysis"]
    STATIC --> VCPKG["VCPKG Validation"]
    
    FUZZ --> ONEFUZZ["OneFuzz Framework"]
    ONEFUZZ --> LIBFUZZ["libfuzzer Testing"]
    ONEFUZZ --> ASAN["AddressSanitizer"]
    
    WIN --> VALIDATE["Validation"]
    UWP --> VALIDATE
    XBOX --> VALIDATE
    CODEQL --> VALIDATE
    MSVC --> VALIDATE
    LIBFUZZ --> VALIDATE
    
    VALIDATE --> MERGE["Merge to Main"]
    VALIDATE --> REJECT["Request Changes"]
```

Sources: Based on architectural overview and CI/CD workflow patterns

## Continuous Integration and Testing

The DirectXTK project utilizes automated CI/CD workflows that perform comprehensive testing across multiple dimensions:

### Multi-Platform Build Validation

| Platform | Architectures | Build Tools | Test Coverage |
|----------|---------------|-------------|---------------|
| Windows Desktop | x86, x64, ARM64 | MSVC 2019/2022 | Full |
| Universal Windows Platform | x86, x64, ARM64 | MSVC 2019/2022 | Full |
| Xbox Game Development Kit | x64, ARM64 | MSVC 2022 | Platform-specific |

### Static Analysis Integration

The CI pipeline incorporates multiple static analysis tools:

- **CodeQL Analysis**: Security vulnerability detection and code quality scanning
- **MSVC Analysis**: Microsoft compiler-based static analysis (`/analyze` flag)
- **VCPKG Integration**: Package dependency validation and compatibility testing

Sources: Based on CI/CD workflows mentioned in architectural overview

## Fuzzing and Security Testing

DirectXTK implements comprehensive fuzzing infrastructure using Microsoft's OneFuzz framework to identify security vulnerabilities and robustness issues in asset loading and processing code.

### OneFuzz Infrastructure

```mermaid
graph TB
    CONFIG["OneFuzzConfig.json"] --> SETUP["onefuzz-setup.ps1"]
    SETUP --> EXCLUDE["DLL Exclusion Registry"]
    
    FUZZER["fuzzloaders.exe"] --> LIBFUZZER["libFuzzer Engine"]
    LIBFUZZER --> ASAN["AddressSanitizer"]
    
    CONFIG --> PARAMS["Fuzzing Parameters"]
    PARAMS --> RSS["RSS Limit: 4096MB"]
    PARAMS --> ENV["ASAN_OPTIONS"]
    
    FUZZER --> TARGETS["Fuzzing Targets"]
    TARGETS --> TEXLOAD["Texture Loading"]
    TARGETS --> MODELLOAD["Model Loading"]
    TARGETS --> AUDIOLOAD["Audio Loading"]
    
    RESULTS["Fuzzing Results"] --> ADO["Azure DevOps"]
    ADO --> BUGS["Bug Reports"]
    ADO --> COVERAGE["Code Coverage"]
    
    COVERAGE --> PIPELINE["Pipeline 3033"]
    BUGS --> ASSIGN["chuckw@microsoft.com"]
```

### Fuzzing Configuration

The OneFuzz setup is configured through specific parameters and targets:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Memory Limit | 4096MB RSS | Prevent excessive memory usage during fuzzing |
| Target Binary | `fuzzloaders.exe` | Primary fuzzing harness for asset loaders |
| Sanitizer | AddressSanitizer | Memory safety violation detection |
| Project | Direct3D/DirectXTK | Azure DevOps integration |

### Fuzzing Target Areas

The `fuzzloaders.exe` harness specifically targets:

- **Texture Loading**: WIC format parsing, DDS validation, Xbox texture formats
- **Model Loading**: CMO, SDKMESH, and VBO file format parsers  
- **Audio Loading**: WAV file parsing and XWB wave bank processing

Sources: [build/OneFuzzConfig.json:1-49](), [build/onefuzz-setup.ps1:1-93]()

## OneFuzz Setup Infrastructure

The fuzzing infrastructure includes a specialized setup system that prepares the testing environment:

```mermaid
flowchart TD
    SETUP["onefuzz-setup.ps1"] --> LOCATE["Set-Location PSScriptRoot"]
    LOCATE --> SCAN["Scan for DLL files"]
    
    SCAN --> EXCLUDE["Exclude-Library Function"]
    EXCLUDE --> REGISTRY["Registry Modification"]
    REGISTRY --> PATH["HKLM:System\\CurrentControlSet\\Control\\Session Manager"]
    PATH --> KEY["ExcludeFromKnownDLLs"]
    
    DEPS["Job Dependencies"] --> FUZZER["fuzzloaders.exe"]
    DEPS --> DEBUG["fuzzloaders.pdb"]
    DEPS --> RUNTIME["clang_rt.asan_dynamic-x86_64.dll"]
    DEPS --> SYMBOLS["msdia140.dll"]
    DEPS --> SETUPSCRIPT["setup.ps1"]
    
    LOGGING["Write-Log Function"] --> EVENTLOG["Windows Event Log"]
    EVENTLOG --> SOURCE["onefuzz-setup.ps1"]
    EVENTLOG --> APPLOG["Application Log"]
```

### Key Setup Operations

The setup script performs several critical operations:

1. **DLL Exclusion Management**: Modifies the Windows registry to exclude ASan-built DLLs from the known DLLs cache
2. **Event Logging**: Provides comprehensive logging through Windows Event Log for debugging
3. **Dependency Validation**: Ensures all required fuzzing dependencies are present

### Registry Modification Process

The `Exclude-Library` function in the setup script:

- Reads existing `ExcludeFromKnownDLLs` registry values
- Adds new DLL names to the exclusion list without duplicates
- Handles both creation of new registry keys and updates to existing ones
- Normalizes DLL names to lowercase for consistent comparison

Sources: [build/onefuzz-setup.ps1:6-92]()

## Quality Assurance Integration

### Azure DevOps Integration

The OneFuzz system integrates directly with Azure DevOps for issue tracking and code coverage reporting:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Organization | microsoft/OS | Primary bug tracking organization |
| Area Path | OS\\Core\\SiGMa\\GRFX-Graphics | Graphics team ownership |
| Assignee | chuckw@microsoft.com | Primary contact for fuzzing issues |
| Code Coverage | mscodehub/DirectXTK Pipeline 3033 | Coverage tracking and reporting |

### Notification and Monitoring

The fuzzing infrastructure includes automated notification systems:

- **Email Notifications**: `directxtkdev@microsoft.com` receives job status updates
- **Bug Assignment**: Automatic assignment to graphics team members
- **Coverage Reports**: Generated through dedicated Azure DevOps pipeline

Sources: [build/OneFuzzConfig.json:35-46]()

## Memory Safety and Performance Testing

### AddressSanitizer Configuration

The fuzzing environment uses AddressSanitizer with specific configurations:

- **Allocator Options**: `allocator_may_return_null=1` allows graceful handling of allocation failures
- **Memory Limits**: 4096MB RSS limit prevents runaway memory consumption
- **Runtime Dependencies**: Uses `clang_rt.asan_dynamic-x86_64.dll` for instrumentation

### Performance Constraints

| Constraint | Value | Rationale |
|------------|-------|-----------|
| Minimum Available Memory | 50MB | Ensures sufficient system resources |
| RSS Limit | 4096MB | Prevents excessive memory usage |
| Reboot After Setup | Disabled | Optimizes test execution time |

Sources: [build/OneFuzzConfig.json:5-34]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/OneFuzzConfig.json
- build/onefuzz-setup.ps1

</details>



## Purpose and Scope

This document covers the testing and quality assurance infrastructure implemented in DirectXTK, focusing on automated security testing, fuzzing, and continuous integration workflows. The primary emphasis is on the OneFuzz integration for robustness testing and the CI/CD pipeline that ensures code quality across multiple platforms.

For information about the build system that supports these testing workflows, see [Build System](#1.2). For platform-specific testing configurations, see [Platform Support](#1.3).

## OneFuzz Security Testing Integration

DirectXTK integrates with Microsoft's OneFuzz platform to perform automated security and robustness testing through fuzzing. This system specifically targets the asset loading subsystems, which are critical attack surfaces for any graphics library.

### OneFuzz Configuration

The OneFuzz integration is configured through a centralized configuration file that defines the fuzzing targets, environment settings, and reporting mechanisms.

```mermaid
graph TB
    subgraph "OneFuzz Configuration"
        Config[OneFuzzConfig.json]
        Setup[onefuzz-setup.ps1]
    end
    
    subgraph "Fuzzing Target"
        Harness[fuzzloaders.exe]
        Deps["Dependencies:<br/>clang_rt.asan_dynamic-x86_64.dll<br/>msdia140.dll"]
    end
    
    subgraph "Testing Environment"
        ASan["Address Sanitizer<br/>ASAN_OPTIONS"]
        Memory["Memory Limits<br/>rss_limit_mb=4096"]
        Registry["Registry Exclusions<br/>ExcludeFromKnownDLLs"]
    end
    
    subgraph "Integration Points"
        ADO["Azure DevOps<br/>Bug Reporting"]
        Coverage["Code Coverage<br/>Pipeline 3033"]
        Email["Email Notifications<br/>directxtkdev@microsoft.com"]
    end
    
    Config --> Harness
    Setup --> Registry
    Setup --> ASan
    
    Harness --> Memory
    Harness --> ASan
    Harness --> Deps
    
    Config --> ADO
    Config --> Coverage
    Config --> Email
```

**OneFuzz Testing Pipeline**

Sources: [build/OneFuzzConfig.json:1-49](), [build/onefuzz-setup.ps1:1-93]()

### Fuzzing Target Implementation

The primary fuzzing target is `fuzzloaders.exe`, which exercises the asset loading subsystems of DirectXTK. This harness is designed to test the robustness of texture loading, model loading, and audio file parsing.

| Component | Description | Memory Configuration |
|-----------|-------------|---------------------|
| `fuzzloaders.exe` | Primary fuzzing harness | 4096 MB RSS limit |
| Address Sanitizer | Memory error detection | `allocator_may_return_null=1` |
| libfuzzer | Fuzzing engine | Minimum 50 MB available memory |

The fuzzing configuration targets the Direct3D project within Microsoft's internal testing infrastructure, with specific focus on graphics-related components.

Sources: [build/OneFuzzConfig.json:8-26]()

### Environment Setup and Registry Management

The OneFuzz setup process includes sophisticated registry management to ensure proper DLL loading behavior during fuzzing operations.

```mermaid
flowchart TD
    Start[Execute-Setup] --> SetLocation["Set-Location PSScriptRoot"]
    SetLocation --> EnumerateDLLs["Enumerate *.dll files"]
    EnumerateDLLs --> ExcludeLibrary["Exclude-Library function"]
    
    subgraph "Registry Management"
        GetExisting["Get existing ExcludeFromKnownDLLs"]
        Normalize["Normalize to lowercase"]
        FilterDuplicates["Filter duplicates"]
        UpdateRegistry["Update HKLM registry"]
    end
    
    ExcludeLibrary --> GetExisting
    GetExisting --> Normalize
    Normalize --> FilterDuplicates
    FilterDuplicates --> UpdateRegistry
    
    subgraph "Logging System"
        WriteLog["Write-Log function"]
        EventLog["Windows Application Event Log"]
        EventSource["onefuzz-setup.ps1 source"]
    end
    
    Start --> WriteLog
    UpdateRegistry --> WriteLog
    WriteLog --> EventLog
    WriteLog --> EventSource
    
    UpdateRegistry --> Complete["Setup Complete"]
```

**Registry and Logging Infrastructure**

The setup script implements a comprehensive logging system that writes to the Windows Event Log, ensuring traceability of setup operations and potential issues during fuzzing runs.

Sources: [build/onefuzz-setup.ps1:6-17](), [build/onefuzz-setup.ps1:19-41](), [build/onefuzz-setup.ps1:43-90]()

## Issue Tracking and Coverage Integration

### Azure DevOps Integration

OneFuzz integrates directly with Microsoft's internal Azure DevOps instance to automatically create and track security issues discovered during fuzzing.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Organization | `microsoft` | Primary ADO organization |
| Project | `OS` | Operating Systems team project |
| Area Path | `OS\Core\SiGMa\GRFX-Graphics` | Graphics team area |
| Assignee | `chuckw@microsoft.com` | Default issue assignee |
| Iteration | `OS\Future` | Planning iteration |

### Code Coverage Reporting

The fuzzing infrastructure includes automated code coverage collection through a dedicated pipeline that reports coverage metrics back to the development team.

```mermaid
graph LR
    subgraph "Coverage Pipeline"
        MSCodeHub["mscodehub organization"]
        Project["DirectXTK project"]
        Pipeline["Pipeline 3033"]
    end
    
    subgraph "Fuzzing Execution"
        FuzzRun["Fuzzing Run"]
        Coverage["Coverage Collection"]
        Upload["Upload to Pipeline"]
    end
    
    subgraph "Reporting"
        Metrics["Coverage Metrics"]
        Analysis["Gap Analysis"]
        Feedback["Development Feedback"]
    end
    
    FuzzRun --> Coverage
    Coverage --> Upload
    Upload --> Pipeline
    Pipeline --> Metrics
    Metrics --> Analysis
    Analysis --> Feedback
```

**Code Coverage Integration Architecture**

Sources: [build/OneFuzzConfig.json:42-46]()

## Quality Assurance Measures

### Memory Safety Testing

The OneFuzz integration emphasizes memory safety through Address Sanitizer (ASan) integration, which is critical for a native graphics library that handles binary file formats and manages GPU resources.

The configuration includes specific ASan options:
- `allocator_may_return_null=1`: Allows testing of low-memory scenarios
- RSS limit of 4096 MB: Prevents runaway memory consumption during fuzzing

### Asset Loading Security

The fuzzing harness specifically targets asset loading functionality, which represents the primary attack surface for DirectXTK. This includes:

- Texture format parsing (DDS, WIC formats)
- Model file parsing (CMO, SDKMESH, VBO formats)  
- Audio file parsing (WAV, XWB formats)
- Malformed input handling
- Buffer overflow prevention
- Integer overflow detection

### Continuous Integration Quality Gates

The testing infrastructure integrates with the broader CI/CD pipeline mentioned in the architecture diagrams, providing quality gates that prevent regressions in:

- Cross-platform compatibility
- Memory safety
- API contract compliance
- Performance characteristics

Sources: [build/OneFuzzConfig.json:20-25](), [build/onefuzz-setup.ps1:44-45]()