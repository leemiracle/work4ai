<!-- source: DeepWiki mcp.deepwiki.com · repo viper-framework/viper · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/customize/index.rst](docs/source/customize/index.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation/index.rst](docs/source/installation/index.rst)
- [docs/source/usage/commands.rst](docs/source/usage/commands.rst)
- [docs/source/usage/concepts.rst](docs/source/usage/concepts.rst)
- [tests/core/test_config.py](tests/core/test_config.py)
- [viper/common/colors.py](viper/common/colors.py)
- [viper/core/database.py](viper/core/database.py)
- [viper/core/project.py](viper/core/project.py)
- [viper/core/ui/cmd/analysis.py](viper/core/ui/cmd/analysis.py)
- [viper/core/ui/cmd/notes.py](viper/core/ui/cmd/notes.py)
- [viper/core/ui/commands.py](viper/core/ui/commands.py)
- [viper/core/ui/console.py](viper/core/ui/console.py)
- [viper/data/viper.conf.sample](viper/data/viper.conf.sample)
- [viper/data/yara/rats.yara](viper/data/yara/rats.yara)

</details>



## Purpose and Scope

Viper is a binary analysis and management framework designed to provide malware researchers and security analysts with a comprehensive solution for organizing, storing, and analyzing collections of binary files. The framework serves as a foundation for building analysis workflows through its modular plugin architecture and provides multiple interfaces for user interaction.

