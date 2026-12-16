<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [i18n/el.po](i18n/el.po)
- [i18n/es_ES.po](i18n/es_ES.po)
- [i18n/fr.po](i18n/fr.po)
- [i18n/pcsx-redux.pot](i18n/pcsx-redux.pot)
- [i18n/pt_BR.po](i18n/pt_BR.po)
- [i18n/sv.po](i18n/sv.po)
- [i18n/uk.po](i18n/uk.po)
- [i18n/zh_CN.po](i18n/zh_CN.po)
- [src/core/OpenGL_GPU/gpu_opengl.cc](src/core/OpenGL_GPU/gpu_opengl.cc)
- [src/core/OpenGL_GPU/gpu_opengl.h](src/core/OpenGL_GPU/gpu_opengl.h)
- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/display.cc](src/core/display.cc)
- [src/core/gpu.cc](src/core/gpu.cc)
- [src/core/gpu.h](src/core/gpu.h)
- [src/core/psxdma.cc](src/core/psxdma.cc)
- [src/core/psxhw.cc](src/core/psxhw.cc)
- [src/core/psxhw.h](src/core/psxhw.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/psxmem.cc](src/core/psxmem.cc)
- [src/core/psxmem.h](src/core/psxmem.h)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/spu.h](src/core/spu.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [src/gpu/soft/draw.cc](src/gpu/soft/draw.cc)
- [src/gpu/soft/gpu.cc](src/gpu/soft/gpu.cc)
- [src/gpu/soft/interface.h](src/gpu/soft/interface.h)
- [src/spu/adsr.cc](src/spu/adsr.cc)
- [src/spu/adsr.h](src/spu/adsr.h)
- [src/spu/debug.cc](src/spu/debug.cc)
- [src/spu/dma.cc](src/spu/dma.cc)
- [src/spu/freeze.cc](src/spu/freeze.cc)
- [src/spu/interface.h](src/spu/interface.h)
- [src/spu/registers.cc](src/spu/registers.cc)
- [src/spu/reverb.cc](src/spu/reverb.cc)
- [src/spu/reverb.h](src/spu/reverb.h)
- [src/spu/spu.cc](src/spu/spu.cc)
- [src/spu/types.h](src/spu/types.h)
- [src/spu/xa.cc](src/spu/xa.cc)
- [src/support/opengl.h](src/support/opengl.h)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the PCSX-Redux project. It serves as a technical reference for onboarding engineers to understand how PlayStation 1 hardware concepts and internal architecture map directly to the emulator's implementation classes and data structures.

## Core Emulation & Architecture Terms

### R3000A
The MIPS R3000A is the primary CPU of the PlayStation 1. In PCSX-Redux, it is abstracted by the `R3000Acpu` base class [src/core/r3000a.h:96-96](). The emulator supports multiple implementations:
*   `InterpretedCPU`: A pure interpreter executing MIPS instructions [src/core/psxinterpreter.cc:91-93]().
*   `DynaRecCPU`: Dynamic recompilers translating MIPS code into x86-64 or ARM64 host machine code.

Sources: [src/core/r3000a.h:96-96](), [src/core/psxinterpreter.cc:91-93]()

### GTE (Geometry Transformation Engine / COP2)
A fixed-point math coprocessor integrated as COP2, utilized for 3D graphics calculations (rotations, translations, lighting). Its state is stored in `psxCP2Data` and `psxCP2Ctrl` [src/core/r3000a.h:130-164]().

Sources: [src/core/r3000a.h:130-164]()

### PGXP (Parallel Geometry Xtension)
A precision geometry pipeline implemented in `src/core/pgxp_cpu.h` and related files that bypasses the PS1's native fixed-point limitations by tracking double-precision floating-point coordinates alongside emulated registers.

Sources: [src/core/psxinterpreter.cc:29-31]()

### MDEC (Macroblock Decoder)
The hardware decoder responsible for decompressing motion video (STR/MDEC streams). Managed within `src/core/mdec.h`.

Sources: [src/core/r3000a.cc:32-32]()

### SPU (Sound Processing Unit)
The audio synthesis unit containing 24 ADPCM channels, ADSR envelope generators, and reverb effects. Implemented via the `SPU::impl` class [src/spu/interface.h:71-71]().

Sources: [src/spu/interface.h:71-71]()

### ADPCM (Adaptive Differential Pulse Code Modulation)
The audio compression format used extensively for PlayStation sound samples and XA streams stored in SPU RAM.

Sources: [src/core/cdrom.cc:133-134]()

### DynaRec (Dynamic Recompiler)
The JIT compiler subsystem that translates MIPS instruction blocks into native host instructions (x86-64 / ARM64) for high-speed execution [src/core/r3000a.h:42-45]().

Sources: [src/core/r3000a.h:42-45]()

### LUT (Look-Up Table)
Used throughout the codebase for fast indexing, notably `m_readLUT` and `m_writeLUT` in the `Memory` class which map 32-bit MIPS addresses to host pointers [src/core/psxmem.cc:101-102]().

Sources: [src/core/psxmem.cc:101-102]()

### SIO / SIO1 (Serial Input/Output)
The serial communication interfaces. SIO (`src/core/sio.h`) handles gamepads and memory cards, while SIO1 (`src/core/sio1.h`) supports link-cable and fast serial communications.

Sources: [src/core/r3000a.cc:34-35]()

### PCdrv (PC Driver / Host File I/O)
A debugging mechanism allowing emulated PlayStation software to access the host filesystem via special `BREAK` instructions [src/core/r3000a.cc:85-165]().

Sources: [src/core/r3000a.cc:85-165]()

### OpenBIOS
A free, open-source replacement for the original PlayStation BIOS, maintained as part of the `src/mips` submodule and loaded during emulator reset [src/core/r3000a.cc:68-68]().

Sources: [src/core/r3000a.cc:68-68]()

### PSYQo
A modern C++ development library (housed under the `src/mips` Nugget submodule) providing frameworks (`Application`, `Scene`, `Gpu`) for writing native PlayStation software [src/mips/psyqo/src/application.cpp:1-1]().

Sources: [src/mips/psyqo/src/application.cpp:1-1]()

### msan (Memory Sanitizer)
An internal memory tracking layer integrated into `Memory` (`src/core/psxmem.cc`) and GPU DMA handlers (`src/core/gpu.cc`) to detect uninitialized or invalid memory accesses.

Sources: [src/core/psxmem.cc:88-97](), [src/core/gpu.cc:338-344]()

### CLUT (Color Look-Up Table)
A palette structure stored in VRAM used by 4-bit and 8-bit indexed textured primitives in the rendering pipelines [src/core/OpenGL_GPU/gpu_opengl.h:149-149]().

Sources: [src/core/OpenGL_GPU/gpu_opengl.h:149-149]()

### GP0 / GP1
The primary GPU command registers. GP0 processes drawing commands and VRAM data transfers, while GP1 handles display configuration and reset commands.

Sources: [src/core/gpu.cc:45-102]()

### CDDA / XA
Digital audio formats streamed from CD-ROM sectors. `CDRom` (`src/core/cdrom.cc`) and SPU helpers decode and mix these streams into the audio output pipeline.

Sources: [src/core/cdrom.cc:133-143]()

### PsyQ
Sony's official legacy software development kit (SDK) for the PlayStation 1, supported via compilation targets and asset parsers.

Sources: [src/supportpsx/binloader.h:1-1]()

### Nugget
The submodule containing bare-metal test code, OpenBIOS, and the PSYQo C++ library source files.

Sources: [src/core/psxmem.cc:27-28]()

### Zep
A text editor component integrated into the ImGui layer to support live shader and script editing [src/core/OpenGL_GPU/gpu_opengl.cc:524-524]().

Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:524-524]()

