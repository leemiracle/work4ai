<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/embark · page 3 Core Systems · fetched 2026-11-16 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embark/embark/consumers.py](embark/embark/consumers.py)
- [embark/embark/logreader.py](embark/embark/logreader.py)
- [embark/embark/urls.py](embark/embark/urls.py)
- [embark/static/scripts/serviceDashboard.js](embark/static/scripts/serviceDashboard.js)
- [embark/templates/dashboard/serviceDashboard.html](embark/templates/dashboard/serviceDashboard.html)
- [embark/uploader/boundedexecutor.py](embark/uploader/boundedexecutor.py)
- [embark/uploader/forms.py](embark/uploader/forms.py)
- [embark/uploader/models.py](embark/uploader/models.py)
- [embark/uploader/urls.py](embark/uploader/urls.py)
- [embark/uploader/views.py](embark/uploader/views.py)

</details>



This document covers the main functional components that power EMBArk's firmware analysis capabilities. These systems handle the complete workflow from firmware upload through analysis execution to result reporting.

For information about user interface components and frontend interactions, see [User Interface](#4). For details about the underlying EMBA integration, see [EMBA Integration](#6).

## Core System Architecture

The EMBArk core systems are built around several key components that work together to provide scalable firmware analysis:

### Analysis Processing Flow

```mermaid
graph TB
    subgraph "Upload System"
        UploaderViews["uploader/views.py<br/>save_file()<br/>start_analysis()"]
        FirmwareFile["FirmwareFile<br/>Model"]
        FirmwareAnalysis["FirmwareAnalysis<br/>Model"]
    end
    
    subgraph "Execution Engine"
        BoundedExecutor["BoundedExecutor<br/>Class"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers=4"]
        Semaphore["BoundedSemaphore<br/>MAX_QUEUE=4"]
    end
    
    subgraph "Progress Tracking"
        LogReader["LogReader<br/>Class"]
        INotify["inotify_simple<br/>File Monitoring"]
        WebSocket["ProgressConsumer<br/>WebSocket"]
    end
    
    subgraph "Frontend Updates"
        ServiceDashboard["serviceDashboard.js<br/>Real-time UI"]
        ProgressBars["Progress Indicators"]
    end
    
    UploaderViews --> FirmwareFile
    UploaderViews --> FirmwareAnalysis
    FirmwareAnalysis --> BoundedExecutor
    BoundedExecutor --> ThreadPool
    ThreadPool --> Semaphore
    
    BoundedExecutor --> LogReader
    LogReader --> INotify
    LogReader --> WebSocket
    WebSocket --> ServiceDashboard
    ServiceDashboard --> ProgressBars
```

Sources: [uploader/views.py:1-379](), [uploader/models.py:1-487](), [uploader/boundedexecutor.py:1-469](), [embark/logreader.py:1-439](), [embark/consumers.py:1-64](), [static/scripts/serviceDashboard.js:1-266]()

### Data Flow and Component Interaction

```mermaid
sequenceDiagram
    participant User as "User/API Client"
    participant Views as "uploader.views"
    participant Models as "Models Layer"
    participant Executor as "BoundedExecutor"
    participant EMBA as "EMBA Process"
    participant LogReader as "LogReader"
    participant WebSocket as "ProgressConsumer"
    participant Frontend as "Service Dashboard"
    
    User->>Views: "POST /uploader/save/"
    Views->>Models: "FirmwareFile.objects.create()"
    
    User->>Views: "POST /uploader/start/"
    Views->>Models: "FirmwareAnalysis.objects.create()"
    Views->>Executor: "submit_firmware()"
    
    Executor->>EMBA: "run_emba_cmd()"
    EMBA->>LogReader: "Write emba.log"
    
    loop "Real-time Updates"
        LogReader->>Models: "Update analysis.status"
        LogReader->>WebSocket: "channel_layer.group_send()"
        WebSocket->>Frontend: "WebSocket Message"
        Frontend->>User: "Progress Update"
    end
    
    EMBA-->>Executor: "Analysis Complete"
    Executor->>Models: "Update finished=True"
```

Sources: [uploader/views.py:57-72](), [uploader/views.py:221-280](), [uploader/boundedexecutor.py:59-164](), [embark/logreader.py:282-324](), [embark/consumers.py:44-49]()

## Analysis Submission and Queue Management

### Firmware Upload Processing

The upload system handles firmware files through the `FirmwareFile` model and associated views. The main entry points are:

| Function | Purpose | Permission Required |
|----------|---------|-------------------|
| `save_file()` | Basic file upload | `uploader_permission_minimal` |
| `start_analysis()` | Submit analysis job | `uploader_permission_advanced` |
| `UploaderView.post()` | API endpoint | API key authentication |

The `start_analysis()` function [uploader/views.py:221-280]() performs validation and creates a `FirmwareAnalysis` instance before submitting it to the execution queue via `submit_firmware()` [uploader/executor.py]().

### Queue Management with BoundedExecutor

The `BoundedExecutor` class [uploader/boundedexecutor.py:52-238]() provides controlled execution of EMBA analysis processes:

```python
# Configuration constants
MAX_WORKERS = 4
MAX_QUEUE = MAX_WORKERS
executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)  
semaphore = BoundedSemaphore(MAX_QUEUE)
```

The executor uses a `BoundedSemaphore` to limit concurrent executions and prevent system overload. When `submit()` is called [uploader/boundedexecutor.py:201-225](), it checks semaphore availability before queuing tasks.

Sources: [uploader/views.py:57-72](), [uploader/views.py:221-280](), [uploader/views.py:79-124](), [uploader/boundedexecutor.py:37-45](), [uploader/boundedexecutor.py:201-225]()

## Real-time Progress Tracking System

### Log Monitoring with LogReader

The `LogReader` class [embark/logreader.py:38-439]() provides real-time monitoring of EMBA analysis progress by watching the `emba.log` file:

```mermaid
graph LR
    subgraph "Log Processing Pipeline"
        EMBALog["emba.log<br/>File"]
        INotify["inotify_simple<br/>MODIFY events"]
        DiffProcessing["difflib.ndiff()<br/>Extract new lines"]
        RxPyStream["rx.from_iterable()<br/>Process lines"]
        StatusUpdate["update_status()<br/>update_phase()"]
        DatabaseSave["analysis.status<br/>JSON field"]
        WebSocketSend["channel_layer<br/>group_send()"]
    end
    
    EMBALog --> INotify
    INotify --> DiffProcessing
    DiffProcessing --> RxPyStream
    RxPyStream --> StatusUpdate
    StatusUpdate --> DatabaseSave
    StatusUpdate --> WebSocketSend
```

The system uses `inotify_simple` [embark/logreader.py:412-421]() to detect file modifications and `difflib.ndiff()` [embark/logreader.py:358-369]() to extract only new content since the last read.

### Progress Calculation

Progress tracking involves parsing EMBA phases and modules:

| Phase Pattern | Module Type | Purpose |
|---------------|-------------|---------|
| `"Pre-checking phase"` | P-modules | Firmware extraction |
| `"Testing phase"` | S-modules | Security analysis |
| `"System emulation phase"` | L-modules | Live testing |
| `"Reporting phase"` | F-modules | Report generation |

The `phase_identify()` method [embark/logreader.py:100-235]() calculates percentage completion based on current phase and module count.

Sources: [embark/logreader.py:38-72](), [embark/logreader.py:282-324](), [embark/logreader.py:412-421](), [embark/logreader.py:358-369](), [embark/logreader.py:100-235]()

## WebSocket Communication System

### Real-time Frontend Updates  

The `ProgressConsumer` class [embark/consumers.py:18-64]() handles WebSocket connections for live progress updates:

```mermaid
graph TB
    subgraph "WebSocket Flow"
        Connect["connect()<br/>Join room group"]
        Receive["receive()<br/>Handle 'Reload'"]
        GetMessage["get_message()<br/>Query analysis status"]
        GroupSend["group_send()<br/>Broadcast to room"]
        SendMessage["send_message()<br/>Send to frontend"]
    end
    
    subgraph "Frontend Processing" 
        ServiceJS["serviceDashboard.js<br/>WebSocket handler"]
        UpdateUI["add_container_to_running()<br/>makeProgress()"]
    end
    
    Connect --> Receive
    Receive --> GetMessage
    GetMessage --> GroupSend
    GroupSend --> SendMessage
    SendMessage --> ServiceJS
    ServiceJS --> UpdateUI
```

The WebSocket system groups users into rooms (`f"services_{user}"`) and broadcasts analysis status updates. The frontend JavaScript [static/scripts/serviceDashboard.js:195-233]() processes these messages to update progress bars and status containers.

### Frontend Dashboard Integration

Key JavaScript functions handle UI updates:

| Function | Purpose |
|----------|---------|
| `makeProgress(percent, cur_ID)` | Update progress bars |
| `add_container_to_running()` | Add analysis containers |
| `livelog_phase()` | Display phase information |
| `livelog_module()` | Display module information |

Sources: [embark/consumers.py:18-64](), [embark/consumers.py:31-49](), [static/scripts/serviceDashboard.js:195-233](), [static/scripts/serviceDashboard.js:9-46](), [static/scripts/serviceDashboard.js:121-151]()

## Analysis Data Models

### Core Model Relationships

The data layer is built around several interconnected models:

```mermaid
erDiagram
    FirmwareFile ||--o{ FirmwareAnalysis : "firmware"
    User ||--o{ FirmwareFile : "user"
    User ||--o{ FirmwareAnalysis : "user"
    User ||--o{ Device : "device_user"
    Vendor ||--o{ Device : "device_vendor" 
    Label ||--o| Device : "device_label"
    FirmwareAnalysis }o--o{ Device : "device"
    FirmwareAnalysis }o--o{ Label : "label"
    
    FirmwareFile {
        uuid id PK
        FileField file
        datetime upload_date
        boolean is_archive
    }
    
    FirmwareAnalysis {
        uuid id PK
        bigint pid
        CharField firmware_name
        JSONField status
        JSONField scan_modules
        boolean finished
        boolean failed
        datetime start_date
        datetime end_date
    }
    
    Device {
        CharField device_name
        ForeignKey device_vendor
        ForeignKey device_label
        ForeignKey device_user
    }
```

### Analysis Configuration

The `FirmwareAnalysis` model [uploader/models.py:233-455]() stores comprehensive analysis configuration:

| Field | Type | Purpose |
|-------|------|---------|
| `firmware_Architecture` | Choice field | Target architecture |
| `scan_modules` | JSONField | Selected EMBA modules |
| `user_emulation_test` | Boolean | Enable QEMU user mode |
| `system_emulation_test` | Boolean | Enable QEMU system mode |
| `status` | JSONField | Real-time progress data |

The `get_flags()` method [uploader/models.py:356-396]() constructs EMBA command-line arguments from these configuration fields.

Sources: [uploader/models.py:126-154](), [uploader/models.py:233-455](), [uploader/models.py:356-396]()

---

