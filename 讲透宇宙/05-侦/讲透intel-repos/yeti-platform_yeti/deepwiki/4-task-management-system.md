<!-- source: DeepWiki mcp.deepwiki.com · repo yeti-platform/yeti · page 4 Task Management System · fetched 2026-11-19 -->

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/schemas/task.py](core/schemas/task.py)
- [core/schemas/template.py](core/schemas/template.py)
- [core/taskmanager.py](core/taskmanager.py)
- [core/web/apiv2/tag.py](core/web/apiv2/tag.py)
- [core/web/apiv2/tasks.py](core/web/apiv2/tasks.py)
- [core/web/apiv2/templates.py](core/web/apiv2/templates.py)
- [plugins/analytics/public/random_analytics.py](plugins/analytics/public/random_analytics.py)
- [plugins/feeds/public/abusech_malwarebazaar.py](plugins/feeds/public/abusech_malwarebazaar.py)
- [plugins/feeds/public/abuseipdb.py](plugins/feeds/public/abuseipdb.py)
- [plugins/feeds/public/azorult-tracker.py](plugins/feeds/public/azorult-tracker.py)
- [plugins/feeds/public/cisa_kev.py](plugins/feeds/public/cisa_kev.py)
- [plugins/feeds/public/deprecated/benkowcc.py](plugins/feeds/public/deprecated/benkowcc.py)
- [plugins/feeds/public/et_open.py](plugins/feeds/public/et_open.py)
- [plugins/feeds/public/random.py](plugins/feeds/public/random.py)
- [plugins/feeds/public/threatfox.py](plugins/feeds/public/threatfox.py)
- [tests/core_tests/tasks.py](tests/core_tests/tasks.py)

</details>



## Purpose and Scope

This document describes the Task Management System in YETI, which is responsible for scheduling, executing, and managing various types of tasks including feed tasks (data ingestion), analytics tasks (data enrichment), export tasks (data reporting), and event handling tasks. The Task Management System provides a framework for both scheduled periodic tasks and on-demand one-shot operations.

