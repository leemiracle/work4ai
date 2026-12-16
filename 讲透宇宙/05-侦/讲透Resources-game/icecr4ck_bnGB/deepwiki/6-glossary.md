<!-- source: DeepWiki mcp.deepwiki.com · repo icecr4ck/bnGB · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gb.py](gb.py)
- [gbview.py](gbview.py)
- [opcodes.json](opcodes.json)

</details>



The purpose of this page is to provide comprehensive definitions of Game Boy hardware terminology, Sharp LR35902 architecture concepts, and Binary Ninja API terms as they are utilized and implemented across the `bnGB` codebase. Code pointers and data structures are explicitly mapped to each term.

---

## 1. Game Boy Hardware and Architecture Terms

This section defines the hardware components of the Game Boy (Sharp LR35902 CPU) and how they correspond to architectural constants and register structures defined in `gb.py` and `gbview.py`.

### Registers and Flags
* **Registers**: The Sharp LR35902 features 8-bit registers (`a`, `b`, `c`, `d`, `e`, `f`, `h`, `l`) which can be paired into 16-bit registers (`af`, `bc`, `de`, `hl`), alongside dedicated 16-bit stack pointer (`sp`) and program counter (`pc`) registers [gb.py:15-31]().
* **Flags**: Four status flags (`z` - Zero, `n` - Negative/Subtract, `h` - Half Carry, `c` - Carry) maintained in the lower nibble of register `f` [gb.py:33](), mapped to Binary Ninja `FlagRole` enums [gb.py:35-40]().
* **Flag Write Types**: Categorization of how instructions modify flags (`*`, `czn`, `zn`) [gb.py:34](), mapped to specific flag sets [gb.py:41-45]().

### Memory Map and Regions
* **ROM0 / ROM1**: Fixed 16KB ROM bank (`0x0000-0x3FFF`) and switchable 16KB ROM bank (`0x4000-0x7FFF`) [README.md:15-16](), [gbview.py:20-23](), [gbview.py:58-62]().
* **VRAM**: Video RAM (`0x8000-0x9FFF`) used for tile and map data [gbview.py:66]().
* **RAM0 / RAM1**: Working RAM banks (`0xC000-0xDFFF` and `0xA000-0xBFFF`) [README.md:13](), [gbview.py:68-70]().
* **ECHO**: Echo of Working RAM (`0xE000-0xFDFF`) [gbview.py:72]().
* **OAM**: Object Attribute Memory (`0xFE00-0xFE9F`) for sprite attributes [gbview.py:74]().
* **IO / Hardware Registers**: I/O ports and control registers (`0xFF00-0xFF7F`) [gbview.py:76](), including display control (`LCDC`, `LY`) and audio (`NR10`-`NR52`) [gbview.py:81-120]().
* **HRAM**: High RAM (`0xFF80-0xFFFE`) located on the CPU [gbview.py:78]().

### Diagram: Hardware Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Game Boy ROM Header"]
        B["CPU Registers (A, BC, HL, SP, PC)"]
        C["Status Flags (Z, N, H, C)"]
        D["Memory Segments (ROM0, VRAM, IO, HRAM)"]
    end

    subgraph Code_Entity_Space
        E["GBView.HDR_OFFSET (gbview.py:17)"]
        F["GB.regs (gb.py:15-31)"]
        G["GB.flag_roles (gb.py:35-40)"]
        H["GBView.init (gbview.py:40-78)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [README.md:10-31](), [gb.py:15-40](), [gbview.py:17-78]()

---

## 2. Binary Ninja API Terms

The plugin integrates heavily with Binary Ninja's core extensible architecture and analysis classes.

### Core API Classes
* **`BinaryView`**: Base class subclassed by `GBView` to represent a loaded Game Boy ROM binary image [gbview.py:11](). Handles signature verification [gbview.py:30-38]() and memory layout population [gbview.py:40-120]().
* **`Architecture`**: Base class subclassed by `GB` to implement custom instruction decoding, disassembly text rendering, and control flow graph generation for the Sharp LR35902 CPU [gb.py:10]().
* **`InstructionInfo`**: Object returned by `perform_get_instruction_info` to describe control flow transfers (jumps, calls, returns) using `BranchType` [gb.py:76-111]().
* **`InstructionTextToken`**: Granular token elements (registers, integers, mnemonics, addresses) generated during instruction text rendering in `get_token` and `perform_get_instruction_text` [gb.py:113-155]().
* **`Symbol`**: Data or code labels defined via `define_auto_symbol` to map hardware register addresses to names like `LCDC` or `DIV` [gbview.py:81-120]().

### Diagram: API Mapping to bnGB Implementation
```mermaid
graph TD
    subgraph Binary_Ninja_API
        API1["binaryninja.binaryview.BinaryView"]
        API2["binaryninja.architecture.Architecture"]
        API3["binaryninja.function.InstructionInfo"]
        API4["binaryninja.function.InstructionTextToken"]
    end

    subgraph Code_Entity_Space
        CE1["gbview.GBView (gbview.py:11)"]
        CE2["gb.GB (gb.py:10)"]
        CE3["GB.perform_get_instruction_info (gb.py:76-111)"]
        CE4["GB.get_token (gb.py:113-140)"]
    end

    API1 --> CE1
    API2 --> CE2
    API3 --> CE3
    API4 --> CE4
```
Sources: [gb.py:10-140](), [gbview.py:11-120]()

---

## 3. Opcode and Instruction Dataset Terms

Opcodes are parsed and interpreted based on external metadata structures stored in JSON format [opcodes.json:1-16]() and fetched at runtime [gb.py:4]().

### Opcode Metadata Fields
* **Mnemonic**: The textual assembly instruction identifier (e.g., `NOP`, `LD`, `ADD`, `JR`, `RET`) [opcodes.json:4]().
* **Length**: The total byte size of the instruction (1, 2, or 3 bytes) [gb.py:61](), [opcodes.json:5]().
* **Cycles**: Execution timing measured in machine cycles [opcodes.json:6-8]().
* **Operands**: Source and destination arguments specified as `operand1` and `operand2` (e.g., registers, immediate values `d8`/`d16`, or memory indirects `(BC)`, `(a16)`) [opcodes.json:30-31]().

Sources: [gb.py:4](), [opcodes.json:1-32]()