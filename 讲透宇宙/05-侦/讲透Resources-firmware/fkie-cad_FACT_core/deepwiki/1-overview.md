<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/check_signatures.py](src/check_signatures.py)
- [src/compile_yara_signatures.py](src/compile_yara_signatures.py)
- [src/fact_base.py](src/fact_base.py)
- [src/flask_app_wrapper.py](src/flask_app_wrapper.py)
- [src/helperFunctions/program_setup.py](src/helperFunctions/program_setup.py)
- [src/install.py](src/install.py)
- [src/start_fact.py](src/start_fact.py)
- [src/start_fact_backend.py](src/start_fact_backend.py)
- [src/start_fact_database.py](src/start_fact_database.py)
- [src/start_fact_frontend.py](src/start_fact_frontend.py)
- [src/test/unit/helperFunctions/test_program_setup.py](src/test/unit/helperFunctions/test_program_setup.py)
- [src/update_statistic.py](src/update_statistic.py)
- [src/version.py](src/version.py)
- [src/web_interface/templates/about.html](src/web_interface/templates/about.html)
- [src/web_interface/templates/base.html](src/web_interface/templates/base.html)

</details>



The Firmware Analysis and Comparison Tool (FACT) is an advanced system designed to automate firmware security analysis. This page introduces FACT's purpose, architecture, and major components to help new users and developers understand the system.

## Purpose and Scope

FACT enables security researchers, firmware analysts, and developers to analyze firmware packages and track the content of embedded devices by providing:

- Automated firmware unpacking and analysis
- Component identification and software composition analysis
- Vulnerability identification through CVE matching
- Comparison capabilities to identify changes between firmware versions
- Both a web interface and REST API for interacting with the system

