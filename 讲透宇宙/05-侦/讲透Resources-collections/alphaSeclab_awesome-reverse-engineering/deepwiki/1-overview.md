<!-- source: DeepWiki mcp.deepwiki.com · repo alphaSeclab/awesome-reverse-engineering · page 1 Overview · fetched 2026-11-16 -->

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

