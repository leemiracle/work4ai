<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [RAX_HYBRID.md](RAX_HYBRID.md)
- [README.md](README.md)
- [docs/VMP_COMPLETED_READ_PREFIX.md](docs/VMP_COMPLETED_READ_PREFIX.md)
- [docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json](docs/VMP_COMPLETED_READ_PREFIX_EVIDENCE.json)
- [docs/VMP_DISJOINT_READ_STRINGS.md](docs/VMP_DISJOINT_READ_STRINGS.md)
- [docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json](docs/VMP_DISJOINT_READ_STRINGS_EVIDENCE.json)
- [docs/VMP_IMPLEMENTATION.md](docs/VMP_IMPLEMENTATION.md)
- [docs/VMP_SINGLE_READ_CORROBORATION.md](docs/VMP_SINGLE_READ_CORROBORATION.md)
- [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json](docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json)
- [docs/VMP_TYPED_PREDICATES_EVIDENCE.json](docs/VMP_TYPED_PREDICATES_EVIDENCE.json)
- [src/common/x86_abstract.h](src/common/x86_abstract.h)
- [src/deobf/deobf_main.cpp](src/deobf/deobf_main.cpp)
- [src/deobf/deobf_main.h](src/deobf/deobf_main.h)
- [src/deobf/rules/rule_verifier.cpp](src/deobf/rules/rule_verifier.cpp)
- [src/deobf/rules/rule_verifier.h](src/deobf/rules/rule_verifier.h)
- [src/deobf/rules/rules_predicate.cpp](src/deobf/rules/rules_predicate.cpp)
- [src/deobf/rules/rules_predicate.h](src/deobf/rules/rules_predicate.h)
- [src/hybrid/evidence_view.hpp](src/hybrid/evidence_view.hpp)
- [src/hybrid/native_read_strings.cpp](src/hybrid/native_read_strings.cpp)
- [src/ida_analysis/get_pc_ida.cpp](src/ida_analysis/get_pc_ida.cpp)
- [src/ida_analysis/native_classifier.cpp](src/ida_analysis/native_classifier.cpp)
- [src/ida_analysis/native_classifier.hpp](src/ida_analysis/native_classifier.hpp)
- [src/ida_analysis/native_engine.cpp](src/ida_analysis/native_engine.cpp)
- [src/ida_analysis/x86_analysis.cpp](src/ida_analysis/x86_analysis.cpp)
- [src/ida_analysis/x86_analysis.hpp](src/ida_analysis/x86_analysis.hpp)
- [src/plugin/component_registry.cpp](src/plugin/component_registry.cpp)
- [src/plugin/deobf_plugin.cpp](src/plugin/deobf_plugin.cpp)
- [tests/CATALOG_HARNESS.md](tests/CATALOG_HARNESS.md)
- [tests/catalog_tests.cpp](tests/catalog_tests.cpp)
- [tests/core_tests.cpp](tests/core_tests.cpp)
- [tests/evidence_tests.cpp](tests/evidence_tests.cpp)
- [tests/ida_dataflow_probe.py](tests/ida_dataflow_probe.py)
- [tests/ida_disjoint_string_probe.py](tests/ida_disjoint_string_probe.py)
- [tests/ida_get_pc32_smoke.py](tests/ida_get_pc32_smoke.py)
- [tests/ida_native_evidence_probe.py](tests/ida_native_evidence_probe.py)
- [tests/ida_native_proof_lifecycle_smoke.py](tests/ida_native_proof_lifecycle_smoke.py)
- [tests/ida_ownerless_dataflow_probe.py](tests/ida_ownerless_dataflow_probe.py)
- [tests/ida_predicate_shapes_probe.py](tests/ida_predicate_shapes_probe.py)
- [tests/ida_stack_transfer_smoke.py](tests/ida_stack_transfer_smoke.py)
- [tests/run_native_dataflow.py](tests/run_native_dataflow.py)
- [tests/run_ownerless_dataflow.py](tests/run_ownerless_dataflow.py)
- [tests/score_native_edge_benchmark.py](tests/score_native_edge_benchmark.py)
- [tests/verify_get_pc32_baseline.py](tests/verify_get_pc32_baseline.py)
- [tests/verify_predicate_shapes.py](tests/verify_predicate_shapes.py)
- [tests/vmp_native/dataflow.S](tests/vmp_native/dataflow.S)
- [tests/vmp_native/dataflow_main.c](tests/vmp_native/dataflow_main.c)
- [tests/vmp_native/native_disjoint_strings.c](tests/vmp_native/native_disjoint_strings.c)
- [tests/x86_abstract_tests.cpp](tests/x86_abstract_tests.cpp)

