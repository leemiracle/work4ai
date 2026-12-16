<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · extra page Agent Loops and Sandbox Execution · fetched 2026-11-19 -->

# Agent Loops and Sandbox Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/visualize/tokenize_fn.py](.dev_scripts/visualize/tokenize_fn.py)
- [.dev_scripts/visualize/tokenize_fn_file.py](.dev_scripts/visualize/tokenize_fn_file.py)
- [recipe/verl_agent/__init__.py](recipe/verl_agent/__init__.py)
- [recipe/verl_agent/common/__init__.py](recipe/verl_agent/common/__init__.py)
- [recipe/verl_agent/common/agent_loop_verl_tool.py](recipe/verl_agent/common/agent_loop_verl_tool.py)
- [recipe/verl_agent/gsm8k_tool_example/gsm8k_tool_grpo_config.py](recipe/verl_agent/gsm8k_tool_example/gsm8k_tool_grpo_config.py)
- [recipe/verl_agent/gsm8k_tool_example/tool_config/gsm8k_tool_config.yaml](recipe/verl_agent/gsm8k_tool_example/tool_config/gsm8k_tool_config.yaml)
- [recipe/verl_agent/sandbox_example/__init__.py](recipe/verl_agent/sandbox_example/__init__.py)
- [recipe/verl_agent/sandbox_example/sandbox.py](recipe/verl_agent/sandbox_example/sandbox.py)
- [recipe/verl_agent/sandbox_example/sandbox_grpo_config.py](recipe/verl_agent/sandbox_example/sandbox_grpo_config.py)
- [recipe/verl_agent/sandbox_example/test_verl_tool_agent_loop.py](recipe/verl_agent/sandbox_example/test_verl_tool_agent_loop.py)
- [tests/rl/test_sandbox_pool.py](tests/rl/test_sandbox_pool.py)
- [tests/rl/test_session_server_endpoints.py](tests/rl/test_session_server_endpoints.py)
- [tests/rl/test_session_server_trace.py](tests/rl/test_session_server_trace.py)
- [tests/rl/test_trajectory_logging.py](tests/rl/test_trajectory_logging.py)
- [xtuner/v1/datasets/_hardcode_patch.py](xtuner/v1/datasets/_hardcode_patch.py)
- [xtuner/v1/rl/agent_loop/__init__.py](xtuner/v1/rl/agent_loop/__init__.py)
- [xtuner/v1/rl/agent_loop/agent_loop.py](xtuner/v1/rl/agent_loop/agent_loop.py)
- [xtuner/v1/rl/agent_loop/gsm8k_with_tool.py](xtuner/v1/rl/agent_loop/gsm8k_with_tool.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/__init__.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/__init__.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/compose.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/compose.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/judger.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/judger.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/local_run.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/local_run.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/runner.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/runner.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/schemas.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/schemas.py)
- [xtuner/v1/rl/agent_loop/localhost_agent_loop/stage.py](xtuner/v1/rl/agent_loop/localhost_agent_loop/stage.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/__init__.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/__init__.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/judger.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/judger.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/runner.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/runner.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py)
- [xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py](xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py)
- [xtuner/v1/rl/agent_loop/single_turn_agent_loop.py](xtuner/v1/rl/agent_loop/single_turn_agent_loop.py)
- [xtuner/v1/rl/evaluator.py](xtuner/v1/rl/evaluator.py)
- [xtuner/v1/rl/rollout/chat_template.py](xtuner/v1/rl/rollout/chat_template.py)
- [xtuner/v1/rl/rollout/session_server.py](xtuner/v1/rl/rollout/session_server.py)
- [xtuner/v1/rl/rollout/trace_store.py](xtuner/v1/rl/rollout/trace_store.py)
- [xtuner/v1/rl/utils/misc.py](xtuner/v1/rl/utils/misc.py)

</details>



Purpose and scope: This document details the Agent Loop hierarchy, sandbox execution architecture, prefix caching mechanisms (`RolloutTraceStore`), the `SessionServer` proxy, the hook system, and the `verl_agent` recipe in XTuner V1.

## AgentLoop Abstraction Hierarchy

