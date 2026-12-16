<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 2 Core Architecture & Emulation Layer · fetched 2026-11-16 -->

# Core Architecture & Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/include/psyz.h](psyz/include/psyz.h)
- [psyz/include/psyz/audio.h](psyz/include/psyz/audio.h)
- [psyz/include/psyz/cd.h](psyz/include/psyz/cd.h)
- [psyz/include/psyz/dma.h](psyz/include/psyz/dma.h)
- [psyz/include/psyz/gpu.h](psyz/include/psyz/gpu.h)
- [psyz/include/psyz/input.h](psyz/include/psyz/input.h)
- [psyz/include/psyz/spu.h](psyz/include/psyz/spu.h)
- [psyz/include/psyz/timers.h](psyz/include/psyz/timers.h)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)

</details>



The PSY-Z core architecture is designed to bridge the gap between legacy PlayStation 1 (PS1) software and modern host platforms (PC, PSP, etc.) by providing a high-fidelity emulation of PS1 hardware registers and BIOS behaviors. It employs a multi-tiered execution model that allows decompiled PSY-Q library code to function as if it were running on original MIPS hardware.

### Execution Model

PSY-Z follows a four-tier execution model to translate game logic into host system calls. This structure ensures that the game code remains largely untouched, while the underlying hardware interactions are intercepted and emulated.

1.  **Game Layer**: The original C source code of the PS1 game.
2.  **PSY-Q API Layer**: Decompiled versions of original Sony libraries (e.g., `libgpu`, `libspu`, `libgte`). These libraries interact with what they believe are hardware registers.
3.  **Psyz_ Emulation Layer**: A platform-agnostic layer that emulates PS1 hardware components (DMA, SPU registers, GPU command FIFO). These functions use the `Psyz_` prefix.
4.  **Psyz_Subsystem Backends**: Platform-specific implementations (SDL3, PSP hardware) that perform the actual rendering, audio mixing, and file I/O. These use prefixes like `Psyz_Audio` or `Psyz_Video`.

Execution Flow Diagram:
```mermaid
graph TD
    subgraph ["Game Logic Space"]
        GAME["Game Code"]
    end

    subgraph ["PSY-Q Decomp Layer (decomp/src/)"]
        LIBSND["libsnd.h / libspu.h"]
        LIBGPU["libgpu.h"]
    end

    subgraph ["Hardware Emulation Layer (src/psyz/)"]
        PSYZ_SPU["Psyz_SpuWrite / Psyz_SpuRead"]
        PSYZ_GPU["Psyz_GpuWriteGP0 / Psyz_GpuExeque"]
        PSYZ_DMA["Psyz_DmaWrite"]
    end

    subgraph ["Platform Backend (src/platform/ / src/psp/)"]
        BACK_AUDIO["Psyz_Audio (SDL3 / sceAudio)"]
        BACK_VIDEO["Psyz_Video (OpenGL / SDL3_GPU / sceGu)"]
    end

    GAME --> LIBSND
    GAME --> LIBGPU
    LIBSND --> PSYZ_SPU
    LIBGPU --> PSYZ_GPU
    PSYZ_SPU --> BACK_AUDIO
    PSYZ_GPU --> BACK_VIDEO
    PSYZ_DMA -.-> PSYZ_GPU
    PSYZ_DMA -.-> PSYZ_SPU
```
Sources: [psyz/include/psyz.h:25-30](), [psyz/include/psyz.h:9-23]()

---

### Naming Conventions & Integration

PSY-Z strictly separates public-facing PS1 APIs from internal emulation logic using specific prefixes.

| Prefix | Scope | Description |
| :--- | :--- | :--- |
| `Psyz_` | Platform-Agnostic | Emulates PS1 hardware characteristics (e.g., `Psyz_SpuWrite`). [psyz/include/psyz.h:9-15]() |
| `Psyz_{Subsystem}` | Platform-Specific | Lowest abstraction layer; communicates with host drivers (e.g., `Psyz_AudioInit`). [psyz/include/psyz.h:17-23]() |
| `Psyz` | Types | Platform-agnostic type definitions. [psyz/include/psyz.h:9-9]() |