</details>



This page provides definitions for key terms used within the Chernobog codebase, focusing on their technical implementation, data flow, and relevant code entities.

## VMP
VMP refers to VMProtect, a commercial software protection system. Chernobog is designed to deobfuscate binaries protected by VMProtect. The `VMP_IMPLEMENTATION.md` document details the project's objective to implement and verify solutions for various VMProtect obfuscation techniques [docs/VMP_IMPLEMENTATION.md:1-6]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:1-6]()

## Hikari
Hikari refers to the Hikari LLVM obfuscation framework. Chernobog is specifically designed to defeat Hikari obfuscation techniques, including control flow flattening, bogus control flow, and indirect branches/calls [README.md:8-10](). The `hikari_cfg.h` and `hikari_cfg.cpp` files are involved in recovering Hikari's control flow graph [src/deobf/handlers/hikari_cfg.h](), [src/deobf/handlers/hikari_cfg.cpp]().

Sources:
* [README.md:8-10]()
* [src/deobf/handlers/hikari_cfg.h]()
* [src/deobf/handlers/hikari_cfg.cpp]()

## Morok
Morok is another obfuscation technique that Chernobog aims to address. The codebase includes specific controls and audits for Morok-protected samples, such as `VMP_MOROK_ENTRY_CONTROL.md` and `VMP_MOROK_AUDIT.md` [docs/VMP_IMPLEMENTATION.md:15]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:15]()

## MBA
MBA stands for Microcode-Based Analysis. In Chernobog, MBA refers to the rule-based simplification and deobfuscation of IDA's microcode (Intermediate Representation). This involves using patterns and rules to transform obfuscated microcode into a more readable form [README.md:26-27](). The `deobf_main.cpp` and `deobf_main.h` files are central to the microcode deobfuscation process [src/deobf/deobf_main.cpp](), [src/deobf/deobf_main.h]().

Sources:
* [README.md:26-27]()
* [src/deobf/deobf_main.cpp]()
* [src/deobf/deobf_main.h]()

## Microcode Maturity
Microcode maturity refers to the state or quality of the microcode representation within IDA Pro. Chernobog aims to improve microcode maturity by applying deobfuscation passes, making the microcode more amenable to analysis. The `MMAT_CALLS` constant is mentioned in the context of argument cleanup, indicating a level of microcode maturity where certain transformations are applied [README.md:67]().

Sources:
* [README.md:67]()

## Native Proof
A native proof is a verified conclusion about the behavior of native code, derived from Chernobog's analysis engine. These proofs are persisted in the IDA database and carry receipts with their instruction and memory dependencies. They are revoked if the underlying code or topology changes [README.md:23-24](). The `proof_receipt.hpp` file defines the structure for these receipts [src/ida_analysis/proof_receipt.hpp]().

Sources:
* [README.md:23-24]()
* [src/ida_analysis/proof_receipt.hpp]()

## Proof Receipt
A proof receipt is metadata associated with a native proof, detailing its origin, dependencies, and scope. These receipts are used to manage the lifecycle of proofs, ensuring their validity and enabling their invalidation when the underlying code changes. They are crucial for maintaining the integrity of Chernobog's analysis results [README.md:23-24]().

Sources:
* [README.md:23-24]()

## Ownerless Region
An ownerless region refers to a section of code in the IDA database that is not attributed to any function. Chernobog's analysis engine can perform bounded analysis on these regions to discover facts and potential code structures. The `analyze_x86_region` function in `x86_analysis.hpp` is used for inspecting ownerless regions [src/ida_analysis/x86_analysis.hpp:128-129](). The `ida_ownerless_dataflow_probe.py` script specifically tests the analysis of ownerless regions [tests/ida_ownerless_dataflow_probe.py:1]().

Sources:
* [src/ida_analysis/x86_analysis.hpp:128-129]()
* [tests/ida_ownerless_dataflow_probe.py:1]()

## Get-PC Gadget
A get-PC gadget is a code sequence that determines the current program counter (PC) value. Chernobog includes functionality to classify and recover these gadgets, particularly 32-bit PUSH-continuation and x64 PUSH/LEA/XCHG forms, with exact stack effects [README.md:20-21](). The `get_pc_ida.cpp` and `get_pc_ida.hpp` files implement this recovery [src/ida_analysis/get_pc_ida.cpp](), [src/ida_analysis/get_pc_ida.hpp]().

