# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [res/ProbeDroidOverview.png](res/ProbeDroidOverview.png)

</details>



ProbeDroid is a dynamic Java code instrumentation kit designed for Android 5.0 applications targeting `Intel x86` and `ARM eabi v7a` architectures [README.md:1-23](). It provides a programmable environment where analysts can trace, profile, or modify the runtime behavior of applications by writing custom instrumentation tools using standard Java practices [README.md:3-7](). The fundamental unit of instrumentation in ProbeDroid is the individual Java method, allowing users to hook runtime execution flows, intercept method entry and exit points, and manipulate boxed input arguments and return values without requiring custom Android framework builds [README.md:3-15]().

Sources: `README.md:1-23`

---

## High-Level Architecture

The ProbeDroid architecture is split across three main tiers: a process launcher injector (`launcher/`), a native instrumentation core (`engine/`), and a Java analysis module (`app/` or `tools/`). The launcher locates the `zygote` process, captures target application forks, and injects the native core library (`libProbeDroid.so`). Once injected, the native bootstrap sequence parses process maps, configures runtime hooks, loads the user analysis APK via `DexClassLoader`, and patches Android Runtime (`ART`) method entrypoints to divert execution to custom instrumentation gadgets.

```mermaid
graph TD
    subgraph LauncherTier ["Launcher Tier"]
        Launcher["launcher.cc"] -->|"EggHunter & Ptrace"| Zygote["Zygote Process"]
    end
    subgraph NativeTier ["Native Engine Tier"]
        Zygote -->|"Injects libProbeDroid.so"| Boot["engine/jni/boot.cc"]
        Boot -->|"Resolves Symbols"| ART["android/art/runtime/ArtMethod"]
        Boot -->|"Loads Module"| AnalysisAPK["DexClassLoader / DexFile"]
    end
    subgraph AnalysisTier ["Java Analysis Tier"]
        AnalysisAPK -->|"Executes Gadgets"| MethodBundle["org.probedroid.support.MethodBundle"]
    end
```
*Figure 1: High-level ProbeDroid architecture mapping launcher injection, native engine bootstrapping, and Java analysis components.*

Sources: `README.md:1-15`, `res/ProbeDroidOverview.png:1-3`

---

## Supported Platforms and Limitations

ProbeDroid targets a specific subset of Android environments and exhibits certain operational constraints:
* **Supported Platforms:** Android 5.0 (API level 21) on `Intel x86` and `ARM eabi v7a` architectures [README.md:22]().
* **Current Limitations:** Instrumentation is strictly limited to Java methods; native method hooking is currently under development [README.md:20-21](). Building ProbeDroid does not require a full Android source tree checkout [README.md:3]().

Sources: `README.md:20-23`

---

## Licensing of Vendored Subtrees

ProbeDroid code is primarily licensed under the MIT license, with specific subtrees retaining their original upstream licenses:
* **AOSP Subtrees:** `android/art/runtime/`, `common/log.*`, `common/stringprintf.*`, `common/utf.*`, and `common/macros.h` belong to the Android Open Source Project (AOSP) and are licensed under Apache v2.0 [README.md:53-54]().
* **libffi Subtree:** `common/libffi/` belongs to the `libffi` project and is licensed under the MIT license [README.md:55]().

Sources: `README.md:52-58`

---

## Child Pages