For detailed installation instructions, see [Getting Started](#2). For a deep dive into the system architecture, see [System Architecture](#3).

## System Architecture Overview

FACT follows a modular, multi-process architecture with three main components: frontend, backend, and database service. These components communicate via an InterCom service that handles inter-process communication.

### High-Level Component Architecture

```mermaid
graph TD
    User([User]) --- WebUI["Web Interface"]
    Admin([Administrator]) --- CLI["Command Line Tools"]
    
    subgraph "Core Components"
        WebUI --> Frontend["Frontend Service"]
        CLI --> Frontend
        Frontend <--> Intercom["InterCom Service"]
        Intercom <--> Backend["Backend Service"]
        Intercom <--> DB["Database Service"]
        Backend --> Scheduler["Scheduler System"]
        
        Scheduler --> Analysis["Analysis System"]
        Scheduler --> Unpacking["Unpacking System"]
        Scheduler --> Comparison["Comparison System"]
        
        Analysis --> PluginSystem["Analysis Plugins"]
        
        FS[("File Storage")] --- Backend
        PostgreSQL[("PostgreSQL Database")] --- DB
    end
    
    REST["REST API"] --- Frontend
```

Sources: [src/start_fact.py](), [src/start_fact_backend.py:42-82](), [src/start_fact_frontend.py:63-86](), [src/start_fact_database.py:32-40]()

### Component Roles

1. **Frontend Service**:
   - Provides the web interface for users to interact with FACT
   - Exposes REST API endpoints for programmatic access
   - Handles user authentication and access control
   - Visualizes analysis results through various views

2. **Backend Service**:
   - Manages firmware analysis, unpacking, and comparison workflows
   - Coordinates scheduling of tasks through specialized schedulers
   - Handles file management and storage organization
   - Executes analysis plugins on firmware components

3. **Database Service**:
   - Stores analysis results and metadata in PostgreSQL
   - Manages physical storage of firmware files
   - Provides interfaces for frontend and backend to query data

4. **InterCom Service**:
   - Facilitates communication between frontend, backend, and database
   - Manages request routing and response handling
   - Provides a consistent interface across components

Sources: [README.md:34-59](), [src/fact_base.py:34-132](), [src/start_fact_backend.py:41-69]()

## System Startup and Operation

FACT uses a coordinated startup process through the `start_fact.py` script, which launches all components in the correct order.

```mermaid
sequenceDiagram
    participant User
    participant Start as "start_fact.py"
    participant DB as "Database Service"
    participant FE as "Frontend Service"
    participant BE as "Backend Service"
    
    User->>Start: Launch FACT
    Start->>DB: Start database service
    DB-->>Start: Running
    Start->>FE: Start frontend service
    FE-->>Start: Running
    Start->>BE: Start backend service
    BE-->>Start: Running
    BE->>BE: Initialize analysis plugins
    BE->>BE: Start schedulers
    FE->>FE: Start web server
    User->>FE: Access web interface
```

Sources: [src/start_fact.py:39-120](), [src/fact_base.py:98-110]()

## Analysis Workflow

FACT processes firmware using a multi-stage workflow that extracts and analyzes content in depth.

```mermaid
flowchart TD
    Upload["Upload Firmware"] --> Unpack["Unpack Firmware"]
    Unpack --> Extract["Extract Files"]
    Extract --> AnalyzeLoop["Analyze Each File"]
    AnalyzeLoop --> Plugins["Run Analysis Plugins"]
    Plugins --> Store["Store Results"]
    Store --> Results["View Results"]
    
    subgraph "Optional Analysis"
        Results --> Compare["Compare Firmware"]
        Results --> Search["Binary Pattern Search"]
    end
```

Sources: [src/start_fact_backend.py:52-62](), [README.md:41-55]()

## Key Components in Detail

### Scheduler System

The backend employs three specialized schedulers:

1. **Analysis Scheduler** (`AnalysisScheduler`): Coordinates and distributes analysis tasks to plugins
2. **Unpacking Scheduler** (`UnpackingScheduler`): Manages extraction of files from firmware
3. **Comparison Scheduler** (`ComparisonScheduler`): Handles firmware comparison tasks

The schedulers work together to process firmware efficiently, allocating resources according to configuration settings.

Sources: [src/start_fact_backend.py:53-62]()

### Plugin Architecture

FACT uses a plugin system to modularize analysis capabilities. Plugins include:

| Category | Examples |
|----------|----------|
| File Analysis | File type detection, printable strings extraction |
| Security Analysis | CVE lookup, exploit mitigation detection, crypto material analysis |
| Binary Analysis | Architecture detection, software component identification |
| Metadata Analysis | File system metadata, user and password detection |

All plugins derive from the `AnalysisBasePlugin` or `AnalysisPluginV0` base classes and can be configured with custom settings in the configuration file.

Sources: [src/conftest.py:182-195](), [src/config/fact-core-config.toml:107-161]()

### Configuration System

FACT's configuration is managed through a TOML-based system in `fact-core-config.toml`. The configuration is organized into three main sections:

1. **Common**: Shared settings for all components
2. **Backend**: Settings specific to the backend service
3. **Frontend**: Settings specific to the frontend service

Configuration parameters include database connections, Redis settings, plugin settings, and web interface options.

```mermaid
classDiagram
    class Common {
        +Postgres postgres
        +Redis redis
        +Logging logging
        +Dict analysis_preset
        +str temp_dir_path
        +str docker_mount_base_dir
    }
    
    class Backend {
        +Unpacking unpacking
        +BinarySearch binary_search
        +PluginDefaults plugin_defaults
        +Dict[str, Plugin] plugin
        +str firmware_file_storage_directory
        +int scheduling_worker_count
        +int collector_worker_count
    }
    
    class Frontend {
        +Authentication authentication
        +Hasura hasura
        +int results_per_page
        +int ajax_stats_reload_time
        +str radare2_url
    }
    
    Common <|-- Backend
    Common <|-- Frontend
```

Sources: [src/config.py:21-162](), [src/config/fact-core-config.toml:1-185]()

## Features and Capabilities

FACT provides a comprehensive set of features for firmware analysis:

1. **Automated Unpacking**: Extracts files from firmware containers of various formats
2. **File Analysis**: Identifies file types, extracts strings, performs code analysis
3. **Security Analysis**: Detects vulnerabilities, weak configurations, and security issues
4. **Comparison**: Compares firmware versions to identify changes and potential issues
5. **Statistics and Reporting**: Generates statistics and summaries of analysis results
6. **Search Capabilities**: Powerful search functionality across all analyzed firmware
7. **REST API**: Programmatic access to all system functionality
8. **User Management**: Optional authentication and authorization system

Sources: [README.md:32-61](), [src/web_interface/templates/about.html:7-556]()

## Technical Implementation

FACT is implemented in Python, with the following main entry points:

- `start_fact.py`: Main script to start all components
- `start_fact_backend.py`: Backend service implementation
- `start_fact_frontend.py`: Frontend service implementation
- `start_fact_database.py`: Database service implementation

All components inherit from the `FactBase` class, which provides common functionality such as signal handling, configuration loading, and logging.

Sources: [src/fact_base.py:34-132](), [src/start_fact.py:39-120]()

## Development Status

FACT is actively maintained and regularly updated with new features and improvements. The current version is 4.3-dev as indicated in the version file.

Sources: [src/version.py:19](), [src/web_interface/templates/about.html:57-62]()

---

