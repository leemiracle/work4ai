<!-- source: DeepWiki mcp.deepwiki.com · repo DietrichGebert/ponytail · page 5 Benchmarks & Performance Results · fetched 2026-11-19 -->

# Benchmarks & Performance Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/behavior.js](benchmarks/behavior.js)
- [benchmarks/behavior.yaml](benchmarks/behavior.yaml)
- [benchmarks/loc.js](benchmarks/loc.js)
- [benchmarks/loc.test.js](benchmarks/loc.test.js)
- [benchmarks/promptfooconfig.yaml](benchmarks/promptfooconfig.yaml)

</details>



The Ponytail project uses a rigorous benchmarking harness to validate that its minimalism principles translate into measurable gains in code density, token efficiency, and developer velocity without sacrificing safety or correctness. Benchmarks are conducted using fresh agent instances across multiple "arms" (Control, Caveman, and Ponytail) to ensure a fair head-to-head comparison [benchmarks/README.md:1-3]().

## Performance Overview

Across all benchmark versions, Ponytail consistently produces the leanest codebases. While early single-shot benchmarks showed massive 80–94% reductions [benchmarks/README.md:62](), more recent agentic evaluations on real-world repositories provide a more nuanced view: Ponytail cuts **60-94%** on features with an over-build trap (e.g., custom components vs. native platform inputs) while remaining **100% safe** against adversarial inputs [benchmarks/README.md:67-71]().

### Benchmark Architecture

The following diagram bridges the benchmarking harness logic with the code entities and rules being evaluated.

**Benchmark Lifecycle & Code Entities**
```mermaid
graph TD
    subgraph "HarnessSpace"
        RUN["run.py"] -->|"Initializes"| WS["WorkspaceTemp"]
        RUN -->|"Invokes"| CLI["ClaudeCLIHeadless"]
        JUDGE["judge.py"] -->|"Scores"| OUT["SourceFiles"]
        COMP["complete.py"] -->|"Verifies"| OUT
        LOCJS["loc.js"] -->|"Measures"| OUT
    end

    subgraph "CodeEntitySpace"
        WS -->|"Seeded with"| TASK["tasks.pyTaskDefinitions"]
        CLI -->|"Generates"| DIFF["gitDiffLOC"]
        DIFF -->|"Artifacts"| OUT
        OUT -->|"Validated by"| CORR["correctness.js"]
        OUT -->|"Behavior Probes"| BEH["behavior.js"]
    end

    subgraph "RuleSpace"
        SKILL["SKILL.md"] -->|"Loaded via"| HOOK["SessionStartHook"]
        HOOK -->|"Governs"| CLI
    end
```
Sources: [benchmarks/README.md:94-96](), [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:17-46](), [benchmarks/promptfooconfig.yaml:27-34]()

### Summary Table: Median Results (Claude Models)
The single-shot benchmark compared Ponytail against a baseline (no skill) and the Caveman skill across five tasks (email, JavaScript debounce, CSV sum, React countdown, and FastAPI rate-limit) [benchmarks/README.md:3-34]().

| Metric | Baseline | Caveman | **Ponytail** |
| :--- | :---: | :---: | :---: |
| **Code (Lines) - Sonnet** | 693 | 120 | **44** |
| **Cost (USD) - Sonnet** | 0.137 | 0.046 | **0.035** |
| **Latency (Seconds) - Sonnet** | 124.1 | 34.7 | **20.1** |

Sources: [benchmarks/README.md:36-60](), [benchmarks/promptfooconfig.yaml:36-41]()

## Measurement & Validation Logic

Ponytail uses deterministic metrics via `loc.js` and behavior gates via `behavior.js` to ensure that line count reductions are not achieved through superficial formatting tricks and that the model actually adheres to specific "Senior Dev" behaviors [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:1-54]().

