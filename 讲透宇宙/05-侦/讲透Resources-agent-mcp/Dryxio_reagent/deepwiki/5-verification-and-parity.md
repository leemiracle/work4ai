<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 5 Verification and Parity · fetched 2026-11-16 -->

# Verification and Parity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/re_agent/parity/__init__.py](src/re_agent/parity/__init__.py)
- [src/re_agent/verification/objective.py](src/re_agent/verification/objective.py)
- [tests/test_verification/test_objective.py](tests/test_verification/test_objective.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the acceptance gates and verification pipelines used in ReAgent to evaluate generated code candidates [src/re_agent/verification/objective.py:1-1]. ReAgent subjects every candidate to a multi-tiered verification flow: a non-LLM structural verifier for fast conservative checks, candidate overlay validation gates for compilation and execution tests, and a parity engine for semantic comparison. 

For deep technical specifications, refer to the child pages:
- [Structural (Objective) Verifier](#5.1)
- [Candidate Overlays and Validation Gates](#5.2)
- [Parity Engine](#5.3)

```mermaid
graph TD
    subgraph "Verification Pipeline"
        Candidate["Candidate Code"] --> Objective["verify_candidate() src/re_agent/verification/objective.py"]
        Objective -->|PASS/FAIL/UNKNOWN| Gate["Candidate Validation Gates"]
        Gate --> Parity["run_parity() src/re_agent/parity/engine.py"]
    end

    subgraph "Backend Evidence"
        Backend["REBackend Protocol"] -->|Decompile/CFG/Pcode| Objective
    end

    classDef default stroke:#000,fill:none;
```
*Sources: [src/re_agent/verification/objective.py:1-19](), [src/re_agent/parity/__init__.py:1-4]()*

---

## 5.1 Structural (Objective) Verifier
The objective verifier performs conservative structural analysis on candidate code without relying on an LLM [src/re_agent/verification/objective.py:1-1]. Orchestrated by `verify_candidate`, it compares extracted candidate source bodies against decompilation evidence, assembly metrics, control flow graphs (CFGs), and p-code IR artifacts [src/re_agent/verification/objective.py:13-19]. 

It utilizes tunable parameters such as `call_count_tolerance` and `control_flow_tolerance` to flag wholesale discrepancies—such as missing return statements, stripped branches, or mismatched call volumes—returning an `ObjectiveVerdict` (`PASS`, `FAIL`, or `UNKNOWN`) [src/re_agent/verification/objective.py:13-26, 130-145].

For details, see [Structural (Objective) Verifier](#5.1).

*Sources: [src/re_agent/verification/objective.py:1-145]()*, [tests/test_verification/test_objective.py:1-40]()

---

## 5.2 Candidate Overlays and Validation Gates
Once a candidate passes initial structural checks, ReAgent constructs isolated workspace overlays to test the implementation. This involves extracting candidate bodies, duplicating project files into secure overlay dirs, and executing build, test, and runtime validation gates. 

This phase supports both portable and shell-based verification commands, operating under a strict trust model and leveraging differential harnesses to ensure regressions are caught early.

For details, see [Candidate Overlays and Validation Gates](#5.2).

*Sources: [src/re_agent/verification/objective.py:13-19]()*, [tests/test_verification/test_objective.py:34-41]()

---

## 5.3 Parity Engine
The parity engine performs advanced semantic and heuristic evaluation of generated code against reference expectations. It coordinates heuristic parity signals, applies semantic rules, computes scoring metrics, and manages caching alongside source indexing and `clang` index body ranges.

Entry points for the engine include `run_parity` and `score_findings` [src/re_agent/parity/__init__.py:1-4].

For details, see [Parity Engine](#5.3).

*Sources: [src/re_agent/parity/__init__.py:1-4]()*, [src/re_agent/parity/engine.py:1-1]()

---

