<!-- source: DeepWiki mcp.deepwiki.com · repo UltraSina/androidReverse · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



`android`Reverse` is a comprehensive, on-device reverse engineering suite designed to operate entirely on Android devices without requiring a PC, ADB connection, or desktop toolchain `[README.md:9-9]()`. From initial package extraction to native binary analysis, source editing, and final APK rebuilding and signing, the entire workflow is handled on-device `[README.md:9-9]`.

The suite is structured around a multi-stage pipeline: ingestion and extraction, decoding of binary assets (`AXML` and `ARSC`), multi-engine analysis (Java decompilers and embedded `radare2`), code editing via `SoraEditor` with language server protocol (LSP) support, and final repacking via the `APKRebuilder` and `SignatureManager` `[README.md:13-72]`.

## System Pipeline Architecture

The following diagram illustrates the high-level operational pipeline from package ingestion to final signing, mapping natural language workflow phases to system components:

```mermaid
graph TD
    Ingest["Extract: .apk/.xapk/.apks"] --> Decode["Decode: AXMLPrinter & ARSC"]
    Decode --> Analyze["Analyze: CFR/Procyon/Jadx & Radare2"]
    Analyze --> Edit["Edit: SoraEditor & SmaliLSP"]
    Edit --> Rebuild["Rebuild & Sign: SignatureManager"]
```
*Sources: [README.md:49-72]() *

## Core Subsystems Overview

`androidReverse` integrates several specialized subsystems to handle complex binary formats, decompilation, and editing:

```mermaid
graph TD
    Root["androidReverse Suite"] --> Java["Java Decompilers"]
    Root --> Native["Native Binary Analysis"]
    Root --> Editors["Editing & Tooling"]
    Root --> AI["Model Context Protocol"]
    
    Java --> Engines["CFR, Procyon, JD-Core, Krakatau, Vineflower, Jadx, Jadx Fallback, Jadx IR"]
    Native --> Radare2["Embedded radare2 JNI Engine & CFG Canvas"]
    Editors --> Sora["SoraEditor & Smali/XML LSPs"]
    AI --> MCP["MCPServer for AI Clients"]
```
*Sources: [README.md:13-46](), [README.md:75-92](), [README.md:104-106]()*

- **Java Decompilation:** Offers eight selectable decompilation engines per class, including `CFR`, `Procyon`, `JD-Core`, `Krakatau`, `Vineflower`, `Jadx`, `Jadx Fallback`, and `Jadx IR` `[README.md:19-32]`.
- **Native Binary Analysis:** Powered by an embedded `radare2` JNI engine providing interactive Control Flow Graphs (CFG), call graph tracing, and multi-mode assembly/pseudo-C views `[README.md:36-45]`.
- **Editing & Tooling:** Built around `SoraEditor` with TextMate grammar pipelines, providing syntax highlighting across Java, Smali, ARM assembly, C, XML, and hex `[README.md:104-106]`. Dedicated LSPs and tools support Smali and XML editing, formatting, and navigation `[README.md:75-92]`.
- **AI Integration:** Includes a built-in Model Context Protocol (`MCP`) server allowing compatible AI clients to inspect and modify resources, AXML, the manifest, and Smali code directly within a project workspace `[README.md:13-16]`.

## Child Pages

For detailed information on platform support, setup, and end-to-end usage, refer to the following child pages:

- [Getting Started & Platform Requirements](#1.1) — Covers installation from releases, supported ABIs (`arm64-v8a`, `armeabi-v7a`), project status, legal usage notices, and upstream project credits.
- [End-to-End Workflow](#1.2) — Walks through a complete reverse engineering session from APK/XAPK/APKS ingestion through analysis, editing, and APK rebuilding/signing.

*Sources: [README.md:1-157]() *

---

