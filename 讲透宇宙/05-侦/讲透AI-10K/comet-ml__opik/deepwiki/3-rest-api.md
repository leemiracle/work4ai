<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 3 REST API · fetched 2026-11-19 -->

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-documentation/documentation/fern/openapi/opik.yaml](apps/opik-documentation/documentation/fern/openapi/opik.yaml)
- [sdks/code_generation/fern/openapi/openapi.yaml](sdks/code_generation/fern/openapi/openapi.yaml)
- [sdks/python/src/opik/rest_api/__init__.py](sdks/python/src/opik/rest_api/__init__.py)
- [sdks/python/src/opik/rest_api/client.py](sdks/python/src/opik/rest_api/client.py)
- [sdks/python/src/opik/rest_api/datasets/client.py](sdks/python/src/opik/rest_api/datasets/client.py)
- [sdks/python/src/opik/rest_api/datasets/raw_client.py](sdks/python/src/opik/rest_api/datasets/raw_client.py)
- [sdks/python/src/opik/rest_api/spans/client.py](sdks/python/src/opik/rest_api/spans/client.py)
- [sdks/python/src/opik/rest_api/spans/raw_client.py](sdks/python/src/opik/rest_api/spans/raw_client.py)
- [sdks/python/src/opik/rest_api/traces/client.py](sdks/python/src/opik/rest_api/traces/client.py)
- [sdks/python/src/opik/rest_api/traces/raw_client.py](sdks/python/src/opik/rest_api/traces/raw_client.py)
- [sdks/python/src/opik/rest_api/types/__init__.py](sdks/python/src/opik/rest_api/types/__init__.py)
- [sdks/python/src/opik/rest_api/types/service_toggles_config.py](sdks/python/src/opik/rest_api/types/service_toggles_config.py)
- [sdks/typescript/src/opik/rest_api/Client.ts](sdks/typescript/src/opik/rest_api/Client.ts)
- [sdks/typescript/src/opik/rest_api/api/resources/datasets/client/Client.ts](sdks/typescript/src/opik/rest_api/api/resources/datasets/client/Client.ts)
- [sdks/typescript/src/opik/rest_api/api/resources/datasets/client/requests/GetDatasetVersionByHashRequest.ts](sdks/typescript/src/opik/rest_api/api/resources/datasets/client/requests/GetDatasetVersionByHashRequest.ts)
- [sdks/typescript/src/opik/rest_api/api/resources/datasets/client/requests/index.ts](sdks/typescript/src/opik/rest_api/api/resources/datasets/client/requests/index.ts)
- [sdks/typescript/src/opik/rest_api/api/resources/index.ts](sdks/typescript/src/opik/rest_api/api/resources/index.ts)
- [sdks/typescript/src/opik/rest_api/api/resources/spans/client/Client.ts](sdks/typescript/src/opik/rest_api/api/resources/spans/client/Client.ts)
- [sdks/typescript/src/opik/rest_api/api/resources/traces/client/Client.ts](sdks/typescript/src/opik/rest_api/api/resources/traces/client/Client.ts)
- [sdks/typescript/src/opik/rest_api/api/types/ServiceTogglesConfig.ts](sdks/typescript/src/opik/rest_api/api/types/ServiceTogglesConfig.ts)
- [sdks/typescript/src/opik/rest_api/api/types/index.ts](sdks/typescript/src/opik/rest_api/api/types/index.ts)
- [sdks/typescript/src/opik/rest_api/serialization/resources/index.ts](sdks/typescript/src/opik/rest_api/serialization/resources/index.ts)
- [sdks/typescript/src/opik/rest_api/serialization/types/ServiceTogglesConfig.ts](sdks/typescript/src/opik/rest_api/serialization/types/ServiceTogglesConfig.ts)
- [sdks/typescript/src/opik/rest_api/serialization/types/index.ts](sdks/typescript/src/opik/rest_api/serialization/types/index.ts)

</details>



The REST API serves as the primary interface for all client and UI interactions within the Opik platform [sdks/code_generation/fern/openapi/openapi.yaml:6-8](). It adheres to OpenAPI 3.1.0 specifications and provides structured JSON endpoints for telemetry ingestion, evaluation workflows, dataset versioning, and system management [sdks/code_generation/fern/openapi/openapi.yaml:1-30](). 

Sources: [sdks/code_generation/fern/openapi/openapi.yaml:1-30]()

## API Definition and Architecture

Opik implements a design-first API architecture where the OpenAPI specification acts as the single source of truth [sdks/code_generation/fern/openapi/openapi.yaml:1-30](). This specification drives client SDK generation across multiple languages and aligns with the backend resource definitions [sdks/code_generation/fern/openapi/openapi.yaml:6-8]().

