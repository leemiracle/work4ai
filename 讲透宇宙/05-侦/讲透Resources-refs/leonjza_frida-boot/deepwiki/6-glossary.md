<!-- source: DeepWiki mcp.deepwiki.com · repo leonjza/frida-boot · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [course/0-getting-started/starting.md](course/0-getting-started/starting.md)
- [course/1-chapter-1/ld_preload.md](course/1-chapter-1/ld_preload.md)
- [course/2-chapter-2/frida.md](course/2-chapter-2/frida.md)
- [course/2-chapter-2/javascript.md](course/2-chapter-2/javascript.md)
- [course/_media/binja-1.png](course/_media/binja-1.png)
- [course/_media/binja-2.jpg](course/_media/binja-2.jpg)
- [course/_media/binja-3.png](course/_media/binja-3.png)
- [course/_media/edit-frida-index.png](course/_media/edit-frida-index.png)
- [course/_media/frida-arch.excalidraw](course/_media/frida-arch.excalidraw)
- [course/_media/frida-arch.png](course/_media/frida-arch.png)
- [course/_media/frida-jmp-patch.excalidraw](course/_media/frida-jmp-patch.excalidraw)
- [images/frida-boot-web.png](images/frida-boot-web.png)
- [slides/frida-boot 👢.pdf](slides/frida-boot 👢.pdf)
- [software/Makefile](software/Makefile)
- [software/crypt.c](software/crypt.c)
- [software/embedded-agent.js](software/embedded-agent.js)
- [software/frida-gadget.config.1](software/frida-gadget.config.1)
- [software/frida-gadget.config.2](software/frida-gadget.config.2)

</details>



The purpose of this page is to provide a comprehensive technical reference for the jargon, tools, APIs, compiler hardening flags, and binary instrumentation concepts used throughout the `frida-boot` workshop. Each entry includes definitions, behavioral descriptions, and specific code or configuration pointers within the repository.

---

## 1. Core Frida Ecosystem

### Frida
Frida is a dynamic instrumentation toolkit created by Ole André V. Ravnås. It injects a native core (`frida-core`) along with a JavaScript engine into target processes, allowing developers and security researchers to inspect, intercept, modify, and script application behavior at runtime without recompilation.
- **Sources:** [README.md:10-10](), [course/2-chapter-2/frida.md:17-20]()

### frida-server
`frida-server` is a native daemon that runs with administrative privileges on target operating systems (such as Linux or Android) to facilitate process enumeration, injection, and inter-process communication over a local socket or TCP port (typically listening on `27042`).

### frida-gadget
`frida-gadget` is a shared library (`libfrida-gadget.so`) designed to be embedded into target binaries when direct process injection via `frida-server` is not possible or desired (e.g., non-rooted or sandboxed environments). It reads configuration files like `frida-gadget.config.1` or `frida-gadget.config.2` to determine whether to spawn a listening server or execute an embedded JavaScript agent automatically [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6]().
- **Sources:** [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6]()

### frida-tools
A collection of command-line utilities built on top of the Python Frida bindings. It includes core utilities such as `frida` (the interactive REPL), `frida-ps`, `frida-trace`, and `frida-discover`.
- **Sources:** [course/2-chapter-2/frida.md:39-40]()

### Gum
Gum is Frida's core cross-platform instrumentation library written in C. It provides low-level code manipulation primitives such as instruction rewriting, memory scanning, symbol resolution, and function hooking (interceptors) across diverse architectures (x86, x86_64, ARM, AArch64).
- **Sources:** [course/2-chapter-2/frida.md:37-37]()

```mermaid
graph TD
    sub5["User Code Space"]
    sub5 -->|Python Scripts| A[frida-tools / Python Bindings]
    A -->|DBus Channel| B[frida-server / frida-core]
    B -->|Injected / Embedded| C[Target Process]
    C --> D[Gum Engine]
    D --> E[JavaScript Runtime: V8 / Duktape]
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```
*Figure 1: Frida Natural Language to Code Entity mapping showing control flow from Python scripts through `frida-core` to the `Gum` engine inside the target process.*

Sources: [course/2-chapter-2/frida.md:29-40]()

---

## 2. JavaScript Instrumentation API & Runtime

### Interceptor
Frida's core API for function hooking and interception. `Interceptor.attach(target, callbacks)` takes a native pointer (resolved via `Module.findExportByName` or `DebugSymbol`) and hook callbacks (`onEnter` and `onLeave`) to inspect or mutate arguments and return values. Under the hood, Gum patches the function prologue with a trampoline jump.

### onEnter / onLeave
Callback hooks defined within an `Interceptor.attach` call. `onEnter(args)` receives an array of `NativePointer` objects representing function arguments which can be read (`args[0].readUtf8String()`) or written (`args[0].writeUtf8String(...)`). `onLeave(retval)` receives a `NativePointer` wrapper representing the return value, which can be replaced using `retval.replace(ptr(1))`.

### NativePointer
A JavaScript wrapper representing an absolute memory address inside the target process. Provides arithmetic operations and memory access methods such as `.readInt()`, `.writeUtf8String()`, and `.toInt32()`.

### NativeFunction
A constructor used to wrap a raw native code address into a callable JavaScript function, specifying its return type and argument types. For example, `new NativeFunction(ptr, "int", ["pointer"])` wraps a native routine like `test_pin` allowing direct invocation from JavaScript [software/embedded-agent.js:2-2]().
- **Sources:** [software/embedded-agent.js:1-2]()

