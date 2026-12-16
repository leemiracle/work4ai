<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page RISC-V Vector Extension and Features · fetched 2026-11-19 -->

# RISC-V Vector Extension and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/amdgpu/vega/gpu_registers.cc](src/arch/amdgpu/vega/gpu_registers.cc)
- [src/arch/amdgpu/vega/gpu_registers.hh](src/arch/amdgpu/vega/gpu_registers.hh)
- [src/arch/amdgpu/vega/insts/gpu_static_inst.cc](src/arch/amdgpu/vega/insts/gpu_static_inst.cc)
- [src/arch/amdgpu/vega/operand.hh](src/arch/amdgpu/vega/operand.hh)
- [src/arch/generic/isa.hh](src/arch/generic/isa.hh)
- [src/arch/generic/vec_pred_reg.hh](src/arch/generic/vec_pred_reg.hh)
- [src/arch/generic/vec_reg.hh](src/arch/generic/vec_reg.hh)
- [src/arch/riscv/RiscvISA.py](src/arch/riscv/RiscvISA.py)
- [src/arch/riscv/faults.cc](src/arch/riscv/faults.cc)
- [src/arch/riscv/faults.hh](src/arch/riscv/faults.hh)
- [src/arch/riscv/insts/SConscript](src/arch/riscv/insts/SConscript)
- [src/arch/riscv/insts/standard.cc](src/arch/riscv/insts/standard.cc)
- [src/arch/riscv/insts/standard.hh](src/arch/riscv/insts/standard.hh)
- [src/arch/riscv/insts/unknown.hh](src/arch/riscv/insts/unknown.hh)
- [src/arch/riscv/insts/vector.cc](src/arch/riscv/insts/vector.cc)
- [src/arch/riscv/insts/vector.hh](src/arch/riscv/insts/vector.hh)
- [src/arch/riscv/interrupts.cc](src/arch/riscv/interrupts.cc)
- [src/arch/riscv/interrupts.hh](src/arch/riscv/interrupts.hh)
- [src/arch/riscv/isa.cc](src/arch/riscv/isa.cc)
- [src/arch/riscv/isa.hh](src/arch/riscv/isa.hh)
- [src/arch/riscv/isa/bitfields.isa](src/arch/riscv/isa/bitfields.isa)
- [src/arch/riscv/isa/decoder.isa](src/arch/riscv/isa/decoder.isa)
- [src/arch/riscv/isa/formats/amo.isa](src/arch/riscv/isa/formats/amo.isa)
- [src/arch/riscv/isa/formats/basic.isa](src/arch/riscv/isa/formats/basic.isa)
- [src/arch/riscv/isa/formats/compressed.isa](src/arch/riscv/isa/formats/compressed.isa)
- [src/arch/riscv/isa/formats/formats.isa](src/arch/riscv/isa/formats/formats.isa)
- [src/arch/riscv/isa/formats/fp.isa](src/arch/riscv/isa/formats/fp.isa)
- [src/arch/riscv/isa/formats/mem.isa](src/arch/riscv/isa/formats/mem.isa)
- [src/arch/riscv/isa/formats/standard.isa](src/arch/riscv/isa/formats/standard.isa)
- [src/arch/riscv/isa/formats/unknown.isa](src/arch/riscv/isa/formats/unknown.isa)
- [src/arch/riscv/isa/formats/vector_arith.isa](src/arch/riscv/isa/formats/vector_arith.isa)
- [src/arch/riscv/isa/formats/vector_conf.isa](src/arch/riscv/isa/formats/vector_conf.isa)
- [src/arch/riscv/isa/formats/vector_mem.isa](src/arch/riscv/isa/formats/vector_mem.isa)
- [src/arch/riscv/isa/includes.isa](src/arch/riscv/isa/includes.isa)
- [src/arch/riscv/isa/operands.isa](src/arch/riscv/isa/operands.isa)
- [src/arch/riscv/isa/templates/vector_arith.isa](src/arch/riscv/isa/templates/vector_arith.isa)
- [src/arch/riscv/isa/templates/vector_mem.isa](src/arch/riscv/isa/templates/vector_mem.isa)
- [src/arch/riscv/regs/misc.hh](src/arch/riscv/regs/misc.hh)
- [src/arch/riscv/types.hh](src/arch/riscv/types.hh)
- [src/arch/riscv/utility.hh](src/arch/riscv/utility.hh)
- [src/base/coroutine.hh](src/base/coroutine.hh)
- [src/base/coroutine.test.cc](src/base/coroutine.test.cc)
- [src/base/refcnt.hh](src/base/refcnt.hh)
- [src/base/refcnt.test.cc](src/base/refcnt.test.cc)
- [src/cpu/o3/rob.cc](src/cpu/o3/rob.cc)
- [src/cpu/o3/rob.hh](src/cpu/o3/rob.hh)
- [src/dev/arm/gic_v3_its.cc](src/dev/arm/gic_v3_its.cc)
- [src/dev/arm/gic_v3_its.hh](src/dev/arm/gic_v3_its.hh)
- [src/dev/arm/smmu_v3_ports.cc](src/dev/arm/smmu_v3_ports.cc)
- [src/dev/arm/smmu_v3_ports.hh](src/dev/arm/smmu_v3_ports.hh)
- [src/dev/arm/smmu_v3_proc.cc](src/dev/arm/smmu_v3_proc.cc)
- [src/dev/arm/smmu_v3_proc.hh](src/dev/arm/smmu_v3_proc.hh)
- [src/mem/ruby/common/SubBlock.cc](src/mem/ruby/common/SubBlock.cc)
- [src/mem/ruby/common/SubBlock.hh](src/mem/ruby/common/SubBlock.hh)

