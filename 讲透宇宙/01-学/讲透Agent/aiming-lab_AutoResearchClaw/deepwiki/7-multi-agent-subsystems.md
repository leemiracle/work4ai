<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 7 Multi-Agent Subsystems · fetched 2026-11-13 -->

# Multi-Agent Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/agents/__init__.py](researchclaw/agents/__init__.py)
- [researchclaw/agents/base.py](researchclaw/agents/base.py)
- [researchclaw/agents/benchmark_agent/__init__.py](researchclaw/agents/benchmark_agent/__init__.py)
- [researchclaw/agents/benchmark_agent/orchestrator.py](researchclaw/agents/benchmark_agent/orchestrator.py)
- [researchclaw/agents/benchmark_agent/validator.py](researchclaw/agents/benchmark_agent/validator.py)
- [researchclaw/agents/figure_agent/codegen.py](researchclaw/agents/figure_agent/codegen.py)
- [researchclaw/agents/figure_agent/orchestrator.py](researchclaw/agents/figure_agent/orchestrator.py)
- [researchclaw/agents/figure_agent/renderer.py](researchclaw/agents/figure_agent/renderer.py)
- [researchclaw/literature/openalex_client.py](researchclaw/literature/openalex_client.py)
- [researchclaw/literature/search.py](researchclaw/literature/search.py)
- [researchclaw/literature/verify.py](researchclaw/literature/verify.py)
- [researchclaw/pipeline/code_agent.py](researchclaw/pipeline/code_agent.py)

</details>



## Purpose and Scope

This document provides an overview of the specialized multi-agent systems used in AutoResearchClaw. These subsystems implement distributed cognition patterns where multiple specialized agents collaborate to solve complex tasks that benefit from diverse perspectives or multi-phase workflows.

The pipeline employs four distinct multi-agent systems at strategic points in the research workflow:

- **BenchmarkAgent**: A four-agent system for dataset and baseline selection (Stage 10).
- **CodeAgent**: A multi-phase code generation system with architecture planning and execution-in-loop fixing (Stage 10).
- **FigureAgent**: A multi-agent visualization system for publication-quality charts (Stage 17).
- **CodeSearcher Agent**: A GitHub-based search agent that finds real-world implementation patterns to inform code generation.