Sources:
* [README.md:20-21]()
* [src/ida_analysis/get_pc_ida.cpp]()
* [src/ida_analysis/get_pc_ida.hpp]()

## Stack Transfer
A stack transfer refers to operations that manipulate the stack pointer and return address, often used in obfuscation or for custom control flow. Chernobog classifies portable stack transfers, including those with specific widths, stack effects, and dependencies [docs/VMP_IMPLEMENTATION.md:16](). The `classify_push_return` function is involved in this classification [docs/VMP_IMPLEMENTATION.md:16]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:16]()

## Opaque Predicate
An opaque predicate is a conditional expression whose truth value is known to the obfuscator but difficult for an analyzer to determine statically. Chernobog identifies and removes opaque predicates, including arithmetic identity predicates, to simplify control flow [README.md:62](). The `native_opaque.h` and `native_opaque.cpp` files are related to handling native opaque predicates [src/deobf/handlers/native_opaque.h](), [src/deobf/handlers/native_opaque.cpp]().

Sources:
* [README.md:62]()
* [src/deobf/handlers/native_opaque.h]()
* [src/deobf/handlers/native_opaque.cpp]()

## Deflattening
Deflattening is the process of reversing control flow flattening (CFF), an obfuscation technique that transforms a program's control flow into a dispatcher-based structure. Chernobog's deflattening pass uses Z3 symbolic execution to restore the original control flow graph [README.md:49-50](). This involves detecting recurrent switches and evaluating opaque predicates [README.md:54-55]().

Sources:
* [README.md:49-50]()
* [README.md:54-55]()

## rax
`rax` is an exploratory emulator, implemented as a pinned Rust static library, integrated into Chernobog. It is used for hybrid emulation, materializing runtime strings, and projecting various types of evidence (decoder, branch, memory, Z3 cross-check) into the IDA database [README.md:34-35](). The `CMakeLists.txt` file shows how `rax` is included as a vendored submodule [CMakeLists.txt:99-150]().

Sources:
* [README.md:34-35]()
* [CMakeLists.txt:99-150]()

## EmuDriver
The `EmuDriver` is a component within Chernobog responsible for driving the emulation process. It manages emulation inputs, the program model, ABI policies, and call summaries, facilitating the collection of runtime evidence [src/hybrid/emu_driver.hpp]().

Sources:
* [src/hybrid/emu_driver.hpp]()

## TargetEvidence
`TargetEvidence` represents the collected evidence for a specific target (e.g., a function or instruction). This evidence can include runtime observations, Z3 solver results, and other analysis facts. It is used to inform deobfuscation and is often serialized to JSON for storage and visualization [src/hybrid/evidence_view.hpp]().

Sources:
* [src/hybrid/evidence_view.hpp]()

## Use Snapshot
A use snapshot refers to a capture of the state of the IDA database and Chernobog's analysis results at a specific point in time. This is often used for testing and debugging, allowing for the comparison of analysis outcomes before and after certain transformations or modifications. The `inspect` function in `ida_dataflow_probe.py` creates such a snapshot [tests/ida_dataflow_probe.py:39-51]().

Sources:
* [tests/ida_dataflow_probe.py:39-51]()

## Temporal String
A temporal string is a string value recovered during runtime emulation that is associated with a specific point in time or execution path. Chernobog's `rax` engine captures these strings, even across heap allocation lifetimes and address reuse, and uses them to reconstruct string data [README.md:25](). The `native_read_strings.cpp` file is involved in this process [src/hybrid/native_read_strings.cpp]().

Sources:
* [README.md:25]()
* [src/hybrid/native_read_strings.cpp]()

## Consensus String
A consensus string is a string value that has been consistently recovered across multiple emulation runs or analysis paths. Chernobog aims to reach a consensus by semantic origin rather than heap address, providing more reliable string recovery [README.md:25](). This is part of the runtime string recovery process [README.md:28]().

Sources:
* [README.md:25]()
* [README.md:28]()

## Rule Verifier
The `RuleVerifier` is a component responsible for verifying the correctness of microcode transformation rules using a symbolic execution engine like Z3. It ensures that a rule's transformation preserves the semantic equivalence of the microcode. The `rule_verifier.cpp` and `rule_verifier.h` files define this component [src/deobf/rules/rule_verifier.cpp](), [src/deobf/rules/rule_verifier.h]().

Sources:
* [src/deobf/rules/rule_verifier.cpp]()
* [src/deobf/rules/rule_verifier.h]()

## MopKey
`MopKey` refers to a key used to identify microcode operands (`mop_t`) for pattern matching and rule application. It plays a role in the AST and pattern infrastructure, allowing for the efficient storage and retrieval of patterns based on microcode operand characteristics [src/deobf/ast.h]().

