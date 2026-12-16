<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework.Content.Pipeline/MonoGame.Content.Builder.targets
- MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs
- MonoGame.Framework.Content.Pipeline/TargetPlatform.cs
- MonoGame.Framework.Native.sln
- MonoGame.Framework/Audio/Xact/AudioCategory.cs
- MonoGame.Framework/Audio/Xact/AudioEngine.cs
- MonoGame.Framework/Audio/Xact/ClipEvent.cs
- MonoGame.Framework/Audio/Xact/Cue.cs
- MonoGame.Framework/Audio/Xact/PlayWaveEvent.cs
- MonoGame.Framework/Audio/Xact/RpcParameter.cs
- MonoGame.Framework/Audio/Xact/SoundBank.cs
- MonoGame.Framework/Audio/Xact/VolumeEvent.cs
- MonoGame.Framework/Audio/Xact/WaveBank.cs
- MonoGame.Framework/Audio/Xact/XactClip.cs
- MonoGame.Framework/Audio/Xact/XactHelpers.cs
- MonoGame.Framework/Audio/Xact/XactSound.cs
- MonoGame.Framework/Content/ContentManager.cs
- MonoGame.Framework/Game.cs
- MonoGame.Framework/GamePlatform.cs
- MonoGame.Framework/GameWindow.cs
- MonoGame.Framework/Graphics/Effect/AlphaTestEffect.cs
- MonoGame.Framework/Graphics/Effect/BasicEffect.cs
- MonoGame.Framework/Graphics/Effect/DualTextureEffect.cs
- MonoGame.Framework/Graphics/Effect/Effect.cs
- MonoGame.Framework/Graphics/Effect/EffectParameter.cs
- MonoGame.Framework/Graphics/Effect/EffectPass.cs
- MonoGame.Framework/Graphics/Effect/EnvironmentMapEffect.cs
- MonoGame.Framework/Graphics/Effect/IEffectBones.cs
- MonoGame.Framework/Graphics/Effect/SkinnedEffect.cs
- MonoGame.Framework/Graphics/Effect/SpriteEffect.cs
- MonoGame.Framework/Graphics/GraphicsDevice.cs
- MonoGame.Framework/Graphics/PresentationParameters.cs
- MonoGame.Framework/Graphics/Shader/ConstantBuffer.cs
- MonoGame.Framework/Graphics/Shader/ConstantBufferCollection.cs
- MonoGame.Framework/Graphics/Shader/Shader.cs
- MonoGame.Framework/GraphicsDeviceManager.cs
- MonoGame.Framework/MonoGame.Framework.Android.csproj
- MonoGame.Framework/MonoGame.Framework.iOS.csproj
- MonoGame.Framework/Platform/Native/Graphics.Interop.cs
- MonoGame.Framework/Platform/Native/GraphicsDevice.Native.cs
- MonoGame.Framework/Utilities/GraphicsBackend.cs
- MonoGame.Framework/Utilities/MonoGamePlatform.cs
- MonoGame.Framework/Utilities/PlatformInfo.cs
- Tests/Framework/Graphics/GraphicsDeviceTest.cs
- Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj
- Tools/MonoGame.Tools.Tests/TestCompiler.cs
- native/monogame/directx12/MGG_DX12.cpp
- native/monogame/include/api_MGG.h
- native/monogame/include/api_structs.h
- native/monogame/opengl/MGG_OpenGL.cpp
- native/monogame/vulkan/MGG_Vulkan.cpp

</details>



## Purpose and Scope
This page defines codebase-specific terms, domain concepts, file formats, architecture abbreviations, and API terminology used across the MonoGame framework repository. It provides technical definitions and direct code entity pointers to assist developers navigating the source tree.

---

## 1. Content and Asset Formats

### XNB
MonoGame's runtime binary asset container format inherited from Microsoft XNA. `.xnb` files bundle serialized type readers, assets (such as textures, fonts, and audio), and header metadata parsed by `ContentManager` [MonoGame.Framework/Content/ContentManager.cs:17-20]().

### MGCB (MonoGame Content Builder)
The build tool and ecosystem responsible for converting raw source assets (PNG, FBX, WAV, FX) into platform-optimized binary formats (`.xnb` or `.mgfxo`) using MSBuild integration and intermediate caching [MonoGame.Framework.Content.Pipeline/MonoGame.Content.Builder.targets:1-1]().

### MGFX (MonoGame Effect Format)
MonoGame's custom shader source and binary container format. It extends standard HLSL FX syntax with annotations, techniques, and passes, parsed at runtime by the `Effect` class [MonoGame.Framework/Graphics/Effect/Effect.cs:17-45]().

### mgfxc
The standalone Effect Compiler tool (`MonoGame.Effect.Compiler`) that compiles MGFX/HLSL source code into platform-specific compiled shader bytecode (`.mgfxo`) for backends like DirectX, OpenGL, Vulkan, and Metal [Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj:1-1]().

### mgpipeline / mgruntime
Refers to the separation between design-time content processing components (`MonoGame.Framework.Content.Pipeline`) and runtime deserialization/loading systems (`MonoGame.Framework`).

