<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 6 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



The Tool System is the execution layer of JoyAgent-JDGenie. It defines a unified `BaseTool` Java interface that all tools implement, a `ToolCollection` that registers them, and a dispatch layer in `GenieController#buildToolCollection` that routes agent tool calls to the appropriate backend. Built-in tools call out to either the `genie-tool` Python service (port 1601) or the `genie-client` MCP bridge (port 8188). External MCP servers can be added without any Java code changes.

For agent orchestration details, see page [3](/3). For the `genie-tool` Python service internals, see page [8](/8). For `genie-client` MCP bridging, see page [10.3](/10.3).

**Subsections**

| Page | Title | Contents |
|------|-------|----------|
| [6.1](/6.1) | Tool Architecture | `BaseTool` interface, `ToolCollection`, dispatch in `GenieController#buildToolCollection` |
| [6.2](/6.2) | Built-in Tools | Reference table for all tool descriptors from `application.yml` |
| [6.3](/6.3) | Code Interpreter | `CIAgent`, `LiteLLMModel`, file handling, `CODE_INTERPRETER_MODEL` |
| [6.4](/6.4) | Report Generation | `report()`, `ppt_report()`, `html_report()`, `ask_llm()`, file server delivery |
| [6.5](/6.5) | Deep Search Tools | Query decomposition, Serper / Bing / Jina / Sogou backends |
| [6.6](/6.6) | File Operations | `file_tool` upload/get, format constraints, `FILE_SERVER_URL` |
| [6.7](/6.7) | Plan SOP Tool | `PlanSOP`, `SOPDict`, Qdrant recall, similarity-based mode selection |
| [6.8](/6.8) | MCP Integration | `mcp_server_url`, `genie-client` bridge, MCP tools in `ToolCollection` |
| [6.9](/6.9) | Custom Tool Development | Implementing `BaseTool`, `WeatherTool` example, registration in `buildToolCollection` |

---

## System Architecture

The backend `GenieController` assembles all tools into a `ToolCollection` at request time. Tools that require computation are dispatched via HTTP to `genie-tool` (port 1601). Tools using external protocols are forwarded through `genie-client` (port 8188).

**Tool System – Code Entity Map**

```mermaid
graph TB
    subgraph "genie-backend (port 8080)"
        GC["GenieController\n#buildToolCollection()"]
        TC["ToolCollection\n.addTool(BaseTool)"]
        BT["BaseTool interface\ngetName() / getDescription()\ntoParams() / execute()"]
        PT["plan_tool (built-in)"]
        FT["file_tool (built-in)"]
        CA["code_agent descriptor\n→ code_interpreter_url"]
        RT["report_tool descriptor\n→ code_interpreter_url"]
        DS["deep_search_tool descriptor\n→ deep_search_url"]
        MCP["MCP tool wrappers\n→ mcp_client_url"]
    end

    subgraph "genie-tool (port 1601)"
        CI["code_interpreter\n(CIAgent)"]
        RPT["report\nreport() / ppt_report() / html_report()"]
        DSS["deep_search"]
        NL["nl2sql (NL2SQLAgent)"]
        SOP["plan_sop (PlanSOP)"]
        TRAG["table_rag"]
    end

    subgraph "genie-client (port 8188)"
        MCPB["MCP protocol bridge\nSSE to mcp_server_url"]
    end

    subgraph "External"
        LLM["LLM API\n(/chat/completions)"]
        Search["Search APIs\n(Serper / Bing / Jina)"]
        ExtMCP["External MCP Servers\n(mcp_server_url)"]
    end

    GC --> TC
    TC --> BT
    BT --> PT
    BT --> FT
    BT --> CA
    BT --> RT
    BT --> DS
    BT --> MCP

    CA -->|"HTTP POST"| CI
    RT -->|"HTTP POST"| RPT
    DS -->|"HTTP POST"| DSS
    MCP -->|"HTTP POST"| MCPB

    CI --> LLM
    RPT --> LLM
    DSS --> Search
    MCPB --> ExtMCP
```

Sources: [genie-backend/src/main/resources/application.yml:76-131](), [README.md:314-354]()

---

## Tool Configuration

### Backend Tool Descriptors (`application.yml`)

Tool descriptions and JSON-schema parameter definitions are stored under `autobots.autoagent.tool` in `application.yml`. The backend reads these at startup to build tool prompts for the LLM.

| Tool Key | Config Path | Dispatched To |
|----------|-------------|---------------|
| `plan_tool` | `autobots.autoagent.tool.plan_tool` | Inline (no remote call) |
| `code_agent` | `autobots.autoagent.tool.code_agent` | `code_interpreter_url` (port 1601) |
| `report_tool` | `autobots.autoagent.tool.report_tool` | `code_interpreter_url` (port 1601) |
| `file_tool` | `autobots.autoagent.tool.file_tool` | Inline file service |
| `deep_search_tool` | `autobots.autoagent.tool.deep_search_tool` | `deep_search_url` (port 1601) |

### Service URL Configuration

