<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · page 5 Open API and External Integrations · fetched 2026-11-19 -->

# Open API and External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/filelib-retrieve.md](docs/api/filelib-retrieve.md)
- [docs/api/知识库接口文档.md](docs/api/知识库接口文档.md)
- [features/v2.6.0/030-knowledge-resource-unified-api/spec.md](features/v2.6.0/030-knowledge-resource-unified-api/spec.md)
- [features/v2.6.0/030-knowledge-resource-unified-api/tasks.md](features/v2.6.0/030-knowledge-resource-unified-api/tasks.md)
- [features/v3.0.0-beta1/000-openapi-auth-discovery/discovery.md](features/v3.0.0-beta1/000-openapi-auth-discovery/discovery.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/error-status-review.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/error-status-review.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/openapi-auth-identity-requirement-guide.html](features/v3.0.0-beta1/053-openapi-auth-and-identity/openapi-auth-identity-requirement-guide.html)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-049-spec.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-049-spec.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-050-spec.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-050-spec.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-058-spec.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-058-spec.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/spec.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/spec.md)
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/v2-v3-publication-audit.md](features/v3.0.0-beta1/053-openapi-auth-and-identity/v2-v3-publication-audit.md)
- [features/v3.0.0-beta1/066-pat-data-scope-and-ai-access/spec.md](features/v3.0.0-beta1/066-pat-data-scope-and-ai-access/spec.md)
- [src/backend/bisheng/knowledge/rag/knowledge_chunks_pipeline.py](src/backend/bisheng/knowledge/rag/knowledge_chunks_pipeline.py)
- [src/backend/bisheng/open_endpoints/api/dependencies.py](src/backend/bisheng/open_endpoints/api/dependencies.py)
- [src/backend/bisheng/open_endpoints/api/endpoints/filelib.py](src/backend/bisheng/open_endpoints/api/endpoints/filelib.py)
- [src/backend/bisheng/open_endpoints/domain/schemas/filelib.py](src/backend/bisheng/open_endpoints/domain/schemas/filelib.py)
- [src/backend/bisheng/open_endpoints/domain/utils.py](src/backend/bisheng/open_endpoints/domain/utils.py)
- [src/backend/test/e2e/test_e2e_knowledge_resource_unified.py](src/backend/test/e2e/test_e2e_knowledge_resource_unified.py)
- [src/backend/test/knowledge/test_knowledge_space_chat_service_retrieve.py](src/backend/test/knowledge/test_knowledge_space_chat_service_retrieve.py)
- [src/backend/test/knowledge/test_v2_filelib_unified.py](src/backend/test/knowledge/test_v2_filelib_unified.py)
- [src/backend/test/open_api/test_chunks_string_ingest.py](src/backend/test/open_api/test_chunks_string_ingest.py)
- [src/backend/test/open_api/test_file_upload_validation.py](src/backend/test/open_api/test_file_upload_validation.py)
- [src/backend/test/open_api/test_filelib_param_errors.py](src/backend/test/open_api/test_filelib_param_errors.py)
- [src/backend/test/open_api/test_qa_lifecycle.py](src/backend/test/open_api/test_qa_lifecycle.py)

</details>



This page provides a high-level overview of Bisheng's externally facing APIs and integration points. It covers the v2 open endpoints, the authentication mechanisms including OpenAPI keys and Personal Access Tokens (PATs), the task-mode API, and the integration with the DSH desktop application. Detailed information for each topic is provided in dedicated child pages.

## Open API Endpoints

Bisheng exposes a set of v2 API endpoints designed for external consumption, enabling programmatic interaction with core platform functionalities. These endpoints cover areas such as knowledge base management, workflow invocation, assistant completions, and chat interactions. The API design emphasizes clear error contracts and scope-based access control. For instance, the `/filelib` endpoints allow for the creation, retrieval, update, and deletion of knowledge resources, including document and QA libraries, as well as knowledge spaces [src/backend/bisheng/open_endpoints/api/endpoints/filelib.py:58-58]().

The API distinguishes between different types of knowledge resources (e.g., `KnowledgeTypeEnum.NORMAL`, `KnowledgeTypeEnum.QA`, `KnowledgeTypeEnum.SPACE`) and dispatches requests to the appropriate internal services [src/backend/bisheng/open_endpoints/api/endpoints/filelib.py:149-161](). This unified facade simplifies external integration while leveraging Bisheng's internal knowledge management capabilities.

For details, see [Open API Endpoints](#5.1).

Sources:
- [src/backend/bisheng/open_endpoints/api/endpoints/filelib.py]()
- [features/v2.6.0/030-knowledge-resource-unified-api/tasks.md]()
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/spec.md]()
- [src/backend/test/open_api/test_qa_lifecycle.py]()
- [src/backend/bisheng/open_endpoints/domain/schemas/filelib.py]()

## API Authentication, PAT and Service Accounts

