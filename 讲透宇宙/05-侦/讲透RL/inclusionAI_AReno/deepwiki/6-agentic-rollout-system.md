<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 6 Agentic Rollout System · fetched 2026-11-13 -->

# Agentic Rollout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/api/agentic.py](areno/api/agentic.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [docs/cli/training.rst](docs/cli/training.rst)
- [docs/sdk/trainer.rst](docs/sdk/trainer.rst)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)

</details>



AReno is designed with an **agentic-by-default** philosophy. Unlike traditional RL frameworks that treat model output as a single terminal string, AReno views rollouts as multi-turn trajectories where the model can interact with external tools or environments during the training loop. This is enabled by a local, high-performance OpenAI-compatible proxy that runs alongside the training process.

### System Overview

The agentic rollout system bridges the gap between raw LLM inference and structured agent behavior. When a training run is configured with an agent function (via `--agent-fn`), the `RolloutSession` launches an internal HTTP server that intercepts `/v1/chat/completions` requests from the agent code. This allows standard OpenAI SDKs to be used for complex multi-step reasoning, tool use, and environment interaction while ensuring all generated tokens and logprobs are captured for the on-policy training step.

#### Core Components
*   **`RolloutSession`**: Manages the lifecycle of an agentic rollout, including the local HTTP proxy and the conversion of chat histories into training rows [areno/api/agentic.py:311-344]().
*   **`AgentBatch`**: Represents a batch of prompts expanded by the number of samples ($N$) required for RL algorithms [areno/api/agentic.py:69-80]().
*   **`ToolCallParser`**: A model-aware protocol that extracts structured tool calls from raw model text, supporting various model families like Qwen, Gemma, and MiniCPM [areno/api/tool_call_parser.py:27-34]().
*   **OpenAI Chat Helpers**: Utilities that normalize message formats and handle chat template rendering to ensure compatibility between diverse model architectures and the OpenAI API standard [areno/api/openai_chat.py:1-12]().

### Agentic Data Flow

The following diagram illustrates how a prompt moves from the dataset through the agentic proxy and back into the trainer as a tokenized trajectory.

**Diagram: Agentic Rollout Trajectory Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Logic)"
        A["run_agent(ctx, batch)"] -- "openai.ChatCompletion" --> B["_AgenticHTTPServer"]
        B -- "HTTP 200 (JSON)" --> A
    end

    subgraph "Code Entity Space (AReno Internal)"
        B <--> C["RolloutSession"]
        C -- "Inference Request" --> D["ArenoEngine (Inference)"]
        D -- "Tokens + Logprobs" --> C
        C -- "Assemble" --> E["AgentTrainBatch"]
    end

    subgraph "Training Space"
        E -- "Loss Calculation" --> F["PolicyOnlyTrainer / PPOTrainer"]
    end

    Sources: [areno/api/agentic.py:311-400](), [areno/api/openai_chat.py:117-175]()
```

### Key Subsystems

#### 1. Session and Trajectory Assembly
The `RolloutSession` is the central orchestrator. It expands a `PromptBatch` into an `AgentBatch`, where each prompt is replicated $N$ times [areno/api/agentic.py:81-90](). As the agent executes turns, the session appends these responses to a running trajectory, maintaining the correct token sequences and logprob alignments required for RL algorithms like PPO or GRPO.

For detailed implementation of the async lifecycle and trajectory merging, see **[RolloutSession and Trajectory Assembly](#6.1)**.

#### 2. Tool-Call Parsing and Normalization
Because different models use different special tokens (sentinels) for tool use (e.g., `<|tool_call|>` in Gemma vs `<tool_call>` in Qwen), AReno uses a registry of `ToolCallParser` implementations [areno/api/tool_call_parser.py:36-43](). These parsers ensure that regardless of the model's native format, the agent logic receives a clean OpenAI-style `tool_calls` object.

For details on parser auto-detection and message normalization, see **[Tool Call Parsers and OpenAI Chat Helpers](#6.2)**.

### Loss Masking and Policy Training
A critical feature of the agentic system is the `LossMaskPolicy`. In multi-turn trajectories, not all tokens should contribute to the policy gradient. By default, AReno trains on `assistant_text` and `assistant_tool_calls` but masks out `tool_results` (environment observations) and `user_prompt` tokens [areno/api/agentic.py:46-54](). This ensures the model is only penalized or rewarded for actions it actually took.

**Table: Default Loss Masking Behavior**
| Token Source | Trainable by Default | CLI Override |
| :--- | :--- | :--- |
| System/User Prompt | No | `--train-tool-results` (partial) |
| Assistant Text | Yes | N/A |
| Assistant Tool Calls | Yes | N/A |
| Tool/Environment Results | No | `--train-tool-results` |

Sources: [areno/api/agentic.py:46-54](), [docs/cli/training.rst:146-150]()

### Integration with Trainers
The agentic system is transparent to the underlying training algorithm. Whether using `SFT`, `GSPO`, or `PPO`, the trainer receives an `AgentTrainBatch` which contains standard tensors: `token_rows`, `loss_masks`, and `rollout_logprobs` [areno/api/agentic.py:108-118](). This abstraction allows any agentic environment to be optimized using the full suite of AReno's RL kernels.

**Diagram: Entity Association (Code to System)**
```mermaid
graph LR
    subgraph "System Logic"
        direction TB
        Proxy["OpenAI Proxy"]
        Parser["Tool Parser"]
        Storage["Trajectory Storage"]
    end

    subgraph "Code Entities"
        direction TB
        Proxy --- Entity1["_AgenticHTTPServer"]
        Parser --- Entity2["ToolCallParser Protocol"]
        Storage --- Entity3["_AgentSample"]
    end

    Sources: [areno/api/agentic.py:211-215](), [areno/api/tool_call_parser.py:27-32](), [areno/api/agentic.py:149-163]()
```

***

**Child Pages:**
*   **[RolloutSession and Trajectory Assembly](#6.1)**: Detailed walkthrough of async lifecycles and token row generation.
*   **[Tool Call Parsers and OpenAI Chat Helpers](#6.2)**: Model-specific parsing logic and message normalization.

---

