<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 5 Content Pipeline · fetched 2026-11-12 -->

# Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework.Content.Pipeline/ContentImporter.cs
- MonoGame.Framework.Content.Pipeline/ContentImporterAttribute.cs
- MonoGame.Framework.Content.Pipeline/ContentImporterContext.cs
- MonoGame.Framework.Content.Pipeline/ContentProcessor.cs
- MonoGame.Framework.Content.Pipeline/ContentProcessorAttribute.cs
- MonoGame.Framework.Content.Pipeline/EffectImporter.cs
- MonoGame.Framework.Content.Pipeline/Graphics/EffectContent.cs
- MonoGame.Framework.Content.Pipeline/IContentImporter.cs
- MonoGame.Framework.Content.Pipeline/InvalidContentException.cs
- MonoGame.Framework.Content.Pipeline/MonoGame.Content.Builder.targets
- MonoGame.Framework.Content.Pipeline/Serialization/Compiler/CompiledEffectContentWriter.cs
- MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs
- MonoGame.Framework.Content.Pipeline/TargetPlatform.cs
- MonoGame.Framework/Content/ContentManager.cs
- MonoGame.Framework/Utilities/GraphicsBackend.cs
- MonoGame.Framework/Utilities/MonoGamePlatform.cs
- MonoGame.Framework/Utilities/PlatformInfo.cs
- Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj
- Tools/MonoGame.Tools.Tests/TestCompiler.cs

</details>



The Content Pipeline is MonoGame's system for processing game assets (images, sounds, models, effects, etc.) during development and efficiently loading them at runtime [MonoGame.Framework/Content/ContentManager.cs:17-22](). It consists of a build-time pipeline that converts raw assets into optimized binary XNB files, and a runtime framework that loads and manages these assets [MonoGame.Framework/Content/ContentManager.cs:17-22](), [MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs:15-19]().

```mermaid
flowchart LR
    subgraph "Build Time (MonoGame.Framework.Content.Pipeline)"
        AssetFiles["Raw Asset Files<br>(.png, .wav, .fbx, .fx)"] --> MGCB["MGCB.exe / PipelineManager<br>(PipelineManager.cs)"]
        MGCB --> Importers["ContentImporter<T><br>(ContentImporter.cs)"]
        Importers --> Processors["ContentProcessor<TInput,TOutput><br>(ContentProcessor.cs)"]
        Processors --> Compiler["ContentCompiler / ContentWriter<br>(ContentWriter.cs)"]
        Compiler --> XNB["Compiled Asset<br>(.xnb file)"]
    end
    
    subgraph "Runtime (Microsoft.Xna.Framework.Content)"
        XNB --> CM["ContentManager<br>(ContentManager.cs)"]
        CM --> Reader["ContentReader<br>(ContentReader.cs)"]
        Reader --> Resolver["ContentTypeReaderManager<br>(ContentTypeReaderManager.cs)"]
        Resolver --> Objects["Managed Game Objects<br>(Texture2D, Model, SpriteFont)"]
    end
```

Sources: [MonoGame.Framework/Content/ContentManager.cs:17-22](), [MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs:15-19](), [MonoGame.Framework.Content.Pipeline/ContentProcessor.cs:10-27](), [MonoGame.Framework.Content.Pipeline/ContentImporter.cs:13-35]()

---

## Architecture and Sub-Topics Overview

The content pipeline system spans multiple specialized modules, tools, and runtime systems. Below is an overview of the core sub-topics, each detailed in its respective child page:

```mermaid
flowchart TD
    CP["Content Pipeline Overview"] --> Sub1["5.1 Content Manager<br>ContentManager.cs"]
    CP --> Sub2["5.2 MGCB & MSBuild<br>MonoGame.Content.Builder.targets"]
    CP --> Sub3["5.3 Importers & Processors<br>ContentImporter.cs / ContentProcessor.cs"]
    CP --> Sub4["5.4 Serialization & Intermediate<br>ContentWriter.cs / IntermediateSerializer.cs"]
    CP --> Sub5["5.5 Effect Compiler (mgfxc)<br>MonoGame.Effect.Compiler.csproj"]

    Sub1 --> Sub1_1["5.1.1 Content Readers & XNB Deserialization"]
    Sub2 --> Sub2_1["5.2.1 MGCB Editor GUI (Eto.Forms)"]
    Sub3 --> Sub3_1["5.3.1 Texture & Font Processing"]
    Sub3 --> Sub3_2["5.3.2 Model & Mesh Processing"]
    Sub3 --> Sub3_3["5.3.3 Audio & Video Content Processing"]
```

