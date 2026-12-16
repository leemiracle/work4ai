<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 3 Unpacker · fetched 2026-11-16 -->

# Unpacker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/driver/unpack/merge.rs](crates/core/src/driver/unpack/merge.rs)
- [crates/core/src/driver/unpack/mod.rs](crates/core/src/driver/unpack/mod.rs)
- [crates/core/src/driver/unpack/scope_split.rs](crates/core/src/driver/unpack/scope_split.rs)
- [crates/core/src/driver/unpack/tests.rs](crates/core/src/driver/unpack/tests.rs)
- [crates/core/src/unpacker/browserify.rs](crates/core/src/unpacker/browserify.rs)
- [crates/core/src/unpacker/mod.rs](crates/core/src/unpacker/mod.rs)
- [crates/core/src/unpacker/webpack4.rs](crates/core/src/unpacker/webpack4.rs)
- [crates/core/src/unpacker/webpack5.rs](crates/core/src/unpacker/webpack5.rs)
- [crates/core/src/unpacker/webpack_common.rs](crates/core/src/unpacker/webpack_common.rs)
- [crates/core/tests/cocos_creator_unpack.rs](crates/core/tests/cocos_creator_unpack.rs)
- [crates/core/tests/multi_file_unpack.rs](crates/core/tests/multi_file_unpack.rs)
- [crates/core/tests/webpack5_array_modules_unpack.rs](crates/core/tests/webpack5_array_modules_unpack.rs)
- [crates/core/tests/webpack5_inline_entry_unpack.rs](crates/core/tests/webpack5_inline_entry_unpack.rs)
- [crates/core/tests/webpack5_no_iife_unpack.rs](crates/core/tests/webpack5_no_iife_unpack.rs)

</details>



The Unpacker subsystem is responsible for decomposing minified or bundled JavaScript assets back into individual module files with their original dependencies, scopes, and provenance. Implemented within the `wakaru-core` Rust crate (`crates/core/src/unpacker/`), the unpacker detects bundle formats, extracts factory closures, normalizes runtime boilerplate, and interfaces with the multi-module fact system.

For deep-dive details, refer to the child pages:
- [Webpack and Browserify Unpackers](#3.1)
- [esbuild and Scope-Hoisted Bundles](#3.2)
- [Other Bundle Formats](#3.3)
- [Multi-Module Pipeline and the Fact System](#3.4)

## Purpose and Scope

The unpacker handles structural bundle analysis by performing format detection, parsing container tables, normalizing bundler-specific helper functions (such as `require` wrappers and export definitions), and producing structured model representations (`UnpackResult` and `UnpackedModule`) [crates/core/src/unpacker/mod.rs:74-103]().

```mermaid
graph TD
    Input["BundledSourceCode"]
    Prepare["try_prepare_source()"]
    Detect["FormatDetector"]
    
    Wp5["webpack5::try_prepare_source()"]
    Wp4["webpack4::detect_from_module_prepared()"]
    Browserify["browserify::detect_from_module_prepared()"]
    Esbuild["esbuild::detect_and_extract()"]
    
    Result["UnpackResult"]
    Modules["Vec<UnpackedModule>"]
    
    Input --> Prepare
    Prepare --> Detect
    Detect --> Wp5
    Detect --> Wp4
    Detect --> Browserify
    Detect --> Esbuild
    
    Wp5 --> Result
    Wp4 --> Result
    Browserify --> Result
    Esbuild --> Result
    Result --> Modules
```
**Unpacker Pipeline Overview**
Sources: [crates/core/src/unpacker/mod.rs:74-103](), [crates/core/src/unpacker/webpack5.rs:41-92](), [crates/core/src/unpacker/browserify.rs:70-76]()

## Data Models: UnpackResult and UnpackedModule

Extracted assets are represented via the `UnpackedModule` model, which captures identifiers, entry flags, source text, source ranges, and generated source maps [crates/core/src/unpacker/mod.rs:74-103]().

```mermaid
graph LR
    Model["UnpackResult"] --> ModList["Vec<UnpackedModule>"]
    ModList --> Mod["UnpackedModule"]
    Mod --> Id["id: String"]
    Mod --> IsEntry["is_entry: bool"]
    Mod --> Code["code: String"]
    Mod --> Provenance["source_ranges: Vec<(u32, u32)>"]
    Mod --> Smap["generated_source_map: Vec<GeneratedSourceMapPoint>"]
```
**UnpackedModule Data Model**
Sources: [crates/core/src/unpacker/mod.rs:74-103]()

- `id`: Unique module identifier within the bundle (numeric or string path).
- `code`: Emitted module-level code string.
- `source_ranges`: Provenance byte ranges linking emitted code back to the original bundle input.
- `generated_source_map`: Precise point mappings for generating compound source maps.

Sources: [crates/core/src/unpacker/mod.rs:74-103]()

## Per-Bundler Detectors and Formats

Wakaru incorporates specialized detectors for major packaging tools:

- **Webpack (4 & 5)**: Handles sparse module arrays, object dictionaries, JSONP chunk push wrappers (`self.webpackChunk...`), and runtime helpers (`require.r`, `require.d`) [crates/core/src/unpacker/webpack4.rs:54-80](), [crates/core/src/unpacker/webpack5.rs:41-92](). For details, see [Webpack and Browserify Unpackers](#3.1).
- **Browserify & Cocos Creator**: Processes numeric tables and window-attached module scope tables [crates/core/src/unpacker/browserify.rs:50-76](). For details, see [Webpack and Browserify Unpackers](#3.1).
- **esbuild & Scope-Hoisted Bundles**: Identifies factory functions (`__esm`, `__commonJS`), lazy import patterns, and unrolls union-find scope clusters [crates/core/src/unpacker/esbuild.rs](). For details, see [esbuild and Scope-Hoisted Bundles](#3.2).
- **Other Formats**: Supports SystemJS, AMD/UMD wrappers, Metro, Turbopack, Closure, Bun single-file executables, and Google Tag Manager containers [crates/core/src/unpacker/mod.rs:1-17](). For details, see [Other Bundle Formats](#3.3).

Sources: [crates/core/src/unpacker/mod.rs:1-17](), [crates/core/src/unpacker/webpack4.rs:54-80](), [crates/core/src/unpacker/webpack5.rs:41-92](), [crates/core/src/unpacker/browserify.rs:50-76]()

## Multi-Module Pipeline

When multiple chunks or cross-bundle references are present, Wakaru delegates to a two-phase multi-module pipeline (`unpack_multi_module_with_plan`), managing `ModuleFacts`, barrier interfaces, dead module elimination, and filename recovery [crates/core/src/driver/unpack/mod.rs:48]() [crates/core/src/driver/unpack/merge.rs:1-10](). For details, see [Multi-Module Pipeline and the Fact System](#3.4).

Sources: [crates/core/src/driver/unpack/mod.rs:48](), [crates/core/src/driver/unpack/merge.rs:1-10]()

---

