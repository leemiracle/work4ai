<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 10 Utility Systems and Libraries · fetched 2026-11-16 -->

# Utility Systems and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [proxyclient/experiments/touchbar_apple_prepare.sh](proxyclient/experiments/touchbar_apple_prepare.sh)
- [proxyclient/experiments/touchbar_bad_apple.py](proxyclient/experiments/touchbar_bad_apple.py)
- [proxyclient/experiments/touchbar_rainbow.py](proxyclient/experiments/touchbar_rainbow.py)
- [proxyclient/m1n1/gpiola.py](proxyclient/m1n1/gpiola.py)
- [rust/Cargo.lock](rust/Cargo.lock)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/src/chainload.rs](rust/src/chainload.rs)
- [rust/src/dlmalloc.rs](rust/src/dlmalloc.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [src/math/exp2f_data.c](src/math/exp2f_data.c)
- [src/math/exp2f_data.h](src/math/exp2f_data.h)
- [src/math/expf.c](src/math/expf.c)
- [src/math/libm.h](src/math/libm.h)
- [src/math/powf.c](src/math/powf.c)
- [src/math/powf_data.c](src/math/powf_data.c)
- [src/math/powf_data.h](src/math/powf_data.h)
- [src/minilzlib/inputbuf.c](src/minilzlib/inputbuf.c)
- [src/minilzlib/minlzlib.h](src/minilzlib/minlzlib.h)
- [src/minilzlib/minlzma.h](src/minilzlib/minlzma.h)
- [src/minilzlib/xzstream.c](src/minilzlib/xzstream.c)
- [src/string.c](src/string.c)
- [src/tinf/tinf.h](src/tinf/tinf.h)
- [src/tinf/tinfgzip.c](src/tinf/tinfgzip.c)
- [src/tinf/tinflate.c](src/tinf/tinflate.c)
- [src/tinf/tinfzlib.c](src/tinf/tinfzlib.c)
- [src/types.h](src/types.h)
- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)
- [src/utils_asm.S](src/utils_asm.S)
- [sysinc/endian.h](sysinc/endian.h)
- [sysinc/math.h](sysinc/math.h)
- [sysinc/string.h](sysinc/string.h)

</details>



The m1n1 project includes a comprehensive set of utility systems and libraries that provide essential functionality used throughout the codebase. These utilities form the foundation for hardware interaction, data manipulation, debugging, and system monitoring. This page describes the core low-level utilities including register access, memory operations, timing, synchronization, and helper functions.

## Overview

The utility systems in M1N1 can be divided into several categories:

1.  **Core C Utilities** - Low-level functions for memory access, register manipulation, timing, and debugging.
2.  **Rust Utilities** - Memory allocation via `dlmalloc`, floating point support, and panic handling.
3.  **Standard Library Shims** - Embedded implementations of `string.h` and `math.h` suitable for a bare-metal environment.
4.  **Hardware Analysis Tools** - Logic analyzer implementations and specialized tracing utilities.

### Utility System Architecture

```mermaid
graph TD
    subgraph "Core C Utilities [src/utils.c]"
        C_MEM["Memory Access Functions"]
        C_REG["Register Manipulation"]
        C_TIME["Timing Functions"]
        C_DBG["Debug Utilities"]
        C_SYNC["Synchronization"]
    end

    subgraph "Rust Runtime [rust/src/lib.rs]"
        R_ALLOC["DLMalloc Allocator"]
        R_PANIC["Panic Handler"]
        R_FLOAT["Float Support"]
    end

    subgraph "Standard Libs [src/string.c, src/math/]"
        STR["String Library"]
        MATH["Math Library (libm)"]
    end

    subgraph "Hardware Analysis [proxyclient/m1n1/gpiola.py]"
        GPIO_LA["GPIOLogicAnalyzer"]
        VCD_GEN["VCD Generator"]
    end

    C_MEM --> R_ALLOC
    STR --> C_DBG
    C_REG --> GPIO_LA
```

