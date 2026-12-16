<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 3 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/load_store.c](api/load_store.c)
- [arch/aarch32/dispatcher_aarch32.c](arch/aarch32/dispatcher_aarch32.c)
- [arch/aarch32/scanner_a32.c](arch/aarch32/scanner_a32.c)
- [arch/aarch32/scanner_t32.c](arch/aarch32/scanner_t32.c)
- [arch/aarch64/scanner_a64.c](arch/aarch64/scanner_a64.c)
- [arch/riscv/dispatcher_riscv.c](arch/riscv/dispatcher_riscv.c)
- [arch/riscv/riscv_traces.c](arch/riscv/riscv_traces.c)
- [arch/riscv/riscv_traces.h](arch/riscv/riscv_traces.h)
- [arch/riscv/scanner_riscv.c](arch/riscv/scanner_riscv.c)
- [plugins/memcheck/naive_stdlib.c](plugins/memcheck/naive_stdlib.c)
- [traces_common.c](traces_common.c)

</details>



MAMBO is designed with a modular architecture layer that abstracts instruction set architecture (ISA) specific details, allowing dynamic binary modification (DBM) across ARM (A32/T32), AArch64, and RISC-V. Instruction decoding, encoding, basic block scanning, and runtime dispatching are partitioned into per-architecture directories. Furthermore, low-level instruction decoding and encoding primitives are auto-generated via the Program Instrumentation Engine (`pie/`) submodule.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AArch32 Scanner"] --> B["Dispatcher A32/T32"]
        C["AArch64 Scanner"] --> D["Dispatcher A64"]
        E["RISC-V Scanner"] --> F["Dispatcher RISC-V"]
    end
    subgraph "Code Entity Space"
        G["arch/aarch32/scanner_a32.c"] --> H["arch/aarch32/dispatcher_aarch32.c"]
        I["arch/aarch64/scanner_a64.c"] --> J["arch/aarch64/dispatcher_aarch64.c"]
        K["arch/riscv/scanner_riscv.c"] --> L["arch/riscv/dispatcher_riscv.c"]
    end
    A -.-> G
    B -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
```
Sources: `arch/aarch32/scanner_a32.c:1-207` [arch/aarch32/scanner_a32.c](), `arch/aarch32/dispatcher_aarch32.c:1-180` [arch/aarch32/dispatcher_aarch32.c](), `arch/riscv/scanner_riscv.c:1-213` [arch/riscv/scanner_riscv.c](), `arch/riscv/dispatcher_riscv.c:1-169` [arch/riscv/dispatcher_riscv.c]()

---

## 3.1 AArch32 (A32/T32) Scanners

The AArch32 backend supports both 32-bit ARM (`A32`) and 32-bit Thumb (`T32`) instruction sets. The scanners (`scan_a32` and `scan_t32`) translate application basic blocks into the code cache while handling complex edge cases such as Thumb `IT` (If-Then) execution blocks [arch/aarch32/scanner_t32.c:57-120](), PC-relative loads/fixups [arch/aarch32/scanner_a32.c:130-162](), and interworking branches. Block exits and linking are managed by `dispatcher_aarch32` [arch/aarch32/dispatcher_aarch32.c:61-180]().

For deep technical details, instruction translation rules, and state management, see [AArch32 (A32/T32) Scanners](#3.1).

Sources: `arch/aarch32/scanner_a32.c:1-207` [arch/aarch32/scanner_a32.c](), `arch/aarch32/scanner_t32.c:1-190` [arch/aarch32/scanner_t32.c](), `arch/aarch32/dispatcher_aarch32.c:1-180` [arch/aarch32/dispatcher_aarch32.c]()

---

## 3.2 AArch64 Scanner

The AArch64 scanner (`scan_a64`) processes 64-bit fixed-width ARMv8 instructions. It handles register mapping, conditional branch translations (`a64_cc_branch`) [arch/aarch64/scanner_a64.c:59-63](), and inline hash lookup (IHL) generation for unlinked indirect branches. The corresponding `dispatcher_aarch64` resolves cache misses and manages code cache patching for direct and indirect control transfers.

For deep technical details, see [AArch64 Scanner](#3.2).

Sources: `arch/aarch64/scanner_a64.c:1-199` [arch/aarch64/scanner_a64.c]()

---

## 3.3 RISC-V Support

RISC-V support introduces RV64/RV32 instruction scanning (`scanner_riscv.c`), specialized trace recording (`riscv_traces.c`) [arch/riscv/riscv_traces.c:44-93](), and a dedicated dispatcher (`dispatcher_riscv.c`) [arch/riscv/dispatcher_riscv.c:149-168](). Due to RISC-V's variable-length compressed (`C` extension) and standard instructions, the RISC-V backend implements custom immediate decoding helpers (`riscv_decode_j_imm`, `riscv_decode_b_imm`) [arch/riscv/scanner_riscv.c:81-97]() and branch linking algorithms [arch/riscv/dispatcher_riscv.c:28-80]().

For deep technical details and current architectural limitations, see [RISC-V Support](#3.3).

Sources: `arch/riscv/scanner_riscv.c:1-213` [arch/riscv/scanner_riscv.c](), `arch/riscv/dispatcher_riscv.c:1-169` [arch/riscv/dispatcher_riscv.c](), `arch/riscv/riscv_traces.c:1-177` [arch/riscv/riscv_traces.c]()

---

## 3.4 PIE Encoder/Decoder Generation

MAMBO avoids hand-written bit-manipulation for instruction decoding by utilizing the Program Instrumentation Engine (`pie/`) submodule. Instruction definitions are specified in text files, from which Ruby generators emit C source headers for decoders, encoders, and field extractors. Additionally, `api/generate_emit_wrapper.rb` processes these specifications to produce architecture-specific emission wrappers (`emit_*.c/h`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction Spec Files"] --> B["Ruby Generators"]
        B --> C["Encoders and Decoders"]
        C --> D["Emit Wrappers"]
    end
    subgraph "Code Entity Space"
        E["pie/*.txt"] --> F["pie/generate*.rb"]
        F --> G["pie/pie-*-decoder.h"]
        G --> H["api/generate_emit_wrapper.rb"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `api/load_store.c:21-36` [api/load_store.c](), `arch/riscv/scanner_riscv.c:49-51` [arch/riscv/scanner_riscv.c]()

For deep technical details on the `pie/` submodule and code generation pipeline, see [PIE Encoder/Decoder Generation](#3.4).

Sources: `api/load_store.c:21-36` [api/load_store.c](), `arch/riscv/scanner_riscv.c:49-51` [arch/riscv/scanner_riscv.c]()

---

