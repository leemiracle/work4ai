<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 2 Native IDA Analysis Engine · fetched 2026-11-16 -->

# Native IDA Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_CONDITION_DIAGNOSTICS.md](docs/VMP_CONDITION_DIAGNOSTICS.md)
- [docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json](docs/VMP_CONDITION_DIAGNOSTICS_EVIDENCE.json)
- [python/chernobog_evidence.py](python/chernobog_evidence.py)
- [src/ida_analysis/get_pc_ida.cpp](src/ida_analysis/get_pc_ida.cpp)
- [src/ida_analysis/native_classifier.cpp](src/ida_analysis/native_classifier.cpp)
- [src/ida_analysis/native_classifier.hpp](src/ida_analysis/native_classifier.hpp)
- [src/ida_analysis/native_engine.cpp](src/ida_analysis/native_engine.cpp)
- [src/ida_analysis/native_engine.hpp](src/ida_analysis/native_engine.hpp)
- [src/ida_analysis/x86_analysis.hpp](src/ida_analysis/x86_analysis.hpp)
- [tests/core_tests.cpp](tests/core_tests.cpp)
- [tests/ida_condition_diagnostics_gui_probe.py](tests/ida_condition_diagnostics_gui_probe.py)
- [tests/ida_condition_diagnostics_probe.py](tests/ida_condition_diagnostics_probe.py)
- [tests/ida_get_pc32_smoke.py](tests/ida_get_pc32_smoke.py)
- [tests/ida_native_evidence_probe.py](tests/ida_native_evidence_probe.py)
- [tests/ida_native_proof_lifecycle_smoke.py](tests/ida_native_proof_lifecycle_smoke.py)
- [tests/ida_stack_transfer_smoke.py](tests/ida_stack_transfer_smoke.py)
- [tests/verify_get_pc32_baseline.py](tests/verify_get_pc32_baseline.py)

</details>



The `src/ida_analysis` module provides a native analysis engine for IDA Pro, designed to augment IDA's database with proof-driven insights. This engine performs bounded dataflow analysis and instruction classification to identify and resolve complex control flow patterns, particularly those introduced by obfuscators like Hikari and VMP. It focuses on generating "proofs" that represent verified facts about the binary, which can then be used to update IDA's database, improving its understanding of the code.

This page provides a high-level overview of the components within `src/ida_analysis`. Detailed explanations of each sub-topic are available in their respective child pages.

## Architecture and Core Concepts

The native analysis engine operates by performing abstract interpretation of x86 instructions to derive facts about the program state, such as register values, flag states, and stack contents. These facts are then used to classify instructions and resolve control flow. The core idea is to generate "proofs" that are persistent and can be used to update IDA's database. These proofs are carefully managed to ensure consistency and allow for invalidation when underlying IDB items change.

The engine is implemented in C++ for performance and integrates directly with the IDA SDK. It also provides Python scripting APIs for inspection and interaction [python/chernobog_evidence.py]().

### Native Analysis Engine Structure

```mermaid
graph TD
    A["NativeAnalysisEngine (src/ida_analysis/native_engine.hpp)"] --> B("x86 Abstract Interpretation (src/ida_analysis/x86_analysis.hpp)")
    A --> C("Instruction Classifiers (src/ida_analysis/native_classifier.hpp)")
    A --> D("Proof Lifecycle & DB Updates (src/ida_analysis/proof_receipt.hpp)")
    A --> E("Ownerless Region Analysis (src/ida_analysis/x86_analysis.hpp)")
    A --> F("Early Hex-Rays & SDK Compatibility (src/ida_analysis/ida_sdk_compat.hpp)")

    B --> B1("Flags, Conditions, Partial Results")
    B --> B2("String/REP Instruction Memory Model")
    C --> C1("Get-PC Recovery (src/ida_analysis/get_pc_ida.hpp)")
```
Sources: [src/ida_analysis/native_engine.hpp](), [src/ida_analysis/x86_analysis.hpp](), [src/ida_analysis/native_classifier.hpp](), [src/ida_analysis/proof_receipt.hpp](), [src/ida_analysis/get_pc_ida.hpp](), [src/ida_analysis/ida_sdk_compat.hpp]()

