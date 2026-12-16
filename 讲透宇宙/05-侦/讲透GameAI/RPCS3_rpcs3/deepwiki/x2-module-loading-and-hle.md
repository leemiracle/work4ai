<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page Module Loading and HLE · fetched 2026-11-12 -->

# Module Loading and HLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Cell/Modules/cellAdec.cpp
- rpcs3/Emu/Cell/Modules/cellAdec.h
- rpcs3/Emu/Cell/Modules/cellAtracXdec.cpp
- rpcs3/Emu/Cell/Modules/cellAtracXdec.h
- rpcs3/Emu/Cell/Modules/cellRec.cpp
- rpcs3/Emu/Cell/Modules/cellRec.h
- rpcs3/Emu/Cell/Modules/cellSysutil.cpp
- rpcs3/Emu/Cell/Modules/cellSysutil.h
- rpcs3/Emu/Cell/Modules/cellSysutilAvc2.cpp
- rpcs3/Emu/Cell/Modules/cellSysutilAvc2.h
- rpcs3/Emu/Cell/Modules/cellSysutilMisc.cpp
- rpcs3/Emu/Cell/Modules/cellVdec.cpp
- rpcs3/Emu/Cell/Modules/cellVdec.h
- rpcs3/Emu/Cell/Modules/sys_lwcond_.cpp
- rpcs3/Emu/Cell/Modules/sys_lwmutex_.cpp
- rpcs3/Emu/Cell/Modules/sys_prx_.cpp
- rpcs3/Emu/Cell/PPUAnalyser.cpp
- rpcs3/Emu/Cell/PPUAnalyser.h
- rpcs3/Emu/Cell/PPUInterpreter.h
- rpcs3/Emu/Cell/PPUModule.cpp
- rpcs3/Emu/Cell/PPUModule.h
- rpcs3/Emu/Cell/PPUOpcodes.h
- rpcs3/Emu/Cell/SPUAnalyser.cpp
- rpcs3/Emu/Cell/SPUAnalyser.h
- rpcs3/Emu/Cell/SPUOpcodes.h
- rpcs3/Emu/Cell/lv2/sys_lwcond.h
- rpcs3/Emu/Cell/lv2/sys_memory.cpp
- rpcs3/Emu/Cell/lv2/sys_memory.h
- rpcs3/Emu/Cell/lv2/sys_mmapper.cpp
- rpcs3/Emu/Cell/lv2/sys_mmapper.h
- rpcs3/Emu/Cell/lv2/sys_overlay.cpp
- rpcs3/Emu/Cell/lv2/sys_prx.cpp
- rpcs3/Emu/Cell/lv2/sys_prx.h
- rpcs3/Emu/Cell/lv2/sys_vm.cpp
- rpcs3/Emu/Io/recording_config.h
- rpcs3/rpcs3qt/gui_game_info.h
- rpcs3/rpcs3qt/recording_settings_dialog.cpp
- rpcs3/util/media_utils.cpp
- rpcs3/util/media_utils.h
- rpcs3/util/video_provider.cpp
- rpcs3/util/video_provider.h
- rpcs3/util/video_sink.h

</details>



This document describes how RPCS3 loads executable modules (PPU and SPU programs) and implements High-Level Emulation (HLE) of PS3 system libraries. Module loading encompasses the parsing and initialization of SELF/ELF executables, PRX dynamic libraries, and SPU images. HLE provides implementations of system modules and libraries that games call, emulating their behavior without executing the original PS3 firmware code.

For information about PPU and SPU thread execution after loading, see [2.2](). For details on the virtual filesystem that modules are loaded from, see [2.4.1]().

---

## Module Types and Formats

RPCS3 handles several types of executable modules for the PS3's Cell architecture:

