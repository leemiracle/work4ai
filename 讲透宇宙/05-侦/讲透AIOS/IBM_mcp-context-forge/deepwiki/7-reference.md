<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 7 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/manage/api-usage.md](docs/docs/manage/api-usage.md)
- [mcpgateway/common/query_params.py](mcpgateway/common/query_params.py)
- [mcpgateway/routers/search.py](mcpgateway/routers/search.py)
- [tests/live_gateway/e2e/test_product_terminology_aliases.py](tests/live_gateway/e2e/test_product_terminology_aliases.py)
- [tests/unit/mcpgateway/routers/test_search_router.py](tests/unit/mcpgateway/routers/test_search_router.py)

</details>



This parent reference page provides high-level architectural and API summaries for the ContextForge AI Gateway, serving as the entry point to detailed technical child documentation. It covers the REST and MCP protocol surfaces, configuration structures, core database schemas, and common troubleshooting patterns.

- For complete endpoint specifications, see [API Reference](#7.1).
- For environment variables and deployment configuration, see [Configuration Reference](#7.2).
- For complete table definitions and migration history, see [Database Schema & Migrations](#7.3).
- For diagnostic guides and error resolution, see [Troubleshooting](#7.4).

---

## 7.1. API Reference

ContextForge exposes a rich set of REST APIs, unified search capabilities, and Model Context Protocol (MCP) endpoints. Endpoints handle entity management, authentication, and protocol bridging. For example, unified cross-entity search is exposed at `GET /v1/search` without requiring the admin dashboard gate [mcpgateway/routers/search.py:6-18](). 

The API supports product-terminology aliases for backward compatibility and flexibility; for instance, requests accept both `gateway_id` and `mcp_server_id` interchangeably across list filters and payloads [docs/docs/manage/api-usage.md:30-46](), [tests/live_gateway/e2e/test_product_terminology_aliases.py:6-11]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Search["Unified Search API"]
        NS_MCP["MCP Protocol Gateway"]
        NS_Admin["Admin & Management API"]
    end

    subgraph "CodeEntitySpace"
        CE_Search["mcpgateway/routers/search.py:unified_search"]
        CE_MCP["mcpgateway/main.py:SessionManagerWrapper"]
        CE_Admin["mcpgateway/admin.py:admin_router"]
    end

    NS_Search --> CE_Search
    NS_MCP --> CE_MCP
    NS_Admin --> CE_Admin
```
*Figure 7.1: Bridging Natural Language API capabilities to code entities.*

Sources: [docs/docs/manage/api-usage.md:30-46](), [mcpgateway/routers/search.py:6-18](), [tests/live_gateway/e2e/test_product_terminology_aliases.py:6-11]()

For full request/response schemas, parameter validations, pagination methods, and authentication requirements, see [API Reference](#7.1).

---

## 7.2. Configuration Reference

Configuration is managed via Pydantic `BaseSettings`, allowing parameters to be supplied via environment variables or `.env` files. The system validates inputs at startup to ensure fail-fast security and correct operational bindings. 

Categories include core server settings, security keys (`JWT_SECRET_KEY`), SSRF protection controls, pagination limits, and feature flags like metrics enablement.

For an alphabetical listing of all environment variables, their types, default values, and usage examples, see [Configuration Reference](#7.2).

Sources: [mcpgateway/common/query_params.py:20-22]()

---

## 7.3. Database Schema & Migrations

The data layer is built using SQLAlchemy ORM models mapped to relational tables. Core entities include gateways, tools, servers, resources, prompts, agents, teams, and users [docs/docs/manage/api-usage.md:34-39](). Schema evolution is managed via Alembic migrations supporting structured table creation and referential integrity.

```mermaid
erDiagram
    subgraph NaturalLanguageSpace
        NL_Server["Virtual Server Entity"]
        NL_Gateway["MCP Gateway Entity"]
        NL_Tool["Federated Tool Entity"]
    end

    subgraph CodeEntitySpace
        CE_Server["mcpgateway/db.py:DbServer"]
        CE_Gateway["mcpgateway/db.py:DbGateway"]
        CE_Tool["mcpgateway/db.py:DbTool"]
    end

    NL_Server --> CE_Server
    NL_Gateway --> CE_Gateway
    NL_Tool --> CE_Tool

    CE_Server ||--o{ CE_Tool : "associations"
    CE_Gateway ||--o{ CE_Tool : "federates"
```
*Figure 7.2: Bridging domain database concepts to SQLAlchemy ORM models.*

Sources: [docs/docs/manage/api-usage.md:34-39]()

For complete table definitions, foreign key relationships, index structures, and migration history, see [Database Schema & Migrations](#7.3).

---

## 7.4. Troubleshooting

Operational issues—such as upstream connection failures, JWT token expiration, RBAC permission denials (e.g., missing `tools.read` permissions on completion endpoints), or database migration locks—can be diagnosed using structured logging, health probes (`/health`, `/ready`), and audit metrics [docs/docs/manage/api-usage.md:5-20]().

For common failure modes, debugging techniques, performance tuning steps, and step-by-step diagnostic workflows, see [Troubleshooting](#7.4).

Sources: [docs/docs/manage/api-usage.md:5-20]()

---

