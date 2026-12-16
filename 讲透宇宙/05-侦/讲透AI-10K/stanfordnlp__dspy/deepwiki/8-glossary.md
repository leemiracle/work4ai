<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/evaluation/EvaluationResult.md](docs/docs/api/evaluation/EvaluationResult.md)
- [docs/docs/api/experimental/Citations.md](docs/docs/api/experimental/Citations.md)
- [docs/docs/api/experimental/Document.md](docs/docs/api/experimental/Document.md)
- [docs/docs/api/primitives/Code.md](docs/docs/api/primitives/Code.md)
- [docs/docs/api/primitives/ToolCalls.md](docs/docs/api/primitives/ToolCalls.md)
- [docs/docs/api/utils/disable_litellm_logging.md](docs/docs/api/utils/disable_litellm_logging.md)
- [docs/docs/api/utils/enable_litellm_logging.md](docs/docs/api/utils/enable_litellm_logging.md)
- [docs/docs/faqs.md](docs/docs/faqs.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/docs/learn/optimization/optimizers.md](docs/docs/learn/optimization/optimizers.md)
- [docs/docs/learn/optimization/overview.md](docs/docs/learn/optimization/overview.md)
- [docs/docs/roadmap.md](docs/docs/roadmap.md)
- [dspy/__init__.py](dspy/__init__.py)
- [dspy/adapters/__init__.py](dspy/adapters/__init__.py)
- [dspy/adapters/types/__init__.py](dspy/adapters/types/__init__.py)
- [dspy/core/__init__.py](dspy/core/__init__.py)
- [dspy/core/types.py](dspy/core/types.py)
- [tests/clients/test_lm_direct_live.py](tests/clients/test_lm_direct_live.py)
- [tests/core/test_types.py](tests/core/test_types.py)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for onboarding engineers navigating the DSPy codebase. It covers vocabulary spanning declarative Signatures, bundled `lm15` execution layers, Teleprompters, Flex modules, ReAnchor calibration, and sandboxing infrastructure.

---

## Core Concepts & Data Primitives

### Signature
A declarative specification of input/output behavior for an LM call. Rather than hardcoding prompts, a Signature defines *what* a task does.
*   **Implementation**: Inherits from `dspy.Signature` [dspy/signatures/signature.py:1-7](). Utilizes `InputField` and `OutputField` to define types and descriptions [dspy/signatures/field.py:1-10]().
*   **Metaclass**: The `SignatureMeta` metaclass parses shorthand string signatures (e.g., `"question -> answer"`) into structured class definitions [dspy/signatures/signature.py:41-51]().
*   **Code Pointers**: `dspy/signatures/signature.py`, `dspy/signatures/field.py`.

### Module
A functional unit transforming inputs into outputs based on a `Signature`. Modules encapsulate state, execution flow, and parameters.
*   **Implementation**: Inherits from `dspy.Module`.
*   **Lifecycle**: Implements `forward` or `aforward` for synchronous/asynchronous execution [dspy/predict/predict.py:1-40]().
*   **Code Pointers**: `dspy/predict/predict.py`, `dspy/propose/grounded_proposer.py`.

### Example
The primary data unit used for training, evaluation, and few-shot prompting.
*   **Implementation**: `dspy.Example`, which separates inputs from labels.
*   **Code Pointers**: `dspy/primitives/example.py`.

### lm15 (Bundled Provider Stack)
The bundled engine and model interface stack replacing legacy third-party HTTP wiring for providers like OpenAI, Anthropic, and Gemini.
*   **Contract**: Enforces a canonical `Request` -> `Response` contract supporting chat, tool calls, and structured outputs [tests/clients/test_lm_direct_live.py:32-45]().
*   **Code Pointers**: `dspy/lm15/`, `dspy/_vendor/lm15/`.

**Bridge: Natural Language Space to Code Entity Space (Core Primitives)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_TASK["User Task: 'Classify sentiment'"]
        NL_PROMPT["Ad-hoc String Prompt"]
    end

    subgraph "Code Entity Space"
        SIG["dspy.Signature('text -> sentiment')"]
        MOD["dspy.Predict(SIG)"]
        EX["dspy.Example(text=..., sentiment=...)"]
        LM15["dspy.lm15.Request / Response"]
    end

    NL_TASK -- "Defined via" --> SIG
    SIG -- "Passed to" --> MOD
    EX -- "Feeds into" --> MOD
    MOD -- "Invokes" --> LM15
