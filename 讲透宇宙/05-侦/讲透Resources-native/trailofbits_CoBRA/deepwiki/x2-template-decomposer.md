<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/CoBRA · extra page Template Decomposer · fetched 2026-11-16 -->

# Template Decomposer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/CMakeLists.txt](dependencies/CMakeLists.txt)
- [dependencies/abseil.cmake](dependencies/abseil.cmake)
- [include/cobra/core/TemplateDecomposer.h](include/cobra/core/TemplateDecomposer.h)
- [lib/core/TemplateDecomposer.cpp](lib/core/TemplateDecomposer.cpp)
- [test/core/test_template_decomposer.cpp](test/core/test_template_decomposer.cpp)
- [test/verify/test_cob_core_candidate_diagnostic.cpp](test/verify/test_cob_core_candidate_diagnostic.cpp)

</details>



The **Template Decomposer** is a high-performance, meet-in-the-middle search engine designed to express an arbitrary MBA function as a composition of "atoms" (basic arithmetic and bitwise primitives). It operates on the `kSignatureState` and `kCoreCandidate` pipelines, providing a fallback for complex expressions that defy standard linear or polynomial recovery techniques, such as those found in the QSynth-EA dataset.

Sources: `[lib/core/TemplateDecomposer.cpp:1-37]`, `[include/cobra/core/TemplateDecomposer.h:11-23]()`

---

## Overview and Search Strategy

The decomposer uses a layered search strategy to find the cheapest `Expr` that matches the target function's behavior across a set of probe points. It relies on a precomputed **Atom Pool** and uses SIMD-accelerated gate application to explore the search space.

### Meet-in-the-Middle Logic
Instead of a naive brute-force search, the decomposer uses a meet-in-the-middle approach by indexing probe-value fingerprints in a `ValMap` `[lib/core/TemplateDecomposer.cpp:74-93]()`. This allows it to solve for an unknown operand in an equation. For example, to solve $Target = A \oplus B$, where $A$ is a known atom, the engine computes $B = Target \oplus A$ and checks if $B$ exists in the precomputed pool via `ValMap::find()` `[lib/core/TemplateDecomposer.cpp:81-86]()`.

### Layered Search Depth
The search is organized into layers of increasing complexity:
1.  **Direct Match**: Checks if the target matches an atom in the pool or its negation/bitwise NOT.
2.  **Layer 1**: $Target = G(A, B)$ where $A, B$ are atoms and $G$ is a basic gate.
3.  **Layer 2**: $Target = G_{out}(A, G_{in}(B, C))$ where $A, B, C$ are atoms.
4.  **Layer 3/4**: Higher-order compositions, typically involving nested multiplications or complex bitwise-arithmetic mixes.

Sources: `[lib/core/TemplateDecomposer.cpp:205-223]`, `[include/cobra/core/TemplateDecomposer.h:11-23]()`

---

## The Atom Pool (`Populate`)

The `Populate` function generates the foundation of the search space `[lib/core/TemplateDecomposer.cpp:131-135]()`. It builds a bounded set of `Atom` structures `[lib/core/TemplateDecomposer.cpp:95-100]`, each containing an `Expr`, its `ProbeVals` (evaluation at 16 points) `[lib/core/TemplateDecomposer.cpp:41-47]`, and its `ExprCost` `[lib/core/TemplateDecomposer.cpp:3-3]`.

| Atom Category | Description |
| :--- | :--- |
| **Constants** | 0, 1, 2, and the bitmask for the current bitwidth `[lib/core/TemplateDecomposer.cpp:142-146]()`. |
| **Variables** | All $N$ variables ($x_0, x_1, \dots, x_n$) `[lib/core/TemplateDecomposer.cpp:149-153]()`. |
| **Unary Ops** | Negations (`-x`) and Bitwise NOT (`~x`) of variables `[lib/core/TemplateDecomposer.cpp:151-152]()`. |
| **Pairwise Ops** | Commutative pairs: `&`, `\|`, `^`, `+`, `*` `[lib/core/TemplateDecomposer.cpp:160-164]()`. |
| **Subtraction** | Non-commutative: $x_i - x_j$ `[lib/core/TemplateDecomposer.cpp:169-174]()`. |
| **Derived Unary** | Negation and NOT of every previously added atom `[lib/core/TemplateDecomposer.cpp:176-189]()`. |

The pool is deduplicated via `Push`, ensuring that if two different expressions yield the same `ProbeVals`, only the one with the lowest `ExprCost` is retained `[lib/core/TemplateDecomposer.cpp:113-128]()`.

Sources: `[lib/core/TemplateDecomposer.cpp:95-99]`, `[lib/core/TemplateDecomposer.cpp:112-127]`, `[lib/core/TemplateDecomposer.cpp:131-189]()`

---

## SIMD Acceleration via Google Highway

To evaluate millions of potential compositions rapidly, the decomposer uses the **Google Highway** library for SIMD (Single Instruction, Multiple Data) vectorization `[lib/core/TemplateDecomposer.cpp:17-17]`.

### Gate Evaluation and Vector Mapping
The evaluation pipeline uses `hn::ScalableTag<uint64_t>` (`D64`) to process `ProbeVals` (16 $\times$ 64-bit values) in parallel across available vector registers (`[lib/core/TemplateDecomposer.cpp:51-53]()`).