### DebugSymbol
A utility module used to resolve symbols from debugging information or export tables without manually calculating module offsets. Functions like `DebugSymbol.getFunctionByName("test_pin")` return a `NativePointer` to the symbol entry [software/embedded-agent.js:1-1]().
- **Sources:** [software/embedded-agent.js:1-1]()

### rpc.exports
An object exposed by a Frida script agent that registers exported asynchronous functions callable from the host-side Python harness via `script.exports.<method_name>()`. This enables bidirectional communication and remote procedure calls between the instrumentation script and the automation host.

### send / recv
Built-in communication primitives for passing JSON-serializable messages between the injected JavaScript agent and the host Python script. `send(data)` pushes a message to the host, while `recv(callback)` handles incoming messages asynchronously.

### V8 / Duktape
The two JavaScript execution engines supported by Frida. V8 is a high-performance engine supporting modern ECMAScript (ES6+) standards, whereas Duktape is an ultra-compact embeddable engine designed for memory-constrained environments lacking ES6 support.
- **Sources:** [course/2-chapter-2/javascript.md:1-3]()

```mermaid
graph TD
    sub6["API Invocation Space"]
    sub6 --> A[DebugSymbol.getFunctionByName]
    sub6 --> B[NativeFunction]
    sub6 --> C[Interceptor.attach]
    A -->|Returns NativePointer| B
    B -->|Calls Native Routine| D[test_pin routine]
    C -->|Registers Hooks| E[onEnter / onLeave callbacks]
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```
*Figure 2: API Component mapping illustrating how `DebugSymbol`, `NativeFunction`, and `Interceptor` interact with target binary code.*

Sources: [software/embedded-agent.js:1-7](), [course/1-chapter-1/ld_preload.md:127-145]()

---

## 3. Binary Instrumentation & Linux Linker Fundamentals

### LD_PRELOAD
A dynamic linker environment variable on Linux that forces the loading of specified shared libraries (`.so`) before any other libraries (including `libc.so`) are loaded, enabling function redirection and symbol overriding.
- **Sources:** [course/1-chapter-1/ld_preload.md:3-12]()

### dlsym / RTLD_NEXT
`dlsym` is a dynamic linking function used to obtain the runtime memory address of a symbol given a shared object handle. Passing `RTLD_NEXT` instructs the dynamic linker to search for the next occurrence of a symbol in the subsequent shared libraries, enabling hooked functions in `LD_PRELOAD` libraries to call through to original implementations.
- **Sources:** [course/1-chapter-1/ld_preload.md:135-146]()

### PLT / GOT
Procedure Linkage Table (PLT) and Global Offset Table (GOT). The data structures utilized by ELF binaries to implement lazy dynamic linking. External function calls initially jump to a PLT stub which consults the GOT to resolve the target function's absolute address upon first invocation.

### ASLR
Address Space Layout Randomization. A security mitigation that randomly arranges the address space positions of key data areas (such as the base of the executable, stack, heap, and shared libraries) in process memory to thwart exploitation and static offset assumptions.

### PIE / RELRO / Stack Canary
Compiler hardening flags configured in targets like `secure` in [software/Makefile:10-12]():
- **PIE (Position Independent Executable):** Compiles executables as position-independent shared objects to ensure full ASLR compatibility.
- **RELRO (Relocation Read-Only):** Marks the Global Offset Table as read-only after relocation resolution to prevent GOT-overwrite attacks.
- **Stack Canary:** Places a known random value ("canary") on the stack before the return address, checking for corruption (buffer overflows) prior to function return.
- **Sources:** [software/Makefile:10-12]()

### SYS_PTRACE
A Linux kernel capability (`--cap-add SYS_PTRACE`) required by debugging and instrumentation tools like GDB and Frida to attach to running processes via the `ptrace()` system call.
- **Sources:** [course/0-getting-started/starting.md:6-12]()

---

## 4. Workshop Binaries & Tooling

### pew
The primary sample C application (`pew.c`) used in Chapter 1 and Chapter 2. It executes an infinite loop calling `sleep()` and `rand_range()`, serving as the foundational target for `LD_PRELOAD` detours and Frida REPL session attachments.
- **Sources:** [course/1-chapter-1/ld_preload.md:37-48]()

### crypt / test_pin
A security-themed challenge binary (`crypt.c`) featuring a numeric PIN validation function (`test_pin`) that compares input against an XOR-derived constant (`1111 ^ 2355`). Used for demonstrating brute-force attacks and automated patch injection via Frida and `embedded-agent.js`.
- **Sources:** [software/crypt.c:1-32](), [software/embedded-agent.js:1-13]()

### GEF
GDB Enhanced Features (`GEF`). An advanced debugging framework built on top of GDB that provides improved register displays, memory inspection, and exploit development primitives inside the container environment.

### docsify
A lightweight JavaScript documentation site generator used to render the offline workshop content served on port `9999` within the container.
- **Sources:** [README.md:27-27](), [course/0-getting-started/starting.md:14-14]()

### patchelf
A utility used to modify existing ELF executables and shared libraries—specifically altering dynamic linker paths (`--set-interpreter`) and rpaths (`--set-rpath`) to embed shared objects like `libfrida-gadget.so`.

---

Sources: [README.md:1-41](), [course/0-getting-started/starting.md:1-29](), [course/1-chapter-1/ld_preload.md:1-146](), [course/2-chapter-2/frida.md:1-132](), [course/2-chapter-2/javascript.md:1-35](), [software/Makefile:1-23](), [software/crypt.c:1-32](), [software/embedded-agent.js:1-13](), [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6]()