</details>



## Purpose and Scope

This page documents gem5's implementation of the RISC-V Vector Extension (RVV) and other ISA features beyond the base integer instruction set. The vector extension provides SIMD capabilities with configurable vector lengths and element widths. This page covers vector configuration, control/status registers, instruction decomposition, and memory operations.

For information about basic RISC-V instruction decoding and format templates, see [RISC-V Instruction Decoding](6.3.1). For general RISC-V architecture details including privilege modes and system registers, see [RISC-V Architecture](6.3).

---

## Vector Extension Configuration

The RISC-V Vector Extension is configured at ISA instantiation time with two primary parameters: **VLEN** (vector register length in bits) and **ELEN** (maximum element width in bits). These parameters are defined in the ISA class and control the behavior of all vector operations.

### Configuration Parameters

```mermaid
graph TB
    ISAParams["RiscvISAParams<br/>(src/arch/riscv/RiscvISA.py)"]
    ISA["RiscvISA::ISA<br/>(src/arch/riscv/isa.hh)"]
    
    ISAParams -->|"enable_rvv"| ISA
    ISAParams -->|"vlen (8-65536)"| ISA
    ISAParams -->|"elen (8-64)"| ISA
    
    ISA -->|"enableRvv"| VectorInsts["Vector Instructions"]
    ISA -->|"vlen"| VectorInsts
    ISA -->|"elen"| VectorInsts
    
    ISA -->|"set misa.rvv=1"| MISA["MISA Register"]
    ISA -->|"set status.vs"| STATUS["STATUS Register"]
    
    VectorInsts -->|"getVlmax()"| VLMAX["Calculate VLMAX"]
    VectorInsts -->|"getSew()"| SEW["Extract SEW"]
    VectorInsts -->|"getVflmul()"| LMUL["Extract LMUL"]
```

**Configuration in ISA Class:**

The vector configuration is stored in the `ISA` class and checked at instruction execution:

- `enableRvv` (boolean): Master enable flag for vector extension.
- `vlen` (unsigned): Vector register length in bits (must be power of 2, range 8-65536).
- `elen` (unsigned): Maximum element width in bits (must be power of 2, range 8-64).

[src/arch/riscv/isa.hh:81-98]()

At initialization, if RVV is enabled, the ISA sets `misa.rvv = 1` and initializes `status.vs = VPUStatus::INITIAL` to indicate vector unit state.

[src/arch/riscv/isa.cc:420-423]()

### Dynamic Vector Configuration

During execution, vector instructions use dynamic configuration from the `vtype` CSR and vector length `vl`:

