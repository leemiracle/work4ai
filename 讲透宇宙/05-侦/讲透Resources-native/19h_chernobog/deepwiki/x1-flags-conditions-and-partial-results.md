<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · extra page Flags, Conditions and Partial Results · fetched 2026-11-16 -->

# 2.1.2. Flags, Conditions and Partial Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_ACCUMULATOR_EXTENSIONS.md](docs/VMP_ACCUMULATOR_EXTENSIONS.md)
- [docs/VMP_ACCUMULATOR_EXTENSIONS_EVIDENCE.json](docs/VMP_ACCUMULATOR_EXTENSIONS_EVIDENCE.json)
- [docs/VMP_CONDITION_LIFECYCLE.md](docs/VMP_CONDITION_LIFECYCLE.md)
- [docs/VMP_CONDITION_LIFECYCLE_EVIDENCE.json](docs/VMP_CONDITION_LIFECYCLE_EVIDENCE.json)
- [docs/VMP_MULTIPLY_FLAGS.md](docs/VMP_MULTIPLY_FLAGS.md)
- [docs/VMP_MULTIPLY_FLAGS_EVIDENCE.json](docs/VMP_MULTIPLY_FLAGS_EVIDENCE.json)
- [docs/VMP_PARTIAL_LOGIC.md](docs/VMP_PARTIAL_LOGIC.md)
- [docs/VMP_PARTIAL_LOGIC_CAPTURE.json.gz](docs/VMP_PARTIAL_LOGIC_CAPTURE.json.gz)
- [docs/VMP_PARTIAL_STATUS.md](docs/VMP_PARTIAL_STATUS.md)
- [docs/VMP_PARTIAL_STATUS_CAPTURE.json.gz](docs/VMP_PARTIAL_STATUS_CAPTURE.json.gz)
- [docs/VMP_RELATIONAL_CONDITIONS.md](docs/VMP_RELATIONAL_CONDITIONS.md)
- [docs/VMP_RELATIONAL_CONDITIONS_EVIDENCE.json](docs/VMP_RELATIONAL_CONDITIONS_EVIDENCE.json)
- [docs/VMP_UNDEFINED_ENCODING.md](docs/VMP_UNDEFINED_ENCODING.md)
- [docs/VMP_UNDEFINED_ENCODING_CAPTURE.json.gz](docs/VMP_UNDEFINED_ENCODING_CAPTURE.json.gz)
- [docs/VMP_UNDEFINED_ENCODING_EVIDENCE.json](docs/VMP_UNDEFINED_ENCODING_EVIDENCE.json)
- [docs/VMP_UNDEFINED_RESULTS.md](docs/VMP_UNDEFINED_RESULTS.md)
- [docs/VMP_UNDEFINED_RESULTS_CAPTURE.json.gz](docs/VMP_UNDEFINED_RESULTS_CAPTURE.json.gz)
- [docs/VMP_UNDEFINED_RESULTS_EVIDENCE.json](docs/VMP_UNDEFINED_RESULTS_EVIDENCE.json)
- [src/vm/native_undefined.hpp](src/vm/native_undefined.hpp)
- [tests/ida_branch_feasibility_probe.py](tests/ida_branch_feasibility_probe.py)
- [tests/ida_condition_lifecycle_probe.py](tests/ida_condition_lifecycle_probe.py)
- [tests/ida_multiply_probe.py](tests/ida_multiply_probe.py)
- [tests/ida_partial_logic_probe.py](tests/ida_partial_logic_probe.py)
- [tests/ida_partial_status_probe.py](tests/ida_partial_status_probe.py)
- [tests/ida_relational_conditions_probe.py](tests/ida_relational_conditions_probe.py)
- [tests/ida_sign_extension_probe.py](tests/ida_sign_extension_probe.py)
- [tests/native_undefined_encoding_replay.cpp](tests/native_undefined_encoding_replay.cpp)
- [tests/run_branch_feasibility.py](tests/run_branch_feasibility.py)
- [tests/run_condition_lifecycle.py](tests/run_condition_lifecycle.py)
- [tests/run_multiply.py](tests/run_multiply.py)
- [tests/run_relational_conditions.py](tests/run_relational_conditions.py)
- [tests/run_sign_extension.py](tests/run_sign_extension.py)
- [tests/verify_native_undefined_encoding.py](tests/verify_native_undefined_encoding.py)
- [tests/verify_partial_logic_archive.py](tests/verify_partial_logic_archive.py)
- [tests/verify_partial_status_archive.py](tests/verify_partial_status_archive.py)
- [tests/vmp_native/multiply.cpp](tests/vmp_native/multiply.cpp)
- [tests/vmp_native/multiply_asm.c](tests/vmp_native/multiply_asm.c)
- [tests/vmp_native/partial_logic.S](tests/vmp_native/partial_logic.S)
- [tests/vmp_native/partial_logic_main.c](tests/vmp_native/partial_logic_main.c)
- [tests/vmp_native/partial_status.S](tests/vmp_native/partial_status.S)
- [tests/vmp_native/partial_status_main.c](tests/vmp_native/partial_status_main.c)
- [tests/vmp_native/sign_extension.c](tests/vmp_native/sign_extension.c)
- [tests/vmp_native/sign_extension_asm.c](tests/vmp_native/sign_extension_asm.c)

