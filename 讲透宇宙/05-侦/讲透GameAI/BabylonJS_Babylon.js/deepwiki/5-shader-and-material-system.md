<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 5 Shader and Material System · fetched 2026-11-12 -->

# Shader and Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .build/config.json
- packages/dev/core/src/Engines/constants.ts
- packages/dev/core/src/Materials/Background/backgroundMaterial.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/currentScreenBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/depthSourceBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/imageSourceBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/lightBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/sceneDepthBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/smartFilterTextureBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/textureBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Fragment/fragmentOutputBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Fragment/prePassOutputBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Input/prePassTextureBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/PBR/pbrMetallicRoughnessBlock.ts
- packages/dev/core/src/Materials/Node/nodeMaterial.ts
- packages/dev/core/src/Materials/Node/nodeMaterialBlock.ts
- packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts
- packages/dev/core/src/Materials/Node/nodeMaterialDefault.ts
- packages/dev/core/src/Materials/PBR/pbrBaseMaterial.ts
- packages/dev/core/src/Materials/PBR/pbrBaseSimpleMaterial.ts
- packages/dev/core/src/Materials/PBR/pbrMaterial.ts
- packages/dev/core/src/Materials/PBR/pbrMetallicRoughnessMaterial.ts
- packages/dev/core/src/Materials/PBR/pbrSpecularGlossinessMaterial.ts
- packages/dev/core/src/Materials/material.ts
- packages/dev/core/src/Materials/materialHelper.functions.ts
- packages/dev/core/src/Materials/materialPluginBase.ts
- packages/dev/core/src/Materials/materialPluginEvent.ts
- packages/dev/core/src/Materials/materialPluginManager.ts
- packages/dev/core/src/Materials/pushMaterial.ts
- packages/dev/core/src/Materials/standardMaterial.ts
- packages/dev/core/src/Particles/Node/Blocks/particleLocalVariableBlock.ts
- packages/dev/core/src/Rendering/prePassRenderer.ts
- packages/dev/core/src/Shaders/ShadersInclude/lineUboDeclaration.fx
- packages/dev/core/src/Shaders/ShadersInclude/lineVertexDeclaration.fx
- packages/dev/core/src/Shaders/default.fragment.fx
- packages/dev/core/src/Shaders/line.vertex.fx
- packages/dev/core/src/Shaders/pbr.fragment.fx
- packages/dev/core/src/ShadersWGSL/default.fragment.fx
- packages/dev/core/src/ShadersWGSL/pbr.fragment.fx
- packages/dev/core/test/unit/Materials/materialHelper.functions.test.ts
- packages/tools/smartFiltersEditorControl/package.json
- scripts/treeshaking/side-effects-manifest/core/Shaders.json
- scripts/treeshaking/side-effects-manifest/core/ShadersWGSL.json

</details>



## Purpose and Scope

This page provides a high-level overview of how Babylon.js processes, compiles, and binds shaders to materials for GPU rendering. It bridges high-level scene abstractions and low-level graphics commands across multiple graphics backends (WebGL, WebGPU, and native platforms). 