| Module Type | Target | Format | Description |
|-------------|--------|--------|-------------|
| EBOOT.BIN | PPU | SELF/ELF | Main executable for games and applications |
| PRX | PPU | SELF/ELF | Dynamically loaded libraries (shared objects) |
| Overlay | PPU | SELF/ELF | Memory-mapped code segments loaded on demand |
| SPU Image | SPU | SELF/ELF | SPU local store executable programs |

All formats are based on the ELF (Executable and Linkable Format) structure, potentially wrapped in SELF (Signed ELF) containers that include encryption and signature data. RPCS3 decrypts SELF files before loading them as standard ELF using `unself` utilities.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_prx.cpp:8-10](), [rpcs3/Emu/Cell/PPUModule.cpp:8-10]()

---

## PPU Module Loading Architecture

### Module Loading Pipeline

```mermaid
graph TD
    FILE["File System<br/>(EBOOT.BIN, .sprx, .self)"]
    DECRYPT["unself.h<br/>decrypt_self()"]
    ELF["ELF Parser<br/>ppu_module<lv2_obj>"]
    
    LOAD_EXEC["ppu_load_exec()"]
    LOAD_PRX["ppu_load_prx()"]
    LOAD_OVERLAY["ppu_load_overlay()"]
    
    INIT["ppu_initialize()<br/>Segment Allocation"]
    ANALYSE["PPUAnalyser.cpp<br/>ppu_module::analyse()"]
    
    REGISTER["ppu_register_range()<br/>Mark Executable"]
    REGISTER_FUNC["ppu_register_function_at()"]
    
    IDM["idm<br/>ID Manager"]
    
    FILE --> DECRYPT
    DECRYPT --> ELF
    
    ELF --> LOAD_EXEC
    ELF --> LOAD_PRX
    ELF --> LOAD_OVERLAY
    
    LOAD_EXEC --> INIT
    LOAD_PRX --> INIT
    LOAD_OVERLAY --> INIT
    
    INIT --> ANALYSE
    ANALYSE --> REGISTER
    REGISTER --> REGISTER_FUNC
    
    LOAD_PRX --> IDM
    LOAD_OVERLAY --> IDM
```

PPU modules are represented by the `ppu_module<Type>` template, which tracks segments, relocations, and functions. The `PPUAnalyser` performs static analysis to identify function boundaries and basic blocks.

**Sources:** [rpcs3/Emu/Cell/PPUAnalyser.h:115-150](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:22-25]()

### Module Segment Registration

The `ppu_module` class manages memory segments through `ppu_segment` structures. It provides `get_ptr()` and `get_ref()` methods to access data within these segments while respecting endianness via `to_be_t`.

```mermaid
graph LR
    INPUT["ppu_module::get_ptr(addr)"]
    LOOKUP["addr_to_seg_index.upper_bound()"]
    VALIDATE["Check seg.size & alignment"]
    RESULT["reinterpret_cast<to_be_t<T>*>"]
    
    INPUT --> LOOKUP
    LOOKUP --> VALIDATE
    VALIDATE --> RESULT
```

**Sources:** [rpcs3/Emu/Cell/PPUAnalyser.h:203-252](), [rpcs3/Emu/Cell/PPUModule.cpp:136-143]()

---

## HLE System Module Architecture

### Static Module Management

RPCS3 uses a static registration system for HLE modules. The `ppu_module_manager` maintains a map of `ppu_static_module` instances. Each module (e.g., `cellVdec`, `cellAudio`) registers its functions and variables using unique FNIDs/VNIDs. Symbols are identified using a SHA-1 based ID generation algorithm.

**Sources:** [rpcs3/Emu/Cell/PPUModule.cpp:42-48](), [rpcs3/Emu/Cell/PPUModule.cpp:56-73](), [rpcs3/Emu/Cell/PPUModule.cpp:93-115]()

### Media Codec Modules (HLE)

RPCS3 provides high-level implementations for complex media processing modules using native libraries like FFmpeg (libavcodec).

