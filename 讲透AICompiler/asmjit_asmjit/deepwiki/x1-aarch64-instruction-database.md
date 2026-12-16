<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · extra page AArch64 Instruction Database · fetched 2026-11-17 -->

# AArch64 Instruction Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/LICENSE.md](db/LICENSE.md)
- [db/aarch32.js](db/aarch32.js)
- [db/aarch64.js](db/aarch64.js)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_aarch64_sme.json](db/isa_aarch64_sme.json)
- [db/isa_x86.json](db/isa_x86.json)

</details>



## Purpose and Scope

This document describes the AArch64 instruction database structure used by AsmJit to define ARM64 assembly instructions. The database is stored in JSON format at `db/isa_aarch64.json` and serves as the canonical source for all AArch64 instruction definitions, including their encodings, operands, extensions, and metadata.

For information about how this database is converted into C++ code, see [AArch64 Table Generation System](#4.2.2). For details on the x86/x64 instruction database, see [X86 Instruction Database](#4.1.1).

## Database Location and Role

The AArch64 instruction database is located at `db/isa_aarch64.json` [db/isa_aarch64.json:1-62]() and is processed by the Node.js-based table generation system. It defines all ARM64 instructions supported by AsmJit, including:

- Base ARM64 instruction set (GP) [db/isa_aarch64.json:12-61]()
- NEON (Advanced SIMD) instructions
- Scalable Vector Extension (SVE) instructions
- Scalable Matrix Extension (SME) instructions [db/isa_aarch64_sme.json:1-15]()

The database is loaded by `db/aarch64.js` [db/aarch64.js:30-30]() and processed by `tools/tablegen.js` to generate C++ tables embedded in the AsmJit library.

**Sources:** [db/isa_aarch64.json:1-62](), [db/aarch64.js:25-30](), [db/isa_aarch64_sme.json:1-15]()

## Database Architecture

The following diagram illustrates the relationship between the JSON database, the JavaScript-based loading logic, and the final C++ entities used during code generation.

```mermaid
graph TB
    subgraph "Natural Language & Data Space"
        JSON["db/isa_aarch64.json<br/>JSON instruction definitions"]
        SME_JSON["db/isa_aarch64_sme.json<br/>SME definitions"]
    end
    
    subgraph "Processing Layer (Code Entity Space)"
        AARCH64JS["db/aarch64.js<br/>Database loader<br/>FieldInfo map"]
        TABLEGEN["tools/tablegen.js<br/>Table generator<br/>InstructionNameData"]
        UTILS["arm.Utils<br/>splitInstructionSignature()"]
    end
    
    subgraph "Generated C++ Entities"
        INSTDB["src/asmjit/arm/a64instdb.cpp<br/>Instruction tables"]
        INSTAPI["src/asmjit/arm/a64instapi.h<br/>InstId enum"]
    end
    
    JSON -->|"loaded by"| AARCH64JS
    SME_JSON -->|"loaded by"| AARCH64JS
    AARCH64JS -->|"uses"| UTILS
    AARCH64JS -->|"processed by"| TABLEGEN
    TABLEGEN -->|"generates"| INSTDB
    TABLEGEN -->|"generates"| INSTAPI
    
    INSTDB -->|"used by"| ASSEMBLER["a64::Assembler"]
    INSTAPI -->|"used by"| USERCODE["User Code"]
```

**Sources:** [db/aarch64.js:25-189](), [db/isa_aarch64.json:1-62](), [db/isa_aarch64_sme.json:1-15]()

## JSON Structure

The instruction database follows a hierarchical structure with register definitions and instruction groups:

### Register Definitions
The `registers` object defines the available register classes and their naming conventions.
```json
"registers": {
  "r": {"kind": "gp" , "any": "r", "names": ["r0-31"]},
  "v": {"kind": "vec", "any": "v", "names": ["v0-31"]}
}
```
**Sources:** [db/isa_aarch64.json:2-9]()

### Instruction Group Structure
Instructions are grouped by category (e.g., "GP", "SME").
```json
{
  "instructions": [
    {
      "category": "GP",
      "data": [
        {
          "inst": "adc Wd, Wn, Wm",
          "op": "00011010|000|Rm|000000|Rn|Rd",
          "io": "C=R"
        }
      ]
    }
  ]
}
```
**Sources:** [db/isa_aarch64.json:11-14]()

## Instruction Record Format

Each instruction record in the database defines a single instruction variant with its encoding and operands.

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `inst` | String | Instruction signature (mnemonic and operands) [db/isa_aarch64.json:13-13]() |
| `op` | String | Bitwise encoding specification [db/isa_aarch64.json:13-13]() |
| `io` | String | Register/Flag read/write information (e.g., `C=R` for Carry Read) [db/isa_aarch64.json:13-13]() |
| `imm` | String | Immediate value encoding function (e.g., `LogicalImm(imm, 0)`) [db/isa_aarch64.json:33-33]() |
| `control` | String | Control flow type: `jump`, `branch`, or `call` [db/isa_aarch64.json:44-59]() |

**Sources:** [db/isa_aarch64.json:13-62]()

## Operand and Field Specification

### FieldInfo Map
The `FieldInfo` object in `db/aarch64.js` maps instruction fields (like `Rd`, `Rn`, `Rm`) to their bit widths and access patterns (read/write).

| Field | Bits | Access | Description |
|-------|------|--------|-------------|
| `Rd` | 5 | Write | Destination Register [db/aarch64.js:62-62]() |
| `Rn` | 5 | Read | First Source Register [db/aarch64.js:66-66]() |
| `Rm` | 5 | Read | Second Source Register [db/aarch64.js:67-67]() |
| `cond` | 4 | N/A | Condition Code [db/aarch64.js:53-53]() |
| `immZ` | 12 | N/A | Zero-extended Immediate [db/isa_aarch64.json:21-21]() |

**Sources:** [db/aarch64.js:38-111](), [db/isa_aarch64.json:21-21]()

### Instruction Signature Parsing
The `arm.Utils.splitInstructionSignature` function decomposes a signature like `adc Wd, Wn, Wm` into its mnemonic and operand list.
- **Mnemonic:** `adc`
- **Operands:** `Wd`, `Wn`, `Wm`

**Sources:** [db/aarch32.js:117-129]() (Utility logic shared across ARM backends)

## Encoding Field Format

The `op` field specifies the 32-bit instruction word using a pipe-separated bitmask format.

```
"op": "00011010|000|Rm|000000|Rn|Rd"
```

1. **Fixed Bits:** `00011010` (8 bits)
2. **Field Placeholder:** `Rm` (mapped to 5 bits via `FieldInfo`) [db/aarch64.js:67-67]()
3. **Field Placeholder:** `Rn` (mapped to 5 bits via `FieldInfo`) [db/aarch64.js:66-66]()
4. **Field Placeholder:** `Rd` (mapped to 5 bits via `FieldInfo`) [db/aarch64.js:62-62]()

For relative addressing, the syntax `relS[20:2]` is used to indicate bit slices of a signed relative offset. [db/isa_aarch64.json:29-30]()

**Sources:** [db/isa_aarch64.json:13-30](), [db/aarch64.js:38-111]()

## Data Flow: From JSON to Assembler

```mermaid
graph LR
    subgraph "Build Time"
        J[isa_aarch64.json] -->|"Parsed by"| T[tablegen.js]
        F[FieldInfo] -->|"Validates bits"| T
        T -->|"Generates"| C["a64instdb.cpp<br/>(Static Tables)"]
    end
    
    subgraph "Runtime"
        U["User: a.add(x0, x1, x2)"] -->|"Look up ID"| ID["Inst::kIdAdd"]
        ID -->|"Index into"| C
        C -->|"Get Bit Pattern"| E["Encoder"]
        E -->|"Emit"| BIN["32-bit Instruction"]
    end
```

**Sources:** [db/aarch64.js:38-111](), [db/isa_aarch64.json:11-22]()

## Comparison with X86 Database

The AArch64 database is significantly more streamlined than the X86 counterpart due to the fixed-width nature of the RISC instruction set.

| Feature | X86 (`isa_x86.json`) | AArch64 (`isa_aarch64.json`) |
| :--- | :--- | :--- |
| **Opcode Format** | Byte-based (e.g., `0F BC /r`) [db/isa_x86.json:37-37]() | Bit-based (e.g., `00011010...`) [db/isa_aarch64.json:13-13]() |
| **Instruction Length** | Variable (1-15 bytes) | Fixed (4 bytes) |
| **Complexity** | High (Prefixes, VEX/EVEX) [db/isa_x86.json:48-52]() | Low (Fixed fields) |
| **Field Mapping** | Implicit in opcode string | Explicit in `FieldInfo` [db/aarch64.js:38-111]() |

**Sources:** [db/isa_x86.json:1-53](), [db/isa_aarch64.json:1-62](), [db/aarch64.js:38-111]()

---

