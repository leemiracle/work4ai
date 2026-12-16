<!-- source: DeepWiki mcp.deepwiki.com · repo 2akouwu/reverify · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARK.md](BENCHMARK.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [benchmarks/hallucination_probes.py](benchmarks/hallucination_probes.py)
- [reverify/plugins/opencode/reverify-rollover.js](reverify/plugins/opencode/reverify-rollover.js)
- [reverify/rollover_harness.py](reverify/rollover_harness.py)
- [reverify/tests/test_probes.py](reverify/tests/test_probes.py)
- [reverify/tests/test_rollover_harness.py](reverify/tests/test_rollover_harness.py)
- [reverify/verifier.py](reverify/verifier.py)

</details>



## Purpose and Scope

This glossary defines core terminology specific to the `reverify` toolkit, bridging high-level concepts in AI agent interactions and reverse engineering with their precise software implementations, data structures, and file paths. Every entry links natural language descriptors to underlying code entities.

---

## Core Verification and Scoring Concepts

### Claim
A structured hypothesis proposed by an AI model regarding a binary artifact or source implementation (e.g., specific instructions at an offset, expected emulation registers, or structural characteristics). Represented in code by the `Claim` dataclass, which parses input dictionaries into strongly typed fields (`kind`, `params`, `note`, `id`, `depends_on`, `observe`) [reverify/verifier.py:82-123]().

### Verdicts
The deterministic evaluation outcome returned after checking a claim against ground truth bytes or execution states. Supported verdict constants include `VERIFIED`, `REFUTED`, `INCONCLUSIVE`, `OBSERVED`, and `INVALIDATED` [reverify/verifier.py:69-73]().

### Evidence Tiers
Classification levels assigned to proof data backing a verdict, ranging from direct raw byte observations and header dissections to semantic graph traversals and emulated register states.

### Surprisal Weight
An information-theoretic weighting metric assigned to verified claims to prevent reward hacking through trivial assertions (e.g., confirming file headers). Inspired by the CORE refinement of FActScore, weights scale with specificity and rarity while filtering out self-references and duplicates [reverify/verifier.py:24-35]().

### RVA/VA (Relative Virtual Address / Virtual Address)
Address spaces supported by the claim verifier alongside raw file offsets. Parameters can specify `"space": "rva"` or `"space": "va"`, causing the engine to resolve addresses through section tables [reverify/verifier.py:88-90]().

```mermaid
graph TD
    NLSpace[""Natural Language Hypothesis""] --> ClaimDataclass[""Claim(kind, params, space)""]
    ClaimDataclass --> VerifierEngine[""Verifier._check_* Handlers""]
    VerifierEngine --> VerdictOutput[""VERIFIED / REFUTED / INCONCLUSIVE""]

    subgraph CodeEntitySpace[""Code Entity Space""]
      ClaimDataclass
      VerifierEngine
      VerdictOutput
    end
```

Sources: [reverify/verifier.py:69-123]()

---

## Ledger and Memory Subsystem

### Ledger
A content-keyed storage backend located at `.reverify/ledger/<sha256>.json` that records historical verification results, verified records, observed properties, and refuted hypotheses for artifacts.

### Negative Memory / Known-False
Durable historical records within the ledger tracking hypotheses or patterns that have been deterministically refuted. This prevents agents from repeatedly proposing identical hallucinations across conversation turns.

### Triage
The process of inspecting ledger entries and verification reports to isolate genuine findings from invalid hypotheses or tool errors.

Sources: [README.md:97-122](), [reverify/verifier.py:69-74]()

---

## Rollover Subsystem and Session Lifecycle

### Rollover
A subsystem designed to replace native model compaction by terminating bloated sessions and handing off structured state to a fresh instance via markdown files [reverify/rollover_harness.py:2-33]().

### Hand-Off
A structured markdown file (`rollover-handoff.md`) containing current task objectives, user decisions, verified findings, and pending steps, serving as the sole source of state for successor sessions [reverify/rollover_harness.py:11-25]().

### Receipt
A cryptographically pinned JSON record written upon successful completion of a rollover guard check, storing transcript hashes and verbatim user anchors [reverify/rollover_harness.py:18-20]().

### Guard
A hook-level interceptor executed when an agent turn ends or token thresholds are reached. It measures active context size and conditionally blocks termination until a valid hand-off is written [reverify/rollover_harness.py:13-17]().

### Launcher
A process management wrapper (`reverify rollover run ...`) that initializes harness processes and monitors execution lifecycles [reverify/rollover_harness.py:21-23]().

### Successor
A fresh agent session spawned automatically carrying the hand-off file and the user's initial prompt quoted verbatim [reverify/rollover_harness.py:21-25]().

### Fail-Closed / Fail-Open
Error handling strategies within the rollover architecture. Hook integrations fail open (exit 0 silently) to prevent disrupting user sessions, whereas critical rollover and validation checks fail closed [reverify/rollover_harness.py:31-32]().

```mermaid
graph TD
    TokenLimit[""Context Token Threshold Reached""] --> RunHook[""rollover_harness.py:run_hook()""]
    RunHook --> GuardCheck[""Guard Validation Logic""]
    GuardCheck -->|Fail| BlockAndPrompt[""Prompt Model for Hand-Off File""]
    GuardCheck -->|Pass| WriteReceipt[""Write Receipt JSON & Spawn Successor""]

    subgraph CodeSpace[""rollover_harness.py Module""]
      RunHook
      GuardCheck
      WriteReceipt
    end
```

Sources: [reverify/rollover_harness.py:2-33](), [reverify/tests/test_rollover_harness.py:1-40]()

---

## Semantic and Advanced Analysis

### Semantic View
An abstraction layer built over binary parsing engines (e.g., `angr`) that recovers functions, control flow graphs (CFGs), call edges, and cross-references [reverify/verifier.py:55-67]().

### DERIVED Tier
An evidence classification level indicating that verification facts were established via semantic analysis and control-flow graph reachability rather than direct static byte pattern matching.

### Probe
A synthetic test construct or prior injected into binaries to measure verifier behavior against known hallucination patterns (e.g., prologue priors, imported symbol expectations) [benchmarks/hallucination_probes.py:8-37]().

### Guard Inversion
A testing assertion used in benchmark probes where a verified result is independently re-checked via raw code paths to ensure no false-positive acceptances occur [benchmarks/hallucination_probes.py:83-101]().

### False VERIFIED
A critical safety failure where the verifier incorrectly marks a hallucinated or incorrect claim as `VERIFIED`. Reverify's safety guarantee targets a rate of exactly zero across CI pipelines [BENCHMARK.md:25-30]().

### Prologue Prior
A common LLM hallucination pattern wherein models assume all functions begin with a standard textbook frame-pointer prologue (`push rbp ; mov rbp, rsp`) regardless of target architecture or compiler optimization flags [BENCHMARK.md:20-24]().

Sources: [BENCHMARK.md:18-50](), [benchmarks/hallucination_probes.py:1-37](), [reverify/verifier.py:55-67]()

---

## Execution, Equivalence, and Sandboxing

### Exebench
A verification mode and dataset runner that evaluates whether generated code or reconstructed routines are successfully executable and match recorded I/O oracles [CHANGELOG.md:50-57]().

### Functions Equiv (`functions_equiv`)
A verification capability that tests whether a candidate implementation computes identical outputs to a reference implementation across shared inputs [CHANGELOG.md:58-67]().

### Native Exec Gating
Security controls managed by `REVERIFY_ALLOW_NATIVE_EXEC` and implemented in `reverify/sandbox.py`, enforcing strict resource bounds (CPU, memory limits, wall-clock timeouts, isolated working directories) on untrusted code execution [CHANGELOG.md:68-75]().

Sources: [CHANGELOG.md:50-75](), [reverify/exebench.py:1-30]()

---

## Agent Integration and Orchestration

### MCP Tools
Model Context Protocol tools exposed via `mcp_server.py` allowing LLM agents (such as Claude Code or Cursor) to directly invoke verification primitives (`re_verify_claim`, `re_ledger`, `re_semantic`, etc.) [README.md:78-79]().

### Orchestrator
A multi-session control loop managing complex, long-running reverse engineering tasks by sequencing agent hand-offs, budget allocations, and verification gates across multiple execution cycles.

Sources: [README.md:78-79](), [reverify/verifier.py:1-36]()