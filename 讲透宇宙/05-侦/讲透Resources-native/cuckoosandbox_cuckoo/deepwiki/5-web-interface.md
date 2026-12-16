<!-- source: DeepWiki mcp.deepwiki.com · repo cuckoosandbox/cuckoo · page 5 Web Interface · fetched 2026-11-16 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [cuckoo/auxiliary/mitm.py](cuckoo/auxiliary/mitm.py)
- [cuckoo/auxiliary/replay.py](cuckoo/auxiliary/replay.py)
- [cuckoo/private/cwd/conf/auxiliary.conf](cuckoo/private/cwd/conf/auxiliary.conf)
- [cuckoo/private/cwd/conf/virtualbox.conf](cuckoo/private/cwd/conf/virtualbox.conf)
- [cuckoo/web/analysis/urls.py](cuckoo/web/analysis/urls.py)
- [cuckoo/web/controllers/analysis/control/__init__.py](cuckoo/web/controllers/analysis/control/__init__.py)
- [cuckoo/web/controllers/analysis/control/api.py](cuckoo/web/controllers/analysis/control/api.py)
- [cuckoo/web/controllers/analysis/control/routes.py](cuckoo/web/controllers/analysis/control/routes.py)
- [cuckoo/web/src/handlebars/control-simple-select.hbs](cuckoo/web/src/handlebars/control-simple-select.hbs)
- [cuckoo/web/src/handlebars/control-toggle-list.hbs](cuckoo/web/src/handlebars/control-toggle-list.hbs)
- [cuckoo/web/src/handlebars/control-top-select.hbs](cuckoo/web/src/handlebars/control-top-select.hbs)
- [cuckoo/web/src/handlebars/dashboard-table.hbs](cuckoo/web/src/handlebars/dashboard-table.hbs)
- [cuckoo/web/src/handlebars/submission-file-detail.hbs](cuckoo/web/src/handlebars/submission-file-detail.hbs)
- [cuckoo/web/src/handlebars/submission-selection-list.hbs](cuckoo/web/src/handlebars/submission-selection-list.hbs)
- [cuckoo/web/src/handlebars/submission-task-table-body.hbs](cuckoo/web/src/handlebars/submission-task-table-body.hbs)
- [cuckoo/web/src/scripts/app.js](cuckoo/web/src/scripts/app.js)
- [cuckoo/web/src/scripts/submission/components/Analysis.js](cuckoo/web/src/scripts/submission/components/Analysis.js)
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js](cuckoo/web/src/scripts/submission/components/DnDUpload.js)
- [cuckoo/web/src/scripts/submission/components/FileTree.js](cuckoo/web/src/scripts/submission/components/FileTree.js)
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js](cuckoo/web/src/scripts/submission/components/InterfaceControllers.js)
- [cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js](cuckoo/web/src/scripts/submission/components/SubmissionTaskTable.js)
- [cuckoo/web/src/scripts/submission/submission.js](cuckoo/web/src/scripts/submission/submission.js)
- [cuckoo/web/src/scss/components/_cuckoo-filetree.scss](cuckoo/web/src/scss/components/_cuckoo-filetree.scss)
- [cuckoo/web/src/scss/components/_dashboard.scss](cuckoo/web/src/scss/components/_dashboard.scss)
- [cuckoo/web/src/scss/components/_flex-form.scss](cuckoo/web/src/scss/components/_flex-form.scss)
- [cuckoo/web/src/scss/components/_flex-grid.scss](cuckoo/web/src/scss/components/_flex-grid.scss)
- [cuckoo/web/src/scss/components/_table.scss](cuckoo/web/src/scss/components/_table.scss)
- [cuckoo/web/src/scss/main.scss](cuckoo/web/src/scss/main.scss)
- [cuckoo/web/static/css/main.css](cuckoo/web/static/css/main.css)
- [cuckoo/web/static/js/cuckoo/app.js](cuckoo/web/static/js/cuckoo/app.js)
- [cuckoo/web/static/js/cuckoo/submission.js](cuckoo/web/static/js/cuckoo/submission.js)
- [cuckoo/web/static/js/handlebars-templates.js](cuckoo/web/static/js/handlebars-templates.js)
- [cuckoo/web/templates/analysis/pending.html](cuckoo/web/templates/analysis/pending.html)
- [cuckoo/web/templates/dashboard/index.html](cuckoo/web/templates/dashboard/index.html)
- [cuckoo/web/templates/submission/postsubmit.html](cuckoo/web/templates/submission/postsubmit.html)
- [tests/test_web.py](tests/test_web.py)

</details>



The Web Interface of Cuckoo Sandbox provides a user-friendly way to interact with the system through a browser. It facilitates sample submission, analysis configuration, results viewing, and system monitoring. This document covers the architecture, components, features, and workflows of the web interface.

