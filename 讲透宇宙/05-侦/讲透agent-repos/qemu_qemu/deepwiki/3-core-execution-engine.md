<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 3 Core Execution Engine · fetched 2026-11-19 -->

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/system-page-protection.h](accel/tcg/system-page-protection.h)
- [accel/tcg/tb-internal.h](accel/tcg/tb-internal.h)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-runtime-gvec.c](accel/tcg/tcg-runtime-gvec.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/tcg-runtime.h](accel/tcg/tcg-runtime.h)
- [accel/tcg/tlb-bounds.h](accel/tcg/tlb-bounds.h)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec-stub.c](accel/tcg/user-exec-stub.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [accel/tcg/watchpoint.c](accel/tcg/watchpoint.c)
- [cpu-common.c](cpu-common.c)
- [cpu-target.c](cpu-target.c)
- [dump/dump.c](dump/dump.c)
- [hw/core/cpu-common.c](hw/core/cpu-common.c)
- [hw/core/cpu-internal.h](hw/core/cpu-internal.h)
- [hw/core/cpu-system.c](hw/core/cpu-system.c)
- [hw/core/cpu-user.c](hw/core/cpu-user.c)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/plugin-gen.h](include/exec/plugin-gen.h)
- [include/exec/tb-flush.h](include/exec/tb-flush.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/exec/tswap.h](include/exec/tswap.h)
- [include/exec/watchpoint.h](include/exec/watchpoint.h)
- [include/hw/core/cpu.h](include/hw/core/cpu.h)
- [include/hw/core/sysemu-cpu-ops.h](include/hw/core/sysemu-cpu-ops.h)
- [include/system/dump-arch.h](include/system/dump-arch.h)
- [include/tcg/tcg-op-gvec-common.h](include/tcg/tcg-op-gvec-common.h)
- [include/tcg/tcg-op-gvec.h](include/tcg/tcg-op-gvec.h)
- [include/user/page-protection.h](include/user/page-protection.h)
- [system/watchpoint.c](system/watchpoint.c)
- [target/arm/arch_dump.c](target/arm/arch_dump.c)
- [target/i386/arch_dump.c](target/i386/arch_dump.c)
- [target/loongarch/arch_dump.c](target/loongarch/arch_dump.c)
- [target/ppc/arch_dump.c](target/ppc/arch_dump.c)
- [target/riscv/arch_dump.c](target/riscv/arch_dump.c)
- [target/s390x/arch_dump.c](target/s390x/arch_dump.c)
- [tcg/tcg-op-gvec.c](tcg/tcg-op-gvec.c)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op-vec.c](tcg/tcg-op-vec.c)

</details>



The purpose of this page is to provide a high-level overview of QEMU's core execution engine, the subsystem responsible for executing guest CPU instructions [accel/tcg/cpu-exec.c:1-18](). This involves managing CPU state `CPUState` [include/hw/core/cpu.h:56-56](), dynamically translating guest instructions into host-native code via the Tiny Code Generator (TCG) [accel/tcg/translate-all.c:2-2](), executing memory translations via software TLBs (`CPUTLBEntry` in `accel/tcg/cputlb.c:137-141]()), and orchestrating hardware acceleration backends.

For architecture-specific CPU emulation details, see [CPU Architecture Emulation](4). The core execution mechanisms are detailed across several child pages covering translation blocks, code generation, hardware accelerators, dynamic plugins, and debugging/semihosting.

---

## Architecture Overview

The core execution engine comprises tightly coupled components that handle CPU execution loops, translation block lookups, and memory address translation. The main execution routine `cpu_exec()` invokes `cpu_tb_exec()` to run cached translation blocks `TranslationBlock`, interacting with `translator_loop()` in `accel/tcg/translator.c:155-205()` and TLB lookup functions in `accel/tcg/cputlb.c:128-141()`.

