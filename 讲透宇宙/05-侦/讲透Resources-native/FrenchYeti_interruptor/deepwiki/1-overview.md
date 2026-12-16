<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)
- [examples/android/simple_strace.ts](examples/android/simple_strace.ts)
- [index.linux.arm64.ts](index.linux.arm64.ts)
- [index.macos.arm64.ts](index.macos.arm64.ts)
- [index.ts](index.ts)
- [package.json](package.json)

</details>



Interruptor is a Frida-based system call and interrupt tracing library designed to produce `strace`-like output alongside `drcov` code coverage. Originally developed as the tracing and hooking subsystem of Dexcalibur [README.md:1-10] [package.json:1-4], it exposes a rich TypeScript API for Frida users to hook, filter, inspect, and modify system call arguments and execution paths across multiple operating systems and CPU architectures [README.md:19-28].

## Core Capabilities and Features

Interruptor provides the following core capabilities out-of-the-box:
- **`strace`-Like Output**: Intercepts architecture-specific system call instructions (such as `SVC`, `HVC`, `SWI`, or `SYSCALL`) and formats arguments using declarative syscall signature tables and kernel constant dictionaries.
- **File Descriptor & Bitmap Resolution**: Automatically translates numeric file descriptors to path names and decodes bitfield arguments into human-readable flags [README.md:21-23].
- **Code Coverage Generation (`drcov`)**: Captures basic block execution via Frida's `Stalker` compile events to produce standard `drcov`-compatible coverage files [README.md:27].
- **Thread Following & Scoping**: Tracks multi-threaded processes (including `pthread_create` hooks) and applies fine-grained module, syscall, and address range exclusion or inclusion policies [README.md:21-26].

Sources: [README.md:1-28](), [package.json:1-32]()

## High-Level Architecture

The Interruptor architecture is organized around entrypoints, factories, agents, and kernel API definitions. Entrypoints [index.ts:1-14] load architecture-specific factories (such as `LinuxArm64InterruptorFactory`), which in turn instantiate agent tracers (`InterruptorAgent`) that configure Frida's `Stalker` engine and intercept system calls.

```mermaid
graph TD
    UserScript["User Script (script.ts)"] --> Entrypoint["Entrypoint (index.ts / index.linux.arm64.ts)"]
    Entrypoint --> Factory["LinuxArm64InterruptorFactory"]
    Factory --> Agent["InterruptorAgent (newAgentTracer)"]
    Agent --> StalkerEngine["Frida Stalker Engine"]
    StalkerEngine --> SyscallTable["Syscall Signatures & Kernel Flags"]
    SyscallTable --> Output["strace / drcov Output"]

    subcode1["UserScript: examples/android/simple_strace.ts"]
    subcode2["Entrypoint: index.ts:10"]
    subcode3["Factory: src/arch/LinuxArm64InterruptorFactory.ts"]
    subcode4["Agent: src/common/InterruptorAgent.ts"]
```
*Figure 1: High-level architectural flow from user entrypoint to tracing output.*

Sources: [README.md:58-78](), [index.ts:1-14](), [index.linux.arm64.ts:1-17]()

## Supported Targets and Entrypoints

Interruptor supports multiple operating systems and architectures through dedicated entrypoint modules and factory classes. Users can import either the universal package entrypoint [index.ts:1-14] or architecture-specific bundles [index.linux.arm64.ts:1-18], [index.macos.arm64.ts:1-18]:

| Target OS / Architecture | Entrypoint File | Factory Class |
|-------------------------|----------------|---------------|
| Linux / Android ARM64   | `index.linux.arm64.ts` [index.linux.arm64.ts:1-17]() | `LinuxArm64InterruptorFactory` [index.linux.arm64.ts:9-9]() |
| Linux / Android AArch32 | `index.linux.aarch32.ts` | `LinuxAarch32InterruptorFactory` |
| Linux x64               | `index.linux.x64.ts` | `LinuxX64InterruptorFactory` |
| macOS ARM64             | `index.macos.arm64.ts` [index.macos.arm64.ts:1-17]() | `MacosArm64InterruptorFactory` [index.macos.arm64.ts:9-9]() |
| macOS x64               | `index.macos.x64.ts` | `MacosX64InterruptorFactory` |

Sources: [index.ts:1-14](), [index.linux.arm64.ts:1-17](), [index.macos.arm64.ts:1-17]()

## Child Pages

Detailed documentation is organized into the following child pages:

- **[Getting Started & Usage](#1.1)** — Installation via npm (`@reversense/interruptor`), entrypoint usage (`index.ts`, `index.linux.*`, `index.macos.*`), writing custom Frida TypeScript scripts, `start()` versus `startOnLoad()`, and reading trace output.
- **[Examples and Codeshare Scripts](#1.2)** — Walkthroughs of `examples/android` and `examples/linux` scripts (including simple `strace`, dynamic `strace`, struct tracing, and coverage agents) alongside prebuilt Codeshare bundles.

Sources: [README.md:31-155](), [package.json:1-20]()

---

