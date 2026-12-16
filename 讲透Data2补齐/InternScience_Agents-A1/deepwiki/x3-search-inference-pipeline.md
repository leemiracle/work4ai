<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page Search Inference Pipeline · fetched 2026-11-22 -->

# Search Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/inference/agent.py](evaluation/Search/inference/agent.py)
- [evaluation/Search/inference/multimodal.py](evaluation/Search/inference/multimodal.py)
- [evaluation/Search/inference/prompt.py](evaluation/Search/inference/prompt.py)
- [evaluation/Search/inference/run_inference.py](evaluation/Search/inference/run_inference.py)
- [evaluation/Search/inference/run_inference.sh](evaluation/Search/inference/run_inference.sh)

</details>



The Search Inference Pipeline is the core execution engine for long-horizon search and research tasks in Agents-A1. It implements a multi-turn ReAct (Reasoning + Acting) loop that allows the model to interact with external tools, handle multimodal inputs (images), and manage long-context information gathering.

## Orchestration Logic

The pipeline is orchestrated by `run_inference.py`, which manages dataset loading, parallel execution, and result persistence. It supports both local vLLM deployment and remote API endpoints.

### Parallelism and Distributed Execution
The orchestrator uses a `ThreadPoolExecutor` to process multiple questions concurrently, with the degree of parallelism controlled by the `--max-workers` argument [evaluation/Search/inference/run_inference.py:8](). For distributed environments, it supports dataset splitting via `--total-splits` and `--worker-split`, allowing multiple nodes to process distinct subsets of the data [evaluation/Search/inference/run_inference.py:78-82]().

### Local vs. Remote Modes
The pipeline is initiated via `run_inference.sh`, which handles environment setup:
*   **Remote Mode**: If `AGENT_API_BASE_URL` is set, it skips local server setup and routes requests to the specified endpoint [evaluation/Search/inference/run_inference.sh:44-64]().
*   **Local Mode**: It starts a `vllm serve` instance with specific configurations for reasoning and tool-calling (`--reasoning-parser qwen3`, `--tool-call-parser qwen3_coder`) [evaluation/Search/inference/run_inference.sh:79-88]().

### Inference Orchestration Flow
The following diagram illustrates how the natural language request is transformed into code entities and managed through the parallel execution harness.

**Natural Language to Code Entity Mapping: Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find the melting point of Gallium'"]
        DatasetFile["GAIA / SEAL Dataset (.jsonl)"]
        Parallelism["Concurrent Execution"]
    end

    subgraph "Code Entity Space"
        Orchestrator["run_inference.py"]
        WorkerPool["ThreadPoolExecutor (max_workers)"]
        AgentInstance["MultiTurnReactAgent"]
        ResultStorage["iter{i}.jsonl"]
    end

    DatasetFile -->|Loads| Orchestrator
    UserQuery -->|Input to| Orchestrator
    Orchestrator -->|Spawns| WorkerPool
    WorkerPool -->|Instantiates| AgentInstance
    Parallelism -.->|Implemented by| WorkerPool
    AgentInstance -->|Saves Result| ResultStorage
