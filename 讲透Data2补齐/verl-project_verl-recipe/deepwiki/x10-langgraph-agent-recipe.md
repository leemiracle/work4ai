<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page LangGraph Agent Recipe · fetched 2026-11-22 -->

# LangGraph Agent Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langgraph_agent/__init__.py](langgraph_agent/__init__.py)
- [langgraph_agent/chat_model.py](langgraph_agent/chat_model.py)
- [langgraph_agent/example/README.md](langgraph_agent/example/README.md)
- [langgraph_agent/example/agent.yaml](langgraph_agent/example/agent.yaml)
- [langgraph_agent/example/create_dataset.py](langgraph_agent/example/create_dataset.py)
- [langgraph_agent/example/math_expression.py](langgraph_agent/example/math_expression.py)
- [langgraph_agent/example/run_gpt_oss_20b_bf16.sh](langgraph_agent/example/run_gpt_oss_20b_bf16.sh)
- [langgraph_agent/example/run_qwen2.5_3b.sh](langgraph_agent/example/run_qwen2.5_3b.sh)
- [langgraph_agent/react_agent_loop.py](langgraph_agent/react_agent_loop.py)
- [langgraph_agent/test_react_agent_loop.py](langgraph_agent/test_react_agent_loop.py)

</details>



The LangGraph Agent recipe provides an integration between the **LangGraph** framework and **verl**'s Reinforcement Learning (RL) training pipeline. It enables training Large Language Models (LLMs) to perform multi-turn reasoning and tool-use by wrapping a LangGraph `StateGraph` within a verl-compatible `AgentLoop`. This recipe is particularly useful for tasks requiring iterative problem-solving, such as complex mathematical reasoning using external calculators.

### Architecture Overview

The integration bridges the gap between LangGraph's message-based state management and verl's token-based distributed rollout system. The architecture consists of a custom `ChatModel` that communicates with verl's `AsyncLLMServerManager`, and a `ReactAgentLoop` that orchestrates the multi-turn interaction logic.

#### Natural Language Space to Code Entity Space Mapping

The following diagram illustrates how conceptual agentic components map to specific implementation classes and files in the recipe.

