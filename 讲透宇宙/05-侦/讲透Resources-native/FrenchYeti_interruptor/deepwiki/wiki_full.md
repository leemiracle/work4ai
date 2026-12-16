# Page: Overview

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

# Page: Getting Started & Usage

# Getting Started & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)
- [examples/android/simple_strace.ts](examples/android/simple_strace.ts)
- [index.linux.aarch32.ts](index.linux.aarch32.ts)
- [index.linux.arm64.ts](index.linux.arm64.ts)
- [index.linux.x64.ts](index.linux.x64.ts)
- [index.macos.x64.ts](index.macos.x64.ts)
- [index.ts](index.ts)
- [src/syscalls/MacosX64Syscall.ts](src/syscalls/MacosX64Syscall.ts)

</details>



This document covers the installation of Interruptor, the role of entrypoint files across supported operating systems and architectures, writing custom Frida tracing scripts, distinguishing between immediate and deferred initialization (`start()` versus `startOnLoad()`), and interpreting generated strace-like output.

---

## 1. Installation & Package Setup

Interruptor is distributed as an npm package via `@reversense/interruptor` [README.md:40-42]. Using the package requires Frida version 16.x or higher, which natively supports running TypeScript scripts directly through the `frida` CLI without requiring an explicit pre-compilation step [README.md:46-46, 85-85].

To initialize a project workspace and install the library:
```bash
mkdir my_workspace && cd my_workspace
npm install @reversense/interruptor
```
[README.md:50-55]

Sources: [README.md:40-56]

---

## 2. Entrypoint Files & Architecture Mapping

Interruptor exposes a modular set of entrypoints tailored to specific operating systems and processor architectures. Depending on whether the package is consumed globally or bundled as a single file, different entrypoints instantiate the corresponding factory class.

| Entrypoint File | Target OS / Architecture | Corresponding Factory Class |
| :--- | :--- | :--- |
| `index.ts` | Universal / Linux ARM64 | `LinuxArm64InterruptorFactory` [index.ts:8-13] |
| `index.linux.arm64.ts` | Linux / ARM64 | `LinuxArm64InterruptorFactory` [index.linux.arm64.ts:9-14] |
| `index.linux.aarch32.ts` | Linux / AArch32 (ARMv7) | `LinuxAarch32InterruptorFactory` [index.linux.aarch32.ts:9-14] |
| `index.linux.x64.ts` | Linux / x86_64 | `LinuxX64InterruptorFactory` [index.linux.x64.ts:9-14] |
| `index.macos.x64.ts` | macOS / x86_64 | `MacosX64InterruptorFactory` [index.macos.x64.ts:9-14] |

### Entrypoint to Factory Mapping
```mermaid
graph TD
    EntryPointUniversal["index.ts"] -->|exports| FactoryLinuxArm64["LinuxArm64InterruptorFactory"]
    EntryPointLinuxArm64["index.linux.arm64.ts"] -->|exports| FactoryLinuxArm64Concrete["LinuxArm64InterruptorFactory"]
    EntryPointLinuxAarch32["index.linux.aarch32.ts"] -->|exports| FactoryLinuxAarch32["LinuxAarch32InterruptorFactory"]
    EntryPointLinuxX64["index.linux.x64.ts"] -->|exports| FactoryLinuxX64["LinuxX64InterruptorFactory"]
    EntryPointMacosX64["index.macos.x64.ts"] -->|exports| FactoryMacosX64["MacosX64InterruptorFactory"]
```
Sources: [index.ts:1-13], [index.linux.arm64.ts:1-17], [index.linux.aarch32.ts:1-15], [index.linux.x64.ts:1-15], [index.macos.x64.ts:1-17]

---

## 3. Writing a Frida Script & Configuring Scopes

To begin tracing system calls, import the target entrypoint, instantiate the factory with configuration options, and invoke `.newAgentTracer()` [README.md:60-64]. Scopes can be defined to include or exclude specific syscall names and backing modules (such as filtering out high-frequency noise like `clock_gettime` or internal linkers) [README.md:67-73].

Options passed to `newAgentTracer` configure thread tracking behavior, event callbacks (`onStart`), and exclusion/inclusion filtering parameters [README.md:64-77].

Sources: [README.md:58-77], [examples/android/simple_strace.ts:1-18]

---

## 4. Execution Lifecycle: `start()` vs `startOnLoad()`

Interruptor supports two distinct activation workflows depending on the target application's loading characteristics:

1. **`start()`**: Activates the underlying Stalker tracing engine immediately upon script injection [README.md:77-77]. This is suitable for binaries where system calls executed during early initialization or constructor phases need to be captured.
2. **`startOnLoad()`**: Defers the activation of the tracer until a specific shared library matching a regular expression pattern is loaded into memory [README.md:115-115, examples/android/simple_strace.ts:18-18]. This avoids tracing noise from early linker routines and ensures better stability when targeting obfuscated or heavily dynamic Android applications.

### Tracing Activation Flow
```mermaid
graph TD
    ScriptInit["FridaScriptInitialization"] -->|invokes| TracerCreator["newAgentTracer"]
    TracerCreator -->|returns| TracerInstance["InterruptorAgentTracer"]
    TracerInstance --> DecisionNode{"Activation Strategy"}
    DecisionNode -->|Immediate Execution| StartCall["start"]
    DecisionNode -->|Deferred Execution| StartOnLoadCall["startOnLoad"]
    StartOnLoadCall -->|listens for| LinkerEvent["ModuleLoadEvent"]
    LinkerEvent -->|matches pattern| ActivateEngine["ActivateStalkerEngine"]
    StartCall --> ActivateEngine
```
Sources: [README.md:64-77, 115-115], [examples/android/simple_strace.ts:5-18]

---

## 5. Reading Trace Output

Interruptor produces human-friendly, `strace`-like output that decodes arguments, file descriptors, and structures [README.md:19-27]. 

An example trace line contains the Thread ID (TID), the calling module and instruction offset, the decoded system call name, its arguments with resolved symbolic values, and the return value [README.md:201-207]:

```text
 [TID=4407] [/system/lib64/libc.so +0x928]   openat (   dfd = AT_FDCWD  ,  filename = /proc/4407/timerslack_ns ,  flags = O_RDONLY | O_WRONLY | O_CLOEXEC ,  mode =   )    > (FD) 0x1f
```
[README.md:202-202]

* **`[TID=4407]`**: Identifies the executing operating system thread [README.md:202-202].
* **`[/system/lib64/libc.so +0x928]`**: The backing shared object module and instruction offset where the syscall invocation originated [README.md:202-202].
* **`openat (...)`**: The decoded system call name accompanied by human-readable parameter parsing (e.g., bitmap flags like `O_RDONLY | O_WRONLY | O_CLOEXEC`) [README.md:23-23, 202-202].
* **`> (FD) 0x1f`**: The return value, including automatic File Descriptor (FD) resolution and path lookup when applicable [README.md:21-21, 202-202].

Sources: [README.md:19-27, 201-207]

---

# Page: Examples and Codeshare Scripts

# Examples and Codeshare Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codeshare/android-arm64-strace.js](codeshare/android-arm64-strace.js)
- [codeshare/android-arm64-strace.min.js](codeshare/android-arm64-strace.min.js)
- [example_trace_AndroidX64.ts](example_trace_AndroidX64.ts)
- [examples/android/coverage_agent.js](examples/android/coverage_agent.js)
- [examples/android/dynamic_strace.js](examples/android/dynamic_strace.js)
- [examples/android/simple_agent.js](examples/android/simple_agent.js)
- [examples/android/struct_trace.js](examples/android/struct_trace.js)
- [examples/linux/coverage_agent.js](examples/linux/coverage_agent.js)
- [examples/linux/dynamic_strace.js](examples/linux/dynamic_strace.js)
- [examples/linux/simple_agent_arm64.js](examples/linux/simple_agent_arm64.js)
- [examples/linux/simple_agent_x64.js](examples/linux/simple_agent_x64.js)
- [examples/linux/simple_strace.js](examples/linux/simple_strace.js)

</details>



## Purpose and Scope
This page provides a technical walkthrough of the example scripts located in `examples/android/` and `examples/linux/`, as well as prebuilt bundles under `codeshare/`. It details how to instantiate platform-specific interruptor factories, configure tracing scopes, attach custom handlers to system calls (such as `read`), utilize deferred loading triggers via `startOnLoad()`, and capture basic block execution for code coverage analysis.

---

## 1. Static and Basic Strace Examples

Basic tracing examples instantiate an interruptor target and immediately initiate global tracing using `.start()` or filter noise by excluding high-frequency system calls like `clock_gettime`.

In `examples/linux/simple_strace.js`, the script loads the prebuilt Linux/Android ARM64 bundle, excludes `clock_gettime`, and starts the tracer globally:

```javascript
var Interruptor = require('./android-arm64-strace.min.js').target.LinuxArm64();

Interruptor.newAgentTracer({
    exclude: {
        syscalls: ["clock_gettime"]
    }
}).start();
```
[examples/linux/simple_strace.js:1-9]()

Similarly, `examples/android/struct_trace.js` demonstrates structure-aware tracing preparation on Android ARM64, where specific syscalls are filtered out prior to execution:

```javascript
var Interruptor = require('./android-arm64-strace.min.js').target.LinuxArm64();

Interruptor.newAgentTracer({
    exclude: {
        syscalls: ["clock_gettime"]
    },
}).start();
```
[examples/android/struct_trace.js:1-10]()

```mermaid
graph TD
    UserScript["examples/linux/simple_strace.js"] -->|requires| Bundle["codeshare/android-arm64-strace.min.js"]
    Bundle -->|invokes| Factory["LinuxArm64Factory"]
    Factory -->|creates| Tracer["AgentTracer"]
    Tracer -->|applies configuration| Filter["ExcludeSyscallsFilter"]
    Filter -->|executes| Start["start()"]

    subcode [Code Entities]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    end
```
*Figure 1.1: Static trace execution flow connecting user script invocation to factory initialization.*

**Sources:**
- `examples/linux/simple_strace.js:1-9`
- `examples/android/struct_trace.js:1-10`

---

## 2. Dynamic Tracing and On-Load Activation

To avoid tracing noisy early-stage linker operations or to target specific application libraries, scripts use `.startOnLoad()` instead of immediate `.start()`.

In `examples/android/dynamic_strace.js`, tracing is deferred until a library matching `/<MY_LIB>/g` is loaded:

```javascript
var Interruptor = require('./android-arm64-strace.min.js').target.LinuxArm64();

Interruptor
    .newAgentTracer({
        exclude: {
            syscalls: ["clock_gettime"]
        }
    })
    .startOnLoad(/<MY_LIB>/g);
```
[examples/android/dynamic_strace.js:1-10]()

