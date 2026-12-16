<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · extra page Audit: Argument Provenance Bug Finder · fetched 2026-11-16 -->

# Audit: Argument Provenance Bug Finder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/aarch64.rs](src/analysis/aarch64.rs)
- [src/analysis/audit.rs](src/analysis/audit.rs)
- [src/analysis/flirt.rs](src/analysis/flirt.rs)
- [src/listing.rs](src/listing.rs)

</details>


This page details the implementation of the argument provenance bug finder, a security analysis feature within the `knife` codebase. Its purpose is to identify potentially exploitable patterns in how arguments are passed to sensitive API calls, going beyond simply listing all call sites. The analysis focuses on tracing the origin of arguments to determine if they are attacker-controlled, derived from suspicious computations, or otherwise indicative of a vulnerability. This feature is implemented in the `src/analysis/audit.rs` module [src/analysis/audit.rs:1-16]().

## Overview of `audit::run`
The primary entry point for the argument provenance bug finder is the `audit::run` function [src/analysis/audit.rs:147-147](). This function orchestrates the entire analysis process. It first checks if the architecture is x86 or x86-64, as the provenance walk is currently x86-specific [src/analysis/audit.rs:149-152](). If not, it returns an empty list of findings.

The `run` function then identifies reachable functions within the binary [src/analysis/audit.rs:154-154](). This is crucial for scoring findings, as a bug in an unreachable function is less severe. It iterates through all functions and their basic blocks, examining each instruction. For instructions that are calls, it attempts to resolve the call target to a bare API name [src/analysis/audit.rs:160-162]().

The core logic involves:
1. **Identifying interesting API calls**: Using the `checks` function [src/analysis/audit.rs:41-64](), it determines which arguments of a given API call are relevant for security analysis (e.g., format string arguments, allocation sizes, copy lengths).
2. **Backward Provenance Walk**: For each interesting argument, a backward data-flow walk is performed to trace its origin.
3. **Origin Classification**: The origin of the argument is classified into categories like `Fixed`, `Dynamic`, `Argument`, `External`, `Multiply`, `Subtract`, `Constant`, `Stack`, or `Unknown` [src/analysis/audit.rs:100-124]().
4. **Finding Patterns**: Based on the argument's origin and the type of check, specific bug patterns are identified.
5. **Severity and Reachability Scoring**: Each identified `Finding` [src/analysis/audit.rs:79-98]() is assigned a severity score and marked as reachable or not.

### `audit::run` Data Flow
The following diagram illustrates the high-level data flow within the `audit::run` function.

```mermaid
graph TD
    A[Start audit::run] --> B{Is Arch X86/X86_64?};
    B -- No --> C[Return Empty Findings];
    B -- Yes --> D[Get Reachable Functions];
    D --> E[Iterate Functions];
    E --> F[Iterate Basic Blocks];
    F --> G[Iterate Instructions];
    G --> H{Is Instruction a Call?};
    H -- No --> G;
    H -- Yes --> I[Resolve Call Target to API Name];
    I --> J[Get Checks for API (checks())];
    J --> K[For each Check];
    K --> L[Perform Backward Provenance Walk];
    L --> M[Classify Argument Origin];
    M --> N[Identify Finding Pattern];
    N --> O[Create Finding (severity, reachability, trail)];
    O --> P[Add Finding to Results];
    P --> K;
    K --> G;
    G --> F;
    F --> E;
    E --> Q[Return Findings];
```
Sources:
- [src/analysis/audit.rs:147-162]()

## Check Rules
The `Check` enum [src/analysis/audit.rs:29-39]() defines the types of arguments to inspect for potential vulnerabilities. These include:
*   `Format(u8)`: A format-string argument, where the `u8` is the 1-based C argument index. Suspicious if not a fixed constant.
*   `AllocSize(u8)`: An allocation size argument, suspicious if computed by multiplication.
*   `CopySize(u8)`: A copy length argument, suspicious if computed by subtraction or multiplication.
*   `Unbounded`: Indicates a copy operation with no length argument, implying a potential buffer overflow.

