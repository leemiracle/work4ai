<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 7 Sessions & Tracing · fetched 2026-11-28 -->

# Sessions & Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/components/templates/sessions/SessionMetrics.tsx](web/components/templates/sessions/SessionMetrics.tsx)
- [web/components/templates/sessions/sessionId/SessionContent.tsx](web/components/templates/sessions/sessionId/SessionContent.tsx)
- [web/components/templates/sessions/sessionsPage.tsx](web/components/templates/sessions/sessionsPage.tsx)
- [web/filterAST/FilterASTEditor.tsx](web/filterAST/FilterASTEditor.tsx)
- [web/filterAST/components/FilterConditionNode.tsx](web/filterAST/components/FilterConditionNode.tsx)
- [web/filterAST/components/FilterGroupNode.tsx](web/filterAST/components/FilterGroupNode.tsx)
- [web/filterAST/context/useContextHelpers.ts](web/filterAST/context/useContextHelpers.ts)
- [web/filterAST/filterAst.ts](web/filterAST/filterAst.ts)
- [web/filterAST/filterUIDefinitions/useFilterUIDefinitions.ts](web/filterAST/filterUIDefinitions/useFilterUIDefinitions.ts)
- [web/filterAST/toFilterNodeUserView.ts](web/filterAST/toFilterNodeUserView.ts)
- [web/pages/cache.tsx](web/pages/cache.tsx)
- [web/pages/datasets/[id]/index.tsx](web/pages/datasets/[id]/index.tsx)
- [web/pages/datasets/index.tsx](web/pages/datasets/index.tsx)
- [web/pages/properties/[key]/index.tsx](web/pages/properties/[key]/index.tsx)
- [web/pages/rate-limit.tsx](web/pages/rate-limit.tsx)
- [web/pages/sessions.tsx](web/pages/sessions.tsx)
- [web/pages/sessions/[name]/[session_id].tsx](web/pages/sessions/[name]/[session_id].tsx)
- [web/pages/settings/api-keys.tsx](web/pages/settings/api-keys.tsx)
- [web/pages/slack/redirect.tsx](web/pages/slack/redirect.tsx)
- [web/services/hooks/sessions.tsx](web/services/hooks/sessions.tsx)

</details>



This document covers Helicone's session management and request tracing system, which enables tracking and analyzing related LLM requests as cohesive conversation flows or application sessions. Sessions provide observability into multi-turn conversations, agent workflows, and any sequence of related API calls.

