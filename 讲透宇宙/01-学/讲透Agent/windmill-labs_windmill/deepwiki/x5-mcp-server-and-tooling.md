<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page MCP Server and Tooling · fetched 2026-11-13 -->

# MCP Server and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/adapters/frontend/mockBackendApi.test.ts](ai_evals/adapters/frontend/mockBackendApi.test.ts)
- [ai_evals/fixtures/frontend/global/hub/confluence.json](ai_evals/fixtures/frontend/global/hub/confluence.json)
- [ai_evals/fixtures/frontend/global/hub/outreach.json](ai_evals/fixtures/frontend/global/hub/outreach.json)
- [ai_evals/fixtures/frontend/global/hub/servicenow.json](ai_evals/fixtures/frontend/global/hub/servicenow.json)
- [backend/.sqlx/query-2da4b7cf1549494945c9761885dfd18ae25e0ee4810f1c9638e4400ab0c914a7.json](backend/.sqlx/query-2da4b7cf1549494945c9761885dfd18ae25e0ee4810f1c9638e4400ab0c914a7.json)
- [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py](backend/generate_mcp_endpoints_tools/generate_mcp_tools.py)
- [backend/tests/fixtures/mcp_resource_authz.sql](backend/tests/fixtures/mcp_resource_authz.sql)
- [backend/tests/mcp_header_var_refs.rs](backend/tests/mcp_header_var_refs.rs)
- [backend/tests/mcp_resource_authz.rs](backend/tests/mcp_resource_authz.rs)
- [backend/windmill-ai/src/utils.rs](backend/windmill-ai/src/utils.rs)
- [backend/windmill-api-embeddings/src/lib.rs](backend/windmill-api-embeddings/src/lib.rs)
- [backend/windmill-api-integration-tests/tests/mcp_protocol_versions.rs](backend/windmill-api-integration-tests/tests/mcp_protocol_versions.rs)
- [backend/windmill-api-integration-tests/tests/resources.rs](backend/windmill-api-integration-tests/tests/resources.rs)
- [backend/windmill-api/src/integration.rs](backend/windmill-api/src/integration.rs)
- [backend/windmill-api/src/mcp/auto_generated_endpoints.rs](backend/windmill-api/src/mcp/auto_generated_endpoints.rs)
- [backend/windmill-api/src/mcp/core.rs](backend/windmill-api/src/mcp/core.rs)
- [backend/windmill-api/src/mcp/utils.rs](backend/windmill-api/src/mcp/utils.rs)
- [backend/windmill-api/src/mcp_tools.rs](backend/windmill-api/src/mcp_tools.rs)
- [backend/windmill-common/src/ssrf.rs](backend/windmill-common/src/ssrf.rs)
- [backend/windmill-mcp/Cargo.toml](backend/windmill-mcp/Cargo.toml)
- [backend/windmill-mcp/src/client/mod.rs](backend/windmill-mcp/src/client/mod.rs)
- [backend/windmill-mcp/src/client/redacting.rs](backend/windmill-mcp/src/client/redacting.rs)
- [backend/windmill-mcp/src/client_registration.rs](backend/windmill-mcp/src/client_registration.rs)
- [backend/windmill-mcp/src/common/mod.rs](backend/windmill-mcp/src/common/mod.rs)
- [backend/windmill-mcp/src/common/schema.rs](backend/windmill-mcp/src/common/schema.rs)
- [backend/windmill-mcp/src/common/transform.rs](backend/windmill-mcp/src/common/transform.rs)
- [backend/windmill-mcp/src/common/types.rs](backend/windmill-mcp/src/common/types.rs)
- [backend/windmill-mcp/src/lib.rs](backend/windmill-mcp/src/lib.rs)
- [backend/windmill-mcp/src/server/backend.rs](backend/windmill-mcp/src/server/backend.rs)
- [backend/windmill-mcp/src/server/endpoints.rs](backend/windmill-mcp/src/server/endpoints.rs)
- [backend/windmill-mcp/src/server/mod.rs](backend/windmill-mcp/src/server/mod.rs)
- [backend/windmill-mcp/src/server/runner.rs](backend/windmill-mcp/src/server/runner.rs)
- [backend/windmill-mcp/src/server/tools.rs](backend/windmill-mcp/src/server/tools.rs)
- [backend/windmill-store/src/resources.rs](backend/windmill-store/src/resources.rs)
- [backend/windmill-store/src/variables.rs](backend/windmill-store/src/variables.rs)
- [backend/windmill-worker/src/ai/utils.rs](backend/windmill-worker/src/ai/utils.rs)
- [frontend/src/lib/mcpEndpointTools.ts](frontend/src/lib/mcpEndpointTools.ts)

</details>



