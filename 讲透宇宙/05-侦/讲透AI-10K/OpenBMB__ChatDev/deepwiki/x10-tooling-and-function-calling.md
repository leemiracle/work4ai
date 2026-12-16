<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Tooling and Function Calling · fetched 2026-11-19 -->

# Tooling and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entity/configs/node/tooling.py](entity/configs/node/tooling.py)
- [runtime/node/agent/tool/tool_manager.py](runtime/node/agent/tool/tool_manager.py)
- [server/app.py](server/app.py)
- [server/models.py](server/models.py)
- [server/routes/execute_sync.py](server/routes/execute_sync.py)
- [yaml_instance/demo_function_call.yaml](yaml_instance/demo_function_call.yaml)
- [yaml_instance/demo_mcp.yaml](yaml_instance/demo_mcp.yaml)

</details>



This page details the tooling and function calling mechanisms within ChatDev, focusing on the `ToolManager`, tooling configuration, integration with the Multi-Agent Communication Protocol (MCP), and the various built-in tool functions available in the `functions/function_calling` directory. It covers how agents discover, describe, and execute external tools to extend their capabilities.

## ToolManager: Orchestrating External Capabilities

The `ToolManager` class [runtime/node/agent/tool/tool_manager.py:38-41]() is central to managing and executing tools for agent nodes. It acts as an interface between the agent's reasoning process and the external functions or services it can invoke. The manager supports two primary types of tools: Python functions defined in the `functions/function_calling` directory and tools exposed via the Multi-Agent Communication Protocol (MCP).

The `ToolManager` maintains caches for `FunctionManager` instances and MCP tools to optimize performance and avoid redundant loading [runtime/node/agent/tool/tool_manager.py:43-45]().

### Function Loading and Management

Python functions are loaded from the `FUNCTION_CALLING_DIR` [runtime/node/agent/tool/tool_manager.py:42](), which defaults to `functions/function_calling`. The `_get_function_manager` method [runtime/node/agent/tool/tool_manager.py:47-52]() ensures that a `FunctionManager` instance is available for the specified directory, loading functions if `auto_load` is enabled in the configuration [runtime/node/agent/tool/tool_manager.py:54-64]().

### MCP Integration

The `ToolManager` integrates with MCP, allowing agents to discover and use tools exposed by remote or local MCP servers. It supports both HTTP-based remote MCP servers [runtime/node/agent/tool/tool_manager.py:66-91]() and local MCP processes communicating via standard I/O (stdio) [runtime/node/agent/tool/tool_manager.py:93-95]().

### Tool Specification Retrieval

The `get_tool_specs` method [runtime/node/agent/tool/tool_manager.py:97-145]() is responsible for converting `ToolingConfig` objects into a list of `ToolSpec` instances. `ToolSpec` provides a provider-agnostic description of a tool, including its name, description, and parameters, which can then be presented to an LLM for function calling. This method handles different `tool_config.type` values:
- `"function"`: Processes `FunctionToolConfig` to build specs from Python functions.
- `"mcp_remote"`: Processes `McpRemoteConfig` to fetch specs from a remote MCP server.
- `"mcp_local"`: Processes `McpLocalConfig` to fetch specs from a local MCP process.

A `prefix` can be applied to tool names to avoid conflicts, and duplicate tool names are detected and reported as `ConfigError` [runtime/node/agent/tool/tool_manager.py:131-136]().

### Tool Execution

The `execute_tool` method [runtime/node/agent/tool/tool_manager.py:147-173]() dispatches tool execution based on the `tool_config.type`. It calls the appropriate internal method (`_execute_function_tool`, `_execute_mcp_remote_tool`, `_execute_mcp_local_tool`) to perform the actual invocation.

```mermaid
graph TD
    subgraph "Agent Node Execution"
        A[AgentNodeExecutor] --> B{ToolingConfig provided?}
        B -- Yes --> C[ToolManager.get_tool_specs()]
        C --> D{ToolingConfig Type?}
        D -- "function" --> E[ToolManager._build_function_specs()]
        D -- "mcp_remote" --> F[ToolManager._build_mcp_remote_specs()]
        D -- "mcp_local" --> G[ToolManager._build_mcp_local_specs()]
        E --> H[FunctionManager.get_tool_specs()]
        F --> I[ToolManager._fetch_mcp_tools_http()]
        G --> J[ToolManager._fetch_mcp_tools_stdio()]
        H & I & J --> K[List of ToolSpec]
        K --> L[LLM Tool Calling]
        L --> M{Tool Call Detected?}
        M -- Yes --> N[ToolManager.execute_tool()]
        N --> O{ToolingConfig Type?}
        O -- "function" --> P[ToolManager._execute_function_tool()]
        O -- "mcp_remote" --> Q[ToolManager._execute_mcp_remote_tool()]
        O -- "mcp_local" --> R[ToolManager._execute_mcp_local_tool()]
        P --> S[FunctionManager.execute_function()]
        Q --> T[MCP Client (HTTP) .call_tool()]
        R --> U[MCP Client (Stdio) .call_tool()]
        S & T & U --> V[Tool Execution Result]
        V --> A
    end
```
**Diagram: Tooling and Function Calling Flow**
Sources:
- [runtime/node/agent/tool/tool_manager.py:38-173]()
- [entity/configs/node/tooling.py:106-144]()

