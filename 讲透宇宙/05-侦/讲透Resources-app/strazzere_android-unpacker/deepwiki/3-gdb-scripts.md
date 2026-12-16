<!-- source: DeepWiki mcp.deepwiki.com · repo strazzere/android-unpacker · page 3 GDB Scripts · fetched 2026-11-16 -->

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

