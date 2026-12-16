<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 7 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api.ts](src/api.ts)

</details>



This document describes the HTTP REST API endpoints provided by the Deep Research system. The API enables programmatic access to the research functionality through standard HTTP requests, allowing external applications to trigger research operations and retrieve results.

For information about the underlying research engine that powers these endpoints, see [Core Architecture](#2). For deployment and configuration details, see [Deployment Options](#6) and [System Configuration](#5).

## API Server Overview

The Deep Research API is implemented as an Express.js HTTP server that exposes research functionality through RESTful endpoints. The server provides CORS support for cross-origin requests and handles JSON request/response payloads.

### Server Configuration

| Configuration | Default Value | Environment Variable |
|---------------|---------------|---------------------|
| Port | 3051 | `PORT` |
| CORS | Enabled | N/A |
| Request Format | JSON | N/A |
| Response Format | JSON | N/A |

### API Architecture

```mermaid
graph TB
    subgraph "HTTP Layer"
        ExpressApp["express app"]
        CORSMiddleware["cors()"]
        JSONMiddleware["express.json()"]
    end
    
    subgraph "API Endpoints"
        ResearchEndpoint["/api/research"]
        ReportEndpoint["/api/generate-report"]
    end
    
    subgraph "Core Functions"
        deepResearchFunc["deepResearch()"]
        writeFinalAnswerFunc["writeFinalAnswer()"]
        writeFinalReportFunc["writeFinalReport()"]
    end
    
    ExpressApp --> CORSMiddleware
    CORSMiddleware --> JSONMiddleware
    JSONMiddleware --> ResearchEndpoint
    JSONMiddleware --> ReportEndpoint
    
    ResearchEndpoint --> deepResearchFunc
    ResearchEndpoint --> writeFinalAnswerFunc
    ReportEndpoint --> deepResearchFunc  
    ReportEndpoint --> writeFinalReportFunc
```

Sources: [src/api.ts:1-16](), [src/api.ts:97-102]()

## Research Endpoint

The `/api/research` endpoint performs deep research on a given query and returns a synthesized answer along with supporting data.

### Request Format

**Endpoint:** `POST /api/research`

**Content-Type:** `application/json`

**Request Body:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `query` | string | Yes | N/A | The research question or topic to investigate |
| `depth` | number | No | 3 | Number of research iterations (1-5) |
| `breadth` | number | No | 3 | Number of search queries per iteration (3-10) |

**Example Request:**
```json
{
  "query": "What are the latest developments in quantum computing?",
  "depth": 2,
  "breadth": 4
}
```

### Response Format

**Success Response (200):**

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Always `true` for successful requests |
| `answer` | string | Synthesized answer to the research query |
| `learnings` | string[] | Array of key insights discovered during research |
| `visitedUrls` | string[] | List of URLs that were scraped during research |

**Example Success Response:**
```json
{
  "success": true,
  "answer": "Recent developments in quantum computing include...",
  "learnings": [
    "IBM announced a new 1000-qubit processor...",
    "Google achieved quantum supremacy in specific calculations..."
  ],
  "visitedUrls": [
    "https://example.com/quantum-news",
    "https://research.ibm.com/quantum"
  ]
}
```

### Error Handling

**Client Error (400):**
```json
{
  "error": "Query is required"
}
```

**Server Error (500):**
```json
{
  "error": "An error occurred during research",
  "message": "Detailed error message"
}
```

### API Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as "/api/research"
    participant deepResearch as "deepResearch()"
    participant writeFinalAnswer as "writeFinalAnswer()"
    
    Client->>API: "POST {query, depth, breadth}"
    API->>API: "Validate query parameter"
    API->>deepResearch: "Execute research with parameters"
    deepResearch-->>API: "{learnings, visitedUrls}"
    API->>writeFinalAnswer: "Generate answer from learnings"
    writeFinalAnswer-->>API: "Generated answer"
    API->>Client: "JSON response with results"
```

Sources: [src/api.ts:18-59]()

## Report Generation Endpoint

The `/api/generate-report` endpoint performs the same research process but generates a comprehensive report instead of a concise answer.

### Request Format

**Endpoint:** `POST /api/generate-report`

**Content-Type:** `application/json`

**Request Body:**

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `query` | string | Yes | N/A | The research question or topic for report generation |
| `depth` | number | No | 3 | Number of research iterations (1-5) |
| `breadth` | number | No | 3 | Number of search queries per iteration (3-10) |

### Response Format

**Note:** The current implementation has a bug where it returns the report object directly instead of a proper JSON response. The intended behavior should return a JSON object containing the report.

**Current Behavior:**
- Returns the report object directly from `writeFinalReport()`

**Expected Format:**
```json
{
  "success": true,
  "report": "Generated comprehensive report content...",
  "learnings": [...],
  "visitedUrls": [...]
}
```

### Error Handling

**Client Error (400):**
```json
{
  "error": "Query is required"
}
```

**Server Error (500):**
```json
{
  "error": "An error occurred during research",
  "message": "Detailed error message"
}
```

Sources: [src/api.ts:61-93]()

## Server Initialization

The API server is initialized using Express.js with the following middleware stack:

```mermaid
graph TD
    ServerStart["app.listen(port)"] --> Port["PORT env var or 3051"]
    ServerStart --> Middleware["Middleware Stack"]
    
    Middleware --> CORS["cors() - Enable cross-origin requests"]
    CORS --> JSON["express.json() - Parse JSON bodies"]
    JSON --> Routes["Route Handlers"]
    
    Routes --> ResearchRoute["/api/research handler"]
    Routes --> ReportRoute["/api/generate-report handler"]
```

The server logs its startup status and listens on the configured port for incoming requests.

Sources: [src/api.ts:97-102]()

## Integration with Core System

The API endpoints act as HTTP wrappers around the core research functionality:

| API Endpoint | Core Function | Purpose |
|-------------|---------------|---------|
| `/api/research` | `deepResearch()` + `writeFinalAnswer()` | Generate concise research answers |
| `/api/generate-report` | `deepResearch()` + `writeFinalReport()` | Generate comprehensive research reports |

Both endpoints leverage the same underlying research engine but produce different output formats optimized for different use cases.

Sources: [src/api.ts:4](), [src/api.ts:29-43](), [src/api.ts:69-82]()

---

