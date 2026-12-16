<!-- source: DeepWiki mcp.deepwiki.com · repo icecr4ck/bnGB · page 2 Architecture Plugin (GB) · fetched 2026-11-16 -->

# Architecture Plugin (GB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gb.py](gb.py)

</details>



The `GB` architecture plugin implements the Sharp LR35902 CPU architecture used in the Game Boy. It inherits from Binary Ninja's `Architecture` base class and provides core functionality for register definitions, flag management, instruction decoding, control flow graph construction, and disassembly text rendering within `gb.py`.

Sources: `gb.py:6-31`

---

## Architecture Overview & Sub-Components

```mermaid
graph TD
    A["GBArchitecturePlugin"] --> B["RegistersAndFlags"]
    A --> C["InstructionDecodingAndControlFlow"]
    A --> D["DisassemblyTextRendering"]
    B --> E["gb.py:GB"]
    C --> F["gb.py:decode_instruction"]
    C --> G["gb.py:perform_get_instruction_info"]
    D --> H["gb.py:perform_get_instruction_text"]
    D --> I["gb.py:get_token"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `gb.py:10-159`

---

## 2.1. Registers, Flags and Architecture Properties

The `GB` class defines the LR35902 register set, stack pointer, and processor flags. Properties such as `address_size`, `default_int_size`, and `max_instr_length` configure how Binary Ninja interacts with the architecture. Flag roles map CPU flags (`z`, `n`, `h`, `c`) to Binary Ninja standard flag roles, enabling analysis engines to understand arithmetic side effects.

For details, see [Registers, Flags and Architecture Properties](#2.1).

Sources: `gb.py:10-45`

---

## 2.2. Instruction Decoding and Control Flow

Instruction decoding is handled via `decode_instruction`, which reads opcode definitions fetched from the external opcode data tables. The `perform_get_instruction_info` method analyzes decoded instructions—specifically jumps (`JP`), relative branches (`JR`), subroutine calls (`CALL`), and returns (`RET`)—to populate Binary Ninja's control flow graph with appropriate branch types and targets.

For details, see [Instruction Decoding and Control Flow](#2.2).

Sources: `gb.py:52-111`

---

## 2.3. Disassembly Text Rendering

Disassembly rendering translates binary opcodes into human-readable text tokens. The `perform_get_instruction_text` method orchestrates token generation, while `get_token` handles specialized formatting for immediate values, memory addresses, registers, and symbol references (such as function call targets).

For details, see [Disassembly Text Rendering](#2.3).

Sources: `gb.py:113-156`

---

## Control Flow & Decoding Flow

```mermaid
graph TD
    subgraph "DataPipelineAndDecoding"
    J["ROMData"] --> K["gb.py:decode_instruction"]
    K --> L["gb.py:opcodes"]
    end
    subgraph "AnalysisAndRendering"
    K --> M["gb.py:perform_get_instruction_info"]
    K --> N["gb.py:perform_get_instruction_text"]
    N --> O["gb.py:get_token"]
    end

    style J fill:#fff,stroke:#333,stroke-width:1px
    style K fill:#fff,stroke:#333,stroke-width:1px
    style L fill:#fff,stroke:#333,stroke-width:1px
    style M fill:#fff,stroke:#333,stroke-width:1px
    style N fill:#fff,stroke:#333,stroke-width:1px
    style O fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `gb.py:4-156`

---

