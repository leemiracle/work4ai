# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/get-native-external-version.js
- .github/workflows/native-bindings.yml
- .github/workflows/native-clang-format.yml
- .github/workflows/native-compile-linux.yml
- .github/workflows/native-compile-platforms.yml
- .github/workflows/native-linter-android.yml
- .github/workflows/native-simulator.yml
- .github/workflows/native-sync-template-version.yml
- .github/workflows/native-unit-test.yml
- .github/workflows/web-check_version.yml
- .github/workflows/web-npm_test.yml
- .github/workflows/web-quality.yml
- .gitignore
- README.md
- README.zh-CN.md
- babel.config.js
- cc.config.json
- cc.config.schema.json
- cocos/3d/misc/mesh-codec.ts
- cocos/core/global-exports.ts
- cocos/core/index.ts
- cocos/core/math/deprecated.ts
- cocos/core/utils/coordinates-converts-utils.ts
- cocos/core/utils/index.ts
- cocos/deprecated.ts
- cocos/physics-2d/box2d/instantiate.ts
- cocos/physics-2d/box2d/shapes/box-shape-2d.ts
- cocos/physics-2d/box2d/shapes/circle-shape-2d.ts
- cocos/physics-2d/box2d/shapes/polygon-shape-2d.ts
- cocos/physics-2d/builtin/instantiate.ts
- cocos/physics-2d/framework/index.ts
- cocos/physics/cocos/builtin-interface.ts
- cocos/physics/cocos/builtin-rigid-body.ts
- cocos/physics/cocos/shapes/builtin-shape.ts
- cocos/physics/framework/physics-config.ts
- cocos/xr/event/xr-event-handle.ts
- cocos/xr/index.ts
- docs/TS_CODING_STYLE.md
- editor/engine-features/generate-schema.js
- editor/engine-features/render-config.json
- editor/engine-features/schema.json
- editor/engine-features/types.ts
- editor/i18n/en/localization.js
- editor/i18n/zh/localization.js
- exports/animation.ts
- exports/base.ts
- exports/gfx-webgl.ts
- exports/gfx-webgl2.ts
- exports/physics-ammo.ts
- exports/physics-builtin.ts
- exports/physics-cannon.ts
- exports/physics-framework.ts
- exports/tween.ts
- jest.config.js
- native/.gitignore
- native/README.md
- native/cocos/cocos-version.h
- native/cocos/platform/openharmony/napi/NapiPromiseBridge.cpp
- native/gulpfile.js
- native/package-lock.json
- native/package.json
- native/utils/clear-platform.js
- native/utils/git.js
- native/utils/update-external.js
- package-lock.json
- package.json
- templates/harmonyos-next/entry/src/main/ets/workers/cocos_worker.ets
- tests/init.ts
- tests/physics/physics.test.ts
- tests/physics2d/physics2d.test.ts
- tests/physics2d/utilis.ts
- tests/utils/pal-wasm-testing.ts
- tsconfig.json
- typedoc-index.ts

</details>



This page describes the purpose, structure, and architecture of the `cocos-engine` repository — the runtime framework powering the Cocos Creator editor. It covers what the engine is, how it is organized, which platforms it targets, and how to set up a development environment.

For subsystem details, see the following pages: engine initialization and the game loop are covered in [Engine Core](#2); rendering architecture is covered in [Rendering System](#3); the 2D UI stack is in [UI System](#4); animation is covered in [Animation System](#5); native build tooling and JavaScript bindings are covered in [Native Development](#6); and editor integration is covered in [Editor Integration](#7).

---

## What This Repository Is

The `cocos-engine` repository is the runtime library for Cocos Creator — a cross-platform 2D/3D game engine. It is **not** a standalone tool; it is integrated into the Cocos Creator editor and is loaded at both edit-time and runtime.

| Property | Value |
|---|---|
| Current version | `3.8.9` (defined in [package.json:3]() and [native/cocos/cocos-version.h:29]()) |
| License | MIT |
| Primary languages | TypeScript (game logic, editor integration) and C++ (low-level runtime) |
| Node.js requirement | `>=18.0.0` |
| npm package name | `cocos-creator` |

The version string is kept in sync across three locations:
- `package.json` — npm version field [package.json:3]()
- `cocos/core/global-exports.ts` — `engineVersion` constant exposed as `CocosEngine` and `cc.ENGINE_VERSION` [cocos/core/global-exports.ts:58-70]()
- `native/cocos/cocos-version.h` — `COCOS_VERSION_STRING` for native C++ builds [native/cocos/cocos-version.h:29]()

Sources: [package.json:1-86](), [cocos/core/global-exports.ts:58-70](), [native/cocos/cocos-version.h:29]()

---

## Hybrid C++ / TypeScript Architecture

The engine splits responsibility along a clear boundary:

- **TypeScript layer** — user-facing API, scene graph, components, animation, UI, asset management, and editor integration. This is the bulk of the `cocos/` directory.
- **C++ layer** — low-level rendering, platform abstraction, physics backends, audio, and the JavaScript runtime itself. Located in `native/`.
- **JavaScript Binding (JSB) layer** — bridges the two on native platforms (Android, iOS, Windows, etc.) using V8 or the platform's JS engine. TypeScript classes marked `.jsb.ts` shadow their TypeScript counterparts on native builds.

**High-level architecture diagram**

```mermaid
graph TD
  subgraph "TypeScript Layer (cocos/)"
    TS_API["User API (cc namespace)"]
    SceneGraph["Scene Graph\n(cocos/scene-graph/)"]
    Rendering2D["2D Rendering\n(cocos/2d/)"]
    Rendering3D["3D Rendering\n(cocos/3d/)"]
    Animation["Animation\n(cocos/animation/)"]
    Physics["Physics\n(cocos/physics/)"]
    AssetMgr["Asset Manager\n(cocos/asset/)"]
    GFX_TS["GFX TypeScript\n(cocos/gfx/)"]
  end

  subgraph "Platform Abstraction Layer (pal/)"
    PAL_Audio["pal/audio/"]
    PAL_Input["pal/input/"]
    PAL_Screen["pal/screen-adapter/"]
    PAL_SystemInfo["pal/system-info/"]
    PAL_Wasm["pal/wasm/"]
  end

  subgraph "C++ Layer (native/cocos/)"
    JSB["JavaScript Bindings\n(native/cocos/bindings/)"]
    GFX_Native["GFX Native\n(native/cocos/renderer/gfx-*)"]
    SceneNative["Render Scene C++\n(native/cocos/renderer/pipeline/)"]
    PlatformNative["Platform Layer\n(native/cocos/platform/)"]
  end

  subgraph "Backends"
    Vulkan["Vulkan\n(Windows / Android)"]
    Metal["Metal\n(macOS / iOS)"]
    WebGL["WebGL / WebGL2\n(Web / Minigame)"]
  end

  TS_API --> SceneGraph
  TS_API --> GFX_TS
  SceneGraph --> Rendering2D
  SceneGraph --> Rendering3D
  GFX_TS -- "JSB on native" --> JSB
  JSB --> GFX_Native
  GFX_Native --> Vulkan
  GFX_Native --> Metal
  GFX_TS --> WebGL
  PAL_Screen --> PlatformNative
  PAL_Screen --> WebGL
```

Sources: [README.md:28-47](), [cocos/core/global-exports.ts:36-74](), [native/cocos/cocos-version.h:26-31]()

---

## Supported Platforms

The engine uses a system of **build-time constants** to differentiate platforms. These constants are declared in `cc.config.json` under the `constants` section and resolved at build time by the `@cocos/ccbuild` tool.

| Constant | Platform Group | Examples |
|---|---|---|
| `HTML5` | Web browsers | Chrome, Firefox, Safari |
| `NATIVE` | Native apps | Android, iOS, Windows, macOS, Linux, OHOS, OpenHarmony |
| `MINIGAME` | Mini-games | WeChat, ByteDance, Alipay, Xiaomi, Taobao |
| `RUNTIME_BASED` | Runtime containers | Oppo, Vivo, Huawei, Migu, Honor, Cocos Runtime |
| `EDITOR` | Cocos Creator editor process | — |
| `PREVIEW` | Editor preview | Browser or simulator preview |

`NATIVE` is computed as a derived constant: [cc.config.json:498-502]()

```json
"value": "$ANDROID || $IOS || $MAC || $WINDOWS || $LINUX || $OHOS || $OPEN_HARMONY"
```

The `moduleOverrides` section of `cc.config.json` selects the right PAL implementation per platform at build time. For example, when `HTML5` is true, `pal/audio` resolves to `pal/audio/web/player.ts`; when `NATIVE` is true it becomes `pal/audio/native/player.ts`; for mini-games it becomes `pal/audio/minigame/player.ts`.

**Platform constant and PAL module mapping**

```mermaid
graph LR
  HTML5["HTML5 = true"] --> PAL_Web_Audio["pal/audio/web/player.ts"]
  HTML5 --> PAL_Web_Screen["pal/screen-adapter/web/screen-adapter.ts"]
  HTML5 --> PAL_Web_Input["pal/input/web/index.ts"]

  NATIVE["NATIVE = true"] --> PAL_Native_Audio["pal/audio/native/player.ts"]
  NATIVE --> PAL_Native_Screen["pal/screen-adapter/native/screen-adapter.ts"]
  NATIVE --> PAL_Native_Input["pal/input/native/index.ts"]

  MINIGAME["MINIGAME = true"] --> PAL_MG_Audio["pal/audio/minigame/player.ts"]
  MINIGAME --> PAL_MG_Screen["pal/screen-adapter/minigame/screen-adapter.ts"]
  MINIGAME --> PAL_MG_Input["pal/input/minigame/index.ts"]
```

Sources: [cc.config.json:489-734](), [cc.config.json:305-436]()

---

## Feature / Module System

Engine capabilities are declared as **features** in two configuration files:

| File | Audience | Purpose |
|---|---|---|
| `cc.config.json` | Build tooling (`@cocos/ccbuild`) | Declares which TypeScript modules belong to which feature, module overrides, build constants, and dependent assets |
| `editor/engine-features/render-config.json` | Cocos Creator editor UI | Declares feature labels, categories, dependencies, and `cmakeConfig` keys for native feature flags shown in the Project Settings panel |

Each feature entry in `cc.config.json` can specify:
- `modules` — which export bundles to include
- `dependentAssets` — UUIDs of built-in effect/shader assets to bundle
- `overrideConstants` — build-time constants that are forced when the feature is enabled (e.g. enabling `3d` sets `USE_3D: true`)
- `dependentModules` — other features that must be activated

**Key feature groups**

```mermaid
graph TD
  Base["base\n(core engine)"]
  TwoD["2d\n(cocos/2d/)"]
  ThreeD["3d\n(cocos/3d/)"]
  UI["ui"]
  Anim["animation"]
  SkelAnim["skeletal-animation"]
  Particle["particle"]
  Physics3D["physics-*\n(cannon / physx / ammo / builtin)"]
  Physics2D["physics-2d-*\n(box2d / builtin)"]
  Terrain["terrain"]
  Spine["spine-3.8 / spine-4.2"]
  DB["dragon-bones"]
  CustomPipeline["custom-pipeline"]
  LegacyPipeline["legacy-pipeline"]
  Audio["audio"]
  GFX_WGL["gfx-webgl"]
  GFX_WGL2["gfx-webgl2"]
  GFX_WGPU["gfx-webgpu"]

  Base --> TwoD
  Base --> ThreeD
  TwoD --> UI
  TwoD --> Physics2D
  TwoD --> Spine
  TwoD --> DB
  ThreeD --> Anim
  Anim --> SkelAnim
  ThreeD --> Particle
  ThreeD --> Physics3D
  ThreeD --> Terrain
  ThreeD --> CustomPipeline
  Base --> LegacyPipeline
  Base --> Audio
  Base --> GFX_WGL
  Base --> GFX_WGL2
  Base --> GFX_WGPU
```

Sources: [cc.config.json:1-304](), [editor/engine-features/render-config.json:1-450]()

---

## Global Namespace

All public engine symbols are exposed on a global `cc` object. This is set up in `cocos/core/global-exports.ts`:

- `legacyCC` / `cclegacy` — the main engine namespace object (a plain record extended throughout initialization) [cocos/core/global-exports.ts:36-49]()
- `cc` — alias assigned to `globalThis.cc` [cocos/core/global-exports.ts:72]()
- `CocosEngine` — version string assigned to `globalThis.CocosEngine` [cocos/core/global-exports.ts:70]()
- `ccwindow` — `jsb.window` on native, `window` on web; used for DOM-like APIs [cocos/core/global-exports.ts:82-91]()

On native platforms, `jsb` is a global injected by the C++ JSB layer. The `ccwindow` shim allows engine code to access web-like globals uniformly:

```typescript
const ccwindow: typeof window = typeof globalThis.jsb !== 'undefined' ? (typeof jsb.window !== 'undefined' ? jsb.window : globalThis) : globalThis;
```

Sources: [cocos/core/global-exports.ts:27-91]()

---

## Repository Structure

```
cocos-engine/
├── cocos/              # TypeScript engine source
│   ├── core/           # Math, event system, global-exports, object pool
│   ├── scene-graph/    # Node, Scene, Component
│   ├── gfx/            # GFX device abstraction (TypeScript side)
│   ├── rendering/      # Render pipelines (custom and legacy)
│   ├── render-scene/   # Model, Camera, Pass, ProgramLib
│   ├── 2d/             # 2D components, Batcher2D, UI renderer
│   ├── 3d/             # 3D models, mesh, terrain
│   ├── animation/      # AnimationClip, SkeletalAnimation, Marionette
│   ├── physics/        # Physics framework + cannon/physx/ammo/builtin backends
│   ├── particle/       # ParticleSystem (CPU + GPU)
│   ├── asset/          # AssetManager, built-in asset types
│   ├── audio/          # AudioSource
│   ├── spine/          # Spine runtime
│   ├── dragon-bones/   # DragonBones runtime
│   └── xr/             # XR (VR/AR) event types
├── native/             # C++ engine source
│   └── cocos/
│       ├── bindings/   # JSB auto and manual bindings
│       ├── renderer/   # GFX backends (GLES2/3, Vulkan, Metal)
│       └── platform/   # Platform abstractions
├── pal/                # Platform Abstraction Layer (TypeScript)
│   ├── audio/          # web / native / minigame
│   ├── input/          # web / native / minigame
│   ├── screen-adapter/ # web / native / minigame
│   ├── system-info/    # platform detection
│   └── wasm/           # WASM loading helpers
├── editor/             # Editor-side scripts and configuration
│   ├── engine-features/  # render-config.json, types.ts, schema.json
│   └── i18n/           # en / zh localization strings
├── exports/            # Public module entry points
├── scripts/            # Build scripts (build-engine, build-debug-infos, etc.)
├── cc.config.json      # Feature and constant declarations
└── package.json        # npm package manifest
```

Sources: [package.json:1-86](), [README.md:28-50](), [cc.config.json:1-481]()

---

## Key Build Scripts

Defined in `package.json` under `"scripts"`:

| Script | Purpose |
|---|---|
| `npm install` (postinstall) | Runs `build:debug-infos`, `build:declaration`, `build:adapter`, `build:native-pack-tool` [package.json:15]() |
| `npm run build` | Minified production build + TypeScript declarations [package.json:16]() |
| `npm run build:dev` | Development build with source maps [package.json:19]() |
| `npm run build:const` | Generates `consts.d.ts` from `cc.config.json` constants [package.json:18]() |
| `npm run build:debug-infos` | Generates `EngineErrorMap` from error definitions [package.json:20]() |
| `npm run build:adapter` | Builds platform adapter scripts [package.json:17]() |
| `npm run test` | TypeScript type check + Jest unit tests [package.json:26]() |
| `npm run update:engine-version` | Synchronizes version string across files [package.json:28]() |
| `npm run verify:engine-version` | Verifies version consistency [package.json:30]() |

Sources: [package.json:14-30]()

---

## Development Setup

```bash
# Requires Node.js >= 18.0.0
git clone https://github.com/cocos/cocos-engine.git
cd cocos-engine
npm install   # installs deps and runs postinstall build steps
```

To use a custom engine fork inside Cocos Creator, configure the editor's **custom engine** path pointing to your local clone. The editor will invoke the engine's build scripts automatically when the editor window opens.

To build outside the editor:
```bash
npm run build
```

For native platform development, see `native/README.md` (referenced in [README.md:82]()).

Sources: [README.md:53-82]()

---

## Contribution Guidelines

Source: [README.md:84-103]()

1. Follow the TypeScript coding style and C++ coding style.
2. Integrate ESLint and the C++ auto-fix tools in your editor.
3. Link related issues in pull requests and state the purpose clearly.
4. All CI checks must pass (`npm test`; native compile CI via GitHub Actions). Examples of CI workflows include `native-compile-platforms.yml` [native-compile-platforms.yml:1](), `native-simulator.yml` [.github/workflows/native-simulator.yml:1](), `native-bindings.yml` [.github/workflows/native-bindings.yml:1](), `native-linter-android.yml` [.github/workflows/native-linter-android.yml:1](), `native-unit-test.yml` [.github/workflows/native-unit-test.yml:1](), `native-clang-format.yml` [.github/workflows/native-clang-format.yml:1](), `native-sync-template-version.yml` [.github/workflows/native-sync-template-version.yml:1](), `web-npm_test.yml` [.github/workflows/web-npm_test.yml:1](), `web-quality.yml` [.github/workflows/web-quality.yml:1](), and `web-check_version.yml` [.github/workflows/web-check_version.yml:1]().
5. Obtain one approval from an engine architect.

Contribution channels:
- Issues: `https://github.com/cocos/cocos-engine/issues`
- Forum: `https://discuss.cocos2d-x.org/c/creator`
- Pull requests against the main repository

Sources: [README.md:84-103](), [.github/workflows/native-compile-platforms.yml:1](), [.github/workflows/native-simulator.yml:1](), [.github/workflows/native-bindings.yml:1](), [.github/workflows/native-linter-android.yml:1](), [.github/workflows/native-unit-test.yml:1](), [.github/workflows/native-clang-format.yml:1](), [.github/workflows/native-sync-template-version.yml:1](), [.github/workflows/web-npm_test.yml:1](), [.github/workflows/web-quality.yml:1](), [.github/workflows/web-check_version.yml:1]()

---

## Relationship to Other Wiki Sections

The following diagram shows how the top-level wiki sections map to major code directories:

```mermaid
graph LR
  Repo["cocos-engine repo"]

  Repo --> EC["Engine Core (page 2)\ncocos/core/\ncocos/game.ts\ncocos/root.ts"]
  Repo --> RS["Rendering System (page 3)\ncocos/gfx/\ncocos/rendering/\ncocos/render-scene/"]
  Repo --> UI["UI System (page 4)\ncocos/2d/\ncocos/ui/"]
  Repo --> AN["Animation System (page 5)\ncocos/animation/\ncocos/3d/skeletal-animation/"]
  Repo --> ND["Native Development (page 6)\nnative/cocos/\npal/"]
  Repo --> EI["Editor Integration (page 7)\neditor/\neditor/engine-features/"]
```

Sources: [README.md:28-50](), [cc.config.json:1-481](), [package.json:1-86]()

---

# Page: Engine Core

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/globals.d.ts
- EngineErrorMap.md
- cocos/core/algorithm/index.ts
- cocos/core/data/class-decorator.ts
- cocos/core/data/class-stash.ts
- cocos/core/data/class.ts
- cocos/core/data/decorators/component.ts
- cocos/core/data/decorators/editable.ts
- cocos/core/data/decorators/override.ts
- cocos/core/data/decorators/property.ts
- cocos/core/data/decorators/serializable.ts
- cocos/core/data/decorators/utils.ts
- cocos/core/data/utils/attribute-defines.ts
- cocos/core/event/callbacks-invoker.ts
- cocos/core/event/event-target-factory.ts
- cocos/core/event/event-target.ts
- cocos/core/event/eventify.ts
- cocos/core/event/index.ts
- cocos/core/platform/debug.ts
- cocos/core/platform/index.ts
- cocos/core/platform/sys.ts
- cocos/core/platform/visible-rect.ts
- cocos/core/utils/js-typed.ts
- cocos/core/utils/js.ts
- cocos/game/director.ts
- cocos/game/game.ts
- cocos/rendering/custom/binary-archive.ts
- cocos/rendering/custom/index.jsb.ts
- cocos/rendering/custom/index.ts
- cocos/rendering/custom/serialization.ts
- cocos/rendering/deferred/deferred-pipeline.ts
- cocos/rendering/index.jsb.ts
- cocos/rendering/index.ts
- cocos/rendering/legacy/index.jsb.ts
- cocos/rendering/legacy/index.ts
- cocos/rendering/post-process/index.ts
- cocos/root.jsb.ts
- cocos/root.ts
- editor/assets/default_renderpipeline/builtin-pipeline.ts.meta
- exports/custom-pipeline-post-process.ts
- exports/custom-pipeline.ts
- exports/legacy-pipeline.ts
- native/cocos/core/Root.cpp
- native/cocos/core/Root.h
- native/cocos/core/builtin/DebugInfos.cpp
- predefine.ts
- tests/core/ccclass.test.ts
- tests/core/decorator.test.ts
- tests/core/eventify.test.ts
- tests/core/logging.test.ts

</details>



This document describes the core engine systems of the Cocos Creator engine, focusing on configuration, the main game loop, and scene management. It provides a technical overview of the foundational runtime systems that underpin all higher-level features.

**Scope:**  
- Engine initialization and configuration
- The main game loop and director system
- Scene graph and node/component management
- Core utility functions and patterns

For details on the build system and feature toggles, see [Package System and Configuration](#2.1). For rendering, see [Rendering System](#3). For animation, see [Animation System](#5).

---

## Purpose and Scope

The Engine Core is responsible for:
- Loading and applying engine configuration
- Managing the main game loop and update cycle
- Handling scene graph structure, node hierarchy, and component lifecycle
- Providing core utilities and error handling mechanisms

It acts as the foundation for all runtime features, including rendering, animation, and user interaction.

---

## High-Level Architecture

The Engine Core sits at the heart of the runtime, bridging configuration, the game loop, and the scene graph. The following diagram shows its relationship to other major systems:

### Diagram: Engine Core in Overall Architecture

```mermaid
graph TB
    "cc.config.json[\"cc.config.json\"]" --> "EngineFeatures[\"Engine Features\"]"
    "EngineFeatures" --> "GameDirector[\"Game/Director (cocos/game/game.ts)\"]"
    "GameDirector" --> "SceneGraph[\"Scene Graph\"]"
    "SceneGraph" --> "NodeSystem[\"Node System (cocos/scene-graph)\"]"
    "SceneGraph" --> "ComponentSystem[\"Component System (cocos/scene-graph)\"]"
    "GameDirector" --> "RootSystem[\"Root (cocos/root.ts)\"]"
    "RootSystem" --> "RenderPipeline[\"Render Pipeline\"]"
```
Sources:  
- [cocos/game/game.ts:187-190]()
- [cocos/root.ts:67-70]()

---

## Engine Initialization and Configuration

The engine loads configuration from files such as `cc.config.json` and applies feature toggles and constants at startup. This configuration determines which engine features are enabled and how the engine is optimized. The `Game` class [cocos/game/game.ts:187-190]() is central to this process, handling the initialization sequence and applying settings.

**Key responsibilities:**
- Reading configuration files
- Setting up feature flags and constants
- Initializing core systems

**Related code:**
- Configuration loading and feature toggles are handled in the engine's startup scripts and configuration files. The `IGameConfig` interface [cocos/game/game.ts:55-184]() defines the structure for game configuration, allowing overrides for various settings categories like `SettingsCategory.PROFILING`, `SettingsCategory.SCREEN`, `SettingsCategory.RENDERING`, `SettingsCategory.ASSETS`, `SettingsCategory.ANIMATION`, and `SettingsCategory.PHYSICS`.

**For more details:**  
See [Package System and Configuration](#2.1).

Sources:  
- [cocos/game/game.ts:55-184]()
- [cocos/game/game.ts:187-190]()

---

## Main Game Loop and Director

The main game loop is managed by the `Director` system, which is responsible for:
- Advancing the simulation by updating all active scenes and nodes
- Managing scene transitions and the scene lifecycle
- Scheduling updates for components and systems

The `Game` class [cocos/game/game.ts:187-190]() initializes the engine, including the `Director` singleton [cocos/game/game.ts:41](), which then orchestrates the main loop. The `sys` namespace [cocos/core/platform/sys.ts:56-56]() provides platform-specific information and capabilities, influencing how the game loop behaves across different environments.

**Key code entities:**
- `director` (singleton, manages the main loop) [cocos/game/director.ts]()
- `Game` (initializes the engine and director) [cocos/game/game.ts:187-190]()
- `sys` (platform detection and capabilities) [cocos/core/platform/sys.ts:56-56]()
- `Root` (manages the render pipeline and ties together the scene and rendering subsystems) [cocos/root.ts:67-70]()

### Diagram: Game Loop and Director System

```mermaid
flowchart TD
    GameInit["Game.init() (cocos/game/game.ts)"] --> DirectorInit["Director.init() (cocos/game/director.ts)"]
    DirectorInit --> RootInit["Root.initialize() (cocos/root.ts)"]
    DirectorInit --> SysInfo["sys (cocos/core/platform/sys.ts)"]
    DirectorInit --> ScreenAdapter["screenAdapter (pal/screen-adapter)"]
    DirectorInit --> Pacer["Pacer (pal/pacer)"]
    DirectorInit --> AssetManagerInit["assetManager.init() (cocos/asset/asset-manager/asset-manager)"]
    DirectorInit --> BuiltinResMgrInit["builtinResMgr.initBuiltinRes() (cocos/asset/asset-manager/builtin-res-mgr)"]
    DirectorInit --> SplashScreen["SplashScreen (cocos/game/splash-screen.ts)"]
    DirectorInit --> DebugSetting["_resetDebugSetting (cocos/core/platform/debug.ts)"]
    DirectorInit --> InputInit["input.init() (cocos/input)"]
    DirectorInit --> DeviceManagerInit["deviceManager.init() (cocos/gfx)"]
    DirectorInit --> LayersInit["Layers.init() (cocos/scene-graph)"]
    DirectorInit --> DirectorMainLoop["Director.mainLoop()"]
    DirectorMainLoop --> UpdateScene["Update Active Scene"]
    DirectorMainLoop --> RenderScene["Render Active Scene"]
    DirectorMainLoop --> SchedulerUpdate["Scheduler.update()"]
    DirectorMainLoop --> GarbageCollection["garbageCollectionManager.mainLoop()"]
```

Sources:  
- [cocos/game/game.ts:320-320]()
- [cocos/game/game.ts:32-41]()
- [cocos/core/platform/sys.ts:56-56]()
- [cocos/root.ts:67-70]()
- [cocos/game/director.ts:1-955]()

For more details on the game loop and director, see [Game Loop and Director](#2.2).

---

## Scene Graph and Node System

The scene graph is a hierarchical structure of nodes, each of which can have components attached. This system is responsible for:
- Managing the parent-child relationships between nodes
- Handling transforms and spatial organization
- Enabling the component-based architecture

The `Node` class [cocos/scene-graph/node.ts]() represents a fundamental building block in the scene, allowing for hierarchical organization. Components, derived from `Component` [cocos/scene-graph/component.ts](), can be attached to nodes to add specific behaviors and functionalities. The engine also provides mechanisms for bridging native C++ `Node` implementations via JavaScript Bindings (JSB).

**Key code entities:**
- `Node` (represents a node in the scene graph) [cocos/scene-graph/node.ts]()
- `Component` (base class for all attachable behaviors) [cocos/scene-graph/component.ts]()
- Scene management utilities

### Diagram: Scene Graph and Node/Component System

```mermaid
graph TD
    Scene["Scene (cocos/scene-graph/scene.ts)"] --> Node["Node (cocos/scene-graph/node.ts)"]
    Node --> Component["Component (cocos/scene-graph/component.ts)"]
    Node --> ChildNode["Node (child)"]
    Component --> CustomComponent["User-defined Component"]
    Node -- "JSB Bridge" --> NativeNode["Native C++ Node Implementation"]
```

Sources:  
- [cocos/scene-graph/node.ts]()
- [cocos/scene-graph/component.ts]()

For more details, see [Scene Graph and Node System](#2.3).

---

## Error Handling and Debugging

The engine core includes mechanisms for error reporting, warnings, and debugging support. This includes:
- Warning and error utilities (e.g., `warnID`, `errorID`, `logID`) [cocos/core/platform/debug.ts:27-28]()
- Development-only checks and assertions [cocos/core/platform/debug.ts:27-28]()
- Debugging helpers for property definitions and component management

The `EngineErrorMap.md` file [EngineErrorMap.md]() provides a comprehensive catalog of error codes and their corresponding messages, which are also mapped in the native C++ `DebugInfos.cpp` [native/cocos/core/builtin/DebugInfos.cpp:30-628]() for consistent error reporting across platforms. The `_resetDebugSetting` function [cocos/core/platform/debug.ts:121-121]() allows dynamic adjustment of debug output levels.

**Key code entities:**
- `log`, `warn`, `error`, `assert`, `debug` functions [cocos/core/platform/debug.ts:65-116]()
- `warnID`, `errorID`, `logID` for localized error messages [cocos/core/platform/debug.ts:27-28]()
- `EngineErrorMap.md` (error code catalog) [EngineErrorMap.md]()
- `DebugInfos.cpp` (native error mapping) [native/cocos/core/builtin/DebugInfos.cpp:30-628]()

For more details, see [Error Handling and Debugging](#2.4).

Sources:  
- [cocos/core/platform/debug.ts:27-28]()
- [cocos/core/platform/debug.ts:65-116]()
- [cocos/core/platform/debug.ts:121-121]()
- [EngineErrorMap.md]()
- [native/cocos/core/builtin/DebugInfos.cpp:30-628]()

---

## Relationship to Other Systems

The Engine Core is foundational and interacts with nearly all other subsystems. It is especially closely related to:
- [Rendering System](#3): The core manages the scene and root, which are inputs to the rendering pipeline. The `Root` class [cocos/root.ts:67-70]() directly manages the `pipeline` [cocos/root.ts:129-132]() and `customPipeline` [cocos/root.ts:137-140]() instances.
- [Animation System](#5): The scene graph and node/component system are the basis for animation targets.
- [UI System](#4): UI nodes and components are managed as part of the scene graph.

---

## Summary Table: Key Engine Core Entities

| System/Entity         | File/Location                        | Description                                 |
|-----------------------|--------------------------------------|---------------------------------------------|
| `Game`                | `cocos/game/game.ts`                 | Engine initialization and configuration     |
| `director`            | `cocos/game/director.ts`             | Main game loop and scene management         |
| `Root`                | `cocos/root.ts`                      | Manages rendering and pipeline integration  |
| `Node`                | `cocos/scene-graph/node.ts`          | Scene graph node                            |
| `Component`           | `cocos/scene-graph/component.ts`     | Base class for attachable behaviors         |
| `sys`                 | `cocos/core/platform/sys.ts`         | Platform detection and capabilities         |
| `debug` utilities     | `cocos/core/platform/debug.ts`       | Error reporting and logging                 |
| `EngineErrorMap.md`   | `EngineErrorMap.md`                  | Catalog of engine error codes               |
| `DebugInfos.cpp`      | `native/cocos/core/builtin/DebugInfos.cpp` | Native mapping for error messages           |

Sources:  
- [cocos/game/game.ts:187-190]()
- [cocos/game/director.ts:1-955]()
- [cocos/root.ts:67-70]()
- [cocos/scene-graph/node.ts]()
- [cocos/scene-graph/component.ts]()
- [cocos/core/platform/sys.ts:56-56]()
- [cocos/core/platform/debug.ts:27-28]()
- [EngineErrorMap.md]()
- [native/cocos/core/builtin/DebugInfos.cpp:30-628]()

---

## Further Reading

- [Package System and Configuration](#2.1)
- [Game Loop and Director](#2.2)
- [Scene Graph and Node System](#2.3)
- [Error Handling and Debugging](#2.4)
- [Asset Management](#2.5)
- [Rendering System](#3)
- [Animation System](#5)

---

# Page: Package System and Configuration

# Package System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/get-native-external-version.js
- .github/workflows/native-bindings.yml
- .github/workflows/native-clang-format.yml
- .github/workflows/native-compile-linux.yml
- .github/workflows/native-compile-platforms.yml
- .github/workflows/native-linter-android.yml
- .github/workflows/native-simulator.yml
- .github/workflows/native-sync-template-version.yml
- .github/workflows/native-unit-test.yml
- .github/workflows/web-check_version.yml
- .github/workflows/web-npm_test.yml
- .github/workflows/web-quality.yml
- .gitignore
- README.md
- README.zh-CN.md
- babel.config.js
- cc.config.json
- cc.config.schema.json
- cocos/3d/misc/mesh-codec.ts
- cocos/core/global-exports.ts
- cocos/physics-2d/box2d/instantiate.ts
- cocos/physics-2d/box2d/shapes/box-shape-2d.ts
- cocos/physics-2d/box2d/shapes/circle-shape-2d.ts
- cocos/physics-2d/box2d/shapes/polygon-shape-2d.ts
- cocos/physics-2d/builtin/instantiate.ts
- cocos/physics-2d/framework/index.ts
- cocos/physics/cocos/builtin-rigid-body.ts
- cocos/physics/framework/physics-config.ts
- cocos/xr/event/xr-event-handle.ts
- cocos/xr/index.ts
- docs/TS_CODING_STYLE.md
- editor/engine-features/generate-schema.js
- editor/engine-features/render-config.json
- editor/engine-features/schema.json
- editor/engine-features/types.ts
- editor/i18n/en/localization.js
- editor/i18n/zh/localization.js
- jest.config.js
- native/.gitignore
- native/README.md
- native/cocos/cocos-version.h
- native/cocos/platform/openharmony/napi/NapiPromiseBridge.cpp
- native/gulpfile.js
- native/package-lock.json
- native/package.json
- native/utils/clear-platform.js
- native/utils/git.js
- native/utils/update-external.js
- package-lock.json
- package.json
- templates/harmonyos-next/entry/src/main/ets/workers/cocos_worker.ets
- tests/init.ts
- tests/physics/physics.test.ts
- tests/physics2d/physics2d.test.ts
- tests/physics2d/utilis.ts
- tests/utils/pal-wasm-testing.ts
- tsconfig.json

</details>



This page covers the engine's package metadata, versioning, the `cc.config.json` feature and constant declaration system, build-time constant resolution, PAL module overrides, npm build scripts, and the editor-facing feature definitions in `render-config.json`. For the native CMake build system that consumes some of these constants, see [Build System](#6.1). For the JavaScript binding layer that the `NATIVE` constant gates, see [JavaScript Bindings](#6.2). For editor inspector panels that consume feature configuration, see [Inspector System](#7.1).

---

## Engine Versioning

The engine version `3.8.9` is declared redundantly in three locations that must be kept in sync. There is no automated mechanism that derives one from another at build time — they are literal strings/macros.

| File | Construct | Value |
|------|-----------|-------|
| `package.json` | `"version"` field | `"3.8.9"` |
| `cocos/core/global-exports.ts` | `engineVersion` constant | `'3.8.9'` |
| `native/cocos/cocos-version.h` | `COCOS_VERSION_STRING`, `COCOS_MAJOR_VERSION`, `COCOS_MINJOR_VERSION`, `COCOS_PATCH_VERSION`, `COCOS_VERSION` | `"3.8.9"` / `3` / `8` / `9` / `30809` |

`global-exports.ts` sets the version on the runtime global: `_global.CocosEngine = legacyCC.ENGINE_VERSION = engineVersion` [cocos/core/global-exports.ts:70]().

The C++ header `cocos-version.h` makes the version available to all native compilation units and is used by native code that needs to identify the engine version at compile time [native/cocos/cocos-version.h:26-31]().

The npm scripts `update:engine-version` and `verify:engine-version` (backed by `scripts/checkout-engine-version.js` and `scripts/verify-engine-version.js` respectively) exist to assist with keeping these in sync across releases [package.json:28-30]().

**Version source diagram**

```mermaid
graph TD
  pkgjson["package.json\n\"version\": \"3.8.9\""]
  globalts["cocos/core/global-exports.ts\nengineVersion = '3.8.9'"]
  cheader["native/cocos/cocos-version.h\nCOCOS_VERSION_STRING = \"3.8.9\"\nCOCOS_VERSION = 30809"]

  pkgjson -->|"read by editor i18n scripts\n(localization.js)"| editscripts["editor/i18n/*/localization.js\npkg.version"]
  globalts -->|"sets global.CocosEngine\nlegacyCC.ENGINE_VERSION"| runtime["Runtime Global Namespace\n(cc / legacyCC)"]
  cheader -->|"included by native C++ modules"| nativebuild["Native Build Units"]
```

Sources: [package.json:3](), [cocos/core/global-exports.ts:58-70](), [native/cocos/cocos-version.h:26-31](), [editor/i18n/en/localization.js:2-6](), [editor/i18n/zh/localization.js:2-6]()

---

## npm Build Scripts

The root `package.json` requires Node.js `>=18.0.0` and coordinates all TypeScript/JavaScript build tasks through the `scripts` block.

| Script | Command | Purpose |
|--------|---------|---------|
| `postinstall` | runs 4 sub-scripts | Auto-runs after `npm install`; bootstraps the full build environment |
| `build:debug-infos` | `node ./scripts/build-debug-infos` | Generates error message lookup tables used by the debug layer |
| `build:const` | `node ./scripts/build-const.js` | Generates constant declaration files from `cc.config.json` |
| `build:declaration` | `build:const` + `node ./scripts/build-declarations` | Produces TypeScript `.d.ts` files for the engine API |
| `build:adapter` | `node ./scripts/build-adapter.js` | Builds platform adapter shims |
| `build:native-pack-tool` | `cd ./scripts/native-pack-tool && npm install && npm run build` | Builds the native packaging CLI tool |
| `build:dev` | `build:debug-infos` + `node ./scripts/build-h5-source` | Development (un-minified) H5 build |
| `build:min` | `build:debug-infos` + `node ./scripts/build-h5-minified` | Production H5 build |
| `build` | `build:min` + `build:declaration` | Full production build |
| `test` | `tsc --noEmit && jest` | Type-check and run unit tests |
| `test:dts` | `npx tsc ./scripts/test-declarations/test.d.ts` | Validate generated declaration file |
| `update:engine-version` | `node ./scripts/checkout-engine-version.js` | Synchronize version strings |
| `verify:engine-version` | `node ./scripts/verify-engine-version.js` | Assert version strings are consistent |
| `clear` | `node ./scripts/clear-cache.js` | Clear build caches |
| `clear:platform` | two clear scripts | Remove platform-specific generated files |

The key runtime dependency for the build toolchain is `@cocos/ccbuild` (declared as a production dependency), which provides the bundler/module-graph tool that processes `cc.config.json`.

Sources: [package.json:14-31](), [package.json:78-85]()

---

## `cc.config.json` — Feature and Constant System

`cc.config.json` is the central configuration file consumed by `@cocos/ccbuild`. It has four top-level sections: `features`, `moduleOverrides`, `includes`, and `constants`. Its format is validated against `cc.config.schema.json`.

**cc.config.json top-level structure diagram**

```mermaid
graph LR
  root["cc.config.json"]
  root --> features["features\n(IDs → Feature objects)"]
  root --> moduleOverrides["moduleOverrides\n(array of conditional overrides)"]
  root --> includes["includes\n(glob patterns for compilation)"]
  root --> constants["constants\n(IConstantConfig map)"]

  features --> feat_modules["modules: string[]"]
  features --> feat_assets["dependentAssets: uuid[]"]
  features --> feat_override["overrideConstants: Record<string,bool|number>"]
  features --> feat_intrinsic["intrinsicFlags: Record<string,bool>"]
  features --> feat_depmod["dependentModules: string[]"]

  constants --> const_type["type: 'boolean' | 'number'"]
  constants --> const_value["value: literal | expression"]
  constants --> const_flags["internal / dynamic / ccGlobal"]
  
  moduleOverrides --> mo_test["test: JS expression string"]
  moduleOverrides --> mo_overrides["overrides: Record<modulePath, replacementPath>"]
  moduleOverrides --> mo_virtual["isVirtualModule: boolean"]
```

Sources: [cc.config.json:1-10](), [cc.config.schema.json:1-50]()

### Features

Each key in `features` is a feature ID. A feature controls which TypeScript modules are included in a build, which assets must be bundled, and optionally which constants to set or override.

Selected features from `cc.config.json`:

| Feature ID | Modules | Notable Behavior |
|------------|---------|-----------------|
| `base` | `["base"]` | Required always; includes 4 asset UUIDs |
| `gfx-webgl` | `["gfx-webgl"]` | WebGL 1 backend |
| `gfx-webgl2` | `["gfx-webgl2"]` | WebGL 2 backend |
| `gfx-webgpu` | `["gfx-webgpu"]` | WebGPU backend |
| `3d` | `["3d"]` | Sets `overrideConstants: { USE_3D: true }` |
| `animation` | `["animation"]` | Base animation system |
| `skeletal-animation` | `["animation", "skeletal-animation"]` | Adds skeletal module |
| `2d` | `["2d", "sorting"]` | Core 2D module |
| `ui-skew` | `["ui-skew"]` | Sets `overrideConstants: { USE_UI_SKEW: true }` |
| `sorting-2d` | `["sorting-2d"]` | Sets `overrideConstants: { USE_SORTING_2D: true }` |
| `xr` | `["xr"]` | Sets `overrideConstants: { USE_XR: true }` |
| `particle` | `["particle"]` | 3D particle system + 8 asset UUIDs |
| `particle-2d` | `["particle-2d"]` | 2D particles; depends on `2d` |
| `physics-cannon` / `physics-physx` / `physics-ammo` / `physics-builtin` | `["physics-*", "physics-framework"]` | Physics backends |
| `physics-2d-box2d` / `physics-2d-box2d-wasm` / `physics-2d-builtin` | `["physics-2d-*", "physics-2d-framework"]` | 2D physics |
| `terrain` | `["terrain"]` | Terrain system |
| `spine-3.8` | `["spine"]` | Sets `intrinsicFlags: { SPINE_3_8: true }` |
| `spine-4.2` | `["spine"]` | Sets `intrinsicFlags: { SPINE_4_2: true }` |
| `dragon-bones` | `["dragon-bones"]` | DragonBones animation |
| `marionette` | `[]` | Sets `intrinsicFlags: { MARIONETTE: true }` |
| `custom-pipeline` | `["custom-pipeline"]` | Custom render pipeline framework |
| `legacy-pipeline` | `["legacy-pipeline"]` | Legacy forward/deferred pipeline |
| `websocket` | `[]` | `isNativeOnly: true` |
| `meshopt` | `[]` | Sets `overrideConstants: { CULL_MESHOPT: false }` |

The distinction between `overrideConstants` and `intrinsicFlags`:
- **`overrideConstants`** sets values for constants declared in the `constants` block (e.g., `USE_3D`).
- **`intrinsicFlags`** sets build-time flags that are referenced in `moduleOverrides` test conditions but are not necessarily declared as named constants (e.g., `SPINE_3_8`, `MARIONETTE`).

Sources: [cc.config.json:3-303](), [cc.config.schema.json:80-132]()

### Constants

The `constants` block in `cc.config.json` declares every build-time constant available to TypeScript engine code via the virtual module `internal:constants`. Each constant entry has the following schema:

| Field | Type | Description |
|-------|------|-------------|
| `comment` | string | Doc comment; appears in generated `consts.d.ts` |
| `type` | `"boolean"` \| `"number"` | Used for type declarations |
| `value` | bool / number / string expression | Default value; strings are `eval()`'d |
| `internal` | boolean | If `true`, not exported to user code |
| `dynamic` | boolean | If `true`, resolved at runtime (not inlined at build time) |
| `ccGlobal` | boolean | If `true`, exported as `CC_XXXX` on `globalThis` (2.x compat) |

**Platform / environment constants defined in `cc.config.json`:**

| Constant | Default | Notes |
|----------|---------|-------|
| `HTML5` | `false` | Web platform |
| `NATIVE` | `"$ANDROID \|\| $IOS \|\| ..."` | Derived from platform constants |
| `ANDROID`, `IOS`, `MAC`, `WINDOWS`, `LINUX`, `OHOS`, `OPEN_HARMONY` | `false` | Specific native platforms |
| `WECHAT`, `XIAOMI`, `ALIPAY`, `BYTEDANCE`, `OPPO`, `VIVO`, `HUAWEI`, `MIGU`, `HONOR` | `false` | Mini-game platforms; `ccGlobal: true` |
| `WECHAT_MINI_PROGRAM`, `TAOBAO`, `TAOBAO_MINIGAME` | `false` | Additional mini-game platforms |
| `COCOS_RUNTIME` | `false` | Cocos runtime environment |
| `MINIGAME` | expression | Derived: OR of all mini-game constants |
| `RUNTIME_BASED` | expression | Derived: OR of OPPO, VIVO, HUAWEI, MIGU, HONOR, COCOS_RUNTIME |
| `SUPPORT_JIT` | expression | Derived from platform conditions |
| `EDITOR` | `false` | Running in Cocos Creator editor; `dynamic: true` |
| `EDITOR_NOT_IN_PREVIEW` | `false` | Editor but not previewing; `dynamic: true` |
| `PREVIEW` | `false` | Browser/simulator preview; `dynamic: true` |
| `BUILD` | `false` | Published project |
| `TEST` | `false` | Engine unit tests; `dynamic: true` |
| `DEBUG` | `true` | Debug mode |
| `DEV` | `"$EDITOR \|\| $PREVIEW \|\| $TEST"` | Development environment; `dynamic: true` |
| `SERVER_MODE` | `false` | Server-side mode; `internal: true` |
| `JSB` | (truncated) | JavaScript Binding mode (native) |

Expression values use `$CONSTANT_NAME` syntax to reference other constants. The build tool resolves these at build time when `dynamic` is `false`, or leaves them for runtime evaluation when `dynamic` is `true`.

Sources: [cc.config.json:489-724](), [cc.config.schema.json:138-185]()

---

## Module Override System

The `moduleOverrides` array in `cc.config.json` is an ordered list of conditional rules. Each rule has a `test` (a JavaScript expression string evaluated in a context that includes `context.buildTimeConstants`), `isVirtualModule`, and `overrides` (a map from canonical module path to replacement path).

When `isVirtualModule: true`, the module key is a virtual identifier (like `pal/audio`) that does not correspond to a real file path. When `false`, the key is a real file path that gets substituted.

**Module override resolution diagram**

```mermaid
flowchart TD
  subgraph "Build Context"
    BTC["context.buildTimeConstants\n{HTML5, NATIVE, MINIGAME, ...}"]
  end

  subgraph "Override Rules (evaluated in order)"
    R1["test: \"true\"\n→ internal:native\n→ cocos/native-binding/impl.ts"]
    R2["test: context.mode === 'BUILD'\n→ (no overrides)"]
    R3["test: !context.buildTimeConstants.NATIVE\n→ native-2d.ts → native-2d-empty.ts"]
    R4["test: context.buildTimeConstants.NATIVE\n→ .ts → .jsb.ts variants"]
    R5["test: context.buildTimeConstants.HTML5\n→ pal/* virtual modules → pal/*/web/*"]
    R6["test: context.buildTimeConstants.NATIVE\n→ pal/* virtual modules → pal/*/native/*"]
    R7["test: context.buildTimeConstants.MINIGAME\n→ pal/* virtual modules → pal/*/minigame/*"]
    R8["test: context.buildTimeConstants.RUNTIME_BASED\n→ pal/* virtual modules → pal/*/minigame/* + pal/env/runtime/*"]
    R9["test: context.buildTimeConstants.SPINE_3_8\n→ spine-version.ts → spine-version-3.8.ts"]
    R10["test: context.buildTimeConstants.SPINE_4_2\n→ spine-version.ts → spine-version-4.2.ts"]
  end

  BTC --> R1
  BTC --> R2
  BTC --> R3
  BTC --> R4
  BTC --> R5
  BTC --> R6
  BTC --> R7
  BTC --> R8
  BTC --> R9
  BTC --> R10
```

Sources: [cc.config.json:305-480]()

### PAL Virtual Module Overrides

The Platform Abstraction Layer (PAL) is exposed to engine code as virtual module paths. The `isVirtualModule: true` rules map these to concrete file paths depending on the target platform.

| Virtual Module | HTML5 | NATIVE | MINIGAME | RUNTIME_BASED |
|---------------|-------|--------|----------|---------------|
| `pal/audio` | `pal/audio/web/player.ts` | `pal/audio/native/player.ts` | `pal/audio/minigame/player.ts` | `pal/audio/minigame/player.ts` |
| `pal/system-info` | `pal/system-info/web/system-info.ts` | `pal/system-info/native/system-info.ts` | `pal/system-info/minigame/system-info.ts` | `pal/system-info/minigame/system-info.ts` |
| `pal/screen-adapter` | `pal/screen-adapter/web/screen-adapter.ts` | `pal/screen-adapter/native/screen-adapter.ts` | `pal/screen-adapter/minigame/screen-adapter.ts` | `pal/screen-adapter/minigame/screen-adapter.ts` |
| `pal/input` | `pal/input/web/index.ts` | `pal/input/native/index.ts` | `pal/input/minigame/index.ts` | `pal/input/minigame/index.ts` |
| `pal/env` | `pal/env/web/env.ts` | `pal/env/native/env.ts` | `pal/env/minigame/env.ts` | `pal/env/runtime/env.ts` |
| `pal/pacer` | `pal/pacer/pacer-web.ts` | `pal/pacer/pacer-native.ts` | `pal/pacer/pacer-minigame.ts` | `pal/pacer/pacer-minigame.ts` |
| `pal/wasm` | `pal/wasm/wasm-web.ts` | `pal/wasm/wasm-native.ts` | `pal/wasm/wasm-minigame.ts` | `pal/wasm/wasm-minigame.ts` |
| `pal/minigame` | `pal/minigame/non-minigame.ts` | `pal/minigame/non-minigame.ts` | `pal/minigame/{{platform}}.ts` | `pal/minigame/runtime.ts` |

The MINIGAME `pal/minigame` override uses a template: `pal/minigame/{{context.platform.toLowerCase()}}.ts`, so the exact file depends on the specific mini-game platform name.

### JSB Module Overrides

When `context.buildTimeConstants.NATIVE` is `true`, the following `.ts` modules are replaced with `.jsb.ts` counterparts, which implement the same interface but delegate to the native C++ layer via JSB:

Key substitutions include:
- `cocos/rendering/index.ts` → `cocos/rendering/index.jsb.ts`
- `cocos/render-scene/core/pass.ts` → `cocos/render-scene/core/pass.jsb.ts`
- `cocos/scene-graph/node.ts` → `cocos/scene-graph/node.jsb.ts`
- `cocos/gfx/index.ts` → `cocos/gfx/index.jsb.ts`
- `cocos/asset/assets/material.ts` → `cocos/asset/assets/material.jsb.ts`
- `cocos/3d/assets/mesh.ts` → `cocos/3d/assets/mesh.jsb.ts`
- `cocos/spine/index.ts` → `cocos/spine/index.jsb.ts`
- `cocos/dragon-bones/index.ts` → `cocos/dragon-bones/index.jsb.ts`

This is the mechanism that enables the TypeScript engine code to be written platform-agnostically while switching to native-backed implementations in native builds.

Sources: [cc.config.json:305-480]()

---

## Editor-Facing Feature Definitions (`render-config.json`)

`editor/engine-features/render-config.json` is a separate configuration file consumed by the Cocos Creator editor to render the feature selection UI in the project settings panel. It is not used by the build tool directly — it is complementary to `cc.config.json`.

The TypeScript interface model is defined in `editor/engine-features/types.ts`, and its JSON Schema is in `editor/engine-features/schema.json` (generated by `generate-schema.js` using `typescript-json-schema`).

### Interface Hierarchy

```mermaid
classDiagram
  class ModuleRenderConfig {
    +features: Features
    +categories: CategoryInfo
    +version: string
    +migrationScript?: string
  }
  class BaseItem {
    +label?: string
    +description?: string
    +default: boolean
    +readonly?: boolean
    +hidden?: boolean
    +category?: string
    +required?: boolean
    +dependencies?: string[]
  }
  class IFeatureItem {
    +enginePlugin?: boolean
    +envCondition?: string
    +fallback?: string
    +flags: FlagMap
    +isNativeModule?: boolean
    +cmakeConfig?: string
  }
  class IFeatureGroup {
    +options: Record~string,IFeatureItem~
  }
  class CategoryInfo {
    +label?: string
    +description?: string
    +checkable?: boolean
    +required?: boolean
  }

  ModuleRenderConfig --> IFeatureItem
  ModuleRenderConfig --> IFeatureGroup
  ModuleRenderConfig --> CategoryInfo
  IFeatureItem --|> BaseItem
  IFeatureGroup --|> BaseItem
```

Sources: [editor/engine-features/types.ts:1-132]()

### Key Fields in `render-config.json` Feature Entries

| Field | Purpose |
|-------|---------|
| `label` | i18n key (e.g., `"i18n:ENGINE.features.core.label"`) displayed in project settings |
| `description` | i18n key for tooltip text |
| `default` | Whether enabled by default in new projects |
| `readonly` | Prevents user from toggling (e.g., `base` feature) |
| `required` | Forces selection after version upgrade |
| `hidden` | Hides from UI (e.g., `meshopt`) |
| `category` | Groups features in the UI: `"graphics"`, `"2d"`, `"3d"`, `"animation"`, `"network"` |
| `dependencies` | Feature IDs that are auto-selected when this is selected |
| `enginePlugin` | Whether included in WeChat engine plugin packages |
| `envCondition` | Expression restricting feature visibility (e.g., `"$HTML5 \|\| $MINIGAME \|\| $RUNTIME_BASED"`) |
| `fallback` | Alternative feature to use when `envCondition` fails (e.g., `physics-2d-box2d-jsb` falls back to `physics-2d-box2d-wasm`) |
| `cmakeConfig` | CMake variable name set in native builds (e.g., `"USE_AUDIO"`, `"USE_PHYSICS_PHYSX"`) |
| `isNativeModule` | Signals that this feature has a WASM or native library component |
| `options` | For `IFeatureGroup`: mutual-exclusion sub-options (e.g., physics backend choice) |
| `flags` | Per-feature additional checkboxes (e.g., `LOAD_BULLET_MANUALLY`) |

### Feature Groups (Mutually Exclusive Options)

Two features in `render-config.json` are declared as groups with `options`, meaning the user picks exactly one sub-option:

- **`physics`**: options are `physics-ammo`, `physics-cannon`, `physics-physx`, `physics-builtin`
- **`physics-2d`**: options are `physics-2d-box2d`, `physics-2d-box2d-wasm`, `physics-2d-builtin`, `physics-2d-box2d-jsb`

The `physics-2d-box2d-jsb` option uses `envCondition: "$NATIVE"` and `fallback: "physics-2d-box2d-wasm"`, meaning it only appears on native platforms and falls back automatically otherwise.

Sources: [editor/engine-features/render-config.json:1-450](), [editor/engine-features/types.ts:85-132](), [editor/engine-features/schema.json:1-176]()

---

## Relationship Between `cc.config.json` and `render-config.json`

These two files have parallel but distinct roles:

```mermaid
flowchart LR
  subgraph "Engine Repository"
    ccconfig["cc.config.json\n(build-time config)"]
    renderconfig["editor/engine-features/render-config.json\n(editor UI config)"]
  end

  subgraph "Consumers"
    ccbuild["@cocos/ccbuild\n(bundler / module graph)"]
    editor["Cocos Creator Editor\n(project settings panel)"]
    cmake["CMake Build\n(native compilation)"]
  end

  ccconfig -->|"features / constants /\nmoduleOverrides"| ccbuild
  ccbuild -->|"resolved module graph\n+ inlined constants"| output["Built Engine Bundle"]

  renderconfig -->|"label / description /\ndependencies / envCondition"| editor
  editor -->|"user selections →\ncmakeConfig variables"| cmake
  editor -->|"user selections →\nbuildTimeConstants"| ccbuild
```

- `cc.config.json` is the ground truth for **what modules and constants exist** and **how module resolution works**.
- `render-config.json` is the ground truth for **how features are presented to the user** in the editor, including UI metadata, inter-feature dependencies, and how selections map to native CMake variables.
- A feature enabled in the editor triggers both: the corresponding modules are included (via `cc.config.json`) and the corresponding CMake flags are set (via `cmakeConfig` in `render-config.json`).

Sources: [cc.config.json:1-10](), [editor/engine-features/render-config.json:1-10](), [editor/engine-features/types.ts:110-121]()

---

## `includes` Glob Patterns

The `includes` field in `cc.config.json` lists the file glob patterns that `@cocos/ccbuild` treats as part of the engine's module graph for compilation:

```json
"includes": [
    "./exports/**/*.{ts,js,json}",
    "./editor/exports/**/*.{ts,js,json}",
    "./cocos/**/*.{ts,js,json}",
    "./pal/**/*.{ts,js,json}"
]
```

This covers the main engine source (`cocos/`), PAL layer (`pal/`), public export declarations (`exports/`), and editor-side exports (`editor/exports/`).

Sources: [cc.config.json:482-487]()

---

# Page: Game Loop and Director

# Game Loop and Director

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/globals.d.ts
- @types/pal/minigame.d.ts
- @types/pal/screen-adapter.d.ts
- @types/pal/system-info.d.ts
- cocos/core/algorithm/index.ts
- cocos/core/event/callbacks-invoker.ts
- cocos/core/event/event-target-factory.ts
- cocos/core/event/event-target.ts
- cocos/core/event/eventify.ts
- cocos/core/event/index.ts
- cocos/core/platform/debug.ts
- cocos/core/platform/index.ts
- cocos/core/platform/screen.ts
- cocos/core/platform/sys.ts
- cocos/core/platform/visible-rect.ts
- cocos/game/director.ts
- cocos/game/game.ts
- cocos/game/splash-screen.ts
- cocos/gfx/base/command-buffer.ts
- cocos/gfx/webgl/webgl-primary-command-buffer.ts
- cocos/gfx/webgl/webgl-swapchain.ts
- cocos/gfx/webgl2/webgl2-swapchain.ts
- cocos/misc/webassembly-support.ts
- cocos/rendering/custom/binary-archive.ts
- cocos/rendering/custom/index.jsb.ts
- cocos/rendering/custom/index.ts
- cocos/rendering/custom/serialization.ts
- cocos/rendering/deferred/deferred-pipeline.ts
- cocos/rendering/index.jsb.ts
- cocos/rendering/index.ts
- cocos/rendering/legacy/index.jsb.ts
- cocos/rendering/legacy/index.ts
- cocos/rendering/post-process/index.ts
- cocos/root.jsb.ts
- cocos/root.ts
- cocos/ui/safe-area.ts
- cocos/webgpu/instantiated.ts
- editor/assets/default_renderpipeline/builtin-pipeline.ts.meta
- exports/custom-pipeline-post-process.ts
- exports/custom-pipeline.ts
- exports/legacy-pipeline.ts
- native/cocos/core/Root.cpp
- native/cocos/core/Root.h
- pal/env/minigame/env.ts
- pal/env/runtime/env.ts
- pal/input/web/gamepad-input.ts
- pal/minigame/alipay.ts
- pal/minigame/baidu.ts
- pal/minigame/bytedance.ts
- pal/minigame/runtime.ts
- pal/minigame/taobao.ts
- pal/minigame/taobao_minigame.ts
- pal/minigame/wechat.ts
- pal/minigame/wechat_mini_program.ts
- pal/minigame/xiaomi.ts
- pal/screen-adapter/enum-type/screen-event.ts
- pal/screen-adapter/minigame/screen-adapter.ts
- pal/screen-adapter/native/screen-adapter.ts
- pal/screen-adapter/web/screen-adapter.ts
- pal/system-info/enum-type/feature.ts
- pal/system-info/enum-type/platform.ts
- pal/system-info/minigame/system-info.ts
- pal/system-info/native/system-info.ts
- pal/system-info/web/system-info.ts
- platforms/minigame/platforms/taobao-mini-game/wrapper/builtin/HTMLImageElement.js
- platforms/minigame/platforms/taobao-mini-game/wrapper/builtin/Image.js
- platforms/runtime/platforms/honor-mini-game/engine/asset-manager.js
- platforms/runtime/platforms/honor-mini-game/engine/index.js
- platforms/runtime/platforms/migu-mini-game/engine/asset-manager.js
- platforms/runtime/platforms/migu-mini-game/engine/index.js
- predefine.ts
- templates/alipay-mini-game/game.ejs
- templates/baidu-mini-game/game.ejs
- templates/bytedance-mini-game/game.ejs
- templates/native/index.ejs
- templates/taobao-creative-app/app.json
- templates/wechatgame/first-screen.ejs
- templates/wechatgame/game.ejs
- templates/xiaomi-quick-game/game.ejs
- tests/core/eventify.test.ts
- tests/core/logging.test.ts

</details>



This page covers the engine startup sequence initiated by the `Game` class, the `Director` singleton that drives the main loop, the `sys` platform-detection namespace, the `Screen`/`ScreenAdapter` PAL layer that abstracts window management across web and native, and the debug logging subsystem. For details on the scene and node lifecycle that the Director manages each frame, see the Scene Graph and Node System (page 2.3). For build-time constants and feature flags that affect platform branching, see Package System and Configuration (page 2.1).

---

## The `Game` Class and Initialization Sequence

The `Game` class (`legacyCC.game`) is the root entry point for the engine. It owns the rendering canvas, render type selection (`RENDER_TYPE_WEBGL`, etc.), and coordinates the ordered startup of other subsystems. The startup sequence proceeds asynchronously, initializing subsystems in a fixed order before entering the main loop.

Key responsibilities of `Game`:
- Creating and managing the HTML canvas element (`game.canvas`) [cocos/game/game.ts:30-30]()
- Selecting the render type (WebGL / canvas) [cocos/game/game.ts:111-128]()
- Calling `sys.init()`, `macro.init()`, `screen.init()`, and finally launching the `Director` [cocos/game/game.ts:32-37]()

The `Director` is accessible as `legacyCC.director` and is created during `Game` initialization. [cocos/game/game.ts:41]()

**Game/Director initialization flow:**

```mermaid
flowchart TD
    A["game.init()"] --> B["sys.init()"]
    B --> C["systemInfo.init()"]
    C --> D["localStorage probe"]
    A --> E["macro.init()"]
    E --> F["settings.querySettings ENGINE macros"]
    A --> G["screen.init()"]
    G --> H["screenAdapter.init()"]
    H --> I["cbToRebuildFrameBuffer"]
    A --> J["Director created"]
    J --> K["Main loop started"]
    K --> L["director.mainLoop() per frame"]
```

Sources: [cocos/core/platform/sys.ts:309-340](), [cocos/core/platform/screen.ts:42-54](), [cocos/core/platform/macro.ts:1138-1155]()

---

## The `Director` Singleton

`Director` (`legacyCC.director`) is a singleton that governs:

- The **main loop** — calling `update()` on the active scene each frame [cocos/game/director.ts:200-200]()
- **Scene loading and switching** [cocos/game/director.ts:201-201]()
- **Scheduler** — time-stepping components and deferred calls [cocos/game/director.ts:202-202]()
- The **render root** (`director.root`), which exposes the active render pipeline [cocos/game/director.ts:203-203]()

The `Screen.init()` method captures a reference to `director.root.pipeline` to set `shadingScale` when the resolution changes:

[cocos/core/platform/screen.ts:46-53]()

The `Director` is also used within `_resetDebugSetting` indirectly through `legacyCC.game.canvas` to position the in-page log overlay. [cocos/core/platform/debug.ts:133-135]()

### Director and Screen Interaction

```mermaid
sequenceDiagram
    participant "Screen.init()" as SI
    participant "screenAdapter.init()" as SA
    participant "director.root.pipeline" as RP

    SI->>SA: "init(options, callback)"
    SA-->>SI: "resolution changed"
    SI->>RP: "shadingScale = resolutionScale"
```

Sources: [cocos/core/platform/screen.ts:42-54]()

---

## The `sys` Platform-Detection Namespace

`sys` is a plain object exported from `cocos/core/platform/sys.ts` and registered as `legacyCC.sys`. It is a thin facade over `systemInfo` (from `pal/system-info`) and `screenAdapter` (from `pal/screen-adapter`).

### Properties Summary

| Property | Type | Source |
|---|---|---|
| `isNative` | `boolean` | `systemInfo.isNative` |
| `isBrowser` | `boolean` | `systemInfo.isBrowser` |
| `isMobile` | `boolean` | `systemInfo.isMobile` |
| `platform` | `Platform` enum | `systemInfo.platform` |
| `os` | `OS` enum | `systemInfo.os` |
| `osVersion` | `string` | `systemInfo.osVersion` |
| `language` | `Language` enum | `systemInfo.language` |
| `languageCode` | `string` | `systemInfo.nativeLanguage` |
| `browserType` | `BrowserType` enum | `systemInfo.browserType` |
| `isXR` | `boolean` | `systemInfo.isXR` |
| `isLittleEndian` | `boolean` | `systemInfo.isLittleEndian` |

### Key Methods

| Method | Purpose |
|---|---|
| `sys.hasFeature(feature)` | Query a `Feature` enum value (e.g., `Feature.WEBP`, `Feature.INPUT_TOUCH`) |
| `sys.getNetworkType()` | Returns `NetworkType.LAN` or `NetworkType.WWAN` |
| `sys.getBatteryLevel()` | Returns 0.0–1.0; delegates to `systemInfo.getBatteryLevel()` |
| `sys.garbageCollect()` | Triggers GC on native via `systemInfo.triggerGC()` |
| `sys.now()` | Current time in milliseconds via `systemInfo.now()` |
| `sys.openURL(url)` | Opens URL via `systemInfo.openURL()` |
| `sys.getSafeAreaRect(symmetric?)` | Computes safe area `Rect` in design-resolution coordinates using `screenAdapter.safeAreaEdge` |
| `sys.restartVM()` | Native-only JS VM restart |
| `sys.init()` | Async: initializes `systemInfo`, probes `localStorage`, sets `__isWebIOS14OrIPadOS14Env` |
| `sys.dump()` | Logs platform info to console |

### Enum Types

All enum types are re-exported from `pal/system-info/enum-type`: `NetworkType`, `Language`, `OS`, `Platform`, `BrowserType`, `Feature`.

[cocos/core/platform/sys.ts:56-405]()

### `sys` and PAL layer

```mermaid
flowchart LR
    sys["sys (legacyCC.sys)"] --> systemInfo["systemInfo\n(pal/system-info)"]
    sys --> screenAdapter["screenAdapter\n(pal/screen-adapter)"]
    sys --> screen["screen\n(cocos/core/platform/screen)"]
    systemInfo --> WebImpl["pal/system-info/web/system-info.ts"]
    systemInfo --> NativeImpl["pal/system-info/native/system-info.ts"]
    systemInfo --> MinigameImpl["pal/system-info/minigame/system-info.ts"]
    screenAdapter --> WebSA["pal/screen-adapter/web/screen-adapter.ts"]
    screenAdapter --> NativeSA["pal/screen-adapter/native/screen-adapter.ts"]
    screenAdapter --> MinigameSA["pal/screen-adapter/minigame/screen-adapter.ts"]
```

Sources: [cocos/core/platform/sys.ts:26-36](), [@types/pal/system-info.d.ts:1-68](), [pal/system-info/web/system-info.ts:1-200](), [pal/system-info/native/system-info.ts:1-199](), [pal/system-info/minigame/system-info.ts:1-200]()

---

## Screen and ScreenAdapter PAL Layer

Window and display management is split into two layers:

- **`Screen`** — the engine-facing singleton (`cocos/core/platform/screen.ts`), accessible as `legacyCC.screen`
- **`ScreenAdapter`** — the PAL-layer implementation (`pal/screen-adapter`), with separate implementations for web, native, and minigame.

### `Screen` class

`Screen` reads orientation and fit settings from `SettingsCategory.SCREEN` and `SettingsCategory.RENDERING`, then delegates all work to `screenAdapter`.

| Method / Property | Description |
|---|---|
| `screen.devicePixelRatio` | Physical-to-CSS pixel ratio, capped at 2 on web |
| `screen.windowSize` | Current window size in physical pixels (`Size`) |
| `screen.resolution` | Window size × resolution scale |
| `screen.supportsFullScreen` | Whether fullscreen API is available |
| `screen.fullScreen()` | Returns current fullscreen state |
| `screen.requestFullScreen()` | Returns `Promise<void>` |
| `screen.exitFullScreen()` | Returns `Promise<void>` |
| `screen.on/once/off(event, cb)` | Subscribe to `PalScreenEvent`: `'window-resize'`, `'orientation-change'`, `'fullscreen-change'` |

[cocos/core/platform/screen.ts:38-230]()

### Web `ScreenAdapter`

The web implementation (`pal/screen-adapter/web/screen-adapter.ts`) manages DOM elements and browser APIs.

**DOM element hierarchy:**

```
#GameDiv (HTMLDivElement)
  └── #Cocos3dGameContainer (HTMLDivElement)
        └── #GameCanvas (HTMLCanvasElement)
```

**Window types** (`WindowType` enum):

| Value | Description |
|---|---|
| `SubFrame` | Canvas in an editor frame; size set externally |
| `BrowserWindow` | Full browser window size |
| `Fullscreen` | Fullscreen API active |
| `Unknown` | Headless or uninitialized |

The adapter cross-browser-maps fullscreen API names (`requestFullscreen`, `webkitRequestFullScreen`, `mozRequestFullScreen`, `msRequestFullscreen`) into a unified `_fn` map at construction time. [pal/screen-adapter/web/screen-adapter.ts:193-200]()

**Orientation handling:**
- Uses `window.matchMedia('(orientation: portrait)')` / `(orientation: landscape)` for modern browsers [pal/screen-adapter/web/screen-adapter.ts:300-301]()
- Falls back to `window.orientation` / `orientationchange` event [pal/screen-adapter/web/screen-adapter.ts:302-303]()
- Debounces with a `EVENT_TIMEOUT` (200 ms in runtime, 5 ms in editor) to let the browser finish resizing after an orientation event [pal/screen-adapter/web/screen-adapter.ts:41-41]()

`isFrameRotated` is set to `true` when the device is mobile and the physical orientation mismatches the configured orientation, causing a CSS `rotate(90deg)` transform to be applied to `#GameDiv`. [pal/screen-adapter/web/screen-adapter.ts:320-320]()

[pal/screen-adapter/web/screen-adapter.ts:86-663]()

### Native `ScreenAdapter`

The native implementation (`pal/screen-adapter/native/screen-adapter.ts`) reads display metrics from the `jsb` global namespace:

| Property | Native Source |
|---|---|
| `devicePixelRatio` | `jsb.device.getDevicePixelRatio()` |
| `windowSize` | `jsb.window.innerWidth/innerHeight × dpr` |
| `orientation` | `jsb.device.getDeviceOrientation()` |
| `safeAreaEdge` | `jsb.device.getSafeAreaEdge()` |

Resize and orientation events are received via `jsb.onResize` and `jsb.onOrientationChanged` callbacks, which then emit `'window-resize'` and `'orientation-change'` on the adapter's `EventTarget`.

Fullscreen is not supported on native; both `requestFullScreen()` and `exitFullScreen()` return a rejected `Promise`. [pal/screen-adapter/native/screen-adapter.ts:174]()

[pal/screen-adapter/native/screen-adapter.ts:65-174]()

### Minigame `ScreenAdapter`

The minigame implementation (`pal/screen-adapter/minigame/screen-adapter.ts`) retrieves system information from the `minigame` global object.

| Property | Minigame Source |
|---|---|
| `devicePixelRatio` | `minigame.getWindowInfo().pixelRatio` (WeChat) or `minigame.getSystemInfoSync().pixelRatio` (others) |
| `windowSize` | `minigame.getWindowInfo().windowWidth/Height` (WeChat) or `minigame.getSystemInfoSync().windowWidth/Height` (others) |
| `orientation` | `minigame.orientation` |
| `safeAreaEdge` | `minigame.getSafeArea()` |

Minigame platforms generally do not support setting window size or orientation directly, so `windowSize` and `orientation` setters issue warnings. [pal/screen-adapter/minigame/screen-adapter.ts:108-109](), [pal/screen-adapter/minigame/screen-adapter.ts:130-131]()
Fullscreen is also not supported. [pal/screen-adapter/minigame/screen-adapter.ts:173-176]()

[pal/screen-adapter/minigame/screen-adapter.ts:60-183]()

### ScreenAdapter interface contract

```mermaid
classDiagram
    class "ScreenAdapter (PAL interface)" {
        +isFrameRotated: boolean
        +handleResizeEvent: boolean
        +isProportionalToFrame: boolean
        +supportFullScreen: boolean
        +isFullScreen: boolean
        +devicePixelRatio: number
        +windowSize: Size
        +resolution: Size
        +resolutionScale: number
        +orientation: Orientation
        +safeAreaEdge: SafeAreaEdge
        +init(options, cb)
        +requestFullScreen(): Promise
        +exitFullScreen(): Promise
        +on(event, cb)
    }

    class "ScreenAdapter (Web)" {
        -_gameFrame: HTMLDivElement
        -_gameContainer: HTMLDivElement
        -_gameCanvas: HTMLCanvasElement
        -_windowType: WindowType
        -_fn: IScreenFunctionName
        -_resizeFrame()
        -_updateContainer()
        -_updateFrameState()
    }

    class "ScreenAdapter (Native)" {
        -_cbToUpdateFrameBuffer: Function
        +jsb.onResize callback
        +jsb.onOrientationChanged callback
    }

    class "ScreenAdapter (Minigame)" {
        -_cbToUpdateFrameBuffer: Function
        +minigame.onWindowResize callback
    }

    "ScreenAdapter (PAL interface)" <|-- "ScreenAdapter (Web)"
    "ScreenAdapter (PAL interface)" <|-- "ScreenAdapter (Native)"
    "ScreenAdapter (PAL interface)" <|-- "ScreenAdapter (Minigame)"
```

Sources: [@types/pal/screen-adapter.d.ts:1-122](), [pal/screen-adapter/web/screen-adapter.ts:86-170](), [pal/screen-adapter/native/screen-adapter.ts:65-170](), [pal/screen-adapter/minigame/screen-adapter.ts:60-160]()

---

## The `macro` Constants Object

`macro` (`cocos/core/platform/macro.ts`, exported as `legacyCC.macro`) is a plain object that holds engine-wide configuration constants. Its `init()` method is called during game startup and overlays values from `settings.querySettings(SettingsCategory.ENGINE, 'macros')`, allowing projects to override defaults at build time. [cocos/core/platform/macro.ts:1138-1155]()

**Frequently referenced constants:**

| Constant | Default | Purpose |
|---|---|---|
| `ORIENTATION_PORTRAIT` | from `Orientation` enum | Portrait orientation value |
| `ORIENTATION_LANDSCAPE` | from `Orientation` enum | Landscape orientation value |
| `TOUCH_TIMEOUT` | 5000 ms | Time before stale touches are removed |
| `ENABLE_TRANSPARENT_CANVAS` | `false` | Alpha channel on canvas |
| `ENABLE_WEBGL_ANTIALIAS` | `true` | GL context antialias |
| `CLEANUP_IMAGE_CACHE` | `false` (native: `true`) | Release CPU image after GPU upload |
| `ENABLE_MULTI_TOUCH` | `true` | Multi-touch input |
| `MAX_LABEL_CANVAS_POOL_SIZE` | 20 | Label canvas pool limit |
| `BATCHER2D_MEM_INCREMENT` | 144 KB | 2D batch memory increment |
| `CUSTOM_PIPELINE_NAME` | `'Builtin'` | Active render pipeline name |

On native, mini-game, and runtime-based platforms, `CLEANUP_IMAGE_CACHE` is forced to `true` in `macro.init()`. [cocos/core/platform/macro.ts:1146-1148]()

[cocos/core/platform/macro.ts:1114-1158]()

---

## The Splash Screen

The `SplashScreen` class (`cocos/game/splash-screen.ts`) is responsible for displaying a loading screen while the game assets are being loaded. It is initialized during the `Game` startup sequence.

The splash screen's appearance and behavior are configured via `ISplashSetting` which is populated from `SettingsCategory.SPLASH_SCREEN`. [cocos/game/splash-screen.ts:139-147]()

Key features:
- **Customizable Logo and Background**: Supports default, custom image, or no logo/background. [cocos/game/splash-screen.ts:145-146]()
- **Watermark**: Displays a Cocos Creator watermark with configurable location. [cocos/game/splash-screen.ts:144]()
- **Resolution Policy**: Adapts to different screen resolutions based on the configured policy. [cocos/game/splash-screen.ts:140]()
- **Auto-fit**: Automatically adjusts the splash screen elements to fit the display. [cocos/game/splash-screen.ts:144]()
- **Duration**: Configurable total display time. [cocos/game/splash-screen.ts:142]()
- **Rendering**: Uses GFX device to render the splash screen elements (background, logo, watermark). [cocos/game/splash-screen.ts:153-161]()

The `SplashScreen` manages its own rendering resources, including shaders, samplers, textures, and input assemblers. [cocos/game/splash-screen.ts:78-99]() It updates its internal timer (`_curTime`) and determines if it has finished displaying via `isFinished`. [cocos/game/splash-screen.ts:120-120]()

```mermaid
graph TD
    A[Game Initialization] --> B{SplashScreen.init()};
    B --> C{Load Splash Settings};
    C --> D{Initialize GFX Resources};
    D --> E{Load Custom Background/Logo Images};
    E --> F{Initialize Layout and Watermark};
    F --> G{Start Rendering Loop};
    G -- Each Frame --> H{SplashScreen.render()};
    H --> I{Update Timer};
    I -- isFinished --> J{Remove Splash Screen};
```

Sources: [cocos/game/splash-screen.ts:1-240]()

---

## Debug Logging

The debug module (`cocos/core/platform/debug.ts`) provides the engine's logging infrastructure. All internal functions (`ccLog`, `ccWarn`, `ccError`, `ccAssert`, `ccDebug`) are module-private variables that get reassigned by `_resetDebugSetting(mode)` when the engine starts. [cocos/core/platform/debug.ts:121-124]()

### `DebugMode` enum

| Value | Name | Behavior |
|---|---|---|
| 0 | `NONE` | All output suppressed |
| 1 | `VERBOSE` | All output including `debug()` |
| 2 | `INFO` | `log`, `warn`, `error` |
| 3 | `WARN` | `warn`, `error` |
| 4 | `ERROR` | `error` only |
| 5 | `INFO_FOR_WEB_PAGE` | Writes to on-screen `<textarea>` |
| 6 | `WARN_FOR_WEB_PAGE` | Warn+error to `<textarea>` |
| 7 | `ERROR_FOR_WEB_PAGE` | Error only to `<textarea>` |

### Public logging functions

| Function | Purpose |
|---|---|
| `log(...data)` | Standard log |
| `warn(...data)` | Warning |
| `error(...data)` | Error |
| `assert(condition, message?)` | Assert with message |
| `debug(...data)` | Verbose debug |
| `logID(id, ...args)` | Log by error-map ID |
| `warnID(id, ...args)` | Warn by error-map ID |
| `errorID(id, ...args)` | Error by error-map ID |
| `assertID(condition, id, ...)` | Assert by error-map ID |
| `getError(errorId, ...params)` | Returns formatted error string |

ID-based functions (`logID`, `warnID`, `errorID`, `assertID`) look up messages from `DebugInfos` (imported as `../../../DebugInfos`). In `DEBUG` builds, the full message is shown. In release builds, the message is replaced with a URL pointing to `EngineErrorMap.md` at the corresponding `#id` anchor. [cocos/core/platform/debug.ts:264-272]()

### Web-page overlay logger

When `DebugMode` is `INFO_FOR_WEB_PAGE` or above, `_resetDebugSetting` injects a `<textarea>` element into the DOM next to `game.canvas` and routes log output there instead of the browser console. [cocos/core/platform/debug.ts:131-186]()

### Logging flow

```mermaid
flowchart TD
    A["logID / warnID / errorID"] --> B["getTypedFormatter(type)"]
    B --> C{"DEBUG build?"}
    C -- "yes" --> D["debugInfos lookup by id"]
    C -- "no" --> E["URL to EngineErrorMap.md #id"]
    D --> F["formatString with args"]
    E --> G["append args as string"]
    F --> H["log / warn / error"]
    G --> H
    H --> I["ccLog / ccWarn / ccError"]
    I --> J{"DebugMode"}
    J -- "console" --> K["console.log/warn/error"]
    J -- "web page" --> L["textarea DOM element"]
    J -- "NONE" --> M["no-op"]
```

Sources: [cocos/core/platform/debug.ts:1-384]()

---

## Relationships Between Core Startup Singletons

```mermaid
flowchart LR
    game["game\n(legacyCC.game)"] --> director["director\n(legacyCC.director)"]
    game --> sys["sys\n(legacyCC.sys)"]
    game --> screen["screen\n(legacyCC.screen)"]
    game --> macro["macro\n(legacyCC.macro)"]
    game --> splashScreen["SplashScreen\n(cocos/game/splash-screen.ts)"]
    sys --> systemInfo["systemInfo\n(pal/system-info)"]
    screen --> screenAdapter["screenAdapter\n(pal/screen-adapter)"]
    director --> root["director.root"]
    root --> pipeline["root.pipeline"]
    screen --> pipeline
    macro --> settings["settings.querySettings\n(SettingsCategory.ENGINE)"]
    screen --> settings2["settings.querySettings\n(SettingsCategory.SCREEN)"]
    splashScreen --> settings3["settings.querySettings\n(SettingsCategory.SPLASH_SCREEN)"]
```

Sources: [cocos/core/platform/sys.ts:56-405](), [cocos/core/platform/screen.ts:38-230](), [cocos/core/platform/macro.ts:1114-1158](), [cocos/core/platform/debug.ts:1-100](), [cocos/game/splash-screen.ts:139-147]()

---

# Page: Scene Graph and Node System

# Scene Graph and Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/pal/input.d.ts
- cocos/2d/event/index.ts
- cocos/2d/event/pointer-event-dispatcher.ts
- cocos/3d/framework/index.ts
- cocos/3d/index.ts
- cocos/3d/lod/index.ts
- cocos/3d/lod/lodgroup-component.ts
- cocos/3d/reflection-probe/index.ts
- cocos/3d/reflection-probe/reflection-probe-enum.ts
- cocos/asset/assets/index.jsb.ts
- cocos/asset/assets/index.ts
- cocos/core/data/object.ts
- cocos/core/settings.ts
- cocos/input/index.ts
- cocos/input/input.ts
- cocos/input/system-event.ts
- cocos/input/types/event/event-acceleration.ts
- cocos/input/types/event/event-keyboard.ts
- cocos/input/types/event/event-mouse.ts
- cocos/input/types/event/event-touch.ts
- cocos/input/types/event/index.ts
- cocos/input/types/index.ts
- cocos/input/types/touch.ts
- cocos/misc/index.ts
- cocos/misc/intersect.ts
- cocos/misc/prefab-link.ts
- cocos/render-scene/core/render-scene.ts
- cocos/render-scene/scene/directional-light.ts
- cocos/render-scene/scene/lod-group.ts
- cocos/rendering/lod-group-editor-utility.ts
- cocos/rendering/planar-shadow-queue.ts
- cocos/rendering/scene-culling.ts
- cocos/scene-graph/component-scheduler.ts
- cocos/scene-graph/component.ts
- cocos/scene-graph/deprecated.ts
- cocos/scene-graph/find.ts
- cocos/scene-graph/index.ts
- cocos/scene-graph/node-activator.ts
- cocos/scene-graph/node-event-processor.ts
- cocos/scene-graph/node-event.ts
- cocos/scene-graph/node.jsb.ts
- cocos/scene-graph/node.ts
- cocos/scene-graph/prefab/index.ts
- cocos/scene-graph/prefab/prefab-info.ts
- cocos/scene-graph/prefab/utils.ts
- cocos/scene-graph/scene.ts
- cocos/tween/tween-progress.ts
- editor/exports/lod-group-utils.ts
- editor/exports/reflection-probe.ts
- native/cocos/bindings/manual/jsb_scene_manual.cpp
- native/cocos/core/data/Object.h
- native/cocos/core/scene-graph/Node.cpp
- native/cocos/core/scene-graph/Node.h
- native/cocos/platform/android/AndroidKeyCodes.cpp
- native/cocos/renderer/pipeline/SceneCulling.cpp
- native/cocos/renderer/pipeline/SceneCulling.h
- native/cocos/scene/DirectionalLight.cpp
- native/cocos/scene/DirectionalLight.h
- native/cocos/scene/RenderScene.cpp
- native/cocos/scene/RenderScene.h
- native/cocos/scene/SphereLight.cpp
- native/cocos/scene/SpotLight.cpp
- native/tests/unit-test/src/node_test.cpp
- pal/input/keycodes.ts
- pal/input/minigame/index.ts
- pal/input/minigame/mouse-input.ts
- pal/input/minigame/touch-input.ts
- pal/input/native/index.ts
- pal/input/native/keyboard-input.ts
- pal/input/native/mouse-input.ts
- pal/input/native/touch-input.ts
- pal/input/touch-manager.ts
- pal/input/web/index.ts
- pal/input/web/keyboard-input.ts
- pal/input/web/mouse-input.ts
- pal/input/web/touch-input.ts
- tests/core/components/lod-group.test.ts
- tests/core/node.test.ts
- tests/tween/__snapshots__/tween.test.ts.snap

</details>



## Overview and Scope

This page covers the Cocos Creator scene graph: the `Node` class hierarchy, how nodes maintain parent-child relationships, how components are attached to nodes, how spatial transformations are managed and propagated, and how the TypeScript `Node` is bridged to a native C++ implementation on native platforms.

For rendering objects (models, cameras, lights) that reference scene graph nodes, see page [Scene and Model Rendering](#3.4). For the 2D UI rendering pipeline built on top of nodes, see page [UI Rendering](#4.2). For the JavaScript binding infrastructure that powers the JSB bridge, see page [JavaScript Bindings](#6.2). For the `Director` and game loop that drive node activation, see page [Game Loop and Director](#2.2).

---

## Class Hierarchy and Base Types

**Node Class Inheritance**

```mermaid
classDiagram
    class CCObject {
        +_objFlags FlagBits
        +_id string
        +_name string
        +destroy() bool
        +isValid() bool
    }
    class ISchedulable {
        <<interface>>
        +id string
        +uuid string
    }
    class CustomSerializable {
        <<interface>>
        +serializeTag
    }
    class Node {
        +_parent Node
        +_children Node[]
        +_components Component[]
        +_scene Scene
        +_active bool
        +_activeInHierarchy bool
        +_eventMask number
        +_siblingIndex number
        +_prefab PrefabInfo
        +_eventProcessor NodeEventProcessor
        +setParent(value, keepWorldTransform)
        +addComponent(type) Component
        +getComponent(type) Component
        +walk(preFunc, postFunc)
        +invalidateChildren(dirtyBit)
    }
    class Scene {
    }
    class Component {
        +node Node
        +enabled bool
        +onLoad()
        +onEnable()
        +update(dt)
        +onDisable()
        +onDestroy()
    }
    CCObject <|-- Node
    ISchedulable <|.. Node
    CustomSerializable <|.. Node
    Node <|-- Scene
    Node "1" o-- "*" Node : "_parent / _children"
    Node "1" o-- "*" Component : "_components"
    Node --> Scene : "_scene"
```

Sources: [cocos/scene-graph/node.ts:112-120](), [cocos/scene-graph/node.ts:372-410]()

The TypeScript `Node` class extends `CCObject` (the engine base object) and implements `ISchedulable` (for the scheduler) and `CustomSerializable` (for custom serialization logic). `Scene` is a direct subclass of `Node` and is the root of every scene graph tree.

### CCObject Object Flags

Key `CCObject` flags that affect `Node` behavior, defined in `native/cocos/core/data/Object.h`:

| Flag | Bit | Effect |
|---|---|---|
| `DESTROYED` | 1 << 0 | Object has been destroyed |
| `DONT_DESTROY` | 1 << 6 | Persist across scene loads (`_persistNode`) |
| `DESTROYING` | 1 << 7 | Destruction in progress; guards child operations |
| `DEACTIVATING` | 1 << 8 | Node is mid-deactivation; guards `setParent` |
| `IS_SKIP_TRANSFORM_UPDATA` | 1 << 24 | Skips world transform update (used by baked skeletal animation) |

Sources: [cocos/core/data/object.ts:35-73](), [native/cocos/core/data/Object.h:49-120]()

---

## Scene Graph: Parent-Child Relationships

**Scene Graph Tree**

```mermaid
flowchart TD
    S["Scene\n(root, _scene field)"]
    N1["Node A\n(_parent=Scene)"]
    N2["Node B\n(_parent=Scene)"]
    N3["Node C\n(_parent=Node A)"]
    N4["Node D\n(_parent=Node A)"]
    S --> N1
    S --> N2
    N1 --> N3
    N1 --> N4
```

Sources: [cocos/scene-graph/node.ts:373-377](), [native/cocos/core/scene-graph/Node.h:221-222]()

### Reparenting: `setParent`

`setParent(value, keepWorldTransform)` in [cocos/scene-graph/node.ts:492-543]() performs the following steps in order:

1. If `keepWorldTransform = true`, call `updateWorldTransform()` to snapshot the current world pose.
2. Detach `this` from `oldParent._children` and decrement sibling indices.
3. Emit `CHILD_REMOVED` on the old parent.
4. Append `this` to `newParent._children`.
5. Emit `CHILD_ADDED` on the new parent.
6. Call `_onHierarchyChanged(oldParent)`, which updates `_scene` references and re-evaluates `_activeInHierarchy`.
7. If `keepWorldTransform`, decompose the new local transform from the saved world matrix.

The C++ implementation mirrors this logic in `Node::setParent` [native/cocos/core/scene-graph/Node.cpp:167-214]().

### Child Lookup Methods

| Method | Description |
|---|---|
| `getChildByUuid(uuid)` | Linear scan of `_children` by `_id` |
| `getChildByName(name)` | Linear scan of `_children` by `_name` |
| `getChildByPath("a/b/c")` | Splits on `/`, iterates `getChildByName` at each level |
| `addChild(node)` | Calls `node.setParent(this)` |
| `removeChild(node)` | Sets `node.parent = null` |
| `removeAllChildren()` | Iterates children in reverse, sets parent to null |
| `isChildOf(parent)` | Walks `_parent` chain upward |

Sources: [cocos/scene-graph/node.ts:551-844]()

### Tree Traversal: `walk`

The TypeScript `walk(preFunc, postFunc)` [cocos/scene-graph/node.ts:702-784]() is an iterative, stack-based traversal to avoid call-stack overflow on deep trees. It uses a static `Node._stacks` pool indexed by `Node._stackId` so nested `walk` calls don't conflict. Both a pre-visit and post-visit callback are supported.

The C++ `walk` in [native/cocos/core/scene-graph/Node.cpp:220-234]() is a straightforward recursive implementation (no deep tree risk expected on the native side).

---

## Component System

Every `Node` holds `_components: Component[]`. Components are the primary extension mechanism in Cocos Creator — all gameplay logic, renderers, physics bodies, and UI elements are components.

**Component Lookup Flow**

```mermaid
flowchart TD
    A["getComponent(TypeOrName)"]
    B["getConstructor: resolve string name or use constructor"]
    C["_findComponent(node, constructor)"]
    D{"constructor._sealed?"}
    E["Exact match: comp.constructor === constructor"]
    F["Instanceof check: comp instanceof constructor"]
    G["Return match or null"]

    A --> B --> C --> D
    D -- "yes (sealed/final class)" --> E --> G
    D -- "no (open class)" --> F --> G
```

Sources: [cocos/scene-graph/node.ts:62-72](), [cocos/scene-graph/node.ts:297-317](), [cocos/scene-graph/node.ts:896-902]()

### Component API

| Method | Behavior |
|---|---|
| `addComponent(type)` | Instantiates component, sets `component.node = this`, pushes to `_components`, activates if node is active |
| `getComponent(type)` | Searches `_components` on this node only |
| `getComponents(type)` | Returns all matching in `_components` |
| `getComponentInChildren(type)` | DFS over `_children` subtree, returns first match |
| `getComponentsInChildren(type)` | Returns all matches in this node and entire subtree |
| `removeComponent(comp)` | Calls `comp.destroy()` |

`_findComponent` has two search paths: if the class has `_sealed = true` (set by the serialization system for concrete, non-subclassable classes), it uses strict `===` constructor comparison. Otherwise, it uses `instanceof` for polymorphic lookup. This is a deliberate performance optimization.

Sources: [cocos/scene-graph/node.ts:1062-1130]()

### Component Lifecycle

When a node becomes active in the hierarchy, `director._nodeActivator.activateNode(this, true)` is called, which invokes `onLoad()` (once) and `onEnable()` on each component. The reverse happens on deactivation.

---

## Transformation Management

### TransformBit Enum

`TransformBit` is defined in `cocos/scene-graph/node-enum.ts` and used throughout both the TypeScript and C++ layers.

| Bit Constant | Usage |
|---|---|
| `TransformBit.NONE` | No dirty parts |
| `TransformBit.POSITION` | Local position changed |
| `TransformBit.ROTATION` | Local rotation changed |
| `TransformBit.SCALE` | Local scale changed |
| `TransformBit.RSS` | Rotation + Scale + Skew |
| `TransformBit.TRS` | All three (position + rotation + scale) |

Sources: [cocos/scene-graph/node-enum.ts:30-40](), [native/cocos/core/scene-graph/Node.cpp:517-587]()

### Local and World Transforms

Each node maintains two sets of transform values:

| Space | Fields |
|---|---|
| Local | `_localPosition (Vec3)`, `_localRotation (Quat)`, `_localScale (Vec3)`, `_euler (Vec3)` |
| World | `_worldPosition (Vec3)`, `_worldRotation (Quat)`, `_worldScale (Vec3)`, `_worldMatrix (Mat4)` |

World values are computed lazily on first access via `updateWorldTransform()`.

### Dirty Propagation Flow

**Transform Dirty Mark and Lazy Evaluation**

```mermaid
flowchart TD
    A["setPosition / setRotation / setScale\n(setPositionInternal / setRotationInternal / setScaleInternal)"]
    B["Update _localPosition / _localRotation / _localScale"]
    C["invalidateChildren(TransformBit)"]
    D["_transformFlags |= dirtyBit on this node\n_hasChangedFlags |= dirtyBit (frame-level tracking)"]
    E["Recursively:\nchild._transformFlags |= dirtyBit | POSITION"]
    F{"_eventMask & TRANSFORM_ON?"}
    G["emit TransformChanged(TransformBit.POSITION)"]
    H["...later, first read of worldPosition or worldMatrix..."]
    I["updateWorldTransform()"]
    J["updateWorldTransformRecursive(dirtyBits)"]
    K["Walk up to find first clean ancestor"]
    L["Recompute _worldMatrix, _worldPosition,\n_worldRotation, _worldScale down chain"]
    M["Clear _transformFlags = NONE"]

    A --> B --> C --> D --> E
    D --> F
    F -- "yes" --> G
    H --> I --> J --> K --> L --> M
```

Sources: [cocos/scene-graph/node.ts:1000-1006](), [cocos/scene-graph/node.ts:1010-1016](), [cocos/scene-graph/node.ts:1020-1026](), [cocos/scene-graph/node.ts:1030-1036](), [cocos/scene-graph/node.ts:1040-1046](), [native/cocos/core/scene-graph/Node.cpp:411-473](), [native/cocos/core/scene-graph/Node.cpp:517-587](), [native/cocos/core/scene-graph/Node.cpp:608-620]()

`invalidateChildren` stops recursing into children whose `_transformFlags` already include the incoming dirty bits — this avoids redundant traversal.

The `_hasChangedFlags` and `_hasChangedFlagsVersion` pair provides per-frame dirty tracking: `_hasChangedFlagsVersion` is compared against `Node::globalFlagChangeVersion` (a global frame counter) to determine whether the cached `_hasChangedFlags` is stale.

### Skew Support

The `UISkew` component (defined in `cocos/2d/framework/ui-skew.ts`) can apply X/Y axis skew transforms to 2D nodes. When any `UISkew` component is active, a global `skewCompCount` counter is non-zero and the transform update path in `updateWorldTransformRecursive` takes a more expensive branch that strips skew from the world matrix before decomposing TRS values. See [native/cocos/core/scene-graph/Node.cpp:517-587]() and [cocos/2d/framework/ui-skew-utils.ts:39-69]().

---

## Node Events

### NodeEventType Catalog

Defined in `cocos/scene-graph/node-event.ts`. Key events:

| Event String | Constant | When Emitted |
|---|---|---|
| `"transform-changed"` | `TRANSFORM_CHANGED` | Position, rotation, or scale changed; payload is `TransformBit` |
| `"parent-changed"` | `PARENT_CHANGED` | Node reparented; payload is old parent |
| `"child-added"` | `CHILD_ADDED` | A child joined this node's `_children` |
| `"child-removed"` | `CHILD_REMOVED` | A child left this node's `_children` |
| `"active-in-hierarchy-changed"` | `ACTIVE_IN_HIERARCHY_CHANGED` | Hierarchy active state changed |
| `"layer-changed"` | `LAYER_CHANGED` | `_layer` field changed (render culling mask) |
| `"children-order-changed"` | `CHILDREN_ORDER_CHANGED` | Sibling indices reordered |
| `"node-destroyed"` | `NODE_DESTROYED` | Node is being destroyed |
| `"component-added"` | `COMPONENT_ADDED` | A component was added |
| `"component-removed"` | `COMPONENT_REMOVED` | A component was removed |
| `"touch-start"` | `TOUCH_START` | Input routing: touch began |
| `"mouse-down"` | `MOUSE_DOWN` | Input routing: mouse press |

Sources: [cocos/scene-graph/node-event.ts:29-240]()

### Event Mask Optimization

Rather than emitting `TRANSFORM_CHANGED` on every transform write (expensive even with no listeners), the engine checks `_eventMask` first:

```typescript
if (this._eventMask & TRANSFORM_ON) {
    this.emit(NodeEventType.TRANSFORM_CHANGED, TransformBit.POSITION);
}
```

`TRANSFORM_ON = 1 << 0` is set in `_eventMask` when the first listener for `TRANSFORM_CHANGED` is registered (via `node.on()`), and cleared when the last listener is removed. An analogous `ACTIVE_ON = 1 << 1` guards `ACTIVE_CHANGED` emission.

On native (JSB), even the C++ event listener registration is deferred: `_registerOnTransformChanged()` is only called from `nodeProto.on` the first time a listener for `TRANSFORM_CHANGED` is registered. This avoids unnecessary cross-boundary callbacks.

Sources: [cocos/scene-graph/node.ts:57-58](), [cocos/scene-graph/node.jsb.ts:260-306](), [native/cocos/core/scene-graph/Node.cpp:418]()

---

## Native C++ Bridge (JSB)

On native platforms (iOS, Android, Windows, macOS), the scene graph uses a C++ `Node` implementation rather than executing the full TypeScript `Node` class. A JSB bridge layer connects the two.

### Platform Selection

**Dual-Path Node Implementation**

```mermaid
flowchart LR
    subgraph "Web / Mini-Game"
        TS["cocos/scene-graph/node.ts\nNode class (pure TypeScript)"]
    end
    subgraph "Native Platforms"
        JSB["cocos/scene-graph/node.jsb.ts\nexports jsb.Node prototype patch"]
        CPP["native/cocos/core/scene-graph/Node.cpp\ncc::Node (C++)"]
        BIND["native/cocos/bindings/manual/jsb_scene_manual.cpp\nManual JSB bindings"]
    end
    TS -- "direct execution" --> Browser["Browser / V8 (web)"]
    JSB -- "wraps" --> CPP
    CPP -- "exposed via" --> BIND
    BIND -- "se::ScriptEngine::callFunction()" --> JSB
```

The module override system (see page [Package System and Configuration](#2.1)) swaps `node.ts` for `node.jsb.ts` when building for native targets. `node.jsb.ts` exports `jsb.Node` directly and monkey-patches its prototype to add TypeScript-level methods.

Sources: [cocos/scene-graph/node.jsb.ts:48-50]()

### Shared Memory Layer

The most performance-sensitive `Node` fields are shared between C++ and JavaScript via a `SharedArrayBuffer` to avoid JSB crossing on every read:

```cpp
// Node.cpp constructor:
#define NODE_SHARED_MEMORY_BYTE_LENGTH (36)
_sharedMemoryActor.initialize(&_eventMask, NODE_SHARED_MEMORY_BYTE_LENGTH);
```

The 36-byte shared region covers the fields from `_eventMask` through `_finalOpacity`:

| C++ Field | JS Access | Type |
|---|---|---|
| `_eventMask` | `this._eventMask` | `uint32_t` |
| `_layer` | `this._layer` | `uint32_t` |
| `_transformFlags` | `this._transformFlags` | `uint32_t` |
| `_siblingIndex` | `this._siblingIndex` | `int32_t` |
| `_hasChangedFlags` | `this._hasChangedFlags` | `uint32_t` |
| `_hasChangedFlagsVersion` | `this._hasChangedFlagsVersion` | `uint32_t` |
| `_activeInHierarchy` | `this._activeInHierarchy` | `uint8_t` |
| `_active` | `this._active` | `uint8_t` |
| `_colorDirty` | `this._colorDirty` | `uint8_t` |
| `_opacity` | `this._opacity` | `uint8_t` |
| `_finalOpacity` | `this._finalOpacity` | `uint8_t` |

Sources: [native/cocos/core/scene-graph/Node.cpp:59-69](), [native/cocos/core/scene-graph/Node.h:595-660]()

This buffer is retrieved from C++ by JS via `initAndReturnSharedBuffer()` (`js_cc_Node_initAndReturnSharedBuffer` in [native/cocos/bindings/manual/jsb_scene_manual.cpp:369-379]()). After that, both sides can read/write these fields without crossing the JSB boundary.

### Transform Write Protocol (TempFloatArray)

For writing transforms, a separate shared `Float32Array` (`_tempFloatArray`) is used as a staging area to pass multiple floats in a single native call:

```typescript
// In node.jsb.ts setPosition():
_tempFloatArray[0] = 3;               // count of components
this._lpos.x = _tempFloatArray[1] = x;
this._lpos.y = _tempFloatArray[2] = y;
this._lpos.z = _tempFloatArray[3] = z;
this._setPosition();                   // native call reads from tempFloatArray
```

This eliminates temporary JS object allocations on every transform write. The C++ `TempFloatArray` class in [native/cocos/bindings/manual/jsb_scene_manual.cpp:50-112]() wraps the same buffer on the C++ side.

Sources: [cocos/scene-graph/node.jsb.ts:92](), [cocos/scene-graph/node.jsb.ts:675-693]()

### C++ → JS Event Forwarding

**Event Bridge Sequence**

```mermaid
sequenceDiagram
    participant CppNode as "cc::Node (C++)"
    participant Manual as "jsb_scene_manual.cpp"
    participant JSProto as "nodeProto (node.jsb.ts)"
    participant EventProc as "NodeEventProcessor (TS)"

    Note over CppNode: First listener registered for TRANSFORM_CHANGED
    JSProto->>Manual: _registerOnTransformChanged()
    Manual->>CppNode: node->on<TransformChanged>(lambda)

    Note over CppNode: Position changed
    CppNode->>CppNode: emit<TransformChanged>(TransformBit::POSITION)
    CppNode->>Manual: lambda fires
    Manual->>JSProto: callFunction('_onTransformChanged', [transformBit])
    JSProto->>EventProc: this.emit(TRANSFORM_CHANGED, transformBit)
```

Each event type has a dedicated `register*` function in `jsb_scene_manual.cpp`. These are registered lazily from `node.jsb.ts` to avoid overhead on nodes with no listeners. The full set registered unconditionally at construction time is in `js_scene_Node_registerListeners` [native/cocos/bindings/manual/jsb_scene_manual.cpp:313-367]():

- `registerOnActiveNode` → `_onActivateNode`
- `registerOnChildAdded` → `_onChildAdded`
- `registerOnChildRemoved` → `_onChildRemoved`
- `registerLocalPositionRotationScaleUpdated` → `_onLocalPositionUpdated`, `_onLocalRotationUpdated`, `_onLocalScaleUpdated`, `_onLocalPositionRotationScaleUpdated`
- Scene change and persist node events

The lazy-registered events (only when listeners are actually attached):
- `_registerOnTransformChanged` → `_onTransformChanged`
- `_registerOnParentChanged` → `_onParentChanged`
- `_registerOnMobilityChanged` → `_onMobilityChanged`
- `_registerOnLayerChanged` → `_onLayerChanged`
- `_registerOnSiblingOrderChanged` → `_onSiblingOrderChanged`

Sources: [native/cocos/bindings/manual/jsb_scene_manual.cpp:140-367](), [cocos/scene-graph/node.jsb.ts:260-306](), [cocos/scene-graph/node.jsb.ts:417-542]()

---

## Key Design Points

| Concern | Mechanism |
|---|---|
| Lazy world transform | `_transformFlags != NONE` check before `updateWorldTransformRecursive`; reads trigger recomputation |
| Transform event cost | `_eventMask & TRANSFORM_ON` guard; no event emission if no listeners |
| Native bridge cost | SharedArrayBuffer for hot fields; `_tempFloatArray` for write batching |
| Deep tree traversal | `walk()` uses an explicit stack in TS to avoid recursion limits |
| Component lookup | `_sealed` flag enables O(n) exact-match loop vs. `instanceof` loop |
| Skew transforms | Global `skewCompCount` counter; expensive path only active when `UISkew` is present |
| Cross-scene persistence | `DontDestroy` flag on `CCObject` + `_persistNode` property |

Sources: [cocos/scene-graph/node.ts:57-58](), [cocos/scene-graph/node.ts:297-316](), [cocos/scene-graph/node.ts:702-784](), [native/cocos/core/scene-graph/Node.cpp:474-477](), [native/cocos/core/scene-graph/Node.cpp:608-620]()

---

# Page: Error Handling and Debugging

# Error Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/globals.d.ts
- EngineErrorMap.md
- cocos/core/algorithm/index.ts
- cocos/core/data/class-decorator.ts
- cocos/core/data/class-stash.ts
- cocos/core/data/class.ts
- cocos/core/data/decorators/component.ts
- cocos/core/data/decorators/editable.ts
- cocos/core/data/decorators/override.ts
- cocos/core/data/decorators/property.ts
- cocos/core/data/decorators/serializable.ts
- cocos/core/data/decorators/utils.ts
- cocos/core/data/utils/attribute-defines.ts
- cocos/core/event/callbacks-invoker.ts
- cocos/core/event/event-target-factory.ts
- cocos/core/event/event-target.ts
- cocos/core/event/eventify.ts
- cocos/core/event/index.ts
- cocos/core/platform/debug.ts
- cocos/core/platform/index.ts
- cocos/core/platform/sys.ts
- cocos/core/platform/visible-rect.ts
- cocos/core/utils/js-typed.ts
- cocos/core/utils/js.ts
- native/cocos/core/builtin/DebugInfos.cpp
- predefine.ts
- tests/core/ccclass.test.ts
- tests/core/decorator.test.ts
- tests/core/eventify.test.ts
- tests/core/logging.test.ts

</details>



This document covers the error handling and debugging infrastructure in the Cocos Creator engine, including the centralized error code catalog in `EngineErrorMap.md`, the native C++ `debugInfos` map in `DebugInfos.cpp`, how error codes are referenced throughout the engine, and built-in shader/effect sources bundled as native C++ strings.

For information about engine configuration and build systems, see page 2.1. For details about the core game loop and scene management, see page 2.2.

## Error Code System

The Cocos Engine implements a comprehensive error code system that provides standardized error reporting across both JavaScript and native (C++) layers. The system uses numeric error codes paired with formatted message templates to enable consistent error handling and localization support.

### Error Code Architecture

The engine maintains two parallel representations of the error catalog:

- **`EngineErrorMap.md`** — the authoritative source, contains all codes including deprecated entries (marked `<!-- DEPRECATED -->`).
- **`native/cocos/core/builtin/DebugInfos.cpp`** — the native runtime representation. Contains a `ccstd::unordered_map<uint32_t, ccstd::string>` named `debugInfos` in the `cc` namespace. **Deprecated entries are excluded** from this map; only actively used codes are present.

**Error Code Data Flow**

```mermaid
graph TB
    subgraph "Authoring"
        MD["EngineErrorMap.md\n(all codes, includes DEPRECATED)"]
    end

    subgraph "native/cocos/core/builtin/"
        DI["DebugInfos.cpp\ncc::debugInfos\nccstd::unordered_map<uint32_t, ccstd::string>"]
        Header["DebugInfos.h"]
    end

    subgraph "Engine Subsystems"
        Director["Director / Scene (1200-1223)"]
        GFX["GFX / Shaders (16309-16332, 8100-8104)"]
        Physics["Physics (9600-9644)"]
        UI["UI / Batcher2D (9000-9302)"]
        Animation["Animation (3900-3943)"]
        Assets["Asset Loading (4900-4935)"]
    end

    MD -->|"non-deprecated entries copied"| DI
    Header --> DI
    DI --> Director
    DI --> GFX
    DI --> Physics
    DI --> UI
    DI --> Animation
    DI --> Assets
```

Sources: [EngineErrorMap.md:1-20](), [native/cocos/core/builtin/DebugInfos.cpp:28-628]()

### Deprecated vs. Active Entries

Entries in `EngineErrorMap.md` marked `<!-- DEPRECATED -->` are **not present** in `cc::debugInfos`. For example, codes 1000–1030 (legacy action system) and 2500–2628 (legacy sprite/batch APIs) all appear in `EngineErrorMap.md` as deprecated but are absent from `DebugInfos.cpp`.

Active (non-deprecated) codes use `printf`-style format specifiers (`%s`, `%d`, `%.4f`) so callers can interpolate dynamic values at runtime.

Sources: [EngineErrorMap.md:13-156](), [native/cocos/core/builtin/DebugInfos.cpp:31-625]()

### Error Code Ranges

The engine organizes error codes into logical ranges corresponding to different subsystems. Selected representative codes are shown below.

| Range | Category | Representative Codes |
|-------|----------|----------------------|
| 0100–0999 | General / Utilities | `0100`: not yet implemented; `0200`: invalid DOM canvas |
| 1000–1099 | Action System | Deprecated legacy action API |
| 1100–1299 | Config / Director | `1204`: running scene null; `1217`: renderer init failed; `1222`: pipeline init failed |
| 1300–1999 | Core Node / Scheduler | `1300`: destroyModel pool error; `1507`: scheduler interval update; `1632`: node name with `/` |
| 2000–2999 | Rendering / Canvas | `2104`: layer name collision; `2402`: forward pipeline startup failed |
| 3000–3999 | Class / Component / Event | `3626`: component dependency; `3804`: getComponent null type; `3821`: hierarchy during activation |
| 4000–4999 | Assets / Resources | `4601`: wasm fallback missing; `4923`: uuid asset parse failed; `4930`: image load failed |
| 5000–5999 | Platform / Audio / Serialization | `5000`: double destroy; `5301`: script not found; `5601`: current scene unavailable |
| 6000–6999 | Particle / Image Formats | `6030–6036`: ParticleSystem errors; `6017–6029`: PNG/TIFF decode errors |
| 7000–7999 | TMX / Spine / DragonBones / Video | `7509`: spine animation not found; `7606`: GFXTexture null |
| 8000–8999 | Native Shaders / Math | `8100–8104`: shader compile/link errors; `8109`: modelView undefined |
| 9000–9999 | UI / Stencil / Texture | `9004`: StaticVBAccessor alloc fail; `9100`: texture size exceeds device limits |
| 10000–12999 | Mesh / GFX / Material / Pipeline | `12103–12108`: custom pipeline errors; `12011`: setUniform type mismatch |
| 13000–14999 | Serialization / State Machine / Mesh | `13100`: CCON magic error; `14000`: state machine transition overflow |
| 15000–16999 | Rendering Algorithm / Deprecation | `15003`: CSM shadow stratification; `16323`: shader compilation failed |

Sources: [EngineErrorMap.md:3-3982](), [native/cocos/core/builtin/DebugInfos.cpp:31-625]()

## Debug Infrastructure

The debug infrastructure provides runtime error reporting across the engine's TypeScript and native C++ layers.

### Native `debugInfos` Map

`DebugInfos.cpp` declares a single global variable in the `cc` namespace:

```cpp
ccstd::unordered_map<uint32_t, ccstd::string> debugInfos = {
// ... entries ...
};
```
Each entry maps a `uint32_t` error code to a `printf`-style format string. The map is defined as a brace-initializer list at file scope, making it available at program startup without any explicit initialization call. [native/cocos/core/builtin/DebugInfos.cpp:30-627]()

**`cc::debugInfos` Structure and Platform Coverage**

```mermaid
graph TB
    subgraph "native/cocos/core/builtin/"
        Header["DebugInfos.h"]
        Impl["DebugInfos.cpp\ncc::debugInfos"]
    end

    subgraph "Key Entry Groups in cc::debugInfos"
        G1["0100-0200\nGeneral validation"]
        G2["1200-1223\nDirector / pipeline init"]
        G3["3600-3660\nClass / property system"]
        G4["8100-8109\nGL shader compilation"]
        G5["9000-9302\nUI / Batcher2D / Stencil"]
        G6["16309-16419\nGFX WebGL / Spine / Tween"]
    end

    subgraph "Platform Backends (consumers)"
        GLES["GLES2 / GLES3\n(WebGL error codes 16309-16333)"]
        Vulkan["Vulkan\n(pipeline errors 16401-16403)"]
        Meta["Metal\n(platform-specific paths)"]
    end

    Header --> Impl
    Impl --> G1
    Impl --> G2
    Impl --> G3
    Impl --> G4
    Impl --> G5
    Impl --> G6
    G4 --> GLES
    G6 --> GLES
    G5 --> Vulkan
    G5 --> Meta
```

Sources: [native/cocos/core/builtin/DebugInfos.cpp:28-628]()

## Built-in Shader and Effect Sources

The `native/cocos/core/builtin/` directory (which houses `DebugInfos.cpp`) follows a pattern of embedding engine resources as native C++ strings. Built-in shader/effect sources intended for native platforms are bundled the same way — as static C++ string constants — so they are always available without requiring runtime file I/O. This avoids asset-loading dependencies at startup and ensures shaders are present even in stripped builds.

The `DebugInfos.cpp` file is one example of this pattern: the entire error catalog is a brace-initialized C++ data structure that the compiler bakes directly into the binary.

Sources: [native/cocos/core/builtin/DebugInfos.cpp:24-628]()

## Common Error Patterns

The error system covers several categories of issues encountered at runtime. Below are the key categories with their associated code ranges and specific error codes from `cc::debugInfos`.

**Shader / GFX Errors** (`8100`–`8109`, `16309`–`16332`):
- `8100`: shader compilation failed — `"cocos2d: ERROR: Failed to compile shader: %s"` [native/cocos/core/builtin/DebugInfos.cpp:350]()
- `16323`: shader stage compilation failed — `"%s in '%s' compilation failed."` [native/cocos/core/builtin/DebugInfos.cpp:598]()
- `16326`: program link failed — `"Failed to link shader: %s"` [native/cocos/core/builtin/DebugInfos.cpp:601]()
- `16328`–`16330`: command ordering violations (`draw` outside render pass, `updateBuffer` inside render pass) [native/cocos/core/builtin/DebugInfos.cpp:603-605]()

**Asset Loading Errors** (`4900`–`4935`):
- `4923`: UUID asset parse failure — `"Uuid Loader: Parse asset [ %s ] failed : %s"` [native/cocos/core/builtin/DebugInfos.cpp:299]()
- `4925`: deserialization failure — `"Uuid Loader: Deserialize asset [ %s ] failed : %s"` [native/cocos/core/builtin/DebugInfos.cpp:301]()
- `4928`/`4930`: generic load failure and image load failure [native/cocos/core/builtin/DebugInfos.cpp:304-306]()

**Component System Errors** (`3800`–`3823`):
- `3805`: duplicate component add [native/cocos/core/builtin/DebugInfos.cpp:240]()
- `3806`: conflicting derived component [native/cocos/core/builtin/DebugInfos.cpp:241]()
- `3816`: node already activating [native/cocos/core/builtin/DebugInfos.cpp:251]()
- `3821`: hierarchy change during activation/deactivation [native/cocos/core/builtin/DebugInfos.cpp:256]()

**UI / Batcher2D Errors** (`9000`–`9302`):
- `9004`: `StaticVBAccessor` chunk allocation failure — `"Failed to allocate chunk in StaticVBAccessor, the requested buffer might be too large: %d bytes"` [native/cocos/core/builtin/DebugInfos.cpp:360]()
- `9005`: `BATCHER2D_MEM_INCREMENT` exceeds limit [native/cocos/core/builtin/DebugInfos.cpp:361]()

**Physics Errors** (`9600`–`9644`):
- `9600`: physics module missing [native/cocos/core/builtin/DebugInfos.cpp:370]()
- `9611`/`9612`: unsupported collider shapes in builtin physics [native/cocos/core/builtin/DebugInfos.cpp:381-382]()
- `9630`: dynamic rigid body with incompatible collider [native/cocos/core/builtin/DebugInfos.cpp:400]()

Sources: [EngineErrorMap.md:169-3982](), [native/cocos/core/builtin/DebugInfos.cpp:107-625]()

## Error Reporting and Handling

The engine implements a multi-layered error reporting system that captures errors at different levels of the stack and provides appropriate handling mechanisms.

### Error Handling Architecture

```mermaid
graph TB
    subgraph "Error Sources"
        UserCode["User Scripts<br/>Game logic errors"]
        EngineCore["Engine Core<br/>System errors"]
        NativeBackend["Native Backend<br/>Platform errors"]
    end
    
    subgraph "Error Processing"
        ErrorCodes["Error Code Mapping<br/>Numeric to string"]
        Formatting["Message Formatting<br/>Template processing"]
        Categorization["Error Categorization<br/>Severity levels"]
    end
    
    subgraph "Error Output"
        Console["Console Output<br/>Developer tools"]
        Logging["Log Files<br/>Persistent storage"]
        Reporting["Error Reporting<br/>Crash analytics"]
    end
    
    UserCode --> ErrorCodes
    EngineCore --> ErrorCodes
    NativeBackend --> ErrorCodes
    
    ErrorCodes --> Formatting
    Formatting --> Categorization
    
    Categorization --> Console
    Categorization --> Logging
    Categorization --> Reporting
```

Sources: [EngineErrorMap.md:1-3982](), [native/cocos/core/builtin/DebugInfos.cpp:30-627]()

### Deprecated Error Handling

The engine maintains backward compatibility by including deprecated error messages marked with `<!-- DEPRECATED -->` comments. This allows for gradual migration of legacy code while providing clear deprecation warnings to developers.

The deprecation system helps maintain API stability while encouraging adoption of modern alternatives. Examples include:
- Legacy action system warnings (1000-1099 range) [EngineErrorMap.md:13-156]()
- Deprecated sprite and texture APIs (2500-2999 range) [EngineErrorMap.md:2500-2628]()
- Obsolete component lifecycle methods (3600-3699 range) [EngineErrorMap.md:3600-3699]()

Sources: [EngineErrorMap.md:13-3982](), [native/cocos/core/builtin/DebugInfos.cpp:31-625]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/animation/marionette/variable/index.ts
- cocos/animation/marionette/variable/primitive-variable.ts
- cocos/asset/asset-manager/downloader.ts
- cocos/audio/audio-clip.ts
- cocos/audio/audio-downloader.ts
- cocos/audio/deprecated.ts
- cocos/core/data/custom-serializable.ts
- cocos/core/data/editor-extendable.ts
- cocos/core/data/editor-extras-tag.ts
- cocos/core/data/index.ts
- cocos/core/data/utils/attribute.ts
- cocos/core/data/utils/compact-value-type-array.ts
- cocos/core/data/utils/compiler.ts
- cocos/core/data/utils/preprocess-class.ts
- cocos/core/data/utils/requiring-frame.ts
- cocos/core/utils/path.ts
- cocos/gfx/webgpu/instantiated.ts
- cocos/serialization/ccon.ts
- cocos/serialization/compiled/builtin-value-type.ts
- cocos/serialization/deserialize-dynamic.ts
- cocos/serialization/deserialize-type-utilities.ts
- cocos/serialization/deserialize.ts
- cocos/serialization/instantiate-jit.ts
- editor/exports/serialization.ts
- external/deserialize/notepack_decode.ts
- external/deserialize/notepack_encode.ts
- licenses/LICENSE_notepack.io.txt
- native/extensions/assets-manager/AssetsManagerEx.cpp
- native/extensions/assets-manager/AssetsManagerEx.h
- native/extensions/assets-manager/Manifest.cpp
- native/extensions/assets-manager/Manifest.h
- native/extensions/cocos-ext.h
- platforms/minigame/common/engine/AssetManager.js
- platforms/minigame/common/engine/cache-manager.js
- platforms/minigame/platforms/alipay/wrapper/fs-utils.js
- platforms/minigame/platforms/alipay/wrapper/unify.js
- platforms/minigame/platforms/bytedance/wrapper/fs-utils.js
- platforms/minigame/platforms/taobao-mini-game/wrapper/engine/cache-manager.js
- platforms/minigame/platforms/taobao-mini-game/wrapper/fs-utils.js
- platforms/minigame/platforms/taobao/wrapper/fs-utils.js
- platforms/minigame/platforms/wechat/wrapper/fs-utils.js
- platforms/minigame/platforms/xiaomi/wrapper/fs-utils.js
- platforms/native/engine/jsb-cache-manager.js
- platforms/native/engine/jsb-fs-utils.js
- platforms/native/engine/jsb-loader.js
- platforms/runtime/common/engine/asset-manager.js
- platforms/runtime/common/engine/cache-manager.js
- platforms/runtime/common/engine/fs-utils.js
- platforms/runtime/common/engine/index.js
- platforms/runtime/common/engine/wasm.js
- tests/core/ccon.test.ts
- tests/core/compact-value-type-array.test.ts
- tests/core/editor-extendable.test.ts
- tests/core/test-class.js

</details>



The Asset Management system in Cocos Engine is responsible for loading, parsing, caching, and releasing various types of assets used in a game. This includes a robust pipeline for handling bundles, a downloader for fetching remote resources, a parser for different asset formats, a cache manager for optimizing access, and a release manager for memory management. It also addresses platform-specific considerations for mini-games and native environments.

## AssetManager Pipeline Overview

The `AssetManager` (accessible via `cc.assetManager` [platforms/runtime/common/engine/asset-manager.js]()) orchestrates the entire asset loading process. It comprises several key components:

*   **Bundle Loading**: Manages the loading of asset bundles, which are collections of assets grouped together for efficient distribution.
*   **Downloader**: Handles the actual fetching of asset files from local storage or remote servers.
*   **Parser**: Interprets raw downloaded data into usable engine objects.
*   **PackManager**: (Implicitly handled within the loading process) Manages packed assets.
*   **Cache**: Stores downloaded and parsed assets to avoid redundant operations.
*   **ReleaseManager**: Manages the lifecycle of assets, including reference counting and unloading.

The general asset loading pipeline follows these steps: `preprocess` → `fetch` → `load`.

### AssetManager Pipeline Diagram

```mermaid
graph TD
    A[AssetManager] --> B{Bundle Loading};
    B --> C[Downloader];
    C --> D[Cache];
    D --> E[Parser];
    E --> F[Asset Object];
    F --> G[ReleaseManager];

    subgraph Loading Pipeline
        H[Preprocess] --> I[Fetch];
        I --> J[Load];
    end

    A -- "Initiates" --> H;
    I -- "Uses" --> C;
    J -- "Uses" --> E;
    E -- "Produces" --> F;
    F -- "Managed by" --> G;
    C -- "Stores in" --> D;
    D -- "Retrieves from" --> C;
```

Sources:
* [platforms/runtime/common/engine/asset-manager.js]()

## Downloader

The `Downloader` component (`cc.assetManager.downloader` [cocos/asset/asset-manager/downloader.ts:147-151]()) is responsible for fetching asset files. It supports various download types and manages concurrency.

Key features of the `Downloader`:
*   **Concurrency Control**: `maxConcurrency` [cocos/asset/asset-manager/downloader.ts:161-161]() and `maxRequestsPerFrame` [cocos/asset/asset-manager/downloader.ts:168-168]() limit the number of simultaneous downloads and requests per frame, respectively. These values are often adjusted for different platforms (e.g., mini-games [platforms/minigame/common/engine/AssetManager.js:38-41]() and native platforms [platforms/native/engine/jsb-loader.js:37-44]()).
*   **Download Handlers**: It uses specific handlers for different file types, such as `downloadImage` [cocos/asset/asset-manager/downloader.ts:54-58]() for images, `downloadJson` [cocos/asset/asset-manager/downloader.ts:61-64]() for JSON, `downloadArrayBuffer` [cocos/asset/asset-manager/downloader.ts:66-69]() for binary data, `downloadCCONB` [cocos/asset/asset-manager/downloader.ts:71-92]() for CCON binary format, and `downloadText` [cocos/asset/asset-manager/downloader.ts:95-98]() for text files.
*   **Bundle Downloading**: The `downloadBundle` [cocos/asset/asset-manager/downloader.ts:100-131]() function handles fetching bundle configuration (`config.json`) and script files (`index.js`).
*   **Remote Server Address**: `remoteServerAddress` [cocos/asset/asset-manager/downloader.ts:181-183]() specifies the base URL for remote assets.

### Downloader Process

```mermaid
graph TD
    A[Request Asset URL] --> B{Is URL remote?};
    B -- Yes --> C[Check Cache];
    C -- Cached --> D[Return Cached Data];
    C -- Not Cached --> E[Download File];
    B -- No (Local) --> F[Read Local File];
    E -- "onFileProgress" --> G[Report Progress];
    E -- "onComplete" --> H[Process Downloaded Data];
    F --> H;
    H --> I[Cache File (if enabled)];
    I --> J[Return Data];
    D --> J;
```

Sources:
* [cocos/asset/asset-manager/downloader.ts:161-161]()
* [cocos/asset/asset-manager/downloader.ts:168-168]()
* [cocos/asset/asset-manager/downloader.ts:54-58]()
* [cocos/asset/asset-manager/downloader.ts:61-64]()
* [cocos/asset/asset-manager/downloader.ts:66-69]()
* [cocos/asset/asset-manager/downloader.ts:71-92]()
* [cocos/asset/asset-manager/downloader.ts:95-98]()
* [cocos/asset/asset-manager/downloader.ts:100-131]()
* [cocos/asset/asset-manager/downloader.ts:147-151]()
* [cocos/asset/asset-manager/downloader.ts:181-183]()
* [platforms/minigame/common/engine/AssetManager.js:38-41]()
* [platforms/native/engine/jsb-loader.js:37-44]()

## Parser

The `Parser` component (`cc.assetManager.parser`) is responsible for converting raw downloaded data into usable engine objects. It has various handlers for different data formats. For example, `parseArrayBuffer` [platforms/minigame/common/engine/AssetManager.js:122-124]() and `parseJson` [platforms/minigame/common/engine/AssetManager.js:129-131]() are used in mini-game environments.

### CCON Format

Cocos Engine uses its own binary serialization format called CCON (Cocos Object Notation) for efficient storage and loading of assets. The `decodeCCONBinary` [cocos/serialization/ccon.ts:10-10]() function is used to deserialize CCON binary data into JavaScript objects. This format is crucial for optimizing asset loading performance.

Sources:
* [cocos/serialization/ccon.ts:10-10]()
* [platforms/minigame/common/engine/AssetManager.js:122-124]()
* [platforms/minigame/common/engine/AssetManager.js:129-131]()

## Cache

The caching mechanism is critical for performance, especially on platforms with limited network access or storage.

### Mini-Game and Native Platform Caching

Mini-games and native platforms implement specific caching strategies using `cacheManager` [platforms/minigame/common/engine/cache-manager.js:40-40]() (for mini-games) and `jsb-cache-manager` [platforms/native/engine/jsb-cache-manager.js:1-1]() (for native).

Key aspects of caching:
*   **Cache Directory**: Assets are stored in a `cacheDir` [platforms/minigame/common/engine/cache-manager.js:42-42]() within the user data path (`getUserDataPath` [platforms/minigame/common/engine/cache-manager.js:26-26]()).
*   **Cache List**: A `cacheList.json` [platforms/minigame/common/engine/cache-manager.js:44-44]() file tracks cached assets, including their URLs, local paths, and last access times.
*   **Cache Management**: The `cacheManager` provides functions like `getCache` [platforms/minigame/common/engine/cache-manager.js:70-72](), `updateLastTime` [platforms/minigame/common/engine/cache-manager.js:93-98](), `cacheFile` [platforms/minigame/common/engine/cache-manager.js:172-186](), `removeCache` [platforms/minigame/common/engine/cache-manager.js:200-202](), and `clearCache` [platforms/minigame/common/engine/cache-manager.js:189-198]().
*   **Out of Storage Handling**: If storage runs out (`isOutOfStorage` [platforms/minigame/common/engine/cache-manager.js:29-29]()), the system can automatically clear the Least Recently Used (LRU) assets via `clearLRU` [platforms/minigame/common/engine/cache-manager.js:204-204]().
*   **Temporary Files**: `tempFiles` [platforms/minigame/common/engine/cache-manager.js:62-62]() are used for assets that are downloaded but not yet permanently cached.

### Cache Manager Flow

```mermaid
graph TD
    A[Asset Request] --> B{Is Asset in Cache?};
    B -- Yes --> C[Return Cached Asset];
    C --> D[Update Last Access Time];
    B -- No --> E[Download Asset];
    E --> F[Store in Temporary Files];
    F --> G{Cache Enabled?};
    G -- Yes --> H[Add to Cache Queue];
    H --> I[Process Cache Queue];
    I -- "Periodically" --> J[Write Cache List to Disk];
    I -- "If Out of Storage" --> K[Clear LRU Cache];
    G -- No --> L[Return Asset (no caching)];
```

Sources:
* [platforms/minigame/common/engine/cache-manager.js:26-26]()
* [platforms/minigame/common/engine/cache-manager.js:29-29]()
* [platforms/minigame/common/engine/cache-manager.js:40-40]()
* [platforms/minigame/common/engine/cache-manager.js:42-42]()
* [platforms/minigame/common/engine/cache-manager.js:44-44]()
* [platforms/minigame/common/engine/cache-manager.js:62-62]()
* [platforms/minigame/common/engine/cache-manager.js:70-72]()
* [platforms/minigame/common/engine/cache-manager.js:93-98]()
* [platforms/minigame/common/engine/cache-manager.js:172-186]()
* [platforms/minigame/common/engine/cache-manager.js:189-198]()
* [platforms/minigame/common/engine/cache-manager.js:200-202]()
* [platforms/minigame/common/engine/cache-manager.js:204-204]()
* [platforms/native/engine/jsb-cache-manager.js:1-1]()

## ReleaseManager

The `ReleaseManager` is responsible for managing the memory of loaded assets. It tracks asset references and unloads assets when they are no longer needed, preventing memory leaks. This is typically handled through reference counting.

## Built-in Resource Manager (AssetsManagerEx for Native)

For native platforms, Cocos Engine includes a C++ `AssetsManagerEx` [native/extensions/assets-manager/AssetsManagerEx.h:48-48]() class that provides robust hot-update capabilities. This manager handles downloading, verifying, and applying updates to game resources.

Key functionalities of `AssetsManagerEx`:
*   **States**: It operates through various states, including `UNINITED`, `UNCHECKED`, `DOWNLOADING_VERSION`, `MANIFEST_LOADED`, `NEED_UPDATE`, `UPDATING`, `UP_TO_DATE`, and `FAIL_TO_UPDATE` [native/extensions/assets-manager/AssetsManagerEx.h:51-67]().
*   **Manifest Files**: It uses `version.manifest` [native/extensions/assets-manager/AssetsManagerEx.cpp:46-46]() and `project.manifest` [native/extensions/assets-manager/AssetsManagerEx.cpp:48-48]() files to compare local and remote asset versions. The `Manifest` [native/extensions/assets-manager/Manifest.h:60-60]() class parses these JSON files.
*   **Download Units**: Assets to be downloaded are represented as `DownloadUnit` [native/extensions/assets-manager/Manifest.h:43-47]() structs, containing `srcUrl`, `storagePath`, `customId`, and `size`.
*   **Version Comparison**: It can compare versions using a custom `VersionCompareHandle` [native/extensions/assets-manager/AssetsManagerEx.h:72-72]() function.
*   **Update Process**: The `checkUpdate` [native/extensions/assets-manager/AssetsManagerEx.h:88-92]() and `update` [native/extensions/assets-manager/AssetsManagerEx.h:100-101]() methods initiate and manage the update process.
*   **Error Handling**: It includes mechanisms to handle download errors and resume interrupted updates.

### AssetsManagerEx State Machine

```mermaid
stateDiagram-v2
    direction LR
    [*] --> UNINITED
    UNINITED --> UNCHECKED: init()
    UNCHECKED --> PREDOWNLOAD_VERSION: checkUpdate()
    PREDOWNLOAD_VERSION --> DOWNLOADING_VERSION: download version manifest
    DOWNLOADING_VERSION --> VERSION_LOADED: version manifest downloaded
    VERSION_LOADED --> PREDOWNLOAD_MANIFEST: checkUpdate()
    PREDOWNLOAD_MANIFEST --> DOWNLOADING_MANIFEST: download project manifest
    DOWNLOADING_MANIFEST --> MANIFEST_LOADED: project manifest downloaded
    MANIFEST_LOADED --> NEED_UPDATE: compare versions
    NEED_UPDATE --> PREPARE_UPDATING: update()
    PREPARE_UPDATING --> READY_TO_UPDATE: prepare download units
    READY_TO_UPDATE --> UPDATING: start downloading assets
    UPDATING --> UNZIPPING: all assets downloaded
    UNZIPPING --> UP_TO_DATE: assets unzipped
    UPDATING --> FAIL_TO_UPDATE: download error
    UNZIPPING --> FAIL_TO_UPDATE: unzip error
    FAIL_TO_UPDATE --> READY_TO_UPDATE: downloadFailedAssets()
    UP_TO_DATE --> [*]
    FAIL_TO_UPDATE --> [*]
```

Sources:
* [native/extensions/assets-manager/AssetsManagerEx.cpp:46-46]()
* [native/extensions/assets-manager/AssetsManagerEx.cpp:48-48]()
* [native/extensions/assets-manager/AssetsManagerEx.h:48-48]()
* [native/extensions/assets-manager/AssetsManagerEx.h:51-67]()
* [native/extensions/assets-manager/AssetsManagerEx.h:72-72]()
* [native/extensions/assets-manager/AssetsManagerEx.h:88-92]()
* [native/extensions/assets-manager/AssetsManagerEx.h:100-101]()
* [native/extensions/assets-manager/Manifest.h:43-47]()
* [native/extensions/assets-manager/Manifest.h:60-60]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/gfx/base/define.ts
- cocos/gfx/device-manager.ts
- cocos/gfx/webgl2/webgl2-primary-command-buffer.ts
- cocos/gfx/webgpu/webgpu-command-buffer.ts
- cocos/gfx/webgpu/webgpu-commands.ts
- cocos/gfx/webgpu/webgpu-descriptor-set.ts
- cocos/gfx/webgpu/webgpu-device.ts
- cocos/gfx/webgpu/webgpu-gpu-objects.ts
- cocos/gfx/webgpu/webgpu-input-assembler.ts
- cocos/gfx/webgpu/webgpu-pipeline-state.ts
- cocos/gfx/webgpu/webgpu-render-pass.ts
- cocos/gfx/webgpu/webgpu-texture.ts
- cocos/render-scene/scene/spot-light.ts
- cocos/rendering/pipeline-ubo.ts
- cocos/rendering/render-additive-light-queue.ts
- editor/assets/chunks/builtin/uniforms/cc-forward-light.chunk
- editor/assets/chunks/builtin/uniforms/cc-global.chunk
- editor/assets/chunks/common/lighting/attenuation.chunk
- editor/assets/chunks/common/lighting/attenuation.chunk.meta
- editor/assets/chunks/legacy/lighting.chunk
- editor/assets/chunks/legacy/shading-cluster-additive.chunk
- editor/assets/chunks/legacy/shading-standard-additive.chunk
- editor/assets/chunks/legacy/shading-toon.chunk
- editor/assets/chunks/lighting-models/model-functions/toon.chunk
- editor/assets/effects/pipeline/cluster-culling.effect
- native/cocos/renderer/pipeline/custom/NativeBuiltinUtils.cpp
- native/cocos/renderer/pipeline/custom/NativeBuiltinUtils.h
- native/cocos/renderer/pipeline/custom/NativeSetter.cpp
- native/cocos/scene/SphereLight.h
- native/cocos/scene/SpotLight.h
- native/tools/gfx-define-generator/generate.js

</details>



The Cocos Creator Rendering System transforms scene data into rendered images. It supports forward rendering, deferred rendering, and a programmable custom render pipeline built on a data-driven `RenderGraph`. All rendering backends are unified through the Graphics Abstraction Layer (GFX), which targets Vulkan, OpenGL ES 2/3, WebGL/WebGL2, WebGPU, and Metal. The system also includes dedicated subsystems for terrain, particles, and skeletal animation.

This page gives an architectural overview of the complete rendering system. Detailed documentation is split across child pages:

| Page | Subsystem | Key Classes |
|------|-----------|-------------|
| [3.1] | Graphics Abstraction Layer (GFX) | `Device`, `Buffer`, `Texture`, `CommandBuffer`, `Shader`, `RenderPass` |
| [3.2] | Forward and Deferred Pipelines | `ForwardPipeline`, `DeferredPipeline`, `RenderFlow`, `RenderStage`, `PipelineUBO` |
| [3.3] | Custom Render Pipelines | `WebPipeline`, `NativePipeline`, `RenderGraph`, `LayoutGraph`, `Executor`, `Compiler` |
| [3.4] | Scene and Model Rendering | `Model`, `SubModel`, `Pass`, `ProgramLib`, instanced/batched queues |
| [3.5] | Terrain Rendering | `Terrain`, `TerrainBlock`, `TerrainLod`, weight map blending |
| [3.6] | Particle System | `ParticleSystem`, CPU/GPU renderer paths, overtime animators, trail rendering |

## System Overview

The rendering system provides two generations of pipeline:

- **Classical pipeline** (`ForwardPipeline` / `DeferredPipeline`): A fixed hierarchy of `RenderPipeline` → `RenderFlow` → `RenderStage` objects. See page [3.2].
- **Custom pipeline** (`WebPipeline` / `NativePipeline`): A data-driven `RenderGraph` DAG built per-frame by user code, then compiled and executed. See page [3.3].

Both generations issue GPU commands through the GFX `Device` abstraction (page [3.1]).

### Diagram: Rendering System Dependency Overview

```mermaid
graph LR
    FP["ForwardPipeline"] --> Dev["Device (gfx/base/device)"]
    DP["DeferredPipeline"] --> Dev
    WP["WebPipeline"] --> Dev
    NP["NativePipeline"] --> Dev
    Dev --> WGL["WebGLDevice"]
    Dev --> WGL2["WebGL2Device"]
    Dev --> WGPU["WebGPUDevice"]
    Dev --> VK["CCVKDevice (Vulkan)"]
    Dev --> GLES3["GLES3Device"]
    Dev --> GLES2["GLES2Device"]
```

Sources:
- [cocos/gfx/webgl/webgl-device.ts:90-258]()
- [cocos/gfx/webgl2/webgl2-device.ts:1-80]()
- [cocos/gfx/webgpu/webgpu-device.ts:98-104]()
- [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:79-98]()
- [native/cocos/renderer/gfx-gles3/GLES3Device.cpp:1-60]()
- [native/cocos/renderer/gfx-gles2/GLES2Device.cpp:1-60]()

### Diagram: Rendering System Code Entities

```mermaid
classDiagram
    class "RenderPipeline" {
        +RenderFlow* _flows
        +void render(const vector<Camera*>&)
        +void activate()
    }
    class "ForwardPipeline" {
        +ShadowFlow* _shadowFlow
        +ReflectionProbeFlow* _reflectionProbeFlow
        +ForwardFlow* _forwardFlow
    }
    class "DeferredPipeline" {
        +ShadowFlow* _shadowFlow
        +MainFlow* _mainFlow
    }
    class "RenderFlow" {
        +vector<RenderStage*> _stages
        +void render(Camera*)
    }
    class "RenderStage" {
        +void render(Camera*)
    }

    RenderPipeline <|-- ForwardPipeline
    RenderPipeline <|-- DeferredPipeline
    RenderPipeline "1" o-- "*" RenderFlow
    RenderFlow "1" o-- "*" RenderStage
    ForwardPipeline o-- ShadowFlow
    ForwardPipeline o-- ReflectionProbeFlow
    ForwardPipeline o-- ForwardFlow
    DeferredPipeline o-- ShadowFlow
    DeferredPipeline o-- MainFlow
    MainFlow o-- GbufferStage
    MainFlow o-- LightingStage
    MainFlow o-- TransparentStage
```

Sources:
- [native/cocos/renderer/pipeline/RenderPipeline.h:62-207]()
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.h:38-64]()
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.h:42-84]()

## Rendering Pipeline Execution Flow

The rendering pipeline transforms scene data into a final image by executing a series of well-defined steps. The process is driven by the `RenderPipeline::render()` method, which coordinates flows, stages, and command buffer recording.

### Diagram: High-Level Pipeline Execution

```mermaid
sequenceDiagram
    participant "Application"
    participant "RenderPipeline"
    participant "RenderFlow"
    participant "RenderStage"
    participant "CommandBuffer"

    "Application"->>"RenderPipeline": render(cameras)
    "RenderPipeline"->>"RenderPipeline": updateMultiCameraUBO()
    "RenderPipeline"->>"RenderPipeline": updateGlobalUBO()

    loop "For each camera"
        "RenderPipeline"->>"RenderPipeline": sceneCulling(camera)
        "RenderPipeline"->>"RenderPipeline": validPunctualLightsCulling(camera)
        loop "For each RenderFlow"
            "RenderPipeline"->>"RenderFlow": render(camera)
            loop "For each RenderStage"
                "RenderFlow"->>"RenderStage": render(camera)
                "RenderStage"->>"RenderStage": dispenseRenderObject2Queues()
                "RenderStage"->>"CommandBuffer": record render commands
            end
        end
        "RenderPipeline"->>"RenderPipeline": frameGraph.compile()
        "RenderPipeline"->>"RenderPipeline": frameGraph.execute()
        "RenderPipeline"->>"RenderPipeline": frameGraph.reset()
        "RenderPipeline"->>"RenderPipeline": incCameraUBOOffset()
    end
    "RenderPipeline"->>"CommandBuffer": end()
    "RenderPipeline"->>"CommandBuffer": submit()
```

Sources:
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:97-145]()
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:106-156]()
- [native/cocos/renderer/pipeline/RenderPipeline.cpp:104-112]()

## Uniform Buffer Organization

The rendering system uses Uniform Buffer Objects (UBOs) to efficiently transfer frequently-updated data to shaders. UBOs are categorized by their update frequency and purpose.

| UBO Type         | Purpose                  | Update Frequency      | Key Contents                        |
|------------------|-------------------------|----------------------|-------------------------------------|
| Global UBO       | Engine-wide constants   | Once per frame       | Time, screen size, debug flags      |
| Camera UBO       | Per-camera data         | Once per camera      | View/projection matrices, position  |
| Shadow UBO       | Shadow mapping data     | When shadows change  | Light matrices, shadow params       |
| Local UBO        | Per-object data         | For each model       | World matrix, material params       |
| Forward Light UBO| Light properties        | When lights change   | Light position, color, direction    |

### Diagram: UBO Code Entities

```mermaid
classDiagram
    class "UBOGlobal" {
        +TIME_OFFSET
        +SCREEN_SIZE_OFFSET
        +NATIVE_SIZE_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
    class "UBOCamera" {
        +MAT_VIEW_OFFSET
        +MAT_PROJ_OFFSET
        +CAMERA_POS_OFFSET
        +EXPOSURE_OFFSET
        +MAIN_LIT_DIR_OFFSET
        +MAIN_LIT_COLOR_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
    class "UBOShadow" {
        +MAT_LIGHT_VIEW_OFFSET
        +MAT_LIGHT_VIEW_PROJ_OFFSET
        +SHADOW_COLOR_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
    class "UBOForwardLight" {
        +LIGHT_POS_OFFSET
        +LIGHT_COLOR_OFFSET
        +LIGHT_SIZE_RANGE_ANGLE_OFFSET
        +LIGHT_DIR_OFFSET
        +COUNT
        +SIZE
        +BINDING
    }
```

Sources:
- [cocos/rendering/pipeline-ubo.ts:25-30]()
- [editor/assets/chunks/builtin/uniforms/cc-global.chunk:6-36]()
- [cocos/rendering/define.ts:25-30]()

## Forward Rendering Pipeline

The Forward Rendering Pipeline renders scene objects with lighting calculated directly during the object's rendering pass. This approach is simpler and can be more efficient for scenes with fewer lights.

```mermaid
graph TD
    subgraph "Forward Pipeline Stages"
        ForwardRender["ForwardPipeline::render()"] --> ShadowFlow["ShadowFlow"]
        ForwardRender --> ReflectionFlow["ReflectionProbeFlow"]
        ForwardRender --> FwdFlow["ForwardFlow"]
        
        ShadowFlow --> ShadowStage["ShadowStage"]
        ShadowStage --> ShadowMapQueue["ShadowMapBatchedQueue"]
        
        FwdFlow --> ForwardStage["ForwardStage"]
        ForwardStage --> RenderQueues["dispenseRenderObject2Queues()"]
        RenderQueues --> OpaqueQueue["RenderQueue (Opaque)"]
        RenderQueues --> InstancedQueue["RenderInstancedQueue"]
        RenderQueues --> AdditiveLightQueue["RenderAdditiveLightQueue"]
        RenderQueues --> ShadowQueue["PlanarShadowQueue"]
        RenderQueues --> TransparentQueue["RenderQueue (Transparent)"]
        ForwardStage --> UIPhase["UIPhase"]
    end
```

The key components in the forward pipeline include:

1. **ShadowFlow**: Handles shadow generation for all light types
2. **ReflectionProbeFlow**: Updates environment reflection probes
3. **ForwardFlow**: Main rendering flow that processes scene objects
4. **RenderAdditiveLightQueue**: Processes additional lights affecting objects
5. **PlanarShadowQueue**: Handles simple projected shadows on flat surfaces

Sources:
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:53-96]()
- [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:86-280]()
- [cocos/rendering/render-additive-light-queue.ts:117-150]()

### Forward Lighting Process

The Forward Lighting process handles multiple lights affecting objects by:

1. First drawing objects with the main directional light
2. Then using `RenderAdditiveLightQueue` to handle additional lights:
   - Gathers lights that affect each object
   - Updates light UBOs with position, color, range, etc.
   - Renders objects again, accumulating light contributions

```mermaid
graph TD
    subgraph "Additive Light Processing"
        Start["gatherLightPasses()"] --> ValidLights["Get validPunctualLights"]
        ValidLights --> UpdateUBO["updateUBOs()"]
        UpdateUBO --> UpdateDescriptors["updateLightDescriptorSet()"]
        UpdateDescriptors --> ProcessObjects["Process renderObjects"]
        
        ProcessObjects --> ObjectLoop["For each object"]
        ObjectLoop --> LightCulling["lightCulling()"]
        LightCulling --> ValidLights?["Any lights affect object?"]
        
        ValidLights? -- Yes --> AddRenderQueue["addRenderQueue()"]
        ValidLights? -- No --> NextObject["Next object"]
        
        AddRenderQueue --> BatchingCheck["Check batchingScheme"]
        BatchingCheck -- Instancing --> AddInstancedBuffer["Add to instancedQueue"]
        BatchingCheck -- None --> AddLightPass["Add to lightPasses"]
    end
```

Sources:
- [cocos/rendering/render-additive-light-queue.ts:152-165]()
- [cocos/rendering/render-additive-light-queue.ts:200-240]()

## Deferred Rendering Pipeline

The Deferred Rendering Pipeline separates geometry and lighting calculations into different passes. This approach can be more efficient for scenes with many lights.

```mermaid
graph TD
    subgraph "Deferred Pipeline Stages"
        DeferredRender["DeferredPipeline::render()"] --> ShadowFlow["ShadowFlow"]
        DeferredRender --> MainFlow["MainFlow"]
        
        ShadowFlow --> ShadowStage["ShadowStage"]
        ShadowStage --> ShadowMapQueue["ShadowMapBatchedQueue"]
        
        MainFlow --> GBufferStage["GbufferStage"]
        MainFlow --> LightingStage["LightingStage"]
        MainFlow --> TransparentStage["TransparentStage"]
        
        GBufferStage --> GBuffers["Render to G-Buffers"]
        GBuffers --> Albedo["AlbedoBuffer"]
        GBuffers --> Normal["NormalBuffer"]
        GBuffers --> Emissive["EmissiveBuffer"]
        GBuffers --> Depth["DepthBuffer"]
        
        Albedo --> LightCalc["Lighting Calculations"]
        Normal --> LightCalc
        Emissive --> LightCalc
        Depth --> LightCalc
        
        LightCalc --> FinalColor["Final Color Buffer"]
    end
```

The key components of deferred rendering include:

1. **GbufferStage**: Renders scene geometry data to multiple render targets
2. **LightingStage**: Applies lighting to the G-buffer data
3. **ClusterLightCulling**: Optional optimization for many lights
4. **TransparentStage**: Handles transparent objects using forward rendering

Sources:
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:58-218]()
- [native/cocos/renderer/pipeline/deferred/GbufferStage.cpp:46-235]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:44-503]()

### Deferred Lighting Process

The Lighting Stage in deferred rendering:

1. Gathers and organizes all scene lights
2. Optionally uses cluster-based culling to optimize light assignment
3. Creates a full-screen lighting pass that applies all lights to the G-buffer data
4. Outputs the final lit scene to be composited with transparent objects

```mermaid
graph TD
    subgraph "Deferred Lighting Process"
        LightingStage["LightingStage::render()"] --> IsCluster["isClusterEnabled?"]
        
        IsCluster -- No --> GatherLights["gatherLights()"]
        IsCluster -- Yes --> ClusterCull["clusterLightCulling()"]
        
        GatherLights --> SetupLightingPass["Setup Lighting Pass"]
        ClusterCull --> SetupLightingPass
        
        SetupLightingPass --> ReadGBuffers["Read G-Buffers"]
        ReadGBuffers --> BindLightBuffer["Bind Light Buffers"]
        BindLightBuffer --> RenderFullscreen["Render Fullscreen Quad"]
        RenderFullscreen --> OutputColor["Output to Color Buffer"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:115-352]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:432-537]()

## Shadow System

The Shadow System supports multiple shadow rendering techniques:

1. **Shadow Maps**: Traditional depth-based shadows
2. **Cascaded Shadow Maps (CSM)**: Multi-resolution shadow maps for directional lights
3. **Planar Shadows**: Simple projected shadows for flat surfaces

```mermaid
graph TD
    subgraph "Shadow System Architecture"
        ShadowFlow["ShadowFlow"] --> ShadowStage["ShadowStage"]
        
        ShadowStage --> ShadowMapQueue["ShadowMapBatchedQueue"]
        ShadowStage --> PlanarShadowQueue["PlanarShadowQueue"]
        
        ShadowFlow --> LightCollecting["lightCollecting()"]
        LightCollecting --> DirectionalLight["Directional Light"]
        LightCollecting --> SpotLight["Spot Light"]
        
        DirectionalLight --> CSMCheck["isShadowFixedArea?"]
        CSMCheck -- Yes --> FixedArea["Fixed Area Shadow"]
        CSMCheck -- No --> CSMLayers["CSM Layers"]
        
        SpotLight --> SpotShadowMap["Spot Shadow Map"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp:44-362]()
- [native/cocos/renderer/pipeline/shadow/ShadowStage.cpp:44-178]()
- [native/cocos/renderer/pipeline/ShadowMapBatchedQueue.cpp:44-168]()
- [native/cocos/renderer/pipeline/PlanarShadowQueue.cpp:42-166]()

### Cascaded Shadow Maps

Cascaded Shadow Maps divide the camera frustum into multiple segments (or cascades), each with its own shadow map. This provides higher resolution shadows near the camera and lower resolution in the distance.

```mermaid
graph TD
    subgraph "CSM System"
        CSMLayers["CSMLayers"] --> Layer1["Layer 0 (Near)"]
        CSMLayers --> Layer2["Layer 1"]
        CSMLayers --> Layer3["Layer 2"]
        CSMLayers --> Layer4["Layer 3 (Far)"]
        
        Layer1 --> SplitNear1["splitNear"]
        Layer1 --> SplitFar1["splitFar"]
        Layer1 --> Atlas1["csmAtlas region"]
        
        Layer2 --> SplitNear2["splitNear"]
        Layer2 --> SplitFar2["splitFar"]
        Layer2 --> Atlas2["csmAtlas region"]
        
        ShadowFlow --> RenderCSM["renderStage()"]
        RenderCSM --> ProcessLevel["Process each CSM level"]
        ProcessLevel --> UpdateShadowUBO["updateShadowUBOLight()"]
        UpdateShadowUBO --> RenderShadowMap["render shadow map"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp:136-144]()
- [cocos/rendering/pipeline-ubo.ts:262-299]()

## Lighting System

The lighting system supports multiple light types with different properties:

| Light Type | Description | Key Properties |
|------------|-------------|---------------|
| Directional | Sun-like parallel light | Direction, illuminance, CSM level |
| Spot | Cone-shaped light | Position, direction, range, spotAngle |
| Point | Omnidirectional light | Position, range, luminance |
| Sphere | Area light with size | Position, size, range, luminance |
| Ranged Directional | Limited area directional | Position, direction, scale |

```mermaid
graph TD
    subgraph "Light Culling Process"
        LightCulling["lightCulling()"] --> For["For each light"]
        For --> LightType["Check light type"]
        
        LightType -- Sphere --> SphereTest["cullSphereLight()"]
        LightType -- Spot --> SpotTest["cullSpotLight()"]
        LightType -- Point --> PointTest["cullPointLight()"]
        LightType -- RangedDir --> RangedTest["cullRangedDirLight()"]
        
        SphereTest --> AABBCheck["model.worldBounds.aabbAabb(light.AABB)"]
        SpotTest --> AABBFrustum["model.worldBounds.aabbFrustum(light.frustum)"]
        PointTest --> PointAABB["model.worldBounds.aabbAabb(light.AABB)"]
        RangedTest --> RangedAABB["model.worldBounds.aabbAabb(rangedBox)"]
        
        AABBCheck -- Passed --> AddLight["Add light to affectedLights"]
        AABBFrustum -- Passed --> AddLight
        PointAABB -- Passed --> AddLight
        RangedAABB -- Passed --> AddLight
    end
```

Sources:
- [cocos/rendering/render-additive-light-queue.ts:69-87]()
- [cocos/rendering/render-additive-light-queue.ts:508-533]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:115-351]()

## Frame Graph System

The Frame Graph is a core part of the rendering system that manages render passes, resource dependencies, and transitions. It models the rendering process as a directed acyclic graph (DAG), where nodes represent render passes and edges represent resource dependencies.

### Diagram: Frame Graph Example

```mermaid
graph TD
    subgraph "FrameGraph"
        "ShadowPass[ShadowPass]" --> "ShadowMap[ShadowMap Texture]"
        "GBufferPass[GBufferPass]" --> "AlbedoTex[AlbedoTexture]"
        "GBufferPass" --> "NormalTex[NormalTexture]"
        "GBufferPass" --> "EmissiveTex[EmissiveTexture]"
        "GBufferPass" --> "DepthTex[DepthTexture]"
        "ShadowMap" --> "LightingPass[LightingPass]"
        "AlbedoTex" --> "LightingPass"
        "NormalTex" --> "LightingPass"
        "EmissiveTex" --> "LightingPass"
        "DepthTex" --> "LightingPass"
        "LightingPass" --> "ColorTex[ColorTexture]"
        "ColorTex" --> "TransparentPass[TransparentPass]"
        "DepthTex" --> "TransparentPass"
        "TransparentPass" --> "FinalColor[FinalColorTexture]"
        "FinalColor" --> "PostProcessPass[PostProcessPass]"
        "PostProcessPass" --> "OutputTex[SwapchainTexture]"
    end
```

Frame Graph phases:
- **Setup**: Define resources and render targets
- **Compile**: Analyze dependencies and optimize execution order
- **Execute**: Run render passes in dependency order

Sources:
- [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:156-279]()
- [native/cocos/renderer/pipeline/deferred/GbufferStage.cpp:104-235]()
- [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:432-537]()

## Optimizations

The rendering system implements several optimization techniques:

1. **Frustum Culling**: Skip rendering objects outside the camera view
2. **Light Culling**: Determine which lights affect which objects
3. **Instancing**: Batch similar objects to reduce draw calls
4. **Occlusion Culling**: Skip objects that are occluded by others
5. **Clustered Light Culling**: Divide the view frustum into 3D grid cells for efficient light assignment

```mermaid
graph TD
    subgraph "Rendering Optimizations"
        SceneCulling["sceneCulling()"] --> FrustumCull["Frustum Culling"]
        SceneCulling --> LOD["Level of Detail"]
        SceneCulling --> Visibility["Visibility Check"]
        
        LightCulling["lightCulling()"] --> RangeCull["Range-based Culling"]
        LightCulling --> ShadowCull["Shadow Culling"]
        
        Batching["Batching"] --> Instancing["Instancing"]
        Batching --> StaticBatching["Static Batching"]
        
        ClusterCulling["ClusterLightCulling"] --> Grid3D["3D Grid of View Frustum"]
        Grid3D --> AssignLights["Assign Lights to Clusters"]
    end
```

Sources:
- [native/cocos/renderer/pipeline/RenderPipeline.cpp:329-351]()
- [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:93-134]()
- [cocos/rendering/render-additive-light-queue.ts:69-87]()

## Conclusions

The Cocos Creator Rendering System provides a flexible architecture for implementing both forward and deferred rendering approaches. The system is designed around a pipeline of rendering flows and stages, with support for advanced features like shadow mapping, various light types, and optimizations for performance.

Developers can choose between the simpler forward rendering approach or the more complex but potentially more efficient deferred rendering approach based on their specific needs and target platforms.

Sources:
- [native/cocos/renderer/pipeline/RenderPipeline.h:62-207]()
- [native/cocos/renderer/pipeline/forward/ForwardPipeline.h:38-64]()
- [native/cocos/renderer/pipeline/deferred/DeferredPipeline.h:42-84]()

---

# Page: Graphics Abstraction Layer (GFX)

# Graphics Abstraction Layer (GFX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/gfx/base/buffer.ts
- cocos/gfx/base/define.ts
- cocos/gfx/base/descriptor-set-layout.ts
- cocos/gfx/base/framebuffer.ts
- cocos/gfx/base/input-assembler.ts
- cocos/gfx/base/pipeline-layout.ts
- cocos/gfx/base/queue.ts
- cocos/gfx/base/render-pass.ts
- cocos/gfx/base/states/buffer-barrier.ts
- cocos/gfx/base/states/general-barrier.ts
- cocos/gfx/base/states/texture-barrier.ts
- cocos/gfx/base/texture.ts
- cocos/gfx/device-manager.ts
- cocos/gfx/empty/empty-texture.ts
- cocos/gfx/webgl/webgl-buffer.ts
- cocos/gfx/webgl/webgl-command-buffer.ts
- cocos/gfx/webgl/webgl-commands.ts
- cocos/gfx/webgl/webgl-device.ts
- cocos/gfx/webgl/webgl-framebuffer.ts
- cocos/gfx/webgl/webgl-gpu-objects.ts
- cocos/gfx/webgl/webgl-input-assembler.ts
- cocos/gfx/webgl/webgl-pipeline-layout.ts
- cocos/gfx/webgl/webgl-pipeline-state.ts
- cocos/gfx/webgl/webgl-render-pass.ts
- cocos/gfx/webgl/webgl-shader.ts
- cocos/gfx/webgl/webgl-state-cache.ts
- cocos/gfx/webgl/webgl-texture.ts
- cocos/gfx/webgl2/webgl2-buffer.ts
- cocos/gfx/webgl2/webgl2-command-buffer.ts
- cocos/gfx/webgl2/webgl2-commands.ts
- cocos/gfx/webgl2/webgl2-device.ts
- cocos/gfx/webgl2/webgl2-framebuffer.ts
- cocos/gfx/webgl2/webgl2-gpu-objects.ts
- cocos/gfx/webgl2/webgl2-primary-command-buffer.ts
- cocos/gfx/webgl2/webgl2-state-cache.ts
- cocos/gfx/webgl2/webgl2-texture.ts
- cocos/gfx/webgpu/webgpu-command-buffer.ts
- cocos/gfx/webgpu/webgpu-commands.ts
- cocos/gfx/webgpu/webgpu-descriptor-set.ts
- cocos/gfx/webgpu/webgpu-device.ts
- cocos/gfx/webgpu/webgpu-gpu-objects.ts
- cocos/gfx/webgpu/webgpu-input-assembler.ts
- cocos/gfx/webgpu/webgpu-pipeline-state.ts
- cocos/gfx/webgpu/webgpu-render-pass.ts
- cocos/gfx/webgpu/webgpu-texture.ts
- native/cocos/renderer/GFXDeviceManager.h
- native/cocos/renderer/frame-graph/DevicePass.cpp
- native/cocos/renderer/frame-graph/DevicePassResourceTable.h
- native/cocos/renderer/frame-graph/FrameGraph.cpp
- native/cocos/renderer/frame-graph/FrameGraph.h
- native/cocos/renderer/frame-graph/PassNodeBuilder.h
- native/cocos/renderer/frame-graph/Resource.h
- native/cocos/renderer/frame-graph/ResourceAllocator.h
- native/cocos/renderer/frame-graph/ResourceEntry.h
- native/cocos/renderer/gfx-agent/DeviceAgent.cpp
- native/cocos/renderer/gfx-agent/DeviceAgent.h
- native/cocos/renderer/gfx-agent/TextureAgent.h
- native/cocos/renderer/gfx-base/GFXBuffer.cpp
- native/cocos/renderer/gfx-base/GFXBuffer.h
- native/cocos/renderer/gfx-base/GFXDef.cpp
- native/cocos/renderer/gfx-base/GFXDef.h
- native/cocos/renderer/gfx-base/GFXDevice.cpp
- native/cocos/renderer/gfx-base/GFXDevice.h
- native/cocos/renderer/gfx-base/GFXFramebuffer.cpp
- native/cocos/renderer/gfx-base/GFXFramebuffer.h
- native/cocos/renderer/gfx-base/GFXRenderPass.cpp
- native/cocos/renderer/gfx-base/GFXRenderPass.h
- native/cocos/renderer/gfx-base/GFXShader.cpp
- native/cocos/renderer/gfx-base/GFXShader.h
- native/cocos/renderer/gfx-base/GFXTexture.cpp
- native/cocos/renderer/gfx-base/GFXTexture.h
- native/cocos/renderer/gfx-gles2/GLES2Texture.h
- native/cocos/renderer/gfx-gles3/GLES3Swapchain.h
- native/cocos/renderer/gfx-gles3/GLES3Texture.h
- native/cocos/renderer/gfx-validator/DeviceValidator.cpp
- native/cocos/renderer/gfx-validator/DeviceValidator.h
- native/cocos/renderer/gfx-validator/TextureValidator.h
- native/cocos/renderer/gfx-vulkan/VKGPUContext.cpp
- native/cocos/renderer/gfx-vulkan/VKSwapchain.cpp
- native/cocos/renderer/gfx-vulkan/VKSwapchain.h
- native/cocos/renderer/gfx-vulkan/states/VKGeneralBarrier.h
- native/cocos/renderer/gfx-vulkan/states/VKTextureBarrier.cpp
- native/cocos/renderer/gfx-vulkan/states/VKTextureBarrier.h
- native/tools/gfx-define-generator/generate.js

</details>



The Graphics Abstraction Layer (GFX) is the cross-platform graphics API abstraction in the Cocos Creator engine. It provides a unified set of interfaces and data structures for rendering, resource management, and GPU command submission, regardless of the underlying graphics backend (WebGL, WebGL2, Metal, Vulkan, GLES3, GLES2).

The GFX layer enables the engine's rendering system to target multiple platforms and graphics APIs with a single codebase, while still allowing for backend-specific optimizations and feature detection.

For details on how the GFX layer is used in the rendering pipeline, see page [3.2]().

---

## System Context in Engine Architecture

The GFX layer is positioned between the engine's high-level rendering systems (such as the render pipeline and scene graph) and the platform-specific graphics APIs. It exposes a consistent API to the rest of the engine, while delegating actual GPU work to backend-specific implementations.

**Diagram: GFX Layer in Engine Architecture**

```mermaid
graph TD
    subgraph "Engine Runtime Core"
        A["Game/Director"] --> B["Scene Graph"]
        B --> C["Root System"]
        C --> D["Render Pipeline"]
    end

    D --> E["GFX Core (Abstraction Layer)"]

    subgraph "GFX Core (Abstraction Layer)"
        E --> F1["Device"]
        E --> F2["CommandBuffer"]
        E --> F3["RenderPass"]
        E --> F4["Resources (Buffer, Texture, Shader, etc.)"]
    end

    F1 --> G1["WebGLDevice"]
    F1 --> G2["WebGL2Device"]
    F1 --> G3["CCVKDevice"]
    F1 --> G4["GLES3Device"]
    F1 --> G5["GLES2Device"]
    F1 --> G6["CCMTLDevice"]

    G1 --> H1["WebGL API"]
    G2 --> H2["WebGL2 API"]
    G3 --> H3["Vulkan API"]
    G4 --> H4["OpenGL ES 3 API"]
    G5 --> H5["OpenGL ES 2 API"]
    G6 --> H6["Metal API"]
```

Sources:
- [cocos/gfx/webgl/webgl-device.ts]()
- [cocos/gfx/webgl2/webgl2-device.ts]()
- [native/cocos/renderer/GFXDeviceManager.h:39-57]()

## Core GFX Components and Code Entities

The GFX layer is composed of several core abstractions, each with backend-specific implementations. These abstractions are exposed as TypeScript classes (for web) and C++ classes (for native).

**Diagram: GFX Core Class Hierarchy and Backend Implementations**

```mermaid
classDiagram
    class Device {
        +initialize(DeviceInfo): boolean
        +destroy(): void
        +createCommandBuffer(): CommandBuffer
        +createBuffer(): Buffer
        +createTexture(): Texture
        +createShader(): Shader
        +createRenderPass(): RenderPass
        +createFramebuffer(): Framebuffer
        +createDescriptorSet(): DescriptorSet
        +createPipelineState(): PipelineState
        +createQueue(): Queue
    }
    Device <|-- WebGLDevice
    Device <|-- WebGL2Device
    Device <|-- CCVKDevice
    Device <|-- GLES3Device
    Device <|-- GLES2Device

    class CommandBuffer {
        +begin(): void
        +end(): void
        +beginRenderPass(): void
        +endRenderPass(): void
        +bindPipelineState(): void
        +bindDescriptorSet(): void
        +bindInputAssembler(): void
        +draw(): void
        +updateBuffer(): void
        +copyBuffersToTexture(): void
    }
    CommandBuffer <|-- WebGLCommandBuffer
    CommandBuffer <|-- WebGL2CommandBuffer
    CommandBuffer <|-- CCVKCommandBuffer
    CommandBuffer <|-- GLES3CommandBuffer
    CommandBuffer <|-- GLES2CommandBuffer

    class Buffer
    class Texture
    class Shader
    class Sampler
    class RenderPass
    class Framebuffer
    class PipelineState
    class DescriptorSet

    Device "1" o-- "*" CommandBuffer
    Device "1" o-- "*" Buffer
    Device "1" o-- "*" Texture
    Device "1" o-- "*" Shader
    Device "1" o-- "*" RenderPass
    Device "1" o-- "*" Framebuffer
    Device "1" o-- "*" PipelineState
    Device "1" o-- "*" DescriptorSet
```

Sources:
- [cocos/gfx/webgl/webgl-device.ts:90-615]()
- [cocos/gfx/webgl2/webgl2-device.ts:87-246]()
- [native/cocos/renderer/gfx-base/GFXDevice.h:52-91]()
- [cocos/gfx/webgl/webgl-command-buffer.ts]()
- [cocos/gfx/webgl2/webgl2-command-buffer.ts]()

---

### GFX Resource Types

The GFX layer manages several resource types, each with a unified interface and backend-specific implementation:

| Resource Type | Purpose | Example Backend Class |
|---------------|---------|----------------------|
| Buffer        | Vertex, index, uniform, storage data | `WebGLBuffer`, `WebGL2Buffer` |
| Texture       | 2D, cube, 3D, array textures        | `WebGLTexture`, `WebGL2Texture` |
| Shader        | GPU programs                        | `WebGLShader`, `WebGL2Shader` |
| Sampler       | Texture sampling state              | `WebGLSampler`, `WebGL2Sampler` |
| RenderPass    | Render pass configuration           | `WebGLRenderPass`, `WebGL2RenderPass` |
| Framebuffer   | Render targets                      | `WebGLFramebuffer`, `WebGL2Framebuffer` |
| PipelineState | Complete pipeline state             | `WebGLPipelineState`, `WebGL2PipelineState` |
| DescriptorSet | Resource bindings                   | `WebGLDescriptorSet`, `WebGL2DescriptorSet` |

**Diagram: GFX Resource Types and Their Roles**

```mermaid
graph TD
    subgraph "GFX Resources"
        A["Buffer"] --> A1["Vertex Buffer"]
        A --> A2["Index Buffer"]
        A --> A3["Uniform Buffer"]
        A --> A4["Storage Buffer"]
        B["Texture"] --> B1["2D Texture"]
        B --> B2["Cube Texture"]
        B --> B3["3D Texture"]
        C["Shader"]
        D["Sampler"]
    end
```

Sources:
- [cocos/gfx/webgl/webgl-buffer.ts]()
- [cocos/gfx/webgl/webgl-texture.ts]()
- [cocos/gfx/webgl/webgl-gpu-objects.ts]()
- [cocos/gfx/webgl2/webgl2-gpu-objects.ts]()

## Format Conversion and Feature Detection

A key responsibility of the GFX layer is to translate between the engine's unified format enums and the native formats required by each backend. This ensures that resources (such as textures and buffers) are created with the correct format and usage flags for the target API.

**Diagram: Format Conversion Functions and Code Entities**

```mermaid
flowchart TD
    A["Format Enum (Format)"] -- "GFXFormatToWebGLType()" --> B["WebGL Type (GLenum)"]
    A -- "GFXFormatToWebGLFormat()" --> C["WebGL Format (GLenum)"]
    A -- "GFXFormatToWebGLInternalFormat()" --> D["WebGL Internal Format (GLenum)"]
    A -- "GFXFormatToWebGL2Type()" --> E["WebGL2 Type (GLenum)"]
    A -- "GFXFormatToVkFormat()" --> F["VkFormat"]
    A -- "GFXFormatToGLFormat()" --> G["GLenum"]
```

- WebGL: [cocos/gfx/webgl/webgl-commands.ts:49-275]()
- WebGL2: [cocos/gfx/webgl2/webgl2-commands.ts:70-196]()
- GLES3: [native/cocos/renderer/gfx-gles3/GLES3Commands.cpp:43-166]()
- Vulkan: [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h]()
- Metal: [native/cocos/renderer/gfx-metal/MTLUtils.mm:329-880]()

The GFX layer also performs feature detection at initialization, querying the hardware and API for supported formats and capabilities. This information is used to enable or disable features at runtime.

Sources:
- [cocos/gfx/webgl/webgl-device.ts:290-466]()
- [cocos/gfx/webgl2/webgl2-device.ts:294-466]()
- [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:249-311]()

## Cross-Platform Implementation Pattern

The GFX layer follows a strict pattern for cross-platform support:

- **Abstract Interface**: Defines the API in TypeScript (web) or C++ (native).
- **Backend Implementation**: Each backend (WebGL, Vulkan, etc.) implements the interface.
- **Format and Feature Translation**: Each backend translates GFX enums and flags to native equivalents.
- **Consistent Resource and Memory Management**: Resource lifecycles are managed similarly across backends.

**Diagram: Initialization and Backend Selection**

```mermaid
sequenceDiagram
    participant "Engine"
    participant "Device (GFX)"
    participant "Backend Device (e.g. WebGLDevice, CCVKDevice)"
    participant "Native API"

    "Engine"->>"Device (GFX)": initialize(DeviceInfo)
    "Device (GFX)"->>"Backend Device": initialize()
    "Backend Device"->>"Native API": create device/context
    "Native API"-->>"Backend Device": device/context handle
    "Backend Device"-->>"Device (GFX)": setup capabilities, features
    "Device (GFX)"-->>"Engine": ready
```

Sources:
- [cocos/gfx/webgl/webgl-device.ts:133-257]()
- [cocos/gfx/webgl2/webgl2-device.ts:130-246]()
- [native/cocos/renderer/GFXDeviceManager.h:75-116]()

## Command Submission and Execution

The GFX layer provides a unified command submission path. Commands are recorded into a `CommandBuffer`, submitted to a `Queue`, and executed by the backend.

**Diagram: Command Submission Flow**

```mermaid
sequenceDiagram
    participant "App/Engine"
    participant "GFX::CommandBuffer"
    participant "GFX::Queue"
    participant "Backend CommandBuffer"
    participant "GPU"

    "App/Engine"->>"GFX::CommandBuffer": begin()
    "App/Engine"->>"GFX::CommandBuffer": record commands (draw, bind, etc.)
    "App/Engine"->>"GFX::CommandBuffer": end()
    "App/Engine"->>"GFX::Queue": submit(CommandBuffer)
    "GFX::Queue"->>"Backend CommandBuffer": translate and submit
    "Backend CommandBuffer"->>"GPU": execute
    "GPU"-->>"App/Engine": completion
```

Sources:
- [cocos/gfx/webgl/webgl-command-buffer.ts]()
- [cocos/gfx/webgl2/webgl2-command-buffer.ts]()
- [native/cocos/renderer/gfx-agent/DeviceAgent.cpp:130-145]()

## Resource Management Lifecycle

The GFX layer manages the full lifecycle of GPU resources, including creation, usage, and destruction, in a backend-agnostic way.

**Diagram: Buffer and Texture Lifecycle**

```mermaid
graph TD
    subgraph "Buffer Lifecycle"
        A["Device.createBuffer()"] --> B["Allocate GPU Memory"]
        B --> C["Configure Buffer (usage, size)"]
        C --> D["Use in CommandBuffer"]
        D --> E["Destroy Buffer"]
    end

    subgraph "Texture Lifecycle"
        F["Device.createTexture()"] --> G["Allocate GPU Memory"]
        G --> H["Configure Format/Usage"]
        H --> I["Upload Data"]
        I --> J["Generate Mipmaps (optional)"]
        J --> K["Bind to Pipeline"]
        K --> L["Destroy Texture"]
    end
```

Sources:
- [cocos/gfx/webgl/webgl-buffer.ts:56-117]()
- [cocos/gfx/webgl/webgl-texture.ts:100-150]()
- [cocos/gfx/webgl2/webgl2-buffer.ts:56-117]()
- [cocos/gfx/webgl2/webgl2-texture.ts:100-150]()

## Platform-Specific Features and Differences

Each backend implementation exposes a common interface but may differ in feature support, performance, and memory model.

| Backend   | Notable Features / Differences |
|-----------|-------------------------------|
| WebGL     | Browser-based, limited memory, no compute shaders, compatibility focus |
| WebGL2    | Adds UBOs, multiple render targets, more formats |
| Vulkan    | Explicit resource and synchronization management, low-level control |
| GLES3     | Mobile, moderate feature set, UBOs, instancing |
| GLES2     | Legacy mobile, minimal feature set |
| Metal     | Apple platforms, modern API, explicit resource management |

Sources:
- [cocos/gfx/webgl/webgl-device.ts:203-255]()
- [cocos/gfx/webgl2/webgl2-device.ts:171-246]()
- [native/cocos/renderer/GFXDeviceManager.h:39-57]()

## Format Support and Feature Detection

At initialization, each backend queries the hardware and API for supported formats and features. This information is stored in feature flags and format support tables, which are used throughout the engine to enable or disable features.

**Diagram: Format Feature Detection Process**

```mermaid
graph TD
    A["Device.initialize()"] --> B["Query Hardware Capabilities"]
    B --> C["Setup Format Feature Table"]
    C --> D["Set Feature Flags (e.g. BLEND_MINMAX, MULTIPLE_RENDER_TARGETS)"]

    subgraph "Format Features"
        E["RENDER_TARGET"]
        F["SAMPLED_TEXTURE"]
        G["STORAGE_TEXTURE"]
        H["VERTEX_ATTRIBUTE"]
        I["LINEAR_FILTER"]
    end
```

Sources:
- [cocos/gfx/webgl/webgl-device.ts:290-466]()
- [cocos/gfx/webgl2/webgl2-device.ts:294-466]()
- [native/cocos/renderer/gfx-base/GFXDevice.h:115]()

## Memory Management Abstraction

The GFX layer provides a consistent memory management model, abstracting differences between APIs (such as explicit memory allocation in Vulkan vs. implicit in WebGL).

**Diagram: Memory Lifecycle and Types**

```mermaid
graph LR
    subgraph "Memory Lifecycle"
        A["Allocate (createBuffer/createTexture)"] --> B["Use (bind, update, draw)"]
        B --> C["Track (reference counting, state)"]
        C --> D["Release (destroy)"]
    end

    subgraph "Memory Types"
        E["Device Local"]
        F["Host Visible"]
        G["Host Coherent"]
        H["Host Cached"]
    end
```

Sources:
- [cocos/gfx/webgl/webgl-buffer.ts:75-76]()
- [cocos/gfx/webgl2/webgl2-buffer.ts:75-76]()
- [native/cocos/renderer/gfx-base/GFXDef.h:100-101]()

## GPU Object Model and State Caching

The GFX layer maintains a GPU object model for each backend, which mirrors the native graphics API objects. For WebGL/WebGL2, these are defined in `webgl-gpu-objects.ts` and `webgl2-gpu-objects.ts`. These interfaces (`IWebGLGPUBuffer`, `IWebGLGPUTexture`, etc.) hold the actual WebGL handles and state.

To optimize performance and reduce redundant API calls, GFX implementations often employ state caching. For example, `WebGLStateCache` and `WebGL2StateCache` store the current bound GL objects and states, preventing unnecessary `gl.bindBuffer`, `gl.useProgram`, or `gl.enable` calls if the state is already active.

**Diagram: WebGL GPU Object Model and State Caching**

```mermaid
graph TD
    A["GFX::Buffer"] --> B["WebGLBuffer"]
    B --> C["IWebGLGPUBuffer"]
    C --> D["glBuffer (WebGLBuffer handle)"]

    E["GFX::Texture"] --> F["WebGLTexture"]
    F --> G["IWebGLGPUTexture"]
    G --> H["glTexture (WebGLTexture handle)"]

    I["GFX::Device"] --> J["WebGLDevice"]
    J --> K["WebGLStateCache"]
    K -- "Caches active GL states" --> L["WebGLRenderingContext"]

    subgraph "WebGL GPU Objects"
        C
        G
        M["IWebGLGPUShader"]
        N["IWebGLGPUPipelineState"]
        O["IWebGLGPUInputAssembler"]
        P["IWebGLGPUDescriptorSet"]
        Q["IWebGLGPURenderPass"]
        R["IWebGLGPUFramebuffer"]
    end
```

Sources:
- [cocos/gfx/webgl/webgl-gpu-objects.ts:132-153]()
- [cocos/gfx/webgl/webgl-gpu-objects.ts:156-182]()
- [cocos/gfx/webgl/webgl-state-cache.ts]()
- [cocos/gfx/webgl/webgl-device.ts:103-105]()
- [cocos/gfx/webgl2/webgl2-gpu-objects.ts]()
- [cocos/gfx/webgl2/webgl2-state-cache.ts]()
- [cocos/gfx/webgl2/webgl2-device.ts:100-102]()

## Conclusion

The Graphics Abstraction Layer (GFX) in Cocos Creator Engine provides a unified interface to graphics hardware across multiple platforms. It abstracts away platform-specific details while still allowing access to platform-specific optimizations. This abstraction enables the engine to support a wide range of platforms with a single codebase, while ensuring optimal performance on each platform.

Through careful design of interfaces and consistent implementation patterns, the GFX layer provides a solid foundation for the higher-level rendering systems in the engine. It handles the complex task of interfacing with different graphics APIs, allowing engine developers and users to focus on rendering algorithms and visual effects rather than platform-specific details.

---

# Page: Forward and Deferred Pipelines

# Forward and Deferred Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/render-scene/scene/spot-light.ts
- cocos/rendering/define.ts
- cocos/rendering/instanced-buffer.ts
- cocos/rendering/pipeline-ubo.ts
- cocos/rendering/render-additive-light-queue.ts
- cocos/rendering/render-instanced-queue.ts
- cocos/rendering/render-queue.ts
- editor/assets/chunks/builtin/uniforms/cc-forward-light.chunk
- editor/assets/chunks/builtin/uniforms/cc-global.chunk
- editor/assets/chunks/builtin/uniforms/cc-reflection-probe.chunk
- editor/assets/chunks/common/lighting/attenuation.chunk
- editor/assets/chunks/common/lighting/attenuation.chunk.meta
- editor/assets/chunks/legacy/lighting.chunk
- editor/assets/chunks/legacy/shading-cluster-additive.chunk
- editor/assets/chunks/legacy/shading-standard-additive.chunk
- editor/assets/chunks/legacy/shading-toon.chunk
- editor/assets/chunks/lighting-models/model-functions/toon.chunk
- editor/assets/effects/pipeline/cluster-culling.effect
- native/cocos/base/memory/Memory.h
- native/cocos/base/threading/ThreadSafeLinearAllocator.cpp
- native/cocos/base/threading/ThreadSafeLinearAllocator.h
- native/cocos/renderer/pipeline/Define.cpp
- native/cocos/renderer/pipeline/Define.h
- native/cocos/renderer/pipeline/GlobalDescriptorSetManager.cpp
- native/cocos/renderer/pipeline/GlobalDescriptorSetManager.h
- native/cocos/renderer/pipeline/InstancedBuffer.cpp
- native/cocos/renderer/pipeline/InstancedBuffer.h
- native/cocos/renderer/pipeline/PipelineStateManager.cpp
- native/cocos/renderer/pipeline/PipelineStateManager.h
- native/cocos/renderer/pipeline/PipelineUBO.cpp
- native/cocos/renderer/pipeline/PipelineUBO.h
- native/cocos/renderer/pipeline/PlanarShadowQueue.cpp
- native/cocos/renderer/pipeline/PlanarShadowQueue.h
- native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp
- native/cocos/renderer/pipeline/RenderAdditiveLightQueue.h
- native/cocos/renderer/pipeline/RenderFlow.cpp
- native/cocos/renderer/pipeline/RenderFlow.h
- native/cocos/renderer/pipeline/RenderInstancedQueue.cpp
- native/cocos/renderer/pipeline/RenderInstancedQueue.h
- native/cocos/renderer/pipeline/RenderPipeline.cpp
- native/cocos/renderer/pipeline/RenderPipeline.h
- native/cocos/renderer/pipeline/RenderQueue.cpp
- native/cocos/renderer/pipeline/RenderQueue.h
- native/cocos/renderer/pipeline/RenderStage.cpp
- native/cocos/renderer/pipeline/RenderStage.h
- native/cocos/renderer/pipeline/ShadowMapBatchedQueue.cpp
- native/cocos/renderer/pipeline/ShadowMapBatchedQueue.h
- native/cocos/renderer/pipeline/custom/FGDispatcherGraphs.h
- native/cocos/renderer/pipeline/custom/FGDispatcherTypes.cpp
- native/cocos/renderer/pipeline/custom/FGDispatcherTypes.h
- native/cocos/renderer/pipeline/custom/FrameGraphDispatcher.cpp
- native/cocos/renderer/pipeline/custom/LayoutGraphFwd.h
- native/cocos/renderer/pipeline/custom/LayoutGraphGraphs.h
- native/cocos/renderer/pipeline/custom/LayoutGraphNames.h
- native/cocos/renderer/pipeline/custom/LayoutGraphSerialization.cpp
- native/cocos/renderer/pipeline/custom/LayoutGraphSerialization.h
- native/cocos/renderer/pipeline/custom/LayoutGraphTypes.cpp
- native/cocos/renderer/pipeline/custom/LayoutGraphTypes.h
- native/cocos/renderer/pipeline/custom/NativeBuiltinUtils.cpp
- native/cocos/renderer/pipeline/custom/NativeBuiltinUtils.h
- native/cocos/renderer/pipeline/custom/NativeFactory.cpp
- native/cocos/renderer/pipeline/custom/NativeResourceGraph.cpp
- native/cocos/renderer/pipeline/custom/NativeSetter.cpp
- native/cocos/renderer/pipeline/custom/RenderCommonJsb.cpp
- native/cocos/renderer/pipeline/custom/RenderCommonSerialization.cpp
- native/cocos/renderer/pipeline/custom/RenderCommonSerialization.h
- native/cocos/renderer/pipeline/custom/RenderGraphFwd.h
- native/cocos/renderer/pipeline/custom/RenderGraphGraphs.h
- native/cocos/renderer/pipeline/custom/test/test.h
- native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp
- native/cocos/renderer/pipeline/deferred/DeferredPipeline.h
- native/cocos/renderer/pipeline/deferred/GbufferStage.cpp
- native/cocos/renderer/pipeline/deferred/GbufferStage.h
- native/cocos/renderer/pipeline/deferred/LightingStage.cpp
- native/cocos/renderer/pipeline/deferred/LightingStage.h
- native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp
- native/cocos/renderer/pipeline/forward/ForwardPipeline.h
- native/cocos/renderer/pipeline/forward/ForwardStage.cpp
- native/cocos/renderer/pipeline/forward/ForwardStage.h
- native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp
- native/cocos/renderer/pipeline/shadow/ShadowFlow.h
- native/cocos/renderer/pipeline/shadow/ShadowStage.cpp
- native/cocos/renderer/pipeline/shadow/ShadowStage.h
- native/cocos/scene/SphereLight.h
- native/cocos/scene/SpotLight.h
- native/tests/unit-test/src/complicated_barrier_case.cpp
- native/tests/unit-test/src/simple_barrier_test.cpp
- native/tests/unit-test/src/simple_closed_barrier_test.cpp

</details>



## Purpose and Scope

This page documents the built-in rendering pipeline implementations in Cocos Engine: the `RenderPipeline` / `RenderFlow` / `RenderStage` class hierarchy, the PipelineUBO uniform buffer management system, the `ForwardPipeline` with its shadow, additive-light, and planar-shadow subsystems, and the `DeferredPipeline` with its G-buffer, lighting, and postprocess stages. It also covers how both pipelines integrate with the embedded FrameGraph.

For the GFX device API and resource types these pipelines use, see [Graphics Abstraction Layer (GFX)](#3.1). For the custom `WebPipeline`/`NativePipeline` framework and `RenderGraph`, see [Custom Render Pipelines](#3.3). For how `Model` and `SubModel` objects are prepared and submitted, see [Scene and Model Rendering](#3.4).

---

## Class Hierarchy

Both built-in pipelines share the same three-level class hierarchy: pipeline → flow → stage.

**Pipeline / Flow / Stage Class Map**

```mermaid
classDiagram
    class RenderPipeline {
        +RenderFlowList _flows
        +PipelineUBO* _pipelineUBO
        +GlobalDSManager* _globalDSManager
        +PipelineSceneData* _pipelineSceneData
        +FrameGraph _fg
        +activate(swapchain)
        +render(cameras)
    }
    class RenderFlow {
        +RenderStageList _stages
        +activate(pipeline)
        +render(camera)
    }
    class RenderStage {
        +activate(pipeline, flow)
        +render(camera)
    }
    class ForwardPipeline {
        +fgStrHandleForwardPass
    }
    class DeferredPipeline {
        +fgStrHandleGbufferPass
        +fgStrHandleGbufferTexture[3]
        +fgStrHandleLightingPass
        +fgStrHandleTransparentPass
    }
    class ShadowFlow {
        +renderPassHashMap
        +initShadowFrameBuffer()
        +lightCollecting()
    }
    class ForwardFlow
    class MainFlow
    class ShadowStage
    class ForwardStage {
        +RenderAdditiveLightQueue* _additiveLightQueue
        +PlanarShadowQueue* _planarShadowQueue
        +UIPhase* _uiPhase
    }
    class GbufferStage
    class LightingStage {
        +gatherLights(camera)
        +_maxDeferredLights
    }

    RenderPipeline <|-- ForwardPipeline
    RenderPipeline <|-- DeferredPipeline
    RenderFlow <|-- ShadowFlow
    RenderFlow <|-- ForwardFlow
    RenderFlow <|-- MainFlow
    RenderStage <|-- ShadowStage
    RenderStage <|-- ForwardStage
    RenderStage <|-- GbufferStage
    RenderStage <|-- LightingStage

    ForwardPipeline "1" --> "1" ShadowFlow
    ForwardPipeline "1" --> "1" ForwardFlow
    ForwardFlow "1" --> "1" ForwardStage
    ShadowFlow "1" --> "1" ShadowStage
    DeferredPipeline "1" --> "1" ShadowFlow
    DeferredPipeline "1" --> "1" MainFlow
    MainFlow "1" --> "1" GbufferStage
    MainFlow "1" --> "1" LightingStage
```

Sources: [native/cocos/renderer/pipeline/RenderPipeline.h](), [native/cocos/renderer/pipeline/forward/ForwardPipeline.h](), [native/cocos/renderer/pipeline/deferred/DeferredPipeline.h](), [native/cocos/renderer/pipeline/shadow/ShadowFlow.h](), [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:48-83](), [native/cocos/renderer/pipeline/deferred/LightingStage.h]()

---

## Descriptor Set Layout

Both pipelines use the same three-set descriptor layout, controlled by the `SetIndex` enum in `Define.h`.

| Set Index | Logical Name | `SetIndex` value | Contents |
|-----------|-------------|-----------------|----------|
| 0 | Global | `SetIndex::GLOBAL` | `UBOGlobal`, `UBOCamera` (dynamic), `UBOShadow`, `UBOCSM`, shadow map samplers, environment sampler |
| 1 | Material | `SetIndex::MATERIAL` | Per-pass/effect uniform blocks and samplers |
| 2 | Local | `SetIndex::LOCAL` | `UBOLocal`, `UBOForwardLight` (dynamic), skinning, morph, lightmap samplers |

The binding mapping structure (`bindingMappingInfo`) is defined in `Define.cpp` and passed to the GFX device during initialization. The set ordering indices are `{0, 2, 1, 3}` — global first, then local, then material.

Sources: [native/cocos/renderer/pipeline/Define.h:236-290](), [native/cocos/renderer/pipeline/Define.cpp:44-57]()

---

## PipelineUBO Management

`PipelineUBO` (`native/cocos/renderer/pipeline/PipelineUBO.h/cpp`) is responsible for populating and uploading all per-frame and per-camera GPU uniform buffers. It is owned by `RenderPipeline` and activated in `RenderPipeline::activate`.

### UBO Structures

| Struct | Shader Name | Binding | Type | Key Fields |
|--------|------------|---------|------|-----------|
| `UBOGlobal` | `CCGlobal` | `PipelineGlobalBindings::UBO_GLOBAL` | Static UBO | `cc_time`, `cc_screenSize`, `cc_nativeSize`, `cc_probeInfo`, `cc_debug_view_mode` |
| `UBOCamera` | `CCCamera` | `PipelineGlobalBindings::UBO_CAMERA` | **Dynamic** UBO | `cc_matView/Proj/ViewProj`, `cc_cameraPos`, `cc_exposure`, `cc_mainLitDir/Color`, `cc_ambientSky/Ground`, `cc_fogColor/Base/Add`, `cc_nearFar`, `cc_viewPort` |
| `UBOShadow` | `CCShadow` | `PipelineGlobalBindings::UBO_SHADOW` | Static UBO | `cc_matLightView`, `cc_matLightViewProj`, shadow near/far/pcf/bias info, `cc_shadowColor` |
| `UBOCSM` | `CCCSM` | `PipelineGlobalBindings::UBO_CSM` | Static UBO | Per-cascade view dirs, atlas offsets, view-proj matrices (up to 4 cascades) |
| `UBOForwardLight` | (local) | `ModelLocalBindings::UBO_FORWARD_LIGHTS` | Dynamic UBO | Position, color, size/range/angle, direction per additive light |
| `UBOLocal` | `CCLocal` | `ModelLocalBindings::UBO_LOCAL` | Static UBO | `cc_matWorld`, `cc_matWorldIT`, lightmap UV, shadow bias, reflection probe data |

`UBOCamera` is a **dynamic** uniform buffer. A single allocation holds one entry per camera per frame. The current camera's data is selected at bind time by passing the offset retrieved from `PipelineUBO::getCurrentCameraUBOOffset()`.

### Update Functions

| Function | When Called | What It Updates |
|----------|------------|-----------------|
| `updateGlobalUBO(camera)` | Once per frame | `UBOGlobal`: time, screen size, probe info, debug mode |
| `updateMultiCameraUBO(dsManager, cameras)` | Once per frame | Allocates dynamic camera UBO entries for all cameras |
| `updateCameraUBOView(pipeline, output, camera)` | Per camera | `UBOCamera`: matrices, exposure, main light, ambient, fog |
| `updateShadowUBOView(pipeline, shadowBuf, csmBuf, camera)` | Per camera | `UBOShadow` + `UBOCSM`: shadow matrices, PCF settings, CSM splits |
| `updateShadowUBOLightView(pipeline, shadowBuf, light, level)` | Per shadow caster pass | `UBOShadow` from light's perspective |
| `updatePlanarNormalAndDistance(shadowInfo, buf)` | Per planar shadow pass | Planar projection normal/distance into `UBOShadow` |

Sources: [native/cocos/renderer/pipeline/PipelineUBO.cpp:59-310](), [native/cocos/renderer/pipeline/PipelineUBO.h](), [native/cocos/renderer/pipeline/Define.cpp:61-200](), [native/cocos/renderer/pipeline/Define.h:293-450]()

---

## Forward Pipeline

`ForwardPipeline` (`native/cocos/renderer/pipeline/forward/ForwardPipeline.h/cpp`) sets `CC_PIPELINE_TYPE = 0` and composes three flows.

### Flow Composition

| Flow | Priority | Description |
|------|----------|-------------|
| `ShadowFlow` | `ForwardFlowPriority::SHADOW` | Renders shadow maps for directional and spot lights |
| `ReflectionProbeFlow` | (between shadow and forward) | Bakes reflection probe cubemaps |
| `ForwardFlow` | `ForwardFlowPriority::FORWARD` | Main scene rendering |

### ForwardPipeline Render Loop

**ForwardPipeline::render() sequence**

```mermaid
flowchart TD
    A["ForwardPipeline::render(cameras)"]
    B["_commandBuffers[0]->begin()"]
    C["PipelineUBO::updateMultiCameraUBO()\nPipelineUBO::updateGlobalUBO()"]
    D["For each camera"]
    E["validPunctualLightsCulling(this, camera)\nsceneCulling(this, camera)"]
    F["ShadowFlow::render(camera)"]
    G["ReflectionProbeFlow::render(camera)"]
    H["ForwardFlow::render(camera)\n→ ForwardStage::render(camera)"]
    I["FrameGraph::compile()\nFrameGraph::execute()\nFrameGraph::reset()"]
    J["PipelineUBO::incCameraUBOOffset()"]
    K["_commandBuffers[0]->end()\n_device->getQueue()->submit()"]

    A --> B --> C --> D
    D --> E --> F --> G --> H --> I --> J
    J -->|next camera| D
    D -->|done| K
```

Sources: [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:97-145]()

### ShadowFlow and ShadowStage

`ShadowFlow` (`native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp`) is shared by both the Forward and Deferred pipelines. It only executes when `ShadowType::SHADOW_MAP` is active.

**Shadow map framebuffer lifecycle:**
- `initShadowFrameBuffer` creates a color attachment (R32F or RGBA8 depending on device support) and a depth attachment for each light.
- Directional lights create one framebuffer that is subdivided into atlas regions for CSM cascades.
- Spot lights that have `isShadowEnabled()` each get their own framebuffer.
- On resize (when `shadowInfo->isShadowMapDirty()`), `resizeShadowMap` destroys and recreates textures.

For directional lights with CSM, `ShadowFlow::render` calls `renderStage` once per cascade level (up to `mainLight->getCSMLevel()` iterations). For spot lights it calls `renderStage` once per light.

`ShadowStage` delegates actual draw calls to `ShadowMapBatchedQueue` (`native/cocos/renderer/pipeline/ShadowMapBatchedQueue.cpp`). Objects are filtered by the `shadow-caster` phase ID.

**ShadowFlow activation sets these global macros:**

| Macro | Meaning |
|-------|---------|
| `CC_SHADOWMAP_FORMAT` | 0 = R32F float, 1 = RGBE packed |
| `CC_SHADOWMAP_USE_LINEAR_DEPTH` | Linear depth encoding flag |
| `CC_SUPPORT_CASCADED_SHADOW_MAP` | 1 if device has enough uniform vectors |
| `CC_SHADOW_TYPE` | 0 = none, 1 = planar, 2 = shadow map |
| `CC_DIR_SHADOW_PCF_TYPE` | HARD / SOFT / SOFT_2X / SOFT_4X |
| `CC_DIR_LIGHT_SHADOW_TYPE` | Planar / Uniform / Cascaded |

Sources: [native/cocos/renderer/pipeline/shadow/ShadowFlow.cpp:46-184](), [native/cocos/renderer/pipeline/shadow/ShadowStage.cpp](), [native/cocos/renderer/pipeline/ShadowMapBatchedQueue.cpp:44-130]()

### ForwardStage

`ForwardStage` (`native/cocos/renderer/pipeline/forward/ForwardStage.cpp`) executes the main scene draw call. It owns:

- **Two `RenderQueue` instances:**
  - Queue 0: opaque (`FRONT_TO_BACK`, phase `"default"`)
  - Queue 1: transparent (`BACK_TO_FRONT`, phases `"default"` and `"planarShadow"`)
- **`RenderAdditiveLightQueue* _additiveLightQueue`** — punctual light multi-pass
- **`PlanarShadowQueue* _planarShadowQueue`** — planar shadow overlay
- **`UIPhase* _uiPhase`** — 2D UI rendering layer

The stage uses the FrameGraph to declare its color and depth outputs:

```
fgStrHandleOutColorTexture  →  RGBA8 or RGBA16F (HDR mode)
fgStrHandleOutDepthTexture  →  DEPTH_STENCIL
```

The FrameGraph pass handle is `ForwardPipeline::fgStrHandleForwardPass` (`"forwardPass"`), inserted at `ForwardInsertPoint::IP_FORWARD`. The color output is presented to the window framebuffer with `presentFromBlackboard`.

**ForwardStage draw order within a single frame:**

```mermaid
sequenceDiagram
    participant FS as "ForwardStage"
    participant RQ0 as "RenderQueue[0] (opaque)"
    participant IQ as "_instancedQueue"
    participant ALQ as "_additiveLightQueue"
    participant PSQ as "_planarShadowQueue"
    participant RQ1 as "RenderQueue[1] (transparent)"
    participant UI as "_uiPhase"

    FS->>RQ0: "recordCommandBuffer()"
    FS->>IQ: "recordCommandBuffer()"
    FS->>ALQ: "recordCommandBuffer()"
    FS->>PSQ: "recordCommandBuffer()"
    FS->>RQ1: "recordCommandBuffer()"
    FS->>UI: "render(camera, renderPass)"
```

Sources: [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:48-280]()

### RenderAdditiveLightQueue

`RenderAdditiveLightQueue` (`native/cocos/renderer/pipeline/RenderAdditiveLightQueue.h/cpp`) handles multi-pass forward lighting for punctual lights (sphere, spot, point, ranged directional).

**Operation per frame:**

1. `gatherLightPasses(camera, cmdBuffer)`:
   - Fetches `_validPunctualLights` from `PipelineSceneData` [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:112]()
   - Calls `updateUBOs` — packs all light properties into `_lightBuffer` (a dynamic UBO of stride `_lightBufferStride`, aligned to device `uboOffsetAlignment`) [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:116]()
   - Calls `updateLightDescriptorSet` — fills per-light `UBOShadow` data (including spot shadow view-proj matrix) and binds shadow textures [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:117]()
   - For each render object, calls `lightCulling(model)` to build `_lightIndices` [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:126]()
   - Objects with a matching `forward-add` phase pass are added to `_lightPasses` [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:144]()

2. `recordCommandBuffer(...)`:
   - For each `AdditiveLightPass`, issues one `cmdBuffer->draw()` per affecting light, binding the per-light global descriptor set and the dynamic offset into `_lightBuffer` [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:68-104]()

**Light culling per type:**

| Light Type | Cull Method |
|------------|------------|
| `SphereLight` | AABB vs AABB |
| `SpotLight` | AABB vs AABB **and** AABB vs frustum |
| `PointLight` | AABB vs AABB |
| `RangedDirectionalLight` | AABB (transformed OBB) vs model AABB |

Sources: [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:50-533](), [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.h]()

### PlanarShadowQueue

`PlanarShadowQueue` (`native/cocos/renderer/pipeline/PlanarShadowQueue.cpp`) renders planar-projected shadows. It only executes when:
- `shadowInfo->isEnabled()` is true
- `shadowInfo->getType() == ShadowType::PLANAR`
- The main light is present
- The camera's visibility includes `LayerList::DEFAULT`

Models that have `castShadow = true` and whose AABB intersects the frustum are collected, then drawn with the `planar-shadow` phase. A stencil test prevents double-drawing (stencil bit 0x80).

Sources: [native/cocos/renderer/pipeline/PlanarShadowQueue.cpp:42-100]()

---

## Deferred Pipeline

`DeferredPipeline` (`native/cocos/renderer/pipeline/deferred/DeferredPipeline.h/cpp`) sets `CC_PIPELINE_TYPE = 1` and uses two flows: `ShadowFlow` (shared) and `MainFlow`.

`MainFlow` contains three stages executed in order:

| Stage | Priority Enum | Description |
|-------|--------------|-------------|
| `GbufferStage` | `DeferredStagePriority::GBUFFER` | Renders opaque geometry into G-buffer textures |
| `LightingStage` | `DeferredStagePriority::LIGHTING` | Evaluates all lights using G-buffer data; renders transparents |
| `PostprocessStage` | (last) | Tone-mapping / final blit |

### DeferredPipeline Render Loop

**DeferredPipeline::render() sequence**

```mermaid
flowchart TD
    A["DeferredPipeline::render(cameras)"]
    B["PipelineUBO::updateMultiCameraUBO()\nPipelineUBO::updateGlobalUBO()"]
    D["For each camera"]
    E["sceneCulling(this, camera)"]
    F["ClusterLightCulling::clusterLightCulling(camera)\n(if _clusterEnabled)"]
    G["ShadowFlow::render(camera)"]
    H["MainFlow::render(camera)\n → GbufferStage\n → LightingStage\n → PostprocessStage"]
    I["FrameGraph::compile()\nFrameGraph::execute()\nFrameGraph::reset()"]
    J["PipelineUBO::incCameraUBOOffset()"]

    A --> B --> D
    D --> E --> F --> G --> H --> I --> J
    J -->|next camera| D
```

Sources: [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:106-156]()

### G-Buffer Layout

`DeferredPipeline` declares three FrameGraph texture handles for the G-buffer:

| Handle Name | Index | Format | Contents |
|-------------|-------|--------|----------|
| `fgStrHandleGbufferTexture[0]` = `"gbufferAlbedoTexture"` | 0 | RGBA16F | Albedo / base color |
| `fgStrHandleGbufferTexture[1]` = `"gbufferNormalTexture"` | 1 | RGBA16F | World-space normals + PBR params |
| `fgStrHandleGbufferTexture[2]` = `"gbufferEmissiveTexture"` | 2 | RGBA16F | Emissive + roughness / metallic |

`GbufferStage` (`native/cocos/renderer/pipeline/deferred/GbufferStage.cpp`) renders opaque objects using the `gbuffer` effect pass (the pass in `builtin-standard.effect` with `pass: gbuffer` / `embeddedMacros: { CC_PIPELINE_TYPE: 1 }`). It writes all three attachments in a single render pass.

Sources: [native/cocos/renderer/pipeline/deferred/DeferredPipeline.h](), [native/cocos/renderer/pipeline/deferred/GbufferStage.cpp]()

### LightingStage

`LightingStage` (`native/cocos/renderer/pipeline/deferred/LightingStage.cpp`) reads from the G-buffer and evaluates the full scene lighting in a full-screen pass, driven by `deferred-lighting.effect` (`editor/assets/effects/pipeline/deferred-lighting.effect`).

Key behavior:

- `gatherLights(camera)` iterates sphere, spot, point, and ranged-directional lights in the scene, packing their data into `_deferredLitsBufs`. Lights are frustum-culled (sphere vs frustum test). Up to `_maxDeferredLights` are accepted. [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:115-356]()
- Light count is stored in `cc_lightDir[0].w` in the light buffer. [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:146]()
- Optional **Screen Space Planar Reflection (SSPR)** passes are inserted as compute passes into the FrameGraph when reflectors are present. [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:400-401]()
- Transparent objects that cannot use deferred shading are rendered in a subsequent transparent pass using `fgStrHandleTransparentPass`, with the `deferred-forward` phase (forward rendering with `CC_PIPELINE_TYPE = 0`). [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:403-404]()

Sources: [native/cocos/renderer/pipeline/deferred/LightingStage.cpp:115-356]()

---

## FrameGraph Integration

Both pipelines use the embedded FrameGraph (`framegraph::FrameGraph`, member `RenderPipeline::_fg`) to manage render pass dependencies and transient resource lifetimes.

**Key concepts:**

- **Passes** are added with `_fg.addPass<DataType>(priority, handle, setupFn, executeFn)`. The `setupFn` lambda declares resource reads and writes; the `executeFn` lambda records GFX commands.
- **Resources** are shared between passes via the blackboard: `builder.writeToBlackboard(handle, resource)` and `builder.readFromBlackboard(handle)`.
- **Compile / Execute / Reset** happen once per camera after all flows have run. `compile()` resolves dependencies; `execute()` records and submits GPU work; `reset()` clears the graph for the next frame. [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:131-133]()
- `framegraphGC()` is called after all cameras to release unused transient resources. [native/cocos/renderer/pipeline/RenderPipeline.cpp:145]()

**FrameGraph resource handles used by both pipelines:**

| Handle | String Key | Description |
|--------|-----------|-------------|
| `RenderPipeline::fgStrHandleOutColorTexture` | `"outputTexture"` | Final rendered color |
| `RenderPipeline::fgStrHandleOutDepthTexture` | `"depthTexture"` | Depth / stencil |
| `RenderPipeline::fgStrHandlePostprocessPass` | `"pipelinePostPass"` | Postprocess blit |
| `ForwardPipeline::fgStrHandleForwardPass` | `"forwardPass"` | Main forward pass |
| `DeferredPipeline::fgStrHandleGbufferPass` | `"deferredGbufferPass"` | G-buffer fill |
| `DeferredPipeline::fgStrHandleLightingPass` | `"deferredLightingPass"` | Deferred lighting |

Sources: [native/cocos/renderer/pipeline/RenderPipeline.h:66-69](), [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:57](), [native/cocos/renderer/pipeline/forward/ForwardStage.cpp:156-279](), [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:65-73]()

---

## Effect Pass Integration

Materials written for the built-in pipelines declare multiple technique passes, each targeting a specific pipeline phase. The `CC_PIPELINE_TYPE` macro (set by the pipeline's `activate()`) selects which passes are active at compile time.

**Pass phases defined in `builtin-standard.effect`:**

| Pass Name | Phase | `CC_PIPELINE_TYPE` | Purpose |
|-----------|-------|--------------------|---------|
| (opaque, first pass) | `"default"` | 0 (forward) | Standard opaque forward shading |
| `forward-add` | `"forward-add"` | 0 | Additive punctual light contribution |
| `shadow-caster` | `"shadow-caster"` | — | Depth-only pass for shadow map |
| `planar-shadow` | `"planar-shadow"` | — | Stencil-masked planar shadow projection |
| `deferred` (gbuffer pass) | `"gbuffer"` | 1 (deferred) | Write material data to G-buffer |
| `deferred-forward` | `"deferred-forward"` | 0 | Transparent objects in deferred mode |

The `RenderAdditiveLightQueue` finds the correct pass by scanning `subModel->getPasses()` for the phase matching `getPhaseID("forward-add")`. The `ShadowMapBatchedQueue` similarly matches `getPhaseID("shadow-caster")`. The `PlanarShadowQueue` matches `getPhaseID("planar-shadow")`.

Sources: [editor/assets/effects/builtin-standard.effect:32-117](), [native/cocos/renderer/pipeline/RenderAdditiveLightQueue.cpp:64-65](), [native/cocos/renderer/pipeline/ShadowMapBatchedQueue.cpp:44-46](), [native/cocos/renderer/pipeline/PlanarShadowQueue.cpp:43-44]()

---

## Pipeline Comparison

| Feature | `ForwardPipeline` | `DeferredPipeline` |
|---------|------------------|-------------------|
| `CC_PIPELINE_TYPE` | 0 | 1 |
| Flows | ShadowFlow, ReflectionProbeFlow, ForwardFlow | ShadowFlow, MainFlow |
| Punctual light cost | O(objects × lights) — multi-pass | O(screen pixels) — single G-buffer lighting pass |
| Transparent rendering | Inline in ForwardStage | Separate forward pass in LightingStage |
| Cluster lighting | No | Optional (`_clusterEnabled`) |
| SSPR | No | Optional in LightingStage |
| Shadow maps | CSM directional + spot | Same (ShadowFlow shared) |

Sources: [native/cocos/renderer/pipeline/forward/ForwardPipeline.cpp:53-95](), [native/cocos/renderer/pipeline/deferred/DeferredPipeline.cpp:59-104]()

---

# Page: Custom Render Pipelines

# Custom Render Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/misc/camera-component.ts
- cocos/particle/animator/noise-module.ts
- cocos/rendering/custom/compiler.ts
- cocos/rendering/custom/define.ts
- cocos/rendering/custom/executor.ts
- cocos/rendering/custom/graph.ts
- cocos/rendering/custom/layout-graph-editor.ts
- cocos/rendering/custom/layout-graph-utils.ts
- cocos/rendering/custom/layout-graph.ts
- cocos/rendering/custom/pipeline.ts
- cocos/rendering/custom/render-graph.ts
- cocos/rendering/custom/scene-culling.ts
- cocos/rendering/custom/types.ts
- cocos/rendering/custom/web-pipeline-types.ts
- cocos/rendering/custom/web-pipeline.ts
- cocos/rendering/custom/web-program-library.ts
- cocos/rendering/post-process/components/blit-screen.ts
- cocos/rendering/post-process/components/bloom.ts
- cocos/rendering/post-process/components/color-grading.ts
- cocos/rendering/post-process/components/fsr.ts
- cocos/rendering/post-process/components/fxaa.ts
- cocos/rendering/post-process/components/hbao.ts
- cocos/rendering/post-process/components/post-process-setting.ts
- cocos/rendering/post-process/components/post-process.ts
- cocos/rendering/post-process/components/taa-mask.ts
- cocos/rendering/post-process/components/taa.ts
- cocos/rendering/post-process/passes/base-pass.ts
- cocos/rendering/post-process/passes/blit-screen-pass.ts
- cocos/rendering/post-process/passes/bloom-pass.ts
- cocos/rendering/post-process/passes/color-grading-pass.ts
- cocos/rendering/post-process/passes/forward-final-pass.ts
- cocos/rendering/post-process/passes/forward-pass.ts
- cocos/rendering/post-process/passes/forward-transparency-pass.ts
- cocos/rendering/post-process/passes/forward-transparency-simple-pass.ts
- cocos/rendering/post-process/passes/fsr-pass.ts
- cocos/rendering/post-process/passes/fxaa-pass.ts
- cocos/rendering/post-process/passes/hbao-pass.ts
- cocos/rendering/post-process/passes/index.ts
- cocos/rendering/post-process/passes/setting-pass.ts
- cocos/rendering/post-process/passes/skin-pass.ts
- cocos/rendering/post-process/passes/taa-pass.ts
- cocos/rendering/post-process/post-process-builder.ts
- cocos/rendering/post-process/utils/pass-context.ts
- editor/assets/default_renderpipeline/builtin-dof-pass.ts
- editor/assets/default_renderpipeline/builtin-kawase-bloom.mtl
- editor/assets/default_renderpipeline/builtin-kawase-bloom.mtl.meta
- editor/assets/default_renderpipeline/builtin-mipmap-bloom.mtl
- editor/assets/default_renderpipeline/builtin-mipmap-bloom.mtl.meta
- editor/assets/default_renderpipeline/builtin-pipeline-settings.ts
- editor/assets/default_renderpipeline/builtin-pipeline-types.ts
- editor/assets/default_renderpipeline/builtin-pipeline.ts
- editor/assets/effects/pipeline/post-process/blit-screen.effect
- editor/assets/effects/pipeline/post-process/bloom-kawase-dual.effect
- editor/assets/effects/pipeline/post-process/bloom-kawase-dual.effect.meta
- editor/assets/effects/pipeline/post-process/bloom-mipmap-blur.effect
- editor/assets/effects/pipeline/post-process/chunks/fsr.chunk
- editor/assets/effects/pipeline/post-process/chunks/vs.chunk
- editor/assets/effects/pipeline/post-process/color-grading.effect
- editor/assets/effects/pipeline/post-process/fsr.effect
- editor/assets/effects/pipeline/post-process/taa.effect
- native/cocos/renderer/pipeline/custom/NativeExecutor.cpp
- native/cocos/renderer/pipeline/custom/NativeExecutorDescriptor2.cpp
- native/cocos/renderer/pipeline/custom/NativeExecutorRenderGraph.h
- native/cocos/renderer/pipeline/custom/NativePipeline.cpp
- native/cocos/renderer/pipeline/custom/NativePipelineFwd.h
- native/cocos/renderer/pipeline/custom/NativePipelineTypes.cpp
- native/cocos/renderer/pipeline/custom/NativePipelineTypes.h
- native/cocos/renderer/pipeline/custom/NativeRenderGraph.cpp
- native/cocos/renderer/pipeline/custom/NativeSceneCulling.cpp
- native/cocos/renderer/pipeline/custom/RenderCommonFwd.h
- native/cocos/renderer/pipeline/custom/RenderCommonNames.h
- native/cocos/renderer/pipeline/custom/RenderCommonTypes.h
- native/cocos/renderer/pipeline/custom/RenderGraphTypes.cpp
- native/cocos/renderer/pipeline/custom/RenderGraphTypes.h
- native/cocos/renderer/pipeline/custom/RenderInterfaceFwd.h
- native/cocos/renderer/pipeline/custom/RenderInterfaceTypes.h

</details>



This page documents the architecture and usage of custom render pipelines in the Cocos Creator engine. Custom render pipelines allow developers to define advanced and platform-agnostic rendering workflows, supporting features beyond the built-in Forward and Deferred pipelines. For built-in pipelines, see page 3.2.

## System Overview

The custom render pipeline system is based on a graph-driven architecture, with the following core components:

| Concept         | Description                                                                                  | Main Code Entities / Files                                      |
|-----------------|---------------------------------------------------------------------------------------------|-----------------------------------------------------------------|
| Render Graph    | Directed acyclic graph of rendering operations (passes, queues, scenes, blits, etc.)        | `RenderGraph`, `RenderPass`, `RenderQueue` [cocos/rendering/custom/render-graph.ts:108-122]() |
| Resource Graph  | Tracks GPU resources (textures, buffers, swapchains) and their lifecycles and transitions   | `ResourceGraph`, `ResourceDesc`, `ManagedTexture` [cocos/rendering/custom/render-graph.ts:170-183]() |
| Layout Graph    | Manages descriptor sets, uniform buffers, and shader parameter bindings                     | `LayoutGraph`, `DescriptorSetData`, `UniformBlock` [cocos/rendering/custom/layout-graph.ts:176-193]() |
| Executor        | Walks the render graph, resolves dependencies, manages resource transitions, and issues GPU commands | `Executor`, `DeviceRenderPass`, `DeviceRenderQueue` [cocos/rendering/custom/executor.ts:150-157]() |

Custom pipelines are supported on both web (WebGL/WebGPU) and native (Vulkan, Metal, etc.) platforms. The system abstracts platform differences and provides a unified API.

Sources: [cocos/rendering/custom/pipeline.ts:56-190](), [cocos/rendering/custom/executor.ts:25-136](), [native/cocos/renderer/pipeline/custom/RenderInterfaceTypes.h:86-211]()

## Architecture and Code Entity Mapping

**Diagram: Custom Pipeline Core Entities and Relationships**

```mermaid
graph TD
    subgraph "CustomPipelineSystem"
        BasicPipeline["BasicPipeline (pipeline.ts)"]
        RenderGraph["RenderGraph (render-graph.ts)"]
        ResourceGraph["ResourceGraph (render-graph.ts)"]
        LayoutGraph["LayoutGraph (layout-graph.ts)"]
        Executor["Executor (executor.ts)"]
        DeviceRenderPass["DeviceRenderPass (executor.ts)"]
        DeviceRenderQueue["DeviceRenderQueue (executor.ts)"]
        DeviceRenderScene["DeviceRenderScene (executor.ts)"]
    end

    BasicPipeline --> RenderGraph
    BasicPipeline --> ResourceGraph
    BasicPipeline --> LayoutGraph
    BasicPipeline --> Executor
    Executor --> DeviceRenderPass
    DeviceRenderPass --> DeviceRenderQueue
    DeviceRenderQueue --> DeviceRenderScene

    subgraph "External"
        GFXDevice["Device (GFX)"]
        Camera["Camera"]
        Light["Light"]
        Scene["Scene"]
    end

    Executor <--> GFXDevice
    DeviceRenderScene <-- Camera
    DeviceRenderScene <-- Light
    DeviceRenderScene <-- Scene
```

- `BasicPipeline` is the main entry point for custom pipelines. [cocos/rendering/custom/pipeline.ts:56]()
- `RenderGraph`, `ResourceGraph`, and `LayoutGraph` are managed by the pipeline and define the structure, resources, and shader bindings. [cocos/rendering/custom/web-pipeline.ts:68-70]()
- `Executor` traverses the render graph and issues commands to the graphics device. [cocos/rendering/custom/executor.ts:549-550]()

Sources: [cocos/rendering/custom/executor.ts:142-548](), [cocos/rendering/custom/pipeline.ts:382-743](), [cocos/rendering/custom/render-graph.ts:30-117](), [cocos/rendering/custom/layout-graph.ts:30-150]()

## Creating and Using a Custom Pipeline

To implement a custom render pipeline:

1.  **Subclass `BasicPipeline`** and override initialization and rendering logic. [cocos/rendering/custom/web-pipeline.ts:1059]()
2.  **Build the render graph** by defining passes, queues, and resource dependencies. [cocos/rendering/custom/web-pipeline.ts:1100-1101]()
3.  **Create an `Executor`** to process the render graph. [cocos/rendering/custom/web-pipeline.ts:1070]()
4.  **Implement the `render` method** to execute the pipeline each frame. [cocos/rendering/custom/web-pipeline.ts:1073]()

**Diagram: Custom Pipeline Creation and Execution Flow**

```mermaid
sequenceDiagram
    participant "Director"
    participant "Root"
    participant "CustomPipeline (extends BasicPipeline)"
    participant "RenderGraph"
    participant "Executor"
    participant "GFXDevice"

    "Director"->>"Root": activateCustomPipeline()
    "Root"->>"CustomPipeline (extends BasicPipeline)": new
    "CustomPipeline (extends BasicPipeline)"->>"CustomPipeline (extends BasicPipeline)": initialize()
    "CustomPipeline (extends BasicPipeline)"->>"RenderGraph": buildRenderGraph()
    "CustomPipeline (extends BasicPipeline)"->>"Executor": new Executor(renderGraph)
    "Director"->>"CustomPipeline (extends BasicPipeline)": render(cameras)
    "CustomPipeline (extends BasicPipeline)"->>"Executor": execute(commandBuffer)
    "Executor"->>"GFXDevice": executeCommands()
```

Key code entities:
- `BasicPipeline` (base class for custom pipelines) [cocos/rendering/custom/pipeline.ts:320]()
- `Executor` (executes the render graph) [cocos/rendering/custom/executor.ts:150]()
- `RenderGraph` (structure of rendering operations) [cocos/rendering/custom/render-graph.ts:108]()

Sources: [cocos/rendering/custom/web-pipeline.ts:728-1058](), [cocos/rendering/custom/executor.ts:549-783](), [native/cocos/renderer/pipeline/custom/NativePipeline.cpp:108-324]()

## Render Graph, Resource Graph, and Layout Graph

The render graph is the central structure for defining rendering operations and their dependencies. It is tightly integrated with the resource graph (for GPU resources) and the layout graph (for shader bindings).

**Diagram: Render Graph, Resource Graph, and Layout Graph Entities**

```mermaid
graph TD
    subgraph "RenderGraph (render-graph.ts)"
        RG["RenderGraph"]
        RP["RenderPass"]
        RQ["RenderQueue"]
        SceneV["Scene (Vertex)"]
        BlitV["Blit (Vertex)"]
        CQ["ComputeQueue"]
        DispatchV["Dispatch (Vertex)"]
    end

    RG --> RP
    RP --> RQ
    RQ --> SceneV
    RQ --> BlitV
    RP --> CQ
    CQ --> DispatchV

    subgraph "ResourceGraph (render-graph.ts)"
        ResG["ResourceGraph"]
        TexV["Texture (Vertex)"]
        BufV["Buffer (Vertex)"]
        SwapV["Swapchain (Vertex)"]
    end

    ResG --> TexV
    ResG --> BufV
    ResG --> SwapV

    subgraph "LayoutGraph (layout-graph.ts)"
        LG["LayoutGraph"]
        RS["RenderStage"]
        RPha["RenderPhase"]
        DSData["DescriptorSetData"]
    end

    LG --> RS
    LG --> RPha
    RS --> DSData
```

-   **RenderGraph**: Nodes are passes, queues, scenes, blits, compute, etc. [cocos/rendering/custom/render-graph.ts:108-122]()
-   **ResourceGraph**: Vertices are textures, buffers, swapchains. [cocos/rendering/custom/render-graph.ts:170-183]()
-   **LayoutGraph**: Vertices are render stages/phases, with descriptor set data. [cocos/rendering/custom/layout-graph.ts:176-193]()

Sources: [cocos/rendering/custom/pipeline.ts:744-1075](), [cocos/rendering/custom/web-pipeline.ts:228-455](), [cocos/rendering/custom/render-graph.ts:118-356]()

## Resource Management and State Transitions

The `ResourceGraph` manages the creation, update, and state transitions of GPU resources (textures, buffers, swapchains). The executor ensures resources are created and transitioned to the correct state before use.

**Diagram: Resource Creation and Mapping to GPU**

```mermaid
flowchart TD
    "BasicPipeline.addRenderTarget()" --> "ResourceGraph.createTexture()"
    "BasicPipeline.addBuffer()" --> "ResourceGraph.createBuffer()"
    "ResourceGraph.createTexture()" --> "DeviceTexture (executor.ts)"
    "ResourceGraph.createBuffer()" --> "DeviceBuffer (executor.ts)"
    "Executor" --> "Map Resources to GPU"
    "Map Resources to GPU" --> "Create/Update GPU Resources"
    "DeviceTexture (executor.ts)" --> "Create/Update GPU Resources"
    "DeviceBuffer (executor.ts)" --> "Create/Update GPU Resources"
```

-   Resource transitions (read/write) are handled automatically by the resource graph and executor. [cocos/rendering/custom/executor.ts:111-126]()

Sources: [cocos/rendering/custom/render-graph.ts:357-648](), [cocos/rendering/custom/executor.ts:217-302](), [native/cocos/renderer/pipeline/custom/NativeRenderGraph.cpp:1-121]()

## Shader Parameter Binding and Descriptor Sets

The `LayoutGraph` manages descriptor set layouts and uniform buffer bindings for shaders. The `Setter` interface provides methods to set matrices, vectors, textures, and samplers for each render queue or pass. [cocos/rendering/custom/pipeline.ts:320-321]()

**Diagram: Shader Parameter Binding via LayoutGraph and Setter**

```mermaid
graph TD
    "LayoutGraph" --> "DescriptorSetLayout"
    "DescriptorSetLayout" --> "DescriptorSet (PER_PASS)"
    "DescriptorSetLayout" --> "DescriptorSet (PER_PHASE)"
    "DescriptorSetLayout" --> "DescriptorSet (PER_INSTANCE)"
    "Setter.setMat4()" --> "Update Uniform Buffer"
    "Setter.setVec4()" --> "Update Uniform Buffer"
    "Setter.setTexture()" --> "Bind Texture"
    "Setter.setSampler()" --> "Bind Sampler"
    "Executor" --> "Bind DescriptorSets"
    "Bind DescriptorSets" --> "Draw Commands"
```

-   Use `setMat4`, `setVec4`, `setTexture`, `setSampler` to bind shader parameters. [cocos/rendering/custom/web-pipeline-types.ts:222-225]()
-   Built-in helpers like `setBuiltinCameraConstants` and `setBuiltinDirectionalLightConstants` are available. [cocos/rendering/custom/web-pipeline-types.ts:226-227]()

Sources: [cocos/rendering/custom/layout-graph.ts:151-729](), [cocos/rendering/custom/web-pipeline-types.ts:1-220](), [cocos/rendering/custom/define.ts:376-464]()

## Execution Model

The `Executor` traverses the render graph, manages resource transitions, binds descriptor sets, and issues draw/dispatch commands to the GPU. [cocos/rendering/custom/executor.ts:549-550]()

**Diagram: Executor Processing Flow**

```mermaid
flowchart TD
    "Executor.execute()" --> "Visit Resources"
    "Visit Resources" --> "Create/Update GPU Resources"
    "Executor.execute()" --> "Process RenderPasses"
    "Process RenderPasses" --> "Begin RenderPass"
    "Begin RenderPass" --> "Process RenderQueues"
    "Process RenderQueues" --> "Bind DescriptorSets"
    "Bind DescriptorSets" --> "Process Scenes/Blits"
    "Process Scenes/Blits" --> "Issue Draw/Dispatch Commands"
    "Process RenderPasses" --> "End RenderPass"
```

-   Resource dependencies are resolved before execution. [cocos/rendering/custom/executor.ts:551-552]()
-   Scene rendering includes culling and sorting models before issuing draw calls. [cocos/rendering/custom/executor.ts:784-785]()

Sources: [cocos/rendering/custom/executor.ts:549-1022](), [cocos/rendering/custom/scene-culling.ts:1-100](), [native/cocos/renderer/pipeline/custom/NativeExecutor.cpp:57-200]()

## Platform Considerations

-   **Web Implementation (`WebPipeline`)**: Supports WebGL/WebGPU, handles web-specific limitations (e.g., MRT, memory). [cocos/rendering/custom/web-pipeline.ts:1059]()
-   **Native Implementation (`NativePipeline`)**: Uses Vulkan, Metal, etc., and supports advanced features and optimizations. [native/cocos/renderer/pipeline/custom/NativePipeline.cpp:109]()
-   **Cross-Platform**: Use abstraction layers and check for feature support to ensure compatibility.

Sources: [cocos/rendering/custom/web-pipeline.ts:1059-1500](), [native/cocos/renderer/pipeline/custom/NativePipeline.cpp:325-500](), [cocos/rendering/custom/web-pipeline-types.ts:1-220]()

## Advanced Features

-   **Multiple Render Targets (MRT):** Add multiple color attachments to a pass for techniques like deferred rendering. [cocos/rendering/custom/render-graph.ts:78-88]()
-   **Compute Shaders:** Use compute passes and queues for general-purpose GPU computation. [cocos/rendering/custom/render-graph.ts:130-168]()
-   **Render Subpasses:** Use subpasses for efficient multi-stage rendering (e.g., G-buffer, lighting). [cocos/rendering/custom/render-graph.ts:170-183]()

Sources: [cocos/rendering/custom/pipeline.ts:1076-1300](), [native/cocos/renderer/pipeline/custom/RenderGraphTypes.h:1294](), [cocos/rendering/custom/web-pipeline.ts:456-727]()

## Troubleshooting and Performance

**Common Issues:**
-   Resource creation failures (check formats, dimensions)
-   Shader binding errors (ensure descriptor sets are updated)
-   Render pass/attachment mismatches
-   Performance issues (excessive transitions, redundant passes)

**Optimization Tips:**
-   Minimize resource transitions
-   Use appropriate resource residency (`MANAGED`, `PERSISTENT`) [cocos/rendering/custom/types.ts:100-101]()
-   Balance pass granularity
-   Optimize descriptor set updates
-   Use platform profiling tools

**Debugging:**
-   Enable debug views via `pipeline.pipelineSceneData.debugView`
-   Check for errors using pipeline error reporting

Sources: [cocos/rendering/custom/define.ts:465-520](), [cocos/rendering/custom/web-pipeline.ts:47-48]()

## Conclusion

Custom render pipelines provide a powerful framework for implementing advanced rendering techniques in Cocos Creator. By understanding the graph-based architecture and the relationships between render passes, queues, and resources, you can create efficient and flexible rendering solutions tailored to your specific needs.

The modular design makes it possible to implement complex effects while maintaining performance across different platforms. Whether you're implementing physically based rendering, post-processing effects, or specialized rendering techniques for your game, the custom pipeline system offers the tools and flexibility to achieve your visual goals.

---

# Page: Scene and Model Rendering

# Scene and Model Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/webGPU.d.ts
- cocos/2d/assembler/graphics/webgl/earcut.ts
- cocos/2d/assets/sprite-frame.ts
- cocos/3d/assets/mesh.jsb.ts
- cocos/3d/assets/mesh.ts
- cocos/3d/framework/mesh-renderer.ts
- cocos/3d/misc/buffer-blob.ts
- cocos/3d/misc/create-mesh.ts
- cocos/3d/reflection-probe/reflection-probe-component.ts
- cocos/3d/reflection-probe/reflection-probe-manager.ts
- cocos/animation/value-proxy-factories/uniform.ts
- cocos/asset/asset-manager/builtin-res-mgr.ts
- cocos/asset/asset-manager/depend-util.ts
- cocos/asset/assets/image-asset.jsb.ts
- cocos/asset/assets/material.jsb.ts
- cocos/asset/assets/material.ts
- cocos/asset/assets/texture-base.ts
- cocos/core/geometry/spline.ts
- cocos/core/math/math-native-ext.ts
- cocos/gi/light-probe/light-probe-group.ts
- cocos/gi/light-probe/light-probe.ts
- cocos/profiler/profiler.ts
- cocos/render-scene/core/pass-utils.ts
- cocos/render-scene/core/pass.jsb.ts
- cocos/render-scene/core/pass.ts
- cocos/render-scene/scene/camera.ts
- cocos/render-scene/scene/model.ts
- cocos/render-scene/scene/reflection-probe.ts
- cocos/render-scene/scene/submodel.ts
- cocos/rendering/global-descriptor-set-manager.ts
- cocos/rendering/post-process/components/dof.ts
- cocos/rendering/post-process/components/index.ts
- cocos/rendering/post-process/passes/dof-pass.ts
- cocos/rendering/reflection-probe/reflection-probe-flow.ts
- cocos/rendering/reflection-probe/reflection-probe-stage.ts
- cocos/rendering/render-reflection-probe-queue.ts
- cocos/scene-graph/index.jsb.ts
- cocos/scene-graph/scene-globals.ts
- cocos/ui/view.ts
- editor/assets/effects/particles/builtin-billboard.effect
- editor/assets/effects/particles/builtin-particle-gpu.effect
- editor/assets/effects/particles/builtin-particle-trail.effect
- editor/assets/effects/particles/builtin-particle-xr-trail.effect
- editor/assets/effects/particles/builtin-particle.effect
- editor/assets/effects/pipeline/post-process/chunks/depth.chunk
- editor/assets/effects/pipeline/post-process/dof.effect
- editor/assets/effects/pipeline/post-process/dof.effect.meta
- editor/assets/effects/pipeline/post-process/dof1.effect
- editor/assets/effects/pipeline/skybox.effect
- native/cocos/3d/assets/Mesh.cpp
- native/cocos/3d/assets/Mesh.h
- native/cocos/3d/assets/Skeleton.cpp
- native/cocos/3d/assets/Skeleton.h
- native/cocos/3d/misc/CreateMesh.cpp
- native/cocos/3d/misc/CreateMesh.h
- native/cocos/base/TypeDef.h
- native/cocos/base/std/hash/detail/float_functions.hpp
- native/cocos/base/std/hash/detail/hash_float.hpp
- native/cocos/base/std/hash/detail/limits.hpp
- native/cocos/base/std/hash/extensions.hpp
- native/cocos/bindings/jswrapper/PrivateObject.h
- native/cocos/bindings/manual/Box2dCallbacks.cpp
- native/cocos/bindings/manual/jsb_conversions.h
- native/cocos/bindings/manual/jsb_conversions_spec.cpp
- native/cocos/bindings/manual/jsb_conversions_spec.h
- native/cocos/bindings/manual/jsb_global.h
- native/cocos/bindings/manual/jsb_global_init.h
- native/cocos/core/assets/EffectAsset.cpp
- native/cocos/core/assets/EffectAsset.h
- native/cocos/core/assets/ImageAsset.cpp
- native/cocos/core/assets/ImageAsset.h
- native/cocos/core/assets/Material.cpp
- native/cocos/core/assets/Material.h
- native/cocos/core/assets/SimpleTexture.cpp
- native/cocos/core/assets/SimpleTexture.h
- native/cocos/core/assets/Texture2D.cpp
- native/cocos/core/assets/Texture2D.h
- native/cocos/core/assets/TextureBase.cpp
- native/cocos/core/assets/TextureBase.h
- native/cocos/core/assets/TextureCube.cpp
- native/cocos/core/assets/TextureCube.h
- native/cocos/core/builtin/BuiltinResMgr.cpp
- native/cocos/core/builtin/BuiltinResMgr.h
- native/cocos/core/platform/Debug.h
- native/cocos/core/platform/Macro.h
- native/cocos/gi/light-probe/LightProbe.cpp
- native/cocos/gi/light-probe/LightProbe.h
- native/cocos/primitive/Primitive.cpp
- native/cocos/renderer/core/PassUtils.cpp
- native/cocos/renderer/core/PassUtils.h
- native/cocos/renderer/core/ProgramLib.cpp
- native/cocos/renderer/core/ProgramLib.h
- native/cocos/renderer/pipeline/ClusterLightCulling.cpp
- native/cocos/renderer/pipeline/ClusterLightCulling.h
- native/cocos/renderer/pipeline/ReflectionProbeBatchedQueue.cpp
- native/cocos/renderer/pipeline/ReflectionProbeBatchedQueue.h
- native/cocos/renderer/pipeline/reflection-probe/ReflectionProbeFlow.cpp
- native/cocos/renderer/pipeline/reflection-probe/ReflectionProbeStage.cpp
- native/cocos/scene/Camera.cpp
- native/cocos/scene/Camera.h
- native/cocos/scene/Define.h
- native/cocos/scene/Model.cpp
- native/cocos/scene/Model.h
- native/cocos/scene/Pass.cpp
- native/cocos/scene/Pass.h
- native/cocos/scene/ReflectionProbe.cpp
- native/cocos/scene/ReflectionProbe.h
- native/cocos/scene/ReflectionProbeManager.cpp
- native/cocos/scene/ReflectionProbeManager.h
- native/cocos/scene/Skybox.cpp
- native/cocos/scene/Skybox.h
- native/cocos/scene/SubModel.cpp
- native/cocos/scene/SubModel.h
- native/tools/swig-config/assets.i
- native/tools/swig-config/gi.i
- native/tools/swig-config/scene.i
- platforms/native/builtin/jsb-adapter/HTMLImageElement.js
- tests/constants-for-test.ts

</details>



This page covers how 3D objects are represented, materialized, and submitted to the GPU in Cocos Engine. It focuses on the `Model`/`SubModel` class hierarchy, the `Pass` and `ProgramLib` systems, `Material` and `EffectAsset` asset handling, batched and instanced rendering queues, render-scene memory management, and the pipeline integration points where models are culled and dispatched.

For information about the rendering pipeline stages that *consume* these models (ForwardPipeline, DeferredPipeline), see [Forward and Deferred Pipelines](#3.2). For the custom render pipeline framework and its scene-culling logic, see [Custom Render Pipelines](#3.3). For skeletal animation and skinning models, see [Skeletal Animation and Skinning](#5.1).

---

## Conceptual Architecture

The render-scene subsystem stands between the game scene graph and the graphics device abstraction (GFX). It bridges the high-level Node/Component-based scene graph system and the low-level GPU draw calls.

- The **Scene Graph** (`Node` + Components like `MeshRenderer`) produces renderable entities and passes them to `RenderScene`.
- `RenderScene` contains **Models**, each representing a renderable object instance. Models own one or more **SubModels**.
- A **SubModel** corresponds to a single draw-call unit, binding one mesh (vertex/index data) and one or more `Pass` objects.
- A **Pass** encapsulates all GPU state and shader programs required for one technique pass.
- **ProgramLib** manages shader program compilation and variant caching.
- The graphics device (GFX layer) consumes these objects to produce the final draw calls.

**Diagram: Logical layers of scene-to-GPU submission**

```mermaid
flowchart TD
    A["SceneGraph\n(Node + MeshRenderer)"] --> B["RenderScene\n(cocos/render-scene/scene/render-scene.ts)"]
    B --> C["Model\n(cocos/render-scene/scene/model.ts)"]
    C --> D["SubModel\n(cocos/render-scene/scene/submodel.ts)"]
    D --> E["Pass\n(cocos/render-scene/core/pass.ts)"]
    E --> F["ProgramLib\n(cocos/render-scene/core/program-lib.ts)"]
    F --> G["GFX PipelineState\n(Shader + BlendState + DepthState)"]
    D --> H["RenderingSubMesh\n(VertexBuffers + IndexBuffer)"]
    G --> I["GFX Device Draw Call"]
    H --> I
```

Sources:  
[cocos/render-scene/scene/model.ts:1-220](),  
[cocos/render-scene/scene/submodel.ts:1-180](),  
[cocos/render-scene/core/pass.ts:1-180](),  
[cocos/render-scene/core/program-lib.ts:1-150]()

---

## RenderScene

`RenderScene` ([cocos/render-scene/scene/render-scene.ts]()) is the central container that contains everything the renderer needs for one frame. It maintains collections of:

| Collection | Purpose |
|---|---|
| `models` | All active `Model` objects representing renderable entities |
| `cameras` | Active cameras providing view and projection matrices |
| `lights` | Light sources such as directional, spot, and sphere lights |
| `octree` | An acceleration structure used for culling and spatial queries |
| `drawCalls` | Draw call objects aggregated each frame for execution |

The rendering pipeline queries `RenderScene` every frame to gather visible models, perform culling, and build rendering queues.

Sources: [cocos/render-scene/scene/render-scene.ts:1-200]()

---

## Model

`Model` ([cocos/render-scene/scene/model.ts]()) is the core renderable object representing a drawable 3D instance. Typically one `MeshRenderer` component owns one Model in the scene.

### ModelType enum

The `ModelType` enum distinguishes between different specialized model implementations for pipelines:

| Value | Meaning |
|---|---|
| `DEFAULT` | Generic mesh model |
| `SKINNING` | Model with real-time skeletal animation skinning |
| `BAKED_SKINNING` | Model with baked skinning animation |
| `MORPH` | Model supporting vertex morph targets |
| `PARTICLE_BATCH` | Particle system batch model |
| `LINE` | Line primitive model |

Sources: [cocos/3d/models/skinning-model.ts:103-106]()

### Key Responsibilities

- Maintains an array of `SubModel` instances — one per mesh subset/material.
- Holds spatial boundaries: local model space bounds (`_modelBounds`) and world space bounds (`_worldBounds`).
- Owns per-model uniform buffers such as `localBuffer` (world matrix UBO), `localSHBuffer` (spherical harmonics lighting), and `worldBoundBuffer` (world bounds UBO).
- Exposes update functions:
  - `updateTransform(stamp)` calculates world transforms and bounding boxes.
  - `updateUBOs(stamp)` uploads uniform data to GPU buffers.
- Allows subclasses to inject shader defines/macros by overriding `getMacroPatches(subModelIndex)`.

**Class Diagram: Model and core subclasses**

```mermaid
classDiagram
    class Model {
        +type: ModelType
        +subModels: SubModel[]
        +node: Node
        +transform: Node
        +_worldBounds: AABB
        +_modelBounds: AABB
        +updateTransform(uint32 stamp)
        +updateUBOs(uint32 stamp)
        +getMacroPatches(uint32 idx) IMacroPatch[]
        +initSubModel(idx, subMesh, mat)
        +_updateLocalDescriptors(idx, ds)
    }
    class MorphModel {
        +morphInfo: MorphRenderingInstance
    }
    class SkinningModel {
        -_joints: IJointInfo[]
        -_buffers: Buffer[]
        +bindSkeleton(skel, root, mesh)
        +uploadAnimation()
    }
    class BakedSkinningModel {
        +uploadAnimation(clip)
    }
    Model <|-- MorphModel
    MorphModel <|-- SkinningModel
    SkinningModel <|-- BakedSkinningModel
```

Sources: [cocos/render-scene/scene/model.ts:117-230](), [cocos/3d/models/skinning-model.ts:20-380]()

---

## SubModel

`SubModel` ([cocos/render-scene/scene/submodel.ts]()) represents a single draw call unit. It links one subset of geometry (`RenderingSubMesh`) with one or more rendering passes (`Pass`).

### Structure

```
SubModel
  ├── passes: Pass[]              ← one per technique pass in the material
  ├── shaders: Shader[]           ← compiled GFX shader objects cached by ProgramLib
  ├── inputAssembler: InputAssembler
  ├── descriptorSet: DescriptorSet  ← per-model binding sets (e.g. uniform buffers, textures)
  └── priority: RenderPriority
```

The number of `passes` on the SubModel corresponds to the techniques in the material's `EffectAsset` (e.g. opaque, shadow casting, etc.).

### Descriptor-set layout

- SubModel owns its descriptor set, bound at set 1 in the shader.
- Holds per-model uniforms such as `UBOLocal` for matrices.
- Holds per-material textures and parameters.

Sources:  
[cocos/render-scene/scene/submodel.ts:1-180](),  
[cocos/3d/models/skinning-model.ts:252-261]()

---

## Pass System

`Pass` ([cocos/render-scene/core/pass.ts]()) encapsulates all GPU state per technique pass:

- References the compiled GL/GPU shader program.
- Holds GPU states: `BlendState`, `DepthStencilState`, `RasterizerState`.
- Defines primitive topology, dynamic state flags.
- Stores uniform block values on CPU side, updated and uploaded each frame.
- Binds textures and samplers.
- Manages batching scheme (`NONE`, `INSTANCING`, `VB_MERGING`).

### BatchingSchemes

| Value | Meaning |
|---|---|
| `NONE` | Standard single-draw without instancing |
| `INSTANCING` | GPU instanced rendering using `drawIndexedInstanced` |
| `VB_MERGING` | Vertex buffer merging (legacy dynamic batching) |

Sources: [cocos/render-scene/core/pass.ts:50-170](), [cocos/3d/models/skinning-model.ts:265-270]()

### IMacroPatch

Shader macro overrides injected as `{name, value}` pairs adjust shader compilation paths. Models override `getMacroPatches()` to append defines like `CC_USE_SKINNING`, `CC_USE_REAL_TIME_JOINT_TEXTURE`.

Sources: [cocos/3d/models/skinning-model.ts:45-50]()

---

## ProgramLib (Shader Program Library)

`ProgramLib` ([cocos/render-scene/core/program-lib.ts]()) manages GLSL/HLSL/Metal shader variant compilation and caching.

- Defines shader templates from EffectAssets.
- Computes cache keys from program names + macro defines.
- Compiles or retrieves cached shader objects.
- Passes compiled shaders to `Pass` to create `PipelineState`.

### Pass → ProgramLib Interaction

```mermaid
sequenceDiagram
    participant MR as "MeshRenderer"
    participant M as "Model"
    participant SM as "SubModel"
    participant P as "Pass"
    participant PL as "ProgramLib"
    participant D as "GFX Device"

    MR->>M: "initSubModel(idx, subMesh, mat)"
    M->>SM: "create SubModel + Passes"
    SM->>P: "initialize with PassInfo"
    P->>PL: "getGFXShader(device, name, defines, layout)"
    PL-->>P: "Compiled or cached Shader"
    P->>D: "createPipelineState(shader, blend, depth, raster, ...)"
    D-->>SM: "PipelineState"
```

Sources: [cocos/render-scene/core/program-lib.ts:20-150](), [cocos/render-scene/core/pass.ts:160-180]()

---

## Material and EffectAsset Handling

`EffectAsset` ([cocos/asset/assets/effect-asset.ts]()) is the source asset describing shader programs:

- Contains one or more `techniques`, each with multiple `passes`.
- Each pass specifies:
  - Shader program names (vertex and fragment).
  - Render states (depth test, blend, stencil, cull).
  - Default parameters and macros.
- `.effect` files are imported by the editor and converted to JSON assets.

`Material` ([cocos/asset/assets/material.ts]()) references an `EffectAsset` and selects a technique:

- Provides user-override material properties (textures, floats).
- Creates one or more `Pass` objects equal to technique passes.
- Passes material defines and parameter bindings to underlying Passes.

**EffectAsset → Material → Pass relationship**

```mermaid
flowchart LR
    EA["EffectAsset\n(.effect)"] -->|"techniques[i].passes[]"| MT["Material\n(asset)"]
    MT -->|"create passes"| P0["Pass[0]"]
    MT -->|"create passes"| P1["Pass[1]"]
    P0 -->|"programName + macros"| PL["ProgramLib"]
    P1 -->|"programName + macros"| PL
    PL -->|"compiled Shader"| PS["PipelineState\n(GPU handle)"]
```

### Example `.effect` snippet (simplified):

```
CCEffect %{ ... }%     # Technique/pass render state in YAML
CCProgram name %{
  // Shader source GLSL/metal
}%
```

Sources: [cocos/asset/assets/effect-asset.ts:1-85](), [cocos/asset/assets/material.ts:100-160](),  
[editor/assets/effects/pipeline/planar-shadow.effect:1-63]()

---

## Rendering Queues and Batching

### Instanced Rendering

`RenderInstancedQueue` ([cocos/rendering/render-instanced-queue.ts]()) groups submodels using the `INSTANCING` batching scheme. It creates `InstancedBuffer` objects accumulating instance data (transforms, lighting info) and issues a single `drawIndexedInstanced` call per batch.

### Batched Rendering (Dynamic VB Merging)

`RenderBatchedQueue` ([cocos/rendering/render-batched-queue.ts]()) groups `VB_MERGING` schemes. It merges multiple submodels’ vertex/index buffers into a large buffer to minimize draw calls.

### Standard Queues

For `BatchingSchemes.NONE`, submodels are sorted per their material transparency:

- **Opaque queue**: sorted front-to-back for early depth tests.
- **Transparent queue**: sorted back-to-front for blending correctness.

**Diagram: Queue dispatch path**

```mermaid
flowchart TD
    SM["SubModel.pass[i]"] --> Q{"batchingScheme?"}
    Q -->|"NONE"| SQ["RenderQueue\n(opaque or transparent)"]
    Q -->|"INSTANCING"| IQ["RenderInstancedQueue\n→ InstancedBuffer"]
    Q -->|"VB_MERGING"| BQ["RenderBatchedQueue\n→ merged VB"]
    SQ --> DC["Single draw call"]
    IQ --> DC2["drawIndexedInstanced"]
    BQ --> DC3["Merged draw call"]
```

Sources:  
[cocos/rendering/render-instanced-queue.ts:1-120](),  
[cocos/rendering/render-batched-queue.ts:1-130]()

---

## Rendering Defines and UBO Layout

The core engine defines various common uniform buffer objects (UBOs) and rendering pipeline constants ([cocos/rendering/define.ts]()) used by shaders:

| Symbol | Description |
|---|---|
| `UBOGlobal` | Frame-level constants (time, screen size, exposure) |
| `UBOCamera` | Camera matrices and position |
| `UBOShadow` | Shadow and light space matrices |
| `UBOLocal` | Model-to-world transform matrix (per model) |
| `UBOSkinning` | Joint index palette for skinning (skeletal animation) |
| `UNIFORM_REALTIME_JOINT_TEXTURE_BINDING` | Binding point for joint texture (texture skinning) |

The `UBOSkinning.JOINT_UNIFORM_CAPACITY` constant specifies max joints in UBO. Models exceeding this limit switch to texture-based joint upload.

Sources: [cocos/rendering/define.ts:1-120](), [cocos/3d/models/skinning-model.ts:30-80]()

---

## Per-Frame Update Sequence

Each frame, the rendering pipeline performs:

1. Query `RenderScene` visible models.
2. For each `Model`:
   - Call `updateTransform(stamp)` to update world matrices and bounds.
   - Call `updateUBOs(stamp)` to upload per-model uniform data.
   - The model's `SubModel`s update descriptors accordingly.
3. Populate render queues (`RenderQueue`, `RenderInstancedQueue`, `RenderBatchedQueue`).
4. Sort queues and issue GFX draw calls to the GPU.

**Diagram: Model update pipeline per frame**

```mermaid
sequenceDiagram
    participant PL as "Pipeline"
    participant RS as "RenderScene"
    participant M as "Model"
    participant SM as "SubModel"
    participant Q as "RenderQueue / RenderInstancedQueue"
    participant GPU as "GFX CommandBuffer"

    PL->>RS: "get visible Models"
    loop for each M
        PL->>M: "updateTransform(stamp)"
        PL->>M: "updateUBOs(stamp)"
        M->>SM: "update descriptor sets"
        PL->>Q: "add(subModel, pass)"
    end
    PL->>Q: "sort()"
    loop for each draw call
        Q->>GPU: "bind pipeline & descriptor sets"
        Q->>GPU: "draw"
    end
```

Sources: [cocos/render-scene/scene/model.ts:100-180](), [cocos/rendering/render-instanced-queue.ts:50-100]()

---

## SkinningModel Deep Dive

`SkinningModel` ([cocos/3d/models/skinning-model.ts]()) is a specialized `Model` subclass supporting skeletal animation skinning.

- Holds `_joints[]` array referencing skeleton nodes.
- On `bindSkeleton()`, uploads joint bind poses and stores inverse bind matrices.
- Supports two joint data upload methods:
  - UBO uniforms (for joint count ≤ limit).
  - Real-time joint texture (for large joint counts).
- Overrides `updateTransform()` to update joint matrices and bounds.
- Overrides `updateUBOs()` to upload joint palette or joint texture.
- Adds shader macros `CC_USE_SKINNING` and optionally `CC_USE_REAL_TIME_JOINT_TEXTURE` in `getMacroPatches()`.

**Diagram: SkinningModel joint upload path**

```mermaid
flowchart TD
    S["SkinningModel"] -->|bindSkeleton| J["Joint nodes array"]
    S -->|updateUBOs| U["Uniform buffer or joint texture upload"]
    J --> U
    U --> ShaderMacro["#defines: CC_USE_SKINNING, CC_USE_REAL_TIME_JOINT_TEXTURE?"]
    ShaderMacro --> Pass
    Pass --> PipelineState
```

Sources: [cocos/3d/models/skinning-model.ts:130-350]()

---

## Memory Layout: Render Scene Pools

To optimize per-frame allocations, the render-scene subsystem uses object pools and dedicated buffers:

| Pool or Buffer | Location | Purpose |
|---|---|---|
| `ModelPool` | `cocos/render-scene/core/memory-pools.ts` | Recycles `Model` objects |
| `SubModelPool` | same | Recycles `SubModel` objects |
| `PassPool` | same | Recycles `Pass` objects |
| `InstancedBuffer` | `cocos/rendering/instanced-buffer.ts` | Per-material instanced attribute staging and submission |

The system employs a frame-stamp mechanism (monotonically increasing frame counter) used in `updateTransform()` and `updateUBOs()` to avoid redundant recalculations or GPU buffer uploads when multiple cameras share the same scene.

Sources: [cocos/render-scene/core/memory-pools.ts](), [cocos/rendering/instanced-buffer.ts]()

---

## Summary: Source File Map

| Class / Symbol | File |
|---|---|
| `Model`, `ModelType` | `cocos/render-scene/scene/model.ts` |
| `SubModel` | `cocos/render-scene/scene/submodel.ts` |
| `RenderScene` | `cocos/render-scene/scene/render-scene.ts` |
| `Pass`, `BatchingSchemes`, `IMacroPatch` | `cocos/render-scene/core/pass.ts` |
| `ProgramLib` | `cocos/render-scene/core/program-lib.ts` |
| `Material` | `cocos/asset/assets/material.ts` |
| `EffectAsset` | `cocos/asset/assets/effect-asset.ts` |
| `RenderInstancedQueue` | `cocos/rendering/render-instanced-queue.ts` |
| `RenderBatchedQueue` | `cocos/rendering/render-batched-queue.ts` |
| `InstancedBuffer` | `cocos/rendering/instanced-buffer.ts` |
| `UBOLocal`, `UBOSkinning`, `UBOGlobal` | `cocos/rendering/define.ts` |
| `SkinningModel` | `cocos/3d/models/skinning-model.ts` |
| `MorphModel` | `cocos/3d/models/morph-model.ts` |
| `BakedSkinningModel` | `cocos/3d/models/baked-skinning-model.ts` |

---

## Bridging Natural Language Concepts to Code Entities

### Mapping Scene Concept → Code Entities

```mermaid
graph TD
    SceneGraph["Scene Graph (Node + MeshRenderer)"]
    RenderScene["RenderScene (cocos/render-scene/scene/render-scene.ts)"]
    Model["Model (cocos/render-scene/scene/model.ts)"]
    SubModel["SubModel (cocos/render-scene/scene/submodel.ts)"]
    Pass["Pass (cocos/render-scene/core/pass.ts)"]
    ProgramLib["ProgramLib (cocos/render-scene/core/program-lib.ts)"]
    GFX["GFX Device / PipelineState"]

    SceneGraph --> RenderScene
    RenderScene --> Model
    Model --> SubModel
    SubModel --> Pass
    Pass --> ProgramLib
    ProgramLib --> GFX
```

### Mapping Rendering Asset to Pipeline and GPU

```mermaid
graph LR
    EffectAsset["EffectAsset (.effect import)"]
    Material["Material (asset/material.ts)"]
    Passes["Pass Array"]
    ShaderLib["ProgramLib (Shader variant cache)"]
    PipelineState["PipelineState (GPU pipeline object)"]
    GPUDevice["GFX Device"]

    EffectAsset --> Material
    Material --> Passes
    Passes --> ShaderLib
    ShaderLib --> PipelineState
    PipelineState --> GPUDevice
```

---

# References

- `cocos/render-scene/scene/model.ts`  
- `cocos/render-scene/scene/submodel.ts`  
- `cocos/render-scene/core/pass.ts`  
- `cocos/render-scene/core/program-lib.ts`  
- `cocos/asset/assets/material.ts`  
- `cocos/asset/assets/effect-asset.ts`  
- `cocos/rendering/render-instanced-queue.ts`  
- `cocos/rendering/render-batched-queue.ts`  
- `cocos/rendering/define.ts`  
- `cocos/3d/models/skinning-model.ts`  
- `cocos/render-scene/core/memory-pools.ts`  
- `cocos/rendering/instanced-buffer.ts`  
- `editor/assets/effects/pipeline/planar-shadow.effect`  

Sources:  
[cocos/render-scene/scene/model.ts:1-220](),  
[cocos/render-scene/scene/submodel.ts:1-180](),  
[cocos/render-scene/core/pass.ts:1-180](),  
[cocos/render-scene/core/program-lib.ts:1-150](),  
[cocos/asset/assets/material.ts:60-160](),  
[cocos/asset/assets/effect-asset.ts:1-85](),  
[cocos/rendering/render-instanced-queue.ts:1-120](),  
[cocos/rendering/render-batched-queue.ts:1-130](),  
[cocos/rendering/define.ts:1-120](),  
[cocos/3d/models/skinning-model.ts:20-380](),  
[cocos/render-scene/core/memory-pools.ts](),  
[cocos/rendering/instanced-buffer.ts](),  
[editor/assets/effects/pipeline/planar-shadow.effect:1-63]()

---

# Page: Terrain Rendering

# Terrain Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/terrain/index.ts
- cocos/terrain/terrain-asset.ts
- cocos/terrain/terrain-lod.ts
- cocos/terrain/terrain.ts
- editor/assets/chunks/builtin/functionalities/sh.chunk
- editor/assets/chunks/common/common-define.chunk
- editor/assets/chunks/common/debug/debug-view-define.chunk
- editor/assets/chunks/common/graph-expression/base.chunk
- editor/assets/chunks/common/lighting/brdf.chunk
- editor/assets/chunks/common/lighting/functions.chunk
- editor/assets/chunks/common/math/coordinates.chunk
- editor/assets/chunks/common/math/number.chunk
- editor/assets/chunks/common/mesh/vat-animation.chunk
- editor/assets/chunks/common/mesh/vat-animation.chunk.meta
- editor/assets/chunks/common/texture/cubemap.chunk
- editor/assets/chunks/legacy/main-functions/general-vs.chunk
- editor/assets/chunks/legacy/shading-standard-base.chunk
- editor/assets/chunks/lighting-models/data-structures/lighting-intermediate-data.chunk
- editor/assets/chunks/lighting-models/data-structures/lighting-result.chunk
- editor/assets/chunks/lighting-models/lighting-flow/common-flow.chunk
- editor/assets/chunks/lighting-models/model-functions/standard-common.chunk
- editor/assets/chunks/lighting-models/model-functions/standard.chunk
- editor/assets/chunks/shading-entries/main-functions/render-to-scene/vs.chunk
- editor/assets/chunks/shading-entries/main-functions/render-to-shadowmap/fs.chunk
- editor/assets/chunks/shading-entries/main-functions/render-to-shadowmap/vs.chunk
- editor/assets/chunks/surfaces/data-structures/standard.chunk
- editor/assets/chunks/surfaces/default-functions/common-vs.chunk
- editor/assets/chunks/surfaces/default-functions/standard-fs.chunk
- editor/assets/chunks/surfaces/default-functions/toon-fs.chunk
- editor/assets/chunks/surfaces/effect-macros/common-macros.chunk
- editor/assets/chunks/surfaces/includes/common-fs.chunk
- editor/assets/chunks/surfaces/module-functions/debug-view.chunk
- editor/assets/chunks/surfaces/module-functions/standard-fs.chunk
- editor/assets/chunks/surfaces/module-functions/toon-fs.chunk
- editor/assets/effects/advanced/common-functions.chunk
- editor/assets/effects/advanced/eye.chunk
- editor/assets/effects/advanced/eye.effect
- editor/assets/effects/advanced/fabric.effect
- editor/assets/effects/advanced/hair.effect
- editor/assets/effects/advanced/water.effect
- editor/assets/effects/builtin-standard.effect
- editor/assets/effects/builtin-terrain.effect
- editor/assets/effects/builtin-toon.effect
- editor/assets/effects/builtin-unlit.effect
- editor/assets/effects/legacy/standard.effect
- editor/assets/effects/legacy/toon.effect
- editor/assets/effects/pipeline/copy-pass.effect
- editor/assets/effects/pipeline/deferred-lighting.effect
- editor/assets/effects/util/dcc/imported-metallic-roughness.effect
- editor/assets/effects/util/dcc/imported-specular-glossiness.effect
- editor/assets/effects/util/dcc/vat.meta
- editor/assets/effects/util/dcc/vat/houdini-fluid-v3-liquid.effect
- editor/assets/effects/util/dcc/vat/houdini-fluid-v3-liquid.effect.meta
- editor/assets/effects/util/dcc/vat/houdini-rigidbody-v2.effect
- editor/assets/effects/util/dcc/vat/houdini-rigidbody-v2.effect.meta
- editor/assets/effects/util/dcc/vat/houdini-softbody-v3.effect
- editor/assets/effects/util/dcc/vat/houdini-softbody-v3.effect.meta
- editor/assets/effects/util/dcc/vat/zeno-fluid-liquid.effect
- editor/assets/effects/util/dcc/vat/zeno-fluid-liquid.effect.meta
- editor/assets/tools/debug-view-runtime-control.ts
- editor/assets/tools/parsed-effect-info.json

</details>



This page covers the terrain rendering system: how terrain data is stored (`TerrainAsset`), how the terrain is divided into renderable chunks (`TerrainBlock`), how texture layers are blended using weight maps, how level-of-detail (LOD) is managed (`TerrainLod`), and how the `builtin-terrain.effect` shader executes chunk-based rendering. For the general scene model submission pipeline that terrain integrates into, see [Scene and Model Rendering](#3.4). For the GFX buffer and texture types used here, see [Graphics Abstraction Layer (GFX)](#3.1).

---

## System Overview

The terrain system is a chunk-based heightmap renderer. A single `Terrain` component owns a `TerrainAsset` (the binary data file) and subdivides the terrain surface into a grid of `TerrainBlock` instances. Each block is an independent renderable with its own vertex buffer, weight map texture, material, and LOD index buffer slice. The shared index buffer is managed by `TerrainLod`, which pre-generates all possible triangle index configurations for the four LOD levels.

All source lives under `cocos/terrain/` and is exported via `cocos/terrain/index.ts`.

**Class relationship diagram:**

```mermaid
classDiagram
    class Terrain {
        +TerrainAsset _asset
        +TerrainBlock[] _blocks
        +TerrainLod _lod
        +Buffer _sharedIndexBuffer
        +TerrainInfo info
        +TerrainLayer[] _layers
        +bool lodEnable
        +float LodBias
        +_getSharedIndexBuffer() Buffer
        +_getIndexData(key) TerrainIndexData
    }

    class TerrainAsset {
        +Uint16Array heights
        +Float32Array normals
        +Uint8Array weights
        +number[] layerBuffer
        +TerrainLayerInfo[] layerInfos
        +_loadNativeData(data)
        +_exportNativeData() Uint8Array
    }

    class TerrainBlock {
        +Terrain _terrain
        +TerrainRenderable _renderable
        +Texture2D _weightMap
        +number _lodLevel
        +TerrainLodKey _lodKey
        +build()
        +update()
        +_updateWeightMap()
        +_updateLevel(camPos)
        +_updateLod()
    }

    class TerrainRenderable {
        +Model _model
        +RenderingSubMesh _meshData
        +Material _currentMaterial
        +Pass _brushPass
        +_updateMaterial(block, init)
    }

    class TerrainLod {
        +TerrainIndexPool[] _bodyIndexPool
        +TerrainIndexPool[] _connecterIndexPool
        +TerrainIndexData[] _indexMap
        +Uint16Array _indexBuffer
        +getIndexData(key) TerrainIndexData
    }

    class TerrainLodKey {
        +number level
        +number north
        +number south
        +number west
        +number east
    }

    Terrain "1" --> "1" TerrainAsset
    Terrain "1" --> "*" TerrainBlock
    Terrain "1" --> "1" TerrainLod
    TerrainBlock "1" --> "1" TerrainRenderable
    TerrainBlock --> TerrainLodKey
    TerrainLod --> TerrainLodKey
```

Sources: [cocos/terrain/terrain.ts:401-500](), [cocos/terrain/terrain-asset.ts:262-280](), [cocos/terrain/terrain-lod.ts:34-58]()

---

## TerrainAsset — Binary Data Format

`TerrainAsset` (`cocos/terrain/terrain-asset.ts`) is a standard `Asset` subclass whose native binary payload holds all heightmap, normal, weight, and layer data. The payload is parsed in `_loadNativeData` and serialized in `_exportNativeData`.

### Binary Layout (version 8, current)

| Field | Type | Description |
|---|---|---|
| version | int32 | Format version tag, e.g. `TERRAIN_DATA_VERSION8 = 0x01010008` |
| tileSize | float64 | World-space size of one tile |
| blockCount | int32[2] | Grid dimensions `[x, z]` in blocks |
| weightMapSize | int16 | Weight texture resolution per block |
| lightMapSize | int16 | Light map resolution per block |
| heights | int16[] | `Uint16Array` of height samples (prefixed by count) |
| normals | float32[] | `Float32Array` of precomputed normals (added in v6) |
| weights | uint8[] | RGBA weight bytes for all blocks (prefixed by count) |
| layerBuffer | int16[] | Layer slot indices per block (4 per block, added in v2) |
| layerInfos | struct[] | Per-layer tile size, texture UUIDs, roughness, metallic (added in v3) |

Height values are stored as `uint16` and decoded as:

```
worldHeight = (storedValue - TERRAIN_HEIGHT_BASE) * TERRAIN_HEIGHT_FACTORY
```

where `TERRAIN_HEIGHT_BASE = 32768` and `TERRAIN_HEIGHT_FACTORY = 1.0 / 128.0`.

This gives a height range of approximately `[-256, 256]` world units.

Sources: [cocos/terrain/terrain-asset.ts:28-52](), [cocos/terrain/terrain-asset.ts:461-565]()

---

## Terrain Component Configuration

`TerrainInfo` and `TerrainLayer` are the two serializable configuration classes exposed to the inspector.

### TerrainInfo

Defined in [cocos/terrain/terrain.ts:59-127]().

| Property | Default | Description |
|---|---|---|
| `tileSize` | 1 | World units per tile edge |
| `blockCount` | [1, 1] | Number of blocks in X and Z |
| `weightMapSize` | 128 | Resolution of each block's weight texture |
| `lightMapSize` | 128 | Resolution of each block's light map |

Derived values:
- `tileCount` = `blockCount * TERRAIN_BLOCK_TILE_COMPLEXITY` (32 tiles per block side)
- `vertexCount` = `tileCount + 1`
- `size` = `blockCount * TERRAIN_BLOCK_TILE_COMPLEXITY * tileSize`

### TerrainLayer

Defined in [cocos/terrain/terrain.ts:133-174]().

| Property | Type | Description |
|---|---|---|
| `detailMap` | `Texture2D` | Albedo/color texture for this layer |
| `normalMap` | `Texture2D` | Normal map (used when `USE_NORMALMAP` is active) |
| `tileSize` | number | UV tiling factor (UVScale = `1.0 / tileSize`) |
| `metallic` | number | PBR metallic factor `[0, 1]` |
| `roughness` | number | PBR roughness factor `[0, 1]` |

Up to 256 layers may be defined globally (`TERRAIN_MAX_LAYER_COUNT = 256`), but each block may reference at most 4 (`TERRAIN_MAX_BLEND_LAYERS = 4`).

Sources: [cocos/terrain/terrain-asset.ts:28-42](), [cocos/terrain/terrain.ts:59-174]()

---

## TerrainBlock — The Rendering Unit

Each `TerrainBlock` represents a 32×32-tile (33×33-vertex) patch of terrain. On `build()`, the block:

1. Allocates a `Float32Array` of size `TERRAIN_BLOCK_VERTEX_SIZE × 33 × 33 = 8 × 1089` floats.
2. Fills it with position (XYZ), normal (XYZ), and UV (UV) per vertex.
3. Creates a GFX `Buffer` with usage `VERTEX | TRANSFER_DST`.
4. Constructs a `RenderingSubMesh` with the vertex buffer and the terrain's shared index buffer.
5. Creates a `scene.Model`, initializes its sub-model, and registers it with the scene's render scene.
6. Calls `_updateWeightMap()` and `_updateMaterial(true)`.

### Vertex Format

| Attribute | Format | Floats |
|---|---|---|
| `ATTR_POSITION` | `RGB32F` | 3 |
| `ATTR_NORMAL` | `RGB32F` | 3 |
| `ATTR_TEX_COORD` | `RG32F` | 2 |

Total: 8 floats = `TERRAIN_BLOCK_VERTEX_SIZE`

The vertex shader in `builtin-terrain.effect` applies only the translation component of `cc_matWorld`, not the full matrix, to preserve the terrain's pre-baked world-space positions:

```glsl
worldPos.x = cc_matWorld[3][0] + In.position.x;
worldPos.y = cc_matWorld[3][1] + In.position.y;
worldPos.z = cc_matWorld[3][2] + In.position.z;
```

Sources: [cocos/terrain/terrain.ts:429-481](), [editor/assets/effects/builtin-terrain.effect:70-87]()

### Block Lifecycle

```mermaid
flowchart TD
    A["TerrainBlock.build()"] --> B["_buildVertexData()"]
    B --> C["Create GFX vertex Buffer"]
    C --> D["_buildBoundingBox()"]
    D --> E["Create RenderingSubMesh\nshared index buffer"]
    E --> F["Create scene.Model"]
    F --> G["_updateWeightMap()"]
    G --> H["_updateMaterial(init=true)"]
    H --> I["_updateLodBuffer() + _updateIndexBuffer()"]

    J["TerrainBlock.update() per frame"] --> K["_updateMaterial(init=false)"]
    K --> L["setProperty() for each layer\ndetailMap, normalMap, UVScale, roughness, metallic"]

    M["Camera moves"] --> N["_updateLevel(camPos)"]
    N --> O["_updateLod()"]
    O --> P["_updateIndexBuffer()\nset firstIndex + indexCount on inputAssembler"]
```

Sources: [cocos/terrain/terrain.ts:429-481](), [cocos/terrain/terrain.ts:503-652](), [cocos/terrain/terrain.ts:670-696]()

---

## Weight Maps and Layer Blending

Each `TerrainBlock` that uses more than one layer has a weight map: a `Texture2D` with `PixelFormat.RGBA8888` at `weightMapSize × weightMapSize` resolution (default 128×128).

The RGBA channels encode blend weights for layers 0–3:
- **R** → Layer 0 weight
- **G** → Layer 1 weight
- **B** → Layer 2 weight
- **A** → Layer 3 weight

`_updateWeightMap()` reads from `Terrain.getWeight(x, y)` and packs the four weights into 8-bit channels. The texture is uploaded with `LINEAR` filtering and `CLAMP_TO_EDGE` wrap mode.

In the shader (`surface-fragment` in `builtin-terrain.effect`), blending is:

```glsl
vec4 w = texture(weightMap, uvw);  // read from block-space UV
baseColor += texture(detailMap0, uv0) * w.r;
baseColor += texture(detailMap1, uv1) * w.g;
baseColor += texture(detailMap2, uv2) * w.b;
baseColor += texture(detailMap3, uv3) * w.a;
```

UV for each layer is derived from the vertex's local XZ position scaled by `UVScale`:

```glsl
uv0 = FSInput_localPos.xz * UVScale.x;  // UVScale.x = 1.0 / layer.tileSize
```

The macro `LAYERS` (values 1–4) is set per-block at material creation time in `_getMaterialDefines()`, which allows the shader compiler to statically eliminate unused texture samples.

**Material macro table:**

| Macro | Source |
|---|---|
| `LAYERS` | `block.getMaxLayer() + 1` |
| `CC_USE_LIGHTMAP` | `0` (none), `1` (static), `2` (stationary) |
| `USE_NORMALMAP` | `terrain.useNormalMap` |
| `USE_PBR` | `terrain.usePBR` |

Sources: [cocos/terrain/terrain.ts:920-956](), [cocos/terrain/terrain.ts:871-885](), [editor/assets/effects/builtin-terrain.effect:89-213]()

---

## TerrainLod — Level-of-Detail

The LOD system is implemented in `cocos/terrain/terrain-lod.ts`. It uses a discrete 4-level scheme (`TERRAIN_LOD_LEVELS = 4`). Level 0 is full resolution (32×32 tiles), level 3 is the coarsest (4×4 tiles).

### LOD Key

`TerrainLodKey` encodes both the block's own level and the level of each of its four neighbors:

```
level   – this block's LOD level (0–3)
north   – north neighbor's level (≥ level)
south   – south neighbor's level (≥ level)
west    – west neighbor's level (≥ level)
east    – east neighbor's level (≥ level)
```

This five-tuple uniquely identifies the index configuration needed to render the block without T-junction cracks at LOD boundaries.

### Index Generation

`TerrainLod` pre-generates all valid `(level, north, south, west, east)` combinations at construction time. For each combination:

1. **Body indices** (`_bodyIndexPool[level]`) cover the interior tiles, leaving a one-step border for connectors.
2. **Connector strips** (`_connecterIndexPool`) are generated for each of the four edges (north/south/west/east), for each `(level, neighbor_level)` pair. They stitch the coarser neighbor edge vertices into the finer block edge using degenerate triangle fans.

All index data is accumulated into a single `Uint16Array` (`_indexBuffer`). Each `TerrainIndexData` records a `start` offset and `size` (index count) into this shared buffer. The `Terrain` component uploads this entire array once as the shared GFX index buffer.

### Per-Frame LOD Update

**Distance-based level selection (`_updateLevel`):**

```
d = min(distance(bbMin, camPos), distance(bbMax, camPos)) - terrain.LodBias
lodLevel = 0..maxLevel based on _LevelDistances thresholds
```

Level distances are pre-calculated from the block's geometric error metric (`_calcErrorMetrics` + `_calcLevelDistances`). The error metric is the maximum height deviation when a vertex is linearly interpolated from its neighbors at a given step size.

**Seam correction (`_updateLod`):**

After all blocks update their level, each block reads its neighbors' `_lodLevel` values. Neighbor levels are clamped to be at least `this._lodLevel`, then the resulting `TerrainLodKey` is looked up in `TerrainLod._indexMap`. If the key changed, `_updateIndexBuffer()` sets the `inputAssembler.firstIndex` and `inputAssembler.indexCount` on the sub-model.

**LOD data flow:**

```mermaid
flowchart LR
    CAM["Camera worldPosition"] --> UL["TerrainBlock._updateLevel(camPos)"]
    UL --> LD["_LevelDistances[] thresholds\n(per block, from error metrics)"]
    LD --> LL["_lodLevel (0..3)"]
    LL --> ULod["TerrainBlock._updateLod()\nread neighbor _lodLevel values"]
    ULod --> KEY["TerrainLodKey\n{level, north, south, west, east}"]
    KEY --> GID["TerrainLod.getIndexData(key)"]
    GID --> IB["TerrainIndexData\n{start, size}"]
    IB --> IA["SubModel inputAssembler\n.firstIndex / .indexCount"]
```

Sources: [cocos/terrain/terrain-lod.ts:59-509](), [cocos/terrain/terrain.ts:670-696](), [cocos/terrain/terrain.ts:969-1014]()

---

## builtin-terrain.effect — Shader

The terrain shader is at `editor/assets/effects/builtin-terrain.effect`. It follows the Cocos surface shader pattern.

### Techniques and Passes

| Pass name | Usage |
|---|---|
| `opaque` (default) | Forward opaque rendering |
| `forward-add` | Additional per-light contribution |
| `shadow-add` | Shadow map generation (cull mode: none) |
| `reflect-map` | Environment reflection capture |
| `deferred-forward` | Deferred pipeline fallback |

Sources: [editor/assets/effects/builtin-terrain.effect:3-54]()

### Uniform Block

```glsl
uniform Constants {
    vec4 UVScale;    // per-layer tile UV multipliers (1/tileSize each)
    vec4 metallic;   // per-layer metallic values
    vec4 roughness;  // per-layer roughness values
};
```

Sources: [editor/assets/effects/builtin-terrain.effect:56-62]()

### Texture Bindings

| Uniform | Default | Description |
|---|---|---|
| `weightMap` | black | RGBA blend weights for 4 layers |
| `detailMap0..3` | grey | Albedo textures for layers 0–3 |
| `normalMap0..3` | normal | Normal maps for layers 0–3 |

Sources: [editor/assets/effects/builtin-terrain.effect:13-21]()

### Shader Macros

| Macro | Effect |
|---|---|
| `LAYERS` | Compile-time constant (1–4): number of active layers |
| `USE_NORMALMAP` | Enables tangent-space normal blending |
| `USE_PBR` | Enables per-layer roughness/metallic blending |
| `CC_USE_LIGHTMAP` | Enables lightmap sampling (0=none, 1=static, 2=stationary) |

Sources: [editor/assets/effects/builtin-terrain.effect:64-67](), [editor/assets/effects/builtin-terrain.effect:90-91](), [editor/assets/effects/builtin-terrain.effect:147-148](), [editor/assets/effects/builtin-terrain.effect:175-176]()

### Fragment Shader Data Flow

```mermaid
flowchart TD
    UV["FSInput_localPos.xz"] --> UVSCALE["* UVScale.xyzw → uv0..uv3"]
    UVSCALE --> DM["texture(detailMap0..3, uv0..3)"]
    WM["texture(weightMap, block-UV)\n→ w.rgba"] --> BLEND["weighted sum of detail textures\n→ baseColor"]
    DM --> BLEND
    BLEND --> SRGB["SRGBToLinear(baseColor.rgb)\n→ surfaceData.baseColor"]

    UVSCALE --> NM["texture(normalMap0..3, uv0..3)"]
    WM --> NBLEND["weighted sum of normals\n→ baseNormal (USE_NORMALMAP)"]
    NM --> NBLEND
    NBLEND --> TS["CalculateNormalFromTangentSpace()\n→ surfaceData.worldNormal"]

    PBR["roughness[] + metallic[]\nweighted by w.rgba"] --> SD["surfaceData.roughness\nsurfaceData.metallic"]
```

Sources: [editor/assets/effects/builtin-terrain.effect:89-213]()

---

## Integration with the Rendering Pipeline

Each `TerrainBlock` creates a `scene.Model` and registers it with the scene's `RenderScene` via `renderScene.addModel()`. From that point, it is treated as a standard model by both the forward and deferred pipelines (see [Forward and Deferred Pipelines](#3.2) and [Custom Render Pipelines](#3.3)).

The `TerrainRenderable` (a `ModelRenderer` subclass) holds the `scene.Model` and the current `Material`. The material's effect asset is the `builtin-terrain` effect, looked up by its UUID (`TERRAIN_EFFECT_UUID = '1d08ef62-a503-4ce2-8b9a-46c90873f7d3'`).

Shadow casting uses the `shadow-add` pass (with `cullMode: none` for terrain). Lightmap support is handled through `Model.updateLightingmap()`, and the `TerrainBlockLightmapInfo` struct stores per-block UV offsets and scales into the lightmap atlas.

```mermaid
flowchart LR
    TA["TerrainAsset\n(binary .terrain file)"] --> TC["Terrain component\nonEnable / _buildImp()"]
    TC --> TB1["TerrainBlock [0,0]"]
    TC --> TB2["TerrainBlock [1,0]"]
    TC --> TBN["TerrainBlock [n,m]"]
    TB1 --> RM1["scene.Model\n(via RenderScene.addModel)"]
    TB2 --> RM2["scene.Model"]
    TBN --> RMN["scene.Model"]
    RM1 --> RS["RenderScene\n(pipeline culling & queuing)"]
    RM2 --> RS
    RMN --> RS
    RS --> FWD["Forward / Deferred Pipeline\nsubmits draw calls"]
```

Sources: [cocos/terrain/terrain.ts:780-793](), [cocos/terrain/terrain.ts:258-299](), [cocos/terrain/terrain.ts:52-53]()

---

## Key Constants Reference

Defined in `cocos/terrain/terrain-asset.ts` and `cocos/terrain/terrain-lod.ts`:

| Constant | Value | Meaning |
|---|---|---|
| `TERRAIN_BLOCK_TILE_COMPLEXITY` | 32 | Tiles per block edge |
| `TERRAIN_BLOCK_VERTEX_COMPLEXITY` | 33 | Vertices per block edge |
| `TERRAIN_BLOCK_VERTEX_SIZE` | 8 | Floats per vertex (pos3 + norm3 + uv2) |
| `TERRAIN_MAX_LAYER_COUNT` | 256 | Max globally defined texture layers |
| `TERRAIN_MAX_BLEND_LAYERS` | 4 | Max layers blended per block |
| `TERRAIN_HEIGHT_BASE` | 32768 | Zero-height reference in uint16 encoding |
| `TERRAIN_HEIGHT_FACTORY` | 1/128 | Scale factor for uint16 → world height |
| `TERRAIN_HEIGHT_FMIN` | ≈ −256 | Minimum encoded world height |
| `TERRAIN_HEIGHT_FMAX` | ≈ 255.99 | Maximum encoded world height |
| `TERRAIN_LOD_LEVELS` | 4 | Number of discrete LOD levels |
| `TERRAIN_LOD_TILES` | 32 | Tiles per block edge at level 0 |
| `TERRAIN_LOD_VERTS` | 33 | Vertices per block edge |

Sources: [cocos/terrain/terrain-asset.ts:28-52](), [cocos/terrain/terrain-lod.ts:25-32]()

---

# Page: Particle System

# Particle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DebugInfos.d.ts
- cocos/core/curves/bezier.ts
- cocos/core/curves/curve.ts
- cocos/core/curves/index.ts
- cocos/core/curves/keyframe-curve.ts
- cocos/core/curves/keys-shared-curves.ts
- cocos/core/curves/quat-curve.ts
- cocos/core/curves/real-curve-param.ts
- cocos/core/geometry/curve.ts
- cocos/particle-2d/motion-streak-2d.ts
- cocos/particle-2d/particle-simulator-2d.ts
- cocos/particle-2d/particle-system-2d-assembler.ts
- cocos/particle-2d/particle-system-2d.ts
- cocos/particle-2d/png-reader.ts
- cocos/particle-2d/tiff-reader.ts
- cocos/particle/animator/color-overtime.ts
- cocos/particle/animator/curve-range.ts
- cocos/particle/animator/force-overtime.ts
- cocos/particle/animator/gradient-range.ts
- cocos/particle/animator/limit-velocity-overtime.ts
- cocos/particle/animator/rotation-overtime.ts
- cocos/particle/animator/size-overtime.ts
- cocos/particle/animator/texture-animation.ts
- cocos/particle/animator/velocity-overtime.ts
- cocos/particle/burst.ts
- cocos/particle/deprecated.ts
- cocos/particle/emitter/shape-module.ts
- cocos/particle/enum.ts
- cocos/particle/index.ts
- cocos/particle/models/line-model.ts
- cocos/particle/models/particle-batch-model.ts
- cocos/particle/particle-culler.ts
- cocos/particle/particle-general-function.ts
- cocos/particle/particle-system.ts
- cocos/particle/renderer/particle-system-renderer-base.ts
- cocos/particle/renderer/particle-system-renderer-cpu.ts
- cocos/particle/renderer/particle-system-renderer-data.ts
- cocos/particle/renderer/particle-system-renderer-gpu.ts
- cocos/particle/renderer/trail.ts
- cocos/primitive/primitive.ts
- cocos/scene-graph/node-dev.ts
- cocos/scene-graph/prefab/prefab.ts
- editor/assets/chunks/builtin/internal/particle-vs-gpu.chunk
- [editor/assets/default_prefab/effects/Particle System.prefab](editor/assets/default_prefab/effects/Particle System.prefab)
- editor/assets/default_ui/atom.plist.meta
- editor/exports/particle-system-2d-utils.ts
- external/compression/ZipUtils.js
- tests/particle/capacity.test.ts

</details>



The Particle System in Cocos Creator is a powerful, modular, component-based framework designed for creating complex particle effects such as smoke, fire, sparks, and other dynamic visual phenomena. This page documents the architecture, key components, modules, and internal workings of the ParticleSystem component and its associated modules, focusing on both CPU and GPU rendering paths, vertex buffer management, animator modules, burst emission, trail rendering, and particle culling features.

---

## System Overview and Code Structure

At its core, the particle system is implemented by the `ParticleSystem` component (`cocos/particle/particle-system.ts:ParticleSystem`), which manages particle emission, updating, and rendering. Rendering is abstracted through the `ParticleSystemRenderer` interface, which selects between CPU and GPU implementations (`ParticleSystemRendererCPU` and `ParticleSystemRendererGPU`). The system further decomposes into modular animator modules that manipulate particle properties over their lifetime, along with emission shape modules, burst handling, trail generation, and culling logic.

### System-to-Code Mapping Diagram

```mermaid
flowchart TD
    "ParticleSystem[cocos/particle/particle-system.ts:ParticleSystem]" --> "Renderer[cocos/particle/renderer/particle-system-renderer-data.ts:ParticleSystemRenderer]"
    "Renderer" --> "CPU[cocos/particle/renderer/particle-system-renderer-cpu.ts:ParticleSystemRendererCPU]"
    "Renderer" --> "GPU[cocos/particle/renderer/particle-system-renderer-gpu.ts:ParticleSystemRendererGPU]"
    "ParticleSystem" --> "ShapeModule[cocos/particle/emitter/shape-module.ts:ShapeModule]"
    "ParticleSystem" --> "TrailModule[cocos/particle/renderer/trail.ts:TrailModule]"
    "ParticleSystem" --> "Burst[cocos/particle/burst.ts:Burst]"
    "ParticleSystem" --> "Culling[cocos/particle/particle-culler.ts:ParticleCuller]"
    "ParticleSystem" --> "AnimationModules"
    "AnimationModules" --> "ColorOverLifetime[cocos/particle/animator/color-overtime.ts:ColorOverLifetimeModule]"
    "AnimationModules" --> "SizeOvertime[cocos/particle/animator/size-overtime.ts:SizeOvertimeModule]"
    "AnimationModules" --> "VelocityOvertime[cocos/particle/animator/velocity-overtime.ts:VelocityOvertimeModule]"
    "AnimationModules" --> "ForceOvertime[cocos/particle/animator/force-overtime.ts:ForceOvertimeModule]"
    "AnimationModules" --> "LimitVelocityOvertime[cocos/particle/animator/limit-velocity-overtime.ts:LimitVelocityOvertimeModule]"
    "AnimationModules" --> "RotationOvertime[cocos/particle/animator/rotation-overtime.ts:RotationOvertimeModule]"
    "AnimationModules" --> "TextureAnimation[cocos/particle/animator/texture-animation.ts:TextureAnimationModule]"
    "AnimationModules" --> "NoiseModule[cocos/particle/animator/noise-module.ts:NoiseModule]"
```

### Key Code Entities

| Feature                    | Code Entity & Location                                                  |
|----------------------------|------------------------------------------------------------------------|
| Particle System Core        | `ParticleSystem` ([cocos/particle/particle-system.ts:71-1376]())       |
| Particle Renderer          | `ParticleSystemRenderer`, `ParticleSystemRendererCPU`, `ParticleSystemRendererGPU` ([cocos/particle/renderer/particle-system-renderer-data.ts:48-333](), [cocos/particle/renderer/particle-system-renderer-cpu.ts:173-799](), [cocos/particle/renderer/particle-system-renderer-gpu.ts:134-676]()) |
| Emission Shape             | `ShapeModule` ([cocos/particle/emitter/shape-module.ts:63-587]())       |
| Particle Bursts            | `Burst` ([cocos/particle/burst.ts:36-137]())                           |
| Trail Effects              | `TrailModule` ([cocos/particle/renderer/trail.ts:169-809]())            |
| Particle Culling           | `ParticleCuller` ([cocos/particle/particle-culler.ts:51-319]())         |
| Animator Modules           | Various modules (see Animation Modules section below)                   |
| Particle vertex buffer     | `ParticleBatchModel` ([cocos/particle/models/particle-batch-model.ts:50-644]()) |

Sources:
- [cocos/particle/particle-system.ts:71-1376]()
- [cocos/particle/renderer/particle-system-renderer-data.ts:48-333]()
- [cocos/particle/renderer/particle-system-renderer-cpu.ts:173-799]()
- [cocos/particle/renderer/particle-system-renderer-gpu.ts:134-676]()
- [cocos/particle/emitter/shape-module.ts:63-587]()
- [cocos/particle/renderer/trail.ts:169-809]()
- [cocos/particle/burst.ts:36-137]()
- [cocos/particle/particle-culler.ts:51-319]()
- [cocos/particle/models/particle-batch-model.ts:50-644]()


---

## Particle System Lifecycle and Update Flow

The `ParticleSystem` component orchestrates particles through these steps:

1. **Initialization:** Called during component `onLoad()`. Animation modules, burst lists, shape modules, and renderer initialization happen here. The renderer attaches a `ParticleBatchModel` to the scene ([cocos/particle/particle-system.ts:856-920](), [cocos/particle/renderer/particle-system-renderer-base.ts:66-150]()).

2. **Emission:** Emits particles based on rate and burst settings.

3. **Per-frame Update:** Each update cycle,
   - Particle lifetimes decrement.
   - Animator modules update particle properties such as color, size, velocity, rotation, force, limit velocity, texture frame, noise, etc.
   - Particles that expire get recycled.
   
4. **Rendering:** The updated particle data is committed to GPU buffers via the renderer, which uses either CPU or GPU particle simulation.

5. **Cleanup:** When the particle system stops, it clears all active particles.

### Lifecycle Sequence Diagram

```mermaid
sequenceDiagram
    participant PS as "ParticleSystem [particle-system.ts:ParticleSystem]"
    participant P as "Particle"
    participant Mod as "Animator Modules"
    participant R as "RendererBase"

    Note over PS: Initialization (onLoad)
    PS->>PS: onLoad()
    PS->>R: renderer.onInit(this)

    loop Per Frame Update
        PS->>PS: update(dt)
        PS->>P: emit new particles
        loop For each Particle
            P->>P: update lifetime, position, velocity, etc.
            Mod->>P: animate property changes over lifetime
            alt Particle alive
                PS->>R: update vertex data with particle properties
            else Particle dead
                PS->>P: recycle particle
            end
        end
        PS->>R: updateRenderData()
        PS->>R: beforeRender()
    end

    Note over PS: Stop and clear all particles
    PS->>PS: clear()
```

Sources:
- [cocos/particle/particle-system.ts:856-1356]()
- [cocos/particle/renderer/particle-system-renderer-base.ts:66-150]()


---

## Particle Emission and Burst

Particle emission is controlled primarily through the `rateOverTime`, `rateOverDistance`, and burst configuration arrays.

- **Continuous Emission:** Controlled by `rateOverTime` and `rateOverDistance`. If these are non-zero, particles will spawn continuously either based on elapsed time or travel distance ([cocos/particle/particle-system.ts:325-341]()).
  
- **Burst Emission:** Defined by a sequence of `Burst` objects that specify timed instantaneous emissions, allowing for multi-particle explosions or pulses ([cocos/particle/burst.ts:36-137]()).

### Emission Shape

The `ShapeModule` controls the spatial distribution and emission direction of particles. Supported shapes include Box, Sphere, Hemisphere, Cone, Circle, or Custom shapes.

The shape module provides flags to decide whether to emit particles from the volume or shell, and from the base or edge for cone or circle shapes ([cocos/particle/emitter/shape-module.ts:63-587]()).

### Emission Shape and Location Diagram

```mermaid
flowchart LR
    "ShapeModule" --- "ShapeType"
    "ShapeType" --> "Box"
    "ShapeType" --> "Sphere"
    "ShapeType" --> "Hemisphere"
    "ShapeType" --> "Cone"
    "ShapeType" --> "Circle"
    "ShapeType" --> "CustomShape"

    "ShapeModule" --- "EmitLocation"
    "EmitLocation" --> "Volume"
    "EmitLocation" --> "Shell"
    "EmitLocation" --> "Edge"
    "EmitLocation" --> "Base"
```

Sources:
- [cocos/particle/particle-system.ts:324-341]()
- [cocos/particle/burst.ts:40-137]()
- [cocos/particle/emitter/shape-module.ts:63-587]()


---

## Animator Modules (Overtime Property Modifiers)

Animator modules mutate particle properties progressively over their lifetimes, implementing diverse visual effects. Each module is an independent class implementing an interface allowing enable/disable and on-target binding.

### Supported Modules

| Animator Module                | Description                                     | Code Entity and Location                                    |
|-------------------------------|------------------------------------------------|------------------------------------------------------------|
| Color Over Lifetime            | Changes particle color over lifetime            | `ColorOverLifetimeModule` ([color-overtime.ts:31-102]())   |
| Size Over Time                 | Varies particle size over lifetime, optionally independently per axis | `SizeOvertimeModule` ([size-overtime.ts:44-178]())          |
| Velocity Over Time             | Modifies velocity overtime                       | `VelocityOvertimeModule` ([velocity-overtime.ts:48-172]()) |
| Force Over Time                | Applies external forces (gravity etc.)          | `ForceOvertimeModule` ([force-overtime.ts:45-137]())       |
| Limit Velocity Over Time       | Clamps particle velocity                          | `LimitVelocityOvertimeModule` ([limit-velocity-overtime.ts:47-172]()) |
| Rotation Over Time             | Adds rotation changes on xyz axes                | `RotationOvertimeModule` ([rotation-overtime.ts:46-218]()) |
| Texture Animation             | Alters texture frames over time for animated particles | `TextureAnimationModule` ([texture-animation.ts:76-309]())|
| Noise Module                  | Adds noise perturbations to position/velocity   | `NoiseModule` ([noise-module.ts]) (referenced but not fully shown) |

### Class Hierarchy Diagram of Animator Modules

```mermaid
classDiagram
    class "ParticleModuleBase[cocos/particle/particle.ts:ParticleModuleBase]" {
        +name: string
        +enable: boolean
        +bindTarget(target)
        +animate(particle, dt)
    }
    class "ColorOverLifetimeModule" {
        +color: GradientRange
    }
    class "SizeOvertimeModule" {
        +separateAxes: boolean
        +size: CurveRange
        +x: CurveRange
        +y: CurveRange
        +z: CurveRange
    }
    class "VelocityOvertimeModule" {
        +x: CurveRange
        +y: CurveRange
        +z: CurveRange
        +speedModifier: CurveRange
        +space: ParticleSpace
    }
    class "ForceOvertimeModule" {
        +x: CurveRange
        +y: CurveRange
        +z: CurveRange
        +space: ParticleSpace
    }
    class "LimitVelocityOvertimeModule" {}
    class "RotationOvertimeModule" {
        +separateAxes: boolean
        +x: CurveRange
        +y: CurveRange
        +z: CurveRange
    }
    class "TextureAnimationModule" {
        +numTilesX: number
        +numTilesY: number
        +animation: Animation
        +frameOverTime: CurveRange
        +cycleCount: number
    }
    class "TrailModule" {
        +mode: ParticleTrailMode
        +lifeTime: CurveRange
        +minParticleDistance: number
        +textureMode: ParticleTextureMode
        +widthFromParticle: boolean
        +colorFromParticle: boolean
    }
    "ParticleModuleBase" <|-- "ColorOverLifetimeModule"
    "ParticleModuleBase" <|-- "SizeOvertimeModule"
    "ParticleModuleBase" <|-- "VelocityOvertimeModule"
    "ParticleModuleBase" <|-- "ForceOvertimeModule"
    "ParticleModuleBase" <|-- "LimitVelocityOvertimeModule"
    "ParticleModuleBase" <|-- "RotationOvertimeModule"
    "ParticleModuleBase" <|-- "TextureAnimationModule"
```

Sources:
- [cocos/particle/animator/color-overtime.ts:31-84]()
- [cocos/particle/animator/size-overtime.ts:44-151]()
- [cocos/particle/animator/velocity-overtime.ts:48-172]()
- [cocos/particle/animator/force-overtime.ts:45-137]()
- [cocos/particle/animator/limit-velocity-overtime.ts:47-172]()
- [cocos/particle/animator/rotation-overtime.ts:46-185]()
- [cocos/particle/animator/texture-animation.ts:76-309]()
- [cocos/particle/renderer/trail.ts:169-809]()

---

## Trail Module

The `TrailModule` is a specialized animator module that dynamically constructs visual trails behind moving particles. It tracks particle positions over time and emits continuous geometry to render the trail effect.

### Trail Module Key Properties

- `enable`: whether trails are enabled.
- `mode`: controls trail calculation mode (per-particle or ribbon mode).
- `lifeTime`: curve controlling how long trails persist.
- `minParticleDistance`: minimum distance to add a new trail vertex.
- `space`: local or world.
- `widthFromParticle`, `colorFromParticle`: whether width and color come from the particle.
- `textureMode`, `widthRatio`, `colorOverTrail`: settings for texture and color over trail length.

### TrailSegment Class

Internally a `TrailSegment` manages a circular buffer of trail elements (positions, velocity, width, color, lifetime), and handles adding, iterating, and clearing trail vertices.

### Trail Module Properties Diagram

```mermaid
flowchart TD
    "TrailModule" --> "enable"
    "TrailModule" --> "mode"
    "TrailModule" --> "lifeTime"
    "TrailModule" --> "minParticleDistance"
    "TrailModule" --> "space"
    "TrailModule" --> "widthFromParticle"
    "TrailModule" --> "colorFromParticle"
    "TrailModule" --> "textureMode"
    "TrailModule" --> "widthRatio"
    "TrailModule" --> "colorOverTrail"
```

Sources:
- [cocos/particle/renderer/trail.ts:169-809]()


---

## Rendering Subsystem

The particle system renderer supports two main rendering paths:

### CPU-based Renderer: `ParticleSystemRendererCPU`

- Computes particle updates on CPU.
- Updates particle vertex data per frame.
- Supports all animation modules, including complex particle behavior.
- Uses `ParticleBatchModel` for vertex buffer and mesh management.
- Provides flexibility but limited in max particle count performance.

### GPU-based Renderer: `ParticleSystemRendererGPU`

- Performs particle update and animation calculation on GPU shaders using vertex textures.
- Requires hardware support (`maxVertexTextureUnits >= 8`, float texture support).
- Supports high particle counts and performance but with limitations (e.g., less complex CPU side logic).
- Uses structured vertex buffers and textures to fetch/update particle data.

### Renderer Architecture Diagram

```mermaid
flowchart TD
    "ParticleSystemRenderer" --> "ParticleSystemRendererCPU"
    "ParticleSystemRenderer" --> "ParticleSystemRendererGPU"
    "ParticleSystemRenderer" --> "renderMode"
    "ParticleSystemRenderer" --> "useGPU"
    "ParticleSystemRenderer" --> "alignSpace"
    "ParticleSystemRenderer" --> "particleMaterial"
    "ParticleSystemRenderer" --> "trailMaterial"
```

### Renderer Comparison Table

| Feature           | CPU Renderer (`ParticleSystemRendererCPU`)          | GPU Renderer (`ParticleSystemRendererGPU`)          |
|--------------------|----------------------------------------------------|-----------------------------------------------------|
| Max particle count | Moderate                                           | High                                                |
| Animation         | All modules supported                              | Limited (modules optimized for GPU)                 |
| Trail rendering    | Supported                                          | Supported                                            |
| Hardware          | None                                               | Requires vertex texture fetch and float texture support |
| Instance rendering | Supports vertex attribute instancing               | Supports vertex attribute instancing                |

### Vertex Buffer Management: ParticleBatchModel

The `ParticleBatchModel` class manages GPU vertex buffers used to render particles ([cocos/particle/models/particle-batch-model.ts]()).

- Supports instance and non-instance modes based on GPU features.
- Dynamically resizes buffers based on `capacity`.
- Provides attribute layout definition and manages `ArrayBuffer` for particle vertex attributes.
- For mesh-type render modes, handles vertex buffers with mesh data (positions, normals, UVs).
- Coordinates with `ParticleSystemRendererBase` for vertex attribute updates and data binding.

Sources:
- [cocos/particle/renderer/particle-system-renderer-data.ts:48-333]()
- [cocos/particle/renderer/particle-system-renderer-cpu.ts:173-799]()
- [cocos/particle/renderer/particle-system-renderer-gpu.ts:134-676]()
- [cocos/particle/models/particle-batch-model.ts:50-644]()

---

## Particle Culling

Particle culling is an optimization that skips simulation and rendering of particles when off-camera.

- Controlled by `ParticleSystem` properties `renderCulling` (boolean) and `cullingMode` ([cocos/particle/particle-system.ts:357-394]()).
- `ParticleCuller` class performs frustum checks and timing logic to pause or resume simulation based on visibility ([cocos/particle/particle-culler.ts:51-319]()).
  
### Culling Modes

| Mode              | Behavior                                               |
|-------------------|--------------------------------------------------------|
| Pause             | Stops updating particles when outside camera frustum, resumes when visible |
| PauseAndCatchup   | Pauses off-screen, but fast-forwards particle simulation when visible again |
| AlwaysSimulate    | Never pauses; particles always update regardless of camera visibility |

### Culling Mode Diagram

```mermaid
flowchart LR
    "ParticleSystem" --> "renderCulling"
    "ParticleSystem" --> "cullingMode"
    "renderCulling" --> "ParticleCuller"
    "cullingMode" --> "Pause"
    "cullingMode" --> "PauseAndCatchup"
    "cullingMode" --> "AlwaysSimulate"
```

Sources:
- [cocos/particle/particle-system.ts:357-394]()
- [cocos/particle/particle-culler.ts:51-319]()

---

## ParticleSystem Component Properties Summary

The `ParticleSystem` exposes numerous properties to configure:

| Category            | Properties (Code)                                                                                             | Description                                      |
|---------------------|-------------------------------------------------------------------------------------------------------------|------------------------------------------------|
| Core Settings       | `capacity`, `duration`, `loop`, `playOnAwake`                                                               | Max number of particles, lifetime, looping     |
| Emission            | `rateOverTime`, `rateOverDistance`, `bursts`                                                                | Continuous emission rate and burst settings     |
| Initial Particle    | `startColor`, `startSizeX`, `startSizeY`, `startSizeZ`, `startSpeed`, `startRotationX`, `startRotationY`, `startRotationZ`, `startLifetime` | Initial properties applied when particle spawns |
| Particle Space      | `simulationSpace`, `scaleSpace`                                                                              | Coordinate space of simulation and scale       |
| Shape Module        | `shapeModule`                                                                                                | Defines shape and volume of emitter             |
| Animation Modules   | `colorOverLifetimeModule`, `sizeOvertimeModule`, `velocityOvertimeModule`, `forceOvertimeModule`, `limitVelocityOvertimeModule`, `rotationOvertimeModule`, `textureAnimationModule`, `noiseModule` | Components controlling the particle behavior over time |
| Renderer            | `renderer` property controls CPU or GPU usage and rendering parameters, also controls mesh, material       | Selects renderer backend and materials          |
| Trail Module        | `trailModule` controls trail rendering                                                                      | Enables/disables particle trails                 |
| Culling             | `renderCulling`, `cullingMode`                                                                              | Controls whether particles update/render off screen |

Sources:
- [cocos/particle/particle-system.ts:80-767]()

---

## Integration with Scene and Rendering Pipeline

Particles are integrated in the scene graph as components attached to nodes. The `ParticleBatchModel` represents the particle geometry in the render scene.

### Scene Integration Diagram

```mermaid
flowchart TD
    Node --> ParticleSystem
    Node --> Transform
    ParticleSystem --> ParticleBatchModel
    ParticleBatchModel --> RenderScene
    RenderScene --> RenderPipeline
    ParticleSystem --> ParticleCuller
    ParticleCuller --> Camera
```

- The `ParticleSystem` inherits node transform, affecting particle positioning.
- The `ParticleBatchModel` holds vertex data and is registered with the scene for rendering.
- Culling uses the camera frustum to skip updates when particles are off-screen.

Sources:
- [cocos/particle/particle-system.ts:896-1123]()
- [cocos/particle/models/particle-batch-model.ts:50-644]()

---

## Usage Pattern

Typical usage involves:

1. Attaching a `ParticleSystem` component to a node.
2. Configuring emission properties, shape, bursts, and initial state parameters.
3. Enabling and configuring animator modules as needed for desired visual effects.
4. Selecting CPU or GPU renderer via `renderer.useGPU` and assigning appropriate materials.
5. Optionally enabling trail and particle culling for performance.
6. Controlling playback with methods like `play()`, `pause()`, and `stop()`.

---

## Performance Considerations and Recommendations

- Use the GPU renderer (`renderer.useGPU = true`) on supported devices to achieve higher performance with large particle counts.
- Reduce `capacity` to the minimum required for the visual effect.
- Enable `renderCulling` to stop rendering/updating when particles are off-screen.
- Disable unused animator modules to reduce per-frame calculations.
- For complex particles requiring CPU modules, fallback to CPU renderer.
- Avoid excessive simultaneous use of forces and noise modules in GPU mode as they might be unsupported.

---

## Conclusion

The Particle System in Cocos Creator provides a highly customizable and extensible framework for creating a broad spectrum of visual effects. Its modular architecture, flexible rendering backends, and comprehensive animator modules enable both straightforward and highly sophisticated particle behaviors. The system tightly integrates with the rendering pipeline via `ParticleBatchModel` and supports runtime performance optimizations such as GPU acceleration and particle culling.

---

# Summary Table: Key Classes and Their Roles

| Class Name                        | Role                                                              | Location                                    |
|---------------------------------|------------------------------------------------------------------|---------------------------------------------|
| `ParticleSystem`                 | Main component managing particle simulation, emission, modules   | cocos/particle/particle-system.ts:71-1376  |
| `ParticleSystemRenderer`         | Renderer managing rendering mode and materials                    | cocos/particle/renderer/particle-system-renderer-data.ts:48-334 |
| `ParticleSystemRendererCPU`      | CPU-based particle update and rendering                           | cocos/particle/renderer/particle-system-renderer-cpu.ts:173-920 |
| `ParticleSystemRendererGPU`      | GPU-accelerated particle update and rendering                     | cocos/particle/renderer/particle-system-renderer-gpu.ts:134-919 |
| `ParticleBatchModel`             | GPU vertex buffer and mesh manager for particle rendering        | cocos/particle/models/particle-batch-model.ts:50-831 |
| `ShapeModule`                   | Defines emission shape and direction                              | cocos/particle/emitter/shape-module.ts:63-661 |
| `Burst`                         | Defines burst emission events                                    | cocos/particle/burst.ts:36-137               |
| `TrailModule`                   | Manages particle trailing effects                                | cocos/particle/renderer/trail.ts:169-989    |
| `ParticleCuller`                | Performs particle culling based on camera visibility             | cocos/particle/particle-culler.ts:51-368    |
| Animator modules (various)       | Modify particle properties over lifetime                         | cocos/particle/animator/ (various files)   |

---

# Explanatory Notes on Particle Animation Data Flow

```mermaid
flowchart TD
  PS["ParticleSystem"] -->|Updates each particle| Particle
  Particle -->|Propagate changes| AnimModules(Animator Modules)
  AnimModules -->|Modify particle properties| Particle
  Particle -->|Sets vertex data| Renderer
  Renderer -->|Updates GPU buffers| ParticleBatchModel
  ParticleBatchModel -->|Submitted to| RenderScene
```

- The `ParticleSystem` holds an array of active `Particle` instances.
- Each frame, animator modules like color, size, or velocity modules modify particle attributes.
- Modified particle data populates vertex buffers managed by `ParticleBatchModel`.
- The rendering system submits these buffers to the GPU each frame.

Sources:
- [cocos/particle/particle-system.ts:1000-1100]()
- [cocos/particle/renderer/particle-system-renderer-cpu.ts:200-700]()
- [cocos/particle/models/particle-batch-model.ts:100-500]()


---

# References

- Particle System Core: [cocos/particle/particle-system.ts:71-1376]()
- Renderer Data and Interface: [cocos/particle/renderer/particle-system-renderer-data.ts:48-333]()
- CPU Particle Renderer: [cocos/particle/renderer/particle-system-renderer-cpu.ts:173-799]()
- GPU Particle Renderer: [cocos/particle/renderer/particle-system-renderer-gpu.ts:134-676]()
- Particle Batch Model (vertex buffers): [cocos/particle/models/particle-batch-model.ts:50-644]()
- Animation Modules: [cocos/particle/animator/color-overtime.ts:31-84](), [cocos/particle/animator/size-overtime.ts:44-151](), [cocos/particle/animator/velocity-overtime.ts:48-172](), [cocos/particle/animator/force-overtime.ts:45-137](), [cocos/particle/animator/limit-velocity-overtime.ts:47-172](), [cocos/particle/animator/rotation-overtime.ts:46-185](), [cocos/particle/animator/texture-animation.ts:76-309](), [cocos/particle/animator/noise-module.ts]()
- Trail Renderer: [cocos/particle/renderer/trail.ts:169-809]()
- Particle Burst: [cocos/particle/burst.ts:36-137]()
- Particle Culling: [cocos/particle/particle-culler.ts:51-319]()
- Emission Shape: [cocos/particle/emitter/shape-module.ts:63-587]()

---

This completes the comprehensive documentation for the Particle System (section 3.6).

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/assembler/graphics/webgl/graphics-assembler.ts
- cocos/2d/assembler/graphics/webgl/impl.ts
- cocos/2d/components/graphics.ts
- cocos/2d/components/label.ts
- cocos/2d/components/mask.ts
- cocos/2d/components/sprite.ts
- cocos/2d/components/ui-mesh-renderer.ts
- cocos/2d/framework/ui-renderer-manager.ts
- cocos/2d/framework/ui-renderer.ts
- cocos/2d/framework/ui-transform.ts
- cocos/2d/renderer/batcher-2d.ts
- cocos/2d/renderer/buffer-accessor.ts
- cocos/2d/renderer/draw-batch.ts
- cocos/2d/renderer/mesh-buffer.ts
- cocos/2d/renderer/stencil-manager.ts
- cocos/2d/renderer/vertex-format.ts
- cocos/core/platform/deprecated.ts
- cocos/core/platform/macro.ts
- cocos/ui/button.ts
- cocos/ui/editbox/edit-box-impl-base.ts
- cocos/ui/editbox/edit-box-impl.ts
- cocos/ui/editbox/edit-box.ts
- cocos/ui/layout.ts
- cocos/ui/page-view-indicator.ts
- cocos/ui/page-view.ts
- cocos/ui/progress-bar.ts
- cocos/ui/scroll-bar.ts
- cocos/ui/scroll-view.ts
- cocos/ui/slider.ts
- cocos/ui/toggle-container.ts
- cocos/ui/toggle.ts
- cocos/ui/widget-manager.ts
- cocos/ui/widget.ts
- native/cocos/2d/renderer/UIMeshBuffer.cpp
- native/cocos/2d/renderer/UIMeshBuffer.h
- native/cocos/2d/renderer/UIModelProxy.cpp
- native/cocos/2d/renderer/UIModelProxy.h
- tests/ui/mesh-buffer.test.ts

</details>



This page provides an overview of the 2D UI system in Cocos Engine: its component framework, how UI nodes are structured, and how the rendering pipeline drives them. It covers the TypeScript-side architecture and its native C++ bridge.

For the built-in UI component library (ScrollView, Button, Layout, EditBox, etc.) see [UI Components](#4.1). For a deep dive into the rendering pipeline internals (buffer management, batch merging, assemblers) see [UI Rendering](#4.2).

---

## Purpose and Scope

The 2D UI system handles all screen-space rendering. It is a distinct pipeline from the 3D scene: UI nodes live in a scene graph under a `Canvas` root (a `RenderRoot2D`), are laid out using `UITransform`, rendered via components that extend `UIRenderer`, and submitted to the GPU each frame by `Batcher2D`. The system must handle draw call batching, stencil-based masking, cascaded opacity, and—on native platforms—a C++ mirror of the entire rendering pipeline.

---

## High-Level Architecture

**UI System Module Map**

```mermaid
graph TD
    Canvas["RenderRoot2D (Canvas)"]
    Batcher["Batcher2D\n(batcher-2d.ts)"]
    UIRenderer["UIRenderer\n(ui-renderer.ts)"]
    UITransform["UITransform\n(ui-transform.ts)"]
    Sprite["Sprite\n(sprite.ts)"]
    Graphics["Graphics\n(graphics.ts)"]
    Mask["Mask\n(mask.ts)"]
    RenderData["RenderData\n(render-data.ts)"]
    DrawBatch["DrawBatch2D\n(draw-batch.ts)"]
    RenderEntity["RenderEntity\n(render-entity.ts)"]
    RenderDrawInfo["RenderDrawInfo\n(render-draw-info.ts)"]
    NativeBatcher["NativeBatcher2d\n(native-2d.ts)"]
    GFX["GFX Layer"]

    Canvas -->|"registered in"| Batcher
    Batcher -->|"walks scene, calls fillBuffers"| UIRenderer
    UIRenderer -->|"requires"| UITransform
    UIRenderer -->|"subclassed by"| Sprite
    UIRenderer -->|"subclassed by"| Graphics
    Mask -->|"owns"| Sprite
    Mask -->|"owns"| Graphics
    UIRenderer -->|"owns"| RenderEntity
    UIRenderer -->|"produces"| RenderData
    Batcher -->|"emits"| DrawBatch
    DrawBatch -->|"submitted to"| GFX
    RenderEntity -->|"holds"| RenderDrawInfo
    RenderEntity -->|"bridged to JSB"| NativeBatcher
    NativeBatcher -->|"mirrors TS batching on native"| GFX
```

Sources: [cocos/2d/renderer/batcher-2d.ts:88-165](), [cocos/2d/framework/ui-renderer.ts:116-119](), [cocos/2d/framework/ui-transform.ts:55-58](), [cocos/2d/renderer/draw-batch.ts:37-115](), [cocos/2d/renderer/render-entity.ts:43-53]()

---

## Core Framework Components

### UITransform

`UITransform` ([cocos/2d/framework/ui-transform.ts:55]()) is required on every UI node. It defines the 2D layout rectangle: `contentSize` (width × height) and `anchorPoint` (normalized 0–1). All `UIRenderer` subclasses declare `@requireComponent(UITransform)` ([cocos/2d/framework/ui-renderer.ts:117]()), making it an implicit dependency.

Key responsibilities:

| Method | Purpose |
|---|---|
| `contentSize` | Sets the bounding box size, fires `SIZE_CHANGED` [cocos/2d/framework/ui-transform.ts:69-87]() |
| `anchorPoint` | Sets the anchor, fires `ANCHOR_CHANGED` [cocos/2d/framework/ui-transform.ts:151-163]() |
| `priority` | Controls render sequence (deprecated since v3.1) [cocos/2d/framework/ui-transform.ts:216-234]() |
| `visibility` | Checks camera visibility bit-mask [cocos/2d/framework/ui-transform.ts:243-246]() |

### UIRenderer

`UIRenderer` ([cocos/2d/framework/ui-renderer.ts:119]()) is the abstract base class for every component that draws geometry. It extends `Renderer` and adds UI-specific behavior: blend state management, stencil stage tracking, cascaded color/opacity handling, and interaction with `Batcher2D`.

**Key properties and methods:**

| Member | Role |
|---|---|
| `color` | RGBA tint; changing it sets `colorDirty` [cocos/2d/framework/ui-renderer.ts:191-204]() |
| `customMaterial` | Overrides the default built-in material [cocos/2d/framework/ui-renderer.ts:177-184]() |
| `stencilStage` | Tracks this component's position in the stencil state machine [cocos/2d/framework/ui-renderer.ts:227]() |
| `renderData` | The `RenderData` object holding geometry [cocos/2d/framework/ui-renderer.ts:210]() |
| `_renderEntity` | The `RenderEntity` used as the JSB bridge to native [cocos/2d/framework/ui-renderer.ts:142]() |

Each `UIRenderer` registers and unregisters with `uiRendererManager` on enable/disable ([cocos/2d/framework/ui-renderer.ts:377-404]()).

---

## Built-in 2D Components

The engine ships several concrete `UIRenderer` subclasses and companion components. See [UI Components](#4.1) for full API detail.

**Component Inheritance**

```mermaid
classDiagram
    class UIRenderer {
        +color Color
        +customMaterial Material
        +stencilStage Stage
        +renderData RenderData
        +fillBuffers(render)
    }
    class Sprite {
        +spriteFrame SpriteFrame
        +type SpriteType
        +fillType FillType
    }
    class Graphics {
        +lineWidth number
        +strokeColor Color
        +fillColor Color
    }
    class Label {
        +string string
        +horizontalAlign HorizontalTextAlignment
        +cacheMode CacheMode
    }
    class Mask {
        +type MaskType
        +inverted bool
    }
    UIRenderer <|-- Sprite
    UIRenderer <|-- Graphics
    UIRenderer <|-- Label
    Mask ..> Sprite : uses
    Mask ..> Graphics : uses
```

Sources: [cocos/2d/components/sprite.ts:171-174](), [cocos/2d/components/graphics.ts:62-65](), [cocos/2d/components/mask.ts:116-127](), [cocos/2d/components/label.ts:180-185]()

### Sprite

`Sprite` ([cocos/2d/components/sprite.ts:171]()) renders a `SpriteFrame`. It supports four render types via `SpriteType`: `SIMPLE`, `SLICED`, `TILED`, and `FILLED` ([cocos/2d/components/sprite.ts:47-84]()). Material selection is driven by `InstanceMaterialType` ([cocos/2d/framework/ui-renderer.ts:62-107]()).

### Graphics

`Graphics` ([cocos/2d/components/graphics.ts:62]()) exposes a canvas-like vector drawing API. It holds an `Impl` object ([cocos/2d/components/graphics.ts:205]()) that accumulates path commands. On native platforms, it uses `NativeUIModelProxy` ([cocos/2d/components/graphics.ts:242]()) to bridge the model data.

### Mask

`Mask` ([cocos/2d/components/mask.ts:116]()) is a non-rendering wrapper component. It uses a child `Sprite` or `Graphics` component to act as the stencil shape ([cocos/2d/components/mask.ts:148-170]()). It manages the `stencilStage` to toggle between `ENTER_LEVEL` and `ENTER_LEVEL_INVERTED` ([cocos/2d/components/mask.ts:187]()).

---

## Rendering Pipeline Overview

Each frame, `Batcher2D.update()` is the top-level entry point for the TypeScript pipeline.

**Per-Frame Rendering Flow**

```mermaid
sequenceDiagram
    participant B as "Batcher2D"
    participant Node as "Node (walk)"
    participant UR as "UIRenderer"
    participant SM as "StencilManager"
    participant DB as "DrawBatch2D"

    B->>Node: walk(rootNode)
    loop "Traversal"
        Node->>UR: _handleUIRenderer()
        UR->>B: commitComp()
        B->>SM: getStencilStage()
        B->>B: autoMergeBatches()
        B->>DB: fillPasses()
    end
```

Sources: [cocos/2d/renderer/batcher-2d.ts:906-980](), [cocos/2d/renderer/batcher-2d.ts:678-743]()

### Scene Graph Walk

`Batcher2D.walk(node)` ([cocos/2d/renderer/batcher-2d.ts:906]()) performs a depth-first traversal. At each node it computes cascaded opacity and calls `_handleUIRenderer()` ([cocos/2d/renderer/batcher-2d.ts:939]()) if a renderer is present.

### Batch Merging

`autoMergeBatches()` ([cocos/2d/renderer/batcher-2d.ts:678]()) is called whenever a state change is detected. A new batch is started when the material, texture, or stencil stage changes ([cocos/2d/renderer/batcher-2d.ts:705-720]()).

---

## Native Bridge (JSB)

On native platforms, the TypeScript `Batcher2D` delegates its work to `NativeBatcher2d`. Shared memory buffers avoid per-frame serialization cost.

**TypeScript ↔ Native Bridge**

```mermaid
graph LR
    subgraph "TypeScript Space"
        TSEntity["RenderEntity\n(render-entity.ts)"]
        TSDrawInfo["RenderDrawInfo\n(render-draw-info.ts)"]
        TSMeshBuf["MeshBuffer\n(mesh-buffer.ts)"]
    end
    subgraph "Native Space"
        NativeEntity["NativeRenderEntity\n(RenderEntity.cpp)"]
        NativeDrawInfo["NativeRenderDrawInfo\n(RenderDrawInfo.cpp)"]
        NativeMeshBuf["NativeUIMeshBuffer\n(UIMeshBuffer.cpp)"]
    end

    TSEntity -->|"_nativeObj"| NativeEntity
    TSDrawInfo -->|"_attrSharedBuffer"| NativeDrawInfo
    TSMeshBuf -->|"_nativeObj"| NativeMeshBuf
```

Sources: [cocos/2d/renderer/render-entity.ts:73](), [cocos/2d/renderer/render-draw-info.ts:75](), [cocos/2d/renderer/mesh-buffer.ts:187-196](), [cocos/2d/renderer/native-2d.ts:29-47]()

### RenderEntity

`RenderEntity` ([cocos/2d/renderer/render-entity.ts:73]()) is created by every `UIRenderer` and acts as the shared-memory bridge. It uses `_uint8SharedBuffer` to sync attributes to native code ([cocos/2d/renderer/render-entity.ts:108]()).

### RenderDrawInfo

`RenderDrawInfo` ([cocos/2d/renderer/render-draw-info.ts:75]()) carries per-draw-call geometry pointers. It uses a shared `ArrayBuffer` (`_attrSharedBuffer`) to communicate vertex/index offsets and material data to the native renderer ([cocos/2d/renderer/render-draw-info.ts:110]()).

---

## Key Classes at a Glance

| Class | File | Role |
|---|---|---|
| `UITransform` | `cocos/2d/framework/ui-transform.ts` | Size, anchor, coordinate conversion |
| `UIRenderer` | `cocos/2d/framework/ui-renderer.ts` | Base for all rendering UI components |
| `Sprite` | `cocos/2d/components/sprite.ts` | Texture quad rendering |
| `Graphics` | `cocos/2d/components/graphics.ts` | Vector/path rendering |
| `Mask` | `cocos/2d/components/mask.ts` | Stencil-based clipping |
| `Batcher2D` | `cocos/2d/renderer/batcher-2d.ts` | Main 2D rendering flow driver |
| `MeshBuffer` | `cocos/2d/renderer/mesh-buffer.ts` | Manages vertex/index arrays for batching |
| `RenderEntity` | `cocos/2d/renderer/render-entity.ts` | JSB bridge entity for UI components |
| `StencilManager` | `cocos/2d/renderer/stencil-manager.ts` | Manages the UI stencil stack |

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/assembler/label/bmfontUtils.ts
- cocos/2d/assembler/label/font-utils.ts
- cocos/2d/assembler/label/index.ts
- cocos/2d/assembler/label/letter-font.ts
- cocos/2d/assembler/label/text-layout.ts
- cocos/2d/assembler/label/text-output-data.ts
- cocos/2d/assembler/label/text-processing.ts
- cocos/2d/assembler/label/text-style.ts
- cocos/2d/assembler/label/ttfUtils.ts
- cocos/2d/assets/bitmap-font.ts
- cocos/2d/components/rich-text.ts
- cocos/2d/framework/canvas.ts
- cocos/2d/renderer/i-batcher.ts
- cocos/rendering/render-pipeline.ts
- cocos/ui/button.ts
- cocos/ui/editbox/edit-box-impl-base.ts
- cocos/ui/editbox/edit-box-impl.ts
- cocos/ui/editbox/edit-box.ts
- cocos/ui/layout.ts
- cocos/ui/page-view-indicator.ts
- cocos/ui/page-view.ts
- cocos/ui/progress-bar.ts
- cocos/ui/scroll-bar.ts
- cocos/ui/scroll-view.ts
- cocos/ui/slider.ts
- cocos/ui/toggle-container.ts
- cocos/ui/toggle.ts
- cocos/ui/widget-manager.ts
- cocos/ui/widget.ts
- cocos/video/assets/video-clip.ts
- cocos/video/video-downloader.ts
- cocos/video/video-player-enums.ts
- cocos/video/video-player-impl-manager.ts
- cocos/video/video-player-impl-web.ts
- cocos/video/video-player-impl.ts
- cocos/video/video-player.ts
- cocos/web-view/web-view-enums.ts
- cocos/web-view/web-view-impl-manager.ts
- cocos/web-view/web-view-impl-web.ts
- cocos/web-view/web-view-impl.ts
- cocos/web-view/web-view.ts
- exports/webview.ts
- native/cocos/bindings/jswrapper/jsvm-v8-backend/callback_queue-inl.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/callback_queue.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/js_native_api_v8.cc
- native/cocos/bindings/jswrapper/jsvm-v8-backend/js_native_api_v8.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/js_native_api_v8_internals.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/jsvm.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/jsvm_types.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/node_version.h
- native/cocos/bindings/jswrapper/jsvm-v8-backend/util.cc
- native/cocos/platform/android/java/src/com/cocos/lib/CocosEditBoxActivity.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosHttpURLConnection.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosWebView.java
- native/cocos/platform/android/java/src/com/cocos/lib/GlobalObject.java
- native/cocos/platform/android/libcocos2dx/src/main/res/values-zh-rCN/strings.xml
- native/cocos/platform/android/libcocos2dx/src/main/res/values/strings.xml
- native/cocos/ui/edit-box/EditBox-android.cpp
- native/cocos/ui/edit-box/EditBox-ios.mm
- native/cocos/ui/edit-box/EditBox-mac.mm
- native/cocos/ui/edit-box/EditBox-win32.cpp
- native/cocos/ui/edit-box/EditBox.h
- native/cocos/ui/videoplayer/VideoPlayer-ios.mm
- native/cocos/ui/videoplayer/VideoPlayer-java.cpp
- native/cocos/ui/videoplayer/VideoPlayer.h
- platforms/minigame/platforms/wechat/wrapper/engine/VideoPlayer.js
- platforms/native/builtin/jsb-adapter/HTMLCanvasElement.js
- platforms/native/engine/jsb-videoplayer.js
- platforms/native/engine/jsb-webview.js
- tests/ui/text-utils.test.ts

</details>



This page describes the built-in UI component library in Cocos Engine: the individual component classes, their properties, event models, and how they relate to each other. It covers interactive widgets (Button, Toggle, Slider, etc.), layout management, text input, scrolling containers, platform-specific views, and the foundational components (Canvas, Widget) that anchor the UI system to the scene graph.

For the rendering pipeline that drives these components — including `Batcher2D`, `RenderData`, and `MeshBuffer` — see [UI Rendering](#4.2).

---

## Architecture Overview

All UI components attach to `Node` objects in the scene graph. Two foundational non-rendering components establish the coordinate and constraint system; the rest extend either a plain component base or a rendering base.

**UI Component Class Hierarchy**

```mermaid
classDiagram
    class "Component" {
        +node: Node
        +onLoad()
        +onEnable()
        +update(dt)
    }
    class "UIRenderer" {
        +color: Color
        +markForUpdateRenderData()
    }
    class "UITransform" {
        +contentSize: Size
        +anchorPoint: Vec2
        +getBoundingBox()
        +convertToNodeSpace()
    }
    class "Widget" {
        +isAlignTop: bool
        +isAlignBottom: bool
        +isAlignLeft: bool
        +isAlignRight: bool
        +updateAlignment()
    }
    class "Canvas" {
        +cameraComponent: Camera
        +alignCanvasWithScreen()
    }
    class "Button" {
        +normalSprite: SpriteFrame
        +clickEvents: EventHandler[]
        +_onTouchEnded()
    }
    class "Toggle" {
        +isChecked: bool
        +checkEvents: EventHandler[]
    }
    class "Slider" {
        +progress: number
        +slideEvents: EventHandler[]
    }
    class "ProgressBar" {
        +progress: number
        +totalLength: number
    }
    class "Layout" {
        +type: LayoutType
        +resizeMode: ResizeMode
        +updateLayout()
    }
    class "ScrollView" {
        +horizontal: bool
        +vertical: bool
        +scrollEvents: EventHandler[]
    }
    class "ScrollBar" {
        +direction: Direction
        +scrollView: ScrollView
    }
    class "EditBox" {
        +string: string
        +maxLength: number
        +editingEvents: EventHandler[]
    }
    class "PageView" {
        +currentPageIndex: number
        +pageEvents: EventHandler[]
    }

    Component <|-- UIRenderer
    Component <|-- UITransform
    Component <|-- Widget
    Component <|-- Canvas
    UIRenderer <|-- Button
    UIRenderer <|-- Toggle
    UIRenderer <|-- Slider
    UIRenderer <|-- ProgressBar
    UIRenderer <|-- ScrollView
    UIRenderer <|-- EditBox
    UIRenderer <|-- PageView
    Component <|-- ScrollBar
    Component <|-- Layout
```

Sources: [cocos/2d/framework/ui-transform.ts:47-50](), [cocos/2d/framework/widget.ts:57-60](), [cocos/2d/framework/canvas.ts:59-60](), [cocos/ui/button.ts:80-82](), [cocos/ui/toggle.ts:52-54](), [cocos/ui/slider.ts:60-62](), [cocos/ui/progress-bar.ts:60-62](), [cocos/ui/layout.ts:135-137](), [cocos/ui/scroll-view.ts:231-236](), [cocos/ui/scroll-bar.ts:58-60](), [cocos/ui/editbox/edit-box.ts:71-77](), [cocos/ui/page-view.ts:77-79]()

---

## Foundational Components

### UITransform

**File:** `cocos/2d/framework/ui-transform.ts`

`UITransform` is a non-rendering component that every UI node must carry. It defines the rectangular coordinate space for a node within the 2D UI canvas.

| Property | Type | Description |
|---|---|---|
| `contentSize` | `Size` | Width and height of the node's bounding rectangle |
| `anchorPoint` | `Vec2` | Pivot point, normalized `(0,0)` to `(1,1)` |
| `priority` | `number` | Rendering sort order within siblings |

Key methods:
- `getBoundingBox()` — Returns the axis-aligned bounding box in parent space.
- `convertToNodeSpaceAR()` — Converts a world-space point into the node's local space.
- `hitTest()` — Tests whether a world-space point lies inside this component's rectangle.

### Widget

**File:** `cocos/2d/framework/widget.ts`

`Widget` implements **constraint-based alignment** — it stretches or anchors a node's edges or center to its parent's boundaries, updating whenever the parent size changes.

| Property | Type | Description |
|---|---|---|
| `isAlignTop/Bottom/Left/Right` | `bool` | Enable alignment to the corresponding parent edge |
| `top/bottom/left/right` | `number` | Pixel or percentage offset from the aligned edge |
| `alignMode` | `AlignMode` | `ONCE`, `ON_WINDOW_RESIZE`, or `ALWAYS` |

`updateAlignment()` is called internally by `WidgetManager` (a system-level singleton) to refresh positions [cocos/ui/widget-manager.ts:50-55]().

### Canvas

**File:** `cocos/2d/framework/canvas.ts`

`Canvas` is the root component for any UI hierarchy [cocos/2d/framework/canvas.ts:43-45](). It attaches to the root UI node and coordinates with the camera system to render all descendant UI components into screen space. 

`alignCanvasWithScreen` ensures the canvas dimensions stay in sync with the display resolution [cocos/2d/framework/canvas.ts:108-112]().

Sources: [cocos/2d/framework/canvas.ts:59-60](), [cocos/2d/framework/widget.ts:57-60](), [cocos/ui/widget-manager.ts:35-40]()

---

## Event Handler Model

All interactive UI components share the same event dispatch mechanism: an array of `EventHandler` objects, each naming a target `Node`, component name, method name, and optional custom data [cocos/scene-graph/component-event-handler.ts:38-42]().

**EventHandler Dispatch Flow**

```mermaid
sequenceDiagram
    participant "TouchSystem" as TS
    participant "Button._onTouchEnded()" as B
    participant "EventHandler.emitEvents()" as EH
    participant "UserComponent.onButtonClick()" as UC

    TS->>B: touch ended on node
    B->>B: "validate state transition"
    B->>EH: "emitEvents(clickEvents, event)"
    EH->>UC: "node.getComponent(compName)[handler](customData, event)"
```

Sources: [cocos/scene-graph/component-event-handler.ts:38-42](), [cocos/ui/button.ts:580-585]()

---

## Interactive Components

### Button

**File:** `cocos/ui/button.ts`

`Button` handles touch input and drives a state machine across four visual states: `NORMAL`, `PRESSED`, `HOVER`, and `DISABLED` [cocos/ui/button.ts:98-112](). Transitions can be `NONE`, `COLOR`, `SPRITE`, or `SCALE` [cocos/ui/button.ts:84-96]().

### Toggle and ToggleGroup

**Files:** `cocos/ui/toggle.ts`, `cocos/ui/toggle-container.ts`

`Toggle` is a checkbox-like component with `isChecked: boolean` [cocos/ui/toggle.ts:75-77](). `ToggleContainer` (formerly `ToggleGroup`) manages mutual exclusivity among sibling `Toggle` components [cocos/ui/toggle-container.ts:44-46]().

### Slider

**File:** `cocos/ui/slider.ts`

`Slider` presents a draggable handle on a track. `progress` ranges from `0` to `1` [cocos/ui/slider.ts:114-116]().

### ProgressBar

**File:** `cocos/ui/progress-bar.ts`

`ProgressBar` displays a `progress` value between `0` and `1` [cocos/ui/progress-bar.ts:121-123](). Modes include `HORIZONTAL`, `VERTICAL`, and `FILLED` [cocos/ui/progress-bar.ts:44-58]().

### EditBox

**File:** `cocos/ui/editbox/edit-box.ts`

`EditBox` presents a text-input field. On mobile it invokes native keyboards; on web it uses HTML `<input>` or `<textarea>` [cocos/ui/editbox/edit-box-impl.ts:92-93]().

| Property | Description |
|---|---|
| `string` | Current text value [cocos/ui/editbox/edit-box.ts:87-89]() |
| `inputMode` | `ANY`, `EMAIL_ADDR`, `NUMERIC`, etc. [cocos/ui/editbox/edit-box.ts:232-234]() |
| `inputFlag` | `PASSWORD`, `SENSITIVE`, etc. [cocos/ui/editbox/edit-box.ts:208-210]() |

The implementation is abstracted via `EditBoxImpl` [cocos/ui/editbox/edit-box-impl.ts:60-65]() and native bridges such as `EditBox-ios.mm` [native/cocos/ui/edit-box/EditBox-ios.mm:53-57]() and `EditBox-android.cpp`.

Sources: [cocos/ui/editbox/edit-box.ts:71-77](), [cocos/ui/editbox/edit-box-impl.ts:60-65](), [native/cocos/ui/edit-box/EditBox-ios.mm:70-76]()

---

## Layout and Scrolling

### Layout

**File:** `cocos/ui/layout.ts`

`Layout` automatically arranges child nodes into rows, columns, or a grid [cocos/ui/layout.ts:135-137](). 
- `LayoutType`: `NONE`, `HORIZONTAL`, `VERTICAL`, `GRID` [cocos/ui/layout.ts:50-65]().
- `ResizeMode`: `NONE`, `CONTAINER`, `CHILDREN` [cocos/ui/layout.ts:71-82]().

### ScrollView

**File:** `cocos/ui/scroll-view.ts`

`ScrollView` provides a viewport with momentum scrolling [cocos/ui/scroll-view.ts:223-229](). It manages a `content` node and optional `ScrollBar` instances.

**ScrollView Internal Structure**

```mermaid
graph TD
    SV["ScrollView\n(cocos/ui/scroll-view.ts)"]
    VN["viewport Node"]
    CN["content Node"]
    HSB["horizontal ScrollBar\n(cocos/ui/scroll-bar.ts)"]
    VSB["vertical ScrollBar\n(cocos/ui/scroll-bar.ts)"]

    SV -->|"references"| VN
    SV -->|"references"| CN
    SV -->|"optional"| HSB
    SV -->|"optional"| VSB
    VN -->|"clips"| CN
```

Sources: [cocos/ui/scroll-view.ts:231-236](), [cocos/ui/scroll-bar.ts:58-60]()

### PageView

**File:** `cocos/ui/page-view.ts`

`PageView` extends scrolling to full-page snapping [cocos/ui/page-view.ts:71-75](). Each child of the content node is treated as a page.

---

## RichText and Text Rendering

### RichText

**File:** `cocos/2d/components/rich-text.ts`

`RichText` renders formatted text using XML-like tags. It uses a `labelPool` and `imagePool` to manage internal `Label` and `Sprite` nodes for performance [cocos/2d/components/rich-text.ts:58-79]().

### Label Utilities

**Files:** `cocos/2d/assembler/label/ttfUtils.ts`, `cocos/2d/assembler/label/bmfontUtils.ts`

UI text rendering is handled by specialized assemblers:
- `TTFUtils`: Handles System and TTF fonts, managing canvas-based text generation [cocos/2d/assembler/label/ttfUtils.ts:37-45]().
- `BmfontUtils`: Handles Bitmap fonts, calculating quad vertex data from font atlases [cocos/2d/assembler/label/bmfontUtils.ts:49-57]().
- `TextProcessing`: A singleton that performs text wrapping, alignment, and vertex data generation [cocos/2d/assembler/label/text-processing.ts:77-80]().

Sources: [cocos/2d/components/rich-text.ts:151-157](), [cocos/2d/assembler/label/ttfUtils.ts:114-120](), [cocos/2d/assembler/label/text-processing.ts:141-149]()

---

## Platform-Specific Components

### VideoPlayer

**File:** `cocos/video/video-player.ts`

`VideoPlayer` renders native video elements [cocos/video/video-player.ts:38-45]().
- Web: Uses `VideoPlayerImplWeb` to wrap an HTML `<video>` tag [cocos/video/video-player-impl-web.ts:45-50]().
- Native: Bridges to iOS/Android players via `VideoPlayer.h` and platform implementations [native/cocos/ui/videoplayer/VideoPlayer-ios.mm]().

### WebView

**File:** `cocos/web-view/web-view.ts`

`WebView` embeds a native web browser view [cocos/web-view/web-view.ts:38-40](). It supports loading URLs and evaluating JavaScript within the web context.

Sources: [cocos/video/video-player.ts:51-51](), [cocos/video/video-player-impl-web.ts:45-45](), [cocos/web-view/web-view.ts:45-47]()

---

## Component Interaction Map

```mermaid
graph LR
    subgraph "cocos/2d/framework"
        UT["UITransform\nui-transform.ts"]
        W["Widget\nwidget.ts"]
        WM["WidgetManager\nwidget-manager.ts"]
        CA["Canvas\ncanvas.ts"]
    end

    subgraph "cocos/ui"
        BT["Button\nbutton.ts"]
        TG["Toggle\ntoggle.ts"]
        TC["ToggleContainer\ntoggle-container.ts"]
        SL["Slider\nslider.ts"]
        PB["ProgressBar\nprogress-bar.ts"]
        LY["Layout\nlayout.ts"]
        SV["ScrollView\nscroll-view.ts"]
        SB["ScrollBar\nscroll-bar.ts"]
        EB["EditBox\neditbox/edit-box.ts"]
        PV["PageView\npage-view.ts"]
    end

    subgraph "cocos/video"
        VP["VideoPlayer\nvideo-player.ts"]
    end

    subgraph "cocos/scene-graph"
        EH["EventHandler\ncomponent-event-handler.ts"]
    end

    W --> WM
    SV --> SB
    TG --> TC
    BT --> EH
    SV --> EH
    EB --> EH
    VP --> EH
```

Sources: [cocos/2d/framework/widget-manager.ts:35-40](), [cocos/ui/scroll-view.ts:32-35](), [cocos/ui/button.ts:32-35](), [cocos/scene-graph/component-event-handler.ts:38-42]()

---

# Page: UI Rendering

# UI Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/assembler/graphics/webgl/graphics-assembler.ts
- cocos/2d/assembler/graphics/webgl/impl.ts
- cocos/2d/assembler/label/bmfont.ts
- cocos/2d/assembler/label/letter.ts
- cocos/2d/assembler/label/ttf.ts
- cocos/2d/assembler/sprite/bar-filled.ts
- cocos/2d/assembler/sprite/radial-filled.ts
- cocos/2d/assembler/sprite/simple.ts
- cocos/2d/assembler/sprite/sliced.ts
- cocos/2d/assembler/sprite/tiled.ts
- cocos/2d/assembler/utils.ts
- cocos/2d/components/graphics.ts
- cocos/2d/components/label.ts
- cocos/2d/components/mask.ts
- cocos/2d/components/sprite.ts
- cocos/2d/components/ui-mesh-renderer.ts
- cocos/2d/framework/ui-renderer-manager.ts
- cocos/2d/framework/ui-renderer.ts
- cocos/2d/framework/ui-transform.ts
- cocos/2d/renderer/batcher-2d.ts
- cocos/2d/renderer/buffer-accessor.ts
- cocos/2d/renderer/draw-batch.ts
- cocos/2d/renderer/mesh-buffer.ts
- cocos/2d/renderer/native-2d.ts
- cocos/2d/renderer/render-data.ts
- cocos/2d/renderer/render-draw-info.ts
- cocos/2d/renderer/render-entity.ts
- cocos/2d/renderer/stencil-manager.ts
- cocos/2d/renderer/vertex-format.ts
- cocos/2d/utils/dynamic-atlas/atlas-manager.ts
- cocos/2d/utils/dynamic-atlas/atlas.ts
- cocos/2d/utils/index.ts
- cocos/2d/utils/text-utils.ts
- cocos/core/platform/deprecated.ts
- cocos/core/platform/macro.ts
- cocos/particle-2d/motion-streak-2d-assembler.ts
- native/cocos/2d/renderer/Batcher2d.cpp
- native/cocos/2d/renderer/Batcher2d.h
- native/cocos/2d/renderer/RenderDrawInfo.cpp
- native/cocos/2d/renderer/RenderDrawInfo.h
- native/cocos/2d/renderer/RenderEntity.cpp
- native/cocos/2d/renderer/RenderEntity.h
- native/cocos/2d/renderer/UIMeshBuffer.cpp
- native/cocos/2d/renderer/UIMeshBuffer.h
- native/cocos/2d/renderer/UIModelProxy.cpp
- native/cocos/2d/renderer/UIModelProxy.h
- tests/ui/auto-atlas.test.ts
- tests/ui/mesh-buffer.test.ts

</details>



This page covers the 2D rendering pipeline: how `UIRenderer` components are traversed, how vertex data is assembled into batches, and how those batches are submitted to the GPU. It describes the TypeScript-side pipeline for web and the C++ native pipeline for JSB builds.

For the UI *component* library (Sprite, Label, Button, Layout, etc.) see [UI Components](#4.1). For the 3D render pipeline that ultimately executes the batches produced here, see [Forward and Deferred Pipelines](#3.2).

---

## Architecture Overview

The UI rendering system has four responsibilities:
1. **Walk** the scene tree to collect renderable components in order.
2. **Assemble** vertex and index data into shared memory buffers.
3. **Merge** consecutive compatible draw calls into a single `DrawBatch2D`.
4. **Upload** the GPU buffers and add the batches to the render scene.

On web, all four steps run in TypeScript. On native (JSB) platforms, steps 1–3 are performed in C++ (`Batcher2d.cpp`) while TypeScript assemblers only update local vertex data in shared buffers.

**Core class relationships**

```mermaid
graph TD
    B["Batcher2D\nbatcher-2d.ts"] -->|"walks"| R["UIRenderer\nui-renderer.ts"]
    R --> RD["RenderData\nrender-data.ts"]
    R --> RE["RenderEntity\nrender-entity.ts"]
    RE --> DI["RenderDrawInfo\nrender-draw-info.ts"]
    RD -->|"JSB: syncs to"| DI
    RD --> VA["StaticVBAccessor\nstatic-vb-accessor.ts"]
    VA --> MB["MeshBuffer\nmesh-buffer.ts"]
    MB -->|"uploads to"| GB["gfx::Buffer (VBO/IBO)"]
    B -->|"generates"| DB["DrawBatch2D\ndraw-batch.ts"]
    DB -->|"references"| IA["InputAssembler"]
    DB -->|"added to"| RS["RenderScene"]
```

Sources: [cocos/2d/renderer/batcher-2d.ts:88-165](), [cocos/2d/framework/ui-renderer.ts:116-165](), [cocos/2d/renderer/render-data.ts:57-218](), [cocos/2d/renderer/draw-batch.ts:38-115]()

---

## UIRenderer Base Class

`UIRenderer` ([cocos/2d/framework/ui-renderer.ts:119-695]()) is the base class for every renderable 2D component. It requires `UITransform` to be on the same node.

Key fields:

| Field | Type | Purpose |
|---|---|---|
| `_renderData` | `RenderData \| null` | Per-component vertex/index data |
| `_assembler` | `IAssembler \| null` | Fills and updates render data |
| `_postAssembler` | `IAssembler \| null` | Post-render step (used by Mask) |
| `_renderEntity` | `RenderEntity` | JSB-shared state (color, enabled, mask mode) |
| `_stencilStage` | `Stage` | Current stencil write/test state |
| `_instanceMaterialType` | `InstanceMaterialType` | Selects the built-in material variant |

The critical lifecycle:
- `__preload()` registers the component as `node._uiProps.uiComp` and calls `_flushAssembler()` to create the assembler and initial `RenderData`.
- `fillBuffers(render)` is called by the batcher each frame. It delegates to `_render(render)` if `_renderFlag` is true.
- Subclasses override `_render()`. For example, `Sprite._render()` calls `render.commitComp(this, this.renderData, this._spriteFrame, this._assembler, null)` ([cocos/2d/components/sprite.ts:580-582]()).
- `requestRenderData()` allocates a `RenderData` from a pool and calls `data.initRenderDrawInfo(this, drawInfoType)` to link it to the entity's draw info slot.

**Built-in material selection** (`_updateBuiltinMaterial()`):

| `InstanceMaterialType` | Built-in asset key |
|---|---|
| `ADD_COLOR` | `ui-base-material` |
| `ADD_COLOR_AND_TEXTURE` | `ui-sprite-material` |
| `GRAYSCALE` | `ui-sprite-gray-material` |
| `USE_ALPHA_SEPARATED` | `ui-sprite-alpha-sep-material` |
| `USE_ALPHA_SEPARATED_AND_GRAY` | `ui-sprite-gray-alpha-sep-material` |

Sources: [cocos/2d/framework/ui-renderer.ts:648-668](), [cocos/2d/components/sprite.ts:580-582]()

---

## Per-Frame Pipeline

**Web path — TypeScript**

```mermaid
sequenceDiagram
    participant Root
    participant B as "Batcher2D\n(batcher-2d.ts)"
    participant UIR as "UIRenderer"
    participant ASM as "IAssembler"
    participant MB as "MeshBuffer"
    participant RS as "RenderScene"

    Root->>B: update()
    loop "each RenderRoot2D screen"
        B->>B: walk(screen.node)
        loop "each active Node with uiComp"
            B->>UIR: fillBuffers(batcher)
            UIR->>ASM: updateRenderData(comp)
            UIR->>B: commitComp(comp, renderData, frame, asm, transform)
            alt "state changed (hash / material / stencil)"
                B->>B: autoMergeBatches()
            end
            B->>ASM: fillBuffers(comp, batcher)
            ASM->>MB: "write world-space verts into chunk.vb"
        end
        B->>B: autoMergeBatches()
        B->>RS: addBatch(DrawBatch2D) for each batch
    end
    Root->>B: uploadBuffers()
    B->>MB: uploadBuffers() → gfx::Buffer.update(vData)
```

On **JSB** builds, `Batcher2D.update()` returns immediately ([cocos/2d/renderer/batcher-2d.ts:273-276]()). The native `Batcher2d::fillBuffersAndMergeBatches()` drives the entire walk-and-merge cycle instead (see [Native C++ Batcher](#native-c-batcher)).

### Walk Phase

`Batcher2D.walk(node, level)` ([cocos/2d/renderer/batcher-2d.ts:906-980]()) performs a depth-first traversal:

1. Skips inactive nodes.
2. Computes **cascaded opacity**: `opacity = parentOpacity × selfOpacity × uiProps.localOpacity`.
3. If the node has a `UIRenderer` (`uiProps.uiComp`), calls `_handleUIRenderer()`.
4. Recurses into children unless the node is marked `_static`.
5. **Post step**: calls `render.postUpdateAssembler(this)` and, if the renderer was a mask entry point, calls `StencilManager.sharedManager!.exitMask()`.

Color dirtiness is tracked as a counter (`_opacityDirty`) to cascade correctly through the subtree.

### Commit Phase

`commitComp(comp, renderData, frame, assembler, transform)` ([cocos/2d/renderer/batcher-2d.ts:429-485]()) is the main data submission path for components that use the static vertex buffer system (Sprite, Label, etc.):

**Batch break conditions — `autoMergeBatches()` is triggered when any of these change:**
- `renderData.dataHash` (encodes bufferId + layer + textureHash)
- `renderData.material` reference
- `comp.stencilStage`

After `autoMergeBatches()`, `updateBuffer()` selects the correct `StaticVBAccessor` for the new render data's vertex format and records the current index start.

Then `assembler.fillBuffers(comp, this)` is called, writing transformed vertex data into the current buffer chunk.

### Upload Phase

`uploadBuffers()` ([cocos/2d/renderer/batcher-2d.ts:322-338]()) iterates all `MeshRenderData` instances and all `StaticVBAccessor`s, calling `uploadBuffers()` on each. This sends the typed arrays (`Float32Array` for vertices, `Uint16Array` for indices) to the GPU via `gfx::Buffer.update()`.

Sources: [cocos/2d/renderer/batcher-2d.ts:273-319](), [cocos/2d/renderer/batcher-2d.ts:906-980](), [cocos/2d/renderer/batcher-2d.ts:429-485](), [cocos/2d/renderer/batcher-2d.ts:678-743]()

---

## Buffer Management

### StaticVBAccessor and MeshBuffer

`StaticVBAccessor` manages a pool of `MeshBuffer` objects, each backed by a GPU vertex buffer and index buffer. Accessors are keyed by **vertex stride in bytes** inside `Batcher2D._bufferAccessors: Map<number, StaticVBAccessor>`.

`switchBufferAccessor(attributes)` ([cocos/2d/renderer/batcher-2d.ts:384-398]()) returns (or creates) the accessor for the requested vertex format. The default format `vfmtPosUvColor` has stride 36 bytes (3×float position + 2×float UV + 4×float color = 9 floats).

Each `MeshBuffer` ([cocos/2d/renderer/mesh-buffer.ts:52-220]()) holds:
- `vData: Float32Array` — interleaved vertex data for all chunks in this buffer
- `iData: Uint16Array` — index data
- `indexOffset` — watermark tracking how many indices have been written this frame

`requireFreeIA(device)` produces an `InputAssembler` that covers a sub-range of the buffer (set via `ia.firstIndex` / `ia.indexCount`).

### RenderData and Chunks

`RenderData` ([cocos/2d/renderer/render-data.ts:223-530]()) represents the render state and geometry for one `UIRenderer`. Key fields:

| Field | Description |
|---|---|
| `chunk: StaticVBChunk` | Sub-range of a `MeshBuffer` (holds `vb`, `ib` typed array views) |
| `_data: IRenderData[]` | Local-space vertex data (x, y, z, u, v, color) used by assemblers |
| `_accessor: StaticVBAccessor` | The accessor this data was allocated from |
| `_renderDrawInfo: RenderDrawInfo` | JSB-shared attribute block |
| `dataHash` | Murmur hash of (bufferId, layer, textureHash) — used as merge key |

Dirty flags (`vertDirty`, `nodeDirty`, `passDirty`, `textureDirty`, `hashDirty`) are cleared by `updateRenderData()` and drive incremental updates.

`resize(vertexCount, indexCount)` releases the current chunk and allocates a new one from the accessor. This also re-links the JSB shared buffer pointers.

### MeshRenderData

`MeshRenderData` extends `BaseRenderData` and sets `_isMeshBuffer = true`. It is used by the `Graphics` component and other components that manage their own `InputAssembler` (instead of using the shared chunk system). In `autoMergeBatches()`, the IA is requested directly from the `MeshRenderData` via `rd.requestIA(device)` rather than from the static buffer system.

Sources: [cocos/2d/renderer/render-data.ts:57-218](), [cocos/2d/renderer/render-data.ts:223-360](), [cocos/2d/renderer/batcher-2d.ts:384-411](), [cocos/2d/renderer/mesh-buffer.ts:52-220]()

---

## RenderEntity and RenderDrawInfo — JSB Data Bridge

On native platforms, TypeScript and C++ share state through `ArrayBuffer`-backed structs written from TS and read from C++ (and vice versa) with zero serialization overhead.

**Data flow between TypeScript and C++**

```mermaid
graph LR
    subgraph "TypeScript"
        TS1["RenderEntity\nwrites: color RGBA,\nenabled, priority,\nmaskMode, fillColorType"]
        TS2["RenderDrawInfo\nwrites: accId, bufferId,\nvertexOffset, indexOffset,\nvbCount, ibCount,\ndataHash, material,\ntexture, sampler"]
        TS3["RenderData._data\nfillRender2dBuffer()\nwrites: local x/y/z, u/v, color\nas Render2dLayout[]"]
    end

    subgraph "Shared ArrayBuffer"
        SB1["EntityAttrLayout\n12 bytes"]
        SB2["DrawInfoAttrs\npacked struct"]
        SB3["render2dBuffer\nN × 9 floats"]
    end

    subgraph "C++"
        CP1["RenderEntity.h\nreads color, opacity,\nenabled, maskMode"]
        CP2["RenderDrawInfo.h\nreads buffer IDs,\noffsets, material ref"]
        CP3["fillVertexBuffers()\napplies node worldMatrix\nto Render2dLayout.position"]
    end

    TS1 --> SB1 --> CP1
    TS2 --> SB2 --> CP2
    TS3 --> SB3 --> CP3
```

### RenderEntity

`RenderEntity` ([cocos/2d/renderer/render-entity.ts:73-290]()) stores per-component render state shared between TS and C++.

**`EntityAttrLayout` (12 bytes, `RenderEntity.h`):**

| Field | Size | Notes |
|---|---|---|
| `priority` | 4 bytes (uint32) | Used for `USE_SORTING_2D` ordering |
| `colorR/G/B/A` | 4 bytes (uint8×4) | Tint color |
| `maskMode` | 1 byte | `MaskMode` enum |
| `fillColorType` | 1 byte | `COLOR` or `VERTEX` |
| `enabled`, `useLocal` | 2 bits | Packed flags |

**`RenderEntityType`:**

| Value | Description |
|---|---|
| `STATIC` | Pre-allocated array of 4 `RenderDrawInfo` slots (most components) |
| `DYNAMIC` | Vector of `RenderDrawInfo*` pointers (Graphics, multi-draw components) |
| `CROSSED` | Sub-node rendering; stops tree walk at this node |

### RenderDrawInfo

`RenderDrawInfo` ([cocos/2d/renderer/render-draw-info.ts:75-280]()) carries per-draw metadata as a packed shared struct (`DrawInfoAttrs` in `RenderDrawInfo.h`):

| Field | Type | Description |
|---|---|---|
| `drawInfoType` | uint8 | `COMP` / `MODEL` / `MIDDLEWARE` / `SUB_NODE` |
| `accId` | uint16 | Which `StaticVBAccessor` |
| `bufferId` | uint16 | Which `MeshBuffer` inside the accessor |
| `vertexOffset` | uint32 | Vertex start in the buffer |
| `indexOffset` | uint32 | Index start in the buffer |
| `vbCount` / `ibCount` | uint32 | Vertex/index counts |
| `dataHash` | uint32 | Batch merge key |
| `stride` | uint8 | Vertex byte stride |

Sources: [cocos/2d/renderer/render-entity.ts:73-175](), [native/cocos/2d/renderer/RenderEntity.h:57-71](), [cocos/2d/renderer/render-draw-info.ts:36-64](), [native/cocos/2d/renderer/RenderDrawInfo.h:41-230]()

---

## DrawBatch2D

`DrawBatch2D` ([cocos/2d/renderer/draw-batch.ts:38-115]()) is the final unit submitted to the render scene. It is pooled via `_drawBatchPool: Pool<DrawBatch2D>`.

Key fields:

| Field | Description |
|---|---|
| `inputAssembler` | GPU draw call range (firstIndex, indexCount) |
| `texture` / `sampler` | Bound texture for the shader |
| `descriptorSet` | Bound uniform set (populated by `DescriptorSetCache`) |
| `model` | Set for model-based draws (Graphics, UIMeshRenderer); mutually exclusive with `inputAssembler` path |
| `useLocalData: Node` | If set, the pass uses the node's local matrix uniform instead of identity |
| `visFlags` | Camera visibility mask (defaults to `UI_3D` layer) |

`fillPasses(mat, dss, dssHash, patches)` copies passes from the `Material`, applies the depth-stencil override from `StencilManager`, and compiles the shader variant.

After all screens are walked, `_descriptorSetCache.getDescriptorSet(batch)` is called for each non-model batch to look up or create the `DescriptorSet` for the (texture, sampler) pair.

Sources: [cocos/2d/renderer/draw-batch.ts:38-115](), [cocos/2d/renderer/batcher-2d.ts:298-316]()

---

## Batch Merging

**`autoMergeBatches()` decision flow**

```mermaid
flowchart TD
    A["autoMergeBatches() called"] --> B{{"_currIsMiddleware?"}}
    B -->|"Yes"| C["mergeBatchesForMiddleware()"]
    B -->|"No"| D{{"_currMaterial is emptyMaterial?"}}
    D -->|"Yes (no pending batch)"| Z["return (no-op)"]
    D -->|"No"| E{{"_currRenderData._isMeshBuffer?"}}
    E -->|"Yes (MeshRenderData)"| F["rd.requestIA(device)"]
    E -->|"No (static VB)"| G["Get buf = accessor.getMeshBuffer(bid)\nindexCount = buf.indexOffset - _indexStart"]
    G --> H{{"indexCount > 0?"}}
    H -->|"No"| Z
    H -->|"Yes"| I["buf.requireFreeIA(device)\nia.firstIndex = _indexStart\nia.indexCount = indexCount"]
    F --> J
    I --> J["Allocate DrawBatch2D from _drawBatchPool\nSet texture, sampler, inputAssembler\nfillPasses(mat, dss, dssHash)"]
    J --> K["_batches.push(curDrawBatch)"]
```

Sources: [cocos/2d/renderer/batcher-2d.ts:678-743](), [cocos/2d/renderer/batcher-2d.ts:745-773]()

---

## Native C++ Batcher

When `JSB` is true, the TypeScript `Batcher2D.update()` is a no-op. The C++ `Batcher2d` ([native/cocos/2d/renderer/Batcher2d.h](), [native/cocos/2d/renderer/Batcher2d.cpp]()) drives the entire pipeline.

**Native pipeline methods:**

| Method | Equivalent TS operation |
|---|---|
| `fillBuffersAndMergeBatches()` | Outer loop in `Batcher2D.update()` |
| `walk(node, parentOpacity, parentColorDirty)` | `Batcher2D.walk()` |
| `handleUIRenderer(entity)` | `_handleUIRenderer()` |
| `handleComponentDraw(entity, drawInfo, node)` | Logic in `commitComp()` |
| `handleModelDraw(entity, drawInfo)` | `commitModel()` |
| `handleMiddlewareDraw(entity, drawInfo)` | `commitMiddleware()` |
| `generateBatch(entity, drawInfo)` | `autoMergeBatches()` |

**Key C++ helper functions** (file-level statics in `Batcher2d.cpp`):

- `fillVertexBuffers(entity, drawInfo)` ([native/cocos/2d/renderer/Batcher2d.cpp:56-69]()): For each vertex in the draw info's buffer, applies the node's world matrix to the local position and writes the result to `vbBuffer`.
- `fillIndexBuffers(drawInfo)` ([native/cocos/2d/renderer/Batcher2d.cpp:41-54]()): Copies the draw info's index data into the mesh buffer's index array at `indexOffset`.
- `fillColor(entity, drawInfo)` ([native/cocos/2d/renderer/Batcher2d.cpp:81-98]()): Fills the color fields (offset 5–8 per vertex) from the entity's `color` and `opacity` values.

Sources: [native/cocos/2d/renderer/Batcher2d.cpp:41-291](), [native/cocos/2d/renderer/Batcher2d.h:47-158]()

---

## Special Rendering Paths

### Graphics Component

`Graphics` ([cocos/2d/components/graphics.ts:62-700]()) uses `commitModel()` instead of `commitComp()`:
- Creates a `scene.Model` with its own sub-meshes.
- The `GraphicsAssembler` uses `MeshRenderData` to manage dynamically-sized geometry.
- Paths are tessellated into triangles by `Impl` ([cocos/2d/assembler/graphics/webgl/impl.ts]()) using line-cap/join geometry and `Earcut` for fill triangulation.
- Graphics does not participate in batch merging with sprite-type components.

### Mask and Stencil Management

`Mask` ([cocos/2d/components/mask.ts:116-510]()) is not itself a `UIRenderer`. It adds a `Graphics` or `Sprite` sub-component to the same node with a special stencil stage.

`StencilManager` maintains a stack of active masks. `Stage` values:

| Stage | Effect |
|---|---|
| `DISABLED` | No stencil |
| `ENTER_LEVEL` | Writes stencil; `_insertMaskBatch()` is called |
| `ENTER_LEVEL_INVERTED` | Writes inverted stencil |
| `ENABLED_MASK` | Stencil test enabled for children |

Sources: [cocos/2d/renderer/batcher-2d.ts:446-451](), [cocos/2d/renderer/batcher-2d.ts:960-977](), [cocos/2d/components/mask.ts:374-408]()

### Middleware (Spine, DragonBones)

`commitMiddleware(comp, meshBuffer, indexOffset, indexCount, tex, mat, enableBatch)` ([cocos/2d/renderer/batcher-2d.ts:546-584]()) handles components that manage their own `MeshBuffer` externally. Batching is attempted if the same mesh buffer, texture, material hash, and layer are reused, and the index range is contiguous.

---

## 2D Sorting

When the `USE_SORTING_2D` compile-time constant is enabled and at least one `UIRenderer` has a sorting layer configured (`sorting2DCount > 0`), the batcher defers rendering:

- Instead of calling `_handleUIRenderer()` immediately, `_recordUIRenderer()` pushes a `RecordedRendererInfo` into `_recordedRendererInfoQueue`.
- Mask boundaries and the end of each canvas force `_flushRecordedUIRenderers()`, which stable-sorts the queue by `UIRenderer.priority` before processing.

Sources: [cocos/2d/renderer/batcher-2d.ts:56-68](), [cocos/2d/renderer/batcher-2d.ts:870-904](), [native/cocos/2d/renderer/Batcher2d.cpp:198-222]()

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/3d/assets/skeleton.ts
- cocos/animation/animation-clip.ts
- cocos/animation/animation-component.ts
- cocos/animation/animation-curve.ts
- cocos/animation/animation-manager.ts
- cocos/animation/animation-state.ts
- cocos/animation/cross-fade.ts
- cocos/animation/index.ts
- cocos/animation/marionette/animation-controller.ts
- cocos/animation/marionette/animation-graph-context.ts
- cocos/animation/marionette/animation-graph.ts
- cocos/animation/marionette/graph-eval.ts
- cocos/animation/marionette/motion/animation-blend-1d.ts
- cocos/animation/marionette/motion/animation-blend-2d.ts
- cocos/animation/marionette/motion/animation-blend-direct.ts
- cocos/animation/marionette/motion/animation-blend.ts
- cocos/animation/marionette/motion/clip-motion.ts
- cocos/animation/marionette/motion/motion.ts
- cocos/animation/marionette/pose-graph/default-top-level-pose-node.ts
- cocos/animation/marionette/pose-graph/pose-nodes/play-motion.ts
- cocos/animation/marionette/pose-graph/pose-nodes/sample-motion.ts
- cocos/animation/marionette/runtime-exports.ts
- cocos/animation/marionette/state-machine/motion-state.ts
- cocos/animation/marionette/state-machine/state-machine-eval.ts
- cocos/animation/types.ts
- cocos/core/utils/array.ts
- editor/src/marionette/preview.ts
- tests/animation/animation-component.test.ts
- tests/animation/cross-fade.test.ts
- tests/animation/new-gen-anim/transition-sequence.test.ts
- tests/animation/new-gen-anim/utils/eval-mock.ts
- tests/animation/new-gen-anim/utils/factory.ts
- tests/animation/newgenanim.test.ts

</details>



## Purpose and Scope

The Cocos Creator animation system provides a comprehensive suite of tools for driving node transformations and mesh deformations across 2D and 3D contexts. This includes traditional clip-based animation, a sophisticated state machine graph (Marionette), skeletal skinning, and deep integrations with industry-standard formats like Spine and DragonBones.

This page serves as a high-level overview. For implementation details, refer to the following child pages:
- **[Skeletal Animation and Skinning](#5.1)**: 3D skinning, `SkinnedMeshRenderer`, and GPU joint texture pooling.
- **[Marionette Animation Graph](#5.2)**: The state machine system, blend trees, and graph evaluation logic.
- **[Spine and DragonBones Integration](#5.3)**: 2D skeletal animation runtimes and native C++ middleware.

---

## Core Concepts

The system is built around `AnimationClip` assets which contain tracks of keyframe data. These clips are evaluated at runtime to produce a `Pose`, which is then applied to the scene graph.

### Animation Data Hierarchy
1.  **AnimationClip**: The root asset representing a sequence of animation [cocos/animation/animation-clip.ts:103]().
2.  **Track**: Represents a single animated property (e.g., `VectorTrack` for position, `RealTrack` for scale) [cocos/animation/animation-clip.ts:38]().
3.  **Curve**: Defines how values change over time within a track, supporting linear, constant, and bezier interpolation [cocos/animation/animation-curve.ts:69]().
4.  **AnimationState**: A runtime object that manages the playback status (time, speed, wrap mode) of a specific clip [cocos/animation/animation-state.ts:85]().

### Playback Components
The engine provides two primary entry points for animation playback:
- **Animation Component**: A legacy-compatible component for simple clip playback [cocos/animation/animation-component.ts:35]().
- **AnimationController**: The modern entry point that uses an `AnimationGraph` to drive complex logic via state machines [cocos/animation/marionette/animation-controller.ts:11]().

---

## 3D Skeletal Animation and Skinning

The 3D skeletal system is designed to handle high-performance character animation. It supports both CPU and GPU skinning modes.

- **SkeletalAnimation**: Extends the base animation component to handle `Skeleton` assets and joint hierarchies [cocos/3d/assets/skeleton.ts:35]().
- **SkinnedMeshRenderer**: Responsible for deforming a mesh based on the current skeleton pose. It utilizes a `JointTexturePool` to upload bone matrices to the GPU, minimizing draw call overhead for instanced characters.
- **Sockets**: Allows external nodes to be attached to specific joints in the hierarchy, useful for equipment or particle effects.

For details, see [Skeletal Animation and Skinning](#5.1).

**Skeletal System Entity Map**
```mermaid
graph TD
    subgraph "Logic Space"
        SA["SkeletalAnimation\n(Component)"]
        SAS["SkeletalAnimationState\n(Playback Control)"]
    end

    subgraph "Data Space"
        SKEL["cc.Skeleton\n(Joint & Bindpose)"]
        CLIP["cc.AnimationClip\n(Track Data)"]
    end

    subgraph "Rendering Space"
        SMR["SkinnedMeshRenderer\n(Component)"]
        JTP["JointTexturePool\n(GPU Data)"]
        MODEL["BakedSkinningModel\n(native/ts)"]
    end

    SA --> SAS
    SAS --> CLIP
    SMR --> SKEL
    SMR --> MODEL
    MODEL --> JTP
```
Sources: `cocos/3d/assets/skeleton.ts`, `cocos/animation/animation-state.ts`, `cocos/animation/animation-clip.ts`

---

## Marionette Animation Graph

Marionette is Cocos Creator's next-generation animation system. It moves away from simple clip switching to a graph-based evaluation model.

- **AnimationGraph**: An asset containing layers, state machines, and variables [cocos/animation/marionette/animation-graph.ts:17]().
- **State Machine**: Manages transitions between different motion states (e.g., Idle to Run) based on `Condition` logic [cocos/animation/marionette/animation-graph.ts:46]().
- **Blend Trees**: Allows mixing multiple clips (1D or 2D) based on parameters like `speed` or `direction` [cocos/animation/marionette/motion/blend-1d.ts:8]().
- **Graph Evaluator**: The `AnimationGraphEval` class performs the runtime traversal of the graph, calculating the final blended pose every frame [cocos/animation/marionette/graph-eval.ts:49]().

For details, see [Marionette Animation Graph](#5.2).

**Marionette Runtime Evaluation Flow**
```mermaid
flowchart TD
    CTRL["AnimationController.update()"] --> EVAL["AnimationGraphEval.update(dt)"]
    EVAL --> VARS["Update Variables\n(Trigger/Float/Bool)"]
    VARS --> SM["StateMachine.update()"]
    SM --> TRANS["Evaluate Transitions\n(ConditionEval)"]
    TRANS --> POSE["PoseGraph.evaluate()"]
    POSE --> BLEND["Blend Nodes\n(AnimationBlendEval)"]
    BLEND --> FINAL["Final Pose Output"]
    FINAL --> NODE["Apply to Scene Nodes"]
```
Sources: `cocos/animation/marionette/graph-eval.ts`, `cocos/animation/marionette/animation-controller.ts`, `cocos/animation/marionette/state-machine/state-machine-eval.ts`

---

## Third-Party Integrations (Spine & DragonBones)

Cocos Creator provides deep, high-performance integrations for 2D skeletal animation.

- **Spine**: Supports `sp.Skeleton` with multiple `AnimationCacheMode` settings (REALTIME, SHARED_CACHE, PRIVATE_CACHE) to balance flexibility and performance [cocos/spine/skeleton.ts:70](). It uses a WASM runtime for web and a native C++ `SkeletonRenderer` for mobile/desktop.
- **DragonBones**: Provides `ArmatureDisplay` and `CCFactory` for managing complex 2D armatures, utilizing a similar caching architecture to Spine.

For details, see [Spine and DragonBones Integration](#5.3).

**Middleware Integration Architecture**
```mermaid
graph LR
    subgraph "TypeScript Layer"
        SP["sp.Skeleton"]
        DB["ArmatureDisplay"]
    end

    subgraph "JSB Bridge"
        JSB["jsb_spine_manual.cpp\njsb_dragonbones_manual.cpp"]
    end

    subgraph "Native C++ Middleware"
        SR["SkeletonRenderer.cpp"]
        CAD["CCArmatureDisplay.cpp"]
        MW["MiddlewareManager"]
    end

    SP --> JSB
    DB --> JSB
    JSB --> SR
    JSB --> CAD
    SR --> MW
    CAD --> MW
```
Sources: `cocos/spine/skeleton.ts`, `cocos/dragon-bones/ArmatureDisplay.ts`

---

## Animation Caching and Performance

To handle large numbers of animated entities (e.g., crowds), the engine provides caching mechanisms:
- **Baked Skinning**: Pre-calculates joint matrices and stores them in textures, allowing the GPU to handle skinning with minimal CPU intervention.
- **2D Middleware Cache**: Both Spine and DragonBones support `SHARED_CACHE`, where vertex data for a specific frame is calculated once and reused by all instances of that character [cocos/spine/skeleton.ts:78]().

Sources: `cocos/animation/marionette/state-machine/state-machine-eval.ts`, `cocos/3d/assets/skeleton.ts`, `cocos/animation/animation-state.ts`

---

# Page: Skeletal Animation and Skinning

# Skeletal Animation and Skinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/3d/assets/skeleton.ts
- cocos/3d/lights/directional-light-component.ts
- cocos/3d/lights/light-component.ts
- cocos/3d/lights/point-light-component.ts
- cocos/3d/lights/ranged-directional-light-component.ts
- cocos/3d/lights/sphere-light-component.ts
- cocos/3d/lights/spot-light-component.ts
- cocos/3d/models/skinning-model.ts
- cocos/3d/skeletal-animation/skeletal-animation-state.ts
- cocos/3d/skeletal-animation/skeletal-animation-utils.ts
- cocos/3d/skeletal-animation/skeletal-animation.ts
- cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts
- cocos/animation/animation-clip.ts
- cocos/animation/animation-component.ts
- cocos/animation/animation-curve.ts
- cocos/animation/animation-manager.ts
- cocos/animation/animation-state.ts
- cocos/animation/cross-fade.ts
- cocos/animation/index.ts
- cocos/animation/types.ts
- cocos/core/utils/array.ts
- cocos/render-scene/scene/point-light.ts
- cocos/render-scene/scene/ranged-directional-light.ts
- editor/assets/chunks/builtin/functionalities/shadow-map.chunk
- editor/assets/chunks/common/shadow/native-pcf.chunk
- editor/assets/chunks/legacy/fog-fs.chunk
- editor/assets/chunks/legacy/fog-vs.chunk
- editor/assets/chunks/legacy/output-standard.chunk
- editor/assets/chunks/legacy/standard-surface-entry.chunk
- editor/assets/chunks/shading-entries/main-functions/render-to-scene/pipeline/forward-fs.chunk
- tests/animation/animation-component.test.ts
- tests/animation/cross-fade.test.ts
- tests/animation/skeletal-animation.test.ts

</details>



This page documents the 3D skeletal animation and skinning system in Cocos Engine. This system enables mesh deformation based on a hierarchy of bones (joints), supporting both real-time and baked (precomputed) animation for performance and flexibility.

For other animation types, see page [5] (Animation System).

---

## System Overview

The skeletal animation and skinning system is composed of the following main code entities:

| Code Entity | File | Role |
|---|---|---|
| `SkeletalAnimation` | `cocos/3d/skeletal-animation/skeletal-animation.ts` | Animation playback, joint transform management, socket system |
| `SkeletalAnimationState` | `cocos/3d/skeletal-animation/skeletal-animation-state.ts` | Per-clip state; baked vs real-time sample dispatch |
| `SkinnedMeshRenderer` | `cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts` | Renders skeleton-deformed meshes |
| `SkinningModel` | `cocos/3d/models/skinning-model.ts` | Real-time skinning model |
| `BakedSkinningModel` | `cocos/3d/models/baked-skinning-model.ts` | Baked skinning model; reads from `JointTexturePool` |
| `JointTexturePool` | `cocos/3d/skeletal-animation/skeletal-animation-utils.ts` | GPU texture pool for joint matrices |
| `JointAnimationInfo` | `cocos/3d/skeletal-animation/skeletal-animation-utils.ts` | Tracks per-root-node animation frame state |
| `SkelAnimDataHub` | `cocos/3d/skeletal-animation/skeletal-animation-data-hub.ts` | Extracts and caches per-clip joint transform data |
| `DataPoolManager` | `cocos/3d/skeletal-animation/data-pool-manager.ts` | Owns `JointTexturePool` and `JointAnimationInfo` |
| `Skeleton` | `cocos/3d/assets/skeleton.ts` | Asset: joint hierarchy and bind poses |
| `AnimationClip` | `cocos/animation/animation-clip.ts` | Asset: keyframe data |

### Diagram: High-Level Component and Code Entity Relationships

```mermaid
flowchart TB
    SA["SkeletalAnimation\n(skeletal-animation.ts)"] -->|"notifySkinnedMeshAdded/Removed"| SMR["SkinnedMeshRenderer\n(skinned-mesh-renderer.ts)"]
    SA -->|"creates/manages"| SKAS["SkeletalAnimationState\n(skeletal-animation-state.ts)"]
    SKAS -->|"getOrExtract(clip)"| SADH["SkelAnimDataHub\n(skeletal-animation-data-hub.ts)"]
    SKAS -->|"switchClip / getData"| JAI["JointAnimationInfo\n(skeletal-animation-utils.ts)"]
    SMR -->|"_modelType = BakedSkinningModel"| BSM["BakedSkinningModel\n(baked-skinning-model.ts)"]
    SMR -->|"_modelType = SkinningModel"| SM["SkinningModel\n(skinning-model.ts)"]
    BSM -->|"uploadAnimation → JointTexturePool"| JTP["JointTexturePool\n(skeletal-animation-utils.ts)"]
    SA -->|"onDestroy: dataPoolManager.jointAnimationInfo"| DPM["DataPoolManager\n(data-pool-manager.ts)"]
    DPM --> JTP
    DPM --> JAI
    AnimClip["AnimationClip\n(animation-clip.ts)"] -->|"used by"| SA
    Skel["Skeleton\n(skeleton.ts)"] -->|"bindSkeleton()"| SMR
```

Sources:
- [cocos/3d/skeletal-animation/skeletal-animation.ts:1-20]()
- [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:36-49]()
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:52-70]()
- [cocos/3d/skeletal-animation/skeletal-animation-utils.ts:27-33]()

## Key Components

### SkeletalAnimation Component

`SkeletalAnimation` extends the base `Animation` component [cocos/3d/skeletal-animation/skeletal-animation.ts:102](). It owns the set of `SkinnedMeshRenderer` users and acts as the authoritative source of the current baked/real-time mode for all renderers in its hierarchy.

#### Main Responsibilities

- Controls playback of skeletal animation clips.
- Switches all associated `SkinnedMeshRenderer` instances between `SkinningModel` (real-time) and `BakedSkinningModel` (baked) via `setUseBakedAnimation` [cocos/3d/skeletal-animation/skeletal-animation.ts:129-147]().
- Provides the socket system for attaching nodes to animated joints [cocos/3d/skeletal-animation/skeletal-animation.ts:47-68]().
- On `onLoad`, actively scans child `SkinnedMeshRenderer` components whose `skinningRoot` matches and calls `notifySkinnedMeshAdded` [cocos/3d/skeletal-animation/skeletal-animation.ts:155-165]().
- On `onDestroy`, releases `JointAnimationInfo` data from `DataPoolManager` via `dataPoolManager.jointAnimationInfo.destroy(this.node.uuid)` [cocos/3d/skeletal-animation/skeletal-animation.ts:167-172]().

#### Diagram: SkeletalAnimation Class

```mermaid
classDiagram
    class Animation {
        +clips: AnimationClip[]
        +play()
        +pause()
        +resume()
        +stop()
    }
    class SkeletalAnimation {
        +sockets: Socket[]
        +useBakedAnimation: boolean
        +createSocket(path) Node
        +querySockets() string[]
        +rebuildSocketAnimations() void
        +notifySkinnedMeshAdded(r: SkinnedMeshRenderer) void
        +notifySkinnedMeshRemoved(r: SkinnedMeshRenderer) void
        +getUsers() Set
        -_users: Set~SkinnedMeshRenderer~
        -_currentBakedState: SkeletalAnimationState
        -_useBakedAnimation: boolean
        -_useBakedEffectively: boolean
        -_applyBakeFlagChange() void
    }
    class Socket {
        +path: string
        +target: Node
    }
    Animation <|-- SkeletalAnimation
    SkeletalAnimation *-- Socket
```

The `_useBakedEffectively` getter always returns `false` in editor-not-in-preview mode [cocos/3d/skeletal-animation/skeletal-animation.ts:41](), regardless of `useBakedAnimation`.

Sources:
- [cocos/3d/skeletal-animation/skeletal-animation.ts:42-385]()

### SkinnedMeshRenderer Component

`SkinnedMeshRenderer` extends `MeshRenderer` [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:49]() and renders meshes deformed by a skeleton. Its default `_modelType` is `BakedSkinningModel` [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:101]().

#### Main Responsibilities

- Holds a `Skeleton` asset (joint hierarchy and bind poses) and a `skinningRoot` node reference [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:50-54]().
- On load, calls `_tryBindAnimation` to find and register with the controlling `SkeletalAnimation` [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:104-107]().
- `setUseBakedAnimation(val)` destroys the current model and creates a new one of the appropriate type [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:129-145]().
- `uploadAnimation(clip)` forwards the current clip to the underlying model for baked data upload [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:118-123]().
- `_update()` calls `model.bindSkeleton(skeleton, skinningRoot, mesh)` whenever the skeleton or root changes [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:184-189]().

#### Diagram: SkinnedMeshRenderer Class

```mermaid
classDiagram
    class MeshRenderer {
        +mesh: Mesh
        +materials: Material[]
    }
    class SkinnedMeshRenderer {
        +skeleton: Skeleton
        +skinningRoot: Node
        +associatedAnimation: SkeletalAnimation
        +uploadAnimation(clip) void
        +setUseBakedAnimation(val, force) void
        -_modelType: BakedSkinningModel
        -_tryBindAnimation() void
        -_update() void
    }
    MeshRenderer <|-- SkinnedMeshRenderer
```

Sources:
- [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:44-190]()

### Skinning Models

The engine uses two internal model types for mesh deformation:

| Model Type | File | Description |
|---|---|---|
| `SkinningModel` | `cocos/3d/models/skinning-model.ts` | Real-time skinning. Uploads joint matrices each frame as UBO or texture [cocos/3d/models/skinning-model.ts:96-102](). Supports blending. |
| `BakedSkinningModel` | `cocos/3d/models/baked-skinning-model.ts` | Baked skinning. Reads from `JointTexturePool` using a frame index from `IAnimInfo`. |

`SkinnedMeshRenderer` constructs with `_modelType = BakedSkinningModel` by default [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:101](). `setUseBakedAnimation` tears down the current model and rebuilds with the new type [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:133-144]().

Sources:
- [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:99-144]()
- [cocos/3d/models/skinning-model.ts:96-165]()

## How Skinning Works

Each mesh vertex stores weights for one or more joints. The GPU vertex shader blends the joint transforms by weight to compute the final vertex position.

### Diagram: Data Flow for Skinning (Real-time and Baked)

```mermaid
flowchart TD
    AnimClip["AnimationClip"] -->|"SkelAnimDataHub.getOrExtract(clip)"| ClipData["Per-joint transform arrays\n(SkelAnimDataHub)"]
    ClipData -->|"curveData per frame"| SKAS["SkeletalAnimationState._sampleCurves"]
    SKAS -->|"real-time: updates node transforms"| JointNodes["Joint Node World Matrices"]
    JointNodes -->|"bindSkeleton / upload each frame"| SM["SkinningModel\nuploads UBO/texture"]
    SKAS -->|"baked: sets IAnimInfo.data[0] = curFrame"| AnimInfo["IAnimInfo.data\n(JointAnimationInfo)"]
    AnimInfo -->|"frame index read by shader"| BSM["BakedSkinningModel\nreads from JointTexturePool texture"]
    ClipData -->|"uploadAnimation → JointTexturePool.getAnimationTexture"| JTP["JointTexturePool\n(skeletal-animation-utils.ts)"]
    JTP --> BSM
    Skeleton["Skeleton (bind poses)"] -->|"inverse bind matrix"| SM
    Skeleton -->|"inverse bind matrix"| BSM
    SM -->|"GPU vertex shader"| Output["Deformed Mesh"]
    BSM -->|"GPU vertex shader"| Output
```

### Skinning Algorithms

Two functions are implemented in `skeletal-animation-utils.ts`. The active one is selected by the `uploadJointData` export alias:

| Function | Algorithm | Notes |
|---|---|---|
| `uploadJointDataLBS` | Linear Blend Skinning | **Default**. Stores a 3×4 matrix (12 floats) per joint. |
| `uploadJointDataDQS` | Dual Quaternion Skinning | Alternative; avoids artifacts on twisting joints. |

The GPU format for joint data is chosen by `selectJointsMediumFormat(device)`: `RGBA32F` if supported, otherwise `RGBA8`. `SkinningModel` defaults to `PixelFormat.RGBA32F` [cocos/3d/models/skinning-model.ts:85]().

Sources:
- [cocos/3d/models/skinning-model.ts:82-88]()
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:172-185]()
- [cocos/3d/assets/skeleton.ts:79-89]()

## Socket System

The socket system attaches a `Node` to a specific joint path in the skeleton, keeping the node's transform synchronized with the animated joint.

### Diagram: Socket System Data Flow

```mermaid
flowchart TD
    SA["SkeletalAnimation"] -->|"sockets: Socket[]"| Sock["Socket\n{path: string, target: Node}"]
    SA -->|"rebuildSocketAnimations()\nsets target.parent = this.node"| Sock
    SKAS["SkeletalAnimationState"] -->|"rebuildSocketCurves(sockets)\nbuilds ISocketData[] with per-frame transforms"| SD["ISocketData\n{target: Node, frames: ITransform[]}"]
    SD -->|"_sampleCurvesBaked:\ntarget.setRTS(rot, pos, scale)"| TargetNode["Socket target Node"]
    SA -->|"createSocket(path)\nregisters new Socket + calls rebuildSocketAnimations"| Sock
```

**How sockets work in baked mode:**
1. `rebuildSocketCurves` iterates each `Socket`, walks up from the joint path through `SkelAnimDataHub` clip data [cocos/3d/skeletal-animation/skeletal-animation-state.ts:122-135](), and accumulates a downstream static matrix [cocos/3d/skeletal-animation/skeletal-animation-state.ts:136-146]().
2. Each frame's transform is pre-computed and stored in `ISocketData.frames` [cocos/3d/skeletal-animation/skeletal-animation-state.ts:149-164]().
3. On each baked sample (`_sampleCurvesBaked`), `target.setRTS(rot, pos, scale)` is called with the frame's pre-computed values.

Sources:
- [cocos/3d/skeletal-animation/skeletal-animation.ts:47-68]()
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:122-170]()

## Baked vs Real-time Animation

Switch modes with the `useBakedAnimation` property on `SkeletalAnimation` [cocos/3d/skeletal-animation/skeletal-animation.ts:140-150]().

| Mode | Model Type | Joint Data | Blending | Performance |
|---|---|---|---|---|
| **Baked** (`useBakedAnimation = true`) | `BakedSkinningModel` | Pre-baked texture from `JointTexturePool` | Not supported | High throughput |
| **Real-time** (`useBakedAnimation = false`) | `SkinningModel` | Uploaded each frame via UBO or texture [cocos/3d/models/skinning-model.ts:152]() | Supported | Higher CPU cost |

### Mode Switch Sequence

When `_applyBakeFlagChange` runs in `SkeletalAnimation`:
1. All `SkeletalAnimationState` instances call `state.setUseBaked(useBakedEffectively)` [cocos/3d/skeletal-animation/skeletal-animation-state.ts:101-114]().
2. Each `SkinnedMeshRenderer` calls `setUseBakedAnimation(useBakedEffectively)` [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:129-145]().
3. `SkeletalAnimationState` swaps `_sampleCurves` between `_sampleCurvesBaked` and the parent implementation [cocos/3d/skeletal-animation/skeletal-animation-state.ts:103-107]().

Sources:
- [cocos/3d/skeletal-animation/skeletal-animation.ts:139-150]()
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:101-114]()
- [cocos/3d/skinned-mesh-renderer/skinned-mesh-renderer.ts:129-145]()

## JointTexturePool and Animation Info

`JointTexturePool` manages a GPU texture pool that stores pre-baked joint matrices. It is accessed by `BakedSkinningModel` via `uploadAnimation`.

### IAnimInfo and JointAnimationInfo

`JointAnimationInfo` maintains a per-animation-root `IAnimInfo` object [cocos/3d/skeletal-animation/skeletal-animation-utils.ts:27-33]().

- `data: Float32Array` — a single-element array where `data[0]` is the current frame index [cocos/3d/skeletal-animation/skeletal-animation-state.ts:173-176]().
- `currentClip: AnimationClip` — the clip currently being sampled [cocos/3d/skeletal-animation/skeletal-animation-state.ts:178-180]().

`SkeletalAnimationState.onPlay` ensures the `JointAnimationInfo` is switched to the correct clip [cocos/3d/skeletal-animation/skeletal-animation-state.ts:86-96]().

Sources:
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:57-96]()
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:172-185]()

## Implementation Details: SkeletalAnimationState

`SkeletalAnimationState` extends `AnimationState` [cocos/3d/skeletal-animation/skeletal-animation-state.ts:52]().

| Member | Purpose |
|---|---|
| `_frames` | Total frame count minus one [cocos/3d/skeletal-animation/skeletal-animation-state.ts:80]() |
| `_bakedDuration` | `frames / samples` — used as `duration` in baked mode [cocos/3d/skeletal-animation/skeletal-animation-state.ts:82]() |
| `_animInfo` | Reference to the `IAnimInfo` from `JointAnimationInfo` [cocos/3d/skeletal-animation/skeletal-animation-state.ts:81]() |
| `_sampleCurvesBaked` | Baked-mode sample: calculates `curFrame`, writes to `_animInfo.data[0]` [cocos/3d/skeletal-animation/skeletal-animation-state.ts:172-185]() |

On `initialize(root)`, if baked mode is active, `_doNotCreateEval = true` [cocos/3d/skeletal-animation/skeletal-animation-state.ts:76]() suppresses creation of the generic curve evaluator.

Sources:
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:52-114]()
- [cocos/3d/skeletal-animation/skeletal-animation-state.ts:172-185]()

## Skeleton Asset

The `Skeleton` asset stores the path of all bones and their bind pose matrices [cocos/3d/assets/skeleton.ts:31-33]().

- `joints`: Array of bone path strings [cocos/3d/assets/skeleton.ts:55-61]().
- `bindposes`: Array of `Mat4` bind pose matrices [cocos/3d/assets/skeleton.ts:68-74]().
- `inverseBindposes`: Lazily computed inverse bind matrices [cocos/3d/assets/skeleton.ts:79-89]().

Sources:
- [cocos/3d/assets/skeleton.ts:35-125]()

---

# Page: Marionette Animation Graph

# Marionette Animation Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/3d/assets/skeleton.ts
- cocos/animation/animation-clip.ts
- cocos/animation/animation-component.ts
- cocos/animation/animation-curve.ts
- cocos/animation/animation-manager.ts
- cocos/animation/animation-state.ts
- cocos/animation/cross-fade.ts
- cocos/animation/index.ts
- cocos/animation/marionette/animation-controller.ts
- cocos/animation/marionette/animation-graph-context.ts
- cocos/animation/marionette/animation-graph.ts
- cocos/animation/marionette/graph-eval.ts
- cocos/animation/marionette/motion/animation-blend-1d.ts
- cocos/animation/marionette/motion/animation-blend-2d.ts
- cocos/animation/marionette/motion/animation-blend-direct.ts
- cocos/animation/marionette/motion/animation-blend.ts
- cocos/animation/marionette/motion/clip-motion.ts
- cocos/animation/marionette/motion/motion.ts
- cocos/animation/marionette/pose-graph/default-top-level-pose-node.ts
- cocos/animation/marionette/pose-graph/pose-nodes/play-motion.ts
- cocos/animation/marionette/pose-graph/pose-nodes/sample-motion.ts
- cocos/animation/marionette/runtime-exports.ts
- cocos/animation/marionette/state-machine/motion-state.ts
- cocos/animation/marionette/state-machine/state-machine-eval.ts
- cocos/animation/types.ts
- cocos/core/deprecated.ts
- cocos/core/scheduler.ts
- cocos/core/utils/array.ts
- cocos/dragon-bones/ArmatureSystem.ts
- cocos/render-scene/deprecated.ts
- cocos/spine/skeleton-system.ts
- cocos/tween/actions/action-instant.ts
- cocos/tween/actions/action-interval.ts
- cocos/tween/actions/action-manager.ts
- cocos/tween/actions/action-unknown-duration.ts
- cocos/tween/actions/action.ts
- cocos/tween/export-api.ts
- cocos/tween/index.ts
- cocos/tween/set-action.ts
- cocos/tween/tween-action.ts
- cocos/tween/tween-system.ts
- cocos/tween/tween.ts
- editor/src/marionette/preview.ts
- tests/animation/animation-component.test.ts
- tests/animation/cross-fade.test.ts
- tests/animation/new-gen-anim/transition-sequence.test.ts
- tests/animation/new-gen-anim/utils/eval-mock.ts
- tests/animation/new-gen-anim/utils/factory.ts
- tests/animation/newgenanim.test.ts
- tests/tween/tween.test.ts

</details>



The Marionette system is Cocos Creator's next-generation animation framework. It utilizes a graph-based approach to define complex animation logic through state machines, blend trees, and pose graphs, decoupled from individual animation clips.

## System Architecture

The Marionette system is built on a layered evaluation model where an `AnimationGraph` asset defines the logic, and an `AnimationController` component manages the runtime state on a `Node`.

### Core Class Relationships
The following diagram illustrates the relationship between the high-level assets and the runtime evaluation classes.

**Marionette Class Overview**
```mermaid
classDiagram
    class AnimationGraph {
        +Layer[] layers
        +VariableDeclaration[] variables
    }
    class AnimationController {
        +AnimationGraph graph
        +AnimationGraphVariant graphVariant
        +update(dt)
    }
    class AnimationGraphEval {
        -DefaultTopLevelPoseNode _rootPoseNode
        -AnimationGraphEvaluationContext _evaluationContext
        +update(deltaTime)
    }
    class DefaultTopLevelPoseNode {
        -LayerEvaluation[] _layers
        +evaluate(context)
    }
    
    AnimationController --> AnimationGraph : references
    AnimationController --> AnimationGraphEval : owns
    AnimationGraphEval --> DefaultTopLevelPoseNode : drives
    AnimationGraph --> Layer : contains
```
Sources: [cocos/animation/marionette/animation-graph.ts:4:1-10](), [cocos/animation/marionette/animation-controller.ts:11:1-20](), [cocos/animation/marionette/graph-eval.ts:49:1-103](), [cocos/animation/marionette/pose-graph/default-top-level-pose-node.ts:41:1-100]()

## Animation Graph Assets

### AnimationGraph and Layers
An `AnimationGraph` consists of multiple `Layer` objects [cocos/animation/marionette/animation-graph.ts:59-62](). Each layer has:
- **Weight**: Determines the blending influence of the layer [cocos/animation/marionette/animation-graph.ts:61]().
- **Mask**: An `AnimationMask` that restricts which joints/bones the layer affects [cocos/animation/marionette/animation-graph.ts:60]().
- **StateMachine**: The root logic container for that layer [cocos/animation/marionette/animation-graph.ts:62]().

### Variables and Conditions
The graph maintains a set of variables (Float, Integer, Boolean, Trigger) used to drive transitions [tests/animation/newgenanim.test.ts:130-135](). 
- **Trigger Variables**: Can be set to automatically reset after being consumed or in the next frame [cocos/animation/marionette/variable.ts:17-18](), [cocos/animation/marionette/graph-eval.ts:141-150]().
- **Conditions**: Transitions use `BinaryCondition`, `UnaryCondition`, or `TriggerCondition` to evaluate variable states [tests/animation/newgenanim.test.ts:10-11]().

Sources: [cocos/animation/marionette/animation-graph.ts:4:1-125](), [tests/animation/newgenanim.test.ts:57-135](), [cocos/animation/marionette/graph-eval.ts:70-78]()

## State Machine and Transitions

The `StateMachine` contains `State` nodes and `Transition` edges. 

### State Types
1.  **MotionState**: Wraps a `Motion` (Clip or Blend Tree) [cocos/animation/marionette/state-machine/motion-state.ts:18-20]().
2.  **SubStateMachine**: Allows nesting of state machines for hierarchical logic [tests/animation/newgenanim.test.ts:72]().
3.  **EmptyState**: Used for transitions that don't play a specific clip [tests/animation/newgenanim.test.ts:104]().
4.  **Pseudo-States**: `Entry`, `Exit`, and `Any` states for flow control [tests/animation/newgenanim.test.ts:111-118]().

### Transition Logic
Transitions define how the system moves from a source state to a destination state.
- **Duration**: The cross-fade time (default 0.3s) [tests/animation/newgenanim.test.ts:98]().
- **Exit Condition**: If enabled, the transition only triggers when the source state's normalized time reaches a threshold (default 1.0) [tests/animation/newgenanim.test.ts:99-100]().
- **Evaluation**: The state machine evaluation logic is handled in `state-machine-eval.ts` [cocos/animation/marionette/state-machine/state-machine-eval.ts:7-10]().

Sources: [cocos/animation/marionette/animation-graph.ts:4:1-120](), [tests/animation/newgenanim.test.ts:93-118](), [cocos/animation/marionette/state-machine/motion-state.ts:18-30]()

## Motions and Blend Trees

Motions are the actual providers of animation data within a `MotionState`.

### ClipMotion
The simplest motion, wrapping a single `AnimationClip` [cocos/animation/marionette/motion/clip-motion.ts:74-75]().

### Blend Trees
Blend trees sample multiple clips based on input variables.
- **AnimationBlend1D**: Blends clips linearly based on a single float parameter [cocos/animation/marionette/motion/animation-blend-1d.ts:77-81]().
- **AnimationBlend2D**: Blends clips based on two parameters (X, Y) using algorithms like `SIMPLE_DIRECTIONAL` or `FREEDORM_DIRECTIONAL` [cocos/animation/marionette/motion/animation-blend-2d.ts:82-89]().
- **AnimationBlendDirect**: Allows manual weight control for each child motion [cocos/animation/marionette/motion/animation-blend-direct.ts:90-91]().

Sources: [cocos/animation/marionette/asset-creation.ts:3:1-5](), [tests/animation/newgenanim.test.ts:74-91]()

## Graph Evaluation and Pose Graph

The `AnimationGraphEval` class is the runtime engine of the Marionette system.

### Evaluation Flow
Every frame, the `AnimationController` calls `update()` on `AnimationGraphEval`.

**Runtime Evaluation Sequence**
```mermaid
sequenceDiagram
    participant AC as AnimationController
    participant AGE as AnimationGraphEval
    participant RPN as DefaultTopLevelPoseNode
    participant EC as AnimationGraphEvaluationContext
    participant PM as AnimationGraphPoseLayoutMaintainer

    AC->>AGE: update(deltaTime)
    AGE->>RPN: update(updateContext)
    Note over RPN: Update State Machines & Blend Weights
    AGE->>RPN: evaluate(evaluationContext)
    RPN->>EC: pushPose()
    EC-->>RPN: PoseObject
    Note over RPN: Sample Clips & Blend Poses
    RPN-->>AGE: finalPose
    AGE->>PM: apply(finalPose)
    Note over PM: Write transforms to Scene Nodes
    AGE->>EC: popPose()
```

### Key Components
- **AnimationGraphEval**: Coordinates the update and evaluation of the root pose node [cocos/animation/marionette/graph-eval.ts:49-103]().
- **DefaultTopLevelPoseNode**: Manages the evaluation of all layers and their blending [cocos/animation/marionette/pose-graph/default-top-level-pose-node.ts:95-99]().
- **Pose Layout Maintainer**: Handles the mapping between pose data and actual `Node` transforms [cocos/animation/marionette/graph-eval.ts:80-81]().
- **Evaluation Context**: Manages a stack of poses to avoid unnecessary allocations during complex blending [cocos/animation/marionette/graph-eval.ts:106-118]().

Sources: [cocos/animation/marionette/graph-eval.ts:49-160](), [cocos/animation/marionette/animation-graph-context.ts:34-39]()

## Animation Graph Variant

`AnimationGraphVariant` allows developers to reuse the logic of an `AnimationGraph` while overriding the specific `AnimationClip` assets used in `ClipMotion` states. This is useful for sharing a single logic graph (e.g., "HumanoidLocomotion") across different characters with unique animations.

Sources: [cocos/animation/marionette/asset-creation.ts:3:1-5](), [cocos/animation/marionette/graph-eval.ts:59-60]()

## Editor Integration

### Preview System
The `marionette/preview.ts` module provides integration for the Cocos Creator editor to preview animation graphs without entering play mode. It allows:
- Real-time manipulation of graph variables.
- Visualization of active states and transition progress.
- Manual stepping of the animation clock.

Sources: [editor/src/marionette/preview.ts:1-10]() (Note: Reference to editor-side integration).

---

# Page: Spine and DragonBones Integration

# Spine and DragonBones Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/renderer/deprecated.ts
- cocos/dragon-bones/ArmatureDisplay.ts
- cocos/dragon-bones/assembler/simple.ts
- cocos/spine/assembler/index.ts
- cocos/spine/assembler/simple.ts
- cocos/spine/attach-util.ts
- cocos/spine/index.jsb.ts
- cocos/spine/index.ts
- cocos/spine/lib/spine-core.d.ts
- cocos/spine/skeleton-cache.ts
- cocos/spine/skeleton-data.ts
- cocos/spine/skeleton.ts
- cocos/spine/track-entry-listeners.ts
- cocos/spine/vertex-effect-delegate.ts
- cocos/tiledmap/assembler/simple.ts
- cocos/tiledmap/tiled-layer.ts
- native/cocos/base/std/container/unordered_map.h
- native/cocos/bindings/jswrapper/MappingUtils.cpp
- native/cocos/bindings/jswrapper/MappingUtils.h
- native/cocos/bindings/jswrapper/SeApi.h
- native/cocos/bindings/manual/jsb_dragonbones_manual.cpp
- native/cocos/bindings/manual/jsb_socketio.cpp
- native/cocos/bindings/manual/jsb_spine_manual.cpp
- native/cocos/editor-support/MiddlewareManager.cpp
- native/cocos/editor-support/MiddlewareManager.h
- native/cocos/editor-support/dragonbones-creator-support/CCArmatureCacheDisplay.cpp
- native/cocos/editor-support/dragonbones-creator-support/CCArmatureCacheDisplay.h
- native/cocos/editor-support/dragonbones-creator-support/CCArmatureDisplay.cpp
- native/cocos/editor-support/dragonbones-creator-support/CCArmatureDisplay.h
- native/cocos/editor-support/dragonbones-creator-support/CCFactory.cpp
- native/cocos/editor-support/dragonbones-creator-support/CCFactory.h
- native/cocos/editor-support/dragonbones-creator-support/CCSlot.cpp
- native/cocos/editor-support/dragonbones-creator-support/CCSlot.h
- native/cocos/editor-support/dragonbones-creator-support/CCTextureAtlasData.cpp
- native/cocos/editor-support/dragonbones-creator-support/CCTextureAtlasData.h
- native/cocos/editor-support/dragonbones/animation/TimelineState.h
- native/cocos/editor-support/dragonbones/armature/Slot.cpp
- native/cocos/editor-support/dragonbones/core/DragonBones.cpp
- native/cocos/editor-support/dragonbones/factory/BaseFactory.cpp
- native/cocos/editor-support/dragonbones/factory/BaseFactory.h
- native/cocos/editor-support/dragonbones/model/DragonBonesData.cpp
- native/cocos/editor-support/dragonbones/parser/JSONDataParser.cpp
- native/cocos/editor-support/middleware-adapter.cpp
- native/cocos/editor-support/spine-creator-support/SkeletonAnimation.cpp
- native/cocos/editor-support/spine-creator-support/SkeletonAnimation.h
- native/cocos/editor-support/spine-creator-support/SkeletonCache.cpp
- native/cocos/editor-support/spine-creator-support/SkeletonCache.h
- native/cocos/editor-support/spine-creator-support/SkeletonCacheAnimation.cpp
- native/cocos/editor-support/spine-creator-support/SkeletonCacheAnimation.h
- native/cocos/editor-support/spine-creator-support/SkeletonDataMgr.cpp
- native/cocos/editor-support/spine-creator-support/SkeletonDataMgr.h
- native/cocos/editor-support/spine-creator-support/SkeletonRenderer.cpp
- native/cocos/editor-support/spine-creator-support/SkeletonRenderer.h
- native/cocos/editor-support/spine-creator-support/spine-cocos2dx.cpp
- native/cocos/editor-support/spine-wasm/3.8/spine-type-export.cpp
- native/cocos/editor-support/spine-wasm/4.2/spine-type-export.cpp
- native/cocos/editor-support/spine-wasm/AtlasAttachmentLoaderExtension.cpp
- native/cocos/editor-support/spine-wasm/spine-skeleton-instance.cpp
- native/cocos/editor-support/spine-wasm/spine-skeleton-instance.h
- native/cocos/editor-support/spine-wasm/spine-wasm.cpp
- native/cocos/editor-support/spine-wasm/spine-wasm.h
- native/cocos/math/Geometry.cpp
- native/cocos/math/Geometry.h
- native/cocos/math/MathUtil.cpp
- native/cocos/math/MathUtil.h
- native/cocos/math/Vec2.cpp
- native/external-config.json
- native/tests/unit-test/src/math_geometry_test.cpp
- native/tools/swig-config/spine_3_8.i
- native/tools/swig-config/spine_4_2.i
- platforms/native/engine/jsb-dragonbones.js
- platforms/native/engine/jsb-spine-skeleton.js

</details>



This page covers how Cocos Creator integrates the Spine and DragonBones skeletal animation runtimes. It documents the TypeScript component API, animation caching modes, the web/WASM runtime path, the native C++ rendering path, and the JSB layer that bridges them.

For details on the underlying 2D rendering pipeline (`Batcher2D`, `RenderEntity`, `RenderDrawInfo`), see [UI Rendering](#4.2). For the JavaScript binding architecture used by the native layer, see [JavaScript Bindings](#6.2).

---

## Spine Integration

### Architecture

The Spine integration has two distinct execution paths depending on platform:

- **Web/WASM path**: the Spine C++ runtime is compiled to WebAssembly (`spine-wasm.cpp`). TypeScript calls into it through `spine.SkeletonInstance` (mapping to `SpineSkeletonInstance`). The `simple` assembler copies WASM-output vertex data into `RenderData` for the `Batcher2D`.
- **Native/JSB path**: the native C++ Spine runtime is used directly. `jsb-spine-skeleton.js` patches the `Skeleton` prototype, replacing all rendering calls with delegates to a `_nativeSkeleton` C++ object (`SkeletonAnimation` for REALTIME or `SkeletonCacheAnimation` for cached modes), which writes `RenderDrawInfo` objects directly onto `RenderEntity`.

**Spine Integration: component and runtime mapping**

```mermaid
graph TD
    TS["sp.Skeleton"]
    SD["SkeletonData"]
    TS -- "_skeletonData" --> SD

    subgraph "Web / WASM path"
        SSI["SpineSkeletonInstance (C++)"]
        SC["SkeletonCache (TS)"]
        AC["AnimationCache (TS)"]
        ASM["simple assembler (TS)"]
        SC -- "manages" --> AC
        SSI -- "SpineModel vPtr/iPtr" --> ASM
        AC -- "AnimationFrame.model" --> ASM
    end

    subgraph "Native / JSB path"
        PATCH["jsb-spine-skeleton.js (JSB)"]
        SA["spine.SkeletonAnimation (C++)"]
        SCA["spine.SkeletonCacheAnimation (C++)"]
        PATCH -- "REALTIME" --> SA
        PATCH -- "SHARED/PRIVATE CACHE" --> SCA
    end

    TS -- "JSB=false" --> SSI
    TS -- "JSB=false, cached" --> AC
    TS -- "JSB=true" --> PATCH
    ASM -- "RenderData chunks" --> BATCHER["Batcher2D"]
    SA -- "RenderDrawInfo" --> RE["RenderEntity"]
    SCA -- "RenderDrawInfo" --> RE

    linkStyle 0,1,2,3,4,5,6,7,8,9,10,11,12,13 stroke-width:2px;
```
Sources: [cocos/spine/skeleton.ts:210-215](), [cocos/spine/skeleton-cache.ts:76-104](), [cocos/spine/assembler/simple.ts:135-150](), [platforms/native/engine/jsb-spine-skeleton.js:28-46](), [native/cocos/editor-support/spine-creator-support/SkeletonRenderer.cpp:85-100](), [native/cocos/editor-support/spine-creator-support/SkeletonCacheAnimation.cpp:52-64](), [native/cocos/editor-support/spine-wasm/spine-skeleton-instance.cpp:164-187]()

---

### `sp.Skeleton` Component

`Skeleton` extends `UIRenderer` and is the user-facing component for Spine animations. It is registered as `sp.Skeleton`.

**Serialized properties:**

| Property | Type | Default | Description |
|---|---|---|---|
| `skeletonData` | `SkeletonData \| null` | `null` | The Spine asset to render |
| `defaultCacheMode` | `SpineAnimationCacheMode` | `REALTIME` | Animation evaluation mode |
| `premultipliedAlpha` | `boolean` | `true` | Whether textures use premultiplied alpha |
| `timeScale` | `number` | `1` | Playback speed multiplier |
| `useTint` | `boolean` | `false` | Enable two-color dark/light tinting |
| `enableBatch` | `boolean` | `false` | Merge draw calls across matching textures |
| `loop` | `boolean` | `true` | Loop default animation |
| `sockets` | `SpineSocket[]` | `[]` | Bone attachment points for child nodes |

**Key methods:**

| Method | Returns | Description |
|---|---|---|
| `setAnimation(trackIndex, name, loop)` | `TrackEntry \| null` | Set current animation, clear queue |
| `addAnimation(trackIndex, name, loop, delay)` | `TrackEntry \| null` | Queue animation after current |
| `findAnimation(name)` | `Animation \| null` | Look up animation by name |
| `clearAnimation(trackIndex?)` | `void` | Clear track, restore setup pose |
| `clearAnimations()` | `void` | Clear all tracks |
| `setSkin(name)` | `void` | Activate a named skin |
| `getAttachment(slotName, attachName)` | `Attachment \| null` | Get attachment from slot |
| `setAttachment(slotName, attachName)` | `void` | Set attachment on slot |
| `getState()` | `AnimationState \| undefined` | Access animation state (REALTIME only) |
| `setSlotsRange(start, end)` | `void` | Restrict rendered slot range (REALTIME only) |
| `updateAnimationCache(animName)` | `void` | Rebuild cache for one animation |
| `invalidAnimationCache()` | `void` | Invalidate all cached frames |

Internally, `Skeleton` holds references to a `spine.Skeleton` and `spine.AnimationState` (in REALTIME mode) or a `SkeletonCache` (in cached modes).

Sources: [cocos/spine/skeleton.ts:210-760]()

---

### Animation Cache Modes

The `SpineAnimationCacheMode` enum controls how animation data is computed each frame.

| Mode | Value | Description | Limitations |
|---|---|---|---|
| `UNSET` | `-1` | Initial sentinel, treated as REALTIME | — |
| `REALTIME` | `0` | Spine runtime evaluates every frame via WASM/native | None |
| `SHARED_CACHE` | `1` | Pre-baked frames shared via `SkeletonCache.sharedCache` singleton | No debug overlays, no multi-track, no vertex effects |
| `PRIVATE_CACHE` | `2` | Pre-baked frames in a per-component `SkeletonCache` | Same as SHARED_CACHE |

The mode selection in `setSkeletonData()` determines which `_skeletonCache` instance is used and whether the WASM instance or a `SkeletonCache` drives rendering.

Sources: [cocos/spine/skeleton.ts:70-92](), [cocos/spine/skeleton.ts:832-873]()

---

### `SkeletonData` Asset

`SkeletonData` (`cocos/spine/skeleton-data.ts`) is a Cocos `Asset` that bundles the parsed skeleton JSON (or binary), atlas text, and referenced textures.

`getRuntimeData()` returns the native runtime object. On native (JSB), `jsb-spine-skeleton.js` overrides `init()` to call `spine.initSkeletonData(uuid, filePath, atlasText, jsbTextures, scale)`.

`SkeletonDataMgr` (C++ singleton, `native/cocos/editor-support/spine-creator-support/SkeletonDataMgr.cpp`) manages native `spine::SkeletonData` objects by UUID. It provides `retainByUUID` / `releaseByUUID` and stores per-skeleton `attachmentVerticesMap`.

Sources: [cocos/spine/skeleton-data.ts](), [platforms/native/engine/jsb-spine-skeleton.js:93-137](), [native/cocos/editor-support/spine-creator-support/SkeletonDataMgr.cpp:32-60]()

---

### Web/WASM Path: `SpineSkeletonInstance`

On web, the Spine C++ runtime is compiled to WebAssembly. TypeScript interacts with it through `spine.SkeletonInstance`, which is the JS binding for the C++ class `SpineSkeletonInstance`.

**Key `SpineSkeletonInstance` methods:**

| C++ Method | Role |
|---|---|
| `initSkeleton(data)` | Allocates `Skeleton`, `AnimationStateData`, `AnimationState`, `SkeletonClipping` |
| `setAnimation(trackIndex, name, loop)` | Sets animation on `AnimationState`, applies immediately |
| `updateAnimation(dltTime)` | Calls `_animState->update(dt)`, `apply(*_skeleton)`, dispatches events |
| `updateRenderData()` | Calls `collectMeshData()`, returns `SpineModel*` with `vPtr`/`iPtr` |
| `setSkin(name)` | Calls `_skeleton->setSkin()` and `setSlotsToSetupPose()` |

`collectMeshData()` iterates `_skeleton->getDrawOrder()`. For each active slot, it calls `attachment->computeWorldVertices()` to write world-space positions and accumulates geometry into `SpineMeshData`. The returned `SpineModel` exposes `vPtr` and `iPtr` — pointers into WASM linear memory.

Sources: [native/cocos/editor-support/spine-wasm/spine-skeleton-instance.cpp:164-205](), [native/cocos/editor-support/spine-wasm/spine-skeleton-instance.cpp:244-250]()

---

### TypeScript `SkeletonCache` (Web, Cached Modes)

`SkeletonCache` (`cocos/spine/skeleton-cache.ts`) manages a dictionary of `AnimationCache` objects. `AnimationCache` bakes animation frames at a fixed rate of **1/60 s** (`FrameTime`).

Frames are computed lazily on demand via `updateToFrame(frameIdx)`:
1. Calls `_instance.updateAnimation(FrameTime)` then `_instance.updateRenderData()`.
2. Copies vertex data from WASM heap (`HEAPU8.subarray(vPtr, vPtr + vLength)`) into a `Uint8Array`.
3. Stores as an `AnimationFrame` in `frames[]`.

Sources: [cocos/spine/skeleton-cache.ts:76-153]()

---

### Web Assembler (`cocos/spine/assembler/simple.ts`)

The `simple` assembler drives per-frame rendering of `Skeleton` components on web. It lazily creates `StaticVBAccessor` instances for one-color (`vfmtPosUvColor4B`) or two-color (`vfmtPosUvTwoColor4B`) formats.

`updateRenderData(comp)` dispatches to:
- **`realTimeTraverse(comp)`**: Copies `vLength` bytes from `HEAPU8[vPtr..]` into `RenderData.chunk.vb`.
- **`cacheTraverse(comp)`**: Reads pre-computed `SpineModel` from `comp._curFrame.model` and copies it into the `RenderData` chunk.

Sources: [cocos/spine/assembler/simple.ts:96-150]()

---

### Native Path (JSB)

`platforms/native/engine/jsb-spine-skeleton.js` patches `cc.internal.SpineSkeleton.prototype`. The central override is `setSkeletonData(skeletonData)`:
- If cached: `_nativeSkeleton = new spine.SkeletonCacheAnimation(uuid, isShare)`.
- Else: `_nativeSkeleton = new spine.SkeletonAnimation()`.

**`SkeletonRenderer::render(float dt)`** ([native/cocos/editor-support/spine-creator-support/SkeletonRenderer.cpp:302-415]()) iterates `_skeleton->getDrawOrder()` and fills world-space positions into a vertex buffer from `MiddlewareManager`. It emits `RenderDrawInfo` objects to the `RenderEntity`.

**`SkeletonCacheAnimation`** ([native/cocos/editor-support/spine-creator-support/SkeletonCacheAnimation.cpp:92-156]()) advances time and replays `SkeletonCache::FrameData` for the current frame index.

Sources: [platforms/native/engine/jsb-spine-skeleton.js:28-46](), [native/cocos/editor-support/spine-creator-support/SkeletonRenderer.cpp:302-415](), [native/cocos/editor-support/spine-creator-support/SkeletonCacheAnimation.cpp:92-156]()

---

### Bone Sockets

`SpineSocket` pairs a bone path with a target `Node`. `AttachUtil` synchronizes target node transforms with bone world matrices each frame.

On native, socket data flows through a shared memory buffer. `jsb-spine-skeleton.js:syncAttachedNode` reads packed 4×4 matrices from this buffer to update node transforms.

Sources: [cocos/spine/skeleton.ts:162-184](), [platforms/native/engine/jsb-spine-skeleton.js:807-850]()

---

## DragonBones Integration

### Architecture

DragonBones uses the `@cocos/dragonbones-js` TypeScript runtime on web, and a native C++ runtime on native builds exposed through JSB.

**DragonBones Integration: component and runtime mapping**

```mermaid
graph TD
    AD["ArmatureDisplay (TS)"]
    DBA["DragonBonesAsset"]
    DBATLAS["DragonBonesAtlasAsset"]
    AD -- "dragonAsset" --> DBA
    AD -- "dragonAtlasAsset" --> DBATLAS

    subgraph "Web path"
        DBJS["@cocos/dragonbones-js runtime"]
        ARMCACHE["ArmatureCache (TS)"]
        ASMDB["simple assembler (TS)"]
        DBJS -- "Armature slots" --> ASMDB
        ARMCACHE -- "ArmatureFrame" --> ASMDB
    end

    subgraph "Native / JSB path"
        JSBDB["jsb-dragonbones.js (JSB)"]
        CCFACT["CCFactory (C++)"]
        CCAD["CCArmatureDisplay (C++)"]
        CCACD["CCArmatureCacheDisplay (C++)"]
        JSBDB -- "REALTIME" --> CCAD
        JSBDB -- "cached" --> CCACD
    end

    AD -- "JSB=false" --> DBJS
    AD -- "JSB=true" --> JSBDB
    ASMDB -- "RenderData" --> BATCHER2["Batcher2D"]
    CCAD -- "RenderDrawInfo" --> RE2["RenderEntity"]
    CCACD -- "RenderDrawInfo" --> RE2

    linkStyle 0,1,2,3,4,5,6,7,8,9,10 stroke-width:2px;
```
Sources: [cocos/dragon-bones/ArmatureDisplay.ts:186-210](), [platforms/native/engine/jsb-dragonbones.js:28-46](), [native/cocos/editor-support/dragonbones-creator-support/CCArmatureDisplay.cpp:30-50](), [native/cocos/editor-support/dragonbones-creator-support/CCArmatureCacheDisplay.cpp:30-50]()

---

### `ArmatureDisplay` Component

`ArmatureDisplay` extends `UIRenderer` and registered as `dragonBones.ArmatureDisplay`. It manages the active armature and animations.

**Key properties:**
- `dragonAsset`: Skeleton data asset.
- `dragonAtlasAsset`: Atlas asset.
- `armatureName`: Active armature.
- `animationName`: Current animation.
- `sockets`: Bone attachment points.

Sources: [cocos/dragon-bones/ArmatureDisplay.ts:186-520]()

---

### DragonBones Web Assembler

`cocos/dragon-bones/assembler/simple.ts` is the `IAssembler` for DragonBones on web. It uses `vfmtPosUvColor` (single color). The assembler traverses `CCSlot` objects, computes transforms, and writes geometry to `RenderData`.

Sources: [cocos/dragon-bones/assembler/simple.ts]()

---

### DragonBones Native Path (JSB)

`platforms/native/engine/jsb-dragonbones.js` bridges the TypeScript component to native C++ implementations:
- `CCArmatureDisplay`: Real-time rendering via `RenderDrawInfo`.
- `CCArmatureCacheDisplay`: Cached playback of baked frames.
- `CCFactory`: Native factory for parsing data and creating armatures.

Sources: [platforms/native/engine/jsb-dragonbones.js:78-94](), [native/cocos/editor-support/dragonbones-creator-support/CCArmatureDisplay.cpp](), [native/cocos/editor-support/dragonbones-creator-support/CCArmatureCacheDisplay.cpp]()

---

## Shared Middleware Infrastructure

Both Spine and DragonBones native renderers use the `MiddlewareManager` singleton:
- `getMeshBuffer(vertexFormat)`: Returns a shared `MeshBuffer` for geometry.
- `addTimer(renderer)` / `removeTimer(renderer)`: Registers renderers for per-frame C++ `render()` callbacks.

Sources: [native/cocos/editor-support/spine-creator-support/SkeletonRenderer.cpp:119-132](), [native/cocos/editor-support/spine-creator-support/SkeletonCacheAnimation.cpp:88-90](), [platforms/native/engine/jsb-spine-skeleton.js:386-408]()

---

# Page: Native Development

# Native Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/get-native-external-version.js
- .github/workflows/native-bindings.yml
- .github/workflows/native-clang-format.yml
- .github/workflows/native-compile-linux.yml
- .github/workflows/native-compile-platforms.yml
- .github/workflows/native-linter-android.yml
- .github/workflows/native-simulator.yml
- .github/workflows/native-sync-template-version.yml
- .github/workflows/native-unit-test.yml
- .github/workflows/web-check_version.yml
- .github/workflows/web-npm_test.yml
- .github/workflows/web-quality.yml
- README.md
- README.zh-CN.md
- docs/TS_CODING_STYLE.md
- native/.gitignore
- native/CMakeLists.txt
- native/README.md
- native/cocos/bindings/jswrapper/v8/Class.cpp
- native/cocos/bindings/jswrapper/v8/Class.h
- native/cocos/bindings/jswrapper/v8/Object.cpp
- native/cocos/bindings/jswrapper/v8/Object.h
- native/cocos/bindings/jswrapper/v8/ObjectWrap.cpp
- native/cocos/bindings/jswrapper/v8/ObjectWrap.h
- native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp
- native/cocos/bindings/jswrapper/v8/ScriptEngine.h
- native/cocos/bindings/jswrapper/v8/Utils.cpp
- native/cocos/bindings/jswrapper/v8/Utils.h
- native/cocos/bindings/manual/jsb_cocos_manual.cpp
- native/cocos/bindings/manual/jsb_gfx_manual.cpp
- native/cocos/bindings/manual/jsb_global.cpp
- native/cocos/core/TypedArray.cpp
- native/cocos/core/TypedArray.h
- native/cocos/platform/Image.cpp
- native/cocos/platform/Image.h
- native/cocos/platform/openharmony/napi/NapiPromiseBridge.cpp
- native/gulpfile.js
- native/package-lock.json
- native/package.json
- native/utils/clear-platform.js
- native/utils/git.js
- native/utils/update-external.js
- templates/common/CMakeLists.txt
- templates/harmonyos-next/entry/src/main/ets/workers/cocos_worker.ets

</details>



This page provides an overview of the native platform development layer: its directory structure, the CMake build configuration system, the JavaScript binding (JSB) architecture, and how graphics backends are selected per platform.

For the CMake build system in detail, see [Build System](#6.1). For JSB internals including V8 lifecycle, `se::Class` registration, and SWIG auto-generation, see [JavaScript Bindings](#6.2). For the GLES2/3, Vulkan, and Metal backend implementations, see [Native Graphics Implementations](#6.3). For native entry points and OS bridging, see [Platform Layer and Native Engine](#6.4).

---

## Repository Layout

The native layer lives entirely inside the `native/` directory.

| Path | Purpose |
|---|---|
| `native/CMakeLists.txt` | Root CMake build definition; feature flags, platform routing, source lists |
| `native/cocos/` | C++ engine source (platform, bindings, GFX, audio, etc.) |
| `native/cocos/bindings/` | JavaScript binding layer (`jswrapper/`, `manual/`, `auto/`) |
| `native/cocos/platform/` | Platform abstraction implementations (Android, iOS, Windows, OHOS, …) |
| `native/external/` | Prebuilt third-party libraries (downloaded separately) |
| `native/tools/` | Developer tools: SWIG config, simulator launcher |
| `native/utils/` | Node.js utilities: `download-deps.js`, `clear-platform.js`, `update-external.js` |
| `native/gulpfile.js` | Gulp task definitions (`init`, `gen-simulator`, `clean-simulator`) |
| `templates/common/CMakeLists.txt` | CMake template used by generated game projects |

Sources: [native/README.md:1-5](), [native/CMakeLists.txt:6-8](), [native/gulpfile.js:28-35](), [native/package.json:1-7]()

---

## Platform Support Matrix

**Diagram: Platform to Graphics Backend**

```mermaid
graph LR
    Android["Android\n(ANDROID)"] --> GLES3["CC_USE_GLES3"]
    Windows["Windows\n(WINDOWS)"] --> GLES3
    OHOS["OHOS / OpenHarmony"] --> GLES3
    macOS["macOS\n(MACOSX)"] --> Metal["CC_USE_METAL"]
    iOS["iOS\n(IOS)"] --> Metal
    NX["Nintendo NX\n(NX)"] --> Vulkan["CC_USE_VULKAN"]
    ServerMode["Server Mode\n(USE_SERVER_MODE)"] --> NoGfx["no graphics backend"]
```

Sources: [native/CMakeLists.txt:69-95]()

The `USE_SERVER_MODE` flag disables all graphics backends and is intended for headless/server deployments [native/CMakeLists.txt:89-95]().

---

## CMake Feature Flags

`native/CMakeLists.txt` defines all build-time feature flags using `cc_set_if_undefined`, which sets a variable only if not already provided by the outer project. Game projects (generated by Cocos Creator) pass their own values before including the engine CMake file.

### Key Feature Flags

| Flag | Default | Notes |
|---|---|---|
| `USE_SE_V8` | `ON` | V8 as script engine [native/CMakeLists.txt:16]() |
| `CC_USE_GLES3` | platform | GLES3 graphics [native/CMakeLists.txt:74]() |
| `CC_USE_VULKAN` | `OFF` | Vulkan graphics [native/CMakeLists.txt:75]() |
| `CC_USE_METAL` | platform | Metal (Apple only) [native/CMakeLists.txt:78]() |
| `USE_AUDIO` | `ON` | Audio engine [native/CMakeLists.txt:23]() |
| `USE_SOCKET` | `ON` | WebSocket / SocketIO [native/CMakeLists.txt:22]() |
| `USE_VIDEO` | `ON` | Video player (mobile only) [native/CMakeLists.txt:25]() |
| `USE_WEBVIEW` | `ON` | WebView component (mobile only) [native/CMakeLists.txt:26]() |
| `USE_DRAGONBONES` | `ON` | DragonBones runtime [native/CMakeLists.txt:28]() |
| `USE_SPINE_3_8` | `ON` | Spine 3.8 runtime [native/CMakeLists.txt:29]() |
| `USE_PHYSICS_PHYSX` | `OFF` | PhysX physics [native/CMakeLists.txt:39]() |
| `USE_V8_DEBUGGER` | `ON` | V8 inspector WebSocket server [native/CMakeLists.txt:20]() |
| `USE_SERVER_MODE` | `OFF` | Headless / server mode [native/CMakeLists.txt:43]() |

Sources: [native/CMakeLists.txt:14-60]()

---

## Gulp Build Tasks

`native/gulpfile.js` exposes tasks consumed by the Cocos Creator editor and CI:

| Task | What it does |
|---|---|
| `init` | Runs `utils/download-deps.js` to fetch external libraries [native/gulpfile.js:48-51]() |
| `gen-simulator` | CMake-configures and builds the simulator app [native/gulpfile.js:53-156]() |
| `clean-simulator` | Strips build artifacts but keeps the final executable [native/gulpfile.js:162-192]() |

The `gen-simulator` task passes `-DCC_DEBUG_FORCE=ON -DUSE_V8_DEBUGGER_FORCE=ON` to CMake so the simulator always has debug/inspector support [native/gulpfile.js:93]().

Sources: [native/gulpfile.js:48-192]()

---

## JavaScript Binding Architecture

All TypeScript game code runs inside a V8 isolate. The JSB layer bridges TypeScript objects to native C++ objects.

**Diagram: JSB Core Component Relationships**

```mermaid
graph TD
    TS["TypeScript / JS Game Code"] -->|"calls native API"| V8["V8 Isolate\n(v8::Isolate)"]
    V8 --> SE["se::ScriptEngine\n(ScriptEngine.h/.cpp)"]
    SE -->|"owns"| GlobalObj["se::Object (_globalObj)\nglobal JS object"]
    SE -->|"invokes on start()"| RegCallbacks["_registerCallbackArray\n(RegisterCallback functions)"]
    RegCallbacks --> AutoBindings["jsb_cocos_auto.cpp\nSWIG-generated"]
    RegCallbacks --> GlobalBindings["jsb_global.cpp\nrequire, performance.now, jsb.loadImage"]
    RegCallbacks --> ManualBindings["jsb_cocos_manual.cpp\nlocalStorage, PlistParser"]
    SE -->|"tracks"| Map["se::NativePtrToObjectMap\n(native ptr -> se::Object*)"]
    GlobalObj -->|"wraps"| OBJ["se::Object\n(Object.h/.cpp)"]
    OBJ -->|"GC finalize"| Finalize["nativeObjectFinalizeHook()\nremoves from NativePtrToObjectMap"]
```

Sources: [native/cocos/bindings/jswrapper/v8/ScriptEngine.h:25-63](), [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:63-147](), [native/cocos/bindings/jswrapper/v8/Object.h:26-48](), [native/cocos/bindings/jswrapper/v8/Object.cpp:121-140](), [native/cocos/bindings/manual/jsb_global.cpp:114-147]()

### `se::ScriptEngine` Lifecycle

The `ScriptEngine` is a singleton. Its lifecycle follows key stages:

1. **Initialization** — Creates the `v8::Isolate` and `v8::Context`.
2. **Post-Init** — Installs error handlers, initializes `NativePtrToObjectMap`, creates the global object `_globalObj`, and overrides `console.*` methods [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:148-218]().
3. **Registration** — Invokes every function in `_registerCallbackArray`. This is where all native binding registrations run.
4. **Cleanup** — Calls `Object::cleanup()`, disposes the V8 isolate, and destroys `NativePtrToObjectMap` [native/cocos/bindings/jswrapper/v8/Object.cpp:148-152]().

Sources: [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:63-218](), [native/cocos/bindings/jswrapper/v8/Object.cpp:148-152]()

### `se::Object` and GC

`se::Object` wraps a `v8::Persistent<v8::Object>` and is ref-counted. The class `JSBPersistentHandleVisitor` (in `Object.cpp`) visits all persistent V8 handles during GC; for each handle with the `MAGIC_CLASS_ID_JSB` class tag, it removes the mapping from `NativePtrToObjectMap` and calls the finalize callback [native/cocos/bindings/jswrapper/v8/Object.cpp:57-103]().

Sources: [native/cocos/bindings/jswrapper/v8/Object.cpp:57-140]()

### CommonJS Module System

`jsb_global.cpp` implements a CommonJS `require` system:

- `gModuleCache` caches loaded modules by path [native/cocos/bindings/manual/jsb_global.cpp:137]().
- `doModuleRequire()` reads the script via the `FileOperationDelegate`, evaluates it, and caches `module.exports` [native/cocos/bindings/manual/jsb_global.cpp:149-173]().
- The global `require` function bridges JS calls to the native loader [native/cocos/bindings/manual/jsb_global.cpp:139-147]().

Sources: [native/cocos/bindings/manual/jsb_global.cpp:135-173]()

---

## CI/CD Overview

Several GitHub Actions workflows govern native CI:

| Workflow | Trigger | What it does |
|---|---|---|
| `native-compile-platforms.yml` | PR to `native/` | Compiles for Windows, Android (Minimal/Full), etc. [.github/workflows/native-compile-platforms.yml:1-152]() |
| `native-simulator.yml` | PR to `native/` | Builds the simulator on Windows and macOS [.github/workflows/native-simulator.yml:1-81]() |
| `native-bindings.yml` | PR Merge | Automatically regenerates JSB bindings and `DebugInfos.cpp` [.github/workflows/native-bindings.yml:1-56]() |

Sources: [.github/workflows/native-compile-platforms.yml](), [.github/workflows/native-simulator.yml](), [.github/workflows/native-bindings.yml]()

---

## Subsystem Pages

| Page | Coverage |
|---|---|
| [Build System](#6.1) | CMake structure, feature routing, Gulp tasks, dependency management, CI compile workflows |
| [JavaScript Bindings](#6.2) | V8 `ScriptEngine` lifecycle, `se::Object`/`se::Class` wrapping, `NativePtrToObjectMap`, GC finalization, `jsb_global.cpp`, manual bindings, SWIG pipeline |
| [Native Graphics Implementations](#6.3) | GLES2/3 device init and command functions, Vulkan GPU object model, Metal `CCMTLDevice` and `CCMTLCommandBuffer` |
| [Platform Layer and Native Engine](#6.4) | Native `Engine.cpp` lifecycle, Android/OpenHarmony entry points, native audio/network/UI implementations |

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/automation_labels.yml
- .github/workflows/build-wasm-libs.yml
- .github/workflows/generate-emsdk-cache.yml
- .github/workflows/get-native-external-version.js
- .github/workflows/interface-check-report.js
- .github/workflows/native-bindings.yml
- .github/workflows/native-clang-format.yml
- .github/workflows/native-compile-linux.yml
- .github/workflows/native-compile-platforms.yml
- .github/workflows/native-linter-android.yml
- .github/workflows/native-simulator.yml
- .github/workflows/native-sync-template-version.yml
- .github/workflows/native-unit-test.yml
- .github/workflows/package-size-check.js
- .github/workflows/run_test_cases.yml
- .github/workflows/run_test_cases_pr_comment.yml
- .github/workflows/web-check_version.yml
- .github/workflows/web-interface-check.yml
- .github/workflows/web-npm_test.yml
- .github/workflows/web-quality.yml
- README.md
- README.zh-CN.md
- cocos/asset/asset-manager/plist-parser.ts
- docs/TS_CODING_STYLE.md
- native/.gitignore
- native/README.md
- native/cmake/predefine.cmake
- native/cmake/scripts/plugins_parser.js
- native/cocos/audio/common/utils/include/tinysndfile.h
- native/cocos/audio/include/AudioMacros.h
- native/cocos/editor-support/spine-wasm/CMakeLists.txt
- native/cocos/editor-support/spine/3.8/spine/Vector.h
- native/cocos/editor-support/spine/4.2/spine/Vector.h
- native/cocos/platform/openharmony/napi/NapiPromiseBridge.cpp
- native/cocos/plugins/bus/EventBus.cpp
- native/cocos/plugins/bus/EventBus.h
- native/gulpfile.js
- native/package-lock.json
- native/package.json
- native/utils/CMakeLists.header.txt
- native/utils/clear-platform.js
- native/utils/generate_compile_commands_android.sh
- native/utils/git.js
- native/utils/update-external.js
- scripts/native-pack-tool/package-lock.json
- scripts/native-pack-tool/package.json
- scripts/native-pack-tool/scripts/task.js
- scripts/native-pack-tool/source/base/default.ts
- scripts/native-pack-tool/source/base/manager.ts
- scripts/native-pack-tool/source/cocosConfig.ts
- scripts/native-pack-tool/source/index.ts
- scripts/native-pack-tool/source/platforms/android.ts
- scripts/native-pack-tool/source/platforms/google-play.ts
- scripts/native-pack-tool/source/platforms/harmonyos-next.ts
- scripts/native-pack-tool/source/platforms/ios.ts
- scripts/native-pack-tool/source/platforms/mac-os.ts
- scripts/native-pack-tool/source/platforms/mac.ts
- scripts/native-pack-tool/source/platforms/ohos.ts
- scripts/native-pack-tool/source/platforms/windows.ts
- scripts/native-pack-tool/source/utils.ts
- templates/android/build/build.gradle
- templates/android/build/gradle.properties
- templates/android/build/gradle/wrapper/gradle-wrapper.properties
- templates/android/template/CMakeLists.txt
- templates/android/template/app/AndroidManifest.xml
- templates/android/template/app/build.gradle
- templates/android/template/build.gradle
- templates/android/template/instantapp/AndroidManifest.xml
- templates/android/template/instantapp/build.gradle
- templates/cmake/android.cmake
- templates/cmake/common.cmake
- templates/google-play/build/gradle.properties
- templates/google-play/template/app/build.gradle
- templates/google-play/template/instantapp/build.gradle
- templates/harmonyos-next/entry/src/main/ets/workers/cocos_worker.ets
- templates/linux/CMakeLists.txt

</details>



The Cocos Creator Engine native build system is responsible for configuring, compiling, and packaging the engine's C++ components for multiple platforms (iOS, Android, Windows, macOS, OpenHarmony/OHOS, and Linux). The system is centered around **CMake** for cross-platform project generation, with **Gulp** and **npm** scripts for automation, and **GitHub Actions** for continuous integration and testing.

---

## System Overview

The build system is composed of several interacting layers and tools. The following diagram maps the main build system entities to their code locations and roles.

**Diagram: Build System Code Entities and Flow**

```mermaid
graph TD
    subgraph "BuildConfig"
        Predefine["native/cmake/predefine.cmake"] --> FeatureToggles["Feature Toggles (cc_set_if_undefined)"]
        Predefine --> PlatformDetection["Platform Routing (CC_PLATFORM_XXX)"]
        NativePack["scripts/native-pack-tool"] --> CMakeInvoke["CMake Invocation"]
    end

    subgraph "Automation"
        Gulpfile["native/gulpfile.js"] --> GulpTasks["Gulp Tasks (gen-simulator, init)"]
        GulpTasks --> DownloadDeps["download-deps.py / update-external.js"]
        GulpTasks --> CMakeInvoke
    end

    subgraph "CI_CD"
        GithubActions[".github/workflows/native-compile-platforms.yml"] --> MatrixBuild["Matrix Build (Debug/Release, Arch)"]
        GithubActions --> ExternalFetch["get-native-external-version.js"]
        RunTest[".github/workflows/run_test_cases.yml"] --> GenBindings["genbindings.js (SWIG)"]
    end

    CMakeInvoke --> MatrixBuild
    ExternalFetch --> DownloadDeps
    GulpTasks --> GenBindings
```

Sources: [native/gulpfile.js:48-51](), [native/cmake/predefine.cmake:2-88](), [.github/workflows/run_test_cases.yml:114-120](), [scripts/native-pack-tool/source/base/default.ts:71-91]()

## Native CMake Configuration

The core of the native build is defined in CMake. The system uses `native/cmake/predefine.cmake` to establish the environment, platform macros, and compiler flags.

### Platform Routing and Detection
The system identifies the target platform using `CMAKE_SYSTEM_NAME` and assigns a numeric `CC_PLATFORM` ID [native/cmake/predefine.cmake:2-12]().

| Platform | CMake Variable | Platform Folder | CC_PLATFORM ID |
| :--- | :--- | :--- | :--- |
| iOS | `IOS` | `ios` | 1 |
| Windows | `WINDOWS` | `windows` | 2 |
| Android | `ANDROID` | `android` | 3 |
| macOS | `MACOSX` | `mac` | 4 |
| OHOS | `OHOS` | `ohos` | 5 |
| Linux | `LINUX` | `linux` | 6 |
| Emscripten | `EMSCRIPTEN` | N/A | 9 |

Sources: [native/cmake/predefine.cmake:34-88]()

### Feature Flags and Toggles
Feature toggles are managed via the `cc_set_if_undefined` macro [native/cmake/predefine.cmake:187-191](). These flags control the inclusion of modules like physics, middleware, and rendering backends.

*   **Graphics Backends:** Managed via variables like `CC_USE_GLES3`, `CC_USE_VULKAN`, and `CC_USE_METAL` [scripts/native-pack-tool/source/base/default.ts:23-26]().
*   **Job System:** Configurable between TBB and Taskflow [scripts/native-pack-tool/source/base/default.ts:17-18]().
*   **Middleware:** Includes Spine (`USE_SPINE_3_8`, `USE_SPINE_4_2`) and DragonBones [native/gulpfile.js:85-91]().

## Automation and Gulp Tasks

The engine uses Gulp to orchestrate complex multi-step build processes, specifically for local development and simulator generation.

### Key Gulp Tasks
*   **`init`**: Runs `node ./utils/download-deps.js` to fetch pre-compiled native binaries and headers [native/gulpfile.js:48-51]().
*   **`gen-simulator`**: A comprehensive task that:
    1.  Cleans the `./simulator` directory [native/gulpfile.js:55]().
    2.  Locates the system `cmake` binary [native/gulpfile.js:59-67]().
    3.  Configures the project using platform-specific generators (e.g., `Visual Studio 17 2022` for Win32, `Xcode` for macOS) [native/gulpfile.js:77-83]().
    4.  Sets force-debug flags `CC_DEBUG_FORCE=ON` and `USE_V8_DEBUGGER_FORCE=ON` [native/gulpfile.js:93]().
    5.  Builds the project using `cmake --build` in `Release` configuration [native/gulpfile.js:122-133]().
*   **`clean-simulator`**: Deletes platform-specific build artifacts like `.lib`, `.exp` (Windows) or `.a` (macOS) [native/gulpfile.js:162-188]().

Sources: [native/gulpfile.js:53-156](), [native/gulpfile.js:162-188]()

## CI/CD GitHub Actions Workflows

The engine repository employs a robust CI/CD pipeline to ensure cross-platform compatibility and code quality.

### Native Compile Platform (`native-compile-platforms.yml`)
This workflow performs matrix builds for all supported native targets.
*   **Windows:** Builds both `Debug` and `Release` using `Visual Studio 2022` [native-compile-platforms.yml:16-65](). It explicitly enables features like `USE_PHYSICS_PHYSX` and `CC_USE_VULKAN` via a generated `cfg.cmake` [native-compile-platforms.yml:51-54]().
*   **Android:** Builds for `armeabi-v7a`, `arm64-v8a`, `x86`, and `x86_64` using the Android NDK (r28b) [native-compile-platforms.yml:139-151]().
*   **Minimal Android:** A special job that forces `CI_FORCE_MINIMAL_FEATURES ON` to test the engine with stripped-down modules [native-compile-platforms.yml:67-137]().

### Test Case Execution (`run_test_cases.yml`)
Automated testing triggered by PR comments (e.g., `@cocos-robot run test cases`).
1.  **Rebase & Merge:** Ensures the PR is tested against the latest base branch [run_test_cases.yml:74-93]().
2.  **External Sync:** Uses `get-native-external-version.js` to determine the correct version of the `cocos-engine-external` repository to clone [run_test_cases.yml:95-113]().
3.  **Binding Generation:** Executes `node genbindings.js` to create the C++/JS glue code [run_test_cases.yml:114-120]().
4.  **Scheduler Integration:** Dispatches jobs to a dedicated testing cluster via the `scheduler cicd` command [run_test_cases.yml:145-154]().

Sources: [.github/workflows/native-compile-platforms.yml:1-151](), [.github/workflows/run_test_cases.yml:1-154]()

## Dependency Management

Native dependencies (pre-built libraries like V8, PhysX, and GFX backends) are hosted in the `cocos-engine-external` repository.

*   **`get-native-external-version.js`**: A utility script used in workflows to resolve the required tag/branch of the external repository based on the current engine version [native-compile-platforms.yml:33]().
*   **`download-deps.py`**: Invoked via `gulp init`, this script handles the actual fetching and extraction of these binaries into `native/external` [native/gulpfile.js:49]().
*   **External Archive**: Workflows often use `git archive` combined with `tar` to efficiently extract specific library versions into the `native/external` directory [run_test_cases.yml:112]().

## Platform Packaging Tool (`native-pack-tool`)

Located in `scripts/native-pack-tool`, this TypeScript-based utility manages the final packaging and project generation for the editor.

### Android Platform Lifecycle (`AndroidPackTool`)
The `AndroidPackTool` class encapsulates the Android build logic:
*   **`copyPlatformTemplate`**: Copies the base template from the engine to the project directory, performing version validation [android.ts:46-63]().
*   **`make`**: Handles the execution of `gradlew` (or `gradlew.bat`). It updates `JAVA_HOME` and `PATH` dynamically [android.ts:84-97](). It supports building standard APKs (`assembleDebug/Release`), Android Instant Apps, and Google App Bundles (`.aab`) [android.ts:110-143]().
*   **`setOrientation`**: Manipulates `AndroidManifest.xml` to inject screen orientation settings (landscape, portrait, sensor) [android.ts:150-182]().

### CMake Config Generation
The `generateCMakeConfig` method (inherited from `NativePackTool`) populates a `cfg.cmake` file with JS-defined project settings, such as `XXTEAKEY` for script encryption and feature toggles like `USE_AUDIO` or `USE_VIDEO` [base/default.ts:11-55]().

Sources: [scripts/native-pack-tool/source/platforms/android.ts:41-145](), [scripts/native-pack-tool/source/base/default.ts:71-91]()

## Root `package.json` Scripts

The root `package.json` provides high-level entry points for build operations:
*   **`npm install`**: Triggers the setup of the development environment [README.md:68-69]().
*   **`npm run build`**: Standard command to build the engine outside of the Cocos Creator editor [README.md:79-80]().
*   **`clear-platform`**: A utility script (`native/utils/clear-platform.js`) to wipe platform-specific native builds [native/package.json:6]().

Sources: [README.md:68-80](), [native/package.json:5-7]()

---

# Page: JavaScript Bindings

# JavaScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/jsb.d.ts
- cocos/core/geometry/geometry-native-ext.ts
- cocos/core/math/math-native-ext.ts
- cocos/native-binding/impl.ts
- cocos/native-binding/index.ts
- cocos/render-scene/core/pass-utils.ts
- cocos/render-scene/core/pass.jsb.ts
- cocos/scene-graph/index.jsb.ts
- native/CMakeLists.txt
- native/cocos/base/TypeDef.h
- native/cocos/bindings/jswrapper/PrivateObject.h
- native/cocos/bindings/jswrapper/jsvm/Class.cpp
- native/cocos/bindings/jswrapper/jsvm/CommonHeader.h
- native/cocos/bindings/jswrapper/jsvm/HelperMacros.h
- native/cocos/bindings/jswrapper/jsvm/Object.cpp
- native/cocos/bindings/jswrapper/jsvm/Object.h
- native/cocos/bindings/jswrapper/jsvm/ScriptEngine.cpp
- native/cocos/bindings/jswrapper/jsvm/ScriptEngine.h
- native/cocos/bindings/jswrapper/jsvm/Utils.cpp
- native/cocos/bindings/jswrapper/jsvm/Utils.h
- native/cocos/bindings/jswrapper/napi/ScriptEngine.cpp
- native/cocos/bindings/jswrapper/napi/Utils.cpp
- native/cocos/bindings/jswrapper/v8/Class.cpp
- native/cocos/bindings/jswrapper/v8/Class.h
- native/cocos/bindings/jswrapper/v8/Object.cpp
- native/cocos/bindings/jswrapper/v8/Object.h
- native/cocos/bindings/jswrapper/v8/ObjectWrap.cpp
- native/cocos/bindings/jswrapper/v8/ObjectWrap.h
- native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp
- native/cocos/bindings/jswrapper/v8/ScriptEngine.h
- native/cocos/bindings/jswrapper/v8/Utils.cpp
- native/cocos/bindings/jswrapper/v8/Utils.h
- native/cocos/bindings/manual/Box2dCallbacks.cpp
- native/cocos/bindings/manual/jsb_cocos_manual.cpp
- native/cocos/bindings/manual/jsb_conversions.h
- native/cocos/bindings/manual/jsb_conversions_spec.cpp
- native/cocos/bindings/manual/jsb_conversions_spec.h
- native/cocos/bindings/manual/jsb_gfx_manual.cpp
- native/cocos/bindings/manual/jsb_global.cpp
- native/cocos/bindings/manual/jsb_global.h
- native/cocos/bindings/manual/jsb_global_init.cpp
- native/cocos/bindings/manual/jsb_global_init.h
- native/cocos/bindings/manual/jsb_network_manual.cpp
- native/cocos/core/TypedArray.cpp
- native/cocos/core/TypedArray.h
- native/cocos/core/assets/EffectAsset.cpp
- native/cocos/core/assets/EffectAsset.h
- native/cocos/core/assets/Material.cpp
- native/cocos/core/assets/Material.h
- native/cocos/core/builtin/BuiltinResMgr.cpp
- native/cocos/core/builtin/BuiltinResMgr.h
- native/cocos/network/Downloader-curl.cpp
- native/cocos/network/Downloader-curl.h
- native/cocos/network/Downloader-java.cpp
- native/cocos/network/Downloader-java.h
- native/cocos/network/Downloader.cpp
- native/cocos/network/Downloader.h
- native/cocos/network/DownloaderImpl-apple.mm
- native/cocos/network/DownloaderImpl.h
- native/cocos/platform/Image.cpp
- native/cocos/platform/Image.h
- native/cocos/platform/interfaces/modules/Device.cpp
- native/cocos/platform/interfaces/modules/Device.h
- native/cocos/platform/openharmony/napi/NapiPromiseBridge.h
- native/cocos/platform/openharmony/napi/NapiValueConverter.cpp
- native/cocos/platform/openharmony/napi/NapiValueConverter.h
- native/cocos/renderer/core/PassUtils.cpp
- native/cocos/renderer/core/PassUtils.h
- native/cocos/renderer/core/ProgramLib.cpp
- native/cocos/renderer/core/ProgramLib.h
- native/cocos/scene/Pass.cpp
- native/cocos/scene/Pass.h
- native/extensions/assets-manager/AsyncTaskPool.cpp
- native/tools/bindings-generator/generator.py
- native/tools/bindings-generator/targets/spidermonkey/conversions.yaml
- native/tools/bindings-generator/targets/spidermonkey/templates/constructor.c
- native/tools/bindings-generator/targets/spidermonkey/templates/constructor_overloaded.c
- native/tools/bindings-generator/targets/spidermonkey/templates/ctor.c
- native/tools/bindings-generator/targets/spidermonkey/templates/ctor_overloaded.c
- native/tools/bindings-generator/targets/spidermonkey/templates/ifunction.c
- native/tools/bindings-generator/targets/spidermonkey/templates/ifunction_overloaded.c
- native/tools/bindings-generator/targets/spidermonkey/templates/public_field.c
- native/tools/bindings-generator/targets/spidermonkey/templates/sfunction.c
- native/tools/bindings-generator/targets/spidermonkey/templates/sfunction_overloaded.c
- native/tools/bindings-generator/targets/spidermonkey/templates/struct_constructor.c
- platforms/native/engine/index.js
- templates/common/CMakeLists.txt

</details>



## Purpose and Scope

This document explains the JavaScript Bindings (JSB) system in Cocos Engine, which enables JavaScript code to interact with native C++ code. JSB is a critical component of the Cocos Engine's cross-platform architecture, allowing developers to write game logic in JavaScript while still leveraging the performance benefits of native code for computationally intensive operations. For information about the native graphics implementations that the JavaScript code can access through these bindings, see [Native Graphics Implementations](#6.3).

## Overview

JavaScript Bindings serve as the bridge between the JavaScript runtime environment and the native C++ codebase of the Cocos Engine. This system automatically generates wrapper code that exposes C++ classes, functions, and properties to JavaScript, allowing seamless interoperation between the two languages.

```mermaid
graph TD
    subgraph "JavaScript Layer"
        A["JavaScript Game Code"]
        B["JavaScript Engine API"]
    end
    
    subgraph "Binding Layer"
        C["JavaScript Bindings"]
    end
    
    subgraph "Native Layer"
        D["C++ Core Engine"]
        E["Platform-specific Code"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [native/tools/bindings-generator/generator.py:1-209]()

## V8 ScriptEngine Lifecycle

The `se::ScriptEngine` class manages the JavaScript runtime environment, primarily using V8. Its lifecycle involves initialization, starting, and cleanup hooks. The engine is configured to use V8 by default, as indicated by the `USE_SE_V8` CMake option [native/CMakeLists.txt:15]().

### Initialization (`init`)

The `se::ScriptEngine::init()` method [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:500]() sets up the V8 isolate, creates a global context, and initializes various internal components. This includes:
- Setting up the V8 platform and creating a new `v8::Isolate`.
- Creating a `v8::Context` and entering it.
- Initializing the `se::Object` and `se::Class` systems.
- Setting up the global object with essential functions like `log` and `gc`.
- Registering console logging functions (`jsbConsoleLog`, `jsbConsoleDebug`, `jsbConsoleInfo`, `jsbConsoleWarn`, `jsbConsoleError`, `jsbConsoleAssert`) [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:175-210]().
- Initializing the `NativePtrToObjectMap` [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:510]().

### Start Hooks (`start`)

The `se::ScriptEngine::start()` method [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:530]() executes the main JavaScript entry point. This typically involves:
- Loading and executing the `main.js` script.
- Registering all auto-generated and manual bindings.
- Setting up the `jsb` global object.

### Cleanup Hooks (`cleanup`)

The `se::ScriptEngine::cleanup()` method [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:540]() is responsible for releasing resources held by the JavaScript engine. This includes:
- Performing a final garbage collection (`garbageCollect()`) [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:542]().
- Cleaning up the `se::Object` system, which involves iterating through persistent handles and invoking finalize callbacks [native/cocos/bindings/jswrapper/v8/Object.cpp:148-151]().
- Disposing of the V8 isolate and platform.

```mermaid
graph TD
    A[ScriptEngine::init()] --> B{V8 Isolate & Context Setup};
    B --> C{se::Object & se::Class Init};
    C --> D{Global Object Setup (log, gc)};
    D --> E{NativePtrToObjectMap Init};
    E --> F[ScriptEngine::start()];
    F --> G{Load & Execute main.js};
    G --> H{Register Bindings (Auto & Manual)};
    H --> I{Setup jsb Global Object};
    I --> J[ScriptEngine::cleanup()];
    J --> K{Final GC};
    K --> L{se::Object Cleanup (Finalize Callbacks)};
    L --> M{Dispose V8 Isolate};
```

Sources:
- [native/CMakeLists.txt:15]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:500]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:530]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:540]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:542]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:175-210]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:510]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:148-151]()

## `se::Object` and `se::Class` Wrapping

The `jswrapper` module provides core classes like `se::Object` and `se::Class` to manage the mapping between C++ objects/classes and their JavaScript counterparts.

### `se::Object`

An `se::Object` [native/cocos/bindings/jswrapper/v8/Object.h:100]() represents a JavaScript object. It holds a reference to the underlying V8 `v8::Persistent<v8::Object>` and can be associated with a native C++ pointer (`_privateData`) and a `PrivateObjectBase` wrapper (`_privateObject`) [native/cocos/bindings/jswrapper/v8/Object.h:110-111]().

Key functionalities of `se::Object`:
- **Creation**: `Object::createPlainObject()` [native/cocos/bindings/jswrapper/v8/Object.cpp:161]() creates a new plain JavaScript object. `Object::createObjectWithClass()` [native/cocos/bindings/jswrapper/jsvm/Object.cpp:58]() creates an object associated with a specific `se::Class`.
- **Property Access**: `setProperty()` [native/cocos/bindings/jswrapper/jsvm/Object.cpp:63]() and `getProperty()` [native/cocos/bindings/jswrapper/jsvm/Object.cpp:75]() allow setting and getting properties on the JavaScript object.
- **Native Data Association**: `setPrivateData()` [native/cocos/bindings/jswrapper/v8/Object.h:110]() links a C++ object to the `se::Object`. This is crucial for exposing C++ instances to JavaScript.
- **Reference Counting**: `se::Object` uses reference counting (`incRef()`, `decRef()`) to manage its lifetime. When the reference count drops to zero, the `se::Object` is destroyed.
- **GC Weak Callback**: `se::Object` instances associated with native C++ objects are registered with V8's garbage collector using weak callbacks. When the JavaScript object is no longer reachable, V8 invokes a finalizer, which then calls `Object::nativeObjectFinalizeHook()` [native/cocos/bindings/jswrapper/v8/Object.cpp:121]() to clean up the native C++ object and remove its mapping from `NativePtrToObjectMap`.

### `se::Class`

An `se::Class` [native/cocos/bindings/jswrapper/v8/Class.h:60]() represents a C++ class in the JavaScript environment. It defines the constructor, methods, and properties that will be exposed to JavaScript.

Key functionalities of `se::Class`:
- **Registration**: `se::Class::define()` [native/cocos/bindings/jswrapper/v8/Class.cpp:100]() registers a C++ class with the JavaScript engine, creating a JavaScript constructor function.
- **Constructor**: `se::Class` holds a `_constructor` function [native/cocos/bindings/jswrapper/v8/Class.h:66]() that is invoked when `new` is used in JavaScript. This constructor typically creates a native C++ object and associates it with the new `se::Object`.
- **Methods and Properties**: `defineFunction()` [native/cocos/bindings/jswrapper/v8/Class.cpp:140]() and `defineProperty()` [native/cocos/bindings/jswrapper/v8/Class.cpp:160]() expose C++ methods and properties as JavaScript functions and accessors.
- **Finalizer**: `_finalizeFunc` [native/cocos/bindings/jswrapper/v8/Class.h:70]() is a callback function invoked when a JavaScript object associated with this class is garbage collected.

```mermaid
classDiagram
    class "se::Object" {
        +v8::Persistent<v8::Object> _obj
        +void* _privateData
        +PrivateObjectBase* _privateObject
        +se::Class* _cls
        +incRef()
        +decRef()
        +setProperty(name, value)
        +getProperty(name, value)
        +setPrivateData(data)
        +nativeObjectFinalizeHook(seObj)
    }

    class "se::Class" {
        +v8::Persistent<v8::FunctionTemplate> _classTemplate
        +v8::Persistent<v8::Function> _constructor
        +se::Object::FinalizeFunc _finalizeFunc
        +define(className, parentClass, constructor, finalize)
        +defineFunction(name, func)
        +defineProperty(name, getter, setter)
    }

    "se::Object" --> "se::Class" : "_cls"
    "se::Object" --o "PrivateObjectBase" : "_privateObject"
```

Sources:
- [native/cocos/bindings/jswrapper/v8/Object.h:100]()
- [native/cocos/bindings/jswrapper/v8/Object.h:110-111]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:161]()
- [native/cocos/bindings/jswrapper/jsvm/Object.cpp:58]()
- [native/cocos/bindings/jswrapper/jsvm/Object.cpp:63]()
- [native/cocos/bindings/jswrapper/jsvm/Object.cpp:75]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:121]()
- [native/cocos/bindings/jswrapper/v8/Class.h:60]()
- [native/cocos/bindings/jswrapper/v8/Class.cpp:100]()
- [native/cocos/bindings/jswrapper/v8/Class.h:66]()
- [native/cocos/bindings/jswrapper/v8/Class.cpp:140]()
- [native/cocos/bindings/jswrapper/v8/Class.cpp:160]()
- [native/cocos/bindings/jswrapper/v8/Class.h:70]()

## `NativePtrToObjectMap`

The `NativePtrToObjectMap` is a critical component for managing the bidirectional mapping between native C++ pointers and their corresponding `se::Object` instances. It's implemented as a `ccstd::unordered_map<void*, se::Object*>` [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:37]() (or `std::unordered_map<void*, se::Object*>` in `jsvm` [native/cocos/bindings/jswrapper/jsvm/CommonHeader.h:37]()).

- **Purpose**: Ensures that for any given native C++ object, there is at most one `se::Object` wrapper in the JavaScript engine. This prevents redundant JavaScript objects and helps maintain object identity.
- **`emplace()`**: When a new `se::Object` is created for a native C++ pointer, `NativePtrToObjectMap::emplace()` [native/cocos/bindings/jswrapper/jsvm/Object.cpp:114]() is called to add the mapping.
- **`erase()`**: When an `se::Object` is garbage collected or explicitly destroyed, `NativePtrToObjectMap::erase()` [native/cocos/bindings/jswrapper/v8/Object.cpp:85]() is called to remove the mapping.
- **`find()`**: `NativePtrToObjectMap::find()` [native/cocos/bindings/jswrapper/MappingUtils.h:100]() is used to check if a native C++ object already has an `se::Object` wrapper. If it does, the existing `se::Object` is returned, avoiding the creation of a duplicate.

```mermaid
graph TD
    A[Native C++ Object Pointer] -->|Maps to| B[se::Object Instance];
    B -->|Maps to| A;

    subgraph "NativePtrToObjectMap"
        direction LR
        C[void* (Native C++ Pointer)] --> D[se::Object* (JS Wrapper)];
    end

    A -- emplace() --> C;
    B -- erase() --> D;
    C -- find() --> B;
```

Sources:
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:37]()
- [native/cocos/bindings/jswrapper/jsvm/CommonHeader.h:37]()
- [native/cocos/bindings/jswrapper/jsvm/Object.cpp:114]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:85]()
- [native/cocos/bindings/jswrapper/MappingUtils.h:100]()

## GC Weak-Callback Finalization

V8's garbage collector plays a crucial role in managing the lifetime of `se::Object` instances that wrap native C++ objects. This is achieved through weak callbacks.

- **`v8::Persistent<v8::Object>`**: `se::Object` holds a `v8::Persistent<v8::Object>` [native/cocos/bindings/jswrapper/v8/Object.h:100]() which is a strong reference to the JavaScript object. However, when a native C++ object is associated with an `se::Object`, a weak callback is registered.
- **`Object::nativeObjectFinalizeHook()`**: This static method [native/cocos/bindings/jswrapper/v8/Object.cpp:121]() is registered as the finalizer for `se::Object` instances that wrap native C++ objects. When the V8 garbage collector determines that a JavaScript object is no longer reachable, it invokes this hook.
- **Cleanup Logic**: Inside `nativeObjectFinalizeHook()`, the following actions occur:
    1. The mapping from the native C++ pointer to the `se::Object` is removed from `NativePtrToObjectMap` [native/cocos/bindings/jswrapper/v8/Object.cpp:127]().
    2. If a custom finalizer callback (`_finalizeCb`) is set on the `se::Object`, it's invoked [native/cocos/bindings/jswrapper/v8/Object.cpp:131]().
    3. Otherwise, if the `se::Class` associated with the object has a finalizer function (`_finalizeFunc`), it's invoked [native/cocos/bindings/jswrapper/v8/Object.cpp:133-135](). This typically handles the deletion of the native C++ object.
    4. The `se::Object`'s reference count is decremented [native/cocos/bindings/jswrapper/v8/Object.cpp:139]().

This mechanism ensures that native C++ resources are released when their corresponding JavaScript wrappers are garbage collected, preventing memory leaks.

```mermaid
sequenceDiagram
    participant JS as "JavaScript Code"
    participant V8 as "V8 GC"
    participant SE as "se::Object"
    participant NPTOM as "NativePtrToObjectMap"
    participant Cpp as "Native C++ Object"

    JS->>SE: Create se::Object for Cpp
    SE->>NPTOM: emplace(Cpp*, SE*)
    SE->>V8: Register weak callback for SE
    Note over JS,V8: JS object becomes unreachable
    V8->>V8: Run Garbage Collection
    V8-->>SE: Invoke weak callback (nativeObjectFinalizeHook)
    SE->>NPTOM: erase(Cpp*, SE*)
    SE->>Cpp: Invoke _finalizeCb or _finalizeFunc
    SE->>SE: decRef()
    Note over SE,Cpp: Native C++ object and se::Object are destroyed
```

Sources:
- [native/cocos/bindings/jswrapper/v8/Object.h:100]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:121]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:127]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:131]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:133-135]()
- [native/cocos/bindings/jswrapper/v8/Object.cpp:139]()

## CommonJS Module Cache

The JavaScript binding system implements a CommonJS-like module loading mechanism, which includes a module cache to optimize performance and prevent redundant module execution.

- **`gModuleCache`**: A `ccstd::unordered_map<ccstd::string, se::Value>` [native/cocos/bindings/manual/jsb_global.cpp:137]() stores loaded modules, mapping their file paths to their exported `se::Value` (the `exports` object).
- **`doModuleRequire()`**: This function [native/cocos/bindings/manual/jsb_global.cpp:149]() is the core of the module loading.
    1. It first checks `gModuleCache` for the requested module `path`. If found, the cached `se::Value` is returned immediately.
    2. If not in cache, it attempts to load the script content from the file system using `fileOperationDelegate.onGetStringFromFile()` [native/cocos/bindings/manual/jsb_global.cpp:162]().
    3. The script is then executed within a new V8 context, and its `exports` object is stored in `gModuleCache`.
- **`require()`**: This is the JavaScript-facing function [native/cocos/bindings/manual/jsb_global.cpp:140]() that wraps `doModuleRequire()`. It's bound to the global object.

This caching mechanism ensures that a module's code is executed only once, and subsequent `require()` calls for the same module return the cached `exports` object.

```mermaid
flowchart TD
    A[JavaScript: require('moduleA')] --> B{Is 'moduleA' in gModuleCache?};
    B -- Yes --> C[Return cached exports];
    B -- No --> D[Load script content for 'moduleA'];
    D --> E[Execute script in new context];
    E --> F[Get 'exports' object];
    F --> G[Store 'moduleA': exports in gModuleCache];
    G --> C;
```

Sources:
- [native/cocos/bindings/manual/jsb_global.cpp:137]()
- [native/cocos/bindings/manual/jsb_global.cpp:149]()
- [native/cocos/bindings/manual/jsb_global.cpp:162]()
- [native/cocos/bindings/manual/jsb_global.cpp:140]()

## Global Registration via `jsb_global.cpp`

The `jsb_global.cpp` file [native/cocos/bindings/manual/jsb_global.cpp]() is responsible for registering various global functions and objects into the JavaScript environment, making them accessible from any JavaScript code. These are often utility functions or platform-specific APIs.

Key global registrations include:

- **`require`**: The CommonJS module loading function, implemented by `require(se::State &s)` [native/cocos/bindings/manual/jsb_global.cpp:140]() and bound using `SE_BIND_FUNC(require)` [native/cocos/bindings/manual/jsb_global.cpp:147]().
- **`jsb.loadImage`**: A utility function for loading images from URLs. It uses an internal `cc::network::Downloader` (`gLocalDownloader`) [native/cocos/bindings/manual/jsb_global.cpp:66]() to fetch image data and then calls a callback with the image bytes. The `localDownloaderCreateTask` function [native/cocos/bindings/manual/jsb_global.cpp:104]() handles the task creation.
- **`performance.now`**: Provides high-resolution time stamps, typically implemented by `jsb_performance_now(se::State &s)` [native/cocos/bindings/manual/jsb_global.cpp:219]() which uses `std::chrono::high_resolution_clock`.
- **`jsb.garbageCollect`**: Exposes the engine's garbage collection mechanism to JavaScript, allowing manual triggering of GC. This is bound to `seForceGC` [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:87]().
- **`jsb.copyTextToClipboard`**: A platform-specific function to copy text to the system clipboard.
- **`jsb.fileUtils`**: Provides access to native file system operations.
- **`jsb.reflection`**: Enables calling static methods on native Java/Objective-C classes from JavaScript [cocos/native-binding/impl.ts:31-40]().
- **`jsb.bridge`**: Provides a bridge for sending messages between JavaScript and native code [cocos/native-binding/impl.ts:51-59]().
- **`jsb.AudioEngine`**: Exposes native audio playback functionalities [native/cocos/bindings/manual/jsb_global.cpp:300-301]().

These global functions and objects are typically registered within `jsb_register_global_functions(se::Object* globalObj)` [native/cocos/bindings/manual/jsb_global_init.cpp:37]() and `jsb_register_global_properties(se::Object* globalObj)` [native/cocos/bindings/manual/jsb_global_init.cpp:42]().

```mermaid
graph TD
    A[ScriptEngine::getGlobalObject()] --> B{Register require};
    A --> C{Register jsb.loadImage};
    A --> D{Register performance.now};
    A --> E{Register jsb.garbageCollect};
    A --> F{Register jsb.fileUtils};
    A --> G{Register jsb.reflection};
    A --> H{Register jsb.bridge};
    A --> I{Register jsb.AudioEngine};

    B -- SE_BIND_FUNC --> require_func[require(se::State&)];
    C -- Uses --> Downloader[cc::network::Downloader];
    D -- Uses --> chrono[std::chrono::high_resolution_clock];
    E -- Calls --> seForceGC[se::ScriptEngine::garbageCollect()];
    G -- Implemented by --> JavascriptJavaBridge[JavascriptJavaBridge (Android)];
    G -- Implemented by --> JavaScriptObjCBridge[JavaScriptObjCBridge (iOS/macOS)];
    H -- Implemented by --> ScriptNativeBridge[ScriptNativeBridge];
```

Sources:
- [native/cocos/bindings/manual/jsb_global.cpp]()
- [native/cocos/bindings/manual/jsb_global.cpp:140]()
- [native/cocos/bindings/manual/jsb_global.cpp:147]()
- [native/cocos/bindings/manual/jsb_global.cpp:66]()
- [native/cocos/bindings/manual/jsb_global.cpp:104]()
- [native/cocos/bindings/manual/jsb_global.cpp:219]()
- [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:87]()
- [cocos/native-binding/impl.ts:31-40]()
- [cocos/native-binding/impl.ts:51-59]()
- [native/cocos/bindings/manual/jsb_global.cpp:300-301]()
- [native/cocos/bindings/manual/jsb_global_init.cpp:37]()
- [native/cocos/bindings/manual/jsb_global_init.cpp:42]()

## Manual Bindings

While a significant portion of the C++ API is exposed through auto-generated bindings, certain complex or performance-critical functionalities require manual binding. These are typically found in files like `jsb_cocos_manual.cpp` and `jsb_gfx_manual.cpp`.

Manual bindings are necessary for:
- **Custom Type Conversions**: Handling complex data structures or specific C++ types that the auto-generator cannot correctly infer or convert to JavaScript. The `jsb_conversions.h` [native/cocos/bindings/manual/jsb_conversions.h]() and `jsb_conversions_spec.cpp` [native/cocos/bindings/manual/jsb_conversions_spec.cpp]() files define many such custom conversion functions (e.g., `seval_to_native_ptr`, `sevalue_to_native` for various `cc::` types).
- **Optimized Implementations**: Providing highly optimized JavaScript interfaces for C++ functions where direct auto-binding might introduce overhead.
- **Bridging Specific Patterns**: Adapting C++ patterns (e.g., callbacks, event systems) to idiomatic JavaScript.
- **Global Utility Functions**: Registering functions directly onto the `jsb` global object or other specific namespaces.

### `jsb_cocos_manual.cpp`

This file contains manual bindings for core Cocos engine functionalities. Examples might include:
- Custom bindings for `cc::Node` or `cc::Component` methods that require specific handling.
- Utility functions that don't fit into auto-generated classes.

### `jsb_gfx_manual.cpp`

This file focuses on manual bindings for the Graphics Abstraction Layer (GFX). GFX objects often involve complex state management and resource handling, making manual bindings suitable for precise control. Examples include:
- Custom conversions for GFX enums or structs.
- Optimized methods for creating or manipulating GFX resources (buffers, textures, shaders).
- Bridging GFX callbacks or event systems to JavaScript.

Manual bindings typically use `se::Class::defineFunction()`, `se::Class::defineProperty()`, and `se::Object::setProperty()` to expose C++ functions and properties to JavaScript, along with custom `sevalue_to_native` and `nativevalue_to_se` functions for type marshaling.

```mermaid
graph TD
    A[C++ API] --> B{Auto-Generated Bindings};
    A --> C{Manual Bindings};

    subgraph "Manual Binding Files"
        D[jsb_cocos_manual.cpp];
        E[jsb_gfx_manual.cpp];
        F[jsb_conversions.h];
        G[jsb_conversions_spec.cpp];
    end

    C --> D;
    C --> E;
    C --> F;
    C --> G;

    D --> H[Custom cc::Node methods];
    E --> I[Optimized GFX resource creation];
    F --> J[sevalue_to_native<cc::Vec3>];
    G --> K[nativevalue_to_se<cc::Color>];
```

Sources:
- [native/cocos/bindings/manual/jsb_cocos_manual.cpp]()
- [native/cocos/bindings/manual/jsb_gfx_manual.cpp]()
- [native/cocos/bindings/manual/jsb_conversions.h]()
- [native/cocos/bindings/manual/jsb_conversions_spec.cpp]()

## SWIG-based Auto-Binding Generation Pipeline via `genbindings.py`

The majority of the JavaScript bindings are automatically generated using a pipeline driven by the `genbindings.py` script [native/tools/bindings-generator/generator.py](). This script leverages the SWIG (Simplified Wrapper and Interface Generator) tool, or a custom binding generator, to parse C++ headers and produce the necessary C++ wrapper code that interfaces with the JavaScript engine (V8).

### `genbindings.py`

This Python script orchestrates the entire binding generation process.
- **Configuration**: It reads configuration from `.ini` files (e.g., `cocos2dx.ini`, `gfx.ini`) that specify:
    - The C++ headers to be parsed.
    - Classes, methods, and functions to include or exclude.
    - Custom type mappings and conversions.
    - Naming conventions for the generated JavaScript API.
- **Toolchain Setup**: It identifies and sets up the necessary toolchain components, including the Android NDK, LLVM/Clang for parsing C++ headers, and the GCC toolchain [native/tools/bindings-generator/generator.py:77-126]().
- **Invocation of Binding Generator**: For each configured section, `genbindings.py` invokes the core binding generator tool. This tool (which might be a customized version of SWIG or a similar parser) processes the C++ headers and the configuration to produce `.cpp` and `.h` files.
- **Output**: The generated files are placed in the `native/cocos/bindings/auto` directory. These files contain the `se::Class::define()` calls, `SE_BIND_FUNC` macros, and type conversion logic required to expose the C++ API to JavaScript.

### Generated Code Structure

The auto-generated files typically follow a pattern like `jsb_module_auto.cpp` and `jsb_module_auto.h`.
- **`jsb_module_auto.h`**: Contains declarations for registration functions (e.g., `jsb_register_module_auto(se::Object* obj)`).
- **`jsb_module_auto.cpp`**: Contains the implementation of the registration functions. Inside these functions, `se::Class` instances are defined for each C++ class, and their methods and properties are bound using `se::Class::defineFunction()` and `se::Class::defineProperty()`. Type conversions between C++ and `se::Value` are handled by helper functions.

### Example: `Pass` Class Binding

Consider the `cc::scene::Pass` class [native/cocos/scene/Pass.h](). Its properties and methods are exposed to JavaScript through auto-generated bindings.
- The `Pass` class has methods like `initialize()` [native/cocos/scene/Pass.cpp:168]() and `getHandle()` [native/cocos/scene/Pass.cpp:175]().
- The binding generator would create corresponding JavaScript functions for these methods, handling the conversion of arguments from `se::Value` to C++ types and return values from C++ types to `se::Value`.
- The `IPassInfoFull` struct used in `initialize()` [native/cocos/scene/Pass.cpp:168]() would also have its fields mapped for JavaScript object literal input.

```mermaid
flowchart TD
    A[C++ Header Files (e.g., Pass.h)] --> B{genbindings.py};
    C[Configuration (.ini files)] --> B;
    B --> D[Binding Generator Tool (Clang/SWIG-like)];
    D --> E[Generated C++ Binding Files];
    E --> F[jsb_module_auto.cpp];
    E --> G[jsb_module_auto.h];

    F --> H[se::Class::define("cc.scene.Pass", ...)];
    H --> I[se::Class::defineFunction("initialize", js_Pass_initialize)];
    H --> J[se::Class::defineFunction("getHandle", js_Pass_getHandle)];
    I --> K[sevalue_to_native(args[0], &info)];
    J --> L[nativevalue_to_se(retVal, &seRetVal)];

    subgraph "Runtime"
        M[JavaScript Code] --> N[cc.scene.Pass.initialize(...)];
        N --> I;
    end
```

Sources:
- [native/tools/bindings-generator/generator.py]()
- [native/tools/bindings-generator/generator.py:77-126]()
- [native/cocos/scene/Pass.h]()
- [native/cocos/scene/Pass.cpp:168]()
- [native/cocos/scene/Pass.cpp:175]()

## Binding Generation System

The JavaScript Bindings are generated using a specialized tool chain that parses C++ headers and creates the necessary glue code. This process is automated through the `genbindings.py` script located in the native tools directory.

```mermaid
flowchart TD
    A["C++ Header Files"] --> B["genbindings.py"]
    C["Configuration Files (.ini)"] --> B
    D["binding-generator Tool"] --> B
    E["LLVM/Clang"] --> B
    
    B --> F["Generated JavaScript Binding Files"]
    F --> G["JSB Auto Files (.cpp/.h)"]
    
    subgraph "Development Environment"
        H["Android NDK"]
        I["LLVM Toolchain"]
        J["GCC Toolchain"]
    end
    
    H --> E
    I --> E
    J --> B
```

Sources: [native/tools/bindings-generator/generator.py:16-209]()

### Binding Generation Process

The binding generation process follows these steps:

1. The `genbindings.py` script is invoked with section names or configuration file paths
2. The script checks for required environment variables (NDK_ROOT/ANDROID_NDK_HOME)
3. It locates the LLVM and GCC toolchains within the NDK
4. The script generates a user configuration file (`userconf.ini`)
5. It invokes the binding generator tool for each specified section
6. The generator produces JavaScript binding files in the output directory

This process translates C++ APIs into JavaScript-accessible interfaces, handling type conversions, memory management, and callback mechanisms automatically.

Sources: [native/tools/bindings-generator/generator.py:67-196]()

## Configuration System

The binding generation is controlled by configuration files that specify which C++ classes and methods should be exposed to JavaScript, and how they should be represented.

### Configuration File Structure

Each binding section has its own `.ini` configuration file located in the `tools/tojs` directory. These files define:

- Which C++ headers to parse
- Which classes and methods to include/exclude
- Type conversion rules
- Naming conventions for the JavaScript API
- Additional code to inject

The configuration files are processed by the binding generator to produce the corresponding JavaScript bindings.

```mermaid
classDiagram
    class "Configuration File" {
        +Header files
        +Classes to bind
        +Methods to bind
        +Properties to bind
        +Exclusion rules
        +Renaming rules
        +Conversion rules
    }
    
    class "Binding Generator" {
        +Parse headers
        +Apply configuration
        +Generate bindings
        +Output files
    }
    
    class "Generated Bindings" {
        +Registration functions
        +Type conversion code
        +Method wrappers
        +Property accessors
    }
    
    "Configuration File" --> "Binding Generator"
    "Binding Generator" --> "Generated Bindings"
```

Sources: [native/tools/bindings-generator/generator.py:156-175]()

## Environment Setup

The binding generation system requires several components to be properly set up:

| Component | Purpose | Environment Variable |
|-----------|---------|---------------------|
| Android NDK | Provides toolchains for parsing C++ code | ANDROID_NDK_HOME or NDK_ROOT |
| LLVM/Clang | Used to parse C++ headers | (Located within NDK) |
| GCC Toolchain | Provides C++ standard library | (Located within NDK) |
| Python | Runs the generation scripts | PYTHON_BIN (optional) |

The `genbindings.py` script automatically locates the necessary toolchains within the NDK directory, but requires the NDK location to be specified through environment variables.

Sources: [native/tools/bindings-generator/generator.py:21-46](), [native/tools/bindings-generator/generator.py:77-126]()

## Generated Code Structure

The binding generation process produces several files in the output directory (`cocos/bindings/auto` by default):

```mermaid
graph TD
    A["jsb_section_auto.cpp"] --> B["Registration Code"]
    A --> C["Method Wrappers"]
    A --> D["Property Accessors"]
    
    E["jsb_section_auto.h"] --> F["Function Declarations"]
    E --> G["Registration Function Declaration"]
    
    subgraph "Generated Files"
        A
        E
    end
    
    subgraph "Content"
        B
        C
        D
        F
        G
    end
```

The generated files provide:

1. Registration functions that add JavaScript constructors, methods, and properties to the JavaScript runtime
2. Wrapper functions that handle type conversion between JavaScript and C++
3. Type conversion utilities specific to the bound classes
4. Memory management code for handling object ownership

Sources: [native/tools/bindings-generator/generator.py:163-175]()

## Usage Example

Using the generated bindings typically involves:

1. Including the generated header files in your C++ code
2. Calling the registration functions during engine initialization
3. Accessing the bound C++ functionality from JavaScript

From the JavaScript side, the bound classes and functions appear as normal JavaScript objects and methods, with automatic type conversion handling the details.

## Command-line Interface

The `genbindings.py` script provides a command-line interface for generating bindings:

```
python genbindings.py [SECTION]... | --config [config paths]
```

Options:
- `[SECTION]...`: Names of built-in sections to generate bindings for
- `--config [config paths]`: Paths to custom configuration files
- `--help`: Display help information

If no arguments are provided, the script will generate bindings for all built-in sections defined in the `defaultSections` list.

Sources: [native/tools/bindings-generator/generator.py:67-75](), [native/tools/bindings-generator/generator.py:176-189]()

## Integration with Build System

The JavaScript Bindings generation is typically integrated with the Cocos Engine build system. The generated binding files are included in the engine compilation process, making the native functionality available to JavaScript code at runtime.

```mermaid
flowchart TD
    A["Binding Configuration (.ini)"] --> B["genbindings.py"]
    B --> C["Generated Binding Files"]
    C --> D["Engine Compilation"]
    D --> E["Compiled Engine with JSB"]
    
    F["JavaScript Game Code"] --> G["Runtime Engine"]
    E --> G
    
    subgraph "Build Time"
        A
        B
        C
        D
        E
    end
    
    subgraph "Runtime"
        F
        G
    end
```

Sources: [native/tools/bindings-generator/generator.py:1-209]()

## Best Practices and Considerations

When working with JavaScript Bindings, consider the following:

1. **Performance Impact**: While JSB provides access to native code, crossing the JavaScript-C++ boundary still incurs overhead. For performance-critical code paths, minimize the number of transitions.

2. **Memory Management**: Be aware of ownership rules between JavaScript and C++ to avoid memory leaks or use-after-free errors.

3. **API Design**: Design your C++ APIs with bindings in mind, avoiding features that are difficult to represent in JavaScript (like multiple inheritance).

4. **Customization**: For complex use cases, consider customizing the binding configuration files or even writing manual bindings.

## Conclusion

The JavaScript Bindings system is a core component of the Cocos Engine architecture, enabling developers to work with a high-level JavaScript API while still leveraging the performance of native C++ code. By automatically generating the interface between these two worlds, the system helps maintain consistency and reduces the manual effort required to expose new functionality.

---

# Page: Native Graphics Implementations

# Native Graphics Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- native/cocos/base/Agent.h
- native/cocos/base/threading/MessageQueue.cpp
- native/cocos/base/threading/MessageQueue.h
- native/cocos/renderer/gfx-agent/BufferAgent.cpp
- native/cocos/renderer/gfx-agent/BufferAgent.h
- native/cocos/renderer/gfx-agent/CommandBufferAgent.cpp
- native/cocos/renderer/gfx-agent/CommandBufferAgent.h
- native/cocos/renderer/gfx-agent/QueueAgent.cpp
- native/cocos/renderer/gfx-agent/SwapchainAgent.cpp
- native/cocos/renderer/gfx-base/GFXCommandBuffer.h
- native/cocos/renderer/gfx-base/GFXDef-common.h
- native/cocos/renderer/gfx-empty/EmptyCommandBuffer.cpp
- native/cocos/renderer/gfx-empty/EmptyCommandBuffer.h
- native/cocos/renderer/gfx-gles2/GLES2CommandBuffer.cpp
- native/cocos/renderer/gfx-gles2/GLES2CommandBuffer.h
- native/cocos/renderer/gfx-gles2/GLES2Commands.cpp
- native/cocos/renderer/gfx-gles2/GLES2Commands.h
- native/cocos/renderer/gfx-gles2/GLES2Device.cpp
- native/cocos/renderer/gfx-gles2/GLES2Device.h
- native/cocos/renderer/gfx-gles2/GLES2GPUObjects.h
- native/cocos/renderer/gfx-gles2/GLES2PrimaryCommandBuffer.cpp
- native/cocos/renderer/gfx-gles2/GLES2PrimaryCommandBuffer.h
- native/cocos/renderer/gfx-gles3/GLES3CommandBuffer.cpp
- native/cocos/renderer/gfx-gles3/GLES3CommandBuffer.h
- native/cocos/renderer/gfx-gles3/GLES3Commands.cpp
- native/cocos/renderer/gfx-gles3/GLES3Commands.h
- native/cocos/renderer/gfx-gles3/GLES3Device.cpp
- native/cocos/renderer/gfx-gles3/GLES3Device.h
- native/cocos/renderer/gfx-gles3/GLES3GPUObjects.h
- native/cocos/renderer/gfx-gles3/GLES3PrimaryCommandBuffer.cpp
- native/cocos/renderer/gfx-gles3/GLES3PrimaryCommandBuffer.h
- native/cocos/renderer/gfx-metal/MTLBuffer.h
- native/cocos/renderer/gfx-metal/MTLBuffer.mm
- native/cocos/renderer/gfx-metal/MTLCommandBuffer.h
- native/cocos/renderer/gfx-metal/MTLCommandBuffer.mm
- native/cocos/renderer/gfx-metal/MTLConfig.h
- native/cocos/renderer/gfx-metal/MTLDevice.h
- native/cocos/renderer/gfx-metal/MTLDevice.mm
- native/cocos/renderer/gfx-metal/MTLGPUObjects.h
- native/cocos/renderer/gfx-metal/MTLPipelineState.h
- native/cocos/renderer/gfx-metal/MTLPipelineState.mm
- native/cocos/renderer/gfx-metal/MTLQueue.mm
- native/cocos/renderer/gfx-metal/MTLRenderCommandEncoder.h
- native/cocos/renderer/gfx-metal/MTLSampler.h
- native/cocos/renderer/gfx-metal/MTLSampler.mm
- native/cocos/renderer/gfx-metal/MTLShader.h
- native/cocos/renderer/gfx-metal/MTLShader.mm
- native/cocos/renderer/gfx-metal/MTLTexture.h
- native/cocos/renderer/gfx-metal/MTLTexture.mm
- native/cocos/renderer/gfx-metal/MTLUtils.h
- native/cocos/renderer/gfx-metal/MTLUtils.mm
- native/cocos/renderer/gfx-validator/BufferValidator.cpp
- native/cocos/renderer/gfx-validator/BufferValidator.h
- native/cocos/renderer/gfx-validator/CommandBufferValidator.cpp
- native/cocos/renderer/gfx-validator/CommandBufferValidator.h
- native/cocos/renderer/gfx-validator/DescriptorSetLayoutValidator.cpp
- native/cocos/renderer/gfx-validator/DescriptorSetValidator.cpp
- native/cocos/renderer/gfx-validator/FramebufferValidator.cpp
- native/cocos/renderer/gfx-validator/InputAssemblerValidator.cpp
- native/cocos/renderer/gfx-validator/PipelineLayoutValidator.cpp
- native/cocos/renderer/gfx-validator/PipelineStateValidator.cpp
- native/cocos/renderer/gfx-validator/QueueValidator.cpp
- native/cocos/renderer/gfx-validator/RenderPassValidator.cpp
- native/cocos/renderer/gfx-validator/ShaderValidator.cpp
- native/cocos/renderer/gfx-validator/SwapchainValidator.cpp
- native/cocos/renderer/gfx-validator/TextureValidator.cpp
- native/cocos/renderer/gfx-vulkan/VKCommandBuffer.cpp
- native/cocos/renderer/gfx-vulkan/VKCommandBuffer.h
- native/cocos/renderer/gfx-vulkan/VKCommands.cpp
- native/cocos/renderer/gfx-vulkan/VKDevice.cpp
- native/cocos/renderer/gfx-vulkan/VKDevice.h
- native/cocos/renderer/gfx-vulkan/VKGPUObjects.h
- native/cocos/renderer/gfx-vulkan/VKQueue.cpp
- native/cocos/renderer/gfx-vulkan/VKUtils.h
- native/cocos/renderer/pipeline/deferred/ReflectionComp.cpp
- native/cocos/renderer/pipeline/deferred/ReflectionComp.h

</details>



## Purpose and Scope

This page documents the C++ implementations of the four native GFX backends: **OpenGL ES 2** (GLES2), **OpenGL ES 3** (GLES3), **Vulkan**, and **Metal**. Each backend provides concrete implementations of the abstract GFX classes—`Device`, `CommandBuffer`, `Buffer`, `Texture`, `PipelineState`, and related types.

For the abstract GFX API surface and shared type definitions, see [Graphics Abstraction Layer (GFX)](#3.1). For how rendering pipelines drive these backends, see [Forward and Deferred Pipelines](#3.2) and [Custom Render Pipelines](#3.3). For the JSB layer that exposes GFX objects to TypeScript, see [JavaScript Bindings](#6.2).

---

## Backend Directory Layout

| Backend | Directory | API Enum |
|---|---|---|
| OpenGL ES 2 | `native/cocos/renderer/gfx-gles2/` | `API::GLES2` |
| OpenGL ES 3 | `native/cocos/renderer/gfx-gles3/` | `API::GLES3` |
| Vulkan | `native/cocos/renderer/gfx-vulkan/` | `API::VULKAN` |
| Metal | `native/cocos/renderer/gfx-metal/` | `API::METAL` |

---

## Device Class Hierarchy

Each backend provides a concrete `Device` subclass that creates backend-specific resource objects and drives the frame loop.

**Backend device class hierarchy**

```mermaid
classDiagram
    class Device {
        <<abstract>>
        +doInit(DeviceInfo)
        +acquire(swapchains, count)
        +present()
        +createBuffer()
        +createTexture()
        +createCommandBuffer(info, hasAgent)
        +createShader()
        +copyBuffersToTexture()
    }
    class GLES2Device {
        +_gpuStateCache : GLES2GPUStateCache
        +doInit()
    }
    class GLES3Device {
        +_gpuStateCache : GLES3GPUStateCache
        +doInit()
    }
    class CCVKDevice {
        +_gpuContext : CCVKGPUContext
        +_gpuDevice : CCVKGPUDevice
        +doInit()
    }
    class CCMTLDevice {
        +_gpuStagingBufferPools : CCMTLGPUStagingBufferPool
        +_currentFrameIndex : uint32
        -_instance : CCMTLDevice
        +doInit()
        +present()
        +onPresentCompleted(index)
    }
    Device <|-- GLES2Device
    Device <|-- GLES3Device
    Device <|-- CCVKDevice
    Device <|-- CCMTLDevice
```

Sources: [native/cocos/renderer/gfx-gles2/GLES2Device.h](), [native/cocos/renderer/gfx-gles3/GLES3Device.h](), [native/cocos/renderer/gfx-vulkan/VKDevice.h](), [native/cocos/renderer/gfx-metal/MTLDevice.h]()

---

## GPU Object Pattern

All backends follow a two-layer pattern: a frontend GFX object (ref-counted, JSB-exposed) owns or references a GPU object struct that holds the raw native API handle. Frontend objects are created through the `Device::create*()` factory methods; GPU structs are internal and are destroyed through backend-specific deferred deletion.

**Frontend GFX objects to native GPU handles**

```mermaid
flowchart LR
    subgraph "GFX Base Layer"
        A["Buffer"]
        B["Texture"]
        C["CommandBuffer"]
    end
    subgraph "GLES3"
        D["GLES3Buffer"]
        E["GLES3GPUBuffer\nglBuffer, glTarget"]
        F["GLES3Texture"]
        G["GLES3GPUTexture\nglTexture, glInternalFmt"]
    end
    subgraph "Vulkan"
        H["CCVKBuffer"]
        I["CCVKGPUBuffer\nVkBuffer, VmaAllocation"]
        J["CCVKTexture"]
        K["CCVKGPUTexture\nVkImage, VmaAllocation"]
    end
    subgraph "Metal"
        L["CCMTLBuffer"]
        M["CCMTLGPUBuffer\nmtlBuffer, instanceSize"]
        N["CCMTLTexture"]
        O["CCMTLGPUTexture\nmtlTexture"]
    end
    A --> D --> E
    B --> F --> G
    A --> H --> I
    B --> J --> K
    A --> L --> M
    B --> N --> O
```

Sources: [native/cocos/renderer/gfx-gles3/GLES3GPUObjects.h](), [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h](), [native/cocos/renderer/gfx-metal/MTLGPUObjects.h]()

---

## OpenGL ES 2 Backend

### Device Initialization

`GLES2Device::doInit()` in [native/cocos/renderer/gfx-gles2/GLES2Device.cpp]():
1. EGL context creation via the platform surface
2. GL extension and limit queries
3. Construction of `GLES2GPUStateCache` to track currently bound GL state
4. Creation of the default queue, query pool, and primary command buffer

Sources: [native/cocos/renderer/gfx-gles2/GLES2Device.cpp]()

### GPU Objects

Defined in [native/cocos/renderer/gfx-gles2/GLES2GPUObjects.h]():

| Struct | Key Fields |
|---|---|
| `GLES2GPUBuffer` | `glTarget`, `glBuffer`, `buffer` (CPU-side copy), `stride`, `count` |
| `GLES2GPUTexture` | `glTarget`, `glTexture`, `glInternalFmt`, `glFormat`, `glType` |
| `GLES2GPUSampler` | `glMinFilter`, `glMagFilter`, `glWrapS`, `glWrapT` |
| `GLES2GPUShader` | `glProgram`, `glInputs[]`, `glBlocks[]`, `glSamplerTextures[]` |
| `GLES2GPURenderPass` | `colorAttachments[]`, `depthStencilAttachment` |
| `GLES2GPUFramebuffer` | `glFramebuffer`, `isOffscreen` |
| `GLES2GPUPipelineState` | `glPrimitive`, `glShader`, `rs`, `bs`, `dss` |
| `GLES2GPUStateCache` | Bound VAO, FBO, program, texture units, blend/depth/stencil state |

Sources: [native/cocos/renderer/gfx-gles2/GLES2GPUObjects.h]()

### Command Functions

[native/cocos/renderer/gfx-gles2/GLES2Commands.cpp]() implements all GPU operations as free functions named `cmdFuncGLES2*`:

| Function | GL Operation |
|---|---|
| `cmdFuncGLES2CreateBuffer` | `glGenBuffers`, `glBufferData` |
| `cmdFuncGLES2UpdateBuffer` | `glBufferSubData` or `glMapBufferRange` |
| `cmdFuncGLES2CreateTexture` | `glGenTextures`, `glTexImage2D`, `glCompressedTexImage2D` |
| `cmdFuncGLES2CreateShader` | `glCreateShader`, `glCompileShader`, `glLinkProgram`, attribute/uniform reflection |
| `cmdFuncGLES2CreateFramebuffer` | `glGenFramebuffers`, `glFramebufferTexture2D` |
| `cmdFuncGLES2Draw` | `glDrawElements` / `glDrawArrays` after binding state |
| `cmdFuncGLES2CopyBuffersToTexture` | `glTexSubImage2D` / `glCompressedTexSubImage2D` |

Format translation helpers at the top of the file—`mapGLFormat`, `mapGLInternalFormat`, `mapGLType`—convert engine `Format` and `Type` enums to GL constants. These are called during resource creation.

Sources: [native/cocos/renderer/gfx-gles2/GLES2Commands.cpp]()

### State Cache

`GLES2GPUStateCache` avoids redundant `glBind*` calls by tracking the currently bound program, framebuffer, texture unit bindings, and pipeline state. Each `cmdFunc` checks the cache before issuing a state-change call.

Sources: [native/cocos/renderer/gfx-gles2/GLES2GPUObjects.h]()

---

## OpenGL ES 3 Backend

The GLES3 backend mirrors GLES2 but adds VAO support, UBOs, instanced and indirect drawing, 3D textures, integer formats, and a wider set of compressed texture formats.

### Device Initialization

`GLES3Device::doInit()` in [native/cocos/renderer/gfx-gles3/GLES3Device.cpp]():
1. EGL initialization with a GL 3.x context
2. Extension probing (`EXT_color_buffer_float`, `EXT_multisampled_render_to_texture`, `KHR_debug`, etc.)
3. `GL_MAX_*` queries to populate capability limits
4. `GLES3GPUStateCache` construction
5. `GLES3GPUFramebufferCacheMap` construction for FBO reuse

Sources: [native/cocos/renderer/gfx-gles3/GLES3Device.cpp]()

### GPU Objects

Defined in [native/cocos/renderer/gfx-gles3/GLES3GPUObjects.h]():

| Struct | Notable Additions Over GLES2 |
|---|---|
| `GLES3GPUBuffer` | VAO map keyed by input-assembler hash, UBO binding support |
| `GLES3GPUTexture` | 3D textures, 2D array textures, integer formats |
| `GLES3GPUShader` | `glBlocks[]` (UBO binding points), `glImages[]` (image units), `glSubpassInputs[]` |
| `GLES3GPUStateCache` | Tracks bound VAO, UBO range bindings, image units, draw framebuffer |
| `GLES3GPUFramebufferCacheMap` | Hash-maps FBO configurations to GL handles for reuse across passes |

Sources: [native/cocos/renderer/gfx-gles3/GLES3GPUObjects.h]()

### Command Functions

[native/cocos/renderer/gfx-gles3/GLES3Commands.cpp]() follows the same `cmdFuncGLES3*` convention:

| Function | Purpose |
|---|---|
| `cmdFuncGLES3CreateBuffer` | `glBufferData` with `GL_STREAM_DRAW`/`GL_STATIC_DRAW`/`GL_DYNAMIC_DRAW` based on `MemoryUsage` |
| `cmdFuncGLES3UpdateBuffer` | `glBufferSubData` or `glMapBufferRange` |
| `cmdFuncGLES3Draw` | VAO bind, `glDrawElementsInstanced`, `glDrawArraysInstanced`, multi-draw-indirect path |
| `cmdFuncGLES3CopyBuffersToTexture` | `glTexSubImage3D` for array/3D/cube textures |
| `cmdFuncGLES3CreateShader` | Compiles GLSL ES 3.0, performs uniform block and sampler reflection |

Sources: [native/cocos/renderer/gfx-gles3/GLES3Commands.cpp]()

---

## Vulkan Backend

### Context and Physical Device

`CCVKGPUContext` ([native/cocos/renderer/gfx-vulkan/VKGPUObjects.h:40-76]()) owns:

- `VkInstance` with optional `VkDebugUtilsMessengerEXT` or `VkDebugReportCallbackEXT`
- `VkPhysicalDevice` and all feature/property chain structs:
  - `VkPhysicalDeviceFeatures2`
  - `VkPhysicalDeviceVulkan11Features`
  - `VkPhysicalDeviceVulkan12Features`
  - `VkPhysicalDeviceFragmentShadingRateFeaturesKHR`
  - `VkPhysicalDeviceDepthStencilResolveProperties`

Sources: [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h:40-76]()

### Logical Device

`CCVKGPUDevice` ([native/cocos/renderer/gfx-vulkan/VKGPUObjects.h:441-482]()) holds all per-device objects:

| Field | Type | Role |
|---|---|---|
| `vkDevice` | `VkDevice` | Logical device handle |
| `memoryAllocator` | `VmaAllocator` | GPU memory via Vulkan Memory Allocator |
| `_commandBufferPools` | `tbb::concurrent_unordered_map` | Per-thread `CCVKGPUCommandBufferPool` |
| `_descriptorSetPools` | `unordered_map<uint32_t, CCVKGPUDescriptorSetPool>` | Per-layout descriptor pools |
| `defaultSampler` / `defaultTexture` / `defaultBuffer` | GPU structs | Fallback resources for unbound slots |
| `backBufferCount` | `uint32_t` | Triple-buffering count (3) |
| `useDescriptorUpdateTemplate` | `bool` | Enables `VkDescriptorUpdateTemplate` fast path |
| `useMultiDrawIndirect` | `bool` | Enables `vkCmdDrawIndirect` multi-draw |

`CCVKDevice::doInit()` in [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:100-400]() creates the `VkDevice`, calls `vkLoadDevice`, and initializes VMA by including `VMA_IMPLEMENTATION` in that translation unit.

Sources: [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h:441-482](), [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:100-400]()

### GPU Object Structs

[native/cocos/renderer/gfx-vulkan/VKGPUObjects.h]() defines all GPU-side structs:

| Struct | Key Fields |
|---|---|
| `CCVKGPUBuffer` | `VkBuffer vkBuffer`, `VmaAllocation vmaAllocation`, `instanceSize` (per-back-buffer slice), `currentAccessTypes[]` |
| `CCVKGPUTexture` | `VkImage vkImage`, `VmaAllocation vmaAllocation`, `currentAccessTypes[]`, `renderAccessTypes[]` |
| `CCVKGPUTextureView` | `VkImageView vkImageView`, `swapchainVkImageViews[]` |
| `CCVKGPUSampler` | `VkSampler vkSampler` |
| `CCVKGPURenderPass` | `VkRenderPass vkRenderPass`, `clearValues[]`, `sampleCounts[]` per subpass |
| `CCVKGPUFramebuffer` | `VkFramebuffer vkFramebuffer`, `vkFrameBuffers[]` (one per swapchain image) |
| `CCVKGPUSwapchain` | `VkSwapchainKHR`, `swapchainImages[]`, `curImageIndex` |
| `CCVKGPUCommandBuffer` | `VkCommandBuffer vkCommandBuffer`, `recordedBuffers` (for hazard tracking) |
| `CCVKGPUShader` | `CCVKGPUShaderStage[]` each with `VkShaderModule vkShader` |
| `CCVKGPUPipelineState` | `VkPipeline vkPipeline`, refs to shader/layout/render-pass |
| `CCVKGPUDescriptorSet` | `instances[]` (one `VkDescriptorSet` per swapchain image) |

Sources: [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h]()

### Memory Management with VMA

All texture and buffer allocations go through `VmaAllocator`. Key patterns:

- **GPU-only resources**: `vmaCreateImage` / `vmaCreateBuffer` with `VMA_MEMORY_USAGE_GPU_ONLY`
- **Lazily-allocated attachments** (`TextureFlagBit::LAZILY_ALLOCATED`): first attempts `VMA_MEMORY_USAGE_GPU_LAZILY_ALLOCATED`; falls back to `VMA_MEMORY_USAGE_GPU_ONLY` if unsupported
- **Uniform/storage buffers** accessible from CPU: `instanceSize * backBufferCount` bytes total; each frame reads/writes its own slice via `getStartOffset(curBackBufferIndex)`

This per-back-buffer-slice scheme avoids explicit CPU–GPU synchronization on uniform data uploads.

Sources: [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:61-62](), [native/cocos/renderer/gfx-vulkan/VKCommands.cpp:147-150]()

### Barrier Management

`VKDevice.cpp` includes both `VMA_IMPLEMENTATION` and `THSVS_SIMPLER_VULKAN_SYNCHRONIZATION_IMPLEMENTATION`. Barrier structs in `VKGPUObjects.h` wrap the `thsvs` types:

| Struct | Wraps | Purpose |
|---|---|---|
| `CCVKGPUGeneralBarrier` | `ThsvsGlobalBarrier` + `VkMemoryBarrier` | Memory/execution barriers |
| `CCVKGPUBufferBarrier` | `ThsvsBufferBarrier` + `VkBufferMemoryBarrier` | Buffer layout transitions |
| `CCVKGPUTextureBarrier` | `ThsvsImageBarrier` + `VkImageMemoryBarrier` | Image layout transitions |

Each `CCVKGPUTexture` maintains `currentAccessTypes[]` and `renderAccessTypes[]` so the barrier manager can compute required layout transitions per-use.

Sources: [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:63-67](), [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h:85-93]()

### Command Buffer Pools

`CCVKGPUDevice::getCommandBufferPool()` ([native/cocos/renderer/gfx-vulkan/VKCommands.cpp:51-57]()) returns a per-thread `CCVKGPUCommandBufferPool`, keyed by `std::hash<std::thread::id>` in a `tbb::concurrent_unordered_map`. This makes multi-threaded command recording safe without additional locking.

Sources: [native/cocos/renderer/gfx-vulkan/VKCommands.cpp:51-57]()

### Command Functions

[native/cocos/renderer/gfx-vulkan/VKCommands.cpp]() provides `cmdFuncCCVK*` free functions:

| Function | Vulkan Operation |
|---|---|
| `cmdFuncCCVKGetDeviceQueue` | Finds queue family, calls `vkGetDeviceQueue` |
| `cmdFuncCCVKCreateQueryPool` | `vkCreateQueryPool` |
| `cmdFuncCCVKCreateTexture` | `vmaCreateImage`, aspect mask setup |
| `cmdFuncCCVKCreateTextureView` | `vkCreateImageView` |
| `cmdFuncCCVKCreateBuffer` | `vmaCreateBuffer` |
| `cmdFuncCCVKCreateRenderPass` | `vkCreateRenderPass2` or KHR extension fallback |
| `cmdFuncCCVKCreateGraphicsPipeline` | `vkCreateGraphicsPipelines` with SPIRV via `SPIRVUtils` |
| `cmdFuncCCVKUpdateDescriptorSets` | Batched `vkUpdateDescriptorSets` or descriptor update templates |

Sources: [native/cocos/renderer/gfx-vulkan/VKCommands.cpp]()

### Vulkan Frame Flow

**Vulkan initialization and per-frame execution**

```mermaid
flowchart TD
    subgraph "doInit"
        A["CCVKGPUContext::initialize()"]
        B["vkCreateDevice()"]
        C["vmaCreateAllocator()"]
        D["cmdFuncCCVKCreateBuffer (defaults)"]
        A --> B --> C --> D
    end
    subgraph "Per-Frame"
        E["CCVKDevice::acquire()"]
        F["CCVKCommandBuffer::begin()"]
        G["CCVKGPUCommandBufferPool::request()"]
        H["vkBeginCommandBuffer()"]
        I["CCVKCommandBuffer::beginRenderPass()"]
        J["CCVKCommandBuffer::draw()"]
        K["CCVKCommandBuffer::end()"]
        L["vkEndCommandBuffer()"]
        M["CCVKQueue::submit()"]
        N["vkQueueSubmit()"]
        E --> F --> G --> H --> I --> J --> K --> L --> M --> N
    end
    subgraph "Resource Creation"
        O["cmdFuncCCVKCreateBuffer()"]
        P["vmaCreateBuffer()"]
        Q["cmdFuncCCVKCreateTexture()"]
        R["vmaCreateImage()"]
        O --> P
        Q --> R
    end
```

Sources: [native/cocos/renderer/gfx-vulkan/VKDevice.cpp:100-400](), [native/cocos/renderer/gfx-vulkan/VKCommandBuffer.cpp:85-138](), [native/cocos/renderer/gfx-vulkan/VKCommands.cpp:86-200](), [native/cocos/renderer/gfx-vulkan/VKGPUObjects.h:441-482]()

---

## Metal Backend

### Device (`CCMTLDevice`)

`CCMTLDevice` ([native/cocos/renderer/gfx-metal/MTLDevice.h](), [native/cocos/renderer/gfx-metal/MTLDevice.mm]()) is a singleton accessed via `CCMTLDevice::getInstance()`.

`doInit()` ([native/cocos/renderer/gfx-metal/MTLDevice.mm:74-172]()):
1. `MTLCreateSystemDefaultDevice()` → `id<MTLDevice> _mtlDevice`
2. GPU family detection: `mu::highestSupportedFeatureSet(mtlDevice)` then `mu::getGPUFamily(featureSet)`
3. Capability population from family constants (max vertex attributes, texture size, sampler units, UBO alignment, max compute threads)
4. One `CCMTLGPUStagingBufferPool` per frame in flight (`MAX_FRAMES_IN_FLIGHT = 3`)
5. Format feature matrix built by `initFormatFeatures(gpuFamily)`, querying which compressed formats (PVRTC, ETC2, ASTC, BC) the GPU family supports

Triple-buffering is managed through `_currentFrameIndex` (0–2). After each present, `onPresentCompleted(index)` ([native/cocos/renderer/gfx-metal/MTLDevice.mm:254-264]()) resets the staging pool for that frame index, clears the garbage collection pool, and signals the in-flight fence.

Sources: [native/cocos/renderer/gfx-metal/MTLDevice.h](), [native/cocos/renderer/gfx-metal/MTLDevice.mm:74-172](), [native/cocos/renderer/gfx-metal/MTLDevice.mm:254-264]()

### Metal GPU Object Structs

Defined in [native/cocos/renderer/gfx-metal/MTLGPUObjects.h]():

| Struct | Key Fields |
|---|---|
| `CCMTLGPUBuffer` | `id<MTLBuffer> mtlBuffer`, `mappedData`, `instanceSize` (aligned per-frame size), `lastUpdateCycle` |
| `CCMTLGPUStagingBufferPool` | Pool of shared/managed `id<MTLBuffer>` pages; `alloc()`, `reset()`, `shrinkSize()` |
| `CCMTLGPUQueueObject` | `id<MTLCommandQueue> mtlCommandQueue`, frame draw/instance/triangle counters |
| `CCMTLGPUCommandBufferObject` | `id<MTLCommandBuffer> mtlCommandBuffer`, `isSecondary`, current render-pass / FBO / IA / pipeline-state refs |
| `CCMTLGPUPipelineState` | `id<MTLRenderPipelineState>`, `id<MTLDepthStencilState>`, `id<MTLComputePipelineState>`, cull/winding/fill modes |
| `CCMTLGPUGarbageCollectionPool` | Singleton; queues `std::function<void()>` destroy lambdas to fire at a safe frame boundary |

Sources: [native/cocos/renderer/gfx-metal/MTLGPUObjects.h]()

### Command Buffer (`CCMTLCommandBuffer`)

`CCMTLCommandBuffer` ([native/cocos/renderer/gfx-metal/MTLCommandBuffer.h](), [native/cocos/renderer/gfx-metal/MTLCommandBuffer.mm]()) holds:

- `_renderEncoder` (`CCMTLRenderCommandEncoder`) — wraps `id<MTLRenderCommandEncoder>`
- `_computeEncoder` (`CCMTLComputeCommandEncoder`) — wraps `id<MTLComputeCommandEncoder>`
- `_parallelEncoder` (`id<MTLParallelRenderCommandEncoder>`) — used when secondary command buffers are submitted

| Method | Behavior |
|---|---|
| `begin()` | Resets descriptor sets and draw counters; sets `_commandBufferBegan` |
| `getMTLCommandBuffer()` | Lazily creates `id<MTLCommandBuffer>` from the queue if not yet allocated |
| `beginRenderPass()` | Populates `MTLRenderPassDescriptor`; creates render encoder (parallel or single) |
| `nextSubpass()` | On devices without framebuffer fetch, ends the current encoder and starts a new one with `MTLLoadActionLoad` |
| `bindPipelineState()` | Sets cull mode, winding, fill mode, depth-stencil state, render/compute pipeline on the active encoder |
| `bindDescriptorSets()` | Iterates dirty descriptor sets and calls `setVertexBuffer` / `setFragmentBuffer` / `setFragmentTexture` |
| `draw()` | Calls `drawIndexedPrimitives:` or `drawPrimitives:` (indirect path when `_indirectDrawSuppotred`) |
| `updateBuffer()` | Allocates from staging pool, `memcpy`, issues blit encoder `copyFromBuffer:toBuffer:` |
| `end()` | Ends any active secondary encoder; clears `_commandBufferBegan` |
| `afterCommit()` | Releases `id<MTLCommandBuffer>` and calls `_inFlightSem->wait()` |

The `_inFlightSem` (`CCMTLSemaphore`) is initialized with `MAX_FRAMES_IN_FLIGHT` permits to prevent the CPU from outrunning the GPU by more than 2 frames.

Sources: [native/cocos/renderer/gfx-metal/MTLCommandBuffer.h](), [native/cocos/renderer/gfx-metal/MTLCommandBuffer.mm]()

### Buffer Management (`CCMTLBuffer`)

[native/cocos/renderer/gfx-metal/MTLBuffer.mm]() allocates buffers via `[mtlDevice newBufferWithLength:options:]`. Storage mode is determined by `mu::toMTLResourceOption(usage)`:

- **`MTLStorageModeShared`** (iOS) / **`MTLStorageModeManaged`** (macOS): for host-accessible buffers. Triple-buffered: total allocation is `MAX_FRAMES_IN_FLIGHT × alignedSize` bytes. `currentOffset()` returns `frameIndex × instanceSize`.
- **`MTLStorageModePrivate`**: GPU-only. `updateMTLBuffer()` delegates to `CCMTLCommandBuffer::updateBuffer()` which copies through the staging pool via a blit encoder.
- **Indirect draw buffers**: When hardware indirect draw is available, `DrawInfo` structs are converted to `MTLDrawPrimitivesIndirectArguments` / `MTLDrawIndexedPrimitivesIndirectArguments`. Otherwise a CPU-side `_drawInfos` vector drives individual draw calls in a loop.

Sources: [native/cocos/renderer/gfx-metal/MTLBuffer.mm](), [native/cocos/renderer/gfx-metal/MTLUtils.mm]()

### Shader Compilation (`CCMTLShader`)

[native/cocos/renderer/gfx-metal/MTLShader.mm]() performs a two-stage offline compilation:

1. **GLSL → SPIRV**: via `glslang` (`glslang::TShader`, `glslang::TProgram`, `glslang::GlslangToSpv`)
2. **SPIRV → MSL**: via `spirv_cross::CompilerMSL`

Format and state utilities in `native/cocos/renderer/gfx-metal/MTLUtils.mm` (all in the `mu::` namespace) handle all Metal-specific enum translations:

| Utility | Converts |
|---|---|
| `mu::toMTLPixelFormat(Format)` | GFX `Format` → `MTLPixelFormat` |
| `mu::toMTLVertexFormat(Format, isNormalized)` | GFX `Format` → `MTLVertexFormat` |
| `mu::toMTLResourceOption(MemoryUsage)` | GFX `MemoryUsage` → `MTLResourceOptions` |
| `mu::toMTLLoadAction(LoadOp)` | GFX `LoadOp` → `MTLLoadAction` |
| `mu::toMTLStoreAction(StoreOp)` | GFX `StoreOp` → `MTLStoreAction` |
| `mu::toMTLClearColor(Color)` | GFX `Color` → `MTLClearColor` |

Sources: [native/cocos/renderer/gfx-metal/MTLShader.mm](), [native/cocos/renderer/gfx-metal/MTLUtils.mm]()

### Metal Initialization and Per-Frame Flow

**CCMTLDevice init, acquire, present, and command recording**

```mermaid
flowchart TD
    subgraph "CCMTLDevice::doInit()"
        A["MTLCreateSystemDefaultDevice()"]
        B["mu::highestSupportedFeatureSet()"]
        C["CCMTLGPUStagingBufferPool x3"]
        D["initFormatFeatures(gpuFamily)"]
        A --> B --> C --> D
    end
    subgraph "Per-Frame"
        E["CCMTLDevice::acquire()"]
        F["CCMTLSwapchain::acquire()"]
        G["CCMTLDevice::present()"]
        H["id-MTLCommandBuffer presentDrawable"]
        I["onPresentCompleted(index)"]
        J["CCMTLGPUStagingBufferPool::reset()"]
        K["CCMTLGPUGarbageCollectionPool::clear()"]
        L["CCMTLCommandBuffer::signalFence()"]
        E --> F
        G --> H --> I --> J
        I --> K
        I --> L
    end
    subgraph "CCMTLCommandBuffer recording"
        M["begin()"]
        N["beginRenderPass()"]
        O["CCMTLRenderCommandEncoder::initialize()"]
        P["bindPipelineState()"]
        Q["draw()"]
        R["drawIndexedPrimitives / drawPrimitives"]
        S["end()"]
        T["CCMTLQueue::submit()"]
        U["id-MTLCommandBuffer commit"]
        V["afterCommit() + inFlightSem wait"]
        M --> N --> O --> P --> Q --> R --> S --> T --> U --> V
    end
```

Sources: [native/cocos/renderer/gfx-metal/MTLDevice.mm:74-264](), [native/cocos/renderer/gfx-metal/MTLCommandBuffer.mm:127-697](), [native/cocos/renderer/gfx-metal/MTLQueue.mm:66-76]()

### Staging Buffer Pool

`CCMTLGPUStagingBufferPool` (in `MTLGPUObjects.h`) maintains a pool of `MTLStorageModeShared`/`MTLStorageModeManaged` pages. Allocations are linear (bump-pointer within the current page). On `reset()`, the bump pointer resets without releasing pages. On `shrinkSize()` (called on memory warnings or at `onPresentCompleted`), excess pages are released.

Usage in `CCMTLCommandBuffer::updateBuffer()` ([native/cocos/renderer/gfx-metal/MTLCommandBuffer.mm:699-718]()):
1. `_mtlDevice->gpuStagingBufferPool()->alloc(&stagingBuffer)` — sub-allocates from the current frame's pool
2. `memcpy(stagingBuffer.mappedData, data, size)` — CPU write
3. A blit encoder copies from the staging buffer to the destination (which may be `MTLStorageModePrivate`)

Sources: [native/cocos/renderer/gfx-metal/MTLGPUObjects.h](), [native/cocos/renderer/gfx-metal/MTLCommandBuffer.mm:699-718]()

---

## Cross-Backend Comparison

| Feature | GLES2 | GLES3 | Vulkan | Metal |
|---|---|---|---|---|
| Multi-thread recording | No | No | Yes (`CCVKGPUCommandBufferPool` per thread) | Yes (`MTLParallelRenderCommandEncoder`) |
| Explicit memory control | No | No | Yes (VMA) | Partial (staging pool) |
| Indirect draw | No | Extension | `useMultiDrawIndirect` | `_indirectDrawSupported` |
| Texture compression | PVRTC, ETC1, DXT | PVRTC, ETC2, ASTC, DXT | Device-queried | Family-queried (PVRTC/ETC2/ASTC/BC) |
| Shader language | GLSL ES 1.0 | GLSL ES 3.0 | SPIRV (via `SPIRVUtils`) | MSL (GLSL→SPIRV→MSL) |
| State deduplication | `GLES2GPUStateCache` | `GLES3GPUStateCache` | `thsvs` barrier manager | Metal runtime validation |
| Back-buffer slots | N/A | N/A | `instanceSize × backBufferCount` | `MAX_FRAMES_IN_FLIGHT` slots |
| Deferred deletion | N/A | N/A | Fence-gated destroy queue | `CCMTLGPUGarbageCollectionPool` |

Sources: [native/cocos/renderer/gfx-gles2/GLES2Device.cpp](), [native/cocos/renderer/gfx-gles3/GLES3Device.cpp](), [native/cocos/renderer/gfx-vulkan/VKDevice.cpp](), [native/cocos/renderer/gfx-metal/MTLDevice.mm]()

---

# Page: Platform Layer and Native Engine

# Platform Layer and Native Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/filter_by_cdb.js
- .github/workflows/generate-oh-sdk-cache.yml
- .github/workflows/generate-vulkan-sdk-cache.yml
- .github/workflows/jsonr.js
- .github/workflows/native-generated-pr.yml
- native/.clang-tidy
- native/cocos/application/BaseGame.cpp
- native/cocos/audio/AudioEngine.cpp
- native/cocos/audio/android/AudioEngine-inl.cpp
- native/cocos/audio/android/AudioEngine-inl.h
- native/cocos/audio/android/AudioPlayerProvider.h
- native/cocos/audio/apple/AudioCache.h
- native/cocos/audio/apple/AudioCache.mm
- native/cocos/audio/apple/AudioDecoder.h
- native/cocos/audio/apple/AudioDecoder.mm
- native/cocos/audio/apple/AudioEngine-inl.h
- native/cocos/audio/apple/AudioEngine-inl.mm
- native/cocos/audio/apple/AudioMacros.h
- native/cocos/audio/apple/AudioPlayer.h
- native/cocos/audio/apple/AudioPlayer.mm
- native/cocos/audio/include/AudioEngine.h
- native/cocos/bindings/event/EventDispatcher.cpp
- native/cocos/bindings/event/EventDispatcher.h
- native/cocos/bindings/manual/jsb_adpf.cpp
- native/cocos/bindings/manual/jsb_websocket.cpp
- native/cocos/bindings/manual/jsb_websocket.h
- native/cocos/bindings/manual/jsb_xmlhttprequest.cpp
- native/cocos/engine/Engine.cpp
- native/cocos/engine/Engine.h
- native/cocos/engine/EngineEvents.h
- native/cocos/network/HttpAsynConnection-apple.h
- native/cocos/network/HttpAsynConnection-apple.m
- native/cocos/network/HttpClient-apple.mm
- native/cocos/network/HttpClient-java.cpp
- native/cocos/network/HttpClient.cpp
- native/cocos/network/HttpClient.h
- native/cocos/network/HttpRequest.h
- native/cocos/network/SocketIO.cpp
- native/cocos/network/SocketIO.h
- native/cocos/network/WebSocket-apple.mm
- native/cocos/network/WebSocket-libwebsockets.cpp
- native/cocos/network/WebSocket-okhttp.cpp
- native/cocos/network/WebSocket.h
- native/cocos/platform/SDLHelper.cpp
- native/cocos/platform/SDLHelper.h
- native/cocos/platform/android/AndroidPlatform.cpp
- native/cocos/platform/android/AndroidPlatform.h
- native/cocos/platform/android/adpf_manager.cpp
- native/cocos/platform/android/adpf_manager.h
- native/cocos/platform/android/java/src/com/cocos/lib/CocosActivity.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosDownloader.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosHelper.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosLocalStorage.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosSensorHandler.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosVideoHelper.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosVideoView.java
- native/cocos/platform/android/java/src/com/cocos/lib/CocosWebViewHelper.java
- native/cocos/platform/android/java/src/com/cocos/lib/websocket/CocosWebSocket.java
- native/cocos/platform/android/jni/JniCocosEntry.cpp
- native/cocos/platform/interfaces/modules/ISystemWindow.h
- native/cocos/platform/java/jni/JniHelper.cpp
- native/cocos/platform/java/jni/JniHelper.h
- native/cocos/platform/java/jni/JniImp.cpp
- native/cocos/platform/java/jni/JniImp.h
- native/cocos/platform/java/modules/CommonScreen.cpp
- native/cocos/platform/java/modules/SystemWindowManager.cpp
- native/cocos/platform/linux/modules/SystemWindow.cpp
- native/cocos/platform/linux/modules/SystemWindow.h
- native/cocos/platform/mac/AppDelegate.mm
- native/cocos/platform/mac/MacPlatform.h
- native/cocos/platform/mac/View.h
- native/cocos/platform/mac/View.mm
- native/cocos/platform/mac/modules/Screen.mm
- native/cocos/platform/mac/modules/SystemWindow.h
- native/cocos/platform/mac/modules/SystemWindow.mm
- native/cocos/platform/mac/modules/SystemWindowManager.h
- native/cocos/platform/ohos/libcocos/src/main/java/com/cocos/lib/CocosDownloader.java
- native/cocos/platform/ohos/libcocos/src/main/java/com/cocos/lib/CocosHelper.java
- native/cocos/platform/ohos/libcocos/src/main/java/com/cocos/lib/CocosHttpURLConnection.java
- native/cocos/platform/openharmony/OpenHarmonyGamepad.cpp
- native/cocos/platform/openharmony/OpenHarmonyGamepad.h
- native/cocos/platform/openharmony/OpenHarmonyPlatform.cpp
- native/cocos/platform/openharmony/OpenHarmonyPlatform.h
- native/cocos/platform/openharmony/WorkerMessageQueue.h
- native/cocos/platform/win32/modules/SystemWindow.cpp
- native/cocos/platform/win32/modules/SystemWindow.h
- native/cocos/profiler/Profiler.cpp
- native/cocos/profiler/Profiler.h
- native/cocos/renderer/gfx-gles2/GLES2GPUContext.cpp
- native/cocos/renderer/gfx-gles2/GLES2Swapchain.cpp
- native/cocos/renderer/gfx-gles3/GLES3GPUContext.cpp
- native/cocos/renderer/gfx-gles3/GLES3Swapchain.cpp
- native/cocos/renderer/gfx-metal/MTLSwapchain.mm
- native/tests/unit-test/.gitignore
- native/tools/simulator/.cocos-project.json
- native/tools/simulator/frameworks/runtime-src/Classes/Game.cpp
- native/tools/simulator/frameworks/runtime-src/Classes/Game.h
- native/tools/simulator/frameworks/runtime-src/Classes/ide-support/RuntimeJsImpl.cpp
- native/tools/simulator/frameworks/runtime-src/Classes/ide-support/RuntimeJsImpl.h
- native/tools/simulator/frameworks/runtime-src/Classes/ide-support/lang
- native/tools/simulator/frameworks/runtime-src/proj.ios_mac/mac/Simulator.entitlements
- native/tools/simulator/frameworks/runtime-src/proj.ios_mac/mac/SimulatorApp.h
- native/tools/simulator/frameworks/runtime-src/proj.ios_mac/mac/SimulatorApp.mm
- native/tools/simulator/frameworks/runtime-src/proj.ios_mac/mac/ViewController.mm
- native/tools/simulator/frameworks/runtime-src/proj.win32/SimulatorApp.cpp
- native/tools/simulator/frameworks/runtime-src/proj.win32/SimulatorApp.h
- native/tools/simulator/libsimulator/lib/ProjectConfig/ProjectConfig.cpp
- native/tools/simulator/libsimulator/lib/platform/mac/PlayerEditBoxServiceMac.h
- native/tools/simulator/libsimulator/lib/platform/mac/PlayerMenuServiceMac.mm
- native/tools/simulator/libsimulator/lib/platform/win32/SimulatorWin.cpp
- native/tools/simulator/libsimulator/lib/runtime/ConfigParser.cpp
- native/tools/simulator/libsimulator/lib/runtime/ConfigParser.h
- native/tools/simulator/libsimulator/lib/runtime/ConsoleCommand.cpp
- native/tools/simulator/libsimulator/lib/runtime/FileServer.cpp
- native/tools/simulator/libsimulator/lib/runtime/FileServer.h
- platforms/native/builtin/jsb-adapter/fetch.js
- templates/harmonyos-next/build-profile.json5
- templates/harmonyos-next/hvigor/hvigor-config.json5
- templates/harmonyos-next/oh-package.json5

</details>



This page details the native engine's lifecycle, platform-specific entry points, event handling, and native implementations for audio, networking, and UI components within the Cocos Creator engine. It also covers the native simulator used for desktop previews.

## Native Engine Lifecycle (`Engine.cpp`)

The core of the native engine's lifecycle is managed by the `cc::Engine` class [native/cocos/engine/Engine.h:56-57](). This class orchestrates the initialization, running, pausing, resuming, and destruction of the engine.

### Initialization (`init()`)
The `init()` method [native/cocos/engine/Engine.cpp:138-161]() is responsible for setting up various core components:
- **Scheduler**: Initializes the engine's task scheduler [native/cocos/engine/Engine.cpp:139]().
- **File System**: Creates the platform-specific file utility (`FileUtils`) [native/cocos/engine/Engine.cpp:140]().
- **GFX Device**: Creates the graphics device manager (`gfx::DeviceManager`) [native/cocos/engine/Engine.cpp:142]().
- **Program Library**: Initializes the `ProgramLib` for shader management [native/cocos/engine/Engine.cpp:143]().
- **Builtin Resource Manager**: Sets up `BuiltinResMgr` for managing internal resources [native/cocos/engine/Engine.cpp:144]().
- **Debug Renderer & Profiler**: Optionally initializes `DebugRenderer` and `Profiler` based on build flags [native/cocos/engine/Engine.cpp:146-152]().
- **Event Dispatcher**: Initializes the `EventDispatcher` for handling native events [native/cocos/engine/Engine.cpp:155]().
- **Script Engine Callback**: Adds a callback (`setCanvasCallback`) to the `se::ScriptEngine` to set canvas properties in the JavaScript environment [native/cocos/engine/Engine.cpp:157]().
- **Engine Status Event**: Emits an `ON_START` event to signal the engine's initialization completion [native/cocos/engine/Engine.cpp:158]().

### Running (`run()`)
The `run()` method [native/cocos/engine/Engine.h:73]() contains the main game loop, which repeatedly calls the `tick()` method [native/cocos/engine/Engine.cpp:220](). The `tick()` method is responsible for updating the game state and rendering frames. The frame rate can be controlled via `setPreferredFramesPerSecond()` [native/cocos/engine/Engine.h:95]().

### Destruction (`destroy()`)
The `destroy()` method [native/cocos/engine/Engine.cpp:164-215]() handles the cleanup of engine resources:
- Clears deferred release pools and destroys `HttpClient` [native/cocos/engine/Engine.cpp:165-166]().
- Unschedules all tasks from the scheduler [native/cocos/engine/Engine.cpp:167-168]().
- Ends the audio engine if `CC_USE_AUDIO` is enabled [native/cocos/engine/Engine.cpp:171-173]().
- Destroys the `EventDispatcher` [native/cocos/engine/Engine.cpp:175]().
- Cleans up the `se::ScriptEngine` [native/cocos/engine/Engine.cpp:181]().
- Deletes `Profiler`, `DebugRenderer`, `FreeTypeFontFace`, `ArmatureCacheMgr`, `SkeletonCacheMgr`, and `MiddlewareManager` if enabled [native/cocos/engine/Engine.cpp:184-208]().
- Deletes `BuiltinResMgr` and `ProgramLib` [native/cocos/engine/Engine.cpp:212-213]().

### Engine Lifecycle Diagram
```mermaid
graph TD
    A[Engine::Engine Constructor] --> B{_scriptEngine = new se::ScriptEngine()};
    B --> C{_windowEventListener.bind(redirectWindowEvent)};
    C --> D[Engine::init()];
    D --> D1[Scheduler init];
    D --> D2[FileUtils create];
    D --> D3[GFXDeviceManager create];
    D --> D4[ProgramLib create];
    D --> D5[BuiltinResMgr create];
    D --> D6[EventDispatcher::init()];
    D --> D7[se::ScriptEngine::addRegisterCallback(setCanvasCallback)];
    D --> D8[emit<EngineStatusChange>(ON_START)];
    D --> E[Engine::run()];
    E -- Loop --> F[Engine::tick()];
    F --> G[Game Logic Update];
    F --> H[Render Frame];
    H --> I[Engine::pause()/resume()];
    I --> J[Engine::close()];
    J --> K[Engine::destroy()];
    K --> K1[DeferredReleasePool::clear()];
    K --> K2[HttpClient::destroyInstance()];
    K --> K3[Scheduler cleanup];
    K --> K4[AudioEngine::end() (if CC_USE_AUDIO)];
    K --> K5[EventDispatcher::destroy()];
    K --> K6[ScriptEngine::cleanup()];
    K --> K7[Profiler/DebugRenderer/FreeType/DragonBones/Spine/Middleware cleanup];
    K --> K8[BuiltinResMgr/ProgramLib delete];
    K --> L[Engine::~Engine Destructor];
    L --> L1[delete _scriptEngine];
```
**Diagram: Native Engine Lifecycle**
Sources: [native/cocos/engine/Engine.cpp:125-215](), [native/cocos/engine/Engine.h:56-140]()

## Platform Entry Points

Cocos Creator provides platform-specific entry points for Android and OpenHarmony, which initialize the native engine and handle platform-specific events.

### Android Platform (`AndroidPlatform.cpp`)
The `AndroidPlatform` class [native/cocos/platform/android/AndroidPlatform.h]() serves as the entry point for Android applications. It manages the Android application lifecycle and integrates with the Cocos engine.

Key aspects include:
- **`cocos_main`**: The main entry function for the Cocos engine on Android [native/cocos/platform/android/AndroidPlatform.cpp:81]().
- **`GameInputProxy`**: Handles input events from Android, including keyboard and gamepad inputs, using `Paddleboat_init` for controller support [native/cocos/platform/android/AndroidPlatform.cpp:151-162]().
- **Event Handling**: Maps Android key codes to Cocos `KeyCode` enums [native/cocos/platform/android/AndroidPlatform.cpp:161-200]().
- **`CocosActivity.java`**: The main Android Activity that sets up the `GameActivity` and initializes Cocos-specific helpers like `CocosWebViewHelper` and `CocosVideoHelper` [native/cocos/platform/android/java/src/com/cocos/lib/CocosActivity.java:48-127](). It also handles UI-related tasks such as setting immersive mode and managing `SurfaceView` instances [native/cocos/platform/android/java/src/com/cocos/lib/CocosActivity.java:88-116]().

### OpenHarmony Platform (`OpenHarmonyPlatform.cpp`)
The `OpenHarmonyPlatform` class [native/cocos/platform/openharmony/OpenHarmonyPlatform.h]() provides the platform-specific implementation for OpenHarmony.

Key aspects include:
- **XComponent Integration**: Handles surface creation (`onSurfaceCreatedCB`), hiding (`onSurfaceHideCB`), and showing (`onSurfaceShowCB`) events for `OH_NativeXComponent` [native/cocos/platform/openharmony/OpenHarmonyPlatform.cpp:117-159]().
- **Event Dispatching**: Uses `sendMsgToWorker` and `sendMsgToWorkerAndWait` to dispatch messages to a worker thread, ensuring thread-safe operations [native/cocos/platform/openharmony/OpenHarmonyPlatform.cpp:144-158]().
- **Key Code Mapping**: Translates OpenHarmony key codes to Cocos `KeyCode` enums [native/cocos/platform/openharmony/OpenHarmonyPlatform.cpp:161-200]().
- **`SyncContext`**: A utility class for thread synchronization using `uv_cond_t` and `uv_mutex_t` [native/cocos/platform/openharmony/OpenHarmonyPlatform.cpp:56-115]().

### Platform Entry Points Diagram
```mermaid
graph TD
    subgraph Android
        A[CocosActivity.java::onCreate] --> B[onCreateNative(applicationContext)];
        B --> C[GlobalObject.init];
        C --> D[CocosHelper.init];
        D --> E[CocosWebViewHelper/CocosVideoHelper init];
        E --> F[GameInputProxy init];
        F --> G[Paddleboat_init];
        G --> H[android_app_set_motion_event_filter];
        H --> I[cocos_main(argc, argv)];
    end

    subgraph OpenHarmony
        J[OH_NativeXComponent Events] --> K[onSurfaceCreatedCB];
        K --> L[ISystemWindowManager::createWindow];
        J --> M[onSurfaceHideCB];
        M --> N[OpenHarmonyPlatform::sendMsgToWorkerAndWait];
        J --> O[onSurfaceShowCB];
        O --> P[OpenHarmonyPlatform::sendMsgToWorker];
        P --> Q[ohKeyCodeToCocosKeyCode];
    end
```
**Diagram: Android and OpenHarmony Platform Entry Points**
Sources: [native/cocos/platform/android/AndroidPlatform.cpp:81-200](), [native/cocos/platform/android/java/src/com/cocos/lib/CocosActivity.java:48-127](), [native/cocos/platform/openharmony/OpenHarmonyPlatform.cpp:56-200]()

## Event Dispatcher

The `cc::EventDispatcher` class [native/cocos/bindings/event/EventDispatcher.h]() is crucial for bridging native OS events to the engine's JavaScript environment. It acts as a central hub for various event types.

### Initialization and Destruction
- **`init()`**: Initializes the dispatcher and binds listeners for various event types such as touch, mouse, keyboard, controller, resize, and orientation changes [native/cocos/bindings/event/EventDispatcher.cpp:83-108](). It also registers a cleanup hook with the `ScriptEngine` [native/cocos/bindings/event/EventDispatcher.cpp:85-87]().
- **`destroy()`**: Cleans up allocated JavaScript objects and unroots them from the garbage collector to prevent memory leaks [native/cocos/bindings/event/EventDispatcher.cpp:110-161]().

### Event Broadcasting
The `EventDispatcher` uses a listener-based system to broadcast events. For example:
- **`dispatchTouchEvent()`**: Processes `TouchEvent` data, creates or reuses JavaScript touch objects from a pool (`jsTouchObjPool`), and sets their properties before dispatching them [native/cocos/bindings/event/EventDispatcher.cpp:163-200]().
- **`dispatchMouseEvent()`**: Handles `MouseEvent`s, populating a reusable JavaScript mouse event object (`jsMouseEventObj`) with event details [native/cocos/bindings/event/EventDispatcher.cpp:202-239]().
- **`dispatchKeyboardEvent()`**: Dispatches `KeyboardEvent`s, similarly using a reusable JavaScript keyboard event object (`jsKeyboardEventObj`) [native/cocos/bindings/event/EventDispatcher.cpp:241-278]().

### Event Dispatcher Flow
```mermaid
graph TD
    A[Native OS Event] --> B{Platform-specific Event Handler};
    B -- e.g., Mac View.mm --> C[cc::events::Keyboard::broadcast(event)];
    C --> D[EventDispatcher::listenerKeyboard.bind(dispatchKeyboardEvent)];
    D --> E[EventDispatcher::dispatchKeyboardEvent(event)];
    E --> F{Get/Create jsKeyboardEventObj};
    F --> G[Set properties on jsKeyboardEventObj];
    G --> H[se::ScriptEngine::getInstance()->runScript("cc.EventTarget.dispatchEvent", jsKeyboardEventObj)];
    H --> I[JavaScript Engine];
    I --> J[Game Logic (JS)];
```
**Diagram: Event Dispatcher Flow**
Sources: [native/cocos/bindings/event/EventDispatcher.cpp:83-278](), [native/cocos/bindings/event/EventDispatcher.h:58-75](), [native/cocos/platform/mac/View.mm:145-149]()

## Native Audio Engine

The native audio engine provides platform-specific implementations for audio playback, primarily using OpenAL on Apple platforms and OpenSL ES/AAudio on Android.

### Apple (`AudioEngine-inl.mm`)
- **`AudioEngineImpl`**: The core implementation class for the audio engine [native/cocos/audio/apple/AudioEngine-inl.h]().
- **OpenAL Integration**: Initializes `ALCdevice` and `ALCcontext` for OpenAL audio playback [native/cocos/audio/apple/AudioEngine-inl.mm:188-200]().
- **Audio Session Management**: On iOS, `AudioEngineSessionHandler` manages `AVAudioSession` interruptions and resumptions, ensuring audio context is reactivated when the app becomes active [native/cocos/audio/apple/AudioEngine-inl.mm:66-139]().
- **Streaming Audio**: Uses `alSourceAddNotificationExt` to handle `AL_BUFFERS_PROCESSED` events for streaming sources, allowing `AudioPlayer` to wake up its rotation thread for continuous playback [native/cocos/audio/apple/AudioEngine-inl.mm:51-63](), [native/cocos/audio/apple/AudioEngine-inl.mm:144-158]().
- **Cleanup**: `AudioEngineImpl::~AudioEngineImpl()` handles the destruction of OpenAL sources, contexts, and devices [native/cocos/audio/apple/AudioEngine-inl.mm:165-184]().

### Android (`AudioEngine-inl.cpp`)
- **OpenSL ES/AAudio**: The Android implementation typically uses OpenSL ES or AAudio for low-latency audio. The provided snippet focuses on the `AudioEngineImpl` structure, which is similar to the Apple version, but the underlying audio APIs differ.
- **`AudioEngineImpl`**: Manages audio players and caches. The `init()` method sets up the audio system [native/cocos/audio/android/AudioEngine-inl.cpp:100-103]().
- **`AudioPlayer`**: Represents an individual audio playback instance, handling decoding and streaming [native/cocos/audio/android/AudioEngine-inl.cpp:105-108]().

### Audio Engine Diagram
```mermaid
graph TD
    subgraph Apple Audio
        A[AudioEngine::init()] --> B[AudioEngineImpl::init()];
        B --> C[alcOpenDevice(nullptr)];
        C --> D[alcCreateContext(s_ALDevice, nullptr)];
        D --> E[alcMakeContextCurrent(s_ALContext)];
        E --> F[AudioEngineSessionHandler init (iOS)];
        F -- Handles --> G[AVAudioSessionInterruptionNotification];
        F -- Handles --> H[UIApplicationDidBecomeActiveNotification];
        I[AudioPlayer (streaming)] --> J[alSourceAddNotificationExt];
        J --> K[myAlSourceNotificationCallback];
        K --> L[player->wakeupRotateThread()];
    end

    subgraph Android Audio
        M[AudioEngine::init()] --> N[AudioEngineImpl::init()];
        N --> O[OpenSL ES / AAudio Initialization];
        P[AudioPlayer] --> Q[Audio Decoding & Playback];
    end
```
**Diagram: Native Audio Engine (Apple and Android)**
Sources: [native/cocos/audio/apple/AudioEngine-inl.mm:27-200](), [native/cocos/audio/android/AudioEngine-inl.cpp:100-108]()

## Native Networking

Cocos Creator provides native implementations for `WebSocket` and `HttpClient` for network communication.

### WebSocket (`WebSocket-libwebsockets.cpp`, `WebSocket-apple.mm`, `WebSocket-okhttp.cpp`)
The `cc::network::WebSocket` class [native/cocos/network/WebSocket.h:59]() provides a cross-platform WebSocket client.
- **`WebSocketImpl`**: The platform-specific implementation class.
- **`libwebsockets`**: On Linux, OpenHarmony, and other platforms, `libwebsockets` is used for WebSocket communication [native/cocos/network/WebSocket-libwebsockets.cpp:38-42](). The `WebSocketImpl` class wraps `libwebsockets` functions, handling connection, sending, and receiving data [native/cocos/network/WebSocket-libwebsockets.cpp:203-226]().
- **Apple**: On Apple platforms, a native Objective-C++ implementation (`WebSocket-apple.mm`) is used, leveraging platform-specific networking APIs.
- **Android**: On Android, `WebSocket-okhttp.cpp` integrates with OkHttp for WebSocket functionality, and `CocosWebSocket.java` provides the Java-side implementation [native/cocos/platform/android/java/src/com/cocos/lib/websocket/CocosWebSocket.java]().
- **Event Handling**: The `WebSocket::Delegate` interface [native/cocos/network/WebSocket.h:121-155]() defines callbacks for `onOpen`, `onMessage`, `onClose`, and `onError` events, allowing JavaScript to react to WebSocket activity.
- **`jsb_websocket.cpp`**: Provides the JavaScript bindings for the native WebSocket implementation [native/cocos/bindings/manual/jsb_websocket.cpp]().

### HttpClient (`HttpClient.cpp`, `HttpClient-apple.mm`, `HttpClient-java.cpp`)
The `cc::network::HttpClient` class [native/cocos/network/HttpClient.h]() provides a simple HTTP client for making network requests.
- **`HttpClient`**: The core C++ class for HTTP requests [native/cocos/network/HttpClient.cpp]().
- **Apple**: `HttpClient-apple.mm` provides the Objective-C++ implementation, likely using `NSURLSession` or similar APIs.
- **Android**: `HttpClient-java.cpp` interfaces with Java-side HTTP client implementations, potentially using `HttpURLConnection` or OkHttp.
- **`jsb_xmlhttprequest.cpp`**: Provides JavaScript bindings for `XMLHttpRequest`, which often relies on `HttpClient` for its native implementation [native/cocos/bindings/manual/jsb_xmlhttprequest.cpp]().

### Native Networking Diagram
```mermaid
graph TD
    subgraph WebSocket
        A[JS WebSocket API] --> B[jsb_websocket.cpp];
        B --> C[cc::network::WebSocket];
        C --> D{Platform};
        D -- Linux/OH --> E[WebSocket-libwebsockets.cpp (libwebsockets)];
        D -- Apple --> F[WebSocket-apple.mm (Native APIs)];
        D -- Android --> G[WebSocket-okhttp.cpp (OkHttp) & CocosWebSocket.java];
        E/F/G --> H[WebSocket::Delegate Callbacks];
        H --> I[JS Event Handlers];
    end

    subgraph HttpClient
        J[JS XMLHttpRequest] --> K[jsb_xmlhttprequest.cpp];
        K --> L[cc::network::HttpClient];
        L --> M{Platform};
        M -- Apple --> N[HttpClient-apple.mm (NSURLSession)];
        M -- Android --> O[HttpClient-java.cpp (Java HTTP Client)];
        N/O --> P[HTTP Response Callbacks];
        P --> Q[JS Event Handlers];
    end
```
**Diagram: Native Networking (WebSocket and HttpClient)**
Sources: [native/cocos/network/WebSocket.h:59-155](), [native/cocos/network/WebSocket-libwebsockets.cpp:38-226](), [native/cocos/bindings/manual/jsb_websocket.cpp](), [native/cocos/network/HttpClient.cpp](), [native/cocos/bindings/manual/jsb_xmlhttprequest.cpp]()

## Native UI Components

Cocos Creator provides native implementations for certain UI components like `EditBox` and `VideoPlayer` to leverage platform-specific UI capabilities.

### EditBox
The `EditBox` component allows for native text input. Its implementation varies by platform:
- **Android**: Typically involves integrating with Android's native `EditText` or `InputMethodManager` through JNI calls from C++ to Java.
- **iOS/macOS**: Uses `UITextField` or `NSTextField` respectively, managed through Objective-C++ code.
- **OpenHarmony**: Integrates with OpenHarmony's native input components.

### VideoPlayer
The `VideoPlayer` component provides native video playback capabilities.
- **Android**: `CocosVideoView.java` [native/cocos/platform/android/java/src/com/cocos/lib/CocosVideoView.java]() is a custom `VideoView` implementation that handles video playback. `CocosVideoHelper` [native/cocos/platform/android/java/src/com/cocos/lib/CocosActivity.java:125]() in `CocosActivity.java` manages the lifecycle and integration of the video player within the Android activity.
- **iOS/macOS**: Uses `AVPlayer` or `AVPlayerViewController` for native video playback.
- **OpenHarmony**: Integrates with OpenHarmony's native video playback APIs.

## Native Simulator for Desktop Preview

The native simulator provides a desktop environment for previewing Cocos Creator games, offering faster iteration than deploying to mobile devices. It leverages SDL for window management and input handling.

### Key Components
- **`SDLHelper`**: A utility class that wraps SDL functions for window creation, event handling, and input management [native/cocos/platform/SDLHelper.h]().
- **`SDL_Init(SDL_INIT_VIDEO)`**: Initializes the SDL video subsystem [native/cocos/platform/SDLHelper.cpp:158]().
- **`SDL_Window`**: Represents the game window, created via `SDLHelper::createWindow` [native/cocos/platform/SDLHelper.cpp:109-113]().
- **Event Loop**: The simulator's main loop processes SDL events (keyboard, mouse, window resize) and dispatches them to the engine's `EventDispatcher`.
- **`SystemWindow` (macOS)**: On macOS, `cc::SystemWindow` [native/cocos/platform/mac/modules/SystemWindow.h]() uses SDL to create the window but then integrates with `NSWindow` and `CAMetalLayer` for rendering. The `View.mm` file [native/cocos/platform/mac/View.mm]() handles specific macOS view behaviors, including Metal layer setup and event forwarding.
- **`Game.cpp`**: In the simulator's runtime, `Game.cpp` [native/tools/simulator/frameworks/runtime-src/Classes/Game.cpp]() likely contains the main application loop that calls `cc::Application::getInstance()->tick()`.
- **`RuntimeJsImpl.cpp`**: Handles JavaScript-to-native calls specific to the simulator environment [native/tools/simulator/frameworks/runtime-src/Classes/ide-support/RuntimeJsImpl.cpp]().

### Simulator Architecture Diagram
```mermaid
graph TD
    A[Simulator Application] --> B[SDL_Init(SDL_INIT_VIDEO)];
    B --> C[SDLHelper::createWindow];
    C --> D[SDL_Window (Native Window)];
    D -- macOS --> E[NSWindow & CAMetalLayer (View.mm)];
    D --> F[SDL Event Loop];
    F -- Keyboard/Mouse Events --> G[SDLHelper::sdlKeycodeToCocosCode];
    G --> H[cc::events::Keyboard/Mouse::broadcast];
    H --> I[EventDispatcher];
    I --> J[JavaScript Engine];
    J --> K[Game Logic];
    K --> L[cc::Application::getInstance()->tick()];
    L --> M[Engine::tick()];
```
**Diagram: Native Simulator Architecture**
Sources: [native/cocos/platform/SDLHelper.cpp:158](), [native/cocos/platform/SDLHelper.cpp:109-113](), [native/cocos/platform/SDLHelper.cpp:97-114](), [native/cocos/platform/mac/modules/SystemWindow.mm:86-92](), [native/cocos/platform/mac/View.mm:65-89](), [native/tools/simulator/frameworks/runtime-src/Classes/Game.cpp]()

---

# Page: Editor Integration

# Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/assets/primitives.fbx
- editor/assets/primitives.fbx.meta
- editor/assets/tools/parsed-effect-info.json.meta
- editor/i18n/en/assets.js
- editor/i18n/zh/assets.js
- editor/inspector/assets-footer.js
- editor/inspector/assets/animation-graph-variant.js
- editor/inspector/assets/animation-mask.js
- editor/inspector/assets/audio-clip.js
- editor/inspector/assets/effect.js
- editor/inspector/assets/erp-texture-cube.js
- editor/inspector/assets/fbx/animation.js
- editor/inspector/assets/fbx/fbx.js
- editor/inspector/assets/fbx/index.js
- editor/inspector/assets/fbx/material.js
- editor/inspector/assets/fbx/model.js
- editor/inspector/assets/fbx/preview.js
- editor/inspector/assets/image-preview.js
- editor/inspector/assets/image.js
- editor/inspector/assets/label-atlas.js
- editor/inspector/assets/material-header.js
- editor/inspector/assets/material.js
- editor/inspector/assets/mesh-preview.js
- editor/inspector/assets/particle.js
- editor/inspector/assets/physics-material.js
- editor/inspector/assets/prefab-preview.js
- editor/inspector/assets/render-pipeline.js
- editor/inspector/assets/render-texture.js
- editor/inspector/assets/skeleton-preview.js
- editor/inspector/assets/spine-preview.js
- editor/inspector/assets/texture-cube.js
- editor/inspector/assets/texture/index.js
- editor/inspector/assets/texture/texture.js
- editor/inspector/assets/video-clip.js
- editor/inspector/components/class.js
- editor/inspector/components/particle-system.js
- editor/inspector/components/widget.js
- editor/inspector/contributions/asset.css
- editor/inspector/contributions/asset.js
- editor/inspector/contributions/node.css
- editor/inspector/contributions/node.js
- editor/inspector/contributions/utils.js
- editor/inspector/utils/assets.js
- editor/inspector/utils/preview.js
- editor/inspector/utils/prop.js

</details>



## Overview

The Editor Integration system in Cocos Creator connects the runtime engine with the editor UI, enabling property inspection, editing, and asset management through a visual interface. This system is responsible for:

- Exposing engine data (nodes, components, assets) to the editor
- Providing property editing and synchronization
- Supporting undo/redo and preview workflows
- Enabling internationalization for editor UI
- Managing communication between the editor and engine

This page documents the architecture, data flow, and key code entities involved in editor integration.

For information about the Inspector System specifically, see page [Inspector System](#7.1).

Sources: [editor/inspector/contributions/node.js](), [editor/inspector/contributions/asset.js](), [editor/inspector/utils/prop.js]()

## Inspector System Overview

The Inspector system is the main UI for property editing in the Cocos Creator editor. It adapts to the type of object being inspected (node, component, or asset) and provides specialized editors for each.

### Inspector System Code Structure

```mermaid
%% Inspector System Code Entities
flowchart TD
    "editor/inspector/contributions/node.js"["[node.js] Node Inspector"]
    "editor/inspector/contributions/asset.js"["[asset.js] Asset Inspector"]
    "editor/inspector/components/class.js"["[class.js] Component Inspector"]
    "editor/inspector/assets/material.js"["[material.js] Material Editor"]
    "editor/inspector/assets/fbx/model.js"["[model.js] FBX Model Editor"]
    "editor/inspector/assets/fbx/animation.js"["[animation.js] Animation Editor"]
    "editor/inspector/assets/image.js"["[image.js] Image Editor"]

    "editor/inspector/contributions/node.js" --> "Node Properties"
    "editor/inspector/contributions/asset.js" --> "Asset Properties"
    "editor/inspector/components/class.js" --> "Component Properties"
    "editor/inspector/assets/material.js" --> "Material Properties"
    "editor/inspector/assets/fbx/model.js" --> "Model Import Settings"
    "editor/inspector/assets/fbx/animation.js" --> "Animation Clip Editing"
    "editor/inspector/assets/image.js" --> "Image/Texture Settings"
```

#### Node Inspector
The Node Inspector (`editor/inspector/contributions/node.js`) is responsible for editing properties of scene nodes. This includes basic properties like transform, name, and active state, as well as managing the attachment and ordering of components. It also handles interactions with prefab assets and the node's layer.

#### Asset Inspector
The Asset Inspector (`editor/inspector/contributions/asset.js`) provides a generic framework for inspecting various asset types. It dynamically loads type-specific sub-inspectors (e.g., for materials, FBX models, images) and manages common asset operations like saving, resetting, and cloning.

#### Component Inspectors
Component inspectors (`editor/inspector/components/class.js`) provide specialized UI for editing properties of individual components attached to a node. Each component type can define its own inspector logic and template. For example, `editor/inspector/components/particle-system.js` provides a detailed inspector for the ParticleSystem component.

For details, see [Inspector System](#7.1).

Sources: [editor/inspector/contributions/node.js](), [editor/inspector/contributions/asset.js](), [editor/inspector/components/class.js](), [editor/inspector/assets/material.js](), [editor/inspector/assets/fbx/model.js](), [editor/inspector/assets/fbx/animation.js](), [editor/inspector/assets/image.js](), [editor/inspector/components/particle-system.js]()

## Property System and Data Flow

The property system manages the display, editing, and synchronization of properties between the editor UI and the engine.

### Property Dump and Serialization

Properties are serialized ("dumped") from engine objects to the editor in a structured format containing:
- Type (number, string, boolean, object, enum, asset reference, etc.)
- Value(s)
- Metadata (range, options, read-only, display name, tooltip, etc.)

This dump format is used to generate the UI and to validate/sanitize user input. The `sortProp` function in `editor/inspector/utils/prop.js` is used to order properties based on their `displayOrder` metadata.

#### Example: Property Dump Structure

| Field         | Description                        |
|---------------|------------------------------------|
| `type`        | Data type (e.g., `number`, `enum`) |
| `value`       | Current value                      |
| `displayName` | UI label                           |
| `tooltip`     | Help text                          |
| `readOnly`    | Boolean                            |
| `range`       | Min/max (if applicable)            |

Sources: [editor/inspector/utils/prop.js:8-32]()

### UI Property Elements

Each property type is mapped to a specific UI element. The `updateCustomPropElements` function in `editor/inspector/utils/prop.js` dynamically creates `ui-prop` elements based on the property dump. Utility functions like `setDisabled`, `setReadonly`, and `setHidden` control the interactive state of these UI elements.

| Property Type | UI Element         |
|---------------|--------------------|
| number        | `ui-num-input`     |
| string        | `ui-input`         |
| boolean       | `ui-checkbox`      |
| enum         | `ui-select`        |
| asset         | `ui-asset`         |
| vector/color  | Compound elements  |

Sources: [editor/inspector/utils/prop.js:42-85](), [editor/inspector/utils/prop.js:118-184](), [editor/inspector/contributions/node.js]()

### Change Propagation and Undo/Redo

When a property is changed in the UI, the system initiates an undo/redo recording session. The `snapshotLock` function in `editor/inspector/contributions/node.js` manages a queue of recording operations to ensure proper sequencing, especially for asynchronous operations. `beginRecording` and `endRecording` messages are sent to the scene process to manage the undo stack.

#### Property Change and Undo/Redo Sequence

```mermaid
sequenceDiagram
    participant "User"
    participant "InspectorUI"
    participant "Editor.Message"
    participant "Engine"

    "User"->>"InspectorUI": Select Node/Asset
    "InspectorUI"->>"Editor.Message": request("query-node", uuid)
    "Editor.Message"->>"Engine": Query Node Data
    "Engine"->>"Editor.Message": Return Property Dump
    "Editor.Message"->>"InspectorUI": Render Properties

    "User"->>"InspectorUI": Edit Property
    "InspectorUI"->>"Editor.Message": request("begin-recording", uuids)
    "Editor.Message"->>"Engine": Begin Recording
    "Engine"->>"Editor.Message": Return undoID

    "InspectorUI"->>"Editor.Message": request("set-property", {uuid, path, value})
    "Editor.Message"->>"Engine": Set Property
    "Engine"->>"Editor.Message": Ack

    "InspectorUI"->>"Editor.Message": request("end-recording", undoID)
    "Editor.Message"->>"Engine": End Recording
    "Engine"->>"Editor.Message": Ack

    "Engine"->>"Editor.Message": broadcast("change-node", uuid)
    "Editor.Message"->>"InspectorUI": Update UI
```

Sources: [editor/inspector/contributions/node.js:17-58](), [editor/inspector/contributions/node.js:61-74](), [editor/inspector/contributions/node.js:77-178](), [editor/inspector/utils/prop.js]()

## Editor-Engine Communication Protocol

Inspector panels and other editor UI components communicate with the engine using a message-based protocol. This protocol is implemented via the `Editor.Message` API, which supports request/response and broadcast patterns. The `messageProtocol.scene` constant [editor/inspector/contributions/node.js:13-15]() defines the channel for scene-related messages.

### Key Message Types

| Message Name                | Purpose                                 |
|-----------------------------|-----------------------------------------|
| `query-node`                | Request node property data              |
| `set-property`              | Update a property value                 |
| `begin-recording`           | Start undo/redo recording session       |
| `end-recording`             | Commit undo/redo recording              |
| `preview-set-property`      | Preview a property change               |
| `cancel-preview-set-property` | Cancel a previewed change             |
| `change-node` (broadcast)   | Notify UI of node property changes      |
| `set-node-and-children-layer` | Set layer for node and its children [editor/inspector/contributions/node.js:143-148]()

### Communication Flow Diagram

```mermaid
%% Editor-Engine Message Flow
flowchart TD
    "NodeInspector"["[NodeInspector] editor/inspector/contributions/node.js"]
    "AssetInspector"["[AssetInspector] editor/inspector/contributions/asset.js"]
    "ComponentInspector"["[ComponentInspector] editor/inspector/components/class.js"]

    "Editor.Message.request()"["Editor.Message.request()"]
    "Editor.Message.broadcast()"["Editor.Message.broadcast()"]
    "Editor.Message.send()"["Editor.Message.send()"]

    "Engine.PropertyQueryHandler"["PropertyQueryHandler"]
    "Engine.PropertySetHandler"["PropertySetHandler"]
    "Engine.RecordingHandler"["RecordingHandler"]
    "Engine.PreviewHandler"["PreviewHandler"]

    "NodeInspector" -- "request('query-node')" --> "Editor.Message.request()"
    "NodeInspector" -- "request('set-property')" --> "Editor.Message.request()"
    "AssetInspector" -- "request('query-asset')" --> "Editor.Message.request()"
    "ComponentInspector" -- "request('set-component-property')" --> "Editor.Message.request()"

    "Editor.Message.request()" --> "Engine.PropertyQueryHandler"
    "Editor.Message.request()" --> "Engine.PropertySetHandler"
    "Editor.Message.request()" --> "Engine.RecordingHandler"
    "Editor.Message.request()" --> "Engine.PreviewHandler"

    "Engine.PropertySetHandler" -- "broadcast('change-node')" --> "Editor.Message.broadcast()"
    "Editor.Message.broadcast()" --> "NodeInspector"
    "Editor.Message.broadcast()" --> "ComponentInspector"
```

Sources: [editor/inspector/contributions/node.js:13-74](), [editor/inspector/contributions/node.js:77-178](), [editor/inspector/contributions/node.js:239-312](), [editor/inspector/contributions/node.js:143-148]()

## Preview Systems

The editor provides real-time preview for assets such as materials, models, animations, and images. These previews are rendered using WebGL and are tightly integrated with the inspector panels.

### Preview System Code Entities

```mermaid
%% Preview System Code Entities
flowchart TD
    "editor/inspector/assets/material-header.js"["[material-header.js] Material Preview UI"]
    "editor/inspector/assets/fbx/preview.js"["[fbx/preview.js] Model Preview UI"]
    "editor/inspector/assets/mesh-preview.js"["[mesh-preview.js] Mesh Preview UI"]
    "editor/inspector/assets/fbx/animation.js"["[fbx/animation.js] Animation Preview UI"]
    "editor/inspector/assets/image-preview.js"["[image-preview.js] Image Preview UI"]
    "editor/inspector/assets/spine-preview.js"["[spine-preview.js] Spine Preview UI"]
    "editor/inspector/assets/skeleton-preview.js"["[skeleton-preview.js] Skeleton Preview UI"]
    "editor/inspector/utils/preview.js"["[preview.js] Preview Utilities"]

    "Material Preview" --> "editor/inspector/assets/material-header.js"
    "Model Preview" --> "editor/inspector/assets/fbx/preview.js"
    "Mesh Preview" --> "editor/inspector/assets/mesh-preview.js"
    "Animation Preview" --> "editor/inspector/assets/fbx/animation.js"
    "Image Preview" --> "editor/inspector/assets/image-preview.js"
    "Spine Preview" --> "editor/inspector/assets/spine-preview.js"
    "Skeleton Preview" --> "editor/inspector/assets/skeleton-preview.js"
```

### Preview System Architecture

```mermaid
%% Asset Preview System Architecture
flowchart TD
    "PreviewManager"
    "MaterialPreview"
    "ModelPreview"
    "MeshPreview"
    "AnimationPreview"
    "ImagePreview"
    "SpinePreview"
    "SkeletonPreview"
    "WebGLCanvas"
    "GLPreview"
    "PreviewData"
    "PrimitiveSelection"
    "LightingToggle"
    "CameraControls"
    "TimelineControls"
    "FilterControls"

    "PreviewManager" --> "MaterialPreview"
    "PreviewManager" --> "ModelPreview"
    "PreviewManager" --> "MeshPreview"
    "PreviewManager" --> "AnimationPreview"
    "PreviewManager" --> "ImagePreview"
    "PreviewManager" --> "SpinePreview"
    "PreviewManager" --> "SkeletonPreview"

    "MaterialPreview" --> "WebGLCanvas"
    "ModelPreview" --> "WebGLCanvas"
    "MeshPreview" --> "WebGLCanvas"
    "AnimationPreview" --> "WebGLCanvas"
    "ImagePreview" --> "WebGLCanvas"
    "SpinePreview" --> "WebGLCanvas"
    "SkeletonPreview" --> "WebGLCanvas"

    "WebGLCanvas" --> "GLPreview"
    "GLPreview" --> "PreviewData"

    "MaterialPreview" --> "PrimitiveSelection"
    "MaterialPreview" --> "LightingToggle"
    "ModelPreview" --> "CameraControls"
    "AnimationPreview" --> "TimelineControls"
    "ImagePreview" --> "FilterControls"
```

Sources: [editor/inspector/assets/material-header.js](), [editor/inspector/assets/fbx/preview.js](), [editor/inspector/assets/mesh-preview.js](), [editor/inspector/assets/fbx/animation.js](), [editor/inspector/assets/image-preview.js](), [editor/inspector/assets/spine-preview.js](), [editor/inspector/assets/skeleton-preview.js](), [editor/inspector/utils/preview.js]()

## Asset-Specific Editors

The editor provides specialized inspectors for different asset types, each with custom UI and logic.

### Material Editor
The material editor (`editor/inspector/assets/material.js`) allows users to select effects and techniques, edit shader parameters, and preview the material on various primitive shapes. It dynamically renders UI based on the selected effect's properties.

### FBX Model Editor
The FBX model editor (`editor/inspector/assets/fbx/fbx.js`, `editor/inspector/assets/fbx/model.js`) provides comprehensive settings for importing 3D models. This includes options for mesh optimization, LOD configuration, normal and tangent generation, and animation import settings. The `primitives.fbx.meta` file [editor/assets/primitives.fbx.meta]() shows an example of metadata for an FBX asset.

### Animation Editor
The animation editor (`editor/inspector/assets/fbx/animation.js`) offers a timeline-based interface for editing animation clips, including frame scrubbing, setting start/end frames, adjusting FPS, and managing animation events. It also supports additive animation settings.

### Image/Texture Editor
The image editor (`editor/inspector/assets/image.js`) and texture editor (`editor/inspector/assets/texture/index.js`, `editor/inspector/assets/texture/texture.js`) allow configuration of image and texture assets, including format selection, filter modes, compression settings, and mipmap generation. The `erp-texture-cube.js` [editor/inspector/assets/erp-texture-cube.js]() and `render-texture.js` [editor/inspector/assets/render-texture.js]() files provide specific inspectors for environment map textures and render textures, respectively.

### Other Asset Editors
Other asset-specific editors include:
- `editor/inspector/assets/render-pipeline.js`: For configuring render pipeline assets.
- `editor/inspector/assets/physics-material.js`: For editing physics material properties.
- `editor/inspector/assets/animation-mask.js`: For defining animation masks.
- `editor/inspector/assets/effect.js`: For editing effect assets.
- `editor/inspector/assets/label-atlas.js`: For configuring label atlas assets.
- `editor/inspector/assets/particle.js`: For particle system assets.
- `editor/inspector/assets/video-clip.js`: For video clip assets.
- `editor/inspector/assets/audio-clip.js`: For audio clip assets.
- `editor/inspector/assets/animation-graph-variant.js`: For animation graph variants.

#### Asset Editor System Code Mapping

```mermaid
%% Asset Editor System Code Mapping
flowchart TD
    "AssetInspector"["[AssetInspector] editor/inspector/contributions/asset.js"]
    "MaterialEditor"["[MaterialEditor] editor/inspector/assets/material.js"]
    "FBXModelEditor"["[FBXModelEditor] editor/inspector/assets/fbx/model.js"]
    "AnimationEditor"["[AnimationEditor] editor/inspector/assets/fbx/animation.js"]
    "ImageEditor"["[ImageEditor] editor/inspector/assets/image.js"]
    "TextureEditor"["[TextureEditor] editor/inspector/assets/texture/texture.js"]
    "RenderPipelineEditor"["[RenderPipelineEditor] editor/inspector/assets/render-pipeline.js"]
    "PhysicsMaterialEditor"["[PhysicsMaterialEditor] editor/inspector/assets/physics-material.js"]
    "AnimationMaskEditor"["[AnimationMaskEditor] editor/inspector/assets/animation-mask.js"]
    "EffectEditor"["[EffectEditor] editor/inspector/assets/effect.js"]
    "LabelAtlasEditor"["[LabelAtlasEditor] editor/inspector/assets/label-atlas.js"]
    "ParticleEditor"["[ParticleEditor] editor/inspector/assets/particle.js"]
    "VideoClipEditor"["[VideoClipEditor] editor/inspector/assets/video-clip.js"]
    "AudioClipEditor"["[AudioClipEditor] editor/inspector/assets/audio-clip.js"]
    "AnimationGraphVariantEditor"["[AnimationGraphVariantEditor] editor/inspector/assets/animation-graph-variant.js"]
    "ERPTextureCubeEditor"["[ERPTextureCubeEditor] editor/inspector/assets/erp-texture-cube.js"]
    "RenderTextureEditor"["[RenderTextureEditor] editor/inspector/assets/render-texture.js"]
    "TextureCubeEditor"["[TextureCubeEditor] editor/inspector/assets/texture-cube.js"]


    "AssetInspector" --> "MaterialEditor"
    "AssetInspector" --> "FBXModelEditor"
    "AssetInspector" --> "AnimationEditor"
    "AssetInspector" --> "ImageEditor"
    "AssetInspector" --> "TextureEditor"
    "AssetInspector" --> "RenderPipelineEditor"
    "AssetInspector" --> "PhysicsMaterialEditor"
    "AssetInspector" --> "AnimationMaskEditor"
    "AssetInspector" --> "EffectEditor"
    "AssetInspector" --> "LabelAtlasEditor"
    "AssetInspector" --> "ParticleEditor"
    "AssetInspector" --> "VideoClipEditor"
    "AssetInspector" --> "AudioClipEditor"
    "AssetInspector" --> "AnimationGraphVariantEditor"
    "AssetInspector" --> "ERPTextureCubeEditor"
    "AssetInspector" --> "RenderTextureEditor"
    "AssetInspector" --> "TextureCubeEditor"
```

Sources: [editor/inspector/assets/material.js](), [editor/inspector/assets/fbx/fbx.js](), [editor/inspector/assets/fbx/model.js](), [editor/inspector/assets/fbx/animation.js](), [editor/inspector/assets/image.js](), [editor/inspector/assets/texture/index.js](), [editor/inspector/assets/texture/texture.js](), [editor/inspector/assets/render-pipeline.js](), [editor/inspector/assets/physics-material.js](), [editor/inspector/assets/animation-mask.js](), [editor/inspector/assets/effect.js](), [editor/inspector/assets/label-atlas.js](), [editor/inspector/assets/particle.js](), [editor/inspector/assets/video-clip.js](), [editor/inspector/assets/audio-clip.js](), [editor/inspector/assets/animation-graph-variant.js](), [editor/inspector/assets/erp-texture-cube.js](), [editor/inspector/assets/render-texture.js](), [editor/inspector/assets/texture-cube.js](), [editor/assets/primitives.fbx.meta]()

## Property Data Flow

The property data flow between the engine and the editor UI is bidirectional, supporting real-time updates and feedback.

### Data Flow Architecture

```mermaid
%% Property Data Flow: Engine <-> Editor
flowchart TD
    "Node/Component/Asset" --> "PropertyDumpMechanism"
    "PropertyDumpMechanism" --> "MessageSystem"
    "MessageSystem" --> "InspectorPanel"
    "InspectorPanel" --> "PropertyElements"
    "PropertyElements" --> "UserInput"

    "UserInput" --> "PropertySetMechanism"
    "PropertySetMechanism" --> "MessageSystem"
    "MessageSystem" --> "PropertyData"
    "PropertyData" --> "Node/Component/Asset"
```

**Steps:**
1. Engine objects expose properties via serialization ("dump").
2. Properties are sent to the editor via the message system.
3. Inspector UI renders properties using type-specific elements.
4. User edits are captured and sent back to the engine.
5. Engine applies changes and updates the property dump.
6. UI is updated in real time.

Sources: [editor/inspector/utils/prop.js:1-60](), [editor/inspector/contributions/node.js:77-178](), [editor/inspector/contributions/asset.js:84-158]()

## Internationalization (i18n) Support

The inspector system supports internationalization for property labels, tooltips, and UI text. The i18n system uses key-based lookups (e.g., `i18n:ENGINE.assets.image.type`) in UI templates. The `Editor.Message.addBroadcastListener('i18n:change', panel.i18nChangeBind)` [editor/inspector/contributions/asset.js:79]() ensures that the UI updates when the language changes.

- English translations: [editor/i18n/en/assets.js]()
- Chinese translations: [editor/i18n/zh/assets.js]()

Example usage in inspector templates:

```html
<ui-label value="i18n:ENGINE.assets.image.type" tooltip="i18n:ENGINE.assets.image.typeTip"></ui-label>
```

Sources: [editor/i18n/en/assets.js](), [editor/i18n/zh/assets.js](), [editor/inspector/assets/image.js:25-28](), [editor/inspector/contributions/asset.js:79]()

## Conclusion

The Editor Integration system in Cocos Creator provides a comprehensive framework for inspecting and modifying properties of nodes, components, and assets through the editor UI. The system features:

1. A flexible inspector architecture that adapts to different object types
2. A robust property system with type-specific UI elements
3. A message-based communication protocol between the editor and engine
4. Real-time preview capabilities for visual assets
5. Specialized editors for different asset types
6. Undo/redo support for all property changes
7. Internationalization support for multiple languages

This integration enables developers to efficiently work with game objects and assets through a user-friendly interface, without having to write code for common property adjustments.

---

# Page: Inspector System

# Inspector System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/framework/ui-skew-utils.ts
- cocos/2d/framework/ui-skew.ts
- cocos/render-scene/scene/index.ts
- editor/assets/primitives.fbx
- editor/assets/primitives.fbx.meta
- editor/assets/tools/parsed-effect-info.json.meta
- editor/i18n/en/assets.js
- editor/i18n/en/components.js
- editor/i18n/en/modules/ui.js
- editor/i18n/zh/assets.js
- editor/i18n/zh/components.js
- editor/i18n/zh/modules/ui.js
- editor/inspector/assets-footer.js
- editor/inspector/assets/animation-graph-variant.js
- editor/inspector/assets/animation-mask.js
- editor/inspector/assets/audio-clip.js
- editor/inspector/assets/effect.js
- editor/inspector/assets/erp-texture-cube.js
- editor/inspector/assets/fbx/animation.js
- editor/inspector/assets/fbx/fbx.js
- editor/inspector/assets/fbx/index.js
- editor/inspector/assets/fbx/material.js
- editor/inspector/assets/fbx/model.js
- editor/inspector/assets/fbx/preview.js
- editor/inspector/assets/image-preview.js
- editor/inspector/assets/image.js
- editor/inspector/assets/label-atlas.js
- editor/inspector/assets/material-header.js
- editor/inspector/assets/material.js
- editor/inspector/assets/mesh-preview.js
- editor/inspector/assets/particle.js
- editor/inspector/assets/physics-material.js
- editor/inspector/assets/prefab-preview.js
- editor/inspector/assets/render-pipeline.js
- editor/inspector/assets/render-texture.js
- editor/inspector/assets/skeleton-preview.js
- editor/inspector/assets/spine-preview.js
- editor/inspector/assets/texture-cube.js
- editor/inspector/assets/texture/index.js
- editor/inspector/assets/texture/texture.js
- editor/inspector/assets/video-clip.js
- editor/inspector/components.js
- editor/inspector/components/base-light.js
- editor/inspector/components/base.js
- editor/inspector/components/batched-skinning-model.js
- editor/inspector/components/block-input-events.js
- editor/inspector/components/button.js
- editor/inspector/components/class.js
- editor/inspector/components/label.js
- editor/inspector/components/layout.js
- editor/inspector/components/light-probe-group-footer.js
- editor/inspector/components/lod-group/index.js
- editor/inspector/components/lod-group/lod-item.js
- editor/inspector/components/lod-group/multi-lod-group.js
- editor/inspector/components/particle-system-2d.js
- editor/inspector/components/particle-system.js
- editor/inspector/components/polygon-collider.js
- editor/inspector/components/prefab-link.js
- editor/inspector/components/rich-text.js
- editor/inspector/components/safe-area.js
- editor/inspector/components/scroll-view.js
- editor/inspector/components/skeletal-animation.js
- editor/inspector/components/sprite.js
- editor/inspector/components/terrain.js
- editor/inspector/components/video-player.js
- editor/inspector/components/webview.js
- editor/inspector/components/widget.js
- editor/inspector/contributions/asset.css
- editor/inspector/contributions/asset.js
- editor/inspector/contributions/node.css
- editor/inspector/contributions/node.js
- editor/inspector/contributions/utils.js
- editor/inspector/utils/assets.js
- editor/inspector/utils/preview.js
- editor/inspector/utils/prop.js

</details>



The Inspector System is a central part of the Cocos Creator editor, providing a dynamic interface for viewing and editing properties of scene nodes, components, and assets. It adapts its UI based on the selected entity, loading specialized editors for different types and communicating with the scene process via a structured IPC protocol.

## Architecture and IPC Protocol

The Inspector System is split into two primary contributions: `node.js` for scene entities and `asset.js` for project assets. These scripts manage the lifecycle of the inspector panels and handle communication with the scene process through `Editor.Message`.

### Snapshot and Undo/Redo System
The system implements a `snapshotLock` mechanism to manage undo/redo history during UI interactions. Since UI events are synchronous but engine recording is asynchronous, a `lockList` queue ensures operations are performed in order [editor/inspector/contributions/node.js:17-58]().

Key functions for history management:
- `beginRecording(uuids, options)`: Sends a `begin-recording` message to the scene to start tracking changes [editor/inspector/contributions/node.js:61-65]().
- `endRecording(undoID, cancel)`: Sends `end-recording` or `cancel-recording` to finalize or discard the changes [editor/inspector/contributions/node.js:67-74]().

### IPC Message Protocol
The inspector communicates with the scene process using a set of defined messages [editor/inspector/contributions/node.js:13-15]():
- `set-property`: Updates a specific property on a node or component [editor/inspector/contributions/node.js:153-161]().
- `reset-property`: Reverts a property to its default value [editor/inspector/contributions/node.js:229-232]().
- `update-property-from-null`: Handles initialization of properties that were previously null [editor/inspector/contributions/node.js:198-201]().
- `set-node-and-children-layer`: A specialized batch operation for changing layers recursively [editor/inspector/contributions/node.js:143-148]().

**Inspector to Scene Communication Flow**

```mermaid
sequenceDiagram
    participant UI as "Inspector UI Element"
    participant NodeContr as "contributions/node.js"
    participant Scene as "Scene Process"

    UI->>NodeContr: Event: 'change-dump'
    NodeContr->>NodeContr: snapshotLock(panel, true)
    NodeContr->>Scene: Editor.Message.request('begin-recording')
    Scene-->>NodeContr: undoID
    NodeContr->>Scene: Editor.Message.request('set-property', {uuid, path, dump})
    UI->>NodeContr: Event: 'confirm-dump'
    NodeContr->>NodeContr: snapshotLock(panel, false)
    NodeContr->>Scene: Editor.Message.request('end-recording', undoID)
```

Sources:
- [editor/inspector/contributions/node.js]()
- [editor/inspector/contributions/asset.js]()

## Node and Component Inspector

The Node Inspector displays the node's transform, layer, and mobility settings, followed by a list of attached components.

### UI Rendering and Property Sorting
Properties are rendered based on a "dump" data structure. The system uses `sortProp` to order properties according to their `displayOrder` metadata [editor/inspector/utils/prop.js:8-32](). 
- `updateCustomPropElements`: Dynamically creates and updates `ui-prop` elements for a container based on the dump data [editor/inspector/utils/prop.js:42-85]().
- `loopSetAssetDumpDataReadonly`: Recursively marks property dumps as read-only, used for locked assets or built-in resources [editor/inspector/utils/prop.js:90-111]().

### Component Management
The inspector allows adding, removing, and reordering components. The `particle-system.js` inspector is a prime example of a complex component UI, using `ui-section` to group modules like `renderCulling`, `noiseModule`, and `shapeModule` [editor/inspector/components/particle-system.js:39-104]().

Sources:
- [editor/inspector/contributions/node.css]()
- [editor/inspector/utils/prop.js]()
- [editor/inspector/components/particle-system.js]()

## Specialized Asset Inspectors

### Material Inspector and Preview
The material inspector allows users to select an `EffectAsset` and configure its `Technique` and `Pass` properties [editor/inspector/assets/material.js:96-108]().

- **Effect Selection**: Effects are grouped by their source (e.g., internal vs. user) using `renderGroupEffectOptions` [editor/inspector/assets/material.js:28-73]().
- **Real-time Preview**: The `material-header.js` provides a 3D preview. Users can apply changes to the scene via `apply-material` or preview them temporarily using `preview-material` [editor/inspector/assets/material.js:156-164]().

### FBX Asset Inspector
The FBX inspector is a multi-tabbed interface for complex 3D assets [editor/inspector/assets/fbx/index.js]().

| Tab | Functionality | Source |
| :--- | :--- | :--- |
| **Model** | Configures normals, tangents, mesh optimization, and simplification ratios. | [editor/inspector/assets/fbx/model.js]() |
| **Animation** | Manages animation clips, FPS settings, wrap modes, and additive animation blending. | [editor/inspector/assets/fbx/animation.js]() |
| **Events** | A specialized timeline for adding and editing animation events. | [editor/inspector/assets/fbx/events.js]() |
| **Preview** | 3D viewport for model and animation playback, including vertex/triangle counts. | [editor/inspector/assets/fbx/preview.js]() |

### Other Asset Inspectors
- **Image/Texture**: Manages `flipVertical`, `fixAlphaTransparencyArtifacts`, and conversion to `RGBE` formats [editor/i18n/en/assets.js:159-171]().
- **Physics Material**: Edits friction and restitution coefficients [editor/inspector/assets/physics-material.js]().
- **Animation Mask**: Configures skeletal bone exclusions for masked animation playback [editor/inspector/assets/animation-mask.js]().

Sources:
- [editor/inspector/assets/material.js]()
- [editor/inspector/assets/fbx/model.js]()
- [editor/inspector/assets/fbx/animation.js]()
- [editor/inspector/assets/fbx/preview.js]()

## Localization (i18n) Framework

The Inspector System is fully localized through an i18n framework. UI elements use the `i18n:` prefix in their values or tooltips (e.g., `i18n:ENGINE.assets.save`) [editor/inspector/contributions/asset.js:16-30]().

- **Data Sources**: Localization strings are stored in `editor/i18n/[lang]/assets.js` and `components.js`.
- **Dynamic Updates**: The inspector listens for the `i18n:change` broadcast to update link URLs and labels dynamically [editor/inspector/contributions/asset.js:78-80]().
- **Content**: Covers everything from property tooltips (e.g., `mipFilterTip`) to complex PBR macro descriptions [editor/i18n/en/assets.js:94-157]().

**Code-to-System Mapping: i18n and UI**

```mermaid
graph LR
    "UI-Label"["ui-label[value='i18n:ENGINE.assets.save']"] -- "Lookup" --> "I18nManager"["Editor.I18n"]
    "I18nManager" -- "Loads" --> "LocaleFile"["editor/i18n/en/assets.js"]
    "LocaleFile" -- "Defines" --> "SaveKey"["assets.save: 'Save'"]
    "InspectorAsset"["contributions/asset.js"] -- "Listens" --> "I18nEvent"["i18n:change"]
    "I18nEvent" -- "Triggers" --> "UpdateUI"["Elements.panel.i18nChange()"]
```

Sources:
- [editor/i18n/en/assets.js]()
- [editor/i18n/zh/assets.js]()
- [editor/inspector/contributions/asset.js:78-80]()

---

# Page: Physics System

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/physics-2d/box2d/physics-contact.ts
- cocos/physics-2d/box2d/physics-world.ts
- cocos/physics-2d/box2d/platform/physics-aabb-query-callback.ts
- cocos/physics-2d/box2d/platform/physics-contact-listener.ts
- cocos/physics-2d/box2d/rigid-body.ts
- cocos/physics-2d/box2d/shapes/shape-2d.ts
- cocos/physics-2d/builtin/builtin-contact.ts
- cocos/physics-2d/builtin/builtin-world.ts
- cocos/physics-2d/builtin/shapes/box-shape-2d.ts
- cocos/physics-2d/builtin/shapes/circle-shape-2d.ts
- cocos/physics-2d/builtin/shapes/polygon-shape-2d.ts
- cocos/physics-2d/builtin/shapes/shape-2d.ts
- cocos/physics-2d/framework/physics-selector.ts
- cocos/physics-2d/framework/physics-system.ts
- cocos/physics-2d/framework/physics-types.ts
- cocos/physics-2d/spec/i-physics-contact.ts
- cocos/physics-2d/spec/i-physics-world.ts
- cocos/physics/cannon/cannon-rigid-body.ts
- cocos/physics/cannon/cannon-shared-body.ts
- cocos/physics/cannon/cannon-util.ts
- cocos/physics/cannon/cannon-world.ts
- cocos/physics/cannon/shapes/cannon-shape.ts
- cocos/physics/cocos/builtin-shared-body.ts
- cocos/physics/cocos/builtin-world.ts
- cocos/physics/framework/components/colliders/collider.ts
- cocos/physics/framework/components/constant-force.ts
- cocos/physics/framework/components/rigid-body.ts
- cocos/physics/framework/deprecated.ts
- cocos/physics/framework/physics-enum.ts
- cocos/physics/framework/physics-ray-result.ts
- cocos/physics/framework/physics-selector.ts
- cocos/physics/framework/physics-system.ts
- cocos/physics/spec/i-physics-constraint.ts
- cocos/physics/spec/i-physics-world.ts

</details>



The Cocos Creator physics system provides a high-level, component-based API for both 3D and 2D spatial simulations. It utilizes a pluggable backend architecture, allowing developers to switch between different physics engines (e.g., PhysX, Bullet, Box2D) based on performance requirements and platform targets.

## System Architecture

The physics system is divided into two primary domains: 3D and 2D. Both follow a "selector" pattern where the engine identifies and initializes a specific backend implementation at runtime based on project settings [cocos/physics/framework/physics-selector.ts:172-182]().

### Backend Abstraction Layer
The engine uses interfaces (prefixed with `I`) to define the capabilities of a physics backend. Each supported engine (PhysX, Bullet, Cannon, Box2D) implements these interfaces to bridge the high-level components to the underlying low-level simulation.

| Entity Type | 3D Interface | 2D Interface |
| :--- | :--- | :--- |
| **World** | `IPhysicsWorld` [cocos/physics/spec/i-physics-world.ts:37]() | `IPhysicsWorld` [cocos/physics-2d/spec/i-physics-world.ts:41]() |
| **Body** | `IRigidBody` [cocos/physics/spec/i-rigid-body.ts:28]() | `IRigidBody2D` [cocos/physics-2d/spec/i-rigid-body.ts:29]() |
| **Shape** | `IBaseShape` [cocos/physics/spec/i-physics-shape.ts:31]() | `IShape2D` [cocos/physics-2d/spec/i-shape-2d.ts:28]() |

### Code-to-System Mapping
The following diagram illustrates how natural language concepts map to specific classes within the `cocos-engine` source.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SYS["Physics System"]
        NL_WORLD["Physics World"]
        NL_BODY["Rigid Body"]
        NL_COLL["Collider"]
    end

    subgraph "Code Entity Space"
        CE_SYS_3D["PhysicsSystem"]
        CE_SYS_2D["PhysicsSystem2D"]
        CE_WORLD_SPEC["IPhysicsWorld"]
        CE_RB_3D["RigidBody"]
        CE_RB_2D["RigidBody2D"]
        CE_COLL_3D["Collider"]
        CE_COLL_2D["Collider2D"]
    end

    NL_SYS --> CE_SYS_3D
    NL_SYS --> CE_SYS_2D
    NL_WORLD --> CE_WORLD_SPEC
    NL_BODY --> CE_RB_3D
    NL_BODY --> CE_RB_2D
    NL_COLL --> CE_COLL_3D
    NL_COLL --> CE_COLL_2D
```
**Sources:** [cocos/physics/framework/physics-system.ts:47](), [cocos/physics-2d/framework/physics-system.ts:40](), [cocos/physics/framework/components/rigid-body.ts:45](), [cocos/physics/framework/components/colliders/collider.ts:46]().

## 3D Physics

The 3D physics system is managed by the `PhysicsSystem` singleton [cocos/physics/framework/physics-system.ts:92-94](). It supports advanced features such as raycasting, shape casting, and complex constraints.

*   **Backends:** Supports **PhysX** (default for native), **Bullet** (WASM/JS), **Cannon.js**, and a lightweight **Builtin** collision detector [cocos/physics/framework/physics-system.ts:48-66]().
*   **Components:** Key components include `RigidBody` for dynamics and various `Collider` types (Box, Sphere, Capsule, Mesh, etc.) for geometry [cocos/physics/framework/components/colliders/collider.ts:46]().
*   **Materials:** `PhysicsMaterial` assets define friction and restitution coefficients [cocos/physics/framework/assets/physics-material.ts:38]().

For implementation details on 3D backends and character controllers, see [3D Physics](#8.1).

**Sources:** [cocos/physics/framework/physics-system.ts:47-66](), [cocos/physics/framework/components/colliders/collider.ts:46]().

## 2D Physics

The 2D physics system is managed by `PhysicsSystem2D` [cocos/physics-2d/framework/physics-system.ts:40](). It is optimized for 2D coordinate spaces and integrates tightly with the UI and 2D rendering layers.

*   **Backends:** Primarily uses **Box2D** (via WASM or JS) and a **Builtin** backend for simple intersection tests [cocos/physics-2d/framework/physics-system.ts:168-182]().
*   **Simulation:** Uses a `PTM_RATIO` (Pixels to Meters) to convert between screen space and physics world units [cocos/physics-2d/framework/physics-types.ts:37]().
*   **Contacts:** Provides a robust event system for `Contact2DType` (BEGIN_CONTACT, END_CONTACT, etc.) [cocos/physics-2d/framework/physics-types.ts:67]().

For details on 2D joints and Box2D integration, see [2D Physics](#8.2).

**Sources:** [cocos/physics-2d/framework/physics-system.ts:40](), [cocos/physics-2d/box2d/physics-world.ts:53](), [cocos/physics-2d/builtin/builtin-world.ts:43]().

## Execution Flow

The physics simulation is synchronized with the engine's main loop via the `Director`. The `PhysicsSystem` updates during the frame to step the simulation and sync node transforms.

```mermaid
sequenceDiagram
    participant D as Director
    participant PS as PhysicsSystem
    participant W as IPhysicsWorld
    participant B as Backend (PhysX/Box2D)

    D->>PS: postUpdate(deltaTime)
    PS->>PS: _callAfterStep (queue events)
    PS->>W: step(fixedTimeStep)
    W->>B: Simulate Step
    B-->>W: Update Transforms
    W->>PS: syncPhysicsToScene
    PS->>PS: emitEvents (Collision/Trigger)
```
**Sources:** [cocos/physics/framework/physics-system.ts:460-500](), [cocos/physics/cannon/cannon-world.ts:181-191](), [cocos/physics-2d/framework/physics-system.ts:275-300]().

## Collision Matrix
Collision filtering is handled through a bitmask-based `CollisionMatrix` [cocos/physics/framework/collision-matrix.ts:30](). Users define `PhysicsGroup` values, and the matrix determines which groups are permitted to interact [cocos/physics/framework/physics-system.ts:31-33]().

**Sources:** [cocos/physics/framework/physics-system.ts:213](), [cocos/physics/framework/collision-matrix.ts:30]().

---

# Page: 3D Physics

# 3D Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/physics-2d/box2d-jsb/physics-contact-manager.ts
- cocos/physics-2d/box2d-jsb/physics-contact.ts
- cocos/physics-2d/box2d-jsb/physics-world.ts
- cocos/physics-2d/box2d-wasm/instantiate.ts
- cocos/physics-2d/box2d-wasm/instantiated.ts
- cocos/physics-2d/box2d-wasm/joints/joint-2d.ts
- cocos/physics-2d/box2d-wasm/physics-contact.ts
- cocos/physics-2d/box2d-wasm/physics-world.ts
- cocos/physics-2d/box2d-wasm/platform/physics-contact-listener.ts
- cocos/physics-2d/box2d-wasm/rigid-body.ts
- cocos/physics-2d/box2d-wasm/shapes/box-shape-2d.ts
- cocos/physics-2d/box2d-wasm/shapes/circle-shape-2d.ts
- cocos/physics-2d/box2d-wasm/shapes/polygon-shape-2d.ts
- cocos/physics-2d/box2d-wasm/shapes/shape-2d.ts
- cocos/physics/bullet/bullet-cache.ts
- cocos/physics/bullet/bullet-env.ts
- cocos/physics/bullet/bullet-shared-body.ts
- cocos/physics/bullet/bullet-utils.ts
- cocos/physics/bullet/bullet-world.ts
- cocos/physics/bullet/character-controllers/bullet-box-character-controller.ts
- cocos/physics/bullet/character-controllers/bullet-capsule-character-controller.ts
- cocos/physics/bullet/character-controllers/bullet-character-controller.ts
- cocos/physics/bullet/constraints/bullet-configurable-constraint.ts
- cocos/physics/bullet/constraints/bullet-constraint.ts
- cocos/physics/bullet/constraints/bullet-fixed-constraint.ts
- cocos/physics/bullet/constraints/bullet-hinge-constraint.ts
- cocos/physics/bullet/constraints/bullet-p2p-constraint.ts
- cocos/physics/bullet/instantiate.ts
- cocos/physics/bullet/instantiated.ts
- cocos/physics/bullet/shapes/bullet-shape.ts
- cocos/physics/cannon/cannon-rigid-body.ts
- cocos/physics/cannon/cannon-shared-body.ts
- cocos/physics/cannon/cannon-util.ts
- cocos/physics/cannon/cannon-world.ts
- cocos/physics/cannon/constraints/cannon-constraint.ts
- cocos/physics/cannon/constraints/cannon-hinge-constraint.ts
- cocos/physics/cannon/constraints/cannon-lock-constraint.ts
- cocos/physics/cannon/constraints/cannon-point-to-point-constraint.ts
- cocos/physics/cannon/shapes/cannon-shape.ts
- cocos/physics/cocos/builtin-shared-body.ts
- cocos/physics/cocos/builtin-world.ts
- cocos/physics/framework/components/character-controllers/box-character-controller.ts
- cocos/physics/framework/components/character-controllers/capsule-character-controller.ts
- cocos/physics/framework/components/character-controllers/character-controller.ts
- cocos/physics/framework/components/colliders/collider.ts
- cocos/physics/framework/components/constant-force.ts
- cocos/physics/framework/components/rigid-body.ts
- cocos/physics/framework/deprecated.ts
- cocos/physics/framework/physics-enum.ts
- cocos/physics/framework/physics-interface.ts
- cocos/physics/framework/physics-ray-result.ts
- cocos/physics/framework/physics-selector.ts
- cocos/physics/framework/physics-system.ts
- cocos/physics/physx/character-controllers/physx-box-character-controller.ts
- cocos/physics/physx/character-controllers/physx-capsule-character-controller.ts
- cocos/physics/physx/character-controllers/physx-character-controller.ts
- cocos/physics/physx/filter-data.ts
- cocos/physics/physx/instantiate.jsb.ts
- cocos/physics/physx/instantiate.ts
- cocos/physics/physx/joints/physx-configurable-joint.ts
- cocos/physics/physx/joints/physx-fixed-joint.ts
- cocos/physics/physx/joints/physx-joint.ts
- cocos/physics/physx/joints/physx-revolute-joint.ts
- cocos/physics/physx/joints/physx-spherical-joint.ts
- cocos/physics/physx/physx-adapter.ts
- cocos/physics/physx/physx-rigid-body.ts
- cocos/physics/physx/physx-shared-body.ts
- cocos/physics/physx/physx-world.ts
- cocos/physics/physx/shapes/physx-shape.ts
- cocos/physics/spec/i-physics-constraint.ts
- cocos/physics/spec/i-physics-world.ts
- cocos/physics/utils/tuple-dictionary.ts
- cocos/physics/utils/util.ts
- cocos/spine/lib/instantiated.ts
- cocos/spine/lib/spine-core.js
- cocos/spine/lib/spine-define.ts
- exports/physics-2d-box2d-wasm.ts
- native/cocos/physics/PhysicsSelector.h
- native/cocos/physics/physx/PhysX.h
- native/cocos/physics/physx/character-controllers/PhysXCharacterController.cpp
- native/cocos/physics/physx/joints/PhysXGenericJoint.cpp
- native/cocos/physics/physx/joints/PhysXRevolute.cpp
- native/cocos/physics/physx/joints/PhysXSpherical.cpp
- native/cocos/physics/physx/joints/PhysXSpherical.h
- platforms/native/engine/jsb-physics.js

</details>



The Cocos Creator 3D Physics system provides a pluggable architecture that allows developers to switch between different physics backends (Bullet, PhysX, Cannon.js, and a lightweight Builtin engine) while maintaining a consistent component-based API. It handles the simulation of rigid bodies, collision detection, constraints, and character controllers across web and native platforms.

## PhysicsSystem and Selector

The `PhysicsSystem` is a singleton that manages the lifecycle of the physical world. It orchestrates the simulation steps, gravity settings, and the default physical material [cocos/physics/framework/physics-system.ts:47-94]().

### Backend Selection
The engine uses a `selector` pattern to bridge the framework to specific implementations. Backends register themselves using `selector.register` [cocos/physics/framework/physics-selector.ts:127-136]().

| Backend | Identifier | Description |
| :--- | :--- | :--- |
| **PhysX** | `physx` | High-performance industry standard. Supported via WASM on web and JSB on native [cocos/physics/framework/physics-system.ts:64-66](). |
| **Bullet** | `bullet` | Feature-rich open-source engine. Integrated via WASM/ASM.js [cocos/physics/framework/physics-system.ts:60-62](). |
| **Cannon.js** | `cannon.js` | Pure JavaScript physics engine, suitable for lighter web projects [cocos/physics/framework/physics-system.ts:56-58](). |
| **Builtin** | `builtin` | Collision-only engine for trigger detection and raycasting without dynamic simulation [cocos/physics/framework/physics-system.ts:52-54](). |

### Code Entity Space: Selector Architecture
```mermaid
graph TD
    subgraph "Framework Space"
        PS["PhysicsSystem"]
        Selector["selector (physics-selector.ts)"]
    end

    subgraph "Backend Wrapper Space"
        PXW["PhysXWorld"]
        BTW["BulletWorld"]
        CNW["CannonWorld"]
    end

    subgraph "Low-Level Library"
        PX_Lib["PhysX WASM/JSB"]
        BT_Lib["Bullet WASM"]
        CN_Lib["Cannon.js"]
    end

    PS --> Selector
    Selector -- "switchTo('physx')" --> PXW
    PXW --> PX_Lib
    Selector -- "switchTo('bullet')" --> BTW
    BTW --> BT_Lib
```
**Sources:** [cocos/physics/framework/physics-system.ts:47-67](), [cocos/physics/framework/physics-selector.ts:172-183]().

## Physics Backends Integration

### PhysX Integration
PhysX is integrated through two primary paths:
1.  **Web (WASM/ASM):** The engine loads `physx.release.wasm.js` and instantiates the WASM module [cocos/physics/physx/physx-adapter.ts:57-74]().
2.  **Native (JSB):** The `jsb-physics.js` file acts as a bridge to the C++ PhysX implementation, mapping JavaScript calls to `jsb.physics.World` and other native classes [platforms/native/engine/jsb-physics.js:1-20]().

The `PhysXSharedBody` class manages the mapping between Cocos `Node` transforms and PhysX `PxActor` instances, handling static, kinematic, and dynamic states [cocos/physics/physx/physx-shared-body.ts:43-92]().

### Bullet WASM Wrapper
Bullet is integrated using a similar WASM/ASM pattern. The `waitForAmmoInstantiation` function ensures the `bullet.release.wasm` module is ready before the physics world is constructed [cocos/physics/bullet/instantiated.ts:140-157](). The `BulletWorld` class wraps the `ccDiscreteDynamicsWorld` from the C++ side [cocos/physics/bullet/bullet-world.ts:153-156]().

## Components

### RigidBody
The `RigidBody` component is the primary entity for dynamic simulation. It provides properties for mass, velocity, damping, and factor control (e.g., locking rotation on specific axes) [cocos/physics/physx/physx-shared-body.ts:157-175]().

### Collider
`Collider` is the base class for all collision shapes [cocos/physics/framework/components/colliders/collider.ts:46](). Subclasses include `BoxCollider`, `SphereCollider`, and `CapsuleCollider`.
- **Triggers:** If `isTrigger` is true, the collider detects overlaps but does not produce physical responses [cocos/physics/framework/components/colliders/collider.ts:149-158]().
- **Materials:** `PhysicsMaterial` assets define friction and restitution (bounciness) [cocos/physics/framework/components/colliders/collider.ts:91-117]().

### Constraints and Joints
Joints connect two rigid bodies or a rigid body to a fixed point in the world. Supported types include:
- **FixedConstraint:** Locks all degrees of freedom.
- **HingeConstraint:** Allows rotation around a single axis.
- **PointToPointConstraint:** Pivot-based connection.
- **ConfigurableConstraint:** Provides granular control over linear and angular limits/drives (PhysX/Bullet only) [cocos/physics/physx/physx-world.ts:172-176]().

## Character Controllers (CCT)
Character Controllers provide specialized movement logic for player characters, avoiding the "bouncy" or "stuck" behavior of standard rigid bodies.
- **PhysX CCT:** Uses `PxControllerManager` to handle `PhysXBoxCharacterController` and `PhysXCapsuleCharacterController` [cocos/physics/physx/physx-world.ts:65-67]().
- **Bullet CCT:** Implemented via `btKinematicCharacterController` [cocos/physics/bullet/instantiated.ts:40]().

## Raycasting and Shape Casting
The system supports querying the physical world through raycasts and shape sweeps.

- **Raycast:** Fires a line into the scene and returns hits including `hitPoint`, `hitNormal`, and the `collider` hit [cocos/physics/bullet/bullet-world.ts:211-228]().
- **Shape Cast (Sweep):** Moves a geometric shape (Box, Sphere, Capsule) along a path to detect potential collisions [cocos/physics/physx/physx-world.ts:34-36]().

### Code Entity Space: Raycast Data Flow
```mermaid
sequenceDiagram
    participant UserCode
    participant PS as PhysicsSystem
    participant PW as PhysicsWorld (Bullet/PhysX)
    participant Impl as Native/WASM Engine

    UserCode->>PS: raycast(ray, mask, distance)
    PS->>PW: raycast(ray, options, pool, results)
    PW->>Impl: raycast(rayOptions)
    Impl-->>PW: returns hit results (ptr/struct)
    PW->>PW: _assign(hitPoint, normal, collider)
    PW-->>PS: returns boolean hit
    PS-->>UserCode: PhysicsRayResult[]
```
**Sources:** [cocos/physics/framework/physics-system.ts:257-270](), [platforms/native/engine/jsb-physics.js:211-228](), [cocos/physics/bullet/bullet-world.ts:211-228]().

## Event System
Physics events are dispatched when collisions or trigger overlaps occur.
- **Trigger Events:** `onTriggerEnter`, `onTriggerStay`, `onTriggerExit` [platforms/native/engine/jsb-physics.js:30-35]().
- **Collision Events:** `onCollisionEnter`, `onCollisionStay`, `onCollisionExit`. These provide contact points and impulse data [platforms/native/engine/jsb-physics.js:37-43]().

Backends like Bullet use a `CollisionMatrix` to determine which groups should interact, and then perform a "diff" between the current and previous frame's contacts to emit the correct events [cocos/physics/bullet/bullet-world.ts:139-146]().

**Sources:**
- `PhysicsSystem` & `selector`: [cocos/physics/framework/physics-system.ts](), [cocos/physics/framework/physics-selector.ts]()
- Backend Adapters: [cocos/physics/physx/physx-adapter.ts](), [cocos/physics/bullet/instantiated.ts](), [platforms/native/engine/jsb-physics.js]()
- World & Body Management: [cocos/physics/physx/physx-world.ts](), [cocos/physics/physx/physx-shared-body.ts](), [cocos/physics/bullet/bullet-world.ts]()
- Components: [cocos/physics/framework/components/colliders/collider.ts]()

---

# Page: 2D Physics

# 2D Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/physics-2d/box2d-jsb/physics-contact-manager.ts
- cocos/physics-2d/box2d-jsb/physics-contact.ts
- cocos/physics-2d/box2d-jsb/physics-world.ts
- cocos/physics-2d/box2d-wasm/instantiated.ts
- cocos/physics-2d/box2d-wasm/joints/joint-2d.ts
- cocos/physics-2d/box2d-wasm/physics-contact.ts
- cocos/physics-2d/box2d-wasm/physics-world.ts
- cocos/physics-2d/box2d-wasm/platform/physics-contact-listener.ts
- cocos/physics-2d/box2d-wasm/rigid-body.ts
- cocos/physics-2d/box2d-wasm/shapes/box-shape-2d.ts
- cocos/physics-2d/box2d-wasm/shapes/circle-shape-2d.ts
- cocos/physics-2d/box2d-wasm/shapes/polygon-shape-2d.ts
- cocos/physics-2d/box2d-wasm/shapes/shape-2d.ts
- cocos/physics-2d/box2d/physics-contact.ts
- cocos/physics-2d/box2d/physics-world.ts
- cocos/physics-2d/box2d/platform/physics-aabb-query-callback.ts
- cocos/physics-2d/box2d/platform/physics-contact-listener.ts
- cocos/physics-2d/box2d/rigid-body.ts
- cocos/physics-2d/box2d/shapes/shape-2d.ts
- cocos/physics-2d/builtin/builtin-contact.ts
- cocos/physics-2d/builtin/builtin-world.ts
- cocos/physics-2d/builtin/shapes/box-shape-2d.ts
- cocos/physics-2d/builtin/shapes/circle-shape-2d.ts
- cocos/physics-2d/builtin/shapes/polygon-shape-2d.ts
- cocos/physics-2d/builtin/shapes/shape-2d.ts
- cocos/physics-2d/framework/physics-selector.ts
- cocos/physics-2d/framework/physics-system.ts
- cocos/physics-2d/framework/physics-types.ts
- cocos/physics-2d/spec/i-physics-contact.ts
- cocos/physics-2d/spec/i-physics-world.ts
- cocos/physics/bullet/instantiated.ts
- cocos/physics/physx/physx-adapter.ts
- cocos/spine/lib/instantiated.ts
- cocos/spine/lib/spine-core.js
- cocos/spine/lib/spine-define.ts

</details>



The Cocos Creator 2D Physics system provides a robust framework for simulating 2D rigid body dynamics and collision detection. It follows a pluggable backend architecture, allowing developers to switch between different physics engines (Box2D, Builtin) while maintaining a consistent component-based API.

## PhysicsSystem2D and Backend Selection

`PhysicsSystem2D` is the central singleton managing the 2D physics lifecycle, including stepping the simulation and managing collision matrices [cocos/physics-2d/framework/physics-system.ts:40-205]().

The engine uses a **Physics Selector** pattern, mirroring the 3D physics architecture. This allows the engine to route calls to specific backend implementations (`box2d`, `box2d-wasm`, or `builtin`) based on project settings [cocos/physics-2d/framework/physics-selector.ts:27-28]().

### Supported Backends
1.  **Box2D**: A full-featured physics engine for realistic dynamics. Available as a standard JS/TS library or via WebAssembly (WASM) for high performance [cocos/physics-2d/framework/physics-system.ts:176-182]().
2.  **Builtin**: A lightweight collision-only backend designed for simple intersection tests without rigid body dynamics [cocos/physics-2d/builtin/builtin-world.ts:43-141]().

### Code Entity Space: Physics Selection
The following diagram illustrates how the `PhysicsSystem2D` interacts with the selector to instantiate the correct `IPhysicsWorld` implementation.

```mermaid
graph TD
    PS2D["PhysicsSystem2D (framework/physics-system.ts)"] --> Selector["physics-selector.ts"]
    Selector -->|id: 'box2d'| B2W["b2PhysicsWorld (box2d/physics-world.ts)"]
    Selector -->|id: 'box2d-wasm'| B2WASM["B2PhysicsWorld (box2d-wasm/physics-world.ts)"]
    Selector -->|id: 'builtin'| BuiltinW["BuiltinPhysicsWorld (builtin-world.ts)"]
    
    B2W -.->|implements| IWorld["IPhysicsWorld (spec/i-physics-world.ts)"]
    B2WASM -.->|implements| IWorld
    BuiltinW -.->|implements| IWorld
```
**Sources:** [cocos/physics-2d/framework/physics-system.ts:156-182](), [cocos/physics-2d/framework/physics-selector.ts:27-28](), [cocos/physics-2d/spec/i-physics-world.ts:28-28]()

---

## RigidBody2D

`RigidBody2D` is the primary component for physical objects. It handles the synchronization between the Cocos Scene Graph (Nodes) and the physics simulation [cocos/physics-2d/box2d/rigid-body.ts:43-73]().

### Body Types
*   **Static**: Zero velocity, does not react to forces, moved only by manual transform updates.
*   **Dynamic**: Reacts to forces and collisions, fully simulated.
*   **Kinematic**: Moved via velocity, does not react to forces.
*   **Animated**: A specialized type that calculates velocity based on Node transform changes to ensure proper interaction with dynamic bodies [cocos/physics-2d/box2d/rigid-body.ts:125-152]().

### Synchronization Flow
The engine synchronizes Node transforms to the physics backend during `syncSceneToPhysics` [cocos/physics-2d/box2d/rigid-body.ts:154-157](). If the Node's `TransformBit` changes (Position, Rotation, Scale), the `RigidBody2D` updates the underlying backend object [cocos/physics-2d/box2d/rigid-body.ts:87-105]().

**Sources:** [cocos/physics-2d/box2d/rigid-body.ts:43-214](), [cocos/physics-2d/box2d-wasm/rigid-body.ts:44-197]()

---

## Collider2D Shapes

Colliders define the physical shape of a body. The engine supports three primary shapes:
1.  **BoxCollider2D**: Defined by a size and offset [cocos/physics-2d/builtin/shapes/box-shape-2d.ts:29-30]().
2.  **CircleCollider2D**: Defined by a radius and offset [cocos/physics-2d/builtin/shapes/circle-shape-2d.ts:30-31]().
3.  **PolygonCollider2D**: Defined by an array of vertices [cocos/physics-2d/builtin/shapes/polygon-shape-2d.ts:31-32]().

In the Box2D backend, these are mapped to `b2.Fixture` objects [cocos/physics-2d/box2d/physics-world.ts:186-187](). In the Builtin backend, they are managed as `BuiltinShape2D` instances for intersection tests [cocos/physics-2d/builtin/builtin-world.ts:65-81]().

**Sources:** [cocos/physics-2d/builtin/builtin-world.ts:28-32](), [cocos/physics-2d/box2d/shapes/shape-2d.ts:37-37]()

---

## Physics Contacts and Listeners

Collision events are processed via `PhysicsContactListener`. This listener bridges backend-specific callbacks to the Cocos `Contact2DType` events [cocos/physics-2d/box2d/platform/physics-contact-listener.ts:32-35]().

### Contact Lifecycle
1.  **BeginContact**: Triggered when two shapes start touching.
2.  **EndContact**: Triggered when two shapes stop touching.
3.  **PreSolve**: Triggered before the solver runs, allowing for contact modification (e.g., one-way platforms).
4.  **PostSolve**: Triggered after the solver runs, providing impulse data.

### Data Flow: Box2D to Component
```mermaid
sequenceDiagram
    participant B2W as b2.World
    participant B2L as PhysicsContactListener
    participant PC as PhysicsContact
    participant C2D as Collider2D (Component)

    B2W->>B2L: BeginContact(b2Contact)
    B2L->>PC: get(b2Contact)
    PC->>C2D: emit(Contact2DType.BEGIN_CONTACT)
    C2D->>UserCode: onBeginContact(self, other, contact)
```
**Sources:** [cocos/physics-2d/box2d/physics-world.ts:77-88](), [cocos/physics-2d/box2d/physics-contact.ts:70-214](), [cocos/physics-2d/box2d-wasm/platform/physics-contact-listener.ts:80-84]()

---

## Box2D WASM Integration

For high-performance 2D physics on web platforms, Cocos integrates Box2D via WebAssembly. The integration involves:
*   **Instantiating WASM**: Loading the `.wasm` binary and setting up the `B2` namespace [cocos/physics-2d/box2d-wasm/instantiated.ts:26-90]().
*   **Pointer Management**: Using `getTSObjectFromWASMObjectPtr` to map C++ pointers in the WASM heap back to TypeScript wrapper objects [cocos/physics-2d/box2d-wasm/instantiated.ts:26-26]().
*   **Manual Memory**: Since WASM lacks garbage collection for C++ objects, the engine manually calls `B2.FixtureDefNew()` and manages lifecycle hooks in `_destroy()` [cocos/physics-2d/box2d-wasm/physics-world.ts:102-103](), [cocos/physics-2d/box2d-wasm/rigid-body.ts:117-147]().

**Sources:** [cocos/physics-2d/box2d-wasm/instantiated.ts:26-90](), [cocos/physics-2d/box2d-wasm/physics-world.ts:78-103](), [cocos/physics-2d/box2d-wasm/rigid-body.ts:117-147]()

---

## Debug Drawing

The physics system includes a debug renderer that draws collider shapes, AABBs, and joints directly into the scene using the `Graphics` component [cocos/physics-2d/box2d/physics-world.ts:109-154]().

*   **Flags**: `EPhysics2DDrawFlags` controls what is drawn (Shape, Joint, Aabb, etc.) [cocos/physics-2d/builtin/builtin-world.ts:32-32]().
*   **Implementation**: Backends implement a `drawDebug` or `PhysicsDebugDraw` class that iterates through all active shapes and calls `Graphics` API functions like `moveTo`, `lineTo`, and `circle` [cocos/physics-2d/builtin/builtin-world.ts:143-185]().

**Sources:** [cocos/physics-2d/box2d/physics-world.ts:131-138](), [cocos/physics-2d/builtin/builtin-world.ts:143-185](), [cocos/physics-2d/box2d/platform/physics-debug-draw.ts:38-38]()

---

# Page: Platform Abstraction Layer (PAL)

# Platform Abstraction Layer (PAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/pal/audio.d.ts
- @types/pal/input.d.ts
- @types/pal/minigame.d.ts
- @types/pal/screen-adapter.d.ts
- @types/pal/system-info.d.ts
- cocos/2d/event/index.ts
- cocos/2d/event/pointer-event-dispatcher.ts
- cocos/audio/audio-source.ts
- cocos/audio/index.ts
- cocos/core/platform/screen.ts
- cocos/input/index.ts
- cocos/input/input.ts
- cocos/input/system-event.ts
- cocos/input/types/event/event-acceleration.ts
- cocos/input/types/event/event-keyboard.ts
- cocos/input/types/event/event-mouse.ts
- cocos/input/types/event/event-touch.ts
- cocos/input/types/event/index.ts
- cocos/input/types/index.ts
- cocos/input/types/touch.ts
- cocos/misc/webassembly-support.ts
- cocos/scene-graph/node-event-processor.ts
- cocos/ui/safe-area.ts
- cocos/webgpu/instantiated.ts
- native/cocos/platform/android/AndroidKeyCodes.cpp
- pal/audio/audio-buffer-manager.ts
- pal/audio/minigame/player-minigame.ts
- pal/audio/minigame/player-web.ts
- pal/audio/minigame/player.ts
- pal/audio/native/player.ts
- pal/audio/operation-queue.ts
- pal/audio/type.ts
- pal/audio/web/player-dom.ts
- pal/audio/web/player-web.ts
- pal/audio/web/player.ts
- pal/input/keycodes.ts
- pal/input/minigame/index.ts
- pal/input/minigame/mouse-input.ts
- pal/input/minigame/touch-input.ts
- pal/input/native/index.ts
- pal/input/native/keyboard-input.ts
- pal/input/native/mouse-input.ts
- pal/input/native/touch-input.ts
- pal/input/touch-manager.ts
- pal/input/web/index.ts
- pal/input/web/keyboard-input.ts
- pal/input/web/mouse-input.ts
- pal/input/web/touch-input.ts
- pal/minigame/alipay.ts
- pal/minigame/baidu.ts
- pal/minigame/bytedance.ts
- pal/minigame/runtime.ts
- pal/minigame/taobao.ts
- pal/minigame/taobao_minigame.ts
- pal/minigame/wechat.ts
- pal/minigame/wechat_mini_program.ts
- pal/minigame/xiaomi.ts
- pal/screen-adapter/enum-type/screen-event.ts
- pal/screen-adapter/minigame/screen-adapter.ts
- pal/screen-adapter/native/screen-adapter.ts
- pal/screen-adapter/web/screen-adapter.ts
- pal/system-info/enum-type/feature.ts
- pal/system-info/minigame/system-info.ts
- pal/system-info/native/system-info.ts
- pal/system-info/web/system-info.ts
- templates/taobao-creative-app/app.json

</details>



The **Platform Abstraction Layer (PAL)** is a foundational internal module in Cocos Creator designed to provide a unified interface for system-level capabilities across diverse environments, including Web browsers, Native platforms (iOS, Android, Windows, Mac), and various Mini-game runtimes (WeChat, Alipay, ByteDance, etc.).

By isolating platform-specific implementations, the engine core can remain platform-agnostic, relying on the PAL to handle the nuances of hardware access, event loops, and OS-level APIs.

## Architecture Overview

The PAL is organized by functional domains, with each domain providing a common interface defined in `@types/pal`. Implementations are then branched into subdirectories based on the target environment: `web`, `native`, and `minigame`.

### System Entity Mapping
The following diagram illustrates how abstract PAL systems map to concrete code entities across different platforms.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Playback"]
        B["Input Handling"]
        C["Screen & Resolution"]
        D["System Metadata"]
    end

    subgraph "Code Entity Space (PAL)"
        A --> A1["AudioPlayer"]
        A1 --> A_Web["pal/audio/web/player-web.ts"]
        A1 --> A_Min["pal/audio/minigame/player-minigame.ts"]
        A1 --> A_Nat["pal/audio/native/player.ts"]

        B --> B1["InputSource"]
        B1 --> B_Touch["TouchInputSource"]
        B1 --> B_Mouse["MouseInputSource"]
        
        C --> C1["ScreenAdapter"]
        C1 --> C_Web["pal/screen-adapter/web/screen-adapter.ts"]
        C1 --> C_Min["pal/screen-adapter/minigame/screen-adapter.ts"]

        D --> D1["SystemInfo"]
        D1 --> D_Web["pal/system-info/web/system-info.ts"]
        D1 --> D_Min["pal/system-info/minigame/system-info.ts"]
    end
```
**Sources:** [pal/audio/web/player-web.ts:163-185](), [pal/audio/minigame/player-minigame.ts:94-125](), [pal/screen-adapter/web/screen-adapter.ts:86-120](), [pal/system-info/web/system-info.ts:32-50]()

## Key Subsystems

### Input and Screen Adapter
The PAL manages the translation of raw platform events (like DOM `touchstart` or native window messages) into engine-standard `EventTouch`, `EventMouse`, and `EventKeyboard` objects. It also handles screen orientation, safe area calculations for notched phones, and resolution scaling.

*   **Input Sources**: Implements `TouchInputSource`, `MouseInputSource`, and `KeyboardInputSource` for every platform.
*   **ScreenAdapter**: Manages `windowSize`, `devicePixelRatio`, and `orientation`. On Web, it interacts with the `HTMLCanvasElement` [pal/screen-adapter/web/screen-adapter.ts:177-180](), while on Mini-games it uses platform APIs like `minigame.getSystemInfoSync()` [pal/screen-adapter/minigame/screen-adapter.ts:85-90]().
*   **SystemInfo**: Provides hardware and OS details such as `isLittleEndian`, `osVersion`, and `networkType` [pal/system-info/web/system-info.ts:33-46]().

For details, see [Input and Screen Adapter](#9.1).

### Audio System
The audio PAL abstracts the complexity of different audio backends. It supports high-level playback through the `AudioSource` component while managing low-level resource lifecycles.

*   **Web**: Uses `AudioContext` (Web Audio API) for low-latency effects and `<audio>` tags (DOM Audio) for long background music [pal/audio/web/player-web.ts:39-56]().
*   **Mini-game**: Wraps the platform's `InnerAudioContext` [pal/audio/minigame/player-minigame.ts:94-105]().
*   **Native**: Utilizes a C++ backend (OpenAL or proprietary AudioEngine) bridged via JSB.
*   **Management**: Features like `OperationQueue` ensure that asynchronous tasks (like `play()` called before a file is loaded) are executed in the correct sequence [pal/audio/operation-queue.ts:1-30]().

For details, see [Audio System](#9.2).

## Platform Distribution

The PAL directory uses a specific structure to route platform logic:

| Platform | Implementation Path | Key Interface/Bridge |
| :--- | :--- | :--- |
| **Web** | `pal/*/web/` | DOM API, Web Audio, WebGL |
| **Native** | `pal/*/native/` | `jsb` namespace, C++ Engine.cpp |
| **Mini-game** | `pal/*/minigame/` | `wx`, `my`, `qg` platform globals |

### Mini-game Adaptation Layer
Mini-games require extensive polyfilling because each vendor (WeChat, Alipay, ByteDance) provides slightly different global objects. The PAL uses a `cloneObject` approach to normalize these into a unified `minigame` object [pal/minigame/wechat.ts:33-34]().

```mermaid
graph LR
    subgraph "Vendor Globals"
        WX["wx (WeChat)"]
        MY["my (Alipay)"]
        TT["tt (ByteDance)"]
    end

    subgraph "PAL Mini-game Bridge"
        Bridge["pal/minigame/index.ts"]
    end

    subgraph "Engine Core"
        Input["Input System"]
        Audio["Audio System"]
    end

    WX --> Bridge
    MY --> Bridge
    TT --> Bridge
    Bridge --> Input
    Bridge --> Audio
```
**Sources:** [pal/minigame/wechat.ts:31-43](), [pal/minigame/taobao.ts:39-43](), [pal/system-info/minigame/system-info.ts:35-64]()

### Safe Area Handling
One of the critical roles of the PAL is providing safe area information to the UI system, ensuring elements are not obscured by device notches or home indicators.
*   **Web**: Calculated via CSS variables like `--safe-top` [pal/screen-adapter/web/screen-adapter.ts:152-165]().
*   **Mini-game**: Retrieved via `minigame.getSafeArea()` [pal/screen-adapter/minigame/screen-adapter.ts:134-150]().

**Sources:**
- PAL Web Screen: [pal/screen-adapter/web/screen-adapter.ts:86-111]()
- PAL Mini-game Screen: [pal/screen-adapter/minigame/screen-adapter.ts:80-106]()
- PAL Audio Operation Queue: [pal/audio/operation-queue.ts:1-30]()
- PAL System Info Base: [pal/system-info/web/system-info.ts:32-50]()

---

# Page: Input and Screen Adapter

# Input and Screen Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- @types/pal/input.d.ts
- @types/pal/minigame.d.ts
- @types/pal/screen-adapter.d.ts
- @types/pal/system-info.d.ts
- cocos/2d/event/index.ts
- cocos/2d/event/pointer-event-dispatcher.ts
- cocos/core/platform/screen.ts
- cocos/input/index.ts
- cocos/input/input.ts
- cocos/input/system-event.ts
- cocos/input/types/event/event-acceleration.ts
- cocos/input/types/event/event-keyboard.ts
- cocos/input/types/event/event-mouse.ts
- cocos/input/types/event/event-touch.ts
- cocos/input/types/event/index.ts
- cocos/input/types/index.ts
- cocos/input/types/touch.ts
- cocos/misc/webassembly-support.ts
- cocos/scene-graph/node-event-processor.ts
- cocos/ui/safe-area.ts
- cocos/webgpu/instantiated.ts
- native/cocos/platform/android/AndroidKeyCodes.cpp
- native/cocos/platform/interfaces/modules/IXRInterface.h
- native/cocos/platform/interfaces/modules/XRCommon.h
- native/cocos/platform/java/modules/XRInterface.cpp
- native/cocos/platform/java/modules/XRInterface.h
- native/cocos/xr/XRRemotePreviewManager.cpp
- native/cocos/xr/XRRemotePreviewManager.h
- pal/input/input-source.ts
- pal/input/keycodes.ts
- pal/input/minigame/gamepad-input.ts
- pal/input/minigame/handle-input.ts
- pal/input/minigame/hmd-input.ts
- pal/input/minigame/index.ts
- pal/input/minigame/mouse-input.ts
- pal/input/minigame/touch-input.ts
- pal/input/native/gamepad-input.ts
- pal/input/native/handle-input.ts
- pal/input/native/index.ts
- pal/input/native/keyboard-input.ts
- pal/input/native/mouse-input.ts
- pal/input/native/touch-input.ts
- pal/input/touch-manager.ts
- pal/input/web/handle-input.ts
- pal/input/web/hmd-input.ts
- pal/input/web/index.ts
- pal/input/web/keyboard-input.ts
- pal/input/web/mouse-input.ts
- pal/input/web/touch-input.ts
- pal/minigame/alipay.ts
- pal/minigame/baidu.ts
- pal/minigame/bytedance.ts
- pal/minigame/runtime.ts
- pal/minigame/taobao.ts
- pal/minigame/taobao_minigame.ts
- pal/minigame/wechat.ts
- pal/minigame/wechat_mini_program.ts
- pal/minigame/xiaomi.ts
- pal/screen-adapter/enum-type/screen-event.ts
- pal/screen-adapter/minigame/screen-adapter.ts
- pal/screen-adapter/native/screen-adapter.ts
- pal/screen-adapter/web/screen-adapter.ts
- pal/system-info/enum-type/feature.ts
- pal/system-info/minigame/system-info.ts
- pal/system-info/native/system-info.ts
- pal/system-info/web/system-info.ts
- templates/taobao-creative-app/app.json

</details>



The Cocos Engine employs a Platform Abstraction Layer (PAL) to unify input handling and screen management across diverse environments, including Web browsers, native mobile/desktop platforms, and various Mini-game runtimes (WeChat, ByteDance, Alipay, etc.). This architecture ensures that higher-level engine systems, like the UI System or Scene Graph, interact with a consistent API regardless of the underlying hardware or operating system.

## 1. Input System Architecture

The input system follows a tiered data flow: hardware events are captured by platform-specific `InputSource` implementations, normalized into engine `Event` types, and then dispatched through the `Input` singleton to various subscribers.

### Data Flow and Dispatching
Input events are managed by the `Input` class [cocos/input/input.ts:130-157](). It aggregates specialized input sources like `TouchInputSource`, `MouseInputSource`, and `KeyboardInputSource` [cocos/input/input.ts:138-141]().

1.  **Platform Capture**: Platform-specific implementations in `pal/input/` (e.g., `web/mouse-input.ts`, `native/touch-input.ts`) listen to low-level OS/Browser events.
2.  **Normalization**: Low-level data is converted into engine events such as `EventTouch`, `EventMouse`, and `EventKeyboard` [cocos/input/types/index.ts]().
3.  **Dispatching**: The `Input` class uses `IEventDispatcher` implementations to route events. The `PointerEventDispatcher` specifically handles UI-level hits and node-based event bubbling [cocos/2d/event/pointer-event-dispatcher.ts:48-77]().

### Pointer Event Propagation
For 2D and UI elements, the `NodeEventProcessor` manages the capturing and bubbling phases [cocos/scene-graph/node-event-processor.ts:72-124]().

| Code Entity | Role |
| :--- | :--- |
| `Input` | Global singleton for subscribing to raw input events [cocos/input/input.ts:130](). |
| `PointerEventDispatcher` | Dispatches pointer events to `NodeEventProcessor` based on priority [cocos/2d/event/pointer-event-dispatcher.ts:48](). |
| `NodeEventProcessor` | Handles event logic for a specific `Node`, including hit testing and bubbling [cocos/scene-graph/node-event-processor.ts:72](). |
| `TouchManager` | Manages the lifecycle and state of multiple touch points [pal/input/touch-manager.ts](). |

**Pointer Event Flow Diagram**
```mermaid
graph TD
    subgraph "Platform Layer (PAL)"
        A["OS/Browser Events"] --> B["TouchInputSource / MouseInputSource"]
    end

    subgraph "Engine Input Core"
        B --> C["Input Singleton (cocos/input/input.ts)"]
        C --> D["InputEventDispatcher (Global)"]
        C --> E["PointerEventDispatcher (UI/Scene)"]
    end

    subgraph "Scene Graph Space"
        E --> F["NodeEventProcessor (Capture Phase)"]
        F --> G["Hit Test / Mask Check"]
        G --> H["NodeEventProcessor (Bubbling Phase)"]
    end
```
Sources: [cocos/input/input.ts:159-171](), [cocos/2d/event/pointer-event-dispatcher.ts:69-77](), [cocos/scene-graph/node-event-processor.ts:199-210]().

### XR and Gamepad Inputs
The engine supports advanced input devices including XR HMDs, handles, and gamepads.
*   **Gamepad**: Initialized via `GamepadInputDevice._init()` [cocos/input/input.ts:169]().
*   **XR Devices**: `HandleInputDevice` and `HMDInputDevice` provide pose and button data for AR/VR applications [cocos/input/input.ts:161-163](). On native platforms, these interface with `XRInterface.cpp`.

## 2. Screen Adapter

The `ScreenAdapter` is responsible for managing the game window's resolution, orientation, and safe area edges. It abstracts the differences between a browser tab, a native window, and a mini-game viewport.

### Implementation Variants
*   **Web**: Manages a `gameFrame` (div) and `gameCanvas`. It handles CSS pixel to physical pixel conversions using `devicePixelRatio` [pal/screen-adapter/web/screen-adapter.ts:100-111]().
*   **Native**: Interfaces directly with the native engine's windowing system.
*   **Mini-game**: Relies on platform-specific APIs like `wx.getWindowInfo()` or `my.getSystemInfoSync()` [pal/screen-adapter/minigame/screen-adapter.ts:72-86]().

### Key Functions and Properties
*   **windowSize**: The size of the game window in physical pixels [pal/screen-adapter/web/screen-adapter.ts:105-111]().
*   **resolutionScale**: A multiplier used to adjust the internal rendering resolution relative to the window size [pal/screen-adapter/web/screen-adapter.ts:125-134]().
*   **safeAreaEdge**: Returns the padding required to avoid notches or system UI elements [pal/screen-adapter/web/screen-adapter.ts:152-165]().

**Screen Management Logic**
```mermaid
classDiagram
    class ScreenAdapter {
        +Size windowSize
        +number devicePixelRatio
        +Orientation orientation
        +SafeAreaEdge safeAreaEdge
        +init(options, callback)
        +requestFullScreen()
    }
    class WebScreenAdapter {
        -_gameFrame: HTMLDivElement
        -_gameCanvas: HTMLCanvasElement
        -_resizeFrame()
    }
    class MinigameScreenAdapter {
        -_cbToUpdateFrameBuffer
        +windowSize: Size (Getter)
    }
    ScreenAdapter <|-- WebScreenAdapter
    ScreenAdapter <|-- MinigameScreenAdapter
```
Sources: [pal/screen-adapter/web/screen-adapter.ts:86-165](), [pal/screen-adapter/minigame/screen-adapter.ts:60-150]().

## 3. System Info and Feature Detection

The `SystemInfo` class provides a unified interface for querying platform capabilities, OS versions, and hardware features.

### Platform and OS Detection
The engine categorizes platforms into `Platform` (e.g., `WECHAT_GAME`, `ANDROID`, `DESKTOP_BROWSER`) and `OS` (e.g., `IOS`, `WINDOWS`, `OPENHARMONY`) [pal/system-info/enum-type/index.ts]().

*   **Native**: Uses `__getPlatform()` and `__getOS()` bindings from the C++ layer [pal/system-info/native/system-info.ts:35-38]().
*   **Web**: Parses the User Agent string [pal/system-info/web/system-info.ts:54-130]().
*   **Mini-game**: Maps platform-specific constants (like `WECHAT`, `ALIPAY`) to engine enums [pal/system-info/minigame/system-info.ts:35-64]().

### Feature Map
`SystemInfo` maintains a `FeatureMap` to allow systems to check for specific capabilities without platform-branching code:
*   `Feature.INPUT_TOUCH`: Whether touch input is supported [pal/system-info/native/system-info.ts:128]().
*   `Feature.EVENT_GAMEPAD`: Whether gamepads are supported [pal/system-info/native/system-info.ts:133]().
*   `Feature.WASM`: WebAssembly support detection [pal/system-info/native/system-info.ts:138]().

Sources: [pal/system-info/native/system-info.ts:120-139](), [pal/system-info/web/system-info.ts:64-130](), [pal/system-info/minigame/system-info.ts:153-180]().

## 4. The Pacer

The `Pacer` acts as a requestAnimationFrame (rAF) abstraction. It drives the engine's main loop by scheduling the next frame based on the platform's refresh rate.

*   **Web**: Wraps `window.requestAnimationFrame`.
*   **Native**: Driven by the native `DisplayLink` or equivalent timer in the C++ engine core.
*   **Mini-game**: Uses the runtime's rAF implementation (e.g., `wx.requestAnimationFrame`).

The Pacer ensures that the `Director.tick()` function is called at the appropriate intervals, maintaining synchronization between input processing, logic updates, and rendering.

Sources: [pal/pacer/web/pacer.ts](), [pal/pacer/native/pacer.ts]().

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/filter_by_cdb.js
- @types/pal/audio.d.ts
- cocos/audio/audio-source.ts
- cocos/audio/index.ts
- native/cocos/audio/AudioEngine.cpp
- native/cocos/audio/android/AudioEngine-inl.cpp
- native/cocos/audio/android/AudioEngine-inl.h
- native/cocos/audio/android/AudioPlayerProvider.h
- native/cocos/audio/apple/AudioCache.h
- native/cocos/audio/apple/AudioCache.mm
- native/cocos/audio/apple/AudioDecoder.h
- native/cocos/audio/apple/AudioDecoder.mm
- native/cocos/audio/apple/AudioEngine-inl.h
- native/cocos/audio/apple/AudioEngine-inl.mm
- native/cocos/audio/apple/AudioMacros.h
- native/cocos/audio/apple/AudioPlayer.h
- native/cocos/audio/apple/AudioPlayer.mm
- native/cocos/audio/include/AudioEngine.h
- pal/audio/audio-buffer-manager.ts
- pal/audio/minigame/player-minigame.ts
- pal/audio/minigame/player-web.ts
- pal/audio/minigame/player.ts
- pal/audio/native/player.ts
- pal/audio/operation-queue.ts
- pal/audio/type.ts
- pal/audio/web/player-dom.ts
- pal/audio/web/player-web.ts
- pal/audio/web/player.ts

</details>



The Cocos Creator audio system provides a cross-platform API for playing music and sound effects. It is architected as a high-level TypeScript `AudioSource` component that interacts with a Platform Abstraction Layer (PAL). The PAL routes requests to specific implementations based on the environment: Web Audio API or DOM Audio for browsers, `InnerAudioContext` for mini-games, and a native C++ `AudioEngine` (OpenAL/OpenSL ES) for mobile and desktop platforms.

## System Architecture

The audio system follows a layered architecture to ensure consistent behavior across diverse runtime environments.

### Code Entity Space Mapping
| System Layer | Code Entities | Description |
| :--- | :--- | :--- |
| **Component Layer** | `AudioSource` [cocos/audio/audio-source.ts:63]() | The public API for developers to manage audio playback on Nodes. |
| **Asset Layer** | `AudioClip` [cocos/audio/audio-clip.ts:1]() | Container for audio data and metadata (load mode, duration). |
| **PAL Layer** | `AudioPlayer` [pal/audio/native/player.ts:107](), `OneShotAudio` | Abstracted interface for platform-specific playback logic. |
| **Native Engine** | `cc::AudioEngine` [native/cocos/audio/AudioEngine.cpp:58](), `cc::AudioPlayer` | C++ implementation for high-performance native audio. |
| **Utility Layer** | `OperationQueue` [pal/audio/operation-queue.ts:1](), `AudioBufferManager` | Handles async operation sequencing and asset caching. |

### Data Flow Diagram
```mermaid
graph TD
    subgraph "Component Space"
        A["AudioSource"] -->|load/play| B["AudioClip"]
    end

    subgraph "PAL Layer (TypeScript)"
        A --> C["AudioPlayer (PAL)"]
        C --> D["OperationQueue"]
        D --> E{Platform?}
    end

    subgraph "Implementation Space"
        E -->|"Web (AudioContext)"| F["AudioPlayerWeb"]
        E -->|"Web (DOM Audio)"| G["AudioPlayerDOM"]
        E -->|"Mini-Game"| H["AudioPlayerMinigame"]
        E -->|"Native (JSB)"| I["jsb.AudioEngine"]
    end

    subgraph "Native Core (C++)"
        I --> J["cc::AudioEngine"]
        J --> K["cc::AudioPlayer"]
        K --> L["OpenAL / OpenSL ES"]
    end
    
    Sources: [cocos/audio/audio-source.ts:121-160](), [pal/audio/native/player.ts:35-36](), [native/cocos/audio/AudioEngine.cpp:37-50]()
```

## AudioSource Component
`AudioSource` is the primary interface for audio playback. It manages the lifecycle of an `AudioPlayer` and handles state synchronization between the component properties (volume, loop, clip) and the underlying player implementation.

- **Asynchronous Loading**: When a clip is assigned, `AudioSource` calls `AudioPlayer.load()` [cocos/audio/audio-source.ts:142](). Operations requested before the player is ready are stored in `_operationsBeforeLoading` [cocos/audio/audio-source.ts:86]().
- **State Syncing**: The `_syncStates()` method ensures that volume, loop, and playback position are applied to the player once it is initialized [cocos/audio/audio-source.ts:250]().
- **Event Forwarding**: It listens to player events like `onEnded` and `onInterruptionBegin` to emit component-level events [cocos/audio/audio-source.ts:165-176]().

Sources: [cocos/audio/audio-source.ts:63-260]()

## Platform Players (PAL)

### Web Implementations
1.  **Web Audio (AudioContext)**: Used for high-precision playback. It utilizes `AudioBufferSourceNode` and `GainNode` [pal/audio/web/player-web.ts:120-135](). It includes an `AudioContextAgent` to handle browser autoplay policies by resuming the context on user gestures [pal/audio/web/player-web.ts:108-117]().
2.  **DOM Audio**: Used when Web Audio is unavailable or for specific streaming needs. It wraps the standard `HTMLAudioElement` [pal/audio/web/player-dom.ts:94]().

### Mini-Game Implementation
Uses the platform's `InnerAudioContext` (e.g., WeChat, ByteDance).
- **Interruption Handling**: Listens to `systemInfo` 'hide' and 'show' events to pause/resume audio when the game goes to the background [pal/audio/minigame/player-minigame.ts:130-131]().
- **Seek Management**: Implements complex seek logic to handle platform inconsistencies where seeking might only work during playback [pal/audio/minigame/player-minigame.ts:171-180]().

### Native Implementation (JSB)
The TypeScript `AudioPlayer` for native platforms acts as a bridge to `jsb.AudioEngine` [pal/audio/native/player.ts:35]().
- **Preloading**: Uses `audioEngine.preload(url)` to prepare assets in the native C++ cache [pal/audio/native/player.ts:177]().
- **OneShot**: Optimized for short effects using `jsb.AudioEngine.play2d` without persistent player state [pal/audio/native/player.ts:93]().

Sources: [pal/audio/web/player-web.ts:39-156](), [pal/audio/minigame/player-minigame.ts:94-180](), [pal/audio/native/player.ts:107-160]()

## Native C++ AudioEngine
The native core (`cc::AudioEngine`) manages high-level audio logic, while `AudioEngineImpl` handles platform-specific backends.

### Native Implementation Diagram
```mermaid
classDiagram
    class AudioEngine {
        +play2d(path, loop, volume)
        +stop(audioID)
        +sAudioEngineImpl: AudioEngineImpl
        +sThreadPool: AudioEngineThreadPool
    }
    class AudioEngineImpl {
        <<Abstract>>
        +init()
        +play2d()
        +pause()
        +resume()
    }
    class AudioPlayer {
        +_alSource: ALuint
        +_audioCache: AudioCache
        +play2d()
        +destroy()
    }
    class AudioCache {
        +_pcmData: char*
        +readDataTask()
    }

    AudioEngine --> AudioEngineImpl
    AudioEngineImpl --> AudioPlayer
    AudioPlayer --> AudioCache
    
    Sources: [native/cocos/audio/include/AudioEngine.h:1](), [native/cocos/audio/apple/AudioEngine-inl.mm:160](), [native/cocos/audio/apple/AudioPlayer.mm:50](), [native/cocos/audio/apple/AudioCache.mm:87]()
```

### Key Native Components
- **AudioEngineThreadPool**: A dedicated thread pool for decoding audio files asynchronously to prevent blocking the main logic thread [native/cocos/audio/AudioEngine.cpp:90-146]().
- **AudioCache**: Caches decoded PCM data. For small files, the entire buffer is kept in memory [native/cocos/audio/apple/AudioCache.mm:156](). Large files use a streaming approach with `QUEUEBUFFER_NUM` buffers [native/cocos/audio/apple/AudioCache.mm:220]().
- **OpenAL Backend (iOS/Mac)**: Uses `alSourceQueueBuffers` for streaming and `alSourcei(AL_BUFFER)` for static playback [native/cocos/audio/apple/AudioPlayer.mm:155-186]().
- **OpenSL ES Backend (Android)**: Implements `AudioPlayerProvider` to manage `UrlAudioPlayer` and `PcmAudioPlayer` instances [native/cocos/audio/android/AudioEngine-inl.cpp:141-151]().

Sources: [native/cocos/audio/AudioEngine.cpp:166-215](), [native/cocos/audio/apple/AudioCache.mm:132-225](), [native/cocos/audio/apple/AudioPlayer.mm:141-200]()

## Resource Management

### OperationQueue
Since audio operations (play, pause, seek) are often asynchronous, the `OperationQueue` ensures they are executed in the correct order.
- **enqueueOperation**: Wraps operations in a Promise and chains them to the previous operation's completion [pal/audio/operation-queue.ts:46-60]().

### AudioBufferManager
A caching layer for decoded `AudioBuffer` objects on Web and Mini-game platforms to avoid redundant decoding of the same asset.
- **Caching**: Maps URLs to `AudioBuffer` instances [pal/audio/audio-buffer-manager.ts:32]().
- **Reference Counting**: Uses `retainCache` and `tryReleasingCache` to manage the memory lifecycle of decoded buffers [pal/audio/audio-buffer-manager.ts:50-65]().

Sources: [pal/audio/operation-queue.ts:26-60](), [pal/audio/audio-buffer-manager.ts:30-70]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EngineErrorMap.md
- cc.config.json
- cc.config.schema.json
- cocos/2d/assembler/graphics/webgl/graphics-assembler.ts
- cocos/2d/assembler/graphics/webgl/impl.ts
- cocos/2d/components/graphics.ts
- cocos/2d/components/label.ts
- cocos/2d/components/mask.ts
- cocos/2d/components/sprite.ts
- cocos/2d/components/ui-mesh-renderer.ts
- cocos/2d/framework/ui-renderer-manager.ts
- cocos/2d/framework/ui-renderer.ts
- cocos/2d/framework/ui-transform.ts
- cocos/2d/renderer/batcher-2d.ts
- cocos/2d/renderer/buffer-accessor.ts
- cocos/2d/renderer/deprecated.ts
- cocos/2d/renderer/draw-batch.ts
- cocos/2d/renderer/mesh-buffer.ts
- cocos/2d/renderer/stencil-manager.ts
- cocos/2d/renderer/vertex-format.ts
- cocos/core/data/class-decorator.ts
- cocos/core/data/class-stash.ts
- cocos/core/data/class.ts
- cocos/core/data/decorators/component.ts
- cocos/core/data/decorators/editable.ts
- cocos/core/data/decorators/override.ts
- cocos/core/data/decorators/property.ts
- cocos/core/data/decorators/serializable.ts
- cocos/core/data/decorators/utils.ts
- cocos/core/data/object.ts
- cocos/core/data/utils/attribute-defines.ts
- cocos/core/global-exports.ts
- cocos/core/platform/deprecated.ts
- cocos/core/platform/macro.ts
- cocos/core/utils/js-typed.ts
- cocos/core/utils/js.ts
- cocos/dragon-bones/ArmatureDisplay.ts
- cocos/dragon-bones/assembler/simple.ts
- cocos/gfx/webgl/webgl-buffer.ts
- cocos/gfx/webgl/webgl-command-buffer.ts
- cocos/gfx/webgl/webgl-commands.ts
- cocos/gfx/webgl/webgl-device.ts
- cocos/gfx/webgl/webgl-gpu-objects.ts
- cocos/gfx/webgl/webgl-state-cache.ts
- cocos/gfx/webgl/webgl-texture.ts
- cocos/gfx/webgl2/webgl2-buffer.ts
- cocos/gfx/webgl2/webgl2-command-buffer.ts
- cocos/gfx/webgl2/webgl2-commands.ts
- cocos/gfx/webgl2/webgl2-device.ts
- cocos/gfx/webgl2/webgl2-gpu-objects.ts
- cocos/gfx/webgl2/webgl2-state-cache.ts
- cocos/gfx/webgl2/webgl2-texture.ts
- cocos/rendering/custom/compiler.ts
- cocos/rendering/custom/define.ts
- cocos/rendering/custom/executor.ts
- cocos/rendering/custom/graph.ts
- cocos/rendering/custom/layout-graph-editor.ts
- cocos/rendering/custom/layout-graph-utils.ts
- cocos/rendering/custom/layout-graph.ts
- cocos/rendering/custom/pipeline.ts
- cocos/rendering/custom/render-graph.ts
- cocos/rendering/custom/scene-culling.ts
- cocos/rendering/custom/types.ts
- cocos/rendering/custom/web-pipeline-types.ts
- cocos/rendering/custom/web-pipeline.ts
- cocos/rendering/custom/web-program-library.ts
- cocos/scene-graph/node-event.ts
- cocos/scene-graph/node.jsb.ts
- cocos/scene-graph/node.ts
- cocos/spine/assembler/index.ts
- cocos/spine/assembler/simple.ts
- cocos/spine/attach-util.ts
- cocos/spine/index.jsb.ts
- cocos/spine/index.ts
- cocos/spine/skeleton-cache.ts
- cocos/spine/skeleton-data.ts
- cocos/spine/skeleton.ts
- cocos/spine/track-entry-listeners.ts
- cocos/spine/vertex-effect-delegate.ts
- cocos/tiledmap/assembler/simple.ts
- cocos/tiledmap/tiled-layer.ts
- cocos/tween/tween-progress.ts
- cocos/xr/event/xr-event-handle.ts
- cocos/xr/index.ts
- editor/engine-features/generate-schema.js
- editor/engine-features/render-config.json
- editor/engine-features/schema.json
- editor/engine-features/types.ts
- editor/i18n/en/localization.js
- editor/i18n/zh/localization.js
- native/CMakeLists.txt
- native/cocos/2d/renderer/UIMeshBuffer.cpp
- native/cocos/2d/renderer/UIMeshBuffer.h
- native/cocos/2d/renderer/UIModelProxy.cpp
- native/cocos/2d/renderer/UIModelProxy.h
- native/cocos/bindings/jswrapper/v8/Class.cpp
- native/cocos/bindings/jswrapper/v8/Class.h
- native/cocos/bindings/jswrapper/v8/Object.cpp
- native/cocos/bindings/jswrapper/v8/Object.h
- native/cocos/bindings/jswrapper/v8/ObjectWrap.cpp
- native/cocos/bindings/jswrapper/v8/ObjectWrap.h
- native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp
- native/cocos/bindings/jswrapper/v8/ScriptEngine.h
- native/cocos/bindings/jswrapper/v8/Utils.cpp
- native/cocos/bindings/jswrapper/v8/Utils.h
- native/cocos/bindings/manual/jsb_cocos_manual.cpp
- native/cocos/bindings/manual/jsb_gfx_manual.cpp
- native/cocos/bindings/manual/jsb_global.cpp
- native/cocos/bindings/manual/jsb_scene_manual.cpp
- native/cocos/cocos-version.h
- native/cocos/core/TypedArray.cpp
- native/cocos/core/TypedArray.h
- native/cocos/core/builtin/DebugInfos.cpp
- native/cocos/core/data/Object.h
- native/cocos/core/scene-graph/Node.cpp
- native/cocos/core/scene-graph/Node.h
- native/cocos/platform/Image.cpp
- native/cocos/platform/Image.h
- native/cocos/renderer/pipeline/custom/NativeExecutor.cpp
- native/cocos/renderer/pipeline/custom/NativeExecutorDescriptor2.cpp
- native/cocos/renderer/pipeline/custom/NativeExecutorRenderGraph.h
- native/cocos/renderer/pipeline/custom/NativePipeline.cpp
- native/cocos/renderer/pipeline/custom/NativePipelineFwd.h
- native/cocos/renderer/pipeline/custom/NativePipelineTypes.cpp
- native/cocos/renderer/pipeline/custom/NativePipelineTypes.h
- native/cocos/renderer/pipeline/custom/NativeRenderGraph.cpp
- native/cocos/renderer/pipeline/custom/NativeSceneCulling.cpp
- native/cocos/renderer/pipeline/custom/RenderCommonFwd.h
- native/cocos/renderer/pipeline/custom/RenderCommonNames.h
- native/cocos/renderer/pipeline/custom/RenderCommonTypes.h
- native/cocos/renderer/pipeline/custom/RenderGraphTypes.cpp
- native/cocos/renderer/pipeline/custom/RenderGraphTypes.h
- native/cocos/renderer/pipeline/custom/RenderInterfaceFwd.h
- native/cocos/renderer/pipeline/custom/RenderInterfaceTypes.h
- native/tests/unit-test/src/node_test.cpp
- package-lock.json
- package.json
- platforms/native/engine/jsb-dragonbones.js
- platforms/native/engine/jsb-spine-skeleton.js
- templates/common/CMakeLists.txt
- tests/core/ccclass.test.ts
- tests/core/decorator.test.ts
- tests/core/node.test.ts
- tests/tween/__snapshots__/tween.test.ts.snap
- tests/ui/mesh-buffer.test.ts

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Cocos Creator engine codebase.

## Core Concepts

### Node
The fundamental building block of the scene graph. It represents an entity in 3D or 2D space, maintaining a hierarchical parent-child relationship and a set of spatial transformations (position, rotation, scale).
*   **Implementation**: `Node` inherits from `CCObject` and manages a list of `Component` instances.
*   **Code Pointers**: 
    *   TypeScript: [cocos/scene-graph/node.ts:112-112]()
    *   Native C++: [native/cocos/core/scene-graph/Node.h:58-58]()
    *   JSB Bridge: [cocos/scene-graph/node.jsb.ts:29-29]()

### Component
A functional unit attached to a `Node`. Components provide specific behaviors such as rendering (`MeshRenderer`), physics (`RigidBody`), or custom logic.
*   **Code Pointers**: [cocos/scene-graph/node.ts:36-36](), [cocos/scene-graph/node.ts:118-120]()

### TransformBit
An enumeration used to track which spatial properties of a `Node` have changed (Position, Rotation, Scale) to optimize matrix updates.
*   **Code Pointers**: [cocos/scene-graph/node.ts:33-33]()

---

## Rendering & Graphics (GFX)

### GFX Device
The hardware abstraction layer that provides a unified API for different graphics backends (WebGL, WebGL2, Vulkan, Metal, GLES).
*   **Code Pointers**: [cocos/gfx/base/device.ts:28-28](), [cocos/gfx/webgl/webgl-device.ts:54-54]()

### Render Graph
A directed acyclic graph (DAG) representing the rendering pipeline. It defines resources (textures, buffers) and passes (raster, compute) to allow the engine to optimize execution and memory aliasing.
*   **Code Pointers**: [cocos/rendering/custom/render-graph.ts:108-109](), [cocos/rendering/custom/executor.ts:108-109]()

### Layout Graph
Manages the descriptor set layouts and pipeline layouts across different render phases. It bridges the high-level effect definitions to the low-level GFX pipeline states.
*   **Code Pointers**: [cocos/rendering/custom/layout-graph.ts:86-86]()

### Custom Pipeline (Web/Native)
A flexible rendering framework allowing developers to define their own rendering flows using `WebPipeline` or `NativePipeline`.
*   **Code Pointers**: 
    *   Web: [cocos/rendering/custom/web-pipeline.ts:32-32]()
    *   Native: [native/cocos/renderer/pipeline/custom/NativePipeline.cpp:25-25]()

### Data Flow: Custom Pipeline Execution
This diagram illustrates how the `Executor` processes the `RenderGraph` to submit commands to the `GFX Device`.

```mermaid
graph TD
    subgraph "Logic Space"
        A["WebPipeline / NativePipeline"] -- "Builds" --> B["RenderGraph"]
        B -- "Contains" --> C["RasterPass / ComputePass"]
    end

    subgraph "Code Entity Space"
        D["Executor::execute()"] -- "Traverses" --> B
        D -- "Uses" --> E["Compiler::compile()"]
        E -- "Generates" --> F["PipelineStates (GFX)"]
        D -- "Calls" --> G["recordCommand()"]
        G -- "Submits to" --> H["GFXCommandBuffer"]
    end

    H -- "Backend Execution" --> I["WebGL/Vulkan/Metal Device"]
```
**Sources**: [cocos/rendering/custom/executor.ts:37-37](), [cocos/rendering/custom/web-pipeline.ts:37-37](), [cocos/rendering/custom/compiler.ts:43-43]()

---

## Animation & Middleware

### Marionette
The next-generation animation system (Animation Graph) that uses a state machine to control complex animation blending and transitions.
*   **Code Pointers**: [cocos/animation/marionette/animation-controller.ts:97-97]() (referenced in [editor/i18n/en/localization.js:97-97]())

### JSB (JavaScript Bindings)
The mechanism that allows TypeScript/JavaScript code to communicate with the native C++ engine. It uses V8 (or other engines) to wrap C++ objects into JS objects.
*   **Code Pointers**: 
    *   V8 Engine Wrapper: [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:50-50]()
    *   Object Mapping: [native/cocos/bindings/jswrapper/v8/Object.cpp:45-45]()

### Spine / DragonBones
Integration of 2D skeletal animation runtimes.
*   **Spine AnimationCacheMode**: Defines how Spine animations are updated: `REALTIME`, `SHARED_CACHE`, or `PRIVATE_CACHE`.
*   **Code Pointers**: [cocos/spine/skeleton.ts:70-91]()

---

## Build & Configuration

### Engine Constants
Build-time flags used for code stripping and platform-specific logic (e.g., `JSB`, `EDITOR`, `SUPPORT_WMFE`).
*   **Code Pointers**: [cc.config.json:29-31](), [cocos/scene-graph/node.ts:26-26]()

### Feature Configuration
`cc.config.json` defines the engine's module structure, dependencies, and constant overrides for the build system.
*   **Code Pointers**: [cc.config.json:3-10]()

### System Mapping: Node Hierarchy to Native
This diagram shows the relationship between the TypeScript `Node` and its native C++ counterpart via the JSB layer.

```mermaid
classDiagram
    class Node_TS {
        +_id: string
        +_parent: Node
        +_children: Node[]
        +active: boolean
        +setPosition()
    }
    class Node_Native {
        +uint32_t _id
        +Node* _parent
        +vector<Node*> _children
        +void setPosition(float x, float y, float z)
    }
    class JSB_Bridge {
        +NativePtrToObjectMap
        +jsb_cc_Node_setPosition()
    }

    Node_TS --|> JSB_Bridge : "Calls via Proxy"
    JSB_Bridge --|> Node_Native : "Invokes C++ Method"
```
**Sources**: [cocos/scene-graph/node.ts:112-112](), [native/cocos/core/scene-graph/Node.h:58-58](), [cocos/scene-graph/node.jsb.ts:29-29]()

---

## Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **GFX** | Graphics Abstraction Layer | The unified API for cross-platform rendering [cocos/gfx/base/define.ts:39-39]() |
| **JSB** | JavaScript Bindings | Bridge between JS and C++ [native/cocos/bindings/manual/jsb_global.cpp:1-1]() |
| **PAL** | Platform Abstraction Layer | Handles OS-specific logic like Audio, Input, and Screen [pal/system-info/index.ts:26-26]() |
| **UBO** | Uniform Buffer Object | GPU memory buffer for shader constants [cocos/rendering/define.ts:83-83]() |
| **IA** | Input Assembler | GFX object defining vertex/index buffer layouts [cocos/gfx/base/define.ts:55-56]() |
| **PSO** | Pipeline State Object | Combined state of the graphics pipeline (Shaders, Blending, Depth) [cocos/gfx/base/define.ts:60-60]() |

---

## Error Handling

### EngineErrorMap
A catalog of error codes used by the engine to provide localized and searchable debug information.
*   **Code Pointers**: [EngineErrorMap.md:3-3](), [native/cocos/core/builtin/DebugInfos.cpp:1-1]()

**Sources**:
*   [cocos/scene-graph/node.ts:26-190]()
*   [cocos/rendering/custom/executor.ts:88-147]()
*   [cocos/rendering/custom/web-pipeline.ts:67-93]()
*   [cc.config.json:1-182]()
*   [cocos/spine/skeleton.ts:70-96]()
*   [native/cocos/CMakeLists.txt:13-82]()