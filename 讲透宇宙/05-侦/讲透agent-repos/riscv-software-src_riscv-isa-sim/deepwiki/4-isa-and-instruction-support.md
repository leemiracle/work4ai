<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 4 ISA and Instruction Support · fetched 2026-11-19 -->

# ISA and Instruction Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.md](ChangeLog.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [disasm/disasm.ac](disasm/disasm.ac)
- [disasm/disasm.cc](disasm/disasm.cc)
- [disasm/isa_parser.cc](disasm/isa_parser.cc)
- [disasm/regnames.cc](disasm/regnames.cc)
- [riscv/arith.h](riscv/arith.h)
- [riscv/common.h](riscv/common.h)
- [riscv/disasm.h](riscv/disasm.h)
- [riscv/encoding.h](riscv/encoding.h)
- [riscv/insn_template.cc](riscv/insn_template.cc)
- [riscv/insn_template.h](riscv/insn_template.h)
- [riscv/isa_parser.h](riscv/isa_parser.h)
- [riscv/riscv.mk.in](riscv/riscv.mk.in)
- [riscv/tracer.h](riscv/tracer.h)
- [spike_dasm/spike_dasm.ac](spike_dasm/spike_dasm.ac)

</details>



## Purpose and Scope

This page documents how Spike handles RISC-V ISA configuration, instruction encoding, and extension support across base ISAs and various standard extensions. It provides a high-level architectural overview of the ISA parser, instruction decoding/disassembly framework, vector and floating-point engines, scalar/packed-SIMD extensions, and custom extension plug-ins.