For more detailed technical documentation, refer to the following child pages:
- [End-to-End Instrumentation Flow](#1.1) — A narrative walkthrough of the injection pipeline, bootstrap routines, class loading interception, method patching, and callback execution.
- [Repository Layout](#1.2) — A complete directory map explaining the contents of `launcher/`, `engine/`, `common/`, `android/`, `tools/`, `app/`, and `auto.py`.

Sources: `README.md:1-67`

---

# Page: End-to-End Instrumentation Flow

# End-to-End Instrumentation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/boot.cc](engine/jni/boot.cc)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)
- [launcher/jni/proc.h](launcher/jni/proc.h)
- [res/GadgetDeployment.png](res/GadgetDeployment.png)
- [res/TaskStarted.png](res/TaskStarted.png)

</details>



## Purpose and Scope
This document provides a comprehensive narrative and technical walkthrough of the ProbeDroid execution lifecycle, tracking the flow from initial process capture by the launcher binary to the execution of instrumented method callbacks inside the Android Runtime (ART). It details process injection, engine bootstrapping, `ClassLoader.loadClass` interception, gadget composition, and runtime method redirection.

---

## 1. Process Capture and Injection (Launcher Phase)

The instrumentation lifecycle begins outside the target process. The ProbeDroid launcher locates the Android `zygote` process, traces its forks, and intercepts the target application process immediately upon creation.

The launcher core is managed by the `proc::EggHunter` class [launcher/jni/proc.h:67-106], which coordinates the hunting, capturing, and payload injection stages:
1. **Zygote Identification (`Initialize`)**: Scans process lists (`/proc`) via `ExecutePs` [launcher/jni/proc.h:89-91] to discover the PID of the zygote daemon.
2. **Process Tracing (`CaptureApp`)**: Attaches to the zygote using ptrace (`PTRACE_TRACEME` / `PTRACE_ATTACH`) and waits for fork events (`WaitForForkEvent`) [launcher/jni/proc.h:94-95] matching the target application package name (`CheckStartupCmd`) [launcher/jni/proc.h:96].
3. **Library Injection (`InjectApp`)**: Once the forked application process is paused, the launcher resolves runtime symbols (`dlopen`, `mmap`) via `proc::FunctionTable` [launcher/jni/proc.h:37-65] and forces the remote process to load `libProbeDroid.so` along with the analysis module path and configuration parameters [launcher/jni/proc.h:99].

### Diagram: Launcher Injection Flow
```mermaid
graph TD
    A["Launcher Binary"] -->|ExecutePs| B["Locate Zygote PID"]
    B -->|CaptureApp| C["Trace Fork Event"]
    C -->|CheckStartupCmd| D["Match Target App Package"]
    D -->|InjectApp| E["Resolve dlopen/mmap via FunctionTable"]
    E -->|RemoteFunctionCall| F["Load libProbeDroid.so into Target Process"]

    sub:CodeEntities["Code Entity Space"]
    classDef codeClass fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F codeClass;
    click A "launcher/jni/proc.h" "EggHunter"
    click E "launcher/jni/proc.h" "FunctionTable"
```
*Sources: [launcher/jni/proc.h:37-106]*

---

## 2. Engine Bootstrap and Environment Initialization

Once `libProbeDroid.so` is loaded into the target process memory space via `dlopen`, its static constructors trigger the engine bootstrap pipeline implemented in `boot::Bootstrap` [engine/jni/boot.cc:45-207].

The bootstrap sequence performs the following steps sequentially:
1. **Symbol Resolution**: `Bootstrap::ResolveInjectorDeliveredSymbols` parses `/proc/self/maps` to recover the configuration strings delivered by the injector (`kKeyPathCoreLibrary`, `kKeyPathAnalysisModule`, `kKeyNameMainClass`) [engine/jni/boot.cc:47-112].
2. **Directory Construction**: `Bootstrap::CraftDexPrivatePath` reads `/proc/self/cmdline` and constructs private writable directories under app data (`kDirDexData`) for optimized DEX compilation [engine/jni/boot.cc:114-144]. `CreateDexPrivateDir` ensures directory existence and permissions [engine/jni/boot.cc:146-158].
3. **JVM Caching**: `Bootstrap::CacheJVM` obtains the active `JavaVM` instance using `GetCreatedJavaVMs` [engine/jni/boot.cc:160-165].
4. **Hot Type Caching**: `Bootstrap::CacheHotJavaTypes` attaches the current thread, instantiating primitive wrapper caches and class lookup maps (`g_map_primitive_wrapper`, `g_map_class_cache`) [engine/jni/boot.cc:167-192].
5. **Analysis Module Loading**: `Bootstrap::LoadAnalysisModule` loads the analyst's custom analysis APK using `DexClassLoader` and `DexFile` structures within the ART environment [engine/jni/boot.cc:194-207].

### Diagram: Engine Bootstrap Architecture
```mermaid
graph TD
    Root["libProbeDroid.so Loaded"] --> Resolve["ResolveInjectorDeliveredSymbols (/proc/self/maps)"]
    Resolve --> Craft["CraftDexPrivatePath (/proc/self/cmdline)"]
    Craft --> CreateDir["CreateDexPrivateDir (mkdir)"]
    CreateDir --> CacheVM["CacheJVM (GetCreatedJavaVMs)"]
    CacheVM --> CacheTypes["CacheHotJavaTypes (Primitive/Class Maps)"]
    CacheTypes --> LoadMod["LoadAnalysisModule (DexClassLoader)"]

    sub:BootstrapCode["Code Entity Space: boot.cc"]
    classDef bootClass fill:#fff,stroke:#333,stroke-width:2px;
    class Root,Resolve,Craft,CreateDir,CacheVM,CacheTypes,LoadMod bootClass;
    click Resolve "engine/jni/boot.cc:47-112"
    click Craft "engine/jni/boot.cc:114-144"
    click CacheVM "engine/jni/boot.cc:160-165"
    click CacheTypes "engine/jni/boot.cc:167-192"
    click LoadMod "engine/jni/boot.cc:194-207"
```
*Sources: [engine/jni/boot.cc:47-207]*

---

## 3. ClassLoader Interception and Gadget Composition

To instrument application classes before they are loaded and executed, ProbeDroid intercepts `ClassLoader.loadClass()`.

The function `ComposeInstrumentGadget` serves as the core interception trampoline [engine/jni/gadget_common.cc:86-131]:
* Attaches the current thread to `g_jvm` [engine/jni/gadget_common.cc:88-89].
* Casts `JNIEnv*` to `JNIEnvExt*` to extract local reference tables (`IndirectReferenceTable`), ensuring arguments and receivers are properly tracked [engine/jni/gadget_common.cc:90-104].
* Restores the original quick compiled code entrypoint of `loadClass()` [engine/jni/gadget_common.cc:105-108].
* Instantiates and runs `InstrumentGadgetComposer::Compose` [engine/jni/gadget_common.cc:114-115, 160-176]:
  1. Links with the analysis APK via `LinkWithAnalysisAPK()` [engine/jni/gadget_common.cc:162].
  2. Allocates and initializes `g_map_method_bundle` [engine/jni/gadget_common.cc:165-170].
  3. Invokes `onApplicationStart()` on the analysis module via `RegisterInstrumentGadget()` to gather target methods for instrumentation [engine/jni/gadget_common.cc:172-175].

### Table: Key Interception Entities
| Entity Name | Code Symbol / Type | Role in Flow |
| :--- | :--- | :--- |
| **LoadClass Interceptor** | `ComposeInstrumentGadget` [engine/jni/gadget_common.cc:86]() | Intercepts class loading to deploy method gadgets. |
| **Composer** | `InstrumentGadgetComposer` [engine/jni/gadget_common.cc:114]() | Sets up method bundle maps and invokes analysis hooks. |
| **Method Registry** | `g_map_method_bundle` [engine/jni/gadget_common.cc:83]() | Global hash map storing method IDs to `MethodBundleNative` mappings. |
| **Reentrancy Guard** | `g_entrant_count` [engine/jni/gadget_common.cc:75]() | Thread-local counter preventing infinite recursion during hook execution. |

*Sources: [engine/jni/gadget_common.cc:75-176]*

---

## 4. Method Interception and Callback Execution

Once methods are registered in `g_map_method_bundle`, calling them triggers the ART instrumentation trampoline which routes execution to `ArtQuickInstrument` [engine/jni/gadget_common.cc:133-152].

```cpp
void ArtQuickInstrument(void** ret_format, void** ret_value, void* meth, void* receiver,
                        void* first_arg, void* second_arg, void** stack)
{
    JNIEnv* env;
    g_jvm->AttachCurrentThread(&env, nullptr);

    jmethodID meth_id = reinterpret_cast<jmethodID>(meth);
    auto iter = g_map_method_bundle->find(meth_id);
    std::unique_ptr<MethodBundleNative>& bundle_native = iter->second;

    InputMarshaller input_marshaller(meth, receiver, first_arg, second_arg, stack);
    OutputMarshaller output_marshaller(ret_format, ret_value);

    MarshallingYard yard(env, bundle_native.get(), input_marshaller, output_marshaller);
    yard.Launch();
}
```
*(Ref: [engine/jni/gadget_common.cc:133-152])*

### Execution Steps inside `ArtQuickInstrument`:
1. **Method Lookup**: Uses `jmethodID` (`meth`) to locate the corresponding `MethodBundleNative` inside `g_map_method_bundle` [engine/jni/gadget_common.cc:139-142].
2. **Argument Extraction**: `InputMarshaller` marshals parameters from registers and the stack based on architecture calling conventions [engine/jni/gadget_common.cc:146].
3. **Output Marshalling**: `OutputMarshaller` prepares placeholders for return values [engine/jni/gadget_common.cc:147].
4. **Callback Launch**: `MarshallingYard::Launch` executes pre-execution (`interceptBefore`) and post-execution (`interceptAfter`) analyst callbacks, utilizing libffi (`ffi_call`) to invoke original method bodies safely [engine/jni/gadget_common.cc:150-151].
5. **Exception and Reentrancy Safety**: The thread-local `g_entrant_count` prevents recursive interception loops, and `g_save_ptr` (`setjmp`/`longjmp`) handles exception detouring through `ArtQuickDeliverException` [engine/jni/gadget_common.cc:75, 78-79, 154-157].

*Sources: [engine/jni/gadget_common.cc:75-157]*

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [auto.py](auto.py)
- [common/globals.h](common/globals.h)

</details>



This page provides a comprehensive technical map of the ProbeDroid top-level repository structure. It details the contents, architectural roles, and code entities housed within each directory, providing a reference guide for navigating the codebase.

## Top-Level Directory Overview

ProbeDroid is organized into modular directories separating the native process launcher, the instrumentation engine core, vendored ART and support libraries, analyst tools, and automation scripts.

The following table summarizes the top-level layout:

| Directory / File | Core Role & Contents | Key Code Entities / Subdirectories |
|------------------|----------------------|------------------------------------|
| `launcher/` | Process capture and `libProbeDroid.so` injector binary. | `launcher/jni/launcher.cc`, `launcher/jni/proc/` |
| `engine/` | Native instrumentation core library and Java API source. | `engine/jni/boot.cc`, `engine/jni/gadget.h`, `engine/src/` |
| `common/` | Shared C++ utilities, macros, and vendored `libffi`. | `common/globals.h`, `common/libffi/`, `common/macros.h` |
| `android/` | Vendored AOSP ART runtime headers and structures. | `android/art/runtime/` |
| `tools/` | Example analyst instrumentation APKs. | `tools/StringInspector`, `tools/ComponentInspector` |
| `app/` | Sample Android target applications for testing. | `app/broadcast`, `app/phonecall`, `app/sms` |
| `res/` | Documentation assets and diagram images. | `res/ProbeDroidOverview.png` |
| `auto.py` | Python build, compilation, and device deployment script. | `auto.py:compile_engine`, `auto.py:deploy_engine_and_tool` |

Sources: `[auto.py:1-163](), [common/globals.h:1-64](), [README.md:1-66]()`

---

## Code-Space Mapping Architecture

The following diagram bridges the high-level functional domains of ProbeDroid to their precise file and directory locations within the repository tree.

```mermaid
graph TD
    Root["ProbeDroid Root"] --> AutoScript["auto.py"]
    Root --> LauncherDir["launcher/"]
    Root --> EngineDir["engine/"]
    Root --> CommonDir["common/"]
    Root --> AndroidDir["android/"]
    Root --> ToolsDir["tools/"]
    Root --> AppDir["app/"]
    Root --> ResDir["res/"]

    LauncherDir --> LauncherJNI["jni/launcher.cc"]
    LauncherDir --> EggHunterClass["jni/proc/egghunter.h"]

    EngineDir --> EngineJNI["jni/boot.cc"]
    EngineDir --> GadgetCore["jni/gadget.h"]
    EngineDir --> JavaSrc["src/org/probedroid/"]

    CommonDir --> GlobalsHeader["globals.h"]
    CommonDir --> LibFFIDir["libffi/"]

    AndroidDir --> ArtRuntime["art/runtime/"]
    
    ToolsDir --> StringInspector["StringInspector/"]
    ToolsDir --> CompInspector["ComponentInspector/"]

    AppDir --> SampleBroadcast["broadcast/"]
    AppDir --> SamplePhone["phonecall/"]

    ResDir --> OverviewPNG["ProbeDroidOverview.png"]

    subgraph "Automation Space"
        AutoScript
    end

    subgraph "Native Core Space"
        LauncherJNI
        EggHunterClass
        EngineJNI
        GadgetCore
    end

    subgraph "Dependencies Space"
        CommonDir
        ArtRuntime
    end
```
Sources: `[auto.py:1-163](), [common/globals.h:1-64](), [README.md:1-66]()`

---

## Detailed Directory Breakdown

### 1. `launcher/`
The `launcher/` directory contains the source code, Android NDK build configuration (`Android.mk`, `Application.mk`), and JNI wrappers for the standalone `launcher` binary. This binary is executed via `adb shell` to hunt for the Android `zygote` process, intercept target application forks, and inject the core native library (`libProbeDroid.so`).

* **`launcher/jni/launcher.cc`**: Entry point for the launcher CLI argument parser and orchestration routine.
* **`launcher/jni/proc/`**: Implements the `EggHunter` lifecycle, process memory inspection (`PeekText`/`PokeText`), and remote function resolution (`FunctionTable`).
* **`launcher/jni/arch/`**: Architecture-specific remote execution handlers for `x86` and `ARM` (`RemoteFunctionCall`).

Sources: `[auto.py:60-74](), [auto.py:104-115]()`

### 2. `engine/`
The `engine/` directory is split into two primary sub-components: the native instrumentation engine (`engine/jni/`) and the Java Instrumentation API source code (`engine/src/`).

* **`engine/jni/boot.cc` / `boot.h`**: Handles the core bootstrap sequence inside the target process post-injection (`/proc/self/maps` parsing, JVM caching, class loader hooking).
* **`engine/jni/gadget.h` / `gadget.cc`**: Implements the gadget composition architecture, interception of `ClassLoader.loadClass`, method bundling, and trampolines.
* **`engine/jni/arch/`**: Architecture-specific backend implementations (`gadget_x86.cc`, `gadget_arm.cc`, and assembly files) for register mapping and prologue patching.
* **`engine/src/org/probedroid/`**: Contains the analyst-facing Java classes (`Instrument`, `support/MethodBundle`) compiled into the exported instrumentation API jar.

Sources: `[auto.py:76-97](), [auto.py:117-128]()`

### 3. `common/`
The `common/` directory houses shared utility headers, logging infrastructure, string formatting, Unicode conversion helpers, and vendored foreign function interface libraries.

* **`common/globals.h`**: Defines system-wide constants (`kPageSize`, `KB`, `MB`, `GB`), process return codes (`PROC_SUCC`, `PROC_FAIL`), auxiliary IPC keys (`PATH_LIB`, `PATH_MODULE`, `NAME_CLASS`), and fundamental type aliases (`byte`, `word`, `uword`).
* **`common/libffi/`**: Vendored `libffi` source tree (`include/`, `linux-arm/`, `linux-x86/`, `src/`) used by the MarshallingYard to invoke original ART methods with arbitrary signatures.
* **Utilities**: `log.*`, `stringprintf.*`, `utf.*`, and `macros.h` (licensed under Apache v2.0 from AOSP).

Sources: `[common/globals.h:1-64](), [README.md:52-57]()`

### 4. `android/`
The `android/` directory contains the vendored AOSP ART runtime headers (`android/art/runtime/`). ProbeDroid relies on these internal headers to interact directly with the Android 5.0 ART virtual machine structures without depending on a full AOSP build environment.

* **Key Headers**: `ArtMethod` layout representation, mirror objects (`Object`, `String`, `Array`), `IndirectReferenceTable`, and `jni_internal.h` (`JNIEnvExt`) used to resolve private ART state.

Sources: `[README.md:52-57]()`

### 5. `tools/` and `app/`
These directories provide concrete implementation examples of instrumentation tools and target applications.

* **`tools/`**: Contains complete APK projects like `StringInspector` (hooking `StringBuilder`/`StringBuffer.toString`) and `ComponentInspector` (tracking activity and service starts).
* **`app/`**: Contains simple Android target applications (`app/broadcast`, `app/phonecall`, `app/sms`) with manifests, activities, and receivers designed to test method hooking functionality.

Sources: `[README.md:35-51](), [auto.py:130-144]()`

### 6. `res/` and `auto.py`
The resource directory and root automation script tie the project build, documentation, and deployment workflows together.

* **`res/`**: Stores visual assets, architecture diagrams (`ProbeDroidOverview.png`), and demo screenshots referenced in project documentation.
* **`auto.py`**: Orchestration script providing command-line flags `--install` (compiling native binaries via `ndk-build` and Java API via `ant`) and `--deploy` (pushing binaries and tool APKs to device paths using `adb push`).

Sources: `[auto.py:1-163](), [README.md:26-26]()`

---

## Build and Automation Workflow

The execution flow of `auto.py` governing compilation and deployment across the repository layout is mapped below.

```mermaid
graph TD
    StartInput["python auto.py --install --deploy --arch x86 --path /data/local/tmp"] --> ParseArgs["argparse.ArgumentParser()"]
    
    ParseArgs --> CheckInstall{"install == true?"}
    CheckInstall -->|Yes| CompileLauncher["compile_engine() -> launcher/jni/ (ndk-build)"]
    CompileLauncher --> CompileEngine["compile_engine() -> engine/jni/ (ndk-build)"]
    CompileEngine --> CompileAnt["compile_engine() -> engine/ (ant compile build-jar)"]
    
    CheckInstall -->|No| CheckDeploy{"deploy == true?"}
    CompileAnt --> CheckDeploy
    
    CheckDeploy -->|Yes| PushLauncher["deploy_engine_and_tool() -> launcher/libs/x86/launcher"]
    PushLauncher --> PushCore["deploy_engine_and_tool() -> engine/libs/x86/libProbeDroid.so"]
    PushCore --> PushTools["deploy_engine_and_tool() -> tools/*.apk"]
    PushTools --> Finish["Deployment Complete"]
    
    CheckDeploy -->|No| Finish
```
Sources: `[auto.py:22-144]()`

---

# Page: Launcher: Process Capture and Injection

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

# Page: EggHunter Lifecycle

# EggHunter Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/scoped_dl.h](common/scoped_dl.h)
- [launcher/jni/proc.h](launcher/jni/proc.h)
- [launcher/jni/proc_common.cc](launcher/jni/proc_common.cc)

</details>



## Purpose and Scope

This page details the implementation and execution lifecycle of `proc::EggHunter` and `proc::FunctionTable` within the ProbeDroid launcher component (`launcher/jni/proc.h`). The EggHunter is responsible for scouting the Android system for the `zygote` process, attaching via `ptrace`, intercepting the fork event when the target application is spawned, verifying its startup command via `/proc/[pid]/cmdline`, resolving runtime symbols (`dlopen` and `mmap`) across address spaces using `FunctionTable`, and injecting the native core library (`libProbeDroid.so`) into the target application.

Sources: `[launcher/jni/proc.h:33-107]()`

---

## FunctionTable Symbol Resolution

Because Android apps run in isolated address spaces with ASLR enabled, the launcher cannot directly call functions like `dlopen` or `mmap` inside the target application without first resolving their absolute virtual memory addresses. The `FunctionTable` class (`launcher/jni/proc.h:37-65()`) bridges this gap by reading `/proc/[pid]/maps` and calculating relative offsets between the injector process and the target process (`launcher/jni/proc_common.cc:52-118()`).

### Resolution Algorithm

1. **Locate Base Addresses**: `FunctionTable::GetLibraryAddress` inspects `/proc/[pid]/maps` for `kPathLinker` (`/system/bin/linker`) and `kPathLibc` (`/system/lib/libc.so`) with read-execute permissions (`launcher/jni/proc_common.cc:52-74()`).
2. **Resolve Local Symbols**: Using `ScopedDl` (`common/scoped_dl.h:34-69()`), `FunctionTable::GetFunctionAddress` loads `libdl.so` and resolves the local address of `dlopen` (`kFuncDlopen`), alongside `mmap` in `libc.so` (`launcher/jni/proc_common.cc:76-84()`).
3. **Calculate Remote Addresses**: By combining the injector's base addresses and local function offsets with the target's linker and libc base addresses, `FunctionTable::Resolve` derives the exact remote function pointers (`launcher/jni/proc_common.cc:86-118()`):
   $$\text{dlopen}_{\text{target}} = \text{addr\_linker\_him} + (\text{addr\_dlopen\_me} - \text{addr\_linker\_me})$$
   $$\text{mmap}_{\text{target}} = \text{addr\_libc\_him} + (\text{addr\_mmap\_me} - \text{addr\_libc\_me})$$

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Injector["Injector Process"]
        TargetApp["Target App Process"]
        SharedLib["Linker & Libc Libraries"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FT["proc::FunctionTable"]
        GLA["GetLibraryAddress(pid, lib_path)"]
        GFA["GetFunctionAddress(dl_path, func_name)"]
        SD["ScopedDl"]
        RES["FunctionTable::Resolve(pid_me, pid_him)"]
        
        FT --> RES
        RES --> GLA
        RES --> GFA
        GFA --> SD
    end

    Injector -->|"/proc/me/maps"| GLA
    TargetApp -->|"/proc/him/maps"| GLA
    SharedLib -->|"dlsym / dlopen"| SD
```
Sources: `[launcher/jni/proc.h:37-65]()`, `[launcher/jni/proc_common.cc:52-118()`, `[common/scoped_dl.h:34-69]()`

---

## Initialization, Process Scouting, and Termination

The `EggHunter` initialization routine identifies the `zygote` PID and manages stale target application processes before starting capture (`launcher/jni/proc.h:89-92()`).

* **`EggHunter::Initialize`**: Locates the `zygote` process ID by querying process lists using `ExecutePs`. If a previous instance of the target app is running, it terminates it using `ExecuteKill` (`launcher/jni/proc_common.cc:120-158()`).
* **`EggHunter::ExecutePs`**: Executes the system `ps` command via `popen`, tokenizes output lines to match `app_name`, and extracts the corresponding `pid_t` (`launcher/jni/proc_common.cc:120-141()`).
* **`EggHunter::ExecuteKill`**: Issues a shell `kill [pid]` command to clean up leftover target application instances (`launcher/jni/proc_common.cc:143-158()`).

Sources: `[launcher/jni/proc.h:88-92()`, `[launcher/jni/proc_common.cc:120-158()`

---

## Capturing the Target App via Zygote Tracing

Once initialized, `EggHunter` attaches to the `zygote` process using `ptrace` to intercept process creation events (`launcher/jni/proc.h:94-96()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ZygoteProcess["Zygote Process"]
        ForkEvent["App Fork Event"]
        StartupCmd["App Cmdline Initialization"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EH["proc::EggHunter::Hunt"]
        CA["EggHunter::CaptureApp"]
        WF["EggHunter::WaitForForkEvent"]
        CSC["EggHunter::CheckStartupCmd"]
        
        EH --> CA
        CA --> WF
        WF --> CSC
    end

    ZygoteProcess -->|PTRACE_ATTACH| WF
    ForkEvent -->|"PTRACE_EVENT_FORK"| WF
    WF -->|"PTRACE_GETEVENTMSG"| CSC
    CSC -->|"/proc/pid/cmdline"| CSC
```
Sources: `[launcher/jni/proc.h:93-96()`, `[launcher/jni/proc_common.cc:160-210()`

* **`EggHunter::CaptureApp`**: Attaches to `pid_zygote_` using `ptrace` and enters a loop waiting for fork notifications.
* **`EggHunter::WaitForForkEvent`**: Blocks on `waitpid` with `__WALL`. Upon detecting `SIGTRAP | PTRACE_EVENT_FORK`, it queries `PTRACE_GETEVENTMSG` to capture the newly forked app PID (`pid_app_`), resumes the parent, and waits on the child (`launcher/jni/proc_common.cc:160-185()`).
* **`EggHunter::CheckStartupCmd`**: Stepped via `PTRACE_SYSCALL` until `ActivityThread` updates `/proc/[pid]/cmdline` with the target application package name (`launcher/jni/proc_common.cc:187-210()`).

Sources: `[launcher/jni/proc.h:93-96()`, `[launcher/jni/proc_common.cc:160-210()`

---

## App Injection, PeekText, and PokeText

After capturing the target application process and ensuring its startup command matches, `EggHunter` injects `libProbeDroid.so` into the remote process address space (`launcher/jni/proc.h:98-103()`).

* **`EggHunter::InjectApp`**: Allocates memory via remote `mmap` calls and loads `libProbeDroid.so` using remote `dlopen` executed via `RemoteFunctionCall`.
* **`EggHunter::PeekText` & `EggHunter::PokeText`**: Low-level helper routines wrapper around `ptrace(PTRACE_PEEKTEXT)` and `ptrace(PTRACE_POKETEXT)` to read and write memory words within the target process during remote function call orchestration.

Sources: `[launcher/jni/proc.h:98-103()`

---

# Page: Remote Function Calls (x86 and ARM)

# Remote Function Calls (x86 and ARM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/jni/arch/proc_arm.cc](launcher/jni/arch/proc_arm.cc)
- [launcher/jni/arch/proc_x86.cc](launcher/jni/arch/proc_x86.cc)
- [launcher/jni/proc.h](launcher/jni/proc.h)

</details>



## Purpose and Scope
This page details how ProbeDroid's launcher executes remote functions (`dlopen` and `mmap`) inside a target application process using `ptrace`. Specifically, it covers the implementation of `proc::EggHunter::RemoteFunctionCall` across x86 and ARM architectures (`launcher/jni/arch/`), explaining how processor registers (`pt_regs`) are manipulated, parameters are passed via registers and the stack, `SIGSEGV` is intentionally triggered via zeroed return addresses, and Thumb mode is handled on ARM.

Sources: `[launcher/jni/proc.h:98-103]()`, `[launcher/jni/arch/proc_x86.cc:38-74]()`, `[launcher/jni/arch/proc_arm.cc:45-110]()`

---

## 1. Overview of Remote Function Execution
During the injection phase, `proc::EggHunter` needs to invoke functions such as `dlopen` and `mmap` inside the address space of the target application (`pid_app_`) to load `libProbeDroid.so`. Because the target process is paused under `ptrace` control, `RemoteFunctionCall` temporarily repurposes the execution context by modifying the architecture-specific register structure (`struct pt_regs`), injecting parameters, setting an invalid return address to force a controllable crash (`SIGSEGV`), and resuming execution via `ptrace`.

```
Title: Remote Function Execution Flow
graph TD
    A["EggHunter::RemoteFunctionCall"] --> B["Configure pt_regs registers and stack"]
    B --> C["PokeText write parameter payload"]
    C --> D["ptrace PTRACE_SETREGS apply context"]
    D --> E["ptrace PTRACE_CONT resume execution"]
    E --> F["waitpid target app SIGSEGV signal"]
    F --> G["ptrace PTRACE_GETREGS extract return value"]
```
Sources: `[launcher/jni/proc.h:98-103](), [launcher/jni/arch/proc_x86.cc:38-74](), [launcher/jni/arch/proc_arm.cc:45-110]()`

---

## 2. x86 Architecture Implementation (`proc_x86.cc`)
In the x86 backend, `proc::EggHunter::RemoteFunctionCall` receives the target function address (`addr_func`), a pointer to parameter words (`param`), the word count (`count_word`), and an optional return value pointer (`p_ret`).

### Implementation Steps
1. **Instruction Pointer and Stack Setup**: The instruction pointer register `reg->eip` is set to `addr_func`, and the stack pointer `reg->esp` is decremented to reserve space for parameters (`count_byte`) [launcher/jni/arch/proc_x86.cc:45-46]().
2. **Stack Population**: `PokeText` writes the parameter array directly onto the target's stack at `reg->esp` [launcher/jni/arch/proc_x86.cc:49-50]().
3. **Register Application & Resumption**: `ptrace(PTRACE_SETREGS, ...)` updates the thread state, and `ptrace(PTRACE_CONT, ...)` resumes execution [launcher/jni/arch/proc_x86.cc:53-58]().
4. **Fault Trapping**: Because no valid return address is placed on the stack, returning from `addr_func` causes a memory access violation (`SIGSEGV`). `waitpid` intercepts this signal [launcher/jni/arch/proc_x86.cc:62-64]().
5. **Return Value Extraction**: The return value is read from `reg->eax` via `ptrace(PTRACE_GETREGS, ...)` [launcher/jni/arch/proc_x86.cc:66-70]().

Sources: `[launcher/jni/arch/proc_x86.cc:38-74]()`

---

## 3. ARM Architecture Implementation (`proc_arm.cc`)
The ARM backend (`launcher/jni/arch/proc_arm.cc`) accounts for ARM register-passing conventions (where the first 4 parameters are passed in registers `r0`–`r3`) and handles both ARM and Thumb instruction sets.

### Register and Stack Allocation
* **Cache Registers**: Up to 4 parameters are placed directly into `reg->uregs[0]` through `reg->uregs[3]` (`kCacheRegCount = 4`) [launcher/jni/arch/proc_arm.cc:39-60]().
* **Stack Parameters**: Remaining parameters beyond the first 4 are written to the adjusted stack pointer (`reg->ARM_sp`) via `PokeText` [launcher/jni/arch/proc_arm.cc:62-73]().

### Thumb Mode and Return Address Handling
* **Program Counter & CPSR**: `reg->ARM_pc` is assigned `addr_func`. If the least significant bit is set (indicating Thumb mode, `addr_func & 0x1`), the bit is cleared, and the Thumb execution bit is set in `reg->ARM_cpsr` (`kModeMask = 0x1 << 5`) [launcher/jni/arch/proc_arm.cc:76-83]().
* **Forcing SIGSEGV**: The link register `reg->ARM_lr` is explicitly set to `0` [launcher/jni/arch/proc_arm.cc:86](). When the remote function attempts to return, it branches to address `0`, triggering a `SIGSEGV` caught by `waitpid` [launcher/jni/arch/proc_arm.cc:96-100]().
* **Return Value**: Extracted from `reg->ARM_r0` [launcher/jni/arch/proc_arm.cc:102-106]().

```
Title: Code Entity Mapping for x86 and ARM Backends
graph TD
    subgraph "Code Entities"
        A["proc::EggHunter"]
        B["proc::EggHunter::RemoteFunctionCall (x86)"]
        C["proc::EggHunter::RemoteFunctionCall (ARM)"]
        D["proc::EggHunter::PokeText"]
    end
    subgraph "Operations"
        E["Set reg->eip and reg->esp"]
        F["Set reg->ARM_pc, reg->ARM_sp, reg->ARM_lr"]
        G["Evaluate Thumb Mode reg->ARM_cpsr"]
        H["Force SIGSEGV via Zero Link Register"]
    end
    A --> B
    A --> C
    B --> E
    B --> D
    C --> F
    C --> G
    C --> H
    C --> D
```
Sources: `[launcher/jni/arch/proc_arm.cc:45-110]()`, `[launcher/jni/proc.h:98-103]()`

---

# Page: Launcher Entrypoint and Build

# Launcher Entrypoint and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/globals.h](common/globals.h)
- [engine/jni/boot.h](engine/jni/boot.h)
- [launcher/jni/Android.mk](launcher/jni/Android.mk)
- [launcher/jni/Application.mk](launcher/jni/Application.mk)
- [launcher/jni/launcher.cc](launcher/jni/launcher.cc)

</details>



## Purpose and Scope

This page details the launcher command-line interface, the specification of injector-delivered symbols, and the native Android NDK build configuration for the ProbeDroid launcher binary. The launcher (`launcher`) is executed on the Android device via shell (or via `auto.py`) to parse target configurations, hunt for the Zygote-forked target application process, inject the native core library (`libprobedroid.so`), and pass configuration parameters through inter-process symbols.

Sources: `launcher/jni/launcher.cc:1-117` [launcher/jni/launcher.cc](), `launcher/jni/Android.mk:1-25` [launcher/jni/Android.mk]()

---

## CLI Arguments and `launcher.cc` Entrypoint

The launcher entrypoint is defined in `launcher/jni/launcher.cc` via the standard `main` function [launcher/jni/launcher.cc:69-117](). It leverages `getopt_long` to parse long and short command-line arguments specifying the target application package, core library path, instrumentation analysis module path, and fully qualified main class name [launcher/jni/launcher.cc:33-105]().

### Supported CLI Flags

| Long Option | Short Option | Description | Code Constant |
| :--- | :--- | :--- | :--- |
| `--app` | `-a` | Package name (or keyword) of the target app | `kOptLongAppName` / `kOptAppName` [launcher/jni/launcher.cc:33-38]() |
| `--lib` | `-l` | Absolute path of the ProbeDroid core library (`libprobedroid.so`) | `kOptLongLibPath` / `kOptLibPath` [launcher/jni/launcher.cc:34-39]() |
| `--module` | `-m` | Absolute path of the instrumentation package (`.apk`) | `kOptLongModulePath` / `kOptModulePath` [launcher/jni/launcher.cc:35-40]() |
| `--class` | `-c` | Fully qualified main class name of the instrumentation package | `kOptLongClassName` / `kOptClassName` [launcher/jni/launcher.cc:36-41]() |

If any required argument is missing, `PrintUsage()` writes usage documentation to standard error and terminates with `EXIT_FAILURE` [launcher/jni/launcher.cc:44-67, 107-110](). Upon successful validation, the launcher instantiates `proc::EggHunter` and invokes its `Hunt` method [launcher/jni/launcher.cc:113-114]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    main["main(int32_t, char**)"]
    getopt["getopt_long(...)"]
    print_usage["PrintUsage()"]
    egg_hunter["proc::EggHunter::Hunt(...)"]

    subsys["Natural Language Space"]
    cli["CLI Input Parameters"]
    val["Validation Check"]
    exec["Process Hunt & Injection"]

    cli --> main
    main --> getopt
    getopt --> val
    val -- "Missing Args" --> print_usage
    val -- "All Valid" --> egg_hunter
    egg_hunter --> exec

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: CLI Argument Parsing and EggHunter Dispatch Flow.*

Sources: `launcher/jni/launcher.cc:33-117` [launcher/jni/launcher.cc]()

---

## Injector-Delivered Symbols and Parameter Transmission

The launcher communicates parameter values to the injected native engine (`libprobedroid.so`) using specific environment or inter-process auxiliary string keys defined in `common/globals.h` [common/globals.h:50-54](). 

These constants define the keys through which the native engine's bootstrap pipeline (`boot::Bootstrap::ResolveInjectorDeliveredSymbols`) discovers its runtime paths and target module parameters:

* `kKeyPathCoreLibrary` (`PATH_LIB`): Absolute path to `libprobedroid.so` [common/globals.h:51]()
* `kKeyPathAnalysisModule` (`PATH_MODULE`): Absolute path to the instrumentation analysis APK [common/globals.h:52]()
* `kKeyNameMainClass` (`NAME_CLASS`): Fully qualified name of the analysis entrypoint class [common/globals.h:53]()

During injection, these symbols are placed into the remote target process space so that when `libprobedroid.so` is loaded and its constructor runs, `boot::Bootstrap` can read them to load the instrumentation APK via `DexClassLoader` and locate the specified analysis class.

Sources: `common/globals.h:50-54` [common/globals.h](), `engine/jni/boot.h:45-66` [engine/jni/boot.h]()

---

## NDK Build Configuration (`Android.mk` and `Application.mk`)

The launcher is compiled using the Android NDK build system (`ndk-build`). The build parameters are specified in two primary makefiles located in `launcher/jni/`: `Application.mk` and `Android.mk`.

### Application Configuration (`Application.mk`)

`Application.mk` specifies the target ABIs, Position Independent Executable (PIE) requirements, C++ standard library, and language standard [launcher/jni/Application.mk:1-4]():

```make
APP_ABI := armeabi-v7a x86
APP_PIE := true
APP_STL := gnustl_static
APP_CPPFLAGS += -std=c++11
```

### Module Definition (`Android.mk`)

`Android.mk` configures the `launcher` executable module, linking necessary shared libraries (`dl`) and conditionally including architecture-specific process manipulation sources depending on `TARGET_ARCH` (`proc_arm.cc` vs `proc_x86.cc`) [launcher/jni/Android.mk:1-24]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    mk["launcher/jni/Android.mk"]
    common_src["LOCAL_SRC_FILES: common/log.cc, stringprintf.cc, launcher.cc, proc_common.cc"]
    arch_check["ifeq TARGET_ARCH,arm"]
    arm_src["proc_arm.cc"]
    x86_src["proc_x86.cc"]
    build_exe["BUILD_EXECUTABLE (launcher)"]

    subsystem["Build System & Source Selection"]
    
    mk --> common_src
    common_src --> arch_check
    arch_check -- "arm" --> arm_src
    arch_check -- "x86 (else)" --> x86_src
    arm_src --> build_exe
    x86_src --> build_exe

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Android.mk Target Architecture Source File Selection.*

Sources: `launcher/jni/Android.mk:1-25` [launcher/jni/Android.mk](), `launcher/jni/Application.mk:1-4` [launcher/jni/Application.mk]()

---

# Page: Engine: Native Instrumentation Core

# Engine: Native Instrumentation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)

</details>



The native engine of ProbeDroid, compiled as `libProbeDroid.so`, serves as the core instrumentation middleware executing inside the target Android application process. Its primary responsibilities include runtime bootstrap, ART (Android Runtime) internals resolution, method entrypoint patching, hook management via "gadgets," argument/return value marshalling using `libffi`, and exception handling. 

This is a parent page providing a high-level architectural overview of the native instrumentation core. For comprehensive technical breakdowns, refer to the child pages:
- [Bootstrap Sequence](#3.1)
- [Gadget Architecture](#3.2)
- [Architecture-Specific Gadgets](#3.3)

---

## 3.1 Bootstrap Sequence

The bootstrap pipeline initializes the native environment immediately upon injection by the launcher. Implemented across `boot.cc` and `boot.h`, the sequence parses `/proc/self/maps` and `/proc/self/cmdline`, crafts private cache and dex directories, caches the Java Virtual Machine (`JavaVM* g_jvm`) via `GetCreatedJavaVMs`, caches hot Java types, and loads the analyst's instrumentation module via `DexClassLoader` or `DexFile`. 

Additionally, the bootstrap sequence resolves internal `libart.so` symbols (such as `IndirectReferenceTable::Add`, `IndirectReferenceTable::Remove`, and `Thread::DecodeJObject`), applies necessary `mprotect` permissions to modify executable code pages, and deploys the initial hook on `ClassLoader.loadClass` to intercept class loading and trigger analysis registration.

For deep technical details, see [Bootstrap Sequence](#3.1).

```mermaid
graph TD
    subgraph "Bootstrap Pipeline"
        A["Inject libProbeDroid.so"] --> B["boot.cc: Parse /proc/self/maps & cmdline"]
        B --> C["GetCreatedJavaVMs(): Cache JavaVM* g_jvm"]
        C --> D["Resolve libart.so Symbols & mprotect"]
        D --> E["Load Analysis Module via DexClassLoader"]
        E --> F["Deploy ClassLoader.loadClass Hook"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Native Bootstrap Pipeline mapping engine startup functions.*

Sources:
- `engine/jni/gadget_common.cc:38-84`
- `engine/jni/gadget.h:49-69`

---

## 3.2 Gadget Architecture

The gadget architecture (`gadget.h`) forms the abstraction layer between raw ART method invocations and high-level Java analysis callbacks. The core design centers around `InstrumentGadgetComposer`, which manages the initialization phase, and `MethodBundleNative`, which encapsulates metadata for each instrumented method (including static flags, input types, output types, and original quick code entrypoints).

Global caches (`g_map_method_bundle`) maintain active method bundles, while helper gadgets handle ART internal structures like the `IndirectReferenceTable`, object decoding (`Thread::DecodeJObject`), and exception swapping (`ArtQuickDeliverException`).

For comprehensive details on composition, registration, and the marshalling yard, see [Gadget Architecture](#3.2).

---

### 3.2.1 Gadget Composition and Registration

When the target application loads classes, the deployed `loadClass` hook triggers `ComposeInstrumentGadget`. This routine links the native engine with the analysis APK (`LinkWithAnalysisAPK`), instantiates the global method bundle map (`g_map_method_bundle`), and invokes `Instrument.onApplicationStart()` via `RegisterInstrumentGadget` to let the analysis module declare its instrumentation targets. Conversely, termination signals trigger `UnregisterInstrumentGadget`.

Sources:
- `engine/jni/gadget_common.cc:86-176`
- `engine/jni/gadget.h:49-69`

---

### 3.2.2 MarshallingYard: Argument and Return Marshalling

When an instrumented method is executed, control transfers to `ArtQuickInstrument`. This function retrieves the corresponding `MethodBundleNative` from `g_map_method_bundle`, and delegates the translation of inputs and outputs to `MarshallingYard::Launch`. 

The marshalling pipeline handles thread attachment, argument extraction via `InputMarshaller`, reentrancy protection (`g_entrant_count`), boxing/unboxing for Java reflection compatibility, object encapsulation, foreign function invocation via `libffi` (`InvokeOrigin`), and output injection via `OutputMarshaller`.

```mermaid
graph TD
    subgraph "Execution & Marshalling"
        G["ArtQuickInstrument()"] --> H["Lookup MethodBundleNative in g_map_method_bundle"]
        H --> I["InputMarshaller: Extract Arguments from Registers/Stack"]
        I --> J["MarshallingYard::Launch()"]
        J --> K["Box Arguments & Invoke beforeMethodExecute"]
        K --> L["libffi InvokeOrigin (Original Method)"]
        L --> M["Unbox & Invoke afterMethodExecute"]
        M --> N["OutputMarshaller: Inject Return Value"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Method execution interception and the `MarshallingYard` processing pipeline.*

Sources:
- `engine/jni/gadget_common.cc:133-152`
- `engine/jni/gadget.h:183-230`

---

### 3.2.3 Type System, Signatures and Exceptions

To support robust method interception, the engine relies on a custom type and signature parsing subsystem (`signature.h`/`.cc` and `java_type.h`/`.cc`) to map Java method descriptors to native representations and primitive wrapper caches. Furthermore, `jni_except.h`/`jni_except-inl.h` manages exception detouring using `setjmp`/`longjmp` checkpoints (`g_save_ptr`) to recover safely when native JNI interactions fail or throw unexpected exceptions.

Sources:
- `engine/jni/gadget.h:38-47`
- `engine/jni/gadget_common.cc:74-80`

---

## 3.3 Architecture-Specific Gadgets

Because ProbeDroid operates at the native assembly and runtime level, register conventions, stack layout, and function prologues differ significantly between processor architectures. The `engine/jni/arch/` directory provides specialized implementations for x86 and ARM (eabi v7a) targets.

- **x86 Backend**: Implemented via `gadget_x86.cc`/`.h` and `gadget-asm_x86.s`, handling register mapping for `InputMarshaller`/`OutputMarshaller`, prologue patching on runtime functions like `CloseRuntimeStackTrace`, and assembly trampolines.
- **ARM Backend**: Implemented via `gadget_arm.cc`/`.h` and `gadget-asm_arm.s`, managing Thread Local Storage (TLS) exception delivery get/set routines, `ArtQuickInstrumentTrampoline` stack frame construction, and Thumb mode interoperability.

For architecture-specific register layouts and trampoline code patterns, see [Architecture-Specific Gadgets](#3.3).

Sources:
- `engine/jni/gadget.h:41-45`
- `engine/jni/gadget_common.cc:133-157`

---

# Page: Bootstrap Sequence

# Bootstrap Sequence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/boot.cc](engine/jni/boot.cc)
- [engine/jni/boot.h](engine/jni/boot.h)
- [engine/jni/gadget_art.cc](engine/jni/gadget_art.cc)
- [launcher/jni/launcher.cc](launcher/jni/launcher.cc)

</details>



The bootstrap pipeline inside `engine/jni/boot.cc` and `engine/jni/boot.h` handles the initialization sequence of the `libProbeDroid.so` native instrumentation core immediately after injection into a target Android application process. This pipeline is encapsulated within the `boot::Bootstrap` class, which resolves parameters delivered by the launcher, configures private optimized dex directories, caches the Java Virtual Machine and frequent Java types, loads the analyst's analysis module via `DexClassLoader`, resolves internal `libart` symbols, relaxes memory permissions via `mprotect`, and deploys the `loadClass` interception hook.

Sources: `[engine/jni/boot.cc:1-207]`, `[engine/jni/boot.h:35-67]()`

---

## 1. Injector-Delivered Symbols and Process Mapping

When the launcher injects `libProbeDroid.so` into the target process, it embeds payload paths and configuration arguments right after the library mapping in memory. `boot::Bootstrap::ResolveInjectorDeliveredSymbols()` scans `/proc/self/maps` for read-write-execute regions matching the core library path (`kKeyPathCoreLibrary`) to parse out these injector-delivered parameters:
- `g_lib_path`: Absolute path to the ProbeDroid core library `[engine/jni/boot.cc:80]()`.
- `g_module_path`: Absolute path to the user's analysis module APK `[engine/jni/boot.cc:94]()`.
- `g_class_name`: Fully qualified main class name of the analysis module `[engine/jni/boot.cc:108]()`.

```mermaid
graph TD
    A["/proc/self/maps"] -->|ParseReadWriteExec| B["boot::Bootstrap::ResolveInjectorDeliveredSymbols"]
    B -->|MatchCoreLibrary| C["Extractg_lib_path"]
    B -->|ScanPayload| D["Extractg_module_path"]
    B -->|ParseMainClass| E["Extractg_class_name"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Symbol resolution data flow from memory maps to global variables.*

Sources: `[engine/jni/boot.cc:47-112]`, `[engine/jni/boot.h:45]()`

---

## 2. Private Dex Path and Directory Crafting

To safely load and optimize external analysis DEX files without triggering permission issues or sandbox violations within the target application context, ProbeDroid constructs a private directory using the process's command line name.

- `boot::Bootstrap::CraftDexPrivatePath()` reads `/proc/self/cmdline` to determine the target application's package name [engine/jni/boot.cc:114-144](). It computes two distinct paths:
  - `output_path_`: `/data/data/<package>/...` [engine/jni/boot.cc:135]()
  - `dex_path_`: `/data/data/<package>/instrument` [engine/jni/boot.cc:136]()
- `boot::Bootstrap::CreateDexPrivateDir()` checks whether `dex_path_` exists via `stat()`, unlinks conflicting files if necessary, and creates the directory using `mkdir()` with `kPrivateDexPerm` (`S_IRWXU | S_IRWXG | S_IXOTH`) permissions [engine/jni/boot.cc:146-158](), `[engine/jni/boot.h:56]()`.

```mermaid
graph TD
    A["/proc/self/cmdline"] -->|CraftDexPrivatePath| B["ExtractPackageName"]
    B -->|BuildPath| C["output_path_ /data/data/pkg"]
    B -->|BuildPath| D["dex_path_ /data/data/pkg/instrument"]
    D -->|CreateDexPrivateDir| E["mkdir with kPrivateDexPerm"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Private DEX directory creation pipeline.*

Sources: `[engine/jni/boot.cc:114-158]`, `[engine/jni/boot.h:46-47]`

---

## 3. JVM and Hot Type Caching

Once directory structures are established, the engine caches runtime references to avoid expensive lookups during frequent instrumentation callbacks.

- `boot::Bootstrap::CacheJVM()` invokes `GetCreatedJavaVMs` to retrieve and cache the global `JavaVM` instance pointer in `g_jvm` [engine/jni/boot.cc:160-165](), `[engine/jni/gadget_art.cc:27-31]()`.
- `boot::Bootstrap::CacheHotJavaTypes()` attaches the current thread to the JVM via `g_jvm->AttachCurrentThread` [engine/jni/boot.cc:169-171](), allocates global thread-safe maps (`g_map_primitive_wrapper` and `g_map_class_cache`) [engine/jni/boot.cc:175-188](), and loads primitive wrappers and hot class definitions via `PrimitiveTypeWrapper::LoadWrappers` and `ClassCache::LoadClasses` [engine/jni/boot.cc:189-191]().

Sources: `[engine/jni/boot.cc:160-192]`, `[engine/jni/boot.h:48-49]`

---

## 4. Loading the Analysis Module

The analysis module (packaged as an APK or DEX) is loaded directly into the target runtime using standard reflection or class loaders, relying on the private optimized dex directory prepared in step 2. Strings representing the module path and cache directory are converted to JNI strings (`NewStringUTF`), which serve as arguments to instantiate and execute the analysis module [engine/jni/boot.cc:194-207]().

Sources: `[engine/jni/boot.cc:194-207]`, `[engine/jni/boot.h:50]`

---

## 5. ART Symbol Resolution and Memory Protection

To manipulate Android Runtime (ART) internal structures and intercept compiled methods, `libProbeDroid.so` must resolve internal `libart.so` symbols and modify executable memory pages.

- `boot::Bootstrap::ResolveArtSymbol()` binds handles to `/system/lib/libart.so` (`kPathLibArt`) using `ScopedDl` to locate internal ART functions (`GetCreatedJavaVMs`, `IndirectReferenceTable` helpers, and `DecodeJObject`) [engine/jni/boot.h:61](), `[engine/jni/gadget_art.cc:27-53]()`.
- `boot::Bootstrap::OpenMemoryPermission()` adjusts memory page permissions using `mprotect` with `kArtCodePerm` (`PROT_READ | PROT_WRITE | PROT_EXEC`) on ART method code segments so that entrypoints and trampolines can be safely patched [engine/jni/boot.h:57]().

Sources: `[engine/jni/boot.h:51-52,61]`, `[engine/jni/gadget_art.cc:27-54]`

---

## 6. Deploying the Instrumentation Hook

The final phase of the bootstrap sequence executes `boot::Bootstrap::DeployInstrumentGadgetComposer()`. This step hooks key class loading mechanisms (such as `ClassLoader.loadClass`) and registers the instrument gadget composer, completing initialization and preparing the engine to intercept target Java method invocations [engine/jni/boot.h:53]().

Sources: `[engine/jni/boot.h:53]`

---

# Page: Gadget Architecture

# Gadget Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)

</details>



## Purpose and Scope

This page describes the core architecture of ProbeDroid's native instrumentation engine, centered around `engine/jni/gadget.h` and `engine/jni/gadget_common.cc`. The gadget architecture bridges the Android Runtime (ART) with the user-defined Java instrumentation logic by intercepting method invocations, managing method metadata, routing arguments through marshalling pipelines, and interfacing directly with ART internal structures.

As a parent page, this section provides a high-level overview of the components defined in `gadget.h` and delegates deep technical details to its child pages:
- [Gadget Composition and Registration](#3.2.1)
- [MarshallingYard: Argument and Return Marshalling](#3.2.2)
- [Type System, Signatures and Exceptions](#3.2.3)

---

## Global Caches and State Management

The native engine maintains a global state within `engine/jni/gadget_common.cc` to track the Java Virtual Machine, analysis module references, method mapping tables, and reentrancy controls [engine/jni/gadget_common.cc:38-84](). 

Key global variables include:
- `g_jvm`: Cached `JavaVM*` handle used to attach native threads [engine/jni/gadget_common.cc:44]().
- `g_map_method_bundle`: A `PtrBundleMap` (mapping `jmethodID` to `std::unique_ptr<MethodBundleNative>`) maintaining metadata for all instrumented methods [engine/jni/gadget_common.cc:83]().
- `g_entrant_count`: A thread-local reentrant counter (`thread_local uint32_t`) used to prevent recursive hook loops [engine/jni/gadget_common.cc:75]().
- `g_save_ptr`: A `jmp_buf` checkpoint used by exception-handling helpers to perform non-local jumps (`longjmp`) when native JNI operations fail [engine/jni/gadget_common.cc:79]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["g_jvm"] --> B["JNIEnv Attachment"]
    C["g_map_method_bundle"] --> D["MethodBundleNative Lookup"]
    E["g_entrant_count"] --> F["Reentrancy Guard"]
    G["g_save_ptr"] --> H["Exception Detouring jmp_buf"]
```
*Sources: [engine/jni/gadget_common.cc:38-84]()*

---

## Core Components of `gadget.h`

### InstrumentGadgetComposer

`InstrumentGadgetComposer` is responsible for initializing the instrumentation subsystem upon intercepting `ClassLoader.loadClass` [engine/jni/gadget.h:49-69](). It establishes the link with the analysis APK, registers target instrumentation methods, and sets up the global method bundle registry [engine/jni/gadget_common.cc:160-176]().

For details on `loadClass` interception, APK linking, and registration lifecycles, see [Gadget Composition and Registration](#3.2.1).

Sources: [engine/jni/gadget.h:49-69](), [engine/jni/gadget_common.cc:86-131]()

### MethodBundleNative

`MethodBundleNative` encapsulates metadata for each instrumented method, including its signature, static/instance modifier, output type, original ART quick code entrypoint, and the associated Java callback method IDs (`meth_before_exec_` and `meth_after_exec_`) [engine/jni/gadget.h:71-181](). 

It precomputes the input argument stack width (`input_width_`) based on the input type descriptors [engine/jni/gadget_common.cc:92-97]().

Sources: [engine/jni/gadget.h:71-181]()

### MarshallingYard and Trampolines

When an instrumented method is invoked, execution flows through architecture-specific trampolines into `ArtQuickInstrument()`, which initializes `InputMarshaller`, `OutputMarshaller`, and invokes the `MarshallingYard` pipeline [engine/jni/gadget_common.cc:133-152]().

```mermaid
graph TD
    ArtMethodEntry["ArtQuickInstrumentTrampoline"] -->|Calls| ArtQuick["ArtQuickInstrument"]
    ArtQuick -->|Retrieves| Bundle["MethodBundleNative"]
    ArtQuick -->|Extracts inputs| InMarshaller["InputMarshaller"]
    ArtQuick -->|Prepares output| OutMarshaller["OutputMarshaller"]
    ArtQuick -->|Launches pipeline| Yard["MarshallingYard::Launch"]
```
*Sources: [engine/jni/gadget_common.cc:133-152]()*

For details on argument extraction, boxing/unboxing, libffi integration, and output injection, see [MarshallingYard: Argument and Return Marshalling](#3.2.2).

Sources: [engine/jni/gadget_common.cc:133-152](), [engine/jni/gadget.h:183-230]()

---

## ART Helper Gadgets

ProbeDroid implements several ART helper gadgets to interact with private runtime structures without violating JNI boundaries:

1. **Indirect Reference Table Utilities**: `AddIndirectReference` and `RemoveIndirectReference` manage local references within `JNIEnvExt` during composition and marshalling [engine/jni/gadget_common.cc:92-127]().
2. **`DecodeJObject`**: Resolves internal reference cookies back to object pointers using the runtime thread structure [engine/jni/gadget_common.cc:123]().
3. **Exception Swap (`ArtQuickDeliverException`)**: Intercepts thrown exceptions in instrumented methods and performs a non-local jump via `longjmp(g_save_ptr, 1)` [engine/jni/gadget_common.cc:154-157]().

For signature parsing, primitive wrapper caches, and exception detouring details, see [Type System, Signatures and Exceptions](#3.2.3).

Sources: [engine/jni/gadget_common.cc:86-157](), [engine/jni/gadget.h:1-346]()

---

# Page: Gadget Composition and Registration

# Gadget Composition and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)

</details>



## Purpose and Scope
This page details the native gadget composition and registration pipeline within ProbeDroid's engine core (`libProbeDroid.so`). It covers the interception of `ClassLoader.loadClass` via `ComposeInstrumentGadget`, the analysis module linking phase (`LinkWithAnalysisAPK`), method registration (`RegisterInstrumentGadget`), the global method bundle registry (`g_map_method_bundle`), and SIGTERM-driven cleanup via `UnregisterInstrumentGadget`.

---

## 1. Interception of `ClassLoader.loadClass` and `ComposeInstrumentGadget`

When the target application boots up, ProbeDroid hooks `ClassLoader.loadClass` to gain control at the exact moment the application class loader initializes. When `loadClass` is invoked, execution diverts to `ComposeInstrumentGadget` [engine/jni/gadget_common.cc:86-131]().

The function performs the following steps:
1. Attaches the current thread to the Java VM via `g_jvm->AttachCurrentThread` [engine/jni/gadget_common.cc:88-89]().
2. Casts `JNIEnv*` to `JNIEnvExt*` to access internal ART structures such as `local_ref_cookie_`, `local_refs_table_`, and `thread_` [engine/jni/gadget_common.cc:90-98]().
3. Adds indirect references for the `receiver` object and the first argument (`arg_first`) into the local reference table using `AddIndirectReference` [engine/jni/gadget_common.cc:102-103]().
4. Restores the original quick compiled code entry point for `loadClass` using `ArtMethod::SetEntryPointFromQuickCompiledCode` to prevent infinite recursion [engine/jni/gadget_common.cc:106-108]().
5. Instantiates and executes `InstrumentGadgetComposer::Compose()` [engine/jni/gadget_common.cc:114-115]().
6. Invokes the original `loadClass` method via `env->CallObjectMethod` to allow the application's `android.app.Application` to load successfully [engine/jni/gadget_common.cc:119]().
7. Decodes the resulting JObject with `DecodeJObject` and cleans up local indirect references [engine/jni/gadget_common.cc:123-127]().

```mermaid
graph TD
    A["ClassLoader.loadClass"] -->|Intercepted| B["ComposeInstrumentGadget(meth,receiver,arg_first)"]
    B --> C["g_jvm->AttachCurrentThread"]
    C --> D["Cast JNIEnv to JNIEnvExt"]
    D --> E["AddIndirectReference (receiver, arg_first)"]
    E --> F["ArtMethod::SetEntryPointFromQuickCompiledCode (Restore Original)"]
    F --> G["InstrumentGadgetComposer::Compose()"]
    G --> H["env->CallObjectMethod (Execute Original loadClass)"]
    H --> I["DecodeJObject & Cleanup References"]
    I --> J["Return Application Class Object"]

    sub5["Sources: engine/jni/gadget_common.cc:86-131"]
    style sub5 fill:none,stroke:none
```
Sources: [engine/jni/gadget_common.cc:86-131]()

---

## 2. InstrumentGadgetComposer Pipeline (`LinkWithAnalysisAPK` & `RegisterInstrumentGadget`)

The `InstrumentGadgetComposer` class [engine/jni/gadget.h:49-69]() orchestrates the initialization of the instrumentation environment once `loadClass` interception triggers. Its primary pipeline is defined in `InstrumentGadgetComposer::Compose()` [engine/jni/gadget_common.cc:160-176]():

1. **`LinkWithAnalysisAPK()`**: Loads and links the analysis module (the analysis APK containing user instrumentation logic) into the runtime process [engine/jni/gadget_common.cc:162-163]().
2. **Bundle Map Initialization**: Allocates a new thread-safe hash map (`BundleMap`) to maintain method bundles and assigns it to the global `g_map_method_bundle` smart pointer [engine/jni/gadget_common.cc:165-170]().
3. **`RegisterInstrumentGadget()`**: Invokes the overridden `Instrument.onApplicationStart()` method in the analysis APK, prompting it to register the specific methods it intends to instrument [engine/jni/gadget_common.cc:174-175]().

```mermaid
graph TD
    subgraph "InstrumentGadgetComposer::Compose"
        A["InstrumentGadgetComposer::Compose()"] --> B["LinkWithAnalysisAPK()"]
        B -->|PROC_SUCC| C["Allocate BundleMap"]
        C --> D["g_map_method_bundle.reset(bundle_map)"]
        D --> E["RegisterInstrumentGadget()"]
        E -->|Call Instrument.onApplicationStart()| F["Analysis APK Registers Methods"]
    end

    subSources["Sources: engine/jni/gadget_common.cc:160-176, engine/jni/gadget.h:49-69"]
    style subSources fill:none,stroke:none
```
Sources: [engine/jni/gadget_common.cc:160-176](), [engine/jni/gadget.h:49-69]()

---

## 3. The `g_map_method_bundle` Registry

The global registry `g_map_method_bundle` [engine/jni/gadget_common.cc:83]() is defined as a `PtrBundleMap` wrapper around an underlying `std::unordered_map<jmethodID, std::unique_ptr<MethodBundleNative>>` [engine/jni/gadget_common.cc:166]().

### Role and Mechanics
- **Lookup Key**: It uses `jmethodID` as the key to map target application methods to their corresponding native instrumentation configuration (`MethodBundleNative`) [engine/jni/gadget_common.cc:140-142]().
- **Fast Dispatches**: During method interception in `ArtQuickInstrument`, the engine queries `g_map_method_bundle` using the executing method ID to retrieve the `MethodBundleNative` instance [engine/jni/gadget_common.cc:140-142]().
- **Lifecycle**: The registry is instantiated during the execution of `InstrumentGadgetComposer::Compose()` [engine/jni/gadget_common.cc:165-170]() and persists throughout the lifetime of the instrumented application process, storing callbacks (`meth_before_exec_`, `meth_after_exec_`), original quick code entry points, type signatures, and synchronization primitives [engine/jni/gadget.h:71-181]().

Sources: [engine/jni/gadget_common.cc:83](), [engine/jni/gadget_common.cc:140-142](), [engine/jni/gadget_common.cc:165-170](), [engine/jni/gadget.h:71-181]()

---

## 4. SIGTERM-driven Unregistration (`UnregisterInstrumentGadget`)

To ensure clean teardown or dynamic unloading, ProbeDroid supports unregistering gadgets. 

- **Definition**: `UnregisterInstrumentGadget(int32_t)` is declared as a static method on `InstrumentGadgetComposer` [engine/jni/gadget.h:60]().
- **Trigger**: It can be driven by a `SIGTERM` signal or explicit shutdown sequences within the runtime.
- **Cleanup Actions**: It clears active hook entries, restores original ART method entry points, and releases resources held within `g_map_method_bundle`.

Sources: [engine/jni/gadget.h:49-69]()

---

# Page: MarshallingYard: Argument and Return Marshalling

# MarshallingYard: Argument and Return Marshalling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)
- [engine/jni/java_type.cc](engine/jni/java_type.cc)
- [engine/jni/java_type.h](engine/jni/java_type.h)
- [engine/jni/jni_except-inl.h](engine/jni/jni_except-inl.h)

</details>



The `MarshallingYard` component handles the interception, transformation, and re-invocation pipeline when an instrumented Java method is executed in ProbeDroid. It bridges native ART stack frames and registers with the Java-layer callbacks defined in `MethodBundle` (`beforeMethodExecute` and `afterMethodExecute`), manages argument boxing and unboxing, handles object encapsulation via JNI indirect references, protects against recursive reentrancy loops, and uses `libffi` to invoke the original method (`InvokeOrigin`).

---

## 1. The Interception and Launch Pipeline

When an instrumented method is called, execution hits a trampoline that redirects control to `ArtQuickInstrument` [engine/jni/gadget_common.cc:133-152](). `ArtQuickInstrument` initializes the current thread's `JNIEnv`, looks up the corresponding `MethodBundleNative` instance from the global map `g_map_method_bundle` using the method ID, instantiates an `InputMarshaller` and an `OutputMarshaller`, and passes them to `MarshallingYard` [engine/jni/gadget_common.cc:133-152]().

To prevent infinite recursion when instrumented methods invoke other internal or framework methods during callback execution, ProbeDroid relies on a thread-local reentrancy counter, `g_entrant_count` [engine/jni/gadget_common.cc:74-75]().

### Diagram: MarshallingYard Pipeline and Code Entities

```mermaid
graph TD
    A["ArtQuickInstrument(void** ret_format, void** ret_value, void* meth, ...)" ] --> B["Find MethodBundleNative in g_map_method_bundle" ]
    B --> C["InputMarshaller(meth, receiver, first_arg, second_arg, stack)" ]
    C --> D["OutputMarshaller(ret_format, ret_value)" ]
    D --> E["MarshallingYard yard(env, bundle_native, input_marshaller, output_marshaller)" ]
    E --> F["yard.Launch()" ]

    subgraph "MarshallingYard::Launch Phases"
        F --> F1["Check g_entrant_count Reentrancy Guard" ]
        F1 --> F2["BoxInput / EncapsulateObject" ]
        F2 --> F3["Invoke beforeMethodExecute Callback" ]
        F3 --> F4["InvokeOrigin via libffi" ]
        F4 --> F5["Invoke afterMethodExecute Callback" ]
        F5 --> F6["UnboxOutput / DecapsulateObject" ]
    end
```

Sources: [engine/jni/gadget_common.cc:133-152](), [engine/jni/gadget.h:183-230]()

---

## 2. Argument Extraction and Boxing

The `InputMarshaller` extracts raw arguments from architecture-specific registers and stack locations (`receiver`, `first_arg`, `second_arg`, and `stack`) [engine/jni/gadget_common.cc:133-146](). `MarshallingYard::BoxInput` translates these raw C/C++ primitives and pointers into Java boxed objects (`jobjectArray`) so they can be consumed by the Java-layer `MethodBundle.beforeMethodExecute(Object[])` API [engine/jni/gadget.h:205]().

Primitive values (such as `int`, `boolean`, `long`) are converted to their corresponding Java wrapper objects using the cached constructors defined in `PrimitiveTypeWrapper` [engine/jni/java_type.h:36-68]() and managed by `g_map_primitive_wrapper` [engine/jni/java_type.h:104-108]().

| Primitive Type | Signature / Code | Wrapper Class (`java_type.cc`) | Accessor Method |
| -------------- |------------------|--------------------------------|-----------------|
| `boolean`      | `kTypeBoolean`   | `java/lang/Boolean`            | `booleanValue`  |
| `byte`         | `kTypeByte`      | `java/lang/Byte`               | `byteValue`     |
| `char`         | `kTypeChar`      | `java/lang/Character`          | `charValue`     |
| `short`        | `kTypeShort`     | `java/lang/Short`              | `shortValue`    |
| `int`          | `kTypeInt`       | `java/lang/Integer`            | `intValue`      |
| `long`         | `kTypeLong`      | `java/lang/Long`               | `longValue`     |
| `float`        | `kTypeFloat`     | `java/lang/Float`              | `floatValue`    |
| `double`       | `kTypeDouble`    | `java/lang/Double`             | `doubleValue`   -

Sources: [engine/jni/gadget.h:205](), [engine/jni/java_type.h:36-68](), [engine/jni/java_type.cc:44-171]()

---

## 3. Object Encapsulation and Reference Management

Reference management during marshalling prevents premature garbage collection of objects passed between native code and Java callbacks. `MarshallingYard` maintains two collection vectors: `gc_auto_` and `gc_manual_` [engine/jni/gadget.h:228-229]().

- **`EncapsulateObject`**: Wraps raw object pointers into JNI local or global references using `JNIEnvExt` structures, local reference cookies, and indirect reference tables [engine/jni/gadget.h:209]() (matching the mechanism used in `ComposeInstrumentGadget` [engine/jni/gadget_common.cc:90-104]()).
- **`DecapsulateObject`**: Cleans up and unwraps references after callback execution finishes, releasing entries from the local reference table [engine/jni/gadget.h:210]().

### Diagram: Object Encapsulation Flow

```mermaid
graph TD
    A["Raw Object Pointer void*" ] --> B["EncapsulateObject(char type, void*** slot, jobject* ref)" ]
    B --> C["AddIndirectReference(ref_table, cookie, ptr)" ]
    C --> D["jobject Reference Stored in gc_auto_ / gc_manual_" ]
    D --> E["Passed to Java MethodBundle Callback" ]
    E --> F["DecapsulateObject(char type, bool is_modified, void*** slot, jobject ref)" ]
    F --> G["RemoveIndirectReference or Extract Mutated Value" ]
```

Sources: [engine/jni/gadget_common.cc:90-131](), [engine/jni/gadget.h:209-230]()

---

## 4. Invoking Original Methods via libffi (`InvokeOrigin`)

Once `beforeMethodExecute` completes and potential argument mutations are applied, the `MarshallingYard` invokes the original uninstrumented method using `libffi` [engine/jni/gadget.h:214]().

`MarshallingYard::InvokeOrigin` performs the following steps:
1. Constructs a generic input layout via `MakeGenericInput` [engine/jni/gadget.h:212-213]() to map boxed or raw parameters back to the signature expected by `libffi`.
2. Prepares a call interface (`ffi_cif`) matching the target method's return type and parameter types.
3. Invokes `ffi_call` pointing to the original ART quick compiled code entrypoint (`MethodBundleNative::GetQuickCodeOriginalEntry()`) [engine/jni/gadget.h:142-145]().
4. Captures exceptions thrown during execution, routing them through `ArtQuickDeliverException` and `g_save_ptr` [engine/jni/gadget_common.cc:79](), [engine/jni/gadget_common.cc:154-157]().

Sources: [engine/jni/gadget.h:212-214](), [engine/jni/gadget_common.cc:79](), [engine/jni/gadget_common.cc:154-157]()

---

## 5. Output Injection

After `InvokeOrigin` finishes executing the original method, the return value (whether primitive or reference) is processed by `OutputMarshaller` and `MarshallingYard` [engine/jni/gadget_common.cc:147]().

- **`BoxOutput`**: Converts the raw return value from the original method into a Java object for the `MethodBundle.afterMethodExecute(Object)` callback [engine/jni/gadget.h:207]().
- **`UnboxOutput`**: Takes the (potentially mutated) return object from the Java callback and unboxes it back into the raw return register/stack format required by the caller frame (`ret_format` and `ret_value`) [engine/jni/gadget_common.cc:133](), [engine/jni/gadget.h:208]().

Sources: [engine/jni/gadget_common.cc:133-152](), [engine/jni/gadget.h:207-208]()

---

# Page: Type System, Signatures and Exceptions

# Type System, Signatures and Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/java_type.cc](engine/jni/java_type.cc)
- [engine/jni/java_type.h](engine/jni/java_type.h)
- [engine/jni/jni_except-inl.h](engine/jni/jni_except-inl.h)
- [engine/jni/jni_except.h](engine/jni/jni_except.h)
- [engine/jni/signature.cc](engine/jni/signature.cc)
- [engine/jni/signature.h](engine/jni/signature.h)

</details>



## Purpose and Scope
This section details ProbeDroid's native type system representation, method signature parsing, primitive wrapper caching mechanisms, and JNI exception handling routines. These components provide the infrastructure required by the `MarshallingYard` and gadget composition pipelines to translate between Java objects/primitives and native C++ representations, parse JNI method descriptors, and safely intercept or propagate runtime exceptions across the JNI boundary.

---

## 1. Method Signature Parsing (`signature.h` and `signature.cc`)

ProbeDroid defines a compact internal type representation to classify Java method signatures and parameters. The type system converts JNI signature strings (e.g., `(Ljava/lang/String;I)V`) into internal integer-based type identifiers (`kTypeBoolean`, `kTypeInt`, `kTypeObject`, etc.) and data widths (`kWidthDword`, `kWidthQword`).

`signature.h` [engine/jni/signature.h:30-113]() caches standard class names (`kNormClassLoader`, `kNormObject`), signature descriptors (`kSigBoolean`, `kSigObject`), and internal type constants (`kTypeVoid` through `kTypeObject`).

```
[MethodDescriptorString] 
       │
       ▼
[MethodSignatureParser::Parse] ──(Iterate characters)──► [inputs_ vector of kType*]
       │                                                      │
       └─────────────────────(Parse return type)──────────────▼
                                                          [output_ type ID]
```

`MethodSignatureParser::Parse()` [engine/jni/signature.cc:36-122]() parses input parameters enclosed within parentheses and the return type suffix, mapping JNI type characters (`Z`, `B`, `C`, `S`, `I`, `J`, `F`, `D`, `L`, `[`) to ProbeDroid's internal type identifiers (`kTypeBoolean` through `kTypeObject`).

Sources: `engine/jni/signature.h` [engine/jni/signature.h:1-144](), `engine/jni/signature.cc` [engine/jni/signature.cc:1-122]()

---

## 2. Primitive Wrapper Caches and Class Caching (`java_type.h` and `java_type.cc`)

To box and unbox primitive types during argument marshalling, ProbeDroid caches references to Java primitive wrapper classes (`Boolean`, `Byte`, `Character`, `Short`, `Integer`, `Long`, `Float`, `Double`), their constructors, and their value accessors (`intValue()`, `booleanValue()`, etc.).

```mermaid
graph TD
    sub5[""PrimitiveTypeWrapper Map""]
    sub5 -->|Lookup by char key| node6[""g_map_primitive_wrapper""]
    node6 --> node7[""PrimitiveTypeWrapper""]
    node7 --> node8[""clazz_ (jclass)""]
    node7 --> node9[""meth_ctor_ (jmethodID)""]
    node7 --> node10[""meth_access_ (jmethodID)""]

    sub6[""Class Cache Map""]
    sub6 -->|Lookup by string key| node11[""g_map_class_cache""]
    node11 --> node12[""ClassCache""]
    node12 --> node13[""clazz_ (jclass)""]
    node12 --> node14[""map_meth_ (unordered_map<string, jmethodID>)""]
```
*Figure 1: Primitive Wrapper and Class Caching Architecture.*

Sources: `engine/jni/java_type.h` [engine/jni/java_type.h:1-115](), `engine/jni/java_type.cc` [engine/jni/java_type.cc:1-171]()

---

## 3. JNI Exception Handling and Detouring (`jni_except.h` and `jni_except-inl.h`)

JNI calls performed within native gadgets can trigger Java exceptions. Unchecked exceptions abort execution or corrupt the JVM state. ProbeDroid provides exception-checking macros (`CHK_EXCP`, `CHK_EXCP_AND_RET`, `CHK_EXCP_AND_RET_FAIL`) [engine/jni/jni_except.h:37-67]() that query `env->ExceptionOccurred()` [engine/jni/jni_except.h:40](), clear the pending exception [engine/jni/jni_except.h:41](), and invoke logging routines.

```
[JNI Call/Gadget Execution]
          │
          ▼
   Exception Occurred?
          │
   ┌──────┴──────┐
  Yes            No
   │             │
   ▼             ▼
[env->ExceptionOccurred()] ──► [env->ExceptionClear()] ──► [LogException / ThrowException]
```

`LogException` and `ThrowException` (`jni_except-inl.h`) retrieve `java/lang/Object.toString()` via cached method IDs to format exception error messages, logging them via the `CAT(ERROR)` log stream [engine/jni/jni_except-inl.h:34-78]().

Sources: `engine/jni/jni_except.h` [engine/jni/jni_except.h:1-79](), `engine/jni/jni_except-inl.h` [engine/jni/jni_except-inl.h:1-79]()

---

# Page: Architecture-Specific Gadgets

# Architecture-Specific Gadgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/arch/arm/gadget_arm.cc](engine/jni/arch/arm/gadget_arm.cc)
- [engine/jni/arch/arm/gadget_arm.h](engine/jni/arch/arm/gadget_arm.h)
- [engine/jni/arch/x86/gadget_x86.cc](engine/jni/arch/x86/gadget_x86.cc)
- [engine/jni/arch/x86/gadget_x86.h](engine/jni/arch/x86/gadget_x86.h)

</details>



## Purpose and Scope
This section provides a high-level overview of the `engine/jni/arch/` directory, which houses the architecture-specific routines for the ProbeDroid native instrumentation engine. Because ProbeDroid supports both x86 and ARM environments (specifically Android 5.0 ART on x86 and ARM eabi v7a), low-level details such as register conventions, stack frame layouts, runtime stack trace silencing prologues, and assembly trampolines diverge significantly between platforms. 

This parent page summarizes how the native engine abstracts these differences through `InputMarshaller`, `OutputMarshaller`, and runtime patching functions. For deep-dive technical implementations, refer to the child pages:
- [x86 Backend](#3.3.1) — covering `gadget_x86.cc/.h`, `gadget-asm_x86.s`, register mappings, and prologue patching.
- [ARM Backend](#3.3.2) — covering `gadget_arm.cc/.h`, `gadget-asm_arm.s`, TLS exception handling, and ART quick instrumentation frame crafting.

---

## 1. High-Level Architecture of Architecture Subsystems

The native instrumentation engine relies on architecture-specific components to interface directly with ART's quick compiled code entrypoints. When an intercepted method is invoked, arguments reside in hardware registers and stack positions determined by the platform's Application Binary Interface (ABI). 

The `InputMarshaller` class extracts these raw arguments from registers and stack slots into generic pointer arrays, while `OutputMarshaller` injects modified return values back into the appropriate registers or memory locations [engine/jni/arch/x86/gadget_x86.h:38-84](), [engine/jni/arch/arm/gadget_arm.h:48-94](). Additionally, both backends implement `CloseRuntimeStackTrace()` and `OpenRuntimeStackTrace()` to dynamically patch `Thread::CreateInternalStackTrace` during instrumentation callbacks, preventing unwanted stack trace overhead [engine/jni/arch/x86/gadget_x86.cc:36-67](), [engine/jni/arch/arm/gadget_arm.cc:36-58]().

### Diagram: Architecture Component Mapping (Code Entity Space)
```mermaid
graph TD
    Root["engine/jni/arch/"] --> X86["x86 Backend"]
    Root --> ARM["ARM Backend"]
    
    subgraph X86["x86 Backend"]
        X86C["gadget_x86.cc/.h"] --> X86IM["InputMarshaller::Extract"]
        X86C --> X86OM["OutputMarshaller::Inject"]
        X86C --> X86ST["CloseRuntimeStackTrace"]
    end
    
    subgraph ARM["ARM Backend"]
        ARMC["gadget_arm.cc/.h"] --> ARMIM["InputMarshaller::Extract"]
        ARMC --> ARMOM["OutputMarshaller::Inject"]
        ARMC --> ARMST["CloseRuntimeStackTrace"]
    end
```
Sources: `engine/jni/arch/x86/gadget_x86.h`, `engine/jni/arch/arm/gadget_arm.h`, `engine/jni/arch/x86/gadget_x86.cc`, `engine/jni/arch/arm/gadget_arm.cc`

---

## 2. Parameter Extraction and Return Value Injection

Regardless of the underlying hardware architecture, marshalling follows a standardized pipeline:
1. **Extraction**: `InputMarshaller` inspects the method signature (`input_type`) and extracts arguments based on register allocation rules.
2. **Invocation**: Extracted parameters are passed to analysis modules via `libffi`.
3. **Injection**: `OutputMarshaller` takes the execution result and formats it into the return register structure expected by the ART runtime.

### Diagram: Marshalling and Execution Flow
```mermaid
graph TD
    Entry["Method Interception"] --> Extract["InputMarshaller::Extract"]
    Extract --> MarshalArgs["Process Primitive and Object Types"]
    MarshalArgs --> Invoke["libffi Execution"]
    Invoke --> Inject["OutputMarshaller::Inject"]
    Inject --> Return["Return to ART Runtime"]
```
Sources: `engine/jni/arch/x86/gadget_x86.cc`, `engine/jni/arch/arm/gadget_arm.cc`

---

## 3. x86 Backend Overview

The x86 backend (`engine/jni/arch/x86/`) handles register mapping where `eax` holds the `jmethodID`, `ecx` holds the receiver object, and `edx`/`ebx` hold subsequent arguments before spilling onto the stack [engine/jni/arch/x86/gadget_x86.h:38-69](). 

For detailed information on `gadget_x86.cc/.h`, assembly trampolines, and stack trace prologue patching (`xor %eax, %eax; ret`), see [x86 Backend](#3.3.1).

Sources: `engine/jni/arch/x86/gadget_x86.h`, `engine/jni/arch/x86/gadget_x86.cc`

---

## 4. ARM Backend Overview

The ARM backend (`engine/jni/arch/arm/`) manages ARM eabi v7a conventions, where `r0` holds the `jmethodID`, `r1` holds the receiver object, and `r2`/`r3` hold subsequent arguments [engine/jni/arch/arm/gadget_arm.h:48-79](). It also handles Thread Local Storage (TLS) exception swapping and `ArtQuickInstrumentTrampoline` frame crafting.

For detailed information on `gadget_arm.cc/.h`, Thumb mode considerations, and exception delivery hooks, see [ARM Backend](#3.3.2).

Sources: `engine/jni/arch/arm/gadget_arm.h`, `engine/jni/arch/arm/gadget_arm.cc`

---

# Page: x86 Backend

# x86 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/arch/x86/gadget-asm_x86.s](engine/jni/arch/x86/gadget-asm_x86.s)
- [engine/jni/arch/x86/gadget_x86.cc](engine/jni/arch/x86/gadget_x86.cc)

</details>



## Purpose and Scope
This page details the x86 architecture-specific implementation of the ProbeDroid execution engine, located in `engine/jni/arch/x86/`. It covers register allocation and parameter extraction via `InputMarshaller::Extract`, return value injection via `OutputMarshaller::Inject` [engine/jni/arch/x86/gadget_x86.cc:69-157](), runtime stack trace silencing via prologue patching (`CloseRuntimeStackTrace`) [engine/jni/arch/x86/gadget_x86.cc:47-67](), and low-level assembly trampolines defined in `gadget-asm_x86.s` [engine/jni/arch/x86/gadget-asm_x86.s:1-144]().

---

## 1. Register Mapping and Marshalling

The x86 backend handles parameter extraction from specialized calling conventions and marshals return values back into registers according to ART and x86 ABI specifications.

### Input Marshalling (`InputMarshaller::Extract`)
When an instrumented Java method is intercepted, parameters are passed via registers (`edx_`, `ebx_`) and the stack (`stack_`). `InputMarshaller::Extract` iterates over the `input_type` vector and maps each parameter type to its storage location [engine/jni/arch/x86/gadget_x86.cc:69-124]():
- **Index 0 (`idx == 0`)**: Extracted from `edx_` for 32-bit types (`kTypeBoolean`, `kTypeByte`, `kTypeChar`, `kTypeShort`, `kTypeInt`, `kTypeObject`). For 64-bit types (`kTypeLong`, `kTypeDouble`), it spans `edx_` and `ebx_`.
- **Index 1 (`idx == 1`)**: Extracted from `ebx_` for 32-bit types, or `ebx_` and the first stack element for 64-bit types.
- **Index $\ge 2$**: Extracted sequentially from the stack pointer (`*stack_++`).
- **Floating-point types (`kTypeFloat`)**: Cast appropriately from the corresponding register or stack slot into a `jdouble` target buffer [engine/jni/arch/x86/gadget_x86.cc:88-107]().

### Output Marshaller (`OutputMarshaller::Inject`)
`OutputMarshaller::Inject` takes the raw output pointer from the invoked analysis handler and formats it into `ret_format_` and `ret_value_` fields based on `output_type` [engine/jni/arch/x86/gadget_x86.cc:126-157]():
- `kTypeVoid`: Sets format to `kNoData` [engine/jni/arch/x86/gadget_x86.cc:129-132]().
- 32-bit primitives and objects: Sets format to `kDwordInt` or `kDwordFloat` [engine/jni/arch/x86/gadget_x86.cc:133-145]().
- 64-bit primitives (`kTypeLong`, `kTypeDouble`): Sets format to `kQwordLong` or `kQwordDouble` and copies both 32-bit halves [engine/jni/arch/x86/gadget_x86.cc:146-157]().

```mermaid
graph TD
    subcode[InputMarshaller::Extract] --> CheckType{Type Selector}
    CheckType -->|idx == 0| RegEDX["edx_"]
    CheckType -->|idx == 1| RegEBX["ebx_"]
    CheckType -->|idx >= 2| StackPtr["*stack_++"]
    
    RegEDX --> StoreArgs["arguments buffer"]
    RegEBX --> StoreArgs
    StackPtr --> StoreArgs

    subcode2[OutputMarshaller::Inject] --> OutType{output_type}
    OutType -->|kTypeVoid| NoData["kNoData"]
    OutType -->|Int/Object| DwordInt["kDwordInt"]
    OutType -->|Long/Double| QwordLong["kQwordLong"]
    
    NoData --> RetVal["ret_value_"]
    DwordInt --> RetVal
    QwordLong --> RetVal
```
*Figure 1: Input and Output Marshalling Data Flow across `InputMarshaller::Extract` and `OutputMarshaller::Inject`.*

Sources: `engine/jni/arch/x86/gadget_x86.cc`

---

## 2. Runtime Stack Trace Silencing

To prevent ProbeDroid's internal instrumentation frames from leaking into application-level stack traces or crashing during ART stack walking, the engine patches the prologue of `Thread::CreateInternalStackTrace` [engine/jni/arch/x86/gadget_x86.cc:36-67]().

### Functions
- **`CloseRuntimeStackTrace()`**: Saves the first 4 bytes of `g_create_internal_stack_trace` into `g_prologue_original_stack_trace` and overwrites them with `g_prologue_hooked_stack_trace` (`xor %eax, %eax; ret; nop`), causing the function to immediately return null/empty [engine/jni/arch/x86/gadget_x86.cc:47-58]().
- **`OpenRuntimeStackTrace()`**: Restores the original 4 bytes from `g_prologue_original_stack_trace` back to `g_create_internal_stack_trace` [engine/jni/arch/x86/gadget_x86.cc:60-67]().

```mermaid
graph TD
    CallClose["CloseRuntimeStackTrace()"] --> ReadPtr["Read g_create_internal_stack_trace"]
    ReadPtr --> SaveOrig["Store first 4 bytes in g_prologue_original_stack_trace"]
    SaveOrig --> PatchBytes["Overwrite with xor %eax, %eax; ret; nop"]
    
    CallOpen["OpenRuntimeStackTrace()"] --> RestoreOrig["Write g_prologue_original_stack_trace back to g_create_internal_stack_trace"]
```
*Figure 2: Runtime Stack Trace Prophylactic Patching (`CloseRuntimeStackTrace` / `OpenRuntimeStackTrace`).*

Sources: `engine/jni/arch/x86/gadget_x86.cc`

---

## 3. Assembly Trampolines

Low-level hooks and execution redirection mechanisms are implemented in `engine/jni/arch/x86/gadget-asm_x86.s` [engine/jni/arch/x86/gadget-asm_x86.s:1-144]().

### TLS Exception Handlers
- **`GetFuncDeliverException`**: Accesses Thread Local Storage (TLS) at offset `TLS_OFST_DELIVER_EXCEPTION` (`0x234`) relative to `%fs` and stores the exception delivery function pointer [engine/jni/arch/x86/gadget-asm_x86.s:33-48]().
- **`SetFuncDeliverException`**: Writes a new exception delivery function pointer into `%fs:TLS_OFST_DELIVER_EXCEPTION` [engine/jni/arch/x86/gadget-asm_x86.s:51-65]().

### Method Interception Trampolines
- **`ComposeInstrumentGadgetTrampoline`**: Aligns registers (`%edx`, `%ecx`, `%eax`) as arguments and invokes `ComposeInstrumentGadget` [engine/jni/arch/x86/gadget-asm_x86.s:68-76]().
- **`ArtQuickInstrumentTrampoline`**: The primary runtime hook for compiled methods. It preserves `%esi`, allocates stack space, builds the argument frame for `ArtQuickInstrument` (including pointers for return value format and data), invokes the C++ engine handler, and subsequently unpacks the returned format (`kNoData`, `kQwordDouble`, `kQwordLong`, `kDwordFloat`, `DWORD_INT`) into the appropriate registers (`%eax`, `%edx:%eax`, `%xmm0`) [engine/jni/arch/x86/gadget-asm_x86.s:79-136]().
- **`ArtQuickDeliverExceptionTrampoline`**: A thin assembly wrapper passing `%eax` to `ArtQuickDeliverException` [engine/jni/arch/x86/gadget-asm_x86.s:138-144]().

```mermaid
graph TD
    ArtHook["ArtQuickInstrumentTrampoline"] --> PushRegs["Stash %esi & push ArtMethod*, receiver, args, stack ptr"]
    PushRegs --> CallCpp["call ArtQuickInstrument"]
    CallCpp --> CheckRet{Return Format?}
    
    CheckRet -->|kNoData| Exit["EXIT"]
    CheckRet -->|kDwordFloat| LoadXMM0["movd (%esp), %xmm0"]
    CheckRet -->|kQwordLong| LoadEDXEAX["movl (%esp), %eax; movl 4(%esp), %edx"]
    CheckRet -->|kQwordDouble| LoadXMM0Q["movq (%esp), %xmm0"]
    CheckRet -->|Default / Int| LoadEAX["movl (%esp), %eax"]
    
    LoadXMM0 --> Exit
    LoadEDXEAX --> Exit
    LoadXMM0Q --> Exit
    LoadEAX --> Exit
```
*Figure 3: Execution flow of `ArtQuickInstrumentTrampoline` in `gadget-asm_x86.s`.*

Sources: `engine/jni/arch/x86/gadget-asm_x86.s`

---

# Page: ARM Backend

# ARM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/arch/arm/gadget-asm_arm.s](engine/jni/arch/arm/gadget-asm_arm.s)
- [engine/jni/arch/arm/gadget_arm.cc](engine/jni/arch/arm/gadget_arm.cc)
- [engine/jni/arch/arm/gadget_arm.h](engine/jni/arch/arm/gadget_arm.h)
- [engine/jni/arch/x86/gadget_x86.h](engine/jni/arch/x86/gadget_x86.h)

</details>



## Purpose and Scope

Section 3.3.2 describes the ARM architecture-specific backend components of ProbeDroid's native engine (`libProbeDroid.so`). These components handle architecture-dependent low-level operations including Thread Local Storage (TLS) exception delivery management, ARM assembly trampolines, stack frame crafting for ART quick instrumentation, parameter extraction, and return value marshalling according to the ARM EABI v7a calling convention. The implementation spans `engine/jni/arch/arm/gadget_arm.cc` [engine/jni/arch/arm/gadget_arm.cc:1-149](), `engine/jni/arch/arm/gadget_arm.h` [engine/jni/arch/arm/gadget_arm.h:1-96](), and `engine/jni/arch/arm/gadget-asm_arm.s` [engine/jni/arch/arm/gadget-asm_arm.s:1-103]().

---

## TLS Deliver-Exception Get and Set

ProbeDroid manages ART exception delivery across threads by storing exception hooks within Thread Local Storage (TLS). The ARM backend defines the TLS offset constant `TLS_OFST_DELIVER_EXCEPTION` at `0x234` [engine/jni/arch/arm/gadget-asm_arm.s:27-27]().

Two assembly functions manage this TLS slot:
* `GetFuncDeliverException`: Reads the deliver-exception function pointer from the thread pointer held in register `r9` at offset `0x234`, storing the result into the memory location pointed to by `r0` [engine/jni/arch/arm/gadget-asm_arm.s:33-37]().
* `SetFuncDeliverException`: Stores the function pointer passed in `r0` into the thread TLS slot at `r9 + 0x234` [engine/jni/arch/arm/gadget-asm_arm.s:40-43]().

### Diagram: TLS Exception Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Thread TLS Access"] --> B["Get Exception Deliver Function"]
    A --> C["Set Exception Deliver Function"]
  end
  subgraph "Code Entity Space"
    B --> D["GetFuncDeliverException"]
    C --> E["SetFuncDeliverException"]
    D --> F["TLS_OF_DELIVER_EXCEPTION"]
    E --> F
  end
```
*Sources: [engine/jni/arch/arm/gadget-asm_arm.s:27-43]()*

---

## ARM Assembly Trampolines and Stack Frame Crafting

Assembly trampolines bridge ART execution flows to ProbeDroid's C++ native instrumentation engine.

* `ComposeInstrumentGadgetTrampoline`: Preserves the link register (`lr`), invokes `ComposeInstrumentGadget`, and restores execution flow [engine/jni/arch/arm/gadget-asm_arm.s:46-54]().
* `ArtQuickInstrumentTrampoline`: Crafts the stack frame required when intercepting ART quick compiled methods. It pushes `r0`-`r3` and `lr`, allocates stack space, populates arguments for `ArtQuickInstrument`, invokes the instrumentation handler, and restores the stack layout [engine/jni/arch/arm/gadget-asm_arm.s:57-95]().
* `ArtQuickDeliverExceptionTrampoline`: Wraps the invocation of `ArtQuickDeliverException` [engine/jni/arch/arm/gadget-asm_arm.s:98-103]().

### Diagram: Trampoline Execution Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    AA["ART Quick Code Entrypoint"] --> AB["Method Interception"]
  end
  subgraph "Code Entity Space"
    AB --> AC["ArtQuickInstrumentTrampoline"]
    AC --> AD["ArtQuickInstrument"]
    AC --> AE["ArtQuickDeliverExceptionTrampoline"]
  end
```
*Sources: [engine/jni/arch/arm/gadget-asm_arm.s:46-103]()*

---

## ARM Marshalling (`InputMarshaller` and `OutputMarshaller`)

Method arguments and return values are marshalled according to the ARM calling convention by `InputMarshaller` and `OutputMarshaller` [engine/jni/arch/arm/gadget_arm.h:48-94]().

### Input Extraction
`InputMarshaller::Extract` processes an input type vector against the ARM register and stack layout [engine/jni/arch/arm/gadget_arm.cc:60-116](). 
* `r0` holds the `jmethodID` [engine/jni/arch/arm/gadget_arm.h:66-69]().
* `r1` holds the receiver object pointer [engine/jni/arch/arm/gadget_arm.h:61-64]().
* `r2` and `r3` hold subsequent arguments or primitive values.
* Stack arguments are accessed through `stack_` offset by `kStackAlignment = 4` [engine/jni/arch/arm/gadget_arm.h:56-72]().
* Handles primitives (`kTypeBoolean`, `kTypeByte`, `kTypeChar`, `kTypeShort`, `kTypeInt`, `kTypeFloat`, `kTypeLong`, `kTypeDouble`) and object references (`kTypeObject`) [engine/jni/arch/arm/gadget_arm.cc:63-115]().

### Output Injection
`OutputMarshaller::Inject` stores return values and updates return format specifiers (`kNoData`, `kDwordInt`, `kDwordFloat`, `kQwordLong`, `kQwordDouble`) [engine/jni/arch/arm/gadget_arm.cc:118-148]().

### Diagram: Marshalling Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    FA["Extract Method Arguments"] --> FB["Inject Method Return Value"]
  end
  subgraph "Code Entity Space"
    FA --> FC["InputMarshaller::Extract"]
    FB --> FD["OutputMarshaller::Inject"]
    FC --> FE["r2"]
    FC --> FF["r3"]
    FC --> FG["stack_"]
  end
```
*Sources: [engine/jni/arch/arm/gadget_arm.cc:60-148](), [engine/jni/arch/arm/gadget_arm.h:48-94]()*

---

## Runtime Stack Trace Interception

To prevent infinite recursion or unwanted tracing noise during internal engine operations, ProbeDroid patches the prologue of `Thread::CreateInternalStackTrace`.

* `CloseRuntimeStackTrace`: Copies the first 8 bytes of `g_create_internal_stack_trace` into `g_prologue_original_stack_trace`, then overwrites the prologue with `g_prologue_hooked_stack_trace` (`mov r0, #0; bx lr`) [engine/jni/arch/arm/gadget_arm.cc:37-52]().
* `OpenRuntimeStackTrace`: Restores the original instructions from `g_prologue_original_stack_trace` [engine/jni/arch/arm/gadget_arm.cc:54-58]().

*Sources: [engine/jni/arch/arm/gadget_arm.cc:37-58]()*

---

# Page: Java Instrumentation API

# Java Instrumentation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/bridge/org_probedroid_Instrument.cc](engine/jni/bridge/org_probedroid_Instrument.cc)
- [engine/jni/bridge/org_probedroid_Instrument.h](engine/jni/bridge/org_probedroid_Instrument.h)
- [engine/src/org/probedroid/Instrument.java](engine/src/org/probedroid/Instrument.java)
- [engine/src/org/probedroid/support/MethodBundle.java](engine/src/org/probedroid/support/MethodBundle.java)

</details>



The `org.probedroid` API jar provides the analyst-facing Java interface for ProbeDroid. Built from `engine/src`, it defines the base classes required to build analysis APKs and communicate with the native execution engine via JNI bindings located in `engine/jni/bridge/org_probedroid_Instrument.cc` [engine/jni/bridge/org_probedroid_Instrument.cc:39-42](). 

This page provides a high-level overview of the Java Instrumentation API components and their interaction with the native bridge.

```mermaid
graph TD
  AnalysisAPK["Analysis APK Module"] -->|extends| InstrumentClass["org.probedroid.Instrument"]
  InstrumentClass -->|invokes| NativeBridge["instrumentMethodNative(...)"]
  NativeBridge -->|bridged by| JNIImplementation["Java_org_probedroid_Instrument_instrumentMethodNative"]
  MethodBundleClass["org.probedroid.support.MethodBundle"] -->|supplies callbacks| NativeBridge
  MethodBundleClass -->|defines| BeforeMethod["beforeMethodExecute(Object[])"]
  MethodBundleClass -->|defines| AfterMethod["afterMethodExecute(Object)"]
```
Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:39-42](), [engine/src/org/probedroid/Instrument.java:31-33](), [engine/src/org/probedroid/support/MethodBundle.java:51-114]()

---

## 4.1. Instrument Base Class

The `org.probedroid.Instrument` abstract class serves as the primary entry point for analysts defining custom instrumentation routines [engine/src/org/probedroid/Instrument.java:28-57](). Analysts inherit from this class to manage application lifecycle events and register method hooks [engine/src/org/probedroid/Instrument.java:31-33]().

Key responsibilities of `Instrument` include:
* **Lifecycle Hooks**: Providing `onApplicationStart()` and `onApplicationStop()` callbacks to initialize and finalize profiling tasks [engine/src/org/probedroid/Instrument.java:156-168]().
* **Native Library Loading**: Loading the core native library via `prepareNativeBridge(String)` [engine/src/org/probedroid/Instrument.java:80-82]().
* **Method Registration & Exception Translation**: Validating registration parameters and mapping native error codes (`ERR_EMPTY_STRING`, `ERR_CLASS_NOT_FOUND`, `ERR_NO_SUCH_METHOD`, `ERR_ABNORMAL_BUNDLE`) to standard Java exceptions (`ClassNotFoundException`, `NoSuchMethodException`, `IllegalArgumentException`) [engine/src/org/probedroid/Instrument.java:60-64,114-153]().

```mermaid
graph TD
  InstrumentCall["instrumentMethod(...)"] -->|calls native| NativeCall["instrumentMethodNative(...)"]
  NativeCall -->|returns status code| StatusSwitch["switch(stat)"]
  StatusSwitch -->|ERR_EMPTY_STRING| ExArg["throw new IllegalArgumentException(...)"]
  StatusSwitch -->|ERR_ABNORMAL_BUNDLE| ExBundle["throw new IllegalArgumentException(...)"]
  StatusSwitch -->|ERR_CLASS_NOT_FOUND| ExClass["throw new ClassNotFoundException()"]
  StatusSwitch -->|ERR_NO_SUCH_METHOD| ExMethod["throw new NoSuchMethodException(...)"]
```
Sources: [engine/src/org/probedroid/Instrument.java:58-173]()

For deep technical details, see [Instrument Base Class](#4.1).

---

## 4.2. MethodBundle Gadgets

The `org.probedroid.support.MethodBundle` abstract class defines the contract for individual method interception gadgets [engine/src/org/probedroid/support/MethodBundle.java:26-51](). Analysts implement this class to specify pre-execution and post-execution behavior [engine/src/org/probedroid/support/MethodBundle.java:27-30]().

Key features provided by `MethodBundle`:
* **Interception Flags**: `mInterceptBefore` and `mInterceptAfter` determine whether the engine intercepts execution prior to method invocation, after return, or both [engine/src/org/probedroid/support/MethodBundle.java:51-66]().
* **Boxed Argument Manipulation**: `beforeMethodExecute(Object[] inputs)` receives target arguments boxed as `java.lang.Object`, allowing analysts to inspect values, modify array elements, or replace arguments entirely [engine/src/org/probedroid/support/MethodBundle.java:69-90]().
* **Return Value Interception**: `afterMethodExecute(Object output)` provides access to the method return value (or `null` for void methods) for inspection or post-processing [engine/src/org/probedroid/support/MethodBundle.java:109-113]().

For details, see [MethodBundle Gadgets](#4.2).

Sources: [engine/src/org/probedroid/support/MethodBundle.java:51-114]()

---

## 4.3. JNI Bridge Internals

The JNI bridge layer connects the Java-level `Instrument` class to the native engine implemented in `libProbeDroid.so`. Its primary implementation resides in `Java_org_probedroid_Instrument_instrumentMethodNative` [engine/jni/bridge/org_probedroid_Instrument.cc:39-42]().

Key mechanisms handled by the JNI bridge:
* **Runtime Stack Trace Silencing**: Invokes `CloseRuntimeStackTrace()` to prevent ART from throwing unchecked `NULL` `ArtMethod` errors when dynamic hooks generate artificial stack traces [engine/jni/bridge/org_probedroid_Instrument.cc:43-50]().
* **Class and Method Resolution**: Resolves target classes via `g_ref_class_loader` and `g_meth_load_class`, and locates target methods using `GetMethodID` or `GetStaticMethodID` [engine/jni/bridge/org_probedroid_Instrument.cc:86-111]().
* **Exception Safety**: Utilizes `setjmp` (`g_save_ptr`) and exception delivery hooks (`ArtQuickDeliverExceptionTrampoline`) to safely catch resolution errors and restore control flow [engine/jni/bridge/org_probedroid_Instrument.cc:76-85]() [engine/jni/bridge/org_probedroid_Instrument.cc:113-114]().
* **Quick Code Entrypoint Patching**: Extracts original quick compiled code entrypoints from `ArtMethod` structures to configure trampolines [engine/jni/bridge/org_probedroid_Instrument.cc:116-118]().

For details, see [JNI Bridge Internals](#4.3).

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:39-151](), [engine/jni/bridge/org_probedroid_Instrument.h:25-54]()

---

# Page: Instrument Base Class

# Instrument Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/bridge/org_probedroid_Instrument.cc](engine/jni/bridge/org_probedroid_Instrument.cc)
- [engine/jni/bridge/org_probedroid_Instrument.h](engine/jni/bridge/org_probedroid_Instrument.h)
- [engine/src/org/probedroid/Instrument.java](engine/src/org/probedroid/Instrument.java)

</details>



## Purpose and Scope
The `org.probedroid.Instrument` class serves as the core abstract entry point for analysts writing custom instrumentation packages in ProbeDroid [engine/src/org/probedroid/Instrument.java:28-57](). It defines lifecycle callbacks (`onApplicationStart()` and `onApplicationStop()`) [engine/src/org/probedroid/Instrument.java:161-168](), handles native bridge initialization (`prepareNativeBridge()`) [engine/src/org/probedroid/Instrument.java:78-82](), and exposes the method instrumentation interface (`instrumentMethod()`) which translates native error codes into standard Java exceptions [engine/src/org/probedroid/Instrument.java:114-153]().

Sources: `engine/src/org/probedroid/Instrument.java:28-168`

---

## Lifecycle Callbacks and Native Bridge Preparation

Analysts must inherit from `org.probedroid.Instrument` as the primary class of their analysis package [engine/src/org/probedroid/Instrument.java:31-33](). The engine invokes lifecycle methods to mark application boundaries:

*   `onApplicationStart()`: Executed immediately after the target application process starts up and the analysis module is loaded. Analysts use this method to register instrumentation gadgets [engine/src/org/probedroid/Instrument.java:37-49,156-160]().
*   `onApplicationStop()`: Executed when the instrumented application terminates, allowing analysts to flush profiled data or perform finalization [engine/src/org/probedroid/Instrument.java:51-54,164-168]().
*   `prepareNativeBridge(String pathLib)`: Loads the native instrumentation library (`libProbeDroid.so`) into the runtime using `System.load(pathLib)` [engine/src/org/probedroid/Instrument.java:78-82]().

Sources: `engine/src/org/probedroid/Instrument.java:37-82,156-168`

---

## Method Instrumentation API and Error Code Translation

The `instrumentMethod` function validates inputs and registers callback bundles for target methods. When `instrumentMethodNative` returns a non-zero status code, `instrumentMethod` translates the raw integer error code into appropriate Java exceptions (`ClassNotFoundException`, `NoSuchMethodException`, or `IllegalArgumentException`) [engine/src/org/probedroid/Instrument.java:114-153]().

### Error Code Mapping Table

| Native Error Code Constant | Numerical Value | Thrown Java Exception / Behavior |
| :--- | :--- | :--- |
| `INSTRUMENT_OK` | `0` | Successful registration; no exception thrown [engine/src/org/probedroid/Instrument.java:60](). |
| `ERR_CLASS_NOT_FOUND` | `1` | `ClassNotFoundException` [engine/src/org/probedroid/Instrument.java:61,145-146](). |
| `ERR_NO_SUCH_METHOD` | `2` | `NoSuchMethodError` / `NoSuchMethodException` with method signature details [engine/src/org/probedroid/Instrument.java:62,147-151](). |
| `ERR_EMPTY_STRING` | `3` | `IllegalArgumentException` detailing missing arguments or class/method/signature strings [engine/src/org/probedroid/Instrument.java:63,121-141](). |
| `ERR_ABNORMAL_BUNDLE` | `4` | `IllegalArgumentException` indicating an invalid `MethodBundle` lacking necessary fields [engine/src/org/probedroid/Instrument.java:64,142-144](). |

```mermaid
graph TD
    subgraph "Java Space"
        A[Instrument.instrumentMethod] --> B[instrumentMethodNative]
    end
    subgraph "JNI Bridge Space"
        B -->|Returns jint stat| C{Check Status Code}
    end
    subgraph "Error Translation"
        C -->|ERR_EMPTY_STRING| D[IllegalArgumentException]
        C -->|ERR_ABNORMAL_BUNDLE| E[IllegalArgumentException]
        C -->|ERR_CLASS_NOT_FOUND| F[ClassNotFoundException]
        C -->|ERR_NO_SUCH_METHOD| G[NoSuchMethodException]
        C -->|INSTRUMENT_OK| H[Success]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Error Translation Flow from Native Layer to Java Exceptions.*

Sources: `engine/src/org/probedroid/Instrument.java:60-65,114-153`, `engine/jni/bridge/org_probedroid_Instrument.h:33-42`

---

## Native Bridge Implementation: `instrumentMethodNative`

The native counterpart `Java_org_probedroid_Instrument_instrumentMethodNative` is implemented in `engine/jni/bridge/org_probedroid_Instrument.cc`. Because instrumentation gadgets are injected dynamically without corresponding persistent `ArtMethod` metadata in standard tables, normal ART exception generation or stack trace traversal can trigger unchecked `NULL ArtMethod` faults [engine/jni/bridge/org_probedroid_Instrument.cc:39-48]().

To prevent crashes, the function executes several critical low-level safety steps:

1.  **Runtime Stack Trace Silencing**: Invokes `CloseRuntimeStackTrace()` to disable stack inspection during dynamic JNI interaction [engine/jni/bridge/org_probedroid_Instrument.cc:49]().
2.  **Argument Validation**: Checks for `nullptr` or empty class names, method names, signatures, or bundles [engine/src/org/probedroid/Instrument.java:114-153](), [engine/jni/bridge/org_probedroid_Instrument.cc:51-60]().
3.  **Exception Delivery Hooking**: Overrides the runtime's exception delivery function using `GetFuncDeliverException()` and `SetFuncDeliverException()` pointing to `ArtQuickDeliverExceptionTrampoline` [engine/jni/bridge/org_probedroid_Instrument.cc:76-79]().
4.  **Class and Method Resolution**: Uses `setjmp` (`g_save_ptr`) for non-local jumps on failure, calls `g_ref_class_loader` via `g_meth_load_class` to resolve target classes, and retrieves `jmethodID` via `GetMethodID` or `GetStaticMethodID` [engine/jni/bridge/org_probedroid_Instrument.cc:81-111]().
5.  **Method Bundle Inspection**: Inspects the passed `MethodBundle` object fields (`interceptBefore`, `interceptAfter`, `beforeMethodExecute`, `afterMethodExecute`) to verify callback methods [engine/jni/bridge/org_probedroid_Instrument.cc:120-149]().

```mermaid
graph TD
    subgraph "org_probedroid_Instrument.cc"
        JNI_Start[Java_org_probedroid_Instrument_instrumentMethodNative] --> CloseTrace[CloseRuntimeStackTrace]
        CloseTrace --> ValArgs[Validate String Parameters & Bundle]
        ValArgs --> HookExc[SetFuncDeliverException to ArtQuickDeliverExceptionTrampoline]
        HookExc --> SetJmp[setjmp g_save_ptr]
        SetJmp --> LoadCls[Env->CallObjectMethod g_ref_class_loader loadClass]
        LoadCls --> ResMeth[GetMethodID or GetStaticMethodID]
        ResMeth --> ExtBundle[Inspect MethodBundle fields: interceptBefore/After]
        ExtBundle --> GetEntry[ArtMethod GetEntryPointFromQuickCompiledCode]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Execution flow of `instrumentMethodNative` establishing interception hooks and resolving target methods.*

Sources: `engine/jni/bridge/org_probedroid_Instrument.cc:39-151`, `engine/jni/bridge/org_probedroid_Instrument.h:48-49`

---

# Page: MethodBundle Gadgets

# MethodBundle Gadgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/bridge/org_probedroid_Instrument.cc](engine/jni/bridge/org_probedroid_Instrument.cc)
- [engine/jni/bridge/org_probedroid_Instrument.h](engine/jni/bridge/org_probedroid_Instrument.h)
- [engine/src/org/probedroid/Instrument.java](engine/src/org/probedroid/Instrument.java)
- [engine/src/org/probedroid/support/MethodBundle.java](engine/src/org/probedroid/support/MethodBundle.java)

</details>



This page details `org.probedroid.support.MethodBundle`, the core abstract class that analysts inherit to implement method-level instrumentation logic in ProbeDroid. It covers interception configuration flags (`interceptBefore` and `interceptAfter`), callback execution contracts (`beforeMethodExecute(Object[])` and `afterMethodExecute(Object)`), boxed argument mutation semantics, and how the native bridge (`instrumentMethodNative`) resolves and validates these bundles.

Sources: `[engine/src/org/probedroid/support/MethodBundle.java:26-50](), [engine/jni/bridge/org_probedroid_Instrument.cc:39-42]()`

---

## 1. MethodBundle Class Structure and Interception Flags

The `MethodBundle` class serves as the blueprint for method interception. When defining a custom instrumentation gadget, analysts extend `MethodBundle` and pass boolean flags to the constructor to specify whether the framework should intercept the target method before execution, after execution, or both.

```java
public abstract class MethodBundle {
    private final boolean mInterceptBefore;
    private final boolean mInterceptAfter;

    public MethodBundle(boolean interceptBefore, boolean interceptAfter) {
        mInterceptBefore = interceptBefore;
        mInterceptAfter = interceptAfter;
    }
    // ...
}
```
*Sources: `[engine/src/org/probedroid/support/MethodBundle.java:51-66]()`*

When an analyst registers a method via `Instrument.instrumentMethod()`, the native engine (`Java_org_probedroid_Instrument_instrumentMethodNative`) inspects the `MethodBundle` instance using JNI reflection to extract these boolean flags and resolve the respective callback methods.

```cpp
jclass clazz_bundle = env->GetObjectClass(bundle);

snprintf(sig, kBlahSizeMid, "%c", kSigBoolean);
jfieldID fld_before = env->GetFieldID(clazz_bundle, kFieldInterceptBefore, sig);
if (!fld_before)
    return org_probedroid_Instrument_ERR_ABNORMAL_BUNDLE;
jfieldID fld_after = env->GetFieldID(clazz_bundle, kFieldInterceptAfter, sig);
if (!fld_after)
    return org_probedroid_Instrument_ERR_ABNORMAL_BUNDLE;

jboolean before = env->GetBooleanField(bundle, fld_before);
jboolean after = env->GetBooleanField(bundle, fld_after);
```
*Sources: `[engine/jni/bridge/org_probedroid_Instrument.cc:123-135]()`*

Sources: `[engine/src/org/probedroid/support/MethodBundle.java:51-66](), [engine/jni/bridge/org_probedroid_Instrument.cc:123-135]()`

---

## 2. Callback Contracts: `beforeMethodExecute` and `afterMethodExecute`

Once the native engine intercepts a method invocation, it marshals the execution context into Java objects and invokes the configured callbacks on the `MethodBundle` instance.

### `beforeMethodExecute(Object[] inputs)`
* **Contract**: Intercepts the target method before its actual code executes.
* **Semantics**: All arguments passed to the target method—including primitives, which are automatically boxed into their corresponding wrapper classes (e.g., `java.lang.Integer`, `java.lang.Boolean`)—are supplied inside a `java.lang.Object[]` array.
* **Mutation**: Analysts can cast elements to their expected types, inspect their values, modify internal object states, or replace elements entirely within the `inputs` array. Changes to the array propagate to the target method when execution resumes.

```java
@Override
public void beforeMethodExecute(Object[] inputs) {
    String str = (String) inputs[0];
    Log.d("My Instrument", str);
    inputs[0] = new String("Hack");
}
```
*Sources: `[engine/src/org/probedroid/support/MethodBundle.java:68-90]()`*

### `afterMethodExecute(Object output)`
* **Contract**: Intercepts the return value after the target method finishes executing but before control returns to the caller.
* **Semantics**: The return value is boxed as a `java.lang.Object` (or passed as `null` if the target method returns `void`).
* **Mutation**: Analysts can inspect or modify the returned object, or replace it by returning/mutating the reference (note that modifying mutable objects affects the caller directly).

```java
@Override
public void afterMethodExecute(Object object) {
    StringBuffer sb = (StringBuffer) object;
    sb.append(" Hack Again");
}
```
*Sources: `[engine/src/org/probedroid/support/MethodBundle.java:92-114]()`*

Sources: `[engine/src/org/probedroid/support/MethodBundle.java:68-114]()`

---

## 3. Native Bridge Resolution and Error Handling

The JNI bridge function `Java_org_probedroid_Instrument_instrumentMethodNative` ties the Java-layer `MethodBundle` to the native hooking infrastructure (`gadget.h`). It resolves method signatures for `beforeMethodExecute` and `afterMethodExecute` dynamically.

```cpp
jmethodID meth_before = nullptr, meth_after = nullptr;
if (before) {
    snprintf(sig, kBlahSizeMid, "(%c%s)%c", kSigArray, kSigObjectObject, kSigVoid);
    meth_before = env->GetMethodID(clazz_bundle, kFuncBeforeMethodExecute, sig);
    if (!meth_before)
        return org_probedroid_Instrument_ERR_ABNORMAL_BUNDLE;
}
if (after) {
    snprintf(sig, kBlahSizeMid, "(%s)%c", kSigObjectObject, kSigVoid);
    meth_after = env->GetMethodID(clazz_bundle, kFuncAfterMethodExecute, sig);
    if (!meth_after)
        return org_probedroid_Instrument_ERR_ABNORMAL_BUNDLE;
}
```
*Sources: `[engine/jni/bridge/org_probedroid_Instrument.cc:136-149]()`*

### Error Codes
If a `MethodBundle` is malformed or lacks necessary fields/methods, the native bridge returns specific error codes that `Instrument.instrumentMethod()` translates into Java exceptions:

| Native Error Code (`int`) | Corresponding Java Exception | Description |
| :--- | :--- | :--- |
| `ERR_EMPTY_STRING` (`3`) | `IllegalArgumentException` | Class name, method name, signature, or bundle is `null` or empty. |
| `ERR_ABNORMAL_BUNDLE` (`4`) | `IllegalArgumentException` | Bundle lacks `mInterceptBefore`, `mInterceptAfter`, or required callback methods. |
| `ERR_CLASS_NOT_FOUND` (`1`) | `ClassNotFoundException` | Target class could not be resolved via `ClassLoader.loadClass()`. |
| `ERR_NO_SUCH_METHOD` (`2`) | `NoSuchMethodException` | Target method ID could not be resolved with the given signature. |

*Sources: `[engine/src/org/probedroid/Instrument.java:60-64]`, `[engine/src/org/probedroid/Instrument.java:120-152]`, `[engine/jni/bridge/org_probedroid_Instrument.h:33-42]()`*

---

## 4. Architectural Diagrams

### Diagram: Natural Language Space to Code Entity Space (`MethodBundle` Resolution)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Analyst Custom Gadget"] --> B["MethodBundle Configuration"]
        B --> C["Pre-Execution Interception"]
        B --> D["Post-Execution Interception"]
    end

    subgraph "Code Entity Space"
        B --> E["org.probedroid.support.MethodBundle"]
        E --> F["mInterceptBefore"]
        E --> G["mInterceptAfter"]
        E --> H["beforeMethodExecute(Object[])"]
        E --> I["afterMethodExecute(Object)"]
        
        J["org.probedroid.Instrument.instrumentMethod"] --> K["Java_org_probedroid_Instrument_instrumentMethodNative"]
        K --> L["engine/jni/bridge/org_probedroid_Instrument.cc"]
        L --> F
        L --> G
        L --> H
        L --> I
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: `[engine/src/org/probedroid/support/MethodBundle.java:51-114](), [engine/jni/bridge/org_probedroid_Instrument.cc:120-149]()`*

### Diagram: Boxed Argument Flow and Mutation Semantics

```mermaid
graph TD
    subgraph "Execution Pipeline"
        P1["Target Method Invocation"] --> P2["MarshallingYard::Launch"]
        P2 --> P3["Box Primitives into java.lang.Object[]"]
        P3 --> P4["MethodBundle.beforeMethodExecute(Object[])"]
        P4 --> P5["Input Mutation / Replacement"]
        P5 --> P6["libffi InvokeOrigin (Execute Target Method)"]
        P6 --> P7["Capture Return Value (Boxed Object)"]
        P7 --> P8["MethodBundle.afterMethodExecute(Object)"]
        P8 --> P9["Output Return to Caller"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: `[engine/src/org/probedroid/support/MethodBundle.java:68-114](), [engine/jni/bridge/org_probedroid_Instrument.cc:39-151]()`*

---

# Page: JNI Bridge Internals

# JNI Bridge Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/bridge/org_probedroid_Instrument.cc](engine/jni/bridge/org_probedroid_Instrument.cc)
- [engine/jni/bridge/org_probedroid_Instrument.h](engine/jni/bridge/org_probedroid_Instrument.h)
- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/src/org/probedroid/Instrument.java](engine/src/org/probedroid/Instrument.java)

</details>



## Purpose and Scope
This page details the implementation of the JNI bridge between the Java-space analysis package (`org.probedroid.Instrument`) and the native instrumentation engine (`libProbeDroid.so`). It covers the native function `Java_org_probedroid_Instrument_instrumentMethodNative`, how ProbeDroid resolves target classes and methods without triggering ART runtime crashes, runtime stack trace silencing, `MethodBundleNative` lifecycle object creation, quick compiled code entrypoint rewriting, and the complete error code mapping table.

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:39-151](), [engine/src/org/probedroid/Instrument.java:114-172]()

---

## 1. JNI Bridge Entrypoint & Control Flow

When an analysis module calls `instrumentMethod` from Java [engine/src/org/probedroid/Instrument.java:114-119](), control delegates to the native function `Java_org_probedroid_Instrument_instrumentMethodNative` in `libProbeDroid.so` [engine/jni/bridge/org_probedroid_Instrument.cc:39-42]().

```mermaid
graph TD
    subcode["Java_org_probedroid_Instrument_instrumentMethodNative"]
    JavaCall["Instrument.instrumentMethod(...)"] --> JNIBridge["Java_org_probedroid_Instrument_instrumentMethodNative"]
    JNIBridge --> Silencing["CloseRuntimeStackTrace()"]
    Silencing --> Validate["Validate String Parameters & Bundle"]
    Validate --> HookExc["SetFuncDeliverException(ArtQuickDeliverExceptionTrampoline)"]
    HookExc --> ResolveClass["env->CallObjectMethod(g_ref_class_loader, g_meth_load_class)"]
    ResolveClass --> ResolveMeth["env->GetMethodID / GetStaticMethodID"]
    ResolveMeth --> GetEntry["art::ArtMethod::GetEntryPointFromQuickCompiledCode"]
    GetEntry --> BuildBundle["Construct MethodBundleNative"]
```
*Figure 1: Control flow bridging Java instrumentation requests to native ART structures.*

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:39-118](), [engine/src/org/probedroid/Instrument.java:114-119]()

---

## 2. Runtime Stack Trace Silencing & Exception Detouring

Because ProbeDroid dynamically injects gadgets into methods that lack corresponding entries in standard ART metadata structures (e.g., standard `ArtMethod` debug info or formal compiled roots), standard exception handling or error logging attempts by the Android Runtime trigger null pointer dereferences or unhandled `ArtMethod` verification errors during stack unwinding [engine/jni/bridge/org_probedroid_Instrument.cc:43-48]().

### Silencing Mechanism
1. **`CloseRuntimeStackTrace()`**: Invoked immediately upon entering the JNI boundary to disable runtime stack trace formatting for unrecorded methods [engine/jni/bridge/org_probedroid_Instrument.cc:49]().
2. **Exception Delivery Hooking**: During class or method resolution (such as when `loadClass` fails or a class cannot be resolved), ART attempts a backward stack trace. ProbeDroid overrides the exception delivery routine using `GetFuncDeliverException` and replaces it with `ArtQuickDeliverExceptionTrampoline` via `SetFuncDeliverException` [engine/jni/bridge/org_probedroid_Instrument.cc:76-79]().
3. **`setjmp` / `longjmp` Recovery**: A nonlocal jump checkpoint is set using `setjmp(g_save_ptr)` [engine/jni/bridge/org_probedroid_Instrument.cc:82](). If resolution fails (e.g., `ClassNotFoundException`), control flow safely jumps back, restores the original exception delivery function, and returns `org_probedroid_Instrument_ERR_CLASS_NOT_FOUND` [engine/jni/bridge/org_probedroid_Instrument.cc:82-85]().

```mermaid
graph TD
    subcode["Exception Redirection Mechanism"]
    TryLoad["Try Resolve Class/Method"] --> CheckErr{Error Occurred?}
    CheckErr -- Yes --> Jump["longjmp via g_save_ptr"]
    Jump --> Restore["Restore Original Deliver Exception"]
    Restore --> ReturnErr["Return Error Code to Java"]
    CheckErr -- No --> Success["Proceed with Instrumentation"]
```
*Figure 2: Exception detouring and recovery flow during method resolution.*

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:43-85](), [engine/jni/bridge/org_probedroid_Instrument.cc:107-114]()

---

## 3. Class and Method Resolution

Once safety wrappers are established, the bridge resolves the target class using the cached bootstrap class loader (`g_ref_class_loader`) and `loadClass` method ID (`g_meth_load_class`) [engine/jni/bridge/org_probedroid_Instrument.cc:86-88]().

* **Class Name Normalization**: Class descriptors are normalized by converting dot separators (`.`) into slash separators (`/`) [engine/jni/bridge/org_probedroid_Instrument.cc:90-98]().
* **Method ID Lookup**: Depending on the `is_static` boolean flag, the engine queries either `env->GetStaticMethodID(...)` or `env->GetMethodID(...)` [engine/jni/bridge/org_probedroid_Instrument.cc:101-105]().
* **Error Handling**: If `meth_tge` is null, the pending JNI exception is cleared, the original exception delivery mechanism is restored, and `org_probedroid_Instrument_ERR_NO_SUCH_METHOD` is returned [engine/jni/bridge/org_probedroid_Instrument.cc:107-111]().

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:86-114]()

---

## 4. MethodBundleNative Construction & Quick Code Rewriting

After successfully resolving the target `jmethodID`, the native engine retrieves its original quick compiled code entrypoint and inspects the analysis bundle passed from the Java layer [engine/jni/bridge/org_probedroid_Instrument.cc:116-149]().

### Quick Code Entrypoint Extraction
The `jmethodID` is cast to an `art::ArtMethod*`, and its original execution entrypoint is fetched using `art::ArtMethod::GetEntryPointFromQuickCompiledCode(art_meth)` [engine/jni/bridge/org_probedroid_Instrument.cc:117-118]().

### MethodBundleNative Fields
The `MethodBundleNative` C++ class encapsulates the instrumentation metadata required by the engine's gadget architecture [engine/jni/gadget.h:71-98]():
* `is_static_`: Flag indicating static vs. instance method [engine/jni/gadget.h:78]()
* `clazz_`: Target class local/global reference [engine/jni/gadget.h:81]()
* `bundle_`: Reference to the `MethodBundle` Java object [engine/jni/gadget.h:82]()
* `meth_before_exec_`: `jmethodID` for `beforeMethodExecute` callback [engine/jni/gadget.h:83]()
* `meth_after_exec_`: `jmethodID` for `afterMethodExecute` callback [engine/jni/gadget.h:84]()
* `quick_code_entry_origin_`: Original quick code entry point address [engine/jni/gadget.h:85]()
* `type_inputs_` / `type_output_`: Parsed signature types and layout widths [engine/jni/gadget.h:75](), [engine/jni/gadget.h:80]()

Sources: [engine/jni/bridge/org_probedroid_Instrument.cc:116-149](), [engine/jni/gadget.h:71-98]()

---

## 5. Error Code Architecture & Exception Translation

The JNI bridge communicates status back to `org.probedroid.Instrument.instrumentMethod` [engine/src/org/probedroid/Instrument.java:118-153]() via integer error codes defined in both C headers [engine/jni/bridge/org_probedroid_Instrument.h:33-42]() and Java fields [engine/src/org/probedroid/Instrument.java:60-64]().

### Error Code Table

| Code | Constant Name (C & Java) | Numeric Value | Description / Trigger Condition |
| :--- | :--- | :---: | :--- |
| `0` | `INSTRUMENT_OK` | `0` | Instrumentation registered successfully [engine/src/org/probedroid/Instrument.java:60](), [engine/jni/bridge/org_probedroid_Instrument.h:34]() |
| `1` | `ERR_CLASS_NOT_FOUND` | `1` | Target class cannot be resolved via `loadClass` [engine/src/org/probedroid/Instrument.java:61](), [engine/jni/bridge/org_probedroid_Instrument.h:36]() |
| `2` | `ERR_NO_SUCH_METHOD` | `2` | Target method ID cannot be resolved with the given signature [engine/src/org/probedroid/Instrument.java:62](), [engine/jni/bridge/org_probedroid_Instrument.h:38]() |
| `3` | `ERR_EMPTY_STRING` | `3` | One or more required string parameters or bundles are null/empty [engine/src/org/probedroid/Instrument.java:63](), [engine/jni/bridge/org_probedroid_Instrument.h:40]() |
| `4` | `ERR_ABNORMAL_BUNDLE` | `4` | `MethodBundle` lacks mandatory fields or callback methods [engine/src/org/probedroid/Instrument.java:64](), [engine/jni/bridge/org_probedroid_Instrument.h:42]() |

### Exception Translation in Java
When `instrumentMethodNative` returns a non-zero status code, `org.probedroid.Instrument` maps the code to appropriate Java exceptions (`ClassNotFoundException`, `NoSuchMethodException`, or `IllegalArgumentException`) with descriptive error messages [engine/src/org/probedroid/Instrument.java:120-153]().

Sources: [engine/jni/bridge/org_probedroid_Instrument.h:33-42](), [engine/src/org/probedroid/Instrument.java:60-64](), [engine/src/org/probedroid/Instrument.java:120-153]()

---

# Page: Vendored Dependencies and Shared Utilities

# Vendored Dependencies and Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/art/runtime/mirror/art_method-inl.h](android/art/runtime/mirror/art_method-inl.h)
- [android/art/runtime/mirror/art_method.h](android/art/runtime/mirror/art_method.h)
- [common/globals.h](common/globals.h)
- [common/libffi/src/arm/ffi.c](common/libffi/src/arm/ffi.c)
- [common/libffi/src/arm/ffitarget.h](common/libffi/src/arm/ffitarget.h)
- [common/libffi/src/arm/sysv.S](common/libffi/src/arm/sysv.S)

</details>



ProbeDroid relies on several vendored third-party subtrees and a robust common helper layer to bridge the gap between user-space native injection and private Android Runtime (ART) internals. These components provide platform-independent type definitions, foreign function interface capabilities for arbitrary method re-invocations, and structural layouts of ART runtime objects essential for method interception.

## Overview of Dependencies and Shared Utilities

The dependency architecture is partitioned into three principal segments:
1. **AOSP ART Runtime Headers (`android/art/runtime/`)**: Provides structural headers for `ArtMethod` and mirror objects, allowing the native engine to manipulate quick code entrypoints and resolve private runtime states.
2. **libffi Integration (`common/libffi/`)**: Delivers foreign function interface primitives (`ffi_call`, `ffi_prep_cif`) to marshal arguments and re-invoke original instrumented methods across ARM and x86 architectures.
3. **Common Utilities (`common/`)**: Establishes global configuration constants (`[common/globals.h:1-64]()`), IPC symbols, logging macros, and RAII wrappers used across launcher and engine modules.

```mermaid
graph TD
    ProbeCore["ProbeDroid Native Engine"] --> ArtHeaders["AOSP ART Headers\nandroid/art/runtime/mirror/art_method.h"]
    ProbeCore --> Libffi["libffi Subtree\ncommon/libffi/src/ffi.c"]
    ProbeCore --> CommonUtils["Common Utilities\ncommon/globals.h"]

    ArtHeaders --> ArtMethodCode["ArtMethod::GetEntryPointFromQuickCompiledCode\n[android/art/runtime/mirror/art_method-inl.h:27-30]()"]
    Libffi --> FfiCallCode["ffi_call\n[common/libffi/src/arm/ffi.c:154-192]()"]
    CommonUtils --> GlobalsCode["Globals & IPC Keys\n[common/globals.h:50-54]()"]
```
Sources: `common/globals.h:1-64()`, `common/libffi/src/arm/ffi.c:1-241()`, `android/art/runtime/mirror/art_method.h:1-89()`

---

## 5.1. AOSP ART Runtime Headers

To interact with Android 5.0's internal ART structures without relying on unstable platform symbols, ProbeDroid vendors specific ART runtime headers under `android/art/runtime/`. These headers define memory layouts for `ArtMethod`, mirror objects (`Object`, `String`, `Array`), indirect reference tables (`IndirectReferenceTable`), and JNI extension structures (`JNIEnvExt`).

For full details on private ART state manipulation, quick code entrypoint rewriting, and memory layout definitions, see [AOSP ART Runtime Headers](#5.1).

Sources: `android/art/runtime/mirror/art_method.h:1-89()`, `android/art/runtime/mirror/art_method-inl.h:1-39()`

---

## 5.2. libffi Integration

Because intercepted Java methods can feature arbitrary parameter counts and signatures, the native engine utilizes a vendored copy of `libffi` located in `common/libffi/`. This subtree supplies architecture-specific assembly routines (`[common/libffi/src/arm/sysv.S:1-270]()`) and C support layers (`[common/libffi/src/arm/ffi.c:1-241]()`) to construct call interface descriptions (`ffi_cif`) and execute foreign function calls (`ffi_call`).

```mermaid
graph TD
    MarshallingYard["MarshallingYard::Launch"] --> PrepCif["ffi_prep_cif"]
    PrepCif --> MachDep["ffi_prep_cif_machdep\n[common/libffi/src/arm/ffi.c:111-149]()"]
    MachDep --> FfiCall["ffi_call\n[common/libffi/src/arm/ffi.c:154-192]()"]
    FfiCall --> SysvCall["ffi_call_SYSV\n[common/libffi/src/arm/sysv.S:145-223]()"]
    SysvCall --> OriginMethod["Original ART Method Execution"]
```
Sources: `common/libffi/src/arm/ffi.c:1-241()`, `common/libffi/src/arm/sysv.S:1-270()`

For details on directory layouts (`include/`, `linux-arm/`, `linux-x86/`, `src/`), per-architecture configurations, and invocation mechanics, see [libffi Integration](#5.2).

Sources: `common/libffi/src/arm/ffi.c:1-241()`, `common/libffi/src/arm/sysv.S:1-270()`

---

## 5.3. Common Utilities

The `common/` directory provides shared constants, status codes, IPC keys (`[common/globals.h:50-54]()`), and helper wrappers used across both the process launcher and the native instrumentation engine. Key elements include global page and buffer configurations (`[common/globals.h:31-48]()`), procedure success/failure enumerations (`[common/globals.h:59-63]()`), logging macros, string formatting utilities, and RAII dynamic library loaders (`scoped_dl`).

For details on global definitions, logging and exception macros (`SYSERR`, `FINAL`), UTF conversion helpers, and RAII wrappers, see [Common Utilities](#5.3).

Sources: `common/globals.h:1-64()`

---

# Page: AOSP ART Runtime Headers

# AOSP ART Runtime Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/art/runtime/indirect_reference_table.h](android/art/runtime/indirect_reference_table.h)
- [android/art/runtime/jni_internal.h](android/art/runtime/jni_internal.h)
- [android/art/runtime/mirror/array-inl.h](android/art/runtime/mirror/array-inl.h)
- [android/art/runtime/mirror/array.h](android/art/runtime/mirror/array.h)
- [android/art/runtime/mirror/art_method-inl.h](android/art/runtime/mirror/art_method-inl.h)
- [android/art/runtime/mirror/art_method.h](android/art/runtime/mirror/art_method.h)
- [android/art/runtime/mirror/object.h](android/art/runtime/mirror/object.h)
- [android/art/runtime/mirror/string-inl.h](android/art/runtime/mirror/string-inl.h)
- [android/art/runtime/mirror/string.cc](android/art/runtime/mirror/string.cc)
- [android/art/runtime/mirror/string.h](android/art/runtime/mirror/string.h)

</details>



## Purpose and Scope

ProbeDroid vendors a subset of the Android Open Source Project (AOSP) Android Runtime (ART) internal headers under `android/art/runtime/` [android/art/runtime/mirror/object.h:1-39](). Because ART's internal data structures (such as method metadata, object layouts, and runtime environment extensions) are private, undocumented, and vary across Android releases, ProbeDroid creates lightweight mirror classes. These mirrored headers enable the native engine (`libProbeDroid.so`) to directly inspect and mutate private runtime state, rewrite quick compiled code entrypoints, decode managed strings efficiently, and bridge JNI environments without relying on public, restrictive NDK APIs.

Sources:
- [android/art/runtime/mirror/object.h:1-39]()

---

## ArtMethod and Quick Code Entrypoints

The core mechanism of ProbeDroid's method instrumentation relies on intercepting execution at the compiled method level. The `art::ArtMethod` class definition [android/art/runtime/mirror/art_method.h:26-87]() mirrors the exact memory layout of an ART method object on Android 5.0 (x86 and ARM eabi v7a). 

The critical field within `ArtMethod` is `entry_point_from_quick_compiled_code_`, which stores the native instruction address invoked when a compiled Java method is called. By using inline helpers defined in `art_method-inl.h`, the native instrumentation engine reads and overwrites this pointer to redirect control flow into ProbeDroid's assembly trampolines and instrumentation gadgets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Method Entrypoint Redirection"] --> B["ArtMethod Metadata Inspection"]
    end
    subgraph "Code Entity Space"
        C["art::ArtMethod"/.android/art/runtime/mirror/art_method.h:26-87.] --> D["art::ArtMethod::GetEntryPointFromQuickCompiledCode"/.android/art/runtime/mirror/art_method-inl.h:27-30.]
        C --> E["art::ArtMethod::SetEntryPointFromQuickCompiledCode"/.android/art/runtime/mirror/art_method-inl.h:32-36.]
        C --> F["entry_point_from_quick_compiled_code_"/.android/art/runtime/mirror/art_method.h:64-64.]
    end
    A --> C
    B --> D
```
*Figure 1: ART Method Structure to Code Entity Mapping*

Sources:
- [android/art/runtime/mirror/art_method.h:26-87]()
- [android/art/runtime/mirror/art_method-inl.h:27-36]()

---

## Mirror Object Layouts: Object, String, and Array

To inspect Java objects passed as arguments or returned by intercepted methods, ProbeDroid replicates the object header hierarchy of ART. 

### Object Layout
The base `art::Object` class [android/art/runtime/mirror/object.h:27-35]() defines the standard ART object prefix consisting of the heap reference class (`heapref_class_`) and monitor/hash-code information (`monitor_`).

### String and Array Layouts
`art::String` inherits from `art::Object` [android/art/runtime/mirror/string.h:27-45]() and mirrors the internal representation of `java.net.String` or `java.lang.String`. It contains a reference to a character array (`hearef_char_array_`), a character count (`count_`), a cached hash code (`hash_code_`), and an array offset (`offset_`). 

The helper function `String::ToModifiedUtf8` [android/art/runtime/mirror/string.cc:24-36]() extracts the underlying `art::Array` [android/art/runtime/mirror/array.h:41-55]() via `String::GetCharArray` [android/art/runtime/mirror/string-inl.h:31-34](), queries its capacity using `Array::GetCapacity` [android/art/runtime/mirror/array-inl.h:26-29](), retrieves the raw UTF-16 data pointer via `Array::GetData` [android/art/runtime/mirror/array-inl.h:31-34](), and converts it to a standard `std::string` using `ConvertUtf16ToModifiedUtf8` [android/art/runtime/mirror/string.cc:34-34]().

Sources:
- [android/art/runtime/mirror/object.h:27-35]()
- [android/art/runtime/mirror/string.h:27-45]()
- [android/art/runtime/mirror/string.cc:24-36]()
- [android/art/runtime/mirror/string-inl.h:26-35]()
- [android/art/runtime/mirror/array.h:41-55]()
- [android/art/runtime/mirror/array-inl.h:26-35]()

---

## Internal JNI and Reference Management (`JNIEnvExt` and `IndirectReferenceTable`)

Interacting with the Java Native Interface (JNI) inside the ART runtime requires access to extended thread and environment structures that are hidden from standard public headers.

### `JNIEnvExt`
`struct JNIEnvExt` [android/art/runtime/jni_internal.h:22-35]() extends the public `JNIEnv` struct. It exposes internal pointers including:
- `thread_`: A pointer to the underlying ART `Thread` object [android/art/runtime/jni_internal.h:25-25]().
- `jvm_`: A pointer to the JavaVM extension [android/art/runtime/jni_internal.h:28-28]().
- `local_ref_cookie_`: A cookie tracking local reference allocations [android/art/runtime/jni_internal.h:31-31]().
- `local_refs_table_`: A pointer to the thread's local indirect reference table [android/art/runtime/jni_internal.h:34-34]().

### `IndirectReferenceTable`
`struct IndirectReferenceTable` [android/art/runtime/indirect_reference_table.h:25-29]() provides mirroring for ART's internal reference table. It exposes methods to add (`Add`) [android/art/runtime/indirect_reference_table.h:27-27]() and remove (`Remove`) [android/art/runtime/indirect_reference_table.h:28-28()] object references directly within the runtime heap management tables, bypassing standard JNI handle overhead during high-frequency method interceptions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Extended JNI Environment Access"] --> B["Indirect Heap Reference Management"]
    end
    subgraph "Code Entity Space"
        C["struct JNIEnvExt"/.android/art/runtime/jni_internal.h:22-35.] --> D["thread_"/.android/art/runtime/jni_internal.h:25-25.]
        C --> E["jvm_"/.android/art/runtime/jni_internal.h:28-28.]
        C --> F["local_refs_table_"/.android/art/runtime/jni_internal.h:34-34.]
        G["struct IndirectReferenceTable"/.android/art/runtime/indirect_reference_table.h:25-29.] --> H["Add"/.android/art/runtime/indirect_reference_table.h:27-27.]
        G --> I["Remove"/.android/art/runtime/indirect_reference_table.h:28-28.]
    end
    A --> C
    B --> G
```
*Figure 2: JNI Extension and Reference Table Code Mapping*

Sources:
- [android/art/runtime/jni_internal.h:22-35]()
- [android/art/runtime/indirect_reference_table.h:25-29]()

---

# Page: libffi Integration

# libffi Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/libffi/linux-arm/ffi.h](common/libffi/linux-arm/ffi.h)
- [common/libffi/linux-arm/fficonfig.h](common/libffi/linux-arm/fficonfig.h)
- [common/libffi/src/arm/ffi.c](common/libffi/src/arm/ffi.c)
- [common/libffi/src/arm/ffitarget.h](common/libffi/src/arm/ffitarget.h)
- [common/libffi/src/arm/sysv.S](common/libffi/src/arm/sysv.S)
- [engine/jni/gadget_common.cc](engine/jni/gadget_common.cc)

</details>



## Purpose and Scope

This page details the integration, layout, and utilization of the vendored `libffi` library within ProbeDroid (`common/libffi`). Specifically, it covers the directory structure (`include/`, `linux-arm/`, `linux-x86/`, `src/`), architecture-specific configuration headers (`fficonfig.h` and `ffitarget.h`), and the invocation mechanism (`ffi_prep_cif` and `ffi_call`) used by the native instrumentation engine to dynamically re-invoke original methods with arbitrary signatures under different CPU architectures (ARM and x86).

Sources: 
- `common/libffi/linux-arm/fficonfig.h:1-160` []()
- `common/libffi/src/arm/ffi.c:1-193` []()

---

## Directory Layout of `common/libffi`

The ProbeDroid repository vendors `libffi` inside the `common/libffi/` directory to facilitate platform-independent foreign function calling and closure handling within the native runtime engine (`libProbeDroid.so`). 

The directory structure is organized as follows:
- `include/`: Contains public headers like `ffi.h`, `ffitarget.h`, and `ffi_real.h` defining the platform-agnostic interface.
- `linux-arm/`: Contains ARM-specific configuration files including `fficonfig.h` and architecture header overrides.
- `linux-x86/`: Contains x86-specific configuration files for the Android x86 runtime target.
- `src/`: Contains architecture-agnostic and architecture-specific source implementations (e.g., `src/arm/`, `src/x86/`).

```mermaid
graph TD
    Root["common/libffi"] --> Inc["include/"]
    Root --> LinArm["linux-arm/"]
    Root --> LinX86["linux-x86/"]
    Root --> Src["src/"]
    
    Inc --> FfiH["ffi.h & ffi_real.h"]
    LinArm --> ArmConfig["fficonfig.h & ffi.h"]
    LinX86 --> X86Config["fficonfig.h & ffi.h"]
    Src --> SrcArm["arm/ (ffi.c, sysv.S, ffitarget.h)"]
    Src --> SrcX86["x86/ (ffi.c, sysv.S, ffitarget.h)"]
```
*Figure 1: Directory Layout of Vendored libffi*

Sources:
- `common/libffi/linux-arm/ffi.h:1-11` []()
- `common/libffi/linux-arm/fficonfig.h:1-160` []()

---

## Per-Architecture Configuration (`fficonfig.h` and `ffitarget.h`)

`libffi` relies heavily on compile-time target configurations to establish calling conventions, argument passing rules, stack growth directions, and type alignments. 

- **Target Definitions**: `ffitarget.h` defines architecture-specific types such as `ffi_arg`, `ffi_sarg`, and ABI enums (e.g., `FFI_SYSV`) [common/libffi/src/arm/ffitarget.h:31-40](). It also enables closures (`#define FFI_CLOSURES 1`) and sets trampoline sizes (`#define FFI_TRAMPOLINE_SIZE 20`) [common/libffi/src/arm/ffitarget.h:44-45]().
- **Configuration Flags**: `fficonfig.h` defines preprocessor flags for system features available in the Android NDK environment, such as `HAVE_ALLOCA`, `HAVE_MEMCPY`, `HAVE_MMAP`, and sizing constants like `SIZEOF_DOUBLE` [common/libffi/linux-arm/fficonfig.h:24-119](). It also configures hidden symbol visibility attributes for internal routines:

```c
#ifdef HAVE_HIDDEN_VISIBILITY_ATTRIBUTE
#define FFI_HIDDEN __attribute__ ((visibility ("hidden")))
#else
#define FFI_HIDDEN
#endif
```
*(Cited from `common/libffi/linux-arm/fficonfig.h:147-159`)*

Sources:
- `common/libffi/src/arm/ffitarget.h:31-48` []()
- `common/libffi/linux-arm/fficonfig.h:1-160` []()

---

## Method Re-Invocation via `ffi_prep_cif` and `ffi_call`

Within ProbeDroid's native engine (`engine/jni/gadget_common.cc`), `libffi` primitives are used when marshaling arguments, bypassing standard method execution paths, or directly invoking native functions and original ART methods with dynamic signatures.

### Call Interface Preparation (`ffi_prep_cif`)
Before a function can be invoked, a Call Interface (`ffi_cif`) block must be prepared using `ffi_prep_cif` (or `ffi_prep_cif_machdep`). This process maps Java/JNI types to `ffi_type` descriptors (e.g., `ffi_type_pointer`, `ffi_type_sint64`), calculates stack byte requirements, and determines return value flags [common/libffi/src/arm/ffi.c:111-149]().

```mermaid
graph TD
    Start["MethodSignatureParser"] --> PrepCif["ffi_prep_cif()"]
    PrepCif --> MachDep["ffi_prep_cif_machdep()"]
    MachDep --> CalcBytes["Calculate cif->bytes & alignment"]
    MachDep --> SetFlags["Determine cif->flags & rtype"]
    SetFlags --> Ready["Ready for ffi_call()"]
```
*Fixture 2: Call Interface Preparation Pipeline*

Sources:
- `common/libffi/src/arm/ffi.c:111-149` []()
- `engine/jni/gadget_common.cc:35` []()

### Execution Pipeline (`ffi_call` and `ffi_call_SYSV`)
Once the `ffi_cif` and argument value arrays (`avalue`) are constructed, `ffi_call` executes the target function under the System V ABI:

```c
void ffi_call(ffi_cif *cif, void (*fn)(void), void *rvalue, void **avalue)
{
  extended_cif ecif;
  // ...
  ecif.cif = cif;
  ecif.avalue = avalue;
  // ...
  switch (cif->abi) 
    {
    case FFI_SYSV:
      ffi_call_SYSV(ffi_prep_args, &ecif, cif->bytes, cif->flags, ecif.rvalue, fn);
      break;
    // ...
    }
}
```
*(Cited from `common/libffi/src/arm/ffi.c:154-189`)*

The assembly helper `ffi_call_SYSV` (`common/libffi/src/arm/sysv.S`) performs the low-level register and stack manipulation:
1. Saves registers and allocates stack space based on `cif->bytes` [common/libffi/src/arm/sysv.S:147-154]().
2. Invokes `ffi_prep_args` to copy and align arguments onto the newly allocated stack frame [common/libffi/src/arm/sysv.S:157-162]().
3. Populates argument registers (`r0`-`r3` on ARM) and calls the target function pointer `fn` (`call_reg(ip)`) [common/libffi/src/arm/sysv.S:165-175]().
4. Extracts and returns the result according to the return type classification (`FFI_TYPE_INT`, `FFI_TYPE_DOUBLE`, etc.) [common/libffi/src/arm/sysv.S:180-216]().

Sources:
- `common/libffi/src/arm/ffi.c:154-192` []()
- `common/libffi/src/arm/sysv.S:145-223` []()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [common/except.h](common/except.h)
- [common/globals.h](common/globals.h)
- [common/log.cc](common/log.cc)
- [common/log.h](common/log.h)
- [common/logcat.cc](common/logcat.cc)
- [common/logcat.h](common/logcat.h)
- [common/macros.h](common/macros.h)
- [common/scoped_dl.h](common/scoped_dl.h)
- [common/stringprintf.cc](common/stringprintf.cc)
- [common/stringprintf.h](common/stringprintf.h)
- [common/utf-inl.h](common/utf-inl.h)
- [common/utf.cc](common/utf.cc)
- [common/utf.h](common/utf.h)

</details>



## Purpose and Scope
This page details the common utility layer of ProbeDroid located in `common/`. This layer provides foundational data types, IPC key definitions, assertion macros, logging and Android `logcat` streaming integration, formatted string utilities, modified UTF-8/UTF-16 character conversion routines, compilation control macros, and RAII wrappers for dynamic library loading (`dlopen`/`dlsym`). These utilities are shared across the launcher, the native instrumentation engine (`libProbeDroid.so`), and host-side tools.

---

## 5.1 Global Constants and IPC Keys (`globals.h`)
The `globals.h` header defines fundamental type aliases, sizing constants, system metrics, memory protection strings, and standard Inter-Process Communication (IPC) environment key strings used during injector-to-engine handshaking.

### Core Definitions
- **Primitive Aliases**: Defines `byte` (`uint8_t`), `word` (`intptr_t`), and `uword` (`uintptr_t`) [common/globals.h:31-33]().
- **Memory & Scale Constants**: Defines storage multipliers (`KB`, `MB`, `GB`), standard architecture page size (`kPageSize = 4096`), and buffer allocation sizes (`kBlahSize = 1024`, `kBlahSizeMid = 512`, `kBlahSizeTiny = 128`) [common/globals.h:35-47]().
- **IPC Keys**: Defines configuration keys passed via environment variables or startup arguments from the launcher to the target process [common/globals.h:49-54]():
  - `kKeyPathCoreLibrary` (`"PATH_LIB"`): Path to `libProbeDroid.so`.
  - `kKeyPathAnalysisModule` (`"PATH_MODULE"`): Path to the analysis dex/apk.
  - `kKeyNameMainClass` (`"NAME_CLASS"`): Fully qualified name of the instrumentation bootstrap class.
- **Execution Status**: Defines procedure return state flags `PROC_SUCC = 0` and `PROC_FAIL = 1` [common/globals.h:60-63]().

```mermaid
graph TD
    subcode["globals.h Constants & IPC"]
    A["globals.h"] --> B["Types: byte, word, uword"]
    A --> C["Sizes: kPageSize=4096, kBlahSize=1024"]
    A --> D["IPC Keys"]
    D --> D1["kKeyPathCoreLibrary: PATH_LIB"]
    D --> D2["kKeyPathAnalysisModule: PATH_MODULE"]
    D --> D3["kKeyNameMainClass: NAME_CLASS"]
    A --> E["Status: PROC_SUCC / PROC_FAIL"]

    style A fill:none,stroke:#333,stroke-width:2px
```
*Sources: [common/globals.h:1-63]()*

---

## 5.2 Compilation Control Macros (`macros.h`)
The `macros.h` header ports Chromium/AOSP utility macros to assist with compiler optimization hints, class design constraints, and bit manipulation [common/macros.h:1-60]().

- **`WARN_UNUSED`**: Expands to `__attribute__((warn_unused_result))` to enforce caller handling of return values [common/macros.h:25]().
- **`DISALLOW_COPY_AND_ASSIGN(TypeName)`**: Deletes the copy constructor and copy assignment operator [common/macros.h:27-31]().
- **`DISALLOW_IMPLICIT_CONSTRUCTORS(TypeName)`**: Deletes default, copy, and assignment constructors for static-only helper classes [common/macros.h:33-40]().
- **`PACKED(x)`**: Aligns and packs structures using `__attribute__ ((__aligned__(x), __packed__))` [common/macros.h:42]().
- **`LIKELY(x)` / `UNLIKELY(x)`**: Branch prediction hints wrapping `__builtin_expect` [common/macros.h:44-46]().
- **`CLZ(T x)`**: Template helper returning leading zeros using `__builtin_clz` or `__builtin_clzll` [common/macros.h:54-59]().

```mermaid
graph TD
    subcode["macros.h Compilation Helpers"]
    M["macros.h"] --> M1["Class Constraints: DISALLOW_COPY_AND_ASSIGN, DISALLOW_IMPLICIT_CONSTRUCTORS"]
    M --> M2["Compiler Directives: WARN_UNUSED, PACKED, ALWAYS_INLINE"]
    M --> M3["Branch Optimization: LIKELY, UNLIKELY"]
    M --> M4["Bit Manipulation: CLZ"]

    style M fill:none,stroke:#333,stroke-width:2px
```
*Sources: [common/macros.h:1-60]()*

---

## 5.3 Logging and Assertions (`log.h`, `logcat.h`)
ProbeDroid mirrors the AOSP logging subsystem, offering both standard error stream logging (`log.h`) and Android `logcat` integration (`logcat.h`) with severity filtering and `CHECK` assertion mechanisms.

### Severity Levels and Macros
- **Severities**: `VERBOSE`, `DEBUG`, `INFO`, `WARNING`, `ERROR`, `FATAL` [common/log.h:28]().
- **Logging Streams**:
  - `LOG(severity)`: Writes to `LogMessage` stream with file and line annotations [common/log.h:60]().
  - `PLOG(severity)`: Includes `strerror(errno)` output [common/log.h:61]().
  - `CAT(severity)`: Bridges log streams to Android logcat via `__android_log_print` with the tag `"ProbeDroid"` [common/logcat.h:32](), [common/logcat.cc:30-31](). If severity is `FATAL`, it logs termination and calls `exit(EXIT_FAILURE)` [common/logcat.cc:38-41]().
- **Assertions**:
  - `CHECK(x)`: Evaluates condition `x` under `UNLIKELY`, triggering a `FATAL` `LogMessage` on failure [common/log.h:31-34]().
  - `CHECK_EQ`, `CHECK_NE`, `CHECK_LE`, `CHECK_LT`, `CHECK_GE`, `CHECK_GT`: Uses `EagerEvaluator` to capture left-hand and right-hand expression values for precise diagnostic output upon failure [common/log.h:36-48](), [common/log.h:65-79]().

```mermaid
graph TD
    subcode["Logging Pipeline Architecture"]
    A["Log Macro: LOG / PLOG / CAT"] --> B["LogMessage / SpewCat"]
    B --> C{Severity == FATAL?}
    C -->|Yes| D["Print Error & exit(EXIT_FAILURE)"]
    C -->|No| E["Dispatch to stderr or Android logcat"]
    
    F["CHECK / CHECK_EQ"] --> G["EagerEvaluator"]
    G -->|Condition Fails| H["LogMessage (FATAL)"]

    style A fill:none,stroke:#333,stroke-width:2px
```
*Sources: [common/log.h:1-134](), [common/log.cc:1-65](), [common/logcat.h:24-57](), [common/logcat.cc:24-42]()*

---

## 5.4 String Formatting (`stringprintf.h`)
The `stringprintf` utility provides safe C++ string formatting using `vsnprintf` with dynamic buffer sizing, preventing buffer overflows [common/stringprintf.cc:21-80]().

- **`StringPrintf(const char* fmt, ...)`**: Formats variable arguments into a newly constructed `std::string` [common/stringprintf.h:25-26](), [common/stringprintf.cc:64-72]().
- **`StringAppendF(std::string* dst, const char* fmt, ...)`**: Appends formatted text to an existing string [common/stringprintf.h:28-30](), [common/stringprintf.cc:74-80]().
- **`StringAppendV(std::string* dst, const char* format, va_list ap)`**: Manages `va_list` safety using `va_copy` and a fallback heap buffer if formatting exceeds `kBlahSize` (1024 bytes) [common/stringprintf.cc:21-62]().

```mermaid
graph TD
    subcode["StringFormatting Flow"]
    SF["StringPrintf / StringAppendF"] --> SV["StringAppendV"]
    SV --> TC["vsnprintf with stack buffer (kBlahSize=1024)"]
    TC --> Fit{Fits in stack?}
    Fit -->|Yes| Append["Append to std::string"]
    Fit -->|No| Heap["Allocate dynamic heap buffer of required size"]
    Heap --> ReTry["vsnprintf with heap buffer & Append"]

    style SF fill:none,stroke:#333,stroke-width:2px
```
*Sources: [common/stringprintf.h:1-34](), [common/stringprintf.cc:1-80]()*

---

## 5.5 UTF Conversion Utilities (`utf.h`, `utf-inl.h`)
Art/Dalvik relies heavily on Modified UTF-8 encodings. The `common/` UTF utilities handle string length calculation and conversion between UTF-16 and Modified UTF-8.

- **`CountModifiedUtf8Chars(const char* utf8)`**: Iterates through a modified UTF-8 string accounting for 1-, 2-, and 3-byte variable-width character sequences [common/utf.cc:21-41]().
- **`ConvertUtf16ToModifiedUtf8(char* utf8_out, const uint16_t* utf16_in, size_t char_count)`**: Translates UTF-16 code units into null-terminated modified UTF-8 byte streams [common/utf.cc:43-61]().
- **`GetUtf16FromUtf8(const char** utf8_data_in)`**: Inline helper that parses variable-width UTF-8 bytes and decodes them into a `uint16_t` character [common/utf-inl.h:24-40]().

*Sources: [common/utf-inl.h:17-41](), [common/utf.cc:1-61]()*

---

## 5.6 RAII Wrappers and Exceptions (`scoped_dl.h`, `except.h`)
- **`ScopedDl`**: An RAII wrapper around dynamic library handles (`void*`). It ensures `dlclose()` is automatically invoked on destruction, preventing handle leaks [common/scoped_dl.h:34-69](). It provides a convenience `resolve(const char* symbol)` method wrapping `dlsym()` [common/scoped_dl.h:58-63]().
- **`BadProbe`**: Standard exception class inheriting from `std::exception`, thrown when probe injection or IPC communication encounters an irrecoverable failure [common/except.h:28-35]().

```mermaid
graph TD
    subcode["ScopedDl Lifecycle"]
    SD["ScopedDl Constructor (dlopen handle)"] --> Usage["Resolve symbols via resolve()"]
    Usage --> Destruct["ScopedDl Destructor / reset() called"]
    Destruct --> Close["dlclose(dl_) executed"]

    style SD fill:none,stroke:#333,stroke-width:2px
```
*Sources: [common/scoped_dl.h:34-69](), [common/except.h:28-35]()*

---

# Page: Building, Deploying and Examples

# Building, Deploying and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto.py](auto.py)
- [engine/jni/Android.mk](engine/jni/Android.mk)

</details>



## Purpose and Scope
This page provides a high-level overview of the build, compilation, and deployment workflow for ProbeDroid, alongside summaries of bundled instrumentation tools, target sample applications, and documentation assets. ProbeDroid relies on a combination of Android NDK (`ndk-build`), Ant, and orchestration scripts (`auto.py`) to build native binaries, the core instrumentation engine (`libProbeDroid.so`), and analysis JARs.

For detailed technical breakdowns, see the respective child pages:
- [Build System and auto.py](#6.1)
- [Example Instrument Tools](#6.2)
- [Sample Target Applications](#6.3)
- [Documentation Assets](#6.4)

---

## Build and Deployment Architecture

The build and deployment workflow is automated via Python orchestration scripts that drive `ndk-build`, Ant, and `adb` device migration [`auto.py:22-144](). The system compiles the native launcher, the native engine (`libProbeDroid.so`), and the instrumentation API JAR before pushing them to designated target directories on the device [`auto.py:60-144]().

```mermaid
graph TD
    subgraph "Build Phase"
        A[auto.py:main] -->|"--install"| B[compile_engine]
        B --> C["ndk-build (launcher/jni)"]
        B --> D["ndk-build (engine/jni)"]
        B --> E["ant compile & build-jar (engine)"]
    end
    subgraph "Deploy Phase"
        A -->|"--deploy"| F[deploy_engine_and_tool]
        F --> G["adb push launcher"]
        F --> H["adb push libProbeDroid.so"]
        F --> I["adb push tools/*.apk"]
    end
```
*Sources: `auto.py:22-144](), `engine/jni/Android.mk:1-57]()*

For detailed instructions on configuration variables, Android.mk/Application.mk setups, and `auto.py` command-line options, see [Build System and auto.py](#6.1).

---

## Example Instrument Tools

ProbeDroid includes sample instrumentation tools under the `tools/` directory that demonstrate how to utilize the `org.probedroid` API to intercept runtime behaviors. Key examples include:
- **StringInspector**: Hooks `StringBuilder` and `StringBuffer` `.toString()` methods to inspect dynamic string manipulations.
- **ComponentInspector**: Intercepts Android Activity and Service startup sequences to log component lifecycles.

```mermaid
graph TD
    subgraph "Instrument Tools Layer"
    J[ToolsRoot] --> K[StringInspector]
    J --> L[ComponentInspector]
    K --> M[BuildGradlePackaging]
    L --> M
    end
```
*Sources: `auto.py:130-143]()*

For full source code layouts, build configurations, and API usage patterns, see [Example Instrument Tools](#6.2).

---

## Sample Target Applications

To evaluate and test instrumentation packages, ProbeDroid provides sample target applications under the `app/` directory. These applications expose various Android components—such as broadcast receivers, phone call handlers, and SMS handlers—which serve as predictable event sources during analysis.
- `app/broadcast`: Broadcast receiver trigger scenarios.
- `app/phonecall`: Telephony event and call state monitoring targets.
- `app/sms`: SMS message receipt and handling targets.

For manifests, activity definitions, receiver layouts, and integration test instructions, see [Sample Target Applications](#6.3).

---

## Documentation Assets

The repository contains visualization diagrams, architectural flowcharts, and demo execution screenshots under the `res/` directory. These assets illustrate concepts such as overall system architecture, gadget deployment lifecycles, and instrumentation outputs on real-world targets like Google Maps and KKTix.

For a complete index of diagrams, screenshot files, and their README references, see [Documentation Assets](#6.4).

---

# Page: Build System and auto.py

# Build System and auto.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto.py](auto.py)
- [engine/build.xml](engine/build.xml)
- [engine/jni/Android.mk](engine/jni/Android.mk)
- [engine/jni/Application.mk](engine/jni/Application.mk)
- [launcher/jni/Android.mk](launcher/jni/Android.mk)
- [launcher/jni/Application.mk](launcher/jni/Application.mk)

</details>



## Purpose and Scope
This page details the build system and orchestration scripts used in ProbeDroid. It covers the `auto.py` automation script (`[auto.py:1-163]()`), the native NDK build configurations for both the launcher executable (`[launcher/jni/Android.mk:1-24]()`, `[launcher/jni/Application.mk:1-4]()`) and the native instrumentation engine (`[engine/jni/Android.mk:1-57]`, `[engine/jni/Application.mk:1-4]()`), and the Apache Ant build file for packaging the Java instrumentation API jar (`[engine/build.xml:1-22]()`).

---

## 1. Orchestration with `auto.py`
The `auto.py` script serves as the centralized command-line interface for building and deploying ProbeDroid components (`[auto.py:22-35]()`). It supports two primary flags: `--install` for compiling native and Java targets, and `--deploy` for pushing artifacts to an attached Android device via `adb` (`[auto.py:24-25]()`).

### Core Execution Flow
When executed with `--install`, `main()` invokes `compile_engine()` (`[auto.py:36-37]()`). This function sequentially builds:
1. **The Launcher Binary**: Changes working directory to `launcher/jni` and executes `ndk-build` (`[auto.py:68-70]()`).
2. **The Core Library (`libProbeDroid.so`)**: Changes working directory to `engine/jni` and executes `ndk-build` (`[auto.py:78-80]()`).
3. **The API Jar (`ProbeDroid.jar`)**: Changes working directory to `engine`, runs `ant compile` followed by `ant build-jar` (`[auto.py:88-95]()`).

When executed with `--deploy`, `main()` validates the target architecture (`arm` or `x86`) and the target device working directory (e.g., `/data/local/tmp`), then invokes `deploy_engine_and_tool()` (`[auto.py:39-57]`). This pushes:
- Architecture-specific launcher binaries from `launcher/libs/` (`[auto.py:106-112]`)
- Architecture-specific `libProbeDroid.so` from `engine/libs/` (`[auto.py:119-125]`)
- All instrumentation tool `.apk` files located in the `tools/` directory (`[auto.py:131-142]`)

```mermaid
graph TD
    subkey ["auto.py Execution Pipeline"]
    A["main()"] --> B{"Args Parse"}
    B -- "--install" --> C["compile_engine()"]
    B -- "--deploy" --> D["deploy_engine_and_tool()"]
    
    C --> E["launcher/jni: ndk-build"]
    C --> F["engine/jni: ndk-build"]
    C --> G["engine: ant compile & ant build-jar"]
    
    D --> H["adb push launcher"]
    D --> I["adb push libProbeDroid.so"]
    D --> J["adb push tools/*.apk"]
```
*Sources: [auto.py:22-143]()*

---

## 2. Native Build Configurations (NDK Makefiles)

### Engine NDK Build (`engine/jni/Android.mk`)
The native engine is compiled as a shared library named `ProbeDroid` (`[engine/jni/Android.mk:5]()`). It incorporates common helper utilities, `libffi` source files, AOSP ART runtime headers, and architecture-specific implementation files (`[engine/jni/Android.mk:7-43]()`).

- **C Includes**: Integrates headers from `../../common`, `../../common/libffi/include`, and `../../android/art/runtime` (`[engine/jni/Android.mk:7-9]()`). Architecture-specific directories (`../../common/libffi/linux-arm` or `../../common/libffi/linux-x86` and `./arch/arm` or `./arch/x86`) are conditionally included based on `TARGET_ARCH` (`[engine/jni/Android.mk:11-17]()`).
- **Source Files**: Compiles `libffi` runtime support (`debug.c`, `prep_cif.c`, `types.c`, `raw_api.c`, `java_raw_api.c`), string utility (`stringprintf.cc`), logging (`logcat.cc`), gadget management (`gadget_art.cc`, `gadget_common.cc`), bootstrap sequence (`boot.cc`), signature parser (`signature.cc`), java type management (`java_type.cc`), and the JNI bridge (`bridge/org_probedroid_Instrument.cc`) (`[engine/jni/Android.mk:19-31]()`).
- **Architecture Branching**: For ARM, it adds `libffi` ARM sources (`ffi.c`, `sysv.S`), assembly trampolines (`gadget-asm_arm.s`), and ARM gadget handlers (`gadget_arm.cc`) (`[engine/jni/Android.mk:33-37]`). For x86, it adds x86 equivalents (`[engine/jni/Android.mk:39-42]`).
- **Flags and Linker Options**: Enables debug symbols and exception handling via `-g -fexceptions` (`[engine/jni/Android.mk:45]()`), links against `dl` and `log`, and disables fatal linker warnings (`[engine/jni/Android.mk:47-54]`).

### Launcher NDK Build (`launcher/jni/Android.mk`)
The launcher executable is built via `[launcher/jni/Android.mk:1-24]()`:
- **Module**: Defined as `launcher` (`[launcher/jni/Android.mk:5]`).
- **Sources**: Includes `../../common/log.cc`, `../../common/stringprintf.cc`, `launcher.cc`, `proc_common.cc`, and arch-specific process handlers (`./arch/proc_arm.cc` or `./arch/proc_x86.cc`) (`[launcher/jni/Android.mk:9-18]()`).
- **Build Type**: Uses `include $(BUILD_EXECUTABLE)` (`[launcher/jni/Android.mk:24]()`).

### Application Configuration (`Application.mk`)
Both the engine and launcher use `Application.mk` to target multiple ABIs and set C++ standards (`[engine/jni/Application.mk:1-4]`, `[launcher/jni/Application.mk:1-4]()`):
- `APP_ABI := x86 armeabi-v7a` (`[engine/jni/Application.mk:1]()`, `[launcher/jni/Application.mk:1]()`)
- `APP_PIE := true` (`[engine/jni/Application.mk:2]`, `[launcher/jni/Application.mk:2]()`)
- `APP_STL := gnustl_static` (`[engine/jni/Application.mk:3]`, `[launcher/jni/Application.mk:3]()`)
- `APP_CPPFLAGS += -std=gnu++11` (or `-std=c++11` in launcher) (`[engine/jni/Application.mk:4]`, `[launcher/jni/Application.mk:4]()`)

```mermaid
graph TD
    subcode ["Code Entity Space: Build Systems"]
    PY["auto.py compile_engine()"] --> LMK["launcher/jni/Android.mk"]
    PY --> EMK["engine/jni/Android.mk"]
    PY --> EXML["engine/build.xml"]

    LMK --> LEXE["launcher (Executable)"]
    EMK --> ESO["libProbeDroid.so"]
    EXML --> EJAR["ProbeDroid.jar"]
    
    LMK --> LSRC["launcher.cc & proc_common.cc"]
    EMK --> ESRC["boot.cc & gadget_art.cc & libffi"]
    EXML --> JSRC["org.probedroid.Instrument"]
```
*Sources: [auto.py:60-97](), [engine/jni/Android.mk:1-56](), [launcher/jni/Android.mk:1-24](), [engine/build.xml:1-22]()*

---

## 3. Java API Build Configuration (`engine/build.xml`)
The analyst-facing API jar (`ProbeDroid.jar`) is constructed using Apache Ant (`[engine/build.xml:1-22]()`). The build file defines four primary targets:

- `clean`: Deletes the `bin` build directory (`[engine/build.xml:2-4]()`).
- `compile`: Creates the `bin` directory and invokes `javac` with Java 1.7 source and target compliance on files in `src` (`[engine/build.xml:6-12]()`).
- `jni-header`: Invokes the `javah` tool on `org.probedroid.Instrument`, placing the generated JNI header in `jni/bridge` (`[engine/build.xml:14-17]()`).
- `build-jar`: Packages the compiled class files from `bin` into `ProbeDroid.jar` (`[engine/build.xml:19-21]()`).

---
Sources:
- `auto.py`
- `engine/jni/Android.mk`
- `engine/jni/Application.mk`
- `engine/build.xml`
- `launcher/jni/Android.mk`
- `launcher/jni/Application.mk`

---

# Page: Example Instrument Tools

# Example Instrument Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/ComponentInspector/ComponentInspector.java](tools/ComponentInspector/ComponentInspector.java)
- [tools/ComponentInspector/StartedActivity.java](tools/ComponentInspector/StartedActivity.java)
- [tools/ComponentInspector/StartedService.java](tools/ComponentInspector/StartedService.java)
- [tools/ComponentInspector/build.gradle](tools/ComponentInspector/build.gradle)
- [tools/StringInspector/ConvertedStringBuffer.java](tools/StringInspector/ConvertedStringBuffer.java)
- [tools/StringInspector/ConvertedStringBuilder.java](tools/StringInspector/ConvertedStringBuilder.java)
- [tools/StringInspector/StringInspector.java](tools/StringInspector/StringInspector.java)
- [tools/StringInspector/build.gradle](tools/StringInspector/build.gradle)

</details>



## Purpose and Scope
This page details the reference instrumentation tools included in ProbeDroid: `tools/StringInspector` and `tools/ComponentInspector`. These tools demonstrate how to write analysis modules by subclassing `org.probedroid.Instrument` and implementing method interception handlers via `org.probedroid.support.MethodBundle`. We examine their internal class structures, data flows, and their `build.gradle` build configurations.

Sources: [tools/StringInspector/StringInspector.java:1-95](), [tools/ComponentInspector/ComponentInspector.java:1-103]()

---

## String Inspector Tool (`tools/StringInspector`)

The `StringInspector` module monitors dynamic string composition by hooking the `toString()` methods of both `java.lang.StringBuilder` and `java.lang.StringBuffer`.

### Implementation Classes
- `org.zsshen.stringinspector.StringInspector`: Extends `org.probedroid.Instrument` [tools/StringInspector/StringInspector.java:36]() and overrides `onApplicationStart()` to register method hooks [tools/StringInspector/StringInspector.java:41-76](). It also implements `onApplicationStop()` to dump collected string data into `Instrument.log` [tools/StringInspector/StringInspector.java:78-94]().
- `org.zsshen.stringinspector.ConvertedStringBuilder`: Extends `org.probedroid.support.MethodBundle` [tools/StringInspector/ConvertedStringBuilder.java:28]() and overrides `afterMethodExecute(Object o)` to capture the resulting `String` object returned by `StringBuilder.toString()` [tools/StringInspector/ConvertedStringBuilder.java:40-46]().
- `org.zsshen.stringinspector.ConvertedStringBuffer`: Extends `org.probedroid.support.MethodBundle` [tools/StringInspector/ConvertedStringBuffer.java:28]() and overrides `afterMethodExecute(Object o)` to capture strings produced by `StringBuffer.toString()` [tools/StringInspector/ConvertedStringBuffer.java:41-47]().

### Data Flow and Interception Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        SI["StringInspector.onApplicationStart()"] -->|calls| IM["instrumentMethod()"]
        IM -->|registers hook| SB["java.lang.StringBuilder.toString()"]
        IM -->|registers hook| SBF["java.lang.StringBuffer.toString()"]
        
        SB -->|triggers after execution| CSB["ConvertedStringBuilder.afterMethodExecute(Object o)"]
        SBF -->|triggers after execution| CSBF["ConvertedStringBuffer.afterMethodExecute(Object o)"]
        
        CSB -->|appends log| GL["StringInspector.gLogList"]
        CSBF -->|appends log| GL
        
        GL -->|flushed on stop| IO["File(mPathOutputDirectory, 'Instrument.log')"]
    end
```
*Figure 1: Control flow and class interactions within `StringInspector`.*

Sources: [tools/StringInspector/StringInspector.java:36-94](), [tools/StringInspector/ConvertedStringBuilder.java:28-46](), [tools/StringInspector/ConvertedStringBuffer.java:28-48]()

---

## Component Inspector Tool (`tools/ComponentInspector`)

The `ComponentInspector` tool tracks application behavior by intercepting Android component startup events, specifically `android.app.Activity.startActivity()` and `android.app.Activity.startService()`.

### Implementation Classes
- `org.zsshen.componentinspector.ComponentInspector`: Extends `org.probedroid.Instrument` [tools/ComponentInspector/ComponentInspector.java:37]() and registers hooks for activity and service initiation inside `onApplicationStart()` [tools/ComponentInspector/ComponentInspector.java:44-75](). Upon application termination, it formats and writes the intercepted intents to storage [tools/ComponentInspector/ComponentInspector.java:77-102]().
- `org.zsshen.componentinspector.StartedActivity`: Extends `org.probedroid.support.MethodBundle` [tools/ComponentInspector/StartedActivity.java:33]() and overrides `beforeMethodExecute(Object[] objects)` to extract and log `Intent` and `Bundle` arguments passed to `startActivity()` [tools/ComponentInspector/StartedActivity.java:38-58]().
- `org.zsshen.componentinspector.StartedService`: Extends `org.probedroid.support.MethodBundle` [tools/ComponentInspector/StartedService.java:33]() and overrides `beforeMethodExecute(Object[] objects)` to capture `Intent` payloads sent to `startService()` [tools/ComponentInspector/StartedService.java:38-58]().

### Interception Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        CI["ComponentInspector.onApplicationStart()"] -->|instruments| SA["android.app.Activity.startActivity"]
        CI -->|instruments| SS["android.app.Activity.startService"]
        
        SA -->|intercepts args| BSA["StartedActivity.beforeMethodExecute(Object[] objects)"]
        SS -->|intercepts args| BSS["StartedService.beforeMethodExecute(Object[] objects)"]
        
        BSA -->|extracts Intent/Bundle| GM["ComponentInspector.gLogMap"]
        BSS -->|extracts Intent| GM
        
        GM -->|serialized onApplicationStop| OF["File('/data/data/.../InstrumentResult.txt')"]
    end
```
*Figure 2: Component interception pipeline mapping activity and service starts.*

Sources: [tools/ComponentInspector/ComponentInspector.java:37-103](), [tools/ComponentInspector/StartedActivity.java:33-64](), [tools/ComponentInspector/StartedService.java:33-64]()

---

## Build and Packaging Configuration (`build.gradle`)

Both example tools are packaged as Android application modules (`com.android.application`) targeting Android 5.0 (API level 21/22). They depend on the core ProbeDroid API archive (`ProbeDroid.jar`) placed in their local `libs/` directory.

```groovy
apply plugin: 'com.android.application'

android {
    compileSdkVersion 22
    buildToolsVersion "21.1.2"

    defaultConfig {
        applicationId "org.zsshen.stringinspector" // or org.zsshen.componentinspector
        minSdkVersion 21
        targetSdkVersion 22
        versionCode 1
        versionName "1.0"
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_1_7
        targetCompatibility JavaVersion.VERSION_1_7
    }
}

dependencies {
    compile fileTree(include: ['*.jar'], dir: 'libs')
    compile files('libs/ProbeDroid.jar')
}
```

Sources: [tools/StringInspector/build.gradle:1-29](), [tools/ComponentInspector/build.gradle:1-29]()

---

## API Demonstration Summary

These reference tools validate core features of the ProbeDroid analysis API:
1. **Lifecycle Management**: Demonstrates initialization via `onApplicationStart()` and cleanup/file I/O via `onApplicationStop()`.
2. **Method Resolution and Hooking**: Utilizes `Instrument.instrumentMethod(...)` to target both framework methods (`android.app.Activity`) and system library methods (`java.lang.StringBuilder`).
3. **Argument and Return Value Inspection**: Subclasses `MethodBundle` to inspect parameters prior to execution (`beforeMethodExecute`) or inspect return values post-execution (`afterMethodExecute`).

Sources: [tools/StringInspector/StringInspector.java:36-94](), [tools/ComponentInspector/ComponentInspector.java:37-103]()

---

# Page: Sample Target Applications

# Sample Target Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/broadcast/AndroidManifest.xml](app/broadcast/AndroidManifest.xml)
- [app/broadcast/MainActivity.java](app/broadcast/MainActivity.java)
- [app/broadcast/MainReceiver.java](app/broadcast/MainReceiver.java)
- [app/broadcast/activity_main.xml](app/broadcast/activity_main.xml)
- [app/phonecall/AndroidManifest.xml](app/phonecall/AndroidManifest.xml)
- [app/phonecall/MainActivity.java](app/phonecall/MainActivity.java)
- [app/phonecall/activity_main.xml](app/phonecall/activity_main.xml)
- [app/sms/AndroidManifest.xml](app/sms/AndroidManifest.xml)
- [app/sms/MainActivity.java](app/sms/MainActivity.java)
- [app/sms/SMSReceiver.java](app/sms/SMSReceiver.java)
- [app/sms/activity_main.xml](app/sms/activity_main.xml)

</details>



## Purpose and Scope

ProbeDroid includes three standalone Android demonstration applications located under the `app/` directory: `app/broadcast`, `app/phonecall`, and `app/sms`. These applications serve as instrumentation targets for testing, validating, and demonstrating the dynamic bytecode and native interception capabilities of the ProbeDroid framework (such as hooking method entrypoints, observing argument mutations, and tracing component life-cycles). Each target app exercises standard Android component models—activities, broadcast receivers, telephony managers, and SMS handlers—providing predictable interaction points for analysis modules like `tools/ComponentInspector` and `tools/StringInspector`.

Sources: [app/broadcast/AndroidManifest.xml:1-27](), [app/phonecall/AndroidManifest.xml:1-28](), [app/sms/AndroidManifest.xml:1-30]()

---

## Broadcast Demo App (`app/broadcast`)

The broadcast target application demonstrates explicit broadcast generation and interception. It consists of a single activity (`MainActivity`) that fires a custom broadcast intent and a dynamic receiver (`MainReceiver`) that handles it.

### Manifest and Layout
* **Manifest (`app/broadcast/AndroidManifest.xml`)**: Declares the package `org.zsshen.broadcast`, registering `MainActivity` as the launcher activity and `MainReceiver` with an intent filter matching the action `org.zsshen.Broadcast` [app/broadcast/AndroidManifest.xml:1-27]().
* **Layout (`app/broadcast/activity_main.xml`)**: Defines a simple vertical `LinearLayout` containing a single `Button` with ID `btn_start` and text `"Start Broadcast"` [app/broadcast/activity_main.xml:1-13]().

### Activities and Receivers
* **`MainActivity` (`app/broadcast/MainActivity.java`)**: Sets up the UI view and attaches an `OnClickListener` to the start button. When clicked, it constructs an `Intent`, sets its action to `org.zsshen.Broadcast`, injects an extra parameter (`"Practice"` -> `" For Success"`), and invokes `sendBroadcast(intent)` [app/broadcast/MainActivity.java:34-57]().
* **`MainReceiver` (`app/broadcast/MainReceiver.java`)**: Extends `BroadcastReceiver`. Inside `onReceive(Context, Intent)`, it extracts the `"Practice"` string bundle extra, logs it via `Log.d("MainReceiver", value)`, and displays a `Toast` notification [app/broadcast/MainReceiver.java:34-44]().

```mermaid
graph TD
    subgraph "org.zsshen.broadcast"
        A[MainActivity.java] -->|sendBroadcast| B[Intent: org.zsshen.Broadcast]
        B -->|Delivered to| C[MainReceiver.java]
        C -->|Extracts Extra| D[Log.d & Toast]
    end
```

Sources: [app/broadcast/AndroidManifest.xml:1-27](), [app/broadcast/MainActivity.java:34-57](), [app/broadcast/MainReceiver.java:34-44](), [app/broadcast/activity_main.xml:1-13]()

---

## Phone Call Demo App (`app/phonecall`)

The phone call target application exercises telephony intents (`ACTION_CALL` and `ACTION_DIAL`) and background state monitoring via `PhoneStateListener`.

### Manifest and Layout
* **Manifest (`app/phonecall/AndroidManifest.xml`)**: Requires SDK target configuration and requests `android.permission.CALL_PHONE` and `android.permission.READ_PHONE_STATE` permissions [app/phonecall/AndroidManifest.xml:1-28]().
* **Layout (`app/phonecall/activity_main.xml`)**: Uses a `RelativeLayout` with an `EditText` (`phoneNumber`) for user input, along with two `Button` elements (`call` and `dial`) [app/phonecall/activity_main.xml:1-33]().

### Activities and Listeners
* **`MainActivity` (`app/phonecall/MainActivity.java`)**: Initializes the text input and click listeners. It registers a `MyPhoneListener` instance with the system `TelephonyManager` for `PhoneStateListener.LISTEN_CALL_STATE` events [app/phonecall/MainActivity.java:39-61]().
* **`MyPhoneListener`**: An inner class extending `PhoneStateListener`. It intercepts call state transitions:
  * `CALL_STATE_RINGING`: Displays incoming caller number [app/phonecall/MainActivity.java:107-111]().
  * `CALL_STATE_OFFHOOK`: Sets an `onCall` tracking flag when dialing or active [app/phonecall/MainActivity.java:113-120]().
  * `CALL_STATE_IDLE`: Detects when a call ends while `onCall` is true, triggering an application restart via `getPackageManager().getLaunchIntentForPackage(...)` [app/phonecall/MainActivity.java:121-137]().

```mermaid
graph TD
    subgraph "org.zsshen.phonecall"
        E[MainActivity.java] -->|Action Call/Dial| F[TelephonyManager]
        F -->|State Change| G[MyPhoneListener.onCallStateChanged]
        G -->|State: RINGING| H[Toast Incoming Number]
        G -->|State: OFFHOOK| I[Set onCall Flag]
        G -->|State: IDLE| J[Restart Application Intent]
    end
```

Sources: [app/phonecall/AndroidManifest.xml:1-28](), [app/phonecall/MainActivity.java:39-143](), [app/phonecall/activity_main.xml:1-33]()

---

## SMS Demo App (`app/sms`)

The SMS target application validates text messaging interactions, demonstrating both outgoing SMS transmission via `SmsManager` and high-priority incoming SMS interception via `SMSReceiver`.

### Manifest and Layout
* **Manifest (`app/sms/AndroidManifest.xml`)**: Requests `android.permission.SEND_SMS` and `android.permission.RECEIVE_SMS`. Registers `SMSReceiver` with maximum broadcast priority (`android:priority="2147483647"`) listening for `android.provider.Telephony.SMS_RECEIVED` [app/sms/AndroidManifest.xml:1-30]().
* **Layout (`app/sms/activity_main.xml`)**: A vertical `LinearLayout` containing `editTextPhoneNo`, `editTextSMS`, and `buttonSend` [app/sms/activity_main.xml:1-43]().

### Activities and Receivers
* **`MainActivity` (`app/sms/MainActivity.java`)**: Retrieves user inputs and invokes `SmsManager.getDefault().sendTextMessage(...)` inside a click listener [app/sms/MainActivity.java:36-73]().
* **`SMSReceiver` (`app/sms/SMSReceiver.java`)**: Extends `BroadcastReceiver`. Upon receiving the SMS intent, it extracts raw protocol data units (`pdus`), parses them into `SmsMessage` objects using `SmsMessage.createFromPdu((byte[])pdus[i])`, formats the sender address and body into a `StringBuffer`, and displays a `Toast` [app/sms/SMSReceiver.java:34-57]().

```mermaid
graph TD
    subgraph "org.zsshen.sms"
        K[MainActivity.java] -->|sendTextMessage| L[SmsManager]
        M[System SMS Broadcast] -->|Priority Intent| N[SMSReceiver.onReceive]
        N -->|Extract PDUs| O[SmsMessage.createFromPdu]
        O -->|Display Toast| P[StringBuffer Output]
    end
```

Sources: [app/sms/AndroidManifest.xml:1-30](), [app/sms/MainActivity.java:36-73](), [app/sms/SMSReceiver.java:34-57](), [app/sms/activity_main.xml:1-43]()

---

# Page: Documentation Assets

# Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/DemoGoogleMaps.png](res/DemoGoogleMaps.png)
- [res/DemoKKTix.png](res/DemoKKTix.png)
- [res/GadgetDeployment.png](res/GadgetDeployment.png)
- [res/ProbeDroidOverview.png](res/ProbeDroidOverview.png)
- [res/TaskStarted.png](res/TaskStarted.png)

</details>



## Overview and Scope

The `res/` directory of ProbeDroid contains visual documentation assets, architectural diagrams, and screenshots demonstrating successful runtime method instrumentation across various Android target applications. These assets bridge high-level conceptual models with concrete execution traces on physical or emulated devices. This page catalogs each asset, details its underlying technical implication, maps system concepts to their respective code entities, and identifies their citation context across repository documentation.

Sources: [`auto.py`](), [`README.md`]()

---

## Asset Inventory

ProbeDroid maintains five primary graphical assets within the repository root `res/` directory. The table below outlines each asset, its visual nature, and its primary technical function.

| Asset Filename | Category | Technical Subject | Description |
| --- | --- | --- | --- |
| `ProbeDroidOverview.png` | Architecture Diagram | End-to-End Flow | High-level component interactions between the host launcher binary, zygote process interception, `libProbeDroid.so` injection, and the Java analysis APK. |
| `GadgetDeployment.png` | Architecture Diagram | Native Instrumentation Core | Detailed injection flow of `InstrumentGadgetComposer` intercepting `ClassLoader.loadClass`, compiling method bundles, and patching ART quick entrypoints. |
| `TaskStarted.png` | Execution Screenshot | Logcat / Runtime Status | Console or logcat output verifying successful bootstrap sequence execution, boot constructor initialization, and active instrumentation hook callbacks. |
| `DemoGoogleMaps.png` | Target Demonstration | Google Maps App | Real-world instrumentation capturing method invocations and string parameters inside a complex, production Google Maps activity lifecycle. |
| `DemoKKTix.png` | Target Demonstration | KKTix Ticketing App | Demonstration of hook deployment targeting third-party ticketing flows and event component interactions (`tools/ComponentInspector`). |

Sources: [`res/ProbeDroidOverview.png`](), [`res/GadgetDeployment.png`](), [`res/TaskStarted.png`](), [`res/DemoGoogleMaps.png`](), [`res/DemoKKTix.png`]()

---

## Architectural Mapping: Natural Language to Code Entity Space

To connect high-level architectural descriptions from documentation assets to actual implementation artifacts, the following diagrams bridge natural language terminology with precise source code entities (`classes`, `functions`, and `files`).

### Diagram 1: High-Level System Architecture (`ProbeDroidOverview`)

This diagram maps the high-level components shown in `ProbeDroidOverview.png` directly to their implementing source files and binary modules across the launcher, native engine, and Java API layer.

```mermaid
graph TD
    subgraph "Launcher Space"
        A["EggHunterProcessCapture"] -->|Injects| B["RemoteFunctionCall"]
        B -->|Loads| C["libProbeDroid.so"]
    end

    subgraph "Native Engine Space"
        C --> D["BootstrapSequence (boot.cc)"]
        D --> E["GadgetComposer (gadget.cc)"]
        E --> F["MarshallingYard (marshalling.cc)"]
        F --> G["LibffiInvoke (libffi)"]
    end

    subgraph "Java Analysis APK"
        D -->|DexClassLoader| H["InstrumentBaseClass (Instrument.java)"]
        H -->|Registers| I["MethodBundle (MethodBundle.java)"]
    end

    C -.->|"Maps to"| D
    E -.->|"Maps to"| H
```

Sources: [`launcher/jni/egg_hunter.cc`](), [`engine/jni/boot.cc`](), [`engine/jni/gadget.cc`](), [`android/src/org/probedroid/Instrument.java`]()

### Diagram 2: Gadget Deployment and Interception Flow (`GadgetDeployment`)

This diagram correlates the gadget deployment pipeline illustrated in `GadgetDeployment.png` with the runtime initialization functions in `boot.cc` and `gadget.cc`.

```mermaid
graph TD
    subgraph "Zygote Fork Event"
        Z1["Zygote Fork Process"] -->|Captured by| Z2["EggHunter::CaptureApp"]
    end

    subgraph "Native Bootstrap"
        Z2 --> B1["Bootstrap::Initialize (boot.cc)"]
        B1 --> B2["DeployLoadClassHook (boot.cc)"]
    end

    subgraph "Class Loader Interception"
        B2 --> C1["ComposeInstrumentGadget (gadget.cc)"]
        C1 --> C2["LinkWithAnalysisAPK (gadget.cc)"]
        C2 --> C3["RegisterInstrumentGadget (gadget.cc)"]
    end

    subgraph "Method Patching"
        C3 --> M1["ArtMethod Quick Entrypoint Patch"]
        M1 --> M2["MarshallingYard::Launch (marshalling.cc)"]
    end
```

Sources: [`engine/jni/boot.cc`](), [`engine/jni/gadget.cc`](), [`engine/jni/marshalling.cc`]()

---

## Documentation Cross-References

Documentation assets are referenced throughout the repository's markdown files and wiki sections to provide visual verification of execution steps.

- **`README.md`**: References architectural overview assets (`ProbeDroidOverview.png`) in the system design section and demo screenshots (`DemoGoogleMaps.png`, `DemoKKTix.png`) under target application deployment instructions.
- **Wiki Section 1 (Overview)**: Embeds `ProbeDroidOverview.png` to illustrate process capture boundaries between the Zygote framework and the injected native library.
- **Wiki Section 3 (Engine: Native Instrumentation Core)**: References `GadgetDeployment.png` when describing `InstrumentGadgetComposer` and ART method entrypoint rewriting.
- **Wiki Section 6 (Building, Deploying and Examples)**: Cites `TaskStarted.png` alongside `auto.py` execution logs to confirm successful adb deployment and bridge initialization.

Sources: [`README.md`](), [`auto.py`]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/globals.h](common/globals.h)
- [engine/jni/boot.cc](engine/jni/boot.cc)
- [engine/jni/bridge/org_probedroid_Instrument.cc](engine/jni/bridge/org_probedroid_Instrument.cc)
- [engine/jni/bridge/org_probedroid_Instrument.h](engine/jni/bridge/org_probedroid_Instrument.h)
- [engine/jni/gadget.h](engine/jni/gadget.h)
- [engine/src/org/probedroid/Instrument.java](engine/src/org/probedroid/Instrument.java)
- [launcher/jni/proc.h](launcher/jni/proc.h)

</details>



## Purpose and Scope
This page serves as a technical glossary for ProbeDroid, defining key architectural terms, Android Runtime (ART) internals, native injection components, and marshalling concepts. Each term includes direct code pointers to relevant source files and structures within the codebase.

---

## Launcher and Process Injection Jargon

### Zygote
The foundational Android system process (`app_process`) responsible for spawning all application processes. ProbeDroid's launcher monitors the zygote to intercept application forks.

### EggHunter
A core class responsible for hunting the zygote process, tracing forks, capturing target applications, and injecting the native engine library.
* Defined in: `[launcher/jni/proc.h:67-106]()`

### FunctionTable
A launcher helper utility that resolves essential dynamic linker functions (`dlopen` and `mmap`) inside target process address spaces.
* Defined in: `[launcher/jni/proc.h:37-65]()`

### PeekText / PokeText
Low-level memory read and write primitives used by the injector to inspect and modify remote process memory via system calls or `ptrace`.
* Defined in: `[launcher/jni/proc.h:101-102]()`

### RemoteFunctionCall
An architecture-specific mechanism that manipulates register states (`pt_regs`) to force a remote process thread to execute functions like `dlopen`.
* Defined in: `[launcher/jni/proc.h:100]()`

### Egg Hunting
The operational phase where the launcher tracks process creation events to catch newly forked application processes before their main thread executes.
* Defined in: `[launcher/jni/proc.h:93-96]()`

### Thumb Mode
An ARM instruction set state (16-bit/32-bit instructions) that requires explicit address adjustment (setting the least significant bit) during remote function calls and instrumentation hooking.
* Referenced in: `[launcher/jni/proc.h:67-106]()`

```mermaid
title "LauncherConceptsToCode"
graph TD
    Zygote["ZygoteProcess"] -->|CapturedBy| EH["proc::EggHunter"]
    EH -->|ResolvesSymbols| FT["proc::FunctionTable"]
    EH -->|ReadsWritesMemory| PT["PeekText / PokeText"]
    EH -->|ExecutesRemoteCode| RFC["RemoteFunctionCall"]
    
    subclass EH LauncherClass
    subclass FT LauncherClass
    subclass PT LauncherClass
    subclass RFC LauncherClass
```
*Sources: `[launcher/jni/proc.h:37-106]()`*

---

## Native Engine Bootstrap and Gadget Jargon

### Injector-Delivered Symbols (PATH_LIB / PATH_MODULE / NAME_CLASS)
Configuration strings passed from the launcher into the target process memory space via environment variables or memory parsing, specifying the core library path, analysis module path, and main analysis class.
* Defined in: `[common/globals.h:51-53]()`
* Parsed in: `[engine/jni/boot.cc:47-112]()`

### Analysis APK / Module
An external Java package containing analyst-written instrumentation code loaded dynamically into the target application.
* Loaded in: `[engine/jni/boot.cc:194-207]()`

### InstrumentGadgetComposer
An engine component that hooks `ClassLoader.loadClass` to link the analysis APK and register instrumentation gadgets.
* Defined in: `[engine/jni/gadget.h:49-69]()`

### Gadget
A dynamic instrumentation hook structure or code stub designed to intercept method execution, route control flows, and execute custom callbacks.
* Defined in: `[engine/jni/gadget.h:49-181]()`

```mermaid
title "EngineBootstrapToCode"
graph TD
    Config["InjectorDeliveredSymbols"] -->|ParsedBy| Boot["boot::Bootstrap"]
    Boot -->|LoadsModule| Mod["AnalysisAPK"]
    Boot -->|DeploysHook| Composer["InstrumentGadgetComposer"]
    Composer -->|Composes| Gadget["GadgetArchitecture"]
    
    subclass Boot EngineClass
    subclass Composer EngineClass
    subclass Gadget EngineClass
```
*Sources: `[common/globals.h:51-53]`, `[engine/jni/boot.cc:47-112]`, `[engine/jni/gadget.h:49-69]()`*

---

## ART and Native Runtime Internals

### ArtMethod
The internal AOSP ART data structure representing a Java method, containing compiled code entrypoints, access flags, and metadata.
* Referenced in: `[engine/jni/bridge/org_probedroid_Instrument.cc:117-118]()`

### Quick Compiled Code
Optimized native machine code generated by the ART optimizing/quick compiler, executed directly by the runtime when a Java method is invoked.
* Referenced in: `[engine/jni/bridge/org_probedroid_Instrument.cc:116-118]()`

### JNIEnvExt
The extended JNI environment structure used internally by ART, providing direct access to local reference cookies, reference tables, and runtime threads.
* Referenced in: `[engine/jni/gadget.h:189-200]()`

### IndirectReferenceTable
An ART internal table managing local and global JNI object references allocated during native execution.
* Referenced in: `[engine/jni/gadget.h:198]()`

### DecodeJObject
An ART runtime helper function used to resolve opaque `jobject` references back to internal heap object pointers.
* Referenced in: `[engine/jni/gadget.h:183-230]()`

### Runtime Stack Trace Silencing
A mechanism (`CloseRuntimeStackTrace`) that prevents ART from attempting to build stack traces when unrecorded or dynamically injected native methods throw exceptions, avoiding null `ArtMethod` crashes.
* Implemented in: `[engine/jni/bridge/org_probedroid_Instrument.cc:49]()`

### Reentrant Counter
A global tracking counter (`g_entrant_count`) that prevents recursive re-entry and infinite loops when instrumentation callbacks invoke instrumented methods.
* Referenced in: `[engine/jni/gadget.h:183-230]()`

### DexClassLoader
Standard Android class loader utilized by ProbeDroid to load the analysis module's dex file into the application runtime.
* Referenced in: `[engine/jni/boot.cc:194-207]()`

---

## Marshalling and Method Bundles

### MethodBundle
The Java-side abstract base class and container defining callback flags (`interceptBefore`, `interceptAfter`) and execution hook methods (`beforeMethodExecute`, `afterMethodExecute`).
* Defined in: `[engine/src/org/probedroid/Instrument.java:26]()`

### MethodBundleNative
The native C++ counterpart of `MethodBundle`, holding cached method IDs, signatures, class references, and argument widths.
* Defined in: `[engine/jni/gadget.h:71-181]()`

### MarshallingYard
The central coordination engine responsible for extracting method arguments, managing boxing/unboxing, invoking origin methods via `libffi`, and marshalling return values.
* Defined in: `[engine/jni/gadget.h:183-230]()`

### InputMarshaller / OutputMarshaller
Architecture-specific register and stack mapping components that extract input arguments from CPU registers/stack and inject return values back.
* Referenced in: `[engine/jni/gadget.h:187-192]()`

### Boxing / Unboxing
The process of converting primitive data types (e.g., `int`, `boolean`) into Java wrapper objects (`Integer`, `Boolean`) and vice versa during callback invocation.
* Referenced in: `[engine/jni/boot.h]()`

### Libffi CIF
Foreign Function Interface Call Interface (`ffi_cif`) structure configured to dynamically invoke original ART methods with arbitrary argument signatures.
* Referenced in: `[engine/jni/boot.h]()`

---

## Utilities and Macros

### PROC_SUCC / PROC_FAIL
Standard return status constants indicating whether a native initialization or execution procedure completed successfully (`0`) or failed (`1`).
* Defined in: `[common/globals.h:60-63]()`

### FINAL Macro
An error handling macro used in launcher routines to execute cleanup expressions, set failure status, and jump to the designated exit label.
* Defined in: `[launcher/jni/proc.h:81-86]()`

### Trampoline
Assembly stubs or redirected function pointers that divert execution flow from original method entrypoints into ProbeDroid's instrumentation handlers.
* Referenced in: `[engine/jni/bridge/org_probedroid_Instrument.cc:78]()`

---
*Sources: `[common/globals.h:60-63]`, `[launcher/jni/proc.h:81-86]`, `[engine/jni/bridge/org_probedroid_Instrument.cc:78]()`*