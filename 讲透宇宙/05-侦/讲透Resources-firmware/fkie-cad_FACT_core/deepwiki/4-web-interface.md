<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 4 Web Interface · fetched 2026-11-16 -->

# Web Interface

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



The Web Interface is the primary user interaction point of the FACT (Firmware Analysis and Comparison Tool) system. It provides a browser-based interface for uploading firmware, viewing analysis results, comparing firmware samples, searching the database, and monitoring system health.

For information about the REST API that provides programmatic access to FACT functionality, see [REST API](#8).

## Architecture Overview

The Web Interface is built using Flask, a Python web framework, with Jinja2 templating for rendering dynamic HTML content. It serves as the bridge between users and FACT's backend services.

```mermaid
graph TD
    User([User]) --- WebUI[Web Interface]
    
    subgraph "Presentation Layer"
        WebUI --- Routes[Route Components]
        Routes --- Templates[Jinja2 Templates]
        Routes --- StaticAssets[Static Assets]
    end
    
    subgraph "Application & Processing Layers"
        Routes --- FrontendService[Frontend Service]
        FrontendService <--> InterCom[InterCom Service]
        InterCom <--> BackendService[Backend Service]
        InterCom <--> DatabaseService[Database Service]
    end
    
    BackendService --- Scheduler[Scheduler]
    Scheduler --- Analysis[Analysis System]
    Scheduler --- Unpacking[Unpacking System]
    Scheduler --- Comparison[Comparison System]
```

Sources: 
- [src/web_interface/components/analysis_routes.py:42-135]()
- [src/web_interface/templates/base.html:1-244]()

## Core Route Components

The Web Interface is organized into several route components, each responsible for handling specific functionality:

```mermaid
classDiagram
    class ComponentBase {
        intercom
        db
        status
    }
    
    ComponentBase <|-- AnalysisRoutes
    ComponentBase <|-- DatabaseRoutes
    ComponentBase <|-- CompareRoutes
    ComponentBase <|-- AjaxRoutes
    ComponentBase <|-- IORoutes
    ComponentBase <|-- MiscellaneousRoutes
    ComponentBase <|-- StatisticRoutes
    
    class AnalysisRoutes {
        show_analysis()
        start_single_file_analysis()
        get_update_analysis()
        post_update_analysis()
        show_elf_dependency_graph()
    }
    
    class DatabaseRoutes {
        browse_database()
        show_basic_search()
        start_advanced_search()
        start_binary_search()
        get_binary_search_results()
        start_quick_search()
        get_graphql()
    }
    
    class CompareRoutes {
        show_compare_result()
        start_compare()
        add_to_compare_basket()
        compare_text_files()
    }
    
    class AjaxRoutes {
        ajax_get_tree_children()
        ajax_get_tree_root()
        ajax_get_binary()
        ajax_get_hex_preview()
        ajax_get_summary()
        get_system_stats()
        get_system_health_update()
        cancel_analysis()
    }
    
    class IORoutes {
        post_upload()
        get_upload()
        download_binary()
        download_tar()
        download_pdf_report()
        show_radare()
    }
    
    class MiscellaneousRoutes {
        show_home()
        show_about()
        post_comment()
        delete_comment()
        delete_firmware()
        find_missing_analyses()
        show_logs()
    }
    
    class StatisticRoutes {
        show_statistics()
        show_system_health()
        show_plugin_page()
    }
```

Sources:
- [src/web_interface/components/analysis_routes.py:42-97]()
- [src/web_interface/components/database_routes.py:48-394]()
- [src/web_interface/components/compare_routes.py:28-206]()
- [src/web_interface/components/ajax_routes.py:27-156]()
- [src/web_interface/components/io_routes.py:24-145]()
- [src/web_interface/components/miscellaneous_routes.py:22-119]()
- [src/web_interface/components/statistic_routes.py:11-77]()

## Base Template and Layout

All pages in the Web Interface extend a common base template that provides consistent navigation, styling, and functionality.

```mermaid
graph TD
    Base["base.html (Common Layout)"] --> Navigation["Navigation Bar"]
    Base --> FlashMessages["Flash Messages"]
    Base --> Content["Content Block"]
    Base --> Footer["Footer"]
    Base --> Feedback["Feedback Modal"]
    
    Navigation --> Home["Home"]
    Navigation --> Database["Database Dropdown"]
    Navigation --> Upload["Upload"]
    Navigation --> Info["Info Dropdown"]
    Navigation --> Feedback["Feedback"]
    Navigation --> Admin["Admin Dropdown"]
    Navigation --> User["User Dropdown (if logged in)"]
    Navigation --> DarkMode["Dark Mode Toggle"]
    Navigation --> QuickSearch["Quick Search"]
    
    Database --> BrowseFirmware["Browse Firmware"]
    Database --> BrowseCompares["Browse Compares"]
    Database --> BasicSearch["Basic Search"]
    Database --> AdvancedSearch["Advanced Search"]
    Database --> GraphQLSearch["GraphQL Search"]
    Database --> BinarySearch["Binary Pattern Search"]
    
    Info --> Statistics["Statistics"]
    Info --> System["System Health"]
    Info --> Plugins["Plugins"]
    Info --> RestAPI["REST API Documentation"]
    
    Admin --> ManageUsers["Manage Users"]
    Admin --> MissingAnalyses["Find Missing Analyses"]
    Admin --> Logs["Logs"]
```

Sources:
- [src/web_interface/templates/base.html:1-244]()
- [src/web_interface/static/css/base.css:1-330]()

## Key User Interfaces

### Analysis View

The Analysis View is the central interface for examining firmware analysis results. It provides a comprehensive view of a firmware or file, including its metadata, analysis results, and file structure.

```mermaid
graph TD
    subgraph "Analysis View Layout"
        Header["Header Section (UID, HID, Tags)"]
        ButtonToolbar["Button Toolbar"]
        FileTree["File Tree Navigation"]
        AnalysisPlugins["Analysis Plugins List"]
        AnalysisResults["Analysis Results Display"]
        Preview["File Preview Section"]
        Comments["Comments Section"]
    end
    
    ButtonToolbar --> DownloadButtons["Download Options"]
    ButtonToolbar --> AnalysisButtons["Analysis Actions"]
    ButtonToolbar --> AdminButtons["Admin Actions"]
    ButtonToolbar --> CompareButtons["Comparison Options"]
    
    DownloadButtons --> RawDownload["Download Raw File"]
    DownloadButtons --> TarDownload["Download as TAR"]
    DownloadButtons --> PDFDownload["Download Report as PDF"]
    
    AnalysisButtons --> RadareView["Radare View"]
    AnalysisButtons --> DependencyGraph["Dependency Graph"]
    AnalysisButtons --> UpdateAnalysis["Update Analysis"]
    AnalysisButtons --> YARASearch["YARA Search"]
    
    AdminButtons --> RedoAnalysis["Redo Analysis"]
    AdminButtons --> DeleteFirmware["Delete Firmware"]
    
    CompareButtons --> AddToComparison["Add to Comparison"]
    CompareButtons --> ViewComparisonList["View Comparison List"]
    
    FileTree --> TreeSearch["Tree Search"]
    FileTree --> FileNodes["File Nodes"]
    
    AnalysisResults --> PluginSelect["Plugin Selection"]
    AnalysisResults --> ResultDisplay["Result Content"]
    AnalysisResults --> IncludedFilesSummary["Included Files Summary"]
    
    Preview --> HexView["Hex View"]
    Preview --> TextView["Text View"]
    Preview --> ImageView["Image View"]
    
    Comments --> AddComment["Add Comment Form"]
    Comments --> CommentList["Comment List"]
```

Sources:
- [src/web_interface/templates/show_analysis.html:1-551]()
- [src/web_interface/components/analysis_routes.py:48-97]()

### Database Browsing and Searching

FACT provides multiple ways to search and browse the firmware database:

| Search Type | Description | Key Features |
|-------------|-------------|--------------|
| Basic Search | Simple search interface for common queries | Search by filename, vendor, device, hash |
| Advanced Search | JSON-based query interface for complex searches | Full MongoDB query syntax |
| Binary Pattern Search | Search for binary patterns using YARA rules | Upload YARA file or enter rules in text area |
| GraphQL Search | Advanced structured querying | Complex queries with relationships |
| Quick Search | Simple search from any page | Search by filename, vendor, device, hash, or tags |

```mermaid
flowchart TD
    User([User]) --> SearchType["Select Search Type"]
    SearchType --> BasicSearch["Basic Search"]
    SearchType --> AdvancedSearch["Advanced Search"]
    SearchType --> BinarySearch["Binary Pattern Search"]
    SearchType --> GraphQLSearch["GraphQL Search"]
    
    BasicSearch --> BasicForm["Enter search criteria"]
    BasicForm --> ExecuteBasic["Execute search"]
    
    AdvancedSearch --> AdvancedForm["Enter JSON query"]
    AdvancedForm --> ExecuteAdvanced["Execute search"]
    
    BinarySearch --> YARAForm["Enter YARA rules"]
    YARAForm --> ExecuteYARA["Execute search"]
    
    GraphQLSearch --> GraphQLForm["Enter GraphQL query"]
    GraphQLForm --> ExecuteGraphQL["Execute search"]
    
    ExecuteBasic --> Results["View Results"]
    ExecuteAdvanced --> Results
    ExecuteYARA --> Results
    ExecuteGraphQL --> Results
    
    Results --> ViewAnalysis["View Analysis"]
```

Sources:
- [src/web_interface/components/database_routes.py:66-127]()
- [src/web_interface/components/database_routes.py:236-250]()
- [src/web_interface/components/database_routes.py:252-265]()
- [src/web_interface/components/database_routes.py:267-394]()

### Firmware Comparison

The comparison feature allows users to compare multiple firmware samples or individual files:

```mermaid
flowchart TD
    Start["Start Comparison"] --> SelectItems["Select items to compare"]
    SelectItems --> AddToBasket["Add to comparison basket"]
    AddToBasket --> ViewBasket["View comparison basket"]
    ViewBasket --> StartComparison["Start comparison"]
    StartComparison --> Processing["Processing comparison"]
    Processing --> ViewResults["View comparison results"]
    
    SelectItems --> TextFileCompare["Select text files for comparison"]
    TextFileCompare --> ViewTextDiff["View text diff"]
```

Sources:
- [src/web_interface/components/compare_routes.py:32-53]()
- [src/web_interface/components/compare_routes.py:76-95]()
- [src/web_interface/components/compare_routes.py:126-168]()

### System Health Monitoring

The System Health page provides real-time monitoring of FACT system components:

```mermaid
graph TD
    SystemHealth["System Health Dashboard"] --> ComponentCards["Component Status Cards"]
    SystemHealth --> PluginStatus["Analysis Plugin Status"]
    SystemHealth --> CurrentAnalyses["Currently Analyzed Firmware"]
    
    ComponentCards --> Frontend["Frontend Status"]
    ComponentCards --> Backend["Backend Status"] 
    ComponentCards --> Database["Database Status"]
    
    Frontend --> FrontendOS["OS Info"]
    Frontend --> FrontendPython["Python Version"]
    Frontend --> FrontendVersion["FACT Version"]
    Frontend --> FrontendCPU["CPU Status"]
    Frontend --> FrontendMemory["Memory Status"]
    Frontend --> FrontendDisk["Disk Status"]
    
    Backend --> BackendQueues["Queue Status"]
    Backend --> BackendCPU["CPU Status"]
    Backend --> BackendMemory["Memory Status"]
    Backend --> BackendDisk["Disk Status"]
    
    PluginStatus --> PluginThreads["Thread Count"]
    PluginStatus --> PluginActive["Active Tasks"]
    PluginStatus --> PluginQueue["Queue Status"]
    PluginStatus --> PluginStats["Runtime Statistics"]
    
    CurrentAnalyses --> AnalysisProgress["Analysis Progress"]
    CurrentAnalyses --> UnpackProgress["Unpacking Progress"]
    CurrentAnalyses --> PluginProgress["Plugin-specific Progress"]
```

Sources:
- [src/web_interface/templates/system_health.html:1-182]()
- [src/web_interface/static/js/system_health.js:1-274]()
- [src/web_interface/components/statistic_routes.py:30-34]()
- [src/web_interface/components/ajax_routes.py:130-156]()

## Authentication and Authorization

The Web Interface supports user authentication and role-based access control. Different routes are protected by the `@roles_accepted` decorator, which verifies that the current user has the required privileges to access the functionality.

Common privilege levels include:
- `view_analysis`: Access to view analysis results
- `submit_analysis`: Ability to submit firmware for analysis
- `compare`: Access to comparison functionality
- `basic_search`: Ability to perform basic searches
- `advanced_search`: Ability to perform advanced searches
- `pattern_search`: Access to binary pattern search
- `delete`: Permission to delete firmware and comments
- `status`: Access to statistics and system health
- `comment`: Ability to add comments
- `download`: Permission to download firmware and files

Sources:
- [src/web_interface/components/analysis_routes.py:48-49]()
- [src/web_interface/components/database_routes.py:66-67]()
- [src/web_interface/components/compare_routes.py:32-33]()

## Data Flow

The Web Interface interacts with the rest of the FACT system through the following data flow:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Web Interface
    participant Frontend as Frontend Service
    participant InterCom as InterCom Service
    participant Backend as Backend Service
    participant DB as Database Service
    
    User->>WebUI: HTTP Request
    WebUI->>Frontend: Call Frontend method
    Frontend->>InterCom: Send request via InterCom
    InterCom->>Backend: Forward to Backend (if needed)
    InterCom->>DB: Forward to Database (if needed)
    
    alt Analysis Request
        Backend->>Backend: Schedule analysis task
        Backend-->>InterCom: Acknowledge request
    else Database Query
        DB->>DB: Execute query
        DB-->>InterCom: Return results
    end
    
    InterCom-->>Frontend: Return response
    Frontend-->>WebUI: Process response
    WebUI-->>User: Render HTML response
```

Sources:
- [src/web_interface/components/analysis_routes.py:105-119]()
- [src/web_interface/components/io_routes.py:30-38]()
- [src/web_interface/components/ajax_routes.py:94-107]()

## AJAX Functionality

The Web Interface uses AJAX extensively to provide dynamic content updates without requiring full page reloads:

| AJAX Endpoint | Purpose |
|---------------|---------|
| `/ajax_tree/<uid>/<root_uid>` | Get file tree children for navigation |
| `/ajax_root/<uid>/<root_uid>` | Get root node of file tree |
| `/ajax_get_binary/<mime_type>/<uid>` | Get binary content for preview |
| `/ajax_get_hex_preview/<uid>/<offset>/<length>` | Get hex preview of binary |
| `/ajax_get_summary/<uid>/<selected_analysis>` | Get summary of included files |
| `/ajax/stats/system` | Get system statistics |
| `/ajax/system_health` | Get system health update |
| `/ajax/cancel_analysis/<root_uid>` | Cancel an ongoing analysis |

These AJAX endpoints enable a responsive user experience by fetching data asynchronously and updating parts of the page without reloading.

Sources:
- [src/web_interface/components/ajax_routes.py:28-156]()
- [src/web_interface/static/js/system_health.js:1-274]()

## File Tree Navigation

The file tree navigation allows users to explore the contents of a firmware. It displays files and directories in a hierarchical structure and supports:

- Expanding/collapsing directories
- Searching within the file tree
- Clicking to select files for analysis

The file tree is implemented using jsTree with custom styling and is loaded dynamically via AJAX to improve performance with large firmware images.

Sources:
- [src/web_interface/templates/show_analysis.html:240-266]()
- [src/web_interface/components/ajax_routes.py:28-66]()

## User Journey Example

A typical user journey through the Web Interface:

```mermaid
flowchart TD
    Start["User accesses FACT"] --> Home["Home page"]
    Home --> Upload["Upload firmware"]
    Upload --> Wait["Wait for processing"]
    Wait --> Analysis["View analysis results"]
    
    Analysis --> TreeNav["Navigate file tree"]
    TreeNav --> FileAnalysis["View file analysis"]
    
    Analysis --> PluginSelection["Select analysis plugin"]
    PluginSelection --> PluginResults["View plugin results"]
    
    Analysis --> AddComparison["Add to comparison"]
    AddComparison --> SelectMore["Select more firmware"]
    SelectMore --> StartCompare["Start comparison"]
    StartCompare --> CompareResults["View comparison results"]
    
    Analysis --> BinarySearch["Perform binary search"]
    BinarySearch --> SearchResults["View search results"]
```

## Summary

The Web Interface is a comprehensive and user-friendly interface to FACT's capabilities. It provides:

1. A structured way to browse and analyze firmware
2. Multiple methods for searching the firmware database
3. Tools for comparing firmware and files
4. System health monitoring
5. Secure access through authentication and authorization

The interface is built with modern web technologies and follows a modular design that separates concerns between different route components.

Sources:
- [src/web_interface/components/analysis_routes.py:42-251]()
- [src/web_interface/components/database_routes.py:48-426]()
- [src/web_interface/components/compare_routes.py:28-238]()
- [src/web_interface/templates/show_analysis.html:1-551]()
- [src/web_interface/templates/system_health.html:1-182]()

---

