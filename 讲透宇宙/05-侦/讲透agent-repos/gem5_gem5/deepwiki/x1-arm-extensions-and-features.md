<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page ARM Extensions and Features · fetched 2026-11-19 -->

# ARM Extensions and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/ArmISA.py](src/arch/arm/ArmISA.py)
- [src/arch/arm/ArmSemihosting.py](src/arch/arm/ArmSemihosting.py)
- [src/arch/arm/ArmSystem.py](src/arch/arm/ArmSystem.py)
- [src/arch/arm/insts/misc64.cc](src/arch/arm/insts/misc64.cc)
- [src/arch/arm/insts/misc64.hh](src/arch/arm/insts/misc64.hh)
- [src/arch/arm/insts/sme.cc](src/arch/arm/insts/sme.cc)
- [src/arch/arm/insts/sme.hh](src/arch/arm/insts/sme.hh)
- [src/arch/arm/insts/sve.cc](src/arch/arm/insts/sve.cc)
- [src/arch/arm/insts/sve.hh](src/arch/arm/insts/sve.hh)
- [src/arch/arm/insts/sve_macromem.cc](src/arch/arm/insts/sve_macromem.cc)
- [src/arch/arm/insts/sve_macromem.hh](src/arch/arm/insts/sve_macromem.hh)
- [src/arch/arm/isa.cc](src/arch/arm/isa.cc)
- [src/arch/arm/isa.hh](src/arch/arm/isa.hh)
- [src/arch/arm/isa/formats/aarch64.isa](src/arch/arm/isa/formats/aarch64.isa)
- [src/arch/arm/isa/formats/sme.isa](src/arch/arm/isa/formats/sme.isa)
- [src/arch/arm/isa/formats/sve_2nd_level.isa](src/arch/arm/isa/formats/sve_2nd_level.isa)
- [src/arch/arm/isa/formats/sve_top_level.isa](src/arch/arm/isa/formats/sve_top_level.isa)
- [src/arch/arm/isa/insts/data64.isa](src/arch/arm/isa/insts/data64.isa)
- [src/arch/arm/isa/insts/misc64.isa](src/arch/arm/isa/insts/misc64.isa)
- [src/arch/arm/isa/insts/sve.isa](src/arch/arm/isa/insts/sve.isa)
- [src/arch/arm/isa/insts/sve_mem.isa](src/arch/arm/isa/insts/sve_mem.isa)
- [src/arch/arm/isa/templates/branch64.isa](src/arch/arm/isa/templates/branch64.isa)
- [src/arch/arm/isa/templates/data64.isa](src/arch/arm/isa/templates/data64.isa)
- [src/arch/arm/isa/templates/misc64.isa](src/arch/arm/isa/templates/misc64.isa)
- [src/arch/arm/isa/templates/sve.isa](src/arch/arm/isa/templates/sve.isa)
- [src/arch/arm/isa/templates/sve_mem.isa](src/arch/arm/isa/templates/sve_mem.isa)
- [src/arch/arm/isa/templates/vfp64.isa](src/arch/arm/isa/templates/vfp64.isa)
- [src/arch/arm/regs/misc.cc](src/arch/arm/regs/misc.cc)
- [src/arch/arm/regs/misc.hh](src/arch/arm/regs/misc.hh)
- [src/arch/arm/regs/misc_types.hh](src/arch/arm/regs/misc_types.hh)
- [src/arch/arm/semihosting.cc](src/arch/arm/semihosting.cc)
- [src/arch/arm/semihosting.hh](src/arch/arm/semihosting.hh)
- [src/arch/arm/system.cc](src/arch/arm/system.cc)
- [src/arch/arm/system.hh](src/arch/arm/system.hh)
- [src/dev/arm/FlashDevice.py](src/dev/arm/FlashDevice.py)

</details>



## Purpose and Scope

This document details the implementation of ARM architectural extensions in gem5, including Virtualization Host Extensions (VHE), Scalable Vector Extension (SVE), Scalable Matrix Extension (SME), and Security extensions. It explains the `ArmRelease` configuration mechanism, the integration of hardware features into the ISA, and the interaction between the system-level configuration and the instruction execution logic.

## Architectural Extensions Overview

gem5 supports a wide range of ARM features ranging from Armv8.0 to Armv9.4. These features are managed through the `ArmRelease` SimObject, which acts as a central repository for enabled architectural extensions.

### Feature Detection and Management

