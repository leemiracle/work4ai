<!-- source: DeepWiki mcp.deepwiki.com · repo czlonkowski/n8n-mcp · page 4 MCP Tools Reference · fetched 2026-11-19 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/mcp/handlers-n8n-manager.d.ts.map](dist/mcp/handlers-n8n-manager.d.ts.map)
- [dist/mcp/handlers-n8n-manager.js](dist/mcp/handlers-n8n-manager.js)
- [dist/mcp/handlers-n8n-manager.js.map](dist/mcp/handlers-n8n-manager.js.map)
- [dist/mcp/server.d.ts](dist/mcp/server.d.ts)
- [dist/mcp/server.d.ts.map](dist/mcp/server.d.ts.map)
- [dist/mcp/server.js](dist/mcp/server.js)
- [dist/mcp/server.js.map](dist/mcp/server.js.map)
- [dist/mcp/tools-n8n-manager.js](dist/mcp/tools-n8n-manager.js)
- [dist/mcp/tools-n8n-manager.js.map](dist/mcp/tools-n8n-manager.js.map)
- [src/mcp/handlers-n8n-manager.ts](src/mcp/handlers-n8n-manager.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tools-n8n-manager.ts](src/mcp/tools-n8n-manager.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [tests/unit/mcp/additional-tools.test.ts](tests/unit/mcp/additional-tools.test.ts)
- [tests/unit/mcp/handlers-n8n-manager.test.ts](tests/unit/mcp/handlers-n8n-manager.test.ts)
- [tests/unit/mcp/parameter-validation.test.ts](tests/unit/mcp/parameter-validation.test.ts)
- [tests/unit/mcp/tools.test.ts](tests/unit/mcp/tools.test.ts)

</details>



This page provides a comprehensive reference for the 36 MCP (Model Context Protocol) tools available in the n8n-mcp system. The system exposes 23 documentation tools and 13 management tools, providing AI assistants with structured access to n8n's knowledge base of 1,236 nodes (812 core + 424 community).

The n8n-mcp server bridges user natural language instructions to technical entities within n8n, facilitating AI-assisted documentation queries, workflow management, validation, and template discovery. For architectural details, see [Architecture](#5). For deployment instructions, see [Quick Start](#2).

---

## Tool System Architecture

The MCP tools are managed by the `N8NDocumentationMCPServer` class, which acts as the execution hub. It routes requests to specific tool implementations, ensuring parameter validation, caching, database access, and interaction with the n8n API where applicable.

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        MCP_SERVER["N8NDocumentationMCPServer"]
        EXECUTE_TOOL["executeTool()"]
        LIST_TOOLS["ListToolsRequestSchema"]
    end

    subgraph "Tool Definitions"
        DOC_TOOLS["n8nDocumentationToolsFinal (23 docs tools)"]
        MGMT_TOOLS["n8nManagementTools (13 mgmt tools)"]
        FRIENDLY_WRAPPER["makeToolsN8nFriendly()"]
    end

    subgraph "Logic Providers"
        NODE_REPO["NodeRepository"]
        TEMPLATE_SERVICE["TemplateService"]
        WORKFLOW_VALIDATOR["WorkflowValidator"]
        N8N_HANDLERS["handlers-n8n-manager"]
        DIFF_ENGINE["handleUpdatePartialWorkflow()"]
    end

    subgraph "Data Layer"
        SQLITE["SQLite (nodes.db)"]
        N8N_API["n8n Public API"]
    end

    MCP_SERVER --> EXECUTE_TOOL
    LIST_TOOLS --> DOC_TOOLS
    LIST_TOOLS --> MGMT_TOOLS

    EXECUTE_TOOL --> NODE_REPO
    EXECUTE_TOOL --> TEMPLATE_SERVICE
    EXECUTE_TOOL --> WORKFLOW_VALIDATOR
    EXECUTE_TOOL --> N8N_HANDLERS
    EXECUTE_TOOL --> DIFF_ENGINE

    NODE_REPO --> SQLITE
    TEMPLATE_SERVICE --> SQLITE
    N8N_HANDLERS --> N8N_API
    DIFF_ENGINE --> N8N_API
```

Sources: [src/mcp/server.ts:170-220](), [src/mcp/tools.ts:3-160](), [src/mcp/tools-n8n-manager.ts:1-250]()

---

## Tool Categories

### 4.1 Documentation Tools

These 7 core tools enable AI agents to query the extensive knowledge base of 1,236 nodes (n8n core + community). They operate independently of the n8n API key and include:

- `search_nodes`: Full-text search with FTS5 to find nodes by keyword, category, or capabilities.
- `get_node`: Retrieve node documentation at varying levels of detail (`minimal`, `standard`, `full`).
- `tools_documentation`: Self-documenting help system for the MCP server’s own toolset.

For a thorough guide, see [Documentation Tools](#4.1).

Sources: [src/mcp/tools.ts:35-137](), [src/mcp/tools-documentation.ts:68-154]()

---

### 4.2 Template Tools

These tools provide access to n8n’s large library of 2,709 prebuilt workflow templates:

- `search_templates`: Supports multiple search modes:
  - `keyword`: textual template content.
  - `by_nodes`: templates containing specific nodes.
  - `by_task`: task-centric searches.
  - `by_metadata`: filtering by tags, authors, or categories.
- `get_template`: Retrieves sanitized workflow JSON suitable for deployment.

For details, see [Template Tools](#4.2).

Sources: [src/templates/template-service.ts:15-28](), [src/mcp/tools.ts:210-250]()

---

### 4.3 Validation Tools

Validation ensures AI-generated node and workflow configurations conform to n8n runtime rules:

- `validate_node`: Schema-based validation with 4 profiles (`strict`, `runtime`, `ai-friendly`, `minimal`).
- `validate_workflow`: Comprehensive workflow validation including node connections and expression correctness.

These tools leverage multi-level validators and cater for different use cases including AI assistance and runtime checks.

For usage and profiles, see [Validation Tools](#4.3).

Sources: [src/services/enhanced-config-validator.ts:24-35](), [src/mcp/tools.ts:139-200]()

---

### 4.4 Workflow Management Tools

This set of 13 tools allows full lifecycle management of workflows on a connected n8n instance. Requires `N8N_API_URL` and `N8N_API_KEY` environment variables or instance context configuration.

**Main categories:**

- **CRUD Operations:**  
  `n8n_create_workflow`, `n8n_get_workflow`, `n8n_update_full_workflow`, `n8n_delete_workflow`

- **Incremental Updates:**   
  `n8n_update_partial_workflow` — supports array diffs for granular control.

- **Auxiliary Management:**  
  `n8n_autofix_workflow` (automatic problem fixes), `n8n_audit_instance` (security posture scan), `n8n_manage_credentials` (credentials CRUD and schema)

- **Execution and Testing:**  
  Supports execution retrieval, deletion, testing workflows, and triggering webhook executions.

For complete method descriptions and schema, see [Workflow Management Tools](#4.4).

Sources: [src/mcp/tools-n8n-manager.ts:10-350](), [src/mcp/handlers-n8n-manager.ts:10-320]()

---

### 4.5 Tool Documentation System

A subsystem focused on AI-assisted tool documentation generation and delivery:

- Supports generation of in-depth contextual documentation for 537 community nodes.
- Provides "essentials" and "full" documentation modes.
- Integrated with local LLMs for offline AI enrichment.
- Documentation is accessible via the `tools_documentation` tool and aids agents in generating informed responses.

For architecture and usage, see [Tool Documentation System](#4.5).

Sources: [src/mcp/tools-documentation.ts:3-66](), [src/mcp/tool-docs/index.ts:33-72]()

---

## Bridging Natural Language to Code Entity Space

This diagram demonstrates how user natural language intents map into specific MCP tools and the underlying code implementations that fulfill them. It emphasizes identifiers found in code (classes, functions, routes, files) to facilitate code exploration and debugging.

```mermaid
graph LR
    subgraph "Natural Language Space (User Intent)"
        U1["'Find Slack nodes'"]
        U2["'Fix webhook errors'"]
        U3["'Audit instance for security'"]
    end

    subgraph "MCP Tool Layer (Protocol)"
        T1["search_nodes"]
        T2["n8n_update_partial_workflow"]
        T3["n8n_audit_instance"]
    end

    subgraph "Code Entity Space (Implementation)"
        CE1["NodeRepository.searchNodesFTS()"]
        CE2["handleUpdatePartialWorkflow()"]
        CE3["handleAuditInstance()"]
        SVC1["CredentialScanner.scanWorkflows()"]
    end

    U1 --> T1
    U2 --> T2
    U3 --> T3

    T1 --> CE1
    T2 --> CE2
    T3 --> CE3
    CE3 --> SVC1
```

Sources: [src/mcp/server.ts:31-33](), [src/database/node-repository.ts:89-100](), [src/services/credential-scanner.ts:1-15]()

---

## Parameter Validation

The MCP server implements strict input parameter validation to ensure clients send valid requests and prevent erroneous or insecure calls.

| Validation Type       | Code Entity                 | Behavior                                                   |
|-----------------------|-----------------------------|------------------------------------------------------------|
| **JSON-RPC Schema**   | `CallToolRequestSchema`      | Validates protocol and JSON-RPC request syntax.            |
| **Required Parameters** | `N8NDocumentationMCPServer.validateToolParams()` | Throws error if required parameters like `nodeType` or `config` are missing. |
| **Empty String Check** | `validateToolParams()`       | Rejects empty string values for fields like `query` to avoid invalid indexing (Issue #275). |

This ensures robustness and predictable service behavior.

Sources: [src/mcp/server.ts:4-9](), [tests/unit/mcp/parameter-validation.test.ts:35-83]()

---

# Navigating Further

This page provides a high-level summary and architectural overview of all 36 MCP tools. For detailed parameter descriptions, response formats, and example use cases, please consult the dedicated child pages:

- [Documentation Tools](#4.1)  
- [Template Tools](#4.2)  
- [Validation Tools](#4.3)  
- [Workflow Management Tools](#4.4)  
- [Tool Documentation System](#4.5)  

Each category page dives deep into the individual tools, their schemas, and interactions.

---

Sources:  
[src/mcp/server.ts](),  
[src/mcp/tools.ts](),  
[src/mcp/tools-n8n-manager.ts](),  
[src/mcp/handlers-n8n-manager.ts](),  
[src/mcp/tools-documentation.ts](),  
[src/templates/template-service.ts](),  
[src/database/node-repository.ts](),  
[tests/unit/mcp/parameter-validation.test.ts]()

---

