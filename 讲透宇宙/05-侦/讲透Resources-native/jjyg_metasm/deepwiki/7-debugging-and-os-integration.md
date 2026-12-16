<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 7 Debugging and OS Integration · fetched 2026-11-16 -->

# Debugging and OS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/debug.rb](metasm/debug.rb)
- [metasm/gui/debug.rb](metasm/gui/debug.rb)
- [metasm/os/emulator.rb](metasm/os/emulator.rb)
- [metasm/os/linux.rb](metasm/os/linux.rb)
- [metasm/os/main.rb](metasm/os/main.rb)
- [metasm/os/windows.rb](metasm/os/windows.rb)

</details>



## Purpose and Scope

Metasm provides a robust, platform-agnostic debugging framework alongside native OS backends for live process inspection, emulation, and code tracing [metasm/debug.rb:7-8] [metasm/os/main.rb:9-12]. The debugging subsystem abstracts breakpoints, thread states, register manipulation, and memory access behind unified interfaces, allowing tools and graphical user interfaces to interact seamlessly with native Linux processes, Windows applications, or pure-Ruby emulated environments [metasm/debug.rb:8-1491] [metasm/os/emulator.rb:51-228]. 

This page serves as a high-level overview of the debugging and OS integration layer. For detailed discussions on specific backend implementations, virtual memory pagination, and plugins, refer to the child sections linked below.

---

## Architecture Overview

```mermaid
graph TD
    UserSpace["User & GUI Layer"] --> DbgWidget["Metasm::Gui::DbgWidget"]
    DbgWidget --> DebuggerClass["Metasm::Debugger"]
    
    DebuggerClass --> EmuDbg["Metasm::EmuDebugger"]
    DebuggerClass --> LinDbg["LinDebugger (ptrace)"]
    DebuggerClass --> WinDbg["WinDebugger (WinAPI)"]
    
    LinDbg --> PTrace["Metasm::PTrace"]
    WinDbg --> WinAPI["Metasm::WinAPI"]
    
    PTrace --> LinOS["Metasm::LinOS"]
    WinAPI --> WinOS["Metasm::WinOS"]
    
    LinOS --> VirtStr["Metasm::VirtualString"]
    WinOS --> VirtStr
    
    subgraph CodeEntitySpace
        DbgWidget
        EmuDbg
        PTrace
        WinAPI
        VirtStr
    end
```
*Figure 7.1: High-level relationship between UI components, the generic `Metasm::Debugger` class, platform-specific backends (`Metasm::PTrace`, `Metasm::WinAPI`), and virtual memory layers (`Metasm::VirtualString`).*

Sources: [metasm/debug.rb:8-1491] [metasm/os/linux.rb:11-255] [metasm/os/windows.rb:11-158] [metasm/os/main.rb:12-251] [metasm/gui/debug.rb:12-233]

---

## 7.1 Debugger Abstraction and Emulator

The core debugging abstraction is rooted in the `Metasm::Debugger` class [metasm/debug.rb:8], which defines unified methods for process attachment, stepping (`singlestep`, `stepover`), execution control (`continue`), and breakpoint management (`Breakpoint`) [metasm/debug.rb:9-117]. 

Built on top of this abstract model is `Metasm::EmuDebugger`, which executes CPU instructions natively within a virtualized disassembly environment rather than a live OS process [metasm/os/emulator.rb:51-228]. Additional emulation variants like `SymEmuDebugger` support symbolic execution, while remote targets can be inspected via `GdbRemoteDebugger`.

For full technical details, see [Debugger Abstraction and Emulator](#7.1).

Sources: [metasm/debug.rb:8-1491] [metasm/os/emulator.rb:51-228]

---

## 7.2 Linux Backend (`ptrace`)

The Linux OS integration relies heavily on the `Metasm::PTrace` wrapper class [metasm/os/linux.rb:11-255], which encapsulates Linux system calls (`ptrace`) for process creation, attachment, register inspection, and memory read/write primitives. 

Together with `LinOS`, the Linux backend handles process/thread enumeration, memory map parsing through `/proc`, and low-level context management (`PTraceContext`) to drive `LinDebugger`.

For full technical details, see [Linux Backend (ptrace)](#7.2).

Sources: [metasm/os/linux.rb:7-255]

---

## 7.3 Windows Backend (`WinAPI`)

For Windows environments, Metasm utilizes dynamic imports via `Metasm::WinAPI` [metasm/os/windows.rb:11-158] to interface directly with core OS APIs (`kernel32.dll`, `ntdll.dll`). 

The `WinOS` module manages process, module, and heap enumeration, while `WinDebugger` implements the native Windows debugging event loop, handling exception codes, breakpoint insertion, and memory protection manipulation.

For full technical details, see [Windows Backend (WinAPI)](#7.3).

Sources: [metasm/os/windows.rb:6-158]

---

## 7.4 VirtualString and Memory Access

Process memory and file contents are uniformly exposed through `Metasm::VirtualString` [metasm/os/main.rb:71-251] and its subclasses (such as `VirtualMemoryDasm` [metasm/os/emulator.rb:12-48]). 

`VirtualString` acts like a standard Ruby `String` of immutable length but dynamically fetches or caches memory pages on demand through `read_range` and `get_page` methods [metasm/os/main.rb:71-96,213-251]. This allows remote process spaces to be sliced, searched, and modified transparently.

For full technical details, see [VirtualString and Memory Access](#7.4).

Sources: [metasm/os/main.rb:11-251] [metasm/os/emulator.rb:12-48]

---

## 7.5 Debugger Plugins and Samples

Metasm includes a suite of terminal user interfaces (`lindebug`), advanced trace plugins (`dbg-plugins`), and specialized instrumentation scripts (`wintrace`, `r0trace`, `dump_upx`) [metasm/gui/debug.rb:12-233]. 

These tools leverage the debugger widget abstractions (`Metasm::Gui::DbgWidget`) [metasm/gui/debug.rb:12-48] to provide heap scanning, API call hooking, and graph-based memory analysis during live execution.

For full technical details, see [Debugger Plugins and Samples](#7.5).

Sources: [metasm/gui/debug.rb:6-233]

---