For detailed documentation of each agent system, see:
- BenchmarkAgent architecture and workflow: [BenchmarkAgent](#7.1)
- CodeAgent phases and execution-in-loop: [CodeAgent](#7.2)
- FigureAgent rendering pipeline: [FigureAgent](#7.3)
- CodeSearcher implementation patterns: [CodeSearcher Agent](#7.4)

For multi-perspective debate used in hypothesis generation and result analysis, see [Multi-Perspective Debate System](#5.3).

**Sources:** [researchclaw/agents/__init__.py:1-1](); [researchclaw/agents/benchmark_agent/__init__.py:1-17]()

---

## Multi-Agent Systems in the Pipeline

The following diagram bridges the high-level research stages to the specific code entities that handle multi-agent collaboration.

### System-to-Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ["Stage 10: Experiment Design"]
        ["Stage 17: Paper Drafting"]
    end

    subgraph "CodeEntitySpace"
        [BenchmarkOrchestrator]
        [CodeAgent]
        [FigureOrchestrator]
        [CodeSearcher]
    end

    ["Stage 10: Experiment Design"] --> [BenchmarkOrchestrator]
    ["Stage 10: Experiment Design"] --> [CodeAgent]
    ["Stage 10: Experiment Design"] --> [CodeSearcher]
    ["Stage 17: Paper Drafting"] --> [FigureOrchestrator]

    [BenchmarkOrchestrator] -->|"Uses"| B_Agents["SurveyorAgent<br/>SelectorAgent<br/>AcquirerAgent<br/>ValidatorAgent"]
    [CodeAgent] -->|"Phases"| C_Phases["Blueprint Planning<br/>Sequential File Generation<br/>Exec-in-the-Loop<br/>Solution Tree Search<br/>Multi-Agent Review"]
    [FigureOrchestrator] -->|"Roles"| F_Roles["FigureDecisionAgent<br/>PlannerAgent<br/>CodeGenAgent<br/>RendererAgent<br/>CriticAgent"]
    [CodeSearcher] -->|"Tools"| GitHub["GitHub Search API"]
```

**Multi-agent activation points:**

| Stage | System | Purpose | Output Artifact |
|-------|--------|---------|----------------|
| 10 | `BenchmarkOrchestrator` | Dataset/baseline selection with feasibility analysis | `BenchmarkPlan` |
| 10 | `CodeAgent` | Hardware-aware code generation with validation | `CodeAgentResult` |
| 10 | `CodeSearcher` | Retrieval of real-world code patterns | `search_results.json` |
| 17 | `FigureOrchestrator` | Publication-quality figure generation | `FigurePlan` |

**Sources:** [researchclaw/agents/benchmark_agent/orchestrator.py:163-200](); [researchclaw/pipeline/code_agent.py:146-220](); [researchclaw/agents/figure_agent/orchestrator.py:126-180]()

---

## Configuration Architecture

All multi-agent systems are configured through the `experiment` section of `config.yaml`. These settings determine the intensity and depth of the agent collaborations.

```mermaid
graph TD
    subgraph "ConfigEntities"
        [ExperimentConfig]
        [BenchmarkAgentConfig]
        [CodeAgentConfig]
        [FigureAgentConfig]
    end

    [ExperimentConfig] --> [BenchmarkAgentConfig]
    [ExperimentConfig] --> [CodeAgentConfig]
    [ExperimentConfig] --> [FigureAgentConfig]

    [BenchmarkAgentConfig] -->|"Fields"| B_Params["enabled<br/>enable_hf_search<br/>tier_limit"]
    [CodeAgentConfig] -->|"Fields"| C_Params["architecture_planning<br/>exec_fix_max_iterations<br/>tree_search_enabled"]
    [FigureAgentConfig] -->|"Fields"| F_Params["min_figures<br/>max_figures<br/>strict_mode"]
```

**Configuration Reference:**
- **CodeAgent:** Configured via `CodeAgentConfig`. Controls `architecture_planning`, `sequential_generation`, and `tree_search_enabled` [researchclaw/pipeline/code_agent.py:42-77]().
- **BenchmarkAgent:** Configured via `BenchmarkAgentConfig`. Orchestrates the 4-agent pipeline with settings for `tier_limit` and `max_iterations` [researchclaw/agents/benchmark_agent/orchestrator.py:33-49]().
- **FigureAgent:** Configured via `FigureAgentConfig`. Manages the visualization pipeline including `max_figures` and `render_timeout_sec` [researchclaw/agents/figure_agent/orchestrator.py:39-61]().

**Sources:** [researchclaw/pipeline/code_agent.py:41-77](); [researchclaw/agents/benchmark_agent/orchestrator.py:32-49](); [researchclaw/agents/figure_agent/orchestrator.py:38-61]()

---

## BenchmarkAgent Overview

The `BenchmarkAgent` is a four-agent system coordinated by the `BenchmarkOrchestrator`. It automates the selection of datasets and baselines to ensure experiments are grounded in standard metrics.

### Agent Roles
1. **SurveyorAgent**: Searches HuggingFace Hub and local knowledge bases for domain-relevant candidates [researchclaw/agents/benchmark_agent/orchestrator.py:183-187]().
2. **SelectorAgent**: Filters candidates based on hardware constraints (GPU memory), time budgets, and network policies [researchclaw/agents/benchmark_agent/orchestrator.py:188-197]().
3. **AcquirerAgent**: Generates data-loading code snippets and `setup.py` download scripts [researchclaw/agents/benchmark_agent/orchestrator.py:198-198]().
4. **ValidatorAgent**: Performs syntax checks via `ast.parse()`, verifies imports against `_BUILTIN_MODULES`, and conducts an LLM review for common pitfalls [researchclaw/agents/benchmark_agent/validator.py:37-195]().

**Output:** A `BenchmarkPlan` containing validated code and requirements [researchclaw/agents/benchmark_agent/orchestrator.py:58-88]().

**Sources:** [researchclaw/agents/benchmark_agent/orchestrator.py:163-200](); [researchclaw/agents/benchmark_agent/validator.py:23-34]()

---

## CodeAgent Overview

The `CodeAgent` implements a five-phase code generation system designed to produce robust experiment code.

### Phases of Operation
1. **Blueprint Planning**: Produces a deep implementation blueprint with per-file pseudocode and tensor shapes [researchclaw/pipeline/code_agent.py:207-211]().
2. **Sequential File Generation**: Generates files one-by-one following the dependency order from the blueprint [researchclaw/pipeline/code_agent.py:218-225]().
3. **Execution-in-the-Loop**: Runs code in a sandbox and feeds errors back for repair up to `exec_fix_max_iterations` [researchclaw/pipeline/code_agent.py:65-68]().
4. **Solution Tree Search**: Explores multiple candidate implementations (represented by `SolutionNode`) and selects the best based on sandbox evaluation [researchclaw/pipeline/code_agent.py:70-74]().
5. **Multi-Agent Review**: A final coder-reviewer dialog for quality assurance [researchclaw/pipeline/code_agent.py:75-77]().

**Output:** A `CodeAgentResult` containing the final file dictionary and validation logs [researchclaw/pipeline/code_agent.py:104-115]().

**Sources:** [researchclaw/pipeline/code_agent.py:1-21](); [researchclaw/pipeline/code_agent.py:41-77](); [researchclaw/pipeline/code_agent.py:85-101]()

---

## FigureAgent Overview

The `FigureAgent` manages the generation of academic visualizations through a coordinated multi-agent workflow handled by the `FigureOrchestrator`.

### Workflow
1. **FigureDecisionAgent**: Analyzes the paper draft to decide what figures are needed [researchclaw/agents/figure_agent/orchestrator.py:143-147]().
2. **PlannerAgent**: Analyzes `experiment_results.json` to determine chart types (e.g., `bar_comparison`, `training_curve`) [researchclaw/agents/figure_agent/orchestrator.py:150-154]().
3. **CodeGenAgent**: Generates visualization code (Python/Matplotlib or LaTeX/TikZ) using built-in templates like `_TEMPLATE_TRAINING_CURVE` [researchclaw/agents/figure_agent/codegen.py:1-11](); [researchclaw/agents/figure_agent/codegen.py:163-197]().
4. **RendererAgent**: Executes the generated code within a secure sandbox or Docker container [researchclaw/agents/figure_agent/renderer.py:52-63]().
5. **CriticAgent**: Evaluates the rendered output for visual clarity and compliance [researchclaw/agents/figure_agent/orchestrator.py:166-169]().
6. **NanoBananaAgent**: Specialized agent for conceptual/architectural images using Gemini [researchclaw/agents/figure_agent/orchestrator.py:171-178]().

**Output:** A `FigurePlan` containing the figure manifest and markdown references [researchclaw/agents/figure_agent/orchestrator.py:70-95]().

**Sources:** [researchclaw/agents/figure_agent/orchestrator.py:1-10](); [researchclaw/agents/figure_agent/renderer.py:1-13](); [researchclaw/agents/figure_agent/codegen.py:87-126]()

---

## CodeSearcher Agent

The `CodeSearcher` is a specialized retrieval agent that bridges the gap between abstract experiment design and concrete implementation by finding real-world patterns.

- **Unified Search**: Combines results from `search_openalex`, `search_semantic_scholar`, and `search_arxiv` with deduplication logic [researchclaw/literature/search.py:104-134]().
- **OpenAlex Integration**: Primary search backend using `search_openalex` for generous rate limits [researchclaw/literature/openalex_client.py:49-73]().
- **Citation Verification**: Uses a three-layer strategy implemented in `verify.py` (`verify_by_arxiv_id`, `verify_by_doi`, `verify_by_title`) to ensure retrieved references are not hallucinated [researchclaw/literature/verify.py:1-18]().

**Sources:** [researchclaw/literature/search.py:1-14](); [researchclaw/literature/verify.py:1-18](); [researchclaw/literature/openalex_client.py:1-16]()

---

