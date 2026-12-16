<!-- source: DeepWiki mcp.deepwiki.com · repo OGRECave/ogre · page 4 Material System · fetched 2026-11-12 -->

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/high-level-programs.md
- Docs/src/manual.md
- Docs/src/material-scripts.md
- Docs/src/scripts.md
- OgreMain/include/OgreGpuProgramUsage.h
- OgreMain/include/OgreMaterial.h
- OgreMain/include/OgreMaterialSerializer.h
- OgreMain/include/OgrePass.h
- OgreMain/include/OgreScriptCompiler.h
- OgreMain/include/OgreScriptTranslator.h
- OgreMain/include/OgreTechnique.h
- OgreMain/include/OgreTextureUnitState.h
- OgreMain/src/OgreBuiltinScriptTranslators.h
- OgreMain/src/OgreGpuProgramUsage.cpp
- OgreMain/src/OgreMaterial.cpp
- OgreMain/src/OgreMaterialSerializer.cpp
- OgreMain/src/OgrePass.cpp
- OgreMain/src/OgreScriptCompiler.cpp
- OgreMain/src/OgreScriptTranslator.cpp
- OgreMain/src/OgreTechnique.cpp
- OgreMain/src/OgreTextureUnitState.cpp

</details>



The Material System in OGRE is a core component responsible for defining how 3D objects appear when rendered. It provides a comprehensive framework for specifying the visual properties of surfaces, including colors, textures, blending modes, and shader programs.

## Purpose and Overview

The material system serves several key functions:
- Defines the visual appearance of rendered objects.
- Provides a hierarchical structure for organizing visual properties.
- Supports both fixed-function and programmable (shader-based) rendering pipelines.
- Enables material definitions through script files for easy modification without recompilation.
- Manages multiple implementation techniques for different hardware capabilities and LOD scenarios.

## Material System Architecture

The material system is organized in a hierarchical structure, with each level providing different aspects of control over rendering.

### Material Entity Relationship
The following diagram bridges the natural language concepts of materials to the specific C++ classes used in the OGRE codebase.

```mermaid
classDiagram
    class Material["Ogre::Material"] {
        +String mName
        +getTechnique(unsigned short index)
        +getBestTechnique()
        +load()
    }
    class Technique["Ogre::Technique"] {
        +unsigned short mLodIndex
        +unsigned short mSchemeIndex
        +isSupported()
        +_compile()
    }
    class Pass["Ogre::Pass"] {
        +ColourValue mAmbient
        +ColourValue mDiffuse
        +setAlphaRejectFunction(CompareFunction func)
        +createTextureUnitState()
    }
    class TextureUnitState["Ogre::TextureUnitState"] {
        +setTextureName(String name)
        +setSampler(SamplerPtr sampler)
    }
    class Sampler["Ogre::Sampler"] {
        +setFiltering(TextureFilterOptions filterType)
        +setAddressingMode(TextureAddressingMode tam)
    }
    class GpuProgramUsage["Ogre::GpuProgramUsage"] {
        +GpuProgramPtr mProgram
        +GpuProgramParametersSharedPtr mParameters
    }

    Material "1" *-- "1..*" Technique : "mTechniques"
    Technique "1" *-- "1..*" Pass : "mPasses"
    Pass "1" *-- "0..*" TextureUnitState : "mTextureUnitStates"
    Pass "1" o-- "0..6" GpuProgramUsage : "mProgramUsage"
    TextureUnitState "1" -- "1" Sampler : "mSampler"
```
Sources: [OgreMain/include/OgreMaterial.h:104-110](), [OgreMain/include/OgreTechnique.h:34-45](), [OgreMain/include/OgrePass.h:105-133](), [OgreMain/include/OgreTextureUnitState.h:49-54](), [OgreMain/include/OgreGpuProgramUsage.h:40-45]()

### Material Compilation Pipeline
When a material is requested, it undergoes a compilation process to determine which techniques are supported by the current `RenderSystemCapabilities`.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MM as "Ogre::MaterialManager"
    participant SC as "Ogre::ScriptCompiler"
    participant M as "Ogre::Material"
    participant T as "Ogre::Technique"
    
    App->>MM: "parseScript(stream, group)"
    MM->>SC: "compile(str, name, group)"
    SC-->>MM: "Material objects (AST Translation)"
    App->>M: "load()"
    M->>T: "_compile()"
    T->>T: "checkHardwareSupport()"
    T-->>M: "mIsSupported = true/false"
    M-->>App: "Material ready"