As a parent page, this document outlines the architecture and links to detailed child pages for each sub-topic:
- [Effect and Shader Compilation Pipeline](#5.1) — Detail the shader processing workflow from `.fx` sources through `ShaderProcessor` (GLSL/WGSL) to compiled GPU programs, `Effect`, uniform buffers, and draw wrappers.
- [Standard, PBR, and OpenPBR Materials](#5.2) — Explain `StandardMaterial`, `PBRBaseMaterial`, `OpenPBRMaterial`, `BackgroundMaterial`, the material plugin system, textures, lighting shader includes, and the materials library.
- [Node Material System (Visual Shader Graphs)](#5.3) — Document the `NodeMaterial` graph-based shader authoring system, including blocks, build state, and the Node Editor tool.
- [Node Geometry System](#5.4) — Document the NodeGeometry graph-based procedural mesh generation system, including geometry blocks, the build state, and the Node Geometry Editor tool.
- [Textures and Texture Loading](#5.5) — Document `BaseTexture`/`Texture`, render target and multi-render targets, dynamic/video/HTML element textures, environment textures, and compressed texture decoding (KTX2, Basis).

Sources:  
[packages/dev/core/src/Materials/material.ts:1](),  
[packages/dev/core/src/Materials/effect.ts:1]()

---

## System Overview

The Shader and Material System manages shader code orchestration, permutation compilation via preprocessor defines, material properties, and runtime GPU state binding. 

Key architectural components include:
- `Effect`: Encapsulates paired vertex and fragment shader programs, managing compilation and validation of GPU programs [packages/dev/core/src/Materials/effect.ts:1]().
- `Material`: Abstract base classes managing render state (alpha modes, culling, stencil) and uniform/sampler binding [packages/dev/core/src/Materials/material.ts:1]().
- `UniformBuffer`: Optimizes uniform data updates by managing uniform blocks in GPU memory [packages/dev/core/src/Materials/uniformBuffer.ts:1-1]().
- `ShaderProcessor`: Parses and transforms shader source files into platform-compatible GLSL or WGSL [packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:9-11]().

### Diagram: System Component Mapping

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ShaderSource["Shader Source Files"]
        ShaderGraph["Visual Shader Graphs"]
        MaterialModels["Shading Models"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FX["Effect\n(packages/dev/core/src/Materials/effect.ts)"]
        MAT["Material\n(packages/dev/core/src/Materials/material.ts)"]
        SP["Process()\n(packages/dev/core/src/Engines/Processors/shaderProcessor.ts)"]
        UB["UniformBuffer\n(packages/dev/core/src/Materials/uniformBuffer.ts)"]
    end

    ShaderSource -->|Parsed by| SP
    ShaderGraph -->|Generated by| FX
    MaterialModels -->|Managed by| MAT
    MAT -->|Maintains| FX
    MAT -->|Binds via| UB
```

Sources:  
[packages/dev/core/src/Materials/material.ts:1](),  
[packages/dev/core/src/Materials/effect.ts:1](),  
[packages/dev/core/src/Materials/uniformBuffer.ts:1-1](),  
[packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:9-11]()

---

## 5.1. Effect and Shader Compilation Pipeline

The compilation pipeline transforms modular shader source files into executable GPU programs. Babylon.js uses `.fx` source templates containing GLSL or WGSL code with `#include` directives and preprocessor macros [packages/dev/core/src/Shaders/pbr.fragment.fx:1-75]().

The `ShaderProcessor` resolves includes, evaluates material defines, and adapts syntax for the target graphics backend (WebGL vs. WebGPU). The resulting shader binary is encapsulated within an `Effect` instance, which interfaces with platform-specific pipeline contexts.

For complete details, see [Effect and Shader Compilation Pipeline](#5.1).

Sources:  
[packages/dev/core/src/Shaders/pbr.fragment.fx:1-75](),  
[packages/dev/core/src/Materials/effect.ts:1](),  
[packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:112-150]()

---

## 5.2. Standard, PBR, and OpenPBR Materials

Babylon.js provides a robust hierarchy of built-in materials extending from `Material` and `PushMaterial`. The classic `StandardMaterial` implements Blinn-Phong shading, while `PBRBaseMaterial` and its derivatives provide physically based rendering supporting metallic-roughness and specular-glossiness workflows [packages/dev/core/src/Materials/standardMaterial.ts:5-8](), [packages/dev/core/src/Materials/PBR/pbrBaseMaterial.ts:1-1]().

Additionally, materials support a plugin system (`MaterialPluginManager` and `MaterialPluginBase`) enabling modular feature injection (such as clearcoat, sheen, and iridescence) without altering core shader code.

For complete details, see [Standard, PBR, and OpenPBR Materials](#5.2).

Sources:  
[packages/dev/core/src/Materials/standardMaterial.ts:5-8](),  
[packages/dev/core/src/Materials/PBR/pbrBaseMaterial.ts:1-1](),  
[packages/dev/core/src/Materials/materialPluginBase.ts:1-1](),  
[packages/dev/core/src/Materials/materialPluginManager.ts:1-1]()

---

## 5.3. Node Material System (Visual Shader Graphs)

The `NodeMaterial` system enables visual shader authoring through connected graph blocks (`NodeMaterialBlock`) [packages/dev/core/src/Materials/Node/nodeMaterial.ts:5-9](). 

Artists and developers can compose shaders visually using blocks for textures (`TextureBlock`), PBR lighting (`PbrMetallicRoughnessBlock`), and fragment outputs (`FragmentOutputBlock`). The graph compiles down to executable GLSL or WGSL code via `NodeMaterialBuildState` [packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:17-150]().

For complete details, see [Node Material System (Visual Shader Graphs)](#5.3).

Sources:  
[packages/dev/core/src/Materials/Node/nodeMaterial.ts:5-9](),  
[packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:17-150](),  
[packages/dev/core/src/Materials/Node/Blocks/Dual/textureBlock.ts:5-8](),  
[packages/dev/core/src/Materials/Node/Blocks/PBR/pbrMetallicRoughnessBlock.ts:5-8](),  
[packages/dev/core/src/Materials/Node/Blocks/Fragment/fragmentOutputBlock.ts:5-8]()

---

## 5.4. Node Geometry System

Extending the node-based paradigm beyond shaders, the Node Geometry system facilitates procedural mesh generation. Using geometry blocks and build states analogous to `NodeMaterial`, developers can construct complex 3D meshes programmatically or via the Node Geometry Editor tool.

For complete details, see [Node Geometry System](#5.4).

Sources:  
[packages/dev/core/src/Materials/Node/nodeMaterial.ts:5-9]()

---

## 5.5. Textures and Texture Loading

Textures manage image, video, and render target data supplied to materials and shaders. The system handles base texture abstractions (`BaseTexture`), multi-render targets for advanced rendering pipelines, environment textures for image-based lighting, and compressed texture decoders (such as KTX2 and Basis).

For complete details, see [Textures and Texture Loading](#5.5).

Sources:  
[packages/dev/core/src/Materials/material.ts:1]()

---

