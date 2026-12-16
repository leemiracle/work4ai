<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · extra page Thumb-16 and Thumb-32 Decoders · fetched 2026-11-16 -->

# Thumb-16 and Thumb-32 Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mix_probe.rs](examples/mix_probe.rs)
- [src/emulator/cpu/disasm.rs](src/emulator/cpu/disasm.rs)
- [src/emulator/cpu/thumb16.rs](src/emulator/cpu/thumb16.rs)
- [src/emulator/cpu/thumb32.rs](src/emulator/cpu/thumb32.rs)
- [src/emulator/loader.rs](src/emulator/loader.rs)

</details>



This page details the instruction decoding and execution infrastructure for Thumb-16 and Thumb-32 instruction sets within Capybara's ARMv7-M (Cortex-M3) CPU core. It covers the high-performance dispatch tables, arithmetic helpers, IT block state tracking, bitfield operations, and the built-in disassembler.

---

## 1. Instruction Dispatch Architecture

The execution pipeline routes incoming instructions through two primary decoder structs: `Thumb16` and `Thumb32`. Instruction fetching starts by reading a 16-bit halfword via the memory bus. Based on the opcode bit patterns, the engine determines whether the instruction is a standard 16-bit instruction or the prefix of a 32-bit Thumb-2 instruction.

The `Thumb16::execute` function inspects the upper nibble (`w >> 12`) to form an efficient jump table for 16-bit instructions [src/emulator/cpu/thumb16.rs:30-140](). Similarly, `Thumb32::execute` inspects the upper byte of the first halfword (`w1 >> 8`) to dispatch 32-bit instructions such as long data transfers, multiple accesses, and data processing extensions [src/emulator/cpu/thumb32.rs:24-29]().

```mermaid
graph TD
    Fetch["BusReadU16"] --> CheckWidth{"Is32Bit?"}
    CheckWidth -- "No (Thumb-16)" --> T16["Thumb16::execute"]
    CheckWidth -- "Yes (Thumb-32)" --> T32["Thumb32::execute"]
    
    T16 --> T16Nibble["InspectUpperNibble w >> 12"]
    T16Nibble --> T16Decoders["exec_decalage / exec_alu / exec_ldr_str_imm"]
    
    T32 --> T32Byte["InspectUpperByte w1 >> 8"]
    T32Byte --> T32Decoders["exec_transfert / exec_acces_multiple / exec_donnees"]

    style Fetch fill:none,stroke:#000,stroke-width:1px
    style T16 fill:none,stroke:#000,stroke-width:1px
    style T32 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Instruction dispatch flow mapping architectural routing to code entities.*

Sources: `src/emulator/cpu/thumb16.rs:17-140` [src/emulator/cpu/thumb16.rs:17-140](), `src/emulator/cpu/thumb32.rs:10-30` [src/emulator/cpu/thumb32.rs:10-30]()

---

## 2. Arithmetic Helpers and Flag Calculations

Arithmetic operations update the ARM architectural flags stored in `Registers` (Negative, Zero, Carry, Overflow). Operations like additions, subtractions, and comparisons delegate to helper functions that calculate the exact carry and overflow bits required by the ARMv7-M specification.

For example, `add_with_carry` computes the sum alongside carry-out and overflow conditions, ensuring correct arithmetic status updates across shifts and immediate offsets [src/emulator/cpu/thumb32.rs:1-155](). Shift operations within `Thumb16::exec_decalage` handle `LSL`, `LSR`, `ASR`, and `ROR`, capturing the last shifted-out bit into the Carry flag (`regs.set_flag_c`) [src/emulator/cpu/thumb16.rs:143-172]().

Sources: `src/emulator/cpu/thumb16.rs:143-172` [src/emulator/cpu/thumb16.rs:143-172](), `src/emulator/cpu/thumb32.rs:1-155` [src/emulator/cpu/thumb32.rs:1-155]()

---

## 3. If-Then (IT) Block Handling

The ARMv7-M architecture supports conditional execution of up to four consecutive instructions via IT blocks. Capybara tracks this state using the `regs.itstate` bitfield [src/emulator/cpu/thumb16.rs:91-99]().

When an `IT` instruction (`0xBF00` mask prefix) is encountered in `Thumb16::execute`, the mask and condition fields are written directly to `regs.itstate` [src/emulator/cpu/thumb16.rs:91-99](). During instruction step execution, conditional evaluation checks whether the current instruction should execute or be skipped based on the active IT state.

Sources: `src/emulator/cpu/thumb16.rs:90-105` [src/emulator/cpu/thumb16.rs:90-105]()

---

## 4. Bitfield Operations and Data Processing

Data processing instructions span both 16-bit and 32-bit decoders. Thumb-32 introduces advanced bitfield manipulation, bit-band aliases, 16-bit immediate loads (`MOVW`/`MOVT`), and saturated arithmetic.

```mermaid
graph TD
    Subsystem["DataProcessingOps"] --> MovtMovw["MOVW / MOVT (src/emulator/cpu/thumb32.rs)"]
    Subsystem --> AddSubW["ADDW / SUBW 12-bit Immediates (src/emulator/cpu/thumb32.rs)"]
    Subsystem --> Multiply["Short & Long Multiplies (src/emulator/cpu/thumb32.rs)"]
    Subsystem --> Shifts["Register Shifts & Bitfields (src/emulator/cpu/thumb16.rs)"]

    style Subsystem fill:none,stroke:#000,stroke-width:1px
    style MovtMovw fill:none,stroke:#000,stroke-width:1px
    style AddSubW fill:none,stroke:#000,stroke-width:1px
    style Multiply fill:none,stroke:#000,stroke-width:1px
    style Shifts fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data processing operation routing inside Capybara's CPU core.*

`MOVW` and `MOVT` parse 16-bit immediates divided across two halfwords (`w1` and `w2`), updating either the lower or upper half of the destination register `rd` [src/emulator/cpu/thumb32.rs:95-112](). Immediate `ADDW` and `SUBW` instructions support 12-bit offsets, including PC-relative `ADR` pseudo-instructions when `rn == 0xF` [src/emulator/cpu/thumb32.rs:126-142]().

Sources: `src/emulator/cpu/thumb16.rs:143-172` [src/emulator/cpu/thumb16.rs:143-172](), `src/emulator/cpu/thumb32.rs:95-155` [src/emulator/cpu/thumb32.rs:95-155]()

---

## 5. Disassembler Implementation

The debugging and inspection views rely on the `Disassembler` structure defined in `src/emulator/cpu/disasm.rs` [src/emulator/cpu/disasm.rs:10-54](). It converts raw halfword slices into structured `DisassembledInst` objects containing addresses, raw bytes, mnemonics, operands, and width flags [src/emulator/cpu/disasm.rs:1-8]().

The top-level `Disassembler::disassemble` function inspects the first halfword to distinguish between 16-bit and 32-bit formats, dispatching to `disasm_thumb16` or `disasm_thumb32` accordingly [src/emulator/cpu/disasm.rs:13-54](). Common instructions such as `PUSH`, `POP`, `LDR`, conditional branches, and unconditioned jumps are formatted into human-readable assembly strings for the inspection UI.

Sources: `src/emulator/cpu/disasm.rs:1-187` [src/emulator/cpu/disasm.rs:1-187]()

---

