<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/game-report.yml](.github/ISSUE_TEMPLATE/game-report.yml)
- [.gitignore](.gitignore)
- [COMPATIBILITY.md](COMPATIBILITY.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [crates/zakuro-common/Cargo.toml](crates/zakuro-common/Cargo.toml)
- [crates/zakuro-common/src/bits.rs](crates/zakuro-common/src/bits.rs)
- [crates/zakuro-common/src/lib.rs](crates/zakuro-common/src/lib.rs)
- [crates/zakuro-common/src/result.rs](crates/zakuro-common/src/result.rs)
- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)
- [crates/zakuro-gpu/src/lib.rs](crates/zakuro-gpu/src/lib.rs)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for Nintendo 3DS hardware terminology, general emulator jargon, and Zakuro-specific implementation terms. Each entry covers its functional role, architectural significance, and precise Rust code pointers within the Zakuro workspace.

---

## Core Jargon & Architectural Terms

### High-Level Emulation (HLE)
An emulation strategy where operating system services, kernel primitives, and high-level application binary interfaces (ABIs) are intercepted and re-implemented in host code (Rust) rather than emulating raw underlying hardware coprocessors or low-level firmware instructions. In Zakuro, kernel supervisor calls are handled directly by dispatch routines in `crates/zakuro-core/src/kernel/svc.rs:34-109` [crates/zakuro-core/src/kernel/svc.rs:34-109]().

### Supervisor Calls (SVC)
Kernel entry points invoked by userland applications via ARM software interrupts (`svc` instructions). Zakuro decodes and executes these calls inside `dispatch`, handling memory operations, thread lifecycle, and synchronization primitives.
- **Code Pointer:** `crates/zakuro-core/src/kernel/svc.rs:34-109` [crates/zakuro-core/src/kernel/svc.rs:34-109]()

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        SVCTerm["Supervisor Call / SVC"]
    end
    subgraph CodeSpace["Code Entity Space"]
        SVCDispatch["zakuro_core::kernel::svc::dispatch"]
    end
    SVCTerm --> SVCDispatch
```
*Sources: crates/zakuro-core/src/kernel/svc.rs:34-109*

### PICA200
The 3DS custom mobile graphics processor architecture. Zakuro implements its command processor, register files, and execution units inside `zakuro-gpu`. The central GPU state machine is managed by the `Gpu` struct.
- **Code Pointer:** `crates/zakuro-gpu/src/lib.rs:140-178` [crates/zakuro-gpu/src/lib.rs:140-178]()

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        GPUEngine["PICA200 GPU Engine"]
        GPUMem["GPU Memory Interface"]
        FBConfig["Framebuffer Configuration"]
    end
    subgraph CodeSpace["Code Entity Space"]
        GPUStruct["zakuro_gpu::Gpu"]
        GPUMemTrait["zakuro_gpu::GpuMemory"]
        FBConfigStruct["zakuro_gpu::FramebufferConfig"]
    end
    GPUEngine --> GPUStruct
    GPUMem --> GPUMemTrait
    FBConfig --> FBConfigStruct
```
*Sources: crates/zakuro-gpu/src/lib.rs:31-108, crates/zakuro-gpu/src/lib.rs:140-178*

### GSP (Graphics Signal Processor)
The system service module responsible for mediating communication between applications and the PICA200 GPU, managing command lists, and handling display interrupts.

### TEV (Texture Environment)
The fixed-function fragment blending and combining unit of the PICA200, which configures multi-stage texture operations, color combiners, and environment variables.

---

## Formats & Filesystem Concepts

### NCCH (Nintendo Cartridge Container Header)
The standard container format for 3DS executable binaries and game partitions, encapsulating the ExeFS, RomFS, and banner data.

### ExeFS (Executable Filesystem)
A sub-partition within an NCCH container containing executable code segments (`code.bin`), system headers (`exheader.bin`), and symbol/relocation files.

### RomFS (Read-Only Filesystem)
A hierarchical read-only filesystem container embedded within 3DS titles used to distribute game assets, textures, models, and audio files.

### ExHeader (Extended Header)
A 1KB binary header inside the ExeFS containing process security signatures, dependency lists, system service access permissions, and memory/stack layout rules.

### CRO (Code Relocation Object)
Dynamically loadable module format used by 3DS titles for modular libraries and plugin architectures loaded at runtime via `ldr:ro` services.

