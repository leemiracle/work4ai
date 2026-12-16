<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 12 Build System and Tooling · fetched 2026-11-12 -->

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- scripts/buildEngine.mjs
- scripts/buildPerf.mjs
- scripts/buildSamples.mjs
- scripts/config.mjs
- scripts/rollupPlugins.mjs
- src/layaAir/LayaEnv.ts
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/laya/spine/ModuleDefNative.ts
- src/layaAir/laya/spine/ModuleDefWeb.ts
- src/layaAir/laya/spine/handle/NativeSpineRenderDataHandle.ts
- src/layaAir/laya/spine/handle/WebSpineRenderDataHandle.ts
- src/layaAir/laya/spine/native/NativeSpineFactory.ts
- src/layaAir/laya/spine/web/JSSpineFactory.ts
- src/layaAir/laya/spine/web/base/2d/Spine2DNormalRenderUpdater.ts
- src/layaAir/laya/spine/web/base/2d/SpineGlobalMeshManager.ts
- src/layaAir/laya/spine/web/base/2d/SpineOptimizeRender2D.ts
- src/layaAir/laya/spine/web/base/2d/SpineRendererTypes2D.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineBufferDataView.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineNormalBatch.ts
- src/layaAir/laya/spine/web/base/2d/batch/SpineWholeBuffer.ts
- src/layaAir/laya/spine/web/base/3d/SpineOptimizeRender3D.ts
- src/layaAir/laya/spine/web/base/optimize/SpineNormalRenderUpdater.ts
- src/samples/3d/LayaAir3D_Sprite3D/Spine3DDemo.ts

</details>



## Purpose and Scope

This document covers LayaAir's build system architecture, development tools, and platform integration mechanisms. It details the configuration of engine bundles, the Rollup/Gulp-based build pipeline, automated documentation generation, and the integration of high-performance modules like WebGPU and WebAssembly (WASM).

