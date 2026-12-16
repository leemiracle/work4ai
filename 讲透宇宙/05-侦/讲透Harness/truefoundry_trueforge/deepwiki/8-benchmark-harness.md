<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 8 Benchmark Harness · fetched 2026-11-13 -->

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/.env.example](benchmark/.env.example)
- [benchmark/.gitignore](benchmark/.gitignore)
- [benchmark/Dockerfile](benchmark/Dockerfile)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/aggregate.py](benchmark/aggregate.py)
- [benchmark/bench_matrix.py](benchmark/bench_matrix.py)
- [benchmark/judge.py](benchmark/judge.py)
- [benchmark/mcp_config.example.json](benchmark/mcp_config.example.json)
- [benchmark/prompts/system.md](benchmark/prompts/system.md)
- [benchmark/requirements-deepagents.txt](benchmark/requirements-deepagents.txt)
- [benchmark/requirements.txt](benchmark/requirements.txt)
- [benchmark/setup.py](benchmark/setup.py)

</details>



The **Benchmark Harness** is a self-contained evaluation toolset designed to measure agent performance on complex, cross-system enterprise tasks [benchmark/README.md:1-12](). It provides a standardized framework to compare **TrueForge** against **Claude Managed Agents (CMA)** and **deepagents (LangGraph)** using a blind LLM judge to evaluate accuracy, cost, and latency side-by-side [benchmark/README.md:1-12]().

For detailed instructions on configuration and execution, see [Running the Benchmark](#8.1). For details on the underlying runner design and cost normalization models, see [Benchmark Architecture & Cost Model](#8.2).

## Overview of the Benchmark Suite

The benchmark measures an agent's ability to discover schemas, construct cross-system data joins, and synthesize grounded answers across three backend services exposed as MCP servers [benchmark/README.md:16-29]():
* **`pm`**: A Jira-style project management server [benchmark/README.md:21]()
* **`crm`**: A Salesforce-style CRM server [benchmark/README.md:22]()
* **`file-server`**: A Drive-style document store [benchmark/README.md:23]()

The suite utilizes the **L1-L2 tasks from DevRev's Enterprise-Bench** dataset [benchmark/README.md:32-34](). Each task consists of a prompt and strict grading criteria (`criteria.yaml`) [benchmark/README.md:38-43]().

### The Three Arms
The harness implements three execution arms, all sharing the same system prompt (`prompts/system.md`) [benchmark/README.md:49-59]():
* **`tfy` (TrueForge)**: Executes via TrueForge's native HTTP API (`/api/v1`) [benchmark/bench_matrix.py:42-96]() with an inline agent specification [benchmark/bench_matrix.py:48-77]().
* **`cma` (Claude Managed Agents)**: Executes via Anthropic-hosted cloud environments and agent sessions [benchmark/setup.py:30-59]().
* **`deepagents`**: Executes locally using LangGraph's `create_deep_agent` loop [benchmark/README.md:9-9]() and requires separate installation due to conflicting dependencies [benchmark/requirements-deepagents.txt:1-5]().

Sources: [benchmark/README.md:1-62](), [benchmark/bench_matrix.py:41-77](), [benchmark/setup.py:30-60](), [benchmark/requirements-deepagents.txt:1-5]()

## System Component Mapping

The following diagrams map the benchmark's conceptual processes to the underlying python modules and script entrypoints.

### Execution & Runner Architecture
This diagram illustrates how `setup.py` and `bench_matrix.py` drive the respective agent harnesses (`run_tfy`, `run_cma`).

```mermaid
graph TD
    subgraph "Setup & Orchestration"
        Setup["setup.py:setup_cma()"]
        Runner["bench_matrix.py:run_all()"]
    end

    subgraph "Harness Adapters"
        TFY["bench_matrix.py:run_tfy()"]
        CMA["bench_matrix.py (CMA Session)"]
        DA["bench_matrix.py (DeepAgents)"]
    end

    subgraph "TrueForge Server API"
        Sessions["/api/v1/sessions"]
        Turns["/api/v1/sessions/:id/turns"]
    end

    Setup --> CMA
    Runner --> TFY
    Runner --> CMA
    Runner --> DA
    TFY -- "POST /api/v1/sessions" --> Sessions
    TFY -- "GET /api/v1/sessions/:id/turns" --> Turns
```
Sources: [benchmark/bench_matrix.py:42-138](), [benchmark/setup.py:30-60]()

### Grading & Aggregation Pipeline
This diagram shows how raw outputs from `matrix.jsonl` are evaluated by `judge.py` and consolidated by `aggregate.py`.

```mermaid
graph LR
    subgraph "Execution Output"
        Matrix["results/matrix.jsonl"]
        Artifacts["results/<arm>/t<trial>/<task>.md"]
    end

    subgraph "Evaluation Scripts"
        Judge["judge.py:grade()"]
        Aggregator["aggregate.py:main()"]
    end

    subgraph "Final Summary"
        Grades["results/grades.jsonl"]
        Summary["results/summary.csv"]
    end

    Artifacts --> Judge
    Matrix --> Aggregator
    Judge -- "VERDICT: PASS/FAIL" --> Grades
    Grades --> Aggregator
    Aggregator --> Summary
```
Sources: [benchmark/judge.py:35-48](), [benchmark/aggregate.py:57-106]()

## Core Benchmark Modules

*   **`bench_matrix.py`**: The core resumable runner executing the `{arm × task × trial}` matrix with wall-clock timeouts and automated retries [benchmark/bench_matrix.py:1-15](). It includes the `run_tfy()` function for interacting with the TrueForge API [benchmark/bench_matrix.py:42-138]().
*   **`setup.py`**: Initializes the cloud environment, agents, and credential vaults for the `cma` arm [benchmark/setup.py:30-60](). It also provides guidance for TrueForge setup [benchmark/setup.py:68-74]().
*   **`judge.py`**: A blind LLM judge that evaluates answers strictly against `criteria.yaml` without access to reference values or harness identities [benchmark/judge.py:23-48](). It uses the `ANTHROPIC_API_KEY` and `JUDGE_MODEL` environment variables [benchmark/judge.py:21]().
*   **`aggregate.py`**: Normalizes token usage, computes costs via `cell_cost()` based on configured rates, and generates `summary.csv` [benchmark/aggregate.py:41-106]().

Sources: [benchmark/bench_matrix.py:1-15](), [benchmark/bench_matrix.py:42-138](), [benchmark/setup.py:30-60](), [benchmark/setup.py:68-74](), [benchmark/judge.py:21](), [benchmark/judge.py:23-48](), [benchmark/aggregate.py:41-106]()

## Child Pages

*   [Running the Benchmark](#8.1) — Step-by-step configuration guide, TrueForge prerequisites, executing arms, and running the judge pipeline.
*   [Benchmark Architecture & Cost Model](#8.2) — Internal runner implementation, polling strategies for long-running turns, cost normalization math, and Docker packaging.

---

