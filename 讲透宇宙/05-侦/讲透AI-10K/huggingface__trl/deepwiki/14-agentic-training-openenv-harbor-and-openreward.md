<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 14 Agentic Training: OpenEnv, Harbor and OpenReward · fetched 2026-11-19 -->

# Agentic Training: OpenEnv, Harbor and OpenReward

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/harbor.md](docs/source/harbor.md)
- [docs/source/openenv.md](docs/source/openenv.md)
- [docs/source/openreward.md](docs/source/openreward.md)
- [examples/async_grpo_harbor/README.md](examples/async_grpo_harbor/README.md)
- [examples/async_grpo_harbor/async_grpo_harbor.py](examples/async_grpo_harbor/async_grpo_harbor.py)
- [examples/async_grpo_harbor/launcher.py](examples/async_grpo_harbor/launcher.py)
- [tests/experimental/_openreward_echo_env.py](tests/experimental/_openreward_echo_env.py)
- [tests/experimental/test_openreward.py](tests/experimental/test_openreward.py)
- [trl/experimental/openreward/__init__.py](trl/experimental/openreward/__init__.py)
- [trl/experimental/openreward/_spec.py](trl/experimental/openreward/_spec.py)
- [trl/experimental/openreward/environment.py](trl/experimental/openreward/environment.py)

</details>



This page documents environment-based agentic training in TRL. TRL supports interactive, stateful training loops where LLMs and VLMs act as agents inside external environments—ranging from custom text environments to full sandboxed task suites and standard-compliant web services.

## Purpose and Scope

Unlike stateless tool calling where each function invocation is independent, environment-based training maintains state across turns, allowing an agent's actions to shape future observations and long-horizon outcomes. TRL integrates multiple environment frameworks under a unified specification contract, wiring directly into `GRPOTrainer` and its asynchronous variants.