</details>



This page details how Chernobog handles CPU flags, evaluates relational conditions, determines branch feasibility, and encodes partial or undefined results during x86 abstract interpretation. It covers the implementation of per-flag facts, the mechanisms for deriving relational conditions, and how the system manages the propagation of uncertainty.

## Per-Flag Facts and Relational Conditions

Chernobog's x86 abstract interpretation engine tracks the state of individual CPU flags (like ZF, SF, PF, CF, OF, AF) to enable precise analysis of conditional operations. This is crucial for understanding control flow and data dependencies in obfuscated binaries. The system derives these flag states from the results of arithmetic and logical operations, even when only partial information about the operands is available.

For example, the `docs/VMP_PARTIAL_STATUS.md` document describes how the system determines the state of ZF (Zero Flag), SF (Sign Flag), and PF (Parity Flag) from partially known logical results.
- ZF is considered false if any known bit in the result is non-zero. It's true if all bits are known zero. Otherwise, it remains unknown [docs/VMP_PARTIAL_STATUS.md:10-11]().
- SF equals the sign bit if that bit is known [docs/VMP_PARTIAL_STATUS.md:12]().
- PF equals the even parity of the low byte if all eight low bits are known [docs/VMP_PARTIAL_STATUS.md:13]().

These rules are applied after register transfers for instructions like `AND`, `OR`, and `XOR` [docs/VMP_PARTIAL_STATUS.md:15](). The `TEST reg, immediate` instruction applies the immediate mask to a copy of the source, while `TEST reg, reg` reads the slice without writing it [docs/VMP_PARTIAL_STATUS.md:16-17](). CF and OF are cleared, and AF remains unknown [docs/VMP_PARTIAL_STATUS.md:18-19]().

The `tests/vmp_native/partial_status.S` assembly code provides native fixtures for testing these partial status flag derivations. For instance, `ps_or_nonzero` [tests/vmp_native/partial_status.S:25-28]() and `ps_or_sign` [tests/vmp_native/partial_status.S:30-33]() demonstrate how `OR` operations can fix the nonzero and sign flags, respectively.

The `tests/ida_relational_conditions_probe.py` script is used to verify the universal condition facts and their revocation. It defines various test cases for relational conditions, such as `be_true`, `a_false`, `l_true`, etc., across different instruction families like `branch`, `set`, `move`, and `memory` [tests/ida_relational_conditions_probe.py:38-40](). The `verify` function in this script checks if the scalar condition is admitted, if the literal predicate oracle is correct, and if the universal basis is correctly identified [tests/ida_relational_conditions_probe.py:144-176]().

### Relational Condition Verification Flow

The verification process for relational conditions involves several steps:

1.  **Symbol Resolution**: The `symbol` function [tests/ida_relational_conditions_probe.py:63-68]() resolves the address of fixture symbols in the IDA database.
2.  **API Call**: The `api` function [tests/ida_relational_conditions_probe.py:71-74]() calls Chernobog's IDC API functions (e.g., `chernobog_native_evidence` or `chernobog_native_region_facts`) to retrieve analysis results.
3.  **Function Restoration**: The `restore_owner` function [tests/ida_relational_conditions_probe.py:83-101]() ensures that the IDA database correctly identifies function boundaries and decodes instructions, especially for cases where auto-analysis might misclassify invalid instructions as data.
4.  **Inspection**: The `inspect_owner` function [tests/ida_relational_conditions_probe.py:104-125]() identifies the relevant conditional instruction (e.g., `setcc`, `cmovcc`, or conditional jump) within the function.
5.  **Verification Logic**: The `verify` function [tests/ida_relational_conditions_probe.py:144-201]() then checks various properties of the analysis results, such as:
    *   **Scalar condition admission**: Whether the condition is recognized and processed.
    *   **Literal predicate oracle**: Whether the derived truth value (true/false) matches the expected outcome.
    *   **Universal basis**: Whether the condition's basis is correctly identified as "universal-alternatives" and not widened.
    *   **Flag knowledge**: Whether no common decisive bits are fabricated for the flags involved.
    *   **Dependency coverage**: For owned code, whether the original graph dependencies are covered.
    *   **Branch publication**: For branch instructions, whether the exact target is published.
    *   **Byte assignment**: For `setcc` instructions, whether the correct byte value and width are assigned.