#### Code Integration Example: SPU Emulation
Decompiled libraries like `libsnd` are modified to use these emulation hooks instead of direct memory-mapped I/O (MMIO). For example, the `SPUW` (SPU Write) macro is redefined to call `Psyz_SpuWrite` when compiled for the PSY-Z environment.

```c
// Example of how decompiled code maps to emulation hooks
#ifdef __psyz
#define SPUW(field, val) Psyz_SpuWrite(offsetof(SPU_RXX, field), val)
#else
#define SPUW(field, val) _svm_sreg->field = (val)
#endif
```
Sources: [psyz/src/psyz/libsnd.c:21-31](), [decomp/src/libsnd/libsnd_private.h:188-203]()

---

### Core Subsystems

The emulation layer is divided into several specialized subsystems, each mimicking a specific piece of the PS1 architecture.

#### System & BIOS API (libapi / libetc)
This subsystem shims the PS1 BIOS. It handles VSync timing, event management (`OpenEvent`), and root counter (timer) emulation. It also provides the `Psyz_PadsGet` interface to poll host input devices and present them to the game in the standard 34-byte PS1 controller buffer format.
*   **Key Entities**: `Psyz_PadsGet`, `Psyz_RcntAdd`.
*   **For details, see [System & BIOS API (libapi / libetc)](#2.1)**.
Sources: [psyz/include/psyz/input.h:50-63](), [psyz/include/psyz/timers.h:22-22]()

#### DMA & Memory Card (libcard / dma)
Emulates the PS1 Direct Memory Access controller and the Memory Card interface. DMA transfers are intercepted via `Psyz_DmaWrite`, which routes data between subsystems (e.g., moving CD-ROM data to SPU RAM). The memory card layer handles filesystem path translation, mapping `bu00:` and `bu10:` to host directories.
*   **Key Entities**: `Psyz_DmaWrite`, `PsyzDmaChannel`.
*   **For details, see [DMA & Memory Card (libcard / dma)](#2.2)**.
Sources: [psyz/include/psyz/dma.h:18-38]()

#### Graphics & GPU (libgpu / libgs)
Intercepts GP0 and GP1 commands. Instead of writing to a physical GPU, `Psyz_GpuWriteGP0` buffers commands into a software queue that is eventually flushed to a modern rendering backend (OpenGL or SDL3 GPU).
*   **Key Entities**: `Psyz_GpuWriteGP0`, `Psyz_GpuExeque`, `Psyz_GpuDisplayCommand`.
*   **For details, see [Graphics Subsystem](#3)**.
Sources: [psyz/include/psyz/gpu.h:24-53]()

#### Audio & SPU (libspu / libsnd)
Provides a cycle-accurate 24-voice ADPCM SPU emulator. It manages a 512KB SPU RAM buffer and generates 44100Hz stereo PCM audio. The platform backend pulls these samples via `Psyz_SpuPullSamples` to feed the host's audio driver.
*   **Key Entities**: `Psyz_SpuWrite`, `Psyz_SpuPullSamples`, `Psyz_SpuFifoWriteBulk`.
*   **For details, see [Audio Subsystem](#5)**.
Sources: [psyz/include/psyz/spu.h:19-21](), [psyz/include/psyz/spu.h:47-47](), [psyz/include/psyz/spu.h:140-140]()

#### CD-ROM (libcd)
Simulates the CD-ROM drive, including CUE/BIN parsing and XA-ADPCM audio decoding. It allows the game to perform sector-based reads which are translated into host file offsets.
*   **Key Entities**: `Psyz_CdSetDiskPath`, `Psyz_CdPullSamples`.
*   **For details, see [CD-ROM Subsystem (libcd)](#6)**.
Sources: [psyz/include/psyz/cd.h:37-57]()

---

