<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · page 6 Glossary · fetched 2026-11-16 -->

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