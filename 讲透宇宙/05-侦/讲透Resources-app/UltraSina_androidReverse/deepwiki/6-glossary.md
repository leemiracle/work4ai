<!-- source: DeepWiki mcp.deepwiki.com · repo UltraSina/androidReverse · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This glossary defines the core domain terms, file formats, analysis engines, tool protocols, and UI subsystems referenced throughout the `androidReverse` codebase and documentation. It establishes precise technical definitions and maps high-level feature names to their implementation domains and references within `README.md`.

Sources: [README.md:1-157]()

---

## 1. Core Binary & Packaging Formats

### AXML (Android Binary XML)
A compiled, binary-encoded version of Android XML layout and manifest files (`AndroidManifest.xml`). Unlike plain text XML, AXML replaces tag names, attribute names, and namespaces with integer pool indices to optimize parsing speed and reduce binary footprint on mobile devices. `androidReverse` features hardened reflection-backed decoding via `AXMLPrinter` to bypass obfuscation [README.md:52-53, 61].
Sources: [README.md:52-53]()

### ARSC (`resources.arsc`)
The compiled binary resource table file packaged inside Android APKs. It maps resource IDs (e.g., `0x7f040001`) to file paths, strings, styles, and primitive values across various device configurations (locales, screen densities). `androidReverse` provides deep resource table parsing, string pool navigation, and in-place resource editing [README.md:53, 60].
Sources: [README.md:53]()

### DEX (Dalvik Executable)
The compiled bytecode format executed by Android's runtime (ART / Dalvik). DEX files contain compiled Java/Kotlin classes packaged for the Android environment. In `androidReverse`, DEX bytecode is parsed, decompiled via multiple selectable engines, or navigated through Smali representations [README.md:19-33, 75-85].
Sources: [README.md:19-33]()

### Smali
The human-readable text representation of Dalvik bytecode. Smali allows developers and security analysts to view, modify, and recompile DEX bytecode instruction-by-instruction. `androidReverse` provides inline Smali editing, formatting, LSP support, jump-to-definition, and structural exploration [README.md:75-85].
Sources: [README.md:75-85]()

### JKS (Java KeyStore)
A repository of security certificates (private keys and trusted certificates) used for code signing. In `androidReverse`, the Signature Manager allows users to create, import, export, and inspect JKS keystores to sign rebuilt APKs on-device [README.md:71, 129].
Sources: [README.md:71]()

### XAPK / APKS
Bundled or split application package formats used to distribute Android apps that exceed single-APK size limits or utilize Google Play's dynamic delivery. `androidReverse` supports universal extraction of `.apk`, `.xapk`, and split `.apks` directly from device storage or installed applications [README.md:51].
Sources: [README.md:51]()

---

## Diagram: Packaging and Format Processing Pipeline

```mermaid
graph TD
    XAPK["XAPK/APKS/APK Input"] --> Ext["Universal Extraction"]
    Ext --> AXML["AXML Binary Files"]
    Ext --> ARSC["resources.arsc"]
    Ext --> DEX["DEX Bytecode"]
    
    AXML --> DecA["Reflection AXMLPrinter"]
    ARSC --> DecB["Resource Table Parser"]
    DEX --> DecC["Smali & Decompilers"]
    
    DecA --> Reb["APK Rebuilder"]
    DecB --> Reb
    DecC --> Reb
    Reb --> Sign["JKS Signature Manager"]
```
Sources: [README.md:51-54, 70-71]()

---

## 2. Analysis & Decompilation Engines

### Krakatau
A Java bytecode-level decompiler and assembler engine integrated as one of the eight selectable Java decompilers. Krakatau excels at strict bytecode accuracy and handling complex or non-standard control flows [README.md:28, 157].
Sources: [README.md:28, 157]()

### Vineflower
An advanced modern fork of the Fernflower decompiler. Integrated into `androidReverse` as a per-class selectable Java decompiler, Vineflower is recognized for robust control flow recovery and clean lambda/generics translation [README.md:29, 157].
Sources: [README.md:29, 157]()

### Jadx IR (Intermediate Representation)
The raw intermediate representation view exposed by the Jadx decompiler engine. It provides analysts with a lower-level view of Jadx's SSA (Static Single Assignment) form prior to final high-level Java code generation [README.md:32].
Sources: [README.md:32]()

### Unflutter
An integrated analysis helper targeting Flutter applications. Unflutter parses Dart AOT (Ahead-Of-Time) compiled binaries to recover function names, symbol tables, and structural metadata from stripped Flutter applications [README.md:99].
Sources: [README.md:99]()

### il2cpp
Unity's Intermediate Language to C++ compilation technology. `androidReverse` includes native `il2cpp` metadata parsing and function recovery to reconstruct class structures, method signatures, and string tables from Unity-based Android games [README.md:100].
Sources: [README.md:100]()

