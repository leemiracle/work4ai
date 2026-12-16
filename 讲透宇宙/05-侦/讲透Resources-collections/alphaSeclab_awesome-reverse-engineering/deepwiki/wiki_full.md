# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [Readme_en.md](Readme_en.md)

</details>



This page describes the `alphaSeclab/awesome-reverse-engineering` repository: what it contains, how large it is, how it is structured, and who it is intended for. For details on navigating between the specific README files, see [Navigating the Collection](#2). For the physical layout of files and directories, see [Repository Structure](#4). For a breakdown of topic categories, see [Resource Categories](#3).

---

## Purpose and Scope

`alphaSeclab/awesome-reverse-engineering` is a curated, bilingual (Chinese / English) reference collection for reverse engineering practitioners. It aggregates links to open-source tools, plugins, scripts, articles, and videos drawn from across the internet — primarily GitHub repositories — and organizes them into a navigable taxonomy.

As of the most recent snapshot, the collection contains:

| Resource Type | Count |
|---|---|
| Tools (GitHub projects) | 3,500+ |
| Articles / Videos | 2,300+ |

The content spans every major reverse engineering platform and workflow, from binary format parsing to dynamic instrumentation. It is described in [Readme.md:24]() as:

> 跟逆向有关的资源收集。当前包括的工具个数3500+，并根据功能进行了粗糙的分类。部分工具添加了中文描述。当前包括文章数2300+。

---

## Bilingual Structure

All human-readable content is published in two languages and two verbosity levels, producing four root-level Markdown files.

**README file map:**

| File | Language | Depth |
|---|---|---|
| `Readme.md` | Chinese | Summary (partial content) |
| `Readme_en.md` | English | Summary (partial content) |
| `Readme_full.md` | Chinese | Full list |
| `Readme_full_en.md` | English | Full list |

The summary files explicitly note that they show only a subset and link to the full versions. For example, [Readme.md:25]() reads:

> 此页只包含部分内容. 查看完整版

The English summary mirrors the Chinese summary in structure. The full-list files contain the complete, expanded taxonomy with all tool entries.

**README variant relationships:**

```mermaid
graph LR
  RMD["Readme.md\n(Chinese · summary)"]
  RMDEN["Readme_en.md\n(English · summary)"]
  RMDF["Readme_full.md\n(Chinese · full)"]
  RMDFEN["Readme_full_en.md\n(English · full)"]

  RMD -->|"translated to"| RMDEN
  RMDF -->|"translated to"| RMDFEN
  RMD -->|"expanded to"| RMDF
  RMDEN -->|"expanded to"| RMDFEN
```

Sources: [Readme.md:25-30]()

---

## Top-Level Subject Taxonomy

The collection is organized into major platform and tool sections. Each section contains subsections for tools (`工具`) and articles/videos (`文章&&视频`), often with further subcategories.

**Top-level sections visible in `Readme.md`:**

| Section (Chinese) | Section (English key) | Scope |
|---|---|---|
| Windows | `Windows` | PE, DLL, DLL injection, UAC, Sysmon, ETW, AppLocker, .NET, process injection, kernel |
| Linux | `Linux` | ELF, general Linux RE tools |
| Apple / iOS / iXxx | `Apple&&iOS&&iXxx` | Mach-O, jailbreak, LLDB, Xcode |
| Android | `Android` | Xposed, packing/unpacking, emulator, obfuscation, malware |
| IDA | `IDA` | Plugins, scripts, articles (largest single section) |
| Ghidra | `Ghidra` | Plugins, scripts, articles |
| x64dbg | `x64dbg` | Plugins, articles |
| OllyDbg | `OllyDbg` | Plugins, articles |
| WinDBG | `WinDBG` | Plugins, articles |
| Radare2 | `Radare2` | Plugins, GUI (Cutter), articles |
| Cuckoo | `Cuckoo` | Extensions, articles |
| BinaryNinja | `BinaryNinja` | Plugins, articles |
| DBI | `DBI` | DynamoRIO, IntelPin, Frida, QBDI |
| 其他 (Other) | `其他` | angr, BAP, BinNavi, GDB, debuggers, decompilers, disassemblers, monitors |

Sources: [Readme.md:33-348]()

**Content taxonomy (code-level section anchors):**

```mermaid
graph TD
  ROOT["awesome-reverse-engineering"]

  ROOT --> WIN["Windows\n#2f81493d"]
  ROOT --> IDA["IDA\n#08e59e47"]
  ROOT --> GHIDRA["Ghidra\n#31982103"]
  ROOT --> LINUX["Linux\n#dc664c91"]
  ROOT --> ANDROID["Android\n#11a59671"]
  ROOT --> APPLE["Apple/iOS\n#069664f3"]
  ROOT --> OTHER["其他\n#d3690e0b"]

  WIN --> PE["PE\n#620af0d3"]
  WIN --> DLL["DLL\n#89f96377"]
  WIN --> UAC["UAC\n#40fd1488"]
  WIN --> ETW["ETW\n#ac43a3ce"]

  DLL --> DLLINJ["DLL注入\n#3b4617e5"]
  DLL --> DLLHIJ["DLL劫持\n#f39e40e3"]

  IDA --> IDAPLUG["插件&脚本\n#f11ab1ff"]
  IDA --> IDAART["文章\n#18c6a453"]

  IDAPLUG --> FLIRT["签名(FLIRT)\n#02088f48"]
  IDAPLUG --> STRUCT["结构体&类\n#fb4f0c06"]
  IDAPLUG --> DEOB["反混淆\n#7199e8"]
  IDAPLUG --> DBG["调试&动态\n#e3e7030e"]
  IDAPLUG --> INTEROP["导入导出&交互\n#6fb7e417"]

  INTEROP --> GHIDRA2["Ghidra\n#c7066b0c"]
  INTEROP --> BINJA["BinaryNinja\n#d1ff64be"]
  INTEROP --> R2["Radare2\n#21ed198a"]
  INTEROP --> FRIDA["Frida\n#a1cf7f7f"]
```

Sources: [Readme.md:33-349]()

---

## Canonical Data Source

The structured data backing the Markdown files is stored as JSON in the `history/` directory. Each snapshot consists of one JSON file (the canonical data source) and four derived Markdown renderings. The JSON files follow a schema built around a `top_sec_dict` hierarchy.

**Snapshot file variants (per timestamp):**

```mermaid
graph TD
  JSON["timestamp.json\n(canonical data)"]
  MD["timestamp.md\n(Chinese · summary)"]
  MDEN["timestamp_en.md\n(English · summary)"]
  MDF["timestamp_full.md\n(Chinese · full)"]
  MDFEN["timestamp_full_en.md\n(English · full)"]

  JSON --> MD
  JSON --> MDEN
  JSON --> MDF
  JSON --> MDFEN
```

See [History Snapshots](#4.1) and [JSON Data Schema](#4.2) for details on this structure.

Sources: Diagram 3 from system overview; [Readme.md:1-30]()

---

## Relationship to Related Collections

`awesome-reverse-engineering` is one of several repositories maintained under the same account. The others are referenced at the top of [Readme.md:1-16]():

| Repository | Focus |
|---|---|
| `sec-tool-list` | All open-source security tools (18K+), Markdown + JSON |
| `awesome-network-stuff` | Network security: proxies, traffic analysis, VPN, tunnels |
| `awesome-cyber-security` | Offensive security: exploits, C2, OSINT, pentest |
| `awesome-rat` | Remote access tools and malware analysis reports |
| `awesome-webshell` | Webshell tools and articles |
| `awesome-forensics` | Forensics tools and articles |

`awesome-reverse-engineering` focuses exclusively on reverse engineering resources, covering all major platforms and toolchains.

Sources: [Readme.md:1-16]()

---

## Intended Audience

This collection is targeted at:

- **Reverse engineers** looking for tools or plugins for a specific platform (Windows PE analysis, Android APK analysis, etc.)
- **Security researchers** needing IDA Pro / Ghidra plugins for a specific task (deobfuscation, struct recovery, diff)
- **Malware analysts** seeking DBI frameworks (Frida, IntelPin, DynamoRIO) and integration plugins
- **CTF participants** and students wanting curated learning articles organized by tool or technique

The TODO list in [Readme.md:354-358]() notes ongoing work: finer tool classification, adding Chinese descriptions with implementation details, supplementing non-GitHub resources, and correcting article descriptions.

---

# Page: Navigating the Collection

# Navigating the Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [Readme_en.md](Readme_en.md)
- [Readme_full.md](Readme_full.md)
- [Readme_full_en.md](Readme_full_en.md)

</details>



## Purpose and Scope

This page describes the four root-level README files, how they differ, when to use each, and how internal navigation (anchor links, table of contents) works. For a description of the subject matter covered in the collection, see [Resource Categories](#3). For details on the physical layout of the repository (including the `history/` directory and its JSON data files), see [Repository Structure](#4).

---

## The Four README Variants

Four Markdown files at the repository root present the same data along two independent axes: **language** (Chinese or English) and **verbosity** (summary or full).

| File | Language | Verbosity | Stated scope |
|---|---|---|---|
| `Readme.md` | Chinese | Summary | "此页只包含部分内容" (partial content only) |
| `Readme_en.md` | English | Summary | "This page only contains limited tools and posts" |
| `Readme_full.md` | Chinese | Full | All entries across all categories |
| `Readme_full_en.md` | English | Full | All entries across all categories |

The summary variants carry explicit inline pointers to their counterparts. `Readme.md` at line 25 links to `Readme_full.md` ("查看完整版") and at line 30 links to `Readme_en.md` ("EnglishVersion"). `Readme_en.md` at line 25 links to `Readme_full_en.md` ("Read Full Version") and at line 29 links to `Readme.md` ("中文版本").

Sources: [Readme.md:24-30](), [Readme_en.md:24-29]()

---

## Relationship Diagram

**Diagram: Cross-References Between Root README Variants**

```mermaid
graph LR
    RMCN["Readme.md\n(Chinese · Summary)"]
    RMFCN["Readme_full.md\n(Chinese · Full)"]
    RMEN["Readme_en.md\n(English · Summary)"]
    RMFEN["Readme_full_en.md\n(English · Full)"]

    RMCN -->|"查看完整版 (line 25)"| RMFCN
    RMCN -->|"EnglishVersion (line 30)"| RMEN
    RMEN -->|"Read Full Version (line 25)"| RMFEN
    RMEN -->|"中文版本 (line 29)"| RMCN
```

Sources: [Readme.md:25-30](), [Readme_en.md:25-29]()

---

## Summary vs. Full: What Differs

Both the summary and full variants share the same table of contents structure and the same set of section-level anchor IDs. The difference is purely in content density — the **full** variants enumerate all collected entries under each category heading, while the **summary** variants either omit entries entirely or show only a limited selection.

The most visible expression of this is the "新添加的 / Recent Add" subsections. In `Readme.md`, the IDA "新添加的" subsection (line 373–376) is empty. In `Readme_full.md`, the same subsection (line 376–381) lists several tool entries. The category hierarchy and anchor IDs are identical between the two.

| Feature | Summary (`Readme.md`, `Readme_en.md`) | Full (`Readme_full.md`, `Readme_full_en.md`) |
|---|---|---|
| Table of contents | Complete | Complete |
| Section anchor IDs | Present, consistent | Present, consistent |
| Tool/article entries | Partial or empty per subsection | All collected entries |
| File size | Smaller | Much larger |
| Primary audience | Quick overview / category browsing | Comprehensive lookup |

Sources: [Readme.md:373-376](), [Readme_full.md:373-381]()

---

## Internal Navigation Model

Every file uses the same two-part navigation mechanism: a Markdown table of contents at the top of the file, and HTML anchor tags embedded in every section heading throughout the body.

### Table of Contents

Each README begins with a `# 目录` (Chinese) or `# Directory` (English) section. Entries are indented Markdown lists of links, with sub-topics nested under their parent.

```
# 目录
- [Windows](#2f81493de610f9b796656b269380b2de)
    - [PE](#620af0d32e6ac1f4a3e97385d4d3efc0)
        - [(68) 工具](#574db8bbaafbee72eeb30e28e2799458)
        - [(324) 文章](#7e890d391fa32df27beb1377a371518b)
    - [DLL](#89f963773ee87e2af6f9170ee60a7fb2)
        ...
```

The same fragment IDs appear in both the Chinese and English tables of contents. For example, the Windows section is always `#2f81493de610f9b796656b269380b2de` regardless of which file you are reading.

Sources: [Readme.md:33-76](), [Readme_en.md:32-76]()

### Section Anchors

Each section heading is preceded by an `<a id="...">` HTML element that provides the link target:

```html
# <a id="08e59e476824a221f6e4a69c0bba7d63"></a>IDA
## <a id="f11ab1ff46aa300cc3e86528b8a98ad7"></a>插件&&脚本
### <a id="c39dbae63d6a3302c4df8073b4d1cdc8"></a>新添加的
```

The anchor values are fixed hex strings. They are shared identically between the Chinese and English versions and between the summary and full versions.

Sources: [Readme.md:361-373](), [Readme_en.md:356-368](), [Readme_full.md:361-382]()

---

## Anchor ID to Section Mapping

**Diagram: Anchor IDs for Top-Level Sections (Consistent Across All Four README Files)**

```mermaid
graph TD
    TOC["TOC\n(# 目录 / # Directory)"]

    TOC --> W["Windows\n#2f81493de610f9b796656b269380b2de"]
    TOC --> L["Linux\n#dc664c913dc63ec6b98b47fcced4fdf0"]
    TOC --> AP["Apple and iOS\n#069664f347ae73b1370c4f5a2ec9da9f"]
    TOC --> AN["Android\n#11a59671b467a8cdbdd4ea9d5e5d9b51"]
    TOC --> IDA["IDA\n#08e59e476824a221f6e4a69c0bba7d63"]
    TOC --> GH["Ghidra\n#319821036a3319d3ade5805f384d3165"]
    TOC --> X64["x64dbg\n#b1a6c053e88e86ce01bbd78c54c63a7c"]
    TOC --> OD["OllyDbg\n#37e37e665eac00de3f55a13dcfd47320"]
    TOC --> WD["WinDBG\n#0a506e6fb2252626add375f884c9095e"]
    TOC --> R2["Radare2\n#86cb7d8f548ca76534b5828cb5b0abce"]
    TOC --> CK["Cuckoo\n#0ae4ddb81ff126789a7e08b0768bd693"]
    TOC --> BN["BinaryNinja\n#afb7259851922935643857c543c4b0c2"]
    TOC --> DBI["DBI\n#7ab3a7005d6aa699562b3a0a0c6f2cff"]
    TOC --> OT["Other\n#d3690e0b19c784e104273fe4d64b2362"]
    TOC --> TD["TODO\n#35f8efcff18d0449029e9d3157ac0899"]
```

Sources: [Readme.md:33-349](), [Readme_en.md:32-347]()

---

## Choosing Which File to Read

```mermaid
flowchart TD
    A["Do you prefer English or Chinese?"]
    A -->|"English"| B["Do you want all entries or a quick scan?"]
    A -->|"Chinese"| C["Do you want all entries or a quick scan?"]
    B -->|"All entries"| RMFEN["Readme_full_en.md"]
    B -->|"Quick scan"| RMEN["Readme_en.md"]
    C -->|"All entries"| RMFCN["Readme_full.md"]
    C -->|"Quick scan"| RMCN["Readme.md"]
```

- Start with a summary file (`Readme.md` or `Readme_en.md`) to browse category structure and identify the subsection you need.
- Switch to the corresponding full file (`Readme_full.md` or `Readme_full_en.md`) to see all tools and articles under that subsection.
- Anchor IDs are shared, so a link copied from a summary file will resolve correctly in the full file.

Sources: [Readme.md:24-30](), [Readme_en.md:24-29](), [Readme_full.md:24-30]()

---

# Page: Resource Categories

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

# Page: Windows Resources

# Windows Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/ReverseEngineering_20191231135612.json](history/ReverseEngineering_20191231135612.json)
- [history/ReverseEngineering_20191231135612.md](history/ReverseEngineering_20191231135612.md)
- [history/ReverseEngineering_20191231135612_en.md](history/ReverseEngineering_20191231135612_en.md)
- [history/ReverseEngineering_20191231135612_full.md](history/ReverseEngineering_20191231135612_full.md)
- [history/ReverseEngineering_20191231135612_full_en.md](history/ReverseEngineering_20191231135612_full_en.md)

</details>



This page documents the Windows-specific reverse engineering resources in the repository: tools and articles covering PE (Portable Executable) format, DLL (Dynamic Link Library) mechanics, and DLL injection. It also describes the additional Windows sub-topics (UAC bypass, Sysmon, ETW, AppLocker, process/code injection, and more) and explains the data fields available for each entry.

For the JSON schema that backs all these entries, see [JSON Data Schema](#4.2). For IDA Pro-specific plugins and scripts (which also heavily target Windows), see [IDA Pro Plugins and Scripts](#3.2).

---

## Windows Subcategory Structure

The Windows section is the first top-level section in the data, stored as `top_sec_dict["0"]` in the JSON source files. It subdivides into several named sub-sections, each holding either a `tool_list` or a `post_list` (or both), depending on depth.

**Windows subcategory summary**

| Sub-section | Tools | Articles |
|---|---|---|
| PE | 68 | 324 |
| DLL — Injection | 67 | 70 |
| DLL — Hijack | 18 | 60 |
| DLL — Recent Add | 107 | 16 |
| UAC | 29 | 123 |
| Sysmon | 12 | 131 |
| ETW | 35 | 64 |
| AppLocker | 11 | 93 |
| Tools (Other) | 213 | — |
| Tools (.NET) | 10 | — |
| Tools (Process Injection) | — | — |
| Tools (Code Injection) | — | — |
| Tools (Memory Module) | — | — |
| Tools (VT / Hypervisor) | 6 | — |
| Tools (Kernel / Driver) | 8 | — |
| Tools (Registry) | 3 | — |
| Tools (System Call) | 4 | — |
| Articles (DEP) | — | 68 |
| Articles (Procmon) | — | 5 |

Sources: [history/ReverseEngineering_20191231135612.md:34-76](), [history/ReverseEngineering_20191231135612_en.md:33-75]()

---

## JSON Hierarchy — Windows Section

The diagram below maps the human-readable category names to their corresponding keys inside the JSON `top_sec_dict` / `sub_sec_dict` hierarchy.

**Diagram: Windows JSON Hierarchy**

```mermaid
graph TD
    root["top_sec_dict[\"0\"]
    name: Windows"]

    root --> pe["sub_sec_dict[\"0\"]
    name: PE"]
    root --> dll["sub_sec_dict[\"1\"]
    name: DLL"]
    root --> uac["sub_sec_dict[\"2\"]
    name: UAC"]
    root --> sysmon["sub_sec_dict[\"3\"]
    name: Sysmon"]
    root --> etw["sub_sec_dict[\"4\"]
    name: ETW"]
    root --> applocker["sub_sec_dict[\"5\"]
    name: AppLocker"]
    root --> tools["sub_sec_dict[\"6\"]
    name: Tools (general)"]
    root --> articles["sub_sec_dict[\"7\"]
    name: Articles (general)"]

    pe --> pe_tools["sub_sec_dict[\"0\"]
    name: Tools
    key: tool_list"]
    pe --> pe_posts["sub_sec_dict[\"1\"]
    name: Articles
    key: post_list"]

    dll --> dll_inj["DLL Injection
    tool_list / post_list"]
    dll --> dll_hij["DLL Hijack
    tool_list / post_list"]
    dll --> dll_new["Recent Add
    tool_list / post_list"]
```

Sources: [history/ReverseEngineering_20191231135612.json:5-20]()

---

## Entry Data Fields

Each entry in a `tool_list` or `post_list` carries a fixed set of fields. The diagram below names those fields as they appear in the JSON.

**Diagram: Entry Field Schema**

```mermaid
graph LR
    subgraph "tool_list entry"
        tlink["link
        GitHub URL"]
        tstar["star
        star count"]
        tcommits["commits
        commit count"]
        tmodify["modify_time
        last push timestamp"]
        trelease["last_release
        latest release tag"]
        tlang["lang
        primary language"]
    end

    subgraph "post_list entry"
        plink["link
        article URL"]
        plink_clean["link_clean
        URL without scheme"]
        ptime["time
        date added"]
    end
```

| Field | Present in | Description |
|---|---|---|
| `link` | both | Full URL (GitHub for tools, blog/paper for articles) |
| `star` | tool only | GitHub star count at snapshot time |
| `commits` | tool only | Total commit count at snapshot time |
| `modify_time` | tool only | Timestamp of most recent push |
| `last_release` | tool only | Tag name of most recent release, empty string if none |
| `lang` | tool only | Primary language as reported by GitHub |
| `link_clean` | article only | URL with protocol and trailing slash removed |
| `time` | article only | ISO-format timestamp when the article was collected |

Sources: [history/ReverseEngineering_20191231135612.json:15-558](), [history/ReverseEngineering_20191231135612.json:562-679]()

---

## PE (Portable Executable)

The PE sub-section covers tools and articles related to the Windows PE binary format, including parsers, loaders, injectors, analyzers, and shellcode converters.

### PE Tools

The `tool_list` under `top_sec_dict["0"] → sub_sec_dict["0"] → sub_sec_dict["0"]` contains 68 tools at the time of the snapshot. The top entries by star count are listed below.

| Repository | Stars | Language | Notable purpose |
|---|---|---|---|
| `erocarrera/pefile` | 877 | Python | PE file parsing library |
| `thewover/donut` | 634 | C | Converts PE / .NET to position-independent shellcode |
| `ghostpack/safetykatz` | 537 | C# | Runs Mimikatz from memory as a PE |
| `jondonym/peinjector` | 522 | C | PE section injector |
| `endgameinc/gym-malware` | 426 | Python | RL environment for PE-based malware evasion |
| `hasherezade/pe_to_shellcode` | 388 | Assembly | Converts PE to shellcode |
| `endgameinc/ember` | 385 | Jupyter Notebook | PE malware dataset and feature extraction |
| `petoolse/petools` | 365 | — | PE file viewer/editor |
| `merces/pev` | 337 | C | Command-line PE analysis toolkit |
| `trailofbits/pe-parse` | 316 | C++ | Principled PE parser |
| `itm4n/vba-runpe` | 315 | VBA | RunPE implementation in VBA |
| `hasherezade/libpeconv` | 296 | C++ | PE loading/manipulation library |
| `katjahahn/portex` | 285 | Java | PE anomaly analysis |
| `google/syzygy` | 283 | C++ | PE instrumentation and transformation |

Sources: [history/ReverseEngineering_20191231135612.json:14-558]()

The language distribution across the 68 PE tools is broad:

| Language | Representative tools |
|---|---|
| Python | `pefile`, `gym-malware`, `ember`, `analyzepe`, `cooolis-ms` |
| C++ | `pe-parse`, `libpeconv`, `syzygy`, `infectpe`, `pelib` |
| C | `donut`, `pev`, `peinjector`, `chimera_pe` |
| Assembly | `pe_to_shellcode`, `amber`, `iat_api` |
| Java | `portex` |
| Go | `mappe`, `go-runpe` |
| C# | `safetykatz` |
| YARA | `te-k/pe` |

Sources: [history/ReverseEngineering_20191231135612.json:14-558]()

### PE Articles

The `post_list` under the PE section contains 324 articles at the time of the snapshot. Article sources span:

- Chinese security blogs: `xz.aliyun.com`, `freebuf.com`, `anquanke.com`, `bbs.pediy.com`, `blogs.360.cn`
- English security blogs: `hexacorn.com`, `blog.sevagas.com`, `0x00sec.org`, `decoder.cloud`, `fuzzysecurity.com`
- Academic preprints: `arxiv.org`
- Video content: `youtube.com`

Each article entry records `link`, `link_clean`, and `time`. The `time` field reflects when the entry was added to the collection, not necessarily the article's publication date.

Sources: [history/ReverseEngineering_20191231135612.json:561-679]()

---

## DLL (Dynamic Link Library)

The DLL section (`sub_sec_dict["1"]` under Windows) is split into three sub-sections: DLL Injection, DLL Hijack, and Recent Add.

### DLL Injection

67 tools and 70 articles cover techniques for loading or injecting a DLL into a running process. This is one of the most heavily populated sub-sections in the Windows category.

### DLL Hijack

18 tools and 60 articles focus on DLL search-order hijacking — placing a malicious DLL in a location searched before the legitimate one.

### DLL — Recent Add

107 tools and 16 articles that were added to the collection but had not yet been categorized into Injection or Hijack at snapshot time.

---

## Other Windows Sub-sections

Beyond PE and DLL, the Windows section contains resources for several Windows-specific security topics.

**Diagram: Additional Windows Sub-sections and Their Content Types**

```mermaid
graph TD
    win["Windows
    top_sec_dict[\"0\"]"]

    win --> uac["UAC Bypass
    29 tools · 123 articles"]
    win --> sysmon["Sysmon
    12 tools · 131 articles"]
    win --> etw["ETW
    (Event Tracing for Windows)
    35 tools · 64 articles"]
    win --> applocker["AppLocker
    11 tools · 93 articles"]
    win --> tools["General Windows Tools"]
    win --> articles["General Windows Articles"]

    tools --> other["(213) Uncategorized"]
    tools --> dotnet["(10) .NET"]
    tools --> pinj["Process Injection"]
    tools --> cinj["Code Injection"]
    tools --> memmod["Memory Module"]
    tools --> vt["(6) VT / Hypervisor"]
    tools --> kernel["(8) Kernel / Driver"]
    tools --> reg["(3) Registry"]
    tools --> syscall["(4) System Call"]
    tools --> procmon["(3) Procmon"]

    articles --> dep["(68) DEP"]
    articles --> aprocmon["(5) Procmon"]
    articles --> recent["Recent Add"]
```

Sources: [history/ReverseEngineering_20191231135612.md:34-76](), [history/ReverseEngineering_20191231135612_en.md:33-75]()

| Sub-section | Focus |
|---|---|
| UAC | User Account Control bypass techniques |
| Sysmon | Configuration, detection rules, and evasion |
| ETW | Event Tracing for Windows: collection, analysis, and tampering |
| AppLocker | Bypass and policy enumeration |
| Process Injection | Injecting code/shellcode into a running process |
| Code Injection | Shellcode/reflective injection without DLL on disk |
| Memory Module | Loading PE modules from memory without `LoadLibrary` |
| VT / Hypervisor | Virtualization-based security and hypervisor tools |
| Kernel / Driver | Windows kernel and driver analysis |
| DEP | Data Execution Prevention bypass articles (68 entries) |

Sources: [history/ReverseEngineering_20191231135612_en.md:59-75]()

---

## How Windows Data Appears in Rendered Output

Each tool entry in a `tool_list` renders in Markdown as a list item with its star count, age-since-last-push, language tag, and repository URL. For example, a PE tool entry like:

```json
{
    "link": "https://github.com/erocarrera/pefile",
    "star": 877,
    "commits": 428,
    "modify_time": "2019-05-19 20:54:35",
    "last_release": "v2019.4.18",
    "lang": "Python"
}
```

renders into a line of the form:

```
- [**877**Star][7m] [Py] [erocarrera/pefile](https://github.com/erocarrera/pefile)
```

where `[7m]` is the age since last modification and `[Py]` is the language abbreviation. Articles render similarly from their `link` and `time` fields.

Sources: [history/ReverseEngineering_20191231135612.json:15-22](), [history/ReverseEngineering_20191231135612_en.md:1-25]()

---

# Page: IDA Pro Plugins and Scripts

# IDA Pro Plugins and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/ReverseEngineering_20191223120344.json](history/ReverseEngineering_20191223120344.json)
- [history/ReverseEngineering_20191223120344.md](history/ReverseEngineering_20191223120344.md)
- [history/ReverseEngineering_20191223120344_en.md](history/ReverseEngineering_20191223120344_en.md)
- [history/ReverseEngineering_20191223120344_full.md](history/ReverseEngineering_20191223120344_full.md)
- [history/ReverseEngineering_20191223120344_full_en.md](history/ReverseEngineering_20191223120344_full_en.md)

</details>



This page documents the IDA Pro plugin and script resources catalogued in the `awesome-reverse-engineering` repository. It covers the taxonomy of plugin categories, notable tools in each category, how they are stored in the underlying data, and how IDA Pro plugins interoperate with other tools in the collection.

This page focuses on the plugins and scripts subcollection. For information about how the JSON data source is structured in general, see [Repository Structure](#4) and [JSON Data Schema](#4.2). For an overview of all resource categories including Windows, Ghidra, and others, see [Resource Categories](#3).

---

## Data Location

The IDA Pro plugin and script resources are stored in the JSON data file as a nested structure under `top_sec_dict["0"]`, which has `name: "IDA"`. The plugin/script sub-collection sits at `top_sec_dict["0"]["sub_sec_dict"]["0"]`, with `name: "插件&&脚本"` (Plugins & Scripts).

The four rendered Markdown files all derive from this same JSON source:

| File | Language | Verbosity |
|---|---|---|
| `history/ReverseEngineering_20191223120344.md` | Chinese | Summary |
| `history/ReverseEngineering_20191223120344_en.md` | English | Summary |
| `history/ReverseEngineering_20191223120344_full.md` | Chinese | Full |
| `history/ReverseEngineering_20191223120344_full_en.md` | English | Full |

Sources: [history/ReverseEngineering_20191223120344.json:1-15](), [history/ReverseEngineering_20191223120344_en.md:9-22]()

---

## Category Taxonomy

The plugin/script section is divided into approximately 30 named subcategories. The diagram below maps the category names as they appear in the JSON `sub_sec_dict` to their English equivalents used in the rendered Markdown.

**Diagram: IDA Plugins & Scripts — Category Taxonomy (JSON `sub_sec_dict` Keys)**

```mermaid
graph TD
    ROOT["top_sec_dict[0]\nname: IDA\nsub_sec_dict[0]: 插件&&脚本"]

    ROOT --> CAT_UNCATEGORIZED["sub_sec_dict[1]\n未分类 / NoCategory\n~97 tools"]
    ROOT --> CAT_STRUCT["sub_sec_dict: 结构体&&类\nStructure && Class\n~14 tools"]
    ROOT --> CAT_SIG["sub_sec_dict: 签名&&Diff&&匹配\nSignature / FLIRT / Diff / Match\n~37 tools"]
    ROOT --> CAT_COLLAB["sub_sec_dict: 协作逆向\nCollaborativeRE\n~5 tools"]
    ROOT --> CAT_DBG["sub_sec_dict: 与调试器同步\nSyncWithDebugger\n~9 tools"]
    ROOT --> CAT_INTEROP["sub_sec_dict: 导入导出&&与其他工具交互\nImportExport && SyncWithOtherTools\n~30 tools"]
    ROOT --> CAT_DECOMP["sub_sec_dict: 反编译器&&AST\nDecompiler && AST\n~14 tools"]
    ROOT --> CAT_DEOBF["sub_sec_dict: 反混淆\nDeObfuscate\n~7 tools"]
    ROOT --> CAT_EMU["sub_sec_dict: 模拟器集成\nEmulator\n~6 tools"]
    ROOT --> CAT_MICRO["sub_sec_dict: Microcode\n~5 tools"]
    ROOT --> CAT_TAINT["sub_sec_dict: 污点分析&&符号执行\nTaintAnalysis && SymbolicExecution\n~3 tools"]
    ROOT --> CAT_DEBUG["sub_sec_dict: 调试&&动态数据\nDebug && DynamicData\n~24 tools"]
    ROOT --> CAT_TARGET["sub_sec_dict: 针对特定分析目标\nSpecificTarget\n~80 tools"]
    ROOT --> CAT_FUNC["sub_sec_dict: 函数相关\nFunction\n~17 tools"]
    ROOT --> CAT_PATCH["sub_sec_dict: 补丁&&Patch\n~7 tools"]
    ROOT --> CAT_IDB["sub_sec_dict: IDB操作\n~6 tools"]
    ROOT --> CAT_IDAPY["sub_sec_dict: IDAPython本身\n~9 tools"]

    CAT_SIG --> SIG_FLIRT["FLIRT签名\nCollections + Generators"]
    CAT_SIG --> SIG_DIFF["Diff && Match\n~11 tools"]
    CAT_SIG --> SIG_YARA["Yara\n~7 tools"]

    CAT_STRUCT --> STR_GEN["未分类\n~6 tools"]
    CAT_STRUCT --> STR_CPP["C++类&&虚表\nC++Class && VirtualTable\n~8 tools"]

    CAT_INTEROP --> INT_GHIDRA["Ghidra\n~5 tools"]
    CAT_INTEROP --> INT_BINJA["BinaryNinja\n~3 tools"]
    CAT_INTEROP --> INT_R2["Radare2\n~2 tools"]
    CAT_INTEROP --> INT_FRIDA["Frida\n~4 tools"]
    CAT_INTEROP --> INT_PIN["IntelPin\n~2 tools"]
    CAT_INTEROP --> INT_BINNAVI["BinNavi\n~3 tools"]

    CAT_TARGET --> TGT_LOADER["Loader & Processor\n~33 tools"]
    CAT_TARGET --> TGT_GO["GoLang\n~2 tools"]
    CAT_TARGET --> TGT_DRIVER["WindowsDriver\n~4 tools"]
    CAT_TARGET --> TGT_ELF["ELF\n~9 tools"]
    CAT_TARGET --> TGT_APPLE["Apple && macOS && Mach-O\n~14 tools"]
    CAT_TARGET --> TGT_ANDROID["Android\n~7 tools"]
```

Sources: [history/ReverseEngineering_20191223120344.json:8-16](), [history/ReverseEngineering_20191223120344_en.md:22-103](), [history/ReverseEngineering_20191223120344.md:24-106]()

---

## Tool Entry Fields

Each tool entry in the JSON has the following fields. These are common to all tool entries across the repository.

| Field | Type | Description |
|---|---|---|
| `link` | string | GitHub or Bitbucket URL |
| `star` | integer | Star count at snapshot time |
| `commits` | integer or null | Commit count (null for Bitbucket entries) |
| `modify_time` | string | Last modification timestamp |
| `last_release` | string | Latest release tag (empty string if none) |
| `lang` | string | Primary programming language |

Sources: [history/ReverseEngineering_20191223120344.json:20-27]()

---

## FLIRT Signatures, Diff, and Matching

This category (`sub_sec_dict: 签名&&Diff&&匹配`) contains tools for function identification, binary comparison, and pattern matching.

### FLIRT Signature Collections and Generators

| Tool | Stars | Language | Description |
|---|---|---|---|
| `maktm/FLIRTDB` | 605 | — | Community-driven collection of IDA FLIRT signature files |
| `push0ebp/sig-database` | 321 | — | IDA FLIRT signature database |
| `fireeye/flare-ida` `idb2pat` | — | Python | Generates FLIRT-compatible patterns from an existing IDB |

### Binary Diff and Match Tools

| Tool | Stars | Language | Description |
|---|---|---|---|
| `joxeankoret/diaphora` | 1554 | Python | Full-featured program diffing for IDA |
| `checkpointsw/karta` | 360 | Python | Source-code-assisted fast binary matching |
| `joxeankoret/pigaios` | 332 | Python | Source code vs binary matching and diffing |
| `McGill-DMaS/Kam1n0-Community` | 421 | C | Scalable assembly management and analysis platform (includes IDA plugin at `kam1n0-clients/ida-plugin`) |

### Yara Integration

| Tool | Stars | Language | Description |
|---|---|---|---|
| `polymorf/findcrypt-yara` | 449 | Python | Uses Yara rules to locate crypto constants; cross-listed under encrypt/decrypt |

Sources: [history/ReverseEngineering_20191223120344_en.md:460-492](), [history/ReverseEngineering_20191223120344.json:460-487]()

---

## Structure and Class Recovery

This category (`sub_sec_dict: 结构体&&类的检测&&创建&&恢复`) contains tools for recovering C++ data structures and vtables from compiled binaries.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `airbus-seclab/bincat` | 931 | OCaml | Static binary analysis: value analysis, taint, type reconstruction (also in taint analysis category) |
| `igogo-x86/hexrayspytools` | 664 | Python | Assists in creating classes/structures and detecting virtual tables |
| `0xgalz/virtuailor` | 607 | Python | Reconstructs C++ vtables using IDA debugger data (also in debug/dynamic data category) |

`virtuailor` operates in two phases:
- **Static phase**: detects indirect calls, sets conditional breakpoints
- **Dynamic phase**: creates vtable structures, renames functions and vtable addresses, adds cross-references

Sources: [history/ReverseEngineering_20191223120344_en.md:386-420](), [history/ReverseEngineering_20191223120344_full.md:390-438]()

---

## Decompilers and AST

This category (`sub_sec_dict: 反编译器&&AST`) covers plugins that extend or replace IDA's Hex-Rays decompiler.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `yegord/snowman` | 1672 | C++ | Standalone decompiler with IDA plugin at `src/ida-plugin`; supports x86, AMD64, ARM |
| `rehints/hexrayscodexplorer` | 1329 | C++ | Multi-function decompiler plugin: type reconstruction, vtable navigation, C-tree visualization |
| `fireeye/flare-floss` | 1365 | Python | Extracts deobfuscated strings from malware; IDA plugin at `scripts/idaplugin.py` |
| `avast/retdec-idaplugin` | 418 | C++ | Integrates the RetDec decompiler into IDA |
| `patois/dsync` | 235 | Python | Synchronizes the disassembly and decompiler views |

Sources: [history/ReverseEngineering_20191223120344_en.md:747-771](), [history/ReverseEngineering_20191223120344_full.md:745-770]()

---

## Deobfuscation

This category (`sub_sec_dict: 反混淆`) covers tools that reverse obfuscation applied to binaries.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `fireeye/flare-floss` | 1365 | Python | Automatically extracts deobfuscated strings (also listed under Decompilers) |
| `rolfrolles/hexraysdeob` | 304 | C++ | Breaks compiler-level obfuscation using the Hex-Rays microcode API (also listed under Microcode) |

Sources: [history/ReverseEngineering_20191223120344_en.md:773-784]()

---

## Collaborative Reverse Engineering

This category (`sub_sec_dict: 协作逆向`) enables multiple analysts to work on the same IDB file concurrently.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `IDArlingTeam/IDArling` | 508 | Python | Collaborative RE plugin for IDA Pro and Hex-Rays |
| `dga-mi-ssi/yaco` | 258 | C++ | Uses Git version control to synchronize multiple users' changes to the same binary |

Sources: [history/ReverseEngineering_20191223120344_en.md:500-504]()

---

## Debugger Synchronization

This category (`sub_sec_dict: 与调试器同步`) contains tools that bridge IDA's static analysis session with a live debugging session.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `bootleg/ret-sync` | 471 | C | Synchronizes a debugging session (WinDbg/GDB/LLDB/OllyDbg/x64dbg) with IDA or Ghidra; IDA plugin at `ext_ida` |
| `a1ext/labeless` | 292 | C | Seamlessly synchronizes labels, comments, and function names between IDA and a debugger; IDA plugin at `labeless_ida` |

`ret-sync` ships sub-plugins for each supported debugger: `ext_gdb`, `ext_lldb`, `ext_olly1`, `ext_olly2`, `ext_windbg/sync`, `ext_x64dbg`, `ext_ghidra`.

Sources: [history/ReverseEngineering_20191223120344_en.md:507-524]()

---

## Interoperability with Other Tools

This category (`sub_sec_dict: 导入导出&&与其他工具交互`) contains plugins that allow IDA to exchange data with other reverse engineering platforms. The diagram below maps the named subcategories to specific tools and the direction of data flow.

**Diagram: IDA Interoperability — Tool Relationships**

```mermaid
graph LR
    IDA["IDA Pro"]

    subgraph "Ghidra Integration"
        GHIDA["cisco-talos/ghida\nGhidra decompiler inside IDA"]
        DAENERYS["daenerys-sre/source\nIDA+Ghidra script interop"]
    end

    subgraph "BinNavi Integration"
        BINEXPORT["google/binexport\nexport disassembly to Protocol Buffers\nfor BinNavi PostgreSQL DB"]
    end

    subgraph "Frida Integration"
        LIGHTHOUSE["gaasedelen/lighthouse\ncoverage-frida collects data\nIDA plugin displays it"]
        LICH4["lich4/personal_script\nFrida + IDA scripts"]
    end

    subgraph "IntelPin Integration"
        LIGHTHOUSE_PIN["gaasedelen/lighthouse\ncoverage-pin collects data\nIDA plugin displays it"]
    end

    subgraph "BinaryNinja Integration"
        MCSEMA_BINJA["lifting-bits/mcsema\nBinja plugin for CFG generation"]
    end

    IDA -->|"decompiler results from"| GHIDA
    IDA <-->|"script interop"| DAENERYS
    IDA -->|"exports to"| BINEXPORT
    IDA <-->|"coverage data from"| LIGHTHOUSE
    IDA <-->|"coverage data from"| LIGHTHOUSE_PIN
    IDA <-->|"scripts"| LICH4
```

### Notable Interop Tools

| Tool | Stars | Target | Direction | Description |
|---|---|---|---|---|
| `cisco-talos/ghida` | 299 | Ghidra | Ghidra → IDA | Runs Ghidra's decompiler inside IDA |
| `daenerys-sre/source` | 238 | Ghidra | Bidirectional | Framework for IDA/Ghidra script interoperability |
| `google/binexport` | 382 | BinNavi | IDA → BinNavi | Exports disassembly as Protocol Buffers to a PostgreSQL database |
| `gaasedelen/lighthouse` | 943 | Frida / IntelPin | DBI → IDA | Visualizes code coverage collected by `coverage-frida` or `coverage-pin` inside IDA (and Binary Ninja) |

Sources: [history/ReverseEngineering_20191223120344_en.md:527-570](), [history/ReverseEngineering_20191223120344_full.md:531-575](), [history/ReverseEngineering_20191223120344_en.md:709-714]()

---

## Emulator Integration

This category (`sub_sec_dict: 模拟器集成`) covers plugins that embed a CPU emulator into IDA, typically using the Unicorn engine.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `alexhude/uemu` | 504 | Python | Unicorn-based emulator plugin for IDA |
| `cseagle/sk3wldbg` | 395 | C++ | Unicorn-backed debugger plugin (also in Debug/Dynamic category) |
| `fireeye/flare-emu` | 282 | Python | Combines Unicorn engine with IDAPython to simplify emulation scripting (also in Script Writing Assistance) |

Sources: [history/ReverseEngineering_20191223120344_en.md:887-895](), [history/ReverseEngineering_20191223120344_full.md:888-895]()

---

## Specific Analysis Targets

The `SpecificTarget` category (`sub_sec_dict: 针对特定分析目标`) is the largest subcategory, containing tools aimed at particular binary formats, platforms, or language runtimes.

### Loader & Processor (33 tools)

Loaders and processors teach IDA how to parse and disassemble a new binary format. Key examples:

| Tool | Stars | Language | Description |
|---|---|---|---|
| `fireeye/idawasm` | 205 | Python | Loader and processor modules for WebAssembly |
| `cseagle/ida_clemency` | 51 | Python | Loader (`clemency_ldr.py`), processor (`clemency_proc.py`), and dump plugin for 9-bit cLEMENCy binaries |

### Platform and Language Targets

| Subcategory | Key Tools |
|---|---|
| **GoLang** | `sibears/idagolanghelper` (376★) — parses GoLang type info; `strazzere/golang_loader_assist` (297★) |
| **Windows Drivers** | `FSecureLABS/win_driver_plugin` (306★) — IOCTL code parsing; `nccgroup/driverbuddy` (218★) |
| **Android** | `strazzere/android-scripts` (246★) — collection of Android reversing scripts |
| **Apple / macOS / Mach-O** | Scripts for kernel cache, Mach-O parsing, Swift and Objective-C support |
| **ELF** | 9 tools for ELF-specific analysis |
| **Firmware / Embedded** | `ReFirmLabs/binwalk` (5228★) — IDA plugin at `src/scripts`; `maddiestone/idapythonembeddedtoolkit` (492★) |

Sources: [history/ReverseEngineering_20191223120344_en.md:573-600](), [history/ReverseEngineering_20191223120344_full.md:577-630]()

---

## Debug and Dynamic Data

This category (`sub_sec_dict: 调试&&动态运行`) covers plugins that incorporate runtime data into static analysis.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `gaasedelen/lighthouse` | 943 | Python | Code coverage viewer; `lighthouse_plugin.py` supports IDA and Binary Ninja |
| `0xgalz/virtuailor` | 607 | Python | Builds C++ vtable structures using runtime debugger data |
| `ynvb/die` | 386 | Python | Collects dynamic runtime info using IDA debugger to assist static analysis |
| `cseagle/sk3wldbg` | 395 | C++ | Unicorn-based debugger backend for IDA |

Sources: [history/ReverseEngineering_20191223120344_en.md:696-740]()

---

## IDAPython

The `IDAPython` subcategory (`sub_sec_dict: IDAPython本身`) covers the IDAPython runtime itself and development aids.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `idapython/src` | 720 | Python | IDAPython source code |
| `tmr232/sark` | 373 | Python | High-level abstraction layer over IDAPython |
| `inforion/idapython-cheatsheet` | 258 | Python | Scripts and cheatsheets for IDAPython |
| `eset/ipyida` | 269 | Python | Integrates an IPython console into IDA (in Script Writing category) |

Sources: [history/ReverseEngineering_20191223120344_en.md:632-646]()

---

## Script Writing Assistance

The `ScriptWritting` category (`sub_sec_dict: 辅助脚本编写`) covers tools that make writing IDA plugins and scripts easier.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `fireeye/flare-emu` | 282 | Python | IDAPython + Unicorn emulation scripting library |
| `eset/ipyida` | 269 | Python | IPython console integration |
| `tmr232/sark` | 373 | Python | High-level IDAPython abstractions |

Qt-related helpers (3 tools), console/GUI helpers (3 tools), plugin templates (2 tools), and bindings for other languages (2 tools) are also sub-grouped here.

Sources: [history/ReverseEngineering_20191223120344_en.md:658-688]()

---

## Vulnerability Research

The `Vul` category (`sub_sec_dict: 漏洞`) covers IDA plugins targeting vulnerability discovery and exploit development.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `danigargu/heap-viewer` | 492 | Python | Visualizes glibc heap structures for exploit development |
| `l4ys/lazyida` | 372 | Python | Quick-access functions and format string vulnerability scanner (also in Efficiency category) |

A dedicated ROP sub-category (2 tools) also exists under this section.

Sources: [history/ReverseEngineering_20191223120344_en.md:911-935]()

---

## Patching

The `Patch` category (`sub_sec_dict: 补丁&&Patch`) covers in-place binary patching from within IDA.

| Tool | Stars | Language | Description |
|---|---|---|---|
| `keystone-engine/keypatch` | 727 | Python | Multi-architecture assembler/patcher based on the Keystone engine |

Sources: [history/ReverseEngineering_20191223120344_en.md:942-946]()

---

## Top Tools by Star Count

The following table lists the highest-starred IDA plugins and scripts from the collection snapshot.

| Tool | Stars | Category | Language |
|---|---|---|---|
| `joxeankoret/diaphora` | 1554 | Diff & Match | Python |
| `yegord/snowman` | 1672 | Decompiler | C++ |
| `fireeye/flare-floss` | 1365 | Deobfuscation | Python |
| `rehints/hexrayscodexplorer` | 1329 | Decompiler | C++ |
| `gaasedelen/lighthouse` | 943 | DBI Data | Python |
| `airbus-seclab/bincat` | 931 | Struct/Class | OCaml |
| `fireeye/flare-ida` | 1058 | Multi-tool (uncategorized) | Python |
| `polymorf/findcrypt-yara` | 449 | Yara / Crypto | Python |
| `avast/retdec-idaplugin` | 418 | Decompiler | C++ |
| `danigargu/heap-viewer` | 492 | Vulnerability | Python |
| `alexhude/uemu` | 504 | Emulator | Python |
| `IDArlingTeam/IDArling` | 508 | Collaborative RE | Python |
| `bootleg/ret-sync` | 471 | Debugger Sync | C |
| `igogo-x86/hexrayspytools` | 664 | Struct/Class | Python |
| `0xgalz/virtuailor` | 607 | C++ Vtable | Python |
| `maktm/FLIRTDB` | 605 | FLIRT Collection | — |
| `keystone-engine/keypatch` | 727 | Patching | Python |
| `devttys0/ida` | 737 | Multi-tool (uncategorized) | Python |
| `rolfrolles/hexraysdeob` | 304 | Deobfuscation / Microcode | C++ |

Sources: [history/ReverseEngineering_20191223120344_en.md:342-600](), [history/ReverseEngineering_20191223120344_full.md:349-980]()

---

## Cross-Category Tools

Several tools appear in multiple categories because their features span more than one concern. The rendered Markdown notes these with `Also In Section:` / `重复区段:` markers.

**Diagram: Cross-Category Membership for Key Tools**

```mermaid
graph LR
    LIGHTHOUSE["gaasedelen/lighthouse\nlighthouse_plugin.py"]
    FLOSS["fireeye/flare-floss\nscripts/idaplugin.py"]
    VIRTUAILOR["0xgalz/virtuailor"]
    BINCAT["airbus-seclab/bincat"]
    SK3WLDBG["cseagle/sk3wldbg"]
    FLARE_EMU["fireeye/flare-emu"]
    HEXRAYSDEOB["rolfrolles/hexraysdeob"]
    LAZYIDA["l4ys/lazyida"]
    FINDCRYPT["polymorf/findcrypt-yara"]

    CAT_DBI["DBIData\n(sub_sec_dict: DBI数据)"]
    CAT_FRIDA["Frida interop\n(sub_sec_dict: Frida)"]
    CAT_PIN["IntelPin interop\n(sub_sec_dict: IntelPin)"]
    CAT_DEOBF["DeObfuscate\n(sub_sec_dict: 反混淆)"]
    CAT_DECOMP["Decompiler\n(sub_sec_dict: 反编译器)"]
    CAT_DBG["Debug\n(sub_sec_dict: 调试)"]
    CAT_STRUCT_CPP["C++Class / VTable\n(sub_sec_dict: C++类&&虚表)"]
    CAT_STRUCT_DBG["DebuggerData\n(sub_sec_dict: 调试数据)"]
    CAT_TAINT["TaintAnalysis\n(sub_sec_dict: 污点分析)"]
    CAT_EMU["Emulator\n(sub_sec_dict: 模拟器集成)"]
    CAT_MICRO["Microcode\n(sub_sec_dict: Microcode)"]
    CAT_SCRIPT["ScriptWritting\n(sub_sec_dict: 辅助脚本编写)"]
    CAT_VUL["Vul\n(sub_sec_dict: 漏洞)"]
    CAT_STRING["String\n(sub_sec_dict: 字符串)"]
    CAT_CRYPTO["Crypto\n(sub_sec_dict: 加密解密)"]
    CAT_EFFICIENCY["Efficiency\n(sub_sec_dict: 效率)"]

    LIGHTHOUSE --> CAT_DBI
    LIGHTHOUSE --> CAT_FRIDA
    LIGHTHOUSE --> CAT_PIN

    FLOSS --> CAT_DEOBF
    FLOSS --> CAT_STRING

    VIRTUAILOR --> CAT_STRUCT_CPP
    VIRTUAILOR --> CAT_STRUCT_DBG

    BINCAT --> CAT_TAINT
    BINCAT --> CAT_STRUCT_CPP

    SK3WLDBG --> CAT_EMU
    SK3WLDBG --> CAT_DBG

    FLARE_EMU --> CAT_EMU
    FLARE_EMU --> CAT_SCRIPT

    HEXRAYSDEOB --> CAT_DEOBF
    HEXRAYSDEOB --> CAT_MICRO

    LAZYIDA --> CAT_VUL
    LAZYIDA --> CAT_STRING
    LAZYIDA --> CAT_EFFICIENCY

    FINDCRYPT --> CAT_CRYPTO
    FINDCRYPT --> CAT_DEOBF
```

Sources: [history/ReverseEngineering_20191223120344_en.md:392-394](), [history/ReverseEngineering_20191223120344_en.md:709-714](), [history/ReverseEngineering_20191223120344_full.md:776-894]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Readme_full.md](Readme_full.md)
- [Readme_full_en.md](Readme_full_en.md)
- [history/ReverseEngineering_20191223120344.json](history/ReverseEngineering_20191223120344.json)
- [history/ReverseEngineering_20191231135612.json](history/ReverseEngineering_20191231135612.json)

</details>



This page describes the physical layout of the `alphaSeclab/awesome-reverse-engineering` repository: what files and directories exist at the root level, what naming conventions they follow, and how they relate to one another. For a detailed explanation of what is inside the `history/` directory, see [History Snapshots](#4.1). For documentation of the JSON data schema used in snapshot files, see [JSON Data Schema](#4.2).

---

## Root-Level Layout

The repository root contains four Markdown files, one directory, and one `.gitignore`.

**Root-Level File Inventory**

| File / Directory | Language | Depth | Purpose |
|---|---|---|---|
| `Readme.md` | Chinese | Summary | Primary entry point; condensed listing |
| `Readme_en.md` | English | Summary | English translation of `Readme.md` |
| `Readme_full.md` | Chinese | Full | Complete listing of all tools and articles |
| `Readme_full_en.md` | English | Full | English translation of `Readme_full.md` |
| `history/` | — | — | Timestamped snapshots of prior data states |
| `.gitignore` | — | — | Excludes `.directory` files |

Sources: [Readme_full.md:1-30](), [Readme_full_en.md:1-30](), [.gitignore:1-2]()

---

## README Naming Convention

The four root README files are generated from two orthogonal axes:

- **Language axis**: base name (`Readme`) = Chinese; `_en` suffix = English
- **Depth axis**: no `_full` = summary (partial); `_full` = complete listing

**README Filename Derivation**

```mermaid
graph TD
  BASE["Readme (base name)"]
  BASE -->|"no suffix"| CN_S["Readme.md\n(Chinese · summary)"]
  BASE -->|"_en suffix"| EN_S["Readme_en.md\n(English · summary)"]
  CN_S -->|"_full infix"| CN_F["Readme_full.md\n(Chinese · full)"]
  EN_S -->|"_full infix"| EN_F["Readme_full_en.md\n(English · full)"]
```

Sources: [Readme_full.md:29-31](), [Readme_full_en.md:28-30]()

The summary files (`Readme.md`, `Readme_en.md`) contain a subset of entries. The full files (`Readme_full.md`, `Readme_full_en.md`) contain the complete data. Each Chinese file is the authoritative version; the `_en` variant is its translation.

---

## Cross-Reference Between README Variants

Both full-version files contain an explicit mutual reference to their counterpart:

- `Readme_full.md` line 30: `[EnglishVersion]` links to `Readme_en.md`
- `Readme_full_en.md` line 29: `[中文版本]` links to `Readme.md`

**README Variant Relationships**

```mermaid
graph LR
  CN_S["Readme.md"]
  CN_F["Readme_full.md"]
  EN_S["Readme_en.md"]
  EN_F["Readme_full_en.md"]

  CN_S -->|"expanded to"| CN_F
  EN_S -->|"expanded to"| EN_F
  CN_S -->|"translated to"| EN_S
  CN_F -->|"translated to"| EN_F
  CN_F -->|"links to"| EN_S
  EN_F -->|"links to"| CN_S
```

Sources: [Readme_full.md:30](), [Readme_full_en.md:29]()

---

## The `history/` Directory

The `history/` directory contains dated snapshots. Each snapshot represents a frozen state of the collection at a point in time. Snapshots are identified by a 14-digit timestamp embedded in the filename.

**Snapshot naming pattern:**

```
ReverseEngineering_{YYYYMMDDHHMMSS}.json
ReverseEngineering_{YYYYMMDDHHMMSS}.md
ReverseEngineering_{YYYYMMDDHHMMSS}_en.md
ReverseEngineering_{YYYYMMDDHHMMSS}_full.md
ReverseEngineering_{YYYYMMDDHHMMSS}_full_en.md
```

**Known snapshots (from repository contents):**

| Timestamp | Topic Focus |
|---|---|
| `20191231135612` | Windows (PE, DLL, DLL Injection) |
| `20191223120344` | IDA Pro (Plugins & Scripts) |

**Snapshot File Derivation (one snapshot)**

```mermaid
graph TD
  JSON["ReverseEngineering_TIMESTAMP.json\n(canonical data source)"]
  MD["ReverseEngineering_TIMESTAMP.md\n(Chinese · summary)"]
  EN_MD["ReverseEngineering_TIMESTAMP_en.md\n(English · summary)"]
  FULL_MD["ReverseEngineering_TIMESTAMP_full.md\n(Chinese · full)"]
  FULL_EN_MD["ReverseEngineering_TIMESTAMP_full_en.md\n(English · full)"]

  JSON --> MD
  JSON --> EN_MD
  JSON --> FULL_MD
  JSON --> FULL_EN_MD
```

Sources: [history/ReverseEngineering_20191231135612.json:1-10](), [history/ReverseEngineering_20191223120344.json:1-10]()

Each JSON file is the single source of truth for its snapshot. The four Markdown files are derived renderings — differing only in language and verbosity — produced from that same JSON. For the internal structure of the JSON file, see [JSON Data Schema](#4.2).

---

## The `.gitignore`

The `.gitignore` is minimal. It contains a single entry:

```
.directory
```

This excludes KDE Dolphin file manager metadata files (`.directory`) from version control. No build artifacts, generated files, or editor configs are listed, consistent with a repository that is hand-curated rather than build-generated.

Sources: [.gitignore:1-2]()

---

## File Responsibility Map

The diagram below connects logical roles to concrete filenames in the repository.

**Logical Role → Physical File**

```mermaid
graph LR
  subgraph "Root Level"
    RM["Readme.md"]
    REM["Readme_en.md"]
    RFM["Readme_full.md"]
    RFEM["Readme_full_en.md"]
    GI[".gitignore"]
    HIST["history/"]
  end

  subgraph "history/ (per snapshot)"
    HJ["ReverseEngineering_TIMESTAMP.json"]
    HM["ReverseEngineering_TIMESTAMP.md"]
    HEM["ReverseEngineering_TIMESTAMP_en.md"]
    HFM["ReverseEngineering_TIMESTAMP_full.md"]
    HFEM["ReverseEngineering_TIMESTAMP_full_en.md"]
  end

  HIST --> HJ
  HIST --> HM
  HIST --> HEM
  HIST --> HFM
  HIST --> HFEM

  HJ -->|"rendered as"| HM
  HJ -->|"rendered as"| HEM
  HJ -->|"rendered as"| HFM
  HJ -->|"rendered as"| HFEM
```

Sources: [Readme_full.md:1-35](), [Readme_full_en.md:1-35](), [history/ReverseEngineering_20191231135612.json:1-5](), [history/ReverseEngineering_20191223120344.json:1-5](), [.gitignore:1-2]()

---

# Page: History Snapshots

# History Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/ReverseEngineering_20191223120344.json](history/ReverseEngineering_20191223120344.json)
- [history/ReverseEngineering_20191223120344.md](history/ReverseEngineering_20191223120344.md)
- [history/ReverseEngineering_20191231135612.json](history/ReverseEngineering_20191231135612.json)
- [history/ReverseEngineering_20191231135612.md](history/ReverseEngineering_20191231135612.md)
- [history/ReverseEngineering_20191231135612_en.md](history/ReverseEngineering_20191231135612_en.md)

</details>



This page describes the `history/` directory: what it contains, how snapshot files are named, and the five-file structure produced per snapshot. For an overview of the root-level README files that represent the current state of the collection, see [Navigating the Collection](#2). For the detailed schema of the JSON data files found in each snapshot, see [JSON Data Schema](#4.2).

---

## Purpose

The `history/` directory preserves point-in-time captures of the resource collection. Each capture is called a **snapshot**. A snapshot records the state of a particular topic area (e.g., Windows PE tools, IDA Pro plugins) at a given moment, storing both the raw structured data and all rendered human-readable forms.

---

## What Constitutes a Snapshot

A snapshot is a group of five files that share the same base name. One file is the authoritative JSON data source; the other four are Markdown renderings derived from it. All five files sit directly inside `history/` with no subdirectory nesting.

| File Suffix | Language | Verbosity | Role |
|---|---|---|---|
| _(none)_ `.json` | — | — | Canonical data source |
| _(none)_ `.md` | Chinese | Summary | Partial listing |
| `_en.md` | English | Summary | Partial listing |
| `_full.md` | Chinese | Full | Complete listing |
| `_full_en.md` | English | Full | Complete listing |

Sources: [history/ReverseEngineering_20191231135612.json:1-10](), [history/ReverseEngineering_20191231135612.md:1-26](), [history/ReverseEngineering_20191231135612_en.md:1-26]()

---

## File Naming Convention

Every file in `history/` follows this pattern:

```
ReverseEngineering_{TIMESTAMP}[_full][_en].{ext}
```

| Component | Format | Example |
|---|---|---|
| Prefix | `ReverseEngineering_` | `ReverseEngineering_` |
| Timestamp | `YYYYMMDDHHmmss` | `20191231135612` |
| Full flag | `_full` or absent | `_full` |
| Language flag | `_en` or absent (Chinese) | `_en` |
| Extension | `.json` or `.md` | `.json` |

The `_full` flag, when present, always precedes the `_en` flag. A file without either flag is the Chinese summary variant (or the JSON source when the extension is `.json`).

**Observed snapshots:**

| Timestamp | Topic focus |
|---|---|
| `20191231135612` | Windows: PE tools and DLL injection |
| `20191223120344` | IDA Pro: plugins and scripts |

Sources: [history/ReverseEngineering_20191231135612.json:1-5](), [history/ReverseEngineering_20191223120344.json:1-5]()

---

## Snapshot File Structure

**Diagram: Five files per snapshot, derived from one JSON source**

```mermaid
graph TD
  subgraph "Snapshot: ReverseEngineering_20191231135612"
    J["ReverseEngineering_20191231135612.json\n(canonical data source)"]
    MD["ReverseEngineering_20191231135612.md\nChinese · summary"]
    EN["ReverseEngineering_20191231135612_en.md\nEnglish · summary"]
    FULL["ReverseEngineering_20191231135612_full.md\nChinese · full"]
    FULL_EN["ReverseEngineering_20191231135612_full_en.md\nEnglish · full"]
    J --> MD
    J --> EN
    J --> FULL
    J --> FULL_EN
  end
```

Sources: [history/ReverseEngineering_20191231135612.json:1-10](), [history/ReverseEngineering_20191231135612.md:1-5](), [history/ReverseEngineering_20191231135612_en.md:1-5]()

---

## JSON Source Structure

Each `.json` snapshot file has the following top-level fields:

| Field | Type | Description |
|---|---|---|
| `name` | string | Always `"ReverseEngineering"` |
| `desc` | string | Chinese description of the snapshot scope |
| `header` | string | Markdown link pointing to the English README |
| `top_sec_dict` | object | Hierarchical section tree; keys are integer strings `"0"`, `"1"`, … |

The `top_sec_dict` field is the primary data payload. Its structure is documented in detail on [JSON Data Schema](#4.2).

**Diagram: JSON top-level fields mapped to file locations**

```mermaid
graph LR
  subgraph "ReverseEngineering_20191231135612.json"
    N["name: \"ReverseEngineering\""]
    D["desc: Chinese summary string"]
    H["header: link to Readme_en.md"]
    TSD["top_sec_dict: section tree"]
  end

  TSD --> SEC0["top_sec_dict[\"0\"]\nname: \"Windows\""]
  SEC0 --> SUB0["sub_sec_dict[\"0\"]\nname: \"PE\""]
  SUB0 --> TOOLS["sub_sec_dict[\"0\"]\nname: \"工具\"\ntool_list: [...]"]
  SUB0 --> POSTS["sub_sec_dict[\"1\"]\nname: \"文章\"\npost_list: [...]"]
```

Sources: [history/ReverseEngineering_20191231135612.json:1-14]()

---

## Relationship Between Snapshot Content and Root READMEs

The `history/` snapshots are prior-state captures. The root-level README files (`Readme.md`, `Readme_en.md`, `Readme_full.md`, `Readme_full_en.md`) represent the current state of the collection. The snapshot Markdown files internally link back to the current root-level READMEs rather than being self-contained.

For example, the `desc` field of `ReverseEngineering_20191231135612.json` contains:

> `此页只包含部分内容. [查看完整版](https://github.com/alphaSeclab/awesome-reverse-engineering/blob/master/Readme_full.md)`

Similarly, `ReverseEngineering_20191231135612.md` opens with cross-links to the live repository READMEs, not to sibling snapshot files.

**Diagram: Snapshot files referencing live root READMEs**

```mermaid
graph LR
  subgraph "history/"
    SNAP_MD["ReverseEngineering_20191231135612.md"]
    SNAP_EN["ReverseEngineering_20191231135612_en.md"]
  end
  subgraph "repo root"
    README_FULL["Readme_full.md"]
    README_FULL_EN["Readme_full_en.md"]
    README_CN["Readme.md"]
    README_EN["Readme_en.md"]
  end
  SNAP_MD -->|"links to"| README_FULL
  SNAP_MD -->|"links to"| README_EN
  SNAP_EN -->|"links to"| README_FULL_EN
  SNAP_EN -->|"links to"| README_CN
```

Sources: [history/ReverseEngineering_20191231135612.md:1-30](), [history/ReverseEngineering_20191231135612_en.md:1-30](), [history/ReverseEngineering_20191231135612.json:2-4]()

---

## Content Variation Between Snapshots

Different snapshots cover different topic areas. The `top_sec_dict` root keys shift between snapshots to reflect this.

| Snapshot | `top_sec_dict["0"]["name"]` | Primary topic |
|---|---|---|
| `20191231135612` | `Windows` | PE tools, DLL injection, DLL hijack |
| `20191223120344` | `IDA` | IDA plugins and scripts |

This means each snapshot is a focused slice of the full collection, not a complete copy of it. The `desc` field in the JSON records the scope at capture time (e.g., tool count and article count as of that date).

Sources: [history/ReverseEngineering_20191231135612.json:2-3](), [history/ReverseEngineering_20191223120344.json:2-3]()

---

# Page: JSON Data Schema

# JSON Data Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/ReverseEngineering_20191223120344.json](history/ReverseEngineering_20191223120344.json)
- [history/ReverseEngineering_20191231135612.json](history/ReverseEngineering_20191231135612.json)

</details>



This page documents the structure of the JSON data files stored in the `history/` directory of the repository. These files are the canonical source of all resource data — each Markdown README is derived from one of these JSON files. For information on how snapshots are named and organized on disk, see [History Snapshots](#4.1). For the subject taxonomy that these files encode, see [Resource Categories](#3).

---

## File-Level Structure

Each JSON file contains a single top-level object with four fields.

| Field | Type | Description |
|---|---|---|
| `name` | `string` | Dataset name (always `"ReverseEngineering"`) |
| `desc` | `string` | Markdown-formatted description shown at the top of the README |
| `header` | `string` | Markdown-formatted header line (e.g., a link to the English version) |
| `top_sec_dict` | `object` | Root of the nested section hierarchy |

**Example** ([history/ReverseEngineering_20191231135612.json:1-5]()):

```
{
    "name": "ReverseEngineering",
    "desc": "- 跟逆向有关的资源收集...",
    "header": "[EnglishVersion](...)",
    "top_sec_dict": { ... }
}
```

Sources: [history/ReverseEngineering_20191231135612.json:1-5](), [history/ReverseEngineering_20191223120344.json:1-5]()

---

## Section Hierarchy: `top_sec_dict`

The entire resource taxonomy is encoded in a recursive structure. Both `top_sec_dict` and `sub_sec_dict` follow the same pattern: they are JSON objects whose keys are **numeric strings** (`"0"`, `"1"`, `"2"`, ...) that act as ordered indices.

Each node in the hierarchy is a **section object**. A section object may contain:

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | `string` | Yes | Display name of the section (may be Chinese or English) |
| `desc` | `string` | No | Optional Markdown description for the section |
| `sub_sec_dict` | `object` | No | Nested subsections (same structure as parent) |
| `tool_list` | `array` | No | List of tool entries (leaf node) |
| `post_list` | `array` | No | List of article entries (leaf node) |

A section can be a **branch** (has `sub_sec_dict`) or a **leaf** (has `tool_list` or `post_list`). Some sections are placeholders with only a `name` field and no content yet.

**Section Hierarchy Diagram**

```mermaid
graph TD
    J["JSON file root"]
    J --> N["\"name\": string"]
    J --> D["\"desc\": string"]
    J --> H["\"header\": string"]
    J --> TSD["\"top_sec_dict\": object"]

    TSD --> SEC0["\"0\": section_object"]
    TSD --> SEC1["\"1\": section_object"]
    TSD --> SECN["\"N\": section_object"]

    SEC0 --> SNAME["\"name\": string"]
    SEC0 --> SDESC["\"desc\": string (optional)"]
    SEC0 --> SSUB["\"sub_sec_dict\": object (optional)"]
    SEC0 --> STL["\"tool_list\": array (optional)"]
    SEC0 --> SPL["\"post_list\": array (optional)"]

    SSUB --> SUBSEC0["\"0\": section_object"]
    SUBSEC0 --> SSUB2["\"sub_sec_dict\": object (further nesting)"]
    SUBSEC0 --> STL2["\"tool_list\": array"]
    SUBSEC0 --> SPL2["\"post_list\": array"]
```

Sources: [history/ReverseEngineering_20191231135612.json:5-14](), [history/ReverseEngineering_20191223120344.json:5-15]()

---

## Nesting Depth

The hierarchy can be nested to at least three levels. The following diagram shows the actual key/name paths observed in the two primary snapshot files.

**Observed Hierarchy Paths**

```mermaid
graph LR
    TSD["top_sec_dict"]

    TSD --> W["\"0\": Windows"]
    W --> PE["\"0\": PE"]
    PE --> PE_T["\"0\": 工具 → tool_list"]
    PE --> PE_A["\"1\": 文章 → post_list"]
    W --> DLL["\"1\": DLL"]
    DLL --> DLL_NEW["\"0\": 新添加的"]
    DLL_NEW --> DLL_NT["\"0\": 工具 → tool_list"]
    DLL_NEW --> DLL_NA["\"1\": 文章 → post_list"]
    DLL --> DLL_INJ["\"1\": DLL注入"]

    TSD --> IDA["\"0\": IDA"]
    IDA --> PS["\"0\": 插件&&脚本"]
    PS --> UC["\"1\": 未分类 → tool_list"]
    PS --> SC["\"2\": 结构体&&类"]
    SC --> SC0["\"0\": 未分类 → tool_list"]
    SC --> SC1["\"1\": C++类&&虚表 → tool_list"]
    PS --> SIG["\"6\": 签名(FLIRT等)"]
    SIG --> SIG0["\"0\": 未分类 → tool_list"]
    SIG --> FLIRT["\"1\": FLIRT签名"]
    FLIRT --> FLIRT0["\"0\": 收集 → tool_list"]
    FLIRT --> FLIRT1["\"1\": 生成 → tool_list"]
    SIG --> DIFF["\"2\": Diff&&Match → tool_list"]
```

Sources: [history/ReverseEngineering_20191231135612.json:5-560](), [history/ReverseEngineering_20191223120344.json:5-1420]()

---

## Tool Entry Schema (`tool_list`)

Each element of a `tool_list` array represents one tool, primarily sourced from GitHub but occasionally from Bitbucket or other hosts.

| Field | Type | Notes |
|---|---|---|
| `link` | `string` | Full URL to the repository |
| `star` | `integer` | GitHub star count at time of snapshot |
| `commits` | `integer` \| `null` | Total commit count; `null` for non-GitHub hosts (e.g., Bitbucket) |
| `modify_time` | `string` | ISO 8601-ish datetime of last repository modification |
| `last_release` | `string` | Latest release tag; empty string `""` if no release exists; may contain leading/trailing whitespace |
| `lang` | `string` | Primary language as reported by GitHub; empty string `""` if not detected |

**Example tool entry** ([history/ReverseEngineering_20191231135612.json:15-22]()):

```json
{
    "link": "https://github.com/erocarrera/pefile",
    "star": 877,
    "commits": 428,
    "modify_time": "2019-05-19 20:54:35",
    "last_release": "v2019.4.18",
    "lang": "Python"
}
```

**Edge cases observed:**

| Condition | Example value |
|---|---|
| No release tag | `"last_release": ""` |
| Release tag with whitespace | `"last_release": "\n        v0.5\n      "` |
| Non-GitHub host (Bitbucket) | `"commits": null` |
| Language not detected | `"lang": ""` |

Sources: [history/ReverseEngineering_20191231135612.json:14-559](), [history/ReverseEngineering_20191223120344.json:18-795]()

---

## Article Entry Schema (`post_list`)

Each element of a `post_list` array represents one article, blog post, paper, or video.

| Field | Type | Notes |
|---|---|---|
| `link` | `string` | Full URL to the article (may include URL-encoded characters) |
| `link_clean` | `string` | Simplified URL: protocol stripped, trailing slash removed; may differ in percent-encoding from `link` |
| `time` | `string` | ISO 8601-ish datetime the article was added or published; may include milliseconds |

**Example article entry** ([history/ReverseEngineering_20191231135612.json:563-568]()):

```json
{
    "link": "https://xz.aliyun.com/t/6939",
    "link_clean": "xz.aliyun.com/t/6939",
    "time": "2019-12-18 09:22:05"
}
```

**Observed `time` formats:**

| Format | Example |
|---|---|
| Seconds precision | `"2019-12-18 09:22:05"` |
| Milliseconds precision | `"2019-10-31 07:37:11.238000"` |
| Date only (zeroed time) | `"2019-05-06 00:00:00"` |

**Note on `link_clean` encoding:** In a small number of entries, `link_clean` uses double percent-encoding (`%25xx`) where `link` uses single encoding (`%xx`). This appears to be a data collection artifact.

Sources: [history/ReverseEngineering_20191231135612.json:561-578](), [history/ReverseEngineering_20191231135612.json:963-972]()

---

## Complete Schema Diagram

The diagram below maps the full schema from file root to leaf data fields using the exact key names found in the JSON files.

**Full JSON Schema — Field-Level View**

```mermaid
graph TD
    ROOT["JSON root object"]

    ROOT --> F_name["\"name\": string"]
    ROOT --> F_desc["\"desc\": string"]
    ROOT --> F_header["\"header\": string"]
    ROOT --> F_tsd["\"top_sec_dict\": object"]

    F_tsd --> SEC["section_object (keyed by numeric string)"]

    SEC --> S_name["\"name\": string"]
    SEC --> S_desc["\"desc\": string (optional)"]
    SEC --> S_sub["\"sub_sec_dict\": object (optional, recursive)"]
    SEC --> S_tl["\"tool_list\": array (optional)"]
    SEC --> S_pl["\"post_list\": array (optional)"]

    S_tl --> TOOL["tool entry"]
    TOOL --> T_link["\"link\": string (URL)"]
    TOOL --> T_star["\"star\": integer"]
    TOOL --> T_commits["\"commits\": integer | null"]
    TOOL --> T_mtime["\"modify_time\": string (datetime)"]
    TOOL --> T_rel["\"last_release\": string"]
    TOOL --> T_lang["\"lang\": string"]

    S_pl --> POST["post entry"]
    POST --> P_link["\"link\": string (URL)"]
    POST --> P_lclean["\"link_clean\": string"]
    POST --> P_time["\"time\": string (datetime)"]
```

Sources: [history/ReverseEngineering_20191231135612.json:1-580](), [history/ReverseEngineering_20191223120344.json:1-2110]()