For general request observability features, see [Request Observability](#6).

## Session Concepts

Sessions in Helicone group related requests together using two primary identifiers:

- **Session ID**: A unique identifier for a specific session instance
- **Session Name**: A human-readable name for categorizing similar sessions

Each session contains multiple traces (individual requests) and maintains aggregated metrics across all contained requests.

### Session Data Model

```mermaid
erDiagram
    Session {
        string session_id
        string session_name
        datetime start_time_unix_timestamp_ms
        datetime end_time_unix_timestamp_ms
        float session_cost_usd
        int total_requests
        int prompt_tokens
        int completion_tokens
        float avg_latency
    }
    
    Trace {
        string request_id
        datetime start_unix_timestamp_ms
        datetime end_unix_timestamp_ms
        json request
        json response
        json heliconeMetadata
    }
    
    Session ||--o{ Trace : contains
```

Sessions are constructed from individual requests that share the same `Helicone-Session-Id` and optionally `Helicone-Session-Name` headers.

Sources: [web/components/templates/sessions/sessionId/SessionContent.tsx:102-171](), [web/components/templates/sessions/sessionsPage.tsx:67-81]()

## Session Management Architecture

The session system follows a three-tier architecture for data retrieval, processing, and presentation:

```mermaid
graph TB
    subgraph "Frontend Components"
        SessionsPage["SessionsPage"]
        SessionContent["SessionContent"] 
        TreeView["TreeView"]
        SessionMetrics["SessionMetrics"]
    end
    
    subgraph "Data Layer"
        useSessions["useSessions hook"]
        useSessionNames["useSessionNames hook"] 
        useSessionMetrics["useSessionMetrics hook"]
        useGetRequests["useGetRequests hook"]
    end
    
    subgraph "Backend APIs"
        SessionQuery["/v1/session/query"]
        SessionNameQuery["/v1/session/name/query"]
        SessionMetricsQuery["/v1/session/metrics/query"]
        RequestQuery["Request APIs"]
    end
    
    SessionsPage --> useSessions
    SessionsPage --> useSessionNames
    SessionContent --> useGetRequests
    SessionMetrics --> useSessionMetrics
    
    useSessions --> SessionQuery
    useSessionNames --> SessionNameQuery
    useSessionMetrics --> SessionMetricsQuery
    useGetRequests --> RequestQuery
```

Sources: [web/components/templates/sessions/sessionsPage.tsx:138-142](), [web/services/hooks/sessions.tsx:9-75](), [web/components/templates/sessions/SessionMetrics.tsx:97-102]()

## Session Page Components

### Sessions List View

The main sessions interface is implemented in `SessionsPage` component, providing:

- **Session filtering**: By name, time range, and custom filters
- **Tabbed interface**: Sessions table view and metrics view  
- **Bulk operations**: Multi-select and export functionality
- **Aggregated statistics**: Cost, latency, and usage metrics

Key data flow:

```mermaid
sequenceDiagram
    participant User
    participant SessionsPage
    participant useSessions
    participant JawnAPI
    
    User->>SessionsPage: "Set filters (time, name, search)"
    SessionsPage->>useSessions: "Query with filters"
    useSessions->>JawnAPI: "POST /v1/session/query"
    JawnAPI-->>useSessions: "Session metadata array"
    useSessions-->>SessionsPage: "Sessions with aggregated stats"
    SessionsPage->>User: "Render sessions table"
```

Sources: [web/components/templates/sessions/sessionsPage.tsx:96-276](), [web/services/hooks/sessions.tsx:29-55]()

### Individual Session View

The `SessionContent` component handles detailed session visualization:

- **Session navigation**: Breadcrumb navigation with session selection
- **Tree visualization**: Hierarchical view of session traces
- **Request details**: Individual request inspection
- **Export functionality**: Raw data export for analysis

```mermaid
graph LR
    subgraph "SessionContent"
        Header["FoldedHeader"]
        TreeView["TreeView"]
        Footer["TableFooter"]
    end
    
    subgraph "Data Processing"
        RawRequests["Raw Requests"]
        ProcessedRequests["Processed Requests"]
        SessionObject["Session Object"]
    end
    
    RawRequests --> ProcessedRequests
    ProcessedRequests --> SessionObject
    SessionObject --> TreeView
    
    Header --> |"Navigation"| TreeView
    TreeView --> Footer
```

The session processing pipeline handles special cases like realtime requests:

Sources: [web/components/templates/sessions/sessionId/SessionContent.tsx:50-289](), [web/pages/sessions/[name]/[session_id].tsx:124-138]()

## Tracing and Request Relationships

### Session Construction

Sessions are built from individual requests using the `sessionFromHeliconeRequests` helper:

```mermaid
flowchart TD
    Requests["Individual Requests"] --> Filter["Filter by Session ID/Name"]
    Filter --> Sort["Sort by Timestamp"]
    Sort --> Group["Group into Traces"]
    Group --> Aggregate["Calculate Session Metrics"]
    Aggregate --> Session["Complete Session Object"]
    
    Session --> |"Contains"| Traces["Array of Traces"]
    Traces --> |"Each trace has"| RequestData["Request/Response Data"]
    Traces --> |"Each trace has"| Timestamps["Start/End Timestamps"]
    Traces --> |"Each trace has"| Metadata["Helicone Metadata"]
```

Sources: [web/pages/sessions/[name]/[session_id].tsx:138](), [web/lib/sessions/sessionsFromHeliconeTequests.ts]()

### Realtime Session Handling

The system includes special processing for realtime/streaming requests:

- **Detection**: `isRealtimeRequest` identifies streaming requests
- **Conversion**: `convertRealtimeRequestToSteps` breaks streams into discrete steps
- **Visualization**: Special indicators for reconstructed realtime data

Sources: [web/pages/sessions/[name]/[session_id].tsx:124-136](), [web/components/templates/sessions/sessionId/SessionContent.tsx:174-177]()

## Session Metrics and Analytics

### Metrics Components 

The `SessionMetrics` component provides statistical analysis of session data:

```mermaid
graph TB
    subgraph "Metric Types"
        RequestCount["Request Count Distribution"]
        CostDist["Cost Distribution"] 
        DurationDist["Duration Distribution"]
    end
    
    subgraph "Configuration"
        Percentile["Percentile Selection (p50-p99.9)"]
        Interquartile["Interquartile Range Toggle"]
    end
    
    subgraph "Visualization"
        BarCharts["Tremor BarChart Components"]
        GridLayout["Responsive Grid Layout"]
    end
    
    Percentile --> RequestCount
    Percentile --> CostDist
    Percentile --> DurationDist
    Interquartile --> RequestCount
    Interquartile --> CostDist
    Interquartile --> DurationDist
    
    RequestCount --> BarCharts
    CostDist --> BarCharts
    DurationDist --> BarCharts
    BarCharts --> GridLayout
```

### Metrics Data Pipeline

Session metrics are computed server-side and retrieved via dedicated endpoints:

Sources: [web/components/templates/sessions/SessionMetrics.tsx:88-252](), [web/services/hooks/sessions.tsx:132-195]()

## Session Filtering and Search

Sessions integrate with Helicone's advanced filtering system:

### Filter Integration

```mermaid
graph LR
    subgraph "Filter Components"
        FilterASTButton["FilterASTButton"]
        FilterStore["useFilterAST store"]
    end
    
    subgraph "Session Queries"
        SessionQuery["useSessions hook"]
        NameQuery["useSessionNames hook"]
    end
    
    subgraph "Backend Processing"
        FilterNode["toFilterNode conversion"]
        DatabaseQuery["Database Query with Filters"]
    end
    
    FilterASTButton --> FilterStore
    FilterStore --> SessionQuery
    FilterStore --> NameQuery
    SessionQuery --> FilterNode
    NameQuery --> FilterNode
    FilterNode --> DatabaseQuery
```

### Search Capabilities

- **Session Name Search**: Autocomplete with debounced search
- **Session ID Search**: Direct session ID filtering  
- **Advanced Filters**: Property, score, and metadata filtering
- **Time Range Filtering**: Custom date range selection

Sources: [web/components/templates/sessions/sessionsPage.tsx:109-142](), [web/services/hooks/sessions.tsx:77-130]()

## Session Navigation and URLs

### URL Structure

Session pages follow a hierarchical URL pattern:

```
/sessions                           # Sessions list
/sessions?name={session_name}       # Filtered by session name  
/sessions/{session_name}/{session_id}  # Individual session view
```

### Navigation Components

The system provides breadcrumb navigation with dynamic session selection:

```mermaid
graph LR
    Sessions["/sessions"] --> SessionName["/sessions/{name}"]
    SessionName --> SessionId["/sessions/{name}/{id}"]
    
    SessionId --> |"Select Different ID"| SessionDropdown["Session ID Selector"]
    SessionDropdown --> |"Navigate"| SessionId
```

Sources: [web/components/templates/sessions/sessionId/SessionContent.tsx:188-226](), [web/pages/sessions/[name]/[session_id].tsx:162-183]()

## Session Data Hooks

### Core Hooks

The session system provides several React hooks for data management:

| Hook | Purpose | Returns |
|------|---------|---------|
| `useSessions` | Fetch session list with filters | `{sessions, isLoading, hasSessions}` |
| `useSessionNames` | Get available session names | `{sessions, totalCount, isLoading}` |
| `useSessionMetrics` | Statistical session analysis | `{metrics, isLoading}` |

### Hook Parameters

```typescript
// useSessions parameters
{
  timeFilter: TimeFilter,
  sessionIdSearch: string,
  selectedName?: string
}

// useSessionMetrics parameters  
{
  sessionNameSearch: string,
  pSize: "p50" | "p75" | "p95" | "p99" | "p99.9",
  useInterquartile: boolean,
  timeFilter: TimeFilter
}
```

Sources: [web/services/hooks/sessions.tsx:9-216]()

---

