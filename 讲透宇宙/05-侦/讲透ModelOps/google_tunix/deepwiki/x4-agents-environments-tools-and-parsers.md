<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Agents, Environments, Tools, and Parsers · fetched 2026-11-28 -->

# Agents, Environments, Tools, and Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/agentic/parser/chat_template_parser/chat_template_parser_test.py](tests/rl/agentic/parser/chat_template_parser/chat_template_parser_test.py)
- [tests/rl/agentic/rewards/reward_test.py](tests/rl/agentic/rewards/reward_test.py)
- [tests/rl/agentic/tools/agentic_tool_test.py](tests/rl/agentic/tools/agentic_tool_test.py)
- [tests/rl/agentic/tools/calculator_test.py](tests/rl/agentic/tools/calculator_test.py)
- [tunix/rl/agentic/agents/base_agent.py](tunix/rl/agentic/agents/base_agent.py)
- [tunix/rl/agentic/agents/model_agent.py](tunix/rl/agentic/agents/model_agent.py)
- [tunix/rl/agentic/agents/tool_agent.py](tunix/rl/agentic/agents/tool_agent.py)
- [tunix/rl/agentic/environments/base_environment.py](tunix/rl/agentic/environments/base_environment.py)
- [tunix/rl/agentic/environments/task_environment.py](tunix/rl/agentic/environments/task_environment.py)
- [tunix/rl/agentic/environments/tool_environment.py](tunix/rl/agentic/environments/tool_environment.py)
- [tunix/rl/agentic/parser/chat_template_parser/parser.py](tunix/rl/agentic/parser/chat_template_parser/parser.py)
- [tunix/rl/agentic/parser/tool_parser/tool_parser_base.py](tunix/rl/agentic/parser/tool_parser/tool_parser_base.py)
- [tunix/rl/agentic/rewards/reward.py](tunix/rl/agentic/rewards/reward.py)
- [tunix/rl/agentic/tools/base_tool.py](tunix/rl/agentic/tools/base_tool.py)
- [tunix/rl/agentic/tools/calculator_tool.py](tunix/rl/agentic/tools/calculator_tool.py)
- [tunix/rl/agentic/tools/tool_manager.py](tunix/rl/agentic/tools/tool_manager.py)
- [tunix/utils/immutable.py](tunix/utils/immutable.py)

</details>



## Purpose and Scope
This document covers Section 4.3.3 of the Tunix documentation, detailing the agentic RL framework's core abstractions. Specifically, it explains base, model, and tool agents (`LLMBaseAgent`, `ConversationAgentBase`, `ModelAgent`, `ToolAgent`), task and tool environments (`BaseEnv`, `BaseTaskEnv`, `TaskEnvironment`, `ToolEnvironment`), the tool management system and built-in calculator tool (`BaseTool`, `ToolManager`, `CalculatorTool`), reward plugins and registries (`reward.py`), and chat-template/tool parsers (`BaseChatTemplateParser`, `DefaultChatTemplateParser`, `QwenChatTemplateParser`).

---

## 1. Agent Architecture

Tunix's agent stack is structured around the `LLMBaseAgent` abstract base class and extended via `ConversationAgentBase` to support multi-turn conversations and trajectory recording for reinforcement learning.

### Class Hierarchy and Interfaces
* `LLMBaseAgent` [tunix/rl/agentic/agents/base_agent.py:36-115]() provides properties for `chat_completions` and `trajectory`, along with environment and model update hooks (`update_from_env`, `update_from_model`, and their asynchronous variants).
* `ConversationAgentBase` [tunix/rl/agentic/agents/base_agent.py:116-190]() builds upon `LLMBaseAgent`, maintaining internal message histories (`_messages`) and step-based trajectories (`_trajectory`).
* `ModelAgent` [tunix/rl/agentic/agents/model_agent.py:23-49]() is a concrete agent optimized for single-turn interactions, taking the environment observation, querying the model, and directly returning the model's textual output as an action.
* `ToolAgent` [tunix/rl/agentic/agents/tool_agent.py:31-160]() supports multi-turn tool use by integrating a `ToolManager` and a model-specific `ToolParser`, converting raw LLM outputs into structured tool calls.

```mermaid
classDiagram
    class LLMBaseAgent {
        <<abstract>>
        +chat_completions list[dict]
        +trajectory Trajectory
        +update_from_env(...)
        +update_from_model(...)
        +reset()
    }
    class ConversationAgentBase {
        #_messages list[dict]
        #_trajectory Trajectory
        +_init_messages(system_prompt)
        +_observation_to_messages(...)
    }
    class ModelAgent {
        +update_from_model(response) Action
    }
    class ToolAgent {
        +tool_manager ToolManager
        +tool_parser ToolParser
        +tools_prompt str
        +update_from_model(response) Action
    }
    LLMBaseAgent <|-- ConversationAgentBase
    ConversationAgentBase <|-- ModelAgent
    ConversationAgentBase <|-- ToolAgent
```
*Sources: `tunix/rl/agentic/agents/base_agent.py`, `tunix/rl/agentic/agents/model_agent.py`, `tunix/rl/agentic/agents/tool_agent.py`*

---

## 2. Environments: Task and Tool Execution

Environments govern the dynamics of state transitions, step limits, and reward computation.

### Core Environment Abstractions
* `BaseEnv` [tunix/rl/agentic/environments/base_environment.py:58-186]() defines the minimal abstract interface with `reset()`, `step()`, `step_async()`, and `from_dict()`.
* `BaseTaskEnv` adds episode accounting via `max_steps` and wraps execution around `EnvStepResult` dataclass containers [tunix/rl/agentic/environments/base_environment.py:38-56]().
* `TaskEnvironment` [tunix/rl/agentic/environments/task_environment.py:25-117]() enforces `max_steps=1`, evaluating single responses immediately using a provided `reward_fn`.
* `ToolEnvironment` [tunix/rl/agentic/environments/tool_environment.py:35-187]() supports multi-step interactions where agents can invoke external tools through the `ToolManager`, accumulating outputs in observation dictionaries until a `finish` action or `max_steps` is reached.