| Field | Bits | Description |
|-------|------|-------------|
| `vsew` | [5:3] | Selected Element Width: 0=8b, 1=16b, 2=32b, 3=64b |
| `vlmul` | [2:0] | Length Multiplier: -3=1/8, -2=1/4, -1=1/2, 0=1, 1=2, 2=4, 3=8 |
| `vta` | [6] | Tail Agnostic: 0=undisturbed, 1=agnostic (set to 1s) |
| `vma` | [7] | Mask Agnostic: 0=undisturbed, 1=agnostic (set to 1s) |
| `vill` | [63] | Illegal vtype: 1=illegal configuration |

The `VLMAX` (maximum vector length) is computed as: `VLMAX = (VLEN / SEW) × LMUL`.

[src/arch/riscv/insts/vector.cc:61-76]()

**Sources:** [src/arch/riscv/isa.hh:81-98](), [src/arch/riscv/isa.cc:302-326](), [src/arch/riscv/isa.cc:420-423](), [src/arch/riscv/insts/vector.cc:61-76](), [src/arch/riscv/RiscvISA.py:51-62]()

---

## Vector Control and Status Registers

The vector extension adds several control and status registers (CSRs) for managing vector operations. These registers are accessed through standard CSR instructions and are mapped to `MISCREG_*` indices.

### Vector CSR Map

```mermaid
graph LR
    subgraph "Vector CSRs"
        VSTART["MISCREG_VSTART<br/>Start element index"]
        VL["MISCREG_VL<br/>Vector length"]
        VTYPE["MISCREG_VTYPE<br/>Vector type config"]
        VLENB["MISCREG_VLENB<br/>VLEN in bytes"]
        VXSAT["MISCREG_VXSAT<br/>Fixed-point sat flag"]
        VXRM["MISCREG_VXRM<br/>Fixed-point round mode"]
        VCSR["MISCREG_VCSR<br/>vxsat | vxrm<<1"]
    end
    
    subgraph "PCState Integration"
        PCState["RiscvISA::PCState"]
        PCState -->|"stores"| VL_PC["vl()"]
        PCState -->|"stores"| VTYPE_PC["vtype()"]
    end
    
    subgraph "ISA Access"
        readMiscReg["ISA::readMiscReg()"]
        setMiscReg["ISA::setMiscReg()"]
    end
    
    VSTART --> readMiscReg
    VXSAT --> readMiscReg
    VXRM --> readMiscReg
    VCSR --> readMiscReg
    VLENB --> readMiscReg
    
    VL_PC --> readMiscReg
    VTYPE_PC --> readMiscReg
    
    readMiscReg --> VectorInst["Vector Instruction<br/>Execution"]
    setMiscReg --> PCState
```

### CSR Implementation

The vector CSRs are defined in the miscellaneous register index enumeration:

[src/arch/riscv/regs/misc.hh:198-207]()

**Key CSR Behaviors:**

1. **VLENB (Vector Length in Bytes)**: Read-only register that returns `vlen >> 3`. This is computed on-demand rather than stored.

[src/arch/riscv/isa.cc:627-630]()

2. **VL and VTYPE**: These are stored in the `PCState` rather than the ISA `miscRegFile`, allowing them to vary per-instruction during speculative execution.

[src/arch/riscv/isa.cc:631-640]()

3. **VCSR (Vector CSR)**: This is a composite register computed from `vxsat | (vxrm << 1)`.

[src/arch/riscv/isa.cc:641-646]()

### VPU Status Management

Vector instructions must update the VPU status (`status.vs`) to track whether vector registers are dirty. The `updateVPUStatus()` function is called at the beginning of each vector instruction:

[src/arch/riscv/isa.cc:1227-1268]()

This function:
- Checks if the vector extension is enabled (`misa.rvv`).
- Validates that `vtype` is not illegal (`vtype.vill == 0`) if `check_vill` is true.
- Sets `status.vs = DIRTY` if `set_dirty` is true.
- Returns an `IllegalInstFault` if RVV is disabled or vtype is illegal.

**Sources:** [src/arch/riscv/regs/misc.hh:198-207](), [src/arch/riscv/isa.cc:627-646](), [src/arch/riscv/isa.cc:1227-1268]()