---

## Memory & System Architecture

### FCRAM (Fast Compressed RAM)
The primary 128MB (or 256MB on New 3DS) system RAM pool accessible by both the ARM11 CPU cores and the PICA200 GPU via physical memory mappings (`FCRAM_PADDR`).

### TLS (Thread Local Storage)
A 4KB per-thread memory region mapped at a fixed virtual address space (`TLS_AREA_VADDR`) storing thread-specific execution data, IPC command buffers, and synchronization parameters.
- **Code Pointer:** `crates/zakuro-core/src/kernel/thread.rs:26-34` [crates/zakuro-core/src/kernel/thread.rs:26-34]()

### Address Arbiter
The 3DS kernel's native futex-equivalent synchronization primitive, allowing threads to sleep conditionally on a shared virtual memory address (`VAddr`) and wake upon specific write operations.
- **Code Pointer:** `crates/zakuro-core/src/kernel/sync.rs:83-90` [crates/zakuro-core/src/kernel/sync.rs:83-90]()

### Morton Order
A space-filling Z-order curve swizzling algorithm utilized by the PICA200 texture subsystem to optimize cache locality during hardware rasterization and texture sampling.

### Display Transfer
A hardware graphics operation that copies pixel data from one region of memory to another while performing optional color format conversions (e.g., RGB565 to RGBA8) and vertical/horizontal mirroring.

---

## Recompilation & Execution

### AOT Recompilation (Ahead-Of-Time Recompilation)
A performance optimization pipeline where guest ARM11 machine code is translated ahead-of-time into native host code (via `3dsrecomp`) rather than relying purely on instruction interpretation.

### Linked
The status of a recompiled module successfully bound to Zakuro's runtime execution environment through the `recomp-abi` interface, allowing native host execution speeds.

### Job / Stage
The modular workflow pipeline phases utilized by the frontend recompiler manager to track source modifications, toolchain execution, and binary hot-swapping.
- **Code Pointer:** `Cargo.toml:30` [Cargo.toml:30]()

---

## Graphics & Rendering Enhancements

### Interpolation Jumps
Metrics and detection helpers used by the frame interpolation engine to recognize frame pacing irregularities and smoothly interpolate uniform frame timings.
- **Code Pointer:** `crates/zakuro-gpu/src/lib.rs:175-176` [crates/zakuro-gpu/src/lib.rs:175-176]()

### Twins / Surfaces
Internal abstractions within the Vulkan hardware rasterizer backend representing synchronized GPU resources, framebuffers, and multi-buffered frame twins.
- **Code Pointer:** `crates/zakuro-gpu/src/lib.rs:25` [crates/zakuro-gpu/src/lib.rs:25]()

### Enhancements
Built-in application patches, tweaks, and speedups applied dynamically at runtime to alter game behaviors or unlock higher frame rates.

### Texture Pack
User-supplied directory structures containing high-resolution replacement image assets mapped to original game texture hashes by the texture subsystem.

---

## Multiplayer & Miscellaneous

### Download Play (DLP)
The 3DS local wireless feature allowing a host console to transmit mini-games or temporary client payloads to un-owned guest systems over wireless channels.

### UDS (Local Wireless / User Datagram Service)
The system service implementing local ad-hoc Wi-Fi multiplayer communication protocols between multiple 3DS systems.

### Room
A logical multiplayer networking connection session container grouping connected peers together in a virtual lobby or network match.

### Title ID
A unique 64-bit identifier assigned to every 3DS application, update, and system title, used for compatibility tracking, configuration persistence, and save data directory isolation.
- **Code Pointer:** `COMPATIBILITY.md:13-49` [COMPATIBILITY.md:13-49]()

---
*Sources: Cargo.toml:30, COMPATIBILITY.md:13-49, crates/zakuro-common/src/lib.rs:9-12, crates/zakuro-core/src/kernel/sync.rs:83-90, crates/zakuro-core/src/kernel/thread.rs:26-34, crates/zakuro-core/src/kernel/svc.rs:34-109, crates/zakuro-gpu/src/lib.rs:25, crates/zakuro-gpu/src/lib.rs:31-108, crates/zakuro-gpu/src/lib.rs:140-178, crates/zakuro-gpu/src/lib.rs:175-176*