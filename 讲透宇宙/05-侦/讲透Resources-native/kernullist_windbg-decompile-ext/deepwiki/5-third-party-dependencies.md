<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · page 5 Third-Party Dependencies · fetched 2026-11-16 -->

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/dbgeng/inc/dbgeng.h](third_party/dbgeng/inc/dbgeng.h)
- [third_party/zydis/README.md](third_party/zydis/README.md)

</details>



## Purpose and Scope

The `windbg-decompile-ext` extension vendors its external dependencies directly into the repository under the `third_party/` directory. This ensures a fully self-contained, reproducible build pipeline without requiring developers to pre-install external SDKs, Driver Development Kits (WDK), or separate disassembler packages. 

This page provides a high-level overview of the vendored third-party trees and their roles within the extension. For deep technical details, build configurations, and API usages, refer to the child pages:
- [Vendored DbgEng SDK](#5.1)
- [Zydis Disassembler](#5.2) (including [Zycore Support Library](#5.2.1))

```mermaid
title "Third-Party Dependency Architecture"
graph TD
    subcode["windbg-decompile-ext Codebase"]
    subtp["third_party Directory"]

    subcode --> |"Includes Headers"| subtp
    subtp --> DbgEng["third_party/dbgeng"]
    subtp --> Zydis["third_party/zydis"]
    
    DbgEng --> DbgHeaders["dbgeng.h & dbghelp.h"]
    Zydis --> ZydisEngine["Zydis Disassembly Engine"]
    Zydis --> ZycoreLib["Zycore Support Library"]
```

Sources: `third_party/dbgeng/inc/dbgeng.h`, `third_party/zydis/README.md`

---

## 5.1. Vendored DbgEng SDK

The `third_party/dbgeng` directory contains the required Microsoft Debugger Engine header files and import libraries. Vendoring these headers allows the extension to compile against modern DbgEng and DbgModel interfaces (`IDebugClient`, `IDebugControl`, `IDebugSymbols3`) across various build machine configurations without relying on a pre-installed Windows SDK or WDK version.

The core interface definitions such as `IDebugClient`, `IDebugControl`, and related COM-like structures are declared in `third_party/dbgeng/inc/dbgeng.h` [third_party/dbgeng/inc/dbgeng.h:1-147](). 

For full details on the specific header layout, import libraries, and how the extension initializes these COM interfaces, see [Vendored DbgEng SDK](#5.1).

Sources: `third_party/dbgeng/inc/dbgeng.h`

---

## 5.2. Zydis Disassembler

The `third_party/zydis` directory houses version 4.1.1 of the Zydis x86/x86-64 disassembler library. Zydis is chosen for its high performance, thread-safe design, complete absence of dynamic memory allocation (`malloc`), and lack of external dependencies (not even `libc`) [third_party/zydis/README.md:20-32]().

The extension uses Zydis to decode raw machine code bytes fetched from target memory into structured instruction representations, feeding the analysis pipeline (`decomp_shared`).

```mermaid
title "Disassembly and Debugger Integration Flow"
graph TD
    Ext["extension.cpp"] --> |"Reads Memory"| DataSpaces["IDebugDataSpaces"]
    Ext --> |"Decodes Buffer"| ZydisDecode["ZydisDecoderDecodeBuffer"]
    ZydisDecode --> ZydisRepo["third_party/zydis"]
    Ext --> |"Resolves Symbols"| Symbols["IDebugSymbols3"]
    Symbols --> DbgEngRepo["third_party/dbgeng/inc/dbgeng.h"]
```

For details on Zydis build options, include/src layout, and integration specifics, see [Zydis Disassembler](#5.2) and its foundational support module [Zycore Support Library](#5.2.1).

Sources: `third_party/zydis/README.md`

---