```
**Sources:** [evaluation/Search/inference/run_inference.py:8-32](), [evaluation/Search/inference/run_inference.sh:152-165]()

---

## Multi-Turn ReAct Agent

The `MultiTurnReactAgent` (extending `FnCallAgent`) is the primary class responsible for the reasoning loop [evaluation/Search/inference/agent.py:60]().

### The Multi-Turn Loop
The agent executes a `while` loop that continues until a final answer is found, a maximum number of LLM calls is reached (`MAX_LLM_CALL_PER_RUN`, default 100), or a timeout occurs (150 minutes) [evaluation/Search/inference/agent.py:28, 166-174]().

1.  **Reasoning Extraction**: The agent extracts reasoning content from the LLM response, supporting multiple keys like `reasoning_content` or `reasoning` depending on the provider [evaluation/Search/inference/agent.py:44-57]().
2.  **Tool Dispatch**: If the LLM produces `tool_calls`, the agent iterates through them, looks up the corresponding tool in `TOOL_MAP`, and executes the call [evaluation/Search/inference/agent.py:182, 35]().
3.  **Observation Feedback**: The result of the tool execution (the "observation") is appended to the message history, and the loop repeats [evaluation/Search/inference/agent.py:185-190]().

### Context Overflow Handling
To prevent context window exhaustion during long research sessions, the agent monitors token counts using the model's local tokenizer [evaluation/Search/inference/agent.py:66-68, 129-138](). If the token count exceeds a threshold, the agent can summarize or prune history (implemented via `qwen_agent` base logic) to maintain the conversation flow.

### Multimodal Processing
The pipeline supports visual inputs through `multimodal.py`. If a dataset item includes a `file_name`, `build_user_message` converts the image to a base64-encoded data URL and constructs a multipart message [evaluation/Search/inference/multimodal.py:166-190](). It also includes static checks to ensure the model configuration (`config.json`) actually supports vision before attempting the call [evaluation/Search/inference/multimodal.py:114-123]().

**Natural Language to Code Entity Mapping: Agent Loop**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Reasoning["'I need to search for X'"]
        Action["'Searching Google...'"]
        Observation["'Result: X is Y'"]
    end

    subgraph "Code Entity Space"
        Agent["MultiTurnReactAgent._run()"]
        CallServer["call_server()"]
        ToolMap["TOOL_MAP"]
        VisitTool["Visit()"]
        SearchTool["Search()"]
        PythonTool["PythonInterpreter()"]
    end

    Reasoning -->|Handled by| CallServer
    Action -->|Resolved via| ToolMap
    ToolMap -->|Dispatches to| VisitTool
    ToolMap -->|Dispatches to| SearchTool
    ToolMap -->|Dispatches to| PythonTool
    Observation -->|Appended to| Agent
```
**Sources:** [evaluation/Search/inference/agent.py:30-35](), [evaluation/Search/inference/agent.py:140-190](), [evaluation/Search/inference/multimodal.py:174-184]()

---

## Tool Dispatch and Registration

The pipeline integrates three primary tools defined in `prompt.py` and mapped in `agent.py` [evaluation/Search/inference/prompt.py:5-62](), [evaluation/Search/inference/agent.py:30-35]():

| Tool Name | Class | Purpose |
| :--- | :--- | :--- |
| `google_search` | `Search` | Web search via Serper API. |
| `read_page` | `Visit` | Webpage content extraction and summarization via Jina API. |
| `PythonInterpreter` | `PythonInterpreter` | Code execution in a sandboxed environment. |

### Tool Execution Flow
When the LLM generates a tool call, the `MultiTurnReactAgent` performs the following steps:
1.  **Parse**: Extract function name and arguments from the LLM's JSON output.
2.  **Validate**: Ensure the tool exists in `TOOL_MAP`.
3.  **Execute**: Call the `run()` method of the tool class.
4.  **Format**: Convert the tool output into a string message for the next LLM turn.

**Sources:** [evaluation/Search/inference/agent.py:35](), [evaluation/Search/inference/prompt.py:5-62]()

## Data Flow Diagram

The following diagram details the data flow from the initial question through the iterative ReAct loop.

**Inference Data Flow**
```mermaid
sequenceDiagram
    participant O as run_inference.py
    participant A as MultiTurnReactAgent
    participant LLM as vLLM / OpenAI API
    participant T as Tools (Search/Visit/Python)

    O->>A: _run(item, planning_port)
    loop Until <answer> or Max Calls
        A->>LLM: call_server(messages, tools)
        LLM-->>A: Thought + Tool Call
        A->>T: Dispatch Tool (args)
        T-->>A: Observation (Result)
        A->>A: Append Observation to Messages
    end
    A-->>O: Final Answer + Message History
    O->>O: Save to iter{i}.jsonl
```
**Sources:** [evaluation/Search/inference/run_inference.py:145-151](), [evaluation/Search/inference/agent.py:166-190]()

---

