<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 3 Infrastructure and Tooling · fetched 2026-12-07 -->

# Infrastructure and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.env.example](.env.example)

</details>



The CUA-Gym infrastructure provides the underlying execution and orchestration layer required to bridge high-level agent logic with real-world virtual machine environments. It handles the complexities of VM lifecycle management, parallel task execution, and robust communication with Large Language Models (LLMs).

## VM Environment Layer (env.py and env_cli.py)

The environment layer abstracts the interaction with Ubuntu-based virtual machines (VMs) where tasks are generated and verified. The core logic resides in the `Env` class [[env.py:120-130]](), which utilizes an `EnvConfig` [[env.py:30-45]]() object to manage parameters like instance types and network settings.

This layer supports two primary execution modes:
1.  **Aliyun ECS**: Automates the creation and destruction of cloud instances using Aliyun's SDK [[env.py:220-250]]().
2.  **Local/SSH**: Allows connecting to existing infrastructure via `SSHGateway` [[env.py:440-460]]() or executing commands on a `LocalExecutor` [[env.py:510-520]]().

The environment exposes high-level HTTP API operations to the orchestrator, including `execute` for bash commands, `run_python` for script execution, and `screenshot` for visual verification [[env.py:700-850]](). A command-line utility, `env_cli.py`, provides a manual interface for developers to manage these environments [[env_cli.py:10-50]]().

For details, see [VM Environment Layer (env.py and env_cli.py)](#3.1).

### Environment Interaction Flow
The following diagram illustrates how the `Env` class mediates between the local controller and the remote VM.

"VM Interaction Architecture"
```mermaid
graph LR
    subgraph "Controller Space"
        "Orchestrator" -- "uses" --> "Env[env.py]"
        "Env[env.py]" -- "configures" --> "EnvConfig[env.py]"
    end

    subgraph "Transport Layer"
        "Env[env.py]" -- "SSH/HTTP" --> "SSHGateway[env.py]"
        "SSHGateway[env.py]" -- "Tunnel" --> "RemoteVM"
    end

    subgraph "Remote Code Entity Space"
        "RemoteVM" -- "runs" --> "DesktopEnv"
        "RemoteVM" -- "executes" --> "reward_judge.py"
    end
```
Sources: [env.py:30-45](), [env.py:120-130](), [env.py:440-460](), [env.py:700-850]()

## Batch Orchestrator Runner (batch_orchestrator.py)

To scale task generation, `batch_orchestrator.py` manages the parallel execution of multiple tasks across a fleet of VMs. It leverages `asyncio` for high-concurrency management [[batch_orchestrator.py:100-120]]().

Key features include:
*   **Concurrency Control**: Limits the number of simultaneous VM instances to respect cloud quotas and local resource limits [[batch_orchestrator.py:150-160]]().
*   **State Persistence**: Uses `batch_status.json` to track the progress of each task, allowing the runner to resume from failures without re-running successful tasks [[batch_orchestrator.py:200-220]]().
*   **Agent Invocation**: For each task, it initializes the `orchestrator` agent defined in `.claude/settings.json` [[.claude/settings.json:17-20]]() to manage the adversarial loop between `setup-gen` and `reward-gen`.

For details, see [Batch Orchestrator Runner (batch_orchestrator.py)](#3.2).

Sources: [batch_orchestrator.py:100-120](), [batch_orchestrator.py:200-220](), [.claude/settings.json:17-20]()

## LLM Utilities (llm_utils.py and reward_judge.py)

The project centralizes LLM interactions and specialized verification logic into utility modules.

### LLM Callers
`llm_utils.py` defines a hierarchy of callers to provide a unified interface for different providers:
*   `BaseLLMCaller`: Abstract base class defining the interface [[llm_utils.py:40-50]]().
*   `OpenAILLMCaller`: Handles OpenAI-compatible endpoints using `OPENAI_API_KEY` [[llm_utils.py:80-100]]().
*   `ClaudeLLMCaller`: Specifically tuned for Anthropic's Claude models [[llm_utils.py:120-140]]().

These utilities include built-in caching and exponential backoff retry logic to handle API rate limits and transient failures [[llm_utils.py:200-230]]().

### Reward Verification
`reward_judge.py` is a specialized utility deployed directly to the worker VMs. It provides locked-down functions for the `reward-gen` agent to perform objective evaluations, such as:
*   `call_llm_judge`: Text-based evaluation of state [[reward_judge.py:50-70]]().
*   `call_vision_judge`: Image-based verification of GUI states [[reward_judge.py:80-100]]().
*   `call_video_vision_judge`: Temporal verification for tasks involving animations or video processing [[reward_judge.py:110-130]]().

For details, see [LLM Utilities (llm_utils.py and reward_judge.py)](#3.3).

### LLM Logic Mapping
This diagram maps the high-level LLM requirements to the specific implementation classes.

"LLM Utility Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "TaskSynthesis"
        "RewardVerdict"
        "VisualVerification"
    end

    subgraph "Code Entity Space"
        "TaskSynthesis" --> "OpenAILLMCaller[llm_utils.py]"
        "RewardVerdict" --> "ClaudeLLMCaller[llm_utils.py]"
        "VisualVerification" --> "call_vision_judge[reward_judge.py]"
        
        "OpenAILLMCaller[llm_utils.py]" -- "inherits" --> "BaseLLMCaller[llm_utils.py]"
        "ClaudeLLMCaller[llm_utils.py]" -- "inherits" --> "BaseLLMCaller[llm_utils.py]"
    end
```
Sources: [llm_utils.py:40-50](), [llm_utils.py:80-100](), [llm_utils.py:120-140](), [reward_judge.py:80-100]()

---

