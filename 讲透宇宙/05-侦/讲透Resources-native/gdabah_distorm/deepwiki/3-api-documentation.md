<!-- source: DeepWiki mcp.deepwiki.com · repo gdabah/distorm · page 3 API Documentation · fetched 2026-11-16 -->

# API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/distorm.h](include/distorm.h)
- [python/distorm3/__init__.py](python/distorm3/__init__.py)
- [src/decoder.c](src/decoder.c)

</details>



This page provides comprehensive documentation for the diStorm3 API across all supported language bindings. diStorm3 offers a consistent interface for disassembling x86/AMD64 machine code through its native C/C++ API and various language bindings. For information about the architectural design of diStorm3, see [Architecture](#2).

## Core API Concepts

diStorm3 provides two primary API interfaces for disassembling code:

1. **Decode API** - Returns human-readable, formatted disassembly text
2. **Decompose API** - Returns structured data representing disassembled instructions

The API consistently supports three decoding modes across all language bindings:
- `Decode16Bits` (16-bit mode)
- `Decode32Bits` (32-bit mode)
- `Decode64Bits` (64-bit/AMD64 mode)

```mermaid
flowchart LR
    subgraph "diStorm3 API Structure"
        code["Machine Code"]
        
        subgraph "Decompose API Path"
            decompose["distorm_decompose()"] --> 
            dInst["_DInst Structure"]
        end
        
        subgraph "Decode API Path"
            decode["distorm_decode()"] --> 
            decodedInst["_DecodedInst Structure"]
        end
        
        code --> decompose
        code --> decode
        dInst --> format["distorm_format()"]
        format --> decodedInst
    end
```

Sources: [include/distorm.h:456-480](), [python/distorm3/__init__.py:248-320](), [python/distorm3/__init__.py:651-747]()

## C/C++ API

The native C/C++ API provides direct access to the core disassembly functionality.

### Key Data Structures

#### _CodeInfo

Contains information about the code to be disassembled:

```c
typedef struct {
    _OffsetType codeOffset, addrMask;
    _OffsetType nextOffset;
    const uint8_t* code;
    int codeLen;
    _DecodeType dt;
    unsigned int features;
} _CodeInfo;
```

- `codeOffset`: Memory address where the code is located
- `addrMask`: Mask for addresses (typically 0xFFFFFFFF for 32-bit)
- `nextOffset`: Output field containing the offset after decoding
- `code`: Pointer to the code buffer
- `codeLen`: Length of code buffer
- `dt`: Decode type (16/32/64 bits)
- `features`: Decoding features/options

Sources: [include/distorm.h:93-117]()

#### _DInst

Represents a disassembled instruction in structured format:

```c
typedef struct {
    _Value imm;
    uint64_t disp;
    _OffsetType addr;
    uint16_t flags;
    uint16_t unusedPrefixesMask;
    uint32_t usedRegistersMask;
    uint16_t opcode;
    _Operand ops[4];
    uint8_t opsNo;
    uint8_t size;
    uint8_t segment;
    uint8_t base, scale;
    uint8_t dispSize;
    uint16_t meta;
    uint16_t modifiedFlagsMask, testedFlagsMask, undefinedFlagsMask;
} _DInst;
```

This structure contains all the details of a disassembled instruction, including its operands, opcode, memory address, and more.

Sources: [include/distorm.h:228-179]()

#### _DecodedInst

Represents a formatted disassembled instruction with human-readable text:

```c
typedef struct {
    _OffsetType offset;
    unsigned int size;
    _WString mnemonic;
    _WString operands;
    _WString instructionHex;
} _DecodedInst;
```

- `offset`: Memory address of the instruction
- `size`: Size of instruction in bytes
- `mnemonic`: Instruction mnemonic (e.g., "MOV", "ADD")
- `operands`: Operands text representation
- `instructionHex`: Hexadecimal representation of the instruction bytes

Sources: [include/distorm.h:274-280]()

### Core Functions

```mermaid
classDiagram
    class "_DecodeType" {
        <<enumeration>>
        Decode16Bits = 0
        Decode32Bits = 1
        Decode64Bits = 2
    }
    
    class "distorm_decode" {
        +codeOffset: _OffsetType
        +code: uint8_t*
        +codeLen: int
        +dt: _DecodeType
        +result: _DecodedInst[]
        +maxInstructions: unsigned int
        +usedInstructionsCount: unsigned int*
        +returns: _DecodeResult
    }
    
    class "distorm_decompose" {
        +ci: _CodeInfo*
        +result: _DInst[]
        +maxInstructions: unsigned int
        +usedInstructionsCount: unsigned int*
        +returns: _DecodeResult
    }
    
    class "distorm_format" {
        +ci: _CodeInfo*
        +di: _DInst*
        +result: _DecodedInst*
        +returns: void
    }
    
    class "_DecodeResult" {
        <<enumeration>>
        DECRES_NONE = 0
        DECRES_SUCCESS = 1
        DECRES_MEMORYERR = 2
        DECRES_INPUTERR = 3
    }
    
    distorm_decode -- _DecodeType
    distorm_decompose -- _DecodeType
    distorm_decode -- _DecodeResult
    distorm_decompose -- _DecodeResult
```

Sources: [include/distorm.h:428-491]()

#### distorm_decompose

Decomposes machine code into `_DInst` structures:

```c
_DecodeResult distorm_decompose64(_CodeInfo* ci, _DInst result[], 
                                  unsigned int maxInstructions, 
                                  unsigned int* usedInstructionsCount);
```

- 32-bit version: `distorm_decompose32`
- 64-bit version: `distorm_decompose64`

Sources: [include/distorm.h:458-459]()

#### distorm_decode

Disassembles and formats machine code into `_DecodedInst` structures:

```c
_DecodeResult distorm_decode64(_OffsetType codeOffset, const unsigned char* code, 
                               int codeLen, _DecodeType dt, _DecodedInst result[], 
                               unsigned int maxInstructions, 
                               unsigned int* usedInstructionsCount);
```

- 32-bit version: `distorm_decode32`
- 64-bit version: `distorm_decode64`

Sources: [include/distorm.h:463-466]()

#### distorm_format

Formats a `_DInst` structure into a `_DecodedInst` structure:

```c
void distorm_format64(const _CodeInfo* ci, const _DInst* di, _DecodedInst* result);
```

- 32-bit version: `distorm_format32`
- 64-bit version: `distorm_format64`

Sources: [include/distorm.h:464-466]()

### Decoding Features

diStorm3 supports various decoding features that can be set in the `features` field of `_CodeInfo`:

| Feature Flag | Description |
|--------------|-------------|
| `DF_NONE` | No special features |
| `DF_MAXIMUM_ADDR16` | Limit addresses to 16 bits |
| `DF_MAXIMUM_ADDR32` | Limit addresses to 32 bits |
| `DF_RETURN_FC_ONLY` | Return only flow control instructions |
| `DF_STOP_ON_CALL` | Stop decoding on CALL instructions |
| `DF_STOP_ON_RET` | Stop decoding on RET instructions |
| `DF_STOP_ON_SYS` | Stop decoding on system call/return instructions |
| `DF_STOP_ON_UNC_BRANCH` | Stop decoding on unconditional branch instructions |
| `DF_STOP_ON_CND_BRANCH` | Stop decoding on conditional branch instructions |
| `DF_STOP_ON_INT` | Stop decoding on interrupt instructions |
| `DF_STOP_ON_CMOV` | Stop decoding on conditional move instructions |
| `DF_STOP_ON_HLT` | Stop decoding on HLT instruction |
| `DF_STOP_ON_PRIVILEGED` | Stop decoding on privileged instructions |
| `DF_STOP_ON_UNDECODEABLE` | Stop decoding on undecodeable instructions |
| `DF_SINGLE_BYTE_STEP` | Step one byte at a time |
| `DF_FILL_EFLAGS` | Fill in EFLAGS information |
| `DF_USE_ADDR_MASK` | Use address mask in CodeInfo |
| `DF_STOP_ON_FLOW_CONTROL` | Combination of all flow control stop flags |

Sources: [include/distorm.h:367-403]()

## Python API

diStorm3 provides Python bindings that wrap the C/C++ API in a Pythonic interface.

### Key Functions

#### Decode

Decodes instructions and returns a list of tuples:

```python
def Decode(offset, code, type=Decode32Bits):
    """
    @type  offset: long
    @param offset: Memory address where the code is located.
    @type  code: str
    @param code: Code to disassemble.
    @type  type: int
    @param type: Disassembly type (Decode16Bits/Decode32Bits/Decode64Bits)
    @rtype:  list of tuple(long, int, str, str)
    @return: List of (addr, size, mnemonic, hex_bytes) tuples
    """
```

Each tuple contains:
- Memory address of instruction
- Size of instruction in bytes
- Disassembly text
- Hexadecimal representation of instruction bytes

Sources: [python/distorm3/__init__.py:332-361]()

#### DecodeGenerator

Generator version of `Decode`:

```python
def DecodeGenerator(codeOffset, code, dt):
    """
    Generator version of Decode that yields instructions one at a time
    """
```

Sources: [python/distorm3/__init__.py:248-331]()

#### Decompose

Decomposes instructions and returns a list of `Instruction` objects:

```python
def Decompose(offset, code, type=Decode32Bits, features=0):
    """
    @type  offset: long
    @param offset: Memory address where the code is located.
    @type  code: str
    @param code: Code to disassemble.
    @type  type: int
    @param type: Disassembly type (Decode16Bits/Decode32Bits/Decode64Bits)
    @type  features: int
    @param features: Decoding features
    @rtype:  list of Instruction objects
    @return: List of Instruction objects
    """
```

Sources: [python/distorm3/__init__.py:720-747]()

#### DecomposeGenerator

Generator version of `Decompose`:

```python
def DecomposeGenerator(codeOffset, code, dt, features=0):
    """
    Generator version of Decompose that yields instructions one at a time
    """
```

Sources: [python/distorm3/__init__.py:651-719]()

### Key Classes

#### Instruction

Represents a disassembled instruction:

```python
class Instruction(object):
    """
    Represents a disassembled instruction with all its properties
    """
    # Properties:
    # - instructionBytes: Raw instruction bytes
    # - opcode: Instruction opcode ID
    # - operands: List of operands
    # - flags: Instruction flags
    # - address: Memory address of instruction
    # - size: Size of instruction in bytes
    # - mnemonic: Instruction mnemonic text
```

Sources: [python/distorm3/__init__.py:547-648]()

#### Operand

Represents an instruction operand:

```python
class Operand(object):
    """
    Represents an instruction operand
    """
    # Properties:
    # - type: Operand type (OPERAND_IMMEDIATE, OPERAND_REGISTER, etc.)
    # - index: Register index
    # - name: Register name
    # - size: Operand size in bits
    # - value: Immediate value
    # - disp: Displacement value
    # - dispSize: Displacement size
    # - base: Base register
    # - segment: Segment register
```

Sources: [python/distorm3/__init__.py:482-545]()

### Constants

The Python API provides several important constants:

```python
# Decoding modes
Decode16Bits = 0     # 80286 decoding
Decode32Bits = 1     # IA-32 decoding
Decode64Bits = 2     # AMD64 decoding

# Operand types
OPERAND_NONE = ""
OPERAND_IMMEDIATE = "Immediate"
OPERAND_REGISTER = "Register"
OPERAND_ABSOLUTE_ADDRESS = "AbsoluteMemoryAddress"
OPERAND_MEMORY = "AbsoluteMemory"
OPERAND_FAR_MEMORY = "FarMemory"

# Decoding feature flags
DF_NONE = 0
DF_MAXIMUM_ADDR16 = 1
DF_MAXIMUM_ADDR32 = 2
# ... (same as C/C++ API)
```

Sources: [python/distorm3/__init__.py:185-246]()

## API Usage Examples

### C/C++ Example

Basic usage of the decompose API:

```c
#include "distorm.h"

int main() {
    // Initialize code buffer with x86 machine code
    unsigned char code[] = {0x33, 0xC0, 0x83, 0xC0, 0x05, 0xC3}; // XOR EAX, EAX; ADD EAX, 5; RET
    
    _CodeInfo ci;
    ci.code = code;
    ci.codeLen = sizeof(code);
    ci.codeOffset = 0x1000; // Virtual address
    ci.dt = Decode32Bits;
    ci.features = DF_NONE;
    
    // Allocate instruction buffer
    _DInst instructions[MAX_INSTRUCTIONS];
    unsigned int instructionCount = 0;
    
    // Decompose the code
    distorm_decompose(&ci, instructions, MAX_INSTRUCTIONS, &instructionCount);
    
    // Process instructions...
    
    return 0;
}
```

### Python Example

#### Using the Decode API

```python
import distorm3

# Example code - XOR EAX, EAX; ADD EAX, 5; RET
code = b"\x33\xC0\x83\xC0\x05\xC3"
offset = 0x1000  # Virtual address

# Disassemble the code
instructions = distorm3.Decode(offset, code, distorm3.Decode32Bits)

# Print disassembled instructions
for addr, size, mnemonic, hexbytes in instructions:
    print("0x%08x (%d) %-20s %s" % (addr, size, hexbytes, mnemonic))
```

Output:
```
0x00001000 (2) 33 C0                XOR EAX, EAX
0x00001002 (3) 83 C0 05             ADD EAX, 5
0x00001005 (1) C3                   RET
```

#### Using the Decompose API

```python
import distorm3

# Example code - XOR EAX, EAX; ADD EAX, 5; RET
code = b"\x33\xC0\x83\xC0\x05\xC3"
offset = 0x1000  # Virtual address

# Decompose the code
instructions = distorm3.Decompose(offset, code, distorm3.Decode32Bits)

# Print disassembled instructions
for instruction in instructions:
    print("0x%08x: %s" % (instruction.address, instruction.mnemonic))
    for operand in instruction.operands:
        print("  Operand: %s" % operand)
```

Output:
```
0x00001000: XOR
  Operand: EAX
  Operand: EAX
0x00001002: ADD
  Operand: EAX
  Operand: 0x5
0x00001005: RET
```

## API Feature Relationships

The following diagram shows the relationships between key API features:

```mermaid
graph TD
    subgraph "API Entry Points"
        decode["distorm_decode()/Decode()"]
        decompose["distorm_decompose()/Decompose()"]
    end
    
    subgraph "Input Parameters"
        codeOffset["Code Offset (Virtual Address)"]
        codeBuffer["Code Buffer"]
        decodeType["Decode Type (16/32/64)"]
        features["Features (DF_*)"]
    end
    
    subgraph "Output Structures"
        dInst["_DInst/Instruction"]
        decodedInst["_DecodedInst/Tuple"]
    end
    
    codeOffset --> decode
    codeBuffer --> decode
    decodeType --> decode
    decode --> decodedInst
    
    codeOffset --> decompose
    codeBuffer --> decompose
    decodeType --> decompose
    features --> decompose
    decompose --> dInst
    
    dInst --> format["distorm_format()"]
    format --> decodedInst
```

Sources: [include/distorm.h:456-480](), [python/distorm3/__init__.py:248-320](), [python/distorm3/__init__.py:651-747]()

## API Data Flow

This diagram shows the data flow through the diStorm3 API:

```mermaid
flowchart TB
    subgraph "Input"
        code["Machine Code"]
        offset["Address Offset"]
        dt["Decode Type"]
    end
    
    subgraph "Processing"
        prefixDecode["prefixes_decode()"]
        instLookup["inst_lookup()"]
        decodeInst["decode_inst()"]
        extractOperands["operands_extract()"]
    end
    
    subgraph "Output Types"
        dInst["_DInst Structure"]
        instruction["Instruction Class"]
        tuple["(addr, size, text, hex)"]
        decodedInst["_DecodedInst Structure"]
    end
    
    code --> prefixDecode
    offset --> decodeInst
    dt --> decodeInst
    
    prefixDecode --> instLookup
    instLookup --> decodeInst
    decodeInst --> extractOperands
    
    extractOperands --> dInst
    dInst --> instruction
    dInst --> format["distorm_format()"]
    format --> decodedInst
    decodedInst --> tuple
```

Sources: [src/decoder.c:88-423](), [python/distorm3/__init__.py:248-320](), [python/distorm3/__init__.py:651-747]()

## Language Binding Comparison

The following table compares the API across different language bindings:

| Feature | C/C++ API | Python API |
|---------|-----------|------------|
| **Decode Function** | `distorm_decode32`/`distorm_decode64` | `Decode`/`DecodeGenerator` |
| **Decompose Function** | `distorm_decompose32`/`distorm_decompose64` | `Decompose`/`DecomposeGenerator` |
| **Instruction Structure** | `_DInst` | `Instruction` class |
| **Formatted Result** | `_DecodedInst` | Tuple of (addr, size, text, hex) |
| **Operand Structure** | `_Operand` | `Operand` class |
| **Decoding Modes** | `Decode16Bits`, `Decode32Bits`, `Decode64Bits` | `Decode16Bits`, `Decode32Bits`, `Decode64Bits` |
| **Feature Flags** | `DF_*` constants | `DF_*` constants |

Sources: [include/distorm.h:456-480](), [python/distorm3/__init__.py:16-27]()

---

