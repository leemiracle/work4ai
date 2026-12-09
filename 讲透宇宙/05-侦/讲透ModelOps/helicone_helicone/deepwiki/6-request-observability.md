<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 6 Request Observability · fetched 2026-11-28 -->

# Request Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [supabase/migrations/20230422181609_properties-rewrite.sql](supabase/migrations/20230422181609_properties-rewrite.sql)
- [supabase/migrations/20231011172312_rosetta_init.sql](supabase/migrations/20231011172312_rosetta_init.sql)
- [valhalla/jawn/src/lib/stores/request/request.ts](valhalla/jawn/src/lib/stores/request/request.ts)
- [valhalla/jawn/src/managers/request/RequestManager.ts](valhalla/jawn/src/managers/request/RequestManager.ts)
- [web/components/shared/getPagination.tsx](web/components/shared/getPagination.tsx)
- [web/components/shared/themed/table/requestRow.tsx](web/components/shared/themed/table/requestRow.tsx)
- [web/components/shared/themed/table/requestRowView.tsx](web/components/shared/themed/table/requestRowView.tsx)
- [web/components/shared/themed/themedDrawer.tsx](web/components/shared/themed/themedDrawer.tsx)
- [web/components/shared/themed/themedModal.tsx](web/components/shared/themed/themedModal.tsx)
- [web/lib/api/properties/properties.ts](web/lib/api/properties/properties.ts)
- [web/lib/api/properties/propertyParams.ts](web/lib/api/properties/propertyParams.ts)
- [web/lib/api/request/request.ts](web/lib/api/request/request.ts)
- [web/lib/helpers/typeEnforcers.ts](web/lib/helpers/typeEnforcers.ts)
- [web/pages/api/properties/[property]/params.ts](web/pages/api/properties/[property]/params.ts)
- [web/services/lib/propertyParams.ts](web/services/lib/propertyParams.ts)
- [web/services/lib/requests.ts](web/services/lib/requests.ts)

</details>



This document covers Helicone's request observability system, which captures, stores, and provides visibility into LLM API requests and responses. The system tracks all interactions flowing through the Helicone proxy, storing comprehensive metadata and enabling detailed analysis through filtering, search, and visualization capabilities.

