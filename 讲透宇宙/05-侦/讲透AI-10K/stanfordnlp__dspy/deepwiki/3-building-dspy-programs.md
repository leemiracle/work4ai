<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 3 Building DSPy Programs · fetched 2026-11-19 -->

# Building DSPy Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api/optimizers/SIMBA.md](docs/docs/api/optimizers/SIMBA.md)
- [docs/docs/cheatsheet.md](docs/docs/cheatsheet.md)
- [dspy/predict/__init__.py](dspy/predict/__init__.py)
- [dspy/predict/best_of_n.py](dspy/predict/best_of_n.py)
- [dspy/predict/chain_of_thought.py](dspy/predict/chain_of_thought.py)
- [dspy/predict/predict.py](dspy/predict/predict.py)
- [dspy/predict/refine.py](dspy/predict/refine.py)
- [dspy/predict/retry.py](dspy/predict/retry.py)
- [dspy/teleprompt/infer_rules.py](dspy/teleprompt/infer_rules.py)
- [dspy/teleprompt/simba.py](dspy/teleprompt/simba.py)
- [dspy/teleprompt/simba_utils.py](dspy/teleprompt/simba_utils.py)
- [tests/adapters/test_reasoning.py](tests/adapters/test_reasoning.py)
- [tests/predict/test_chain_of_thought.py](tests/predict/test_chain_of_thought.py)
- [tests/predict/test_predict.py](tests/predict/test_predict.py)

</details>



DSPy programs are constructed by composing modular components that map declarative task definitions to underlying language model executions. This parent page provides a high-level overview of program architecture, execution flow, and module organization, serving as a gateway to the detailed child pages.

**Key concepts covered:**
- Declarative task specification via Signatures [dspy/signatures/signature.py:1-50]()
- Foundational execution using `dspy.Predict` [dspy/predict/predict.py:45-58]()
- Multi-step reasoning and compositional pipelines [dspy/predict/module.py:1-40]()

For comprehensive documentation, see the child pages: [Predict Module](#3.1), [Reasoning Strategies](#3.2), [Tool Integration & Function Calling](#3.3), [Custom Types & Multimodal Support](#3.4), [Module Composition & Refinement](#3.5), [History & Conversation Management](#3.6), and [Flex Modules & Experimental Decision Types](#3.7).

## Program Architecture and Bridge to Code Entities

DSPy bridges natural language problem descriptions ("Natural Language Space") directly to executable Python objects ("Code Entity Space"). The flow below illustrates how string or class-based signatures instantiate `Module` classes (such as `Predict` or `ChainOfThought`) which invoke the underlying `BaseLM` client via adapters.

### Program Construction and Execution Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Task[""Task Description: "question -> answer" ""]
        NL_Prompt[""Prompt Instructions & Examples""]
    end

    subgraph "Code_Entity_Space"
        Sig[""dspy.Signature (dspy/signatures/signature.py)""]
        Mod[""dspy.Predict / dspy.ChainOfThought (dspy/predict/predict.py)""]
        Adapter[""dspy.ChatAdapter / dspy.XMLAdapter (dspy/adapters/)""]
        Engine[""dspy.BaseLM / LM15Engine (dspy/clients/base_lm.py)""]
    end

    NL_Task --> Sig
    NL_Prompt --> Sig
    Sig --> Mod
    Mod --> Adapter
    Adapter --> Engine
```

**Sources:** [dspy/signatures/signature.py:1-50](), [dspy/predict/predict.py:45-58](), [dspy/clients/base_lm.py:1-30]()

## Sub-Topics and Module Types

### Predict Module
`dspy.Predict` is the foundational module that binds a `Signature` to an execution context, managing input validation, language model dispatch, state serialization (`dump_state`/`load_state`), and demonstration tracking. For complete initialization parameters, forward pass orchestration, and configuration precedence, see [Predict Module](#3.1).

**Sources:** [dspy/predict/predict.py:45-125](), [tests/predict/test_predict.py:47-93]()

### Reasoning Strategies
To handle complex multi-step problems, DSPy provides specialized reasoning wrappers like `dspy.ChainOfThought`, `dspy.ReAct`, `dspy.ReActV2`, `dspy.ProgramOfThought`, and `dspy.MultiChainComparison`. These modules automatically inject rationale or plan fields into signatures, integrate native model reasoning flags, or orchestrate iterative tool loops. For details, see [Reasoning Strategies](#3.2).

**Sources:** [dspy/predict/chain_of_thought.py:12-60](), [dspy/predict/__init__.py:1-25]()

### Tool Integration & Function Calling
DSPy supports dynamic execution via tool registration, handling `Tool` and `ToolCalls` primitives, converting LangChain tools, and powering agent loops in `ReAct` and `CodeAct`. For tool definitions, execution sandboxes, and adapter integrations, see [Tool Integration & Function Calling](#3.3).

**Sources:** [dspy/predict/react.py:1-30](), [docs/docs/cheatsheet.md:56-66]()

### Custom Types & Multimodal Support
Adapters and signatures support complex input/output types beyond standard strings and numbers, including `Image`, `Audio`, `File`, `Code`, `Document`, `Citations`, and `BoundingBox`. For type declarations and schema serialization rules, see [Custom Types & Multimodal Support](#3.4).

**Sources:** [dspy/adapters/decision.py:1-20]()

### Module Composition & Refinement
Complex applications compose multiple modules inside custom `dspy.Module` subclasses. DSPy also provides combinatorial and reflective wrapper modules such as `dspy.Retry`, `dspy.Parallel`, `dspy.BestOfN`, `dspy.Refine`, `dspy.Ensemble`, and `dspy.Avatar` to manage execution retries, parallel branches, and reward-driven improvements. For details, see [Module Composition & Refinement](#3.5).

**Sources:** [dspy/predict/best_of_n.py:7-49](), [dspy/predict/refine.py:41-97](), [docs/docs/cheatsheet.md:86-100]()

### History & Conversation Management
Multi-turn dialogues and conversational contexts are managed using `dspy.History`. This structure tracks message sequences and integrates seamlessly with adapters to preserve context across interactions. For implementation details, see [History & Conversation Management](#3.6).

**Sources:** [tests/test_chain_of_thought.py:125-149]()

### Flex Modules & Experimental Decision Types
The experimental `dspy/predict/flex` subsystem provides advanced context and bridge primitives, alongside decision types (`Noul`, `Score`, `Choice`) calibrated via ReAnchor mechanisms. For architectural design and experimental usage, see [Flex Modules & Experimental Decision Types](#3.7).

**Sources:** [dspy/predict/predict.py:10-12]()

---