For information on specific task types like Feed Tasks, see [Feed Tasks](#4.1), and for Analytics Tasks, see [Analytics Tasks](#4.2).

## System Architecture

The Task Management System consists of several key components that work together to register, schedule, execute, and monitor tasks in the YETI platform.

```mermaid
graph TD
    subgraph "Task Management System"
        TaskManager["Task Manager<br>(Core Registry)"]
        TaskScheduler["Task Scheduler<br>(Celery Beat)"]
        TaskWorker["Task Workers<br>(Celery Workers)"]
    end
    
    Client["Client (Web UI/API)"] -->|"POST /api/v2/tasks/{task_name}/run"| API["API Layer"]
    API -->|"run_task.delay(task_name, params)"| TaskScheduler
    
    TaskManager -->|"register_task(TaskClass)"| TaskRegistry["Task Registry<br>(In-memory + Database)"]
    TaskManager <-->|"load_task(name)"| Database[(ArangoDB)]
    
    TaskScheduler -->|"Schedule periodic tasks"| TaskQueue[(Task Queue<br>(Redis))]
    TaskQueue -->|"Consume tasks"| TaskWorker
    
    TaskWorker -->|"Execute task"| TaskExecution["Task Execution"]
    TaskExecution -->|"Update task status"| Database
    
    TaskExecution -->|"FeedTask"| ExternalSources["External Threat<br>Intelligence Sources"]
    TaskExecution -->|"AnalyticsTask"| Database
    TaskExecution -->|"ExportTask"| FileStorage["File Storage<br>(Templates & Exports)"]
    TaskExecution -->|"EventTask"| EventQueue["Event Queue"]
```

Sources: [core/taskmanager.py:1-112](), [core/schemas/task.py:1-392]()

## Task Types and Hierarchy

YETI's Task Management System supports multiple task types, each serving a specific purpose within the threat intelligence ecosystem. All tasks inherit from the base `Task` class, which provides common functionality and properties.

```mermaid
classDiagram
    Task <|-- FeedTask
    Task <|-- AnalyticsTask
    Task <|-- OneShotTask
    Task <|-- ExportTask
    Task <|-- EventTask
    Task <|-- LogTask

    class Task {
        +name: str
        +enabled: bool
        +description: str
        +status: TaskStatus
        +last_run: datetime
        +frequency: timedelta
        +run(params: dict)
    }

    class FeedTask {
        +run()
        +add_feed_context(observable, context)
        +_make_request(url, ...)
    }

    class AnalyticsTask {
        +acts_on: list[str]
        +run()
        +bulk(observables)
        +each(observable)
    }

    class OneShotTask {
        +acts_on: list[str]
        +run(params)
        +each(observable)
    }

    class ExportTask {
        +include_tags: list[str]
        +exclude_tags: list[str]
        +template_name: str
        +run()
    }

    class EventTask {
        +acts_on: str
        +run(message)
    }

    class LogTask {
        +acts_on: str
        +run(message)
    }
```

Sources: [core/schemas/task.py:34-391]()

### Task Types

| Task Type | Purpose | Key Methods | Example Use Cases |
|-----------|---------|-------------|----------|
| **FeedTask** | Imports threat intelligence from external sources | `run()`, `add_feed_context()`, `_make_request()` | ThreatFox, AbuseIPDB, MalwareBazaar |
| **AnalyticsTask** | Enriches existing observables with additional data | `run()`, `bulk()`, `each()`, `analysis_done()` | Domain analysis, IP reputation |
| **OneShotTask** | Executes on-demand, one-time operations | `run(params)`, `each(observable)` | Manual enrichment of specific observables |
| **ExportTask** | Generates reports from observable data | `run()`, `get_tagged_data()` | IOC exports, reports for sharing |
| **EventTask** | Responds to system events | `run(message)` | Automating actions based on events |
| **LogTask** | Processes log messages | `run(message)` | Custom log handling |

Sources: [core/schemas/task.py:104-388](), [plugins/feeds/public/threatfox.py:11-102](), [plugins/analytics/public/random_analytics.py:10-36]()

### Task Status

Tasks can be in one of the following states:

```mermaid
stateDiagram-v2
    [*] --> idle: Task created/registered
    idle --> running: Task execution started
    running --> completed: Successful execution
    running --> failed: Execution error
    completed --> idle: Ready for next run
    failed --> idle: Ready for next run
```

Sources: [core/schemas/task.py:34-38](), [core/taskmanager.py:65-111]()

## Task Manager

The `TaskManager` class is the central component that manages task registration, retrieval, and execution. It maintains an in-memory registry of tasks and interacts with the database to persist task information.

### Key Functions

#### Task Registration

```mermaid
sequenceDiagram
    participant Plugin as Plugin Module
    participant TaskManager
    participant Database as ArangoDB
    
    Plugin->>TaskManager: register_task(TaskClass)
    TaskManager->>Database: find(name=task_name)
    
    alt Task not found in database
        TaskManager->>Database: create new task
    end
    
    TaskManager->>TaskManager: _store[task_name] = task
```

Sources: [core/taskmanager.py:11-30]()

#### Task Execution

```mermaid
sequenceDiagram
    participant API as API Endpoint
    participant TaskManager
    participant Task
    participant Database as ArangoDB
    
    API->>TaskManager: run_task(task_name, params)
    TaskManager->>TaskManager: load_task(task_name)
    TaskManager->>Database: get task from database
    
    alt Task is disabled
        TaskManager->>Task: set status = failed
        TaskManager->>Database: save task
    else Task is enabled
        TaskManager->>Task: set status = running
        TaskManager->>Database: save task
        TaskManager->>Task: run(params)
        
        alt Execution successful
            TaskManager->>Task: set status = completed
            TaskManager->>Task: update last_run time
        else Execution failed
            TaskManager->>Task: set status = failed
            TaskManager->>Task: set status_message = error
        end
        
        TaskManager->>Database: save task
    end
```

Sources: [core/taskmanager.py:64-111]()

## Task Implementation

### Base Task Class

The `Task` class is the base class for all tasks in YETI. It provides common functionality such as:

- Basic task properties (name, description, enabled status)
- Task status tracking (idle, running, completed, failed)
- Execution timing (last_run, frequency)
- Logging

Sources: [core/schemas/task.py:54-101]()

### Feed Tasks

Feed tasks are used to ingest data from external threat intelligence sources. They typically:

1. Fetch data from external sources
2. Process and transform the data
3. Create or update observables in the database
4. Add context to observables
5. Create relationships between observables

Example implementation:

```python
class ThreatFox(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "ThreatFox",
        "description": "This feed contains malware hashes and network IOCs",
    }
    _SOURCE: ClassVar["str"] = "https://threatfox.abuse.ch/export/json/recent/"

    def run(self):
        r = self._make_request(self._SOURCE, sort=False)
        if r:
            data = r.json()
            # Process data and create observables
```

Sources: [plugins/feeds/public/threatfox.py:11-102](), [core/schemas/task.py:104-214]()

### Analytics Tasks

Analytics tasks are used to enrich existing observables with additional information. They typically:

1. Query the database for observables matching certain criteria
2. Process each observable to extract or derive new information
3. Update the observable with the new information
4. Create relationships between observables

Example implementation:

```python
class PrintDomains(task.AnalyticsTask):
    _defaults = {
        "frequency": timedelta(hours=12),
        "type": "analytics",
        "description": "Extracts a domain from a URL",
    }

    acts_on: list[str] = ["hostname"]  # act on all observables

    def each(self, observable):
        # Process each observable
```

Sources: [plugins/analytics/public/random_analytics.py:10-22](), [core/schemas/task.py:216-248]()

### Export Tasks

Export tasks are used to generate reports from observable data using templates. They typically:

1. Query the database for observables matching certain criteria
2. Filter the observables based on tags
3. Render a template with the filtered observables
4. Store the rendered template in a file

Example implementation:

```python
class MyExport(task.ExportTask):
    _defaults = {
        "frequency": timedelta(days=1),
        "name": "MyExport",
        "description": "Exports IOCs to a specific format",
    }
    
    include_tags: list[str] = ["malicious"]
    exclude_tags: list[str] = ["false_positive"]
    template_name: str = "my_template"
    
    # The run method is implemented in the base ExportTask class
```

Sources: [core/schemas/task.py:283-342](), [tests/core_tests/tasks.py:244-351]()

## Task API

The Task API provides endpoints for managing tasks through the YETI web interface.

```mermaid
graph LR
    subgraph "/api/v2/tasks"
        Run["{task_name}/run<br>POST"]
        Toggle["{task_name}/toggle<br>POST"]
        Search["search<br>POST"]
        
        subgraph "Export Tasks"
            ExportNew["export/new<br>POST"]
            ExportPatch["export/{export_name}<br>PATCH"]
            ExportContent["export/{export_id}/content<br>GET"]
            ExportDelete["export/{export_name}<br>DELETE"]
        end
    end
```

Key API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/{task_name}/run` | POST | Runs a task asynchronously |
| `/{task_name}/toggle` | POST | Toggles the enabled status of a task |
| `/search` | POST | Searches for tasks based on criteria |
| `/export/new` | POST | Creates a new export task |
| `/export/{export_name}` | PATCH | Updates an existing export task |
| `/export/{export_id}/content` | GET | Downloads the content of an export task |
| `/export/{export_name}` | DELETE | Deletes an export task |

Sources: [core/web/apiv2/tasks.py:1-138]()

## Template System for Export Tasks

Export tasks use a template system to generate reports from observable data. Templates are rendered using the MiniJinja templating engine.

```mermaid
graph TD
    ExportTask["ExportTask"] -->|"references"| Template["Template"]
    ExportTask -->|"queries"| Database[(ArangoDB)]
    ExportTask -->|"writes to"| FileStorage[("File Storage<br>(Local/Remote)")]
    
    Template -->|"renders"| TemplateEngine["MiniJinja Engine"]
    TemplateEngine -->|"generates"| Output["Output Document"]
    
    FileStorage -->|"served via"| API["API: /export/{id}/content"]
```

Key components:

1. **Template**: Defines the format of the exported data
2. **ExportTask**: Configures which observables to include in the export
3. **File Storage**: Stores the generated export files

Sources: [core/schemas/template.py:1-64](), [core/schemas/task.py:283-342](), [core/web/apiv2/templates.py:1-114]()

## Creating Custom Tasks

To create a custom task in YETI:

1. **Create a Task Class**: Inherit from the appropriate base task class
2. **Define Task Properties**: Set name, description, frequency, etc.
3. **Implement Required Methods**: Implement the `run()` method and any other required methods
4. **Register the Task**: Register the task with the `TaskManager`

Example for a custom Feed Task:

```python
from datetime import timedelta
from core import taskmanager
from core.schemas import task

class MyCustomFeed(task.FeedTask):
    _defaults = {
        "frequency": timedelta(hours=1),
        "name": "MyCustomFeed",
        "description": "My custom threat feed",
        "enabled": True,
    }
    
    def run(self):
        # Fetch data from external source
        # Process data
        # Create/update observables
        pass

# Register the task
taskmanager.TaskManager.register_task(MyCustomFeed)
```

Sources: [plugins/feeds/public/random.py:1-30](), [core/taskmanager.py:11-30]()

---