| Config Key | Default Value | Purpose |
|------------|--------------|---------|
| `code_interpreter_url` | `http://127.0.0.1:1601` | Code execution and report generation |
| `deep_search_url` | `http://127.0.0.1:1601` | Internet search |
| `mcp_client_url` | `http://127.0.0.1:8188` | MCP tool bridge |
| `knowledge_url` | `http://127.0.0.1:1601` | Knowledge base queries |
| `data_analysis_url` | `http://127.0.0.1:1601` | Data analysis agent |
| `mcp_server_url` | *(SSE endpoint)* | Comma-separated external MCP server URLs |

Sources: [genie-backend/src/main/resources/application.yml:126-131]()

## Built-in Tool Categories

### Planning Tool (`plan_tool`)

The `plan_tool` runs inline in the backend (no remote call). It enables the Planner agent to create and update a structured task list. The full JSON schema is defined at `autobots.autoagent.tool.plan_tool.params`.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `command` | Yes | `create` — only valid value for task creation |
| `title` | When `command=create` | Short task title |
| `steps` | When `command=create` | Array of step strings: `"执行顺序N. 简称：描述"` |
| `step_index` | When `command=mark_step` | Index of the step to update |
| `step_status` | When `command=mark_step` | `not_started`, `in_progress`, `completed`, `blocked` |
| `step_notes` | No | Optional notes for the step |

Sources: [genie-backend/src/main/resources/application.yml:77-79]()

### Code Agent (`code_agent`)

The `code_agent` descriptor wraps the `CIAgent` class in `genie-tool`. The backend sends a `task` string via HTTP POST to `code_interpreter_url`. The JSON schema is at `autobots.autoagent.tool.code_agent.params`.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `task` | Yes | Full task description including business context, file names, and data details |

Constraints specified in the descriptor:
- Must **not** process `.txt`, `.md`, or `.html` files directly (convert to `.csv` first).
- **Can** read `.xlsx` and `.csv` files natively.
- Must not be used to validate HTML report output.

For implementation details of the `CIAgent` and `LiteLLMModel` integration, see page [6.3](/6.3).

Sources: [genie-backend/src/main/resources/application.yml:80-90]()

### Report Tool (`report_tool`)

The `report_tool` descriptor routes to the `genie-tool` report module via `code_interpreter_url`. The Python-side functions are `report()`, `ppt_report()`, `markdown_report()`, and `html_report()`. The JSON schema is at `autobots.autoagent.tool.report_tool.params`.

| Parameter | Required | Description |
|-----------|----------|-------------|
| `fileType` | Yes | `markdown`, `html`, or `ppt` |
| `task` | Yes | Detailed content requirements and data to include |
| `fileName` | Yes | Chinese-prefixed filename with correct extension (`.md` or `.html`) |
| `fileDescription` | Yes | Short description tied to the user task |

Notes:
- Both PPT and HTML outputs use `.html` as the file extension.
- Filenames must not contain special characters like `、，？`; use `_` instead.
- This tool must not be used to query data (it only generates documents).

For implementation details, see page [6.4](/6.4).

Sources: [genie-backend/src/main/resources/application.yml:91-93]()

### File Tool (`file_tool`)

The `file_tool` is an inline backend tool for reading and writing files. Its JSON schema is at `autobots.autoagent.tool.file_tool.params`, and its truncation limit is set by `autobots.autoagent.tool.file_tool.truncate_len` (30,000 characters).

| Parameter | Required | Description |
|-----------|----------|-------------|
| `command` | Yes | `upload` (write) or `get` (read) |
| `filename` | Yes | Chinese-prefixed unique filename; no special characters |
| `content` | When `command=upload` | Text content to write |
| `description` | When `command=upload` | ~20 character summary of content |

Supported file formats:

| Can Read | Can Write |
|----------|-----------|
| `.txt`, `.md`, `.html` | `.txt`, `.md`, `.html`, `.csv` |
| *(plain text only)* | *(not `.xlsx`; not `.pdf`, `.png`, `.zip`)* |

For more details on upload/download behavior and `FILE_SERVER_URL` integration, see page [6.6](/6.6).

Sources: [genie-backend/src/main/resources/application.yml:94-109]()

### Deep Search Tool (`deep_search_tool`)

The `deep_search_tool` descriptor forwards queries to the `deep_search` module in `genie-tool` via `deep_search_url`. The active parameters live under `autobots.autoagent.tool.deep_search`.

| Config Key | Value | Description |
|------------|-------|-------------|
| `params.query` | string | Full search query text |
| `page_count` | `5` | Maximum pages retrieved per search |
| `message.truncate_len` | `20000` | Character cap on message content |
| `file_desc.truncate_len` | `1500` | Character cap on file descriptions |

For search engine backend selection (Serper / Bing / Jina / Sogou) and environment variables, see page [6.5](/6.5).

Sources: [genie-backend/src/main/resources/application.yml:110-121]()

---

## Custom Tool Integration

### `BaseTool` Interface

All tools — built-in and custom — implement the `BaseTool` Java interface. The `GenieController#buildToolCollection` method instantiates and registers them in a `ToolCollection`.

**`BaseTool` interface and `ToolCollection` registration flow**