```mermaid
graph TD
    A["BaseEnv"] --> B["BaseTaskEnv"]
    B --> C["TaskEnvironment (max_steps=1)"]
    B --> D["ToolEnvironment (Multi-turn, max_steps=N)"]
    D --> E["ToolManager"]
    E --> F["BaseTool Subclasses"]
```
*Sources: `tunix/rl/agentic/environments/base_environment.py`, `tunix/rl/agentic/environments/task_environment.py`, `tunix/rl/agentic/environments/tool_environment.py`*

---

## 3. Tool Management and Calculator Tool

The tool subsystem provides immutable tool definitions, validation schemas, and execution managers.

### Tool Components
* `ToolCall` and `ToolOutput` [tunix/rl/agentic/tools/base_tool.py:36-74]() encapsulate invocation requests and results. `ToolOutput` formats values (dicts, lists, strings, errors) into human-readable representations.
* `BaseTool` [tunix/rl/agentic/tools/base_tool.py:94-189]() uses `immutable.ImmutableMeta` to prevent post-initialization modifications. Subclasses implement `get_json_schema()` and `apply()` or `apply_async()`.
* `ToolManager` coordinates tool discovery, JSON/MCP schema generation, and synchronous/asynchronous execution by routing calls to registered `BaseTool` instances.
* `CalculatorTool` provides safe mathematical evaluations utilized in math-reasoning and agentic tasks.

```mermaid
classDiagram
    class BaseTool {
        <<abstract>>
        +str name
        +str description
        +get_json_schema() dict
        +to_mcp_json() dict
        +apply(**kwargs) ToolOutput
        +apply_async(**kwargs) ToolOutput
    }
    class CalculatorTool {
        +get_json_schema() dict
        +apply(expr) ToolOutput
    }
    class ToolManager {
        -_tool_dict dict
        +names list
        +get_json_schema() list
        +run(name, **kwargs) ToolOutput
        +run_async(name, **kwargs) ToolOutput
    }
    BaseTool <|-- CalculatorTool
    ToolManager o-- BaseTool
```
*Sources: `tunix/rl/agentic/tools/base_tool.py`, `tests/rl/agentic/tools/agentic_tool_test.py`*

---

## 4. Reward Plugins and Registries

The reward plugin system [`tunix/rl/agentic/rewards/reward.py`] provides a global registry (`_REGISTRY`) to support configuration-driven reward engineering.

### Built-in Reward Functions
* `exact_match` [tunix/rl/agentic/rewards/reward.py:90-107](): Evaluates binary string equivalence after whitespace stripping against `task["ground_truth"]`.
* `is_two_reward` [tunix/rl/agentic/rewards/reward.py:139-160](): Checks if numerical evaluation of the action equals `2.0`.
* `calculate_reward` [tunix/rl/agentic/rewards/reward.py:202-217](): Parses and evaluates mathematical expressions securely via AST nodes (`_safe_eval`), scoring answers within tolerance.
* `combine_rewards` [tunix/rl/agentic/rewards/reward.py:109-135](): Composes weighted linear combinations of multiple registered reward functions.

```mermaid
graph LR
    subgraph RewardRegistry ["tunix.rl.agentic.rewards.reward"]
        R1["exact_match"]
        R2["is_two"]
        R3["calculate"]
        R4["dummy"]
    end
    T["Task + Action"] --> R1 & R2 & R3 & R4
    R1 & R2 & R3 --> O["RewardOutput (score, metadata)"]
```
*Sources: `tunix/rl/agentic/rewards/reward.py`, `tests/rl/agentic/rewards/reward_test.py`*

---

## 5. Chat-Template and Tool Parsers

Tunix translates chat messages into model-specific prompts via parser classes inheriting from `BaseChatTemplateParser` [tunix/rl/agentic/parser/chat_template_parser/parser.py:49-164]().

### Parser Architecture
* `TokenConfig` manages control tokens (`bos_token`, `eos_token`, `eot_token`, `system_token`, `user_token`, `assistant_token`, `tool_start_token`, etc.).
* `DefaultChatTemplateParser` delegates directly to the tokenizer's `apply_chat_template` method.
* `QwenChatTemplateParser` and `LlamaChatTemplateParser` implement explicit role formatting, control token sanitization, and support for multi-turn incremental rendering via `is_first_msg` and `message_separator`.

```mermaid
classDiagram
    class BaseChatTemplateParser {
        <<abstract>>
        +TokenConfig tokens
        +str generation_prompt
        +_init_tokens() TokenConfig
        +_init_generation_prompt() str
        +parse(messages, add_generation_prompt, is_first_msg) str
        +_parse_message(message) str
    }
    class DefaultChatTemplateParser {
        +parse(...) str
    }
    class QwenChatTemplateParser {
        +_init_tokens() TokenConfig
    }
    class LlamaChatTemplateParser {
        +_init_tokens() TokenConfig
    }
    BaseChatTemplateParser <|-- DefaultChatTemplateParser
    BaseChatTemplateParser <|-- QwenChatTemplateParser
    BaseChatTemplateParser <|-- LlamaChatTemplateParser
```
*Sources: `tunix/rl/agentic/parser/chat_template_parser/parser.py`, `tests/rl/agentic/parser/chat_template_parser/chat_template_parser_test.py`*

---