As a parent page, this section provides a high-level overview. For deeper technical details, please refer to the child pages:
- For bundle definitions in `scripts/config.mjs`, TypeScript compilation, and Rollup configuration, see [Engine Bundles and Rollup Configuration](#12.1).
- For runtime debugging overlays (`Stat`/`StatUI`) and TypeDoc API documentation generation, see [Performance Profiling and Debug Tools](#12.2).
- For physics, animation culling, and headless regression test suites, see [Automated Tests and Regression Suites](#12.3).

Sources: [package.json:1-63](), [scripts/config.mjs:1-169](), [scripts/buildEngine.mjs:1-165]()

## Build System Architecture

LayaAir utilizes a Node.js-based build system primarily driven by `npm` scripts and specialized build scripts located in the `scripts/` directory. The system handles TypeScript compilation, shader asset management, and the bundling of core engine modules.

### Core Build Pipeline

Diagram: Core Build Pipeline Architecture
```mermaid
flowchart TD
    subgraph "Build_Scripts_scripts"
        BuildEngine["buildEngine.mjs"]
        BuildSamples["buildSamples.mjs"]
        BuildApiDoc["buildApiDoc.mjs"]
        ConfigMJS["config.mjs"]
    end
    
    subgraph "Source_Processing"
        TSC["TypeScript_Compiler_tsc"]
        ShaderCopy["Shader_Processing_copy-and-watch"]
        JSLibsCopy["JS_Libs_Copy_copyfiles"]
    end
    
    subgraph "Output_Directories_bin"
        TSCOut["bin/tsc/"]
        JsLibsOut["bin/jsLibs/"]
        BuildLibs["build/libs/"]
    end
    
    subgraph "Documentation_docs"
        TypeDoc["Typedoc_Engine"]
        HTMLDocs["API_HTML_Files"]
    end

    BuildEngine --> ConfigMJS
    ConfigMJS --> TSC
    TSC --> TSCOut
    
    BuildEngine --> ShaderCopy
    ShaderCopy --> TSCOut
    
    BuildEngine --> JSLibsCopy
    JSLibsCopy --> JsLibsOut
    
    BuildEngine --> Rollup["Rollup_Bundler"]
    Rollup --> BuildLibs
    
    BuildSamples --> TSCOut
    BuildApiDoc --> TypeDoc
    TypeDoc --> HTMLDocs
```
Sources: [package.json:6-23](), [scripts/buildEngine.mjs:28-165](), [scripts/config.mjs:14-169]()

The build pipeline is orchestrated through `package.json` scripts, utilizing `ts-morph` for TypeScript manipulation and `rollup` for final bundling [package.json:35-45](). The `buildEngine.mjs` script manages the compilation of the engine core, while `buildSamples.mjs` handles example projects [package.json:8-10]().

### NPM Scripts and Development Workflow

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `start` | `npm-run-all clean copyShaders copyJsLibs --parallel watchShaders watchSamples` | Launches development mode with watchers for shaders and samples [package.json:7](). |
| `build` | `node scripts/buildEngine.mjs` | Executes the main engine compilation and bundling process [package.json:8](). |
| `buildSamples` | `node scripts/buildSamples.mjs` | Compiles the engine sample projects [package.json:10](). |
| `buildApi` | `node scripts/buildApiDoc.mjs` | Generates the API documentation using TypeDoc [package.json:13](). |
| `clean` | `rimraf ./bin/tsc` | Removes temporary TypeScript compilation artifacts [package.json:16](). |
| `copyShaders` | `copyfiles -u 1 ./src/**/*.{glsl,vs,fs} ./bin/tsc/` | Moves GLSL, VS, and FS files into the build output directory [package.json:17](). |

Sources: [package.json:6-23]()

For further configuration details, see [Engine Bundles and Rollup Configuration](#12.1).

## Bundle Configuration System

LayaAir's modularity is managed through `scripts/config.mjs` [scripts/config.mjs:1-13](). This file defines how different engine subsystems (2D, 3D, Physics, UI, Render Drivers) are grouped into distributable JavaScript files.

### Bundle Definition Structure

Each entry in `allBundles` defines a logical part of the engine:
- **name**: The resulting filename (e.g., `core` results in `laya.core.js`) [scripts/config.mjs:9]().
- **input**: Glob patterns for source files relative to `src/layaAir` [scripts/config.mjs:10]().
- **copy**: Static assets or worker scripts to move alongside the bundle [scripts/config.mjs:11]().
- **output**: Specific merge instructions for combining compiled code with external libraries [scripts/config.mjs:12]().

**Major Engine Bundles:**

| Bundle Name | Primary Contents |
| :--- | :--- |
| `core` | `Laya`, `LayaEnv`, `Node`, `Sprite`, Resource Management, 2D Rendering [scripts/config.mjs:14-64](). |
| `d3` | `Laya3D`, `Scene3D`, `Camera`, `Mesh`, `Material`, 3D Animation [scripts/config.mjs:65-105](). |
| `opengl_2D` / `opengl_3D` | OpenGLESDriver and runtime module data for native platforms [scripts/config.mjs:114-130](). |
| `modernAPIs_2D` / `modernAPIs_3D` | LayaXDriver and WebGPU/Vulkan render path components [scripts/config.mjs:132-169](). |
| `no-render` | Headless execution drivers (`NoRenderDriver`) [scripts/config.mjs:107-112](). |

Sources: [scripts/config.mjs:14-169]()

## API Documentation Generation

The `scripts/buildApiDoc.mjs` script manages the generation of the engine's technical documentation [scripts/buildApiDoc.mjs:1-37](). It uses `typedoc` with custom configuration and exclusion rules to maintain clean public API documentation [scripts/buildApiDoc.mjs:41-187]().

**Documentation Features:**
- **Custom Tags**: Supports engine-specific tags like `@blueprintable`, `@perfTag`, and bilingual tags `@en`/`@zh` [scripts/buildApiDoc.mjs:7-10]().
- **Exclusion List**: Automatically filters out internal classes, loaders, and legacy files (e.g., `**/LoadModelV04.ts`, `**/glTFInterface.ts`) to keep the public output focused [scripts/buildApiDoc.mjs:48-184]().
- **Multi-versioning**: Managed via script configuration to support documentation generation across multiple versions [scripts/buildApiDoc.mjs:16-22]().

Sources: [scripts/buildApiDoc.mjs:1-187]()

For detailed documentation workflows, see [Performance Profiling and Debug Tools](#12.2).

## Deployment and Environment

The `LayaEnv` class provides global state flags that the build system and engine use to adapt behavior across different deployment targets [src/layaAir/LayaEnv.ts:4-51]().

| Flag | Purpose |
| :--- | :--- |
| `LayaEnv.version` | Tracks the current engine version (e.g., `"3.4.2"`) [src/layaAir/LayaEnv.ts:10](). |
| `LayaEnv.isConch` | Detects if running in the LayaNative (Conch) environment [src/layaAir/LayaEnv.ts:31](). |
| `LayaEnv.isModernAPIs` | Detects if the engine is using the WebGPU/LayaX-based modern API backend [src/layaAir/LayaEnv.ts:38](). |
| `LayaEnv.isEditor` | Distinguishes between standalone runtime and IDE usage [src/layaAir/LayaEnv.ts:45](). |
| `LayaEnv.isPlaying` | Differentiates between IDE scene editing and game play mode [src/layaAir/LayaEnv.ts:17](). |
| `LayaEnv.isPreview` | Distinguishes between preview mode and final product mode [src/layaAir/LayaEnv.ts:24](). |

Sources: [src/layaAir/LayaEnv.ts:4-51]()

---

## Child Pages

- [Engine Bundles and Rollup Configuration](#12.1)
- [Performance Profiling and Debug Tools](#12.2)
- [Automated Tests and Regression Suites](#12.3)

---

