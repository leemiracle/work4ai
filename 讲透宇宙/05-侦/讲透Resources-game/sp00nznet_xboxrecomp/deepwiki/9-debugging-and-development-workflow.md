<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 9 Debugging and Development Workflow · fetched 2026-11-16 -->

# Debugging and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/pipeline/06-debugging.md](docs/pipeline/06-debugging.md)
- [docs/technical/candidate-games.md](docs/technical/candidate-games.md)
- [docs/technical/lessons-learned.md](docs/technical/lessons-learned.md)
- [docs/technical/xemu-debugging.md](docs/technical/xemu-debugging.md)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)

</details>



The development of a recompiled Xbox game is an iterative process of "crash, diagnose, and fix." Because the lifter translates machine code to C without semantic understanding of the game's high-level logic, initial builds will fail almost immediately. This page outlines the practical workflow for stabilizing a recompiled executable, utilizing runtime diagnostics, hardware reference tools, and lessons learned from the development of *Burnout 3: Takedown*.

## The Iterative Debugging Cycle

Static recompilation projects typically follow a predictable progression from initial boot to gameplay. Developers should expect to fix dozens to hundreds of minor crashes (primarily uninitialized pointers or missing kernel imports) before reaching a stable game loop.

1.  **Bring-up**: Initialize the memory layout and kernel bridge.
2.  **Diagnostic Phase**: Use the VEH handler and ICALL trace to identify why the entry point fails.
3.  **Hardware Faking**: Stub or override hardware-dependent functions (D3D, Audio) that the recompiled code expects to find.
4.  **Asset Loading**: Fix file I/O path translation to allow the game to read its data.
5.  **Gameplay Iteration**: Implement the rendering and audio backends.

Sources: [docs/pipeline/06-debugging.md:3-8](), [docs/technical/lessons-learned.md:53-61]()

---

## Indirect Call (ICALL) Diagnostics

The most frequent failure in a recompiled game is a failed indirect call. This occurs when the game attempts to call a function through a pointer (e.g., a C++ vtable or a function pointer) that has not been correctly resolved or has been corrupted.

### ICALL Trace Ring Buffer
To diagnose these failures, the runtime maintains a circular buffer of the last 16 indirect call targets. This allows developers to see the execution context leading up to a crash.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RECOMP_ICALL macro"] -->|1. Record Target| B["g_icall_trace[16]"]
        A -->|2. Increment| C["g_icall_trace_idx"]
        A -->|3. Lookup| D["recomp_lookup()"]
        D -->|4. Failure| E["recomp_icall_fail_log()"]
    end
    
    E -->|Output| F["stderr: Failed to resolve VA"]
    B -->|Dump| F
```

When `RECOMP_ICALL` cannot resolve a target address, it calls `recomp_icall_fail_log` to dump the recent history and the total call count `g_icall_count`.

Sources: [templates/new-game/src/recomp_manual.c:24-38](), [templates/new-game/src/recomp_manual.c:98-122](), [docs/pipeline/06-debugging.md:11-35]()

---

## VEH Crash Dumps and Interpretation

The `veh_handler` is a Vectored Exception Handler installed at the start of `WinMain`. It serves as the primary diagnostic tool for memory access violations and hardware register probes.

### Register and Stack State
When an access violation occurs, the handler prints the native instruction pointer (`Rip`), the faulting address, and the state of the simulated Xbox registers (`g_eax`, `g_ecx`, etc.). It also attempts to walk the native stack to find return addresses within the recompiled code range.

### Common Memory Fault Patterns
| Address Range | Likely Cause | Fix Pattern |
| :--- | :--- | :--- |
| `0x00000000 - 0x0000FFFF` | NULL pointer dereference | Trace initialization of the pointer. |
| `0xFD000000 - 0xFDFFFFFF` | NV2A GPU Register Access | Connect to `xbox_nv2a` or skip instruction. |
| `0x80000000+` | Xbox Kernel Address | Check for code expecting kernel-space memory. |
| `0xCDCDCDCD / 0xDDDDDDDD` | MSVC Debug Fills | Uninitialized or freed heap memory. |

Sources: [templates/new-game/src/main.c:91-144](), [docs/pipeline/06-debugging.md:66-81]()

---

## Reference Debugging with xemu and GDB

When the cause of a crash is unclear from the recompiled code alone, developers use **xemu** as a "ground truth" reference. By connecting a GDB client to xemu's GDB stub (port 1234), you can observe the original game's behavior on emulated hardware.

### Key Discovery Techniques
*   **Page-Level Memory Diffing**: Hash 4KB pages of memory at two different points in time to find where the game stores physics or camera state.
*   **Transform Matrix Detection**: Scan memory for 64-byte blocks matching the signature of 4x4 world matrices (unit-length rotation rows and homogeneous coordinates).
*   **Halt-and-Step**: Use the GDB `s` (step) and `c` (continue) commands to trace complex logic that the lifter may have misinterpreted.

Sources: [docs/technical/xemu-debugging.md:6-15](), [docs/technical/xemu-debugging.md:112-141](), [docs/technical/xemu-debugging.md:167-190]()

---

## Manual Overrides and Stubs

The `recomp_lookup_manual` function in `recomp_manual.c` provides a mechanism to intercept calls to specific Xbox Virtual Addresses (VAs) before they reach the auto-generated dispatch table.

### Common Override Patterns
*   **Tracing**: Wrap a generated function with `fprintf` calls to log arguments and return values.
*   **Stubbing**: Skip a function that crashes (e.g., a hardware probe) by returning a safe value in `g_eax`.
*   **Fixing**: Replace a function that the lifter translated incorrectly (common with complex SSE/SIMD code) with a hand-written C implementation.

For details, see [Common Failure Patterns and Fixes](#9.1).

Sources: [templates/new-game/src/recomp_manual.c:48-81](), [templates/new-game/src/recomp_manual.c:82-94]()

---

## Lessons Learned from Burnout 3

*   **Memory Aliasing**: Using `CreateFileMapping` + `MapViewOfFileEx` is critical for emulating the Xbox's 64MB RAM mirror. Standard `VirtualAlloc` does not provide true memory aliasing.
*   **Global Register Model**: Storing registers as global variables (`g_eax`, etc.) is highly efficient as MSVC optimizes these into physical registers within hot loops.
*   **Bump Allocation**: A simple bump allocator for the Xbox heap is sufficient for most games, as they rarely free memory during a session.
*   **Binary Search Dispatch**: A sorted table of ~22,000 function entries can be searched in ~15 comparisons, making indirect call overhead negligible.

For a walkthrough of setting up a new project, see [Porting a New Game](#9.2).

Sources: [docs/technical/lessons-learned.md:7-23](), [docs/technical/lessons-learned.md:25-27](), [docs/technical/lessons-learned.md:29-45](), [docs/technical/lessons-learned.md:47-50]()

---

