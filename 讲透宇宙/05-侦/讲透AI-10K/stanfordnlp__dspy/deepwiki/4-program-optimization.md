<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 4 Program Optimization · fetched 2026-11-19 -->

# Program Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/utils/disable_litellm_logging.md](docs/docs/api/utils/disable_litellm_logging.md)
- [docs/docs/api/utils/enable_litellm_logging.md](docs/docs/api/utils/enable_litellm_logging.md)
- [docs/docs/faqs.md](docs/docs/faqs.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/learn/optimization/optimizers.md](docs/docs/learn/optimization/optimizers.md)
- [docs/docs/learn/optimization/overview.md](docs/docs/learn/optimization/overview.md)
- [docs/docs/roadmap.md](docs/docs/roadmap.md)
- [dspy/teleprompt/__init__.py](dspy/teleprompt/__init__.py)
- [dspy/teleprompt/copro_optimizer.py](dspy/teleprompt/copro_optimizer.py)
- [dspy/teleprompt/signature_opt.py](dspy/teleprompt/signature_opt.py)
- [dspy/teleprompt/teleprompt_optuna.py](dspy/teleprompt/teleprompt_optuna.py)

</details>



## Purpose and Scope

This page provides a high-level technical guide to DSPy's optimization system, referred to in the codebase as the **Teleprompter** system [docs/docs/learn/optimization/optimizers.md:5](). A DSPy optimizer is an algorithm that tunes the parameters of a DSPy program—specifically the natural language prompts (instructions and demonstrations) and/or the LM weights—to maximize a specified metric [docs/docs/learn/optimization/optimizers.md:8-9]().

The system follows a "compile-then-run" philosophy where a declarative program is passed through an optimizer to produce an executable, high-performing artifact. Optimizers typically require three inputs: the program (`student`), a metric function, and a training set (`trainset`) [dspy/teleprompt/bootstrap.py:84-85]().

