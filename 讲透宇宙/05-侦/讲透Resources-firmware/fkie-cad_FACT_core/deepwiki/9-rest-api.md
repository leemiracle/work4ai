<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 9 REST API · fetched 2026-11-16 -->

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/test/acceptance/test_io_routes.py](src/test/acceptance/test_io_routes.py)
- [src/test/unit/web_interface/test_app_compare.py](src/test/unit/web_interface/test_app_compare.py)
- [src/test/unit/web_interface/test_app_comparison_text_files.py](src/test/unit/web_interface/test_app_comparison_text_files.py)
- [src/web_interface/components/ajax_routes.py](src/web_interface/components/ajax_routes.py)
- [src/web_interface/components/compare_routes.py](src/web_interface/components/compare_routes.py)
- [src/web_interface/components/database_routes.py](src/web_interface/components/database_routes.py)
- [src/web_interface/components/io_routes.py](src/web_interface/components/io_routes.py)
- [src/web_interface/components/miscellaneous_routes.py](src/web_interface/components/miscellaneous_routes.py)
- [src/web_interface/components/statistic_routes.py](src/web_interface/components/statistic_routes.py)

</details>



## Purpose and Scope

The REST API provides programmatic access to FACT's firmware analysis functionality through HTTP endpoints. This document covers API endpoints, authentication mechanisms, route organization, and common usage patterns.

