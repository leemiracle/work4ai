<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 6 Agent Optimization System · fetched 2026-11-19 -->

# Agent Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-documentation/documentation/fern/add_cookbook_banner.js](apps/opik-documentation/documentation/fern/add_cookbook_banner.js)
- [sdks/opik_optimizer/Makefile](sdks/opik_optimizer/Makefile)
- [sdks/opik_optimizer/README.md](sdks/opik_optimizer/README.md)
- [sdks/opik_optimizer/notebooks/OpikOptimizerIntro.ipynb](sdks/opik_optimizer/notebooks/OpikOptimizerIntro.ipynb)
- [sdks/opik_optimizer/pyproject.toml](sdks/opik_optimizer/pyproject.toml)
- [sdks/opik_optimizer/setup.py](sdks/opik_optimizer/setup.py)
- [sdks/opik_optimizer/src/opik_optimizer/__init__.py](sdks/opik_optimizer/src/opik_optimizer/__init__.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/evolutionary_optimizer.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/evolutionary_optimizer.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/helpers.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/helpers.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/ops/crossover_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/ops/crossover_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/ops/mutation_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/ops/mutation_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/ops/population_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/evolutionary_optimizer/ops/population_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/few_shot_bayesian_optimizer/few_shot_bayesian_optimizer.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/few_shot_bayesian_optimizer/few_shot_bayesian_optimizer.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/few_shot_bayesian_optimizer/prompts.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/few_shot_bayesian_optimizer/prompts.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/hierarchical_reflective_optimizer/hierarchical_reflective_optimizer.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/hierarchical_reflective_optimizer/hierarchical_reflective_optimizer.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/meta_prompt_optimizer.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/meta_prompt_optimizer.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/__init__.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/__init__.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/candidate_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/candidate_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/evaluation_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/evaluation_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/halloffame_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/halloffame_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/result_ops.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/ops/result_ops.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/prompts.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/prompts.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/reporting.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/meta_prompt_optimizer/reporting.py)
- [sdks/opik_optimizer/src/opik_optimizer/algorithms/parameter_optimizer/parameter_optimizer.py](sdks/opik_optimizer/src/opik_optimizer/algorithms/parameter_optimizer/parameter_optimizer.py)
- [sdks/opik_optimizer/src/opik_optimizer/api_objects/chat_prompt.py](sdks/opik_optimizer/src/opik_optimizer/api_objects/chat_prompt.py)
- [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py](sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py)
- [sdks/opik_optimizer/src/opik_optimizer/utils/__init__.py](sdks/opik_optimizer/src/opik_optimizer/utils/__init__.py)
- [sdks/opik_optimizer/src/opik_optimizer/utils/core.py](sdks/opik_optimizer/src/opik_optimizer/utils/core.py)
- [sdks/python/setup.py](sdks/python/setup.py)

</details>



The Agent Optimization System (`opik-optimizer`) provides automatic prompt and agent optimization capabilities within the Opik platform [sdks/opik_optimizer/pyproject.toml:1-5](). It orchestrates iterative evaluation loops, tracks optimization history, and integrates with Opik experiments to systematically refine Large Language Model prompts and system configurations [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:89-165]().

This page provides a high-level architectural overview of the system. As a parent page, it introduces the core subsystems and delegates deep technical details to dedicated child pages:
- **[BaseOptimizer Framework](#6.1)** — Covers the `BaseOptimizer` abstract class, `optimize_prompt`, `OptimizationContext`, history state management, and the execution lifecycle.
- **[Optimization Algorithms](#6.2)** — Covers concrete optimization strategies including `MetaPromptOptimizer`, `FewShotBayesianOptimizer`, `EvolutionaryOptimizer`, `HierarchicalReflectiveOptimizer` (HRPO), `GepaOptimizer`, and `ParameterOptimizer`.
- **[Evaluation and LiteLLM Integration](#6.3)** — Covers `MetricFunction` candidate scoring, LiteLLM cross-provider abstraction, and experiment tracking.
- **[Optimization Studio (Backend and UI)](#6.4)** — Covers the backend optimization entities/DAOs, the python-backend studio runner, and frontend configuration forms and views.

---

## Architectural Overview

The agent optimization workflow spans the Python optimization SDK, the core Opik Python SDK, and the platform backend. The system follows a template method design pattern where `BaseOptimizer` [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:89]() orchestrates algorithm-agnostic hooks while concrete algorithms implement search and generation strategies.

Title: "AgentOptimizationArchitecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt[""Initial Prompt Template""]
        EvalDataset[""Evaluation Dataset""]
        ScoreMetric[""Objective Metric Function""]
    end

    subgraph "CodeEntitySpace"
        BaseOptimizer[""BaseOptimizer<br/>sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py""]
        AlgorithmImpl[""Concrete Algorithms<br/>sdks/opik_optimizer/src/opik_optimizer/algorithms/""]
        TaskEvaluator[""Task Evaluator<br/>sdks/opik_optimizer/src/opik_optimizer/core/evaluation.py""]
        OpikClient[""Opik Client<br/>opik.Opik()""]
    end

    UserPrompt --> BaseOptimizer
    EvalDataset --> BaseOptimizer
    ScoreMetric --> BaseOptimizer

    BaseOptimizer --> AlgorithmImpl
    AlgorithmImpl --> TaskEvaluator
    TaskEvaluator --> OpikClient
```
Sources: [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:89-165](), [sdks/opik_optimizer/src/opik_optimizer/core/evaluation.py:1-40]()

---

## Core Subsystems

### 1. BaseOptimizer Framework
The `BaseOptimizer` class defines the shared lifecycle for all optimization runs [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:89](). It handles input validation, baseline evaluation, token usage tracking, and result reporting. 

For detailed information on lifecycle hooks, state management, and context objects, see [BaseOptimizer Framework](#6.1).

Sources: [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:89-165]()

### 2. Optimization Algorithms
Concrete optimizer subclasses implement distinct search and optimization algorithms, ranging from Bayesian selection and evolutionary algorithms to meta-prompt refinement and hyperparameter tuning [sdks/opik_optimizer/src/opik_optimizer/__init__.py:18-31]().

For algorithm-specific parameters, heuristics, and strategies, see [Optimization Algorithms](#6.2).

Sources: [sdks/opik_optimizer/src/opik_optimizer/__init__.py:18-31]()

### 3. Evaluation and LiteLLM Integration
Candidate evaluation relies on user-supplied `MetricFunction` callables and dataset items evaluated concurrently [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:30](). Internal reasoning and generation calls are powered by LiteLLM with parameter drop safeguards enabled [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:15-60]().

For details on scoring metrics, LiteLLM configuration, and experiment logging, see [Evaluation and LiteLLM Integration](#6.3).

Sources: [sdks/opik_optimizer/src/opik_optimizer/base_optimizer.py:15-60]()

### 4. Optimization Studio (Backend and UI)
The optimization platform integrates server-side execution through backend optimization entities, data access objects, job queues in `opik-python-backend`, and management interfaces in `opik-frontend`.

For backend persistence models, execution runners, and UI configuration forms, see [Optimization Studio (Backend and UI)](#6.4).

Sources: [sdks/opik_optimizer/pyproject.toml:1-11]()

---