This wiki page documents the Model Context Protocol (MCP) subsystem within Windmill, implemented primarily via the `windmill-mcp` crate, the backend integration in `windmill-api`, and client-side tooling. It covers the server runner architecture, backend trait implementations, auto-generated OpenAPI endpoint tools, external MCP client connections with SSRF protections, and schema transformation pipelines.

---

## 1. Core Server Architecture and `WindmillBackend`

The Windmill MCP server is architected around a generic `Runner` struct defined in `backend/windmill-mcp/src/server/runner.rs` [backend/windmill-mcp/src/server/runner.rs:93-96] that implements the Model Context Protocol `ServerHandler` trait from the `rmcp` library [backend/windmill-mcp/src/server/runner.rs:22,93]. Rather than coupling protocol handling directly to storage, `Runner` delegates operations to a concrete implementation of the `McpBackend` trait.

The concrete platform implementation is `WindmillBackend`, defined in `backend/windmill-api/src/mcp/core.rs` [backend/windmill-api/src/mcp/core.rs:57-64]. `WindmillBackend` bridges MCP requests to Windmill's PostgreSQL database (`DB`), user database (`UserDB`), and authorization caches (`AuthCache`).

```rust
pub struct WindmillBackend {
    pub db: DB,
    pub user_db: UserDB,
    pub base_internal_url: String,
    pub auth_cache: Arc<AuthCache>,
}
```
*Cited from: [backend/windmill-api/src/mcp/core.rs:57-64]()*

`WindmillBackend` implements methods for listing scripts, flows, resource types, and fetching item schemas, leveraging helper database queries located in `backend/windmill-api/src/mcp/utils.rs` [backend/windmill-api/src/mcp/core.rs:77-212, backend/windmill-api/src/mcp/utils.rs:75-172].

### Request Context and Authentication Extraction
When incoming HTTP requests hit the MCP transport layer, `Runner::extract_context` pulls authorization tokens, workspace identifiers, and request headers from the Axum/Hyper extensions (`http::request::Parts`) [backend/windmill-mcp/src/server/runner.rs:131-164]. It validates that the token possesses the required MCP scope (`has_mcp_scope`) before dispatching requests [backend/windmill-mcp/src/server/runner.rs:145-151].

Sources: [backend/windmill-api/src/mcp/core.rs:57-75](), [backend/windmill-mcp/src/server/runner.rs:93-164](), [backend/windmill-api/src/mcp/utils.rs:75-172]()

---

## 2. Auto-Generated MCP Endpoint Tools and Pipeline

Windmill automatically exposes selected REST API endpoints as MCP tools by inspecting the OpenAPI specification. This process is driven by the Python script `backend/generate_mcp_endpoints_tools/generate_mcp_tools.py` [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:1-7].

The generation script parses the OpenAPI YAML file, filters for endpoints annotated with `x-mcp-tool: true`, and extracts path parameters, query parameters, and request body schemas (`extract_separate_schemas`) [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:4-114]. It outputs two artifacts:
1. **Rust Code**: `backend/windmill-api/src/mcp/auto_generated_endpoints.rs`, providing a static array of `EndpointTool` instances via `all_tools()` [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:7-8].
2. **TypeScript Code**: `frontend/src/lib/mcpEndpointTools.ts`, exporting `mcpEndpointTools: EndpointTool[]` for frontend AI and copilot components [frontend/src/lib/mcpEndpointTools.ts:1-17].

### Example Endpoint Tool Definition
```rust
EndpointTool {
    name: Cow::Borrowed("searchDocs"),
    description: Cow::Borrowed("Full-text search across the entire Windmill documentation..."),
    instructions: Cow::Borrowed(""),
    path: Cow::Borrowed("/docs/search"),
    method: Cow::Borrowed("GET"),
    path_params_schema: None,
    query_params_schema: Some(serde_json::json!({
        "type": "object",
        "properties": {
            "query": { "type": "string", "description": "Keywords to search for..." }
        },
        "required": ["query"]
    })),
    body_schema: None,
    query_field_renames: None,
    body_field_renames: None,
}
```
*Cited from: [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:9-31]*

Sources: [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:1-158](), [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:7-31](), [frontend/src/lib/mcpEndpointTools.ts:4-40]()

---

## 3. External MCP Client and SSRF Security

In addition to serving MCP connections, Windmill includes an MCP client (`McpClient` in `backend/windmill-mcp/src/client/mod.rs`) that allows AI agents and workflows to connect to external MCP servers [backend/windmill-mcp/src/client/mod.rs:29-34].