For information about the web-based user interface that shares many of the same routes, see [Web Interface](#4). For details about user authentication and authorization, see [Security and User Management](#8). For the underlying database query mechanisms, see [Query System](#6.3).

## API Architecture

The REST API is implemented as part of the Frontend Service using Flask. All API routes are organized into component classes that inherit from `ComponentBase`, providing a consistent structure for route registration, database access, and inter-service communication.

### Component-Based Route Organization

```mermaid
graph TB
    subgraph "Flask Application"
        FlaskApp["Flask App<br/>create_app()"]
    end
    
    subgraph "Route Components"
        ComponentBase["ComponentBase<br/>Base class for routes"]
        
        DatabaseRoutes["DatabaseRoutes<br/>/database/*"]
        IORoutes["IORoutes<br/>/upload, /download/*"]
        AnalysisRoutes["AnalysisRoutes<br/>/analysis/*"]
        CompareRoutes["CompareRoutes<br/>/compare/*"]
        AjaxRoutes["AjaxRoutes<br/>/ajax_*"]
        StatisticRoutes["StatisticRoutes<br/>/statistic, /system_health"]
        MiscRoutes["MiscellaneousRoutes<br/>/, /comment, /admin/*"]
        
        ComponentBase --> DatabaseRoutes
        ComponentBase --> IORoutes
        ComponentBase --> AnalysisRoutes
        ComponentBase --> CompareRoutes
        ComponentBase --> AjaxRoutes
        ComponentBase --> StatisticRoutes
        ComponentBase --> MiscRoutes
    end
    
    subgraph "Route Registration"
        AppRoute["@AppRoute decorator<br/>Registers Flask routes"]
        RolesAccepted["@roles_accepted decorator<br/>Enforces privileges"]
    end
    
    subgraph "Backend Communication"
        InterCom["InterComFrontEndBinding<br/>Redis-based messaging"]
        DbInterfaces["Database Interfaces<br/>FrontEndDbInterface, etc."]
    end
    
    FlaskApp --> DatabaseRoutes
    FlaskApp --> IORoutes
    FlaskApp --> AnalysisRoutes
    FlaskApp --> CompareRoutes
    FlaskApp --> AjaxRoutes
    FlaskApp --> StatisticRoutes
    FlaskApp --> MiscRoutes
    
    AppRoute --> DatabaseRoutes
    AppRoute --> IORoutes
    AppRoute --> AnalysisRoutes
    AppRoute --> CompareRoutes
    AppRoute --> AjaxRoutes
    AppRoute --> StatisticRoutes
    AppRoute --> MiscRoutes
    
    RolesAccepted --> DatabaseRoutes
    RolesAccepted --> IORoutes
    RolesAccepted --> AnalysisRoutes
    RolesAccepted --> CompareRoutes
    RolesAccepted --> AjaxRoutes
    RolesAccepted --> StatisticRoutes
    RolesAccepted --> MiscRoutes
    
    DatabaseRoutes --> InterCom
    IORoutes --> InterCom
    DatabaseRoutes --> DbInterfaces
    IORoutes --> DbInterfaces
```

**Route Registration Pattern**: Each route is defined using the `@AppRoute` decorator which specifies the URL path and HTTP method (GET or POST). The `@roles_accepted` decorator enforces role-based access control before the route handler executes.

Sources: [src/web_interface/components/database_routes.py:48-427](), [src/web_interface/components/ajax_routes.py:27-157](), [src/web_interface/components/compare_routes.py:28-239](), [src/web_interface/components/io_routes.py:24-146](), [src/web_interface/components/miscellaneous_routes.py:22-125](), [src/web_interface/components/statistic_routes.py:11-78]()

### Route Definition Pattern

Routes in FACT follow a consistent pattern:

```python
@roles_accepted(*PRIVILEGES['privilege_name'])
@AppRoute('/path/<parameter>', GET)
def route_handler(self, parameter):
    # Route implementation
    return response
```

The decorators are applied in order:
1. `@roles_accepted` - Validates user has required privileges
2. `@AppRoute` - Registers the route with Flask and specifies HTTP method

Sources: [src/web_interface/components/database_routes.py:66-68](), [src/web_interface/components/io_routes.py:27-28](), [src/web_interface/components/ajax_routes.py:28-29]()

## Authentication and Authorization

### Authentication Methods

FACT supports two authentication mechanisms for API access:

1. **API Key Authentication**: Clients include an API key in the `Authorization` HTTP header
2. **Session-Based Authentication**: Form-based login that establishes a session cookie

### Authorization with Privileges

Every API endpoint is protected by the `@roles_accepted` decorator, which checks whether the authenticated user has the required privilege. There are 13 privilege types defined in `PRIVILEGES`:

| Privilege Category | Specific Privileges | Example Endpoints |
|-------------------|-------------------|-------------------|
| Search | `basic_search`, `advanced_search`, `pattern_search` | `/database/browse`, `/database/advanced_search`, `/database/binary_search` |
| Analysis | `view_analysis`, `submit_analysis`, `cancel_analysis` | `/analysis/<uid>`, `/upload`, `/ajax/cancel_analysis/<root_uid>` |
| Download | `download` | `/download/<uid>`, `/tar-download/<uid>`, `/pdf-download/<uid>` |
| Compare | `compare` | `/compare/<compare_id>`, `/comparison/text_files` |
| Administrative | `delete`, `manage_users`, `view_logs` | `/admin/delete/<uid>`, `/admin/logs` |
| General | `status`, `comment`, `view_profile` | `/system_health`, `/comment/<uid>` |

Sources: [src/web_interface/components/database_routes.py:66](), [src/web_interface/components/io_routes.py:27](), [src/web_interface/components/ajax_routes.py:28](), [src/web_interface/components/compare_routes.py:32](), [src/web_interface/components/miscellaneous_routes.py:52]()

## API Endpoint Categories

### Database Search and Browse Operations

The `DatabaseRoutes` component provides endpoints for searching and browsing firmware objects in the database.

```mermaid
graph LR
    subgraph "Database Search Endpoints"
        Browse["/database/browse<br/>GET - Browse firmware"]
        BasicSearch["/database/search<br/>POST - Basic search"]
        AdvancedSearch["/database/advanced_search<br/>POST - Advanced search"]
        BinarySearch["/database/binary_search<br/>POST - YARA pattern search"]
        GraphQL["/database/graphql<br/>POST - GraphQL search"]
        QuickSearch["/database/quick_search<br/>GET - Quick search"]
        BrowseHistory["/database/browse_binary_search_history<br/>GET - Search history"]
    end
    
    subgraph "Search Flow"
        Query["Query Parameters"]
        FrontEndDbInterface["FrontEndDbInterface<br/>generic_search()"]
        Results["Paginated Results"]
    end
    
    Browse --> Query
    BasicSearch --> Query
    AdvancedSearch --> Query
    BinarySearch --> Query
    GraphQL --> Query
    QuickSearch --> Query
    
    Query --> FrontEndDbInterface
    FrontEndDbInterface --> Results
```

**Browse Endpoint**: The `/database/browse` endpoint [src/web_interface/components/database_routes.py:67-127]() accepts a JSON query parameter and returns paginated results. It supports:
- Generic search queries (MongoDB-style syntax)
- GraphQL queries via Hasura integration
- Binary search results (YARA pattern matches)
- Firmware-only or file-inclusive filtering
- Inverted queries (files NOT in specified firmware)

**Basic Search**: The `/database/search` endpoint [src/web_interface/components/database_routes.py:236-239]() builds a query from form parameters including `device_class`, `vendor`, `file_name`, `device_name`, `version`, `release_date`, `hash_value`, and `tags`.

**Advanced Search**: The `/database/advanced_search` endpoint [src/web_interface/components/database_routes.py:253-265]() accepts a raw JSON query with MongoDB-style operators like `$in`, `$like`, `$regex`, `$or`, and `$overlap`.

**Binary Search (YARA)**: The `/database/binary_search` endpoint [src/web_interface/components/database_routes.py:273-290]() accepts YARA rules (as file upload or textarea) and performs pattern matching across firmware binaries. Results are cached with a unique request ID.

**GraphQL Search**: The `/database/graphql` endpoints [src/web_interface/components/database_routes.py:361-394]() provide a proxy to the Hasura GraphQL engine, allowing complex queries with joins and nested filters.

**Quick Search**: The `/database/quick_search` endpoint [src/web_interface/components/database_routes.py:344-358]() performs a multi-field search across `device_name`, `vendor`, `file_name`, `sha256`, and `firmware_tags`.

Sources: [src/web_interface/components/database_routes.py:48-427]()

### Upload and Download Operations

The `IORoutes` component handles firmware upload and various download formats.

```mermaid
graph TB
    subgraph "Upload"
        PostUpload["/upload<br/>POST - Upload firmware"]
        GetUpload["/upload<br/>GET - Upload form"]
        
        PostUpload --> CreateTask["create_analysis_task()<br/>Parse form data"]
        CreateTask --> InterCom["InterComFrontEndBinding<br/>add_analysis_task()"]
    end
    
    subgraph "Download Formats"
        DownloadBinary["/download/&lt;uid&gt;<br/>GET - Raw binary"]
        DownloadTar["/tar-download/&lt;uid&gt;<br/>GET - TAR archive"]
        DownloadPDF["/pdf-download/&lt;uid&gt;<br/>GET - Analysis report PDF"]
        DownloadIDA["/ida-download/&lt;compare_id&gt;<br/>GET - IDA database"]
        RadareView["/radare-view/&lt;uid&gt;<br/>GET - Radare2 web view"]
        
        DownloadBinary --> GetBinary["InterCom<br/>get_binary_and_filename()"]
        DownloadTar --> GetRepacked["InterCom<br/>get_repacked_binary_and_file_name()"]
        DownloadPDF --> BuildPDF["build_pdf_report()<br/>Generate PDF"]
        DownloadIDA --> ComparisonDB["ComparisonDbInterface<br/>get_comparison_result()"]
        RadareView --> Radare2["Radare2 Docker Service<br/>POST /v1/retrieve"]
    end
```

**Upload**: The `/upload` POST endpoint [src/web_interface/components/io_routes.py:28-38]() accepts multipart form data containing:
- Binary file
- Metadata: `device_name`, `vendor`, `device_class`, `version`, `release_date`, `tags`
- Analysis configuration: selected plugins, unpacking depth, optional parameters

The endpoint creates an analysis task and submits it via InterCom for backend processing.

**Binary Download**: The `/download/<uid>` endpoint [src/web_interface/components/io_routes.py:63-65]() retrieves the raw binary for a given UID with appropriate MIME type detection.

**TAR Download**: The `/tar-download/<uid>` endpoint [src/web_interface/components/io_routes.py:68-70]() packages the firmware and all extracted files into a TAR archive.

**PDF Report**: The `/pdf-download/<uid>` endpoint [src/web_interface/components/io_routes.py:126-145]() generates a comprehensive analysis report in PDF format using the `build_pdf_report` function.

**Radare2 View**: The `/radare-view/<uid>` endpoint [src/web_interface/components/io_routes.py:105-123]() uploads the binary to a Radare2 Docker service and redirects to the web-based disassembler interface.

**IDA Download**: The `/ida-download/<compare_id>` endpoint [src/web_interface/components/io_routes.py:93-102]() retrieves IDA Pro database files generated by the `Ida_Diff_Highlighting` comparison plugin.

Sources: [src/web_interface/components/io_routes.py:24-146]()

### AJAX Endpoints for Dynamic Content

The `AjaxRoutes` component provides JSON endpoints for dynamic content loading in the web interface, but these can also be used programmatically.

```mermaid
graph TB
    subgraph "File Tree Operations"
        GetChildren["/ajax_tree/&lt;uid&gt;/&lt;root_uid&gt;<br/>GET - File tree children"]
        GetRoot["/ajax_root/&lt;uid&gt;/&lt;root_uid&gt;<br/>GET - File tree root"]
        GetCommonFiles["/compare/ajax_common_files/&lt;compare_id&gt;/&lt;feature_id&gt;<br/>GET - Common files"]
        
        GetChildren --> FileTreeNodes["generate_file_tree_nodes_for_uid_list()"]
        GetRoot --> FileTreeLevel["generate_file_tree_level()"]
        FileTreeNodes --> JsTree["convert_to_jstree_node()"]
        FileTreeLevel --> JsTree
        JsTree --> JSONResponse["JSON Response"]
    end
    
    subgraph "Binary Preview"
        GetBinary["/ajax_get_binary/&lt;mime_type&gt;/&lt;uid&gt;<br/>GET - Binary preview"]
        GetHex["/ajax_get_hex_preview/&lt;uid&gt;/&lt;offset&gt;/&lt;length&gt;<br/>GET - Hex dump"]
        
        GetBinary --> InterComBinary["InterCom<br/>get_binary_and_filename()"]
        GetHex --> InterComPeek["InterCom<br/>peek_in_binary()"]
        InterComBinary --> HTMLPreview["HTML Preview<br/>(text/image)"]
        InterComPeek --> HexDump["preview_data_as_hex()"]
    end
    
    subgraph "Analysis Data"
        GetSummary["/ajax_get_summary/&lt;uid&gt;/&lt;selected_analysis&gt;<br/>GET - Analysis summary"]
        GetSummary --> SummaryAgg["get_summary()<br/>Aggregate included files"]
    end
```

**File Tree Children**: The `/ajax_tree/<uid>/<root_uid>` endpoint [src/web_interface/components/ajax_routes.py:29-36]() returns child nodes for a file in the file tree as JSON. Used for lazy-loading file trees in the UI.

**Binary Preview**: The `/ajax_get_binary/<mime_type>/<uid>` endpoint [src/web_interface/components/ajax_routes.py:95-107]() returns an HTML preview of the binary:
- Text files: wrapped in `<pre>` tags with HTML escaping
- Image files: embedded as base64 data URIs
- Other files: returns None

**Hex Preview**: The `/ajax_get_hex_preview/<uid>/<offset>/<length>` endpoint [src/web_interface/components/ajax_routes.py:110-114]() retrieves a partial binary slice and returns a formatted hex dump starting at the specified offset.

**Summary Aggregation**: The `/ajax_get_summary/<uid>/<selected_analysis>` endpoint [src/web_interface/components/ajax_routes.py:117-128]() aggregates analysis results across all included files for a specific plugin.

Sources: [src/web_interface/components/ajax_routes.py:27-157]()

### System Status and Monitoring

```mermaid
graph LR
    subgraph "Status Endpoints"
        SystemStats["/ajax/stats/system<br/>GET - CPU & analysis count"]
        SystemHealth["/ajax/system_health<br/>GET - Component health"]
        CancelAnalysis["/ajax/cancel_analysis/&lt;root_uid&gt;<br/>GET - Cancel analysis"]
    end
    
    subgraph "Statistics Pages"
        Statistics["/statistic<br/>GET - System statistics"]
        SystemHealthPage["/system_health<br/>GET - Health dashboard"]
        Plugins["/plugins<br/>GET - Plugin information"]
    end
    
    subgraph "Data Sources"
        StatsViewer["StatsDbViewer<br/>get_statistic()"]
        AnalysisStatus["AnalysisStatus<br/>get_analysis_status()"]
        PluginInfo["InterCom<br/>get_available_analysis_plugins()"]
    end
    
    SystemStats --> StatsViewer
    SystemHealth --> StatsViewer
    SystemHealth --> AnalysisStatus
    SystemHealthPage --> AnalysisStatus
    Statistics --> StatsViewer
    Plugins --> PluginInfo
```

**System Stats**: The `/ajax/stats/system` endpoint [src/web_interface/components/ajax_routes.py:131-141]() returns JSON containing:
- `backend_cpu_percentage`: Backend CPU utilization
- `number_of_running_analyses`: Count of currently running analysis tasks

**System Health**: The `/ajax/system_health` endpoint [src/web_interface/components/ajax_routes.py:144-149]() returns comprehensive health status including:
- `systemHealth`: Status of backend, frontend, and database components
- `analysisStatus`: Current analysis tasks and queue depths

**Cancel Analysis**: The `/ajax/cancel_analysis/<root_uid>` endpoint [src/web_interface/components/ajax_routes.py:152-156]() sends a cancellation request for the specified firmware analysis via InterCom.

**Statistics Page**: The `/statistic` endpoint [src/web_interface/components/statistic_routes.py:13-27]() returns aggregated statistics for firmware meta-data, file types, crypto material, unpacking, architecture, vulnerabilities, etc. Supports filtering by device class and vendor.

**System Health Dashboard**: The `/system_health` endpoint [src/web_interface/components/statistic_routes.py:30-34]() displays real-time health metrics for all system components.

**Plugin Information**: The `/plugins` endpoint [src/web_interface/components/statistic_routes.py:37-41]() lists all available analysis plugins with their metadata.

Sources: [src/web_interface/components/ajax_routes.py:131-156](), [src/web_interface/components/statistic_routes.py:11-78]()

### Comparison Operations

The `CompareRoutes` component handles firmware comparison workflows.

```mermaid
graph TB
    subgraph "Comparison Workflow"
        AddToBasket["/comparison/add/&lt;uid&gt;<br/>GET - Add to comparison basket"]
        RemoveFromBasket["/comparison/remove/&lt;analysis_uid&gt;/&lt;compare_uid&gt;<br/>GET - Remove from basket"]
        RemoveAll["/comparison/remove_all/&lt;analysis_uid&gt;<br/>GET - Clear basket"]
        StartCompare["/compare<br/>GET - Start comparison"]
        ShowResult["/compare/&lt;compare_id&gt;<br/>GET - View results"]
        
        AddToBasket --> Session["Flask Session<br/>uids_for_comparison"]
        RemoveFromBasket --> Session
        RemoveAll --> Session
        Session --> StartCompare
        StartCompare --> InterComCompare["InterCom<br/>add_compare_task()"]
        InterComCompare --> ComparisonDB["ComparisonDbInterface<br/>get_comparison_result()"]
        ComparisonDB --> ShowResult
    end
    
    subgraph "Text File Comparison"
        StartTextCompare["/comparison/text_files<br/>GET - Start text diff"]
        ShowTextDiff["/comparison/text_files/&lt;uid_1&gt;/&lt;uid_2&gt;<br/>GET - Show diff"]
        
        StartTextCompare --> Session
        ShowTextDiff --> InterComDiff["InterCom<br/>get_file_diff()"]
    end
    
    subgraph "Browse Comparisons"
        BrowseCompare["/database/browse_compare<br/>GET - List comparisons"]
        BrowseCompare --> PageResults["page_comparison_results()"]
    end
```

**Comparison Basket**: The comparison workflow uses Flask session storage to maintain a basket of UIDs selected for comparison:
- `/comparison/add/<uid>` [src/web_interface/components/compare_routes.py:127-133]() - Add UID to basket
- `/comparison/remove/<analysis_uid>/<compare_uid>` [src/web_interface/components/compare_routes.py:136-143]() - Remove specific UID
- `/comparison/remove_all/<analysis_uid>` [src/web_interface/components/compare_routes.py:146-152]() - Clear basket

**Start Comparison**: The `/compare` endpoint [src/web_interface/components/compare_routes.py:77-95]() retrieves UIDs from the session, creates a `comparison_id` (semicolon-separated UID list), and submits a comparison task to the backend. Supports `force_recompare` parameter to bypass cache.

**View Results**: The `/compare/<compare_id>` endpoint [src/web_interface/components/compare_routes.py:33-53]() displays comparison results including general metadata differences and plugin-specific comparisons (e.g., File Coverage, Binary Diff).

**Text File Diff**: The `/comparison/text_files` endpoint [src/web_interface/components/compare_routes.py:155-167]() initiates text file comparison for exactly 2 UIDs from the basket. The actual diff is displayed at `/comparison/text_files/<uid_1>/<uid_2>` [src/web_interface/components/compare_routes.py:172-196]().

**Browse Comparisons**: The `/database/browse_compare` endpoint [src/web_interface/components/compare_routes.py:104-124]() lists all stored comparison results with pagination.

Sources: [src/web_interface/components/compare_routes.py:28-239]()

### Administrative Operations

Administrative endpoints require elevated privileges (typically `delete`, `manage_users`, or `view_logs`).

```mermaid
graph LR
    subgraph "Comment Management"
        PostComment["/comment/&lt;uid&gt;<br/>POST - Add comment"]
        DeleteComment["/admin/delete_comment/&lt;uid&gt;/&lt;timestamp&gt;<br/>GET - Delete comment"]
        
        PostComment --> EditingDB["EditingDbInterface<br/>add_comment_to_object()"]
        DeleteComment --> EditingDBDel["EditingDbInterface<br/>delete_comment()"]
    end
    
    subgraph "Firmware Management"
        DeleteFirmware["/admin/delete/&lt;uid&gt;<br/>GET - Delete firmware"]
        MissingAnalyses["/admin/missing_analyses<br/>GET - Find missing/failed"]
        
        DeleteFirmware --> AdminDB["AdminDbInterface<br/>delete_firmware()"]
        MissingAnalyses --> FindMissing["find_missing_analyses()<br/>find_failed_analyses()"]
    end
    
    subgraph "System Monitoring"
        ViewLogs["/admin/logs<br/>GET - View logs"]
        
        ViewLogs --> BackendLogs["InterCom<br/>get_backend_logs()"]
        ViewLogs --> FrontendLogs["Read frontend log file"]
    end
```

**Comment Operations**: 
- POST `/comment/<uid>` [src/web_interface/components/miscellaneous_routes.py:53-59]() - Add a comment with author, timestamp, and plugin context
- GET `/admin/delete_comment/<uid>/<timestamp>` [src/web_interface/components/miscellaneous_routes.py:62-65]() - Delete a comment (requires `delete` privilege)

**Firmware Deletion**: GET `/admin/delete/<uid>` [src/web_interface/components/miscellaneous_routes.py:68-75]() deletes a firmware and all associated data including virtual file paths and extracted files. Returns counts of deleted entries.

**Missing Analyses**: GET `/admin/missing_analyses` [src/web_interface/components/miscellaneous_routes.py:78-106]() identifies files with missing or failed analysis results, useful for troubleshooting.

**Log Viewing**: GET `/admin/logs` [src/web_interface/components/miscellaneous_routes.py:109-119]() displays the last 100 lines of backend and frontend logs (requires `view_logs` privilege).

Sources: [src/web_interface/components/miscellaneous_routes.py:22-125]()

## Common Request Patterns

### Pagination

Many endpoints support pagination via query parameters:

```python
page, per_page = extract_pagination_from_request(request)[0:2]
offset = per_page * (page - 1)
limit = per_page
```

Default values:
- `per_page`: 25 (configurable)
- `page`: 1

Example request: `/database/browse?query={}&page=2&per_page=50`

Sources: [src/web_interface/components/database_routes.py:69-70]()

### Error Handling

API endpoints return errors in several ways:

1. **Error Template**: Renders `error.html` with a message
2. **Flash Messages**: Uses Flask's `flash()` for user-facing errors
3. **HTTP Status Codes**: Returns appropriate status codes (404, 400, 500, etc.)
4. **JSON Error Responses**: AJAX endpoints return JSON with error details

Example error handling pattern:
```python
except QueryConversionException as exception:
    error_message = exception.get_message()
    return render_template('error.html', message=error_message)
```

Sources: [src/web_interface/components/database_routes.py:100-106]()

### UID and Root UID Parameters

Most endpoints accept two UID parameters:

- `uid`: The UID of the file object or firmware being accessed
- `root_uid`: The UID of the root firmware object (optional, for context)

The `root_uid` is used to:
- Generate proper virtual file paths
- Provide navigation context in file trees
- Link back to parent firmware in UI

When `root_uid` is not provided, the system queries the database to find the parent firmware: [src/web_interface/components/ajax_routes.py:44-46]()

Sources: [src/web_interface/components/ajax_routes.py:29-36](), [src/web_interface/components/compare_routes.py:127-133]()

## Query Formats and Syntax

### MongoDB-Style Query Syntax

FACT's advanced search uses MongoDB-style query operators that are converted to SQL internally:

| Operator | Description | Example |
|----------|-------------|---------|
| `$in` | Match any value in array | `{"device_class": {"$in": ["Router", "NAS"]}}` |
| `$like` | Partial string match (SQL LIKE) | `{"file_name": {"$like": "kernel"}}` |
| `$regex` | Regular expression match | `{"release_date": {"$regex": "2023-.*"}}` |
| `$or` | Logical OR of multiple conditions | `{"$or": {"sha256": "abc...", "file_name": "test"}}` |
| `$overlap` | Array intersection | `{"firmware_tags": {"$overlap": ["CVE", "backdoor"]}}` |

Example query:
```json
{
  "vendor": {"$in": ["D-Link", "TP-Link"]},
  "device_class": "Router",
  "processed_analysis.file_hashes.sha256": "abc123...",
  "firmware_tags": {"$overlap": ["CVE-2023-1234"]}
}
```

Sources: [src/web_interface/components/database_routes.py:212-226]()

### GraphQL Queries

GraphQL queries are submitted to `/database/graphql` with two components:

1. **where**: GraphQL-style filter conditions
2. **table**: Database table to query (`firmware_entry`, `file_object_entry`, `analysis_entry`)

Example GraphQL where clause:
```json
{
  "vendor": {"_ilike": "%cisco%"},
  "firmware_files_table": {
    "file_object": {
      "analyses": {
        "plugin": {"_eq": "cve_lookup"},
        "result": {"_contains": {"CVE-2023-1234": {}}}
      }
    }
  }
}
```

The GraphQL endpoint proxies requests to Hasura at `/graphql` [src/web_interface/components/database_routes.py:397-426](), adding authentication headers automatically.

Sources: [src/web_interface/components/database_routes.py:361-394]()

### Binary Search (YARA) Rules

YARA rules can be submitted as:
- File upload via `multipart/form-data`
- Text content in `textarea` form field

Example YARA rule:
```yara
rule find_crypto_keys {
    strings:
        $rsa_start = "-----BEGIN RSA PRIVATE KEY-----"
        $ssh_start = "-----BEGIN OPENSSH PRIVATE KEY-----"
    condition:
        any of them
}
```

The backend validates YARA syntax and returns compilation errors if invalid. Pre-compiled YARA rules are not supported.

Sources: [src/web_interface/components/database_routes.py:273-290](), [src/web_interface/components/database_routes.py:293-301]()

## Response Formats

### JSON Responses

AJAX endpoints return JSON responses using Flask's `jsonify()`:

**File Tree Children** [src/web_interface/components/ajax_routes.py:29-36]():
```json
[
  {
    "text": "lib/libc.so.6",
    "id": "abc123...",
    "type": "default",
    "children": true,
    "a_attr": {"href": "/analysis/abc123.../rootuid"}
  },
  ...
]
```

**System Stats** [src/web_interface/components/ajax_routes.py:131-141]():
```json
{
  "backend_cpu_percentage": "15.2%",
  "number_of_running_analyses": 3
}
```

**System Health** [src/web_interface/components/ajax_routes.py:144-149]():
```json
{
  "systemHealth": {
    "backend": {...},
    "frontend": {...},
    "database": {...}
  },
  "analysisStatus": {
    "current_analyses": [...],
    "recently_finished_analyses": [...]
  }
}
```

Sources: [src/web_interface/components/ajax_routes.py:27-157]()

### HTML Responses

Most non-AJAX endpoints return rendered HTML templates using `render_template()`. The templates use Jinja2 syntax with 60+ custom filters for data transformation (see [Jinja Filters and Data Transformation](#4.5)).

### Binary Responses

Download endpoints return binary data with appropriate headers:

```python
response = make_response(binary_data)
response.headers['Content-Disposition'] = f'attachment; filename={file_name}'
response.headers['Content-Type'] = mime_type
return response
```

Sources: [src/web_interface/components/io_routes.py:72-85]()

## Integration with Backend Services

### InterCom Communication

API endpoints communicate with the backend via `InterComFrontEndBinding`, which uses Redis-based message passing:

```mermaid
graph LR
    subgraph "Frontend API Routes"
        PostUpload["/upload<br/>POST endpoint"]
        DownloadBinary["/download/&lt;uid&gt;<br/>GET endpoint"]
        StartCompare["/compare<br/>GET endpoint"]
        BinarySearch["/database/binary_search<br/>POST endpoint"]
    end
    
    subgraph "InterComFrontEndBinding"
        AddTask["add_analysis_task(fw)"]
        GetBinary["get_binary_and_filename(uid)"]
        AddCompare["add_compare_task(compare_id)"]
        AddBinarySearch["add_binary_search_request(rules)"]
    end
    
    subgraph "Redis Queues"
        AnalysisQueue["analysis_task queue"]
        CompareQueue["compare_task queue"]
        BinarySearchQueue["binary_search_task queue"]
        ResponseKeys["Response keys:<br/>task_id → result"]
    end
    
    PostUpload --> AddTask
    AddTask --> AnalysisQueue
    
    DownloadBinary --> GetBinary
    GetBinary --> ResponseKeys
    
    StartCompare --> AddCompare
    AddCompare --> CompareQueue
    
    BinarySearch --> AddBinarySearch
    AddBinarySearch --> BinarySearchQueue
```

**Task Submission**: Routes submit tasks to Redis queues:
- `add_analysis_task(fw)` - Submit firmware for analysis [src/web_interface/components/io_routes.py:37]()
- `add_compare_task(comparison_id, force=False)` - Submit comparison [src/web_interface/components/compare_routes.py:94]()
- `add_binary_search_request(yara_rules, firmware_uid)` - Submit YARA search [src/web_interface/components/database_routes.py:283]()

**Result Retrieval**: Routes retrieve data from backend via InterCom:
- `get_binary_and_filename(uid)` - Get file binary [src/web_interface/components/io_routes.py:78]()
- `get_repacked_binary_and_file_name(uid)` - Get TAR archive [src/web_interface/components/io_routes.py:76]()
- `get_binary_search_result(request_id)` - Get YARA results [src/web_interface/components/database_routes.py:312]()
- `get_file_diff(uid_pair)` - Get text file diff [src/web_interface/components/compare_routes.py:190]()

**Plugin Information**: Routes query available plugins:
- `get_available_analysis_plugins()` - List plugins with metadata [src/web_interface/components/io_routes.py:48]()

Sources: [src/web_interface/components/io_routes.py:24-146](), [src/web_interface/components/database_routes.py:273-342](), [src/web_interface/components/compare_routes.py:77-95]()

### Database Interfaces

API routes access the database through specialized interfaces:

- `FrontEndDbInterface` (read-only): Generic search, file trees, HIDs, summaries
- `EditingDbInterface` (writes): Comments, search cache
- `ComparisonDbInterface`: Comparison results
- `StatsDbViewer`: Aggregated statistics
- `AdminDbInterface`: Destructive operations (delete firmware)

Each route component receives database interface instances via dependency injection in the `ComponentBase` constructor.

Sources: [src/web_interface/components/database_routes.py:91-111](), [src/web_interface/components/compare_routes.py:36-39](), [src/web_interface/components/statistic_routes.py:14-27]()

## Testing the API

### Test Examples

The codebase includes acceptance tests demonstrating API usage:

**Upload and Download**: [src/test/acceptance/test_io_routes.py:25-71]()
- Tests radare2 integration endpoint
- Tests IDA database download
- Tests PDF report generation
- Verifies proper error handling for missing UIDs

**Comparison**: [src/test/unit/web_interface/test_app_compare.py:6-50]()
- Tests adding/removing firmwares from comparison basket
- Tests comparison task submission
- Tests force re-comparison
- Verifies comparison result display

**Text File Comparison**: [src/test/unit/web_interface/test_app_comparison_text_files.py:37-65]()
- Tests text file diff generation
- Validates MIME type checking
- Ensures analysis completion before comparison

Sources: [src/test/acceptance/test_io_routes.py:1-72](), [src/test/unit/web_interface/test_app_compare.py:1-50](), [src/test/unit/web_interface/test_app_comparison_text_files.py:1-66]()

---

