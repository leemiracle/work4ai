<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 5 DEX Processing · fetched 2026-11-16 -->

# DEX Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java)
- [gradlew.bat](gradlew.bat)

</details>



This page provides a high-level overview of DEX (Dalvik Executable) file processing in Apktool, detailing how application bytecode is disassembled into human-readable Smali files and reassembled back into binary DEX containers. 

As a PARENT page, this document outlines the architecture and workflows. For comprehensive technical details, consult the child pages:
- [Smali Decoding and Building](#5.1)
- [Concurrency and BackgroundWorker](#5.2)

## System Overview

DEX processing bridges binary Android bytecode and text-based Smali representations. During decoding, `ApkDecoder` invokes `SmaliDecoder` to extract and disassemble DEX entries [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-63](). During building, `ApkBuilder` invokes `SmaliBuilder` to compile Smali directories back into binary DEX [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-55]().

### DEX Processing System-to-Code Mapping

**Diagram: DEX Processing Architecture and Entities**

```mermaid
flowchart TD
    "ApkDecoder" --> "SmaliDecoder"
    "SmaliDecoder" --> "Baksmali"
    "ApkBuilder" --> "SmaliBuilder"
    "SmaliBuilder" --> "DexBuilder"

    subgraph "Core Classes"
        "SmaliDecoder"
        "SmaliBuilder"
        "ZipDexContainer"
        "DexBuilder"
    end

    "SmaliDecoder" -.-> "ZipDexContainer"
    "SmaliBuilder" -.-> "DexBuilder"
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-53](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-58]()

## Smali Decoding and Building

Apktool integrates the third-party `baksmali` and `smali` libraries (via `dexlib2`) to handle bytecode translation. 

- **Decoding:** `SmaliDecoder` utilizes `ZipDexContainer` to locate and unpack standard and multi-DEX files (such as `classes.dex`, `classes2.dex`) into designated `smali*` directories [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:43-115](). It configures `BaksmaliOptions` for parameter registers, locals directives, and debug information [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:126-138]().
- **Building:** `SmaliBuilder` parses `.smali` files using an ANTLR-based lexer and parser (`smaliFlexLexer`, `smaliParser`), walking the resulting AST with `smaliTreeWalker` to populate a `DexBuilder` which writes out the final DEX file [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:57-135]().

For detailed coverage of decoder/builder classes, options, multi-DEX handling, and debug injectors, see [Smali Decoding and Building](#5.1).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-150](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-136]()

## Concurrency and BackgroundWorker

To optimize performance when processing large APKs containing multiple DEX files, Apktool employs a multi-tiered concurrency model. `ApkDecoder` schedules parallel disassembly tasks across multiple DEX files using a worker queue, while `SmaliDecoder` concurrently processes classes within individual DEX files up to available processor limits [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:124-124]().

For detailed information on the `BackgroundWorker` model, job scheduling, and parallel task execution, see [Concurrency and BackgroundWorker](#5.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:123-125]()

---

