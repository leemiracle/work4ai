<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · page 5 Input Plugins · fetched 2026-11-16 -->

# Input Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/build.gradle](jadx-with-jadxecute/build.gradle)

</details>



## Purpose and Scope

This page provides a high-level overview of the `jadx-plugins` subsystem in JADXecute. The plugin architecture enables modular ingestion of various file formats and extensibility of the decompilation pipeline. Rather than hardcoding support for formats like DEX, Java bytecode, smali, or raw files directly into `jadx-core`, JADX delegates input loading and parsing to pluggable modules.

This is a parent page. For deep technical details, refer to the child pages:
- [Plugin API (jadx-plugins-api)](#5.1) — Covers `JadxPlugin` and `JadxPluginInfo` contracts, code-input interfaces such as `ICodeLoader` and `ICodeReader`, and core discovery mechanisms.
- [Format Loaders: dex, java, smali, raung](#5.2) — Covers individual format loaders (`jadx-dex-input`, `jadx-java-input`, `jadx-java-convert`, `jadx-smali-input`, and `jadx-raung-input`) and how they transform raw inputs into class data.

Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

## Architecture Overview

The `jadx-plugins` subsystem decouples the core decompiler engine from format-specific parsers. During startup, JADX discovers available plugins via service loaders or explicit registration, allowing them to intercept input streams, inspect file headers, and supply class data to `jadx-core`.

```mermaid
graph TD
    sub-title["Input Plugin Architecture Overview"]
    CLI_GUI["JadxDecompiler / Frontends"] --> Core["jadx-core Decompiler Engine"]
    Core --> PluginMgr["Plugin Manager & Discovery"]
    PluginMgr --> PluginAPI["jadx-plugins-api (ICodeLoader, JadxPlugin)"]
    PluginAPI --> FormatLoaders["Format Loaders (jadx-dex-input, jadx-smali-input, etc.)"]
    FormatLoaders --> ClassData["Parsed Class Data"]
```
Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

## 5.1 Plugin API (`jadx-plugins-api`)

The Plugin API defines the contract that all input plugins and extensions must implement to integrate with JADX. It establishes standard interfaces for metadata description (`JadxPluginInfo`), lifecycle management (`JadxPlugin`), and input reading (`ICodeLoader`, `ICodeReader`).

For complete details on interface definitions, plugin loading lifecycles, and core integration routines, see [Plugin API (jadx-plugins-api)](#5.1).

Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

## 5.2 Format Loaders (`dex`, `java`, `smali`, `raung`)

Format loaders are concrete implementations of the Plugin API that handle specific binary or text representations of code. JADXecute includes specialized modules such as `jadx-dex-input`, `jadx-java-input`, `jadx-java-convert`, `jadx-smali-input`, and `jadx-raung-input`. Each loader is responsible for consuming target file formats and normalizing them into structures consumable by the decompilation visitor pipeline.

For detailed breakdowns of what each format loader consumes, parses, and produces, see [Format Loaders: dex, java, smali, raung](#5.2).

Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

