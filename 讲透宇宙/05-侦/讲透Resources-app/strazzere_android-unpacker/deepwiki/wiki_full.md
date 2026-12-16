# Page: Overview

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

# Page: Native Unpacker (kisskiss)

# Native Unpacker (kisskiss)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-unpacker/README.md](native-unpacker/README.md)
- [native-unpacker/definitions.h](native-unpacker/definitions.h)
- [native-unpacker/kisskiss.c](native-unpacker/kisskiss.c)
- [native-unpacker/kisskiss.h](native-unpacker/kisskiss.h)

</details>



This page covers the purpose, supported targets, prerequisites, and usage of the `kisskiss` native binary located in `native-unpacker/`. It also provides a high-level map of the code structure to orient new readers.

For a detailed walkthrough of the full execution pipeline, see the [Unpacking Pipeline](#2.1) page. For packer detection heuristics and the `packers` registry, see [Packer Detection and Registry](#2.2). For individual function reference, see the [API Reference](#2.3). For build system details, see the [Build System](#2.4).

---

## What It Does

`kisskiss` is a native Android binary that attaches to a running packed application via `ptrace`, scans its memory for DEX or ODEX magic bytes, and dumps the unpacked bytecode to disk. It is designed to run directly on an Android device as root, after the target APK has already been launched and the packer has decompressed the original DEX into memory.

The general approach:
- Find the target process by package name in `/proc`
- Identify the "clone" task thread (which packers typically do not ptrace, bypassing anti-debug)
- Detect which packer is in use from `/proc/pid/maps`
- Scan memory regions for DEX/ODEX magic bytes
- Dump matching regions to `/data/local/tmp/`

---

## Supported Packers

| Packer | Detection Marker | Memory Filter |
|---|---|---|
| APKProtect v1–5 | `/libAPKProtect` | `.apk@` |
| Bangcle (silly version) | `/app_lib/` | `/app_lib/classes.dex` |
| Bangcle SGMain | `/libsgmain.so` | `/libsgmain_` |
| LIAPP 'Egg' | `/LIAPPEgg` | `LIAPPEgg.dex` |
| Qihoo 'Monster' | `/libprotectClass` | `monster.dex` |
| Jiagu | *(commented out)* | — |
| Unknown/generic | *(no marker found)* | scans all anonymous regions |

Sources: [native-unpacker/definitions.h:1-65](), [native-unpacker/README.md:1-12]()

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Root access | `kisskiss` calls `getuid()` and exits if not 0. See [native-unpacker/kisskiss.c:38-41](). |
| SELinux disabled or permissive | `ptrace` is blocked by SELinux on many modern devices. Use a device or emulator without enforcing SELinux. |
| Android NDK | Required only to compile. |
| Target APK already running | `kisskiss` attaches to a live process; it does not launch the APK itself. |

Sources: [native-unpacker/README.md:13-14](), [native-unpacker/kisskiss.c:38-41]()

---

## Usage

### 1. Compile

```
$ make
```

### 2. Push to Device

```
$ make install abi={armeabi-v7a, arm64-v8a, x86, x86_64}
```

This pushes the binary to `/data/local/tmp/kisskiss` on the device.

### 3. Run

First launch the target APK on the device, then run:

```
$ adb shell ./data/local/tmp/kisskiss com.package.name.to.unpack
```

The unpacker will print progress messages and write dumped files to `/data/local/tmp/` with the `.dumped_odex` suffix.

Sources: [native-unpacker/README.md:15-37](), [native-unpacker/kisskiss.h:21-22]()

---

## Output Files

Dumped files are written to the path constructed as:

```
{static_safe_location}{package_name}{suffix}_{index}
```

Where:
- `static_safe_location` = `/data/local/tmp/` ([native-unpacker/kisskiss.h:21]())
- `suffix` = `.dumped_odex` ([native-unpacker/kisskiss.h:22]())
- `index` = integer starting at 0, incremented per successfully dumped region

Example output path: `/data/local/tmp/com.example.app.dumped_odex_0`

Sources: [native-unpacker/kisskiss.c:112-113](), [native-unpacker/kisskiss.h:21-22]()

---

## High-Level Execution Flow

**Diagram: `main()` control flow in kisskiss.c**

```mermaid
flowchart TD
    A["main(argc, argv)"] --> B["Check root via getuid()"]
    B --> C["get_process_pid(package_name)"]
    C --> D["checkTracer(pid)"]
    D --> E["get_clone_pid(pid)"]
    E --> F["checkTracer(clone_pid)"]
    F --> G["attach_get_memory(clone_pid)"]
    G --> H["determine_packer(clone_pid, mem_file)"]
    H -- "packer found" --> I["find_magic_memory(clone_pid, mem_file, memory, filter)"]
    H -- "NULL: fall back" --> J["attach_get_memory(pid)"]
    J --> K["determine_packer(pid, mem_file)"]
    K --> I
    H -- "Bangle Test match" --> L["switch clone_pid to tracer\nattach_get_memory(tracer)"]
    L --> I
    I --> M["dump_memory() loop\nfor each memory_region"]
    M --> N["ptrace(PTRACE_DETACH, clone_pid)"]
```

Sources: [native-unpacker/kisskiss.c:29-128]()

---

## Code Structure Map

**Diagram: Files, types, and functions in the native-unpacker module**

```mermaid
graph TD
    defH["definitions.h"] --> packerStruct["struct packer\n(name, description, filter, marker)"]
    defH --> packersArray["static packer packers[]"]

    kissH["kisskiss.h"] --> defH
    kissH --> memRegionStruct["struct memory_region\n(start: uint64_t, end: uint64_t)"]
    kissH --> dex_magic["const dex_magic = dex\n0"]
    kissH --> odex_magic["const odex_magic = dey\n036"]
    kissH --> static_safe_location["const static_safe_location = /data/local/tmp/"]
    kissH --> suffix["const suffix = .dumped_odex"]

    kissC["kisskiss.c"] --> kissH
    kissC --> mainFn["main()"]
    kissC --> checkTracerFn["checkTracer(pid)"]
    kissC --> get_process_pidFn["get_process_pid(package_name)"]
    kissC --> get_clone_pidFn["get_clone_pid(service_pid)"]
    kissC --> attach_get_memoryFn["attach_get_memory(pid)"]
    kissC --> determine_packerFn["determine_packer(clone_pid, mem_fd)"]
    kissC --> find_magic_memoryFn["find_magic_memory(clone_pid, mem_fd, memory[], filter)"]
    kissC --> peek_memoryFn["peek_memory(mem_file, address)"]
    kissC --> dump_memoryFn["dump_memory(class_path, mem_fd, region, file_name, ignore_class_path)"]

    determine_packerFn --> packersArray
    peek_memoryFn --> dex_magic
    peek_memoryFn --> odex_magic
    dump_memoryFn --> memRegionStruct
    find_magic_memoryFn --> memRegionStruct
```

Sources: [native-unpacker/kisskiss.h:1-38](), [native-unpacker/definitions.h:1-65](), [native-unpacker/kisskiss.c:1-433]()

---

## Key Constants

| Constant | Value | Purpose |
|---|---|---|
| `dex_magic` | `"dex\n0"` | Prefix identifying a standard DEX file in memory |
| `odex_magic` | `"dey\n036"` | Prefix identifying an ODEX file in memory |
| `static_safe_location` | `"/data/local/tmp/"` | Output directory for dumped files |
| `suffix` | `".dumped_odex"` | File extension appended to dumped output |

Sources: [native-unpacker/kisskiss.h:19-22]()

---

## Relationship to Other Modules

The `kisskiss` native binary covers the same set of packers targeted by the GDB scripts in the `gdb-scripts/` module (see [GDB Scripts](#3)), but differs in approach: `kisskiss` is a self-contained native binary using `ptrace` and direct `/proc/pid/mem` reads, while the GDB scripts rely on a GDB binary already present on the device.

For APKProtect specifically, `kisskiss` should be used together with the `hide-emu` LD_PRELOAD library (see [QEMU Detection Evasion](#4)) when running on an emulator, since APKProtect checks for QEMU and will refuse to unpack otherwise.

Sources: [native-unpacker/kisskiss.c:1-25](), [native-unpacker/README.md:1-37]()

---

# Page: Unpacking Pipeline

# Unpacking Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-unpacker/kisskiss.c](native-unpacker/kisskiss.c)
- [native-unpacker/kisskiss.h](native-unpacker/kisskiss.h)

</details>



This page documents the step-by-step execution flow of `kisskiss`, the native Android unpacker in this repository. It covers every stage from process discovery through memory dumping. For the packer detection heuristics and the `packers` registry specifically, see [Packer Detection and Registry](#2.2). For function signatures and constant definitions, see [API Reference](#2.3).

---

## Overview

`kisskiss` operates entirely at the process-memory level. It locates a running, packed Android application, attaches to a suitable clone task via `ptrace`, reads the process's virtual memory, scans for DEX or ODEX magic bytes, and writes the decrypted bytecode to disk — all without modifying the target process's executable image.

**Entry point:** `main` in [native-unpacker/kisskiss.c:29-128]()  
**Header:** [native-unpacker/kisskiss.h:1-38]()

---

## Full Pipeline Diagram

**Diagram: kisskiss execution pipeline (main stages)**

```mermaid
flowchart TD
    A["main(argc, argv)"] --> B["getuid() == 0 ?"]
    B -- "no" --> BAIL1["exit: not root"]
    B -- "yes" --> C["get_process_pid(package_name)"]
    C -- "not found" --> BAIL2["exit: process not found"]
    C -- "found: pid" --> D["checkTracer(pid)"]
    D --> E["get_clone_pid(pid)"]
    E -- "not found" --> BAIL3["exit: no clone pid"]
    E -- "found: clone_pid" --> F["checkTracer(clone_pid)"]
    F --> G["attach_get_memory(clone_pid)"]
    G -- "error" --> BAIL4["exit: memory attach failed"]
    G -- "mem_file" --> H["determine_packer(clone_pid, mem_file)"]
    H -- "NULL: fallback" --> H2["attach_get_memory(pid)\ndetermine_packer(pid, mem_file)"]
    H -- "Bangle Test" --> H3["attach_get_memory(tracer)\nclone_pid = tracer"]
    H -- "found_packer" --> I
    H2 --> I["find_magic_memory(clone_pid, mem_file, memory[], filter)"]
    H3 --> I
    I -- "found <= 0" --> BAIL5["exit: nothing found"]
    I -- "found > 0" --> J["for each memory_region"]
    J --> K["dump_memory(class_path, mem_file, memory[i], file_name, ignore_class_path)"]
    K --> L["ptrace(PTRACE_DETACH, clone_pid)"]
```

Sources: [native-unpacker/kisskiss.c:29-128]()

---

## Stage 1 — Prerequisites

Before any work begins, `main` enforces two preconditions:

| Check | Code | Failure behaviour |
|---|---|---|
| At least one argument supplied | `argc <= 0` | Print usage, exit 0 |
| Running as root | `getuid() != 0` | Print error, exit -1 |

The first positional argument (`argv[1]`) is taken as the target **package name** (e.g. `com.example.app`).

Sources: [native-unpacker/kisskiss.c:33-44]()

---

## Stage 2 — Process Discovery (`get_process_pid`)

`get_process_pid` iterates every numeric entry under `/proc`, opens `/proc/<entry>/cmdline`, and compares its content against `target_package_name`. The matching entry's directory name is parsed as a `uint32_t` PID and returned. This PID is referred to throughout as the **service PID**.

The function skips `self` and its own PID to avoid false matches.

Sources: [native-unpacker/kisskiss.c:202-242]()

---

## Stage 3 — Anti-Debug Detection (`checkTracer`)

`checkTracer` reads `/proc/<pid>/status` and parses the `TracerPid:` field. A non-zero value means the process is already being traced — a common anti-debugging technique used by some packers. `checkTracer` is called **twice**: once on the service PID and once on the clone PID (after it is found). The return value is the tracer's PID, which is stored for later use in the "Bangle Test" fallback.

```
/proc/<pid>/status
  TracerPid: <N>   → if N != 0, packer is using ptrace-based anti-debug
```

Sources: [native-unpacker/kisskiss.c:130-152]()

---

## Stage 4 — Clone PID Selection (`get_clone_pid`)

Most packers attach `ptrace` to the main process thread to prevent external debuggers from attaching. `get_clone_pid` exploits the Android app lifecycle by targeting the **last task** listed under `/proc/<service_pid>/task/`. That task is typically a worker thread that has never been `ptrace`-attached by the packer.

`get_clone_pid` reads all directory entries under `/proc/<service_pid>/task/` and returns the last one's name as an integer.

Sources: [native-unpacker/kisskiss.c:175-194]()

---

## Stage 5 — ptrace Attachment and Memory File (`attach_get_memory`)

`attach_get_memory` performs two actions in sequence:

1. Calls `ptrace(PTRACE_ATTACH, pid, NULL, NULL)` to pause and take ownership of the target task.
2. Opens `/proc/<pid>/mem` with `O_RDONLY`, returning the resulting file descriptor (`mem_file`).

All subsequent memory reads go through this single `mem_file` descriptor via `pread64`.

**Diagram: attach_get_memory internals**

```mermaid
sequenceDiagram
    participant kisskiss as "main (kisskiss.c)"
    participant kernel as "/proc filesystem"
    participant target as "target process (clone_pid)"

    kisskiss->>target: "ptrace(PTRACE_ATTACH, clone_pid)"
    target-->>kisskiss: "process paused"
    kisskiss->>kernel: "open(/proc/clone_pid/mem, O_RDONLY)"
    kernel-->>kisskiss: "mem_file fd"
```

Sources: [native-unpacker/kisskiss.c:418-432]()

---

## Stage 6 — Packer Detection and Filter Resolution (`determine_packer`)

`determine_packer` scans `/proc/<pid>/maps` line-by-line for known packer `marker` strings defined in the static `packers` array (see [Packer Detection and Registry](#2.2)). The first matching entry causes it to return a pointer to the corresponding `packer` struct.

The `filter` field of the returned `packer` is extracted and passed to the next stage:

```c
char *filter = NULL;
if(found_packer != NULL) {
    filter = found_packer->filter;
}
```

**Special fallback logic in `main`:**

| Condition | Action |
|---|---|
| `determine_packer` returns `NULL` on `clone_pid` | Re-attach to `service_pid` and retry `determine_packer` |
| `found_packer->name == "Bangle Test"` | Switch `clone_pid` to the tracer PID found by `checkTracer` earlier |

Sources: [native-unpacker/kisskiss.c:70-95](), [native-unpacker/kisskiss.c:248-273]()

---

## Stage 7 — Magic Byte Scanning (`find_magic_memory` + `peek_memory`)

`find_magic_memory` iterates `/proc/<clone_pid>/maps` and, for each candidate region, calls `peek_memory` to check for DEX or ODEX magic bytes at the region's start address.

### Region filtering rules

| `extra_filter` value | Regions kept | Regions skipped |
|---|---|---|
| Non-`NULL` (packer-specific) | Lines matching `filter` substring | All other lines |
| `NULL` (generic scan) | Anonymous regions only (no `/` or `[` in line) | Named mappings (files, stack, heap labels) |

The filter-based path accommodates packers like APKProtect that map an odex file by a known path. The anonymous-region path covers packers like Bangcle that decrypt a DEX/ODEX into a private anonymous mapping.

### `peek_memory` logic

`peek_memory` calls `pread64` to read 8 bytes from the given address in `mem_file`, then searches the buffer for `dex_magic` (`"dex\n0"`) or `odex_magic` (`"dey\n036"`). It returns the byte **offset** of the magic within those 8 bytes, `-99` if neither magic is found, or `-1` on a read error.

**Diagram: find_magic_memory and peek_memory control flow**

```mermaid
flowchart TD
    A["find_magic_memory(clone_pid, memory_fd, memory[], extra_filter)"] --> B["open /proc/clone_pid/maps"]
    B --> C["read next maps line"]
    C -- "EOF" --> Z["return found count"]
    C --> D{"extra_filter != NULL ?"}
    D -- "yes" --> E{"line contains filter ?"}
    E -- "no" --> C
    E -- "yes" --> G
    D -- "no" --> F{"line contains / or [ ?"}
    F -- "yes (named region)" --> C
    F -- "no (anonymous)" --> G["parse start/end addresses"]
    G --> H["peek_memory(memory_fd, mem_start)"]
    H --> I["pread64(memory_file, buffer, 8, address)"]
    I --> J{"strstr(buffer, dex_magic) ?"}
    J -- "found" --> K["return offset"]
    J -- "no" --> L{"strstr(buffer, odex_magic) ?"}
    L -- "found" --> K
    L -- "no" --> M["return -99"]
    K --> N["store memory_region(start + offset, end)"]
    M --> C
    N --> C
```

Sources: [native-unpacker/kisskiss.c:282-334](), [native-unpacker/kisskiss.c:338-361](), [native-unpacker/kisskiss.h:19-20]()

---

## Stage 8 — Memory Dumping (`dump_memory`)

For each `memory_region` returned by `find_magic_memory`, `main` builds an output file path:

```
/data/local/tmp/<package_name>.dumped_odex_<index>
```

(`static_safe_location` = `"/data/local/tmp/"`, `suffix` = `".dumped_odex"`)

`dump_memory` then:

1. Allocates a buffer of `(end - start)` bytes.
2. Reads the entire region via `pread64(memory_fd, buffer, size, start)`.
3. Searches the buffer for the dot-separated `class_path` (package name with `.` replaced by `/` via `replaceAll`). This confirms the region contains the app's own DEX, not a system DEX.
4. If `class_path` is found **or** `ignore_class_path == 1` (set when a known packer was detected), writes the buffer to disk with `fwrite`.
5. Returns `1` on success, `0` if the region was skipped as a likely system file, `-1` on error.

| `dump_memory` return | Meaning |
|---|---|
| `1` | Region dumped successfully |
| `0` | Region skipped (no class_path match, probably a system DEX) |
| `-1` | I/O error |

Sources: [native-unpacker/kisskiss.c:367-415](), [native-unpacker/kisskiss.c:104-124](), [native-unpacker/kisskiss.h:21-22]()

---

## Stage 9 — Cleanup

After iterating all candidate regions, `main` closes the memory file descriptor and issues `ptrace(PTRACE_DETACH, clone_pid, NULL, 0)` to resume the target process.

Sources: [native-unpacker/kisskiss.c:125-127]()

---

## Data Flow Summary

**Diagram: data structures flowing between pipeline stages**

```mermaid
flowchart LR
    argv["argv[1] (package_name)"] --> gpp["get_process_pid()"]
    gpp --> pid["uint32_t pid (service_pid)"]
    pid --> gcp["get_clone_pid()"]
    gcp --> cpid["uint32_t clone_pid"]
    cpid --> agm["attach_get_memory()"]
    agm --> mfd["int mem_file (fd to /proc/pid/mem)"]
    cpid --> dp["determine_packer()"]
    mfd --> dp
    dp --> fp["packer* found_packer"]
    fp --> filter["char* filter"]
    filter --> fmm["find_magic_memory()"]
    mfd --> fmm
    cpid --> fmm
    fmm --> mr["memory_region[] (start, end)"]
    mr --> dm["dump_memory()"]
    mfd --> dm
    argv --> dm
    dm --> file["file on /data/local/tmp/"]
```

Sources: [native-unpacker/kisskiss.c:29-128](), [native-unpacker/kisskiss.h:24-27]()

---

# Page: Packer Detection and Registry

# Packer Detection and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-unpacker/definitions.h](native-unpacker/definitions.h)
- [native-unpacker/kisskiss.c](native-unpacker/kisskiss.c)
- [native-unpacker/kisskiss.h](native-unpacker/kisskiss.h)

</details>



## Purpose and Scope

This page documents the packer identification system used by the native unpacker (`kisskiss`): the `packer` struct schema, the static `packers` registry in `definitions.h`, how each packer is detected via `/proc/pid/maps`, and how the detected packer's `filter` field drives subsequent memory scanning.

This page covers detection logic only. For the full unpacking pipeline that consumes the result of detection, see [Unpacking Pipeline](#2.1). For the full API reference of all declared functions and constants, see [API Reference](#2.3).

---

## The `packer` Struct

Every supported packer is described by a single `packer` struct defined in [native-unpacker/definitions.h:7-12]().

| Field | Type | Role |
|---|---|---|
| `name` | `char*` | Human-readable label printed to stdout on detection |
| `description` | `char*` | Longer human-readable description (informational only) |
| `marker` | `char*` | Substring searched in `/proc/pid/maps` lines to **identify** the packer |
| `filter` | `char*` | Substring passed to `find_magic_memory` to **narrow** the memory region search |

The `marker` and `filter` fields serve distinct roles in two separate pipeline stages. A `marker` is a library or path name that appears in the process memory map when a given packer is active. A `filter` narrows which map entries `find_magic_memory` will consider when scanning for DEX/ODEX magic bytes.

Sources: [native-unpacker/definitions.h:7-12]()

---

## The Static `packers` Registry

All supported packers are registered at compile time in the static array `packers[]` in [native-unpacker/definitions.h:14-65](). The array is iterated by `determine_packer` at runtime.

| Entry Name | `marker` (detection) | `filter` (memory scan) |
|---|---|---|
| APKProtect v1->5 | `/libAPKProtect` | `.apk@` |
| Bangcle (?) silly version | `/app_lib/` | `/app_lib/classes.dex` |
| Bangle SGMain version | `/libsgmain.so` | `/libsgmain_` |
| LIAPP 'Egg' (v1->?) | `/LIAPPEgg` | `LIAPPEgg.dex` |
| Qihoo 'Monster' (v1->?) | `/libprotectClass` | `monster.dex` |
| Jiagu | *(commented out)* | *(commented out)* |

The Jiagu entry exists in the source as a comment block [native-unpacker/definitions.h:41-48]() with its `filter` left empty, indicating the memory region anchor for Jiagu had not been reliably determined at time of writing.

Sources: [native-unpacker/definitions.h:14-65]()

---

## `determine_packer`: Detection Logic

`determine_packer` is declared in [native-unpacker/kisskiss.h:34]() and implemented in [native-unpacker/kisskiss.c:248-273]().

**Detection flow diagram:**

```mermaid
flowchart TD
    A["determine_packer(clone_pid, memory_fd)"] --> B["open /proc/clone_pid/maps"]
    B --> C{"file opened?"}
    C -- "no" --> D["return NULL"]
    C -- "yes" --> E["read next line into mem_line"]
    E --> F{"more lines?"}
    F -- "no" --> G["print: nothing found"]
    G --> H["return NULL"]
    F -- "yes" --> I["for i in packers[]"]
    I --> J{"strstr(mem_line, packers[i].marker)"}
    J -- "not found" --> I
    J -- "found" --> K["print packer name"]
    K --> L["return &packers[i]"]
    I -- "exhausted" --> E
```

**Key implementation details:**

- The function opens `/proc/<clone_pid>/maps` directly; no ptrace or memory reads are performed at this stage.
- The outer loop reads one line at a time from the maps file using `fscanf(maps_file, "%[^\n]\n", mem_line)`.
- The inner loop iterates `sizeof(packers) / sizeof(packers[0])` entries and tests each `marker` with `strstr`.
- The function returns a pointer into the static `packers[]` array on the **first** match — iteration stops immediately.
- If no `marker` matches any line, `NULL` is returned, and `find_magic_memory` falls back to scanning all anonymous memory regions.

Sources: [native-unpacker/kisskiss.c:248-273](), [native-unpacker/definitions.h:14-65]()

---

## How `filter` Drives Memory Scanning

Once `determine_packer` returns a `packer*`, the caller in `main` extracts `found_packer->filter` and passes it to `find_magic_memory` as `extra_filter` [native-unpacker/kisskiss.c:92-98]().

**`filter` vs. anonymous-region logic in `find_magic_memory`:**

```mermaid
flowchart TD
    A["find_magic_memory(clone_pid, memory_fd, memory[], extra_filter)"] --> B["open /proc/clone_pid/maps"]
    B --> C["read next map line"]
    C --> D{"extra_filter != NULL?"}
    D -- "yes" --> E{"strstr(mem_line, extra_filter)?"}
    E -- "not found" --> C
    E -- "found" --> H["parse start/end address"]
    D -- "no (anonymous scan)" --> F{"line contains '/' or '['?"}
    F -- "yes (named/special region)" --> C
    F -- "no (anonymous)" --> H
    H --> I["peek_memory for dex/odex magic"]
    I --> J{"offset >= 0?"}
    J -- "yes" --> K["append to memory[] array"]
    K --> C
    J -- "no (-99)" --> C
```

**Behavioral differences based on packer detection:**

| Scenario | `extra_filter` value | Which map entries are scanned |
|---|---|---|
| No packer detected | `NULL` | Anonymous regions only (lines with no `/` or `[`) |
| APKProtect | `.apk@` | Only lines containing `.apk@` |
| Bangcle silly | `/app_lib/classes.dex` | Only lines containing `/app_lib/classes.dex` |
| Bangle SGMain | `/libsgmain_` | Only lines containing `/libsgmain_` |
| LIAPP | `LIAPPEgg.dex` | Only lines containing `LIAPPEgg.dex` |
| Qihoo | `monster.dex` | Only lines containing `monster.dex` |

When `extra_filter` is set and `peek_memory` does not find a DEX/ODEX magic at a matching region, `find_magic_memory` still records the region with offset `0` [native-unpacker/kisskiss.c:317-318](). This allows the tool to dump non-DEX artifacts (such as APK/ZIP/JAR files) that APKProtect references via its `.apk@` entries.

Sources: [native-unpacker/kisskiss.c:282-334](), [native-unpacker/kisskiss.c:92-98]()

---

## Packer-Specific Detection Heuristics

The table below maps each packer to the shared library or file path that serves as its `marker` in the process memory map, along with the rationale.

### APKProtect

- **`marker`**: `/libAPKProtect`
- **`filter`**: `.apk@`
- APKProtect maps its native protection library (`libAPKProtect.so`) into the process. The `.apk@` filter matches the entry APKProtect itself uses internally to locate the embedded `.odex` inside the APK archive, which appears in `/proc/pid/maps` with an `@`-delimited path.

### Bangcle ("silly" variant)

- **`marker`**: `/app_lib/`
- **`filter`**: `/app_lib/classes.dex`
- This variant writes a `classes.dex` into the app's `/app_lib/` directory and maps it directly. Both the marker and filter are path substrings within that directory.

### Bangcle SGMain variant

- **`marker`**: `/libsgmain.so`
- **`filter`**: `/libsgmain_`
- The SGMain variant loads `libsgmain.so`. The filter uses a prefix (`/libsgmain_`) to match the unpacked DEX that this variant writes alongside the library.
- **Special case**: `main` in `kisskiss.c` checks whether `found_packer->name` equals `"Bangle Test"` and, if so, redirects the memory target to the `tracer` PID (the process that was ptracing the service PID) [native-unpacker/kisskiss.c:82-90](). Note: the string comparison is against `"Bangle Test"`, which does not match any current entry's `name` field — this branch appears to be vestigial or reserved.

### LIAPP

- **`marker`**: `/LIAPPEgg`
- **`filter`**: `LIAPPEgg.dex`
- LIAPP maps a DEX file called `LIAPPEgg.dex`. Both the marker and filter key on that filename.

### Qihoo "Monster"

- **`marker`**: `/libprotectClass`
- **`filter`**: `monster.dex`
- Qihoo's packer loads `libprotectClass` and writes a DEX named `monster.dex` into memory. The marker identifies the packer via the native library; the filter locates the unpacked DEX.

### Jiagu (not implemented)

- Commented out in [native-unpacker/definitions.h:41-48]().
- The `filter` field was left empty because the reliable memory region anchor for Jiagu was not determined.

Sources: [native-unpacker/definitions.h:14-65](), [native-unpacker/kisskiss.c:82-90](), [native-unpacker/kisskiss.c:248-273]()

---

## Data Flow: Detection to Dump

The diagram below maps the code symbols involved from packer detection through to the output file path.

```mermaid
flowchart LR
    packers_array["packers[] in definitions.h"] --> determine_packer["determine_packer()"]
    determine_packer -- "returns packer*" --> main_packer["found_packer in main()"]
    main_packer -- "found_packer->filter" --> find_magic_memory["find_magic_memory()"]
    main_packer -- "found_packer->name (Bangle Test check)" --> clone_pid_override["clone_pid = tracer"]
    find_magic_memory -- "memory[] array" --> dump_memory["dump_memory()"]
    dump_memory -- "ignore_class_path = (found_packer != NULL)" --> output_file["static_safe_location + package_name + suffix + index"]
    proc_maps["/proc/pid/maps"] --> determine_packer
    proc_maps --> find_magic_memory
```

Sources: [native-unpacker/kisskiss.c:71-124](), [native-unpacker/definitions.h:7-65](), [native-unpacker/kisskiss.h:19-27]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-unpacker/kisskiss.c](native-unpacker/kisskiss.c)
- [native-unpacker/kisskiss.h](native-unpacker/kisskiss.h)

</details>



This page is the complete reference for the public interface of the `kisskiss` native unpacker module. It covers all constants, the `memory_region` struct, and every function declared in [native-unpacker/kisskiss.h](). Implementation details for each function are in [native-unpacker/kisskiss.c]().

For a walkthrough of how these functions are composed into an end-to-end unpacking pipeline, see [Unpacking Pipeline](#2.1). For documentation on the `packer` struct and the `packers` registry (referenced by `determine_packer`), see [Packer Detection and Registry](#2.2).

---

## Constants

All four constants are declared as `static const char*` in [native-unpacker/kisskiss.h:19-22]().

| Constant | Value | Purpose |
|---|---|---|
| `dex_magic` | `"dex\n0"` | Magic byte prefix identifying a DEX file in memory |
| `odex_magic` | `"dey\n036"` | Magic byte prefix identifying an ODEX file in memory |
| `static_safe_location` | `"/data/local/tmp/"` | Output directory for all dumped files |
| `suffix` | `".dumped_odex"` | Appended to every output filename |

Output filenames are assembled at runtime in `main` as:

```
{static_safe_location}{package_name}{suffix}_{index}
```

For example: `/data/local/tmp/com.example.app.dumped_odex_0`

Sources: [native-unpacker/kisskiss.h:19-22](), [native-unpacker/kisskiss.c:112-113]()

---

## Struct: `memory_region`

Declared in [native-unpacker/kisskiss.h:24-27]().

```
typedef struct {
  uint64_t start;
  uint64_t end;
} memory_region;
```

| Field | Type | Description |
|---|---|---|
| `start` | `uint64_t` | Absolute virtual address where the region of interest begins (already offset-adjusted by `peek_memory`) |
| `end` | `uint64_t` | Absolute virtual address of the end of the mapped region, parsed from `/proc/pid/maps` |

`memory_region` instances are heap-allocated inside `find_magic_memory` and passed as pointers into `dump_memory`. The caller is responsible for the allocation lifetime; they are not freed in the current implementation.

Sources: [native-unpacker/kisskiss.h:24-27](), [native-unpacker/kisskiss.c:322-324]()

---

## Function Reference

### Overview Diagram

The following diagram maps each function to its primary I/O resource and return type.

**Function I/O Map**

```mermaid
flowchart TD
    proc_fs["/proc filesystem"]
    ptrace_api["ptrace() syscall"]
    pread_api["pread64() syscall"]
    file_out["Output file\n(/data/local/tmp/)"]

    get_process_pid["get_process_pid()\nreturns uint32_t pid"]
    get_clone_pid["get_clone_pid()\nreturns uint32_t pid"]
    checkTracer["checkTracer()\nreturns uint32_t tracerpid"]
    attach_get_memory["attach_get_memory()\nreturns int mem_fd"]
    determine_packer["determine_packer()\nreturns packer*"]
    find_magic_memory["find_magic_memory()\nreturns int count"]
    peek_memory["peek_memory()\nreturns off64_t offset"]
    dump_memory["dump_memory()\nreturns int status"]
    checkFd["checkFd()\nreturns int bool"]
    replaceAll["replaceAll()\nvoid"]

    proc_fs --> get_process_pid
    proc_fs --> get_clone_pid
    proc_fs --> checkTracer
    proc_fs --> determine_packer
    proc_fs --> find_magic_memory
    ptrace_api --> attach_get_memory
    attach_get_memory --> peek_memory
    pread_api --> peek_memory
    pread_api --> dump_memory
    find_magic_memory --> dump_memory
    dump_memory --> file_out
```

Sources: [native-unpacker/kisskiss.h:29-38](), [native-unpacker/kisskiss.c:130-432]()

---

### `get_process_pid`

```
uint32_t get_process_pid(const char *target_package_name);
```

Scans `/proc` for a process whose `/proc/<pid>/cmdline` matches `target_package_name` exactly.

| Parameter | Type | Description |
|---|---|---|
| `target_package_name` | `const char*` | Android package name (e.g. `com.example.app`) |

**Returns:** The numeric PID as `uint32_t`, or `-1` on failure (directory unreadable or no match found).

Skips entries named `"self"` and the unpacker's own PID. The matched PID is referred to as `service_pid` throughout the rest of the pipeline.

Sources: [native-unpacker/kisskiss.c:202-242]()

---

### `get_clone_pid`

```
uint32_t get_clone_pid(uint32_t service_pid);
```

Returns the last entry in `/proc/<service_pid>/task/`, which corresponds to the most recently spawned thread (the clone process). The clone is targeted for ptrace attachment because packers typically only apply anti-debug protection to the main thread.

| Parameter | Type | Description |
|---|---|---|
| `service_pid` | `uint32_t` | PID of the main application process |

**Returns:** PID of the clone task as `uint32_t`, or `-1` if the task directory cannot be opened or is empty.

Sources: [native-unpacker/kisskiss.c:175-194]()

---

### `checkTracer`

```
uint32_t checkTracer(uint32_t pid);
```

Reads `/proc/<pid>/status` and extracts the `TracerPid` field. Prints a warning to stdout if the value is non-zero, indicating the process is already being traced (a common anti-debug technique).

| Parameter | Type | Description |
|---|---|---|
| `pid` | `uint32_t` | PID to inspect |

**Returns:** The value of `TracerPid` if non-zero (i.e., a tracer's PID), `0` if untraced, or `-1` if the status file cannot be opened.

This return value is used in `main` to handle the "Bangle Test" packer variant, where `tracer` becomes the new `clone_pid` target.

Sources: [native-unpacker/kisskiss.c:130-152]()

---

### `attach_get_memory`

```
int attach_get_memory(uint32_t pid);
```

Attaches to `pid` using `ptrace(PTRACE_ATTACH, ...)` and opens `/proc/<pid>/mem` in read-only mode.

| Parameter | Type | Description |
|---|---|---|
| `pid` | `uint32_t` | PID to attach to and open memory for |

**Returns:** A valid file descriptor (`int`) for `/proc/<pid>/mem` on success, or `-1` if either the ptrace call or the file open fails.

The returned file descriptor is subsequently passed to `peek_memory` and `dump_memory` as the `memory_fd` / `memory_file` argument.

Sources: [native-unpacker/kisskiss.c:418-432]()

---

### `determine_packer`

```
packer *determine_packer(uint32_t clone_pid, int memory_fd);
```

Scans `/proc/<clone_pid>/maps` line by line and compares each line against the `marker` field of every entry in the static `packers` array (defined in `definitions.h`).

| Parameter | Type | Description |
|---|---|---|
| `clone_pid` | `uint32_t` | PID whose maps file is scanned |
| `memory_fd` | `int` | Open file descriptor for the process memory (currently unused inside this function) |

**Returns:** A pointer to the matching `packer` entry in the static `packers` array, or `NULL` if no known marker is found.

When `NULL` is returned, the caller falls back to scanning all anonymous memory regions for DEX/ODEX magic bytes.

Sources: [native-unpacker/kisskiss.c:248-273]()

---

### `find_magic_memory`

```
int find_magic_memory(uint32_t clone_pid, int memory_fd,
                      memory_region *memory[], char *extra_filter);
```

Iterates `/proc/<clone_pid>/maps` and calls `peek_memory` on each candidate region. Populates the `memory[]` array with heap-allocated `memory_region` structs for every region that passes the filter and contains `dex_magic` or `odex_magic`.

| Parameter | Type | Description |
|---|---|---|
| `clone_pid` | `uint32_t` | PID whose maps are scanned |
| `memory_fd` | `int` | Open file descriptor to the process `/proc/<pid>/mem` |
| `memory[]` | `memory_region**` | Caller-allocated pointer array; entries are filled by this function (max 128) |
| `extra_filter` | `char*` | If non-`NULL`, only map lines containing this substring are considered; if `NULL`, only anonymous regions (lines without `/` or `[`) are considered |

**Returns:** Count of interesting regions found (entries written to `memory[]`), `-1` if the maps file cannot be opened, or `0` if no regions matched.

The special return value `-99` from `peek_memory` (no magic found, no I/O error) is silently swipped; only genuine I/O errors are printed.

Sources: [native-unpacker/kisskiss.c:282-334]()

---

### `peek_memory`

```
off64_t peek_memory(int memory_file, uint64_t address);
```

Reads 8 bytes from `address` in the open memory file and searches for `dex_magic` or `odex_magic` using `strstr`.

| Parameter | Type | Description |
|---|---|---|
| `memory_file` | `int` | File descriptor for `/proc/<pid>/mem` |
| `address` | `uint64_t` | Virtual address to read from |

**Returns:**

| Value | Meaning |
|---|---|
| `>= 0` | Byte offset within the 8-byte buffer where the magic was found |
| `-1` | `pread64` failed or returned fewer than 8 bytes |
| `-99` | Read succeeded but neither `dex_magic` nor `odex_magic` was found |

The non-standard sentinel `-99` distinguishes "no magic" from an actual I/O error. Callers must check for this explicitly.

Sources: [native-unpacker/kisskiss.c:338-361]()

---

### `dump_memory`

```
int dump_memory(char *class_path, int memory_fd,
                memory_region *memory, const char *file_name,
                int ignore_class_path);
```

Reads the entire range `[memory->start, memory->end)` from `memory_fd` using `pread64`, optionally validates that `class_path` is present in the buffer, and writes the buffer to `file_name`.

| Parameter | Type | Description |
|---|---|---|
| `class_path` | `char*` | Package name with `.` replaced by `/` (e.g. `com/example/app`); used to verify the dump is application-specific |
| `memory_fd` | `int` | File descriptor for `/proc/<pid>/mem` |
| `memory` | `memory_region*` | Region to dump |
| `file_name` | `const char*` | Absolute path for the output file |
| `ignore_class_path` | `int` | If `1`, skips the `class_path` presence check and always writes the file (used when a packer is identified) |

**Returns:**

| Value | Meaning |
|---|---|
| `1` | File written successfully |
| `0` | `class_path` not found and `ignore_class_path` is `0`; region treated as a system file and skipped |
| `-1` | `pread64` error, size mismatch, or file write failure |

Sources: [native-unpacker/kisskiss.c:367-415]()

---

### `checkFd`

```
int checkFd(int fd);
```

Tests whether `fd` is a valid open file descriptor using `fcntl(fd, F_GETFD)`.

| Parameter | Type | Description |
|---|---|---|
| `fd` | `int` | File descriptor to validate |

**Returns:** Non-zero (truthy) if the descriptor is valid; `0` if it is not (i.e., `fcntl` returns `-1` and `errno == EBADF`).

> **Note:** In the current `dump_memory` implementation, `checkFd` is referenced without being called correctly — `checkFd < 0` compares the function pointer to zero rather than invoking it ([native-unpacker/kisskiss.c:373]()). This is a known bug in the source.

Sources: [native-unpacker/kisskiss.h:31](), [native-unpacker/kisskiss.c:163-165](), [native-unpacker/kisskiss.c:373]()

---

### `replaceAll`

```
void replaceAll(char *str, char oldChar, char newChar);
```

In-place character substitution across the entire null-terminated string `str`.

| Parameter | Type | Description |
|---|---|---|
| `str` | `char*` | String to modify in place |
| `oldChar` | `char` | Character to replace |
| `newChar` | `char` | Replacement character |

**Returns:** Nothing (`void`).

Used in `main` to convert a package name like `com.example.app` into a class path prefix `com/example/app` before calling `dump_memory`.

Sources: [native-unpacker/kisskiss.c:154-161](), [native-unpacker/kisskiss.c:106]()

---

## Call Graph

The following diagram shows the call relationships between functions as they appear in `main`.

**kisskiss Call Graph**

```mermaid
flowchart TD
    main["main()"]
    gpp["get_process_pid()"]
    gcp["get_clone_pid()"]
    ct["checkTracer()"]
    agm["attach_get_memory()"]
    dp["determine_packer()"]
    fmm["find_magic_memory()"]
    pm["peek_memory()"]
    dm["dump_memory()"]
    ra["replaceAll()"]
    cfd["checkFd()"]

    main --> gpp
    main --> gcp
    main --> ct
    main --> agm
    main --> dp
    main --> fmm
    main --> ra
    main --> dm
    fmm --> pm
    dm --> cfd
```

Sources: [native-unpacker/kisskiss.c:29-128]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-unpacker/Android.mk](native-unpacker/Android.mk)
- [native-unpacker/Makefile](native-unpacker/Makefile)

</details>



This page documents how the `kisskiss` native unpacker binary is compiled and deployed using the Android NDK build system. It covers the two build files in `native-unpacker/`: the wrapper `Makefile` and the NDK build script `Android.mk`. For details on the runtime behavior of the compiled binary, see the Unpacking Pipeline page [2.1](#2.1). For the API surface declared in the source, see the API Reference [2.3](#2.3).

---

## Build Files

Two files govern the build:

| File | Role |
|---|---|
| `native-unpacker/Makefile` | Top-level wrapper; validates environment, invokes `ndk-build`, and handles `install`/`clean` |
| `native-unpacker/Android.mk` | NDK module definition; declares source files, headers, compiler flags, and PIE settings |

---

## Makefile Targets

[native-unpacker/Makefile:1-20]()

| Target | Command | Description |
|---|---|---|
| `all` | `make` or `make all` | Runs `check` then `build` |
| `check` | — | Verifies `ndk-build` is on `PATH`; errors out with a message if not found |
| `build` | `ndk-build NDK_PROJECT_PATH=. APP_BUILD_SCRIPT=./Android.mk` | Compiles the binary via the NDK |
| `install` | `adb push libs/$(abi)/kisskiss /data/local/tmp/` | Pushes the compiled binary to the device |
| `clean` | `rm -rf *.c~ *.h~ obj/` | Removes editor backup files and the NDK `obj/` intermediate directory |

The `check` target uses a shell test against `$(shell which ndk-build)` to guard the build against a missing NDK installation [native-unpacker/Makefile:6-9]().

---

## ABI Selection

The `install` target uses the `abi` variable to locate the correct output directory:

```
adb push libs/$(abi)/kisskiss /data/local/tmp/
```

The default value is `x86_64` [native-unpacker/Makefile:2](). To target a different ABI, override it at invocation time:

```
make install abi=armeabi-v7a
```

The NDK will produce per-ABI binaries under `libs/<abi>/` during the `build` step. The `abi` variable must match one of the ABIs the NDK built for.

---

## Android.mk — Module Definition

[native-unpacker/Android.mk:1-23]()

The `Android.mk` script defines a single executable module named `kisskiss`.

### Module Configuration

| Variable | Value | Purpose |
|---|---|---|
| `LOCAL_MODULE` | `kisskiss` | Output binary name |
| `LOCAL_MODULE_TAGS` | `optional` | Marks the module as non-mandatory in larger Android builds |
| `LOCAL_SRC_FILES` | `kisskiss.c` | Single C translation unit compiled into the binary |
| `LOCAL_C_INCLUDE` | `kisskiss.h`, `definitions.h` | Header files included in the build |
| `TARGET_PIE` | `true` | NDK-level PIE target flag |
| `NDK_APP_PIE` | `true` | Application-level PIE flag |
| `LOCAL_CFLAGS` | `-fPIE` | Compiler flag for position-independent executable |
| `LOCAL_LDFLAGS` | `-fPIE -pie` | Linker flags for PIE binary |

[native-unpacker/Android.mk:3-4]() set the PIE flags at the project level; [native-unpacker/Android.mk:18-19]() reinforce them at the module level.

### PIE Configuration

The binary is built as a Position-Independent Executable (PIE). The comment in `Android.mk` states this allows execution on **android-16 and later** [native-unpacker/Android.mk:17](). PIE is required for modern Android versions but the flags are set explicitly here to ensure compatibility across a range of API levels.

---

## Build Flow

**Build and Deploy Flow**

```mermaid
flowchart TD
    A["make all"] --> B["check target"]
    B --> C{"ndk-build in PATH?"}
    C -- "No" --> D["$(error ...)"]
    C -- "Yes" --> E["build target"]
    E --> F["ndk-build\nNDK_PROJECT_PATH=.\nAPP_BUILD_SCRIPT=./Android.mk"]
    F --> G["Android.mk\n(module: kisskiss)"]
    G --> H["Compiles kisskiss.c\nwith -fPIE"]
    H --> I["libs/x86_64/kisskiss\n(or other ABI)"]
    I --> J["make install abi=..."]
    J --> K["adb push\nlibs/abi/kisskiss\n/data/local/tmp/"]
```

Sources: [native-unpacker/Makefile:1-20](), [native-unpacker/Android.mk:1-23]()

---

## File and Symbol Map

**Build Artifact Relationships**

```mermaid
flowchart LR
    MK["native-unpacker/Makefile"] -->|"invokes"| NB["ndk-build"]
    NB -->|"reads"| AMK["native-unpacker/Android.mk"]
    AMK -->|"LOCAL_SRC_FILES"| SRC["kisskiss.c"]
    AMK -->|"LOCAL_C_INCLUDE"| H1["kisskiss.h"]
    AMK -->|"LOCAL_C_INCLUDE"| H2["definitions.h"]
    AMK -->|"LOCAL_MODULE=kisskiss"| BIN["libs/$(abi)/kisskiss"]
    MK -->|"adb push"| DEST["/data/local/tmp/kisskiss"]
    BIN --> DEST
```

Sources: [native-unpacker/Android.mk:8-13](), [native-unpacker/Makefile:14-15]()

---

## Prerequisites

- **Android NDK** must be installed and `ndk-build` must be on the system `PATH`. The `check` target enforces this [native-unpacker/Makefile:6-9]().
- **`adb`** must be available and a device/emulator must be connected for the `install` target.
- The target device must have `/data/local/tmp/` writable and the process running `kisskiss` must have root access. Runtime environment requirements are covered in [2](#2).

---

# Page: GDB Scripts

# GDB Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gdb-scripts/playdead.sh](gdb-scripts/playdead.sh)
- [gdb-scripts/playnice.sh](gdb-scripts/playnice.sh)

</details>



This page covers the `gdb-scripts/` module: its purpose, dependencies, target packers, and the general strategy shared by its two shell scripts. For detailed documentation of each script's individual logic, see [playdead.sh - Bangcle Unpacker](#3.1) and [playnice.sh - SecShell Unpacker](#3.2). For the alternative native unpacking approach that requires no `gdb` dependency, see [Native Unpacker (kisskiss)](#2).

---

## Purpose

The `gdb-scripts/` module provides two Bash scripts that unpack Android applications protected by Bangcle and SecShell at runtime. Rather than running a compiled binary on the device, these scripts drive `gdb` remotely over `adb` to locate and extract the decrypted DEX or ODEX from the target process's memory.

---

## Dependencies

Both scripts share the same dependency set.

| Dependency | Location | Role |
|---|---|---|
| `adb` | Host machine `$PATH` | Device communication, file transfer |
| `gdb` (Android build) | `/data/local/tmp/gdb` on device | Memory inspection and dumping |
| Root access | Device | `su -c` used for `/proc` access and `gdb --pid` attach |
| Target app | Installed and **running** | Scripts attach to a live process |

> **Note:** `gdb` must be a device-compatible binary copied to `/data/local/tmp/` before running either script. This is a manual prerequisite and is not automated by the scripts.

Sources: [gdb-scripts/playdead.sh:1-18](), [gdb-scripts/playnice.sh:1-17]()

---

## Target Packers

| Script | Target Packer | Magic Bytes Searched | Output File |
|---|---|---|---|
| `playdead.sh` | Bangcle | `dey\n036` (ODEX) | `debangcled.dex` |
| `playnice.sh` | SecShell | `dex\n035` (DEX) | `dump.dex` |

Sources: [gdb-scripts/playdead.sh:21-21](), [gdb-scripts/playnice.sh:15-15](), [README.md:10-10]()

---

## General Approach

Both scripts follow the same high-level strategy:

1. **Resolve the target PID** — query `adb shell ps` for the package name to get `SERVICE_PID`.
2. **Resolve the clone task** — read `/proc/$SERVICE_PID/task/` and take the last entry (`tail -1`) as the `CLONE` task ID. Packed apps typically spawn a worker thread that holds the decrypted payload.
3. **Scan anonymous memory regions** — iterate lines in `/proc/$CLONE/maps`, filtering out any line that contains a `/` (i.e. file-backed mappings). Only anonymous regions are candidates.
4. **Locate the magic bytes** — use `gdb` to peek or search each anonymous region for the ODEX or DEX magic header.
5. **Dump the region** — once located, use `gdb`'s `dump memory` command to write the region to `/data/local/tmp/`.
6. **Pull and post-process** — `adb pull` the dump to the host; `playdead.sh` additionally runs `baksmali` and `smali` to convert ODEX → DEX.

**Diagram: Shared Execution Flow**

```mermaid
flowchart TD
    A["adb shell ps | grep PACKAGE"]
    B["SERVICE_PID resolved"]
    C["ls /proc/SERVICE_PID/task/ | tail -1"]
    D["CLONE task ID resolved"]
    E["cat /proc/CLONE/maps"]
    F["Filter: line contains '/'?"]
    G["Skip (file-backed region)"]
    H["Anonymous region candidate"]
    I["gdb: peek or find magic bytes"]
    J{"Magic found?"}
    K["gdb: dump memory to /data/local/tmp/"]
    L["adb pull dump file"]
    M["Post-process (playdead only: baksmali + smali)"]
    N["Output DEX/ODEX"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "yes" --> G
    F -- "no" --> H
    H --> I
    I --> J
    J -- "no" --> E
    J -- "yes" --> K
    K --> L
    L --> M
    M --> N
```

Sources: [gdb-scripts/playdead.sh:24-93](), [gdb-scripts/playnice.sh:21-69]()

---

## Script Comparison

The two scripts differ primarily in how they detect the magic bytes and what format they expect.

**Diagram: Script-to-Code Entity Map**

```mermaid
flowchart LR
    subgraph "gdb-scripts/"
        PD["playdead.sh"]
        PN["playnice.sh"]
    end

    subgraph "playdead.sh internals"
        GMA["get_memory_address()"]
        GC["get_clone()"]
        DM["dump_memory()"]
        PM["peek_memory()"]
        OM["ODEX_MAGIC = 'dey\\n036'"]
    end

    subgraph "playnice.sh internals"
        DX["DEX_MAGIC = 'dex\\n035'"]
        FS["FOUND_STR = 'pattern found.'"]
        GF["gdb find command"]
        GD["gdb dump memory command"]
    end

    PD --> GMA
    PD --> GC
    PD --> DM
    PD --> PM
    PD --> OM

    PN --> DX
    PN --> FS
    PN --> GF
    PN --> GD
```

| Attribute | `playdead.sh` | `playnice.sh` |
|---|---|---|
| Target packer | Bangcle | SecShell |
| Magic constant | `ODEX_MAGIC` (`dey\n036`) | `DEX_MAGIC` (`dex\n035`) |
| Detection method | `gdb x/s` peek + string compare (`peek_memory`) | `gdb find` command + check for `"pattern found."` |
| Helper functions | `get_memory_address`, `get_clone`, `dump_memory`, `peek_memory` | Inline logic only |
| Post-processing | `baksmali` → `smali` → `debangcled.dex` | None; outputs `dump.dex` directly |
| Framework files needed | Yes (`framework/` directory) | No |

Sources: [gdb-scripts/playdead.sh:21-58](), [gdb-scripts/playnice.sh:15-16](), [gdb-scripts/playnice.sh:36-43]()

---

## Relationship to Other Modules

The GDB scripts and the native unpacker ([kisskiss](#2)) address overlapping packers from different angles.

```mermaid
flowchart TD
    subgraph "Host"
        ADB["adb (host)"]
        BAKSMALI["baksmali / smali (host)"]
    end

    subgraph "Device"
        GDB["/data/local/tmp/gdb"]
        PROC["/proc/CLONE/maps"]
        MEM["Process memory (anonymous regions)"]
    end

    subgraph "gdb-scripts/"
        PD["playdead.sh (Bangcle)"]
        PN["playnice.sh (SecShell)"]
    end

    PD -- "adb shell su -c" --> GDB
    PN -- "adb shell su -c" --> GDB
    GDB -- "reads" --> PROC
    GDB -- "dumps" --> MEM
    PD -- "adb pull" --> ADB
    PN -- "adb pull" --> ADB
    PD -- "invokes" --> BAKSMALI
```

Sources: [README.md:9-13](), [gdb-scripts/playdead.sh:81-83](), [gdb-scripts/playnice.sh:54-59]()

---

# Page: playdead.sh - Bangcle Unpacker

# playdead.sh - Bangcle Unpacker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb-scripts/playdead.sh](gdb-scripts/playdead.sh)

</details>



## Purpose and Scope

This page documents `gdb-scripts/playdead.sh`, a Bash script that unpacks Bangcle-protected Android APKs by attaching to a running process via GDB, locating the in-memory ODEX image, dumping it, and converting it to a plain DEX file.

The script is one of two scripts in the `gdb-scripts` module. For the SecShell unpacker that follows a similar approach but targets DEX_MAGIC instead of ODEX_MAGIC, see [playnice.sh - SecShell Unpacker](#3.2). For the native C alternative that handles Bangcle and other packers without GDB, see [Native Unpacker (kisskiss)](#2).

---

## Prerequisites

The script documents its own assumptions at [gdb-scripts/playdead.sh:6-18]().

| Requirement | Detail |
|---|---|
| Single connected ADB device | `adb` resolves to exactly one target |
| `framework/` directory on host | Contains `/system/framework/` files copied from the target device, used by `baksmali` for deodexing |
| Root access on device | Required for `su -c cat /proc/.../maps` and GDB attachment |
| GDB binary on device | Must be present at `/data/local/tmp/gdb` |
| `baksmali` and `smali` on host | Expected at `~/bin/baksmali-2.0.3.jar` and `~/bin/smali-2.0.3.jar` |
| Target APK installed and running | `SERVICE_PID` is resolved at script startup |

---

## Key Variables

| Variable | Set At | Value |
|---|---|---|
| `PACKAGE` | [line 20]() | First argument: package name (e.g. `com.example.app`) |
| `ODEX_MAGIC` | [line 21]() | `dey\n036` — the ODEX file magic bytes |
| `SERVICE_PID` | [line 22]() | PID of the target process, resolved via `adb shell ps` |
| `CLONE` | Inside `get_memory_address` / main block | Last task ID from `/proc/$SERVICE_PID/task/` |
| `MEM_LINE` | Set by `get_memory_address` | Raw `address_start-address_end` string from `/proc/maps` |
| `MEMORY_START` | Derived from `MEM_LINE` | Start address of the ODEX region |
| `MEMORY_END` | Derived from `MEM_LINE` | End address of the ODEX region |

---

## Function Reference

### `get_clone()`

[gdb-scripts/playdead.sh:47-50]()

Reads the task list from `/proc/$SERVICE_PID/task/` and returns the **last** entry using `tail -1`. In Bangcle-protected processes, the DEX is decrypted in a cloned child thread. GDB must attach to this clone rather than the parent to successfully access the relevant memory.

### `peek_memory()`

[gdb-scripts/playdead.sh:56-58]()

Runs GDB in batch mode attached to `$CLONE`, executes `x/s 0x$MEMORY_START` (examine memory as string), then extracts the first 8 characters of the result. This 8-character value is compared against `ODEX_MAGIC` (`dey\n036`) to identify an ODEX header in memory.

### `get_memory_address()`

[gdb-scripts/playdead.sh:24-45]()

Streams `/proc/$SERVICE_PID/maps` line by line. For each line that **does not contain a `/`** (i.e., anonymous, non-file-backed regions), it extracts the start address and calls `peek_memory()`. When `peek_memory()` returns a value matching `ODEX_MAGIC`, the function prints the matched `address_start-address_end` string and exits the loop.

### `dump_memory()`

[gdb-scripts/playdead.sh:52-54]()

Runs GDB in batch mode attached to `$CLONE` and executes `dump memory /data/local/tmp/dump.odex 0x$MEMORY_START 0x$MEMORY_END`, writing the entire ODEX region to disk on the device.

---

## Execution Flow

**Title: playdead.sh Full Execution Flow**

```mermaid
flowchart TD
    A["Start: PACKAGE = $1"] --> B["Resolve SERVICE_PID via adb shell ps | grep PACKAGE"]
    B --> C{"SERVICE_PID found?"}
    C -- "No" --> Z1["echo: Unable to find pid"]
    C -- "Yes" --> D["Call get_memory_address()"]

    subgraph "get_memory_address()"
        D1["Call get_clone()"] --> D2["Stream /proc/SERVICE_PID/maps"]
        D2 --> D3{"Line has no '/'? (anonymous region)"}
        D3 -- "No" --> D2
        D3 -- "Yes" --> D4["Extract MEMORY_START from line"]
        D4 --> D5["Call peek_memory()"]
        D5 --> D6{"peeked == ODEX_MAGIC?"}
        D6 -- "No" --> D2
        D6 -- "Yes" --> D7["Return MEM_LINE"]
    end

    subgraph "get_clone()"
        E1["adb shell ls /proc/SERVICE_PID/task/ | tail -1"] --> E2["Return CLONE task ID"]
    end

    subgraph "peek_memory()"
        F1["gdb --batch --pid CLONE -ex 'x/s 0xMEMORY_START'"] --> F2["Cut first 8 chars of output"]
        F2 --> F3["Return candidate magic bytes"]
    end

    D --> MEM_CHECK{"MEM_LINE found?"}
    MEM_CHECK -- "No" --> Z2["echo: Unable to find memory region"]
    MEM_CHECK -- "Yes" --> G["Resolve MEMORY_START, MEMORY_END from MEM_LINE"]
    G --> H["Call get_clone() for CLONE"]
    H --> I["Call dump_memory()"]

    subgraph "dump_memory()"
        I1["gdb --batch --pid CLONE -ex 'dump memory /data/local/tmp/dump.odex 0xSTART 0xEND'"]
    end

    I --> J["adb pull /data/local/tmp/dump.odex"]
    J --> K["baksmali -x dump.odex -d framework/ -o temp-smali"]
    K --> L["smali temp-smali -o debangcled.dex"]
    L --> M["rm -rf temp-smali/ dump.odex"]
    M --> N["Done: debangcled.dex produced"]
```

Sources: [gdb-scripts/playdead.sh:1-93]()

---

## ODEX Region Detection Logic

Bangcle decrypts the protected DEX into an anonymous memory region (one that is not backed by a file on disk). The script identifies this region by iterating `/proc/$SERVICE_PID/maps` and skipping any line that contains a `/` character — those are file-backed mappings. Anonymous regions are tested by reading 8 bytes at the region's start address with GDB and comparing against the ODEX magic `dey\n036`.

**Title: Anonymous Region Filtering vs. File-Backed Region Filtering**

```mermaid
flowchart LR
    subgraph "/proc/SERVICE_PID/maps lines"
        L1["/dev/ashmem/dalvik-heap"]
        L2["/data/app/com.example.app-1.apk"]
        L3["(anonymous mapping - no path)"]
        L4["/system/lib/libc.so"]
    end

    L1 -- "contains '/'" --> SKIP["Skipped"]
    L2 -- "contains '/'" --> SKIP
    L4 -- "contains '/'" --> SKIP
    L3 -- "no '/' in line" --> CHECK["peek_memory() called"]
    CHECK --> CMP{"first 8 bytes == 'dey\\n036'?"}
    CMP -- "Yes" --> FOUND["Region selected for dump"]
    CMP -- "No" --> SKIP2["Continue scanning"]
```

Sources: [gdb-scripts/playdead.sh:29-44]()

---

## CLONE Task Targeting

Bangcle runs its decryption in a cloned task. GDB must attach to this task to access the decrypted memory. `get_clone()` selects the **last** entry in `/proc/$SERVICE_PID/task/`, which corresponds to the most recently spawned thread. This is the thread that holds the decrypted ODEX in memory.

[gdb-scripts/playdead.sh:47-50]()

`CLONE` is resolved **twice**: once inside `get_memory_address()` at the start of its loop (though only `MEMORY_START` is used from within the loop), and once in the main block before calling `dump_memory()` [gdb-scripts/playdead.sh:70]().

---

## Post-Processing Pipeline

After dumping, the raw ODEX image is converted to a standard DEX using two tools:

| Step | Tool | Input | Output |
|---|---|---|---|
| Pull from device | `adb pull` | `/data/local/tmp/dump.odex` | `dump.odex` (local) |
| Deodex | `baksmali-2.0.3.jar` with `-x` flag | `dump.odex` + `framework/` | `temp-smali/` directory |
| Re-dex | `smali-2.0.3.jar` | `temp-smali/` | `debangcled.dex` |
| Cleanup | `rm -rf` | `temp-smali/`, `dump.odex` | — |

The `-x` flag to `baksmali` instructs it to deodex the ODEX file using the framework classes in `framework/` for type resolution. The result is a `debangcled.dex` file that can be inspected with standard Android reverse-engineering tools.

Sources: [gdb-scripts/playdead.sh:78-85]()

---

## Compatibility Notes

The script header notes [gdb-scripts/playdead.sh:15-18]() that:

- Older Bangcle samples may require Android 4.3 or lower.
- Samples produced around July 2014 were verified to work on Android 4.4.

The script was developed as part of the Defcon 22 research project "Android Hacker Protection Level 0". See the [Overview](#1) page for context on the full repository.

---

# Page: playnice.sh - SecShell Unpacker

# playnice.sh - SecShell Unpacker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gdb-scripts/playnice.sh](gdb-scripts/playnice.sh)

</details>



## Purpose and Scope

This page documents `playnice.sh`, a Bash script in the `gdb-scripts` module that unpacks **SecShell**-protected Android APKs. It locates the decrypted DEX image in the target process's memory at runtime and dumps it to `dump.dex` on the host machine.

`playnice.sh` is structurally similar to the Bangcle unpacker described in [playdead.sh - Bangcle Unpacker](#3.1), but differs in two key ways: it scans for a DEX header rather than an ODEX header, and it uses `gdb`'s built-in `find` command rather than manual memory peeking to locate the magic bytes. For an overview of both scripts and their shared dependencies, see [GDB Scripts](#3).

---

## Prerequisites

| Requirement | Details |
|---|---|
| `adb` | Available on the host machine in `PATH` |
| `gdb` binary | Deployed to `/data/local/tmp/` on the device |
| Root access | Required to read `/proc/<pid>/task/` and `/proc/<pid>/maps` |
| Running target | The protected app must already be executing on the device |

The script takes a single argument: the package name of the target application.

Sources: [gdb-scripts/playnice.sh:1-13]()

---

## Variables and Constants

| Variable | Value / Source | Role |
|---|---|---|
| `PACKAGE` | `$1` (script argument) | Package name to search for in `ps` output |
| `DEX_MAGIC` | `'dex\n035'` | Magic bytes marking the start of a DEX header |
| `FOUND_STR` | `'pattern found.'` | Substring emitted by `gdb find` on success |
| `SERVICE_PID` | Parsed from `adb shell ps` | PID of the main app process |
| `CLONE` | Parsed from `/proc/$SERVICE_PID/task/` | Task ID of the clone thread to attach to |
| `DEX_START` | Set when `gdb find` succeeds | Address where the DEX header was found |

`DEX_MAGIC` (`dex\n035`) is the standard DEX file magic — compare this to `playdead.sh`, which uses an ODEX magic constant instead.

Sources: [gdb-scripts/playnice.sh:14-19]()

---

## Execution Flow

**Diagram: playnice.sh execution pipeline**

```mermaid
flowchart TD
    A["Start: PACKAGE=\$1"] --> B["adb shell ps | grep \$PACKAGE\n→ SERVICE_PID"]
    B --> C{"SERVICE_PID\nnon-empty?"}
    C -- No --> Z["echo 'Unable to find pid'"]
    C -- Yes --> D["ls /proc/\$SERVICE_PID/task/ | tail -1\n→ CLONE"]
    D --> E["cat /proc/\$CLONE/maps\n(iterate lines)"]
    E --> F{"Line contains\n'/' (file-backed)?"}
    F -- Yes --> E
    F -- No --> G["Extract MEMORY_START,\nMEMORY_END from line"]
    G --> H["gdb --batch --pid \$CLONE\n-ex 'find 0x\$MEMORY_START, 0x\$MEMORY_END, \"\$DEX_MAGIC\"'"]
    H --> I{"Output contains\n'pattern found.'?"}
    I -- No --> E
    I -- Yes --> J["DEX_START = first line of gdb output"]
    J --> K{"DEX_START\nnon-empty?"}
    K -- No --> Y["echo 'Unable to find memory region'"]
    K -- Yes --> L["gdb --batch --pid \$CLONE\n-ex 'dump memory /data/local/tmp/dump.dex \$DEX_START 0x\$MEMORY_END'"]
    L --> M["adb pull /data/local/tmp/dump.dex"]
    M --> N["adb shell rm /data/local/tmp/dump.dex"]
```

Sources: [gdb-scripts/playnice.sh:21-69]()

---

## Step-by-Step Breakdown

### 1. Process Discovery

```
SERVICE_PID=`adb shell "ps" | grep $PACKAGE | head -1 | tr -s ' ' | cut -d ' ' -f 2`
```

`adb shell ps` output is filtered by the package name. The second whitespace-delimited field (PID column) is extracted. `head -1` ensures only the first matching process is used if multiple exist.

Sources: [gdb-scripts/playnice.sh:17]()

---

### 2. Clone Task Resolution

```
CLONE=$(adb shell su -c "ls /proc/$SERVICE_PID/task/" | tail -1 | tr -d "\r")
```

SecShell-packed apps spawn a clone thread that holds the decrypted DEX in memory. The last entry from `/proc/$SERVICE_PID/task/` is used as the target task ID (`CLONE`). This is the same strategy used by `playdead.sh`.

Sources: [gdb-scripts/playnice.sh:24-25]()

---

### 3. Anonymous Region Filtering

```bash
for line in $(adb shell su -c "cat /proc/$CLONE/maps"); do
    if [[ $line != */* ]]
    then
        ...
    fi
done
```

Each line of `/proc/$CLONE/maps` is inspected. Lines containing a `/` character are file-backed mappings (e.g., `.so` libraries, APK file mappings) and are skipped. Only **anonymous** mappings — those without a backing file path — are candidates, since the decrypted DEX resides in an anonymous heap/mmap region.

Sources: [gdb-scripts/playnice.sh:27-45]()

---

### 4. Address Extraction

For each anonymous region, the address range is parsed:

```bash
MEM_LINE=`echo -n $MEM_LINE | cut -c1-17`
MEMORY_START=`echo -n $MEM_LINE | cut -d'-' -f1`
MEMORY_END=`echo -n $MEM_LINE | cut -d'-' -f2`
```

`cut -c1-17` trims the line to the first 17 characters, isolating the `xxxxxxxx-xxxxxxxx` address range field. The `-` delimiter then splits start and end.

Sources: [gdb-scripts/playnice.sh:31-33]()

---

### 5. DEX Magic Search via `gdb find`

```bash
FOUND=($(adb shell su -c "/data/local/tmp/gdb --batch --pid $CLONE \
    -ex 'find 0x$MEMORY_START, 0x$MEMORY_END, \"$DEX_MAGIC\"'" | tail -2))
```

`gdb`'s `find` command scans a memory range for a byte pattern. The last two lines of output are captured:
- `${FOUND[0]}` — the address where the pattern was found (if any)
- `${FOUND[1]}` — the status line (e.g., `1 pattern found.`)

```bash
echo ${FOUND[1]} | grep -q $FOUND_STR
if [[ $? -eq 0 ]]; then
    DEX_START=$(echo ${FOUND[0]} | tr -d "\r")
    break
fi
```

If `FOUND_STR` (`pattern found.`) appears in the status line, `DEX_START` is set and the loop breaks immediately.

This is the primary architectural difference from `playdead.sh`, which uses a `peek_memory` loop to manually scan for ODEX magic rather than delegating the search to `gdb find`.

Sources: [gdb-scripts/playnice.sh:36-44]()

---

### 6. Memory Dump

```bash
blah=$(adb shell su -c "/data/local/tmp/gdb --batch --pid $CLONE \
    -ex 'dump memory /data/local/tmp/dump.dex $DEX_START 0x$MEMORY_END'")
```

Once `DEX_START` is known, `gdb`'s `dump memory` command writes the bytes from `DEX_START` to the end of the containing anonymous region (`MEMORY_END`) into `/data/local/tmp/dump.dex` on the device.

The script then retrieves the file with `adb pull` and removes it from the device.

Sources: [gdb-scripts/playnice.sh:54-60]()

---

## Comparison with playdead.sh

**Diagram: playnice.sh vs playdead.sh - structural comparison**

```mermaid
flowchart LR
    subgraph "playdead.sh (Bangcle)"
        pd1["SERVICE_PID via ps"] --> pd2["CLONE via /proc/task/"]
        pd2 --> pd3["Anonymous /proc/maps regions"]
        pd3 --> pd4["peek_memory loop\n(manual ODEX magic scan)"]
        pd4 --> pd5["gdb dump memory → odex file"]
        pd5 --> pd6["baksmali + smali\n→ debangcled.dex"]
    end

    subgraph "playnice.sh (SecShell)"
        pn1["SERVICE_PID via ps"] --> pn2["CLONE via /proc/task/"]
        pn2 --> pn3["Anonymous /proc/maps regions"]
        pn3 --> pn4["gdb find\n(DEX_MAGIC='dex\\n035')"]
        pn4 --> pn5["gdb dump memory → dump.dex"]
    end
```

| Aspect | `playdead.sh` (Bangcle) | `playnice.sh` (SecShell) |
|---|---|---|
| Target packer | Bangcle | SecShell |
| Magic searched | ODEX magic | `dex\n035` (DEX magic) |
| Search mechanism | `peek_memory` loop | `gdb find` command |
| Output file | `odex` → `debangcled.dex` | `dump.dex` (direct) |
| Post-processing | `baksmali` + `smali` rebuild | None |

Sources: [gdb-scripts/playnice.sh:6-10](), [gdb-scripts/playnice.sh:15-16](), [gdb-scripts/playnice.sh:36](), [gdb-scripts/playnice.sh:54]()

---

## Data Flow

**Diagram: Data entities and the gdb commands that operate on them**

```mermaid
sequenceDiagram
    participant Host as "Host (bash)"
    participant ADB as "adb shell"
    participant Proc as "/proc/\$CLONE"
    participant GDB as "/data/local/tmp/gdb"
    participant FS as "/data/local/tmp/dump.dex"

    Host->>ADB: ps | grep \$PACKAGE
    ADB-->>Host: SERVICE_PID
    Host->>ADB: ls /proc/\$SERVICE_PID/task/
    ADB-->>Host: CLONE
    Host->>ADB: cat /proc/\$CLONE/maps
    ADB-->>Host: map lines (MEMORY_START, MEMORY_END per anonymous region)
    loop "For each anonymous region"
        Host->>GDB: find 0x\$MEMORY_START, 0x\$MEMORY_END, "DEX_MAGIC"
        GDB-->>Host: address + "N pattern found."
    end
    Host->>GDB: dump memory /data/local/tmp/dump.dex \$DEX_START 0x\$MEMORY_END
    GDB->>FS: write bytes
    Host->>ADB: adb pull /data/local/tmp/dump.dex
    ADB-->>Host: dump.dex (local)
```

Sources: [gdb-scripts/playnice.sh:17-69]()

---

## Output

On success, `dump.dex` is pulled to the current working directory on the host. This file contains the raw DEX bytecode of the unpacked application starting from the located `DEX_MAGIC` offset through the end of the anonymous memory region. No post-processing (e.g., via `baksmali`/`smali`) is performed by the script itself — that step, if needed, must be done separately.

Sources: [gdb-scripts/playnice.sh:57-59]()

---

# Page: QEMU Detection Evasion (hide-emu)

# QEMU Detection Evasion (hide-emu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hide-emu/Android.mk](hide-emu/Android.mk)
- [hide-emu/Makefile](hide-emu/Makefile)
- [hide-emu/README.md](hide-emu/README.md)
- [hide-emu/hide.c](hide-emu/hide.c)

</details>



This page documents the `hide-emu` module: an `LD_PRELOAD` shared library (`libhide.so`) that bypasses APKProtect's QEMU detection by intercepting the `strlen` function. The scope is limited to this evasion technique. For unpacking APKProtect-protected apps after bypassing QEMU detection, see the Native Unpacker (kisskiss) documentation at [#2]().

---

## Purpose

APKProtect checks whether it is running inside a QEMU emulator by testing for the presence of `/system/bin/qemud`. The `hide-emu` module intercepts the `strlen` call used during that check and returns a fake result, causing APKProtect to believe it is running on real hardware.

---

## How APKProtect Detects QEMU

APKProtect's anti-emulation routine calls `strlen` on the string `/system/bin/qemud`. A non-zero return value from `strlen` would indicate that the string is non-empty, and the packer uses this as a signal that it is running inside QEMU. By intercepting this specific call, the library can suppress the detection entirely.

---

## The `strlen` Hook

**Diagram: strlen Hook Execution Flow**

```mermaid
flowchart TD
    A["APKProtect calls strlen(s)"]
    B["libhide.so strlen interceptor\n[hide-emu/hide.c:23-37]"]
    C{"s == \"/system/bin/qemud\"?"}
    D["Return 1\n(fake: non-empty, but\ndetection logic defeated)"]
    E["dlsym(RTLD_NEXT, \"strlen\")\nresolve real strlen"]
    F["Call real strlen(s)\nand return result"]

    A --> B
    B --> C
    C -- "yes" --> D
    C -- "no" --> E
    E --> F
```

Sources: [hide-emu/hide.c:23-37]()

The hook is implemented by defining a replacement `strlen` function in [hide-emu/hide.c:23-37](). Because the library is loaded via `LD_PRELOAD`, the dynamic linker resolves `strlen` to this replacement before reaching libc.

Key implementation details:

| Aspect | Detail |
|---|---|
| Intercepted function | `strlen` |
| Trigger condition | Input string equals `"/system/bin/qemud"` |
| Return value when triggered | `1` (non-zero, non-null length) |
| Fallback | Calls real `strlen` via `dlsym(RTLD_NEXT, "strlen")` |
| Real `strlen` resolution | Lazy — resolved once on first call [hide-emu/hide.c:25-29]() |
| Log tag | `StupidHideQemu` |

The static `func_strlen` pointer in [hide-emu/hide.c:25]() is populated via `dlsym(RTLD_NEXT, "strlen")` on the first non-matching call. `RTLD_NEXT` ensures the lookup skips the current library and finds the libc implementation.

The constructor `_libhook_init` [hide-emu/hide.c:18-21]() runs at library load time and emits a logcat message to confirm the hook is active.

---

## Code Structure

**Diagram: Module Components and Code Entities**

```mermaid
graph TD
    Makefile["Makefile\n[hide-emu/Makefile:1-11]"]
    AndroidMk["Android.mk\n[hide-emu/Android.mk:1-16]"]
    hideC["hide.c\n[hide-emu/hide.c:1-37]"]

    libhide["libhide.so\nOUTPUT: libs/armeabi/libhide.so"]

    _libhook_init["_libhook_init()\nconstructor attribute\n[hide-emu/hide.c:18-21]"]
    strlen_hook["strlen(const char* s)\nhook function\n[hide-emu/hide.c:23-37]"]
    func_strlen["func_strlen\nstatic pointer to real strlen\n[hide-emu/hide.c:25]"]
    dlsym_call["dlsym(RTLD_NEXT, \"strlen\")\n[hide-emu/hide.c:29]"]

    Makefile -->|"invokes ndk-build"| AndroidMk
    AndroidMk -->|"compiles"| hideC
    hideC -->|"produces"| libhide
    hideC --> _libhook_init
    hideC --> strlen_hook
    strlen_hook --> func_strlen
    func_strlen --> dlsym_call
```

Sources: [hide-emu/hide.c:1-37](), [hide-emu/Android.mk:1-16](), [hide-emu/Makefile:1-11]()

---

## Build and Installation

### Prerequisites

- Android NDK with `ndk-build` in `PATH`
- `$SYSROOT` environment variable set to the NDK sysroot
- `adb` available for device communication

### Build Targets

The `Makefile` [hide-emu/Makefile:1-11]() exposes three targets:

| Target | Command | Effect |
|---|---|---|
| `all` (default) | `make` | Invokes `ndk-build` to produce `libs/armeabi/libhide.so` |
| `install` | `make install` | `adb push libs/armeabi/libhide.so /data/local/tmp/libhide.so` |
| `clean` | `make clean` | Removes `libs/`, `obj/`, and editor temp files |

The NDK build is configured in [hide-emu/Android.mk:1-16](). The module:

- Sets `LOCAL_MODULE` to `hide`, producing `libhide.so`
- Links against `-llog` for `__android_log_print` support
- Builds as a shared library via `BUILD_SHARED_LIBRARY`
- Compiles in `arm` mode (`LOCAL_ARM_MODE := arm`) [hide-emu/Makefile:1]()

---

## Activation via `setprop`

After pushing the library, it is activated per-package using Android's `wrap.*` system property mechanism:

```
adb shell
setprop wrap.<PACKAGE_NAME> LD_PRELOAD=/data/local/tmp/libhide.so
```

`<PACKAGE_NAME>` is the fully qualified package name of the APKProtect-protected app (e.g., `com.example.protected`).

When the app is launched, the Android runtime reads the `wrap.<PACKAGE_NAME>` property and prepends `LD_PRELOAD=/data/local/tmp/libhide.so` to the process environment. The dynamic linker then loads `libhide.so` before libc, causing all `strlen` calls from the app and its dependencies to route through the hook first.

> **Note:** As stated in [hide-emu/README.md:24](), this technique significantly slows execution because every `strlen` call in the process incurs the extra string comparison overhead.

---

## Interaction with Other Modules

This library is a prerequisite step for unpacking APKProtect-protected apps in an emulator environment. Once QEMU detection is bypassed and the app unpacks itself in memory, the actual DEX extraction is performed by the native unpacker (`kisskiss`) or the GDB scripts. See [#2]() for the native unpacker and [#3]() for the GDB-based approach.

---

# Page: Corellium Android Unpacking

# Corellium Android Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page covers the `corellium-android-unpacking` component of the android-unpacker repository: how it is integrated as a Git submodule, how to initialize it, and how its purpose relates to the other unpacking modules. For documentation on the native, process-attaching unpacker, see [Native Unpacker (kisskiss)](#2). For the GDB-based shell script unpackers, see [GDB Scripts](#3).

---

## Overview

The `corellium-android-unpacking` directory is a **Git submodule** that pulls in an external repository maintained by Corellium. It represents a more complete, dynamic, and automated approach to Android unpacking compared to the other modules in this repository, which require manual adb steps, root access, or GDB sessions.

Where the native unpacker (`kisskiss`) and GDB scripts operate by attaching to running processes on a rooted device and scanning memory directly, the Corellium approach leverages Corellium's virtualization platform to automate the unpacking pipeline end-to-end.

---

## Repository Integration

The submodule is declared in [.gitmodules:1-3]():

| Field | Value |
|---|---|
| Submodule name | `corellium-android-unpacking` |
| Local path | `corellium-android-unpacking/` |
| Upstream URL | `https://github.com/corellium/corellium-android-unpacking` |

The submodule is **not** bundled inline — cloning the parent repository only creates the directory stub. The content must be fetched separately.

**Submodule structure in the repository:**

```
Submodule declaration diagram
```

```mermaid
graph TD
    repo["android-unpacker (root repo)"]
    gitmodules[".gitmodules"]
    subdir["corellium-android-unpacking/ (directory stub)"]
    upstream["github.com/corellium/corellium-android-unpacking (upstream)"]

    repo --> gitmodules
    repo --> subdir
    gitmodules -- "url reference" --> upstream
    subdir -- "git submodule update fetches from" --> upstream
```

Sources: [.gitmodules:1-3]()

---

## Initialization and Update

Because `corellium-android-unpacking` is a submodule, standard `git clone` of the parent repository does **not** populate its contents. The following commands are required:

**Initial clone with submodule:**
```sh
git clone --recurse-submodules https://github.com/strazzere/android-unpacker
```

**Or, after a plain clone:**
```sh
git submodule init
git submodule update
```

**To pull the latest upstream changes into the submodule:**
```sh
git submodule update --remote corellium-android-unpacking
```

The submodule pin (the commit SHA recorded in the parent repository) controls which upstream revision is checked out. Running `git submodule update --remote` advances that pin to `HEAD` of the upstream default branch.

Sources: [.gitmodules:1-3]()

---

## Role Within the Repository

The README describes the module as:

> "A more realistic approach to unpacking things, dynamically and with automation around it"

The following table positions it relative to the other modules:

| Module | Approach | Automation | Dependencies |
|---|---|---|---|
| `native-unpacker/` (kisskiss) | ptrace + memory scan | Manual | Root, NDK, adb |
| `gdb-scripts/` | GDB memory scan | Manual | Root, GDB on device, adb |
| `hide-qemu/` | LD_PRELOAD hook | Manual | Root, QEMU environment |
| `corellium-android-unpacking/` | Dynamic, platform-assisted | Automated | Corellium platform |

The native and GDB modules require the analyst to manually identify the target process, attach a debugger or native binary, and extract the DEX/ODEX from memory. The Corellium module automates this by running the target application inside a controlled virtual Android environment, observing execution, and extracting the unpacked payload without manual intervention at each step.

**Comparison of unpacking flows:**

```mermaid
flowchart LR
    subgraph "Manual modules"
        A["Analyst"] --> B["adb / GDB session"]
        B --> C["kisskiss or playdead.sh / playnice.sh"]
        C --> D["DEX / ODEX dump"]
    end

    subgraph "corellium-android-unpacking"
        E["Analyst submits APK"] --> F["Corellium virtual device"]
        F --> G["Automated execution + monitoring"]
        G --> H["Unpacked DEX output"]
    end
```

Sources: [README.md:9-13]()

---

## Relationship to Other Modules

```mermaid
graph TD
    root["android-unpacker"]

    root --> native["native-unpacker/ (kisskiss)"]
    root --> gdb["gdb-scripts/"]
    root --> hidemu["hide-qemu/"]
    root --> corellium["corellium-android-unpacking/ (submodule)"]

    native -- "targets" --> pkrs1["APKProtect, Bangcle, LIAPP, Qihoo, Jiagu"]
    gdb -- "targets" --> pkrs2["Bangcle, SecShell"]
    hidemu -- "targets" --> pkrs3["APKProtect (QEMU detection)"]
    corellium -- "upstream" --> upstream["github.com/corellium/corellium-android-unpacking"]
    corellium -- "generalized dynamic" --> pkrs4["Broad packer coverage"]
```

Sources: [README.md:9-13](), [.gitmodules:1-3]()

---

## Notes

- The content and implementation details of the submodule itself live entirely in the upstream repository at `https://github.com/corellium/corellium-android-unpacking` and are not part of the android-unpacker source tree.
- The parent repository records a specific commit SHA for the submodule, so the checked-out version may lag behind the upstream `HEAD` until manually updated.
- For platform-independent packer detection logic used by the native module, see [Packer Detection and Registry](#2.2).

Sources: [README.md:1-13](), [.gitmodules:1-3]()