This parent page provides a high-level architectural overview of OpenEnv, Harbor, and OpenReward integrations, tool-calling loops in GRPO, and available example environments. For deep technical details, see the child pages:
- For OpenEnv APIs, tool masking, and specific environments (echo, catch, wordle, sudoku, 2048, browsergym, sql_agent, CARLA), see [OpenEnv Interface and Examples](#14.1).
- For Harbor task harnesses, async rollouts, `AsyncGRPOTrainer`, and `HarnessRolloutWorker`, see [Harbor Harnesses and Async Rollouts](#14.2).

Sources: [docs/source/openenv.md:1-17](), [docs/source/openreward.md:1-12](), [docs/source/harbor.md:1-12]()

---

## Architectural Overview: Bridging Natural Language to Code

TRL's agentic training architecture bridges natural language instructions and completions with executable code entities and external environment backends. The following diagram maps the logical spaces to specific codebase components across OpenEnv, Harbor, and OpenReward.

**Title: Agentic Training Architecture and Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Prompt["Prompt & Task Instructions"]
        NL_Thought["Model Reasoning & Thought"]
        NL_Tool["Tool Call & Arguments"]
        NL_Obs["Environment Observation"]
    end

    subgraph "Code Entity Space (trl/)"
        GT["GRPOTrainer / AsyncGRPOTrainer"]
        Spec["OpenRewardSpec / HarborSpec"]
        EnvFac["environment_factory"]
        TCL["_tool_call_loop"]
        VLLM["VLLMClient / VLLMGeneration"]
    end

    subgraph "External Environment Space"
        OE["OpenEnv Server (WebSocket / HTTP)"]
        HB["Harbor Sandbox (Docker / E2B)"]
        ORS["OpenReward Server (ORS Protocol)"]
    end

    NL_Prompt --> GT
    GT --> Spec
    Spec --> EnvFac
    EnvFac -- "instantiates" --> RolloutEnv["_RolloutEnvironment / HarborEnv"]
    GT --> TCL
    TCL --> VLLM
    VLLM -- "generates" --> NL_Thought
    NL_Thought --> NL_Tool
    NL_Tool -- "executes method" --> RolloutEnv
    RolloutEnv --> OE
    RolloutEnv --> HB
    RolloutEnv --> ORS
    OE --> NL_Obs
    HB --> NL_Obs
    ORS --> NL_Obs
    NL_Obs --> TCL
```
Sources: [docs/source/openenv.md:110-121](), [docs/source/openreward.md:24-52](), [docs/source/harbor.md:38-65]()

---

## Environment Frameworks: OpenEnv, OpenReward, and Harbor

TRL provides native and protocol-based adapters for three major environment ecosystems, all conforming to a compatible `environment_factory` contract:

1. **OpenEnv**: Standardized framework for defining and interacting with environments via WebSocket or HTTP backends. Ideal for games, simulations, and web navigation ([docs/source/openenv.md:1-5]()).
2. **OpenReward**: An open ecosystem built on the Open Reward Standard (ORS), offering a language-agnostic HTTP/SSE protocol for tasks, tools, and sessions ([docs/source/openreward.md:1-5]()).
3. **Harbor**: A framework for running containerized agentic coding and data-analysis tasks in isolated sandboxes (`docker`, `e2b`) with held-out verifiers ([docs/source/harbor.md:1-4]()).

Sources: [docs/source/openenv.md:1-17](), [docs/source/openreward.md:1-12](), [docs/source/harbor.md:1-10]()

---

## Tool-Calling Loops in GRPO

When training agents with `GRPOTrainer`, the trainer executes an internal multi-turn tool-calling loop. When a model generates tool calls alongside or instead of final completions, the trainer intercepts these calls, executes the corresponding methods on the instantiated environment object, collects the text or visual observations, and appends them to the conversation history before prompting the model for the next turn.

**Title: GRPO Tool-Calling Execution Sequence**
```mermaid
graph LR
    subgraph "GRPOTrainer Execution"
        A["Model Generation"] --> B["Parse Tool Calls"]
        B --> C["Execute on Environment Method"]
        C --> D["Append Observation to History"]
        D --> E{Finished or Max Iterations?}
        E -- "No" --> A
        E -- "Yes" --> F["Collect Final Reward"]
    end
```
Sources: [docs/source/openenv.md:114-121](), [trl/experimental/openreward/environment.py:104-143]()

---

## Example Environments and Child Page Navigation

TRL ships with numerous examples spanning text games, math puzzles, web navigation, and coding agents.

| Integration | Example Environments | Description & Key Features |
| :--- | :--- | :--- |
| **OpenEnv** | Echo, Catch, Wordle, Sudoku, 2048, BrowserGym, SQL Agent, CARLA | Multi-turn text games, coordinate puzzles, VLM-based web browsing, and driving simulators ([docs/source/openenv.md:8]()). |
| **OpenReward** | SETA, EndlessTerminals, SWE-rebench-V2 | Protocol-compliant servers exposing shared and task-specific tools ([docs/source/openreward.md:12-105]()). |
| **Harbor** | Bash, Jupyter, Mini-SWE-Agent | Sandboxed container coding tasks with verifiers and external agent loops ([docs/source/harbor.md:40-107](), [examples/async_grpo_harbor/async_grpo_harbor.py:25-50]()). |

### Detailed Child Documentation

- **[OpenEnv Interface and Examples](#14.1)**: Detailed documentation on the `reset`, `step`, and `get_reward` environment interface, tool execution and `tool_mask` handling during GRPO loss calculation, and walkthroughs of text/VLM environments like Wordle, Sudoku, BrowserGym, and CARLA.
- **[Harbor Harnesses and Async Rollouts](#14.2)**: Comprehensive guide to `trl/experimental/harbor` (`_spec`, `_env`), `openenv_harness` integration within `async_grpo`, the lifecycle of `HarnessRolloutWorker`, and setup for `examples/grpo_harbor` and `async_grpo_harbor` launchers.

Sources: [docs/source/openenv.md:1-135](), [docs/source/openreward.md:1-165](), [docs/source/harbor.md:1-171]()

---

