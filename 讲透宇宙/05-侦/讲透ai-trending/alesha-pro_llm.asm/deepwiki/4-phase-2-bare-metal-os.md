<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 4 Phase 2: Bare-Metal OS · fetched 2026-12-07 -->

# Phase 2: Bare-Metal OS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-baremetal-os/README.md](02-baremetal-os/README.md)
- [02-baremetal-os/kernel.asm](02-baremetal-os/kernel.asm)

</details>



This page provides a high-level overview of Phase 2 of the `llm.asm` codebase: a standalone, bootable x86-64 Multiboot 1 operating system kernel occupying roughly 24 KB (`~24.252` bytes stripped) that executes **Qwen/Qwen3-0.6B** directly on hardware or KVM. This implementation requires no underlying OS, no C runtime, no Rust, and no `libc`, booting in under 100 ms to an interactive multi-turn chat REPL or batch prompt.

For detailed technical breakdowns, see the child pages:
- [Boot & Long Mode Entry](#4.1)
- [SMP & Lock-Free Thread Pool](#4.2)
- [Kernel Main & Runtime Memory](#4.3)
- [Device Drivers (VGA, Serial, Keyboard, ACPI)](#4.4)
- [Booting & ISO Packaging](#4.5)

---

## Architecture Overview

The bare-metal kernel is structured as a pipeline that transitions from a 32-bit Multiboot loader environment into a fully populated 64-bit multi-core SMP environment running vectorized neural network kernels directly against physical memory.

```mermaid
graph TD
    sub5["Hardware / QEMU KVM"] -->|Multiboot 1| boot["boot.asm"]
    boot -->|Long Mode 64-bit| kernel["kernel.asm"]
    kernel -->|MADT Discovery| smp["smp.asm"]
    kernel -->|Arena Allocation| runtime["runtime.asm"]
    kernel -->|VGA/COM1/PS2| drivers["drivers.asm"]
    smp -->|Spin-Barrier Work| tp["ThreadPool"]
    runtime -->|Zero-Copy .asmbin| model["Transformer Forward"]
```
*Sources: [02-baremetal-os/boot.asm:1-50](), [02-baremetal-os/kernel.asm:1-50](), [02-baremetal-os/smp.asm:1-40]()*

---

## 4.1. Boot & Long Mode Entry

The boot sequence begins in `02-baremetal-os/boot.asm`, which exposes a standard Multiboot 1 header recognized by bootloaders such as GRUB, QEMU `-kernel`, and ISO hybrid boot images. The entry stub builds temporary 4 KiB page tables mapping identity and higher-half regions with 2 MiB huge pages, enables PAE and Long Mode in `CR4` and `EFER`, and jumps into 64-bit code. It also sets up a temporary Interrupt Descriptor Table (IDT), configures control registers for AVX/AVX-512 extensions (`CR0.MP`, `CR4.OSFXSR`, `CR4.OSXMMEXCPT`), and loads a 64-bit Global Descriptor Table (GDT).

The linker script `02-baremetal-os/linker.ld` defines the precise memory layout, placing the Multiboot header at the start of the `.text` section, bundling read-only data into `.rodata`, and aligning uninitialized zero-fill structures into `.bss` (`NOBITS`), producing a compact ELF executable stripped of dynamic section headers.

For details, see [Boot & Long Mode Entry](#4.1).

Sources: `02-baremetal-os/boot.asm`, `02-baremetal-os/linker.ld`

---

## 4.2. SMP & Lock-Free Thread Pool

Symmetric Multiprocessing (SMP) initialization is orchestrated by `02-baremetal-os/smp.asm`. The kernel parses the ACPI Multiple APIC Description Table (MADT) to discover local APIC IDs for all available application processors (APs). It copies a 16-bit real-mode bootstrap trampoline to low memory (`0x8000`), broadcasts an INIT-SIPI-SIPI Inter-Processor Interrupt sequence, and synchronizes AP startup.

Once online, APs enter a lock-free spin-barrier loop waiting for work dispatch items. During transformer forward passes, matrix multiplication (`matmul`) and multi-head attention blocks distribute row chunks across all online cores (`g_smp_online_cpus`) using zero-overhead atomic primitives and spinlocks, maximizing AVX2/FMA execution efficiency across up to 32 vCPUs.

For details, see [SMP & Lock-Free Thread Pool](#4.2).

Sources: `02-baremetal-os/smp.asm`

---

## 4.3. Kernel Main & Runtime Memory

The primary control flow resides in `02-baremetal-os/kernel.asm`, which initializes hardware subsystems, validates Multiboot magic numbers, parses the kernel command line (`opt_prompt_buf`, `opt_max_tok`, `opt_ctx_len`), binds the `.asmbin` model file zero-copy from RAM, prints the color boot banner, and enters either batch prompt execution or the interactive REPL console.

Memory management is handled by `02-baremetal-os/runtime.asm` and constants defined in `02-baremetal-os/os_constants.inc`. It carves physical memory arenas using a bump allocator, reserving isolated regions for the model weights, KV-cache arena (`~449 MiB` for 2048 context), and temporary scratchpads while tracking usage via `g_arena_used_mb`.

For details, see [Kernel Main & Runtime Memory](#4.3).

Sources: `02-baremetal-os/kernel.asm`, `02-baremetal-os/runtime.asm`, `02-baremetal-os/os_constants.inc`

---

## 4.4. Device Drivers (VGA, Serial, Keyboard, ACPI)

Low-level hardware interaction is encapsulated in `02-baremetal-os/drivers.asm`. It implements an 80x25 color text-mode VGA driver with attribute manipulation, a 115200 8N1 COM1 serial port driver for headless terminal control (`-nographic`), a PS/2 keyboard polling driver for scancode-to-ASCII translation, a Programmable Interval Timer (PIT) and RDTSC frequency calibration module for sub-microsecond benchmarking, and an ACPI PM1a control register wrapper (`qemu_shutdown`) for clean power-off states.

For details, see [Device Drivers (VGA, Serial, Keyboard, ACPI)](#4.4).

Sources: `02-baremetal-os/drivers.asm`

---

## 4.5. Booting & ISO Packaging

Deployment and packaging workflows are managed through the project Makefile and helper scripts. Developers can execute instant QEMU/KVM testing targets (`make os-run`) passing custom kernel command lines like `CMDLINE='prompt="..." max_tokens=64 shutdown=1'`. 

For real-metal or diskless VM deployment (such as Proxmox VE), `scripts/mkiso.sh` bundles the 23 KB kernel, GRUB2 Multiboot configuration, and the ~649 MiB `.asmbin` model into a self-contained hybrid BIOS+UEFI bootable ISO (`build/asm-llm-os.iso`), allowing the entire environment to run entirely out of RAM on zero-disk virtual machines.

For details, see [Booting & ISO Packaging](#4.5).

Sources: `02-baremetal-os/README.md`, `Makefile`, `scripts/mkiso.sh`

---

