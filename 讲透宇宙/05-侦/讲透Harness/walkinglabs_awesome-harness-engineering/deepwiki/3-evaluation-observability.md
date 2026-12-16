<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/awesome-harness-engineering · page 3 Evaluation & Observability · fetched 2026-11-13 -->

# Evaluation & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Evaluation and observability in harness engineering represent the shift from anecdotal "vibe-based" testing to rigorous, automated measurement of agent performance. This page provides a high-level overview of how harness quality is quantified through trace analysis, deterministic verification, and standardized benchmarks.

The core objective is to move beyond measuring simple model accuracy and instead evaluate the entire **agent-harness system**. This includes how well the harness provides context, handles tool-call failures, and enforces architectural constraints during long-horizon tasks.

## Measurement Framework

Measuring an agent's success requires a multi-layered approach that bridges the gap between natural language goals and concrete code states.

### Trace Grading & Observability
Observability focuses on the "how" of an agent's trajectory. By capturing JSONL trace logs of every model interaction, tool call, and environment response, developers can apply trajectory critics to identify where a harness failed to provide necessary information or where an agent ignored a constraint. 

For details on trace logs and trajectory critics, see [Evals Methodology & Observability](#3.1).

### Deterministic Verifiers
Unlike standard LLM evals, harness evaluation often relies on deterministic verifiers—code-based checks (like test suites or linter outputs) that provide a binary pass/fail on the agent's work. This moves the evaluation from "does this look right?" to "does this function correctly in the runtime?"

### System Mapping: From Task to Execution
The following diagram illustrates how a high-level task is translated through the harness into measurable code entities and verified.

**Harness Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task (README.md)"]
        Critique["Trajectory Critic (LLM-as-a-Judge)"]
    end

    subgraph "Harness & Logic Space"
        Harness["Agent Harness"]
        Trace["JSONL Trace Logs"]
        Verifier["Deterministic Verifier (init.sh / tests)"]
    end

    subgraph "Code Entity Space"
        Files["Source Code (repo-local)"]
        Runtime["Sandboxed Runtime"]
        Output["Process Exit Codes / Stdout"]
    end

    Task --> Harness
    Harness --> Files
    Files --> Runtime
    Runtime --> Output
    Output --> Verifier
    Verifier --> Trace
    Trace --> Critique
```
Sources: [README.md:28-31](), [README.md:104-108]()

## Evals Methodology & Observability

Evaluating an agent is distinct from evaluating a static model. It requires measuring multi-turn interactions and the agent's ability to recover from errors. Methodology covers:
*   **Single-step vs. Full-run Evals**: Testing individual tool calls versus the entire task completion.
*   **Infrastructure Noise**: Managing flakiness in the sandboxed environment that might skew results.
*   **Workflow-level Measurement**: Assessing how the harness facilitates handoffs between different agent sessions.

For details, see [Evals Methodology & Observability](#3.1).

## Benchmark Landscape

Benchmarks provide the "ground truth" for validating harness improvements. The landscape ranges from coding-specific challenges to general-purpose OS navigation:
*   **SWE-bench**: Focuses on resolving real-world GitHub issues.
*   **Terminal-Bench/Harbor**: Tests proficiency in CLI environments.
*   **WebArena/OSWorld**: Measures agents acting across complex UI and operating system boundaries.

The choice of benchmark depends on whether the harness is optimized for context handling, tool calling, or long-horizon planning.

For details, see [Benchmark Landscape](#3.2).

## Bridging Logic and Execution

The evaluation process must map high-level instructions to the low-level execution feedback that the harness provides to the agent.

**Evaluation Feedback Loop**
```mermaid
graph LR
    subgraph "Harness Infrastructure"
        direction TB
        "JSONL_Logger"["JSONL Trace Logger"]
        "Env_Feedback"["Runtime Feedback (stderr/stdout)"]
    end

    subgraph "Evaluation Logic"
        direction TB
        "Verifier_Script"["deterministic_verifier.py / init.sh"]
        "Bench_Suite"["SWE-bench / Harbor"]
    end

    "Env_Feedback" --> "Verifier_Script"
    "Verifier_Script" --> "JSONL_Logger"
    "Bench_Suite" --> "Verifier_Script"
    "JSONL_Logger" --> "Score_Report"["Final Evaluation Score"]
```
Sources: [README.md:104-115](), [README.md:130-135]()

| Component | Role in Evaluation | Source |
| :--- | :--- | :--- |
| **JSONL Traces** | Captures the step-by-step trajectory for post-hoc analysis. | [README.md:104-108]() |
| **Deterministic Verifiers** | Uses `init.sh` or test runners to validate state changes. | [README.md:29-30]() |
| **Trajectory Critics** | LLM-based review of the agent's decision-making process. | [README.md:104-108]() |
| **Benchmarks** | Standardized datasets (e.g., GAIA, OSWorld) for comparative scoring. | [README.md:120-130]() |

Sources: [README.md:29-30](), [README.md:104-108](), [README.md:120-135]()

---

