<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 5 Memory and I/O System · fetched 2026-11-16 -->

# Memory and I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/help.c](libr/cons/help.c)
- [libr/core/cmd_open.inc.c](libr/core/cmd_open.inc.c)
- [libr/include/r_io.h](libr/include/r_io.h)
- [libr/include/r_types.h](libr/include/r_types.h)
- [libr/io/io.c](libr/io/io.c)
- [libr/io/io_bank.c](libr/io/io_bank.c)
- [libr/io/io_desc.c](libr/io/io_desc.c)
- [libr/io/io_fd.c](libr/io/io_fd.c)
- [libr/io/io_map.c](libr/io/io_map.c)
- [libr/io/io_submap.c](libr/io/io_submap.c)
- [test/db/cmd/cmd_open](test/db/cmd/cmd_open)
- [test/db/cmd/cmd_pf2](test/db/cmd/cmd_pf2)
- [test/db/io/banks](test/db/io/banks)
- [test/db/io/maps](test/db/io/maps)

</details>



The Memory and I/O System provides radare2's flexible abstraction layer for accessing data from various sources including files, process memory, remote targets, and in-memory buffers. This system implements virtual address mapping, multi-bank memory management, plugin-based I/O backends, and multi-level caching.

**Related Pages**:
- [I/O System Architecture (RIO)](#5.1) — Detailed look at `RIODesc`, `RIOMap`, and `RIOBank` relationships, and the `RIDPool`/`RIDStorage` management.
- [Memory Banks and Virtual Mapping](#5.2) — Address translation, priority handling via `MapRefs`, and `RIOSubMap` management.
- [I/O Plugins and Backends](#5.3) — URI schemes and the `RIOPlugin` interface for backends like `file://`, `gdb://`, and `malloc://`.
- [Caching and Overlay System](#5.4) — Multi-level caching (`RIOCache`, map overlays, `RIODescCache`) and undo/redo logic.

## Architecture Overview

The I/O system is organized in four major layers that work together to provide flexible data access. It translates virtual addresses into physical offsets within descriptors using a mapping layer.

Title: I/O System Layering and Entity Association
```mermaid
graph TB
    subgraph "Virtual Address Layer (Natural Language Space)"
        Bank0["RIOBank 'default'<br/>bank->submaps (RRBTree)<br/>bank->maprefs (RList)"]
        Bank1["RIOBank 'debug'<br/>bank->submaps<br/>bank->maprefs"]
        BankN["RIOBank N<br/>bank->submaps<br/>bank->maprefs"]
    end
    
    subgraph "Mapping Layer (Code Entity Space)"
        SubMap["RIOSubMap<br/>itv: RInterval<br/>mapref: RIOMapRef"]
        MapStorage["RIDStorage io->maps<br/>stores RIOMap"]
        Map["RIOMap<br/>fd, perm, delta<br/>itv: RInterval<br/>overlay: RRBTree"]
    end
    
    subgraph "Descriptor Layer (Code Entity Space)"
        DescStorage["RIDStorage io->files<br/>stores RIODesc"]
        Desc["RIODesc<br/>fd, uri, perm<br/>plugin: RIOPlugin*<br/>cache: HtUP"]
    end
    
    subgraph "Plugin Layer (Natural Language Space)"
        FilePlugin["r_io_plugin_default<br/>file://"]
        MallocPlugin["r_io_plugin_malloc<br/>malloc://"]
        GDBPlugin["r_io_plugin_gdb<br/>gdb://"]
        DebugPlugin["r_io_plugin_debug<br/>dbg://"]
    end
    
    Bank0 --> SubMap
    Bank1 --> SubMap
    BankN --> SubMap
    
    SubMap -->|"mapref.id"| MapStorage
    MapStorage --> Map
    
    Map -->|"map->fd"| DescStorage
    DescStorage --> Desc
    
    Desc -->|"desc->plugin"| FilePlugin
    Desc --> MallocPlugin
    Desc --> GDBPlugin
    Desc --> DebugPlugin
```
Sources: [libr/include/r_io.h:135-176](), [libr/include/r_io.h:266-298](), [libr/include/r_io.h:178-188]()

## Core RIO Structure

The `RIO` structure in [libr/include/r_io.h:135-176]() is the central context that coordinates all I/O operations. It holds the global seek position, active bank, and the storage for files, maps, and banks.

| Field | Type | Purpose |
|-------|------|---------|
| `off` | `ut64` | Current seek position (virtual or physical) [libr/include/r_io.h:137]() |
| `bank` | `ut32` | Currently active bank ID [libr/include/r_io.h:138]() |
| `va` | `int` | Virtual addressing mode (0=physical, 1=virtual, 2=debug) [libr/include/r_io.h:140]() |
| `files` | `RIDStorage` | File descriptor storage (`RIODesc`) [libr/include/r_io.h:150]() |
| `maps` | `RIDStorage` | Map storage (`RIOMap`) [libr/include/r_io.h:151]() |
| `banks` | `RIDStorage` | Bank storage (`RIOBank`) [libr/include/r_io.h:152]() |
| `cache` | `RIOCache` | Virtual address cache system [libr/include/r_io.h:153]() |

The initialization flow is handled by `r_io_init` [libr/io/io.c:19-36](), which sets up the default `RIOBank` and initializes the underlying ID storage for descriptors and maps.

Sources: [libr/include/r_io.h:135-176](), [libr/io/io.c:13-36]()

## Memory Banks and Virtual Addressing

Memory banks provide separate virtual address spaces. Each `RIOBank` maintains its own address-to-map mappings via an `RRBTree` of `RIOSubMap` objects and a priority-ordered `RList` of `RIOMapRef`. This allows radare2 to handle overlapping maps by using the highest priority map for a given address range.

For details on how priority and address translation work, see [Memory Banks and Virtual Mapping](#5.2).

Title: RIOBank Internal Structure
```mermaid
graph TB
    subgraph "RIOBank [libr/io/io_bank.c]"
        Bank["RIOBank<br/>id: ut32<br/>name: char*"]
        SubMapTree["submaps: RRBTree<br/>(RIOSubMap sorted by vaddr)"]
        MapRefList["maprefs: RList<br/>(RIOMapRef priority order)"]
        LastUsed["last_used: RRBNode*<br/>(cache optimization)"]
    end
    
    Bank --> SubMapTree
    Bank --> MapRefList
    Bank --> LastUsed
```
Sources: [libr/include/r_io.h:289-298](), [libr/io/io_bank.c:5-28]()

## Maps and Descriptors

### RIOMap Structure
The `RIOMap` [libr/include/r_io.h:266-277]() connects virtual addresses to file descriptors. It describes an interval of addresses defined by `itv` and an offset `delta` into the descriptor. Maps are created using `r_io_map_add` [libr/io/io_map.c:168-212]().

**Address Translation Formula**:
`physical_address = virtual_address - map->itv.addr + map->delta`

### RIODesc Structure
The `RIODesc` [libr/include/r_io.h:178-188]() represents an open resource (file, socket, process memory). It is associated with a specific `RIOPlugin` that handles the actual I/O operations. Descriptors are created via `r_io_desc_new` [libr/io/io_desc.c:6-22]().

Sources: [libr/include/r_io.h:266-277](), [libr/include/r_io.h:178-188](), [libr/io/io_map.c:8-27](), [libr/io/io_desc.c:6-22]()

## I/O Plugins

Plugins implement the actual I/O operations for different backends. The `RIOPlugin` structure [libr/include/r_io.h:197-224]() defines the interface for `open`, `read`, `write`, `seek`, and `close`. Plugins are resolved by URI scheme (e.g., `malloc://`, `file://`) during the open process [libr/io/io_desc.c:116-141]().

For a full list of supported backends and the plugin lifecycle, see [I/O Plugins and Backends](#5.3).

Sources: [libr/include/r_io.h:197-224](), [libr/io/io.c:88-114](), [libr/io/io_desc.c:116-141]()

## Multi-Level Caching System

radare2 employs a sophisticated three-level caching system to handle non-destructive writes and performance optimizations:

1.  **Virtual Address Cache (RIOCache)**: Multi-layer undo/redo capability at the virtual address level [libr/include/r_io.h:127-131]().
2.  **Map Overlay**: Per-map write caching using an `RRBTree`, useful for temporary modifications during analysis [libr/include/r_io.h:275]().
3.  **Descriptor Cache**: Physical address caching implemented in `RIODesc` via `HtUP` [libr/include/r_io.h:184]().

For details on how these caches interact and how to commit changes, see [Caching and Overlay System](#5.4).

Sources: [libr/include/r_io.h:106-131](), [libr/include/r_io.h:275](), [libr/include/r_io.h:184]()

## Read/Write Flow

The RIO system abstracts the complexity of virtual-to-physical translation. When `r_io_read_at` is called, it checks if `va` (Virtual Addressing) is enabled and routes the request to either the physical backend or the bank-based virtual mapper.

Title: IO Read Pipeline
```mermaid
graph TD
    A["r_io_read_at [libr/io/io.c:240]"]
    B{"io->va?"}
    C["r_io_vread_at [libr/io/io.c:179]"]
    D["r_io_pread_at [libr/io/io.c:158]"]
    E["r_io_bank_read_at [libr/io/io_bank.c:811]"]
    F["RIOCache / RIOPlugin"]
    
    A --> B
    B -->|"Virtual (va=1)"| C
    B -->|"Physical (va=0)"| D
    C --> E
    E --> F
    D --> F
```
Sources: [libr/io/io.c:240-261](), [libr/io/io.c:179-193](), [libr/io/io.c:158-168](), [libr/io/io_bank.c:811-855]()

---