Title: "REST API Code Generation Architecture"
```mermaid
graph TB
    OpenAPISpec["openapi.yaml<br/>sdks/code_generation/fern/openapi/openapi.yaml"]
    FernConfig["FernGenerator<br/>fern.config.json"]
    
    subgraph "Code Entity Space"
        PythonClient["OpikApi<br/>sdks/python/src/opik/rest_api/client.py"]
        TSClient["OpikApi<br/>sdks/typescript/src/opik/rest_api/Client.ts"]
        TracesClient["TracesClient<br/>sdks/python/src/opik/rest_api/traces/client.py"]
        DatasetsClient["DatasetsClient<br/>sdks/python/src/opik/rest_api/datasets/client.py"]
    end
    
    OpenAPISpec --> FernConfig
    FernConfig --> PythonClient
    FernConfig --> TSClient
    PythonClient --> TracesClient
    PythonClient --> DatasetsClient
```
Sources: [sdks/code_generation/fern/openapi/openapi.yaml:1-30](), [sdks/python/src/opik/rest_api/client.py:1-50](), [sdks/typescript/src/opik/rest_api/Client.ts:1-50]()

## OpenAPI Specification and SDK Generation

The OpenAPI specification file (`openapi.yaml`) defines over 80 endpoints, structured data models, and server targets [sdks/code_generation/fern/openapi/openapi.yaml:1-35](). Using Fern, the platform automatically generates strongly typed Python and TypeScript SDKs, guaranteeing interface parity between client code and server endpoints [sdks/code_generation/fern/openapi/openapi.yaml:6-8]().

For deep technical details on the OpenAPI spec synchronization, duplicate file management, and Fern client generation workflows, see [OpenAPI Specification and SDK Generation](#3.1).

Sources: [sdks/code_generation/fern/openapi/openapi.yaml:1-35]()

## Core API Endpoints

The API is organized into resource groups corresponding to major platform subsystems, including traces, spans, projects, datasets, experiments, and prompts [sdks/code_generation/fern/openapi/openapi.yaml:36-123](). Each group exposes standard REST verbs mapped to backend data handlers [sdks/code_generation/fern/openapi/openapi.yaml:124-183]().

For comprehensive endpoint references, schema definitions, and usage code examples for each resource group, see [Core API Endpoints](#3.2).

Sources: [sdks/code_generation/fern/openapi/openapi.yaml:36-123]()

## Authentication and Authorization

The API supports distinct deployment modes with tailored authentication strategies [sdks/code_generation/fern/openapi/openapi.yaml:10-23](). For self-hosted instances, direct endpoint routing is typically enabled [sdks/code_generation/fern/openapi/openapi.yaml:11-12](). For Opik Cloud deployments, requests must supply workspace identifiers and authorization keys via dedicated headers [sdks/code_generation/fern/openapi/openapi.yaml:13-19]().

Title: "Authentication and Request Routing Flow"
```mermaid
graph TB
    ClientReq["ClientRequest<br/>HTTP/JSON Payload"]
    CloudMode{DeploymentMode}
    
    SelfHosted["SelfHosted<br/>url:http://localhost:5173/api"]
    Cloud["OpikCloud<br/>url:https://www.comet.com/opik/api"]
    
    HeaderCheck["CheckHeaders<br/>Comet-Workspace & authorization"]
    BackendRouter["BackendFilterChain<br/>AuthFilter & WorkspaceResolver"]
    
    ClientReq --> CloudMode
    CloudMode -- "Local" --> SelfHosted
    CloudMode -- "Cloud" --> Cloud
    SelfHosted --> BackendRouter
    Cloud --> HeaderCheck
    HeaderCheck --> BackendRouter
```
Sources: [sdks/code_generation/fern/openapi/openapi.yaml:10-35]()

## Service Toggles and Feature Flags

The REST API exposes configuration states through the `ServiceTogglesConfig` contract [sdks/typescript/src/opik/rest_api/api/types/ServiceTogglesConfig.ts:3-34](). This schema communicates server-side feature flags—such as evaluation runners, guardrails, and provider integrations—to the frontend and SDK clients [sdks/python/src/opik/rest_api/types/service_toggles_config.py:11-54]().

```typescript
export interface ServiceTogglesConfig {
    pythonEvaluatorEnabled: boolean;
    guardrailsEnabled: boolean;
    opikAiEnabled: boolean;
    alertsEnabled: boolean;
    costIntelligenceEnabled: boolean;
    datasetVersioningEnabled: boolean;
    openaiProviderEnabled: boolean;
    anthropicProviderEnabled: boolean;
    ollieEnabled: boolean;
    // ... additional toggle fields
}
```
Sources: [sdks/typescript/src/opik/rest_api/api/types/ServiceTogglesConfig.ts:3-34](), [sdks/python/src/opik/rest_api/types/service_toggles_config.py:11-54]()

## Request and Response Patterns

API operations follow consistent conventions regarding pagination, query filtering, and payload versioning [sdks/python/src/opik/rest_api/datasets/client.py:159-172](). List endpoints accept standardized pagination parameters like `page` and `size`, while search endpoints accept structured filter strings [sdks/python/src/opik/rest_api/datasets/client.py:159-172](). Data models separate write payloads (`*Write`), update patches (`*Update`), and read responses (`*Public`) to ensure clean schema enforcement [sdks/python/src/opik/rest_api/types/__init__.py:5-100]().

Sources: [sdks/python/src/opik/rest_api/datasets/client.py:159-172](), [sdks/python/src/opik/rest_api/types/__init__.py:5-100]()

---