## Tooling Configuration

Tooling is configured within the `config` section of an agent node in a workflow YAML file. The `tooling` field expects a list of `ToolingConfig` objects, each specifying a type of tool and its specific configuration.

### `ToolingConfig` Structure

The `ToolingConfig` is an abstract base class, with concrete implementations for different tool types:

- **`FunctionToolConfig`**: Used for Python functions.
  - `tools`: A list of `FunctionToolEntryConfig` objects, each specifying a function by `name`.
    - `name`: The name of the function (e.g., `get_weather`, `get_city_num`). It can also be `module_name:All` to load all functions from a module.
    - `auto_fill`: (Optional, default `True`) Whether to auto-fill description and parameters from the Python function signature.
  - `auto_load`: (Optional, default `True`) Whether to automatically load functions from the `functions/function_calling` directory on startup.
  - `timeout`: (Optional) Execution timeout in seconds for the function.
  
  Example usage in `yaml_instance/demo_function_call.yaml`:
  ```yaml
  tooling:
    - type: function
      config:
        auto_load: true
        tools:
          - name: get_weather
          - name: get_city_num
  ```
  [yaml_instance/demo_function_call.yaml:25-31]()

- **`McpRemoteConfig`**: Used for tools exposed by a remote MCP server.
  - `server`: The URL of the remote MCP server (e.g., `http://127.0.0.1:8001/mcp`).
  - `headers`: (Optional) HTTP headers for the request.
  - `timeout`: (Optional) HTTP request timeout in seconds.
  - `attempts`: (Optional) Number of retry attempts for fetching tools.

  Example usage in `yaml_instance/demo_mcp.yaml`:
  ```yaml
  tooling:
    - type: mcp_remote
      config:
        server: http://127.0.0.1:8001/mcp
  ```
  [yaml_instance/demo_mcp.yaml:18-21]()

- **`McpLocalConfig`**: Used for tools exposed by a local MCP process.
  - `command`: The command to launch the local MCP process.
  - `args`: (Optional) Arguments for the command.
  - `env`: (Optional) Environment variables for the process.
  - `cwd`: (Optional) Working directory for the process.
  - `timeout`: (Optional) Process execution timeout in seconds.

All `ToolingConfig` types also support an optional `prefix` field, which is prepended to the tool names to avoid naming conflicts when multiple tool configurations are used.

Sources:
- [entity/configs/node/tooling.py:155-186]()
- [yaml_instance/demo_function_call.yaml:25-31]()
- [yaml_instance/demo_mcp.yaml:18-21]()

## `functions/function_calling` Library

The `functions/function_calling` directory contains a collection of Python modules, each defining one or more functions that can be exposed as tools to agents. These functions are automatically discovered and their signatures are used to generate `ToolSpec` objects, which LLMs can then use for function calling.

The `FunctionManager` [runtime/node/agent/tool/tool_manager.py:50]() is responsible for loading these functions and making them available.

### Built-in Tool Categories

The `functions/function_calling` directory is structured into subdirectories, each representing a category of tools:

- **`web`**: Tools for web interaction.
  - `browse.py`: Provides functions for browsing web pages, extracting content, and summarizing.
  - `search.py`: Integrates with search engines (e.g., Serper.dev) to perform web searches.
- **`deep_research`**: Tools for in-depth research and information retrieval.
  - `arxiv.py`: Functions to search and retrieve papers from arXiv.
  - `file_search.py`: Functions to search for files within a specified directory.
  - `google_scholar.py`: Functions to search for academic papers on Google Scholar.
  - `wikipedia.py`: Functions to query Wikipedia for information.
- **`code_executor`**: Tools for executing code.
  - `python_executor.py`: Executes Python code in a sandboxed environment.
- **`video`**: Tools for video processing and generation.
  - `video_editor.py`: Functions for editing video files.
  - `video_generator.py`: Functions for generating videos from text or images.
- **`file`**: Tools for file system operations.
  - `file_operations.py`: Provides functions for reading, writing, and managing files.
- **`weather`**: Tools for weather information.
  - `weather_api.py`: Functions to fetch current weather data for a given location.

### Example: `weather_api.py`

The `weather_api.py` module might contain functions like `get_weather` and `get_city_num`, as referenced in `yaml_instance/demo_function_call.yaml` [yaml_instance/demo_function_call.yaml:29-30](). These functions would typically interact with external weather APIs to retrieve real-time temperature and other meteorological data.

