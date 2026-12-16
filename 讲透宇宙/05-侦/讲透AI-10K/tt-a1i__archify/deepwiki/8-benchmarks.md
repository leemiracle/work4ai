<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 8 Benchmarks · fetched 2026-11-19 -->

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ordinary-model-floor/README.md](benchmarks/ordinary-model-floor/README.md)
- [benchmarks/real-repo-generation/README.md](benchmarks/real-repo-generation/README.md)
- [benchmarks/real-repo-generation/projects.json](benchmarks/real-repo-generation/projects.json)
- [benchmarks/real-repo-generation/prompts.md](benchmarks/real-repo-generation/prompts.md)
- [benchmarks/real-repo-generation/report-template.md](benchmarks/real-repo-generation/report-template.md)
- [benchmarks/real-repo-generation/run-template.json](benchmarks/real-repo-generation/run-template.json)
- [benchmarks/repair-rounds/README.md](benchmarks/repair-rounds/README.md)

</details>



The Archify codebase uses a set of benchmark suites as **delivery gates** to measure critical quality dimensions of generated diagrams and the authoring process. These suites span multiple perspectives—from first-pass usability of agent-generated diagrams, through semi-synthetic repair-efficiency measures, to real-world codebase generation scenarios.

This page overviews three principal benchmark families:  
- **Ordinary-Model Floor** — tests first-pass schema, semantics, and visual quality  
- **Repair Rounds** — simulates iterative repair cycles to quantify the efficacy of diagnostic feedback and repairability  
- **Real-Repo Generation** — assesses generation quality and rework when running Archify on actual open-source repositories as realistic end-to-end tasks  

Each suite applies different measurement criteria and gates while sharing core design goals of rigor, reproducibility, and meaningful developer impact. Child pages cover technical details and usage.

---

## 8.1 Ordinary-Model Floor Benchmark

The **Ordinary-Model Floor** benchmark suite focuses on a narrow product question:  
**Can an ordinary coding agent produce an Archify diagram that is usable on attempt 1 without human repairs?**

It functions as a strict delivery gate rather than a model leaderboard. Candidates must pass all three verification gates to be marked `firstPassUsable`:  
1. **Semantic Gate:** The candidate JSON must contain all required nodes and relationships per the benchmark case. Identity binding and label normalization ensure topology is correct and consistent.  
2. **Validation Gate:** The Archify CLI is run with `validate --quality showcase --json` to detect schema violations, layout collisions, and route issues.  
3. **Visual Review Gate:** A human reviewer inspects the rendered artifact for visual defects like clipping, overlap, or contrast failures.

The suite defines five bounded tasks covering architecture, workflow, sequence, data flow, and lifecycle diagrams, with semantic keys and required connectivity outlined in a manifest. The verified candidate JSON is frozen immediately after the agent invocation—no edits or repairs are allowed outside the invocation to maintain integrity.

**Key protocol elements:**  
- Run from the packaged skill root, not the development tree, to simulate user conditions  
- Record explicit run metadata including agent/model version, timing, and reviewer identity  
- Capture detailed failure receipts (e.g. timeout, no candidate, provider error) for coverage  
- Use `benchmark.mjs` CLI for verifying candidates, recording failures, and reporting [benchmarks/ordinary-model-floor/README.md:1-106]()

**Verification Gate Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space (Benchmark Cases)"
        CaseFile["Case File (.case.json)"] --> RequiredNodes["Required Node IDs & Labels"]
        CaseFile --> RequiredRels["Required Relationships"]
    end

    subgraph "Code Entity Space (Candidate JSON IR)"
        CandidateJSON["Candidate JSON IR"] --> CandidateNodes["Nodes / Components"]
        CandidateJSON --> CandidateEdges["Edges / Relationships"]
    end
    
    subgraph "Verification Engine (benchmark.mjs)"
        BindNodes["bindRequiredNode()"]
        SemanticEval["evaluateSemantic()"]
        LaunchValidate["spawnSync(archify validate)"]
    end

    RequiredNodes --> BindNodes
    CandidateNodes --> BindNodes
    BindNodes --> SemanticEval
    RequiredRels --> SemanticEval
    CandidateEdges --> SemanticEval
    CandidateJSON --> LaunchValidate
    SemanticEval --> FinalDecision{"FirstPassUsable?"}
    LaunchValidate --> FinalDecision
    VisualReview["Visual Review Status"] --> FinalDecision