---

## Vector Instruction Formats and Categories

Vector instructions are organized into multiple categories based on their operand types. Each category has distinct encoding patterns and operand configurations in the decoder.

### Instruction Categories

```mermaid
graph TB
    subgraph "Vector Arithmetic Categories"
        OPIVV["OPIVV<br/>vector-vector"]
        OPIVX["OPIVX<br/>vector-scalar"]
        OPIVI["OPIVI<br/>vector-immediate"]
        OPMVV["OPMVV<br/>vector-vector mask"]
        OPMVX["OPMVX<br/>vector-scalar mask"]
    end
    
    subgraph "Vector Memory Categories"
        UnitStride["Unit-Stride<br/>vle/vse"]
        Strided["Strided<br/>vlse/vsse"]
        Indexed["Indexed<br/>vluxei/vsuxei"]
        Segment["Segmented<br/>vlseg/vsseg"]
        WholeReg["Whole Register<br/>vl1re/vs1r"]
    end
    
    subgraph "Vector Configuration"
        VSETVLI["vsetvli<br/>set vl, vtype"]
        VSETIVLI["vsetivli<br/>set vl imm, vtype"]
        VSETVL["vsetvl<br/>set vl, vtype"]
    end
    
    OPIVV -->|"vs1, vs2"| VectorIntFormat
    OPIVX -->|"rs1, vs2"| VectorIntFormat
    OPIVI -->|"imm, vs2"| VectorIntFormat
    
    VectorIntFormat["VectorIntFormat<br/>Macro/Micro Split"]
```

### Format Definitions

The `VectorIntFormat` in the ISA decoder handles most vector arithmetic operations. It determines source and destination register indices based on the instruction category:

[src/arch/riscv/isa/formats/vector_arith.isa:195-286]()

**Operand Configuration by Category:**

| Category | Source 1 | Source 2 | Immediate | Destination |
|----------|----------|----------|-----------|-------------|
| OPIVV | `vs1` (vector) | `vs2` (vector) | - | `vd` (vector) |
| OPIVX | `rs1` (scalar) | `vs2` (vector) | - | `vd` (vector) |
| OPIVI | - | `vs2` (vector) | `vecimm` | `vd` (vector) |
| OPMVV | `vs1` (vector) | `vs2` (vector) | - | `vd` (mask) |
| OPMVX | `rs1` (scalar) | `vs2` (vector) | - | `vd` (mask) |

### Vector Configuration Instructions

Vector configuration instructions (`vsetvli`, `vsetivli`, `vsetvl`) set the vector length and type for subsequent vector operations:

[src/arch/riscv/isa/formats/vector_conf.isa:1-120]()

These instructions use the `VConfOp` class which decodes the `zimm` field to extract `vsew`, `vlmul`, `vta`, and `vma` settings.

[src/arch/riscv/insts/vector.cc:93-128]()

**Sources:** [src/arch/riscv/isa/formats/vector_arith.isa:195-286](), [src/arch/riscv/isa/formats/vector_conf.isa:1-120](), [src/arch/riscv/insts/vector.cc:78-128](), [src/arch/riscv/insts/vector.hh:73-100]()

---

## Macro/Micro-op Decomposition

Complex vector instructions are decomposed into multiple micro-operations to handle vector register groups (LMUL > 1) and operations that exceed hardware vector length limits. This decomposition occurs at decode time.

### Decomposition Architecture

