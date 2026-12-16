<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · page 4 Syscall Tables and Kernel API Data · fetched 2026-11-16 -->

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

