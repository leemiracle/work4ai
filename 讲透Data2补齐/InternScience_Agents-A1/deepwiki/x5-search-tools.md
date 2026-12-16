<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · extra page Search Tools · fetched 2026-11-22 -->

# Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/inference/tool_python.py](evaluation/Search/inference/tool_python.py)
- [evaluation/Search/inference/tool_search.py](evaluation/Search/inference/tool_search.py)
- [evaluation/Search/inference/tool_visit.py](evaluation/Search/inference/tool_visit.py)

</details>



This page provides a technical deep dive into the three core agent tools utilized by Agents-A1 for long-horizon search and reasoning tasks. These tools bridge the gap between the model's internal reasoning and external data/execution environments.

The search toolset consists of:
1.  **google_search**: High-concurrency web search via the Serper API.
2.  **read_page**: Web content extraction via Jina Reader and goal-oriented summarization.
3.  **PythonInterpreter**: Secure code execution via the SandboxFusion infrastructure.

## Tool Registration and Architecture

All tools inherit from `BaseTool` or `BaseToolWithFileAccess` and are registered using the `@register_tool` decorator, allowing the `MultiTurnReactAgent` to dispatch calls dynamically based on the model's output.

### Data Flow: Natural Language to Tool Execution

The following diagram illustrates how a natural language request from the model is translated into code entity execution.

**Tool Dispatch Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Agents-A1)"
    participant Agent as "MultiTurnReactAgent"
    participant Registry as "Tool Registry (@register_tool)"
    participant Tool as "Search/Visit/Python Classes"
    participant API as "External Service (Serper/Jina/Sandbox)"

    LLM->>Agent: Generate Tool Call (JSON/Markdown)
    Agent->>Registry: Lookup tool by "name"
    Registry-->>Agent: Return Tool Instance
    Agent->>Tool: call(params) [evaluation/Search/inference/tool_*.py]
    Tool->>API: HTTP Request / RPC
    API-->>Tool: Raw Response (JSON/HTML/Stdout)
    Tool->>Tool: Process/Format (Markdown/Summary)
    Tool-->>Agent: Formatted String
    Agent-->>LLM: Observation: [Result]
```
Sources: [evaluation/Search/inference/tool_search.py:16-18](), [evaluation/Search/inference/tool_visit.py:26-28](), [evaluation/Search/inference/tool_python.py:31-33]()

---

## Google Search Tool (`google_search`)

The `google_search` tool interacts with the Serper API to retrieve organic search results and "Answer Box" snippets.

### Implementation Details
- **Class**: `Search` [evaluation/Search/inference/tool_search.py:17-108]()
- **Multi-Query Support**: The `call` method accepts an array of queries, executing them sequentially and concatenating results with a `=======` separator [evaluation/Search/inference/tool_search.py:118-122]().
- **Localization**: The tool detects Chinese characters in the query to toggle between China-based (`gl: "cn"`, `hl: "zh-cn"`) and US-based (`gl: "us"`, `hl: "en"`) search parameters [evaluation/Search/inference/tool_search.py:43-56]().
- **Pagination**: It automatically fetches up to 5 pages of results to ensure a comprehensive result set [evaluation/Search/inference/tool_search.py:61-91]().

### Configuration
| Variable | Description |
| :--- | :--- |
| `SERPER_KEY_ID` | API key for `google.serper.dev`. [evaluation/Search/inference/tool_search.py:9]() |

Sources: [evaluation/Search/inference/tool_search.py:9-124]()

---

## Web Page Visit Tool (`read_page`)

The `read_page` tool fetches full webpage content and uses a secondary LLM call to summarize it based on the agent's specific goal.

### Implementation Details
- **Class**: `Visit` [evaluation/Search/inference/tool_visit.py:27-185]()
- **Content Fetching**: Uses the Jina Reader API (`https://r.jina.ai/`) to convert HTML into clean, LLM-friendly text [evaluation/Search/inference/tool_visit.py:123-127]().
- **Summarization Pipeline**:
    1.  Fetch content via `jina_readpage` [evaluation/Search/inference/tool_visit.py:112-141]().
    2.  Truncate content to 95,000 tokens using `tiktoken` to fit context windows [evaluation/Search/inference/tool_visit.py:17-23]().
    3.  Call a summarization LLM using `EXTRACTOR_PROMPT` to filter for the user's `goal` [evaluation/Search/inference/tool_visit.py:157-158]().
- **Error Handling**: Implements a retry logic with progressive truncation if the summarization LLM fails or returns empty results [evaluation/Search/inference/tool_visit.py:159-175]().

### Configuration
| Variable | Description |
| :--- | :--- |
| `JINA_API_KEYS` | API key for Jina Reader. [evaluation/Search/inference/tool_visit.py:113]() |
| `SUMMARY_API_KEY` | API key for the summarization LLM. [evaluation/Search/inference/tool_visit.py:80]() |
| `SUMMARY_MODEL_NAME` | Model identifier for summarization (e.g., GPT-4o). [evaluation/Search/inference/tool_visit.py:82]() |

Sources: [evaluation/Search/inference/tool_visit.py:13-185]()

---

## Python Interpreter Tool (`PythonInterpreter`)

The `PythonInterpreter` provides a sandboxed environment for code execution, essential for mathematical verification and data processing.

### Implementation Details
- **Class**: `PythonInterpreter` [evaluation/Search/inference/tool_python.py:32-156]()
- **Sandbox Infrastructure**: Relies on `SandboxFusion` endpoints. It supports multiple endpoints for load balancing and redundancy, sampled randomly per attempt [evaluation/Search/inference/tool_python.py:22-28](), [evaluation/Search/inference/tool_python.py:84]().
- **Execution Flow**:
    1.  Receives raw Python source code.
    2.  Sends a `RunCodeRequest` to a `SandboxFusion` endpoint via the `run_code` function [evaluation/Search/inference/tool_python.py:87]().
    3.  Captures `stdout`, `stderr`, and handles `TimeoutError` [evaluation/Search/inference/tool_python.py:90-95]().
- **Retry Logic**: The tool attempts execution up to 5 times across available endpoints before returning a failure [evaluation/Search/inference/tool_python.py:81-112]().

### Code-to-Sandbox Mapping
The following diagram maps the internal Python classes to the external sandbox execution flow.

**Sandbox Execution Architecture**
```mermaid
graph TD
    subgraph "Inference Environment"
        PI["PythonInterpreter Class [tool_python.py]"]
        ENV["os.environ['SANDBOX_FUSION_ENDPOINT']"]
    end

    subgraph "SandboxFusion Service"
        SF_API["run_code() API"]
        SB1["Sandbox Instance 1"]
        SB2["Sandbox Instance 2"]
    end

    PI -- "1. Reads endpoints" --> ENV
    PI -- "2. Randomly selects" --> SF_API
    SF_API -- "3. RunCodeRequest" --> SB1
    SF_API -- "3. RunCodeRequest" --> SB2
    SB1 -- "4. stdout/stderr" --> PI
```
Sources: [evaluation/Search/inference/tool_python.py:22-28](), [evaluation/Search/inference/tool_python.py:81-87](), [evaluation/Search/inference/tool_python.py:138-140]()

### Configuration
| Variable | Description |
| :--- | :--- |
| `SANDBOX_FUSION_ENDPOINT` | Comma-separated list of SandboxFusion server URLs. [evaluation/Search/inference/tool_python.py:27-28]() |

Sources: [evaluation/Search/inference/tool_python.py:21-45](), [evaluation/Search/inference/tool_python.py:68-117]()

---

