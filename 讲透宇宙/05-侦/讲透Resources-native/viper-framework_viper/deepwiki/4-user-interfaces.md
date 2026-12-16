<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/known_issues/index.rst](docs/source/known_issues/index.rst)
- [docs/source/usage/web.rst](docs/source/usage/web.rst)
- [viper/common/network.py](viper/common/network.py)
- [viper/core/database.py](viper/core/database.py)
- [viper/core/project.py](viper/core/project.py)
- [viper/core/ui/commands.py](viper/core/ui/commands.py)
- [viper/core/ui/console.py](viper/core/ui/console.py)

</details>



This document provides an overview of the three user interfaces available in the Viper framework: the Command Line Interface (CLI), Web Interface, and REST API. These interfaces provide different ways to interact with Viper's malware analysis capabilities while sharing the same underlying core functionality.

For detailed information about each interface, see [Command Line Interface](#4.1), [Web Interface](#4.2), and [REST API](#4.3). For information about the core architectural components that these interfaces depend on, see [Core Architecture](#3).

## Interface Overview

Viper provides three distinct user interfaces that all access the same core functionality:

| Interface | Primary Use Case | Access Method | Authentication |
|-----------|------------------|---------------|----------------|
| CLI | Interactive analysis, scripting | `viper` console command | None (local access) |
| Web | Browser-based analysis, file management | HTTP/HTTPS web application | Username/password |
| REST API | Programmatic integration, automation | HTTP endpoints | Token-based |

## System Architecture

The following diagram shows how all user interfaces connect to Viper's core components:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["`CLI Console
        viper/core/ui/console.py`"]
        WEB["`Web Interface
        viper-web script`"]
        API["`REST API
        /api/v3/ endpoints`"]
    end
    
    subgraph "Core Layer"
        CONSOLE["`Console Engine
        Console class`"]
        COMMANDS["`Commands System
        Commands class`"]
        SESSIONS["`Session Manager
        __sessions__`"]
        PROJECTS["`Project Manager
        __project__`"]
    end
    
    subgraph "Data and Storage"
        DATABASE["`Database
        Database class`"]
        STORAGE["`File Storage
        binaries/ directory`"]
        CONFIG["`Configuration
        __config__`"]
    end
    
    subgraph "Plugin System"
        MODULES["`Analysis Modules
        __modules__`"]
        LOADER["`Plugin Loader
        load_commands()`"]
    end
    
    CLI --> CONSOLE
    WEB --> CONSOLE
    API --> CONSOLE
    
    CONSOLE --> COMMANDS
    CONSOLE --> SESSIONS
    CONSOLE --> PROJECTS
    
    COMMANDS --> DATABASE
    COMMANDS --> STORAGE
    COMMANDS --> CONFIG
    
    SESSIONS --> MODULES
    LOADER --> MODULES
    
    PROJECTS --> DATABASE
    PROJECTS --> STORAGE
```

**Sources:** [viper/core/ui/console.py:69-339](), [viper/core/ui/commands.py:9-16](), [docs/source/usage/web.rst:127-140]()

## Command Processing Flow

This diagram illustrates how user input flows through the system regardless of the interface used:

```mermaid
graph TD
    INPUT["`User Input
    Command/Request`"] --> PARSE["`Command Parser
    Console.parse()`"]
    
    PARSE --> BUILTIN{"`Built-in Command?
    root in self.cmd.commands`"}
    PARSE --> MODULE{"`Analysis Module?
    root in __modules__`"}
    
    BUILTIN -->|Yes| CMD_EXEC["`Command Execution
    self.cmd.commands[root]['obj'](*args)`"]
    MODULE -->|Yes| MOD_EXEC["`Module Execution
    __modules__[root]['obj']().run()`"]
    
    CMD_EXEC --> SESSION_OPS["`Session Operations
    __sessions__ manipulation`"]
    MOD_EXEC --> SESSION_OPS
    
    SESSION_OPS --> DB_OPS["`Database Operations
    Database().add(), find(), etc.`"]
    SESSION_OPS --> FILE_OPS["`File Operations
    store_sample(), get_sample_path()`"]
    
    DB_OPS --> RESULTS["`Results/Output
    Formatted response`"]
    FILE_OPS --> RESULTS
    
    RESULTS --> CLI_OUT["`CLI Output
    print() statements`"]
    RESULTS --> WEB_OUT["`Web Response
    Django templates/JSON`"]
    RESULTS --> API_OUT["`API Response
    REST JSON response`"]
```

**Sources:** [viper/core/ui/console.py:76-89](), [viper/core/ui/console.py:304-336](), [viper/core/ui/commands.py:12-15]()

## Interface-Specific Components

### Command Line Interface Components

The CLI is implemented through several key classes and functions:

- **`Console` class** ([viper/core/ui/console.py:69]()): Main console loop, command parsing, and tab completion
- **`Commands` class** ([viper/core/ui/commands.py:9]()): Loads and manages built-in commands
- **`logo()` function** ([viper/core/ui/console.py:31]()): Displays startup information and statistics

### Web Interface Components

The web interface uses Django framework components:

- **Django application**: Provides HTML interface for file management and analysis
- **User authentication**: Username/password based login system
- **File upload/download**: Multi-file upload with extraction capabilities
- **Module execution**: Web-based interface to run analysis modules

### REST API Components

The API provides programmatic access through:

- **Django REST Framework**: Implements RESTful endpoints
- **Token authentication**: Secure API access for automation
- **Project-aware endpoints**: Access to all project data and operations
- **Interactive documentation**: Auto-generated API documentation

**Sources:** [docs/source/usage/web.rst:36-53](), [docs/source/usage/web.rst:126-152]()

## Shared Core Functionality

All interfaces share access to the same core Viper functionality:

### Session Management
- Current file or MISP event tracking via `__sessions__`
- Session history and state management
- File object creation and manipulation

### Project System
- Isolated workspaces via `__project__`
- Per-project databases and file storage
- Project switching and management

### Database Operations
- SQLite/MySQL/PostgreSQL support via `Database` class
- File metadata storage and retrieval
- Tag, note, and analysis result management

### Plugin Architecture
- Dynamic module loading via `load_commands()`
- Extensible command and module system
- Shared module output handling

**Sources:** [viper/core/ui/console.py:18-23](), [viper/core/database.py:191-226](), [viper/core/project.py:17-76]()

## Authentication and Security

The interfaces implement different security models:

| Interface | Security Model | Configuration |
|-----------|---------------|---------------|
| CLI | Local access only | No authentication required |
| Web | Django user authentication | `[web]` section in `viper.conf` |
| API | Token-based authentication | Django admin interface |

Both web interfaces support HTTPS/TLS encryption and can be configured for production deployment with proper web servers.

**Sources:** [docs/source/usage/web.rst:14-34](), [docs/source/usage/web.rst:54-70](), [docs/source/usage/web.rst:147-152]()

---