More complex initialization is showcased in `example_trace_AndroidX64.ts`, which targets Linux x64 architectures, configures custom hooks in an `onStart` callback (such as attaching to `libc.so`'s `exit`), and applies a threshold filter:

```typescript
import target from './index.linux.x64.js';

const Interruptor = target.LinuxX64({});

let deployed = false;

Interruptor.newAgentTracer({
    followThread: true,
    emulator: false,
    scope: {
        syscalls: {
            exclude:  []
        },
        modules: {
            exclude: []
        }
    },
    onStart: ()=>{
        if(!deployed){
            deployed = true;
            Interceptor.attach(
                Process.findModuleByName('libc.so').getExportByName("exit"),
                {
                    onEnter: function(args){
                        console.warn("[LIBC] exit")
                    }
                }
            );
        }
    }
}).startOnLoad(/\.so$/g, {threshold:1});
```
[example_trace_AndroidX64.ts:3-33]()

```mermaid
graph TD
    TsScript["example_trace_AndroidX64.ts"] -->|imports| Target["index.linux.x64.js"]
    Target -->|instantiates| X64Factory["LinuxX64Factory"]
    X64Factory -->|configures| Tracer["AgentTracer"]
    Tracer -->|registers callback| OnStart["onStart()"]
    OnStart -->|attaches to export| InterceptorAttach["Interceptor.attach()"]
    Tracer -->|monitors loader| StartOnLoad["startOnLoad()"]

    subcode [Code Entities]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    end
```
*Figure 2.1: Dynamic initialization and hook attachment mapping natural script logic to Frida interception.*

**Sources:**
- `examples/android/dynamic_strace.js:1-10`
- `example_trace_AndroidX64.ts:3-33`

---

## 3. Advanced Agent Hooks and Memory Inspection

Interruptor allows modifying system call behavior or inspecting buffers during system call execution. In `examples/android/simple_agent.js` and `examples/linux/simple_agent_x64.js`, an `onLeave` hook inspects the return/buffer arguments of the `read` syscall, scanning for specific byte patterns and modifying memory contents:

```javascript
var Interruptor = require('./android-arm64-strace.min.js').target.LinuxArm64();

Interruptor.newAgentTracer({
    exclude: {
        syscalls: ["clock_gettime"]
    },
    svc: {
         read: {
             onLeave: function(ctx){
                 let res = Memory.scanSync(ctx.x1, ctx.x2.toInt32(), Interruptor.utils().toScanPattern('frida'));
                 if(res.length > 0){
                     res.map( m => m.address.writeByteArray([0x41,0x41,0x41,0x41,0x41]));
                     console.log("remove 'frida' pattern from resulting buffer");
                 }
             }
         }
    }
}).startOnLoad(/<YOUR_LIB>/g);
```
[examples/android/simple_agent.js:1-19]()

**Sources:**
- `examples/android/simple_agent.js:1-19`
- `examples/linux/simple_agent_x64.js:1-19`

---

## 4. Code Coverage Agents

Interruptor supports generating DynamoRIO-compatible coverage files (`drcov`) by leveraging Stalker compile events. 

In `examples/android/coverage_agent.js`, the coverage engine is enabled within the agent configuration, specifying output paths and stopping thresholds based on basic block counts:

```javascript
var Interruptor = require('./android-arm64-strace.min.js').target.LinuxArm64();


Interruptor.newAgentTracer({
    exclude: {
        syscalls: ["clock_gettime"]
    },
    coverage: {
        enabled: true,
        fname: "/data/data/<YOUR_APP>/test.drcov",
        stops: {
            count: 2000 // stop after 2000 basic blocks captured
        }
    }
}).startOnLoad(/<YOUR_LIB>/g);
```
[examples/android/coverage_agent.js:1-16]()

**Sources:**
- `examples/android/coverage_agent.js:1-16`
- `examples/linux/coverage_agent.js:1-16`

---

## 5. Prebuilt Codeshare Bundles

Prebuilt bundles in the `codeshare/` directory package the entire trace engine for immediate injection via the Frida CLI. 

For instance, `codeshare/android-arm64-strace.js` requires the compiled distribution file, sets up thread following, and hooks library loading:

```javascript
var Interruptor = require('../dist/android-arm64-strace.min.js').target.LinuxArm64();

Interruptor.newAgentTracer({
    followThread: true
}).startOnLoad(/\.so/,{
    threshold: 1
});
```
[codeshare/android-arm64-strace.js:1-7]()

**Sources:**
- `codeshare/android-arm64-strace.js:1-7`
- `codeshare/android-arm64-strace.min.js:1-8`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/AbstractInterruptorFactory.ts](src/common/AbstractInterruptorFactory.ts)
- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)
- [src/common/InterruptorException.ts](src/common/InterruptorException.ts)
- [src/common/TypeDef.ts](src/common/TypeDef.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of the `interruptor` core tracing engine architecture. The tracing engine is structured in hierarchical layers: factory classes instantiate tracing agents, agents configure and hook Frida's `Stalker` engine, and declarative syscall tables combined with kernel flags drive argument decoding and formatting. 

For deep technical details, refer to the child pages linked throughout this document.

---

## High-Level Architecture Layering

The interruptor architecture bridges high-level tracing configuration with low-level binary instrumentation using Frida primitives. 

```mermaid
graph TD
    subcode["Code Entity Space"]
        Factory["AbstractInterruptorFactory\nsrc/common/AbstractInterruptorFactory.ts"]
        Agent["InterruptorAgent\nsrc/common/InterruptorAgent.ts"]
        Coverage["CoverageAgent\nsrc/utilities/Coverage.ts"]
        Utils["DebugUtils & Exceptions\nsrc/common/DebugUtils.ts"]
        TypeDef["TypeDef & TypedData\nsrc/common/TypeDef.ts"]
    end

    Factory -->|creates| Agent
    Agent -->|manages| Coverage
    Agent -->|uses| Utils
    Agent -->|uses| TypeDef

    subtext["System Role"]
        FactoryDesc["Architecture Factories"] --> AgentDesc["Tracing Agents & Stalker Hooks"]
        AgentDesc --> FormatDesc["Syscall Tables & Kernel Flags"]
    end

    Sources: [src/common/AbstractInterruptorFactory.ts:1-85](), [src/common/InterruptorAgent.ts:1-285](), [src/common/DebugUtils.ts:1-63]()
```

---

## 2.1. InterruptorAgent Lifecycle

The `InterruptorAgent` class (`[src/common/InterruptorAgent.ts:167-791]()`) manages the core lifecycle of a tracing session. It parses configuration options (`[src/common/InterruptorAgent.ts:275-285]()`), establishes scope filters for modules and syscalls, initializes thread tracking, and coordinates with Frida's `Stalker` engine to intercept execution flows.

Debug utilities in `[src/common/DebugUtils.ts:1-63]()` provide inspection mechanisms for module scopes, syscall policies (`F` enum), and thread backtraces (`[src/common/DebugUtils.ts:54-63]()`).

For detailed configuration parsing, Stalker transformations, thread tracking, and scope filtering policies, see [InterruptorAgent Lifecycle](#2.1).

*Sources: [src/common/InterruptorAgent.ts:1-285](), [src/common/DebugUtils.ts:1-63]()*

---

## 2.2. Factories and Thread Following

Architecture-specific factories inherit from `AbstractInterruptorFactory` (`[src/common/AbstractInterruptorFactory.ts:12-85]()`). They are responsible for instantiating architecture-specific agent tracers (`[src/common/AbstractInterruptorFactory.ts:67-67]()`), defining type structures (`[src/common/AbstractInterruptorFactory.ts:75-84]()`), and assigning distinct terminal colors to threads (`[src/common/AbstractInterruptorFactory.ts:57-65]()`).

For details on configuration cloning, `pthread_create` hooking, agent registries, and multi-thread tracking, see [Factories and Thread Following](#2.2).

*Sources: [src/common/AbstractInterruptorFactory.ts:1-85]()*

---

## 2.3. Type System and Shared Utilities

Data structures and type definitions are shared across agents to decode complex memory layouts and argument types. The type system utilizes `TypeDef` (`[src/common/TypeDef.ts:7-20]`) and `TypedData` to represent structured buffers. Error handling and domain-specific exceptions are centralized in `[src/common/InterruptorException.ts:1-67]()` via `MonitoredError` and `InterruptorGenericException`.

For details on calling conventions, `RichCpuContext`, syscall signatures, and utility helpers, see [Type System and Shared Utilities](#2.3).

*Sources: [src/common/TypeDef.ts:1-20](), [src/common/InterruptorException.ts:1-67]()*

---

## 2.4. Coverage Generation (drcov)

Code coverage is handled via the `CoverageAgent` module (`[src/utilities/Coverage.ts:1-1]`), which integrates directly into `InterruptorAgent`. It captures basic-block execution using Frida Stalker compile events, maps modules, and generates DynamoRIO-compatible `drcov` coverage reports based on configured stop thresholds.

For details on basic-block capture and output formatting, see [Coverage Generation (drcov)](#2.4).

*Sources: [src/common/InterruptorAgent.ts:1-1]()*, `[src/utilities/Coverage.ts]()`

---

## Tracing Execution Flow

```mermaid
graph TD
    UserScript["User Script / Entrypoint\nindex.ts"] -->|calls| Factory["AbstractInterruptorFactory.newAgentTracer\nsrc/common/AbstractInterruptorFactory.ts"]
    Factory -->|instantiates| Agent["InterruptorAgent\nsrc/common/InterruptorAgent.ts"]
    Agent -->|parses options & scope| Scope["Scope Validation\nsrc/common/DebugUtils.ts"]
    Agent -->|hooks Stalker| Stalker["Frida Stalker Engine"]
    Stalker -->|intercepts syscalls| Formatter["Syscall Tables & Kernel APIs"]
    Stalker -->|captures basic blocks| Coverage["CoverageAgent\nsrc/utilities/Coverage.ts"]

    Sources: [src/common/AbstractInterruptorFactory.ts:1-85](), [src/common/InterruptorAgent.ts:1-285](), [src/common/DebugUtils.ts:1-63]()
```

---

# Page: InterruptorAgent Lifecycle

# InterruptorAgent Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)

</details>



The purpose of this page is to describe the core runtime lifecycle managed by `InterruptorAgent` and its associated debugging utilities. `InterruptorAgent` coordinates configuration parsing, execution startup (`start` and `startOnLoad`), Stalker-based tracing hooks, thread tracking, and scope enforcement. 

Sources: `src/common/InterruptorAgent.ts:1-791`, `src/common/DebugUtils.ts:1-64`

---

## 1. Configuration Parsing and Initialization

When an instance of `InterruptorAgent` is instantiated, it processes user-supplied configuration options via `InterruptorAgentConfig` [src/common/InterruptorAgent.ts:147-160]. The constructor initializes internal state, default output formatting options, hooks, and scoping maps [src/common/InterruptorAgent.ts:251-266].

The `parseOptions()` method iterates over configuration keys—such as `types`, `emulator`, `pid`, `scope`, `hook`, and `svc`—assigning them to instance properties [src/common/InterruptorAgent.ts:275-285].

```mermaid
graph TD
    UserConfig["InterruptorAgentConfig"] -->|passed to| AgentCtor["InterruptorAgent.constructor"]
    AgentCtor -->|invokes| ParseOpts["InterruptorAgent.parseOptions"]
    ParseOpts -->|sets| ScopeMap["InterruptorAgent.scope"]
    ParseOpts -->|sets| HookMap["InterruptorAgent.hook"]
    ParseOpts -->|sets| OutputOpts["InterruptorAgent.output"]
```
*Figure 1: Configuration flow mapping user inputs to agent properties.*

Sources: `src/common/InterruptorAgent.ts:147-160`, `src/common/InterruptorAgent.ts:251-285`

---

## 2. Startup Mechanisms: `start` and `startOnLoad`

`InterruptorAgent` supports both immediate execution and deferred initialization when target modules are loaded. 

- **Immediate Start**: Initiates tracing immediately upon agent invocation, triggering `beforeStart` and `afterStart` lifecycle hooks defined in `InterruptorHooks` [src/common/InterruptorAgent.ts:90-93].
- **Deferred Start (`startOnLoad`)**: Uses `StartOnLoadOpts` to monitor module loads via the dynamic linker, executing `onStart` callbacks once specified libraries become available [src/common/InterruptorAgent.ts:102-118, src/common/InterruptorAgent.ts:223-228].

```mermaid
graph TD
    StartCall["InterruptorAgent.start"] --> CheckHooks["InterruptorHooks.beforeStart"]
    CheckHooks --> ActivateTracing["ActivateStalkerAndHooks"]
    ActivateTracing --> PostHooks["InterruptorHooks.afterStart"]
    
    OnLoadCall["InterruptorAgent.startOnLoad"] --> WatchLinker["MonitorLinkerModuleLoads"]
    WatchLinker -->|Match| ExecOnStart["InterruptorAgent.onStart"]
```
*Figure 2: Execution paths for direct startup versus deferred `startOnLoad` initialization.*

Sources: `src/common/InterruptorAgent.ts:90-118`, `src/common/InterruptorAgent.ts:223-228`

---

## 3. Stalker Integration, Thread Tracking, and Scoping

`InterruptorAgent` configures Frida's `Stalker` engine to follow thread execution, handle thread creation events (`followThread`), and track subprocess forks (`followFork`) [src/common/InterruptorAgent.ts:147-160]. Tracked thread identifiers are maintained in the `_tids` array alongside thread-specific output formatting parameters [src/common/InterruptorAgent.ts:170].

Scoping rules control which modules, syscalls, or memory ranges are intercepted [src/common/InterruptorAgent.ts:53-78]. For detailed information on module/syscall/range scopes, include/exclude policies (`F` enum), and exclusion predicates, see [Scope Filtering Policies](#2.1.1).

Sources: `src/common/InterruptorAgent.ts:53-78`, `src/common/InterruptorAgent.ts:147-212`

---

## 4. Debug Utilities (`DebugUtils`)

The `DebugUtils` class provides diagnostic helpers for inspecting agent state at runtime [src/common/DebugUtils.ts:5-64]. It includes functions to translate policy enums via `getPolicyName()` [src/common/DebugUtils.ts:7-21], print active module and syscall scope filters using `printModuleScopes()` and `printSyscallScopes()` [src/common/DebugUtils.ts:22-51], and dump thread states and accurate backtraces via `dumpThreads()` [src/common/DebugUtils.ts:54-63].

Sources: `src/common/DebugUtils.ts:5-64`

---

# Page: Scope Filtering Policies

# Scope Filtering Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)
- [src/common/Types.ts](src/common/Types.ts)

</details>



This section details the scope filtering architecture within `InterruptorAgent`, covering module, syscall, and numeric range scopes, policy enums (`F`), custom exclusion predicates (`isExcluded`), `Stalker` exclusions, and debugging utilities for inspecting scope configurations.

---

## 1. Scope Data Structures and Configuration

`Interruptor` provides a declarative configuration model for filtering which modules, system calls (interrupts), memory ranges, or custom domains are traced or excluded. The primary structures are defined in `src/common/InterruptorAgent.ts` [src/common/InterruptorAgent.ts:16-78]().

### Scope Filter Types (`ScopeFilter`)
A filter can be a primitive numeric value, a string match, a regular expression, a numeric range structure, or a custom boolean predicate function:
```typescript
export type ScopeFilter = number | string | ((...args: any[])=>boolean) | RegExp | NumericRange;
```
*Cited from [src/common/InterruptorAgent.ts:28-28]().*

### Numeric Ranges (`NumericRange`)
Ranges allow filtering by start and stop boundaries with an optional increment step:
```typescript
export interface NumericRange {
    start: number;
    stop: number;
    inc?: number;
}
```
*Cited from [src/common/InterruptorAgent.ts:22-26]().*

### Scope and ScopeMap Interfaces
The `Scope` interface defines inclusion/exclusion lists, an optional policy override (`_policy`), and an `isExcluded` predicate. `ScopeMap` organizes scopes by domain (`modules`, `syscalls`, `ranges`, or custom string keys):
```typescript
export interface Scope {
    _policy?: F;
    exclude?: ScopeFilter[];
    include?: ScopeFilter[];
    isExcluded?: ((num: number) => boolean);
}

export interface ScopeMap {
    modules?: Scope | null;
    syscalls?: Scope | null;
    ranges?: Scope | null;
    [customScope: string]: Scope | null;
}
```
*Cited from [src/common/InterruptorAgent.ts:53-78]().*

### Diagram: Natural Language Space to Code Entity Space (Scope Configuration)
```mermaid
graph TD
  sub5["Natural Language Space"]
  NL1["User Tracing Configuration"] --> NL2["Module / Syscall / Range Filters"]
  
  subgraph CodeEntitySpace ["Code Entity Space"]
    SA["InterruptorAgentConfig"] --> SM["ScopeMap"]
    SM --> SC["Scope"]
    SC --> SF["ScopeFilter"]
    SC --> F_ENUM["F (Policy Enum)"]
    SC --> PRED["isExcluded((num:number)=>boolean)"]
    SF --> NR["NumericRange"]
  end

  NL2 -.-> CodeEntitySpace
```
**Sources:** `src/common/InterruptorAgent.ts:16-78`, `src/common/Types.ts:215-219`

---

## 2. Filtering Policies (`F` Enum)

Policy determination governs how `include` and `exclude` lists are evaluated. The `F` enumeration defines the core policy modes in `src/common/Types.ts` [src/common/Types.ts:215-219]():

```typescript
export enum F {
    EXCLUDE_ANY,
    INCLUDE_ANY,
    FILTER
}
```
*Cited from [src/common/Types.ts:215-219]().*

* **`EXCLUDE_ANY`**: The default behavior when modules or syscalls are placed in an `exclude` list. Any entity is traced *except* those matching the exclude rules (or conversely, matching the `include` exception list depending on implementation context). If modules are put into `exclude`, the default policy traces *any* module except those specified [src/common/InterruptorAgent.ts:34-35]().
* **`INCLUDE_ANY`**: The default behavior when an `include` list is specified. Tracing is restricted, and nothing is traced *except* authorized modules/syscalls matching the inclusion criteria [src/common/InterruptorAgent.ts:35-36]().
* **`FILTER`**: Custom filtering mode where evaluation is delegated to predicates or advanced filtering logic.

---

## 3. Custom Predicates (`isExcluded`) and Stalker Integration

Beyond static string matching or regular expressions, `Scope` configurations support programmatic evaluation via the `isExcluded` callback function:

```typescript
export interface Scope {
    _policy?: F;
    exclude?: ScopeFilter[];
    include?: ScopeFilter[];
    isExcluded?: ((num: number) => boolean);
}
```
*Cited from [src/common/InterruptorAgent.ts:53-70]().*

When processing intercepted execution flows (such as through Frida's `Stalker` instrumentation engine), `InterruptorAgent` evaluates these scope maps to decide whether to record or skip a hook invocation. Modules and memory ranges excluded via scope policies are omitted from Stalker follower instrumentation or transformation passes.

### Diagram: Scope Evaluation and Filtering Flow
```mermaid
graph TD
  Start["Incoming Syscall / Module Event"] --> CheckScope{"Scope Map Defined?"}
  CheckScope -- No --> Trace["Trace Event"]
  CheckScope -- Yes --> CheckPolicy["Evaluate Policy F & ScopeFilter"]
  CheckPolicy --> CheckPred{"isExcluded Defined?"}
  CheckPred -- Yes --> RunPred["Execute isExcluded(num)"]
  RunPred --> PredResult{Returns true?}
  PredResult -- Yes --> Skip["Drop / Skip Event"]
  PredResult -- No --> Trace
  CheckPred -- No --> MatchList{"Matches Exclude/Include List?"}
  MatchList -- Yes --> Skip
  MatchList -- No --> Trace

  style Start fill:none,stroke:#000,stroke-width:1px
  style Trace fill:none,stroke:#000,stroke-width:1px
  style Skip fill:none,stroke:#000,stroke-width:1px
```
**Sources:** `src/common/InterruptorAgent.ts:53-70`, `src/common/Types.ts:215-219`

---

## 4. Debugging Scope Output (`DebugUtils`)

`Interruptor` includes diagnostic utilities in `src/common/DebugUtils.ts` to inspect active scope policies and print registered filters to the console [src/common/DebugUtils.ts:5-51]().

### Key Functions in `DebugUtils`
* `getPolicyName(pPolicy: any): string`: Maps `F` enum values (`EXCLUDE_ANY`, `INCLUDE_ANY`, `FILTER`) to human-readable strings [src/common/DebugUtils.ts:7-21]().
* `printModuleScopes(pAgent: InterruptorAgent): void`: Prints scope configurations specific to `modules` [src/common/DebugUtils.ts:22-24]().
* `printSyscallScopes(pAgent: InterruptorAgent): void`: Prints scope configurations specific to `syscalls` [src/common/DebugUtils.ts:26-28]().
* `printScope(pAgent: InterruptorAgent, pScope: string): void`: Inspects the policy and include/exclude arrays for a given scope name and logs debug output [src/common/DebugUtils.ts:36-51]().

```typescript
export class DebugUtils {
    static getPolicyName(pPolicy: any): string {
        switch (pPolicy) {
            case F.EXCLUDE_ANY: return "EXCLUDE_ANY";
            case F.INCLUDE_ANY: return "INCLUDE_ANY";
            case F.FILTER: return "FILTER";
        }
        return "OTHER";
    }

    static printScope(pAgent: InterruptorAgent, pScope: string): void {
        if (pAgent != null && pAgent.scope != null && pScope != null && pAgent.scope[pScope] != null) {
            const policy = (pAgent.scope[pScope]._policy != null ? pAgent.scope[pScope]._policy : F.INCLUDE_ANY);
            let m: string;
            if (pAgent.scope[pScope] != null && policy !== F.FILTER) {
                m = `[DEBUG][Scope=${pScope}][Policy=${DebugUtils.getPolicyName(policy)}] Scope `;
                if (policy == F.EXCLUDE_ANY) m += "except :" + JSON.stringify(pAgent.scope[pScope].include);
                if (policy == F.INCLUDE_ANY) m += "except :" + JSON.stringify(pAgent.scope[pScope].exclude);
                console.log(m);
            } else {
                console.log(`[DEBUG][Scope=${pScope}][Policy=${DebugUtils.getPolicyName(policy)}] Scoping not supported`);
            }
        }
    }
}
```
*Cited from [src/common/DebugUtils.ts:5-51]().*

Debug options can be enabled via `InterruptorAgentConfig.debug`, activating scope logging (`debug: { scope: true }`) during initialization [src/common/InterruptorAgent.ts:16-20, 147-160, 207-212]().

**Sources:** `src/common/DebugUtils.ts:5-51`, `src/common/InterruptorAgent.ts:16-78`, `src/common/Types.ts:215-219`

---

# Page: Factories and Thread Following

# Factories and Thread Following

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/LinuxAarch32InterruptorFactory.ts](src/arch/LinuxAarch32InterruptorFactory.ts)
- [src/arch/LinuxArm64InterruptorFactory.ts](src/arch/LinuxArm64InterruptorFactory.ts)
- [src/arch/LinuxX64InterruptorFactory.ts](src/arch/LinuxX64InterruptorFactory.ts)
- [src/common/AbstractInterruptorFactory.ts](src/common/AbstractInterruptorFactory.ts)
- [src/common/InterruptorException.ts](src/common/InterruptorException.ts)
- [src/common/TypeDef.ts](src/common/TypeDef.ts)

</details>



## Purpose and Scope

This page covers the factory pattern implementation used to instantiate architecture-specific tracing agents within the Interruptor library. It details the base class `AbstractInterruptorFactory`, concrete architecture factories (`LinuxArm64InterruptorFactory`, `LinuxX64InterruptorFactory`, and `LinuxAarch32InterruptorFactory`), configuration cloning via `deepCopy`, dynamic thread following through `pthread_create` hooking, agent registry management, and thread color assignment for output readability.

Sources: `[src/common/AbstractInterruptorFactory.ts:1-84]()`, `[src/arch/LinuxArm64InterruptorFactory.ts:1-146]()`, `[src/arch/LinuxX64InterruptorFactory.ts:1-86]()`, `[src/arch/LinuxAarch32InterruptorFactory.ts:1-93]()`

---

## AbstractInterruptorFactory and Per-Architecture Factories

The factory architecture decouples agent instantiation and target environment setup from platform-specific syscall definitions, register conventions, and kernel flags. 

`AbstractInterruptorFactory` defines the abstract base interface that all architecture-specific factories must inherit from. It provides utility methods for binary pattern scanning (`toScanPattern`), byte array conversion (`toByteArray`), backtrace formatting (`printBackTrace`), type definition parsing (`newTypeDefinition`), and thread color generation (`_pickThreadColor`).

Concrete factories implement `newAgentTracer(pConfig)` to return an architecture-specific `InterruptorAgent` instance and register hooks for thread following.

### Factory Class Hierarchy

```mermaid
classDiagram
    direction TB
    class AbstractInterruptorFactory {
        +TypeDefList typeDefs
        +any opts
        +number[] _tcolors
        +toScanPattern(string pString) string
        +toByteArray(string pString, number pSize, number pPadding) number[]
        +printBackTrace(any pContext) void
        +_pickThreadColor() number
        +newAgentTracer(any pConfig)* InterruptorAgent
        +newTypeDefinition(any pTypes) TypeDefList
    }
    class LinuxArm64InterruptorFactory {
        +KernelAPI KAPI
        +any T
        +any L
        +any X
        +any HOOKED_PTHREAD_ROUTINE
        +any[] AGENTS
        +_followThread(any pConfig)$ void
        +newAgentTracer(LinuxAarch64InterruptorAgentConfig pConfig) InterruptorAgent
    }
    class LinuxX64InterruptorFactory {
        +any KAPI
        +any T
        +any L
        +any X
        +any HOOKED_PTHREAD_ROUTINE
        +any[] AGENTS
        +_followThread(any pConfig)$ void
        +newAgentTracer(any pConfig) InterruptorAgent
    }
    class LinuxAarch32InterruptorFactory {
        +KernelAPI KAPI
        +any T
        +any L
        +any X
        +any HOOKED_PTHREAD_ROUTINE
        +any[] AGENTS
        +_followThread(any pConfig)$ void
        +newAgentTracer(LinuxAarch32InterruptorAgentConfig pConfig) InterruptorAgent
    }

    AbstractInterruptorFactory <|-- LinuxArm64InterruptorFactory
    AbstractInterruptorFactory <|-- LinuxX64InterruptorFactory
    AbstractInterruptorFactory <|-- LinuxAarch32InterruptorFactory
```
*Figure 1: Factory class hierarchy spanning abstract and concrete architecture implementations.*

Sources: `[src/common/AbstractInterruptorFactory.ts:12-84]()`, `[src/arch/LinuxArm64InterruptorFactory.ts:43-146]()`, `[src/arch/LinuxX64InterruptorFactory.ts:18-86]()`, `[src/arch/LinuxAarch32InterruptorFactory.ts:19-93]()`

---

## Configuration Cloning via `deepCopy`

When new threads are spawned via `pthread_create` and intercepted, the base configuration object (`pConfig`) must be cloned for the newly created thread-specific agent. 

In `LinuxArm64InterruptorFactory`, a custom recursive `deepCopy` function handles object cloning. It processes nested objects, arrays, and primitive values to ensure thread configurations (such as output streams, scopes, and filter parameters) remain isolated between threads. Other factories utilize `Utils.deepCopy` for identical behavior.

```typescript
function deepCopy(pSrcObject:any): any {
    const src:any = pSrcObject;
    const destObj:any = {};
    for(const i in src){
        if(typeof src[i] == 'object' && src[i] !== null){
            if(Array.isArray(src[i])){
                const arr:any[] = [];
                src[i].map((x:any) => {
                    if(typeof x == 'object' && x !== null){
                        arr.push(deepCopy(x));
                    }else{
                        arr.push(x);
                    }
                });
                destObj[i] = arr;
            }else{
                destObj[i] = deepCopy(src[i]);
            }
        }else{
            destObj[i] = src[i];
        }
    }
    return destObj;
}
```

Sources: `[src/arch/LinuxArm64InterruptorFactory.ts:17-40]`, `[src/arch/LinuxX64InterruptorFactory.ts:59]`, `[src/arch/LinuxAarch32InterruptorFactory.ts:61]`

---

## Thread Following via `pthread_create` Hooking

To trace multithreaded applications comprehensively, each architecture factory implements a static `_followThread(pConfig)` method. This routine hooks `pthread_create` exported by `libc.so`.

When an application calls `pthread_create`, the Frida `Interceptor` intercepts the call, extracts the thread entry routine (`args[2]`), and attaches an interceptor to that routine. When the thread routine executes, a cloned configuration is created, assigned a unique thread color, and bound to a new architecture-specific agent instance via `b.start(this.threadId)`.

### Thread Following Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ld as "libc.so!pthread_create"
    participant Routine as "ThreadRoutine"
    participant Factory as "LinuxArm64InterruptorFactory"
    participant Agent as "LinuxArm64InterruptorAgent"

    App->>Ld: "pthread_create(&thread, attr, start_routine, arg)"
    Ld->>Factory: "onEnter(args)"
    Note over Factory: "Check HOOKED_PTHREAD_ROUTINE"
    Factory->>Routine: "Interceptor.attach(routine)"
    
    Routine->>Factory: "onEnter(thread_start)"
    Factory->>Factory: "deepCopy(pConfig)"
    Factory->>Factory: "_pickThreadColor()"
    Factory->>Agent: "new LinuxArm64InterruptorAgent(cfg)"
    Agent->>Agent: "b.start(this.threadId)"
```
*Figure 2: Sequence of `pthread_create` interception and thread agent spawning.*

Sources: `[src/arch/LinuxArm64InterruptorFactory.ts:66-124]`, `[src/arch/LinuxX64InterruptorFactory.ts:40-73]`, `[src/arch/LinuxAarch32InterruptorFactory.ts:42-75]`

---

## Agent Registry and Thread Colors

Factories maintain internal tracking mechanisms to manage active agents and visual formatting per thread:

* **`AGENTS` Array**: A static array (`static AGENTS: any[] = []`) on architecture factories that stores references to all active agent instances spawned during thread following.
* **`HOOKED_PTHREAD_ROUTINE`**: A tracking dictionary (`static HOOKED_PTHREAD_ROUTINE: any = {}`) ensuring that individual thread entry routines are hooked exactly once per process lifecycle.
* **Thread Colors (`_pickThreadColor`)**: Located in `AbstractInterruptorFactory`, `_pickThreadColor()` generates non-repeating random ANSI color codes (`Math.floor(Math.random() * 20) + 31`) ensuring that output traces from concurrent threads remain visually distinct.

Sources: `[src/common/AbstractInterruptorFactory.ts:16-65]`, `[src/arch/LinuxArm64InterruptorFactory.ts:51-53]`, `[src/arch/LinuxX64InterruptorFactory.ts:25-26]`, `[src/arch/LinuxAarch32InterruptorFactory.ts:27-28]`

---

# Page: Type System and Shared Utilities

# Type System and Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/AbstractInterruptorFactory.ts](src/common/AbstractInterruptorFactory.ts)
- [src/common/InterruptorException.ts](src/common/InterruptorException.ts)
- [src/common/TypeDef.ts](src/common/TypeDef.ts)
- [src/common/TypedData.ts](src/common/TypedData.ts)
- [src/common/Types.ts](src/common/Types.ts)
- [src/common/Utils.ts](src/common/Utils.ts)
- [src/utilities/IStringIndex.ts](src/utilities/IStringIndex.ts)

</details>



This page covers the core type definitions, data structures, metadata classifications, exception hierarchy, and utility functions located in `src/common/` and `src/utilities/`. These primitives underpin all architecture-specific agents, syscall decoding routines, and configuration management across the Interruptor framework.

---

## 1. Calling Conventions and CPU Contexts

The type system defines structural contracts for architecture-agnostic CPU register mapping and hook contexts. 

`SyscallCallingConvention` and `CallConvention` specify register assignments for syscall interruption opcodes, syscall numbers, return/error codes, and up to six arguments (`ARG0` through `ARG5`), alongside the program counter (`PC`) [src/common/Types.ts:10-90] [src/common/Types.ts:115-125].

Hook contexts are managed via `RichCpuContext`, which extends `IStringIndex` and incorporates an `ExtraContext` interface (`dxc`) to track transient syscall state such as file descriptors (`FD`), directory file descriptors (`DFD`), socket file descriptors (`SOCKFD`), watch descriptors (`WD`), and arbitrary custom properties [src/common/Types.ts:104-111] [src/common/Types.ts:126-131].

Syscall parameter and return signatures are formally structured via `SyscallSignature`, binding syscall numbers, names, parameter definitions (`SyscallParamSignature[]`), and return info (`SyscallOutInfo`) [src/common/Types.ts:195-201].

```mermaid
graph TD
    A["SyscallCallingConvention"] -->|"defines registers"| B["OP, NR, RET, ARG0-ARG5, PC"]
    C["RichCpuContext"] -->|"contains"| D["ExtraContext"]
    D -->|"tracks state"| E["FD, DFD, SOCKFD, WD, orig"]
    F["SyscallSignature"] -->|"specifies"| G["SyscallNumber, SyscallName, SyscallParamSignature[]"]
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: CPU Context and Calling Convention Data Model*

Sources: `src/common/Types.ts`

---

## 2. Semantic Enums (`T`, `L`, and `F`)

Interruptor categorizes data types and syscall argument semantics using three primary enumerations in `src/common/Types.ts`:

- **`T` (Primitive Types):** Maps basic C/machine data types such as `INT32`, `UINT32`, `LONG`, `ULONG`, `SHORT`, `USHORT`, `FLOAT`, `DOUBLE`, `CHAR`, `STRING`, `CHAR_BUFFER`, `POINTER32`, `POINTER64`, and `STRUCT` [src/common/Types.ts:279-294].
- **`L` (Logical Meanings):** Provides semantic context to argument bytes for high-level formatting (e.g., `PATH`, `SIZE`, `FD`, `DFD`, `FLAG`, `VADDR`, `MPROT`, `OUTPUT_BUFFER`, `PID`, `ERR`, `SIG`, `SOCKFD`, `BUFFER`, `FUTEX`, `VARIADIC`) [src/common/Types.ts:228-271].
- **`F` (Filtering Policies):** Defines scope filtering policies (`EXCLUDE_ANY`, `INCLUDE_ANY`, `FILTER`) [src/common/Types.ts:215-220].

Sources: `src/common/Types.ts`

---

## 3. Typed Data and Type Definitions (`TypedData` and `TypeDef`)

Syscall arguments and return values are instantiated and manipulated using the `TypedData` class and `TypeDef` compound structures.

### `TypedData`
The `TypedData` class implements `SyscallInOutInfo` and encapsulates metadata for individual arguments [src/common/TypedData.ts:13-130]:
- `t`: Primitive type (`T`) [src/common/TypedData.ts:19].
- `n`: Argument or type name [src/common/TypedData.ts:25].
- `r`: Register number required to interpret context [src/common/TypedData.ts:32].
- `l`: Logical meaning (`L`) [src/common/TypedData.ts:38].
- `f`: Optional parsing flags or parser reference [src/common/TypedData.ts:45].
- `c`: Constant flag (boolean, defaults to `false`) [src/common/TypedData.ts:54].
- `e`: Associated error codes [src/common/TypedData.ts:61].
- `len`: Data length for buffers or arrays [src/common/TypedData.ts:68].
- `v`: Raw numeric value or `VAL_TYPE` (`CONSTANT`, `INOUT`, `OUTPUT`) [src/common/TypedData.ts:4-8] [src/common/TypedData.ts:75].

`TypedData` provides chaining utility methods including `from()`, `constant()`, `out()`, `update()`, `copy()`, and `asReturn()` [src/common/TypedData.ts:95-129].

### `TypeDef`
`TypeDef` manages lists of `TypedData` elements to represent compound structures (`TypeDefList`) used in complex system calls [src/common/TypeDef.ts:3-20].

```mermaid
graph TD
    A["TypedData"] -->|"encapsulates"| B["T (Primitive Type)"]
    A -->|"encapsulates"| C["L (Logical Meaning)"]
    A -->|"encapsulates"| D["VAL_TYPE (Constant/Inout/Output)"]
    E["TypeDef"] -->|"holds array of"| A
    F["TypeDefList"] -->|"maps name to"| E
    
    classDef default stroke:#000,fill:none;
```
*Diagram 2: TypedData and TypeDef Architecture*

Sources: `src/common/TypedData.ts`, `src/common/TypeDef.ts`

---

## 4. Utilities and Exception Handling

Shared helper functions and exception hierarchies are distributed across `src/common/Utils.ts`, `src/common/InterruptorException.ts`, and `src/utilities/IStringIndex.ts`.

### Utilities (`Utils`)
`Utils` provides deep-cloning functionality via `Utils.deepCopy(pSrcObject)` to duplicate configuration objects and nested argument maps recursively without prototype pollution [src/common/Utils.ts:3-16].

### Exception Hierarchy (`InterruptorException`)
Errors thrown by the interception engine inherit from `MonitoredError`, which extends the native `Error` class and tracks component names (`cmp`), error codes (`code`), and extra diagnostic payloads (`extra`) [src/common/InterruptorException.ts:5-49].

Specific runtime failures are raised via `InterruptorGenericException`, defining standardized error codes:
- `INVALID_PID` (Code: `1101`) [src/common/InterruptorException.ts:55] [src/common/InterruptorException.ts:60]
- `INVALID_TID` (Code: `1102`) [src/common/InterruptorException.ts:56] [src/common/InterruptorException.ts:61]
- `UKNOW_SYSCALL` (Code: `1103`) [src/common/InterruptorException.ts:57] [src/common/InterruptorException.ts:62]

### Index Signatures (`IStringIndex`)
`IStringIndex` provides a flexible string-keyed dictionary type (`[key: string]: any`) utilized throughout configuration maps and context objects [src/utilities/IStringIndex.ts:2-4].

Sources: `src/common/Utils.ts`, `src/common/InterruptorException.ts`, `src/utilities/IStringIndex.ts`

---

# Page: Coverage Generation (drcov)

# Coverage Generation (drcov)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)
- [src/utilities/Coverage.ts](src/utilities/Coverage.ts)

</details>



## Purpose and Scope
The coverage generation subsystem, anchored by `CoverageAgent` in `[src/utilities/Coverage.ts:76-78]`, provides basic-block execution tracing via Frida's Stalker engine. It captures compile events, maps executed basic blocks to their respective loaded modules, evaluates stop thresholds, and outputs a standard `drcov` file format compatible with binary analysis tools such as IDA Lighthouse and Ghidra DragonDance.

Sources: `[src/utilities/Coverage.ts:76-78]()`

---

## Core Configuration and Data Structures
The coverage engine relies on several interfaces defined in `[src/utilities/Coverage.ts:8-68]()` to configure output paths, flavors, and execution limits:

- `CoverageFlavor`: Restricts the coverage format type to `"dr"` (DynamoRIO/drcov format) (`[src/utilities/Coverage.ts:8-8]()`).
- `StopCondition`: Defines a threshold count of basic blocks to trace before halting coverage (`[src/utilities/Coverage.ts:15-23]()`).
- `CoverageOptions`: Configuration object passed during agent initialization specifying the file name (`fname`), enabled state (`enabled`), flavor (`flavor`), stop conditions (`stops`), and an optional callback (`onCoverage`) (`[src/utilities/Coverage.ts:29-57]()`).
- `CoverageEvent`: Structure representing a Stalker compile event containing offsets, lengths, and module IDs (`[src/utilities/Coverage.ts:63-68]()`).

Sources: `[src/utilities/Coverage.ts:8-68]()`

---

## CoverageAgent Class Architecture
The `CoverageAgent` class manages the state of the coverage session, tracking event collections, managing file handles, and parsing static options via its factory method `CoverageAgent.from()`.

```mermaid
classDiagram
    class InterruptorAgent {
        +CoverageAgent coverage
    }
    class CoverageAgent {
        +InterruptorAgent interruptor
        +boolean enabled
        +string flavor
        +string fname
        +Map events
        +any[] threads
        +any stops
        +from(CoverageOptions pConfig, any pInterruptor) CoverageAgent
        +initOutput() void
        +emit(any coverageData) void
        +castToNativePointer(NativePointer|string|number pData) NativePointer
        +processStalkerEvent(StalkerEventFull|StalkerEventBare pEvent) void
    }
    InterruptorAgent --> CoverageAgent : "owns"
```
*Figure 1: Class relationship between `InterruptorAgent` and `CoverageAgent`.*

Sources: `[src/common/InterruptorAgent.ts:153]`, `[src/common/InterruptorAgent.ts:197]`, `[src/utilities/Coverage.ts:76-191]()`

---

## Event Processing and drcov Output Generation
During execution, Frida Stalker emits compile events that are ingested by `CoverageAgent`. The `processStalkerEvent()` method extracts the start and end addresses of basic blocks, mapping them into the internal `events` map (`[src/utilities/Coverage.ts:220-227]()`).

```mermaid
graph TD
    StalkerEngine["Stalker Compile Event"] -->|StalkerEventFull| ProcessEvent["CoverageAgent.processStalkerEvent()"]
    ProcessEvent -->|Extract start and end| CastPtr["CoverageAgent.castToNativePointer()"]
    CastPtr --> StoreEvents["CoverageAgent.events Map"]
    StoreEvents --> EmitData["CoverageAgent.emit()"]
    EmitData --> FileWrite["File.write() -> drcov.dat"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Data flow from Stalker execution events to `drcov` file serialization.*

Sources: `[src/utilities/Coverage.ts:193-227]()`

---

## Integration with InterruptorAgent
`InterruptorAgent` holds an optional reference to a `CoverageAgent` instance (`[src/common/InterruptorAgent.ts:197]()`). Configuration parameters under the `coverage` property in `InterruptorAgentConfig` are parsed and forwarded to instantiate the coverage pipeline (`[src/common/InterruptorAgent.ts:153]()`). When enabled, the agent hooks into Stalker's transformation and block emission cycles to record basic block coverage alongside standard interrupt tracing.

Sources: `[src/common/InterruptorAgent.ts:153]`, `[src/common/InterruptorAgent.ts:197]()`

---

# Page: Architecture-Specific Agents

# Architecture-Specific Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linux/simple_strace_x64.js](examples/linux/simple_strace_x64.js)
- [src/arch/LinuxArm64InterruptorAgent.ts](src/arch/LinuxArm64InterruptorAgent.ts)
- [src/arch/LinuxX64InterruptorAgent.ts](src/arch/LinuxX64InterruptorAgent.ts)

</details>



The `Interruptor` tracing engine relies on architecture-specific agents to handle instruction set nuances, register naming conventions, and kernel interface entrypoints across different platforms (Linux on ARM64, AArch32, x64, and macOS). The base `InterruptorAgent` class `[src/common/InterruptorAgent.ts:1-1]()` is specialized by architecture subclasses that implement target-specific instruction interception (e.g., `SVC`, `SYSCALL`), register mapping, and dynamic library loading hooks (`startOnLoad`).

Title: Architecture Agent Hierarchy and Code Entities
```mermaid
graph TD
    Parent["InterruptorAgent"] --> ARM64["LinuxArm64InterruptorAgent"]
    Parent --> A32["LinuxAarch32InterruptorAgent"]
    Parent --> X64["LinuxX64InterruptorAgent"]
    Parent --> MacARM["MacosArm64InterruptorAgent"]
    Parent --> MacX64["MacosX64InterruptorAgent"]

    ARM64 --> FileArm64["src/arch/LinuxArm64InterruptorAgent.ts"]
    X64 --> FileX64["src/arch/LinuxX64InterruptorAgent.ts"]
```
Sources: `[src/common/InterruptorAgent.ts:1-1](), [src/arch/LinuxArm64InterruptorAgent.ts:84-84](), [src/arch/LinuxX64InterruptorAgent.ts:53-53]()`

---

## 3.1 Linux ARM64 Agent

The `LinuxArm64InterruptorAgent` class handles 64-bit ARM Linux targets. It overrides supervisor call handling via `onSupervisorCall` and hypervisor calls via `onHypervisorCall` `[src/arch/LinuxArm64InterruptorAgent.ts:126-140]()`. It defines a 64-bit calling convention mapping (`CC`) where `x8` holds the syscall number and `x0` through `x5` store arguments `[src/arch/LinuxArm64InterruptorAgent.ts:55-66]()`. It also implements `startOnLoad` to hook `linker64` functions such as `do_dlopen` and `call_constructor` `[src/arch/LinuxArm64InterruptorAgent.ts:184-204]`.

For deep technical details, implementations of struct/value parsing, and syscall entry/leave tracing, see [Linux ARM64 Agent](#3.1).

Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:55-204]()`

---

## 3.2 Linux AArch32 Agent

The Linux AArch32 architecture agent manages 32-bit ARM environments where system calls are triggered using `SWI` or `SVC` instructions. It relies on register conventions involving `r7` for syscall numbering and `r0` through `r5` for argument passing. Linker hooks and deferred activation sequences are configured to handle dynamic library loading in 32-bit processes.

For details on `LinuxAarch32InterruptorAgent`, SWI interception, and deferred activation, see [Linux AArch32 Agent](#3.2).

Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:55-66]()`

---

## 3.3 Linux x64 Agent

The `LinuxX64InterruptorAgent` class handles x86_64 Linux targets `[src/arch/LinuxX64InterruptorAgent.ts:53-53]()`. It intercepts the `SYSCALL` instruction and establishes an x64-specific calling convention `CC` where `rax` specifies the syscall number and return value, while `rdi`, `rsi`, `rdx`, `r10`, `r8`, and `r9` store arguments `[src/arch/LinuxX64InterruptorAgent.ts:23-34]()`. Simple strace configurations like `examples/linux/simple_strace_x64.js` instantiate this agent via `LinuxX64()` factories to trace or exclude specific syscalls `[examples/linux/simple_strace_x64.js:1-9]()`.

Title: Syscall Register Mapping Across Architectures
```mermaid
graph TD
    subgraph "LinuxX64InterruptorAgent"
        X64CC["CC: syscall, rax(NR), rdi(ARG0)"]
    end
    subgraph "LinuxArm64InterruptorAgent"
        Arm64CC["CC: svc, x8(NR), x0(ARG0)"]
    end
    X64CC --> SyscallTableX64["LinuxX64Syscalls.SYSC"]
    Arm64CC --> SyscallTableArm64["LinuxAarch64Syscalls.SVC"]
```
Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:55-66](), [src/arch/LinuxX64InterruptorAgent.ts:23-34]()`

For factory patterns, x64 specifics, and extended usage examples, see [Linux x64 Agent](#3.3).

Sources: `[src/arch/LinuxX64InterruptorAgent.ts:23-53](), [examples/linux/simple_strace_x64.js:1-9]()`

---

## 3.4 macOS Agents (ARM64 / x64)

macOS targets utilize specialized agents for both ARM64 and x64 architectures (`MacosArm64InterruptorAgent` and `MacosX64InterruptorAgent`). Unlike Linux, macOS utilizes a combination of Mach traps and BSD system calls, requiring distinct syscall table mappings, argument formats, and process entrypoint handling.

For details on macOS entrypoints and Mach/BSD syscall handling differences, see [macOS Agents (ARM64 / x64)](#3.4).

Sources: `[src/common/InterruptorAgent.ts:1-1]()`

---

# Page: Linux ARM64 Agent

# Linux ARM64 Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/LinuxArm64InterruptorAgent.ts](src/arch/LinuxArm64InterruptorAgent.ts)
- [src/arch/LinuxArm64InterruptorFactory.ts](src/arch/LinuxArm64InterruptorFactory.ts)

</details>



The Linux ARM64 architecture support in Interruptor is centered around `LinuxArm64InterruptorAgent` and `LinuxArm64InterruptorFactory`. This module handles supervisor calls (`SVC`), hypervisor calls (`HVC`), architectural calling conventions, dynamic linker instrumentation via `startOnLoad()`, and multithreaded tracing through `pthread_create` interception.

Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:1-84]`, `[src/arch/LinuxArm64InterruptorFactory.ts:1-56]()`

---

## ARM64 Syscall Calling Conventions and Kernel API

The ARM64 architecture implementation defines a standard calling convention (`CC`) map to locate syscall numbers and arguments from CPU registers during trace events. 

| Register / Field | Role / Mapping | Description |
| :--- | :--- | :--- |
| `OP` | `'svc'` | Supervisor call operation instruction |
| `NR` | `'x8'` | Register containing the syscall number |
| `RET` | `'x0'` | Register holding the return value |
| `ARG0` - `ARG5` | `'x0'` - `'x5'` | Registers holding syscall arguments 0 through 5 |
| `PC` | `'pc'` | Program counter register |

Syscalls are mapped by name and number using `SVC_MAP_NAME` and `SVC_MAP_NUM`, which populate the Kernel API export structure `KAPI`.

```typescript
const CC:SyscallCallingConvention = {
    OP: 'svc',
    NR: 'x8',
    RET: 'x0',
    ARG0: 'x0',
    ARG1: 'x1',
    ARG2: 'x2',
    ARG3: 'x3',
    ARG4: 'x4',
    ARG5: 'x5',
    PC: 'pc'
};
```

Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:37-67]()`

---

## Agent Lifecycle and Configuration

The `LinuxArm64InterruptorAgent` class extends `InterruptorAgent` and manages hooks for supervisor calls (`svc`), hypervisor calls (`hvc`), and name/number filters (`filter_name`, `filter_num`).

### Key Methods and Data Structures

* `configure(pConfig)`: Parses configuration keys (`svc`, `hvc`, `filter_name`, `filter_num`) and registers respective interception hooks [src/arch/LinuxArm64InterruptorAgent.ts:102-123]().
* `onSupervisorCall(pIntName, pHooks)`: Resolves syscall names via `SVC_MAP_NAME` and binds `onEnter` or `onLeave` handlers to `this.svc_hk` [src/arch/LinuxArm64InterruptorAgent.ts:126-133]().
* `onHypervisorCall(pIntNum, pHooks)`: Binds hypervisor call handlers to `this.hvc_hk` [src/arch/LinuxArm64InterruptorAgent.ts:135-140]().
* `locatePC(pContext)`: Resolves the program counter (`pc`) against loaded modules, appending thread ID (`tid`) and module offsets for structured logging [src/arch/LinuxArm64InterruptorAgent.ts:146-176]().

Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:70-176]()`

---

## Linker Instrumentation and `startOnLoad()`

To trace libraries loaded dynamically after process startup, `LinuxArm64InterruptorAgent` implements `startOnLoad()`. This function scans the `linker64` module for internal symbols such as `do_dlopen`, `call_constructor`, and `__dl__ZN11ScopedTrace3EndEv`.

```mermaid
graph TD
    A["Process.findModuleByName('linker64')"] --> B["enumerateSymbols()"]
    B --> C{Symbol Match?}
    C -->|do_dlopen| D["Capture dlopen address"]
    C -->|call_constructor| E["Capture constructor address"]
    C -->|ScopedTrace3EndEv| F["Optionally replace with NativeCallback"]
    
    sub:Sources: [src/arch/LinuxArm64InterruptorAgent.ts:184-212]
```
Sources: `[src/arch/LinuxArm64InterruptorAgent.ts:184-212]()`

---

## Thread Following and Factory Architecture

The `LinuxArm64InterruptorFactory` manages agent creation and multithreaded tracking. By hooking `pthread_create` in `libc.so`, it automatically spawns and attaches new `LinuxArm64InterruptorAgent` instances to newly created threads.

### Thread Following Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Libc as "libc.so!pthread_create"
    participant Factory as "LinuxArm64InterruptorFactory"
    participant Agent as "LinuxArm64InterruptorAgent"

    App->>Libc: Call pthread_create(routine, arg)
    Libc->>Factory: Intercept onEnter (args[2] = routine)
    Factory->>Libc: Intercept routine entry
    Note over Factory,Agent: New thread starts execution
    Factory->>Agent: Instantiate LinuxArm64InterruptorAgent(cfg)
    Agent->>Agent: b.start(this.threadId)
    Libc->>App: Execute thread routine
```
Sources: `[src/arch/LinuxArm64InterruptorFactory.ts:66-124]()`

### Factory Methods

* `deepCopy(pSrcObject)`: Recursively clones configuration objects and arrays to isolate per-thread agent configurations [src/arch/LinuxArm64InterruptorFactory.ts:17-40]().
* `_followThread(pConfig)`: Attaches to `libc.so!pthread_create`, tracks unique thread routines in `HOOKED_PTHREAD_ROUTINE`, assigns thread colors, and instantiates child agents [src/arch/LinuxArm64InterruptorFactory.ts:66-124]().
* `newAgentTracer(pConfig)`: Factory method to construct and prepare a scope-filtered `LinuxArm64InterruptorAgent` [src/arch/LinuxArm64InterruptorFactory.ts:129-138]().

Sources: `[src/arch/LinuxArm64InterruptorFactory.ts:17-146]()`

---

# Page: Linux AArch32 Agent

# Linux AArch32 Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/LinuxAarch32InterruptorAgent.ts](src/arch/LinuxAarch32InterruptorAgent.ts)
- [src/arch/LinuxAarch32InterruptorFactory.ts](src/arch/LinuxAarch32InterruptorFactory.ts)

</details>



## Purpose and Scope

The `LinuxAarch32InterruptorAgent` provides system call interception, CPU register mapping, and thread tracking for Linux AArch32 (ARMv7) environments. It parses 32-bit ARM instruction conventions (`swi`), manages register-based argument extraction (`r7` for syscall numbers, `r0`-`r5` for parameters), and hooks `pthread_create` via `LinuxAarch32InterruptorFactory` to propagate tracing into newly spawned threads.

Sources: `[src/arch/LinuxAarch32InterruptorAgent.ts:1-92]`, `[src/arch/LinuxAarch32InterruptorFactory.ts:1-33]()`

---

## Architecture and Calling Convention (`CC`)

The AArch32 architecture agent relies on a strict register layout configured via `SyscallCallingConvention`. System calls on AArch32 use the Software Interrupt (`swi`) instruction. The kernel number is passed in `r7`, while arguments are populated in `r0` through `r5`. The return value and first argument share `r0`.

```
graph TD
    subgraph "CPU Context"
        A["r7 (Syscall Number)"] --> B["swi Instruction"]
        C["r0-r5 (Arguments)"] --> B
        B --> D["r0 (Return Value)"]
        E["pc (Program Counter)"]
    end
    
    subgraph "Code Entities"
        CC["SyscallCallingConvention CC"] -->|"src/arch/LinuxAarch32InterruptorAgent.ts"| A
        CC --> C
        CC --> D
    end
```

The specific mapping defined in the agent code is:
* `OP`: `'swi'` (`[src/arch/LinuxAarch32InterruptorAgent.ts:41]()`)
* `NR`: `'r7'` (`[src/arch/LinuxAarch32InterruptorAgent.ts:42]()`)
* `RET`: `'r0'` (`[src/arch/LinuxAarch32InterruptorAgent.ts:43]()`)
* `ARG0` to `ARG5`: `'r0'` through `'r5'` (`[src/arch/LinuxAarch32InterruptorAgent.ts:44-49]()`)
* `PC`: `'pc'` (`[src/arch/LinuxAarch32InterruptorAgent.ts:50]()`)

Sources: `[src/arch/LinuxAarch32InterruptorAgent.ts:39-51]()`

---

## Agent Configuration and Syscall Interception

The `LinuxAarch32InterruptorAgent` class extends `InterruptorAgent` and implements `IStringIndex`. It processes user configurations containing filters, supervisor call hooks, and interruption triggers.

```
graph TD
    CFG["LinuxAarch32InterruptorAgentConfig"] -->|"configure()"| AGENT["LinuxAarch32InterruptorAgent"]
    AGENT -->|"onSupervisorCall()"| SVC["svc_hk (Syscall Hooks)"]
    AGENT -->|"setupBuiltinHook()"| BH["Builtin Hooks"]
    SWI_MAP["SWI Syscall Table"] -->|"SYSC_MAP_NAME"| AGENT
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Key Properties and Methods
* `configure(pConfig)`: Iterates through configuration keys (`catchOP`, `svc`, `filter_name`, `filter_num`) to establish runtime tracing rules (`[src/arch/LinuxAarch32InterruptorAgent.ts:140-161]()`).
* `onSupervisorCall(pIntName, pHooks)`: Resolves a syscall name against `SYSC_MAP_NAME` and registers `onEnter` or `onLeave` handlers into `this.svc_hk` (`[src/arch/LinuxAarch32InterruptorAgent.ts:211-218]()`).
* `printCpuContext(ctx)`: Utility function formatting registers `r0`-`r7`, `pc`, and `lp` with ANSI color codes (`[src/arch/LinuxAarch32InterruptorAgent.ts:21-33]()`).

Sources: `[src/arch/LinuxAarch32InterruptorAgent.ts:92-161]`, `[src/arch/LinuxAarch32InterruptorAgent.ts:211-218]()`

---

## Factory and Thread Following (`pthread_create`)

The `LinuxAarch32InterruptorFactory` manages agent creation and thread lifecycle tracking. By attaching to `pthread_create` in `libc.so`, the factory intercepts newly created threads and deploys an instance of `LinuxAarch32InterruptorAgent` to trace them independently.

```
graph TD
    FAC["LinuxAarch32InterruptorFactory"] -->|"_followThread()"| PT["libc.so:pthread_create"]
    PT -->|"Interceptor.attach"| ROUTINE["Thread Routine"]
    ROUTINE -->|"Utils.deepCopy"| CFG["Agent Config"]
    CFG -->|"new LinuxAarch32InterruptorAgent()"| AGENT["LinuxAarch32InterruptorAgent"]
    AGENT -->|"start(threadId)"| TRACE["Thread Tracing Active"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Implementation Details
* `newAgentTracer(pConfig)`: Instantiates a `LinuxAarch32InterruptorAgent` paired with the thread-following callback (`[src/arch/LinuxAarch32InterruptorFactory.ts:80-85]()`).
* `_followThread(pConfig)`: Hooks `pthread_create`, tracks unique thread routines in `LinuxAarch32InterruptorFactory.HOOKED_PTHREAD_ROUTINE`, assigns unique thread colors via `AbstractInterruptorFactory._pickThreadColor()`, and starts the agent on the target thread (`[src/arch/LinuxAarch32InterruptorFactory.ts:42-75]()`).

Sources: `[src/arch/LinuxAarch32InterruptorFactory.ts:19-93]()`

---

# Page: Linux x64 Agent

# Linux x64 Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linux/simple_strace_x64.js](examples/linux/simple_strace_x64.js)
- [src/arch/LinuxX64InterruptorAgent.ts](src/arch/LinuxX64InterruptorAgent.ts)
- [src/arch/LinuxX64InterruptorFactory.ts](src/arch/LinuxX64InterruptorFactory.ts)

</details>



## Overview and Scope

This page documents the `LinuxX64InterruptorAgent` and its companion factory `LinuxX64InterruptorFactory`, which power syscall tracing and instruction interception on Linux x64 (AMD64) platforms within the `interruptor` codebase. 

The Linux x64 agent intercepts `syscall` instructions, extracts registers according to the AMD64 Linux ABI calling conventions, decodes arguments using declarative syscall signature tables (`SYSC`) and kernel flag maps (`CONST`, `ERR`), and leverages Frida's `Stalker` engine to trace execution across single or multiple threads.

---

## Core Components and Files

The Linux x64 agent implementation relies on architecture-specific core files:
* Agent logic, instruction/syscall entry-leave handling, calling conventions, and output formatting: `src/arch/LinuxX64InterruptorAgent.ts` [src/arch/LinuxX64InterruptorAgent.ts:1-221]()
* Factory instantiation, thread tracking, and `pthread_create` hooks: `src/arch/LinuxX64InterruptorFactory.ts` [src/arch/LinuxX64InterruptorFactory.ts:1-86]()
* x64 system call tables: `src/syscalls/LinuxX64Syscalls.js`
* x64 kernel flag constants and error definitions: `src/kernelapi/LinuxX64Flags.js`

---

## SYSCALL Instruction Interception and x64 Conventions

The Linux x64 agent relies on Frida's `Stalker` engine to intercept control flow and detect `syscall` instructions. The agent implements the Linux x64 syscall calling convention (`CC`) as defined in `src/arch/LinuxX64InterruptorAgent.ts`:

```typescript
const CC:SyscallCallingConvention = {
    OP: 'syscall',
    NR: 'rax',
    RET: 'rax',
    ARG0: 'rdi',
    ARG1: 'rsi',
    ARG2: 'rdx',
    ARG3: 'r10',
    ARG4: 'r8',
    ARG5: 'r9',
    PC: 'rip'
};
```[src/arch/LinuxX64InterruptorAgent.ts:23-34]()

### Register Mapping Table

| Parameter / Role | x64 Register | Description |
| :--- | :--- | :--- |
| Operation | `syscall` | CPU Instruction |
| Syscall Number (`NR`) | `rax` | System call identifier |
| Return Value (`RET`) | `rax` | Execution result or error code |
| Argument 0 (`ARG0`) | `rdi` | First parameter |
| Argument 1 (`ARG1`) | `rsi` | Second parameter |
| Argument 2 (`ARG2`) | `rdx` | Third parameter |
| Argument 3 (`ARG3`) | `r10` | Fourth parameter (note: not `rcx`, which is clobbered by `syscall`) |
| Argument 4 (`ARG4`) | `r8` | Fifth parameter |
| Argument 5 (`ARG5`) | `r9` | Sixth parameter |
| Program Counter (`PC`) | `rip` | Instruction pointer |

Sources: [src/arch/LinuxX64InterruptorAgent.ts:23-34]()

---

## Architecture Diagram

The diagram below connects natural language concepts of the Linux x64 tracing infrastructure to their concrete code entities in `src/arch/`.

```mermaid
graph TD
    subgraph "Factories and Configuration"
        A["LinuxX64InterruptorFactory"] -->|instantiates| B["LinuxX64InterruptorAgent"]
        B -->|extends| C["InterruptorAgent"]
    end

    subgraph "Kernel API & Syscalls"
        B -->|uses| D["KAPI (LinuxX64Flags.js)"]
        B -->|uses| E["SYSC (LinuxX64Syscalls.js)"]
    end

    subgraph "Execution & Interception"
        B -->|tracks thread / pthread_create| F["LinuxX64InterruptorFactory._followThread"]
        B -->|decodes registers via CC| G["SyscallCallingConvention"]
    end
```
Sources: [src/arch/LinuxX64InterruptorAgent.ts:1-51](), [src/arch/LinuxX64InterruptorFactory.ts:18-86]()

---

## Class Implementation Details

### `LinuxX64InterruptorFactory`

`LinuxX64InterruptorFactory` inherits from `AbstractInterruptorFactory` and handles creation of agent tracers and automatic multi-threaded tracing via `pthread_create` hooks [src/arch/LinuxX64InterruptorFactory.ts:18-86]().

* **`newAgentTracer(pConfig)`**: Instantiates a new `LinuxX64InterruptorAgent` configured with the provided options and links thread following callbacks [src/arch/LinuxX64InterruptorFactory.ts:78-83]().
* **`_followThread(pConfig)`**: Hooks `libc.so`'s `pthread_create`, intercepting thread start routines to automatically deploy an isolated `LinuxX64InterruptorAgent` instance on newly spawned threads [src/arch/LinuxX64InterruptorFactory.ts:40-73]().

Sources: [src/arch/LinuxX64InterruptorFactory.ts:18-86]()

### `LinuxX64InterruptorAgent`

`LinuxX64InterruptorAgent` extends `InterruptorAgent` to manage configuration parsing, custom syscall hooks (`onEnter`/`onLeave`), and instruction pointer resolution (`locateRIP`) [src/arch/LinuxX64InterruptorAgent.ts:53-207]().

* **`configure(pConfig)`**: Parses incoming configuration objects, processing supervisor call hooks (`svc`), name filters (`filter_name`), and number filters (`filter_num`) [src/arch/LinuxX64InterruptorAgent.ts:89-107]().
* **`onSupervisorCall(pIntName, pHooks)`**: Maps a system call name to its numeric identifier via `SYSC_MAP_NAME` and registers custom user-supplied `onEnter` or `onLeave` handlers [src/arch/LinuxX64InterruptorAgent.ts:156-163]().
* **`locateRIP(pContext)`**: Resolves the current instruction pointer (`rip`), formatting module offsets, thread IDs, and thread-specific colorization for log outputs [src/arch/LinuxX64InterruptorAgent.ts:176-207]().

Sources: [src/arch/LinuxX64InterruptorAgent.ts:53-207]()

---

## Control Flow: Initialization and Tracing

```mermaid
sequenceDiagram
    participant User as User Script
    participant Factory as LinuxX64InterruptorFactory
    participant Agent as LinuxX64InterruptorAgent
    participant Stalker as Frida Stalker

    User->>Factory: newAgentTracer(config)
    Factory->>Agent: new LinuxX64InterruptorAgent(pConfig, _followThread)
    Agent-->>Factory: agent instance
    User->>Agent: start()
    Agent->>Stalker: Follow thread & transform instructions
    Note over Agent,Stalker: Intercepts 'syscall' instruction
    Stalker->>Agent: invoke onEnter / onLeave hooks
    Agent->>Agent: decode registers using CC (rax, rdi, rsi...)
    Agent->>User: strace-like output / callbacks
```
Sources: [src/arch/LinuxX64InterruptorAgent.ts:53-207](), [src/arch/LinuxX64InterruptorFactory.ts:18-86]()

---

## Example Usage

The following example demonstrates how to initialize the Linux x64 interruptor agent, enable thread following, and exclude specific noisy system calls like `clock_gettime`:

```javascript
var Interruptor = require('../dist/android-x64-strace.min.js').target.LinuxX64();

Interruptor.newAgentTracer({
    followThread: true,
    exclude : {
        syscall: [/clock_gettime/]
    }
}).start();
```[examples/linux/simple_strace_x64.js:1-10]()

Sources: [examples/linux/simple_strace_x64.js:1-10]()

---

# Page: macOS Agents (ARM64 / x64)

# macOS Agents (ARM64 / x64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.macos.x64.ts](index.macos.x64.ts)
- [src/arch/MacosArm64InterruptorAgent.ts](src/arch/MacosArm64InterruptorAgent.ts)
- [src/arch/MacosArm64InterruptorFactory.ts](src/arch/MacosArm64InterruptorFactory.ts)
- [src/arch/MacosX64InterruptorAgent.ts](src/arch/MacosX64InterruptorAgent.ts)
- [src/arch/MacosX64InterruptorFactory.ts](src/arch/MacosX64InterruptorFactory.ts)
- [src/syscalls/MacosX64Syscall.ts](src/syscalls/MacosX64Syscall.ts)

</details>



## Purpose and Scope
This page details the implementation of macOS-specific tracing agents and factories within Interruptor, covering both ARM64 (`MacosArm64InterruptorAgent`, `MacosArm64InterruptorFactory`) and x64 architectures (`MacosX64InterruptorAgent`, `MacosX64InterruptorFactory`). It explores architecture-specific calling conventions, Mach/BSD system call mapping (`MacosX64Syscall.ts`), thread tracking via `pthread_create` hooking, and macOS entrypoint configurations (`index.macos.x64.ts`).

---

## 1. macOS Factories and Thread Following

The macOS factory classes (`MacosArm64InterruptorFactory` and `MacosX64InterruptorFactory`) extend `AbstractInterruptorFactory` to provide architecture-specific bindings, configuration deep-copying, and multi-threading support via `pthread_create` hooking.

When a new thread is spawned, `_followThread()` intercepts `libc`'s `pthread_create`, extracts the thread routine, and instantiates a cloned agent configuration with a distinct thread color and output indent.

```mermaid
graph TD
    sub:CodeEntitySpace["Code Entity Space"]
        Factory["MacosArm64InterruptorFactory / MacosX64InterruptorFactory"] -->|hooks| PthreadCreate["pthread_create"]
        PthreadCreate -->|intercepts| Routine["Thread Routine"]
        Routine -->|clones config via| DeepCopy["deepCopy()"]
        DeepCopy -->|instantiates| Agent["MacosArm64InterruptorAgent / MacosX64InterruptorAgent"]
        Agent -->|calls| Start["b.start(this.threadId)"]
    end
```
*Diagram 1: Thread following and factory initialization flow.*

Sources: `[src/arch/MacosArm64InterruptorFactory.ts:43-138]`, `[src/arch/MacosX64InterruptorFactory.ts:43-138]()`

---

## 2. Architecture-Specific Agents & Calling Conventions

The macOS agents configure architecture-specific register layouts and system call dispatch structures. 

### Calling Conventions (`CC`)
- **macOS x64 (`MacosX64InterruptorAgent`)**: Uses the `syscall` instruction with register mappings where `rax` holds the system call number, `rax` holds the return value, and arguments are passed via `rdi`, `rsi`, `rdx`, `r10`, `r8`, and `r9`.
- **macOS ARM64 (`MacosArm64InterruptorAgent`)**: Uses the `svc` instruction where `x8` holds the system call number, `x0` holds the return value, and arguments are sequentially assigned from `x0` to `x5`.

```typescript
const CC: SyscallCallingConvention = {
    OP: 'syscall',
    NR: 'rax',
    RET: 'rax',
    ARG0: 'rdi',
    ARG1: 'rsi',
    ARG2: 'rdx',
    ARG3: 'r10',
    ARG4: 'r8',
    ARG5: 'r9',
    PC: 'rip'
};
```

Sources: `[src/arch/MacosArm64InterruptorAgent.ts:57-70]`, `[src/arch/MacosX64InterruptorAgent.ts:57-69]()`

---

## 3. Syscall Mapping and Argument Templates

System call decoding on macOS relies on declarative argument templates defined in `MacosX64Syscall.ts`. These templates use typed definitions (`TypedData`, `TypedDataMap`) combined with kernel constants and flags to parse parameters such as paths, file descriptors, sockets, and memory ranges.

```mermaid
graph TD
    sub:SyscallMappingSpace["Syscall Mapping Space"]
        SYSC["SYSC Table (MacosX64Syscall.ts)"] -->|maps name/number| SVC_MAP_NAME["SVC_MAP_NAME"]
        SVC_MAP_NAME -->|drives| AgentDispatch["MacosArm64Agent / MacosX64Agent"]
        AgentDispatch -->|decodes arguments via| ArgTemplates["TypedDataMap A"]
        ArgTemplates -->|formats constants via| KernelAPI["KAPI (MacosArm64Flags.ts / MacosX64Flags.ts)"]
    end
```
*Diagram 2: Syscall resolution and argument formatting data flow.*

Sources: `[src/syscalls/MacosX64Syscall.ts:1-130]`, `[src/arch/MacosArm64InterruptorAgent.ts:40-53]`, `[src/arch/MacosX64InterruptorAgent.ts:40-53]()`

---

## 4. Entrypoints and Standalone Usage

Entrypoint scripts like `index.macos.x64.ts` expose the architecture factory directly for single-file bundle inclusions or downstream consumers requiring macOS x64 tracing targets.

```typescript
import {MacosX64InterruptorFactory} from "./src/arch/MacosX64InterruptorFactory.js";

const target = {
    MacosArm64: function(pOptions:any){
        return new MacosX64InterruptorFactory(pOptions);
    }
}

export default target;
```

Sources: `[index.macos.x64.ts:1-17]()`

---

# Page: Syscall Tables and Kernel API Data

# Syscall Tables and Kernel API Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kernelapi/LinuxArm64Flags.ts](src/kernelapi/LinuxArm64Flags.ts)
- [src/kernelapi/LinuxX64Flags.ts](src/kernelapi/LinuxX64Flags.ts)
- [src/kernelapi/Types.ts](src/kernelapi/Types.ts)
- [src/syscalls/LinuxAarch64Syscalls.ts](src/syscalls/LinuxAarch64Syscalls.ts)

</details>



## Purpose and Scope
The Syscall Tables and Kernel API Data subsystems are responsible for translating raw CPU register values and architecture-specific invocation interrupts into expressive, `strace`-compatible trace representations. By combining declarative argument templates, return error classification sets, and comprehensive kernel flag constants, `interruptor` handles complex type decoding across various operating systems and processor architectures. 

For deep technical details, implementation specifics, and complete mapping dumps, refer to the child pages linked throughout this document.

Sources: `[src/common/Types.ts:1-10]()`, `[src/kernelapi/Types.ts:1-29]()`

---

## Syscall Signature Tables
Syscall signature definitions reside under `src/syscalls/*` (such as `src/syscalls/LinuxAarch64Syscalls.ts`) and establish the blueprint for how individual system calls are parsed. Each table defines an argument template object `A` (mapping argument names, primitive types like `T.INT32` or `T.POINTER64`, and formatting flags `L` and `X`), an internal structures mapping (`IDSTRUCTS`), and return value interpretation rules (`RET`) linked to kernel error codes `E` [src/syscalls/LinuxAarch64Syscalls.ts:1-121].

For details, see [Syscall Signature Tables](#4.1).

### Syscall Decoding Mapping
```mermaid
graph TD
    RawRegs["RawCPUContext"] --> SyscallDispatcher["SyscallDispatcher"]
    SyscallDispatcher -->|Lookup| SigTable["LinuxAarch64Syscalls.ts"]
    SigTable -->|ArgTemplates| ArgParser["TypedData.from"]
    ArgParser -->|DecodedValues| Formatter["StraceFormatter"]
```
Sources: `[src/syscalls/LinuxAarch64Syscalls.ts:1-121]()`

Sources: `[src/syscalls/LinuxAarch64Syscalls.ts:1-121]()`

---

## Kernel Flags, Constants and Error Codes
The kernel API layer under `src/kernelapi/*` (including `src/kernelapi/LinuxArm64Flags.ts`, `src/kernelapi/LinuxX64Flags.ts`, and `src/kernelapi/Types.ts`) provides structural enumerations and constant mappings [src/kernelapi/Types.ts:1-29]. It defines bitmasks for file open modes (`O_`), socket address families (`AF_`, `PF_`), resource limits (`RES`), epoll events (`EPOLL_EV`), and architecture-specific register prefixes (`GPR`) [src/kernelapi/LinuxArm64Flags.ts:1-246, src/kernelapi/LinuxX64Flags.ts:1-250]. These constants power the bitmap stringification and constant-to-name reverse lookups during argument rendering.

For details, see [Kernel Flags, Constants and Error Codes](#4.2).

### Kernel API Resolution Pipeline
```mermaid
graph TD
    BitmaskVal["NumericBitmask"] --> FlagResolver["KernelEnumLookup"]
    FlagResolver -->|Map| Arm64Flags["LinuxArm64Flags.ts"]
    FlagResolver -->|Map| X64Flags["LinuxX64Flags.ts"]
    Arm64Flags -->|KernelAPI| ConstMapping["KernelConstMapping"]
    X64Flags -->|KernelAPI| ConstMapping
    ConstMapping --> StringifiedOutput["ReadableStringFlags"]
```
Sources: `[src/kernelapi/LinuxArm64Flags.ts:1-246]`, `[src/kernelapi/LinuxX64Flags.ts:1-250]`, `[src/kernelapi/Types.ts:1-29]()`

Sources: `[src/kernelapi/LinuxArm64Flags.ts:1-246]`, `[src/kernelapi/LinuxX64Flags.ts:1-250]`, `[src/kernelapi/Types.ts:1-29]()`

---

## Generated Syscall Documentation (doc/)
Prebuilt reference data and documentation artifacts are stored within the `doc/` directory (such as `doc/syscalls_x64.js`, `doc/syscalls_linux_armv7a.js`, and `doc/syscalls_x64.json`). These files mirror or derive from the core `src/syscalls` tables, offering structured JSON and JavaScript exports that external documentation tools, dashboards, and IDE integrations utilize to inspect available system calls and their expected signatures.

For details, see [Generated Syscall Documentation (doc/)](#4.3).

Sources: `[src/syscalls/LinuxAarch64Syscalls.ts:1-15]()`

---

# Page: Syscall Signature Tables

# Syscall Signature Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kernelapi/LinuxX64Flags.ts](src/kernelapi/LinuxX64Flags.ts)
- [src/syscalls/LinuxAarch32Syscalls.ts](src/syscalls/LinuxAarch32Syscalls.ts)
- [src/syscalls/LinuxAarch64Syscalls.ts](src/syscalls/LinuxAarch64Syscalls.ts)
- [src/syscalls/LinuxX64Syscalls.ts](src/syscalls/LinuxX64Syscalls.ts)
- [src/syscalls/MacosAarch64Syscalls.ts](src/syscalls/MacosAarch64Syscalls.ts)
- [tsconfig.test.json](tsconfig.test.json)

</details>



## Purpose and Scope

This page documents the implementation and architecture of syscall signature tables located in `src/syscalls/*`. These modules provide declarative metadata for system calls across supported architectures (`aarch64`, `aarch32`, `x64`, and macOS). They map raw register values and system call numbers to structured, human-readable arguments, data types, flags, memory buffers, complex structures, and kernel error sets. 

The signature tables serve as the core dictionary used by architecture-specific interrupt agents to decode arguments on entry and format return values/errors on leave.

---

## Anatomy of a Syscall Signature Module

Each architecture-specific syscall file (e.g., `LinuxAarch64Syscalls.ts`, `LinuxAarch32Syscalls.ts`, `LinuxX64Syscalls.ts`, `MacosAarch64Syscalls.ts`) exports three primary constructs:
1. `IDSTRUCTS`: Internal structure definitions that are automatically parsed during syscall tracing [src/syscalls/LinuxAarch64Syscalls.ts:11-12]().
2. `A`: An argument template dictionary mapping symbolic identifiers (like `DFD`, `CONST_PATH`, `OFLAGS`) to `TypedData` descriptors [src/syscalls/LinuxAarch64Syscalls.ts:15-113]().
3. `RET`: A return value and error mapping dictionary grouping expected error sets (`E`) by category [src/syscalls/LinuxAarch64Syscalls.ts:117-123]().

### Diagram: Syscall Metadata Resolution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSyscall["System Call Number & Registers"]
        LogicalArg["Logical Argument (e.g. File Descriptor / Path)"]
        ErrorReturn["Kernel Error Code"]
    end

    subgraph "Code Entity Space"
        SyscallSigTable["src/syscalls/* SyscallSignature Tables"]
        ArgTemplates["TypedDataMap A Templates"]
        TypeEnums["T and L Enums src/common/Types.ts"]
        KernelFlags["KernelEnum X and E src/kernelapi/*"]
    end

    UserSyscall -->|Mapped By| SyscallSigTable
    LogicalArg -->|Uses| ArgTemplates
    ArgTemplates -->|References| TypeEnums
    ArgTemplates -->|Applies Flags| KernelFlags
    ErrorReturn -->|Matched Via| RET["RET Error Sets"]
    SyscallSigTable -->|Contains| RET
```
*Sources: [src/syscalls/LinuxAarch64Syscalls.ts:1-123](), [src/common/Types.ts:1-4](), [src/kernelapi/LinuxX64Flags.ts:1-10]()*

---

## Argument Templates (`A`) and Type Mapping

Argument templates are defined using `TypedData.from` (aliased as `_`) [src/syscalls/LinuxAarch64Syscalls.ts:2-8](). They combine primitive types (`T`), logical representation flags (`L`), formatting descriptors (`f`), and pointer/buffer characteristics (`c` for constant, `r` for reference index).

### Key Template Definitions

* **File Descriptors and Integers**:
  * `DFD`: `_({t: T.INT32, n:"dfd", l:L.DFD})` [src/syscalls/LinuxAarch64Syscalls.ts:16]()
  * `FD`: `_({t:T.UINT32, n:"fd", l:L.FD})` [src/syscalls/LinuxAarch64Syscalls.ts:19]()
  * `SOCKFD`: `_({t:T.UINT32, n:"sockfd", l:L.SOCKFD})` [src/syscalls/LinuxAarch64Syscalls.ts:21]()
* **Paths and Strings**:
  * `CONST_PATH`: `_({t:T.STRING, n:"path", l:L.PATH, c:true})` [src/syscalls/LinuxAarch64Syscalls.ts:25]()
  * `STR`: `_({t:T.STRING, n:"char*"})` [src/syscalls/LinuxAarch64Syscalls.ts:27]()
* **Memory Protection and Flags**:
  * `MPROT`: `_({t:T.INT32, n:"prot", l:L.FLAG, f:X.MPROT})` [src/syscalls/LinuxAarch64Syscalls.ts:50]()
  * `OFLAGS`: `_({t:T.UINT32, n:"flags", l:L.FLAG, f:X.O_MODE})` [src/syscalls/LinuxAarch64Syscalls.ts:65]()
* **Complex Data Structures (`L.DSTRUCT`)**:
  * `POLLFD`: `_({ t:T.INT32, n:"*pollfd", l:L.DSTRUCT, f:"pollfd" })` [src/syscalls/LinuxAarch64Syscalls.ts:74]()
  * `KERNEL_TIMESPEC`: `_({t:T.POINTER64, n:"*__kernel_timespec", l:L.DSTRUCT, f:"__kernel_timespec"})` [src/syscalls/LinuxAarch64Syscalls.ts:75]()
  * `IOVEC`: `_({t:T.POINTER64, n:"*iovec", l:L.DSTRUCT, f:"iovec", c:true})` [src/syscalls/LinuxAarch64Syscalls.ts:77]()

Post-initialization updates are applied where necessary, such as configuring signal masks with specific lengths and flag mappings:
```typescript
A.SIGMASK.update({ f:A.SIG, len:16 });
```
*(Cited from: [src/syscalls/LinuxAarch64Syscalls.ts:115]())*

### Sources: [src/syscalls/LinuxAarch64Syscalls.ts:1-116](), [src/syscalls/LinuxAarch32Syscalls.ts:1-118]()

---

## Return Error Sets (`RET`)

The `RET` mapping categorizes system call return behaviors and associates integer return codes with arrays of potential kernel error codes (`E` enums) imported from platform kernel API definitions.

### Common Error Set Categories

* `FAULT`: Maps `E.EFAULT` for pointer validation failures [src/syscalls/LinuxAarch64Syscalls.ts:118]().
* `INFO`: Maps non-blocking and permission errors like `E.EAGAIN`, `E.EINVAL`, and `E.EPERM` [src/syscalls/LinuxAarch64Syscalls.ts:119]().
* `ACCESS`: Includes file access errors such as `E.EACCES`, `E.ENOENT`, `E.ENOTDIR`, `E.ELOOP`, and `E.EROFS` [src/syscalls/LinuxAarch64Syscalls.ts:120]().
* `STAT`: Covers file metadata lookup errors like `E.EBADF`, `E.ENAMETOOLONG`, and `E.EOVERFLOW` [src/syscalls/LinuxAarch64Syscalls.ts:121]().

### Sources: [src/syscalls/LinuxAarch64Syscalls.ts:117-123](), [src/syscalls/LinuxAarch32Syscalls.ts:119-123]()

---

## Per-Architecture Tables and Platform Differences

Different hardware architectures and operating systems require distinct calling conventions, register layouts, and kernel constants while sharing common template structures.

### Diagram: Architecture Table Resolution Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        Agent["LinuxArm64InterruptorAgent src/agents/..."]
        A64Sys["LinuxAarch64Syscalls.ts"]
        A32Sys["LinuxAarch32Syscalls.ts"]
        X64Sys["LinuxX64Syscalls.ts"]
        MacSys["MacosAarch64Syscalls.ts"]
        ArmFlags["LinuxArm64Flags.js src/kernelapi/..."]
        X64Flags["LinuxX64Flags.js src/kernelapi/..."]
    end

    Agent -->|"Queries (Aarch64 Linux)"| A64Sys
    Agent -->|"Queries (Aarch32 Linux)"| A32Sys
    Agent -->|"Queries (x64 Linux)"| X64Sys
    Agent -->|"Queries (macOS ARM64)"| MacSys

    A64Sys -->|"Imports Constants"| ArmFlags
    A32Sys -->|"Imports EABI/OABI Variant Bases"| ArmFlags
    X64Sys -->|"Imports x64 Constants"| X64Flags
    MacSys -->|"Imports POSIX/BSD Flag Sets"| ArmFlags
```
*Sources: [src/syscalls/LinuxAarch32Syscalls.ts:1-12](), [src/syscalls/LinuxAarch64Syscalls.ts:1-7](), [src/syscalls/LinuxX64Syscalls.ts:1-10](), [src/syscalls/MacosAarch64Syscalls.ts:1-8]()*

### Table: Architecture Signature Module Comparison

| Architecture / OS | Module Path | Flag Source | Key Architectural Characteristics |
|-------------------|-------------|-------------|-----------------------------------|
| **Linux AArch64** | `src/syscalls/LinuxAarch64Syscalls.ts` | `LinuxArm64Flags.ts` | 64-bit registers (`x0`-`x7`), standard Linux syscall numbering, 64-bit pointer and structure unpacking. |
| **Linux AArch32** | `src/syscalls/LinuxAarch32Syscalls.ts` | `LinuxArm64Flags.ts` | Supports EABI and OABI variants (`ARCH_VARIANT_BASE`), register set `r0`-`r5`, 32/64-bit split arguments [src/syscalls/LinuxAarch32Syscalls.ts:9-12](). |
| **Linux x64** | `src/syscalls/LinuxX64Syscalls.ts` | `LinuxX64Flags.ts` | Uses `SYSCALL` instruction convention (`rax` for syscall number, `rdi`, `rsi`, `rdx`, `r10`, `r8`, `r9` for arguments), includes `SSIZE` and `FNAME` templates [src/syscalls/LinuxX64Syscalls.ts:33-35](). |
| **macOS (ARM64/x64)** | `src/syscalls/MacosAarch64Syscalls.ts` | `LinuxArm64Flags.ts` | Mach and BSD syscall handling, class-based syscall numbers incorporating class bits in the upper syscall bits. |

### Sources: [src/syscalls/LinuxAarch32Syscalls.ts:1-12](), [src/syscalls/LinuxAarch64Syscalls.ts:1-113](), [src/syscalls/LinuxX64Syscalls.ts:1-115](), [src/syscalls/MacosAarch64Syscalls.ts:1-113]()

---

# Page: Kernel Flags, Constants and Error Codes

# Kernel Flags, Constants and Error Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kernelapi/LinuxArm64Flags.ts](src/kernelapi/LinuxArm64Flags.ts)
- [src/kernelapi/LinuxX64Flags.ts](src/kernelapi/LinuxX64Flags.ts)
- [src/kernelapi/MacosArm64Flags.ts](src/kernelapi/MacosArm64Flags.ts)
- [src/kernelapi/MacosX64Flags.ts](src/kernelapi/MacosX64Flags.ts)
- [src/kernelapi/Types.ts](src/kernelapi/Types.ts)
- [src/syscalls/LinuxAarch64Syscalls.ts](src/syscalls/LinuxAarch64Syscalls.ts)

</details>



## Purpose and Scope
This page details the architecture and implementation of the kernel API modules located under `src/kernelapi/*` and their integration with syscall decoding (`src/syscalls/*`). Interruptor relies on per-platform flag definitions (`LinuxArm64Flags.ts`, `LinuxX64Flags.ts`, `MacosX64Flags.ts`, `MacosArm64Flags.ts`), core type definitions (`src/kernelapi/Types.ts`), and formatters to translate raw numeric syscall registers into readable `strace`-style string representations containing symbolic bitmasks, error codes, and structured arguments.

Sources: `[src/kernelapi/Types.ts:1-29]`, `[src/kernelapi/LinuxArm64Flags.ts:1-8]`

---

## 1. Per-Platform Flag Definitions and Structure

Each target platform provides a dedicated flag and constant definition file within `src/kernelapi/`. These files export dictionary collections conforming to `KernelEnum` and `KernelConstMapping` interfaces where keys represent standard kernel identifiers (e.g., file open flags `O_`, socket address families `AF_`, resource limits `RES`) and values are tuples containing the numeric constant and optional metadata.

```
+---------------------------------------------------------------+
|                      Per-Platform Flags                       |
|  (LinuxArm64Flags.ts, LinuxX64Flags.ts, MacosArm64Flags.ts)  |
+---------------------------------------------------------------+
       |                                   |
       v                                   v
+-------------------+             +---------------------+
| O_ (Open Flags)   |             | AF_ / PF_ (Sockets) |
+-------------------+             +---------------------+
       |                                   |
       +-----------------+-----------------+
                         v
         +-------------------------------+
         |       TypedData / Syscalls    |
         |  (Argument Decoding & Masks)  |
         +-------------------------------+
```

Diagram: Platform Flag Architecture Mapping
Sources: `[src/kernelapi/LinuxArm64Flags.ts:8-42]`, `[src/kernelapi/LinuxX64Flags.ts:9-43]`, `[src/kernelapi/MacosArm64Flags.ts:5-39]`

### Key Constant Categories
- **File Access & Modes (`O_`, `FMODE`)**: Defines file creation, status flags, and access modes (e.g., `O_RDONLY`, `O_CREAT`, `O_CLOEXEC`) `[src/kernelapi/LinuxArm64Flags.ts:14-42]()`.
- **Sockets & Address Families (`AF_`, `PF_`, `SOCK_`)**: Maps networking domains and socket types `[src/kernelapi/LinuxArm64Flags.ts:134-190]()`.
- **Resource Limits (`RES`)**: Defines process resource limits (`RLIMIT_NOFILE`, `RLIM_INFINITY`, etc.) `[src/kernelapi/LinuxArm64Flags.ts:77-96]()`.
- **Epoll & Multiplexing (`EPOLL_CTL`, `EPOLL_EV`)**: Maps epoll control operations and event bitmasks `[src/kernelapi/LinuxArm64Flags.ts:98-122]()`.

---

## 2. Kernel Enums and Constant Mapping Types

The TypeScript interfaces governing kernel constants are defined in `src/kernelapi/Types.ts`. They provide strict typing for raw numerical values and their string mappings.

```
+-------------------------------------------------------+
|                       KernelAPI                       |
+-------------------------------------------------------+
  |-- CONST: KernelConstMapping (Nested flag categories)
  |-- SYSC:  SyscallMapping      (Syscall definitions)
  |-- ERR:   ErrorCodeMapping    (Error number mappings)
```

Diagram: Kernel API Type Hierarchy
Sources: `[src/kernelapi/Types.ts:4-29]`

- `KernelConstant`: A tuple-like interface where index `0` represents the numeric constant value and index `1` optionally holds its string representation `[src/kernelapi/Types.ts:4-15]()`.
- `KernelEnum`: A dictionary mapping string keys to `KernelConstant` entries `[src/kernelapi/Types.ts:17-19]()`.
- `KernelConstMapping`: Supports nested flag groupings `[src/kernelapi/Types.ts:21-23]()`.
- `KernelAPI`: The aggregate contract combining constants (`CONST`), syscalls (`SYSC`), and error mappings (`ERR`) `[src/kernelapi/Types.ts:25-29]()`.

Sources: `[src/kernelapi/Types.ts:1-29]`

---

## 3. Integration with Syscall Signatures and Formatters

Platform-specific flag modules are imported directly by syscall signature definitions (such as `src/syscalls/LinuxAarch64Syscalls.ts`). Argument templates (`A`) bind individual syscall parameters to their corresponding formatters (`X`) and kernel enums using `TypedData.from` (`_`) helpers.

```
+---------------------------+       +-----------------------------+
|  LinuxArm64Flags.ts (DEF) | ----> | LinuxAarch64Syscalls.ts     |
|  - E (Error Codes)        |       | - A (Argument Templates)    |
|  - X (Formatters/Flags)   |       | - RET (Return Error Sets)   |
+---------------------------+       +-----------------------------+
                                                   |
                                                   v
                                    +-----------------------------+
                                    |         TypedData           |
                                    |  (Stringification / Output) |
                                    +-----------------------------+
```

Diagram: Syscall Flag Decoding Data Flow
Sources: `[src/syscalls/LinuxAarch64Syscalls.ts:1-8]`, `[src/syscalls/LinuxAarch64Syscalls.ts:36-66]`

When a syscall executes, the tracing engine decodes arguments using these templates, parsing bitmapped flags (e.g., `OFLAGS`, `MPROT`, `SIG`) into human-readable strings for `strace`-style output.

Sources: `[src/syscalls/LinuxAarch64Syscalls.ts:1-113]`

---

# Page: Generated Syscall Documentation (doc/)

# Generated Syscall Documentation (doc/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/syscalls_linux_armv7a.js](doc/syscalls_linux_armv7a.js)
- [doc/syscalls_x64.js](doc/syscalls_x64.js)
- [doc/syscalls_x64.json](doc/syscalls_x64.json)

</details>



## Purpose and Scope

The `doc/` directory contains generated reference data files—specifically `doc/syscalls_x64.js`, `doc/syscalls_linux_armv7a.js`, and `doc/syscalls_x64.json`—that catalog system call signatures, argument definitions, and return/error mappings for various target architectures [doc/syscalls_x64.js:1-99](), [doc/syscalls_linux_armv7a.js:1-145](), [doc/syscalls_x64.json:1-93](). These reference files bridge declarative syscall metadata with runtime parsing routines implemented under `src/syscalls/`, providing structured metadata utilized for documentation generation, static analysis, and signature verification.

Sources: [doc/syscalls_x64.js:1-99](), [doc/syscalls_linux_armv7a.js:1-145](), [doc/syscalls_x64.json:1-93]()

---

## Origin and Role of Reference Files

The files within `doc/` serve as canonical or semi-generated artifacts detailing kernel interface surfaces:
- **`doc/syscalls_x64.js`**: JavaScript source module containing array tuples that map x64 Linux system call numbers to symbolic names, argument templates (`A`), types (`T`), flags (`L`, `X`), and return descriptors (`RET`) [doc/syscalls_x64.js:1-99]().
- **`doc/syscalls_linux_armv7a.js`**: Equivalent array-based syscall definition catalog tailored for Linux AArch32/ARMv7 architectures [doc/syscalls_linux_armv7a.js:1-145]().
- **`doc/syscalls_x64.json`**: JSON-serialized representation of the x64 syscall table, formatted for consumption by external tooling, documentation generators, or cross-language utilities [doc/syscalls_x64.json:1-93]().

These files mirror or generate the underlying runtime tables consumed by architecture-specific agent classes during syscall entry and exit tracing.

Sources: [doc/syscalls_x64.js:1-99](), [doc/syscalls_linux_armv7a.js:1-145](), [doc/syscalls_x64.json:1-93]()

---

## Data Formats and Schema Structures

The reference entries adhere to strict tuple formats. In `doc/syscalls_x64.js`, each record is structured as an array:
```javascript
[id, name, syscall_number, [argument_definitions], return_descriptor]
```
For example, the `read` system call is defined as `[0,"read",0x00,[A.FD,A.OUTPUT_CHAR_BUFFER,A.COUNT],RET.read]` [doc/syscalls_x64.js:3](), while `mmap` incorporates complex flag mappings and type overrides `[9,"mmap",0x09,[A.START_ADDR,A.SIZE, A.MPROT, {t:T.INT32, n:"flags", l:L.FLAG, f:X.MAP}, {t:T.UINT32, n:"fd", l:L.MFD},A.OFFSET],RET.mmap]` [doc/syscalls_x64.js:12]().

The JSON counterpart (`doc/syscalls_x64.json`) flattens these arrays into fixed-width string arrays where each argument slot has an explicit string representation or placeholder (`"-"`) [doc/syscalls_x64.json:1-93]().

```mermaid
graph TD
    sub5["doc/syscalls_x64.js"] -->|Defines| sub6["TupleArray[ID, Name, HexNum, Args, Ret]"]
    sub6 -->|Maps Type| sub7["src/common/Types.ts:T"]
    sub6 -->|Maps Flag| sub8["src/common/Types.ts:L"]
    sub6 -->|Maps Arg Template| sub9["src/common/Types.ts:A"]
    
    sub10["doc/syscalls_x64.json"] -->|Serializes| sub11["FlatJSONRow[ID, Name, HexNum, Arg0..Arg5]"]

    style sub5 fill:#fff,stroke:#333,stroke-width:2px
    style sub10 fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Schema representation mapping `doc/` reference entries to core type system definitions.*

Sources: [doc/syscalls_x64.js:1-19](), [doc/syscalls_x64.json:1-20]()

---

## Relationship to `src/syscalls` Tables

The `doc/` reference schemas are tightly coupled with the runtime structures defined in `src/syscalls/`. When an agent processes a trap (such as `SYSCALL` on x64 or `SVC` on ARM), it references lookup tables derived from these definitions to parse CPU registers into typed arguments.

```mermaid
graph TD
    sub1["doc/syscalls_x64.js"] -->|SourceOfTruth| sub2["src/syscalls/x64.ts"]
    sub3["doc/syscalls_linux_armv7a.js"] -->|SourceOfTruth| sub4["src/syscalls/armv7a.ts"]
    
    sub2 -->|Populates| sub5["LinuxX64InterruptorAgent"]
    sub4 -->|Populates| sub6["LinuxAarch32InterruptorAgent"]
    
    sub5 -->|DecodesRegisters| sub7["RichCpuContext"]
    sub6 -->|DecodesRegisters| sub7

    style sub1 fill:#fff,stroke:#333,stroke-width:2px
    style sub2 fill:#fff,stroke:#333,stroke-width:2px
    style sub5 fill:#fff,stroke:#333,stroke-width:2px
    style sub7 fill:#fff,stroke:#333,stroke-width:2px
```
*Bridge Diagram: Linking generated documentation artifacts in `doc/` directly to runtime code entities like `LinuxX64InterruptorAgent` and `LinuxAarch32InterruptorAgent` via `src/syscalls/` tables.*

Sources: [doc/syscalls_x64.js:1-12](), [doc/syscalls_linux_armv7a.js:1-15]()

---

# Page: Build, Packaging and CI

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeDoc.yml](.github/workflows/codeDoc.yml)
- [Makefile](Makefile)
- [index.macos.arm64.ts](index.macos.arm64.ts)
- [package.json](package.json)

</details>



## Purpose and Scope
This page provides a high-level overview of the `interruptor` toolchain, including TypeScript compilation, Webpack bundling, Makefile automation workflows, and GitHub Actions CI/CD integrations. Detailed specifications, configuration files, and testing procedures are delegated to dedicated child pages.

Sources: [package.json:1-54](), [Makefile:1-15]()

---

## 5.1 Build Pipeline and Bundling

The build toolchain transforms TypeScript sources into production-ready JavaScript artifacts. Compilation is managed via `tsc` [package.json:14](), while packaging relies on architecture-specific Webpack configurations defined in package scripts [package.json:17-19]() and orchestrated through the `Makefile` [Makefile:9-15]().

```mermaid
graph TD
    A["Makefile"] --> B["compile: clean"]
    B --> C["npx tsc"]
    A --> D["pack: compile"]
    D --> E["webpack.android.arm64.config.js"]
    D --> F["webpack.android.x64.config.js"]
    A --> G["all: pack"]
    G --> H["dist directory"]

    sub: Toolchain Workflow
```
Sources: [package.json:13-20](), [Makefile:1-15]()

For comprehensive details on configuration files, bundler options, and distribution artifacts, see [Build Pipeline and Bundling](#5.1).

---

## 5.2 CI, Publishing and Docs Generation

Automation is anchored in GitHub Actions workflows. The continuous integration pipeline validates code correctness on every push [/.github/workflows/ci.yml:1-6]() by executing test suites [.github/workflows/ci.yml:7-16](), while auxiliary workflows trigger external documentation updates via repository dispatches [/.github/workflows/codeDoc.yml:1-17]().

```mermaid
graph TD
    A["Push to main branch"] --> B["ci.yml"]
    A --> C["codeDoc.yml"]
    B --> D["actions/setup-node@v3"]
    D --> E["npm install"]
    E --> F["npm run test"]
    C --> G["notify_codedoc"]
    G --> H["POST /repos/frenchyeti/interruptor-codedoc/dispatches"]

    sub: CI and Dispatch Workflows
```
Sources: [/.github/workflows/ci.yml:1-16](), [/.github/workflows/codeDoc.yml:1-17]()

For detailed documentation on release pipelines, publishing scripts, and metadata configurations, see [CI, Publishing and Docs Generation](#5.2).

---

## 5.3 Testing

Testing is driven by `mocha` and `ts-node` [package.json:15](), validating core factory behaviors, architecture-specific overrides, and mock syscall scenarios across supported platforms.

For details on test suite organization, environment setup, and execution strategies, see [Testing](#5.3).

---

# Page: Build Pipeline and Bundling

# Build Pipeline and Bundling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mocharc.json](.mocharc.json)
- [index.macos.arm64.ts](index.macos.arm64.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [terser.json](terser.json)
- [test/InterruptorFactory.linux.aarch32.ts](test/InterruptorFactory.linux.aarch32.ts)
- [tsconfig.json](tsconfig.json)
- [webpack.android.aarch32.config.js](webpack.android.aarch32.config.js)
- [webpack.android.arm64.config.js](webpack.android.arm64.config.js)
- [webpack.android.x64.config.js](webpack.android.x64.config.js)

</details>



## Purpose and Scope
This section details the build pipeline, compilation settings, bundling strategies, packaging scripts, and distribution artifacts of the Interruptor project. It covers TypeScript compilation via `tsconfig.json`, task execution through `package.json` scripts, architecture-specific Webpack configurations for Android/Linux targets, and minification policies defined in `terser.json`.

Sources: `[package.json:1-54]()`, `[tsconfig.json:1-32]`, `[webpack.android.arm64.config.js:1-24]()`, `[terser.json:1-15]()`

---

## TypeScript Compilation Configuration (`tsconfig.json`)
The TypeScript compiler configuration controls the transpilation of all core and architecture-specific source files located under `src/`. 

Key compilation parameters include:
- **`target` / `lib`**: Set to `es2017` to support modern JavaScript features available in Frida's JS engine (`[tsconfig.json:3-4]()`).
- **`module`**: Configured as `ES2020` for ECMAScript module syntax handling (`[tsconfig.json:5]()`).
- **`declaration`**: Enabled (`true`) to generate corresponding `.d.ts` declaration files for consumers (`[tsconfig.json:6]()`).
- **`outDir`**: Set to `.` to place compiled outputs alongside or within the target structure (`[tsconfig.json:7]()`).
- **`removeComments`**: Enabled (`true`) to strip comments during compilation (`[tsconfig.json:8]()`).
- **`exclude`**: Explicitly excludes `node_modules`, test files (`**/*.spec.ts`, `./test/`), and distribution folders (`./dist/`) (`[tsconfig.json:26-31]()`).

Sources: `[tsconfig.json:1-32]()`

---

## Package Scripts and Build Commands (`package.json`)
Build operations, testing, and packaging targets are orchestrated via npm scripts defined in `package.json`:

- `build`: Invokes the TypeScript compiler (`npx tsc`) to transpile the codebase (`[package.json:14]()`).
- `test`: Runs the test suite via `mocha` using `ts-node/register` (`[package.json:15]()`).
- `clean`: Removes generated JavaScript and declaration files under `src/` (`[package.json:16]()`).
- `pack-x64`: Bundles the x64 Linux/Android target using Webpack (`[package.json:17]()`).
- `pack-arm64`: Bundles the ARM64 Linux/Android target using Webpack (`[package.json:18]()`).
- `pack-aarch32`: Bundles the AArch32 Linux/Android target using Webpack (`[package.json:19]()`).

Sources: `[package.json:1-54]()`

---

## Architecture-Specific Webpack Bundling Configurations
To deploy Interruptor agents into target environments (such as Android applications via Frida), architecture-specific Webpack configurations bundle the entry points into standalone CommonJS-compatible minified files. If the environment variable `DXC_DIST` is set, artifacts are directed to the `dist` directory; otherwise, they are output to the root directory.

### ARM64 Configuration (`webpack.android.arm64.config.js`)
- **Entry**: `./index.linux.arm64.js` (`[webpack.android.arm64.config.js:7]()`)
- **Output Filename**: `android-arm64-strace.min.js` (`[webpack.android.arm64.config.js:13]()`)
- **Library Type**: `commonjs` (`[webpack.android.arm64.config.js:16]()`)
- **Experiments**: `outputModule: true` (`[webpack.android.arm64.config.js:20]()`)

Sources: `[webpack.android.arm64.config.js:1-24]()`

### AArch32 Configuration (`webpack.android.aarch32.config.js`)
- **Entry**: `./index.linux.aarch32.js` (`[webpack.android.aarch32.config.js:8]()`)
- **Output Filename**: `android-aarch32-strace.min.js` (`[webpack.android.aarch32.config.js:14]()`)
- **Library Type**: `commonjs` (`[webpack.android.aarch32.config.js:17]()`)

Sources: `[webpack.android.aarch32.config.js:1-24]()`

### x64 Configuration (`webpack.android.x64.config.js`)
- **Entry**: `./index.linux.x64.js` (`[webpack.android.x64.config.js:8]()`)
- **Output Filename**: `android-x64-strace.min.js` (`[webpack.android.x64.config.js:14]()`)
- **Library Type**: `commonjs` (`[webpack.android.x64.config.js:17]()`)

Sources: `[webpack.android.x64.config.js:1-24]()`

---

## Minification and Optimization (`terser.json`)
The `terser.json` file configures code compression and mangling options for production bundle generation:
- **`compress`**: Enables default compression rules while preserving dead code (`dead_code: false`) to ensure diagnostic branches remain intact (`[terser.json:2-5]()`).
- **`sourceMap`**: Configures inline source map generation (`[terser.json:6-8]()`).
- **`mangle`**: Disables module-level symbol mangling (`[terser.json:9-11]()`).
- **`ecma`**: Targets ECMAScript 2016 syntax (`[terser.json:14]()`).

Sources: `[terser.json:1-15]()`

---

## Build Pipeline Architecture

```mermaid
graph TD
    TS["src/**/*.ts"] -->|npx tsc| TSC["tsconfig.json"]
    TSC --> JS["Compiled JS & Declarations"]
    
    subgraph "Webpack Bundling"
        E1["index.linux.arm64.js"] -->|webpack.android.arm64.config.js| W1["android-arm64-strace.min.js"]
        E2["index.linux.aarch32.js"] -->|webpack.android.aarch32.config.js| W2["android-aarch32-strace.min.js"]
        E3["index.linux.x64.js"] -->|webpack.android.x64.config.js| W3["android-x64-strace.min.js"]
    end

    JS --> E1
    JS --> E2
    JS --> E3
    
    W1 --> OUT["Output / dist (DXC_DIST)"]
    W2 --> OUT
    W3 --> OUT
```
*Figure 1: Build Pipeline Flow from TypeScript Sources to Minified Bundles.*

Sources: `[package.json:13-20]()`, `[tsconfig.json:1-32]()`, `[webpack.android.arm64.config.js:1-24]()`, `[webpack.android.aarch32.config.js:1-24]()`, `[webpack.android.x64.config.js:1-24]()`

---

## Bundling Entity Mapping

```mermaid
graph LR
    PJ["package.json"] -->|npm run pack-arm64| WCFG_A["webpack.android.arm64.config.js"]
    PJ -->|npm run pack-aarch32| WCFG_B["webpack.android.aarch32.config.js"]
    PJ -->|npm run pack-x64| WCFG_C["webpack.android.x64.config.js"]

    WCFG_A -->|Output| ART_A["android-arm64-strace.min.js"]
    WCFG_B -->|Output| ART_B["android-aarch32-strace.min.js"]
    WCFG_C -->|Output| ART_C["android-x64-strace.min.js"]

    TER["terser.json"] -.->|Compression Rules| WCFG_A
    TER -.->|Compression Rules| WCFG_B
    TER -.->|Compression Rules| WCFG_C
```
*Figure 2: Relationship Between npm Scripts, Webpack Configurations, and Terser Rules.*

Sources: `[package.json:17-19]()`, `[webpack.android.arm64.config.js:13]()`, `[webpack.android.aarch32.config.js:14]()`, `[webpack.android.x64.config.js:14]()`, `[terser.json:1-15]()`

---

# Page: CI, Publishing and Docs Generation

# CI, Publishing and Docs Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeDoc.yml](.github/workflows/codeDoc.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/android/simple_strace.ts](examples/android/simple_strace.ts)
- [typedoc.json](typedoc.json)

</details>



## Purpose and Scope

This page details the continuous integration (CI) workflows, publishing pipelines, documentation generation infrastructure, and licensing policies governing the `interruptor` repository. It covers the GitHub Actions workflows responsible for automated testing (`ci.yml`), npm registry publishing (`publish.yml`), and remote documentation dispatch (`codeDoc.yml`), alongside TypeDoc configuration and project licensing.

Sources: [.github/workflows/ci.yml:1-16](), [.github/workflows/publish.yml:1-22](), [.github/workflows/codeDoc.yml:1-17](), [typedoc.json:1-10](), [LICENSE:1-20]()

---

## Continuous Integration Workflow (`ci.yml`)

The continuous integration pipeline is defined in `.github/workflows/ci.yml` and executes automatically whenever commits are pushed to the `main` branch. 

The workflow runs on an `ubuntu-latest` runner and performs the following operational steps:
1. Checks out the repository code using `actions/checkout@v3` [.github/workflows/ci.yml:11-11]().
2. Sets up Node.js version 16 using `actions/setup-node@v3` [.github/workflows/ci.yml:12-14]().
3. Installs project dependencies via `npm install` [.github/workflows/ci.yml:15-15]().
4. Executes the test suite via `npm run test` [.github/workflows/ci.yml:16-16]().

```mermaid
graph TD
    A["PushToMainBranch"] -->|Trigger| B["GitHubActionsCI"]
    B -->|Step 1| C["actions/checkout@v3"]
    B -->|Step 2| D["actions/setup-node@v3 (Node 16)"]
    D -->|Step 3| E["npm install"]
    E -->|Step 4| F["npm run test"]
    
    sub: "Workflow Entities"
    classDef default stroke:#000,fill:#fff;
    
    Sources: [.github/workflows/ci.yml:1-16]()
```

Sources: [.github/workflows/ci.yml:1-16]()

---

## NPM Publishing Workflow (`publish.yml`)

Releasing packages to the npm registry is handled by `.github/workflows/publish.yml`. Unlike the CI pipeline, this workflow is manually triggered via GitHub's `workflow_dispatch` event [.github/workflows/publish.yml:1-2]().

### Security and Permissions
The job runs with restricted permissions (`contents: read`, `packages: write`) [.github/workflows/publish.yml:7-9]() and injects a secret authentication token (`NPM_TOKEN_FOR_GH`) into a dynamically generated local `.npmrc` configuration file pointing to `registry.npmjs.org` [.github/workflows/publish.yml:16-18]().

### Build and Publish Steps
1. Checkout and Node.js setup (Node version 16) [.github/workflows/publish.yml:11-14]().
2. Dependency installation (`npm install`) [.github/workflows/publish.yml:15-15]().
3. Authentication configuration writing [.github/workflows/publish.yml:16-18]().
4. TypeScript compilation via `npx tsc` [.github/workflows/publish.yml:19-19]().
5. Publishing to npm with public access using `npm publish --access public` [.github/workflows/publish.yml:20-22]().

```mermaid
graph TD
    A["workflow_dispatch"] -->|Trigger| B["publish.yml Job"]
    B -->|Setup| C["actions/checkout@v2"]
    C -->|Setup| D["actions/setup-node@v2"]
    D -->|Install| E["npm install"]
    E -->|Configure| F["Write .npmrc token"]
    F -->|Compile| G["npx tsc"]
    G -->|Publish| H["npm publish --access public"]

    Sources: [.github/workflows/publish.yml:1-22]()
```

Sources: [.github/workflows/publish.yml:1-22]()

---

## Documentation Generation and Repository Dispatch (`codeDoc.yml`, `typedoc.json`)

API documentation is generated using TypeDoc based on the configuration defined in `typedoc.json`. 

### TypeDoc Configuration
The `typedoc.json` file specifies multiple platform-specific entry points to ensure all target architectures are reflected in the generated output, targeting the `./doc` output directory:
- `./index.ts` [typedoc.json:4-4]()
- `./index.linux.arm64.ts` [typedoc.json:5-5]()
- `./index.linux.aarch32.ts` [typedoc.json:6-6]()
- `./index.linux.x64.ts` [typedoc.json:7-7]()
- Output path: `doc` [typedoc.json:9-9]()

### Repository Dispatch (`codeDoc.yml`)
To keep external documentation portals synchronized, the `.github/workflows/codeDoc.yml` workflow triggers on every push to `main` [.github/workflows/codeDoc.yml:1-5](). It issues an authenticated HTTP POST request to the GitHub API, sending a repository dispatch signal to the `frenchyeti/interruptor-codedoc` repository [.github/workflows/codeDoc.yml:11-17]() with `event_type: "build-doc"` [.github/workflows/codeDoc.yml:17-17]().

```mermaid
graph TD
    A["PushToMain"] -->|Trigger| B["notify_codedoc"]
    B -->|Curl POST| C["https://api.github.com/repos/frenchyeti/interruptor-codedoc/dispatches"]
    C -->|Payload| D["event_type: build-doc"]
    
    E["typedoc.json"] -->|Configures EntryPoints| F["index.ts & index.linux.*.ts"]
    F -->|Generates| G["doc/ output directory"]

    Sources: [.github/workflows/codeDoc.yml:1-17](), [typedoc.json:1-10]()
```

Sources: [.github/workflows/codeDoc.yml:1-17](), [typedoc.json:1-10]()

---

## Build System Integration (`Makefile`)

Local build orchestration is driven by the `Makefile`, which coordinates target cleaning, TypeScript compilation, and webpack bundling.

- `clean`: Removes the `./dist` directory [Makefile:3-4]().
- `compile`: Cleans and runs `npx tsc` [Makefile:6-7]().
- `pack`: Compiles and packages bundles for ARM64 and x64 architectures via webpack configurations [Makefile:9-12]().
- `all`: Executes `pack`, creates `./dist`, and copies minified strace artifacts [Makefile:13-15]().

Sources: [Makefile:1-15]()

---

## Licensing and Compliance (`LICENSE`)

The codebase is distributed under the terms of the GNU General Public License Version 3 (GPLv3) [LICENSE:1-2](), ensuring that derivative works remain free software.

Sources: [LICENSE:1-2]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mocharc.json](.mocharc.json)
- [.npmignore](.npmignore)
- [package-lock.json](package-lock.json)
- [src/syscalls/LinuxAarch32Syscalls.ts](src/syscalls/LinuxAarch32Syscalls.ts)
- [test/InterruptorFactory.linux.arm64.ts](test/InterruptorFactory.linux.arm64.ts)
- [test/simple_strace_aarch32.js](test/simple_strace_aarch32.js)
- [test/simple_strace_aarch64.js](test/simple_strace_aarch64.js)
- [tsconfig.test.json](tsconfig.test.json)

</details>



## Purpose and Scope
This page details the testing infrastructure and test suite architecture of the `interruptor` codebase. It covers the Mocha and `ts-node` configuration (`.mocharc.json`, `tsconfig.test.json`), unit testing implementations for architecture-specific factories (such as `LinuxArm64InterruptorFactory`), and sample integration scripts designed for verification under `test/`.

Sources: [.mocharc.json:1-3](), [tsconfig.test.json:1-32](), [test/InterruptorFactory.linux.arm64.ts:1-51]()

---

## Testing Framework & Toolchain Configuration

The test environment relies on Mocha executing TypeScript code directly via `ts-node` using ESM module loaders. 

### Mocha Runner Configuration
Mocha is configured via `.mocharc.json`, which specifies the ECMAScript module loader to seamlessly transpile and execute TypeScript source files during test runs:
- `loader`: Set to `ts-node/esm` to support native ES module resolution alongside `ts-node`.

Sources: [.mocharc.json:1-3]()

### TypeScript Test Compilation Settings
The `tsconfig.test.json` file defines compilation options optimized for running tests against the source tree:
- `target`: `es2017`
- `module`: `ES2020`
- `typeRoots` and `types`: Includes Node, Frida-Gum, Chai, and Mocha typings (`node`, `frida-gum`, `chai`, `mocha`).
- `include`: Covers `src/**/*.ts` and root TypeScript files.
- `exclude`: Explicitly excludes `node_modules`, `**/*.spec.ts`, `./test/`, and `./dist/`.

Sources: [tsconfig.test.json:1-32]()

---

## Unit Testing Factories (`InterruptorFactory`)

Unit tests validate architecture-specific factories and their internal components, such as built-in utility bundles and Kernel API constant maps.

### Linux AArch64 Factory Test Suite
The file `test/InterruptorFactory.linux.arm64.ts` validates `LinuxArm64InterruptorFactory`. It evaluates:
1. **Default Factory Options**: Verifies that `factory.getOptions()` returns `null` initially.
2. **Built-in Utilities**: Asserts that `factory.utils()` returns an object populated with utility functions including `toByteArray`, `toScanPattern`, and `printBackTrace`.
3. **Kernel API Constants**: Asserts that `factory.KAPI.ERR` contains error codes (`EPERM`, `ENOENT`, `ESRCH`, `EINTR`, `EIO`) with their corresponding numeric values and covers more than 120 error codes.

Sources: [test/InterruptorFactory.linux.arm64.ts:1-51]()

```mermaid
graph TD
    subgraph "Test Execution Space"
        MochaRun["mocha"] --> ConfigLoad[".mocharc.json"]
        ConfigLoad --> TsNode["ts-node/esm"]
        TsNode --> TestFile["test/InterruptorFactory.linux.arm64.ts"]
    end

    subgraph "Code Entity Space"
        TestFile --> FactoryClass["LinuxArm64InterruptorFactory"]
        FactoryClass --> GetOpts["getOptions()"]
        FactoryClass --> UtilsFn["utils()"]
        FactoryClass --> KapiErr["KAPI.ERR"]
    end

    Sources: [.mocharc.json:1-3](), [tsconfig.test.json:1-32](), [test/InterruptorFactory.linux.arm64.ts:1-51]()
```

---

## Sample Strace Integration Scripts

The `test/` directory contains sample JavaScript integration scripts that consume prebuilt bundles from `dist/` to verify target behavior under real or simulated tracing conditions.

### AArch64 Simple Strace Sample
`test/simple_strace_aarch64.js` demonstrates loading the compiled AArch64 Android bundle, extracting the `LinuxArm64()` target interface, and initiating an agent tracer with thread following and syscall filtering:
- Requires `../dist/android-aarch64-strace.min.js`.
- Configures `newAgentTracer()` with `followThread: true` and an exclusion pattern filtering out `clock_gettime`.
- Invokes `.start()` to execute the tracer.

Sources: [test/simple_strace_aarch64.js:1-12]()

### AArch32 Simple Strace Sample
`test/simple_strace_aarch32.js` follows a similar pattern for 32-bit ARM targets:
- Requires `../dist/android-aarch32-strace.min.js`.
- Configures `newAgentTracer()` with `followThread: false` and an exclusion pattern for `clock_gettime`.
- Invokes `.start()`.

Sources: [test/simple_strace_aarch32.js:1-12]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        SampleScript["SampleStraceScript"] --> TargetModule["AndroidAarch64OrAarch32Dist"]
        TargetModule --> TracerEngine["AgentTracer"]
    end

    subgraph "Code Entity Space"
        SampleScript --> RequireDist["require(dist/android-*.min.js)"]
        TargetModule --> TargetLinux["target.LinuxArm64() / LinuxAarch32()"]
        TracerEngine --> NewAgentTracer["newAgentTracer()"]
        NewAgentTracer --> StartTracer["start()"]
    end

    Sources: [test/simple_strace_aarch64.js:1-12](), [test/simple_strace_aarch32.js:1-12]()
```

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)
- [examples/android/simple_strace.ts](examples/android/simple_strace.ts)
- [src/arch/LinuxArm64InterruptorAgent.ts](src/arch/LinuxArm64InterruptorAgent.ts)
- [src/common/DebugUtils.ts](src/common/DebugUtils.ts)
- [src/common/InterruptorAgent.ts](src/common/InterruptorAgent.ts)
- [src/common/Types.ts](src/common/Types.ts)
- [src/kernelapi/LinuxArm64Flags.ts](src/kernelapi/LinuxArm64Flags.ts)
- [src/kernelapi/Types.ts](src/kernelapi/Types.ts)

</details>



## Purpose and Scope
This section provides precise technical definitions for codebase-specific terms, architectural components, internal structures, enums, and configuration flags used across the Interruptor library. Every entry includes direct file pointers and code entity references to facilitate navigation through the codebase at https://github.com/FrenchYeti/interruptor.

---

## Terminology Definitions

### AGENTS Registry
A centralized registry or map tracking instantiated tracing agents across the process lifecycle. It ensures that thread-following mechanisms and hook configurations correctly reference active agent contexts.
- **Sources:** `README.md:35-38` [README.md:35-38](), `src/common/InterruptorAgent.ts:167-175` [src/common/InterruptorAgent.ts:167-175]()

### CC (Calling Convention)
An object implementing the `SyscallCallingConvention` interface that specifies architecture-specific register assignments for executing system calls, such as the opcode mnemonic, syscall number register (`NR`), return value register (`RET`), argument registers (`ARG0` through `ARG5`), and program counter (`PC`).
- **File Pointers:** `src/common/Types.ts:10-90` [src/common/Types.ts:10-90](), `src/arch/LinuxArm64InterruptorAgent.ts:55-66` [src/arch/LinuxArm64InterruptorAgent.ts:55-66]()
- **Sources:** `src/common/Types.ts:10-90` [src/common/Types.ts:10-90](), `src/arch/LinuxArm64InterruptorAgent.ts:55-66` [src/arch/LinuxArm64InterruptorAgent.ts:55-66]()

### dxc (Dexcalibur Output Flavor)
The default output formatting flavor (`FLAVOR_DXC`) used by `InterruptorAgent` to structure trace logs with internal metadata, module offsets, thread coloring, and structured arguments.
- **File Pointers:** `src/common/InterruptorAgent.ts:133-136` [src/common/InterruptorAgent.ts:133-136](), `src/common/InterruptorAgent.ts:172` [src/common/InterruptorAgent.ts:172]()
- **Sources:** `src/common/InterruptorAgent.ts:133-136` [src/common/InterruptorAgent.ts:133-136](), `src/common/InterruptorAgent.ts:172` [src/common/InterruptorAgent.ts:172]()

### drcov (DynamoRIO Coverage)
A coverage data generation utility implemented by `CoverageAgent` that records basic-block execution via Frida Stalker compile events, maps them to loaded modules, and serializes the output into drcov-compatible files.
- **File Pointers:** `src/utilities/Coverage.ts:1-1` [src/utilities/Coverage.ts:1-1](), `src/common/InterruptorAgent.ts:197` [src/common/InterruptorAgent.ts:197]()
- **Sources:** `src/utilities/Coverage.ts:1-1` [src/utilities/Coverage.ts:1-1](), `src/common/InterruptorAgent.ts:197` [src/common/InterruptorAgent.ts:197]()

### Factory
An abstract or concrete class pattern (such as `AbstractInterruptorFactory` and its subclasses) responsible for instantiating architecture-specific tracing agents (`LinuxArm64InterruptorAgent`, `LinuxX64InterruptorAgent`, etc.) with properly cloned configurations.
- **File Pointers:** `README.md:35-38` [README.md:35-38](), `src/common/InterruptorAgent.ts:167-175` [src/common/InterruptorAgent.ts:167-175]()
- **Sources:** `README.md:35-38` [README.md:35-38](), `src/common/InterruptorAgent.ts:167-175` [src/common/InterruptorAgent.ts:17-175]()

### FD Lookup
A built-in resolution mechanism that inspects file descriptors during system call execution (such as `openat` or `write`) to retrieve and print their underlying filesystem paths.
- **File Pointers:** `README.md:22` [README.md:22]()
- **Sources:** `README.md:22` [README.md:22]()

### Flavor
A configuration setting (`output.flavor`) that determines whether log messages follow the `dxc` structure or emulate standard `strace` output formatting.
- **File Pointers:** `src/common/InterruptorAgent.ts:133-136` [src/common/InterruptorAgent.ts:133-136]()
- **Sources:** `src/common/InterruptorAgent.ts:133-136` [src/common/InterruptorAgent.ts:133-136]()

### HVC (Hypervisor Call)
An instruction and interception hook type used on ARM64 architectures for hypervisor-level exceptions (`hvc` instruction), managed via `onHypervisorCall`.
- **File Pointers:** `src/arch/LinuxArm64InterruptorAgent.ts:110-112` [src/arch/LinuxArm64InterruptorAgent.ts:110-112](), `src/arch/LinuxArm64InterruptorAgent.ts:135-140` [src/arch/LinuxArm64InterruptorAgent.ts:135-140]()
- **Sources:** `src/arch/LinuxArm64InterruptorAgent.ts:110-112` [src/arch/LinuxArm64InterruptorAgent.ts:110-112](), `src/arch/LinuxArm64InterruptorAgent.ts:135-140` [src/arch/LinuxArm64InterruptorAgent.ts:135-140]()

### KAPI (Kernel API Data Object)
An aggregation object containing kernel constants (`CONST`), system call mapping definitions (`SYSC`), and error code dictionaries (`ERR`) used for argument decoding and formatting.
- **File Pointers:** `src/kernelapi/Types.ts:25-29` [src/kernelapi/Types.ts:25-29](), `src/arch/LinuxArm64InterruptorAgent.ts:46-50` [src/arch/LinuxArm64InterruptorAgent.ts:46-50]()
- **Sources:** `src/kernelapi/Types.ts:25-29` [src/kernelapi/Types.ts:25-29](), `src/arch/LinuxArm64InterruptorAgent.ts:46-50` [src/arch/LinuxArm64InterruptorAgent.ts:46-50]()

### L Enum (Layout / Semantic Hints)
An enumeration defining semantic argument types (such as `PATH`, `FD`, `FLAG`, `VADDR`, `MPROT`) used by parser routines to decode raw register values into human-readable representations.
- **File Pointers:** `src/common/Types.ts:228-271` [src/common/Types.ts:228-271]()
- **Sources:** `src/common/Types.ts:228-271` [src/common/Types.ts:228-271]()

### Linker64 / do_dlopen
The dynamic linker module (`linker64`) and its internal symbol (`do_dlopen`) hooked by `startOnLoad` to defer tracing activation until target shared libraries are fully loaded into memory.
- **File Pointers:** `src/arch/LinuxArm64InterruptorAgent.ts:184-204` [src/arch/LinuxArm64InterruptorAgent.ts:184-204]()
- **Sources:** `src/arch/LinuxArm64InterruptorAgent.ts:184-204` [src/arch/LinuxArm64InterruptorAgent.ts:184-204]()

### RichCpuContext
 an extension of Frida's CPU context interfaces that includes extra debugging metadata, log strings, and custom Dexcalibur fields (`dxc`, `dxcOpts`, `dxcRet`).
- **File Pointers:** `src/common/Types.ts:126-131` [src/common/Types.ts:126-131](), `src/arch/LinuxArm64InterruptorAgent.ts:25-27` [src/arch/LinuxArm64InterruptorAgent.ts:25-27]()
- **Sources:** `src/common/Types.ts:126-131` [src/common/Types.ts:126-131](), `src/arch/LinuxArm64InterruptorAgent.ts:25-27` [src/arch/LinuxArm64InterruptorAgent.ts:25-27]()

### Scope Policy F (Filtering Enum)
An enumeration (`F`) and associated helper functions (`DebugUtils.getPolicyName`) governing how inclusion and exclusion filters are evaluated (`EXCLUDE_ANY`, `INCLUDE_ANY`, `FILTER`).
- **File Pointers:** `src/common/Types.ts:215-219` [src/common/Types.ts:215-219](), `src/common/DebugUtils.ts:7-21` [src/common/DebugUtils.ts:7-21]()
- **Sources:** `src/common/Types.ts:215-219` [src/common/Types.ts:215-219](), `src/common/DebugUtils.ts:7-21` [src/common/DebugUtils.ts:7-21]()

### Stalker
Frida's code tracing engine utilized by `InterruptorAgent` to follow threads, intercept basic blocks, and instrument execution flows across system call boundaries.
- **File Pointers:** `README.md:7` [README.md:7](), `src/common/InterruptorAgent.ts:1-210` [src/common/InterruptorAgent.ts:1-210]()
- **Sources:** `README.md:7` [README.md:7](), `src/common/InterruptorAgent.ts:1-210` [src/common/InterruptorAgent.ts:1-210]()

### Standalone Tracer vs. Agent Tracer
- **Agent Tracer:** Created via `newAgentTracer()` on an interruptor instance, running within an agent context with full configuration support.
- **Standalone Tracer:** Direct script execution modes or precompiled bundles used for quick attachment.
- **File Pointers:** `README.md:35-38` [README.md:35-38](), `src/common/InterruptorAgent.ts:167-175` [src/common/InterruptorAgent.ts:167-175]()
- **Sources:** `README.md:35-38` [README.md:35-38](), `src/common/InterruptorAgent.ts:167-175` [src/common/InterruptorAgent.ts:167-175]()

### SVC (Supervisor Call)
The standard instruction and interception mechanism on ARM64/AArch64 (`svc`) used to invoke kernel system calls, configured via `onSupervisorCall`.
- **File Pointers:** `src/arch/LinuxArm64InterruptorAgent.ts:37-43` [src/arch/LinuxArm64InterruptorAgent.ts:37-43](), `src/arch/LinuxArm64InterruptorAgent.ts:126-133` [src/arch/LinuxArm64InterruptorAgent.ts:126-133]()
- **Sources:** `src/arch/LinuxArm64InterruptorAgent.ts:37-43` [src/arch/LinuxArm64InterruptorAgent.ts:37-43](), `src/arch/LinuxArm64InterruptorAgent.ts:126-133` [src/arch/LinuxArm64InterruptorAgent.ts:126-133]()

### SYSC_MAP_NAME
A lookup dictionary mapping system call string names to their corresponding signature arrays (containing syscall numbers, names, and parameter lists).
- **File Pointers:** `src/arch/LinuxArm64InterruptorAgent.ts:38` [src/arch/LinuxArm64InterruptorAgent.ts:38](), `src/arch/LinuxArm64InterruptorAgent.ts:41` [src/arch/LinuxArm64InterruptorAgent.ts:41]()
- **Sources:** `src/arch/LinuxArm64InterruptorAgent.ts:38` [src/arch/LinuxArm64InterruptorAgent.ts:38](), `src/arch/LinuxArm64InterruptorAgent.ts:41` [src/arch/LinuxArm64InterruptorAgent.ts:41]()

### SWI (Software Interrupt)
The supervisor call instruction used on legacy ARMv7 / AArch32 architectures, mapped through `SyscallCallingConvention.OP`.
- **File Pointers:** `src/common/Types.ts:10-17` [src/common/Types.ts:10-17]()
- **Sources:** `src/common/Types.ts:10-17` [src/common/Types.ts:10-17]()

### T Enum (Primitive Types)
An enumeration defining basic data types (such as `INT32`, `UINT32`, `LONG`, `STRING`, `STRUCT`) used when parsing raw memory buffers and syscall parameters.
- **File Pointers:** `src/common/Types.ts:279-294` [src/common/Types.ts:279-294]()
- **Sources:** `src/common/Types.ts:279-294` [src/common/Types.ts:279-294]()

### TypedData
A utility class used for reading, writing, and formatting typed data buffers in memory according to `T` enum specifications.
- **File Pointers:** `src/arch/LinuxArm64InterruptorAgent.ts:13` [src/arch/LinuxArm64InterruptorAgent.ts:13]()
- **Sources:** `src/arch/LinuxArm64InterruptorAgent.ts:13` [src/arch/LinuxArm64InterruptorAgent.ts:13]()

---

## Architecture Mapping Diagrams

### Diagram 1: Core Architecture Entities Mapping
```mermaid
graph TD
    NL_Agent[""Agent Tracer""] --> Code_Agent[""InterruptorAgent""]
    NL_CC[""Calling Convention""] --> Code_CC[""SyscallCallingConvention""]
    NL_KAPI[""Kernel API Object""] --> Code_KAPI[""KernelAPI""]
    NL_Coverage[""Coverage Generation""] --> Code_Cov[""CoverageAgent""]

    classDef default stroke:#000,fill:none;
```
**Sources:** `src/common/InterruptorAgent.ts:167-175` [src/common/InterruptorAgent.ts:167-175](), `src/common/Types.ts:10-90` [src/common/Types.ts:10-90](), `src/kernelapi/Types.ts:25-29` [src/kernelapi/Types.ts:25-29](), `src/utilities/Coverage.ts:1-1` [src/utilities/Coverage.ts:1-1]()

### Diagram 2: Runtime Initialization Mapping (`startOnLoad`)
```mermaid
graph TD
    NL_StartOnLoad[""Deferred Startup""] --> Code_SOL[""LinuxArm64InterruptorAgent.startOnLoad()""]
    NL_Linker[""Dynamic Linker""] --> Code_Linker[""Process.findModuleByName('linker64')""]
    NL_Dlopen[""Library Loading Hook""] --> Code_Dlopen[""do_dlopen Symbol""]
    NL_Engine[""Tracing Engine""] --> Code_Stalker[""Stalker""]

    Code_SOL --> Code_Linker
    Code_Linker --> Code_Dlopen
    Code_Dlopen --> Code_Stalker

    classDef default stroke:#000,fill:none;
```
**Sources:** `src/arch/LinuxArm64InterruptorAgent.ts:184-204` [src/arch/LinuxArm64InterruptorAgent.ts:184-204]()