<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · extra page AArch64 Dataflow, Jump Tables, and Instruction Escaping · fetched 2026-11-16 -->

# AArch64 Dataflow, Jump Tables, and Instruction Escaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/aarch64/AArch64CapstoneVerification.py](src/smda/aarch64/AArch64CapstoneVerification.py)
- [src/smda/aarch64/AArch64InstructionEscaper.py](src/smda/aarch64/AArch64InstructionEscaper.py)
- [src/smda/aarch64/analyzers.py](src/smda/aarch64/analyzers.py)
- [src/smda/aarch64/dataflow.py](src/smda/aarch64/dataflow.py)
- [src/smda/common/SmdaInstruction.py](src/smda/common/SmdaInstruction.py)
- [tests/testAArch64BtiTargetType.py](tests/testAArch64BtiTargetType.py)
- [tests/testAArch64Dataflow.py](tests/testAArch64Dataflow.py)
- [tests/testAArch64EscaperCapstoneVerification.py](tests/testAArch64EscaperCapstoneVerification.py)
- [tests/testAArch64EscaperCoverage.py](tests/testAArch64EscaperCoverage.py)
- [tests/testAArch64JumpTableLsl.py](tests/testAArch64JumpTableLsl.py)
- [tests/testAArch64TailcallSeedEvidence.py](tests/testAArch64TailcallSeedEvidence.py)
- [tests/testLateCandidateProduction.py](tests/testLateCandidateProduction.py)
- [tests/testSmdaInstructionDetailAArch64.py](tests/testSmdaInstructionDetailAArch64.py)
- [tests/testSmdaReportPickle.py](tests/testSmdaReportPickle.py)

</details>



This page details the advanced analysis components for the AArch64 architecture backend in SMDA. It covers the mechanisms for constant propagation across basic blocks, the resolution of complex indirect control flow (Jump Tables and Indirect Calls), stack string recovery, instruction normalization via `AArch64InstructionEscaper`, and Capstone-ground-truth verification (`AArch64CapstoneVerification`).

Sources: [src/smda/aarch64/analyzers.py:1-5](), [src/smda/aarch64/dataflow.py:1-6](), [src/smda/aarch64/AArch64InstructionEscaper.py:1-9]()

---

## AArch64 Dataflow and Constant Propagation

SMDA implements a lightweight dataflow engine for AArch64 to track register values across basic blocks. This is primarily used to resolve branch targets and data references that are constructed via multi-instruction sequences (e.g., `adrp` + `add`).

### Constant Propagation Logic
The core logic resides in `propagateConstants`, which performs a forward pass over a sequence of instructions to maintain a mapping of registers to their constant values [src/smda/aarch64/dataflow.py:27-82]().

Key features include:
*   **ADRP/ADD Tracking**: Correctly calculates page-relative addresses by modeling `adrp` page math and subsequent `add` offsets [src/smda/aarch64/dataflow.py:96-125]().
*   **Shift Handling**: Explicitly models `LSL` (Logical Shift Left) applied to immediates and registers in `add` and `mov` instructions [src/smda/aarch64/dataflow.py:33-41](), [src/smda/aarch64/dataflow.py:102-123](). This includes handling `add` instructions where the second operand is an immediate with an `LSL` shift [tests/testAArch64Dataflow.py:43-55]() or a register with an `LSL` shift [tests/testAArch64Dataflow.py:57-69]().
*   **Writeback Invalidation**: Automatically invalidates registers used as bases in memory operands with pre/post-index writeback (e.g., `ldr x0, [x1], #8`), preventing stale values from polluting the state [src/smda/aarch64/dataflow.py:43-63](). This is tested for post-index loads [tests/testAArch64Dataflow.py:83-96]() and pre-index stores [tests/testAArch64Dataflow.py:98-108](). Plain offset loads do not invalidate the base register [tests/testAArch64Dataflow.py:110-119]().
*   **Implicit Write Tracking**: Detects registers modified implicitly by the hardware, such as the Link Register (`x30`/`lr`) being updated by `bl` or `blr` [src/smda/aarch64/dataflow.py:64-75](). This behavior is verified for `bl` [tests/testAArch64Dataflow.py:121-129]() and `blr` [tests/testAArch64Dataflow.py:131-138](), while `br` instructions correctly leave tracked registers alone [tests/testAArch64Dataflow.py:140-147]().
*   **Register Normalization**: Maps `wD` (32-bit) and `xD` (64-bit) registers to a unified representation (`norm_reg`) to ensure consistency across different instruction widths [src/smda/aarch64/dataflow.py:23-30]().
*   **Unmodeled Mnemonic Invalidation**: If an instruction's mnemonic is not explicitly modeled (e.g., `sub`), any previously tracked constant value for its destination register is dropped to avoid stale data [tests/testAArch64Dataflow.py:71-81]().

