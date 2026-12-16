<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 6 Platform Abstraction Layer · fetched 2026-11-17 -->

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-socket/test/manifest.json](core/iwasm/libraries/lib-socket/test/manifest.json)
- [core/shared/platform/common/memory/mremap.c](core/shared/platform/common/memory/mremap.c)
- [core/shared/platform/common/posix/platform_api_posix.cmake](core/shared/platform/common/posix/platform_api_posix.cmake)
- [core/shared/platform/common/posix/posix_blocking_op.c](core/shared/platform/common/posix/posix_blocking_op.c)
- [core/shared/platform/common/posix/posix_clock.c](core/shared/platform/common/posix/posix_clock.c)
- [core/shared/platform/common/posix/posix_file.c](core/shared/platform/common/posix/posix_file.c)
- [core/shared/platform/esp-idf/espidf_file.c](core/shared/platform/esp-idf/espidf_file.c)
- [core/shared/platform/include/platform_common.h](core/shared/platform/include/platform_common.h)
- [core/shared/platform/linux-sgx/shared_platform.cmake](core/shared/platform/linux-sgx/shared_platform.cmake)
- [core/shared/platform/rt-thread/rtt_file.c](core/shared/platform/rt-thread/rtt_file.c)
- [core/shared/platform/windows/win_clock.c](core/shared/platform/windows/win_clock.c)
- [core/shared/platform/windows/win_file.c](core/shared/platform/windows/win_file.c)
- [core/shared/platform/windows/win_util.c](core/shared/platform/windows/win_util.c)
- [core/shared/platform/windows/win_util.h](core/shared/platform/windows/win_util.h)
- [product-mini/platforms/windows/wasi_filtered_tests.json](product-mini/platforms/windows/wasi_filtered_tests.json)

</details>



The **Platform Abstraction Layer (PAL)** serves as the portability boundary of the WebAssembly Micro Runtime (WAMR). It decouples core runtime logic (`vmcore`) and libraries from target operating systems, real-time operating systems (RTOS), bare-metal hardware, and specialized secure environments (such as Intel SGX). By defining uniform interfaces for threading, memory management, file systems, clocks, and synchronization, the PAL allows WAMR to run seamlessly across POSIX-compliant systems, Windows, microcontrollers, and enclaves.

For detailed architecture and reference, refer to the child pages covering specific platform implementations, embedded RTOS ports, SGX enclaves, and shared utilities.

---

## 6.1. Platform API Surface and POSIX Implementation

The PAL splits its contracts into distinct abstraction headers: core engine requirements (`platform_api_vmcore`) and extended system service APIs (`platform_api_extension`) required by WASI and built-in libraries [core/shared/platform/include/platform_common.h:13-14](), [core/shared/platform/windows/win_file.c:6](). 

On POSIX-compliant environments (Linux, macOS, BSD), system calls and standard runtime requirements are mapped directly using POSIX primitives (`posix_file.c`, `posix_clock.c`). Similarly, Windows and ESP-IDF provide native translations to bridge WASI system calls and threading primitives to platform-specific APIs (`win_file.c`, `win_clock.c`, `espidf_file.c`).

```mermaid
graph TD
    subcode[Code Entity Space]
    A["platform_common.h"] -->|Defines API Contract| B["platform_internal.h"]
    B --> C["posix_file.c"]
    B --> D["win_file.c"]
    B --> E["espidf_file.c"]
    C -->|Maps to| F["fstat() / fstatat()"]
    D -->|Maps to| G["GetFileInformationByHandleEx()"]
    E -->|Maps to| H["ESP-IDF VFS"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 6.1: File and system API mapping across platform backends.*

For deep technical details, implementation specifics, and platform call signatures, see [Platform API Surface and POSIX Implementation](#6.1).

**Sources:**
- `core/shared/platform/include/platform_common.h:1-210`
- `core/shared/platform/windows/win_file.c:1-50`
- `core/shared/platform/common/posix/posix_file.c:1-45`
- `core/shared/platform/windows/win_clock.c:1-55`

---

## 6.2. RTOS and Embedded Platforms

Resource-constrained environments and microcontrollers require minimal footprint and lightweight threading models. WAMR provides native ports for several popular RTOS and embedded platforms, including Zephyr, NuttX, ESP-IDF, RIOT, RT-Thread, AliOS Things, and VxWorks.

These ports adapt the PAL synchronization primitives (mutexes, semaphores, condition variables) and dynamic memory allocation routines to match the scheduling and memory constraints of the underlying kernel.

```mermaid
graph TD
    subcode2[Embedded Runtime Space]
    A["Platform Abstraction Layer"] --> B["Zephyr Port"]
    A --> C["NuttX Port"]
    A --> D["ESP-IDF Port"]
    A --> E["RT-Thread Port"]
    B -->|Uses| F["k_mutex / k_sem"]
    C -->|Uses| G["pthread / sem_t"]
    D -->|Uses| H["FreeRTOS Primitives"]
    E -->|Uses| I["rt_mutex / rt_sem"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 6.2: Integration hierarchy for RTOS and embedded target platforms.*

For configuration flags, board-specific integration guides, and build scripts, see [RTOS and Embedded Platforms](#6.2).

**Sources:**
- `core/shared/platform/rt-thread/rtt_file.c:1-40`
- `core/shared/platform/esp-idf/espidf_file.c:1-35`

---

## 6.3. Intel SGX Platform

To support secure multi-tenancy and trusted execution environments (TEE), WAMR provides a specialized port for Intel Software Guard Extensions (SGX). This environment separates untrusted host code from the trusted enclave runtime via Enclave Definition Language (EDL) interfaces (`linux-sgx`).

The SGX platform adaptation layer implements protected file I/O, socket operations, thread management, and remote attestation libraries within the memory-encrypted enclave boundary.

For architecture specifics, EDL configurations, and enclave application samples, see [Intel SGX Platform](#6.3).

**Sources:**
- `core/shared/platform/linux-sgx/shared_platform.cmake:1-46`

---

## 6.4. Shared Utilities (`bh_*`)

The `bh_*` (Blinkenlights / ByteCode Heater utility) namespace supplies fundamental data structures and common helper functions used across the entire WAMR codebase. These utilities operate independently of any specific host operating system or hardware architecture.

Key modules include:
- **Logging & Diagnostics**: `bh_log` for formatted runtime logging (`platform_common.h`) [core/shared/platform/include/platform_common.h:59-67]().
- **Collections**: Dynamic vectors (`bh_vector`), hash maps (`bh_hashmap`), and queues (`bh_queue`).
- **Concurrency & Memory**: Atomic operations (`bh_atomic`) and memory allocation wrappers (`BH_MALLOC`, `BH_FREE`) [core/shared/platform/include/platform_common.h:28-57]().
- **Timing**: Cross-platform timer abstractions.

For API definitions, container usage examples, and utility functions, see [Shared Utilities (bh_*)](#6.4).

**Sources:**
- `core/shared/platform/include/platform_common.h:1-210`

---