```mermaid
graph TB
    subgraph "Decoder (src/arch/riscv/isa/decoder.isa)"
        VectorMacroInst["VectorArithMacroInst<br/>Created at decode"]
        VectorMacroInst -->|"computes num_microops"| NumMicro["num_microops =<br/>vtype_regs_per_group(vtype)"]
    end
    
    subgraph "Micro-op Generation (src/arch/riscv/isa/templates/vector_arith.isa)"
        NumMicro --> Loop["For i in 0..num_microops"]
        Loop -->|"micro_vl = min(vl, micro_vlmax)"| MicroInst["VectorArithMicroInst<br/>microIdx = i"]
        
        MicroInst -->|"first microop"| First["setFirstMicroop()"]
        MicroInst -->|"last microop"| Last["setLastMicroop()"]
        MicroInst -->|"all microops"| Delayed["setDelayedCommit()"]
    end
    
    subgraph "Execution"
        MicroInst -->|"execute()"| UpdateVPU["updateVPUStatus()"]
        UpdateVPU --> ReadOperands["Read vector operands<br/>with microIdx offset"]
        ReadOperands --> Compute["Compute for<br/>microVl elements"]
        Compute --> WriteResult["Write result"]
    end
    
    subgraph "Register Indexing"
        ReadOperands -->|"vecRegClass[vs1 + microIdx]"| VS1Reg["VS1 Register Group"]
        ReadOperands -->|"vecRegClass[vs2 + microIdx]"| VS2Reg["VS2 Register Group"]
        WriteResult -->|"vecRegClass[vd + microIdx]"| VDReg["VD Register Group"]
    end
```

### Macro Instruction Construction

The macro instruction constructor calculates how many micro-ops are needed based on the vector configuration:

[src/arch/riscv/isa/templates/vector_arith.isa:106-134]()

**Key calculations:**

1. `num_microops = vtype_regs_per_group(vtype)`: Number of vector registers in the group based on LMUL.
2. `micro_vlmax = vtype_VLMAX(vtype, vlen, true)`: Maximum elements per micro-op.
3. `micro_vl = min(remaining_vl, micro_vlmax)`: Actual elements for this micro-op.

### Micro Instruction Execution

Each micro-op operates on a portion of the vector registers. The `execute` method handles element-wise logic:

[src/arch/riscv/isa/templates/vector_arith.isa:181-210]()

The element index `ei` is computed as:
```c++
uint32_t ei = i + vtype_VLMAX(vtype, vlen, true) * this->microIdx;
```

This ensures that elements are correctly distributed across micro-ops when `vl > micro_vlmax`.

### Tail and Mask Agnostic Policies

Vector instructions implement tail-agnostic (`vta`) and mask-agnostic (`vma`) policies:

- **Tail elements** (indices >= vl): Set to 1s if `vta=1`, otherwise undisturbed.
- **Masked-off elements** (mask bit = 0): Set to 1s if `vma=1`, otherwise undisturbed.

Implementation uses the `COPY_OLD_VD` macro to conditionally copy previous destination values:

[src/arch/riscv/isa/templates/vector_arith.isa:32-48]()

**Sources:** [src/arch/riscv/isa/templates/vector_arith.isa:92-210](), [src/arch/riscv/insts/vector.hh:133-161](), [src/arch/riscv/insts/vector.cc:141-169]()

---

## Vector Memory Operations

Vector memory instructions support multiple addressing modes and can be decomposed into micro-ops for large vector lengths or segmented loads/stores.

### Vector Load/Store Categories

```mermaid
graph TB
    subgraph "Unit-Stride Operations"
        VLE["vle{8,16,32,64}_v<br/>Unit-stride load"]
        VSE["vse{8,16,32,64}_v<br/>Unit-stride store"]
        VLEFF["vle{8,16,32,64}ff_v<br/>Fault-only-first load"]
    end
    
    subgraph "Strided Operations"
        VLSE["vlse{8,16,32,64}_v<br/>Strided load"]
        VSSE["vsse{8,16,32,64}_v<br/>Strided store"]
    end
    
    subgraph "Indexed Operations"
        VLUXEI["vluxei{8,16,32,64}_v<br/>Unordered indexed load"]
        VLOXEI["vloxei{8,16,32,64}_v<br/>Ordered indexed load"]
        VSUXEI["vsuxei{8,16,32,64}_v<br/>Unordered indexed store"]
        VSOXEI["vsoxei{8,16,32,64}_v<br/>Ordered indexed store"]
    end
    
    subgraph "Segmented Operations"
        VLSEG["vlseg{2-8}e{8,16,32,64}_v<br/>Segmented load"]
        VSSEG["vsseg{2-8}e{8,16,32,64}_v<br/>Segmented store"]
    end
    
    subgraph "Whole Register Operations"
        VL1RE["vl{1,2,4,8}re{8,16,32,64}_v<br/>Load whole register"]
        VS1R["vs{1,2,4,8}r_v<br/>Store whole register"]
    end
    
    VLE --> MicroDecomp["Micro-op Decomposition"]
    VLSE --> MicroDecomp
    VLUXEI --> MicroDecomp
    VLSEG --> MicroDecomp
```