```mermaid
flowchart LR
    subgraph "BaseTool interface"
        getName["getName(): String"]
        getDescription["getDescription(): String"]
        toParams["toParams(): Map<String,Object>"]
        execute["execute(Object): Object"]
    end

    subgraph "WeatherTool (example)"
        wName["getName() → \"agent_weather\""]
        wDesc["getDescription() → \"查询天气的智能体\""]
        wParams["toParams() → JSON schema with location field"]
        wExec["execute() → \"今日天气晴朗\""]
    end

    subgraph "GenieController"
        build["buildToolCollection()"]
        addTool["toolCollection.addTool(weatherTool)"]
    end

    getName -.implements.-> wName
    getDescription -.implements.-> wDesc
    toParams -.implements.-> wParams
    execute -.implements.-> wExec

    build --> addTool
    addTool --> wName
```

The `WeatherTool` example from the README illustrates the minimum implementation required. Any class that implements the four interface methods and is passed to `toolCollection.addTool()` becomes immediately available to all agent modes.

For a complete walkthrough with code examples, see page [6.9](/6.9).

Sources: [README.md:314-354]()

### MCP (Model Context Protocol) Integration

External tools are added by listing SSE endpoint URLs in `mcp_server_url` (comma-separated). The `genie-client` service (port 8188) reads these URLs, establishes SSE connections, and exposes the discovered tools through `mcp_client_url` so the backend can include them in the `ToolCollection`.

**MCP configuration and dispatch path**

```mermaid
flowchart LR
    YAML["application.yml\nmcp_server_url (comma-separated SSE URLs)\nmcp_client_url = http://127.0.0.1:8188"]
    GC["GenieController\n#buildToolCollection()"]
    TC["ToolCollection\n(MCP tool wrappers)"]
    GC_CLIENT["genie-client\n(port 8188)\nSSE bridge"]
    EXT1["External MCP Server 1\nhttp://ip1:port1/sse"]
    EXT2["External MCP Server 2\nhttp://ip2:port2/sse"]

    YAML -->|"read at startup"| GC
    GC -->|"addTool(mcpWrapper)"| TC
    TC -->|"execute() → HTTP POST"| GC_CLIENT
    GC_CLIENT -->|"SSE"| EXT1
    GC_CLIENT -->|"SSE"| EXT2
```

To add an MCP server, edit `application.yml`:

```
mcp_server_url: "http://ip1:port1/sse,http://ip2:port2/sse"
```

Then restart the backend. No Java code changes are required. For the full integration guide, see page [6.8](/6.8).

Sources: [README.md:285-302](), [genie-backend/src/main/resources/application.yml:128-129]()

## File Operations and Storage

The Tool System provides comprehensive file management capabilities:

```mermaid
graph TB
    subgraph "File Operations"
        Upload["upload_file()"]
        Download["download_all_files()"]
        Process["File Processing"]
        Storage["Local File Storage"]
    end
    
    subgraph "Supported Formats"
        Tables["Tables: xlsx, xls, csv"]
        Text["Text: txt, md, html"]
        Code["Code: py"]
        Search["Search Results: _search_result.txt"]
    end
    
    subgraph "Processing Logic"
        TableProc["Pandas DataFrame<br/>df.head(10)"]
        TextProc["Text Truncation<br/>max_file_abstract_size"]
        SearchProc["flatten_search_file()"]
    end
    
    Upload --> Storage
    Download --> Process
    Process --> Tables
    Process --> Text
    Process --> Search
    
    Tables --> TableProc
    Text --> TextProc
    Search --> SearchProc
```

Configuration parameters:
- `FILE_SAVE_PATH`: Local storage directory
- `SQLITE_DB_PATH`: Database for metadata
- `FILE_SERVER_URL`: Service endpoint for file operations

Sources: [genie-tool/.env_template:15-18](), [genie-tool/genie_tool/tool/code_interpreter.py:41-74]()

## Custom Tool Development

### Adding New Tools

1. **Implement BaseTool Interface**: Create tool class with required methods
2. **Register in ToolCollection**: Add to `GenieController#buildToolCollection`
3. **Configure Dependencies**: Update environment variables if needed

### MCP Server Integration

1. **Configure Server URLs**: Update `mcp_server_url` in `application.yml`
2. **Start MCP Client**: Service automatically connects to configured servers
3. **Tool Discovery**: MCP tools become available to agents automatically

Example workflow for MCP integration:
- Configure 12306 ticket tool server
- Query: "规划7月7天2人从北京出发去新疆旅行计划，并查询相关火车票信息"
- Result: Genie designs travel plan → calls MCP tool → generates report

Sources: [README.md:285-295]()

## Error Handling and Monitoring

The Tool System implements comprehensive error handling:

- **Timeout Management**: Configurable timeouts for external API calls
- **Resource Cleanup**: Temporary directory cleanup in `finally` blocks
- **Streaming Error Handling**: Graceful degradation for streaming operations
- **File Processing Errors**: Safe handling of malformed files

Key monitoring points:
- Tool execution duration via `@timer()` decorators
- File upload/download success rates
- LLM API response times and error rates
- Memory usage for large file processing

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:131-136](), [genie-tool/genie_tool/tool/report.py:25]()

---

