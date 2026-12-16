<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 4 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/arch/arm/README.md](barf/arch/arm/README.md)
- [barf/arch/arm/arm.py](barf/arch/arm/arm.py)
- [barf/arch/arm/helpers.py](barf/arch/arm/helpers.py)
- [barf/arch/arm/translator.py](barf/arch/arm/translator.py)
- [barf/arch/arm/translators/__init__.py](barf/arch/arm/translators/__init__.py)
- [barf/arch/arm/translators/branch.py](barf/arch/arm/translators/branch.py)
- [barf/arch/arm/translators/data.py](barf/arch/arm/translators/data.py)
- [barf/arch/arm/translators/loadstore.py](barf/arch/arm/translators/loadstore.py)
- [barf/arch/helper.py](barf/arch/helper.py)
- [barf/arch/translator.py](barf/arch/translator.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [setup.py](setup.py)

</details>



This page describes how BARF abstracts multiple CPU architectures through a shared set of base classes and the conventions each architecture package must follow. It covers the role of `ArchitectureInformation`, the four per-architecture components (architecture info, disassembler, parser, translator), the mode constants, and how these pieces wire together at runtime.

For details on the abstract translator infrastructure (base classes, `TranslationBuilder`, `FlagTranslator`), see page [4.1](#4.1). For x86-specific internals, see [4.2](#4.2). For ARM-specific internals, see [4.3](#4.3).

---

## Package Layout

All architecture-specific code lives under `barf/arch/`. The package root defines the shared base classes and mode constants. Each ISA is a sub-package.

**Figure: Directory structure mapped to key classes**

```mermaid
graph TD
    A["barf/arch/__init__.py\nArchitectureInformation\nAssemblyInstruction\nARCH_* constants"] --> B["barf/arch/translator.py\nInstructionTranslator\nTranslationBuilder\nFlagTranslator\nRegisterTranslator"]
    A --> C["barf/arch/helper.py\nShared REIL helper functions"]
    A --> D["barf/arch/x86/\n(x86 sub-package)"]
    A --> E["barf/arch/arm/\n(ARM sub-package)"]

    D --> D1["arm.py / x86.py\nArchInfo + Instruction classes"]
    D --> D2["disassembler.py\nX86Disassembler"]
    D --> D3["parser.py\nX86Parser"]
    D --> D4["translator.py\nX86Translator"]

    E --> E1["arm/arm.py\nArmArchitectureInformation\nArmInstruction\nOperand classes"]
    E --> E2["arm/disassembler.py\nArmDisassembler"]
    E --> E3["arm/parser.py\nArmParser"]
    E --> E4["arm/translator.py\nArmTranslator\nArmFlagTranslator\nArmOperandAccessTranslator"]
    E --> E5["arm/translators/\nbranch.py | data.py | loadstore.py"]
```

Sources: [barf/arch/arm/arm.py:1-40](), [barf/arch/arm/translator.py:1-63](), [barf/arch/translator.py:1-40](), [barf/arch/arm/translators/__init__.py:1-35]()

---

## Supported Architectures and Modes

BARF supports two ISAs, each with one or more operating modes. The mode constants are defined in `barf/arch/__init__.py` and consumed by both the architecture-info classes and the translators.

| Architecture | Mode Constant | Description |
|---|---|---|
| x86 | `ARCH_X86_MODE_32` | Intel x86, 32-bit |
| x86 | `ARCH_X86_MODE_64` | Intel x86, 64-bit (x86-64) |
| ARM | `ARCH_ARM_MODE_ARM` | ARM, 32-bit classic encoding |
| ARM | `ARCH_ARM_MODE_THUMB` | ARM, Thumb/Thumb-2 encoding |

The mode is passed to the architecture-info class constructor (e.g., `ArmArchitectureInformation(architecture_mode)`) and determines register widths, address sizes, and maximum instruction sizes.

Sources: [barf/arch/arm/arm.py:34-36](), [barf/arch/arm/arm.py:182-230](), [barf/arch/arm/translator.py:353-362]()

---

## The Four Per-Architecture Components

Every supported ISA supplies exactly four components. The `README.md` documents this contract explicitly.

| Component | Purpose | ARM class | x86 class |
|---|---|---|---|
| **Architecture Info** | Describes registers, sizes, branch/call/ret recognition | `ArmArchitectureInformation` | `X86ArchitectureInformation` |
| **Disassembler** | Decodes raw bytes → `AssemblyInstruction` objects using Capstone | `ArmDisassembler` | `X86Disassembler` |
| **Parser** | Converts instruction string form → structured operand objects | `ArmParser` | `X86Parser` |
| **Translator** | Converts `AssemblyInstruction` → REIL instruction sequence | `ArmTranslator` | `X86Translator` |

**Figure: Data flow through the four components**

```mermaid
flowchart LR
    RawBytes["Raw bytes\n(binary section)"] --> Disasm
    subgraph ArchPackage ["barf/arch/{isa}/"]
        Disasm["Disassembler\n(Capstone wrapper)"] --> Parser["Parser\n(pyparsing)"]
        Parser --> Translator["Translator\n(InstructionTranslator subclass)"]
        ArchInfo["ArchitectureInformation\n(register map, sizes)"] --> Translator
        ArchInfo --> Disasm
    end
    Translator --> REIL["ReilSequence\n(REIL instructions)"]
```

Sources: [README.md:185-194](), [barf/arch/arm/translator.py:349-413](), [barf/arch/arm/arm.py:146-377]()

---

## ArchitectureInformation

`ArchitectureInformation` is the abstract base class in `barf/arch/__init__.py`. It declares the interface that all architecture-specific info classes must implement. Concrete subclasses fill in the register catalog, alias maps, and instruction classification predicates.

Key properties and methods that each subclass implements:

| Member | Description |
|---|---|
| `architecture_mode` | The active mode constant |
| `architecture_size` | Address/pointer width in bits |
| `address_size` | Memory address width in bits |
| `operand_size` | Default operand width in bits |
| `registers_all` | List of all register names |
| `registers_gp_all` | General-purpose registers (including aliases) |
| `registers_gp_base` | Base general-purpose registers (no aliases) |
| `registers_flags` | Flag register names |
| `registers_size` | Dict mapping register name → bit width |
| `alias_mapper` | Dict mapping alias name → `(canonical_name, bit_offset)` |
| `max_instruction_size` | Maximum encoded instruction length in bytes |
| `instr_is_ret(instr)` | Returns `True` if instruction is a return |
| `instr_is_call(instr)` | Returns `True` if instruction is a call |
| `instr_is_branch(instr)` | Returns `True` if instruction is a branch |
| `instr_is_branch_cond(instr)` | Returns `True` if branch is conditional |
| `stack_pointer_register()` | Name of the stack pointer register |
| `instr_pointer_register()` | Name of the instruction pointer register |
| `flags_register()` | Name of the combined flags register |

### ARM Implementation

`ArmArchitectureInformation` [barf/arch/arm/arm.py:146-377]() declares three register groups as class-level lists:

- `regs_32` — the 16 general-purpose registers `r0`–`r15` and `apsr` (all 32-bit)
- `regs_32_alias` — `sp`, `lr`, `pc`, `fp`
- `regs_flags` — `nf`, `zf`, `cf`, `vf` (each 1-bit)

Flag bits are mapped as offsets inside `apsr`:

```
nf → apsr[31]
zf → apsr[30]
cf → apsr[29]
vf → apsr[28]
```

The `alias_mapper` [barf/arch/arm/arm.py:335-354]() encodes both the register aliases (`fp`, `sp`, `lr`, `pc`) and the flag aliases so that the REIL emulator and SMT translator can resolve them to a canonical register plus a bit offset.

Sources: [barf/arch/arm/arm.py:146-377]()

---

## AssemblyInstruction

`AssemblyInstruction` is the abstract base class for architecture-specific instruction representations. Each ISA defines a concrete subclass.

`ArmInstruction` [barf/arch/arm/arm.py:380-530]() holds:

| Slot | Type | Description |
|---|---|---|
| `_mnemonic` | `str` | Base mnemonic without condition code |
| `_operands` | `list` | Parsed `ArmOperand` instances |
| `_bytes` | `bytes` | Raw encoded bytes |
| `_size` | `int` | Instruction size in bytes |
| `_address` | `int` | Virtual address |
| `_condition_code` | `int` | One of the `ARM_COND_CODE_*` constants |
| `_update_flags` | `bool` | Whether the S-suffix is present |
| `_ldm_stm_addr_mode` | `int` | One of the `ARM_LDM_STM_*` constants |

The `mnemonic_full` property reconstructs the full mnemonic string including the condition code suffix using `cc_inverse_mapper`.

Sources: [barf/arch/arm/arm.py:380-530]()

---

## ARM Operand Classes

The ARM parser produces typed operand objects. The translator dispatches on operand type to generate correct REIL.

**Figure: ARM operand class hierarchy**

```mermaid
classDiagram
    class ArmOperand {
        +modifier
        +size
        +to_string()
    }
    class ArmImmediateOperand {
        +immediate
    }
    class ArmRegisterOperand {
        +name
        +wb
    }
    class ArmShiftedRegisterOperand {
        +base_reg
        +shift_type
        +shift_amount
    }
    class ArmRegisterListOperand {
        +reg_list
    }
    class ArmMemoryOperand {
        +base_reg
        +index_type
        +displacement
        +disp_minus
    }
    ArmOperand <|-- ArmImmediateOperand
    ArmOperand <|-- ArmRegisterOperand
    ArmOperand <|-- ArmShiftedRegisterOperand
    ArmOperand <|-- ArmRegisterListOperand
    ArmOperand <|-- ArmMemoryOperand
```

`ArmMemoryOperand.index_type` takes one of three constants defined in [barf/arch/arm/arm.py:141-143]():

- `ARM_MEMORY_INDEX_OFFSET` — `[Rn, offset]`
- `ARM_MEMORY_INDEX_PRE` — `[Rn, offset]!` (write-back before access)
- `ARM_MEMORY_INDEX_POST` — `[Rn], offset` (write-back after access)

Sources: [barf/arch/arm/arm.py:532-915]()

---

## The Translation Layer

The shared translation infrastructure lives in `barf/arch/translator.py`. Architecture-specific translators extend these base classes.

**Figure: Translator class relationships**

```mermaid
classDiagram
    class InstructionTranslator {
        +_ir_name_generator VariableNamer
        +translate(instruction)
        +reset()
        #_translate(instruction)
    }
    class TranslationBuilder {
        +_instructions list
        +_builder ReilBuilder
        +add(instruction)
        +temporal(size)
        +immediate(value, size)
        +label(name)
        +instanciate(address)
    }
    class FlagTranslator {
        +__arch ArchitectureInformation
        +__getattr__(flag)
        +__getitem__(flag)
    }
    class RegisterTranslator {
        +__arch ArchitectureInformation
        +__getattr__(register)
        +__getitem__(register)
    }
    class ArmTranslator {
        +_arch_info ArmArchitectureInformation
        +_builder ReilBuilder
        +_registers RegisterTranslator
        +_reg_acc_translator ArmOperandAccessTranslator
        +_flags FlagTranslator
        +_flag_translator ArmFlagTranslator
        #_translate(instruction)
    }
    InstructionTranslator <|-- ArmTranslator
```

Sources: [barf/arch/translator.py:41-193](), [barf/arch/arm/translator.py:349-413]()

### InstructionTranslator

`InstructionTranslator` [barf/arch/translator.py:97-134]() is the abstract base. Its public `translate(instruction)` method wraps `_translate(instruction)` in exception handling and logging. Subclasses must implement `_translate`.

`reset()` restarts the `VariableNamer` (`_ir_name_generator`) so that temporary REIL register names (`t0`, `t1`, …) are re-used between translation calls.

### TranslationBuilder

`TranslationBuilder` [barf/arch/translator.py:137-193]() accumulates REIL instructions during translation of a single assembly instruction. Key methods:

- `temporal(size)` — allocates a fresh REIL temporary register
- `immediate(value, size)` — wraps a constant as a `ReilImmediateOperand`
- `label(name)` — creates a `ReilLabel` for intra-instruction jumps
- `add(instruction)` — appends a REIL instruction or label to the internal list
- `instanciate(address)` — resolves label references and assigns REIL addresses (using `to_reil_address`), returning the final list

### FlagTranslator and RegisterTranslator

`FlagTranslator` [barf/arch/translator.py:45-68]() provides attribute-style access to flag registers: `self._flags.zf` returns a `ReilRegisterOperand` for the zero flag. It validates names against `arch_info.registers_flags`.

`RegisterTranslator` [barf/arch/translator.py:71-94]() does the same for general-purpose registers, validated against `arch_info.registers_gp_all`.

Sources: [barf/arch/translator.py:45-134]()

---

## ARM Translator Dispatch

`ArmTranslator._translate` [barf/arch/arm/translator.py:381-413]() uses a `dispatcher` dict keyed by mnemonic string. The dispatcher is assembled in `barf/arch/arm/translators/__init__.py` by merging three sub-dispatchers.

**Figure: ARM translator dispatch flow**

```mermaid
flowchart TD
    Translate["ArmTranslator._translate(instruction)"]
    Translate --> CondCheck{"condition_code\n!= AL?"}
    CondCheck -- "No (AL)" --> Lookup["translators.dispatcher[mnemonic](self, tb, instruction)"]
    CondCheck -- "Yes" --> EvalCond["ArmConditionCodeHelper.evaluate_cond_code()"]
    EvalCond --> JCC["tb.add(gen_jcc(neg_cond, cond_not_met))"]
    JCC --> Lookup
    Lookup --> BranchGroup{"branch\nmnemonic?"}
    BranchGroup -- "Yes" --> BranchModule["branch.dispatcher\n(branch.py)"]
    BranchGroup -- "No" --> DataOrLoad{"data or\nload/store?"}
    DataOrLoad -- "data" --> DataModule["data.dispatcher\n(data.py)"]
    DataOrLoad -- "load/store" --> LSModule["loadstore.dispatcher\n(loadstore.py)"]
    BranchModule --> Result["tb.instanciate(address)\n→ ReilInstruction list"]
    DataModule --> Result
    LSModule --> Result
```

The merged dispatcher in `barf/arch/arm/translators/__init__.py` [barf/arch/arm/translators/__init__.py:31-34]():

```python
dispatcher = {}
dispatcher.update(branch.dispatcher)
dispatcher.update(data.dispatcher)
dispatcher.update(loadstore.dispatcher)
```

Each sub-module exposes a `dispatcher` dict mapping mnemonic strings to module-level translation functions (e.g. `_translate_mov`, `_translate_ldr`, `_translate_b`).

Sources: [barf/arch/arm/translator.py:381-413](), [barf/arch/arm/translators/__init__.py:1-35](), [barf/arch/arm/translators/branch.py:126-142](), [barf/arch/arm/translators/data.py:267-283](), [barf/arch/arm/translators/loadstore.py:240-255]()

---

## ARM Condition Code Handling

The condition code system is central to ARM translation. Every non-branch instruction may carry a condition suffix (e.g. `MOVEQ`, `ADDNE`). The translator evaluates the condition at the REIL level using `ArmConditionCodeHelper.evaluate_cond_code` [barf/arch/arm/helpers.py:126-155]().

The supported condition codes and their flag tests:

| Constant | Mnemonic suffix | Condition |
|---|---|---|
| `ARM_COND_CODE_EQ` | `eq` | ZF == 1 |
| `ARM_COND_CODE_NE` | `ne` | ZF == 0 |
| `ARM_COND_CODE_CS` / `HS` | `cs` / `hs` | CF == 1 |
| `ARM_COND_CODE_CC` / `LO` | `cc` / `lo` | CF == 0 |
| `ARM_COND_CODE_MI` | `mi` | NF == 1 |
| `ARM_COND_CODE_PL` | `pl` | NF == 0 |
| `ARM_COND_CODE_VS` | `vs` | VF == 1 |
| `ARM_COND_CODE_VC` | `vc` | VF == 0 |
| `ARM_COND_CODE_HI` | `hi` | CF == 1 and ZF == 0 |
| `ARM_COND_CODE_LS` | `ls` | CF == 0 or ZF == 1 |
| `ARM_COND_CODE_GE` | `ge` | NF == VF |
| `ARM_COND_CODE_LT` | `lt` | NF != VF |
| `ARM_COND_CODE_GT` | `gt` | ZF == 0 and NF == VF |
| `ARM_COND_CODE_LE` | `le` | ZF == 1 or NF != VF |
| `ARM_COND_CODE_AL` | `al` | Always |

`ARM_COND_CODE_AL` bypasses the condition wrapper entirely in `_translate`.

Sources: [barf/arch/arm/arm.py:65-101](), [barf/arch/arm/helpers.py:126-230](), [barf/arch/arm/translator.py:387-411]()

---

## Shared Helper Functions

`barf/arch/helper.py` [barf/arch/helper.py:1-173]() provides architecture-independent REIL construction utilities used by both x86 and ARM translators. These functions accept a `TranslationBuilder` (`tb`) and emit REIL instructions into it.

| Function | Description |
|---|---|
| `extract_bit(tb, reg, bit)` | Extract a single bit from a register into a 1-bit temp |
| `extract_msb(tb, reg)` | Extract the most-significant bit |
| `negate_reg(tb, reg)` | Bitwise NOT via XOR with all-ones mask |
| `and_regs(tb, reg1, reg2)` | Bitwise AND of two registers |
| `or_regs(tb, reg1, reg2)` | Bitwise OR of two registers |
| `xor_regs(tb, reg1, reg2)` | Bitwise XOR of two registers |
| `equal_regs(tb, reg1, reg2)` | Returns 1-bit result: `reg1 == reg2` |
| `unequal_regs(tb, reg1, reg2)` | Returns 1-bit result: `reg1 != reg2` |
| `jump_to(tb, target)` | Unconditional JCC with immediate 1 |
| `jump_if_zero(tb, reg, label)` | Conditional jump when register is zero |
| `overflow_from_sub(tb, op0, op1, result)` | Compute overflow flag for subtraction |
| `extract_branch_target(asm_instr)` | Extract immediate branch target from x86 or ARM instruction |
| `extract_call_target(asm_instr)` | Extract immediate call target from x86 or ARM instruction |

Sources: [barf/arch/helper.py:32-173]()

---

## How Architectures Are Selected at Runtime

The top-level `BARF` class (see page [2](#2)) calls `load_architecture()` after opening a binary. Based on the detected or specified ISA and mode, it instantiates the correct disassembler, parser, and translator, all of which accept `ArchitectureInformation` to configure themselves.

```mermaid
flowchart LR
    BARFClass["BARF.load_architecture()"] --> ArchInfo["ArmArchitectureInformation\nor\nX86ArchitectureInformation"]
    ArchInfo --> Disassembler["ArmDisassembler\nor\nX86Disassembler"]
    ArchInfo --> Translator["ArmTranslator\nor\nX86Translator"]
    Disassembler --> Parser["ArmParser\nor\nX86Parser"]
    Translator --> REIL["REIL output\n(ReilSequence)"]
```

Analysis components (CFG recovery, gadget finder, REIL emulator, SMT translator) all operate on the REIL output and are therefore architecture-agnostic. The architecture boundary ends at the translator's output.

Sources: [README.md:172-194](), [barf/arch/arm/translator.py:349-413]()

---

