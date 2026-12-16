<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 7 Web Interface and API · fetched 2026-11-16 -->

# Web Interface and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/web.conf.default](conf/default/web.conf.default)
- [lib/cuckoo/common/web_utils.py](lib/cuckoo/common/web_utils.py)
- [web/analysis/test_visibility.py](web/analysis/test_visibility.py)
- [web/analysis/views.py](web/analysis/views.py)
- [web/apiv2/test_visibility.py](web/apiv2/test_visibility.py)
- [web/apiv2/views.py](web/apiv2/views.py)
- [web/static/css/bootstrap.min.css](web/static/css/bootstrap.min.css)
- [web/submission/views.py](web/submission/views.py)
- [web/templates/analysis/comments/index.html](web/templates/analysis/comments/index.html)
- [web/templates/analysis/index.html](web/templates/analysis/index.html)
- [web/templates/analysis/overview/_info.html](web/templates/analysis/overview/_info.html)
- [web/templates/analysis/search.html](web/templates/analysis/search.html)
- [web/templates/header.html](web/templates/header.html)
- [web/web/settings.py](web/web/settings.py)

</details>



The Web Interface and API layer provides the primary user interaction point for CAPEv2, handling task submission, analysis report display, programmatic access, and advanced hunting workflows. This document covers the high-level architecture, core components, and interaction patterns of the Django-based web application [web/analysis/views.py:1-60]().

