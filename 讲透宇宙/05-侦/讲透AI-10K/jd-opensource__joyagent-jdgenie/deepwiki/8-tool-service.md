<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 8 Tool Service · fetched 2026-11-19 -->

# Tool Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genie-tool/.env_template](genie-tool/.env_template)
- [genie-tool/genie_tool/tool/code_interpreter.py](genie-tool/genie_tool/tool/code_interpreter.py)
- [genie-tool/genie_tool/tool/report.py](genie-tool/genie_tool/tool/report.py)

</details>



The Tool Service (`genie-tool`) is a Python 3.11 service running on port 1601 that provides the execution backend for code interpretation, report generation, deep search, NL2SQL, and related data analysis capabilities. The Java backend (`genie-backend`) delegates computationally intensive tasks to this service via HTTP.

For information about the tools available to agents from the agent framework perspective, see [Tool System](#6). For details about the backend service that orchestrates tool execution, see [Backend Service](#7).

**Child pages:**
- [Tool Service Overview](#8.1) — module layout, virtual environment, SQLite initialization
- [Environment Configuration](#8.2) — complete `.env_template` variable reference
- [Search Engine Integration](#8.3) — Serper, Bing, Jina, and Sogou configuration

---

## Architecture and Integration

`genie-tool` acts as the execution layer between `genie-backend` and external services. It receives HTTP requests from the backend, executes the requested capability, and returns results either as streaming chunks or as synchronous responses.

### Module Layout

The following diagram maps the service's Python modules to their roles.

**`genie-tool` Module Map**

```mermaid
graph TD
    subgraph "genie_tool/tool/"
        CI["code_interpreter.py\ncode_interpreter_agent()"]
        RPT["report.py\nreport() / html_report()\nppt_report() / markdown_report()"]
        DS["deep_search (search.py)\nquery decompose + multi-source"]
        NL["nl2sql\nNL2SQLAgent"]
        SOP["plan_sop\nPlanSOP"]
        TRAG["table_rag\ntwo-stage table+field selection"]
    end

    subgraph "genie_tool/util/"
        LLMUtil["llm_util.py\nask_llm()"]
        FileUtil["file_util.py\ndownload_all_files()\nupload_file()"]
        PromptUtil["prompt_util.py\nget_prompt()"]
    end

    subgraph "genie_tool/db/"
        DBEngine["db_engine.py\nautobots.db init"]
    end

    subgraph "genie_tool/tool/"
        CIAgent["ci_agent.py\nCIAgent"]
    end

    CI --> CIAgent
    CI --> FileUtil
    RPT --> LLMUtil
    RPT --> FileUtil
    DS --> LLMUtil
    NL --> LLMUtil
    SOP --> LLMUtil
    TRAG --> LLMUtil
    CI --> PromptUtil
    RPT --> PromptUtil
```

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

### Service Integration Architecture

**Runtime Integration: `genie-backend` ↔ `genie-tool`**

```mermaid
graph TB
    Backend["GenieController\n(genie-backend port 8080)"]
    ToolService["genie-tool FastAPI\n(port 1601)"]

    subgraph "genie_tool/tool/"
        CI2["code_interpreter_agent()"]
        RPT2["report()"]
        DS2["deep_search"]
        NL2["NL2SQLAgent"]
    end

    subgraph "External"
        LLM["LLM API\nOPENAI_BASE_URL"]
        SearchAPIs["Search APIs\nSERPER / BING / JINA / SOGOU"]
        FileDB["file_db_dir/\nFILE_SAVE_PATH"]
        SQLite["autobots.db\nSQLITE_DB_PATH"]
    end

    subgraph "Execution"
        TempDir["tempfile.mkdtemp()\nisolated workspace"]
        CIAgentNode["CIAgent\n+ LiteLLMModel\n+ PythonInterpreterTool"]
    end

    Backend -->|"HTTP POST"| ToolService
    ToolService --> CI2
    ToolService --> RPT2
    ToolService --> DS2
    ToolService --> NL2

    CI2 --> CIAgentNode
    CI2 --> TempDir
    RPT2 --> LLM
    DS2 --> SearchAPIs

    CI2 --> FileDB
    RPT2 --> FileDB
    CI2 --> SQLite

    ToolService -->|"streaming chunks"| Backend
```

Sources: [genie-tool/.env_template:1-53](), [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

### Service Startup

The Tool Service startup is managed by `start_genie.sh`. See [Service Orchestration](#10) and [Startup Scripts](#10.1) for full details. The startup sequence for `genie-tool` is:

1. Copy `.env_template` → `.env` (if `.env` absent)
2. Inject `OPENAI_API_KEY` and `OPENAI_BASE_URL` from shell environment via `sed`
3. Export all variables from `.env` into the shell
4. Activate `.venv` and run `python -m genie_tool.db.db_engine` to initialize `autobots.db`
5. Launch `start.sh` in the background (uvicorn on port 1601)

Sources: [genie-tool/.env_template:1-18]()

---

## Environment Configuration

Configuration is managed through a `.env` file generated from `.env_template`. The full variable reference is documented in [Environment Configuration](#8.2). A brief summary of the main categories is below.

| Category | Key Variables | Default |
|----------|---------------|---------|
| **LLM** | `OPENAI_API_KEY`, `OPENAI_BASE_URL` | Required |
| **Models** | `DEFAULT_MODEL`, `CODE_INTEPRETER_MODEL`, `REPORT_MODEL` | `gpt-4.1` |
| **File storage** | `FILE_SAVE_PATH`, `SQLITE_DB_PATH`, `FILE_SERVER_URL` | `file_db_dir`, `autobots.db`, `http://127.0.0.1:1601/v1/file_tool` |
| **Search** | `USE_SEARCH_ENGINE`, `SEARCH_COUNT`, `SEARCH_TIMEOUT` | `serp`, `10`, `10` |
| **Search keys** | `SERPER_SEARCH_API_KEY`, `BING_SEARCH_API_KEY`, `JINA_SEARCH_API_KEY` | — |
| **NL2SQL** | `NL2SQL_MODEL_NAME`, `REWRITE_MODEL_NAME`, `THINK_MODEL_NAME` | `gpt-4o` |
| **TableRAG** | `TR_QDRANT_URL`, `TR_ES_CONFIGS_HOST`, `TR_USE_RERANK` | — |

See [Search Engine Integration](#8.3) for search engine setup details.

Sources: [genie-tool/.env_template:1-111]()

---

## Code Interpreter

The code interpreter is implemented in `code_interpreter_agent()` [genie-tool/genie_tool/tool/code_interpreter.py:27-137](). It creates an isolated `tempfile.mkdtemp()` workspace, downloads input files, runs a `CIAgent` (backed by `LiteLLMModel` + `PythonInterpreterTool` from `smolagents`) for up to 10 steps, uploads outputs to the file server, and deletes the workspace on completion.

The `create_ci_agent()` factory [genie-tool/genie_tool/tool/code_interpreter.py:155-179]() selects the model via the `CODE_INTEPRETER_MODEL` environment variable and pre-authorizes the following imports: `pandas`, `openpyxl`, `numpy`, `matplotlib`, `seaborn`.

**Step output types during streaming:**

| Type | Action |
|------|--------|
| `CodeOuput` | Upload intermediate code via `upload_file()` |
| `FinalAnswerStep` | Find generated files with `get_new_file_by_path()`, upload, yield `ActionOutput` |
| `ChatMessageStreamDelta` | Passed through silently |

For full documentation see [Code Interpreter](#6.3).

Sources: [genie-tool/genie_tool/tool/code_interpreter.py:27-137](), [genie-tool/genie_tool/tool/code_interpreter.py:155-179]()

---

## Report Generation

The `report()` entry point [genie-tool/genie_tool/tool/report.py:25-44]() dispatches to format-specific generators based on the `file_type` parameter. The model is read from `REPORT_MODEL`. Each generator calls `ask_llm()` with `stream=True` and yields content chunks back to the caller.

**Dispatch table:**

| `file_type` | Generator function | Prompt key | `top_p` |
|-------------|-------------------|------------|---------|
| `"markdown"` | `markdown_report()` | `markdown_prompt` | `0.9` |
| `"html"` | `html_report()` | `html_prompt` / `fix_html_prompt` | `0.9` |
| `"ppt"` | `ppt_report()` | `ppt_prompt` | `0.6` |

All generators:
1. Download input files via `download_all_files()`
2. Flatten `_search_result.txt` entries via `flatten_search_file()`
3. Truncate content to `int(LLMModelInfoFactory.get_context_length(model) * 0.8)` tokens using `truncate_files()`
4. Render a Jinja2 template retrieved via `get_prompt("report")`
5. Stream the LLM response via `ask_llm()`

For full documentation see [Report Generation](#6.4).

Sources: [genie-tool/genie_tool/tool/report.py:25-163]()

---

## File System Integration

The Tool Service manages files through a self-hosted endpoint on port 1601. The three key configuration values are [genie-tool/.env_template:16-18]():

| Variable | Default | Purpose |
|----------|---------|---------|
| `FILE_SAVE_PATH` | `file_db_dir` | Directory where uploaded files are persisted on disk |
| `SQLITE_DB_PATH` | `autobots.db` | SQLite database for file metadata (initialized by `genie_tool.db.db_engine`) |
| `FILE_SERVER_URL` | `http://127.0.0.1:1601/v1/file_tool` | Endpoint used by `upload_file()` and `download_all_files()` |

Files generated by the code interpreter or report functions are uploaded via `upload_file()` / `upload_file_by_path()` in `genie_tool/util/file_util.py`, and the returned file references are passed back to `genie-backend` as part of the tool response.

Sources: [genie-tool/.env_template:16-18](), [genie-tool/genie_tool/tool/code_interpreter.py:93-119]()

---

## Capability Summary

The table below maps the capabilities exposed by `genie-tool` to the implementing module and the relevant wiki page.

| Capability | Entry Point | Module | Detail Page |
|------------|-------------|--------|-------------|
| Python code execution | `code_interpreter_agent()` | `genie_tool/tool/code_interpreter.py` | [Code Interpreter](#6.3) |
| Report generation (HTML/MD/PPT) | `report()` | `genie_tool/tool/report.py` | [Report Generation](#6.4) |
| Web search + synthesis | `deep_search` | `genie_tool/tool/` (search) | [Deep Search Tools](#6.5) |
| Natural language to SQL | `NL2SQLAgent` | `genie_tool/tool/nl2sql/` | [NL2SQL Engine](#4.4) |
| SOP-based planning | `PlanSOP` / `sop_choose` | `genie_tool/tool/plan_sop/` | [Plan SOP Tool](#6.7) |
| Table + field retrieval | `table_rag` | `genie_tool/tool/table_rag/` | [TableRAG](#4.3) |

Sources: [genie-tool/.env_template:1-111](), [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

---

## Configuration Best Practices

### Required Configuration

**Minimum viable configuration** for Tool Service operation:

```bash
# LLM Access (Required)
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=https://api.openai.com/v1

# File System (Use defaults)
FILE_SAVE_PATH=file_db_dir
SQLITE_DB_PATH=autobots.db

# Model Selection (Use defaults)
DEFAULT_MODEL=gpt-4.1
```

**Sources:** [genie-tool/.env_template:1-27]()

### Optional Enhancements

**Search capabilities** require at least one search engine configured:

```bash
USE_SEARCH_ENGINE=serp
SERPER_SEARCH_URL=https://google.serper.dev/search
SERPER_SEARCH_API_KEY=...
```

**Alternative LLM providers** can be enabled:

```bash
# DeepSeek
DEEPSEEK_API_KEY=...

# Anthropic Claude
ANTHROPIC_API_KEY=...
ANTHROPIC_API_BASE=...
```

**Sources:** [genie-tool/.env_template:5-10](), [genie-tool/.env_template:48-49]()

### Security Considerations

1. **API Key Protection**: Never commit `.env` files with actual keys to version control
2. **Sensitive Word Filtering** [genie-tool/.env_template:12-13]():
   ```bash
   SENSITIVE_WORD_REPLACE=true
   ```
3. **Workspace Isolation**: Code interpreter uses temporary directories cleaned after execution
4. **Library Restrictions**: Only pre-authorized Python libraries are importable in code execution

**Sources:** [genie-tool/.env_template:12-13](), [genie-tool/genie_tool/tool/code_interpreter.py:171-177]()

---

## Summary

The Tool Service is a Python FastAPI application that provides:

- **Code Interpreter**: Sandboxed Python execution using `CIAgent` and `PythonInterpreterTool` with pandas, numpy, matplotlib support
- **Report Generator**: Multi-format report generation (Markdown, HTML, PPT) with context-aware truncation
- **Search Integration**: Unified search interface supporting Bing, Jina, Sogou, and Serper APIs
- **File Management**: Centralized file operations through `file_db_dir/` and SQLite tracking

Configuration is managed through `.env` with template-based initialization. The service integrates with the backend through HTTP APIs with streaming support, and runs on port 1601 as part of the unified deployment managed by `start_genie.sh`.

For details on tool invocation from the agent perspective, see [Tool System](#6). For backend integration details, see [Backend Service](#7).

**Sources:** [genie-tool/.env_template:1-111](), [start_genie.sh:62-126](), [genie-tool/genie_tool/tool/code_interpreter.py:1-184](), [genie-tool/genie_tool/tool/report.py:1-167]()

---