## Architecture Overview

The Cuckoo Web Interface is built on Django and consists of several interconnected components that work together to provide a seamless user experience.

```mermaid
graph TD
    subgraph "Web Interface Components"
        WebUI["Web UI"]
        RestAPI["REST API"]
        TemplateEngine["Django Template Engine"]
        Controllers["Controllers"]
        StaticAssets["Static Assets<br>(JS/CSS)"]
    end
    
    subgraph "Core Interfaces"
        SubmissionInterface["Submission Interface"]
        AnalysisInterface["Analysis Interface"]
        RDPInterface["Remote Control Interface"]
        DashboardInterface["Dashboard"]
    end
    
    subgraph "Backend Integration"
        CoreAPI["Cuckoo Core API"]
        Database[(Database)]
        StorageSystem["File Storage"]
    end
    
    WebUI --> TemplateEngine
    WebUI --> StaticAssets
    WebUI --> Controllers
    RestAPI --> Controllers
    
    Controllers --> CoreAPI
    Controllers --> Database
    Controllers --> StorageSystem
    
    SubmissionInterface --> WebUI
    AnalysisInterface --> WebUI
    RDPInterface --> WebUI
    DashboardInterface --> WebUI
```

Sources:
- [cuckoo/web/analysis/urls.py:1-17]()
- [cuckoo/web/controllers/analysis/control/api.py:1-50]()
- [cuckoo/web/static/js/cuckoo/app.js:1-30]()
- [cuckoo/web/src/scripts/app.js:1-30]()

## Component Structure

The Web Interface is organized into distinct but interrelated modules that handle different aspects of the user interaction.

```mermaid
classDiagram
    class AnalysisRoutes {
        +recent()
        +redirect_default(task_id)
        +detail(request, task_id, category)
        +export(task_id)
    }
    
    class SubmissionRoutes {
        +index()
        +presubmit(submit_id)
        +postsubmit(submit_id)
        +submit_manager()
    }
    
    class ControlApi {
        +tunnel(request, task_id)
        +store_screenshots(request, task_id, body)
        +get_report(task_id)
    }
    
    class AnalysisInterface {
        -filetree
        -form
        -dndupload
        +initialise()
        +getData()
    }
    
    class FileTree {
        +draw()
        +serialize()
        +detailView()
    }
    
    class CuckooWeb {
        +csrf_token()
        +api_post()
        +submit_url()
        +toggle_page_freeze()
    }
    
    AnalysisRoutes --> ControlApi: uses
    SubmissionRoutes --> AnalysisInterface: initializes
    AnalysisInterface --> FileTree: contains
    AnalysisRoutes --> CuckooWeb: leverages
    SubmissionRoutes --> CuckooWeb: leverages
```

Sources:
- [cuckoo/web/controllers/analysis/routes.py]()
- [cuckoo/web/controllers/submission/routes.py]()
- [cuckoo/web/controllers/analysis/control/api.py:30-215]()
- [cuckoo/web/src/scripts/submission/components/Analysis.js:1-30]()
- [cuckoo/web/src/scripts/submission/components/FileTree.js:1-50]()
- [cuckoo/web/static/js/cuckoo/app.js:18-100]()

## Key Features

### 1. Dashboard

The dashboard provides an overview of the system status, recent analyses, and quick access to common functions.

| Feature | Description |
|---------|-------------|
| System Information | Displays CPU, memory, and disk usage statistics |
| Recent Analyses | Shows recently submitted samples and their status |
| Quick Submit | Provides quick access to file/URL submission |
| Version Information | Shows current Cuckoo version and update status |

Sources:
- [cuckoo/web/templates/dashboard/index.html:1-105]()
- [cuckoo/web/src/scss/components/_dashboard.scss:1-50]()

### 2. Submission Interface

The submission interface allows users to upload samples for analysis and configure analysis options.

```mermaid
sequenceDiagram
    participant User
    participant SubmissionUI as "Submission UI"
    participant DnDUpload as "DnDUpload"
    participant FileTree as "FileTree"
    participant SubmitAPI as "Submit API"
    participant CoreSystem as "Cuckoo Core"
    
    User->>SubmissionUI: Access submit page
    SubmissionUI->>User: Show file upload interface
    
    User->>DnDUpload: Upload file(s)
    DnDUpload->>SubmitAPI: presubmit(files)
    SubmitAPI->>SubmissionUI: Return submit_id
    
    SubmissionUI->>FileTree: Initialize with submit_id
    FileTree->>SubmitAPI: Get file structure
    SubmitAPI->>FileTree: Return file details
    
    FileTree->>SubmissionUI: Display file tree
    User->>SubmissionUI: Configure analysis options
    
    User->>SubmissionUI: Click "Analyze"
    SubmissionUI->>SubmitAPI: Submit analysis request
    SubmitAPI->>CoreSystem: Create analysis tasks
    
    SubmitAPI->>SubmissionUI: Return task IDs
    SubmissionUI->>User: Redirect to post-submit page
```

