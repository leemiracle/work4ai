<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 3 Host Runtime (dmhost) · fetched 2026-11-16 -->

# Host Runtime (dmhost)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/0100000000010000/README.md](dm/games/0100000000010000/README.md)
- [dm/host/Makefile](dm/host/Makefile)
- [dm/host/dm.h](dm/host/dm.h)
- [dm/host/dm_input.h](dm/host/dm_input.h)
- [dm/host/front_mac.m](dm/host/front_mac.m)
- [dm/host/hle_guestthread.c](dm/host/hle_guestthread.c)
- [dm/host/hle_hid.c](dm/host/hle_hid.c)
- [dm/host/hle_svc.c](dm/host/hle_svc.c)
- [dm/host/hle_thread.c](dm/host/hle_thread.c)
- [dm/host/loader.c](dm/host/loader.c)
- [dm/host/pad_switch2_apple.h](dm/host/pad_switch2_apple.h)
- [dm/host/pad_switch2_apple.m](dm/host/pad_switch2_apple.m)
- [dm/host/switch2_proto.h](dm/host/switch2_proto.h)
- [dm/host/tests/Makefile](dm/host/tests/Makefile)
- [dm/host/tests/memory_profile/game_profile.h](dm/host/tests/memory_profile/game_profile.h)
- [dm/host/tests/t_heap_size.c](dm/host/tests/t_heap_size.c)
- [dm/host/tests/t_hid.c](dm/host/tests/t_hid.c)
- [dm/host/tests/t_preempt.c](dm/host/tests/t_preempt.c)
- [dm/host/tests/t_svc_memory.c](dm/host/tests/t_svc_memory.c)
- [dm/host/tests/t_switch2.c](dm/host/tests/t_switch2.c)
- [dm/host/tests/test_memory_profile.py](dm/host/tests/test_memory_profile.py)
- [docs/playing.md](docs/playing.md)
- [docs/reference/services.md](docs/reference/services.md)
- [docs/reference/threads.md](docs/reference/threads.md)

</details>



The host runtime (`dmhost`) replaces Horizon OS kernel and system services with native implementations running directly on Apple Silicon (macOS and iOS). Rather than emulating hardware instruction sets or OS kernels, `dmhost` intercepts Nintendo Switch system calls (`svc`), redirects dynamic library imports (`swhle` and `swforce` tables), and routes high-level service requests (`nn::fs`, `nn::audren`, `nn::hid`, `nn::oe`) directly to host OS facilities (POSIX APIs, CoreAudio, Metal, and the Apple file system) `[dm/host/hle_svc.c:1-81]` `[dm/host/hle_fs.c:1-6]`. 

This parent page provides a high-level overview of the host runtime subsystems. For detailed technical specifications, consult the respective child pages linked below.

Title: Host Runtime Architecture
```mermaid
graph TD
    subgraph "Guest Space"
      N["Rewritten NSO"] --> S["svc #imm / swforce"]
    end
    subgraph "Host Runtime (dmhost)"
      S --> SVC["hle_svc.c Dispatcher"]
      SVC --> FS["hle_fs.c Mounts"]
      SVC --> TH["hle_thread.c Threading"]
      SVC --> AUD["hle_audren.c Audio"]
      SVC --> HID["hle_hid.c npad/touch"]
      SVC --> OE["hle_oe.c Applets"]
      SVC --> FPS["hle_fpslock.c Frame Pacing"]
    end
    subgraph "Host OS / Frameworks"
      FS --> APFS["APFS clonefile"]
      AUD --> CA["CoreAudio"]
      HID --> MAC["macOS/iOS Input"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[dm/host/hle_svc.c:1-81]`, `[dm/host/hle_fs.c:1-50]`, `[dm/host/hle_thread.c:1-11]`

---

## 3.1 Kernel Services and SVC Dispatch

The kernel services layer intercepts Horizon OS system calls via `hle_svc.c` and hooks symbol imports via `hle_table.c` and `hle.c` `[dm/host/hle_svc.c:1-81]` `[dm/host/hle.h:1-47]`. Memory mapping system calls manage guest address space reserves, application memory pool (`APP_POOL`) limits, and heap growth spans `[dm/host/hle_svc.c:12-50]`. 