Access to Bisheng's v2 OpenAPI is secured through a robust authentication system. This system supports OpenAPI keys (service account keys) and Personal Access Tokens (PATs).

### Authentication Flow
The authentication pipeline for v2 API requests involves several steps:
1.  **Credential Extraction**: The system extracts credentials from the `Authorization` header (e.g., `Bearer bs-sak-...` or `bs-pat-...`). Invalid or missing credentials result in a `401` error [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:123-124]().
2.  **Credential Validation**: The extracted API key or PAT is validated against stored credentials, checking for validity, expiration, and revocation status. This involves cryptographic checks and database lookups for service accounts or user information for PATs [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:125-129]().
3.  **Tenant Context**: The system establishes the tenant context based on the credential [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:130-131]().
4.  **PAT Feature Toggle**: If a PAT is used, system-wide or tenant-specific PAT switches are checked. If disabled, access is denied [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:132-133]().
5.  **Scope Check**: Each API endpoint is annotated with required scopes (e.g., `knowledge:write`). The system verifies that the credential has the necessary permissions [src/backend/bisheng/open_endpoints/api/endpoints/filelib.py:136-136](), [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:134-136]().
6.  **Identity Resolution**: Headers like `X-On-Behalf-Of` or `X-End-User` are parsed to determine the acting identity, supporting "on behalf of" scenarios [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:137-139]().
7.  **Principal Construction**: An `OpenApiPrincipal` and `PermissionActor` are constructed to represent the authenticated entity for subsequent authorization checks [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:140-143]().
8.  **Last Used Update**: The last-used timestamp for the credential is updated [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:144-145]().
9.  **Business Service & Audit**: The request proceeds to the business service, and an audit log entry is created [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md:146-151]().

### API Authentication Flow
```mermaid
graph TD
    A["Client Request (HTTP/WS)"] --> B{{"Authorization: Bearer bs-sak-... / bs-pat-..."}};
    B --> C{"1. Extract Credential"};
    C -- "No Credential / Invalid Format" --> E["HTTP 401 (26001)"];
    C --> D{"2. Validate api_credential"};
    D -- "Invalid / Revoked / Expired" --> E;
    D -- "DB/Redis Error" --> F["HTTP 503 (26030)"];
    D --> G{"3. Set Tenant Context"};
    G --> H{"4. PAT Switch Check"};
    H -- "PAT Disabled" --> I["HTTP 403 (26040)"];
    H --> J{"5. Read @open_api_scope"};
    J -- "No Scope / Missing Permission" --> K["HTTP 500 (26031) / 403 (26003)"];
    J --> L{"6. Parse X-On-Behalf-Of / X-End-User"};
    L -- "Conflict / Invalid / Mismatch" --> M["HTTP 400 (260xx)"];
    L --> N{"7. Construct OpenApiPrincipal & PermissionActor"};
    N --> O{"8. Update Last Used Time"};
    O --> P["Business Service (F048 require_business_action)"];
    P --> Q["Audit Log (open_api.call)"];
    Q --> R["Response / Disconnect"];
```
Sources:
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md]()
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/spec.md]()
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/error-status-review.md]()
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-049-spec.md]()
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/reference/vibe-050-spec.md]()
- [features/v3.0.0-beta1/066-pat-data-scope-and-ai-access/spec.md]()
- [src/backend/bisheng/open_endpoints/api/endpoints/filelib.py]()

### Service Accounts
Service accounts are independent principals used for system-to-system integration. They are distinct from human users and are managed separately. Service accounts can be granted specific permissions to access resources and perform actions within Bisheng.

### Personal Access Tokens (PATs)
PATs are user-specific tokens that allow individual users to generate API keys for their own programmatic access. PATs inherit the permissions of the user who created them, enabling fine-grained control over what external applications can do on behalf of a user. PATs can also have data scope restrictions, limiting access to specific knowledge resources [features/v3.0.0-beta1/066-pat-data-scope-and-ai-access/spec.md:16-18]().

For details, see [API Authentication, PAT and Service Accounts](#5.2).

Sources:
- [features/v3.0.0-beta1/053-openapi-auth-and-identity/design.md]()
- [features/v3.0.0-beta1/066-pat-data-scope-and-ai-access/spec.md]()

## DSH Desktop Model Access

The DSH (Desktop Shell) subsystem facilitates integration with desktop clients, providing access to Bisheng's AI models and tools. This integration typically involves OpenAI-compatible chat and response adapters, allowing desktop applications to leverage Bisheng's LLM capabilities.

The DSH subsystem manages model display, capabilities, tool runtime leases, and licensing, ensuring that desktop clients can securely and effectively interact with the Bisheng platform. This enables scenarios where local applications can utilize Bisheng's advanced AI features, such as chat completions and tool execution, while adhering to platform policies and resource management.

For details, see [DSH Desktop Model Access](#5.3).

---