This document covers the high-level architecture and core components of the Viper framework. For detailed installation instructions, see [Installation](#2.1). For specific usage of commands and modules, see [User Interfaces](#4). For information about developing custom modules, see [Development Guide](#6).

## Framework Architecture

Viper follows a layered architecture that separates user interfaces from core functionality and provides extensibility through a plugin system.

### Core System Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        Console["Console<br/>(viper/core/ui/console.py)"]
        WebUI["Web Interface<br/>(viper-web)"]
        RESTAPI["REST API<br/>(/api/v3/)"]
    end
    
    subgraph "Core Framework Layer"
        Commands["Commands<br/>(viper/core/ui/commands.py)"]
        Sessions["__sessions__<br/>(viper/core/session.py)"]
        Projects["__project__<br/>(viper/core/project.py)"]
        Config["__config__<br/>(viper/core/config.py)"]
    end
    
    subgraph "Plugin System"
        BuiltinCmds["Built-in Commands<br/>(viper/core/ui/cmd/)"]
        Modules["Analysis Modules<br/>(modules/)"]
        PluginLoader["load_commands()<br/>load_modules()"]
    end
    
    subgraph "Data Layer"
        Database["Database<br/>(viper/core/database.py)"]
        Storage["File Storage<br/>(viper/core/storage.py)"]
        Objects["File Objects<br/>(viper/common/objects.py)"]
    end
    
    Console --> Commands
    WebUI --> Commands
    RESTAPI --> Commands
    
    Commands --> Sessions
    Commands --> Projects
    Commands --> Config
    
    PluginLoader --> BuiltinCmds
    PluginLoader --> Modules
    Commands --> PluginLoader
    
    Sessions --> Objects
    BuiltinCmds --> Database
    BuiltinCmds --> Storage
    Modules --> Database
    Modules --> Storage
```

**Sources:** [viper/core/ui/console.py:1-339](), [viper/core/ui/commands.py:1-16](), [viper/core/database.py:1-701](), [viper/core/project.py:1-95]()

### Command and Module Execution Flow

```mermaid
graph TD
    UserInput["User Input"]
    Parser["Console.parse()<br/>(console.py:76-89)"]
    
    CommandCheck{"root in<br/>self.cmd.commands?"}
    ModuleCheck{"root in<br/>__modules__?"}
    
    ExecuteCommand["self.cmd.commands[root]['obj'](*args)<br/>(console.py:315)"]
    ExecuteModule["module = __modules__[root]['obj']()<br/>module.run()<br/>(console.py:320-322)"]
    
    SessionManager["__sessions__<br/>(session.py)"]
    DatabaseOps["Database()<br/>(database.py)"]
    
    UserInput --> Parser
    Parser --> CommandCheck
    CommandCheck -->|Yes| ExecuteCommand
    CommandCheck -->|No| ModuleCheck
    ModuleCheck -->|Yes| ExecuteModule
    
    ExecuteCommand --> SessionManager
    ExecuteCommand --> DatabaseOps
    ExecuteModule --> SessionManager
    ExecuteModule --> DatabaseOps
```

**Sources:** [viper/core/ui/console.py:304-329](), [viper/core/ui/commands.py:12-16]()

## Core Components

### Session Management System

The session system provides execution context for file analysis operations through the `__sessions__` global object. Each session represents an opened file or MISP event and maintains state throughout the analysis workflow.

| Component | Description | File Location |
|-----------|-------------|---------------|
| `__sessions__` | Global session manager instance | `viper/core/session.py` |
| `Session` | Individual session object containing file/event context | `viper/core/session.py` |
| `File` | File object with metadata and hashes | `viper/common/objects.py` |

**Sources:** [viper/core/ui/console.py:224-244](), [docs/source/customize/index.rst:137-166]()

### Database and Storage Layer

Viper uses SQLAlchemy for database operations with support for SQLite, MySQL, and PostgreSQL backends. The database stores file metadata, analysis results, tags, and notes.

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `Malware` | File metadata and hashes | `sha256`, `md5`, `name`, `size`, `type` |
| `Tag` | File classification tags | `tag` |
| `Note` | Analysis notes | `title`, `body` |
| `Analysis` | Stored module results | `cmd_line`, `results` |

**Sources:** [viper/core/database.py:43-189]()

### Project Isolation

The project system provides workspace isolation where each project maintains its own database, file storage, and configuration. Projects are managed through the `__project__` global object.

```mermaid
graph TD
    DefaultProject["Default Project<br/>~/.viper/"]
    ProjectsDir["Projects Directory<br/>~/.viper/projects/"]
    
    Project1["project1/<br/>viper.db<br/>binaries/"]
    Project2["project2/<br/>viper.db<br/>binaries/"]
    ProjectN["projectN/<br/>viper.db<br/>binaries/"]
    
    ProjectClass["Project Class<br/>(project.py:17-75)"]
    ProjectManager["__project__<br/>(project.py:76)"]
    
    DefaultProject --> ProjectsDir
    ProjectsDir --> Project1
    ProjectsDir --> Project2
    ProjectsDir --> ProjectN
    
    ProjectManager --> ProjectClass
    ProjectClass --> DefaultProject
    ProjectClass --> ProjectsDir
```

**Sources:** [viper/core/project.py:17-95](), [docs/source/usage/concepts.rst:7-56]()

## Plugin Architecture

### Command vs Module Distinction

Viper distinguishes between two types of plugins:

- **Commands**: Core operations for repository management (stored in `viper/core/ui/cmd/`)
- **Modules**: Analysis tools that operate on files (stored in `modules/` directory)

### Plugin Loading Mechanism

```mermaid
graph LR
    Startup["System Startup"]
    CommandLoader["load_commands()<br/>(viper/core/plugins.py)"]
    ModuleLoader["load_modules()<br/>(viper/core/plugins.py)"]
    
    CommandScan["Scan viper/core/ui/cmd/"]
    ModuleScan["Scan modules/ directory"]
    
    CommandRegistry["self.commands dict"]
    ModuleRegistry["__modules__ dict"]
    
    Startup --> CommandLoader
    Startup --> ModuleLoader
    
    CommandLoader --> CommandScan
    ModuleLoader --> ModuleScan
    
    CommandScan --> CommandRegistry
    ModuleScan --> ModuleRegistry
```

**Sources:** [viper/core/ui/commands.py:12-16](), [viper/core/ui/console.py:314-329]()

### Built-in Commands

Key built-in commands provide essential repository operations:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `open` | Create file sessions | `viper/core/ui/cmd/open.py` |
| `store` | Save files to repository | `viper/core/ui/cmd/store.py` |
| `find` | Search repository | `viper/core/ui/cmd/find.py` |
| `analysis` | View stored results | `viper/core/ui/cmd/analysis.py` |
| `notes` | Manage file notes | `viper/core/ui/cmd/notes.py` |

**Sources:** [docs/source/usage/commands.rst:5-34](), [viper/core/ui/cmd/analysis.py:13-77](), [viper/core/ui/cmd/notes.py:14-119]()

## Configuration System

Viper uses a centralized configuration system managed by the `__config__` global object, with the main configuration file typically located at `~/.viper/viper.conf`.

### Configuration Sections

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[database]` | Database connection settings | `connection` |
| `[paths]` | Storage and module paths | `storage_path`, `module_path` |
| `[modules]` | Module behavior | `store_output` |
| `[web]` | Web interface settings | `host`, `port`, `tls` |

**Sources:** [viper/data/viper.conf.sample:1-260](), [tests/core/test_config.py:10-143]()

## External Integrations

Viper provides integration points with external security tools and services:

- **MISP**: Threat intelligence platform integration for IOC management
- **YARA**: Pattern matching engine for malware classification
- **VirusTotal**: Malware scanning service API
- **ClamAV**: Antivirus scanning capabilities

**Sources:** [viper/data/viper.conf.sample:92-260]()

---