#### Video Decoding (cellVdec)
The `cellVdec` module emulates the PS3 video decoder. It manages a `vdec_context` which encapsulates an FFmpeg `AVCodecContext`. Decoding follows a sequence state machine: `closed`, `dormant`, `ready`, `ending`, and `resetting`. Commands are sent via an `lf_queue<vdec_cmd>` and decoded frames are stored in an `out_queue`.

**Sources:** [rpcs3/Emu/Cell/Modules/cellVdec.cpp:84-92](), [rpcs3/Emu/Cell/Modules/cellVdec.cpp:181-220](), [rpcs3/Emu/Cell/Modules/cellVdec.cpp:225-280]()

#### Audio Decoding (cellAdec)
The `cellAdec` module provides HLE for various audio codecs (AC3, ATRAC3, MPEG, etc.). It defines `CellAdecCoreOps` structures that map to specific decoder implementations.

**Sources:** [rpcs3/Emu/Cell/Modules/cellAdec.cpp:16-38](), [rpcs3/Emu/Cell/Modules/cellAdec.h]()

#### Media Recording (cellRec)
The `cellRec` module provides functionality for capturing game video and audio. It uses a `rec_video_sink` to pipe emulated frames and samples into an encoder, typically running at a fixed 30 FPS.

**Sources:** [rpcs3/Emu/Cell/Modules/cellRec.cpp:159-168](), [rpcs3/Emu/Cell/Modules/cellRec.cpp:234-250]()

---

## Memory Mapping and Syscalls

### Memory Mapper (sys_mmapper)
The `sys_mmapper` module provides syscalls for managing large memory regions and shared memory. It interacts with the `lv2_memory` object, which tracks allocations against `lv2_memory_container` limits.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_mmapper.cpp:32-41](), [rpcs3/Emu/Cell/lv2/sys_mmapper.cpp:130-174]()

### Memory Allocation (sys_memory)
Standard memory allocation syscalls like `sys_memory_allocate` manage PPU user memory. RPCS3 uses `sys_memory_address_table` to track which memory container owns specific 64KB pages.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_memory.cpp:67-70](), [rpcs3/Emu/Cell/lv2/sys_memory.cpp:111-160]()

---

## Syscall and Callback Dispatch

### Sysutil Callback Manager
The `sysutil_cb_manager` handles system-level callbacks such as those for the XMB/Home Menu (`CELL_SYSUTIL_SYSTEM_MENU_OPEN`).

| Function | Purpose |
|----------|---------|
| `sysutil_register_cb` | Registers a C++ lambda to be executed as a PPU callback |
| `sysutil_send_system_cmd` | Enqueues a system event (e.g., `DRAWING_BEGIN`) to the callback queue |
| `sysutil_register_cb_with_id` | Specialized registration for sub-modules like `cellSysutilAvc2` |

**Sources:** [rpcs3/Emu/Cell/Modules/cellSysutil.cpp:64-122](), [rpcs3/Emu/Cell/Modules/cellSysutil.cpp:160-204](), [rpcs3/Emu/Cell/Modules/cellSysutilAvc2.cpp:119-152]()

### PRX Module Loading Control
RPCS3 allows users to choose between HLE (High-Level Emulation) and LLE (Low-Level Emulation) for specific system PRXs. The `g_prx_list` in `sys_prx.cpp` defines the default behavior for firmware modules.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_prx.cpp:31-176](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:206-223]()

---

## Relationship to Other Systems

- **Memory Management ([2.5]())**: Modules use `vm::ptr` and `vm::gvar` for shared memory access between the emulator and emulated PPU.
- **PPU Threading ([2.2.1]())**: HLE modules often spawn internal PPU threads (e.g., in `cellVdec` or `cellAudio`) to handle asynchronous tasks.
- **VFS ([2.4.1]())**: PRX modules are located and loaded via the `vfs::get()` interface.

**Sources:** [rpcs3/Emu/Cell/Modules/cellVdec.cpp:213](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:202]()

---

