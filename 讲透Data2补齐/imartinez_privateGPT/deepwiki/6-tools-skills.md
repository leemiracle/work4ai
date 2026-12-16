<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 6 Tools & Skills · fetched 2026-11-24 -->

# Tools & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [private_gpt/components/prompts/templates/chat/tools/semantic_search.j2](private_gpt/components/prompts/templates/chat/tools/semantic_search.j2)
- [private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2](private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2)
- [private_gpt/components/tools/builders/semantic_search_builder.py](private_gpt/components/tools/builders/semantic_search_builder.py)
- [private_gpt/components/tools/builders/tabular_data_builder.py](private_gpt/components/tools/builders/tabular_data_builder.py)
- [private_gpt/components/tools/processors/code_execution_processor.py](private_gpt/components/tools/processors/code_execution_processor.py)
- [private_gpt/components/tools/tool_names.py](private_gpt/components/tools/tool_names.py)
- [private_gpt/components/tools/tool_placeholders.py](private_gpt/components/tools/tool_placeholders.py)
- [tests/server/chat/test_chat_lifecycle_e2e.py](tests/server/chat/test_chat_lifecycle_e2e.py)

</details>



This page provides an architectural overview of privateGPT’s modular tools and skills framework. The system enables the LLM to interact with local knowledge bases, execute sandboxed code, query external databases, fetch web pages, integrate Model Context Protocol (MCP) servers, and dynamically load/unload user-defined skills. 

For complete technical specifications, refer to the individual child pages linked in each section below.

---

## 6.1. Tool Framework: Builders, Processors & Pipeline

The tool framework dynamically configures, transforms, and executes capabilities requested by the chat engine. Tools are defined through standard registries and instantiated via specialized builders such as `SemanticSearchToolBuilder` [private_gpt/components/tools/builders/semantic_search_builder.py:63-90]() and `TabularDataToolBuilder` [private_gpt/components/tools/builders/tabular_data_builder.py:96-124](). Tool processors (like `CodeExecutionProcessor`) intercept incoming requests to expand high-level abstract tools into concrete operational bundles [private_gpt/components/tools/processors/code_execution_processor.py:25-54](). Placeholders handle uninitialized tool definitions, and artifact references map contextual files to specific tool executions [private_gpt/components/tools/tool_placeholders.py:30-41]().

For details, see [Tool Framework: Builders, Processors & Pipeline](#6.1).

```mermaid
graph TD
    A["ResolvedChatRequest"] --> B["CodeExecutionProcessor"]
    B --> C["ToolPipeline"]
    C --> D["SemanticSearchToolBuilder"]
    C --> E["TabularDataToolBuilder"]
    D --> F["VectorArtifactIndex"]
    E --> G["PandasAIService"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Tool resolution pipeline linking chat requests to specific tool builders.*

Sources: 
- `private_gpt/components/tools/builders/semantic_search_builder.py:63-90`
- `private_gpt/components/tools/builders/tabular_data_builder.py:96-124`
- `private_gpt/components/tools/processors/code_execution_processor.py:25-54`
- `private_gpt/components/tools/tool_placeholders.py:30-41`

---

## 6.2. Tool Scheduling & Async Tool Execution

Once the LLM emits tool calls, the execution layer schedules and runs them asynchronously. The scheduling architecture relies on abstract schedulers like `BaseToolScheduler` [tests/server/chat/test_chat_lifecycle_e2e.py:126-126]() alongside task runners such as Celery's `tool_run_task`. This manages pending tool states, handles external or client-side tool calls, and processes output results back into the chat context loop.

For details, see [Tool Scheduling & Async Tool Execution](#6.2).

Sources:
- `tests/server/chat/test_chat_lifecycle_e2e.py:126-126`

---

## 6.3. Code Execution & Sandboxes

For capabilities requiring arbitrary code execution or environment interaction, privateGPT uses isolated sandbox sessions. These maintain virtual file systems (VFS), handle bash and text editor tool operations (`bash`, `text_editor`), mount necessary paths via environment managers, and clean or trace command outputs to protect the host system.

For details, see [Code Execution & Sandboxes](#6.3).

Sources:
- `private_gpt/components/tools/tool_names.py:12-26`

---

## 6.4. Database & Tabular Analysis Tools

Structured data analytics are supported through database inspectors, connection factories, and tabular analysis services. Natural language queries are transformed into safe SQL statements or executed via PandasAI sandboxes using builders like `TabularDataToolBuilder` [private_gpt/components/tools/builders/tabular_data_builder.py:96-124]() and definitions found in templates like `tabular_analysis.j2` [private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2:1-49]().

For details, see [Database & Tabular Analysis Tools](#6.4).

```mermaid
graph TD
    A["TabularDataToolBuilder"] --> B["PandasAIService"]
    B --> C["SandboxComponent"]
    D["DatabaseQueryTool"] --> E["DatabaseConnectionFactory"]
    E --> F["PostgreSQLOrMySQL"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Database and tabular tool architecture mapping natural language requests to underlying analytical engines.*

Sources:
- `private_gpt/components/tools/builders/tabular_data_builder.py:96-124`
- `private_gpt/components/prompts/templates/chat/tools/tabular_analysis.j2:1-49`

---

## 6.5. Web Search & Fetch Tools

External information retrieval is provided by web search services and URL scrapers. These integrate providers like Brave, manage link selection and ranking, clean scraped HTML content into readable Markdown, and bridge operations through `WEB_SEARCH_TOOL_NAME` and `WEB_FETCH_TOOL_NAME` [private_gpt/components/tools/tool_names.py:4-11]().

For details, see [Web Search & Fetch Tools](#6.5).

Sources:
- `private_gpt/components/tools/tool_names.py:4-11`

---

## 6.6. MCP Integration

The Model Context Protocol (MCP) integration allows privateGPT to connect seamlessly with local and remote MCP servers. It handles MCP runtimes, configuration schemas, OAuth flows, and includes specialized chat interceptors to inject MCP-discovered tools directly into active inference sessions.

For details, see [MCP Integration](#6.6).

Sources:
- `tests/server/chat/test_chat_lifecycle_e2e.py:30-36`

---

## 6.7. Skills System

The skills system allows modular extension of assistant capabilities through parseable skill definitions and entities. Managed by `SKILL_MANAGEMENT_TOOLS` [private_gpt/components/tools/tool_names.py:60-65](), skills can be dynamically loaded (`load_skill`) or unloaded (`unload_skill`) during conversation loops, altering system prompts, tool visibility, and mount sets accordingly [tests/server/chat/test_chat_lifecycle_e2e.py:36-44]().

For details, see [Skills System](#6.7).

Sources:
- `private_gpt/components/tools/tool_names.py:60-65`
- `tests/server/chat/test_chat_lifecycle_e2e.py:36-44`

---