**Agent Integration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Logic)"
        A["Agent Reasoning Loop"]
        B["Tool Execution"]
        C["Conversation History"]
    end

    subgraph "Code Entity Space (verl-recipe)"
        A --> D["ReactAgentLoop (react_agent_loop.py)"]
        B --> E["ToolNode (langgraph.prebuilt)"]
        C --> F["MessagesState (langgraph.graph)"]
        
        D --> G["ChatModel (chat_model.py)"]
        G --> H["AsyncLLMServerManager (verl.experimental)"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [langgraph_agent/react_agent_loop.py:85-95](), [langgraph_agent/chat_model.py:53-60]()

### Core Components

#### ChatModel Integration
The `ChatModel` class in `chat_model.py` inherits from LangChain's `BaseChatModel` [langgraph_agent/chat_model.py:53](). Its primary responsibility is to translate LangGraph's `BaseMessage` objects into tokenized prompts suitable for verl's rollout engines (vLLM or SGLang).

*   **Preprocessing**: It converts conversation history into tokens using the model's tokenizer chat template [langgraph_agent/chat_model.py:155-193](). To maintain consistency during multi-turn rollouts, it stores trajectory metadata (prompt IDs and response masks) within the `AIMessage.response_metadata` [langgraph_agent/chat_model.py:161-166]().
*   **Tool Binding**: The `bind_tools` method formats tools into OpenAI-compatible schemas for the LLM [langgraph_agent/chat_model.py:81-96]().
*   **Token Management**: If the combined history and tool responses exceed the model's context window, it raises a `MaxTokenExceededError` [langgraph_agent/chat_model.py:47-50]().

#### React Agent Loop
The `ReactAgentLoop` implements the standard "Reasoning and Acting" (ReAct) pattern using a LangGraph `StateGraph` [langgraph_agent/react_agent_loop.py:96-113]().

**Rollout Data Flow**
```mermaid
sequenceDiagram
    participant RL as verl PPO/GRPO Trainer
    participant ALM as AgentLoopManager
    participant RAL as ReactAgentLoop
    participant CM as ChatModel
    participant VLLM as vLLM Rollout Server

    RL->>ALM: generate_sequences(batch)
    ALM->>RAL: run(raw_prompt)
    loop Until END or Max Turns
        RAL->>CM: ainvoke(messages)
        CM->>VLLM: generate(prompt_ids)
        VLLM-->>CM: token_ids
        CM-->>RAL: AIMessage (with tool_calls)
        RAL->>RAL: ToolNode (execute tools)
    end
    RAL->>ALM: AgentLoopOutput
    ALM-->>RL: DataProto (concatenated turns)
```
**Sources:** [langgraph_agent/react_agent_loop.py:115-181](), [langgraph_agent/test_react_agent_loop.py:157-158]()

### Implementation Details

#### StateGraph Definition
The graph consists of two primary nodes: `agent` (LLM call) and `tools` (execution) [langgraph_agent/react_agent_loop.py:99-100](). The `should_continue` function determines the next step based on whether the LLM generated tool calls or reached the `max_assistant_turns` limit [langgraph_agent/react_agent_loop.py:51-82]().

#### Recursion Limits
To prevent infinite loops in agentic behavior, the loop calculates a dynamic `recursion_limit` based on the configured `max_assistant_turns` [langgraph_agent/react_agent_loop.py:133-145](). The formula includes a safety factor to account for both agent and tool execution nodes [langgraph_agent/react_agent_loop.py:89-90]().

### MathExpression Example

The `MathExpression` example demonstrates training a model to solve equations using a custom operator `@` (defined as $3a - 2b$) [langgraph_agent/example/math_expression.py:19-31]().

| Component | Implementation | Source |
| :--- | :--- | :--- |
| **Tool Definition** | `calculate(a, b, operand)` | [langgraph_agent/example/math_expression.py:19-31]() |
| **Agent Class** | `MathExpressionReactAgentLoop` | [langgraph_agent/example/math_expression.py:34-38]() |
| **Config** | `agent.yaml` mapping `math_expression` name | [langgraph_agent/example/agent.yaml:1-2]() |
| **Dataset** | `create_dataset.py` generating nested expressions | [langgraph_agent/example/create_dataset.py:25-77]() |

#### Training Workflow
1.  **Dataset Generation**: The script `create_dataset.py` creates training data where the `agent_name` column is set to `math_expression` [langgraph_agent/example/README.md:60-65]().
2.  **Configuration**: The training script (e.g., `run_qwen2.5_3b.sh`) specifies the `agent_loop_config_path` which points to the YAML mapping the agent name to the `MathExpressionReactAgentLoop` class [langgraph_agent/example/run_qwen2.5_3b.sh:45, 129]().
3.  **Rollout**: During training, the `AgentLoopWorker` dynamically loads the agent class. The model learns to call the `calculate` tool iteratively to solve sub-expressions inside parentheses [langgraph_agent/example/README.md:103-142]().

### Configuration Parameters

Key Hydra overrides for LangGraph agents in `ppo_trainer` or `grpo_trainer`:

*   `actor_rollout_ref.rollout.multi_turn.max_assistant_turns`: Limits the number of AI responses in a single trajectory [langgraph_agent/example/run_qwen2.5_3b.sh:127]().
*   `actor_rollout_ref.rollout.multi_turn.max_parallel_calls`: Number of tool calls the agent can make in one turn [langgraph_agent/chat_model.py:69]().
*   `actor_rollout_ref.rollout.agent.agent_loop_config_path`: Path to the YAML file defining agent class mappings [langgraph_agent/example/run_qwen2.5_3b.sh:129]().

**Sources:** [langgraph_agent/react_agent_loop.py:147-155](), [langgraph_agent/example/run_qwen2.5_3b.sh:123-129]()

---