```

This layered verification provides rigor and clear feedback channels for agent reliability.

For full deep technical detail including the five tasks, three gates, fair-run protocol, and CLI usage, see the child page [Ordinary-Model Floor Benchmark](#8.1).

---

## 8.2 Benchmark Cases, Prompts and Results

This child page documents the data formats driving the Ordinary-Model Floor and related evaluation steps. It covers:  
- Schema of `.case.json` files defining node IDs, label sets, relationship requirements, and accepted visual roles  
- Prompt files illustrating the natural language task given to agents for each case  
- Result JSONL and JSON evidence formats capturing candidate JSON output, run metadata, review status, and receipts  
- Guidance for adding new benchmark cases and extending scenarios

This formalizes the contract between task definitions, agent inputs, and output validation, ensuring reproducibility and auditability.

See [Benchmark Cases, Prompts and Results](#8.2) for details.

---

## 8.3 Repair Rounds and Real-Repo Generation Benchmarks

Two complementary suites measured in the `benchmarks/repair-rounds` and `benchmarks/real-repo-generation` directories:

- **Repair Rounds v1:**  
  Measures how effectively Archify’s diagnostic receipts enable a caller (simulated by a deterministic repair script) to converge to a passing artifact. It uses synthetic injected defects on example fixtures with varying classes such as missing metadata, invalid node types, and layout overflow. Metrics include rounds to pass, first-round disclosure rate, late detection, and token costs. This harness runs the Archify CLI only—no real agent invocations—to isolate the repair-feedback loop performance [benchmarks/repair-rounds/README.md:1-68]().

- **Real Repository Generation Benchmark v1:**  
  Designed as a pilot protocol to assess real agent performance generating high-quality diagrams from pinned open-source projects. It includes five representative repos (OpenPI, Hive, MCO, Squad, SkillRoster) with curated tasks and workflow scenarios covering architecture and workflow diagrams.  
  The protocol demands frozen base and candidate runs with identical prompts, tools, timing, and environment, capturing full session artifacts including original prompts, run metadata, candidate JSON, receipts, screenshots, and evidence bundles. Reviews are performed on rendered outputs to judge correctness and readability [benchmarks/real-repo-generation/README.md:1-47](), [benchmarks/real-repo-generation/projects.json:1-73]().

These suites round out Archify’s benchmark system by addressing repair feedback efficiency and real-world generation quality across multiple open source projects.

---

# Benchmark Relationships Overview

To bridge natural language tasks to code entities and artifacts, the following generalized diagrams illustrate the flow and components in benchmark evaluation and real-repo generation.

### Benchmarks: Case to Candidate to Verification

```mermaid
graph TD
    %% Natural language requirements
    TASKS["Benchmark Task Descriptions & Prompt Files"]
    CASES["Case Files (.case.json): IDs, Labels, Relationships"]
    
    %% Agent generation and candidates
    AGENT["Agent Skill & CLI"]
    CANDIDATE["Generated Diagram JSON (Candidate)"]
    
    %% Verification tools
    SEMANTIC_CHECK["Semantic Verifier (benchmark.mjs)"]
    VALIDATION["Archify CLI Validate"]
    VISUAL_REVIEW["Human Visual Review"]
    
    %% Flow arrows
    TASKS --> CASES
    AGENT --> CANDIDATE
    CASES --> SEMANTIC_CHECK
    CANDIDATE --> SEMANTIC_CHECK
    CANDIDATE --> VALIDATION
    SEMANTIC_CHECK --> FINAL["FirstPassUsable Decision"]
    VALIDATION --> FINAL
    VISUAL_REVIEW --> FINAL
```

### Real-Repo Benchmark Run Data Artifacts

```mermaid
graph TD
    subgraph "Projects & Tasks"
        REPOS["Pinned Repositories (OpenPI, Hive, MCO, etc)"]
        TASKS["Natural Language Tasks & Workflow Scenarios"]
    end
    
    subgraph "Generation Runs"
        BASE_GEN["Base Archify Run (Frozen Commit)"]
        CANDIDATE_GEN["Candidate Archify Run (PR Commit)"]
        PROMPTS["Full Prompts & Session Capture"]
    end

    subgraph "Evidence Collection"
        JSON_OUTPUTS["Candidate JSON Files"]
        RENDERED_HTML["Rendered Artifacts / Screenshots"]
        RECEIPTS["Verification Receipts (validate, repair)"]
        RUN_METADATA["Run Metadata (agent version, timing)"]
    end
    
    REPOS --> TASKS
    TASKS --> BASE_GEN
    TASKS --> CANDIDATE_GEN
    PROMPTS --> BASE_GEN
    PROMPTS --> CANDIDATE_GEN
    BASE_GEN --> JSON_OUTPUTS
    CANDIDATE_GEN --> JSON_OUTPUTS
    JSON_OUTPUTS --> RECEIPTS
    RECEIPTS --> RUN_METADATA
    RENDERED_HTML --> RECEIPTS
```

---

# Summary

The Archify benchmarks impose strict correctness, semantic accuracy, and visual integrity requirements on generated artifacts. They combine automated verification with human visual review under carefully controlled environments and frozen snapshots. These delivery gates prevent regressions, track progress, and quantify the repair feedback loop.

The Logical flow links natural language problem statements through agent skill prompt-driven JSON code generation, verified by a multi-gate pipeline, and assessed on real open-source software.

Further reading:  
- [Ordinary-Model Floor Benchmark](#8.1) — deep dive on tasks, verification gates, and CLI usage  
- [Benchmark Cases, Prompts and Results](#8.2) — data schemas and how to add new cases  
- [Repair Rounds and Real-Repo Generation Benchmarks](#8.3) — repair feedback metrics and realistic repo generation protocol

---

**Sources:**  
- benchmarks/ordinary-model-floor/README.md:1-106  
- benchmarks/ordinary-model-floor/benchmark.mjs:83-183,203-214  
- benchmarks/repair-rounds/README.md:1-70  
- benchmarks/real-repo-generation/README.md:1-47  
- benchmarks/real-repo-generation/projects.json:1-73

---

