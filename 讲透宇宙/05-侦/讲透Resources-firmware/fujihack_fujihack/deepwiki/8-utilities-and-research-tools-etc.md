<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 8 Utilities and Research Tools (etc/) · fetched 2026-11-16 -->

# Utilities and Research Tools (etc/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/NOTES.md](etc/NOTES.md)
- [etc/ab-int.c](etc/ab-int.c)
- [etc/decrypt.c](etc/decrypt.c)
- [etc/diff.c](etc/diff.c)
- [etc/find.c](etc/find.c)
- [etc/ramcmp.c](etc/ramcmp.c)
- [etc/romstart.c](etc/romstart.c)
- [etc/screen.c](etc/screen.c)
- [etc/script/AUTO_ACT.SCR](etc/script/AUTO_ACT.SCR)
- [etc/script/Makefile](etc/script/Makefile)

</details>



The `etc/` directory serves as the research and development hub for the Fujihack project. It contains a collection of standalone C utilities for analyzing firmware blobs, scripts for interacting with the camera's hidden boot behaviors, and a sophisticated emulation environment based on the Unicorn engine. These tools are essential for reverse-engineering new camera models and verifying code behavior before deploying to physical hardware.

## High-Level Research Workflow

The tools in `etc/` bridge the gap between a raw RAM dump and a functional hack. The typical workflow involves:
1.  **Extraction**: Using `etc/dump.S` or `src/util.c` to pull memory to an SD card.
2.  **Analysis**: Identifying firmware boundaries and entry points using `etc/romstart.c` and `etc/find.c`.
3.  **Verification**: Running the `hack.bin` payload within the `etc/unicorn/` emulator to ensure logic correctness without risking a camera brick.

### Code-to-System Relationship
The following diagram illustrates how research tools interact with camera data and the development cycle.

**Research Tool Data Flow**
```mermaid
graph TD
    subgraph "Camera Hardware Space"
        [RAM_DUMP]
        [SD_CARD]
    end

    subgraph "Research Utility Space (etc/)"
        D[etc/decrypt.c]
        F[etc/find.c]
        R[etc/romstart.c]
        C[etc/ramcmp.c]
        U[etc/unicorn/main.py]
    end

    subgraph "Build Entity Space"
        H[hack.bin]
        S[src/Linker.ld]
    end

    [RAM_DUMP] --> D
    D --> |"Decrypted Firmware"| F
    F --> |"Pattern Match"| S
    [RAM_DUMP] --> R
    R --> |"Detect Load Offset"| S
    H --> U
    U --> |"Validate Logic"| H
```
Sources: [etc/decrypt.c:10-31](), [etc/find.c:4-43](), [etc/romstart.c:7-25](), [etc/unicorn/main.py:1-50]()

---

## Firmware Analysis Tools
The project includes several C-based utilities designed to process and compare large binary blobs (RAM/ROM dumps).

*   **Pattern Matching**: `etc/find.c` is used to locate specific strings or instruction patterns within a `RAM.BIN` file [etc/find.c:5-39]().
*   **Decryption**: `etc/decrypt.c` facilitates the separation of standard firmware and encrypted regions using model-specific memory definitions like `MEM_FIRM_START` and `MEM_CRYPT_START` [etc/decrypt.c:13-19]().
*   **Comparison**: `etc/diff.c` and `etc/ramcmp.c` allow for bitwise or threshold-based comparison of memory dumps to identify dynamic regions or state changes [etc/diff.c:7-49](), [etc/ramcmp.c:20-28]().
*   **Offset Detection**: `etc/romstart.c` assists in finding the base address of the ROM within a RAM dump by comparing the output of the build system against a known dump [etc/romstart.c:11-23]().

For details on these utilities and the S3 file format parser, see [Firmware Analysis Tools](#8.1).

---

## Unicorn Emulator Harness
Located in `etc/unicorn/`, this toolset provides a Python-based ARM emulation environment. It allows developers to test `hack.bin` in isolation by simulating the camera's memory map.

*   **MMIO Simulation**: Maps hardware registers (e.g., at `0x40000000`) and provides a debug I/O region at `0x10000000`.
*   **Validation**: Uses `addr2line` integration to provide meaningful backtraces during emulation crashes.
*   **Test Payloads**: Includes `entry.S`, `stub.S`, and `rust.rs` for creating minimal test cases that exercise the `hack.bin` logic without needing a physical camera.

For details on the emulator configuration and usage, see [Unicorn Emulator Harness](#8.2).

---

## Diagnostic Utilities and Scripts
This category covers scripts and specialized code used to trigger internal camera behaviors or perform benchmarks.

*   **Auto-Activation Scripts**: `etc/script/AUTO_ACT.SCR` is a research artifact targeting the camera's "Automatically Activated Script" mechanism. It requires specific Windows-style line endings to avoid crashing the camera [etc/script/AUTO_ACT.SCR:1-3]().
*   **Performance Benchmarking**: `src/util.c` contains routines for testing SD card write speeds (`cardspeed`) and dumping the full 256MB/512MB RAM space to the filesystem.
*   **Model Database**: `etc/models.json` serves as the central repository for camera capabilities, used by the build system to generate model-specific headers.

For details on diagnostic routines and the script loader, see [Diagnostic Utilities and Scripts](#8.3).

---

## Research Notes and Findings
The `etc/NOTES.md` file contains documented observations from the reverse-engineering process:
*   **Firmware Versioning**: Observations on how the camera validates firmware update versions and the hex printing of version numbers [etc/NOTES.md:6-15]().
*   **Secret Menus**: References to "OSD DEBUG MODE SCREEN SELECT" and other strings suggesting hidden diagnostic interfaces [etc/NOTES.md:35-40]().
*   **Embedded Components**: Identification of SQLite usage and the presence of "Happy Birthday!" strings in the firmware [etc/NOTES.md:18-33]().

**Entity Association: Research Tools to Code**
| Tool / File | Purpose | Key Code Symbols |
| :--- | :--- | :--- |
| `etc/decrypt.c` | Firmware Decryption | `MEM_FIRM_START`, `MEM_CRYPT_START` |
| `etc/ab-int.c` | Debugger Int Decoding | `generate()`, `read()` |
| `etc/screen.c` | Buffer Visualization | `CNFGBlitImage`, `SCREEN_WIDTH` |
| `etc/script/Makefile` | Script Deployment | `AUTO_ACT.SCR`, `awk 'sub("$$", "\r")'` |

Sources: [etc/decrypt.c:1-10](), [etc/ab-int.c:6-52](), [etc/screen.c:7-45](), [etc/script/Makefile:4-6](), [etc/NOTES.md:1-55]()

---