### Client Initialization & SSRF Guardrails
When instantiating `McpClient::from_resource`, Windmill enforces strict Server-Side Request Forgery (SSRF) protections before opening a connection:
1. **URL Validation**: The target URL (`resource.url`) is validated using `windmill_common::ssrf::validate_mcp_server_url` [backend/windmill-mcp/src/client/mod.rs:48-55].
2. **DNS Pinning**: Resolved socket addresses are pinned onto the reqwest client builder (`client_builder.resolve_to_addrs`) to prevent DNS rebinding attacks between check time and connection time [backend/windmill-mcp/src/client/mod.rs:90-96].
3. **Redirect Disabling**: HTTP redirects are explicitly disallowed (`redirect(reqwest::redirect::Policy::none())`) to ensure requests do not follow redirects into private internal endpoints [backend/windmill-mcp/src/client/mod.rs:82-89].
4. **Header Injection**: Optional authorization tokens and custom headers are attached safely while redacting secrets from logs [backend/windmill-mcp/src/client/mod.rs:58-80].

Sources: [backend/windmill-mcp/src/client/mod.rs:29-127](), [backend/windmill-common/src/ssrf.rs:149-152]()

---

## 4. Schema Transformations and Tool Mapping

To ensure AI models and external agents can consume Windmill scripts and flows effectively, `windmill-mcp` performs several schema transformations:
* **Property Key Transforms**: `transform_property_keys` normalizes schema attributes across different provider formats [backend/windmill-api/src/mcp/core.rs:11].
* **Resource Schema Enrichment**: `enrich_resource_schemas` injects valid resource definitions into tool parameter requirements [backend/windmill-api/src/mcp/core.rs:10].
* **Array Schema Fixes**: `McpClient::fix_array_schemas` ensures that all array types include the required `items` property expected by strict OpenAI-compatible schema validators [backend/windmill-mcp/src/client/mod.rs:165-170].

Sources: [backend/windmill-api/src/mcp/core.rs:10-11](), [backend/windmill-mcp/src/client/mod.rs:165-170]()

---

## 5. System Data Flow and Code Entity Mapping

The following diagrams bridge natural language concepts to concrete code entities within the Windmill repository.

### Diagram: MCP Server Request Routing & Execution Flow
```mermaid
graph TD
    Client["Client / AI Agent"] -->|"HTTP / SSE Request"| AxumRouter["Axum Router /w/{workspace}/mcp"]
    AxumRouter -->|"Extracts Parts & Auth"| RunnerExtract["Runner::extract_context<br/>backend/windmill-mcp/src/server/runner.rs"]
    RunnerExtract -->|"Validates Scopes"| McpRunner["Runner<B: McpBackend><br/>backend/windmill-mcp/src/server/runner.rs"]
    McpRunner -->|"Delegates Call"| BackendImpl["WindmillBackend<br/>backend/windmill-api/src/mcp/core.rs"]
    BackendImpl -->|"Query DB / Schema"| DBUtils["get_item_schema / get_resources<br/>backend/windmill-api/src/mcp/utils.rs"]
    DBUtils -->|"PostgreSQL Query"| PostgresDB[(PostgreSQL DB)]
```
*Sources: [backend/windmill-mcp/src/server/runner.rs:93-164](), [backend/windmill-api/src/mcp/core.rs:57-194](), [backend/windmill-api/src/mcp/utils.rs:75-172()*

### Diagram: Auto-Generation and Client SSRF Pipeline
```mermaid
graph TD
    OpenApiYaml["OpenAPI Spec YAML"] -->|"Parsed & Filtered"| PyScript["generate_mcp_tools.py<br/>backend/generate_mcp_endpoints_tools/generate_mcp_tools.py"]
    PyScript -->|"Generates Rust"| RustOutput["auto_generated_endpoints.rs<br/>backend/windmill-api/src/mcp/auto_generated_endpoints.rs"]
    PyScript -->|"Generates TS"| TSOutput["mcpEndpointTools.ts<br/>frontend/src/lib/mcpEndpointTools.ts"]
    
    ExternalMCP["External MCP Resource"] -->|"URL & Headers"| McpClientInit["McpClient::from_resource<br/>backend/windmill-mcp/src/client/mod.rs"]
    McpClientInit -->|"SSRF Validation"| SsrfCheck["validate_mcp_server_url<br/>backend/windmill-common/src/ssrf.rs"]
    SsrfCheck -->|"DNS Pinned Client"| ConnectedService["RunningService<RoleClient><br/>backend/windmill-mcp/src/client/mod.rs"]
```
*Sources: [backend/generate_mcp_endpoints_tools/generate_mcp_tools.py:1-158](), [backend/windmill-api/src/mcp/auto_generated_endpoints.rs:7-31](), [frontend/src/lib/mcpEndpointTools.ts:1-40](), [backend/windmill-mcp/src/client/mod.rs:29-127](), [backend/windmill-common/src/ssrf.rs:149-152()*

---