### radare2
An open-source portable native binary analysis framework embedded into `androidReverse` via JNI. It powers low-level architectural inspection, disassembly, hex editing, and control flow graph generation for native libraries (`.so`) [README.md:38-46, 156].
Sources: [README.md:38-46, 156]()

### Pseudo-C
A human-readable C-like representation of native assembly generated by decompilers such as `radare2`. It abstracts raw CPU registers and jump instructions into structured loops, conditionals, and assignments [README.md:42].
Sources: [README.md:42]()

### CFG (Control Flow Graph)
A directed graph representation of all paths traversed through a program during its execution, rendered as an interactive draggable node canvas with pinch-to-zoom capabilities built on Compose Canvas within the native analysis suite [README.md:40].
Sources: [README.md:40]()

### xref (Cross-references)
Pointers indicating where specific functions, methods, global variables, or fields are referenced across a codebase. `androidReverse` provides depth-adjustable xref tracing for both Java/Smali and native binaries [README.md:41].
Sources: [README.md:41]()

---

## Diagram: Natural Language Space to Code Entity Space (Analysis Subsystem)

```mermaid
graph TD
    NLP1[""Java Decompilation Selector""] --> Code1[""CfrEngine, ProcyonEngine, KrakatauEngine, VineflowerEngine, JadxEngine""]
    NLP2[""Native Binary Analysis""] --> Code2[""Radare2JniInterface, CfgCanvasView, CallGraphTracer""]
    NLP3[""Cross-Platform Support""] --> Code3[""UnflutterParser, Il2cppMetadataDecoder""]
    
    subicon1[""UI Action Layer""]
    subicon2[""Core Execution Layer""]
    
    NLP1 -.-> subicon1
    Code1 -.-> subicon2
```
Sources: [README.md:19-46, 97-100]()

---

## 3. Editor, Grammar & Protocol Architecture

### Sora Editor
The high-performance mobile code editor component integrated into `androidReverse`. It supports rich line numbering, selection handles, extended viewports, and custom rendering pipelines [README.md:106, 155].
Sources: [README.md:106, 155]()

### TextMate Grammar
A declarative text-pattern definition standard (using Oniguruma regular expressions) utilized by Sora Editor to drive syntax highlighting rules. `androidReverse` implements TextMate grammar pipelines for Java, Smali, ARM assembly, C, XML, and hex views [README.md:106].
Sources: [README.md:106]()

### LSP (Language Server Protocol)
A standardized protocol decoupling language analysis features (such as auto-formatters, diagnostics, and jump-to-definition) from the text editor interface. `androidReverse` implements dedicated LSP integrations for both Smali and XML files [README.md:77, 90].
Sources: [README.md:77, 90]()

### JNI (Java Native Interface)
The programming framework that enables Java code running in the Android Runtime (ART) to interact with native applications and libraries written in C/C++. `androidReverse` uses JNI to embed and interface directly with the high-performance `radare2` binary analysis engine [README.md:38].
Sources: [README.md:38]()

### MCP (Model Context Protocol)
An open protocol enabling AI models to securely connect to data sources and developer tools. `androidReverse` includes a built-in MCP server that allows compatible AI clients to inspect and edit resources, AXML, manifests, and Smali files directly within an active project workspace [README.md:13-16].
Sources: [README.md:13-16]()

---

## 4. Navigation & Search Utilities

### Deep Memory Search
A high-performance pattern matching engine capable of executing simultaneous regular expression searches across Smali instructions, XML documents, class names, and native binary signatures within an app project [README.md:127].
Sources: [README.md:127]()

### Class Structure Compass
An on-screen navigation tool designed for large classes. It provides instant filtering and jump-to-definition capabilities for individual methods and fields within complex Smali or decompiled classes [README.md:83].
Sources: [README.md:83]()

### Display P3 / EXIF
Advanced color space and image metadata standards associated with the high-fidelity UI assets, professional image editor outputs, and screenshot captures documented across the repository [README.md:64].
Sources: [README.md:64]()

---

## Diagram: Natural Language Space to Code Entity Space (Utilities & Storage)

```mermaid
graph TD
    TermA[""Deep Memory Search""] --> EntityA[""RegexSearchEngine, SmaliQueryMatcher, NativePatternScanner""]
    TermB[""Class Structure Compass""] --> EntityB[""ClassCompassView, MemberFilterAdapter, MethodIndexTree""]
    TermC[""Global Notebook""] --> EntityC[""PersistentNotesRepository, OffsetTrackerDatabase""]
    TermD[""Data Converter""] --> EntityD[""Base64Transformer, XorCipherUtility, ColorHexPreviewer""]
```
Sources: [README.md:117-128]()