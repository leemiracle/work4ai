<!-- source: DeepWiki mcp.deepwiki.com · repo spree/spree · page 7 Agentic and MCP Tooling · fetched 2026-11-17 -->

# Agentic and MCP Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developer/agentic/docs-mcp.mdx](docs/developer/agentic/docs-mcp.mdx)
- [docs/developer/mcp/custom-tools.mdx](docs/developer/mcp/custom-tools.mdx)
- [docs/developer/mcp/overview.mdx](docs/developer/mcp/overview.mdx)
- [docs/developer/mcp/permissions.mdx](docs/developer/mcp/permissions.mdx)
- [docs/developer/mcp/quick-start.mdx](docs/developer/mcp/quick-start.mdx)
- [docs/developer/mcp/tools.mdx](docs/developer/mcp/tools.mdx)
- [docs/plans/6.0-action-actors.md](docs/plans/6.0-action-actors.md)
- [docs/plans/6.0-mcp-server.md](docs/plans/6.0-mcp-server.md)
- [docs/plans/6.0-telemetry-and-update-check.md](docs/plans/6.0-telemetry-and-update-check.md)
- [docs/plans/decisions.md](docs/plans/decisions.md)
- [packages/admin-sdk/src/types/generated/Actor.ts](packages/admin-sdk/src/types/generated/Actor.ts)
- [spree/api/lib/spree/api/agent_workflow_endpoints.rb](spree/api/lib/spree/api/agent_workflow_endpoints.rb)
- [spree/api/lib/spree/api/agent_write_schemas.rb](spree/api/lib/spree/api/agent_write_schemas.rb)
- [spree/api/lib/spree/api/engine.rb](spree/api/lib/spree/api/engine.rb)
- [spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb](spree/api/spec/integration/spree/api/v3/admin/seller_requirement_submissions_spec.rb)
- [spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb](spree/api/spec/integration/spree/api/v3/admin/sellers_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb](spree/api/spec/lib/spree/agent_tools/api_dispatch_spec.rb)
- [spree/api/spec/lib/spree/agent_tools/authorization_spec.rb](spree/api/spec/lib/spree/agent_tools/authorization_spec.rb)
- [spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb](spree/api/spec/tools/spree/agent_tools/workflow_tool_arguments_spec.rb)
- [spree/core/app/tools/spree/agent_tools/create_export.rb](spree/core/app/tools/spree/agent_tools/create_export.rb)
- [spree/core/app/tools/spree/agent_tools/delete_resource.rb](spree/core/app/tools/spree/agent_tools/delete_resource.rb)
- [spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb](spree/core/app/tools/spree/agent_tools/describe_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/describe_reporting.rb](spree/core/app/tools/spree/agent_tools/describe_reporting.rb)
- [spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb](spree/core/app/tools/spree/agent_tools/propose_import_mapping.rb)
- [spree/core/app/tools/spree/agent_tools/query_report.rb](spree/core/app/tools/spree/agent_tools/query_report.rb)
- [spree/core/lib/spree/agent_tools.rb](spree/core/lib/spree/agent_tools.rb)
- [spree/core/lib/spree/agent_tools/api_dispatch.rb](spree/core/lib/spree/agent_tools/api_dispatch.rb)
- [spree/core/lib/spree/agent_tools/context.rb](spree/core/lib/spree/agent_tools/context.rb)
- [spree/core/lib/spree/agent_tools/default_catalog.rb](spree/core/lib/spree/agent_tools/default_catalog.rb)
- [spree/core/lib/spree/agent_tools/workflow_schema.rb](spree/core/lib/spree/agent_tools/workflow_schema.rb)
- [spree/core/lib/spree/agent_tools/workflow_tool.rb](spree/core/lib/spree/agent_tools/workflow_tool.rb)
- [spree/mcp/lib/spree/mcp/server.rb](spree/mcp/lib/spree/mcp/server.rb)
- [spree/mcp/lib/spree/mcp/tool_adapter.rb](spree/mcp/lib/spree/mcp/tool_adapter.rb)
- [spree/mcp/spec/lib/spree/mcp/server_spec.rb](spree/mcp/spec/lib/spree/mcp/server_spec.rb)

</details>



This wiki page provides an overview of Spree Commerce's AI-facing surfaces, including the Admin Model Context Protocol (MCP) server, the core agent tool registry, and agent skills/LLM documentation structures. 