Title: "Natural Language to Code Entity Mapping: SIMD Vector Execution"
```mermaid
graph TD
    subgraph "Natural Language Concept"
        NL_SIMD["Parallel Gate Evaluation"]
        NL_VEC["16 Probe Points"]
    end

    subgraph "Code Entity Space"
        D64["hn::ScalableTag<uint64_t> (D64)"]
        PVals["struct ProbeVals : std::array<uint64_t, 16>"]
        GateApply["GateApply() / Gate Evaluation"]
    end

    NL_SIMD --> GateApply
    NL_VEC --> PVals
    PVals --> D64
    D64 --> GateApply
```
Sources: `[lib/core/TemplateDecomposer.cpp:44-54]`, `[lib/core/TemplateDecomposer.cpp:191-203]`, `[dependencies/CMakeLists.txt:23-23]()`

### Gate Inversion
For gates that are invertible (`GateInvertible(Gate g)` for XOR and ADD), the engine can "solve" for a missing operand `[lib/core/TemplateDecomposer.cpp:59-59]()`.
*   If $Target = A + B$, then $B = Target - A$.
*   If $Target = A \oplus B$, then $B = Target \oplus A$.

Sources: `[lib/core/TemplateDecomposer.cpp:52-58]`, `[lib/core/TemplateDecomposer.cpp:191-203]`, `[dependencies/CMakeLists.txt:23-23]()`

---

## Core Implementation Logic

The following diagram illustrates the relationship between the high-level search layers and the internal data structures used to track candidates, bridging natural concepts to concrete functions like `TryTemplateDecomposition()` and `Populate()`.

Title: "Code Entity Architecture: TemplateDecomposer Search Flow"
```mermaid
graph TD
    subgraph "Natural Language Concept"
        C_Start["Entrypoint Search"]
        C_Init["Build Atom Pool"]
        C_Lookup["Meet-In-The-Middle Lookup"]
    end

    subgraph "Code Entity Space"
        Start["TryTemplateDecomposition()"] --> Init["Populate()"]
        Init --> Pool["std::vector<Atom> pool"]
        Init --> VMap["ValMap map_ (absl::flat_hash_map)"]
        
        C_Lookup --> VMap
        Pool --> Direct["Direct Match Check"]
        Direct --> L1["Layer 1: Target = G(A, B)"]
        L1 --> Solve["Invert Gate: Find B"]
        Solve --> Lookup["ValMap::find()"]
        Lookup --> Verify["FullWidthCheckEval()"]
    end

    C_Start --> Start
    C_Init --> Init
    C_Lookup --> VMap
```
Sources: `[lib/core/TemplateDecomposer.cpp:225-250]`, `[lib/core/TemplateDecomposer.cpp:337-370]`, `[include/cobra/core/TemplateDecomposer.h:20-23]()`

### Key Functions and Classes

*   **`Fingerprint(const ProbeVals &v)`**: Computes a 64-bit hash of the probe results using XOR-folding and position-dependent rotation to avoid commutative cancellation `[lib/core/TemplateDecomposer.cpp:64-70]()`.
*   **`ValMap`**: Wraps an `absl::flat_hash_map` to map fingerprints to indices in the `Atom` pool `[lib/core/TemplateDecomposer.cpp:74-93]()`.
*   **`FullWidthCheckEval`**: Before accepting a candidate found via 16-point probing, this function performs a randomized 64-bit verification to guarantee equivalence `[lib/core/TemplateDecomposer.cpp:360-365]`, `[test/core/test_template_decomposer.cpp:78-80]()`.

Sources: `[lib/core/TemplateDecomposer.cpp:63-92]`, `[lib/core/TemplateDecomposer.cpp:360-365]()`

---

## Performance Optimizations and Error Handling

1.  **Bitwidth Masking**: All arithmetic operations within `Probe` and `GateApply` are masked to the target bitwidth (e.g., 8, 16, 32, or 64 bits) to ensure correct overflow behavior `[lib/core/TemplateDecomposer.cpp:135-139]()`.
2.  **Cost Gating**: The search respects a `baseline_cost`. If a potential composition is more expensive than the current best-known expression, it is discarded immediately without verification `[lib/core/TemplateDecomposer.cpp:322-325]`, `[test/core/test_template_decomposer.cpp:82-93]()`.
3.  **Variable Limits**: The decomposer is restricted to expressions with $\le 6$ variables (`kMaxVars`) to prevent exponential blowup in the atom pool `[lib/core/TemplateDecomposer.cpp:41-42]`, `[lib/core/TemplateDecomposer.cpp:315-318]()`.

### Error Handling Subcodes
When decomposition fails, it returns a `SolverResult` with specific subcodes defined in `template_decomposer::Subcode` `[lib/core/TemplateDecomposer.cpp:30-36]()`:
*   `kNoEvaluator`: The context lacked a functional evaluator (`1`) `[lib/core/TemplateDecomposer.cpp:31-31]()`.
*   `kTooManyVars`: The expression exceeded the 6-variable limit (`2`) `[lib/core/TemplateDecomposer.cpp:32-32]()`.
*   `kCostRejected`: A match was found, but it was more expensive than the baseline (`3`) `[lib/core/TemplateDecomposer.cpp:33-33]()`.
*   `kNoMatch`: No composition of atoms could reproduce the target function (`10`) `[lib/core/TemplateDecomposer.cpp:34-34]()`.

Sources: `[lib/core/TemplateDecomposer.cpp:29-36]`, `[lib/core/TemplateDecomposer.cpp:135-139]`, `[lib/core/TemplateDecomposer.cpp:315-325]()`

---

