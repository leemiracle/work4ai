<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 1 Overview · fetched 2026-11-12 -->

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