### Dataflow Entity Mapping
The following diagram bridges natural language dataflow concepts to code entities within `dataflow.py` and `analyzers.py`.

**AArch64 Dataflow Implementation Map**
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Concepts"]
        NL1["Constant Propagation Engine"]
        NL2["Register State Tracking"]
        NL3["Writeback & Implicit Clobbers"]
        NL4["Shifted Immediate/Register Handling"]
        NL5["Unmodeled Instruction Invalidation"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        CF["propagateConstants"] --> AW["_applyConstantWrite"]
        AW --> RW["_applyRegisterWrite"]
        AW --> II["_invalidateImplicitWrites"]
        AW --> IW["_invalidateWritebackBase"]
        RW --> NR["norm_reg"]
        RW --> MIV["movImmediateValue"]
        RW --> ADD_IMM["ADD (immediate) logic"]
        RW --> ADD_REG["ADD (shifted register) logic"]
        AW --> UNMODELED_FALLBACK["Generic CS_AC_WRITE fallback"]
    end

    NL1 --> CF
    NL2 --> RW
    NL3 --> II
    NL3 --> IW
    NL4 --> ADD_IMM
    NL4 --> ADD_REG
    NL5 --> UNMODELED_FALLBACK
```
Sources: [src/smda/aarch64/dataflow.py:23-153](), [src/smda/aarch64/analyzers.py:42-53](), [tests/testAArch64Dataflow.py:43-81]()

---

## AArch64 Jump Table Analysis

The `AArch64JumpTableAnalyzer` recovers targets for indirect branches (`br xN`) by identifying common compiler patterns for jump tables.

### Implementation Details
The analyzer performs a backward scan from the indirect branch to identify the base of the jump table and the indexing mechanism [src/smda/aarch64/analyzers.py:381-426]().

*   **Pattern Recognition**: It specifically looks for the `add xDest, xBase, xIndex, LSL #shift` pattern common in AArch64 switch statements [src/smda/aarch64/analyzers.py:410-420]().
*   **Entry Scaling**: Supports various entry sizes by detecting the `LSL` (Logical Shift Left) amount, typically `LSL #2` for 4-byte entries or `LSL #3` for 8-byte entries [src/smda/aarch64/analyzers.py:433-441](). This is tested with `LSL #2` for scaling entries [tests/testAArch64JumpTableLsl.py:10-76]().
*   **Relative Anchors**: Handles relative jump tables where entries are offsets from a specific anchor point (the "rebase base") [src/smda/aarch64/analyzers.py:443-460](). The anchor can be in the second operand of an `add` instruction [tests/testAArch64JumpTableLsl.py:78-142]().
*   **Signed Extensions**: Correctly interprets signed table entries by detecting `sxtw` (sign-extend word) modifiers, which are often folded into the `add` instruction [src/smda/aarch64/analyzers.py:39](), [src/smda/aarch64/analyzers.py:410-415](). This is crucial for correctly identifying signed tables where the sign-extension is part of the `add` instruction [tests/testAArch64JumpTableLsl.py:144-209]().

### Jump Table Entity Mapping
The following diagram links jump table analysis concepts to their corresponding code constructs.

**AArch64 Jump Table Resolution Flow**
```mermaid
graph TD
    subgraph Natural_Language_Space["Jump Table Concepts"]
        NL1["Indirect Branch Target Resolution"]
        NL2["Backward Predecessor Chasing"]
        NL3["Table Base & Scale Detection"]
        NL4["Signed Entry Unpacking"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        JT["AArch64JumpTableAnalyzer"] --> GJT["getJumpTargets"]
        GJT --> BT["state.backtrackInstructions"]
        GJT --> CPH["propagateConstantsHistory"]
        GJT --> ADRP_ADD["ADRP+ADD Base Extraction"]
        GJT --> LSL_SXTW["LSL / SXTW Scale & Sign Parsing"]
    end

    NL1 --> GJT
    NL2 --> BT
    NL3 --> CPH
    NL3 --> ADRP_ADD
    NL4 --> LSL_SXTW
```
Sources: [src/smda/aarch64/analyzers.py:32-495](), [tests/testAArch64JumpTableLsl.py:10-209]()

---

## AArch64 Indirect Call Analysis and Stack String Recovery

The `AArch64IndirectCallAnalyzer` resolves the targets of `blr xN` instructions, which are frequently used for API calls through the Global Offset Table (GOT) or for virtual function calls.

### Core Functions & Stack Strings
*   **BLR Resolution**: Uses the dataflow engine to trace the value of the branch register back to a constant address or a memory load from the GOT [src/smda/aarch64/analyzers.py:330-370]().
*   **Stack String Recovery**: Implements a specialized tracker for stack-allocated strings (`_recordStackStore`, `_emitStackStrings`). It monitors `str`/`stp` instructions relative to the stack pointer (`sp`) and reconstructs printable ASCII runs between `_MIN_STACK_STRING_LEN` (4) and `_MAX_STACK_STRING_LEN` (128) bytes [src/smda/aarch64/analyzers.py:87-162]().
*   **Context Gathering**: When a branch register cannot be resolved within the current block, `gatherContextInstructions` traverses predecessor blocks (bounded by `JUMPTABLE_PREDECESSOR_DEPTH`) to find the initialization of the register [src/smda/aarch64/analyzers.py:32-46](), [src/smda/aarch64/dataflow.py:1-6]().

Sources: [src/smda/aarch64/analyzers.py:32-162](), [src/smda/aarch64/analyzers.py:330-370]()

---

## AArch64 Instruction Escaping and Capstone Verification

The `AArch64InstructionEscaper` is responsible for normalizing AArch64 instructions into a canonical form. This is essential for generating architecture-independent similarity hashes like `PicHash` and `OpcHash`.

### Normalization Strategy
The escaper categorizes instructions into semantic groups and wildcards position-dependent immediates.

| Category | Group Symbol | Examples |
| :--- | :--- | :--- |
| Arithmetic/Logic | **A** | `add`, `sub`, `eor`, `mov`, `bfi`, `umulh`, `csel`, `ubfx`, `smull` |
| Control Flow | **C** | `b`, `bl`, `blr`, `cbz`, `ret` |
| Memory | **M** | `ldr`, `str`, `ldp`, `stp`, `cas`, `ldaxr`, `prfm` |
| Privileged/System | **P** | `svc`, `mrs`, `msr`, `brk`, `bti`, `smc` |
| Floating Point | **F** | `fadd`, `fmov`, `fcvtzs` |
| Vector/SIMD | **V** | `addp`, `aese`, `dup`, `ld1`, `and` (vector form) |
| Stack/Security | **S** | `paciasp`, `autiasp` |
| No-Operation | **N** | `nop`, `hint` |

### Implementation Details
*   **Mnemonic Grouping**: Uses predefined sets of mnemonics for semantic classification [src/smda/aarch64/AArch64InstructionEscaper.py:21-303](). The `escapeMnemonic` method handles various mnemonics and classifies them into the correct groups, including special cases like `smull` (Arithmetic) [tests/testSmdaInstructionDetailAArch64.py:131-135]() and `smc` (Privileged) [tests/testSmdaInstructionDetailAArch64.py:150-154]().
*   **Operand Escaping**: Converts operands into generic tokens such as `REG`, `PTR`, `CONST`, `SYSREG`, or `BARRIER` based on Capstone operand classes [src/smda/aarch64/AArch64InstructionEscaper.py:1-9](), [src/smda/aarch64/AArch64CapstoneVerification.py:124-145](). This includes handling memory operands with brackets [tests/testSmdaInstructionDetailAArch64.py:55-58](), vector register layout qualifiers [tests/testSmdaInstructionDetailAArch64.py:60-63](), extended shift operands [tests/testSmdaInstructionDetailAArch64.py:103-106](), `movk` and float immediates [tests/testSmdaInstructionDetailAArch64.py:108-113](), and system/barrier operands [tests/testSmdaInstructionDetailAArch64.py:141-148]().
*   **Opcode Masking**: For `PicHash` generation, `escapeToOpcodeOnly` masks out immediate bits in the binary representation while preserving opcode nibbles [src/smda/aarch64/AArch64InstructionEscaper.py:1-709]() (see also tests in [tests/testSmdaInstructionDetailAArch64.py:64-70]()).
*   **Capstone Verification**: `AArch64CapstoneVerification` provides ground-truth validation ensuring SMDA instruction decoding fidelity matches live Capstone disassembly, covering operand token matching, mnemonic groups, and PIC opcode masking [src/smda/aarch64/AArch64CapstoneVerification.py:1-218](). This verification is performed against a corpus of AArch64 binaries to ensure high fidelity [tests/testAArch64EscaperCapstoneVerification.py:1-260](). The tests check for decode mismatches [tests/testAArch64EscaperCapstoneVerification.py:112-121](), mnemonic group mismatches [tests/testAArch64EscaperCapstoneVerification.py:123-130](), operand escaping mismatches [tests/testAArch64EscaperCapstoneVerification.py:132-143](), and missing opcode masks [tests/testAArch64EscaperCapstoneVerification.py:145-152]().
*   **Coverage**: `testAArch64EscaperCoverage` ensures that every mnemonic and operand in the corpus is handled by the escaper, with no unhandled mnemonics or invalid operand tokens [tests/testAArch64EscaperCoverage.py:1-118](). It also verifies that the fallback classification matches Capstone's classification when Capstone details are unavailable [tests/testAArch64EscaperCoverage.py:95-114]().

### Escaping and Verification Code Mapping
The following diagram bridges the instruction escaping concept to specific validation routines in `AArch64CapstoneVerification.py`.

**AArch64 Escaping & Verification Code Map**
```mermaid
graph TD
    subgraph Natural_Language_Space["Escaping & Verification Concepts"]
        NL1["Mnemonic Normalization"]
        NL2["Operand Tokenization"]
        NL3["Live Capstone Ground Truth"]
        NL4["Opcode Masking for PIC"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        ESC["AArch64InstructionEscaper"] --> EM["escapeMnemonic(mnemonic, operands)"]
        ESC --> EMFI["escapeMnemonicForInstruction(instruction)"]
        ESC --> EO["escapeOperands(instruction)"]
        ESC --> ETOO["escapeToOpcodeOnly(instruction)"]
        CV["AArch64CapstoneVerification"] --> SM["smda_instruction_matches_capstone(smda_instruction, capstone_instruction)"]
        CV --> EOT["expected_operand_tokens(capstone_instruction)"]
        CV --> EMG["expected_mnemonic_group(capstone_instruction, capstone_engine)"]
        CV --> SOMI["should_opcode_mask_immediates(capstone_instruction)"]
    end

    NL1 --> EM
    NL1 --> EMFI
    NL2 --> EO
    NL3 --> SM
    NL3 --> EOT
    NL3 --> EMG
    NL4 --> ETOO
    NL4 --> SOMI
```
Sources: [src/smda/aarch64/AArch64InstructionEscaper.py:21-313](), [src/smda/aarch64/AArch64CapstoneVerification.py:1-218](), [tests/testSmdaInstructionDetailAArch64.py:64-70](), [tests/testAArch64EscaperCapstoneVerification.py:1-260](), [tests/testAArch64EscaperCoverage.py:1-118]()

---

