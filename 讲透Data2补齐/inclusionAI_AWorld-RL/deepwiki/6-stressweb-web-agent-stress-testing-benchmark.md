<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AWorld-RL · page 6 StressWeb: Web Agent Stress-Testing Benchmark · fetched 2026-11-22 -->

# StressWeb: Web Agent Stress-Testing Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [StressWeb/README.md](StressWeb/README.md)
- [StressWeb/website_simulatior/inject_failure_perturbation.py](StressWeb/website_simulatior/inject_failure_perturbation.py)
- [StressWeb/website_simulatior/inject_html_popup_perturbation.py](StressWeb/website_simulatior/inject_html_popup_perturbation.py)
- [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py](StressWeb/website_simulatior/inject_layout_chaos_perturbation.py)
- [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py](StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py)

</details>



StressWeb is a specialized benchmark framework designed to evaluate the robustness and adaptability of Large Language Model (LLM) web agents. Unlike standard benchmarks that test agents in ideal environments, StressWeb subjects agents to **adversarial conditions** and **perturbations**—ranging from layout chaos to semantic remapping—to measure their "stress" performance across 10 distinct functional scenarios [StressWeb/README.md:1-4]().

## System Overview

The StressWeb architecture consists of a website simulation layer that injects various perturbations into test environments, a centralized test runner for orchestrating model evaluations, and a multi-scenario evaluation framework.

### Core Components

| Component | Description | Key Files |
|:---|:---|:---|
| **Perturbation Injectors** | Scripts that modify the DOM/CSS/JS of test sites to create stress. | `website_simulatior/inject_*.py` |
| **Environment Manager** | Manages local web servers and port allocation for parallel testing. | [StressWeb/environment_manager.py:13-13]() |
| **Playwright Controller** | Handles browser interactions and action execution (click, type, etc.). | [StressWeb/playwright_controller.py:14-14]() |
| **Global Query Runner** | The main entry point for running large-scale evaluation batches. | [StressWeb/global_query_runner.py:16-16]() |

**Sources:** [StressWeb/README.md:5-20](), [StressWeb/README.md:181-193]()

## StressWeb Architecture: From Natural Language to Execution

The following diagram illustrates how a user query (Natural Language) is transformed into browser actions (Code Entity Space) within the StressWeb framework, specifically highlighting how perturbations are layered onto the environment.

### Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["User Query (e.g., 'Book a flight')"]
        Scenario["Scenario (e.g., transportation, ecom)"]
    end

    subgraph "Orchestration (Python)"
        Runner["global_query_runner.py"]
        EnvMan["environment_manager.py (PortManager)"]
        PWCtrl["playwright_controller.py"]
        WebAct["web_actions.py"]
    end

    subgraph "Environment Space (Browser/JS)"
        Injector["website_simulatior/inject_*.py"]
        DOM["Perturbed DOM Tree"]
        Storage["localStorage (Perturbation Logs)"]
    end

    Query --> Runner
    Scenario --> EnvMan
    Runner --> EnvMan
    Runner --> PWCtrl
    PWCtrl --> WebAct
    EnvMan --> Injector
    Injector --> DOM
    WebAct --> DOM
    DOM -.-> Storage
```
**Sources:** [StressWeb/README.md:5-20](), [StressWeb/website_simulatior/inject_failure_perturbation.py:30-32]()

## Perturbation Injection System

The benchmark introduces four primary categories of stress factors by injecting custom JavaScript and CSS into the target websites. These injectors are designed to test specific agent capabilities:

1.  **Layout Chaos**: Uses `MutationObserver` and CSS transforms to randomly shift element positions and sizes without hiding them, testing visual grounding [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:6-9]().
2.  **HTML Popups**: Intercepts clicks to display modal dialogs that require specific "Accept" or "Reject" logic to proceed [StressWeb/website_simulatior/inject_html_popup_perturbation.py:140-155]().
3.  **Failure Injection**: Randomly suppresses events (BLOCK), delays them (DELAY), or corrupts input data (PARTIAL) [StressWeb/website_simulatior/inject_failure_perturbation.py:129-135]().
4.  **Semantic Conflict**: Remaps interaction logic, such as requiring a double-click on all buttons instead of a single click [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:37-43]().

For details on the injection lifecycle and event capture, see **[Perturbation Injection System](#6.1)**.

**Sources:** [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:1-10](), [StressWeb/website_simulatior/inject_html_popup_perturbation.py:1-4](), [StressWeb/website_simulatior/inject_failure_perturbation.py:1-8](), [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:1-10]()

## Test Runner and Evaluation Framework

StressWeb includes 10 test scenarios covering common web tasks like calendar management, e-commerce, and file handling [StressWeb/README.md:181-193](). The evaluation is orchestrated by `global_query_runner.py`, which supports parallel execution and multiple model groups [StressWeb/README.md:90-100]().

### Scenario Mapping and Code Entities
```mermaid
graph LR
    subgraph "Scenarios (queries/)"
        S1["calendar (18 queries)"]
        S2["ecom (12 queries)"]
        S3["transportation (12 queries)"]
    end

    subgraph "Evaluation Logic (evaluator/)"
        Eval["comprehensive_batch_evaluator.py"]
        Log["global_summary_{timestamp}.json"]
    end

    subgraph "Execution Controllers"
        PM["PortManager (release_all_ports)"]
        WA["web_actions.py (execute_action)"]
    end

    S1 & S2 & S3 --> Eval
    Eval --> Log
    PM --> S1 & S2 & S3
    WA --> S1 & S2 & S3
```
**Sources:** [StressWeb/README.md:168-178](), [StressWeb/README.md:181-193](), [StressWeb/README.md:204-209]()

The framework utilizes a `PortManager` within `environment_manager.py` to prevent conflicts when running multiple web servers simultaneously [StressWeb/README.md:213-222](). Results are summarized into detailed JSON reports that include pass rates and error analysis [StressWeb/README.md:150-164]().

For details on the scenario logic and batch evaluation, see **[Test Runner and Evaluation Framework](#6.2)**.

**Sources:** [StressWeb/README.md:128-147](), [StressWeb/README.md:168-178](), [StressWeb/environment_manager.py:13-13]()

---

