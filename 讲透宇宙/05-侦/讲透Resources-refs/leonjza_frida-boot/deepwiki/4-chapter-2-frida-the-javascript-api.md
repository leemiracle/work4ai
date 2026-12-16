<!-- source: DeepWiki mcp.deepwiki.com · repo leonjza/frida-boot · page 4 Chapter 2 — Frida & the JavaScript API · fetched 2026-11-16 -->

# Chapter 2 — Frida & the JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/0-getting-started/starting.md](course/0-getting-started/starting.md)
- [course/2-chapter-2/frida.md](course/2-chapter-2/frida.md)
- [course/2-chapter-2/javascript.md](course/2-chapter-2/javascript.md)
- [course/_media/edit-frida-index.png](course/_media/edit-frida-index.png)
- [course/_media/frida-arch.excalidraw](course/_media/frida-arch.excalidraw)
- [course/_media/frida-arch.png](course/_media/frida-arch.png)
- [course/_media/frida-jmp-patch.excalidraw](course/_media/frida-jmp-patch.excalidraw)

</details>



## Purpose and Scope

This page serves as the parent overview for Chapter 2, introducing dynamic binary instrumentation using Frida and its in-process JavaScript API. Moving beyond static C-based interposition (`LD_PRELOAD`), Frida injects a fully-featured scripting runtime directly into target processes, enabling rapid interactive prototyping and modification of native execution flow.

For comprehensive technical depth, consult the child pages:
- [Frida Architecture & REPL](#4.1)
- [JavaScript API Primitives](#4.2)
- [Interceptor: Attaching to sleep](#4.3)
- [Arguments, Return Values & Repurposing](#4.4)

---

## 4.1 Frida Architecture & REPL

Frida is structured around a robust C core (`frida-core`) that injects and hosts a JavaScript execution engine (V8 or Duktape) inside target memory spaces [course/2-chapter-2/frida.md:29-34](). Communication between host-side client applications and the target agent occurs via a local DBUS session channel [course/_media/frida-arch.excalidraw:46-66](). Client bindings are available across multiple languages, with Python serving as the primary interface in this workshop [course/2-chapter-2/frida.md:35-36]().

Command-line utilities such as `frida`, `frida-ps`, `frida-trace`, and `frida-discover` provide immediate interactive access [course/2-chapter-2/frida.md:39-40](). Frida supports three operation modes (Injected, Embedded, and Preload) [course/2-chapter-2/frida.md:43-48](), operating via process spawning (`frida ./pew` requiring `%resume`) or runtime attachment (`frida pew`) [course/2-chapter-2/frida.md:72-132]().

Diagram: Frida Core and Injected Agent Architecture
```mermaid
graph TD
    subgraph Host["Host Environment"]
        repl["frida-tools REPL / Python Bindings"]
    end
    subgraph Target["Target Process"]
        core["frida-core"]
        agent["frida-agent session"]
        api["Module.findExportByName"]
    end
    repl -->|"DBUS Session"| core
    core -->|"Injects Engine"| agent
    agent --> api
```
Sources: `course/2-chapter-2/frida.md:29-57`, `course/2-chapter-2/frida.md:74-132`, `course/_media/frida-arch.excalidraw:46-66`

For detailed breakdowns of `frida-core`, language bindings, Gum bridges, spawn vs. attach lifecycles, and session management, see [Frida Architecture & REPL](#4.1).

---

## 4.2 JavaScript API Primitives

Once injected, scripts interact with target binaries using a rich object-oriented JavaScript API [course/2-chapter-2/javascript.md:1-11](). Runtimes vary between Google's V8 (supporting modern ES6 features) and Duktape (lightweight, restricted to older syntax standards) [course/2-chapter-2/javascript.md:1-4](). 

The API exposes upper-case primary modules such as `Process`, `Module`, `Memory`, and `NativeFunction`, alongside global utility functions including `hexdump`, `ptr`, `send`, and `recv` [course/2-chapter-2/javascript.md:10-12](). These primitives allow developers to query process memory layouts, resolve module base addresses, and interact with raw pointers directly from the interactive REPL [course/2-chapter-2/javascript.md:13-35]().

Sources: `course/2-chapter-2/javascript.md:1-35`

For details on runtime engines, memory pointer manipulation, and inter-thread messaging, see [JavaScript API Primitives](#4.2).

---

## 4.3 Interceptor: Attaching to sleep

Function interception in Frida is managed via the `Interceptor` API, which bypasses ASLR by resolving symbol addresses dynamically and patching function prologues with jump instructions [course/_media/frida-jmp-patch.excalidraw:181-200](). 

By defining `onEnter` and `onLeave` callbacks, scripts can inspect or alter execution state synchronously when target functions are called and returned from [course/_media/frida-jmp-patch.excalidraw:114-158](). Under the hood, Frida constructs trampolines to preserve original instruction flow while routing execution through the instrumentation agent.

Diagram: Interceptor Hook and Trampoline Flow
```mermaid
graph TD
    subgraph TargetFunction["sleep@G_LIBC"]
        prologue["Original Function Prologue"]
        patch["jmp to frida-agent stub"]
    end
    subgraph FridaInterceptor["Interceptor.attach"]
        onEnter["onEnter callback"]
        onLeave["onLeave callback"]
    end
    prologue --> patch
    patch --> onEnter
    onEnter --> onLeave
```
Sources: `course/_media/frida-jmp-patch.excalidraw:114-200`

For symbol resolution mechanics, prologue patching verification via GDB, and `Interceptor.attach` examples, see [Interceptor: Attaching to sleep](#4.3).

---

## 4.4 Arguments, Return Values & Repurposing

Frida's JavaScript API provides deep control over function execution contexts. Developers can read, write, or replace function arguments via `args[n]`, inspect CPU registers using `this.context`, allocate memory strings with `Memory.allocUtf8String()`, and modify return values via `retval.replace()` [course/2-chapter-2/frida.md:1-57](). 

Furthermore, functions can be invoked directly from JavaScript using `NativeFunction`, enabling advanced use cases such as fuzzing, programmatic brute-forcing, and binary repurposing.

Sources: `course/2-chapter-2/frida.md:1-57`

For implementation patterns regarding argument modification, context registers, return value overrides, and direct function invocation, see [Arguments, Return Values & Repurposing](#4.4).

---

