<!-- source: DeepWiki mcp.deepwiki.com · repo expend20/x64dbg_ext · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/common.rs](src/common.rs)
- [src/common/unsafe_wrapper.rs](src/common/unsafe_wrapper.rs)
- [src/telescope.rs](src/telescope.rs)
- [src/unicorn.rs](src/unicorn.rs)

</details>



## Purpose and Scope

This page provides exact technical definitions, architectural meanings, and code pointers for key terms, macros, data structures, and configuration variables used throughout the `x64dbg_ext` codebase. It serves as a centralized reference for developers navigating the plugin's FFI boundary, memory analysis engines, and debugging macros.

---

## Core Architectural and Build Terms

### `ext.dp64`
The distribution filename extension expected by x64dbg for 64-bit plugins. In this repository, the built library `x64dbg_ext.dll` is copied or symlinked as `ext.dp64` into the x64dbg `plugins` directory [README.md:10]().

### `PluginDevHelper`
An external developer utility suite (`PluginDevServer.exe`, `PluginDevBuildTool.exe`) created by the x64dbg ecosystem to support hot-reloading plugins during development without restarting the debugger [README.md:37-46]().

### `bindgen`
A Rust tool used during the build phase to generate foreign function interface (FFI) bindings automatically from C/C++ header files, wrapping the x64dbg SDK into the `x64dbg_sdk_sys` dependency [README.md:28]().

### `LIBCLANG_PATH`
A mandatory environment variable pointing to the LLVM/Clang binary directory (`C:\Program Files\LLVM\bin`), required by `bindgen` to parse C headers during compilation [README.md:28-31]().

```mermaid
graph TD
    A["UserEnvironment:LIBCLANG_PATH"] --> B["BuildTool:bindgen"]
    B --> C["RustCrate:x64dbg_sdk_sys"]
    C --> D["PluginBinary:ext.dp64"]
```
Sources: [README.md:10-31]()

---

## x64dbg SDK Types and FFI Concepts

### `duint`
A type alias imported from `x64dbg_sdk_sys` representing a pointer-sized unsigned integer (64-bit `u64` on x64 platforms), used across SDK function signatures for memory addresses and offsets [src/common/unsafe_wrapper.rs:7]().

### `REGDUMP`
An FFI struct representing the complete CPU register context and flags captured from the debugger via `DbgGetRegDumpEx` [src/common/unsafe_wrapper.rs:11,136-150]().

### `SEGMENTREG_SEG_DEFAULT`
An SDK segment register enum value utilized when querying symbol labels or evaluating addresses at default segment offsets [src/common.rs:14](), [src/common/unsafe_wrapper.rs:80]().

### `CustomColorN`
User-defined color settings retrieved via `BridgeSettingGet` from x64dbg's configuration store to render syntax highlighting and comment colors in HTML log outputs [src/common/unsafe_wrapper.rs:29-45]().

```mermaid
graph TD
    A["FFIType:duint"] --> B["MemoryAddress:usize"]
    C["FFIStruct:REGDUMP"] --> D["Function:src/common/unsafe_wrapper.rs::dbg_get_regs"]
    E["EnumVal:SEGMENTREG_SEG_DEFAULT"] --> F["Function:src/common/unsafe_wrapper.rs::dbg_get_label_at"]
```
Sources: [src/common.rs:14](), [src/common/unsafe_wrapper.rs:7-80]()

---

## Macros and Utility Functions

### `dbs!`
A helper macro that appends a null terminator (`\0`) to a string literal at compile time and casts it to a raw C-style string pointer (`*const c_char`) [src/common.rs:38-42]().

### `lograw!`
A logging macro that wraps `_plugin_lograw_html` to write unformatted or HTML-styled strings directly into the x64dbg log tab without adding automatic newlines [src/common.rs:31-35]().

### `brdg_setting_get`
A wrapper function around x64dbg's `BridgeSettingGet` that queries configuration values from specific sections and setting names [src/common/unsafe_wrapper.rs:29-45]().

```mermaid
graph TD
    A["Macro:dbs!"] --> B["RawPointer:*const_c_char"]
    C["Macro:lograw!"] --> D["Function:src/common/unsafe_wrapper.rs::plg_lograw_html"]
    E["Function:src/common/unsafe_wrapper.rs::brdg_setting_get"] --> F["SDKFunction:BridgeSettingGet"]
```
Sources: [src/common.rs:31-42](), [src/common/unsafe_wrapper.rs:29-45]()

---

## Analysis and Emulation Engines

### `telescope`
A recursive memory dereferencing mechanism that inspects pointer chains, identifies modules, section names (.text), labels, and ASCII/Unicode strings [README.md:3](), [src/telescope.rs:1-118]().

### `MEM_UNMAPPED hook`
A Unicorn engine memory hook (`ucc::HookType::MEM_UNMAPPED`) that intercepts unmapped memory access attempts during emulation, allowing the engine to dynamically pull memory pages from the live debugger session [src/unicorn.rs:149-153]().

### `unicorn`
An emulation subsystem utilizing `unicorn_engine` to trace instructions and propagate register values, serving as an alternative to linear disassembly views [README.md:4](), [src/unicorn.rs:140-153]().

```mermaid
graph TD
    A["Feature:telescope"] --> B["Function:src/telescope.rs::telescope_line"]
    C["Feature:UnicornEmulation"] --> D["Hook:src/unicorn.rs::MEM_UNMAPPED"]
    D --> E["SDKFunction:src/common/unsafe_wrapper.rs::DbgMemRead"]
```
Sources: [README.md:3-4](), [src/telescope.rs:1-118](), [src/unicorn.rs:140-153]()