<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-setup.md](docs/agent-setup.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/tooling-upgrade-plan.md](docs/tooling-upgrade-plan.md)
- [src/re_agent/config/defaults.py](src/re_agent/config/defaults.py)
- [src/re_agent/core/models.py](src/re_agent/core/models.py)

</details>



## Purpose and Scope

This wiki page defines core ReAgent-specific terminology, architectural components, data models, and configuration flags. Every term is paired with its code pointers, implementation context, and role within the autonomous reverse-engineering loop.

Sources: `README.md:1-55]`, `src/re_agent/core/models.py:1-270]()`

---

## Agent Roles and Verification

### Reverser
The primary LLM agent responsible for generating and iteratively fixing C/C++ source code implementations for a given binary target. It consumes decompiled text, assembly, cross-references, and local project context.
* **Code Pointers**: Defined via prompt templates and managed in orchestration loops [docs/configuration.md:44-60]().

### Checker
An independent LLM agent (which can use a different provider or model than the reverser) tasked with reviewing candidate implementations for correctness, architectural adherence, ABI compliance, and potential bugs.
* **Code Pointers**: Configuration schema defined in `docs/configuration.md:44-60]()` and default settings in `src/re_agent/config/defaults.py:46-53()`.

### Structural Verifier
A conservative, non-LLM static verification engine that compares a candidate implementation against compiler-independent evidence (such as decompiler P-code metrics, call counts, and control-flow density) to catch severe structural divergences.
* **Code Pointers**: Outputs an `ObjectiveVerdict` dataclass in `src/re_agent/core/models.py:67-75]()`, controlled by orchestrator parameters in `docs/configuration.md:104-106()`.

### Verdicts
Standardized enum values representing the evaluation outcome of checker, objective, or validation gates. Valid outcomes are `PASS`, `FAIL`, or `UNKNOWN`.
* **Code Pointers**: Defined by `Verdict` in `src/re_agent/core/models.py:28-34()`, with specialized result structures like `CheckerVerdict`, `ObjectiveVerdict`, and `ValidationVerdict` spanning `src/re_agent/core/models.py:58-86()`.

Sources: `docs/configuration.md:44-60]`, `src/re_agent/config/defaults.py:46-53]`, `src/re_agent/core/models.py:28-86]`

---

## Candidate Management and Execution

### Candidate Overlay
An isolated file containing the generated C/C++ implementation of a function, written to a scratch directory before being integrated into project build gates.
* **Code Pointers**: Referenced in candidate verification pipelines [docs/configuration.md:115-138]() and upgrade plans [docs/tooling-upgrade-plan.md:20-22]().

### Overlay Root
The base filesystem directory where candidate overlays, isolated project copies, and compilation outputs reside during build and test evaluations.
* **Code Pointers**: Expanded via `{overlay_root}` placeholders in validation command arrays [docs/agent-setup.md:31-40]() and differential candidate definitions [docs/configuration.md:196]()`.

### Safe Overlay
A sandboxed filesystem boundary ensuring that generated source code and build artifacts do not overwrite production source files or user data without explicit promotion policies.
* **Code Pointers**: Described under validation policies in `docs/configuration.md:115-138]()`.

### Cumulative Validation
An orchestration mode where successfully validated function candidates are retained and promoted into a scratch project copy so that subsequent function revisions can build against previously reversed dependencies.
* **Code Pointers**: Configured via `orchestrator.cumulative_validation` in `src/re_agent/config/defaults.py:71()` and documented in `docs/configuration.md:161-165()`.

### Differential Harness
A specialized testing harness that executes a reference binary or function alongside the reconstructed candidate binary/function using JSON inputs via stdin and JSON outputs via stdout, validating exact observable behavior.
* **Code Pointers**: Defined in validation schemas [docs/configuration.md:189-197]() and mentioned in upgrade plans [docs/tooling-upgrade-plan.md:21-22]().

### `trust_configured_commands`
A security flag that acts as an explicit user attestation gate. Because arbitrary shell commands cannot be statically proven safe or correct, validation results remain `UNKNOWN` until this flag is enabled.
* **Code Pointers**: Defined in configuration schemas [docs/configuration.md:132]() and default templates [src/re_agent/config/defaults.py:94]()`.

Sources: `docs/configuration.md:115-197]`, `docs/agent-setup.md:31-40]`, `docs/tooling-upgrade-plan.md:20-22]`, `src/re_agent/config/defaults.py:71-94]`

---

## Configuration and Project Profiles

### Profile
A named collection of project-specific metadata, language standards, header search roots, prompt rules, and pattern matchers that allow ReAgent to target diverse codebases (e.g., `gta-reversed`, `openrct2`, `windows-x64`, `generic-cpp`).
* **Code Pointers**: Templated profiles defined in `src/re_agent/config/defaults.py:108-185()` and configured via `re-agent init --profile` [README.md:141-148]().