### EventBus
An event dispatch mechanism located in `src/support/` used for decoupled system notification routing (e.g., reset signals, configuration changes) [src/core/psxmem.cc:88-88]().

Sources: [src/core/psxmem.cc:88-88]()

### Slice
A lightweight buffer view primitive in `src/support/` representing contiguous spans of memory without ownership overhead.

Sources: [src/support/file.h:1-1]()

### UVFile
An asynchronous file I/O wrapper built around `libuv` found in `src/support/` for non-blocking resource loading.

Sources: [src/support/file.h:1-1]()

---

## System to Code Entity Mapping

The following diagrams bridge natural language domain concepts to their exact C++ class and module implementations in the codebase.

**Diagram: Domain Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R3000["R3000A CPU"]
        GPUAPI["GPU Pipeline"]
        AUDIO["SPU Audio"]
        DISK["CD-ROM Subsystem"]
    end

    subgraph "CodeEntitySpace"
        R3000Impl["PCSX::R3000Acpu / InterpretedCPU"]
        GPUImpl["PCSX::GPU / OpenGL_GPU / SoftGPU"]
        SPUImpl["PCSX::SPU::impl"]
        CDRomImpl["PCSX::CDRom"]
    end

    R3000 --> R3000Impl
    GPUAPI --> GPUImpl
    AUDIO --> SPUImpl
    DISK --> CDRomImpl
```
Sources: [src/core/r3000a.h:96-96](), [src/core/psxinterpreter.cc:91-93](), [src/core/OpenGL_GPU/gpu_opengl.cc:34-34](), [src/gpu/soft/gpu.cc:104-104](), [src/spu/interface.h:71-71](), [src/core/cdrom.cc:45-45]()

**Diagram: Memory and Debug Subsystem Mapping**
```mermaid
graph TD
    subgraph "DomainConcepts"
        Mems["Memory & LUTs"]
        Debugger["PCdrv Host I/O"]
        Sanitizer["Memory Sanitizer"]
    end

    subgraph "CodeClasses"
        MemClass["PCSX::Memory"]
        R3000Core["PCSX::R3000Acpu (exception handler)"]
        MsanFields["Memory::m_msanRAM"]
    end

    Mems --> MemClass
    Debugger --> R3000Core
    Sanitizer --> MsanFields
```
Sources: [src/core/psxmem.cc:88-102](), [src/core/r3000a.cc:85-165]()