The `checks` function [src/analysis/audit.rs:41-64]() maps API names to a slice of `Check` rules. For example, `printf` is checked for `Format(1)`, `malloc` for `AllocSize(1)`, and `strcpy` for `Unbounded`. Some APIs, like `sprintf`, can have multiple checks associated with them.

The `source_arg` function [src/analysis/audit.rs:71-77]() is used for specific string copy functions to identify the source argument, which helps in determining if the source is a constant or attacker-controlled.

## Backward Provenance Walk
The backward provenance walk is a data-flow analysis that traces the origin of a register's value. It is bounded, meaning it stops at certain points (like calls) and follows specific instruction types.

The walk is implemented by the `walk_provenance` function [src/analysis/audit.rs:200-200](). It takes the current instruction, the register to trace, the current function, and the analysis context as input. It uses a `VecDeque` to manage the instructions to visit and a `BTreeSet` to keep track of visited instructions to prevent infinite loops.

The core of the walk involves:
1.  **Decoding Instructions**: It uses `iced_x86::Decoder` to decode instructions [src/analysis/audit.rs:209-210]().
2.  **Register Tracking**: It identifies instructions that write to the target register (`OpAccess::Write`) [src/analysis/audit.rs:217-217]().
3.  **Following Data Flow**:
    *   **Copies**: If a `MOV` instruction copies a value from another register, the walk continues with the source register [src/analysis/audit.rs:226-230]().
    *   **Arithmetic Operations**: Instructions like `IMUL` (multiply) or `SUB` (subtract) are noted as specific `Origin` types [src/analysis/audit.rs:231-238]().
    *   **Loads**: `MOV` instructions that load from memory are classified as `Dynamic` [src/analysis/audit.rs:239-241]().
    *   **LEA**: `LEA` instructions are analyzed to determine if they point to fixed addresses (`Fixed`) or stack locations (`Stack`) [src/analysis/audit.rs:242-250]().
    *   **Constants**: `MOV` instructions with immediate operands are classified as `Constant` [src/analysis/audit.rs:251-253]().
4.  **Control Flow**: The walk follows predecessor basic blocks to trace values across control flow paths [src/analysis/audit.rs:260-264]().
5.  **Call Boundaries**: The walk stops at call instructions, as values passed across calls are considered `Argument` or `External` [src/analysis/audit.rs:265-267]().

The `walk_provenance` function returns a `BTreeSet<Origin>` representing the set of possible origins for the register's value, along with a `Vec<u64>` trail of addresses visited during the walk.

## Origin Classification
The `Origin` enum [src/analysis/audit.rs:100-124]() categorizes where a register's value might have come from. This classification is central to identifying bug patterns.

*   `Fixed`: A fixed address, typically from `lea reg, [rip+k]` or `mov reg, imm`. Not attacker-controlled.
*   `Dynamic`: Loaded from memory or copied from another register; a runtime value.
*   `Argument`: Inherited from the function's calling convention arguments.
*   `External`: A return value from an API that introduces process-external input (e.g., `getenv`, `read`). The `external_return` function [src/analysis/audit.rs:128-145]() lists such APIs.
*   `Multiply`: Produced by a multiplication or left shift.
*   `Subtract`: Produced by a subtraction.
*   `Constant`: A small constant immediate.
*   `Stack`: A pointer into the stack frame (`lea reg, [rsp+k]` / `[rbp-k]`).
*   `Unknown`: No defining instruction was found in the block before the call.