The `AgentLoop` base class defines the interface for generating rollout samples. It manages tokenizers, processors, and optional judgers for reward computation [xtuner/v1/rl/agent_loop/agent_loop.py:62-130]().

### SingleTurnAgentLoop
Designed for standard RL tasks like math or general QA where the model provides a single response to a prompt. It calls the `RolloutController` to generate tokens and optionally invokes a `Judger` for immediate reward calculation [xtuner/v1/rl/agent_loop/single_turn_agent_loop.py:9-89]().

### AgentInSandboxLoop
A specialized loop for tool-using agents. It executes a sandbox pipeline defined in `RolloutState.extra_fields`. This loop facilitates complex multi-turn interactions where the agent may call tools, receive environment feedback, and continue generating until a termination condition is met [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1-23](). It uses an `AgentRolloutItem` to track the state of the sandbox execution [xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py:162-205]().

### AgentInLocalhostLoop
Similar to the sandbox loop but optimized for execution on the local host rather than an isolated container or remote sandbox. It is typically used for debugging or lightweight tool tasks that do not require strict security isolation [xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py:88-135]().

### GSM8KToolAgentLoop
A domain-specific implementation (`GSM8KToolAgentLoop`) that integrates tools directly into the rollout loop to solve mathematical reasoning tasks through iterative refinement [xtuner/v1/rl/agent_loop/gsm8k_with_tool.py]().

### Data Flow and Code Association
The following diagram bridges the natural language space of prompt-response rollouts to specific code entities across the agent loop hierarchy.

**Rollout Execution Path**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["TaskPromptAndResponse"] --> |"triggers"| PS["ProduceStrategy"]
    end

    subgraph "Agent Loop Space"
        PS --> |"invokes"| AL["AgentLoop.generate_group"]
        AL --> |"loops over samples"| GS["AgentLoop.generate_sample"]
    end

    subgraph "Code Entity Space"
        GS --> |"SingleTurn"| ST["SingleTurnAgentLoop.generate_sample"]
        GS --> |"RemoteSandbox"| ASL["AgentInSandboxLoop"]
        GS --> |"Localhost"| ALL["AgentInLocalhostLoop"]
        ST --> RC["RolloutController.generate"]
        ASL --> SB["SandboxStage"]
        SB --> ER["EntryRecord"]
    end

    PS[xtuner/v1/rl/agent_loop/agent_loop.py:62]
    AL[xtuner/v1/rl/agent_loop/agent_loop.py:125]
    GS[xtuner/v1/rl/agent_loop/agent_loop.py:165]
    ST[xtuner/v1/rl/agent_loop/single_turn_agent_loop.py:49]
    ASL[xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1]
    ALL[xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py:114]
    RC[xtuner/v1/rl/rollout/controller.py]
    SB[xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:36]
    ER[xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py:106]
```
Sources: [xtuner/v1/rl/agent_loop/agent_loop.py:62-130](), [xtuner/v1/rl/agent_loop/single_turn_agent_loop.py:49-89](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1-23](), [xtuner/v1/rl/agent_loop/localhost_agent_loop/agent_in_localhost_loop.py:88-135]()

---

## Sandbox Execution Environment and Hook System

For tool-using agents, XTuner provides a robust sandbox execution framework to safely run model-generated code or tool calls.

### SandboxPool and Lifecycle
The system manages a pool of sandbox environments via `SandboxPool`. A `SandboxStage` represents a sequence of execution phases: `pre-hooks` → `entries` → `post-hooks` [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1-17]().

### Hook System
Hooks inherit from the `Hook` base class, defining a uniform signature `async def __call__(client, item, record) -> None` [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:59-72](). Key hooks include:
*   **UploadHook / UploadChosenAgent / UploadAgentConfigSource**: Transfers necessary configuration files and agent code into the sandbox [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py]()
*   **ExecHook**: Triggers specific shell commands or agent daemon processes within the sandbox [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py]()
*   **DownloadHook / ReadFileHook**: Retrieves output artifacts and diagnostic files from the sandbox back to the host [xtuner/v1/rl/agent_loop/sandbox_agent_loop/hooks.py]()

### SessionServer Proxy
The `SessionServer` acts as an OpenAI-compatible / Anthropic-compatible reverse proxy [xtuner/v1/rl/rollout/session_server.py:1-43](). It intercepts generation requests from the agent, manages `session_id` routing, parses tool arguments (`_normalize_tool_call_arguments`) [xtuner/v1/rl/rollout/session_server.py:123-138](), and interfaces with the `RolloutTraceStore` to record tokenized segments and implement prefix caching [xtuner/v1/rl/rollout/session_server.py:80-92]().

**Sandbox Execution Architecture**
```mermaid
sequenceDiagram
    participant AL as AgentInSandboxLoop
    participant SS as SessionServer
    participant TS as RolloutTraceStore
    participant SB as SandboxPool

    AL->>SS: Chat Completion Request (session_id)
    SS->>TS: search(prompt_text)
    TS-->>SS: Longest Prefix Match (TreeNode)
    SS->>AL: Partial Generation / Tool Call
    AL->>SB: Execute Tool via ExecHook
    SB-->>AL: Tool Output via DownloadHook
    AL->>SS: Continue with Observation