```mermaid
graph TD
    A[Start] --> B{Resolve Fixture Symbol};
    B --> C{Call Chernobog IDC API};
    C --> D{Restore Function Ownership in IDA};
    D --> E{Inspect Conditional Instruction};
    E --> F{Verify Scalar Condition Admission};
    F --> G{Verify Literal Predicate Oracle};
    G --> H{Verify Universal Basis};
    H --> I{Verify Flag Knowledge};
    I --> J{Verify Dependency Coverage (Owned)};
    J --> K{Verify Branch Publication (Branches)};
    K --> L{Verify Byte Assignment (SETcc)};
    L --> M[End Verification];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
**Relational Condition Verification Flow**
Sources: [tests/ida_relational_conditions_probe.py:63-68](), [tests/ida_relational_conditions_probe.py:71-74](), [tests/ida_relational_conditions_probe.py:83-101](), [tests/ida_relational_conditions_probe.py:104-125](), [tests/ida_relational_conditions_probe.py:144-201]()

## Branch Feasibility

Branch feasibility analysis determines which paths in a conditional branch are possible given the current abstract state. Chernobog uses this to prune infeasible paths, simplifying the control flow graph and focusing analysis on relevant code.

The `tests/ida_branch_feasibility_probe.py` script compares universal branch filtering with independent literal destinations. It defines various conditional branch cases, such as `bf_o_true`, `bf_no_false`, `bf_memory_true`, and `bf_stack_false` [tests/ida_branch_feasibility_probe.py:26-53]().

The `verify` function in this script checks:
*   **One current transfer**: Ensures that exactly one transfer is identified for the branch [tests/ida_branch_feasibility_probe.py:123-126]().
*   **Scalar admission**: Checks if the scalar condition is admitted [tests/ida_branch_feasibility_probe.py:135]().
*   **Independent destination**: Verifies that the target address matches the expected literal destination [tests/ida_branch_feasibility_probe.py:137-139]().
*   **Containing set**: Confirms that the target cover values include the expected labels [tests/ida_branch_feasibility_probe.py:150-153]().
*   **Complete normal-completion scope**: Asserts that the target cover is complete, has no unknown inputs, and its scope description is accurate [tests/ida_branch_feasibility_probe.py:154-159]().
*   **Current supporting bytes**: Checks if the supporting bytes for the target cover are correctly identified and match the actual instruction bytes [tests/ida_branch_feasibility_probe.py:160-168]().
*   **Balanced transfer pair**: For unique transfers, verifies that the stack delta is zero [tests/ida_branch_feasibility_probe.py:171]().
*   **Original code retention**: For owned code, ensures that all original code is retained as dependencies [tests/ida_branch_feasibility_probe.py:172-175]().
*   **Exact source basis**: Identifies the basis of the target (e.g., "stack-definition", "memory-definition", "register-definition") [tests/ida_branch_feasibility_probe.py:176-180]().

The `mutations` function [tests/ida_branch_feasibility_probe.py:190-214]() demonstrates how patching an instruction (e.g., changing `AND` to `LOCK TEST`) immediately revokes old proofs and triggers recomputation of new ones, highlighting the dynamic nature of the analysis.

## Partial Status and Logic

Chernobog's abstract interpretation can handle situations where only partial information about data is available. This is particularly important for obfuscated code where values might be partially known or derived from complex operations.

The `docs/VMP_PARTIAL_LOGIC.md` document describes how the system handles status flags from partially known logical results. It highlights that the system can derive ZF, SF, and PF even when the entire result slice is not exact [docs/VMP_PARTIAL_LOGIC.md:3-4]().

The `tests/vmp_native/partial_logic.S` assembly code provides native fixtures for testing partial logic. For example, `pl_or_chain` and `pl_xor_chain` demonstrate how chained logical operations can still yield known flag states.

The `tests/ida_partial_status_probe.py` script inspects live partial-result status facts in fresh x86 IDA databases. It defines `POSITIVE` cases where partial status proofs are expected (e.g., `ps_or_nonzero`, `ps_and_sign`) and `NEGATIVE` cases where they are not (e.g., `ps_or_unknown`, `ps_test_unknown`) [tests/ida_partial_status_probe.py:19-29](). The `inspect` function [tests/ida_partial_status_probe.py:40-43]() calls `chernobog_native_evidence` to retrieve the analysis results. The script then verifies that the expected number of `setcc-value` proofs with `native-proof` truth and `fresh` status are found [tests/ida_partial_status_probe.py:73-82]().

```mermaid
graph TD
    A[Instruction Execution] --> B{Partial Result Generated};
    B --> C{Evaluate ZF};
    B --> D{Evaluate SF};
    B --> E{Evaluate PF};
    C{ZF} --> C1{Known Non-Zero Bits?};
    C1 -- Yes --> C2[ZF = False];
    C1 -- No --> C3{All Bits Known Zero?};
    C3 -- Yes --> C4[ZF = True];
    C3 -- No --> C5[ZF = Unknown];
    D{SF} --> D1{Sign Bit Known?};
    D1 -- Yes --> D2[SF = Sign Bit];
    D1 -- No --> D3[SF = Unknown];
    E{PF} --> E1{All Low 8 Bits Known?};
    E1 -- Yes --> E2[PF = Even Parity];
    E1 -- No --> E3[PF = Unknown];
    C2 --> F[Propagate Flag State];
    C4 --> F;
    C5 --> F;
    D2 --> F;
    D3 --> F;
    E2 --> F;
    E3 --> F;
