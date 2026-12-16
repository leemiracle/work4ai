<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 4 Geometry Transformation Engine (GTE / libgte) · fetched 2026-11-16 -->

# Geometry Transformation Engine (GTE / libgte)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [psyz/include/libgte.h](psyz/include/libgte.h)
- [psyz/include/psyz/gte.h](psyz/include/psyz/gte.h)
- [psyz/src/psyz/libgte.c](psyz/src/psyz/libgte.c)
- [psyz/tests/test_libgte.cpp](psyz/tests/test_libgte.cpp)

</details>



The Geometry Transformation Engine (GTE) in PSY-Z is a fixed-point math library and coprocessor emulator that replicates the PlayStation's COP2 hardware behavior. It provides the high-speed 3D coordinate transformations, lighting calculations, and matrix operations required for real-time 3D rendering.

The implementation is designed for accuracy, utilizing 64-bit variables to emulate the 44-bit internal accumulators and saturation logic of the original hardware [psyz/src/psyz/libgte.c:7-9](). It has been verified against industry-standard test suites like the PCSX Redux GTE tests [psyz/src/psyz/libgte.c:15-17]().

### Architecture Overview

The GTE subsystem is organized into a three-layer architecture to support both high-level C-based game logic and low-level MIPS instruction emulation.

#### GTE System Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        HighLevelAPI["High-Level Math API"]
        InternalState["Register File & Accumulators"]
        Bridge["Emulator Bridge Interface"]
    end

    subgraph "Code Entity Space"
        libgte_h["libgte.h"]
        libgte_c["libgte.c"]
        psyz_gte_h["psyz/gte.h"]
        
        V0_V2["V0, V1, V2 (SVECTOR)"]
        MAC0_3["MAC0, MAC1, MAC2, MAC3 (int)"]
        FLAG["FLAG (unsigned int)"]
        
        InitGeom["InitGeom()"]
        RotTransPers["RotTransPers()"]
        Psyz_GteCommand["Psyz_GteCommand()"]
        Psyz_GteDataWrite["Psyz_GteDataWrite()"]
    end

    libgte_h --> HighLevelAPI
    libgte_c --> InternalState
    psyz_gte_h --> Bridge

    HighLevelAPI --> InitGeom
    HighLevelAPI --> RotTransPers
    InternalState --> V0_V2
    InternalState --> MAC0_3
    InternalState --> FLAG
    Bridge --> Psyz_GteCommand
    Bridge --> Psyz_GteDataWrite

    RotTransPers --> Psyz_GteCommand
```
**Sources:** [psyz/include/libgte.h:231-240](), [psyz/src/psyz/libgte.c:20-61](), [psyz/include/psyz/gte.h:74-83]()

---

### GTE Instruction Set & Register File
The core of the GTE is its register file, consisting of 32 data registers (COP2 data) and 32 control registers (COP2 control) [psyz/include/psyz/gte.h:15-62](). This layer handles the heavy lifting of fixed-point arithmetic, including:
*   **Vector Registers:** `V0`, `V1`, `V2` for 16-bit input coordinates [psyz/src/psyz/libgte.c:20-22]().
*   **Accumulators:** 44-bit math accumulators `MAC1-3` and a 32-bit `MAC0` [psyz/src/psyz/libgte.c:43-46]().
*   **FIFOs:** Screen XY (`SX`/`SY`) and Z (`SZ`) FIFOs that store the results of perspective transformations [psyz/src/psyz/libgte.c:29-42]().
*   **Saturation Logic:** Detailed `FLAG` register bits to track overflows and saturation in color and coordinate calculations [psyz/src/psyz/libgte.c:66-87]().

For details on register indices and opcode emulation, see [GTE Instruction Set & Register File](#4.1).

---

### High-Level API & Math Functions
The `libgte.h` interface provides the public API used by game code. This layer abstracts the coprocessor instructions into standard C functions [psyz/include/libgte.h:5-23]().
*   **Matrix Management:** Functions like `RotMatrix`, `MulMatrix`, and `SetTransMatrix` [psyz/src/psyz/libgte.c:113-135]().
*   **Transformations:** High-level wrappers for perspective projection such as `RotTransPers`, `RotTransPers3`, and `RotTransPers4` [psyz/tests/test_libgte.cpp:42-49]().
*   **Fixed-Point Math:** Optimized trig functions like `rsin` and `rcos`, and the hardware-accurate `SquareRoot` implementations [psyz/src/psyz/libgte.c:202-210]().

For details on geometry setup and matrix math, see [GTE High-Level API & Math Functions](#4.2).

---

### Emulator Bridge Interface
The Emulator Bridge, defined in `psyz/gte.h`, allows external MIPS emulators or static recompilers to interface directly with the GTE state [psyz/include/psyz/gte.h:5-8]().
*   **Command Dispatch:** `Psyz_GteCommand` processes 25-bit MIPS COP2 instruction words [psyz/include/psyz/gte.h:74]().
*   **Register Access:** `Psyz_GteDataRead/Write` and `Psyz_GteCtrlRead/Write` facilitate the movement of data between the MIPS CPU and the GTE [psyz/include/psyz/gte.h:24-62]().
*   **Bulk Loading:** Optimized functions like `Psyz_GteLdv3` for loading multiple vectors at once to minimize overhead [psyz/include/psyz/gte.h:92]().

#### GTE Data Flow Bridge
```mermaid
graph LR
    subgraph "MIPS CPU (Emulator)"
        MTC2["MTC2 (Move to COP2)"]
        COP2_OP["COP2 Instruction"]
        MFC2["MFC2 (Move from COP2)"]
    end

    subgraph "PSY-Z GTE Bridge"
        Psyz_GteDataWrite["Psyz_GteDataWrite()"]
        Psyz_GteCommand["Psyz_GteCommand()"]
        Psyz_GteDataRead["Psyz_GteDataRead()"]
    end

    subgraph "Internal GTE State"
        Regs["Data/Ctrl Registers"]
        ALU["Fixed-Point ALU"]
    end

    MTC2 --> Psyz_GteDataWrite
    COP2_OP --> Psyz_GteCommand
    Psyz_GteDataRead --> MFC2

    Psyz_GteDataWrite --> Regs
    Psyz_GteCommand --> ALU
    ALU <--> Regs
    Regs --> Psyz_GteDataRead
```
**Sources:** [psyz/include/psyz/gte.h:15-74](), [psyz/src/psyz/libgte.c:20-61]()

For details on integrating the GTE with a CPU emulator, see [GTE Emulator Bridge Interface](#4.3).

---

