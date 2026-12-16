<!-- source: DeepWiki mcp.deepwiki.com · repo UltraSina/androidReverse · page 3 Analysis Engines · fetched 2026-11-16 -->

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The analysis layer of `androidReverse` provides the core intelligence for inspecting compiled application binaries. It bridges raw DEX bytecodes, native ELF libraries, and cross-platform runtime containers (such as Flutter AOT and Unity il2cpp) into structured, human-readable representations. This layer encompasses eight interchangeable Java decompilation engines, an embedded native `radare2` JNI analysis engine, and specialized runtime parsers for non-standard application frameworks.

```mermaid
graph TD
    UserSelection["User Decompiler Selection"] --> JavaLayer["JavaDecompilationLayer"]
    JavaLayer --> CFR["CFRDecompilerEngine"]
    JavaLayer --> Procyon["ProcyonEngine"]
    JavaLayer --> Jadx["JadxEngine"]
    JavaLayer --> Vineflower["VineflowerEngine"]
    NativeInput["Native Binary (.so)"] --> Radare["Radare2JniEngine"]
    CrossInput["Cross-Platform Container"] --> Parser["CrossPlatformParser"]
    Parser --> Unflutter["UnflutterDartParser"]
    Parser --> Il2Cpp["UnityIl2cppParser"]
```
*Sources: README.md:19-46, README.md:97-101*

---

## 3.1. Java Decompilation Engines

`androidReverse` supports eight distinct Java decompilation engines that can be selected per-class on-the-fly with a single tap [README.md:19-21](). This flexibility allows analysts to bypass obfuscation techniques or parser limitations inherent to any single decompiler. The engines include modern decompilers like CFR and Vineflower, specialized bytecode tools like Krakatau and Procyon, lightweight parsers like JD-Core, and the primary `Jadx` ecosystem with its built-in fallback mechanisms and raw intermediate representation (`IR`) view [README.md:23-32]().

For a detailed breakdown of trade-offs, per-class selection mechanics, and automatic fallback behavior, see [Java Decompilation Engines](#3.1).

```mermaid
graph LR
    ClassNode["Java Class Bytecode"] --> EngineSelector["Per-Class Engine Selector"]
    EngineSelector --> CFR["CFR Decompiler"]
    EngineSelector --> Procyon["Procyon Decompiler"]
    EngineSelector --> JDCore["JD-Core Decompiler"]
    EngineSelector --> Krakatau["Krakatau Decompiler"]
    EngineSelector --> Vineflower["Vineflower Decompiler"]
    EngineSelector --> Jadx["Jadx Primary Engine"]
    EngineSelector --> JadxFallback["Jadx Fallback"]
    EngineSelector --> JadxIR["Jadx IR View"]
```
*Sources: README.md:19-33*

---

## 3.2. Native Binary Analysis (Radare2)

For native libraries (`.so`), `androidReverse` embeds a `radare2` engine accessed via JNI [README.md:36-38](). This embedded engine powers interactive Control Flow Graphs (CFG) rendered on a Compose canvas with pinch-to-zoom capabilities, depth-adjustable call graphs, cross-reference (`xref`) tracing for functions and data references, and a multi-mode output switcher supporting Pseudo-C decompilation, raw assembly, and hex inspection [README.md:40-44](). Analysts can also inspect memory blocks, view binary metadata, and annotate functions and comments directly on-device [README.md:43-45]().

For detailed usage of the CFG canvas, block inspector, and symbol renaming workflows, see [Native Binary Analysis (Radare2)](#3.2).

```mermaid
graph TD
    NativeSo["Native Library .so"] --> RadareEngine["Radare2JniEngine"]
    RadareEngine --> CFG["ComposeCanvasCFG"]
    RadareEngine --> CallGraph["CallGraphAndXrefTracer"]
    RadareEngine --> OutputModes["MultiModeOutput"]
    OutputModes --> PseudoC["PseudoCDecompilation"]
    OutputModes --> RawAsm["RawAssembly"]
    OutputModes --> HexDump["HexDumpInspection"]
```
*Sources: README.md:36-46*

---

## 3.3. Cross-Platform App Support

Modern Android applications frequently transcend standard Java/Kotlin or NDK development. `androidReverse` includes specialized runtime parsers to deconstruct cross-platform frameworks [README.md:97-101](). Specifically, it integrates `Unflutter` for parsing Dart AOT compiled binaries within Flutter applications, and metadata parsers for `Unity` il2cpp applications to recover function names, signatures, and structural metadata [README.md:99-100]().

For technical details regarding Dart AOT symbol extraction and Unity `global-metadata.dat` parsing, see [Cross-Platform App Support](#3.3).

```mermaid
graph TD
    AppBundle["App Bundle Container"] --> FrameworkDetector["Framework Detector"]
    FrameworkDetector --> FlutterApp["Flutter Application"]
    FrameworkDetector --> UnityApp["Unity Application"]
    FlutterApp --> UnflutterParser["UnflutterDartAotParser"]
    UnityApp --> Il2cppParser["UnityIl2cppMetadataParser"]
```
*Sources: README.md:97-101*

---

