<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · extra page RLM: Recursive Language Model · fetched 2026-11-19 -->

# Rle: Recursive Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/modules/RLM.md](docs/docs/api/modules/RLM.md)
- [docs/docs/diving-deeper/built-in-module-variants.md](docs/docs/diving-deeper/built-in-module-variants.md)
- [docs/docs/diving-deeper/rlm.md](docs/docs/diving-deeper/rlm.md)
- [dspy/adapters/types/history.py](dspy/adapters/types/history.py)
- [dspy/predict/rlm.py](dspy/predict/rlm.py)
- [dspy/primitives/code_interpreter.py](dspy/primitives/code_interpreter.py)
- [dspy/primitives/repl_types.py](dspy/primitives/repl_types.py)
- [tests/predict/test_rlm.py](tests/predict/test_rlm.py)

</details>



This page documents the technical architecture, implementation details, and data flow of `dspy.RLM` (Recursive Language Model), the code-executing and REPL-driven recursive reasoning subsystem in DSPy. It covers the `RLM` module class, the `CodeInterpreter` protocol and its implementations, REPL state and history types (`repl_types`), and execution budget management.

---

## 1. Overview and Core Philosophy of `dspy.RLM`

`dspy.RLM` addresses context degradation ("context rot") by separating the *variable space* (large contexts, corpora, or data structures stored inside a Python REPL session) from the *token space* (the tokens processed directly by the primary language model) [docs/docs/diving-deeper/rlm.md:9-11](). Instead of feeding large documents directly into prompt windows, RLM initializes a sandboxed environment where the LLM writes and executes Python code to inspect metadata, slice snippets, perform searches, and recursively invoke sub-LLMs via `llm_query` or `llm_query_batched` [docs/docs/api/modules/RLM.md:78-87](), [docs/docs/diving-deeper/rlm.md:9-26]().

The module is defined as `RLM` in `dspy/predict/rlm.py` and inherits from `Module` [dspy/primitives/module.py]().

Title: RLM Conceptual to Code Mapping
```mermaid
graph TD
    A["NaturalLanguageContext"] -->|"ExposedAsMetadata"| B["REPLVariable"]
    C["RecursiveReasoningModule"] -->|"ImplementedBy"| D["RLM"]
    E["ActionPromptTemplate"] -->|"DefinedBy"| F["ACTION_INSTRUCTIONS_TEMPLATE"]
    G["SubLLMQueryTool"] -->|"InvokedAs"| H["llm_query"]
    I["SandboxEnvironment"] -->|"ManagedBy"| J["PythonInterpreter"]
```
Sources: [dspy/predict/rlm.py:69-90](), [dspy/primitives/repl_types.py:38-48](), [docs/docs/diving-deeper/rlm.md:9-26]()

---

## 2. Constructor Parameters and Initialization

The `RLM` constructor configures execution limits, sub-models, and interpreter factories [docs/docs/api/modules/RLM.md:133-145]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `signature` | `str \| Signature` | Required | Defines input and output fields (e.g., `"context, query -> answer"`) [docs/docs/api/modules/RLM.md:137]() |
| `max_iters` | `int` | `20` | Maximum REPL interaction loops before invoking fallback extraction [docs/docs/api/modules/RLM.md:138]() |
| `max_llm_calls` | `int` | `50` | Maximum cumulative `llm_query` / `llm_query_batched` calls per execution [docs/docs/api/modules/RLM.md:139]() |
| `max_output_chars` | `int` | `10_000` | Maximum characters to include from REPL stdout per entry [docs/docs/api/modules/RLM.md:140]() |
| `verbose` | `bool` | `False` | Enables detailed execution logging [docs/docs/api/modules/RLM.md:141]() |
| `tools` | `list[Union[Callable, dspy.Tool]]` | `None` | Additional tool functions callable from interpreter code [docs/docs/api/modules/RLM.md:142]() |
| `sub_lm` | `dspy.LM` | `None` | LM used for recursive sub-queries (`llm_query`). Defaults to `dspy.settings.lm` [docs/docs/api/modules/RLM.md:143]() |
| `interpreter_factory` | `Callable[[], CodeInterpreter]` | `PythonInterpreter` | Factory creating one `CodeInterpreter` instance per invocation [docs/docs/api/modules/RLM.md:144]() |

Sources: [docs/docs/api/modules/RLM.md:133-145]()

---

## 3. Code Interpreter Subsystem (`code_interpreter`)

Code execution is decoupled from the RLM module via the `CodeInterpreter` protocol defined in `dspy/primitives/code_interpreter.py` [dspy/primitives/code_interpreter.py:57-162]().

### Protocol Definition and Lifecycle
Implementations must satisfy the `CodeInterpreter` protocol:
1. `start()`: Initialize interpreter resources (can be lazy) [dspy/primitives/code_interpreter.py:107-122]().
2. `execute(code, variables)`: Run Python code within the session state, returning `FinalOutput`, `str`, or collection results [dspy/primitives/code_interpreter.py:124-154]().
3. `shutdown()`: Release execution environment resources [dspy/primitives/code_interpreter.py:156-162]().

