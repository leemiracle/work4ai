<!-- source: DeepWiki mcp.deepwiki.com · repo expend20/x64dbg_ext · page 2 Plugin Core · fetched 2026-11-16 -->

# Plugin Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.rs](src/common.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page provides a high-level overview of the `x64dbg_ext` plugin lifecycle, shared infrastructure, FFI integration, and utility systems. The plugin acts as a native dynamic library (`ext.dp64`) loaded by x64dbg, bridging core debugger events into Rust data structures and custom HTML output tabs.

For deeper technical implementations, refer to the child pages:
- Plugin Lifecycle and Command Registration: See [#2.1]()
- x64dbg SDK FFI Wrapper: See [#2.2]()
- Common Utilities and Logging: See [#2.3]()
- Color and HTML Output Rendering: See [#2.4]()

---

## 2.1 Plugin Lifecycle and Command Registration

The plugin core exports standard C-compatible entry points required by the x64dbg plugin architecture [src/lib.rs:20-52](). During initialization (`pluginit`), the plugin sets up metadata, configures SDK version requirements, and initializes global state and color themes [src/lib.rs:21-31](). 

During setup (`plugsetup`), user commands such as `telescope` (aliased to `tele`), `unicorn` (`uni`), and `context` (`ctx`) are registered with the debugger instance using `_plugin_registercommand` [src/lib.rs:34-45](). Additionally, step callbacks (`CBTYPE_CB_STEPPED`) are hooked to automatically trigger register and stack context updates upon single-stepping [src/lib.rs:47-56]().

### Title: Plugin Lifecycle Flow
```mermaid
graph TD
    A[PluginLoad] --> B[pluginit]
    B -->|Configure SDK & Init Colors| C[plugsetup]
    C -->|Register Commands tele/uni/ctx| D[CommandExecution]
    C -->|Register CBTYPE_CB_STEPPED| E[cb_stepped]
    E -->|Invoke print_context| F[OutputHtmlLog]
    G[Unload] --> H[plugstop]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/lib.rs:20-142]()*

For detailed information on plugin exports, `PLUGIN_HANDLE` management, and callback handling, see [Plugin Lifecycle and Command Registration](#2.1).

---

## 2.2 x64dbg SDK FFI Wrapper

Interfacing with the underlying x64dbg debugger requires raw Foreign Function Interface (FFI) bindings generated via `x64dbg_sdk_sys` [src/common.rs:10](). To maintain memory safety and clean idioms throughout the codebase, safe Rust abstractions wrap raw SDK functions such as `DbgEval`, `DbgMemRead`, `DbgGetRegDumpEx`, and setting lookups.

These wrappers isolate unsafe pointer arithmetic and raw C string conversions, exposing clean Rust primitives, tuples, and structs to the telescope, emulation, and UI rendering layers.

### Title: FFI Wrapper Integration Architecture
```mermaid
graph TD
    subcode[Rust Ext Code] --> uw[unsafe_wrapper.rs]
    uw --> sys[x64dbg_sdk_sys Bindgen]
    sys --> dbg[x64dbg Core SDK APIs]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/common.rs:1-15](), [src/lib.rs:12-15]()*

For detailed descriptions of safe wrappers over evaluation, memory reading, register dumps, and logging exports, see [x64dbg SDK FFI Wrapper](#2.2).

---

## 2.3 Common Utilities and Logging

Shared infrastructure includes logging macros (`logprintln!`, `logprint!`, `lograw!`, and `dbs!`) that route formatted output directly to x64dbg's HTML log window [src/common.rs:16-42](). 

Helper routines parse hexadecimal inputs or evaluate dynamic expressions via `from_hex_or_eval` [src/common.rs:50-64](). Context printing utilities (`print_regs`, `print_stack`, `print_emu`, and `print_context`) aggregate register states, emulated blocks, and stack dereferences into a cohesive debugging view [src/common.rs:71-139](), while `get_label` resolves symbol information relative to a given address [src/common.rs:141-154]().

### Title: Utility and Logging Subsystems
```mermaid
graph TD
    sub[common.rs Utilities] --> mac[logprintln / lograw macros]
    sub --> hex[from_hex_or_eval]
    sub --> ctx[print_context]
    ctx --> pr[print_regs]
    ctx --> ps[print_stack]
    ctx --> pe[print_emu]
    sub --> lbl[get_label]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/common.rs:16-154]()*

For complete details on macro definitions, string helpers, and formatting utilities, see [Common Utilities and Logging](#2.3).

---

## 2.4 Color and HTML Output Rendering

The plugin leverages custom color settings retrieved from x64dbg's configuration interface (`CustomColorN`) to style its HTML log output [src/colors.rs](). Global color tables (`COLORS_CUSTOM`, `COLORS_COMMENT`) manage theme consistency.

The HTML anchor helper function `a()` formats text tags embedded with `x64dbg://` custom protocol links, enabling interactive navigation directly inside the debugger's log view.

### Title: Color and HTML Rendering Pipeline
```mermaid
graph TD
    cfg[x64dbg CustomColorN Settings] --> init[colors::init_colors]
    init --> globals[COLORS_CUSTOM / COLORS_COMMENT]
    globals --> helper[colors::a HTML Anchor Helper]
    helper --> output[x64dbg HTML Log Window]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/colors.rs](), [src/common.rs:96-101]*

For information on custom color mapping and HTML anchor generation, see [Color and HTML Output Rendering](#2.4).

---