```
Sources: [xtuner/v1/rl/rollout/session_server.py:1-43](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1-72](), [xtuner/v1/rl/rollout/trace_store.py:135-189]()

---

## Prefix Caching and RolloutTraceStore

To optimize multi-turn tool-use rollouts, XTuner implements a `RolloutTraceStore` backed by a `Trie` prefix tree [xtuner/v1/rl/rollout/trace_store.py:135-138]().

*   **Mechanism**: When an agent performs multiple turns, the prompt prefix is cached in `TreeNode` objects [xtuner/v1/rl/rollout/trace_store.py:119-133](). Subsequent turns query the Trie to match existing prefixes, reducing redundant tokenization and generation overhead.
*   **TokenizedSegment**: Stores segments containing `text`, `token_ids`, `labels`, `logprobs`, and `expert_key` (for MoE routing) [xtuner/v1/rl/rollout/trace_store.py:98-116]().
*   **Memory Management**: The `_free_ray_refs` utility recursively cleans up Ray `ObjectRef` references trapped inside objects to prevent memory leaks during distributed training [xtuner/v1/rl/rollout/trace_store.py:17-43]().

Sources: [xtuner/v1/rl/rollout/trace_store.py:17-138]()

---

## Verl Agent Recipe Integration

The `verl_agent` recipe integrates complex agentic workflows into XTuner's RL training pipeline using `AgentInSandboxLoop` and related configurations [recipe/verl_agent/common/agent_loop_verl_tool.py]().

*   **Integration Point**: Wraps tool-use environments with `AgentInSandboxLoopConfig`, enabling CPU resource management and custom pipeline overrides [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:1-23]().
*   **Reward Extraction**: Uses `_extract_reward_payload` to parse and aggregate rewards from judger metadata within each `AgentRolloutItem` [xtuner/v1/rl/agent_loop/sandbox_agent_loop/agent_in_sandbox_loop.py:172-182]().

**Key Classes and Components Summary**

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Agent Loop Base** | `AgentLoop` | Abstract base class for rollout loops [xtuner/v1/rl/agent_loop/agent_loop.py:62](). |
| **Sandbox Stage** | `SandboxStage` | Manages pre-hooks, entries, and post-hooks [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1](). |
| **State Container** | `RolloutState` / `AgentRolloutItem` | Tracks tokens, status, and execution metadata [xtuner/v1/data_proto/rl_data.py:13](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/schemas.py:162](). |
| **Trace Storage** | `Trie` / `RolloutTraceStore` | Implements prefix tree caching for multi-turn conversations [xtuner/v1/rl/rollout/trace_store.py:135](). |
| **Proxy Server** | `SessionServer` | Intercepts agent API requests and routes session data [xtuner/v1/rl/rollout/session_server.py:1](). |

Sources: [xtuner/v1/rl/agent_loop/agent_loop.py:62-130](), [xtuner/v1/rl/agent_loop/sandbox_agent_loop/sandbox.py:1-72](), [xtuner/v1/rl/rollout/trace_store.py:135-189](), [xtuner/v1/rl/rollout/session_server.py:1-43]()

---

