<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 3 The 23-Stage Pipeline · fetched 2026-11-19 -->

# The 23-Stage Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_CN.md](docs/README_CN.md)
- [researchclaw/pipeline/executor.py](researchclaw/pipeline/executor.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/pipeline/stage_impls/_execution.py](researchclaw/pipeline/stage_impls/_execution.py)
- [researchclaw/pipeline/stage_impls/_review_publish.py](researchclaw/pipeline/stage_impls/_review_publish.py)
- [researchclaw/pipeline/stages.py](researchclaw/pipeline/stages.py)
- [researchclaw/templates/converter.py](researchclaw/templates/converter.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_fabrication_guards.py](tests/test_fabrication_guards.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)

</details>



This document provides a comprehensive technical overview of AutoResearchClaw's core 23-stage pipeline architecture. The pipeline transforms a research topic into a complete academic paper through eight distinct phases, each containing multiple stages with defined inputs, outputs, and execution contracts.

For detailed implementation of individual stages within each phase, see child pages:
- [Phase A-B: Research Scoping and Literature Discovery](#3.1) — Detailed documentation of stages 1-6: topic initialization, problem decomposition, search strategy, literature collection, screening, and knowledge extraction.
- [Phase C: Knowledge Synthesis](#3.2) — Documentation of stages 7-8: synthesis and hypothesis generation with multi-agent debate.
- [Phase D: Experiment Design](#3.3) — Documentation of stages 9-11: experiment design gate, hardware-aware code generation, and resource planning.
- [Phase E: Experiment Execution](#3.4) — Documentation of stages 12-13: experiment execution in sandbox and iterative self-healing refinement loop.
- [Phase F: Analysis and Decision](#3.5) — Documentation of stages 14-15: multi-agent result analysis and autonomous research decision (PROCEED/PIVOT/REFINE).
- [Phase G: Paper Writing](#3.6) — Documentation of stages 16-19: paper outline, multi-section drafting, peer review, and revision.
- [Phase H: Finalization](#3.7) — Documentation of stages 20-23: quality gate, knowledge archive, LaTeX export, and citation verification.

For the underlying stage execution system and contracts, see [Stage Execution System](#4). For configuration of pipeline behavior, see [Configuration System](#2.2).

## Architecture Overview

The pipeline is implemented as a sequential execution state machine with conditional branching and loop-back capabilities. Each stage is represented by the `Stage` enum ([researchclaw/pipeline/stages.py:22-63]()) and executed by dedicated functions imported into the `executor.py` module ([researchclaw/pipeline/executor.py:103-192]()).

**Key Architectural Properties:**

| Property | Description |
|----------|-------------|
| **Total Stages** | 23 stages organized into 8 phases ([researchclaw/pipeline/stages.py:151-180]()) |
| **Gate Stages** | 3 human-in-the-loop checkpoints: Stages 5, 9, and 20 ([researchclaw/pipeline/stages.py:109-115]()) |
| **Decision Points** | 1 autonomous decision point (Stage 15) enabling PIVOT/REFINE/PROCEED ([researchclaw/pipeline/stages.py:129-132]()) |
| **Loop Mechanisms** | Iterative refinement (Stage 13), decision-driven rollbacks (Stage 15) |
| **Execution Model** | Sequential with state persistence via `checkpoint.json` ([researchclaw/pipeline/runner.py:78-108]()) |
| **Failure Handling** | Contract validation and non-critical stage skipping ([researchclaw/pipeline/stages.py:139-146]()) |

**Sources:** [researchclaw/pipeline/stages.py:22-180](), [researchclaw/pipeline/executor.py:103-192](), [researchclaw/pipeline/runner.py:78-108]()

---

## Pipeline Flow Diagram

This diagram illustrates the transition logic managed by `execute_pipeline` in `runner.py` and the specific stage implementations.

```mermaid
graph TB
    subgraph PhaseA["Phase A: Research Scoping"]
        S1["Stage 1: TOPIC_INIT<br/>_execute_topic_init()"]
        S2["Stage 2: PROBLEM_DECOMPOSE<br/>_execute_problem_decompose()"]
    end
    
    subgraph PhaseB["Phase B: Literature Discovery"]
        S3["Stage 3: SEARCH_STRATEGY<br/>_execute_search_strategy()"]
        S4["Stage 4: LITERATURE_COLLECT<br/>_execute_literature_collect()"]
        S5["Stage 5: LITERATURE_SCREEN<br/>_execute_literature_screen()<br/>🚪 GATE"]
        S6["Stage 6: KNOWLEDGE_EXTRACT<br/>_execute_knowledge_extract()"]
    end
    
    subgraph PhaseC["Phase C: Knowledge Synthesis"]
        S7["Stage 7: SYNTHESIS<br/>_execute_synthesis()"]
        S8["Stage 8: HYPOTHESIS_GEN<br/>_execute_hypothesis_gen()"]
    end
    
    subgraph PhaseD["Phase D: Experiment Design"]
        S9["Stage 9: EXPERIMENT_DESIGN<br/>_execute_experiment_design()<br/>🚪 GATE"]
        S10["Stage 10: CODE_GENERATION<br/>_execute_code_generation()"]
        S11["Stage 11: RESOURCE_PLANNING<br/>_execute_resource_planning()"]
    end
    
    subgraph PhaseE["Phase E: Experiment Execution"]
        S12["Stage 12: EXPERIMENT_RUN<br/>_execute_experiment_run()"]
        S13["Stage 13: ITERATIVE_REFINE<br/>_execute_iterative_refine()"]
    end
    
    subgraph PhaseF["Phase F: Analysis & Decision"]
        S14["Stage 14: RESULT_ANALYSIS<br/>_execute_result_analysis()"]
        S15["Stage 15: RESEARCH_DECISION<br/>_execute_research_decision()"]
    end
    
    subgraph PhaseG["Phase G: Paper Writing"]
        S16["Stage 16: PAPER_OUTLINE<br/>_execute_paper_outline()"]
        S17["Stage 17: PAPER_DRAFT<br/>_execute_paper_draft()"]
        S18["Stage 18: PEER_REVIEW<br/>_execute_peer_review()"]
        S19["Stage 19: PAPER_REVISION<br/>_execute_paper_revision()"]
    end
    
    subgraph PhaseH["Phase H: Finalization"]
        S20["Stage 20: QUALITY_GATE<br/>_execute_quality_gate()<br/>🚪 GATE"]
        S21["Stage 21: KNOWLEDGE_ARCHIVE<br/>_execute_knowledge_archive()"]
        S22["Stage 22: EXPORT_PUBLISH<br/>_execute_export_publish()"]
        S23["Stage 23: CITATION_VERIFY<br/>_execute_citation_verify()"]
    end
    
    Start(["Topic Input"]) --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 -->|Approve| S6
    S5 -->|Reject| S4
    S6 --> S7
    S7 --> S8
    S8 --> S9
    S9 -->|Approve| S10
    S9 -->|Reject| S8
    S10 --> S11
    S11 --> S12
    S12 --> S13
    S13 --> S14
    S14 --> S15
    S15 -->|PROCEED| S16
    S15 -->|PIVOT| S8
    S15 -->|REFINE| S13
    S16 --> S17
    S17 --> S18
    S18 --> S19
    S19 --> S20
    S20 -->|Approve| S21
    S20 -->|Reject| S16
    S21 --> S22
    S22 --> S23
    S23 --> End(["Deliverables"])
    
    classDef gateStyle stroke-width:3px
    class S5,S9,S20 gateStyle
```

**Sources:** [researchclaw/pipeline/stages.py:93-134](), [researchclaw/pipeline/executor.py:103-192](), [researchclaw/pipeline/runner.py:18-26]()

---

## Stage Execution Model

Each stage is executed by the `execute_stage` function in `executor.py`, which returns a `StageResult` dataclass.

### StageResult Data Structure

The `StageResult` is the primary communication vehicle between the `PipelineRunner` and individual executors.

```python
@dataclass(frozen=True)
class StageResult:
    stage: Stage              # Stage enum value
    status: StageStatus       # DONE, FAILED, BLOCKED_APPROVAL, etc.
    artifacts: tuple[str, ...] # Output filenames produced
    error: str | None = None   # Error message if FAILED
    decision: str = "proceed"  # Navigation instruction (proceed/pivot/refine)
    evidence_refs: tuple[str, ...] = () # Pointers to supporting data
```

**Sources:** [researchclaw/pipeline/_helpers.py:64-64](), [researchclaw/pipeline/executor.py:64-64]()

### Stage Implementation Pattern

Each stage function follows a standard pattern to allow the `executor.py` to dispatch calls dynamically. For example, Stage 18 (Peer Review) implementation:

```python
def _execute_peer_review(
    stage_dir: Path,      # Output directory for this specific stage
    run_dir: Path,        # Root directory containing all stages for this run
    config: RCConfig,     # Global configuration object
    adapters: AdapterBundle,  # Optional bridge adapters
    *,
    llm: LLMClient | None = None,  # LLM client instance
    prompts: PromptManager | None = None  # Prompt template registry
) -> StageResult:
    # 1. Read prior artifacts (e.g., paper_draft.md)
    # 2. Render prompt via PromptManager
    # 3. Call LLM via _chat_with_prompt
    # 4. Return StageResult
```

**Sources:** [researchclaw/pipeline/stage_impls/_review_publish.py:138-146](), [researchclaw/pipeline/executor.py:18-29]()

---

## Phase Breakdown

### Phase A: Research Scoping (Stages 1-2)
**Purpose:** Initialize research context and decompose the problem into structured sub-questions.
- **Stage 1: TOPIC_INIT** — Sets research goals and detects local hardware profiles ([researchclaw/pipeline/stage_impls/_topic.py:106-106]()).
- **Stage 2: PROBLEM_DECOMPOSE** — Breaks topic into specific sub-questions using LLM-based tree decomposition ([researchclaw/pipeline/stage_impls/_topic.py:107-107]()).

### Phase B: Literature Discovery (Stages 3-6)
**Purpose:** Search, collect, filter, and extract knowledge from academic literature.
- **Stage 3: SEARCH_STRATEGY** — Generates optimized search queries ([researchclaw/pipeline/stage_impls/_literature.py:114-114]()).
- **Stage 4: LITERATURE_COLLECT** — Fetches metadata using the `WebSearchAgent` ([researchclaw/web/agent.py:134-134]()).
- **Stage 5: LITERATURE_SCREEN (GATE)** — Filters papers based on relevance and quality. Requires approval ([researchclaw/pipeline/stages.py:111-111]()).
- **Stage 6: KNOWLEDGE_EXTRACT** — Extracts structured knowledge cards from shortlisted papers ([researchclaw/pipeline/stage_impls/_literature.py:117-117]()).

### Phase C: Knowledge Synthesis (Stages 7-8)
**Purpose:** Cluster findings and generate testable hypotheses via multi-agent debate.
- **Stage 7: SYNTHESIS** — Identifies gaps and clusters knowledge cards ([researchclaw/pipeline/stage_impls/_synthesis.py:125-125]()).
- **Stage 8: HYPOTHESIS_GEN** — Uses `_multi_perspective_generate()` ([researchclaw/pipeline/_helpers.py:88-88]()) to simulate debate between Innovator, Pragmatist, and Skeptic roles.

### Phase D: Experiment Design (Stages 9-11)
**Purpose:** Design experiments, generate hardware-aware code, and plan resource allocation.
- **Stage 9: EXPERIMENT_DESIGN (GATE)** — Produces the experimental plan. Rollback target for Stage 15 PIVOT ([researchclaw/pipeline/stages.py:120-120]()).
- **Stage 10: CODE_GENERATION** — Generates Python code using the `CodeAgent` architecture ([researchclaw/pipeline/stage_impls/_code_generation.py:140-140]()).
- **Stage 11: RESOURCE_PLANNING** — Maps tasks to available hardware resources ([researchclaw/pipeline/stage_impls/_execution.py:147-147]()).

### Phase E: Experiment Execution (Stages 12-13)
**Purpose:** Run experiments in sandbox and iteratively refine code via self-healing loop.
- **Stage 12: EXPERIMENT_RUN** — Executes code in the specified runtime mode ([researchclaw/pipeline/stage_impls/_execution.py:148-148]()). Includes hard guards to detect zero-metric failures or suspiciously fast completions ([tests/test_fabrication_guards.py:78-158]()).
- **Stage 13: ITERATIVE_REFINE** — Self-healing loop that uses `_detect_runtime_issues()` to fix code until metrics improve ([researchclaw/pipeline/stage_impls/_execution.py:149-149]()).

### Phase F: Analysis & Decision (Stages 14-15)
**Purpose:** Analyze results and make autonomous research decisions.
- **Stage 14: RESULT_ANALYSIS** — Aggregates metrics using `_collect_experiment_results()` ([researchclaw/pipeline/_helpers.py:71-71]()).
- **Stage 15: RESEARCH_DECISION** — Uses `_parse_decision()` to select PROCEED, PIVOT, or REFINE ([researchclaw/pipeline/stage_impls/_analysis.py:157-159]()).

### Phase G: Paper Writing (Stages 16-19)
**Purpose:** Generate conference-ready paper through outline → draft → review → revision cycle.
- **Stage 16: PAPER_OUTLINE** — Establishes the structure of the final paper ([researchclaw/pipeline/stage_impls/_paper_writing.py:165-165]()).
- **Stage 17: PAPER_DRAFT** — Multi-section drafting including figures and tables ([researchclaw/pipeline/stage_impls/_paper_writing.py:166-166]()).
- **Stage 18: PEER_REVIEW** — Evaluates the draft against conference rubrics ([researchclaw/pipeline/stage_impls/_review_publish.py:138-138]()).
- **Stage 19: PAPER_REVISION** — Final polish based on reviewer feedback ([researchclaw/pipeline/stage_impls/_review_publish.py:182-182]()).

### Phase H: Finalization (Stages 20-23)
**Purpose:** Quality gate, archival, LaTeX export, and citation verification.
- **Stage 20: QUALITY_GATE (GATE)** — Final check before export. This stage is now CRITICAL and cannot be skipped ([researchclaw/pipeline/stages.py:140-148]()). It blocks export if fabrication is detected ([tests/test_fabrication_guards.py:163-177]()).
- **Stage 21: KNOWLEDGE_ARCHIVE** — Writes results to the knowledge base ([researchclaw/pipeline/stage_impls/_review_publish.py:184-184]()).
- **Stage 22: EXPORT_PUBLISH** — Converts Markdown to LaTeX targeting conference templates ([researchclaw/pipeline/stage_impls/_review_publish.py:185-185]()).
- **Stage 23: CITATION_VERIFY** — Verification to eliminate hallucinations ([researchclaw/pipeline/stage_impls/_review_publish.py:186-186]()).

---

## State Management and Checkpoints

The pipeline is designed to be resilient. It writes a `checkpoint.json` after every stage completion ([researchclaw/pipeline/runner.py:78-108]()) and a `heartbeat.json` for monitoring ([researchclaw/pipeline/runner.py:110-124]()). Users can resume interrupted runs using the `resume_from_checkpoint()` utility ([researchclaw/pipeline/runner.py:146-151]()).

**Sources:** [researchclaw/pipeline/runner.py:78-151](), [researchclaw/pipeline/stages.py:204-211]()

---