As a parent page, this document outlines the high-level architecture and concepts. For detailed implementation mechanics, refer to the child pages:
- **[Optimization Overview](#4.1)** — Philosophy, the compile-then-run model, and selection logic for different optimizers [docs/docs/learn/optimization/overview.md:6-12]().
- **[Evaluation Framework](#4.2)** — `dspy.Evaluate`, parallel execution, and `EvaluationResult` handling [dspy/evaluate/evaluate.py:48-64]().
- **[Few-Shot Optimizers](#4.3)** — `BootstrapFewShot`, `LabeledFewShot`, `KNNFewShot`, and `BootstrapFewShotWithRandomSearch` [dspy/teleprompt/bootstrap.py:36](), [dspy/teleprompt/vanilla.py:15](), [dspy/teleprompt/random_search.py:27]().
- **[MIPROv2: Instruction & Parameter Optimization](#4.4)** — Bayesian optimization of instructions and demonstrations [dspy/teleprompt/mipro_optimizer_v2.py:60]().
- **[GEPA & SIMBA: Reflective and Stochastic Optimization](#4.5)** — Evolution, self-reflective improvement rules, and trajectory reflection [dspy/teleprompt/simba.py:12](), [dspy/teleprompt/__init__.py:17]().
- **[Fine-tuning & Weight Optimization](#4.6)** — `BootstrapFinetune` and reinforcement learning workflows like `GRPO` for distilling programs into weight updates [dspy/teleprompt/bootstrap_finetune.py:10]().

Sources: [docs/docs/learn/optimization/optimizers.md:5-9](), [dspy/teleprompt/bootstrap.py:84-85](), [dspy/teleprompt/teleprompt.py:6-33]()

## Optimization System Architecture

DSPy's optimization system transforms unoptimized programs into high-performing systems by automatically generating demonstrations, instructions, and weight updates. The system operates on three required inputs: a `dspy.Module` program, a metric function, and training examples stored as `dspy.Example` objects.

```mermaid
---
title: "Optimization Pipeline Architecture"
---
graph TB
    subgraph "Inputs [Code Entity Space]"
        Program[""dspy.Module (student)""]
        Metric[""metric: Callable (example, pred, trace) -> float""]
        Trainset[""trainset: list[dspy.Example]""]
    end
    
    subgraph "Teleprompter Base Class [dspy/teleprompt/teleprompt.py]"
        TP[""Teleprompter""]
        CompileMethod[""compile(student, trainset, teacher, valset)""]
    end
    
    subgraph "Optimizer Implementations"
        BootstrapFS[""BootstrapFewShot [dspy/teleprompt/bootstrap.py]""]
        MIPRO[""MIPROv2 [dspy/teleprompt/mipro_optimizer_v2.py]""]
        RandomSearch[""BootstrapFewShotWithRandomSearch [dspy/teleprompt/random_search.py]""]
        Ensemble[""Ensemble [dspy/teleprompt/ensemble.py]""]
    end
    
    subgraph "Evaluation System [dspy/evaluate/evaluate.py]"
        Evaluate[""Evaluate class""]
        EvalResult[""EvaluationResult""]
    end
    
    subgraph "Output"
        OptProgram[""Optimized dspy.Module (compiled=True)""]
    end
    
    Program --> CompileMethod
    Metric --> CompileMethod
    Trainset --> CompileMethod
    
    CompileMethod --> BootstrapFS
    CompileMethod --> MIPRO
    CompileMethod --> RandomSearch
    CompileMethod --> Ensemble
    
    BootstrapFS --> Evaluate
    MIPRO --> Evaluate
    RandomSearch --> Evaluate
    
    Evaluate --> EvalResult
    Metric --> Evaluate
    
    BootstrapFS --> OptProgram
    MIPRO --> OptProgram
    RandomSearch --> OptProgram
```

Sources: [dspy/teleprompt/teleprompt.py:6-23](), [dspy/evaluate/evaluate.py:48-64](), [dspy/teleprompt/bootstrap.py:36-46](), [dspy/teleprompt/random_search.py:27-40]()

## Core Components

### Teleprompter Base Class
The `Teleprompter` class defined at [dspy/teleprompt/teleprompt.py:6-33]() serves as the abstract base class for all optimization routines. It establishes the uniform interface via the `compile` method. Most optimizers accept a `student` program and an optional `teacher` program to trace executions [dspy/teleprompt/bootstrap.py:84-100](). For details, see [Optimization Overview](#4.1).

### Evaluation Framework (`dspy.Evaluate`)
The `Evaluate` utility class at [dspy/evaluate/evaluate.py:64-111]() drives performance validation across candidate programs. It manages parallel execution threads via `ParallelExecutor` [dspy/evaluate/evaluate.py:162]() and returns `EvaluationResult` telemetry [dspy/evaluate/evaluate.py:48-62](). For details, see [Evaluation Framework](#4.2).

### Metric Functions
Metrics act as the objective functions for DSPy programs. A metric is a `Callable` taking an `Example`, a `Prediction`, and an optional `trace` [dspy/evaluate/evaluate.py:149-153]() to compute a numeric score. During bootstrapping, traces passing specific score thresholds qualify as valid few-shot demonstrations [dspy/teleprompt/bootstrap.py:152-160]().

Sources: [dspy/teleprompt/teleprompt.py:6-33](), [dspy/evaluate/evaluate.py:48-153](), [dspy/teleprompt/bootstrap.py:84-160]()

## Optimizer Categories

DSPy provides a wide array of optimizers tailored to different tuning objectives:

| Category | Optimizers | Primary Purpose | Child Page Link |
| :--- | :--- | :--- | :--- |
| **Few-Shot** | `LabeledFewShot`, `BootstrapFewShot`, `KNNFewShot`, `BootstrapFewShotWithRandomSearch` | Synthesize few-shot demonstrations from labeled data or teacher traces | [Few-Shot Optimizers](#4.3) |
| **Instruction & Parameter** | `MIPROv2`, `COPRO`, `SIMBA`, `GEPA` | Jointly or iteratively optimize natural language instructions and prompts | [MIPROv2: Instruction & Parameter Optimization](#4.4), [GEPA & SIMBA: Reflective and Stochastic Optimization](#4.5) |
| **Weight Optimization** | `BootstrapFinetune`, `BetterTogether`, `GRPO` | Distill prompt programs into underlying model weights via fine-tuning or RL | [Fine-tuning & Weight Optimization](#4.6) |

Sources: [dspy/teleprompt/__init__.py:1-17](), [docs/docs/learn/optimization/optimizers.md:36-68]()

## Optimization Workflow

```mermaid
---
title: "Natural Language to Code Entity Mapping"
---
graph LR
    subgraph "Natural Language Space"
        Task[""Answer physics questions""]
        Success[""Metric: Exact Match""]
        Refinement[""Instruction Proposals""]
    end

    subgraph "Code Entity Space"
        Module[""dspy.Module (The Program)""]
        Sig[""dspy.Signature (The Interface)""]
        MetricFunc[""def metric(example, pred): ...""]
        Optimizer[""dspy.teleprompt.MIPROv2""]
        Evaluate[""dspy.evaluate.Evaluate""]
    end

    Task -.-> Sig
    Success -.-> MetricFunc
    Refinement -.-> Optimizer
    Module -- "Optimized by" --> Optimizer
    Optimizer -- "Evaluated by" --> Evaluate
    Optimizer -- "Produces" --> OptimizedModule[""Optimized dspy.Module""]
```

Sources: [dspy/teleprompt/mipro_optimizer_v2.py:60-79](), [dspy/evaluate/evaluate.py:118-128](), [docs/docs/learn/optimization/optimizers.md:24-32]()

The standard compile-then-run workflow proceeds through these phases:
1. **Define Program**: Instantiate a `dspy.Module` structure with appropriate `Signatures`.
2. **Define Metric**: Construct a scoring function evaluating program outputs [dspy/evaluate/evaluate.py:149]().
3. **Select Optimizer**: Pick a `Teleprompter` subclass based on data availability and optimization targets [dspy/teleprompt/__init__.py:1-17]().
4. **Compile**: Execute `optimizer.compile(student, trainset=...)` [dspy/teleprompt/bootstrap.py:84]().
5. **Evaluate**: Run `dspy.Evaluate` against a validation set to verify performance [dspy/evaluate/evaluate.py:117]().

Sources: [dspy/teleprompt/teleprompt.py:6-23](), [dspy/evaluate/evaluate.py:64-111](), [dspy/teleprompt/bootstrap.py:84-94]()

---

