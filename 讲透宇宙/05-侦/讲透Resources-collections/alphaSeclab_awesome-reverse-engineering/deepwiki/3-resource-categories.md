<!-- source: DeepWiki mcp.deepwiki.com · repo alphaSeclab/awesome-reverse-engineering · page 3 Resource Categories · fetched 2026-11-16 -->

# Resource Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [Readme_en.md](Readme_en.md)
- [history/ReverseEngineering_20191223120344.json](history/ReverseEngineering_20191223120344.json)
- [history/ReverseEngineering_20191231135612.json](history/ReverseEngineering_20191231135612.json)

</details>



This page describes the subject taxonomy of the `alphaSeclab/awesome-reverse-engineering` collection: what top-level topic areas are covered, how each is subdivided, and approximate resource counts. It is a map of the collection's contents, not a guide to navigating the files themselves (see page [2](#2) for that) or to the physical file layout (see page [4](#4)).

For detailed breakdowns of specific areas, see:
- [Windows Resources](#3.1) — PE, DLL, DLL Injection, DLL Hijack, UAC, ETW, Sysmon, AppLocker, and more
- [IDA Pro Plugins and Scripts](#3.2) — FLIRT signatures, struct/class recovery, decompilers, deobfuscation, collaborative RE, and interop

---

## Taxonomy Overview

The collection is organized into a two-level hierarchy. Top-level sections group resources by platform or tool. Sub-sections divide each top-level group into specific technologies or functional themes. Each sub-section holds a `tool_list` and/or `post_list` (articles/videos).

This hierarchy is reflected literally in the JSON data schema under the `top_sec_dict` key — see [history/ReverseEngineering_20191231135612.json:5-8]() for the structure.

**Top-level categories and their sub-sections:**

| Top-Level Category | Key Sub-Sections | Approx. Tools | Approx. Articles |
|---|---|---|---|
| Windows | PE, DLL, DLL Injection, DLL Hijack, UAC, Sysmon, ETW, AppLocker, Process Injection, Code Injection, .NET, Kernel/Driver | 600+ | 1000+ |
| Linux | ELF, general tools | 150+ | 100+ |
| Apple / iOS | Mach-O, Jailbreak, LLDB, XCode | 450+ | 100+ |
| Android | Xposed, Pack/Unpack, HOOK, Emulator, Malware, Obfuscate, HotFix | 600+ | — |
| IDA Pro | Plugins & Scripts (30+ sub-categories), Articles | 400+ | 300+ |
| Ghidra | Plugins & Scripts, Articles | 50+ | 60+ |
| x64dbg | Plugins & Scripts, Articles | 60+ | 20+ |
| OllyDbg | Plugins & Scripts, Articles | 13+ | 122 |
| WinDBG | Plugins & Scripts, Articles | 67+ | 155 |
| Radare2 | Plugins & Scripts, GUI/Cutter, Articles | 80+ | 170+ |
| Cuckoo Sandbox | Tools, Articles | 40 | 62 |
| BinaryNinja | Plugins & Scripts, Articles | 60+ | 12 |
| DBI (Dynamic Binary Instrumentation) | DynamoRIO, IntelPin, Frida, QBDI | 130+ | 115+ |
| Other | angr, BAP, BinNavi, Decompiler, Disassemble, GDB, Debug, Monitor | 600+ | 100+ |

Sources: [Readme_en.md:33-347](), [Readme.md:33-348](), [history/ReverseEngineering_20191231135612.json:5-20]()

---

## Structural Diagram: Top-Level Taxonomy

**Diagram: Top-Level Category Hierarchy (as encoded in `top_sec_dict`)**

```mermaid
graph TD
    ROOT["top_sec_dict\n(root key in JSON)"]

    ROOT --> WIN["Windows"]
    ROOT --> LIN["Linux"]
    ROOT --> APPLE["Apple / iOS / iXxx"]
    ROOT --> ANDROID["Android"]
    ROOT --> IDA["IDA Pro"]
    ROOT --> GHIDRA["Ghidra"]
    ROOT --> X64["x64dbg"]
    ROOT --> OLLY["OllyDbg"]
    ROOT --> WINDBG["WinDBG"]
    ROOT --> R2["Radare2"]
    ROOT --> CUCKOO["Cuckoo Sandbox"]
    ROOT --> BINJA["BinaryNinja"]
    ROOT --> DBI["DBI"]
    ROOT --> OTHER["Other"]
```

Sources: [history/ReverseEngineering_20191231135612.json:5-8](), [history/ReverseEngineering_20191223120344.json:5-8]()

---

## Windows

The Windows section is the most deeply subdivided. It breaks down by executable format (PE), shared library format (DLL), and a series of Windows security technologies.

**Diagram: Windows Sub-Category Breakdown**

```mermaid
graph TD
    WIN["Windows"]

    WIN --> PE["PE\n(Portable Executable)\n68 tools · 324 articles"]
    WIN --> DLL["DLL"]
    WIN --> UAC["UAC Bypass\n29 tools · 123 articles"]
    WIN --> SYSMON["Sysmon\n12 tools · 131 articles"]
    WIN --> ETW["ETW\n35 tools · 64 articles"]
    WIN --> APPLOCKER["AppLocker\n11 tools · 93 articles"]
    WIN --> WINTOOLS["Windows Tools\n(misc)"]
    WIN --> WINARTICLES["Windows Articles\n(misc)"]

    DLL --> DLLINJ["DLL Injection\n67 tools · 70 articles"]
    DLL --> DLLHIJACK["DLL Hijack\n18 tools · 60 articles"]
    DLL --> DLLNEW["DLL: Recently Added\n107 tools · 16 articles"]

    WINTOOLS --> PROCINJ["Process Injection"]
    WINTOOLS --> CODEINJ["Code Injection"]
    WINTOOLS --> DOTNET[".NET\n10 tools"]
    WINTOOLS --> KERNEL["Kernel and Driver\n8 tools"]
    WINTOOLS --> VT["VT / Hypervisor\n6 tools"]
    WINTOOLS --> SYSCALL["System Calls\n4 tools"]
    WINTOOLS --> MEMMOD["Memory Module"]

    WINARTICLES --> DEP["DEP\n68 articles"]
    WINARTICLES --> PROCMON["Procmon\n5 articles"]
```

Sources: [Readme_en.md:33-75](), [Readme.md:33-76]()

---

## Linux

The Linux section is smaller than Windows. It centers on ELF (Executable and Linkable Format) files, with separate tool and article lists.

| Sub-Section | Tools | Articles |
|---|---|---|
| ELF | 59 | 102 |
| General Tools (recently added) | 99 | — |
| General Articles | — | unlisted |

Sources: [Readme_en.md:76-83](), [Readme.md:77-84]()

---

## Apple / iOS / iXxx

This section covers macOS and iOS reverse engineering. It is organized by both file format (Mach-O) and toolchain (LLDB, XCode).

| Sub-Section | Tools | Articles |
|---|---|---|
| Mach-O | 28 | 24 |
| Jailbreak | 96 | 14 |
| LLDB | 11 | 17 |
| XCode | 18 | 49 |
| General Tools (recently added) | 319 | — |

Sources: [Readme_en.md:84-100](), [Readme.md:85-101]()

---

## Android

The Android section is tool-heavy with many functional sub-categories. Articles are sparse.

| Sub-Section | Tools |
|---|---|
| Recently Added | 183 + 319 |
| Xposed | 30 |
| Pack / Unpack | 19 |
| Malware | 34 |
| HOOK | 12 |
| Emulator | 9 |
| Reverse Engineering | 15 |
| Debug | 11 |
| Obfuscate | 5 |
| IDA (Android-specific) | 6 |
| HotFix | 4 |

Sources: [Readme_en.md:101-118](), [Readme.md:102-119]()

---

## IDA Pro

IDA Pro is the most finely sub-divided section in the entire collection. It contains two major branches: **Plugins & Scripts** (organized into 30+ functional categories) and **Articles** (organized into series, tutorials, and practice write-ups).

**Diagram: IDA Pro Plugin Sub-Categories mapped to `sub_sec_dict` keys**

```mermaid
graph TD
    IDA["IDA Pro\n(top_sec_dict key: IDA)"]

    IDA --> PLUGINS["Plugins and Scripts\nsub_sec_dict: 插件&&脚本"]
    IDA --> ARTICLES["Articles\nsub_sec_dict: 文章"]

    PLUGINS --> STRUCT["Structure and Class Recovery\ntool_list: hexrayspytools · virtuailor · bincat"]
    PLUGINS --> FLIRT["FLIRT Signatures and Diff\ntool_list: diaphora · karta · flirtdb · sig-database"]
    PLUGINS --> COLLAB["Collaborative RE\ntool_list: idarling · yaco"]
    PLUGINS --> DBGSYNC["Debugger Sync\ntool_list: ret-sync · labeless"]
    PLUGINS --> INTEROP["Interop With Other Tools\n(Ghidra · BinNavi · BinaryNinja · Radare2 · Frida · IntelPin)"]
    PLUGINS --> DECOMPILE["Decompiler and AST\ntool_list: snowman · retdec-idaplugin"]
    PLUGINS --> DEOBF["Deobfuscation\ntool_list: flare-floss · hexraysdeob"]
    PLUGINS --> DYNDATA["Debug and Dynamic Data\ntool_list: lighthouse · virtuailor · die"]
    PLUGINS --> EMUL["Emulator Integration\ntool_list: uemu · sk3wldbg · flare-emu"]
    PLUGINS --> TARGETS["Specific Targets\n(GoLang · WinDriver · Loader/Processor · PS3/PS4 · PDB · SWF)"]
    PLUGINS --> IDAPY["IDAPython\ntool_list: idapython/src · sark · idapython-cheatsheet"]
    PLUGINS --> MICRO["Microcode\ntool_list: hexraysdeob"]
    PLUGINS --> PATCH["Patch\ntool_list: keypatch"]
    PLUGINS --> TAINT["Taint Analysis and Symbolic Execution\ntool_list: bincat"]
    PLUGINS --> UNCATEGORIZED["Uncategorized\ntool_list: flare-ida · devttys0/ida · aa-tools"]

    ARTICLES --> SERIES["Tutorial Series\n(IDA From Scratch · Reversing C · IDAPython)"]
    ARTICLES --> PRACTICE["RE Practice\n(Malware Analysis · Vuln Analysis)"]
    ARTICLES --> TIPSTRICKS["Tips and Tricks"]
```

For a full breakdown of IDA Pro categories, see [IDA Pro Plugins and Scripts](#3.2).

Sources: [Readme_en.md:119-224](), [Readme.md:120-225](), [history/ReverseEngineering_20191223120344.json:6-796]()

---

## Other Major Tool Sections

### Ghidra

Ghidra plugins are organized by target (Loaders/Processors, Xbox), interoperability (with IDA, Radare2, DBI tools, debuggers), and scripting support.

| Sub-Section | Tools | Articles |
|---|---|---|
| Recently Added | 12 | 30 + 15 |
| Specific Target (Loader/Processor) | 18 | — |
| With Other Tools (IDA, Radare2, DBI) | 5+2+1 | — |
| Ghidra vulnerabilities | — | 4 |

Sources: [Readme_en.md:225-253](), [Readme.md:226-254]()

### Debuggers: x64dbg, OllyDbg, WinDBG

These sections follow the same pattern: a plugin/script list and a separate article/video list.

| Tool | Plugin/Script Count | Article Count |
|---|---|---|
| x64dbg | 63+ | 21 |
| OllyDbg | 13+ | 122 |
| WinDBG | 67+ | 155 |

Sources: [Readme_en.md:254-267]()

### Radare2

Radare2 plugins include IDA interop tools, GUI frontends (including Cutter), and a large uncategorized tool pool.

| Sub-Section | Count |
|---|---|
| Recently Added Plugins | 76 |
| GUI / Cutter | 4 + 5 |
| Interop with IDA | 3 |
| Articles (uncategorized) | 167 |
| Cutter articles | 5 |

Sources: [Readme_en.md:267-280]()

### DBI (Dynamic Binary Instrumentation)

The DBI section unifies four distinct frameworks under one top-level category.

**Diagram: DBI Framework Sub-Categories**

```mermaid
graph TD
    DBI["DBI\n(Dynamic Binary Instrumentation)"]

    DBI --> DYNRIO["DynamoRIO\n8 tools · 15 articles"]
    DBI --> PIN["IntelPin\n18 tools · articles"]
    DBI --> FRIDA["Frida\n100 tools · 92 articles"]
    DBI --> QBDI["QBDI\n1 tool · 6 articles"]
    DBI --> DBIOTHER["Other DBI\n4 tools · 1 article"]

    DYNRIO --> DYNRIO_INTEROP["With Other Tools\n(3 items)"]
    PIN --> PIN_INTEROP["With Other Tools\n(8 items)\ntool_list: lighthouse"]
    FRIDA --> FRIDA_INTEROP["With Other Tools\n(IDA · BinaryNinja · Radare2)\ntool_list: lighthouse"]
```

Sources: [Readme_en.md:291-319](), [Readme.md:292-320]()

### Other Category

The "Other" catch-all section contains tools that do not fit under a specific platform or tool heading.

| Sub-Section | Tools | Articles |
|---|---|---|
| Recently Added | 284 | unlisted |
| angr | 27 | 4 |
| Debug (generic) | 116 | unlisted |
| BAP | 26 | unlisted |
| BinNavi | 3 | 5 |
| Decompiler | 73 | unlisted |
| Disassembler | 30 | unlisted |
| GDB | 80 | 102 |
| Monitor / Trace | 29 | — |

Sources: [Readme_en.md:320-346](), [Readme.md:321-348]()

---

## Resource Type Fields

Each entry in a `tool_list` carries metadata fields that appear consistently across all categories. Articles use a different, simpler schema.

| Resource Type | Fields Present |
|---|---|
| Tool (`tool_list`) | `link`, `star`, `commits`, `modify_time`, `last_release`, `lang` |
| Article (`post_list`) | `link`, `link_clean`, `time` |

These fields are visible throughout the JSON data — for example, [history/ReverseEngineering_20191231135612.json:16-22]() shows a typical tool entry, and [history/ReverseEngineering_20191231135612.json:563-572]() shows a typical article entry. A full description of the schema is in [JSON Data Schema](#4.2).

---

