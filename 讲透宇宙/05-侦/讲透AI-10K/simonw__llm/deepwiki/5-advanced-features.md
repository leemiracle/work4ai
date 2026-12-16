<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage.md](docs/usage.md)

</details>



This page provides a high-level overview of the advanced capabilities in the `llm` codebase that extend beyond basic prompt-response interactions. These features—including tool execution, prompt templates, structured schemas, content fragments, and multi-modal attachments—integrate with core model execution.

For detailed information on each capability, refer to the child pages:
- [Tool System and Function Calling](#5.1) — Tool integration via `--functions`, plugin tools with `-T`, `Toolbox` classes, and execution chaining.
- [Template System](#5.2) — Prompt templates, YAML structure, variable interpolation, and composition.
- [Schema System and Structured Output](#5.3) — Structured output via `--schema`, JSON schema, Pydantic support, and the concise DSL.
- [Fragments and Attachments](#5.4) — Content fragments (`-f`, `--sf`) and multi-modal attachments (`-a`) for images, audio, and PDFs.

## Overview of Advanced Features

The LLM system coordinates advanced features through the core `Prompt` dataclass [llm/models.py:324-379] and response handling workflows [llm/models.py:1001-1185] (`Response` and `ChainResponse`). 

| Feature | Purpose | Key Classes & Functions | CLI Integration |
|---------|---------|-------------------------|-----------------|
| **Tools** | Function calling and external integrations | `Tool`, `Toolbox`, `ToolResult` [llm/models.py:125-167] | `--tool`, `--functions`, `--tools-debug` [llm/cli.py:374-444] |
| **Templates** | Reusable prompt patterns with parameters | `Template` [llm/models.py:188-286], `load_template()` | `--template`, `--param`, `--save` [llm/cli.py:207-247] |
| **Schemas** | Structured output and JSON validation | `resolve_schema_input()` [llm/utils.py:275-311], Pydantic | `--schema`, `--schema-multi` [llm/cli.py:167-206] |
| **Attachments** | Multi-modal inputs (images, files, URLs) | `Attachment` [llm/models.py:53-122], `resolve_attachment()` | `--attachment`, `--attachment-type` [llm/cli.py:97-166] |
| **Fragments** | Reusable text content and compositions | `Fragment`, `resolve_fragments()` [llm/utils.py:25-36] | `--fragment`, `--system-fragment` [llm/cli.py:445-505] |

Sources: [llm/models.py:125-167](), [llm/models.py:188-286](), [llm/models.py:53-122](), [llm/utils.py:25-36](), [llm/cli.py:374-444]()

## Advanced Features Integration Architecture

This diagram bridges natural language concepts with code entity names in `llm/models.py` and `llm/utils.py`, showing how prompt inputs, tools, schemas, and content management components are structured around `Prompt`.

```mermaid
graph TB
    subgraph "CoreModelInterface"
        Prompt["Prompt"]
        Response["Response"]
        AsyncResponse["AsyncResponse"]
        ChainResponse["ChainResponse"]
    end
    
    subgraph "ToolSystem"
        Tool["Tool"]
        Toolbox["Toolbox"] 
        ToolCall["ToolCall"]
        ToolResult["ToolResult"]
    end
    
    subgraph "ContentManagement"
        Fragment["Fragment"]
        Attachment["Attachment"]
        Template["Template"]
    end
    
    subgraph "SchemaSystem"
        SchemaResolver["resolve_schema_input()"]
        SchemaDSL["schema_dsl()"]
    end
    
    subgraph "DatabasePersistence"
        FragmentsTable["fragments_table"]
        ToolsTable["tools_table"] 
        SchemasTable["schemas_table"]
        AttachmentsTable["attachments_table"]
    end
    
    Prompt --> Tool
    Prompt --> Fragment
    Prompt --> Attachment
    Prompt --> SchemaResolver
    
    Response --> ToolCall
    Response --> ToolResult
    
    ChainResponse --> ToolCall
    
    Tool --> Toolbox
    ToolCall --> ToolResult
    
    Template --> Fragment
    Template --> Attachment
    
    SchemaResolver --> SchemaDSL
    SchemaResolver --> SchemasTable
    
    Fragment --> FragmentsTable
    Tool --> ToolsTable
    Attachment --> AttachmentsTable
    
    style Prompt fill:#e1f5fe
    style Response fill:#f3e5f5
    style Tool fill:#fff3e0
    style Fragment fill:#e8f5e8
```

Sources: [llm/models.py:324-379](), [llm/models.py:1001-1185](), [llm/models.py:395-610]()

## Data Flow Through Advanced Features

This execution flow illustrates how command-line options in `llm/cli.py` resolve into Python objects and execute through `Model.prompt()` [llm/models.py:809-999].

```mermaid
graph LR
    subgraph "InputProcessing"
        CLI["cli.py"]
        TemplateLoad["load_template()"]
        FragmentResolve["resolve_fragments()"]
        AttachmentResolve["resolve_attachment()"]
        SchemaResolve["resolve_schema_input()"]
    end
    
    subgraph "PromptAssembly" 
        PromptBuilder["Prompt.__init__()"]
        ToolsWrap["_wrap_tools()"]
        SchemaValidate["Schema Validation"]
        FragmentCombine["Fragment Concatenation"]
    end
    
    subgraph "ModelExecution"
        ModelPrompt["Model.prompt()"]
        StreamingResponse["Streaming Response"]
        ToolCallExtract["Tool Call Extraction"]
    end
    
    subgraph "AdvancedProcessing"
        ToolExecution["execute_tool_calls()"]
        SchemaExtraction["JSON Schema Validation"]
        ChainExecution["ChainResponse Processing"]
    end
    
    subgraph "Persistence"
        LogToDB["Response.log_to_db()"]
        FragmentStore["ensure_fragment()"]
        ToolStore["ensure_tool()"] 
        SchemaStore["Schema ID Storage"]
    end
    
    CLI --> TemplateLoad
    CLI --> FragmentResolve
    CLI --> AttachmentResolve
    CLI --> SchemaResolve
    
    TemplateLoad --> PromptBuilder
    FragmentResolve --> FragmentCombine
    AttachmentResolve --> PromptBuilder
    SchemaResolve --> SchemaValidate
    
    PromptBuilder --> ToolsWrap
    FragmentCombine --> PromptBuilder
    SchemaValidate --> PromptBuilder
    ToolsWrap --> PromptBuilder
    
    PromptBuilder --> ModelPrompt
    ModelPrompt --> StreamingResponse
    StreamingResponse --> ToolCallExtract
    
    ToolCallExtract --> ToolExecution
    ToolExecution --> ChainExecution
    SchemaValidate --> SchemaExtraction
    
    ChainExecution --> LogToDB
    SchemaExtraction --> LogToDB
    LogToDB --> FragmentStore
    LogToDB --> ToolStore
    LogToDB --> SchemaStore
    
    style PromptBuilder fill:#e1f5fe
    style ToolExecution fill:#fff3e0
    style LogToDB fill:#f3e5f5
```

Sources: [llm/cli.py:533-924](), [llm/models.py:324-379](), [llm/models.py:1029-1126](), [llm/models.py:809-999]()

## Tool System and Function Calling
Models can execute external functions provided via `--functions` or registered plugins using `--tool/-T` [usage.md:125-164](). The system supports execution chaining, interactive approval (`--tools-approve`), debugging (`--tools-debug`), and `Toolbox` classes [llm/models.py:125-167]().

For details, see [Tool System and Function Calling](#5.1).

Sources: [llm/models.py:125-167](), [llm/cli.py:374-444]()

## Template System
Prompts, system instructions, tools, and options can be bundled into reusable YAML-based templates using `--save` [usage.md:111-120](). Templates support variable interpolation, parameter defaults, and loading from files, URLs, or plugins [llm/models.py:188-286]().

For details, see [Template System](#5.2).

Sources: [llm/models.py:188-286](), [llm/cli.py:207-247]()

## Schema System and Structured Output
The `--schema` option enforces structured JSON responses matching specified schemas, Pydantic models, or concise schema DSL strings [llm/utils.py:275-311](). The system also supports array outputs via `--schema-multi` and validates responses against schemas before logging.

For details, see [Schema System and Structured Output](#5.3).

Sources: [llm/utils.py:275-311](), [llm/models.py:324-379]()

## Fragments and Attachments
Content fragments (`-f`, `--sf`) allow modular text reuse with content-addressed hashing and aliasing [llm/utils.py:25-36](). Multi-modal attachments (`-a`) allow passing images, audio, PDFs, and binary streams into supported model prompts [usage.md:68-86]().

For details, see [Fragments and Attachments](#5.4).

Sources: [llm/utils.py:25-36](), [llm/models.py:53-122](), [llm/cli.py:97-166]()

---