Title: Core Execution Engine Architecture and Code Entities
```mermaid
graph TB
    subgraph "Execution Control"
        cpu_exec["cpu_exec() (accel/tcg/cpu-exec.c)"]
        cpu_tb_exec["cpu_tb_exec() (accel/tcg/cpu-exec.c)"]
    end
    
    subgraph "Translation & Caching"
        translator_loop["translator_loop() (accel/tcg/translator.c)"]
        tb_lookup["tb_lookup() (accel/tcg/cpu-exec.c)"]
        tb_gen_code["tb_gen_code() (accel/tcg/translate-all.c)"]
    end
    
    subgraph "Memory & TLB"
        cputlb["cputlb.c (accel/tcg/cputlb.c)"]
        tlb_index["tlb_index() (accel/tcg/cputlb.c)"]
    end
    
    cpu_exec --> cpu_tb_exec
    cpu_tb_exec --> tb_lookup
    tb_lookup --> tb_gen_code
    tb_gen_code --> translator_loop
    cpu_tb_exec --> tlb_index
    tlb_index --> cputlb
```
Sources: [accel/tcg/cpu-exec.c:198-214](), [accel/tcg/translator.c:155-205](), [accel/tcg/cputlb.c:128-141]()

---

## CPU Execution and Translation Blocks

The core CPU execution loop managed by `cpu_exec()` drives the fetch-decode-execute cycle by locating or generating cached Translation Blocks (`TranslationBlock`) and executing them on the host CPU [accel/tcg/cpu-exec.c:198-212](). TBs cache translated sequences of guest instructions, utilizing a jump cache (`CPUJumpCache`) and hash tables (`tb_ctx`) to accelerate lookups [accel/tcg/translate-all.c:41-41]().

For detailed coverage of translation block caching, execution flow, page invalidation, and chaining, see [CPU Execution and Translation Blocks](#3.1).

Sources: [accel/tcg/cpu-exec.c:198-262](), [accel/tcg/translate-all.c:41-41]()

---

## TCG Code Generation

When guest code is not found in translation caches, the Tiny Code Generator (TCG) pipeline translates guest instructions into an intermediate representation (IR), performs optimizations such as constant folding and copy propagation, and emits host-native machine code via backend implementations located in `tcg/` [accel/tcg/translator.c:155-205]().

For a comprehensive explanation of TCG's intermediate representation, optimization passes, and host backends, see [TCG Code Generation](#3.2).

Sources: [accel/tcg/translator.c:155-205]()

---

## Accelerator Backends

To achieve near-native performance, QEMU can bypass software translation by offloading guest execution to host kernel virtualization technologies or hypervisors [hw/core/cpu-common.c:234-236](). Acceleration backends such as KVM (`accel/kvm/`), HVF (`accel/hvf/`), WHPX, and MSHV manage vCPU creation, run loops, and VM exits.

Title: Accelerator Thread and Execution Flow
```mermaid
graph TD
    thread_fn["hvf_cpu_thread_fn() (accel/hvf/hvf-accel-ops.c)"] --> process_events["qemu_process_cpu_events() (accel/tcg/user-exec.c)"]
    process_events --> can_run{{"cpu_can_run() (hw/core/cpu.h)"}}
    can_run -->|"Yes"| vcpu_exec["hvf_arch_vcpu_exec() (accel/hvf/)"]
    vcpu_exec --> handle_debug["cpu_handle_guest_debug() (accel/tcg/cpu-exec.c)"]
```
Sources: [accel/tcg/user-exec.c:56-60](), [include/hw/core/cpu.h:1-170]()

For details on how these backends interface with host kernels and manage vCPUs, see [Accelerator Backends](#3.3).

---

## Plugin System and Instrumentation

QEMU provides a dynamic instrumentation framework via its plugin API, allowing developers to load external plugins that hook into the translation process, track instruction execution, and inspect memory accesses at runtime without modifying guest binaries [accel/tcg/translator.c:191-193]().

For information on plugin loading, TCG instrumentation hooks, and memory callbacks, see [Plugin System and Instrumentation](#3.4).

Sources: [accel/tcg/translator.c:191-193]()

---

## Debugging with GDB and Semihosting

The execution engine integrates closely with remote debugging and guest assistance features. The `gdbstub` module provides a remote debugging server with per-target register access and XML target descriptions, while semihosting and disassembler integration (`disas/`) support guest OS interaction and code analysis [hw/core/cpu-common.c:238-238]().

For details on remote debugging and semihosting, see [Debugging with GDB and Semihosting](#3.5).

Sources: [hw/core/cpu-common.c:238-238]()

---