The `ArmRelease` class maintains a map of implemented extensions. The `ISA` object and `ArmSystem` query this object to determine if specific instructions or system registers should be available.

```mermaid
graph TD
    subgraph "Configuration Space"
        A["ArmRelease (Python/C++)"] -- "extensions" --> B["ArmExtension Enum"]
        C["ArmSystem"] -- "release" --> A
    end

    subgraph "ISA Implementation"
        D["ISA (C++)"] -- "release" --> A
        D -- "highestELIs64" --> E["Exception Level Logic"]
        D -- "sveVL / smeVL" --> F["Vector Lengths"]
    end

    subgraph "Instruction Execution"
        G["StaticInst::execute()"] -- "check release->has(FEAT_...)" --> A
        H["Decoder"] -- "Flavor / Extensions" --> G
    end

    A -- "has(ArmExtension)" --> G
```
Sources: [src/arch/arm/system.hh:70-91](), [src/arch/arm/isa.cc:111-130](), [src/arch/arm/ArmSystem.py:66-141]()

## ArmRelease and Extension Sets

Extensions are grouped into release classes in Python to simplify system setup. For example, `ArmDefaultRelease` includes standard Armv8.1 through Armv8.4 features.

| Release Class | Key Extensions Included | Source |
| :--- | :--- | :--- |
| `Armv8` | LPAE, VIRTUALIZATION, SECURITY, FEAT_AES, FEAT_CRC32 | [src/arch/arm/ArmSystem.py:188-198]() |
| `ArmDefaultRelease` | Armv8 + FEAT_LSE, FEAT_PAN, FEAT_SVE, FEAT_VHE, FEAT_SEL2 | [src/arch/arm/ArmSystem.py:201-230]() |
| `ArmDefaultSERelease` | FEAT_SVE, FEAT_SME, TME, FEAT_LSE | [src/arch/arm/ArmISA.py:53-86]() |

Sources: [src/arch/arm/ArmSystem.py:188-230](), [src/arch/arm/ArmISA.py:53-86]()

## Scalable Vector Extension (SVE) and SME

SVE and SME introduce variable-length vector and matrix registers. gem5 implements these by parameterizing the vector length (VL) at the system level.

### Vector Length Configuration
- **SVE VL**: Configured via `sve_vl` in `ArmSystem` or `sve_vl_se` in `ArmISA`. Length is in quadwords (128-bit blocks), supporting 1 to 16 blocks (up to 2048 bits). [src/arch/arm/ArmSystem.py:46-49](), [src/arch/arm/isa.cc:116-125]()
- **SME VL**: Configured via `sme_vl`. SME requires the length to be a power of 2. [src/arch/arm/ArmSystem.py:51-64]()

### SVE Instruction Decoding
SVE instructions are decoded through specialized functions in `aarch64.isa` and templates in `sve.isa`. The decoder generates type-specific implementations for different element sizes (8, 16, 32, 64-bit).

```mermaid
graph TB
    subgraph "SVE Decoder Logic"
        A["decodeSveInt (aarch64.isa)"] --> B["decodeSveUnaryPred (sve.isa)"]
        A --> C["decodeSveWideningReduc (sve.isa)"]
        D["decodeSveFp (aarch64.isa)"] --> E["SVE Floating Point Ops"]
    end

    subgraph "Type Dispatch (decodeSveUnaryPred)"
        B -- "size=0 (uint8_t)" --> F["BaseU<uint8_t>"]
        B -- "size=1 (uint16_t)" --> G["BaseU<uint16_t>"]
        B -- "size=2 (uint32_t)" --> H["BaseU<uint32_t>"]
        B -- "size=3 (uint64_t)" --> I["BaseU<uint64_t>"]
    end
```
Sources: [src/arch/arm/isa/formats/aarch64.isa:47-49](), [src/arch/arm/isa/insts/sve.isa:42-76](), [src/arch/arm/isa.hh:192-207]()

## Virtualization and Security Extensions

gem5 implements EL2 (Virtualization) and EL3 (Security) privilege levels, controlled by the presence of `VIRTUALIZATION` and `SECURITY` extensions in the `ArmRelease`.

### Virtualization Host Extensions (VHE)
When `FEAT_VHE` is enabled and `HCR_EL2.E2H` is set, register accesses are redirected. The `redirectRegVHE` function handles the mapping of EL1 registers to their EL2 equivalents when executing at EL2.

