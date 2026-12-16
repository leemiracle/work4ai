<!-- source: DeepWiki mcp.deepwiki.com · repo leonjza/frida-boot · page 5 Chapter 3 — Tooling, RPC & Operating Modes · fetched 2026-11-16 -->

# Chapter 3 — Tooling, RPC & Operating Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/3-chapter-3/operating-modes.md](course/3-chapter-3/operating-modes.md)
- [course/3-chapter-3/tools.md](course/3-chapter-3/tools.md)

</details>



## 1. Purpose and Scope

This chapter transitions from basic interactive JavaScript snippets and command-line REPL usage to building robust, production-grade instrumentation tooling. While interactive Frida sessions are ideal for discovery and prototyping, real-world reversing and engineering tasks require automation, bidirectional communication channels, typed agent development, and alternative deployment topologies. 

This page serves as a high-level overview of Python-driven hosts, remote procedure calls (RPC), TypeScript integration, CLI utilities, and operating modes such as `frida-server` and `frida-gadget`. For deep technical details, implementations, and comprehensive examples, refer to the child pages linked below.

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51](), `course/3-chapter-3/operating-modes.md:1-153` [course/3-chapter-3/operating-modes.md:1-153]()

---

## 2. Python Tooling & Messaging Channels (#5.1)

Writing standalone automation scripts relies on embedding Frida inside a host language runtime, most commonly Python. Using the `frida` Python module, operators can programmatically attach to running processes or spawn new binaries, inject JavaScript payloads, and establish asynchronous messaging channels via `send()` and `recv()` [course/3-chapter-3/tools.md:18-29]().

For details, see [Python Tooling & Messaging Channels](#5.1).

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51]()

---

## 3. RPC Exports (#5.2)

When Python scripts need to synchronously invoke functions inside the instrumented target process or retrieve computed data, messaging primitives can become cumbersome. Frida simplifies this by enabling Remote Procedure Calls (RPC) through `rpc.exports` defined within the JavaScript agent, which are automatically exposed as callable methods on the Python script side (`script.exports`) [course/3-chapter-3/tools.md:1-51]().

For details, see [RPC Exports](#5.2).

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51]()

---

## 4. TypeScript Agents (#5.3)

As instrumentation scripts grow in complexity, maintaining raw JavaScript strings inside Python files or single-file scripts becomes difficult. Modern Frida tool development incorporates TypeScript alongside bundlers like `frida-agent-example` and `npm`, providing strict typing, autocompletion, and modular project structures [course/3-chapter-3/tools.md:1-51]().

For details, see [TypeScript Agents](#5.3).

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51]()

---

## 5. frida-tools CLI & Gadget Operating Modes (#5.4)

Frida is not limited to local process injection. By deploying `frida-server` on a remote system or container, or embedding `frida-gadget.so` directly into a target binary via `LD_PRELOAD` or binary patching (`patchelf`), operators can instrument applications across diverse environments and architectures [course/3-chapter-3/operating-modes.md:1-153]().

```mermaid
graph TD
    A["frida-server"] -->|Listens on TCP 27042| B["frida-ps -R"]
    C["frida-gadget.so"] -->|LD_PRELOAD or patched| D["Gadget Process"]
    B --> E["frida REPL client"]
    D --> E
```
*Figure 5.1: Operating modes connecting remote servers and gadgets to Frida client tools [course/3-chapter-3/operating-modes.md:7-153]().*

For details, see [frida-tools CLI & Gadget Operating Modes](#5.4).

Sources: `course/3-chapter-3/operating-modes.md:1-153` [course/3-chapter-3/operating-modes.md:1-153]()

---