As a PARENT page, this document outlines the high-level architecture and relationships between Spree's agentic layers. For deeper technical specifics, refer to the child pages:
- [MCP Server](#7.1)
- [Agent Tools Registry](#7.2)
- [Agent Skills and Developer Workflows](#7.3)

---

## Overview of AI Integration Surfaces

Spree exposes its commerce domain logic to AI agents and conversational interfaces through standardized protocols and modular registries. Rather than wrapping individual controllers or endpoints manually, Spree maintains a decoupled tool registry in `spree_core` [docs/plans/6.0-mcp-server.md:37-46]() that translates model requests into authenticated workflow executions and API queries [spree/mcp/lib/spree/mcp/server.rb:12-44]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Prompt: Cancel order R1002""]
        B[""Query revenue by channel""]
    end

    subgraph "Protocol Adapter Space"
        C["Spree::Mcp::Server<br/>spree/mcp/lib/spree/mcp/server.rb"]
        D["Spree::Mcp::ToolAdapter<br/>spree/mcp/lib/spree/mcp/tool_adapter.rb"]
    end

    subgraph "Code Entity Space"
        E["Spree::AgentTools::WorkflowTool<br/>spree/core/lib/spree/agent_tools/workflow_tool.rb"]
        F["Spree::AgentTools::QueryReport<br/>spree/core/app/tools/spree/agent_tools/query_report.rb"]
        G["Spree::Orders::Cancel<br/>Workflow Execution"]
        H["Spree::Reporting::Query<br/>Semantic Engine"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> H
```
*Sources: [spree/mcp/lib/spree/mcp/server.rb:12-61](), [spree/mcp/lib/spree/mcp/tool_adapter.rb:12-25](), [spree/core/lib/spree/agent_tools/workflow_tool.rb:14-46](), [spree/core/app/tools/spree/agent_tools/query_report.rb:7-30]() *

---

## 7.1. MCP Server

The `spree_mcp` engine provides a Model Context Protocol server implementation mounted at `POST /api/v3/admin/mcp` [docs/plans/6.0-mcp-server.md:12-16](). It acts as a protocol adapter over Spree's agent tool registry [docs/plans/6.0-mcp-server.md:16-19](), translating JSON-RPC requests into tool executions, resource listings, and secure data reads.

The server handles authentication via standard secret API keys (`X-Spree-API-Key`) and ties execution to specific security scopes and tenant contexts [spree/mcp/spec/lib/spree/mcp/server_spec.rb:8-19](). For comprehensive documentation on endpoint behavior, tool adapters, OAuth/API-key authentication, permissions, and request specs, see the child page:
- For details, see [MCP Server](#7.1)

```mermaid
graph TD
    subgraph "Transport & Request Layer"
        API["POST /api/v3/admin/mcp<br/>spree_mcp Engine"]
    end

    subgraph "Server & Protocol Adaptation"
        Server["Spree::Mcp::Server.for(context)<br/>spree/mcp/lib/spree/mcp/server.rb"]
        Adapter["Spree::Mcp::ToolAdapter.build(tool)<br/>spree/mcp/lib/spree/mcp/tool_adapter.rb"]
    end

    subgraph "Registry & Execution"
        Registry["Spree.admin_agent_tools<br/>spree/core/lib/spree/agent_tools.rb"]
    end

    API --> Server
    Server --> Registry
    Registry --> Adapter
```
*Sources: [spree/mcp/lib/spree/mcp/server.rb:46-61](), [spree/mcp/lib/spree/mcp/tool_adapter.rb:12-25]() *

---

## 7.2. Agent Tools Registry

The agent tool registry (`Spree.admin_agent_tools`) lives inside `spree_core` and maintains the catalog of generic reads, report query tools, and workflow-backed write tools [docs/plans/6.0-mcp-server.md:37-46](). 

Tools inherit from `Spree::AgentTool` and utilize parameter mapping schemas derived directly from backend service signatures and OpenAPI specifications [docs/plans/6.0-mcp-server.md:54-61](). Workflow-backed tools (such as `Spree::AgentTools::WorkflowTool`) automatically leverage existing transactional workflows and CanCanCan authorization rules [spree/core/lib/spree/agent_tools/workflow_tool.rb:14-147](). For complete details on the default tool catalog, workflow exposure, record summaries, and write schemas, see the child page:
- For details, see [Agent Tools Registry](#7.2)

---

## 7.3. Agent Skills and Developer Workflows

Spree embeds specialized development automation assets directly within the repository structure, including `.agents/skills` and `.claude` configurations (commands, hooks, and agents) [docs/developer/agentic/docs-mcp.mdx](). These components automate documentation querying via dedicated MCP servers, support `llms.txt` generation for external LLMs, and provide plan-driven development and worktree management scripts.

For detailed documentation on custom Claude instructions, AGENTS.md/CLAUDE.md generation, and agent-driven engineering workflows, see the child page:
- For details, see [Agent Skills and Developer Workflows](#7.3)

---