```
**Partial Flag Derivation Flow**
Sources: [docs/VMP_PARTIAL_STATUS.md:10-13]()

## Undefined Results Encoding

Chernobog explicitly handles undefined results to prevent incorrect conclusions from propagating through the analysis. This is crucial for maintaining the soundness of the abstract interpretation.

The `src/vm/native_undefined.hpp` header defines structures and functions for managing undefined effects and slices.
*   `NativeUndefinedEffect` [src/vm/native_undefined.hpp:36-46]() describes the effects of an instruction, including which registers and flags are read, written, replaced, or become undefined.
*   `NativeUndefinedStep` [src/vm/native_undefined.hpp:47-50]() combines an `NativeUndefinedEffect` with the state of unknown registers and flags.
*   `NativeUndefinedSlice` [src/vm/native_undefined.hpp:51-55]() represents a sequence of `NativeUndefinedStep`s.

The `certify_native_undefined_slice` function [src/vm/native_undefined.hpp:67-137]() is a core component for certifying slices of instructions where undefined values are tracked. It takes an entry point, a destination register, and a `decode` function (which provides `NativeUndefinedEffect` for each instruction) to build a `NativeUndefinedSlice`. This function ensures that:
*   The first instruction is a specific `BSWAP16` encoding [src/vm/native_undefined.hpp:62-63]().
*   The `decode` function completely describes every subsequent effect and rejects control choices, traps, and unrepresented state [src/vm/native_undefined.hpp:63-64]().
*   Undefined GPR values only influence private register/flag intermediates and never an address, memory write, control decision, or surviving output [src/vm/native_undefined.hpp:34-35]().

The `native_undefined_encoding_supported` function [src/vm/native_undefined.hpp:13-31]() checks if a given instruction encoding is supported for undefined effect inventory. It filters out complex or unsupported opcodes and prefixes to ensure the analysis remains bounded and sound.

The `docs/VMP_UNDEFINED_RESULTS.md` document further elaborates on the encoding of undefined results. It states that the system tracks the propagation of undefined values through registers and flags. For example, if a register involved in an operation is undefined, the result of that operation might also become undefined, or certain flags might become unknown.

```mermaid
graph TD
    A[Instruction Bytes] --> B{native_undefined_encoding_supported};
    B -- Supported --> C{decode(pc) -> NativeUndefinedEffect};
    C --> D{certify_native_undefined_slice};
    D -- Valid Slice --> E[NativeUndefinedSlice];
    D -- Invalid Slice --> F[Empty Slice / Error];

    subgraph NativeUndefinedEffect
        G[address]
        H[next]
        I[bytes]
        J[reads]
        K[writes]
        L[replaces]
        M[undefined_registers]
        N[nondeterministic_registers]
        O[addresses]
        P[observable]
        Q[flag_reads]
        R[flag_writes]
        S[flag_constants]
        T[flag_undefined]
        U[conditional]
        V[may_preserve_flags]
    end

    C --> G; C --> H; C --> I; C --> J; C --> K; C --> L; C --> M; C --> N; C --> O; C --> P; C --> Q; C --> R; C --> S; C --> T; C --> U; C --> V;
```
**Undefined Results Encoding Flow**
Sources: [src/vm/native_undefined.hpp:13-31](), [src/vm/native_undefined.hpp:36-46](), [src/vm/native_undefined.hpp:67-137]()

---