### Built-in Interpreter Implementations
* `PythonInterpreter`: Manages a Deno/Pyodide WebAssembly sandbox, ensuring isolated execution with no direct host filesystem or network access [dspy/primitives/python_interpreter.py](), [docs/docs/diving-deeper/rlm.md:37]().
* `LocalInterpreter`: Executes code in a local CPython process (intended for trusted environments) [dspy/primitives/local_interpreter.py](), [docs/docs/diving-deeper/rlm.md:37]().
* `MockInterpreter`: Provides scriptable responses for testing unit suites without runtime dependencies [tests/mock_interpreter.py:45]().

### Error and Output Types
* `CodeInterpreterError`: Base class for fatal or setup-level failures [dspy/primitives/code_interpreter.py:24-31]().
* `CodeExecutionError`: Raised on runtime errors in submitted user code or tools [dspy/primitives/code_interpreter.py:34-36]().
* `FinalOutput`: Returned by `execute()` when `SUBMIT()` is invoked in the REPL, signalling termination [dspy/primitives/code_interpreter.py:38-43]().
* `resolve_interpreter_factory()`: Resolves the active factory hierarchy (constructor arg $\rightarrow$ `dspy.settings.interpreter_factory` $\rightarrow$ `PythonInterpreter`) [dspy/primitives/code_interpreter.py:10-12]().

Title: Interpreter Protocol and Resolution Architecture
```mermaid
graph TD
    A["CodeInterpreterProtocol"] -->|"ImplementedBy"| B["PythonInterpreter"]
    A -->|"ImplementedBy"| C["LocalInterpreter"]
    A -->|"ImplementedBy"| D["MockInterpreter"]
    E["InterpreterResolution"] -->|"ResolvedBy"| F["resolve_interpreter_factory"]
    G["ExecutionResult"] -->|"SignalsCompletion"| H["FinalOutput"]
```
Sources: [dspy/primitives/code_interpreter.py:24-162]()

---

## 4. REPL Types and Execution History (`repl_types`)

The `dspy.primitives.repl_types` module structures variables, history, and interaction steps.

### Key Data Structures
* `REPLVariable`: Represents metadata regarding variables available inside the REPL namespace [dspy/primitives/repl_types.py:38-48](). It tracks `name`, `type_name`, `desc`, `constraints`, `total_length`, and a truncated `preview` string [dspy/primitives/repl_types.py:38-46](). Constructed via `REPLVariable.from_value()` [dspy/primitives/repl_types.py:51-57]().
* `REPLEntry`: Records a single turn consisting of `reasoning`, executed `code`, and captured `output` [dspy/primitives/repl_types.py:120-126](). It formats output with head-and-tail truncation via `REPLEntry.format_output()` [dspy/primitives/repl_types.py:156-164]().
* `REPLHistory`: Container managing the list of interaction entries across the execution loop [dspy/primitives/repl_types.py]().
* Serialization Tags: Uses `REPL_TYPE_KEY` (`__dspy_repl__`) to distinguish REPL history items during JSON round-tripping [dspy/primitives/repl_types.py:117-140]().

Sources: [dspy/primitives/repl_types.py:38-140]()

---

## 5. Execution Data Flow and Recursive Sub-LLM Budgeting

During `forward()`, `RLM` coordinates execution across iterative turns.

```mermaid
sequenceDiagram
    participant User
    participant RLM as RLM.forward()
    participant Pred as generate_action Predictor
    participant Interp as CodeInterpreter
    participant SubLM as llm_query Sub-LLM

    User->>RLM: Call with inputs (e.g. context, query)
    RLM->>Interp: Start session & inject input variables
    loop Up to max_iters turns
        RLM->>Pred: Generate action (metadata + REPLHistory)
        Pred-->>RLM: Return code block & reasoning
        RLM->>Interp: execute(code)
        alt Code calls llm_query
            Interp->>SubLM: Execute recursive prompt
            SubLM-->>Interp: Return snippet result
        end
        Interp-->>RLM: Return stdout or FinalOutput
        alt SUBMIT() called
            RLM->>Interp: Shutdown interpreter
            RLM-->>User: Return Prediction (answer, trajectory)
        end
    end
    Note over RLM: If max_iters exhausted without SUBMIT
    RLM->>Pred: Invoke extract fallback pass
    Pred-->>RLM: Generate final output fields
    RLM-->>User: Return fallback Prediction
```
Sources: [dspy/predict/rlm.py:113-129](), [docs/docs/diving-deeper/rlm.md:17-46]()

### Sub-LLM Call Budgeting
Recursive query calls are governed by `_LLMCallBudget`, ensuring that generated code cannot create runaway loops [dspy/predict/rlm.py:113-129](). Each call to `llm_query()` or individual prompts inside `llm_query_batched()` decrements or checks against the shared limit `max_llm_calls` [dspy/predict/rlm.py:121-128](). Exceeding the threshold raises an execution error fed back into the REPL loop [docs/docs/diving-deeper/rlm.md:29]().

### Extract Fallback
If the LLM reaches `max_iters` iterations without invoking `SUBMIT()`, `RLM` executes a fallback `extract` predictor [docs/docs/diving-deeper/rlm.md:44-46]() that reads the variable metadata and full `REPLHistory` to synthesize the required signature output fields.

Sources: [dspy/predict/rlm.py:113-129](), [docs/docs/diving-deeper/rlm.md:17-46]()

---