```
Sources: [OgreMain/src/OgreScriptCompiler.cpp:222-250](), [OgreMain/src/OgreMaterial.cpp:130-160](), [OgreMain/src/OgreTechnique.cpp:70-85]()

## Key Components

### Material
The top-level container (`Ogre::Material`) that represents a complete material definition. A material may contain multiple techniques to support different hardware capabilities or LOD (Level of Detail) requirements. It inherits from `Resource` and is managed by `MaterialManager`.

Sources: [OgreMain/include/OgreMaterial.h:104-120](), [OgreMain/src/OgreMaterial.cpp:50-80]()

### Technique
A specific implementation of a material (`Ogre::Technique`). Each technique represents one way to achieve the visual effect. OGRE selects the best technique based on the current scheme (e.g., "Default", "ShadowCaster") and LOD index.

Sources: [OgreMain/src/OgreTechnique.cpp:34-55](), [OgreMain/include/OgreTechnique.h:100-120]()

### Pass
A single rendering iteration (`Ogre::Pass`). Complex visual effects often require multiple passes. Each pass defines its own set of rendering states (blending, depth check), textures, and GPU programs.

Sources: [OgreMain/src/OgrePass.cpp:121-177](), [OgreMain/include/OgrePass.h:105-170]()

### TextureUnitState
Defines a single texture and how it's applied within a pass (`Ogre::TextureUnitState`). It manages the texture name, coordinate sets, and references an `Ogre::Sampler` for filtering and addressing modes.

Sources: [OgreMain/src/OgreTextureUnitState.cpp:120-152](), [OgreMain/include/OgreTextureUnitState.h:120-150]()

## Material Scripts
Material scripts provide a text-based format for defining materials. Scripts are processed by the `ScriptCompiler` using a pipeline of Lexer -> Parser -> AST -> Translator.

- **Material Scripts**: For details on the script format and the `MaterialSerializer` for round-trip serialization, see [Material Scripts](#4.1).
- **Script Translators**: The `MaterialTranslator` and `TechniqueTranslator` convert Abstract Syntax Tree (AST) nodes into C++ objects.

Sources: [OgreMain/src/OgreScriptCompiler.cpp:1-100](), [OgreMain/src/OgreScriptTranslator.cpp:48-130](), [OgreMain/src/OgreMaterialSerializer.cpp:42-100]()

## GPU Program Integration
For advanced effects, materials can use custom shader programs. OGRE manages these through the `GpuProgram` hierarchy, supporting languages like HLSL and GLSL.

- **Shader Programs**: Covers `HighLevelGpuProgram` compilation, microcode caching, and parameter mapping. For details, see [Shader Programs](#4.2).

Sources: [Docs/src/high-level-programs.md:1-40](), [OgreMain/include/OgreGpuProgram.h:50-100]()

## Runtime Shader System (RTSS)
The RTSS component (`Ogre::RTShaderSystem`) enables dynamic shader generation. It allows developers to use fixed-function-like properties (e.g., `lighting_stage per_pixel`) that are automatically translated into shaders at runtime.

- **Runtime Shader System**: Covers `SubRenderState` building blocks and advanced effects like hardware skinning and PSSM shadows. For details, see [Runtime Shader System](#4.3).

Sources: [Docs/src/rtss.md:1-50](), [OgreMain/src/OgreScriptTranslator.cpp:40-45]()

## Fixed-Function Properties
OGRE supports standard fixed-function attributes for compatibility and simplicity.

| Property | Code Entity | Description |
|----------|-------------|-------------|
| `ambient` | `Pass::setAmbient` | Ambient color reflectance [OgreMain/src/OgrePass.cpp:322-330]() |
| `diffuse` | `Pass::setDiffuse` | Diffuse color reflectance [OgreMain/src/OgrePass.cpp:332-340]() |
| `specular` | `Pass::setSpecular` | Specular highlight color and shininess [OgreMain/src/OgrePass.cpp:342-350]() |
| `scene_blend` | `Pass::setSceneBlending` | Alpha blending and additive modes [OgreMain/src/OgrePass.cpp:540-560]() |
| `depth_check` | `Pass::setDepthCheckEnabled` | Toggle depth buffer testing [OgreMain/src/OgrePass.cpp:450-455]() |

Sources: [OgreMain/src/OgrePass.cpp:322-560](), [OgreMain/include/OgrePass.h:140-160]()

---