For detailed documentation, refer to the child pages:
- [Task Submission](#7.1) — Document submission and apiv2 submission flows, file upload, URL submission, task option parsing
- [Analysis Report Interface](#7.2) — Explain report display views, load_files AJAX system, template structure, lazy-loading architecture
- [REST API](#7.3) — Document apiv2 endpoints, report retrieval, downloads, API key management, throttling, API architecture
- [Search and Filtering](#7.4) — Explain MongoDB/Elasticsearch search integration, filtering, query construction in `lib/cuckoo/common/web_utils.py`
- [Report Data Model](#7.5) — Document report structure, MongoDB document schema, file deduplication, data relationships
- [MCP Server — AI Agent Integration](#7.6) — Document the MCP server exposing CAPEv2 to AI agents: tool registration, auth modes, lean report format
- [Audit Framework](#7.7) — Document `web/audit/` audit framework: audit packages, TestSession/TestRun lifecycle, objectives, web UI
- [Hunt Dashboard and Comparison Views](#7.8) — Document the Hunt dashboard for multi-category indicator clustering and OSINT pivoting, plus analysis comparison views and statistics/dashboard pages

## Architecture Overview

The web interface is built on Django and provides both a browser-based UI and a REST API. It serves as the facade layer over PostgreSQL (task metadata) and MongoDB/Elasticsearch (analysis results), orchestrating data retrieval and presentation without performing analysis itself [web/analysis/views.py:1-60]().

Title: Web Interface Architecture
```mermaid
graph TB
    subgraph "Entry_Points"
        Browser["Browser Clients"]
        APIClient["API Clients (curl, scripts)"]
    end
    
    subgraph "Django_Web_Application"
        subgraph "URL_Routing"
            SubmissionURLs["web/submission/urls.py"]
            AnalysisURLs["web/analysis/urls.py"]
            APIv2URLs["web/apiv2/urls.py"]
            WebURLs["web/web/urls.py"]
        end
        
        subgraph "View_Controllers"
            SubmissionViews["web/submission/views.py"]
            AnalysisViews["web/analysis/views.py"]
            APIv2Views["web/apiv2/views.py"]
        end
        
        subgraph "Business_Logic_Layer"
            WebUtils["lib/cuckoo/common/web_utils.py"]
        end
    end
    
    subgraph "Data_Layer"
        Database["lib/cuckoo/core/database.py"]
        PostgreSQL[("PostgreSQL")]
        MongoDB[("MongoDB")]
        ElasticSearch[("Elasticsearch")]
    end
    
    Browser --> SubmissionURLs
    Browser --> AnalysisURLs
    Browser --> WebURLs
    APIClient --> APIv2URLs
    SubmissionURLs --> SubmissionViews
    AnalysisURLs --> AnalysisViews
    APIv2URLs --> APIv2Views
    WebURLs --> AnalysisViews
    SubmissionViews --> WebUtils
    AnalysisViews --> WebUtils
    APIv2Views --> WebUtils
    WebUtils --> Database
    Database --> PostgreSQL
    WebUtils --> MongoDB
    WebUtils --> ElasticSearch
```
Sources: [web/submission/views.py:26-41](), [web/analysis/views.py:1-60](), [web/apiv2/views.py:1-65](), [lib/cuckoo/common/web_utils.py:1-65](), [web/web/settings.py:30-50]()

## Technology Stack and Security

The web interface uses a layered Django application architecture with robust multitenancy, rate limiting, and authentication backends configured via `conf/default/web.conf.default` and `web/web/settings.py` [web/web/settings.py:1-65]().

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Framework | Django | HTTP handling, routing, and templating. |
| API Framework | Django REST Framework | REST API serialization and response handling [web/apiv2/views.py:27-32](). |
| Task Database | PostgreSQL/SQLite | Stores task queue and sample metadata via `TasksMixIn` [web/analysis/views.py:193](). |
| Results Database | MongoDB | Primary storage for analysis reports and behavioral logs [web/analysis/views.py:172-176](). |
| Search Engine | Elasticsearch | Optional backend for full-text search across analysis results [web/analysis/views.py:179-187](). |
| Authentication | Token/Session | Access control for UI and API via `SessionAuthentication` and `ApiKeyAuthentication` [web/apiv2/views.py:28-40](). |

CAPEv2 implements a multitenancy system with visibility levels (`public`, `tenant`, `private`) to isolate data between users [web/submission/views.py:19](). View functions enforce these boundaries using guards like `can_view_task` [web/apiv2/views.py:69]() and `_deny_if_hidden` [web/apiv2/views.py:54-71](). Rate limiting is managed via `rps` and `rpm` configurations in `web.conf` [lib/cuckoo/common/web_utils.py:67-69]().

Title: Security and Tenancy Enforcement Architecture
```mermaid
graph TB
    subgraph "Request_Flow"
        Req["Incoming HTTP Request"] --> Auth["ApiKeyAuthentication / SessionAuthentication<br/>web/apiv2/views.py"]
    end

    subgraph "Authorization_Guards"
        Auth --> CheckTask["_deny_if_hidden()<br/>web/apiv2/views.py"]
        Auth --> CheckSample["_deny_by_hash()<br/>web/apiv2/views.py"]
        CheckTask --> ViewPerm["can_view_task()<br/>web/tenancy_optional.py"]
        CheckSample --> SamplePerm["can_view_sample()<br/>web/tenancy_optional.py"]
    end

    subgraph "Database_Access"
        ViewPerm --> DB["Database()<br/>lib/cuckoo/core/database.py"]
        SamplePerm --> DB
    end

    subgraph "Test_Enforcement"
        TestView["test_routed_task_view_enforces_visibility<br/>web/apiv2/test_visibility.py"]
        TestFeed["test_aggregate_feed_filters_by_viewer<br/>web/apiv2/test_visibility.py"]
    end
```
Sources: [web/analysis/views.py:172-193](), [lib/cuckoo/common/web_utils.py:67-167](), [web/apiv2/views.py:28-40](), [web/apiv2/test_visibility.py:118-130](), [web/web/settings.py:160-190]()

## Task Submission

Task submission can be initiated through multi-tab web forms [web/templates/header.html:15]() or programmatic REST API requests. Both submission pathways converge on shared utility functions in `lib/cuckoo/common/web_utils.py` to process options, parse analysis packages, and queue tasks in the underlying database [web/submission/views.py:26-41]().

For details on file uploads, URL submission, APIv2 submission flows, and task option parsing, see [Task Submission](#7.1).
Sources: [web/submission/views.py:26-41](), [web/templates/header.html:1-76]()

## Analysis Report Interface

The report interface organizes extensive behavioral, static, and network analysis results using a responsive, tab-based layout [web/templates/analysis/index.html:1-36](). To maintain high performance with large reports, the UI implements an AJAX-driven `load_files` system and lazy-loading architecture for payloads, procdumps, and process memory views [web/analysis/views.py:49]().

For details on report display views, template structures, and lazy-loading components, see [Analysis Report Interface](#7.2).
Sources: [web/analysis/views.py:49](), [web/templates/analysis/index.html:1-127]()

## REST API (v2)

CAPEv2 exposes a comprehensive REST API (`apiv2`) for automation, report retrieval, file downloads, and task management. Authentication is handled seamlessly via API keys or session credentials, with built-in request throttling and strict multi-tenant boundary checks [web/apiv2/views.py:28-40](). 

For endpoint specifications, report retrieval methods, and API key management, see [REST API](#7.3).
Sources: [web/apiv2/views.py:28-40](), [web/apiv2/views.py:137-143]()

## Search and Filtering

Search capabilities span across MongoDB document collections and Elasticsearch indices [web/analysis/views.py:172-187](). Query construction and filtering logic are centralized in `lib/cuckoo/common/web_utils.py` to support complex criteria such as hash lookups, behavioral indicators, and tag-based filtering [lib/cuckoo/common/web_utils.py:49]().

For details on query construction and database integration, see [Search and Filtering](#7.4).
Sources: [lib/cuckoo/common/web_utils.py:49](), [web/analysis/views.py:172-187]()

## Report Data Model

The report data model defines how analysis results are structured within MongoDB document schemas [web/analysis/views.py:172-176](). It handles complex data relationships, file deduplication, process trees, and artifacts extracted during post-processing [lib/cuckoo/core/database.py:1-50]().

For document schemas and data relationship details, see [Report Data Model](#7.5).
Sources: [web/analysis/views.py:172-176](), [lib/cuckoo/core/database.py:1-50]()

## MCP Server — AI Agent Integration

CAPEv2 includes a Model Context Protocol (MCP) server that exposes sandbox capabilities directly to AI agents [web/analysis/views.py:1-60](). It provides tool registration, authentication modes, and a lean report formatting structure optimized for LLM context windows.

For integration details and tool definitions, see [MCP Server — AI Agent Integration](#7.6).
Sources: [web/analysis/views.py:1-60]()

## Audit Framework

The web audit framework (`web/audit/`) provides automated regression testing and validation of web interface views and API endpoints [web/analysis/views.py:1-60](). It manages `TestSession` and `TestRun` lifecycles to ensure stability across releases.

For audit package layouts and test execution flows, see [Audit Framework](#7.7).
Sources: [web/analysis/views.py:1-60]()

## Hunt Dashboard and Comparison Views

The Hunt dashboard and analysis comparison modules enable multi-category indicator clustering, OSINT pivoting, and side-by-side behavioral comparison of multiple analysis runs. The `web.conf` setting `hunt.enabled` controls the visibility of the Hunt dashboard [web/web/settings.py:40]().

For configuration and dashboard views, see [Hunt Dashboard and Comparison Views](#7.8).
Sources: [web/analysis/views.py:53](), [web/web/settings.py:40]()

---

