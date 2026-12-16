<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · extra page Instruction Decoding and the SM83 Instruction Set · fetched 2026-11-16 -->

# Instruction Decoding and the SM83 Instruction Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instruction_set.py](instruction_set.py)
- [mgbdis.py](mgbdis.py)

</details>



## Purpose and Scope

This page details how `mgbdis` decodes raw ROM binary data into structured Game Boy (SM83) assembly instructions using `instruction_set.py` and `mgbdis.py`. It covers the core instruction tables, prefixed opcode handling, operand placeholder types (`d8`, `d16`, `a8`, `a16`, `r8`, `vec`), stylistic variant configuration, and special instruction cases such as `STOP`.

---

## Instruction Tables and Lookup (`instruction_set.py`)

The SM83 instruction set architecture is defined via dictionary lookup tables in `instruction_set.py`. The disassembler relies on two primary global dictionaries to map single-byte and prefix-extended opcodes to their human-readable mnemonic representations:

- `instructions`: Maps 8-bit base opcodes (`0x00` through `0xFF`) to mnemonic strings [instruction_set.py:1-275]().
- `cb_instructions`: Maps prefixed opcodes following the `0xCB` escape byte to their corresponding bit/shift/rotate mnemonics [instruction_set.py:277-305]().

When the disassembler encounters the base opcode `0xCB` during code stream analysis, it shifts execution to look up the subsequent byte in `cb_instructions` rather than `instructions`.

```mermaid
graph TD
    subinstruction["RomByteBuffer"] -->|ReadOpcode| lookup["InstructionLookup"]
    lookup -->|BaseOpcode| baseTable["instructions / instruction_set.py"]
    lookup -->|CB-Prefix 0xCB| cbTable["cb_instructions / instruction_set.py"]
    baseTable -->|MnemonicString| formatter["InstructionFormatter"]
    cbTable -->|MnemonicString| formatter
```
**Sources:** `instruction_set.py:1-305`, `mgbdis.py:19`

---

## Operand Types and Placeholders

Instruction definitions in `instruction_set.py` use string templates containing embedded operand specifiers. During the disassembly phase, these placeholders are parsed and replaced with actual immediate values, relative offsets, or vector addresses extracted directly from the ROM byte stream.

The standard operand specifiers include:
- `d8`: 8-bit immediate data (e.g., `ld b,d8`) [instruction_set.py:9]()
- `d16`: 16-bit immediate data (e.g., `ld bc,d16`) [instruction_set.py:4]()
- `a8`: 8-bit low-page address for `ldh` operations (e.g., `ldh [a8],a`) [instruction_set.py:241]()
- `a16`: 16-bit absolute memory address (e.g., `jp a16`) [instruction_set.py:210]()
- `r8`: 8-bit signed relative jump offset (e.g., `jr pc+r8`) [instruction_set.py:28]()
- `vec`: Restart vector target mapping (e.g., `rst vec`) [instruction_set.py:214]()

```mermaid
graph TD
    rawBytes["ROMStreamBytes"] --> operandParser["OperandParser"]
    operandParser -->|"Extract d8/d16/a8/a16/r8/vec"| template["InstructionTemplate"]
    template -->|FormatValue| hexFormatter["hex_byte / hex_word / to_signed"]
    hexFormatter --> finalOutput["AssembledLineString"]
```
**Sources:** `mgbdis.py:158-198`, `instruction_set.py:1-275`

---

## Style and Variant Output Options

Mnemonic variations and styling preferences are managed via `apply_style_to_instructions()` in `mgbdis.py`. This function processes user-specified style configurations to substitute alternate instruction variants (such as specific assembler syntax preferences) and format undefined opcodes as standard data bytes using the `db` directive [mgbdis.py:199-210]().

Hexadecimal representations are dynamically adjusted based on the uppercase configuration flag via utility functions `hex_word()`, `hex_byte()`, and `hex()` [mgbdis.py:158-176]().

```mermaid
graph TD
    config["StyleConfigDict"] --> applyStyle["apply_style_to_instructions"]
    applyStyle -->|UndefinedOpcode| dbFallback["db Directive Substitution"]
    applyStyle -->|VariantMatch| variantLookup["instruction_variants Lookup"]
    config -->|UppercaseHex| hexFormat["hex_byte / hex_word / hex"]
    dbFallback --> finalInstructions["ConfiguredInstructionsMap"]
    variantLookup --> finalInstructions
```
**Sources:** `mgbdis.py:199-210`, `mgbdis.py:158-176`

---

## Special Instruction Handling (`STOP` and others)

Certain instructions require special handling during decoding due to hardware specificities or padding behaviors on the Game Boy:

- **`STOP` (`0x10`)**: The `stop` instruction on the Game Boy is historically followed by an immediate zero byte (`0x00`) padding byte to halt the CPU clock effectively until a button is pressed. Disassemblers must account for this extra byte to prevent misalignment in the instruction stream.
- **Undocumented Opcodes**: Opcodes that do not map to valid SM83 instructions (such as `0xD3`, `0xDB`, `0xDD`, etc.) fall back to raw data directives like `db $d3` to maintain binary round-trip parity [instruction_set.py:227-254]().

**Sources:** `instruction_set.py:20`, `instruction_set.py:227-254`, `mgbdis.py:199-204`

---