Sources: [src/utils.h:1-10](), [src/utils.c:1-12](), [rust/src/lib.rs:1-35](), [proxyclient/m1n1/gpiola.py:9-32]()

## Core C Utilities

The C utilities provide fundamental low-level functions needed for system initialization, memory management, and hardware control.

### Memory Access Functions

The core memory access functions provide type-specific read and write operations for interacting with hardware registers and memory-mapped I/O (MMIO). These functions are implemented as inline assembly in `src/utils.h` to ensure proper memory ordering and atomic operations.

#### Memory Access API

| Function | Description | Implementation |
| :--- | :--- | :--- |
| `read64(addr)` | Read 64-bit value from address | `ldr %0, [%1]` [src/utils.h:30-35]() |
| `write64(addr, data)` | Write 64-bit value to address | `str %0, [%1]` [src/utils.h:37-40]() |
| `read32(addr)` | Read 32-bit value from address | `ldr %w0, [%1]` [src/utils.h:85-90]() |
| `write32(addr, data)` | Write 32-bit value to address | `str %w0, [%1]` [src/utils.h:92-95]() |
| `read16(addr)` | Read 16-bit value from address | `ldrh %w0, [%1]` [src/utils.h:140-145]() |
| `write16(addr, data)` | Write 16-bit value to address | `strh %w0, [%1]` [src/utils.h:147-150]() |
| `read8(addr)` | Read 8-bit value from address | `ldrb %w0, [%1]` [src/utils.h:197-202]() |
| `write8(addr, data)` | Write 8-bit value to address | `strb %w0, [%1]` [src/utils.h:204-207]() |

**Bit Manipulation Functions**
The header also provides atomic-like read-modify-write helpers using `orr` (set) and `bic` (clear) instructions:
*   `set64/32/16/8`: Sets bits [src/utils.h:42-52](), [src/utils.h:103-113]().
*   `clear64/32/16/8`: Clears bits [src/utils.h:54-64](), [src/utils.h:115-125]().
*   `mask64/32/16/8`: Clears and sets bits in one operation [src/utils.h:66-77](), [src/utils.h:127-138]().

#### Bulk Memory Operations
Optimized assembly implementations for bulk operations are provided in `src/utils_asm.S`. These use `ldp`/`stp` for 128-bit moves and standard `ldr`/`str` for smaller widths.

| Function | Description | Source |
| :--- | :--- | :--- |
| `memcpy128` | Copy in 16-byte chunks | [src/utils_asm.S:7-18]() |
| `memcpy64` | Copy in 8-byte chunks | [src/utils_asm.S:19-29]() |
| `memset64` | Fill with 8-byte pattern | [src/utils_asm.S:31-41]() |
| `memset8` | Fill with 1-byte pattern | [src/utils_asm.S:100-110]() |

### Timing and Synchronization

#### Timing Functions
M1n1 uses the ARM generic timer (`CNTPCT_EL0`) and frequency register (`CNTFRQ_EL0`) for delays and timeouts.

*   `udelay(u32 d)`: Busy-waits for `d` microseconds [src/utils.c:95-102]().
*   `timeout_calculate(u32 usec)`: Returns a future tick value [src/utils.c:116-120]().
*   `timeout_expired(u64 timeout)`: Returns true if the current tick exceeds `timeout` [src/utils.c:122-127]().

#### Synchronization Primitives
M1n1 implements a recursive spinlock using `ldaxr` (Load-Acquire Exclusive) and `stxr` (Store Exclusive) in `src/utils.c`.

*   `spin_lock(spinlock_t *lock)`: Acquires the lock. If the current CPU already owns it, increments `count` [src/utils.c:141-170]().
*   `spin_unlock(spinlock_t *lock)`: Decrements `count` and releases the lock if it reaches zero [src/utils.c:172-179]().

### Standard Libraries (C)