Sources:
* [src/deobf/ast.h]()

## Bounded Dataflow
Bounded dataflow is an analysis technique that limits the scope of dataflow analysis to a certain depth or number of nodes. This is used in Chernobog's native analysis engine to manage computational complexity, especially when dealing with large or complex code regions. The `bounded_dataflow.h` file defines the core logic for this [src/common/bounded_dataflow.h](). The `analyze_x86_flags_before` function, for example, takes a `depth` parameter to control the bound [src/ida_analysis/x86_analysis.hpp:55]().

Sources:
* [src/common/bounded_dataflow.h]()
* [src/ida_analysis/x86_analysis.hpp:55]()

## Evidence JSON
Evidence JSON refers to the JSON serialization format used to store and exchange analysis evidence collected by Chernobog. This format allows for structured representation of runtime events, native proofs, and other analysis results, making them inspectable and replayable. Examples include `VMP_TYPED_PREDICATES_EVIDENCE.json` and `VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json` [docs/VMP_TYPED_PREDICATES_EVIDENCE.json](), [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json]().

Sources:
* [docs/VMP_TYPED_PREDICATES_EVIDENCE.json]()
* [docs/VMP_SINGLE_READ_CORROBORATION_EVIDENCE.json]()

## Capture Archive
A capture archive is a collection of data and evidence generated during an analysis run, typically for testing or documentation purposes. These archives often include IDA database snapshots, evidence JSON files, and other relevant outputs. The `docs/` directory contains examples of such archives, like those referenced in `VMP_IMPLEMENTATION.md` [docs/VMP_IMPLEMENTATION.md:15]().

Sources:
* [docs/VMP_IMPLEMENTATION.md:15]()

## Code Entity to Concept Mapping

The following diagram illustrates the relationship between some of the natural language concepts defined above and their corresponding code entities within the Chernobog codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        VMPConcept["VMP (VMProtect)"]
        HikariConcept["Hikari (LLVM Obfuscation)"]
        MorokConcept["Morok (Obfuscation)"]
        MBAConcept["MBA (Microcode-Based Analysis)"]
        NativeProofConcept["Native Proof"]
        ProofReceiptConcept["Proof Receipt"]
        OwnerlessRegionConcept["Ownerless Region"]
        GetPCCGadgetConcept["Get-PC Gadget"]
        StackTransferConcept["Stack Transfer"]
        OpaquePredicateConcept["Opaque Predicate"]
        DeflatteningConcept["Deflattening"]
        RaxConcept["rax (Emulator)"]
        EmuDriverConcept["EmuDriver"]
        TargetEvidenceConcept["TargetEvidence"]
        BoundedDataflowConcept["Bounded Dataflow"]
        RuleVerifierConcept["Rule Verifier"]
        MopKeyConcept["MopKey"]
    end

    subgraph "Code Entities"
        VMPImplDoc["docs/VMP_IMPLEMENTATION.md"]
        HikariCFG["src/deobf/handlers/hikari_cfg.h"]
        MorokImplDoc["docs/VMP_MOROK_ENTRY_CONTROL.md"]
        DeobfMain["src/deobf/deobf_main.h"]
        ProofReceiptHpp["src/ida_analysis/proof_receipt.hpp"]
        X86AnalysisHpp["src/ida_analysis/x86_analysis.hpp::analyze_x86_region"]
        GetPCIdaCpp["src/ida_analysis/get_pc_ida.cpp"]
        NativeClassifierHpp["src/ida_analysis/native_classifier.hpp::classify_push_return"]
        NativeOpaque["src/deobf/handlers/native_opaque.h"]
        PatternMatch["src/deobf/analysis/pattern_match.h"]
        CmakeRax["CMakeLists.txt::vendor/rax"]
        EmuDriverHpp["src/hybrid/emu_driver.hpp"]
        EvidenceViewHpp["src/hybrid/evidence_view.hpp"]
        BoundedDataflowH["src/common/bounded_dataflow.h"]
        RuleVerifierH["src/deobf/rules/rule_verifier.h"]
        AstH["src/deobf/ast.h::MopKey"]
    end

    VMPConcept --> VMPImplDoc
    HikariConcept --> HikariCFG
    MorokConcept --> MorokImplDoc
    MBAConcept --> DeobfMain
    NativeProofConcept --> ProofReceiptHpp
    ProofReceiptConcept --> ProofReceiptHpp
    OwnerlessRegionConcept --> X86AnalysisHpp
    GetPCCGadgetConcept --> GetPCIdaCpp
    StackTransferConcept --> NativeClassifierHpp
    OpaquePredicateConcept --> NativeOpaque
    DeflatteningConcept --> PatternMatch
    RaxConcept --> CmakeRax
    EmuDriverConcept --> EmuDriverHpp
    TargetEvidenceConcept --> EvidenceViewHpp
    BoundedDataflowConcept --> BoundedDataflowH
    RuleVerifierConcept --> RuleVerifierH
    MopKeyConcept --> AstH
