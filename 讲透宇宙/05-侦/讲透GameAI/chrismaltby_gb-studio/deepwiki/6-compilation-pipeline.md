<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · page 6 Compilation Pipeline · fetched 2026-11-12 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/components/forms/AddReferenceMenu.tsx
- src/consts.ts
- src/lang/en.json
- src/lib/compiler/buildArtifactParsers.ts
- src/lib/compiler/buildMakeScript.ts
- src/lib/compiler/buildManifest.ts
- src/lib/compiler/buildModuleUsage.ts
- src/lib/compiler/compileData.ts
- src/lib/compiler/generateGBVMData.ts
- src/lib/compiler/makeBuild.ts
- src/lib/compiler/precompile/determineUsedAssets.ts
- src/shared/lib/compiler/memoryLayout.ts
- src/shared/lib/entities/entitiesHelpers.ts
- src/shared/lib/entities/entitiesTypes.ts
- src/shared/lib/resources/types.ts
- src/store/features/entities/entitiesState.ts
- src/store/features/settings/settingsState.ts
- test/compiler/_files/build-usage-example.o
- test/compiler/buildArtifactParsers.test.ts
- test/compiler/buildMakeScript.test.ts
- test/compiler/buildManifest.test.ts
- test/compiler/buildModuleUsage.test.ts
- test/compiler/compileData.test.ts
- test/compiler/generateGBVMData.test.ts
- test/dummydata.ts
- test/helpers/entitiesHelpers.test.ts
- test/resources/types.test.ts

</details>



Purpose and Scope: This parent page provides a high-level overview of how GB Studio transforms a game project into a functional Game Boy ROM. The compilation system coordinates asset precompilation, script generation via the Game Boy Virtual Machine (GBVM), memory layout allocation, and final ROM building. 

For deep technical details, see the child pages:
- [GB Compiler System](#6.1) — Detail `compileData`, GBVM data generation, bootstrap, prefab application and the make/eject build steps.
- [Script Compilation](#6.2) — Explain `ScriptBuilder`/`ScriptBuilderBase` GBVM emission, script values, RPN precompilation and entity event compilation.
- [Asset Compilation](#6.3) — Document used-asset determination, sprite/font/emote/tilemap compilation and VRAM/bank allocation.
- [Build Orchestration & ROM Usage](#6.4) — Detail `buildProject`/`buildWorker`/`buildRunner` threading, build manifests, artifact parsers and memory usage reporting.
- [Debugger](#6.5) — Document the in-app debugger: build log, script pane, VRAM/variables panes, GBVM grammar and resource links.

## Overview of the Compilation Process

The GB Studio compilation pipeline takes the normalized project state from Redux and processes it through a series of deterministic transformation phases. These include determining used assets [src/lib/compiler/precompile/determineUsedAssets.ts:41-51](), running precompilation passes, generating C/assembly structures [src/lib/compiler/compileData.ts](), and invoking the external toolchain to output final binaries.

```mermaid
flowchart TD
    subgraph "Project Resources"
        ProjectData["Project Data"] --> DetermineAssets["determineUsedAssets"]
    end

    subgraph "Precompilation & Generation"
        DetermineAssets --> CompileData["compileData"]
        CompileData --> PrecompileAssets["Backgrounds, Sprites, Fonts, Music"]
        PrecompileAssets --> ScriptCompilation["Entity & Script Compilation"]
        ScriptCompilation --> GBVMData["GBVM Data & C Headers"]
    end

    subgraph "Build & Linking"
        GBVMData --> BuildProject["buildProject / makeBuild"]
        BuildProject --> GBDK["GBDK Toolchain & Linker"]
        GBDK --> ROMFile["Game Boy ROM (.gb / .gbc)"]
    end
```

Sources:
- [src/lib/compiler/compileData.ts:1-142]()
- [src/lib/compiler/precompile/determineUsedAssets.ts:41-51]()

---

## Child Page Summaries

### 6.1 GB Compiler System
The core compiler coordinator (`compileData`) orchestrates the end-to-end translation of project structures into compilation targets. It applies entity prefabs (`applyPrefabs`), initializes bootstrap routines (`compileScriptEngineInit`), and drives the emission of low-level C files and headers. For details, see [GB Compiler System](#6.1).

Sources:
- [src/lib/compiler/compileData.ts:1-142]()
- [src/lib/compiler/applyPrefabs.ts]()

### 6.2 Script Compilation
The script subsystem translates high-level event blocks and math expressions into Game Boy Virtual Machine (GBVM) bytecode. `ScriptBuilder` and its base classes handle RPN expression precompilation, stack allocations, and target-specific entity event compilation. For details, see [Script Compilation](#6.2).

Sources:
- [src/lib/compiler/compileData.ts:7-7]()
- [src/shared/lib/scripts/walk.ts]()

### 6.3 Asset Compilation
Before code emission, the compiler executes an asset determination pass (`determineUsedAssets`) to prune unused resources. Assets like backgrounds, tilesets, sprites, fonts, and emotes are optimized, packed, and mapped to specific VRAM banks and memory slots. For details, see [Asset Compilation](#6.3).

Sources:
- [src/lib/compiler/precompile/determineUsedAssets.ts:41-51]()
- [src/lib/compiler/compileData.ts:231-236]()

### 6.4 Build Orchestration & ROM Usage
Build execution is managed across background worker threads (`buildWorker`, `buildRunner`, `buildProject`). This layer handles incremental build manifests, parses output artifacts, and tracks memory footprints across ROM banks and WRAM. For details, see [Build Orchestration & ROM Usage](#6.4).

Sources:
- [src/lib/compiler/buildManifest.ts]()
- [src/lib/compiler/buildArtifactParsers.ts]()

### 6.5 Debugger
The built-in debugger ties compilation symbols back to the live runtime. It provides inspection over script execution stacks, active VRAM tilemaps, variable scopes, and memory usage tabs. For details, see [Debugger](#6.5).

Sources:
- [CHANGELOG.md:28-31]()

---

