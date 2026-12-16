<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64ModernRuntime · page 3 ultramodern: OS Emulation Layer · fetched 2026-11-16 -->

# ultramodern: OS Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ultramodern/include/ultramodern/ultramodern.hpp](ultramodern/include/ultramodern/ultramodern.hpp)
- [ultramodern/src/threads.cpp](ultramodern/src/threads.cpp)
- [ultramodern/src/ultrainit.cpp](ultramodern/src/ultrainit.cpp)

</details>



The `ultramodern` library serves as a high-level, modern reimplementation of the N64 **libultra** operating system primitives. Unlike traditional emulators that interpret MIPS instructions to simulate hardware registers, `ultramodern` provides a C++ API that re-implements the logic of N64 threading, message queues, audio DMA, and hardware interrupts. It acts as the backend for `librecomp`, allowing recompiled N64 games to run natively on modern operating systems while maintaining the expected behavior of the original hardware.

### Core Responsibilities
*   **Hardware Subsystem Emulation:** Simulates the VI (Video Interface), AI (Audio Interface), PI (Peripheral Interface), and SI (Serial Interface) using host-native threads and callbacks.
*   **Cooperative Multi-threading:** Maps `OSThread` structures to `std::thread` while maintaining the original N64 priority-based cooperative scheduling.
*   **Callback Registration:** Uses a registration pattern to decouple the OS logic from platform-specific rendering, audio output, and input handling.

### Callback Architecture
Initialization of `ultramodern` requires registering several callback structures that bridge the library to the host environment. This is handled via `ultramodern::set_callbacks` [ultramodern/src/ultrainit.cpp:4-22]().

| Callback Struct | Purpose |
| :--- | :--- |
| `rsp::callbacks_t` | Handles Reality Signal Processor tasks (Graphics/Audio microcode). |
| `renderer::callbacks_t` | Interfaces with the graphics backend (e.g., RT64). |
| `audio_callbacks_t` | Manages sample queuing and frequency control. |
| `input::callbacks_t` | Handles controller polling and Rumble Pak state. |
| `events::callbacks_t` | Manages system events and timing. |
| `threads::callbacks_t` | Provides debugging metadata like thread names. |

**Sources:** [ultramodern/include/ultramodern/ultramodern.hpp:154-173](), [ultramodern/src/ultrainit.cpp:4-22]()

---

### Subsystem Overview

#### Threading and Scheduling
`ultramodern` implements N64 threading by wrapping `std::thread` within an `UltraThreadContext` [ultramodern/include/ultramodern/ultramodern.hpp:24-28](). It simulates the N64's cooperative scheduler using a `running_queue` [ultramodern/include/ultramodern/ultramodern.hpp:46-52]() and semaphores to ensure only one "game thread" executes at a time, matching the single-core nature of the original MIPS R4300i.

For details, see [Threading and Scheduling (#3.1)](#).

#### Event System and Hardware Interrupts
Hardware interrupts (VI, SP, SI, etc.) are emulated using an asynchronous event system. A dedicated `vi_thread_func` manages frame timing and signals the game via `OSMesgQueue`. The system uses a `BlockingConcurrentQueue` to handle cross-thread communication between the host's hardware events and the recompiled game code.

For details, see [Event System and Hardware Interrupt Emulation (#3.2)](#).

#### Audio Interface (AI)
The Audio Interface emulation manages the transfer of PCM samples from RDRAM to the host audio device. It provides `queue_audio_buffer` [ultramodern/include/ultramodern/ultramodern.hpp:122]() to handle DMA-like transfers and uses frequency callbacks to match the game's requested sample rate.

For details, see [Audio Interface (#3.3)](#).

#### Input and Controller Handling (SI)
Input is emulated via the Serial Interface (SI). `ultramodern` maps host controller inputs to the `OSContPad` structure and supports peripheral emulation, including the Rumble Pak and Controller Pak.

For details, see [Input and Controller Handling (#3.4)](#).

#### RSP Task Handling
The Reality Signal Processor (RSP) is emulated by intercepting `OSTask` structures. Depending on the task type (e.g., `M_GFXTASK`), `ultramodern` dispatches the task to registered microcode handlers or the renderer context.

For details, see [RSP Task Handling (#3.5)](#).

---

### System Integration Diagram

The following diagram illustrates how `ultramodern` bridges recompiled game code to the host hardware via its internal subsystems.

**Subsystem Interconnect**
```mermaid
graph TD
    subgraph "Recompiled Game Code (MIPS Space)"
        GC["Game Logic"]
        OS["libultra Symbols (osStartThread, etc)"]
    end

    subgraph "ultramodern (Host Space)"
        TC["Thread Control (UltraThreadContext)"]
        EQ["Event Queue (BlockingConcurrentQueue)"]
        AI["Audio Interface (queue_audio_buffer)"]
        SI["Serial Interface (osContStartReadData)"]
    end

    subgraph "Host Callbacks"
        RC["Renderer Context"]
        AC["Audio Callbacks"]
        IC["Input Callbacks"]
    end

    GC --> OS
    OS --> TC
    OS --> EQ
    TC -- "Resumes/Waits" --> EQ
    EQ -- "Interrupt Signals" --> TC
    OS --> AI
    OS --> SI
    AI --> AC
    SI --> IC
    EQ --> RC
```
**Sources:** [ultramodern/include/ultramodern/ultramodern.hpp:24-85](), [ultramodern/src/threads.cpp:153-187]()

---

### Thread Lifecycle Mapping

This diagram shows how a recompiled call to `osCreateThread` maps to host `std::thread` management within `ultramodern`.

**Thread Mapping Logic**
```mermaid
sequenceDiagram
    participant G as Recompiled Game
    participant U as ultramodern::threads
    participant H as Host std::thread

    G->>U: osCreateThread(OSThread* t, ...)
    U->>H: Create std::thread(_thread_func)
    activate H
    H->>H: Set name (get_game_thread_name)
    H->>U: Signal initialized semaphore
    H->>H: wait_for_resumed(UltraThreadContext)
    deactivate H
    U->>G: Return to caller
    G->>U: osStartThread(OSThread* t)
    U->>H: Signal running semaphore
    activate H
    H->>G: Execute entrypoint_func(arg)
    deactivate H
```
**Sources:** [ultramodern/src/threads.cpp:153-211](), [ultramodern/include/ultramodern/ultramodern.hpp:24-28]()

---