## Finding Patterns and Severity/Reachability Scoring
After the provenance walk, the identified `Origin`s are used to match against known bug patterns. Each pattern results in a `Finding` struct [src/analysis/audit.rs:79-98](), which includes:
*   `addr`: Address of the calling instruction.
*   `func`: Name of the function containing the call.
*   `api`: The API being called.
*   `pattern`: A kebab-case ID for the bug pattern (e.g., `format-string-dynamic`, `alloc-size-multiply`).
*   `severity`: An integer score (3 = exploitable, 2 = worth a close look, 1 = context worth knowing).
*   `detail`: A human-readable explanation of the finding.
*   `reachable`: A boolean indicating if the call site is reachable from an entry point or export.
*   `trail`: A list of instruction addresses that formed the provenance path.

The `reachable_functions` function [src/analysis/audit.rs:154-154]() (not shown in provided code, but implied by usage) determines which functions are reachable. This information is used to set the `reachable` field in the `Finding`.

The `audit::run` function contains the logic for matching `Origin`s to `Finding` patterns. For example:
*   **Format String Vulnerabilities**: If a `Format` argument has a `Dynamic` or `External` origin, it's flagged as `format-string-dynamic` with high severity [src/analysis/audit.rs:300-306](). If it's `Argument`, it's `format-string-argument` with medium severity [src/analysis/audit.rs:307-312]().
*   **Allocation Size Issues**: If an `AllocSize` argument has a `Multiply` origin, it's `alloc-size-multiply` [src/analysis/audit.rs:314-319]().
*   **Copy Size Issues**: A `CopySize` argument with `Subtract` or `Multiply` origin is `copy-size-arithmetic` [src/analysis/audit.rs:321-326]().
*   **Unbounded Copies**: For `Unbounded` checks, if the destination is `Stack` and the source is `Dynamic` or `External`, it's a `stack-overflow` [src/analysis/audit.rs:330-336](). If the source is `Fixed` (e.g., a constant string), it's `unbounded-copy-fixed-source` [src/analysis/audit.rs:337-342]().

### Finding Pattern and Severity Logic
```mermaid
graph TD
    A[Check Type] --> B{Origin Classification};

    subgraph Format String Checks
        B -- Format(arg_idx) --> FSD[Origin: Dynamic/External];
        FSD --> FSDP["Pattern: format-string-dynamic"];
        FSDP --> FSDS[Severity: 3];

        B -- Format(arg_idx) --> FSA[Origin: Argument];
        FSA --> FSAP["Pattern: format-string-argument"];
        FSAP --> FSAS[Severity: 2];
    end

    subgraph Allocation Size Checks
        B -- AllocSize(arg_idx) --> ASM[Origin: Multiply];
        ASM --> ASMP["Pattern: alloc-size-multiply"];
        ASMP --> ASMS[Severity: 2];
    end

    subgraph Copy Size Checks
        B -- CopySize(arg_idx) --> CSA[Origin: Subtract/Multiply];
        CSA --> CSAP["Pattern: copy-size-arithmetic"];
        CSAP --> CSAS[Severity: 2];
    end

    subgraph Unbounded Copy Checks
        B -- Unbounded --> UCD[Dest: Stack, Source: Dynamic/External];
        UCD --> UCDP["Pattern: stack-overflow"];
        UCDP --> UCDS[Severity: 3];

        B -- Unbounded --> UCF[Dest: Stack, Source: Fixed];
        UCF --> UCFP["Pattern: unbounded-copy-fixed-source"];
        UCFP --> UCFS[Severity: 1];
    end

    style FSD fill:#f9f,stroke:#333,stroke-width:2px
    style FSA fill:#f9f,stroke:#333,stroke-width:2px
    style ASM fill:#f9f,stroke:#333,stroke-width:2px
    style CSA fill:#f9f,stroke:#333,stroke-width:2px
    style UCD fill:#f9f,stroke:#333,stroke-width:2px
    style UCF fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [src/analysis/audit.rs:29-39]()
- [src/analysis/audit.rs:41-64]()
- [src/analysis/audit.rs:79-98]()
- [src/analysis/audit.rs:100-124]()
- [src/analysis/audit.rs:128-145]()
- [src/analysis/audit.rs:300-342]()

---

