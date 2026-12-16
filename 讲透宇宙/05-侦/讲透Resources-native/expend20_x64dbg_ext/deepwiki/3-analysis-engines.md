<!-- source: DeepWiki mcp.deepwiki.com · repo expend20/x64dbg_ext · page 3 Analysis Engines · fetched 2026-11-16 -->

# Analysis Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/telescope.rs](src/telescope.rs)
- [src/unicorn.rs](src/unicorn.rs)

</details>



The analysis engines module of `x64dbg_ext` provides deep introspection and execution capabilities for the debugger. It bridges raw memory and register states with semantic analysis through two primary engines: **Telescope** (recursive memory dereferencing) and **Unicorn** (CPU emulation), both built on top of a shared x86/x64 instruction decoding layer (`iced-x86`).

For details on individual engines and layers, refer to the child pages:
- [Telescope: Recursive Memory Dereferencing](#3.1)
- [Unicorn Emulation Engine](#3.2)
- [Disassembly Layer (iced-x86)](#3.3)

---

## Architecture Overview

```mermaid
graph TD
    UserCommand["UserCommand"] --> TelescopeEngine["TelescopeEngine [src/telescope.rs]"]
    UserCommand --> UnicornEngine["UnicornEngine [src/unicorn.rs]"]
    TelescopeEngine --> TelescopeFunc["telescope() [src/telescope.rs:108-118]"]
    TelescopeFunc --> TelescopeLine["telescope_line() [src/telescope.rs:9-106]"]
    UnicornEngine --> UnicornFunc["unicorn() [src/unicorn.rs:140-375]"]
    UnicornFunc --> FillRegs["fill_regs() [src/unicorn.rs:107-138]"]
    UnicornFunc --> RegMap["iced_reg_to_unicorn() [src/unicorn.rs:20-105]"]
```
Sources: `[src/telescope.rs:9-118]`, `[src/unicorn.rs:20-374]()`

---

## 3.1 Telescope: Recursive Memory Dereferencing

The Telescope engine resolves pointer chains recursively to give analysts immediate visibility into complex data structures, pointers, modules, and strings. Implemented in `src/telescope.rs`, the core entry point `telescope()` [src/telescope.rs:108-118] iterates over a specified range and calls `telescope_line()` [src/telescope.rs:9-106] to format and traverse pointer targets.

Telescope incorporates automatic stop rules: it halts recursion when encountering null pointers, non-pointer data, resolved strings, or `.text` section instructions.

For full implementation details, see [Telescope: Recursive Memory Dereferencing](#3.1).

Sources: `[src/telescope.rs:9-118]()`

---

## 3.2 Unicorn Emulation Engine

The Unicorn emulation engine provides lightweight sandboxed execution of x86-64 instruction sequences directly from the debugger's current context. Implemented in `src/unicorn.rs`, it initializes an X86-64 Unicorn instance [src/unicorn.rs:140-148], maps missing memory lazily using `MEM_UNMAPPED` hooks that fetch pages from x64dbg memory [src/unicorn.rs:149-157], and seeds CPU registers via `fill_regs()` [src/unicorn.rs:107-138] using `iced_reg_to_unicorn()` [src/unicorn.rs:20-105].

For full implementation details, see [Unicorn Emulation Engine](#3.2).

Sources: `[src/unicorn.rs:20-157]()`

---

## 3.3 Disassembly Layer (iced-x86)

Both the Telescope engine (when identifying `.text` sections) and the Unicorn emulation engine rely on a common instruction decoding and formatting layer built around `iced-x86`. This layer abstracts raw binary streams into structured instruction representations, enabling safe analysis and disassembly trace rendering.

For full implementation details, see [Disassembly Layer (iced-x86)](#3.3).

---

