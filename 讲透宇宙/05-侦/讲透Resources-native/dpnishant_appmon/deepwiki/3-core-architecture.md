<!-- source: DeepWiki mcp.deepwiki.com · repo dpnishant/appmon · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appmon.py](appmon.py)
- [database/__init__.py](database/__init__.py)

</details>



This document provides a comprehensive overview of AppMon's core architectural components and their interactions. It covers the main orchestration layer, data persistence mechanisms, web interface infrastructure, and the dynamic instrumentation pipeline that enables runtime security analysis.

For detailed information about individual platform preparation tools, see [Application Preparation](#4). For monitoring script implementations, see [Monitoring Scripts](#6). For development and deployment processes, see [Development and Deployment](#7).

## Core Components Overview

AppMon's architecture consists of four primary components that work together to provide runtime security analysis capabilities:

| Component | Primary File | Purpose | Key Technologies |
|-----------|--------------|---------|------------------|
| Main Orchestrator | `appmon.py` | Flask web server, Frida integration, session management | Flask, Frida |
| Database Layer | `database/__init__.py` | Data persistence, API capture storage | SQLite, Dataset |
| Web Interface | Templates + Routes | Real-time monitoring, report viewing | HTML, JavaScript, Bootstrap |
| Script Injection System | Dynamic loading | JavaScript agent deployment, message handling | Frida JavaScript API |

## Component Architecture

```mermaid
graph TB
    subgraph "AppMon Core Architecture"
        MAIN["appmon.py<br/>Main Orchestrator"]
        FLASK["Flask Web Server<br/>Routes & Templates"]
        FRIDA["Frida Integration<br/>Device & Session Management"]
        
        subgraph "Database Layer"
            DB_INIT["database/__init__.py"]
            SAVE_FUNC["save_to_database()"]
            READ_FUNC["read_from_database()"]
            SQLITE["SQLite Database<br/>api_captures table"]
        end
        
        subgraph "Web Interface"
            ROUTES["HTTP Routes<br/>/api/fetch, /monitor, /"]
            TEMPLATES["HTML Templates<br/>index.html, monitor.html"]
            STATIC["Static Assets<br/>CSS, JavaScript"]
        end
        
        subgraph "Script System"
            MERGE["merge_scripts()"]
            INJECT["generate_injection()"]
            MSG_HANDLER["on_message()"]
        end
    end
    
    subgraph "External Systems"
        DEVICE["Target Devices<br/>iOS, Android, macOS"]
        BROWSER["Web Browser<br/>User Interface"]
        SCRIPTS["JavaScript Agents<br/>Platform Scripts"]
    end
    
    MAIN --> FLASK
    MAIN --> FRIDA
    MAIN --> DB_INIT
    
    FLASK --> ROUTES
    ROUTES --> TEMPLATES
    TEMPLATES --> STATIC
    
    FRIDA --> DEVICE
    FRIDA --> SCRIPTS
    
    MERGE --> INJECT
    INJECT --> FRIDA
    MSG_HANDLER --> SAVE_FUNC
    
    SAVE_FUNC --> SQLITE
    READ_FUNC --> SQLITE
    ROUTES --> READ_FUNC
    
    BROWSER --> ROUTES
    DEVICE --> MSG_HANDLER
```

**Sources:** [appmon.py:1-396](), [database/__init__.py:1-91]()

## Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        ARGS["Command Line Arguments<br/>init_opts()"]
        SESSION_INIT["Session Initialization<br/>init_session()"]
        DEVICE_CONN["Device Connection<br/>frida.get_usb_device()"]
    end
    
    subgraph "Script Preparation"
        SCRIPT_PATH["Script Path Input<br/>-s parameter"]
        MERGE_CHECK{"Is Directory?"}
        SINGLE_SCRIPT["Single File Load"]
        MULTI_SCRIPT["merge_scripts()<br/>Combine Multiple Files"]
        MERGED_PATH["merged_script_path<br/>Temporary File"]
    end
    
    subgraph "Runtime Instrumentation"
        FRIDA_SESSION["Frida Session<br/>session.create_script()"]
        JS_INJECTION["JavaScript Injection<br/>generate_injection()"]
        ATTACH_SPAWN{"Attach or Spawn?"}
        DEVICE_ATTACH["device.attach()"]
        DEVICE_SPAWN["device.spawn()"]
    end
    
    subgraph "Message Processing"
        ON_MESSAGE["on_message()<br/>Message Handler"]
        MSG_TYPE{"Message Type"}
        SEND_TYPE["'send' Type<br/>API Capture Data"]
        ERROR_TYPE["'error' Type<br/>Script Errors"]
        DB_SAVE["save_to_database()<br/>SQLite Storage"]
    end
    
    subgraph "Web Server"
        FLASK_APP["Flask Application<br/>app.run()"]
        API_FETCH["'/api/fetch' Route<br/>serve_json()"]
        MONITOR_PAGE["'/monitor/' Route<br/>monitor_page()"]
        LANDING_PAGE["'/' Route<br/>landing_page()"]
        DB_READ["read_from_database()<br/>Data Retrieval"]
    end
    
    ARGS --> SESSION_INIT
    SESSION_INIT --> DEVICE_CONN
    
    SCRIPT_PATH --> MERGE_CHECK
    MERGE_CHECK -->|Yes| MULTI_SCRIPT
    MERGE_CHECK -->|No| SINGLE_SCRIPT
    MULTI_SCRIPT --> MERGED_PATH
    SINGLE_SCRIPT --> JS_INJECTION
    MERGED_PATH --> JS_INJECTION
    
    DEVICE_CONN --> FRIDA_SESSION
    JS_INJECTION --> FRIDA_SESSION
    FRIDA_SESSION --> ATTACH_SPAWN
    ATTACH_SPAWN -->|Attach| DEVICE_ATTACH
    ATTACH_SPAWN -->|Spawn| DEVICE_SPAWN
    
    DEVICE_ATTACH --> ON_MESSAGE
    DEVICE_SPAWN --> ON_MESSAGE
    ON_MESSAGE --> MSG_TYPE
    MSG_TYPE -->|send| SEND_TYPE
    MSG_TYPE -->|error| ERROR_TYPE
    SEND_TYPE --> DB_SAVE
    
    FRIDA_SESSION --> FLASK_APP
    FLASK_APP --> API_FETCH
    FLASK_APP --> MONITOR_PAGE
    FLASK_APP --> LANDING_PAGE
    API_FETCH --> DB_READ
```

**Sources:** [appmon.py:92-141](), [appmon.py:294-363](), [appmon.py:184-202](), [appmon.py:59-68]()

## Key Subsystems

### Session Management

The session management system handles device connections and Frida session lifecycle:

- **Device Detection**: Uses `frida.get_usb_device()`, `frida.get_remote_device()`, or `frida.get_local_device()` based on platform
- **Process Attachment**: Supports both attach (`device.attach()`) and spawn (`device.spawn()`) modes
- **Bundle ID Resolution**: Automatically resolves iOS bundle identifiers using `getBundleID()`
- **Display Name Detection**: Retrieves application display names using `getDisplayName()`

**Sources:** [appmon.py:294-363](), [appmon.py:268-292](), [appmon.py:216-266]()

### Script Injection Pipeline

The script injection system manages JavaScript agent deployment:

- **Script Merging**: `merge_scripts()` combines multiple JavaScript files from a directory
- **Injection Generation**: `generate_injection()` prepares the final script for injection  
- **Temporary File Management**: Uses `tempfile.mkdtemp()` for merged script storage
- **Script Loading**: `session.create_script()` deploys agents to target processes

**Sources:** [appmon.py:143-157](), [appmon.py:204-213](), [appmon.py:376-383]()

### Database Operations

The database layer provides structured storage for API captures:

- **Storage Format**: SQLite database with `api_captures` table
- **Data Structure**: Stores `time`, `operation`, `artifact`, `method`, `module`, `remark`
- **JSON Processing**: Handles JSON serialization/deserialization with HTML encoding
- **Query Interface**: Groups results by artifact for deduplication

**Sources:** [database/__init__.py:22-40](), [database/__init__.py:53-90]()

### Web Interface Routes

The Flask application exposes three primary routes:

| Route | Function | Purpose | Parameters |
|-------|----------|---------|------------|
| `/` | `landing_page()` | Application list and dashboard | None |
| `/monitor/` | `monitor_page()` | Real-time monitoring interface | `app` (app name) |
| `/api/fetch` | `serve_json()` | JSON data API endpoint | `id`, `app`/`reportdb` |

**Sources:** [appmon.py:77-89](), [appmon.py:71-74](), [appmon.py:59-68]()

## Integration Points

### Frida Integration
- **Device Management**: Platform-specific device connection logic
- **Script Lifecycle**: Creation, loading, message handling, and cleanup
- **Process Control**: Spawn/attach operations with error handling
- **Message Routing**: Bidirectional communication between JavaScript agents and Python

### Database Integration  
- **Automatic Persistence**: Message handler directly saves to database via `save_to_database()`
- **Web API Bridge**: Flask routes query database via `read_from_database()`
- **File Organization**: Database files stored in `app_dumps/` directory structure
- **Data Formatting**: HTML encoding and JSON processing for web display

**Sources:** [appmon.py:184-202](), [appmon.py:59-68](), [database/__init__.py:22-40](), [database/__init__.py:53-90]()

For detailed implementation specifics of each component, see [Main Orchestrator](#3.1), [Database Layer](#3.2), and [Web Interface](#3.3).

---

