<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · extra page Fixups, Relocations and Target Quirks · fetched 2026-11-16 -->

# Fixups, Relocations and Target Quirks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h](src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h)
- [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h](src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h)
- [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h](src/Target/ARM/MCTargetDesc/ARMFixupKinds.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



## Purpose and Scope
This leaf page documents the mechanics of fixups, relocations, and architecture-specific target quirks within the Nyxstone core engine. Specifically, it details how AArch64 page-based addressing (`adrp`) and modifier expressions are modeled, how ARM/Thumb fixup kinds and alignments are managed, how external symbol relocations are resolved or deferred, and the architectural role of the vendored LLVM target descriptor headers located under `src/Target`.

---

## 1. Vendored LLVM Target Descriptor Headers under `src/Target`
Nyxstone vendors select LLVM target descriptor headers locally within `src/Target` to enable direct interaction with target-specific fixup kinds, expression modifiers, and encoding constraints without depending on internal LLVM build-tree paths. 

The core assembler implementation in `src/nyxstone.cpp` directly consumes these vendored headers to resolve architecture-specific expression types [src/nyxstone.cpp:4-6](). For instance, `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h` defines the modifier variant kinds (such as `:lo12:` and page selectors) required for AArch64 symbol evaluations [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:9-11](). Similarly, target fixup enumeration headers define the exact integer offsets for target fixup kinds like `fixup_aarch64_pcrel_adrp_imm21` [src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:17-22]() and ARM branch/load-store fixups [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:16-121]().

Sources:
- `src/nyxstone.cpp:4-6`
- `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:1-178`
- `src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:1-66`
- `src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:1-125`

---

## 2. AArch64 `adrp` Page Fixups and Target Expressions
On AArch64 architectures, calculating 64-bit absolute or relative addresses for symbols typically requires a pair of instructions: `adrp` to load the high 21 bits of the 4K page address, followed by an immediate add or load/store instruction with a `:lo12:` modifier to supply the page offset.

Nyxstone implements this via the `llvm::AArch64MCExpr` class [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:23](). The expression variants distinguish between symbol location bases (`VK_ABS`, `VK_PREL`, `VK_GOT`) and address fragments (`VK_PAGE`, `VK_PAGEOFF`, `VK_HI12`) [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:25-51]().

```mermaid
graph TD
    NyxstoneCore[("nyxstone.cpp")] --> TargetExpr["AArch64MCExpr"]
    subgraph AArch64TargetSpace ["AArch64 Target Space"]
        TargetExpr --> VariantKind["VariantKind Enum"]
        VariantKind --> VK_PAGE["VK_PAGE (0x010)"]
        VariantKind --> VK_PAGEOFF["VK_PAGEOFF (0x020)"]
        VariantKind --> VK_NC["VK_NC (0x100 Unchecked)"]
        TargetExpr --> EvalImpl["evaluateAsRelocatableImpl"]
    end
    TargetExpr --> FixupKind["AArch64::Fixups"]
    FixupKind --> AdrpFixup["fixup_aarch64_pcrel_adrp_imm21"]
    FixupKind --> AddFixup["fixup_aarch64_add_imm12"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for AArch64 fixups and expression evaluation.*

The `AArch64MCExpr` class provides methods to verify whether an expression is checked or unchecked (`isNotChecked`), extract symbol locations (`getSymbolLoc`), and evaluate expressions against layout offsets via `evaluateAsRelocatableImpl` [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:143-168](). Fixups generated during assembly—such as `fixup_aarch64_pcrel_adrp_imm21` and `fixup_aarch64_add_imm12`—map directly to the instruction bitfields defined in `src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h` [src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:17-26]().

Sources:
- `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:23-175`
- `src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:17-62`

---

## 3. ARM & Thumb Target Quirks: Fixups, Range, and Alignment
ARM and Thumb instruction encoding presents several target-specific quirks that the assembler pipeline must accommodate:

1. **Fixup Variations**: ARM fixups differentiate between unscaled and scaled offsets, conditional branches, and instruction-set switches (e.g., `fixup_arm_ldst_pcrel_12` vs `fixup_t2_ldst_pcrel_12` for Thumb-2) [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:16-38]().
2. **ITSTATE Leakage Prevention**: During disassembly on ARM/Thumb targets, the disassembler maintains mutable IT-block state (`ITSTATE`). Nyxstone avoids caching the `MCDisassembler` instance globally, instantiating it per call to prevent state corruption across distinct `disassemble()` executions [src/nyxstone.cpp:152-161]().
3. **Range and Alignment Validation**: Target instruction encoders and backend assemblers (`MCAsmBackend`) validate that PC-relative targets (such as `fixup_arm_thumb_bcc` or `fixup_t2_condbranch`) respect alignment rules (such as 2-byte or 4-byte boundaries) and do not exceed signed immediate bitfield bounds [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:48-60]().

Sources:
- `src/nyxstone.cpp:152-161`
- `src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:16-121`

---

## 4. External Symbol Relocations and Evaluation Flow
When assembling code containing references to external symbols (labels not defined within the immediate assembly input buffer), the expression evaluator cannot immediately resolve the target address to a concrete byte offset.

```mermaid
graph TD
    InputAssembly["Assembly String Input"] --> MCParser["MCAsmParser"]
    MCParser --> Streamer["ELFStreamerWrapper"]
    Streamer --> Assembler["MCAssembler / MCAsmBackend"]
    
    subgraph RelocationResolution ["Relocation Resolution Flow"]
        Assembler --> EvalReloc["evaluateAsRelocatableImpl"]
        EvalReloc --> IsExternal{"Symbol External?"}
        IsExternal -- Yes --> EmitReloc["Emit ELF Relocation Record"]
        IsExternal -- No --> ApplyFixup["Apply MCFixup to Fragment Bytes"]
    end

    EmitReloc --> OutputBytes["AssemblyResult Bytes & Relocations"]
    ApplyFixup --> OutputBytes

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Assembly pipeline flow demonstrating external symbol relocation handling.*

During the layout and object emission stages, target expression evaluators like `AArch64MCExpr::evaluateAsRelocatableImpl` check whether the target symbol is bound or external [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:165-168](). If the symbol is external, evaluation yields an unresolved relocation entry rather than a hard failure. The `ELFStreamerWrapper` captures these fixups and translates them into explicit `Relocation` structures returned to the caller in the `AssemblyResult` structure.

Sources:
- `src/nyxstone.cpp:1-175`
- `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:165-168`

---

