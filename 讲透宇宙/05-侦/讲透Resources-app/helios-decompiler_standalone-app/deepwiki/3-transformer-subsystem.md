<!-- source: DeepWiki mcp.deepwiki.com · repo helios-decompiler/standalone-app · page 3 Transformer Subsystem · fetched 2026-11-16 -->

# Transformer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/Transformer.java](src/main/java/com/heliosdecompiler/helios/transformers/Transformer.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java](src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java)

</details>



The transformer subsystem is responsible for coordinating external bytecode analysis and transformation tools—including decompilers, disassembler pipelines, assemblers, compilers, and format converters—and binding them to the Helios controller and GUI layers. 

For detailed technical implementations, refer to the child pages:
- [Transformer Controller Framework](#3.1)
- [Decompilers](#3.2)
- [Disassemblers & Assemblers](#3.3)
- [Android & Native Tooling](#3.4)

---

## Architecture Overview

The subsystem relies on `TransformerController` to register and maintain maps of available transformer classes categorized by `TransformerType` [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54] [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-27]. Individual controller wrappers inherit from `BaseTransformerController`, which manages persistent tool settings via Apache Commons Configuration [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110].

Title: Transformer Controller Hierarchy
```mermaid
graph TD
    TC["TransformerController"] --> TT["TransformerType"]
    TT --> |"DECOMPILER"| DTC["DecompilerController"]
    TT --> |"DISASSEMBLER"| DSC["DisassemblerController"]
    DTC --> CFR["CFRDecompilerController"]
    DTC --> FF["FernflowerDecompilerController"]
    DTC --> KDC["KrakatauDecompilerController"]
    DTC --> PDC["ProcyonDecompilerController"]
    DSC --> JDC["JavapDisassemblerController"]
    DSC --> KDSC["KrakatauDisassemblerController"]
    DSC --> PDSC["ProcyonDisassemblerController"]
```
Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`, `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-27`

---

## 3.1. Transformer Controller Framework

The transformer controller framework provides the abstract foundation for interacting with external translation tools. `BaseTransformerController` handles configuration serialization, default setting initialization, and validation hooks [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110]. 

For details, see [Transformer Controller Framework](#3.1).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110`

---

## 3.2. Decompilers

Decompilers translate Java bytecode back into readable high-level Java source code. Helios integrates multiple engines (CFR, Fernflower, Procyon, and Krakatau) wrapped by `DecompilerController` subclasses that expose configurable decompiler-specific options to the settings subsystem.

For details, see [Decompilers](#3.2).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`

---

## 3.3. Disassemblers & Assemblers

Disassemblers and assemblers operate on low-level instructions, converting between bytecode and human-readable text representations. The subsystem also incorporates compilers such as `JavaCompiler` which uses internal javac tooling to compile source code strings into class byte arrays [src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java:28-80].

Title: Compiler Pipeline Flow
```mermaid
graph LR
    JC["JavaCompiler.compile()"] --> TMP["Files.createTempDirectory('javac')"]
    TMP --> WR["FileUtils.write()"]
    WR --> COM["com.sun.tools.javac.main.Main"]
    COM --> RES["FileUtils.readFileToByteArray()"]
```
Sources: `src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java:28-80`, `src/main/java/com/heliosdecompiler/helios/transformers/Transformer.java:31-151`

For details, see [Disassemblers & Assemblers](#3.3).

Sources: `src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java:28-80`, `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java:6-20`

---

## 3.4. Android & Native Tooling

Android and native tooling integration handles non-standard bytecode formats such as DEX files, ARSC resources, and APK packages. This layer integrates Enjarify via an embedded Python runtime, APKTool for resource decoding, and external tool dependencies like `dex2jar` and `dx`.

For details, see [Android & Native Tooling](#3.4).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`

---

