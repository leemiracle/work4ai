<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 3 REIL Intermediate Language · fetched 2026-11-16 -->

# REIL Intermediate Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [barf/__init__.py](barf/__init__.py)
- [barf/arch/__init__.py](barf/arch/__init__.py)
- [barf/core/reil/__init__.py](barf/core/reil/__init__.py)
- [barf/core/reil/builder.py](barf/core/reil/builder.py)
- [barf/core/reil/container.py](barf/core/reil/container.py)
- [barf/core/reil/emulator/__init__.py](barf/core/reil/emulator/__init__.py)
- [barf/core/reil/helpers.py](barf/core/reil/helpers.py)
- [barf/core/reil/parser.py](barf/core/reil/parser.py)
- [barf/core/reil/reil.py](barf/core/reil/reil.py)
- [barf/utils/utils.py](barf/utils/utils.py)

</details>



## Purpose and Scope

This page provides an overview of BARF's internal intermediate representation (IR): the REIL language. It explains what REIL is, why it exists, and how the subsystem is organized within the codebase. Detailed documentation for each component is split across sub-pages:

- For instruction mnemonics, operand types, and the `ReilBuilder` factory — see [REIL Instructions and Mnemonics](#3.1)
- For text-format parsing of REIL instructions — see [REIL Parser](#3.2)
- For `ReilSequence`, `ReilContainer`, address encoding, and utility classes — see [REIL Container and Address Utilities](#3.3)

---

## What REIL Is

REIL (Reverse Engineering Intermediate Language) is a low-level, architecture-neutral instruction set used as BARF's internal representation of machine code. Every native instruction (x86, x86-64, ARM) is translated into one or more REIL instructions before any analysis takes place.

All algorithms in BARF — control-flow recovery, emulation, SMT-based analysis, gadget classification, taint tracking — operate on REIL rather than on native machine instructions. This decouples analysis logic from architecture-specific encoding details.

The REIL design used in BARF is based on the academic paper *"REIL: A platform-independent intermediate representation of disassembled code for static code analysis."* BARF adds a small set of extensions (signed arithmetic, sign-extension) on top of the original specification.

Sources: [barf/core/reil/reil.py:25-52]()

---

## Instruction Format

Every REIL instruction has exactly three operands:

```
mnemonic oprnd1, oprnd2, oprnd3
```

Operands can be:
- **registers** (`ReilRegisterOperand`) — native CPU registers or temporary IR registers
- **immediates** (`ReilImmediateOperand`) — integer constants
- **empty** (`ReilEmptyOperand`) — placeholder when an operand slot is unused

Each operand carries a **size in bits** (e.g. 8, 16, 32, 64). The textual display form adds a size qualifier when `DISPLAY_SIZE` is enabled:

```
add  [DWORD eax, DWORD t0, QWORD t1]
str  [DWORD ebx, EMPTY, DWORD t0]
```

Sources: [barf/core/reil/reil.py:218-343](), [barf/core/reil/reil.py:364-551]()

---

## Mnemonic Categories

| Category | Mnemonics |
|---|---|
| Arithmetic | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `BSH` |
| Bitwise | `AND`, `OR`, `XOR` |
| Data Transfer | `LDM`, `STM`, `STR` |
| Conditional | `BISZ`, `JCC` |
| Other | `UNKN`, `UNDEF`, `NOP` |
| Extensions | `SEXT`, `SDIV`, `SMOD`, `SMUL` |

The extension mnemonics are BARF additions to the original REIL specification and handle signed arithmetic that the base set cannot express without multi-instruction workarounds.

Sources: [barf/core/reil/reil.py:61-215]()

---

## Subsystem Map

The following diagram shows the files and classes that make up the REIL subsystem, and how they relate to each other and to the rest of BARF.

**REIL Subsystem — Code Entity Relationships**

```mermaid
graph TD
    subgraph "barf/core/reil/"
        reil["reil.py\nReilMnemonic\nReilInstruction\nReilOperand\nReilImmediateOperand\nReilRegisterOperand\nReilEmptyOperand\nReilLabel"]
        builder["builder.py\nReilBuilder"]
        parser["parser.py\nReilParser"]
        container["container.py\nReilSequence\nReilContainer"]
        helpers["helpers.py\nsplit_address\nto_reil_address\nto_asm_address"]
    end

    subgraph "barf/utils/"
        utils["utils.py\nVariableNamer\nExecutionCache"]
    end

    builder -->|"creates ReilInstruction"| reil
    parser -->|"builds via ReilBuilder"| builder
    container -->|"stores ReilSequence of ReilInstruction"| reil
    container -->|"uses address helpers"| helpers
    helpers -->|"address encoding"| container

    subgraph "Consumers"
        translator["arch translators\n(x86, ARM)"]
        emulator["ReilEmulator\nReilCpu"]
        smt["SmtTranslator"]
        cfg["CFGRecoverer"]
    end

    translator -->|"produces"| container
    emulator -->|"executes"| reil
    smt -->|"reads"| reil
    cfg -->|"reads"| container
    utils -->|"used by translators\nand smt"| translator
```

Sources: [barf/core/reil/reil.py](), [barf/core/reil/builder.py](), [barf/core/reil/parser.py](), [barf/core/reil/container.py](), [barf/core/reil/helpers.py](), [barf/utils/utils.py]()

---

## REIL Address Encoding

A key design detail is how REIL addresses embed both the native assembly address and an intra-sequence offset into a single integer. Because a single native instruction can expand into many REIL instructions, each REIL instruction needs a unique address that also encodes which native instruction it belongs to.

**REIL Address Bit Layout**

```mermaid
packet-beta
  title "32-bit REIL Address"
  0-23: "Assembly address (bits 31..8)"
  24-31: "Intra-sequence offset (bits 7..0)"
```

The three helper functions in `barf/core/reil/helpers.py` manage this encoding:

| Function | Operation |
|---|---|
| `to_reil_address(asm_addr, offset)` | `(asm_addr << 8) \| (offset & 0xff)` |
| `split_address(reil_addr)` | Returns `(reil_addr >> 8, reil_addr & 0xff)` |
| `to_asm_address(reil_addr)` | `reil_addr >> 8` |

Sources: [barf/core/reil/helpers.py:26-35]()

---

## Data Flow Through the REIL Subsystem

The diagram below shows the lifecycle of a native instruction as it is translated and consumed by BARF's analysis components.

**REIL Data Flow**

```mermaid
flowchart LR
    native["Native instruction\n(x86 / ARM bytes)"]
    disasm["Architecture Disassembler\n(Capstone)"]
    trans["Architecture Translator\n(X86Translator / ArmTranslator)"]
    seq["ReilSequence\n(container.py)"]
    cont["ReilContainer\n(container.py)"]

    native --> disasm --> trans
    trans -->|"gen_add / gen_str / ...\nvia ReilBuilder"| seq
    seq --> cont

    cont --> emu["ReilEmulator\n(emulator/)"]
    cont --> smt["SmtTranslator\n(analysis/smt)"]
    cont --> cfg["CFGRecoverer\n(analysis/graphs)"]
    cont --> gadget["GadgetClassifier\n(analysis/gadgets)"]
```

Sources: [barf/core/reil/container.py](), [barf/core/reil/builder.py](), [barf/core/reil/reil.py]()

---

## Package Layout

```
barf/core/reil/
├── __init__.py        # re-exports everything from reil.py
├── reil.py            # ReilMnemonic, ReilInstruction, operand classes, ReilLabel
├── builder.py         # ReilBuilder — static factory methods for each mnemonic
├── parser.py          # ReilParser — pyparsing-based text → ReilInstruction
├── container.py       # ReilSequence, ReilContainer
└── helpers.py         # split_address, to_reil_address, to_asm_address

barf/utils/utils.py    # VariableNamer, ExecutionCache (shared by REIL subsystem)
```

The `__init__.py` uses a star-import from `reil.py`, so all public classes (`ReilMnemonic`, `ReilInstruction`, `ReilImmediateOperand`, `ReilRegisterOperand`, `ReilEmptyOperand`, `ReilLabel`) are accessible directly from `barf.core.reil`.

Sources: [barf/core/reil/__init__.py](), [barf/core/reil/reil.py]()

---

## Relationship to the Rest of BARF

REIL is the connective tissue between all major BARF subsystems. The table below summarises the role each consumer plays:

| Consumer | How It Uses REIL |
|---|---|
| Architecture translators (see [Architecture Support](#4)) | Produce `ReilSequence` objects from native instructions |
| `ReilEmulator` / `ReilCpu` (see [REIL Emulator](#6.1)) | Interprets `ReilInstruction` objects concretely |
| `SmtTranslator` (see [SMT-based Code Analysis](#5.2)) | Converts `ReilInstruction` into SMT formulae |
| `CFGRecoverer` (see [Control Flow and Call Graph Analysis](#5.1)) | Follows `JCC` / `STR` instructions to build graphs |
| `GadgetClassifier` (see [Gadget Analysis](#5.3)) | Emulates REIL sequences to classify ROP gadgets |
| `ReilSymbolicEmulator` (see [Symbolic Execution](#6.3)) | Path-explores REIL sequences symbolically |

---