- **Key Function**: `int ISA::redirectRegVHE(int misc_reg)` [src/arch/arm/isa.hh:178-179]()
- **EL Detection**: `ExceptionLevel ArmSystem::highestEL()` determines the maximum supported level based on security and virtualization features. [src/arch/arm/system.hh:191-199]()

### Security State
The PE (Processing Element) state includes a security state (Secure/Non-Secure).
- **Check**: `bool ISA::inSecureState()` [src/arch/arm/isa.hh:185]()
- **Banking**: `snsBankedIndex64` handles register banking between Secure and Non-Secure states. [src/arch/arm/isa.hh:180]()

Sources: [src/arch/arm/system.hh:191-199](), [src/arch/arm/isa.hh:178-185]()

## Transactional Memory Extension (TME)

The Transactional Memory Extension (TME) is supported in gem5. When the `ArmExtension::TME` feature is enabled in the `ArmRelease`, a `BaseHTMCheckpoint` object, specifically an `HTMCheckpoint`, is created and associated with the `ThreadContext`. This checkpoint is used to manage the transactional state.

- **Enabling TME**: The `ISA::startup()` method checks if `release->has(ArmExtension::TME)` [src/arch/arm/isa.cc:161]().
- **HTM Checkpoint**: If TME is enabled, a `std::unique_ptr<BaseHTMCheckpoint>` is created and set on the `ThreadContext` [src/arch/arm/isa.cc:162-163]().

Sources: [src/arch/arm/isa.cc:161-163]()

## Semihosting

gem5 provides support for ARM semihosting, allowing guest software to interact with the host system. This is managed by the `ArmSemihosting` object within the `ArmSystem`.

- **Enabling Semihosting**: The `semihosting` parameter in `ArmSystem` controls whether semihosting is enabled [src/arch/arm/system.cc:83]().
- **Semihosting Calls**: The `ArmSystem::callSemihosting()` method dispatches to either `callSemihosting64()` or `callSemihosting32()` based on the current AArch state [src/arch/arm/system.cc:193-197](). These methods then delegate to the `ArmSemihosting` object's `call64()` or `call32()` methods [src/arch/arm/system.cc:180-183]().

Sources: [src/arch/arm/system.cc:83](), [src/arch/arm/system.cc:180-183](), [src/arch/arm/system.cc:193-197]()

## System Register Access and Faults

Architectural extensions often add new system registers (MiscRegs). These are defined in `src/arch/arm/regs/misc.cc`.

### Access Control and Trapping
Accesses to system registers are checked against the current Exception Level (EL) and enabled features.
- **`MiscRegOp64::generateTrap`**: Generates an exception if a register access is disallowed at the current EL. [src/arch/arm/insts/misc64.cc:126-130]()
- **Implementation Defined Registers**: The `impdefAsNop` flag in `ISA` allows the simulator to treat unimplemented `IMPDEF` registers as NOPs instead of faulting. [src/arch/arm/isa.cc:88-89]()

```mermaid
graph LR
    subgraph "Register Access Flow"
        A["MRS/MSR Instruction"] --> B["flattenMiscIndex"]
        B --> C["redirectRegVHE"]
        C --> D["checkFaultAccessAArch64SysReg"]
        D -- "Valid" --> E["readMiscReg / setMiscReg"]
        D -- "Invalid" --> F["generateTrap"]
    end
```
Sources: [src/arch/arm/insts/misc64.cc:114-130](), [src/arch/arm/isa.hh:164-182](), [src/arch/arm/regs/misc.cc:61-133]()

## Summary of Feature Detection Implementation

The following table maps architectural concepts to code entities:

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| Extension Presence | `ArmRelease::has(ArmExtension ext)` | Checks if a feature (e.g., `FEAT_LSE`) is enabled. |
| Current EL | `ISA::currEL()` | Returns the active Exception Level. |
| Vector Length | `ISA::getCurSveVecLenInBits()` | Calculates active SVE VL based on `ZCR_ELx`. |
| SysReg Mapping | `miscRegNum32ToIdx` | Map of MCR/MRC encodings to gem5 internal indices. |
| Fault Generation | `checkFaultAccessAArch64SysReg` | Logic for trapping system register accesses. |

Sources: [src/arch/arm/system.hh:76-84](), [src/arch/arm/isa.hh:189-192](), [src/arch/arm/regs/misc.cc:61-62](), [src/arch/arm/insts/misc64.cc:206-208]()

---

