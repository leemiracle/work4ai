<!-- source: DeepWiki mcp.deepwiki.com · repo strazzere/android-unpacker · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [AHPL0.pdf](AHPL0.pdf)
- [README.md](README.md)
- [native-unpacker/README.md](native-unpacker/README.md)

</details>



This page describes the **android-unpacker** repository at a high level: its research context, the modules it contains, the Android packers each module targets, and how the modules relate to one another. For detailed implementation documentation, refer to the child pages linked in each module section below.

---

## Background

**android-unpacker** is a research toolkit originally presented at **Defcon 22** under the talk title *"Android Hacker Protection Level 0"*. Its primary goal is to assist in malware reversing and analysis by providing practical unpacking tools targeting several widely-used Android packer/protector products.

The repository is authored by Tim 'diff' Strazzere and licensed under the Apache License 2.0. See [README.md:1-35]() for the full license and disclaimer.

> ⚠️ **Disclaimer:** These tools are intended for education, research, and malware analysis only.

---

## Repository Structure

The repository contains four functional modules and one set of presentation slides.

| Directory | Description | Key Dependencies |
|---|---|---|
| `native-unpacker/` | Native C unpacker (`kisskiss`) for multiple packers | Android NDK, root, ptrace |
| `gdb-scripts/` | Bash scripts for memory dumping via GDB | GDB on device, `adb` on host |
| `hide-qemu/` | LD_PRELOAD library to evade QEMU detection | Android build tools |
| `corellium-android-unpacking/` | Git submodule for automated dynamic unpacking | Corellium platform |
| `AHPL0` | Defcon 22 presentation slides | — |

Sources: [README.md:8-13]()

---

## Module-to-Packer Coverage Matrix

Different modules target overlapping sets of packers. The table below maps each packer/protector to the module(s) that handle it.

| Packer / Protector | `native-unpacker` (kisskiss) | `gdb-scripts` | `hide-qemu` |
|---|---|---|---|
| **Bangcle / SecNeo** | ✅ | ✅ (`playdead.sh`) | — |
| **APKProtect** | ✅ | — | ✅ (QEMU evasion) |
| **LIAPP** | ✅ (prerelease demo) | — | — |
| **Qihoo** | ✅ | — | — |
| **Jiagu** | ✅ | — | — |
| **SecShell** | — | ✅ (`playnice.sh`) | — |

Sources: [README.md:9-13](), [native-unpacker/README.md:7-12]()

---

## Module Relationship Diagram

**Diagram: Module and packer relationships**

```mermaid
graph TD
    repo["android-unpacker (repo)"]

    repo --> kisskiss["native-unpacker/kisskiss"]
    repo --> gdb["gdb-scripts/"]
    repo --> hideqemu["hide-qemu/"]
    repo --> corellium["corellium-android-unpacking/ (submodule)"]

    kisskiss --> p_bangcle["Bangcle/SecNeo"]
    kisskiss --> p_apkprotect["APKProtect"]
    kisskiss --> p_liapp["LIAPP"]
    kisskiss --> p_qihoo["Qihoo"]
    kisskiss --> p_jiagu["Jiagu"]

    gdb --> p_bangcle
    gdb --> p_secshell["SecShell"]

    hideqemu --> p_apkprotect

    corellium --> p_generic["Generic dynamic unpacking"]
```

Sources: [README.md:8-13](), [native-unpacker/README.md:7-12]()

---

## Module Summaries

### `native-unpacker` (kisskiss)

A self-contained native binary that runs directly on the Android device. It uses `ptrace` to attach to a running packed process, scans `/proc/<pid>/maps` for memory regions containing DEX or ODEX magic bytes, and dumps the unpacked DEX/ODEX to disk.

- **Targets:** Bangcle, APKProtect, LIAPP, Qihoo, Jiagu
- **Requires:** Root, NDK for compilation, ARM or x86 device with SELinux disabled or permissive
- **Entry point:** `kisskiss <com.package.name>`

For full details, see [Native Unpacker (kisskiss)](#2).

### `gdb-scripts`

Two Bash scripts that drive GDB over `adb` to locate and dump packed DEX/ODEX from memory.

- `playdead.sh` — targets **Bangcle**; produces `debangcled.dex` via `baksmali`/`smali` post-processing. See [playdead.sh - Bangcle Unpacker](#3.1).
- `playnice.sh` — targets **SecShell**; dumps to `dump.dex`. See [playnice.sh - SecShell Unpacker](#3.2).

For full details, see [GDB Scripts](#3).

### `hide-qemu`

An LD_PRELOAD shared library (`StupidQemuHide`) that intercepts `strlen` calls to suppress APKProtect's QEMU detection heuristic. Activated by setting `wrap.PACKAGE_NAME` via `setprop`.

For full details, see [QEMU Detection Evasion (hide-emu)](#4).

### `corellium-android-unpacking`

A git submodule pointing to an external repository maintained by Corellium. It provides a more comprehensive and automated dynamic unpacking approach compared to the other modules in this repository.

- Submodule configuration: [.gitmodules:1-3]()
- Upstream: `https://github.com/corellium/corellium-android-unpacking`

For full details, see [Corellium Android Unpacking](#5).

---

## High-Level Execution Flow by Approach

**Diagram: Unpacking approach by module**

```mermaid
flowchart LR
    target["Target APK (packed)"]

    target --> native_flow
    target --> gdb_flow
    target --> corellium_flow

    subgraph native_flow["native-unpacker approach"]
        direction TB
        nA["/proc/pid/maps scan"]
        nB["ptrace attach"]
        nC["DEX/ODEX magic scan"]
        nD["dump to /data/local/tmp/"]
        nA --> nB --> nC --> nD
    end

    subgraph gdb_flow["gdb-scripts approach"]
        direction TB
        gA["adb shell + /proc/maps"]
        gB["gdb find DEX_MAGIC / ODEX_MAGIC"]
        gC["gdb dump region"]
        gD["baksmali post-process (Bangcle only)"]
        gA --> gB --> gC --> gD
    end

    subgraph corellium_flow["corellium approach"]
        direction TB
        cA["Corellium virtual device"]
        cB["Automated dynamic analysis"]
        cA --> cB
    end
```

Sources: [README.md:9-13](), [native-unpacker/README.md:1-36]()

---