#### String Library (`src/string.c`)
A minimal implementation of the C standard string library, providing:
*   Memory operations: `memcpy`, `memmove`, `memcmp`, `memset`, `memchr` [src/string.c:9-83]().
*   String operations: `strcpy`, `strncpy`, `strcmp`, `strncmp`, `strlen`, `strnlen`, `strchr`, `strrchr`, `strstr` [src/string.c:85-214]().
*   `atol`: A naive ASCII to long converter [src/string.c:216-233]().

#### Math Library (`src/math/`)
M1n1 includes a port of `libm` components for floating-point math.
*   `expf(float)` [src/math/expf.c:1-5]().
*   `powf(float, float)` [src/math/powf.c:1-5]().
*   Definitions for `NAN` and `INFINITY` [sysinc/math.h:6-12]().

## Rust Infrastructure

The Rust implementation in m1n1 provides a safe environment for high-level logic (like AGX management or ADT parsing) while maintaining bare-metal compatibility.

*   **Global Allocator**: Uses `DLMalloc` as the `#[global_allocator]` [rust/src/lib.rs:34-35]().
*   **Panic Handling**: The `panic` function prints the panic info via `println!` and calls `flush_and_reboot()` [rust/src/lib.rs:42-47]().
*   **Allocation Error**: Handles OOM by panicking with the requested layout size [rust/src/lib.rs:49-53]().

## Hardware Analysis Utilities

### GPIO Logic Analyzer
The `GPIOLogicAnalyzer` class in `proxyclient/m1n1/gpiola.py` allows for high-speed sampling of GPIO pins and MMIO registers by JIT-compiling ARM assembly and running it on a secondary CPU core.

*   **Assembly Generation**: Dynamically builds a loop that samples pins and registers, storing them in a buffer [proxyclient/m1n1/gpiola.py:45-137]().
*   **VCD Export**: Converts captured data into Value Change Dump (VCD) format for viewing in tools like GTKWave [proxyclient/m1n1/gpiola.py:164-230]().

### Mapping Entity to Code Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        REG_RW["Register Read/Write"]
        HEX_DUMP["Memory Inspection"]
        LOCK["Multicore Sync"]
        TIMER["Microsecond Delay"]
        MALLOC["Memory Allocation"]
    end

    subgraph "Code Entity Space"
        REG_RW --- read32["read32() in src/utils.h"]
        REG_RW --- write32["write32() in src/utils.h"]
        HEX_DUMP --- hexdump_c["hexdump() in src/utils.c"]
        LOCK --- spin_lock["spin_lock() in src/utils.c"]
        TIMER --- udelay["udelay() in src/utils.c"]
        MALLOC --- DLMalloc["DLMalloc in rust/src/dlmalloc.rs"]
    end
```

Sources: [src/utils.h:85-95](), [src/utils.c:26-49](), [src/utils.c:95-102](), [src/utils.c:141-170](), [rust/src/lib.rs:34-35]()

## Miscellaneous Helpers

*   `ALIGN_UP(x, a)` / `ALIGN_DOWN(x, a)`: Macros for address alignment [src/utils.h:22-23]().
*   `ARRAY_SIZE(s)`: Calculates number of elements in a static array [src/utils.h:20]().
*   `is_heap(void *addr)`: Determines if an address belongs to the m1n1 heap region [src/utils.c:181-188]().
*   `top_of_memory_alloc(size_t size)`: Allocates memory from the top of available RAM, moving down and inserting guard pages [src/utils.c:206-223]().
*   `BIT(x)` / `GENMASK(msb, lsb)`: Bit manipulation macros [src/types.h:52-54]().
*   `FIELD_PREP(field, val)` / `FIELD_GET(field, val)`: Bitfield extraction and preparation [src/types.h:56-57]().

Sources: [src/utils.h:20-23](), [src/utils.c:181-223](), [src/types.h:52-57]()

---

