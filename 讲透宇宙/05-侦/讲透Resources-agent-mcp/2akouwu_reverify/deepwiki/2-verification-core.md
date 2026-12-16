<!-- source: DeepWiki mcp.deepwiki.com · repo 2akouwu/reverify · page 2 Verification Core · fetched 2026-11-16 -->

# Verification Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/py.typed](reverify/py.typed)
- [reverify/tests/test_verifier.py](reverify/tests/test_verifier.py)
- [reverify/verifier.py](reverify/verifier.py)

</details>



The **Verification Core** is the deterministic anti-hallucination engine of `reverify`. Its core philosophy is replacing LLM guesswork with strict tool execution: language models propose hypotheses (claims) about a binary file, and `reverify` acts as the unyielding judge by running parsers, pattern scanners, disassemblers, emulators, and semantic analyzers against the actual bytes [reverify/verifier.py:1-36]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["LLMAgentHypothesis"] --> B["ClaimDataclass"]
    end
    subgraph CodeEntitySpace
        B --> C["Verifier_verifier.py"]
        C --> D["parse_binary_binary.py"]
        C --> E["Disassembler_disasm.py"]
        C --> F["make_emulator_emulator.py"]
        C --> G["semantic_view_semantic.py"]
    end
    C --> H["Verdict_VERIFIED_REFUTED"]
    
    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
Sources: `reverify/verifier.py:1-36`

For detailed information on specific sub-topics, refer to the respective child pages:
- [Claims, Verdicts and Address Spaces](#2.1)
- [Information-Weighted Scoring](#2.2)
- [Binary Parsing and Structural Analysis](#2.3)
- [Semantic Layer (angr)](#2.4)
- [Disassembly, Emulation and Proofs](#2.5)
- [Execution-Based Verification and Sandboxing](#2.6)

---

## 2.1. Claims, Verdicts and Address Spaces

A `Claim` represents a single structured hypothesis regarding a binary, such as expected byte sequences, integer values at offsets, instruction patterns, or protocol fields [reverify/verifier.py:82-104](). The `Verifier` inspects these claims and assigns a rigorous verdict (`VERIFIED`, `REFUTED`, `INCONCLUSIVE`, `OBSERVED`, or `INVALIDATED`) [reverify/verifier.py:12-23](). 

Address spaces can be specified as file offsets, RVAs (Relative Virtual Addresses), or VAs (Virtual Addresses), with automatic resolution through the binary section headers [reverify/verifier.py:88-90]().

For deep technical documentation, see [Claims, Verdicts and Address Spaces](#2.1).

Sources: `reverify/verifier.py:12-124`, `reverify/tests/test_verifier.py:13-30`

---

## 2.2. Information-Weighted Scoring

Preventing "easy wins" via trivial assertions (e.g., verifying that a file starts with `MZ`) requires an information-theoretic scoring model [reverify/verifier.py:24-35](). Influenced by CORE and FActScore, `reverify` computes surprisal weights based on claim specificity and entropy while penalizing duplicates, self-references, and echoes of tool outputs [reverify/verifier.py:28-35]().

For a complete breakdown of entropy calculation, surprisal tiers, and replay receipts, see [Information-Weighted Scoring](#2.2).

Sources: `reverify/verifier.py:24-35`, `reverify/verifier.py:141-148`

---

## 2.3. Binary Parsing and Structural Analysis

Before high-level reasoning occurs, binaries undergo structural analysis via `parse_binary` [reverify/verifier.py:52]() and specialized format parsers. The layer supports full LIEF integration with a robust pure-Python fallback to ensure operation even in minimal environments [reverify/verifier.py:48-52]().

For implementation details on PE/ELF parsing, protocol dissectors, and round-tripping, see [Binary Parsing and Structural Analysis](#2.3).

Sources: `reverify/verifier.py:48-52`, `reverify/verifier.py:151-172`

---

## 2.4. Semantic Layer (`angr`)

When simple syntactic pattern matching is insufficient, `reverify` leverages `angr` through `SemanticView` to recover functions, construct Control Flow Graphs (CFGs), resolve cross-references (xrefs), and analyze program reachability [reverify/verifier.py:55](). This elevates evidence into the `DERIVED` tier while gracefully falling back when `angr` is unavailable [reverify/verifier.py:55]().

For advanced function recovery and CFG traversal details, see [Semantic Layer (angr)](#2.4).

Sources: `reverify/verifier.py:55`

---

## 2.5. Disassembly, Emulation and Proofs

To check behavioral properties, the verification engine integrates `Capstone` for multi-architecture disassembly and `Unicorn` for micro-emulation [reverify/verifier.py:49-50](). For symbolic reasoning, Z3-backed expression equivalence (`prove_expr_equiv`) evaluates whether two routines are mathematically identical [reverify/verifier.py:53]().

```mermaid
graph TD
    subgraph VerificationEngine
        V["Verifier_verifier.py"] --> D["Disassembler_disasm.py"]
        V --> E["MicroEmulator_emulator.py"]
        V --> Z["Z3Prover_behavior.py"]
    end
    D --> |"Instructions"| R1["Result"]
    E --> |"RegisterState"| R2["Result"]
    Z --> |"SymbolicEquivalence"| R3["Result"]

    style VerificationEngine fill:none,stroke:#333,stroke-width:2px
```
Sources: `reverify/verifier.py:48-53`, `reverify/tests/test_verifier.py:72-122`

For architecture guards, backend availability reports, and equivalence proofs, see [Disassembly, Emulation and Proofs](#2.5).

Sources: `reverify/verifier.py:48-53`, `reverify/tests/test_verifier.py:72-122`

---

## 2.6. Execution-Based Verification and Sandboxing

When static and symbolic methods are inconclusive, execution-based verification (`functions_equiv_verify`, `exebench_verify`) tests binary snippets directly inside a secure sandbox [reverify/verifier.py:54](). Native execution is strictly gated behind environment controls like `REVERIFY_ALLOW_NATIVE_EXEC`, paired with `SandboxLimits` to constrain system resources [reverify/verifier.py:54]().

For sandbox resource enforcement and exebench runners, see [Execution-Based Verification and Sandboxing](#2.6).

Sources: `reverify/verifier.py:54`

---