### Hook Pattern
Regular expression patterns used to locate registration hooks or inline installation macros in source code linking binary addresses to symbol names.
* **Code Pointers**: Defined in project profiles [docs/configuration.md:81-82]() and default YAML templates [src/re_agent/config/defaults.py:18-20]().

### Stub Marker
Source code tokens or markers (e.g., `NOTSA_UNREACHABLE`, `NOT_IMPLEMENTED`) indicating that a function body is currently a stub placeholder waiting for reconstruction.
* **Code Pointers**: Configured in project profiles [docs/configuration.md:83]() and default templates [src/re_agent/config/defaults.py:23-24]().

### Selection Strategies
Algorithms determining the order in which functions within a class or manifest are selected for reversal. Supported strategies include `dependency-order`, `easiest-first`, and `high-impact`.
* **Code Pointers**: Configured in `orchestrator.selection_strategy` [docs/configuration.md:109]() and `src/re_agent/config/defaults.py:78()`.

Sources: `README.md:141-148]`, `docs/configuration.md:81-109]`, `src/re_agent/config/defaults.py:18-185]`

---

## Evidence, Graphs, and Planning

### Parity Signal Levels
Categorized static triage statuses (`GREEN`, `YELLOW`, `RED`) assigned to candidate functions based on heuristic rules, call count differences, and semantic checks.
* **Code Pointers**: Defined by `ParityStatus` and `Finding` classes in `src/re_agent/core/models.py:36-55()`, with acceptance policies configured in `docs/configuration.md:133-134()`.

### Evidence Gap Kinds
Explicit structured records that capture backend limitations, unresolved indirect calls, unsupported operations, or traversal failures, ensuring analysts can distinguish missing evidence from verified absence of dependencies.
* **Code Pointers**: Outlined in tool upgrade stages [docs/tooling-upgrade-plan.md:54-58]() and core evidence data structures.

### Knowledge Graph
A persistent graph tracking functions, global variables, strings, and cross-references extracted from binary analysis and source code mapping.
* **Code Pointers**: Referenced in architectural overview [README.md:43](), upgrade reuse lists [docs/tooling-upgrade-plan.md:15](), and core graph modules.

### Target Manifest
A versioned JSON-based manifest file containing a bounded list of function targets and metadata generated by planning commands without requiring LLM calls.
* **Code Pointers**: Introduced in release updates [README.md:63]() and architectural upgrade plans [docs/tooling-upgrade-plan.md:73-83]().

### Project Fingerprint
A cryptographic SHA-256 input fingerprint computed over session state, target manifests, and configuration inputs to detect stale session records and manage cache validity.
* **Code Pointers**: Referenced under identity and session management in upgrade plans [docs/tooling-upgrade-plan.md:17-18]().

### `ghidra-bridge` / `ghidra-json`
The backend execution modes. `ghidra-bridge` queries a live or headless Ghidra instance via an RPC bridge, while `ghidra-json` parses pre-exported static JSON bridge files and optional compilation databases.
* **Code Pointers**: Configuration blocks documented in `docs/configuration.md:65-72()` and `docs/configuration.md:166-175()`.

Sources: `README.md:43-63]`, `docs/configuration.md:65-175]`, `docs/tooling-upgrade-plan.md:15-83]`, `src/re_agent/core/models.py:36-55]`

---

## System Architecture Mapping

The following diagrams bridge natural language concepts to their concrete code entities across the ReAgent codebase.

### Diagram 1: Evaluation and Verification Entity Mapping
```mermaid
graph TD
    NL_Rev[""Reverser Agent""] --> Code_Rev[""src/re_agent/agents (reverser loop)""]
    NL_Check[""Checker Agent""] --> Code_Check[""src/re_agent/agents (checker loop)""]
    NL_Struct[""Structural Verifier""] --> Code_Obj[""src/re_agent/core/models.py:ObjectiveVerdict""]
    NL_Verdict[""Verdicts""] --> Code_Verd[""src/re_agent/core/models.py:Verdict""]
    NL_Parity[""Parity Signal Levels""] --> Code_Par[""src/re_agent/core/models.py:ParityStatus""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `src/re_agent/core/models.py:28-86]`, `README.md:38-42]`

### Diagram 2: Configuration and Backend Entity Mapping
```mermaid
graph TD
    NL_Prof[""Project Profile""] --> Code_Prof[""src/re_agent/config/defaults.py:EXAMPLE_PROFILE_TEMPLATES""]
    NL_Back[""ghidra-bridge / ghidra-json""] --> Code_Back[""docs/configuration.md:backend""]
    NL_Over[""Candidate Overlay""] --> Code_Val[""src/re_agent/config/defaults.py:validation""]
    NL_Graph[""Knowledge Graph""] --> Code_Graph[""docs/tooling-upgrade-plan.md:knowledge_graph""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `src/re_agent/config/defaults.py:108-185]`, `docs/configuration.md:62-72]`, `docs/tooling-upgrade-plan.md:15-20]`