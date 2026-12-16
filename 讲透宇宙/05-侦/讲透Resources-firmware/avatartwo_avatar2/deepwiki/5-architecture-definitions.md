<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 5 Architecture Definitions · fetched 2026-11-16 -->

# Architecture Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/archs/__init__.py](avatar2/archs/__init__.py)
- [avatar2/archs/architecture.py](avatar2/archs/architecture.py)
- [avatar2/archs/arm.py](avatar2/archs/arm.py)
- [avatar2/archs/mips.py](avatar2/archs/mips.py)
- [avatar2/archs/x86.py](avatar2/archs/x86.py)
- [tests/pyperipheral/test_pyperipheral.py](tests/pyperipheral/test_pyperipheral.py)
- [tests/smoke/panda_thumb.py](tests/smoke/panda_thumb.py)

</details>



The **Architecture** abstraction layer in Avatar² provides a centralized repository for ISA-specific metadata. It ensures that various targets (QEMU, PANDA, GDB, etc.) and protocols share a consistent understanding of register layouts, instruction set properties, and toolchain configurations.

### The Architecture Base Class

All architecture definitions inherit from the `Architecture` base class defined in [avatar2/archs/architecture.py:6-49](). This class defines the interface for resolving executable paths for endpoints and provides a template for register mappings.

#### Executable Resolution
Avatar² uses a lazy resolution mechanism for toolchain binaries (like `arm-none-eabi-gdb` or `qemu-system-arm`). The `Architecture.resolve()` method [avatar2/archs/architecture.py:33-39]() allows targets to find their required executables only when needed, leveraging the `AvatarConfig` generated during installation [avatar2/archs/architecture.py:23]().

#### Architecture Entity Map
The following diagram illustrates how the `Architecture` class connects high-level ISA concepts to specific code entities used by protocols and targets.

**Architecture to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Architecture Class [avatar2/archs/architecture.py]"
        A["Architecture Base"]
        B["registers (dict)"]
        C["special_registers (dict)"]
        D["resolve()"]
    end

    subgraph "Code Consumption"
        E["GDBProtocol"]
        F["UnicornTarget"]
        G["QemuTarget"]
        H["Capstone/Keystone Plugins"]
    end

    B -->|"Register Indices"| E
    C -->|"GDB Expressions"| E
    A -->|"capstone_arch"| H
    D -->|"Executable Paths"| G
    B -->|"UC_REG_*"| F
```
Sources: [avatar2/archs/architecture.py:6-49](), [avatar2/archs/arm.py:11-40]()

---

### Architecture Metadata

Each concrete architecture class defines several key attributes used across the framework:

| Attribute | Description | Example (ARM) |
| --- | --- | --- |
| `registers` | Map of register names to their GDB-protocol indices. | `{'r0': 0, ...}` [avatar2/archs/arm.py:21-24]() |
| `unicorn_registers` | Map of names to Unicorn Engine constants. | `{'r0': UC_ARM_REG_R0, ...}` [avatar2/archs/arm.py:25-30]() |
| `special_registers` | Complex registers requiring GDB expressions. | `{'xpsr': {'gdb_expression': '$xpsr'}}` [avatar2/archs/arm.py:54]() |
| `capstone_arch` | Constant for the Capstone disassembler. | `CS_ARCH_ARM` [avatar2/archs/arm.py:34]() |
| `keystone_arch` | Constant for the Keystone assembler. | `KS_ARCH_ARM` [avatar2/archs/arm.py:36]() |
| `qemu_name` | The name used for QEMU executable/machine. | `'arm'` [avatar2/archs/arm.py:18]() |

---

### Supported Architectures

Avatar² groups architectures by family. Detailed information on each family is available in the respective child pages.

#### 1. ARM & ARM Cortex-M3
The ARM implementation supports both standard ARM and the M-class profile. It includes logic to handle the "Thumb-bit" discrepancy between different execution backends (e.g., PANDA vs. QEMU) via the `register_write_cb` [avatar2/archs/arm.py:57-78]().

*   **Key Classes:** `ARM`, `ARM_CORTEX_M3`, `ARMBE`.
*   **Special Features:** Automatic `xpsr` Thumb-bit enforcement during register writes [avatar2/archs/arm.py:81-82]().
*   **For details, see [ARM & ARM Cortex-M3 Architecture](#5.1).**

#### 2. x86 / x86_64
The x86 implementation handles both 32-bit and 64-bit modes. It provides extensive `special_registers` definitions for SSE (`xmm`) and AVX (`ymm`) registers, including the GDB expressions required to format these vector registers correctly [avatar2/archs/x86.py:34-134]().

*   **Key Classes:** `X86`, `X86_64`.
*   **Special Features:** Complex GDB formatting for vector registers (e.g., `$xmm0.v4_int32`).
*   **For details, see [x86 / x86_64 & MIPS Architecture](#5.2).**

#### 3. MIPS
MIPS support includes both Big Endian and Little Endian variants, with specific configurations for the 24Kf CPU model [avatar2/archs/mips.py:82-86]().

*   **Key Classes:** `MIPS32`, `MIPS_BE`, `MIPS_LE`, `MIPS_24KF`.
*   **For details, see [x86 / x86_64 & MIPS Architecture](#5.2).**

---

### ISA Inheritance and Specialization

The architecture layer uses Python inheritance to minimize redundancy. For example, `ARM_CORTEX_M3` inherits the base register map from `ARM` but overrides the `capstone_mode` to include `CS_MODE_THUMB` and `CS_MODE_MCLASS` [avatar2/archs/arm.py:42-51]().

**Inheritance Hierarchy and Tool Constants**
```mermaid
graph TD
    subgraph "Architecture Definitions"
        BASE["Architecture [architecture.py]"]
        ARM["ARM [arm.py]"]
        M3["ARM_CORTEX_M3 [arm.py]"]
        X86["X86 [x86.py]"]
        X64["X86_64 [x86.py]"]
    end

    BASE --> ARM
    ARM --> M3
    BASE --> X86
    X86 --> X64

    subgraph "Constants & Logic"
        M3_C["capstone_mode: CS_MODE_THUMB"]
        M3_L["register_write_cb()"]
        X64_W["word_size: 64"]
    end

    M3 -.-> M3_C
    M3 -.-> M3_L
    X64 -.-> X64_W
```
Sources: [avatar2/archs/arm.py:42-82](), [avatar2/archs/x86.py:143-175]()

**Sources:**
- [avatar2/archs/architecture.py:1-49]()
- [avatar2/archs/arm.py:1-94]()
- [avatar2/archs/x86.py:1-176]()
- [avatar2/archs/mips.py:1-86]()
- [avatar2/archs/__init__.py:1-5]()

---