Sources: [MonoGame.Framework/Content/ContentManager.cs:17-22](), [MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs:15-19](), [MonoGame.Framework.Content.Pipeline/MonoGame.Content.Builder.targets:1-103](), [Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj:1-18]()

---

## 5.1 Content Manager

At runtime, the `ContentManager` class is responsible for loading `.xnb` files, caching loaded assets to prevent duplicate allocations, and managing asset lifespans [MonoGame.Framework/Content/ContentManager.cs:17-22](). Disposing the `ContentManager` automatically disposes all managed assets that implement `IDisposable` [MonoGame.Framework/Content/ContentManager.cs:17-22]().

For detailed mechanics on runtime loading, caching dictionaries, weak references, and asset disposal, see the [Content Manager](#5.1) page. For specifics on binary deserialization and type readers, see [Content Readers and XNB Deserialization](#5.1.1).

Sources: [MonoGame.Framework/Content/ContentManager.cs:17-36]()

---

## 5.2 MonoGame Content Builder (MGCB)

The MonoGame Content Builder (`MGCB`) orchestrates the asset compilation workflow [Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj:1-18](). It reads `.mgcb` project configurations, tracks file dependency timestamps for incremental builds, and integrates directly into MSBuild via `MonoGame.Content.Builder.targets` [MonoGame.Framework.Content.Pipeline/MonoGame.Content.Builder.targets:1-103]().

For details on the command-line interface, MSBuild integration tasks, build caching, and the Eto.Forms-based [MGCB Editor](#5.2.1), see the [MonoGame Content Builder (MGCB)](#5.2) page.

Sources: [MonoGame.Framework.Content.Pipeline/MonoGame.Content.Builder.targets:1-103](), [Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj:1-18]()

---

## 5.3 Importers and Processors

The pipeline relies on extensible components derived from `ContentImporter<T>` [MonoGame.Framework.Content.Pipeline/ContentImporter.cs:13-35]() and `ContentProcessor<TInput, TOutput>` [MonoGame.Framework.Content.Pipeline/ContentProcessor.cs:10-27](). Importers parse raw files (PNG, WAV, FBX, FX) into intermediate objects, while processors transform those objects into optimized runtime representations (textures, models, sound effects, compiled shaders).

For surveys of concrete texture, font, model, audio, and video processors, see [Importers and Processors](#5.3), including [Texture and Font Processing](#5.3.1), [Model and Mesh Processing](#5.3.2), and [Audio and Video Content Processing](#5.3.3).

Sources: [MonoGame.Framework.Content.Pipeline/ContentImporter.cs:13-35](), [MonoGame.Framework.Content.Pipeline/ContentProcessor.cs:10-27]()

---

## 5.4 Serialization: Compiler and Intermediate

The serialization layer converts processed pipeline objects into binary XNB streams using `ContentCompiler` and `ContentWriter` [MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs:15-19](). Additionally, the pipeline utilizes XML-based serializers like `IntermediateSerializer` for `.mgcb` files and intermediate definitions.

For detailed coverage of type writers, compression flags (LZ4), and XML reflection serialization, see the [Serialization: Compiler and Intermediate](#5.4) page.

Sources: [MonoGame.Framework.Content.Pipeline/Serialization/Compiler/ContentWriter.cs:15-21]()

---

## 5.5 Effect Compiler (mgfxc)

Shader compilation is handled by the `mgfxc` tool (`Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj`) and `EffectProcessor`. It parses High-Level Shading Language (HLSL) files using `TPGParser`, targets specific graphics profiles (Reach, HiDef), and generates shader bytecode for DirectX, OpenGL, and Vulkan backends.

For deep dives into HLSL parsing, cross-platform shader profiles, and Wine configurations for non-Windows compilation environments, see the [Effect Compiler (mgfxc)](#5.5) page.

Sources: [Tools/MonoGame.Effect.Compiler/MonoGame.Effect.Compiler.csproj:1-18]()

---

