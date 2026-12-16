<!-- source: DeepWiki mcp.deepwiki.com · repo patois/RETracker · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rsrc/retracker.png](rsrc/retracker.png)

</details>



`RETracker` is a reverse-engineering framework for the Polyend Tracker written in Python [README.md:3-3]. It relies on unofficial firmware patches that replace the device's stock, unused USB RAWHID handler with a custom communication interface [README.md:4-5]. This custom USB handler enables several advanced capabilities controlled from a host computer via USB, including memory reading and writing, remote code execution, and a functional unidirectional file transfer to the Tracker's SD card [README.md:9-18].

Sources: [README.md:3-18]()

## Architecture Overview

The RETracker framework is structured around a firmware patching pipeline, a host-side command-line interface, core communication and memory management modules, dynamic payload plugins (polyps), and assembler/disassembler utilities. 

```mermaid
graph TD
    subgraph "Host Tools & CLI"
        A[fwtool.py]
        B[retracker.py]
    end
    subgraph "Core Packages"
        C[tracker/firmware.py]
        D[tracker/memory.py]
        E[tools/asm.py]
    end
    subgraph "Dynamic Modules"
        F[polyp/pads.py]
        G[polyp/scroller.py]
        H[polyp/screen.py]
    end
    A -->|patches IntelHex| C
    B -->|controls USB transport| D
    B -->|uses assembly tools| E
    D -->|loads and executes| F
    D -->|loads and executes| G
    D -->|loads and executes| H
```
*Diagram 1: RETracker Architecture Map linking host utilities, core package modules, and dynamic polyp plugins.*

Sources: [README.md:31-46](), [README.md:85-117](), [README.md:120-120]()

### Component Breakdown
- **`fwtool.py`**: Unpacks, patches, and repacks Polyend Tracker `.ptf` firmware images encoded in IntelHex format [README.md:35-46], [README.md:85-88].
- **`retracker.py`**: The primary host-side CLI workhorse that handles argument parsing, USB connection routing, memory dumps, disassembly, and polyp execution [README.md:91-117].
- **`tracker/`**: Core Python package containing firmware patching definitions (`firmware.py`) [README.md:87], memory interaction logic, and the USB transport class.
- **`tools/`**: Utility modules such as `tools/asm.py`, which integrates `keystone` and `capstone` for assembly and disassembly operations [README.md:107-110].
- **`polyp/`**: A collection of dynamic, position-independent code modules (polyps) like `pads.py`, `scroller.py`, and `screen.py` that can be assembled on the host and executed in the Tracker's RAM [README.md:20-20], [README.md:109-110].

Sources: [README.md:35-46](), [README.md:85-117](), [README.md:107-110]()

## Child Pages and Further Reading

This documentation is structured hierarchically. For low-level specifications, hardware details, and initial setup instructions, please consult the child pages:

- **[Getting Started and Dependencies](#1.1)** — Covers the complete installation guide, required Python 3 dependencies (`pyusb`, `keystone`, `capstone`, `intelhex`), firmware flashing procedures via the SD card, the emergency update recovery process, and safety caveats [README.md:27-80].
- **[Target Hardware and Memory Map](#1.2)** — Details the underlying MK66FX / Teensy 3.6-like ARM Cortex-M hardware target, ARM versus Thumb instruction set conventions, known RAM scratchpads (`0x70100000`), device structure offsets (`0x2000xxxx`), and firmware symbol addresses.

Sources: [README.md:27-80]()

---