```

**Sources**: [dspy/signatures/signature.py:1-51](), [dspy/signatures/field.py:1-10](), [dspy/predict/predict.py:1-40](), [tests/clients/test_lm_direct_live.py:32-45]().

---

## Adapter System

The **Adapter** translates between high-level DSPy `Module` invocations and raw `BaseLM` execution requests [dspy/adapters/base.py:34-49]().

### ChatAdapter
The default adapter for chat-based LMs, formatting interactions using section headers like `[[ ## field_name ## ]]` [dspy/adapters/chat_adapter.py:29-39]().
*   **Fallback**: Automatically falls back to `JSONAdapter` if parsing fails [dspy/adapters/chat_adapter.py:84-94]().
*   **Code Pointers**: `dspy/adapters/chat_adapter.py`.

### JSONAdapter & XMLAdapter
Adapters enforcing structured outputs using provider-native features or custom schema validation.
*   **Code Pointers**: `dspy/adapters/json_adapter.py`, `dspy/adapters/xml_adapter.py`.

### Native Types
Specialized primitive wrappers such as `Tool`, `ToolCalls`, `Code`, `Image`, `Audio`, and `BoundingBox` handled by adapters during formatting and parsing [dspy/adapters/types/__init__.py:1-11]().
*   **Code Pointers**: `dspy/adapters/types/`, `docs/docs/api/primitives/Code.md`.

**Sources**: [dspy/adapters/base.py:34-49](), [dspy/adapters/chat_adapter.py:29-39](), [dspy/adapters/types/__init__.py:1-11]().

---

## Optimization & Teleprompters

**Teleprompters** (Optimizers) tune DSPy programs (prompts, hyperparameters, or LM weights) to maximize user-defined evaluation metrics [docs/docs/learn/optimization/optimizers.md:5-10]().

### Bootstrapping
The process of executing a program with a Teacher model to generate synthetic traces. Successful execution paths validated by a metric are retained as few-shot demonstrations [docs/docs/learn/optimization/optimizers.md:46-47]().
*   **Code Pointers**: `dspy/teleprompt/bootstrap.py`.

### MIPROv2
Multi-stage Instruction Proposal and Response Optimization. Combines data-aware instruction generation via `GroundedProposer` with Bayesian optimization (Optuna) to search the prompt/demonstration space [docs/docs/learn/optimization/optimizers.md:59-60]().
*   **Code Pointers**: `dspy/teleprompt/mipro_optimizer_v2.py`, `dspy/propose/grounded_proposer.py`.

### GEPA & SIMBA
Reflective and stochastic optimizers that use language models to analyze execution trajectories, generate self-reflective rules, or optimize mini-batch parameters [docs/docs/learn/optimization/optimizers.md:61-63]().
*   **Code Pointers**: `dspy/teleprompt/gepa/gepa.py`.

### GRPO
Group Relative Policy Optimization. Used in advanced fine-tuning workflows to distill prompt-based programs into updated LM weights via reinforcement learning [docs/docs/roadmap.md:45-46]().
*   **Code Pointers**: `dspy/teleprompt/grpo_optimizer.py`.

**Sources**: [docs/docs/learn/optimization/optimizers.md:5-64](), [docs/docs/roadmap.md:45-46]().

---

## Flex Modules & Experimental Decision Types

The **Flex** subsystem provides flexible execution contexts and decision-making primitives for experimental control flows.

### Flex Subsystem
Located under `dspy/predict/flex`, it manages execution contexts (`ctx`), bridges (`bridge`), and facade patterns for advanced control flow and decision routing.
*   **Code Pointers**: `dspy/predict/flex/`.

### Experimental Decision Primitives
*   **Noul, Score, Choice**: Primitives enabling probabilistic choice selection and scoring within experimental execution blocks.
*   **ReAnchor**: Calibration mechanism ensuring decision primitives remain aligned with probability distributions across model generations.

**Bridge: Natural Language Space to Code Entity Space (Flex & Decision Routing)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DECISION["User Query: 'Should we search or answer directly?'"]
    end

    subgraph "Code Entity Space"
        FLEX["dspy.predict.flex.Flex"]
        CHOICE["dspy.predict.flex.Choice"]
        REANCHOR["ReAnchor Calibration Layer"]
        LM_ENGINE["dspy.lm15.Request"]
    end

    NL_DECISION -- "Evaluated via" --> FLEX
    FLEX -- "Instantiates" --> CHOICE
    CHOICE -- "Calibrated by" --> REANCHOR
    REANCHOR -- "Dispatches" --> LM_ENGINE
```

**Sources**: `dspy/predict/flex/`, `dspy/__init__.py`.

---

## Execution, Sandboxing & RLM

### PythonInterpreter
A secure execution environment for running code generated by LMs (e.g., `ProgramOfThought`).
*   **Technology**: Uses **Deno** and **Pyodide** (WASM) sandbox bundles to isolate execution from the host filesystem and network [dspy/primitives/python_interpreter.py:97-103]().
*   **Communication**: Communicates via **JSON-RPC 2.0** over standard input/output streams [dspy/primitives/python_interpreter.py:60-85]().
*   **Code Pointers**: `dspy/primitives/python_interpreter.py`.

### RLM (Recursive Language Model)
A REPL-driven recursive reasoning module allowing models to execute code iteratively, inspect intermediate outputs, and refine reasoning paths.
*   **Code Pointers**: `dspy/primitives/rlm.py`.

**Sources**: [dspy/primitives/python_interpreter.py:60-103](), `dspy/primitives/rlm.py`.

---

## Evaluation & Technical Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Evaluate** | Utility class for running a DSPy program over a dataset and computing scores with multi-threading support. | `dspy/evaluate/evaluate.py` |
| **Metric** | A user-defined function scoring `(gold_example, prediction)` pairs to guide optimizers. | `dspy/teleprompt/mipro_optimizer_v2.py` |
| **Trace** | A recorded log of input/output interactions for every module during program execution. | `dspy/teleprompt/bootstrap.py` |
| **rollout_id** | An integer differentiator for request caching, forcing cache bypass when temperature > 0. | `dspy/clients/lm.py` |
| **request_cache** | Internal subsystem caching LM responses to minimize latency and API cost. | `dspy/clients/lm.py` |

**Sources**: `dspy/evaluate/evaluate.py`, `dspy/teleprompt/mipro_optimizer_v2.py`, `dspy/clients/lm.py`.