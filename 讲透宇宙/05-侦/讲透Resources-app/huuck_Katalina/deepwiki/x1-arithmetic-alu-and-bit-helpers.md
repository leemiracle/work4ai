<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · extra page Arithmetic, ALU and Bit Helpers · fetched 2026-11-16 -->

# Arithmetic, ALU and Bit Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers.py](helpers.py)
- [instructions.py](instructions.py)

</details>



## Purpose and Scope
This page documents the arithmetic, logical, and bit-manipulation subsystems of Katalina, which correspond to section 2.2.2 of the wiki table of contents. It details how Dalvik binary operations (`BinOp`, `BinOp2Addr`, `BinOpLit`), unary operations (`UnOp`), and comparison operations (`Cmp`) are implemented, and dives into the shared helper functions defined in `helpers.py` (`alu_op`, two's complement arithmetic, logical shifts, and 32/64-bit handling).

---

## 1. Bit Manipulation and Helper Functions (`helpers.py`)

The core arithmetic and bitwise capabilities of the Katalina virtual machine are implemented as standalone functions in `helpers.py`. These functions handle conversion between raw byte streams and integers, sign extension using two's complement, bit shifts, and the central Arithmetic Logic Unit (`alu_op`).

### Key Functions
- `b2i(raw_bytes)`: Converts raw `bytes` into a little-endian integer [helpers.py:1-2]().
- `twos_complement(number, num_bytes)`: Computes the signed value of an integer given its byte-width [helpers.py:17-21](). If the most significant bit is set, it subtracts `1 << (num_bytes * 8)`.
- `logical_rshift(signed_integer, places, num_bits)` / `logical_lshift(...)`: Performs logical shifts by wrapping signed integers into unsigned values modulo `1 << num_bits` [helpers.py:28-34]().
- `alu_op(op, operand, b, c)`: Executes arithmetic and bitwise operations based on opcode and operand size selectors [helpers.py:38-111]().

Sources: [helpers.py:1-112]()

---

## 2. The Central ALU (`alu_op`)

The `alu_op` function acts as the ALU for the virtual machine, processing operations such as addition, subtraction, multiplication, division, modulo, bitwise AND/OR/XOR, and left/right/unsigned-right shifts.

```
+-------------------------------------------------------+
|                alu_op(op, operand, b, c)              |
+-------------------------------------------------------+
                           |
       +-------------------+-------------------+
       | (op selector)                         | (operand selector)
       v                                       v
+---------------+                      +---------------+
| 0x0: Add      |                      | 0x0: 32-bit   |
| 0x1: Sub      |                      |      (mask 32)|
| 0x2: Mul      |                      +---------------+
| 0x3: Div      |                      | 0x1: 64-bit   |
| 0x4: Rem      |                      |      (mask 64)|
| 0x5: And      |                      +---------------+
| 0x6: Or       |
| 0x7: Xor      |
| 0x8: Shl      |
| 0x9: Shr      |
| 0xa: UShr     |
+---------------+
```

### ALU Operation Logic
- **Arithmetic (`0x0` to `0x4`)**: Performs standard Python arithmetic on operands `b` and `c`. Division (`0x3`) wraps `ZeroDivisionError` to return `0` [helpers.py:58-61]().
- **Bitwise (`0x5` to `0x7`)**: Executes bitwise AND (`&`), OR (`|`), and XOR (`^`) [helpers.py:65-69]().
- **Shifts (`0x8`, `0x9`, `0xa`)**: Handles left shift, signed right shift, and unsigned right shift (`>>>`). It supports both 32-bit and 64-bit widths based on the `operand` parameter (where `operand == 0x1` signifies 64-bit/wide operations) [helpers.py:70-96]().
- **Sign Wrapping (`operand` matching)**: 
  - For `0x0` (32-bit), results are masked to 32 bits (`0xFFFFFFFF`) and sign-extended if they exceed `0x7FFFFFFF` [helpers.py:98-102]().
  - For `0x1` (64-bit), results are masked to 64 bits and sign-extended if they exceed `0x7FFFFFFFFFFFFFFF` [helpers.py:103-107]().

Sources: [helpers.py:38-112]()

---

## 3. Instruction Set Mapping for Arithmetic & ALU

Instructions in `instructions.py` utilize `alu_op` and helper decoding routines to process bytecode instructions.

```
+-------------------------------------------------------+
|                    Instruction                        |
|       (decode_args / decode_args_by_format)           |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                 BinOp / BinOp2Addr                    |
|                (Executes via alu_op)                  |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                        helpers                        |
|             (alu_op, twos_complement, etc.)           |
+-------------------------------------------------------+
```

### Data Flow for Argument Decoding
When arithmetic instructions are decoded, `Instruction.decode_args_by_format` reads nibbles and bytes from the file descriptor `fd`, applying `twos_complement` where signed values are specified by the instruction format mask [instructions.py:35-80]().

Sources: [instructions.py:35-101](), [helpers.py:1-112]()

---

## 4. Code Entity Association

| System Concept | Code Entity | File Path |
|---|---|---|
| Central ALU Dispatcher | `alu_op()` | `helpers.py:38` [helpers.py:38-38]() |
| Two's Complement Converter | `twos_complement()` | `helpers.py:17` [helpers.py:17-17]() |
| Logical Right Shift | `logical_rshift()` | `helpers.py:28` [helpers.py:28-28]() |
| Logical Left Shift | `logical_lshift()` | `helpers.py:32` [helpers.py:32-32]() |
| Little-Endian Byte Converter | `b2i()` | `helpers.py:1` [helpers.py:1-1]() |
| Instruction Argument Decoder | `Instruction.decode_args_by_format()` | `instructions.py:35` [instructions.py:35-35]() |

Sources: [instructions.py:35-80](), [helpers.py:1-112]()

---

