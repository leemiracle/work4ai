<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 8 PSY-Q Decompilation (decomp/) · fetched 2026-11-16 -->

# PSY-Q Decompilation (decomp/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/decomp.yaml](.github/workflows/decomp.yaml)
- [bin/psyqlib.sh](bin/psyqlib.sh)
- [decomp/.gitignore](decomp/.gitignore)
- [decomp/LICENSE](decomp/LICENSE)
- [decomp/Makefile](decomp/Makefile)
- [decomp/README.md](decomp/README.md)
- [decomp/diff_settings.py](decomp/diff_settings.py)
- [decomp/psyq-gen.sh](decomp/psyq-gen.sh)
- [decomp/psyq.ld](decomp/psyq.ld)
- [decomp/psyq400.bin.sha256](decomp/psyq400.bin.sha256)
- [decomp/rm-o-dups-350.sh](decomp/rm-o-dups-350.sh)
- [decomp/rm-o-dups-400.sh](decomp/rm-o-dups-400.sh)
- [decomp/rm-o-dups-470.sh](decomp/rm-o-dups-470.sh)
- [decomp/splat400.yaml](decomp/splat400.yaml)
- [decomp/src/libapi/counter.c](decomp/src/libapi/counter.c)
- [decomp/src/libspu/libspu_private.h](decomp/src/libspu/libspu_private.h)
- [decomp/symbols.400.txt](decomp/symbols.400.txt)
- [requirements.txt](requirements.txt)

</details>



The `decomp/` directory contains a bit-perfect decompilation project for the Sony PSY-Q SDK, specifically targeting version 4.0. The primary goal is to provide a reference implementation that exactly matches the original MIPS binaries, allowing PSY-Z to link against original SDK logic where emulation is not required or to verify the behavior of the PSY-Z hardware shims.

### Purpose and Philosophy
Unlike projects that target original unconverted `.OBJ` files, this project converts original PSY-Q library objects to GNU-compatible objects to generate an ELF binary. This enables the use of modern tooling like `splat` and `gcc-2.7.2-psx` to match functions individually [decomp/README.md:1-25](). The project focuses on PSY-Q 4.0 because it utilizes GCC 2.7.2, which offers better symbol embedding and flexibility for matching compared to older versions [decomp/README.md:27-33]().

### Toolchain and Build Process
The build system orchestrates the extraction of original `.LIB` files, conversion to ELF objects, and final linking to verify a SHA256 match against a "golden" binary.

**Key Toolchain Components:**
*   **`psyq-gen.sh`**: A shell script that invokes `mipsel-linux-gnu-gcc` to link extracted objects into `psyq400_org.elf` while maintaining a specific link order [decomp/psyq-gen.sh:1-11]().
*   **`splat`**: Used to split the original binary into individual assembly and C files based on memory maps [decomp/Makefile:92-94]().
*   **`maspsx`**: A script that processes assembly output to ensure compatibility with original ASPSX behavior, specifically handling `div` expansion [decomp/Makefile:7]().
*   **`psyq-obj-parser`**: A utility used to convert proprietary PSY-Q `.OBJ` files into standard ELF `.o` files [decomp/Makefile:105-108]().

#### Decompilation Build Flow
Title: PSY-Q Decompilation Pipeline
```mermaid
graph TD
    subgraph "Input Space"
        LIB["PSY-Q .LIB Files"]
        SYM["symbols.400.txt"]
        YAML["splat400.yaml"]
    end

    subgraph "Processing Space"
        DUMP["psyqdump"]
        PARSER["psyq-obj-parser"]
        SPLAT["splat split"]
        CC["cc1-psx-272"]
    end

    subgraph "Code Entity Space"
        SRC["decomp/src/*.c"]
        ASM["decomp/asm/*.s"]
        OBJ["build/src/*.o"]
    end

    LIB --> DUMP
    DUMP --> PARSER
    PARSER --> OBJ
    YAML --> SPLAT
    SPLAT --> ASM
    SRC --> CC
    CC --> OBJ
    OBJ --> LINK["psyq-gen.sh / ld"]
    SYM --> LINK
    LINK --> ELF["psyq400.elf"]
    ELF --> MATCH["sha256sum Check"]
```
Sources: [decomp/Makefile:70-108](), [decomp/psyq-gen.sh:1-11](), [decomp/splat400.yaml:1-27]().

### Memory Maps and Symbols
The project relies on `splat400.yaml` and `splat470.yaml` to define the VRAM layout and subsegment boundaries for the libraries. The base VRAM for the PSY-Q 4.0 library is `0x80000100` [decomp/splat400.yaml:33]().

**Symbol Tables:**
The `symbols.400.txt` file maps addresses to specific SDK function names. This allows the decompiled code to correctly reference internal SDK calls and global variables.
*   **BIOS Entry Points**: `DeliverEvent` (0x80000100), `OpenEvent` (0x80000110), etc. [decomp/symbols.400.txt:1-7]().
*   **Standard C**: `malloc` (0x80001F78), `printf` (0x80002120) [decomp/symbols.400.txt:136-145]().
*   **Hardware APIs**: `CdControl` (0x80008B54), `GPU_cw` (0x80000540) [decomp/symbols.400.txt:269, 66]().

### Library Subsystems
The decompiled code is organized by the original library names within `decomp/src/`.

| Library | Primary Responsibility | Key Files |
| :--- | :--- | :--- |
| **libapi** | BIOS syscalls, events, and counters | `counter.c`, `pad.c` |
| **libgpu** | 2D/3D primitive rendering | `sys.c`, `prim.c` |
| **libgte** | Geometry math and coprocessor logic | `sincos.c`, `geo_00.c` |
| **libspu** | Low-level SPU register management | `spu.c`, `s_ini.c` |
| **libcd** | CD-ROM command processing and ISO9660 | `bios.c`, `iso9660.c` |

#### System Integration Diagram
Title: PSY-Q Library Interactions
```mermaid
graph LR
    subgraph "libapi"
        CNT["counter.c"]
        PAD["pad.c"]
    end

    subgraph "libspu"
        SINI["s_ini.c"]
        SPRIV["libspu_private.h"]
    end

    subgraph "libgpu"
        PRIM["prim.c"]
        SYS["sys.c"]
    end

    CNT -- "SetRCnt" --> HW["PS1 Hardware / PSY-Z Emulation"]
    SINI -- "SPUW macro" --> SPRIV
    SPRIV -- "Psyz_SpuWrite" --> HW
    PRIM -- "DrawPrim" --> SYS
    SYS -- "GPU_cw" --> HW
```
Sources: [decomp/src/libapi/counter.c:17-44](), [decomp/src/libspu/libspu_private.h:154-161](), [decomp/symbols.400.txt:66]().

### Child Pages
For detailed technical breakdowns of specific library implementations, refer to the following pages:

*   **[Decompiled Graphics Libraries (libgpu / libgs / libgte)](#8.1)**: Details on primitive sorting, TMD processing, and GTE fixed-point math.
*   **[Decompiled Audio Libraries (libspu / libsnd)](#8.2)**: Deep dive into SPU register mapping (`SPU_RXX`), ADSR envelopes, and sequencer logic.
*   **[Decompiled System Libraries (libapi / libcd / libcard / libetc)](#8.3)**: Coverage of BIOS event management, ISO9660 filesystem, and Memory Card protocols.

Sources: [decomp/splat400.yaml:1-215](), [decomp/symbols.400.txt:1-273](), [decomp/Makefile:1-35](), [decomp/README.md:1-40]().

---