```mermaid
graph TD
    subgraph "functions/function_calling"
        subgraph "web"
            W1[browse.py]
            W2[search.py]
        end
        subgraph "deep_research"
            DR1[arxiv.py]
            DR2[file_search.py]
            DR3[google_scholar.py]
            DR4[wikipedia.py]
        end
        subgraph "code_executor"
            CE1[python_executor.py]
        end
        subgraph "video"
            V1[video_editor.py]
            V2[video_generator.py]
        end
        subgraph "file"
            F1[file_operations.py]
        end
        subgraph "weather"
            WE1[weather_api.py]
        end
    end

    subgraph "ChatDev System"
        TM[ToolManager]
        FM[FunctionManager]
        TC[ToolingConfig]
        TS[ToolSpec]
        LLM[LLM (e.g., OpenAIProvider)]
    end

    FM -- "Loads functions from" --> W1 & W2 & DR1 & DR2 & DR3 & DR4 & CE1 & V1 & V2 & F1 & WE1
    TC -- "References function names" --> WE1
    FM -- "Generates" --> TS
    TM -- "Aggregates" --> TS
    TS -- "Provided to" --> LLM
    LLM -- "Calls functions based on" --> TS
    LLM -- "Requests execution via" --> TM
    TM -- "Executes via" --> FM
    FM -- "Invokes Python function" --> WE1
```
**Diagram: `functions/function_calling` Library Integration**
Sources:
- [runtime/node/agent/tool/tool_manager.py:50]()
- [yaml_instance/demo_function_call.yaml:29-30]()

## MCP Integration Details

The Multi-Agent Communication Protocol (MCP) allows ChatDev agents to interact with external services or other agents that expose tools.

### `fastmcp` Client

The `ToolManager` uses the `fastmcp` library [runtime/node/agent/tool/tool_manager.py:15]() to communicate with MCP servers. It supports two transport mechanisms:

- **`StreamableHttpTransport`**: For remote MCP servers accessible via HTTP [runtime/node/agent/tool/tool_manager.py:78](). This is used by `McpRemoteConfig`.
- **`StdioTransport`**: For local MCP processes that communicate over standard input/output streams [runtime/node/agent/tool/tool_manager.py:45](). This is used by `McpLocalConfig`.

### Fetching and Executing MCP Tools

- **Fetching**: `_fetch_mcp_tools_http` [runtime/node/agent/tool/tool_manager.py:66-91]() and `_fetch_mcp_tools_stdio` [runtime/node/agent/tool/tool_manager.py:93-95]() methods are responsible for listing available tools from MCP servers. These methods return a list of tool definitions that are then converted into `ToolSpec` objects.
- **Executing**: `_execute_mcp_remote_tool` and `_execute_mcp_local_tool` methods handle the actual invocation of MCP tools, passing the tool name and arguments to the respective `fastmcp` client.

Sources:
- [runtime/node/agent/tool/tool_manager.py:15]()
- [runtime/node/agent/tool/tool_manager.py:45]()
- [runtime/node/agent/tool/tool_manager.py:66-95]()

## Natural Language Space to Code Entity Space

The following diagram illustrates how natural language instructions or tool calls from an LLM are mapped to specific code entities within ChatDev's tooling system.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[LLM Output: Tool Call]
        NL -- "e.g., call get_weather(city='London')" --> NL_Args[Arguments: city='London']
    end

    subgraph "ChatDev Code Entity Space"
        direction LR
        TM_Exec[ToolManager.execute_tool(tool_name, arguments, tool_config)]
        TM_Exec -- "Dispatches based on tool_config.type" --> F_Exec[ToolManager._execute_function_tool]
        TM_Exec -- "Dispatches based on tool_config.type" --> MCP_R_Exec[ToolManager._execute_mcp_remote_tool]
        TM_Exec -- "Dispatches based on tool_config.type" --> MCP_L_Exec[ToolManager._execute_mcp_local_tool]

        F_Exec -- "Invokes" --> FM_Exec[FunctionManager.execute_function(original_name, arguments)]
        FM_Exec -- "Calls Python function" --> Python_Func[functions/function_calling/weather/weather_api.py::get_weather(city)]

        MCP_R_Exec -- "Uses" --> MCP_Client_HTTP[fastmcp.Client(StreamableHttpTransport)]
        MCP_Client_HTTP -- "Calls remote tool" --> Remote_MCP_Server[External MCP Server]

        MCP_L_Exec -- "Uses" --> MCP_Client_Stdio[fastmcp.Client(StdioTransport)]
        MCP_Client_Stdio -- "Communicates with" --> Local_MCP_Process[Local MCP Process]
    end

    NL --> TM_Exec
    Python_Func --> Result[Tool Result]
    Remote_MCP_Server --> Result
    Local_MCP_Process --> Result
    Result --> NL
```
**Diagram: Natural Language to Code Entity Mapping for Tool Execution**
Sources:
- [runtime/node/agent/tool/tool_manager.py:147-173]()
- [runtime/node/agent/tool/tool_manager.py:78]()
- [runtime/node/agent/tool/tool_manager.py:45]()

---