```

Sources:
* [docs/VMP_IMPLEMENTATION.md]()
* [src/deobf/handlers/hikari_cfg.h]()
* [docs/VMP_MOROK_ENTRY_CONTROL.md]()
* [src/deobf/deobf_main.h]()
* [src/ida_analysis/proof_receipt.hpp]()
* [src/ida_analysis/x86_analysis.hpp:128-129]()
* [src/ida_analysis/get_pc_ida.cpp]()
* [src/ida_analysis/native_classifier.hpp]()
* [src/deobf/handlers/native_opaque.h]()
* [src/deobf/analysis/pattern_match.h]()
* [CMakeLists.txt:99-150]()
* [src/hybrid/emu_driver.hpp]()
* [src/hybrid/evidence_view.hpp]()
* [src/common/bounded_dataflow.h]()
* [src/deobf/rules/rule_verifier.h]()
* [src/deobf/ast.h]()

## Data Flow for Native Analysis Engine

The following diagram illustrates the high-level data flow within Chernobog's native analysis engine, particularly how it processes instructions and generates facts.

```mermaid
graph TD
    IDA_DB["IDA Database (IDB)"] -->|Instruction Bytes, Metadata| NativeAnalysisEngine["NativeAnalysisEngine (src/ida_analysis/native_engine.hpp)"]
    NativeAnalysisEngine -->|Decodes Instruction| X86Analysis["x86_analysis.cpp"]
    X86Analysis -->|Abstract Interpretation| X86Abstract["x86_abstract.h"]
    X86Abstract -->|Bounded Dataflow| BoundedDataflow["bounded_dataflow.h"]
    BoundedDataflow -->|Generates Facts (Flags, Registers, Memory)| NativeProof["Native Proof"]
    NativeProof -->|Persisted with Receipt| ProofReceipt["Proof Receipt (src/ida_analysis/proof_receipt.hpp)"]
    NativeAnalysisEngine -->|Classifies Stack Transfers| NativeClassifier["native_classifier.hpp"]
    NativeAnalysisEngine -->|Recovers Get-PC Gadgets| GetPCIda["get_pc_ida.hpp"]
    NativeAnalysisEngine -->|Analyzes Ownerless Regions| X86AnalysisRegion["x86_analysis.hpp::analyze_x86_region"]
    NativeProof -->|Updates IDB (Edges, Comments)| IDA_DB
    X86AnalysisRegion -->|Generates Region Facts| EvidenceJSON["Evidence JSON"]
    EvidenceJSON -->|Stored in Capture Archive| CaptureArchive["Capture Archive"]

    style IDA_DB fill:#f9f,stroke:#333,stroke-width:2px
    style NativeAnalysisEngine fill:#bbf,stroke:#333,stroke-width:2px
    style X86Analysis fill:#ccf,stroke:#333,stroke-width:1px
    style X86Abstract fill:#ddf,stroke:#333,stroke-width:1px
    style BoundedDataflow fill:#eef,stroke:#333,stroke-width:1px
    style NativeProof fill:#afa,stroke:#333,stroke-width:2px
    style ProofReceipt fill:#afa,stroke:#333,stroke-width:1px
    style NativeClassifier fill:#ccf,stroke:#333,stroke-width:1px
    style GetPCIda fill:#ccf,stroke:#333,stroke-width:1px
    style X86AnalysisRegion fill:#ccf,stroke:#333,stroke-width:1px
    style EvidenceJSON fill:#ffc,stroke:#333,stroke-width:1px
    style CaptureArchive fill:#ffc,stroke:#333,stroke-width:1px
```

Sources:
* [src/ida_analysis/native_engine.hpp]()
* [src/ida_analysis/x86_analysis.cpp]()
* [src/common/x86_abstract.h]()
* [src/common/bounded_dataflow.h]()
* [src/ida_analysis/proof_receipt.hpp]()
* [src/ida_analysis/native_classifier.hpp]()
* [src/ida_analysis/get_pc_ida.hpp]()
* [src/ida_analysis/x86_analysis.hpp:128-129]()