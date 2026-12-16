<!-- source: DeepWiki mcp.deepwiki.com · repo Theldus/bread · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dbg.asm](dbg.asm)
- [gdb.c](gdb.c)

</details>



BREAD (BIOS Reverse Engineering & Advanced Debugger) is an injectable real-mode x86 debugger paired with a Linux GDB bridge [README.md:4, README.md:21]. It enables live debugging of legacy BIOS, bootloaders, and real-mode DOS applications on bare-metal hardware via a serial cable [README.md:4, README.md:9]. 

Sources: `README.md:1-10`, `gdb.c:37-43`

---

## Architecture and Component Overview

The BREAD architecture is partitioned into two primary components: a target-side bare-metal debugging stub written in 16-bit real-mode assembly (`dbg.asm`), and a host-side bridge program written in C running on Linux (`gdb.c`, `net.c`, `main.c`) [README.md:20-25]. The host bridge translates standard GDB Remote Serial Protocol (RSP) packets received over TCP into a compact binary protocol transmitted over a serial link [README.md:25].

### System Architecture and Code Entity Mapping

```mermaid
graph TD
    UserGDB["GDB Client"] -->|TCP RSP| NetLayer["Network & Socket Layer (net.c)"]
    NetLayer --> BridgeCore["GDB Protocol Translation (gdb.c)"]
    BridgeCore -->|Compact Serial Protocol| SerialPort["Host Serial Interface (net.c)"]
    SerialPort -->|COM1 Serial Cable| TargetUART["Target UART Handler (dbg.asm:handler_int4_com1)"]
    TargetUART --> TargetStub["Real-Mode Stub (dbg.asm:_start)"]
    TargetStub --> InterruptHandlers["IDT Handlers (dbg.asm:handler_int1)"]
```
*Sources: `README.md:20-34`, `gdb.c:40-62`, `dbg.asm:23-96`*

Sources: `README.md:20-34`, `gdb.c:40-62`, `dbg.asm:23-96`

---

## Core Capabilities and GDB Integration

BREAD implements a GDB stub subset that exposes standard debugging features to the user, including memory inspection, register reads and writes, single-stepping, execution continuation, and hardware breakpoints or watchpoints [README.md:36-44, gdb.c:50-60]. Because raw binaries lack symbol information, BREAD provides auxiliary tooling like `symbolify.py` to inject text-based symbol tables into minimal ELF files for GDB symbol resolution [README.md:60-63].

### Debugger Event Loop and Code Mapping

```mermaid
graph TD
    GDBCommand["GDB Packet Request"] --> ParsePacket["gdb.c:packet_parse"]
    ParsePacket --> TranslateCmd["gdb.c:send_gdb_cmd"]
    TranslateCmd --> SerialSend["net.c:send_all"]
    SerialSend --> ComHandler["dbg.asm:handler_int4_com1"]
    ComHandler --> StateMachine["dbg.asm:read_uart"]
    StateMachine --> Int1Handler["dbg.asm:handler_int1"]
    Int1Handler --> StopMsg["gdb.c:send_gdb_halt_reason"]
```
*Sources: `gdb.c:183-242`, `dbg.asm:196-292`, `net.c:1-50`*

Sources: `README.md:36-63`, `gdb.c:183-242`, `dbg.asm:196-292`

---

## Child Pages Reference

For detailed instructions and lower-level specifications, consult the following child pages:

* **[Getting Started and Usage](#1.1)** — Covers building the binaries via the Makefile, launching the bridge CLI, connecting GDB, and configuring polling versus interrupt modes [README.md:111-113, dbg.asm:88].
* **[Deployment Targets (BIOS, DOS, VMs)](#1.2)** — Covers injecting `dbg.asm` into AMI BIOS ROMs or DOS `.COM` executables, managing `ORG` and `CHANGE_HERE` offsets, performing warm reboots, and handling architectural limitations [dbg.asm:24, README.md:100-110].

Sources: `README.md:100-113`, `dbg.asm:23-25`

---