## x86 Abstract Interpretation

The `x86_abstract` component [src/common/x86_abstract.h]() provides the foundational abstract interpretation framework for x86 instructions. This includes defining flag and word lattices, transfer functions for various instructions, and handling complex operations like multiply and sign-extension. The analysis is bounded, meaning it operates within a defined scope (e.g., `depth` parameter in `analyze_x86_flags_before` [src/ida_analysis/x86_analysis.hpp:55]()) to ensure termination and manage computational resources. It can analyze various aspects of the program state before a given instruction, such as flags, conditions, register values, and stack contents.

For details, see [x86 Abstract Interpretation](#2.1).

Sources: [src/ida_analysis/x86_analysis.hpp:3-91](), [src/common/x86_abstract.h]()

## Instruction Classifiers and Get-PC Recovery

The `native_classifier` [src/ida_analysis/native_classifier.hpp]() and `get_pc_ida` [src/ida_analysis/get_pc_ida.hpp]() components are responsible for identifying specific instruction patterns and recovering program counter (PC) values, especially in scenarios involving stack transfers. This includes classifying various instruction kinds like `push_immediate`, `ret imm16`, and `push_register` [src/ida_analysis/native_classifier.hpp:40-54](). The `classify_push_get_pc` function [src/ida_analysis/native_classifier.cpp:98-149]() identifies sequences that materialize a PC value on the stack, while `classify_get_pc_gadget` [src/ida_analysis/native_classifier.hpp:141-143]() identifies gadgets that recover the PC. These classifiers are crucial for understanding indirect control flow and deobfuscating techniques that manipulate the stack to hide true execution paths.

For details, see [Instruction Classifiers and Get-PC Recovery](#2.2).

Sources: [src/ida_analysis/native_classifier.hpp:16-196](), [src/ida_analysis/native_classifier.cpp:98-149](), [src/ida_analysis/get_pc_ida.hpp]()

## Proof Lifecycle and Database Updates

The native analysis engine generates `NativeProof` objects, which represent verified facts about the binary. These proofs are managed through a lifecycle that includes their creation, persistence in IDA's netnodes (a key-value store within the IDB), and invalidation. The `proof_receipt` module [src/ida_analysis/proof_receipt.hpp]() handles the encoding and decoding of these proofs for storage. When underlying IDB items (like instruction bytes or function boundaries) change, proofs within the affected "invalidation scopes" are automatically invalidated to maintain consistency. The engine also manages metadata updates and owner caches to optimize analysis. The `test_native_proof_receipts` function [tests/core_tests.cpp:35-138]() demonstrates the encoding, decoding, and validation of these receipts.

For details, see [Proof Lifecycle and Database Updates](#2.3).

Sources: [src/ida_analysis/native_engine.cpp:11](), [src/ida_analysis/proof_receipt.hpp](), [tests/core_tests.cpp:35-138]()

## Ownerless Region Analysis

The engine can perform bounded analysis on "ownerless" code regions – areas of the binary that IDA has not yet attributed to a function or basic block. The `analyze_x86_region` function [src/ida_analysis/x86_analysis.hpp:128-129]() inspects these regions, providing facts about their control flow and potential instruction decoding. This is particularly useful for discovering hidden code or understanding obfuscated sections that IDA's default analysis might miss. The analysis is bounded by `node_limit` and `round_limit` to prevent excessive computation [src/ida_analysis/x86_analysis.hpp:128-129]().

For details, see [Ownerless Region Analysis](#2.4).

Sources: [src/ida_analysis/x86_analysis.hpp:111-129]()

## Early Hex-Rays and SDK Compatibility

The `early_hexrays.cpp` and `ida_sdk_compat.hpp` modules provide compatibility layers and microcode repair functionalities, especially for older versions of the Hex-Rays Decompiler SDK. This ensures that the native analysis engine can interact seamlessly with Hex-Rays, leveraging its microcode representation for further deobfuscation. The `evidence_apply` mechanism allows the application of native proofs to the microcode, enhancing the decompiler's output.

For details, see [Early Hex-Rays and SDK Compatibility](#2.5).

Sources: [src/ida_analysis/ida_sdk_compat.hpp]()

---