For detailed information on memory mapping syscalls, `GetInfo` queries, app pool sizing, and symbol hooking wiring via `hle_sdkinit.c`, see [Kernel Services and SVC Dispatch](#3.1).

Sources: `[dm/host/hle_svc.c:1-81]`, `[dm/host/hle.h:1-47]`

---

## 3.2 Threading and Synchronization

Guest thread creation, core affinity masks (`hle_thread.c`), and thread synchronization primitives are managed to approximate Horizon OS multithreading semantics on POSIX threads `[dm/host/hle_thread.c:1-11]`. This includes preemption approximations, condition variables, address arbiters (`WaitForAddress`/`SignalToAddress`), precise sleep functions, and GC-safe thread context APIs supporting garbage collectors like Boehm/IL2CPP `[dm/host/hle_thread.c:44-55]`.

For detailed implementation mechanics on thread creation, synchronization state machines, and concurrency handling, see [Threading and Synchronization](#3.2).

Sources: `[dm/host/hle_thread.c:1-84]`, `[docs/reference/threads.md:1-55]`

---

## 3.3 Filesystem and Save Data

The filesystem layer (`hle_fs.c`) maps Horizon OS service mounts (`rom`, `save`, `temp`, `aoc`) directly to host directories on APFS `[dm/host/hle_fs.c:1-6]`. It handles case-sensitivity mapping via extended attributes (`xattrs`), transactional save states using APFS `clonefile` and `renamex_np`, save poisoning on write failures, and sparse/hole maps for zero-stripped archives `[dm/host/hle_fs.c:33-56]`.

Title: Filesystem Transaction Pipeline
```mermaid
graph TD
    subgraph "Filesystem Subsystem"
      M["h_fs_MountSave()"] --> T["hle_fs.c mount_t"]
      T --> W["Working Dir (.work)"]
      W --> CF["clonefile() & xattrs"]
      W --> CM["h_fs_Commit()"]
      CM --> RN["renamex_np(RENAME_SWAP)"]
    end
    subgraph "Failure Handling"
      W --> P["save_poison_txn()"]
      P --> FF["front_save_failed()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[dm/host/hle_fs.c:33-56]`, `[dm/host/tests/t_fs.c:1-36]`

For detailed documentation on mount tables, xattr case preservation, atomic commits, and test injection hooks (`DM_TEST_FS_FAILAT`), see [Filesystem and Save Data](#3.3).

Sources: `[dm/host/hle_fs.c:1-100]`, `[dm/host/tests/t_fs_case.c:1-30]`

---

## 3.4 Audio Subsystem

The audio subsystem processes audio renderer command-lists via `hle_audren.c` and feeds the host output ring buffer through `hle_audio.c`. It manages sample rate conversions, codec and Vorbis decoding, haptics, and audio unit synchronization with the host platform audio graph.

For details on command-list parsing, SPSC audio ring buffers, and decoding pipelines, see [Audio Subsystem](#3.4).

Sources: `[dm/host/dm.h:1-20]`, `[dm/host/Makefile:1-30]`

---

## 3.5 Input, Applets and Lifecycle Services

Input handling (`hle_hid.c`) processes `npad`, touch, and motion controller states, mapping virtual gamepads and system software keyboards (`swkbd`) to host UI events `[dm/host/hle_hid.c:1-10]`. Operation and focus modes (`hle_oe.c`) manage lifecycle transitions, while auxiliary stubs handle account, friends, time, pctl, NFC, and dynamic library loading (`ro`) `[dm/host/tests/t_hid.c:1-20]`.

For detailed breakdowns of HID receipt generation, software keyboard state machines, and operation mode notifications, see [Input, Applets and Lifecycle Services](#3.5).

Sources: `[dm/host/hle_hid.c:1-40]`, `[dm/host/tests/t_hid.c:1-30]`

---

## 3.6 Movie and Media Decoding

Movie and cutscene playback relies on the `movie::Decoder` HLE implementation built on top of vendored `libvpx`, `dav1d`, and `stb_vorbis` libraries `[dm/host/Makefile:27-49]`. It supports native-texture output modes and asynchronous worker threads to decode video frames directly into host-accessible pixel buffers.

For architectural details on video stream demuxing, frame scheduling, and native texture upload integration, see [Movie and Media Decoding](#3.6).

Sources: `[dm/host/Makefile:25-50]`

---

## 3.7 Frame Pacing, Cheats and Engine Tweaks

Frame pacing and game speed control are handled via `hle_fpslock.c` and `nvn_fstep` frame-stepping logic, supporting thermal-aware pacing and target frame rates `[dm/host/dm.h:56-65]`. Additionally, an Atmosphère-compatible cheats virtual machine allows dynamic memory patches during runtime `[dm/host/tests/Makefile:115-120]`, while Unreal Engine cvar overrides adjust engine parameters.

For details on frame-stepping state machines, cheat scripting, and cvar overrides, see [Frame Pacing, Cheats and Engine Tweaks](#3.7).

Sources: `[dm/host/dm.h:56-65]`, `[dm/host/tests/Makefile:115-120]`

---

