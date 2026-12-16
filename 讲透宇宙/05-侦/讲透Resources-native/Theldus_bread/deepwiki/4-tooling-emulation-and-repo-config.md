<!-- source: DeepWiki mcp.deepwiki.com · repo Theldus/bread · page 4 Tooling, Emulation and Repo Config · fetched 2026-11-16 -->

# Tooling, Emulation and Repo Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bochsrc.txt](.bochsrc.txt)
- [Makefile](Makefile)

</details>



## Overview and Scope

This section provides a high-level overview of BREAD's auxiliary tooling, build orchestration, emulation environments, and symbol translation utilities. BREAD relies on a standard GNU `Makefile` to compile the host-side `bridge` program and assemble the target-side real-mode components [Makefile:28] into bootable images [Makefile:62-63]. For testing and validation without physical hardware, the repository includes configurations for both Bochs and QEMU [Makefile:66-70], bridging target serial I/O over TCP sockets [.bochsrc.txt:12-12]. Additionally, symbol translation scripts convert flat text label maps into ELF symbol files for GDB integration.

- For build targets and compilation flags, see [Build System](#4.1).
- For emulator setups and GDB configurations, see [Emulator Testing (Bochs/QEMU) and GDB Config](#4.2).
- For symbol table generation, see [Symbol Files and symbolify.py](#4.3).

---

## 4.1 Build System

The build system is managed via the top-level `Makefile` [Makefile:1-79]. It compiles the host C source files (`gdb.c`, `main.c`, `net.c`, `util.c`) into the `bridge` executable [Makefile:26,58-59] and invokes `nasm` to build flat binary ROMs and binaries from assembly sources like `dbg.asm` and `boot.asm` [Makefile:52-53]. Conditional compilation flags such as `VERBOSE` [Makefile:31-33] and `UART_POLLING` [Makefile:36-41] configure logging verbosity and serial communication modes across both host and target components. 

The build flow combines the primary bootloader and the debugging stub into a single floppy image `bootable.img` [Makefile:62-63], and provides convenient developer targets for launching emulators (`bochs`, `qemu`) [Makefile:66-70] alongside clean-up routines [Makefile:73-76].

```mermaid
graph TD
    M["Makefile"] -->|CC CFLAGS| B["bridge"]
    M -->|nasm -fbin| D["dbg.bin"]
    M -->|nasm -fbin| BT["boot.bin"]
    BT -->|cat| IMG["bootable.img"]
    D -->|cat| IMG
    IMG -->|bochs target| BO["bochs"]
    IMG -->|qemu target| QM["qemu-system-i386"]
```
*Sources: [Makefile:1-79]*

For details, see [Build System](#4.1).

---

## 4.2 Emulator Testing (Bochs/QEMU) and GDB Config

To test BREAD without dedicated legacy hardware, the project uses emulators configured to emulate x86 real-mode environments with serial port redirection. Bochs is configured via `.bochsrc.txt` [.bochsrc.txt:1-13], mapping `com1` to a socket client listening on `localhost:2345` [.bochsrc.txt:12-12]. Similarly, the `qemu` make target launches `qemu-system-i386` using `bootable.img` as a floppy disk image while exposing a TCP serial interface and a GDB stub port [Makefile:68-70]. Host-side debugging sessions attach directly to these exposed ports using GDB configuration scripts and XML register descriptions.

```mermaid
graph TD
    IMG["bootable.img"] -->|"-fda bootable.img"| Q["qemu-system-i386"]
    IMG -->|"-q -f .bochsrc.txt"| B["bochs"]
    B -->|"com1 socket-client localhost:2345"| BR["bridge"]
    Q -->|"-serial tcp:127.0.0.1:2345"| BR
    BR -->|"-gdb tcp::5678"| G["gdb"]
```
*Sources: [Makefile:68-70], [.bochsrc.txt:1-13]*

For details, see [Emulator Testing (Bochs/QEMU) and GDB Config](#4.2).

---

## 4.3 Symbol Files and symbolify.py

Real-mode x86 assembly lacks native ELF section headers or symbol tables when compiled as flat binaries (`.bin`). To enable symbolic debugging inside GDB, BREAD includes auxiliary tooling like `symbolify.py`. This script converts text-based address-and-label mapping files (such as `symbols/ami_ipm41d3.txt`) into minimal ELF symbol files. These generated symbols can then be loaded by GDB via the `add-symbol-file` command, mapping raw memory addresses back to meaningful routine and variable names during target execution.

```mermaid
graph TD
    TXT["symbols/ami_ipm41d3.txt"] -->|symbolify.py| ELF["Minimal ELF Symbol File"]
    ELF -->|add-symbol-file| GDB["gdb"]
    BR["bridge"] -->|RSP Translate| GDB
```
*Sources: [symbols/ami_ipm41d3.txt]*

For details, see [Symbol Files and symbolify.py](#4.3).

---

