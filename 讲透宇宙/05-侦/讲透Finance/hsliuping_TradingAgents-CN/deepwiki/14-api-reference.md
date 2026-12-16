<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 14 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



This page provides an overview of the FastAPI router surface under `app/routers` (comprising 58 modules) [app/main.py:1-67](), serving as the backend HTTP and WebSocket interface for the TradingAgents-CN platform. The API layer exposes endpoints for analysis tasks, multi-market stock data, system and LLM configurations, generated reports, and intelligent assistant interactions.

For detailed documentation on specific endpoint groups, please refer to the child pages linked below:
- [Analysis and Task Endpoints](#14.1)
- [Stock Data Endpoints](#14.2)
- [Configuration Endpoints](#14.3)
- [Report Endpoints](#14.4)
- [Assistant, Skills and Knowledge Endpoints](#14.5)

## API Architecture Overview

The FastAPI backend is initialized in `app/main.py` [app/main.py:16-67](), where middleware layers (such as CORS, trusted hosts, session handling, and operation logging) are registered alongside lifecycle event handlers and asynchronous task schedulers. Router registration is managed centrally via `app/router_registry.py`, mounting modular endpoint groups under standardized URI prefixes.

```mermaid
graph TB
    subgraph "FastAPI Core [app/main.py]"
        App["FastAPI Instance"] --> Middleware["OperationLogMiddleware & CORS"]
        Middleware --> Reg["register_routers() app/router_registry.py"]
    end

    subgraph "Router Modules Surface [app/routers/]"
        Reg --> Analysis["/api/analysis<br/>Analysis and Task Routers"]
        Reg --> Stocks["/api/stocks<br/>Stock & Market Data Routers"]
        Reg --> Config["/api/config<br/>Configuration & Settings Routers"]
        Reg --> Reports["/api/reports<br/>Report Management Routers"]
        Reg --> Assistant["/api/assistant<br/>Assistant & MCP Routers"]
    end

    Analysis -.-> Child1["Child Page 14.1"]
    Stocks -.-> Child2["Child Page 14.2"]
    Config -.-> Child3["Child Page 14.3"]
    Reports -.-> Child4["Child Page 14.4"]
    Assistant -.-> Child5["Child Page 14.5"]
```

Sources: [app/main.py:16-67]()

## Request Processing Pipeline

Incoming HTTP requests traverse through middleware components before hitting specific router endpoints, background worker services, or database persistence layers.

```mermaid
graph LR
    Client["HTTP/WebSocket Client"] --> CORS["CORSMiddleware app/main.py"]
    CORS --> OpLog["OperationLogMiddleware app/middleware/operation_log_middleware.py"]
    OpLog --> Router["FastAPI Router app/routers/"]
    Router --> Service["Service Layer app/services/"]
    Service --> Worker["Background Workers app/worker/"]
    Service --> DB[(MongoDB & Redis app/core/database.py)]
```

Sources: [app/main.py:16-67](), [app/middleware/operation_log_middleware.py:1-30]()

---

## 14.1 Analysis and Task Endpoints

The `/api/analysis` endpoint group handles unified multi-agent analysis tasks, background queue execution, scheduler management, and workflow execution. These modules manage task state transitions, real-time progress broadcasting via Server-Sent Events (SSE), and asynchronous runner coordination.

For detailed route definitions, request/response schemas, and execution flow, see [Analysis and Task Endpoints](#14.1).

Sources: [app/main.py:32-56]()

---

## 14.2 Stock Data Endpoints

The `/api/stocks` and related data routers handle multi-market data ingestion, financial statements, news feeds, quote synchronization, and database initialization. They provide unified abstractions over Tushare, AKShare, BaoStock, and other data adapters.

For detailed parameter listings and routing logic, see [Stock Data Endpoints](#14.2).

Sources: [app/main.py:36-58]()

---

## 14.3 Configuration Endpoints

The `/api/config` router family exposes endpoints for managing system settings, LLM provider parameters, data source priorities, and field mappings. Configuration changes support hot-reloading and cascading overrides across database, environment, and code defaults.

For detailed configuration schemas and management APIs, see [Configuration Endpoints](#14.3).

Sources: [app/core/config.py:1-50]()

---

## 14.4 Report Endpoints

The `/api/reports` routers provide capabilities for listing, retrieving, filtering, and exporting analysis reports in various formats (such as Markdown, DOCX, and PDF). They interact directly with MongoDB report collections and formatting utilities.

For complete endpoint specifications, see [Report Endpoints](#14.4).

Sources: [app/main.py:32-35]()

---

## 14.5 Assistant, Skills and Knowledge Endpoints

The `/api/assistant`, `/api/skills`, and associated routers power the interactive assistant chat interface, dynamic skill generation, vector knowledge base management, embedded nanobot tools, and Model Context Protocol (MCP) integrations.

For detailed interaction flows and schema references, see [Assistant, Skills and Knowledge Endpoints](#14.5).

Sources: [app/main.py:32-35]()

---

