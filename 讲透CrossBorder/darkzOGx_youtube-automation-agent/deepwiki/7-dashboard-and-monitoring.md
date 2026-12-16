<!-- source: DeepWiki mcp.deepwiki.com · repo darkzOGx/youtube-automation-agent · page 7 Dashboard and Monitoring · fetched 2026-11-17 -->

# Dashboard and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dashboard/index.html](dashboard/index.html)

</details>



The Dashboard and Monitoring subsystem provides real-time visibility into the YouTube Automation Agent's operational status through both a web-based user interface and programmatic API endpoints. This system enables operators to monitor agent activity, view upcoming content schedules, track performance metrics, trigger manual operations, and diagnose system health issues.

For detailed information about individual dashboard components, see [Web Dashboard Interface](#7.1). For API endpoint specifications, see [API Endpoints Reference](#7.2). For diagnostic procedures and health monitoring, see [System Health and Diagnostics](#7.3).

## Purpose and Scope

This document covers the monitoring infrastructure that provides observability into the agent pipeline, including:

- The web dashboard user interface served at `http://localhost:3456`
- HTTP API endpoints for programmatic access and control
- Real-time status indicators and metrics display
- System health monitoring and diagnostics
- Manual operation triggers and queue management

This documentation does not cover the underlying agent implementations (see [Agent System](#3)) or deployment configuration (see [Deployment and Operations](#8)).

## Monitoring Capabilities Overview

The system provides three primary monitoring interfaces:

| Interface Type | Access Method | Primary Use Case | Update Frequency |
|----------------|---------------|------------------|------------------|
| Web Dashboard | Browser at `http://localhost:3456` | Visual monitoring and manual control | 30-second auto-refresh |
| REST API | HTTP requests to `/health`, `/schedule`, `/analytics` | Programmatic integration and automation | On-demand |
| System Logs | File system at `logs/` directory | Detailed debugging and historical analysis | Real-time append |

The dashboard displays six key information categories:

1. **System Status** - Overall health indicator and uptime
2. **Content Metrics** - Generation and publication counts
3. **Scheduling Information** - Upcoming automated tasks and publish queue
4. **Agent Status** - Individual agent availability and activity
5. **Performance Metrics** - Analytics data and performance scores
6. **Recent Activity Log** - Chronological system events

Sources: [dashboard/index.html:1-411](), [README.md:126-128](), [README.md:214-240]()

## Dashboard Architecture

The monitoring system follows a client-server architecture where the web dashboard acts as a thin client that queries the backend API endpoints for current state information.

### Dashboard Component Structure

```mermaid
graph TB
    subgraph "Browser Client"
        HTML["dashboard/index.html<br/>Static HTML Structure"]
        CSS["Embedded Styles<br/>(lines 7-162)"]
        JS["JavaScript Functions<br/>(lines 252-409)"]
        
        HTML --> CSS
        HTML --> JS
    end
    
    subgraph "Frontend Functions"
        LoadDash["loadDashboard()<br/>line 254"]
        UpdateStatus["updateSystemStatus(data)<br/>line 281"]
        UpdateSched["updateSchedule(data)<br/>line 300"]
        UpdateMetrics["updateMetrics(data)<br/>line 339"]
        GenContent["generateContent()<br/>line 375"]
        RefreshDash["refreshDashboard()<br/>line 400"]
        
        LoadDash --> UpdateStatus
        LoadDash --> UpdateSched
        LoadDash --> UpdateMetrics
        GenContent --> RefreshDash
        RefreshDash --> LoadDash
    end
    
    subgraph "API Endpoints"
        HealthEP["/health<br/>GET System Status"]
        ScheduleEP["/schedule<br/>GET Queue Data"]
        AnalyticsEP["/analytics<br/>GET Performance Data"]
        GenerateEP["/generate<br/>POST Trigger Content"]
    end
    
    subgraph "Backend System"
        AgentSystem["7 Specialized Agents"]
        PubQueue["Publishing Queue<br/>Processor"]
        DBStore["Database<br/>Content & Analytics"]
    end
    
    JS -->|"fetch('/health')"| HealthEP
    JS -->|"fetch('/schedule')"| ScheduleEP
    JS -->|"fetch('/analytics')"| AnalyticsEP
    JS -->|"fetch('/generate', POST)"| GenerateEP
    
    HealthEP --> AgentSystem
    ScheduleEP --> PubQueue
    AnalyticsEP --> DBStore
    GenerateEP --> AgentSystem
    
    HealthEP -->|"JSON response"| UpdateStatus
    ScheduleEP -->|"JSON response"| UpdateSched
    AnalyticsEP -->|"JSON response"| UpdateMetrics
    
    UpdateStatus --> StatusCards["Status Grid Display<br/>(lines 172-189)"]
    UpdateSched --> ScheduleList["Schedule Items<br/>(lines 206-209)"]
    UpdateMetrics --> MetricsPanel["Performance Panel<br/>(lines 239-244)"]
```

**Figure 1: Dashboard Component Architecture**

Sources: [dashboard/index.html:1-411](), [README.md:126-128]()

### Key Dashboard Elements

The dashboard HTML structure defines six primary display sections:

| Element ID | Purpose | Data Source | Update Trigger |
|------------|---------|-------------|----------------|
| `system-status` | Visual health indicator (🟢/🔴) | `/health` endpoint | 30s interval |
| `content-count` | Total content generated | `/analytics` endpoint | 30s interval |
| `published-count` | Videos published to YouTube | `/analytics` endpoint | 30s interval |
| `next-generation` | Time until next scheduled generation | `/schedule` endpoint | 30s interval |
| `system-overview` | Agent count and uptime | `/health` endpoint | 30s interval |
| `agent-status` | Individual agent availability | `/health` endpoint | 30s interval |
| `upcoming-schedule` | Next 3 scheduled tasks | `/schedule` endpoint | 30s interval |
| `performance-metrics` | Analytics aggregations | `/analytics` endpoint | 30s interval |
| `recent-activity` | Event log entries | Client-side simulation | 30s interval |

The dashboard implements auto-refresh via `setInterval(refreshDashboard, 30000)` [dashboard/index.html:405]() to maintain current state visibility without manual page reloads.

Sources: [dashboard/index.html:172-189](), [dashboard/index.html:196-246](), [dashboard/index.html:404-405]()

## API Endpoint Structure

The system exposes four primary HTTP endpoints for monitoring and control operations. These endpoints follow RESTful conventions and return JSON-formatted responses.

### Endpoint Mapping

```mermaid
graph LR
    subgraph "HTTP Server on PORT 3456"
        Express["Express Application"]
    end
    
    subgraph "Read Operations"
        GETHealth["GET /health"]
        GETSchedule["GET /schedule"]
        GETAnalytics["GET /analytics"]
    end
    
    subgraph "Write Operations"
        POSTGenerate["POST /generate"]
    end
    
    subgraph "Response Data Structures"
        HealthResp["{ status, initialized,<br/>agents[], uptime }"]
        ScheduleResp["[{ title, publishTime,<br/>scheduledTime }]"]
        AnalyticsResp["{ totalVideos,<br/>averagePerformanceScore }"]
        GenerateResp["{ result: { title, ... } }"]
    end
    
    subgraph "Backend Handlers"
        HealthHandler["Health Check Handler"]
        ScheduleHandler["Queue Manager"]
        AnalyticsHandler["Analytics Agent"]
        GenerateHandler["Content Strategy Agent"]
    end
    
    Express --> GETHealth
    Express --> GETSchedule
    Express --> GETAnalytics
    Express --> POSTGenerate
    
    GETHealth --> HealthHandler
    GETSchedule --> ScheduleHandler
    GETAnalytics --> AnalyticsHandler
    POSTGenerate --> GenerateHandler
    
    HealthHandler --> HealthResp
    ScheduleHandler --> ScheduleResp
    AnalyticsHandler --> AnalyticsResp
    GenerateHandler --> GenerateResp
```

**Figure 2: API Endpoint Routing Structure**

### Endpoint Specifications Summary

**GET /health** - System status and diagnostics
- Returns: `status` (string: "healthy"), `initialized` (boolean), `agents` (string array), `uptime` (number)
- Used by: Dashboard status bar, external monitoring tools
- Update frequency: Every dashboard refresh (30s)

**GET /schedule** - Publishing queue and scheduled tasks
- Returns: Array of schedule items with `title`, `publishTime`, `scheduledTime` fields
- Used by: Dashboard scheduling panel, manual queue inspection
- Update frequency: Every dashboard refresh (30s)

**GET /analytics** - Performance metrics and video statistics
- Returns: `totalVideos`, `averagePerformanceScore`, aggregated metrics
- Used by: Dashboard performance panel, optimization feedback loop
- Update frequency: Every dashboard refresh (30s), collected at 9 AM daily

**POST /generate** - Manual content generation trigger
- Request body: `{ topic: string | null, style: string }`
- Returns: `{ result: { title, ... } }` with generated content metadata
- Used by: Dashboard "Generate Content Now" button, CLI commands
- Triggers: Full content pipeline from strategy through production

Sources: [dashboard/index.html:256-278](), [README.md:199-240](), [README.md:376-378]()

## Data Flow and Update Cycle

The monitoring system maintains current state through a polling-based update cycle coordinated by the dashboard's JavaScript layer.

### Monitoring Data Flow

```mermaid
sequenceDiagram
    participant Browser as "Browser<br/>dashboard/index.html"
    participant Timer as "setInterval<br/>(30s)"
    participant API as "HTTP Server<br/>:3456"
    participant Agents as "Agent System"
    participant DB as "Database"
    
    Note over Browser,Timer: Initial Load
    Browser->>API: GET /health
    API->>Agents: Query agent status
    Agents-->>API: Agent availability
    API-->>Browser: { status, agents, initialized }
    Browser->>Browser: updateSystemStatus()
    
    Browser->>API: GET /schedule
    API->>DB: Query publish queue
    DB-->>API: Scheduled items
    API-->>Browser: [{ title, publishTime }]
    Browser->>Browser: updateSchedule()
    
    Browser->>API: GET /analytics
    API->>DB: Query metrics
    DB-->>API: Performance data
    API-->>Browser: { totalVideos, scores }
    Browser->>Browser: updateMetrics()
    
    Note over Browser,Timer: Auto-Refresh Cycle
    Timer->>Browser: Trigger after 30s
    Browser->>Browser: refreshDashboard()
    Browser->>API: GET /health
    Browser->>API: GET /schedule
    Browser->>API: GET /analytics
    
    Note over Browser,API: Manual Action
    Browser->>API: POST /generate
    API->>Agents: Trigger content pipeline
    Agents->>DB: Store production data
    Agents-->>API: Generation complete
    API-->>Browser: { result }
    Browser->>Browser: refreshDashboard()
```

**Figure 3: Dashboard Data Flow and Update Cycle**

Sources: [dashboard/index.html:254-279](), [dashboard/index.html:281-367](), [dashboard/index.html:400-408]()

## Action Buttons and Manual Controls

The dashboard provides three primary action buttons for manual system control:

**🎬 Generate Content Now** - Triggers immediate content generation
- Invokes: `generateContent()` function [dashboard/index.html:375-390]()
- HTTP request: `POST /generate` with `{ topic: null, style: 'story' }`
- Behavior: Displays confirmation dialog, initiates full agent pipeline, shows result title, triggers dashboard refresh
- Use case: On-demand content creation outside scheduled times

**📊 View Analytics** - Opens analytics endpoint in new tab
- Invokes: `viewAnalytics()` function [dashboard/index.html:392-394]()
- HTTP request: Opens `/analytics` in new browser tab
- Behavior: Direct navigation to analytics JSON endpoint
- Use case: Raw data inspection and external tool integration

**📅 View Schedule** - Opens schedule endpoint in new tab
- Invokes: `viewSchedule()` function [dashboard/index.html:396-398]()
- HTTP request: Opens `/schedule` in new browser tab
- Behavior: Direct navigation to schedule JSON endpoint
- Use case: Queue inspection and scheduling verification

All action buttons are styled with gradient backgrounds and hover transform effects [dashboard/index.html:106-119]() for visual feedback.

Sources: [dashboard/index.html:190-194](), [dashboard/index.html:375-398]()

## Status Indicators and Visual Feedback

The dashboard implements a traffic light color scheme for status communication:

| Indicator | Color | Symbol | Meaning |
|-----------|-------|--------|---------|
| System Status | Green | 🟢 | All systems operational |
| System Status | Red | 🔴 | System errors or initialization failure |
| Activity Log Success | Green text | ✅ | Operation completed successfully |
| Activity Log Info | Blue text | ℹ️ | Informational message |
| Activity Log Warning | Yellow text | ⚠️ | Warning condition |
| Activity Log Error | Red text | ❌ | Error condition |

The system status indicator updates based on the `/health` endpoint response:
- `data.status === 'healthy'` → Display 🟢 [dashboard/index.html:282]()
- Otherwise → Display 🔴

Status cards display aggregate metrics with gradient backgrounds [dashboard/index.html:58-73]() and update their content on each refresh cycle [dashboard/index.html:178-188]().

Sources: [dashboard/index.html:138-141](), [dashboard/index.html:174-188](), [dashboard/index.html:281-298]()

## Server Configuration and Port Binding

The HTTP server listens on the port specified by the `PORT` environment variable, defaulting to `3456`:

```
PORT=3456
```

Dashboard access URL: `http://localhost:3456`

The server configuration is documented in the README [README.md:177](). The dashboard is served as a static file from the `dashboard/` directory, while API endpoints are mounted on the same Express application instance.

For production deployments, the server should be configured with appropriate firewall rules and reverse proxy settings. See [Deployment Options](#8.1) for environment-specific configuration.

Sources: [README.md:126-128](), [README.md:177]()

## Integration with Scheduled Tasks

The dashboard provides visibility into the automated scheduling system that runs four daily tasks:

| Schedule | Task | Description | Visibility |
|----------|------|-------------|------------|
| 6:00 AM | Content Generation | Full pipeline execution | Next Generation indicator |
| 9:00 AM | Analytics Collection | Performance data retrieval | Updates analytics data |
| Every 15 min | Queue Processing | Publish scheduled videos | Updates schedule display |
| 10:00 PM | Optimization Tasks | Strategy refinement | No direct UI indicator |

The "Next Generation" status card displays the time until the next scheduled 6:00 AM content generation [dashboard/index.html:186-188](), or shows "Tomorrow" if the time has already passed today [dashboard/index.html:315-318]().

When no items are in the publish queue, the dashboard displays default scheduled task placeholders [dashboard/index.html:321-335]() to communicate the automation schedule to operators.

Sources: [dashboard/index.html:186-188](), [dashboard/index.html:300-337](), [README.md:214-221]()

## Refresh Mechanism and Update Behavior

The dashboard implements two refresh mechanisms:

**Automatic Refresh** - Every 30 seconds
- Implemented via: `setInterval(refreshDashboard, 30000)` [dashboard/index.html:405]()
- Triggers: `refreshDashboard()` → `loadDashboard()` → fetches all endpoints
- Behavior: Silent background update without page reload

**Manual Refresh** - On-demand via floating button
- UI element: Fixed position circular button (🔄) in bottom-right [dashboard/index.html:248-250]()
- Invokes: `refreshDashboard()` function [dashboard/index.html:400-402]()
- Behavior: Immediate re-fetch of all endpoints, same as automatic refresh

Both mechanisms call the same `loadDashboard()` function [dashboard/index.html:254-279]() which sequentially fetches `/health`, `/schedule`, and `/analytics` endpoints, updating the UI with the latest data.

Error handling is implemented with try-catch blocks that display a red system status indicator on fetch failures [dashboard/index.html:276-278]().

Sources: [dashboard/index.html:144-161](), [dashboard/index.html:248-250](), [dashboard/index.html:400-408]()

---