```mermaid
graph TD
    A["Raw Assets (.png, .fbx, .fx)"] -->|MGCB| B["mgpipeline Processors"]
    B -->|mgfxc Compiles FX| C[".mgfxo Bytecode"]
    B -->|ContentCompiler| D["XNB Binary Container"]
    D -->|mgruntime ContentManager| E["GraphicsDevice GPU Resources"]

    classDef default stroke:#000,fill:none;
```
*Sources: `MonoGame.Framework/Content/ContentManager.cs:17-20`, `MonoGame.Framework/Graphics/Effect/Effect.cs:17-45`, `Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj:1-1`*

---

## 2. Native Layer and Audio Subsystems

### MGG / MGP / MGA / MGM
The C-language native abstraction layer interfacing MonoGame's managed C# runtime with native graphics, platform windowing, and audio subsystems:
- **MGG**: Native Graphics API [native/monogame/include/api_MGG.h:1-1]()
- **MGP**: Native Platform API
- **MGA**: Native Audio API
- **MGM**: Native Media API

### XACT (Cross-Platform Audio Creation Tool)
A subsystem emulating Microsoft's legacy XACT audio engine. It parses binary project files (`.xgs`), sound banks (`.xsb`), and wave banks (`.xwb`) to manage categorized audio playback, cues, and sound clips at runtime [MonoGame.Framework/Audio/Xact/AudioEngine.cs:1-1]().

```mermaid
graph TD
    subgraph "Managed C# Space"
        A["AudioEngine"] --> B["SoundBank"]
        A --> C["WaveBank"]
        B --> D["Cue.Play()"]
    end
    subgraph "Native Layer"
        D --> E["MGA Audio Backend"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `native/monogame/include/api_MGG.h:1-1`, `MonoGame.Framework/Audio/Xact/AudioEngine.cs:1-1`*

---

## 3. Graphics Concepts and Pipeline Features

### DXT / PVRTC / ETC / ASTC
Compressed GPU texture formats supported across various hardware targets:
- **DXT** (S3TC): Desktop and DirectX standards.
- **PVRTC**: PowerVR mobile GPUs (iOS).
- **ETC**: OpenGL ES mobile standards (Android).
- **ASTC**: Modern adaptive scalable texture compression for mobile and Switch.

### SpriteSortMode
An enumeration determining how `SpriteBatch` orders and flushes accumulated sprite draw calls during `SpriteBatch.End()` (e.g., `Deferred`, `Immediate`, `BackToFront`, `FrontToBack`, `Texture`).

### GraphicsProfile (Reach / HiDef)
Hardware feature profiles defined in `GraphicsDeviceManager`:
- **Reach**: Baseline compatibility profile targeting older or limited hardware (e.g., smaller texture sizes, 16-bit depth buffers).
- **HiDef**: Advanced profile supporting higher shader models, larger render targets, and broader texture dimensions [MonoGame.Framework/GraphicsDeviceManager.cs:31-86]().

### Half-Pixel Offset
A rendering adjustment required when porting legacy DirectX 9 applications. DirectX 9 maps texels to pixels with a half-pixel shift compared to standard rasterization rules; MonoGame handles this via `GraphicsDevice.UseHalfPixelOffset` [MonoGame.Framework/Graphics/GraphicsDevice.cs:20-36]().

### Texel
A texture element (pixel equivalent in texture space) sampled by shaders via texture coordinates.

### Mipmap
A pre-calculated, optimized sequence of reduced-resolution texture representations used to improve rendering speed and reduce aliasing at a distance.

### VertexDeclaration
Describes the layout and byte offsets of vertex data components (position, normal, color, texture coordinates) sent to the GPU input assembler.

### BufferUsage
An enum hint (`BufferUsage.None` or `BufferUsage.WriteOnly`) indicating whether vertex or index buffer data is static or dynamically updated frequently by the CPU.

### PresentationParameters
A structure containing parameters used to initialize and reset the back buffer and swap chain settings (such as multisampling, dimensions, surface formats, and depth stencil formats) on the `GraphicsDevice`.

```mermaid
graph TD
    A["GraphicsDeviceManager"] -->|Configures| B["PresentationParameters"]
    B -->|Passed to| C["GraphicsDevice"]
    C -->|Uses| D["GraphicsProfile.Reach / HiDef"]
    C -->|Checks| E["GraphicsDevice.UseHalfPixelOffset"]

    classDef default stroke:#000,fill:none;
```
*Sources: `MonoGame.Framework/Graphics/GraphicsDevice.cs:20-36`, `MonoGame.Framework/GraphicsDeviceManager.cs:31-86`*

---

## 4. Input and Touch State

### TouchLocationState
An enumeration (`Pressed`, `Released`, `Moved`) tracking the lifecycle state of individual touch contact points on touch-enabled hardware.

### GestureType
An enumeration identifying high-level touch gestures recognized by the touch panel manager (such as `Tap`, `DoubleTap`, `Hold`, `FreeDrag`, `Pinch`).

---

## 5. Build Infrastructure

### Cake Frosting
A .NET build automation system used by MonoGame to define build, test, packaging, and CI/CD deployment tasks using C# classes instead of shell scripts.