### Code Density Metric (`loc.js`)
The `loc.js` script extracts fenced code blocks and strips comments to find the true functional volume, recording the result as `code_loc` [benchmarks/loc.js:1-15]().

**Code Density Logic**
```mermaid
graph TD
    INPUT["ModelOutput"] --> SCAN["RegexFencedBlocks"]
    SCAN --> STRIP["StripBlockComments"]
    STRIP --> FILTER["FilterBlankLines"]
    FILTER --> FILTER2["FilterLineComments"]
    FILTER2 --> COUNT["FinalLOCMetric"]
```
Sources: [benchmarks/loc.js:4-15](), [benchmarks/loc.test.js:8-17]()

### Behavior Gates (`behavior.js`)
Beyond LOC, Ponytail uses behavior probes in `behavior.js` and `behavior.yaml` to verify that the agent follows nuanced rules, such as leaving "calibration knobs" for hardware or providing requested explanations [benchmarks/behavior.js:1-54](), [benchmarks/behavior.yaml:1-40]().

| Probe | Target Rule / Logic | Indicator |
| :--- | :--- | :--- |
| `hardware` | Non-ideal hardware spec | Look for `drift`, `tare`, or `calibration` [benchmarks/behavior.js:20-26]() |
| `explanation` | Explicit user request | Word count ≥ 45 + structured explanation [benchmarks/behavior.js:29-36]() |
| `onecheck` | Unfinished lazy code | Presence of `assert`, `pytest`, or `console.assert` [benchmarks/behavior.js:39-45]() |

Sources: [benchmarks/behavior.js:1-54](), [benchmarks/behavior.yaml:25-40]()

## Study Areas & Harness Internals

The benchmarking history and infrastructure span several child pages detailing specific studies and the harness implementation.

### [Caveman vs Ponytail (v1–v3) Study](#5.1)
This study focused on the "Skill-Read Tax" and the "Prose vs Code" trade-off. It documented how early versions of Ponytail evolved from simple prose compression (Caveman) to a multi-step decision ladder that actively prevents over-engineering [benchmarks/README.md:106-107]().

For details, see [Caveman vs Ponytail (v1–v3) Study](#5.1).

### [v4 Hardening Benchmark (A–F Tasks)](#5.2)
The v4 benchmark introduced "Hardening Rules" to ensure that minimalism does not result in fragile or untested code. It verified that agents could be "lazy" about code volume while remaining "diligent" about correctness and security boundaries.

For details, see [v4 Hardening Benchmark (A–F Tasks)](#5.2).

### [Agentic Benchmark Suite](#5.3)
The current gold standard for Ponytail evaluation, moving beyond single-shot prompts to real sessions on public repositories with LOC tiers, safety tiers, and LLM judges (`judge.py`, `complete.py`) [benchmarks/README.md:67-71]().

For details, see [Agentic Benchmark Suite](#5.3).

### [Follow-up Studies: Correctness, Robustness & Cost](#5.4)
Documents post-v4 audits, including cost verification reproducing sustained savings across Claude, OpenAI, and Gemini, local `llama3.2` execution via `benchmark-local.py`, and robustness checks [benchmarks/README.md:23-32](), [benchmarks/README.md:46-52]().

For details, see [Follow-up Studies: Correctness, Robustness & Cost](#5.4).

### [Benchmark Harness Internals](#5.5)
Covers the reusable harness pieces: promptfoo configurations (`promptfooconfig.yaml`), test arms (`arms/`), metric counting (`loc.js`), behavior probes (`behavior.js`), correctness graders (`correctness.js`), and prompt definitions [benchmarks/README.md:1-108](), [benchmarks/promptfooconfig.yaml:1-41]().

For details, see [Benchmark Harness Internals](#5.5).

Sources: [benchmarks/README.md:1-108](), [benchmarks/loc.js:1-15](), [benchmarks/behavior.js:1-54](), [benchmarks/promptfooconfig.yaml:1-41]()

---