### Unit-Stride Load Implementation

Unit-stride loads are the most common vector memory operation. The macro instruction creates micro-ops based on vector length:

[src/arch/riscv/isa/templates/vector_mem.isa:59-95]()

**Micro-op execution:**

1. **execute/initiateAcc**: Compute effective address `EA`, set up memory request.
2. **completeAcc**: After memory read, distribute data to vector register elements using `memacc_code`.

[src/arch/riscv/isa/templates/vector_mem.isa:143-189]()

### Indexed Load/Store

Indexed loads use a vector of indices to gather/scatter data from/to memory. The decoder handles these by mapping indices to micro-ops:

[src/arch/riscv/isa/decoder.isa:746-783]()

### Segmented Load/Store

Segmented operations load/store multiple contiguous fields (segments) per vector element. The `NF` field specifies the number of fields (2-8):

[src/arch/riscv/isa/decoder.isa:608-657]()

### Fault-Only-First Loads

Fault-only-first loads (`vleff`) update `vl` if a memory fault occurs. This is implemented through a special trim micro-op `VlFFTrimVlMicroOp`:

[src/arch/riscv/isa/templates/vector_mem.isa:87-89]()

**Sources:** [src/arch/riscv/isa/templates/vector_mem.isa:29-265](), [src/arch/riscv/isa/decoder.isa:598-784](), [src/arch/riscv/isa/formats/vector_mem.isa:1-286]()

---

## Other ISA Extensions

### Hypervisor Extension (H-Extension)

The H-extension adds support for two-level address translation and virtual supervisor mode. The implementation includes `GSTAGE` (G-stage) translation logic and specialized fault handling:

[src/arch/riscv/faults.cc:160-172]()

### Compressed Instructions (C-Extension)

The C-extension provides 16-bit compressed instruction encodings. These are decoded based on the `QUADRANT` field in the decoder:

[src/arch/riscv/isa/decoder.isa:43-536]()

### Physical Memory Protection (PMP)

The PMP implementation checks permissions for physical addresses. The `PMP` class manages the PMP table and performs access checks:

[src/arch/riscv/isa.cc:1190-1200]()

The `pmpCheck` function validates if a request (`RequestPtr`) at a specific privilege mode (`PrivilegeMode`) has the required permissions (Read/Write/Execute) for its physical address range.

### Smrnmi Extension

The Smrnmi extension adds resumable non-maskable interrupts with dedicated CSRs like `mnscratch`, `mnepc`, `mncause`, and `mnstatus`:

[src/arch/riscv/regs/misc.hh:252-257]()

**Sources:** [src/arch/riscv/isa.cc:1190-1200](), [src/arch/riscv/faults.cc:160-172](), [src/arch/riscv/isa/decoder.isa:43-536](), [src/arch/riscv/regs/misc.hh:252-257]()

---

## Key Implementation Details

### Vector Register File

Vector registers are implemented using the `vreg_t` type. Register indices are calculated as `vecRegClass[vd + microIdx]` to access register groups.

[src/arch/riscv/utility.hh:155-162]()

### Floating-Point Vector Operations

Vector floating-point operations use the RISC-V softfloat library and respect the floating-point rounding mode (`frm`):

[src/arch/riscv/isa/templates/vector_arith.isa:64-68]()

### Performance Considerations

The macro/micro-op decomposition introduces overhead but allows:

1. Handling arbitrary vector lengths with fixed hardware resources.
2. Proper exception handling and precise state for each element.
3. Correct interaction with memory system and caches.
4. Support for out-of-order execution in O3CPU.

**Sources:** [src/arch/riscv/isa.cc:317-322](), [src/arch/riscv/isa/templates/vector_arith.isa:64-68](), [src/arch/riscv/utility.hh:155-162]()

---

