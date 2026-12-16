<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · page 3 Architecture-Specific Agents · fetched 2026-11-16 -->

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