Sources:
- [cuckoo/web/src/scripts/submission/submission.js:1-100]()
- [cuckoo/web/static/js/cuckoo/submission.js:1-50]()
- [cuckoo/web/src/scripts/submission/components/DnDUpload.js:1-60]()
- [cuckoo/web/src/scripts/submission/components/FileTree.js:1-100]()

#### Analysis Configuration Options

The submission interface provides extensive configuration options:

| Option Category | Available Settings |
|-----------------|-------------------|
| Package | Execution environment (exe, doc, pdf, etc.) |
| Machine | Virtual machine selection |
| Network Routing | Internet, tor, VPN, InetSim, drop |
| Analysis Options | Timeout, process memory dump, human interaction simulation |
| Priority | Low, medium, high |

Sources:
- [cuckoo/web/src/scripts/submission/submission.js:27-60]()
- [cuckoo/web/src/scripts/submission/components/InterfaceControllers.js:1-50]()

### 3. Analysis Results Interface

The analysis results interface displays comprehensive information about completed analyses, including process behavior, network activity, and static analysis results.

```mermaid
graph TD
    subgraph "Analysis Results View"
        Summary["Summary View"]
        Static["Static Analysis"]
        Behavior["Behavioral Analysis"]
        Network["Network Analysis"]
        Memory["Memory Analysis"]
        Screenshots["Screenshots"]
        Dropped["Dropped Files"]
    end
    
    subgraph "Specialized Components"
        ProcessTree["Process Tree Viewer"]
        NetworkPackets["Network Packet Analysis"]
        HTTPRequests["HTTP Requests Viewer"]
        SignatureMatches["Signature Matches"]
    end
    
    Summary --> Static
    Summary --> Behavior
    Summary --> Network
    Summary --> Memory
    Summary --> Screenshots
    Summary --> Dropped
    
    Behavior --> ProcessTree
    Network --> NetworkPackets
    Network --> HTTPRequests
    Summary --> SignatureMatches
```

Sources:
- [cuckoo/web/controllers/analysis/routes.py]()
- [tests/test_web.py:462-543]()

### 4. Remote Control Interface

The remote control feature allows users to interact with the guest VM during analysis through a browser-based interface.

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant ControlAPI as "Control API"
    participant Guacamole as "Guacamole Client"
    participant VM as "Virtual Machine"
    
    User->>WebUI: Access control panel
    WebUI->>ControlAPI: Check if control enabled
    ControlAPI->>WebUI: Confirm availability
    
    User->>WebUI: Request connection
    WebUI->>ControlAPI: tunnel(connect)
    ControlAPI->>Guacamole: Create connection
    Guacamole->>VM: Establish connection
    
    ControlAPI->>WebUI: Return connection ID
    
    loop Interactive Session
        User->>WebUI: Send input
        WebUI->>ControlAPI: tunnel(write)
        ControlAPI->>Guacamole: Forward input
        Guacamole->>VM: Send to VM
        
        VM->>Guacamole: Return display updates
        Guacamole->>ControlAPI: Forward updates
        ControlAPI->>WebUI: tunnel(read)
        WebUI->>User: Update display
    end
    
    User->>WebUI: End session
    WebUI->>ControlAPI: Close connection
```

Sources:
- [cuckoo/web/controllers/analysis/control/api.py:37-215]()
- [cuckoo/web/controllers/analysis/control/routes.py:14-30]()
- [tests/test_web.py:58-162]()

### 5. API Interface

The web interface provides a RESTful API for programmatic interaction with Cuckoo.

| Endpoint Category | Purpose |
|-------------------|---------|
| Submit API | Create new analysis tasks |
| Analysis API | Retrieve analysis results |
| Task API | Manage and query tasks |
| File API | Download samples and generated artifacts |
| Control API | Interact with running analyses |

Sources:
- [cuckoo/web/controllers/analysis/api.py]()
- [cuckoo/web/controllers/submission/api.py]()
- [cuckoo/web/controllers/analysis/control/api.py:77-129]()

## Frontend Technologies

The web interface uses modern frontend technologies for a responsive and interactive user experience.

| Technology | Purpose |
|------------|---------|
| Django | Web framework for server-side rendering |
| jQuery | JavaScript library for DOM manipulation |
| Handlebars | Templating engine for client-side rendering |
| SCSS | CSS preprocessor for styling |
| FontAwesome | Icon toolkit |
| Chart.js | Visualization of analysis data |
| Bootstrap components | UI framework for responsive design |

Sources:
- [cuckoo/web/static/js/handlebars-templates.js:1-50]()
- [cuckoo/web/src/scss/main.scss:1-109]()
- [cuckoo/web/static/css/main.css:1-70]()
- [cuckoo/web/static/js/cuckoo/app.js:18-100]()

## User Workflows

### Sample Submission Workflow

```mermaid
stateDiagram-v2
    [*] --> Dashboard
    Dashboard --> SubmitPage: Click "Submit"
    SubmitPage --> FileUpload: Drop files or upload
    FileUpload --> PreSubmit: Files processed
    PreSubmit --> ConfigurationPage: Files listed
    ConfigurationPage --> ConfigOptions: Select options
    ConfigOptions --> SubmitAnalysis: Click "Analyze"
    SubmitAnalysis --> Processing: Processing submission
    Processing --> PostSubmit: Tasks created
    PostSubmit --> TaskTracking: Monitor progress
    TaskTracking --> AnalysisResults: Tasks complete
    AnalysisResults --> [*]
