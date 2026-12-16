<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · page 2 Launcher: Process Capture and Injection · fetched 2026-11-16 -->

# Launcher: Process Capture and Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/boot.h](engine/jni/boot.h)
- [launcher/jni/launcher.cc](launcher/jni/launcher.cc)
- [launcher/jni/proc.h](launcher/jni/proc.h)

</details>



The launcher subsystem provides the binary component responsible for locating the Android `zygote` process, intercepting target application forks, and dynamically injecting the core native instrumentation library (`libProbeDroid.so`). This parent page outlines the core responsibilities of the launcher, including process hunting, architecture-agnostic remote function execution, and command-line parsing. 

For granular implementation details, refer to the following child pages:
- **EggHunter Lifecycle**: Detailed walkthrough of `proc::EggHunter` (`launcher/jni/proc.h:67-106`) and `proc::FunctionTable` (`launcher/jni/proc.h:37-65`).
- **Remote Function Calls (x86 and ARM)**: Architecture-specific register manipulation and remote execution handling under `launcher/jni/arch/`.
- **Launcher Entrypoint and Build**: Command-line arguments in `launcher/jni/launcher.cc:33-117` and NDK build configuration.

---

### Launcher Architecture and Subsystems

The launcher workflow bridges command-line invocation to remote process injection inside the target Android application. The core logic is structured around the `proc::EggHunter` class and `FunctionTable` symbol resolver.

```mermaid
graph TD
    subgraph "CLI Interface"
        A["main() [launcher/jni/launcher.cc:69-117]"]
    end

    subgraph "Process Hunting & Injection"
        B["EggHunter::Hunt() [launcher/jni/proc.h:77]"]
        C["FunctionTable::Resolve() [launcher/jni/proc.h:47]"]
        D["EggHunter::CaptureApp() [launcher/jni/proc.h:94]"]
        E["EggHunter::InjectApp() [launcher/jni/proc.h:99]"]
        F["EggHunter::RemoteFunctionCall() [launcher/jni/proc.h:100]"]
    end

    A -->|"passes arguments"| B
    B -->|"resolves dlopen/mmap"| C
    B -->|"traces zygote fork"| D
    B -->|"injects library"| E
    E -->|"executes remote calls"| F

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `launcher/jni/launcher.cc:69-117`, `launcher/jni/proc.h:37-106`*

---

### 2.1. EggHunter Lifecycle

The `proc::EggHunter` manages the end-to-end lifecycle of process capture. It initializes by querying process identifiers via `ExecutePs` (`launcher/jni/proc.h:89`), cleans stale instances using `ExecuteKill` (`launcher/jni/proc.h:91`), and tracks the Android `zygote` process. Once a target application forks from the zygote, `WaitForForkEvent` (`launcher/jni/proc.h:95`) and `CheckStartupCmd` (`launcher/jni/proc.h:96`) confirm the process identity before `InjectApp` (`launcher/jni/proc.h:99`) loads the native instrumentation library.

For a comprehensive breakdown of memory peeking (`PeekText`), poking (`PokeText`), and `FunctionTable` symbol resolution (`dlopen`/`mmap`), see the child page **EggHunter Lifecycle**.

*Sources: `launcher/jni/proc.h:37-106`*

---

### 2.2. Remote Function Calls (x86 and ARM)

To invoke functions like `dlopen` or `mmap` inside the address space of the captured target process, the launcher constructs architecture-specific remote procedure calls. The `RemoteFunctionCall` routine (`launcher/jni/proc.h:100`) populates thread registers (`pt_regs`), places parameters into appropriate argument registers or stack locations, and forces execution control flow by generating a deliberate `SIGSEGV` fault (often by zeroing the return address).

For details on architecture-specific register conventions, stack setup, and ARM Thumb mode handling under `launcher/jni/arch/`, see the child page **Remote Function Calls (x86 and ARM)**.

*Sources: `launcher/jni/proc.h:100`*

---

### 2.3. Launcher Entrypoint and Build

The launcher execution begins in `main()` (`launcher/jni/launcher.cc:69-117`), which parses parameters using `getopt_long` (`launcher/jni/launcher.cc:87`). It extracts four essential configuration inputs:
1. Target application package name or keyword (`--app` / `-a`) [launcher/jni/launcher.cc:33]
2. Absolute path to the ProbeDroid core library (`--lib` / `-l`) [launcher/jni/launcher.cc:34]
3. Absolute path to the analyst instrumentation package (`--module` / `-m`) [launcher/jni/launcher.cc:35]
4. Fully qualified main class name of the instrumentation package (`--class` / `-c`) [launcher/jni/launcher.cc:36]

These parameters are passed to `EggHunter::Hunt()` (`launcher/jni/launcher.cc:114`) to be delivered to the native engine during injection.

```mermaid
graph LR
    subgraph "CLI Inputs"
        G1["app_name [launcher/jni/launcher.cc:85]"]
        G2["lib_path [launcher/jni/launcher.cc:85]"]
        G3["module_path [launcher/jni/launcher.cc:85]"]
        G4["class_name [launcher/jni/launcher.cc:86]"]
    end

    subgraph "Execution Target"
        H["EggHunter::Hunt() [launcher/jni/proc.h:77]"]
    end

    G1 --> H
    G2 --> H
    G3 --> H
    G4 --> H

    style G1 fill:#fff,stroke:#333,stroke-width:2px
    style G2 fill:#fff,stroke:#333,stroke-width:2px
    style G3 fill:#fff,stroke:#333,stroke-width:2px
    style G4 fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `launcher/jni/launcher.cc:33-117`, `launcher/jni/proc.h:77`*

For complete build specifications, NDK configuration (`Android.mk` and `Application.mk`), and usage examples, see the child page **Launcher Entrypoint and Build**.

*Sources: `launcher/jni/launcher.cc:33-117`*

---