For information about session tracking and conversation flows, see [Sessions & Tracing](#7). For prompt management and experimentation features, see [Prompts & Experiments](#8).

## Purpose and Scope

Request observability forms the core of Helicone's value proposition by providing complete visibility into LLM API interactions. The system captures every request that flows through the Worker proxy, processes and stores the data across multiple storage systems, and makes it available for analysis through web interfaces and APIs.

## Data Model and Core Interface

The `HeliconeRequest` interface serves as the central data model for request observability, containing comprehensive metadata about each LLM interaction.

```mermaid
graph TB
    subgraph "HeliconeRequest Interface"
        RequestCore["request_id<br/>request_created_at<br/>request_body<br/>request_path<br/>request_user_id"]
        ResponseCore["response_id<br/>response_created_at<br/>response_body<br/>response_status<br/>response_model"]
        TokenMetrics["total_tokens<br/>prompt_tokens<br/>completion_tokens<br/>prompt_cache_read_tokens<br/>prompt_cache_write_tokens"]
        Metadata["provider<br/>model<br/>delay_ms<br/>time_to_first_token<br/>country_code"]
        Extensions["properties<br/>scores<br/>feedback_rating<br/>asset_ids<br/>signed_body_url"]
    end
    
    RequestCore --> ResponseCore
    ResponseCore --> TokenMetrics
    TokenMetrics --> Metadata  
    Metadata --> Extensions
```

**HeliconeRequest Data Model**

Sources: [web/lib/api/request/request.ts:18-60](), [valhalla/jawn/src/lib/stores/request/request.ts:1-30]()

## Request Lifecycle and Data Flow

The request observability system captures data at multiple points in the request lifecycle, from initial proxy interception through storage and retrieval.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Worker as "Cloudflare Worker"
    participant LLM as "LLM Provider"
    participant Jawn as "Jawn Backend"
    participant Storage as "Multi-Database Storage"
    participant Web as "Web Dashboard"
    
    Client->>Worker: "LLM API Request"
    Worker->>Worker: "Extract request metadata"
    Worker->>LLM: "Forward to provider"
    LLM->>Worker: "LLM Response"
    Worker->>Client: "Return response"
    
    par Async Logging Pipeline
        Worker->>Jawn: "Log request/response data"
        Jawn->>Storage: "Store in PostgreSQL/ClickHouse/S3"
        Note over Storage: "request table<br/>response table<br/>properties table<br/>request_response_rmt"
    end
    
    Web->>Jawn: "Query requests via RequestManager"
    Jawn->>Storage: "getRequests(orgId, filter, offset, limit)"
    Storage->>Jawn: "HeliconeRequest[]"
    Jawn->>Web: "Processed request data"
```

**Request Data Flow Architecture**

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:55-71](), [web/lib/api/request/request.ts:62-137]()

## Multi-Database Storage Strategy

Helicone employs a sophisticated storage strategy using different databases optimized for specific use cases and query patterns.

| Storage System | Purpose | Data Types | Key Tables/Collections |
|----------------|---------|------------|----------------------|
| **PostgreSQL** | Transactional data, metadata | Request/response metadata, user data, properties | `request`, `response`, `properties`, `feedback` |
| **ClickHouse** | Analytics, aggregations | Time-series data, metrics | `request_response_rmt` |
| **S3/MinIO** | Large payloads | Request/response bodies, assets | Organized by `orgId/requestId` |
| **KV Cache** | Performance optimization | Cached request data | TTL-based caching |

```mermaid
graph TB
    subgraph "Storage Architecture"
        PG[(PostgreSQL<br/>request, response<br/>properties, feedback)]
        CH[(ClickHouse<br/>request_response_rmt)]
        S3[(S3/MinIO<br/>Request/Response Bodies)]
        KV[(KV Cache<br/>Cached Results)]
    end
    
    subgraph "Data Access Layer"
        RequestManager["RequestManager<br/>.getRequests()<br/>.getRequestById()"]
        WebAPI["Web API<br/>getRequests()<br/>getRequestCount()"]
        JawnStore["Jawn Store<br/>getRequestsClickhouse()<br/>mapLLMCalls()"]
    end
    
    RequestManager --> PG
    RequestManager --> CH
    RequestManager --> S3
    RequestManager --> KV
    
    WebAPI --> PG
    JawnStore --> CH
    JawnStore --> S3
```

**Storage System Architecture**

Sources: [valhalla/jawn/src/lib/stores/request/request.ts:138-149](), [valhalla/jawn/src/managers/request/RequestManager.ts:64-70]()

## Request Retrieval and API Layer

The system provides multiple API endpoints and methods for retrieving request data, with different optimizations for PostgreSQL and ClickHouse backends.

### Core Retrieval Functions

The `RequestManager` class serves as the primary interface for request operations:

```mermaid
graph TD
    subgraph "RequestManager Methods"
        GetById["getRequestById(requestId)<br/>→ HeliconeRequest"]
        GetRequests["getRequestsPostgres(params)<br/>getRequestsClickhouse(params)<br/>→ HeliconeRequest[]"]
        AddProperty["addPropertyToRequest(requestId, key, value)<br/>→ Result<null, string>"]
        AddFeedback["feedbackRequest(requestId, rating)<br/>→ Result<null, string>"]
        GetAsset["getRequestAssetById(requestId, assetId)<br/>→ HeliconeRequestAsset"]
    end
    
    subgraph "Query Parameters"
        FilterNode["FilterNode<br/>Complex filtering"]
        Pagination["offset, limit<br/>Pagination"]
        Sorting["SortLeafRequest<br/>created_at: desc/asc"]
        Flags["isScored, isCached<br/>isPartOfExperiment"]
    end
    
    GetRequests --> FilterNode
    GetRequests --> Pagination
    GetRequests --> Sorting
    GetRequests --> Flags
```

**RequestManager API Architecture**

### Database Query Implementation

The system implements dual query paths for optimal performance:

- **PostgreSQL Path**: Used for detailed queries with complex joins
- **ClickHouse Path**: Optimized for analytics and large-scale aggregations

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:380-435](), [valhalla/jawn/src/managers/request/RequestManager.ts:464-530]()

## Request Visualization Components

The web interface provides rich visualization capabilities for exploring request data through specialized React components.

```mermaid
graph TB
    subgraph "Request UI Components"
        RequestRowView["RequestRowView<br/>Container with selection logic"]
        RequestRow["RequestRow<br/>Individual request display"]
        ThemedDrawer["ThemedDrawer<br/>Detailed request view"]
        RenderMappedRequest["RenderMappedRequest<br/>Full request/response rendering"]
    end
    
    subgraph "Request Data Flow"
        MappedLLMRequest["MappedLLMRequest[]<br/>Processed request data"]
        SelectedRequest["selectedRow: MappedLLMRequest<br/>Currently selected request"]
        RequestDetails["Request/Response Bodies<br/>Metadata, Properties, Scores"]
    end
    
    RequestRowView --> RequestRow
    RequestRowView --> MappedLLMRequest
    RequestRow --> SelectedRequest
    ThemedDrawer --> RenderMappedRequest
    RenderMappedRequest --> RequestDetails
```

**Request UI Component Architecture**

### Key UI Features

The `RequestRow` component displays essential request information:
- Timestamp and status badge
- Model and performance metrics (latency, cost)
- Expandable details showing user, tokens, and custom properties

Sources: [web/components/shared/themed/table/requestRow.tsx:21-125](), [web/components/shared/themed/table/requestRowView.tsx:13-49]()

## Properties and Custom Metadata

The properties system enables users to attach custom metadata to requests for enhanced filtering and analysis.

### Property Data Model

```mermaid
graph LR
    subgraph "Properties System"
        PropertiesTable["properties table<br/>id, request_id<br/>key, value"]
        PropertiesV3["properties_v3<br/>ClickHouse materialized view"]
        RequestProperties["request.properties<br/>JSONB field"]
    end
    
    subgraph "Property Operations"
        AddProperty["addRequestProperty()<br/>REST API endpoint"]
        GetProperties["getProperties()<br/>List available keys"]
        GetPropertyParams["getPropertyParams()<br/>Search property values"]
        PropertyFiltering["FilterNode integration<br/>Property-based queries"]
    end
    
    PropertiesTable --> PropertiesV3
    RequestProperties --> PropertyFiltering
    AddProperty --> PropertiesTable
    GetProperties --> PropertiesV3
    GetPropertyParams --> PropertiesV3
```

**Properties System Architecture**

### Property API Endpoints

The system provides REST endpoints for property management:
- `PUT /v1/request/{requestId}/property` - Add custom property
- `GET /api/properties` - List available property keys  
- `GET /api/properties/{property}/params` - Search property values

Sources: [web/services/lib/requests.ts:21-41](), [web/lib/api/properties/properties.ts:9-26](), [web/lib/api/properties/propertyParams.ts:39-68]()

## Scoring and Feedback System

Request observability includes comprehensive scoring capabilities for evaluating LLM interactions and gathering user feedback.

### Scoring Architecture

The scoring system integrates with the `ScoreManager` to handle various types of evaluation metrics:

```mermaid
graph TD
    subgraph "Scoring Components"
        ScoreManager["ScoreManager<br/>addBatchScores()"]
        ScoreValue["score_value table<br/>request_id, score_attribute<br/>int_value, valueType"]
        ScoreAttribute["score_attribute table<br/>score_key, value_type"]
        HeliconeScoresMessage["HeliconeScoresMessage<br/>Score batch format"]
    end
    
    subgraph "Score Types"
        FeedbackScore["helicone-score-feedback<br/>Boolean rating (1/0)"]
        CustomScore["Custom score keys<br/>Numeric/boolean values"]
        ScoreAggregation["Score aggregation<br/>JSONB object in queries"]
    end
    
    ScoreManager --> ScoreValue
    ScoreValue --> ScoreAttribute
    HeliconeScoresMessage --> ScoreManager
    FeedbackScore --> CustomScore
    CustomScore --> ScoreAggregation
```

**Request Scoring System**

### Feedback Integration

The `feedbackRequest` method provides a simplified interface for binary feedback:
- Converts boolean feedback to numeric scores (1 for positive, 0 for negative)
- Stores as "helicone-score-feedback" attribute
- Integrates with filtering system for scored/unscored request queries

Sources: [valhalla/jawn/src/managers/request/RequestManager.ts:264-288](), [web/services/lib/requests.ts:3-19](), [web/services/lib/requests.ts:43-64]()

## Large Request Body Handling

For requests created after March 30, 2024, the system stores large request/response bodies in S3 and provides signed URLs for secure access.

### S3 Integration Architecture

```mermaid
graph TB
    subgraph "S3 Body Storage"
        S3Client["S3Client<br/>getRequestResponseBodySignedUrl()<br/>getRequestResponseImageSignedUrl()"]
        S3Bucket["S3 Bucket<br/>Organized by orgId/requestId"]
        SignedUrls["signed_body_url<br/>Temporary access URLs"]
    end
    
    subgraph "Request Processing"
        MapLLMCalls["mapLLMCalls()<br/>Post-processing function"]
        BodySizeCheck["MAX_TOTAL_BODY_SIZE<br/>3MB limit for web<br/>1MB limit for backend"]
        PlaceholderMessage["helicone_message<br/>Body size exceeded placeholder"]
    end
    
    MapLLMCalls --> S3Client
    S3Client --> S3Bucket
    S3Bucket --> SignedUrls
    BodySizeCheck --> PlaceholderMessage
```

**S3 Body Storage Architecture**

The system handles body size limits differently across environments:
- Web API: 3MB limit [web/lib/api/request/request.ts:16]()
- Backend API: 1MB limit [valhalla/jawn/src/lib/stores/request/request.ts:20]()

Sources: [valhalla/jawn/src/lib/stores/request/request.ts:299-367](), [valhalla/jawn/src/managers/request/RequestManager.ts:84-108]()

---