```

Sources:
- [cuckoo/web/templates/submission/postsubmit.html:1-54]()
- [cuckoo/web/src/scripts/submission/submission.js:599-621]()

### Analysis Results Workflow

```mermaid
stateDiagram-v2
    [*] --> Dashboard
    Dashboard --> RecentAnalyses: Click "Recent"
    RecentAnalyses --> AnalysisDetails: Select analysis
    
    AnalysisDetails --> SummaryView: Default view
    
    SummaryView --> StaticAnalysis: Click "Static"
    SummaryView --> BehaviorAnalysis: Click "Behavior"
    SummaryView --> NetworkAnalysis: Click "Network"
    SummaryView --> MemoryAnalysis: Click "Memory"
    SummaryView --> ScreenshotsView: Click "Screenshots"
    SummaryView --> DroppedFiles: Click "Dropped Files"
    
    StaticAnalysis --> AnalysisDetails
    BehaviorAnalysis --> AnalysisDetails
    NetworkAnalysis --> AnalysisDetails
    MemoryAnalysis --> AnalysisDetails
    ScreenshotsView --> AnalysisDetails
    DroppedFiles --> AnalysisDetails
    
    AnalysisDetails --> [*]
```

Sources:
- [cuckoo/web/analysis/urls.py:18-67]()
- [tests/test_web.py:462-500]()

## Common Problems and Solutions

| Problem | Solution |
|---------|----------|
| File upload fails | Check file size limits and CSRF token configuration |
| Analysis shows as pending indefinitely | Check Cuckoo processing daemon status |
| Remote control not available | Ensure Guacamole is configured and enabled in configuration |
| API returns CSRF errors | Include X-CSRFToken header in requests |
| Analysis results not showing | Verify task status and check for processing errors |

Sources:
- [cuckoo/web/static/js/cuckoo/app.js:41-70]()
- [cuckoo/web/controllers/analysis/control/api.py:132-160]()
- [tests/test_web.py:719-738]()

## Integration with Cuckoo Core

The web interface interacts with the Cuckoo core components through a well-defined API and database integration.

```mermaid
graph TD
    subgraph "Web Interface"
        WebUI["Web UI"]
        WebAPI["Web API Controllers"]
    end
    
    subgraph "Cuckoo Core"
        TaskDB[(Task Database)]
        ProcessModules["Processing Modules"]
        SubmitManager["Submit Manager"]
        AnalysisManager["Analysis Manager"]
    end
    
    WebUI -->|"User Actions"| WebAPI
    WebAPI -->|"Create Tasks"| SubmitManager
    WebAPI -->|"Query Results"| TaskDB
    WebAPI -->|"Control Analysis"| AnalysisManager
    
    SubmitManager -->|"Store Tasks"| TaskDB
    AnalysisManager -->|"Update Status"| TaskDB
    ProcessModules -->|"Store Results"| TaskDB
    
    TaskDB -->|"Retrieve Analysis"| WebAPI
    WebAPI -->|"Render Results"| WebUI
```

Sources:
- [cuckoo/web/src/scripts/submission/submission.js:620-630]()
- [cuckoo/web/controllers/analysis/control/api.py:24-36]()
- [cuckoo/web/controllers/analysis/routes.py]()

## Conclusion

The Cuckoo Sandbox Web Interface provides a comprehensive, user-friendly front-end for interacting with the malware analysis system. Its modular design facilitates sample submission, analysis configuration, and result visualization while offering programmatic access through its REST API.

For more detailed information about specific components:
- For submission options, see the Submission Interface page
- For analysis reports structure, see the Analysis Reports page
- For remote control capabilities, see the Remote Control Feature page
- For API documentation, see the Web API page

---