As a parent page, this section introduces key subsystems and links to detailed child pages:
- For ISA string parsing, extension dependency resolution, and configuration validation, see [ISA Parser and Extension Management](#4.1).
- For instruction encodings (`encoding.h`), disassembler implementation, and opcode-overlap checking, see [Instruction Encoding and Disassembly](#4.2).
- For vector register files, `vectorUnit_t`, and vector instruction families, see [Vector Extension Implementation](#4.3).
- For SoftFloat library integration, IEEE 754 types, and rounding modes, see [Floating-Point Support](#4.4).
- For base integer, bit manipulation, scalar crypto, shadow stacks (`Zicfilp`/`Zicfiss`), and packed-SIMD extensions, see [Scalar and Packed-SIMD Extensions](#4.5).
- For the `extension_t` plugin mechanism and RoCC coprocessor interface, see [Custom Extensions and RoCC](#4.6).

Sources: [README.md:11-87](), [riscv/riscv.mk.in:1-85]()

---

## 4.1. ISA Parser and Extension Management

Spike uses an **ISA string** (e.g., `rv64imafdcv`) to configure which instruction set extensions are available. The `isa_parser_t` class parses these strings, populates an extension bitset, and resolves complex extension dependencies (such as `a` implying `zaamo` and `zalrsc`) via `extension_info_t` structures defined in [disasm/isa_parser.cc:55-116](). It also computes core architectural limits like maximum XLEN, VLEN, and ELEN as declared in [riscv/isa_parser.h:148-186]().

**ISA Parser Architecture**

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        Parser["isa_parser_t::isa_parser_t()"]
        Infos["extension_infos[]"]
        Table["extension_table"]
    end
    ISAString["--isa String"] --> Parser
    Parser --> Infos
    Infos --> Table
```
Sources: [disasm/isa_parser.cc:55-116](), [riscv/isa_parser.h:148-186]()

For detailed information on extension dependency resolution, configuration validation, and supported features, see [ISA Parser and Extension Management](#4.1).

---

## 4.2. Instruction Encoding and Disassembly

Instruction bit patterns and match/mask constants are auto-generated from the `riscv-opcodes` repository into `encoding.h` [riscv/encoding.h:1-8](). The `disassembler_t` class utilizes these definitions alongside specialized argument extractors (`xrd`, `xrs1`, `imm`, `csr`) implemented in [disasm/disasm.cc:24-194]() to translate binary machine instructions into human-readable assembly.

**Instruction Match/Mask Flow**

```mermaid
flowchart TB
    subgraph "Code Entity Space"
        Disasm["disassembler_t"]
        Insn["disasm_insn_t"]
        Func["disassembler_t::lookup()"]
    end
    MachineInsn["insn_t bits"] --> Func
    Func --> Disasm
    Disasm --> Insn
```
Sources: [riscv/encoding.h:1-8](), [disasm/disasm.cc:24-194](), [disasm/disasm.h:83-109]()

For details on instruction lookup tables, opcode-overlap checking (`check-opcode-overlap.t.cc`), and disassembly formatting, see [Instruction Encoding and Disassembly](#4.2).

---

## 4.3. Vector Extension Implementation

The Vector (V) extension is managed by the `vectorUnit_t` class, which handles vector register state, dynamic vector length (`vlen`), element width (`elen`), and execution macros (`v_ext_macros.h`) [riscv/isa_parser.h:155-156](). Specialized operations include vector cryptography (`Zvbb`, `Zvbc`, `Zvkned`) and bulk dot products as listed in [README.md:70-80]().

**Vector Unit Organization**

```mermaid
flowchart TB
    PROC["processor_t"]
    VEC_UNIT["vectorUnit_t"]
    REGS["Vector Register File vreg_t"]
    OPS["Vector Operations riscv/insns/v*.h"]
    
    PROC --> VEC_UNIT
    VEC_UNIT --> REGS
    VEC_UNIT --> OPS
```
Sources: [riscv/riscv.mk.in:51](), [README.md:26](), [README.md:70-80]()

### 4.3.1. Vector Instruction Families
Spike organizes vector instructions into modular implementation headers under `riscv/insns/v*.h`, covering arithmetic, saturating ops, permutation/slide/gather, mask operations, type conversions, reductions, and cryptographic augmentations.

For complete implementation details on vector registers and instruction families, see [Vector Extension Implementation](#4.3).

---

## 4.4. Floating-Point Support

Floating-point operations rely on the integrated SoftFloat library, providing full IEEE 754 compliance across single (`f32`), double (`f64`), quad (`f128`), half (`f16`), bfloat16 (`bf16`), and emerging low-precision formats (`e4m3`, `e5m2`) [README.md:20-22, 32](). The subsystem manages dynamic rounding modes, floating-point status flags, and exception handling [disasm/disasm.cc:150-153]().

Sources: [README.md:20-22, 32](), [disasm/disasm.cc:150-153]()

For details on SoftFloat integration, types, rounding modes, and exceptions, see [Floating-Point Support](#4.4).

---

## 4.5. Scalar and Packed-SIMD Extensions

Spike implements a vast range of scalar and packed-SIMD instruction set extensions, including base integer (I, E), multiply/divide (M), atomics (A), compressed instructions (C), bit manipulation (B, `Zba`, `Zbb`, `Zbc`, `Zbs`), scalar cryptography (`Zk*`), control-flow integrity shadow stacks (`Zicfilp`, `Zicfiss`), table-based compression (`Zcmp`, `Zcmt`), and packed-SIMD P extension macros [README.md:12-36](), [README.md:53-66](), and [riscv/riscv.mk.in:93-210]().

Sources: [README.md:12-36](), [README.md:53-66](), [riscv/riscv.mk.in:93-210]()

For implementation specifics on these scalar and packed-SIMD extensions, see [Scalar and Packed-SIMD Extensions](#4.5).

---

## 4.6. Custom Extensions and RoCC

For rapid prototyping and hardware acceleration testing, Spike provides the `extension_t` plugin mechanism and the `rocc_t` (RISC-V Coprocessor Interface) coprocessor framework [riscv/riscv.mk.in:36, 46](). Custom plugins can introduce user-defined instructions, custom CSRs, and state extensions loaded dynamically at runtime. Example plugins include `dummy_rocc` and `cflush`.

Sources: [riscv/riscv.mk.in:36, 46]()

For guidance on writing plugins, utilizing `rocc_t`, and adding custom CSRs, see [Custom Extensions and RoCC](#4.6).

---

