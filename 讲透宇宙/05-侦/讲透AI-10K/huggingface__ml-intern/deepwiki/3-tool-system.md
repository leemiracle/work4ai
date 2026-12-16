<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 3 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/tools.py](agent/core/tools.py)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/dataset_tools.py](agent/tools/dataset_tools.py)

</details>



The tool system in `ml-intern` is the primary interface through which the agent interacts with the external world [agent/core/tools.py:1-4](). It is built around a flexible routing architecture that manages a diverse set of capabilities, ranging from local filesystem operations to remote cloud job submission and Model Context Protocol (MCP) integrations [agent/core/tools.py:1-4]().

## ToolRouter Architecture

The `ToolRouter` class acts as the central registry and dispatcher for all tools [agent/core/tools.py:122-126](). It manages the lifecycle of tool registration, converts internal `ToolSpec` objects into LLM-compatible formats, and routes incoming tool calls to the appropriate handler functions [agent/core/tools.py:122-154]().

### Tool Registration and Lifecycle
1.  **Built-in Tools**: During initialization, the router calls `create_builtin_tools` to register core tools like `hf_jobs`, `research`, and `plan_tool` [agent/core/tools.py:137-138]().
2.  **MCP Integration**: If MCP servers are configured, the router initializes a `fastmcp.Client` [agent/core/tools.py:141-150](). It then fetches remote tool definitions via `register_mcp_tools` [agent/core/tools.py:156-176](), while enforcing a `NOT_ALLOWED_TOOL_NAMES` blocklist (`["hf_jobs", "hf_doc_search", "hf_doc_fetch", "hf_whoami"]`) to prevent shadowing or security risks [agent/core/tools.py:61]().
3.  **OpenAPI Tools**: The router supports async registration of OpenAPI-based tools, such as the Hugging Face API search tool via `register_openapi_tool` [agent/core/tools.py:177-197]().

### Tool Dispatch Flow
The following diagram illustrates how a tool call from the LLM is processed by the `ToolRouter`.

**Diagram: Tool Execution Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM (Tool Call)"]
    end

    subgraph "Code Entity Space"
        TR["ToolRouter [agent/core/tools.py]"]
        TS["ToolSpec [agent/core/tools.py]"]
        MCPC["fastmcp.Client [agent/core/tools.py]"]
        
        subgraph "Handlers"
            BH["Built-in Handlers (e.g., hf_jobs_handler)"]
            MH["MCP Call Dispatcher"]
        end
    end

    LLM -->|"call_tool(name, args)"| TR
    TR -->|"lookup"| TS
    
    TS -->|"has handler?"| BH
    TS -.->|"no handler (MCP)"| MCPC
    MCPC --> MH
```

**Sources:**
- `ToolRouter` definition and MCP client initialization: [agent/core/tools.py:122-150]()
- Tool registration methods: [agent/core/tools.py:153-197]()
- `ToolSpec` and blocklist: [agent/core/tools.py:61](), [agent/core/tools.py:112-120]()

---

## Tool Categories

The agent's capabilities are partitioned into specialized tool groups. Each group handles a specific domain of the machine learning workflow.

### 3.1 ToolRouter and MCP Integration
Detailed mechanics of the `ToolRouter`, including the `fastmcp` client lifecycle, handling of `TextContent`, `ImageContent`, and `EmbeddedResource` types from MCP [agent/core/tools.py:83-107](), and the conversion of these results into strings for the LLM.
For details, see [ToolRouter and MCP Integration](#3.1).

### 3.2 HF Jobs Tool
The `hf_jobs` tool is the primary mechanism for heavy compute [agent/tools/jobs_tool.py:21](). It allows the agent to submit Python scripts or Docker containers to Hugging Face infrastructure via the `HfJobsTool` class [agent/tools/jobs_tool.py:21](). It supports hardware selection, log streaming, and job status tracking.
For details, see [HF Jobs Tool](#3.2).

### 3.3 Sandbox Tool
The `sandbox_create` tool provisions a remote environment (HF Space) where the agent can execute shell commands and edit code. In local execution mode, these are swapped for local tool handlers which use `subprocess` and `pathlib` to interact with the host machine.
For details, see [Sandbox Tool](#3.3).

### 3.4 Research Tool and Papers Discovery
This category includes the `research` sub-agent and the `hf_papers` suite [agent/core/tools.py:48-50](). It enables the agent to search for trending papers, read PDFs, and explore citation graphs [agent/core/tools.py:48-50]().
For details, see [Research Tool and Papers Discovery](#3.4).

### 3.5 HF Repository and GitHub Tools
Tools for source control and asset management. `hf_repo_files_handler` [agent/core/tools.py:40]() and `hf_repo_git_handler` [agent/core/tools.py:44]() handle Hugging Face Hub interactions, while GitHub tools allow searching for examples and reading repository structures [agent/tools/__init__.py:9-20]().
For details, see [HF Repository and GitHub Tools](#3.5).

### 3.6 Documentation and Dataset Tools
Tools for knowledge retrieval and data inspection [agent/tools/dataset_tools.py:1-6](). `inspect_dataset` provides comprehensive analysis including schema, splits, and sample rows in parallel for speed [agent/tools/dataset_tools.py:35-61](). Documentation tools provide access to library docs and API specs.
For details, see [Documentation and Dataset Tools](#3.6).

---

## Tool System Component Map

The tool system bridges the agent's logic with specific Python handlers and external APIs.

**Diagram: Tool System Mapping**
```mermaid
graph LR
    subgraph "ToolRouter [agent/core/tools.py]"
        direction TB
        B_TOOLS["Built-in Tools"]
        MCP_TOOLS["MCP Tools"]
    end

    subgraph "Subsystems"
        JOBS["Jobs System [agent/tools/jobs_tool.py]"]
        RESEARCH["Research Sub-agent [agent/tools/research_tool.py]"]
        SANDBOX["Sandbox/Shell [agent/tools/sandbox_tool.py]"]
        DATASETS["Dataset Inspection [agent/tools/dataset_tools.py]"]
        LOCAL["Local Ops [agent/tools/local_tools.py]"]
    end

    B_TOOLS -->|"hf_jobs"| JOBS
    B_TOOLS -->|"research"| RESEARCH
    B_TOOLS -->|"sandbox_create"| SANDBOX
    B_TOOLS -->|"hf_inspect_dataset"| DATASETS
    B_TOOLS -.->|"local_mode=True"| LOCAL
    
    MCP_TOOLS -->|"Remote Call"| ExternalServer["External MCP Servers"]
```

**Sources:**
- Tool Spec Imports: [agent/core/tools.py:16-52]()
- Dataset inspection logic: [agent/tools/dataset_tools.py:35-145]()
- Tool exports: [agent/tools/__init__.py:5-42]()

---

