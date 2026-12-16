<!-- source: DeepWiki mcp.deepwiki.com · repo oobabooga/textgen · page 6 Tool Calling & Agentic Features · fetched 2026-11-19 -->

# Tool Calling & Agentic Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Tool Calling Tutorial.md](docs/Tool Calling Tutorial.md)
- [modules/api/images.py](modules/api/images.py)
- [modules/image_models.py](modules/image_models.py)
- [modules/reasoning.py](modules/reasoning.py)
- [modules/tool_parsing.py](modules/tool_parsing.py)
- [modules/tool_use.py](modules/tool_use.py)
- [modules/ui_image_generation.py](modules/ui_image_generation.py)
- [modules/web_search.py](modules/web_search.py)
- [user_data/tools/calculate.py](user_data/tools/calculate.py)
- [user_data/tools/fetch_webpage.py](user_data/tools/fetch_webpage.py)
- [user_data/tools/get_datetime.py](user_data/tools/get_datetime.py)
- [user_data/tools/roll_dice.py](user_data/tools/roll_dice.py)
- [user_data/tools/web_search.py](user_data/tools/web_search.py)

</details>



The tool-calling framework in `text-generation-webui` allows Large Language Models (LLMs) to interact with external systems, perform computations, and retrieve real-time data. This system bridges the gap between the model's static training data and dynamic capabilities like web searching or mathematical execution.

### Architecture Overview

The framework consists of three main components: a parsing layer that detects structured calls in model output, an execution dispatcher that runs local or remote functions, and a UI layer that manages tool selection and result visualization.

#### Tool Calling Loop
```mermaid
graph TD
    A["User Prompt"] --> B["generate_reply()"]
    B --> C["LLM Output"]
    C --> D["parse_tool_call()"]
    D -- "Tool Found" --> E["execute_tool()"]
    E --> F["Tool Result (JSON)"]
    F --> G["Append to History"]
    G --> B
    D -- "No Tool/Final Answer" --> H["Display to User"]

    subgraph "Natural Language Space"
    A
    C
    H
    end

    subgraph "Code Entity Space"
    D["modules/tool_parsing.py:parse_tool_call"]
    E["modules/tool_use.py:execute_tool"]
    F
    end
```
**Sources:** [modules/tool_parsing.py:8-15](), [modules/tool_use.py:172-186](), [docs/Tool Calling Tutorial.md:96-158]()

---

### 6.1 Tool Parsing & Execution
The system supports a wide variety of model-specific tool-calling formats, including DeepSeek, Mistral, Llama 4, and GPT-OSS. The `parse_tool_call` function acts as a multi-format dispatcher that extracts function names and arguments from the raw text stream.

*   **Streaming Safety:** To prevent "leaking" raw JSON or XML tags to the UI during generation, `streaming_tool_buffer_check` monitors the output buffer for partial tool-call markers and suppresses them until the call is complete.
*   **Dispatcher:** The `execute_tool` function takes the parsed arguments and routes them to the appropriate Python callable or MCP endpoint.

For details, see [Tool Parsing & Execution](#6.1).

**Sources:** [modules/tool_parsing.py:34-85](), [modules/tool_parsing.py:141-186]()

---

### 6.2 Built-in Tools & MCP Integration
The application includes a set of core tools located in `user_data/tools/`. These are dynamically loaded at runtime using `importlib`.

| Tool Name | File Path | Capability |
| :--- | :--- | :--- |
| `web_search` | `user_data/tools/web_search.py` | Search via DuckDuckGo |
| `fetch_webpage` | `user_data/tools/fetch_webpage.py` | Markdown extraction from URLs |
| `calculate` | `user_data/tools/calculate.py` | Safe AST-based math evaluation |
| `get_datetime` | `user_data/tools/get_datetime.py` | Current system time/date |

*   **MCP (Model Context Protocol):** The system can connect to remote MCP servers. Tools from these servers are discovered via `load_mcp_tools` and integrated into the model's available toolset alongside local scripts.

For details, see [Built-in Tools & MCP Integration](#6.2).

**Sources:** [modules/tool_use.py:10-14](), [modules/tool_use.py:160-170](), [user_data/tools/web_search.py:3-16]()

---

### 6.3 Reasoning / Chain-of-Thought Extraction
Modern models often output internal "thoughts" before invoking a tool or providing a final answer (e.g., DeepSeek's `<think>` blocks).

*   **Extraction:** `extract_reasoning` identifies these blocks using a list of known markers defined in `THINKING_FORMATS`.
*   **UI Handling:** The reasoning content is stripped from the main message body and rendered inside a collapsible accordion in the Gradio UI to keep the chat interface clean.

For details, see [Reasoning / Chain-of-Thought Extraction](#6.3).

**Sources:** [modules/reasoning.py:3-14](), [modules/reasoning.py:17-25]()

---

### Tool Entity Mapping
This diagram maps the conceptual "Tools" available in the UI to the underlying code structures that define and execute them.

```mermaid
classDiagram
    class UI_Sidebar {
        +selected_tools: list
        +mcp_servers: str
    }
    class ToolUseModule {
        +get_available_tools()
        +load_tools(selected_names)
        +execute_tool(func_name, arguments)
    }
    class ToolScript {
        +tool: dict (OpenAI Format)
        +execute(arguments): callable
    }
    class MCPSession {
        +list_tools()
        +call_tool(name, args)
    }

    UI_Sidebar --> ToolUseModule : "Triggers Load"
    ToolUseModule --> ToolScript : "Imports from user_data/tools/"
    ToolUseModule --> MCPSession : "Wraps via _make_mcp_executor"
    ToolScript --|> web_search_py : "Example"
    ToolScript --|> calculate_py : "Example"
```
**Sources:** [modules/tool_use.py:10-56](), [modules/tool_use.py:101-105](), [user_data/tools/calculate.py:29-42]()

---

