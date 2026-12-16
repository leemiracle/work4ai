<!-- source: DeepWiki mcp.deepwiki.com · repo strazzere/android-unpacker · page 2 Native Unpacker (kisskiss) · fetched 2026-11-16 -->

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

